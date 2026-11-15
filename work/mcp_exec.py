"""Gửi một file script Fusion (có def run(context)) tới MCP local của Fusion.

Dùng: python work/mcp_exec.py <script.py>
Script tự ghi kết quả ra file; ở đây chỉ in phản hồi MCP.
"""
import json
import sys
import time
import urllib.request

ENDPOINT = "http://127.0.0.1:27182/mcp"


def rpc(payload, headers):
    # Bridge đôi khi reset kết nối trước khi nhận request; thử lại vài lần.
    for attempt in range(5):
        request = urllib.request.Request(ENDPOINT, json.dumps(payload).encode(), headers)
        try:
            with urllib.request.urlopen(request, timeout=900) as response:
                session = response.headers.get("MCP-Session-Id")
                if session:
                    headers["MCP-Session-Id"] = session
                return response.read().decode("utf-8", "replace")
        except ConnectionResetError:
            if attempt == 4:
                raise
            time.sleep(2)


def execute(script):
    # Bridge MCP của Fusion ngắt kết nối với User-Agent mặc định của urllib.
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream",
               "User-Agent": "curl/8.0"}
    rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize",
         "params": {"protocolVersion": "2025-03-26", "capabilities": {},
                    "clientInfo": {"name": "pc-deflector", "version": "1"}}}, headers)
    rpc({"jsonrpc": "2.0", "method": "notifications/initialized"}, headers)
    return rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                "params": {"name": "fusion_mcp_execute",
                           "arguments": {"featureType": "script", "object": {"script": script}}}}, headers)


if __name__ == "__main__":
    print(execute(open(sys.argv[1], encoding="utf-8").read())[:2000])

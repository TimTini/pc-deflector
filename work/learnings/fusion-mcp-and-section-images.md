# MCP Fusion local + ảnh mặt cắt không dùng saveAsImageFile

| Field | Value |
|---|---|
| Status | verified |
| Date | 2026-11-08 |
| Scope | Gọi script Fusion qua MCP trên máy local; chụp minh họa STL |
| Environment | Fusion 2706.1.17; bridge MCP local cổng mặc định dự án |

## MCP bridge

- Client: `work/mcp_exec.py`. Chạy bằng `uv run python` (không dùng system Python thiếu dependency).
- Protocol: `2025-03-26`. Header `User-Agent: curl/8.0` (UA mặc định urllib bị bridge ngắt).
- Retry vài lần khi `ConnectionResetError` (Fusion bận / reset sớm).

Không ghi endpoint/credential thật vào note công khai ngoài localhost mặc định đã dùng trong README dự án.

## Ảnh kiểm

`saveAsImageFile` qua MCP **im lặng thất bại** (không có file dùng được). Cách đã kiểm: xuất STL → projection OpenSCAD (`work/view.scad`, `work/section*.scad`) → PNG trong `out/`.

## Verification

Native + F3D readback passed; ảnh `out/section-*.png`, `out/iso-outlet.png`, `out/side-louvers.png`.

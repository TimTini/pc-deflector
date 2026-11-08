# Hai vòng tròn cùng X: khóa bằng link dọc, không dim ngang lần hai

| Field | Value |
|---|---|
| Status | verified |
| Date | 2026-11-08 |
| Scope | Sketch Fusion có ≥2 tâm cùng tọa độ X (hoặc Y) |
| Environment | Windows, Fusion 2706.1.17 |
| Witness | `fusion/PcDeflector/PcDeflector.py` → `cut_magnet_pockets`; `out/native.json` (0 sketch chưa khóa) |

## Trigger / failure

Hai đường tròn cùng X. Gán kích thước ngang từ gốc cho **cả hai** tâm → `VCS_SKETCH_OVER_CONSTRAINTS`.

## Diagnosis

Hai dim ngang độc lập tới cùng giá trị X là dư bậc tự do đã bị khóa; solver báo over-constraint (không phải under-constraint).

## Working procedure

1. Vẽ hai vòng; thêm đường **construction** nối hai tâm + `addVertical` (hoặc Horizontal nếu cùng Y).
2. `addEqual` hai vòng.
3. Chỉ gắn H/V từ gốc vào **tâm thứ nhất**.
4. Khoảng cách giữa hai tâm: một dim dọc (hoặc ngang) giữa hai tâm.
5. Một dim đường kính trên vòng đầu (expression bán kính/đường kính).

## Verification

`uv run python work/mcp_exec.py work/native_check.py` → native_check passed; sketch lỗ nam châm fully constrained.

## Links

- Workspace liên quan: `H:/OpenSCAD/work/learnings/fusion-fully-constrained-sketches.md`
- Skill: `scad-to-fusion` / `references/native-validation.md` § Khóa sketch hoàn toàn

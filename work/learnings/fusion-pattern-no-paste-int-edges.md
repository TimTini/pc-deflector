# Rectangular pattern-of-pattern → PATTERN_FEATURES_NO_PASTE_INT_EDGES

| Field | Value |
|---|---|
| Status | verified |
| Date | 2026-11-08 (lỗi đã gặp từ 2706.1.14; vẫn đúng trên 2706.1.17) |
| Scope | Hàng feature lặp trên nhiều nửa/body khi đã có pattern con |
| Witness | `cut_louvers` trong `fusion/PcDeflector/PcDeflector.py` |

## Trigger / failure

Nhân một rectangular pattern (đã là kết quả pattern) bằng pattern thứ hai → `PATTERN_FEATURES_NO_PASTE_INT_EDGES`.

## Working procedure

Tách **khe/feature đầu** riêng cho mỗi nửa (hoặc mỗi vùng), rồi mới `louver_row` / pattern 1D trên từng feature đầu. Mirror sang thành đối diện sau khi đã có đủ hàng.

Không dùng pattern-of-pattern cho cut khe trên build này.

## Verification

Timeline native healthy; đếm 16 khe × 2 thành × 2 nửa trong `out/native.json`.

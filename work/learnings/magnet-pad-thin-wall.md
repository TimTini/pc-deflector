# Nam châm Ø6 trên thành 4 mm: đế trong + magnet_inset

| Field | Value |
|---|---|
| Status | verified |
| Date | 2026-11-08 |
| Scope | Lỗ nam châm mở đáy trên vỏ mỏng hơn khối nam châm + rim |
| Witness | README mục tham số; `check_parameters` + probe 8 lỗ trong `native_check.py` |

## Trigger

`wall_t = 4 mm` không chứa nổi lỗ ~Ø6.3 (magnet_d + 2×clearance) kèm rim.

## Working procedure

1. Đế nhô vào lòng (`magnet_pad_*`), mặt trên vát 45° về phía thành (in úp không cần support).
2. 8 lỗ mở ở mặt đáy; tâm theo `magnet_inset` từ đầu/cuối mỗi nửa.
3. Ràng buộc hình học: `magnet_inset >= corner_r + pocket_radius` (và không chắn khe/chốt — xem `check_parameters`).

## Limitation đã kiểm

`check_parameters` chỉ chạy lúc **Run script**. **Change Parameters** bỏ qua: `corner_r = 20` với `magnet_inset = 15` làm hỏng viền ngoài hai lỗ đầu kín (ghi trong README / native matrix).

Builder hash (bản có nam châm): `A8010650…D52B` — chi tiết trong README và `out/native.json` (local).

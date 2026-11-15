# Chụp hướng gió mặt bên PC có nam châm

Bản mặt bên nhận gió qua mặt đứng hình bậc áp vào case. Gió đi theo +Y, chuyển sang cạnh trái -X, qua khuỷu 90° rồi thoát theo -Y, ngược hướng cửa vào. Vách cung nhỏ phía trong đã bỏ để áp case. Sau cua có đoạn thẳng 10 mm. Chưa có lá hướng gió ở bản này.

## Kích thước và phần đồng bộ với bản nóc

| Thuộc tính | Bản mặt bên hiện tại | Tham chiếu PcDeflector |
|---|---|---|
| Độ nhô từ case / chiều cao khỏi nóc | 30 mm | 30 mm |
| Thành và mái | 4 mm | 4 mm |
| Bo lưng ngoài / trong | R10 / R6 | R10 / R6 |
| Nam châm | 4 viên Ø6 × 3 mm | Ø6 × 3 mm |
| Hốc lắp | Ø6,3 × sâu 3,15 mm | Ø6,3 × sâu 3,15 mm |
| Vật liệu quanh và đáy hốc | 2 mm | 2 mm |

Mặt ô gió giữ kích thước case đã chốt: thân chính rộng 125 mm, cao 180 mm, dải trên cao 40 mm mở rộng tới tổng 172 mm. Không đổi thành rộng 230 mm của bản nóc. Bao ngoài gồm khuỷu là **212 × 50 × 180 mm**, bounds X=-40..172, Y=-20..30, Z=0..180 mm. Bán kính trong hình học khuỷu là 10 mm; cung trong chỉ tồn tại ở mái/đáy, không còn vách đứng.

Bốn hốc nam châm mở về mặt case tại Y=0, trục lỗ theo Y. Tâm mặc định X/Z là (20; 5,15), (105; 5,15), (20; 174,85), (150; 174,85) mm. Đế 10,3 × 10,3 mm, sâu 5,15 mm, nằm phía trong khối, không nhô ra mặt áp case. Có thể cần keo giữ nam châm; lực hút, khả năng chống trượt và độ kín khi áp case phải thử thực tế.

## Tạo và chỉnh mẫu

Trong Fusion, Utilities > Add-Ins > Scripts and Add-Ins > Scripts > +, chọn thư mục này và Run **PcDeflectorSide**. Mỗi lần Run tạo document mới. Chỉnh bằng **Modify > Change Parameters**. Mọi sketch được khóa bằng constraints và driving dimensions liên kết User Parameters; không dùng Fix/Block.

Các tham số chính là `face_width`, `top_width`, `height`, `top_band`, `depth`, `wall_t`, `corner_r`, `bend_r`, `outlet_len`, `magnet_d`, `magnet_h`, `magnet_clearance`, `magnet_rim`. Kích thước hốc và đế là công thức phụ thuộc, ví dụ `magnet_hole_d = magnet_d + 2 * magnet_clearance`. Phép kiểm Python chạy lúc build; khi sửa trực tiếp trong Fusion cần kiểm timeline và chạy audit, không tự kết luận mọi tổ hợp đều hợp lệ.

Các file hiện tại nằm trong `out/side-magnetic/`:

- `pc-side-magnetic.f3d` là thiết kế native với sketch và tham số.
- `pc-side-magnetic.stl` là mesh tư thế sử dụng.
- `native.json` ghi hash source, 30 kiểm tra hình học, audit sketch, đổi tham số và đọc lại F3D.
- `mesh.json` ghi kiểm cạnh, hướng mặt, số thành phần, bounds và thể tích.
- `preview.png` là ảnh nhìn từ mặt gắn case; `top-directions.png` là mặt cắt ngang với mũi tên xanh vào, đỏ ra.

Các thư mục output `side-base`, `side-return`, `side-corrected` và `side-pc-deflector.*` là bản cũ, không dùng làm file in hiện tại.

## Kiểm chứng

Khi Fusion/MCP local đang chạy, từ PowerShell trong dự án:

```powershell
Set-Location -LiteralPath 'H:\OpenSCAD\projects\pc-deflector'
uv run python tests/test_side_geometry.py
uv run python work/mcp_exec.py tests/verify_side_native.py
uv run python tests/check_side_mesh.py
uv run --project 'H:/OpenSCAD/cadcheck' cadcheck verify tests/side-magnetic-roundtrip/manifest.json --stage scad
```

`tests/verify_side_native.py` cũng có thể chạy như script trong Fusion. Đọc trường `success` và hash trong `native.json`; exit code wrapper không thay cho kết quả Fusion. Native gate duyệt `design.allComponents`, kiểm mọi sketch kể cả ẩn sau baseline, từng lần đổi tham số, restore và import F3D. Gate fail nếu còn sketch chưa fully constrained.

Đã kiểm depth 30→35→30, height 180→190→180, magnet_d 6→8→6, corner_r 10→12→10; sau mỗi ca khôi phục bounds và thể tích baseline. F3D import lại rồi depth 30→35→30 cũng được kiểm.

Cadcheck manifest này đo round-trip của mesh export qua OpenSCAD và thu hash, không phải đối chiếu một STL tham chiếu độc lập của người dùng. Kích thước và chức năng được kiểm trực tiếp bằng native probes; hình yêu cầu không phải một reference mesh.

Chưa kiểm slicer, in/lắp, lực giữ nam châm, luồng gió/nhiệt hoặc self-intersection bằng bộ kiểm độc lập. Không giảm thành hoặc viền hốc dưới 2 mm.

Bo đáy/mái hiện chạy liên tục từ thân qua cung 90° tới hết đoạn miệng thoát. Thứ tự dựng là hợp nhất toàn bộ khối ngoài, bo R10 trên chuỗi cạnh ngoài rồi shell 4 mm một lần để tạo bo trong R6 liên tục. Gate `continuous_inner_round_to_outlet` lấy mẫu hai phía đường bo ở cả đáy/mái, qua đoạn thẳng, năm vị trí trên cung và đoạn nối miệng. Bản này có 12 sketch, tất cả phải fully constrained.

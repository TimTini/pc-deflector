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
- `native.json` ghi hash source, 34 kiểm tra hình học, audit sketch, đổi tham số và đọc lại F3D.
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

Đã kiểm slicer như phần dưới; chưa in/lắp, đo lực giữ nam châm, luồng gió/nhiệt hoặc kiểm self-intersection bằng bộ kiểm độc lập. Không giảm thành hoặc viền hốc dưới 2 mm.

Bo đáy/mái hiện chạy liên tục từ thân qua cung 90° tới hết đoạn miệng thoát. Thứ tự dựng là hợp nhất toàn bộ khối ngoài, bo R10 trên chuỗi cạnh ngoài rồi shell 4 mm một lần để tạo bo trong R6 liên tục. Gate `continuous_inner_round_to_outlet` lấy mẫu hai phía đường bo ở cả đáy/mái, qua đoạn thẳng, năm vị trí trên cung và đoạn nối miệng. Bản này có 16 sketch, tất cả phải fully constrained.


## Tư thế in và giảm support

Đặt mặt lưng Y=30 xuống bàn, quay mẫu -90° quanh X. File `out/side-magnetic/pc-side-magnetic-print.stl` đã ở tư thế này, không scale: footprint 212 × 180 mm, chiều cao 50 mm. Trên bàn A1 256 × 256 mm, bounds là X22..234, Y38..218; brim 5 mm vẫn nằm trong bàn. File F3D và STL không có hậu tố `-print` vẫn ở khung tọa độ lắp case.

Bốn đế nam châm có thêm dốc lưng 45° tự đỡ, nối vào sàn/mái. Mỗi dốc dài/rộng 6,3 mm theo tiết diện YZ, extrude rộng 10,3 mm theo X. Giữ hốc Ø6,3 × sâu3,15 mm, sàn/viền2 mm và đường bo R6 liên tục; không sửa mặt áp case.

Đã slice so sánh bằng PrusaSlicer 2.9.6, dùng máy/bàn/nozzle và thông số vật liệu/process lấy từ profile đang lưu của Bambu A1 nozzle0,2, PETG, layer0,06 mm. Đây là **profile so sánh trên Prusa**. Sau đó cũng đã chạy thành công engine Bambu với đầy đủ machine/process/filament và bàn Textured PEI; kết quả được ghi riêng bên dưới. Cấu hình so sánh tại `work/printability/comparison.ini`, support30°/snug bật riêng trong bản local, không đổi profile gốc. Tất cả G-code so sánh chỉ để phân tích, **không gửi chúng vào máy in**.

| Trường hợp | Support mm³ | Support quy đổi PETG g |
|---|---:|---:|
| Bản cũ đặt đứng | 37724,221 | 47,9098 |
| Bản cũ đặt lưng xuống | 2916,123 | 3,7035 |
| Bản có dốc45°, đặt lưng xuống | 2181,578 | 2,7706 |

Giảm khoảng25,19% support khi so cùng tư thế và cùng cấu hình. Vẫn cần support ở mép bo ngoài/cung return gần bàn; không tuyên bố support-free. Mặt cắt G-code Z=22 mm cho thấy vùng dưới bốn đế chuyển từ support sang ramp vật liệu của mẫu. Đã kiểm preview lớp đầu và lớp22 mm; chưa in/lắp/đo lực hút thật. Để in thật, mở `-print.stl` bằng slicer của máy, xác nhận nozzle/vật liệu/profile và slice lại.

Tạo lại STL đặt bàn và kiểm parser/mesh:

```powershell
Set-Location -LiteralPath 'H:\OpenSCAD\projects\pc-deflector'
uv run python tests/prepare_side_print.py
uv run python tests/test_support_parser.py
```


### Xác nhận thêm bằng Bambu Studio

Bambu Studio 02.09.01.70 đã slice cả trước và sau, hai lần `return_code=0` / `Success`. Đối chiếu settings trong hai 3MF xác nhận cùng Bambu A1 nozzle0,2, PETG, layer0,06, lớp đầu0,1, Textured PEI Plate, support bật, tree(auto), ngưỡng30°. Chỉ bật support trên bản profile local để đo, không thay profile gốc.

| Bambu cùng tư thế lưng xuống bàn | Support mm³ | PETG g |
|---|---:|---:|
| Trước sửa | 3109,571 | 3,9492 |
| Sau thêm dốc45° | 2708,374 | 3,4396 |

Support giảm khoảng12,902% trên engine Bambu. Khác kết quả Prusa25,189% vì thuật toán sinh support khác; không trộn hai phép đo. Parser đã kiểm cả G1, G2/G3, full-circle arc, E absolute/relative, G92 và retract; thể tích đùn theo đường chạy đối chiếu được với lượng filament trong metadata Bambu. Khối lượng support tính từ G-code cũng khớp trực tiếp `total_used_g - main_used_g` trong kết quả native Bambu (sai khác dưới 0,0002 g). Preview G-code tại Z=22 được kiểm trước/sau.

Bằng chứng bổ sung tại `out/side-magnetic/printability/bambu-report.json`, `bambu-before-layer22.png`, `bambu-after-layer22.png`. File `pc-side-magnetic-sliced-preview.3mf` mở bằng Bambu Studio để xem Preview; vẫn phải xác nhận máy, vật liệu, bàn thực tế và slice lại trước khi in. Chưa in thử hoặc gửi lệnh vào máy.

Parser đo `deposited_path_volume_mm3` từ chuyển động có đùn G1/G2/G3, loại E-only prime/unretract khỏi thể tích đường chạy; không gọi đây là tổng mọi E trong file. Preview cung hỗ trợ I/J tương đối trong mặt phẳng XY; radius-only/helical arc được báo lỗi rõ.

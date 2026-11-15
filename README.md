# Chụp hướng gió nóng PC (PC deflector)

Chụp hình đường hầm chữ U úp ngược, đặt lên lưới thoát gió trên nóc PC. Đầu `Y = 0` kín, đầu `Y = length` hở để thổi gió nóng ra một phía. Hai thành dài có hàng khe nghiêng 45° để khí lạnh đi vào cùng chiều dòng nóng. Mẫu chia đôi tại giữa chiều dài để in, hai nửa móc vào nhau bằng chốt hình bình hành trên mỗi thành.

- Script Fusion: [fusion/PcDeflector/PcDeflector.py](fusion/PcDeflector/PcDeflector.py) cùng `.manifest`.
- Nguồn: F3D gốc local (không đưa lên git); snapshot tại `reference/pc-deflector-original.f3d`, sha256 `E77DDD9282057D18F64992E8F8A2FAAB40FBC2C6688B730096A7CAB688EF039E`.
- Xuất: `exports/PcDeflector.f3d`, `exports/closed-half.stl`, `exports/open-half.stl`. STL ở tư thế sử dụng; khi in, lật mái xuống bàn in.

## Chạy

Trong Fusion, vào **Utilities > Add-Ins > Scripts and Add-Ins > Scripts > +**, chọn thư mục `fusion/PcDeflector`, rồi **Run**. Mỗi lần Run tạo một document Parametric mới. Đổi kích thước bằng **Modify > Change Parameters**. Mọi sketch đã khóa hoàn toàn và mọi kích thước đều nối với User Parameters, nên số lượng khe cũng chỉ cần recompute, không phải chạy lại script.

## So với file gốc

| Nội dung | File gốc | Script |
|---|---|---|
| Kích thước ngoài | 230 × 420 × 40 mm | 230 × 420 × **30** mm (theo yêu cầu) |
| Bo mái và đầu kín | R20 | **R10** (`corner_r`). Ở chiều cao 30 mm, R20 chỉ còn 10 mm thành thẳng, không đủ chỗ cho khe 12 mm và chốt ghép. Đặt `corner_r = 20 mm` để quay về R20 khi tăng `height`. |
| Thành | 4 mm | 4 mm (`wall_t`) |
| Chia đôi | Y = 210 | `length / 2` |
| Chốt ghép | Một thành, sketch chưa khóa, khe lắp 0 | Hai thành, sketch khóa hết, khe lắp `joint_clearance` = 0.2 mm |
| Khe trộn khí | Không có | 16 khe × 2 thành × 2 nửa = 64 khe nghiêng 45° |
| Lá hướng gió ở cửa ra | Không có | 5 lá phẳng, góc chỉnh −45..45° (`vane_angle`, mặc định 45°) |
| Nam châm | Không có | 8 lỗ Ø6.3 × 3.15 mm mở ở mặt đáy, mỗi thành dài 2 lỗ trên mỗi nửa |

Khung tọa độ: X ngang (tâm ở 0), Y theo chiều gió từ đầu kín (0) tới cửa ra (`length`), Z = 0 là mép thành tựa lên nóc PC.

## Tham số (Change Parameters)

| Tên | Mặc định | Ý nghĩa |
|---|---|---|
| `length` | 420 mm | Chiều dài theo hướng gió |
| `width` | 230 mm | Bề rộng ngoài |
| `height` | 30 mm | Chiều cao ngoài |
| `wall_t` | 4 mm | Bề dày thành và mái |
| `corner_r` | 10 mm | Bo ngoài cạnh mái và đầu kín; phải lớn hơn `wall_t` |
| `louver_angle` | 45 deg | Góc nghiêng khe so với pháp tuyến thành, miền 10..60° |
| `hole_w` | 3 mm | Bề rộng miệng khe đo dọc thành |
| `hole_h` | 12 mm | Chiều cao khe |
| `hole_z` | 4 mm | Đáy khe cách mép dưới |
| `hole_start` | 25 mm | Khe đầu tiên cách đầu mỗi nửa |
| `hole_pitch` | 10 mm | Bước khe |
| `hole_count` | 16 | Số khe trên mỗi thành của mỗi nửa |
| `tab_len`, `tab_h`, `tab_z`, `tab_rise` | 6 / 12 / 2 / 4 mm | Hình học chốt móc (theo bản gốc) |
| `joint_clearance` | 0.2 mm | Khe lắp mỗi phía của chốt |
| `vane_angle` | 45 deg | Góc lá hướng gió ở cửa ra so với trục Y, miền −45..45°; dương = thổi lệch về +X |
| `vane_count` | 5 | Số lá, rải đều theo X (nên dùng ≥ 2; 1 lá sẽ nằm ở vị trí lá ngoài cùng bên trái) |
| `vane_len` | 40 mm | Dây cung của lá |
| `vane_t` | 2 mm | Bề dày lá |
| `vane_margin` | 40 mm | Tâm lá ngoài cùng cách mặt ngoài thành dài |
| `vane_inset` | 2 mm | Mép sau của lá lùi vào so với cửa ra |
| `magnet_d`, `magnet_h` | 6 / 3 mm | Kích thước nam châm |
| `magnet_clearance` | 0.15 mm | Nới bán kính lỗ và thêm vào chiều sâu lỗ |
| `magnet_rim` | 1.2 mm | Vật liệu tối thiểu quanh và trên lỗ |
| `magnet_inset` | 15 mm | Tâm nam châm cách đầu và cuối mỗi nửa (theo Y); phải ≥ `corner_r` + bán kính lỗ |
| `magnet_pad_len` | tính từ các tham số trên | Chiều dài đế theo Y |

Thành 4 mm không chứa nổi lỗ Ø6, nên mỗi lỗ nằm trong một đế nhỏ bám mặt trong thành dài, nhô vào trong 4.7 mm. Lỗ mở ở mặt đáy để nam châm chạm nóc PC. Mặt trên đế vát 45° về phía thành nên in úp (đáy xuống bàn) không cần support. Nam châm hơi lỏng thì nhỏ một giọt keo CA. Nếu lực hút quá yếu, có thể giảm `magnet_clearance` hoặc đặt nam châm sát hơn bằng `magnet_rim` mỏng hơn, nhưng `magnet_rim` dưới 0.8 mm dễ in lỗi. Đế nằm giữa đầu nửa và khe đầu hàng, nên không che khe nào.

Lá hướng gió là các tấm phẳng đứng nằm trong nửa hở, đứng từ mép dưới lên tới mái. Góc lá được khóa bằng kích thước góc so với trục X (`90° - vane_angle`), nên đổi qua lại giữa âm, 0 và dương bằng Change Parameters vẫn giữ đúng chiều. Khi build, script kiểm tra theo góc xấu nhất 45°, nên các giá trị đã qua kiểm tra vẫn hợp lệ khi đổi `vane_angle` trong cả miền −45..45°. Lá tấm phẳng chỉ đổi hướng gần đúng: dòng ra lệch ít hơn góc lá một chút, và thành bên phía lệch sẽ chắn một phần luồng gió.

Khi build, script kiểm tra miền hợp lệ và báo lỗi rõ ràng, ví dụ hàng khe dài quá nửa thân, khe hoặc chốt lấn vào phần bo, hay góc nghiêng ngoài miền. Change Parameters không chạy lại phần kiểm tra Python này; Fusion sẽ đánh dấu feature lỗi trong timeline nếu giá trị vượt giới hạn hình học. Với `wall_t = 4` và góc 45°, miệng trong lệch 4 mm so với miệng ngoài, lớn hơn `hole_w = 3 mm`, nên nhìn thẳng qua khe sẽ không thấy xuyên.

## Bằng chứng (Fusion 2706.1.17, 08/11/2026)

Builder sha256 `A8010650A34133E3CEBAC95203B5288AFCBE37DAABFAD1F1D3B36CF63770D52B` (bản có nam châm, `vane_angle` 45°). Chạy bằng `uv run python work/mcp_exec.py work/native_check.py`; báo cáo ở `out/native.json`.

| Lớp | Kết quả |
|---|---|
| Native build | `passed`: 2 solid, timeline 30, 0 feature lỗi, 0 sketch chưa khóa, bao ngoài 230 × 420 × 30 mm |
| Lá hướng gió | `passed`: thử điểm ở tâm, hai đầu và cạnh bên mỗi lá. Ở góc khác 0, điểm theo hướng đối xứng trống, chứng minh lá nghiêng đúng dấu. Điểm giữa hai lá trống, chứng minh đúng số lá. |
| Khe | `passed`: đếm lỗ trên mặt ngoài được 16 khe ở mỗi thành của mỗi nửa. Point probe xác nhận miệng trong lệch về phía cửa ra trên cả 4 hàng. |
| Chốt ghép | `passed`: điểm giữa chốt nằm trong nửa kín và nằm ở vùng trống của lỗ chốt bên nửa hở, ở cả hai thành |
| Nam châm | `passed`: ở cả 8 vị trí, tâm lỗ trống, còn mái lỗ, viền ngoài và viền trong đều đặc |
| Change Parameters | `passed`: `hole_count` 12; `louver_angle` 30°; `height` 40 + `corner_r` 11; `width` 200 + `length` 380 + `hole_count` 14; `vane_angle` 0°; `vane_angle` −45°; `magnet_d` 8; `magnet_inset` 18; `vane_angle` 30° + `vane_count` 3; `vane_angle` −20° + `vane_count` 7 + `vane_len` 30. Phục hồi baseline đạt. Lưu ý: `corner_r` 20 với `magnet_inset` 15 làm hỏng viền ngoài hai lỗ ở đầu kín. Khi build bằng script, `check_parameters` sẽ chặn trường hợp này, nhưng sửa trong Change Parameters thì không được kiểm tra. |
| F3D | `passed`: import lại có 29 User Parameters, timeline 30, 0 sketch chưa khóa; `height` 30 → 36 → 30 mm, bao ngoài cập nhật đúng |
| STL | Đã xuất; ảnh kiểm tra `out/iso-outlet.png`, `out/side-louvers.png`, `out/section-z10.png`, `out/section-outlet.png`, `out/section-magnets.png` |
| Slicer, in thật, đo nhiệt | `not_run` |

## Vì sao dùng chốt móc hình bình hành

Đây là kiểu chốt của file gốc (`Sketch5`). Script giữ kiểu này vì nó hợp với chụp chia đôi:

- **Chặn kéo rời theo chiều dài:** đáy chốt dốc lên về phía mặt ghép, nên kéo nửa hở theo +Y bị cạnh dốc chặn lại. Muốn tháo, phải nâng nửa hở lên theo đúng độ dốc.
- **Lắp được cả hai thành cùng lúc:** cả hai chốt cùng dốc một hướng, nên hai nửa ghép bằng một chuyển động trượt chéo. Đuôi én xuyên qua thành sẽ phải trượt ngang theo X, mà hai thành thì đòi hai chiều ngược nhau, nên một chi tiết cứng không lắp được.
- **In không cần support:** chốt nằm trong mặt phẳng thành và dày bằng thành. Khi in lật mái xuống, chốt chỉ là một phần của thành đứng.

Giới hạn: chốt không giữ khi nhấc nửa hở lên theo độ dốc, và chỉ có 4 mm bề dày để chịu lực. Chụp nằm yên trên nóc PC nên chủ yếu chỉ cần giữ thẳng hàng; nếu muốn chắc hơn, có thể dán hoặc thêm vít.

## Kiểm chứng ý tưởng khe trộn khí lạnh

Tóm tắt: khe nghiêng **không phải van một chiều**. Hướng khí qua khe do chênh áp trong/ngoài quyết định. Góc nghiêng chỉ làm lực cản hai chiều chênh nhau một ít. Vì vậy cần đo thực tế.

1. **Khí qua khe đi theo chênh áp, không theo góc khe.** Lưu lượng qua một lỗ là `Q = Cd·A·√(2Δp/ρ)`; dòng đi từ phía áp cao sang phía áp thấp ([IES VE – Flow characteristics](https://help.iesve.com/ve2025/flow_characteristics.htm); [Kingfisher Louvres](https://kingfisherlouvres.com/app/uploads/2023/10/IU-Free-Area-vs-Airflow_PMP71_Issue-2-1.pdf)). Louver tiêu chuẩn được thử ở cả hai chiều dòng ([AMCA 500-L, HPAC](https://www.hpac.com/association-solutions/article/20929277/understanding-amca-standard-500-l-louver-tests)). Đo trên louver thật cho thấy lưu lượng chiều vào và chiều ra chỉ chênh khoảng 21% ở 0,05 Pa và khoảng 1–2% ở 1,5–2 Pa ([Sharples, AIVC 2003](https://www.aivc.org/sites/default/files/members_area/medias/pdf/Conf/2003/2003024-Sharples.pdf)). Như vậy góc 45° chỉ cản bớt chiều ngược, không chặn được.
2. **Chụp làm tăng áp trong lòng.** Quạt chạy tại giao điểm của đường đặc tính quạt và đường trở kháng hệ thống. Thêm vật cản sẽ làm áp tĩnh tăng và lưu lượng giảm ([NMB Fan Engineering](https://nmbtc.com/resources/fan-engineering/); [Electronics Cooling](https://www.electronics-cooling.com/2015/09/all-you-need-to-know-about-fans-2/); [ADDA](https://www.adda.com.tw/en/news_detail/fan-selection-guide-pq-curve-airflow-static-pressure/)). Áp trong chụp dương hơn bên ngoài thì khí nóng sẽ **thoát ra** qua khe, nhất là các khe gần đầu kín, nơi dòng bị chặn lại.
3. **Muốn hút khí lạnh vào cần hiệu ứng ejector.** Ejector chỉ hút được dòng phụ khi dòng chính được tăng tốc qua vòi phun, tạo vùng áp thấp, rồi trộn trong ống trộn ([Thermopedia – Jet pumps and ejectors](https://thermopedia.com/content/902/); [ScienceDirect – Ejector design](https://www.sciencedirect.com/science/article/abs/pii/S1290072916000351)). Gió thoát PC chỉ khoảng 1–3 m/s. Áp động tương ứng là `½ρv²` ≈ 0,6–5 Pa, nên hiệu ứng hút rất yếu. Hướng miệng trong về phía cửa ra là cách bố trí đúng chiều, nhưng không đảm bảo khí đi vào.
4. **Khí nóng vốn tự trộn sau cửa ra.** Một tia khí tự kéo khí xung quanh vào. Độ chênh nhiệt trên trục giảm khoảng `1/x` theo khoảng cách ([Dartmouth – Plumes](https://cushman.host.dartmouth.edu/courses/engs151/EFM-Plumes-Thermals.pdf); [Gant – plume review](http://www.gant.org.uk/research/Gant_QNET_CFD_steady_plumes_review.pdf)). Tia tốc độ thấp còn trộn nhanh hơn ([MDPI Computation 8(4):100](https://www.mdpi.com/2079-3197/8/4/100)). Trộn chỉ làm luồng khí bớt nóng; tổng nhiệt PC thải vào phòng vẫn không đổi.

Kết luận: ý tưởng đổi hướng gió nóng có cơ sở. Khe trộn khí lạnh thì chưa chắc có tác dụng, thậm chí có thể làm gió nóng rò ra hai bên. Cách kiểm chứng rẻ nhất:

- **Thử khói hoặc giấy mỏng:** đặt nhang hoặc dải giấy mỏng sát từng khe khi PC chạy tải. Khói bị hút vào là khe hoạt động đúng ý; khói bị đẩy ra là khe đang rò khí nóng.
- **Đo A/B:** cùng một tải (ví dụ chạy game hoặc benchmark 15 phút), ghi nhiệt CPU/GPU bằng HWiNFO và nhiệt độ tại cửa ra cho 3 cấu hình: không chụp, chụp dán kín khe bằng băng dính, chụp mở khe.
- Nếu các khe gần đầu kín rò ra, dán kín chúng hoặc tăng `hole_start` để dồn khe về phía cửa ra. Nếu nhiệt CPU/GPU tăng khi gắn chụp, nghĩa là chụp đang cản quạt; nới `height` sẽ giúp.

## File làm việc

- `work/mcp_exec.py`: gửi script tới MCP local của Fusion (`127.0.0.1:27182`, protocol `2025-03-26`, User-Agent kiểu curl, có thử lại khi bị reset kết nối).
- `work/inspect_f3d.py` → `work/inspect.json`: cấu trúc file gốc.
- `work/native_check.py` → `out/native.json`: build, đo, ma trận tham số, xuất STL/F3D.
- `work/f3d_readback.py` → `out/f3d_readback.json`: import lại F3D và đổi tham số.
- `work/view.scad`, `work/section.scad`: ảnh kiểm tra từ STL.

## Bản mặt bên PC

Bản hiện tại trong `fusion/PcDeflectorSide/` có nam châm, sâu 30 mm để đồng bộ độ nhô với bản nóc, thành 4 mm và bo R10/R6. Giữ mặt bậc 125/172 × 180 mm, khuỷu quay cửa ra ngược 180° với cửa vào, vách trong hở áp case và đoạn miệng ra dài thêm 10 mm. Bốn hốc Ø6,3 × 3,15 mm lắp nam châm Ø6 × 3 mm. Mọi sketch fully constrained và chỉnh qua User Parameters. Xem README của thư mục script. File đúng nằm ở `out/side-magnetic/`; các output side cũ không phải bản hiện tại.

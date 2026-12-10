# RedSignal · Màn 1 | Môi trường V2

**12/12/2026 · Empty Map 32 · Craftland Studio · nhánh `codex/redsignal-environment-v2`**

[Video đối chiếu 69 giây](doi-chieu-editor.mp4) · [Bản đồ tuyến](hai-tuyen-v2.jpg) · [Toàn quận](toan-quan.jpg) · [Góc chéo](goc-quan.jpg) · [25 góc ngoài nhà](bon-mat.jpg) · [35 góc trong nhà](phong.jpg) · [Ảnh sau khi mở lại](tong-hop.jpg)

Studio đã lưu, build Release và mở lại đúng scene. Bản này phục vụ kiểm tra môi trường. Chưa xác nhận điều kiện phát hành vì chưa đo Cost và FPS sau sửa, chưa chạy Play 1 Client và chưa chơi tổ đội. [Kết quả build, số đếm và trạng thái kiểm tra](summary.json).

## Dành chỗ cho nội dung tiếp theo

| Chỉ số trong bản kê MCP | Trước | Sau |
|---|---:|---:|
| Đối tượng, trừ gốc scene | 2.663 | 2.005 |
| Mesh và preset có cờ hiện và bật | 2.306 | 1.774 |
| Hình va chạm được bật trên mesh | 1.120 | 1.221 |
| Đối tượng gắn script | 6 | 6 |

Đã ghép 584 khối tĩnh thành 69 mesh theo khu vực và vật liệu, giữ 270 hình va chạm. Lượt dọn kế tiếp bỏ 107 đối tượng tắt và 71 bản sao ẩn. Các nhóm trang trí dùng chung bảng texture. Hai miếng vá cuối V11 dùng lại mesh và vật liệu vỉa hè. Số đối tượng giảm 658, tương đương 24,7%. Số hình va chạm tăng 101 do bổ sung không gian và nền đi lại. Cần kiểm riêng tải vật lý khi xuất hiện nhiều zombie. Số đếm này không đo số lệnh vẽ, bộ nhớ hay tốc độ khung hình.

Ảnh người dùng gửi trước V2 ghi Cost 51.045/50.000. Mục tiêu 42.500 sẽ chừa 7.500 cho nội dung tiếp theo. Chưa có số sau sửa từ giao diện. Không suy ra Cost từ phần trăm giảm đối tượng. Mục tiêu 30 FPS cần đo trên client.

## Không gian và nhịp đi

- **Gara A** dịch về nam 38 m cùng ba điểm sinh. Hai khoang xe dẫn ra sân điều phối. Đã bổ sung bàn radio, tủ dụng cụ, ống gió, đèn trần, nẹp chân tường và biển xe. [Trạm](gara.jpg) · [Bàn điều phối](dieu-phoi.jpg) · [Mặt bên](hong-gara.jpg) · [Xe cứu thương](xe.jpg).
- **Westside Market** là chợ trên nhánh ngắn, trước đây ghi Chợ Minh An. Dịch về nam 31 m. Quầy thu ngân và tủ lạnh nằm ngoài lối giữa. Cửa sau hướng ra khu nhận hàng. [Mặt tiền](cho.jpg) · [Bên trong](trong-cho.jpg) · [Tường bên](hong-cho.jpg).
- **Meridian B** giữ điểm hội đội và trục thang lên mái. Có khu tiếp nhận sơ tán, phòng trực, ô kính, tủ điện và đường ống. Đã bổ sung nhịp cửa sổ ở mặt sau. [Cửa vào](sanh.jpg) · [Cầu dao](cau-dao.jpg) · [Mặt sau](lung-b.jpg).
- **Ga Đông** là công trình thứ tư. Mở sảnh tầng trệt, có quầy, máy bán vé, chỗ chờ và lối ra. Hai lối vào sân ga vẫn đóng. [Từ đường](ga.jpg) · [Nội thất](noi-that-ga.jpg).
- **Tháp C** có sảnh tiếp đón, cụm thang máy, lớp kính, khung chịu lực trang trí, vành trên cao, lan can, cột tín hiệu và bệ đáp. Phần tâm lõm khoảng 1,6 m do lõi đặc kết thúc ở cao độ 31,9 m. Vành ở 33,5 m. Chưa có đường thang máy vận hành, chuyến bay hay trận boss màn 2. [Từ công viên](thap.jpg) · [Vành trước và sau](vanh.jpg) · [Sảnh và mái](thap-c.jpg) · [Từ mái B](tu-mai.jpg).

| Từ cổng A đến sảnh B | Sơ đồ cũ | Quy lại cùng ngưỡng cửa B | V2 | Tăng so với cùng ngưỡng |
|---|---:|---:|---:|---:|
| Qua chợ | 178,12 m | 179,82 m | 219,99 m | 22,34% |
| Men đại lộ | 190,67 m | 192,37 m | 235,44 m | 22,39% |

Đi chung 42,85 m trước ngã rẽ và 37,84 m sau điểm hội. Đo theo tim tuyến trên mặt đất, không tính thang lên mái. Sơ đồ trước dừng ở Z 23,4 m, ngưỡng hiện nay ở Z 25,1 m. Hai tuyến giữ chợ là nhánh tùy chọn. [Điểm gãy tuyến](route-waypoints.csv) · [Cách đo](routes.json).

## Nhật ký QA theo 30 hạng mục

Các dòng ghi phạm vi bằng chứng. Một số hạng mục còn phần cần xác minh trong client. Các lượt sửa có ảnh đối chiếu tại vị trí gặp lỗi.

| Mục | Kiểm tra | Kết quả và giới hạn |
|---:|---|---|
| 01 | Bản gốc | Lưu mốc Git `c2e623a` trước sửa. Bản kê MCP ghi 2.663 đối tượng. |
| 02 | Ghép và dọn | So ID nguồn với nhóm mới, giữ liên kết script và collider, kiểm lại sau khi mở scene. |
| 03 | Tài nguyên | Các nhóm đã nhập qua Studio. So vật liệu, số nhóm và kích thước khung bao. Đã sửa lỗi [hình chồng khi xem trước](loi-hien-thi.jpg) bằng cách mở lại bản lưu. |
| 04 | Toàn quận | Khảo sát từ trên và góc nghiêng, tạm tắt sương để đọc mặt bằng. Khôi phục thời tiết trước build. Ảnh tổng quan ưu tiên lưới phố, có cắt mép nền xa. |
| 05 | Khoảng cách | Dời A và chợ, đo lại hai tuyến đến cùng ngưỡng B. Các góc chụp so nhà đã dời dùng vị trí tương đối với nhà. |
| 06 | Đường | [85 tuyến, 234 đoạn](roads-live-segments.csv), 5 vệt dọc mỗi đoạn, không có mẫu thiếu mặt đường trong 86.420 mẫu. |
| 07 | Vạch | [70 vị trí, 140 đầu vạch](roads-live-crossings.csv), 28.420 mẫu trong phần lòng đường có mặt đỡ. Chỉnh [sơn theo dốc](vach.jpg) tại V17/M35 và M10/M40. |
| 08 | Vỉa và dốc | Bổ sung đường viền và mạch nối ở 40 đoạn vỉa. Đối chiếu 19 dốc cũ và 11 mesh tiếp cận với bản gốc. Kiểm thêm [8 góc sát nhà](dau-vach.jpg) và [ảnh thẳng trên](dau-vach-cao.jpg) trước vá. |
| 09 | Cột, cây và biển | Dời chân đèn V23 từ X 137 về 133,5 m, chỉnh ba đèn gần C. Đối chiếu hộp bao preset trên hai tuyến. Chưa bao quát từng tán cây và từng vật trang trí toàn quận. |
| 10 | Buýt và xe | Hai [nhà chờ](nha-cho.jpg) trên M01, một ở M12. Có biển, ghế và cạnh đón xe. Sửa nhãn xe cứu thương và giữ lối ra sân. |
| 11 | Lối phụ | [9 sân và lối](9-loi-phu.csv) có bản ghi trước và sau. P02 thuộc St020. P03 và P08 không có collider độc lập. |
| 12 | A | Kiểm ba hướng ra từ điểm sinh, hai khoang, mặt tiền và vách bên. |
| 13 | Chợ | Kiểm hướng vào và về cửa sau. Dời [hai cột che biển](cot-cho.jpg) và bổ sung chi tiết vách bên. |
| 14 | B | Kiểm từ vỉa tới phòng trực, trở ra, tới cầu dao và cửa cuốn ở trạng thái đóng. |
| 15 | Ga | Khe giữa hai cánh mở 3,28 m. Kiểm hai vệt vào và ra, đường đến quầy và ghế, giới hạn sân ga. |
| 16 | C | 4.320 mẫu trên vành và 360 mẫu tại bán kính 5,9 m. Vùng va chạm bệ đáp khoảng 8,73 × 10,26 m. Chưa kiểm tiếp đất bằng trực thăng. |
| 17 | Ngoại thất | 5 công trình × 4 hướng và mái. Một số góc bị che bởi mặt nhà gần camera. Chụp lại vách gara, chợ và lưng B sau sửa. |
| 18 | Sàn, vách, trần | 7 không gian × 5 hướng trong [bộ ảnh nội thất](phong.jpg). Đây là ảnh trong quá trình sửa, xem thêm ảnh kiểm lại. |
| 19 | Cửa và thang | Với 4 vế thang B, bước cao nhất đo được 0,20 m và khoảng thoáng thấp nhất 2,435 m. 16 mẫu qua cửa mở chỉ mô phỏng bỏ lá cửa. |
| 20 | Đồ đạc | Rà quầy trực, hàng hóa, ghế, máy bán vé và lối giao nhận từ camera. |
| 21 | Mặt chồng và khe hở | Sau phép đo lòng đường, ảnh cận cho thấy cỏ lọt ở đầu 71 và 72 trên V11. Hạ mặt vá rồi căn chéo theo dải cảnh báo sau khi ảnh kiểm lại cho thấy mép vá còn chồng lên gạch nổi. [Ba trạng thái](v11-cao.jpg) · [Phía tây](v11-tay.jpg) · [Phía đông](v11-dong.jpg). |
| 22 | Vật liệu | Kiểm kính, bê tông, gờ, ô thông gió và chữ ở camera editor. Cần so màu và độ sáng trên client. |
| 23 | Đội hình | [8.851 mẫu](navigation.json) gồm ba vệt và đường ra từ ba điểm sinh. Không gặp chỗ thiếu nền hay vật cản trong tập kiểm. Các vệt cách nhau 0,4 m, không mô phỏng ba người đi song song. |
| 24 | Biển | Đồng bộ tên địa điểm tiếng Anh trên biển chính. Đối chiếu điểm rẽ, nhận hàng và phòng bảo vệ. |
| 25 | Thời tiết | Giữ cường độ mặt trời bằng 0, sương từ 22 m, nâng điểm cuối từ 178 lên 212 m để nhìn rõ đèn mái B hơn. |
| 26 | Sơ tán | Kiểm trạm xe, hàng chờ ga, chốt M06 và quầy tiếp nhận B. Chưa kiểm phản ứng âm thanh trong game. |
| 27 | Nhịp và nhiệm vụ | Hai đường đi qua kiểm tra hình học. Vệt đo qua M06 dịch khoảng 0,30 m để tránh hai trụ biển tại lề. Vẫn giữ trụ tại chỗ. Cần thử người chơi tránh nhau, cầu dao, cửa cuốn và lên mái. |
| 28 | Tầm nhìn | Tia kiểm tra tới B thoáng ở gara, bị nhà chắn tại chợ, thoáng lại ở điểm hội. Chiếu nghỉ thấy đỉnh C. Từ mái thấy thân và vành. Tia hình học chỉ xét khối hộp. |
| 29 | Build và tải | Build Release thành công. Truy vấn tối đa 20 lỗi mỗi kênh build, resource, editor, client và server đều trả danh sách rỗng. Chưa có phiên Play trong đợt QA này. |
| 30 | Mở lại và đo lại | Đọc lại 2.005 đối tượng cùng gốc scene. Kiểm các thuộc tính cũ và hai miếng vá. [48 phép kiểm công trình](kiem-tra-cong-trinh.csv) với 8.437 mẫu và 7 kiểm thử tự động đều đạt. |

### Điều cần lưu ý khi chơi thử

Cả ba vùng sinh đều đã có `propsData.IsMovementLocked = true` từ bản gốc. Giữ nguyên vì chưa xác minh thời điểm trò chơi mở khóa. Ưu tiên xác nhận nhân vật rời gara, đi hai nhánh, gặp lại ở B, kích hoạt cầu dao, qua cửa cuốn và tới sân đáp. Sau đó đo FPS ở M01, M06, ga và khi nhìn từ B sang C. Chỉ sau lượt đó mới có thể kết luận về nhịp chơi hay mức tải thực tế.

Đã khớp 207 bề mặt với hồ sơ hình học dựa trên ID và phép biến đổi. Với [64 mesh còn lại](roads-live-unprofiled.csv), Studio trả khung bao có kích thước, chưa có biên dạng từng tam giác. 8 đầu vạch có góc nhà trong vùng rà 2,4 m, gần nhất cách mép 1,6 m. Các số đo lấy mẫu không loại trừ mọi khe nhỏ. [Kết quả đường cuối](roads-live.json) dùng bản đã mở lại. `roads.json`, `road-segments.csv` và `crossing-ends.csv` là hồ sơ đối chiếu ban đầu.

## Bằng chứng và cách kiểm lại

[Hồ sơ MCP đã nén](mcp-qa.zip) gồm hai bản kê scene, danh sách nhóm tĩnh, kết quả build, kênh lỗi, khung bao và các góc camera. [Danh sách ảnh](captures.csv) ghi kích cỡ và mã SHA-256 của ảnh gốc trên máy dựng. [Mục lục video](comparisons.json) ghi các góc dùng cho từng bảng. Một số bảng đặt hai hướng nhìn cạnh nhau, có nhãn riêng. Lưới, đường tròn xanh và cờ là ký hiệu Studio. Video ghép từ camera editor.

Hình học mới được tạo bằng Python, xuất FBX qua Assimp rồi nhập và kiểm bằng Craftland Studio. Trong phiên này chưa có kết nối Tripo và chưa tìm thấy Blender. [Mã nguồn và cách chạy lại](../../../RedSignalV2/README.md) · [Danh sách vấn đề từ ảnh gốc](kien-truc.md). Không sửa trực tiếp dữ liệu scene, không dùng Computer Use.

## Nguồn đối chiếu thiết kế

- Dùng đồ vật và cấu trúc còn lại để người chơi nhận ra công năng ban đầu của nơi vừa sơ tán. [Phỏng vấn đạo diễn Resident Evil 2 trên PC Gamer](https://www.pcgamer.com/the-making-of-resident-evil-2-remakes-raccoon-city-police-department/).
- Đối chiếu hướng xe ra vào, kho thiết bị và đường giao nhận của chợ. [WBDG về trạm cứu hộ](https://legacy.wbdg.org/building-types/community-services/fire-station) · [FAO về mặt bằng chợ](https://www.fao.org/4/y4851e/y4851e09.htm).
- Tách khu xếp hàng, khu ngồi và đường đi qua sảnh. [Network Rail về thiết kế nhà ga](https://www.networkrail.co.uk/wp-content/uploads/2024/07/NR-GN-CIV-100-02-Station-Design.pdf#page=77).
- Phân biệt dải đi bộ với vùng đặt đèn, cây và ghế. Chọn vị trí nhà chờ sao cho người chờ nhìn ra đường. [NACTO về vỉa hè](https://nacto.org/publication/urban-street-design-guide/street-design-elements/sidewalks/sidewalk-zones/) · [NACTO về điểm dừng xe buýt](https://nacto.org/publication/urban-street-design-guide/street-design-elements/transit-streets/bus-stops/).

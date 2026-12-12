# RedSignal · Sân trạm cứu hộ A

[Ảnh theo góc đã gửi](current.jpg) · [Trên cao](north.jpg) · [Toàn khu và cả hai lô](area.jpg) · [Lối qua đường](garage.jpg) · [Ngã rẽ vào chợ](junction.jpg) · [Từ phía tây](west.jpg)

## Thay đổi

- Gara đã dời về phía nam 38 m. Giữ nguyên nhà, điểm sinh, vị trí xe cứu thương và tọa độ ngang của lều. Nối sân gara mới từ mép cửa Z −144 tới vỉa V17 tại −140,06. Sửa hai khe rộng 2 và 6 cm.
- Dùng lô cũ làm sân tiếp nhận, có một làn công vụ đi về phía bắc, ô xe cứu thương, vạch đi bộ, điểm giao nhận và đường dẫn sang chợ. Dời hai hàng rào vào mép sân. Chỉnh độ cao lều, cáng và hai kiện hàng. Lát lối đi phía đông và nối với vỉa hè có sẵn.
- Sau lượt kiểm thứ nhất, dời xe đẩy 77 cm khỏi lối cáng và rút ngắn bồn cây 2,72 m để mở khoảng thông ngang sang văn phòng. Hoàn thiện phần nền sát chợ và bổ sung vạch qua làn xe ở điểm rẽ.
- Dùng lại vật liệu RS35District, thay mesh của Move01. Giữ 2.016 đối tượng trong scene, không tính nút gốc. Sửa 20 đối tượng hiện hữu. RS45StationTrim là mesh cuối cùng, có 3.971 tam giác và 24 hộp va chạm. Bản thử RS44 không được đặt thêm trong scene.

## Kiểm tra

Đối chiếu 13 góc trước và sau bằng camera MCP, thêm 4 ảnh kiểm riêng ở [lối cáng](stretch.jpg), [đầu đường](northEnd.jpg), [lối sang văn phòng](sidewalk.jpg) và [điểm sinh trong gara](inner.jpg). Ảnh giữ nguyên ký hiệu của Studio. Lúc kiểm, giao diện từng hiện cờ All teams ở lô cũ dù ba SpawnBox đã ở Z −153,2. Sau khi Studio nạp lại, kiểm tra bằng ảnh từ lô cũ và từ trong gara.

| Phép kiểm | Kết quả |
| --- | --- |
| Bảy vùng nền, lưới cách nhau tối đa 10 cm | Không còn mẫu chỉ chạm lớp nền thô trong các vùng đã đo |
| Bảy đường kiểm ở giữa và hai bên | 21 lượt, 3.459 mẫu, không phát hiện chặn lối. Chênh cao lớn nhất giữa hai mẫu liền kề 8,1 cm |
| Tuyến qua chợ và tuyến đại lộ | 219,99 và 235,44 m từ cổng tới sảnh, giữ nguyên tim hai tuyến |
| Định hướng | Tia nhìn đến đèn mái thông ở gara và điểm hội, khuất trong chợ |
| Kiểm công trình | 48 phép kiểm đạt |
| Build Release | Thành công. Năm truy vấn lỗi build, editor, resource, client và server trả về rỗng |

Phép kiểm mặt nền đo mặt đỡ từ hộp va chạm và dữ liệu mặt đường lưu trong bộ QA, dùng mốc cao 0,026 m để phân biệt với nền thô ở 0,025 m. Các vùng mẫu có thể chồng nhau. Phép kiểm lối đi dùng bán kính 0,3 m và cao 1,78 m. Kết quả chỉ áp dụng cho các đối tượng có dữ liệu va chạm hoặc đã đo hình học. Đây là kiểm tra editor và dữ liệu hình học. Chưa chạy Play 1 Client hoặc đo Cost, FPS.

[Dữ liệu kiểm tra](kiem-tra.json) · [Bản chụp scene, ca kiểm và log](mcp.zip). Có thể chạy lại từ gốc repo bằng `python -B RedSignalV2/tools/apron_qa.py --archive`.

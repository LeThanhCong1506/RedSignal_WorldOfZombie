# Màn 1 · Mối nối đường và vỉa hè

Đã lưu scene qua Craftland Studio MCP và build release thành công. Phép kiểm dùng cả diện tích đa giác, cạnh tiếp giáp và cao độ mặt va chạm. Ảnh đối chiếu chụp từ camera editor.

| Phép kiểm | Trước khi sửa | Sau khi sửa |
|---|---:|---:|
| Khe giữa các mảng vỉa thuộc phạm vi khảo sát, rộng 6–10 cm | 79 | 0 |
| Cặp mặt đường có diện tích chồng lên nhau khi nhìn từ trên | 138 | 0 |
| Cặp mặt vỉa phẳng có diện tích chồng nhau | 27 | 0 |
| Cặp nền đường và mảng vỉa có diện tích chồng nhau, kể cả phần nền khuất | 25 | 0 |
| Điểm bị vỉa lấn trong 85.250 mẫu lòng đường | 48 | 0 |
| Độ chênh lớn nhất tại hai mép của 19 dốc cũ, 266 phép đo | 9,29 cm | 0,30 cm |

## Những chỗ đã sửa

- Ghép kín khoảng 10,25 m² khe vỉa thật ở các góc phố. Giữ các cửa mở tại hẻm và đầu vạch sang đường.
- Cắt phần chồng ở các nút giao, làm thoải chỗ chuyển cao độ và bổ sung hình va chạm cho 11 lối có mặt lát ở công viên và dọc dãy phố phía nam.
- Ẩn phần mặt phụ rộng 6 m² của V16 và tắt va chạm ở phần này. V17 và V18 đã phủ kín vị trí đó. Đối tượng gốc vẫn có trong scene.
- Chỉnh 13 dốc hiện có. Năm chỗ hai dốc gặp nhau đã được chia lại mặt, hai mép dốc ở đường gom được cắt về ranh mặt nhựa, và đầu dốc trước sảnh B đã được cân với chiếu nghỉ.

## Kết quả sau khi đọc lại scene

Đã đối chiếu 85 tuyến. Trong 234 đoạn và 85.250 điểm đo ở tim đường cùng bốn dải hai bên, tất cả đều có mặt đường. Phép trừ đa giác theo toàn bộ bề rộng thiết kế cũng không tìm thấy phần diện tích thiếu mặt đường. Dọc các cạnh chung giữa những mảng khác nhau, đã so hai đầu và trung điểm của 475 đoạn tiếp giáp mặt đường và 216 đoạn tiếp giáp vỉa. Sai khác cao độ hình học dưới 1 mm tại những điểm này.

Tất cả 140 đầu vạch đều còn thoáng trong cửa rộng 2,80 m và sâu 1,16 m phía sau mép đường. Dọc bảy đường đo ở mỗi đầu vạch, chênh cao lớn nhất là 1,81 cm giữa hai mẫu cách nhau 3,75 cm. Đây là hai phép đo khác nhau với phép kiểm chênh cao ngay tại mối nối của 19 dốc cũ.

Số cặp chồng là số cặp đối tượng có phần diện tích chung, một giao lộ có thể có nhiều cặp. Bảng theo tuyến có thể đếm cùng đoạn cho hai tuyến cùng đi qua đó. Bản kê hình học lưu các ID và mặt trên đã đối chiếu với mesh render và mesh va chạm của Studio.

Trong thời gian đo, scene có thêm 27 mesh chi tiết đường phố RS29. Studio xác nhận chúng thuộc bộ DistrictDetails và không có hình va chạm. Các số liệu đi lại ở trên tính các bề mặt có va chạm.

Ở góc phía đông, mặt lát đã hiển thị lại sau khi gán lại mesh và vật liệu. Đã chụp gần từng dốc sau khi lưu và build. [Ảnh 13 dốc đã sửa](13-doc-sau-khi-sua.jpg)

Đã kiểm trong editor. Lượt này chưa đi thử bằng nhân vật trên client.

[Ảnh đường và vỉa trước/sau](duong-va-via.jpg) · [Ảnh dốc trước/sau](doc-va-sanh-b.jpg) · [Bảng 85 tuyến](85-tuyen.csv) · [79 khe vỉa](79-khe-via.csv) · [266 phép đo tại 19 dốc](19-doc-cu.csv) · [Bản kê hình học phục vụ đo lại](hinh-hoc-kiem-chung.json.gz)

## Độ nét vạch qua đường V26

Ở ảnh từng dùng trong báo cáo, phần chuyển từ tối sang sáng ở mép vạch rộng 6,1 px. Khi tắt riêng mặt đường V26, kết quả đo vẫn là 6,1 px. Sau khi gán lại mesh chi tiết cùng vật liệu đường, con số về 2,3 px, bằng ảnh trước khi sửa mối nối nếu làm tròn đến một chữ số thập phân. Phép đo lấy trung vị trên 14 mép vạch, ở khoảng 20–80% độ sáng cục bộ.

Ảnh cuối được chụp trong Studio sau khi lưu. Kết nối MCP hết thời gian chờ ở bước kiểm lại sau build. [Ảnh đối chiếu ở tỷ lệ 1:1](v26-do-net.png)

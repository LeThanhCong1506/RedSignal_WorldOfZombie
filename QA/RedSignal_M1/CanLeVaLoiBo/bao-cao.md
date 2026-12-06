# Màn 1 · Kiểm tra mặt đường và lối bộ

Bản release của RedSignal đã build thành công sau lượt sửa cuối. Các phép đo dưới đây dùng scene đọc lại qua Craftland Studio MCP, hình học của những mesh đã gán và camera của editor.

| Nội dung kiểm tra | Kết quả |
|---|---|
| 85 tuyến, chia thành 234 đoạn | Có mặt đường va chạm tại toàn bộ 85.250 điểm. Trong phạm vi quét, 0 điểm bị vỉa cao lấn. |
| Liên tục theo chiều chạy | 1.170 đường đo liên tục, gồm tim đường và bốn đường lệch sang hai bên. Không có khoảng hở lớn hơn 2 mm dọc những đường đo. |
| 302 mảng vỉa, lối bộ và bó vỉa | 274 dải phù hợp để đo song song với mép đường, tổng cộng 20.706 mẫu. Tất cả nằm trong ngưỡng lệch 10 cm. Các chiếu nghỉ, chỗ giao và lối bộ độc lập được kiểm tra theo vị trí thực tế. |
| 70 vạch sang đường, 140 đầu | Trước khi sửa có 48 đầu bị vỉa cao lấn một phần. Sau khi sửa, cả 140 cửa mở rộng 2,80 m đều thông trên vùng kiểm tra sâu 1,16 m phía sau mép đường. |
| Cao độ tại 140 đầu vạch | Đo dọc 7 đường trên mỗi đầu, cách nhau 3,75 cm giữa hai mẫu liên tiếp theo chiều đi. Chênh cao lớn nhất trên các mặt va chạm sau khi chỉnh là 1,81 cm, so với 30,2 cm khi thiếu mặt chuyển dốc. |
| 19 dốc bộ hành cũ | Đo 114 điểm tiếp giáp, kể cả các góc nối hai dốc vuông. Chênh lớn nhất 3,74 cm ở biên tiếp giáp. |

## Những chỗ đã sửa

1. Khép khe hở lớn nhất 1,50 m dọc V11 và khoảng 0,32 m tại các đoạn thu hẹp V09, V13. Giữ mép vỉa phía mặt tiền và chỉnh mép giáp nhựa theo bề rộng đường.
2. Xén góc lấn vào lối sang đường, kể cả sáu góc hẹp ở ba dải vỉa mặt tiền phía bắc. Tổng cộng 57 mảng vỉa hiện có đã được chỉnh qua các lượt. Mặt va chạm dùng cùng mesh với mặt vỉa đã sửa.
3. Thu những mảng vỉa cũ lấn lòng đường ở phố phía đông, tây, khu tháp và miệng hẻm sau chợ. Hai tuyến M10 và M38 dùng chung một phần mặt đường. Đo theo mép ngoài của phần đường nối nhau tại đây.
4. Tạo mặt chuyển dốc ở 140 đầu vạch, gộp thành 11 đối tượng tĩnh. Chỉnh lại nơi hai mặt dốc gặp nhau và nối lại sáu chỗ phía bắc sau lượt cắt vỉa cuối cùng.
5. Kiểm lại theo hai kích thước đã đổi trong scene. M01 kết thúc tại Z = 20,50 m, nơi bắt đầu lối bộ trước sảnh B. Đường dịch vụ M04 rộng 5,03 m và có tim tại Z = 43,485 m.

## Ảnh và bảng đo

- [Ảnh trước và sau ở ba đầu vạch](doi-chieu-giao-lo.jpg)
- [Ảnh trước và sau tại V11, V09 và ở tầm mắt](doi-chieu-via.jpg)
- [Toàn quận và sơ đồ mạng đường](toan-quan.jpg)
- [Bảng 85 tuyến](85-tuyen.csv), [bảng 140 đầu vạch](140-dau-vach.csv) và [bảng 19 dốc cũ](19-doc-cu.csv)

Một đoạn chung của hai tuyến xuất hiện ở cả hai dòng tương ứng trong CSV. Tổng toàn quận tính mỗi đoạn một lần. Ô để trống trong cột đo song song có nghĩa là phép đo đó không áp dụng hoặc chưa gán được một dải vỉa song song cho tuyến.

Đây là QA hình học, va chạm và ảnh editor. Chưa đi thử bằng nhân vật trong client ở lượt này. Cost 47.325/50.000 là số người dùng gửi trước đợt chỉnh, chưa có số hiển thị mới sau build.

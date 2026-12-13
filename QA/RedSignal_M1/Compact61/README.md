# RedSignal · Kiểm tra tối ưu sau khi cập nhật tuyến

[Xem 28 cặp ảnh trong Studio](index.html) · [Số liệu](kiem-tra.json) · [So sánh riêng phần mỹ thuật](../Route60/index.html)

| Chỉ số | Trước | Sau |
|---|---:|---:|
| Đối tượng trong scene | 2302 | 2058 |
| Đối tượng hoạt động | 2278 | 2034 |
| Phần kiến trúc tĩnh được gộp | 283 | 39 |
| Khối va chạm thuộc các phần này | 83 | 83 |
| Mục va chạm trên toàn scene hoạt động | 1.752 | 1.752 |
| Tam giác của phần gộp | 3.396 | 3.396 |

Bảy vật liệu một màu được giữ lại. Đối chiếu tọa độ, hướng và kích thước toàn bộ các hộp va chạm trước khi dọn phần trùng. Bật ClassicBatch cho 154 phần đường và 144 phần mặt nhà. Các mô hình này giữ nguyên ID, lưới, vị trí và va chạm. Giữ riêng các cửa, bảng tầng, cầu dao, điểm xuất phát và mô hình có logic riêng.

So 30 vị trí camera. Ảnh cao 253 m bị sương che và một góc bàn trực bị biểu tượng Studio che nên không dùng làm bằng chứng chất lượng. Trong bộ ảnh có các góc ở hai sân đáp, trong nhà và trên đường. Các ảnh đối chứng dùng lại khung hình đã chụp ngay sau khi tăng mật độ xe ở những góc có tọa độ trùng khớp. Sau bước dọn, chụp lại chín góc và kiểm tra scene đã lưu.

Rà 85 tuyến, 234 đoạn, 140 đầu lối qua đường, 10 đội hình, 120 phép kiểm cửa thang máy và 28.256 điểm trên sân, dốc, vành tháp. Build Release thành công. Không thấy lỗi trong năm nhóm log khi kiểm tra. Chưa chạy Play 1 Client, chưa đo FPS hay Cost. Không thể xác nhận mốc 35.000 bằng số lượng đối tượng.

# RedSignal · Từ Meridian đến tháp D

[So ảnh bằng thanh kéo và xem đường đi](index.html) · [Video đối chiếu 42 giây](doi-chieu.mp4) · [Dữ liệu QA](kiem-tra.json)

Bản lưu ngày 13/12/2026 trên Empty Map. C là Meridian. D là tháp cứu hộ phía bắc. Tên kỹ thuật cũ của một số mô-đun vẫn chứa chữ C để giữ liên kết với scene.

## Từ mái C đến D2

Từ chân thang phía sau Meridian, qua vạch sang đường và trạm sơ tán tới lối lát đá. Đi chếch sang phải, để hồ tưởng niệm ở bên trái và theo dải viền sáng tới sảnh. Bên trái sảnh có điểm tìm người thân, bảng thông báo và hành lý bỏ lại. Các đường nhánh nối lại với lối công viên cũ.

| Đo trong Studio | Trước | Sau |
|---|---:|---:|
| Tâm thân tháp D trên mặt phẳng X, Z | 14,0 / 84,0 | 25,3 / 107,6 |
| Từ tâm sân C đến trục D theo đường thẳng trên bản đồ | 57,8 m | 83,9 m |
| Từ chân thang C đến tâm cabin tầng trệt theo lối thiết kế | 73,4 m | 101,7 m |
| Số vật thể đang hoạt động theo dữ liệu scene | 2.032 | 2.030 |
| Số đối tượng hiển thị dưới dạng mesh | 1.638 | 1.636 |
| Tam giác ở các mesh tự dựng đo được | 392.626 | 398.817 |

Thân tháp đã dời 26,2 m về đông bắc và nâng chân đế 8 cm theo nền lô mới. Các đai ngang đi theo tháp. Nền một lô khác trước đó ghép chung với đai được tách riêng, giữ nguyên tọa độ, vật liệu và va chạm. Hai cabin, các cửa và bảng tầng giữ nguyên định danh. Mái D có một sân đáp rộng 15,64 m. Vòng vàng phẳng là vạch đáp quanh chữ H. Đài tròn, cột và sàn nhô cũ đã được gỡ khỏi phần hiển thị và va chạm.

## Những vòng kiểm tra chính

1. Đối chiếu hiện trạng với lần lưu trước và ghi lại 47 góc máy. Xác nhận đúng lô đã dọn, gỡ phần cửa hàng sót lại trước lối mới.
2. Thử đường đi giữa và hai bên. Dời các trụ đèn và chân mái che vướng đường nhánh. Đo lại 19.579 điểm dọc tám đoạn, gồm cả thang từ C, sân trước, hai nhánh quanh hồ và lối ra mái D.
3. Kiểm tra 120 lượt cắt ngang hoặc đi qua hai ngưỡng cabin trên dữ liệu va chạm. Chênh cao lớn nhất 2,5 cm. Dải kiểm tra từ cabin trên rộng 1,92 m và cao thông thủy tối thiểu 2,43 m.
4. Kiểm tra 48.790 điểm trên mô hình va chạm sân và cửa ra. Vùng giữa rộng 14 m không có vật cản trên đầu. Sau khi Studio nạp xong, đo trực tiếp 625 điểm trên sân và 444 điểm dọc công viên, bao gồm hai chỗ nối nền.
5. Chụp lại các góc ban đầu sau lần build đầu. Sửa lớp nền xuyên lên dốc ở đầu công viên, nối vỉa hè hông đông, đặt ghế dọc kính và giảm bớt mặt khuất trong tán cây. Sau build thứ hai, mở lại scene và chụp 24 góc đối chiếu cùng năm góc bổ sung.
6. Chạy lại các kiểm tra trên 85 tuyến đường, 234 đoạn, 140 đầu đường, 24 phép kiểm kiến trúc cũ và 10 lượt mô phỏng đội hình qua chợ và đại lộ. Số xe và trang trí được đối chiếu trong phạm vi khảo sát trước khi kéo dài đường C–D. 91 bài kiểm tra tự động đã qua.

## Hiệu năng và giới hạn

Bốn phần sửa sau lượt chụp đầu giảm từ 12.675 xuống 10.996 tam giác. Năm cụm tĩnh dùng chế độ ClassicBatch. Lớp lát sửa lại dùng chung vật liệu và ảnh bề mặt với công viên. Toàn đợt tăng ròng 6.191 tam giác trong nhóm mesh đo được, khoảng 1,58%. 1.217 mesh khác chưa có số tam giác trong bộ đo. Có thêm một bộ texture dùng chung. Mức Cost 35.000/50.000 và FPS vẫn cần số đo từ Studio hoặc client.

Hai lần build thành công. Các mục log lỗi editor, tài nguyên, build, client và server đều trống tại thời điểm lấy mẫu. Camera và phép đo trên scene chưa xác minh giới hạn di chuyển của nhân vật ở lô phía bắc. Chưa chạy Play 1 Client trong đợt này. Chức năng di chuyển giữa hai cabin, bộ đếm 20 giây và chuyến bay vẫn thuộc phần gameplay về sau. Video là chuỗi ảnh so sánh trong editor. Lưới trắng và các vòng xanh trong một số ảnh thuộc lớp hiển thị của Studio.

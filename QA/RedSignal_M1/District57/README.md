# RedSignal · Màn 1 · Kiểm tra toàn quận

Bản lưu trên Empty Map có 2.245 đối tượng tính cả gốc scene. Các thay đổi được thực hiện qua MCP của Craftland Studio. Không dùng Computer Use.

[Mở thư viện 168 cặp ảnh](index.html) · [Video đối chiếu 48 giây](doi-chieu.mp4) · [16 góc toàn quận](toan-quan.jpg) · [Dữ liệu kiểm tra](kiem-tra.json)

Video ghép 16 cặp ảnh tĩnh từ camera Studio. Các cặp giữ nguyên vị trí, hướng và kích thước ảnh. Ánh sáng, sương và lớp chỉ dẫn của editor có thể khác giữa các lần mở. Ảnh đường phố và ảnh trên cao dùng mốc khảo sát vòng 56. Một số thay đổi trong các cặp này đã xuất hiện từ đợt đó. Ảnh trong nhà, dãy phố và rìa quận dùng mốc đầu vòng 57. Riêng ảnh quầy tính tiền dùng mốc ngay sau khi quầy hiện lại. Ảnh gốc cây dùng mốc đã thêm đất và lá, trước khi hạ rễ. Ảnh trước ở một số phòng thiếu đồ thư viện do Studio chưa hiển thị đủ khi mở lại. Không tính những đồ được hiển thị lại là model mới.

## Những chỗ đã sửa và cách kiểm tra

| Lượt | Phát hiện và xử lý | Kết quả |
| --- | --- | --- |
| 1 · Mở lại bản đã lưu | So 2.201 đối tượng với mốc trước. Đối chiếu màu sàn, bầu trời và đồ thư viện. | Build và làm mới tài nguyên đã khôi phục nền trời nhiều mây, quầy và thiết bị trong ảnh. Không xác định được nguyên nhân sâu hơn của lỗi hiển thị khi khởi động. |
| 2 · Mặt đường | Rút tấm lát sát M10, bù hai khe bằng đoạn nối chữ L. | Hai phần trùng 36,49 và 3,89 m² đã hết. Kiểm tra 806 điểm tiếp giáp và 2.821 điểm bên trong miếng nối. |
| 3 · Cổng ga và biển | Thêm mặt dốc va chạm rộng 6 m cho độ chênh 6,25 cm ở V27. Dịch chân và nâng mép dưới hai biển trên M06. | 4.819 điểm trên dốc khớp hai mặt nền. Hai đội hình từng vướng đã qua được phép thử hình học. 11 mẫu vạch cũ ở V27 nằm dưới sàn ga, 63 mẫu vạch trên mặt sân đều hiện diện. |
| 4 · Nội thất và kiến trúc | Bổ sung đồ trực ca, tủ cứu thương, hàng mua dở, khay hồ sơ, dấu giày lên thang, biển hỏng thang máy và dấu ngừng đón khách. Chỉnh 47 ô cửa trên sáu tòa phía tây và nam theo nhịp sáu ô mỗi mặt. | 48 phép kiểm lối đi và hướng nhìn trong công trình đạt. Biển B-07 ở đầu thang được kiểm lại sau khi làm mới liên kết hiển thị. |
| 5 · Hè và xe | Kiểm tra 170 vị trí cây hoặc cột đèn, 58 xe thuộc 23 cụm và cửa xe mở. Rà lại rễ cây trên ảnh, hạ hai lần cùng 14 gốc. | 3.546 điểm kiểm chân đế và 464 điểm kiểm lốp xe. Kiểm tra riêng [7 chân đèn và 3 điểm gần lối qua đường](chan-den.jpg), [14 gốc cây](goc-cay.jpg). |
| 6 · Cảnh đường phố | Đặt 117 vũng nước, 128 mảng nhựa vá, 32 vệt phanh và 14 cụm hành lý, vật tư hoặc cọc đổ trên 67 tuyến. Giữ các đoạn yên tĩnh để người chơi nhận ra điểm ùn xe. | Rà 85 tuyến, 234 đoạn, 140 đầu vạch sang đường. 86.755 điểm trên đường và 28.420 điểm gần lối qua đường đều có nền theo mô hình đo. 14 cụm mới tách khỏi xe, cửa xe, lối nhiệm vụ và vùng sang đường. |
| 7 · Góc khuất | Xem ảnh sau, bổ sung đường giao nhận M16, hai hẻm phía tây, lan can kè và 12 khối hậu cảnh ở góc quận. | Chụp lại M16, khu kè, góc cầu vượt và hẻm. Xem [ảnh kiểm tra bổ sung](kiem-lai.jpg). Phần sau lan can chỉ là cảnh xa. |
| 8 · Xác minh bản lưu | Build lại và đọc lại scene. So liên kết, vật liệu, nhóm va chạm, đường đi và ảnh các điểm đã chỉnh. | 85 tuyến có ảnh đối chiếu, gồm đủ 47 tuyến thiếu ảnh ở lượt trước. Camera chụp thêm 16 ô trên cao. Kiểm tra bề mặt bằng cao độ Studio khớp tên 64/64 mesh cần đo. |

## Đường đi và giới hạn kiểm chứng

Hai đường kiểm tra từ gara dài 219,99 m qua chợ và 235,44 m men đại lộ. Hình học cho thấy đèn mái nhìn thấy từ gara, khuất khi vào chợ và hiện lại ở điểm hội. Dùng 8.851 mẫu đường đi và thêm 51.176 mẫu cho hai tuyến với năm đội hình mỗi tuyến. Mỗi lần mô phỏng bốn vị trí người chơi và bốn vị trí bám theo. Cả 10 trường hợp qua được phép kiểm tĩnh. Phép đo mặt đất chỉ ghi nhận mặt đầu tiên đúng tên, không suy ra toàn bộ lưới va chạm từ một điểm. Trong 64 mesh này, 63 nằm ngoài phạm vi thử hai tuyến và một tấm lát dùng hình học đối chiếu của bản cùng mẫu.

Ba điểm xuất phát vẫn giữ cờ `IsMovementLocked` có sẵn. Cần chơi thực tế để xác định thời điểm mở khóa, hoạt động của cầu dao, cửa cuốn, va chạm động và hành vi zombie. Chưa chạy phiên Play mới trong đợt này. Nhật ký trống trong lần đọc qua MCP không xác nhận gameplay.

## Ngân sách hiển thị

- 70 mesh cũ đã bỏ 9.828 tam giác bị che và giảm 27.001 đỉnh trong tệp nguồn. Tọa độ, khung bao, vật liệu và va chạm của các nhóm đó được giữ nguyên.
- 365 đối tượng tĩnh đã bật ClassicBatch. Chưa có số lệnh vẽ thực tế từ thiết bị.
- 44 nhóm chi tiết mới dùng chung một vật liệu mới với một ảnh 2.048 × 2.048. Các nhóm hẻm, kè và hậu cảnh dùng lại chính ảnh này.
- Tổng phần có dữ liệu hình học đối chiếu tăng từ 312.304 lên 330.343 tam giác, tăng 5,78%. Phạm vi này không bao gồm toàn bộ vật thể thư viện. Chưa đo Cost, FPS hoặc thời gian khung hình thực khi chơi.

Các biển chữ lớn “All teams”, biểu tượng âm thanh, vòng xanh và lưới trắng trong một số ảnh thuộc giao diện Studio. Thư viện mở cục bộ kèm thư mục `views`.

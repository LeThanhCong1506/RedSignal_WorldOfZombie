# RedSignal · Kiến trúc, vỉa hè và đường vào nhà

Ngày 06/12/2026. Bản release của màn 1 được dựng trên Empty Map trong project `RedSignal_WorldOfZombie`. Ảnh trong báo cáo lấy từ camera Craftland Studio qua MCP. Video dài 24 giây, ghép các góc trước và sau tại cùng vị trí. [Video đối chiếu](doi-chieu-editor.mp4) · [Toàn quận từ trên cao](toan-quan.jpg)

Từ phía gara có thể thấy các dãy nhà thấp ở tiền cảnh và cụm tháp phía sau. Ảnh góc nghiêng đặt bản quy hoạch ban đầu cạnh bản bàn giao. Sơ đồ sáu ô ghi vị trí đứng ở ô liền trái ô vàng. [Góc gara nhìn về tháp](skyline.jpg) · [Sơ đồ sáu ô và hướng nhìn](../SauOPho/01-mat-bang-sau-o.jpg)

## Công trình và đường phố

| Vị trí | Quan sát ban đầu | Phần đã sửa và cách kiểm |
|---|---|---|
| Nhà phố và cao ốc | Nhiều thân nhà có mặt đứng phẳng, tầng trệt thiếu cửa và mép mái mỏng. | Đổi vật liệu cho 102 thân nhà, sửa gờ mái, thêm 56 cửa mặt phố. Bố trí 12 ban công ở 10 tòa, 5 mái đón và đường thoát nước tại gara và chợ. Cửa trang trí trên nhà cảnh là cửa đóng. Các lối làm nhiệm vụ vẫn đi qua gara, chợ và tòa B. [Ảnh trước và sau](kien-truc.jpg) |
| South Market Court | Thân tòa bắt đầu ở cao độ 19,00 m, trong khi mặt đỡ bên dưới kết thúc ở 18,41 m. | Thêm gối đỡ cao 0,61 m, chồng 1 cm vào hai khối. Kiểm đáy thân tại tâm và bốn hướng, kiểm đủ bốn mép của 102 cặp thân–mái. [Cận khớp nối](kien-truc.jpg) |
| Công viên, phố có mái hiên, lối gara và đường gom | Có mảng lát trùng nhau, mối nối cao thấp và tám góc ngoài lệch 0,50 m. | Chỉnh 61 góc, tắt bốn dải lát trùng trong công viên, căn đầu lối đi sát mép đường và bỏ bậc lệch 13 cm cạnh mái hiên. [Ảnh ở tầm phố](via-he.jpg) |
| Chiếu nghỉ tòa B | Một bức tường phía sau khung cửa sổ chắn tia nhìn tới đỉnh tháp C. | Hạ đỉnh tường xuống 5,98 m. Từ điểm nhìn ở cao độ 3,88 m thấy chóp tháp qua cửa sổ. Phần thân thấp vẫn khuất sau bậu. Đã chụp cùng góc rồi kiểm lại bằng tia nhìn. [Ảnh trước và sau](chieu-nghi.jpg) |
| Điểm sang đường V21a phía nam chợ | Một góc nhà lấn 0,065 m² vào vùng người đi bộ bước lên vỉa. | Thu mặt bên của thân và mái vào 0,52 m. Mép thân cách vùng bước lên vỉa 9 cm. Đã kiểm lại hình học của cả 140 đầu sang đường và cả 19 dốc. [Góc nhà tại V21a](goc-v21a.jpg) |

## Các lượt kiểm trên bản bàn giao

| Lượt | Phạm vi | Kết quả |
|---|---|---|
| 1 | Mặt đường toàn quận | 85 tuyến nguồn chia thành 234 đoạn. Cả 85.265 điểm lấy mẫu đều có mặt đường đỡ. Kiểm thêm 1.170 đường dọc liên tục qua năm vị trí ngang mặt cắt. Không phát hiện khoảng đứt lớn hơn 2 mm trong dữ liệu hình học. [Danh mục 234 đoạn](../HoanThienMangDuong/234-doan.csv) |
| 2 | Vỉa hè và điểm sang đường | 122 mảng lát có collider. Cả 19 dốc khớp cao độ thiết kế ở hai đầu. Trong 140 đầu sang đường, phép kiểm không thấy mảng vỉa chặn lối. Đã kiểm riêng phần tòa nhà lấn vào chỗ tiếp đất ở V21a. [Kết quả đo](ket-qua-kiem-tra.json) |
| 3 | Mặt đứng, bốn phía và mái | Đo 102 cặp thân–mái. Chụp bốn phía và mái cho sáu tòa đại diện gồm Chợ Minh An, cánh đông tòa B, gara A, Cour 4 Garden, phòng khám và cao ốc Exchange. [Sáu tòa ở năm góc mỗi tòa](bon-mat-va-mai.jpg) |
| 4 | Nội thất nhiệm vụ | Kiểm gara, Chợ Minh An, sảnh B, phòng bảo vệ và buồng thang. Mỗi nơi có góc vừa bước vào, bốn hướng từ giữa phòng, góc trần và góc quay ra cửa. [Ảnh bên trong](noi-that.jpg) · [Ảnh gốc của 65 góc trong và ngoài](anh-kiem-tra-65-goc.zip) |
| 5 | Di chuyển và định hướng | Hai tuyến gara–sảnh dài 178,1 m qua chợ và 190,7 m men đại lộ. Với dữ liệu va chạm và cửa cuốn mô phỏng ở vị trí mở, cả 5.305 điểm trên 15 đường thử đều đi qua. Dữ liệu cửa đóng chặn hai đường thử có cắt qua lá cửa ngay đúng vị trí. Đèn B đọc được từ gara, khuất ở chợ và xuất hiện lại tại ngã tư. [Chiếu nghỉ nhìn ra tháp](chieu-nghi.jpg) |
| 6 | Tối ưu và đóng gói | Gộp 212 mảnh trang trí thành 64 mesh, giảm 148 thực thể. Đọc lại vật liệu và khung bao từng nhóm trong Studio. Các mảnh được gộp đều không có hình va chạm riêng. Gối đỡ, sàn, tường và các collider nhiệm vụ được giữ độc lập. [Kết quả build và dữ liệu kiểm tra](ket-qua-kiem-tra.json) |

## Ngân sách và trạng thái chơi thử

Ảnh Studio người dựng gửi hiển thị **47.710/50.000 Cost**, còn **2.290** tại thời điểm chụp. Sau ảnh này, đã lưu dự phòng và dọn 100 cụm cây, hàng rào cây và đá đã tắt từ bản quy hoạch cũ. Lần tối ưu vạch sơn từng tắt nhầm 41 đoạn đường và 128 mảng lát vì các ID cũ đã được tái sử dụng. Đã khôi phục 169 thực thể và vật liệu của ba trục đường, đọc lại trạng thái và kiểm lại mặt đường trước khi build. [Ảnh Cost](cost-studio-47710.png) · [Bản dự phòng cảnh cũ](canh-cu-du-phong.json) · [Các mảnh trước khi gộp](chi-tiet-truoc-khi-gop.zip)

Studio đã đóng gói thành công `Temp/Build/FEUserLevelData.bytes`. MCP trong phiên này cung cấp camera editor và lệnh build. Số Cost sau tối ưu, va chạm bằng nhân vật, kích hoạt cầu dao, co-op và FPS còn cần kiểm trong Studio hoặc client. Hai mẫu FBX dùng để thử nhập và đo trục được lưu trong thư viện. Scene sử dụng mesh từ `RS26_DistrictArchitecturalDetails.fbx`.

# RedSignal · QA môi trường màn 1

Bản này ghi thời điểm trước khi phủ bốn mép và nâng cao ốc. [Xem bản dựng toàn Empty Map và năm nhà thấp tầng](../ToanBanDo/QA.md)

Ngày 06/12/2026 · Project `RedSignal_WorldOfZombie` · Scene `Assets/Scene/New Scene.scene` trên Empty Map. Studio đã lưu scene, trả về 2.217 entity trong lần đọc lại cuối cùng và báo build thành công. [Mặt bằng và hai tuyến](mat-bang.jpg) · [Video đối chiếu 39 giây](doi-chieu.mp4)

## Năm vòng kiểm trong Studio

Hai ảnh trên mỗi hàng dùng cùng vị trí và góc xoay camera. Cột trái ghi trạng thái trước thay đổi đang xét. Riêng ảnh ở ga, cổng và chiếu nghỉ ghi cả những lỗi phát hiện giữa các lượt sửa. Vòng màu xanh lục ở vài góc là đường hướng dẫn của editor. Video ghép từ các ảnh camera MCP.

| Vòng | Điều quan sát được | Đã sửa và kiểm lại |
|---|---|---|
| 1 · Toàn quận | Khi nhìn từ trên cao, cao ốc phía đông và phía tây cùng ngả xanh. Gara và đích đến nằm quá gần cho hai lộ trình khác nhau. | Đưa trạm ra phía nam, qua khu phố thấp tầng mới vào đại lộ. Giữ cụm văn phòng ở nút giao phía đông, khu công sở thấp hơn ở phía tây và công viên quanh tháp phía bắc. Thay vật liệu các khối cao tầng. Kiểm 45 mặt bằng preset tầng trệt với 26 đoạn đường theo hộp bao, không thấy nhà đè lên lòng đường trong tập đã đo. [Ảnh vòng 1](01-toan-quan.jpg) |
| 2 · Hai nhánh ở tầm mắt | Đường qua tiệm cần một cửa hàng có thể đi xuyên, có lý do để có cửa sau. Tuyến ngoài phố thiếu dấu chỉ về chốt. | Dựng lối qua Chợ Minh An với quầy, kệ và hàng còn sót. Cửa giao nhận mở ra hẻm có thùng giao hàng, máng xối gãy và vệt ẩm. Bốn xe trên tuyến ngoài phố dồn về chốt. Rà cả hướng đi và hướng quay lại. [Ảnh vòng 2](02-hai-tuyen.jpg) |
| 3 · Dấu sơ tán | Mặt tiền nhà ga mới che mất bảng chuyến cuối, hàng rào chìm vào nhà. Xe cứu hộ thiếu bánh. | Đưa bảng và giá đỡ ra phía người chờ, dựng cửa ga và xoay hàng rào về cửa. Từ bên kia phố đọc được giờ 23:40. Hoàn thiện bốn bánh xe, bàn trực và bảng phân ca ở sảnh văn phòng trưng dụng. [Ảnh vòng 3](03-so-tan.jpg) |
| 4 · Định hướng và đường đi của đội | Từ cổng, đỉnh tháp C lộ quá sớm bên cạnh đèn B. Ở ngã tư, mô hình người đi lệch phải 40 cm gặp hai bồn cây ở 32 vị trí lấy mẫu trên nhánh đại lộ. | Chỉnh chiều cao nhà phố giữa gara và C, thêm dấu thập ngay dưới đèn B. Đẩy cả bồn lẫn cây lùi 60 cm. Kiểm lại đường giữa và hai đường lệch 40 cm ở mỗi nhánh, không còn giao vật cản trong phép thử hình học. Đèn B nhìn thấy ở cổng, bị che ở trong tiệm rồi xuất hiện lại ở ngã tư. [Ảnh vòng 4](04-dinh-huong.jpg) |
| 5 · Chiếu nghỉ và sân đáp | Khe cửa sổ ở cầu thang quá hẹp. Từ mái nhìn về bên trái tháp còn lộ một dải nền cỏ trống. | Chỉnh mép trên và tấm che dưới cửa sổ. Kiểm tia nhìn từ chiếu nghỉ đến đỉnh C đi tới chóp tháp, còn tia hướng vào thân tháp gặp bậu. Bổ sung đường dạo, hàng cây và bụi thấp sau công viên. Từ sân đáp vẫn thấy tháp trọn theo chiều cao phía trên lan can. [Ảnh vòng 5](05-san-dap.jpg) |

## Cự ly và phép thử di chuyển

| Tuyến | Từ điểm xuất phát đến sảnh | Từ cổng đến ngã rẽ | Từ ngã rẽ đến điểm hội | Từ điểm hội đến sảnh | Tổng từ cổng |
|---|---:|---:|---:|---:|---:|
| Qua tiệm | 187,8 m | 34,8 m | 107,2 m | 36,1 m | **178,1 m** |
| Men đại lộ | 200,4 m | 34,8 m | 119,7 m | 36,1 m | **190,7 m** |

Đã đo theo đường đi gấp khúc trong dữ liệu scene MCP, làm tròn từng đoạn độc lập. Tổng từ cổng đạt hai khoảng thử trong plan. Đoạn riêng giữa ngã rẽ và điểm hội dài hơn dự kiến ở cả hai nhánh. Giữ cự ly này cho bản chơi thử để đo thời gian có giao tranh trước khi quyết định rút ngắn.

Đã thử hình học ở bước tối đa 16 cm với bán kính ngang xấp xỉ 30 cm và khoảng cao 1,78 m. Trên bốn đường giữa có 1.264 mẫu ở đại lộ, 1.188 mẫu qua tiệm, 490 mẫu trên thang chính và 369 mẫu trên thang thoát hiểm. Cả 3.311 mẫu đều tìm được mặt đỡ và không phát hiện vật cản theo các hộp va chạm được kiểm. Hai đường lệch sang hai bên bổ sung 4.913 mẫu trên hai nhánh qua phố. Khoảng cao nhỏ nhất ghi nhận là 2,43 m trên thang chính. Phép thử dùng lưới hộp có va chạm và hộp bao của những preset được nhận dạng; vật thể nghiêng và hình va chạm phức tạp cần đối chiếu với physics của client.

## Chẩn đoán cao ốc bị xanh

Rà năm họ `Skyscraper A–E`, gồm mẫu chân, thân và mái. Ở các tòa Exchange, Telecom, Civic Archive và những tòa dùng chung các mẫu này, kính, khung và mái xuất hiện xanh ngay dưới ánh sáng gần trung tính. Khi đổi điều kiện chiếu sáng và tắt sương để thử, màu ở các vùng mẫu hầu như giữ nguyên. Tại cùng một mảng mái, RGB trung vị từ ảnh editor là (183, 199, 223) ban đầu và (182, 198, 223) trong lượt thử. Sau khi thay bề mặt và trở về ánh sáng của scene, kết quả là (147, 145, 130). [Ảnh tầm phố, mặt bên và mái](06-vat-lieu.jpg)

MCP xác nhận preset thư viện ở chế độ chỉ đọc. Giao diện truy vấn không trả các slot, texture gốc hoặc thông số phản xạ bên trong preset. Có thể quy hiện tượng quan sát được cho cách preset hiển thị ở scene này. Chưa đủ dữ liệu để kết luận một texture, slot hay hệ số phản xạ cụ thể của preset bị sai.

Đã thử trên Civic Archive trước, sau đó phủ các module tại vị trí cũ bằng bề mặt sở hữu trong project. Tổng cộng 84 module dùng bộ mặt đứng, mặt bên và mái tương ứng. Khung dùng màu đá, bê tông hoặc kim loại. Kính giữ sắc lục hoặc xanh tối tùy tòa. Tách màu mái để ánh sáng không biến mái bê tông thành một mảng đồng màu với kính. Nhà ở thấp tầng được giữ bảng màu ban đầu.

## Build và playtest

Studio báo build thành công và tạo `Temp/Build/FEUserLevelData.bytes` trong project RedSignal. Đã biên dịch FC cho hai âm theo khoảng cách, bộ đàm gara và mô-tơ cửa cuốn. Các clip đã được đăng ký và gắn vào nguồn phát tương ứng.

Đợt này kiểm scene và camera qua MCP chạy nền. Chưa chạy client với đội ba người. Thời gian nhánh có zombie, va chạm giữa đồng đội, đường tìm lối của zombie, âm lượng nghe thực và FPS trên thiết bị đích còn chờ playtest. Mốc 60–90 giây cho chặng phố là mục tiêu thiết kế.

Bố trí đường chính, phố dân cư và lối giao hàng tham khảo vai trò sử dụng của từng loại phố trong hướng dẫn NACTO. Cách gom tháp cao ở trung tâm, giảm dần chiều cao ở rìa và tách phần chân, thân, đỉnh dựa trên hướng dẫn cao tầng của Toronto. [NACTO, Street Environments](https://nacto.org/publication/transit-street-design-guide/transit-streets/street-environments/) · [City of Toronto, Tall Building Design Guidelines](https://www.toronto.ca/city-government/planning-development/official-plan-guidelines/design-guidelines/tall-buildings/)

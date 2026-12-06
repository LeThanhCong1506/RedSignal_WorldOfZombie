# RedSignal · Toàn bộ Empty Map và tòa nhiệm vụ B

Bản môi trường màn 1 ngày 06/12/2026 nằm trong project `RedSignal_WorldOfZombie`, scene `Assets/Scene/New Scene.scene`. Studio đã lưu và build thành công. [Ảnh toàn quận](toan-quan.jpg) · [Mặt bằng đánh số năm căn nhà nhỏ](nam-can-nha.jpg) · [Video trước/sau](doi-chieu.mp4)

Bộ ảnh này lưu mốc năm nhà nhỏ để so sánh. Bản mới đã mở rộng ra sáu ô với 15 căn nhỏ, năm khối căn hộ và các lượt QA bên trong phòng. [Bản bàn giao mới nhất](../SauOPho/QA.md)

## Phạm vi và bốn mép

Catalog của Studio trả `mapId 32`, `mapSize 200`, `groundType none`. Các vùng và tuyến có tên trong catalog đều trống. Bốn mép **nền do project tự dựng**, tính theo cạnh ngoài của các mesh, nằm tại X = −196 và +196 m, Z = −182 và +210 m, làm tròn 0,01 m. Nền tạo hình rộng khoảng **392 × 392 m, tương đương 15,37 ha**. Raycast của editor gặp `EmptyScenePlane` tại cả bốn mép. Giới hạn nhân vật có thể đi tới trong client chưa được đo. Bản dựng tiếp tục dùng đúng Empty Map đã chọn. [Cặp ảnh từ góc người dùng và góc thẳng đứng](01-toan-canh.jpg)

| Mép | Bố trí đã dựng |
|---|---|
| Nam, trước gara | Đường dịch vụ nối khu cứu hộ với sân điều xe, ô xếp hàng và các cửa nhập hàng. Kho, gara và nhà điều hành là khối đế của các tòa cao tầng. Ô năm nhà công nhân nằm phía tây nam, cùng một bên đường. |
| Tây | Phố nhánh nối với đường vòng ngoài, bám các lô cao ốc. Lối dịch vụ và rãnh thoát nước kết thúc ở mép. Sân trong có cây, ghế và mái che cạnh khu văn phòng. |
| Đông | Đường gom đi qua các cụm xưởng đường sắt và ga sơ tán. Bảng chuyến cuối ở đúng phía người xếp hàng. Đường dịch vụ, bãi hàng và rãnh kỹ thuật chạy tới phía ngoài cùng. |
| Bắc, sau tháp C | Lối dạo xuyên công viên nối bờ kênh, sân chơi và cầu tàu. Tường bến chạy theo đường bờ. Trạm bơm và khu nhà thuyền nằm trong khối đế ở hai đầu. Giữ khoảng trời ngay sau chóp tháp khi nhìn từ B. |

Mặt đường ngoài tuyến truyện, vỉa, vạch bãi xe, lối dạo và mặt kênh dùng một bề mặt có texture chung. Nhà, mái đón, bờ kè, cầu tàu, xe và cửa vào là hình học 3D. Nền cũ gồm 40 mảnh đã được quy về bốn khối đỡ. 36 mesh còn lại được dùng cho bờ kè, cầu tàu, mái đón và chi tiết phố.

## Kiểm đếm nhà và cao độ mái

Truy vấn toàn bộ scene sau khi lưu có 2.510 entity. Trong cả scene, kể cả các nhóm ẩn, còn **2 House A, 2 mẫu 2-Story House B và 1 Brick House A**. Năm nhà đều hiện trong cùng ô phố phía tây nam. Cụm có ba căn ở dãy nam và hai căn ở dãy bắc. Các nhà thấp cũ đã được thay bằng cao ốc. Mái đón ngoài trời, lều cứu thương và thiết bị kỹ thuật thuộc công trình phục vụ. [Ảnh đánh số từng căn](nam-can-nha.jpg)

| Công trình | Mái cũ | Mái mới |
|---|---:|---:|
| Exchange | 58,1 m | **86,4 m** |
| Telecom | 52,1 m | **71,0 m** |
| Westgate | 35,1 m | **54,0 m** |
| Gara cứu hộ A | 5,7 m | **33,9 m** |
| Chợ Minh An | 4,5 m | **32,7 m** |
| Tòa cứu hộ B, cánh đông | 8,2 m | **45,8 m** |

Các số đo lấy tại mặt mái chính, quy về Y = 0 trong scene và bỏ qua ăng-ten hoặc hộp kỹ thuật. Các tầng trên bổ sung dùng nhịp cao 3,12 m. Khối tháp B nằm trên cánh dịch vụ phía đông, nhường phần mái thấp cho sân đáp. Chợ vẫn mở cửa ở cả hai đầu khối đế. Các tầng cao ngoài tuyến nhiệm vụ hiện dùng cho hình khối và cảnh xa. [Mặt bằng hai tuyến](hai-tuyen.jpg) · [Ảnh hai tuyến phố](02-hai-tuyen.jpg)

## QA và nhiệm vụ

| Vòng | Kiểm tra và lượt sửa | Ảnh |
|---|---|---|
| 1. Toàn quận | Đối chiếu góc gara nhìn ra tháp với hình tham chiếu rồi chụp thẳng từ trên. Xoay mặt nền để kênh nằm đúng mép bắc và tuyến đường ngoài ăn khớp các trục cũ. Kiểm tra các giao cắt theo mặt bằng, gom năm nhà nhỏ và thay các nhà còn lại. | [Hai góc trước/sau](01-toan-canh.jpg) |
| 2. Hai tuyến | Điểm chuẩn là cổng gara. Nhánh chợ dài 178,1 m và nhánh đại lộ 190,7 m. Cả hai đi chung 34,8 m đầu và 36,1 m cuối. Có 1.188 điểm kiểm qua tiệm và 1.264 điểm dọc đại lộ. Các mặt đỡ liên tục trong phép thử, kể cả khi quay lại qua cửa sau. | [Chợ và đại lộ](02-hai-tuyen.jpg) |
| 3. Dấu sơ tán | Đưa bảng chuyến cuối ra khỏi mặt tiền ga, xoay hàng rào về cửa đón khách, chỉnh biển sảnh và cửa tiệm sang tiếng Việt. Bố trí hàng xe, bến giao hàng và phòng trực theo hướng đội tiếp cận. | [Ga và sảnh B](03-so-tan.jpg) |
| 4. Định hướng | Rà vật liệu mặt đứng, hông, mái và thử trên một tòa đại diện. Đèn B còn thấy từ cổng, bị che trong tiệm và xuất hiện lại ở điểm hội. Dời hai bồn cây vướng người đi ở mép phải. 4.913 mẫu bổ sung trên hai đường lệch tâm 40 cm của hai nhánh không gặp vật cản trong phép đo. | [Định hướng và vật liệu](04-dinh-huong.jpg) |
| 5. Sân đáp | Sửa khe nhìn ở chiếu nghỉ. Tia nhìn tới đỉnh tháp thông, tia vào thân tháp gặp bậu. Khi thử cửa nâng, phát hiện lá cửa xuyên lên thang trên. Đổi sang cuộn ngắn vào hộp mô-tơ. Kiểm lại 490 điểm từ sảnh lên sân đáp và 369 điểm trên thang thoát hiểm khi cửa mở. | [Chiếu nghỉ và sân đáp](05-san-dap.jpg) |

Phòng trực có cầu dao và cảm biến hộp. Script phía máy chủ nhận người chơi đi vào vùng, giữ trạng thái kích hoạt một lần và cuộn lá cửa trong khoảng 3,6 giây. Chuyển động cửa điều khiển tín hiệu âm thanh mô-tơ. Dữ liệu lưu trong bản build đặt cửa ở trạng thái đóng lúc vào màn. [Bên trong tòa và hai trạng thái cửa](06-nhiem-vu.jpg)

Đã kiểm riêng 64 điểm từ sảnh tới cầu dao, 73 điểm từ cầu dao đến phía sau ngưỡng cửa. Khi cửa đóng, phép thử gặp lá cửa. Khi cuộn mở, cả lối dưới cửa và chiếu nghỉ tầng trên đều thông. Việc đổi trạng thái trong lượt QA được thực hiện bằng editor theo đúng vị trí và tỷ lệ mà script đặt. Mẫu đi dùng bước tối đa 16 cm, bán kính 30 cm, cao 1,78 m. Đây là kiểm tra hình học và script. Chưa có lượt nhân vật thật kích hoạt cửa, chơi co-op ba người, đo FPS, nghe âm thanh hoặc thử tìm đường zombie trong client.

## Build và Cost

Đã đăng ký lá cửa và tay gạt qua MCP dưới `EResSceneRescueDistrict.ShutterLeaf` và `BreakerLever`. Studio xác nhận `DQSecurityBreaker.fcg` gắn vào cảm biến. Đã biên dịch toàn bộ `Assets` bằng `D:/Hoc_Tap/Craftland Studio/resources/LocalData/Utilities/UGCLanguage/release/fccompile.exe`. `game-build` của Studio trả thành công và tạo `Temp/Build/FEUserLevelData.bytes`. Truy vấn nhật ký loại build sau đó trả về danh sách trống.

Ảnh người dùng cung cấp trước khi mở rộng hiển thị Cost **42.650/50.000**. Ảnh ở bản sáu ô ghi **46.900/50.000**, còn **3.100 Cost**. [Ảnh xác nhận trong Studio](../SauOPho/cost-studio-46900.png)

Việc bố trí đại lộ, đường dân cư và lối giao nhận tham khảo NACTO. Cách tập trung tháp cao ở nút trung tâm và tách đế, thân, đỉnh tham khảo hướng dẫn của Toronto. [NACTO, Street Environments](https://nacto.org/publication/transit-street-design-guide/transit-streets/street-environments/) · [City of Toronto, Tall Buildings](https://www.toronto.ca/city-government/planning-development/official-plan-guidelines/design-guidelines/tall-buildings/)

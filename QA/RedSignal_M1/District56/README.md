# RedSignal · Đối chiếu toàn quận sau sơ tán

[Mở bộ ảnh có thanh kéo](index.html) · [Video so sánh 48 giây](doi-chieu.mp4) · [Phép đo và góc máy](kiem-tra.json)

Đã lưu và mở lại bản có 2.201 đối tượng. Cả ba lần build Release đều thành công. Đợt này bổ sung 51 nhóm mesh dùng chung một vật liệu, 45.454 tam giác và 53 hộp va chạm. Có 5 đối tượng cũ được chỉnh, không xóa đối tượng nào. Trong đó có ba thanh sơn cũ đã tắt.

## Phạm vi ảnh

Camera Craftland chụp 321 ảnh qua MCP. Bộ xem có 124 cặp khớp vị trí, góc xoay và kích thước, cùng 47 góc khảo sát chỉ chụp trước. Có ảnh khảo sát tầm mắt cho 85 tuyến đường và ảnh lặp ở 38 tuyến. Đã chụp lại cả 16 ô nhìn từ trên cao. Tìm theo mã như M03, M10, V27 hoặc tên cửa hàng trong bộ xem. Video ghép 16 cặp ảnh. Khung chọn, trục màu và đường lưới là ký hiệu Studio.

Ảnh trước ở tầng trên lấy sau lượt sửa mặt đất, ngay trước khi sửa tầng trên. Ảnh sau ở những góc không bị tác động bởi lượt thứ hai lấy sau khi mở lại lần đầu. Cửa kho được chụp lại sau lượt thứ ba. Mục Aurora có thêm một cặp riêng để xem thay đổi giữa hai lượt. Dấu mốc của từng ảnh được lưu trong tệp kiểm tra.

## Các vòng kiểm tra

| Lượt | Kết quả |
|---|---|
| 1 · Khảo sát | Rà 16 ô từ trên cao và 85 góc tầm mắt. Dãy cửa tiệm phía tây lặp mẫu, các sân rìa còn trống và nhiều xe tập trung ở trung tâm. |
| 2 · Mặt đường | M03 thu nền lấn 0,75 × 24 m, mở đủ bề rộng thiết kế 3,5 m. Tắt 3 vạch khối nổi 4,5 cm của M10. Thêm tấm chuyển tiếp, cọc, vạch và lối nối hai đầu vỉa ở V27. |
| 3 · Mặt phố | Bổ sung chi tiết tại 28 mặt tiền và một cửa phụ. Nối các sân ngoài và lối phụ trên khoảng 18,273.8 m², thêm bốn điểm sơ tán, bảy cụm đồ bên lề cùng 10 xe. Dãy nhà, hẻm và các khoảng nghỉ giữ mức hư hại khác nhau. |
| 4 · Sau khi mở lại lần đầu | Phát hiện cột đèn che giờ phát bánh và các tầng trên còn lặp. Dời cột 3,47 m trên cùng dải hè, thêm sàn kỹ thuật, đường ống, dây cáp và hư hại cục bộ ở các tầng trên. |
| 5 · Mở lại lần hai | Đối chiếu vật liệu, tọa độ và các hộp va chạm. Đo lại 234 đoạn thuộc 85 tuyến, 86.755 mẫu đường, 28.420 mẫu tại 140 đầu vạch và 3.546 mẫu đỡ 170 gốc cây hoặc chân cột. Không phát hiện điểm đường và đầu vạch thiếu nền trong mẫu đo. |
| 6 · Đường đi và xe | 8.851 mẫu tuyến đi không gặp khoảng hụt hoặc vướng hộp trong mô hình kiểm tra. 48 phép kiểm kiến trúc đạt. Có 58 xe trong 23 cụm được đo, 464 điểm tựa bánh và 15.138 mẫu mặt đường. Khoảng cách nhỏ nhất được tính đến vùng qua đường là 1,0378 m, tới tuyến đi 1,4518 m. |
| 7 · Đối chiếu ảnh | Đã chụp lại theo các góc cố định sau khi mở scene. Rà lại 16 ô toàn cảnh và ảnh ở tầm mắt. Tại cửa phụ kho, phát hiện vệt sơn lơ lửng ở vị trí thiếu mái đón. |
| 8 · Kho cứu hộ | Thêm mái, nẹp và giá đỡ. Đối chiếu lại chính diện và góc nghiêng, build và mở lại scene, chạy lại các phép đo. |

## Giới hạn

- Ở V27, nền ga vẫn đỡ phần cuối lối vào. 11 mẫu sơn gốc nằm dưới mặt sân. Lớp mới bù đủ 63 điểm sơn đã kiểm và 840 mẫu tấm chuyển tiếp. Tấm dốc là chi tiết hiển thị. Va chạm vẫn có bậc 6,25 cm và chưa thử qua bằng nhân vật.
- Phép đo nền dùng 207 bề mặt đã đối chiếu. Còn 64 mesh va chạm chưa có mô hình đo chi tiết. Phép thử đường đi không thay cho Play. Trục nhìn tới đèn mái trống từ gara và điểm hội, khuất khi qua chợ.
- Không có lỗi mới trong năm nhóm log khi so với mốc trước khi nhập. Còn 10 dòng lỗi cache tài nguyên từ lần trước. Chưa chạy client, chưa đo FPS và Cost hiện tại. Cần kiểm tra giới hạn trước khi thêm nhiều nội dung.
- Mặt tiền và tầng cao có thêm chi tiết ở những vị trí đã chọn. Một số khoang cửa và tầng xa vẫn dùng lại mẫu. Các đường yên tĩnh được giữ thưa hơn khu chốt. Không thêm phòng vào các nhà nền.

## Ảnh tiêu biểu

- [V22   /   Xe giao hàng](van22.jpg)
- [Aurora Bakery](west0.jpg)
- [Sổ hộ tịch phía đông](records56.jpg)
- [Dusk Coffee   /   Phố tây](cornerW.jpg)
- [Central Pharmacy](flat2.jpg)
- [South Dental   /   Mặt bên](upperWest.jpg)
- [Hẻm phía tây   /   Trên cao](highW.jpg)
- [V18   /   Chuyến xe cuối](court56.jpg)
- [V33   /   Hẻm sau kho](stores56.jpg)
- [V04   /   Điểm cấp nước](lawn56.jpg)
- [V19   /   Công trường](works56.jpg)
- [V27   /   Cổng dịch vụ ga Đông](railEnd.jpg)
- [M03   /   Hẻm cạnh phòng khám](clinicLane.jpg)
- [M10   /   Nét vàng cũ](m10Old.jpg)
- [Hẻm ga   /   Thông báo](stationInside.jpg)
- [V32   /   North Clinic](ward56.jpg)
- [Dusk Coffee   /   Từ hẻm](upperCafe.jpg)
- [Pioneer Print](west2.jpg)
- [Aurora   /   Tầng trên](upperBakery.jpg)
- [Aurora   /   Dọc vỉa hè](angleW.jpg)
- [V27   /   Hai đầu vỉa](endplan.jpg)
- [M09   /   Dải cửa hàng](alongS.jpg)
- [M12   /   Hướng về công viên](cars12.jpg)
- [Gara A   /   Dọc nhà kho](rightA.jpg)
- [Khu đường sắt   /   Nhận hàng](bake56.jpg)
- [V32   /   Nhà thuốc](rx56.jpg)
- [Kho dụng cụ](stores.jpg)

# Nhà và mép vỉa ở màn 1

Đã chỉnh trực tiếp scene RedSignal trong Craftland Studio ngày 06/12/2026. Khoảng lùi trong bảng đo từ mép bộ phận nhô ra đến **mép trong của vỉa**, phía tiếp giáp lô nhà.

| Vị trí | Trước khi chỉnh | Sau khi chỉnh |
|---|---|---|
| Xưởng gần gara | Chân nhà chiếm 3,40 m của vỉa rộng 4 m. | Thu chiều ngang của khối xưởng và chỉnh cửa, mái cùng ban công. Chân tường lùi 0,66 m sau mép vỉa. Có một ô lát nối mặt vỉa tới cửa. |
| Sảnh cứu hộ B | Cột nằm trong làn xe. Mái đón vượt qua mép lòng đường 2,55 m. | Mép mái đón lùi 0,39 m sau mép trong vỉa. Phía trước cột còn 1,24 m trong lô. Vỉa nối qua trước sảnh và tiếp vào đường dốc ở đầu vạch qua đường. |
| Chợ Minh An | Khung cửa giao hàng và máng xối phía sau chiếm dải đi bộ. | Điều chỉnh chiều sâu ở cuối chợ. Mép máng xối lùi 0,72 m sau mép vỉa. Lối xuyên chợ thông từ mặt tiền ra hẻm. |
| Eastgate Offices | Mặt bên khối đế lấn 1,03 m vào vỉa. | Dịch cả cụm 1,50 m vào lô. Mặt bên cách mép trong vỉa 0,47 m. |
| Thang thoát hiểm tòa B | Bậc và chiếu nghỉ tràn ra vỉa phía sau, sát làn xe. | Bậc, lan can và chiếu nghỉ được thu vào sân dịch vụ. Có thể đi thẳng dọc vỉa sau tòa theo phép thử hình học. |
| Tháp C | Đường lát cũ đi xuyên bệ tháp. | Lối tiếp cận dừng ở chân bệ. Hai nhánh đi vòng và nối vào đường dạo phía bắc. |

Ở các lô khác, đã chỉnh những bộ phận cùng thuộc một tòa, gồm chân nhà, mặt đứng, cửa, lan can, mái đón, ban công và mái. Những lô hẹp như Corner Grocer và Civic Archive dùng cách thu mặt lấn vào trong để giữ khoảng cách với công trình và cây bên cạnh.

### Ảnh cùng góc máy

[Xưởng gần gara](xuong.jpg) · [Sảnh B](sanh.jpg) · [Chợ Minh An](cho.jpg) · [Thang thoát hiểm](thoathiem.jpg) · [Eastgate Offices](phodong.jpg) · [Tháp C](thap.jpg) · [Toàn quận](toanquan.jpg) · [Video 18 giây ghép từ ảnh editor](doi-chieu.mp4)

### Kiểm tra trên bản đã lưu

1. So hình chiếu mặt bằng của 1.078 bộ phận với các mảnh mặt đường và vỉa. Trước khi chỉnh có 324 bộ phận lấn vào ít nhất một trong hai vùng, sau khi chỉnh còn 0 trong tập đã đo. Với mesh ghép, so từng bộ phận thành phần để khoảng rỗng giữa chúng được tính đúng. Đo lại khung bao của 22 mesh ghép đã thay bằng công cụ Studio.
2. Mở lại scene và kiểm trực tiếp bảy mặt lát mới bằng raycast. Ba điểm ở sảnh B, ba điểm quanh tháp và một điểm ở ngưỡng xưởng đều chạm đúng mặt lát ở cao độ xấp xỉ 0,18 m. Trong lượt đầu camera còn thấy cỏ ở trước sảnh, nên đã thay các đoạn lát tại đây và kiểm lại sau khi mở scene.
3. Kiểm đường đi theo hình học va chạm của scene, gồm nhánh đại lộ, nhánh xuyên chợ, đường tới cầu dao, hai đường lên mái, vỉa trước và sau sảnh, vỉa xưởng và lối dạo quanh tháp. Với cửa cuốn đóng, thang chính dừng ở cửa. Với kích thước và cao độ của cửa ở trạng thái mở, cả chín đường kiểm đều thông.
4. Studio đã đóng gói bản release thành công. Ảnh và video ghi lại camera editor. Lượt này chưa chạy nhân vật hoặc co-op. [Kết quả đo và số điểm thử trên từng tuyến](kiem-tra.json)

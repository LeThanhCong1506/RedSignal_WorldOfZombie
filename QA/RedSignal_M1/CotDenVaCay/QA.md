# Cột đèn và cây xanh ở màn 1

Ngày 06/12/2026, kiểm tra trực tiếp scene RedSignal trong Craftland Studio qua MCP. Phạm vi gồm 30 cột đèn, 72 cây cọ, 14 cây rụng lá và 25 cây bụi đang hiển thị.

| Vòng kiểm | Quan sát trước khi chỉnh | Kết quả sau khi lưu scene |
|---|---|---|
| 1 · Chân cột và mép đường | Ba chân cột lấn mặt đường xe chạy. Một cột nằm giữa làn trên đại lộ cứu hộ. | Cả 30 chân cột đã ra ngoài lòng đường. Đã đối chiếu với 94 mảnh mặt đường, 293 mảnh vỉa và 159 vùng đầu vạch qua đường hoặc đường dốc. |
| 2 · Hướng cần đèn | Hai hàng đèn dọc đại lộ quay về phía nhà. | Xoay 180° cho 17 cột thuộc hai hàng. Trên toàn khu, 27 cần đèn đường hướng về phần xe chạy, ba cần đèn ở lối dạo hướng vào đường bộ qua công viên. |
| 3 · Gốc và tán cây | Sáu gốc nằm trong hình chiếu công trình. Trong đó có hai gốc ở cánh đông tòa B và một gốc trong khối kho khu gara. Mười gốc nằm trên phần vỉa đi bộ. | Đưa cả 86 gốc cây ra ngoài hình chiếu công trình và vỉa đi bộ. Đã so bán kính tán với các khối nhà, mái đón và mặt đứng trong tập hình học kiểm tra. Khoảng hở nhỏ nhất đo được khoảng 0,42 m. |
| 4 · Bồn cây và công viên | Tám bụi cây giao với hình chiếu công trình hoặc tường chắn. Khi xem bản chỉnh ở tầm mắt, lòng bồn vẫn hiện như thảm cỏ. | Chuyển các bụi ra ngoài tường. Cọ, cây rụng lá và bụi thấp nằm thành ba dải trong công viên bắc. Có 45 cây lớn trên dải trồng sẵn, 18 cây trong bồn cũ và 23 cây trong bồn mới. Đã thử vật liệu đất trên một cụm, rồi gán cho mặt đất của cả 41 bồn trồng cây lớn. |
| 5 · Đường đi của đội | Một số vị trí cũ cắt tim tuyến nhiệm vụ. | Từ mép chân cột, gốc hoặc bồn đến tim của nhánh đại lộ hoặc nhánh xuyên chợ, khoảng cách nhỏ nhất là 1,08 m. Phép thử hình học dọc hai tuyến có 1.264 và 1.188 điểm lấy mẫu, đều thông tới sảnh. |

Các số đo dùng vị trí sau khi đọc lại từ scene. Ước lượng tán dùng khung bao của từng mẫu cây ở tỷ lệ đã đặt. Phép đo khoảng hở tán cho phép tán nhô lên trên tường thấp quanh công viên. Với 23 bồn mới, đã đối chiếu giới hạn mặt bằng của cả 20 mesh vành và đất trong Studio với vị trí thiết kế. Các mặt đất và vành trang trí dùng chung mesh theo cụm và không thêm collider.

### Ảnh đối chiếu

- [Cột đèn giữa làn trên đại lộ](cot-den-long-duong.jpg) · [Góc nút giao phía đông](goc-nut-giao.jpg) · [Dọc đại lộ ở tầm mắt](dai-lo-tam-mat.jpg)
- [Cây xuyên mặt đứng ở cánh đông tòa B](canh-dong-toa-b.jpg) · [Các hàng cây tại công viên bắc](hang-cay-cong-vien.jpg) · [Lòng bồn ở tầm mắt](long-bon-cay.jpg)
- [Toàn cảnh trước và sau](toan-canh.jpg) · [Sơ đồ vị trí và hướng cần đèn](mat-bang-den-va-cay.png) · [Video đối chiếu các ảnh editor](doi-chieu-editor.mp4)

Các cặp ảnh dùng cùng tọa độ, hướng và độ phân giải camera. Riêng cặp cận cảnh lòng bồn đối chiếu hai lần kiểm vật liệu sau khi dời cây. Sơ đồ dựng từ tọa độ scene. [Bảng tọa độ của 141 đối tượng](kiem-tra-141-vi-tri.csv) · [Số liệu kiểm tra](so-do-kiem-tra.json)

### Build và chơi thử

Studio đã đóng gói bản release thành công. Camera editor và phép thử hình học đã xác minh việc bố trí, hướng đèn và đường đi. Khi kiểm với cửa cuốn đóng, tuyến thang chính dừng ở cửa. Khi dùng kích thước và cao độ cửa ở trạng thái mở đã đo trước đó, phép thử hình học đi qua cửa và lên được sân đáp. Lượt này chưa có playtest bằng nhân vật hoặc co-op. Ảnh Cost 47.710/50.000 thuộc bản trước.

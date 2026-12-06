# Mạng đường màn 1 · RedSignal: World Of Zombie

Đã hoàn tất mặt đường và các lối sang đường trên Empty Map, lưu scene và build release qua Craftland Studio. Phạm vi kiểm gồm 85 tuyến trong danh mục đường của quận. Các ảnh là ảnh camera editor, các phép đo lấy từ hình học và va chạm của scene.

| Lượt | Lỗi hoặc điểm cần hoàn thiện | Kết quả đã kiểm |
|---|---|---|
| 1 · Mặt đường | 41 đường hoặc hẻm mới chỉ thể hiện bằng hình vẽ trên nền. | Bổ sung mặt đường 3D và đồng bộ vật liệu với 44 tuyến đã có mesh. Các tuyến dùng chung mặt đường ở phần trùng nhau. |
| 2 · Mối nối và vỉa | Chín góc cua bị hụt mặt đường. Nhiều ô phố chưa có mép vỉa và vạch sang đường. | Bù chín góc, bổ sung 171 đoạn vỉa và 70 vạch qua đường. Vạch, 226 miệng thu nước và 126 nắp hố ga được thể hiện trên texture. |
| 3 · Lối đi bộ | Tại chín vạch cũ có bậc khoảng 9–11 cm giữa lòng đường và vỉa. | Dựng 18 dốc và chỉnh các đoạn lát quanh điểm tiếp giáp. Kiểm tra các khối va chạm và phần vỉa chồng lên nhau. |
| 4 · Công viên, sảnh, tháp | Hai đoạn vỉa công viên lấn đầu vạch, bệ sảnh có bậc cao 11 cm và lối đi phía tháp thiếu khối va chạm. | Mở hai đầu vạch, dựng dốc thứ 19 nối vào sảnh và bổ sung va chạm ở lối đi phía tháp. |
| 5 · Trụ đèn và lối vào | Hai trụ đèn đứng trong lối dốc. Cửa mở ở sảnh lấn dải lát cảnh báo, một góc dốc chạm chân tòa Herald. | Dời hai đèn dọc vỉa 2,05 m, chỉnh khoảng cách giữa hai cánh cửa và căn mép dốc. Dốc sảnh rộng 2,76 m, dốc cạnh Herald rộng 2,32 m. |
| 6 · Vạch tim và vật liệu | Vạch tim đôi nhập vào một nét ở đầu hai nhánh đại lộ. | Căn lại sơn hai nhánh, kiểm vật liệu mặt đường và đối chiếu hai góc thẳng từ trên. |
| 7 · Tối ưu sau khi hoàn thiện | Nền dưới quận gồm 48 tấm cùng loại. | Lưu 48 tấm vào prefab dự phòng, thay bằng hai khối có cùng cao độ và va chạm. So toàn bộ diện tích phủ trước và sau, chênh lệch 0 m² trên 37.632,784 m². |

**Kết quả sau tối ưu.** Toàn bộ 85 tuyến tạo thành một mạng liên thông. Trên 234 đoạn, rà 85.265 điểm theo năm vệt dọc lòng đường và kiểm liên tục 1.170 vệt. Phép kiểm không phát hiện khoảng hụt mặt đường lớn hơn 2 mm dọc các vệt, hoặc vỉa mới lấn vào các điểm đo. Cả 140 đầu của 70 vạch mới thông tại điểm kiểm. 19 dốc đều có va chạm. Phép rà ở bản cuối cũng không ghi nhận khối tường tại vùng tiếp cận đã đo của V21a. Các số này mô tả hình học của bản dựng.

**Hai tuyến nhiệm vụ.** Mô phỏng va chạm từ gara đến sảnh qua đại lộ và qua Chợ Minh An đều đi hết tuyến. Cửa cuốn đang đóng theo trạng thái lưu của scene và chặn đường đi thẳng lên thang. Việc điều khiển nhân vật, chạy đồng đội và mở cửa bằng nhiệm vụ chưa được chơi thử trong client ở lượt này.

**Build và Cost.** Build release thành công trước và sau khi gộp nền. Hai ảnh Studio người dùng gửi ghi nhận Cost toàn scene giảm từ **51.850** xuống **47.325/50.000**, giảm **4.525 điểm** và còn **2.675 điểm**. Trong khoảng này, các nhóm cảnh quan và chi tiết kiến trúc cũng thay đổi. Riêng việc gộp nền giảm 46 đối tượng. [Ảnh Cost sau tối ưu](cost-studio-47325.png)

[Toàn quận](toan-canh.jpg) · [Đường và vỉa trước/sau](truoc-sau.jpg) · [Sơn tim đại lộ](son-tim-dai-lo.jpg) · [Sảnh và công viên](le-va-cua-vao.jpg) · [Góc gần trong phố](tam-mat.jpg) · [Tám điểm tiếp giáp mặt tiền](tam-mat-tam-vi-tri.jpg)

[Sơ đồ tra cứu 85 tuyến](so-do-85-tuyen.jpg) · [Ảnh 85 tuyến](anh-85-tuyen.zip) · [Danh mục 85 tuyến](85-tuyen.csv) · [234 đoạn đã kiểm](234-doan.csv) · [19 dốc](19-doc-ha-le.csv) · [Mô phỏng tuyến nhiệm vụ](tuyen-nhiem-vu.csv)

# RedSignal · QA đường phố và nội thất màn 1

Ngày 06/12/2026, Craftland Studio đã lưu và build release scene màn 1 trên Empty Map của project `RedSignal_WorldOfZombie`. So với đầu lượt kiểm, 115 thực thể có thay đổi về hình học, vật liệu hoặc va chạm. Studio tạo thêm 16 đoạn vỉa và dải công viên để chừa lối đi qua. Scene sau cùng có 2.547 thực thể. [Mặt bằng kiểm tra](ban-do-kiem-tra.jpg) · [Video đối chiếu 21 giây](doi-chieu.mp4)

## Sáu vòng kiểm

| Vòng | Phạm vi | Kết quả đã kiểm |
|---|---|---|
| 1 | Toàn quận từ trên cao | Đối chiếu các đường trên texture nền với đường và hẻm bằng mesh. Đã mở ba đường bắc–nam xuyên qua dải cỏ, lối đi bộ và tường bồn cây cao 1,1 m. Dời các cây hoặc bồn có gốc lấn mặt đường. |
| 2 | Nút giao, vỉa hè, lối vào gara | Căn đường vào gara và ba vạch chia làn theo trục X = −45 m. Đường xe cứu thương nối theo X = −77 m. Cắt vỉa tại cửa hẻm, thu hai bó vỉa còn nhô ra đại lộ và tách vạch tim, vạch làn khỏi các vạch dừng, vạch sang đường bị chồng. |
| 3 | Bãi đường sắt và các phố dịch vụ | Tuyến cũ chạy xuyên hai vách kho nam. Đường mới vòng qua lưng kho, rộng 4 m ở đoạn hẹp. Khi chụp lại, thấy mép sân vẫn trùm lên đoạn rẽ phía tây. Đã thu mép sân tới X = 105,45 m. Dời hai container và cụm thu nước khỏi mép đường. |
| 4 | Bên trong các công trình nhiệm vụ | Kiểm năm không gian ở bảy góc mỗi nơi. Sửa hai lanh tô chợ, bốn mảng tường hồi, hai tường hông gara, ba trụ khung quầy và 32 chân trụ tay vịn. Đo lại vị trí mối nối và chụp lại các góc có lỗi. |
| 5 | Lối đi, cửa cuốn và tầm nhìn | Kiểm 15 đường đi bằng mẫu va chạm. Cửa đóng chặn đúng vị trí trên hai phép kiểm có đi qua cửa. Khi chủ động mở cửa trong editor, cả 15 đường thông. Đã khôi phục cửa đóng, đọc lại scene và chạy build. |
| 6 | Kiểm từng tuyến sau sửa | Đối chiếu ảnh riêng cho 85 tuyến nguồn, thêm chín sân và lối bộ. Kiểm mép tiếp giáp phát hiện bốn đầu đường dịch vụ ở ba hẻm còn hụt 0,1–1 m. Đã nối mép và chụp lại. Kết quả cuối có 234 đoạn và 40.782 điểm có nền đỡ. |

[Ảnh toàn quận trước/sau](toan-quan.jpg) · [Công viên, vạch đường và lối cứu thương](duong-pho.jpg) · [Gara, hẻm và kho nam](duong-dich-vu.jpg) · [Ba hẻm sau lượt rà cuối](ba-hem.jpg)

## Tra một con đường

Mã V chỉ từng nét đường trên nền, mã M chỉ từng mặt đường hay hẻm bằng mesh. Một con đường có thể dùng cả hai. Số 85 gồm 41 nét nền và 44 mesh. Kết quả 234 đoạn được chia tại các giao điểm, chỗ đổi bề rộng và chỗ bắt đầu hoặc kết thúc nguồn. Chín sân và lối bộ phụ có mã P riêng.

Mỗi đoạn được lấy mẫu cách nhau tối đa 0,5 m dọc tuyến, ở tim đường và hai vệt cách tim 32% bề rộng. Cả 40.782 điểm tìm được nền từ hình hộp va chạm đang bật. Bốn nền đỡ ở vành ngoài cũng đã được nâng mặt va chạm 11,15 cm để khớp với mặt đường nhìn thấy. Bảng tọa độ dùng hệ X, Z của scene, đơn vị mét. [Danh mục 85 tuyến](danh-muc-tuyen.csv) · [Kết quả từng đoạn](tung-doan-duong.csv) · [Chín sân và lối bộ](loi-bo-va-san.csv)

Xe dồn về chốt sơ tán ở các đoạn 203 và 212 là vật cản theo thiết kế. Dọc mép lối thoát hiểm có bậc thang ngoài nhà. Bến giao hàng phía sau chợ có gờ chặn ở mép bến. Hai nhánh nhiệm vụ đã được kiểm riêng khi có các vật thể này. Một số tán cây và mái nhà có thể che mặt đường trong ảnh từ trên cao.

[Ảnh tuyến 1](tuyen-1.jpg) · [Ảnh tuyến 2](tuyen-2.jpg) · [Ảnh tuyến 3](tuyen-3.jpg) · [Ảnh tuyến 4](tuyen-4.jpg) · [94 ảnh gốc theo mã tuyến và sân](anh-tung-tuyen.zip)

## Bên trong công trình

| Không gian | Quan sát sau sửa |
|---|---|
| Gara A | Hai tường hông trước đây thấp hơn mặt dưới mái 10 cm. Tường nay cao 5,31 m và chạm mái ở 5,30 m. Tuyến từ cửa đến bàn điều phối rồi trở ra thông. [Bảy góc gara](phong-gara.jpg) |
| Chợ Minh An | Lanh tô lệch về một bên, để hở khoảng 35 cm ở hai đầu nhà. Đã căn tâm lanh tô vào giữa hai trụ và giữ cao độ thông thủy 3,13 m. Khe tường hồi dưới mái cũng đã khép. Đường từ tủ mát qua cửa giao nhận dẫn ra hẻm. [Bảy góc chợ](phong-cho.jpg) |
| Sảnh B | Từ cửa phố có thể đi đến phòng trực rồi quay về. Đã thử hai vệt đi song song bằng hình học trong hành lang. [Bảy góc sảnh](phong-sanh.jpg) |
| Phòng bảo vệ B | Ba thanh đứng từng cách mặt quầy 9 cm. Nay chân thanh ăn vào mặt quầy khoảng 1 cm. Từ trong phòng nhìn được cửa sảnh, tuyến tới vị trí cầu dao thông. [Bảy góc phòng bảo vệ](phong-phong.jpg) |
| Buồng thang và chiếu nghỉ B | 32 chân trụ từng hở khoảng 4 cm trên bậc. Đã kéo xuống 5 cm và kiểm từng chân với bậc tương ứng. Vệt đi lên sân đáp có bậc cao nhất 0,20 m, khoảng trống phía trên thấp nhất 2,43 m khi mở cửa. [Bảy góc buồng thang](phong-thang.jpg) |

Năm bộ ảnh gồm góc bước vào, bốn hướng ngang, ngước trần và quay về cửa. Vòng xanh, chữ trắng và ký hiệu điểm sinh ở một số ảnh là lớp hiển thị của Studio. Các tòa cao tầng làm phông và nhà ở trong sáu ô phố được rà ở mặt ngoài. [Cận cảnh ba mối nối trước/sau](ben-trong.jpg)

## Tuyến chơi và mức kiểm chứng

Từ **cổng gara đến sảnh B**, đường xuyên chợ dài **178,1 m**, đường men đại lộ dài **190,7 m**. Mô phỏng theo hình học đã kiểm 5.305 điểm với cửa mở. Khi đóng, chỉ hai phép kiểm đi qua cửa cuốn gặp cửa. Cửa đã được trả về trạng thái đóng trước lần build cuối. Đường nhìn từ gara tới đèn mái B thông, bị che khi vào chợ và xuất hiện lại ở ngã tư. Từ chiếu nghỉ thấy đỉnh tháp, từ mái thấy thân và đỉnh tháp. [Kết quả cho từng đường đi](tuyen-nhiem-vu.csv) · [Đường kho ở tầm mắt và sân đáp nhìn về tháp](tam-mat.jpg)

Studio báo build `release` thành công và trả về [gói build của project](../../../../RedSignal_WorldOfZombie/Temp/Build/FEUserLevelData.bytes). Ảnh và video so sánh đều lấy từ camera editor. Lượt này chưa có nhân vật chạy trên client, chưa kích hoạt cầu dao bằng người chơi và chưa thử nhiều người hoặc đàn zombie. Năm bộ ảnh phòng và phép kiểm va chạm không đo được các hành vi đó.

Cost gần nhất đọc từ ảnh Studio là **46.900/50.000**, trước các thay đổi ở lượt này. MCP hiện trả kết quả build và dữ liệu scene. Giá trị Cost sau sửa chưa được xác nhận. [Ảnh Cost người dùng gửi](../SauOPho/cost-studio-46900.png)

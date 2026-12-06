# RedSignal · Kiểm tra ven đường và nâng chi tiết model màn 1

Đã lưu trên Empty Map của RedSignal_WorldOfZombie và build release thành công ngày 07/12/2026. Bản cuối có 2.563 entity trong scene. Các ảnh trong báo cáo được chụp bằng camera MCP của Craftland. Video ghép ảnh trước và sau từ cùng vị trí, hướng máy. [Video đối chiếu](doi-chieu-editor.mp4) · [Ảnh thẳng từ trên cao](toan-canh-studio.jpg)

## Toàn bộ 85 tuyến

Đã đối chiếu vị trí với mặt đường, hình dạng vỉa sau khi khép các mối nối, 140 đầu vạch qua đường, 19 dốc cũ, cửa vào và khối nhà sát phố. Bản cuối có 76 cột đèn, 94 cây lớn, 25 cây bụi, 50 cụm đồ ven đường và 20 cụm xe hoặc rào. Các phép kiểm xét chân cột, thân và bồn cây, kích thước ghế, chân biển và mặt biển. Phần kiểm tán cây dùng kích thước model. [Sơ đồ 85 tuyến](so-do-85-tuyen.png) · [Bảng từng tuyến](85-tuyen-duong.csv) · [Danh sách 265 cụm](265-cum-ven-duong.csv)

| Lượt kiểm | Phát hiện và thay đổi trong scene | Kết quả đối chiếu |
|---|---|---|
| Hai hàng đèn đại lộ | 16 cột chỉ chừa khoảng 1,14 m trên dải lát. Đã chuyển chân cột ra sau mép lát và giữ hai hàng nhìn về làn xe. Thêm một cột ở tuyến M07 cũng được dời khỏi dải lát hẹp. | Kiểm lại hướng và hình chiếu chân của 76 cột sau khi mở lại scene. [Ảnh đại lộ](via-he.jpg) |
| Hẻm, mặt phố và cửa vào | Dời 5 thùng rác, 2 cụm kiện hàng và 2 bộ biển. Đưa ghế khỏi cánh đông tòa B và chỉnh một ghế ở lối đi khu phía tây. | Các món đã dời nằm ngoài lòng đường và đầu vạch. 17 cụm xe, rào chắn trên làn phục vụ cảnh sơ tán. [Hẻm sau tòa B](via-he.jpg) · [Biển tại chốt từ hướng đến](bien_chot.jpg) |
| Công viên và bồn cây | Xoay 3 ghế phía bắc song song với lối dạo. Đo cao độ mặt cỏ cạnh chân ghế để tránh lấy nhầm mặt ngồi. Ở công viên tháp, dời đồng thời gốc cây, đất và viền bồn 0,30 m. | Mép bồn từ chỗ nhô 0,07 m nay cách mép lát 0,23 m. Ở khoảng lát phía đông, hai bồn dừa, hai bồn cây bụi và một thùng rác vẫn chừa ít nhất 2,82 m tại các mặt cắt đã đo. [Cặp ảnh công viên](cong-vien.jpg) |
| Các phố vành ngoài | Từ 39 đoạn chưa có chi tiết ven đường trong bán kính 8 m, đã bổ sung 46 cột và 8 cây. Cột có chân đế, thân thuôn, tay vươn và chóa đèn. Hình va chạm ôm thân cột, các cột được gộp theo ô phố. | Còn 7 đoạn ngắn hoặc phục vụ giao nhận được giữ thoáng, gồm V21b, M02, M31, M37, M39, M43, M44. Cả 85 tuyến đều có dòng kiểm riêng. [Phố V11 và đường gom M28](pho-vanh-ngoai.jpg) |

Bán kính 8 m được tính từ lòng đường đến tâm cụm gần đó. Một cụm ở góc giao có thể xuất hiện trên vài dòng trong bảng tuyến. Bảng 265 cụm chỉ đếm mỗi vị trí một lần. Với đèn ghép theo ô, ID gồm entity chứa mesh và mã của cột trong mesh đó. Có 32 cụm cũ đã chỉnh vị trí hoặc hướng. [Bảng 211 cụm trước khi bổ sung vành ngoài](211-cum-ven-duong.csv)

## Xe cứu thương, kiến trúc và đạo cụ

| Hạng mục | Chi tiết đã đưa vào bản dựng |
|---|---|
| Xe cứu thương tại gara | Thay thân xe ghép hộp bằng cabin có kính nghiêng, trụ kính, gạt mưa, gương, lưới tản nhiệt, cụm đèn, hốc bánh, lốp và vành. Khoang sau có cửa mở, bậc lên, cáng và tủ. Đã sửa chiều chữ “CẤP CỨU” và kiểm ở hai bên xe. Tổng hình học xe là 14.396 tam giác. [Đầu xe và cửa sau](xe-cuu-thuong.jpg) · [Mạn xe](xe_ngang.jpg) |
| Gara và Chợ Minh An | Hai khoang gara có trục cửa cuốn, ray, đèn và ốp bảo vệ cột. Mái chợ có diềm vải, đường gân, thanh giằng và đèn bảng hiệu. [Ảnh trước/sau hai mặt tiền](kien-truc.jpg) |
| Dãy phố và cao ốc | Bổ sung khung sâu, ngưỡng và tay nắm ở 56 bộ cửa, gờ và chân cột cho 14 khối đế cao ốc, quạt và lá thông gió cho 10 cụm thiết bị mái. [Góc nhìn mặt phố](mat-pho.jpg) |
| Đạo cụ | Đã thay mesh cáng cứu hộ, tủ cầu dao tòa B, ghế đá công cộng, 4 cọc chặn xe và khung bảng chuyến cuối ở ga. Đã kiểm lại mesh, vật liệu và dữ liệu va chạm sau khi lưu. |

Việc xác minh gồm đọc lại scene đã lưu, đo hình học, lấy mẫu mặt đất tại các vị trí dời hoặc bổ sung, chụp ở tầm phố và từ trên cao, rồi build release trong Craftland. Chưa chạy thử bằng nhân vật, đo FPS trên điện thoại hoặc đo độ sáng ban đêm trong lượt này. Studio chưa trả số Cost sau thay đổi qua MCP.

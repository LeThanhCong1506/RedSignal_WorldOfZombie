# RedSignal · Tòa Meridian B

Ngày 12/12/2026, trên Empty Map 32. Dựng và chụp trong Craftland Studio qua MCP. Đối chiếu [đèn](mast.jpg), [mặt sau](user.jpg), [thang bộ](inside-3.jpg), [thang thoát hiểm](escape.jpg) và [đỉnh C từ chiếu nghỉ](peek.jpg).

## Phần đã sửa

- **Đèn trên mái** có năm thanh gắn liền với mesh của sảnh. Hai thanh xuyên qua biển dấu thập và đèn lặp bên dưới. Đã thay cụm khung bằng cột tròn, hai nhánh đỡ bên dưới biển và hộp kín có dấu thập hai mặt. Giữ nguyên nguồn sáng và nút điều khiển. [Mặt trước](cross.jpg) · [Mặt sau](rearMast.jpg).
- **Tường phía công viên** có một tấm phẳng đặt lệch mặt ngoài khoảng 0,81 m theo tâm tấm. Tắt tấm thừa, phủ kín phần gạch hở, làm lại các nhịp cửa, bậu, viền mái, đường ống và thông gió. Lớp kính chỉ hiện từ phía phố để giữ hướng nhìn ra công viên từ bên trong. [Mặt bắc](north.jpg) · [Góc đông bắc](service.jpg) · [Phòng trên mái](head.jpg).
- **40 bậc trong nhà** được bổ sung nẹp, gờ chống trượt, dầm bên, thanh đỡ tay vịn, đèn, ốp chiếu nghỉ và chỉ dẫn lên mái. Sau lượt xem đầu, dời biển ra khỏi tầm che của tay vịn. [Cửa mái](roof.jpg) · [Vế thang thứ hai](landing.jpg) · [Biển sau khi mở lại](bien.jpg).
- **48 bậc ngoài trời** có sàn thép, nẹp bậc, dầm xiên, cột, giằng chiếu nghỉ và lan can. Giữ lối qua cầu ra sân đáp. [Chiếu nghỉ ngoài](rear.jpg) · [Ra thang từ mái](roofexit.jpg).

## Kiểm tra

Đã lưu, build Release và mở lại scene. Sau khi thay mesh lần hai, biển sảnh từng mất khỏi ảnh dù dữ liệu vẫn bật. Đã làm mới trạng thái hiển thị và gán lại đúng vật liệu cho cụm sảnh, sau đó kiểm biển và hai mặt đèn bằng ảnh sau build và mở lại. Chưa xác định được nguyên nhân gốc của lỗi hiển thị tạm thời này. Có 19 cặp ảnh so sánh. Ảnh tại góc Studio ban đầu và các góc chi tiết được chụp sau lượt sửa liên quan. [Danh sách góc và các lần chụp](goc-chup.json). Các vòng xanh trong ảnh là ký hiệu trong Studio.

| Đường đo | Số mẫu hai chiều | Bậc cao nhất | Khoảng thoáng đứng thấp nhất |
|---|---:|---:|---:|
| Thang trong | 1.044 | 0,200 m | 2,435 m |
| Thang ngoài | 1.002 | 0,167 m | 2,900 m |

Kiểm theo tim đường đi, bước tối đa 10 cm, bán kính 0,30 m, chiều cao 1,78 m. Chỉ tính va chạm hộp đứng trong phép đo thang. Giữ nguyên các hình va chạm và script. 969 tia từ ngoài qua phần cửa đều gặp mặt kính hoặc khung mới. Hai tia từ chiếu nghỉ về đèn và đỉnh tháp C không gặp các tam giác mới hướng về người nhìn. Đã kiểm lại bằng camera editor. Chi tiết lan can mới là phần nhìn thấy, chưa kiểm tương tác bằng Play 1 Client.

Đợt sửa tăng 3 đối tượng trong scene, từ 2.005 lên 2.008, dùng lại một bảng texture. Tắt hai phần cũ và thay mesh ở cụm sảnh. Tổng số đối tượng không cho biết Cost, FPS hay tải đồ họa trên thiết bị. Không thay đổi thiết lập gameplay.

[Phép đo](meridian_metrics.json) · [48 kiểm tra công trình](kiem-tra-cong-trinh.csv) · [Tuyến A–B](navigation.json) · [Dữ liệu MCP](mcp.zip).

Từ thư mục gốc repo, dùng Python với NumPy để đo lại trên bản chụp đã lưu bằng lệnh `python -B -X utf8 RedSignalV2/tools/meridian_check.py --archive`.

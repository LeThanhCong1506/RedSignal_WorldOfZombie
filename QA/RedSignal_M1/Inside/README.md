# RedSignal · Kiểm tra nội thất màn 1

Mở [thư viện ảnh](index.html) để xem từng phòng ở 63 góc, hoặc [video so sánh](noi-that.mp4) để xem 18 cặp trong 54 giây. Hai bên mỗi cặp có cùng vị trí và góc xoay trong Craftland Studio. Hình loa, trục tọa độ, biểu tượng điểm sinh và đường xanh là ký hiệu editor. Một số ảnh cận chỉ để rà mối nối hoặc tầm nhìn. Video ghép từ ảnh MCP.

## Đối chiếu công năng và cách dựng

Mình dùng tên nhóm A–D trong scene, kèm tên thường gọi trên bản đồ đi bộ. Nhóm C và D cùng thuộc Meridian B. Tháp C bên kia công viên và ga Đông có sảnh riêng.

| Vị trí | Chi tiết đã dựng và nguồn tham khảo | Ảnh |
|---|---|---|
| A · Rescue Station 07 | Tách bàn dụng cụ, tủ y tế, bảng điều xe, cuộn ống và ray cửa khỏi lối xe ra vào. Tham khảo cách đặt khoang xe và khu hỗ trợ trong [WBDG Fire Station](https://legacy.wbdg.org/building-types/community-services/fire-station). | [Điều phối](radio.jpg) · [Tủ dụng cụ](garageDesk.jpg) · [Y tế](garageMedic.jpg) |
| B · Corner Market / Westside | Kệ chia nhóm hàng, tem giá, khoảng trống do hết hàng, tủ mát có tay nắm và khe gió. Thêm máy in hóa đơn, biển đóng quầy, bảng tin cạnh lối giao nhận. Tham khảo [FAO về bố trí các quầy](https://www.fao.org/4/y4851e/y4851e09.htm). | [Kệ](shopShelf.jpg) · [Tủ mát](shopCooler.jpg) · [Lối ra](shopS.jpg) |
| C · Municipal Lobby / Meridian B | Quầy tiếp nhận sơ tán, tuyến di chuyển, danh sách ca đêm, bảng chuyển người, cụm màn hình, tủ chìa khóa, kệ hồ sơ và sổ biểu. Giữ nguyên cầu dao, cửa cuốn và vùng kích hoạt. Tham khảo [DC DGS Workplace Guidelines, mục Lobby / Reception](https://dgs.dc.gov/sites/default/files/dc/sites/dgs/publication/attachments/2024%20DC%20DGS%20Workplace%20Guidelines_Reduced%20Size.pdf#page=56). | [Sảnh](hallEast.jpg) · [Trực](desk.jpg) · [Tủ chìa khóa](securityW.jpg) · [Kho](rearRoom.jpg) |
| D · Switchback Stairs / Meridian B | Nẹp dọc, đèn, chỉ số tầng trên chiếu nghỉ, bảng lên sân đáp. Cắt phần trần sảnh vượt lên sàn thang, kết thúc phần ốp sát mép chiếu nghỉ. | [Chiếu nghỉ](southTurn.jpg) · [Cửa mái](skyDoor.jpg) |
| North Park · tháp C bên kia công viên | Hai bộ khung thang máy, đèn trạng thái, nút gọi, bảng tầng, trần nan, sàn huy hiệu C, quầy khách và ghế chờ. Bố trí biển và nút theo các thành phần minh họa của [U.S. Access Board](https://www.access-board.gov/ada/guides/chapter-4-elevators-and-platform-lifts/). | [Thang máy](atriumLift.jpg) · [Quầy khách](atriumDesk.jpg) |
| East Station · ga Đông | Bảng hủy chuyến 23 giờ 40 nhìn được từ lối chính, máy bán vé ngoại tuyến, khe chuyển vé, ghế và bảng tuyến. Tham khảo [Network Rail về màn hình ở điểm quyết định](https://www.networkrail.co.uk/wp-content/uploads/2022/03/NR_GN_CIV_200_03-Station-Facilities-Amenities.pdf#page=39). | [Bảng chuyến](board.jpg) · [Quầy vé](ticket.jpg) |

## Các lượt sửa và kiểm chứng

1. Chụp mốc ban đầu ở 63 góc. Kiểm tra từ cửa, từ trong phòng quay ra, tại quầy, ở khu phụ, bốn hướng và nhìn lên trần. Đối chiếu tên, vị trí và va chạm với dữ liệu MCP.
2. Kiểm tra hình học trước nhập. Hạ nẹp cửa tháp C, nới hộp va chạm vừa kệ hồ sơ, bỏ mũi tên lệch hướng trên biển lên mái.
3. Sau lần nhập đầu, Studio trả đúng mã vật liệu và texture nhưng ảnh cho thấy màu xám đồng nhất. Làm mới texture và vật liệu, gắn lại vào nhóm mesh, rồi chụp đối chiếu [phòng trực](fix-desk.jpg). Chưa xác định nguyên nhân bên trong trình dựng hình của Studio.
4. Kiểm riêng mặt trang trí ngoài các khối va chạm. Trần cũ lấn chiếu nghỉ ở 45 mẫu mỗi chiều. Khoét trần sát mép sàn, chỉnh các thanh nẹp và biển. [Đối chiếu chiếu nghỉ](fix-southTurn.jpg). Dời biển lối ra khỏi bạt hiên, hạ khung tủ mát và thu hẹp ô kính che chữ. [Đối chiếu cửa chợ](fix-shopS.jpg).
5. Build Release, mở lại, so dữ liệu và ảnh cùng góc. Một lần Studio chưa vẽ nhóm chợ dù mã mesh và kích thước đã đúng. Bật lại nhóm này, đặt lại vật liệu, lưu và build lại. Kiểm riêng 17 góc sau khi mở lại, trong đó có 9 góc của chợ. Đối chiếu camera lúc vào và ra từng đợt. Xem [danh sách góc](goc-chup.json).

## Kết quả kỹ thuật

- Từ 2.008 lên 2.016 đối tượng, không tính nút gốc. Thêm 8 nhóm mesh dùng chung một vật liệu, một texture 2.048 × 2.048, tổng 19.472 tam giác đang gắn mới và 10 hộp va chạm cho khu hồ sơ. RS43 thay ba mesh con của RS42, không đặt thêm bản trùng. Một khung kính cũ ở chợ được thu hẹp và dời ngang. Giữ nguyên 6 đối tượng có script.
- [48 phép kiểm công trình](kiem-tra-cong-trinh.csv) đạt. 23 đường kiểm với 3.938 mẫu không gặp mặt trang trí mới trong vùng kiểm. Kiểm khoảng từ 5 cm đến 1,78 m trên mặt đi, bán kính 30 cm, dùng hộp bao từng mặt. Hai chiều thang có 522 mẫu mỗi chiều, bậc lớn nhất 20 cm, khoảng trống nhỏ nhất tính theo hộp va chạm là 2,435 m. Năm tia nhìn tới tháp C không gặp phần trang trí mới.
- [Kiểm tuyến](navigation.json) gồm 8.851 mẫu, không hụt nền hoặc chạm các hộp và mẫu vật thể đã lập hồ sơ. Còn 64 mesh ngoài thư viện hình học của phép kiểm chung. Phần mới được kiểm thêm riêng. Dữ liệu MCP ở [mcp.zip](mcp.zip), có thể chạy lại bằng `python -B RedSignalV2/tools/inside_check.py --archive` từ gốc repo, có Python 3.11+, NumPy và Pillow.
- Build Release thành công. Tại thời điểm kiểm, 5 nhóm log lỗi client, server, build, editor và resource trả về danh sách rỗng. Chưa chạy Play 1 Client, chưa đo FPS hoặc Cost mới. Ba điểm sinh vẫn có cấu hình khóa di chuyển như ban đầu. Màn hình, nút gọi, bảng điều phối và máy vé là chi tiết tĩnh. Chưa thử kích hoạt cầu dao và đi qua cửa cuốn bằng nhân vật. Phép kiểm tách riêng trạng thái đóng và giả lập bỏ lá cửa.

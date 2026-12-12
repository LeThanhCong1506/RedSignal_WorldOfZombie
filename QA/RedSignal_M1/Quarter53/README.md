# RedSignal · Quận trung tâm và sân đáp B-07

[Sơ đồ 8 lô](ban-do.png) · [So sánh 36 giây](doi-chieu.mp4) · [Dữ liệu QA](kiem-tra.json)

Đối chiếu gara A, chợ B, sảnh và phòng bảo vệ Meridian, thang lên mái, tháp C và ga Đông. Chữ cái của nhóm trong Studio có chỗ khác với tên trên sơ đồ nhiệm vụ nên báo cáo ghi tên địa điểm.

## Các lô đã xây

Chọn lô có đủ nền và khoảng lùi, giữ bãi đỗ, đường ray, sân nhận hàng, sân thể thao và công viên. Tám tòa mới là ngoại cảnh có va chạm. Cửa và biển hiệu trên các tòa phụ dùng để trang trí. Chưa tạo nhiệm vụ hoặc nội thất trong các tòa mới.

| Số | Tòa nhà | X, Z (m) | Số tầng | Cao tới đỉnh mái kỹ thuật (m) |
|---|---|---|---|---|
| 1 | Westridge | -111, -64 | 11 | 37.33 |
| 2 | RailSide | 130, -64 | 9 | 30.91 |
| 3 | Lantern | -8.6, -65 | 8 | 27.69 |
| 4 | Foundry | -108.45, -6 | 10 | 34.1 |
| 5 | Union | -131.9, 33 | 9 | 30.89 |
| 6 | ParkWest | -7.2, 106 | 11 | 37.31 |
| 7 | ParkEast | 27.1, 106 | 8 | 27.68 |
| 8 | Signal | 130.4, 109.3 | 9 | 30.91 |

## Mặt phố và hiệu năng

Đã thêm chi tiết cho 95 khối nhà và mái hiện hữu. Trong đó 60 mặt tiền có thêm khung cửa hoặc mái che và 24 khối đế văn phòng được chỉnh riêng. Thêm lối lát và chi tiết sân tại 15 căn nhà nhỏ. Số khối này không cộng dồn với số mặt tiền.

Bản cập nhật thêm 36 nhóm dùng chung một vật liệu và một ảnh texture 2048 × 2048. Tổng 62.441 tam giác mới. Số đối tượng tăng từ 2.067 lên 2.103. Không suy ra Cost hoặc FPS từ số đối tượng.

## Kiểm tra

1. Đọc nền tại 7.688 điểm, kiểm tra 8 mặt bằng trước khi dựng. Đã dịch Park East 1 m để tránh cột đèn.
2. Kiểm tra 2.720 điểm quanh nhà mới, 8.851 điểm hai tuyến đi bộ và 48 phép kiểm kiến trúc. Không thấy hụt sàn hay va chạm chắn lối trong dữ liệu đã xét.
3. Kiểm tra lối từ cầu thang tới tâm chữ H và chiều ngược lại trên ba làn, 1.272 điểm. Bậc cao nhất đo được 5,1 cm.
4. Rà ảnh trong editor, nạp lại texture khi vật liệu hiển thị trắng. Đối chiếu 6 góc đã sửa sau khi mở lại scene.
5. Build release thành công. Không có lỗi trong 5 nhóm log Studio lúc đọc. Đã đối chiếu vị trí, kích thước và vật liệu các nhóm sau khi mở lại scene.

Kiểm tra hình học dựa trên các hộp va chạm, mặt đường đã đo và vùng ước lượng của một số mẫu. Các đường xanh và biểu tượng âm thanh thuộc editor. Video ghép từ ảnh chụp Studio. Chưa chạy Play bằng nhân vật, chưa đo Cost hoặc FPS mới.

## 40 cặp ảnh cùng góc

| Góc máy | Đối chiếu |
|---|---|
| [Gara A   /   Bàn điều phối](dispatch.jpg) | Bốn tờ phiếu đã nằm trên bàn, có kẹp và vạch ghi chú. Đệm mới đỡ bộ đàm. |
| [Gara A   /   Khu bảo dưỡng](workbay.jpg) | Bổ sung thanh đỡ và kẹp giữ cho tám dụng cụ treo trên bảng. |
| [Chợ B   /   Quầy thu ngân](marketentry.jpg) | Giữ nguyên khay hàng và máy tính tiền đã căn ở lần trước. |
| [Chợ B   /   Cửa sau](marketback.jpg) | Giữ thùng hàng trong ô nhận hàng, chừa lối qua cửa sau. |
| [Meridian   /   Quầy trực](hallDesk.jpg) | Đưa thùng tiếp tế về phía trong quầy và đặt chân thùng đúng cao độ sàn. |
| [Meridian   /   Phòng bảo vệ](desk.jpg) | Lùi bàn khỏi nẹp tường, căn màn hình và bàn phím để thấy cả ba camera. |
| [Meridian   /   Lối vào phòng](office.jpg) | Kiểm tra vị trí ghế, bàn và hành lang đi về phía cầu dao. |
| [Meridian   /   Chiếu nghỉ](turn.jpg) | Giữ lối quay trên thang và tầm nhìn qua cửa sổ. |
| [Meridian   /   Cửa lên mái](skyDoor.jpg) | Biển chỉ hướng B-07 nằm trên tường đối diện cửa ra mái. |
| [Tháp C   /   Sảnh](atriumDesk.jpg) | Bổ sung đế đỡ biển và tấm lót trên quầy tiếp khách. |
| [Ga Đông   /   Quầy vé](ticket.jpg) | Bổ sung giá treo biển đóng cửa và chân đỡ thiết bị đọc thẻ. |
| [Ga Đông   /   Phòng chờ](waiting.jpg) | Căn đế các hàng ghế, giữ nguyên kiện hành lý bỏ lại. |
| [01   /   Westridge](westLot.jpg) | Xây ở nửa lô phía đông. Các ô đỗ xe còn nguyên bên trái. |
| [02   /   RailSide](eastLot.jpg) | Đặt tòa bên phải cầu cạn. Giữ khoảng trống phía đường ray. |
| [03   /   Lantern](southLot.jpg) | Giữ lối đi bên khu nhận hàng của chợ. |
| [04 và 05   /   Phố phía tây](westPost.jpg) | Foundry và Union bổ sung mặt tiền ở hai bên đại lộ. |
| [06 và 07   /   Sau công viên](northLot.jpg) | Hai dãy nhà lùi về hai phía, giữ khoảng mở sau tháp C. |
| [08   /   Khu đường sắt](railLot.jpg) | Giữ các vạch đỗ xe ở phía nam tòa Signal. |
| [Westridge   /   Phố phía tây](streetW.jpg) | Mặt tiền hiệu thuốc, mái che, cửa cuốn và dải gờ chia tầng. |
| [RailSide   /   Phố phía đông](eastStreet.jpg) | Khối đế hai tầng, cửa kính và các hàng cửa sổ trên thân nhà. |
| [Lantern   /   Sau chợ](streetS.jpg) | Khách sạn nằm bên cạnh điểm nhận hàng, phía ngoài tuyến xuyên chợ. |
| [Union   /   Đại lộ](postStreet.jpg) | Mặt tiền ngân hàng và khoảng lùi khỏi lề đường. |
| [Park West](streetN.jpg) | Tòa mới nhìn từ lối băng qua đường phía bắc công viên. |
| [Park East](parkSide.jpg) | Đã dịch tòa 1 m về tây để chừa lối quanh cột đèn. |
| [Signal   /   Bên đường ray](railStreet.jpg) | Kiểm tra tầng trệt và lối đi về phía bắc. |
| [West Annex](annex.jpg) | Cửa, đèn và biển số nhà mới. Mái đón lùi khỏi cột đèn. |
| [Civic Archive](offices.jpg) | Bổ sung khung cửa, biển số và chi tiết hai bên cửa chính. |
| [Dãy nhà phía nam](terrace.jpg) | Khung mái đón, gờ cửa và kính tầng trệt có chiều sâu. |
| [Dãy cửa hàng phía tây](shops.jpg) | Biển quán cà phê, khung kính, tay nắm và ô cửa hai bên. |
| [Khu nhà thấp tầng](courWide.jpg) | Phủ phần nền lưới bằng sân chung, mép lát và lối đi. |
| [Khu dân cư ven kênh](canal.jpg) | Đối chiếu nền sân trước nhà, bậc cửa và lề đường. |
| [Khu phố nhìn từ trên cao](towers.jpg) | Đối chiếu chiều cao các khối và thiết bị kỹ thuật trên mái. |
| [Tuyến gara tới trung tâm](high.jpg) | Kiểm tra khoảng hở giữa các khối cao tầng và đèn cứu hộ. |
| [Toàn cảnh phía tây](districtHigh.jpg) | Kiểm tra mái, đường phố và quan hệ giữa nhà mới và cũ. |
| [Sân đáp B-07   /   Mặt bằng](padPlan.jpg) | Giữ chữ H và vòng trắng. Bổ sung viền vàng, đèn biên và các tấm mặt sân. |
| [B-07   /   Cửa buồng thang](padGate.jpg) | Vạch rẽ, mũi tên, biển chỉ dẫn và tủ cứu hỏa bên ngoài cửa thang. |
| [B-07   /   Lối ra sân](padWalk.jpg) | Đi theo vạch dẫn về phía sân đáp, qua dải chuyển tiếp ở mép sân. |
| [B-07   /   Khu kỹ thuật](padApproach.jpg) | Bổ sung biển nhận diện, cửa gió, đường ống và chi tiết dọc mép sân. |
| [B-07   /   Toàn sân](padOblique.jpg) | Đối chiếu khu đáp, thiết bị ngoại vi, cột đèn và lối đi. |
| [B-07   /   Nhìn về tháp C](padSight.jpg) | Hai tòa phía bắc nằm ngoài trục chính từ mái tới tháp. |

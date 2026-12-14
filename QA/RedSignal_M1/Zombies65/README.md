# RedSignal M1 · Kiểm tra bộ điều phối zombie

[Sơ đồ 11 chặng xét sinh](index.html) · [Mã FC phía máy chủ](../../../Assets/RedSignal/Gameplay/DQInfectedDirector.fcg) · [Kiểm thử](../../../RedSignalV2/tests/test_director65.py)

## Bản sửa sau video ngày 14/12/2026

- Bỏ phép đọc `ChaseTarget` gây lỗi gán `Object` cho `FightingEntity` tại dòng 250 cũ. Zombie lảng vảng dùng AI gốc. Với đợt truy đuổi, bộ điều phối lưu mục tiêu đã giao và chỉ giao lại khi người đó rời nhóm đang đứng vững và còn người thay thế trong 27 m.
- Tại gara A, đợt bổ sung trong sảnh C và chân thang ra công viên, bộ điều phối có thể tìm lại lối vào tối đa 3 lần trong 4,5 giây ban đầu. Vẫn kiểm tra khoảng cách 9 m, hướng nhìn, vật cản, sức ép và giới hạn số zombie. Nếu tia đầu chạm người hoặc vật quá gần, kiểm tra xem còn vật che nào xa hơn trên cùng tia.
- Sau khi cấp trang bị đầu trận, đợi ô đồ và trạng thái trên tay cập nhật riêng. Không cấp lại khi đã có xác nhận tạo vật phẩm. Giãn thời gian giữa các lệnh chọn ô. Không tính lệnh thành công là đã cầm vật phẩm.
- Toàn bộ 144 bài tự động đạt, gồm 24 bài điều phối và 13 bài trang bị trên dữ liệu mô phỏng. Bản release được tạo thành công. Đọc lại mã nguồn và hai vị trí gắn script qua MCP đều khớp. Tám nhóm log không trả lỗi tại thời điểm build. Kết quả này chưa xác nhận hành vi trong trận.
- Kiểm tra hình học trên bản chụp MCP `fix67_before` với 2.071 đối tượng, không sửa hình học cảnh. Có 58 vị trí riêng và 70 lượt tham chiếu trong 11 chặng. Cả 16 góc thử đều còn điểm ứng viên cho người đi một mình và nhóm ba người. Độ lệch so với nền là 7–7,1 cm. Khớp 207 mesh, còn 64 mesh chưa đối chiếu được. Chưa xác nhận đường đi thực tế qua các vật cản đó.

Khi chơi lại từ gara, đối chiếu log máy chủ với hình trên client.

| Tín hiệu | Cách đọc |
|---|---|
| `[RS66] held` | Máy chủ thấy vật phẩm trên tay. Kiểm tra lại hình nhân vật trên client. |
| `[RS66] timeout` | `ready` đếm lượt nhân vật sẵn sàng, `grants` và `created` ghi việc cấp, `seenSlot` ghi ô đồ, `requests` và `accepted` ghi việc chọn ô. |
| `[RS65] blocked` | `rangeOrRoute` là sai cự ly hoặc nhánh đường, `visibleOrNear` là lộ hoặc quá gần, `occupied` là điểm bị chiếm. `createFailed` báo lỗi tạo. |
| `skip-pressure-or-cap` | Chủ động giảm áp lực hoặc đã đạt giới hạn. Không bù đợt này. |

## Mốc triển khai ban đầu

- Vùng `Guard room breaker zone` dùng cả `DQSecurityBreaker.fcg` và `DQInfectedDirector.fcg`. Script mới đọc độ mở của cửa cuốn đã đăng ký với khóa `EResSceneRescueDistrict.ShutterLeaf`. Không sửa thời gian nâng cửa.
- Trong hai lần đọc đủ 2.071 đối tượng trước và sau khi gắn, chỉ danh sách script tại vùng này thay đổi. Zombie được tạo lúc chơi bằng `CreateMonster` và `MonsterType.Regular`. Số đối tượng ở editor không biểu thị Cost hoặc FPS trong trận.
- Đã biên dịch toàn bộ Assets bằng `D:\Hoc_Tap\Craftland Studio\resources\LocalData\Utilities\UGCLanguage\release\fccompile.exe`. 123 bài tự động đạt, trong đó 16 bài đọc và thử các nhánh quyết định từ FC trên dữ liệu mô phỏng.
- Studio từng báo `FCGExport instance already set` khi đóng gói lại. Sau khi mở lại Studio, mã FC đọc từ MCP trùng với bản local. Build release thành công, đầu ra `Temp/Build/FEUserLevelData.bytes`. Tại thời điểm kiểm tra, tám nhóm log client, server, AI, editor, resource, system, build và release không trả về lỗi. Chưa có bằng chứng chơi thử trong trận.
- 55 vị trí riêng, 62 lượt tham chiếu. Tại 14 vị trí quan sát thử trên hai tuyến, cả tình huống một người và ba người đều còn ít nhất một điểm ứng viên trong mô hình hộp va chạm. Vị trí được đặt cao hơn bề mặt đo được khoảng 7 cm. Không có điểm nào nằm trong cabin hay trên sân D2.
- Phép đo dùng hộp va chạm và các bề mặt đã đối chiếu. 64 mesh không khớp bộ mặt phẳng lưu trước đó. Chưa xác minh đường đi bằng NavMesh, kính trong, camera xoay tự do, sát thương thực nhận hoặc độ trễ mạng.

## Các vòng sửa

1. Hai lối vào gara còn quá ít lựa chọn khi đồng đội đứng ngang. Thêm vị trí khuất phía hông và điều chỉnh độ cao theo từng mặt đường.
2. Khi ba người đi song song, có góc giữa đại lộ và công viên làm lộ toàn bộ điểm dự kiến. Bổ sung hướng dự phòng. Giới hạn điểm phía sau theo nhánh chợ hoặc đại lộ để tránh gọi đàn ở bên kia dãy nhà.
3. Khi xuất phát giữa tuyến, người tới muộn ở gara từng có thể kích hoạt lại đợt đầu. Chặn kích hoạt ngược. Thử thêm trường hợp một người đã lên D2 và hai người vẫn ở sảnh D.

## Đọc log khi chơi

Lọc `[RS65]` trong log máy chủ. `t` là thời gian game tính bằng ms, `lane` là số chặng trên sơ đồ, `live` là số con do bộ điều phối theo dõi và `cap` là giới hạn xét sinh. `phase` đi từ 0 tăng áp lực, 1 giữ cao trào, 2 hạ nhiệt, 3 nghỉ. `offer` là số đề nghị, `spawn` ghi số còn lại trong đợt sau mỗi lần tạo.

| Thử trong trận | Điều cần xác nhận |
|---|---|
| Solo từ gara, lần lượt đi mỗi đường | Có log khởi động, thấy quái ở các vị trí hợp lý, quái chủ động đuổi và người chơi có thể hạ quái. Đổi hướng lúc qua xe để tìm chỗ kẹt. |
| Ba người chia đường | Không xuất hiện sát đồng đội ở nhánh kia. Theo dõi có thể nhìn thấy quái đột ngột khi xoay camera mà nhân vật không xoay theo. |
| Cầu dao khi đội còn khỏe | Cửa bắt đầu nâng gọi tối đa 4 con. 6 giây sau, tối đa 3 con nếu còn giữ sảnh. |
| Cầu dao khi một người gục | Bỏ tiếp viện tùy chọn, cửa vẫn nâng. Kiểm tra sau 10 giây yên tĩnh không trả lại lượt đã bỏ. |
| Mái C → công viên → D | Thử lối thang ngoài, khả năng bám đuổi qua bậc, đổi mục tiêu khi có người gục, không sinh trong cabin hoặc trên bãi đáp D2. |

### Tái kiểm tra

Chạy từ thư mục RedSignal. Công cụ hình học nhận tên snapshot đầy đủ đã xuất từ MCP trong thư mục làm việc của công cụ hoặc thư mục đặt qua biến môi trường `RS_TEST_SNAPSHOT`. Script dựng sơ đồ lấy tọa độ trực tiếp từ FC.

```powershell
python -B -X utf8 -m unittest discover -s RedSignalV2/tests -p test_director65.py -q
python -B -X utf8 -m unittest discover -s RedSignalV2/tests -p test_loadout66.py -q
python -B -X utf8 RedSignalV2/tools/director65_qa.py fix67_before
python -B -X utf8 RedSignalV2/tools/director65_map.py
```

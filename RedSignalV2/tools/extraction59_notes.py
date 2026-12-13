"""Generate the environment handoff and retained future gameplay binding notes."""
def text(r):
    n=lambda i:f'{i:,}'.replace(',','.')
    stats=r['geometry']
    total=stats['instance_triangles']
    length=r['length']
    far=length['Meridian']+length['Park']+length['Lobby']
    near=length['Ring']+length['Pad']
    assert r['build'] and not r['failed'] and not r['door_errors'] and not r['building_issues']
    assert r['photos']==dict(pairs=58,repeat=44,video_seconds=60)
    assert r['rays']['roof']==529 and r['rays']['cross']==187
    return f"""# RedSignal · Rút từ Meridian sang tháp D

[So sánh 58 góc chụp](index.html) · [Video ghép ảnh một phút](doi-chieu.mp4) · [Thông số kiểm tra](kiem-tra.json)

## Đường đi trong bản dựng

| Đoạn | Khoảng đi | Thay đổi |
|---|---:|---|
| [C · Mái Meridian](exitRefusal.jpg) | 90,36 m | Từ lối lên mái qua vòng đáp, trạm phân loại và biển đóng sân tới thang thép bên ngoài. Bốn vế thang dẫn xuống vỉa hè. |
| [Công viên](parkPlan.jpg) | 58,44 m | Vạch sang đường trên nền nâng, hàng cây và ghế, rào phân luồng, lều y tế, xe đẩy và biển hướng tới D. |
| [D · Tầng trệt](liftLobby.jpg) | 14,96 m | Qua mái đón, quầy tiếp tân và cửa thang đến giữa cabin. |
| [D · Mái](liftRingEast.jpg) | 26,14 m | Từ giữa cabin thứ hai ra vành phía đông, đi vòng qua khoảng trống ở giữa. |
| [D2 · Sân đáp](padOrbit.jpg) | 10,99 m | Qua dốc 1 m, lên sân rộng 16 × 16 m. Có đèn viền, chữ H, vòng đáp, mã sân, biển đón và dầm đỡ. |

Chiều dài đo theo tim đường, khoảng {far:.1f} m trước khi chuyển tầng và {near:.1f} m từ cabin trên tới giữa sân. Lối thang thép ở C hẹp, ưu tiên đi một hàng. Các mốc C và D là tên theo cốt truyện mới. Meridian vẫn dùng mã sân B-07 trong kiến trúc cũ.

## Hai cabin

- [Tầng trệt](liftGroundIn.jpg) có tâm sàn tại (14, 0.205, 89.6), ngưỡng Z = 88.35 và số 00. [Tầng trên](liftRoofIn.jpg) có tâm sàn tại (14, 33.525, 93.6), ngưỡng Z = 92.35 và số 09. Cửa đều hướng nam.
- Mỗi tầng có vỏ cabin, hai cánh trượt và bảng số riêng. Các vật thể có tên bắt đầu bằng RS59Airbridge Lift59Ground hoặc Lift59Roof. Tệp dữ liệu lưu ID trong mục cabins. Không thay ID của công trình gốc.
- Cửa đang mở. Ở bản sao dữ liệu dùng để kiểm tra, dịch riêng mỗi cánh vào 1,055 m thì lối vào bị chặn. Độ chênh sàn vật lý qua ngưỡng tối đa 2,5 cm và khoảng thông đầu tối thiểu 2,437 m.
- Hai cabin cùng hướng và kích thước. Tâm cabin trên lệch 4 m về hướng bắc do cần giữ vành ngoài và khoảng trống ở giữa. Khi làm gameplay cần bảo toàn vị trí tương đối trong cabin và góc nhìn.
- Số tầng, nút gọi, vệt đèn và biển báo hiện là chi tiết hình ảnh. Chưa có đếm 20 giây, dịch chuyển, điều khiển cửa, zombie, trực thăng hay cắt cảnh. Hai đoạn đường chưa thông nhau bằng gameplay.

## QA

1. Chụp trước ở 58 góc từ mái đầu, cầu thang, mặt phố, hai ngưỡng cửa, bên trong từng cabin và sân cuối. Sau khi nạp lại vật liệu, chụp kiểm lại 44 góc và dùng ảnh mới nhất cho mỗi cặp. Khung nhìn trước tại vị trí cabin có thể nằm trong vách cũ hoặc trên vành trống. Các nét xanh thấy ở mái Meridian là ký hiệu editor.
2. Trên mô hình đầu, đường đi lệch tâm vướng cột biển và rẽ quá gần khung cửa trên mái. Dời cột biển, lùi điểm rẽ, đưa mũi tên theo vành phía đông. Lượt kiểm sau trên bản đã lưu gồm {n(r['total'])} điểm dọc tuyến với nhiều khoảng lệch. Không phát hiện hụt sàn, bậc quá ngưỡng kiểm tra hoặc vật cản trên đường lấy mẫu.
3. Chạy {r['door_checks']} phép kiểm qua lại và ngang cabin. Đo {n(r['pad_points'])} điểm trên dốc, mặt sân và các hướng quanh tâm. Hai phép kiểm cũ cho nhóm cửa giả và cao độ sân cũ đã được thay bằng kiểm tra sảnh mới cùng nền sân ở 33,64 m.
4. Đo từ trên xuống {n(r['rays']['total'])} điểm bằng Studio, gồm 187 điểm trên lối qua đường và 529 điểm ở sân D2. Tia có thể chạm vật trên cùng, nên phần bên trong cabin và dưới mái được kiểm riêng bằng hình học và camera.
5. Kiểm lại 85 tuyến, 234 đoạn đường và 140 đầu lối qua đường, cả 10 đội hình đã kiểm trên hai nhánh cũ vẫn đạt. Ba điểm sơn tim đường M12 nằm dưới phần nâng mới, 11 điểm cũ nằm dưới sân V27. Đây là lớp dưới của hai đoạn có bề mặt thay thế.
6. Build Release thành công. Sau khi mở lại, năm nhóm log không có dòng lỗi. Đây là kiểm tra trong Studio. Chưa chạy Play 1 Client, chưa đo FPS hay Cost. Các cờ khóa di chuyển ở ba điểm xuất phát vẫn giữ nguyên.

## Hiệu năng

Scene tăng từ {n(r['entities'][0])} lên {n(r['entities'][1])} đối tượng. Thêm 20 nhóm, giữ lại nhưng tắt bốn nhóm hoặc nhãn đã được thay. Số đối tượng hoạt động tăng từ {n(r['active'][0])} lên {n(r['active'][1])}. Các nhóm mới dùng chung một ảnh 2.048 × 2.048 và một vật liệu. Đèn thể hiện bằng dải sáng trên mô hình, không phát sinh nguồn sáng động.

Mô hình mới còn {n(r['added_triangles'])} tam giác sau khi loại các mặt bị che. Tổng có thể đếm trong nhóm mô hình tự dựng tăng từ {n(total[0])} lên {n(total[1])}, tăng ròng {n(total[1]-total[0])} tam giác. Các mô hình ngoài danh mục đo không nằm trong tổng này.
"""

def notes(r):
    v=r['fleet']
    b=r['budget']
    d=r['decor']['counts']
    amount=lambda n: f"{n:,}".replace(",",".")
    n=sum(x['count'] for x in r['rays'].values())
    return f"""# RedSignal · Từ trạm cứu hộ đến sân D2

[Bản đồ và {r['pairs']} cặp ảnh](index.html) · [Video {r['video_seconds']} giây](doi-chieu.mp4) · [Số liệu Studio](kiem-tra.json)

## Sân D2 và tháp D

[Toàn cảnh](padOrbit.jpg) · [Nhìn từ trên](aboveD.jpg) · [Mặt bên](lookD.jpg) · [Dốc nối](padNorth.jpg)

Sân vuông cũ 16 × 16 m chiếm 70,2% đường kính vành tháp khi đo theo chiều ngang. Sân mới rộng 14 m, bằng 61,4% vành tháp 22,8 m. Bốn góc được vát 2,2 m, diện tích mặt sân còn 186,32 m². Tâm dịch 1 m về phía tháp, mép trước lùi 2 m. Dốc và cao độ cũ được giữ nguyên. Đỉnh tháp có tầng kính mở rộng dần, nẹp dọc và giằng đỡ sân. Không đổi chiều cao thân tháp, đường đi quanh vành hay vị trí cabin.

Kích thước dùng cho môi trường game. Vùng trống ở tâm đã được đo hình học. Chưa thử mô hình trực thăng hoặc chuyển tầng bằng nhân vật.

## Mật độ dọc các tuyến

Mốc đếm là bản sau lần tăng trước, ngay trước khi sửa D2. Tính theo tâm đặt trong phạm vi 12 m mỗi bên đường đi ngoài phố, tính cả hai nhánh từ A tới Meridian và đường xuyên công viên. Phần đường trùng nhau chỉ tính một lần. B là Chợ Minh An, C là Meridian, D là tháp bên kia công viên. Mã sân và một số biển cũ trên Meridian vẫn dùng chữ B.

| Đoạn | Xe cũ | Thêm | Sau |
|---|---:|---:|---:|
| A đến B | {v['before']['AB']} | {v['added']['AB']} | {v['after']['AB']} |
| B đến C | {v['before']['BC']} | {v['added']['BC']} | {v['after']['BC']} |
| C đến D | {v['before']['CD']} | {v['added']['CD']} | {v['after']['CD']} |
| Toàn tuyến | 28 | 7 | 35 |

Có thêm năm xe con, một xe chở hàng và một taxi. Bốn xe mở cửa. Số xe trong toàn cảnh từ 84 lên 91. Xe sát vạch sang công viên đã được dịch 16 cm, khoảng hở đo từ xe tới mép phần nâng còn 79 cm.

| Dạng vật dụng | Trước | Thêm | Sau |
|---|---:|---:|---:|
| Mảnh vỡ, nẹp, giấy và hồ sơ | 1.524 | 610 | 2.134 |
| Kiện đồ và vật tư | 20 | 8 | 28 |
| Biển, cọc và rào | 31 | 12 | 43 |
| Vệt nước, dầu | 37 | 15 | 52 |
| Đoạn phanh | 154 | 62 | 216 |
| Mảng vá | 9 | 4 | 13 |

Mỗi loại lấy 40% của số ban đầu và làm tròn đến đơn vị gần nhất. Các nhóm khác đơn vị đếm. Một kiện có thể có nhiều bộ phận. Vệt phanh tính theo đoạn. Các mục trên không tương ứng với số đối tượng riêng trong Studio.

## Kiểm tra và hiệu năng

- Kiểm tra trước khi nhập mô hình, kiểm tra lại sau khi lưu và sau khi build. Tại công viên, hai mảnh giấy đã được dời ra khỏi bồn cây và rào. Đo theo mặt hiển thị ở {amount(n)} điểm trong Studio. Chỉnh cao độ của {r['lifted']} mảnh giấy và đá nhỏ để tránh lớp sơn, bó vỉa và nền lát che mất. Đo lại từng tâm sau khi lưu. Tia từ trên có thể chạm mái hay xe trước khi chạm mặt đường.
- Rà {amount(r['roof']['points'])} điểm trên sân, dốc và vành tháp. Kiểm tra {amount(r['total'])} mẫu đi bộ từ mái Meridian đến sân D2 trên hai cao độ, gồm {r['door_checks']} phép kiểm riêng ở hai cabin ngoài các mẫu trên. Không phát hiện hụt sàn hay va chạm trên lối lấy mẫu. Giữ giới hạn đi một hàng tại đoạn hẹp của thang ngoài.
- Rà 85 tuyến, 234 đoạn, 140 đầu lối qua đường. Cả 10 mô phỏng đội hình trên hai nhánh đều đạt. Ba điểm xuất phát vẫn giữ cờ khóa di chuyển cũ.
- Có {r['pairs']} góc chụp trước và sau, {r['repeat']} góc được chụp kiểm lại. Ảnh lấy từ camera Studio. Ánh sáng và sương có thể khác giữa các lần chụp. Vạch xanh ở một số ảnh là ký hiệu của trình biên tập.
- Riêng lượt sửa tuyến, số đối tượng hoạt động từ 2.270 lên 2.278. Hình học tự dựng đo được từ {amount(b['instance_triangles'][0])} lên {amount(b['instance_triangles'][1])} tam giác. Sân và giằng giảm 74 tam giác. Dùng lại hai vật liệu hiện có, không thêm ảnh texture hay nguồn sáng động. Chưa đo Cost và FPS.
- Build Release thành công. Không chạy Play 1 Client. Video là bản ghép ảnh đối chiếu.
"""

"""Generate the player-facing notes from the final, validated Studio readback."""
def notes(r):
    counters=r['counts']
    a=counters['before'];b=counters['after']
    rows=[]
    def number(n):
        return format(n,',').replace(',','.')
    for name,key in [('Ô tô','cars'),('Mảnh vỡ, giấy, nẹp rơi và hồ sơ','scraps'),
                     ('Cụm hành lý, hàng hóa và vật dụng bỏ lại','scenes'),
                     ('Cọc, biển và rào di động','posts'),('Vệt nước và dầu','film'),
                     ('Đoạn vệt phanh','skid_strips'),('Mảng mặt đường vá','repair')]:
        change=b[key]-a[key]
        pct=f'{100*change/a[key]:.1f}'.replace('.',',')
        rows.append(f'| {name} | {number(a[key])} | +{number(change)} | {number(b[key])} | +{pct}% |')
    roads=r['roads_and_paths']
    hits=r['surfaces']
    assert r['build'] and not r['failed'] and roads['confirmed_meshes']==64
    assert all(n==0 for n in r['errors'].values()),r['errors']
    assert roads['passed_formations']==10 and roads['roads']==85
    assert r['geometry']['extra_triangles']==24953
    assert r['photos']['matched_pairs']==130 and r['photos']['clip_seconds']==48
    return """# RedSignal · Xe bỏ lại và dấu vết sơ tán

[Chọn vị trí trên bản đồ và kéo thanh so sánh](index.html) · [Xem video 48 giây](doi-chieu.mp4) · [Xem dữ liệu kiểm tra](kiem-tra.json)

Có 130 cặp ảnh chụp cùng vị trí và hướng bằng camera Craftland Studio, gồm 85 góc khảo sát đường, 11 góc ngang tầm phố, 5 góc từ trên cao và 29 góc cận cảnh. Video ghép 16 cặp ảnh. Ánh sáng, sương và thời điểm tải vật thể có thể khác giữa hai lượt.

## Thay đổi trên toàn quận

| Hạng mục | Trước | Thêm | Sau | Mức tăng |
|---|---:|---:|---:|---:|
"""+'\n'.join(rows)+f"""

Đếm riêng từng nhóm rồi làm tròn đến đơn vị gần nhất. Một cụm có thể chứa nhiều món và vài mảnh vụn, nên các hàng không cộng thành tổng số đối tượng Studio. Mốc xe cũ gồm 58 xe trong cụm, 8 xe thư viện và xe cứu thương. Sáu rào cố định, cây, đèn, công trình và nội thất nằm ngoài phạm vi tăng mật độ.

- Thêm 10 xe con, 4 xe tải nhẹ và 3 taxi. Có 9 xe mở cửa. Các xe tập trung trên {', '.join(counters['car_roads'])}. Xem [đoạn M06](turn06.jpg), [chiếc taxi M10](cross10.jpg) và [góc trên cao V33](wide33.jpg).
- Phần trang trí trải trên {len(counters['roads'])} tuyến. Mảnh vụn rơi theo cụm sát xe, dọc bó vỉa và quanh hành lý. Các đoạn trống giúp nhận ra lối đi giữa chỗ ùn xe. Xem [vali ở M10](prop07.jpg) và [sọt đổ ở M09](prop05.jpg).
- Sau lượt kiểm đầu, dịch bốn tờ giấy khỏi vạch trắng ở M11, M18, M22, M12 và chỉnh đoạn dây ở M06, V23. Kiểm tra lại {r['photos']['final_rechecks']} hướng nhìn gần những vị trí này và dùng ảnh mới nhất trong thư viện.
- Khi đối chiếu sau lần thay mô hình, nhóm Scatter22 ở M11 và các đoạn gần đó không hiện dù vẫn được đánh dấu đang bật. Đã gắn lại mô hình, tải lại nhóm trong Studio rồi chụp thêm {r['photos']['revisit']} góc. Phép đo cuối xác nhận cả 16 nhóm đều hiện, riêng Scatter22 có {hits['direct_detail_hits']['Scatter22']} điểm chạm trực tiếp. Xem [hộp sơ cứu M11](prop01.jpg) và [bảng tin M12](prop13.jpg).

## Kiểm tra bản đã lưu

1. Đọc lại scene sau khi lưu và build. Giữ nguyên các thuộc tính đã kiểm của 2.245 đối tượng ban đầu. Tổng sau chỉnh là 2.271.
2. Kiểm tra 600 điểm tiếp đất ở bánh xe, 19.575 điểm dưới thân xe, khoảng mở cửa và 89 vùng qua đường hoặc ô dừng. Các phép đo này áp dụng cho 75 xe ghép từ mô hình tự dựng.
3. Đối chiếu {number(hits['flat_samples'])} điểm trên phần trang trí sát nền và {number(hits['prop_samples'])} điểm dưới các cụm lớn. Với 2.195 lần đo từ trên xuống ở tâm các vị trí mới, không điểm nào thấp hơn mức nền dự kiến. Tia có thể chạm chính vật thể, mái che hoặc cầu vượt trước mặt đường.
4. Kiểm tra 85 tuyến, 234 đoạn và 140 đầu lối qua đường. Trong {number(roads['rays'])} tia đo bổ sung, {number(hits['confirmed_ground_rays'])} tia khớp đúng tên và cao độ của 64 bề mặt. Những tia chạm vật khác hoặc không phân biệt được tên đã bị loại khỏi số xác nhận.
5. Cả 10 trường hợp đội hình trên hai nhánh đều qua phép kiểm hình học. Đã kiểm {number(roads['nav_samples'])} điểm đường đi, {number(roads['formation_samples'])} điểm theo đội hình cùng 48 điều kiện ở các tòa nhà. Giữ nguyên các điểm xuất phát.
6. Build Release thành công. Khi đọc lại sau build, Studio trả về 0 dòng lỗi trong các nhóm editor, resource, build, client và server. Chưa chạy trận Play 1 Client. Cả ba điểm xuất phát đang có cờ khóa di chuyển, cần kiểm tra thời điểm mở khóa trong trận.

## Chi phí và giới hạn

Gộp phần mới thành 10 nhóm xe và 16 nhóm chi tiết mặt đường. Chỉ thân và cabin xe có thêm va chạm, tổng cộng 34 hộp. Trang trí nhỏ không chặn nhân vật. Dùng lại vật liệu và ảnh có sẵn. Năm nhóm được cập nhật tại chỗ khi chỉnh giấy và dây, không hiển thị trùng phiên bản cũ.

Phần mới thêm 24.953 tam giác. Trong những mô hình tự dựng có dữ liệu đo được, tổng tăng từ 330.343 lên 355.296, khoảng 7,6%. Còn 1.504 lượt dùng mô hình ngoài thống kê tam giác. Chưa đo Cost và FPS trong game.

Một số ô kiểm tra gần gốc cây, cột đèn hoặc vạch cũ dưới nền cao V27 được ghi riêng trong tệp dữ liệu. Những vị trí này có từ trước. Các phần bị che như dưới xe và cầu vượt không thể đánh giá chỉ bằng một góc chụp.
"""

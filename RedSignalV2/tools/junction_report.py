"""Publish matched Craftland Studio stills and re-open checks for Rescue 07."""
from media import board
from studio_v2 import D, read, ROOT
from PIL import Image
import av
import numpy as np

Q = ROOT / 'QA/RedSignal_M1/JunctionA'
TEXT = {
    'user': ('Gara A  /  Góc ban đầu', 'Đường chính chạy ngang trước gara. Nhánh vào trạm cứu hộ nối vuông góc với đường chính.'),
    'angle': ('Nút giao nhìn từ gara', 'Hai làn 3 m trên mỗi nhánh. Cửa vào bãi xe tách khỏi phần đường chạy thẳng.'),
    'map': ('Toàn khu trạm cứu hộ', 'Đường từ gara tới phố chợ giữ nguyên bề rộng. Bắc ở phía trên.'),
    'cross': ('Nút chữ T  /  Nhìn thẳng xuống', 'Chỉ còn một tim đường ngang. Vạch đi bộ qua phố nằm bên ngoài miệng giao lộ.'),
    'view': ('Từ nút giao nhìn về trạm', 'Hai mép đường chạy song song từ nút giao đến phần đường trước chợ.'),
    'south': ('Từ phố chợ nhìn về gara', 'Kiểm tra vị trí hàng xe, tim đường và khoảng trống bên xe cứu thương.'),
    'street': ('V17  /  Nhìn về phía tây', 'Vạch giữa đường ngắt ở nút giao. Vạch dừng nằm trên làn tiếp cận.'),
    'gate': ('Cổng gara A', 'Góc nhìn từ cổng về lối sang đường và hướng đi của đội.'),
    'bay': ('Khoang xe cứu thương', 'Lối lên xuống xe nằm trong sân trạm. Vạch qua đường nối hai bên sân.'),
    'west': ('Góc tây nam', 'Bốn chỗ đỗ nằm sát đường chính. Dải sơn đứt đoạn đánh dấu lối vào bãi.'),
    'left': ('Đầu phía tây', 'Kiểm tra mối nối đường ngang với đường tiếp cận ở đầu khu trạm.'),
    'parking': ('Từ đường vào bãi xe', 'Vạch trắng chia khoang đỗ tách khỏi tim đường màu vàng.'),
    'approach': ('Đường M33 nhìn từ trên', 'Ba xe dừng trong cùng một làn. Làn còn lại thông từ trạm tới phố chợ.'),
    'east': ('Vỉa hè phía đông', 'Kiểm tra đầu vạch đi bộ và lối rẽ về khu nhận hàng.'),
}


def fmt(n):
    return f'{n:,}'.replace(',', '.')


def main():
    poses = read('junction_angles')
    assert poses == read('junction_pre_poses') == read('junction_final_poses')
    assert len(poses) == len(TEXT) == 14 and {n for n, _, _ in poses} == set(TEXT)
    qa = read('junction_qa_junction_reopen')
    assert read('junction_build')['success']
    for name, _, _ in poses:
        paths = [D / folder / (name+'.png') for folder in ('junction_pre','junction_final')]
        with Image.open(paths[0]) as a, Image.open(paths[1]) as b:
            assert a.size == b.size, name
            a.verify()
            b.verify()
    Q.mkdir(exist_ok=True, parents=True)
    video = Q/'doi-chieu.mp4'
    index = []
    with av.open(str(video),'w') as movie:
        stream = movie.add_stream('libx264',rate=10)
        stream.width, stream.height, stream.pix_fmt = 1600, 720, 'yuv420p'
        stream.options = {'crf':'18','preset':'veryfast','threads':'3'}
        for i,(name, _, _) in enumerate(poses):
            title, note = TEXT[name]
            sheet = board(title,note,'junction_pre/'+name,'junction_final/'+name,i+1)
            sheet.save(Q/(name+'.jpg'),quality=93,subsampling=0)
            index.append(f'| 00∶{3*i:02d} | [{title}]({name}.jpg) | {note} |')
            pixels = np.asarray(sheet)
            for _ in range(30):
                for packet in stream.encode(av.VideoFrame.from_ndarray(pixels,format='rgb24')):
                    movie.mux(packet)
        for packet in stream.encode():
            movie.mux(packet)
    with av.open(str(video)) as source:
        assert sum(1 for _ in source.decode(video=0)) == 420
    roads,tracks,nav = qa['road'],qa['tracks'],qa['nav']
    assert not any(t['outside'] for t in roads.values())
    assert not any(t[k] for t in tracks.values() for k in ('unsupported','obstructions','preset_review','high_steps_xz'))
    assert not any(nav[k] for k in ('unsupported','box_contacts','preset_contacts'))
    log_errors = sum(len(read('junction_log_'+k)) for k in ('server','client','resource','editor','build'))
    lines = [
        '# RedSignal  /  Nút giao gara A','',
        '[Góc ban đầu](user.jpg) · [Nhìn thẳng xuống nút giao](cross.jpg) · [Toàn khu](map.jpg) · [Video 42 giây](doi-chieu.mp4)','',
        'Đường ngang V17 và đường vào trạm rộng 6 m, mỗi chiều 3 m. Hai tim đường cắt nhau tại X −45 m, Z −136 m. Vạch đi bộ qua V17 nằm phía đông miệng giao lộ. Ba lối sang đường có cùng bề rộng 2,4 m.','',
        '## Đối chiếu sau khi mở lại scene','',
        f'- Build release thành công. Năm nhóm log MCP trả về {log_errors} bản ghi lỗi tại thời điểm kiểm tra.',
        f'- {fmt(sum(r["samples"] for r in roads.values()))} điểm tại bốn vùng đường và mép nối nằm trong khoảng cao độ cho phép của phép đo.',
        f'- {len(tracks)} vệt trên bảy lối đi có đủ mặt đỡ. Không phát hiện hộp va chạm chặn đường trong {fmt(sum(t["samples"] for t in tracks.values()))} mẫu.',
        f'- {fmt(qa["queue_samples"])} mẫu dưới ba xe cho thấy xe nằm trong cùng một làn.',
        f'- Hai tuyến nhiệm vụ và lối từ vùng sinh có {fmt(nav["samples"])} mẫu. Không phát hiện thiếu nền hoặc giao cắt với hộp vật cản theo mô hình đo.',
        f'- Còn {nav["unprofiled_meshes"]} mesh toàn scene thiếu dữ liệu bề mặt chi tiết. Kết quả trên dựa vào dữ liệu hình học và ảnh camera editor. Chưa thử chạy xe hoặc đi bằng nhân vật trong client.','',
        '## 14 góc máy','',
        'Mỗi cặp dùng cùng vị trí, hướng nhìn và kích thước ảnh trong Craftland Studio. Video ghép từ ảnh tĩnh, mỗi cặp hiện ba giây.','',
        '| Thời điểm | Ảnh trước và sau | Điểm đối chiếu |','| --- | --- | --- |',*index,'',
    ]
    (Q/'README.md').write_bytes(('\n'.join(lines)).encode('utf-8'))
    print('Verified 14 pairs, 420 H.264 frames, release build and re-open QA.', Q)


if __name__ == '__main__':
    main()

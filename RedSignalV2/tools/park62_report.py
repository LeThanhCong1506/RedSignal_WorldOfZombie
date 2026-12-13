"""Inspectable same-camera evidence, plus raw numeric checks. No UI automation."""
from studio_v2 import D,read
from pathlib import Path
import json,math,shutil,tempfile
from collections import Counter
from PIL import Image
import all57_gallery as g
import all57_report as movie
from park62_mount import verify
from publish import eq
from park62_build import KEY
Q=D.parent/'QA'/'RedSignal_M1'/'Park62'
g.describe('Từ Meridian tới tháp D',"""
town|Một sân đáp trên đỉnh tháp D|Tòa D dịch 26,2 m về phía đông bắc. Nền tháp cũ và phần bên dưới sân nhô ra đã mở thành khoảng xanh.
oldD|Công viên trên nền tháp cũ|Hồ dài nằm chéo cạnh đường đi. Lối qua công viên dẫn tới mái đón của D ở góc trên bên phải.
parkTop|Trục đi bộ mới|Lối lát đá nối trạm sơ tán ở phía nam với sảnh D trên lô vừa dọn ở phía bắc.
link|Hai đầu hành trình|Sân đáp C ở phía nam. Công viên tách điểm phòng thủ đầu tiên khỏi tháp đón D.
towerView|Nhìn qua hàng cây tới tháp D|Từ phía Meridian, nhìn qua hồ, mái che và mặt đứng chính của tháp.
west|Nhìn ngược về Meridian|Đường nhánh vòng sau hồ gặp lối chính ở phía bắc. Đối chiếu vị trí các đèn thấp sát lối đi.
""")
g.describe('Công viên tưởng niệm',"""
park62Plan|Bố cục công viên|Ở cùng cao độ, máy quay cũ nằm trong thân tháp. Sau khi dời D có thể nhìn xuống mặt hồ và các lối đi.
corridor|Hết lối đi của trạm sơ tán|Trước đây sảnh tháp ở ngay cuối hành lang. Bây giờ biển chỉ hướng dẫn đội qua công viên.
south|Lối vào công viên|Ghế gỗ dọc hồ, đèn thấp và biển ở bên phải. Lối chính rộng 4,4 m tính cả dải viền.
garden|Góc cao phía tây nam|So chiều sâu của bồn cây và khoảng trống trước sảnh ở hai vị trí.
park62Entry|Khúc rẽ đầu tiên|Đội rẽ chếch sang phải. Dải viền và mũi tên vàng dẫn tới thang máy.
park62Ribbon|Dọc lối lát đá|Cùng điểm đứng trước đây nằm trong sảnh. Lối chéo dẫn qua hồ và hai cụm cây thấp.
park62Pool|Hồ tưởng niệm|Tượng thép gấp trên bệ đá, ghế nan và mép mặt nước nhìn từ đường đi chính.
park62Sky|Công viên và sân trước|Mái che bên trái, cổng D bên phải. Cạnh trên của công viên nối vào cả hai sân.
reverse|Từ thềm tháp nhìn về C|Lối quay về trạm sơ tán. Các đường xanh lục quanh điểm tương tác thuộc lớp hiển thị của Studio.
""")
g.describe('Tầng trệt tháp D',"""
shelter|Điểm tìm người thân số 02|Dưới mái nan là bảng thông báo, dãy ghế và những chiếc vali bị bỏ lại.
plaza|Mặt sau mái che|Ghế dài, cột chống và khoảng đi vòng từ đường phía bắc.
street|Vỉa hè phía đông|Nhìn ngang tường kính tầng trệt, hướng về lối vào bên dưới mái đón.
gate|Lối vào mới|Cửa hàng còn sót và rào cũ đã được gỡ khỏi đường vào tháp. Mái che dẫn thẳng đến sảnh.
approach|Từ bậc thềm tới thang máy|Giữ quầy trực bên trái, ghế chờ bên phải và lối đi thẳng tới cabin.
cabin|Trong cửa thang máy tầng trệt|Cùng vị trí trước đây nằm ngoài nhà. Kiểm tra tay vịn, bảng chỉ dẫn và đường ghép vách.
""")
g.describe('Sân đáp D2',"""
roof|Sân đáp nằm giữa thân tháp|Cabin mở thẳng ra sân D2. Vòng vàng là vạch sơn quanh chữ H. Kết cấu tròn cũ đã được gỡ.
padHigh62|Nhìn thẳng xuống D2|Mặt sàn rộng 15,64 m, hai trục sơn cân qua tâm. Phần lõi thoáng rộng 14 m.
exit|Bước ra khỏi cabin tầng 09|Từ giữa cabin tới tâm chữ H khoảng 9,6 m. Lối ra không cần đi vòng quanh lõi tháp.
""")
CUT='town oldD park62Sky corridor south park62Pool park62Ribbon shelter gate approach cabin exit roof padHigh62'.split()

def guide():
    """Overlay an optional, camera-projected wayfinding guide. Keep the source frame intact."""
    import park62_check as qc
    route=qc.legs()
    def pos(p):
        x,y,z=p
        return 560+845*(x-8)/(164-y),350-845*(z-72)/(164-y)
    def path(points,ink,width,dash=''):
        pts=' '.join('%.1f,%.1f'%pos(p) for p in points)
        return f'<polyline points="{pts}" stroke="{ink}" fill="none" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="{dash or "none"}"/>'
    pieces=[]
    route_in=route['Cross'][0]+route['Garden'][0][1:]+route['Lobby'][0][1:]
    for pts,color in [(route['Meridian'][0][4:],'#ffc67a'),(route_in,'#7dffe4')]:
        pieces.extend([path(pts,'#06181d',9),path(pts,color,5)])
    pieces.append(path([route_in[-1],route['Roof'][0][0]],'#f6ce88',3,'4 5'))
    pieces.append(path(route['Roof'][0],'#f6ce88',4))
    for pt,num,title,side,shift in [
          (route['Meridian'][0][4],'C','Sân đáp Meridian',-1,13),
          (route_in[0],'1','Chân thang thoát hiểm',-1,-14),
          (route_in[5],'2','Trạm sơ tán',-1,0),
          ((17.7,.207,81.1),'3','Công viên tưởng niệm',1,0),
          (route_in[-1],'4','Cabin tầng trệt',-1,0),
          (route['Roof'][0][-1],'D','Sân đáp D2',1,-20)]:
        x,y=pos(pt);a=795 if side>0 else 339
        b=a-10 if side>0 else a+10
        label=a if side>0 else a-248
        pieces.append(f'<path d="M{x} {y} L{a} {y+shift}" stroke="#faf6df" stroke-width="1.6"/>'
          f'<rect x="{label}" y="{y+shift-18}" width="248" height="36" rx="5" fill="#0d1c20"/>'
          f'<text x="{label+124}" y="{y+shift+6}" fill="#f3f0da" font-weight="600" font-size="18">{title}</text>'
          f'<circle cx="{x}" cy="{y}" r="12" fill="#0b161b" stroke="#aaffeb" stroke-width="2"/>'
          f'<text x="{x}" y="{y+5.6}" font-weight="700" font-size="15" fill="white">{num}</text>')
    return """<details style="margin:1.35rem 0"><summary style="cursor:pointer;color:#83e5c3">Xem đường C → D trên ảnh toàn cảnh</summary>
    <p>Đường xanh dài 101,7 m từ chân thang C đến cabin D theo tim lối đi. Màu vàng chỉ phần trên mái và thang thoát hiểm. Nét đứt biểu thị chuyển tầng dự kiến.</p>
    <svg viewBox="0 0 1120 700" style="display:block;width:100%;max-width:1120px;margin:auto" text-anchor="middle" role="img" aria-label="Bản đồ đường đi từ sân Meridian đến D2">
    <image href="allRoute.jpg" width="1120" height="700"/>""" + ''.join(pieces) + '</svg></details>'

def album():
    # Merge the original manifests, and require a fresh post-fix photo for every
    # view in the comparison. Keep full frames and the original camera pose.
    g.HTML=g.HTML.replace('Đối chiếu toàn quận','Từ Meridian đến tháp D').replace('</header>','</header>'+guide())
    with tempfile.TemporaryDirectory(dir=D) as d:
        root=Path(d)
        (root/'before').mkdir()
        (root/'after').mkdir()
        source={a:[k,p,r] for k in ('park62_pre','park62_extra') for a,p,r in read(k+'_poses')}
        poses=[]
        for a,p,r in read('park62_last_poses'):
            if a not in source:continue
            k,pos,rot=source[a]
            assert [pos,rot]==[p,r] and a in g.CAPTIONS,a
            for key,side in [(k,'before'),('park62_last','after')]:
                shutil.copyfile(D/key/(a+'.png'),root/side/(a+'.png'))
            poses.append([a,p,r])
        for side in ('before','after'):
            (root/(side+'_poses.json')).write_text(json.dumps(poses))
        pairs,cut=g.build(boards=CUT,output=Q,root=root,sources=[('before','after')])
        assert len(pairs)==len(poses)==24 and cut==CUT
    movie.Q=Q
    movie.film(cut)
    for name in ('allRoute','return','cascade','Dusk','refuge'):
        with Image.open(D/'park62_last'/(name+'.png')) as im:im.convert('RGB').save(Q/(name+'.jpg'),quality=96,subsampling=0)
    return len(poses)
def results():
    final=read('park62_final')
    verify({e['id']:e for e in final})
    r=read('park62_reg_final')
    a=read('park62_qa_final')
    assert not a['failed'] and not a['door_errors']
    assert all(r['compact61_matches'].values())
    for t in ('release','final'):
        assert read('park62_'+t+'_build')['success']
        assert not any(read('park62_'+t+'_logs').values())
    h=read('park62_rays_final')
    assert len(h)==1069 and all(x['hit'] and not x['isSea'] for x in h)
    assert all(x['hitName']==KEY+' Pad62' for x in h[:625])
    from park62_finish import supported
    assert all(supported(x) for x in h[625:])
    r.update(walks=a,rays=dict(Counter(x['hitName'] for x in h)),builds=2,
             camera='Craftland Studio',live_client=False,measured_cost=None,
             floor_distance_m=[73.406,101.691],tower_translation_m=[11.3,.08,23.6],
             park_batch=5,vertex_check='triangles on matched visible custom mesh instances only')
    Q.mkdir(parents=True,exist_ok=True)
    (Q/'kiem-tra.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
    print(r['rays'],r['geometry'],r['active'],flush=True)
    return r
if __name__=='__main__':
    results()
    album()

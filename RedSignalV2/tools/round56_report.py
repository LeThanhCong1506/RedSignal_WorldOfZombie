"""Produce offline evidence directly from matched Craftland camera captures."""
from pathlib import Path
import av
import numpy as np
from PIL import Image
import json,sys
from studio_v2 import ROOT,D,read,PROJECT
from media import board,face
from round56_labels import LABELS,ROAD
from round56_gallery import build as gallery
from round56_courts import ZONES

Q=(PROJECT if ROOT.parent==PROJECT else ROOT)/'QA/RedSignal_M1/District56'
CUT='van22 west0 records56 cornerW flat2 upperWest highW court56 stores56 lawn56 works56 railEnd clinicLane m10Old stationInside ward56'.split()
PHOTOS=CUT+' upperCafe west2 upperBakery angleW van22 endplan alongS cars12 rightA bake56 rx56'.split()
PHOTOS=list(dict.fromkeys(PHOTOS+['stores']))

def video():
    file=Q/'doi-chieu.mp4'
    with av.open(str(file),'w') as mux:
        st=mux.add_stream('libx264',rate=10)
        st.width,st.height,st.pix_fmt=1600,720,'yuv420p'
        st.options={'threads':'3','preset':'veryfast','crf':'17'}
        for n in CUT:
            with Image.open(Q/(n+'.jpg')) as img:pixels=np.asarray(img.convert('RGB'))
            for _ in range(30):
                for pkt in st.encode(av.VideoFrame.from_ndarray(pixels,format='rgb24')):mux.mux(pkt)
        for pkt in st.encode():mux.mux(pkt)
    with av.open(str(file)) as movie:
        assert sum(1 for _ in movie.decode(video=0))==len(CUT)*30

def get_evidence(mode):
    Q.mkdir(exist_ok=True,parents=True)
    summary=read('district56_qa_release')
    before=read('district56_roads_before')
    roads=read('district56_roads_release')
    assert all(read('district56_'+tag+'build')['success'] for tag in ('','final_','release_'))
    errors={}
    for k,items in read('district56_errors_release').items():
        old={e['id'] for e in read('district56_errors_before')[k]}
        errors[k]=dict(existing=len(old),new=[e['id'] for e in items if e['id'] not in old])
        assert not errors[k]['new']
    def data(tag):
        return {n:(p,r) for n,p,r in read('district56_'+tag+'_poses')}
    poses={k:data(k) for k in ['pre','extra','more','mid','post','finish','aerial','roads','door_before','door_after']}
    pairs=[];evidence={}
    def scene(n,tag):
        return D/('district56_'+tag)/(n+'.png')
    def add(key,n,section,title,note,l,r):
        left=scene(n,l);right=scene(n,r) if r else None
        delta=None
        if r:
            assert poses[l][n]==poses[r][n],n
            with Image.open(left) as a, Image.open(right) as b:
                assert a.size==b.size
                delta=round(float(np.mean(abs(np.asarray(a.convert('RGB'),float)-np.asarray(b.convert('RGB'),float)))),3)
        pairs.append(dict(id=key,title=title,note=note,group=section,left=left,right=right))
        evidence[key]=dict(left=l,right=r,pose=poses[l][n],mean_abs_delta=delta)
        if key in PHOTOS:
            assert len(title)<64 and face(23,False).getlength(note)<1518,n
            board(title,note,'district56_'+l+'/'+n,'district56_'+r+'/'+n,PHOTOS.index(key)+1).save(Q/(key+'.jpg'),quality=95,subsampling=0)
        if delta is not None and delta<.25:print('little visible change',n,delta)
    for n,(title,note) in LABELS.items():
        l=next(k for k in ('pre','extra','more','mid') if n in poses[k])
        r='finish' if n in poses['finish'] else 'post'
        if n=='stores':r='door_after'
        group='Mặt phố'
        if n.startswith('upper') or n in ('highW','roofsW','returns','shopElev'):group='Tầng trên'
        elif n in 'court56 lawn56 stores56 works56 courier kiosk westway yard rightA southcourt tileA'.split():group='Ngoại vi'
        elif n in 'cars12 van22 railEnd clinicLane clinicTop terminus endplan m10Old m10Stripe m10Eye'.split():group='Đường'
        add(n,n,group,title,note,l,r)
    add('sideDoor','sideDoor','Mặt phố','Kho cứu hộ   /   Góc nghiêng','Kiểm tra giá đỡ và nẹp mái ở hai đầu cửa kho sau lượt chỉnh cuối.','door_before','door_after')
    add('dripEdge','stores','Mặt phố','Kho cứu hộ   /   Lượt chỉnh cuối','Bổ sung mái và chân đỡ cho các vệt sơn cũ trước khung cửa.','door_before','door_after')
    add('moveLamp','west0','Mặt phố','Aurora   /   Lượt chỉnh thứ hai','Cùng một tiệm sau hai lần chỉnh. Cột che giờ phát bánh ở ảnh trái đã dời dọc vỉa hè.','post','finish')
    if mode=='film':
        video()
        return
    poses.update(again=data('again'),over=data('over'))
    for n in poses['roads']:
        r='again' if n in poses['again'] else None
        line=roads['lanes']['routes'][n]
        note=f"Nhìn về phía {'đông' if line['axis']=='X' else 'bắc'}. Đã kiểm {len(line['segments'])} đoạn hình học thuộc tuyến này."
        add(n,n,'Tầm mắt',n+'   /   '+ROAD.get(n,'Dọc tuyến'),note,'roads',r)
    assert len(poses['over'])==16
    for n in poses['aerial']:
        i=int(n[4:]);x,z=poses['aerial'][n][0][::2]
        title=f"Ô {i+1:02}   /   Hàng {i//4+1}, cột {i%4+1}"
        add(n,n,'Toàn cảnh',title,f'Tâm ô X {x} m, Z {z} m. Phía trên là hướng bắc. Hai ảnh chụp từ cao độ 103 m.','aerial','over')
    gallery(Q,pairs)
    assert len(list((Q/'views').glob('*.jpg')))==len(pairs)+sum(bool(p['right']) for p in pairs)
    layers=round(sum((b-a)*(d-c) for rows in ZONES.values() for a,b,c,d,*_ in rows),1)
    count=sum(p['right'] is not None for p in pairs)
    raw=sum(len(x) for x in poses.values())
    summary.update(road_checks={k:read('district56_roads_'+k)['summary'] for k in ('before','saved','reopen','second','final','release')},
                   road_details=roads['lanes']['routes'],delta=roads['delta'],release_builds=3,errors=errors,
                   client_playtested=False,cost=None,fps=None,paired=count,views=evidence,photos=raw,
                   court_area_m2=layers)
    (Q/'kiem-tra.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
    text=f"""# RedSignal · Đối chiếu toàn quận sau sơ tán

[Mở bộ ảnh có thanh kéo](index.html) · [Video so sánh 48 giây](doi-chieu.mp4) · [Phép đo và góc máy](kiem-tra.json)

Đã lưu và mở lại bản có 2.201 đối tượng. Cả ba lần build Release đều thành công. Đợt này bổ sung 51 nhóm mesh dùng chung một vật liệu, 45.454 tam giác và 53 hộp va chạm. Có 5 đối tượng cũ được chỉnh, không xóa đối tượng nào. Trong đó có ba thanh sơn cũ đã tắt.

## Phạm vi ảnh

Camera Craftland chụp {raw} ảnh qua MCP. Bộ xem có {count} cặp khớp vị trí, góc xoay và kích thước, cùng {len(pairs)-count} góc khảo sát chỉ chụp trước. Có ảnh khảo sát tầm mắt cho 85 tuyến đường và ảnh lặp ở {len(poses['again'])} tuyến. Đã chụp lại cả 16 ô nhìn từ trên cao. Tìm theo mã như M03, M10, V27 hoặc tên cửa hàng trong bộ xem. Video ghép 16 cặp ảnh. Khung chọn, trục màu và đường lưới là ký hiệu Studio.

Ảnh trước ở tầng trên lấy sau lượt sửa mặt đất, ngay trước khi sửa tầng trên. Ảnh sau ở những góc không bị tác động bởi lượt thứ hai lấy sau khi mở lại lần đầu. Cửa kho được chụp lại sau lượt thứ ba. Mục Aurora có thêm một cặp riêng để xem thay đổi giữa hai lượt. Dấu mốc của từng ảnh được lưu trong tệp kiểm tra.

## Các vòng kiểm tra

| Lượt | Kết quả |
|---|---|
| 1 · Khảo sát | Rà 16 ô từ trên cao và 85 góc tầm mắt. Dãy cửa tiệm phía tây lặp mẫu, các sân rìa còn trống và nhiều xe tập trung ở trung tâm. |
| 2 · Mặt đường | M03 thu nền lấn 0,75 × 24 m, mở đủ bề rộng thiết kế 3,5 m. Tắt 3 vạch khối nổi 4,5 cm của M10. Thêm tấm chuyển tiếp, cọc, vạch và lối nối hai đầu vỉa ở V27. |
| 3 · Mặt phố | Bổ sung chi tiết tại 28 mặt tiền và một cửa phụ. Nối các sân ngoài và lối phụ trên khoảng {layers:,.1f} m², thêm bốn điểm sơ tán, bảy cụm đồ bên lề cùng 10 xe. Dãy nhà, hẻm và các khoảng nghỉ giữ mức hư hại khác nhau. |
| 4 · Sau khi mở lại lần đầu | Phát hiện cột đèn che giờ phát bánh và các tầng trên còn lặp. Dời cột 3,47 m trên cùng dải hè, thêm sàn kỹ thuật, đường ống, dây cáp và hư hại cục bộ ở các tầng trên. |
| 5 · Mở lại lần hai | Đối chiếu vật liệu, tọa độ và các hộp va chạm. Đo lại 234 đoạn thuộc 85 tuyến, 86.755 mẫu đường, 28.420 mẫu tại 140 đầu vạch và 3.546 mẫu đỡ 170 gốc cây hoặc chân cột. Không phát hiện điểm đường và đầu vạch thiếu nền trong mẫu đo. |
| 6 · Đường đi và xe | 8.851 mẫu tuyến đi không gặp khoảng hụt hoặc vướng hộp trong mô hình kiểm tra. 48 phép kiểm kiến trúc đạt. Có 58 xe trong 23 cụm được đo, 464 điểm tựa bánh và 15.138 mẫu mặt đường. Khoảng cách nhỏ nhất được tính đến vùng qua đường là 1,0378 m, tới tuyến đi 1,4518 m. |
| 7 · Đối chiếu ảnh | Đã chụp lại theo các góc cố định sau khi mở scene. Rà lại 16 ô toàn cảnh và ảnh ở tầm mắt. Tại cửa phụ kho, phát hiện vệt sơn lơ lửng ở vị trí thiếu mái đón. |
| 8 · Kho cứu hộ | Thêm mái, nẹp và giá đỡ. Đối chiếu lại chính diện và góc nghiêng, build và mở lại scene, chạy lại các phép đo. |

## Giới hạn

- Ở V27, nền ga vẫn đỡ phần cuối lối vào. 11 mẫu sơn gốc nằm dưới mặt sân. Lớp mới bù đủ 63 điểm sơn đã kiểm và 840 mẫu tấm chuyển tiếp. Tấm dốc là chi tiết hiển thị. Va chạm vẫn có bậc 6,25 cm và chưa thử qua bằng nhân vật.
- Phép đo nền dùng 207 bề mặt đã đối chiếu. Còn 64 mesh va chạm chưa có mô hình đo chi tiết. Phép thử đường đi không thay cho Play. Trục nhìn tới đèn mái trống từ gara và điểm hội, khuất khi qua chợ.
- Không có lỗi mới trong năm nhóm log khi so với mốc trước khi nhập. Còn 10 dòng lỗi cache tài nguyên từ lần trước. Chưa chạy client, chưa đo FPS và Cost hiện tại. Cần kiểm tra giới hạn trước khi thêm nhiều nội dung.
- Mặt tiền và tầng cao có thêm chi tiết ở những vị trí đã chọn. Một số khoang cửa và tầng xa vẫn dùng lại mẫu. Các đường yên tĩnh được giữ thưa hơn khu chốt. Không thêm phòng vào các nhà nền.
"""
    text+='\n## Ảnh tiêu biểu\n\n'+''.join(f'- [{LABELS[k][0]}]({k}.jpg)\n' for k in PHOTOS)
    (Q/'README.md').write_text(text,encoding='utf-8')
    print('cards',len(pairs),'pairs',count,'photos',raw,'area',layers)
if __name__=='__main__':
    get_evidence(sys.argv[1] if len(sys.argv)>1 else 'all')

"""Generate a local viewer with a route diagram and matched editor captures."""
from pathlib import Path
from unittest.mock import patch
import json, re
from studio_v2 import D,read
import all57_gallery as g,all57_report as movie
from route60_map import with_guide
from density58_motifs import LABELS
from route60_mount import verify
from PIL import Image,ImageStat
from publish import unchanged

Q=D.parent/'QA/RedSignal_M1/Route60'
SOURCES=[('route60_before','route60_after'),('route60_details','route60_applied')]
CARS='carDepot carBridge carNorth carDelivery carWest carCab carPark'.split()
BOARDS='padOrbit lookD aboveD padProfile padNorth padHigh padTruss'.split()+CARS+(
        'aboveA above06 above10 above11 above12 site01 site05 site07 site10 site15 site17 site18 parkCross'.split())
FILM=['aboveD','padOrbit','padProfile','padNorth','carDepot','site01','site05','above06','carBridge','carNorth',
      'carDelivery','site10','carWest','carCab','above12','carPark','site17','padHigh']
ORIG=g.pairs_from

def captions():
    def titles(label,keys,names,note):
        for k,n in zip(keys.split(),names.split('|'),strict=True):
            g.CAPTIONS[k]=(label,n,note)
    titles('A → B','gateA apronA triageA frontB exitB groundB exitB2',
           'Từ cổng trạm cứu hộ|Đường ra sân cứu thương|Trước bảng hướng tới chợ|Mặt tiền Chợ Minh An|Cửa sau chợ|Ô phố Minh An|Lối ra khu giao nhận',
           'Kiểm tra lối tới chợ, mép bó vỉa và tầm nhìn. Vòng sáng xanh là ký hiệu của Studio.')
    titles('B → C','arcB marketB avenueB middleB alleyB returnC meetC entryC blockC',
           'Sân trung chuyển sau chợ|Lối qua đường giao hàng|Chỗ rẽ trên đại lộ|Hai nhánh nhìn từ trên cao|Hẻm nhận hàng|Vỉa hè gần điểm hội|Điểm hội trước Meridian|Cửa chính Meridian|Ngã tư Meridian',
           'Đối chiếu khoảng đi bộ và cách nhận ra lối vào tòa cứu hộ giữa các cụm xe.')
    titles('C → D','parkPlan parkCross parkPath parkHigh parkGate parkReverse exitBridge exitStreet frontD',
           'Từ Meridian đến tháp D|Lối băng qua M12|Đường giữa công viên|Cụm y tế và tháp D|Đường từ chân thang|Từ sảnh nhìn về công viên|Cầu nối cầu thang ngoài trời|Chân thang Meridian|Lối vào tháp D',
           'Kiểm tra đoạn rút khỏi Meridian, vạch sang đường và trục đi bộ qua công viên.')
    titles('Thang máy D','liftLobby liftRingEast liftGroundIn liftRoofOut',
           'Sảnh chờ|Vành phía đông|Cabin tầng trệt|Từ cabin tầng 09',
           'Góc đối chứng để kiểm tra vị trí cửa, lối đi và vành tháp. Chưa có chuyển tầng trong game.')
    titles('Tháp D','spireD profileD padProfile padPair padPark baseD lookD',
           'D từ sân Meridian|Toàn cảnh thân và đỉnh tháp|Dầm đỡ và tầng kính|Trục sân và vành tháp|Đỉnh tháp từ công viên|Trực diện phần đỡ sân|Mặt bên tháp D',
           'Tầng kính và hệ giằng nối thân tháp với vành ngoài. Mép trước sân được thu vào 2 m.')
    titles('Sân đáp D2','padNorth padHigh padOrbit padBack padTruss padJoin padCorner aboveD',
           'Từ vành tháp bước ra sân|Sân D2 nhìn thẳng từ trên|Sân D2 và tháp D|Từ chữ H nhìn về cabin|Hai giàn đỡ mặt dưới sân|Dốc nối vào vành tháp|Góc vát của sân|Tỷ lệ sân so với vành tháp',
           'Sân thu từ 16 m xuống 14 m, tâm lùi 1 m về phía tháp. Vành ngoài giữ đường kính 22,8 m.')
    titles('Xe mới',' '.join(CARS),
           '1 · Xe bỏ lại gần gara|2 · Sedan đỏ trước ngã tư|3 · Dãy xe dừng trên đại lộ|4 · Xe giao hàng sau chợ|5 · Đầu xe xoay ngang|6 · Taxi gần Meridian|7 · Xe cạnh công viên',
           'Đối chiếu hướng xe, khoảng mở cửa, mặt đường và lối tránh ở tầm mắt.')
    titles('Từ trên cao','aboveA above06 above10 above11 above12',
           'V17 · Trước gara|M06 · Đại lộ|M10 · Giao hàng|M11 · Trước Meridian|M12 · Lối vào công viên',
           'Quan sát vị trí xe và các cụm vật dụng so với vạch sơn và mép vỉa.')
    for j,q in enumerate(read('route60_decor')['sites']):
        k='site%02d'%j
        label=dict(AB='A → B',BC='B → C',CD='C → D')[q['section']]
        group='Đồ bỏ lại' if q['index']<16 else 'Biển và rào'
        zone='Sân trước gara' if j in (1,3) else ('Công viên' if q['road']=='Park' else q['road'])
        g.CAPTIONS[k]=(group,LABELS[q['index']],f'{label}   /   {zone} · Kiểm tra phần tiếp đất và lối đi cạnh cụm đồ.')

def pairs(root,sources):
    rows=ORIG(root,sources)
    assert len(rows)==76 and all(q['id'] in g.CAPTIONS for q in rows)
    repeat=g.capture_set(root,'route60_repeat')
    for q in rows:
        if q['id'] in repeat:
            assert repeat[q['id']]==q['pose']
            q['right']=root/'route60_repeat'/(q['id']+'.png')
        for side in ('left','right'):
            with Image.open(q[side]) as im:
                assert im.size==(1152,720) and max(ImageStat.Stat(im.convert('RGB')).stddev)>5,q['id']
    return rows

def publish():
    captions()
    html=g.HTML.replace('Đối chiếu toàn quận','Từ gara đến sân đáp D2')
    html=html.replace('Chọn một góc máy rồi kéo vạch chia. Ảnh thu nhỏ hiển thị lần chụp sau.',
                      '28 → 35 xe dọc tuyến   ·   Thêm 610 mảnh vỡ và giấy tờ   ·   Sân D2 rộng 14 m')
    html=with_guide(html,g.CAPTIONS)
    with patch.object(g,'pairs_from',pairs),patch.object(g,'HTML',html):
        rows,chosen=g.build(boards=BOARDS,output=Q,sources=SOURCES)
    assert chosen==BOARDS
    movie.Q=Q
    movie.film(FILM)
    page=(Q/'index.html').read_text(encoding='utf8')
    assert 'a.dataset.open' in page
    for name in re.findall(r'data-open="(.*?)"',page):
        assert any(n['id']==name for n in rows)
    for path in re.findall(r'"(?:left|right|board|thumb)":"(.*?)"',page):
        assert (Q/path).stat().st_size>1200,path
    saved=read('route60_release')
    final={e['id']:e for e in read('route60_final')}
    assert verify(final)==len(saved)
    swaps=read('RS60Level_lib')['meshes']
    for e in saved:
        name=e['name'].removeprefix('RS60Curbs ')
        assert unchanged(final[e['id']],{**e,'mesh':swaps[name]} if name in swaps else e)
    assert read('route60_release_build')['success'] and read('route60_level_build')['success']
    r=read('route60_qa_final')
    r['logs']={k:len(v) for k,v in read('route60_level_logs').items()}
    r['lifted']=len(read('route60_resampled'))
    r.update(build=True,cost=None,fps=None,playtested=False,video_seconds=3*len(FILM),
             mode='Studio MCP',pairs=len(rows),repeat=len(g.capture_set(D,'route60_repeat')))
    r['edge']['ok']=r['edge']['finish']==33.64 and not r['edge']['hits'] and not r['edge']['first']
    r['retired_tests']=dict(legacy=r.pop('prior_checks'),current=['Lift59Lobby','Pad60 @ 33.64'])
    r['rays']={k:dict(count=len(v),misses=sum(not q['hit'] for q in v),
                  low=min(q['y'] for q in v if q['hit']),high=max(q['y'] for q in v if q['hit'])) for k,v in read('route60_hits').items()}
    r['sites']=read('route60_decor')['sites']
    r['cars']=sum(read('route60_car_placements'),[])
    (Q/'kiem-tra.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    from route60_notes import notes
    (Q/'README.md').write_text(notes(r),encoding='utf8')

if __name__=='__main__':publish()

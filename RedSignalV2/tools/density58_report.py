"""Build the local interactive gallery directly from the recorded Craftland camera pairs."""
import json,re,collections
from pathlib import Path
import numpy as np
from PIL import Image
import all57_gallery as gallery
import all57_report as video
from studio_v2 import D,read,ROOT,write
from density58_map import integrate
from density58_motifs import LABELS
from density58_margins import retake

Q=ROOT/'QA'/'RedSignal_M1'/'District58'
CUT='turn06 wide06 cross10 prop07 grocer09 prop05 park11 wide11 yard18 prop06 north04 wide04 night23 prop09 station33 wide33'.split()
BOARDS=CUT+['prop01','prop13','prop20','wide10','prop04','prop18','prop21','prop25']
SOURCES=[('density58_pre','density58_post'),('density58_items_pre','density58_items_post'),('density58_pre_roads','density58_post_roads')]

def titles():
    gallery.describe('Cụm xe',"""
turn06|M06 · Dòng xe kẹt trước ngã tư|So xe con bên trái taxi, đèn cảnh báo sát hè và những tờ giấy rơi giữa hai làn.
bar06|M06 · Sau khúc rẽ|Xe hỏng chếch về mép đường. Nhìn qua khoảng trống tới xe cứu hộ phía sau.
cross10|M10 · Taxi bỏ lại giữa phố|Cửa xe để mở, kính chắn gió rạn và một xe con xoay chéo phía sau.
grocer09|M09 · Dãy cửa hàng đóng cửa|Xe con và xe tải nhẹ nối đuôi lệch nhau, cạnh thùng hàng đổ bên lề.
park11|M11 · Đoạn đường hai chiều|Xe cứu hộ và xe tải cháy sém nằm cùng một phía của vạch vàng đôi.
yard18|M18 · Xe chở hàng bị bỏ lại|Cửa hông xe tải mở ra lòng đường. Tờ rơi và mảnh vỡ kéo dài tới chiếc xe đỏ.
north04|V04 · Đoạn phía bắc|Xe cháy sém quay chéo, bên phải vẫn thấy xe đỏ đã có từ trước.
south11|V11 · Trước lối sang đường|Xe tải xanh mở cửa bên đường. So vạch qua đường ở phía sau hai xe.
canal26|V26 · Trước hàng rào|Xe hỏng dạt sang một bên, giữ khoảng trống ở phía vạch vàng đôi.
night23|V23 · Xe chết máy gần ngã tư|Nắp ca pô bật lên. Taxi phía sau dừng lệch trước vạch sang đường.
station33|V33 · Dãy phòng khám|Xe mới trước cửa phòng khám nối vào cụm xe chắn chéo từ trước.
""")
    gallery.describe('Trên cao',"""
wide10|M10 · Hai xe tránh nhau|Nhìn thẳng xuống khoảng giữa cửa taxi và thân chiếc xe bên cạnh.
wide11|M11 · Cụm xe ở làn phía nam|So khoảng hở giữa xe hỏng và làn xe bên kia vạch vàng đôi.
wide06|M06 · Ba xe trước vạch sang đường|Kiểm tra đầu xe, cửa mở và lối đi phía dưới ảnh.
wide04|V04 · Va chạm dây chuyền|Chiếc xe cháy sém nằm chếch giữa xe đỏ và xe sáng màu.
wide33|V33 · Chỗ ùn xe trước phòng khám|Nhìn từ trên cao để thấy vị trí xe xanh và cửa xe mở ra đường.
""")
    for i,q in enumerate(read('density58_sites')):
        k=f'prop{i:02}'
        tips=['Nhìn dọc mép đường để so hành lý và các vật dụng bị bỏ lại.',
              'Quan sát những vật nhỏ quanh cụm đồ ở chân vỉa hè.',
              'So bề mặt sát lề và khoảng trống phía lòng đường.']
        note=tips[i%3]
        if i in (1,6,8,13):note='Tờ giấy rơi bên cạnh đã được dịch ra khỏi đường sơn trắng.'
        if i in (2,9):note='Quan sát dây nối uốn trên mặt đường phía sau thiết bị.'
        gallery.CAPTIONS[k]=('Đồ sơ tán' if i<16 else 'Rào và biển',q['road']+' · '+LABELS[i],note)
    tally=read('density58_verified')['counts']
    c=collections.Counter(q['road'] for q in sum(read('density58_car_placements'),[]))
    m=collections.Counter(q['road'] for q in read('density58_sites'))
    for k,p,r in read('all57_road_poses'):
        group,title,note=gallery.text_for(k,(p,r))
        changes=[(c[k],'xe'),(m[k],'cụm ven đường'),(tally['pieces_per_road'].get(k,0),'chi tiết mặt đường')]
        details=', '.join(f'{a} {b}' for a,b in changes if a)
        note='Toàn tuyến thêm '+details+'. Ảnh cho thấy một đoạn của tuyến.' if details else 'Đoạn đối chứng giữ mật độ cũ. Kiểm tra khoảng trống và kết nối với các đường bên cạnh.'
        gallery.CAPTIONS[k]=group,title,note

def pairs(root,sources):
    rows=original(root,sources)
    for row in rows:
        if row['id']=='M16':row['note']=gallery.CAPTIONS['M16'][2]
    seen={q['id']:q for q in rows}
    assert len(seen)==len(rows)==130
    for poses,tag in zip(retake(),('focus','items','roads')):
        name='density58_final_'+tag
        actual=gallery.capture_set(root,name)
        for k,p,r in poses:
            assert k in actual and actual[k]==(p,r)
            assert list(seen[k]['pose'])==[p,r]
            seen[k]['right']=root/name/(k+'.png')
    for tag in ('focus','items','roads'):
        name='density58_revisit_'+tag
        for k,pose in gallery.capture_set(root,name).items():
            assert seen[k]['pose']==pose
            seen[k]['right']=root/name/(k+'.png')
    return rows

original=gallery.pairs_from

def validate(rows):
    changes={}
    for r in rows:
        def pixels(q):
            with Image.open(q) as img:
                a=np.array(img.convert('RGB'),dtype='int16')
            assert a.std()>3
            return a
        a,b=pixels(r['left']),pixels(r['right'])
        assert a.shape==b.shape
        diff=abs(b-a).max(axis=2)
        changes[r['id']]=int(np.count_nonzero(diff>=12))
    write('density58_pixels',changes)
    assert all(changes[k]>50 for k in list(changes)[:45])
    html=(Q/'index.html').read_text(encoding='utf-8')
    pages=json.loads(html.split('const pages=',1)[1].split(', el=id=>',1)[0])
    keys=set(q['id'] for q in pages)
    links=re.findall(r'data-view="([^"]+)"',html)
    assert len(keys)==130 and len(links)==131 and set(links)<=keys
    for row in pages:
        for k in ('left','right','thumb','board'):
            if row[k]:assert (Q/row[k]).is_file()
    print('validated',len(keys),'pairs and',len(links),'map links')

def build():
    from unittest.mock import patch
    titles()
    with patch.object(gallery,'HTML',integrate(gallery.HTML)),patch.object(gallery,'pairs_from',pairs):
        rows,chosen=gallery.build(boards=BOARDS,output=Q,sources=SOURCES)
    assert chosen==BOARDS
    validate(rows)
    video.Q=Q
    video.film(CUT)
    report=read('density58_verified')
    assert report['build'] and not report['failed']
    report['photos']={'matched_pairs':len(rows),'final_rechecks':sum(map(len,retake())),'clip_seconds':len(CUT)*3,
                      'revisit':sum(len(read('density58_revisit_'+tag+'_poses')) for tag in ('focus','items','roads'))}
    report['mode']='Studio camera and static checks only'
    from density58_notes import notes
    (Q/'README.md').write_text(notes(report),encoding='utf-8')
    (Q/'kiem-tra.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

if __name__=='__main__':build()

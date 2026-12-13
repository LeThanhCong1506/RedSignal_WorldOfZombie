"""Portable side-by-side camera evidence for RedSignal M1. No editor calls."""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps
from round56_labels import ROAD

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / '.studio-v2'
Q = ROOT / 'QA' / 'RedSignal_M1' / 'District57'
SOURCES = [
    ('all57_pre', 'all57_post'),
    ('all57_poles_pre', 'all57_side_post'),
    ('all57_side_pre', 'all57_side_post'),
    ('district56_aerial', 'all57_above'),
    ('district56_roads', 'all57_road'),
]
PHOTOS = ('A_aid B_register B_shelves C_triage C_duty C_archive D_landing '
          'Tower_lift Station_seats westway57 yard57 southBus57 greenB '
          'borderUpper gateSide tile09').split()

# Captions identify what to compare. They do not attribute exposure changes
# to new materials or claim the editor camera has tested gameplay.
CAPTIONS = {}
def describe(group, text):
    for line in text.strip().splitlines():
        key,title,note = line.split('|')
        CAPTIONS[key] = group,title,note

describe('Trạm cứu hộ', """
A_dispatch|Bàn điều phối|Sổ trực bên cạnh máy liên lạc, nhìn từ trong khoang gara.
A_aid|Tủ vật tư y tế|Đối chiếu cửa tủ, nhãn dự trữ, hộp cứu thương và chai lọ trên gờ thép.
A_bay|Khoang xe cứu thương|Nhìn từ cửa gara về dãy tủ hai bên và khu điều phối cuối nhà.
A_tools|Góc dụng cụ|Quan sát bàn công tác, các giá treo và khoảng trống trước tủ.
A_egress|Đường ra sân|Nhìn ngược từ khoang trực về cửa xe và mặt sân bên ngoài.
garage|Sân trạm cứu hộ|Toàn cảnh lối tiếp cận và hai khoang gara nhìn từ đường.
""")
describe('Chợ Minh An', """
B_register|Quầy tính tiền|Nhìn ngang băng chuyền, đối chiếu vị trí hàng bỏ lại với mép quầy.
B_shelves|Dãy kệ nhu yếu phẩm|Biển giới hạn khẩu phần nằm dưới nẹp giá hàng.
B_aisle|Lối giữa hai dãy hàng|So khoảng trống giữa lối giữa, các kệ hàng và quầy tính tiền.
B_receive|Cửa nhận hàng|Kiểm tra tầm nhìn và lối thoát từ cuối chợ ra khu giao hàng.
B_entry|Cửa chính của chợ|Nhìn từ ngoài cửa dọc theo lối đi vào chợ.
""")
describe('Tòa B', """
C_triage|Bàn tiếp nhận sơ tán|So khay hồ sơ, sổ khai báo và bảng thông tin cạnh bàn.
C_duty|Phòng bảo vệ|Đối chiếu màn hình số 02 với hai kênh bên cạnh.
C_archive|Phòng lưu trữ|Quan sát tập hồ sơ ở ngăn kéo mở và các tờ giấy trên cửa tủ.
C_desk|Quầy trực đêm|Nhìn dọc mép quầy về phía bàn trực, vách và lối đi của đội.
C_breaker|Khu cầu dao|Góc nhìn từ phòng trực về vách kỹ thuật và cửa ra.
D_landing|Chiếu nghỉ phía nam|So các bậc thang, vết giày và biển sơ tán trên lan can giữa.
D_stair|Chân cầu thang|Theo lối đi từ tầng trệt đến chỗ đổi hướng đầu tiên.
D_exit|Lối ra sân đáp|Nhìn về ngưỡng cửa mái ở đầu vế thang cuối.
D_half|Điểm đổi hướng|Giữa hai tay vịn, nhìn lên các vế thang tiếp theo.
D_skyline|Đường nhìn từ chiếu nghỉ|Kiểm tra khoảng trời và đường viền các tòa nhà phía công viên.
rooftop|Cửa buồng thang phía mái|Đối chiếu trần, lan can và biển chỉ lối lên tầng mái.
""")
describe('Tháp C và ga Đông', """
Tower_desk|Tháp C · Quầy khách|So vị trí thẻ khách, giấy tờ và chuông bàn cạnh máy in.
Tower_lift|Tháp C · Cụm thang máy|Quan sát dây cảnh báo và bảng ngưng hoạt động cạnh bảng chỉ tầng.
Tower_entry|Tháp C · Lối vào|Từ phía công viên, nhìn về sảnh và quầy tiếp khách.
Station_ticket|Ga Đông · Quầy vé|Đối chiếu ô kính quầy vé, biển ngừng phục vụ và thông báo trên kính.
Station_seats|Ga Đông · Ghế chờ|Quan sát hành lý và giấy báo bỏ lại trên ghế hai bên lối đi.
Station_board|Ga Đông · Bảng giờ tàu|Nhìn từ lối chuyển tuyến về bảng báo chuyến cuối và hàng ghế bên dưới.
""")
describe('Rìa bản đồ', """
borderSouth|Ranh phía nam|Nhìn ra ngoài quận ở cuối đường phía nam.
borderEast|Ranh phía đông|Đối chiếu khoảng trống phía sau các công trình mép đông.
borderWest|Ranh phía tây|Quan sát dãy nhà phía xa và đường chân trời sau mép đường.
borderNorth|Ranh phía bắc|Nhìn từ đường mép bắc về dải công trình bên ngoài khu chơi.
borderQuay|Bến ven kênh|So hình dáng bờ kênh, các mái nhà và đường chân trời.
borderSE|Góc đông nam|Kiểm tra chỗ hai cạnh của quận gặp nhau, nhìn chéo qua góc.
borderUpper|Rìa tây từ trên cao|Nhìn chéo xuống mép quận và các lớp mái phía bên kia.
""")
describe('Cây và vỉa hè', """
greenB|Bồn cây gần tòa B|So chiều cao tán lá, mặt đất giữa các cụm cây và viền bồn.
greenC|Khoảng xanh phía công viên|Nhìn từ lối đi qua các bồn cây về dải xanh phía bắc.
greenTree|Chân cây ven đường|Quan sát gốc cây, mép hố trồng và độ tiếp giáp với nền lát.
greenBelt|Hành lang xanh phía bắc|Kiểm tra khoảng hở giữa các cụm cây và lối người đi bộ.
greenHedge|Hàng cây bụi|Nhìn sát khóm cây, kiểm tra độ dày tán và mép tiếp giáp mặt đất.
greenPalm|Gốc cọ phía tây|Nhìn xuống chân thân cây, viền bồn và mạch lát vỉa hè.
poleA|Chân cột ven đường phía nam|Quan sát chân trụ và phần nền tiếp giáp lối đi.
poleB|Cột đèn gần đại lộ|Nhìn dọc hè để rà vị trí trụ và khoảng trống cạnh đường.
""")
describe('Mặt dựng', """
westway57|Sân phía tây · Hướng nam|Nhìn lên các ô cửa tầng thấp và rèm che trên mặt sau dãy phố.
yard57|Sân phía tây · Hướng bắc|So các lá chớp và những ô cửa phía đối diện sân.
westSide57|Hông dãy nhà phía tây|Kiểm tra khung cửa, chớp chắn và phần tường chạy dọc theo hẻm.
westBack57|Dãy nhà phía tây · Mặt sau|Nhìn từ ngang tầng trên qua các ô cửa sát dải nẹp tường.
westYard57|Sân sau nhà in|Nhìn từ sân lên mặt tòa nhà phía sau cửa hàng.
southcourt57|Khu kho phía nam|Đối chiếu đầu hồi và các ô cửa trên phần đế nhà xưởng.
southBus57|Nhà điều hành bến xe|Quan sát mảng kính, ván chắn và lá chớp ở các tầng trên mái xưởng.
southPlant57|Kho tiếp tế thành phố|Nhìn từ phía đường vào các cửa sổ và ô thông gió phía trên kho.
southRear57|Mặt sau kho tiếp tế|So ô cửa bị che, mảng tường và các tầng phía trên từ sân sau.
southRail57|Xưởng đường sắt|Nhìn chéo vào đầu hồi và dãy cửa trên khu sửa chữa.
""")
describe('Đường phố', """
gate|Cổng dịch vụ ga Đông|Nhìn từ trong sân ra chỗ đổi cao độ giữa cổng và đường V27.
gateSide|Mép dốc ở cổng ga|Góc thấp để so chân dốc, khe tiếp giáp và bề mặt đường.
slabWide|Đoạn nối mặt đường|Nhìn thẳng xuống để rà trục đường và rìa hai bên tấm nối.
slabNear|Cận cảnh mối nối|Quan sát đường tiếp giáp giữa hai mặt nền ở tầm người đi bộ.
van22|Xe giao hàng trên V22|Đối chiếu vị trí xe với hàng quán và mép vỉa hè.
boulevard|Đại lộ Meridian|Nhìn dọc làn xe qua phố thương mại và các điểm dừng.
jam|Điểm ùn xe|Quan sát khoảng trống giữa xe bỏ lại, vỉa hè và mặt tiền.
south|Dãy cửa hàng phía nam|Nhìn dọc đường qua dải cửa hàng và lối vào khu chợ.
west|Trục phía tây|Quan sát mặt đường và khoảng trống giữa hai dãy nhà.
east|Hướng về ga Đông|So lối đi bộ, hàng cây và cảnh xa theo trục nhà ga.
civic|Đường qua công viên|Nhìn về khu vực giữa sân đáp và tháp C.
north|Dãy phố phía bắc|Đối chiếu đường chân trời, xe và mép đi bộ trên tuyến phía bắc.
mid|Ngã đường phía tây|Góc cao nhìn về hàng cửa hiệu, vỉa hè và đường xe chạy.
alley|Hẻm giữa hai dãy nhà|Nhìn dọc khe hẹp, đối chiếu mặt bên của hai công trình.
""")


def text_for(key, pose):
    if key in CAPTIONS:
        return CAPTIONS[key]
    pos,rot = pose
    x,y,z=pos
    if re.fullmatch(r'tile[0-9]{2}',key):
        i=int(key[4:])
        return ('Trên cao',f'Ô {i+1:02} · Hàng {i//4+1}, cột {i%4+1}',
                f'Tâm ô X {x:g} m, Z {z:g} m. Cao độ {y:g} m. Phía bắc ở trên.')
    if re.fullmatch(r'[MV][0-9]{2}[a-z]?',key):
        direction=['bắc','đông bắc','đông','đông nam','nam','tây nam','tây','tây bắc'][round(rot[1]/45)%8]
        return ('Tuyến '+key[0], key+' · '+ROAD.get(key,'Nhìn về phía '+direction),
                f'Tầm mắt hướng {direction} từ X {x:g} m, Z {z:g} m. So mặt đường và lối đi hai bên.')
    return ('Khác',key,f'Góc nhìn từ X {x:g} m, Z {z:g} m.')


def capture_set(root, tag):
    file=root/(tag+'_poses.json')
    if not file.exists():
        return {}
    return {n:(p,r) for n,p,r in json.loads(file.read_text(encoding='utf-8-sig'))}


def pairs_from(root=D, sources=SOURCES):
    """The pre and post manifests may list different keys or have a different order."""
    root=Path(root)
    pairs=[]
    seen=set()
    for old,new in sources:
        pre=capture_set(root,old)
        post=capture_set(root,new)
        for key,pose in pre.items():
            if not re.fullmatch(r'[A-Za-z0-9_.-]+',key):
                raise ValueError('Invalid camera name '+repr(key))
            left,right=[root/tag/(key+'.png') for tag in (old,new)]
            if not left.is_file() or not right.is_file():
                continue
            if key not in post or not all(len(a)==len(b)==3 and all(
                    math.isclose(u,v,abs_tol=1e-5) for u,v in zip(a,b))
                    for a,b in zip(pose,post[key])):
                raise ValueError('Check camera coordinates for '+key+' in '+new)
            if key.lower() in seen:
                raise ValueError('Duplicate comparison '+key)
            seen.add(key.lower())
            # For revisits use the verified matched angle from the last pass.
            if old in ('all57_pre','district56_roads'):
                revisit='all57_review' if old=='all57_pre' else 'all57_endroads'
                if (root/'all57_lastlook'/(key+'.png')).is_file():revisit='all57_lastlook'
                replacement=root/revisit/(key+'.png')
                if replacement.is_file():
                    actual=capture_set(root,revisit).get(key)
                    if actual!=pose:raise ValueError('Revisit pose drift '+key)
                    right=replacement
            # Avoid comparing a missing catalogue object with a live one.
            # Both reference views below were recorded before the respective fix.
            reference={'greenTree':'all57_post','B_register':'all57_restored'}.get(key)
            if reference and (root/reference/(key+'.png')).is_file():
                if capture_set(root,reference).get(key)!=pose:raise ValueError('Reference pose drift '+key)
                left=root/reference/(key+'.png')
            group,title,note=text_for(key,pose)
            if key=='M16':note='Hộp kỹ thuật bên trái, ô giao nhận bị đóng ván và thư kiện bên phải.'
            if key=='alley':note='Kiểm tra cửa hậu, ống thoát nước và lối đi giữa hai dãy nhà.'
            pairs.append(dict(id=key,group=group,title=title,note=note,pose=pose,left=left,right=right))
    return pairs


def font(size,bold=False):
    face='segoeuib.ttf' if bold else 'segoeui.ttf'
    file=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/face
    if not file.is_file():
        file='DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'
    return ImageFont.truetype(str(file),size)


def board(row, number, count):
    """Use entire frame, even at a different aspect ratio. No grading or retouch."""
    out=Image.new('RGB',(1600,720),'#10181b')
    d=ImageDraw.Draw(out)
    white,mint,amber,muted='#f4f4eb','#83e5c3','#ffbf7a','#b3c4c7'
    def label(x,y,text,color,width,size,bold=False,anchor='lm'):
        f=font(size,bold)
        while f.getlength(text)>width:
            size-=1
            if size<14:
                raise ValueError('Caption too long in '+row['id'])
            f=font(size,bold)
        d.text((x,y),text,font=f,fill=color,anchor=anchor)
    d.rectangle((28,19,41,33),fill='#ef634e')
    label(54,26,'REDSIGNAL     /     MÀN 1     /     '+row['group'].upper(),mint,1170,18,True)
    label(1571,26,f'CRAFTLAND STUDIO      {number:02}  /  {count:02}',muted,300,17,True,'rm')
    label(28,68,row['title'],white,1215,36,True)
    label(1571,70,row['id'],muted,284,19,False,'rm')
    for j,(side,name,color) in enumerate([('left','TRƯỚC',amber),('right','SAU',mint)]):
        x=28+781*j
        d.rectangle((x,134,x+761,631),fill='#070e12')
        label(x,113,name,color,180,20,True)
        d.line((x+96,113,x+761,113),fill='#36464a',width=2)
        with Image.open(row[side]) as im:
            photo=ImageOps.contain(im.convert('RGB'),(762,498),Image.Resampling.LANCZOS)
            out.paste(photo,(x+(762-photo.width)//2,134+(498-photo.height)//2))
    label(28,658,row['note'],white,1540,22)
    label(28,693,'Ảnh từ trình biên tập ở cùng vị trí và hướng nhìn. Ánh sáng và sương có thể khác giữa hai lượt.',muted,1540,18)
    return out


def build(boards=None,output=Q,root=D,sources=SOURCES):
    rows=pairs_from(root,sources)
    if not rows:
        print('No complete pairs. Existing gallery left unchanged.')
        return [],[]
    selected=list(dict.fromkeys(PHOTOS if boards is None else boards))
    lookup={row['id']:row for row in rows}
    chosen=[key for key in selected if key in lookup]
    output=Path(output)
    photos=output/'views'
    photos.mkdir(exist_ok=True,parents=True)
    public=[]
    for row in rows:
        key=row['id']
        data={k:row[k] for k in ('id','group','title','note','pose')}
        data['board']=key+'.jpg' if key in chosen else None
        for side in ('left','right'):
            filename=photos/(key+'-'+side+'.jpg')
            with Image.open(row[side]) as im:
                if side=='left':
                    data['width'],data['height']=im.size
                elif im.size!=(data['width'],data['height']):
                    raise ValueError('Mismatched image size for '+key)
                rgb=im.convert('RGB')
                rgb.save(filename,quality=94,subsampling=0,optimize=True)
                if side=='right':
                    thumb=photos/(key+'-thumb.jpg')
                    rgb.thumbnail((464,312),Image.Resampling.LANCZOS)
                    rgb.save(thumb,quality=86,optimize=True)
                    data['thumb']=thumb.relative_to(output).as_posix()
            data[side]=filename.relative_to(output).as_posix()
        public.append(data)
    for i,key in enumerate(chosen,1):
        board(lookup[key],i,len(chosen)).save(output/(key+'.jpg'),quality=96,subsampling=0)
    ranks={key:i for i,key in enumerate(chosen)}
    public.sort(key=lambda row:ranks.get(row['id'],len(ranks)))
    payload=json.dumps(public,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    (output/'index.html').write_text(HTML.replace('__DATA__',payload),encoding='utf-8')
    print('pairs',len(rows),'boards',len(chosen),'output',output)
    missing=[n for n in selected if n not in chosen]
    if missing:
        print('Missing board pairs',', '.join(missing))
    return rows,chosen


HTML=r"""<!doctype html>
<html lang="vi">
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>RedSignal · Đối chiếu toàn quận</title>
<style>
*{box-sizing:border-box}
:root{color-scheme:dark;--bg:#10181b;--card:#1b262a;--text:#f3f5ef;--muted:#aebec4;--mint:#83e5c3;--line:#35464a;--amber:#ffbf7a}
body{margin:0;background:var(--bg);color:var(--text);font:16px/1.47 "Segoe UI",system-ui,sans-serif}
main{max-width:1620px;width:92%;margin:2.35rem auto}
header,nav,.line,.actions,.brand{display:flex;align-items:center;gap:.55rem;flex-wrap:wrap}
header,.line{justify-content:space-between}header{margin:.9rem 0 1.45rem}
.brand,small{font-size:.79rem;letter-spacing:.08em;text-transform:uppercase;font-weight:700;color:var(--mint)}
.brand:before{content:"";width:.82rem;height:.82rem;background:#ef634e}
h1,h2,p{margin:0}h1{font-size:clamp(2rem,4vw,3.6rem);line-height:1.12;letter-spacing:-.042em}
h2{font-size:clamp(1.32rem,2.55vw,2rem);line-height:1.23}
p,#count,.hint{color:var(--muted)}header p{margin-top:.66rem}
button,input,a{font:inherit;color:inherit}
button,a,input[type=search]{background:var(--card);border:1px solid var(--line);padding:.48rem .87rem;border-radius:8px;text-decoration:none}
button,a{cursor:pointer}button:hover,a:hover{border-color:var(--mint)}
button[aria-pressed=true]{color:#0f2724;background:var(--mint);border-color:var(--mint)}
input[type=search]{width:min(100%,22rem);padding:.75rem 1rem}
nav{margin:1rem 0}nav button{font-size:.92rem}
:focus-visible{outline:3px solid var(--amber);outline-offset:3px}
#count{border-top:1px solid var(--line);padding:1rem 0;font-size:.95rem}
#cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(322px,100%),1fr));gap:1rem}
.card{display:flex;flex-direction:column;padding:0;text-align:left;overflow:hidden}
.card img{width:100%;aspect-ratio:1.49;object-fit:contain;background:#080e10}
.body{display:grid;gap:.46rem;padding:.98rem;width:100%}
.body strong{font-size:1.11rem}.body span{font-size:.94rem;color:var(--muted)}.body small{letter-spacing:.035em}
.card b{margin:auto 1rem 1rem;color:var(--amber);font-size:.92rem}
dialog{background:var(--bg);border:0;color:inherit;width:100%;max-width:100%;height:100dvh;max-height:100dvh;padding:1.1rem 2.6vw;overflow:auto}
body:has(dialog[open]){overflow:hidden}
dialog::backdrop{background:#000}dialog p{margin:.67rem 0}
.actions{font-size:.95rem}.actions a{color:var(--mint)}
#stage{position:relative;overflow:hidden;background:#071112;margin:.88rem auto;aspect-ratio:var(--ratio);width:min(100%,calc(66dvh * var(--ratio)));isolation:isolate}
#stage.wide{width:100%}
#stage img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;user-select:none;pointer-events:none}
#before{clip-path:inset(0 calc(100% - var(--split)) 0 0)}
#rule{position:absolute;top:0;bottom:0;left:var(--split);border-left:2px solid white;filter:drop-shadow(1px 0 4px #10181b);pointer-events:none}
#rule:after{content:"↔";background:white;color:#182323;position:absolute;top:50%;transform:translate(-50%,-50%);font-size:1.24rem;border-radius:30px;padding:4px 9px}
#slider{position:absolute;inset:0;width:100%;height:100%;opacity:0;margin:0;cursor:ew-resize;touch-action:none}
.stamp{position:absolute;top:10px;padding:4px 10px;color:var(--amber);background:#071215ed;border-radius:5px;font-weight:700;pointer-events:none}
#leftLabel{left:10px}#rightLabel{right:10px;color:var(--mint)}
#stage:focus-within{outline:2px solid var(--amber)}.hint{text-align:center;font-size:.91rem}
[hidden]{display:none!important}
@media(max-width:650px){main{margin:1.45rem auto}button,a{padding:.43rem .62rem}nav,.actions{gap:.4rem}.actions{font-size:.88rem}input[type=search]{margin-top:.43rem;width:100%}#stage{width:100%}dialog{padding:1rem 3.2vw}}
</style>
<main>
<div class="brand">RedSignal &nbsp; / &nbsp; Màn 1 &nbsp; / &nbsp; Craftland Studio</div>
<header><div><h1>Đối chiếu toàn quận</h1>
<p>Chọn một góc máy rồi kéo vạch chia. Ảnh thu nhỏ hiển thị lần chụp sau.</p></div>
<input id="query" type="search" placeholder="Tìm khu vực, địa điểm hoặc mã đường…" aria-label="Tìm góc máy"></header>
<p>Ảnh chụp từ trình biên tập. Hai lượt dùng cùng vị trí và hướng nhìn. Ánh sáng và sương có thể khác nhau.</p>
<nav id="filters" aria-label="Lọc theo khu vực"></nav>
<div id="count" aria-live="polite"></div><section id="cards" aria-label="Các cặp ảnh"></section>
</main>
<dialog id="viewer" aria-labelledby="title">
<div class="line"><div><small id="location"></small><h2 id="title"></h2></div>
<div class="actions"><button id="prev">← Góc trước</button><button id="next">Góc sau →</button><button id="close">Đóng ✕</button></div></div>
<p id="note"></p>
<div class="line">
<div class="actions"><button id="split">So sánh</button><button id="old">Trước</button><button id="new">Sau</button><button id="size">Toàn chiều rộng</button></div>
<div class="actions"><a id="sheet" target="_blank" rel="noopener">Xem ảnh ghép ↗</a><span id="coords" class="hint"></span></div></div>
<div id="stage"><img id="after" alt="Sau chỉnh sửa"><img id="before" alt="Trước chỉnh sửa">
<span id="rule"></span><input id="slider" type="range" min="0" max="100" step=".1" value="50" aria-label="Tỷ lệ ảnh trước">
<span class="stamp" id="leftLabel">Trước</span><span class="stamp" id="rightLabel">Sau</span></div>
<p class="hint">Ảnh từ Studio. Ánh sáng và sương có thể khác nhau. Kéo vạch giữa ảnh hoặc chọn thanh trượt và dùng phím mũi tên.</p>
</dialog>
<script>
const pages=__DATA__, el=id=>document.getElementById(id)
const fold=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replaceAll('đ','d')
const groups=['Tất cả','Tiêu biểu',...new Set(pages.map(p=>p.group))]
const belongs=(p,i)=>i===0||(i===1?!!p.board:p.group===groups[i])
function add(parent,tag,text){const node=document.createElement(tag);node.textContent=text;parent.append(node);return node}
function press(node,value){node.setAttribute('aria-pressed',String(value))}
let group=0,visible=[],index=0,mode='split'
groups.forEach((g,i)=>{
 const count=pages.filter(p=>belongs(p,i)).length
 const b=add(el('filters'),'button',g+' · '+count)
 b.disabled=count===0
 b.onclick=()=>{group=i;list()}
})
function list(){
 const words=fold(el('query').value).trim().split(/\s+/)
 visible=pages.filter(p=>belongs(p,group)&&words.every(w=>fold([p.title,p.id,p.group,p.note].join(' ')).includes(w)))
 Array.from(el('filters').children).forEach((b,i)=>press(b,i===group))
 el('count').textContent=visible.length?visible.length+' / '+pages.length+' cặp ảnh · '+groups[group]:'Không tìm thấy góc máy. Hãy đổi nhóm hoặc từ khóa.'
 el('cards').replaceChildren()
 visible.forEach((p,i)=>{
  const card=add(el('cards'),'button','');card.className='card'
  const img=add(card,'img','');img.alt='';img.loading='lazy';img.src=p.thumb
  const body=add(card,'span','');body.className='body'
  add(body,'small',p.group+(p.board?' · Tiêu biểu':''))
  add(body,'strong',p.title);add(body,'span',p.note)
  add(card,'b','So sánh trước và sau →')
  card.onclick=()=>{mode='split';el('slider').value=50;view(i)}
 })
}
function cut(n){
 el('stage').style.setProperty('--split',n+'%')
 el('leftLabel').hidden=n<18;el('rightLabel').hidden=n>82
}
function show(which){
 mode=which
 for(const id of ['split','old','new'])press(el(id),id===mode)
 el('rule').hidden=el('slider').hidden=which!=='split'
 cut(mode==='split'?Number(el('slider').value):mode==='old'?100:0)
}
function view(i){
 index=(i+visible.length)%visible.length
 const p=visible[index],pos=p.pose[0]
 el('location').textContent=p.group+'   /   '+(index+1)+' trên '+visible.length
 el('title').textContent=p.title;el('note').textContent=p.note
 el('coords').textContent=pos.map((v,i)=>'XYZ'[i]+' '+Number(v.toFixed(2))+' m').join('  ·  ')
 el('before').src=p.left;el('after').src=p.right
 el('sheet').hidden=!p.board;if(p.board)el('sheet').href=p.board
 el('stage').style.setProperty('--ratio',p.width/p.height)
 show(mode)
 if(!el('viewer').open)el('viewer').showModal()
 el('viewer').scrollTop=0
}
for(const id of ['split','old','new'])el(id).onclick=()=>show(id)
el('query').oninput=list
el('slider').oninput=e=>cut(Number(e.target.value))
el('size').onclick=()=>{el('size').textContent=el('stage').classList.toggle('wide')?'Vừa màn hình':'Toàn chiều rộng'}
el('prev').onclick=()=>view(index-1);el('next').onclick=()=>view(index+1)
el('close').onclick=()=>el('viewer').close()
el('viewer').onkeydown=e=>{
 if(e.target===el('slider'))return
 if(e.key==='ArrowLeft')view(index-1)
 if(e.key==='ArrowRight')view(index+1)
}
list()
</script>
</html>
"""


def self_test():
    """Render one identical pair in a temporary directory, plus one missing shot."""
    with tempfile.TemporaryDirectory(prefix='RedSignal-pair-') as folder:
        root=Path(folder)
        source='all57_pre'
        pose=capture_set(D,source)['A_aid']
        for tag in ('pre','post'):
            (root/tag).mkdir()
            (root/(tag+'_poses.json')).write_text(
                json.dumps([['A_aid',*pose],['A_bay',*pose]]),encoding='utf-8')
            shutil.copyfile(D/source/'A_aid.png',root/tag/'A_aid.png')
        shutil.copyfile(D/source/'A_bay.png',root/'pre'/'A_bay.png')
        dest=root/'demo'
        rows,ids=build(['A_aid'],dest,root,[('pre','post')])
        assert len(rows)==1 and ids==['A_aid']
        assert (dest/'views/A_aid-left.jpg').read_bytes()==(dest/'views/A_aid-right.jpg').read_bytes()
        with Image.open(dest/'A_aid.jpg') as im:
            assert im.size==(1600,720)
        html=(dest/'index.html').read_text(encoding='utf-8')
        script=html.split('<script>')[1].split('</script>')[0]
        data=json.loads(script.split('const pages=',1)[1].split(', el=id=>',1)[0])
        assert all((dest/data[0][key]).is_file() for key in ('board','left','right','thumb'))
        if shutil.which('node'):
            subprocess.run(['node','--check'],input=script.encode('utf-8'),check=True)
        altered=[['A_aid',pose[0],[1,2,3]]]
        (root/'post_poses.json').write_text(json.dumps(altered),encoding='utf-8')
        try:
            pairs_from(root,[('pre','post')])
        except ValueError as e:
            assert 'camera' in str(e)
        else:
            raise AssertionError('Different camera should have been rejected')
    print('Gallery self-test passed.')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--boards',nargs='*',help='Ordered camera IDs. Omit for the default selection.')
    cli.add_argument('--output',type=Path,default=Q)
    cli.add_argument('--self-test',action='store_true')
    args=cli.parse_args()
    if args.self_test:
        self_test()
    else:
        build(args.boards,args.output)

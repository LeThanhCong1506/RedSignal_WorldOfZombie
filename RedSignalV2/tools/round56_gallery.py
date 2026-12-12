"""Portable, offline Vietnamese photo comparison for the district survey."""
import json
from pathlib import Path
import re

from PIL import Image


def build(Q, pages):
    """Copy only browser previews. Original PNGs stay untouched in the survey."""
    Q = Path(Q)
    pictures = Q / 'views'
    pictures.mkdir(exist_ok=True, parents=True)
    rows = []
    seen = set()
    for page in pages:
        row = {k: str(page.get(k) or '') for k in ('id', 'title', 'note', 'group')}
        key = row['id']
        if not re.fullmatch(r'[A-Za-z0-9_.-]+', key) or key.lower() in seen:
            raise ValueError(f'Invalid or duplicate view ID {key!r}')
        seen.add(key.lower())
        if not page.get('right'):
            row['group'] = 'Khảo sát'
        for side in ('left', 'right'):
            if side == 'right' and not page.get(side):
                row[side] = None
                continue
            dst = pictures / f'{key}-{side}.jpg'
            with Image.open(page[side]) as im:
                if side == 'left':
                    row['width'], row['height'] = im.size
                im.convert('RGB').save(dst, quality=92, optimize=True, subsampling=0)
            row[side] = dst.relative_to(Q).as_posix()
        rows.append(row)
    data = json.dumps(rows, ensure_ascii=False).replace('<', r'\u003c')
    dest = Q / 'index.html'
    dest.write_text(HTML.replace('__PAGES__', data), encoding='utf-8')
    return dest


HTML = r"""<!doctype html>
<html lang="vi">
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>RedSignal · Đối chiếu môi trường màn 1</title>
<style>
*{box-sizing:border-box}
:root{color-scheme:dark;--bg:#10171a;--card:#1b2529;--ink:#f1f3ec;--soft:#afc1c5;--mint:#99e7ce;--edge:#344349}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 "Segoe UI",Arial,sans-serif}
main{width:min(1530px,93vw);margin:3rem auto}
header,nav,.row,.controls{display:flex;align-items:center;flex-wrap:wrap;gap:10px}
header,.row{justify-content:space-between}
h1,h2,h3,p{margin:0}h1{letter-spacing:-.035em;line-height:1.15;font-size:clamp(2rem,4vw,3.6rem)}
small{font-size:.77rem;color:var(--mint);font-weight:700;letter-spacing:.08em;text-transform:uppercase}
header small{display:block;margin-bottom:.65rem}header small:before{content:"";display:inline-block;width:10px;height:10px;background:#fa6653;margin-right:10px}
p,#count{color:var(--soft)}header p{margin-top:.9rem}
button,input{font:inherit;color:inherit}button,input[type=search]{border:1px solid var(--edge);border-radius:8px;background:var(--card);padding:.5rem .96rem}
button{cursor:pointer}button:hover{border-color:var(--mint)}button[aria-pressed=true]{color:#11231f;background:var(--mint);border-color:var(--mint)}
:focus-visible{outline:3px solid #ffd279;outline-offset:3px}input[type=search]{width:min(96%,23rem)}
nav{margin:2rem 0 1rem;border-bottom:1px solid var(--edge);padding-bottom:1rem}
#count{font-size:.91rem;margin:0 0 1.25rem}
#cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(325px,100%),1fr));gap:1.25rem}
.card{display:flex;flex-direction:column;padding:0;overflow:hidden;text-align:left}
.preview{width:100%;aspect-ratio:1.65;object-fit:contain;background:#080e10;display:block}
.copy{display:grid;gap:.5rem;padding:1rem;flex:1;width:100%;align-content:start}
.copy strong{font-size:1.15rem;line-height:1.32}.copy span{color:var(--soft);font-size:.93rem}
.card b{margin:0 1rem 1rem;color:var(--mint);font-size:.94rem}.survey small,.survey b{color:#f0c586}
dialog{background:var(--bg);border:0;padding:1.1rem 2vw;color:inherit;width:100vw;max-width:100vw;height:100dvh;max-height:100dvh;margin:0;overflow:auto}
dialog::backdrop{background:#000}body:has(dialog[open]){overflow:hidden}
h2{font-size:clamp(1.16rem,2.3vw,1.75rem)}dialog p{margin:.6rem 0}
.controls{margin:1rem 0}.controls button{font-size:.93rem}
#stage{position:relative;isolation:isolate;overflow:hidden;background:#060909;margin:auto;max-width:100%;width:min(100%,calc(68dvh * var(--ratio)));aspect-ratio:var(--ratio)}
#stage.wide{width:100%}
#stage img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;pointer-events:none;user-select:none}
#before{clip-path:inset(0 calc(100% - var(--cut)) 0 0)}
#line{position:absolute;height:100%;left:var(--cut);top:0;border-left:2px solid white;pointer-events:none;filter:drop-shadow(0 1px 4px #000)}
#line:after{content:"↔";position:absolute;top:50%;transform:translate(-50%,-50%);padding:3px 8px;background:white;color:#152020;border-radius:8px;font-size:1.2rem}
#drag{position:absolute;inset:0;width:100%;height:100%;margin:0;opacity:0;cursor:ew-resize;touch-action:none}
#stage:focus-within{outline:2px solid #ffd279}
.stamp{position:absolute;top:12px;padding:4px 11px;border-radius:5px;background:#071218dc;color:white;font-weight:600;pointer-events:none}
#leftLabel{left:12px}#rightLabel{right:12px;color:var(--mint)}#help{font-size:.92rem;text-align:center}
[hidden]{display:none!important}
@media(max-width:640px){main{margin:1.6rem auto}button{padding:.47rem .63rem}.controls,nav{gap:6px}dialog{padding:1rem 3vw}input[type=search]{margin-top:.6rem;width:100%}}
</style>
<main>
<header><div><small>RedSignal &nbsp; / &nbsp; Màn 1</small><h1>Đối chiếu môi trường</h1>
<p>Chọn một góc máy để so sánh. Mục Khảo sát chỉ có ảnh trước khi sửa.</p></div>
<input id="query" type="search" aria-label="Tìm ảnh" placeholder="Tìm tuyến đường, khu vực hoặc ghi chú…"></header>
<nav id="filters" aria-label="Lọc theo nhóm"></nav><p id="count" aria-live="polite"></p><section id="cards"></section>
</main>
<dialog id="viewer" aria-labelledby="title">
<div class="row"><div><small id="location"></small><h2 id="title"></h2></div>
<div class="controls"><button id="prev">← Trước đó</button><button id="next">Tiếp theo →</button><button id="close">Đóng ✕</button></div></div>
<p id="note"></p>
<div class="controls"><button id="split">So sánh</button><button id="old">Trước</button><button id="new">Sau</button>
<button id="size">Toàn chiều rộng</button></div>
<div id="stage">
<img id="after" alt="Sau chỉnh sửa"><img id="before" alt="Trước chỉnh sửa">
<span id="line"></span><input id="drag" type="range" min="0" max="100" step=".1" value="50" aria-label="Tỷ lệ ảnh trước">
<span class="stamp" id="leftLabel">Trước</span><span class="stamp" id="rightLabel">Sau</span></div>
<p id="help"></p></dialog>
<script>
const pages=__PAGES__, $=id=>document.getElementById(id)
const fold=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replaceAll('đ','d')
const groups=['Tất cả',...new Set(pages.map(p=>p.group))]
let group=groups[0],visible=[],index=0
function append(root,tag,text){const el=document.createElement(tag);el.textContent=text;root.append(el);return el}
function press(el,on){el.setAttribute('aria-pressed',String(on))}
for(const name of groups){
 const b=append($('filters'),'button',name+' · '+pages.filter(p=>name===groups[0]||p.group===name).length)
 b.onclick=()=>{group=name;list()}
}
function list(){
 const words=fold($('query').value).trim().split(/\s+/)
 visible=pages.filter(p=>(group===groups[0]||p.group===group)&&words.every(w=>fold([p.id,p.title,p.group,p.note].join(' ')).includes(w)))
 Array.from($('filters').children).forEach((b,i)=>press(b,groups[i]===group))
 const pairs=visible.filter(p=>p.right).length
 $('count').textContent=visible.length?pairs+' cặp ảnh đối chiếu · '+(visible.length-pairs)+' góc chỉ có ảnh trước':'Không có góc máy phù hợp. Hãy đổi từ khóa hoặc nhóm ảnh.'
 $('cards').replaceChildren()
 visible.forEach((p,i)=>{
  const b=append($('cards'),'button','');b.className=p.right?'card':'card survey'
  const img=append(b,'img','');img.className='preview';img.alt='';img.loading='lazy';img.src=p.right||p.left
  const c=append(b,'span','');c.className='copy'
  append(c,'small',p.group+(p.right?' · Ảnh sau':' · Chỉ ảnh trước'))
  append(c,'strong',p.title||p.id);if(p.note)append(c,'span',p.note)
  append(b,'b',p.right?'So sánh trước và sau →':'Xem ảnh khảo sát →')
  b.onclick=()=>openAt(i)
 })
}
function cut(n){
 $('stage').style.setProperty('--cut',n+'%')
 $('leftLabel').hidden=n<18;$('rightLabel').hidden=n>82
}
function mode(which){
 const split=which==='split'
 for(const id of ['split','old','new'])press($(id),id===which)
 $('line').hidden=$('drag').hidden=!split
 cut(split?Number($('drag').value):which==='old'?100:0)
 $('help').textContent=!visible[index].right?'Ảnh khảo sát trước khi chỉnh sửa. Chưa có ảnh sau tại góc này.':
 split?'Kéo vạch chia hoặc dùng phím mũi tên khi đã chọn thanh trượt.':'Chọn So sánh để kéo vạch chia giữa hai ảnh.'
}
function openAt(i){
 index=(i+visible.length)%visible.length
 const p=visible[index]
 $('title').textContent=p.title||p.id;$('note').textContent=p.note
 $('location').textContent=p.group+'  /  '+(index+1)+' trên '+visible.length
 $('before').src=p.left
 $('after').hidden=!p.right
 if(p.right)$('after').src=p.right;else $('after').removeAttribute('src')
 $('stage').style.setProperty('--ratio',p.width/p.height)
 for(const name of ['split','old','new'])$(name).hidden=!p.right
 $('leftLabel').textContent=p.right?'Trước':'Chỉ ảnh trước'
 $('drag').value=50;mode(p.right?'split':'old')
 if(!$('viewer').open)$('viewer').showModal()
 $('viewer').scrollTop=0
}
for(const id of ['split','old','new'])$(id).onclick=()=>mode(id)
$('query').oninput=list
$('drag').oninput=e=>cut(Number(e.target.value))
$('size').onclick=()=>{$('size').textContent=$('stage').classList.toggle('wide')?'Vừa màn hình':'Toàn chiều rộng'}
$('prev').onclick=()=>openAt(index-1);$('next').onclick=()=>openAt(index+1)
$('close').onclick=()=>$('viewer').close()
$('viewer').onkeydown=e=>{if(e.target===$('drag'))return
 if(e.key==='ArrowLeft')openAt(index-1)
 if(e.key==='ArrowRight')openAt(index+1)
}
list()
</script>
</html>
"""

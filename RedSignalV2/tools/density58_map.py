"""Spatial index for the photo comparisons, in the same coordinate system as the roads."""
import html
from collections import Counter
from studio_v2 import read
from ultra_views import data
from density58_motifs import LABELS

STYLE="""
#atlas{border:1px solid var(--line);margin:20px 0;background:#101b20;border-radius:14px;overflow:hidden}
#atlas summary{padding:16px 21px;color:var(--amber);font-weight:700;cursor:pointer}
#district{display:grid;grid-template-columns:minmax(350px,1.1fr) minmax(250px,1fr);gap:20px;align-items:center;padding:0 20px 20px}
#district svg{width:100%;max-height:62vh;min-height:280px;aspect-ratio:396/391;display:block;background:#0c1519;border-radius:10px}
#district svg [data-view]{cursor:pointer;outline:none;transition:opacity .2s}
#district svg [data-view]:is(:hover,:focus-visible){filter:drop-shadow(0 0 2px white);stroke:white}
#district svg .street:is(:hover,:focus-visible){stroke:#78a6b3}
#district .numbers{display:flex;flex-wrap:wrap;gap:24px;margin:1.2rem 0}
#district strong{font-size:clamp(1.55rem,2.4vw,2.7rem);line-height:1.3;display:block}
#district .metrics p{line-height:1.45;margin:.85rem 0;font-size:.96rem}
#pop{display:block;margin-top:1rem;color:var(--amber);min-height:2.8em}
#district .metrics button{padding:.38rem .66rem;margin:4px 1px}
#district .legend{border-top:1px solid #2b3e44;padding-top:12px}
@media(max-width:820px){#district{grid-template-columns:1fr;gap:10px;padding:0 12px 12px}}
"""

ACTIONS="""
const atlas=el('district')
for(const pt of atlas.querySelectorAll('[data-view]')){
 const choose=()=>{
   group=0;el('query').value='';list()
   mode='split';el('slider').value=50
   view(visible.findIndex(p=>p.id===pt.dataset.view))
 }
 pt.addEventListener('click',choose)
 pt.addEventListener('keydown',e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();choose()}})
 for(const ev of ['pointerenter','focus'])pt.addEventListener(ev,()=>el('pop').textContent=pt.getAttribute('aria-label'))
}
for(const b of atlas.querySelectorAll('[data-toggle]')){
 b.onclick=()=>{
   const show=b.getAttribute('aria-pressed')!=='true'
   press(b,show);el(b.dataset.toggle).style.display=show?'':'none'
 }
}
"""

def render():
    title='Bản đồ vị trí mới · Chọn một tuyến hoặc điểm để mở ảnh'
    views=['turn06','bar06','cross10','grocer09','park11','yard18','north04','south11','canal26','night23','station33']
    roads=data()[1]
    sites=read('density58_sites')
    scatter=read('density58_placements')
    cars=sum(read('density58_car_placements'),[])
    counts=Counter(q[0] for q in scatter)
    countc=Counter(c['road'] for c in cars)
    counts2=Counter(q['road'] for q in sites)
    def attr(key,tip):
        return f'data-view="{key}" aria-label="{html.escape(tip)}" tabindex="0" role="button"'
    layers=[]
    for n,q in roads.items():
        x,z=q.xz(q.start,q.center)
        u,v=q.xz(q.end,q.center)
        tip=f'{n} · {countc[n]} xe mới, {counts2[n]} cụm ven đường, {counts[n]} chi tiết trên mặt đất'
        layers.append(f'<path {attr(n,tip)} class="street" d="M{x:.2f},{-z:.2f} L{u:.2f},{-v:.2f}" stroke="#30454c" stroke-width="{max(q.width,2.5):.2f}"/>')
    layers.append('<g id="pieces" fill="#cbdad9" opacity=".76" pointer-events="none">')
    for _,x,z,*_ in scatter:
        layers.append(f'<circle cx="{x:.1f}" cy="{-z:.1f}" r=".63"/>')
    layers.append('</g><g id="sites" fill="#79eac7" stroke="#0b3036" stroke-width=".65">')
    for i,q in enumerate(sites):
        tip=q['road']+' · '+LABELS[i]
        layers.append(f'<circle {attr(f"prop{i:02}",tip)} cx="{q["x"]}" cy="{-q["z"]}" r="2.7"/>')
    layers.append('</g><g id="cars" fill="#ffaf6c" stroke="#442117" stroke-width=".6">')
    for c in cars:
        x,z,y=c['x'],-c['z'],c['yaw']
        tip=c['road']+' · '+dict(sedan='Xe con',taxi='Taxi',van='Xe tải nhẹ')[c['kind']]+(' mở cửa' if c['door'] else '')
        view=next(k for k in views if k.endswith(c['road'][1:]) and (k!='park11' or c['road']=='M11') and (k!='south11' or c['road']=='V11'))
        if c['road']=='M06' and z<45:view='bar06'
        layers.append(f'<rect {attr(view,tip)} x="-1.65" y="-3.24" width="3.3" height="6.48" rx="1" transform="translate({x} {z}) rotate({y})"/>')
    layers.append('</g>')
    return f"""<details id="atlas" open><summary>{title}</summary><div id="district">
    <svg viewBox="-198 -202 396 391" aria-label="Sơ đồ đường và vị trí trang trí mới trong quận">
    <path d="M-187 -189v-9l-2 4m2-4 2 4" stroke="#a5bec5" fill="none"/><text x="-182" y="-190" fill="#a5bec5" font-size="8">Bắc</text>
    {''.join(layers)}</svg>
    <div class="metrics"><small>Đợt tăng mật độ &nbsp; / &nbsp; 73 tuyến có thay đổi</small>
    <div class="numbers"><div>Ô tô<strong>67 → 84</strong></div><div>Đồ rơi và mảnh vụn<strong>4.966 → 6.952</strong></div></div>
    <p>Chọn xe màu cam để xem cả cụm. Chọn chấm xanh để xem đồ đạc và rào chắn ở tầm mắt. Chọn mặt đường để xem ảnh khảo sát tuyến.</p>
    <p class="legend">Bật hoặc tắt từng lớp trên sơ đồ</p>
    <button data-toggle="cars" aria-pressed="true">▰ &nbsp; 17 xe</button>
    <button data-toggle="sites" aria-pressed="true">● &nbsp; 29 cụm</button>
    <button data-toggle="pieces" aria-pressed="true">⁙ &nbsp; Vết đường và mảnh vụn</button>
    <p>Các ký hiệu đã được phóng to để dễ chọn. Sơ đồ chỉ đánh dấu phần thêm mới. Ảnh so sánh hiển thị đầy đủ cảnh.</p>
    <output id="pop">Di chuột lên sơ đồ để xem tên đường và chi tiết mới.</output></div>
    </div></details>"""

def integrate(src):
    return (src.replace('</style>',STYLE+'</style>').replace('<nav id="filters"',render()+'<nav id="filters"')
            .replace('</script>',ACTIONS+'</script>').replace('Đối chiếu toàn quận','Xe bỏ lại và dấu vết sơ tán'))

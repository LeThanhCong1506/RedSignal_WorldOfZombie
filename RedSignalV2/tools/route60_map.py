"""Street and incident guide. World X is down the page and north is to the right."""
from math import sin,cos,radians
from html import escape
from studio_v2 import read
from route60_path import PATHS
from ultra_views import data

def guide(captions):
    out=['''<details class="plan" open><summary>Bản đồ tuyến · Chọn xe, đồ bỏ lại hoặc điểm đón để xem cùng góc trước và sau</summary>
    <div class="legend"><span style="color:#84efdb">━ Lối qua chợ</span><span style="color:#8abbf0">━ Nhánh đại lộ</span>
    <span style="color:#ffad73">● Xe mới</span><span style="color:#ffdf8c">◆ Đồ bỏ lại và rào</span><span style="color:#bba0ef">● Vệt phanh và mảnh vụn</span>
    <small>Bắc →</small></div>
    <div class="mapbody"><svg viewBox="-154 -64 258 98" xmlns="http://www.w3.org/2000/svg" role="group" aria-label="Hai tuyến từ gara tới tháp D, hướng bắc bên phải">
    <rect x="-154" y="-64" width="258" height="98" fill="#142124" rx="2"/>''']
    for _,r in data()[1].items():
        x0,y0,x1,y1=(r.center,r.start,r.center,r.end) if r.axis=='X' else (r.start,r.center,r.end,r.center)
        out.append(f'<path d="M{x0} {y0}L{x1} {y1}" stroke="#26383e" stroke-width="{r.width}"/>')
    out.append('<rect x="56" y="-16" width="19" height="40" fill="#223f35" rx="2"/>')
    for x,z,w,d in [(-42.1,-146,18,6),(-21,-92,8,15),(-7,33,31,18),(14,84,20,20)]:
        out.append(f'<rect x="{z-d/2}" y="{x-w/2}" width="{d}" height="{w}" fill="#445453" rx="1.1"/>')
    for _,x,z,_,_,_,k,_,_ in read('route60_decor')['rows']:
        out.append(f'<circle cx="{z:.2f}" cy="{x:.2f}" r="{.52 if k in ("skid","film","repair") else .24}" fill="#c7a1ff" opacity=".68"/>')
    for i in (1,0,2):
        path=' '.join(f'{z:.2f},{x:.2f}' for x,z in PATHS[i])
        col='#8abbf0' if i==1 else '#84efdb'
        out.append(f'<polyline points="{path}" fill="none" stroke="{col}" stroke-width=".57" stroke-linejoin="round"/>')
    def link(key,shapes):
        title=escape(captions[key][1],quote=True)
        out.append(f'<a href="#{key}" data-open="{key}" aria-label="{title}"><title>{title}</title>{shapes}</a>')
    for j,q in enumerate(read('route60_decor')['sites']):
        x,z=q['x'],q['z']
        link(f'site{j:02}',f'<g transform="translate({z},{x}) rotate(45)"><rect x="-1.28" y="-1.28" width="2.56" height="2.56" rx=".28" fill="#ffdf8c" stroke="#171f23" stroke-width=".32"/></g>')
    from route60_cars import POSES
    for n,((key,*_),q) in enumerate(zip(POSES,sum(read('route60_car_placements'),[]),strict=True),1):
        x,z=q['x'],q['z']
        link(key,f'<g transform="translate({z},{x})"><circle r="1.99" fill="#ffad73" stroke="#142124" stroke-width=".4"/><text y=".82" text-anchor="middle" font-size="2.36" fill="#142124" font-weight="bold">{n}</text></g>')
    for z,x,key,label in [(-145,-53,'gateA','A · Gara'),(-92,-11,'frontB','B · Chợ Minh An'),(30,-27,'entryC','C · Meridian'),(84,29,'padOrbit','D · Sân đáp')]:
        link(key,f'<text x="{z}" y="{x}" text-anchor="middle" font-size="3.1" fill="#faf9ee" paint-order="stroke" stroke="#142124" stroke-width="1.25" font-weight="600">{label}</text>')
    out.append('''</svg></div>
    <p>Đường nối mô tả lối đi ngoài phố. Hai đầu tại Meridian nối nhau qua nội thất và cầu thang. Vị trí biểu tượng lấy theo tâm của từng cụm.</p>
    </details>''')
    return ''.join(out)
def with_guide(html,captions):
    css="""<style>.plan{margin:1rem 0}.plan summary{font-weight:600;cursor:pointer}.mapbody{overflow:auto}.mapbody svg{width:100%;min-width:960px;display:block}.plan .legend{display:flex;gap:1rem;align-items:center;flex-wrap:wrap;margin:.7rem 0;font-size:.92rem}.plan small{margin-left:auto}.plan p{font-size:.89rem;margin-top:.5rem}.plan svg a:is(:hover,:focus) *{fill:white;stroke:#fc6848;stroke-width:.32}.plan svg a text{pointer-events:all}</style>"""
    js="""list()
document.querySelectorAll('[data-open]').forEach(a=>{
 a.addEventListener('click',e=>{
  e.preventDefault()
  group=0;el('query').value='';list()
  const idx=visible.findIndex(p=>p.id===a.dataset.open)
  if(idx<0)return
  el('slider').value=50;mode='split';view(idx)
 })
})
</script>"""
    html=html.replace('<main>',css+'<main>').replace('<nav id="filters"',guide(captions)+'<nav id="filters"')
    return html.replace('list()\n</script>',js)

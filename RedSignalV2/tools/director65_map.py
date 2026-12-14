"""Publish a self-contained diagram of actual FC pools and the measured routes."""
from director65_qa import pools, PROJECT
from routes import ROUTES
from park62_check import legs

EVENTS = [
    ('A · Cổng cứu hộ','2 con lảng vảng ngoài gara.'),
    ('Ngã rẽ','3 con lảng vảng quanh hai lối đi.'),
    ('B · Chợ hoặc đại lộ','Tối đa 3 con tập kích. Kiểm tra lối sau theo nhánh người chơi đang đi.'),
    ('Trước sảnh','2 con khi đội sắp hội lại.'),
    ('C · Cầu dao','Cửa cuốn bắt đầu nâng sẽ gọi tối đa 4 con từ phố.'),
    ('Sảnh Meridian','Xét thêm 3 con sau 6 giây nếu đội còn giữ sảnh và chịu được. Lên thang sẽ ngừng gọi thêm.'),
    ('Mái C','4 con đầu. Cứ 15 giây xét thêm 3 con, tối đa 4 lượt. Khi đội rút xuống sẽ dừng.'),
    ('Chân thang thoát hiểm','Tối đa 3 con từ các lối dẫn qua công viên.'),
    ('Công viên','Tối đa 3 con ở khúc rẽ.'),
    ('Sân trước tháp','Tối đa 3 con ở hướng tới cửa chính.'),
    ('D · Sảnh thang máy','Tối đa 4 con từ phía ngoài. Không có điểm sinh trong cabin hay trên mái D2.'),
]

def render(out):
    lanes=pools((PROJECT/'Assets/RedSignal/Gameplay/DQInfectedDirector.fcg').read_text(encoding='utf-8-sig'))
    points={tuple(spot) for lane in lanes for spot in lane}
    assert len(lanes)==len(EVENTS)
    def xy(x,z):
        return round(216+2.94*x,2), round(380-2.94*z,2)
    def track(points,color):
        coord=' '.join('%g,%g'%xy(x,z) for x,z in points)
        return f'<polyline points="{coord}" stroke="{color}" stroke-width="2.7" fill="none" stroke-linejoin="round"/>'
    paths=legs()
    chart=track([(-42.1,-153.2)]+ROUTES['market'],'#75d6d2')+track(ROUTES['street'],'#f2bf70')
    for k in ('Meridian','Cross','Garden','Lobby'):
        chart+=track([(x,z) for x,_,z in paths[k][0]],'#b3ddd3')
    for x,z,label in [(-37,-144,'A   Gara'),(-16,-76,'B   Chợ Minh An'),(-37,-46,'Đại lộ'),(6,27,'C   Meridian'),(19,67,'Công viên'),(-12,110,'D   Tháp')]:
        u,v=xy(x,z)
        chart+=f'<text x="{u}" y="{v}">{label}</text>'
    for x,y,z in sorted(points):
        lx,ly=xy(x,z)
        group=' '.join(str(i+1) for i,lane in enumerate(lanes) if (x,y,z) in lane)
        chart+=f'<circle class="dot" data-events="{group}" cx="{lx}" cy="{ly}" r="3.6"><title>X {x} · Y {y} · Z {z}</title></circle>'
    buttons=''
    for i,(name,note) in enumerate(EVENTS,1):
        buttons+=f'<button data-id="{i}"><b>{i:02d}</b><span><strong>{name}</strong>{note}</span></button>'
    page="""<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>RedSignal · Điều phối zombie</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#10171b;color:#f4f1e8;font:15px/1.43 system-ui}
main{max-width:1020px;margin:auto;padding:24px}article{display:grid;grid-template-columns:42% 1fr;gap:25px}
h1{font-size:clamp(22px,4vw,34px);margin:5px 0 10px}small,b{color:#ff886b;letter-spacing:.1em;font-weight:750}
h2{font-size:18px}p,li{color:#bfcfcd}svg{width:100%;max-height:87vh;background:#162429;border-radius:12px;position:sticky;top:15px}
text{font:bold 13px system-ui;fill:#dce6e0}.dot{fill:#ff7658;stroke:#351917;stroke-width:1;transition:opacity .15s}.dim{opacity:.10}
button{display:flex;gap:15px;border:1px solid transparent;border-bottom-color:#35444b;background:none;color:#bdcbca;text-align:left;width:100%;padding:9px 11px;font:inherit;font-size:14px;cursor:pointer}
button:hover,button[aria-pressed=true]{background:#233331;border:1px solid #678783;border-radius:8px}
strong{display:block;font-size:15px;color:#f7f2e7;margin-bottom:2px}
@media(max-width:610px){article{grid-template-columns:1fr;gap:8px}svg{height:54vh;top:0;z-index:2}main{padding:12px}}
</style><main><small>REDSIGNAL &nbsp; / &nbsp; MÀN 1 &nbsp; / &nbsp; QA 65</small>
<h1>Từ gara tới tháp cứu hộ</h1>
<p>Sơ đồ nhìn từ trên xuống, bắc ở phía trên. Chấm cam là vị trí có thể sinh zombie. Chọn một chặng để lọc điểm. Di chuột lên chấm để đọc tọa độ trong Studio.</p>
<article><svg role="img" aria-label="Các lối vào theo trục X và Z" viewBox="0 0 370 870">
<defs><pattern id="g" width="29.4" height="29.4" patternUnits="userSpaceOnUse"><path d="M0 29.4 V0 H29.4" fill="none" stroke="#283d41"/></pattern></defs>
<rect width="370" height="870" fill="url(#g)"/>@@SVG@@
<text x="240" y="780">10 m</text><path stroke="#d8e6dc" stroke-width="2" d="M240 790 h29.4"/>
</svg><section>
<button data-id="0" aria-pressed="true"><b>＋</b><strong>Toàn tuyến · @@N@@ vị trí khác nhau</strong></button>
@@BUTTONS@@</section></article>
<h2>Cách đọc nhịp đàn</h2>
<p>Số lượng trên là mức tối đa từng đợt cho ba người. Tổng số đang hoạt động tối đa là 4 khi đi một mình, 6 khi đi đôi và 8 khi có ít nhất ba người đứng vững. Khi giảm trần, các con đang đuổi vẫn được giữ lại.</p>
<p>Đợt tùy chọn bị bỏ khi có người gục, mất máu hai lần trong 5 giây hoặc đội đang hạ nhiệt. Máy chủ kiểm tra khoảng cách, hướng nhân vật, vật cản và chỗ trống trước khi gọi từng con. Điểm bị lộ có thể khiến cả lượt bị bỏ.</p>
<h2>Đối chiếu khi chơi thử</h2>
<p>Tại cổng A, đợt bổ sung ở sảnh C và chân thang ra công viên, hệ thống có thể tìm lại lối vào tối đa 3 lần trong cùng 4,5 giây. Nếu mọi điểm đều ở gần hoặc lộ trước mắt người chơi, đợt đó vẫn được bỏ qua. Xem lý do ở dòng <code>[RS65] blocked</code>.</p>
<p>Ở gara, kiểm tra dòng <code>[RS66] held</code> và đối chiếu với vật phẩm trên tay nhân vật. Nếu hiện <code>timeout</code>, ghi lại cả dòng để phân biệt lỗi khởi tạo, cấp, chọn ô và xác nhận.</p>
<ol><li>Play 1 Client từ gara. Tìm dòng <code>[RS65]</code> ở log máy chủ, rồi đi theo chợ và đại lộ trong hai lượt khác nhau.</li>
<li>Tại C, kiểm tra cửa cuốn khi còn đồng đội ở dưới sảnh và khi cả nhóm lên thang. Quan sát đường vòng xe và cửa, kiểm tra có con nào kẹt hoặc đánh xuyên vách.</li>
<li>Đi xuống công viên, vào D. Không có điểm sinh trong cabin hoặc trên bãi đáp cuối. Điểm ở cao độ khác nhau có thể trùng nhau trên sơ đồ.</li></ol>
<p>Dữ liệu từ mã FC và các tuyến đo trong scene. Đây là sơ đồ thiết kế, chưa phải bản ghi trận chơi. Tia nhìn mô phỏng theo hộp va chạm, không đại diện cho mọi góc camera.</p>
</main><script>
const dots=document.querySelectorAll('circle'), buttons=document.querySelectorAll('button');
for(const b of buttons) b.onclick=()=>{
 for(const k of buttons) k.setAttribute('aria-pressed',String(k===b))
 for(const d of dots) d.classList.toggle('dim',b.dataset.id!=='0'&&!d.dataset.events.split(' ').includes(b.dataset.id))
}
</script></html>"""
    out.parent.mkdir(exist_ok=True,parents=True)
    out.write_text(page.replace('@@SVG@@',chart).replace('@@N@@',str(len(points))).replace('@@BUTTONS@@',buttons),encoding='utf8',newline='\n')

if __name__=='__main__':
    render(PROJECT/'QA/RedSignal_M1/Zombies65/index.html')

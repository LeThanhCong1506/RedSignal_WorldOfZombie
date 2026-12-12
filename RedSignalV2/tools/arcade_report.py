"""Fixed-position pairs from Craftland Studio for the Corner Market block."""
from pathlib import Path
from studio_v2 import D,ROOT,read
from media import board
from PIL import Image
import json,numpy as np,av
Q=ROOT/'QA/RedSignal_M1/CornerMarket'
PAGES=[
 ('user','Tòa B  /  Góc bạn chọn','Dịch nhà 2 m về bên trái. Vỉa hè bạc chạy từ biển chỉ đường qua cửa chợ đến phố phía sau.'),
 ('front','Lối trước cửa chợ','Khoảng trống từ mép mái bạt tới tòa đối diện tăng từ 4,87 m lên 6,87 m.'),
 ('landing','Nhìn từ đường V15','Nền lát nối trực tiếp vạch qua đường với lối đi giữa hai tòa nhà.'),
 ('plan','Toàn ô phố','Tòa chợ dịch về phía đường có hàng xe. Hai vị trí đỗ và các đường bao quanh giữ nguyên.'),
 ('oblique','Từ phía trạm cứu hộ','Mái, thân, chân tòa B và biển hiệu cùng dịch chuyển.'),
 ('tower','Thân nhà và khối đế','Kiểm tra gờ tường, tầng trệt và các tầng trên từ phía tây.'),
 ('frontage','Lối vào chính','Vạch vàng rẽ vào cửa hàng. Vạch màu đá tiếp tục về lối qua đường.'),
 ('shop','Nhìn từ trước cửa','Giữ lối đi giữa quầy thu ngân và kệ hàng.'),
 ('inside','Từ quầy nhìn ra','Kiểm tra thảm, khung cửa và lối vào sau khi dịch nhà.'),
 ('rear','Lối nhận hàng','Lối xuyên qua cửa sau vẫn cùng trục với vạch qua đường phía bắc.'),
 ('dock','Góc nhận hàng','Thùng rác chuyển sang phía đông khu nhận hàng để tránh lối bên hông.'),
 ('west','Bãi đỗ xe','Giữ hai ô đỗ và vùng sơn vàng. Dải lát chạy sát mặt bên của chợ.'),
 ('port','Nhìn về trạm cứu hộ','Đối chiếu khoảng trống trước mái đón, lối vào và tòa văn phòng.'),
 ('walk','Mái bạt nhìn từ trên','Kiểm tra khoảng trống trên sân giữa hai tòa.'),
 ('approach','Từ chợ nhìn ra phố','Lối qua đường đối diện được giữ nguyên vị trí.'),
 ('far','Phần đất sau chợ','Vỉa hè nối qua phần nền thấp tới đầu vạch V15.'),
 ('link','Từ mép đường nhìn vào','Mép mới nối với thềm trước cửa và không che vạch qua đường.'),
 ('end','Đầu vạch nhìn từ trên','Giữ vạch qua đường, vạch dừng và lòng đường.'),
 ('kerb','Chỗ hạ vỉa','Mặt dốc nối đầu vạch ở V15 với sân. Phần gờ nổi có màu vàng.'),
 ('side','Bên hông phía đông','Đường đi vòng nối sân trước với góc nhìn về gara A.'),
 ('corner','Góc V15 và V17','Nối phần nền còn trống giữa hai đoạn vỉa hiện hữu trong cùng ô phố.'),
 ('return','Từ góc phố nhìn lại','Kiểm tra mặt lát, rãnh thu nước và khoảng trống dọc nhà bên cạnh.')]
def fmt(n):return f'{n:,}'.replace(',','.')
def run():
 q=read('arcade_qa_reopen')
 assert not q['errors'] and not q['building_review'] and not any(d['bad'] for d in q['floor'].values())
 assert read('arcade_build')['success']
 logs={cat:read('arcade_log_'+cat) for cat in ('editor','server','client','build','resource')}
 assert not any(logs.values()),str(logs)[:650]
 Q.mkdir(exist_ok=True,parents=True)
 pre={k:(p,r) for k,p,r in read('arcade_pre_poses')}
 post={k:(p,r) for k,p,r in read('arcade_final_poses')}
 assert {k for k,_,_ in PAGES}==set(post)
 notes=[]
 for j,(k,title,note) in enumerate(PAGES):
  assert pre[k]==post[k]
  before='arcade_pre/'+k;after='arcade_final/'+k
  with Image.open(D/(before+'.png')) as a, Image.open(D/(after+'.png')) as b:
   assert a.size==b.size==(1120,760)
   assert np.mean(np.abs(np.asarray(a.convert('RGB'),float)-np.asarray(b.convert('RGB'),float)))>.28,k
  board(title,note,before,after,j+1).save(Q/(k+'.jpg'),quality=95,subsampling=0)
  notes.append(f'| [{title}]({k}.jpg) | {note} |')
 cut=('user','front','frontage','inside','dock','landing','end','corner')
 with av.open(str(Q/'doi-chieu.mp4'),'w') as mux:
  st=mux.add_stream('libx264',rate=10)
  st.width,st.height,st.pix_fmt=1600,720,'yuv420p'
  st.options={'threads':'3','preset':'veryfast','crf':'17'}
  for name in cut:
   with Image.open(Q/(name+'.jpg')) as img:rgb=np.asarray(img.convert('RGB'))
   for _ in range(30):
    for pkt in st.encode(av.VideoFrame.from_ndarray(rgb,format='rgb24')):mux.mux(pkt)
  for pkt in st.encode():mux.mux(pkt)
 with av.open(str(Q/'doi-chieu.mp4')) as video:
  assert sum(1 for _ in video.decode(video=0))==240
 pts=sum(t['samples'] for t in q['floor'].values())
 samples=sum(t['samples'] for t in q['local'].values())
 text=['# Tòa B Corner Market và vỉa hè','',
  '[Góc ảnh người dùng](user.jpg) · [Lối vào](front.jpg) · [Đầu vạch V15](landing.jpg) · [Video 24 giây](doi-chieu.mp4)','',
  'Tòa gạch với mái bạt sọc trong ảnh là B Corner Market trong Studio. Dịch 2 m theo trục +Z, sang trái theo góc máy. Giữ vị trí chung của gara, tòa sân đáp, bãi đỗ và các vạch qua đường.',
  '','| Khoảng cách tới tường văn phòng | Trước | Sau |','| --- | ---: | ---: |','| Mặt tiền | 6,59 m | 8,59 m |','| Mép mái bạt | 4,87 m | 6,87 m |',
  '','Đo trên mặt bằng giữa hai mép mô hình. Bề rộng lỗ cửa không thay đổi. 110 đối tượng theo tòa nhà, gồm thùng rác chuyển sang bên đông khu nhận hàng. Tách 19 mặt thuộc tòa B trong nhóm ghép với kho. Các vùng va chạm của kho được giữ nguyên.',
  '','## Kiểm tra bản đã lưu','',
  f'- {fmt(pts)} mẫu nền, gồm 7 đường đo trên dốc hạ vỉa cách nhau 45 cm. Bước cao nhất của các hộp va chạm trên dốc là {q["floor"]["landing"]["step"]*1000:.2f} mm.'.replace('11.66','11,66'),
  f'- {len(q["local"])} vệt di chuyển với {fmt(samples)} mẫu quanh tòa nhà, qua cửa và ra đầu phố. Không phát hiện thiếu nền hay va chạm chắn đường trong phép đo.',
  f'- {fmt(q["team"]["samples"])} mẫu trên hai tuyến nhiệm vụ và đường từ điểm sinh. {q["building_checks"]} kiểm tra công trình đạt.',
  '- Hai đối tượng mới dùng chung vật liệu với sân trạm. Thêm 640 tam giác và 31 hộp va chạm. Build release thành công. Năm nhóm log MCP không trả lỗi lúc kiểm tra.',
  '- Đối chiếu camera editor và hình học. 64 mesh toàn scene chưa có dữ liệu bề mặt chi tiết. Chưa đi thử bằng nhân vật, chưa đo FPS hoặc Cost mới.',
  '','## Đối chiếu cùng vị trí và hướng máy','',
  'Các ảnh góc phố và dốc V15 so với lần kiểm trước khi hoàn thiện góc. Video ghép từ ảnh tĩnh Studio. Đường xanh quanh đèn là ký hiệu của editor.',
  '','| Góc máy | Nội dung |','| --- | --- |',*notes]
 (Q/'README.md').write_text('\n'.join(text)+'\n',encoding='utf8')
 (Q/'kiem-tra.json').write_text(json.dumps({'results':q,'cameras':post},ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 print(len(post),'camera pairs',pts,'floor points',samples,'route points, video verified')
if __name__=='__main__':run()

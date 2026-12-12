"""Compare the saved checkout from identical Studio cameras."""
import av,json
import numpy as np
from PIL import Image
from studio_v2 import D,ROOT,read
from media import board

Q=ROOT/'QA/RedSignal_M1/MarketCheckout'
PAGES=[
 ('user','Tòa B   /   Quầy thu ngân','Năm hộp hàng nằm dọc mặt quầy. Máy quét và máy in có kệ riêng ở đầu bàn.'),
 ('side','Nhìn từ lối khách xếp hàng','Khay hàng từng nhô ra khỏi quầy và xuyên qua bàn. Khay mới nằm hoàn toàn trên mặt gỗ.'),
 ('plan','Mặt bằng quầy','Mặt quầy rộng 0,83 m và dài 3,21 m. Các thiết bị được căn theo trục dài của bàn.'),
 ('entry','Từ cửa chính nhìn vào','Giữ khoảng trống cho khách ở cạnh quầy và lối sang tủ mát.'),
 ('till','Chỗ đứng của thu ngân','Bỏ tấm màn hình xanh thừa. Giữ cụm hai màn hình đen của máy thu ngân, đặt bàn phím về phía nhân viên.'),
 ('north','Đầu quầy phía tủ mát','Kệ máy quét nối sát đầu bàn. Khay hàng nằm phía cửa chính.'),
 ('low','Kiểm tra gầm bàn','Kiểm tra mép dưới mặt quầy và khoảng trống giữa hai chân bàn.'),
 ('wall','Kệ sát tường phía tây','Thùng hàng nằm ngoài chân kệ và ở phía trong đường viền của lối đi.'),
 ('shelf','Chân kệ','Kiểm tra mép tủ thấp, chân kệ và vị trí các thùng hàng.'),
 ('back','Cửa nhận hàng','Thu gọn cụm thùng cạnh tủ, căn chân tủ trên sàn và giữ thông lối ra phía sau.'),
 ('door','Cửa vào cửa hàng','Đối chiếu ngưỡng cửa, vị trí quầy và lối đi dọc cửa hàng.'),
 ('aisle','Nhìn về cửa chính','Giữ trống trục đi giữa hai cửa, bên cạnh quầy.'),
 ('cooler','Tủ mát','Kiểm tra phần tiếp giáp giữa mặt tủ và dải trang trí phía trên.')]
def run():
 q=read('till_qa_reopen')
 assert not q['failed'] and not q['building_failures'] and read('till_build')['success']
 logs={k:read('till_log_'+k) for k in ('editor','client','server','resource','build')}
 assert not any(logs.values()),str(logs)[:350]
 Q.mkdir(parents=True,exist_ok=True)
 poses=read('till_final_poses')
 assert poses==read('till_pre_poses')
 assert {k for k,_,_ in PAGES}=={k for k,_,_ in poses}
 rows=[]
 for number,(k,title,note) in enumerate(PAGES,1):
  before='till_pre/'+k
  after='till_final/'+k
  with Image.open(D/(before+'.png')) as a,Image.open(D/(after+'.png')) as b:
   assert a.size==b.size==(1120,760)
   if k in ('user','side','entry','till'):
    def rgb(img):return np.asarray(img.convert('RGB'),float)
    trial='till_fix' if (D/'till_rebind.json').exists() else 'till_trial'
    with Image.open(D/trial/(k+'.png')) as fixed:
     assert np.mean(abs(rgb(b)-rgb(fixed)))<np.mean(abs(rgb(a)-rgb(b))),k
  board(title,note,before,after,number).save(Q/(k+'.jpg'),quality=95,subsampling=0)
  rows.append(f'| [{title}]({k}.jpg) | {note} |')
 cut=('user','side','plan','till','entry','back')
 with av.open(str(Q/'doi-chieu.mp4'),'w') as output:
  st=output.add_stream('libx264',rate=10)
  st.width,st.height,st.pix_fmt=1600,720,'yuv420p'
  st.options={'threads':'3','preset':'veryfast','crf':'17'}
  for name in cut:
   with Image.open(Q/(name+'.jpg')) as im: pixels=np.asarray(im.convert('RGB'))
   for _ in range(30):
    for packet in st.encode(av.VideoFrame.from_ndarray(pixels,format='rgb24')):output.mux(packet)
  for packet in st.encode():output.mux(packet)
 with av.open(str(Q/'doi-chieu.mp4')) as result:
  assert sum(1 for _ in result.decode(video=0))==len(cut)*30
 count=sum(r['samples'] for r in q['local'].values())
 lines=['# Tòa B · Quầy thu ngân Westside Market','',
  '[Góc người dùng](user.jpg) · [Nhìn ngang](side.jpg) · [Mặt bằng](plan.jpg) · [Video ảnh đối chiếu](doi-chieu.mp4)','',
  'Khay cũ rộng 1,95 m đặt ngang bàn rộng 0,83 m. Xoay khay dọc bàn, thay phần màn hình trùng và căn mặt tiếp xúc của máy thu ngân. Kệ phụ nối vào đầu bàn, có vùng va chạm riêng. Căn lại năm cụm thùng gần kệ và cửa nhận hàng. Vị trí nhà, hai cửa và vỉa hè được giữ nguyên.','',
  f"Đã mở lại bản lưu, kiểm tra {len(poses)} góc cố định, {count} điểm trên {len(q['local'])} đường kiểm trong cửa hàng và {q['building_checks']} phép kiểm kiến trúc. Không ghi nhận tiếp xúc cản đường hay hụt sàn trên các đường lấy mẫu. Các phép kiểm dùng hình học và vùng va chạm đã biết, gồm cả các hộp xấp xỉ của một số mẫu có sẵn.",'',
  'Build release thành công. Không có lỗi trả về ở năm nhóm log Studio tại thời điểm kiểm tra. Video 18 giây ghép từ ảnh camera Studio. Đường viền xanh là chỉ báo trong editor. Chưa chạy Play 1 Client hoặc đo lại Cost.','',
  '| Góc máy | Kiểm tra |','| --- | --- |',*rows]
 (Q/'README.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
 (Q/'kiem-tra.json').write_text(json.dumps(dict(results=q,cameras=poses,checkout=read('till_fit'),release=True,errors=logs),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 print(len(poses),'pairs',count,'local samples, video verified')
if __name__=='__main__':run()

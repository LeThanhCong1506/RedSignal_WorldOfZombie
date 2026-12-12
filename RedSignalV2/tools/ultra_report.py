"""Export paired Studio captures and a standalone, offline photo index."""
import os,io,json,base64,math,zipfile,html
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from studio_v2 import read,D,ROOT
from ultra_views import poses,data
from media import board,face
from fractions import Fraction
import av
Q=ROOT/'QA/RedSignal_M1/Ultra'
Q.mkdir(parents=True,exist_ok=True)
featured=[
 ('evac','M06  /  Đại lộ sơ tán','Thay vạch mờ, đặt taxi và xe hỏng ngoài lối của đội.'),
 ('market','M09  /  Trước chợ','Hàng xe dừng bên phải. Giữa đường còn lối đi qua chợ.'),
 ('paving','M06  /  Vỉa hè và dốc sang đường','Mạch lát và bó vỉa mới. Vạch trắng dừng trước dải cảnh báo nổi.'),
 ('joint','M10  /  Mép phố','Nối mặt lát, chia viên bó vỉa và đặt song thu nước ở rãnh sát lề.'),
 ('curb','M01  /  Đầu lối rẽ','Bù khe hở 25 cm giữa đoạn lát và lối vào.'),
 ('service','M12  /  Ngõ sau tòa B','Đóng khe 12 cm và ngắt đường biên ở cửa ngõ M03.'),
 ('flare','V12  /  Hai bên công viên','Lượt sửa thứ hai. Vạch 7 m nằm giữa hai đường dẫn, tránh phần bãi cỏ cao.'),
 ('hedge','V12  /  Đầu vạch 80','Dời bụi cây khỏi khoảng đón sau dốc.'),
 ('bed2','Bồn phía đông  /  Mép chân','Hạ chân bồn tới dưới mặt đỡ 1 cm. Cao độ mặt trồng được giữ nguyên.'),
 ('lawnN','Công viên  /  Sát gốc cọ','Lấy đáy mesh thân cây hiển thị làm mốc. Gốc cắm vào mặt đỡ 1,5 cm.'),
 ('gate','M22  /  Ga phía đông','Xe dồn về rào chắn của nhà ga. Giữ khoảng quay ở lối vào.'),
 ('vanA','V17  /  Trước gara','Xe mở nắp máy ở đầu hàng. Hành lý bỏ lại nằm sát xe.'),
 ('V26','V26  /  Phố phía tây','Giữ mũi tên rẽ có sẵn, tách nét sơn và đặt lại vạch qua đường.'),
 ('east','M10  /  Dãy phố phía đông','Cụm xe giao hàng và ô tô hỏng ở đường nhánh.'),
 ('park','M12  /  Nhìn dọc công viên','Các xe nằm dọc một bên đường. Giữ đường tiếp cận tháp.'),
 ('queue','M33  /  Tuyến cứu hộ','Hoàn thiện vạch dẫn vào khu trạm và giữ làn xe cứu thương.')]
def link(n):
 return ('ultra_detail' if n in ('footW','footE','pole107','pole113') else 'ultra_pre')+'/'+n, ('ultra_saved' if (D/'ultra_saved'/(n+'.png')).exists() else 'ultra_post')+'/'+n
def card(n,title,sub,j):
 a,b=link(n)
 return board(title,sub,a,b,j,('TRƯỚC KHI SỬA ĐIỂM NÀY','SAU KHI SỬA'))
def highlights():
 f=av.open(str(Q/'doi-chieu.mp4'),'w')
 st=f.add_stream('libx264',rate=10)
 st.width=1600;st.height=720;st.pix_fmt='yuv420p';st.options={'crf':'18','preset':'veryfast','threads':'3'}
 for j,(n,t,sub) in enumerate(featured):
  im=card(n,t,sub,j+1)
  im.save(Q/(n+'.jpg'),quality=92,subsampling=0)
  buf=np.asarray(im)
  for q in range(30):
   for packet in st.encode(av.VideoFrame.from_ndarray(buf,format='rgb24')):f.mux(packet)
 for packet in st.encode():f.mux(packet)
 f.close()

def district():
 # Non-stitched panels retain each original perspective, including the editor grid and fog.
 w,h=576,366
 im=Image.new('RGB',(3*w+64,4*h+174),'#14222a')
 d=ImageDraw.Draw(im);d.text((25,22),'REDSIGNAL    /    12 GÓC NHÌN THẲNG XUỐNG QUẬN',font=face(33),fill='#f3eedd')
 d.text((26,77),'Bắc ở trên    •    Camera Studio cao 113 m    •    Các khung có phần chồng lấn',font=face(23,False),fill='#b7c9d1')
 for j in range(12):
  x=24+(j%3)*(w+8);y=130+(j//3)*(h+7)
  pic=Image.open(D/(link('grid'+str(j))[1]+'.png')).convert('RGB')
  im.paste(pic.resize((w,h),Image.Resampling.LANCZOS),(x,y))
  d.rectangle((x+8,y+8,x+51,y+38),fill='#14222a')
  d.text((x+17,y+9),'%02d'%(j+1),font=face(18),fill='#ffca7b')
 im.save(Q/'toan-quan.jpg',quality=93)

def archive():
 ar,r=data()
 info={n:[p,t] for n,p,t in poses()}
 assert len(info)==154
 pairs=[];photos={}
 for n in list(r)+[k for k in info if k not in r]:
  a,b=link(n)
  meta=[]
  for v in [a,b]:
   path=D/(v+'.png');pic=Image.open(path).convert('RGB')
   assert pic.size==(960,610),pic.size
   buf=io.BytesIO();pic.save(buf,'WEBP',quality=86,method=3)
   meta.append('data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode('ascii'))
  photos[n]=meta
  p,t=info[n];r0=r.get(n)
  note=(('Đông – tây' if r0.axis=='X' else 'Nam – bắc')+'   ·   '+str(round(r0.end-r0.start,1))+' m theo danh mục') if r0 else next((v[1] for v in featured if v[0]==n),'Góc kiểm tra bổ sung')
  pairs.append(dict(n=n,p=p,r=t,src=a,after=b,note=note))
 (Q/'goc-may.json').write_text(json.dumps(pairs,ensure_ascii=False,indent=1),encoding='utf-8')
 page=(Path(__file__).with_name('ultra_compare.html')).read_text(encoding='utf8')
 (Q/'so-sanh.html').write_text(page.replace('/*PHOTOS*/',json.dumps(photos,separators=(',',':'))).replace('/*POSES*/',json.dumps(pairs,ensure_ascii=False)),encoding='utf-8')
 out={'audit':read('ultra_checked'),'independent':read('ultra_independent'),'kerbs':read('ultra_kerbs'),'alley':read('ultra_access_stats'),'cars':read('ultra_vehicles'),'build_success':read('ultra_release_build')['success'],'error_counts':{cat:len(read('ultra_release_log_'+cat)) for cat in ['client','server','editor','resource','build']}}
 (Q/'phep-do.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf8')
 print('exported',len(pairs),len(r),'roads')
if __name__=='__main__':
 archive();district();highlights()

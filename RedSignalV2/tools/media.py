"""Build side-by-side evidence sheets from unmodified camera captures."""
from pathlib import Path
import json, math, zipfile,os
from PIL import Image, ImageDraw, ImageFont
from studio_v2 import D,read,ROOT
import numpy as np
Q=ROOT/'QA/RedSignal_M1/V2'
def face(size,b=True):
 return ImageFont.truetype(str(Path(os.getenv('WINDIR','C:/Windows'))/'Fonts'/('segoeuib.ttf' if b else 'segoeui.ttf')),size)
bg='#101b23';ivory='#f1f3ef';gold='#ffbd67';mint='#7ce7c3';grey='#b5c8cd'
def sample(img,name,pos,w,h):
 src=Image.open(D/(name+'.png')).convert('RGB')
 src.thumbnail((w,h),Image.Resampling.LANCZOS)
 x,y=pos;img.paste(src,(x+(w-src.width)//2,y+(h-src.height)//2))
def board(title,note,left,right,k,labels=('TRƯỚC','SAU')):
 im=Image.new('RGB',(1600,720),bg);d=ImageDraw.Draw(im)
 d.rectangle((32,34,44,78),fill='#f16651')
 d.text((62,26),'REDSIGNAL    /    '+title,font=face(36),fill=ivory)
 d.text((1566,42),'M1    •    V2      /      %02d'%k,font=face(21),anchor='ra',fill=grey)
 for j,(shot,tag) in enumerate(zip([left,right],labels)):
  x=32+j*776
  d.text((x,99),tag,font=face(22),fill=[gold,mint][j])
  sample(im,shot,(x,139),760,478)
 d.line((32,639,1568,639),fill='#38505b',width=1)
 d.text((32,656),note,font=face(23,False),fill=ivory)
 return im
def make():
 pages=[
 ('Đại lộ Meridian','Mặt đường nhìn về sảnh B. Hai nhà chờ nằm ngoài các làn xe, đèn chuyển vào mép giao lộ.','before/avenue','post/avenue','dai-lo'),
 ('Rescue Station 07','Cùng góc nhìn so với trạm. Hai khoang gara và ba vị trí sinh đã dời 38 m về nam.','before/A','final/moved_A','gara'),
 ('Gara   /   khu điều phối','Góc tương đối trong nhà. Các vòng xanh, loa và cờ là ký hiệu hiển thị của Studio.','before/Ain','after/moved_Ain','dieu-phoi'),
 ('Westside Market','Cùng góc nhìn so với cửa tiệm sau khi dời 31 m. Hai cột đỡ mái hiên đã dạt ra khỏi bảng cửa sổ.','before/market','survey/market','cho'),
 ('Westside   /   lối nhận hàng','Nhìn dọc lối giữa từ cửa chính. Kệ hàng chạy sát tường, cửa sau thông ra khu giao nhận.','before/marketIn','final/moved_marketIn','trong-cho'),
 ('Meridian Tower   /   cửa vào','Đội gặp lại trước sảnh. Biển hướng dẫn dẫn tới phòng bảo vệ, cầu dao và cửa cuốn.','before/B','final/B','sanh'),
 ('Phòng bảo vệ   /   tủ điện','Cùng vị trí trước tủ. Kiểm tra hình học và biển chỉ dẫn. Chưa kích hoạt trong client.','before/switch','survey/switch','cau-dao'),
 ('East Station   /   cửa ga','Cùng góc đường. Mở phần đế ga, giữ hàng đợi thẳng cửa, đóng lối vào sân ga.','before/station','after/station','ga'),
 ('East Station   /   sân ga','Ảnh kiểm tra qua MCP sau khi mở sảnh. Lối đến sân ga vẫn đóng.','final/ticketsE','after/concourseS','noi-that-ga',('QUẦY VÉ','PHÒNG CHỜ')),
 ('Tháp C   /   lối công viên','Cùng góc tiếp cận. Điều chỉnh ba cột đèn cạnh lối dạo để thấy biển ở chân tháp.','before/C','final/C','thap'),
 ('Tháp C   /   vành trên cao','Cùng góc từ phía nam. Sàn hình vành, khoảng trống trung tâm và bệ đáp dự kiến cho màn 2.','before/ring','final/ring','vanh'),
 ('Hướng nhìn từ sân đáp B','Cùng vị trí trên mái B. Tháp C qua các dãy phố, có khung kính và giàn đỡ quanh đỉnh.','before/helipad','final/helipad','tu-mai'),
 ('Giao thông công cộng','Hai phía của đại lộ. Nhà chờ thứ ba đặt trên M12 phía công viên.','final/busEast','final/busWest','nha-cho',('HƯỚNG BẮC','HƯỚNG NAM')),
 ('Sửa lỗi   /   mép dốc V17','Cùng góc kiểm tra trước và sau khi cho từng dải sơn bám theo độ dốc của mặt đường.','reload/V17eye','survey/V17eye','vach'),
 ('Sửa lỗi   /   bảng cửa tiệm','Góc kiểm lại sau khi dời hai cột che chữ trên kính.','reload/market','survey/market','cot-cho'),
 ('Sửa lỗi   /   xe cứu thương','Cùng góc tại sân điều xe. Thay biển hai bên thùng xe và cánh cửa cố định.','reload/car','survey/car','xe'),
 ('Sửa lỗi   /   hình chồng giữa đại lộ','Camera MCP tại cùng tọa độ. Mở lại scene đã lưu và đối chiếu vị trí các mesh.','after/avenue','post/avenue','loi-hien-thi'),
 ('Tháp C   /   nội thất và đỉnh','Sảnh tiếp đón ở chân tháp. Vành trên mái được kiểm hình học, chưa thử hạ cánh.','final/lobbyC','survey/towerAir','thap-c',('SẢNH C','VÀNH C'))]
 if (D/'post'/'B_N.png').exists():
  pages += [('Gara   /   mặt bên','Cùng góc từ phía đông. Dải kính, ô gió và nẹp chân tường của khoang xe.','faces/A_E','post/A_E','hong-gara'),
            ('Westside   /   tường phía đông','Bổ sung khung đứng, khe gió và máng thoát nước nhìn từ lối giao nhận.','faces/Market_E','post/Market_E','hong-cho'),
            ('Meridian   /   phía công viên','Dãy cửa sổ mặt sau dừng trước khoảng mở của buồng thang.','faces/B_N','post/B_N','lung-b')]
 if (D/'aligned'/'end72_1.png').exists():
  pages += [('V11   /   đầu vạch 71','Mối nối giữa hai mảng lát phía tây. Căn mép miếng vá theo dải cảnh báo nổi.','curb/end71_0','aligned/end71_0','v11-tay'),
            ('V11   /   đầu vạch 72','Mối nối giữa dốc và đoạn vỉa phía đông. Giữ dải trồng cây dọc chân nhà.','curb/end72_0','aligned/end72_0','v11-dong')]
  contact('V11   /   kiểm tra lại hai đầu vạch','v11-cao.jpg',[(str(k)+'  /  '+tag,p+'/end'+str(k)+'_1') for k in (71,72) for tag,p in [('Khe hở','curb'),('Miếng vá chồng lên dải vàng','patched'),('Đã hạ và căn chéo','aligned')]])
 import av
 from fractions import Fraction
 target=Q/'doi-chieu-editor.mp4';out=av.open(str(target),'w');v=out.add_stream('libx264',rate=10)
 v.width=1600;v.height=720;v.pix_fmt='yuv420p';v.options={'crf':'19','preset':'veryfast','threads':'3'}
 manifest=[]
 for i,row in enumerate(pages):
  t,n,l,r,f,*opt=row
  im=board(t,n,l,r,i+1,*opt)
  im.save(Q/(f+'.jpg'),quality=91,subsampling=0)
  manifest.append(dict(title=t,left=l,right=r,file=f+'.jpg',seconds=i*3))
  for j in range(30):
   fr=av.VideoFrame.from_image(im)
   fr.pts=i*30+j;fr.time_base=Fraction(1,10)
   for pkt in v.encode(fr):out.mux(pkt)
 for pkt in v.encode():out.mux(pkt)
 out.close()
 with av.open(str(target)) as video:
  count=sum(1 for x in video.decode(video=0))
  assert count==30*len(pages)
 print('frames',count,'duration',count/10)
 (Q/'comparisons.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
def contact(prefix,folder,images,columns=3):
 rows=math.ceil(len(images)/columns);out=Image.new('RGB',(columns*456+24,rows*318+76),bg);d=ImageDraw.Draw(out)
 d.text((21,14),'REDSIGNAL   /   '+prefix,font=face(27),fill=ivory)
 for i,(title,path) in enumerate(images):
  x=22+i%columns*456;y=66+i//columns*318
  d.text((x,y),title,font=face(18),fill=mint)
  sample(out,path,(x,y+32),434,273)
 out.save(Q/folder,quality=90)
if __name__=='__main__':
 make()
 contact('Mặt phố, hai bên, mặt sau và mái','bon-mat.jpg',[(n+'  /  '+label,('post/' if (D/'post'/(q+'_'+side+'.png')).exists() else 'faces/')+q+'_'+side) for q,n in [('A','Gara'),('Market','Chợ'),('B','Meridian'),('East','Nhà ga'),('C','Tháp C')] for side,label in zip(['N','E','S','W','roof'],['Bắc','Đông','Nam','Tây','Mái'])],5)
 contact('Trong nhà   /   camera editor','phong.jpg',[(n+'  /  '+v,'after/'+k+c) for k,n in [('garage','Trạm A'),('shop','Chợ'),('security','Phòng trực'),('hall','Sảnh B'),('concourse','Nhà ga'),('atrium','Sảnh C'),('landing','Chiếu nghỉ')] for c,v in zip('NESWU',['Bắc','Đông','Nam','Tây','Trần'])],5)
 contact('Đối chiếu sau khi mở lại bản lưu','tong-hop.jpg',[(n,'survey/'+k) for n,k in [('Lối đi bộ V17','V17eye'),('Biển chợ','market'),('Đại lộ','avenue'),('Cầu dao','switch'),('Nhà chờ','busEast'),('Chiếu nghỉ','landingPeek'),('Tháp qua công viên','spire'),('Xe cứu thương','car'),('Vành tháp','towerAir')]])

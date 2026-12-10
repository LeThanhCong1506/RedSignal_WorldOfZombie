"""Project route centre lines onto the north-up MCP survey."""
from media import Q,D,Image,ImageDraw,face,bg,ivory,mint,grey,gold
from routes import ROUTES,END,SHARED,distance
from math import tan,radians
def draw():
 view=Image.open(D/'survey/master.png').convert('RGB')
 w=1180
 page=Image.new('RGB',(1730,1320),bg);d=ImageDraw.Draw(page)
 d.rectangle((32,39,45,85),fill='#f16651')
 d.text((65,32),'REDSIGNAL   /   HAI TUYẾN QUA QUẬN TRUNG TÂM',font=face(41),fill=ivory)
 d.text((1690,48),'M1     /     ENVIRONMENT  V2',font=face(22),anchor='ra',fill=grey)
 page.paste(view.resize((w,w),Image.Resampling.LANCZOS),(32,111))
 def screen(x,z,h=.1):
  factor=w/(2*(456-h)*tan(radians(22.5)))
  return (round(32+w/2+x*factor),round(111+w/2-(z-10)*factor))
 def dot(x,y,t,r=21,c=ivory):
  d.ellipse((x-r,y-r,x+r,y+r),fill='#101b23',outline=c,width=3)
  d.text((x,y-2),t,font=face(23),anchor='mm',fill=c)
 blue='#59d9ed'
 for a,col in [(ROUTES['street'],gold),(ROUTES['market'],blue),(SHARED,ivory),(END,ivory)]:
  pp=[screen(*p) for p in a]
  d.line(pp,fill='#0b121b',width=12,joint='curve');d.line(pp,fill=col,width=6,joint='curve')
 for label,x,z,y in [('A',-44.8,-153.65,33.725),('B',-10,32,8.2),('C',14,84,33.5),('E',155,14,34.7)]:
  dot(*screen(x,z,y),label)
 for n,x,z,dx,dy,col in [('M',-20.9,-94.48,74,0,blue),('1',-35,-104.5,-81,12,ivory),('2',-19.4,6.35,-45,-41,ivory)]:
  u,v=screen(x,z)
  d.line((u,v,u+dx,v+dy),fill=col,width=3)
  d.ellipse((u-5,v-5,u+5,v+5),fill=col)
  dot(u+dx,v+dy,n,18,col)
 x=1256
 d.text((x,137),'Gara A → sảnh B',font=face(37),fill=ivory)
 for j,(name,value,col) in enumerate([('Qua Westside Market','220,0 m',blue),('Men đại lộ','235,4 m',gold),('Đi chung đầu và cuối','80,7 m',ivory)]):
  y=232+84*j
  d.line((x,y+2,x+53,y+2),fill=col,width=6)
  d.text((x+70,y),name,font=face(22,False),fill=ivory,anchor='lm')
  d.text((1696,y),value,font=face(25),fill=col,anchor='rm')
 d.line((x,462,1695,462),fill='#415761',width=2)
 for j,(label,title) in enumerate([('A','Rescue Station 07'),('1','Rẽ nhánh sau 42,8 m'),('M','Cửa chợ và lối giao hàng'),('2','Hội đội trước đại lộ'),('B','Meridian Tower · sân đáp'),('C','Tháp bên kia công viên'),('E','East Station · ga phía đông')]):
  y=526+74*j
  dot(x+20,y,label,19,blue if label=='M' else mint)
  d.text((x+65,y),title,font=face(25,False),anchor='lm',fill=ivory)
 d.line((x,1036,1695,1036),fill='#415761',width=2)
 for j,line in enumerate(['Bắc ở phía trên. Ảnh khảo sát MCP','tạm tắt sương để nhìn rõ mặt bằng.', '','Đường vẽ theo tim lối trên mặt đất.', 'Cự ly đo đến sảnh, chưa tính cầu','thang và quãng đi lên sân đáp.']):
  d.text((x,1070+34*j),line,font=face(22,False),fill=grey)
 page.save(Q/'hai-tuyen-v2.jpg',quality=94,subsampling=0)
 for src,n in [('blocks','goc-quan'),('master','toan-quan')]:
  Image.open(D/('survey/'+src+'.png')).convert('RGB').save(Q/(n+'.jpg'),quality=94,subsampling=0)
if __name__=='__main__':draw()

"""Street incident diagram. World metres, north at top. No scene image retouching."""
import math
from PIL import Image,ImageDraw
from media import bg,face,ivory,mint,gold,grey
from studio_v2 import ROOT,read
from outbreak_build import KEY
from routes import ROUTES
from ultra_views import data
from outbreak_ground import POSTS
Q=ROOT/'QA/RedSignal_M1/Outbreak54'
RED='#fb775c'
BLUE='#86c6ef'
INK='#273a42'
def draw():
 _,roads=data();g=read(KEY+'_layout')
 im=Image.new('RGB',(1780,1160),bg);d=ImageDraw.Draw(im)
 def text(x,y,s,h=23,c=ivory,b=True,anchor='lm'):
  d.text((x,y),s,font=face(h,b),anchor=anchor,fill=c)
 def car(p,c,scale):
  sn=math.sin(math.radians(c['yaw']));cs=math.cos(math.radians(c['yaw']))
  cx,cy=p(c['x'],c['z']);h=2.34 if c['kind']=='van' else 2.22
  def pt(u,v):return cx+scale*(cs*u+sn*v),cy-scale*(cs*v-sn*u)
  col=[None,BLUE,gold,RED][c['damage']]
  shape=[(-.82,-h),(.82,-h),(.97,-h+.44),(.97,h-.5),(.72,h),(-.72,h),(-.97,h-.5),(-.97,-h+.44)]
  d.polygon([pt(u,v) for u,v in shape],fill=col)
  if scale>5:
   d.polygon([pt(-.71,-1.2),pt(.71,-1.2),pt(.71,1.13),pt(-.71,1.13)],fill='#182a32')
   d.polygon([pt(-.59,-.83),pt(.59,-.83),pt(.59,.45),pt(-.59,.45)],fill=col)
   d.line([pt(-.64,h-.21),pt(.64,h-.21)],width=2,fill=ivory)
   if c['door']:d.line((pt(c['door']*.89,.91),pt(c['door']*1.62,.12)),fill=col,width=4)
 def p(x,z):return 539+2.62*x,620-(z-7)*2.62
 text(38,55,'REDSIGNAL   /   ĐƯỜNG SƠ TÁN',37)
 text(1038,58,'MÀN 1     •     BẮC  ↑',20,mint,True,'rm')
 d.rectangle((36,112,1042,1118),fill='#1e3038',outline='#40535b')
 for i in range(-175,176,25):
  d.line([p(i,-179),p(i,193)],'#263a43')
  d.line([p(-188,i),p(188,i)],'#263a43')
 for r in roads.values():
  d.line([p(*r.xz(t,r.center)) for t in [r.start,r.end]],'#455a64',width=round(2.62*r.width))
 for n,col in [('street',mint),('market','#d6b2ea')]:
  d.line([p(*pt) for pt in ROUTES[n]],col,width=4)
 for j,fleet in enumerate(g):
  for c in fleet:car(p,c,2.85)
  if j in (5,9):continue
  x,y=p(fleet[0]['x'],fleet[0]['z'])
  dc,dp={1:(-40,0),2:(9,-19),3:(-42,7),4:(-49,-10),6:(-40,1),7:(-38,5)}.get(j,(-8,-19))
  text(x+dc,y+dp,str(len(fleet))+' xe',16,ivory,True,'mm')
 for x,z,n in [(-55,-156,'Gara A'),(-7,-89,'Chợ'),(-15,32,'Meridian'),(149,34,'Ga Đông'),(11,84,'Tháp C')]:
  text(*p(x,z),n,18,grey,True,'mm')
 for j,tag in [(5,'01'),(9,'02')]:
  fleet=g[j];xs=[c['x'] for c in fleet];zs=[c['z'] for c in fleet]
  a,b=p(min(xs)-4,max(zs)+4);c,e=p(max(xs)+4,min(zs)-4)
  d.rounded_rectangle((a,b,c,e),7,outline=ivory,width=2)
  text(a-30,b+7,tag,19,ivory)
 text(1081,55,'48 xe   /   14 cụm',32)
 for i,(label,col) in enumerate([('Bỏ lại',BLUE),('Va chạm',gold),('Hư hại nặng',RED)]):
  x=1083+i*198
  d.rounded_rectangle((x,109,x+19,127),4,fill=col)
  text(x+30,118,label,21,grey)
 for ix,(idx,title,mid,note) in enumerate([
  (5,'01   /   Đại lộ Meridian',-22.8,'Bảy xe dồn hai bên tim đường. Còn khe giữa hai cụm.'),
  (9,'02   /   Trước ga Đông',124.3,'Sáu xe quay về chốt, một xe chắn chéo làn trong.')]):
  y=200+ix*399
  text(1081,y,title,28)
  d.rectangle((1081,y+37,1742,y+279),fill=INK)
  def pt(x,z):return (1411+(x-mid)*18,y+158-(z-roads[g[idx][0]['road']].center)*18)
  for dz in (-.16,.16):d.line([(1083,y+158+dz*18),(1740,y+158+dz*18)],'#a49556',2)
  for dz in (-3.26,3.26):
   for t in range(1087,1720,60):d.line([(t,y+158+dz*18),(t+21,y+158+dz*18)],'#62717a',2)
  for c in g[idx]:car(pt,c,18)
  for x,z,a,k in POSTS:
   u,v=pt(x,z)
   if not (1092<u<1730 and y+43<v<y+269):continue
   if isinstance(k,str):
    w=17*math.cos(math.radians(a));h=17*math.sin(math.radians(a))
    d.line((u-w,v-h,u+w,v+h),ivory,5)
   else:d.ellipse((u-3,v-3,u+3,v+3),fill='#ff9154')
  text(1082,y+318,note,21,grey,False)
 for j,(tag,col) in enumerate([('Tuyến đại lộ',mint),('Tuyến xuyên chợ','#d6b2ea')]):
  x=1083+310*j
  d.line((x,1019,x+35,1019),fill=col,width=4);text(x+46,1019,tag,21,ivory)
 text(1082,1074,'Sơ đồ vị trí và hướng xe theo scene đã lưu.',20,grey,False)
 text(1082,1105,'Chỉ hiển thị 48 xe chỉnh trong đợt này.',20,grey,False)
 Q.mkdir(exist_ok=True,parents=True)
 im.save(Q/'bo-tri-xe.png')
 return im
if __name__=='__main__':draw()

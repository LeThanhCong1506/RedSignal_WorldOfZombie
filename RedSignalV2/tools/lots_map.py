"""Label the eight new footprints on a plan derived from a Studio snapshot."""
from PIL import Image,ImageDraw
from media import face,bg,mint,gold,ivory,grey
from studio_v2 import read
from navigation import active_list,collect,v,rotation,QA
from routes import ROUTES
import gzip,json
def draw(scene):
 m=Image.new('RGB',(1600,1110),bg);d=ImageDraw.Draw(m)
 def text(x,y,s,h=22,c=ivory,b=False,anchor='lm'):
  d.text((x,y),s,fill=c,font=face(h,b),anchor=anchor)
 def pt(x,z):return (round(551+x*2.505),round(575-(z-6)*2.505))
 def rect(a,b,c,e,col,edge=None):d.rectangle([pt(a,e),pt(c,b)],col,outline=edge)
 rect(-196,-183,196,195,'#1f3039','#354954')
 text(60,52,'REDSIGNAL    /    08 LÔ XÂY THÊM',34,ivory,True)
 text(1039,52,'MÀN 1     •     BẮC  ↑',19,mint,True,'rm')
 for x in range(-180,181,30):
  d.line((pt(x,-180),pt(x,190)),fill='#263943',width=1)
  d.line((pt(-189,x),pt(189,x)),fill='#263943',width=1)
 with gzip.open(QA/'MoiNoiDuongVaVia/hinh-hoc-kiem-chung.json.gz') as file:arch=json.load(file)['surfaces']
 live=list(active_list(scene))
 boxes,_,_,planes,*_=collect(live,arch)
 rect(-94,128,94,149,'#284e46')
 rect(-15,58,35,86,'#284e46')
 for poly,q in planes:d.polygon([pt(*p) for p in poly],'#50616b')
 for i,n,k,p,r,s in boxes:
  x,y,z=p; w,h,l=abs(r)@s
  if y+h<.3 and max(w,l)>4 and min(w,l)<8 and ('Road' in n or 'avenue' in n.lower() or 'Carriageway' in n):
   rect(x-w,z-l,x+w,z+l,'#50616b')
  if h>1.8 and w>=2 and l>=2 and y-h<=6 and 'RS53' not in n:rect(x-w,z-l,x+w,z+l,'#659797','#81b6ad')
 homes=read('lots_homes')
 for e in live:
  if e['id'] in homes:
   b=homes[e['id']];r=rotation(e['rotation']);x,y,z=v(e['position'])+r@v(b['center']);w,h,l=abs(r)@v(b['extents'])
   rect(x-w,z-l,x+w,z+l,'#95b9ae')
  elif e['name'].endswith(' occupied floors'):
   x,y,z=v(e['position']);w,h,l=abs(rotation(e['rotation']))@v(e['scale'])/2
   rect(x-w,z-l,x+w,z+l,'#729e9f','#96c2b9')
 for k,r in ROUTES.items():
  if k in ('street','market'):d.line([pt(x,z) for x,z in r],fill='#97eff4' if k=='street' else '#eaa3dd',width=4)
 for x,z,n in [(-43,-151,'A'),(-21,-92,'B'),(-4,31,'M'),(14,84,'C'),(155,14,'G')]:
  a,b=pt(x,z)
  d.rounded_rectangle((a-14,b-13,a+14,b+13),4,fill='#173e4c',outline=ivory)
  text(a,b-1,n,18,ivory,True,'mm')
 text(*pt(161,-117),'GA HÀNG',13,grey,True,'mm')
 text(*pt(-35,139),'CÔNG VIÊN BỜ KÊNH',16,mint,True,'mm')
 text(*pt(-69,-115),'SÂN XE',13,grey,True,'mm')
 text(1090,111,'Các tòa mới',32,ivory,True)
 text(1090,160,'Số tầng tính cả tầng trệt',22,grey)
 sites=read('RS53Quarter_catalog')['sites']
 for j,row in enumerate(sites):
  x,z=row['center'];w=row['width']/2;l=row['depth']/2
  rect(x-w,z-l,x+w,z+l,gold,ivory)
  a,b=pt(x,z)
  text(a,b-1,str(j+1),19,bg,True,'mm')
  v0=221+j*61
  d.rounded_rectangle((1090,v0-15,1122,v0+16),5,fill=gold)
  text(1106,v0-1,str(j+1),20,bg,True,'mm')
  text(1140,v0,row['name'],24,ivory,True)
  text(1541,v0,str(row['storeys'])+' tầng',22,grey,False,'rm')
 d.line((1090,702,1541,702),fill='#415965',width=2)
 text(1090,749,'Mốc định hướng',26,ivory,True)
 for j,row in enumerate(['A    Gara cứu hộ','B    Chợ Westside','M   Sảnh, cầu thang và sân đáp','C    Tháp công viên','G    Ga Đông']):
  text(1090,795+41*j,row,21,mint)
 text(61,1080,'Sơ đồ dựng từ vị trí và vùng va chạm trong Studio. Hai tuyến đi bộ được tô màu. Một số chi tiết nền đã lược bớt.',20,grey)
 return m

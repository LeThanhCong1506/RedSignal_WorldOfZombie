"""Counter fit-out for Westside. Keep Studio's desk, terminal and the two original atlases."""
from geometry import Model,xyz
from studio_v2 import D,read,write,vec
from publish import eq
import interiors,marketinside,numpy as np
KEY='RS52Register'
RETAIL='D5M3sMLu'
FIT='Vvk3C4Vk'
DESK='Kv7HjsBw'
POS='qjs3p06U'
def settings(scene,bounds):
 by={e['id']:e for e in scene}
 desk=by[DESK]
 assert desk['itemId']==169 and xyz(desk,'rotation')==(0.,90.,0.)
 assert xyz(desk)==(-18.15,.2,-97.) and by[POS]['itemId']==157
 p=np.array(xyz(desk))
 b=bounds[DESK]
 y=p[1]+b['center']['y']+b['extents']['y']
 w=2*b['extents']['z'];l=2*b['extents']['x']
 assert .82<w<.84 and 3.2<l<3.21 and 1.16<y<1.17
 top=y+.024
 def root(i,floor,factor=1):
  return floor-(bounds[i]['center']['y']-bounds[i]['extents']['y'])*factor
 edits={POS:{'position':vec(p[0],root(POS,top),p[2])}}
 for i in ('yIhuzeoK','AfVDreUL','r43AZKe8','DfJ6DCt9','hPff2S6T'):
  e=by[i]
  assert e['itemId']==164 and eq(e['scale']['x'],e['scale']['z'])
  x,z=xyz(e)[::2]
  if i=='DfJ6DCt9': x,scale=-18.055,.76
  elif i=='hPff2S6T': scale=.62
  else: x,scale=-24.288,.656
  edits[i]=dict(position=vec(x,root(i,.20,scale/e['scale']['x']),z),scale=vec(scale,scale,scale))
 return edits,dict(x=float(p[0]),z=float(p[2]),width=w,length=l,desk_top=y,top=top)
def source(scene,name,key,i):
 by={e['id']:e for e in scene}
 old=by[i]
 assert not old['scripts'] and old['mesh']==read(key+'_lib')['meshes'][name]
 m=Model();m.signs=list(map(tuple,read(key+'_signs')))
 if i==RETAIL:interiors.build(m,scene)
 else:marketinside.build(m,read('inside_before'))
 g=m.groups[name]
 assert eq(old['colliders'],g['colliders'])
 assert eq(xyz(old)[2],g['pos']['z']+2)
 # Compare every position in the regenerated group with the staged FBX source
 # before replacing only the checkout area. Never read serialized Studio files.
 batch=(D/(key+'.obj')).read_text('ascii').split('o '+name+'\n')[1].split('\no ')[0]
 actual=np.array([[float(t) for t in line.split()[1:]] for line in batch.splitlines() if line.startswith('v ')])*[-.01,.01,.01]
 assert np.max(abs(np.concatenate([v for v,_,_ in m.faces[name]])-actual))<1.e-6
 return m.faces[name],old
def counter(m,data):
 # Axis u goes along the desk (+Z), v across it (+X). The customer stands at -X.
 x,z,w,l,y,top=[data[k] for k in ['x','z','width','length','desk_top','top']]
 b=m.box
 def block(v,h,u,width,ht,length,key):
  b((x+v,h,z+u),(width,ht,length),key)
 block(0,top-.013,0,w,.026,l,'wood')
 block(-w/2+.004,top-.015,0,.012,.028,l,'chrome')
 # Three fixed zones: customer-facing display, register, scanning surface.
 block(-.127,top+.02,-.975,.444,.04,1.058,'dark')
 block(.085,top+.103,-.975,.024,.128,1.058,'trim')
 for u in (-1.494,-.456):block(-.13,top+.072,u,.437,.064,.020,'metal')
 block(-.34,top+.063,-.975,.018,.046,1.02,'green')
 pack=[]
 for j,key in enumerate(['red','amber','green','blue','yellow']):
  u=-1.365+.195*j
  height=[.217,.196,.246,.234,.206][j]
  base=top+.04
  block(-.131,base+height/2,u,.184,height,.155,key)
  block(-.131,base+height+.004,u,.187,.008,.161,'ivory')
  block(-.131,base+height+.009,u+.007,.154,.002,.1,key)
  block(-.225,base+height*.585,u,.005,.074,.136,'ivory')
  block(-.228,base+height*.59,u,.002,.022,.086,key)
  block(-.351,top+.061,u,.006,.032,.108,'stone')
  pack.append([round(x-.131,4),base,round(z+u,4),height])
 # The actual monitor is the single Studio terminal. Put its keyboard on the
 # staff side and a small card reader on the other side without intersecting it.
 block(.241,top+.012,.014,.201,.024,.434,'rubber')
 for i in range(4):
  for j in range(9):
   block(.176+.043*i,top+.027,-.165+j*.044,.032,.007,.034,'metal' if j!=8 else ('red' if i==0 else 'trim'))
 block(-.262,top+.014,.01,.194,.028,.266,'metal')
 block(-.262,top+.052,.01,.179,.048,.24,'dark')
 block(-.23,top+.078,.01,.082,.006,.186,'glass')
 for i in range(3): block(-.309,top+.079,-.043+.053*i,.034,.009,.039,('red','amber','green')[i])
 block(0,top+.005,.961,.693,.01,.937,'rubber')
 for u in (.508,1.414): block(0,top+.012,u,.694,.013,.015,'chrome')
 # An independent end rack attaches to the desk at the exact north return.
 u0=l/2
 block(0,.259,u0+.283,.751,.118,.526,'dark')
 block(0,(top+.318-.04)/2,u0+.100,.794,top-.318-.04,.200,'wood')
 for side in (-1,1):
  block(side*.385,(top+.318-.04)/2,u0+.291,.024,top-.318-.04,.58,'metal')
 for row in range(3):
  h=.336+row*.267
  block(0,h,u0+.394,.746,.036,.388,'stone')
  block(0,h+.018,u0+.582,.746,.072,.025,'green')
  for j in range(5):
   if j+row==2:continue
   v=(j-2)*.145
   block(v,h+.118,u0+.457,.124,.200,.106,('amber','red','ivory','blue','green')[(j+row)%5])
   block(v,h+.138,u0+.513,.101,.046,.007,'ivory' if j+row!=4 else 'blue')
   block(v,h+.028,u0+.596,.077,.026,.006,'yellow')
 block(0,top-.020,u0+.303,w,.040,.606,'metal')
 block(-.192,top+.02,u0+.297,.282,.04,.303,'black')
 block(-.192,top+.044,u0+.297,.231,.009,.24,'glass')
 block(-.192,top+.05,u0+.297,.165,.004,.022,'red')
 block(.175,top+.074,u0+.395,.241,.148,.265,'dark')
 block(.175,top+.093,u0+.53,.178,.024,.012,'black')
 # A folded receipt clears the edge of the worktop, including its back face.
 for side in (-1,1):
  m.quad([(x+v,top+h,z+u0+u) for v,h,u in [(.104,.097,.535),(.246,.097,.535),(.246,.023,.621),(.104,.023,.621)]],'ivory',(0,side,0))
 block(.175,top-.071,u0+.621,.142,.19,.007,'ivory')
 for j in range(5):block(.175,top-.019-j*.026,u0+.626,.101,.007,.004,'dark')
 m.collision((x,(top+.20)/2,z+u0+.303),(w,top-.20,.606))
 return dict(**data,packets=pack,rack_start=z+u0,rack_end=z+u0+.606)
def build():
 scene=read('till_before');edits,data=settings(scene,read('till_bounds'))
 m=Model()
 # Both packed atlases share the same UV grid. Preserve each entity's material.
 m.signs=list(map(tuple,read('RS43InteriorTrim_signs')))
 mapping={}
 for i,name,key,target,first,last in [(RETAIL,'M_Retail','RS35District','Retail52',288,366),(FIT,'MarketFit','RS43InteriorTrim','Fixtures52',1245,1576)]:
  faces,e=source(scene,name,key,i)
  m.group(target,xyz(e))
  mapping[i]=target
  block=np.concatenate([q for q,t,n in faces[first:last]])+m.p
  assert block[:,0].min()>-19.09 and block[:,0].max()<-17.1 and block[:,2].min()>-98 and block[:,2].max()<-95.35 and block[:,1].max()<1.6
  for index,(q,t,n) in enumerate(faces):
   if first<=index<last:continue
   if i==RETAIL and (1638<=index<1662 or 1710<=index<1734):q=q+[0,-.0255,0]
   m.faces[target].append((q,t,n))
  if i==RETAIL:
   # Keep the existing physical envelope at the rear stock cabinet.
   m.groups[target]['colliders']=next(q for q in read(key) if q['name']==name)['colliders']
   for at in (-87.96,-86.86,-85.76):m.box((-17.03,.215,at),(.957,.030,.894),'dark')
   write('till_fit',counter(m,data))
  else:
   m.box((-25.269,1.506,-93.15),(.052,2.612,11.77),'wood')
   m.box((-16.826,2.238,-91.465),(1.04,.014,3.99),'trim')
 m.save(KEY)
 assert (D/(KEY+'.png')).read_bytes()==(D/'RS43InteriorTrim.png').read_bytes()
 (D/(KEY+'.png')).replace(D/(KEY+'_reference.png'))
 write(KEY+'_edits',edits);write(KEY+'_mapping',mapping)
 print('counter layout',read('till_fit'))
if __name__=='__main__':build()

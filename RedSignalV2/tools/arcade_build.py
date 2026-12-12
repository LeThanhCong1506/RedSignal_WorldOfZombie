"""Move the pictured Corner Market 2 m north and extend the rescue plaza to V15."""
import numpy as np
import math,filecmp
from studio_v2 import read,write,D,vec
from geometry import Model,xyz
from publish import eq,props
from navigation import active_list
import relocate
KEY='RS51Arcade'
DZ=2.0
MIX='OaA8kosZ'
BASE='Kgnb1ngg'
def plan(scene):
 by={e['id']:e for e in scene}
 assert by['GBkXtCOA']['name']=='Shop terrazzo floor' and abs(xyz(by['GBkXtCOA'])[2]+94.483)<.01
 assert eq(by[MIX],props(read('RS49Junction')[1],read('RS49Junction_lib')))
 assert by[BASE]['name']=='Market delivery apron' and by[BASE]['visible']
 edits={}
 for e in active_list(scene):
  if not e.get('position'):continue
  x,y,z=xyz(e)
  if not (-31<x<-11 and -106<z<-82) or e['id']==BASE:continue
  assert not e.get('scripts') and e['entityType'] in ('MeshEntity','PresetItem')
  parent=by[e['parentId']]
  assert eq(parent.get('position',vec(0,0,0)),vec(0,0,0))
  # The wet marks and loose metal bars were above the pavement.
  if e['name'].startswith('Receiving drain grate'):y=.205
  if e['id']=='H1d4SMdG':y=.188
  if e['id']=='wjbTNMfP':y=.191
  if e['id']=='PfYgbsA6':
   # Keep the refuse container at the receiving end on the wide east side.
   assert e['itemId']==35
   x=-15.10
  edits[e['id']]=dict(position=vec(x,y,z+DZ))
 assert len(edits)==110 and set(('ddOS7rEH','Vvk3C4Vk','QK7wdlqH','D4nvqasl','Xh5ibR48','hSstX6Py','GBkXtCOA'))<=set(edits)
 assert 'eTqAEatv' not in edits and not any(e.get('parentId') in edits for e in scene)
 # Reuse the entire apron collider without leaving a duplicate face underneath.
 edits[BASE]={'visible':False}
 return edits

def shared(m,scene):
 src=Model()
 src.signs=list(map(tuple,read('RS35District_signs')))
 relocate.build(src,scene)
 src.group('Move02',(-22,3,-75))
 m.group('Market51',src.p.tolist())
 m.signs=src.signs
 m.groups[m.k]['colliders']=src.groups['Move02']['colliders']
 assert eq(next(e for e in scene if e['id']==MIX)['colliders'],m.groups[m.k]['colliders'])
 n=0;raw=[]
 for pts,t,norms in src.faces['Move02']:
  z=pts[:,2]+src.p[2]
  if t=='white' and max(z)<-120:continue
  raw.extend(pts.tolist())
  if max(z)<-85:
   assert t in ('stone','sign19')
   pts=pts+[0,0,DZ];n+=1
  m.faces[m.k].append((pts,t,norms))
 assert n==19 and len(raw)==2268
 # If available compare all the source vertices with the exact staging export.
 path=D/'RS49Junction.obj'
 if path.is_file():
  chunk=path.read_text(encoding='ascii').split('o A49Move02\n')[1].split('\no ')[0]
  xyzs=np.array([[float(q) for q in line.split()[1:]] for line in chunk.splitlines() if line.startswith('v ')])
  assert np.max(np.abs(xyzs*[-.01,.01,.01]-raw))<1.e-6

def pavement(m):
 m.group('Promenade51',(-21,0,-98))
 def y(x):return .182-.0395*max(0,min(1,(x+9.06)/1.67))
 def flat(x0,x1,z0,z1,mat,d=0):
  assert x1>x0 and z1>z0
  m.quad([(x,y(x)+d,z) for x,z in [(x0,z0),(x0,z1),(x1,z1),(x1,z0)]],mat,[0,1,0])
 def slab(x0,x1,z0,z1,h):
  m.collision(((x0+x1)/2,(h-.024)/2,(z0+z1)/2),(x1-x0,h+.024,z1-z0))
 def edge(x0,x1,z0,z1,n):
  m.quad([(x0,y(x0),z0),(x1,y(x1),z1),(x1,-.024,z1),(x0,-.024,z0)],'concrete',n)
 # Existing .18 m loading apron goes all the way to X -15. The north strip
 # preserves the two delivery bays and leaves the rear door on its original axis.
 flat(-29.52,-28.6,-95,-83.06,'concrete')
 flat(-28.6,-18.83,-106.90,-95,'concrete')
 flat(-28.6,-18.83,-95,-83.06,'concrete')
 flat(-18.83,-9.06,-106.90,-95,'concrete')
 flat(-18.83,-9.06,-95,-83.06,'concrete')
 flat(-32.4,-20.73,-108.60,-106.90,'concrete')
 flat(-20.73,-9.06,-108.60,-106.90,'concrete')
 # Close the 60 mm seam to the M09 landing without overlapping its top faces.
 flat(-39,-9.06,-83.06,-83,'stone')
 slab(-39,-9.06,-83.06,-83,.18)
 slab(-15,-9.06,-106.90,-83.06,.182)
 slab(-32.4,-9.06,-108.60,-106.9,.182)
 for a,b in [(-9.06,-7.39),(-7.39,-7.06)]:
  for lo,hi in [(-108.60,-95),(-95,-83)]:flat(a,b,lo,hi,'concrete')
 # Graded transition. The V15 ramp, warning pad and zebra remain Studio originals.
 for a,b in zip(np.linspace(-9.06,-7.39,6)[:-1],np.linspace(-9.06,-7.39,6)[1:]):
  slab(a,b,-108.60,-83,y((a+b)/2))
 slab(-7.39,-7.06,-108.60,-83,.1425)
 for a,b in [(-32.4,-9.06),(-9.06,-7.39),(-7.39,-7.06)]:edge(a,b,-108.6,-108.6,[0,0,-1])
 edge(-29.52,-29.52,-95,-83.06,[-1,0,0])
 edge(-7.06,-7.06,-108.6,-83,[1,0,0])
 # Continue the seven rows from the sign plaza. Skirt the building at the shop threshold.
 def joint(a,b,z):flat(a,b,z-.011,z+.011,'trim',.005)
 for j in range(-1,14):
  z=-106.896+(11.884/7)*(j+1)
  if z<-100.02 or z>-84.915:
   joint(-28.60 if j!=-1 else -32.4,-9.06,z)
  else:
   joint(-29.52 if z>-95 else -28.6,-26.08,z)
   joint(-16.06,-9.06,z)
  joint(-9.06,-7.39,z)
 for x in np.linspace(-28.6,-9.06,13):
  for lo,hi in ([(-108.60,-100.02),(-84.915,-83.06)] if -26.13<x<-16.04 else [(-108.60,-83.06)]):
   flat(x-.011,x+.011,lo,hi,'trim',.005)
 for x in (-30.4,-32.38):flat(x-.011,x+.011,-108.59,-106.9,'trim',.005)
 flat(-29.514,-29.418,-94.995,-83.069,'stone',.004)
 # Inset channel drains near the street edge, clear of the active landing.
 for z in [-105.94,-100.75,-89.96,-85.2]:
  flat(-9.57,-9.265,z-.524,z+.524,'metal',.007)
  flat(-9.53,-9.305,z-.475,z+.475,'dark',.01)
  for n in range(11):
   zz=z+(n-5)*.087
   flat(-9.54,-9.295,zz-.013,zz+.013,'chrome',.013)
 # Continue the amber direction line to the doorway. Use a different stone
 # strip toward the public V15 crossing so the quest still turns into the shop.
 for x in (-27.71,-25.88,-24.05,-22.22):
  flat(x-.60,x+.60,-104.554,-104.446,'amber',.012)
 flat(-21.10,-20.70,-104.70,-104.30,'amber',.013)
 for z in [-103.35,-101.94]:flat(-20.96,-20.84,z-.45,z+.45,'amber',.012)
 for s in (-1,1):m.box((-20.9+s*.209,.196,-100.99),(.088,.011,.571),'amber',-s*49)
 for x0,x1 in [(-20.32,-16.07),(-16.07,-9.06),(-9.06,-7.39)]:
  def line(x):return -103.35-1.15*min(1,max(0,(-16.07-x)/4.25))
  m.quad([(x,y(x)+.008,line(x)+r) for x,r in [(x0,-.047),(x0,.047),(x1,.047),(x1,-.047)]],'stone',[0,1,0])
 # Bind the two threshold slabs to the actual door centres, avoiding the indoor mat.
 for x in [-22.17,-21.325,-20.48,-19.635]:
  flat(x-.41,x+.41,-100.55,-100.02,'stone',.008)

def build():
 scene=read('arcade_before')
 edits=plan(scene)
 m=Model()
 shared(m,scene);pavement(m)
 m.save(KEY)
 assert filecmp.cmp(D/(KEY+'.png'),D/'RS35District.png',shallow=False)
 (D/(KEY+'.png')).replace(D/(KEY+'_reference.png'))
 write(KEY+'_edits',edits)
 if not (D/(KEY+'_lib.json')).exists():write(KEY+'_lib',{'material':read('RS35District_lib')['material']})
if __name__=='__main__':build()

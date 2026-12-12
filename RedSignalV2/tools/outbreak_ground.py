"""Batched road debris and wheel traces. Ground every small cluster on its own slab."""
from collections import Counter, defaultdict
from math import sin,cos,tau,radians
import random
import numpy as np
from apron_qa import setup, floors
from geometry import orient
from ultra_views import data
from ultra_traffic import _reservations
from outbreak_layout import physical
from outbreak_props import Frame,barrier,cone

UP=(0,1,0)
PAPER=['ticket','notice','letter','news','news','letter','dust','board']
# High contrast control points at both traffic jams, separated from the mission paths.
POSTS=[
 (-17.28,9.74,112,'REROUTE'),(-16.21,8.95,5,0),(-17.59,11.38,108,1),
 (-31.83,16.82,78,1),(-26.8,13.36,-6,0),
 (136.96,11.77,253,'NO ENTRY'),(136.80,13.56,136,1),(137.24,10.25,-4,0),
 (-58.81,-135.61,15,1),(-62.86,-138.21,90,0),
 (-43.16,-89.48,137,1),(-43.02,-90.73,16,0),
 (-45.56,-20.25,191,'DIVERT'),(-44.51,-19.49,61,1),
 (-29.02,-80.27,26,1),(-24.30,-78.90,79,0)]
# Individual focal points retain their own palette and a partially windblown tail.
TRAILS=[(-46.9,-141.05,67,'letter'),(-24.4,-102.54,141,'news'),
 (-37.1,-66.8,-69,'board'),(-3.1,22.25,208,'notice'),(146.9,13.68,-95,'ticket'),
 (-74.02,4.5,56,'news'),(-44.1,-102.2,35,'notice'),(-42.9,-10.65,198,'news'),
 (-21.65,13.9,101,'notice'),(-17.59,10.1,-42,'ticket'),(-27.38,15.5,-111,'letter'),
 (131.6,14.2,268,'ticket'),(119.75,11.9,249,'news'),(-55.8,-136.9,252,'letter'),
 (-36.05,-77.3,-76,'news'),(-44.7,-61.1,-31,'notice'),(-44.71,-94,194,'ticket')]

def build(m,scene,groups):
 rng=random.Random(542721);uni=rng.uniform;pick=rng.choice
 candidates=[];rs=data()[1]
 def add(x,z,w,l,yaw,kind,key,road=None,height=None):
  candidates.append((x,z,w,l,yaw,kind,key,road,height))
 def scrap(x,z,r,road=None,paper=True,hue=None):
  t=uni(0,tau);x+=r*sin(t);z+=r*cos(t);w=uni(.085,.236) if paper else uni(.032,.146)
  add(x,z,w,w*uni(1.18,1.64),uni(0,360),'leaf' if paper else 'stone',
      hue or (pick(PAPER) if paper else pick(['chip','char','dust','rust','stone'])),road)
 for x,z,yaw,key in TRAILS:
  a=radians(yaw)
  for n in range(34):
   t=uni(0,1)**2*4.45
   scrap(x+t*sin(a),z+t*cos(a),uni(0,.57+t*.29),None,n%4!=0,key if n%5==0 else None)
 for k,r in rs.items():
  if r.width<3:continue
  for _ in range(1+int((r.end-r.start)/61)):
   t=uni(r.start+2.1,r.end-2.1)
   d=r.center+pick([-1,1])*(r.width/2-uni(.32,1.16))
   x,z=r.xz(t,d);a=90 if r.axis=='X' else 0
   add(x,z,uni(.41,1.12),uni(.78,2.74),a+uni(-12,12),'film',pick(['slick','cinder','cinder']),k)
   for j in range(rng.randint(6,17)):
    dx,dz=r.xz(rng.gauss(0,1.16),rng.gauss(0,.29))
    scrap(x+dx,z+dz,.11,k,j%3==0)
 for j,c in enumerate(sum(groups,[])):
  x,z,h=c['x'],c['z'],c['y'];yaw=c['yaw'];rot=orient(yaw)
  def at(a,b):
   dx,_,dz=rot@[a,0,b];return x+dx,z+dz
  def place(a,b,w,l,ang,mode,col):
   add(*at(a,b),w,l,yaw+ang,mode,col,c['road'],h)
  place(0,0,1.81,4.06,0,'shade','black')
  if c['damage']>=2:
   corner=-1 if (j*37+c['variant'])%5<2 else 1
   end=-1 if (j%5 in (1,3) and c['variant']!=2) else 1
   place(.35*corner,1.93*end,uni(1.26,2.42),uni(1.93,3.06),uni(-41,41),'film','slick')
   if c['damage']==3:place(.13,-.44,2.9,4.6,-6,'film','cinder')
   for i in range(26):
    a=corner*uni(.38,1.72);b=end*uni(1.86,3.36);w=uni(.024,.159)
    place(a,b,w,w*uni(.85,2.2),uni(-120,88),'shard',pick(['char','trim','shard','shard','glasslit','rust','metal']))
   place(.91*corner,2.58*end,.085,.53,52,'trim','dirtyMetal')
   bend=uni(-.63,.63);span=uni(.54,.92)
   for t in range(rng.randrange(3,8)):
    for s in (-1,1):
     if t>2 and rng.random()<.15:continue
     place(.79*s+bend*(t/6)**2,-1.54-t*span,.146,span*.98,
           -bend*t*3.7,'track','rub' if t<4 else 'cinder')
  if c['door'] or j%4==1:
   sign=c['door'] or -1
   for i in range(rng.randint(9,24)):
    scrap(*at(sign*1.31,.38),uni(.1,1.92),c['road'],i%3!=2)
   if c['door'] and j%3==0:
    place(sign*1.27,-.51,.36,.47,34,'file','board')
 for x,z,yaw,label in POSTS:
  w,l=(2.02,.79) if isinstance(label,str) else (1.54,.49) if label else (.415,.415)
  add(x,z,w,l,yaw,'post',label)

 # Batch nine samples per element and reject creases, curbs, crossings and missing floor.
 positions=np.array([c[:2] for c in candidates])
 widths,lengths,angle=np.array([c[2:5] for c in candidates]).T
 ang=np.radians(angle)
 u=np.c_[np.cos(ang),-np.sin(ang)]*widths[:,None]*.5
 v=np.c_[np.sin(ang),np.cos(ang)]*lengths[:,None]*.5
 loc=np.stack([positions+i*u+j*v for i in (-1,0,1) for j in (-1,0,1)],1)
 hmap=floors(setup(physical(scene)),loc.reshape(-1,2)).reshape(-1,9)
 mask=np.all(np.isfinite(hmap),axis=1)&(np.min(hmap,1)>.019)&(np.ptp(np.where(np.isfinite(hmap),hmap,0),axis=1)<.004)
 for k,c,half in _reservations(rs):
  mask &= np.any(np.abs(positions-c)>half+abs(u)+abs(v),axis=1)
 counts=Counter();names=set();zones=defaultdict(list);dropped=[]
 for (x,z,w,l,yaw,kind,key,road,h),valid,row in zip(candidates,mask,hmap):
  if not valid or h is not None and abs(h-row[4])>.0025:
   if kind=='post':dropped.append([x,z,key])
   continue
  iy,iz=int((x+200)//100),int((z+200)//100)
  if kind=='post':iy,iz=(4 if x<80 else 5),4
  zones[iy,iz].append((x,z,float(row[4]),w,l,yaw,kind,key))
  if road:names.add(road)
  counts[kind]+=1
 for (i,j),items in sorted(zones.items()):
  m.group('Cordon54'+str(i) if i>=4 else f'Gutter54{i}{j}',(round(np.mean([q[0] for q in items]),1),0,round(np.mean([q[1] for q in items]),1)))
  for x,z,y,w,l,yaw,kind,key in items:
   f=Frame(m,(x,y,z),yaw)
   def p(a,b,h):return f.p(a*w,h,b*l)
   if kind=='post':
    if isinstance(key,str):barrier(f,key,1.94,'navy')
    else:cone(f,bool(key))
   elif kind in ('track','leaf'):
    h=uni(.006,.0075) if kind=='track' else uni(.011,.018)
    flap=0 if kind=='track' else uni(.003,.043)
    m.quad([p(-.5,-.5,h),p(.5,-.5,h),p(.5,.5,h+flap),p(-.5,.5,h)],key,UP)
   elif kind in ('film','shade'):
    tone=.003 if kind=='shade' else uni(.0037,.0054)
    cnt=10 if kind=='shade' else 18
    ring=[]
    for j0 in range(cnt):
     a=tau*j0/cnt
     r=.5 if kind=='shade' else uni(.306,.495)
     ring.append(p(r*sin(a),r*cos(a),tone))
    for j0,q in enumerate(ring):m.quad([p(0,0,tone),q,ring[j0-1]],key,UP)
    if key=='slick':
     for _ in range(6):
      a,b=uni(-.21,.21),uni(-.25,.25)
      m.quad([p(a-.06,b,tone+.001),p(a+.088,b,tone+.001),p(a+.015,b+.012,tone+.001)],pick(['slip','asphalt']),UP)
   elif kind=='stone':
    a,b,c,d=p(-.5,-.45,.002),p(.47,-.34,.002),p(.14,.5,.002),p(-.054,.034,w*.473)
    for q in ([a,b,d],[b,c,d],[c,a,d]):m.quad(q,key,UP)
   elif kind=='shard':
    m.quad([p(-.45,-.4,.011),p(.5,-.47,.01),p(.16,.49,.019)],key,UP)
   elif kind=='trim':
    f.box((0,.031,0),(w,.062,l),key)
    f.box((.008,.053,.028),(.035,.032,l*.87),'char')
   elif kind=='file':
    f.box((0,.019,0),(w,.038,l),key)
    m.quad([p(a,b,.039) for a,b in ((-.36,-.36),(.32,-.42),(.4,.31),(-.31,.38))],'letter',UP)
 print('street detail',dict(counts),'roads',len(names),'skipped posts',dropped)
 return dict(accepted=dict(counts),roads=sorted(names),floor_samples=int(hmap.size),skipped_posts=dropped)

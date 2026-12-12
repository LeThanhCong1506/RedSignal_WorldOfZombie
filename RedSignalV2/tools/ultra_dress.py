"""Batch evacuation vehicles with wear, dropped baggage and local debris."""
from geometry import Model,orient
from studio_v2 import read,write,D
from ultra_traffic import layout,audit,QUEUES
from ultra_cars import car
import math,random,numpy as np

def finish(m,row,j,cluster):
 x,y,z=row['x'],row['y'],row['z']
 yaw=row['yaw'];root=np.array([x,y,z]);rot=orient(yaw)
 def world(dx,h,dz):return root+rot@[dx,h,dz]
 rng=random.Random(72965+int(135*x+z*316))
 def flat(cx,cz,w,d,angle,h,key):
  r=orient(angle)
  m.quad([world(cx,h,cz)+r@[a*w*.5,0,b*d*.5] for a,b in [(-1,-1),(-1,1),(1,1),(1,-1)]],key,(0,1,0))
 # Small underside occlusion, chamfered into corners. No broad black rectangles on the road.
 for s in (-1,1):
  m.quad([world(0,.004,-2.14),world(.70*s,.004,-2),world(.946*s,.004,-1.67),world(.946*s,.004,1.70)],'black',(0,1,0))
  m.quad([world(0,.004,-2.14),world(.946*s,.004,1.70),world(.71*s,.004,2.024),world(0,.004,2.14)],'black',(0,1,0))
  if row['variant'] in (1,3):
   for z0,z1 in [(-2.32,-1.57),(-1.52,-.98)]:
    flat(s*.79,(z0+z1)/2,.095,z1-z0,yaw,.007,'rubber')
 # Rust freckles and chipped lower skirts. Stay within the door panels.
 for side in [-1,1]:
  limit=.92 if row['kind']=='van' else .883
  for k in range(4+2*row['variant']):
   a=rng.uniform(-.79,.7);w=rng.uniform(.03,.18)
   b=rng.uniform(.308,.50);h=rng.uniform(.015,.053)
   m.quad([world(side*(limit+.009),u,t) for u,t in [(b,a),(b+h,a+.23*w),(b+h*.55,a+w),(b-.008,a+w*.55)]],rng.choice(['wood','asphalt','trim']),rot@[side,0,0])
 # Objects at the boot end, inside the validated tyre footprint whenever adjacent to a curb.
 if j==0 or row['variant']==3:
  for k in range(12):
   dx=rng.uniform(-.9,.9);dz=rng.uniform(-2.34,-1.82)
   if k%3==0: dz=rng.uniform(-.86,.86);dx=(-1 if k%2 else 1)*.993
   w=rng.uniform(.06,.15)
   flat(dx,dz,w,w*1.36,yaw+rng.uniform(-71,71),.016+k*.00027,rng.choice(['stone','ivory','wood','asphalt','dark']))
 # Lost case alongside a stopped queue. Stay on the inward side of the road
 # and use a measured flat patch. No collision on small, walk-over debris.
 if j==0:
  return world(-1.45,0,-.6)
 return None

def luggage(m,p,angle,j):
 r=orient(angle)
 def box(key,u,v,w,dx,dy,dz):m.box(p+r@[u,v,w],(dx,dy,dz),key,angle)
 col=('blue','red','wood','trim','amber')[j%5]
 box('black',0,.037,0,.54,.064,.375)
 box(col,0,.129,0,.578,.17,.392)
 box('rubber',0,.177,0,.584,.018,.4)
 for a in (-.163,.163):
  box('dark',a,.143,0,.038,.156,.406)
  box('chrome',a,.227,.069,.048,.017,.051)
 for a in (-.078,.078):box('metal',a,.117,-.214,.019,.029,.044)
 box('rubber',0,.117,-.237,.168,.04,.026)
 box('ivory',.06,.216,.058,.107,.006,.087)

def build():
 from navigation import QA,active_list,collect
 from apron_qa import floors
 from ultra_views import data
 scene=read('ultra_plant_done')
 ar,roads=data()
 boxes,_,presets,planes,*_=collect(list(active_list(scene)),ar['surfaces'])
 m=Model();stats=audit(scene);cars=layout(scene);idx=0;cases=[]
 for c,(road,queue) in enumerate(QUEUES):
  r=roads[road];g=cars[idx]
  m.group('Queue%02d'%c,(g['x'],0,g['z']))
  for j in range(len(queue)):
   row=cars[idx];idx+=1
   car(m,**{k:v for k,v in row.items() if k!='road'})
   p=finish(m,row,j,c)
   if p is not None:
    x,y,z=p
    pts=np.array([(x+dx,z+dz) for dx in (-.37,0,.37) for dz in (-.37,0,.37)])
    lev=floors((boxes,presets,planes),pts)
    if isinstance(lev,tuple):lev=lev[0]
    if max(abs(lev-y))<.002:
     luggage(m,p,row['yaw']+17*c,c)
     cases.append(p.tolist())
 assert idx==len(cars)
 stats.update(cases=cases,placements=cars)
 write('ultra_vehicles',stats)
 m.save('RS46Traffic',reuse=True)
if __name__=='__main__':build()

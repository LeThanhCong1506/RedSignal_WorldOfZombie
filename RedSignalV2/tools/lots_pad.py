"""Meridian roof. Keep the original raised H and 20 white ring sectors visible."""
import math
import numpy as np
from geometry import xyz

def build(m,scene):
 deck=next(e for e in scene if e['name']=='Helipad sealed surface')
 assert np.allclose(xyz(deck),(-10.3,8.228,31.6)) and np.allclose(xyz(deck,'scale'),(15.2,.055,15.2))
 x,y,z=xyz(deck)
 m.group('Pad53',(x,8.2,z))
 b=m.box
 def paint(points,h,key):
  m.quad([(a,h,c) for a,c in points],key,(0,1,0))
 def rect(cx,cz,w,d,h,key):
  paint([(cx+i*w/2,cz+j*d/2) for i,j in [(-1,-1),(-1,1),(1,1),(1,-1)]],h,key)
 # Raise the friction tiles to within 1 cm of the existing raised markings.
 # No free-floating paint, and no step at the equipment side entrance.
 top=8.354
 m.collision((x,(8.255+top)*.5,z),(14.42,top-8.255,14.42))
 rect(x,z,14.42,14.42,8.349,'black')
 for i in range(8):
  for j in range(8):
   px,pz=x+(i-3.5)*1.8,z+(j-3.5)*1.8
   rect(px,pz,1.787,1.787,top,'asphalt')
   for dx,dz in [(-.833,-.833),(.833,.833)]:
    rect(px+dx,pz+dz,.037,.037,8.357,'metal')
 # Grated drainage ramps on all four edges. Two shallow collision strips
 # approximate each bevel, with overlap kept outside the touchdown circle.
 for k in range(4):
  a=k*math.pi*.5
  u,v=math.cos(a),math.sin(a)
  def edge(t,r,h):return (x+r*u-t*v,h,z+r*v+t*u)
  for lo,hi in ((7.21,7.28),(7.28,7.52),(7.52,7.599)):
   def point(t,r):return edge(t*r,r,top-(r-7.21)*.25)
   m.quad([point(-1,lo),point(1,lo),point(1,hi),point(-1,hi)],'grid' if lo==7.28 else 'metal',(0,1,0))
  for r,h in ((7.307,8.330),(7.502,8.281)):
   m.collision(edge(0,r,(8.255+h)/2),(.195,h-8.255,r*2),k*90)
  for j in range(-3,4):
   cx,_,cz=edge(j*2.03,7.027,0)
   b((cx,8.367,cz),(.239,.03,.31),'black',k*90)
   b((cx,8.39,cz),(.14,.018,.208),'green',k*90)
   rect(cx,cz,.096,.096,8.401,'lamp')
  for side in (-1,1):
   cx,_,cz=edge(6.29*side,6.78,0)
   rect(cx,cz,.14 if k%2==0 else 1.14,1.14 if k%2==0 else .14,8.361,'white')
 # Inner circle and radial guides, distinct from the original white outer ring.
 def polar(a,r):return (x+math.cos(a)*r,z+math.sin(a)*r)
 for i in range(80):
  u,v=i*math.tau/80,(i+1)*math.tau/80
  paint([polar(u,4.84),polar(v,4.84),polar(v,5.035),polar(u,5.035)],8.361,'yellow')
  if i%5==0:
   lo=5.33 if i%20==0 else 5.63
   paint([polar(u-.013,lo),polar(u+.013,lo),polar(u+.013,6.018),polar(u-.013,6.018)],8.362,'ivory')
  if i%10==5:
   # Recessed tie rings with a steel crossbar.
   tx,tz=polar(u,4.33)
   rect(tx,tz,.24,.24,8.359,'metal')
   rect(tx,tz,.183,.183,8.362,'black')
   rect(tx,tz,.181,.035,8.366,'chrome')
 for s in (-1,1):
  for i in range(3):
   for j in range(2):
    px=x+s*(2.44+.08*i)
    rect(px,z+(-1 if j else 1)*(.86+.16*i),.053,1.14-.18*i,8.357,'rubber')
 # Route from the stair landing, with a rounded right turn and hold line.
 lo,hi=-2.7,-2.15
 m.quad([(lo,8.258,25.28),(lo,8.258,27.7),(hi,8.202,27.7),(hi,8.202,25.28)],'grid',(0,1,0))
 m.collision((-2.425,8.215,26.49),(.55,.03,2.42))
 for side in (-1,1):
  radius=1.63+.881*side
  rect(1.22,28.12-radius,6.9,.085,8.209,'yellow')
  rect(4.67+radius,28.5,.085,.76,8.209,'yellow')
  for j in range(10):
   def corner(k,w):
    t=math.pi/20*k
    return (4.67+math.cos(t)*(radius+w),28.12-math.sin(t)*(radius+w))
   paint([corner(j,-.0425),corner(j+1,-.0425),corner(j+1,.0425),corner(j,.0425)],8.209,'yellow')
 for px in (.28,2.32,4.36):
  rect(px,26.49,.72,.169,8.211,'ivory')
  paint([(px-.36,26.145),(px-.89,26.49),(px-.36,26.835)],8.211,'ivory')
 rect(-1.746,26.49,.219,1.68,8.213,'warning')
 for px in (1.46,3.47,5.39,7.58):
  rect(px,24.527,.642,.211,8.208,'grid')
 # Outside face of stairhouse. Seal, wall light, lit stair nameplate.
 for xx in (3.821,8.036):
  b((xx,9.424,28.207),(.143,2.448,.094),'metal')
  b((xx,8.54,28.145),(.144,.671,.041),'warning')
 b((5.934,10.674,28.193),(4.341,.099,.118),'metal')
 b((5.934,10.988,28.174),(2.421,.454,.148),'dark')
 m.sign((5.934,10.988,28.093),2.34,.395,'STAIRS   /   03',180,'green')
 b((5.934,10.56,28.119),(1.54,.142,.246),'dark')
 b((5.934,10.51,27.994),(1.35,.082,.021),'lamp')
 b((2.218,10.29,28.179),(2.73,.618,.149),'dark')
 m.sign((2.218,10.29,28.096),2.644,.549,'MERIDIAN  /  B-07',180,'navy')
 # Emergency cabinet within the solid pier, outside the pedestrian channel.
 b((1.632,9.168,28.097),(.976,1.358,.316),'dark')
 b((1.632,9.168,27.919),(.918,1.3,.061),'red')
 b((1.632,9.08,27.88),(.683,.951,.028),'glass')
 for px in (1.487,1.776):
  m.tube((px,8.674,27.84),(px,9.303,27.84),.114,'red',8)
  b((px,9.35,27.839),(.071,.108,.089),'chrome')
  b((px,9.401,27.832),(.203,.047,.075),'black')
  b((px,9.127,27.729),(.154,.157,.023),'ivory')
 m.sign((1.632,9.676,27.879),.769,.157,'FIRE',180,'red')
 # Direction marker read on emerging from the stairwell.
 b((6.318,8.733,24.113),(3.396,.657,.137),'dark')
 m.sign((6.318,8.733,24.189),3.3,.573,'HELIPAD   >   B-07',0,'gold')
 # The deck side of the stair enclosure, clear of the two existing fan units.
 b((.533,10.363,33.381),(.204,1.096,6.145),'dark')
 m.sign((.423,10.363,33.381),5.99,.945,'B-07   /   AIR EVAC',270,'navy')
 b((.447,10.988,33.381),(.387,.114,6.262),'metal')
 for zz in (31.58,35.18):
  b((.298,10.906,zz),(.061,.059,1.413),'lamp')
 for zz in (29.136,37.619):
  b((.558,10.241,zz),(.194,1.161,1.026),'trim')
  b((.436,10.241,zz),(.069,.956,.846),'vents')
 for i in range(2):
  xx=.492-i*.104
  yy=9.418+i*.112
  m.tube((xx,yy,29.718),(xx,yy,35.964),.039,'chrome',7)
  m.tube((xx,yy,29.718),(xx,8.236,29.718),.039,'chrome',7)
  b((xx,8.25,29.718),(.098,.095,.13),'metal')
  m.tube((xx,yy,35.964),(xx,8.236,35.964),.039,'chrome',7)
  b((xx,8.25,35.964),(.098,.095,.13),'metal')
 for zz in (30.79,33.59,35.81):
  b((.528,9.472,zz),(.265,.245,.094),'metal')
 # Flashing, weathered cap joints and low-level emergency lighting.
 b((-5,9.189,23.96),(34.36,.064,.294),'metal')
 b((-22,9.176,32.48),(.421,.078,16.779),'metal')
 b((-2.775,9.232,40.841),(29.645,.071,.29),'metal')
 for i in range(10):
  xx=-21.1+3.223*i
  b((xx,9.227,23.96),(.072,.021,.299),'chrome')
  if i%2==1:
   b((xx,8.541,24.094),(.478,.15,.083),'dark')
   b((xx,8.535,24.142),(.362,.062,.021),'lamp')
 for zz in (26.3,29.78,33.26,36.74):
  b((-21.789,8.551,zz),(.078,.208,.591),'dark')
  b((-21.739,8.564,zz),(.029,.094,.423),'lamp')
 # Striped tapered fabric wind cone over the western parapet, away from the
 # approach, beacon and both emergency doors. The open mouth has an inner skin.
 wx,wz=-22.,36.45
 b((wx,9.249,wz),(.397,.104,.454),'dark')
 m.tube((wx,9.28,wz),(wx,12.33,wz),.053,'chrome',10)
 m.tube((wx,12.23,wz),(wx,12.42,wz),.069,'red',8)
 for j in range(4):
  t=j*math.pi/2
  m.tube((wx,12.134,wz),(wx+.365*math.cos(t),12.134+.365*math.sin(t),wz-.512),.016,'metal',5)
 def band(i,j):
  t=j*math.tau/12
  r=.37-.036*i
  return (wx+r*math.cos(t),12.134-.015*i*i+r*math.sin(t),wz-.512-.417*i)
 for i in range(6):
  for j in range(12):
   face=[band(i,j),band(i,j+1),band(i+1,j+1),band(i+1,j)]
   for part in (face,face[::-1]):m.quad(part,'red' if i%2==0 else 'ivory')
 assert sum(len(p)-2 for p,_,_ in m.faces['Pad53'])<=4000

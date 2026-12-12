"""Building-local damage. Match the bay / sill / setback dimensions in lots_build."""
import math, random
import numpy as np
from geometry import orient
from outbreak_props import Frame,cordon
from lots_build import SITES

def plane(f,x,y,z,w,h,k):
 f.m.quad([f.p(x+a*w/2,y+b*h/2,z) for a,b in ((1,1),(-1,1),(-1,-1),(1,-1))],k,f.r[:,2])

def split(f,x,y,d,w,h,rng,shattered=True):
 # Glass remnants are confined to the recess inside the perimeter gasket.
 plane(f,x,y,d,w,h,'black' if shattered else 'cracks')
 if shattered:
  for j in range(4):
   a,b=[(-1,-1),(1,-1),(1,1),(-1,1)][j]
   c,e=[(1,-1),(1,1),(-1,1),(-1,-1)][j]
   point=lambda t:np.array([a+(c-a)*t,b+(e-b)*t])
   edges=[0]+sorted(rng.random() for _ in range(7))+[1]
   for t,l in zip(edges,edges[1:]):
    if l-t<.025 or rng.random()<.29:continue
    u,v=point(t),point(l);p=point(rng.uniform(t,l))*rng.uniform(.28,.91)
    corners=[f.p(x+q[0]*w/2,y+q[1]*h/2,d+.004+j*.001) for q in (u,v,p)]
    f.m.quad(corners,rng.choice(['trim','glass','glass','metal']),f.r[:,2])
    if l-t>.17:f.tube((x+p[0]*w/2,y+p[1]*h/2,d+.01),(x+u[0]*w/2,y+u[1]*h/2,d+.01),.006,'shard',3)
 else:
  for i in range(4):
   a=rng.uniform(-.45,.45)*w;b=rng.uniform(-.45,.45)*h
   f.m.quad([f.p(x+u,y+v,d+.005) for u,v in [(-.12*w,-.093*h),(-.11*w,-.102*h),(a,b)]],'metal',f.r[:,2])

def scatter(f,rng,x,depth,key=None,count=24,grade=0):
 for _ in range(count):
  u=x+rng.uniform(-.86,.86);v=depth+rng.uniform(-.23,.49)
  z=rng.uniform(.025,.128)
  f.m.quad([f.p(u+a*z,grade+t,v+b*z) for a,t,b in [(-.55,.006,-.5),(.55,.006,-.01),(.05,rng.uniform(.01,.03),1)]],
     key or rng.choice(['metal','glass','shard','stone','dark']),(0,1,0))

def leak(f,x,y,d,rng,length):
 for j in range(22):
  off=rng.gauss(0,.102)
  a=x+off
  w=rng.uniform(.007,.067);h=rng.uniform(.14,1)*length
  col=rng.choice(['trim','cinder','asphalt','chip','scorched','rust'])
  f.m.quad([f.p(a+u,y+v,d+.00024*j) for u,v in ((-.52*w,0),(w,0),(.9*w,-h*.65),(-.26*w,-h))],col,f.r[:,2])

def drain(f,u,rng):
 # Drain has stopped above the sill. Its torn shoe is still attached to the wall.
 f.tube((u,3.15,.165),(u,6.26,.165),.081,'dirtyMetal',7)
 f.tube((u,1.07,.172),(u,3.18,.165),.081,'dirtyMetal',7)
 f.tube((u,1.07,.172),(u+.173,.897,.265),.086,'rust',7)
 f.tube((u+.168,.901,.262),(u+.182,.886,.271),.071,'black',7)
 for t in (1.25,3.65,5.68):
  f.box((u,t,.071),(.242,.105,.208),'char')
  f.tube((u,t-.044,.165),(u,t+.051,.165),.091,'metal',7)
 leak(f,u,.98,.009,rng,.92)
 f.box((u+.12,.254,.064),(.282,.122,.13),'dirtyMetal')
 for z,w in [(.31,.16),(.48,.2),(.651,.12)]:
  f.m.quad([f.p(u+x,.008,t+z) for x,t in [(-w,-.12),(-w*1.66,.23),(.04,.37),(w,.04)]],'slick',(0,1,0))

def scar(f,u,h,d,rng):
 # Abraded plaster with a darker core and a short fracture at the impact end.
 for i in range(23):
  x=u+rng.uniform(-.51,.38);y=h+rng.uniform(-.081,.081)
  w=rng.uniform(.03,.47);t=rng.uniform(.012,.096)
  f.m.quad([f.p(x+a*w,y+t*b,d+i*.00036) for a,b in ((-.65,0),(-.08,-.52),(.71,.23),(.03,.48))],
    rng.choice(['stone','concrete','char','chip','rust','dark']),f.r[:,2])
 for i in (-1,1):
  x=u+.32;y=h
  for j in range(4):
   dx=rng.uniform(-.081,.12);dy=rng.uniform(.02,.05)*i
   f.m.quad([f.p(a,b,d+.009) for a,b in ((x-.009,y),(x+.012,y),(x+dx+.004,y+dy),(x+dx-.006,y+dy))],'char',f.r[:,2])
   x+=dx;y+=dy

def torn(f,x,y,d,rng,text):
 # Corners and tails follow the same line of fasteners. Centre printing stays legible.
 f.box((x,y+.52,d), (2.85,.057,.082),'metal')
 for u in (-1.28,1.28):f.box((x+u,y+.51,d/2),(.079,.119,d),'trim')
 f.box((x,y+.023,d+.025),(2.6,.962,.038),'dirtyWhite')
 f.m.sign(f.p(x,y+.032,d+.052),2.43,.744,text,f.yaw,'red')
 for i in range(14):
  u=x-1.30+2.60*i/14;t=rng.uniform(.11,.69)
  f.m.quad([f.p(u+a,y+b,d+c) for a,b,c in ((0,-.44,.024),(.186,-.44,.024),(.148,-.43-t*.8,.085),(.035,-.43-t,.164))],
    'dirtyWhite' if i%3 else 'dust',f.r[:,2])

def front(f,j,rng):
 if j==2:
  torn(f,.28,4.553,.264,rng,'HELP   /   07')
  # A trolley left halfway out of the hotel with cabin cases and a fallen side bag.
  t=Frame(f.m,f.p(-1.82,0,1.17),f.yaw+22)
  for x in (-.49,.49):
   for z in (-.27,.27):
    t.tube((x,.087,z-.033),(x,.087,z+.033),.087,'rubber',8)
    t.box((x,.169,z),(.053,.135,.071),'metal')
   t.tube((x,.222,0),(x,1.79,0),.035,'amber')
   t.tube((x,1.79,0),(x*.58,1.97,0),.035,'amber')
  t.tube((-.29,1.97,0),(.29,1.97,0),.035,'amber')
  t.box((0,.23,0),(1.27,.092,.808),'dark')
  t.box((0,.288,0),(1.24,.036,.78),'red')
  for x,z,h,col in [(-.274,.082,.74,'dirtyBlue'),(.136,-.137,.53,'dirtyGreen'),(.189,.191,.328,'dust')]:
   t.box((x,.306+h/2,z),(.353,h,.291),col)
   t.box((x,.306+h/2,z),(.361,h+.003,.036),'char')
   t.box((x,.327+h,z),(.179,.048,.049),'trim')
  t.m.collision(t.p(0,.54,0),(1.22,1.08,.78),t.yaw)
  split(f,2.19,1.755,.229,2.02,1.086,rng)
  scatter(f,rng,2.22,.8)
  for x,a,b in [(-.69,.84,.13),(-.4,1.4,.05),(.54,1.44,.18),(.71,.68,.04)]:
   plane(f,x,a,.246,.253,.345,'notice' if b>.1 else 'letter')
  f.beam((2.81,2.74,.93),(3.29,1.527,1.001),.094,.052,'rust')
  f.tube((3.22,2.712,.86),(3.182,1.871,.95),.012,'char',5)
 if j==1:
  # A rolling grille buckled outwards by abandoned post parcels.
  for i in range(11):
   y=.26+.119*i;dent=.045+.273*math.sin(math.pi*(i+1)/12)
   p=(-.956,y,.247);q=(-.39,y+.117*dent/.318,.289+dent)
   r=(.198,y+.028,.255+dent*.43)
   for a,b in [(p,q),(q,r),(r,(.938,y,.25))]:
    f.beam(a,b,.092,.029,'dirtyMetal' if i%3 else 'trim')
  for x,z,w,h,k,yaw in [(1.6,.847,.814,.505,'board',6),(1.526,.824,.507,.294,'dust',-8),
    (2.218,1.426,.438,.287,'board',31),(.55,1.21,.581,.28,'wood',-39)]:
   b=Frame(f.m,f.p(x,0,z),f.yaw+yaw)
   top=.505 if k=='dust' else (.014 if x<1 else 0)
   b.box((0,top+h/2,0),(w,h,w*.72),k,True)
   b.box((0,top+h/2,0),(.069,h+.007,w*.72+.01),'dirtyWhite')
   plane(b,-.082,top+h*.52,w*.36+.009,.13,.136,'letter')
  f.m.sign(f.p(-2.18,1.668,.251),1.823,.46,'NO COLLECTION',f.yaw,'navy')
  scatter(f,rng,1.63,1.41,'letter',13)
 if j==4:
  # Closed branch. The corner pane has given way below the transom.
  split(f,-2.195,.659,.228,2.055,.731,rng)
  split(f,-2.195,1.801,.229,2.048,1.185,rng,False)
  scatter(f,rng,-2.21,.628)
  for i,(h,a) in enumerate(((.54,.335),(1.11,-.415))):
   f.beam((-3.325,h,.341+i*.054),(-1.07,h+a,.341+i*.054),.139,.052,'wood')
  f.m.sign(f.p(.05,1.721,.348),1.79,.457,'OFFLINE',f.yaw,'black')
  for x in (-.846,.828):
   f.box((x,1.716,.278),(.067,.242,.118),'metal')
  for a,b in [((-3.1,2.11,.317),(-1.23,1.47,.313)),((-.84,1.21,.342),(.84,.6,.342))]:
   cordon(f.m,f.p(*a),f.p(*b),.13)

def build(m,scene):
 rng=random.Random(996105)
 for j,(name,x,z,w,d,floors,sign,grade,_) in enumerate(SITES):
  y=max(.132 if grade<.09 else grade,.09)
  m.group('Damage55'+name,(x,0,z))
  for role,angle in enumerate(([0,90,180,270] if sign>0 else [180,270,0,90])):
   ww,dd=(w,d) if angle%180==0 else (d,w)
   r=orient(angle)
   def frame(depth):return Frame(m,np.array([x,y,z])+r[:,2]*depth/2,angle)
   f=frame(dd)
   if role==0:front(f,j,rng)
   if role==1 and j in (1,2,4,5) or role==2 and j in (0,2,7):drain(f,ww/2-.355,rng)
   if role==2 and j!=6 or role==3 and j in (1,2,3,7):
    scar(f,ww*.16,.221,.012,rng)
    scatter(f,rng,ww*.16,.367,'chip',11)
   # Match the exact window bays on both volumes. Alternate clear walls and isolated breaks.
   levels=[]
   if role and (role+j)%3!=0:levels.append(0)
   if (role*3+j)%4==0 or j==2 and role==2:levels.append(1)
   if (j+role)%2==0:levels.append(2+(j+role)%min(4,floors-2))
   for lev in levels:
    width=ww if lev<2 else ww-(1.21 if angle%180==0 else 1.42)
    depth=dd if lev<2 else dd-(1.42 if angle%180==0 else 1.21)
    bays=max(3,round((width-1)/2.925));pitch=(width-.817)/bays
    bay=rng.randrange(1 if lev==0 else 0,bays)
    mid=(bay-(bays-1)*.5)*pitch
    g=frame(depth)
    sep=.24 if j%2 else 0
    end=(pitch-.409)/2
    left,right=(-end+.029,sep-.041) if rng.random()<.53 else (sep+.041,end-.029)
    u=mid+(left+right)/2
    split(g,u,1.41+lev*3.21,.04,right-left,1.54,rng,lev!=1 or j%2==0)
    if lev==0:scatter(f,rng,u,.48,count=16)
    if lev and (j+role)%2:
     leak(g,mid,lev*3.21+.409,.009,rng,.292)
   if role==2 and j in (1,2,4,6):
    # Open louver, slats bent out on one side, grille fallen against the return.
    bays=max(3,round((ww-1)/2.925));pitch=(ww-.817)/bays
    a=-(bays-1)*.5*pitch
    plane(f,a,1.277,.058,pitch-.51,1.212,'char')
    for l in range(5):
     h=.816+l*.226
     f.beam((a-pitch*.392,h,.091),(a+.124,h+rng.uniform(-.17,.15),.252),.091,.036,'dirtyMetal')
    for offset in [-.67,.67]:f.beam((a+offset,.022,.737),(a+offset,.797,.226),.046,.06,'dark')
    for l in range(6):
     t=l/5;f.box((a,.029+.772*t,.738-.51*t),(1.414,.057,.062),'metal')
    f.m.collision(f.p(a,.32,.42),(1.42,.64,.61),angle)

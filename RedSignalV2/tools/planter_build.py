"""Modular Rescue 07 gardens. Author OBJ/FBX and packed botanical UVs in staging.
The scene remains under Craftland Studio control. Distances in metres, Y up.
"""
from math import cos,sin,pi,tau,ceil
import filecmp,random
import numpy as np
from PIL import Image
from geometry import Model,unit
from studio_v2 import D,vec,read,write
from publish import eq
import apron

KINDS=['laurel','olive','fern','lime','sage','shadow','dry','rust','gold','copper','stalk','petal']
COLORS=['67904c','a2af55','50895c','c4ce67','88b67d','436f49','d7a651','b45b35','ffce65','e68c4b','93a75d','ede1b1']
def pigment(key,beds=None):
 # Four by four 256 px tiles, final row holds a single continuous mulched soil strip.
 rng=np.random.default_rng(756)
 sheet=np.empty((1024,1024,3),float)
 y,x=np.indices((256,256))
 t=np.clip((249-y)/242,0,1)
 w=(x-128)/120
 for j,color in enumerate(COLORS):
  c=np.array(list(bytes.fromhex(color)))
  noise=rng.normal(0,4,t.shape)
  # Shade at stalk, a sunken vein and asymmetric ribbing across the blade.
  vein=abs(np.sin((t-.18*abs(w)**.8-.03*w)*pi*10))
  rib=18*np.exp(-vein*vein*31)
  edge=np.clip((abs(w)+abs(2*t-1)*.77-.78)*3.7,0,1)
  ribs=rib+np.sin(43*t+3*w)*3+noise+36*np.exp(-w*w*2600)
  if j in (1,3,4,6):ribs+=22*edge
  tile=c*(.43+.66*t**.66-.12*abs(w)+.06*np.sin(4*w))[:,:,None]+ribs[:,:,None]
  if j in (6,7):tile+=np.where(rng.random(t.shape)>.935,-41,0)[:,:,None]
  sheet[j//4*256:j//4*256+256,j%4*256:j%4*256+256]=tile
 y,x=np.indices((256,1024))
 f=rng.normal(0,13,x.shape)+rng.normal(0,12,(64,256)).repeat(4,0).repeat(4,1)
 f+=np.sin(.12*y+.60*x)*3+np.cos(.083*y-.045*x)*6
 soil=np.array([109,77,51]) + f[:,:,None]
 # Shredded bark, dried seed husks and small stones in the packed soil strip.
 for i in range(7500):
  px,py=rng.integers(0,1024),rng.integers(0,256)
  a=rng.uniform(0,pi);r=rng.uniform(1.2,9.)
  ix=np.arange(max(0,px-10),min(1024,px+10))
  iy=np.arange(max(0,py-10),min(256,py+10))
  dx,dy=np.meshgrid(ix-px,iy-py)
  mask=((dx*cos(a)+dy*sin(a))/r)**2+((dy*cos(a)-dx*sin(a))/rng.uniform(.75,2.5))**2<1
  soil[py+dy[mask],px+dx[mask]]=np.array([128,91,61])*rng.uniform(.4,1.65)
 soil*=np.clip(np.minimum(y,255-y)/22,.57,1)[:,:,None]
 sheet[768:]=soil
 if beds:
  # Baked root contact for the overcast environment, one independently shaded
  # soil island per bed. Keep the whole atlas within 1024 x 1024.
  out=np.zeros_like(sheet)
  out[:384,:512]=sheet[:768:2,::2]
  out[:384,512:]=out[:384,:512]
  for j,(L,W,roots) in enumerate(beds):
   r=j//2*212+384;c=j%2*512
   xx=(np.arange(512)-256)/496*L;yy=(.5-(np.arange(212)-8)/196)*W
   ax,ay=np.meshgrid(xx,yy)
   shade=np.ones_like(ax)
   for u,v,scale in roots:
    dist=((ax-u)**2+(ay-v)**2)/scale**2
    shade*=1-.66*np.exp(-dist*1.85)-.24*np.exp(-dist*17)
   fade=np.minimum(L*.5-abs(ax),W*.5-abs(ay))
   shade*=np.clip(.64+fade*3,.48,1)
   dark=np.roll(soil,j*148,axis=1)[20:232,:512]*.57+np.roll(soil,j*257,axis=1)[16:228,512:]*.23
   out[r:r+212,c:c+512]=dark*shade[:,:,None]
  sheet=out
 Image.fromarray(np.uint8(np.clip(sheet,0,255))).save(D/(key+'.png'))

class Beds:
 def __init__(self,finish=False):
  self.finish=finish
  self.roots=[]
  self.m=Model()
  self.m.group('Leafbeds',(-42,0,-119))
  self.uv={}
  self.stats=[]
 def face(self,pts,key,uv):
  j=len(self.stats) if self.finish and key=='mulch' else -1
  code=(key,tuple(uv),j)
  if code not in self.uv:
   if j>=0:self.uv[code]=[((j%2*512+8+496*u)/1024,1-(384+j//2*212+204-196*v)/1024) for u,v in uv]
   elif key=='mulch':self.uv[code]=[((8+1008*u)/1024,(8+240*v)/1024) for u,v in uv]
   else:
    j=KINDS.index(key)
    side=2048 if self.finish else 1024
    self.uv[code]=[((j%4*256+8+240*u)/side,1-(j//4*256+248-240*v)/side) for u,v in uv]
  self.m.quad(pts,code)
 def leaf(self,p,a,r,H,b,key,sag=.06):
  # Two lobes per folded blade. The spine rises over the base and curves down at the tip.
  u=np.array([cos(a),0,sin(a)])
  v=np.array([sin(a),0,-cos(a)])
  y=np.array([0,1,0])
  root=np.asarray(p)
  tip=root+r*u+y*H
  shoulder=root+r*u*.49+y*(H*.57+sag)
  fold=shoulder+y*(b*.28)
  l=shoulder-v*b
  rr=shoulder+v*b
  # Keep a folded silhouette for the larger blades. The short ground layer
  # and litter use just the two outer fan triangles.
  if self.finish and H<.19:
   self.face([root,l,tip,rr],key,[(.5,0),(0,.49),(.5,1),(1,.49)])
   return
  self.face([root,l,fold],key,[(.5,0),(0,.49),(.5,.49)])
  self.face([fold,l,tip],key,[(.5,.49),(0,.49),(.5,1)])
  self.face([root,fold,rr],key,[(.5,0),(.5,.49),(1,.49)])
  self.face([fold,tip,rr],key,[(.5,.49),(.5,1),(1,.49)])
 def tuft(self,p,seed,rng,H):
  for i in range(10):
   a=seed+2.4*i
   d=np.array([cos(a),0,sin(a)])
   w=np.array([sin(a),0,-cos(a)])*rng.uniform(.009,.024)
   b=p+d*rng.uniform(.004,.088)
   t=b+d*rng.uniform(.04,.22)+np.array([0,rng.uniform(.4,1.03)*H,0])
   self.face([b-w,t,b+w],rng.choice(['olive','stalk','dry','lime','fern']),[(.1,0),(.5,1),(.9,0)])
 def flower(self,p,a,H,key):
  t=p+np.array([.075*cos(a),H,.075*sin(a)])
  for k in range(2):
   m=np.array([.007*k,0,.007*(1-k)])
   self.face([p-m,t-m,t+m,p+m],'stalk',[(0,0),(0,1),(1,1),(1,0)])
  for j in range(6):
   w=a+tau*j/6
   u=np.array([cos(w),0,sin(w)])
   v=np.array([sin(w),0,-cos(w)])
   q=t+.042*u+np.array([0,.021,0])
   self.face([t,q-.022*v,q+.022*v],key,[(.5,.1),(0,1),(1,1)])
  self.face([t+[-.021,.018,-.015],t+[0,.018,.019],t+[.018,.018,-.015]],'gold',[(.2,.5),(.5,1),(.8,.5)])
 def seat(self,m,x,z):
  # New feet penetrate the slab 6 mm. Welded uprights and two independent slats.
  for side in (-1,1):
   u=x+.862*side
   m.box((u,.162,z),(.192,.046,.573),'dark')
   m.box((u,.386,z),(.105,.46,.38),'metal')
   m.box((u,.612,z),(.143,.062,.542),'dark')
   m.box((u,.822,z-.321),(.075,.492,.063),'dark')
   m.box((u,.58,z-.253),(.075,.094,.164),'dark')
   for y in (.878,1.025):
    m.box((u,y,z-.213),(.031,.031,.011),'chrome')
  for j in range(5):m.box((x,.668,z+(j-2)*.108),(2.423,.068,.094),'wood')
  for y in (.878,1.025):m.box((x,y,z-.258),(2.394,.122,.085),'wood')
 def bed(self,m,x0,x1,z0,z1,h):
  x=(x0+x1)/2;z=(z0+z1)/2;w=x1-x0;d=z1-z0
  k=len(self.stats)
  rng=random.Random(30470+k); R=rng.uniform
  B=m.box
  B((x,h+.036,z),(w-.096,.078,d-.096),'dark')
  B((x,h+.17,z),(w,.226,d),'concrete')
  B((x,h+.282,z),(w+.011,.037,d+.011),'trim')
  # Segmented caps, recessed steel liner, and a narrow timber facing at the rim.
  for u,v,n,s,dx,dz in [(x,z,w,d,1,0),(z,x,d,w,0,1)]:
   def rail(offset,Y,l,W,H,shift,key):
    a=u+shift; b=v+offset
    B((dx*a+dz*b,h+Y,dz*a+dx*b),(dx*l+dz*W,H,dx*W+dz*l),key)
   for sign in (-1,1):
    run=n+.02 if dx else n-.326
    for j in range(ceil(run/1.13)):
     step=run/ceil(run/1.13)
     rail(sign*(s*.5-.076),.339,step-.008,.172,.092,step*(j+.5)-.5*run,'stone')
    rail(sign*(s*.5-.185),.351,n-.318 if dx else n-.42,.052,.113,0,'wood')
    rail(sign*(s*.5-.212),.365,n-.405 if dx else n-.45,.023,.056,0,'dark')
  floor=h+.348
  vertical=w<d
  L=max(w,d)-.406;W=min(w,d)-.406
  roots=[]
  self.roots.append((L,W,roots))
  def pt(a,b,H=0):return np.array([x+(b if vertical else a),floor+H,z+(a if vertical else b)])
  first=len(self.m.faces[self.m.k])
  uv=[(0,0),(0,1),(1,1),(1,0)]
  if vertical:uv=uv[::-1]
  self.face([pt((a-.5)*L,(b-.5)*W) for (a,b) in uv],'mulch',uv)
  clusters=flowers=loose=0
  # A denser central row, staggered flanking rosettes and smaller edge grasses.
  for row in (-1,0,1):
   N=round((L-.35)/(.575 if row==0 else .52))
   for j in range(N):
    a=(L-.38)*((j+.5+R(-.18,.18))/N-.5)
    b=W*row*.273+R(-.04,.04)
    p=pt(a,b,-.012)
    base=R(0,tau)
    if row and rng.random()<.22:
     roots.append((a,b,.154))
     self.tuft(p,base,rng,R(.24,.44)); continue
    H=R(.37,.59) if not row else R(.18,.41)
    r=R(.36,.47) if not row else R(.23,.33)
    r=min(r,W/2-abs(b)+.023,L/2-abs(a)+.015)
    roots.append((a,b,r))
    palette=rng.choice([('fern','laurel','sage'),('shadow','olive','lime'),('laurel','fern','olive'),('fern','sage','lime')])
    n=17 if not row else 13
    for i in range(n):
     f=i/(n-1)
     rad=r*R(.78,1.1)*(1-.72*f**2)
     ht=H*R(.85,1.09)*(.32+.68*f)
     self.leaf(p,base+2.4*i,rad,ht,R(.062,.095)*(1 if not row else .77)*(1-.55*f),palette[min(2,int(f*2.65))],r*(.25-.14*f))
    clusters+=1
    if (j+3*k+row)%5==0:
     for t in range(3):
      self.flower(p,base+2.4*t,H+R(.004,.086),['copper','petal','gold'][(k+j)%3])
      flowers+=1
  for i in range(round(3.6*L)):
   a=R(-.5*L+.14,.5*L-.14)
   self.tuft(pt(a,rng.choice([-1,1])*(W*.5-.13),-.007),R(0,tau),rng,R(.085,.23))
  for j in range(round(L*10)):
   a=R(-L*.5+.13,L*.5-.13);b=R(-W*.5+.12,W*.5-.12)
   self.leaf(pt(a,b,.001),R(0,tau),R(.067,.123),R(.003,.011),R(.013,.03),rng.choice(['dry','rust','copper','olive']),.003)
   loose+=1
  groundcover=0
  if self.finish:
   # Short, rounder fan leaves break the evenly spaced outlines of the central crowns.
   for sign in (-1,1):
    for j in range(round(L*2.2)):
     a=R(-L*.5+.18,L*.5-.18);b=sign*(W*.5-R(.15,.31))
     if min((a-u)**2+(b-v)**2 for u,v,_ in roots)<.026:continue
     H=R(.074,.16);angle=R(0,tau)
     roots.append((a,b,.165))
     groundcover+=1
     for l in range(6):
      self.leaf(pt(a,b,-.008),angle+2.4*l,R(.079,.166),H*R(.45,1.03),R(.033,.055),
        rng.choice(['sage','olive','fern','shadow']),.019)
  points=np.concatenate([v for v,t,n in self.m.faces[self.m.k][first:]])+self.m.p
  clearance=float(min(np.min(points[:,0])-x0,x1-np.max(points[:,0]),np.min(points[:,2])-z0,z1-np.max(points[:,2])))
  assert clearance>0 and max(points[:,1])-h<1.15 and abs(min(points[:,1])-floor+.012)<.0001
  self.stats.append(dict(x=x,z=z,clusters=clusters,groundcover=groundcover,flowers=flowers,litter=loose,edge=round(clearance,4),height=round(float(max(points[:,1])-h),4)))
def shade(key='RS50Leaf'):
 g=Beds(True)
 apron.model(read('junction_before'),True,g)
 assert len(g.stats)==6
 m=g.m
 m.groups['Foliage50']=m.groups.pop('Leafbeds')
 m.groups['Foliage50']['name']='Foliage50'
 m.faces['Foliage50']=m.faces.pop('Leafbeds')
 m.save(key,face_uv=g.uv)
 pigment(key,g.roots)
 if (D/'RS50Shade_lib.json').exists():
  assert filecmp.cmp(D/(key+'.png'),D/'RS50Shade.png',shallow=False)
  (D/(key+'.png')).replace(D/(key+'_reference.png'))
  if not (D/(key+'_lib.json')).exists():
   write(key+'_lib',{'material':read('RS50Shade_lib')['material'],'png':read('RS50Shade_lib')['png']})
 assert read(key)[0]['triangles']<10000
 write(key+'_stats',g.stats)
 print(g.stats)
def build(key='RS50Garden'):
 g=Beds()
 m=apron.model(read('junction_before'),True,g)
 assert len(g.stats)==6
 old=read('RS49Returns')[0]
 assert old['name']=='A49Campus' and eq(m.groups['Campus']['colliders'],old['colliders'])
 m.groups['Court50']=m.groups.pop('Campus');m.groups['Court50']['name']='Court50'
 m.faces['Court50']=m.faces.pop('Campus')
 m.groups.update(g.m.groups);m.faces.update(g.m.faces)
 m.save(key,face_uv=g.uv)
 assert filecmp.cmp(D/(key+'.png'),D/'RS35District.png',shallow=False)
 pigment(key)
 groups=read(key)
 groups[0]['material']=read('RS49Returns_lib')['material']
 assert eq(groups[0]['low'],old['low']) and eq(groups[0]['high'],old['high'])
 write(key,groups)
 write(key+'_stats',g.stats)
 print(g.stats)
if __name__=='__main__':
 import sys
 if 'leaf' in sys.argv[1:]:shade()
 else:build()

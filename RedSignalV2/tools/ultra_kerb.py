"""Kerbstone finishes along verified, level pavement-road borders only."""
import numpy as np,math,random
from geometry import Model
from studio_v2 import read,write
from ultra_edges import _inventory,_grid,ROAD,WALK
from ultra_finish import iswalk

def survey(scene):
 live,parts,_=_inventory(scene)
 edges,mask,who,level=_grid(parts)
 sections=[]
 for axis in [0,1]:
  cuts,span=edges[axis],edges[1-axis]
  mask2,index,h=(q.T if axis else q for q in [mask,who,level])
  for direction in [-1,1]:
   # direction points from kerb toward the interior of the walking surface
   a,b=(slice(1,None),slice(None,-1)) if direction==1 else (slice(None,-1),slice(1,None))
   eligible=(mask2[a]==WALK)&(mask2[b]==ROAD)&(h[a]-h[b]>.038)&(h[a]-h[b]<.181)
   for i in np.flatnonzero(eligible.any(axis=1)):
    x=cuts[i+1];row=eligible[i]
    sl=sorted((i+(direction==1),np.searchsorted(cuts,x+direction*.199)-1))
    ja,jb=sl[0],sl[1]+1
    if ja<0 or jb>len(mask2):continue
    row&=(mask2[ja:jb]==WALK).all(axis=0)
    row&=(np.ptp(h[ja:jb],axis=0)<.001)
    for j in np.flatnonzero(row):
     iy=i+(direction==1);iz=i+(direction!=1)
     k,id,_,(p,q,y)=parts[index[iy,j]]
     if p or q or not iswalk(live[id]):continue
     road=h[iz,j]
     info=(axis,direction,round(x,5),round(y,5),round(road,5))
     u,v=span[j:j+2]
     if sections and sections[-1][0]==info and abs(u-sections[-1][2])<.0002:
      sections[-1][2]=v
     else:sections.append([info,u,v])
 return [s for s in sections if s[2]-s[1]>.65]

def build(scene):
 rng=random.Random(47021);m=Model();n=0;waste=0;meters=0.
 sections=survey(scene)
 for (axis,sign,edge,h,road),a,b in sections:
  def pt(t,d,y):
   q=edge+d*sign
   return (t,y,q) if axis else (q,y,t)
  x,_,z=pt((a+b)*.5,0,h)
  u,v=(int(s>0) for s in (x,z))
  m.group('Coping%d%d'%(u,v),(-94+188*u,0,-94+188*v))
  def band(t0,t1,d0,d1,y0,y1,k):
   m.quad([pt(t0,d0,y0),pt(t0,d1,y1),pt(t1,d1,y1),pt(t1,d0,y0)],k,(0,1,0))
  # Longitudinal recess plus individual slightly varied precast concrete kerbstones.
  count=max(1,round((b-a)/1.52))
  band(a+.018,b-.018,.159,.184,h+.007,h+.007,'asphalt')
  for i in range(count):
   p=a+(b-a)*i/count+.017;q=a+(b-a)*(i+1)/count-.017
   key=rng.choice(['panels','concrete','concrete','concrete','paint'])
   band(p,q,.026,.158,h+.012,h+.012,key)
   band(p,q,-.006,.026,h+.004,h+.012,'stone' if i%7 else 'concrete')
   n+=1;meters+=q-p
   # Scatter windblown leaves, ticket stubs and small stone fragments next to the kerb.
   if rng.random()>.105 or p+.45>q:continue
   mid=rng.uniform(p+.21,q-.21)
   for z0 in range(rng.randrange(3,8)):
    t=mid+rng.uniform(-.14,.14);d=rng.uniform(-.158,-.054)
    s=rng.uniform(.021,.059);y=road+.007+z0*.0007
    k=rng.choice(['amber','wood','dark','concrete','wood','trim','stone'])
    m.quad([pt(t-s,d+.011,y),pt(t+.002,d-s*.59,y+.004),pt(t+s,d-.009,y),pt(t-s*.45,d+s*.41,y)],k,(0,1,0))
    waste+=1
 write('ultra_kerbs',dict(segments=len(sections),stones=n,meters=round(meters,2),fragments=waste))
 print(read('ultra_kerbs'))
 m.save('RS47Kerb',reuse=True)
if __name__=='__main__':build(read('ultra_hedge_done'))

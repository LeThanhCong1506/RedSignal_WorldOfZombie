"""Close-up pass. Select glass damage by panel, vary UVs and model remnants in the seals."""
import random
import numpy as np
from geometry import Model,orient,xyz,unit
from studio_v2 import read,write,D
from outbreak_build import KEY,replacements
from outbreak_surface import SWATCHES
from outbreak_cars import draw
from finishes import PALETTE
from publish import eq

FLEET='RS54Fleet'

def shared_uv():
 uv={}
 for start,palette in [(0,PALETTE),(1280,SWATCHES)]:
  for i,k in enumerate(palette):
   x,y=i%8*256,start+i//8*256
   uv[k]=((x+5)/2048,1-(y+251)/2048,(x+251)/2048,1-(y+5)/2048)
 return uv

def refine(m,c,j,uv):
 rng=random.Random(79081+j)
 start=len(m.faces[m.k])
 draw(m,c,j)
 pos=np.array([c['x'],c['y'],c['z']])
 rot=orient(c['yaw'])
 dent=c['damage']>=2
 shade='char' if c['damage']==3 else 'black'
 chips=0
 # Each row retains the original 2 collider boxes. Only the visible polygons change.
 for k in range(start,len(m.faces[m.k])):
  pts,key,normals=m.faces[m.k][k]
  x,y,z=((pts+m.p-pos)@rot).mean(axis=0)
  if len(pts)!=4:continue
  if key.startswith('dirty') or key=='scorched':
   if max(np.ptp(pts,axis=0))>.48:
    if rng.random()<.5:pts=np.roll(pts,2,axis=0)
    m.faces[m.k][k]=(pts,key,normals)
  if key not in ('broken','cracks','glass') or y<.9:continue
  windshield=abs(x)<.36
  if windshield:
   if z>0:
    key='broken' if dent and j%3!=1 else ('cracks' if dent or j%4 else 'glass')
   else:
    key='cracks' if (j%4==1 or c['damage']==3 and j%3) else 'glass'
    if dent and j%4==0:key='missing'
  else:
   if c['door']*x>0 and z>.12:key='black'
   elif dent and (x<0)==(j%2==0) and (z>.02 or j%4==3):
    key='missing' if z>.02 else 'cracks'
   elif c['damage']==3 and z<0:key='cracks' if j%3 else 'black'
   else:key='glass' if (k+j)%4 else 'cracks'
  if key=='missing':
   # A dark opening with fragments left on one or more edges of the seal.
   key=shade
   n=unit(normals[0])
   b=pts+m.p
   for side in range(4):
    if rng.random()<.31:continue
    points=sorted([0,1]+[rng.random() for _ in range(rng.randint(2,6))])
    for lo,hi in zip(points,points[1:]):
     if hi-lo<.03 or rng.random()<.29:continue
     a=b[side];d=b[(side+1)%4]-a
     l=a+d*lo+n*.004;r=a+d*hi+n*.004
     tip=l+(r-l)*rng.uniform(.07,.91)
     tip+=rng.uniform(.11,.59)*(np.mean(b,axis=0)-tip)
     m.quad([l,r,tip],rng.choice(['glass','trim','glass','metal','dark']),n)
     chips+=1
  elif key in ('cracks','broken'):
   l,b,r,t=uv[key];du=r-l;dv=t-b
   # Crop and mirror the laminate around off-centre impacts, never mirror text.
   dx=rng.uniform(.16,.39);dy=rng.uniform(.11,.32)
   u=rng.uniform(0,dx);v=rng.uniform(0,dy)
   l+=u*du;r-=(dx-u)*du;b+=v*dv;t-=(dy-v)*dv
   if rng.random()<.5:r,l=l,r
   if rng.random()<.5:t,b=b,t
   key=f'{key}-{j}-{k}';uv[key]=(l,b,r,t)
  m.faces[m.k][k]=(pts,key,normals)
 return chips

def build():
 uv=shared_uv()
 m=Model();j=0;count=0
 old={e['name']:e for e in read(KEY)}
 for name,g in zip(replacements(read('outbreak_before')).values(),read(KEY+'_layout')):
  m.group(name,xyz(old[name],'pos'))
  for c in g:
   count+=refine(m,c,j,uv)
   j+=1
 assert not (D/(FLEET+'.png')).exists()
 m.save(FLEET,atlas_fn=lambda signs,path:uv)
 for q in read(FLEET):
  ref=old[q['name']]
  assert eq(q,{k:ref[k] for k in ('low','high','colliders','pos')}),q['name']
  assert q['triangles']<ref['triangles']+360
 print('same bounds and collision shapes. Fragments',count,'glass UVs',len(uv)-len(shared_uv()))
 write(FLEET+'_stats',dict(glass_uvs=len(uv)-len(shared_uv()),shards=count))
if __name__=='__main__':build()

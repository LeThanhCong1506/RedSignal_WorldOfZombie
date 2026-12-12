"""Meter-scaled procedural floor finishes authored for the Studio material API."""
import math,numpy as np
from PIL import Image, ImageDraw
from studio_v2 import D,read,write
from publish import eq
def texture(kind):
 n=1024
 rng=np.random.default_rng(46331)
 y,x=np.indices((n,n))
 def noise(freq):
  tile=rng.normal(size=(freq,freq)).astype('float32')
  padded=np.pad(tile,2,mode='wrap')
  return np.array(Image.fromarray(padded).resize((n,n),Image.Resampling.BICUBIC,box=(2,2,2+freq,2+freq)))
 if kind=='Tar':
  # 8 m course. Separate aggregate, oxidised bitumen, historic patches and crack network.
  col=[73,76,80]
  tone=noise(4)*2.3+noise(21)*1.9+noise(56)*1.8+noise(241)*2.6+noise(512)*4+rng.normal(0,6,x.shape)
  tone+=np.maximum(0,noise(735)-1.2)*13
  mask=Image.new('L',(n,n));d=ImageDraw.Draw(mask)
  def fissure(p,q,w,depth):
   if depth==0:d.line([p,q],fill=round(220*w),width=1 if w<.6 else 2);return
   u,v=p;dx=q[0]-u;dy=q[1]-v
   t=rng.uniform(-.24,.24);m=(u+dx*.5+t*dy,v+dy*.5-t*dx)
   fissure(p,m,w,depth-1);fissure(m,q,w,depth-1)
   if depth>1 and rng.random()<.17:fissure(m,(m[0]+dy*.28,m[1]-dx*.28),w*.57,depth-2)
  for p,q in [((125,246),(273,328)),((275,329),(337,519)),((683,738),(925,560)),((528,133),(642,175)),((738,683),(806,827))]:
   fissure(p,q,.82,6)
  tone-=np.array(mask,dtype=float)*.178
 else:
  # 4.8 m per repeat with variable slabs, bevel highlight, mortar and dark weathering.
  col=[152,152,145]
  tone=noise(7)*3.3+noise(36)*2+noise(153)*2+rng.normal(0,4,x.shape)
  u=x%256;v=y%256
  tone+=rng.normal(0,5,(4,4))[y//256,x//256]
  dist=np.minimum(np.minimum(u,256-u),np.minimum(v,256-v))+noise(228)*.58
  tone-=(dist<2.5)*56+np.exp(-np.abs(dist)/11)*16+np.maximum(0,noise(71)-1)*np.exp(-np.abs(dist)/16)*16
  tone+=((u>=3)&(u<=5)|(v>=3)&(v<=5))*17
 rgb=tone[...,None]+np.array(col)
 Image.fromarray(np.uint8(rgb.clip(0,255))).save(D/('RS46'+kind+'.png'))
def iswalk(e):
 return (e.get('ActiveSelf') and e.get('visible') and e.get('mesh') and len(e.get('materials',()))==1
  and e['name'].startswith(('RS Pavement ','Collector sidewalk ','Block sidewalk ','Sidewalk slabs','West extension sidewalk','East extension sidewalk','Commercial frontage ','Arcade sidewalk','North park public walk','Monument park ','Eastern frontage paving','Tower precinct footway','South frontage walk','RS28 East tower walk','RS28 West tower walk','RS28 North east tower walk'))
  and e['scale']['y']<.48 and min(e['scale'][k] for k in 'xz')>.48)
def spec(e,kind):
 def bucket(size):
  if kind=='Tar':
   return min([.5,.75,1,1.5,2,3,4,5,6,8,10,12,16,20,24,32,44],key=lambda t:abs(math.log(size/(8*t))))
  return min([.25,.375,.5,.75,1,1.25,1.5,2,2.5,3,4,5,6,7,8,9,10,12,14,16,18,22,26,32],key=lambda t:abs(math.log(size/(4.8*t))))
 return (kind,bucket(e['scale']['x']),bucket(e['scale']['z']))
def ensure(s,keys):
 pref='Assets/RedSignal/Architecture/V2'
 lib=read('ultra_floors') if (D/'ultra_floors.json').exists() else {}
 out={}
 for kind,x,z in sorted(set(keys)):
  if kind not in lib:
   texture(kind)
   obj=s.call('asset-import',sourcePaths=[str(D/('RS46'+kind+'.png'))],directoryPath=pref)['imported'][0]
   assert obj['assetType']=='texture'
   lib[kind]=obj['id'];write('ultra_floors',lib)
  name='RS46%s_%03d_%03d'%(kind,round(x*100),round(z*100))
  if name not in lib:
   par={'_Color':'#FFFFFFFF','_Brightness':1.13,'_MainTex':{'textureId':lib[kind],'tiling':{'x':x,'y':z}},'_CullMode':2}
   mat=s.call('material-create',directoryPath=pref,materialName=name,shaderId=read('surface')['shader']['id'],parameters=par)
   lib[name]=mat['id'];write('ultra_floors',lib)
  mat=s.call('asset-get',assetId=lib[name])
  assert eq(mat['paramValue']['_MainTex'],dict(Texture=lib[kind],Tiling=dict(x=x,y=z))),(name,mat['paramValue'])
  out[kind,x,z]=lib[name]
 print('finish groups',len(out),flush=True)
 return out
def surfaces(scene,pilot=False):
 if pilot:roads=['P9fNH7jB','UmsshLpL','tf9Z6iYa','bCsOvTSz']
 else:
  from ultra_lines import ids
  roads=ids(scene)
 d={}
 for e in scene:
  if e['id'] in roads:d[e['id']]=spec(e,'Tar')
  elif iswalk(e) and (not pilot or e['id']=='NDCFwcJl' or e['name'].startswith('Collector sidewalk -45 0 -1')):d[e['id']]=spec(e,'Pave')
 return d

"""Deterministic modular FBX authoring. Meters, Y up, Craftland winding."""
import ctypes as c,math,os
from pathlib import Path
from collections import defaultdict
import numpy as np
from studio_v2 import vec,D,read,write
def xyz(e,k='position'): return tuple(e[k][i] for i in 'xyz')
def orient(yaw):
 t=math.radians(yaw);u,v=math.cos(t),math.sin(t)
 return np.array([[u,0.,v],[0.,1.,0.],[-v,0.,u]])
def unit(v):
 n=np.linalg.norm(v)
 if n<1e-8:raise ValueError('degenerate face')
 return v/n
def export(src,dst):
 dll=Path(os.environ.get('ASSIMP_DLL',str(Path.home()/'AppData/Local/Temp/rs_environment_m1/rs_export_assimp.dll')))
 lib=c.CDLL(str(dll.resolve()))
 lib.aiImportFile.argtypes=[c.c_char_p,c.c_uint];lib.aiImportFile.restype=c.c_void_p
 lib.aiExportScene.argtypes=[c.c_void_p,c.c_char_p,c.c_char_p,c.c_uint];lib.aiExportScene.restype=c.c_int
 lib.aiReleaseImport.argtypes=[c.c_void_p]
 scene=lib.aiImportFile(os.fsencode(src),10)
 if not scene:raise RuntimeError('OBJ import')
 try:assert lib.aiExportScene(scene,b'fbx',os.fsencode(dst),0)==0
 finally:lib.aiReleaseImport(scene)
 probe=lib.aiImportFile(os.fsencode(dst),0)
 if not probe:raise RuntimeError('FBX round trip failed')
 lib.aiReleaseImport(probe)
class Model:
 def __init__(self):
  self.groups={};self.faces=defaultdict(list);self.signs=[]
 def group(self,k,p,material=None):
  assert k.isascii() and ' ' not in k
  self.k=k;self.p=np.array(p,float)
  val=dict(name=k,pos=vec(*p),colliders=[],material=material)
  if k in self.groups:assert self.groups[k]['pos']==val['pos']
  else:self.groups[k]=val
 def collision(self,p,size,yaw=0):
  assert min(size)>0
  self.groups[self.k]['colliders'].append(dict(colliderType='Box',position=vec(*(np.array(p)-self.p)),size=vec(*size),rotation=vec(0,yaw,0)))
 def quad(self,pts,key,out=None,normals=None):
  b=np.asarray(pts,dtype=float)-self.p
  n=unit(np.cross(b[1]-b[0],b[2]-b[0]))
  if out is not None and n@out<0:b=b[::-1];n=-n;normals=normals[::-1] if normals is not None else None
  assert np.isfinite(b).all()
  self.faces[self.k].append((b,key,normals if normals is not None else [n]*len(b)))
 def box(self,p,size,key,yaw=0):
  assert min(size)>0,(p,size)
  r=orient(yaw)
  for axis in range(3):
   u=(axis+1)%3;v=(axis+2)%3
   for s in (-1,1):
    c=np.asarray(p)+s*r[:,axis]*size[axis]/2
    w=r[:,u]*size[u]*s/2;h=r[:,v]*size[v]/2
    if axis==0:w,h=-h,w
    self.quad([c-w-h,c+w-h,c+w+h,c-w+h],key)
 def tube(self,start,end,radius,key,sides=8):
  a=np.array(start);b=np.array(end);axis=unit(b-a)
  u=unit(np.cross(axis,[0,1,0] if abs(axis[1])<.93 else [1,0,0]));v=np.cross(axis,u)
  ns=[u*math.cos(math.tau*j/sides)+v*math.sin(math.tau*j/sides) for j in range(sides)]
  for j,n in enumerate(ns):
   k=ns[(j+1)%sides];p=n*radius;q=k*radius
   self.quad([a+p,a+q,b+q,b+p],key,n+k,[n,k,k,n])
   self.quad([a,a+q,a+p],key,-axis);self.quad([b,b+p,b+q],key,axis)
 def sign(self,p,width,height,text,yaw=0,style='navy'):
  sig=(text,round(width/height,1),style)
  if sig not in self.signs:self.signs.append(sig)
  t=orient(yaw);w=t[:,0]*width/2;h=t[:,1]*height/2;p=np.array(p)
  # The viewer looking towards -Z sees world -X to their right.
  self.quad([p+w-h,p-w-h,p-w+h,p+w+h],'sign'+str(self.signs.index(sig)),t[:,2])
 def save(self,name,reuse=False,face_uv=None,atlas_fn=None):
  if reuse:
   from finishes import PALETTE
   assert not self.signs
   uv={k:((i%8*256+5)/2048,1-(i//8*256+251)/2048,(i%8*256+251)/2048,1-(i//8*256+5)/2048) for i,k in enumerate(PALETTE)}
  elif self.signs or any(g['material'] is None for g in self.groups.values()):
   from finishes import atlas
   uv=(atlas_fn or atlas)(self.signs,D/(name+'.png'))
  else:uv={}
  lines=[];idx=1;out=[]
  for k,meta in self.groups.items():
   lines.append('o '+k);allpoints=[];count=0
   for vs,key,ns in self.faces[k]:
    if face_uv is not None and key in face_uv:
     coords=face_uv[key]
     assert len(coords)==len(vs)
    else:
     l,b,r,t=uv[key] if meta['material'] is None else (0.,0.,1.,1.)
     # OBJ position and normals mirrored, FBX plugin imports centimetres.
     coords=[(l,b),(r,b),(r,t),(l,t)]
     if key.startswith('sign'):coords=coords[::-1]
    for v,n,(s,q) in zip(vs,ns,coords):
     x,y,z=v;nx,ny,nz=n
     lines.extend(('v %.6f %.6f %.6f'%(-100*x,100*y,100*z),'vt %.7f %.7f'%(s,q),'vn %.7f %.7f %.7f'%(-nx,ny,nz)))
     allpoints.append(v)
    for j in range(1,len(vs)-1):
     lines.append('f '+' '.join('/'.join([str(idx+i)]*3) for i in (j+1,j,0)));count+=1
    idx+=len(vs)
   assert allpoints and len(allpoints)<65000 and len(meta['colliders'])<=28,(k,len(allpoints),len(meta['colliders']))
   meta.update(low=np.min(allpoints,axis=0).tolist(),high=np.max(allpoints,axis=0).tolist(),triangles=count)
   out.append(meta)
  src=D/(name+'.obj');src.write_text('\n'.join(lines)+'\n',encoding='ascii')
  export(src,D/(name+'.fbx'))
  write(name,out);write(name+'_signs',self.signs)
  print(name,len(out),'groups',sum(g['triangles'] for g in out),'triangles',sum(len(g['colliders']) for g in out),'colliders',len(self.signs),'signs')

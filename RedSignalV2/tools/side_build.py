"""Packed street, shelter and building wear meshes for the second Studio pass."""
from studio_v2 import read,write,D,vec
from side_studio import KEY
from geometry import Model
from outbreak_surface import atlas
from PIL import Image
import side_wear,side_central,outbreak_backstage,outbreak_shelter,outbreak_shopfronts
from apron_qa import setup,floors
from navigation import audit,QA
from buildings_qa import run
from publish import unchanged,eq
import numpy as np,sys

def pack(labels,path):
 uv=atlas(labels,path)
 # Generate mip-friendly tile padding even on the smaller streetside atlas.
 with Image.open(path) as src:
  packed=src.resize((1024,1024),Image.Resampling.LANCZOS)
 packed.save(path)
 return uv

def build():
 m=Model();scene=read('outbreak_reopen');d=setup(scene)
 for module in (side_wear,side_central,outbreak_backstage,outbreak_shelter,outbreak_shopfronts):
  module.build(m,scene)
 tests={}
 for k,grp in m.groups.items():
  vs=np.concatenate([v for v,key,n in m.faces[k]])+np.array([grp['pos'][u] for u in 'xyz'])
  vs=np.unique(vs[vs[:,1]<.215].round(5),axis=0)
  if not len(vs):continue
  grad=floors(d,vs[:,::2]);diff=vs[:,1]-grad
  errors=(diff<-.007)|(diff>.119)
  tests[k]=dict(vertices=len(vs),min_gap=round(float(diff.min()),5),suspect=int(errors.sum()))
  if any(errors):print(k,int(errors.sum()),vs[errors][:1],diff[errors][:1])
 write('side_low',tests)
 m.save(KEY,atlas_fn=pack)

def check(tag):
 base=read('outbreak_reopen');rows=read(KEY)
 data=base+[dict(id='mock_'+q['name'],entityType='MeshEntity',name=KEY+' '+q['name'],position=q['pos'],
        rotation=vec(0,0,0),scale=vec(1,1,1),ActiveSelf=True,visible=True,colliders=q['colliders'],
        collidable=bool(q['colliders'])) for q in rows] if tag=='preview' else read('side_'+tag)
 now={b['id']:b for b in data}
 assert len(data)==len(base)+len(rows)
 assert all(unchanged(now[b['id']],b) for b in base)
 a=audit(data,QA);b=run(data)
 v=a['summary'];fails=[]
 if any(v[k] for k in ('unsupported','box_contacts','preset_contacts')) or b['failed']:fails.append('path')
 if any(lane['high_steps_xz'] for r in a['routes'].values() for lane in r['lanes']):fails.append('step')
 if any(a['beacon'][k]['blockers'] for k in ('garage','merge')) or not a['beacon']['market']['blockers']:fails.append('sight')
 out=dict(entities=len(data),navigation=v,buildings=len(b['checks']),issues=b['failed'],failed=fails,
    beacon={k:len(u['blockers']) for k,u in a['beacon'].items()},meshes=len(rows),signs=len(read(KEY+'_signs')),
    low_vertices=read('side_low'),triangles=sum(q['triangles'] for q in rows),colliders=sum(len(q['colliders']) for q in rows))
 print(v, 'buildings',len(b['checks']),b['failed'],'failed',fails)
 write('side_qa_'+tag,out)
 assert not fails
if __name__=='__main__':
 tag=sys.argv[1]
 if tag=='preview':build()
 check(tag)

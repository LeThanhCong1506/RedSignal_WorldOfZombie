"""Near-field service roads and the apron throat, verified after the first street pass."""
from studio_v2 import read,write,D,vec
from ultra_views import data
from ultra_finish import spec,ensure
from geometry import Model
from publish import scan,unchanged,eq,importpack,props,checkbounds,create
import ultra_lines as lines
import navigation as nav
import numpy as np

def plan():
 src=read('ultra_render')
 routes=data()[1]
 e={v['id']:v for v in nav.active_list(src)}
 keys=[k for k,r in routes.items() if r.mesh.split()[0] not in read('ultra_finish_edits') and k not in ('V16','M01')]
 assert len(keys)==20 and not e['hDZ2qzQC']['visible']
 target={i:spec(e[i],'Tar') for k in keys for i in routes[k].mesh.split()}
 for i in ['wuDiCiuz','e7THEBzg']:target[i]=spec(e[i],'Pave')
 assert all(e[i]['visible'] and len(e[i]['materials'])==1 and not e[i]['scripts'] for i in target)
 return target
def build():
 m=Model();scene=read('ultra_render')
 prior=lines._selected
 keys=['M33','M15','M16','M17','M03','M40','M42','V21c']
 try:
  lines._selected=lambda r:r.key in keys
  rt,parts=lines._load(scene)
 finally:lines._selected=prior
 p=lines.Painter(m,parts)
 r=rt['M33']
 for t in [-100.4,-94.5,-88.6,-83.45]:
  p.stripe(r,t-1.14,t+1.14,-.073,.073,'yellow','dashes')
 for s in [-1,1]:
  p.stripe(r,-95.98,-81.31,3.845*s-.045,3.845*s+.045,'white','edges')
 for k in keys:
  r=rt[k]
  for j,t in enumerate([r.start+(r.end-r.start)*u for u in ((.36,.75) if r.end-r.start>20 else (.55,))]):
   side=1 if j else -1
   u=(r.width/2-.35)*side
   p.stripe(r,t-.34,t+.34,u-.14,u+.14,'metal','drain_frame',.008)
   for rib in range(-2,3):
    x=t+.119*rib
    p.stripe(r,x-.035,x+.035,u-.092,u+.092,'black','drain_slots',.012)
 write('ultra_access_stats',dict(p.count))
 m.save('RS48Access',reuse=True)
def mount(s):
 target=plan();mats=ensure(s,target.values())
 patches={i:dict(materials=[mats[key]]) for i,key in target.items()}
 k='RS48Access'
 if not (D/(k+'_lib.json')).exists():write(k+'_lib',{'material':read('RS35District_lib')['material']})
 lib=importpack(s,k);base={e['id']:e for e in read('ultra_render')}
 now=scan(s,'ultra_access_before')
 for i,q in patches.items():assert unchanged(now[i],base[i]) or unchanged(now[i],{**base[i],**q}),i
 write('ultra_access_edits',patches)
 new=create(s,k,lib,read(k),now)
 for i,q in new.items():checkbounds(s,i,q)
 for i,q in patches.items():
  if not eq(now[i],q):s.update(i,**q)
 s.save()
 final=scan(s,'ultra_access')
 for i,q in patches.items():assert unchanged(final[i],{**base[i],**q}),i
 for i,q in new.items():assert eq(final[i],props(q,lib)),i
 print('checked service roads',len(patches),len(new))
if __name__=='__main__':print(len(plan()));build()

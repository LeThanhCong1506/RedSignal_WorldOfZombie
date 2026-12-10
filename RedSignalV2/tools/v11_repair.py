"""Bed the exposed joints behind both tactile strips at the V11 south junction."""
from studio_v2 import read,write,vec,D
from publish import eq,scan
from install import execute
import re,time
def run(s):
 live=scan(s,'v11_start')
 previous={e['id']:e for e in read('curb_snapshot')}
 old=s.call('camera-get-state')
 assert all(live[i]==e for i,e in previous.items()) and len(live)<=len(previous)+2
 base=live['nOp0lA5M']
 assert base['name']=='Collector sidewalk 43 0 -1'
 changes={}
 for k,x,yaw in [(71,35.68,-6.1),(72,50.32,6.1)]:
  tag='RS38 V11 landing joint '+str(k)
  # Upper surface below the approach tiles. Footprint stops inside the curb.
  # Align the leading edge with the diagonal tactile tiles, 0.27 m behind the kerb.
  p=dict(position=vec(x,-.0055,-83.867),rotation=vec(0,yaw,0),scale=vec(2.114,.105,.57),materials=base['materials'],
         mesh=base['mesh'],collidable=True,colliders=base['colliders'])
  prev=next((e for e in live.values() if e['name']==tag),None)
  if not prev:
   v=s.call('asset-entity-create',assetId=s.id,type='MeshEntity',name=tag,creationInfo={'mesh':base['mesh']},**p)
   print(str(v)[:260],flush=True)
   match=re.search(r'\(id: ([^)]+)\)',str(v))
   assert match and 'NOT set' not in str(v)
   i=match[1]
  else:
   i=prev['id']
   if not eq(prev,p):s.update(i,position=p['position'],scale=p['scale'],rotation=p['rotation'])
  e=s.call('asset-entity-get',assetId=s.id,entityId=i)
  assert abs((e['rotation']['y']-yaw+180)%360-180)<.001
  p['rotation']=e['rotation']
  assert eq(e,p) and e['visible'] and e['ActiveSelf'],str(e)[:1000]
  box=s.call('asset-entity-get-bounding-box',assetId=s.id,entityId=i)['boundingBox']
  assert eq(box['extents'],{a:b*.5 for a,b in p['scale'].items()})
  changes[i]=p
 write('v11_joint',changes)
 s.save()
 execute(s,'build',['final'])
 assert read('final_build')['success']
 print(s.call('asset-open',assetId=s.id),flush=True)
 time.sleep(2)
 now=scan(s,'v11_end')
 assert len(now)==len(previous)+2 and all(now[i]==e for i,e in previous.items())
 assert all(eq(now[i],p) for i,p in changes.items())
 write('handoff',list(now.values()))
 try:
  for n,p,r in read('curb_poses'):
   if n.startswith(('end71','end72')):s.shot('aligned/'+n,p,r,940,590)
  s.shot('aligned/V11_83',[43,14,-83.35],[90,0,0],1080,680)
 finally:
  s.call('camera-set-state',**old)
  write('patch_restored',s.call('camera-get-state'))
  assert eq(read('patch_restored'),old)

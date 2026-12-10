"""Read-only QA of sidewalk mesh bounds and the eight closest approaches."""
import csv
from studio_v2 import read, write, ROOT
from media import contact
Q=ROOT/'QA/RedSignal_M1/V2'
def rows(name):
 with (Q/('roads-live-'+name+'.csv')).open(encoding='utf-8-sig') as f:
  return list(csv.DictReader(f))
def check(s):
 state=s.call('camera-get-state')
 live=s.scan('curb_snapshot')
 prev={e['id']:e for e in read('handoff')}
 assert len(prev)==len(live) and all(e==prev[e['id']] for e in live)
 axes={k:t['axis'] for t in rows('segments') for k in t['routes'].split()}
 bounds={}
 for rec in rows('unprofiled'):
  i=rec['id']
  box=s.call('asset-entity-get-bounding-box',assetId=s.id,entityId=i)['boundingBox']
  assert all(box['extents'][v]>0 for v in 'xz'),rec
  bounds[i]=box
 write('curb_bounds',bounds)
 print('boxes',len(bounds),flush=True)
 poses=[];groups=[[],[]]
 for t in rows('crossings'):
  if not t['review_boxes']:continue
  k=t['route'];i=t['end'];side=int(t['side']);x=float(t['x']);z=float(t['z'])
  dx,dz=(0,side) if axes[k]=='X' else (side,0)
  yaw=90*dx if dx else 90*(1-dz)
  for j,(dist,h,pitch) in enumerate([(3.1,1.8,16),(0,8.5,90)]):
   shot='end'+i+'_'+str(j)
   poses.append([shot,[x-dx*dist,h,z-dz*dist],[pitch,yaw%360,0]])
   groups[j].append((k+'   /   #'+i+'     '+t['nearest_box_in_2_4m']+' m','curb/'+shot))
 write('curb_poses',poses)
 try:
  for n,p,r in poses:s.shot('curb/'+n,p,r,940,590)
 finally:
  s.call('camera-set-state',**state)
  write('curb_restored',s.call('camera-get-state'))
 print('restored',state==read('curb_restored'),flush=True)
 contact('Tám đầu vạch gần công trình    /    từ lòng đường','dau-vach.jpg',groups[0],4)
 contact('Tám đầu vạch gần công trình    /    từ trên cao','dau-vach-cao.jpg',groups[1],4)

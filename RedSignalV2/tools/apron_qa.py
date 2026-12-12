"""RedSignal yard: supporting surfaces, frontage seams, vehicle and pedestrian clearance."""
import numpy as np, json,gzip,sys
from navigation import collect,active_list,intersections,track,deck,QA,audit
from studio_v2 import read,write,D,ROOT
from publish import unchanged,eq
from buildings_qa import run
from routes import ROUTES
from geometry import xyz
Q=ROOT/'QA/RedSignal_M1/StationYard'
def setup(scene):
 with gzip.open(QA/'MoiNoiDuongVaVia/hinh-hoc-kiem-chung.json.gz') as f:
  arch=json.load(f)['surfaces']
 boxes,_,preset,planes,*_=collect(list(active_list(scene)),arch)
 return boxes,preset,planes
def floors(data,points):
 boxes,_,planes=data
 h=deck(points,planes)
 for _,_,_,ix,under,lo,hi,_ in intersections(points,boxes):
  ok=under & (hi<=.255)
  h[ix[ok]]=np.maximum(h[ix[ok]],hi[ok])
 return h
def surfaces(data):
 areas={
  'former_lot':(-74,-28.6,-128.75,-95),
  'public_road':(-51,-39,-106.9,-81),
  'door_to_v17':(-52,-34,-144,-140.06),
  'office_to_v17':(-38.4,-15.6,-131.94,-124.1),
  'east_branch':(-39,-28.6,-106.9,-101.75),
  'goods_receiving':(-39,-28.6,-95,-83),
  'supply_bay':(-74,-52,-95,-83)}
 out={}
 for name,(a,b,c,d) in areas.items():
  x=np.linspace(a+.012,b-.012,int((b-a)*10)+2)
  z=np.linspace(c+.012,d-.012,int((d-c)*10)+2)
  p=np.stack(np.meshgrid(x,z),axis=-1).reshape(-1,2)
  h=floors(data,p)
  miss=(h<.026)|~np.isfinite(h)
  out[name]=dict(total=len(p),below_surface=int(miss.sum()),examples=p[miss][:3].round(3).tolist())
 return out
def inspect(before,scene):
 data=setup(scene)
 old=surfaces(setup(before));new=surfaces(data)
 routes={
  'bay_to_V17':[(-42.1,-143.95),(-42.1,-127.35)],
  'stretcher':[(-42.1,-118.45),(-53.13,-118.45),(-53.13,-106.8)],
  'north_lane':[(-45.55,-128.21),(-45.55,-108.35),(-45,-105.75),(-45,-82.15)],
  'west_walk':[(-50.11,-106.57),(-50.11,-82.11)],
  'east_walk':[(-40.16,-106.56),(-40.16,-82.11)],
  'frontage':[(-41.75,-115.4),(-35.1,-110.8),(-35.1,-104.5),(-21.13,-104.5)],
  'depot':[(-42.1,-126),(-24,-126),(-24,-124.3)]}
 checks={}
 for name,path in routes.items():
  for dx in ((0.,-.95,.95) if name=='north_lane' else (0.,-.36,.36)):
   info=track(path,dx,*data,{})
   checks[name+' '+str(dx)]=info
 failed={k:v for k,v in checks.items() if any(v[l] for l in ('unsupported','obstructions','preset_review','high_steps_xz'))}
 print('local',len(checks),'to review',list(failed),str(list(failed.values())[:1])[:490])
 n=audit(scene,QA)
 b=run(scene)
 print('new exposed',[(k,row['below_surface']) for k,row in new.items()],'old',[(k,row['below_surface']) for k,row in old.items()])
 print('navigation',n['summary'],'building',b['failed'])
 assert all(not lane['high_steps_xz'] for route in n['routes'].values() for lane in route['lanes'])
 assert not n['beacon']['garage']['blockers'] and not n['beacon']['merge']['blockers']
 assert n['beacon']['market']['blockers']
 current={e['id']:e for e in scene}
 changed=[e['id'] for e in before if not unchanged(current[e['id']],e)]
 for e in before:
  if e.get('scripts'):assert eq(current[e['id']],e)
 assert len(scene)==len(before)
 return dict(areas_before=old,areas_after=new,local=checks,review=list(failed),nav=n,building_failures=b['failed'],changed=changed)
if __name__=='__main__':
 if sys.argv[1]=='--archive':
  from zipfile import ZipFile
  with ZipFile(next(p for p in (Q/'mcp.zip',QA/'StationYard'/'mcp.zip') if p.exists())) as z:
   result=inspect(json.loads(z.read('before.json')),json.loads(z.read('after.json')))
   assert result==json.loads(z.read('verification.json'))
 else:
  result=inspect(read('apron_before'),read(sys.argv[1]))
  write('apron_verified',result)
 if result['review'] or result['building_failures'] or any(result['nav']['summary'][k] for k in ('box_contacts','preset_contacts','unsupported')) or any(r['below_surface'] for r in result['areas_after'].values()):raise SystemExit(1)

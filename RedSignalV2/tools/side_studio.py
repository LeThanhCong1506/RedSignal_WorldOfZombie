"""MCP street-level survey for the continuation of the evacuation pass."""
from studio_v2 import D,read,write
from apron_studio import capture
from publish import scan,unchanged,eq,importpack,create,checkbounds,props
import time
KEY='RS55Sidewalk'
POSES=[
 ('westFront',[-56.2,1.84,-47.71],[3,354,0]),('drip',[-16.1,1.85,-56.47],[12,137,0]),
 ('louver',[-10.15,1.46,-55.78],[12,204,0]),('glass',[-7.36,1.87,-73.25],[14,18,0]),
 ('upper',[-8.48,14.3,-77.34],[2,0,0]),('westWall',[-18.92,2.03,-60.3],[7,122,0]),
 ('aidPath',[16.2,1.76,69.1],[4,256,0]),('hotelWide',[-5.86,2.46,-80.47],[-4,343,0]),
 ('lanternRear',[-9.3,2.3,-52.12],[-7,175,0]),('lanternWest',[-17.6,2.53,-61.97],[-5,119,0]),
 ('lanternEast',[-.2,2.21,-67.14],[-8,299,0]),('lanternHigh',[-14.27,9.44,-81.71],[-3,23,0]),
 ('bankBack',[-128.6,2.63,46.22],[-8,206,0]),('postEast',[140.65,2.02,-64.69],[-4,270,0]),
 ('clinic',[-32.84,1.86,17.63],[-4,359,0]),('clinicDetail',[-36.27,1.83,21.95],[3,37,0]),
 ('workshop',[-15.6,1.89,8.41],[-5,175,0]),('grocer',[-34.04,1.83,10.46],[-4,183,0]),
 ('access',[-45.6,2.12,-61.62],[-4,259,0]),('relay',[11.23,2.1,-48.19],[-4,5,0]),
 ('bankTop',[-134.71,7.6,11.6],[-5,8,0]),('postBack',[129.48,1.86,-75.42],[-3,6,0]),
 ('parkClose',[11.61,1.83,64.23],[8,314,0]),('parkWait',[-19.08,1.79,56.78],[9,26,0]),
 ('rx',[-111.82,1.823,-50.62],[4,173,0]),('rxSide',[-106.4,1.862,-53.11],[9,230,0]),
 ('press',[-107.8,1.852,7.27],[5,186,0]),('pressSide',[-113.37,1.84,4.71],[9,125,0]),
 ('court',[26.54,1.826,93.46],[5,5,0]),('courtSide',[31.64,1.81,95.47],[10,319,0]),
 ('m01Wait',[5.87,1.74,-6.02],[9,80,0]),('m12Wait',[-14.32,1.77,56.43],[9,340,0]),
 ('cAid',[13.75,1.71,64.41],[6,296,0]), ('parkLine',[15.2,1.87,60.32],[4,318,0]),
 ('backdock',[-29.84,1.78,-82.4],[12,152,0]),('dockclose',[-27.3,1.71,-84.09],[17,177,0]),
 ('servicecourt',[-63.4,1.77,-106.05],[11,210,0]),('reliefclose',[-69.8,1.55,-108.15],[13,132,0]),
 ('lantern',[-7.6,1.83,-78.13],[2,352,0]),('eastPost',[131.3,1.78,-50.5],[5,191,0]),
 ('bank',[-132.48,1.82,18.31],[2,4,0]),('hotelSide',[-14.37,1.84,-74.4],[4,53,0]),
 ('queueClose',[127.1,1.95,-54.8],[12,132,0]),('union',[-126.42,1.85,22.63],[8,306,0]),
 ('ground',[-21.35,1.83,-106],[11,320,0]),('junction',[-22,24,14],[89.998,0,0]),
 ('recheck',[-3.62,1.84,16.6],[11,8,0]),('cab',[-45.8,2.33,-97.58],[17,38,0])]
def run(s,cmd,*args):
 if cmd in ('rebuild','reimport'):
  from install import execute
  lib=read(KEY+'_lib')
  assert read('side_build')['success']
  before=s.call('game-console-get-logs',category='resource',limit=200)
  write('side_before_'+cmd,before)
  if cmd=='reimport':
   print(str(s.call('asset-refresh',targets=[lib['fbx'],lib['png'],lib['material']]))[:130],flush=True)
   time.sleep(3)
  info=s.call('asset-get',assetId=lib['fbx'],withEntities='false')
  write('side_fbx_'+cmd,info)
  execute(s,'build',['side_'+cmd])
  assert read('side_'+cmd+'_build')['success']
  after=s.call('game-console-get-logs',category='resource',limit=200)
  write('side_after_'+cmd,after)
  old=max([e['id'] for e in before]+[-1])
  print('new errors',[(e['id'],e['content'][-62:]) for e in after if e['id']>old and e['type']=='error'][:12])
  return
 if cmd=='hero':
  from outbreak_studio import poses
  names=('broad','patrol','barrier','jam','marketTurn','evac','park','railWide','cross','jamTop','close','south')
  return capture(s,'side_hero',[p for p in poses() if p[0] in names])
 if cmd in ('pre','trial','final','retry'):
  return capture(s,'side_'+cmd,[p for p in POSES if not args or p[0] in args])
 return mount(s,cmd)

def mount(s,cmd):
 from install import execute
 assert cmd in ('mount','refresh','verify')
 assert not read('side_qa_preview')['failed']
 base={e['id']:e for e in read('outbreak_reopen')}
 start=scan(s,'side_'+cmd+'_start')
 rows=read(KEY)
 assert all(i in start and unchanged(start[i],b) for i,b in base.items())
 assert all(e['name'] in {KEY+' '+q['name'] for q in rows} for i,e in start.items() if i not in base)
 assert all((D/'side_pre'/(n+'.png')).exists() for n,p,r in POSES)
 if cmd=='mount':
  lib=importpack(s,KEY)
  ids=create(s,KEY,lib,rows,start)
  write(KEY+'_ids',ids)
  s.save()
 else:
  lib=read(KEY+'_lib');ids=read(KEY+'_ids')
 if cmd!='verify':
  mat=s.call('asset-get',assetId=lib['material'])
  assert mat['paramValue']['_MainTex']['Texture']==lib['png']
  s.call('asset-save',assetId=lib['material'])
  s.call('asset-refresh',targets=[lib['png'],lib['material']])
  time.sleep(1)
  for j in range(0,len(ids),12):
   batch=list(ids)[j:j+12]
   try:s.update(batch,ActiveSelf=False)
   finally:s.update(batch,ActiveSelf=True,visible=True,materials=[lib['material']])
  time.sleep(1)
  s.save()
 current=scan(s,'side_mount')
 def validate(now):
  assert set(now)==set(base)|set(ids)
  assert all(unchanged(now[i],b) for i,b in base.items())
  for i,q in ids.items():
   assert eq(now[i],props(q,lib)) and now[i]['visible'] and now[i]['ActiveSelf'],q['name']
   assert all(c['enable'] for c in now[i]['colliders'])
   checkbounds(s,i,q)
 validate(current)
 execute(s,'build',['side'])
 assert read('side_build')['success']
 assert s.call('asset-open',assetId=s.id)['currentSceneAssetId']==s.id
 time.sleep(2)
 validate(scan(s,'side_reopen'))
 print('side verified',len(ids),flush=True)
 views={q[0]:q for q in POSES}
 hero='lantern m01Wait rx clinic cAid junction servicecourt westFront lanternRear drip glass upper lanternWest lanternEast m12Wait eastPost bank backdock press court workshop recheck cab'.split()
 return capture(s,'side_final',[views[n] for n in hero]+[p for p in POSES if p[0] not in hero])

"""Studio MCP survey of the market checkout and surrounding fittings."""
from studio_v2 import D,read,write,vec
from publish import eq,scan,unchanged,checkbounds,importpack
from apron_studio import capture
import time

def run(s,cmd,*args):
 if cmd=='pre':
  state=s.call('camera-get-state')
  print('camera',state,flush=True)
  poses=[('user',[state['position'][c] for c in 'xyz'],[state['rotation'][c] for c in 'xyz']),
   ('plan',[-18.15,3.64,-97],[89.999,90,0]),
   ('side',[-21.32,1.73,-97.04],[12,90,0]),
   ('north',[-19.86,1.82,-94.33],[17,146,0]),
   ('till',[-17.04,1.92,-97.11],[34,279,0]),
   ('entry',[-20.22,1.8,-99.48],[15,42,0]),
   ('low',[-19.85,.91,-96.39],[2,104,0]),
   ('door',[-20.8,1.79,-101.9],[5,8,0]),
   ('aisle',[-20.68,1.78,-93.02],[8,180,0]),
   ('wall',[-21.43,1.87,-94.5],[9,270,0]),
   ('shelf',[-23.14,1.33,-97.76],[8,273,0]),
   ('cooler',[-20.9,1.73,-91.56],[8,92,0]),
   ('back',[-20.55,1.84,-90.26],[10,38,0])]
  write('till_poses',poses)
  capture(s,'till_pre',poses)
  b={}
  for e in read('till_before'):
   if e['name'] in ('Cash terminal','Cash counter','Stock aisle','Grocer shelving','Delivery cartons','Market pallet returns'):
    b[e['id']]=s.call('asset-entity-get-bounding-box',assetId=s.id,entityId=e['id'])['boundingBox']
    write('till_bounds',b)
  print('counter and terminal',b['Kv7HjsBw'],b['qjs3p06U'])
  return
 if cmd in ('trial','fix','final'):
  return capture(s,'till_'+cmd,[p for p in read('till_poses') if not args or p[0] in args])
 return mount(s,cmd)

def mount(s,cmd):
 from till_build import KEY,RETAIL
 assert cmd in ('mount','reopen','check','rebind')
 base={e['id']:e for e in read('till_before')}
 target=read(KEY+'_mapping')
 groups={q['name']:q for q in read(KEY)}
 edits=read(KEY+'_edits')
 now=scan(s,'till_'+cmd+'_start')
 assert set(now)==set(base)
 lib=importpack(s,KEY) if cmd=='mount' else read(KEY+'_lib')
 for i,name in target.items():
  edits[i]=dict(mesh=lib['meshes'][name])
  if i==RETAIL:edits[i]['colliders']=groups[name]['colliders']
 expected={i:{**b,**edits.get(i,{})} for i,b in base.items()}
 if cmd=='rebind':
  assert all(unchanged(now[e['id']],e) for e in read('till_mount'))
 else:
  for i,e in expected.items():
   assert unchanged(now[i],e) or (cmd=='mount' and unchanged(now[i],base[i])),i
 if cmd in ('mount','rebind'):
  for i,patch in edits.items():
   assert not base[i]['scripts']
   if not eq(now[i],patch):s.update(i,**patch)
  # A successful mesh update may report valid bounds while leaving the
  # renderer blank. Bind the original atlas again on each individual mesh.
  for i in target:
   try:
    s.update(i,ActiveSelf=False)
    time.sleep(.9)
   finally:s.update(i,ActiveSelf=True,visible=True,materials=base[i]['materials'])
  time.sleep(1.4)
  for i in edits:
   info=s.call('asset-entity-get',assetId=s.id,entityId=i)
   assert unchanged(info,expected[i]),(i,info)
  for i,name in target.items():checkbounds(s,i,groups[name])
  s.save()
 elif cmd=='reopen':
  assert read('till_build')['success']
  assert all(unchanged(now[e['id']],e) for e in read('till_rebind' if (D/'till_rebind.json').exists() else 'till_mount'))
  assert s.call('asset-open',assetId=s.id)['currentSceneAssetId']==s.id
  time.sleep(2)
 result=scan(s,'till_'+cmd)
 assert set(result)==set(base)
 for i,e in expected.items():assert unchanged(result[i],e),i
 for i,name in target.items():
  checkbounds(s,i,groups[name])
  assert result[i]['collidable']==base[i]['collidable']
 assert all(c['enable'] for c in result[RETAIL]['colliders'])
 write('till_'+cmd+'_bounds',{i:s.call('asset-entity-get-bounding-box',assetId=s.id,entityId=i)['boundingBox'] for i in read('till_bounds')})
 print('checked',len(edits),'objects, no population change',flush=True)
 if cmd=='mount':run(s,'trial','user','entry','till','side','aisle','wall','back','north','low')
 if cmd=='rebind':run(s,'fix','user','entry','till','side','wall','back','north')
 if cmd=='reopen':run(s,'final')

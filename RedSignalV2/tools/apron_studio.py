"""MCP-only yard survey, using fixed camera positions for the follow-up."""
from studio_v2 import D,read,write,vec
from publish import eq,unchanged,scan
import time
POSES=[
 ('angle',[-33,18,-82],[26,202,0]),
 ('north',[-44,55,-114],[89.999,0,0]),
 ('area',[-45,85,-125],[89.999,0,0]),
 ('garage',[-42.1,1.86,-143.22],[5,1,0]),
 ('island',[-43,2,-122.8],[7,-11,0]),
 ('road',[-18,2.3,-110],[3,265,0]),
 ('back',[-45,2,-99.4],[3,184,0]),
 ('tent',[-69.6,2.3,-110.2],[5,98,0]),
 ('zebra',[-42.5,2,-129],[6,182,0]),
 ('bays',[-50.4,7,-124],[26,352,0]),
 ('junction',[-29,6,-101],[24,225,0]),
 ('west',[-68,6,-138],[14,72,0])]
def capture(s,folder,poses):
 old=s.call('camera-get-state');write(folder+'_camera',old)
 write(folder+'_poses',poses)
 try:
  for n,p,r in poses:
   if (D/folder/(n+'.png')).exists():continue
   s.call('camera-set-state',position=vec(*p),rotation=vec(*r))
   time.sleep(.42);s.photo(folder+'/'+n,1120,760)
   print(folder,n,flush=True)
 finally:
  s.call('camera-set-state',**old)
  assert eq(s.call('camera-get-state'),old,.0005)
def run(s,mode):
 if mode=='before':
  orig=s.call('camera-get-state');print('camera',orig,flush=True)
  s.photo('apron_pre/current',1120,760)
  info={}
  for e in read('apron_before'):
   if e['name'] in ('Triage tent','Supply pallet','Station yard fence','Survivor arrival') or e['id']=='rvtt09St':
    try:info[e['id']]=s.call('asset-entity-get-bounding-box',assetId=s.id,entityId=e['id'])['boundingBox']
    except Exception as err:print(e['name'],str(err)[:60])
  write('apron_bounds',info)
  poses=[('current',list(orig['position'][i] for i in 'xyz'),list(orig['rotation'][i] for i in 'xyz'))]+POSES
  capture(s,'apron_pre',poses)
 elif mode=='flags':
  base={e['id']:e for e in read('apron_before')}
  points=[e for e in base.values() if e.get('ugcType')=='SpawnBox']
  assert len(points)==3
  for e in points:
   assert e['ActiveSelf'] and e['position']['z']==-153.2
   assert unchanged(s.call('asset-entity-get',assetId=s.id,entityId=e['id']),e)
  ids=[e['id'] for e in points]
  try:
   s.update(ids,ActiveSelf=False)
   capture(s,'apron_flags_off',POSES[1:2])
  finally:s.update(ids,ActiveSelf=True)
  for e in points:
   s.update(e['id'],position=e['position'])
   assert unchanged(s.call('asset-entity-get',assetId=s.id,entityId=e['id']),e)
  capture(s,'apron_flags_on',POSES[1:2]+[('inside',[-43,2.79,-145],[8,180,0])])
 elif mode=='resync':
  for e in read('apron_before'):
   if e.get('ugcType')!='SpawnBox':continue
   i=e['id']
   assert unchanged(s.call('asset-entity-get',assetId=s.id,entityId=i),e)
   try:s.update(i,position=dict(e['position'],z=e['position']['z']+.025))
   finally:s.update(i,position=e['position'])
   assert unchanged(s.call('asset-entity-get',assetId=s.id,entityId=i),e)
  capture(s,'apron_sync',POSES[1:2]+[('inside',[-43,2.79,-145],[8,180,0])])
 elif mode=='checkview':
  base={e['id']:e for e in read('apron_post_saved')}
  stage=scan(s,'apron_view_start')
  assert stage.keys()==base.keys() and all(unchanged(stage[i],v) for i,v in base.items())
  assert not s.call('asset-save',assetId=s.id)['isDirty']
  saved=s.call('camera-get-state')
  try:
   refreshed=s.call('asset-refresh',targets=[s.id])
   print(str(refreshed)[:195],flush=True)
   assert s.call('asset-open',assetId=s.id)['currentSceneAssetId']==s.id
   time.sleep(2.1)
   again=scan(s,'apron_view_end')
   assert again.keys()==base.keys() and all(unchanged(again[i],v) for i,v in base.items())
   capture(s,'apron_review',read('apron_pre_poses')[:3])
  finally:s.call('camera-set-state',**saved)
 elif mode=='syncyard':
  from apron import TARGET
  from install import execute
  from publish import checkbounds
  expected={e['id']:e for e in read('apron_final_saved')}
  current=scan(s,'yard_sync_start')
  assert set(current)==set(expected) and all(unchanged(current[i],e) for i,e in expected.items())
  ids=[TARGET,'PiwMG6cd','JbXan9Tu']
  assert all(expected[i]['ActiveSelf'] and not expected[i]['scripts'] for i in ids)
  correct=read('apron_final_edits')
  # The preview retained the earlier drawables while loading. Resolve their original
  # and final references through the same live editor, then verify all saved fields.
  prev=read('apron_post_edits')
  for i in ids:
   try:
    s.update(i,**prev[i])
    time.sleep(.32)
   finally:
    s.update(i,**correct[i])
  time.sleep(1)
  try:
   s.update(ids,ActiveSelf=False)
   time.sleep(.72)
  finally:s.update(ids,ActiveSelf=True,visible=True)
  time.sleep(1)
  checkbounds(s,TARGET,read('RS45StationTrim')[0])
  for i in ids:assert unchanged(s.call('asset-entity-get',assetId=s.id,entityId=i),expected[i])
  s.save()
  execute(s,'build',['yard_ready'])
  assert read('yard_ready_build')['success']
  final=scan(s,'yard_ready_saved')
  assert set(final)==set(expected) and all(unchanged(final[i],e) for i,e in expected.items())
  capture(s,'yard_ready',read('apron_final_poses'))
 elif mode=='evidence':
  poses=read('apron_final_poses')
  capture(s,'apron_live',poses)
  base={e['id']:e for e in read('apron_final_saved')}
  post=scan(s,'apron_live_saved')
  assert set(post)==set(base)
  changed=[(i,v['name']) for i,v in base.items() if not unchanged(post[i],v)]
  print('post capture changes',changed[:10])
  for e in base.values():
   if e.get('scripts'):assert eq(post[e['id']],e)
 elif mode in ('mount','revise'):publish(s,mode)
 else:raise ValueError(mode)

def publish(s,mode):
 from apron import plan,KEY,TARGET
 from meridian_mount import load
 from publish import props,checkbounds
 from install import execute
 from navigation import audit,QA
 first=mode=='mount'
 label='apron_post' if first else 'apron_final'
 src=read('apron_before');base={v['id']:v for v in src}
 last=base if first else {e['id']:e for e in read('apron_post_saved')}
 live=scan(s,label+'_start')
 assert set(live)==set(base)
 assert base[TARGET]['materials']==[read('RS35District_lib')['material']]
 key=KEY if first else 'RS45StationTrim'
 q,=read(key)
 edits=plan(src)
 assert not any(base[i].get('scripts') for i in [TARGET]+list(edits))
 virtual=[dict(e,**({'colliders':q['colliders']} if e['id']==TARGET else edits.get(e['id'],{}))) for e in src]
 stats=audit(virtual,QA)['summary']
 assert not any(stats[k] for k in ('unsupported','box_contacts','preset_contacts'))
 for i,e in last.items():
  if i not in edits and i!=TARGET:assert unchanged(live[i],e),(i,e['name'])
 lib=load(s,key,[q],base[TARGET]['materials'][0])
 edits[TARGET]=props(q,lib)
 write(label+'_edits',edits)
 for i,e in last.items():
  assert unchanged(live[i],e) or (i in edits and unchanged(live[i],dict(base[i],**edits[i]))),(i,e['name'])
 for i,p in edits.items():
  if not eq(live[i],p):
   s.update(i,**p)
   print('updated',i,base[i]['name'],flush=True)
 time.sleep(1)
 if not first:
  ids=[i for i,v in base.items() if v.get('ugcType')=='SpawnBox']
  assert len(ids)==3 and all(base[i]['visible'] for i in ids)
  try:
   s.update(ids,visible=False)
   time.sleep(.5)
  finally:s.update(ids,visible=True)
  try:
   s.update(TARGET,ActiveSelf=False)
   time.sleep(.68)
  finally:s.update(TARGET,ActiveSelf=True,visible=True,materials=base[TARGET]['materials'])
 def verify(scene):
  assert set(scene)==set(base)
  for i,v in base.items():
   assert unchanged(scene[i],dict(v,**edits.get(i,{}))),(i,v['name'])
   if v.get('scripts'):
    assert eq(scene[i],v),v['name']
  checkbounds(s,TARGET,q)
 verify(scan(s,label+'_check'))
 s.save()
 execute(s,'build',[label])
 assert read(label+'_build')['success']
 assert s.call('asset-open',assetId=s.id)['currentSceneAssetId']==s.id
 time.sleep(2)
 verify(scan(s,label+'_saved'))
 if not first:
  capture(s,label,read('apron_pre_poses')+[
    ('stretch',[-50.1,1.84,-118.96],[6,-24,0]),
    ('northEnd',[-45,8,-81.1],[23,180,0]),
    ('sidewalk',[-42.1,1.78,-126],[5,87,0]),
    ('inner',[-43,2.79,-145],[8,180,0])])
  return
 # Rebind the renderer after switching a submesh. Serialized properties stay identical.
 try:
  s.update(TARGET,ActiveSelf=False)
  time.sleep(.68)
 finally:s.update(TARGET,ActiveSelf=True,visible=True,materials=base[TARGET]['materials'])
 time.sleep(.9)
 assert unchanged(s.call('asset-entity-get',assetId=s.id,entityId=TARGET),dict(base[TARGET],**edits[TARGET]))
 s.save()
 capture(s,label,read('apron_pre_poses'))

"""MCP editor transactions and same-position rechecks of the station junction."""
from studio_v2 import D,read,write,vec
from publish import scan,eq,unchanged,importpack,props,checkbounds,create
from apron_studio import capture
import time
def run(s,cmd,*args):
 if cmd=='returns':
  key='RS49Returns';lib=importpack(s,key);qs=read(key)
  now=scan(s,'junction_returns_before')
  base={v['id']:v for v in read('junction_before')}
  oldlib=read('RS49Junction_lib')
  parts=read('junction_ids')
  old={i:q for i,q in parts.items() if q['name'] in lib['meshes']}
  assert len(old)==2
  for i,q in old.items():
   assert i not in base and not now[i]['scripts'] and eq(now[i],props(q,oldlib))
   assert now[i]['name']=='RS49Junction '+q['name'] and all(e.get('parentId')!=i for e in now.values())
   assert eq(q['colliders'],next(v['colliders'] for v in qs if v['name']==q['name']))
  new=create(s,key,lib,qs,now)
  for i,q in new.items():
   checkbounds(s,i,q)
   assert eq(s.call('asset-entity-get',assetId=s.id,entityId=i),props(q,lib))
  # Only retire the two temporary preview parts authored in this same pass.
  write('junction_returns_ids',new)
  for i in old:
   s.call('asset-entity-remove',assetId=s.id,entityId=i)
  try:s.update(list(new),ActiveSelf=False)
  finally:s.update(list(new),ActiveSelf=True,visible=True)
  s.save()
  post=scan(s,'junction_returns')
  assert set(post)==(set(now)-set(old))|set(new)
  assert all(unchanged(post[i],e) for i,e in now.items() if i not in old)
  assert all(eq(post[i],props(q,lib)) and post[i]['ActiveSelf'] for i,q in new.items())
  print('second pass verified',len(new),flush=True)
  run(s,'detail','user','cross','parking','left')
  return
 if cmd in ('mount','reopen','confirm'):
  key='RS49Junction'
  before={e['id']:e for e in read('junction_before')}
  edits=read(key+'_edits');qs=read(key)
  if cmd=='mount':
   lib=importpack(s,key)
   now=scan(s,'junction_start')
   for i in edits:
    assert not before[i].get('scripts') and (unchanged(now[i],before[i]) or unchanged(now[i],{**before[i],**edits[i]})),i
   created=create(s,key,lib,qs,now)
   for i,q in created.items():checkbounds(s,i,q)
   write('junction_ids',created)
   hide=[i for i,v in edits.items() if v.get('ActiveSelf')==False]
   for i,v in edits.items():
    if i not in hide:s.update(i,**v)
   s.update(hide,ActiveSelf=False)
   try:s.update(list(created),ActiveSelf=False)
   finally:s.update(list(created),ActiveSelf=True,visible=True)
   s.save()
  else:
   created=read('junction_ids');lib=read(key+'_lib')
   if (D/'junction_returns_ids.json').exists():
    lib['meshes'].update(read('RS49Returns_lib')['meshes'])
    new=read('junction_returns_ids')
    created={i:q for i,q in created.items() if q['name'] not in {v['name'] for v in new.values()}}
    created.update(new)
   if cmd=='reopen':
    assert read('junction_build')['success']
    live=scan(s,'junction_reopen_before')
    assert set(live)==set(before)|set(created)
    assert all(unchanged(live[i],{**v,**edits.get(i,{})}) for i,v in before.items())
    assert s.call('asset-open',assetId=s.id)['currentSceneAssetId']==s.id
    time.sleep(2)
  post=scan(s,'junction_'+cmd)
  assert set(post)==set(before)|set(created)
  for i,v in before.items():assert unchanged(post[i],{**v,**edits.get(i,{})}),i
  for i,q in created.items():
   assert eq(post[i],props(q,lib)) and post[i]['ActiveSelf'] and post[i]['visible'],i
   checkbounds(s,i,q)
  print('verified',len(created),'groups',len(edits),'edits',flush=True)
  if cmd=='mount':run(s,'check','user','map','cross','bay','gate','approach')
  if cmd=='reopen':run(s,'final')
  return
 if cmd in ('pre','check','final','detail'):
  if cmd=='pre':
   old=s.call('camera-get-state')
   pp=[('user',[old['position'][k] for k in 'xyz'],[old['rotation'][k] for k in 'xyz']),
    ('angle',[-34,21,-147],[37,334,0]),('map',[-47,49,-119],[89.999,0,0]),
    ('cross',[-45,25,-134],[89.999,0,0]),('view',[-45,2,-135],[6,0,0]),
    ('south',[-44,2,-88],[6,182,0]),('street',[-23,2.05,-136],[6,270,0]),
    ('gate',[-42.1,1.86,-143.3],[6,0,0]),('bay',[-46,13,-122],[53,341,0]),
    ('west',[-65,18,-144],[40,39,0]),('left',[-76,21,-131],[89.999,0,0]),
    ('parking',[-61,2,-134],[6,40,0]),('approach',[-45,31,-101],[89.999,0,0]),
    ('east',[-35,1.87,-126],[7,277,0])]
   write('junction_angles',pp)
  pp=read('junction_angles')
  if args:pp=[q for q in pp if q[0] in args]
  capture(s,'junction_'+cmd,pp);return
 raise ValueError(cmd)

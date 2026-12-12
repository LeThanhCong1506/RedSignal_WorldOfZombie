"""Map-wide inspection and installation via the editor's public tools."""
from studio_v2 import D,read,write,vec
from publish import eq,scan,unchanged,create,checkbounds,props,importpack
import time
def survey(s):
 src=read('ultra_before')
 ids=(146,148,86,88,3,5,119,8,100,35)
 lst=[v for v in src if v.get('itemId') in ids or v['name'] in ['Coconut canopy and trunk','Broadleaf hedge foliage']]
 first=[next(e for e in lst if e.get('itemId')==j) for j in ids]
 b=read('ultra_bounds') if (D/'ultra_bounds.json').exists() else {}
 for e in first+lst:
  i=e['id']
  if i not in b:
   b[i]=s.call('asset-entity-get-bounding-box',assetId=s.id,entityId=i)['boundingBox']
   if len(b)%10==0:
    write('ultra_bounds',b);print('bounds',len(b),flush=True)
 write('ultra_bounds',b)
 print('surveyed',len(b),flush=True)
def run(s,cmd,*args):
 if cmd=='access':
  from ultra_access import mount
  return mount(s)
 if cmd=='render':
  k='RS47Paint';lib=read(k+'_lib');qs=read(k)
  live=scan(s,'ultra_render_before')
  old={e['name']:e for e in read('ultra_reopened')}
  rep={}
  for q in qs:
   e=old['RS46Street '+q['name']]
   assert eq(live[e['id']],props(q,lib)) and not e['scripts'] and not e['colliders']
   rep[e['id']]=q
  new=create(s,k,lib,qs,live)
  for i,q in new.items():checkbounds(s,i,q)
  s.update(list(rep),ActiveSelf=False)
  try:s.update(list(new),ActiveSelf=False)
  finally:s.update(list(new),ActiveSelf=True,visible=True)
  s.save()
  after=scan(s,'ultra_render')
  for i,q in new.items():assert eq(after[i],props(q,lib)) and after[i]['ActiveSelf']
  assert all(not after[i]['ActiveSelf'] for i in rep)
  write('ultra_replaced',list(rep))
  return
 if cmd=='reload':
  before={e['id']:e for e in read(args[0] if args else 'ultra_final')}
  live=scan(s,'ultra_reload_before')
  assert set(live)==set(before) and all(unchanged(live[i],v) for i,v in before.items())
  assert read('ultra_build')['success']
  assert s.call('asset-open',assetId=s.id)['currentSceneAssetId']==s.id
  time.sleep(2)
  final=scan(s,'ultra_reopened' if not args else 'ultra_delivery')
  assert set(final)==set(before)
  for i,v in before.items():assert unchanged(final[i],v),i
  print('reopened',len(final),'entities matched')
  return
 if cmd=='bases':
  import re
  base={e['id']:e for e in read('RS47Kerb_checked')}
  live=scan(s,'ultra_bases_before')
  assert all(unchanged(live[i],e) for i,e in base.items())
  byname={e['name']:e for e in live.values()};spec={}
  for label,x,z,b,h in [('West',-139,-42.9,-.02,.126),('East',139,-42.9,-.02,.126),('Station',-71.4,-107.5,.075,.129)]:
   n='RS47 Lamp block '+label
   ref=base['kNwiCk9x']
   props0=dict(position=vec(x,(b+h)/2,z),scale=vec(.46,h-b,.46),mesh=ref['mesh'],materials=ref['materials'],colliders=[],collidable=False)
   if n not in byname:
    res=s.call('asset-entity-create',assetId=s.id,type='MeshEntity',name=n,creationInfo={'mesh':props0['mesh']},**props0)
    i=re.search(r'[(]id: ([^)]+)[)]',str(res))[1]
   else:i=byname[n]['id']
   spec[i]=props0
   assert eq(s.call('asset-entity-get',assetId=s.id,entityId=i),props0)
   write('ultra_bases',spec)
  ids=[e['id'] for e in live.values() if e['name'].startswith(('RS47Kerb ','RS46Street Paint')) and e['visible'] and e['ActiveSelf']]
  try:s.update(ids,ActiveSelf=False)
  finally:s.update(ids,ActiveSelf=True,visible=True)
  s.save()
  now=scan(s,'ultra_final')
  assert all(unchanged(now[i],e) for i,e in base.items())
  assert all(eq(now[i],v) for i,v in spec.items())
  return
 if cmd=='fix':
  from ultra_fix import fix
  return fix(s)
 if cmd in ('recheck','hedge'):
  live=scan(s,'ultra_'+cmd+'_before')
  if cmd=='hedge':
   i='okm446HV';e=next(e for e in read('ultra_before') if e['id']==i)
   q=dict(position=vec(54.2,e['position']['y'],145.55))
   assert not e['scripts'] and (unchanged(live[i],e) or unchanged(live[i],{**e,**q}))
   s.update(i,**q);write('ultra_hedge_edits',{i:q})
  else:
   ids=[e['id'] for e in live.values() if e['name'].startswith(('RS46Street ','RS46Traffic ')) and e['ActiveSelf'] and e['visible']]
   assert len(ids)==27
   try:s.update(ids,ActiveSelf=False)
   finally:s.update(ids,ActiveSelf=True,visible=True)
  s.save()
  now=scan(s,'ultra_'+cmd+'_done')
  for i,e in live.items():
   if cmd=='hedge' and i=='okm446HV':e={**e,**q}
   assert unchanged(now[i],e),i
  return
 if cmd=='prepare':
  from ultra_finish import ensure,surfaces
  ensure(s,surfaces(read('ultra_before')).values());return
 if cmd=='pack':
  for k in args:
   if not (D/(k+'_lib.json')).exists():write(k+'_lib',{'material':read('RS35District_lib')['material']})
   lib=importpack(s,k)
   live=scan(s,k+'_live');qs=read(k)
   new=create(s,k,lib,qs,live)
   for i,q in new.items():checkbounds(s,i,q)
   s.save();after=scan(s,k+'_checked')
   for i,q in new.items():assert eq(after[i],props(q,lib),.001),i
   print('verified',k,len(new),flush=True)
  return
 if cmd=='bounds':return survey(s)
 if cmd in ('testcoat','finish','plant'):
  import collections
  base={e['id']:e for e in read('ultra_before')}
  if cmd=='plant':
   from ultra_ground import plan
   patches,report=plan(list(base.values()),read('ultra_bounds'))
   write('ultra_trees',report)
  else:
   from ultra_finish import ensure,surfaces
   cover=surfaces(list(base.values()),cmd=='testcoat')
   mats=ensure(s,cover.values())
   patches={i:dict(materials=[mats[k]]) for i,k in cover.items()}
  write('ultra_'+cmd+'_edits',patches)
  prev=read('ultra_testcoat_edits') if (D/'ultra_testcoat_edits.json').exists() else {}
  if cmd=='finish':
   for i in set(prev)-set(patches):patches[i]=dict(materials=base[i]['materials'])
  live=scan(s,'ultra_'+cmd+'_live')
  buckets=collections.defaultdict(list)
  for i,q in patches.items():
   if eq(live[i],q):continue
   assert unchanged(live[i],base[i]) or unchanged(live[i],{**base[i],**prev.get(i,{})}),(i,live[i]['name'])
   assert not base[i].get('scripts')
   buckets[str(q)].append(i)
  for batch in buckets.values():
   for j in range(0,len(batch),24):s.update(batch[j:j+24],**patches[batch[0]])
  if cmd!='testcoat':s.save()
  final=scan(s,'ultra_'+cmd+'_done')
  for i,q in patches.items():assert unchanged(final[i],{**base[i],**q}),i
  print('checked',len(patches),'in',len(buckets),'batches')
  return
 if cmd=='materials':
  from ultra_views import data
  ar,rd=data()
  by={e['id']:e for e in read('ultra_before')}
  out={}
  for i in [rd[k].mesh for k in ['M01','M06','M07','M09','M10','M11','V11','V17','V01']]+['IaNPMkhZ']+[j for j in ar['surfaces'] if 'Pavement' in ar['surfaces'][j]['name']][:12]:
   if i not in by:continue
   mid=by[i]['materials'][0];m=s.call('asset-get',assetId=mid)
   tex=m['paramValue'].get('_MainTex',{}).get('Texture')
   out[i]=[m,s.call('asset-get',assetId=tex) if tex else {}]
   write('ultra_surface',out)
  return
 if cmd in ('pre','post','pilot','review','retake','detail','saved'):
  from ultra_views import poses
  folder='ultra_'+cmd
  pp=[p for p in poses() if not args or p[0] in args]
  old=s.call('camera-get-state');write(folder+'_camera',old);write(folder+'_poses',pp)
  try:
   for n,p,r in pp:
    if (D/folder/(n+'.png')).exists():continue
    s.call('camera-set-state',position=vec(*p),rotation=vec(*r))
    time.sleep(.24);s.photo(folder+'/'+n,960,610)
    print(folder,n,flush=True)
  finally:
   s.call('camera-set-state',**old)
   assert eq(s.call('camera-get-state'),old,.0005)
  return
 raise ValueError(cmd)

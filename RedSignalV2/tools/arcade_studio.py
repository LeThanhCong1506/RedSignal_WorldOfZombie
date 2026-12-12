"""Background Studio operations for the Corner Market arcade."""
from studio_v2 import read,write,D,vec
from apron_studio import capture
from publish import eq,scan,unchanged,props,create,checkbounds,importpack
import time
def run(s,cmd,*args):
 if cmd=='tie':
  from arcade_return import KEY
  now=scan(s,'arcade_tie_start')
  assert set(now)=={e['id'] for e in read('arcade_mount')}
  assert all(unchanged(now[e['id']],e) for e in read('arcade_mount'))
  lib=importpack(s,KEY)
  ids=create(s,KEY,lib,read(KEY),now)
  write(KEY+'_ids',ids)
  s.save()
  post=scan(s,'arcade_tie')
  assert set(post)==set(now)|set(ids) and all(unchanged(post[i],v) for i,v in now.items())
  for i,q in ids.items():
   assert eq(post[i],props(q,lib)) and post[i]['ActiveSelf']
   checkbounds(s,i,q)
  return run(s,'review','user','landing','side','end','corner','return','kerb')
 if cmd=='corner':
  add=[('corner',[-11.35,22,-120.4],[89.999,90,0]),('return',[-10,1.89,-130.3],[7,358,0]),
       ('kerb',[-9.1,1.3,-103.35],[24,90,0])]
  views=read('arcade_views')
  views+=[p for p in add if p[0] not in {q[0] for q in views}]
  write('arcade_views',views)
  return capture(s,'arcade_pre',views)
 if cmd=='extra':
  views=read('arcade_views')
  add=[('plan',[-22,75,-99],[89.999,90,0]), ('walk',[-19,12,-104],[89.999,90,0]),
       ('end',[-4,14,-103.35],[89.999,90,0]),('approach',[-21,1.89,-103.36],[7,90,0]),
       ('landing',[-2,1.5,-104],[15,276,0]),('west',[-32,14,-93],[89.999,90,0]),
       ('side',[-11,2,-89],[9,196,0]),('frontage',[-27,2.1,-107.85],[7,38,0])]
  views+=[p for p in add if p[0] not in {q[0] for q in views}]
  write('arcade_views',views)
  return capture(s,'arcade_pre',views)
 if cmd=='pre':
  state=s.call('camera-get-state')
  print('camera',state,flush=True)
  views=[('user', [state['position'][e] for e in 'xyz'],[state['rotation'][e] for e in 'xyz']),
   ('oblique',[-58,13,-96],[19,90,0]),('top',[-23,37,-98],[89.999,90,0]),
   ('front',[-33,1.82,-104.5],[4,90,0]),('port',[-12,2,-104.5],[7,270,0]),
   ('shop',[-21,1.86,-106.4],[5,0,0]),('inside',[-21,1.86,-95.8],[6,179,0]),
   ('rear',[-21,1.83,-81.3],[5,179,0]),('dock',[-31.3,2,-82.8],[11,111,0]),
   ('link',[-4.75,2,-104.25],[5,270,0]),('far',[-11,18,-104],[89.999,90,0]),
   ('tower',[-65,19,-102],[7,80,0])]
  write('arcade_views',views)
  return capture(s,'arcade_pre',views)
 if cmd in ('trial','final','review'):
  return capture(s,'arcade_'+cmd,[q for q in read('arcade_views') if not args or q[0] in args])
 return mount(s,cmd)

def mount(s,cmd):
 from arcade_build import KEY,MIX,BASE
 assert cmd in ('mount','reopen','check')
 old={e['id']:e for e in read('arcade_before')}
 edits=read(KEY+'_edits')
 assert not read('arcade_qa_preview')['errors']
 postmark='arcade_'+cmd
 first=scan(s,postmark+'_start')
 group,paving=read(KEY)
 assert all(i in first for i in old)
 additions=read('RS51Return_ids') if cmd!='mount' and (D/'RS51Return_ids.json').exists() else {}
 assert all(e['name']==KEY+' '+paving['name'] for i,e in first.items() if i not in old and i not in additions)
 lib=importpack(s,KEY) if cmd=='mount' else read(KEY+'_lib')
 edits[MIX]={'mesh':lib['meshes'][group['name']]}
 assert eq({**old[MIX],**edits[MIX]},props(group,lib))
 for i,b in old.items():
  assert unchanged(first[i],{**b,**edits.get(i,{})}) or (cmd=='mount' and unchanged(first[i],b)),i
 if cmd=='mount':
  ids=create(s,KEY,lib,[paving],first)
  write(KEY+'_ids',ids)
  for n,(i,patch) in enumerate(edits.items()):
   assert not old[i]['scripts']
   if not eq(first[i],patch):s.update(i,**patch)
   if n%25==0:print(n,'of',len(edits),flush=True)
  checkbounds(s,MIX,group)
  # The apron remains physical even with its old dark renderer off.
  assert s.call('asset-entity-get',assetId=s.id,entityId=BASE)['collidable']
  try:s.update([MIX,*ids],ActiveSelf=False)
  finally:s.update([MIX,*ids],ActiveSelf=True,visible=True)
  s.save()
 else:
  ids=read(KEY+'_ids')
  if cmd=='reopen':
   assert read('arcade_build')['success']
   assert set(first)==set(old)|set(ids)|set(additions)
   assert all(unchanged(first[v['id']],v) for v in read('arcade_tie' if additions else 'arcade_mount'))
   assert s.call('asset-open',assetId=s.id)['currentSceneAssetId']==s.id
   time.sleep(2)
 result=scan(s,postmark)
 assert set(result)==set(old)|set(ids)|set(additions)
 for i,q in additions.items():
  assert eq(result[i],props(q,read('RS51Return_lib'))) and result[i]['visible'] and result[i]['ActiveSelf']
  checkbounds(s,i,q)
 for i,v in old.items():assert unchanged(result[i],{**v,**edits.get(i,{})}),i
 for i,q in {**ids,MIX:group}.items():
  assert eq(result[i],props(q,lib)) and result[i]['visible'] and result[i]['ActiveSelf']
  checkbounds(s,i,q)
 print('verified',len(edits),'edits and',len(ids),'new pavement',flush=True)
 if cmd=='mount':run(s,'trial','user','front','rear','landing','end','inside','side','frontage','west','port')
 if cmd=='reopen':run(s,'final',*[q[0] for q in read('arcade_views') if q[0]!='top'])

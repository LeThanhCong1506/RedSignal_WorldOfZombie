"""Place a single shared interior atlas, preserving all existing entities."""
import time
from publish import unchanged,scan,read,create,checkbounds,importpack,props,eq,write
from install import execute
from inside_qa import shoot

def mount(s,k='RS42Inside'):
 base={e['id']:e for e in read('inside_before')}
 qs=read(k)
 names={k+' '+q['name'] for q in qs}
 def original(scene):
  changed=[i for i,e in base.items() if i not in scene or not unchanged(scene[i],e)]
  other=[e['name'] for i,e in scene.items() if i not in base and e['name'] not in names]
  assert not (changed or other),(changed[:5],other[:5])
 live=scan(s,k+'_start')
 original(live)
 check=read('inside_preflight')
 assert not check['review'] and check['preview']
 lib=importpack(s,k)
 added=create(s,k,lib,qs,live)
 def verify(scene):
  original(scene)
  assert len(scene)==len(base)+len(added)==len(base)+len(qs)
  for i,q in added.items():
   e=scene[i]
   assert eq(e,props(q,lib)) and e['visible'] and e['ActiveSelf'],(i,q['name'])
   checkbounds(s,i,q)
  print('checked preserved and new',len(base),len(added),flush=True)
 verify(scan(s,k+'_checking'))
 s.save()
 execute(s,'build',['fit'])
 assert read('fit_build')['success']
 assert s.call('asset-open',assetId=s.id)['currentSceneAssetId']==s.id
 time.sleep(2)
 verify(scan(s,'inside_saved'))
 write('inside_groups',{i:q['name'] for i,q in added.items()})
 shoot(s,'fit_after')

def finish(s,cmd='inspect',folder='fit_final'):
 lib=read('RS42Inside_lib')
 refs=read('RS35District_lib')
 groups=read('inside_groups')
 for bundle,label in ((lib,'new'),(refs,'reference')):
  mat=s.call('asset-get',assetId=bundle['material'])
  tex=s.call('asset-get',assetId=bundle['png'])
  assert mat['paramValue']['_MainTex']['Texture']==tex['id']
  write('inside_mat_'+label,mat);write('inside_tex_'+label,tex)
  print(label,mat['shader']['name'],mat['paramValue'],str(tex)[:380],flush=True)
 if cmd=='inspect':return
 if cmd=='rebind':
  return rebind_market(s,folder)
 before={e['id']:e for e in read('inside_saved')}
 if cmd=='trim':
  import filecmp
  from studio_v2 import D
  from marketinside import glass_fix
  key='RS43InteriorTrim'
  assert filecmp.cmp(D/'RS42Inside.png',D/(key+'.png'),shallow=False)
  assert not read('inside_preflight')['review']
  qs=read(key)
  f=key+'_lib'
  if not (D/(f+'.json')).exists():write(f,dict(material=lib['material'],png=lib['png']))
  lib2=importpack(s,key)
  assert lib2['material']==lib['material']
  glass,patch=glass_fix(read('inside_before'))
  edits={glass:patch}
  for i,name in groups.items():
   if name in lib2['meshes']:edits[i]=dict(mesh=lib2['meshes'][name])
  assert len(edits)==4
  live=scan(s,folder+'_pre')
  assert set(live)==set(before)
  for i,e in before.items():
   assert unchanged(live[i],e) or (i in edits and unchanged(live[i],dict(e,**edits[i]))),i
  for i,p in edits.items():
   if not eq(live[i],p):s.update(i,**p)
   before[i]=dict(before[i],**p)
   if 'mesh' in p:
    try:s.update(i,ActiveSelf=False)
    finally:s.update(i,ActiveSelf=True,visible=True,materials=[lib['material']])
    checkbounds(s,i,next(q for q in qs if q['name']==groups[i]))
  write(folder+'_edits',edits)
  print('Updated',len(edits),flush=True)
 for i in groups:
  e=s.call('asset-entity-get',assetId=s.id,entityId=i)
  assert unchanged(e,before[i]) and e['materials']==[lib['material']]
 if cmd=='refresh':
  print(s.call('asset-save',assetId=lib['material']),flush=True)
  print(str(s.call('asset-refresh',targets=[lib['png'],lib['material']]))[:280],flush=True)
  time.sleep(1)
  ids=list(groups)
  try:s.update(ids,ActiveSelf=False)
  finally:s.update(ids,ActiveSelf=True,visible=True,materials=[lib['material']])
  time.sleep(1)
  shoot(s,folder,'desk,atriumLift,shopCooler,garageDesk,ticket')
  return
 if cmd not in ('verify','trim'):raise ValueError(cmd)
 current=scan(s,folder+'_check')
 assert current.keys()==before.keys() and all(unchanged(current[i],e) for i,e in before.items())
 s.save()
 execute(s,'build',[folder])
 assert read(folder+'_build')['success']
 assert s.call('asset-open',assetId=s.id)['currentSceneAssetId']==s.id
 time.sleep(2)
 now=scan(s,folder+'_saved')
 assert now.keys()==before.keys() and all(unchanged(now[i],e) for i,e in before.items())
 allq=read('RS42Inside')
 if cmd=='trim':allq=read(key)+allq
 for i,n in groups.items():checkbounds(s,i,next(q for q in allq if q['name']==n))
 shoot(s,folder)

def rebind_market(s,folder):
 """Verify display separately from serialized mesh and bounds."""
 base={e['id']:e for e in read('fit_final_saved')}
 i=next(i for i,n in read('inside_groups').items() if n=='MarketFit')
 old=base[i]
 assert not old['scripts'] and not old['colliders']
 assert old['mesh']==read('RS43InteriorTrim_lib')['meshes']['MarketFit']
 assert unchanged(s.call('asset-entity-get',assetId=s.id,entityId=i),old)
 g=next(q for q in read('RS43InteriorTrim') if q['name']=='MarketFit')
 checkbounds(s,i,g)
 try:
  s.update(i,ActiveSelf=False)
  time.sleep(.65)
 finally:s.update(i,ActiveSelf=True,visible=True,materials=old['materials'])
 time.sleep(1.4)
 shoot(s,folder+'_test','shopS,shopN')
 assert unchanged(s.call('asset-entity-get',assetId=s.id,entityId=i),old)
 s.save()
 execute(s,'build',[folder])
 assert read(folder+'_build')['success']
 assert s.call('asset-open',assetId=s.id)['currentSceneAssetId']==s.id
 time.sleep(2)
 post=scan(s,folder+'_saved')
 assert post.keys()==base.keys() and all(unchanged(post[j],e) for j,e in base.items())
 checkbounds(s,i,g)
 shoot(s,folder,'shopN,shopE,shopS,shopW,shopU,Mentry,shopShelf,shopTill,shopCooler,atriumLift,board,garageDesk,skyDoor,desk,rearRoom,hallEast,southTurn')

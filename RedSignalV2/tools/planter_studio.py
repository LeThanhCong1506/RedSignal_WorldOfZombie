"""Fixed photo walks for the Rescue 07 kerb gardens, via Craftland MCP only."""
from apron_studio import capture
from studio_v2 import read,write,D
from publish import scan,unchanged,eq
POSES=[
 ('benchwide',[-24.09,13.6,-129.32],[89.999,0,0]),
 ('foot',[-26.46,.64,-126.31],[4,231,0]),
 ('entry',[-42.7,3.85,-127.2],[23,32,0]),
 ('mulch',[-39.86,1.20,-124.73],[34,35,0]),
 ('long',[-40.96,1.87,-124.86],[14,32,0]),
 ('longtop',[-38.62,7.7,-121],[89.999,90,0]),
 ('longside',[-35.24,1.72,-120.5],[21,261,0]),
 ('close',[-40.6,1.32,-122.5],[17,56,0]),
 ('seat',[-31.9,1.82,-127.0],[17,132,0]),
 ('seattop',[-24.09,8.9,-129.32],[89.999,0,0]),
 ('east',[-16.4,1.8,-132.2],[17,312,0]),
 ('sign',[-39.15,1.83,-97.22],[14,122,0]),
 ('west',[-64.8,1.74,-102.48],[11,307,0]),
 ('tent',[-54.2,1.82,-102.2],[14,320,0]),
 ('gate',[-42.1,1.86,-143.3],[6,0,0]),
 read('junction_angles')[0]]
def run(s,cmd,*args):
 if cmd=='compare':
  import time
  for key in ('RS50Garden','RS50Leaf'):
   lib=read(key+'_lib')
   for k in ('material','png'):
    info=s.call('asset-get',assetId=lib[k],withEntities='false')
    write(key+'_info_'+k,info);print(key,k,str(info)[:550],flush=True)
  i,=read('RS50Garden_ids')
  current=s.call('asset-entity-get',assetId=s.id,entityId=i)
  assert unchanged(current,next(v for v in read('garden_leaf') if v['id']==i))
  lib=read('RS50Leaf_lib')
  source=read('RS50Garden_lib')
  try:
   s.update(i,materials=[source['material']])
   time.sleep(1)
   capture(s,'garden_test1',[q for q in POSES if q[0]=='long'])
   s.update(i,mesh=source['meshes']['Leafbeds'])
   time.sleep(1)
   capture(s,'garden_test2',[q for q in POSES if q[0]=='long'])
  finally:
   s.update(i,materials=current['materials'],mesh=current['mesh'])
  return
 if cmd=='fresh':return fresh(s)
 if cmd in ('pre','review','finish','light','final'):
  poses=[p for p in POSES if not args or p[0] in args]
  return capture(s,'garden_'+cmd,poses)
 return install(s,cmd)

def fresh(s):
 """Replace only our current preview after the final renderer passes two image checks."""
 import time
 from publish import create,checkbounds,props
 import numpy as np
 from PIL import Image
 key='RS50Leaf'
 lib=read(key+'_lib')
 q,=read(key)
 i,=read('RS50Garden_ids')
 now=scan(s,'garden_fresh_before')
 reference={e['id']:e for e in read('garden_leaf')}
 existing=read(key+'_ids') if (D/(key+'_ids.json')).exists() else {}
 assert set(now)-set(existing)==set(reference) and all(unchanged(now[j],v) for j,v in reference.items())
 assert not now[i]['scripts'] and not now[i]['colliders'] and all(e.get('parentId')!=i for e in now.values())
 assert i not in {e['id'] for e in read('junction_reopen')}
 if existing:
  ids=existing
  assert all(eq(now[n],props(q,lib)) for n in existing)
 else:ids=create(s,key,lib,[q],now)
 j,=ids
 write(key+'_ids',ids)
 s.update(j,ActiveSelf=True,visible=True)
 s.update(i,ActiveSelf=False)
 try:
  # A material can report a bound texture while still sampling all white.
  # Validate a new binding and its rendered colour before retiring the preview.
  import shutil
  for trial in range(2):
   if trial:
    newtex=D/'RS50Root.png'
    shutil.copyfile(D/'RS50Leaf_reference.png',newtex)
    tex=s.call('asset-import',sourcePaths=[str(newtex)],directoryPath='Assets/RedSignal/Architecture/V2')['imported'][0]
    assert tex['assetType']=='texture'
    lib['png']=tex['id']
   mat=s.call('material-create',directoryPath='Assets/RedSignal/Architecture/V2',materialName='RS50Botanical'+str(trial),shaderId=read('surface')['shader']['id'],parameters={'_Color':'#FFFFFFFF','_Brightness':1.48,'_MainTex':{'textureId':lib['png']},'_CullMode':0})
   assert s.call('asset-get',assetId=mat['id'])['paramValue']['_MainTex']['Texture']==lib['png']
   lib['material']=mat['id']
   s.update(j,materials=[lib['material']])
   time.sleep(1)
   folder='garden_colour'+str(trial)
   capture(s,folder,[p for p in POSES if p[0] in ('long','longtop')])
   img=np.asarray(Image.open(D/folder/'longtop.png').convert('RGB'),float)
   if ((img[:,:,1]>img[:,:,2]+6)&(img[:,:,1]>img[:,:,0]+3)).sum()>5000:break
  write(key+'_lib',lib)
  for name in ('longtop','long'):
   pix=np.asarray(Image.open(D/folder/(name+'.png')).convert('RGB'),float)
   green=((pix[:,:,1]>pix[:,:,2]+6)&(pix[:,:,1]>pix[:,:,0]+3)).sum()
   print(name,green,flush=True)
   assert green>5000
  assert eq(s.call('asset-entity-get',assetId=s.id,entityId=j),props(q,lib))
  checkbounds(s,j,q)
 except Exception:
  s.update(i,ActiveSelf=True);s.update(j,ActiveSelf=False)
  raise
 s.call('asset-entity-remove',assetId=s.id,entityId=i)
 s.save()
 post=scan(s,'garden_fresh_post')
 assert set(post)==(set(now)-{i})|{j}
 assert all(unchanged(post[n],e) for n,e in now.items() if n not in (i,j))
 assert eq(post[j],props(q,lib)) and post[j]['ActiveSelf'] and post[j]['visible']

def install(s,cmd):
 from publish import importpack,props,checkbounds,create
 import time
 first='RS50Garden'
 key=first if cmd=='mount' else 'RS50Leaf'
 assert cmd in ('mount','leaf','reopen','check')
 base={v['id']:v for v in read('junction_reopen')}
 target=next(i for i,q in read('junction_returns_ids').items() if q['name']=='A49Campus')
 assert eq(base[target],props(read('RS49Returns')[0],read('RS49Returns_lib')))
 court,plants=read(first)
 if key!=first:plants=read(key)[0]
 if cmd in ('mount','leaf'):
  # Share the existing wall/sign atlas. Only the new foliage uses the double-sided shader setting.
  lib=read(key+'_lib') if (D/(key+'_lib.json')).exists() else {}
  if not lib.get('png'):
   tex=s.call('asset-import',sourcePaths=[str(D/(key+'.png'))],directoryPath='Assets/RedSignal/Architecture/V2')['imported'][0]
   assert tex['assetType']=='texture'
   lib['png']=tex['id'];write(key+'_lib',lib)
  if not lib.get('material'):
   mat=s.call('material-create',directoryPath='Assets/RedSignal/Architecture/V2',materialName=key+'_Leaf',shaderId=read('surface')['shader']['id'],parameters={'_Color':'#FFFFFFFF','_Brightness':1.52,'_MainTex':{'textureId':lib['png']},'_CullMode':0})
   lib['material']=mat['id'];write(key+'_lib',lib)
  lib=importpack(s,key)
 else:lib=read(key+'_lib')
 params=s.call('asset-get',assetId=lib['material'])['paramValue']
 print(params,flush=True)
 assert params['_MainTex']['Texture']==lib['png'] and params['_CullMode']==0
 before=scan(s,'garden_'+cmd+'_start')
 courtlib=read(first+'_lib')
 mesh=courtlib['meshes'][court['name']]
 expected={**base[target],'mesh':mesh}
 assert eq(expected,props(court,courtlib))
 assert all(unchanged(before[i],v) for i,v in base.items() if i!=target)
 assert unchanged(before[target],expected) or unchanged(before[target],base[target])
 assert all(before[i]['name'] in (first+' Leafbeds',key+' Foliage50') for i in set(before)-set(base))
 if cmd=='mount':
  ids=create(s,key,lib,[plants],before)
  write(key+'_ids',ids)
  s.update(target,mesh=mesh)
  try:s.update([target,*ids],ActiveSelf=False)
  finally:s.update([target,*ids],ActiveSelf=True,visible=True)
  assert unchanged(s.call('asset-entity-get',assetId=s.id,entityId=target),expected)
  checkbounds(s,target,court)
  s.save()
 else:
  i=next(iter(read((key if cmd in ('reopen','check') else first)+'_ids')))
  ids={i:plants}
  assert not before[i]['scripts'] and before[i]['colliders']==[]
  if cmd=='leaf':
   old={e['id']:e for e in read('garden_shade' if (D/'garden_shade.json').exists() else 'garden_mount')}
   assert set(before)==set(old) and all(unchanged(before[n],e) for n,e in old.items() if n!=i)
   p=props(plants,lib)
   assert unchanged(before[i],old[i]) or eq(before[i],p)
   s.update(i,mesh=p['mesh'],materials=p['materials'])
   try:s.update(i,ActiveSelf=False)
   finally:s.update(i,ActiveSelf=True,visible=True)
   assert eq(s.call('asset-entity-get',assetId=s.id,entityId=i),p)
   checkbounds(s,i,plants)
   s.save()
  if cmd=='reopen':
   assert read('garden_build')['success'] and unchanged(before[target],expected)
   assert set(before)==set(base)|set(ids) and all(unchanged(before[e['id']],e) for e in read('garden_fresh_post'))
   assert s.call('asset-open',assetId=s.id)['currentSceneAssetId']==s.id
   time.sleep(2)
 after=scan(s,'garden_'+cmd)
 assert set(after)==set(base)|set(ids)
 assert all(unchanged(after[i],expected if i==target else v) for i,v in base.items())
 assert all(eq(after[i],props(q,lib)) and after[i]['ActiveSelf'] and after[i]['visible'] for i,q in ids.items())
 for i,q in {target:court,**ids}.items():checkbounds(s,i,q)
 print('verified',len(base),'originals with court mesh replacement and',len(ids),'nonblocking group',flush=True)
 if cmd=='mount':run(s,'review','long','longtop','close','seat','entry','mulch','sign','foot','benchwide')
 if cmd=='leaf':run(s,'light','long','longtop','seat','close')
 if cmd=='reopen':
  import numpy as np
  from PIL import Image
  capture(s,'garden_leaf_reload',[q for q in POSES if q[0] in ('long','longtop')])
  pix=np.asarray(Image.open(D/'garden_leaf_reload/longtop.png').convert('RGB'),float)[314:447,179:947]
  coverage=((pix[:,:,1]>pix[:,:,2]+6)&(pix[:,:,1]>pix[:,:,0]+3)).mean()
  print('leaf pixels',coverage,flush=True)
  assert coverage>.11, 'Empty vegetation renderer after reload'
  run(s,'final')

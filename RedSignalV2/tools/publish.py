"""Stage FBX resources and check editor state before switching over."""
from studio_v2 import read,write,D,vec
import re,time,math,sys
def eq(x,y,eps=.00025):
 if isinstance(y,dict):return isinstance(x,dict) and all(k in x and eq(x[k],v,eps) for k,v in y.items())
 if isinstance(y,list):return isinstance(x,list) and len(x)==len(y) and all(eq(u,v,eps) for u,v in zip(x,y))
 if isinstance(y,(int,float)) and not isinstance(y,bool):return isinstance(x,(int,float)) and abs(x-y)<eps
 return x==y
def unchanged(x,b):
 return eq(x,{k:b[k] for k in ('id','name','entityType','position','parentId','rotation','scale','materials','mesh','scripts','colliders','visible','ActiveSelf') if k in b})
def importpack(s,k):
 f=k+'_lib';lib=read(f) if (D/(f+'.json')).exists() else {}
 if k=='RS37Returns':lib['material']=read('RS35District_lib')['material']
 for ext in ['fbx','png']:
  path=D/(k+'.'+ext)
  if path.exists() and not lib.get(ext):
   entry=s.call('asset-import',sourcePaths=[str(path)],directoryPath='Assets/RedSignal/Architecture/V2')['imported'][0]
   print(ext,entry.get('name'),entry['id'],flush=True)
   assert entry['assetType']==('fbx' if ext=='fbx' else 'texture'),entry
   lib[ext]=entry['id'];write(f,lib)
 if not lib.get('meshes'):
  result=s.call('asset-get',assetId=lib['fbx'],withEntities='false')
  lib['meshes']={v['assetPath'].replace(chr(92),'/').split('/')[-1][:-5]:v['id'] for v in result['children'] if v['assetType']=='mesh'}
  assert set(lib['meshes'])=={q['name'] for q in read(k)},set(lib['meshes'])
  write(f,lib)
 if lib.get('png') and not lib.get('material'):
  src=read('surface')
  mat=s.call('material-create',directoryPath='Assets/RedSignal/Architecture/V2',materialName=k+'_Finish',shaderId=src['shader']['id'],parameters={'_Color':'#FFFFFFFF','_Brightness':1.1,'_MainTex':{'textureId':lib['png']},'_CullMode':2})
  lib['material']=mat['id'];write(f,lib)
  v=s.call('asset-get',assetId=mat['id']);assert v['paramValue']['_MainTex']['Texture']==lib['png']
 return lib
def checkbounds(s,i,q):
 b=s.call('asset-entity-get-bounding-box',assetId=s.id,entityId=i)['boundingBox']
 for j,d in enumerate('xyz'):
  a,h=q['low'][j],q['high'][j]
  if abs(b['center'][d]-(a+h)*.5)>.012 or abs(b['extents'][d]-(h-a)*.5)>.012:raise ValueError((q['name'],d,a,h,b))
def props(q,lib):
 return dict(mesh=lib['meshes'][q['name']],position=q['pos'],materials=[q['material'] or lib['material']],colliders=q['colliders'],collidable=bool(q['colliders']))
def create(s,k,lib,qs,live):
 byname={e['name']:e for e in live.values()};changes={}
 for j,q in enumerate(qs):
  n=k+' '+q['name'];p=props(q,lib);found=byname.get(n)
  if not found:
   v=s.call('asset-entity-create',assetId=s.id,type='MeshEntity',name=n,creationInfo={'mesh':p['mesh']},**p)
   match=re.search(r'\(id: ([^)]+)\)',str(v))
   if not match or 'NOT set' in str(v):raise RuntimeError(str(v)[:500])
   i=match[1]
  else:
   i=found['id'];assert eq(found,p),(n,found,p)
  changes[i]=q
  if j in (0,1) or j%10==0:print('created or matched',n,i,len(p['colliders']),flush=True)
  if j<2:
   e=s.call('asset-entity-get',assetId=s.id,entityId=i)
   assert eq(e,p),(n,e,p)
   checkbounds(s,i,q)
 return changes
def scan(s,k):return {e['id']:e for e in s.scan(k)}
def disable(s,ids):
 for x in range(0,len(ids),32):
  s.update(ids[x:x+32],ActiveSelf=False)
def publish(s,cmd,args):
 k=args[0];base={e['id']:e for e in read('loaded' if k.startswith('RS36') else 'baseline')}
 if cmd in ['pilot','combine','art']:
  live=scan(s,k+'_start');qs=read(k)
  if cmd=='pilot':qs=qs[:2]
  lib=importpack(s,k)
  rem=[]
  if cmd!='art':
   sources=read(k+'_sources')
   for q in qs:
    for i in sources[q['name']]:
     assert unchanged(live[i],base[i]) or (not live[i]['ActiveSelf'] and unchanged({**live[i],'ActiveSelf':True},base[i])),(i,live[i]['name'])
     if live[i]['ActiveSelf']:rem.append(i)
  new=create(s,k,lib,qs,live)
  valid=scan(s,k+'_checking')
  for i,q in new.items():
   assert eq(valid[i],props(q,lib)),(i,q['name'],valid[i])
  print('all new groups verified',len(new),flush=True)
  if cmd=='art':
   patches=read(k+'_edits')
   if k=='RS36Finish':
    if 'lens' not in lib:
     mat=s.call('material-create',directoryPath='Assets/RedSignal/Architecture/V2',materialName='RS36_Beacon',shaderId=read('surface')['shader']['id'],parameters={'_Color':'#FF2B19FF','_Brightness':4,'_CullMode':2})
     lib['lens']=mat['id'];write(k+'_lib',lib)
    patches['r8Vu3w6k']['materials']=[lib['lens']]
    write(k+'_edits',patches)
   for i,patch in patches.items():
    assert unchanged(valid[i],base[i]) or eq(valid[i],patch),(i,valid[i]['name'],patch)
   for i,patch in patches.items():
    e=valid[i]
    if eq(e,patch):continue
    if patch=={'ActiveSelf':False}:rem.append(i)
    else:s.update(i,**patch)
   print('edits',len(patches),flush=True)
  disable(s,rem)
  s.save()
  post=scan(s,k+'_post')
  assert all(not post[i]['ActiveSelf'] for i in rem)
  if cmd=='art':
   for i,p in patches.items():assert eq(post[i],p,.001),(i,p,post[i])
  for i,q in new.items():assert eq(post[i],props(q,lib),.001),i
  print('verified replacements',len(new),'disabled',len(rem),flush=True)
 elif cmd=='prune':
  sources=read(k+'_sources');lib=read(k+'_lib');live=scan(s,k+'_prune_start')
  byname={e['name']:e for e in live.values()}
  ids=[];used={e.get('parentId') for e in live.values()}
  for q in read(k):
   e=byname[k+' '+q['name']]
   assert eq(e,props(q,lib),.001) and e['ActiveSelf']
   checkbounds(s,e['id'],q)
   for i in sources[q['name']]:
    if i not in live:continue
    b=base[i];v=live[i]
    assert i not in used and not b.get('scripts') and not v['ActiveSelf'] and unchanged({**v,'ActiveSelf':True},b)
    ids.append(i)
  print('verified static boxes ready',len(ids),flush=True)
  for j,i in enumerate(ids):
   result=s.call('asset-entity-remove',assetId=s.id,entityId=i)
   if isinstance(result,dict) and result.get('success') is False:raise ValueError(result)
   if j%50==0:print(j,str(result)[:85],flush=True)
   if j%120==119:s.save()
  s.save()
  final=scan(s,k+'_pruned');assert not set(ids)&set(final)
  print('removed',len(ids),flush=True)
 else:raise ValueError(cmd)

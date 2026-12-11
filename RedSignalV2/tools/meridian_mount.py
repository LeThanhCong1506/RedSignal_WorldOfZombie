"""Install a small set of inspected FBX submeshes and preserve the original collider IDs."""
from studio_v2 import read,write,D
from publish import checkbounds,props,eq,create,scan
from meridian_qa import photos
from install import execute
import time, filecmp
KEY='RS39Meridian'
def load(s,key,groups,material):
 f=key+'_lib'
 assert filecmp.cmp(D/(key+'.png'),D/'RS35District.png',shallow=False)
 if (D/(f+'.json')).is_file():lib=read(f)
 else:
  event=s.call('asset-import',sourcePaths=[str(D/(key+'.fbx'))],directoryPath='Assets/RedSignal/Architecture/V2')
  entry=event['imported'][0];assert entry['assetType']=='fbx',event
  lib=dict(fbx=entry['id'],material=material)
  write(f,lib)
 asset=s.call('asset-get',assetId=lib['fbx'],withEntities='false')
 lib['meshes']={v['assetPath'].replace(chr(92),'/').split('/')[-1][:-5]:v['id'] for v in asset['children'] if v['assetType']=='mesh'}
 assert set(lib['meshes'])=={g['name'] for g in groups} and lib['material']==material
 write(f,lib)
 print('Verified FBX library',list(lib['meshes']),flush=True)
 return lib

def verify(s,label,groups,lib,edits):
 now=scan(s,label)
 before={e['id']:e for e in read('meridian_base')}
 for i,old in before.items():
  ref=dict(old,**edits.get(i,{}))
  if not eq(now[i],ref):
   delta=[k for k in ref if not eq(now[i].get(k),ref[k])]
   raise ValueError((i,old['name'],delta))
 assert len(now)==len(before)+3
 result=[]
 for q in groups:
  e=now['HOU0VdaY'] if q['name']=='B_Reception' else next(e for e in now.values() if e['name']==KEY+' '+q['name'])
  assert eq(e,props(q,lib)) and e['ActiveSelf'] and e['visible'],e['name']
  checkbounds(s,e['id'],q)
  result.append(dict(group=q['name'],id=e['id'],bounds_ok=True,triangles=q['triangles']))
 write(label+'_verified',result)
 print('No other changes; geometry, materials and colliders validated',flush=True)
def run(s,args):
 base={e['id']:e for e in read('meridian_base')}
 old=base['HOU0VdaY'];material=old['materials'][0]
 assert old['name']=='RS35District B_Reception' and read('RS35District_lib')['material']==material
 groups=read(KEY)
 rawedits=read(KEY+'_edits')
 live=scan(s,'meridian_start')
 assert set(base)<=set(live) and len(live)<=len(base)+3
 for i,e in base.items():
  if i not in rawedits and i!=old['id']:assert eq(live[i],e),e['name']
 mat=s.call('asset-get',assetId=material)
 assert mat['paramValue']['_MainTex']['Texture']==read('RS35District_lib')['png']
 write('meridian_atlas',mat)
 lib=load(s,KEY,groups,material)
 edits=dict(rawedits)
 edits[old['id']]={'mesh':lib['meshes']['B_Reception']}
 for i,p in edits.items():
  if eq(live[i],p):continue
  assert eq(live[i],base[i]),i
  s.update(i,**p)
  e=s.call('asset-entity-get',assetId=s.id,entityId=i)
  assert eq(e,p),(i,str(e)[:400])
  assert eq(e.get('colliders'),base[i].get('colliders')),i
  print('updated',e['name'],flush=True)
 create(s,KEY,lib,groups[1:],live)
 verify(s,'meridian_unsaved',groups,lib,edits)
 s.save()
 execute(s,'build',['meridian'])
 assert read('meridian_build')['success']
 opened=s.call('asset-open',assetId=s.id)
 assert opened['currentSceneAssetId']==s.id
 time.sleep(2)
 verify(s,'meridian_saved',groups,lib,edits)
 user=read('meridian_pre_camera');oldcam=s.call('camera-get-state')
 try:
  s.call('camera-set-state',**user);time.sleep(.5)
  s.photo('meridian_post/user',1024,644)
 finally:s.call('camera-set-state',**oldcam)
 photos(s,'meridian_post')

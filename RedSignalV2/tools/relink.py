"""Check actual rendering of the reception mesh independently of the build."""
from studio_v2 import read,write,D,vec
from publish import scan,eq,checkbounds,props
from install import execute
from meridian_qa import poses,photos
import time
def mend(s,name):
 before={e['id']:e for e in read('trim_final')}
 i='HOU0VdaY';expected=before[i]
 assert expected['scripts']==[]
 e=s.call('asset-entity-get',assetId=s.id,entityId=i)
 print(e['ActiveSelf'],e['visible'],e['mesh'],e['materials'],flush=True)
 assert eq(e,{k:expected[k] for k in ['mesh','position','materials','colliders']})
 if name=='refresh':
  s.update(i,ActiveSelf=False)
  s.update(i,ActiveSelf=True,visible=True,materials=expected['materials'])
 elif name!='check':raise ValueError(name)
 def capture(label):
  old=s.call('camera-get-state')
  try:
   for n,p,r in [('close',[2.5,3.86,36.2],[1,0,0]),('lobbyB',[0,1.8,13],[-8,0,0])]:
    s.shot(label+'/'+n,p,r,940,590)
  finally:s.call('camera-set-state',**old)
 if name=='refresh':
  capture('test_refresh')
  return
 s.save()
 execute(s,'build',[name])
 assert read(name+'_build')['success']
 assert s.call('asset-open',assetId=s.id)['currentSceneAssetId']==s.id
 time.sleep(2)
 now=scan(s,name+'_saved')
 assert set(now)==set(before)
 for key,entry in before.items():
  if key==i:
   entry={**entry,'mesh':now[i]['mesh']}
  assert eq(now[key],entry),entry['name']
 checkbounds(s,i,read('RS40Stair')[0])
 print('Verified all properties after reload',flush=True)
 capture(name)
 photos(s,name,{'inside','cross','mast','rearMast','lower','peek','north','landing','roof','escape','merge','garage'})

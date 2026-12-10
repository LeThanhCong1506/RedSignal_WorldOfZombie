"""Close the street-side repair with a clean release build and fresh checks."""
import time
from studio_v2 import D,read,write
from verify_scene import shoot
from publish import publish,eq,props,checkbounds
def check(s):
 from install import execute
 film=read('faces')
 prior=read('release')
 publish(s,'art',['RS37Returns'])
 execute(s,'build',['final'])
 assert read('final_build')['success']
 print(s.call('asset-open',assetId=s.id),flush=True)
 time.sleep(2)
 live={e['id']:e for e in s.scan('handoff')}
 dif=[e['id'] for e in prior if not eq(live.get(e['id']),e,.0002)]
 print('unexpected changes',dif,flush=True)
 assert not dif and len(live)==len(prior)+3
 for q in read('RS37Returns'):
  e=next(e for e in live.values() if e['name']=='RS37Returns '+q['name'])
  assert eq(e,props(q,read('RS37Returns_lib')))
  checkbounds(s,e['id'],q)
 s.shot('post/avenue',[0,1.9,-21],[0,0,0],940,590)
 shoot(s,'post',[a for a in film if a[0].split('_')[0] in ('A','B','Market') and not a[0].endswith('_roof')]+[
  ('roadB',[2.5,2,13],[-7,354,0]),('westA',[-55.22,1.86,-141.9],[-6,148,0]),
  ('sideM',[-11.42,2.13,-104],[-6,330,0]),('northB',[-7,2.2,49],[-14,197,0]),
  ('landingPeek',[2.5,3.88,37],[-36,5,0]),('beaconA',[-42.1,1.82,-143.3],[-5.4,7.94,0])])
 write('returned_camera',s.call('camera-get-state'))

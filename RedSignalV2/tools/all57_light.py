"""Overcast tuning. Probe the loaded scene before changing authoring parameters."""
from studio_v2 import D,read,write,vec
from round56_studio import photo
from publish import eq,scan,unchanged
import time

def weather_patch():
 return dict(terrainWetness=.29,fogColor=dict(r=118,g=129,b=134,a=1),
             ambientColor=dict(r=161,g=163,b=163,a=1),darkness=.052,
             enableFog=True,lightIntensity=0,lensFlare=0,startDistance=17,
             endDistance=191,density=.0115)
def run(s,cmd):
 from all57_studio import focal
 key=read('all57_U0aquHSf')['id']
 shots=[p for p in focal() if p[0] in ['A_dispatch','B_register','boulevard','borderSouth','greenB','alley','D_exit','rooftop']]
 def take(k,names):
  return photo(s,'all57_'+k,[p for p in shots if p[0] in names],(976,648))
 if cmd=='baseline':
  first=read('all57_before')
  base=scan(s,'all57_preflight')
  assert len(base)==len(first) and all(unchanged(base[e['id']],e) for e in first)
  assert eq(base[key],read('all57_U0aquHSf'))
  assert s.call('asset-open',assetId=s.id)['currentSceneAssetId']==s.id
  time.sleep(2)
  take('reload',['B_register','boulevard','D_exit'])
  return
 if cmd=='relight':
  patch=weather_patch()
  current=s.call('asset-entity-get',assetId=s.id,entityId=key)
  assert eq(current,read('all57_U0aquHSf')) or eq(current,patch)
  try:
   s.update([key],**patch)
   time.sleep(1)
   q=s.call('asset-entity-get',assetId=s.id,entityId=key)
   write('all57_relight_state',q)
   assert eq(q,patch)
   take('relight',[p[0] for p in shots])
  except Exception:
   s.update([key],**{k:current[k] for k in patch})
   raise
  return
 if cmd=='undo_light':
  initial=read('all57_U0aquHSf')
  s.update([key],**{k:initial[k] for k in weather_patch()})
  return
 raise ValueError(cmd)

from studio_v2 import read,write,D,vec
from collections import Counter
import time, re
def execute(s,cmd,args):
 if cmd=='extraction59':
  from extraction59_studio import run
  return run(s,*args)
 if cmd=='density58':
  from density58_studio import run
  return run(s,*args)
 if cmd=='all57':
  from all57_studio import run
  return run(s,*args)
 if cmd=='district56':
  from round56_studio import run
  return run(s,*args)
 if cmd=='streetside':
  from side_studio import run
  return run(s,*args)
 if cmd=='outbreak':
  from outbreak_studio import run
  return run(s,*args)
 if cmd=='lots':
  from lots_studio import run
  return run(s,*args)
 if cmd=='till':
  from till_studio import run
  return run(s,*args)
 if cmd=='arcade':
  from arcade_studio import run
  return run(s,*args)
 if cmd=='garden':
  from planter_studio import run
  return run(s,*args)
 if cmd=='junction':
  from junction_studio import run
  return run(s,*args)
 if cmd=='ultra':
  from ultra_studio import run
  return run(s,*args)
 if cmd=='apron':
  from apron_studio import run
  return run(s,*args)
 if cmd=='interior-shots':
  from inside_qa import shoot
  return shoot(s,*args)
 if cmd=='interior-mount':
  from inside_mount import mount
  return mount(s,*args)
 if cmd=='interior-material':
  from inside_mount import finish
  return finish(s,*args)
 if cmd=='meridian-relink':
  from relink import mend
  return mend(s,args[0])
 if cmd=='meridian-retake':
  from meridian_qa import retake
  return retake(s,args[0])
 if cmd=='meridian-trim':
  from stair_finish import mount
  return mount(s)
 if cmd=='meridian-before':
  from meridian_qa import start
  return start(s)
 if cmd=='meridian-mount':
  from meridian_mount import run
  return run(s,args)
 if cmd=='patch-v11':
  from v11_repair import run
  return run(s)
 if cmd=='curb-review':
  from curb_review import check
  return check(s)
 if cmd=='returns':
  from closing import check
  return check(s)
 if cmd=='faces':
  from face_check import faces
  return faces(s)
 if cmd=='survey':
  from survey import survey
  return survey(s)
 if cmd=='final-views':
  from final_views import capture
  return capture(s)
 if cmd=='reduce':
  from reduce import reduce
  return reduce(s)
 if cmd=='reopen':
  state=s.call('asset-get',assetId='current-scene',withEntities='false')
  assert state['id']==s.id
  print(s.call('asset-open',assetId=s.id),flush=True)
  time.sleep(2)
  s.scan(args[0])
  return
 if cmd in ['verify','review','restore']:
  from verify_scene import go
  return go(s,cmd,args)
 if cmd=='probe':
  base=read('baseline');mats=Counter(e['materials'][0] for e in base if 'Box001' in e.get('mesh','') and e.get('materials'))
  out={}
  for i,n in mats.most_common(18):
   if not i:continue
   r=s.call('asset-get',assetId=i,withEntities='false')
   print(i[:7],r['name'],str(r.get('paramValue'))[:120],flush=True)
   out[i]=r;write('palette',out)
  print(s.call('scene-ground-info'))
  return
 if cmd=='build':
  s.resource('game-tools')
  res=s.call('game-build',buildConfig='release');write(args[0]+'_build',res);print(str(res)[:800],flush=True)
  for cat in ['client','server','build','resource','editor']:
   q=s.call('game-console-get-logs',category=cat,type='error',limit=20)
   write(args[0]+'_log_'+cat,q);print(cat,str(q)[:350])
  return
 from publish import publish
 publish(s,cmd,args)

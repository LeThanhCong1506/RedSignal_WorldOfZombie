"""MCP only. Preserve the previous viewport between passes."""
from studio_v2 import read,write,vec,D
from round56_studio import photo
from publish import scan,eq,unchanged
import time
def focal():
 from all57_rooms import POSES as rooms
 from all57_periphery import POSES as outer
 return rooms+outer+[
 ('gate',[170.95,.78,14.5],[19,263,0]),('gateSide',[168.13,.32,11.21],[5,0,0]),
 ('slabWide',[-8,14,-23],[89.995,0,0]),('slabNear',[-7.73,1.8,-27.5],[18,0,0]),
 ('van22',[-171,1.82,-77.24],[4,103,0]),('boulevard',[-51.17,1.84,15.65],[4,95,0]),
 ('jam',[-44.95,1.89,-38.71],[9,1,0]),('south',[-80.14,1.8,-78.54],[7,88,0]),
 ('west',[-127.42,1.86,14.56],[6,270,0]),('east',[121.52,1.82,11.62],[7,97,0]),
 ('civic',[-7.55,1.89,47],[5,32,0]),('north',[-46.95,1.84,122],[8,99,0]),
 ('mid',[-64.31,10.5,-52.67],[-5,313,0]),('alley',[-79,1.94,-44.91],[3,5,0]),
 ('rooftop',[1.62,9,32],[0,14,0]),('garage',[-44.52,1.86,-130.32],[2,359,0])]
def roads():
 return read('district56_roads_poses')
def missing():
 seen={q[0] for q in read('district56_again_poses')}
 return [p for p in roads() if p[0] not in seen]
def run(s,cmd,*args):
 if cmd in ('relight','baseline','undo_light'):
  import all57_light
  return all57_light.run(s,cmd)
 if cmd in ('pilot','retake','sidepre'):
  import all57_pass
  return all57_pass.run(s,cmd)
 if cmd in ('mount','opt','release','restore','survey','logs','fix','refresh','rebuild'):
  import all57_install
  return all57_install.run(s,cmd,*args)
 if cmd=='schemas':
  for kind in ('WeatherEntity','MeshEntity','PhotoFilterEntity'):
   write('all57_'+kind,s.call('entity-type-schemas-get',entityType=kind))
  for i in ('Kv7HjsBw','qjs3p06U','U0aquHSf'):
   write('all57_'+i,s.call('asset-entity-get',assetId=s.id,entityId=i))
  write('all57_sky',s.call('asset-get',assetId=read('all57_U0aquHSf')['skyMaterial']))
  return
 if cmd=='rays':
  import all57_collision as c
  tag=args[0];mode=args[1];scene=read('all57_'+tag)
  pts=c.points(scene,mode=mode);records=[]
  for i in range(0,len(pts),500):
   batch=pts[i:i+500]
   values=s.call('scene-ground-height',points=batch)['results']
   assert len(values)==len(batch)
   records.extend(values)
  write('all57_rays_'+tag,records)
  r=c.audit(scene,records,mode=mode);write('all57_collision_'+tag,r)
  print(str(r['raycast'])[:270]);return
 if cmd=='pre':
  pts=[dict(x=x,z=z) for x,z in ((-101,-63.44),(72,95),(-8,-16),(-8,-28),(176.78,68),(168.25,14),(167,14),(168.45,13))]
  q=s.call('scene-ground-height',points=pts);write('all57_probe',q);print(str(q)[:600],flush=True)
  s.resource('game-tools')
  write('all57_logs_pre',{k:s.call('game-console-get-logs',category=k,type='error',limit=100) for k in ('build','server','client','resource','editor')})
 if cmd in ('pre','post','test'):
  return photo(s,'all57_'+cmd,[q for q in focal() if not args or q[0] in args],(976,648))
 if cmd=='road':return photo(s,'all57_road',missing()+[q for q in roads() if q not in missing()],(608,408))
 if cmd=='above':return photo(s,'all57_above',read('district56_aerial_poses'),(750,510))
 raise ValueError(cmd)

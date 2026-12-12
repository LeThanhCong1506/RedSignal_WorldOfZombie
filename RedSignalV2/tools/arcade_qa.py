"""Street, entrances and crossing audits using MCP snapshots in world metres."""
import numpy as np,sys
from studio_v2 import read,write,vec
from geometry import xyz
from arcade_build import KEY,MIX,BASE,DZ
from publish import eq,unchanged
import apron_qa as qa
from navigation import track,audit,QA

def preview():
 old=read('arcade_before')
 edits=read(KEY+'_edits')
 scene=[{**v,**edits.get(v['id'],{})} for v in old]
 p=read(KEY)[1]
 scene.append(dict(id='trial',name=p['name'],position=p['pos'],scale=vec(1,1,1),rotation=vec(0,0,0),
    visible=True,ActiveSelf=True,collidable=True,colliders=p['colliders'],entityType='MeshEntity'))
 return scene
def test(scene,tag):
 before=read('arcade_before')
 idx={v['id']:v for v in scene}
 old={v['id']:v for v in before}
 edits=read(KEY+'_edits')
 for i,e in old.items():
  assert unchanged(idx[i],{**e,**edits.get(i,{}),**({'mesh':idx[MIX]['mesh']} if i==MIX else {})}),i
  if i in edits and i!=BASE:
   assert abs(xyz(idx[i])[2]-xyz(e)[2]-DZ)<.00005
  if e.get('scripts'):assert eq(idx[i],e)
 extended=any(e['name']=='RS51Return Return51' for e in scene)
 assert len(idx)==len(old)+1+int(extended)
 data=qa.setup(scene)
 tracks={'exterior':[(-36,-104.5),(-20.9,-104.5),(-16,-103.35),(-7.08,-103.35)],
  'entry':[(-35,-104.5),(-20.9,-104.5),(-20.9,-80.2)],
  'rear':[(-20.9,-81.85),(-20.9,-91),(-20.9,-103.35),(-8,-103.35)],
  'side':[(-28,-103.35),(-28,-82.25),(-21,-82.25)],
  'east':[(-12,-83.3),(-12,-103.35),(-20.9,-103.35),(-20.9,-97)],
  'reverse':[(-7.1,-103.35),(-17,-103.35),(-22,-104.5),(-33,-104.5)]}
 if extended:
  tracks.update(corner=[(-12,-132.01),(-12,-103.35),(-20.9,-103.35)],
   ramp=[(-20.9,-103.35),(-.1,-103.35)],wrap=[(-24,-126),(-8,-126),(-8,-85)])
 traces={f'{k}_{t}':track(path,t,*data,{}) for k,path in tracks.items() for t in (-.5,0.,.5)}
 errors={k:r for k,r in traces.items() if any(r[f] for f in ('unsupported','high_steps_xz','obstructions','preset_review'))}
 print('routes',len(traces),sum(r['samples'] for r in traces.values()),'errors',list(errors))
 for k,r in errors.items():print(k,str(r)[:500])
 floor={}
 if extended:
  xs,zs=np.meshgrid(np.linspace(-15.59,-7.065,175),np.linspace(-131.939,-108.601,476))
  h=qa.floors(data,np.stack([xs,zs],-1).reshape((-1,2)))
  floor['return']=dict(samples=len(h),bad=int(((h<.14)|(h>.185)|~np.isfinite(h)).sum()),min=float(h.min()),max=float(h.max()))
  print('corner',floor['return'])
  # Team tracks sample every 16 cm, which can skip a 13 cm ramp slice.
  # Probe across it every centimetre instead.
  xx,zz=np.meshgrid(np.linspace(-7.38,-5.92,147),np.linspace(-104.70,-102.,7))
  heights=qa.floors(data,np.stack([xx,zz],-1).reshape((-1,2))).reshape(xx.shape)
  step=float(np.max(abs(np.diff(heights,axis=1))))
  print('landing max step',step)
  assert step<.015 and np.all(np.isfinite(heights))
  floor['landing']=dict(samples=int(heights.size),bad=0,step=step)
 for label,x0,x1,z0,z1 in [('forecourt',-32.35,-7.07,-108.56,-100.05),('east',-15.97,-7.07,-100.05,-82.97),('west',-29.51,-26.16,-106.90,-82.97),('back',-26.16,-15.97,-84.84,-82.96)]:
  xx=np.linspace(x0,x1,int((x1-x0)/.05)+2);zz=np.linspace(z0,z1,int((z1-z0)/.05)+2)
  pts=np.stack(np.meshgrid(xx,zz),-1).reshape((-1,2))
  h=qa.floors(data,pts)
  bad=~np.isfinite(h)|(h<.14)|(h>.22)
  floor[label]=dict(samples=len(h),bad=int(bad.sum()),min=round(float(h.min()),5),max=round(float(h.max()),5))
  print(label,floor[label],pts[bad][:2].tolist())
 team=audit(scene,QA)
 print('Team',team['summary'])
 buildings=qa.run(scene)
 print('buildings',len(buildings['checks']),buildings['failed'])
 for k in buildings['failed']:print(k,str(buildings['checks'][k])[:370])
 # Distance from storefront wall/outer awning to the stationary office facade.
 def limits(db):
  def end(i,sign):return xyz(db[i])[2]+sign*xyz(db[i],'scale')[2]/2
  office=end('xHF7ZZ1L',1)
  return {i:round(end(j,-1)-office,4) for i,j in [('facade','R1Cc1xCg'),('canopy','dCFq1Ygh'),('post','pKVFYvcy')]}
 gaps=[limits(db) for db in (old,idx)]
 assert all(abs(gaps[1][k]-gaps[0][k]-DZ)<.00001 for k in gaps[0])
 print('clearance',gaps)
 out=dict(floor=floor,local=traces,errors=list(errors),clearance=gaps,team=team['summary'],building_checks=len(buildings['checks']),building_review=buildings['failed'],
  views={k:len(v['blockers']) for k,v in team['beacon'].items()})
 write('arcade_qa_'+tag,out)
 assert not errors and not any(v['bad'] for v in floor.values())
 assert not any(team['summary'][k] for k in ('unsupported','box_contacts','preset_contacts'))
 assert not buildings['failed']
 assert out['views']['garage']==out['views']['merge']==0 and out['views']['market']>0
if __name__=='__main__':
 tag=sys.argv[1] if len(sys.argv)>1 else 'preview'
 test(preview() if tag=='preview' else read('arcade_'+tag),tag)

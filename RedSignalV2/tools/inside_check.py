"""Compare path samples with the actual added visual faces and saved box colliders."""
import sys,numpy as np,json,math
from studio_v2 import D,read,vec,write
from inside_pack import build
from buildings_qa import samples,unpack,walk,run
from geometry import xyz
from marketinside import glass_fix
from publish import eq,unchanged
def routes():
 return [
  ('A1', [(-45.8,-153.2),(-45.8,-146),(-44.25,-144.8),(-44.25,-143)],.16),
  ('A2', [(-42.1,-153.2),(-42.1,-143)],.16),
  ('A3', [(-38.7,-153.2),(-38.7,-146),(-41.2,-144.7),(-41.2,-143)],.16),
  ('Market', [(-20.9,-102.75),(-20.9,-86.5)],.18),
  ('MarketWest', [(-21.42,-102.75),(-21.42,-86.5)],.18),
  ('MarketEast', [(-20.38,-102.75),(-20.38,-86.5)],.18),
  ('Switch', [(1.6,22.15),(1.6,25.25),(-3.75,25.25),(-3.75,26.83),(-4.55,26.83),(2.50,26.83),(2.50,27.25)],.20),
  ('CheckIn', [(0,24.81),(-8.5,24.81),(-8.5,25.38)],.20),
  ('Register', [(1.6,25.25),(7.33,25.25),(7.33,26.79)],.20),
  ('Office', [(-2,30.5),(-9.63,30.5),(-9.63,31.48),(-11.58,31.48)],.20),
  ('Archive', [(-2,30.5),(-2,36.46),(-19.73,36.46),(-19.73,39.04),(-6.57,39.04)],.20),
  ('ArchiveWest', [(-18.99,31.06),(-20.35,31.06),(-20.35,34.41),(-18.19,34.95),(-6.4,34.95)],.20),
  ('CL', [(13.42,74.64),(13.42,87.8)],.18),
  ('CR', [(14.58,74.64),(14.58,87.8)],.18),
  ('Visitor', [(14,79),(14,81.95),(10.8,81.95)],.18),
  ('Seat', [(14,79),(14,84.4),(17.6,84.4)],.18),
  ('EntryN',[(146.5,20.62),(158.46,20.62)],.199),
  ('EntryS',[(146.5,19.58),(158.46,19.58)],.199),
  ('Ticket',[(149.5,20.1),(156.4,20.1),(156.4,11.4),(157.1,11.4)],.199),
  ('Waiting',[(155.3,20.1),(151.85,20.1),(151.85,11.1)],.199),
  ('Kiosk',[(149.4,20.1),(151.92,20.1),(151.92,23.68)],.199)]
def check(scene,source):
 live={e['id']:e for e in scene}
 base={e['id']:e for e in source}
 candidate=scene==source
 m=build(source)
 for k,v in m.groups.items():
  if not candidate:
   entity=next(e for e in scene if e['name']=='RS42Inside '+k)
   assert entity['visible'] and entity['ActiveSelf'] and np.allclose(xyz(entity),xyz(v,'pos'))
   assert eq(entity['colliders'],v['colliders']) and bool(v['colliders'])==entity['collidable']
   assert eq(entity['scale'],vec(1,1,1)) and eq(entity['rotation'],vec(0,0,0))
  else:
   scene=scene+[dict(id='forecast-'+k,name=k,entityType='MeshEntity',position=v['pos'],
        colliders=v['colliders'],collidable=bool(v['colliders']),rotation=vec(0,0,0),scale=vec(1,1,1))]
 glass,shift=glass_fix(source)
 for i,e in base.items():
  if i==glass and not candidate:e=dict(e,**shift)
  assert unchanged(live[i],e),i
 _,boxes,_=unpack(scene)
 f=[];keys=[]
 for k,group in m.groups.items():
  origin=np.array(xyz(group,'pos'))
  for face,key,_ in m.faces[k]:
   f.append((face.min(0)+origin,face.max(0)+origin))
   keys.append((k,key))
 lo,hi=np.array(f).transpose(1,0,2)
 results={}
 for n,path,y in routes():
  ps=np.array(list(samples(path)))
  idx=np.flatnonzero((lo[:,1]<=y+1.78)&(hi[:,1]>=y+.05)&
     (lo[:,0]<=ps[:,0].max()+.301)&(hi[:,0]>=ps[:,0].min()-.301)&
     (lo[:,2]<=ps[:,1].max()+.301)&(hi[:,2]>=ps[:,1].min()-.301))
  near=np.maximum(0,np.maximum(lo[idx][:,[0,2]]-ps[:,None,:],ps[:,None,:]-hi[idx][:,[0,2]]))
  hits=(near**2).sum(axis=2)<.3**2
  r=dict(samples=len(ps),contacts=int(hits.any(1).sum()))
  if r['contacts']:
   i,j=next(zip(*np.nonzero(hits)))
   r['first']=[ps[i].round(3).tolist(),keys[idx[j]],lo[idx[j]].round(3).tolist(),hi[idx[j]].round(3).tolist()]
  if n in ['Archive','Office','ArchiveWest','Register','CheckIn']:
   r['boxes']=walk(boxes,path,y)
  results[n]=r
 stairs=[(2.50,28.72),(2.50,38),(6.30,38),(6.30,27.80),
         (2.50,27.80),(2.50,38),(6.30,38),(6.30,27.0)]
 for tag,path,y in [('StairsUp',stairs,.2),('StairsDown',stairs[::-1],8.2)]:
  obstruction=[]
  pts=list(samples(path))
  idx=np.flatnonzero((hi[:,0]>2.19)&(lo[:,0]<6.61)&(hi[:,2]>26.69)&(lo[:,2]<38.31))
  ax=lo[idx][:,[0,2]];bx=hi[idx][:,[0,2]]
  for x,z in pts:
   y=max(b.top for b in boxes if abs(b.top-y)<=.221 and b.overlaps(x,z))
   near=np.maximum(0,np.maximum(ax-[x,z],[x,z]-bx))
   hits=idx[((near**2).sum(axis=1)<.3**2)&(lo[idx,1]<y+1.78)&(hi[idx,1]>y+.05)]
   if len(hits):obstruction.append([x,y,z,list(keys[hits[0]])])
  results[tag]=dict(samples=len(pts),contacts=len(obstruction),boxes=walk(boxes,path,.2 if tag=='StairsUp' else 8.2))
  if obstruction:results[tag]['first']=obstruction[0]
 # Check whether the new details enter any previously clear view to the tower.
 sight=[]
 for origin in [(2.5,3.88,37),(-8,10.70,36)]:
  for target in [(4.8,36.30,80.40),(4.8,41.70,80.40)]+([(14,18.5,77.8)] if origin[0]<0 else []):
   diff=np.array(target)-origin
   lower=(lo-origin)/diff
   upper=(hi-origin)/diff
   tmin=np.maximum(0,np.minimum(lower,upper).max(axis=1))
   tmax=np.minimum(1,np.maximum(lower,upper).min(axis=1))
   sight.append(dict(start=list(origin),end=list(target),obstructions=int((tmin<=tmax).sum())))
 assert all(r['obstructions']==0 for r in sight)
 bad={n:row for n,row in results.items() if row['contacts'] or not row.get('boxes',{}).get('ok',True)}
 report=dict(preview=candidate,tests=results,sight=sight,n=sum(r['samples'] for r in results.values()),review=list(bad),
    existing=len(base)-1,after=len(scene)-1,faces=len(keys),added_colliders=sum(len(v['colliders']) for v in m.groups.values()))
 print('preview',candidate,'paths',len(results),'samples',report['n'],'review',str(bad)[:1400])
 report['building_failures']=run(scene)['failed']
 print('building regression',report['building_failures'])
 return report
if __name__=='__main__':
 if sys.argv[1:]==['--archive']:
  from zipfile import ZipFile
  from studio_v2 import ROOT
  path=next(d/'QA/RedSignal_M1/Inside/mcp.zip' for d in [ROOT.parent,ROOT] if (d/'QA/RedSignal_M1/Inside/mcp.zip').is_file())
  with ZipFile(path) as z:
   result=check(json.loads(z.read('final.json')),json.loads(z.read('inside_before.json')))
   assert result==json.loads(z.read('inside_metrics.json'))
 else:
  source=read('inside_before')
  result=check(read(sys.argv[1]) if len(sys.argv)>1 else source,source)
  write('inside_preflight' if result['preview'] else 'inside_metrics',result)
 if result['review'] or result['building_failures']:raise SystemExit(1)

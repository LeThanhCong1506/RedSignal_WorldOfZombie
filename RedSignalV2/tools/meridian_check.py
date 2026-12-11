"""Regression tests of both stair routes and the stairwell view using MCP data."""
import json,numpy as np,sys
from pathlib import Path
import buildings_qa as qa
import meridian
def geometry_test(base_scene=None):
 from stair_finish import trim
 if base_scene is None:base_scene=meridian.read('meridian_base')
 m=meridian.Model()
 meridian.wall(m)
 meridian.meridian_stairs.build(m,base_scene)
 trim(m)
 meridian.escape_detail.build(m,base_scene)
 tri=[]
 for name,group in m.groups.items():
  for points,_,_ in m.faces[name]:
   coords=points+np.array(list(group['pos'].values()))
   for j in range(1,len(coords)-1):
    tri.append(coords[[0,j,j+1]])
 tri=np.array(tri)
 base=tri[:,0]
 u=tri[:,1]-base;v=tri[:,2]-base
 def ray(p,q):
  # Ordered against the authored surface normals. Only front faces are drawn.
  d=np.asarray(q)-p
  h=np.cross(d,v)
  dot=lambda r,t:(r*t).sum(axis=1)
  det=dot(u,h)
  valid=det>1e-10
  inv=1/np.where(valid,det,1)
  f=p-base
  s=dot(h,f)*inv;g=np.cross(f,u)
  t=dot(g,d)*inv
  dist=dot(v,g)*inv
  return bool(np.any(valid&(s>=-1e-7)&(t>=-1e-7)&(s+t<=1.0000001)&(dist>=0)&(dist<=1)))
 sight=[ray((2.5,3.88,37),(4.8,y,80.4)) for y in (36.30,41.70)]
 assert not any(sight),sight
 exposed=[(x,y) for x in np.linspace(.08,8.92,57) for y in np.linspace(5.996,7.493,17)
          if not ray((x,y,43),(x,y,40.62))]
 assert not exposed,exposed[:4]
 return dict(window_grid=57*17,open_from_outside=len(exposed),tower_peek_hits=sight,new_triangles_tested=len(tri))
def compare(scene,old):
 active,boxes,skipped=qa.unpack(scene)
 original={e['id']:e for e in old}
 now={e['id']:e for e in scene}
 for i,e in original.items():
  for k in ('colliders','scripts','collidable'):
   assert now[i].get(k)==e.get(k),(i,k)
 assert not any(e.get('colliders') for e in scene if e['id'] not in original)
 assert not now['LMyGCp75']['ActiveSelf'] and not now['cRUhCWio']['ActiveSelf']
 assert now['HOU0VdaY']['mesh']!=original['HOU0VdaY']['mesh']
 assert now['HOU0VdaY']['materials']==original['HOU0VdaY']['materials']
 path=[(-18.47,44.64),(-8.49,44.64),(-8.49,42.477),(-18.62,42.477),
       (-18.62,44.64),(-8.49,44.64),(-8.49,42.477),(-18.6,42.477),(-18.6,39.7)]
 inside=[(2.50,28.72),(2.50,38),(6.30,38),(6.30,27.80),
         (2.50,27.80),(2.50,38),(6.30,38),(6.30,27.0)]
 checks={}
 for route,p in [('inside',inside),('outside',path)]:
  for sense,way,y,target in [('up',p,.2,8.2),('down',p[::-1],8.2,.2)]:
   r=qa.walk(boxes,way,y)
   assert r['ok'] and abs(r['finish']-target)<.025,r
   checks[route+'_'+sense]=r
 return dict(paths=checks,before=len(old)-1,after=len(scene)-1,unchanged_collision_shapes=True,unchanged_scripts=True)
if __name__=='__main__':
 if sys.argv[1:]==['--archive']:
  import zipfile
  root=Path(__file__).resolve().parents[1]
  q=next(p/'QA/RedSignal_M1/Meridian' for p in (root.parent,root) if (p/'QA/RedSignal_M1/Meridian/mcp.zip').is_file())
  with zipfile.ZipFile(q/'mcp.zip') as z:
   original=json.loads(z.read('meridian_base.json'))
   scene=json.loads(z.read('check_saved.json'))
  report=geometry_test(original)
  report.update(compare(scene,original))
  assert report==json.loads((q/'meridian_metrics.json').read_text(encoding='utf8'))
  print('OK: 969 window samples, two tower views, four stair routes')
  sys.exit(0)
 report=geometry_test()
 if len(sys.argv)>1:
  report.update(compare(meridian.read(sys.argv[1]),meridian.read('meridian_base')))
  meridian.write('meridian_metrics',report)
 print(json.dumps(report,ensure_ascii=False))

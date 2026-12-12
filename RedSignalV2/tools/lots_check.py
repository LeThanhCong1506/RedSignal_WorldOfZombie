"""Geometry regression suite for Meridian, station, garage, market and the infill plots."""
import sys,numpy as np
from studio_v2 import D,read,write,vec
from publish import eq,unchanged
from navigation import active_list,audit,v,rotation,QA
from buildings_qa import run,unpack,walk
from apron_qa import setup,track,floors
from lots_build import KEY,SITES

def mock():
 edits=read(KEY+'_edits')
 a=[{**e,**edits.get(e['id'],{})} for e in read('lots_before')]
 for q in read(KEY):
  a.append(dict(id='mock_'+q['name'],name=KEY+' '+q['name'],position=q['pos'],scale=vec(1,1,1),rotation=vec(0,0,0),
       entityType='MeshEntity',ActiveSelf=True,visible=True,colliders=q['colliders'],collidable=bool(q['colliders'])))
 return a
def check(tag):
 scene=mock() if tag=='preview' else read('lots_'+tag)
 before=read('lots_before')
 rows=read(KEY);mods=read(KEY+'_edits');now={e['id']:e for e in scene}
 assert len(scene)==len(before)+len(rows)
 for b in before:
  assert unchanged(now[b['id']],{**b,**mods.get(b['id'],{})}),b['name']
  if b.get('scripts'):assert eq(now[b['id']],b)
 data=setup(scene);old=setup(before)
 footprints={}; failures=[]
 for name,x,z,w,d,levels,side,y,label in SITES:
  # Sample each footprint against the original floor. Inspect all heights for conflicts.
  xx,zz=np.meshgrid(np.linspace(x-w/2,x+w/2,31),np.linspace(z-d/2,z+d/2,31))
  h=floors(old,np.stack([xx,zz],-1).reshape(-1,2))
  hits=[]
  for i,n,k,p,r,s in old[0]+old[1]:
   hw,hh,hd=abs(r)@s
   if p[1]+hh>.245 and abs(p[0]-x)<w/2+hw+.43 and abs(p[2]-z)<d/2+hd+.43:hits.append(n)
  for e in active_list(before):
   if e.get('itemId') in (88,146,148) and abs(e['position']['x']-x)<w/2+.6 and abs(e['position']['z']-z)<d/2+.6:hits.append(e['name'])
  footprints[name]=dict(position=[x,z],size=[w,d],grade=[round(float(h.min()),5),round(float(h.max()),5)],samples=len(h),hits=hits)
  if hits or not np.allclose(h,y,atol=.002):failures.append(name);print('lot issue',name,footprints[name])
 paths={}
 for name,x,z,w,d,f,side,y,label in SITES:
  path=[(x+u*(w/2+.77),z+t*(d/2+.84)) for u,t in [(-1,-1),(-1,1),(1,1),(1,-1),(-1,-1)]]
  info=track(path,0,*data,{})
  paths[name]=info
  if any(info[k] for k in ('unsupported','obstructions','high_steps_xz','preset_review')):print(name,str(info)[:380]);failures.append(name+' path')
 _,boxes,_=unpack(scene)
 pad=[]
 for lane in (-.39,0,.39):
  route=[(6.30+lane,28.8),(6.30+lane,26.5+lane),(-4.8,26.5+lane),(-10.3,31.6+lane)]
  for line,y in ((route,8.2),(route[::-1],8.354)):
   check=walk(boxes,line,y);pad.append(check)
   if not check['ok']:print('pad',check);failures.append('pad')
 team=audit(scene,QA);b=run(scene)
 print('route',team['summary'],'architecture',len(b['checks']),b['failed'])
 print('visibility',{k:len(u['blockers']) for k,u in team['beacon'].items()})
 if any(team['summary'][k] for k in ('unsupported','box_contacts','preset_contacts')) or b['failed']:failures.append('route')
 if any(team['beacon'][k]['blockers'] for k in ('garage','merge')) or not team['beacon']['market']['blockers']:failures.append('beacon')
 print('pad',sum(l['n'] for l in pad),'steps',max(l['step'] for l in pad),'perimeter',sum(x['samples'] for x in paths.values()))
 out=dict(entities=len(scene),triangles=sum(r['triangles'] for r in rows),plots=footprints,perimeter=paths,roof=pad,
          building_checks=len(b['checks']),team=team['summary'],beacon={k:len(u['blockers']) for k,u in team['beacon'].items()},failed=failures)
 write('lots_qa_'+tag,out)
 assert not failures,failures
if __name__=='__main__':check(sys.argv[1])

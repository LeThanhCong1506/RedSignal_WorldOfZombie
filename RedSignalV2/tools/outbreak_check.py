"""Test the plan and the MCP readback against the same geometric checks."""
import sys, numpy as np
from studio_v2 import read,write,vec
from geometry import orient
from navigation import active_list, audit, QA
import ultra_traffic as streets
from publish import eq, unchanged, props
from buildings_qa import run
from outbreak_build import KEY,replacements
import outbreak_layout as layout
from outbreak_ground import POSTS
from apron_qa import setup,floors

def mock(before,rows):
 delta={i:dict(ActiveSelf=False) for i in layout.RETIRE}
 injected=[]
 ids={n:i for i,n in replacements(before).items()}
 for q in rows:
  attrs=dict(position=q['pos'],colliders=q['colliders'],collidable=bool(q['colliders']))
  if q['name'] in ids:delta[ids[q['name']]]=attrs
  else:injected.append(dict(id='mock_'+q['name'],name=KEY+' '+q['name'],scale=vec(1,1,1),rotation=vec(0,0,0),
       entityType='MeshEntity',ActiveSelf=True,visible=True,**attrs))
 return [{**e,**delta.get(e['id'],{})} for e in before]+injected

def furniture(scene):
 placed=[]
 for x,z,yaw,label in POSTS:
  half=np.array([.984,.325] if isinstance(label,str) else [.409,.21] if label else [.2,.2])
  r=orient(yaw)[::2,::2]
  mid=np.array([x,z])+r@([.37,0] if label==1 else [0.,0.])
  placed.append((str((x,z)),mid,(r*half).T))
 for c in sum(read(KEY+'_layout'),[]):
  mid,r,h,_=streets._sample(c)
  placed.append((c['road']+str(mid),mid,(r*h).T))
  if c['door']:placed.append(('door'+str(mid),mid+r@[1.35*c['door'],.25],(r*[.336,.765]).T))
 issues=[]
 for i,(_,mid,other) in enumerate(placed[:len(POSTS)]):
  for name,c,o in placed[i+1:]:
   if max(abs(mid-c))>5:continue
   half=np.linalg.norm(other,axis=1)
   gap=streets._separation(mid,(other/half[:,None]).T,half,c,o)
   if gap<.045:issues.append((POSTS[i],name,round(gap,3)))
 print('post conflicts',issues)
 return issues

def check(tag):
 before=read('outbreak_before');rows=read(KEY);target=replacements(before)
 scene=mock(before,rows) if tag=='preview' else read('outbreak_'+tag)
 assert len(scene)==len(before)+len(rows)-len(target)
 current={e['id']:e for e in scene}
 for e in before:
  i=e['id']
  if i not in target:
   assert unchanged(current[i],{**e,'ActiveSelf':False} if i in layout.RETIRE else e),e['name']
  if e.get('scripts'):assert eq(current[i],e)
 if tag!='preview':
  lib=read(KEY+'_lib');allids=read(KEY+'_ids')
  from outbreak_fleet import FLEET
  from studio_v2 import D
  if (D/(FLEET+'_lib.json')).exists():
   lib['meshes'].update(read(FLEET+'_lib')['meshes'])
   rows=list(allids.values())
  assert set(target)<=set(allids) and len(allids)==len(rows)
  for i,q in allids.items():
   assert eq(current[i],props(q,lib)) and current[i]['visible'] and current[i]['ActiveSelf'],q['name']
 team=audit(scene,QA);b=run(scene)
 failed=[]
 if any(team['summary'][k] for k in ('unsupported','box_contacts','preset_contacts')) or b['failed']:failed.append('route')
 if any(lane['high_steps_xz'] for r in team['routes'].values() for lane in r['lanes']):failed.append('steps')
 if any(team['beacon'][k]['blockers'] for k in ('garage','merge')) or not team['beacon']['market']['blockers']:failed.append('beacon')
 print('navigation',team['summary'],'buildings',len(b['checks']),b['failed'])
 if failed:print(str({k:[str(i['obstructions'])[:275] for i in rt['lanes'] if i['obstructions']] for k,rt in team['routes'].items()})[:720])
 if furniture(scene):failed.append('furniture')
 details=read(KEY+'_details')
 if details['skipped_posts']:failed.append('skipped posts')
 report=layout.audit(scene)
 assert eq(layout.plan(scene),read(KEY+'_layout'))
 print(report)
 out=dict(scene_count=len(scene),active_count=len(list(active_list(scene))),vehicles=report,
    details=details,meshes=len(rows),triangles=sum(q['triangles'] for q in rows),
    navigation=team['summary'],beacon_blockers={k:len(u['blockers']) for k,u in team['beacon'].items()},
    buildings=len(b['checks']),building_issues=b['failed'],failed=failed)
 write('outbreak_qa_'+tag,out)
 print('failed',failed,flush=True)
 assert not failed
if __name__=='__main__':check(sys.argv[1])

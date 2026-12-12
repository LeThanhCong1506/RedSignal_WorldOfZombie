"""Validate two independent exports of the open editor scene. No direct asset access."""
from studio_v2 import read,write,D
from publish import eq,props,unchanged
import ultra_ground,ultra_edges,apron_qa,buildings_qa,ultra_traffic
from collections import Counter
import json,numpy as np

def verify(snapshot):
 base=read('ultra_before');scene=read(snapshot)
 live={v['id']:v for v in scene}
 # Only authorized changes, keep player/script settings and work predating survey.
 changes={**read('ultra_plant_edits'),**read('ultra_finish_edits')}
 if (D/'ultra_hedge_edits.json').exists():changes.update(read('ultra_hedge_edits'))
 if (D/'ultra_fix_edits.json').exists():changes.update(read('ultra_fix_edits'))
 if (D/'ultra_access_edits.json').exists():changes.update(read('ultra_access_edits'))
 mismatch=[v['id'] for v in base if not unchanged(live[v['id']],{**v,**changes.get(v['id'],{})})]
 print('unexpected edits',mismatch[:12])
 assert not mismatch
 packs=['RS46Street','RS46Traffic']
 if any(v['name'].startswith('RS47') for v in scene):packs+=['RS47Kerb']
 if any(v['name'].startswith('RS48Access ') for v in scene):packs+=['RS48Access']
 index={v['name']:v for v in scene}
 corrected={v['name']:v for v in read('RS47Paint')}
 replaced=read('ultra_replaced') if (D/'ultra_replaced.json').exists() else []
 delta=0
 for k in packs:
  for q in read(k):
   v=index[k+' '+q['name']]
   newk=k
   if k=='RS46Street' and q['name'] in corrected:
    if v['id'] in replaced:
     assert not v['ActiveSelf']
     v=index['RS47Paint '+q['name']]
    newk='RS47Paint';delta+=corrected[q['name']]['triangles']-q['triangles']
    q=corrected[q['name']]
   assert eq(v,props(q,read(newk+'_lib')),.001) and v['ActiveSelf'] and v['visible'],v['name']
 assert not set(e['id'] for e in base)-set(live)
 new=[e for e in scene if e['id'] not in {e['id'] for e in base}]
 pads=read('ultra_bases') if (D/'ultra_bases.json').exists() else {}
 assert all(eq(live[i],v) for i,v in pads.items())
 assert len(new)==sum(len(read(k)) for k in packs)+len(pads)+len(replaced)
 checks={'packs':packs,'added':len(new),'total':len(scene)-1,'triangles':sum(t['triangles'] for k in packs for t in read(k)),'colliders':sum(len(e['colliders']) for e in new)}
 checks['plant']=ultra_ground.plan(scene,read('ultra_bounds'))[1]
 assert checks['plant']['above_support_after']==0
 checks['before']=ultra_edges.audit(base)
 checks['after']=ultra_edges.audit(scene)
 print('gaps',checks['before']['count'],checks['after']['count'])
 assert not checks['after']['count'] and not checks['after']['lanes']['unsupported_crossing'] and not checks['after']['lanes']['unsupported']
 checks['old_nav']=apron_qa.audit(base,apron_qa.QA)['summary']
 # Preserve the original QA contract of equal-length before/after snapshots.
 # Include checked new entities only in the local-test reference, then recompute
 # the old ground heights without the additions for the actual comparison.
 result=apron_qa.inspect(base+new,scene)
 result['areas_before']=apron_qa.surfaces(apron_qa.setup(base))
 checks['ground']=result
 checks['buildings']=buildings_qa.run(scene)
 checks['cars']=ultra_traffic.audit([e for e in scene if not e['name'].startswith('RS46Traffic ')])
 checks['markings']=read('ultra_stripes_v2')
 checks['triangles']+=delta+12*len(pads)
 checks['active_added']=sum(1 for e in new if e['ActiveSelf'])
 checks['before_plant']=read('ultra_trees')
 assert not result['review'] and not result['building_failures']
 assert not any(result['nav']['summary'][k] for k in ('box_contacts','preset_contacts','unsupported'))
 assert not any(r['below_surface'] for r in result['areas_after'].values())
 write('ultra_checked',json.loads(json.dumps(checks,ensure_ascii=False,default=lambda x:x.item())))
 print('passed',len(checks['buildings']['checks']),len(result['local']),checks['cars']['vehicles'],checks['triangles'])
if __name__=='__main__':
 import sys
 verify(sys.argv[1])

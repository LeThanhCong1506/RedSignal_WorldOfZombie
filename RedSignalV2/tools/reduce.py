"""Retire inactive, unreferenced leaves and confirmed hidden legacy facade doubles."""
from studio_v2 import D,read,write
from publish import scan,unchanged,checkbounds,props,eq
def eligible(live):
 reference={e['id']:e for e in read('RS36Finish_post')}
 parents={e.get('parentId') for e in live.values()}; byname={e['name']:e for e in live.values()}
 old={}
 for i,e in live.items():
  if i not in reference or not unchanged(e,reference[i]) or i in parents or e.get('scripts') or e.get('isTrigger') or e['entityType'] not in ('PresetItem','MeshEntity'):continue
  if not e.get('ActiveSelf',True):
   old[i]='inactive'
   continue
  if e['entityType']!='PresetItem' or e.get('visible',True) or e.get('components') or e.get('ugcType')!='DummyLevelObject':continue
  replacement=byname.get('DQ '+e['name']+' facade')
  if not replacement or not replacement.get('visible') or not replacement['ActiveSelf'] or not replacement.get('colliders'):continue
  if max(abs(e['position'][c]-replacement['position'][c]) for c in 'xz')>2.5:continue
  if abs(e['position']['y']-replacement['position']['y']+replacement['scale']['y']/2)>.2:continue
  old[i]=replacement['id']
 return old
def reduce(s):
 live=scan(s,'cleanup_start')
 retired=eligible(live)
 assert len(retired)<=191
 write('retire_ids',retired)
 print('inactive',list(retired.values()).count('inactive'),'retire',len(retired),flush=True)
 for i in retired:
  result=s.call('asset-entity-remove',assetId=s.id,entityId=i)
  if isinstance(result,dict) and result.get('success') is False:raise RuntimeError(result)
 s.save()
 print(s.call('asset-open',assetId=s.id),flush=True)
 fresh=scan(s,'release')
 assert not (set(retired)&set(fresh))
 assert all(v=='inactive' or v in fresh for v in retired.values())
 assert len(fresh)==len(live)-len(retired)
 for k in ('RS35Static','RS35District','RS36Finish'):
  byname={e['name']:e for e in fresh.values()};lib=read(k+'_lib')
  for q in read(k):
   e=byname[k+' '+q['name']]
   assert eq(e,props(q,lib),.001) and e['ActiveSelf']
   if k=='RS36Finish':checkbounds(s,e['id'],q)
 edits=read('RS35District_edits') | read('RS36Finish_edits')
 for i,p in edits.items():
  if i in retired:continue
  assert eq(fresh[i],p,.001),i
 print(len(fresh)-1,'objects verified',flush=True)

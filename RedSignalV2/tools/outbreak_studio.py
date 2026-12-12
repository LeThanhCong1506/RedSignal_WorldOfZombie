"""Capture and install the evacuation traffic pass through Studio only."""
from studio_v2 import D,read,write,vec
from apron_studio import capture
from publish import scan,unchanged,eq,importpack,create,checkbounds,props
import time

def poses():
 from ultra_views import poses as prior
 return [
 ('patrol',[-38.9,2.63,15.25],[16,50,0]),('patrolE',[129.6,2.8,19.48],[17,249,0]),('luggage',[-73.2,3.65,-134.7],[20,124,0]),
 ('barrier',[-10.1,1.67,10.92],[7,282,0]),('wings',[-19.4,2.48,14.23],[17,313,0]),
 ('close',[-45.8,2.33,-97.58],[17,38,0]),('cut',[-48.44,2.06,-22.68],[8,29,0]),
 ('railPass',[139.4,1.76,15.14],[6,256,0]),('checkin',[-3.62,1.84,16.6],[11,8,0]),
 ('marketTurn',[-22.7,2.66,-80.84],[13,297,0]),('broad',[-8.22,8.5,7.8],[24,294,0]),
 ('civic',[-20,2.22,13.45],[11,254,0]),('burnt',[-26.3,2.06,9.7],[14,70,0]),
 ('allA',[-52.61,7.77,-129.52],[26,225,0]),('railWide',[121.5,7.12,18.19],[26,116,0]),
 ('jam',[-8.3,1.72,12.4],[5,289,0]),('jamTop',[-22,24,14],[89.998,0,0]),
 ('south',[-46,1.83,-103.5],[4,6,0]),('garage',[-50.4,1.82,-135.2],[6,254,0]),
 ('market',[-39,1.84,-77.1],[6,105,0]),('rail',[104,1.8,15],[3,103,0]),
 ('medGate',[-43.5,1.87,-138],[10,235,0]),('marketRail',[-21.35,1.83,-106.0],[11,320,0]),
 ('spilled',[-40.1,1.81,-70.5],[12,30,0]),('meridianRail',[1.1,1.86,19.8],[10,306,0]),
 ('lostBags',[144.8,1.88,17.2],[12,128,0]),('coffee',[-76.4,1.83,8.9],[8,139,0]),
 ('evacHigh',[-45,24,-19],[89.998,0,0]),('southHigh',[-44,18,-93],[89.998,0,0]),
 ('cross',[-33,5.3,8],[18,56,0]),('roadblock',[-47.6,1.83,-31.8],[4,7,0]),
 ('eastHigh',[129,23,14],[89.998,0,0]),('spur',[-45,8,-107],[26,6,0]),
 ('parked',[-18.5,1.82,-76.4],[9,264,0]),('reverse',[-38,1.75,12.2],[4,85,0]),
 ]+[q for q in prior() if q[0] in ('evac','corner','north','dock','stop','ne','queue','behind','tower','park','beacon','arcade','vanA','merge','avenue','rescue','gate','overview')]

def run(s,cmd,*args):
 if cmd=='review':
  from outbreak_report import BOOK
  from install import execute
  execute(s,'build',['outbreak'])
  assert read('outbreak_build')['success']
  mount(s,'reopen')
  byname={p[0]:p for p in poses()}
  return capture(s,'outbreak_review',[byname[n] for n,_,_ in BOOK])
 if cmd=='finish':
  fleet(s)
  mount(s,'refresh')
  return run(s,'review')
 if cmd=='fleet':return fleet(s)
 if cmd in ('pre','trial','final','fix'):
  return capture(s,'outbreak_'+cmd,[p for p in poses() if not args or p[0] in args])
 return mount(s,cmd)

def mount(s,cmd):
 from outbreak_build import KEY,replacements
 from outbreak_layout import RETIRE
 assert cmd in ('mount','reopen','refresh','check')
 assert not read('outbreak_qa_preview')['failed']
 base={e['id']:e for e in read('outbreak_before')}
 groups={q['name']:q for q in read(KEY)}
 replace=replacements(base.values())
 extra=[q for name,q in groups.items() if name not in replace.values()]
 now=scan(s,'outbreak_'+cmd+'_start')
 assert set(base)<=set(now)
 assert all(e['name'] in {KEY+' '+q['name'] for q in extra} for i,e in now.items() if i not in base)
 previous=read(KEY+'_lib') if (D/(KEY+'_lib.json')).exists() else None
 if previous and (D/'RS54Fleet_lib.json').exists():
  fleet_lib=read('RS54Fleet_lib')
  if 'meshes' in fleet_lib:previous['meshes'].update(fleet_lib['meshes'])
  groups.update({q['name']:q for q in read('RS54Fleet')})
 def validate(a,lib,partial):
  for i,b in base.items():
   if partial and unchanged(a[i],b):continue
   if i in RETIRE:expected=dict(ActiveSelf=False)
   elif i in replace and lib:expected=props(groups[replace[i]],lib)
   else:expected={}
   assert unchanged(a[i],{**b,**expected}),(i,b['name'])
 validate(now,previous,cmd=='mount')
 if cmd=='mount':
  assert len(list((D/'outbreak_pre').glob('*.png')))==len(poses())
  lib=importpack(s,KEY)
  if (D/'RS54Fleet_lib.json').exists():lib['meshes'].update(read('RS54Fleet_lib')['meshes'])
  generated=create(s,KEY,lib,extra,now)
  for i,name in replace.items():
   assert not base[i].get('scripts')
   q=groups[name]
   patch=props(q,lib)
   if not eq(now[i],patch):s.update(i,**patch)
   generated[i]=q
  write(KEY+'_ids',generated)
  for i in RETIRE:
   assert base[i].get('itemId')==5 and base[i]['name'].startswith('Queue car ') and not base[i].get('scripts')
   assert not any(e.get('parentId')==i for e in now.values())
   if now[i]['ActiveSelf']:s.update(i,ActiveSelf=False)
  s.save()
 else:
  generated=read(KEY+'_ids');lib=previous
  if cmd=='reopen':
   assert read('outbreak_build')['success']
   assert set(now)==set(base)|set(generated)
   assert all(unchanged(now[e['id']],e) for e in read('outbreak_mount'))
   assert s.call('asset-open',assetId=s.id)['currentSceneAssetId']==s.id
   time.sleep(2)
 if cmd in ('mount','refresh'):
  mat=s.call('asset-get',assetId=lib['material'])
  assert mat['paramValue']['_MainTex']['Texture']==lib['png']
  write('outbreak_mat',mat)
  print(s.call('asset-save',assetId=lib['material']),flush=True)
  print(str(s.call('asset-refresh',targets=[lib['png'],lib['material']]))[:245],flush=True)
  time.sleep(1)
  ids=list(generated)
  for j in range(0,len(ids),12):
   try:s.update(ids[j:j+12],ActiveSelf=False)
   finally:s.update(ids[j:j+12],ActiveSelf=True,visible=True,materials=[lib['material']])
  time.sleep(1)
  s.save()
 current=scan(s,'outbreak_'+cmd)
 assert set(current)==set(base)|set(generated)
 validate(current,lib,False)
 for i,q in generated.items():
  assert eq(current[i],props(q,lib)) and current[i]['ActiveSelf'] and current[i]['visible'],q['name']
  assert all(c['enable'] for c in current[i]['colliders'])
  checkbounds(s,i,q)
 print('verified',len(extra),'new',len(replace),'updated',len(RETIRE),'retired',flush=True)
 if cmd=='mount':run(s,'trial','jam','jamTop','patrol','luggage','broad','barrier','south','coffee','marketRail','lostBags','railPass','checkin','close')

def fleet(s):
 from outbreak_build import KEY,replacements
 from outbreak_fleet import FLEET
 original=read('outbreak_reopen')
 old=read(KEY+'_lib')
 ids=read(KEY+'_ids')
 target=replacements(original)
 revised={q['name']:q for q in read(FLEET)}
 assert set(revised)==set(target.values())
 current=scan(s,'outbreak_fleet_start')
 assert len(original)==len(current)
 for b in original:
  i=b['id'];c=current[i]
  if unchanged(c,b):continue
  assert i in target and unchanged(c,{**b,'mesh':read(FLEET+'_lib')['meshes'][target[i]]})
 for i,name in target.items():
  assert eq(revised[name],{k:ids[i][k] for k in ('pos','low','high','colliders')})
 lib=importpack(s,FLEET)
 for i,name in target.items():
  if current[i]['mesh']!=lib['meshes'][name]:
   s.update(i,mesh=lib['meshes'][name],materials=[old['material']])
  ids[i]=revised[name]
 s.save()
 write(KEY+'_ids',ids)
 after=scan(s,'outbreak_mount')
 assert set(after)==set(current)
 for i,c in current.items():
  assert unchanged(after[i],{**c,'mesh':lib['meshes'][target[i]]} if i in target else c),i
 print('read back',len(target),'fleet meshes',flush=True)

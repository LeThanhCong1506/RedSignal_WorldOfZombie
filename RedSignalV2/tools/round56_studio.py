"""Repeatable RedSignal district survey. The camera belongs to Studio and is always restored."""
from studio_v2 import D,read,write,vec
from publish import scan,unchanged,eq,props,create,importpack,checkbounds
import time
KEY='RS56District'
PATCH={i:dict(ActiveSelf=False) for i in ('xjCjH4Vl','uUmFuCWN','bqj0GmGe')}
PATCH['JR7LhBmJ']=dict(position=vec(-32.875,.013,34),scale=vec(14.25,.205,24))
LIGHT={'q7P3tSKR':dict(position=vec(-89.47,.1155,4.94))}
def core():
 return [
 ('west0',[-83.5,1.89,10.13],[4,190,0]),('west2',[-57.92,1.88,11.23],[3,174,0]),
 ('angleW',[-91.29,2.25,6.9],[3,118,0]),('terrace',[-87.1,1.93,-48.01],[1,15,0]),
 ('cornerW',[-72.76,1.87,-48.1],[1,14,0]),('highW',[-78,12,-55],[9,4,0]),
 ('flat0',[-84,1.82,-77.7],[2,356,0]),('flat1',[-69.67,1.86,-77.23],[5,4,0]),
 ('flat2',[-56.33,1.88,-76.9],[1,354,0]),('alongS',[-74.3,1.89,-74.88],[1,75,0]),
 ('flat5',[4.38,1.83,-77.6],[2,6,0]),('flat6',[22.3,1.87,-77.8],[3,4,0]),
 ('stores',[-61.34,1.94,-76.81],[5,195,0]),('dispatch',[-23.74,1.83,-101.36],[3,182,0]),
 ('courier',[12.16,1.89,-104.56],[4,186,0]),('kiosk',[29.21,1.85,-104.62],[4,182,0]),
 ('garden',[-128.89,1.89,-98.63],[3,194,0]),('canal',[-172.19,1.89,-98.92],[4,11,0]),
 ('westcourt',[-164.32,1.84,-77.36],[3,356,0]),('westway',[-166.21,1.86,-17.9],[4,176,0]),
 ('yard',[-167.12,1.87,-21.19],[3,5,0]),('low',[-163.76,1.92,14.73],[1,356,0]),
 ('service',[25.46,1.87,-47.95],[3,4,0]),('civicWalk',[22.51,1.97,-76.62],[4,164,0]),
 ('homepath',[-135.63,2,-134.3],[4,132,0]),('southcourt',[-2.36,2.19,-137.85],[4,87,0]),
 ('rightA',[-29.4,1.87,-141.08],[4,214,0]),('station',[139.5,1.88,14.04],[2,89,0])]
def extra():
 import round56_east,round56_perimeter
 return list(round56_east.POSES)+list(round56_perimeter.POSES)+[
 ('m10Old',[-10,11,-49],[89.999,0,0]),('m10Stripe',[20,19,-49],[89.999,0,0]),('m10Eye',[7,1.55,-49.45],[10,90,0]),
 ('terminus',[173,3.4,14],[16,270,0]),('endplan',[166,20,14],[89.99,0,0]),
 ('palm66',[45,2.8,-141.35],[14,95,0]),('post107',[144,2.6,46.15],[12,270,0]),('post113',[137.65,2.8,155],[14,189,0]),('poleW',[-118,1.9,-60],[8,0,0]),
 ('optics',[-164,1.94,-46],[2,355,0]), ('living',[-167,1.91,3.6],[3,165,0]), ('maple10',[11.73,1.83,-131.51],[3,355,0]),
 ('lower29',[29.54,1.82,-131.6],[3,358,0]),('eastS',[10.53,1.89,-77],[3,184,0]),('pier',[-30,1.84,-104],[1,124,0]),
 ('clinicLane',[-24,1.8,21],[11,0,0]), ('clinicTop',[-25.5,21,34],[89.99,0,0])]
def alternate():
 return [('stationInside',[158.08,1.754,.527],[8,185,0]),('stationSide',[154.92,1.72,-.15],[6,118,0]),
 ('railEnd',[176.6,3.5,14.5],[12,271,0]),('van22',[-171,1.82,-77.24],[4,103,0]),
 ('cars12',[-87.51,1.8,51.12],[4,74,0]),('roofsW',[-74.11,7.15,-52.8],[12,5,0]),
 ('rightS',[29.42,1.87,-76.72],[3,178,0]),('tileA',[-37,95,-117],[89.999,0,0]),
 ('shopElev',[-83.64,6.257,-80.87],[13,42,0]),('lobbyA',[-44,1.89,-139],[3,183,0])]
def seq():
 from ultra_views import poses,data
 roads=data()[1]
 grid=[('tile%02d'%i,[x,103,z],[89.995,0,0]) for i,(x,z) in enumerate((x,z) for z in (144,54,-36,-126) for x in (-139,-47,47,139))]
 return grid,[p for p in poses() if p[0] in roads]
def photo(s,tag,items,sz=(1060,704)):
 old=s.call('camera-get-state')
 dest=D/tag;dest.mkdir(exist_ok=True)
 write(tag+'_camera',old)
 write(tag+'_poses',items)
 try:
  for i,(n,p,r) in enumerate(items):
   if (dest/(n+'.png')).is_file():continue
   s.call('camera-set-state',position=vec(*p),rotation=vec(*r))
   time.sleep(.27)
   s.photo(tag+'/'+n,*sz)
   if i%5==0:print(tag,i,n,flush=True)
 finally:
  s.call('camera-set-state',**old)
  assert eq(s.call('camera-get-state'),old,.001)
def run(s,cmd,*args):
 if cmd=='warehouse':
  import round56_warehouse
  return round56_warehouse.run(s)
 if cmd=='upper':return photo(s,'district56_mid',upper())
 if cmd=='finish':return finish(s)
 if cmd=='survey':
  grid,roads=seq()
  photo(s,'district56_aerial',grid,(750,510))
  photo(s,'district56_pre',core())
  return photo(s,'district56_roads',roads,(608,408))
 if cmd=='more':return photo(s,'district56_more',alternate())
 if cmd=='extra':return photo(s,'district56_extra',extra())
 if cmd=='roads':return photo(s,'district56_roads',seq()[1],(608,408))
 return mount(s,cmd,*args)
def shots(s,cmd):
 views={q[0]:q for q in core()+extra()+alternate()}
 if cmd=='post':
  first='m10Old clinicLane terminus flat2 west0 west2 cornerW flat1 records56 van22 cars12 court56 lawn56 stores56 works56 clinicTop railEnd endplan'
  second='angleW highW terrace flat0 alongS flat5 flat6 stores dispatch westcourt low service eastS rightS optics living maple10 lower29 stationInside stationSide aurora56 dusk56 bake56 dental56 canal56 rx56 ward56'
  other='m10Stripe m10Eye courier kiosk westway yard rightA southcourt pier tileA shopElev roofsW'
  return photo(s,'district56_post',[views[n] for n in (first+' '+second+' '+other).split()])
 if cmd=='repeat':
  grid,roads=seq()
  wanted='V02 V04 V06 V07 V13 V15 V18 V19 V20 V21a V22 V24 V27 V31 V33 V35 V23 V28 V29 V30 V32 M03 M08 M09 M10 M12 M21 M24 M30 M33 M06 M11 M22 M18 M19 M20 M25 M44'.split()
  photo(s,'district56_again',[q for q in roads if q[0] in wanted],(608,408))
  return photo(s,'district56_over',grid,(750,510))

def logs(s,tag):
 d={}
 for cat in ['client','server','build','resource','editor']:
  items=s.call('game-console-get-logs',category=cat,type='error',limit=100)
  d[cat]=items
 write('district56_errors_'+tag,d)
 return d

def mount(s,cmd,*args):
 from install import execute
 if cmd in ('post','repeat'):return shots(s,cmd)
 assert cmd in ('mount','refresh','verify','rebuild')
 assert not read('district56_qa_preview')['failed']
 base={e['id']:e for e in read('district56_before')}
 expect={i:dict(b,**PATCH.get(i,{})) for i,b in base.items()}
 rows=read(KEY)
 if cmd=='mount':
  for tag,poses in [('pre',core()),('extra',extra()),('more',alternate()),('roads',seq()[1])]:
   assert all((D/('district56_'+tag)/(n+'.png')).exists() for n,p,r in poses)
  if not (D/'district56_errors_before.json').exists():logs(s,'before')
 start=scan(s,'district56_'+cmd+'_start')
 assert all(i in start and (unchanged(start[i],b) or unchanged(start[i],expect[i])) for i,b in base.items())
 assert all(e['name'] in {KEY+' '+q['name'] for q in rows} for i,e in start.items() if i not in base)
 if cmd=='mount':
  lib=importpack(s,KEY)
  ids=create(s,KEY,lib,rows,start)
  write(KEY+'_ids',ids)
  for i,patch in PATCH.items():
   assert not base[i]['scripts'] and 'Box001.' in base[i]['mesh'] and len(base[i]['colliders'])==1
   if not unchanged(start[i],expect[i]):s.update([i],**patch)
  s.save()
 else:
  lib=read(KEY+'_lib');ids=read(KEY+'_ids')
 if cmd in ('mount','refresh'):
  mat=s.call('asset-get',assetId=lib['material'])
  assert mat['paramValue']['_MainTex']['Texture']==lib['png']
  s.call('asset-save',assetId=lib['material'])
  s.call('asset-refresh',targets=[lib['png'],lib['material']])
  time.sleep(1)
  for j in range(0,len(ids),12):
   batch=list(ids)[j:j+12]
   try:s.update(batch,ActiveSelf=False)
   finally:s.update(batch,ActiveSelf=True,visible=True,materials=[lib['material']])
  time.sleep(1)
  s.save()
 def validate(now,bounds):
  assert set(now)==set(base)|set(ids)
  for i,b in expect.items():assert unchanged(now[i],b),i
  for i,q in ids.items():
   assert eq(now[i],props(q,lib)) and now[i]['visible'] and now[i]['ActiveSelf'],q['name']
   assert all(c['enable'] for c in now[i]['colliders'])
   if bounds:checkbounds(s,i,q)
 validate(scan(s,'district56_saved'),False)
 execute(s,'build',['district56' if cmd!='rebuild' else 'district56_repeat'])
 assert read('district56_repeat_build' if cmd=='rebuild' else 'district56_build')['success']
 assert s.call('asset-open',assetId=s.id)['currentSceneAssetId']==s.id
 time.sleep(2)
 validate(scan(s,'district56_reopen'),True)
 before=read('district56_errors_before')
 data=logs(s,cmd)
 for cat,items in data.items():
  changes=[i for i in items if i['id'] not in {q['id'] for q in before[cat]}]
  print('new',cat,len(changes),str(changes[:1])[:135],flush=True)
 print('verified',len(ids),flush=True)
 if cmd=='mount':shots(s,'post')

def upper():
 return [('upperWest',[-88.6,5.62,-53.22],[-8,16,0]),('upperCafe',[-76.57,8.2,-52.33],[2,22,0]),
         ('upperBakery',[-78.82,5.15,13.87],[-4,206,0]),('upperSouth',[-76.83,5,-82.4],[-6,24,0]),
         ('upperEast',[153,7.45,53],[1,157,0]),('upperRail',[121.1,6.4,88.56],[-3,160,0]),
         ('upperNight',[-171.85,5.41,125.78],[-11,145,0]),('upperCivic',[-155.58,7.96,120.93],[2,313,0]),
         ('returns',[-78,8.19,-47.11],[4,2,0]),('bakeryWalk',[-89.56,1.79,6.42],[1,124,0])]
def retake(s):
 targets='west0 angleW highW flat0 flat1 flat2 alongS cornerW terrace west2 records56 dusk56 bake56 rx56 ward56 roofsW shopElev'.split()
 extraViews=[pose for pose in core()+extra()+alternate() if pose[0] in targets]
 photo(s,'district56_finish',upper()+extraViews)

def finish(s):
 from install import execute
 from round56_returns import KEY as k
 first={q['id']:q for q in read('district56_reopen')}
 assert not read('district56_qa_reopen')['failed']
 assert all((D/'district56_mid'/(n+'.png')).exists() for n,p,r in upper())
 rows=read(k)
 base=scan(s,'district56_late_start')
 expect={i:dict(b,**LIGHT.get(i,{})) for i,b in first.items()}
 assert all(i in base and (unchanged(base[i],b) or unchanged(base[i],expect[i])) for i,b in first.items())
 assert all(e['name'] in {k+' '+q['name'] for q in rows} for i,e in base.items() if i not in first)
 lib=importpack(s,k)
 lib['material']=read(KEY+'_lib')['material']
 write(k+'_lib',lib)
 assert s.call('asset-get',assetId=lib['material'])['paramValue']['_MainTex']['Texture']==read(KEY+'_lib')['png']
 ids=create(s,k,lib,rows,base);write(k+'_ids',ids)
 for i,q in LIGHT.items():
  assert not first[i]['scripts'] and first[i]['itemId']==88
  if not unchanged(base[i],expect[i]):s.update([i],**q)
 try:s.update(list(ids),ActiveSelf=False)
 finally:s.update(list(ids),ActiveSelf=True,visible=True,materials=[lib['material']])
 time.sleep(1)
 s.save()
 def validate(now):
  assert set(now)==set(expect)|set(ids)
  for i,b in expect.items():assert unchanged(now[i],b),i
  for i,q in ids.items():
   assert eq(now[i],props(q,lib)) and now[i]['visible'] and now[i]['ActiveSelf'],q['name']
 validate(scan(s,'district56_second'))
 execute(s,'build',['district56_final'])
 assert read('district56_final_build')['success']
 assert s.call('asset-open',assetId=s.id)['currentSceneAssetId']==s.id
 time.sleep(2)
 validate(scan(s,'district56_final'))
 for i,q in ids.items():checkbounds(s,i,q)
 before=read('district56_errors_before')
 after=logs(s,'finish')
 for cat,items in after.items():
  records=[e for e in items if e['id'] not in {o['id'] for o in before[cat]}]
  print(cat,'new errors',len(records),str(records[:1])[:121],flush=True)
 retake(s)
 shots(s,'repeat')

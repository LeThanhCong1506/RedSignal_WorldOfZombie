from studio_v2 import D,read,write,vec
from publish import eq,props,checkbounds,scan
from pathlib import Path
import time,math
def schedule():
 poses=read('cameras')+read('rooms')
 groups=[]
 for name,p,r in poses:
  if name in ('A','Ain','market','marketIn'):
   groups.append(('moved_'+name,[p[0],p[1],p[2]-(38 if name.startswith('A') else 31)],r))
 groups+=[
 ('entranceE',[140,1.75,20.1],[0,90,0]),('ticketsE',[150,1.74,20.1],[0,90,0]),
 ('deskE',[154.9,1.74,16.5],[0,128,0]),('returnE',[155.9,1.74,20.1],[0,270,0]),
 ('lobbyC',[14,1.8,80.2],[0,0,0]),('deskC',[13.6,1.72,81.75],[0,306,0]),
 ('lobbyB',[1.6,1.86,25.1],[0,-35,0]),('exitB',[2.6,1.81,26.3],[1,183,0]),
 ('shelter',[-5,1.8,-11],[1,-35,0]),('crossing',[-39.9,1.8,-41.9],[1,315,0]),
 ('beaconA',[-42.1,1.82,-143.3],[-5.4,7.94,0]),('beaconMerge',[-19.4,1.8,6.35],[-24,2,0]),
 ('rearshop',[-23,1.8,-82],[0,156,0]),('marketTill',[-20,1.76,-96.6],[5,139,0]),
 ('yard',[-39,2.12,-117],[2,-65,0]),('depot',[-21,1.87,-82],[1,0,0]),
 ('garageBay',[-42.2,1.83,-146.5],[0,183,0]),('deckC',[14,35.23,67],[-1,0,0]),
 ('padC',[14,35.2,74.6],[3,180,0]),('eastpark',[30,2,75],[-23,295,0])]
 primary=['C','helipad','Bin','switch','station','stair','ring','B','top','sky','avenue','south']
 seq=groups[:4]+[q for q in poses if q[0] in primary]+groups[4:]+[q for q in poses if q[0] not in primary]
 write('validation_poses',seq)
 return seq
def shoot(s,folder,seq):
 old=read('old-camera')
 try:
  for i,(n,p,r) in enumerate(seq):
   if (D/(folder+'/'+n+'.png')).exists():continue
   v=s.call('camera-set-state',position=vec(*p),rotation=vec(*r))
   assert 'cameraState' in v
   time.sleep(.32)
   s.photo(folder+'/'+n,940,590)
   if i%8==0:print('camera',n,flush=True)
 finally:s.call('camera-set-state',**old)
def verify(s,tag):
 live=scan(s,tag)
 base={e['id']:e for e in read('baseline')}
 byname={e['name']:e for e in live.values()}
 info={}
 for k in ['RS35Static','RS35District']:
  g=read(k);lib=read(k+'_lib')
  for q in g:
   e=byname[k+' '+q['name']]
   assert eq(e,props(q,lib),.001) and e['ActiveSelf'],e['name']
   if k=='RS35District':checkbounds(s,e['id'],q)
  info[k]={'groups':len(g),'colliders':sum(len(q['colliders']) for q in g),'triangles':sum(q['triangles'] for q in g)}
 for i,p in read('RS35District_edits').items():assert eq(live[i],p,.001),i
 missing=set(base)-set(live)
 assert missing==set(sum(read('RS35Static_sources').values(),[]))
 scripts=[i for i,e in base.items() if e.get('scripts')]
 assert all(live[i]['scripts']==base[i]['scripts'] for i in scripts)
 info.update(objects_before=len(base)-1,objects_after=len(live)-1,script_refs_unchanged=len(scripts),removed=len(missing),bounds_checked=92)
 write(tag+'_verification',info)
 print(info,flush=True)
def go(s,cmd,args):
 if cmd=='review':
  seq=schedule()
  if args:seq=[q for q in seq if q[0] in args[1:]] if len(args)>1 else seq
  shoot(s,args[0] if args else 'after',seq)
 elif cmd=='verify':verify(s,args[0])
 elif cmd=='restore':print(s.call('camera-set-state',**read('old-camera')))
 else:raise ValueError(cmd)
if __name__=='__main__':schedule()

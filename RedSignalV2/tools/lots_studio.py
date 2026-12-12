"""District survey and comparison using identical camera poses via Studio MCP."""
from studio_v2 import D,read,write,vec
from apron_studio import capture
from publish import scan,unchanged,eq,importpack,create,checkbounds,props
import time
def poses():
 from inside_qa import cameras
 controls=[q for q in read('ultra_post_poses') if q[0] in ('overview','zone0','zone1','zone2','zone3')]
 interior={n:(n,p,r) for n,p,r in cameras()}
 for n in ('garageDesk','garageMedic','garageDoor','radio','atriumDesk','atriumLift','kiosk','ticket','waiting','board',
           'hallDesk','desk','office','rearRoom','turn','triage','shutter','skyDoor','garageU','atriumU','concourseU','securityU','hallU'):
  controls.append(interior[n])
 controls.extend([('market'+n,p,r) for n,p,r in read('till_poses') if n in ('entry','wall','door','back')])
 controls+=[
  ('dispatch',[-47.54,2.08,-153.9],[26,215,0]),('workbay',[-40.15,1.89,-154],[8,180,0]),
  ('westLot',[-120,44,-64],[89.998,0,0]),('eastLot',[120,44,-64],[89.998,0,0]),
  ('northLot',[7,56,105],[89.998,0,0]),('westPost',[-119,52,14],[89.998,90,0]),
  ('southLot',[-9,48,-64],[89.998,0,0]),('railLot',[121,43,105],[89.998,0,0]),
  ('annex',[-87,1.81,16],[-8,22,0]),('offices',[17,1.83,11.5],[-6,131,0]),
  ('terrace',[-77.5,1.9,-77],[-9,31,0]),('shops',[-76.5,1.81,11.6],[-6,152,0]),
  ('streetW',[-102,1.85,-49],[-7,211,0]),('streetS',[-18.65,1.87,-78.7],[-7,34,0]),
  ('streetN',[1.5,1.92,91],[-8,327,0]),('high',[-53,55,-84],[23,4,0]),
  ('cour',[-154.3,1.8,-133.5],[-7,335,0]),('garden',[13.6,10.6,35],[-8,0,0]),
  ('skyDQ',[25,32,2],[22,44,0]),('towers',[-145,49,-23],[25,143,0]),
  ('padPlan',[-8.1,30.2,31.65],[89.998,0,0]),('padWalk',[5.95,9.90,26.4],[15,291,0]),
  ('padApproach',[-19.8,12.2,36.65],[14,108,0]),('padView',[-8,10.7,36],[-9,25,0]),
  ('padOblique',[-26.8,19.8,13.5],[27,46,0]),('padGate',[-2.8,9.90,26.45],[10,81,0])]
 controls += [('courWide',[-149,30,-137],[86,0,0]),('canal',[-126,1.8,-136],[1,177,0]),
              ('postStreet',[-136.8,1.82,16],[-8,26,0]),('eastStreet',[136,1.81,-49],[-7,202,0]),
              ('railStreet',[133,1.81,122],[-9,201,0]),('parkSide',[23,1.88,90],[-9,18,0]),
              ('districtHigh',[-108,61,-92],[26,18,0]),('padSight',[-7.8,9.96,32],[-19,23,0])]
 return controls
def run(s,cmd,*args):
 if cmd=='refresh':
  key='RS53Quarter'
  lib=read(key+'_lib')
  now=scan(s,'lots_material_start')
  assert len(now)==len(read('lots_mount')) and all(unchanged(now[e['id']],e) for e in read('lots_mount'))
  mat=s.call('asset-get',assetId=lib['material'])
  assert mat['paramValue']['_MainTex']['Texture']==lib['png']
  write('lots_mat',mat)
  print(s.call('asset-save',assetId=lib['material']),flush=True)
  print(str(s.call('asset-refresh',targets=[lib['png'],lib['material']]))[:310],flush=True)
  time.sleep(1)
  ids=list(read(key+'_ids'))
  for j in range(0,len(ids),12):
   subset=ids[j:j+12]
   try:s.update(subset,ActiveSelf=False)
   finally:s.update(subset,ActiveSelf=True,visible=True,materials=[lib['material']])
  time.sleep(1)
  s.save()
  return capture(s,'lots_fixed',[p for p in poses() if p[0] in ('shops','streetW','annex','padPlan','padGate','canal')])
 if cmd=='homes':
  boxes=read('lots_homes')
  for e in read('lots_before'):
   if e['name'].startswith('Canal Road workers home'):
    boxes[e['id']]=s.call('asset-entity-get-bounding-box',assetId=s.id,entityId=e['id'])['boundingBox']
  write('lots_homes',boxes)
  print('homes',len(boxes),flush=True)
  return run(s,'extra')
 if cmd=='bounds':
  ids=('nhmeR027','nBpVpsxH','xKWNQO8S','njNpHqHL','o2E35CQf','TcX42Niy','fKehJBuV','fXIhhGOZ','rVy3q5AY','RdoYKkLt','vd8li4aG','gHycxPhH')
  for k,sel in [('furniture',lambda e:e['id'] in ids),('homes',lambda e:e['name'].startswith('Cour ') and 'home' in e['name'])]:
   boxes={e['id']:s.call('asset-entity-get-bounding-box',assetId=s.id,entityId=e['id'])['boundingBox'] for e in read('lots_before') if sel(e)}
   write('lots_'+k,boxes)
   print(k,len(boxes),flush=True)
  return
 if cmd=='pre':
  seq=poses()
  write('lots_views',seq)
  return capture(s,'lots_pre',seq)
 if cmd in ('extra','trial','final'):
  seq=poses()
  write('lots_views',seq)
  return capture(s,'lots_pre' if cmd=='extra' else 'lots_'+cmd,[p for p in seq if not args or p[0] in args])
 return mount(s,cmd)

def mount(s,cmd):
 from lots_build import KEY
 assert cmd in ('mount','check','reopen')
 assert not read('lots_qa_preview')['failed']
 base={e['id']:e for e in read('lots_before')}
 delta=read(KEY+'_edits')
 groups=read(KEY)
 start=scan(s,'lots_'+cmd+'_start')
 assert set(base)<=set(start)
 assert all(e['name'] in {KEY+' '+q['name'] for q in groups} for i,e in start.items() if i not in base)
 for i,b in base.items():
  assert unchanged(start[i],{**b,**delta.get(i,{})}) or (cmd=='mount' and unchanged(start[i],b)),(i,b['name'])
 lib=importpack(s,KEY) if cmd=='mount' else read(KEY+'_lib')
 if cmd=='mount':
  generated=create(s,KEY,lib,groups,start)
  write(KEY+'_ids',generated)
  for i,patch in delta.items():
   assert not base[i].get('scripts')
   if not eq(start[i],patch):s.update(i,**patch)
  s.save()
 else:
  generated=read(KEY+'_ids')
  assert set(start)==set(base)|set(generated)
  if cmd=='reopen':
   assert read('lots_build')['success']
   assert all(unchanged(start[b['id']],b) for b in read('lots_mount'))
   assert s.call('asset-open',assetId=s.id)['currentSceneAssetId']==s.id
   time.sleep(2)
 current=scan(s,'lots_'+cmd)
 assert set(current)==set(base)|set(generated)
 for i,b in base.items():
  assert unchanged(current[i],{**b,**delta.get(i,{})}),(i,b['name'])
 for i,q in generated.items():
  assert eq(current[i],props(q,lib)) and current[i]['ActiveSelf'] and current[i]['visible'],q['name']
  assert all(c['enable'] for c in current[i]['colliders'])
  checkbounds(s,i,q)
 print('verified',len(generated),'new',len(delta),'updated',flush=True)
 if cmd=='mount':run(s,'trial','streetW','shops','padPlan','dispatch','annex','padGate','courWide')

"""Meridian roof, stair and facade comparison via the Studio MCP camera."""
from studio_v2 import read,write,vec,D
from publish import eq
def poses():
 return [
 ('mast',[-14.56,14.35,9.5],[0,-10.5,0],610,792),
 ('north',[-8.3,6.42,56.62],[6,169.1,0],1420,554),
 ('inside',[2.50,1.82,28.68],[-6,0,0]),
 ('outside',[-20,1.84,45.66],[-7,105,0]),
 ('peek',[2.5,3.88,37],[-36,5,0]),
 ('rear',[-7,2.2,49],[-14,197,0]),
 ('landing',[5.92,3.84,38.5],[1,191,0]),
 ('roof',[6.3,9.86,27.44],[20,0,0]),
 ('escape',[-7.95,3.87,42.4],[2,271,0]),
 ('cross',[-18.7,12.1,18],[-23,0,0],680,860),
 ('rearMast',[-15.3,12.7,33.8],[-10,199,0],630,860),
 ('service',[8.96,4.4,48.43],[-2,208,0]),
 ('head',[5.84,11.76,47],[10,189,0]),
 ('seam',[.86,5.4,45.25],[3,183,0]),
 ('lower',[4.22,5.88,27.5],[0,4,0]),
 ('roofexit',[-18.42,9.86,38.61],[12,0,0]),
 ('garage',[-42.1,1.82,-143.3],[-5.4,7.94,0]),
 ('merge',[-19.4,1.8,6.35],[-24,2,0])]
def photos(s,label,select=None):
 old=s.call('camera-get-state');write(label+'_camera',old)
 group=poses() if select is None else [p for p in poses() if p[0] in select]
 write(label+'_poses',group)
 try:
  for row in group:
   n,p,r,*size=row
   if (D/label/(n+'.png')).exists():continue
   v=s.call('camera-set-state',position=vec(*p),rotation=vec(*r))
   assert 'cameraState' in v
   import time
   time.sleep(.39)
   s.photo(label+'/'+n,*(size or [940,590]))
   print(label,n,flush=True)
 finally:
  s.call('camera-set-state',**old)
  state=s.call('camera-get-state');write(label+'_restored',state)
  assert eq(old,state,.0005)
def start(s):
 s.photo('meridian_pre/user',1024,644)
 photos(s,'meridian_pre')
def retake(s,label):
 from publish import checkbounds
 import time
 e=s.call('asset-entity-get',assetId=s.id,entityId='HOU0VdaY')
 print(e['mesh'],flush=True)
 checkbounds(s,e['id'],read('RS40Stair')[0])
 old=s.call('camera-get-state')
 try:
  for n,p,r in [('lobbyB',[0,1.8,13],[-8,0,0]),('close',[2.5,3.86,36.2],[1,0,0])]:
   s.shot(label+'/'+n,p,r,940,590)
 finally:s.call('camera-set-state',**old)
 photos(s,label,{'inside','mast','cross','rearMast','landing','peek'})

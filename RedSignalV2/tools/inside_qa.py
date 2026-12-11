"""Repeatable inspection at eye height. Return the camera even on cancellation."""
from studio_v2 import D,write,vec
from publish import eq
import time
def cameras():
 fixed=[
 ('board',[152,1.87,22.80],[-9,180,0]),
 ('radio',[-47.2,1.97,-152.06],[-4,190,0]),
 ('kiosk',[151.4,1.65,21.6],[4,0,0]),
 ('rearRoom',[-13.24,1.89,37.08],[-6,180,0]),
 ('rearExit',[-14.01,1.88,36.14],[0,302,0]),
 ('triage',[7.32,1.79,25.16],[-2,5,0]),
 ('shutter',[2.18,1.86,24.35],[-7,0,0]),
 ('southTurn',[6.31,3.96,33.3],[-9,179,0]),
 ('skyDoor',[6.12,8.83,33.19],[-9,182,0]),
 ('hallEast',[4.14,1.89,25.75],[0,79,0]),
 ('hallDesk',[-3.22,1.87,25.15],[1,292,0]),
 ('office',[-12.8,1.84,31.54],[0,108,0]),
 ('store',[-17.02,1.91,35.1],[0,55,0]),
 ('desk',[-9.8,1.89,31.23],[6,181,0]),
 ('arrival',[.56,1.85,23.28],[-5,5,0]),
 ('relay',[-4.53,1.84,25.3],[-4,0,0]),
 ('turn',[4.24,5.88,27.5],[0,4,0]),
 ('steps',[2.50,1.82,28.68],[-6,0,0]),
 ('lookout',[2.5,3.88,37],[-36,5,0]),
 ('garageDesk',[-45.4,1.84,-151.25],[0,155,0]),
 ('garageMedic',[-39.1,1.81,-150.85],[-5,83,0]),
 ('garageDoor',[-46.2,1.82,-151.31],[-8,-14,0]),
 ('shopCooler',[-20.8,1.81,-96.45],[5,47,0]),
 ('shopShelf',[-21,1.77,-96.38],[3,272,0]),
 ('shopTill',[-21.58,1.79,-95.76],[4,147,0]),
 ('atriumLift',[14,1.83,82.15],[-4,0,0]),
 ('atriumDesk',[13.33,1.76,80.47],[5,320,0]),
 ('ticket',[153.32,1.80,13.0],[-3,90,0]),
 ('waiting',[152,1.86,16.90],[1,180,0]),
 ('Aentry',[-43.93,1.84,-141.91],[-4,172,0]),
 ('Mentry',[-21.02,1.77,-103.31],[0,0,0]),
 ('Centry',[14.0,1.86,76.44],[-3,0,0]),
 ('Eentry',[146.66,1.85,20.1],[0,90,0])]
 rooms=[('garage',[-43,1.87,-151]),('shop',[-21,1.84,-94.5]),('security',[-9,1.85,29.3]),
        ('hall',[0,1.9,25.6]),('concourse',[153,1.86,17]),('atrium',[14,1.8,81])]
 return fixed+[(n+side,p,[0,90*j,0] if j<4 else [-72,0,0])
               for n,p in rooms for j,side in enumerate('NESWU')]
def shoot(s,folder,subset='all'):
 seq=cameras()
 if subset!='all':seq=[p for p in seq if p[0] in subset.split(',')]
 assert seq and len(set(p[0] for p in seq))==len(seq)
 saved=s.call('camera-get-state')
 write(folder+'_camera',saved);write(folder+'_poses',seq)
 try:
  for name,pos,rot in seq:
   if (D/folder/(name+'.png')).is_file():continue
   response=s.call('camera-set-state',position=vec(*pos),rotation=vec(*rot))
   assert 'cameraState' in response
   time.sleep(.30)
   s.photo(folder+'/'+name,940,590)
   print(folder,name,flush=True)
 finally:
  s.call('camera-set-state',**saved)
  end=s.call('camera-get-state');write(folder+'_restored',end)
  assert eq(saved,end,.0005)

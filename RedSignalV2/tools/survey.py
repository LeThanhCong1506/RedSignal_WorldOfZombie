"""Diagnostic overhead capture with temporary fog range. Restore weather and verify."""
from studio_v2 import read,write,D,vec
from publish import eq,props
import time
def survey(s):
 f='U0aquHSf';origin=read('old-camera')
 release={e['id']:e for e in read('release')}
 sky=release[f]
 def readsky():return s.call('asset-entity-get',assetId=s.id,entityId=f)
 def flush():
  s.save()
  print(s.call('asset-open',assetId=s.id),flush=True)
  time.sleep(2.0)
 restore={k:sky[k] for k in ('enableFog','startDistance','endDistance','density')}
 try:
  try:
   assert eq(readsky(),restore)
   s.update(f,enableFog=False,startDistance=580,endDistance=900,density=.00001)
   flush()
   s.shot('survey/master',[0,456,10],[90,0,0],1700,1700)
   s.shot('survey/blocks',[-60,195,-242],[38,13,0],1440,920)
   s.shot('survey/streets',[-17,215,-36],[90,0,0],1080,1570)
  finally:
   s.update(f,**restore)
   flush()
   assert eq(readsky(),restore)
  print('Original fog restored and reloaded',flush=True)
  for n,p,r in read('retry'):
   if n in ('avenue','beaconA','car','M06','busEast','V17eye','market','park','switch','security','landingPeek','towerAir'):
    s.shot('survey/'+n,p,r,940,590)
  for n,p,r in [
    ('street2',[.6,2,6.5],[6,182,0]),
    ('tower',[-12,14,24],[-11,23,0]),
    ('spire',[14,10.5,37],[-14,0,0]),
    ('garage',[-48,1.88,-132],[0,157,0]),
    ('bus',[-5.1,1.78,-12.2],[2,226,0]),
    ('signal',[-42.1,1.82,-115],[-6,9.6,0])]:
    s.shot('survey/'+n,p,r,1120,700)
  current={e['id']:e for e in s.scan('delivery')}
  assert release.keys()==current.keys()
  bad=[k for k,v in release.items() if not eq(current[k],v,.0002)]
  write('survey_changes',bad)
  print('differences',bad[:5],flush=True)
 finally:s.call('camera-set-state',**origin)

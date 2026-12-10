"""Independent visual retest after resource reload; restore the user's camera."""
from studio_v2 import D,read,write,vec
from verify_scene import shoot
import time
def capture(s):
 f='U0aquHSf'
 def snap(n,x,y,z,pitch,yaw,w,h):
  s.shot('final/'+n,[x,y,z],[pitch,yaw,0],w,h)
 start=read('old-camera')
 old=s.call('asset-entity-get',assetId=s.id,entityId=f)
 assert old['enableFog'] and old['lightIntensity']==0
 try:
  try:
   s.update(f,enableFog=False)
   snap('plan',0,406,9,90,0,1550,1550)
   snap('planning',-33,230,-205,43,10,1420,888)
  finally:
   s.update(f,enableFog=old['enableFog'])
   sky=s.call('asset-entity-get',assetId=s.id,entityId=f)
   assert all(old[v]==sky[v] for v in ('enableFog','endDistance','lightIntensity','fogColor','startDistance'))
   s.save()
  print('weather restored',flush=True)
  poses=read('retry')
  poses+=[v for v in read('validation_poses') if v[0] in ['M01','B','Bin','station','moved_A','moved_marketIn','switch','ring','ticketsE','helipad','lobbyC','C','sky','M12','V23','M06','V26','V12','V11south','south','garageS','shopS','securityS','hallN','hallW','exitB','lobbyW','atriumS','crossing','beaconMerge'] and v[0] not in [q[0] for q in poses]]
  poses+= [
   ['C_hero',[-14,17,41],[-7,34,0]],['C_park',[15,2,41],[-19,359,0]],
   ['roofWide',[-10,10.6,31],[-13,24,0]],['clinic',[-3.33,1.74,24.8],[2,-53,0]],
   ['ambulance',[-44.33,1.75,-115.5],[3,-52,0]],
   ['eastPlaza',[135,3.5,21],[357,113,0]],['avenueNorth',[1.87,2.11,-14],[357,-2,0]],
   ['avenueSouth',[3,2.01,9],[0,185,0]],['entryOld',[-42,2,-122],[2,2,0]],
   ['streetGarden',[-44.8,1.8,-72],[0,0,0]],['marketEast',[-12.9,4,-93],[3,265,0]],
   ['marketBack',[-18.6,2,-81],[0,-160,0]],['lobbyBack',[-10.7,1.84,31],[2,173,0]],
   ['lobbyReception',[-4.37,1.9,24.94],[1,-75,0]],['returnA',[-43.6,1.85,-156],[2,0,0]],
   ['stairsReverse',[2.55,3.88,37],[3,177,0]],['shelterNorth',[-11.8,1.8,56.23],[1,310,0]],
   ['AerialB',[-12,37,10],[48,8,0]],['AerialA',[-46,59,-180],[56,5,0]],
   ['AerialM',[-35,56,-122],[55,16,0]],['AerialE',[125,48,25],[49,105,0]],
   ['StreetC',[13.8,1.8,55],[-23,0,0]],['lobbyCorner',[12.9,1.83,81],[0,43,0]]]
  write('release_poses',poses)
  shoot(s,'final',poses)
 finally:s.call('camera-set-state',**start)

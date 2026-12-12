"""Rejoin the former Rescue 07 footprint with V17, the drop-off and the market."""
from studio_v2 import read,write,D,vec
from geometry import Model,xyz
from math import cos,sin,radians,atan2,degrees,hypot
import numpy as np,filecmp
KEY='RS44StationYard'
TARGET='NRBC54ME'

def plan(scene):
 by={e['id']:e for e in scene}
 assert by[TARGET]['name']=='RS35District Move01'
 assert xyz(by['CHruqp5T'])==(-43,.08,-151)
 edits={}
 def slab(i,name,x0,x1,z0,z1,h):
  e=by[i];assert e['name']==name
  t=e['scale']['y']
  edits[i]=dict(position=vec((x0+x1)/2,h-t/2,(z0+z1)/2),scale=vec(x1-x0,t,z1-z0))
 slab('nConrRFw','Ambulance forecourt',-52,-34,-144,-140.06,.115)
 slab('Rc7Zcdfg','Garage public approach',-49,-41,-106.9,-81,.107)
 slab('wuDiCiuz','Garage approach sidewalk -1',-51,-49,-106.9,-81,.182)
 slab('e7THEBzg','Garage approach sidewalk 1',-41,-39,-106.9,-81,.182)
 slab('PiwMG6cd','Market approach path',-39,-28.6,-95,-83,.18)
 slab('MHPG1vjW','Triage apron',-74,-47.55,-128.75,-119.6,.11)
 slab('zDIU2bV4','Triage west court',-74,-52,-119.6,-95,.085)
 slab('JbXan9Tu','Fleet store apron',-74,-52,-95,-83,.11)
 for i in ('eTORya3o','TmCNKWLQ','w75zrh0z','rvtt09St','WJqrMFHa','JEFC2tRx','TqJwbv6T','QgacYa5U','Z5mQ2Tim'):
  e=by[i]
  assert not e.get('scripts')
  # The rotation of the field tent places its long axis along Z.
  y=.1 if i=='w75zrh0z' else (.085 if i=='rvtt09St' else e['position']['y']+.085)
  edits[i]=dict(position=dict(e['position'],y=y))
 # Pallets against the north side of the treatment area, channel fences flush with the footway.
 for i,x,z in [('mzSrpmJM',-51.64,-103.96),('lK14vsbR',-51.64,-99.91)]:
  assert by[i]['name']=='Station yard fence'
  edits[i]=dict(position=vec(x,.168,z))
 return edits

def model(scene,junction=False,gardens=None):
 m=Model();m.group('Campus',(-42,1,-119))
 m.signs=list(map(tuple,read('RS35District_signs')))
 B=m.box;C=m.collision
 def face(points,y,key):
  m.quad([(x,y,z) for x,z in points],key,(0,1,0))
 def flat(x0,x1,z0,z1,y,key):
  assert x0<x1 and z0<z1
  face([(x0,z0),(x0,z1),(x1,z1),(x1,z0)],y,key)
 def line(x,z,u,v,y,width,key):
  length=hypot(u-x,v-z);dx=(v-z)*width/(2*length);dz=(x-u)*width/(2*length)
  face([(x-dx,z-dz),(x+dx,z+dz),(u+dx,v+dz),(u-dx,v-dz)],y,key)
 def solid(x0,x1,z0,z1,y,key,collision=True):
  p=((x0+x1)/2,(y-.026)/2,(z0+z1)/2);dims=(x1-x0,y+.026,z1-z0)
  B(p,dims,key)
  if collision:C(p,dims)
 def label(idx,x,y,z,w,yaw=0):
  text,aspect,style=m.signs[idx]
  m.sign((x,y,z),w,w/aspect,text,yaw,style)
 def arrow(x,z,y,yaw,length,key):
  t=radians(yaw);dx=sin(t);dz=cos(t)
  def pt(l,w):return (x+length*(l*dx+w*dz),z+length*(l*dz-w*dx))
  face([pt(-.48,-.05),pt(.13,-.05),pt(.13,.05),pt(-.48,.05)],y,key)
  face([pt(.1,-.21),pt(.5,0),pt(.1,.21)],y+.001,key)
 def drain(x,z,y,w,d):
  flat(x-w/2,x+w/2,z-d/2,z+d/2,y,'metal')
  flat(x-w*.44,x+w*.44,z-d*.414,z+d*.414,y+.003,'black')
  for t in range(-4,5):
   v=z+d*t*.085
   flat(x-w*.455,x+w*.455,v-.017,v+.017,y+.005,'chrome')
 def post(x,z,y,red=False):
  B((x,y+.047,z),(.256,.09,.256),'metal')
  m.tube((x,y+.078,z),(x,y+.864,z),.082,'red' if red else 'dark',8)
  for h in (.602,.73):
   m.tube((x,y+h,z),(x,y+h+.066,z),.087,'ivory' if red else 'amber',8)
  B((x,y+.88,z),(.153,.034,.153),'chrome')
  C((x,y+.45,z),(.186,.90,.186))
 def bed(x0,x1,z0,z1,h):
  x=(x0+x1)*.5;z=(z0+z1)*.5;w=x1-x0;d=z1-z0
  C((x,h+.28,z),(w,.56,d))
  if gardens is not None:
   gardens.bed(m,x0,x1,z0,z1,h)
   return
  B((x,h+.164,z),(w,.328,d),'stone')
  B((x,h+.322,z),(w+.043,.067,d+.043),'concrete')
  B((x,h+.358,z),(w-.334,.022,d-.334),'wood')
  # Low planted bands with staggered crowns and irregular silhouettes.
  vertical=d>w
  length=max(d,w)-.51;cross=min(d,w)-.49;n=max(1,round(length/1.12))
  for j in range(n):
   a=length*((j+.5)/n-.5);dx=0 if vertical else a;dz=a if vertical else 0
   tw,td=(cross,length/n) if vertical else (length/n,cross)
   H=.17+(j*19%7)*.019
   B((x+dx,h+.348+H*.5,z+dz),(tw*.98,H,td*.96),'green',(-1)**j*2.5)
   for k in range(5):
    ang=radians(72*k+13*j);u=x+dx+tw*.29*cos(ang);v=z+dz+td*.29*sin(ang)
    B((u,h+.376+H,v),(.32,.134,.29),'green' if (j+k)%4 else 'trim',k*47+j*31)
 # Preserve the three existing signs and the triage trolley in this shared mesh.
 label(16,-47.9,2.62,-157.73,4.35)
 label(17,-35,1.946,-101.49,3.68,180)
 label(35,-35,1.946,-101.308,3.36)
 for x in (-54.90,-48.46 if junction else -48.02):
  B((x,1.19,-119.6),(.112,2.196,.112),'metal')
  B((x,.224,-119.6),(.328,.271,.325),'concrete')
 B(((-51.68 if junction else -51.46),2.314,-119.6),((6.658 if junction else 7.098),.135,.17),'trim')
 B(((-51.68 if junction else -51.46),1.59,-119.6),((6.40 if junction else 6.84),1.286,.086),'panels')
 C(((-51.68 if junction else -51.46),1.19,-119.6),((6.574 if junction else 7.014),2.23,.169))
 label(18,(-51.68 if junction else -51.46),1.60,-119.675,4.12,180)
 label(18,(-51.68 if junction else -51.46),1.60,-119.525,4.12)
 for x in (-55.57,-54.47):
  for z in (-109.78,-109.21):
   B((x,.509,z),(.05,.766,.05),'metal')
   B((x,.177,z),(.096,.126,.12),'rubber')
 for y in (.355,.875):B((-55.02,y,-109.49),(1.19,.055,.66),'chrome')
 for y,w,h,key in [(1.064,.56,.326,'red'),(1.125,.57,.073,'white'),(1.25,.25,.053,'dark')]:
  B((-55.22,y,-109.49),(w,h,.41 if key!='dark' else .09),key)
 C((-55.02,.614,-109.49),(1.2,1,.66))
 if junction:
  import junction_yard as yard
  yard.floors(m,solid,flat,line)
 else:
  # Continuous single lane from M35 to the 8 m northern carriageway.
  solid(-47.55,-43.55,-128.75,-106.9,.107,'asphalt')
  solid(-52,-47.55,-119.6,-106.9,.034,'asphalt')
  solid(-43.55,-32.4,-128.75,-109.45,.182,'concrete')
  solid(-41,-32.4,-109.45,-106.9,.182,'concrete')
  solid(-43.55,-41,-109.45,-106.9,.107,'asphalt')
  solid(-32.4,-15.6,-131.94,-124.1,.145,'concrete')
  solid(-38.5,-32.4,-131.94,-128.75,.145,'concrete')
  solid(-39,-28.6,-106.9,-95,.182,'concrete')
  solid(-52,-51,-106.9,-83,.182,'concrete')
  # Surface returns on either side of the flared throat.
  face([(-47.55,-108.62),(-49,-106.9),(-47.55,-106.9)],.107,'asphalt')
  m.quad([(-47.55,.034,-108.62),(-47.55,.107,-108.62),(-49,.107,-106.9),(-49,.034,-106.9)],'trim',(-1,0,-1))
  for j in range(4):
   x=-43.32+.54*j
   line(x,-109.31,x+.34,-108.97,.117,.081,'ivory')
  # A short concrete island at the ambulance pull-out. Open to the driver.
  flat(-52,-49,-107.43,-106.902,.044,'warning')
  for x0,x1,z0,z1,y in [(-47.55,-43.55,-128.75,-108.64,.107),(-49,-41,-106.9,-96,.107)]:
   for x in (x0+.155,x1-.155):
    line(x,z0+.04,x,z1-.03,y+.008,.085,'white')
  line(-47.395,-108.6,-48.845,-106.915,.118,.087,'white')
  line(-43.704,-109.48,-41.155,-106.897,.119,.084,'white')
  for z in (-124.52,-111.61):arrow(-45.55,z,.119,0,2.62,'white')
  # Crossing at the continuous east-west path. Keep sight lines open on the turn.
  for j in range(9):
   x=-48.72+j*.872
   flat(x,x+.438,-105.82,-103.22,.119,'white')
  for x in (-49.238,-40.786):
   flat(x-.141,x+.141,-105.82,-103.22,.191,'warning')
 for x in (-37.66,-33.96,-30.26):
  line(x,-91.72,x,-85.77,.192,.112,'ivory')
 line(-37.71,-85.77,-30.204,-85.77,.192,.114,'ivory')
 for x in (-35.81,-32.11):
  B((x,.264,-86.269),(1.702,.172,.159),'dark')
  B((x,.355,-86.269),(1.23,.026,.126),'yellow')
 for i in range(10):
  x=-37.615+i*.734
  line(x,-93.399,x+.609,-92.228,.191,.078,'yellow')
 if junction:
  yard.details(m,B,flat,line,arrow,drain,post)
 else:
  # Transverse stop, yield triangles and a high visibility walking connection to the tent.
  line(-47.27,-120.34,-43.75,-120.34,.12,.245,'white')
  for i in range(6):
   x=-47.29+i*.587
   flat(x,x+.31,-119.38,-117.414,.12,'white')
  for z in (-118.58,-116.21,-113.24,-110.28):
   line(-47.69,z-.62,-47.69,z+.62,.045,.105,'yellow')
  for x in (-51.668,-47.84):
   line(x,-115.52,x,-107.84,.047,.112,'ivory')
  line(-51.668,-107.84,-47.84,-107.84,.047,.113,'ivory')
  for j in range(8):line(-51.89+j*.488,-117.18,-51.48+j*.488,-115.9,.046,.093,'yellow')
  for x in (-50.84,-48.48):
   B((x,.118,-108.196),(.85,.169,.19),'trim')
   B((x,.21,-108.196),(.558,.023,.149),'yellow')
  # Paint the flush joint between the market approach and the station walkway.
  for z in (-128.56,-117.375,-110.5,-106.94,-102.055):
   flat(-43.45 if z<-108 else -40.877,-40.78 if z<-108 else -39.184,z-.091,z+.091,.19,'warning')
  for z0,z1 in [(-128.51,-119.48),(-117.25,-109.52)]:
   flat(-43.55,-43.39,z0,z1,.188,'stone')
   flat(-43.377,-43.315,z0,z1,.189,'yellow')
  for z in (-126.61,-122.94,-119.29,-115.64):line(-42.11,z,-42.11,z+1.9,.194,.121,'amber')
  line(-42.11,-113.74,-40.45,-112.06,.195,.116,'amber')
  line(-40.46,-112.06,-36.09,-109.49,.195,.116,'amber')
  line(-36.12,-109.49,-35,-108.14,.195,.12,'amber')
  line(-35,-108.15,-35,-104.58,.195,.12,'amber')
  for x in (-37.35,-32.72):line(x-.79,-104.51,x+.79,-104.51,.195,.107,'amber')
  arrow(-38.827,-104.49,.197,-90,1.332,'amber')
  arrow(-30.45,-104.49,.197,90,1.332,'amber')
  for x,z in [(-43.04,-128.32),(-40.61,-128.32),(-43.02,-116.89),(-43.04,-120.05),(-40.41,-107.38)]:
   post(x,z,.182)
  for z in (-127.03,-120.98,-115.78,-109.87):drain(-44.04,z,.119,.374,.935)
  for z in (-101.07,-93.56,-86.19):drain(-41.476,z,.119,.348,.859)
  # Square paving on both approaches, with expansion joints at the office return.
  for x0,x1,z0,z1,y in [(-43.54,-32.41,-128.75,-109.51,.182),(-38.99,-32.41,-109.51,-106.901,.182),
      (-38.99,-28.61,-106.896,-95.012,.182),(-38.48,-15.65,-131.93,-128.76,.145),(-32.39,-15.65,-128.75,-124.13,.145),
      (-51.96,-49.01,-106.89,-81.1,.182),(-40.99,-39.01,-106.89,-81.1,.182)]:
   for i in range(1,round((x1-x0)/2)):
    x=x0+(x1-x0)*i/round((x1-x0)/2);line(x,z0,x,z1,y+.0028,.026,'trim')
   for i in range(1,round((z1-z0)/2)):
    z=z0+(z1-z0)*i/round((z1-z0)/2);line(x0,z,x1,z,y+.0029,.024,'trim')
 for x,z,w,d in [(-60.45,-125.51,18.6,5.97),(-63.42,-100.15,17.33,6.22),(-68.72,-111.22,7.39,12)]:
  for i in range(1,round(w/3)):
   a=x-w/2+i*w/round(w/3);line(a,z-d/2,a,z+d/2,.114 if z<-120 else .089,.037,'trim')
  for i in range(1,round(d/3)):
   a=z-d/2+i*d/round(d/3);line(x-w/2,a,x+w/2,a,.114 if z<-120 else .089,.037,'trim')
 # Accessible ramp lips and two wheel tracks from the relocated garage to V17.
 for x in (-51.55,-43.4,-34.51):
  flat(x-.092,x+.092,-143.92,-140.11,.122,'yellow')
 for x in (-47.47,-38.62):
  for u in (-1.091,1.091):
   flat(x+u-.158,x+u+.158,-143.98,-140.09,.121,'trim')
  line(x-2.78,-141.01,x+2.78,-141.01,.124,.156,'ivory')
 for x in (-51.46,-34.59):drain(x,-142.287,.128,.425,1.248)
 # Fitted service slots, non-parking clear zones and a segregated supply walk.
 for x in (-71.81,-68.62,-65.43,-62.24,-59.05):
  line(x,-128.23,x,-122.78,.12,.101,'ivory')
  if x>-71:
   B((x-1.56,.193,-123.24),(1.64,.17,.202),'metal')
   B((x-1.56,.284,-123.24),(1.101,.017,.168),'yellow')
 line(-71.86,-122.78,-59,-122.78,.12,.116,'ivory')
 for k in range(9):
  x=-56.89+.729*k
  line(x,-124.64,x+1.24,-122.35,.121,.121,'yellow')
 for z in (-124.64,-122.35):line(-56.89,z,-49.79,z,.121,.118,'yellow')
 for x in (-63.77,-56.38):line(x,-106.994,x,-104.05,.099,.092,'white')
 for z in (-106.99,-104.05):line(-63.77,z,-56.38,z,.099,.092,'white')
 for z in (-108,-116,-97):
  drain(-65,z,.093,.51,1.071)
 line(-65.006,-118.68,-65.006,-96.15,.091,.088,'amber')
 line(-52.23,-118.68,-52.23,-96.15,.093,.087,'amber')
 for i in range(4):
  x=-65.92-i*1.825
  flat(x-.69,x+.69,-118.93,-118.81,.094,'yellow')
 # Low islands flank the two routes without obscuring the red beacon.
 bed(-39.65,-37.59,-124.46,-117.54,.182)
 bed(-37.94,-33.15,-100.82,-98.61,.182)
 bed(-31.48,-26.66,-130.61,-128.78,.145)
 bed(-21.27,-16.86,-130.61,-128.78,.145)
 bed(-71.65,-66.97,-100.17,-98.29,.085)
 bed(-59.57,-54.13,-99.91,-98.11,.085)
 # Timber seat backs toward the planters, with simple seat-height collision.
 for x,z in ((-28.99,-128.017),(-19.07,-128.017)):
  if gardens is not None:
   gardens.seat(m,x,z)
   C((x,.497,z),(2.431,.72,.607))
   continue
  for j in (-1,1):B((x+j*.862,.395,z),(.119,.49,.517),'metal')
  for j in (-1,0,1):B((x,.668,z+j*.186),(2.423,.068,.159),'wood')
  B((x,.933,z-.27),(2.394,.265,.086),'wood')
  C((x,.497,z),(2.431,.72,.607))
 assert len(m.signs)==len(read('RS35District_signs'))
 return m

def make(key=KEY):
 source=read('apron_before')
 edits=plan(source);m=model(source)
 m.save(key)
 assert filecmp.cmp(D/(key+'.png'),D/'RS35District.png',shallow=False)
 write(key+'_patch',edits)
if __name__=='__main__':make('RS45StationTrim')

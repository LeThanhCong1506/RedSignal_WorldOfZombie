"""Furnish the three playable blocks without moving the shutter or its trigger."""
import math
def build(m,a,legacy_mast=True,landing_label=(4.42,3.64,39.461)):
 B=m.box;T=m.tube;S=m.sign
 def label(p,w,h,t,yaw,style='navy'):
  sn=math.sin(math.radians(yaw));cs=math.cos(math.radians(yaw))
  B((p[0]-.026*sn,p[1],p[2]-.026*cs),(w+.04,h+.04,.044),'dark',yaw)
  S(p,w,h,t,yaw,style)
 def case(x,y,z,w,h,d,key='red',yaw=0):
  B((x,y+h/2,z),(w,h,d),key,yaw)
  B((x,y+h+.012,z),(w+.056,.045,d+.042),'metal',yaw)
  for u in (-.37,.37):
   B((x+w*u,y+h*.5,z),(w*.045,h+.02,d+.017),'trim',yaw)
 def wallbank(x,y,z,w,h,rows):
  B((x,y+h/2,z),(w,h,.44),'dark')
  for j in range(rows):
   d=w/rows;xx=x-w/2+d*(j+.5)
   B((xx,y+h*.5,z+.213),(d-.028,h-.08,.052),'trim' if j%3 else 'metal')
   B((xx,y+h-.285,z+.243),(.65*d,.16,.015),'vents')
   B((xx+.32*d,y+.92,z+.27),(.034,.21,.065),'chrome')
   B((xx,y+h-.51,z+.247),(.23,.073,.009),'ivory')
 def conduit(x,y,z,length):
  for dy in (0,.14):T((x,y+dy,z),(x+length,y+dy,z),.036,'chrome',8)
  for i in range(6):B((x+i*length/5,y+.07,z),(.075,.32,.115),'metal')
 def light(p,w,h):
  x,y,z=p
  B((x,y,z),(w,.065,h),'dark');B((x,y-.04,z),(.925*w,.035,.83*h),'lamp')
 def banded(x,z,w,h,s,y=0):
  for u in range(s+1):
   xx=x-w/2+w*u/s
   B((xx,y+h/2,z),(.065,h,.125),'chrome')
  for j in [0,h]:B((x,y+j,z),(w+.06,.076,.13),'metal')
 def floor(x,y,z,w,d,mat):
  m.quad([(x-w/2,y,z-d/2),(x+w/2,y,z-d/2),(x+w/2,y,z+d/2),(x-w/2,y,z+d/2)],mat,(0,1,0))
 # Rescue Station A. Keep three spawn pads and line to both garage bays clear.
 m.group('A_Dispatch',(-43,2.5,-151))
 label((-43,4.84,-143.329),6.91,1.055,'RESCUE STATION   07',0,'red')
 for x,t in [(-47.1,'BAY   01'),(-38.85,'BAY   02')]:
  label((x,4.05,-143.40),1.5,.38,t,0,'black')
  for y in (3.79,5.46):B((x,y,-143.49),(8,.072,.14),'metal')
  for u in (-3.68,3.68):
   B((x+u,2.2,-143.79),(.145,4.25,.11),'chrome')
   B((x+u,.72,-143.69),(.155,.86,.053),'warning')
  B((x,.181,-144.38),(7.1,.022,.23),'grid')
  for z in (-146,-150,-154):
   light((x,4.83,z),2.55,.28)
   for dx in (-1,1):B((x+dx,5.07,z),(.035,.46,.035),'trim')
 wallbank(-44.12,.18,-157.52,3.45,2.21,6)
 m.collision((-44.12,1.28,-157.52),(3.47,2.21,.53))
 label((-44.12,2.8,-157.63),3.1,.47,'CREW   /   07',0)
 conduit(-51,3.78,-157.63,16)
 # Ventilation trunk with access plates and angled support rods.
 B((-35.55,4.72,-151.2),(.72,.44,12.35),'metal')
 for z in (-146,-148,-150,-152,-154,-156):
  B((-35.55,4.72,z),(.78,.51,.079),'dark')
  B((-35.93,4.72,z-.4),(.026,.28,.53),'vents')
  T((-51.05,3.68,z),(-49.76,5.21,z),.056,'metal',6)
 # Service cabinets, drawers, first-aid wall and radio dispatch station.
 B((-39.23,.74,-157.27),(4.55,1.13,.83),'trim')
 B((-39.23,1.345,-157.27),(4.72,.09,.91),'wood')
 m.collision((-39.23,.765,-157.27),(4.67,1.19,.9))
 for i in range(4):
  x=-40.93+i*1.13
  for row in range(3):
   y=.39+.34*row
   B((x,y,-156.847),(1.06,.305,.032),'metal')
   B((x,y+.073,-156.807),(.54,.045,.052),'chrome')
 B((-39.2,2.18,-157.69),(4.36,1.48,.065),'grid')
 for j in range(8):
  x=-40.92+.45*j;T((x,2.47,-157.58),(x,1.83+.2*(j%3),-157.58),.023,'chrome',6)
  B((x,2.49,-157.58),(.155,.1,.061),'amber' if j%2 else 'red')
 case(-38.07,1.4,-157.25,.91,.42,.55)
 T((-41.95,.18,-157.34),(-41.95,1.1,-157.34),.26,'red',12)
 for h in [.28,.77,1.1]:T((-41.95,h,-157.34),(-41.95,h+.04,-157.34),.27,'metal',12)
 for side in (-1,1):
  x=-43+side*8.17
  B((x,2.43,-151),(.14,1.1,6.2),'glass')
  for j in range(7):B((x-.076*side,2.43,-154+j),(.07,1.12,.06),'chrome')
  for h in (1.85,2.99):B((x-.07*side,h,-151),(.13,.07,6.22),'ivory')
 for z in (-154.25,-150.25,-146.25):
  for x in (-49.25,-44.08,-41.92,-36.7):B((x,.175,z),(.094,.016,1.94),'yellow')
 # Market. 3.7 m clear central aisle, inset refrigeration, stock and checkout.
 m.group('M_Retail',(-21,2.25,-94.5))
 label((-21,4.365,-102.92),6.91,1.06,'WESTSIDE MARKET',180,'green')
 for x,w in [(-24.32,2.12),(-17.39,1.63)]:
  B((x,1.91,-102.101),(w,2.13,.12),'glass')
  banded(x,-102.179,w,2.12,2,.85)
  B((x,.82,-102.18),(w+.16,.09,.23),'stone')
  for u in (-.23,.23):B((x+u*w,2.69,-102.18),(.28,.036,.037),'lamp')
 label((-24.32,1.68,-102.218),1.69,.61,'GROCERY|OPEN  24 HRS',180,'red')
 label((-17.39,1.68,-102.218),1.38,.5,'ATM   INSIDE',180,'navy')
 for x in (-22.52,-18.69):B((x,1.71,-102.03),(.095,3.02,.26),'metal')
 B((-20.61,.209,-101.4),(3.56,.012,1.04),'rubber')
 B((-21,4.236,-94.5),(9.3,.018,14.37),'ceiling')
 for z in (-99.7,-96.1,-92.5,-89.1):
  for x in (-23.3,-18.7):light((x,4.12,z),1.74,.31)
 B((-16.36,3.65,-94.5),(.19,.48,14.3),'green')
 label((-20.6,3.45,-87.27),3.55,.56,'DELIVERIES   /   EXIT',180,'green')
 label((-17.408,1.929,-93.441),3.77,.371,'COLD DRINKS   /   02',270,'navy')
 label((-17.62,2.816,-98.61),2.2,.5,'CHECKOUT   01',180,'green')
 for x in [-18.46,-16.8]:B((x,3.64,-98.61),(.024,1.19,.024),'metal')
 B((-18.1,1.37,-99),(.73,.42,.073),'dark');B((-18.1,1.37,-99.044),(.64,.35,.025),'glasslit')
 B((-18.1,.94,-99.53),(1.95,.09,.31),'wood')
 for j in range(5):
  x=-18.72+.335*j
  B((x,1.158,-99.51),(.22,.32,.18),('red','amber','green','blue','yellow')[j])
  B((x,1.18,-99.607),(.176,.089,.015),'ivory')
 # Packaged goods through the window behind the abandoned central aisle.
 for z0 in [-99.66,-96.63,-93.61,-90.64]:
  B((-25.55,1.26,z0),(.17,2.11,2.65),'wood')
  for h in (1.54,1.99,2.43):
   B((-25.176,h,z0),(.85,.069,2.69),'ivory')
   B((-24.741,h,z0),(.038,.09,2.66),'green')
   for k in range(7):
    z=z0-1.05+.346*k
    if (k+round(h*10)+int(z0))%6==1:continue
    key=['amber','blue','red','trim','green'][(k//2+int(z0)+int(h*6))%5]
    if h<2.43:
     B((-24.972,h+.195,z),(.28,.31,.284),key)
     B((-24.824,h+.214,z),(.012,.085,.211),'ivory')
    else:T((-24.94,h+.04,z),(-24.94,h+.261,z),.113,key,7)
 for j in range(3):
  z=-89.96+1.1*j
  case(-17.03,.23,z,1,.84,.94,'wood')
  if j!=1:case(-17.1,1.13,z,.81,.64,.65,'ivory')
 m.collision((-17.03,.675,-88.87),(1.06,.96,3.03))
 for z in (-95.3,-92.07,-89.85):
  B((-21,.208,z),(.09,.009,.92),'green')
 # Lobby B. Protect the west observation window, shutter and switch lane.
 m.group('B_Reception',(-4,2.2,26.0))
 label((0,5.22,23.583),8.4,1.34,'MERIDIAN  TOWER|EVACUATION   CENTER   B',180)
 for x in (-20.8,-18.2,-7.5,6.47,11.17):
  B((x,4.075,23.64),(.34,7.994,.4),'stone')
  B((x,.67,23.56),(.45,.97,.54),'metal')
 for x in (-4.61,4.61):
  B((x,1.925,23.88),(2.16,3.29,.09),'glass')
  banded(x,23.8,2.17,3.26,2,.28)
  B((x,1.37,23.73),(2.06,.103,.022),'amber')
  m.collision((x,1.925,23.88),(2.16,3.29,.09))
 for x in [-5,-2.5,0,2.5,5]:light((x,3.74,23.23),.74,.22)
 B((0,3.98,23.241),(13.6,.107,1.26),'chrome')
 label((-1.6,2.05,27.708),2.66,1.01,'<   SECURITY|ROOF   /   STAIRS   >',180)
 label((-4.55,2.48,27.435),1.76,.485,'MAIN  BREAKER',180,'gold')
 label((-7.83,2.10,27.57),2.61,1.19,'NIGHT  SHIFT|RADIO   /   04',180,'green')
 label(landing_label,1.83,.715,'TO ROOF   >',180,'green')
 label((2.5,3.37,27.495),3.45,.45,'ACCESS  B   /   HELIPAD',180,'red')
 for x in (.27,4.69):B((x,1.62,27.579),(.17,2.95,.16),'warning')
 # Do not attach anything to the moving shutter.
 B((-8.5,1.456,26.015),(6.75,.074,.46),'wood')
 B((-8.5,.781,25.95),(6.47,1.042,.065),'panels')
 label((-8.5,.892,25.879),3.06,.43,'SECURITY   /   24 H',180)
 for x in (-11.7,-10.24,-8.8,-7.25,-5.23):
  B((x,2.27,26.02),(.053,1.6,.09),'metal')
 for x in (-10.95,-6.31):
  B((x,1.519,25.958),(.48,.032,.29),'ivory')
  B((x-.085,1.54,25.883),(.26,.008,.024),'red')
 for x in (-15.1,-13.24):
  case(x,.231,31.7,1.35,.88,.802,'trim')
  case(x,.231,30.72,1.35,.63,.802,'wood')
 m.collision((-14.2,.672,31.22),(3.32,.88,1.93))
 B((-14.42,2,32.851),(2.51,1.61,.064),'wood')
 for j in range(8):
  B((-15.18+(j%4)*.515,1.66+(j//4)*.68,32.8),(.396,.51,.035),'ivory')
  B((-15.18+(j%4)*.515,1.85+(j//4)*.68,32.776),(.32,.045,.018),'red')
 for x in (-14,-9,-4,8):
  light((x,4.345,25.455),1.85,.34)
  B((x,4.5,25.455),(.046,.309,.046),'black')
 B((-7.45,4.708,25.924),(15.32,.086,3.45),'ceiling')
 B((2.5,.212,26.84),(3.73,.013,.34),'warning')
 if not legacy_mast:return
 # Original V2 only. RS39 has its own enclosed mast and twin-sided panel.
 B((-18.7,14.97,24.668),(.178,4.84,.153),'metal')
 for x in [-18.94,-18.46]:
  T((x,12.65,24.668),(x,17.31,24.668),.045,'chrome',6)
 for y in (13.11,14.59,16.08,17.22,18.43):B((-18.7,y,24.668),(.86,.105,.44),'dark')

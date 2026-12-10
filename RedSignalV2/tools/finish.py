"""Follow-up after reviewing the editor cameras and checking approaches."""
from studio_v2 import D,read,write,vec
from geometry import Model
import walkpolish
def build():
 a=read('loaded');by={e['id']:e for e in a};ed={}
 def near(i,n,x):
  assert by[i]['name'].startswith(n)
  ed[i]=dict(position=dict(by[i]['position'],x=x))
 near('pKVFYvcy','Customer canopy mullion',-25.48)
 near('UCULbc9I','Customer canopy mullion',-16.54)
 near('ZAmeIjkg','Tower boulevard lamp',9.38)
 near('JgIpegYW','Tower boulevard lamp',8.8)
 near('eVviI2k8','Tower boulevard lamp',18.83)
 for i in ('AXQZIFP6','BBgm1tv9','zV2RbYdH','m7YZ0Wqz','Gk9xQ8wE','xYTBTGbY','V7mkz7fn'):
  assert not by[i].get('colliders') and not by[i].get('scripts')
  ed[i]=dict(ActiveSelf=False)
 # Keep the distant red beacon legible through the final metres of street fog.
 ed['U0aquHSf']={'endDistance':212}
 ed['r8Vu3w6k']=dict(scale=vec(2.27,1.11,.67))
 ed['za1rbdo1']=dict(scale=vec(2.45,.21,.72))
 ed['jNpKklZn']=dict(scale=vec(2.45,.155,.72))
 ed['YwopJKLL']=dict(scale=vec(2.37,2.12,.068))
 m=Model()
 walkpolish.build(m,a)
 B=m.box;S=m.sign;T=m.tube
 # Geometry follows the change in elevation at the two street ramps.
 m.group('M06_Road',(-45,0,-36.2))
 B((-45,.119,-36.2),(.268,.002,2.57),'asphalt')
 # Small transit elements at the edge of the sheltered arcade. Path remains open.
 m.group('B_Office',(-6,1.5,27))
 B((-7.65,.46,27.825),(15.4,.37,.035),'trim')
 for x in (-13.81,-12.91,-9.75,-6.04,-3.08,-.214):
  B((x,1.929,27.803),(.041,3.39,.046),'metal')
 for h in (.66,3.44):B((-7.76,h,27.8),(15.56,.062,.076),'metal')
 # Meter, neutral conduit, keyed cabinet, indicator panels.
 for x in (-5.02,-4.08):
  B((x,1.61,27.626),(.046,1.03,.117),'chrome')
 for y,k in [(1.88,'red'),(1.716,'green'),(1.552,'amber')]:
  T((-4.366,y,27.516),(-4.366,y,27.477),.039,k,10)
 B((-4.55,1.244,27.506),(.395,.085,.027),'warning')
 for xx in [-3.658,-3.527]:
  T((xx,.275,27.685),(xx,3.55,27.685),.038,'metal')
  for y in (.93,2.89):B((xx,y,27.685),(.095,.063,.135),'chrome')
 B((-3.59,1.94,27.672),(.338,.56,.198),'vents')
 # Security desk rear view and return glazing.
 for x in (-10.51,-9.45,-8.39):
  B((x,2.03,28.17),(.987,.61,.12),'black')
  B((x,2.03,28.245),(.835,.477,.036),'glass')
  B((x,1.573,28.15),(.065,.32,.082),'metal')
  B((x,1.412,28.12),(.411,.061,.192),'black')
  B((x,1.765,28.255),(.061,.021,.022),'green')
 B((-9.45,1.33,28.11),(3.33,.105,.245),'wood')
 B((-9.45,2.66,28.038),(3.44,.336,.112),'trim')
 S((-9.45,2.66,28.1),3.4,.322,'SECURITY   /   CAMERAS   01 - 03')
 for x in (-13.6,-8.1,-4,8.5):
  B((x,4.514,25.455),(.076,.32,.056),'metal')
 for x in (-16.4,-12.5,-8.65):
  B((x,1.98,24.09),(3.33,2.23,.045),'panels')
  for t in (-1.65,1.65):B((x+t,1.98,24.13),(.068,2.237,.026),'chrome')
 B((-12.5,2.25,24.166),(2.48,.791,.109),'green')
 S((-12.5,2.25,24.23),2.46,.768,'MEDICAL   /   TRIAGE|STAFF ACCESS',style='green')
 # Outer corners, service placards, ceiling finishes and dirt-catching mats.
 m.group('M_Counter',(-20,1.5,-95))
 B((-17.271,1.853,-101.723),(1.758,2.692,.084),'panels')
 S((-17.26,2.08,-101.667),1.28,.672,'NO CREDIT|CASH ONLY',style='red')
 for z in (-99.34,-97.29):
  B((-16.32,2.183,z),(.061,1.684,1.73),'wood')
  S((-16.361,2.183,z),1.61,1.44,'FRESH|DAILY' if z<-98 else 'LOCAL|PRODUCE',yaw=270,style='green' if z<-98 else 'gold')
 for z in (-99.68,-96.61,-93.62):
  B((-24.876,.602,z),(.622,.796,1.63),'wood')
  B((-24.548,.826,z),(.052,.101,1.72),'trim')
  B((-24.548,.313,z),(.052,.069,1.72),'dark')
 # C: dry joint lines and integrated plaza light bases.
 m.group('C_Park',(14,0,66))
 for x,y,z in ((9.38,.07,75),(8.8,.015,60),(18.83,.015,69)):
  B((x,y+.04,z),(.71,.115,.71),'stone')
  T((x,y+.08,z),(x,y+.231,z),.229,'dark',10)
 for z in (56.5,58.5,60.5,62.5,64.5,66.5,68.5,70.5,72.5,74.5):
  B((14,.062,z),(3.59,.003,.021),'metal')
 for x in (11.93,16.07):
  B((x,.055,66),(.303,.12,19.63),'stone')
  for z in (58,62,66,70,74):B((x,.123,z),(.205,.025,.424),'lamp')
 # Additional radio bay lockers and truss webbing sit clear of spawn pads.
 m.group('A_BayLights',(-43,2,-151))
 for z in (-156,-152,-148,-144.7):
  for x in [-49.1,-45.05,-41.0,-36.95]:
   T((x-1.93,4.81,z),(x,5.18,z),.041,'metal',6)
   T((x,5.18,z),(x+1.93,4.81,z),.041,'metal',6)
  B((-43,4.805,z),(16.28,.09,.09),'trim')
 for x in (-50.48,-35.55):
  B((x,2.156,-157.701),(1.159,2.318,.123),'dark')
  B((x,2.03,-157.606),(1.067,2.046,.106),'vents')
  S((x,3.106,-157.534),1.115,.292,'SERVICE',style='gold')
 write('RS36Finish_edits',ed);m.save('RS36Finish')
if __name__=='__main__':build()

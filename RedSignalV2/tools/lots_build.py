"""Infill block library. Build in local coordinates and publish only via Studio."""
from geometry import Model,xyz,orient
from studio_v2 import read,write,D,vec
from navigation import active_list,rotation,v
import numpy as np
import lots_inside,lots_dq
KEY='RS53Quarter'
# Name, centre, body width/depth, storeys, front normal, measured grade, shop name.
SITES=[
 ('Westridge',-111,-64,13.6,13.2,11,1,-.0085,'WESTRIDGE  /  PHARMACY'),
 ('RailSide',130,-64,12.6,12.2,9,1,-.0085,'EAST LINE   /   POST'),
 ('Lantern',-8.6,-65,9.5,10.4,8,-1,.1155,'LANTERN   /   HOTEL'),
 ('Foundry',-108.45,-6,9.3,13.5,10,1,.1115,'FOUNDRY   /   PRINT'),
 ('Union',-131.9,33,9.7,13.2,9,-1,.1115,'UNION   /   BANK'),
 ('ParkWest',-7.2,106,14.4,13.4,11,-1,.1145,'PARK WEST   /   HOTEL'),
 ('ParkEast',27.1,106,10.4,12.4,8,-1,.1145,'PARK EAST   /   COURT'),
 ('Signal',130.4,109.3,11.6,10.8,9,1,-.0085,'NORTH LINE   /   LODGE')]
COLORS=['green','amber','red','blue','trim','green','red','blue']
STYLES={'green':'green','amber':'gold','red':'red','blue':'navy','trim':'black'}
def panel(m,p,yaw,w,h,k):
 r=orient(yaw)
 a,b=r[:,0]*w/2,r[:,1]*h/2
 m.quad([p-a-b,p+a-b,p+a+b,p-a+b],k,r[:,2])

def entry(m,x,z,w,y,side,idx,label,full=False):
 yaw=0 if side>0 else 180
 color=COLORS[idx%8];base=np.array([x,y,z])
 def center(u,h,d):return base+[u,h,d*side]
 def b(u,h,d,a,t,l,k):m.box(center(u,h,d),(a,t,l),k)
 def p(u,h,d,a,t,k):panel(m,center(u,h,d),yaw,a,t,k)
 # Door set behind an outer frame and paired side lights.
 width=min(6.8,w-.72) if full else min(w-.62,4.75+idx%3*.56)
 height=2.7
 b(0,1.34,.103,width,2.72,.214,'dark')
 p(0,1.354,.214,width-.17,2.53,'glass')
 for sign in (-1,1):
  b(sign*(width/2-.065),1.385,.162,.159,2.80,.32,'stone')
  p(sign*1.09,1.355,.233,.08,2.59,'chrome')
  p(sign*.527,1.282,.22,.976,2.33,'vents' if idx%4==1 else 'glass')
  p(sign*.523,.274,.235,.971,.27,'metal')
  b(sign*.121,1.225,.27,.034,.517,.085,'chrome')
  p(sign*(width/2+1.12)/2,1.114,.233,width/2-1.248,.123,'glasslit')
 p(0,1.29,.235,.04,2.37,'metal')
 p(0,2.46,.23,width-.17,.066,'metal')
 b(0,2.786,.416,width+.274,.114,.99,'dark')
 b(0,2.952,.805,width+.294,.359,.22,color)
 p(0,3.116,.921,width+.294,.039,'chrome')
 b(0,2.718,.533,2.44,.026,.081,'lamp')
 m.sign(center(0,2.958,.92),min(width-.2,3.44),.322,label,yaw,STYLES[color])
 # Lower threshold is flush with the pavement. Split the entry into shallow bays.
 p(0,.054,.251,2.15,.108,'stone')
 if full:
  for sign in (-1,1):
   span=(w-width)/2-.48
   if span<.47:continue
   u=sign*(width/2+.098+span/2)
   b(u,1.306,.058,span,2.605,.157,'metal')
   p(u,1.458,.142,span-.12,2.174,'windows' if idx%2 else 'vents')
   b(u,.343,.132,span+.052,.143,.146,'stone')
   b(u,2.65,.21,span+.064,.104,.52,'dark')
   p(u,1.083,.146,span-.12,.087,color)
  for dx in (-1,1):
   b(dx*1.256,2.58,.409,.064,.296,.068,'trim')
   b(dx*1.256,2.386,.409,.14,.135,.121,'lamp')

def roof(m,x,z,y,w,d,j,full=False):
 # Keep all roof furniture inset. Base plates reach the actual cap surface.
 b=m.box
 for a in (-1,1):
  b((x,y+.183,z+a*(d/2-.14)),(w-.2,.403,.149),'stone')
  b((x+a*(w/2-.14),y+.183,z),(.15,.403,d-.43),'metal')
 u=x+(-1 if j%2 else 1)*w*.189
 v=z+d*.104
 b((u,y+.752,v),(2.98,1.608,2.67),'panels')
 b((u,y+1.653,v),(3.138,.218,2.79),'dark')
 for side in (1,-1):
  panel(m,np.array([u,y+.758,v+side*1.341]),0 if side==1 else 180,2.45,1.052,'vents')
 if full or j%3==1:
  for k in range(2):
   ux=x-(u-x)
   vz=z-.69+k*1.61
   b((ux,y+.406,vz),(1.63,.856,1.368),'metal')
   b((ux,y+.833,vz),(1.43,.065,1.23),'grid')
   if full:
    b((ux,y+.884,vz),(1.14,.06,.93),'vents')
    b((ux,y+.933,vz),(.225,.052,.218),'black')
  if full:
   b((x,y+.244,z+.049),(abs(x-u)*2,.371,.46),'chrome')
   b((x,y+.448,z+.049),(.135,.055,.513),'trim')

def infill(m,j,row):
 name,x,z,w,d,f,side,grade,label=row
 y=grade if grade>.09 else .132
 m.group('New53'+name,(x,0,z))
 b=m.box
 color=COLORS[j];stone=['stone','panels','brick','metal'][j%4]
 if grade<.09:
  # Raise the old empty pad above the gridded terrain and connect the entry side.
  end=117.73 if name=='Signal' else -54.55
  lo=z-d/2-1.05
  h=end-lo
  p=(x,(y-.08)/2,(lo+end)/2);s=(w+2.4,y+.08,h)
  b(p,s,'floor');m.collision(p,s)
  for a in (-1,1):
   b((x+a*(w/2+.945),y+.004,(lo+end)/2),(.18,.01,h),'trim')
  b((x,y+.006,z+d/2+1),(3.14,.014,.95),'grid')
 # Two-storey base and a setback above it.
 height=6.36+(f-2)*3.21
 p=(x,y+3.142,z);s=(w,6.414,d)
 b(p,s,stone);m.collision(p,s)
 w2=w-1.21;d2=d-1.42
 p=(x,y+(height+6.3)/2,z);s=(w2,height-6.3,d2)
 b(p,s,stone);m.collision(p,s)
 b((x,y+3.214,z),(w+.132,.171,d+.132),'trim')
 b((x,y+6.33,z),(w+.37,.301,d+.37),'stone')
 b((x,y+6.13,z),(w+.19,.119,d+.19),color)
 # Capped windows with fixed floor spacing on all four elevations.
 for angle in (0,90,180,270):
  t=orient(angle);u=t[:,0];n=t[:,2]
  for level in range(f):
   outer=level<2
   ww,dd=(w,d) if outer else (w2,d2)
   if angle in (90,270):ww,dd=dd,ww
   if not level and ((angle==0 and side==1) or (angle==180 and side==-1)):continue
   cen=np.array([x,y+1.66+level*3.21,z])+n*(dd/2+.012)
   bays=max(3,round((ww-1)/2.925));stride=(ww-.817)/bays
   for k in range(bays):
    a=cen+u*((k-(bays-1)*.5)*stride)
    panel(m,a,angle,stride-.258,2.31,'dark')
    key='vents' if level==0 and k==0 else ('glasslit' if (k+int(angle/90)+level*7+j*3)%23==2 else 'glass')
    panel(m,a+n*.021,angle,stride-.409,2.116,key)
    panel(m,a+n*.034+u*(.24 if j%2 else 0),angle,.058,2.135,'metal')
    panel(m,a+n*.038+[0,.582,0],angle,stride-.347,.069,'chrome')
   a=cen+[0,-1.188,0]+n*.052
   b(a,(ww-.429,.125,.182),'stone' if j%2 else 'metal',angle)
  ww,dd=(w2,d2) if angle%180==0 else (d2,w2)
  for sign in (-1,1):
   pos=np.array([x,y+(height+6.43)/2,z])+n*(dd/2+.049)+u*(sign*(ww/2-.14))
   b(pos,(.213,height-6.43,.148),color if j%2 else 'stone',angle)
 # Cornice, parapet, roof access and a pair of connected cooling units.
 b((x,y+height+.037,z),(w2+.395,.295,d2+.395),'metal')
 b((x,y+height-.223,z),(w2+.148,.275,d2+.148),color)
 roof(m,x,z,y+height+.1845,w2,d2,j,True)
 entry(m,x,z+side*d/2,w,y,side,j,label,True)
 # Foundation plinth only on the returns, leaving the glazed door clear.
 for dx in (-1,1):
  b((x+dx*w/2,y+.171,z),(.163,.374,d+.04),'dark')
 return dict(name=name,center=[x,z],width=w,depth=d,height=round(y+height+1.95,2),grade=grade,storeys=f)

TENANTS=['MAPLE   /   COURT','AURORA   /   BAKERY','SOUTH   /   DENTAL','PUBLIC RECORDS','DUSK   /   COFFEE','WILLOW   /   FLATS','MARKET   /   LAUNDRY','PIONEER   /   PRINT','URBAN   /   OPTICS','CANAL   /   LIVING','CIVIC   /   TRADE','FERRY   /   HOUSE','CENTRAL   /   PHARMACY','NORTH   /   CLINIC','WEST   /   GARAGE','RELAY   /   OFFICE']
def front_side(x,z):
 # Approach street, avoiding the backs of double-sided terraced blocks.
 targets=[-162,-136,-101,-78,-49,14,53,91,122,153,182]
 return 1 if min(targets,key=lambda t:abs(t-z))>z else -1
def towers(m,scene):
 details=[];b=m.box
 live=list(active_list(scene));lookup={e['name']:e for e in live}
 j=0
 for e in live:
  name=e['name']
  if not (name.endswith(' occupied floors') or (name.startswith('Cour ') and name.endswith(' flats'))):continue
  stem=name.replace(' occupied floors','').removesuffix(' flats')
  if stem in ('UD Minh An Market','UD Rescue House east wing','UD Rescue Garage A','UD Station headhouse upper tower'):continue
  x,y,z=xyz(e)
  w,h,d=abs(rotation(e['rotation']))@v(e['scale'])
  top=y+h/2;bottom=y-h/2
  col=COLORS[j%8]
  zone=(int((x+200)//100),int((z+200)//100))
  m.group('Row53%d%d'%zone,(zone[0]*100-150,23,zone[1]*100-150))
  cap=lookup.get(stem+' roof',lookup.get(stem+' cornice'))
  roof_y=(xyz(cap)[1]+xyz(cap,'scale')[1]/2) if cap else top+(.11 if h>=15 else .085)
  # Where old condensers already occupy the roof use only low edge flashing.
  if any(stem+' '+s in lookup for s in ('rooftop plant','stairhead')):
   for a in (-1,1):
    b((x,roof_y+.12,z+a*(d/2-.117)),(w,.315,.17),'stone')
    b((x+a*(w/2-.086),roof_y+.12,z),(.19,.315,d-.39),'trim')
  else:
   roof(m,x,z,roof_y-.032,w,d,j)
  # Deep shadow bands and rails follow the real window pitch of 3.12 metres.
  if h>15.9:
   for a in (-1,1):
    b((x,top-.189,z+a*(d/2+.04)),(w+.032,.212,.102),col)
  if bottom<.26:
   side=front_side(x,z)
   if 'West shops' in name:side=1
   if 'South terrace' in name and z<-50:side=-1
   if 'South terrace 4' in name:side=-1
   if 'Clinic' in name or 'West terraces' in name:side=-1
   if 'Fleet maintenance' in name:side=1
   if 'Canal cottages' in name:side=-1
   if 'Rescue fleet' in name:side=-1
   if 'East maintenance' in name:side=1
   if 'East station cottages 2' in name:side=-1
   accent=TENANTS[j%len(TENANTS)]
   if 'shops' in name:accent=TENANTS[1+int(stem[-1])*3]
   if 'Clinic' in name:accent=TENANTS[13]
   if 'Garage' in name:accent=TENANTS[14]
   if 'cottages' in name:accent=TENANTS[9 if 'Canal' in name else 5]
   # Pair wider shops with a recessed wicket. No geometry protrudes into the travel lanes at foot height.
   zb=z+side*d/2
   entry(m,x,zb,w,bottom,side,j,accent,w>=9.7)
   for a in (-1,1):
    b((x+a*(w/2-.163),bottom+1.58,zb+.064*side),(.188,3.16,.164),'stone')
    b((x+a*(w/2-.163),bottom+.362,zb+.112*side),(.224,.717,.181),'metal')
   b((x,bottom+3.132,zb+.08*side),(w,.103,.19),'stone')
   # Paired vertical trim on upper returns, with mid-height sunshade rails.
   for a in (-1,1):
    b((x+a*(w/2-.143),bottom+h/2+1.49,zb+.035*side),(.17,h-3.16,.12),'metal')
   for level in range(3,round(h/3.12)-1,4):
    b((x,bottom+level*3.12,zb+.103*side),(w-.71,.092,.265),'stone')
  details.append(dict(id=e['id'],name=stem,front=bool(bottom<.26),center=[x,z],cap=float(roof_y)))
  j+=1
 return details
def courts(m,scene):
 by={e['id']:e for e in scene}
 boxes=read('lots_homes');assert len(boxes)==15
 m.group('Court53',(-143,0,-130))
 b=m.box
 # Low plinths tie the weathered houses to the shared walks. Keep all four yards open.
 for x0,x1 in [(-177.8,-147.13),(-138.85,-102.12)]:
  for z0,z1 in [(-160.32,-140.18),(-131.81,-103.36)]:
   p=((x0+x1)/2,-.02,(z0+z1)/2);s=(x1-x0,.128,z1-z0)
   b(p,s,'asphalt');m.collision(p,s)
   for side in (-1,1):
    b((p[0],.048,p[2]+side*(s[2]/2-.275)),(s[0]-.26,.013,.233),'stone')
   b((p[0],.046,p[2]),(s[0]-.3,.012,1.93),'floor')
   for a in range(1,int(s[0]//2)):
    b((x0+2*a,.054,p[2]),(.018,.006,1.93),'metal')
 for j,(i,bd) in enumerate(boxes.items()):
  e=by[i];r=rotation(e['rotation']);x,y,z=v(e['position'])+r@v(bd['center']);w,h,d=abs(r)@v(bd['extents'])
  side=1 if z<-140 or z>-116 else -1
  if z<-151:side=1
  if -116<z<-103:side=-1
  # Low masonry sills and letter boxes set to one side of the garden walk.
  cz=z+side*(d+.17)
  if i=='pET6Xn5Q':cz=z+d+.18;side=1
  ax=x+(-1 if j%2 else 1)*(w-.82)
  b((x,.061,cz),(2.06,.035,.78),'stone')
  m.collision((ax,.412,cz),(1.221,.778,.298))
  b((ax,.323,cz),(1.198,.605,.298),'brick')
  b((ax,.665,cz),(1.23,.105,.349),'stone')
  b((ax,.85,cz),(.4,.28,.278),'red' if j%3==0 else 'trim')
  b((ax,1.008,cz),(.464,.052,.34),'dark')
  b((ax,.887,cz+.142*side),(.275,.045,.023),'black')
  b((ax,.815,cz+.142*side),(.141,.048,.02),'ivory')
  for a in (-1,1):
   b((ax+a*.523,.427,cz),(.183,.812,.322),'stone')
   b((ax+a*.523,.856,cz),(.21,.056,.357),'dark')
 return list(boxes)
def build():
 import lots_pad
 scene=read('lots_before')
 m=Model()
 lots_inside.build(m,scene)
 lots_pad.build(m,scene)
 lots_dq.build(m,scene)
 sites=[infill(m,j,row) for j,row in enumerate(SITES)]
 homes=courts(m,scene)
 existing=towers(m,scene)
 changes=lots_inside.changes(scene)
 # Close the two remaining solid podiums without modifying their renderers.
 for e in lots_dq.identify(scene).values():
  if not e['colliders']:
   assert e['name'] in ('DQ North apartments A facade','DQ North studios A facade')
   changes[e['id']]=dict(colliders=[dict(colliderType='Box',position=vec(0,0,0),rotation=vec(0,0,0),size=vec(1,1,1))])
 assert len(m.signs)<=64
 m.save(KEY)
 write(KEY+'_edits',changes)
 write(KEY+'_catalog',dict(sites=sites,existing=existing,homes=homes))
 print(len(changes),'edits',len(existing),'tower treatments',sum(e['front'] for e in existing),'shopfronts')
if __name__=='__main__':build()

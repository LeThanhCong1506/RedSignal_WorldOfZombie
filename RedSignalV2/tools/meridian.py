"""Replace the old mast at source. Match the existing district atlas exactly."""
import numpy as np, filecmp
from geometry import Model,xyz
from studio_v2 import read,write,D,vec
import interiors,meridian_stairs,escape_detail

def lantern(m):
 # The existing lens and cap sit above a solid enclosure. The pole ends beneath
 # it, unlike the first mast, whose crosspieces protruded through the sign.
 B=m.box;T=m.tube
 x,z=-18.7,24.66849315068493
 def slab(y,w,h,d,k,dx=0,dz=0):B((x+dx,y,z+dz),(w,h,d),k)
 # Base shoe, folded steel pole and smaller repeater at 13 m.
 slab(8.805,.65,.11,.375,'dark')
 slab(8.99,.33,.287,.24,'metal')
 T((x,9.68,z),(x,12.55,z),.134,'metal',12)
 for dx in (-.22,.22):
  for dz in (-.126,.126):slab(8.886,.06,.049,.06,'chrome',dx,dz)
 for dx in (-.30,.30):
  slab(13.08,.061,.757,.232,'dark',dx)
 slab(13.518,.679,.113,.28,'dark')
 T((x,13.57,z),(x,15.31,z),.16,'chrome',12)
 for dx in (-.136,.136):
  T((x+dx,14.49,z),(x+dx*5.6,15.344,z),.048,'metal',8)
 # Enclosure and the second, rear-facing rescue mark.
 slab(16.263,2.34,1.72,.51,'red')
 slab(15.352,2.46,.096,.62,'dark')
 for s in (-1,1):
  slab(16.273,.076,1.74,.598,'metal',1.171*s)
  slab(17.858,.075,1.044,.68,'dark',1.151*s)
  for dz in (-.297,.297):slab(17.869,.047,1.02,.046,'metal',1.111*s,dz)
  # Four recessed corner fasteners, well outside the graphic.
  for y in (15.528,16.976):
   for dz in (-.31,.267):
    slab(y,.041,.041,.015,'chrome',s*1.042,dz)
 slab(16.263,.339,1.34,.028,'white',0,.276)
 for s in (-1,1):slab(16.263,.564,.338,.028,'white',s*.451,.276)
 # Position the user-facing panel in front of the supporting case.
 return {
 'cRUhCWio':dict(ActiveSelf=False),
 'YwopJKLL':dict(position=vec(x,16.261,z-.28),scale=vec(2.282,1.71,.045)),
 'chWevy9l':dict(position=vec(x,16.261,z-.32),scale=vec(.339,1.34,.029)),
 'M4vgeL6w':dict(position=vec(x,16.261,z-.336),scale=vec(1.466,.338,.027)),
 'LMyGCp75':dict(ActiveSelf=False)}
def wall(m):
 B=m.box;T=m.tube
 m.group('NorthBay',(5.94,5.11,40.83))
 # Layered backing to the north elevation and return to the side wall.
 def slab(x,y,w,h,k,z=41.01,d=.082):
  B((x,y,z),(w,h,d),k)
 slab(6.058,2.989,12.176,5.988,'panels',40.979,.067)
 slab(6.058,7.76,12.176,.514,'concrete',40.979,.067)
 slab(10.52,6.735,3.258,1.571,'panels',40.979,.067)
 slab(6.055,.363,12.179,.681,'metal',41.04,.084)
 slab(6.055,.728,12.179,.094,'stone',41.076,.127)
 for i in range(5):
  x=.093+2.981*i
  slab(x,3.286,.156,5.077,'stone',41.055,.139)
  slab(x,.592,.24,1.085,'trim',41.083,.138)
  slab(x,7.77,.155,.48,'stone',41.054,.119)
 # Tall service windows below a band of spandrel panels.
 for i in range(4):
  x=1.5835+2.981*i
  slab(x,2.494,2.475,2.456,'dark',41.044,.082)
  slab(x,2.494,2.287,2.252,'glass' if i<3 else 'vents',41.089,.036)
  if i!=3:
   slab(x,2.494,.063,2.255,'metal',41.12,.053)
   slab(x,3.024,2.313,.062,'chrome',41.121,.052)
  slab(x,1.234,2.621,.122,'stone',41.08,.18)
  slab(x,3.774,2.55,.103,'metal',41.072,.168)
  slab(x,4.949,2.741,1.26,'trim',41.035,.043)
  slab(x,4.949,2.593,1.121,'panels',41.06,.038)
 slab(6.057,4.099,12.179,.23,'trim',41.081,.124)
 slab(6.058,5.86,12.21,.17,'metal',41.073,.177)
 # Genuine exterior glazing, rendered only from outside. On the landing
 # the camera sees the jambs and the view over the park through the panes.
 for x in (.159,8.846):
  slab(x,6.742,.329,1.586,'metal',40.88,.416)
 for j in range(6):
  x=.327+j*1.67
  slab(x,6.742,.082,1.564,'trim',40.934,.324)
  slab(x,6.742,.041,1.51,'chrome',41.103,.018)
  if j<5:
   a,b=x+.015,x+1.655
   m.quad([(a,5.955,41.026),(b,5.955,41.026),(b,7.54,41.026),(a,7.54,41.026)],'glass',(0,0,1))
 for h in (5.965,7.541):
  slab(4.50,h,8.97,.083,'dark',40.947,.337)
 slab(4.50,5.922,9.094,.107,'stone',41.117,.166)
 slab(10.527,6.742,2.688,1.271,'dark',41.036,.057)
 slab(10.527,6.742,2.482,1.068,'vents',41.077,.058)
 # Finish the room side and the reveal between the stair and outer wall.
 slab(4.48,2.983,8.971,5.972,'tile',40.675,.082)
 slab(4.48,3.28,8.97,.234,'blue',40.612,.064)
 slab(4.48,5.801,8.953,.218,'trim',40.604,.075)
 slab(4.48,7.781,8.99,.487,'ceiling',40.67,.09)
 # Landing sign support. Stays behind the green sign facing the stairs.
 for x in (3.76,5.08):
  slab(x,3.654,.06,.065,'metal',40.071,1.115)
 for x in (.807,7.991):
  slab(x,5.693,.099,2.581,'metal',40.368,.567)
 # Horizontal coping wraps the roof perimeter, split at the escape bridge.
 for a,b in [(-22.17,-19.42),(-17.58,12.174)]:
  mid=(a+b)/2
  slab(mid,8.663,b-a,1.063,'panels',40.984,.075)
  slab(mid,9.209,b-a,.104,'metal',40.834,.442)
  slab(mid,8.259,b-a,.119,'blue',41.046,.077)
  slab(mid,8.046,b-a,.147,'dark',41.047,.227)
  for xx in np.linspace(a+.115,b-.115,round((b-a)/2.98)+1):slab(xx,8.744,.039,.83,'trim',41.028,.028)
 # Service riser, brackets, drip, shoe and inset drain.
 for x in (9.031,11.853):
  T((x,.191,41.173),(x,8.007,41.173),.059,'chrome')
  for y in (.346,2.311,4.085,5.678,7.892):
   slab(x,y,.179,.06,'dark',41.127,.249)
  T((x,.248,41.173),(x,.135,41.331),.059,'metal')
  B((x,.063,41.342),(.34,.087,.344),'grid')
 # Wrap the last exposed return of masonry next to the tree bed.
 B((12.215,4.02,39.064),(.086,8.06,3.834),'panels')
 for z in (37.295,39.014,40.877):
  B((12.269,4.08,z),(.094,8.056,.128),'stone')
 for h in (.56,4.1,7.939,9.175):
  B((12.256,h,39.067),(.18,.141,3.856),'metal')
 # Roof stair head: backlit transfer grilles, coping, flashing and drain.
 slab(4.43,9.753,7.61,3.10,'panels',39.466,.096)
 slab(4.43,11.408,8.18,.185,'dark',39.621,.22)
 slab(4.43,11.534,8.17,.073,'metal',39.595,.273)
 for x in (.732,3.189,5.674,8.13):
  slab(x,9.764,.137,3.003,'stone',39.565,.16)
 for x in (1.943,4.431,6.895):
  slab(x,10.222,2.106,1.362,'dark',39.549,.081)
  slab(x,10.222,1.955,1.182,'vents',39.604,.063)
  slab(x,9.517,2.193,.086,'stone',39.601,.223)
  slab(x,10.222,.052,1.193,'chrome',39.656,.044)
 for x in (.561,8.307):
  B((x,9.756,33.853),(.11,3.124,11.081),'panels')
  B((x,11.444,33.817),(.352,.165,11.684),'dark')
  for zz in (28.422,31.137,33.852,36.567,39.282):
   B((x,9.76,zz),(.174,3.064,.081),'metal')
def generate(k):
 scene=read('meridian_base');by={e['id']:e for e in scene}
 sig=read('RS35District_signs')
 m=Model()
 m.signs=[tuple(s) for s in sig[:next(i for i,s in enumerate(sig) if s[0]=='RESCUE STATION   07')]]
 interiors.build(m,scene,legacy_mast=False)
 assert m.signs==[tuple(t) for t in sig]
 for name in ('A_Dispatch','M_Retail'):del m.groups[name],m.faces[name]
 assert m.groups['B_Reception']['colliders']==read('RS35District')[-1]['colliders']
 edits=lantern(m)
 for i in edits:assert not by[i].get('scripts') and not by[i].get('colliders')
 wall(m);meridian_stairs.build(m,scene);escape_detail.build(m,scene)
 assert len(m.groups)==4
 for name,faces in m.faces.items():
  for v,key,n in faces:
   for j in range(1,len(v)-1):
    assert np.dot(np.cross(v[j]-v[0],v[j+1]-v[0]),n[0])>1e-11,(name,key)
 m.save(k)
 assert filecmp.cmp(D/(k+'.png'),D/'RS35District.png',shallow=False),'District atlas drift'
 write(k+'_edits',edits)
if __name__=='__main__':generate('RS39Meridian')

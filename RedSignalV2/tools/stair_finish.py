"""Second camera pass. Sightline to roof sign, floor bands and panel reveals."""
from studio_v2 import read,write,D
from publish import eq,scan,checkbounds,props
from meridian_mount import load
from meridian_qa import photos
from geometry import Model
from meridian import lantern
from install import execute
import interiors,meridian_stairs,time
KEY='RS40Stair'
def trim(m):
 b=m.box
 # Recessed panelling behind the landing, terminating underneath the reveal.
 for j in range(4):
  x=1.7+1.8*j
  b((x,3.104,39.61),(1.79,1.915,.158),'panels')
  b((x,2.62,39.516),(1.79,.863,.044),'trim')
  b((x,3.104,39.515),(1.78,.086,.043),'blue')
  b((x,4.25,39.845),(1.794,.398,.064),'metal')
 for x in (.871,4.42,7.946):
  b((x,3.314,39.55),(.121,2.284,.134),'dark')
  b((x,3.32,39.467),(.092,.137,.043),'amber')
 for x in (1.78,3.22):
  b((x,3.73,39.514),(.084,.414,.031),'metal')
 b((4.41,4.463,40.212),(7.394,.078,.847),'stone')
 b((4.41,4.444,39.766),(7.405,.085,.106),'dark')
 b((4.41,4.816,40.559),(7.412,.063,.087),'blue')
 for x in (2.5,6.3):
  b((x,5.86,37.947),(2.335,.076,.342),'metal')
  b((x,5.811,37.947),(2.164,.035,.229),'lamp')
 # Return two is above the sealed lobby. No mesh inside the shutter travel.
 b((4.4,5.534,26.449),(7.126,2.524,.104),'panels')
 b((4.4,6.877,26.453),(7.126,1.92,.126),'concrete')
 for x in (.882,2.554,4.4,6.242,7.924):
  b((x,6.03,26.54),(.077,3.61,.065),'metal')
 for h,col in [(4.46,'dark'),(5.37,'trim'),(7.713,'metal')]:
  b((4.403,h,26.55),(7.16,.126,.076),col)
 # Return two turns west (-X).
 # Facing south, the player's right is world -X.
 def arrow(x,y,z,s):
  b((x,y,z),(1.407,.595,.067),'dark')
  b((x,y,z+s*.042),(1.336,.537,.035),'green')
  b((x+.071*s,y,z+s*.072),(.704,.091,.028),'lamp')
  m.quad([(x-.268*s,y-.194,z+s*.087),(x-.268*s,y+.194,z+s*.087),
          (x-.537*s,y,z+s*.087)],'lamp',(0,0,s))
 for x in (1.712,3.541,5.363,7.076):
  b((x,6.979,26.549),(1.369,.874,.07),'dark')
  b((x,6.979,26.594),(1.285,.784,.038),'vents')
 arrow(6.205,5.875,26.604,1)
 arrow(2.513,9.192,39.166,-1)
 # Finish the headwall facing the roof door, retaining the view below the deck.
 for j in range(3):
  x=2.03+j*2.394
  b((x,9.758,39.252),(2.371,3.079,.091),'panels')
  b((x,10.477,39.158),(2.104,.86,.125),'dark')
  b((x,10.477,39.084),(1.948,.719,.052),'vents')
  b((x,9.884,39.165),(2.371,.105,.097),'trim')
  b((x,8.619,39.186),(2.364,.82,.095),'metal')
 for xx in (.93,7.866):
  b((xx,9.703,39.122),(.145,3.1,.14),'chrome')
 for xx in (1.6,7.21):
  b((xx,9.317,39.163),(.27,.316,.111),'dark')
  b((xx,9.317,39.097),(.18,.238,.043),'lamp')
def author():
 m=Model();scene=read('meridian_base')
 sig=read('RS35District_signs')
 m.signs=[tuple(s) for s in sig[:next(i for i,s in enumerate(sig) if s[0]=='RESCUE STATION   07')]]
 interiors.build(m,scene,legacy_mast=False,landing_label=(2.50,3.701,39.448))
 assert m.signs==[tuple(t) for t in sig]
 for name in ('A_Dispatch','M_Retail'):del m.groups[name],m.faces[name]
 lantern(m)
 meridian_stairs.build(m,scene)
 trim(m)
 m.save(KEY)
def mount(s):
 groups=read(KEY)
 base={e['id']:e for e in read('meridian_saved')}
 before=scan(s,'trim_start')
 assert before==base
 material=base['HOU0VdaY']['materials'][0]
 lib=load(s,KEY,groups,material)
 targets={}
 for q in groups:
  i=next(i for i,e in base.items() if e['name'].endswith(' '+q['name']))
  targets[i]=q
  p=props(q,lib)
  assert eq({**base[i],'mesh':p['mesh']},p)
  s.update(i,mesh=p['mesh'])
  assert eq(s.call('asset-entity-get',assetId=s.id,entityId=i),p)
  checkbounds(s,i,q)
 s.save()
 execute(s,'build',['trim'])
 assert read('trim_build')['success']
 assert s.call('asset-open',assetId=s.id)['currentSceneAssetId']==s.id
 time.sleep(2)
 final=scan(s,'trim_final')
 assert set(final)==set(base)
 for i,e in base.items():
  if i in targets:e={**e,'mesh':lib['meshes'][targets[i]['name']]}
  assert eq(final[i],e),(i,e['name'])
 print('Saved two updated mesh slots; all other fields match',flush=True)
 photos(s,'trim_post',{'inside','landing','peek','roof','lower','mast','north','escape','cross','service','roofexit','rearMast'})
if __name__=='__main__':author()

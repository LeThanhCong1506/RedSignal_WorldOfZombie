"""Generate the replacement yard, omitting retired paint before triangulation."""
import numpy as np,filecmp,copy
from studio_v2 import D,read,write,vec
import junction_yard,apron,walkpolish,relocate,ultra_lines
from geometry import Model
from publish import eq

OLD={'NRBC54ME':'RS35District Move01','gqyZA9G8':'RS35District Move02',
 'oiLRnI9r':'RS36Finish CrossingRise','M6AiEwJC':'RS46Street Paint10','QlbzfO2F':'RS46Street Paint00',
 'Bo0hxIvg':'RS48Access Paint10'}
def plan(scene):
 by={e['id']:e for e in scene}
 for i,n in OLD.items():
  e=by[i]
  assert e['name']==n and not e['scripts'] and e['visible'] and e['ActiveSelf']
  assert not any(v.get('parentId')==i for v in scene)
 assert read('RS48Access')[0]['name']=='Paint10' and read('RS48Access')[0]['triangles']==36
 edits={i:{'ActiveSelf':False} for i in OLD}
 def block(i,x0,x1,z0,z1,finish=None):
  e=by[i];assert 'Box001.' in e['mesh'] and not e['scripts']
  assert eq(e['colliders'][0]['size'],vec(1,1,1))
  q={'position':vec((x0+x1)/2,e['position']['y'],(z0+z1)/2),'scale':vec(x1-x0,e['scale']['y'],z1-z0)}
  if finish:q['materials']=[read('ultra_floors')[finish]]
  edits[i]=q
 block('MHPG1vjW',-74,-48,-128.75,-119.6)
 block('Rc7Zcdfg',-48,-42,-128.75,-81,'RS46Tar_075_800')
 block('wuDiCiuz',-51,-48,-106.9,-81,'RS46Pave_075_600')
 block('e7THEBzg',-42,-39,-106.9,-81,'RS46Pave_075_600')
 e=by['AEOs7ePY'];assert e['name']=='RS46Traffic Queue01' and eq(e['position'],vec(-42.52,0,-99.2))
 edits[e['id']]={'position':vec(-43.46,0,-99.2)}
 return edits

def build(key):
 scene=read('junction_before')
 edits=plan(scene)
 m=apron.model(scene,True)
 assert [list(v) for v in m.signs]==read('RS35District_signs')
 src=Model();src.signs=list(m.signs)
 relocate.build(src,scene);walkpolish.build(src,scene)
 for name,expected in [('Move02',72),('CrossingRise',12)]:
  group=src.groups[name];z=group['pos']['z']
  faces=[(pts,t,n) for pts,t,n in src.faces[name] if not (t=='white' and np.max(pts[:,2])+z<-120)]
  assert len(src.faces[name])-len(faces)==expected
  assert not any(t.startswith('sign') and int(t[4:])>=len(m.signs) for pts,t,n in faces)
  m.groups[name]=group;m.faces[name]=faces
 assert eq(next(e for e in scene if e['id']=='gqyZA9G8')['colliders'],m.groups['Move02']['colliders'])
 base=Model();ultra_lines.build(base,scene)
 for name in ['Paint00','Paint10']:
  prior=next(v for v in read('RS46Street') if v['name']==name)
  assert sum(len(v)-2 for v,t,n in base.faces[name])==prior['triangles']
 obj=Model();ultra_lines.build(obj,scene,skip=('V17','M35'))
 junction_yard.junction_paint(obj,scene)
 for name in ['Paint00','Paint10']:
  m.groups[name]=obj.groups[name];m.faces[name]=obj.faces[name]
 # New render parts use the same atlas with a neutral sign layout. Avoid Studio
 # caching an older drawable with the same submesh name.
 for name in list(m.groups):
  new='A49'+name
  m.groups[new]=m.groups.pop(name);m.groups[new]['name']=new
  m.faces[new]=m.faces.pop(name)
 if key=='RS49Returns':
  keep={'A49Campus','A49Paint10'}
  m.groups={k:v for k,v in m.groups.items() if k in keep}
 m.save(key)
 assert filecmp.cmp(D/(key+'.png'),D/'RS35District.png',shallow=False)
 (D/(key+'.png')).replace(D/(key+'_atlas_reference.png'))
 write(key+'_edits',edits)
 if not (D/(key+'_lib.json')).exists():write(key+'_lib',{'material':read('RS35District_lib')['material']})
 print(read('junction_paint'))
def preview(key):
 data=read('junction_before')
 edits=read(key+'_edits')
 for e in data:e.update(edits.get(e['id'],{}))
 for q in read(key):
  data.append(dict(id=q['name'],name=key+' '+q['name'],entityType='MeshEntity',position=q['pos'],visible=True,ActiveSelf=True,scale=vec(1,1,1),rotation=vec(0,0,0),collidable=bool(q['colliders']),colliders=q['colliders']))
 return data
if __name__=='__main__':
 import sys
 build(sys.argv[1] if len(sys.argv)>1 else 'RS49Junction')

"""Second visual pass, retain the original groups and their collision metadata."""
from studio_v2 import D,read,write,vec
from publish import eq,unchanged,scan,props,importpack,checkbounds
def paint():
 from geometry import Model
 import ultra_lines
 m=Model()
 v=ultra_lines.build(m,read('ultra_plant_done'))
 assert all(t[2]==1.0 for t in v['crossings'])
 write('ultra_stripes_v2',v)
 m.groups={k:q for k,q in m.groups.items() if k in ('Paint11','Paint12')}
 m.save('RS47Paint',reuse=True)
def fix(s):
 live=scan(s,'ultra_fix_before')
 base={e['id']:e for e in read('ultra_hedge_done')}
 idx={e['name']:i for i,e in base.items()}
 patches={}
 for i,y,height in [('kNwiCk9x',.160,.31),('yeJzgyWj',.23925,.2675)]:
  e=base[i]
  assert not e['colliders'] and 'Box001.' in e['mesh']
  assert abs(e['position']['y']+e['scale']['y']/2-y-height/2)<.00001
  patches[i]=dict(position={**e['position'],'y':y},scale={**e['scale'],'y':height})
 patches['MnV1Pitk']=dict(position=vec(31.45,base['MnV1Pitk']['position']['y'],145.65))
 k='RS47Paint'
 if not (D/(k+'_lib.json')).exists():write(k+'_lib',{'material':read('RS35District_lib')['material']})
 lib=importpack(s,k)
 for q in read(k):
  i=idx['RS46Street '+q['name']]
  assert eq(base[i]['position'],q['pos']) and not base[i]['colliders']
  patches[i]=dict(mesh=lib['meshes'][q['name']])
 write('ultra_fix_edits',patches)
 for i,q in patches.items():
  assert not live[i].get('scripts')
  assert unchanged(live[i],base[i]) or unchanged(live[i],{**base[i],**q}),i
 for i,q in patches.items():
  if not eq(live[i],q):s.update(i,**q)
 for q in read(k):checkbounds(s,idx['RS46Street '+q['name']],q)
 s.save()
 now=scan(s,'ultra_fix_done')
 for i,q in patches.items():assert unchanged(now[i],{**base[i],**q}),i
 print('corrected',len(patches))
if __name__=='__main__':paint()

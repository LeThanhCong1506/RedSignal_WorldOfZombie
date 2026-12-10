from studio_v2 import read,write
import crown,station,interiors,relocate,streets
from geometry import Model
def produce(name):
 a=read('baseline');m=Model()
 skip=set(sum(read('RS35Static_sources').values(),[]));edits={}
 for mod in [crown,station,relocate,streets,interiors]:
  mod.build(m,a)
  props=mod.changes(a) if hasattr(mod,'changes') else {}
  assert not set(props)&(skip|set(edits)),(mod.__name__,set(props)&(skip|set(edits)))
  edits.update(props)
  print(mod.__name__,len(props),len(m.signs))
 assert len(m.signs)<=64
 write(name+'_edits',edits)
 m.save(name)
if __name__=='__main__':produce('RS35District')

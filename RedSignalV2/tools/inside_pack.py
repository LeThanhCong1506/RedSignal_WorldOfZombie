"""Modular, static detail for the five original interiors."""
from studio_v2 import read,write
from geometry import Model
from finishes import PALETTE
import civicinside,marketinside,rescueinside,hallinside,numpy as np
def build(scene):
 m=Model()
 for module in [rescueinside,marketinside,civicinside,hallinside]:
  module.build(m,scene)
 assert len(m.groups)==8 and len(m.signs)<=64
 for k,faces in m.faces.items():
  for pts,key,n in faces:
   assert key in PALETTE or key.startswith('sign')
   for j in range(1,len(pts)-1):
    assert np.dot(np.cross(pts[j]-pts[0],pts[j+1]-pts[0]),n[0])>1e-11,(k,key)
 return m
def make():
 scene=read('inside_before');m=build(scene)
 m.save('RS42Inside')
def corrections():
 import filecmp
 from studio_v2 import D
 m=build(read('inside_before'))
 for name in list(m.groups):
  if name not in ('LobbyFit','MarketFit','DutyFit'):
   del m.groups[name];del m.faces[name]
 m.save('RS43InteriorTrim')
 assert filecmp.cmp(D/'RS42Inside.png',D/'RS43InteriorTrim.png',shallow=False)
if __name__=='__main__':
 import sys
 corrections() if '--trim' in sys.argv else make()

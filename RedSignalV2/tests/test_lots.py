"""Independent architectural checks without a running editor."""
from pathlib import Path
import sys,unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from geometry import Model,xyz
from lots_build import infill,SITES
from lots_pad import build as helipad
from studio_v2 import vec

class Quarter(unittest.TestCase):
    def test_infill_structure(self):
        m=Model()
        for j,row in enumerate(SITES):
            info=infill(m,j,row)
            self.assertGreaterEqual(info['storeys'],8)
            supports=[]
            for col in m.groups[m.k]['colliders']:
                half=np.array(xyz(col,'size'))/2
                center=m.p+np.array(xyz(col))
                supports.append((center-half,center+half))
            grade=info['grade']
            for a,b in supports:
                self.assertLessEqual(a[1],grade+.0001)
                grade=b[1]
            self.assertGreater(grade,24.)
            self.assertLess(info['height']-grade,2.05)
        self.assertEqual(len(m.groups),len(SITES))
        self.assertEqual(len(m.signs),len(SITES))

    def test_parcel_separation_and_rail(self):
        for j,(_,x,z,w,d,*_) in enumerate(SITES):
            self.assertGreater(abs(x-113)-w/2,4)
            for _,a,b,h,l,*_ in SITES[:j]:
                self.assertGreater(max(abs(x-a)-(w+h)/2,abs(z-b)-(d+l)/2),2.)
            if z==106:
                self.assertTrue(x+w/2<2 or x-w/2>20)

    def test_landing_surface(self):
        m=Model()
        helipad(m,[dict(name='Helipad sealed surface',position=vec(-10.3,8.228,31.6),
                       scale=vec(15.2,.055,15.2))])
        for pts,_,_ in m.faces[m.k]:
            x,y,z=(pts+m.p).T
            if (np.hypot(x+10.3,z-31.6)<6.5).any():
                self.assertLess(max(y),8.38)
        col=m.groups[m.k]['colliders'][0]
        self.assertAlmostEqual(m.p[1]+xyz(col)[1]+xyz(col,'size')[1]/2,8.354)
        self.assertEqual(xyz(col,'size')[::2],(14.42,14.42))

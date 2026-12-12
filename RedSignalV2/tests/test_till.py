"""Regression checks for freestanding and countertop checkout details."""
from pathlib import Path
import sys
import unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from geometry import Model, xyz
from till_build import counter

class Register(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model=Model()
        cls.model.group('desk',(-21,2.25,-92.5))
        cls.data=counter(cls.model,dict(x=-18.15,z=-97.,width=.82718,length=3.2051,
                                       desk_top=1.16439,top=1.18839))

    def test_packs_lined_up_and_supported(self):
        data=self.data
        self.assertEqual(len(data['packets']),5)
        last=data['z']-data['length']/2
        for x,y,z,h in data['packets']:
            self.assertLess(abs(x-data['x'])+.094,data['width']/2)
            self.assertAlmostEqual(y,data['top']+.04)
            self.assertGreater(z-.081,last)
            last=z+.081
        self.assertLess(last,data['z']-.3451)

    def test_no_shelf_protrudes_into_queue(self):
        model=self.model
        vertices=np.concatenate([vertices for vertices,_,_ in model.faces[model.k]])+model.p
        self.assertLessEqual(abs(vertices[:,0]-self.data['x']).max(),self.data['width']/2+.003)
        self.assertGreaterEqual(vertices[:,1].min(),.2-1e-6)
        self.assertGreaterEqual(vertices[:,2].min(),self.data['z']-self.data['length']/2-1e-6)

    def test_end_rack_collision_follows_desk(self):
        model=self.model
        col,=model.groups[model.k]['colliders']
        half=np.asarray(xyz(col,'size'))*.5
        center=np.asarray(xyz(col))+model.p
        self.assertAlmostEqual(center[2]-half[2],self.data['z']+self.data['length']/2)
        self.assertAlmostEqual(center[2]+half[2],self.data['rack_end'])
        self.assertAlmostEqual(center[1]-half[1],.2)
        self.assertAlmostEqual(center[1]+half[1],self.data['top'])

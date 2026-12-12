"""Check the market forecourt in metres. These tests need no running editor."""
from pathlib import Path
import sys
import unittest
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from geometry import Model, xyz
from arcade_build import pavement
from arcade_return import geometry as corner


class Arcade(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        model = Model()
        pavement(model)
        cls.mesh = model
        cls.boxes = []
        for box in model.groups[model.k]['colliders']:
            pos = np.array(xyz(box)) + model.p
            half = np.array(xyz(box, 'size')) / 2
            cls.boxes.append((pos-half, pos+half))

    def test_crossing_clear_of_road_and_curb(self):
        for lo, hi in self.boxes:
            self.assertLessEqual(hi[0], -7.06 + 1e-6)
            self.assertGreaterEqual(lo[2], -108.6 - 1e-6)
            self.assertLessEqual(hi[2], -83 + 1e-6)
        for points, material, _ in self.mesh.faces[self.mesh.k]:
            self.assertLessEqual(np.max(points[:,0]+self.mesh.p[0]), -7.06 + 1e-6)

    def test_gradual_link_to_landing(self):
        for z in [-105.8, -104.5, -103.35, -102.2, -100., -96., -85.]:
            heights = []
            for x in np.linspace(-14.99, -7.061, 350):
                matches = [hi[1] for lo,hi in self.boxes if lo[0] <= x <= hi[0] and lo[2] <= z <= hi[2]]
                self.assertTrue(matches)
                heights.append(max(matches))
            self.assertLess(np.abs(np.diff(heights)).max(), .009)
            self.assertAlmostEqual(heights[-1], .1425)
            self.assertAlmostEqual(heights[0], .182)

    def test_delivery_parking_clear(self):
        for face, _, _ in self.mesh.faces[self.mesh.k]:
            p=face+self.mesh.p
            self.assertFalse(np.max(p[:,0])>-37.7 and np.min(p[:,0])<-30.2 and
                             np.max(p[:,2])>-92.5 and np.min(p[:,2])<-85.5)

    def test_graded_return_and_zebra(self):
        model = Model()
        corner(model)
        pts = np.concatenate([points for points,_,_ in model.faces[model.k]]) + model.p
        self.assertLessEqual(pts[:,0].max(), -6. + 1e-6)
        slices = []
        for col in model.groups[model.k]['colliders']:
            c = np.asarray(xyz(col)) + model.p
            if c[0] > -7.06:
                half = np.asarray(xyz(col,'size'))*.5
                slices.append((c[0]-half[0], c[0]+half[0], c[1]+half[1]))
                self.assertAlmostEqual(c[2], -103.35)
        self.assertEqual(len(slices),8)
        self.assertAlmostEqual(slices[0][0], -7.06)
        self.assertAlmostEqual(slices[-1][1], -6.)
        for a,b in zip(slices,slices[1:]):
            self.assertAlmostEqual(a[1],b[0])
            self.assertTrue(0 < a[2]-b[2] < .012)

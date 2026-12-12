"""Offline regressions. No project account or Studio connection is needed."""
import sys
from pathlib import Path
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from geometry import Model
from planter_build import Beds


class Gardens(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.beds = Beds(True)
        cls.base = Model()
        cls.base.group('Frame', (0, 0, 0))
        for bounds in ((-39.65,-37.59,-124.46,-117.54,.182),
                       (-37.94,-33.15,-100.82,-98.61,.182),
                       (-31.48,-26.66,-130.61,-128.78,.145),
                       (-21.27,-16.86,-130.61,-128.78,.145),
                       (-71.65,-66.97,-100.17,-98.29,.085),
                       (-59.57,-54.13,-99.91,-98.11,.085)):
            cls.beds.bed(cls.base, *bounds)

    def test_closed_footprints_and_height(self):
        self.assertEqual(len(self.beds.stats), 6)
        for bed in self.beds.stats:
            self.assertGreater(bed['edge'], .03)
            self.assertLess(bed['height'], 1.)
            self.assertGreater(bed['groundcover'], 4)
        self.assertEqual(self.beds.m.groups['Leafbeds']['colliders'], [])

    def test_leaf_uvs_and_contact_shadow_islands(self):
        patches = []
        for key, coords in self.beds.uv.items():
            uv = np.array(coords)
            self.assertGreater(uv.min(), 0.)
            self.assertLess(uv.max(), 1.)
            if key[0] == 'mulch':
                patches.append((uv.min(0), uv.max(0)))
                self.assertLess(uv[:,1].max(), .625)
            else:
                self.assertGreater(uv[:,1].min(), .625)
        self.assertEqual(len(patches), 6)
        for k,(lo,hi) in enumerate(patches):
            for a,b in patches[:k]:
                self.assertTrue(np.any((a > hi) | (lo > b)))

    def test_bench_anchor_intersects_deck(self):
        m = Model()
        m.group('Seat',(0,0,0))
        self.beds.seat(m,0,0)
        pts = np.concatenate([v for v,_,_ in m.faces['Seat']])
        for sign in (-1,1):
            y = pts[pts[:,0]*sign > .75,1]
            self.assertAlmostEqual(.145 - np.min(y), .006)

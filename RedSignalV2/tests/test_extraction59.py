"""Offline tests on local authoring output or stored Studio QA readbacks."""
import os,sys
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import studio_v2 as st
from extraction59_build import park,lift,escape,pad,KEY
from extraction59_studio import parkcams,cams
from extraction59_qa import project

class Plan(TestCase):
    def test_matched_views(self):
        photos=parkcams()+cams()
        self.assertEqual(len(photos),58)
        self.assertEqual(len(set(q[0] for q in photos)),58)

    def test_connections(self):
        lobby,roof=lift.walks()
        for a,b in [(escape.walks()[0],park.walks()[0]),(park.walks()[0],lobby),(roof,pad.walks()[0])]:
            self.assertTrue(np.allclose(a[-1][::2],b[0][::2],atol=.001))
            self.assertLess(abs(a[-1][1]-b[0][1]),.04)
        self.assertEqual(lobby[-1][0],roof[0][0])
        self.assertEqual(lobby[-1][2]+4,roof[0][2])
        self.assertAlmostEqual(lobby[-1][1]+33.32,roof[0][1])
        self.assertGreater(lobby[-1][2],lobby[-2][2])
        self.assertGreater(roof[0][2],roof[1][2])

    def test_aperture_and_approach(self):
        self.assertEqual(pad.HALF*2,16)
        self.assertAlmostEqual(pad.TOP-pad.RING,.14)
        q=lift.walks()[1]
        for offset in (-.57,0,.57):
            positions=project(q,offset)
            self.assertGreater(np.linalg.norm(positions[:,:2]-[14,84],axis=1).min(),6.15+.30)

class StudioCapture(TestCase):
    def setUp(self):
        self.enterContext(patch.object(st,'D',Path(os.getenv('RS_TEST_SNAPSHOT',st.D))))
        if not (st.D/'extraction59_checks.json').is_file():
            self.skipTest('Studio readback required')
        self.audit=st.read('extraction59_checks')

    def test_readback(self):
        from extraction59_mount import verify
        for stem in ('extraction59_saved','extraction59_release'):
            self.assertEqual(verify({e['id']:e for e in st.read(stem)}),2291)
        self.assertTrue(self.audit['build'])
        self.assertFalse(self.audit['building_issues'])
        self.assertFalse(self.audit['failed'])
        self.assertEqual(self.audit['old_formations'],10)

    def test_cabin(self):
        from extraction59_check import lift_checks
        self.assertEqual(lift_checks(st.read('extraction59_release')),self.audit['cabins'])
        self.assertEqual(self.audit['door_checks'],120)
        self.assertFalse(self.audit['door_errors'])
        self.assertLessEqual(self.audit['door_max_step'],.026)
        self.assertGreater(self.audit['door_headroom'],2.4)

    def test_roof_and_crossing(self):
        self.assertEqual(self.audit['rays']['roof'],529)
        self.assertEqual(self.audit['rays']['cross'],187)
        self.assertEqual(self.audit['pad_points'],7580)
        self.assertEqual(self.audit['roads']['routes'],85)
        self.assertEqual(self.audit['roads']['unsupported'],0)

    def test_new_geometry(self):
        parts=st.read(KEY)
        self.assertEqual(len(parts),20)
        self.assertTrue(all(len(p['colliders'])<=28 for p in parts))
        self.assertEqual(sum(p['triangles'] for p in parts),self.audit['added_triangles'])
        self.assertLess(self.audit['added_triangles'],30000)
        self.assertTrue(all('TOWER C' not in v[0] for v in st.read(KEY+'_signs')))

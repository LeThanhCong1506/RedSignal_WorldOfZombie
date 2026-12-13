"""No client or live Studio dependency. Optional Studio exports for integration tests."""
import sys,os
from unittest import TestCase
from unittest.mock import patch
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import studio_v2 as st
from all57_party import lane,_continuous
from all57_studio import focal
from all57_pass import views,shortlist
from all57_sides import RUNS
from all57_build import groups
from geometry import Model,xyz
from all57_opt import enclosed

class VisualChecks(TestCase):
    def test_survey_unique(self):
        cam=focal()+views()
        self.assertEqual(len(cam),67)
        self.assertEqual(len(set(n for n,p,r in cam)),len(cam))
    def test_panels(self):
        self.assertEqual(sum(len(run) for n,k,run in RUNS),47)
        for j,(name,k,run) in enumerate(RUNS):
            self.assertEqual({a for a,_,_,_ in run},{0,90,180,270})
            self.assertEqual(len({row[:3] for row in run}),len(run))
    def test_lane_offset_on_corner(self):
        _,v=lane([(0,0),(0,4),(6,4)],.4)
        self.assertTrue(np.allclose(v,[[.4,0],[.4,3.6],[6,3.6]]))
        with self.assertRaises(ValueError):lane([(0,0),(0,4),(0,0)],.4)
    def test_detect_intersection(self):
        path=[(0,0),(0,5)]
        self.assertTrue(_continuous(path,[('P1',-.1,0),('P2',.1,0)])['collisions'])
        self.assertFalse(_continuous(path,[('P1',-.4,0),('P2',.4,0)])['collisions'])
    def test_local_batch(self):
        m=Model()
        for x in (12,37):
            m.group('Verge57%d'%x,(x,2,22))
            m.box((x,4,18),(1,2,1),'char')
        def points():
            return np.concatenate([v+xyz(m.groups[name],'pos') for name,f in m.faces.items() for v,_,_ in f])
        old=points()
        groups(m)
        self.assertEqual(len(m.groups),1)
        self.assertTrue(np.array_equal(old,points()))
    def test_hidden_faces_only(self):
        m=Model()
        m.group('A',(0,0,0))
        m.box((0,0,0),(3,3,3),'char')
        m.box((0,0,0),(.1,.1,.1),'metal')
        m.box((5,3,0),(1,1,1),'metal')
        pos=np.concatenate([v for v,_,_ in m.faces['A']])
        tri=np.array([[i+b,i+b-1,i] for i in range(0,len(pos),4) for b in (2,3)])
        mask=enclosed(pos*[-100,100,100],tri)
        self.assertTrue(mask[:12].all() and mask[24:].all())
        self.assertFalse(mask[12:24].any())

class StudioExport(TestCase):
    def setUp(self):
        d=Path(os.environ.get('RS_TEST_SNAPSHOT',ROOT/'.studio-v2'))
        if not (d/'all57_release.json').is_file():self.skipTest('Studio readback required')
        self.enterContext(patch.object(st,'D',d))
        self.sc=st.read('all57_release')
        self.by={e['id']:e for e in self.sc}
    def test_gate_negative(self):
        from all57_verify import gate,GATE
        self.assertTrue(gate(self.sc)['ok'])
        self.by[GATE]['colliders'][2]['position']['y']+=.02
        self.assertFalse(gate(self.sc)['ok'])
    def test_preservation(self):
        for e in st.read('all57_before'):
            if e.get('scripts') or e['entityType']=='PresetItem':
                self.assertEqual(self.by[e['id']],e,e['name'])
        self.assertTrue(st.read('all57_release_build')['success'])
    def test_rendering(self):
        self.assertTrue(all(self.by[i]['modelOptimization']==1 for i in shortlist(st.read('all57_pilot'))))
        from publish import eq,props
        lib=st.read('RS57Finish_lib')
        for i,q in st.read('RS57Finish_ids').items():
            self.assertTrue(eq(self.by[i],props(q,lib)))
            self.assertTrue(self.by[i]['ActiveSelf'] and self.by[i]['visible'])
        self.assertEqual(len(set(e['id'] for e in self.sc)),len(self.sc))
    def test_evidence(self):
        if not (st.D/'all57_verified.json').exists():self.skipTest('Dense survey pending')
        r=st.read('all57_verified')
        self.assertFalse(r['failed'])
        for k,n in dict(sections=234,roads=85,crossing_ends=140,building_checks=48,
                        passed_formations=10,confirmed_meshes=64,fleet_vehicles=58).items():
            self.assertEqual(r['summary'][k],n)
        self.assertFalse(r['joint']['max_north_seam_m'])
        self.assertFalse(r['roads']['summary']['short_slots'])
        self.assertGreater(r['geometry']['removed_triangles'],9000)
        self.assertEqual(r['geometry']['compact_groups'],70)

    def test_final_mount(self):
        if not (st.D/'all57_final.json').exists():self.skipTest('Final build pending')
        from all57_fix import roots
        from publish import unchanged,props,eq
        changes=roots(self.sc,False)
        after={e['id']:e for e in st.read('all57_final')}
        self.assertEqual(len(changes),14)
        for i,e in self.by.items():
            self.assertTrue(unchanged(after[i],dict(e,**changes.get(i,{}))),e['name'])
        expected=set(self.by)
        for key in ('RS57Lane','RS57Corners'):
            lib=st.read(key+'_lib')
            for i,q in st.read(key+'_ids').items():
                expected.add(i)
                self.assertTrue(eq(after[i],props(q,lib)))
                self.assertFalse(after[i]['colliders'])
                self.assertEqual(after[i]['materials'],[st.read('RS57Finish_lib')['material']])
        self.assertEqual(set(after),expected)
        self.assertTrue(st.read('all57_final_build')['success'])
    def test_final_survey(self):
        if not (st.D/'all57_verified_final.json').exists():self.skipTest('Final report pending')
        info=st.read('all57_verified_final')
        self.assertFalse(info['failed'])
        self.assertEqual(info['summary']['confirmed_meshes'],64)
        self.assertEqual(info['geometry']['finish_groups'],44)
        self.assertEqual(info['summary']['passed_formations'],10)
        self.assertTrue(all(v>0 for v in st.read('all57_trails')['min_clearance_m'].values()))
        self.assertEqual(len(st.read('all57_wear')['props']),14)

    def test_final_tree_alignment(self):
        from all57_fix import roots
        from publish import unchanged
        if not (st.D/'all57_verified_closed.json').exists():self.skipTest('Closure pending')
        old=st.read('all57_final')
        after={e['id']:e for e in st.read('all57_closed')}
        delta=roots(self.sc)
        self.assertEqual(len(after),len(old))
        for b in old:
            i=b['id']
            self.assertTrue(unchanged(after[i],dict(b,**delta.get(i,{}))),b['name'])
            if i in delta:
                self.assertLess(after[i]['position']['y'],b['position']['y'])
        self.assertTrue(st.read('all57_closed_build')['success'])
        r=st.read('all57_verified_closed')
        self.assertFalse(r['failed'])
        self.assertEqual(r['summary']['confirmed_meshes'],64)

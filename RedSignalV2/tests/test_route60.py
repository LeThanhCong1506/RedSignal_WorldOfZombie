"""Route selection and gameplay-free regression tests on Craftland readback snapshots."""
import sys,os
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import studio_v2 as st
import route60_crown as roof
import route60_path as path
import extraction59_pad as old
import extraction59_lift as lift

class Routes(TestCase):
    def test_shared_departure_and_both_branches(self):
        for q in [(-42.1,-143.3),(-21,-93),(-40,-92)]:
            self.assertEqual(path.section(*q),'AB')
        for q in [(-40,-38),(-30.25,-42),(-20,6),(2.5,25.1)]:
            self.assertEqual(path.section(*q),'BC')
        for q in [(-17,47.2),(-7,55),(14,74.64),(14,89.6)]:
            self.assertEqual(path.section(*q),'CD')
        self.assertIsNone(path.section(55,63))

    def test_radius(self):
        self.assertEqual(path.section(14,101.6),'CD')
        self.assertIsNone(path.section(14,101.61))
        self.assertEqual(path.section(-54.1,-136),'AB')
        self.assertIsNone(path.section(-54.11,-136))

    def test_unchanged_approach(self):
        self.assertAlmostEqual(roof.Z+roof.HALF,old.JOIN)
        self.assertAlmostEqual(roof.TOP,old.TOP)
        self.assertAlmostEqual(roof.Z-old.Z,1)
        self.assertEqual(roof.walks()[0][0][1:],lift.walks()[1][-1][1:])
        self.assertLess(abs(lift.walks()[1][-1][0]-roof.X),.001)
        self.assertLess(roof.HALF,old.HALF)

class Matched(TestCase):
    def setUp(self):
        self.enterContext(patch.object(st,'D',Path(os.getenv('RS_TEST_SNAPSHOT',st.D))))
        if not (st.D/'route60_qa_release.json').exists():
            self.skipTest('Requires V60 Studio readback')
        self.audit=st.read('route60_qa_release')

    def test_saved_bindings(self):
        from route60_mount import verify
        for label in ('saved','release','final'):
            live={q['id']:q for q in st.read('route60_'+label)}
            self.assertEqual(verify(live),len(st.read('route60_before'))+11)
        self.assertTrue(st.read('route60_release_build')['success'])

    def test_census(self):
        groups=st.read('route60_car_placements')
        count=Counter(path.section(c['x'],c['z']) for g in groups for c in g)
        cars=self.audit['fleet']
        self.assertNotIn(None,count)
        for k in ('AB','BC','CD'):
            self.assertGreater(count[k],0)
            self.assertEqual(cars['before'][k]+count[k],cars['after'][k])
        self.assertEqual(cars['before']['total'],4*sum(count.values()))
        self.assertEqual(cars['city_after']-cars['city_before'],sum(count.values()))

    def test_props(self):
        p=st.read('route60_decor')
        self.assertTrue(all(path.section(x,z) for _,x,z,*_ in p['rows']))
        c=p['counts']
        for k,v in c['before'].items():
            self.assertEqual(c['added'][k],int(.4*v+.5))
            self.assertEqual(c['after'][k],v+c['added'][k])
        self.assertEqual(len(p['sites']),c['added']['scenes']+c['added']['posts'])
        self.assertTrue(all(not q['colliders'] for q in st.read('RS60Curbs')))
        self.assertGreater(self.audit['decor']['checks']['min_clearances']['route'],1.6)

    def test_plate_and_paths(self):
        s=self.audit
        self.assertEqual(s['roof']['deck_width'],14)
        self.assertAlmostEqual(s['roof']['area_m2'],186.32)
        self.assertFalse(s['failed'] or s['door_errors'] or s['building_issues'])
        self.assertEqual(s['door_checks'],120)
        self.assertEqual(s['old_formations'],10)
        self.assertEqual(s['roads']['routes'],85)
        self.assertGreaterEqual(min(q['y'] for q in st.read('route60_hits')['deck']),33.639)
        self.assertEqual(roof.check(st.read('route60_release')),s['roof'])

    def test_cost_proxies(self):
        s=self.audit
        self.assertEqual(s['active'][1]-s['active'][0],8)
        self.assertLess(s['culled']['RS60Skyline']['after'],s['removed'])
        for k in ('known_atlases','materials'):
            self.assertEqual(*s['budget'][k])
        self.assertLess(s['net'],.03*s['budget']['instance_triangles'][0])

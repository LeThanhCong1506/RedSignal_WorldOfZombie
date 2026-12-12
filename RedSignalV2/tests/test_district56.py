"""District-wide guardrails. No editor connection during automated tests."""
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
import os
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import studio_v2
from round56_studio import KEY, PATCH, extra, alternate, core
from round56_courts import ZONES
from round56_incidents import LAYOUT
from publish import unchanged,eq,props

class DistrictRepairs(TestCase):
    def test_unique_poses(self):
        angles=core()+extra()+alternate()
        self.assertEqual(len({q[0] for q in angles}),len(angles))

    def test_no_coplanar_courts(self):
        lots=[row[:4] for zone in ZONES.values() for row in zone]
        for j,(x,X,z,Z) in enumerate(lots):
            self.assertGreater(X,x)
            self.assertGreater(Z,z)
            for a,b,c,d in lots[:j]:
                self.assertTrue(X<=a or b<=x or Z<=c or d<=z,(j,a,b,c,d))

    def test_clinic_boundary(self):
        q=PATCH['JR7LhBmJ']
        x=q['position']['x']
        w=q['scale']['x']
        self.assertEqual((x-w/2,x+w/2),(-40,-25.75))
        self.assertEqual(sum(v.get('ActiveSelf') is False for v in PATCH.values()),3)

    def test_studio_saved(self):
        d=Path(os.environ.get('RS_TEST_SNAPSHOT',ROOT/'.studio-v2'))
        if not (d/'district56_reopen.json').is_file():
            self.skipTest('Requires MCP reopening snapshot')
        with patch.object(studio_v2,'D',d):
            base=studio_v2.read('district56_before')
            end={e['id']:e for e in studio_v2.read('district56_reopen')}
            ids=studio_v2.read(KEY+'_ids')
            lib=studio_v2.read(KEY+'_lib')
            self.assertEqual(set(end),set(ids)|{b['id'] for b in base})
            for b in base:
                i=b['id']
                self.assertTrue(unchanged(end[i],dict(b,**PATCH.get(i,{}))),b['name'])
            for i,q in ids.items():
                self.assertTrue(end[i]['visible'] and end[i]['ActiveSelf'])
                self.assertTrue(eq(end[i],props(q,lib)))
                self.assertEqual(end[i]['materials'],[lib['material']])

    def test_routes_and_fleet(self):
        d=Path(os.environ.get('RS_TEST_SNAPSHOT',ROOT/'.studio-v2'))
        if not (d/'district56_qa_reopen.json').is_file():
            self.skipTest('Requires geometry review')
        with patch.object(studio_v2,'D',d):
            evidence=studio_v2.read('district56_qa_reopen')
            self.assertFalse(evidence['failed'])
            self.assertEqual(evidence['fleet']['vehicles'],48+sum(len(cars) for _,cars in LAYOUT))
            self.assertLess(evidence['fleet']['max_tire_gap_m'],.001)
            self.assertFalse(evidence['navigation']['unsupported'])
            self.assertFalse(evidence['navigation']['box_contacts'])
            self.assertFalse(evidence['navigation']['preset_contacts'])

    def test_second_visual_pass(self):
        from round56_studio import LIGHT
        from round56_returns import KEY as UPPER
        d=Path(os.environ.get('RS_TEST_SNAPSHOT',ROOT/'.studio-v2'))
        if not (d/'district56_final.json').exists():
            self.skipTest('Requires second Studio survey')
        with patch.object(studio_v2,'D',d):
            first=studio_v2.read('district56_reopen')
            end={e['id']:e for e in studio_v2.read('district56_final')}
            ids=studio_v2.read(UPPER+'_ids')
            self.assertEqual(set(end),{e['id'] for e in first}|set(ids))
            lib=studio_v2.read(UPPER+'_lib')
            self.assertEqual(lib['material'],studio_v2.read(KEY+'_lib')['material'])
            for e in first:
                i=e['id']
                self.assertTrue(unchanged(end[i],dict(e,**LIGHT.get(i,{}))))
            for i,q in ids.items():
                self.assertTrue(eq(end[i],props(q,lib)))
                self.assertFalse(q['colliders'])
                self.assertGreater(q['low'][1]+q['pos']['y'],3)
            self.assertTrue(studio_v2.read('district56_final_build')['success'])

    def test_final_streets(self):
        d=Path(os.environ.get('RS_TEST_SNAPSHOT',ROOT/'.studio-v2'))
        if not (d/'district56_roads_final.json').exists():
            self.skipTest('Requires completed road review')
        with patch.object(studio_v2,'D',d):
            info=studio_v2.read('district56_roads_final')['summary']
            for k in ('old_lane_dashes','unsupported','unsupported_crossing','short_slots','changed_bindings',
                      'center_in_lane','approach_obstructions','crowns_at_ends'):
                self.assertFalse(info[k],k)
            self.assertEqual(info['routes'],85)
            self.assertEqual(info['raised_over_road'],['c7jXr0vo'])
            self.assertTrue(info['gate']['binding_ok'])
            self.assertFalse(info['gate']['missing_paint'])
            self.assertFalse(info['gate']['transition_errors'])

    def test_loading_bay_and_delivery(self):
        from round56_warehouse import KEY as CANOPY
        d=Path(os.environ.get('RS_TEST_SNAPSHOT',ROOT/'.studio-v2'))
        if not (d/'district56_release.json').exists():
            self.skipTest('Requires last MCP survey')
        with patch.object(studio_v2,'D',d):
            previous=studio_v2.read('district56_final')
            end={e['id']:e for e in studio_v2.read('district56_release')}
            lib=studio_v2.read(CANOPY+'_lib')
            self.assertEqual(lib['material'],studio_v2.read(KEY+'_lib')['material'])
            self.assertEqual(len(end),len(previous)+1)
            self.assertTrue(all(unchanged(end[e['id']],e) for e in previous))
            for i,q in studio_v2.read(CANOPY+'_ids').items():
                self.assertTrue(eq(end[i],props(q,lib)))
                self.assertFalse(q['colliders'])
            self.assertTrue(studio_v2.read('district56_release_build')['success'])
            self.assertFalse(studio_v2.read('district56_qa_release')['failed'])
            self.assertEqual(studio_v2.read('district56_roads_release')['summary'],
                             studio_v2.read('district56_roads_final')['summary'])

"""Geometry unit checks, plus read-only integration checks on the actual Studio exports."""
import os,random,sys
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import studio_v2 as st
from geometry import Model
from outbreak_props import Frame
from density58_cars import LAYOUT
from density58_motifs import LABELS,draw
from density58_studio import angles
from density58_plan import TARGETS
from density58_ground import mark

class StreetDetails(TestCase):
    def test_fleet(self):
        self.assertEqual(len({k for k,_ in LAYOUT}),10)
        self.assertEqual(sum(len(c) for _,c in LAYOUT),17)
        self.assertEqual(sum(bool(c[-1]) for _,lst in LAYOUT for c in lst),9)
        self.assertEqual(len(set(k for k,*_ in angles())),16)

    def test_motif_footprint_and_support(self):
        self.assertEqual(len(LABELS),len(TARGETS))
        for i in range(len(LABELS)):
            m=Model()
            m.group('Test',(0,0,0))
            draw(Frame(m,(0,0,0),0),i,random.Random(42196+i))
            v=np.concatenate([u for u,_,_ in m.faces['Test']])
            self.assertLess(abs(v[:,0]).max(),.39,i)
            self.assertLess(abs(v[:,2]).max(),1.12,i)
            self.assertLess(abs(v[:,1].min()),.012,i)
            self.assertFalse(m.groups['Test']['colliders'])

    def test_paired_track_count(self):
        m=Model()
        m.group('Marks',(0,0,0))
        for j in range(23):
            mark(Frame(m,(0,0,0),0),'skid',1.81,3.87,j,random.Random(j))
        self.assertEqual(len(m.faces['Marks']),227)

class Readback(TestCase):
    def setUp(self):
        self.enterContext(patch.object(st,'D',Path(os.getenv('RS_TEST_SNAPSHOT',st.D))))
        if not (st.D/'density58_verified.json').exists():self.skipTest('Studio readback required')
        self.report=st.read('density58_verified')

    def test_targets(self):
        r=self.report['counts']
        for k,n in r['before'].items():
            self.assertEqual(r['added'][k],int(n*(.25 if k=='cars' else .40)+.5),k)
            self.assertEqual(r['after'][k],n+r['added'][k])
        self.assertEqual(len(r['roads']),73)
        self.assertEqual(len(st.read('density58_sites')),29)

    def test_entities_and_navigation(self):
        from density58_install import verify
        for tag in ['density58_saved','density58_release']:
            self.assertEqual(verify({e['id']:e for e in st.read(tag)}),2271)
        self.assertTrue(self.report['build'])
        self.assertFalse(self.report['failed'])
        actual=self.report['surfaces']['direct_detail_hits']
        self.assertEqual(len(actual),16)
        self.assertTrue(all(actual.values()))
        self.assertEqual(self.report['roads_and_paths']['passed_formations'],10)
        self.assertEqual(self.report['counts']['fleet']['tire_samples'],600)

    def test_documents_and_cables(self):
        from density58_margins import recheck
        self.assertEqual(recheck(),[1,36,1,1,36,1])
        if (st.D/'density58_final.json').exists():
            from density58_install import verify
            for tag in ['density58_finish_saved','density58_final']:
                self.assertEqual(verify({e['id']:e for e in st.read(tag)},final=True),2271)

    def test_no_extra_material_or_atlas(self):
        r=self.report['geometry']
        for key in ('materials','known_atlases','known_atlas_pixels'):
            self.assertEqual(r['before'][key],r['after'][key])
        self.assertEqual(r['added']['RS58Gutter']['colliders'],0)
        self.assertEqual(r['added']['RS58Fleet']['colliders'],34)

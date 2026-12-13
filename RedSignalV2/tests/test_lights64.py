"""Regression tests for D2 using the actual deck layout and Studio readback."""
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
import os,sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import studio_v2 as st
import lights64_model as lamps
import lights64_fx as fx
from park62_pad import build,check
from geometry import Model,xyz

class Guidance(TestCase):
    def test_matches_existing_sockets(self):
        orig=Model()
        build(orig,[])
        surface=[v.mean(axis=0)+lamps.C for v,ink,_ in orig.faces['Pad62']
                 if ink=='lamp' and np.allclose(v[:,1],.054)]
        green,yellow=lamps.positions()
        self.assertEqual(len(surface),len(green))
        self.assertEqual(len(green),21)
        for p,yaw in green:
            self.assertTrue(any(np.allclose(p-a,[0,.001,0],atol=.00001) for a in surface))
        self.assertEqual(len(yellow),8)
        self.assertAlmostEqual(min(abs(p[0]-lamps.C[0])-.0845 for p in yellow),.9485)

    def test_no_obstructions(self):
        m=lamps.geometry()
        self.assertTrue(all(not q['colliders'] for q in m.groups.values()))
        for name,faces in m.faces.items():
            for v,ink,n in faces:
                self.assertTrue(np.isfinite(v).all())
                self.assertTrue(np.isfinite(n).all())
                if name=='Deck64' and min(np.linalg.norm(v[:,[0,2]],axis=1))<7.01:
                    self.assertLessEqual(v[:,1].max(),.025)
        self.assertTrue(all(p[2]-lamps.C[2]>7.82 for p in lamps.POD))

    def test_build_and_flash(self):
        root=Path(os.getenv('RS_TEST_SNAPSHOT',st.D))
        with patch.object(st,'D',root):
            if not (root/'lights64_final.json').exists():self.skipTest('Needs MCP scene snapshot')
            scene=st.read('lights64_final')
            self.assertEqual(fx.validate({e['id']:e for e in scene}),len(scene))
            self.assertTrue(st.read('lights64_final_build')['success'])
            self.assertFalse(any(st.read('lights64_logs').values()))
            pulse=st.read('lights64_pulse_saved')
            self.assertEqual(pulse['RenderMesh'],st.read('RS64Fresnel_lib')['meshes']['Pulse64'])
            self.assertEqual(pulse['RenderMode'],4)
            self.assertTrue(pulse['Loop'])
            self.assertEqual(pulse['RateOverTime'],1)
            self.assertAlmostEqual(pulse['Lifetime'],.38,places=5)
            self.assertEqual(pulse['MaxParticles'],1)
            self.assertEqual(pulse['Radius'],0)
            self.assertEqual(pulse['StartSpeed'],0)
            self.assertEqual(check(scene),check(st.read('lights64_survey')))
            eyes=[xyz(e) for e in scene if e['id'] in st.read('lights64_pins')]
            np.testing.assert_allclose(sorted(eyes),sorted(lamps.PIN),atol=.0001)

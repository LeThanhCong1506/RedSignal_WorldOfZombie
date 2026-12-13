"""North Park. Test observations from Studio. Never inspect serialized scenes."""
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
import sys,os
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import studio_v2 as st
import park62_build as src
import park62_check as qc
import park62_mount as mount
import navigation as nav
from geometry import Model,xyz

class Park(TestCase):
    def test_cameras(self):
        from park62_studio import selected,frames,details
        poses={q[0]:q for q in frames()+details()}
        self.assertEqual(len(poses),47)
        self.assertEqual(sum(q==poses.get(q[0]) for q in selected()),24)

    def test_reject_ghosts_and_holes(self):
        from park62_finish import supported
        q=dict(hit=True,hitName='Tower service shaft',x=14,z=79,y=31.9)
        self.assertFalse(supported(q))
        self.assertFalse(supported(dict(q,hit=False,y=None)))
        self.assertFalse(supported(dict(q,hitName='RS59Airbridge Lift59Lobby',y=.16)))
        self.assertTrue(supported(dict(q,hitName='RS59Airbridge Lift59Lobby',x=25.3,z=98.12,y=.16)))

    def test_route_joins(self):
        legs=qc.legs()
        for a,b in [('Meridian','Cross'),('Cross','Garden'),('Garden','Lobby')]:
            np.testing.assert_allclose(legs[a][0][-1],legs[b][0][0],atol=.0001)
        self.assertGreater(np.linalg.norm(src.MOVE[::2]),26)
        self.assertAlmostEqual(np.linalg.norm(np.diff(legs['Garden'][0],axis=0),axis=1).sum(),28.285,places=3)
        self.assertEqual(legs['Roof'][0][-1],(25.3,33.58,107.6))

    def test_pad(self):
        m=Model()
        src.pad.build(m,[])
        self.assertEqual(set(m.groups),{'Pad62'})
        self.assertLessEqual(len(m.groups['Pad62']['colliders']),10)
        self.assertLess(sum(len(p)-2 for p,_,_ in m.faces['Pad62']),2000)

class StudioPark(TestCase):
    def setUp(self):
        root=Path(os.getenv('RS_TEST_SNAPSHOT',st.D))
        for mod in (st,src,mount):
            self.enterContext(patch.object(mod,'D',root))
        if not (root/'park62_release.json').is_file():self.skipTest('Needs Studio readback')
        self.base=st.read(src.BASE)
        self.new=st.read('park62_final' if (root/'park62_final.json').is_file() else 'park62_release')
        self.by={e['id']:e for e in self.new}

    def test_single_helipad(self):
        pad=src.pad.check(self.new)
        self.assertGreaterEqual(pad['clear_width'],14)
        self.assertLessEqual(pad['max_step'],.026)
        self.assertGreater(pad['headroom'],2.42)
        self.assertFalse({e['name'] for e in nav.active_list(self.new)} & src.RETIRE)
        self.assertFalse({'B7YNM5H1','cnPdPamN'} & self.by.keys())

    def test_preserved(self):
        self.assertEqual(mount.verify(self.by),len(self.new))
        delta=src.changes(self.base)
        self.assertEqual(len(delta),24)
        for e in self.base:
            if 'position' in delta.get(e['id'],{}):
                np.testing.assert_allclose(np.subtract(xyz(self.by[e['id']]),xyz(e)),src.MOVE,atol=.0002)

    def test_split_lot(self):
        row=next(q for q in self.new if q['name']==src.KEY+' Lot62')
        orig=next(q for q in st.read('compact61_before') if q['name']=='Inner city lot 16 22')
        self.assertEqual(orig['materials'],row['materials'])
        np.testing.assert_allclose(xyz(row),xyz(orig),atol=.0001)
        np.testing.assert_allclose(xyz(row['colliders'][0],'size'),xyz(orig,'scale'),atol=.0001)

    def test_walks(self):
        report=qc.test(self.new)
        self.assertFalse(report['failed'])
        self.assertFalse(report['door_errors'])
        self.assertEqual(report['door_checks'],120)

    def test_new_ground(self):
        from park62_finish import supported,BATCH
        if not (st.D/'park62_rays_final.json').exists():self.skipTest('Finish pass pending')
        hits=st.read('park62_rays_final')
        self.assertEqual(len(hits),1069)
        self.assertTrue(all(supported(h) for h in hits[625:]))
        self.assertTrue(all(q['hitName']==src.KEY+' Pad62' and abs(q['y']-33.58)<.062 for q in hits[:625]))
        self.assertEqual({e['name'].split()[-1] for e in self.new if e['name'].startswith(src.KEY+' ')
                          and e['modelOptimization']==1},BATCH)
        self.assertTrue(st.read('park62_final_build')['success'])
        self.assertFalse(any(st.read('park62_final_logs').values()))

    def test_shifted_cabin_rejected(self):
        roof=next(e for e in self.new if e['name'].endswith(' Lift59Roof'))
        roof['position']['z']+=.05
        with self.assertRaises(AssertionError):mount.verify(self.by)

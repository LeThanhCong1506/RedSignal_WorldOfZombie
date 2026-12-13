"""Read back optimizations from MCP captures, never access serialized scene files."""
import os,sys
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import studio_v2 as st
import compact61_pack as pack
import compact61_instances as streets
import compact61_mount as mount

class Compact(TestCase):
    def setUp(self):
        base=Path(os.getenv('RS_TEST_SNAPSHOT',st.D))
        for obj in (st,pack,mount):
            self.enterContext(patch.object(obj,'D',base))
        import all57_budget
        self.enterContext(patch.object(all57_budget,'D',base))
        if not (base/'compact61_saved.json').is_file():self.skipTest('Studio readback required')
        self.base=st.read('compact61_before')
        self.live=st.read('compact61_saved')

    def test_preserved(self):
        r=mount.verify({q['id']:q for q in self.live})
        self.assertEqual(r['sources'],283)
        self.assertEqual(r['reduction'],244)
        self.assertEqual(r['preserved_colliders'],83)
        self.assertEqual(r['active'],2034)
        self.assertEqual(r['checked'],268)
        self.assertEqual(r['facades'],144)

    def test_reject_moved_collider(self):
        q=next(q for q in self.live if q['name'].startswith(pack.KEY+' ') and q['colliders'])
        q['colliders'][0]['position']['z']+=.04
        with self.assertRaises(AssertionError):pack.check(self.base,self.live)

    def test_reject_altered_street(self):
        ids=streets.shortlist(self.base)
        entity=next(q for q in self.live if q['id']==ids[0])
        entity['position']['x']+=.02
        with self.assertRaises(ValueError):streets.verify(self.base,self.live,ids)

    def test_static_only(self):
        ids=set(mount.sources())
        self.assertFalse(any(q.get('parentId') in ids for q in self.base))
        self.assertTrue(all(not q.get('scripts') and not q.get('isTrigger')
                            for q in self.base if q['id'] in ids))
        self.assertTrue(all(q['material'] in pack.palette() for q in st.read(pack.KEY)))
        self.assertTrue(all(len(q['colliders'])<=24 for q in st.read(pack.KEY)))

    def test_post_build(self):
        if not (st.D/'compact61_final.json').exists():self.skipTest('Final snapshot not yet published')
        readback=st.read('compact61_final')
        live={q['id']:q for q in readback}
        self.assertEqual(len(live),len(self.base)-244)
        self.assertEqual(mount.verify(live,'clean')['active'],2034)
        self.assertTrue(st.read('compact61_final_build')['success'])
        self.assertFalse(any(st.read('compact61_final_logs').values()))

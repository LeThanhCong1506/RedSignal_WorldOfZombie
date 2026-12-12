"""Street dressing regressions. Studio captures are optional for off-site test runs."""
import os
import sys
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from geometry import Model
import studio_v2
from outbreak_fleet import shared_uv
import side_wear
from side_studio import POSES,KEY


class EvacuationDistrict(TestCase):
    def test_survey_angles(self):
        ids = {n for n,_,_ in POSES}
        self.assertEqual(len(POSES), len(ids))
        self.assertTrue({"lantern","lanternWest","lanternEast","lanternRear","upper","louver"} <= ids)

    def test_facade_batches_and_uvs(self):
        m=Model()
        side_wear.build(m,[])
        self.assertEqual(len(m.groups),8)
        self.assertEqual(len(m.signs),3)
        supported = set(shared_uv())|{f"sign{i}" for i in range(3)}
        for name,faces in m.faces.items():
            self.assertLess(len(m.groups[name]["colliders"]), 8)
            self.assertTrue({k for _,k,_ in faces} <= supported)
            pts = np.concatenate([v for v,_,_ in faces])
            self.assertTrue(np.isfinite(pts).all())
            self.assertLess(len(pts), 65000)
            self.assertGreater(pts[:,1].max(), 4)

    def test_saved_geometry(self):
        folder=Path(os.environ.get("RS_TEST_SNAPSHOT", ROOT / ".studio-v2"))
        if not all((folder / f"{k}.json").exists() for k in ("side_reopen","outbreak_reopen", KEY+"_ids",KEY+"_lib")):
            self.skipTest("Requires Studio surveys")
        from publish import unchanged,eq,props
        import outbreak_layout
        with patch.object(studio_v2, "D", folder):
            scene = studio_v2.read("side_reopen")
            first = studio_v2.read("outbreak_reopen")
            now = {e["id"]:e for e in scene}
            self.assertTrue(all(unchanged(now[e["id"]],e) for e in first))
            ids=studio_v2.read(KEY+"_ids")
            self.assertEqual(len(scene),len(first)+len(ids))
            lib=studio_v2.read(KEY+"_lib")
            for i,q in ids.items():
                self.assertTrue(eq(now[i], props(q,lib)))
                self.assertTrue(now[i]["visible"] and now[i]["ActiveSelf"])
            result=outbreak_layout.audit(scene)
            self.assertEqual(result["vehicles"],48)
            self.assertLess(result["max_tire_gap_m"],.001)

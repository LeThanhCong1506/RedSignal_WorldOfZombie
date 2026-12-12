"""Offline regression checks for the published editor survey. No live asset access."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT.parent / "QA/RedSignal_M1/Ultra"
if not (REPORT / "phep-do.json").is_file():
    REPORT = ROOT / "QA/RedSignal_M1/Ultra"


class StreetEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((REPORT/"phep-do.json").read_text(encoding="utf8"))
        cls.data = cls.report["audit"]

    def test_full_route_catalog_and_camera_pairs(self):
        views = json.loads((REPORT/"goc-may.json").read_text(encoding="utf8"))
        names = {v["n"] for v in views}
        expected = {f"M{i:02d}" for i in range(1,45)}
        expected.update(f"V{i:02d}" for i in range(1,38) if i!=21)
        expected.update("V21"+i for i in "abcde")
        self.assertEqual(len(expected),85)
        self.assertFalse(expected-names)
        self.assertEqual(len(views),len(names))
        self.assertEqual(len(views),154)
        for v in views:
            for k in ("src","after"):
                self.assertEqual(v[k].split("/")[-1],v["n"])
            self.assertNotEqual(v["src"],v["after"])

    def test_surface_and_crosswalk_closure(self):
        lanes = self.data["after"]["lanes"]
        self.assertEqual((lanes["routes"],lanes["segments"],lanes["ends"]),(85,234,140))
        self.assertEqual((lanes["unsupported"],lanes["unsupported_crossing"]),(0,0))
        self.assertEqual(self.data["after"]["open_slots"],[])
        crossings = self.data["markings"]["crossings"]
        self.assertEqual(len(crossings),79)
        self.assertTrue(all(abs(a-1)<.001 for _,_,a in crossings))

    def test_roots_collars_and_landing_clearance(self):
        q = self.report["independent"]["summary"]
        self.assertEqual(q["old_well_points"],2178)
        self.assertLessEqual(q["old_well_max_gap"],0)
        self.assertGreaterEqual(q["min_setback"],1.16)
        for key in ("centered","foliage","lamp_collar_review","unsupported_centers"):
            self.assertFalse(q[key])
        self.assertEqual(self.data["plant"]["above_support_after"],0)

    def test_vehicle_contact_and_navigation(self):
        v = self.data["cars"]
        self.assertEqual((v["vehicles"],v["clusters"],v["tire_samples"]),(40,14,320))
        self.assertLess(v["max_tire_gap_m"],.001)
        self.assertGreaterEqual(v["clearance_lower_bounds_m"]["path"],1.35)
        g = self.data["ground"]
        self.assertFalse(g["review"])
        self.assertFalse(g["building_failures"])
        for k in ("unsupported","box_contacts","preset_contacts"):
            self.assertEqual(g["nav"]["summary"][k],0)
        self.assertTrue(self.report["build_success"])

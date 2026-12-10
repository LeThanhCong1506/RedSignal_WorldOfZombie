import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from roads import Road, audit, inspect_ends, inspect_segments


def box(lo, hi, a, b):
    return [(lo, a), (lo, b), (hi, b), (hi, a)]


def example(*polys):
    return Road("T", "Z", 10, 0, 20, 6, "test", polys)


class Geometry(unittest.TestCase):
    def test_lateral_strip_does_not_extend_road(self):
        road = example(box(0, 10, 7, 10), box(0, 10, 10, 13), box(0, 10, 14, 16))
        self.assertEqual(road.span(5), (7, 13))
        self.assertIsNone(road.span(12))

    def test_width_transition_preserves_station(self):
        road = example(box(0, 10, 7, 13), box(10, 19, 5, 15), box(19, 20, 10, 15))
        seg = {"Đoạn": "1", "Tuyến gốc": "T", "Từ (m)": "0", "Đến (m)": "20"}
        result = next(inspect_segments([seg], {"T": road}))
        self.assertEqual(result["jumps"], [dict(route="T", x=10, z=10, before_m=6, after_m=10)])

    def test_incomplete_archive_and_extended_approach(self):
        end = {"Mã tuyến": "T", "Tọa độ dọc (m)": "4", "Phía so với tim đường": "-1",
               "Số": "1", "Bề rộng cửa mở đã kiểm (m)": "2.8"}
        props = [{"ID": "test", "Sau_X": x, "Sau_Z": z, "Ten": "lamp"}
                 for x, z in [(5, 5), (5, 7), (15, 4)]]
        actual = next(inspect_ends([end], {"T": example()}, props))
        self.assertIsNone(actual["measured_m"])
        self.assertEqual(len(actual["nearby"]), 1)
        self.assertEqual(actual["nearby"][0]["depth_m"], 2)


class Archive(unittest.TestCase):
    def test_december_qa(self):
        qa = Path("QA/RedSignal_M1")
        source = next((d/qa for d in [ROOT.parent, ROOT.parent.parent/"RedSignal_WorldOfZombie"]
                       if (d/qa/"MoiNoiDuongVaVia/hinh-hoc-kiem-chung.json.gz").is_file()), None)
        if source is None:
            self.skipTest("Chưa có bộ QA tháng 12")
        report, segments, ends = audit(source)
        self.assertEqual((len(segments), len(ends)), (234, 140))
        self.assertEqual(report["summary"]["ends_measured"], 120)
        self.assertEqual({e["route"] for e in report["review_width"]}, {"V11", "V12", "V26"})
        self.assertEqual({j["route"] for j in report["review_transitions"]}, {"V11", "V12"})
        self.assertEqual([e["end"] for e in report["review_ends"]], [101])
        self.assertEqual(report["review_ends"][0]["nearby"][0]["depth_m"], 1.95)


class MountedStreets(unittest.TestCase):
    """Tests needing the local Studio export are optional on a clean checkout."""
    @classmethod
    def setUpClass(cls):
        import json, os
        src = Path(os.environ.get("RS_TEST_SNAPSHOT", ROOT/".studio-v2")) / "baseline.json"
        if not src.is_file():
            raise unittest.SkipTest("Cần bản chụp MCP baseline.json")
        import geometry
        import streets
        cls.m = geometry.Model()
        scene = json.loads(src.read_text(encoding="utf-8"))
        cls.changes = streets.changes(scene)
        streets.build(cls.m, scene)

    def test_budget_and_winding(self):
        import numpy as np
        self.assertLessEqual(len(self.m.groups), 12)
        self.assertLess(sum(len(v)-2 for group in self.m.faces.values() for v,_,_ in group), 10000)
        for group, faces in self.m.faces.items():
            self.assertLessEqual(len(self.m.groups[group]["colliders"]), 24)
            for v, key, normals in faces:
                for i in range(1, len(v)-1):
                    self.assertGreater(np.cross(v[i]-v[0], v[i+1]-v[0]) @ normals[0], 1e-9, (group, key))

    def test_east_lamps_clear_v23(self):
        self.assertEqual(self.changes["IQAfSdLJ"], {"ActiveSelf": False})
        kit = self.m.groups["RD_EastLamp"]
        centers = {tuple(round(c["position"][k] + kit["pos"][k], 3) for k in "xz")
                   for c in kit["colliders"]}
        self.assertEqual(centers, {(187.1, -122.375), (135.75, -160.05),
                                   (137.4, -107.5), (133.5, -83.45)})

    def test_table_transitions(self):
        table = self.m.groups["RD_V12"]
        def height(c):
            return c["position"]["y"] + table["pos"]["y"] + c["size"]["y"]/2
        south_to_north = sorted(table["colliders"], key=lambda c: c["position"]["z"])
        heights = [.089] + list(map(height, south_to_north)) + [.049]
        self.assertAlmostEqual(max(heights), .16)
        self.assertLess(max(abs(a-b) for a,b in zip(heights, heights[1:])), .02)


if __name__ == "__main__":
    unittest.main()

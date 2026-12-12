"""RS54 regression checks. Only the survey test needs a saved Studio export."""
from itertools import combinations, product
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import outbreak_cars as cars
import outbreak_layout as layout
import outbreak_surface as surface
import studio_v2
from finishes import PALETTE
from geometry import Model, orient, xyz
from ultra_traffic import _sample, _separation


class Incidents(unittest.TestCase):
    def test_density_and_headings(self):
        sizes = [len(group) for _, group in layout.INCIDENTS]
        self.assertEqual((len(sizes), sum(sizes)), (14, 48))
        self.assertLessEqual(min(sizes), 2)
        self.assertGreaterEqual(max(sizes), 6)
        fleet = [car for _, group in layout.INCIDENTS for car in group]
        self.assertEqual({car[3] for car in fleet}, {"sedan", "taxi", "van"})
        self.assertEqual({car[5] for car in fleet}, {1, 2, 3})
        self.assertEqual({car[6] for car in fleet}, {-1, 0, 1})
        self.assertGreaterEqual(sum(30 <= car[2] % 90 <= 60 for car in fleet), 6)

    def test_separation_even_between_batches(self):
        boxes = []
        for road, batch in layout.INCIDENTS:
            for x, z, yaw, kind, _, _, door in batch:
                rot = orient(yaw)[::2, ::2]
                half = np.array([1.024, 2.432 if kind == "van" else 2.345])
                center = np.array([x, z])
                parts = [(center, rot, half)]
                if door:
                    front = 1.62 if kind == "van" else 1.015
                    parts.append((center + rot @ [1.35*door, (front-.52)/2],
                                  rot, np.array([.336, (front+.52)/2])))
                for mid, r, h in parts:
                    for other, axis, ext in boxes:
                        gap = _separation(mid, r, h, other, (axis*ext).T)
                        self.assertGreaterEqual(gap, .14, (road, x, z, other))
                boxes.extend(parts)

    def test_optional_studio_survey(self):
        folder = Path(os.environ.get("RS_TEST_SNAPSHOT", ROOT / ".studio-v2"))
        if not all((folder / f"{name}.json").is_file()
                   for name in ("outbreak_before", "ultra_bounds")):
            self.skipTest("Requires outbreak_before.json and ultra_bounds.json")
        with patch.object(studio_v2, "D", folder):
            scene = studio_v2.read("outbreak_before")
            report = layout.audit(scene)
        self.assertEqual((report["clusters"], report["vehicles"], report["doors"]), (14, 48, 17))
        self.assertEqual(report["tire_samples"], 4 * 2 * 48)
        self.assertGreaterEqual(report["crossings_and_bays"], 89)
        self.assertLess(report["max_tire_gap_m"], .001)
        for key, limit in dict(path=1.35, vehicle=.14, prop=.12, curb=.12, zebra=1.).items():
            self.assertGreaterEqual(report["clearance_lower_bounds_m"][key], limit, key)


class Wrecks(unittest.TestCase):
    def test_wheels_openings_and_colliders(self):
        for i, (kind, door) in enumerate(product(("sedan", "taxi", "van"), (-1, 0, 1))):
            with self.subTest(kind=kind, door=door):
                damage = 1 + (i + i//3) % 3
                c = dict(kind=kind, door=door, x=-18.2, y=.089, z=12., yaw=37,
                         color="yellow" if kind == "taxi" else "red",
                         damage=damage, variant=(0, 1, 3, 2)[damage])
                m = Model()
                m.group("Test", (-20, 0, 10))
                cars.draw(m, c, i)
                colliders = m.groups[m.k]["colliders"]
                self.assertEqual(len(colliders), 2)
                self.assertTrue(all(xyz(b, "rotation")[1] == c["yaw"] for b in colliders))
                faces = m.faces[m.k]
                self.assertFalse({k for _, k, _ in faces} - PALETTE.keys() - surface.SWATCHES.keys())
                vertices = np.concatenate([v for v, _, _ in faces]) + m.p
                local = (vertices - [c["x"], c["y"], c["z"]]) @ orient(c["yaw"])
                self.assertAlmostEqual(local[:, 1].min(), 0)
                half_length = 2.432 if kind == "van" else 2.345
                self.assertLessEqual(abs(local[:, 2]).max(), half_length + 1e-7)
                # Two contact edges per tire, including after panel deformation.
                contacts = vertices[abs(local[:, 1]) < 1e-7, ::2]
                expected = _sample(c)[-1][:8]
                np.testing.assert_array_equal(np.unique(contacts.round(6), axis=0),
                                              np.unique(expected.round(6), axis=0))
                outside = local[abs(local[:, 0]) > 1.024]
                self.assertEqual(bool(len(outside)), bool(door))
                if door:
                    self.assertGreater((outside[:, 0]*door).min(), 1.024)
                    self.assertTrue(1.45 < abs(outside[:, 0]).max() <= 1.68)
                    self.assertGreaterEqual(outside[:, 2].min(), -.515)
                    self.assertLessEqual(outside[:, 2].max(), 1.62 if kind == "van" else 1.015)

    def test_revised_glass_and_tire_envelopes(self):
        from outbreak_fleet import shared_uv, refine
        uv = shared_uv()
        vehicles = [row for _, group in layout.INCIDENTS for row in group]
        for j, (x, z, yaw, kind, color, damage, door) in enumerate(vehicles):
            c = dict(x=x, z=z, y=.09, yaw=yaw, kind=kind, color=color, damage=damage,
                     variant=(0, 1, 3, 2)[damage], door=door)
            m = Model()
            m.group("Fleet", (0, 0, 0))
            refine(m, c, j, uv)
            self.assertEqual(len(m.groups[m.k]["colliders"]), 2)
            panes = [k for _, k, _ in m.faces[m.k] if k.startswith("broken-")]
            self.assertLessEqual(len(panes), 1)
            for _, k, _ in m.faces[m.k]:
                self.assertIn(k, uv)
            pts = np.concatenate([v for v, _, _ in m.faces[m.k]])
            local = (pts - [x, .09, z]) @ orient(yaw)
            self.assertAlmostEqual(local[:, 1].min(), 0)
            self.assertLessEqual(abs(local[:, 0]).max(), 1.68 if door else 1.024)
            contacts = pts[abs(local[:, 1]) < 1e-7, ::2]
            np.testing.assert_array_equal(np.unique(contacts.round(6), axis=0),
                                          np.unique(_sample(c)[-1][:8].round(6), axis=0))

    def test_atlas_preserves_base_and_signs(self):
        signs = [(f"EXIT {j}", 4, "red") for j in range(16)]
        # Use a local fallback only when the production Windows font is missing.
        truetype = ImageFont.truetype
        def font(name, size):
            return truetype(name if Path(name).is_file() else "DejaVuSans-Bold.ttf", size)

        with TemporaryDirectory() as folder, patch.object(ImageFont, "truetype", font):
            path = Path(folder) / "roads.png"
            uv = surface.atlas(signs, path)
            expected = set(PALETTE) | set(surface.SWATCHES) | {f"sign{i}" for i in range(16)}
            self.assertEqual(set(uv), expected)
            with Image.open(path) as im:
                self.assertEqual(im.size, (2048, 2048))
                for key, (left, bottom, right, top) in uv.items():
                    self.assertTrue(0 < left < right < 1 and 0 < bottom < top < 1, key)
                    tile = im.crop((left*2048, (1-top)*2048, right*2048, (1-bottom)*2048))
                    self.assertGreater(np.asarray(tile.convert("L")).std(), 1., key)
            for a, b in combinations(uv, 2):
                x, y, r, t = uv[a]
                u, v, s, h = uv[b]
                self.assertTrue(r <= u or s <= x or t <= v or h <= y, (a, b))


if __name__ == "__main__":
    unittest.main()

"""North Park plant geometry, pilot and final build, using QA observations only."""
import os
from pathlib import Path
import random
import sys
from unittest import TestCase
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from geometry import Model, xyz
import grove63_build as src
import grove63_check as qc
import grove63_palm as palms
import grove63_snag as snag
import grove63_studio as cameras
from park62_finish import supported
import studio_v2 as st


class Vegetation(TestCase):
    def geometry(self, model, group):
        faces = model.faces[group]
        vertices = np.vstack([v for v, _, _ in faces])
        normals = np.vstack([n for _, _, n in faces])
        self.assertEqual(vertices.shape, normals.shape)
        self.assertTrue(np.isfinite(vertices).all())
        np.testing.assert_allclose(np.linalg.norm(normals, axis=1), 1, atol=1e-6)
        triangles = np.stack([v[[0, j, j+1]] for v, _, _ in faces for j in range(1, len(v)-1)])
        a, b, c = triangles.transpose(1, 0, 2)
        self.assertTrue((np.linalg.norm(np.cross(b-a, c-a), axis=1) > 1e-9).all())
        self.assertEqual(model.groups[group]['colliders'], [])
        return vertices, {ink for _, ink, _ in faces}

    def test_all_camera_anchors(self):
        frames = cameras.frames()
        self.assertEqual(len(frames), 35)
        names = {name for name, _, _ in frames}
        self.assertEqual(len(names), len(frames))
        self.assertTrue({'deadwood', 'palmRoot', 'flower', 'crown', 'court', 'southPlan',
                         'eastPlan', 'westPlan', 'park62Plan'} <= names)
        poses = np.asarray([[p, r] for _, p, r in frames])
        self.assertEqual(poses.shape, (35, 2, 3))
        self.assertTrue(np.isfinite(poses).all())
        self.assertEqual(len(np.unique(poses.reshape(35, 6), axis=0)), 35)

    def test_palm_envelope_and_anchor(self):
        model = Model()
        palms.palm(model)
        verts, inks = self.geometry(model, 'Palm63')
        self.assertEqual(xyz(model.groups['Palm63'], 'pos'), (0, 0, 0))
        np.testing.assert_allclose(verts.min(axis=0), palms.CENTRE-palms.EXTENT, atol=1e-6)
        np.testing.assert_allclose(verts.max(axis=0), palms.CENTRE+palms.EXTENT, atol=1e-6)
        self.assertTrue({'palmBark', 'palm', 'palm2', 'palmDry', 'nut'} <= inks)

    def test_storm_broken_tree(self):
        model = Model()
        snag.snag(model)
        vertices, inks = self.geometry(model, 'Snag63')
        np.testing.assert_allclose(xyz(model.groups['Snag63'], 'pos'), [28.85, .015, 70.15])
        self.assertTrue({'twig', 'bark63', 'wine'} <= inks)
        self.assertLess(vertices[:, 1].min(), 0)
        self.assertGreater(vertices[:, 1].max(), 5.)
        # No low branches or roots enter the east walk, whose west edge is x=30.
        low = vertices[vertices[:, 1] < 1.9]
        self.assertLess(snag.ORIGIN[0] + low[:, 0].max(), 30.)

    def test_bedding_and_flower_heads(self):
        model = Model()
        model.group('Bed', (0, 0, 0))
        rng = random.Random(634)
        src.flora.shrub(model, rng, 0, .3, 0, 1.45, 4., 45., 1)
        src.perennials(model, rng, 0, .3, 0, 1.45, 4., 45., 1)
        v, inks = self.geometry(model, 'Bed')
        self.assertTrue({'pollen', 'stalk', 'blade'} <= inks)
        self.assertLess(v[:, 1].min(), .3)
        self.assertGreater(v[:, 1].max(), .7)


class StudioGrove(TestCase):
    def setUp(self):
        root = Path(os.getenv('RS_TEST_SNAPSHOT', st.D))
        for module in (st, src, qc):
            self.enterContext(patch.object(module, 'D', root))
        if not (root / 'grove63_final.json').is_file():
            self.skipTest('Requires the first mounted Studio readback')
        self.before = st.read(src.BASE)
        self.final = st.read('grove63_final')
        self.by = {e['id']: e for e in self.final}
        self.delta = st.read('grove63_delta')

    def test_mounted_scope_and_collisions(self):
        self.assertEqual(self.delta, qc.changes(self.before, st.read(src.KEY+'_lib')))
        self.assertEqual(qc.verify(self.final, self.before, self.delta), len(self.before))
        groups = src.observed(self.final)
        self.assertEqual(sum(len(e['colliders']) for e in groups.values()), 59)
        self.assertEqual(set(self.delta), {e['id'] for e in groups.values()} |
                         set(src.PALMS) | {self.by['fll1Ommh']['parentId']})

    def test_moved_box_is_detected(self):
        bed = src.observed(self.final)['Garden62West']
        bed['colliders'][0]['position']['x'] += .04
        with self.assertRaises(AssertionError):
            qc.verify(self.final, self.before, self.delta)

    def test_nine_palms_share_one_render_mesh(self):
        children = [self.by[i] for i in src.PALMS]
        self.assertEqual(len({c['parentId'] for c in children}), 9)
        self.assertEqual(len({c['mesh'] for c in children}), 1)
        for child in children:
            self.assertEqual(xyz(child), (0, 0, 0))
            self.assertTrue(child['visible'] and child['ActiveSelf'])
            self.assertFalse(child['colliders'])
        self.assertEqual(xyz(self.by['IiDf0Rsb']), (25.15, 0, 81.15))
        for key in ('QuZ3st7U', 'fll1Ommh'):
            b = st.read('grove63_palm_bounds_'+key)['boundingBox']
            np.testing.assert_allclose(xyz(b, 'center'), palms.CENTRE, atol=1e-5)
            np.testing.assert_allclose(xyz(b, 'extents'), palms.EXTENT, atol=1e-5)

    def test_planting_manifest(self):
        stats = st.read('grove63_stats')
        self.assertEqual(len(stats['beds']), 19)
        self.assertEqual({(b[0], b[1]) for b in stats['beds']},
                         {(g, i) for g, beds in src.BEDS.items() for i, _ in beds})
        self.assertEqual(len({(x, z) for x, _, z, _, _ in stats['trees']}), 12)
        self.assertCountEqual(stats['palms'], src.PALMS)
        self.assertGreater(stats['flowers'], 0)
        self.assertEqual(st.read('grove63_qa_dry')['contact_faces'], {})
        for row in st.read(src.KEY):
            name = row['name']
            counts = stats['compact'][name]
            self.assertEqual(sum(stats['stats'][name].values()), counts['before'])
            self.assertEqual(row['triangles'], counts['after'])
            self.assertLessEqual(counts['after'], counts['before'])
            self.assertGreater(counts['after'], 0)

    def test_full_walk_and_plant_samples(self):
        walk = st.read('grove63_walk')
        self.assertEqual(len(walk), 444)
        self.assertTrue(all(supported(h) for h in walk))
        hits = st.read('grove63_hits')
        self.assertEqual(len(hits), 19 + 12 + 9)
        self.assertTrue(all(h['hit'] and not h['isSea'] for h in hits))
        self.assertEqual(sum(h['hitName'] == 'Coconut canopy and trunk' for h in hits), 9)

    def test_matched_views(self):
        for tag in ('pre', 'post'):
            poses = st.read('grove63_'+tag+'_poses')
            self.assertEqual(poses, [list(p) for p in cameras.frames()])

    def test_build_and_shared_material(self):
        self.assertTrue(st.read('grove63_final_build')['success'])
        self.assertFalse(any(st.read('grove63_logs').values()))
        material = st.read('grove63_material')
        params = material['paramValue']
        self.assertEqual(params['_CullMode'], 0)
        self.assertEqual(params['_MainTex']['Texture'], st.read(src.KEY+'_lib')['png'])
        for p in self.delta.values():
            if 'mesh' in p:
                self.assertEqual(p['materials'], [material['id']])
                self.assertEqual(p['modelOptimization'], 1)

    def test_final_crown_and_snag(self):
        if not (st.D/'grove63_release.json').exists():self.skipTest('Needs second Studio pass')
        from grove63_finish import confirm, TREE
        scene=st.read('grove63_release')
        self.assertEqual(confirm(scene),len(st.read(src.BASE))+1)
        self.assertTrue(st.read('grove63_release_build')['success'])
        self.assertFalse(any(st.read('grove63_release_logs').values()))
        mesh=st.read('RS63Boughs_lib')
        self.assertEqual(mesh['material'],st.read('RS63Botanic_lib')['material'])
        self.assertEqual(set(mesh['meshes']),set(src.GROUPS)|{'Snag63'})
        original=next(q for q in scene if q['id']==TREE)
        self.assertFalse(original['visible'])
        original['visible']=True
        with self.assertRaises(AssertionError):confirm(scene)

    def test_release_clearance(self):
        if not (st.D/'grove63_sweep.json').exists():self.skipTest('Needs final path sweep')
        result=st.read('grove63_qa_release')
        sweep=st.read('grove63_sweep')
        self.assertEqual(sweep['samples'],result['trace']['total'])
        self.assertEqual(sweep['paths'],len(result['trace']['routes']))
        self.assertFalse(sweep['contacts'])
        self.assertFalse(result['trace']['failed'])
        self.assertFalse(result['trace']['door_errors'])
        self.assertTrue(all(result['prior']['compact61_matches'].values()))
        self.assertEqual(st.read('grove63_edge')['flowers'],172)

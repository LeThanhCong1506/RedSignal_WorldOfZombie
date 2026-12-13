"""Read-only shortlist for Studio's native ClassicBatch mode on static street meshes.

This module never writes, removes, reparents or imports any asset. The older road
survey stores surface profiles, not UVs, normals or the underside of the meshes.
Keep every render mesh and its nonconvex collider intact. A shared material is
only an opportunity to batch, not evidence of lower Studio Cost.
"""
from collections import Counter, defaultdict
from itertools import combinations
from math import dist
import re

from all57_budget import _read


BASE = 'route60_release'
MODE = 1
PART = re.compile(r'-(Joint|RampJoint|Kerb[ABD]|EdgeCap|Access)\d+\.~@FFFUB$')
FIELDS = ('name', 'id', 'entityType', 'mesh', 'parentId', 'materials', 'position',
          'rotation', 'scale', 'visible', 'ActiveSelf', 'VisibilityLayer', 'isTrigger',
          'physicalLayer', 'collidable', 'colliders', 'scripts', 'ecaProps')


def _by_id(scene):
    return scene if isinstance(scene, dict) else {e['id']: e for e in scene}


def _is_static(e, by, parents):
    if e['entityType'] != 'MeshEntity' or not PART.search(e.get('mesh', '')):
        return False
    if (not e.get('visible') or not e.get('ActiveSelf') or e['id'] in parents
            or e.get('isTrigger') or not e.get('collidable')
            or e.get('VisibilityLayer') != 0 or e.get('physicalLayer') != 0
            or e.get('scripts') or any(e.get('ecaProps', {}).values())
            or len(e.get('materials', ())) != 1 or not e['materials'][0]
            or len(e.get('colliders', ())) != 1 or min(e['scale'].values()) <= 0):
        return False
    col = e['colliders'][0]
    if (col['colliderType'] != 'MeshCollider' or col.get('isConvexIfMesh')
            or not col.get('enable') or col.get('meshUUID') != e['mesh']):
        return False
    parent = by[e['parentId']]
    checked = set()
    while parent['entityType'] != 'Scene':
        if (parent['id'] in checked or parent['entityType'] != 'EmptyEntity'
                or not parent.get('ActiveSelf') or parent.get('scripts')
                or any(parent['position'].values()) or any(parent['rotation'].values())
                or set(parent['scale'].values()) != {1}):
            return False
        checked.add(parent['id'])
        parent = by[parent['parentId']]
    return True


def _preserved(old, new):
    return all(old.get(k) == new.get(k) for k in FIELDS)


def groups(scene, span=80.):
    """Group by existing material only. Cap local scale and nearest sibling distance.

    span is an authoring preference, not a Studio threshold. Pass None to review
    even the largest surfaces. This never physically merges disconnected streets.
    """
    old = _by_id(_read(BASE))
    by = _by_id(scene)
    parents = {e.get('parentId') for e in by.values()}
    mats = defaultdict(list)
    for i, e in by.items():
        if i not in old or not _is_static(e, by, parents) or not _preserved(old[i], e):
            continue
        if e.get('modelOptimization') != 0 or old[i].get('modelOptimization') != 0:
            continue
        if span is not None and max(e['scale'].values()) > span:
            continue
        mats[e['materials'][0]].append(i)
    result = []
    for ids in mats.values():
        pts = {i: tuple(by[i]['position'][a] for a in 'xyz') for i in ids}
        selected = set()
        for a, b in combinations(ids, 2):
            if pts[a] != pts[b] and (span is None or dist(pts[a], pts[b]) <= span):
                selected.update((a, b))
        if selected:
            result.append(sorted(selected))
    return sorted(result, key=lambda g: (-len(g), g[0]))


def shortlist(scene, span=80.):
    return [i for group in groups(scene, span=span) for i in group]


def verify(before, after, changed):
    """Check all street surfaces including skipped ones after a Studio readback."""
    before, after = _by_id(before), _by_id(after)
    selected = set(changed)
    if not selected.issubset(shortlist(before, span=None)):
        raise ValueError('Unexpected street batch target')
    old_ids, new_ids = [{i for i, e in snap.items() if PART.search(e.get('mesh', ''))}
                        for snap in (before, after)]
    if old_ids != new_ids:
        raise ValueError('Street surface set changed')
    parents = {e.get('parentId') for e in after.values()}
    for i in old_ids:
        expected = MODE if i in selected else before[i].get('modelOptimization')
        if not _preserved(before[i], after[i]) or after[i].get('modelOptimization') != expected:
            raise ValueError('Unexpected surface or collider change at ' + i)
        if i in selected and not _is_static(after[i], after, parents):
            raise ValueError('Street mesh is no longer static at ' + i)
    return dict(checked=len(old_ids), classic_batch=len(selected))


if __name__ == '__main__':
    scene = _by_id(_read(BASE))
    for size in (80., None):
        batches = groups(scene, size)
        ids = [i for group in batches for i in group]
        print(size, len(ids), 'eligible in', len(batches), 'material groups',
              Counter(PART.search(scene[i]['mesh'])[1] for i in ids))

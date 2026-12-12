"""Probe the RedSignal MCP snapshot at vegetation and streetlamp feet.

All bounds returned by Studio for these presets already include entity scale.
Only the shaft/trunk origin is sampled, never the centre of the canopy or arm.
"""
from collections import Counter
import csv
import gzip
import json
import math

import numpy as np

from geometry import xyz
from navigation import QA, active_list, collect, deck, intersections
from studio_v2 import read


KINDS = {146: 'palm', 86: 'winter tree', 148: 'hedge', 3: 'shrub', 88: 'lamp'}


def _static_soil(live):
    # Half the tree wells were combined into non-colliding meshes. The archived
    # source is valid only for the same instance, mesh and world transform.
    old = {e['id']: e for e in read('RS35Static_post')}
    base = {e['id']: e for e in read('baseline')}
    sources = read('RS35Static_sources')
    for e in live:
        if not e['name'].startswith('RS35Static St') or not e.get('visible', True):
            continue
        prev = old.get(e['id'], {})
        if any(e.get(k) != prev.get(k) for k in ('mesh', 'position', 'rotation', 'scale')):
            continue
        for src in sources[e['name'].split()[-1]]:
            if src in base and base[src]['name'].startswith('Tree well soil'):
                yield base[src]


def _supports(live, points):
    with gzip.open(QA/'MoiNoiDuongVaVia/hinh-hoc-kiem-chung.json.gz') as f:
        archive = json.load(f)['surfaces']
    boxes, visual, _, planes, _, missing = collect(live, archive)
    soil = list(_static_soil(live))
    visual += collect(soil, {})[1]
    poles = [(i, name, k, c, half) for i, name, k, c, _, half in boxes
             if (name.startswith('RS29 AvenueKit_') or name.endswith(' RD_EastLamp'))
             and np.allclose(half, [.1175, 2.45, .1175], atol=1e-5)]
    points = np.asarray(points + [c[[0, 2]].tolist() for _, _, _, c, _ in poles])
    top = deck(points, planes)
    labels = ['profiled mesh'] * len(points)
    # Positive list prevents accidentally mounting trunks on decorative boxes,
    # bumpers, street furniture, or the lamp foot itself after a later rebuild.
    floors = ('Outer district streets', 'Outer foundation', 'District Foundation',
              'RS District subgrade', 'North park tree lawn', 'Development block',
              'Inner city lot', 'Planted court', 'Tree well soil', 'Planter curb',
              'Street tree bed', 'Collector sidewalk', 'Block sidewalk', 'RS35Static St',
              'Tower arrival court', 'Rescue campus foundation', 'Triage ',
              'West employment block', 'East employment block', 'Northern city block')
    for _, name, _, ix, under, low, high, _ in intersections(points, boxes + visual):
        if not name.startswith(floors):
            continue
        ok = under & (high <= .65) & (low <= .42) & (high > top[ix])
        top[ix[ok]] = high[ok]
        for j in ix[ok]:
            labels[j] = name
    if not np.isfinite(top).all():
        raise ValueError('No verified support at ' + str(points[~np.isfinite(top)].tolist()))
    return top, labels, poles, len(soil), len(missing)


def plan(scene, bounds):
    live = list(active_list(scene))
    renderers = {e['parentId']: e for e in live if e.get('visible', True) and
                 e['name'] in ('Coconut canopy and trunk', 'Broadleaf hedge foliage')}
    plants = [e for e in live if e.get('itemId') in KINDS and
              (e.get('visible', True) or e['id'] in renderers)]
    top, labels, poles, count, missing = _supports(live, [xyz(e)[::2] for e in plants])
    with (QA/'CotDenVaCay/kiem-tra-141-vi-tri.csv').open(encoding='utf-8-sig') as f:
        wells = {r['id']: r for r in csv.DictReader(f) if r['bed'] == 'new'}
    changes, samples, baked = {}, [], []
    for j, e in enumerate(plants):
        key, item = e['id'], e['itemId']
        x, y, z = xyz(e)
        child = renderers.get(key, {})
        bound_id = child.get('id', key)
        b = bounds[bound_id]
        bottom = b['center']['y'] - b['extents']['y']
        if child:
            # Bounds are local to the parent. 146 and 148 have a hidden
            # preset renderer and a separate visible mesh under the preset.
            if any(abs(e['rotation'][axis]) > .0001 for axis in 'xz'):
                raise ValueError('Foot sampling requires an upright parent ' + key)
            bottom = (child['position']['y'] + bottom) * e['scale']['y']
        floor = float(top[j])
        gap = y + bottom - floor
        new_y = y
        if item == 146 and gap > .001:
            # Root into the deck even when a thin, non-physical soil cover
            # (RS27 / RS29) visually hides part of the gap.
            new_y = floor - bottom - .015
        elif item == 88 and abs(gap) > .004:
            new_y = floor - bottom - .002
        elif item not in (88, 146) and gap > -.012:
            # Preserve the existing buried root segment of winter trees and
            # hedges. The lowest leaf/root is not their visible trunk collar.
            new_y = floor - bottom - .035
        new_y = round(new_y, 5)
        if abs(new_y - y) > .0001:
            if abs(new_y-y) > .18:
                raise ValueError(f'Unexpected vertical correction at {key}: {new_y-y}')
            changes[key] = dict(position=dict(x=x, y=new_y, z=z))
        w = wells.get(key)
        ring_offset = round(math.hypot(x-float(w['x']), z-float(w['z'])), 5) if w else None
        ring = ring_offset is not None and ring_offset <= .4
        if ring:
            context = 'RS27 deck below trim'
        elif e['name'].startswith('RS29 Street palm'):
            context = 'RS29 deck below trim'
        elif labels[j].startswith('Tree well soil'):
            context = 'tree well soil'
        else:
            context = 'deck or lawn'
        samples.append(dict(id=key, kind=KINDS[item], x=x, z=z, y=y, support=labels[j],
                            renderer=child.get('id', key), bounds_id=bound_id,
                            level=round(floor, 5), bottom_offset=round(bottom, 5),
                            rs27_location=ring, historical_well_offset=ring_offset,
                            context=context, proposed_y=new_y,
                            gap_before=round(gap, 5), gap_after=round(new_y + bottom-floor, 5)))
    for j, (i, name, k, c, half) in enumerate(poles, len(plants)):
        # Batched collision proxies may stop above their decorative footing.
        # Never translate the whole mesh to compensate for a single proxy.
        baked.append(dict(id=i, name=name, index=k, x=round(float(c[0]), 5),
                          z=round(float(c[2]), 5), support=labels[j], level=round(float(top[j]), 5),
                          collider_gap=round(float(c[1]-half[1]-top[j]), 5)))
    return changes, dict(
        presets=dict(Counter(s['kind'] for s in samples)),
        proxy_bounds=sum(s['renderer'] != s['bounds_id'] for s in samples),
        corrected=dict(Counter(s['kind'] for s in samples if s['id'] in changes)),
        corrected_by_context=dict(Counter(s['context'] for s in samples if s['id'] in changes)),
        static_soil_recovered=count, rs27_locations=sum(s['rs27_location'] for s in samples),
        unresolved_mesh_colliders_scene=missing, batched_lamps=len(baked),
        batched_lamp_review=[s for s in baked if abs(s['collider_gap']) > .012],
        above_support_before=sum(s['gap_before'] > .001 for s in samples),
        above_support_after=sum(s['gap_after'] > .001 for s in samples),
        max_gap_before=max(s['gap_before'] for s in samples),
        samples=samples, batched=baked)

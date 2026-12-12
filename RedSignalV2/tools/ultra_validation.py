"""Read-only independent screening of Studio exports, no live editor access.

Run python -B tools/ultra_validation.py [snapshot_stem] [--detail] from RedSignalV2.
Signed vertical gaps and plan distances in metres. Plant envelopes are a visual
screen, not collision claims. Detailed output is JSON on stdout only.
"""
import argparse
from collections import Counter
import gzip
import json
import math

import numpy as np

import navigation as nav
import roads
from studio_v2 import D, read
from verify_roads import surface_ok


def _wells(live):
    """Recover only active, spatially unchanged static-batch components."""
    old = {e['id']: e for e in read('RS35Static_post')}
    base = {e['id']: e for e in read('baseline')}
    sources = read('RS35Static_sources')
    result = {}
    for key, e in live.items():
        if not e.get('visible', True):
            continue
        candidates = [e]
        if e['name'].startswith('RS35Static St') and all(
                old.get(key, {}).get(k) == e.get(k) for k in ('mesh','position','rotation','scale')):
            candidates = [base[i] for i in sources[e['name'].split()[-1]] if i in base]
        for q in candidates:
            if q['name'].startswith(('Street tree bed','Tree well soil')):
                pos = nav.v(q['position'])
                kind = 'bed' if q['name'].startswith('Street') else 'soil'
                assert np.allclose(nav.v(q['rotation']), 0)
                result.setdefault(tuple(pos[[0,2]]), {})[kind] = (pos, nav.v(q['scale'])/2, key)
    return result


def _plants(live, boxes):
    bounds = read('ultra_bounds')
    replacements = {e['parentId']: e for e in live.values() if e.get('visible', True)
                    and e['name'] in ('Coconut canopy and trunk','Broadleaf hedge foliage')}
    kinds = {146:'palm', 86:'tree', 88:'lamp', 148:'hedge', 3:'shrub'}
    for key, e in live.items():
        if e.get('itemId') not in kinds:
            continue
        p = nav.v(e['position'])
        r = nav.rotation(e['rotation'])
        child = replacements.get(key)
        if child:
            assert np.allclose(nav.v(child['position']),0) and np.allclose(nav.v(child['rotation']),0)
        b = bounds[child['id'] if child else key]
        scale = nav.v(e['scale']) if child else np.ones(3)
        q, h = nav.v(b['center'])*scale, nav.v(b['extents'])*scale
        yield key, kinds[e['itemId']], p, float(p[1]+q[1]-h[1]), (p+r@q, r, h)
    for key, name, index, c, r, h in boxes:
        if (name.startswith('RS29 AvenueKit_') or name.endswith(' RD_EastLamp')) and np.allclose(
                h, [.1175,2.45,.1175], atol=1e-5):
            yield f'{key}#{index}', 'combined lamp', c, float(c[1]-h[1]), (c,r,h)


def _root_qa(plants, wells, planes, boxes):
    # Independent multi-point floor test. Do not let the tested beds/soil,
    # attached street furniture or vehicles support their own sample points.
    floors = [b for b in boxes if not b[1].startswith(
        ('Tree well soil','Street tree bed','RS29 AvenueKit_','RS46Traffic','RS46Street'))]
    points, tests = [], []
    for key,kind,p,bottom,_ in plants:
        if kind not in ('palm','tree','lamp','combined lamp'):
            continue
        x,z = p[[0,2]]
        bed = wells.get((x,z))
        half, underside, seam = .21, bottom, None
        if bed:
            c, h, _ = bed['bed']
            soil, sh, _ = bed['soil']
            half = min(h[0], h[2]) - .01
            underside = c[1] - h[1]
            seam = round(float(soil[1]-sh[1]-(c[1]+h[1])), 5)
        steps = np.linspace(-half, half, 11 if bed else 3)
        start = len(points)
        points.extend((x+u,z+v) for u in steps for v in steps)
        tests.append((key,kind,bed,bottom,underside,seam,slice(start,len(points))))
    pts = np.asarray(points)
    heights = nav.deck(pts,planes)
    for _,_,_,idx,under,lo,hi,_ in nav.intersections(pts,floors):
        ok = under & (hi<.45) & (lo<.35)
        heights[idx[ok]] = np.maximum(heights[idx[ok]],hi[ok])
    if not np.isfinite(heights).all():
        raise ValueError(f'Unresolved ground: {pts[~np.isfinite(heights)].tolist()}')
    results = []
    for key,kind,bed,bottom,under,seam,sl in tests:
        grid = heights[sl]
        center = grid[len(grid)//2]
        if bed:
            soil, sh, _ = bed['soil']
            center = soil[1]+sh[1]
        results.append(dict(id=key, kind=kind, soil_seam=seam,
                            gap_at_center=round(float(bottom-center),5),
                            max_gap_below_base=round(float(under-grid.min()),5),
                            samples=len(grid)))
    return results


def _clip_depth(c, r, h, origin, direction):
    """Clip a box projection to the actual landing rectangle in road axes."""
    u,v = direction
    center = c-origin
    bound = abs(r)@h
    if (abs(u@center) >= 1.4+abs(u)@bound or abs(v@center-1.2) >= 1.2+abs(v)@bound):
        return None
    if abs(r[1,1]) < .99999:
        # Conservative projected envelope for inclined boxes.
        r,h = np.eye(3),bound
    polygon = []
    for a,b in ((1,1),(-1,1),(-1,-1),(1,-1)):
        q = center + a*h[0]*r[:,0]+b*h[2]*r[:,2]
        polygon.append(np.array([u@q,v@q]))
    for axis,sign,edge in ((0,1,-1.4),(0,-1,1.4),(1,1,0),(1,-1,2.4)):
        if not polygon:
            return None
        out = []
        prev = polygon[-1]
        for p in polygon:
            inside = (p[axis]-edge)*sign >= 0
            if inside != ((prev[axis]-edge)*sign >= 0):
                out.append(prev + (p-prev)*((edge-prev[axis])/(p[axis]-prev[axis])))
            if inside:
                out.append(p)
            prev = p
        polygon = out
    return round(float(min(q[1] for q in polygon)),4) if polygon else None


def _check_ends(ends, sources, plants, boxes):
    obstructions = [(i,n,k,c,r,h) for i,n,k,c,r,h in boxes
                    if c[1]+abs(r[1])@h > .33 and c[1]-abs(r[1])@h < 2.]
    for end in ends:
        road = sources[end['route']]
        x,z = end['x'],end['z']
        origin = np.array([x,0,z])
        ax = road.xz(1,0)
        az = road.xz(0,end['side'])
        axes = np.array([[ax[0],0,ax[1]],[az[0],0,az[1]]])
        nearby, centered, foliage, solid = [], [], [], []
        for key,kind,p,_,shape in plants:
            u,v = axes@(p-origin)
            d = math.hypot(max(0,abs(u)-1.4),max(0,abs(v-1.2)-1.2))
            if d == 0:
                centered.append(key)
            if kind in ('hedge','shrub'):
                approach = _clip_depth(*shape, origin, axes)
                if approach is not None:
                    foliage.append(dict(id=key, depth=approach))
            else:
                nearby.append((round(d,4),key,kind))
        for i,n,k,c,r,h in obstructions:
            approach = _clip_depth(c,r,h,origin,axes)
            if approach is not None:
                solid.append(dict(id=i,index=k,name=n,depth=approach))
        yield dict(end=end['end'], route=end['route'], x=x, z=z, centered=centered,
                   closest=min(nearby), foliage=foliage, solid=solid)


def validate(scene):
    live = {v['id']:v for v in nav.active_list(scene)}
    with gzip.open(nav.QA/'MoiNoiDuongVaVia/hinh-hoc-kiem-chung.json.gz') as f:
        archive = json.load(f)
    match = {i:e for i,e in archive['surfaces'].items() if surface_ok(e,live.get(i))}
    physical,visual,_,planes,_,unknown = nav.collect(live.values(),match)
    sources = roads.load_roads(nav.QA,archive)
    ends = list(roads.inspect_ends(roads.rows(nav.QA/'CanLeVaLoiBo/140-dau-vach.csv'),sources,[]))
    if len({row['end'] for row in ends}) != 140:
        raise ValueError('Recheck crossing inventory')
    plants = list(_plants(live,physical))
    wells = _wells(live)
    roots = _root_qa(plants,wells,planes,physical+visual)
    checks = list(_check_ends(ends,sources,plants,physical))
    props = [r for r in roots if r['kind'] != 'combined lamp']
    bases = [r for r in roots if r['soil_seam'] is not None]
    poles = [r for r in roots if r['kind']=='combined lamp']
    if len(bases) != len(wells) or len(wells) != 18:
        raise ValueError('Recheck root-to-well assignment for the 18 rectangular planters')
    summary = dict(
        endpoints=len(checks), kinds=dict(Counter(t[1] for t in plants)),
        compared_centers=len(checks)*len(plants),
        centered={r['end']:r['centered'] for r in checks if r['centered']},
        foliage={r['end']:r['foliage'] for r in checks if r['foliage']},
        near_centers={r['end']:r['closest'] for r in checks if r['closest'][0] < .65},
        setbacks={r['end']:r['solid'] for r in checks if r['solid']},
        min_setback=min((b['depth'] for r in checks for b in r['solid']),default=None),
        below_1_16=[r['end'] for r in checks if any(b['depth']<1.16 for b in r['solid'])],
        unsupported_centers=[r for r in props if r['gap_at_center']>.002],
        root_and_lamp_points=sum(r['samples'] for r in roots),
        lamp_proxies=[r for r in poles if abs(r['gap_at_center'])>.012],
        # A base can be decorative and extend beyond the actual shaft.
        # Collar probes are a visual review list, never a reason to move a batch.
        lamp_collar_review=[r for r in poles if r['max_gap_below_base']>.012],
        old_wells=len(wells), matched_old_wells=len(bases),
        old_well_points=sum(r['samples'] for r in bases),
        old_well_max_gap=max(r['max_gap_below_base'] for r in bases),
        old_well_seams=dict(Counter(r['soil_seam'] for r in bases)),
        old_well_edge_review=[r for r in bases if r['max_gap_below_base']>.002],
        unresolved_mesh_colliders=len(unknown))
    return dict(summary=summary, approaches=checks, roots=roots)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', nargs='?', help='Studio snapshot stem, default latest ultra/RS46 export')
    parser.add_argument('--detail', action='store_true')
    args = parser.parse_args()
    if not args.snapshot:
        candidates = list(D.glob('ultra_*_done.json')) + list(D.glob('RS46*_checked.json'))
        args.snapshot = max(candidates, key=lambda p:p.stat().st_mtime_ns).stem
    report = validate(read(args.snapshot))
    report['summary']['snapshot'] = args.snapshot
    print(json.dumps(report if args.detail else report['summary'],allow_nan=False,indent=2))

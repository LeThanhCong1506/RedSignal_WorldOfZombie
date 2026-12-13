"""Measure paved edges on a Studio export. No direct editor I/O.

Only close short rectangular slots bounded by a road or alley and a sidewalk.
Exclude other floor boxes, sloped footprints, unavailable mesh profiles and
tree lawns. An unresolved mesh's envelope is a veto, never proof of support.
"""
import gzip
import json

import numpy as np

import navigation as nav
import roads
import verify_roads as verify
from studio_v2 import read

ROAD, WALK, VETO = 1, 2, 4
WALK_NAMES = ('pavement', 'sidewalk', 'commercial frontage', 'curb to avenue')
ROAD_NAMES = ('service lane', 'ambulance access drive', 'market connection street',
              'receiving alley', ' rd_v12')


def _kind(i, name, road_ids):
    name = name.lower()
    if i in road_ids or any(s in name for s in ROAD_NAMES):
        return ROAD
    if any(s in name for s in WALK_NAMES):
        return WALK
    return VETO


def _rect(c, h):
    x, _, z = c
    w, _, d = h
    return [[x-w,z-d], [x-w,z+d], [x+w,z+d], [x+w,z-d]]


def _inventory(scene):
    live = {e['id']: e for e in nav.active_list(scene)}
    with gzip.open(nav.QA/'MoiNoiDuongVaVia/hinh-hoc-kiem-chung.json.gz') as stream:
        archive = json.load(stream)
    road_ids = {i for r in roads.load_roads(nav.QA, archive).values() for i in r.mesh.split()}
    matched = {i:e for i,e in archive['surfaces'].items() if verify.surface_ok(e, live.get(i))}
    if 'N5iZlv9R' in live and 'N5iZlv9R' not in matched:
        from all57_collision import joint_profile
        matched.update(joint_profile(scene))
    boxes, visual, _, _, _, unknown = nav.collect(live.values(), matched)
    parts = []
    for i, rec in matched.items():
        for poly, plane in rec['topPlanes']:
            parts.append((_kind(i, live[i]['name'], road_ids), i, poly, plane))
    for i, name, j, center, axes, half in boxes + [b for b in visual if not live[b[0]].get('collidable')]:
        extent = abs(axes) @ half
        top = center[1] + extent[1]
        if top < .025 or center[1]-extent[1] > .24:
            continue
        kind = _kind(i, name, road_ids)
        if top > .24 or np.max(abs(axes-np.rint(axes))) > 1e-6:
            kind = VETO
        parts.append((kind, i, _rect(center,extent), (0.,0.,top)))

    historic = {e['id']:e for e in read('curb_snapshot')}
    bounds = read('curb_bounds')
    for mesh in unknown:
        i = mesh['id']
        e = live[i]
        if i not in bounds or not verify.same_shape(e, historic.get(i, {})):
            raise ValueError('Refresh Studio bounds for '+e['name'])
        r = nav.rotation(e['rotation'])
        c = nav.v(e['position']) + r @ nav.v(bounds[i]['center'])
        h = abs(r) @ nav.v(bounds[i]['extents'])
        parts.append((VETO, i, _rect(c,h), (0.,0.,.24)))
    return live, parts, len(unknown)


def _grid(parts):
    # Compress by measured contour coordinates instead of a fixed-size pixel grid.
    edges = [np.unique([round(q[k],4) for _,_,poly,_ in parts for q in poly]) for k in (0,1)]
    centers = [(s[1:]+s[:-1])/2 for s in edges]
    mask = np.zeros([len(s) for s in centers], np.uint8)
    level = np.zeros_like(mask, dtype=float)
    who = np.zeros_like(mask, dtype=int)
    for idx,(kind,_,poly,plane) in enumerate(parts):
        x,z = np.asarray(poly).T.round(4)
        k,l = edges[0].searchsorted([x.min(),x.max()])
        u,v = edges[1].searchsorted([z.min(),z.max()])
        if k == l or u == v:
            continue
        xx,zz = np.meshgrid(centers[0][k:l],centers[1][u:v],indexing='ij')
        h = nav.deck(np.stack((xx.ravel(),zz.ravel()),1),[(poly,plane)]).reshape(xx.shape)
        # Even partially covered cells in a diagonal ramp envelope are out of scope.
        if np.any((np.diff(x,append=x[0])!=0) & (np.diff(z,append=z[0])!=0)):
            mask[k:l,u:v] |= VETO
        mask[k:l,u:v][np.isfinite(h)] |= kind
        surface = level[k:l,u:v]
        who[k:l,u:v][h>surface] = idx
        np.maximum(surface, h, out=surface)
    return edges, mask, who, level


def _slots(parts, edges, mask, who, level):
    # Reserve cells on the first sweep so L corners can never be double-filled.
    used = np.zeros_like(mask, bool)
    for axis in (0,1):
        m,w,y,busy = (q.T if axis else q for q in (mask,who,level,used))
        cuts, spans = edges[axis], edges[1-axis]
        starts = np.where(((m[:-1,:]&3)!=0) & (m[1:,:]==0))
        for i,j in zip(*starts):
            l = i+2
            while l<len(m) and not m[l,j]:
                l += 1
            if l == len(m) or busy[i+1:l,j].any():
                continue
            if m[i,j] not in (ROAD,WALK) or m[l,j] not in (ROAD,WALK):
                continue
            if WALK not in (m[i,j],m[l,j]):
                continue
            width = cuts[l]-cuts[i+1]
            h = max(y[i,j],y[l,j])
            if not .04 <= width <= .501 or not .13 <= h <= .215:
                continue
            busy[i+1:l,j] = True
            pair = [parts[w[t,j]][1] for t in (i,l)]
            yield axis,cuts[i+1],cuts[l],spans[j],spans[j+1],pair,round(float(h),3)


def repairs(scene):
    live,parts,unknown = _inventory(scene)
    edges,mask,who,level = _grid(parts)
    slots = []
    for axis,lo,hi,start,end,pair,h in _slots(parts,edges,mask,who,level):
        if (slots and slots[-1][:3] == [axis,lo,hi] and slots[-1][4] == start
                and abs(slots[-1][6]-h) < .012):
            slots[-1][4] = end
            continue
        slots.append([axis,lo,hi,start,end,pair,h])
    out = []
    for axis,lo,hi,start,end,pair,h in slots:
        if not .055 <= end-start <= 4.2:
            continue
        x0,x1,z0,z1 = (start,end,lo,hi) if axis else (lo,hi,start,end)
        out.append(dict(xz_m=[float(x0),float(x1),float(z0),float(z1)], top_m=h,
                        neighbors=[live[i]['name'] for i in pair],
                        area_m2=round(float((x1-x0)*(z1-z0)),6)))
    return out, dict(mesh_envelopes_excluded=unknown, contour_cells=int(mask.size),
                     profiled_shapes=len(parts), cells_with_road=int(np.count_nonzero(mask&ROAD)),
                     cells_with_pavement=int(np.count_nonzero(mask&WALK)))


def audit(scene):
    slots, info = repairs(scene)
    stats, _, _, _ = verify.verify(scene, read('baseline'), nav.QA)
    return dict(**info, lanes=stats, open_slots=slots, count=len(slots),
                area_m2=round(sum(r['area_m2'] for r in slots),5))


def build(m, scene):
    slots, _ = repairs(scene)
    for slot in slots:
        x0,x1,z0,z1 = slot['xz_m']
        x,z = (x0+x1)*.5,(z0+z1)*.5
        h = slot['top_m']
        # Partition at the service alley to keep the four collider batches balanced.
        group = ('W' if x < -27 else 'E') + ('S' if z<0 else 'N')
        m.group('Edge'+group, (-90 if x < -27 else 90, 0, -90 if z<0 else 90))
        # Register top of cap flush to its higher sidewalk. Base overlaps only subgrade.
        p = (x,(h-.014)/2,z)
        size = (x1-x0,h+.014,z1-z0)
        m.box(p,size,'concrete')
        m.collision(p,size)
    return slots

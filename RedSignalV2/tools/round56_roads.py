"""Read-only road regression from MCP exports and historical QA measurements.

Run with python -B RedSignalV2/tools/round56_roads.py district56_before --detail.
Use --base district56_before for the post-edit scan. Reports go to stdout.
No editor access, scene writes, or image-derived collision assumptions.
"""
import argparse
import gzip
import json
from pathlib import Path

import numpy as np

import navigation as nav
import roads
import ultra_edges
import ultra_lines
import ultra_validation
import verify_roads
from geometry import Model
from studio_v2 import D, read


def load(source):
    if isinstance(source, list):
        return source
    path = Path(source)
    if path.is_file():
        return json.loads(path.read_text(encoding='utf-8-sig'))
    return read(path.stem)


def lane_probes(scene, live, baseline, routes, physical):
    legacy, segments, ends, _ = verify_roads.verify(scene, baseline, nav.QA)
    # RS49 moved the south end and rebuilt M33 as two 3 m lanes. Do not let a
    # newly shrunken collider set its own passing grade. Verify the planned
    # footprint directly, including the 26.55 m extension missing from the CSV.
    faults = [dict(segment=s['segment'], route=s['routes'], n=s['unsupported'],
                   first=s['first_gap']) for s in segments if s['unsupported']]
    leg = next(s for s in segments if s['routes'] == 'M33')
    assert len(segments) == 234 and len(routes) == 85 and len(ends) == 140
    assert routes['M33'].mesh == 'Rc7Zcdfg'
    points = np.array([(x,z) for x in np.linspace(-47.45,-42.55,5)
                       for z in np.linspace(-128.75,-81,121)])
    body = [b for b in physical if b[0]=='Rc7Zcdfg' and live[b[0]].get('visible')]
    ok = np.zeros(len(points), dtype=bool)
    for _,_,_,ix,on,_,hi,_ in nav.intersections(points, body):
        ok[ix[on & np.isclose(hi,.107,atol=.002)]] = True
    leg.update(samples=len(points), unsupported=int((~ok).sum()),
               first_gap=[] if ok.all() else list(points[~ok][0]), start_m=-128.75)
    table = {}
    for key,r in routes.items():
        runs = [s for s in segments if key in s['routes'].split()]
        table[key] = dict(segments=[s['segment'] for s in runs],
                          unsupported=sum(s['unsupported'] for s in runs),
                          ends=[e['end'] for e in ends if e['route']==key],
                          axis=r.axis, center=r.center,
                          width_basis=6. if key=='M33' else 5.03 if key=='M04' else r.width)
    # Some routes share a strip. Count probes once per surveyed section.
    return dict(historic=legacy, historic_gaps=faults, routes=table,
                unlisted=[k for k,v in table.items() if not v['segments']],
                samples=sum(s['samples'] for s in segments),
                unsupported=sum(s['unsupported'] for s in segments),
                sections=segments, crossing_ends=ends)


def overlaps(live, routes, sections, match, physical):
    """Distinguish supported asphalt from asphalt hidden by a second floor.

    Keep the stair landing and the raised RS49 sidewalks in the output but
    flag them separately as intentional geometry, not newly found defects.
    """
    probes = []
    section_at = []
    for rec in sections:
        sources = [routes[k] for k in rec['routes'].split()]
        width = max(5.03 if r.key=='M04' else 6. if r.key=='M33' else r.width for r in sources)
        r = sources[0]
        stations = np.linspace(rec['start_m'],rec['end_m'],rec['samples']//5)
        for offset in np.linspace(-width/2+.55,width/2-.55,5):
            probes.extend(r.xz(t,r.center+offset) for t in stations)
        section_at.extend([rec['routes']]*rec['samples'])
    assert len(probes)==len(section_at)
    points = np.array(probes)
    owners = {key for r in routes.values() for key in r.mesh.split()}
    owners.update(i for i,e in live.items() if e['name'].endswith(' RD_V12'))
    planes = [p for i,r in match.items() if i in owners for p in r['topPlanes']]
    heights = nav.deck(points,planes)
    for _,_,_,idx,on,_,top,_ in nav.intersections(points,[v for v in physical if v[0] in owners]):
        heights[idx[on]] = np.maximum(heights[idx[on]],top[on])
    # Exclude a shared edge (e.g. the last sample of M06 touching the first
    # face of M33's sidewalk). Inset each horizontal footprint by 1 mm.
    candidates = []
    for i,name,j,c,axes,half in physical:
        if i in owners or not live[i].get('visible',True) or c[1]-abs(axes[1])@half>=.40:
            continue
        candidates.append((i,name,j,c,axes,np.maximum(half-[.001,0,.001],0)))
    result=[]
    for i,name,j,idx,on,_,top,_ in nav.intersections(points,candidates):
        hit = on & (top-heights[idx]>.02) & (top<.40) & np.isfinite(heights[idx])
        where = idx[hit]
        if not len(where):
            continue
        names = sorted({section_at[k] for k in where})
        planned = ((i=='aVYooZJ8' and j in (0,1) and names==['M04']) or
                   (i=='kWMfHgyJ' and j==10 and names==['M04']) or
                   (i=='BFk6PTuU' and names==['M35']))
        pts = points[where]
        result.append(dict(id=i, name=name, index=j, routes=names, planned=planned,
                           samples=len(where), low_xz=pts.min(axis=0).round(4).tolist(),
                           high_xz=pts.max(axis=0).round(4).tolist(),
                           rise_m=round(float(np.max(top[hit]-heights[where])),5)))
    return result


def paint_sources(live):
    """Check IDs, placement, visibility and material of the known paint groups."""
    keys = {'RS46Street': ('Paint01','Paint02','Paint20','Paint21','Paint22'),
            'RS47Paint': ('Paint11','Paint12'),
            'RS48Access': ('Paint01','Paint11','Paint20','Paint21'),
            'RS49Junction': ('A49Paint00','A49Move02','A49CrossingRise'),
            'RS49Returns': ('A49Paint10','A49Campus')}
    by_name = {e['name']:e for e in live.values()}
    # Later revisions preserved entity names, but changed the submesh references.
    replacements = {'A49Move02':read('RS51Arcade_lib')['meshes']['Market51'],
                    'A49Campus':read('RS50Garden_lib')['meshes']['Court50']}
    result = {}
    for pack, groups in keys.items():
        lib = read(pack+'_lib')
        catalog = {q['name']:q for q in read(pack)}
        for g in groups:
            label = pack+' '+g
            e = by_name.get(label)
            result[label] = bool(e and e.get('visible') and
                e.get('mesh')==replacements.get(g,lib['meshes'][g]) and
                e.get('materials')==[lib['material']] and
                np.allclose(nav.v(e['position']),nav.v(catalog[g]['pos'])) and
                np.allclose(nav.v(e['rotation']),0) and np.allclose(nav.v(e['scale']),1))
    return result


def painting(scene, live, planes, physical):
    # Replay the authored clips for paint, never read a serialized FBX.
    # The RS49 T replaces the old V17 and M35. Check its three zebra bands
    # independently against actual road heights and the RS49 bindings.
    m = Model()
    stats = ultra_lines.build(m, scene, skip=('V17','M35'))
    bindings = paint_sources(live)
    strokes = []
    targets = []
    for name,faces in m.faces.items():
        origin = nav.v(m.groups[name]['pos'])
        for pts,color,_ in faces:
            if color not in ('white','yellow'):
                continue
            pts = pts+origin
            mid = pts.mean(axis=0)
            # Inset corners avoid labeling a point on a common edge as covered.
            targets.extend([mid,*list(pts*.97+mid*.03)])
            strokes.extend([name+' '+color]*(len(pts)+1))
    for j in range(8):
        for z in (-104.5,-118.45):
            for dz in (-1.15,0.,1.15):
                targets.append([-45+(j-3.5)*.7,.119,z+dz])
                strokes.append('M33 zebra')
        z = -136+(j-3.5)*.7
        for x in (-41.68,-40.53,-39.38):
            # The datum switches from V17 to M35 on the measured short ramp.
            targets.append([x,np.clip(.062+.14*(z+134.607142857),.062,.112)+.012,z])
            strokes.append('V17 zebra')
    pts = np.array(targets)
    xz, y = pts[:,[0,2]], pts[:,1]
    deck = nav.deck(xz, planes)
    covered_by = {}
    for i,name,j,idx,on,_,hi,_ in nav.intersections(xz,physical):
        ok = on & (hi<=.26)
        deck[idx[ok]] = np.maximum(deck[idx[ok]],hi[ok])
        cover = idx[ok & (hi>=y[idx]-.001)]
        if len(cover):
            first = int(cover[0])
            covered_by[i+'#'+str(j)] = dict(name=name, samples=len(cover),
                first=pts[first].round(4).tolist(), stroke=strokes[first])
    buried = np.flatnonzero(deck>=y-.001)
    high = np.flatnonzero(deck<y-.025)
    legacy = [dict(id=e['id'], name=e['name'], x=e['position']['x'],
                   y_top=e['position']['y']+e['scale']['y']/2, z=e['position']['z'],
                   collider=e.get('collidable',False)) for e in live.values()
              if e['name'].startswith('Southern lane dash') and e.get('visible')]
    return dict(bindings=bindings, altered=[k for k,v in bindings.items() if not v],
                clipped_crossings=len(stats['crossings']), special_crossings=3,
                incomplete=[row for row in stats['crossings'] if abs(row[2]-1)>.001],
                probes=len(pts), covered=len(buried), pooled_candidates=covered_by,
                elevated=len(high), elevated_xyz=pts[high][:30].round(4).tolist(),
                legacy_dash_boxes=legacy, samples_with_cover=pts[buried][:50].round(4).tolist())


def station_return(live):
    """Independent checks on the V27 top layer. Keep the buried marks in raw QA."""
    gate = next((e for e in live.values() if e['name'].endswith(' Gate56East')),None)
    if not gate:
        return {'present':False}
    import round56_gate
    model = Model()
    round56_gate.build(model,list(live.values()))
    group = model.groups['Gate56East']
    origin = nav.v(group['pos'])
    lift = []
    paint = []
    for vs,key,_ in model.faces['Gate56East']:
        p = vs+origin
        surface = (p[:,[0,2]].tolist(), (0.,0.,float(p[:,1].mean())))
        if key=='slip' and p[:,0].min()>167.8:
            slope, intercept = np.polyfit(p[:,0],p[:,1],1)
            lift.append((surface[0],(float(slope),0.,float(intercept))))
        if key in ('white','yellow') and np.ptp(p[:,1])<.0001 and p[:,0].max()<167.45:
            paint.append(surface)
    probes = np.array([(x,z) for x in np.linspace(167.9,168.68,40)
                       for z in np.linspace(11.025,16.975,21)])
    y = nav.deck(probes,lift)
    intended = np.interp(probes[:,0],[167.90,168.68],[.1245,.062])
    marks = np.array([(x,z) for x in np.linspace(164.4,166.36,21)
                      for z in (11.304,14,16.696)])
    ink = nav.deck(marks,paint)
    code = gate['name'].split()[0]+'_lib'
    bound = None
    if (D/(code+'.json')).exists():
        lib = read(code)
        bound = bool(gate.get('visible',True) and
                     gate.get('mesh')==lib['meshes']['Gate56East'] and
                     gate.get('materials')==[lib['material']] and
                     np.allclose(nav.v(gate['position']),origin) and
                     np.allclose(nav.v(gate['scale']),1) and
                     np.allclose(nav.v(gate['rotation']),0))
    return dict(present=True,binding_ok=bound,apron_paint_samples=len(ink),
                missing_paint=int(np.sum(~np.isclose(ink,.1335,atol=.001))),
                transition_samples=len(y),
                transition_errors=int(np.sum(~np.isclose(y,intended,atol=.001))))


def vegetation(scene, live, routes, physical):
    result = ultra_validation.validate(scene)
    summary = result['summary']
    centers = {}
    hits = []
    for key,kind,p,base,_ in ultra_validation._plants(live,physical):
        if kind in ('hedge','shrub'):
            continue
        x,z = p[[0,2]]
        centers[key] = [round(float(x),4),round(float(z),4)]
        for k,r in routes.items():
            station,across = r.xz(x,z)
            start = -128.75 if k=='M33' else r.start
            width = 6. if k=='M33' else r.width
            if start+.5<station<r.end-.5 and abs(across-r.center)<width/2-.08:
                hits.append(dict(id=key,kind=kind,x=x,z=z,route=k))
    summary['center_in_lane'] = hits
    for rec in result['roots']:
        rec['xz'] = centers[rec['id']]
    return result


def audit(scene, base='side_reopen'):
    scene, base = load(scene), load(base)
    live = {e['id']:e for e in nav.active_list(scene)}
    old = {e['id']:e for e in base}
    cur = {e['id']:e for e in scene}
    with gzip.open(nav.QA/'MoiNoiDuongVaVia/hinh-hoc-kiem-chung.json.gz') as f:
        archive = json.load(f)
    routes = roads.load_roads(nav.QA,archive)
    match = {i:e for i,e in archive['surfaces'].items() if verify_roads.surface_ok(e,live.get(i))}
    physical,_,_,planes,_,unknown = nav.collect(live.values(),match)
    lanes = lane_probes(scene,live,base,routes,physical)
    covers = overlaps(live,routes,lanes['sections'],match,physical)
    slots, edge_stats = ultra_edges.repairs(scene)
    paint = painting(scene,live,planes,physical)
    gate = station_return(live)
    green = vegetation(scene,live,routes,physical)
    summary = dict(routes=len(routes), sections=len(lanes['sections']),
                   route_samples=lanes['samples'], unsupported=lanes['unsupported'],
                   matched_surfaces=len(match), unprofiled_mesh_colliders=len(unknown),
                   crossing_samples=lanes['historic']['crossing_samples'],
                   unsupported_crossing=lanes['historic']['unsupported_crossing'],
                   ends=len(lanes['crossing_ends']), short_slots=len(slots),
                   clipped_crossings=paint['clipped_crossings'], special_crossings=3,
                   paint_samples=paint['probes'], paint_review=paint['covered']+paint['elevated'],
                   gate=gate,
                   raised_over_road=[r['id'] for r in covers if not r['planned']],
                   old_lane_dashes=len(paint['legacy_dash_boxes']),
                   changed_bindings=paint['altered'], roots=len(green['roots']),
                   root_samples=green['summary']['root_and_lamp_points'],
                   center_in_lane=green['summary']['center_in_lane'],
                   approach_obstructions=green['summary']['below_1_16'],
                   crowns_at_ends=green['summary']['foliage'])
    delta = dict(added=sorted(cur.keys()-old.keys()),removed=sorted(old.keys()-cur.keys()),
                 modified=sorted(i for i in cur.keys()&old.keys() if cur[i]!=old[i]))
    return dict(summary=summary,delta=delta, lanes=lanes, slots=slots,edge_inventory=edge_stats,
                raised_over_road=covers,
                paint=paint,trees_lamps=green,notes=[
                'M33 rebuilt in RS49. Use the 6 m design from Z -128.75 to -81; report original 8.2 m test separately.',
                'The separate cover test flags visible box tops below 40 cm and above the road by more than 2 cm.',
                'M35 raised pavements and M04 stair landing are intentional. Other overlaps require visual review.',
                'Short slots only cover 4–50 cm gaps 5.5 cm–4.2 m long. Unprofiled meshes are exclusion zones.',
                'Stripe faces reconstructed from generators plus samples of three RS49 crossings. Confirm occlusion visually.',
                'Root tests use recorded mesh envelopes and box proxies. Buried foundations alone are not visual defects.',
                'Editor geometry only. No inference of client movement, FPS or Cost.'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot',nargs='?',default='district56_before')
    parser.add_argument('--base',default='side_reopen')
    parser.add_argument('--detail',action='store_true')
    args=parser.parse_args()
    result=audit(args.snapshot,args.base)
    data=result if args.detail else dict(summary=result['summary'],delta=result['delta'],
                                        review=result['paint']['pooled_candidates'])
    print(json.dumps(data,ensure_ascii=False,allow_nan=False,default=lambda o:o.item()))

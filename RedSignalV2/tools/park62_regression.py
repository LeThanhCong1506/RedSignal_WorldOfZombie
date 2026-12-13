"""Read-only checks for the parts of the district retained during the D move.

Call audit(scene, before) on two MCP exports. All distances, sweeps and counts
are static geometry checks. The prior fleet and decoration census uses the
original corridor bounds, not the extension through the new park.
"""
from collections import Counter
import json

import all57_budget as budget
import all57_party
import buildings_qa
import extraction59_qa as escape_qa
import navigation as nav
import round56_roads
import route60_cars
import route60_decor
from studio_v2 import D, read


def _unchanged(old, new, prefixes):
    """Check actual bindings, transforms and collisions, including descendants."""
    def select(rows):
        return {e['id']: e for e in rows if e['name'].startswith(prefixes)}
    a, b = select(old), select(new)
    assert a and a.keys() == b.keys(), (prefixes, a.keys() ^ b.keys())
    fields = ('name', 'parentId', 'mesh', 'materials', 'position', 'rotation',
              'scale', 'colliders', 'collidable', 'isTrigger', 'physicalLayer')
    def binding(row,k):
        if k!='colliders':return row.get(k)
        # Studio may write the mesh-only default when reopening a box.
        return [{'isConvexIfMesh':False} | c if c['colliderType']=='Box' else c
                for c in row.get(k,[])]
    changed = [(e['name'], k) for i, e in a.items() for k in fields if binding(e,k) != binding(b[i],k)]
    assert not changed, changed[:10]
    return list(b.values())


def _buildings(scene, old, new):
    retained = _unchanged(old, new, (
        'RS35District A_Dispatch', 'RS35District M_Retail', 'RS35District B_Reception',
        'RS36Finish A_BayLights', 'RS36Finish M_Counter', 'RS36Finish B_Office',
        'RS39Meridian ', 'RS42Inside ', 'RS57Finish Rescue57', 'RS57Finish Market57',
        'RS57Finish Intake57', 'RS57Finish Duty57', 'RS57Finish Egress57',
        'RS59Airbridge Escape59'))
    report = buildings_qa.run(scene)
    # v35 uses C for today's D and B for Meridian. Its six B sight-lines
    # target the former D coordinates, so they cannot verify the new view.
    checks = {k: v for k, v in report['checks'].items()
              if not k.startswith(('C · ', 'Nhóm C_')) and 'target' not in v}
    assert len(checks) >= 24
    failures = {k: v for k, v in checks.items() if not v['ok']}
    assert not failures, failures

    physical, _, presets, planes, *_ = nav.collect(
        nav.active_list(scene), escape_qa.archive()['surfaces'])
    path = escape_qa.escape.walks()[0]
    stairs = {}
    for offset in (0, .22, -.22):
        result = escape_qa.route(escape_qa.project(path, offset), physical, presets, planes)
        assert not any(result[k] for k in ('gap_count', 'step_count', 'blocked')), result
        stairs['Meridian ' + str(offset)] = result
    return dict(retained_bindings=len(retained), checks=len(checks),
                walk_samples=sum(c.get('n', 0) for c in checks.values()),
                excluded_old_tower_checks=len(report['checks']) - len(checks),
                escape=stairs)


def _traffic(scene, old, new):
    # calculate() reconstructs v60 additions from the recipe. Independently
    # require their live meshes and body centres, even if the recipe passes.
    fleet = _unchanged(old, new, ('RS60Fleet ',))
    curbs = _unchanged(old, new, ('RS60Curbs ',))
    assert len(fleet) == len(route60_cars.LAYOUT) and len(curbs) == 4
    cars, report, issues = route60_cars.calculate(scene)
    assert not issues, issues
    assert cars == read('route60_car_placements')
    rows = [c for group in cars for c in group]
    actual = Counter()
    for e in fleet:
        assert e['collidable'] and not e.get('isTrigger')
        assert len(e['colliders']) % 2 == 0
        for box in e['colliders'][::2]:
            assert box.get('enable', True)
            actual[tuple(round(e['position'][k] + box['position'][k], 3) for k in 'xz')] += 1
    assert actual == Counter((c['x'], c['z']) for c in rows)
    assert report['before']['total'] * 5 == report['after']['total'] * 4
    plan = read('route60_decor')
    checks = route60_decor.check(
        [e for e in scene if not e['name'].startswith('RS60Fleet ')], rows, plan)
    for kind, count in plan['counts']['before'].items():
        assert plan['counts']['added'][kind] == int(count * .4 + .5)
    decor = dict(counts=plan['counts'], coverage=plan['coverage'], checks=checks)
    return report, decor


def audit(scene, before):
    """Return JSON-compatible regression results, raising on failed checks."""
    if not __debug__:
        raise RuntimeError('Run without -O to enable the required regression checks')
    scene, before = list(scene), list(before)
    for rows in (before, scene):
        assert len(rows) == len({e['id'] for e in rows}), 'Duplicate entity ID'
    old, new = (list(budget._visible(rows)) for rows in (before, scene))
    buildings = _buildings(scene, old, new)
    fleet, decor = _traffic(scene, old, new)

    roads = round56_roads.audit(scene, before)
    core = roads['summary']
    assert (core['routes'], core['sections'], core['ends']) == (85, 234, 140)
    assert not any(core[k] for k in ('unsupported', 'unsupported_crossing', 'short_slots',
                   'old_lane_dashes', 'changed_bindings', 'center_in_lane', 'approach_obstructions')), core
    assert not roads['paint']['elevated']
    covered = roads['paint']['pooled_candidates']
    assert all(q['name'] in ('Station forecourt', 'RS59Airbridge Cross59')
               for q in covered.values()), covered
    unexpected = [q for q in roads['raised_over_road']
                  if not q['planned'] and q['routes'] not in (['V27'], ['M12'])]
    assert not unexpected, unexpected
    gate = core['gate']
    assert gate['present'] and gate['binding_ok'] and not gate['missing_paint'] and not gate['transition_errors'], gate

    network = nav.audit(scene, nav.QA)
    summary = network['summary']
    assert not any(summary[k] for k in ('unsupported', 'box_contacts', 'preset_contacts')), summary
    assert summary['spawns'] == summary['movement_locked'] == 3
    assert not any(lane['high_steps_xz'] for g in network['routes'].values() for lane in g['lanes'])
    views = {k: bool(v['blockers']) for k, v in network['beacon'].items()}
    assert views == dict(garage=False, market=True, merge=False), views
    trials = all57_party.audit(scene, include_option=False)['routes']
    formations = {k: sum(bool(t['clear']) for t in g['trials'].values()) for k, g in trials.items()}
    assert formations == dict(market=5, street=5), formations
    lengths = {k: g['length_m'] for k, g in trials.items()}

    lib = budget._library()
    a, b = [budget._summary(rows, lib, False) for rows in (old, new)]
    geometry = {k: [a[k], b[k]] for k in ('instance_triangles', 'unique_triangles', 'known_atlases',
                'materials', 'matched_instances', 'unmeasured_instances', 'mesh_instances', 'preset_instances')}
    result = dict(roads=core, old_navigation=summary, old_formations=sum(formations.values()),
                  lengths_m=lengths, formations=formations, beacon_blocked=views, buildings=buildings,
                  fleet=fleet, decor=decor, entities=[len(before), len(scene)],
                  active=[len(list(nav.active_list(x))) for x in (before, scene)],
                  geometry=geometry, triangle_delta=b['instance_triangles'] - a['instance_triangles'],
                  changes=roads['delta'])
    # Active box totals vary with the new structures. Compare only values
    # that should be stable despite the move and the user's earlier deletion.
    result = json.loads(json.dumps(result, allow_nan=False))
    if (D / 'compact61_final_audit.json').exists():
        ref = read('compact61_final_audit')
        comparisons = {
            'roads': all(core[k] == v for k, v in ref['roads'].items()),
            'navigation': all(summary[k] == ref['old_navigation'][k] for k in
                              ('samples', 'spawns', 'movement_locked', 'unsupported', 'box_contacts', 'preset_contacts')),
            'formations': result['old_formations'] == ref['old_formations'],
            'escape': all(v == ref['routes'][k] for k, v in buildings['escape'].items()),
            'fleet': all(result['fleet'][k] == ref['fleet'][k] for k in
                         ('before', 'added', 'after', 'city_after', 'vehicles', 'tire_samples')),
            'decor': all(result['decor'][k] == ref['decor'][k] for k in ('counts', 'coverage'))}
        assert all(comparisons.values()), comparisons
        result['compact61_matches'] = comparisons
    return result

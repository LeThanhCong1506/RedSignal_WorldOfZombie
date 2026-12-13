"""Post-save geometry regression from the exported Studio scene only.

python -B tools/all57_verify.py
python -B tools/all57_verify.py all57_pilot --allow-pending-joint

The default input is all57_release. Matching rays (all57_rays_release)
are optional. A pilot report never replaces the final all57_verified report.
"""
import argparse
import json

import numpy as np
import all57_collision as collision
import all57_joint as curb
import all57_party as party
import all57_signs as posts
import buildings_qa
import navigation as nav
import round56_incidents
import round56_roads
from publish import eq
from studio_v2 import D, read, write


GATE='G2Ma16aQ'
ROAD='jLBWdttl'
FORECOURT='c7jXr0vo'
FINAL='all57_release'
BEFORE='all57_before'
TOL=.00025


def _exists(stem):
    return (D/(stem+'.json')).is_file()


def _native(value):
    if isinstance(value,np.ndarray):
        return value.tolist()
    if isinstance(value,np.generic):
        return value.item()
    raise TypeError(type(value).__name__)


def gate(scene):
    """Check physical V27 plate corners, entire top plane and both supporting slabs.

    The contact from X 167.90 to 168.68 spans Z 11..17. Evaluate the actual
    enabled oriented box. No editor ray, decorative grate or foundation can
    supply a missing part of this test.
    """
    live={e['id']:e for e in nav.active_list(scene)}
    chosen=[live[k] for k in (GATE,ROAD,FORECOURT) if k in live]
    boxes=nav.collect(chosen,{})[0]
    by={(owner,index):(center,axes,half) for owner,_,index,center,axes,half in boxes}
    needed=[(GATE,2),(FORECOURT,0),(ROAD,0)]
    missing=[k for k in needed if k not in by]
    if missing:
        return dict(ok=False,missing=missing,errors=['physical support missing'],samples=0)
    c,r,h=by[GATE,2]
    normal=r[:,1]
    if normal[1]<.90:
        return dict(ok=False,errors=['plate facing away from ground'],samples=0)
    corners=np.array([c+r@np.array([i*h[0],h[1],j*h[2]]) for i in (-1,1) for j in (-1,1)])
    expected=np.array([[x,y,z] for x,y in ((167.9,.1245),(168.68,.062)) for z in (11.,17.)])
    corner_error=float(np.max(abs(corners-expected)))
    x,z=np.meshgrid(np.linspace(167.9,168.68,79),np.linspace(11.,17.,61))
    y=c[1]+(h[1]-normal[0]*(x-c[0])-normal[2]*(z-c[2]))/normal[1]
    local=(np.stack((x,y,z),axis=2)-c)@r
    outside=int(np.any(abs(local)>h+TOL,axis=2).sum())
    deviation=abs(y-(.1245-(x-167.9)*.0625/.78))
    errors=[]
    if corner_error>TOL or outside or deviation.max()>TOL:
        errors.append('plate coverage or height')
    ties={}
    for owner,label,edge in ((FORECOURT,'apron',corners[:2]),(ROAD,'road',corners[2:])):
        origin,axes,half=by[owner,0]
        contact=(edge-origin)@axes
        slip=float(np.maximum(abs(contact[:,[0,2]])-half[[0,2]],0).max())
        rise=float(abs(contact[:,1]-half[1]).max())
        # The road continues under the forecourt. Its seam is internal to
        # its footprint. The raised slab must end exactly at the plate start.
        end=abs(float(origin[0]+abs(axes[0])@half-edge[:,0].mean())) if owner==FORECOURT else 0.
        horizontal=max(slip,end)
        ties[label]=dict(vertical_m=round(rise,8),horizontal_m=round(horizontal,8))
        if max(rise,horizontal)>TOL or abs(axes[1,1]-1)>1.e-5:
            errors.append(label+' contact')
    return dict(ok=not errors,errors=errors,entity=GATE,collider=2,samples=int(x.size),
                width_m=round(float(np.linalg.norm(corners[1]-corners[0])),6),
                grade_percent=round(float(100*normal[0]/normal[1]),6),
                corners_xyz=corners.round(8).tolist(),max_corner_error_m=round(corner_error,8),
                max_height_error_m=round(float(deviation.max()),8),outside=outside,
                contacts=ties,tolerance_m=TOL)


def _geometry(scene,base):
    """Compare scene references and authored bounds without opening model files."""
    by={e['id']:e for e in nav.active_list(scene)}
    old={e['id']:e for e in base}
    names={e['name']:e for e in by.values()}
    finish='RS57Finish'
    compact='RS57Compact'
    bad=[]
    additions=0
    bound=0
    if _exists(finish+'_lib') and _exists(finish) and any(k.startswith(finish+' ') for k in names):
        lib=read(finish+'_lib')
        for q in read(finish):
            e=names.get(finish+' '+q['name'])
            expected=dict(position=q['pos'],colliders=q['colliders'],visible=True,
                          mesh=lib['meshes'][q['name']],materials=[q['material'] or lib['material']],
                          collidable=bool(q['colliders']))
            if not e or not eq(e,expected) or not np.allclose(nav.v(e['scale']),1) or not np.allclose(
                    nav.rotation(e['rotation']),np.eye(3)) or not all(c['enable'] for c in e['colliders']):
                bad.append(q['name'])
            else:
                additions+=q['triangles']
                bound+=1
    replaced=removed=0
    if all(_exists(k) for k in (compact,compact+'_map',compact+'_lib')):
        lib=read(compact+'_lib')
        parts={q['name']:q for q in read(compact)}
        refs={}
        mapping=read(compact+'_map')
        withheld=[]
        for entity,q in mapping.items():
            current=by.get(entity)
            if not current or current.get('mesh')!=lib['meshes'][q['key']]:
                withheld.append(entity)
                continue
            if q['source'] not in refs:
                refs[q['source']]={p['name']:p for p in read(q['source'])}
            original=refs[q['source']][q['part']]
            new=parts[q['key']]
            retained={k:old[entity][k] for k in
                      ('position','rotation','scale','colliders','materials','parentId','collidable','visible')
                      if k in old[entity]}
            if (not eq(current,retained) or not eq(new,{k:original[k] for k in ('low','high')})
                    or original['triangles']!=q['before'] or new['triangles']!=q['after']):
                bad.append(entity)
            else:
                replaced+=1
                removed+=q['before']-q['after']
        # A pre-optimization pilot has none of the compact bindings. Once the
        # compact replacements are active, report any missing members.
        if len(withheld)!=len(mapping):
            bad.extend(withheld)
    for k in ('RS57Lane','RS57Corners'):
        if not any(n.startswith(k+' ') for n in names):continue
        lib=read(k+'_lib')
        for q in read(k):
            obj=names.get(k+' '+q['name'])
            if not obj or not eq(obj,dict(position=q['pos'],colliders=[],visible=True,
                    mesh=lib['meshes'][q['name']],materials=[q['material']])):
                bad.append(q['name'])
            else:
                bound+=1
                additions+=q['triangles']
    return dict(finish_groups=bound,added_triangles=additions,compact_groups=replaced,
                removed_triangles=removed,net_triangles=additions-removed,failed=bad,
                scope='Matched staging manifests only. Saved IDs, transforms and authored local bounds.')


def _signs(scene,base):
    old=next(e for e in base if e['id']==posts.TARGET)
    live=next(e for e in nav.active_list(scene) if e['id']==posts.TARGET)
    fields={k:old[k] for k in ('position','rotation','scale','materials','visible','collidable')}
    expected=posts.patch(read(posts.KEY+'_lib'))
    ok=eq(live,fields) and eq(live,expected) and all(c['enable'] for c in live['colliders'])
    staged=None
    if all((D/(k+'.obj')).exists() for k in (posts.ORIGINAL,posts.KEY)):
        staged=posts.compare_staged()
    return dict(ok=ok,entity=posts.TARGET,staged=staged)


def verify(scene,records=None,mode='dense',*,allow_pending_joint=False):
    """Return a JSON-safe report. Do not infer gameplay or performance from geometry."""
    if isinstance(scene,str):
        scene=read(scene)
    if not __debug__:
        raise RuntimeError('Re-run without -O. The geometry checks require assertions.')
    base=read(BEFORE)
    failed=[]
    review=[]
    def check(condition,description):
        if not condition:
            failed.append(description)
    ids={e['id'] for e in scene}
    check(len(ids)==len(scene),'duplicate scene IDs')
    physical=gate(scene)
    check(physical['ok'],'V27 physical ramp')
    signs=_signs(scene,base)
    check(signs['ok'],'M06 post bindings')
    pending=not any(e['name'].split()[-1:]==[curb.GROUP] for e in nav.active_list(scene))
    joint=dict(present=False)
    if pending:
        check(allow_pending_joint,'missing curb group')
        review.append('Curb57 pending')
    else:
        try:
            joint=dict(present=True,**curb.audit(scene))
        except (AssertionError,ValueError) as exc:
            joint=dict(present=True,error=str(exc) or 'curb geometry mismatch')
            failed.append('curb fit')
    geometry=_geometry(scene,base)
    check(not geometry['failed'],'mounted group bindings')
    roads=round56_roads.audit(scene,base)
    r=roads['summary']
    check((r['routes'],r['sections'],r['ends'])==(85,234,140),'road inventory')
    check(not roads['lanes']['unlisted'] and not r['unsupported'] and not r['unsupported_crossing'],
          'road or crossing support')
    if r['short_slots']:
        expected=allow_pending_joint and pending and len(roads['slots'])==1 and np.allclose(
            roads['slots'][0]['xz_m'],curb.RECTANGLES[1],rtol=0,atol=.0001)
        check(expected,'short pavement slots')
    station=r['gate']
    check(station['present'] and station['binding_ok'] and not station['transition_errors']
          and not station['missing_paint'],'V27 visual transition or paint')
    # The historical white/yellow set lies under the higher V27 forecourt.
    # Keep those probes visible alongside the replacement surface checks.
    paint=roads['paint']
    if r['paint_review']:
        cover=paint['pooled_candidates']
        check(set(cover)=={FORECOURT+'#0'} and paint['covered']==11 and not paint['elevated']
              and cover[FORECOURT+'#0']['samples']==11,'unexpected marking coverage')
        review.append('Historical lower V27 markings are reported separately from the upper paint check.')
    check(not r['changed_bindings'] and not paint['incomplete'] and not r['old_lane_dashes'],
          'crossing or marking bindings')
    for item in roads['raised_over_road']:
        if item['planned']:
            continue
        check(item['routes']==['V27'] and (item['id'],item['index']) in ((FORECOURT,0),(GATE,2))
              and item['rise_m']<=.0625+TOL,'unexpected raised deck '+item['id'])
    plants=roads['trees_lamps']['summary']
    check(not any(plants[k] for k in ('centered','center_in_lane','below_1_16','foliage',
                                      'unsupported_centers')),'plant or lamp placement')
    # A negative base gap is an embedded collision proxy. It cannot establish
    # that the visible pole floats or that its foot is missing.
    buried=[q for q in plants['lamp_proxies'] if q['gap_at_center']<0]
    check(len(buried)==len(plants['lamp_proxies']),'raised lamp base proxies')
    if buried:
        review.append(f'{len(buried)} grouped lamp proxies start below the pavement. Review visible bases.')
    for name in ('old_well_edge_review','lamp_collar_review','near_centers'):
        if plants[name]:
            review.append(f'{name} = {len(plants[name])}')
    buildings=buildings_qa.run(scene)
    check(not buildings['failed'],'building paths or sight lines')
    movement=nav.audit(scene,nav.QA)
    # The historic module's textual note assumes unchanged posts. Retain its
    # numeric preflight before and after the real M06 post adjustment instead.
    movement['notes']=[s for s in movement['notes'] if not s.startswith('m06_sidewalk_review')]
    n=movement['summary']
    check(not any(n[k] for k in ('unsupported','box_contacts','preset_contacts')),'route obstruction')
    check(not any(t['high_steps_xz'] for q in movement['routes'].values() for t in q['lanes']),
          'route high step')
    old_spawns={e['id']:e for e in nav.active_list(base) if e.get('ugcType')=='SpawnBox'}
    new_spawns={e['id']:e for e in nav.active_list(scene) if e.get('ugcType')=='SpawnBox'}
    check(old_spawns==new_spawns,'spawn setup changed')
    if n['movement_locked']:
        review.append('SpawnBox IsMovementLocked is set. Actual match movement needs a client test.')
    sight=movement['beacon']
    check(not sight['garage']['blockers'] and not sight['merge']['blockers'] and
          bool(sight['market']['blockers']),'garage/market/merge sight lines')
    _,fleet,issues=round56_incidents.calculate(scene)
    check(not issues,'fleet clearance')
    shared=party.audit(scene,include_option=False)
    trials=[trial for q in shared['routes'].values() for trial in q['trials'].values()]
    passed=sum(t['clear'] for t in trials)
    check(passed==len(trials)==10,'party clearance')
    meshes=collision.audit(scene,records,mode=mode)
    raised=meshes['joint']
    check(raised['confirmed'] and not any(raised[k] for k in (
        'north_overlap_m2','south_overlap_m2','north_gap_m','south_gap_m')) and
        raised['north_max_seam_m']<=TOL and raised['south_max_seam_m']<=.03+TOL,'N5 slab contacts')
    guard=meshes['movement']
    check(not any(guard[k] for k in ('unsupported','possible_steps_over_20cm','possible_body_conflicts')),
          'unprofiled mesh envelopes')
    rays=meshes['raycast']
    if records is None:
        review.append('No matching ray record. Geometry checks only.')
    else:
        check(rays['confirmed_meshes']==meshes['validated_bindings']==64,'named mesh hit coverage')
        if rays['rejected']:
            review.append('Only in-bounds unique topmost mesh hits count as ray confirmations.')
    summary=dict(entities=len(scene),active=sum(1 for _ in nav.active_list(scene)),roads=r['routes'],
        sections=r['sections'],route_samples=r['route_samples'],crossing_ends=r['ends'],
        crossing_samples=r['crossing_samples'],paint_samples=r['paint_samples'],tree_lamp_samples=r['root_samples'],
        building_checks=len(buildings['checks']),nav_samples=n['samples'],fleet_vehicles=fleet['vehicles'],
        formations=len(trials),passed_formations=passed,
        formation_samples=sum(q['lane_samples'] for q in shared['routes'].values()),
        profiles=guard['profiled'],remaining_profiles=guard['remaining'],rays=rays['received'],
        confirmed_meshes=rays.get('confirmed_meshes'),transition_samples=physical['samples'])
    report=dict(summary=summary,failed=failed,review=review,roads=roads,navigation=movement,
                buildings=buildings,fleet=fleet,fleet_issues=issues,party=shared,signs=signs,
                joint=joint,gate=physical,collision=meshes,geometry=geometry,delta=roads['delta'],
                notes=['Static editor geometry only. No Play session, client physics, FPS or Cost measurement.',
                       'Road and navigation modules retain their original profile counts. Collision and party checks also include the verified N5 clone.',
                       'A ray hit confirms the named surface at the sample, not full collision or support.'])
    return json.loads(json.dumps(report,default=_native,allow_nan=False))


def run(snapshot=FINAL, *, records=None,mode='dense',allow_pending_joint=False,out=None):
    label=snapshot.removeprefix('all57_')
    stem=records or 'all57_rays_'+label
    raw=read(stem) if records or _exists(stem) else None
    output=out or ('all57_verified' if snapshot==FINAL else 'all57_verified_'+label)
    if output==snapshot or output==stem:
        raise ValueError('Do not overwrite a scene or ray export')
    result=verify(read(snapshot),raw,mode,allow_pending_joint=allow_pending_joint)
    if snapshot==FINAL:
        for key,manifest in [('compact_groups','RS57Compact_map'),('finish_groups','RS57Finish')]:
            if not _exists(manifest) or result['geometry'][key]!=len(read(manifest)):
                result['failed'].append('incomplete installed '+manifest)
    result.update(snapshot=snapshot,rays_source=stem if raw is not None else None)
    write(output,result)
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot',nargs='?',default=FINAL)
    parser.add_argument('--records')
    parser.add_argument('--mode',choices=['quick','dense'],default='dense')
    parser.add_argument('--allow-pending-joint',action='store_true')
    parser.add_argument('--out')
    result=run(**vars(parser.parse_args()))
    print(json.dumps({k:result[k] for k in ('snapshot','summary','geometry','failed','review')},ensure_ascii=False))
    raise SystemExit(int(bool(result['failed'])))

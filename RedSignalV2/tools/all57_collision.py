"""Offline QA of the 64 pedestrian surfaces not keyed in the original street survey.

Use only serialized camera/QA exports produced by Studio. No asset edits or calls.
points(scene) returns downward-ray query coordinates for the caller. Feed flattened
results back to audit(scene, records) in the original order. Only a matching
mesh, collider and a unique hit name count as a named confirmation. Mesh
envelopes alone are never used as evidence of a supporting surface.
"""
import collections
import gzip
import json
import math
from pathlib import Path

import numpy as np
import navigation as nav
import roads
from studio_v2 import read
from verify_roads import same_shape, surface_ok

JOINT='N5iZlv9R'
ORIGIN='XWbOe1AC'
SOUTH='cBCYgSKY'


def archive():
    with gzip.open(nav.QA/'MoiNoiDuongVaVia/hinh-hoc-kiem-chung.json.gz') as f:
        return json.load(f)


def _live(scene):
    return {e['id']: e for e in nav.active_list(scene)}


def joint_profile(scene, source=None):
    """Recover the Joint130 clone from the measured mesh, never from a guess.

    The two surfaces are the exact same asset with the same floor, pivot, X
    scale and 180-degree yaw. Only Z origin and length may vary. Because the
    mesh is axis-aligned, translation and Z stretch map the archived planes.
    Return an empty map if any condition invalidates that correspondence.
    """
    if source is None:
        source=archive()['surfaces']
    rec=source[ORIGIN]
    live=_live(scene)
    e=live.get(JOINT)
    if not e or not surface_ok(rec,live.get(ORIGIN)):
        return {}
    if len(e.get('colliders',[]))!=1 or e['colliders'][0].get('isConvexIfMesh'):
        return {}
    if e['colliders'][0].get('colliderType')!='MeshCollider':
        return {}
    if tuple(nav.v(rec['rotation']))!=(0.,180.,0.):
        return {}
    if not np.allclose(nav.v(e['rotation']),nav.v(rec['rotation']),atol=1e-6,rtol=0):
        return {}
    for key in ('position','scale'):
        if not np.allclose(nav.v(e[key])[:2],nav.v(rec[key])[:2],atol=1e-6,rtol=0):
            return {}
    result={**rec, **{k:e[k] for k in ('name','position','scale','rotation')}}
    if not surface_ok(result,e):
        return {}
    ratio=e['scale']['z']/rec['scale']['z']
    if not np.isfinite(ratio) or ratio<=0:
        return {}
    delta=e['position']['z']-ratio*rec['position']['z']
    def transform(poly):
        return [[x,round(z*ratio+delta,8)] for x,z in poly]
    result['footprints']=[transform(p) for p in rec['footprints']]
    result['topPlanes']=[[transform(p),[a,b/ratio,c-b*delta/ratio]]
                           for p,(a,b,c) in rec['topPlanes']]
    return {JOINT:result}


def _survey(scene):
    by=_live(scene)
    old={e['id']:e for e in read('curb_snapshot')}
    bounds=read('curb_bounds')
    if len(bounds)!=64:
        raise ValueError('Expected 64 measured Studio envelopes')
    profiles=joint_profile(scene)
    inventory={}
    for key,box in bounds.items():
        e=by[key]
        if not same_shape(e,old[key]) and key not in profiles:
            raise ValueError('Need updated Studio bounds for '+key)
        if len(e['colliders'])!=1 or e.get('isTrigger') or not e['collidable']:
            raise ValueError('Changed collider set '+key)
        col=e['colliders'][0]
        if not (e.get('visible') and col.get('enable') and col['colliderType']=='MeshCollider'
                and not col.get('isConvexIfMesh') and col['meshUUID']==e['mesh']
                and all(np.allclose(nav.v(col[k]),v) for k,v in (('position',0),('rotation',0),('size',1)))):
            raise ValueError('Render and physical binding mismatch '+key)
        yaw=nav.rotation(e['rotation'])
        ratio=nav.v(e['scale'])/nav.v(old[key]['scale'])
        center=nav.v(e['position'])+yaw@(nav.v(box['center'])*ratio)
        extents=np.abs(yaw)@(nav.v(box['extents'])*ratio)
        label=e['mesh'].split('-')[-1].split('.')[0]
        family='joint' if key==JOINT else 'approach' if label.startswith('Access') else 'strip'
        inventory[key]=dict(name=e['name'],mesh=label,family=family,
                            center=center.tolist(),extents=extents.tolist())
    return inventory


def plan(scene,mode='quick'):
    if mode not in ('quick','dense'):
        raise ValueError(mode)
    dense=mode=='dense'
    entries=_survey(scene)
    queries=[]
    def add(p,owner,ref):
        queries.append(dict(x=round(float(p[0]),5),z=round(float(p[1]),5),owners=owner,ref=ref))
    for key,rec in sorted(entries.items()):
        if rec['family']=='approach':
            continue
        c=np.array(rec['center'])[::2]
        h=np.array(rec['extents'])[::2]
        axis=int(h[1]>h[0])
        width=h[1-axis]-.14
        length=h[axis]-.28
        ns=max(3,math.ceil(2*length/1.5)+1) if dense else 5
        for i,t in enumerate(np.linspace(-length,length,ns)):
            for off in ((-width,0,width) if dense or i==ns//2 else (0,)):
                add(c+np.array((t,off))[::1 if axis==0 else -1],[key],rec['mesh'])
    rs=roads.load_roads(nav.QA,archive())
    ends=roads.inspect_ends(roads.rows(nav.QA/'CanLeVaLoiBo/140-dau-vach.csv'),rs,[])
    for e in ends:
        r=rs[e['route']]
        for offset in ((-1.13,0,1.13) if dense else (0,)):
            for depth in ((.02,.12,.3,.5,.7,.92,1.135) if dense else (.12,.55,1.09)):
                dx,dz=r.xz(offset,e['side']*depth)
                p=np.array([e['x']+dx,e['z']+dz])
                owners=[k for k,q in entries.items() if q['family']=='approach' and
                        np.all(np.abs(p-np.array(q['center'])[::2])<=np.array(q['extents'])[::2]+.001)]
                add(p,owners,'end%03d'%e['end'])
    return queries


def points(scene,mode='quick'):
    return [dict(x=p['x'],z=p['z']) for p in plan(scene,mode)]


def _joint_measurement(scene):
    ar=archive()['surfaces']
    added=joint_profile(scene,ar)
    if not added:
        return dict(confirmed=False)
    south=_live(scene)[SOUTH]
    if (len(south['colliders'])!=1 or south['colliders'][0]['colliderType']!='Box'
            or not np.allclose(nav.v(south['colliders'][0]['size']),1)
            or not np.allclose(nav.v(south['colliders'][0]['position']),0)
            or abs(nav.rotation(south['rotation'])[2,2])<.99999):
        raise ValueError('Check south tie')
    def span(rec):
        p=np.array(rec['footprints'][0])
        return p.min(axis=0),p.max(axis=0)
    lo,hi=span(added[JOINT]);left,right=span(ar[ORIGIN])
    c=nav.v(south['position']);h=nav.v(south['scale'])/2
    if not c[0]-h[0]<=lo[0] or not c[0]+h[0]>=hi[0]:
        raise ValueError('Adjacent sidewalk changed')
    width=hi[0]-lo[0]
    dz1=round(float(left[1]-hi[1]),6)
    dz0=round(float(lo[1]-c[2]-h[2]),6)
    x=np.linspace(lo[0],hi[0],81)
    def edge(z,rec):
        p=np.column_stack((x,np.full_like(x,z)))
        return nav.deck(p,rec['topPlanes'])
    north_delta=abs(edge(hi[1],added[JOINT])-edge(left[1],ar[ORIGIN]))
    south_delta=abs(edge(lo[1],added[JOINT])-(c[1]+h[1]))
    assert np.isfinite(north_delta).all() and np.isfinite(south_delta).all()
    return dict(confirmed=True,derived_from=ORIGIN,owner=JOINT,
                extent_xz=[lo.tolist(),hi.tolist()],
                north_overlap_m2=round(float(width*max(0,-dz1)),5),
                south_overlap_m2=round(float(width*max(0,-dz0)),5),
                north_gap_m=max(0,dz1),south_gap_m=max(0,dz0),
                north_max_seam_m=round(float(north_delta.max()),6),
                south_max_seam_m=round(float(south_delta.max()),6),edge_samples=2*len(x))


def _walks(scene):
    for route,path in nav.ROUTES.items():
        for lane in (0,-.4,.4):
            yield route+' '+str(lane),nav.sample(path,lane)
    gate=nav.ROUTES['market'][0]
    for e in nav.active_list(scene):
        if e.get('ugcType')=='SpawnBox':
            x,y,z=nav.v(e['position'])
            path=[(x,z),(x,gate[1]),gate] if x!=gate[0] else [(x,z),gate]
            yield e['id'],nav.sample(path,0)


def route_guard(scene,inventory):
    """Bound possible *obstruction* by the envelopes without crediting support.

    If surveyed boxes/planes support a point, the highest possible edge of each
    remaining mesh overlapping the character disc is an upper bound on any
    unseen step there. Test each possible adjacent min/max height combination.
    """
    ar=archive()['surfaces']
    ar.update(joint_profile(scene,ar))
    boxes,_,_,planes,matched,unresolved=nav.collect(nav.active_list(scene),ar)
    ids={e['id'] for e in unresolved}
    if ids-set(inventory):
        raise ValueError('New unprofiled shapes outside saved survey: '+str(ids-set(inventory)))
    reports={}
    for label,xz in _walks(scene):
        floor=nav.deck(xz,planes)
        for *_,idx,on,lo,hi,_ in nav.intersections(xz,boxes):
            supported=on&(hi<=.32)&(hi>=-.29)
            j=idx[supported]
            floor[j]=np.maximum(floor[j],hi[supported])
        ceiling=floor.copy()
        candidates={}
        for key in sorted(ids):
            row=inventory[key]
            c=np.asarray(row['center'])
            h=np.asarray(row['extents'])+.0001
            delta=np.maximum(abs(xz-c[::2])-h[::2],0)
            inside=np.sum(delta**2,axis=1)<nav.RADIUS**2
            if not inside.any():
                continue
            ceiling[inside]=np.maximum(ceiling[inside],c[1]+h[1])
            candidates[key]=int(inside.sum())
        valid=np.isfinite(floor)
        ok=valid[1:]&valid[:-1]
        low=floor[valid];high=ceiling[valid]
        steps=np.maximum(ceiling[1:][ok]-floor[:-1][ok],ceiling[:-1][ok]-floor[1:][ok])
        reports[label]=dict(samples=len(xz),unsupported=int((~valid).sum()),
            mesh_candidates=candidates,max_rise_m=round(float((high-low).max(initial=0)),6),
            max_neighbor_m=round(float(steps.max(initial=0)),6),
            possible_steps_over_20cm=int((steps>.20001).sum()),
            possible_body_conflicts=int(((high-low)>.3).sum()))
    return dict(profiled=matched,remaining=len(ids),routes=reports,
                **{k:sum(row[k] for row in reports.values()) for k in
                   ('samples','unsupported','possible_steps_over_20cm','possible_body_conflicts')})


def audit(scene,records=None,mode='quick'):
    inventory=_survey(scene)
    queries=plan(scene,mode)
    counts=collections.Counter(e['family'] for e in inventory.values())
    result=dict(validated_bindings=len(inventory),groups=dict(counts),joint=_joint_measurement(scene),
                movement=route_guard(scene,inventory),raycast=dict(requested=len(queries),received=0))
    if records is None:
        return result
    if len(records)!=len(queries):
        raise ValueError((len(records),len(queries)))
    by_name=collections.Counter(e['name'] for e in nav.active_list(scene))
    verified=collections.Counter()
    rejected=collections.Counter()
    height={}
    for p,q in zip(queries,records):
        if any(abs(float(q[d])-p[d])>.0002 for d in ('x','z')):
            raise ValueError('Out-of-order raycast sample')
        if not q.get('hit') or q.get('isSea') or q.get('y') is None:
            rejected['miss']+=1
            continue
        label=q.get('hitName')
        hits=[k for k in p['owners'] if inventory[k]['name']==label and by_name[label]==1]
        if len(hits)!=1:
            rejected['other_topmost_or_ambiguous']+=1
            continue
        key=hits[0];item=inventory[key]
        y=float(q['y'])
        if not math.isfinite(y) or abs(y-item['center'][1])>item['extents'][1]+.002:
            rejected['outside_vertical_extent']+=1
            continue
        verified[key]+=1
        height.setdefault(key,[]).append(y)
    result['raycast'].update(received=len(records),named_samples=sum(verified.values()),
        confirmed_meshes=len(verified),unconfirmed=sorted(set(inventory)-set(verified)),
        rejected=dict(rejected),measurements={key:dict(name=inventory[key]['name'],samples=verified[key],
            min_y=min(values),max_y=max(values)) for key,values in height.items()})
    return result


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('snapshot',nargs='?',default='district56_release')
    p.add_argument('--mode',choices=('quick','dense'),default='quick')
    p.add_argument('--records')
    args=p.parse_args()
    records=read(args.records) if args.records else None
    print(json.dumps(audit(read(args.snapshot),records,args.mode),indent=2))

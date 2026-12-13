"""Offline formation clearance on the surveyed ground level. No FC or physics emulation.

The four player proxies travel down one column, in staggered file or in
two columns. Four generic trailing occupants test shared route occupancy.
No character speed, animation, pathfinding, respawn or game AI is assumed.
"""
from itertools import combinations
import math
import numpy as np

import navigation as nav
import all57_collision as collision
from studio_v2 import read

STEP=.0625
RADIUS=.30
HEIGHT=1.78
SEPARATION=1.45
TAIL_GAP=2.25


def suggested():
    """Only a QA line for the outer curb adjustment, not a change to game logic."""
    path=nav.ROUTES['street']
    return [(x+.27 if x==-39.9 and -46<=z<=-36 else
             x-.16 if x==-50.2 and -37<=z<=-16 else x,z) for x,z in path]


def lane(path,offset):
    center=np.array(path,dtype=float)
    edges=np.diff(center,axis=0)
    length=np.linalg.norm(edges,axis=1)
    if min(length)<1e-7:
        raise ValueError('Duplicate centerline node')
    lateral=edges[:,[1,0]]*[1,-1]/length[:,None]
    normals=lateral[1:]+lateral[:-1]
    den=(normals*lateral[:-1]).sum(axis=1)
    if np.any(den<1e-7):
        raise ValueError('U-turn needs a separate formation model')
    directions=np.vstack([lateral[0],normals/den[:,None],lateral[-1]])
    vertices=center+directions*offset
    if np.any((np.diff(vertices,axis=0)*edges).sum(axis=1)<=0):
        raise ValueError('Offset inverts a corner')
    return np.r_[0,length.cumsum()],vertices


def _continuous(path,actors):
    """Exact horizontal separation over synchronized piecewise-linear progress.

    Actor offsets are measured along the corridor's centre, including turns.
    At each pair's combined breakpoints, relative velocity is constant on
    the next interval. Minimize the squared distance analytically there.
    """
    traces={}
    for who,offset,lag in actors:
        knots,p=lane(path,offset)
        traces[who]=(knots+lag,p)
    pairs=[]
    for left,right in combinations(traces,2):
        a,u=traces[left];b,v=traces[right]
        stations=np.union1d(a,b)
        stations=stations[(stations>=max(a[0],b[0]))&(stations<=min(a[-1],b[-1]))]
        def interp(knots,xy):
            return np.column_stack([np.interp(stations,knots,c) for c in xy.T])
        aa,bb=interp(a,u),interp(b,v)
        rel=aa-bb
        dv=np.diff(rel,axis=0)
        t=np.clip(-(rel[:-1]*dv).sum(axis=1)/np.maximum(1e-24,(dv*dv).sum(axis=1)),0,1)
        d=np.linalg.norm(rel[:-1]+t[:,None]*dv,axis=1)
        i=int(np.argmin(d));m=float(d[i])
        p=aa[i]+t[i]*(aa[i+1]-aa[i])
        pairs.append(dict(pair=[left,right],xz=p.round(3).tolist(),distance_m=round(m,5),
                          gap_m=round(m-2*RADIUS,5),overlap=m<2*RADIUS-1e-7))
    return dict(pairs=len(pairs),closest=min(pairs,key=lambda q:q['distance_m']),
                collisions=[q for q in pairs if q['overlap']])


def formation(kind,offset=.4):
    if kind=='single':
        players=[('P'+str(i+1),0.,i*SEPARATION) for i in range(4)]
    elif kind=='staggered':
        players=[('P'+str(i+1),(-offset if i%2==0 else offset),i*SEPARATION) for i in range(4)]
    elif kind=='pair':
        players=[('P'+str(i+1),(-offset if i%2==0 else offset),(i//2)*SEPARATION) for i in range(4)]
    else:
        raise ValueError(kind)
    first=players[-1][2]+TAIL_GAP
    return players+[('T'+str(i+1),0.,first+i*SEPARATION) for i in range(4)]


def _lane_points(path,offset):
    _,v=lane(path,offset)
    return np.concatenate([np.linspace(x,y,math.ceil(math.dist(x,y)/STEP),endpoint=False)
                           for x,y in zip(v,v[1:])]+[v[-1:]])


def _lateral(scene,path,offsets,rows):
    physical,presets,planes,bounds,lamps=rows
    lanes=[_lane_points(path,off) for off in offsets]
    n=np.cumsum([0]+[len(p) for p in lanes])
    pts=np.vstack(lanes)
    floor=nav.deck(pts,planes)
    hits=list(nav.intersections(pts,physical))
    for *_,idx,on,lo,hi,_ in hits:
        under=on&(hi<=.32)&(hi>=-.29)
        j=idx[under]
        floor[j]=np.maximum(floor[j],hi[under])
    top=floor.copy()
    for item in bounds:
        center=np.array(item['center']);half=np.array(item['extents'])+.0001
        delta=np.maximum(abs(pts-center[::2])-half[::2],0)
        mask=(delta**2).sum(axis=1)<RADIUS**2
        top[mask]=np.maximum(top[mask],center[1]+half[1])
    output={}
    for i,off in enumerate(offsets):
        s=slice(n[i],n[i+1])
        valid=np.isfinite(floor[s])
        low,high=floor[s],top[s]
        both=valid[1:]&valid[:-1]
        step=np.maximum(high[1:][both]-low[:-1][both],high[:-1][both]-low[1:][both])
        output[off]=dict(samples=len(low),unsupported=int((~valid).sum()),
                         max_neighbor_m=round(float(step.max(initial=0)),6),
                         possible_high_steps=int((step>.20001).sum()),contacts=[])
    for batch,category in ((hits,'box'),(nav.intersections(pts,presets),'preset')):
        for key,name,k,idx,on,lo,hi,tilt in batch:
            if tilt and on.all():
                continue
            mask=(lo<top[idx]+HEIGHT)&(hi>floor[idx]+.30)
            if category=='preset' and key in lamps:
                pos,rad=lamps[key]
                mask&=np.linalg.norm(pts[idx]-pos,axis=1)<RADIUS+rad
            if not mask.any():
                continue
            candidates=idx[mask]
            codes=np.searchsorted(n[1:],candidates,side='right')
            for i in np.unique(codes):
                selected=candidates[codes==i]
                output[offsets[i]]['contacts'].append(dict(id=key,name=name,shape=category,
                    box=k,first=pts[selected[0]].round(3).tolist(),
                    last=pts[selected[-1]].round(3).tolist(),samples=len(selected)))
    return output


def audit(scene,include_option=True):
    if nav.RADIUS!=RADIUS or nav.HEIGHT!=HEIGHT:
        raise ValueError('Check the navigation QA envelope')
    ar=collision.archive()['surfaces']
    ar.update(collision.joint_profile(scene,ar))
    live=list(nav.active_list(scene))
    physical,_,presets,planes,matched,unknown=nav.collect(live,ar)
    bounds=collision._survey(scene)
    lamps={e['id']:(nav.v(e['position'])[::2],.42*max(e['scale']['x'],e['scale']['z']))
           for e in live if e.get('itemId')==88}
    tests=(physical,presets,planes,[bounds[item['id']] for item in unknown],lamps)
    paths=dict(nav.ROUTES)
    if include_option:
        paths['street_option']=suggested()
    results={}
    for route,path in paths.items():
        lanes=_lateral(scene,path,[-.65,-.5,-.4,0.,.4,.5,.65],tests)
        trials={}
        for label,key,offset in [('single','single',0.),('staggered','staggered',.4),
                                 ('pair80','pair',.4),('pair100','pair',.5),('pair130','pair',.65)]:
            actors=formation(key,offset)
            shared=sorted({off for name,off,lag in actors})
            test=_continuous(path,actors)
            limited=[off for off in shared if (lanes[off]['contacts'] or
                lanes[off]['unsupported'] or lanes[off]['possible_high_steps'])]
            trials[label]=dict(**test,review_offsets_m=limited,clear=not limited and not test['collisions'])
        results[route]=dict(length_m=round(nav.distance(path),4),
                            lane_samples=sum(l['samples'] for l in lanes.values()),
                            trials=trials,lanes={str(k):q for k,q in lanes.items()})
    return dict(routes=results,profiles=matched,unprofiled=len(unknown),static_radius_m=RADIUS,
                static_height_m=HEIGHT,step_m=STEP,player_count=4,trailing_proxies=4,
                row_lag_m=SEPARATION,tail_lag_m=TAIL_GAP,
                notes=['Sampled static envelope and support only. The order and speed of actors in Play are unknown.',
                       'Pairwise distances are exact for the selected piecewise-linear tracks and synchronized station offsets.',
                       'No pathfinding, dynamic doors, character controller, network or actual enemy behavior tested.',
                       'street_option is a candidate line shifted within the current sidewalk near two posts, not a scene edit.'])


if __name__=='__main__':
    import argparse
    import json
    p=argparse.ArgumentParser()
    p.add_argument('snapshot',nargs='?',default='district56_release')
    args=p.parse_args()
    print(json.dumps(audit(read(args.snapshot)),indent=2))

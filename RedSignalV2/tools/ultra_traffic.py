"""Measured queues on the pre-install Studio survey. No editor or asset calls."""
from collections import Counter
import gzip
import json

import numpy as np

import navigation as nav
import roads
from apron_qa import floors
from geometry import orient
from routes import ROUTES
from studio_v2 import read
from verify_roads import surface_ok


# Road, then station along that road, signed offset from centre, yaw skew,
# type, finish and damage. Keep the opposite lane open even in the long queues.
# A vehicle in the positive X lane travels north, one in negative Z travels east.
QUEUES = [
    ('V17', [(-67.4,-1.50, 2,'van','ivory',0), (-60.3,-1.39,-4,'sedan','green',1),
             (-54.4,-1.52, 1,'sedan','metal',2)]),
    ('M33', [(-99.2,2.48,1,'sedan','red',0), (-93.2,2.55,0,'taxi','yellow',1),
             (-86.9,2.52,-2,'van','white',3)]),
    ('M09', [(-33.7,-1.48,1,'sedan','blue',2), (-27.3,-1.44,-4,'van','green',0),
             (-14.7,-1.49,3,'sedan','ivory',3)]),
    ('M06', [(-66.5,2.04,3,'taxi','yellow',1), (-60.4,1.81,-11,'sedan','red',2)]),
    ('M10', [(-35.9,-1.88,7,'van','metal',1), (9.1,-1.79,-4,'sedan','ivory',0),
             (15.5,-2.06,8,'sedan','blue',3)]),
    ('M11', [(-32.1,4.43,-6,'sedan','dark',1), (-25.9,4.60,2,'van','white',0),
             (-19.3,4.07,-15,'taxi','yellow',3), (-13.1,4.36,1,'sedan','green',0)]),
    ('M07', [(-67.4,4.25,5,'van','blue',3), (-61.1,3.92,-9,'sedan','white',2)]),
    ('M07', [(61.4,-4.38,-3,'sedan','blue',3), (67.2,-4.01,9,'taxi','yellow',0),
             (74.9,-4.35,-2,'van','ivory',0), (81.2,-3.70,16,'sedan','red',1)]),
    ('M12', [(6.3,2.20,3,'van','green',2), (12.9,2.01,-7,'sedan','metal',0),
             (19.2,2.32,-1,'sedan','ivory',1)]),
    ('M22', [(111.4,-4.29,-8,'van','white',1), (117.9,-4.35,3,'sedan','blue',0),
             (124.3,-4.12,-11,'taxi','yellow',2), (130.5,-4.54,1,'taxi','yellow',0)]),
    ('V18', [(-165.6,-1.55,1,'van','metal',0), (-159.4,-1.43,-5,'sedan','ivory',3)]),
    ('V04', [(-64.2,1.97,8,'sedan','red',2), (-58.1,2.41,-3,'sedan','white',1)]),
    ('V33', [(118.3,-1.47,-1,'van','green',1), (125.0,-1.52,4,'sedan','metal',0)]),
    ('M10', [(67.4,2.28,-2,'sedan','green',0), (73.2,1.96,9,'sedan','red',3),
             (80.5,2.13,-5,'van','ivory',1)]),
]


def _reservations(rs):
    # The 70 outer crossings plus downtown zebras and manned vehicle bays
    # from streets, relocate, walkpolish and apron. Protect both landings.
    stations = {(c['Mã tuyến'],float(c['Tọa độ dọc (m)']))
                for c in roads.rows(nav.QA/'CanLeVaLoiBo/140-dau-vach.csv')}
    stations.update((k,t) for k,at in {
        'V17':[-47.47,-42.1,-38.62], 'M33':[-104.5], 'M09':[-40,-20.9],
        'M06':[-72,-54.19,-36.2,5.6], 'M10':[-30.25], 'M07':[5.6,22.5],
        'M11':[-52,1.6,34,52], 'M12':[-15.47], 'V12':[127.1],
    }.items() for t in at)
    for k,t in sorted(stations):
        r=rs[k]
        yield k, np.array(r.xz(t,r.center)), np.array(r.xz(4.25 if k=='M12' else 1.6,r.width/2+1))


def _paths():
    # Also preserve the stretcher access, depot and wider ambulance lane.
    return [*ROUTES.values(), [(-42.1,-118.45),(-53.13,-118.45),(-53.13,-106.8)],
            [(-45.55,-128.21),(-45.55,-108.35),(-45,-105.75),(-45,-82.15)],
            [(-42.1,-126),(-24,-126),(-24,-124.3)]]


def _sample(c):
    van=c['kind']=='van'
    axle, side, length = (1.438,.92,2.432) if van else (1.364,.883,2.345)
    rot=orient(c['yaw'])[::2,::2]
    mid=np.array([c['x'],c['z']])
    half=np.array([1.0235,length])
    # Sample both edges of all four tire treads, and the entire footprint
    # at < 23 cm spacing to catch apron edges, curb intrusions and raised ramps.
    tires=[(s*(side+d),a*axle) for a in (-1,1) for s in (-1,1) for d in (-.165,.01)]
    pts=tires+[(x,z) for x in np.linspace(-half[0],half[0],11) for z in np.linspace(-length,length,23)]
    return mid,rot,half,mid+np.array(pts)@rot.T


def _separation(mid,rot,half,center,other):
    # Separating axes for the vehicle rectangle and a convex footprint
    # given by its half-edge vectors. Handles sloping or yawed boxes too.
    axis=np.vstack([rot.T,other[:,::-1]*[1,-1]])
    axis=axis[np.linalg.norm(axis,axis=1)>1e-7]
    axis/=np.linalg.norm(axis,axis=1)[:,None]
    return float(np.max(abs(axis@(center-mid))-abs(axis@rot)@half-abs(axis@other.T).sum(axis=1)))


def _obstacles(live,boxes,visual,presets):
    bounds=read('ultra_bounds')
    extra=[]
    for e in live:
        if e.get('entityType')!='PresetItem' or e['id'] not in bounds:
            continue
        b=bounds[e['id']]
        r=nav.rotation(e['rotation'])
        extra.append((e['id'],e['name'],0,nav.v(e['position'])+r@nav.v(b['center']),r,nav.v(b['extents'])))
    for i,name,j,c,r,h in boxes+visual+presets+extra:
        ext=abs(r)@h
        if c[1]+ext[1]>.18 and c[1]-ext[1]<2.45:
            yield name,c[::2],(r*h)[::2].T,ext[::2]


def _build(scene):
    with gzip.open(nav.QA/'MoiNoiDuongVaVia/hinh-hoc-kiem-chung.json.gz') as f:
        archive=json.load(f)
    rs=roads.load_roads(nav.QA,archive)
    live={e['id']:e for e in nav.active_list(scene)}
    match={i:s for i,s in archive['surfaces'].items() if surface_ok(s,live.get(i))}
    boxes,visual,presets,planes,_,_=nav.collect(live.values(),match)
    obs=list(_obstacles(live.values(),boxes,visual,presets))
    crossing=list(_reservations(rs))
    paths=[(a,b) for path in _paths() for a,b in zip(path,path[1:])]
    cars=[]
    for k, queue in QUEUES:
        r=rs[k]
        for t,d,skew,kind,color,state in queue:
            x,z=r.xz(t,round(r.center+d,4))
            yaw=(90 if d<0 else -90) if r.axis=='X' else (0 if d>0 else 180)
            cars.append(dict(kind=kind,x=x,z=z,yaw=yaw+skew,color=color,variant=state,road=k))
    samples=[_sample(c) for c in cars]
    pts=np.concatenate([s[-1] for s in samples])
    level=floors((boxes,presets,planes),pts).reshape(len(cars),-1)
    source_ids={i for c in cars for i in rs[c['road']].mesh.split()}
    road_floor=floors(([b for b in boxes if b[0] in source_ids],[],
                       [p for i in source_ids if i in match for p in match[i]['topPlanes']]),pts).reshape(level.shape)
    issues=[]
    minimum=dict(zebra=1e4,path=1e4,vehicle=1e4,prop=1e4)
    for j,(c,(mid,rot,half,_)) in enumerate(zip(cars,samples)):
        label=f"{c['road']} {c['x']},{c['z']}"
        y=c['y']=round(float(level[j,:8].mean()),5)
        if (not np.isfinite(road_floor[j]).all() or not np.isfinite(level[j]).all()
                or max(abs(level[j]-y))>.001 or max(abs(road_floor[j]-y))>.001):
            issues.append((label,'road support',np.unique(level[j]),np.unique(road_floor[j])))
        def check(k,msg,center,other,margin):
            gap=_separation(mid,rot,half,center,other)
            minimum[k]=min(minimum[k],gap)
            if gap<margin:
                issues.append((label,k,msg,round(gap,3)))
        for name,center,other,ext in obs:
            if np.all(abs(mid-center)<ext+4):
                check('prop',name,center,other,.12)
        for k,center,ext in crossing:
            check('zebra',k,center,np.diag(ext),1.)
        for a,b in paths:
            check('path',a,np.mean([a,b],axis=0),np.array([np.subtract(a,b)/2]),1.35)
        for center,r,h,_ in samples[:j]:
            check('vehicle',center,center,(r*h).T,.55)
    if issues:
        raise ValueError('Review before packing: '+str(issues))
    return cars,dict(clusters=len(QUEUES),vehicles=len(cars),kinds=dict(Counter(c['kind'] for c in cars)),
        tire_samples=len(cars)*8,road_samples=len(pts),crossings_and_bays=len(crossing),
        clearance_lower_bounds_m={k:round(v,4) for k,v in minimum.items()},
        max_tire_gap_m=float(np.max(abs(level[:,:8]-np.array([c['y'] for c in cars])[:,None]))))


def layout(scene):
    """Return car() arguments plus a road key, rejecting an invalid survey."""
    return _build(scene)[0]


def audit(scene):
    return _build(scene)[1]


if __name__=='__main__':
    print(json.dumps(audit(read('ultra_before')),indent=2))

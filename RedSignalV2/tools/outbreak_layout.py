"""Static incidents measured against the saved district. All headings are world yaw."""
from collections import Counter
import gzip
import json
import numpy as np
from studio_v2 import read
import ultra_traffic as streets
import navigation as nav
import roads
from apron_qa import floors
from verify_roads import surface_ok

RETIRE=['ZCYTbwOG','shJk6XBV','tRFkECj5','Y7OqGYtd']
# x, z, heading, vehicle type, paint, condition, open cab door (-1 L / 1 R)
# The rescue access and crossings remain clear. The denser incidents cluster at
# the two closed checkpoints, with individual breakdowns in quieter blocks.
INCIDENTS=[
 ('V17',[
  (-69.0,-137.50, 84,'van','ivory',1,-1),
  (-58.84,-137.35, 99,'sedan','green',2,0),
  (-53.40,-136.84, 65,'sedan','metal',3,0)]),
 ('M33',[
  (-43.57,-99.26, 8,'sedan','red',1,0),
  (-43.67,-94.06,-9,'taxi','yellow',3,0),
  (-43.52,-85.4,188,'van','white',2,0)]),
 ('M09',[
  (-34.8,-79.42,81,'van','green',2,0),
  (-28.95,-78.25,52,'sedan','blue',3,0),
  (-12.4,-77.26,-111,'sedan','ivory',1,-1)]),
 ('M06',[
  (-42.85,-66.4,-12,'taxi','yellow',1,-1),
  (-44.08,-60.32,48,'sedan','red',3,0),
  (-43.23,-28.9,6,'sedan','blue',1,-1),
  (-46.32,-16.63,16,'van','metal',2,0),
  (-43.1,-14.43,-7,'sedan','red',1,1),
  (-44.04,-9.7,-64,'sedan','ivory',3,0)]),
 ('M10',[
  (-35.91,-50.36,118,'van','metal',2,0),
  (10.48,-47.07,-79,'sedan','ivory',1,-1),
  (17.26,-49.95,71,'sedan','blue',3,0)]),
 ('M11',[
  (-35.2,18.35,-94,'sedan','dark',1,-1),
  (-27.20,16.55,-51,'sedan','red',3,0),
  (-22.54,17.92,-104,'van','white',2,0),
  (-16.52,17.08,-69,'taxi','yellow',2,-1),
  (-27.45,10.35,74,'van','green',2,0),
  (-22.33,11.6,32,'sedan','ivory',3,0),
  (-10.66,10.02,106,'sedan','blue',1,-1)]),
 ('M07',[
  (47.05,-68.4,15,'van','blue',2,0),
  (44.26,-63.88,-52,'sedan','white',3,0)]),
 ('M07',[
  (40.93,61.15,123,'sedan','blue',3,0),
  (38.88,66.89,173,'taxi','yellow',1,-1),
  (45.43,81.42,-24,'van','ivory',2,1)]),
 ('M12',[
  (5.6,53.95,-102,'van','green',1,1),
  (11.28,52.13,-153,'sedan','metal',3,0),
  (21.94,49.78,95,'sedan','ivory',2,0)]),
 ('M22',[
  (111.78,9.68,83,'van','white',1,0),
  (123.2,10.29,98,'sedan','blue',1,-1),
  (128.65,11.24,68,'taxi','yellow',2,0),
  (133.73,12.67,22,'sedan','metal',3,0),
  (130.67,16.66,111,'van','red',2,0),
  (125.22,17.78,83,'sedan','ivory',1,-1)]),
 ('V18',[
  (-165.92,-137.55,93,'van','metal',1,-1),
  (-160.63,-136.44,55,'sedan','ivory',3,0)]),
 ('V04',[
  (-65.76,157.13,-96,'sedan','red',1,-1),
  (-55.61,153.96,121,'sedan','white',2,0)]),
 ('V33',[
  (117.42,120.71,102,'van','green',1,0),
  (123.65,122.33,44,'sedan','metal',2,0)]),
 ('M10',[
  (65.8,-46.5,-97,'sedan','green',1,-1),
  (74.5,-48.13,-44,'sedan','red',3,0),
  (79.02,-47.12,-111,'van','ivory',2,0)]),
]

def physical(scene):
    return [e for e in scene if e['id'] not in RETIRE and not e['name'].startswith('RS46Traffic Queue')]

def _compute(scene):
    with gzip.open(nav.QA/'MoiNoiDuongVaVia/hinh-hoc-kiem-chung.json.gz') as f:
        archive=json.load(f)
    rs=roads.load_roads(nav.QA,archive)
    live={e['id']:e for e in nav.active_list(physical(scene))}
    match={i:s for i,s in archive['surfaces'].items() if surface_ok(s,live.get(i))}
    boxes,visual,presets,planes,_,_=nav.collect(live.values(),match)
    obs=list(streets._obstacles(live.values(),boxes,visual,presets))
    crossing=list(streets._reservations(rs))
    routes=streets._paths()
    # The V17 alignment pass moved the opposing ambulance lane to X -46.5.
    routes[-2]=[(-46.5,-132),(-46.5,-81.6)]
    paths=[(a,b) for path in routes for a,b in zip(path,path[1:])]
    groups=[]
    for k,batch in INCIDENTS:
        groups.append([dict(kind=kind,x=x,z=z,yaw=yaw,color=color,variant=(0,1,3,2)[damage],road=k,damage=damage,door=door)
           for x,z,yaw,kind,color,damage,door in batch])
    cars=sum(groups,[])
    samples=[]
    for c in cars:
        mid,rot,half,pts=streets._sample(c)
        half[0]=1.024
        # Collision check for open doors in addition to each complete body.
        parts=[(mid,rot,half)]
        if c['door']:
            # The van has a longer cab and a hinge further forward.
            center_z,half_z=(.55,1.07) if c['kind']=='van' else (.25,.765)
            parts.append((mid+rot@[1.35*c['door'],center_z],rot,np.array([.336,half_z])))
        samples.append((parts,pts))
    pts=np.concatenate([p for _,p in samples])
    level=floors((boxes,presets,planes),pts).reshape(len(cars),-1)
    # Validate against each named road, not just any floor at the same height.
    asphalt=np.empty_like(level)
    for key in sorted({c['road'] for c in cars}):
        rows=[j for j,c in enumerate(cars) if c['road']==key]
        ids=rs[key].mesh.split()
        source=([b for b in boxes if b[0] in ids],[],
                [p for i in ids if i in match for p in match[i]['topPlanes']])
        coords=np.concatenate([samples[j][1] for j in rows])
        asphalt[rows]=floors(source,coords).reshape(len(rows),-1)
    issues=[]
    minimum=dict(zebra=1e4,path=1e4,vehicle=1e4,prop=1e4,curb=1e4)
    for j,(c,(parts,_)) in enumerate(zip(cars,samples)):
        label=f"{c['road']} {c['x']},{c['z']}"
        y=c['y']=round(float(level[j,:8].mean()),5)
        r=rs[c['road']]
        idx=1 if r.axis=='X' else 0
        width=6 if c['road']=='M33' else r.width
        if (not np.isfinite(level[j]).all() or not np.isfinite(asphalt[j]).all()
                or max(abs(level[j]-y))>.001 or max(abs(asphalt[j]-y))>.001):
            issues.append((label,'road support',np.unique(level[j]),np.unique(asphalt[j])))
        for mid,rot,half in parts:
            def check(k,msg,center,other,margin):
                gap=streets._separation(mid,rot,half,center,other)
                minimum[k]=min(minimum[k],gap)
                if gap<margin:issues.append((label,k,msg,round(gap,3)))
            curb=width/2-abs(mid[idx]-r.center)-abs(rot[idx])@half
            minimum['curb']=min(minimum['curb'],float(curb))
            if curb<.12:issues.append((label,'curb',round(float(curb),3)))
            for name,center,other,ext in obs:
                if np.all(abs(mid-center)<ext+4):
                    check('prop',name,center,other,.12)
            for k,center,ext in crossing:
                if np.all(abs(mid-center)<ext+5):check('zebra',k,center,np.diag(ext),1.)
            for a,b in paths:
                check('path',a,np.mean([a,b],axis=0),np.array([np.subtract(a,b)/2]),1.35)
            for earlier,_ in samples[:j]:
                for center,r2,h in earlier:
                    check('vehicle',tuple(center),center,(r2*h).T,.14)
    report=dict(clusters=len(groups),vehicles=len(cars),kinds=dict(Counter(c['kind'] for c in cars)),
        damage=dict(Counter(c['damage'] for c in cars)),doors=sum(bool(c['door']) for c in cars),
        tire_samples=len(cars)*8,road_samples=len(pts),crossings_and_bays=len(crossing),
        clearance_lower_bounds_m={k:round(v,4) for k,v in minimum.items()},
        max_tire_gap_m=float(np.max(abs(level[:,:8]-np.array([c['y'] for c in cars])[:,None]))))
    return groups,report,issues

def plan(scene):
    groups,_,issues=_compute(scene)
    if issues:raise ValueError(str(issues))
    return groups

def audit(scene):
    _,report,issues=_compute(scene)
    if issues:raise ValueError(str(issues))
    return report


if __name__=='__main__':
    print(json.dumps(audit(read('outbreak_before')),indent=2))

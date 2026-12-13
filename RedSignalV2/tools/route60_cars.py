"""Additional traffic along the two routes from Rescue 07 to North Tower.

The census is by car centre. Reconcile all previous authored positions with
live body colliders before using their surveyed door swings and tyre tracks.
"""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

import all57_budget as budget
import density58_cars as prior
import geometry
import outbreak_cars
import round56_incidents as incidents
from geometry import Model, orient
from outbreak_fleet import refine, shared_uv
from route60_path import PATHS, section
from studio_v2 import read, write, D
from ultra_traffic import _separation
from ultra_views import data

KEY='RS60Fleet'
LAYOUT=[
    ('V17',[(-31.81,-137.16,81,'sedan','white',1,-1)]),
    ('M06',[(-43.53,-41.45,-7,'sedan','red',2,0),
            (-43.21,-22.96,7,'sedan','green',2,0)]),
    ('M10',[(-23.26,-47.23,-81,'van','blue',1,-1)]),
    ('M11',[(-34.02,10.56,62,'sedan','metal',3,0),
            (-9.52,18.24,-97,'taxi','yellow',1,-1)]),
    ('M12',[(.18,53.62,-67,'sedan','white',2,-1)])]

POSES=[
    ('carDepot',[-40.36,1.84,-139.83],[6,73,0]),
    ('carBridge',[-40.05,1.83,-36.56],[7,215,0]),
    ('carNorth',[-40.03,1.8,-28.23],[7,330,0]),
    ('carDelivery',[-30.16,1.76,-49.27],[7,73,0]),
    ('carWest',[-39.04,1.76,6.24],[8,50,0]),
    ('carCab',[-2.14,1.81,16.17],[7,286,0]),
    ('carPark',[-7.42,1.81,50.16],[8,65,0])]

def _survey(scene,expected):
    refs=set()
    for key in ('RS54Fleet','RS56District','RS58Fleet'):
        refs.update(ref for name,ref in read(key+'_lib')['meshes'].items()
                    if key!='RS56District' or name.startswith('Traffic'))
    measured=[]
    extra=[]
    for e in budget._visible(scene):
        p=e.get('position')
        if e.get('mesh') in refs:
            assert e['collidable'] and len(e['colliders'])%2==0
            for box in e['colliders'][::2]:
                measured.append(tuple(round(p[a]+box['position'][a],3) for a in 'xz'))
        if e.get('itemId') in (5,193) or e['name']=='Ambulance chassis':
            extra.append(dict(x=p['x'],z=p['z'],kind=e['name']))
    assert Counter(measured)==Counter((c['x'],c['z']) for c in expected)
    return expected+extra

def _counts(rows):
    counts=Counter(section(c['x'],c['z']) for c in rows)
    return {s:counts[s] for s in ('AB','BC','CD')} | {'total':len(rows)-counts[None]}

def _clearance(cars,issues):
    # Supplement the street survey with the Meridian escape route, raised
    # crossing, and uncollidable roadside clusters from both preceding passes.
    roads=data()[1]
    props=[(q['x'],q['z'],q['yaw'],.39,1.12) for q in read('density58_sites')]
    props.extend((x,z,90 if roads[k].axis=='X' else 0,.27,.58)
                 for k,x,z in read('all57_wear')['props'])
    tests=[('decoration',np.array([x,z]),(orient(yaw)[::2,::2]*[w,h]).T,.16)
           for x,z,yaw,w,h in props]
    tests.append(('raised_crossing',np.array([-7,52]),np.diag([3.83,4.46]),.65))
    for a,b in zip(PATHS[-1],PATHS[-1][1:]):
        tests.append(('park_path',np.mean([a,b],axis=0),np.array([np.subtract(a,b)/2]),1.5))
    minimum={}
    for c in cars:
        for mid,r,h in prior.car_parts(c):
            for name,p,shape,margin in tests:
                gap=_separation(mid,r,h,p,shape)
                minimum[name]=min(minimum.get(name,gap),gap)
                if gap<margin:issues.append((c['road'],name,p.tolist(),round(gap,5)))
    return {k:round(v,5) for k,v in minimum.items()}

def calculate(scene):
    bare=[e for e in scene if not e['name'].startswith((KEY+' ',prior.KEY+' '))]
    with patch.object(incidents,'LAYOUT',incidents.LAYOUT+prior.LAYOUT+LAYOUT):
        groups,report,issues=incidents.calculate(bare)
    baseline=_survey(scene,sum(groups[:-len(LAYOUT)],[]))
    additions=groups[-len(LAYOUT):]
    rows=sum(additions,[])
    counts=dict(before=_counts(baseline),added=_counts(rows),after=_counts(baseline+rows))
    assert counts['before']['total']*.25==counts['added']['total']==len(rows)
    assert all(counts['added'][k] for k in ('AB','BC','CD'))
    report.update(counts,city_before=len(baseline),city_after=len(baseline)+len(rows),
                  new_kinds=dict(Counter(c['kind'] for c in rows)),
                  new_doors=sum(bool(c['door']) for c in rows),
                  extra_clearance_m=_clearance(rows,issues))
    return additions,report,issues

def build(m,scene):
    groups,report,issues=calculate(scene)
    if issues:raise ValueError(issues)
    write('route60_car_placements',groups)
    uv=shared_uv()
    chips=0
    index=91
    with patch.object(outbreak_cars,'RESPONSE',{(-31.81,-137.16):-1,(.18,53.62):1}), \
         patch.object(outbreak_cars,'LUGGAGE',{(-23.26,-47.23):1}):
        for group in groups:
            pivot=np.mean([[c['x'],0,c['z']] for c in group],axis=0)
            m.group('Queue60'+group[0]['road'],pivot)
            for c in group:
                chips+=refine(m,c,index,uv)
                index+=1
            assert len(m.groups[m.k]['colliders'])==len(group)*2
    write('route60_car_checks',dict(report,shards=chips))
    return uv

def export(scene):
    m=Model()
    uv=build(m,scene)
    material=read('RS54Outbreak_lib')['material']
    assert all(row['material']==material for row in read('RS58Fleet'))
    store={}
    with TemporaryDirectory(prefix='route60_fleet_',dir=D) as tmp:
        temp=Path(tmp)
        with patch.object(geometry,'D',temp),patch.object(geometry,'write',store.__setitem__):
            m.save(KEY,atlas_fn=lambda *_:uv)
        stats,obj=prior.compact(temp/(KEY+'.obj'))
    path=D/(KEY+'.obj')
    path.write_text(obj,encoding='ascii')
    geometry.export(path,D/(KEY+'.fbx'))
    meta=[dict(q,material=material,triangles=stats[q['name']]['after']) for q in store[KEY]]
    write(KEY,meta)
    write('route60_car_budget',stats)
    return meta

if __name__=='__main__':
    print(sum(q['triangles'] for q in export(read('route60_before'))))

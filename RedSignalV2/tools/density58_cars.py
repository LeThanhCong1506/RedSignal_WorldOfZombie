"""Measured fleet expansion for RedSignal. Staging geometry only, no editor writes."""
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
from collections import Counter
from itertools import chain
import numpy as np

import geometry
from geometry import Model,orient
from studio_v2 import read,write,D
import outbreak_cars
from outbreak_fleet import refine,shared_uv
from outbreak_props import Frame
from round56_curb import stain
import round56_incidents
import ultra_traffic as streets
from all57_opt import enclosed,readobj
from ultra_views import data

KEY='RS58Fleet'
LAYOUT=[
 ('M06',[(-46.72,-65.7,162,'sedan','metal',2,0),(-46.56,-24.58,196,'sedan','green',3,1)]),
 ('M10',[(-12.16,-47.17,-103,'taxi','yellow',1,-1),(-6.47,-47.86,-67,'sedan','dark',3,0)]),
 ('M09',[(-65.81,-79.1,84,'sedan','blue',1,-1),(-60.34,-78.5,64,'van','ivory',2,0)]),
 ('M11',[(15.45,10.19,96,'sedan','metal',1,-1),(21.23,11.27,58,'van','green',3,0)]),
 ('M18',[(-125.86,9.86,85,'van','ivory',1,-1),(-120.8,10.97,39,'sedan','red',2,0)]),
 ('V04',[(-60.86,154.57,241,'taxi','yellow',3,0)]),
 ('V11',[(44.69,-117.36,12,'van','blue',1,-1),(44.97,-111.63,-21,'sedan','white',2,0)]),
 ('V26',[(-159.6,16.96,-76,'sedan','dark',1,1)]),
 ('V23',[(126.14,-76.62,-83,'sedan','green',3,0),(131.79,-77.1,-108,'taxi','yellow',2,-1)]),
 ('V33',[(128.84,122.88,104,'sedan','blue',1,-1)])]

# Survey from on the approach. Positions and yaw are in Craftland world axes.
POSES=[
    ('southBlock',[-45.76,1.83,-73.62],[7,7,0]),
    ('northBlock',[-50.9,1.84,-30.58],[6,47,0]),
    ('marketLine',[-20.84,1.86,-49.25],[8,81,0]),
    ('crossTown',[-71.45,1.83,-76.57],[7,107,0]),
    ('civicEast',[7.95,1.83,13.84],[6,108,0]),
    ('westGate',[-133.12,1.92,12.14],[5,102,0]),
    ('quayCab',[-75.71,1.81,154.18],[4,84,0]),
    ('eastDepot',[41.64,1.81,-125.22],[6,19,0]),
    ('westLine',[-170.13,1.82,14.11],[4,79,0]),
    ('officeRoad',[119.21,1.78,-79.76],[7,72,0]),
    ('parkLink',[134.75,1.8,120.57],[5,292,0])]


def car_parts(c):
    mid,rot,h,_=streets._sample(c)
    h[0]=1.024
    yield mid,rot,h
    if c['door']:
        z,v=(.55,1.07) if c['kind']=='van' else (.25,.765)
        yield mid+rot@[1.35*c['door'],z],rot,np.array([.336,v])


def calculate(scene):
    # The original 48 and 10 later models are included by the survey helper.
    # Remove installed car colliders from its obstacle pool, because it then
    # tests all body envelopes and open doors against one another.
    bare=[e for e in scene if not e['name'].startswith(KEY+' ')]
    with patch.object(round56_incidents,'LAYOUT',round56_incidents.LAYOUT+LAYOUT):
        groups,report,issues=round56_incidents.calculate(bare)
    rows=sum(groups[-len(LAYOUT):],[])
    assert len(rows)==17 and report['vehicles']==75
    roads=data()[1]
    trails=[]
    for k,x,z in read('all57_wear')['props']:
        t=orient(90 if roads[k].axis=='X' else 0)[::2,::2]
        trails.append((k,np.array([x,z]),(t*[.27,.58]).T))
    least=np.inf
    for c in rows:
        for mid,rot,h in car_parts(c):
            for tag,p,body in trails:
                gap=streets._separation(mid,rot,h,p,body)
                least=min(gap,least)
                if gap<.16:issues.append((c['road'],'prop',tag,gap))
    report.update(added=len(rows),new_kinds=dict(Counter(c['kind'] for c in rows)),
                  new_doors=sum(bool(c['door']) for c in rows),
                  trail_clearance_m=round(least,5))
    return groups,report,issues


def build(m,scene):
    groups,report,issues=calculate(scene)
    if issues:raise ValueError(issues)
    additions=groups[-len(LAYOUT):]
    write('density58_car_placements',additions)
    uv=shared_uv()
    index=73
    chips=0
    response={**outbreak_cars.RESPONSE,(15.45,10.19):1}
    luggage={**outbreak_cars.LUGGAGE,(-125.86,9.86):2,(44.69,-117.36):1}
    with patch.object(outbreak_cars,'RESPONSE',response),patch.object(outbreak_cars,'LUGGAGE',luggage):
        for group in additions:
            pivot=np.mean([[c['x'],0,c['z']] for c in group],axis=0)
            m.group('Pile'+group[0]['road'],pivot)
            for c in group:
                chips+=refine(m,c,index,uv)
                f=Frame(m,(c['x'],c['y'],c['z']),c['yaw'])
                if c['damage']>=2:
                    stain(f,.17*(-1 if index%2 else 1),1.214,.92,1.139,'slick' if c['damage']==2 else 'rub',852+index)
                index+=1
            assert len(m.groups[m.k]['colliders'])==2*len(group)
    report['shards']=chips
    write('density58_car_checks',report)
    return uv


def compact(src):
    # Hidden faces must be inside a verified oriented solid. Keep silhouettes,
    # normal seams and all UV boundaries. Weld only identical vertex attributes.
    verts,groups=readobj(src)
    lines=[];base=1;stats={}
    for name,tri in groups.items():
        keep=enclosed(verts[:,:3],tri)
        raw=verts[tri[keep]].reshape(-1,8)
        data,idx=np.unique(raw,axis=0,return_inverse=True)
        assert np.array_equal(raw,data[idx.ravel()])
        assert np.allclose(data[:,:3].min(0),verts[tri,:3].min(axis=(0,1)),rtol=0,atol=1e-6)
        assert np.allclose(data[:,:3].max(0),verts[tri,:3].max(axis=(0,1)),rtol=0,atol=1e-6)
        lines.append('o '+name)
        for u in data:
            lines.extend(('v %.6f %.6f %.6f'%tuple(u[:3]),'vt %.7f %.7f'%tuple(u[3:5]),'vn %.7f %.7f %.7f'%tuple(u[5:])))
        for t in idx.reshape(-1,3)+base:
            lines.append('f '+' '.join('/'.join([str(i)]*3) for i in t))
        base+=len(data)
        stats[name]=dict(before=len(tri),after=int(keep.sum()),source_verts=len(np.unique(tri)),final_verts=len(data))
    return stats,'\n'.join(lines)+'\n'


def export(scene):
    mesh=Model()
    uv=build(mesh,scene)
    mat=read('RS54Outbreak_lib')['material']
    ref=set(read('RS54Fleet_lib')['meshes'].values())
    assert {tuple(e['materials']) for e in scene if e.get('mesh') in ref}=={(mat,)}
    store={}
    with TemporaryDirectory(prefix='density58_car_',dir=D) as tmp:
        tmp=Path(tmp)
        with patch.object(geometry,'D',tmp),patch.object(geometry,'write',store.__setitem__):
            mesh.save(KEY,atlas_fn=lambda *_:uv)
        stats,obj=compact(tmp/(KEY+'.obj'))
    path=D/(KEY+'.obj')
    path.write_text(obj,encoding='ascii')
    geometry.export(path,D/(KEY+'.fbx'))
    meta=[dict(q,material=mat,triangles=stats[q['name']]['after']) for q in store[KEY]]
    write(KEY,meta)
    write('density58_car_budget',stats)
    print({k:sum(s[k] for s in stats.values()) for k in next(iter(stats.values()))},flush=True)
    return meta


if __name__=='__main__':
    export(read('density58_before'))

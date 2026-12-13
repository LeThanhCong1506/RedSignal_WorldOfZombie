"""Generate external staging only. Both material atlases are already in the project."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import sys
import geometry
from geometry import Model
from studio_v2 import read,write,D
from density58_cars import compact,shared_uv
import route60_crown as crown

BASE='route60_before'
PACKS={'RS60Skyline':'RS59Airbridge','RS60Fleet':'RS54Outbreak','RS60Curbs':'RS54Outbreak'}

def crown_uv(signs,*_):
    from finishes import PALETTE
    # Identical 5 px gutters and packing as in finishes.atlas and extraction59_build.atlas
    def tile(i,w,h,y0):
        a=(i%(2048//w))*w; b=y0+(i//(2048//w))*h
        return (a+5)/2048,1-(b+h-5)/2048,(a+w-5)/2048,1-(b+5)/2048
    uv={k:tile(i,256,256,0) for i,k in enumerate(PALETTE)}
    labels=read('RS59Airbridge_signs')
    for i,k in enumerate(signs):
        uv['sign'+str(i)]=tile(labels.index(list(k)),512,64,1024)
    return uv

def stage(m,key,atlas):
    assert (key in PACKS or key=='RS60Level') and not (D/(key+'_lib.json')).exists()
    records={}
    with TemporaryDirectory(prefix='route60_',dir=D) as root:
        with patch.object(geometry,'D',Path(root)),patch.object(geometry,'write',records.__setitem__):
            m.save(key,atlas_fn=atlas)
        stats,obj=compact(Path(root)/(key+'.obj'))
    path=D/(key+'.obj')
    path.write_text(obj,encoding='ascii')
    geometry.export(path,D/(key+'.fbx'))
    mat=read(PACKS.get(key,'RS54Outbreak')+'_lib')['material']
    meta=[dict(q,material=mat,triangles=stats[q['name']]['after']) for q in records[key]]
    assert not (D/(key+'.png')).exists() and all(e['triangles']>0 for e in meta)
    write(key,meta)
    write(key+'_budget',stats)
    print(key,{q['name']:q['triangles'] for q in meta},flush=True)

def build(steps):
    scene=read(BASE)
    if 'roof' in steps:
        model=Model()
        crown.build(model,scene)
        print('Crown preview',crown.preflight(scene))
        write('route60_delta',crown.changes(scene))
        stage(model,'RS60Skyline',crown_uv)
    if 'cars' in steps:
        import route60_cars as fleet
        assert not (D/'RS60Fleet_lib.json').exists()
        fleet.export(scene)
    if 'curbs' in steps:
        import route60_decor as decor
        cars=sum(read('route60_car_placements'),[])
        plan=decor.plan(scene,cars)
        write('route60_decor',plan)
        decor.check(scene,cars,plan)
        m=Model()
        decor.build(m,plan)
        assert not m.signs and not any(g['colliders'] for g in m.groups.values())
        stage(m,'RS60Curbs',lambda *_:shared_uv())

if __name__=='__main__':build(sys.argv[1:] or ['roof','cars','curbs'])

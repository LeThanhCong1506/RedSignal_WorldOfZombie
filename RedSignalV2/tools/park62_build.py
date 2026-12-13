"""Staged meshes and a narrowly scoped move of the occupied North Park tower."""
from studio_v2 import D,read,write,vec
from geometry import Model,export,xyz
from density58_cars import compact
from compact61_pack import emit
import park62_garden as garden
import park62_pad as pad
import numpy as np

BASE='park62_before'
KEY='RS62NorthPark'
MOVE=np.array((11.3,.08,23.6))
CORE={'Rescue tower plinth','Tower service shaft','RS35District C_Facade','RS53Quarter In53Tower'}
RETIRE={'Crown lantern','Tower crown canopy','Tower antenna','RS35District C_Observatory',
        'RS59Airbridge Rim59','RS60Skyline Crown60','RS60Skyline Pad60','RS55Sidewalk Shop54ParkEast',
        'RS61Blocks Block61_010','RS61Blocks Block61_030'}

def shifted(e):
    return dict(position=vec(*(np.array(xyz(e))+MOVE)))

def changes(scene):
    delta=garden.changes(scene)
    seen=set()
    for e in scene:
        name=e['name']
        if name in CORE or name.startswith('RS59Airbridge Lift59'):
            delta[e['id']]=shifted(e)
        elif name in RETIRE:delta[e['id']]=dict(ActiveSelf=False)
        else:continue
        assert e['ActiveSelf'] and not e.get('scripts') and name not in seen
        seen.add(name)
    assert len(delta)==24 and CORE|RETIRE<=seen
    assert not {e.get('parentId') for e in scene}.intersection(delta)
    assert not {'B7YNM5H1','cnPdPamN'}.intersection(e['id'] for e in scene)
    return delta

def recover_structure(m,scene):
    # The old optimisation pass grouped a lot at C with five belts at D.
    # Keep the exact slab at C, including its collider and original material.
    # Separate renderers also keep the two districts' culling bounds local.
    old={e['id']:e for e in read('compact61_before')}
    groups=read('RS61Blocks_sources')
    for group,out,label,count,origin in [
        ('Block61_010','Lot62','Inner city lot',1,(26,.013,34)),
        ('Block61_010','Belt62','Tower belt course',5,(25.3,18.08,107.6)),
        ('Block61_030','Legs62','Tower pilaster',4,(25.3,15.62,107.6))]:
        live=next(e for e in scene if e['name']=='RS61Blocks '+group)
        assert len(groups[group])==len(live['colliders'])==(6 if group=='Block61_010' else 16)
        material=live['materials'][0]
        m.group(out,origin,material)
        for i in groups[group]:
            e=old[i]
            if e['name'].startswith(label):
                assert e['materials']==[material]
                emit(m,e if out=='Lot62' else {**e,**shifted(e)})
            else:
                assert e['name'].startswith(('Tower crown gallery','Tower belt course','Inner city lot'))
        assert len(m.groups[out]['colliders'])==count

def assemble(scene):
    import park62_court
    m=Model()
    pad.build(m,scene)
    garden.build(m,scene)
    park62_court.build(m)
    recover_structure(m,scene)
    return m,changes(scene)

def build():
    assert not (D/(KEY+'_lib.json')).exists(),'Mounted geometry must be versioned'
    model,delta=assemble(read(BASE))
    write('park62_delta',delta)
    model.save(KEY,atlas_fn=garden.atlas)
    stats,data=compact(D/(KEY+'.obj'))
    src=D/(KEY+'_welded.obj')
    src.write_text(data,encoding='ascii')
    export(src,D/(KEY+'.fbx'))
    write(KEY,[dict(q,triangles=stats[q['name']]['after']) for q in read(KEY)])
    write('park62_cost',stats)
    print({k:sum(q[k] for q in stats.values()) for k in next(iter(stats.values()))},len(delta))
    for q in read(KEY):print(q['name'],q['triangles'],len(q['colliders']))
if __name__=='__main__':build()

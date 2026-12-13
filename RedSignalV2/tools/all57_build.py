"""Reproducible final pass, one atlas with districts batched in local space."""
import numpy as np
from geometry import Model,xyz
from studio_v2 import read,write,D
import all57_periphery,all57_joint,all57_rooms,all57_sides,all57_street,all57_surface

KEY='RS57Finish'
def groups(m):
    # Never attach skyline or physical pieces to mixed street meshes.
    for k,g in list(m.groups.items()):
        if not k.startswith(('Verge57','Rain57','Wall57')):continue
        x,y,z=xyz(g,'pos')
        a,b=[int(np.clip((v+200)//100,0,3)) for v in (x,z)]
        dest='Block57%d%d'%(a,b)
        assert not g['colliders'] and not g['material']
        m.group(dest,(100*a-150,0,100*b-150))
        shift=np.array([x,y,z])-m.p
        m.faces[dest].extend((vs+shift,uv,ns) for vs,uv,ns in m.faces.pop(k))
        del m.groups[k]
def build(scene):
    m=Model()
    for mod in (all57_periphery,all57_rooms,all57_sides,all57_joint,all57_street):
        mod.build(m,scene)
        print(mod.__name__,len(m.groups),flush=True)
    write('all57_groups',{k:sum(len(q[0])-2 for q in faces) for k,faces in m.faces.items()})
    groups(m)
    m.save(KEY,atlas_fn=all57_surface.provide(m))
if __name__=='__main__':
    if (D/'all57_pilot.json').exists():scene=read('all57_pilot')
    else:
        delta=read('all57_pilot_delta')
        scene=[dict(e,**delta.get(e['id'],{})) for e in read('all57_before')]
    build(scene)

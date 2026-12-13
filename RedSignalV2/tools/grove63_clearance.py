"""Sweep the final plant meshes against the authored path samples, including palm transforms."""
from collections import Counter,defaultdict
from math import floor
import numpy as np
from studio_v2 import read,write
from geometry import xyz,orient
from grove63_build import PALMS,GROUPS
from grove63_edge import revised
from grove63_palm import palm
from grove63_atlas import LEAVES,FIELDS
from park62_check import legs
from extraction59_qa import project

def sweep(scene):
    by={q['id']:q for q in scene}
    paths=[]
    for key,(path,offsets) in legs().items():
        for side in offsets:paths.append((key,project(path,side)))
    coords=np.vstack([a[:,[0,2,1]] for _,a in paths])
    labels=np.concatenate([np.full(len(a),k) for k,a in paths])
    grid=defaultdict(list)
    for i,(x,y,z) in enumerate(coords):grid[floor(x),floor(z)].append(i)
    grid={k:np.array(v) for k,v in grid.items()}
    m,_=revised()
    palm(m)
    min_height,max_height=coords[:,1].min(),coords[:,1].max()
    contacts=Counter()
    examples=[]
    def check(key,p):
        # Conservative bounds on the body at each path point, from knee to head.
        low=p.min(axis=0)-[.18,1.93,.18]
        high=p.max(axis=0)+[.18,-.40,.18]
        if low[1]>max_height or high[1]<min_height:return
        for x in range(floor(low[0]),floor(high[0])+1):
            for z in range(floor(low[2]),floor(high[2])+1):
                idx=grid.get((x,z))
                if idx is None:continue
                v=coords[idx]
                hits=idx[np.all((v>=low)&(v<=high),axis=1)]
                if hits.size:
                    contacts[key+' / '+labels[hits[0]]]+=1
                    if len(examples)<5:examples.append([key,coords[hits[0]].tolist(),p.mean(0).tolist()])
                    return
    for key in GROUPS+('Snag63',):
        origin=np.array(xyz(m.groups[key],'pos'))
        for vs,ink,_ in m.faces[key]:
            if ink in LEAVES or ink in FIELDS:check(key,vs+origin)
    for i in PALMS:
        parent=by[by[i]['parentId']]
        assert xyz(parent,'rotation')[::2]==(0,0)
        pos=xyz(parent)
        mat=orient(xyz(parent,'rotation')[1])@np.diag(xyz(parent,'scale'))
        for vs,_,_ in m.faces['Palm63']:check(i,vs@mat.T+pos)
    return dict(samples=len(coords),paths=len(paths),contacts=dict(contacts),examples=examples)
if __name__=='__main__':
    result=sweep(read('grove63_release'))
    print(result)
    write('grove63_sweep',result)
    assert not result['contacts']

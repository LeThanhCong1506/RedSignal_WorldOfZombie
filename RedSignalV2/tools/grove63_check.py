"""Park QA: unchanged geometry outside selected beds, plant clearance and route regression."""
import sys,math,json
from collections import Counter
import numpy as np
from geometry import xyz
from studio_v2 import D,read,write,vec
from publish import eq,unchanged
import park62_check as route
import grove63_build as src
from grove63_build import KEY,BASE,PALMS,GROUPS,observed
from density58_cars import readobj

def identify(base):
    original=observed(base)
    return {**{e['id']:k for k,e in original.items()},**{k:'Palm63' for k in PALMS}}

def changes(base,lib):
    targets=identify(base)
    patches={i:dict(mesh=lib['meshes'][name],materials=[lib['material']],modelOptimization=1)
                  for i,name in targets.items()}
    raised=next(e for e in base if e['id']=='IiDf0Rsb')
    assert eq(raised['position'],vec(25.15,.055,81.15)) and raised['itemId']==146
    # Same subgrade at .015 as the adjacent lawn palms. Sink the basal flare by 15 mm.
    patches[raised['id']]=dict(position=vec(25.15,0,81.15))
    return patches
def verify(scene,base,patches):
    by={e['id']:e for e in scene}
    assert len(by)==len(base)==len(scene)
    for a in base:
        e=by[a['id']]
        want={**a,**patches.get(a['id'],{})}
        assert unchanged(e,want) and eq(e,{k:want[k] for k in ('collidable','isTrigger','physicalLayer','modelOptimization') if k in want}),a['name']
    assert sum(len(by[i].get('colliders',[])) for i in patches)==59
    return len(by)
def geometry(edge=False):
    srcdata=read('grove63_stats')
    verts,groups=readobj(D/(KEY+'_welded.obj'))
    vv=verts[:,:3]*[-.01,.01,.01]
    assert np.isfinite(verts).all() and np.allclose(np.linalg.norm(verts[:,5:],axis=1),1,atol=.0001)
    assert np.all((verts[:,3:5]>=0)&(verts[:,3:5]<=1))
    rows={q['name']:q for q in read(KEY)}
    areas=[]
    if edge:
        from grove63_edge import REV,revised
        srcdata=read('grove63_edge')
        rows={**{q['name']:q for q in read(REV)},'Palm63':rows['Palm63']}
        v2,g2=readobj(D/(REV+'_welded.obj'))
        assert np.isfinite(v2).all() and np.allclose(np.linalg.norm(v2[:,5:],axis=1),1,atol=.0001)
        assert np.all((v2[:,3:5]>=0)&(v2[:,3:5]<=1))
        groups={**{k:t+len(vv) for k,t in g2.items()},'Palm63':groups['Palm63']}
        vv=np.concatenate([vv,v2[:,:3]*[-.01,.01,.01]])
    for name,t in groups.items():
        x=vv[t]
        a=np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1)
        assert np.all(a>1.e-8) and len(a)==rows[name]['triangles'],name
        areas.append(a.min()/2)
    from grove63_palm import CENTRE,EXTENT
    crown=vv[groups['Palm63']].reshape(-1,3)
    assert np.allclose(crown.min(axis=0),CENTRE-EXTENT,atol=.00001)
    assert np.allclose(crown.max(axis=0),CENTRE+EXTENT,atol=.00001)
    assert len(srcdata['beds'])==19 and len(srcdata['trees'])==12 and len(srcdata['palms'])==9
    # Visual QA also detects non-collidable leaves cutting through the walk.
    # Intersect samples through head and shoulder height along the main axis.
    from grove63_atlas import LEAVES,FIELDS
    from extraction59_qa import project
    walks=[]
    for k in ('Cross','Garden','Lobby'):
        for offset in (-.62,0,.62):
            arr=project(route.legs()[k][0],offset)[::2]
            walks.extend(arr.tolist())
    v=np.asarray(walks)
    contacts=Counter()
    model,_=revised() if edge else src.assemble(read(BASE))
    for g in (GROUPS+('Snag63',) if edge else GROUPS):
        origin=np.array(xyz(model.groups[g],'pos'))
        for p,ink,ns in model.faces[g]:
            if ink not in LEAVES and ink not in FIELDS:continue
            a,b=p.min(0)+origin,p.max(0)+origin
            if b[1]<.45 or a[1]>2.2:continue
            # Conservative candidate envelopes (including leaf tips).
            near=(v[:,0]>=a[0]-.135)&(v[:,0]<=b[0]+.135)&(v[:,1]>=a[2]-.135)&(v[:,1]<=b[2]+.135)
            if np.any(near&(v[:,2]+1.92>=a[1])&(v[:,2]+.38<=b[1])):contacts[g]+=1
    return dict(contact_faces=dict(contacts),stem_samples=len(walks),min_area=float(min(areas)),
                triangles={k:v['triangles'] for k,v in rows.items()},flowers=srcdata['flowers'])
def run(tag):
    base=read(BASE)
    report=geometry(tag in ('edge','release'))
    if tag not in ('dry','edge'):
        from park62_regression import audit
        s=read('grove63_'+tag)
        if tag=='release':
            from grove63_finish import confirm
            confirm(s)
        else:verify(s,base,changes(base,read(KEY+'_lib')))
        report['prior']=audit(s,base)
        report['trace']=route.test(s)
        assert not report['trace']['failed'] and not report['trace']['door_errors']
        print(report['prior']['geometry'])
    write('grove63_qa_'+tag,report)
    print({k:q for k,q in report.items() if k not in ('prior','trace')})
    assert not report['contact_faces']
    return report
if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else 'dry')

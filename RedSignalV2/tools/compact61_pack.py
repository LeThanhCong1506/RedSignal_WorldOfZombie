"""Preserve the world faces and physical boxes of static untextured architecture.

This module consumes Studio snapshots and can stage an FBX for Studio import.
It cannot modify the project. Run audit() to check without producing any files.
"""
from collections import defaultdict
import re
import numpy as np
from geometry import Model, xyz
import navigation as nav
from studio_v2 import D, read, write, vec

KEY='RS61Blocks'
PROTECTED=re.compile(
    r'antenna|beacon|breaker|shutter|lever|radio|switch|handset|mast|button|relay|sliding|'
    r'trigger|detector|isolator|latch|emitter|alarm|control|console|keycard|stretcher|'
    r'lantern|aerial|gate|signal|lamp block|tower crown canopy|duty|clipboard|\block\b|security',re.I)

def palette():
    colors=read('palette')
    if (D/'compact61_materials.json').is_file():
        colors.update(read('compact61_materials'))
    return {i:m for i,m in colors.items() if isinstance(m,dict)
            and m.get('id')==i and m.get('assetType')=='material'
            and m.get('shader',{}).get('name')=='BRMobile/UGC/DiffuseColor'
            and m.get('paramValue',{}).get('_MainTex',{}).get('Texture')==''
            and m['paramValue'].get('_Color',{}).get('a')==1
            and m['paramValue'].get('_CullMode')==2}

def candidates(scene,colors,skip):
    by={e['id']:e for e in scene}
    parents={e.get('parentId') for e in scene}
    for e in nav.active_list(scene):
        if 'Box001.' not in e.get('mesh','') or e['entityType']!='MeshEntity':continue
        if e['id'] in parents or e['id'] in skip or e.get('scripts') or not e.get('visible'):continue
        if len(e.get('materials',[]))!=1 or e['materials'][0] not in colors:continue
        if e['name'].startswith('Street tree bed'):continue # Referenced by the planting survey.
        if PROTECTED.search(e['name']) or any(e.get(k) for k in ('isTrigger','VisibilityLayer','physicalLayer')):continue
        if set(e['componentList'])-{'MeshRender','ColliderShape','Collider'}:continue
        if any(e.get('ecaProps',{}).values()):continue
        size=xyz(e,'scale')
        if min(size)<=0 or max(size)>55:continue
        boxes=e.get('colliders',[])
        if boxes:
            if len(boxes)!=1 or not e.get('collidable'):continue
            b=boxes[0]
            if b['colliderType']!='Box' or not b.get('enable',True):continue
            if xyz(b)!=(0,0,0) or xyz(b,'rotation')!=(0,0,0) or xyz(b,'size')!=(1,1,1):continue
        parent=by[e['parentId']]
        while parent['entityType']=='EmptyEntity':
            if (parent.get('scripts') or xyz(parent)!=(0,0,0) or
                xyz(parent,'rotation')!=(0,0,0) or xyz(parent,'scale')!=(1,1,1)):break
            parent=by[parent['parentId']]
        if parent['entityType']=='Scene':yield e

def clusters(src,span):
    """Merge nearest small groups first. Hard cap per local AABB and collider count."""
    items=[]
    for e in sorted(src,key=lambda e:e['id']):
        p=nav.v(e['position'])
        h=abs(nav.rotation(e['rotation']))@nav.v(e['scale'])/2
        items.append(([e],p-h,p+h,len(e.get('colliders',[]))))
    while True:
        # Vectorized all-pairs bounding dimensions. A large city block never
        # forces an entire street or an unrelated roof into a single renderer.
        low=np.array([g[1] for g in items])
        high=np.array([g[2] for g in items])
        boxes=np.array([g[3] for g in items])
        extent=np.maximum(high[:,None],high[None,:])-np.minimum(low[:,None],low[None,:])
        cost=np.linalg.norm(extent,axis=2)
        cost[np.tril_indices(len(items))]=np.inf
        cost[(extent.max(2)>span)|(boxes[:,None]+boxes[None,:]>24)]=np.inf
        i,j=np.unravel_index(np.argmin(cost),cost.shape)
        if not np.isfinite(cost[i,j]):break
        a,b=items[i],items[j]
        items[i]=(a[0]+b[0],np.minimum(a[1],b[1]),np.maximum(a[2],b[2]),a[3]+b[3])
        items.pop(j)
    return items

def emit(m,e):
    p,r,h=nav.v(e['position']),nav.rotation(e['rotation']),nav.v(e['scale'])/2
    for axis in range(3):
        j,k=(axis+1)%3,(axis+2)%3
        for sign in (-1,1):
            n=r[:,axis]*sign
            c=p+h[axis]*n
            u,v=r[:,j]*h[j]*sign,r[:,k]*h[k]
            m.quad([c-u-v,c+u-v,c+u+v,c-u+v],'solid',n)
            verts,_,normals=m.faces[m.k][-1]
            # Verify all four corners in source-local coordinates, unit
            # normal, handedness and signed offset, including pitched rails.
            local=(verts+m.p-p)@r
            assert np.allclose(abs(local),h,rtol=0,atol=1e-8)
            assert np.allclose(local[:,axis],sign*h[axis],rtol=0,atol=1e-8)
            assert np.allclose(normals,n,rtol=0,atol=1e-8)
    if e.get('colliders'):
        m.collision(p,2*h)
        m.groups[m.k]['colliders'][-1]['rotation']=vec(*(nav.v(e['rotation'])%360))

def assemble(scene,skip=(),minimum=3,span=72):
    colors=palette()
    src=defaultdict(list)
    for e in candidates(scene,colors,set(skip)):src[e['materials'][0]].append(e)
    model=Model()
    sources={}
    stats={}
    for mat,entities in sorted(src.items()):
        n=groups=0
        for g,lo,hi,boxes in clusters(entities,span):
            if len(g)<minimum:continue
            label='Block61_%03d'%len(sources)
            sources[label]=[e['id'] for e in g]
            model.group(label,(hi+lo)/2,mat)
            for e in g:emit(model,e)
            assert len(model.groups[label]['colliders'])==boxes
            n+=len(g)
            groups+=1
        if n:stats[colors[mat]['name']]=[n,groups]
    return model,sources,stats

def preview(scene,m,sources):
    retired=set(sum(sources.values(),[]))
    live=[{**e,'ActiveSelf':False} if e['id'] in retired else e for e in scene]
    for key,q in m.groups.items():
        live.append(dict(name=KEY+' '+key,id='test_'+key,position=q['pos'],entityType='MeshEntity',
                         scale=vec(1,1,1),rotation=vec(0,0,0),visible=True,ActiveSelf=True,
                         materials=[q['material']],collidable=bool(q['colliders']),colliders=q['colliders']))
    return live

def check(before,after,sources=None,rows=None):
    if sources is None:sources=read(KEY+'_sources')
    if rows is None:rows=read(KEY)
    old={e['id']:e for e in nav.active_list(before)}
    live={e['id']:e for e in nav.active_list(after)}
    groups={e['name'].removeprefix(KEY+' '):e for e in live.values() if e['name'].startswith(KEY+' ')}
    assert groups.keys()==sources.keys()=={q['name'] for q in rows}
    ids=sum(sources.values(),[])
    assert len(ids)==len(set(ids)) and not (set(ids)&live.keys())
    assert {i for i in ids}<={q['id'] for q in candidates(before,palette(),set())}
    colliders=0
    for row in rows:
        label=row['name']
        entity=groups[label]
        members=[old[i] for i in sources[label]]
        assert entity['visible'] and not entity.get('scripts')
        assert all(e['materials']==entity['materials']==[row['material']] for e in members)
        assert np.allclose(nav.v(entity['position']),nav.v(row['pos']),rtol=0,atol=.00008)
        assert np.allclose(nav.rotation(entity['rotation']),np.eye(3)) and xyz(entity,'scale')==(1,1,1)
        src=nav.collect(members,{})[0]
        out=nav.collect([entity],{})[0]
        assert len(src)==len(out)==len(row['colliders'])
        for a,b in zip(src,out,strict=True):
            for x,y in zip(a[3:],b[3:],strict=True):
                assert np.allclose(x,y,rtol=0,atol=.00008),(label,x,y)
        colliders+=len(src)
    return dict(sources=len(ids),groups=len(groups),reduction=len(ids)-len(groups),
                triangles=12*len(ids),preserved_colliders=colliders)

def audit(scene,**kw):
    m,sources,stats=assemble(scene,**kw)
    return dict(materials=stats,**check(scene,preview(scene,m,sources),sources,m.groups.values()))

def build(scene,**kw):
    if not __debug__: raise RuntimeError('Box and material checks must be enabled')
    assert not (D/(KEY+'_lib.json')).exists()
    m,sources,stats=assemble(scene,**kw)
    report=dict(materials=stats,**check(scene,preview(scene,m,sources),sources,m.groups.values()))
    assert report['groups'] and not m.signs
    m.save(KEY)
    assert sum(r['triangles'] for r in read(KEY))==report['triangles']
    write(KEY+'_sources',sources)
    write(KEY+'_audit',report)
    print(report,flush=True)
    return read(KEY)

if __name__=='__main__':
    print(audit(read('route60_release')))

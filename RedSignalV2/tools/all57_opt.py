"""Conservative static mesh optimization from procedural sources only.

Keep position, materials and collision. Remove triangles hidden inside opaque
rectangular solids and weld identical positions + normals + UVs per submesh.
"""
from pathlib import Path
import numpy as np
from geometry import D,read,write,export,xyz
from navigation import active_list
from collections import defaultdict
KEY='RS57Compact'
SETS=['RS53Quarter','RS54Fleet','RS54Outbreak','RS55Sidewalk','RS56District','RS56Returns','RS42Inside','RS46Street','RS52Register','RS43InteriorTrim','RS40Stair','RS39Meridian','RS35District']
def readobj(file):
    verts=[];uv=[];norm=[];groups={}
    for line in file.read_text().splitlines():
        k,*w=line.split()
        if k=='o':name=w[0];groups[name]=[]
        elif k=='v':verts.append([float(x) for x in w])
        elif k=='vt':uv.append([float(x) for x in w])
        elif k=='vn':norm.append([float(x) for x in w])
        elif k=='f':
            groups[name].append([int(x.split('/')[0])-1 for x in w])
    vs=np.column_stack((verts,uv,norm))
    return vs,{k:np.asarray(a) for k,a in groups.items()}

def enclosed(points,tris):
    # Geometry.Model.box emits six flat quads in paired order. Require eight
    # exact corners and 3 orthogonal pairs before treating any block as solid.
    n=len(tris)
    p=points[tris]
    lo=p.min(axis=1);hi=p.max(axis=1)
    keep=np.ones(n,dtype=bool)
    if n<12:return keep
    q=np.where((tris[:-1,1]+1==tris[:-1,0]) & (tris[:-1,0]+1==tris[1:,0]) & (tris[:-1,2]==tris[1:,2]))[0]
    bit=np.zeros(n,dtype=bool);bit[q]=True
    cand=np.where(np.logical_and.reduce([bit[i:n-11+i] for i in range(0,12,2)]))[0]
    if not len(cand):return keep
    area=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    normals=area/np.maximum(1e-12,np.linalg.norm(area,axis=1,keepdims=True))
    cand=cand[np.logical_and.reduce([(normals[cand+i]*normals[cand+i+2]).sum(axis=1)<-.999999 for i in (0,4,8)])]
    last=-1
    for j in cand:
        if j<last:continue
        b=p[j:j+12];center=b.mean(axis=(0,1))
        axes=normals[j:j+12:4]
        if np.max(abs(axes@axes.T-np.eye(3)))>.00001:continue
        loc=(b-center)@axes.T
        half=np.max(abs(loc),axis=(0,1))
        if min(half)<.0001 or np.max(abs(abs(loc)-half))>.00005:continue
        if np.min(np.einsum('ij,ij->i',b.mean(axis=1)-center,normals[j:j+12]))<=0:continue
        last=j+12
        inds=np.where(keep & np.all(lo>=b.min(axis=(0,1))-.00002,axis=1) & np.all(hi<=b.max(axis=(0,1))+.00002,axis=1))[0]
        inds=inds[(inds<j)|(inds>=j+12)]
        if not len(inds):continue
        # Slight outward offset includes opposing faces sharing an internal plane.
        local=((p[inds]-center)+normals[inds,None,:]*.00004)@axes.T
        keep[inds[np.max(abs(local)-half,axis=(1,2))<=.000015]]=False
    return keep

def build():
    bymesh=defaultdict(list)
    for e in active_list(read('all57_before')):
        if e.get('mesh'):bymesh[e['mesh']].append(e)
    mapping={};out=[];rows=[];idx=1
    for name in SETS:
        lib=read(name+'_lib')
        info={q['name']:q for q in read(name)}
        src,batches=readobj(D/(name+'.obj'))
        prev=0;end=0
        for sub,tris in batches.items():
            ref=info[sub]
            if len(tris)<310 or sub in ('Gate56East','RD_M06'):continue
            ids=bymesh[lib['meshes'][sub]]
            if len(ids)!=1:continue
            e=ids[0]
            if e.get('scripts') or any(c['colliderType']=='MeshCollider' for c in e.get('colliders',[])):continue
            if len(e['materials'])!=1 or len(tris)!=ref['triangles']:continue
            pts=src[:,:3]
            inds,local=np.unique(tris,return_inverse=True)
            p=pts[inds];local=local.reshape(tris.shape)
            keep=enclosed(p,local)
            if keep.all() or keep.sum()<1:continue
            if (1-keep.mean())<.04 or (~keep).sum()<35:continue
            raw=src[tris[keep]].reshape(-1,8)
            un,new=np.unique(raw,axis=0,return_inverse=True)
            verts=un[:,:3]*[-.01,.01,.01]
            if not np.allclose(verts.min(0),ref['low'],atol=.0005) or not np.allclose(verts.max(0),ref['high'],atol=.0005):continue
            k='Comp%03d'%len(rows)
            out.append('o '+k)
            for x,y,z,u,v,i,j,l in un:
                out.extend(('v %.6f %.6f %.6f'%(x,y,z),'vt %.7f %.7f'%(u,v),'vn %.7f %.7f %.7f'%(i,j,l)))
            for t in new.reshape(-1,3)+idx:out.append('f '+' '.join('/'.join([str(y)]*3) for y in t))
            idx+=len(un)
            assert np.array_equal(raw,un[new.ravel()])
            prev+=len(tris);end+=int(keep.sum())
            rows.append(dict(name=k,low=ref['low'],high=ref['high'],triangles=int(keep.sum())))
            mapping[e['id']]=dict(source=name,part=sub,key=k,before=len(tris),after=int(keep.sum()),source_vertices=len(inds),unique_vertices=len(un))
        print(name,prev,end,prev-end,flush=True)
    print('gain',len(rows),sum(e['before']-e['after'] for e in mapping.values()),flush=True)
    file=D/(KEY+'.obj')
    file.write_text('\n'.join(out)+'\n',encoding='ascii')
    export(file,D/(KEY+'.fbx'))
    write(KEY,rows);write(KEY+'_map',mapping)
if __name__=='__main__':build()

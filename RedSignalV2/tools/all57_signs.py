"""Rebuild only the M06 crossing poles with their original shared atlas.

Offline staging only. The returned FBX has one child called RD_M06. Use
patch() to prepare the two fields of the original entity that must change.
"""
import copy
import numpy as np

from studio_v2 import D, read, write
from geometry import Model, xyz
from publish import eq
from finishes import PALETTE
import streets
import navigation as nav
import all57_party as party

KEY='RS57M06'
TARGET='NEFo90dE'
GROUP='RD_M06'
ORIGINAL='RS35District'
POSTS=[(-40.72,-39.84,-40.93,-40.61,'oVFGFyKy'),
       (-49.28,-32.62,-49.16,-49.39,'vXsnaTjI')]
RISE=.50


def district_uv(labels,path):
    """Same packing as finishes.atlas, with no texture generation."""
    assert [list(l) for l in labels]==read(ORIGINAL+'_signs')
    def rect(i,w,h,y0):
        x=i%(2048//w)*w
        y=y0+i//(2048//w)*h
        return (x+5)/2048,1-(y+h-5)/2048,(x+w-5)/2048,1-(y+5)/2048
    uv={k:rect(i,256,256,0) for i,k in enumerate(PALETTE)}
    uv.update({'sign'+str(i):rect(i,512,64,1024) for i in range(len(labels))})
    return uv


def _source(scene):
    q=next(g for g in read(ORIGINAL) if g['name']==GROUP)
    ref=read(ORIGINAL+'_lib')
    e=next(e for e in nav.active_list(scene) if e['id']==TARGET)
    assert e['name']==ORIGINAL+' '+GROUP and e['mesh']==ref['meshes'][GROUP]
    assert e['materials']==[ref['material']] and e['visible'] and e['collidable']
    assert eq(e['colliders'],q['colliders']) and all(c['enable'] for c in e['colliders'])
    assert eq(e['position'],q['pos']) and xyz(e,'rotation')==(0,0,0) and xyz(e,'scale')==(1,1,1)
    model=Model()
    model.signs=list(map(tuple,read(ORIGINAL+'_signs')))
    streets.checkpoint(model)
    assert list(model.groups)==[GROUP] and eq(q,model.groups[GROUP])
    vertices=np.vstack([p for p,k,n in model.faces[GROUP]])
    assert np.allclose(vertices.min(axis=0),q['low']) and np.allclose(vertices.max(axis=0),q['high'])
    assert sum(len(p)-2 for p,k,n in model.faces[GROUP])==q['triangles']
    return model


def _update(model,scene):
    """Translate every vertex in each pole assembly, including both sign faces.

    The pavement is 1.68 m wide. Offset each board toward the pavement so
    its edge stays inside the curb line and its lower rim clears the avatar.
    """
    group=model.groups[GROUP]
    poses={q['id']:q for q in nav.active_list(scene)}
    left=len(model.faces[GROUP])
    receipts=[]
    for ci,(old_x,z,x,board_x,support) in enumerate(POSTS,2):
        col=group['colliders'][ci]
        assert np.allclose(nav.v(col['position'])+model.p,[old_x,1.36,z])
        pole=[];board=[];sign=[]
        for v,key,normal in model.faces[GROUP]:
            w=v+model.p
            if np.max(abs(w[:,0]-old_x))>.373 or np.max(abs(w[:,2]-z))>.047:
                continue
            if key=='chrome':
                pole.append(v)
                v[:,0]+=x-old_x
                v[w[:,1]>1,1]+=RISE
            else:
                if key=='metal':
                    board.append(v)
                else:
                    assert key.startswith('sign') and model.signs[int(key[4:])][0]=='PED|XING'
                    sign.append(v)
                v[:,0]+=board_x-old_x
                v[:,1]+=RISE
        assert (len(pole),len(board),len(sign))==(18,6,1)
        left-=len(pole)+len(board)+len(sign)
        vv=np.vstack(pole)+model.p
        vv_min=vv.min(axis=0);vv_max=vv.max(axis=0)
        center=(vv_min+vv_max)/2
        assert np.allclose(center[[0,2]],[x,z])
        col['position']=dict(zip('xyz',(center-model.p).tolist()))
        col['size']['y']=float(vv_max[1]-vv_min[1])
        half=nav.v(col['size'])/2
        assert np.all(abs(vv-center)<=half+1e-8)
        bb=np.vstack(board)+model.p
        b0,b1=bb.min(axis=0),bb.max(axis=0)
        assert np.allclose((b0+b1)/2,[board_x,2.255+RISE,z])
        assert b0[0]<vv_min[0]<vv_max[0]<b1[0] and b0[1]<vv_max[1]<b1[1]
        ss=np.vstack(sign)+model.p
        assert np.allclose((ss.min(axis=0)+ss.max(axis=0))[:2]/2,[board_x,2.255+RISE])
        assert np.allclose(abs(ss[:,2]-z),.046)
        deck=poses[support]
        assert deck['collidable'] and len(deck['colliders'])==1
        slab=deck['colliders'][0]
        assert slab['enable'] and slab['colliderType']=='Box'
        assert np.allclose(nav.v(slab['position']),0) and np.allclose(nav.v(slab['size']),1)
        assert np.allclose(abs(nav.rotation(deck['rotation'])@nav.rotation(slab['rotation'])),np.eye(3))
        c=nav.v(deck['position']);h=nav.v(deck['scale'])/2
        assert abs(c[1]+h[1]-vv_min[1])<.0005
        pad=h[[0,2]]-abs(center-c)[[0,2]]-half[[0,2]]
        board_pad=(h[0]-np.max(abs(bb[:,0]-c[0])))
        headroom=b0[1]-c[1]-h[1]
        assert min(pad)>.02 and board_pad>.015 and headroom>2.2
        receipts.append(dict(collider=ci,old_x=old_x,pole_x=x,board_x=board_x,z=z,
            support=support,foot_margin_m=round(float(min(pad)),5),
            board_margin_m=round(float(board_pad),5),board_clear_m=round(float(headroom),5),
            pole_low=vv_min.round(6).tolist(),pole_high=vv_max.round(6).tolist(),
            board_low=b0.round(6).tolist(),board_high=b1.round(6).tolist()))
    return dict(posts=receipts,unchanged_faces=left)


def patch(lib):
    g,=read(KEY)
    assert g['name']==GROUP and list(lib['meshes'])==[GROUP]
    return dict(mesh=lib['meshes'][GROUP],colliders=g['colliders'])


def compare_staged():
    """Check the original procedural export against the final pre-FBX stream."""
    from all57_opt import readobj
    def triangles(file):
        vertices,indices=readobj(D/(file+'.obj'))
        return vertices[indices[GROUP]]
    before=triangles(ORIGINAL)
    after=triangles(KEY)
    assert before.shape==after.shape and np.array_equal(before[:,:,3:],after[:,:,3:])
    changed=np.any(abs(after[:,:,:3]-before[:,:,:3])>1.e-6,axis=(1,2))
    # The authoring OBJ is in centimetres with a mirrored X axis.
    old=before[changed,:,:3]*np.array([-.01,.01,.01])+[-45,0,-33]
    near=np.zeros(len(old),dtype=bool)
    for x,z,*rest in POSTS:
        near|=(np.max(abs(old[:,:,0]-x),axis=1)<=.373)&(np.max(abs(old[:,:,2]-z),axis=1)<=.047)
    assert near.all() and len(old)==76
    return dict(triangles=len(before),moved_triangles=len(old),
                retained_triangles=len(before)-len(old),uv_equal=True,normals_equal=True)


def validate(scene):
    """Apply after the mounted entity has been read back by Studio."""
    e=next(q for q in nav.active_list(scene) if q['id']==TARGET)
    assert eq(e,patch(read(KEY+'_lib'))) and e['materials']==[read(ORIGINAL+'_lib')['material']]
    assert all(c['enable'] for c in e['colliders']) and e['visible'] and e['collidable']
    return _check_paths(scene)


def _check_paths(scene):
    result=party.audit(scene,include_option=False)
    for route in result['routes'].values():
        assert all(t['clear'] for t in route['trials'].values()),route['lanes']
    return result


def build(scene):
    model=_source(scene)
    old=copy.deepcopy(model)
    audit=_update(model,scene)
    assert model.signs==old.signs and model.groups[GROUP]['colliders'][:2]==old.groups[GROUP]['colliders'][:2]
    changed=0
    for (p,key,n),(q,key2,n2) in zip(model.faces[GROUP],old.faces[GROUP],strict=True):
        assert key==key2 and np.array_equal(n,n2)
        changed+=not np.array_equal(p,q)
    assert changed==50
    preview=copy.deepcopy(scene)
    next(e for e in preview if e['id']==TARGET)['colliders']=model.groups[GROUP]['colliders']
    projected=_check_paths(preview)
    if (D/(KEY+'_lib.json')).is_file():
        raise ValueError('An import already exists. Use validate(scene) instead of rebuilding.')
    assert not (D/(KEY+'.png')).exists()
    model.save(KEY,atlas_fn=district_uv)
    g=model.groups[GROUP]
    orig=next(g for g in read(ORIGINAL) if g['name']==GROUP)
    assert eq(g['low'],orig['low']) and np.allclose(g['high'],np.array(orig['high'])+[0,RISE,0])
    assert g['triangles']==orig['triangles'] and not (D/(KEY+'.png')).exists()
    write('all57_signs_projected',dict(**audit,changed_faces=changed,triangles=g['triangles'],
                                       projected=projected))
    return audit


if __name__=='__main__':
    print(build(read('all57_before')))

"""Offline curb closure on the avenue, east of the shortened slab.

One L-shaped rendered surface, with two non-overlapping rectangular boxes.
Call build(model, scene) before exporting the shared pack, and audit(scene)
again on the saved Studio inventory. The centreline is not modified here.
"""
from collections import Counter
import numpy as np
import navigation as nav
import ultra_edges as edges
from all57_collision import JOINT
from publish import eq
from studio_v2 import vec


GROUP='Curb57'
PIVOT=(-6.055,0.,-33.)
FRONT='sERqvyGh'
CAP='Htbs8NnB'
TOP=.209
BASE=-.001
WEST,EAST=-6.11,-6.
TURN=-6.059581
SOUTH,CUT,NORTH=-43.,-23.996666,-23.
RECTANGLES=[(WEST,TURN,SOUTH,CUT),(WEST,EAST,CUT,NORTH)]


def _box(x0,x1,z0,z1):
    return ((x0+x1)/2,(BASE+TOP)/2,(z0+z1)/2),(x1-x0,TOP-BASE,z1-z0)


def _intersects(poly,r):
    """Conservative bounds including unprofiled meshes. Ignore touching edges."""
    x,z=np.array(poly).T
    a,b,c,d=r
    return min(x.max(),b)-max(x.min(),a)>1.e-6 and min(z.max(),d)-max(z.min(),c)>1.e-6


def _survey(scene,expected):
    live,parts,_=edges._inventory(scene)
    matches=[q for q in live.values() if q['name'].split()[-1:]==[GROUP]]
    if len(matches)!=expected:
        raise ValueError(f'Expected {expected} active {GROUP} group(s)')
    key=matches[0]['id'] if matches else None
    overlap={ident for kind,ident,p,plane in parts if ident!=key and
             any(_intersects(p,r) for r in RECTANGLES)}
    if overlap:
        raise ValueError('Check curb envelope against '+str([live[q]['name'] for q in overlap]))
    # Sample support at the two seams against the confirmed neighboring surfaces.
    def heights(owner,x,z):
        pts=np.column_stack(np.broadcast_arrays(x,z))
        h=nav.deck(pts,[(p,g) for k,i,p,g in parts if i==owner])
        assert np.isfinite(h).all(),owner
        return h
    # Immediately before the N5 edit the slab overlaps its neighbor but the
    # lip is at exactly the same height across this range.
    side=heights(JOINT,WEST,np.linspace(SOUTH,NORTH,401))
    cap=heights(CAP,np.linspace(WEST,EAST,23),NORTH)
    front=heights(FRONT,TURN,np.linspace(SOUTH,CUT,382))
    assert max(abs(side-TOP))<1.e-5 and max(abs(cap-TOP))<1.e-5
    assert np.max(abs(front-TOP))<.14
    result=dict(rectangles_xz=RECTANGLES,top_m=TOP,
                area_m2=round(sum((b-a)*(d-c) for a,b,c,d in RECTANGLES),6),
                max_west_seam_m=round(float(max(abs(side-TOP))),6),
                max_north_seam_m=round(float(max(abs(cap-TOP))),6),
                max_frontage_curb_m=round(float(max(abs(front-TOP))),6),
                no_overlap_detected=True,adjacent_samples=len(side)+len(cap)+len(front))
    if not matches:
        return result
    e=matches[0]
    assert e['collidable'] and e['visible'] and not e.get('isTrigger')
    assert eq(e['position'],vec(*PIVOT)) and np.allclose(nav.v(e['scale']),1)
    assert np.allclose(nav.rotation(e['rotation']),np.eye(3))
    assert len(e['colliders'])==2
    tested=0
    for r,collider in zip(RECTANGLES,e['colliders']):
        p,s=_box(*r)
        assert collider['enable'] and collider['colliderType']=='Box'
        assert np.allclose(nav.v(collider['position'])+PIVOT,p,rtol=0,atol=2.e-5)
        assert np.allclose(nav.v(collider['size']),s,rtol=0,atol=2.e-5)
        assert np.allclose(nav.rotation(collider['rotation']),np.eye(3))
        x0,x1,z0,z1=r
        x,z=np.meshgrid(np.linspace(x0+.0001,x1-.0001,7),
                        np.linspace(z0+.0001,z1-.0001,int(np.ceil((z1-z0)*20))+1))
        assert np.allclose(heights(key,x.ravel(),z.ravel()),TOP,atol=2.e-5,rtol=0)
        tested+=x.size
    result.update(entity=key,box_samples=tested)
    return result


def build(m,scene):
    result=_survey(scene,0)
    assert GROUP not in m.groups
    m.group(GROUP,PIVOT)
    for r in RECTANGLES:
        m.collision(*_box(*r))
    # Split the elbow into three tiles and omit the shared vertical faces.
    # The resulting shell has no T-junctions or overlapping internal faces.
    for x0,x1,z0,z1 in (RECTANGLES[0],(WEST,TURN,CUT,NORTH),(TURN,EAST,CUT,NORTH)):
        for y,ny in ((BASE,-1),(TOP,1)):
            m.quad([(x0,y,z0),(x0,y,z1),(x1,y,z1),(x1,y,z0)],'concrete',out=(0,ny,0))
    path=[(WEST,SOUTH),(WEST,CUT),(WEST,NORTH),(TURN,NORTH),
          (EAST,NORTH),(EAST,CUT),(TURN,CUT),(TURN,SOUTH)]
    for (a,b),(x,z) in zip(path,path[1:]+path[:1]):
        m.quad([(a,BASE,b),(x,BASE,z),(x,TOP,z),(a,TOP,b)],'concrete',out=(b-z,0,x-a))
    faces=m.faces[GROUP]
    assert len(faces)==14
    directed=Counter((tuple(a),tuple(b)) for p,k,n in faces
                     for a,b in zip(p,np.roll(p,-1,axis=0)))
    assert all(count==directed[(b,a)]==1 for (a,b),count in directed.items())
    top_area=sum(np.linalg.norm(np.cross(p[1]-p[0],p[3]-p[0]))
                 for p,k,n in faces if n[0][1]>.99)
    assert abs(top_area-result['area_m2'])<1.e-6
    result.update(triangles=len(faces)*2,boxes=2,closed_shell=True)
    return result


def audit(scene):
    return _survey(scene,1)

"""Rescue D2 above the park. All points refer to the Studio scene, in metres.

The earlier south balcony and the arena stay intact. A new transfer truss
takes the load to the tower piers. The deck clears the old raised edge
lights and meets the ring at the lip of a shallow inclined threshold.
"""
from math import atan, sin, cos, pi, hypot, degrees
import numpy as np
from geometry import Model, orient, xyz
from studio_v2 import vec

X=14.0
RING=33.50
TOP=33.64
JOIN=84-11.4*cos(pi/8)
Z=JOIN-8.
RISE=TOP-RING
HALF=8.
LABEL='D2'

def changes(scene):
    ring=next(e for e in scene if e['name'].endswith(' C_Observatory') and e.get('ActiveSelf',True))
    assert len(ring['colliders'])==17 and np.allclose(xyz(ring),[X,33,84])
    assert ring['collidable'] and ring['visible']
    return {}


def walks():
    return [[(X,RING,76.45),(X,RING,JOIN+1),(X,TOP,JOIN),(X,TOP,Z)]]


def views():
    return [
        ('padNorth',[14,35.10,76.6],[13,180,0]),
        ('padHigh',[14,60.5,65.47],[89.99,0,0]),
        ('padOrbit',[-6,44,50],[20,49,0]),
        ('padBack',[14,35.24,59.18],[8,0,0]),
        ('padTruss',[28.5,24.4,47.2],[344,327,0]),
        ('padJoin',[13.3,35.1,75.5],[26,165,0]),
        ('padCorner',[21.15,35.24,58.5],[9,316,0]),
    ]


def _girder(m,a,b,size,key):
    """Square hollow-section silhouette with rectangular web and end grain."""
    a,b=np.asarray(a),np.asarray(b)
    d=b-a
    v=np.cross(d,(0,1,0))
    v=v*(size/2/np.linalg.norm(v))
    w=np.cross(d,v)
    w=w*(size/2/np.linalg.norm(w))
    offsets=(v+w,v-w,-v-w,-v+w)
    for j,p in enumerate(offsets):
        q=offsets[j-1]
        m.quad([a+p,a+q,b+q,b+p],key,out=p+q)
    for origin,n in ((a,-d),(b,d)):
        m.quad([origin+p for p in offsets],key,out=n)


def _under(m):
    # Soffit panels, main lattice, side returns and visible load paths to piers.
    m.group('Pad59Frame',(X,29,Z+7))
    m.box((X,TOP-.43,Z),(15.98,.54,15.98),'dark')
    for x in (-7.65,-3.70,0,3.70,7.65):
        m.box((X+x,TOP-.715,Z),(.27,.27,15.99),'metal')
    for x in (-5.60,5.60):
        first=np.array((X+x,22.26,78.03))
        last=np.array((X+x*1.318,TOP-.80,Z-7.65))
        m.box(first,(1.04,1.16,.56),'metal')
        m.box((first[0],first[1],77.725),(.74,.85,.06),'amber')
        _girder(m,first,last,.402,'metal')
        _girder(m,(X+x,TOP-.792,Z+7.85),last,.33,'chrome')
        for i in range(4):
            pillar=first+(last-first)*(.292+.158*i)
            front=last.copy()
            front[2]=pillar[2]-1.50
            rear=front+(0,0,3.)
            for tip in (front,rear):
                u=(tip[2]-last[2])/(Z+7.85-last[2])
                tip[0]=last[0]+u*(X+x-last[0])
                _girder(m,pillar,tip,.18,'metal')
            if x>0:
                _girder(m,pillar,2*np.array([X,pillar[1],pillar[2]])-pillar,.20,'dark')
            m.box(pillar,(.45,.55,.45),'chrome')
    for j in range(8):
        z=Z-7.01+j*2.0
        m.box((X,TOP-.745,z),(15.94,.30,.22),'metal')
        if j%2==0:
            for s in (-1,1):
                m.box((X+s*3.13,TOP-.91,z),(1.24,.07,.13),'lamp')


def _slab(m):
    m.group('Pad59Deck',(X,TOP,Z))
    m.box((X,TOP-.141,Z),(16,.282,16),'asphalt')
    m.collision((X,TOP-.423,Z),(16,.846,16))
    # Sloped visual plate and physics use the same four end vertices.
    width=7.78
    t=atan(RISE)
    p=(X,.5*(RING+TOP)-.04*cos(t),JOIN+.5-.04*sin(t))
    m.collision(p,(width,.08,hypot(1.,RISE)))
    m.groups[m.k]['colliders'][-1]['rotation']=vec(degrees(t),0,0)
    def wedge(u,v,d0,d1,h,ink):
        def a(x,d):
            return (X+x,TOP-d*RISE+h,JOIN+d)
        m.quad([a(u,d0),a(u,d1),a(v,d1),a(v,d0)],ink,(0,1,0))
    wedge(-width/2,width/2,0,1.,0,'metal')
    wedge(-3.61,3.61,.07,.93,.003,'grid')
    for s in (-1,1):
        wedge(s*3.61,s*3.88,.012,.988,.005,'warning')
        wedge(s*1.43,s*1.52,.02,.98,.006,'yellow')
    for i in (0,1):
        m.box((X,TOP-i*RISE+.001,JOIN+i),(width,.014,.039),'chrome')
    # Panel joints are narrow so running footsteps and rotor marks read separately.
    def mark(x,z,w,d,ink,y=.004,yaw=0):
        u,v=orient(yaw)[:,0]*w*.5,orient(yaw)[:,2]*d*.5
        c=np.array((X+x,TOP+y,Z+z))
        m.quad([c-u-v,c-u+v,c+u+v,c+u-v],ink,(0,1,0))
    def arc(a,b,r0,r1,h,ink):
        def pt(t,r):
            return (X+r*sin(t),TOP+h,Z+r*cos(t))
        m.quad([pt(a,r0),pt(b,r0),pt(b,r1),pt(a,r1)],ink,(0,1,0))
    for j in range(-3,4):
        mark(j*2,0,.018,15.88,'rubber',.002)
        mark(0,j*2,15.88,.018,'black',.0023)
        for k in (-3,3):
            mark(j*2,k*2,.123,.127,'metal',.003)
            mark(j*2,k*2,.057,.063,'black',.0034)
    for i in range(64):
        a,b=pi*i/32,pi*(i+1)/32
        arc(a,b,4.77,5.19,.005,'black')
        arc(a,b,4.848,5.112,.008,'yellow')
        if i%4!=1:
            arc(a,b,6.64,6.75,.007,'white')
    for s in (-1,1):
        mark(s*2.21,.05,.24,4.87,'black',.004)
        mark(s*2.21,.34,.084,4.83,'dark',.005)
        for j in range(3):
            mark(s*2.32,.61+j*.72,.055,.74,'rubber',.006,5*s)
        for k in (-1,1):
            # Four flush mooring eyes outside the painted H.
            x,z=s*4.59,k*3.72
            mark(x,z,.392,.392,'metal',.004)
            mark(x,z,.281,.281,'black',.006)
            mark(x,z,.043,.224,'chrome',.008)
    for h,pad,ink in ((.006,.18,'black'),(.009,0,'white')):
        for s in (-1,1):
            mark(s*1.21,0,.643+pad,4.81+pad,ink,h)
        mark(0,0,1.91+pad,.677+pad,ink,h+.0006)
    for i in range(4):
        turn=orient(i*90)
        def edge(u,v,w,d,ink,h=.005):
            x,_,z=turn@[u,0,v]
            mark(x,z,w,d,ink,h,i*90)
        edge(0,7.29,14.73,.15,'white')
        edge(0,7.71,15.83,.29,'grid')
        for side in (-1,1):
            edge(side*7.52,7.70,.82,.34,'warning',.007)
            edge(side*7.15,6.71,.13,1.25,'white',.008)
            edge(side*6.71,7.14,1.25,.13,'white',.0082)
            for l in range(3):
                edge(side*(.7+.50*l),5.85,.275,.086,'yellow',.008)
        for d in (5.63,6.04):
            for side in (-1,1):
                x,_,z=turn@[side*.24,0,d]
                mark(x,z,.62,.125,'white',.009,i*90-side*32)
    # Painted identity read from the ring. Vectors account for the rotated top face.
    def plate(x,z,w,d,turn):
        sig=(LABEL,round(w/d,1),'navy')
        if sig not in m.signs:m.signs.append(sig)
        c=np.array((X+x,TOP+.013,Z+z))
        u,v=orient(turn)[:,0]*w*.5,orient(turn)[:,2]*(-d*.5)
        m.quad([c+u-v,c-u-v,c-u+v,c+u+v],'sign'+str(m.signs.index(sig)),(0,1,0))
    for s in (-1,1):
        plate(s*5.55,s*5.76,1.91,.90,0 if s>0 else 180)


def _edge(m):
    m.group('Pad59Light',(X,TOP-.20,Z))
    for j in range(4):
        mat=orient(j*90)
        def pt(x,h,d):
            return np.array([X,TOP,Z])+mat@[x,h,d]
        def b(x,h,d,w,r,t,k):
            m.box(pt(x,h,d),(w,r,t),k,j*90)
            # Grounded marker bases and recessed fascia panels touch
            # the supporting layer. Cull only their bonded faces.
            if h>0 and d<8:
                del m.faces[m.k][-4]
            elif d>8.05 and d<8.25 and d-t*.5<=8.085:
                del m.faces[m.k][-2]
        b(0,-.491,8.0,16,.903,.116,'metal')
        b(0,-.506,8.066,15.94,.49,.036,'dark')
        b(0,-.84,8.093,16,.086,.106,'amber')
        # Net lattice outside landing surface. Open the tower side for a flush link.
        for s in (-1,1):
            a=4.52 if j==0 else 0
            w=8-a
            cx=s*(8+a)/2
            b(cx,-.297,8.58,w,.066,1.10,'grid')
            b(cx,-.275,9.12,w,.094,.09,'metal')
            b(cx,-.265,8.56,w,.08,.055,'dark')
            for i in range(1 if j==0 else 3):
                p=a+w*i/(1 if j==0 else 3)
                if p==0 and s<0:continue
                b(s*p,-.265,8.586,.078,.096,1.168,'chrome')
                _girder(m,pt(s*p,-.894,8.036),pt(s*p,-.277,9.052),.063,'metal')
            b(s*7.956,-.265,8.586,.086,.096,1.168,'amber')
            for p in (3.96,6.76):
                b(s*p,-.526,8.103,1.79,.13,.058,'lamp')
            for p in (2.18,5.31,7.81):
                b(s*p,-.509,8.12,.09,.646,.125,'chrome')
        if j!=0:
            b(0,-.562,8.103,3.56,.64,.124,'black')
            m.sign(pt(0,-.562,8.17),3.43,.558,'D2   AIR RESCUE',j*90,'green')
        for k in range(-3,4):
            if j==0 and abs(k)<=1:continue
            # Low marker housing, colored collar and flush lens.
            x=k*2.35
            b(x,.016,7.702,.394,.039,.225,'black')
            b(x,.041,7.702,.308,.038,.172,'green')
            b(x,.065,7.702,.215,.018,.104,'lamp')
    for s in (-1,1):
        x=X+s*5.90
        z=JOIN-.35
        m.box((x,TOP+.411,z),(1.706,.817,.594),'dark')
        m.collision((x,TOP+.453,z),(1.706,.906,.594))
        m.box((x,TOP+.834,z),(1.786,.084,.611),'metal')
        for dz in (-1,1):
            m.box((x,TOP+.408,z+dz*.302),(1.49,.517,.02),'vents')
        m.box((x,TOP+.875,z+.26),(1.589,.04,.052),'lamp')
        m.sign((x,TOP+.48,z+.319),1.55,.401,'BOARD  D2' if s<0 else 'AIRLIFT  D2',0,'green')
        m.sign((x,TOP+.48,z-.32),1.55,.401,'EXIT   TO LIFT',180,'navy')
        m.box((x+s*.626,TOP+.922,z),(.218,.096,.225),'black')
        m.tube((x+s*.626,TOP+.966,z),(x+s*.626,TOP+1.106,z),.083,'lamp',8)
        # Guard returns flank the ramp but stop short of the circular walkway.
        x=X+s*3.59
        for d in (.083,.93):
            m.box((x,TOP+.476-max(d,0)*RISE,JOIN+d),(.085,.968,.085),'metal')
            m.box((x,TOP+.928-max(d,0)*RISE,JOIN+d),(.119,.112,.119),'amber')
        for h in (.473,.982):
            _girder(m,(x,TOP+h-RISE*.083,JOIN+.083),(x,TOP+h-RISE*.93,JOIN+.93),.069,'yellow' if h>.7 else 'chrome')
        m.collision((x,TOP+.397,JOIN+.5065),(.119,1.142,.946))


def build(m,scene):
    changes(scene)
    _under(m)
    _slab(m)
    _edge(m)



def preflight(scene):
    import buildings_qa
    from finishes import PALETTE
    m=Model()
    build(m,scene)
    assert all(k in PALETTE or k.startswith('sign') for faces in m.faces.values() for _,k,_ in faces)
    after=scene+[dict(name='RS59 '+n,id=n,entityType='MeshEntity',position=q['pos'],
                      scale=vec(1,1,1),rotation=vec(0,0,0),collidable=bool(q['colliders']),
                      colliders=q['colliders']) for n,q in m.groups.items()]
    check=buildings_qa.run(after)
    assert not (set(check['failed'])-{'C · hai cạnh sân đáp'}),check['failed']
    side=check['checks']['C · hai cạnh sân đáp']
    assert not side['hits'] and not side['first'] and side['finish']==TOP
    # The legacy height checker ignores inclined colliders. Measure the
    # top surface at each lane, including both adjoining level endpoints.
    import navigation as nav
    boxes=nav.collect(list(nav.active_list(after)),{})[0]
    near=[(p,r,h) for _,_,_,p,r,h in boxes if p[1]+(abs(r)@h)[1]>RING-.02
          and abs(p[0]-X)<10+(abs(r)@h)[0] and abs(p[2]-Z)<12+(abs(r)@h)[2]]
    def highest(x,z):
        levels=[]
        for p,r,h in near:
            n=r[:,1]
            if n[1]<=.986:continue
            y=p[1]+(h[1]-n[0]*(x-p[0])-n[2]*(z-p[2]))/n[1]
            local=r.T@(np.array([x,y,z])-p)
            if abs(local[0])<=h[0]+1e-6 and abs(local[2])<=h[2]+1e-6:
                levels.append(y)
        return max(levels)
    count=0
    for x in np.linspace(X-1.5,X+1.5,7):
        for z in np.linspace(Z,76.45,440):
            target=TOP-RISE*min(1,max(0,z-JOIN))
            assert abs(highest(x,z)-target)<1e-4,(x,z)
            count+=1
    for i in range(180):
        for r in np.arange(0,7.21,.3):
            assert abs(highest(X+r*sin(i*pi/90),Z+r*cos(i*pi/90))-TOP)<1e-4
            count+=1
    return count,sum(len(pts)-2 for faces in m.faces.values() for pts,_,_ in faces)


if __name__=='__main__':
    from studio_v2 import read
    print(preflight(read('extraction59_before')))

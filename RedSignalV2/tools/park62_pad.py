"""D2, a single flush rooftop deck supported by the tower itself."""
from math import cos, sin, pi, sqrt
import numpy as np
from geometry import Model, orient, xyz
from extraction59_pad import _girder

X,Z,TOP=25.30,107.60,33.58
HALF,CUT=7.82,1.54
FLAT=HALF-CUT
LANDING,REAR=2.54,11.20
R=(HALF,(HALF+FLAT)/sqrt(2))
W=(2*FLAT,CUT*sqrt(2))
NAME='Pad62'
C=np.array((X,TOP,Z))


def walks():
    return [[(X,TOP+.025,Z+9.6),(X,TOP+.025,Z+8.35),(X,TOP,Z+8.10),(X,TOP,Z)]]


def views():
    return [
        ('padOrbit62',[X-16,45,Z-18],[25,40,0]),
        ('padHigh62',[X,57,Z+1],[89.99,0,0]),
        ('padRoof62',[X,35.15,Z+8.87],[13,180,0]),
        ('padLift62',[X,35.16,Z-6.54],[4,0,0]),
        ('padSoffit62',[X+16,26,Z-16],[-14,315,0])]


def _support(m):
    """A narrow tapered soffit over the four existing vertical facade ribs."""
    # Profile from inward lip at the shaft to top of pad. Wrap the gallery
    # below the deck. Keep the north joint open where the cabin apron joins.
    for i in range(8):
        rot=orient(i*45)
        front=rot[:,2]
        a=W[i%2]/2
        r=R[i%2]
        def pt(x,h,z):
            return C+rot@[x,h,z]
        def pair(k,y):
            return [pt(-a*k,y,r*k),pt(a*k,y,r*k)]
        # The underside intersects the square shaft all around.
        low=pair(.648,-3.24)
        for k,h,key in ((.801,-3.24,'dark'),(.806,-3.09,'metal'),(.821,-2.98,'amber'),
                        (.997,-2.28,'trim'),(.997,-2.14,'chrome'),(.996,-1.97,'dark'),
                        (.996,-1.13,'vents'),(.998,-1.025,'amber'),(1,-.89,'metal')):
            hi=pair(k,h)
            m.quad([low[0],low[1],hi[1],hi[0]],key,(0,-1,0) if h==-3.24 else front)
            low=hi
        if not i%2:
            for x in (-5.66,-3.35,3.35,5.66):
                _girder(m,pt(x*.96,-3.21,6.11),pt(x,-2.24,7.83),.168,'metal')
                m.box(pt(x,-1.6,7.819),(.127,1.12,.117),'metal',i*45)
        def panel(x,h,z,w,t,ink):
            m.quad([pt(x+j*w/2,h+k*t/2,z) for j,k in ((-1,-1),(1,-1),(1,1),(-1,1))],ink,front)
        intervals=[(-a,a)] if i else [(-a,-LANDING),(LANDING,a)]
        for l,u in intervals:
            p,w=(l+u)/2,u-l
            panel(p,-.445,r,w,.89,'metal')
            panel(p,-.441,r+.005,w-.021,.682,'dark')
            panel(p,-.798,r+.007,w-.015,.071,'amber')
            if i%2:
                panel(p,-.43,r+.009,1.51,.097,'lamp')
            elif i:
                m.sign(pt(0,-.438,r+.012),3.66,.60,'D2   AIR RESCUE',45*i,'green')
                for side in (-1,1):
                    panel(4.13*side,-.45,r+.010,2.91,.115,'lamp')
            else:panel(p,-.447,r+.009,2.25,.105,'lamp')
        # Solid continuous non-slip strip inside the deck edge.
        m.quad([pt(-a,0,r),pt(a,0,r),pt(0,0,0)],'asphalt',(0,1,0))
        if i%2:
            lamps=[0]
        else:
            lamps=[x for x in (-5.36,-2.68,0,2.68,5.36) if i or abs(x)>3]
        for x in lamps:
            m.box(pt(x,.017,r-.184),(.458,.034,.238),'black',i*45)
            m.box(pt(x,.041,r-.184),(.35,.023,.162),'green',i*45)
            m.quad([pt(x+.119*j,.054,r-.184+.052*k)
                    for j,k in ((-1,-1),(1,-1),(1,1),(-1,1))],'lamp',(0,1,0))
        # Only the painted shoulder and inset marker lights are above this surface.
        for l,u in (intervals if not i else [(-a,a)]):
            def strip(h,d0,d1,ink,inset):
                m.quad([pt(l+inset,h,r-d0),pt(u-inset,h,r-d0),
                        pt(u-inset,h,r-d1),pt(l+inset,h,r-d1)],ink,(0,1,0))
            strip(.0025,.045,.337,'grid' if i%2==0 else 'warning',.14)
            strip(.004,.443,.586,'white',.237)
    # 2 rectangles and 4 diamonds exactly cover the octagon.
    for yaw in (0,90):
        m.collision(C+[0,-.445,0],(FLAT*2,.89,HALF*2),yaw)
    for i in range(4):
        p=C+orient(i*90)@[FLAT,-.445,FLAT]
        m.collision(p,(sqrt(2)*CUT,.89,sqrt(2)*CUT),45)


def _cab(m):
    # The sill is 8.35 m from the pad centre. Give the whole cabin a solid
    # slab, return its upper edge into the fascia and brace it into the tower.
    centre=(HALF+REAR)/2
    m.collision(C+[0,-.445,centre],(2*LANDING,.89,REAR-HALF))
    for h,ink,ny in ((0,'metal',1),(-.89,'dark',-1)):
        m.quad([C+[x,h,z] for x,z in ((-LANDING,HALF),(LANDING,HALF),
                  (LANDING,REAR),(-LANDING,REAR))],ink,(0,ny,0))
    for s in (-1,1):
        m.quad([C+[s*LANDING,h,z] for h,z in ((-.89,HALF),(0,HALF),
                (0,REAR),(-.89,REAR))],'metal',(s,0,0))
        m.box(C+[s*LANDING,-.806,centre],(.04,.068,REAR-HALF),'amber')
        _girder(m,C+[1.86*s,-3.78,5.39],C+[1.86*s,-.85,10.78],.27,'metal')
        m.box(C+[s*1.86,-.926,centre],(.32,.142,REAR-HALF),'trim')
        m.box(C+[s*2.387,.11,centre],(.216,.22,REAR-HALF),'dark')
        m.collision(C+[s*2.387,.5,centre],(.216,1.0,REAR-HALF))
        for d in (7.95,9.76,11.115):
            m.box(C+[s*2.387,.565,d],(.082,.983,.104),'chrome')
        for h in (.562,1.054):
            m.box(C+[s*2.387,h,centre],(.098,.069,REAR-HALF),'amber' if h>.7 else 'metal')
    m.quad([C+[x,h,REAR] for x,h in ((-LANDING,-.89),(-LANDING,0),
        (LANDING,0),(LANDING,-.89))],'metal',(0,0,1))
    m.box(C+[0,-.82,REAR],(2*LANDING,.066,.038),'amber')
    m.box(C+[0,.11,REAR-.08],(4.76,.22,.16),'dark')
    m.collision(C+[0,.5,REAR-.08],(4.76,1.,.16))
    for h in (.562,1.054):
        m.box(C+[0,h,REAR-.08],(4.8,.069,.08),'amber' if h>.7 else 'metal')


def _paint(m):
    up=(0,1,0)
    def mark(x,z,w,d,ink,h=.005,yaw=0):
        rot=orient(yaw)
        u,v=rot[:,0]*w*.5,rot[:,2]*d*.5
        c=C+[x,h,z]
        m.quad([c-u-v,c-u+v,c+u+v,c+u-v],ink,up)
    def arc(a,b,r0,r1,h,ink):
        def pt(t,r):
            return C+[r*sin(t),h,r*cos(t)]
        m.quad([pt(a,r0),pt(b,r0),pt(b,r1),pt(a,r1)],ink,up)
    for j in range(-3,4):
        mark(j*2,0,.017,15.06,'rubber',.0018)
        mark(0,j*2,15.06,.017,'black',.0021)
    for i in range(64):
        a,b=pi*i/32,pi*(i+1)/32
        arc(a,b,4.67,5.09,.005,'black')
        arc(a,b,4.735,5.025,.008,'yellow')
    for s in (-1,1):
        mark(s*2.21,0,.225,4.54,'black',.004)
        mark(s*2.21,.34,.082,4.06,'dark',.0045)
        for k in (-1,1):
            x,z=s*4.33,k*3.66
            mark(x,z,.332,.332,'metal',.004)
            mark(x,z,.246,.246,'black',.006)
            mark(x,z,.046,.208,'chrome',.008)
    for h,pad,ink in ((.006,.18,'black'),(.009,0,'white')):
        for s in (-1,1):
            mark(s*1.21,0,.68+pad,4.91+pad,ink,h)
        mark(0,0,1.85+pad,.701+pad,ink,h+.0006)
    for i in range(4):
        turn=orient(i*90)
        for s in (-1,1):
            for d in (5.53,5.98):
                x,_,z=turn@[s*.212,0,d]
                mark(x,z,.55,.137,'white',.009,i*90-s*32)
            for k in range(3):
                x,_,z=turn@[s*(.75+.44*k),0,5.82]
                mark(x,z,.245,.093,'yellow',.008,i*90)
    sig=('D2',2.1,'navy')
    if sig not in m.signs:m.signs.append(sig)
    for s in (-1,1):
        c=C+[s*5.26,.012,-s*5.33]
        u,v=orient(90-90*s)[:,0]*.925,orient(90-90*s)[:,2]*(-.44)
        m.quad([c+u-v,c-u-v,c-u+v,c+u+v],'sign'+str(m.signs.index(sig)),up)
        mark(s*1.033,7.347,.088,1.753,'yellow',.008)
        mark(s*1.95,7.723,.34,.82,'warning',.008)
    mark(0,7.848,2.0,.74,'grid',.004)


def build(m,scene):
    m.group(NAME,C)
    _support(m)
    _cab(m)
    _paint(m)


def check(scene):
    """Probe real oriented collision boxes, excluding cosmetic top surfaces."""
    import navigation as nav
    live=list(nav.active_list(scene))
    names=[q['name'].split()[-1] for q in live if q['name'].strip()]
    assert all(names.count(k)==1 for k in (NAME,'Lift59Roof','Lift59RoofLeft','Lift59RoofRight'))
    assert set(names).isdisjoint(('C_Observatory','Rim59','Crown60','Pad60'))
    boxes=nav.collect(live,{})[0]
    near=[(n,p-C,r,h) for _,n,_,p,r,h in boxes if p[1]+(abs(r)@h)[1]>=TOP-.02
          and abs(p[0]-X)<10+(abs(r)@h)[0] and abs(p[2]-Z)<13+(abs(r)@h)[2]]
    def sample(x,z):
        # Slab coverage, step and head room are independent measurements.
        slab=np.zeros(len(x),bool)
        height=np.full(len(x),-np.inf)
        ceiling=np.full(len(x),np.inf)
        for name,p,r,h in near:
            assert r[1,1]>.99999,name
            local=r.T@np.stack((x-p[0],np.zeros_like(x),z-p[2]))
            valid=(abs(local[0])<=h[0]+.00003)&(abs(local[2])<=h[2]+.00003)
            if name.endswith(NAME) and abs(h[1]-.445)<1e-5:
                assert abs(p[1]+h[1])<.0001
                slab|=valid
            if p[1]+h[1]<.1:
                height[valid]=np.maximum(height[valid],p[1]+h[1])
            else:
                ceiling[valid]=np.minimum(ceiling[valid],p[1]-h[1])
        return slab,height,ceiling
    x,z=[a.flatten() for a in np.meshgrid(np.arange(-8.15,8.16,.1),np.arange(-8.15,11.46,.1))]
    supported,height,ceiling=sample(x,z)
    want=((abs(x)<=HALF)&(abs(z)<=HALF)&(abs(x)+abs(z)<=HALF+FLAT+.00001))|((abs(x)<=LANDING)&(z>=HALF)&(z<=REAR))
    assert np.array_equal(want,supported),np.sum(want!=supported)
    target=(abs(x)<=7)&(abs(z)<=7)
    assert supported[target].all() and np.isinf(ceiling[target]).all()
    assert np.allclose(height[target],0,atol=.0001)
    x,z=[a.flatten() for a in np.meshgrid(np.linspace(-.96,.96,41),np.linspace(0,10.32,402))]
    floor,h,c=sample(x,z)
    assert floor.all() and h.min()>=-.0001 and h.max()<=.0251 and (c-h).min()>2.42
    return dict(deck_width=HALF*2,clear_width=14.,deck_center=C.tolist(),
                area_m2=round((2*HALF)**2-2*CUT*CUT,3),access_width=1.92,
                max_step=round(float(h.max()-h.min()),4),headroom=round(float((c-h).min()),4),
                deck_samples=len(height),clear_samples=int(target.sum()),access_samples=len(h),
                points=len(height)+len(h))

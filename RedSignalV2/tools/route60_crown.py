"""North Park D. Tapered transfer storey and clipped-corner rescue deck."""
from math import atan, cos, degrees, hypot, pi, sin, sqrt
import numpy as np
from geometry import Model, orient, xyz
from studio_v2 import vec
import extraction59_pad as prior
from extraction59_pad import _girder, X, JOIN, RING, TOP, RISE

HALF, CUT = 7., 2.2
Z = JOIN - HALF
FLAT = HALF - CUT
RADII = (HALF, (HALF+FLAT)/sqrt(2))
EDGES = (2*FLAT, CUT*sqrt(2))
OLD = {'RS59Airbridge Pad59'+k:n for k,n in [('Frame',0),('Deck',2),('Light',4)]}


def changes(scene):
    prior.changes(scene)
    delta={}
    for e in scene:
        if e['name'] in OLD:
            assert e.get('ActiveSelf') and not e.get('scripts')
            assert len(e['colliders'])==OLD[e['name']] and abs(xyz(e)[0]-X)<.001
            delta[e['id']]=dict(ActiveSelf=False)
    assert len(delta)==len(OLD)
    return delta


def walks():
    return [[(X,RING,76.45),(X,RING,JOIN+1),(X,TOP,JOIN),(X,TOP,Z)]]


def views():
    shift={'padBack':[14,35.24,60.10],'padCorner':[19.5,35.24,60.90]}
    return [(n,shift.get(n,p),r) for n,p,r in prior.views()]+[
        ('padProfile',[43,25,52],[-8,315,0]),
        ('padPair',[14,73,75],[89.99,0,0]),
        ('padPark',[-6,2,54],[-39,36,0])]


def _crown(m):
    # Thin exterior only. The original upper stop, observatory floor and
    # clear central span stay in place. Fins spring from the shaft corners.
    m.group('Crown60',(X,28,81))
    def pt(i,y,r):
        a=i*pi/8
        return np.array([X+r*sin(a),y,84+r*cos(a)])
    profile=[(27.02,8.55),(27.36,8.91),(29.69,10.69),(29.96,10.82),
             (30.11,10.84),(30.26,10.84),(32.47,11.28),(32.53,11.31),
             (32.68,11.34),(32.96,11.39)]
    for i in range(16):
        # Tie the soffit back into the square service core.
        def edge(k):
            return pt(k,26.82,5.32/max(abs(sin(k*pi/8)),abs(cos(k*pi/8))))
        m.quad([edge(i),edge(i+1),pt(i+1,*profile[0]),pt(i,*profile[0])],'dark',(0,-1,0))
        for j,ink in enumerate(('metal','vents','dark','amber','metal','glass','chrome',
                                'amber' if i%4!=1 else 'lamp','metal')):
            a,b=profile[j:j+2]
            left,right=pt(i,*a),pt(i+1,*a)
            top,end=pt(i,*b),pt(i+1,*b)
            normal=pt(i+.5,0,1)-[X,0,84]
            if ink=='glass':
                # Four bays per panel, a few occupied rooms at the rear.
                for k in range(4):
                    u,v=k/4,(k+1)/4
                    def line(q):return left+(right-left)*q,top+(end-top)*q
                    a0,a1=line(u); b0,b1=line(v-.018)
                    m.quad([a0,b0,b1,a1],'glasslit' if (i*4+k)%13==0 else 'glass',normal)
                    c0,c1=line(v)
                    m.quad([b0,c0,c1,b1],'dark',normal)
            else:
                m.quad([left,right,end,top],ink,normal)
        _girder(m,pt(i,27.06,8.55),pt(i,29.99,10.94),.17,'chrome')
        _girder(m,pt(i,30.04,10.88),pt(i,32.84,11.38),.115,'metal')
        if i%4==2:
            _girder(m,pt(i,20.9,8.15),pt(i,27.10,8.69),.51,'metal')
            _girder(m,pt(i,21.,8.41),pt(i,27.22,8.95),.082,'amber')
    # Two load paths outboard of the existing short inner trusses.
    for s in (-1,1):
        toe=np.array((X+s*5.55,22.38,78.08))
        tip=np.array((X+s*4.32,TOP-.85,Z-6.72))
        m.box(toe,(1.09,1.16,.78),'metal')
        m.box(toe-(0,0,.41),(.72,.63,.06),'amber')
        _girder(m,toe,tip,.436,'metal')
        _girder(m,tip,(X+s*5.19,TOP-.85,JOIN+.65),.30,'chrome')
        for k in range(4):
            joint=tip+(toe-tip)*(.14+.15*k)
            m.box(joint,(.46,.52,.48),'chrome')
            for dz in (-1.39,1.39):
                _girder(m,joint,(joint[0],TOP-.81,joint[2]+dz),.20,'metal')
            if s>0:
                _girder(m,joint,(2*X-joint[0],joint[1],joint[2]),.21,'dark')
    for j in range(-3,4):
        width=2*min(HALF-.08,HALF+FLAT-abs(2*j)-.18)
        m.box((X,TOP-.815,Z+2*j),(width,.29,.24),'metal')
        if j%2:
            for s in (-1,1):
                m.box((X+3.22*s,TOP-.981,Z+2*j),(1.1,.062,.122),'lamp')


def _surface(m):
    m.group('Pad60',(X,TOP,Z))
    # Exact octagon: two crossing rectangles and four 45-degree diamonds.
    # Every box terminates at deck height, including the clipped corners.
    for turn in (0,90):
        m.collision((X,TOP-.42,Z),(FLAT*2,.84,HALF*2),turn)
    for i in range(4):
        p=np.array([X,TOP-.42,Z])+orient(i*90)@[FLAT,0,FLAT]
        m.collision(p,(sqrt(2)*CUT,.84,sqrt(2)*CUT),45)
    for i in range(8):
        r=RADII[i%2]
        w=EDGES[i%2]
        rot=orient(i*45)
        def at(u,y,d):return np.array([X,TOP,Z])+rot@[u,y,d]
        for h,ny,ink in ((0,1,'asphalt'),(-.695,-1,'dark')):
            m.quad([at(0,h,0),at(-w/2,h,r),at(w/2,h,r)],ink,(0,ny,0))
        m.quad([at(-w/2,-.73,r),at(-w/2,0,r),at(w/2,0,r),at(w/2,-.73,r)],'metal',rot[:,2])
        # Recessed edge, light strip, net and segments of low perimeter lights.
        def panel(x,h,d,width,height,ink):
            m.quad([at(x+a*width/2,h+b*height/2,d) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))],
                   ink,rot[:,2])
        panel(0,-.392,r+.004,w-.065,.485,'dark')
        panel(0,-.671,r+.006,w-.03,.084,'amber')
        m.box(at(0,-.778,r-.051),(w,.122,.162),'metal',45*i)
        if i==0:continue
        if i%2:
            panel(0,-.44,r+.01,1.87,.134,'lamp')
        else:
            m.sign(at(0,-.414,r+.012),3.15,.516,'D2   AIR RESCUE',45*i,'green')
            for s in (-1,1):
                panel(s*3.35,-.434,r+.015,1.46,.14,'lamp')
        flare=.69*(sqrt(2)-1)
        corners=[at(a*(w/2+b*flare),-.122,r+.005+.69*b) for a,b in [(-1,0),(-1,1),(1,1),(1,0)]]
        m.quad(corners,'grid',(0,1,0))
        m.quad([p-[0,.019,0] for p in corners],'grid',(0,-1,0))
        m.box(at(0,-.127,r+.695),(w+2*flare,.097,.09),'chrome',45*i)
        for a in (-1,1):
            _girder(m,at(a*w*.45,-.731,r),at(a*(w*.45+flare),-.137,r+.66),.078,'metal')
            _girder(m,at(a*w/2,-.117,r),at(a*(w/2+flare),-.117,r+.694),.074,'amber')
        if i%2==0:
            _girder(m,at(0,-.754,r),at(0,-.126,r+.65),.074,'metal')
        lamps=range(-2,3) if i%2==0 else [0]
        for k in lamps:
            m.box(at(k*2.11,.019,r-.16),(.42,.04,.201),'black',i*45)
            m.box(at(k*2.11,.043,r-.16),(.324,.022,.149),'green',i*45)
            m.quad([at(k*2.11+.11*a,.055,r-.16+.044*b)
                    for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]],'lamp',(0,1,0))


def _markings(m):
    def mark(x,z,w,d,ink,y=.005,yaw=0):
        u,v=orient(yaw)[:,0]*w*.5,orient(yaw)[:,2]*d*.5
        c=np.array((X+x,TOP+y,Z+z))
        m.quad([c-u-v,c-u+v,c+u+v,c+u-v],ink,(0,1,0))
    def arc(a,b,r0,r1,h,ink):
        def pt(t,r):
            return (X+r*sin(t),TOP+h,Z+r*cos(t))
        m.quad([pt(a,r0),pt(b,r0),pt(b,r1),pt(a,r1)],ink,(0,1,0))
    for j in range(-3,4):
        d=2*min(6.94,HALF+FLAT-abs(2*j)-.105)
        mark(j*2,0,.019,d,'rubber',.002)
        mark(0,j*2,d,.019,'black',.0024)
    for i in range(64):
        a,b=pi*i/32,pi*(i+1)/32
        arc(a,b,4.48,4.88,.005,'black')
        arc(a,b,4.542,4.826,.008,'yellow')
        if i%4!=1:
            arc(a,b,5.98,6.10,.007,'white')
    for s in (-1,1):
        mark(s*2.21,0,.225,4.54,'black',.004)
        mark(s*2.21,.34,.082,4.06,'dark',.005)
        for k in (-1,1):
            x,z=s*4.17,k*3.4
            mark(x,z,.375,.375,'metal',.004)
            mark(x,z,.255,.255,'black',.006)
            mark(x,z,.046,.208,'chrome',.008)
    for h,pad,ink in ((.006,.18,'black'),(.009,0,'white')):
        for s in (-1,1):
            mark(s*1.14,0,.654+pad,4.58+pad,ink,h)
        mark(0,0,1.85+pad,.686+pad,ink,h+.0006)
    for i in range(8):
        r=RADII[i%2]
        w=EDGES[i%2]
        turn=orient(i*45)
        def edge(u,v,w,d,ink,h=.005):
            x,_,z=turn@[u,0,v]
            mark(x,z,w,d,ink,h,i*45)
        edge(0,r-.42,w-.34,.126,'white')
        if i%2:
            edge(0,r-.15,w-.2,.219,'warning')
            continue
        for s in (-1,1):
            for d in (5.23,5.65):
                x,_,z=turn@[s*.212,0,d]
                mark(x,z,.55,.137,'white',.009,i*45-s*32)
            for k in range(3):
                edge(s*(.75+.44*k),5.43,.245,.093,'yellow',.008)
    sig=('D2',2.1,'navy')
    if sig not in m.signs:m.signs.append(sig)
    for s in (-1,1):
        c=np.array((X+s*4.98,TOP+.012,Z-s*4.824))
        u,v=orient(90-90*s)[:,0]*.825,orient(90-90*s)[:,2]*(-.375)
        m.quad([c+u-v,c-u-v,c-u+v,c+u+v],'sign'+str(m.signs.index(sig)),(0,1,0))


def _link(m):
    t=atan(RISE)
    p=(X,.5*(RING+TOP)-.04*cos(t),JOIN+.5-.04*sin(t))
    m.collision(p,(7.78,.08,hypot(1.,RISE)))
    m.groups[m.k]['colliders'][-1]['rotation']=vec(degrees(t),0,0)
    def wedge(u,v,d0,d1,h,ink):
        def a(x,d):
            return (X+x,TOP-d*RISE+h,JOIN+d)
        m.quad([a(u,d0),a(u,d1),a(v,d1),a(v,d0)],ink,(0,1,0))
    wedge(-3.89,3.89,0,1.,0,'metal')
    wedge(-3.61,3.61,.07,.93,.003,'grid')
    for i in (0,1):
        m.box((X,TOP-i*RISE+.001,JOIN+i),(7.78,.014,.039),'chrome')
    for s in (-1,1):
        wedge(s*3.61,s*3.88,.012,.988,.005,'warning')
        wedge(s*1.43,s*1.52,.02,.98,.006,'yellow')
        x=X+s*4.84
        z=JOIN-.91
        m.box((x,TOP+.411,z),(1.136,.817,.53),'dark')
        m.collision((x,TOP+.453,z),(1.136,.906,.53))
        m.box((x,TOP+.835,z),(1.186,.084,.55),'metal')
        m.box((x,TOP+.884,z),(1.1,.025,.203),'lamp')
        m.sign((x,TOP+.51,z+.272),1.08,.277,'BOARD  D2' if s<0 else 'AIRLIFT  D2',0,'green')
        m.sign((x,TOP+.51,z-.272),1.08,.277,'EXIT   TO LIFT',180,'navy')
        x=X+s*3.59
        for d in (.083,.93):
            m.box((x,TOP+.476-d*RISE,JOIN+d),(.085,.968,.085),'metal')
            m.box((x,TOP+.928-d*RISE,JOIN+d),(.119,.112,.119),'amber')
        for h in (.473,.982):
            _girder(m,(x,TOP+h-RISE*.083,JOIN+.083),(x,TOP+h-RISE*.93,JOIN+.93),
                    .069,'yellow' if h>.7 else 'chrome')
        m.collision((x,TOP+.397,JOIN+.5065),(.119,1.142,.946))


def build(m,scene):
    changes(scene)
    _crown(m)
    _surface(m)
    _markings(m)
    _link(m)


def check(scene):
    """Sample the tilted ramp, the full octagonal platform and clear opening."""
    import navigation as nav
    live=list(nav.active_list(scene))
    active={e['name'] for e in live}
    assert not (set(OLD)&active)
    assert all(sum(e['name'].split()[-1]==k for e in live if e['name'].strip())==1
               for k in ('Pad60','Crown60','C_Observatory'))
    boxes=nav.collect(live,{})[0]
    near=[(n,p,r,h) for _,n,_,p,r,h in boxes if p[1]+(abs(r)@h)[1]>RING-.02
          and abs(p[0]-X)<14+(abs(r)@h)[0] and abs(p[2]-78)<22+(abs(r)@h)[2]]
    def highest(x,z,filter_name=None,slab_only=False):
        heights=np.full_like(x,-np.inf,dtype=float)
        for key,p,r,h in near:
            if filter_name and not key.endswith(filter_name):continue
            if slab_only and (abs(h[1]-.42)>.0001 or abs(p[1]+h[1]-TOP)>.0001):continue
            n=r[:,1]
            if n[1]<=.986:continue
            y=p[1]+(h[1]-n[0]*(x-p[0])-n[2]*(z-p[2]))/n[1]
            loc=r.T@np.stack((x-p[0],y-p[1],z-p[2]))
            valid=(abs(loc[0])<=h[0]+.00005)&(abs(loc[2])<=h[2]+.00005)
            np.maximum(heights,y,out=heights,where=valid)
        return heights
    # Every tenth of a metre inside and just outside all eight platform edges.
    vals=np.linspace(-7.15,7.15,144)
    x,z=[a.flatten() for a in np.meshgrid(vals,vals)]
    valid=(abs(x)<HALF)&(abs(z)<HALF)&(abs(x)+abs(z)<HALF+FLAT+1e-6)
    supported=highest(X+x,Z+z,'Pad60',True)>=TOP-.0001
    assert np.array_equal(supported,valid),np.sum(supported!=valid)
    h=highest(X+x,Z+z)
    clear=(x*x+z*z)<=6.9**2
    assert np.allclose(h[clear],TOP,atol=.0001)
    xc,zc=[q.flatten() for q in np.meshgrid(np.linspace(X-3.,X+3.,13),np.linspace(Z,76.45,440))]
    assert np.allclose(highest(xc,zc),TOP-RISE*np.clip(zc-JOIN,0,1),atol=.0001)
    angle=np.arange(360)*pi/180
    def height(r,filter_name=None):
        return highest(X+r*np.sin(angle),84+r*np.cos(angle),filter_name)
    assert np.all(height(5.9)<RING-.02)
    for r in [6.24,7.55,8.72,9.40]:
        assert np.allclose(height(r,'C_Observatory'),RING,atol=.0001)
    return dict(deck_samples=len(x),clear_samples=int(clear.sum()),access_samples=len(xc),
                ring_samples=5*len(angle),points=len(x)+len(xc)+5*len(angle),
                area_m2=round((2*HALF)**2-2*CUT*CUT,2),clear_radius=6.9,
                deck_width=2*HALF,deck_center=[X,TOP,Z],rim_diameter=22.8)


def preview(scene):
    m=Model()
    build(m,scene)
    delta=changes(scene)
    after=[{**e,**delta.get(e['id'],{})} for e in scene]
    for n,g in m.groups.items():
        after.append(dict(name='preview '+n,id=n,entityType='MeshEntity',position=g['pos'],
                          scale=vec(1,1,1),rotation=vec(0,0,0),collidable=bool(g['colliders']),
                          colliders=g['colliders']))
    return m,after


def preflight(scene):
    m,after=preview(scene)
    return check(after)['points'],sum(len(v)-2 for f in m.faces.values() for v,_,_ in f)

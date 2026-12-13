"""Fine planting at the soil edge, in metres. Uses the shared two-sided atlas."""
from math import cos, sin, tau, pi
import numpy as np
from geometry import orient, unit

UP = np.array((0., 1., 0.))
TURN = pi * (3 - 5**.5)


def _radial(a):
    return np.array((cos(a), 0., sin(a)))


def _ribbon(m, p, q, half, key, face):
    edge = unit(np.cross(face, q-p))*half
    m.quad([p+edge, p-edge, q-edge*.62, q+edge*.62], key)


def _leaf(m, root, direction, radius, height, width, arch, key):
    # Each leaf rolls over a shoulder, tapering at both the stem and the tip.
    side = np.cross(UP, direction)*width
    shoulder = root+direction*(radius*.44)+UP*(height*.68+arch)
    tip = root+direction*radius+UP*height
    l, r = shoulder+side, shoulder-side-UP*(width*.24)
    m.quad([root+side*.18, root-side*.18, r, l], key)
    m.quad([l, r, tip], key)


def _rosette(m, rng, root, room, a, variant):
    h = rng.uniform(.255, .438)
    dark = ('fern','blade','wine')[variant]
    for j in range(7):
        spread = 1-j*.107
        reach = min(.283, room)*spread*rng.uniform(.82, .98)
        rise = h*(1.065-.69*spread)*rng.uniform(.83, 1.08)
        tone = dark if j < 3 else rng.choice(('blade2', 'blade', 'fern'))
        _leaf(m, root, _radial(a+TURN*j+rng.uniform(-.18,.18)), reach,
              rise, rng.uniform(.024,.049), .103*spread, tone)


def _sedge(m, rng, root, room, a):
    height = rng.uniform(.244,.497)
    for j in range(8):
        d = _radial(a+j*TURN)
        r = room*rng.uniform(.31,.88)
        edge = np.cross(UP,d)*rng.uniform(.009,.021)
        p = root+d*rng.uniform(.008,.028)
        tip = root+d*r+UP*height*rng.uniform(.51,1.04)
        tone = rng.choice(('blade2','blade','fern','blade2','dry'))
        if j < 3:
            b = root+d*r*.384+UP*((tip[1]-root[1])*.62+.063)
            m.quad([p+edge,p-edge,b-edge*.68,b+edge*.68],tone)
            m.quad([b+edge*.68,b-edge*.68,tip],tone)
        else:
            m.quad([p+edge,p-edge,tip],tone)
    if rng.random() < .46:
        d = _radial(a+.83)
        tip = root+d*(room*.48)+UP*min(.595,height*1.30)
        _ribbon(m, root, tip, .008, 'stalk', d)
        _ribbon(m, tip, tip+d*.035+UP*.082, .016, 'dry', d)


def _floret(m, rng, p, direction, radius, tone):
    # Cup faces vary with stem lean, so both the street and overhead views
    # see petal detail. The pollen disc shoulders overlap the petal bases.
    normal = unit(UP*rng.uniform(.55,1.28)+direction)
    u = unit(np.cross(normal,UP))
    v = np.cross(normal,u)
    count = {'ivory':7,'lilac':5,'coral':6}[tone]
    start = rng.random()*tau
    for j in range(count):
        a = j*tau/count+start
        d = cos(a)*u+sin(a)*v
        side = (cos(a)*v-sin(a)*u)*(radius*sin(pi/count))
        # Start just underneath the disc. Every petal intersects its centre
        # before arching upward, even on strongly tilted secondary flowers.
        base = p+d*(radius*.045)-normal*(radius*.018)
        rim = p+(d*rng.uniform(.877,1.05)+normal*rng.uniform(.19,.45))*radius
        m.quad([base+side*.24,base-side*.24,rim-side*.66,
                rim+side*.79+normal*radius*.08],tone)
    hub = p
    a,b = u*radius*.203,v*radius*.203
    m.quad([hub-a-b,hub+a-b,hub+a+b,hub-a+b],'pollen')


def _spray(m, rng, root, room, a, tone):
    d = _radial(a)
    h = rng.uniform(.453,.636)
    p = root+d*room*.23+UP*h
    _ribbon(m,root,p,.009,'stalk',d)
    _ribbon(m,root,p,.009,'stalk',np.cross(UP,d))
    for j,t in enumerate((.32,.54)):
        _leaf(m,root+(p-root)*t,_radial(a+TURN*(j+1)),min(room*.56,.132),
              h*(.19-.027*j),.023,.027,'blade2' if j else 'fern')
    size = min(room*.31,rng.uniform(.050,.072))
    _floret(m,rng,p,d,size,tone)
    reach = _radial(a+rng.choice((-1,1))*rng.uniform(1.58,2.24))
    start = root+(p-root)*.56
    q = root+UP*h*rng.uniform(.74,.93)+reach*room*.58
    _ribbon(m,start,q,.007,'stalk',np.cross(UP,reach))
    _floret(m,rng,q,reach,size*.764,tone)


def perennials(m,r,x,y,z,w,d,yaw,variant):
    """Plant both long edges of an exposed soil rectangle without new entities."""
    short, length = sorted((w,d))
    if short < .32 or length < .55:
        return
    axes = orient(yaw+(90 if w>d else 0))
    origin = np.array([x,y-.006,z])
    # Alternate flowering drifts and gaps on each side of the central mass.
    # Pick a single dominant petal colour per bed and a few cooler accents.
    variant %= 3
    main = ('ivory','ivory','coral')[variant]
    phase = r.uniform(0,tau)
    n = max(1,round(length/1.06))
    for i in range(n):
        tone = r.choice(('coral','ivory','lilac')) if r.random()<.31 else main
        side = 1 if sin(phase+i*1.82)>0 else -1
        tasks = [(side,_spray),(-side,_rosette),
                 (side,_sedge),(-side,_sedge if r.random()<.56 else _rosette)]
        if r.random()<.47:
            tasks.append((side,_rosette))
        for j,(sign,plant) in enumerate(tasks):
            across = sign*min(short*.5-.129,short*r.uniform(.249,.345))
            t = (.19,.59,.889)[j//2]+r.uniform(-.066,.062)
            along = ((i+t)/n-.5)*(length-.25)
            root = origin+axes@[across,0,along]
            room = min(.297,short*.5-abs(across)-.011,length*.5-abs(along)-.011)
            a = r.random()*tau
            if plant is _spray:
                plant(m,r,root,room,a,tone)
            elif plant is _rosette:
                plant(m,r,root,room,a,variant)
            else:
                plant(m,r,root,room,a)

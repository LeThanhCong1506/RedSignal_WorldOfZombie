"""A single local-space park coconut. All instances inherit their existing preset transforms."""
from math import cos, sin, pi, tau
from random import Random

import numpy as np
from geometry import unit


# Measured in Studio on the original visible child, before parent scale/yaw.
CENTRE = np.array([-.3306090832, 5.2082071304, .0730527639])
EXTENT = np.array([2.5498385429, 5.2082071304, 2.4964733124])
UP = np.array([0., 1., 0.])
HUB = np.array([CENTRE[0], 8.19, CENTRE[2]])


def _radial(angle):
    return np.array([cos(angle), 0., sin(angle)])


def _trunk(m):
    # The flare is concentric on the existing root. The lower trunk bends
    # into the lean, then straightens under the crown. Paired close rings
    # break the silhouette at a few of the older shed leaf bases.
    profile = [(0., .294), (.107, .259), (.378, .201), (.87, .167),
               (1.53, .155), (1.58, .169), (1.666, .147), (2.54, .142),
               (3.78, .14), (3.842, .152), (3.90, .135), (5.31, .133),
               (6.61, .127), (7.55, .125), (7.98, .185), (8.34, .118)]
    previous = None
    for y, width in profile:
        t = y / HUB[1]
        pivot = t*HUB + np.array([.105*sin(t*pi*1.72), 0., .144*sin(t*pi)])
        ring = []
        for j in range(10):
            a = tau*j/10 + t*.23
            n = _radial(a)
            slope = .0 if y == 0 else .024*cos(a+y) + .009*sin(3*a)
            p = pivot + width*(1+.041*cos(a*3+.09*y))*n + slope*UP
            ring.append((p, unit(n+UP*(.26 if y < .4 else .032))))
        if previous is not None:
            for j, (p, n) in enumerate(ring):
                q, k = ring[j-1]
                a, u = previous[j]
                b, v = previous[j-1]
                m.quad([a, b, q, p], 'palmBark', u+v, [u, v, k, n])
        previous = ring
    # Ridges taper into the collar above and into the soil plane below.
    for j in range(8):
        d = _radial(tau*j/8)
        side = np.cross(UP, d)
        u = .126*d + .46*UP
        v = d*(.349+.024*sin(j*5)) + .157*UP
        foot = d*(.419+.041*cos(j*3))
        for sign in (-1, 1):
            e = d*.214 + side*sign*.088
            m.quad([e, v, foot], 'palmBark', d+side*sign)
            m.quad([e, u, v], 'palmBark', d+side*sign)
    for j in range(10):
        m.quad([pivot, previous[j][0], previous[j-1][0]], 'stalk', UP)


def _frond(emit, rng, angle, length, lift, drop, width, dry, row):
    direction = _radial(angle)
    across = np.cross(UP, direction)
    sweep = rng.uniform(-.29, .29)
    lean = rng.uniform(-.24, .24)
    points = []
    # Each leaflet meets a linear segment of the visible rachis. The
    # sampled arc also controls the downward pitch of the last leaflets.
    for i in range(8):
        t = i / 7
        p = HUB + direction*(length*(t+.153*sin(pi*t)))
        p += UP*(row*.082 + 4*lift*t*(1-t) - drop*t)
        p += across*(sweep*t*t + .043*sin(t*tau))
        points.append(p)
    def along(t):
        j = min(int(t*7), 6)
        return points[j] + (points[j+1]-points[j])*(7*t-j)

    for j in range(7):
        a, b = points[j:j+2]
        u, v = across*(.048-.0053*j), across*(.048-.0053*(j+1))
        emit([a+u, a-u, b-v, b+v], 'palmDry' if dry else 'stalk')

    for sign in (-1, 1):
        for i in range(10):
            t0 = .112 + .081*i + rng.uniform(-.015, .015) + sign*.009
            t1 = t0 + rng.uniform(.064, .088)
            a, b = along(t0), along(t1)
            t = (t0+t1)*.5
            tangent = unit(b-a)
            span = width*(.13+sin(pi*pow(t,.77))) * rng.uniform(.81, 1.13)
            if dry and i in (1, 6):
                span *= .47
            curl = .27 + t*.43 + lean*sign + rng.uniform(-.15,.13)
            lateral = unit(sign*across - UP*curl)
            mid = (a+b)*.5
            # A swept asymmetric shoulder and a pointed tip leave broken
            # slivers of sky instead of a stack of flat trapezoids.
            tip = mid + lateral*span + tangent*(.14+.199*t)
            tip -= UP*span*rng.uniform(.082, .251)
            shoulder = a + (tip-mid)*.715 + UP*span*.049
            blade = [a,b,tip,shoulder] if sign==1 else [b,a,shoulder,tip]
            ink = 'palmDry' if dry else ('palm2' if rng.random()<(.14+.24*row) else 'palm')
            emit(blade, ink)


def _nuts(m):
    for j in range(5):
        a = tau*(j+.14)/5
        c = HUB + .188*_radial(a) - UP*(.102+.037*cos(4*a))
        ring = [_radial(k*tau/5+a) for k in range(5)]
        for k, n in enumerate(ring):
            p = ring[k-1]
            for s in (-1, 1):
                m.quad([c+.118*n,c+.118*p,c+UP*s*.167], 'nut', p+n+s*UP,
                       [n,p,s*UP])


def palm(m):
    """Emit one two-sided, opaque prototype, preserving the measured envelope."""
    m.group('Palm63', (0,0,0))
    _trunk(m)
    _nuts(m)
    rng = Random(63051)
    crown = []
    def emit(points, ink):
        crown.append((np.asarray(points), ink))
    for row, (count, radius, rise, fall, width) in enumerate((
        (6, 2.41, .83, 1.43, .499), (6, 2.32, 1.19, .12, .525),
        (4, 1.39, .97, -1.25, .345))):
        for i in range(count):
            a = tau*i/count + row*.56 + rng.uniform(-.139,.139)
            dry = row==0 and i==4
            _frond(emit, rng, a, radius*rng.uniform(.88,1.09),
                   rise*rng.uniform(.83,1.07), (fall+.38 if dry else fall)+rng.uniform(-.24,.24),
                   width, dry, row)

    # Fit the silhouette around the fixed trunk attachment, never translate
    # the child to its canopy centre. Parent transforms stay authoritative.
    vertices = np.vstack([p for p, _ in crown]) - HUB
    upper = (CENTRE+EXTENT-HUB) / vertices.max(axis=0)
    lower = (CENTRE-EXTENT-HUB) / vertices.min(axis=0)
    lower[1] = 1.
    for pts, ink in crown:
        v = pts-HUB
        v = HUB + v*np.where(v>=0, upper, lower)
        # Interpolate normals between the spine and the draping tips.
        base = unit(np.cross(v[1]-v[0],v[2]-v[0]))
        outer = unit(np.cross(v[2]-v[0],v[3]-v[0]))
        n = unit(base+outer)
        m.quad(v, ink, normals=[n,base,n,outer])

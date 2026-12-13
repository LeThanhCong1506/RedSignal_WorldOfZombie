"""The lone storm-broken tree at the east edge of North Park."""
from math import sin, cos, radians, tau
from random import Random
import numpy as np
from geometry import unit

ORIGIN = np.array([28.85, .015, 70.15])
UP = np.array([0., 1., 0.])


def _out(a):
    return np.array([cos(a), 0., sin(a)])


def _bough(m, points, widths, sides, material='twig'):
    """Transport each ring along the changing tangent, tapering to a closed point."""
    previous = None
    for j, (p,r) in enumerate(zip(points,widths)):
        tangent = unit(points[min(j+1,len(points)-1)]-points[max(j-1,0)])
        if not j:
            u = unit(np.cross(tangent, UP if abs(tangent[1]) < .89 else [0.,0.,1.]))
        else:
            u = unit(u - (u@tangent)*tangent)
        v = np.cross(tangent,u)
        ring = []
        for k in range(sides):
            a = k*tau/sides
            axis = cos(a)*u + sin(a)*v
            # Shallow corrugation at the trunk and branch collars only.
            rough = 1 + (.062 if sides>5 else .018)*sin(3*a+j*.37)
            ring.append((p+r*rough*axis,axis))
        if previous is not None:
            for k,(end,n) in enumerate(ring):
                nxt,b = ring[k-1]
                q,a = previous[k-1]
                start,h = previous[k]
                if r:
                    m.quad([q,start,end,nxt],material,a+h,[a,h,n,b])
                else:
                    m.quad([q,start,p],material,a+h,[a,h,unit(a+h+tangent*.29)])
        previous=ring


def _leaf(m, p, a, length, key):
    direction = _out(a)
    width = np.cross(direction, UP)*length*.191
    stem = direction*.043 - UP*.029
    tip = p+stem+length*(direction*.71-UP*.75)
    fold = p+stem+length*(direction*.422-UP*.327)
    m.quad([p,fold-width,tip,fold+width-UP*.011],key)


def snag(m):
    """Keep the invisible preset as host for gameplay. Only emit the new render geometry."""
    m.group('Snag63',ORIGIN)
    rng = Random(6337)
    trunk = ORIGIN + np.array([
        (0.,-.042,0.), (0.,.115,.004), (-.021,.315,.014), (-.048,.75,.027),
        (-.032,1.29,.045), (.027,1.63,.079), (.015,1.94,.105),
        (-.054,2.31,.119), (-.079,2.64,.09), (-.034,2.98,.065),
        (.037,3.39,.022), (.042,3.73,-.095), (-.063,4.19,-.156),
        (-.102,4.68,-.174), (-.176,5.17,-.067), (-.147,5.53,.068),
        (-.162,5.91,.164), (-.259,6.15,.208)])
    _bough(m,trunk,[.383,.331,.288,.252,.239,.246,.218,.188,.177,.156,.122,.102,
                   .076,.057,.041,.027,.013,0.],11,'bark63')
    # Exposed buttresses sweep into the soil. The soil plane cuts their tips
    # without any overlapping horizontal faces at ground level.
    for i in range(7):
        d=_out(i*tau/7+rng.uniform(-.17,.17))
        length=rng.uniform(.53,.692)
        _bough(m,[ORIGIN+.127*d+.543*UP,ORIGIN+.216*d+.257*UP,
                  ORIGIN+.387*d+.065*UP,ORIGIN+length*d-.035*UP],
               [.084,.139,.081,0.],5,'bark63')

    # Branch collars share centre-line stations with the intact leader.
    # Height, span and the last crooked growing angle differ by exposure.
    for i,(index,azimuth,span,rise,hook) in enumerate([
        (4,86,2.97,.86,-.255), (5,247,3.025,1.49,.227), (6,9,2.67,1.95,.173),
        (7,167,2.961,1.73,-.219), (8,305,2.54,2.05,.084), (9,107,2.42,2.34,.203),
        (10,209,2.18,1.91,.261), (11,31,1.83,1.83,.156),
        (12,284,1.41,1.31,.211), (13,135,1.07,1.13,-.074)]):
        start=trunk[index]
        a=radians(azimuth)
        out=_out(a)
        side=np.cross(out,UP)
        width=(.152,.14,.137,.129,.112,.097,.088,.075,.057,.045)[i]
        wind=rng.uniform(-.36,.41)
        limb=[start]
        for j,(u,v) in enumerate(((.113,.23),(.292,.431),(.497,.522),(.694,.785),
                                  (.879,.909),(1.,1.))):
            lateral=wind*sin(3.8*u)+rng.uniform(-.086,.086)
            y=v*rise+(hook if j==5 else rng.uniform(-.065,.065))
            limb.append(start+u*span*out+y*UP+lateral*side)
        _bough(m,limb,np.array([1.,.807,.627,.416,.234,.115,0.])*width,
               6 if i<5 else 5,'bark63')
        # Two asymmetric forks per limb. Thin outer shoots bend back toward
        # the light and one in six retains a curled pair of autumn leaves.
        for k,j in enumerate((2,4)):
            sign=1 if (i+k)%2 else -1
            origin=limb[j]
            reach=(1. if k==0 else .61)*rng.uniform(.75,1.25)*min(1.,span*.53)
            sweep=_out(a+sign*rng.uniform(.59,1.26))
            dy=min(5.865-(origin[1]-ORIGIN[1]),reach*rng.uniform(.35,1.26))
            fork=[origin,origin+reach*(.218*out+.126*sweep)+dy*.336*UP,
                  origin+reach*(.223*out+.498*sweep)+dy*.575*UP,
                  origin+reach*(.188*out+.752*sweep)+dy*.85*UP,
                  origin+reach*(.237*out+.86*sweep)+dy*UP]
            _bough(m,fork,np.array([.301,.219,.119,.069,0.])*width*(1.-k*.33),4)
            for n in (1,3):
                base=fork[n]
                branch_dir=_out(a+sign*(1.66 if n==1 else -.27)+rng.uniform(-.35,.35))
                run=rng.uniform(.25,.49)*(1-.13*k)
                high=min(6.04-(base[1]-ORIGIN[1]),rng.uniform(-.209,.527))
                elbow=base+branch_dir*run*.52+UP*(high*.33+.052)
                tip=base+branch_dir*run+UP*high+sweep*.09
                _bough(m,[base,elbow,tip],[.012,.007,0.],3)
                spur=elbow + sweep*run*.44+UP*rng.uniform(-.076,.15)
                _bough(m,[elbow,spur],[.008,0.],3)
                if (i*4+k*2+(n-1)//2)%6==1:
                    _leaf(m,tip,a,.167,'dry' if i%2 else 'fire')
                    _leaf(m,tip,a+2.91,.132,'wine')

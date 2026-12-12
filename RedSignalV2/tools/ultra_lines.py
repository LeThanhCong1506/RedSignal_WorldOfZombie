"""Road paint projected onto verified Studio surface planes, in metres."""
from collections import Counter, defaultdict
import gzip
import json
import math

import numpy as np
import navigation as nav
import roads
from verify_roads import surface_ok

# The 70 outer crossings live in the survey table. The 9 older inner
# crossings below are centered on the corresponding pairs of surveyed ramps.
CORE = {
    'M06': (-72., -54.19, -36.2, 5.6),
    'M07': (5.6, 22.37),
    'M11': (-52., 34., 52.),
}
# Existing RS35 Move02, RS36 CrossingRise, and RS35 RD_V12 already draw these.
RESERVE = {'V17': (-42.1,), 'M35': (-42.1,), 'M09': (-40.,-20.9),
           'M10': (-30.25,), 'V12': (127.1,)}
# Independent traffic control paint at the checkpoint, junction and park.
EXISTING = {'M06': (-69.03,-57.06,-39.16,-33.24,-5.6),
            'M10': (-50.62,-39.48), 'M09': (-37.1,),
            'M11': (-7.65,7.65), 'V12': (131.45,)}
TRIM = {'M06': [(-40.57,-1),(-60.02,1),(-66.74,-1),(-8.12,1),(-27.51,1)]}


def _width(r):
    return 13. if r.key=='V26' else r.width


def _selected(r):
    return (_width(r)>=5 and r.key not in {'M01','M04','M33','V16'})


def _load(scene):
    live = {e['id']:e for e in nav.active_list(scene)}
    with gzip.open(nav.QA/'MoiNoiDuongVaVia/hinh-hoc-kiem-chung.json.gz') as stream:
        archive = json.load(stream)
    routes = roads.load_roads(nav.QA,archive)
    parts = defaultdict(list)
    for k,r in routes.items():
        if not _selected(r):
            continue
        for i in r.mesh.split():
            e = live[i]
            rec = archive['surfaces'].get(i)
            if rec and surface_ok(rec,e):
                planes = rec['topPlanes']
            elif ('Box001.' in e.get('mesh','') and e.get('visible',True)
                  and e.get('collidable') and np.max(abs(nav.rotation(e['rotation'])-
                  np.rint(nav.rotation(e['rotation']))))<1e-5):
                x,y,z = nav.v(e['position'])
                w,h,d = abs(nav.rotation(e['rotation'])) @ abs(nav.v(e['scale']))/2
                planes = [([(x-w,z-d),(x-w,z+d),(x+w,z+d),(x+w,z-d)],(0.,0.,y+h))]
            else:
                raise ValueError('Update road profile '+k+' '+e['name'])
            if len(e['materials'])!=1:
                raise ValueError('Review material slots for '+k)
            for poly,p in planes:
                uv = [r.xz(*q) for q in poly]
                u,v = zip(*uv)
                parts[k].append((i,(min(u),max(u),min(v),max(v)),uv,p))
    return routes,parts


def ids(scene):
    """Include junction fillers owned by the same road, exclude independent models."""
    _,parts = _load(scene)
    return sorted({i for pieces in parts.values() for i,_,_,_ in pieces})


def _clip(poly,axis,bound,direction):
    """Sutherland–Hodgman, retaining the half-plane signed by direction."""
    out = []
    a = poly[-1]
    inside = (a[axis]-bound)*direction>=0
    for b in poly:
        keep = (b[axis]-bound)*direction>=0
        if inside!=keep:
            t = (bound-a[axis])/(b[axis]-a[axis])
            out.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
        if keep:
            out.append(b)
        inside,a = keep,b
    return out


def _project(parts, rect):
    lo,hi,left,right = rect
    for i,(a,b,c,d),poly,plane in parts:
        if a>=hi-1e-6 or b<=lo+1e-6 or c>=right-1e-6 or d<=left+1e-6:
            continue
        for axis,bound,sign in ((0,lo,1),(0,hi,-1),(1,left,1),(1,right,-1)):
            poly = _clip(poly,axis,bound,sign)
            if len(poly)<3:
                break
        if len(poly)<3:
            continue
        pts = list(dict.fromkeys((round(float(x),6),round(float(y),6)) for x,y in poly))
        if len(pts)>2:
            yield i,pts,plane


def _area(a,b,c):
    return abs((a[0]-b[0])*(c[1]-b[1])-(a[1]-b[1])*(c[0]-b[0]))*.5


class Painter:
    def __init__(self,m,parts):
        self.model = m
        self.parts = parts
        self.count = Counter()
        self.crossings = []
        self.sources = set()

    def stripe(self,r,start,end,x0,x1,key,feature,lift=.012):
        rect = (start,end,r.center+x0,r.center+x1)
        area = 0.
        for i,poly,(a,b,c) in _project(self.parts[r.key],rect):
            world = [r.xz(*pt) for pt in poly]
            pts = [(x,a*x+b*z+c+lift,z) for x,z in world]
            # Most intersections are rectangles; triangulate only other convex clips.
            areas = [_area(poly[0],poly[j],poly[j+1]) for j in range(1,len(poly)-1)]
            if sum(areas)<1e-6:
                continue
            self.sources.add(i)
            area += sum(areas)
            x,z = world[0]
            u,v = (int(math.floor((t+190)/128)) for t in (x,z))
            m = self.model
            m.group('Paint%d%d'%(u,v),(-126+u*128,0,-126+v*128))
            if len(poly)==4 and min(areas)>1e-7:
                m.quad(pts,key,(0,1,0))
            else:
                for j,size in enumerate(areas,1):
                    if size>1e-7:
                        m.quad([pts[0],pts[j],pts[j+1]],key,(0,1,0))
        if area:
            self.count[feature] += 1
        return area


def _intervals(low,high,cuts):
    for a,b in sorted(cuts):
        if b<=low:
            continue
        if a>=high:
            break
        if a>low:
            yield low,a
        low = max(low,b)
    if low<high:
        yield low,high


def _junctions(r,routes):
    result = []
    for q in routes.values():
        if q.axis==r.axis or q.key=='V16':
            continue
        if not q.start-_width(r)/2+.02 < r.center < q.end+_width(r)/2-.02:
            continue
        half = _width(q)*.5
        if q.center-half < r.end and q.center+half > r.start:
            result.append((q.center-half-.24,q.center+half+.24))
    return result


def _crossings(routes):
    rows = roads.rows(nav.QA/'CanLeVaLoiBo/140-dau-vach.csv')
    by = defaultdict(list)
    ends = list(roads.inspect_ends(rows,routes,[]))
    for e in ends:
        if e['side']==1:
            width=e['measured_m'] or e['catalog_m']
            # V12 flares under the park. Its usable width between the two raised side paths
            # is less than the underlying 12 m road. Keep the stripes off the path landings.
            if e['route']=='V12' and abs(e['station_m']-148.65)<.01:width=7.
            by[e['route']].append((e['station_m'],width,1.255))
    assert sum(map(len,by.values()))==70
    for key,ats in CORE.items():
        for at in ats:
            half = 1.03 if at in (22.37,-54.19) else 1.19
            by[key].append((at,_width(routes[key]),half))
    return by

def _round_cover(p,r,t,side):
    u = side*1.08
    for i,(a,b,c,d),shape,(dx,dz,h) in p.parts[r.key]:
        if dx or dz or not (a+.4<t<b-.4 and c+.4<r.center+u<d-.4):
            continue
        if len(shape)!=4 or any(v[0] not in (a,b) or v[1] not in (c,d) for v in shape):
            continue
        x,z = r.xz(t,r.center+u)
        m = p.model
        m.group('Paint%d%d'%(math.floor((x+190)/128),math.floor((z+190)/128)),
                tuple((-126+math.floor((q+190)/128)*128) if j!=1 else 0 for j,q in enumerate((x,h,z))))
        def point(j,rad,y):
            return (x+rad*math.cos(j*math.pi/6),h+y,z+rad*math.sin(j*math.pi/6))
        for j in range(12):
            m.quad([point(j,.344,.003),point(j+1,.344,.003),
                    point(j+1,.302,.012),point(j,.302,.012)],'metal',(0,1,0))
            m.quad([(x,h+.012,z),point(j,.302,.012),point(j+1,.302,.012)],'trim',(0,1,0))
        for j in range(-2,3):
            width = .215 if abs(j)<2 else .136
            p.stripe(r,t+.09*j-.017,t+.09*j+.017,u-width,u+width,'dark','ribs',.016)
        p.count['utility_covers'] += 1
        return


def _zebras(p,r,zebras,cuts):
    k = r.key
    for t,width,half in zebras:
        n = max(6,int(round(width/.78)))
        spacing = (width-.34)/n
        stripe = min(.43,spacing*.54)
        total = 0.
        for j in range(n):
            off = (j-(n-1)/2)*spacing
            total += p.stripe(r,t-half,t+half,off-stripe/2,off+stripe/2,'white','bars')
        p.crossings.append((k,t,round(float(total/(n*stripe*2*half)),4)))
        # Right-hand traffic: +Z approaches on +X, +X approaches on -Z.
        for direction in (-1,1):
            stop = t-direction*(half+1.43)
            if any(a-.18 < stop < b+.18 for a,b in cuts):
                continue
            if any(abs(stop-q)<2.2 for q in EXISTING.get(k,())):
                continue
            side = direction if r.axis=='Z' else -direction
            # At flared crossings the stop bar follows the narrower approach.
            length = min(width,_width(r))*.5-.33
            x0,x1 = sorted([.25*side,length*side])
            p.stripe(r,stop-.17,stop+.17,x0,x1,'white','stops')
    for t in RESERVE.get(k,()):
        if k=='V12':
            continue
        for direction in (-1,1):
            stop = t-2.86*direction
            if any(a-.18<stop<b+.18 for a,b in cuts):
                continue
            if any(abs(stop-q)<2.2 for q in EXISTING.get(k,())):
                continue
            x0,x1 = sorted([-.25*direction,-direction*(_width(r)*.5-.35)])
            p.stripe(r,stop-.17,stop+.17,x0,x1,'white','stops')


def _dashes(p,r,lo,hi,offset,half,key):
    count = max(1,round((hi-lo)/5.9))
    step = (hi-lo)/count
    length = min(2.72,.46*step)
    for j in range(count):
        t = lo+(j+.5)*step
        p.stripe(r,t-length/2,t+length/2,offset-half,offset+half,key,'dashes')


def _linear(p,r,cuts):
    k = r.key
    w = _width(r)
    # V12 has an existing raised park crossing, dashes, stop bar and shoulders.
    if k=='V12':
        return
    for lo,hi in _intervals(r.start+.13,r.end-.13,cuts):
        if hi-lo<1.96:
            continue
        if w>=8.95:
            for side in (-1,1):
                p.stripe(r,lo,hi,.137*side-.066,.137*side+.066,'yellow','double')
                if w>=11.8:
                    _dashes(p,r,lo,hi,side*w*.25,.064,'white')
        elif w>=5.45:
            _dashes(p,r,lo,hi,0,.07,'yellow')
        for side in (-1,1):
            # The existing bus pocket and V11 flank strips are part of RS35.
            excludes = []
            if k=='M12' and side==-1:excludes.append((-25.9,-22.1))
            if k=='V04' and side==-1:excludes.append((36.76,49.24))
            if k=='M12' and side==1:
                excludes.append((-19.28,-11.2))
            if k=='V11':
                excludes += [(-161,-142.88),(-132.55,-104.88),(-94.6,-81)]
            for t,s in TRIM.get(k,()):
                if s==side:
                    excludes.append((t-.56,t+.56))
            for start,end in _intervals(lo,hi,excludes):
                if end-start<1.12:
                    continue
                gutter = side*(w/2-.304)
                grates = []
                if end-start>=13 and w>=6:
                    count = max(1,round((end-start)/37))
                    for j in range(count):
                        t = start+(end-start)*(j+(.34 if side<0 else .66))/count
                        grates.append((t-.54,t+.54))
                        # Metered rim and slots rise 4 mm, following the road plane.
                        p.stripe(r,t-.44,t+.44,gutter-.202,gutter+.202,'metal','drain_frame',.009)
                        for rib in range(-3,4):
                            a = t+rib*.107
                            p.stripe(r,a-.031,a+.031,gutter-.147,gutter+.147,'black','drain_slots',.013)
                for a,b in _intervals(start,end,grates):
                    if b-a>.37:
                        p.stripe(r,a,b,gutter-.053,gutter+.053,'white','edges')
        if hi-lo>=20 and w>=6:
            _round_cover(p,r,(lo+hi)/2,-1 if r.axis=='X' else 1)


def build(m,scene,skip=()):
    routes,parts = _load(scene)
    zebras = _crossings(routes)
    p = Painter(m,parts)
    for k in parts:
        if k in skip:
            continue
        r = routes[k]
        cuts = _junctions(r,routes)
        _zebras(p,r,zebras.get(k,()),cuts)
        cuts.extend((t-3.04,t+3.04) for t,_,_ in zebras.get(k,()))
        cuts.extend((t-3.15,t+3.15) for t in RESERVE.get(k,()))
        cuts.extend((t-.33,t+.33) for t in EXISTING.get(k,()))
        _linear(p,r,cuts)
    return dict(counts=dict(p.count),crossings=p.crossings,sources=sorted(p.sources))

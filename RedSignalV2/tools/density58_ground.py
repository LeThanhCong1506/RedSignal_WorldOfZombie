"""Seeded street dressing. Samples are accepted only on one continuous ground height.
Source units are props, individual fragments, repair patches, spills and tire strips.
"""
import math, random, collections
import numpy as np
from studio_v2 import read,write,D
from geometry import Model,orient
from outbreak_props import Frame
from outbreak_shopfronts import floor_sheet
from outbreak_fleet import shared_uv
from density58_plan import Survey
from density58_inventory import baseline
from apron_qa import floors
import density58_motifs as motifs
import ultra_lines

KEY='RS58Gutter'
def paint(scene):
    m=Model();ultra_lines.build(m,scene,skip=('V17','M35'))
    pts=[]
    for name,faces in m.faces.items():
        o=np.array(list(m.groups[name]['pos'].values()))
        for vs,k,_ in faces:
            if k in ('white','yellow'):
                x=(vs+o)[:,::2]
                pts.append((x.min(axis=0),x.max(axis=0)))
    return np.array(pts)

def deck(s,rows,painted):
    # Reject changes in elevation at the four corners, centre and edges.
    p=np.array([q[1:3] for q in rows])
    w,d,yaw=np.asarray([q[3:6] for q in rows]).T
    a=np.radians(yaw)
    u=np.c_[np.cos(a),-np.sin(a)]*w[:,None]*.5
    v=np.c_[np.sin(a),np.cos(a)]*d[:,None]*.5
    h=abs(u)+abs(v)
    ok=np.ones(len(rows),dtype=bool)
    for k,c,r in s.exclusions:ok &= np.any(abs(p-c)>r+h+.06,axis=1)
    # Spatially bin road paint to prevent new opaque patches crossing lines.
    groups=collections.defaultdict(list)
    for j,(x,z) in enumerate(p):
        groups[math.floor(x/15),math.floor(z/15)].append(j)
    for (x,z),ids in groups.items():
        lo=np.array([x,z])*15-3
        candidates=painted[np.all((painted[:,1]>=lo)&(painted[:,0]<=lo+21),axis=1)]
        if len(candidates):
            span=h[ids,None,:]+.021
            upper=p[ids,None,:]+span;lower=p[ids,None,:]-span
            ok[ids]&=~np.any(np.all((lower<candidates[:,1])&(upper>candidates[:,0]),axis=2),axis=1)
    for c,edges in s.parts:
        angles=edges/np.linalg.norm(edges,axis=1)[:,None]
        ok &= np.any(abs((p-c)@angles.T)>(np.linalg.norm(edges,axis=1)+h@abs(angles.T)+.025),axis=1)
    for q in read('density58_sites'):
        r=orient(q['yaw'])[::2,::2]
        ok &= np.any(abs((p-[q['x'],q['z']])@r)>[.4,1.135]+h@abs(r),axis=1)
    ix=np.flatnonzero(ok)
    grid=np.stack([p[ix]+i*u[ix]+j*v[ix] for i in (-1,0,1) for j in (-1,0,1)],axis=1)
    # Chunking keeps memory bounded even on machines running the editor.
    values=np.concatenate([floors(s.floor,b.reshape(-1,2)).reshape(-1,9)
                           for b in np.array_split(grid,1+len(grid)//1800)])
    valid=np.all(np.isfinite(values),axis=1)&(np.min(values,axis=1)>.013)
    valid&=np.ptp(np.nan_to_num(values),axis=1)<.00075
    return [(rows[i],round(float(y[4]),6)) for i,y in zip(ix[valid],values[valid])],int(values.size)

def proposals(s,rng,sites):
    read_wear=read('all57_wear')['patches']
    marks=[];light=[]
    def add(name,x,z,w,d,yaw,kind,zone):
        bucket=light if kind in ('paper','chip','file','trim') else marks
        bucket.append((name,float(x),float(z),w,d,yaw,kind,zone))
    # Use wandering groups with a wind tail, keeping most of the road legible.
    def tail(name,x,z,heading,length,spread,n,zone):
        turn=orient(heading)
        for j in range(n):
            far=(rng.random()**1.57)*length
            rel=rng.gauss(0,spread*(.55+.75*far/length))
            dx,_,dz=turn@[rel,0,far]
            kind=rng.choices(['chip','paper','trim','file'],[55,40,3,2])[0]
            if kind=='chip':
                w=rng.uniform(.046,.184)
                d=w*rng.uniform(1.02,2.24)
            elif kind=='paper':
                w=rng.uniform(.145,.281);d=w*rng.uniform(1.18,1.51)
            elif kind=='trim':w,d=.081,.492
            else:w,d=.346,.421
            add(name,x+dx,z+dz,w,d,rng.uniform(-172,171),kind,zone)
    for q in sites:
        for sign in (-1,1):
            rot=q['yaw']+(180 if sign<0 else 0)
            dx,_,dz=orient(q['yaw'])@[rng.uniform(-.54,.79),0,sign*1.18]
            tail(q['road'],q['x']+dx,q['z']+dz,rot+rng.uniform(-36,36),3.35,.57,29,'prop')
    for group in s.current+s.previous:
        for c in group:
            r=orient(c['yaw']);side=c['door'] or rng.choice([-1,1])
            cnt=68 if group in s.current else 22
            for u,v,ang in ((side*1.28,-.36,side*61),(side*.55,2.384,side*19)):
                dx,_,dz=r@[u,0,v]
                tail(c['road'],c['x']+dx,c['z']+dz,c['yaw']+ang,3.25,.73,cnt,'impact')
    # Fresh roadside material extends to the back streets. A longitudinal
    # stagger prevents equal gaps between like patches along a block.
    for n,q in s.roads.items():
        length=q.end-q.start
        if length<14 or q.width<3 or n in ('V27','M33','M35','M04','M03','M34'):continue
        axis=90 if q.axis=='X' else 0
        for j in range(max(2,round(length/28))):
            t=rng.uniform(q.start+4,q.end-4);side=rng.choice([-1,1])
            x,z,_=s.point(n,t,side,rng.uniform(-.68,.996))
            tail(n,x,z,axis+rng.choice([0,180])+rng.uniform(-31,30),3.65,.57,24,'curb')
        for j in range(max(4,round(length/2.8))):
            t=rng.uniform(q.start+3.9,q.end-3.9)
            side=rng.choice([-1,1])
            kind=rng.choice(['film','film','repair','skid'])
            half=q.width*.5
            if kind=='skid':
                if half<2.83:continue
                offset=half*.5;w,d=1.81,3.87
            elif kind=='film':
                w,d=rng.uniform(.426,1.22),rng.uniform(.873,2.84);offset=w*.58+rng.uniform(.21,.53)
            else:
                w,d=rng.uniform(.61,1.38),rng.uniform(1.01,2.342);offset=half*.51
            x,z,_=s.point(n,t,side,offset)
            if not s.along(n,x,z,2.14):continue
            if any(math.hypot(x-a,z-b)<2.3 for _,a,b,_ in read_wear):continue
            add(n,x,z,w,d,axis+rng.uniform(-.98,.98),kind,'street')
    rng.shuffle(marks);rng.shuffle(light)
    return marks,light

def select(s,scene,sites,additions,rng):
    painted=paint(scene)
    big,small=proposals(s,rng,sites)
    accepted,n=deck(s,big+small,painted)
    # The additional cars already have ten oil stains on their contact surfaces.
    goals={k:additions[k] for k in ('chip','paper','trim','file','repair','film')}
    goals.update(film=goals['film']-sum(c['damage']>=2 for c in sum(s.current,[])),skid=23)
    chosen=[];seen=[];taken=collections.Counter();bins=collections.defaultdict(list)
    for q,y in accepted:
        name,x,z,w,d,yaw,kind,zone=q
        if taken[kind]>=goals[kind]:continue
        if kind in ('repair','film','skid'):
            if any(math.hypot(x-a,z-b)<(d+breadth)*.5+.39 for a,b,breadth in seen):continue
            seen.append((x,z,d))
        else:
            ix,iz=math.floor(x),math.floor(z)
            gap=.278 if kind in ('file','trim') else (.134 if kind=='paper' else .067)
            if any((x-a)**2+(z-b)**2<(gap+tol)**2 for u in range(ix-1,ix+2) for v in range(iz-1,iz+2) for a,b,tol in bins[u,v]):continue
            bins[ix,iz].append((x,z,gap))
        chosen.append([*q,y]);taken[kind]+=1
    print('selected',dict(taken),'floor probes',n,flush=True)
    assert taken==goals,(taken,goals)
    return chosen,n

def place(m,x,z):
    a,b=np.clip(np.floor((np.array([x,z])+200)/100).astype(int),0,3)
    m.group('Scatter%d%d'%(a,b),(100*a-150,0,100*b-150))

def mark(f,key,w,d,j,rng):
    def p(a,b,h):return f.p(w*a,h,d*b)
    def sheet(a,b,c,e,h,ink):
        f.m.quad([p(a,b,h),p(a,e,h),p(c,e,h),p(c,b,h)],ink,(0,1,0))
    if key=='chip':
        ink=rng.choice(['shard','chip','shard','dust','stone','glasslit','rust','dirtyWhite','char','metal'])
        a,b,c=p(-.48,-.39,.005),p(.471,-.473,.006),p(.128,.481,.008)
        top=p(-.033,.102,rng.uniform(.018,.048))
        if j%4==0:
            for u,v in ((a,b),(b,c),(c,a)):f.m.quad([u,v,top],ink,(0,1,0))
        else:f.m.quad([a,b,c],ink,(0,1,0))
    elif key=='paper':
        h=rng.uniform(.008,.014)
        f.m.quad([p(-.5,-.5,h),p(.5,-.5,h),p(.5,.5,h+rng.uniform(.0,.041)),p(-.5,.5,h)],
                 rng.choice(['news','news','notice','ticket','letter','letter','dust','ivory']),(0,1,0))
    elif key=='trim':
        f.box((0,.024,0),(w,.048,d),'dirtyMetal')
        sheet(-.35,-.47,.17,.45,.05,'rust')
    elif key=='file':
        f.box((0,.016,0),(w,.032,d),'board')
        floor_sheet(f,0,.035,0,8,'letter',.239,.296)
    elif key=='film':
        ink=rng.choice(['slip','slick','cinder','slick'])
        h=.0057+.00024*(j%4)
        circle=[]
        for i in range(13):
            theta=i*math.tau/13
            r=rng.uniform(.295,.492)
            circle.append(p(math.sin(theta)*r,math.cos(theta)*r,h))
        for i,v in enumerate(circle):
            f.m.quad([p(0,0,h),v,circle[i-1]],ink,(0,1,0))
        for i in (4,9):
            f.m.quad([p(.045,.044,.008),.68*circle[i]+.32*circle[i-1]+[0,.002,0],
                      .31*circle[i]+.69*circle[i-1]+[0,.002,0]],'dirtyMetal' if ink=='slip' else 'cinder',(0,1,0))
    elif key=='repair':
        sheet(-.5,-.468,.5,.468,.0037,'char')
        sheet(-.465,-.45,.465,.45,.0055,'asphalt' if j%2 else 'scorched')
        for sign in (-1,1):
            for t in (-.323,.12,.347):
                u=sign*rng.uniform(.306,.43)
                f.m.quad([p(u,t-.041,.008),p(u,t+.015,.008),p(.49*sign,t-.049,.008)],'rubber',(0,1,0))
    elif key=='skid':
        # One worn-out pair loses the last three segments on the left.
        bias=rng.uniform(-.104,.104)
        for side in (-1,1):
            for i in range(2 if j==0 and side<0 else 5):
                a=side*.301+bias*(i/4)**2
                b=-.48+.188*i
                sheet(a-.041,b,a+.041,b+.182,.0061,'rub' if i<3 else 'cinder')
    else:raise KeyError(key)

def export(scene,*,rebake=False):
    s=Survey(scene)
    report=baseline()
    add=report['nearest_add']
    assert add['scenes']==16 and add['posts']==13 and add['skid_strips']==227
    sites=read('density58_sites')
    rng=random.Random(582117)
    rows,n=select(s,scene,sites,add,rng)
    m=Model();seen=collections.Counter()
    for q in sites:
        x,y,z=q['x'],q['y'],q['z']
        place(m,x,z)
        motifs.draw(Frame(m,(x,y,z),q['yaw']),q['index'],random.Random(42196+q['index']))
    for name,x,z,w,d,yaw,kind,zone,y in rows:
        place(m,x,z)
        mark(Frame(m,(x,y,z),yaw),kind,w,d,seen[kind],rng);seen[kind]+=1
    assert all(not g['colliders'] for g in m.groups.values())
    uv=shared_uv()
    assert not m.signs
    key=KEY
    changed={q['index'] for q in sites if q['index'] in {1,2,6,8,9,13}}
    if rebake:
        key='RS58Margins'
        touched=set()
        for q in sites:
            if q['index'] in changed:
                place(m,q['x'],q['z'])
                touched.add(m.k)
        assert rows==read('density58_placements') and len(touched)==5
        for k in list(m.groups):
            if k not in touched:
                del m.groups[k],m.faces[k]
    m.save(key,atlas_fn=lambda *_:uv)
    mat=read('RS54Outbreak_lib')['material']
    write(key,[dict(q,material=mat) for q in read(key)])
    if rebake:
        old={q['name']:q for q in read(KEY)}
        for q in read(key):
            assert q['triangles']==old[q['name']]['triangles']
        return
    write('density58_placements',rows)
    report.update(roads=sorted(set(q[0] for q in rows)|{q['road'] for q in sites}),
                  probes=n,zones=dict(collections.Counter(q[-2] for q in rows)),
                  added=dict(seen),car_stains=sum(c['damage']>=2 for c in sum(s.current,[])))
    write('density58_summary',report)
    print('roads',len(report['roads']),'zones',report['zones'])

if __name__=='__main__':
    import sys
    export(read('density58_before'),rebake='--margins' in sys.argv)

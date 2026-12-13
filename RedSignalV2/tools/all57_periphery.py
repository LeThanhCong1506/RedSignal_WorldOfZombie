"""Fixed survey poses for the city limits and tree bases. Positive Z is north."""
POSES=[
    ('borderSouth',[-42.95,1.82,-163.6],[3,181,0]),
    ('borderEast',[172.76,1.86,-48.91],[2,89,0]),
    ('borderWest',[-172.88,1.84,14.09],[3,269,0]),
    ('borderNorth',[-97.02,1.86,176.6],[4,2,0]),
    ('borderQuay',[131.94,1.86,174.55],[1,4,0]),
    ('borderSE',[176.46,2.56,-164.76],[4,135,0]),
    ('borderUpper',[-160.57,15.7,-96.09],[12,247,0]),
    ('greenB',[21.37,1.9,42.11],[22,248,0]),
    ('greenC',[-21.1,1.84,59.14],[21,68,0]),
    ('greenTree',[-31.91,1.89,-43.84],[19,327,0]),
    ('greenBelt',[-56.14,1.76,128.18],[10,31,0]),
    ('greenHedge',[62.6,1.76,149.52],[12,205,0]),
    ('greenPalm',[-154.77,1.8,-44.28],[16,316,0])]

import math
import random
import numpy as np
from geometry import xyz
from navigation import active_list
from outbreak_props import Frame
from ultra_validation import _wells

# Frame +Z always faces back towards the playable district. The ground beyond
# the parapet is a skirt for the skyline only. It has no walking surface.
LIMITS=[
 ('South',(0,0,-180.50),0,195.50,8.99,1.57),
 ('West',(-195.50,0,7.5),90,188.00,9.53,2.29),
 ('East',(195.50,0,7.5),270,188.00,9.53,1.79),
 ('North',(0,0,195.50),180,195.50,9.95,1.17)]

def face(f,x,h,z,w,dh,finish):
    f.m.quad([f.p(x+u*w/2,h+v*dh/2,z) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]],
             finish,f.r[:,2])

def ground(f,l,r,z,t,h,key):
    f.m.quad([f.p(l,h,z),f.p(l,h,t),f.p(r,h,t),f.p(r,h,z)],key,(0,1,0))

def tower(f,u,z,w,d,h,rng,distant):
    # Back faces are culled. Joint-free slabs have 4 m bays, with setbacks
    # every fourth storey. Shorter facades are factories facing the channel.
    bands=1 if h<=13 else round(h/12.5)
    key='slate'
    for i in range(bands):
        a=i*h/bands-.12;b=(i+1)*h/bands-.12
        face(f,u,(a+b)/2,z,w,b-a,key)
        for side in (-1,1):
            x=u+side*w*.5
            f.m.quad([f.p(x,y,t) for y,t in ((a,z),(b,z),(b,z-d),(a,z-d))],
                     key,f.r[:,0]*side)
    ground(f,u-w/2,u+w/2,z-d,z,h-.12,'dark')
    if not distant:
        # The plant room and strip under the coping break up identical rooflines.
        face(f,u,h-.306,z+.014,w,.338,rng.choice(['stone','scorched','metal']))
        if rng.random()<.56:
            f.box((u+.177*w,h+.735,z-d*.407),(w*.39,1.71,d*.43),'dark')
        if rng.random()<.62:
            face(f,u,h*.124,z+.028,w,h*.251,rng.choice(['brick','vents','dirtyMetal']))
        for side in (-1,1):
            face(f,u+side*(w*.48),h*.494,z+.039,w*.036,h*.988,'trim')

def crane(f,u,h,s):
    # Channel gantry on the opposite quay.
    for x in (u-3.44,u+3.44):
        f.beam((x,0,-24.3),(u,h,-24.3),.63,.69,'dirtyRed')
    f.box((u,h-1.19,-24.3),(4.732,2.38,4.09),'dirtyGold')
    f.box((u+1.06*s,h-.93,-22.27),(1.947,1.129,.077),'black')
    f.box((u+4.74*s,h+.27,-24.3),(24.451,.601,.707),'dirtyRed')
    f.box((u-5.746*s,h-.56,-24.3),(3.209,2.24,2.21),'dark')
    for x in (u-4*s,u+15*s):
        f.beam((x,h+.48,-24.33),(u,h+5.414,-24.33),.099,.101,'scorched')
    f.box((u,h+2.916,-24.3),(.297,5.011,.324),'dirtyRed')
    for dx in (-.108,.108):
        f.box((u+12.87*s+dx,h-2.99,-24.3),(.074,6.1,.072),'char')
    f.box((u+12.87*s,h-6.06,-24.3),(.756,.594,.505),'warning')

def fringe(m,side,origin,yaw,half,depth,height,seed):
    rng=random.Random(seed)
    f=Frame(m,origin,yaw)
    for j in range(3):
        a,b=-half+j*half*2/3,-half+(j+1)*half*2/3
        c=(a+b)/2
        m.group('Edge57'+side+str(j),f.p(c,0,0))
        # Only the parapet itself is solid. All four runs are on the existing
        # foundation, and stop before their outer face reaches the actual edge.
        f.box((c,(height-.022)/2,0),(b-a,height+.022,.362),'concrete',True)
        f.box((c,height+.04,0),(b-a,.081,.437),'dirtyMetal')
        f.box((c,.153,.212),(b-a,.311,.086),'scorched')
        for t in range(17):
            l=a+(b-a)*t/17;r=a+(b-a)*(t+1)/17
            # Never cover through roads or the existing footways.
            if side in ('South','North'):
                # Across the full width of the corners. The south sidewalk
                # only reaches +/-180.8, close its side returns separately.
                ground(f,l,r,.181,depth,.012,'concrete')
            else:
                half_near,half_far=(-178.04,178.91) if side=='West' else (-178.91,178.04)
                left=max(l,half_near);right=min(r,half_far)
                if right>left:ground(f,left,right,.181,depth,.012,'concrete')
            face(f,(l+r)*.5,(height+.308)/2,.187,r-l-.044,height-.313,
                 rng.choice(['stone','concrete','dirtyWhite','concrete']))
            face(f,l+.023,height*.5,.196,.073,height,'dark')
            if t%2==1:
                face(f,(l+r)*.5,height*.749,.209,r-l-.044,.085,'dirtyGold' if side=='South' else 'trim')
            for p in range(3):
                x=rng.uniform(l+.1,r-.1)
                f.m.quad([f.p(x,height,.203),f.p(x+.095,height,.203),
                          f.p(x+.048,height-rng.uniform(.116,height*.58),.203)],
                         rng.choice(('dirtyMetal','dust','rust')),f.r[:,2])
        if side=='South' and j!=1:
            if j==0:ground(f,-185.969,-180.81,depth,10.492,.012,'concrete')
            else:ground(f,180.81,185.969,depth,10.492,.012,'concrete')
        north=side=='North'
        ground(f,a,b,-21,-.179,-.012,'slip' if north else 'asphalt')
        ground(f,a,b,-109,-21,-.009,'dark')
        if north:
            f.box((c,.369,-21.5),(b-a,.795,1.02),'concrete')
            if j!=1:crane(f,c+(-3.6 if j==0 else -31.92),16.4+2*j,1 if j else -1)
        if side=='South':
            f.box((c,6.07,-5.681),(b-a,1.129,7.821),'dark')
            f.box((c,6.748,-1.803),(b-a,.76,.428),'dirtyWhite')
            f.box((c,7.536,-1.802),(b-a,.105,.139),'metal')
            for x in np.linspace(a+5,b-5,6):
                f.box((x,2.72,-4.547),(1.751,5.561,2.321),'concrete')
                f.box((x,5.06,-4.641),(2.6,.959,4.938),'dirtyMetal')
                f.box((x,7.33,-1.802),(.157,.57,.156),'dirtyMetal')
        # Skirts at the ends close off white gaps when looking sharply along
        # the boundary. They are visual backdrop, never collidable expansion.
        for edge in (-1,1):
            if (j,edge) in ((0,-1),(2,1)):
                x=(a if edge<0 else b)
                if side in ('West','East'):
                    ground(f,min(x,x+edge*109),max(x,x+edge*109),-109,.18,-.018,'dark')
                tower(f,x-edge*1.81,-14 if not north else -28,12.7,10.5,22.8,rng,True)
        for k in range(6):
            u=a+(b-a)*(k+.5)/6
            z=-(rng.uniform(26.4,32.5) if north else rng.uniform(11.5,18.14))
            tower(f,u,z,rng.uniform(13.47,19.91),rng.uniform(10.41,15.4),
                  3.12*rng.randint(3,10 if not north else 6),rng,False)
        for k in range(4):
            u=a+(b-a)*(k+.363)/4
            z=-rng.uniform(53,68)
            tower(f,u,z,rng.uniform(17,23),rng.uniform(14,21),3.12*rng.randint(8,16),rng,True)
        if side in ('West','East') and j==1:
            u=-6.5 if side=='West' else -56.5
            f.box((u,1.192,.244),(5.098,.91,.089),'dark')
            m.sign(f.p(u,1.192,.295),5.016,.817,'WEST LINE   /   SHUT' if side=='West' else 'NO TRANSIT   /   07',yaw,'red')
            for offset in (-2.31,2.31):
                f.box((u+offset,1.69,.3),(.204,.104,.126),'amber')

def vec2(a):
    return np.array([math.cos(a),0,math.sin(a)])

UP=np.array([0,1,0])
def rosette(m,p,h,n,rng,drop=.008):
    # Angular blade with a turned tip. Shared seam at the crown, splayed fans.
    angle=rng.random()*math.tau
    for j in range(n):
        a=angle+j*2.4+rng.uniform(-.17,.17)
        r=vec2(a)
        w=vec2(a+math.pi*.5)*h*rng.uniform(.106,.227)
        q=p+r*h*rng.uniform(.448,.85)+UP*h*rng.uniform(.27,1.06)
        root=p-UP*drop
        mid=(q+root)*.5+h*UP*.159
        k=rng.choice(('foliage','foliage','foliage','foliage','dirtyGreen','dust'))
        # Two-sided for low grazing shots in the overcast scene.
        pts=[root,mid+w,q,mid-w]
        m.quad(pts,k,UP)
        m.quad(pts,k,-UP)

def litter(m,p,r,n,rng):
    for j in range(n):
        a=rng.random()*math.tau
        c=p+vec2(a)*r*rng.uniform(.52,1.01)
        d=rng.uniform(0,math.tau)
        l=vec2(d)*rng.uniform(.049,.096)
        w=vec2(d+math.pi*.5)*rng.uniform(.021,.05)
        m.quad([c-l,c+w+UP*.019,c+l,c-w+UP*.007],rng.choice(('rust','dust','dirtyGold','foliage')),UP)

def roots(m,p,size,n,rng):
    # Tapered root flares start inside the shaft, stay inside the dirt disk,
    # and sink their tips into the local cap.
    for i in range(n):
        a=math.tau*(i+rng.random()*.63)/n
        u=vec2(a);v=vec2(a+math.pi*.5)
        start=p+u*.108+UP*rng.uniform(.083,.181)
        tip=p+u*rng.uniform(.39*size,.75*size)-UP*.006
        hinge=(start+tip)*.5+.021*UP
        for s in (-1,1):
            side=p+u*.151+v*s*.114-UP*.008
            m.quad([side,start,hinge,tip],'mulch',UP)

def dirt(m,p,radius):
    for j in range(10):
        r=math.tau*j/10;t=math.tau*(j+1)/10
        m.quad([p+UP*.043,p+radius*vec2(r),p+radius*vec2(t)],'mulch',UP)

def landscaping(m,scene):
    live={q['id']:q for q in active_list(scene)}
    wells=_wells(live)
    assert len(wells)==18
    hosts=[q for q in live.values() if q.get('itemId') in (86,146,148)]
    rng=random.Random(17131)
    for q in hosts:
        x,y,z=xyz(q);name=q['name'];key=q['itemId']
        # Four wider bins for the very sparse perimeter dressing.
        gx,gz=(int((n+200)//100) for n in (x,z))
        if name.startswith(('Outer district palm','RS29 Street palm')):
            gx=0 if x<0 else 3
            gz=0 if z<0 else 3
        label='Verge57%d%d'%(gx,gz)
        def start():
            m.group(label,(gx*100-150,0,gz*100-150))
        if (x,z) in wells:
            start()
            c,h,_=wells[x,z]['soil'];p=c+UP*(h[1]+.005)
            # Jointed edge and channels, without lifting the player surface.
            f=Frame(m,p)
            ground(f,-.935,.935,-.935,.935,0,'mulch')
            for s in (-1,1):
                ground(f,-.978,.978,.931*s,.98*s,.003,'dirtyMetal')
                ground(f,.931*s,.98*s,-.931,.931,.003,'dirtyMetal')
            roots(m,p,.918,5,rng)
            litter(m,p+UP*.003,.801,8,rng)
            offset=rng.random()*math.tau
            n=6 if abs(x-19)<.01 or abs(x+18.85)<.01 else 3
            for j in range(n):
                d=vec2(offset+j*math.tau/n)*rng.uniform(.517,.704)
                rosette(m,p+d,rng.uniform(.203,.358),6 if n==6 else 4,rng)
        elif key==86:
            # The original winter tree supplies the crown. Only roots and
            # patches of lower foliage are drawn near its measured trunk.
            start()
            ground_y=.15 if name.startswith('Greenbelt') else {
                -33.75:.1155,25.8:.1155,-52.85:.208,28.85:.015}[x]
            p=np.array([x,ground_y+.006,z])
            dirt(m,p,.719)
            roots(m,p+.033*UP,.926,4,rng)
            for j in range(2):
                r=vec2(j*math.pi+rng.random())
                rosette(m,p+r*.451,.362,4,rng,.034)
        elif key==148:
            start()
            # Hide the uniformly clipped hedge base with an uneven, low fringe.
            p=np.array([x,.15,z])
            for j in (-1,1):
                rosette(m,p+np.array([j*.656,0,1.302+rng.uniform(-.21,.22)]),rng.uniform(.57,.942),5,rng)
        elif name.startswith('North promenade palm'):
            start()
            p=np.array([x,.155,z])
            dirt(m,p,.683)
            roots(m,p+.03*UP,.956,3,rng)
            rosette(m,p+vec2(rng.random()*math.tau)*.449,.442,4,rng,.009)
        elif name.startswith(('RS29 Street palm','Outer district palm')):
            start()
            # The RS29 decorative collar lies above the street deck.
            # Patches are rooted in the deck even where a raised ring exists.
            p=np.array([x,.044 if name=='Outer district palm 12' else y+.015,z])
            for j in range(2):
                r=vec2(j*math.pi+rng.random())
                rosette(m,p+r*.486,rng.uniform(.384,.512),4,rng)
    assert all(not grp['colliders'] for name,grp in m.groups.items() if name.startswith('Verge57'))

def build(m,scene):
    foundations=[e for e in active_list(scene) if e['name'].startswith('Outer foundation consolidated')]
    assert len(foundations)==4
    for e in foundations:
        c=e['colliders'][0]
        surface=xyz(e)[1]+xyz(e,'scale')[1]*(xyz(c)[1]+xyz(c,'size')[1]/2)
        assert abs(surface+.0085)<.0001
    for j,entry in enumerate(LIMITS):
        fringe(m,*entry,576+j)
    landscaping(m,scene)

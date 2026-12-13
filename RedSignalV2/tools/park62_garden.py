"""The Remembrance Walk between Meridian's old approach and Tower D."""
import math
import random
import numpy as np
from PIL import Image
from outbreak_props import Frame
from extraction59_park import rect, arrow

LEVEL=.207
K=math.sqrt(2)-1
L=11.3*math.sqrt(2)

def views():
    return {
        'park62Plan':([17,31,85],[89.99,0,0]),
        'park62Entry':([14,1.75,73.18],[2,29,0]),
        'park62Pool':([16,1.84,80],[7,345,0]),
        'park62Ribbon':([14,1.82,77.4],[7,45,0]),
        'park62Sky':([28,17,67],[24,330,0]),
        'park62North':([25.3,1.84,96.5],[7,209,0]),
        'park62Tower':([24,1.82,87.6],[-8,4,0]),
    }

def changes(scene):
    e=next(q for q in scene if q['id']=='SmpKJB9G')
    assert e['name']=='Tower arrival court' and not e.get('scripts')
    return {e['id']:dict(ActiveSelf=False)}

def walks():
    return [[(14,.0595,74.64),(14,LEVEL,77.4),(25.3,LEVEL,88.7),
             (25.3,LEVEL,96),(25.3,.17,98.24)]]

def atlas(signs,path):
    from extraction59_build import atlas as base
    assert len(signs)<=32
    uv=base(signs,path)
    with Image.open(path) as sheet:im=sheet.convert('RGB')
    r=np.random.default_rng(6208)
    y,x=np.indices((256,256))
    palette=dict(lagoon='385e62',pebble='908b7b',porphyry='484445',corten='a0492b',
                 russet='944029',saffron='c37131',butter='e8ac48',moss='687044')
    for i,(key,c) in enumerate(palette.items()):
        field=r.normal(0,5,x.shape)
        def noise(w,h):
            a=Image.fromarray(r.integers(0,255,(h,w),dtype='uint8'))
            return np.asarray(a.resize((256,256),Image.Resampling.BICUBIC),float)/128-1
        if i==0:
            waves=noise(9,96)
            field=waves*14+noise(5,25)*12+noise(3,4)*16+np.maximum(0,waves-.68)*103
            field-=np.maximum(0,16-np.minimum(x,255-x))*1.45
        elif i<3:
            field+=noise(42,44)*6+noise(6,8)*5
            field-=np.maximum(0,8-np.minimum.reduce([x,y,255-x,255-y]))*4
        elif i==3:field+=noise(27,5)*19+noise(65,4)*12+noise(10,12)*9
        else:
            field+=noise(28,33)*23+noise(11,8)*24+noise(6,4)*13
            field+=(126-y)*.16
        tile=Image.fromarray(np.clip(np.array(list(bytes.fromhex(c)))+field[...,None],0,255).astype('uint8'))
        a=i*256;b=1536
        im.paste(tile,(a,b))
        uv[key]=((a+5)/2048,1-(b+251)/2048,(a+251)/2048,1-(b+5)/2048)
    im.save(path)
    return uv

def path(m):
    m.group('Garden62Walk',(19.65,0,83.05))
    # Share one miter line at each elbow, including edging and drainage strips.
    def section(i,u):
        return np.array([(14+u,.071,74.64),(14+u,.207,77.4-K*u),
                         (25.3+u,.207,88.7-K*u),(25.3+u,.207,96),(25.3+u,.17,98.24)][i])
    r=random.Random(62)
    for i,n in enumerate((3,16,7,2)):
        def pt(u,t,h=0):
            return (1-t)*section(i,u)+t*section(i+1,u)+[0,h,0]
        def ribbon(a,b,st,en,key,h):
            m.quad([pt(a,st,h),pt(a,en,h),pt(b,en,h),pt(b,st,h)],key,(0,1,0))
        # A miter on a sloping ribbon twists the base quad. Divide the
        # bedding at each elevation change to keep it below the pavers.
        if i==0:
            for t in range(n):
                ribbon(-2.2,2.2,t/n,(t+1)/n,'porphyry',-.021)
        else:ribbon(-2.2,2.2,0,1,'pebble',-.019)
        for side in (-1,1):
            p=pt(2.2*side,0);q=pt(2.2*side,1)
            m.quad([p,q,q-[0,.22,0],p-[0,.22,0]],'pebble',(side,0,0))
            for a,b,key in ((1.80,1.87,'amber'),(1.87,2.08,'grid'),(2.08,2.2,'stone')):
                ribbon(a*side,b*side,0,1,key,0)
        for t in range(n):
            for j in range(4):
                c=(j-1.5)*.90
                ribbon(c-.445,c+.445,(t+.005)/n,(t+.995)/n,
                       r.choice(('floor','concrete','concrete','stone','floor')),0)
    # Shallow height increments at entry and the door apron.
    for z,h,d in [(75.04,.10,.8),(75.84,.14,.8),(76.94,.207,1.40)]:
        m.collision((14,h-.10,z),(4.4,.20,d))
    f=Frame(m,(14,0,77.4),45)
    m.collision(f.p(0,.107,L/2),(4.4,.20,L+1.86),45)
    m.collision((25.3,.107,92.15),(4.4,.20,7.70))
    m.collision((25.3,.089,96.56),(4.4,.20,1.12))
    m.collision((25.3,.07,97.68),(4.4,.20,1.12))
    for v in (1.6,2.2,13.6,14.2):arrow(m,*f.p(0,.217,v),45,'yellow',.80)
    for z in (92.9,93.5):arrow(m,25.3,.218,z,0,'yellow',.80)
    # Join the west and north park paths at the head of the basin.
    for x,z,w,d in [(12.56,91.17,14.32,1.88),(20.76,90.71,2.08,4.58)]:
        m.box((x,.086,z),(w,.176,d),'porphyry')
        m.collision((x,.09,z),(w,.18,d))
        a,b=round(w),round(d)
        for j in range(a):
            for k in range(b):
                rect(m,x+w*((j+.5)/a-.5),.18,z+d*((k+.5)/b-.5),w/a-.014,d/b-.014,r.choice(('concrete','floor')))
    # Narrow stone spur between the pool end and the walk. Clip against the
    # diagonal instead of overlapping the main path at the join.
    for j in range(2):
        xa=19.72+1.04*j
        xb=xa+1.04
        m.quad([(x,.18,z) for x,z in ((xa,88.42),(xb,88.42),(xb,xb+63.4+2.2*math.sqrt(2)),
                                   (xa,xa+63.4+2.2*math.sqrt(2)))],'stone',(0,1,0))
        join=xa+63.4+2.2*math.sqrt(2)
        m.collision(((xa+xb)/2,.09,(88.42+join)*.5),(1.04,.18,88.42-join))
    m.box((9.38,.034,75),(.92,.072,.92),'pebble')

def basin(m):
    m.group('Garden62Basin',(13.6,0,84.5))
    f=Frame(m,(14,0,77.4),45)
    u,v=-5.28,4.68
    f.box((u,.193,v),(4.26,.39,10.70),'porphyry',True)
    # The water sits within the parapet. Thin pale seams catch the waterline.
    for sign in (-1,1):
        f.box((u+sign*2.04,.438,v),(.18,.16,10.70),'pebble')
        f.box((u+sign*2.04,.534,v),(.225,.046,10.74),'stone')
        f.box((u+sign*1.951,.442,v),(.034,.025,10.33),'amber')
        f.box((u,.439,v+sign*5.26),(3.90,.16,.18),'pebble')
        f.box((u,.534,v+sign*5.26),(3.85,.046,.225),'stone')
    for k in range(3):
        rect(m,*f.p(u,.413,v+(k-1)*3.45),3.90,3.45,'lagoon',45)
    # Broad, dark granite edge at knee height with timber slats inset.
    f.box((-2.69,.115,v),(.93,.237,10.71),'pebble',True)
    for center in (.96,5.24,8.62):
        f.box((-2.85,.394,center),(.57,.35,2.23),'porphyry',True)
        for a in range(4):
            f.box((-3.068+a*.146,.607,center),(.136,.082,2.29),'wood')
        for side in (-1,1):
            f.box((-2.85,.586,center+side*1.02),(.626,.036,.068),'metal')
    # The folded paper birds are echoed in the engraved memorial on the plinth.
    f.box((u,.525,6.65),(2.60,.24,3.47),'pebble')
    # Block the raised plinth and the central span of the fins even when
    # approaching from the back of the pool or after jumping onto its edge.
    m.collision(f.p(u,.72,6.65),(2.40,.64,3.27),45)
    m.collision(f.p(u,2.56,6.65),(1.19,3.04,2.42),45)
    f.box((u,.736,6.65),(2.40,.23,3.27),'porphyry')
    f.box((u,.861,6.65),(2.16,.036,3.13),'amber')
    f.box((u,.958,6.65),(2.11,.16,3.06),'porphyry')
    m.sign(f.p(u+1.066,.96,6.65),2.39,.156,'IN REMEMBRANCE',135,'black')
    m.sign(f.p(u,.733,5.003),2.06,.202,'NORTH PARK  /  07',225,'black')
    # Slim origami-like corten fins. Stagger the folds to keep gaps in silhouette.
    for i,(dx,dz,h,w) in enumerate([(-.45,-.98,2.07,.44),(.19,-.39,3.58,.51),
                                    (-.39,.29,4.64,.55),(.34,.98,2.66,.48)]):
        a=Frame(m,f.p(u+dx,1.03,6.65+dz),45+i*29)
        bend=(-1)**i*.34
        for sign in (-1,1):
            edge=[a.p(bend*t+sign*w*span,h*t,0) for t,span in [(0,.57),(.66,1),(1,0)]]
            crease=[a.p(bend*t,h*t,.33*(1-t)+.07) for t in [0,.66,1]]
            for pts in ([edge[0],edge[1],crease[1],crease[0]],[edge[1],edge[2],crease[2],crease[1]]):
                m.quad(pts,'corten',a.r[:,2])
                m.quad(pts,'amber',-a.r[:,2])
        a.beam((0,0,.33),(bend,h,.07),.029,.028,'yellow')
    r=random.Random(404)
    for i in range(24):
        dx,dz=r.uniform(-1.66,1.66),r.uniform(-.15,4.65)
        if i%3==1:dz=r.uniform(8.63,9.71)
        rect(m,*f.p(u+dx,.423,dz),r.uniform(.064,.136),.039,r.choice(('saffron','butter','ivory')),r.randrange(180))
    for k in range(8):
        z=2.32+r.random()*1.36
        h=r.uniform(.081,.212)
        a=-3.06+r.random()*.51
        f.box((a,.235+h/2,z),(.09,h,.09),'ivory' if k%2 else 'red')
        f.box((a,.25+h,z),(.047,.034,.047),'lamp')


def canopy(m,r,p,w,h,d,key,under):
    # Tapered crowns with ragged edge silhouettes, closed from below for the
    # return view from the tower. Five-sided fruiting clusters read at distance.
    a=r.random()*math.tau
    ring=[]
    for j in range(5):
        theta=a+j*math.tau/5
        ring.append(np.array([math.cos(theta)*w*r.uniform(.87,1.12),h*r.uniform(-.24,.21),
                              math.sin(theta)*d*r.uniform(.92,1.08)]))
    p=np.array(p)
    top=p+[r.uniform(-.19,.22)*w,h*.83,r.uniform(-.24,.17)*d]
    def normal(b):
        t=b/[w,h,d]
        return t/np.linalg.norm(t)
    for i,b in enumerate(ring):
        c=ring[(i+1)%5]
        m.quad([p+b,p+c,top],key,(0,1,0),[normal(b),normal(c),[0,1,0]])
        if p[1]>.97 or p[1]-h*.79>.42:
            m.quad([p+b,p+c,p-[0,h*.73,0]],under,(0,-1,0),[normal(b),normal(c),[0,-1,0]])

def tree(m,r,x,y,z,h,colors):
    f=Frame(m,(x,y,z),r.randrange(360))
    f.tube((0,-.06,0),(.06,h*.39,.09),h*.027,'bark',7)
    f.tube((.06,h*.37,.09),(-.11,h*.84,.02),h*.018,'bark',6)
    m.collision((x,y+h*.245,z),(.32,h*.49,.32))
    for j in range(7):
        a=j*2.40
        span=r.uniform(.19,.30)*h if j<6 else h*.12
        start=(.03,h*(.32+j*.042),.066)
        t=span*math.cos(a),h*(.54+j*.045),span*math.sin(a)
        elbow=(t[0]*.56,(t[1]+start[1])*.48,t[2]*.41)
        # Joined, tapered branches. No caps buried in the bark or foliage.
        a0,a1,a2=(f.p(*s) for s in (start,elbow,t))
        u=np.cross(a2-a0,[0,1,0])
        u=u/np.linalg.norm(u)
        v=np.cross(a2-a0,u);v=v/np.linalg.norm(v)
        n=(u,v,-u,-v)
        for k,axis in enumerate(n):
            other=n[(k+1)%4]
            for o,end,first,last in ((a0,a1,.013,.009),(a1,a2,.009,.004)):
                m.quad([o+h*first*axis,o+h*first*other,end+h*last*other,end+h*last*axis],
                       'bark',axis+other,[axis,other,other,axis])
        p=f.p(*t)
        w=h*r.uniform(.152,.225)
        canopy(m,r,p,w,w*.72,w,colors[1] if j<5 else colors[2],colors[0])
        for i in range(3):
            angle=i*2.094+j
            b=np.array([math.sin(angle)*w*.55,w*r.uniform(-.16,.50),math.cos(angle)*w*.56])
            canopy(m,r,p+b,.56*w,w*.39,w*.55,r.choice(colors[1:]),colors[0])
        for i in range(5):
            angle=i*1.257+j
            b=p+[math.sin(angle)*w*.84,w*r.uniform(-.28,.25),math.cos(angle)*w*.84]
            edge=np.array([math.sin(angle)*.21,-.14,math.cos(angle)*.21])
            side=np.array([math.cos(angle)*.095,0,-math.sin(angle)*.095])
            pts=[b-edge,b+side,b+edge,b-side]
            m.quad(pts,colors[2],(0,1,0))
            m.quad(pts,colors[1],(0,-1,0))

def terrace(m,r,x,z,w,d,h,yaw,variant):
    f=Frame(m,(x,0,z),yaw)
    f.box((0,h*.5-.02,0),(w,h+.04,d),'porphyry',True)
    f.box((0,h+.042,0),(w+.04,.088,d+.04),'pebble')
    rect(m,*f.p(0,h+.094,0),w-.26,d-.26,'soil',yaw)
    palettes=[('bay','olive','sage'),('olive','moss','reed'),('russet','saffron','butter')]
    for sign in (-1,1):
        f.box((sign*(w*.5+.021),h-.038,0),(.024,.05,d*.97),'corten')
    n=max(3,round(d/.60))
    rad=min(.56,w*.30)
    for j in range(n):
        c=(j+.5)*(d-.45)/n-(d-.45)*.5
        for sign in (-1,1):
            g=sign*w*.19
            palette=palettes[variant if j%6<4 else 0]
            p=f.p(g,h+.23,c)
            size=r.uniform(.77,1.23)
            canopy(m,r,p,rad,.37*size,.55,palette[1],palette[0])
            canopy(m,r,p+[.04,.19*size,.03],rad*.65,.26*size,.38,palette[2],palette[1])
            # Grass spikes and clustered flowering tips break the terrace contour.
            for k in range(2):
                a=r.uniform(-.22,.22)
                p=f.p(g+a,h+.10,c+r.uniform(-.11,.11))
                v=p+f.r@[r.uniform(-.24,.24),r.uniform(.47,.95)*size,r.uniform(-.26,.25)]
                edge=f.r@[.046,0,.047]
                m.quad([p+edge,p-edge,v],palette[2],f.r[:,0])
                m.quad([p+edge,p-edge,v],palette[1],-f.r[:,0])

def gardens(m):
    r=random.Random(6227)
    m.group('Garden62West',(10,0,83))
    for dims in [(6.12,78.15,2.38,4.66,.26,0,0),(6.17,84.18,2.14,6.34,.49,0,1),
                 (9.37,88.93,1.71,8.47,.38,90,0)]:
        terrace(m,r,*dims)
    f=Frame(m,(14,0,77.4),45)
    x,_,z=f.p(-8.39,0,2.82)
    terrace(m,r,x,z,1.49,5.75,.29,45,2)
    tree(m,r,6.12,.33,78.24,5.8,('russet','saffron','butter'))
    tree(m,r,6.24,.56,83.47,6.7,('bay','olive','moss'))
    tree(m,r,11.43,.45,88.86,5.2,('russet','saffron','butter'))
    m.group('Garden62East',(24,0,81))
    for vv,uu,length,high,var in [(3.32,3.16,3.38,.27,1),(7.33,3.16,4.14,.44,0),
                                  (5.55,5.03,5.81,.27,2)]:
        x,_,z=f.p(uu,0,vv)
        terrace(m,r,x,z,1.72,length,high,45,var)
    for dims in [(28.53,82.37,1.8,5.97,.37,0,1),(28.73,90.54,1.87,4.18,.32,0,2)]:
        terrace(m,r,*dims)
    tree(m,r,28.55,.44,83.44,6.75,('bay','olive','sage'))
    tree(m,r,28.73,.39,90.88,5.33,('russet','saffron','butter'))
    # Points of light beyond the walking envelope. Their opposing pairs frame
    # the entrance from Meridian and the last curve towards the lift.
    for x,y,z in [(11.49,0,76.51),(16.51,0,75.77),(22.22,0,89.46),
                  (22.21,0,92.45),(27.62,0,88.87),(9.35,0,89.97)]:
        m.box((x,y+.045,z),(.29,.121,.29),'porphyry')
        m.box((x,y+.346,z),(.172,.55,.172),'dark')
        m.box((x,y+.65,z),(.219,.095,.219),'corten')
        m.box((x,y+.782,z),(.168,.17,.168),'lamp')
        m.box((x,y+.893,z),(.237,.062,.237),'dark')
        m.collision((x,y+.432,z),(.205,.863,.205))
    post=Frame(m,(18.72,.018,75.49),198)
    post.box((0,.12,0),(1.31,.24,.47),'pebble')
    post.box((0,1.03,0),(1.14,1.88,.17),'porphyry',True)
    post.box((0,1.95,0),(1.18,.071,.19),'amber')
    m.sign(post.p(0,1.618,.092),1.025,.49,'D2   >|EVACUATION',198,'green')
    m.sign(post.p(0,1.20,.092),1.025,.241,'NORTH PARK',198,'black')
    for j in range(3):
        rect(m,25.89+j*.11,.217,91.8-j*.22,.176,.25,'flyer59' if j!=1 else 'letter59',j*24)
    for j in range(44):
        u=r.uniform(-1.57,1.57)
        v=r.choice((3.10,9.71,12.98))+r.uniform(-1.36,1.26)
        rect(m,*f.p(u,.216+j*.00006,v),.057,r.uniform(.10,.176),r.choice(('butter','russet','saffron')),r.randrange(180))

def build(m,scene):
    path(m)
    basin(m)
    gardens(m)


"""Road wear, selective curbside still lifes and evacuation trails. All support in metres."""
import math,random,numpy as np
from collections import defaultdict
from ultra_views import data
from ultra_traffic import _reservations
from apron_qa import floors,setup
from outbreak_props import Frame
from outbreak_shopfronts import floor_sheet
from studio_v2 import write

def surface(f,x,z,w,d,key,y=.003):
    f.m.quad([f.p(x+a*w/2,y,z+b*d/2) for a,b in ((1,-1),(-1,-1),(-1,1),(1,1))],key,(0,1,0))

def water(f,r,w,d):
    # Concave shore formed by the overlap of three irregular oblongs.
    for j,(x,z,a,b) in enumerate(((0,0,w,d),(.29*w,.24*d,.55*w,.38*d),(-.29*w,-.34*d,.44*w,.22*d))):
        h=.003+j*.00095
        c=[(x+u*a*r.uniform(.79,1),z+v*b*r.uniform(.88,1)) for u,v in ((-.52,-.36),(-.22,-.54),(.36,-.437),(.53,-.18),(.42,.37),(.06,.51),(-.424,.404),(-.499,.06))]
        for k in (0,2,4,6):
            pts=[(x,z),c[k],c[(k+1)%8],c[(k+2)%8]]
            f.m.quad([f.p(l,h,t) for l,t in pts],'rain' if j==0 else 'slip',(0,1,0))
        for k in (0,3,5):
            t,u=c[k];v,y=c[k+1]
            f.m.quad([f.p(t,h+.001,u),f.p(v,h+.001,y),f.p(t+.019,h+.001,u-.024)],'dirtyMetal',(0,1,0))

def repair(f,r,w,d):
    surface(f,0,0,w+.078,d+.075,'char')
    surface(f,0,0,w,d,'patch',.005)
    for i in (-1,1):
        x=w*.47*i
        for j in range(3):
            z=r.uniform(-.38,.38)*d
            f.m.quad([f.p(x,.006,z),f.p(x,.006,z+.077),f.p(x+i*r.uniform(.083,.191),.006,z-.081)],'char',(0,1,0))
def brake(f,r):
    for side in (-1,1):
        x=.513*side
        for j in range(4):
            surface(f,x+.032*j*j,j*.593-.95,.117+.01*j,.579,'tread',.004)
    for t in (.19,.33):
        surface(f,.791+t,.746,.023,.728,'rubber',.0044)

def waste(f,r,s,item):
    # Discarded linen bin / medicine tray / broken road cone / folded bedding.
    def b(x,y,z,w,h,d,mat):f.box((x,y,z),(w,h,d),mat)
    if item==0:
        b(0,.038,0,.425,.076,.612,'rubber')
        for i in (-1,1):
            b(0,.185,i*.289,.417,.291,.034,'dirtyBlue')
            b(i*.192,.185,0,.034,.291,.555,'dirtyBlue')
        for j in range(3):
            b(0,.127+.079*j,-.029*j,.323,.079,.373,'dirtyWhite' if j==2 else 'dust')
        b(.01,.372,-.11,.11,.046,.149,'dirtyRed')
    elif item==1:
        b(0,.105,0,.457,.21,.667,'dirtyGreen')
        b(0,.193,0,.476,.069,.682,'metal')
        b(0,.184,-.4,.413,.364,.086,'dirtyGreen')
        b(0,.233,0,.34,.024,.544,'dark')
        b(0,.239,.061,.196,.054,.268,'ivory')
        b(0,.268,.061,.152,.01,.057,'red')
        b(0,.274,.061,.052,.01,.161,'red')
    elif item==2:
        b(0,.174,.215,.36,.348,.044,'rubber')
        for i in range(5):
            r0=.144-.022*i
            f.tube((0,.174-i*.025,.196-i*.138),(0,.149-i*.025,.058-i*.138),r0,
                   'dirtyRed' if i%2==0 else 'dirtyWhite',6)
        b(.004,.027,-.532,.091,.054,.066,'char')
    else:
        b(0,.077,0,.443,.154,.789,'dust')
        b(.02,.173,-.035,.369,.038,.622,'blue')
        for i in (-1,1):
            b(.013,.198,.174*i,.389,.022,.049,'scorched')
        b(.035,.103,-.416,.135,.043,.05,'dirtyGold')
    for j in range(11):
        a=r.uniform(-.92,-.284)*s;l=r.uniform(-1.43,1.378)
        if j%2:
            floor_sheet(f,a,.005+.0005*j,l,r.uniform(-74,73),r.choice(['news','notice','ticket','letter']),.172,.234)
        else:
            p=f.p(a,.005,l)
            f.m.quad([p,p+[.057,.00,.041],p+[-.018,.029,.129]],'dust',(0,1,0))

def build(m,scene):
    rs=data()[1];src=setup(scene)
    res=list(_reservations(rs))
    rng=random.Random(5708)
    patches=[];props=[];plans=[]
    targets={'V01':(24,-1,3),'V03':(54,1,2),'V05':(15,1,1),'V08':(17,1,2),'V11':(17,-1,0),
             'V25':(23,-1,2),'V26':(19,1,3),'M13':(14,-1,0),'M14':(23,1,3),'M19':(17,1,1),
             'M18':(20,-1,2),'M25':(15,-1,0),'M20':(25,-1,3),'M30':(51,-1,1)}
    for name,q in rs.items():
        size=q.end-q.start
        if size<21 or name in ('M03','M04','M35','M33','V27'):continue
        yaw=90 if q.axis=='X' else 0
        def location(t,l):return q.xz(t,q.center+(-l if yaw else l))
        def allowed(x,z,r):
            if any(np.all(np.abs(np.array([x,z])-c)<ext+r) for k,c,ext in res):return False
            for other in rs.values():
                if other.axis==q.axis:continue
                t,v=other.xz(x,z)
                if other.start-r<t<other.end+r and abs(v-other.center)<other.width*.5+r:return False
            return True
        requested=[]
        if name in targets:
            gap,s,j=targets[name]
            for i in [0,-3,4,7,10,-5]:
                t=q.start+gap+i
                w=q.width*.5-.401
                if q.start+5<t<q.end-4 and allowed(*location(t,w*s),1.81):
                    requested.append((t,s,'prop',j))
                    break
        for j in range(max(2,round(size/14))):
            t=q.start+10.7+j*14.03+rng.uniform(-4.7,5.6)
            s=rng.choice([-1,1])
            if t>q.end-3.1 or not allowed(*location(t,0),2.11):continue
            if any(abs(t-k[0])<4 for k in requested):continue
            requested.append((t,s,rng.choice(['rain','patch','rain','patch','skid']),0))
        for t,s,mode,j in requested:
            w=q.width*.5
            if mode=='prop':offset=w-.401;a,d=1.018,3.14
            elif mode=='rain':offset=w-.824;a,d=rng.uniform(.467,1.11),rng.uniform(.819,2.674)
            elif mode=='patch':offset=min(w*.6,w-1.12);a,d=rng.uniform(.52,1.42),rng.uniform(.688,2.44)
            else:
                if w<3.3:continue
                offset=w*.515;a,d=2.4,3.1
            x,z=location(t,offset*s)
            trial=np.array([location(t+du,offset*s+dv) for du in np.linspace(-d*.5,d*.5,5) for dv in np.linspace(-a*.551,a*.551,3)])
            if mode=='prop':
                # Entire loose trail slopes inwards from the curb.
                trial=np.array([location(t+du,offset*s+dv*s) for du in (-1.613,-.42,.0,.42,1.613) for dv in (-1.111,-.316,.306)])
            plans.append((name,mode,x,z,yaw,s,j,a,d,trial))
    samples=floors(src,np.concatenate([p[-1] for p in plans])).reshape(-1,15)
    for (name,mode,x,z,yaw,s,j,a,d,_),y in zip(plans,samples):
        if not np.all(np.isfinite(y)) or np.ptp(y)>.001 or not .03<=y[0]<=.185:continue
        ix,iz=[min(3,max(0,math.floor((v+196)/98))) for v in (x,z)]
        m.group('Rain57%d%d'%(ix,iz),(-147+ix*98,0,-147+iz*98))
        f=Frame(m,(x,y[0],z),yaw)
        if mode=='rain':water(f,rng,a,d)
        elif mode=='patch':repair(f,rng,a,d)
        elif mode=='skid':brake(f,rng)
        else:
            waste(f,rng,s,j)
            props.append((name,round(x,2),round(z,2)))
        patches.append((name,round(x,3),round(z,3),mode))
    write('all57_wear',dict(patches=patches,props=props))

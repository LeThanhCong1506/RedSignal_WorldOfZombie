"""North Park bypass at the back of Meridian. Distances are metres in Studio space."""
import random,math
import numpy as np
from geometry import orient
from outbreak_props import Frame
from outbreak_shopfronts import floor_sheet

LEVEL=.152
def walks():
    return [[(-17,.179,47.2),(-7,.179,47.2),(-7,.171,52),(-7,.179,57.3),
             (-7,LEVEL,62.45),(14,LEVEL,62.45),(14,.0595,64.65),(14,.0595,74.64)]]

def changes(scene):
    return {}

def rect(m,x,y,z,w,d,key,yaw=0):
    f=Frame(m,(x,y,z),yaw)
    m.quad([f.p(a*w*.5,0,b*d*.5) for a,b in ((1,-1),(-1,-1),(-1,1),(1,1))],key,(0,1,0))

def arrow(m,x,y,z,a,key='ivory',size=1.):
    f=Frame(m,(x,y,z),a)
    for dx in (-1,1):
        m.quad([f.p(dx*u*size,0,t*size) for u,t in [(0,.29),(.36,-.09),(.36,-.26),(0,.08)]],key,(0,1,0))

def crossing(m):
    m.group('Cross59',(-7,.1,52))
    # Raised crossing covers the painted centre line, with sloping returns at the ends.
    f=Frame(m,(-7,.089,52))
    f.box((0,.041,0),(4.14,.082,7.999),'asphalt',True)
    for s in (-1,1):
        f.m.quad([f.p(s*u,y,z) for u,y,z in ((2.06,.082,-4),(2.06,.082,4),(2.93,.003,4),(2.93,.003,-4))],
                 'asphalt',(0,1,0))
        for i in range(7):
            z=-3.39+i*1.129
            f.m.quad([f.p(s*u,y,t) for u,y,t in [(2.15,.079,z-.29),(2.15,.079,z+.29),(2.77,.023,z)]],
                     'ivory',(0,1,0))
        rect(m,-7+s*3.69,.106,52-s*1.96,.28,3.44,'white')
        rect(m,-7+s*1.874,.174,52,.08,7.71,'stone')
        for i in range(9):
            rect(m,-7+s*1.856,.176,48.24+i*.925,.075,.32,'yellow')
    for j in range(10):
        z=48.62+j*.75
        rect(m,-7,.176,z,3.33,.354,'ivory')
        if j in (0,5,8):
            for k in range(4):
                rect(m,-7+j*.15-k*.049,.178,z-.09+.033*k,.092,.033,'asphalt',-18)
    for s in (-1,1):
        z=52+s*4.234
        for i in range(7):
            rect(m,-8.38+i*.46,.192,z,.424,.357,'amber')
            for k in (-1,0,1):rect(m,-8.38+i*.46,.195,z+.091*k,.387,.017,'yellow')
    for x in (-15.45,-12.53,-9.46):arrow(m,x,.195,47.12,90,'yellow',.87)
    for x,z in [(-9.65,46.257),(-4.4,56.25)]:
        f=Frame(m,(x,.179,z),90 if x<-7 else -90)
        f.box((0,.079,0),(.32,.158,.29),'dark')
        f.box((0,.988,0),(.078,1.79,.087),'metal',True)
        f.box((0,1.895,0),(.74,.658,.084),'dark')
        for s in (-1,1):
            f.box((0,1.895,s*.05),(.654,.56,.018),'blue')
            f.m.quad([f.p(u,v,s*.066) for u,v in [(-.278,1.674),(.278,1.674),(0,2.143)]],'ivory',f.r[:,2]*s)
            f.box((0,1.867,s*.073),(.053,.144,.01),'dark')
            f.box((-.01,1.989,s*.073),(.066,.062,.011),'dark')
            for dx in (-1,1):f.beam((0,1.819,s*.073),(.09*dx,1.711,s*.073),.026,.012,'dark')
        f.box((0,2.249,0),(.374,.094,.176),'dark')
        f.box((0,2.315,0),(.206,.084,.127),'yellow')
        f.box((0,.767,0),(.09,.275,.096),'yellow')

def paving(m):
    m.group('Promenade59',(1,0,62.45))
    def deck(x,z,w,d,cols,rows):
        m.box((x,.077,z),(w,.14,d),'metal')
        m.collision((x,.082,z),(w,.14,d))
        for a in range(cols):
            for b in range(rows):
                key=('concrete','concrete','floor','stone','floor')[(a*17+b*3+int(x))%5]
                rect(m,x+((a+.5)/cols-.5)*w,.152,z+((b+.5)/rows-.5)*d,w/cols-.014,d/rows-.014,key)
    # Three non-overlapping planes. Cut the T at the existing path through the park.
    deck(-7,61.105,3.77,6.21,4,6)
    deck(4.5275,62.45,19.285,3.52,19,4)
    deck(15.1575,62.45,1.975,3.52,2,4)
    for x in (-8.828,-5.174):
        d=6.21 if x<-7 else 2.69
        m.box((x,.133,58+d/2),(.103,.092,d),'stone')
    for z,x0 in ((60.745,-5.116),(64.155,-8.886)):
        rect(m,(x0+11.711)/2,.156,z,11.711-x0,.092,'trim')
        for i in range(6):
            rect(m,-4.33+i*3,.16,z,.42,.073,'lamp')
    rect(m,16.024,.156,62.45,.106,3.52,'trim')
    for i in range(6):
        rect(m,-6.941,.157,58.35+i*.64,.104,.43,'amber')
    for x in (-7,-3.3,2.5,8.6,11.1):arrow(m,x,.163,62.45,90,'green',1.11)
    for z in (62.43,63.23,63.71):arrow(m,14,.162,z,0,'green')
    for z in (65.2,70.28,73.55):arrow(m,14,.071,z,0,'yellow')
    # A narrow step-free connection over the existing stone band at the east end.
    x=13.986
    m.quad([(x+sx,y,z) for sx,y,z in [(-1.78,.156,64.2),(1.78,.156,64.2),(1.78,.063,65.08),(-1.78,.063,65.08)]],'grid',(0,1,0))
    for j in range(4):m.collision((x,.123-j*.022,64.32+j*.219),(3.56,.04,.221))
    for x,z in [(-8.52,59.07),(-5.5,59.07),(-8.52,63.86),(15.7,60.98)]:
        m.box((x,.234,z),(.301,.164,.301),'dark')
        m.box((x,.621,z),(.166,.687,.166),'trim')
        m.box((x,.91,z),(.181,.142,.181),'lamp')
        m.box((x,1.036,z),(.213,.114,.213),'dark')
        m.collision((x,.62,z),(.231,.935,.231))
    for x,z,yaw,main,second in [
        (-9.43,60.67,158,'NORTH  PARK','D   /   LIFT    >'),
        (1.82,64.58,194,'D   /   NORTH  TOWER','ROOF   PICKUP    >'),
        (16.98,65.19,218,'D   /   EVACUATION','LOBBY   +   LIFT')]:
        f=Frame(m,(x,.015,z),yaw)
        f.box((0,.107,0),(1.626,.214,.462),'concrete')
        f.box((0,1.06,0),(1.427,1.912,.222),'dark',True)
        f.box((0,2.08,0),(1.48,.11,.277),'metal')
        f.box((0,2.009,.129),(1.321,.055,.041),'lamp')
        f.box((0,1.325,.115),(1.405,.853,.023),'green')
        f.box((-.32,.55,.12),(.567,.374,.019),'vents')
        f.m.sign(f.p(0,1.747,.149),1.367,.382,main,yaw,style='navy')
        f.m.sign(f.p(0,1.302,.149),1.367,.424,second,yaw,style='green')
        f.box((.55,.501,.12),(.078,.82,.02),'amber')

def garden(m,rng):
    m.group('Garden59',(2,.05,67))
    # Low, broken banks frame the corner. Leave open lawn between planting islands.
    def bed(x,z,w,d):
        f=Frame(m,(x,.012,z))
        f.box((0,.129,0),(w,.258,d),'stone',True)
        f.box((0,.253,0),(w-.18,.082,d-.18),'soil')
        for side in (-1,1):
            f.box((0,.298,side*(d-.08)*.5),(w,.115,.16),'concrete')
            f.box((side*(w-.08)*.5,.298,0),(.16,.115,d-.16),'concrete')
        for j in range(int(w*d*2.6)):
            u=rng.uniform(.273-w/2,w/2-.273);v=rng.uniform(.248-d/2,d/2-.248)
            s=rng.uniform(.23,.50)
            if j%7==0:s*=1.31
            for t in range(6):
                a=orient(t*60+rng.uniform(-31,31))
                p=f.p(u,.293,v)
                h=s*rng.uniform(.51,1.44)
                bend=a@[0,h*.71,s*.34]
                root=p+a@[0,0,-.037]
                edge=a@[.139*s,0,0]
                tip=p+a@[.02,h*.80,s*.66]
                ink=rng.choice(['sage','bay','olive','sage']) if t else 'reed'
                for verts in ([root,p+bend+edge,tip,p+bend-edge],):
                    m.quad(verts,ink,(0,1,0))
                    m.quad(verts[::-1],ink,(0,-1,0))
    for args in [(-1.42,65.27,5.94,1.18),(3.96,65.27,2.69,1.16),
                 (-2.11,59.42,4.5,1.09),(6.42,59.32,2.38,1.07),
                 (18.16,71.23,2.12,2.57),(-10.07,66.13,2.01,3.78)]:
        bed(*args)
    # Pollarded park trees, with branch forks and a sparse, wind-swept crown.
    def tree(x,z,h,lean):
        f=Frame(m,(x,.015,z))
        f.tube((0,0,0),(lean,h*.51,.068),.151,'bark',8)
        f.m.collision(f.p(lean*.5,1.23,0),(.398,2.46,.41))
        f.tube((0,.015,0),(.036,.443,.016),.175,'bark',7)
        f.tube((lean,h*.51,.068),(lean+.145,h*.789,.185),.091,'bark',7)
        for i in range(7):
            u=math.sin(i*2.39);v=math.cos(i*2.39)
            p=(lean,h*(.369+.058*i),.075)
            b=(lean+u*.76,p[1]+.61,.074+v*.76)
            tip=(lean+u*1.34,b[1]+.76,v*1.29)
            f.tube(p,b,.067,'bark',5)
            f.tube(b,tip,.036,'bark',5)
            f.tube(b,(b[0]-.352*v,b[1]+.53,b[2]+.43*u),.024,'bark',4)
            f.tube((.01,.16,0),(.5*u,.01,.5*v),.063,'bark',4)
            for j in range(8 if h>5 else 3):
                c=f.p(tip[0]+rng.uniform(-.45,.52),tip[1]+rng.uniform(-.45,.46),tip[2]+rng.uniform(-.41,.48))
                a=orient(rng.uniform(0,359))
                side=a@[.35,0,0]
                p0=c+[0,-.23,0];top=c+a@[.1,.38,.451]
                for t in range(3):
                    edge=a@([.55*math.cos(t*2.094),.18,.42*math.sin(t*2.094)])
                    verts=[p0,c+edge,c+edge*.58+side*.421,top]
                    ink=rng.choice(['olive','bay','sage'])
                    m.quad(verts,ink,(0,1,0))
                    m.quad(verts[::-1],ink,(0,-1,0))
        for j in range(17):
            r=rng.uniform(.43,1.376)
            rect(m,x+r*math.sin(j),.022+rng.random()*.003,z+r*math.cos(j),.061,.123,
                 rng.choice(['wood','reed','olive']),rng.randrange(180))
    for item in [(-2.84,68.34,5.89,.122),(4.59,70.86,4.75,-.16),(-12.88,65.27,5.7,-.14),
                 (19.94,63.24,5.43,.09),(21.88,73.49,4.98,-.183)]:tree(*item)
    # Disused benches and low shielded path lights.
    for x,z,a in [(-.4,66.89,0),(-10.54,62.21,90),(3.29,59.9,0),(17.615,67.17,-90)]:
        f=Frame(m,(x,.015,z),a)
        for u in (-.742,.742):
            f.box((u,.23,0),(.082,.456,.496),'dark')
            f.box((u,.63,-.247),(.064,.574,.057),'metal')
            f.box((u,.54,.19),(.039,.21,.044),'metal')
            f.box((u,.654,.008),(.061,.041,.459),'chrome')
        for j in range(4):
            f.box((0,.457,-.159+j*.124),(2.084,.061,.109),'wood')
        for j in range(3):
            f.box((0,.589+j*.123,-.197),(2.084,.107,.047),'wood')
        f.m.collision(f.p(0,.413,0),(2.07,.82,.53),a)
    for x,z in [(-4.59,64.83),(5.84,65.27),(11.13,70.76),(16.91,73.57)]:
        f=Frame(m,(x,.015,z))
        f.box((0,.16,0),(.31,.32,.317),'concrete')
        f.box((0,.65,0),(.155,.93,.165),'dark',True)
        f.box((0,1.05,0),(.197,.163,.196),'lamp')
        f.box((0,1.168,0),(.245,.096,.248),'dark')
        for j in range(2):f.box((0,1.025+j*.065,0),(.21,.019,.21),'metal')

def props(m,rng):
    m.group('Dispatch59',(0,.06,62))
    # Empty transfer chair at the edge of the medical station.
    f=Frame(m,(10.939,.015,65.81),-116)
    for s in (-1,1):
        x=s*.315
        for j in range(12):
            b=math.pi*j/6
            def wheel(a):return (x,.313+.303*math.cos(a),-.113+.303*math.sin(a))
            f.tube(wheel(b),wheel(b+math.pi/6),.021,'rubber',5)
            if j%2==0:f.tube((x,.313,-.113),wheel(b),.008,'chrome',4)
        f.tube((x,.313,-.113),(x,.178,.369),.017,'metal')
        f.tube((x,.1,.36),(x,.639,.27),.019,'chrome')
        f.tube((x,.3,-.23),(x,1.07,-.36),.021,'chrome')
        f.tube((x,1.07,-.36),(x,1.07,-.52),.023,'rubber')
        f.tube((x-.046,.099,.352),(x+.046,.099,.352),.096,'dark',8)
        f.box((x,.655,.044),(.063,.051,.472),'rubber')
        f.box((x*.59,.143,.447),(.239,.031,.246),'metal')
    f.box((0,.465,0),(.589,.086,.544),'trim')
    f.box((0,.714,-.293),(.605,.516,.054),'green')
    f.m.collision(f.p(0,.461,0),(.708,.893,.943),f.yaw)
    for a,b in ((.209,.061),(.061,.209)):f.box((0,.795,-.325),(a,b,.022),'white')
    # Check-in rail and damaged queue tape. No barriers across the main path.
    for j in range(5):
        x=-4.44+j*1.13
        f=Frame(m,(x,.015,60.378))
        f.tube((0,0,0),(0,.077,0),.183,'dark',8)
        f.tube((0,.051,0),(0,.895,0),.042,'metal')
        f.tube((0,.865,0),(0,.978,0),.064,'amber')
        f.m.collision(f.p(0,.437,0),(.11,.87,.11))
        if j in (0,1,3):
            points=[(0,.924,0),(.588,.68 if j!=1 else .426,.062),(1.13,.924,0)]
            for a,b in zip(points,points[1:]):f.beam(a,b,.069,.018,'warning')
        elif j==2:
            f.beam((0,.914,0),(.32,.05,.091),.068,.017,'warning')
    # Abandoned transfer cases, supply seals, bottles and intake paperwork.
    for j,(x,z,y,a) in enumerate([(-8.46,61.88,.152,-25),(-8.44,62.49,.152,9),
        (5.895,64.68,.015,-12),(11.19,69.59,.015,12),(16.62,71.39,.015,-16)]):
        f=Frame(m,(x,y,z),a)
        f.box((0,.198,0),(.564,.395,.401),'green' if j%2 else 'amber',True)
        f.box((0,.394,0),(.607,.052,.433),'dark')
        f.box((0,.429,.027),(.227,.035,.084),'metal')
        for u in (-.155,.155):
            f.box((u,.21,.205),(.069,.336,.019),'trim')
            f.box((u,.352,.218),(.074,.072,.019),'chrome')
        f.box((0,.203,.207),(.187,.132,.018),'ivory')
    for x,z,y in [(-7.81,62.64,.157),(5.44,63.475,.157),(13.01,68.83,.065),(14.868,72.1,.065)]:
        for j in range(7):
            a=x+rng.uniform(-.56,.58);b=z+rng.uniform(-.58,.51)
            floor_sheet(Frame(m,(a,y,b),0),0,rng.uniform(.002,.006),0,rng.randrange(359),
                        rng.choice(['letter59','flyer59','stone']),.135,.197)
    for x,z in [(12.6,67.18),(12.69,67.44),(12.66,67.68)]:
        f=Frame(m,(x,.06,z))
        f.tube((0,0,0),(0,.195,0),.042,'glasslit')
        f.tube((0,.058,0),(0,.127,0),.045,'blue')
        f.tube((0,.181,0),(0,.229,0),.023,'white')
        f.tube((0,.22,0),(0,.244,0),.024,'red')

def build(m,scene):
    rng=random.Random(5912)
    crossing(m)
    paving(m)
    garden(m,rng)
    props(m,rng)

"""Retain each tenancy. Dress recesses and the disconnected aprons, not the pedestrian lane."""
import random
import numpy as np
from outbreak_props import Frame
from outbreak_shopfronts import sheet, placard, floor_sheet
from side_central import glass,batten,rag,flaking,cable
from side_wear import scatter,split,leak
from round56_east import sill
from geometry import xyz

def paving(m,a,b,z,stop,y):
    grid=lambda a,b: np.linspace(a,b,max(1,round(abs(a-b)/2.63))+1)
    xx,zz=grid(a,b),grid(z,stop)
    for i,(l,r) in enumerate(zip(xx,xx[1:])):
        for j,(s,t) in enumerate(zip(zz,zz[1:])):
            p=[(l,y,s),(r,y,s),(r,y,t),(l,y,t)]
            k=(i+3*j)%4
            m.quad(p[k:]+p[:k],'paving',(0,1,0))
    d=1 if stop>z else -1
    # A flush iron drainage strip with grating, adjacent to the expansion joint.
    c=stop-d*.208
    if abs(stop-z)>2.9:
        for p in np.arange(a+1,b-.9,6.3):
            m.box((p,y+.002,c),(.936,.009,.196),'dirtyMetal')
            for dx in np.arange(-.401,.435,.075):
                m.quad([(p+dx+u,y+.009,c+v) for u,v in ((-.019,-.07),(.019,-.07),(.019,.07),(-.019,.07))],'char',(0,1,0))

def method(f,x,base,count,seed,waste=False):
    rng=random.Random(seed)
    for i in range(count):
        floor_sheet(f,x+rng.uniform(-.92,.92),base+.006+.0008*i,
                    rng.uniform(.47,1.82),rng.uniform(0,360),rng.choice(['ticket','news','letter','notice']),
                    rng.uniform(.119,.252),rng.uniform(.167,.321))
    if waste:scatter(f,rng,x,.77,count=32,grade=base)

def shutter(f,low,color,dented):
    # Damaged outside roller tracks anchored to a lintel, kink around mid-span.
    for s in (-1,1):f.box((s*1.111,1.306,.326),(.083,2.599,.128),'dirtyMetal')
    f.box((0,2.524,.422),(2.374,.224,.323),color)
    for i in range(round((2.43-low)/.117)):
        y=2.438-i*.117
        stress=dented*(1-(y-low)/(2.48-low))**2
        a=(-1.085,y,.341);b=(-.258,y+.166*stress,.344+.232*stress);c=(1.087,y-.057*stress,.341)
        for l,r in ((a,b),(b,c)):
            f.beam(l,r,.114,.046, ('dirtyMetal','metal','dirtyMetal','dark')[i%4] if i!=4 else color)
            f.beam(np.array(l)+[0,-.045,.023],np.array(r)+[0,-.045,.023],.018,.017,'scorched')
    f.beam(a,b,.068,.069,'rust');f.beam(b,c,.068,.069,'rust')

def delivery(f,u,h,n,w):
    # Shallow bread carriers with slats, hand grip and the last paper manifest.
    for i in range(n):
        x=u+(i%2)*.072
        y=h+.266*i
        f.box((x,y+.111,.571),(w-.083,.216,.405),'scorched')
        for s in (-1,1):
            f.box((x+s*(w-.045)/2,y+.133,.574),(.045,.266,.508),'wood')
        for j in range(3):
            f.box((x,y+.05+.086*j,.811),(w,.07,.028),'board')
        f.box((x,y+.21,.83),(.187,.032,.011),'char')
    f.m.collision(f.p(u+.038,h+n*.133,.575),(w+.072,n*.266,.519),f.yaw)
    sheet(f,u-.144,h+.132,.831,.169,.117,'letter',-.077)

def pin(f,x,y,seed):
    rng=random.Random(seed)
    for j in range(4):
        sheet(f,x+rng.uniform(-.369,.374),y+rng.uniform(-.304,.317),.257+.009*j,
              .238,.303,('news','letter','notice','ticket')[j],rng.uniform(-.29,.24),j==3)

def boards(f,x):
    batten(f,(x-1.13,.627),(x+1.16,1.285),.459)
    batten(f,(x-1.158,1.664),(x+1.174,1.387),.478,'wood',.204)
    batten(f,(x-1.15,1.915),(x+1.14,1.961),.483,'board',.15)

def drip(f,side,seed):
    rng=random.Random(seed)
    x=side*3.317
    # A broken elbow, hanger, corrosion streaks and a dangling insulated line.
    f.tube((x,3.239,.132),(x,6.56,.132),.067,'dirtyMetal',7)
    for h in (3.356,5.945):f.box((x,h,.103),(.192,.064,.212),'rust')
    f.tube((x,3.232,.135),(x,3.137,.346),.072,'scorched',7)
    leak(f,x,6.36,.015,rng,2.29)
    leak(f,x,2.681,.331,rng,1.98)
    cable(f,[(x,2.715,.601),(x-.557*side,2.376,.715),(x-1.295*side,2.194,.68),
             (x-1.671*side,2.22,.665),(x-2.037*side,2.708,.531)])

def decorate(m,x,z,side,anchor,grade,j):
    f=Frame(m,(x,anchor,z),0 if side>0 else 180);b=grade-anchor;r=random.Random(5610+j)
    sill(f,b,j+22)
    if j in (1,4,11,15,24,36):drip(f,(-1 if j%2 else 1),j+78)
    if j in (0,4,5,12,14,23,25,26,37):
        flaking(f,r.choice([-2.502,2.395]),1.28,56+j)
    if j in (1,4,5,10,11,12,14,19,23,24,25,35,37):
        k=1 if j in (1,4,10,12,19,23,25,37) else -1
        broken=j in (1,4,5,12,23,24,37)
        if j in (4,12,24):
            split(f,k*2.17,1.314,.255,2.059,2.187,r)
        else:glass(f,k*2.17,2.065,broken)
        if broken:scatter(f,r,k*2.17,.814,count=29,grade=b)
    if j==1:
        delivery(f,-2.27,b,3,.854);delivery(f,-1.401,b,1,.669)
        placard(f,-2.21,1.55,.291,1.674,.356,'BREAD   /   06:00','gold')
        rag(f,2.673,2.71,.815,.687,.957,'dirtyGold',341)
        method(f,-2.18,b,6,97)
    elif j==2:
        pin(f,1.966,1.493,12)
        placard(f,-2.21,1.395,.264,1.527,.361,'CLINIC   >   07','green')
        sheet(f,-.554,1.506,.27,.372,.423,'notice',.103,True)
        method(f,1.89,b,3,623)
    elif j==4:
        boards(f,2.161);pin(f,-2.143,1.451,896)
        shutter(f,1.345,'dark',.848)
        method(f,1.21,b,4,962)
    elif j==5:
        boards(f,-2.152)
        for u in (1.68,2.393):pin(f,u,1.217,round(81*u))
        placard(f,2.057,1.918,.288,1.781,.293,'FAMILY   /   LISTS','navy')
        method(f,2,b,13,75)
    elif j==11:
        rag(f,-1.839,2.712,.854,1.132,1.648,'dirtyRed',299)
        sheet(f,.59,1.66,.246,.388,.533,'news',-.127,True)
    elif j==0:
        shutter(f,.162,'dirtyGreen',.649)
        pin(f,-2,1.501,209);delivery(f,2.426,b,2,.764)
        method(f,-1.083,b,4,72)
    elif j==12:
        boards(f,2.17)
        placard(f,-2.104,1.753,.302,1.69,.343,'NO   STOCK','red')
        sheet(f,-2.251,1.273,.246,.396,.526,'notice',.14,True)
        method(f,-1.27,b,6,981)
    elif j in (14,10):
        if j==14:
            shutter(f,.59,'dirtyRed',1.)
            placard(f,2.184,1.769,.289,1.515,.347,'TOW   /   24 H','black')
        else:
            delivery(f,-2.619,b,2,.965)
            batten(f,(1.02,.489),(3.316,1.945),.399)
        method(f,2.125,b,4,j+87,True)
    elif j in (15,19,26,36):
        pin(f,(-2.213 if j%2 else 2.188),1.38,j+60)
        if j==19:placard(f,-2.104,1.648,.321,1.682,.358,'REFUGE   FILES','navy')
        if j==26:shutter(f,1.771,'dirtyBlue',.971)
        method(f,.816,b,7,j+398)
    elif j==23:
        boards(f,2.16);pin(f,-1.996,1.533,236)
        method(f,-2.116,b,12,58)
    elif j==24:
        rag(f,-2.782,2.706,.528,.927,1.042,'dirtyWhite',511)
        shutter(f,.942,'dark',.357)
    elif j in (25,35):
        u=-2.12 if j==25 else 2.12
        pin(f,u,1.267,j);delivery(f,u,b,2,.782)
        method(f,u,b,4,56+j)
        if j==25:placard(f,-2.011,1.936,.31,1.947,.335,'LAST   BUS   >','red')
    elif j==37:
        batten(f,(1.04,.519),(3.28,1.957),.502)
        rag(f,-.708,2.72,.494,1.01,.783,'dirtyBlue',47)
    elif j==38:
        shutter(f,.207,'dirtyGold',.21)
    elif j==18:
        sheet(f,-.622,1.72,.24,.491,.62,'ticket',.054,True)

def build(m,scene):
    # Aperture origin and anchor height are measured from the corresponding Studio shell.
    lots=[e for e in scene if e['name'].endswith(' occupied floors') and e['ActiveSelf']]
    rows=[
        ('Bakery',-92,-51,2.4,5.5,.122,[(-85,1),(-57.5,5)]),
        ('Dental',-92,-51,-40.9,-43,.122,[(-85,2),(-71,4)]),
        ('Terrace',-92,-51,-69.4,-73,.122,[(-85,11),(-69,0),(-57.2,12)]),
        ('Fleet',-1,31,-69.4,-73,.122,[(5,14),(23,15)]),
        ('Store',19,33,-39.9,-43,.122,[(26,10)]),
        ('Print',-171,-159,-69.9,-73.44,.008,[(-165,23)]),
        ('Optics',-171,-159,-36.9,-44.44,.008,[(-165,24)]),
        ('Canal',-171,-159,-4.1,6.04,.008,[(-165,25)]),
        ('Trade',-171,-159,24.1,21.96,.008,[(-165,26)]),
        ('Terminal',3,37,-123.9,-131.94,.008,[(11,35),(29,36)]),
        ('Depot',3,36,-83.6,-81,.022,[(11,37),(28.74,38)]),
        ('Archive',-27,-21,-108.6,-108.4,.182,[(-24,19)]),
        ('Supply',-67,-59,-83.6,-83,.11,[(-63,18)])]
    for k,a,b,z,stop,y,entries in rows:
        m.group('District'+k,((a+b)/2,0,z))
        if k not in ('Archive','Supply'):paving(m,a,b,z,stop,y)
        for x,j in entries:
            side=1 if stop>z else -1
            e,=[u for u in lots if abs(xyz(u)[0]-x)<.008 and abs(xyz(u)[2]+side*xyz(u,'scale')[2]/2-z)<.008]
            decorate(m,x,z,side,xyz(e)[1]-xyz(e,'scale')[1]/2,y,j)

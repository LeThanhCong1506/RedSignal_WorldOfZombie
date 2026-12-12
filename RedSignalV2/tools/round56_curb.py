"""Abandoned equipment in seven surveyed gutters, in metres from the curb face.

The longitudinal Z axis follows each survey camera, positive X points camera right.
All substantial props stay on asphalt within the outer 0.69 m. Flat printed scraps
on pavement are placed separately at the actual raised grade.
"""
import math
import numpy as np
from outbreak_props import Frame
from outbreak_shopfronts import floor_sheet
from ultra_views import data


def stain(f,x,z,w,d,key,seed):
    rng=np.random.default_rng(seed)
    points=[]
    for i in range(19):
        angle=math.tau*i/19
        r=rng.uniform(.61,1)
        points.append(f.p(x+math.cos(angle)*w*r,.003,z+math.sin(angle)*d*r))
    for i,p in enumerate(points):
        f.m.quad([f.p(x,.003,z),points[i-1],p],key,[0,1,0])


def wrapped(f,x,z,y,w,h,d,color):
    f.box((x,y+h*.5,z),(w,h,d),color)
    for s in (-1,1):
        f.box((x+s*w*.284,y+h+.005,z),(.044,.011,d+.016),'dust')
        f.box((x+s*w*.284,y+h*.5,z-d/2-.005),(.044,h,.013),'dust')


def reel(f,x,z,y,r,width,finish,n=12):
    """A wheel or spool with its axle across the shoulder."""
    f.tube((x-width/2,y,z),(x+width/2,y,z),r,finish,n)
    f.tube((x-width/2-.008,y,z),(x+width/2+.008,y,z),r*.443,'metal',8)


def generator(f,s):
    f.box((0,.239,0),(.415,.373,.776),'dirtyGold')
    f.box((0,.365,.16),(.458,.201,.359),'dirtyRed')
    f.box((0,.199,-.277),(.462,.255,.258),'vents')
    for side in (-1,1):
        x=.238*side
        for z in (-.434,.434):
            f.box((x,.034,z),(.077,.068,.117),'rubber')
            f.tube((x,.065,z),(x,.519,z),.023,'dirtyMetal')
        f.tube((x,.507,-.433),(x,.507,.433),.022,'char')
        f.tube((x,.078,-.433),(x,.078,.433),.024,'dirtyMetal')
        f.tube((-.236,.493,.43*side),(.236,.493,.43*side),.025,'char')
    f.tube((0,.466,.146),(0,.504,.146),.053,'black')
    f.m.collision(f.p(0,.242,0),(.487,.484,.882),f.yaw)
    # Loose power lead, connector and the dark patch below the motor.
    stain(f,-s*.142,-.44,.461,.725,'slick',3)
    pts=[(0,.233,-.38),(-.105*s,.113,-.583),(-.171*s,.017,-.709),
         (-.414*s,.017,-1.01),(-.397*s,.017,-1.268),(.049*s,.017,-1.471),
         (.123*s,.017,-1.823),(-.071*s,.017,-1.97)]
    for a,b in zip(pts,pts[1:]):
        f.tube(a,b,.017,'char',5)
    f.box((-.069*s,.032,-2.006),(.095,.064,.147),'dirtyGold')


def rim(f,z):
    r=.314
    for i in range(16):
        def radial(n,offset,dx):
            t=n*math.tau/16
            return f.p(dx,r-offset*math.cos(t),z+offset*math.sin(t))
        for radius,inner,depth,key in [(r,.277,.029,'rubber'),(.277,.256,.01,'metal')]:
            for s in (-1,1):
                face=[radial(i,radius,depth*s),radial(i+1,radius,depth*s),
                      radial(i+1,inner,depth*s),radial(i,inner,depth*s)]
                f.m.quad(face,key,f.r[:,0]*s)
        for rad,sign in ((r,1),(.256,-1)):
            axis=radial(i+.5,sign,0)-f.p(0,r,z)
            f.m.quad([radial(i,rad,-.029),radial(i+1,rad,-.029),
                      radial(i+1,rad,.029),radial(i,rad,.029)],'rubber',axis)
        if i%2==0:
            ray=[radial(i-.06,.272,0),radial(i+.06,.272,0),f.p(0,r,z)]
            f.m.quad(ray,'chrome')
            f.m.quad(ray[::-1],'chrome')
    f.tube((-.077,r,z),(.077,r,z),.041,'metal')


def bicycle(f,s):
    # The locked bicycle has been left on its side stand, with a snapped carrier strap.
    rim(f,-.506)
    rim(f,.506)
    rear=(0,.314,-.506);front=(0,.314,.506)
    hub=(0,.294,-.081);saddle=(0,.735,-.205);fork=(0,.702,.376)
    for a,b in [(rear,hub),(rear,saddle),(saddle,hub),(hub,fork),(saddle,fork),(fork,front)]:
        f.tube(a,b,.024,'dirtyRed',5)
    f.box((0,.776,-.224),(.169,.066,.276),'rubber')
    f.tube(fork,(0,.864,.362),.023,'metal')
    f.tube((-.212,.864,.362),(.212,.864,.362),.026,'char')
    f.tube(hub,(-.253*s,.012,-.229),.012,'trim')
    f.box((-.253*s,.013,-.229),(.047,.026,.044),'rubber')
    reel(f,0,-.081,.29,.089,.071,'scorched',8)
    f.box((0,.669,-.589),(.288,.038,.385),'metal')
    for u in (-.113,.113):
        f.tube((0,.314,-.506),(u,.659,-.702),.012,'metal',5)
    wrapped(f,0,-.633,.688,.239,.158,.291,'green')
    f.m.collision(f.p(0,.389,0),(.254,.778,1.486),f.yaw)
    wrapped(f,-.018,-1.41,0,.388,.221,.508,'dirtyBlue')


def freight(f,s):
    # A hand truck left at the shuttered warehouse loading lane.
    f.tube((-.296,.112,.077),(.296,.112,.077),.024,'metal')
    for x in (-.221,.221):
        reel(f,math.copysign(.296,x),.077,.112,.112,.059,'rubber')
        f.tube((x,.117,.08),(x,.986,.162),.026,'dirtyGold')
        f.tube((x,.986,.162),(x,.981,.329),.031,'rubber')
    f.box((0,.057,-.122),(.526,.062,.473),'metal')
    for h in (.217,.556,.812):
        f.box((0,h,.071+.099*h),(.448,.057,.035),'dirtyGold')
    wrapped(f,0,-.134,.088,.481,.341,.436,'board')
    wrapped(f,0,-.142,.44,.399,.264,.395,'dirtyWhite')
    f.m.collision(f.p(0,.392,-.078),(.472,.784,.465),f.yaw)
    # Split carton with flaps lying out along the gutter.
    f.box((0,.023,-1.173),(.412,.046,.48),'board')
    for a in (-1,1):
        f.box((.191*a,.154,-1.173),(.031,.304,.48),'dust')
        f.beam((0,.036,-1.173+.237*a),(0,.018,-1.173+.512*a),.021,.409,'board',(1,0,0))
    for j in range(4):
        f.box((.023,.061+.039*j,-1.174),(.289,.036,.341),'ivory' if j%2 else 'dirtyGold')


def water(f,s):
    # Empty water dispenser and its discarded return bottles.
    f.box((0,.138,0),(.436,.276,.436),'dirtyBlue')
    f.tube((0,.275,0),(0,.668,0),.226,'dirtyWhite',12)
    f.tube((0,.638,0),(0,.701,0),.239,'dirtyBlue',12)
    f.tube((0,.695,0),(0,.841,0),.083,'glasslit',8)
    for z in (-.19,.19):
        f.box((0,.288,z),(.453,.049,.049),'trim')
    f.box((.228*-s,.43,0),(.069,.113,.168),'trim')
    f.tube((-.23*s,.414,0),(-.281*s,.402,0),.025,'chrome')
    f.m.collision(f.p(0,.35,0),(.445,.70,.445),f.yaw)
    stain(f,-s*.179,-.414,.423,1.209,'slick',4)
    for x,z,turn in [(-.097,-.914,-21),(.025,.891,24)]:
        g=Frame(f.m,f.p(x,0,z),f.yaw+turn)
        g.tube((0,.147,-.19),(0,.147,.19),.146,'glass',12)
        g.tube((0,.147,-.081),(0,.147,.031),.147,'dirtyBlue',12)
        g.tube((0,.147,.19),(0,.147,.267),.062,'glasslit',8)
    for x,z in [(.092,-1.253),(-.106,-1.537)]:
        f.tube((x,0,z),(x,.139,z),.051,'ivory')


def hit(f,s):
    # Reflective panel bent down over its displaced foot and trailing black cable.
    f.box((0,.059,.251),(.423,.118,.531),'rubber')
    f.beam((0,.073,.244),(0,.792,.392),.091,.075,'dirtyMetal',(1,0,0))
    f.beam((0,.744,.336),(0,.169,-.637),.329,.068,'warning',(0,1,0))
    f.beam((0,.688,.348),(0,.113,-.621),.336,.031,'char',(0,1,0))
    f.m.collision(f.p(0,.324,.062),(.364,.648,.573),f.yaw)
    stain(f,-s*.083,-.726,.361,1.031,'cinder',5)
    for j in range(3):
        x=(-.54+j*.193)*s
        f.box((x,.009,-1.355-.16*j),(.047,.013,1.064),'rub')
    f.box((0,.037,-.862),(.319,.074,.29),'rubber')
    f.tube((0,.066,-.894),(-.131*s,.045,-1.623),.045,'dirtyGold')
    f.tube((.072,.063,-1.943),(-.074,.063,-2.024),.063,'dirtyRed',8)


def trunk(f,s):
    # A pile of trunks at the edge of the residential quarter, one broken open.
    wrapped(f,0,.341,0,.458,.353,.772,'dirtyBlue')
    wrapped(f,.022,.276,.364,.346,.267,.634,'dirtyRed')
    for x in (-.122,.122):
        f.box((x,.703,.364),(.029,.169,.025),'chrome')
    f.box((0,.787,.364),(.269,.041,.051),'char')
    f.m.collision(f.p(0,.321,.341),(.451,.642,.775),f.yaw)
    g=Frame(f.m,f.p(0,0,-.736),f.yaw-6)
    g.box((0,.067,0),(.407,.134,.689),'green')
    g.box((0,.14,0),(.394,.025,.671),'rubber')
    g.box((0,.171,-.104),(.351,.042,.352),'dirtyGold')
    g.box((0,.168,.178),(.351,.03,.195),'dirtyWhite')
    g.beam((s*.181,.126,0),(s*.221,.479,0),.062,.686,'dirtyGreen')
    g.beam((s*.158,.158,0),(s*.19,.434,0),.058,.631,'dust')


def drain(f,s):
    # A dislodged municipal drain grate and an abandoned repair lantern.
    f.box((0,.046,.141),(.449,.092,1.022),'char')
    f.box((0,.102,.141),(.407,.027,.952),'grid')
    for j in range(7):
        f.box((0,.124,-.303+.144*j),(.407,.029,.033),'dirtyMetal')
    for a in (-1,1):
        f.box((a*.213,.143,.141),(.042,.06,1.02),'rust')
    f.box((0,.055,-.693),(.346,.11,.316),'dirtyGold')
    for x in (-.122,.122):
        f.tube((x,.097,-.693),(x,.533,-.693),.019,'dirtyMetal')
    f.tube((-.123,.534,-.693),(.123,.534,-.693),.021,'metal')
    f.tube((0,.111,-.693),(0,.196,-.693),.121,'rubber',8)
    f.tube((0,.196,-.693),(0,.374,-.693),.106,'amber',8)
    f.tube((0,.369,-.693),(0,.403,-.693),.117,'char',8)
    stain(f,-s*.113,-.442,.406,1.066,'slip',6)
    f.box((0,.045,-1.318),(.307,.09,.429),'warning')


# Camera-right sign, distance past the start of the road, motif and discarded print.
SITES=[
    ('V02',-1,15.12,generator,'letter'),('V06',1,14.58,bicycle,'news'),
    ('V07',1,15.28,freight,'ticket'),('V13',-1,14.67,water,'notice'),
    ('V15',-1,15.61,hit,'letter'),('V20',1,14.93,trunk,'ticket'),
    ('V21a',-1,14.41,drain,'news')]


def build(m,scene):
    roads=data()[1]
    for j,(name,s,dist,motif,key) in enumerate(SITES):
        r=roads[name]
        across=s if r.axis=='Z' else -s
        x,z=r.xz(r.start+dist,r.center+across*(r.width*.5-.351))
        y=.049 if r.axis=='Z' else .062
        m.group('Curb56'+name,(x,y,z))
        f=Frame(m,(x,y,z),0 if r.axis=='Z' else 90)
        motif(f,s)
        # The paper trail may extend into the travel lane. It is entirely flat.
        rng=np.random.default_rng(5213+j)
        for i in range(21):
            x=-s*rng.uniform(.398,1.119)
            z=rng.uniform(-2.924,1.88)
            if i in (7,11,16):
                floor_sheet(f,s*rng.uniform(.596,.903),.143-y+.005,z,rng.uniform(-68,64),key,.166,.217)
            elif i%3:
                w=rng.uniform(.117,.263)
                floor_sheet(f,x,.004+i*.00034,z,rng.uniform(-81,79),key if i%2 else 'letter',w,w*1.32)
            else:
                v=f.p(x,0,z)
                a,b,c=v+[.071,.002,.053],v+[-.044,.002,.083],v+[.027,.002,-.108]
                tip=v+[.014,.057,.067]
                for tri in ([a,b,tip],[b,c,tip],[c,a,tip]):
                    m.quad(tri,'chip' if i%2 else 'dust',(0,1,0))

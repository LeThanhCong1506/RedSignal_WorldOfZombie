"""A halted ration run at the market and a vacated overflow bed at Rescue 07.

West side of the shop and west side of the triage yard only. Leave the rear
entrance, supply pallets, drain run and ambulance access on their own slabs.
"""
import math
import random
import numpy as np
from geometry import xyz
from outbreak_props import Frame, first_aid


POSES = [
    ('backdock', [-29.84,1.78,-82.4], [12,152,0]),
    ('dockclose', [-27.3,1.71,-84.09], [17,177,0]),
    ('servicecourt', [-63.4,1.77,-106.05], [11,210,0]),
    ('reliefclose', [-69.8,1.55,-108.15], [13,132,0]),
]
UP=(0,1,0)


def _cloth(f,points,key):
    """Two-sided canvas with consistent creases when seen from underneath."""
    pts=[f.p(*v) for v in points]
    for i in range(2,len(pts)):
        q=[pts[0],pts[i-1],pts[i]]
        f.m.quad(q,key)
        f.m.quad(q[::-1],key)


def _paper(f,x,y,z,w,h,key):
    q=[f.p(x+dx*w,y+dy*h,z) for dx,dy in ((.5,.5),(-.5,.5),(-.5,-.5),(.5,-.5))]
    f.m.quad(q,key,f.r[:,2])


def _spill(f,n):
    """Windblown records, a scuffed foot patch and a few scraps of packing."""
    rng=random.Random(714+n)
    u=rng.uniform
    ring=[]
    for i in range(17):
        a=math.tau*i/17
        ring.append(f.p(math.sin(a)*u(.36,.87),.009,math.cos(a)*u(.24,.53)))
    for i,v in enumerate(ring):
        f.m.quad([v,ring[i-1],f.p(0,.009,0)],'slick',UP)
    for j in range(n):
        t=j/n
        sheet=Frame(f.m,f.p(u(-.45,.35)*(1+t),.012+.0003*j,t*1.51-.24),u(-160,160))
        size=u(.042,.107)
        q=[sheet.p(x*size,dy,z*size) for x,dy,z in
           ((-1,0,1.34),(1,0,1.33),(1,u(.002,.042),-1.32),(-1,0,-1.31))]
        f.m.quad(q,rng.choice(('news','ticket','dust','letter','board','notice')),UP)


def _carton(f,x,y,z,w,h,d,key):
    f.box((x,y+h/2,z),(w,h,d),key)
    f.box((x,y+h*.5,z),(.063,h+.007,d+.008),'ivory')
    _paper(f,x+.18*w,y+h*.49,z+d*.5+.006,.257*w,h*.53,'ticket')


def _cage(m,y):
    """Cage with a bowed side rail, wire lattice, hand tags and missing stock."""
    o=(-26.92,y,-87.88)
    m.group('DockCage',o)
    f=Frame(m,o,-12)
    for x in (-.426,.426):
        for z in (-.32,.32):
            f.tube((x-.039,.081,z),(x+.039,.081,z),.081,'rubber',8)
            f.box((x,.143,z),(.112,.089,.058),'metal')
        for z in (-.382,.382):
            f.box((x,.959,z),(.038,1.57,.041),'dirtyMetal')
        for h in (.362,.91,1.71):
            f.box((x,h,0),(.033,.04,.805),'metal')
        for z in np.linspace(-.297,.3,6):
            f.box((x,.981,z),(.013,1.43,.014),'metal')
    for h in (.36,.91,1.71):
        f.box((0,h,-.382),(.848,.047,.044),'metal')
    for x in np.linspace(-.35,.35,6):
        f.box((x,.982,-.38),(.013,1.436,.013),'dirtyMetal')
    f.box((0,.206,0),(.929,.078,.86),'dark')
    f.box((0,.235,.427),(.856,.063,.022),'warning')
    f.box((0,.895,0),(.838,.046,.761),'grid')
    _carton(f,-.185,.245,-.046,.434,.448,.568,'board')
    _carton(f,.221,.245,.054,.333,.319,.529,'dust')
    _carton(f,.145,.918,-.029,.481,.338,.529,'dirtyWhite')
    f.beam((-.43,1.013,.414),(.103,.779,.545),.035,.032,'rust')
    f.beam((.103,.779,.545),(.365,.703,.682),.034,.033,'metal')
    f.box((0,1.592,.397),(.867,.263,.039),'char')
    m.sign(f.p(0,1.592,.42),.836,.242,'RATIONS  /  02',f.yaw,'gold')
    m.collision(f.p(0,.89,0),(.891,1.7,.79),f.yaw)
    # A second pallet left at the wall. Two used strips of webbing lie slack.
    p=Frame(m,(-26.91,y,-89.26),-84)
    for x in (-.45,0,.45):
        p.box((x,.053,0),(.113,.106,.815),'wood')
    for i in range(6):
        p.box((0,.125,-.36+i*.144),(1.21,.038,.117),'board')
    _carton(p,-.243,.144,-.047,.638,.415,.619,'dirtyWhite')
    _carton(p,-.211,.559,-.061,.562,.289,.537,'board')
    _carton(p,.335,.144,.039,.421,.473,.617,'dust')
    for x,dx in [(-.428,-.167),(.266,.23)]:
        p.beam((x,.148,.264),(x,.15,.412),.023,.006,'dirtyGreen',(0,1,0))
        p.beam((x,.15,.412),(x+dx,.009,.607),.023,.006,'dirtyGreen',(0,1,0))
    m.collision(p.p(0,.33,0),(1.12,.66,.81),p.yaw)


def _crate(m,y):
    """Front face split off a packing crate. Part of its contents rolled out."""
    o=(-27.01,y,-86.61)
    m.group('DockSpill',o)
    f=Frame(m,o,9)
    _spill(Frame(m,(-27.37,y,-86.03),-31),24)
    f.box((0,.039,0),(.887,.078,.704),'board')
    for s in (-1,1):
        for z in (-.302,.302):
            f.box((s*.401,.293,z),(.072,.461,.056),'wood')
        for h in (.156,.298,.44):
            f.box((s*.449,h,0),(.033,.123,.68),'board')
    for h in (.156,.298,.44):
        f.box((0,h,-.343),(.928,.123,.037),'wood')
    for x in (-.234,.204):
        f.box((x,.196,-.127),(.307,.236,.317),'dirtyGold' if x<0 else 'dirtyGreen')
        f.box((x,.285,-.127),(.323,.031,.331),'ivory')
    # Stagger the broken ends. One plank is still attached by its left end.
    for h,w,s in ((.133,.324,-1),(.147,.216,1),(.401,.186,1)):
        f.box((s*(.461-w*.5),h,.346),(w,.109,.038),'wood')
        tip=s*(.461-w)
        for dy in (-.041,.019):
            _cloth(f,[(tip,h+dy,.361),(tip-.074*s,h+dy+.012,.362),
                      (tip,h+dy+.034,.361)],'board')
    f.beam((-.455,.334,.37),(.154,.061,.591),.114,.034,'board')
    f.box((.189,.019,.838),(.765,.038,.138),'board')
    m.collision(f.p(0,.202,-.019),(.872,.404,.636),f.yaw)
    # Ring seams and pale bands make the two fallen tins readable at arm's length.
    for x,z,angle,tone in ((-.417,.627,-27,'dirtyBlue'),(.407,1.239,70,'dirtyRed'),
                          (-.913,1.607,32,'dirtyGreen'),(-1.126,1.245,99,'dirtyGold')):
        t=Frame(m,f.p(x,0,z),angle)
        t.tube((-.118,.081,0),(.118,.081,0),.078,'metal',8)
        t.tube((-.101,.081,0),(.101,.081,0),.08,tone,8)
        t.tube((-.06,.081,0),(-.024,.081,0),.081,'ivory',8)


def _shelter(m,y):
    """Three intact poles and a buckled rear leg with the rainfly still attached."""
    o=(-67.24,y,-111.76)
    m.group('ReliefFly',o)
    f=Frame(m,o,4)
    corners=[(-1.44,2.21,1.37),(1.44,2.21,1.37),
             (1.44,2.21,-1.37),(-1.279,1.08,-1.36)]
    ridge=(.186,2.786,.081)
    for i,a in enumerate(corners):
        x,h,z=a
        f.box((x,.037,z),(.207,.074,.22),'rubber')
        if i==3:
            knee=(-1.756,.472,-1.654)
            f.beam((x,.05,z),knee,.052,.055,'metal')
            f.beam(knee,a,.054,.051,'rust')
            f.box(knee,(.091,.093,.098),'dark')
        else:
            f.box((x,h*.5,z),(.058,h,.059),'metal')
            f.box((x,.492,z),(.079,.942,.079),'dirtyWhite')
            f.box((x,.932,z),(.086,.172,.086),'warning')
        m.collision(f.p(x,h*.5,z),(.104,h,.104),f.yaw)
        b=corners[(i+1)%4]
        f.beam(a,b,.048,.048,'dirtyWhite',(0,1,0))
        for k in range(2):
            t=(k+1)*.5
            u=t-.5
            start=np.array(a)*(1-u)+np.array(b)*u
            end=np.array(a)*(1-t)+np.array(b)*t
            f.beam(start,end-[0,.192,0],.031,.033,'dirtyMetal',(0,1,0))
            f.beam(end,start-[0,.192,0],.031,.033,'dirtyMetal',(0,1,0))
        f.beam(a,ridge,.046,.047,'metal',(0,1,0))
        # Tension creases and a weak hem pulled down at the failed leg.
        p=np.array(a)+[0,.045,0]
        q=np.array(b)+[0,.045,0]
        peak=np.array(ridge)+[0,.045,0]
        def hem(t):
            return p*(1-t)+q*t + [0,-.068*math.sin(math.pi*t),0]
        for j in range(6):
            lo,hi=j/6,(j+1)/6
            left,right=hem(lo),hem(hi)
            _cloth(f,[peak,left,right],'dirtyWhite' if i in (0,2) else 'dirtyGreen')
            lh,rh=.235,.235
            if i==3 and j in (1,2):rh=.482 if j==1 else .066
            _cloth(f,[left,right,right-[0,rh,0],left-[0,lh,0]],'green')
    f.box((0,1.955,1.411),(2.13,.369,.037),'dark')
    m.sign(f.p(0,1.955,1.436),2.072,.324,'OVERFLOW   /   07',f.yaw,'green')
    for x in (-.948,.948):
        f.box((x,2.173,1.402),(.05,.179,.044),'dust')
    # Rear wall only, with a torn flap at the low corner.
    a,b=np.array(corners[2]),np.array(corners[3])
    def panel(t,h):
        v=a*(1-t)+b*t
        return (v[0],v[1]-h*(v[1]-.123),v[2]-.043-.061*math.sin(6*t+h))
    for j in range(8):
        u,t=j/8,(j+1)/8
        _cloth(f,[panel(u,.072),panel(t,.072),panel(t,.93 if j!=6 else .409),
                  panel(u,.961 if j!=7 else .712)],'dirtyGreen')
    f.box((.545,1.406,-1.201),(.509,.638,.036),'dust')
    _paper(f,.545,1.406,-1.178,.465,.594,'notice')
    for x in (.343,.75):
        f.beam((x,1.68,-1.219),(x,1.68,-1.426),.043,.034,'metal',(0,1,0))


def _bed(m,y):
    o=(-67.27,y,-111.82)
    m.group('OverflowBed',o)
    f=Frame(m,o,-7)
    for s in (-1,1):
        for x in (-.723,.723):
            f.beam((x,.028,s*.311),(-x,.468,s*.311),.049,.042,'metal')
            f.box((x,.031,s*.311),(.117,.062,.084),'rubber')
        f.box((0,.452,.365*s),(2.034,.069,.052),'dirtyMetal')
        f.tube((0,.248,.282*s),(0,.248,.355*s),.042,'chrome')
    f.box((0,.472,0),(1.989,.069,.714),'dirtyGreen')
    f.box((0,.545,0),(1.931,.104,.701),'ivory')
    m.collision(f.p(0,.305,0),(1.969,.61,.747),f.yaw)
    # Raised pillow and a striped blanket pulled over the edge of the cot.
    def cushion(i,w,d,h):
        a=math.tau*i/12
        return (.704+w*math.sin(a),h,.016+d*math.cos(a))
    for i in range(12):
        q=[cushion(j,.233,.306,.589) for j in (i,i+1)]
        r=[cushion(j,.165,.212,.698) for j in (i,i+1)]
        f.m.quad([f.p(*p) for p in q+r[::-1]],'white',UP)
        f.m.quad([f.p(*p) for p in r+[(.704,.724,.016)]],'ivory',UP)
    def fold(x,h,z):
        if h<.18:h+=.066*math.cos(x*13)
        drape=max(0,.6-h)
        return (x+.039*z,h+.018*math.sin(23*x+z),z+.112*drape*math.sin(21*x))
    edges=[(-.884,'blue'),(-.798,'dirtyWhite'),(-.754,'dirtyBlue'),(-.557,'blue'),
           (-.353,'dirtyBlue'),(-.241,'blue'),(-.124,'dirtyBlue'),(.073,'dirtyWhite'),(.136,'blue'),(.28,'blue')]
    for (a,key),(b,_) in zip(edges,edges[1:]):
        curve=[(.491,-.382),(.625,-.345),(.628,.041),(.623,.351),
               (.568,.408),(.128,.463)]
        for (h,u),(k,v) in zip(curve,curve[1:]):
            _cloth(f,[fold(a,h,u),fold(b,h,u),fold(b,k,v),fold(a,k,v)],key)
    # Drip stand with a spent hanging bag, interrupted line and broad feet.
    d=Frame(m,(-66.115,y,-111.089),21)
    for yaw in (0,120,240):
        leg=Frame(m,d.o,yaw)
        leg.beam((0,.113,0),(.269,.039,0),.036,.035,'chrome')
        leg.box((.269,.023,0),(.071,.046,.069),'rubber')
    d.tube((0,.073,0),(0,1.904,0),.019,'metal')
    d.box((0,1.868,0),(.47,.035,.028),'chrome')
    d.box((-.179,1.778,0),(.032,.159,.02),'chrome')
    d.box((-.179,1.574,0),(.174,.268,.057),'glasslit')
    _paper(d,-.179,1.594,.032,.139,.164,'letter')
    d.box((-.179,1.42,0),(.036,.075,.037),'dirtyBlue')
    line=[(-.179,1.389,0),(-.238,.914,-.009),(-.386,.387,-.039),(-.537,.105,-.076)]
    for a,b in zip(line,line[1:]):d.tube(a,b,.007,'ivory',4)
    first_aid(Frame(m,(-68.464,y,-111.15),-31))
    _spill(Frame(m,(-67.26,y,-110.79),18),30)
    p=Frame(m,(-67.51,y,-110.56),-21)
    p.box((0,.016,0),(.278,.032,.38),'board')
    m.quad([p.p(x,.034,z) for x,z in [(-.124,.151),(.113,.166),(.124,-.164),(-.122,-.148)]],'letter',UP)
    p.box((0,.043,.147),(.113,.018,.042),'metal')


def build(m,scene):
    by={e['name']:e for e in scene if e.get('ActiveSelf',True)}
    def floor(name,expected):
        e=by[name]
        h=xyz(e)[1]+xyz(e,'scale')[1]*.5
        assert abs(h-expected)<.001 and e['collidable'],name
        return h
    assert abs(xyz(by['Store west brickwork'])[2]+92.483)<.001
    dock=floor('Market delivery apron',.18)
    yard=floor('Triage west court',.085)
    _cage(m,dock)
    _crate(m,dock)
    _shelter(m,yard)
    _bed(m,yard)

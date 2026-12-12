"""Two interrupted transfers and the emergency registration point on park turf."""
from math import cos, sin, tau
import numpy as np
from outbreak_props import Frame, first_aid, cone

POSES = [
    ('m01Wait',[5.87,1.74,-6.02],[9,80,0]),
    ('m12Wait',[-14.32,1.77,56.43],[9,340,0]),
    ('cAid',[13.75,1.71,64.41],[6,296,0]),
]


def child(f, x, y, z, yaw=0):
    return Frame(f.m, f.p(x,y,z), f.yaw + yaw)


def cloth(f, points, key):
    q = [f.p(*p) for p in points]
    f.m.quad(q,key)
    f.m.quad(q[::-1],key)


def sheet(f, x, y, z, w, h, key, angle=0):
    t=child(f,x,y,z,angle)
    f.m.quad([t.p(s*w/2,.003,u*h/2) for s,u in
              ((-1,1),(1,1),(1,-1),(-1,-1))],key)


def transfer(f, key):
    # A broken pane sits inside the original posts and below the fascia.
    f.m.quad([f.p(x,y,-.692) for x,y in
              [(-1.73,.218),(-.444,.218),(-.444,2.221),(-1.73,2.221)]],key)
    for i,(x,z,t,k) in enumerate([
            (-1.37,.175,17,'letter'),(-.69,.775,132,'ticket'),
            (-.47,.279,-18,'news'),(.325,.936,6,'letter'),(.074,.597,-68,'ticket')]):
        sheet(f,x,0,z,.168 if i%2 else .216,.241,k,t)


def pack(f, mat):
    # Soft rucksack with a zippered pouch, twin bindings and carry loop.
    f.box((0,.181,0),(.35,.362,.226),mat)
    f.box((0,.363,0),(.294,.053,.19),mat)
    f.box((0,.128,.132),(.29,.18,.075),'dirtyMetal')
    f.box((0,.202,.173),(.257,.021,.012),'rubber')
    for s in (-1,1):
        f.box((.114*s,.297,.119),(.039,.138,.02),'char')
        f.box((.114*s,.242,.136),(.046,.04,.021),'metal')
        f.box((.074*s,.417,0),(.021,.066,.034),'char')
    f.box((0,.45,0),(.169,.025,.034),'char')


def luggage(m):
    pos=(9.04,.19,-5.43)
    m.group('WaitMeridian',pos)
    f=Frame(m,pos,270)
    transfer(f,'broken')
    # The seat is .461 high, with armrests at -1.41, -.56 and .31.
    pack(child(f,-1.01,.461,-.199,12),'dirtyRed')
    sheet(f,-.116,.461,-.203,.21,.287,'news',19)
    t=child(f,1.079,0,-.017,-9)
    t.box((0,.079,0),(.787,.158,.47),'dirtyBlue')
    t.box((0,.153,0),(.804,.027,.483),'metal')
    t.box((0,.166,0),(.743,.016,.436),'rubber')
    for x in (-.263,.263):
        t.box((x,.131,.249),(.065,.056,.028),'chrome')
        t.box((x,.058,.244),(.042,.09,.022),'trim')
    t.box((0,.085,.269),(.197,.037,.07),'char')
    # Crooked lid, clothing, poking luggage tag, broken buckle.
    t.beam((0,.157,-.21),(0,.629,-.321),.077,.784,'dirtyBlue',(1,0,0))
    t.beam((0,.177,-.168),(0,.605,-.266),.018,.71,'char',(1,0,0))
    for x in (-.145,.145):
        t.beam((x,.188,-.151),(-x,.597,-.242),.03,.008,'dust')
    t.box((-.155,.227,.004),(.357,.108,.362),'dirtyWhite')
    t.box((.174,.244,.03),(.289,.14,.374),'dirtyRed')
    t.box((-.112,.312,.018),(.348,.063,.253),'green')
    sheet(t,.13,.314,.016,.136,.21,'ticket',17)
    m.collision(t.p(0,.135,0),(.799,.27,.464),t.yaw)
    # A discarded bottle, cap and wet patch against the broken pane.
    b=child(f,-.029,0,.15,55)
    b.tube((-.147,.051,0),(.117,.051,0),.049,'shard',8)
    b.tube((-.073,.051,0),(.023,.051,0),.051,'ivory',8)
    b.tube((.117,.051,0),(.153,.051,0),.031,'shard')
    b.tube((.263,0,-.157),(.263,.028,-.157),.03,'red')
    for j in range(11):
        x=-1.622+.86*j/11
        z=.054+.266*sin(j*5)**2
        m.quad([f.p(x,.006,z),f.p(x+.043,.006,z-.049),
                f.p(x+.07,.008,z+.022)],'shard' if j%3 else 'glasslit',(0,1,0))


def wheelchair(f):
    # Spokes, hand rims, offset front castors, footplates and folded restraints.
    for s in (-1,1):
        x=.292*s
        for j in range(14):
            def rim(i,r,side=x):
                a=tau*i/14
                return side,.293+r*cos(a),-.111+r*sin(a)
            for off in (-.022,.022):
                f.m.quad([f.p(*rim(i,r,x+off)) for i,r in
                          [(j,.293),(j+1,.293),(j+1,.261),(j,.261)]],
                         'rubber',f.r@[off,0,0])
            f.m.quad([f.p(*rim(i,.293,x+off)) for i,off in
                      [(j,-.022),(j,.022),(j+1,.022),(j+1,-.022)]],
                     'char',f.r@[0,cos(tau*(j+.5)/14),sin(tau*(j+.5)/14)])
            if j%2==0:
                f.beam((x,.293,-.111),rim(j,.268),.008,.013,'metal',(1,0,0))
            f.beam(rim(j,.239,.32*s),rim(j+1,.239,.32*s),.013,.016,'chrome',(1,0,0))
        f.tube((.198*s,.293,-.111),(.336*s,.293,-.111),.039,'metal')
        f.tube((.199*s,.068,.328),(.262*s,.068,.328),.068,'rubber',8)
        f.box((.225*s,.157,.321),(.04,.18,.054),'chrome')
        f.beam((.227*s,.222,.324),(.227*s,.469,-.185),.033,.041,'metal',(1,0,0))
        f.beam((.227*s,.289,-.12),(.227*s,.467,.195),.033,.041,'metal',(1,0,0))
        f.beam((.18*s,.125,.385),(.18*s,.459,.134),.023,.036,'metal',(1,0,0))
        f.box((.139*s,.119,.458),(.176,.031,.176),'rubber')
        f.box((.227*s,.718,-.198),(.034,.588,.034),'metal')
        f.box((.227*s,.996,-.266),(.042,.042,.171),'char')
        f.box((.224*s,.562,.142),(.025,.195,.031),'metal')
        f.box((.222*s,.673,0),(.05,.052,.414),'char')
    f.box((0,.471,0),(.443,.057,.412),'dirtyBlue')
    f.box((0,.735,-.188),(.436,.371,.031),'dirtyBlue')
    f.box((0,.504,-.021),(.437,.012,.065),'rubber')
    f.box((.069,.515,-.021),(.063,.016,.074),'chrome')
    f.m.collision(f.p(0,.371,0),(.62,.742,.749),f.yaw)


def civic(m):
    pos=(-15.47,.15,59.515)
    m.group('WaitCivic',pos)
    f=Frame(m,pos,180)
    transfer(f,'cracks')
    wheelchair(child(f,1.01,0,.176,-17))
    first_aid(child(f,-.942,.461,-.195))
    cloth(f,[(-.404,.47,-.363),(.14,.47,-.363),(.14,.47,.03),(-.404,.47,.03)],'dirtyGold')
    cloth(f,[(-.404,.47,.03),(.14,.47,.03),(.145,.203,.098),(-.389,.113,.111)],'dirtyGold')
    # Saline on an unattended stand between the armrest and the hand rim.
    t=child(f,.461,0,.238)
    t.tube((0,0,0),(0,.049,0),.134,'metal',8)
    t.tube((0,.04,0),(0,1.99,0),.016,'chrome')
    t.box((-.081,1.968,0),(.21,.027,.022),'chrome')
    t.box((-.152,1.802,0),(.135,.304,.065),'shard')
    t.box((-.152,1.827,.035),(.108,.097,.007),'ivory')
    t.tube((-.152,1.656,0),(-.152,1.611,0),.022,'blue')
    line=[(-.152,1.611,0),(-.11,1.23,.094),(.047,.898,.122),(.154,.706,.118),(.279,.678,.021)]
    for a,b in zip(line,line[1:]):
        t.tube(a,b,.006,'dirtyWhite',4)


def canopy(f):
    # Shallow pitched canvas roof. Separate hanging hems create a real shadow line.
    for s in (-1,1):
        for v in (-1,1):
            x,z=s*2.275,v*1.394
            f.box((x,1.22,z),(.062,2.44,.062),'metal',True)
            f.box((x,.086,z),(.252,.172,.26),'rubber')
            f.box((x,2.19,z),(.102,.104,.102),'chrome')
            f.beam((x,1.979,z),(s*1.7,2.389,z),.042,.033,'metal')
            f.beam((x,2.38,z),(s*1.24,2.991,0),.063,.046,'metal')
        f.box((0,2.39,1.394*s),(4.58,.066,.077),'metal')
        f.box((2.275*s,2.39,0),(.082,.061,2.83),'metal')
        cloth(f,[(-2.406,2.46,s*1.532),(2.406,2.46,s*1.532),
                 (1.33,3.083,0),(-1.33,3.083,0)],'dirtyWhite')
        cloth(f,[(2.406*s,2.46,-1.532),(2.406*s,2.46,1.532),(s*1.33,3.083,0)],'dirtyWhite')
        for lo,hi,k in [(2.18,2.46,'dirtyRed'),(2.122,2.18,'ivory')]:
            cloth(f,[(x,y,1.532*s) for x,y in [(-2.406,lo),(2.406,lo),(2.406,hi),(-2.406,hi)]],k)
            cloth(f,[(2.406*s,y,z) for z,y in [(-1.532,lo),(1.532,lo),(1.532,hi),(-1.532,hi)]],k)
    f.box((0,3.048,0),(2.644,.044,.067),'chrome')
    f.box((0,2.42,0),(2.57,.051,.102),'metal')
    f.box((0,2.38,0),(2.21,.042,.085),'lamp')
    for x in (-1.245,1.245):
        f.box((x,2.721,0),(.041,.62,.04),'metal')
    f.m.sign(f.p(0,2.321,1.544),3.83,.253,'NORTH PARK   /   MEDICAL AID',f.yaw,'red')
    # Canvas rear wall and side curtains gathered open at the front posts.
    f.box((0,1.232,-1.429),(4.526,2.262,.044),'dirtyWhite',True)
    for s in (-1,1):
        for x in (1.11,2.198):
            f.box((s*x,1.241,-1.396),(.039,2.25,.023),'dust')
        for v in (-1,1):
            a=(s*2.32,2.31,1.42*v)
            b=(s*2.32,2.31,0)
            c=(s*2.32,.16,.784*v)
            d=(s*2.32,.13,1.447*v)
            cloth(f,[a,b,c,d],'dirtyWhite')
            f.box((s*2.32,1.13,v*1.008),(.049,.096,.987),'dirtyRed')
        f.m.collision(f.p(s*2.32,1.186,0),(.042,2.372,2.78),f.yaw)


def field_desk(f):
    # Missing-person notes are pinned to the rear panel behind the registrar.
    f.box((-.851,1.44,-1.36),(2.302,1.36,.07),'wood')
    f.box((-.851,1.44,-1.31),(2.203,1.273,.046),'board')
    f.m.sign(f.p(-.851,1.91,-1.28),2.12,.24,'FAMILY TRACING',f.yaw,'green')
    for j in range(12):
        x=-1.718+.342*(j%6)+.021*sin(j*2)
        y=1.545-.433*(j//6)+.045*cos(j*3)
        key=['letter','notice','dirtyWhite','letter','ticket'][j%5]
        f.m.quad([f.p(x+dx,y+dy,-1.273) for dx,dy in
                  [(-.134,-.173),(.134,-.173),(.134,.173),(-.134,.173)]],key)
        f.box((x,y+.15,-1.266),(.026,.028,.02),'red')
        if j%3==2:
            f.box((x-.038,y+.017,-1.266),(.115,.146,.009),'trim')
            f.box((x-.038,y+.038,-1.257),(.054,.061,.009),'dust')
            f.box((x-.038,y-.031,-1.257),(.097,.043,.009),'dirtyBlue')
    t=child(f,-.932,0,.357,-6)
    t.box((0,.787,0),(2.071,.079,.78),'dust')
    t.box((0,.733,0),(1.946,.052,.742),'metal')
    for s in (-1,1):
        for x in (-.871,.871):
            t.beam((x,.025,.323*s),(x,.737,-.327*s),.046,.044,'chrome',(1,0,0))
            t.box((x,.019,.323*s),(.072,.038,.073),'rubber')
    t.m.collision(t.p(0,.41,0),(2.026,.82,.757),t.yaw)
    first_aid(child(t,-.69,.8265,.011,8))
    for i in range(4):
        u=child(t,.694,.8265+.048*i,.127,8-6*i)
        u.box((0,.024,0),(.363,.048,.38),'dirtyBlue' if i%2 else 'board')
        u.box((0,.024,.193),(.174,.028,.007),'ivory')
    sheet(t,.689,1.0185,.116,.237,.292,'letter',-8)
    sheet(t,-.142,.8265,.145,.24,.308,'letter',-9)
    sheet(t,.124,.8265,-.136,.217,.248,'ticket',23)
    t.tube((-.317,.8265,-.214),(-.317,.98,-.214),.057,'ivory',8)
    t.tube((-.317,.98,-.214),(-.317,.991,-.214),.052,'char',8)


def relief(m):
    pos=(8.65,.015,66.95)
    m.group('ParkAid',pos)
    f=Frame(m,pos,90)
    canopy(f)
    field_desk(f)
    # Abandoned folding cot facing out. Pillow, straps and a slipped blanket.
    c=child(f,1.301,0,-.135,-4)
    c.box((0,.462,0),(.766,.088,2.036),'dirtyGreen')
    c.box((0,.557,0),(.752,.105,1.98),'ivory')
    for s in (-1,1):
        c.box((s*.398,.466,0),(.045,.057,2.103),'metal')
        for z in (-.769,.769):
            c.beam((s*.34,.022,z),(-s*.34,.433,z),.039,.04,'chrome')
            c.box((s*.34,.02,z),(.067,.04,.082),'rubber')
    c.box((0,.685,-.677),(.54,.151,.372),'white')
    c.box((0,.635,.396),(.778,.055,1.04),'dirtyBlue')
    c.box((0,.673,.5),(.802,.026,.092),'char')
    cloth(c,[(-.389,.661,-.124),(-.389,.661,.916),(-.479,.318,.751),(-.487,.123,-.128)],'dirtyBlue')
    m.collision(c.p(0,.304,0),(.824,.608,2.042),c.yaw)
    pack(child(f,-1.834,0,.985,27),'dirtyGreen')
    cone(child(f,1.936,0,1.569,127),True)
    for j,(x,z) in enumerate([(-1.25,1.06),(-1.11,1.65),(-.36,1.382),(.078,1.57),
                             (.64,1.952),(.082,2.28),(-.83,2.065)]):
        sheet(f,x,0,z,.245,.316,['letter','news','ticket'][j%3],39*j+13)


def build(m, scene):
    # The benches and clearance pockets belong to the measured RS35 shelters.
    anchors={e['name']:e for e in scene if e.get('ActiveSelf',True)}
    for name, pos in [('RD_BusM01',(0,0,-11)),('RD_BusM12',(-15,0,58))]:
        e=anchors['RS35District '+name]
        if not np.allclose([e['position'][k] for k in 'xyz'],pos):
            raise ValueError('Recheck shelter position: '+name)
    luggage(m)
    civic(m)
    relief(m)

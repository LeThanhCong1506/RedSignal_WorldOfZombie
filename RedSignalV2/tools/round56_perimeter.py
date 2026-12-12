"""Four quiet evacuation incidents on surveyed hardstanding beyond the kerbs."""
from math import cos, sin, tau
from outbreak_props import Frame, cordon, cone
from outbreak_shelter import child, sheet, pack

POSES = [
    ('court56',[-157.2,1.66,-134.45],[9,320,0]),
    ('lawn56',[-64.61,1.67,152.24],[8,199,0]),
    ('stores56',[121.08,1.71,121.65],[9,186,0]),
    ('works56',[131.07,1.68,-135.11],[7,35,0]),
]


def notice(f, label, width, style, lift=0.):
    for s in (-1,1):
        x=s*width*.385
        f.box((x,.049,0),(.214,.098,.453),'rubber')
        f.box((x,.845+lift*.5,0),(.048,1.63+lift,.048),'metal')
        f.box((x,.426,0),(.056,.205,.056),'amber')
    f.box((0,1.477+lift,.048),(width,.408,.061),'trim')
    f.m.sign(f.p(0,1.477+lift,.082),width-.052,.371,label,f.yaw,style)
    f.box((0,1.106+lift,.032),(width,.178,.048),'ivory')
    f.m.collision(f.p(0,.835+lift*.5,.018),(width*.812,1.67+lift,.13),f.yaw)


def baggage(f, h, key):
    # Zip-around canvas, press-stud flaps, tag and telescopic handle.
    f.box((0,h*.5,0),(.466,h,.321),key,True)
    f.box((0,h*.51,.093),(.477,h*.97,.028),'rubber')
    f.box((0,h*.321,.196),(.345,h*.465,.072),'trim')
    f.box((0,h*.496,.236),(.287,.026,.014),'chrome')
    f.box((.093,h*.672,.177),(.132,.093,.028),'letter')
    for s in (-1,1):
        f.box((s*.099,h+.139,-.096),(.022,.281,.026),'chrome')
        f.box((s*.203,h-.043,.147),(.071,.09,.043),'char')
    f.box((0,h+.28,-.096),(.279,.052,.053),'char')


def court(m):
    # Cases waiting at the gate, a child carrier and one bag left unfastened.
    anchor=(-160.75,.044,-130.24)
    m.group('P56Court',anchor)
    f=Frame(m,anchor,180)
    notice(child(f,.906,0,-.482,8),'LAST PICKUP  23:40',1.938,'green')
    baggage(child(f,1.376,0,.123,17),.756,'dirtyRed')
    baggage(child(f,.756,0,.324,-9),.563,'dirtyBlue')
    pack(child(f,.183,0,.062,-36),'dirtyGold')
    b=child(f,-.789,0,.062,-33)
    # Empty pushchair. The curved hood is fabric over an articulated frame.
    for s in (-1,1):
        x=s*.293
        for z,r in ((-.318,.137),(.33,.091)):
            b.tube((x-.037,r,z),(x+.037,r,z),r,'rubber',12)
            b.tube((x-.04,r,z),(x+.04,r,z),r*.55,'metal',6)
        b.beam((x,.105,.33),(x,1.121,-.528),.033,.034,'metal',(1,0,0))
        b.beam((x,.144,-.316),(x,.693,.192),.041,.038,'chrome',(1,0,0))
        b.box((x,.641,.016),(.043,.042,.438),'char')
        b.box((x,.491,.137),(.035,.302,.036),'metal')
    b.box((0,1.121,-.528),(.623,.053,.057),'char')
    b.box((0,.459,.009),(.565,.097,.482),'dirtyRed')
    b.beam((0,.447,-.201),(0,.846,-.286),.062,.531,'dirtyBlue',(1,0,0))
    b.box((0,.301,.313),(.471,.041,.167),'char')
    b.beam((0,.45,.202),(0,.301,.318),.041,.411,'dirtyMetal',(1,0,0))
    b.box((0,.642,.216),(.563,.052,.05),'rubber')
    b.box((0,.263,-.04),(.481,.098,.354),'dirtyBlue')
    def hood(s,j):
        a=tau*j/14
        return b.p(s*.29,.746+.32*sin(a),-.125-.335*cos(a))
    for j in range(5):
        pts=[hood(-1,j),hood(1,j),hood(1,j+1),hood(-1,j+1)]
        m.quad(pts,'dirtyRed' if j<4 else 'ivory')
        m.quad(pts[::-1],'dust')
        for s in (-1,1):
            pts=[b.p(s*.29,.746,-.125),hood(s,j),hood(s,j+1)]
            m.quad(pts,'dirtyRed',b.r@[s,0,0])
            m.quad(pts,'char',b.r@[-s,0,0])
    m.collision(b.p(0,.38,-.054),(.637,.76,.791),b.yaw)
    # A blanket protrudes from the open holdall rather than a closed box.
    t=child(f,-1.931,0,.431,19)
    t.box((0,.04,0),(.684,.08,.421),'dirtyGreen')
    for s in (-1,1):
        t.box((s*.315,.119,0),(.049,.233,.415),'dirtyGreen')
        t.box((0,.119,s*.189),(.663,.232,.046),'dirtyGreen')
    t.box((0,.183,0),(.558,.216,.33),'dirtyWhite')
    t.beam((-.115,.283,.102),(-.115,.271,.257),.031,.249,'dirtyGold',(1,0,0))
    t.beam((-.115,.274,.254),(-.115,.05,.319),.031,.249,'dirtyGold',(1,0,0))
    for j,(x,z) in enumerate([(-1.979,-.405),(-1.496,.921),(-.085,.451),
                             (.363,.762),(.472,.376),(1.827,.409),(2.192,.736)]):
        sheet(f,x,0,z,.169,.197,('letter','ticket','news')[j%3],-73+j*36)


def can(f, key):
    f.box((0,.217,0),(.316,.434,.218),key)
    for s in (-1,1):
        f.box((s*.093,.465,0),(.028,.101,.051),key)
        f.beam((s*.119,.08,.113),(-s*.119,.347,.113),.027,.01,'dust')
    f.box((0,.517,0),(.217,.036,.051),key)
    f.box((-.103,.459,.067),(.081,.048,.074),'red')


def water(m):
    # The V04 green verge has a 3.94 m gap between two existing hedges.
    anchor=(-66.34,.15,147.36)
    m.group('P56Water',anchor)
    f=Frame(m,anchor)
    t=child(f,.657,0,-.051)
    # Emergency IBC tank, protective cage, tap, transport pallet and drip tray.
    for x in (-.629,0,.629):
        t.box((x,.097,0),(.174,.194,1.019),'dirtyMetal')
    t.box((0,.235,0),(1.565,.097,1.117),'metal')
    t.box((0,.315,0),(1.384,.094,.935),'dust')
    t.box((0,.951,0),(1.431,1.195,.951),'dirtyWhite')
    t.box((0,1.567,0),(1.306,.113,.878),'dirtyWhite')
    t.tube((0,1.621,0),(0,1.728,0),.168,'dirtyRed',10)
    for s in (-1,1):
        for x in (-.746,-.448,-.151,.151,.448,.746):
            t.box((x,.944,.508*s),(.03,1.386,.034),'metal')
        for z in (-.267,0,.267):
            t.box((.746*s,.944,z),(.031,1.386,.034),'metal')
        for h in (.332,.567,.829,1.083,1.352,1.627):
            t.box((0,h,.536*s),(1.531,.03,.026),'chrome')
            t.box((.768*s,h,0),(.028,.03,1.094),'chrome')
    t.box((0,1.079,.564),(1.132,.391,.045),'dirtyBlue')
    m.sign(t.p(0,1.079,.591),1.112,.353,'WATER   /   EMPTY',t.yaw,'navy')
    t.tube((0,.447,.459),(0,.447,.755),.054,'metal')
    t.box((0,.522,.643),(.195,.047,.056),'red')
    t.tube((0,.454,.745),(0,.336,.745),.041,'chrome')
    m.collision(t.p(0,.819,0),(1.536,1.638,1.091))
    t.tube((0,0,.764),(0,.233,.764),.194,'blue',10)
    t.tube((0,.229,.764),(0,.242,.764),.179,'char',10)
    can(child(f,-.563,0,.449,-31),'dirtyGold')
    can(child(f,-1.029,0,.121,24),'green')
    # Empty drum on its side. Eight-sided hoops lie flat on the grass.
    b=child(f,-1.139,0,1.03,-24)
    b.tube((-.403,.261,0),(.403,.261,0),.237,'dirtyBlue',8)
    for x in (-.374,-.19,.19,.374):
        b.tube((x-.023,.261,0),(x+.023,.261,0),.261,'metal',8)
    b.tube((.403,.355,.072),(.431,.355,.072),.048,'char')
    m.collision(b.p(0,.247,0),(.779,.494,.46),b.yaw)
    for i,(x,z) in enumerate([(-.45,1.113),(.157,.855),(1.432,.78),(1.111,1.29),(-1.523,.404)]):
        sheet(f,x,0,z,.111,.192,'ticket' if i%2 else 'letter',-25+77*i)


def carton(f, w, h, d, key, open_box=False):
    if open_box:
        f.box((0,.017,0),(w,.034,d),'wood')
        for s in (-1,1):
            f.box((s*(w/2-.017),h/2,0),(.034,h,d),key)
            f.box((0,h/2,s*(d/2-.017)),(w-.068,h,.034),key)
            f.beam((0,h,(d/2-.017)*s),(0,h+.041,(d/2+.14)*s),
                   .023,w-.036,'board',(1,0,0))
    else:
        f.box((0,h/2,0),(w,h,d),key)
        f.box((0,h/2,0),(.058,h+.003,d+.003),'dirtyGold')
    f.box((w*.249,h*.622,d/2+.004),(.145,.107,.007),'letter')
    f.box((-w*.233,h*.458,d/2+.006),(.094,.057,.009),'trim')


def supplies(m):
    # Uncollected food at the north depot. Keep behind the V33 return.
    anchor=(120.72,.129,116.632)
    m.group('P56Supply',anchor)
    f=Frame(m,anchor)
    t=child(f,.791,0,-.606,7)
    for x in (-.648,0,.648):
        t.box((x,.071,0),(.16,.142,1.069),'wood')
    for i in range(7):
        t.box((0,.177,-.478+i*.16),(1.559,.07,.134),'board')
    for j in range(3):
        for s in (-1,1):
            for v in (-1,1):
                if j==2 and s<0:continue
                box=child(t,.371*s,.212+j*.385,.251*v)
                carton(box,.696,.385,.473,'board' if (s*v==1)^(j==1) else 'dust')
    for x in (.173,.594):
        t.box((x,.801,0),(.043,1.188,1.002),'dirtyGreen')
    m.collision(t.p(0,.486,0),(1.485,.972,1.043),t.yaw)
    m.collision(t.p(.37,1.151,0),(.703,.346,.965),t.yaw)
    notice(child(f,.887,0,-1.866,0),'FOOD COLLECTION',1.926,'gold',.257)
    # Knocked-over two-wheel dolly, one flap open, small cans scattered.
    u=child(f,-.845,0,.044,12)
    for s in (-1,1):
        u.box((0,.054,s*.26),(1.534,.081,.057),'dirtyRed')
        u.tube((.634,.142,.218*s),(.634,.142,.351*s),.142,'rubber',8)
        u.tube((.634,.142,.209*s),(.634,.142,.356*s),.074,'metal',8)
        u.box((-.753,.082,s*.196),(.066,.113,.245),'char')
    u.box((.785,.227,0),(.042,.453,.615),'dirtyRed')
    for x in (-.661,-.44,.063,.351):
        u.box((x,.065,0),(.065,.051,.504),'metal')
    # Lay the load against the hand truck runners.
    carton(child(u,.102,.095,0),.626,.308,.369,'dust',True)
    for x in (-.091,.093,.273):
        u.tube((x,.126,.02),(x,.42,.02),.077,'dirtyGreen',8)
        u.tube((x,.415,.02),(x,.439,.02),.079,'metal',8)
    m.collision(u.p(.052,.168,0),(1.238,.336,.585),u.yaw)
    for i,(x,z,a) in enumerate([(-1.897,.409,42),(-1.48,.739,17),(.471,.646,-35),(1.371,.269,6)]):
        w=child(f,x,0,z,a)
        w.tube((-.116,.08,0),(.116,.08,0),.08,'green' if i%2 else 'dirtyRed',8)
        w.tube((-.119,.08,0),(-.11,.08,0),.079,'chrome',8)
        w.tube((.11,.08,0),(.119,.08,0),.079,'metal',8)
    for i,(x,z) in enumerate([(-1.379,.445),(-.621,.83),(.03,.689),(.929,.385),(1.771,.581)]):
        sheet(f,x,0,z,.191,.263,'news' if i%2 else 'letter',31*i-7)


def tire(f):
    # An empty tire with an open centre, side walls, bead and tread.
    def point(i,r,y):
        a=tau*i/12
        return f.p(cos(a)*r,y,sin(a)*r)
    profile=[(.358,.039),(.325,0),(.201,0),(.201,.218),(.325,.218),(.358,.179)]
    for i in range(12):
        for j,(a,b) in enumerate(zip(profile,profile[1:]+profile[:1])):
            pts=[point(i,*a),point(i+1,*a),point(i+1,*b),point(i,*b)]
            f.m.quad(pts,'char' if j==5 and i%3==1 else 'rubber')


def works(m):
    # Raised apron in the bare south-east lot. It ends well before the footway.
    anchor=(134.30,.096,-130.07)
    m.group('P56Works',anchor)
    f=Frame(m,anchor,180)
    f.box((0,-.05225,0),(7.42,.1045,3.13),'concrete',True)
    for x in (-2.448,0,2.448):
        f.box((x,.001,0),(.017,.002,3.101),'trim')
    # Intact mesh panel, broken rail and temporary patching planks.
    for x,h in ((-3.305,2.147),(-.775,2.147),(1.44,1.263),(3.157,1.797)):
        f.box((x,.115,-.97),(.376,.23,.599),'stone')
        f.box((x,h/2,-.97),(.071,h,.071),'dirtyMetal')
        f.box((x,h-.081,-.97),(.092,.091,.096),'amber')
    for x in range(11):
        f.box((-3.128+x*.218,1.103,-.977),(.021,1.789,.022),'metal')
    for i in range(8):
        f.box((-2.041,.246+.249*i,-.967),(2.541,.026,.027),'trim')
    for h in (.188,2.043):
        f.box((-2.041,h,-.97),(2.554,.095,.081),'dirtyMetal')
    f.box((-2.041,1.38,-.888),(1.911,.424,.041),'rust')
    m.sign(f.p(-2.041,1.38,-.859),1.88,.39,'WORKS SUSPENDED',f.yaw,'red')
    m.collision(f.p(-2.041,1.059,-.967),(2.589,2.118,.096),f.yaw)
    for y1,y2 in ((.352,1.394),(.758,.514),(1.109,1.225)):
        f.beam((1.309,y1,-.817),(3.269,y2,-.817),.16,.066,'wood')
    m.collision(f.p(2.281,.673,-.886),(1.866,1.346,.218),f.yaw)
    f.beam((-.775,1.89,-.967),(.499,.093,.226),.087,.076,'dirtyMetal')
    cordon(m,f.p(-.757,1.624,-.897),f.p(1.451,1.134,-.888),.393)
    # Broken panels and a loose wheel have fallen inside the temporary fence.
    for j in range(4):
        u=child(f,1.697+.114*j,.085*j,.161,-12+j*6)
        u.box((0,.0425,0),(2.093-j*.153,.085,.231),'dust' if j%2 else 'board')
    tire(child(f,-2.361,0,.036))
    tire(child(f,-2.337,.218,.063))
    tire(child(f,-1.428,0,.747))
    m.collision(f.p(-2.361,.211,.044),(.596,.422,.584),f.yaw)
    cone(child(f,3.069,0,.818,-7))
    cone(child(f,-.749,.00045,.99,22),True)
    for j,(x,z) in enumerate([(-2.971,.943),(-2.594,.826),(-1.171,.076),
                             (.512,1.072),(.823,.963),(1.718,1.167),(2.41,.76)]):
        sheet(f,x,0,z,.174,.235,('letter','notice','news')[j%3],j*27)


def build(m, scene):
    active={e['name'] for e in scene if e.get('ActiveSelf', True)}
    expected={'RS53Quarter Court53','North park tree lawn','RS35Static St033',
              'Outer district streets and canal banks'}
    if not expected <= active:
        raise ValueError(f'Review perimeter slabs before staging {expected-active}')
    for stage in (court, water, supplies, works):
        stage(m)

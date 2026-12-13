"""RedSignal. Repeatable entrance, duty station and egress views of occupied interiors.

Retain the scene's A-D hierarchy and also survey the separate C tower and East Station.
The market poses are based on the current checkout revision.
"""
POSES=[
    ('A_dispatch',[-47.2,1.97,-152.06],[5,190,0]),
    ('A_aid',[-39.1,1.81,-150.85],[4,83,0]),
    ('A_bay',[-43.93,1.84,-141.91],[4,172,0]),
    ('B_register',[-21.32,1.73,-97.04],[12,90,0]),
    ('B_shelves',[-21.43,1.87,-94.5],[9,270,0]),
    ('B_aisle',[-20.68,1.78,-93.02],[8,180,0]),
    ('C_triage',[4.14,1.89,25.75],[5,79,0]),
    ('C_duty',[-9.8,1.89,31.23],[6,181,0]),
    ('C_archive',[-17.02,1.91,35.1],[6,55,0]),
    ('D_landing',[6.31,3.96,33.3],[1,179,0]),
    ('D_stair',[2.5,1.82,28.68],[-6,0,0]),
    ('D_exit',[6.12,8.83,33.19],[0,182,0]),
    ('Tower_desk',[13.33,1.76,80.47],[8,320,0]),
    ('Tower_lift',[14,1.83,82.15],[2,0,0]),
    ('Station_ticket',[153.32,1.8,13],[4,90,0]),
    ('Station_seats',[152,1.86,16.9],[6,180,0]),
    ('A_tools',[-45.4,1.84,-151.25],[8,155,0]),
    ('A_egress',[-46.2,1.82,-151.31],[2,346,0]),
    ('B_receive',[-20.55,1.84,-90.26],[10,38,0]),
    ('B_entry',[-20.8,1.79,-101.9],[5,8,0]),
    ('C_desk',[-3.22,1.87,25.15],[6,292,0]),
    ('C_breaker',[-12.8,1.84,31.54],[0,108,0]),
    ('D_half',[4.24,5.88,27.5],[2,4,0]),
    ('D_skyline',[2.5,3.88,37],[-36,5,0]),
    ('Tower_entry',[14,1.86,76.44],[0,0,0]),
    ('Station_board',[152,1.87,22.80],[-7,180,0])]

from outbreak_props import Frame, cordon
from outbreak_shopfronts import sheet, placard, floor_sheet


def clipboard(f):
    f.box((0,.013,0),(.242,.026,.312),'board')
    floor_sheet(f,0,.029,-.005,0,'letter',.218,.262)
    f.box((0,.035,.125),(.093,.018,.033),'chrome')
    f.tube((-.072,.038,-.041),(.079,.038,-.068),.007,'blue',5)


def dispatch(m):
    m.group('Rescue57',(-43,1,-153))
    clipboard(Frame(m,(-49.593,.835056,-155.767),-8))
    f=Frame(m,(-35.008,0,-151),270)
    placard(f,0,.672,.015,.612,.159,'RESERVE  ONLY','red')
    sheet(f,-.846,1.239,.009,.307,.327,'letter',-.074,True)
    sheet(f,.749,.688,.009,.34,.351,'notice',.11,True)
    # The steel sill above the cabinet is just 279 mm deep.
    kit=Frame(m,(-34.811,1.852,-151.694),270)
    kit.box((0,.157,0),(.515,.314,.224),'dust')
    kit.box((0,.274,0),(.527,.031,.244),'trim')
    for w,h in ((.063,.171),(.171,.063)):
        kit.box((0,.145,.116 if h>.1 else .118),(w,h,.008),'red')
    for side in (-.181,.181):
        kit.box((side,.265,.123),(.045,.092,.022),'metal')
    kit.box((0,.337,0),(.214,.05,.052),'rubber')
    for j,(u,h) in enumerate([(-.25,.153),(.024,.227),(.17,.162),(.81,.291)]):
        x,z=-34.825+.041*(j%2),-151+u
        for lo,hi,r,k in [(0,h,.061,'dirtyWhite'),(.029,h*.67,.062,'dirtyBlue'),
                          (h,h+.023,.043,'dirtyRed')]:
            m.tube((x,1.852+lo,z),(x,1.852+hi,z),r,k,8)


def market(m):
    m.group('Market57',(-21,1,-95))
    f=Frame(m,(-24.705,1.54,-94.63),90)
    for side in (-.512,.512):
        f.tube((side,.023,-.018),(side,-.154,.058),.008,'char',5)
    placard(f,0,-.246,.057,1.335,.235,'LIMIT  1  PER  FAMILY','gold')
    # Goods abandoned on the checkout belt. Leave the scanner unobstructed.
    f=Frame(m,(-18.162,1.19827,-96.238),271)
    f.box((0,.138,0),(.343,.276,.286),'board')
    f.box((0,.281,0),(.33,.012,.272),'char')
    for s in (-1,1):
        f.box((s*.166,.305,0),(.011,.081,.284),'wood')
        f.beam((0,.285,s*.139),(0,.353,s*.212),.011,.34,'board',(1,0,0))
    for j,(u,k) in enumerate([(-.10,'dirtyGreen'),(.012,'dirtyRed'),(.095,'dirtyGold')]):
        f.tube((u,.285,0),(u,.36+.033*(j%2),0),.039,k,7)
        f.tube((u,.36+.033*(j%2),0),(u,.373+.033*(j%2),0),.036,'metal',7)
    sheet(f,0,.145,.146,.205,.136,'letter')
    f.tube((.338,.057,-.08),(.392,.057,.082),.057,'dirtyRed',8)
    f.tube((.392,.057,.082),(.396,.057,.094),.055,'chrome',8)
    floor_sheet(f,.486,.004,-.112,34,'ticket',.152,.088)


def intake(m):
    m.group('Intake57',(8,1,27))
    f=Frame(m,(6.58,1.3375,27.473),180)
    for y in (0,.147):
        f.box((0,y+.013,0),(.617,.026,.272),'dirtyMetal')
        for s in (-1,1):
            f.box((s*.301,y+.085,0),(.016,.124,.27),'trim')
        f.box((0,y+.083,-.128),(.589,.119,.015),'trim')
        f.box((0,y+.048,0),(.537,.044,.229),'dust')
        for s in (-1,1):
            floor_sheet(f,.126*s,y+.073,0,7*s,'letter',.205,.209)
    clipboard(Frame(m,(7.157,1.3375,27.566),168))
    # Stamp, ink pad and top grip.
    f.box((-.891,.018,0),(.157,.036,.123),'red')
    f.box((-.891,.039,0),(.142,.009,.106),'black')
    f.tube((-.891,.043,0),(-.891,.073,0),.046,'rubber',8)
    f.tube((-.891,.073,0),(-.891,.153,0),.024,'wood',7)
    f.tube((-.891,.153,0),(-.891,.179,0),.038,'wood',7)
    f=Frame(m,(9.68,2.14,27.6505),180)
    sheet(f,.104,.017,.038,.501,.641,'notice',-.122,True)
    placard(f,0,-.537,.048,1.52,.247,'INTAKE  PAUSED','red')


def duty(m):
    m.group('Duty57',(-12,2,34))
    f=Frame(m,(-9.45,2.03,28.272))
    sheet(f,0,0,.009,.796,.445,'char')
    for j in range(13):
        sheet(f,.039*(j%3-1),.157-.026*j,.012,.53+.047*(j%4),.005,
              'dirtyGreen' if j%3 else 'trim')
    m.sign(f.p(0,.021,.017),.614,.115,'02  SIGNAL LOST',0,'black')
    # Open archive tray supported on the lower cabinet face.
    f=Frame(m,(-13.25,1.091,39.9715),180)
    f.box((0,0,.217),(.589,.023,.434),'trim')
    for s in (-1,1):
        f.box((s*.286,.088,.222),(.017,.178,.426),'dirtyMetal')
    f.box((0,.089,.431),(.601,.199,.031),'dirtyGreen')
    f.box((0,.089,.458),(.196,.062,.024),'char')
    f.box((0,.123,.479),(.195,.014,.053),'chrome')
    for j,k in enumerate(('board','dirtyBlue','dust','board','dirtyGold','dust','board')):
        d=.087+j*.047
        h=.253+.035*(j*5%3)
        f.box((.039*(j%2)-.022,h/2+.011,d),(.443,h,.042),k)
        f.box((-.169+.087*(j%5),h+.025,d),(.081,.037,.029),'ivory')
    sheet(f,0,.136,.393,.313,.21,'letter')
    for x,h,k,s in [(-16.385,1.49,'letter',.03),(-15.657,1.52,'letter',-.135),
                    (-12.528,2.37,'notice',.085),(-9.499,1.27,'news',-.176)]:
        sheet(Frame(m,(x,h,39.9715),180),0,0,.009,.307,.398,k,s,True)


def egress(m):
    m.group('Egress57',(4.4,4.3,33))
    for j in range(3):
        z,y,yaw=(29,4.2,0) if j==1 else (36.8,2.2+j*2,180)
        f=Frame(m,(4.4,y,z),yaw)
        if j==0:
            sheet(f,0,.576,.04,.407,.536,'notice',.071,True)
        else:
            placard(f,0,.563,.042,.748,.218,'ROOF  /  EVAC','green')
    # Mud carried upstairs fades after each landing. Each heel/toe stays on a single tread.
    for j in range(4):
        x,z,d=(2.5,29.39,1) if j%2==0 else (6.3,36.41,-1)
        for i in range(10-j*2):
            if i==5:continue
            s=1 if i%2==0 else -1
            f=Frame(m,(x+(.522+.116*s+.038*(i%3)+.018*i)*d,.411+2*j+.2*i,z+d*(.78*i+.052*s)),
                    (0 if d==1 else 180)+s*8-i%7)
            for k in range(6):
                if (k+i*3+j)%8==0:continue
                w=(.081,.074,.062,.104,.096,.074)[k]*(1-j*.104)
                floor_sheet(f,.006*(k%3),0,(-.101,-.066,-.009,.025,.057,.086)[k],s*5,
                            'chip' if j>=2 else 'scorched',w,.026)


def tower(m):
    m.group('Park57',(11,1,86))
    f=Frame(m,(11.64,0,88.843),180)
    for a,b,o in [(1.253,.783,.097),(.671,1.375,.109)]:
        cordon(m,f.p(-1.234,a,o),f.p(1.234,b,o),.116)
        for x,y in [(-1.234,a),(1.234,b)]:
            f.box((x,y+.033,.098),(.072,.104,.029),'dirtyGold')
    # The right-hand lift stays intact and the directory remains readable.
    placard(f,0,1.843,.047,1.396,.296,'LIFT  OFFLINE','red')
    sheet(f,.614,2.186,.018,.267,.324,'letter',.154,True)
    f=Frame(m,(11.081,1.267,83.59),180)
    floor_sheet(f,0,.005,0,-13,'news',.382,.441)
    floor_sheet(f,.186,.009,.09,21,'ticket',.153,.082)
    # Last visitor credential with its loose lanyard.
    f=Frame(m,(10.455,1.267,83.155),-5)
    f.box((0,.005,0),(.139,.01,.091),'blue')
    floor_sheet(f,0,.012,0,0,'ticket',.13,.083)
    for j in (-1,1):
        f.tube((.069,.006,0),(.234,.006,j*.058),.006,'red',5)
        f.tube((.234,.006,j*.058),(.375,.006,.013),.006,'red',5)


def station(m):
    m.group('East57',(154,1,13))
    f=Frame(m,(157.601,0,11.4),270)
    sheet(f,-.828,2.04,.014,1.209,.698,'cracks')
    sheet(f,2.56,2.024,.019,.499,.616,'notice',.051,True)
    floor_sheet(f,0,1.289,.106,11,'ticket',.175,.087)
    floor_sheet(f,-.139,1.292,.135,-12,'ticket',.175,.087)
    # Hardshell valise rests on the seat pad, below the ticket display.
    f=Frame(m,(150.433,.767,14.872),96)
    f.box((0,.264,0),(.477,.528,.28),'dirtyRed')
    for s in (-1,1):
        f.box((s*.172,.263,0),(.033,.529,.294),'rubber')
        f.box((s*.174,.408,.148),(.048,.069,.023),'chrome')
        f.box((s*.097,.564,0),(.027,.087,.047),'dark')
        for h in (.054,.477):
            f.box((s*.224,h,.129),(.046,.093,.056),'metal')
    f.box((0,.606,0),(.206,.038,.047),'rubber')
    sheet(f,.05,.349,.146,.177,.089,'ticket',-.241,True)
    floor_sheet(f,.767,.006,.013,-16,'news',.33,.385)
    floor_sheet(Frame(m,(153.562,.772,13.969)),0,0,0,-14,'letter',.256,.322)


def build(m,scene):
    """Decorate surveyed locations only. Every detail is merged by room, no physics."""
    index={e['name']:e for e in scene}
    for name in ('Rescue','Market','Tower','Station','Lobby','Duty','Records','Stair'):
        base=index['RS42Inside '+name+'Fit']
        assert base['visible'] and base['ActiveSelf'],name
    before=set(m.groups)
    for fn in (dispatch,market,intake,duty,egress,tower,station):
        fn(m)
    added=set(m.groups)-before
    assert len(added)==7 and sum(len(f)-2 for k in added for f,key,n in m.faces[k])<=6500
    return m

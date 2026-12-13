"""Meridian C, failed first extraction and external stair route to the park."""
from geometry import orient, xyz
import numpy as np
import math, random


def views():
    return [
        ('exitPlan',[-10.6,29.7,34.8],[89.995,0,0]),
        ('exitArrival',[5.84,9.85,26.52],[6,270,0]),
        ('exitRefusal',[-10.19,10.02,32.74],[5,313,0]),
        ('exitCorner',[-16.79,9.98,33.14],[11,351,0]),
        ('exitMed',[-18.86,9.86,29.54],[18,327,0]),
        ('exitDoor',[-18.22,9.85,36.2],[1,357,0]),
        ('exitBridge',[-18.54,9.86,40.42],[13,0,0]),
        ('exitFall',[-18.52,9.84,42.55],[17,90,0]),
        ('exitSwitch',[-8.01,7.86,42.77],[20,327,0]),
        ('exitLower',[-12.34,2.91,44.57],[13,264,0]),
        ('exitBack',[-23.52,2.58,48.17],[-12,114,0]),
        ('exitStreet',[-20.21,1.82,44.50],[6,31,0]),
        ('exitFace',[-15.46,2.22,48.36],[-11,186,0])]


def walks():
    return [[(6.25,8.2,27.85),(6.25,8.2,26.49),(-2.10,8.20,26.49),
             (-3.26,8.354,26.49),(-10.30,8.354,31.60),
             (-16.86,8.354,36.69),(-18.074,8.20,37.52),
             (-18.10,8.20,39.89),(-18.51,8.20,40.87),(-18.51,8.20,42.519),
             (-17.80,8.20,42.519),(-9.40,6.20,42.519),(-8.39,6.20,42.519),
             (-8.39,6.20,44.64),(-9.40,6.20,44.64),(-17.80,4.20,44.64),
             (-18.82,4.20,44.64),(-18.82,4.20,42.519),(-17.80,4.20,42.519),
             (-9.40,2.20,42.519),(-8.39,2.20,42.519),(-8.39,2.20,44.64),
             (-9.40,2.20,44.64),(-17.80,.367,44.64),(-18.02,.209,44.64),
             (-19.13,.209,44.64),(-20.4,.15,44.64),(-20.4,.15,45.4),
             (-20.4,.179,46.65),(-19.75,.179,47.2),(-17,.179,47.2)]]


def changes(scene):
    old=next(e for e in scene if e['id']=='NcmvuEG8')
    assert old['name']=='Maintenance sign' and old['propsData.TextKey']=='SERVICE'
    return {old['id']:dict(ActiveSelf=False)}


def build(m,scene):
    by={e['id']:e for e in scene}
    for i,expected in [('gldRY1rP',(-10.3,8.228,31.6)),('e6MDXfGl',(-10.3,8.2,31.6)),
                       ('MCBu0uMr',(-13.6,4.6,43.5)),('b41BbvBe',(-15,-.025,43.485))]:
        assert by[i]['ActiveSelf'] and np.allclose(xyz(by[i]),expected,atol=.001)
    b,t,collide=m.box,m.tube,m.collision
    rng=random.Random(59103)
    def paint(x,y,z,w,d,ink,angle=0):
        r=orient(angle)
        m.quad([np.array([x,y,z])+r@[w*u,0,d*v] for u,v in ((-.5,-.5),(-.5,.5),(.5,.5),(.5,-.5))],ink,(0,1,0))
    def chevron(x,y,z,angle,size=.7,ink='yellow'):
        for s in (-1,1):
            m.quad([np.array([x,y,z])+orient(angle)@[s*u*size,0,v*size]
                    for u,v in ((0,.29),(.47,-.11),(.47,-.29),(0,.11))],ink,(0,1,0))
    def tag(x,y,z,yaw,w,h,text,style):
        r=orient(yaw)
        def local(a,k,d):return np.array((x,y,z))+r@[a,k,d]
        b((x,y,z),(w+.07,h+.076,.091),'dark',yaw)
        m.sign(local(0,0,.047),w,h,text,yaw,style)
        b(local(0,h*.5+.048,.024),(w+.15,.029,.166),'chrome',yaw)
        b(local(0,h*.5+.023,.088),(w*.67,.025,.022),'lamp',yaw)
        for s in (-1,1):
            b(local(s*(w*.5+.013),0,.049),(.019,h*.71,.011),'chrome',yaw)
    def papers(x,y,z,count,dx,dz):
        for i in range(count):
            turn=rng.uniform(-170,152)
            o=np.array([x+rng.uniform(-dx,dx),y+.005+.00041*i,z+rng.uniform(-dz,dz)])
            r=orient(turn)
            a=rng.uniform(.066,.107)
            paint(*o,2*a,2.83*a,rng.choice(['ivory','paint','white']),turn)
            for offset,ink,wd,ht in [(.79,'red',1.62,.284),(.26,'trim',1.363,.089),(-.02,'trim',1.363,.085),(-.29,'trim',.879,.085)]:
                paint(*(o+r@[0,.0015,offset*a]),a*wd,a*ht,ink,turn)
    def signcase(x,y,z,angle,ink):
        r=orient(angle)
        def box(a,h,d,w,dy,l,k):
            b(np.array([x,y,z])+r@[a,h,d],(w,dy,l),k,angle)
        box(0,.157,0,.632,.314,.44,ink)
        box(0,.28,0,.658,.058,.459,'metal')
        box(0,.33,0,.647,.043,.454,ink)
        box(0,.355,0,.282,.01,.082,'white')
        box(0,.355,0,.089,.01,.274,'white')
        for side in (-1,1):
            box(side*.199,.264,.235,.075,.117,.024,'chrome')
            box(side*.068,.187,.237,.025,.046,.094,'black')
        box(0,.178,.276,.153,.026,.028,'rubber')
    def signal(x,y,z):
        b((x,y+.035,z),(.24,.07,.229),'black')
        t((x,y+.066,z),(x,y+.127,z),.107,'metal',8)
        t((x,y+.125,z),(x,y+.266,z),.088,'red',8)
        t((x,y+.176,z),(x,y+.203,z),.091,'amber',8)
        t((x,y+.264,z),(x,y+.283,z),.097,'dark',8)
    m.group('Escape59Roof',(-13.3,8.2,32.7))
    # Mobile triage point on the west apron, with folding stretcher chassis,
    # head tilt, wheels, retaining straps and a loose folded blanket.
    x,z,y=-20.868,31.98,8.2
    b((x,y+.294,z),(.627,.057,1.586),'trim')
    b((x,y+.867,z),(.817,.087,2.042),'metal')
    b((x,y+.993,z),(.778,.166,1.945),'ivory')
    collide((x,y+.539,z),(.777,1.078,1.992))
    for s in (-1,1):
        for end in (-1,1):
            a=x+s*.313
            u=z+end*.73
            t((a-.05,y+.124,u),(a+.05,y+.124,u),.126,'rubber',9)
            t((a-.061,y+.124,u),(a+.061,y+.124,u),.064,'chrome',7)
            b((a,y+.216,u),(.037,.205,.064),'metal')
            t((a,y+.29,u),(a,y+.856,z-end*.733),.031,'chrome',6)
            b((x+s*.296,y+.839,z+end*1.078),(.087,.084,.237),'rubber')
            t((x+s*.414,y+.89,z+.422*end),(x+s*.414,y+1.22,z+.422*end),.024,'chrome',6)
        t((x+s*.414,y+1.22,z-.445),(x+s*.414,y+1.22,z+.445),.031,'chrome',6)
    b((x,y+1.13,z+.683),(.566,.121,.392),'white',-5)
    b((x,y+1.123,z-.468),(.795,.096,.794),'green')
    for i in range(4):
        b((x+.11,y+1.173+i*.004,z-.44-i*.071),(.562,.019,.076),'trim',-9)
    for d,h in [(-.716,1.181),(.26,1.083)]:
        b((x,y+h,z+d),(.826,.017,.075),'dark')
        b((x+.222,y+h+.015,z+d),(.127,.021,.09),'chrome')
    tag(-21.718,9.867,31.97,90,2.54,.568,'TRIAGE   C-03','navy')
    for a in (-.978,.978):
        b((-21.764,9.146,31.97+a),(.078,1.858,.072),'metal')
        b((-21.762,9.182,31.97+a),(.216,.106,.169),'dark')
    # The unused medical bags, a spilled pack and torn transfer lists.
    signcase(-20.55,y,30.42,23,'red')
    signcase(-20.035,y,30.865,11,'green')
    papers(-19.48,y,31.45,6,.617,.755)
    for i in range(4):
        px,pz=-20.04+i*.26,30.27-i*.081
        t((px,y+.045,pz),(px+.112,y+.045,pz+.053),.044,'ivory',6)
        t((px+.107,y+.045,pz+.05),(px+.146,y+.045,pz+.069),.038,'red',6)
    # Portable command console with an emergency diversion display, bracket
    # feet, louvered vents, folded cable and an amber hazard strip.
    x,z=-20.516,36.187
    for dx in (-.708,.708):
        b((x+dx,8.252,z),(.202,.104,.877),'black')
        b((x+dx,9.172,z),(.084,1.829,.091),'chrome')
        t((x+dx,8.283,z-.344),(x+dx,8.893,z),.034,'trim',5)
        b((x+dx,8.567,z),(.107,.239,.122),'warning')
    b((x,8.701,z),(.978,.577,.344),'trim')
    b((x,8.763,z-.178),(.748,.343,.027),'vents')
    b((x,8.519,z-.181),(.764,.091,.041),'warning')
    tag(x,9.702,z,180,2.098,.895,'PAD CLOSED|DIVERT TO  D','red')
    b((x,9.68,z+.065),(1.642,.647,.063),'vents')
    for side in (-1,1):
        signal(x+side*.788,10.213,z)
    collide((x,9.185,z),(1.99,1.97,.429))
    b((x,10.184,z),(2.088,.081,.255),'metal')
    path=[(x+.46,8.72,z-.081),(x+.547,8.367,z-.282),(x+.59,8.22,z-.82),
          (x-.068,8.22,z-1.284),(x-.69,8.22,z-1.236),(-21.66,8.22,35.29)]
    for a,d in zip(path,path[1:]):t(a,d,.019,'rubber',5)
    # Emergency queue barrier on its side in front of the distressed line.
    def rail(x,z,yaw):
        def slab(a,h,d,w,dy,l,k):
            b(np.array([x,8.2,z])+orient(yaw)@[a,h,d],(w,dy,l),k,yaw)
        for d in (-.844,.844):
            slab(0,.173,d,.087,.346,.443,'rubber')
            slab(.54,.185,d,1.044,.063,.071,'metal')
            slab(.272,.185,d,.17,.076,.083,'red')
        for a,k in ((.472,'ivory'),(.932,'warning')):
            slab(a,.198,0,.189,.064,2.14,k)
            if a<.5:
                for d in (-.892,-.435,.022,.479,.936):
                    slab(a,.235,d,.19,.01,.176,'red')
    rail(-20.557,27.265,-24)
    papers(-19.334,8.2,27.9,4,.677,.55)
    # A boarded queue gate on the far side has torn loose. The fallen section
    # leaves the original H circle and the marked passenger lane unobstructed.
    for x in (-14.65,-11.97,-9.115):
        b((x,8.264,39.973),(.364,.128,.425),'black')
        t((x,8.316,39.973),(x,9.33,39.973),.041,'chrome',7)
        b((x,9.318,39.973),(.165,.125,.155),'amber')
    for z,w,key in ((39.944,.047,'red'),(39.96,.032,'ivory')):
        b((-13.31,9.202,z),(2.676,w,.027),key)
    for x0,x1,h0,h1 in [(-11.96,-11.82,9.213,8.863),(-11.82,-11.645,8.863,8.655),(-11.645,-11.55,8.655,8.214)]:
        pts=[(x0,h0,39.933),(x0,h0+.072,39.933),(x1,h1+.072,39.933),(x1,h1,39.933)]
        for face in (pts,pts[::-1]):m.quad(face,'warning')
    signcase(-12.788,8.2,39.719,-9,'red')
    signcase(-9.797,8.2,39.834,42,'green')
    papers(-11.51,8.354,37.882,6,.571,.443)
    papers(-15.944,8.354,35.496,5,.543,.666)
    # Scuffed prints approach the exit outside the white touchdown circle.
    for j in range(8):
        x=-13.81-j*.45
        z=37.77+.147*(-1)**j
        for dx,w in ((-.065,.133),(.065,.075)):
            paint(x+dx,8.365,z,w,.102,'rubber',6+j%3*6)
    for x,z,angle in [(-15.581,37.151,-75),(-16.689,37.406,-67),(-18.08,38.143,0)]:
        chevron(x,8.366 if x>-17.51 else 8.213,z,angle,.655,'white')

    # A second status display faces the approaching player, wholly off the
    # yellow pedestrian strip. Modular LED bars tie the two warning faces.
    tag(.093,9.617,24.852,90,1.346,.581,'PAD CLOSED|DIVERT TO  D','red')
    for dz in (-.477,.477):
        b((.024,8.801,24.852+dz),(.087,1.203,.082),'dark')
        b((.024,8.254,24.852+dz),(.467,.108,.191),'rubber')
        b((.024,8.797,24.852+dz),(.096,.169,.093),'warning')
        b((.139,9.994,24.852+dz),(.148,.109,.238),'red')
        b((.221,10.002,24.852+dz),(.018,.046,.184),'lamp')
    b((.113,9.956,24.852),(.211,.083,1.409),'metal')
    collide((.062,9.099,24.852),(.194,1.797,1.319))
    signcase(-.936,8.20,24.774,86,'green')
    papers(-.58,8.213,25.451,4,.484,.346)
    papers(-3.76,8.354,26.622,4,.422,.791)
    # Barricade at eye level next to the exit, outside the air corridor.
    tag(-15.172,9.657,40.514,180,2.568,1.105,'PAD CLOSED|DIVERT TO  D','red')
    for dx in (-.857,.857):
        b((-15.172+dx,9.441,40.605),(.091,1.41,.095),'metal')
        b((-15.172+dx,8.875,40.649),(.195,.322,.151),'black')
        b((-15.172+dx,10.266,40.536),(.233,.126,.157),'red')
    # Canopy and strike plate of the real escape opening, and a red repeater
    # visible on approach. Keep the entire existing service door swing clear.
    m.group('Escape59Rail',(-14.2,5.06,42.69))
    tag(-18.223,10.877,38.715,180,2.291,.51,'EXIT   /   PARK','green')
    b((-18.205,10.545,38.742),(2.317,.079,.267),'trim')
    b((-18.205,10.528,38.598),(1.699,.063,.049),'lamp')
    for x in (-19.489,-16.961):
        b((x,9.448,38.794),(.227,2.49,.134),'trim')
        b((x,8.48,38.716),(.226,.56,.059),'warning')
        b((x,9.65,38.718),(.142,1.357,.049),'green')
        for h in (9.13,9.516,9.912,10.298):
            b((x,h,38.685),(.091,.164,.028),'lamp')
    for x in (-17.244,-19.238):
        b((x,10.527,39.837),(.161,.18,2.13),'metal')
    for z in (39.111,40.335):
        b((-18.228,11.044,z),(1.674,.162,.341),'dark')
        b((-18.228,10.948,z),(1.579,.037,.248),'lamp')
    b((-18.492,8.21,40.768),(1.72,.024,.133),'warning')
    b((-18.492,8.21,40.541),(1.719,.023,.149),'grid')
    # Top and lower switchbacks. Put a direction board on the outer guard,
    # leaving the elbow of every landing open to take a full turn.
    for j in range(4):
        x=(-8.396 if j%2==0 else -18.797)
        h=2.2+j*2
        direction=1 if j%2==0 else -1
        outward=x+direction*1.003
        for z in (42.712,44.536):
            b((outward,h+.572,z),(.046,.99,.077),'chrome')
        # Mount numbered return arrows below the handrail, visible on descent.
        panelz=42.562 if direction==1 else 44.489
        tag(outward-.135*direction,h+.682,panelz,270 if direction==1 else 90,1.223,.471,
            f'<   0{j+1}','green')
        for sign in (-1,1):
            b((outward-direction*.066,h+.718,panelz+.439*sign),(.174,.118,.072),'black')
        # Perimeter barriers where earlier rail geometry was visual only.
        collide((outward,h+.537,43.696),(.091,1.077,3.771))
        collide((x,h+.537,45.528),(1.999,1.077,.081))
        if j<3:
            collide((x,h+.537,41.79),(1.999,1.077,.081))
        # Directional landing arrows sit just above the diamond plate.
        chevron(x,h+.016,43.52,0 if direction==1 else 180,.622,'yellow')
        chevron(x,h+.016,44.67 if direction==1 else 42.446,-90*direction,.533,'white')
        b((x,h-.414,43.58),(1.388,.107,.22),'black')
        b((x,h-.481,43.58),(1.249,.031,.145),'lamp')
        b((x,h-.136,45.684),(1.641,.171,.056),'green')
        for dx in (-.677,.677):
            b((x+dx,h-.122,45.723),(.156,.106,.027),'lamp')
        # Small plinths fix the old visual gap between handrails and upper decks.
        side=1 if direction>0 else -1
        for z in (42.136,45.193):
            b((outward-side*.013,h+.095,z),(.143,.19,.162),'metal')
    tag(-18.508,8.956,45.42,180,1.647,.498,'DOWN   >','green')
    # The open steel well previously had no inner guards. Each one runs up at
    # its own pitch, rather than blocking the way past the bottom tread.
    for j in range(4):
        sign=1 if j%2==0 else -1
        inner=43.743 if sign==1 else 43.157
        z=44.64 if sign==1 else 42.477
        h=.2+j*2
        collide((-13.6,h+1.606,inner),(math.hypot(8.4,2),1.035,.065))
        m.groups[m.k]['colliders'][-1]['rotation']['z']=math.degrees(math.atan2(2*sign,8.4))%360
        for k in (2,6,10):
            x=-13.6+sign*(-4.2+.7*(k+.5))
            y=h+(k+1)/6+.016
            chevron(x,y,z,-90*sign,.432,'yellow')
            # Reflective amber covers on the guard stanchions.
            b((x-.35*sign,y+.571,inner+.043*sign),(.094,.123,.026),'amber')
            b((x-.35*sign,y+.6,inner+.061*sign),(.075,.045,.013),'lamp')
    # Physical returns either side of the short bridge to the top deck.
    for x,z,l in [(-19.587,41.788,1.789),(-17.714,41.351,.866)]:
        collide((x,8.721,z),(.071,1.039,l))
    m.group('Escape59Street',(-16.4,1.97,43.77))
    # Bridge the 45 cm asphalt slot at the bottom of the stairs. The grated
    # top is level with the lower landing and rises 3 cm to the sidewalk.
    b((-20.413,.104,45.774),(2.105,.102,.451),'metal')
    collide((-20.413,.103,45.774),(2.101,.104,.457))
    b((-20.413,.158,45.774),(2.022,.014,.348),'grid')
    for x in (-21.32,-20.856,-20.414,-19.968,-19.524):
        b((x,.163,45.776),(.038,.017,.392),'chrome')
    chevron(-20.402,.158,44.58,0,.725,'yellow')
    chevron(-20.397,.183,46.712,48,.643,'yellow')
    chevron(-18.644,.184,47.176,90,.699,'yellow')
    # A sleeve on the apron-side post is readable when turning to the park.
    b((-18.798,1.442,45.461),(.247,.785,.223),'green')
    for h in (1.117,1.761):
        b((-18.798,h,45.461),(.259,.064,.238),'lamp')
    b((-18.801,1.457,45.284),(1.358,.522,.078),'dark')
    tag(-18.801,1.457,45.211,180,1.331,.493,'PARK   >|TOWER   D','green')
    # Bent awning stop on the rear service wall with a framed park route.
    x,z=-21.521,42.068
    for off in (-.735,.735):
        b((x,.897,z+off),(.084,1.694,.082),'metal')
        b((x,.111,z+off),(.454,.122,.274),'black')
        b((x,.742,z+off),(.109,.515,.104),'warning')
    tag(x+.059,1.67,z,90,1.934,.713,'PARK   >|TOWER   D','green')
    collide((x,1.01,z),(.214,1.92,1.65))
    # Fallen hard case and its damp papers underneath the sign.
    signcase(-20.989,.05,42.733,37,'red')
    papers(-20.304,.05,42.721,4,.313,.61)
    # A disrupted drain down the rear parapet. Streaks below the damaged
    # elbow lead to a shallow spill and the abandoned delivery parcel.
    x,z=-14.802,41.344
    for y1,y2 in ((.239,1.679),(2.165,7.981)):
        t((x,y1,z),(x,y2,z),.085,'trim',8)
        for u in (y1+.138,y2-.138):
            b((x,u,z-.123),(.246,.063,.354),'dark')
            t((x,u-.046,z),(x,u+.046,z),.112,'chrome',8)
    t((x,7.965,z),(x,8.006,41.077),.084,'trim',8)
    t((x,2.171,z),(x+.111,1.94,z+.162),.085,'trim',8)
    t((x,.257,z),(x,.145,z+.191),.085,'metal',8)
    b((x,.077,z+.19),(.465,.055,.46),'grid')
    for i in range(4):
        dx=rng.uniform(-.171,.181)
        h=rng.uniform(.494,1.676)
        b((x+dx,.091+.5*h,41.215),(.043+.015*i,h,.016),'trim')
    for j in range(2):
        cx,cz=-14.48+.36*j,41.897+.537*j
        h=.055+.001*j
        for k in range(13):
            def edge(i):
                a=math.tau*i/13
                fact=.89+.102*math.sin(2.25*i)
                return (cx+math.cos(a)*fact*(.864-.31*j),h,cz+math.sin(a)*fact*.515)
            m.quad([(cx,h,cz),edge(k),edge(k+1)],'asphalt',(0,1,0))
    for i in range(3):
        x,z=-12.271+i*.627,42.003+.376*(i%2)
        h=.329+.146*(i%2)
        b((x,.05+h*.5,z),(.536,h,.441),'wood',-9+i*13)
        paint(x,.054+h,z,.077,.448,'ivory',-9+i*13)
        paint(x+.129,.055+h,z,.135,.147,'white',-9+i*13)
    papers(-11.992,.05,43.045,4,.819,.324)
    # Small industrial sconces highlight the four steel levels and the final
    # exit without adding dynamic light sources.
    for x,h in ((-19.69,3.19),(-11.31,4.06),(-17.107,7.764)):
        b((x,h,41.236),(.838,.206,.244),'dark')
        b((x,h-.049,41.371),(.709,.092,.041),'lamp')
        for dx in (-.298,0,.298):
            b((x+dx,h-.048,41.402),(.022,.117,.026),'metal')
    assert len(m.groups['Escape59Rail']['colliders'])<=24

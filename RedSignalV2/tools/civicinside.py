"""Interior finishes aligned to the existing C_Lobby and East Station colliders."""
from math import sin,cos,pi


def _tower(m):
    m.group('TowerFit',(14,2.8,84))
    def b(x,y,z,w,h,d,key):
        m.box((14+x,y,84+z),(w,h,d),key)
    def face(x,y,z,w,h,key):
        m.quad([(14+x+dx*w/2,y+dy*h/2,84+z)
                for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1))],key,(0,0,-1))
    def badge(x,y,z,w,h,label,style='black'):
        m.sign((14+x,y,84+z),w,h,label,yaw=180,style=style)
    # Smoked sidelights with outlined bases, privacy decals and upper air returns.
    for s in (-1,1):
        for h,z,w,k in [(.29,.19,.15,'dark'),(.88,.19,.062,'amber'),
                        (1.21,.055,.05,'ivory'),(1.29,.055,.018,'ivory'),
                        (3.83,.08,.037,'amber'),(4.85,.13,.69,'vents')]:
            b(s*5.198,h,0,z,w,10.44,k)
        for u in (-4.52,-2.77,-.92,.92,2.77,4.52):
            b(s*5.173,2.90,u,.13,4.91,.071,'metal')
            b(s*5.093,2.92,u,.042,4.85,.028,'amber')
        # Three real ribs and matching diffusers on each ceiling shoulder.
        for x in (1.052,1.314,1.576):
            b(x*s,5.285,0,.122,.22,10.48,'wood')
        for z in (-4.75,-2.25,.25,2.75,4.70):
            b(s*3.4,5.355,z,2.97,.093,.218,'dark')
            b(s*3.4,5.297,z,2.78,.030,.131,'lamp')
        b(s*3.61,3.835,-5.19,3.19,.111,.152,'dark')
        b(s*2.029,2.008,-5.126,.175,3.645,.139,'metal')
        b(s*2.035,2.109,-5.037,.043,2.973,.035,'lamp')
        # Fluted pilasters and inset stone ceiling over the bank.
        b(s*4.506,2.777,5.154,1.562,5.155,.224,'wood')
        for j in range(7):
            b(s*(3.886+j*.204),2.773,4.979,.078,5.09,.148,'amber' if j in (0,6) else 'wood')
        b(s*4.504,.381,4.945,1.572,.393,.204,'dark')
        b(s*4.504,2.293,4.898,.219,1.588,.136,'dark')
        b(s*4.504,2.293,4.813,.084,1.414,.042,'lamp')
        # Each leaf gets a stainless kickplate, face seams and door-edge gaskets.
        x=s*2.36
        for dx in (-1,1):
            a=x+dx*.544
            face(a,.369,4.844,1.041,.25,'metal')
            face(a,1.353,4.843,1.012,.037,'amber')
            face(a,2.546,4.842,1.012,.038,'metal')
            face(x+dx*.029,1.448,4.829,.041,2.401,'dark')
            face(x+dx*1.151,1.412,4.763,.035,2.175,'amber')
            b(x+dx*1.235,1.455,4.861,.072,2.535,.209,'dark')
        b(x,2.727,4.859,2.539,.089,.223,'trim')
        b(x,2.702,4.776,2.056,.026,.075,'lamp')
        b(x,3.153,4.981,2.949,.136,.474,'stone')
        b(x,3.339,5.107,1.24,.258,.29,'black')
        # Small inactive down lamp and red stop lamp rather than a working lift.
        for side in (-1,1):
            m.quad([(14+x+side*.379+u*.102,3.34+side*v*.077,88.95)
                    for u,v in ((-1,-1),(1,-1),(0,1))],'metal',(0,0,-1))
        face(x,3.34,4.945,.277,.046,'red')
        b(s*.962,1.383,5.102,.254,.551,.172,'dark')
        for y,k in ((1.467,'amber'),(1.299,'metal')):
            m.tube((14+s*.962,y,88.971),(14+s*.962,y,89.02),.056,k,8)
        b(s*.945,2.254,5.114,.307,.34,.205,'dark')
        badge(s*.945,2.254,4.998,.271,.28,'G')
    # Directory and closure strip stay clear of the existing lift and deck signs.
    b(0,1.859,5.14,1.349,2.625,.216,'wood')
    b(0,1.859,5.013,1.209,2.482,.05,'dark')
    badge(0,2.805,4.971,1.093,.307,'NORTH PARK','gold')
    for i,label in enumerate(('09   DECK','02   OFFICES','G    LOBBY')):
        y=2.286-i*.449
        badge(0,y,4.974,1.091,.29,label)
        face(0,y-.191,4.977,1.056,.014,'chrome')
    face(0,.91,4.975,1.063,.149,'warning')
    for y in (3.503,4.312):
        b(0,y,5.123,5.804,.064,.27,'amber')
    for x in (-3.157,3.157):
        b(x,4.018,5.114,.221,1.26,.13,'wood')
    b(0,4.947,5.049,7.563,.702,.391,'vents')
    b(0,4.564,5.024,7.562,.06,.448,'lamp')
    # Art-deco 'C' medallion repeated in the floor finish by the lifts.
    for r,t,k in ((1.26,.029,'amber'),(1.16,.082,'dark'),(.754,.162,'amber')):
        for j in range(32):
            if r<1 and j in (0,1,2,29,30,31):continue
            m.quad([(14+rr*cos(i*pi/16),.203,85.58+rr*sin(i*pi/16))
                    for rr,i in ((r,j),(r,j+1),(r+t,j+1),(r+t,j))],k,(0,1,0))
    # Interrupted visitor check-in. Service bell, badge printer, ID tickets and log.
    b(-4.232,1.435,-.531,.431,.34,.388,'trim')
    b(-4.232,1.539,-.735,.397,.085,.061,'black')
    b(-4.24,1.508,-.779,.215,.065,.04,'white')
    b(-4.054,1.369,-.74,.054,.043,.042,'green')
    b(-3.55,1.63,-.677,.516,.282,.019,'metal')
    b(-3.55,1.63,-.694,.366,.068,.022,'vents')
    b(-3.55,1.28,-.268,.553,.035,.185,'grid')
    b(-2.387,1.315,-.57,.314,.014,.419,'white')
    b(-2.39,1.325,-.424,.29,.009,.056,'metal')
    for j in range(6):
        b(-2.39,1.326,-.497-j*.044,.253,.006,.008,'trim')
    m.tube((11.469,1.345,83.312),(11.652,1.345,83.561),.012,'blue',6)
    for y,h,r,k in ((1.267,.037,.11,'dark'),(1.302,.071,.084,'amber'),(1.373,.029,.024,'chrome')):
        m.tube((11.143,y,83.211),(11.143,y+h,83.211),r,k,10)
    b(-3.315,.537,-1.078,2.802,.025,.046,'amber')
    b(-3.315,1.173,-1.086,2.886,.029,.054,'lamp')
    for z in (-1.09,-.27,.55,1.37,2.19):
        b(4.557,.971,z,.619,.055,.682,'trim')
        b(4.816,1.187,z,.124,.431,.68,'trim')
    # An abandoned briefcase remains inside the seating footprint.
    b(4.474,1.173,1.987,.265,.361,.486,'wood')
    b(4.474,1.373,1.987,.07,.066,.203,'black')
    for z in (1.829,2.145):
        b(4.474,1.177,z,.278,.367,.034,'metal')
    b(0,3.453,-5.126,3.93,.453,.151,'dark')
    m.sign((14,3.453,78.963),3.731,.401,'EXIT    /    CIVIC PARK',style='green')
    b(0,.21,-4.781,3.692,.022,.846,'grid')
    for z in (-5.21,-4.34):
        b(0,.211,z,3.738,.022,.048,'chrome')


def _station(m):
    m.group('StationFit',(155,2.20,14))
    def b(x,y,z,w,h,d,k):
        m.box((x,y,z),(w,h,d),k)
    def west(x,y,z,w,h,t,style='black'):
        m.sign((x,y,z),w,h,t,yaw=270,style=style)
    # Suspended customer information module, well above the public lane.
    # Clock and door remain in view on the east-west axis.
    for x in (150.26,153.65):
        b(x,3.91,16.42,.075,.627,.075,'dark')
    b(151.95,3.141,16.42,4.463,.974,.168,'black')
    b(151.95,3.581,16.429,4.375,.07,.218,'amber')
    m.sign((151.95,3.325,16.519),4.29,.291,'23:40    CIVIC PARK    01',style='black')
    m.sign((151.95,2.893,16.519),4.204,.394,'LAST TRAIN    /    CANCELED',style='red')
    m.sign((151.95,3.119,16.323),4.209,.455,'WEST EXIT    /    STREET',yaw=180,style='green')
    b(151.95,3.132,16.516,4.301,.017,.017,'metal')
    # Delineate a waiting area with a diagram on the end wall.
    b(152,2.31,2.903,5.11,2.038,.172,'dark')
    b(152,2.184,3.004,4.949,1.595,.041,'panels')
    m.sign((152,3.133,3.01),4.93,.331,'EAST LINE   /   TRANSFERS',style='navy')
    b(152,2.313,3.042,4.347,.077,.027,'green')
    b(152.68,2.289,3.039,.07,1.215,.024,'blue')
    for j in range(7):
        xx=149.935+.687*j
        r=.136 if j==3 else .082
        m.tube((xx,2.313,3.061),(xx,2.313,3.095),r,'red' if j==3 else 'dark',10)
        m.tube((xx,2.313,3.096),(xx,2.313,3.108),r*.58,'white',8)
        if j not in (3,4):
            for k,w in enumerate((.337,.218)):
                b(xx,2.513+k*.066,3.038,w,.028,.021,'dark')
    m.sign((151.996,1.84,3.055),1.273,.273,'EAST STN',style='red')
    # Horizontal manifestation bands and footrails on the west glazing.
    for low,high in ((2.887,18.404),(21.81,25.122)):
        z=(low+high)/2
        for y,w,k in ((.325,.216,'trim'),(1.413,.068,'ivory'),(1.521,.024,'amber'),(2.833,.061,'metal')):
            b(148.802,y,z,.052,w,high-low,k)
    for x in (150.65,151.91):
        b(x,.267,24.608,1.174,.117,.709,'metal')
        b(x-.511,1.382,24.292,.034,1.888,.078,'amber')
        b(x+.511,1.382,24.292,.034,1.888,.078,'amber')
        b(x,1.786,24.174,.734,.486,.033,'dark')
        m.sign((x,1.784,24.145),.665,.205,'OFFLINE',yaw=180,style='red')
        for y in (.981,.913):
            b(x+.266,y,24.286,.253,.034,.046,'chrome')
        b(x-.239,1.362,24.207,.323,.049,.165,'grid')
        b(x,.748,24.229,.636,.051,.163,'metal')
        b(x,2.474,24.543,1.236,.142,.991,'dark')
    # Ticket booth rails, numbered status lamps, voice grilles and counter details.
    b(157.622,3.703,13.03,.913,.109,6.906,'metal')
    b(157.209,3.625,13.03,.071,.042,6.761,'lamp')
    b(157.474,1.109,13.03,.058,.074,6.695,'dark')
    b(157.851,.499,13.03,.09,.064,6.761,'amber')
    for j in range(14):
        b(157.866,.802,9.838+.49*j,.072,.52,.06,'amber')
    for z in (9.762,13.03,16.302):
        b(157.553,2.147,z,.127,1.788,.148,'dark')
        b(157.475,2.17,z,.032,1.668,.075,'metal')
    for k,z in enumerate((11.40,14.66)):
        b(157.53,2.435,z,.072,.055,3.092,'chrome')
        b(157.48,2.716,z,.063,.359,2.988,'vents')
        b(157.479,1.381,z,.102,.062,2.913,'metal')
        b(157.499,1.894,z,.065,.346,.315,'dark')
        b(157.457,1.894,z,.039,.297,.256,'grid')
        b(157.471,1.611,z-.944,.108,.244,.211,'trim')
        b(157.409,1.645,z-.944,.035,.123,.151,'glasslit')
        b(157.385,3.316,z+1.315,.087,.184,.182,'red')
        b(157.719,1.093,z,.235,.107,.773,'metal')
        b(157.49,1.271,z,.137,.026,.529,'black')
        if k==1:
            b(157.507,1.291,z-.046,.169,.009,.181,'ivory')
            b(157.531,1.302,z-.097,.103,.011,.028,'blue')
        else:
            b(157.536,1.279,z+.822,.214,.061,.387,'ivory')
            b(157.594,1.321,z+.81,.052,.03,.355,'red')
        b(157.46,2.13,z+.89,.056,.409,.906,'dark')
        west(157.419,2.13,z+.89,.859,.295,'CLOSED','red')
        b(156.664,.216,z,.06,.012,2.897,'yellow')
        for dz in (-1.411,1.411):
            b(156.811,.216,z+dz,.26,.012,.06,'yellow')
    # Seat dividers, protective pads, platform release cabinets and stop beacons.
    for x,side in ((150.37,-1),(153.62,1)):
        for z in (6.20,10.75,15.30):
            b(x+.373*side,1.012,z,.038,.266,3.167,'trim')
            for dz in (-1.59,0,1.59):
                b(x,.982,z+dz,.523,.057,.078,'dark')
            for j in range(4):
                zz=z-1.2+j*.8
                b(x-.065*side,.741,zz,.539,.052,.716,'blue')
                b(x+.23*side,1.066,zz,.082,.537,.726,'trim')
            b(x-.306*side,.539,z,.056,.09,3.218,'chrome')
    for z in (20.10,6.15):
        b(159.824,1.532,z-2.172,.198,.598,.26,'dark')
        b(159.693,1.664,z-2.172,.068,.101,.12,'red')
        b(159.683,1.388,z-2.172,.076,.158,.175,'grid')
        for d in (-1,1):
            b(159.104,1.267,z+1.79*d,.163,.117,.134,'red')
            b(159.059,.58,z+1.79*d,.106,.07,.137,'amber')
        b(158.713,.214,z,.22,.015,4.179,'warning')
    for x in (151.16,152.282,153.387,156.876,158.031,159.21):
        b(x,4.185,14,.062,.091,22.318,'trim')
    for z in (6.385,13.973,21.544):
        b(154.913,4.187,z,2.078,.11,1.056,'dark')
        b(154.913,4.114,z,1.94,.043,.948,'vents')
    # Fabric strap, buckle and checked baggage tag on the abandoned case.
    b(151.764,.454,10.175,.04,.265,.198,'ivory')
    b(151.739,.464,10.175,.016,.092,.151,'grid')
    for z in (9.99,10.39):
        b(151.761,.48,z,.068,.117,.099,'chrome')


def build(m,scene):
    origins={e['name']:e for e in scene}
    for group,pos in [('C_Lobby',(14,3,84)),('East_Station',(155,2.4,14)),
                      ('East_Platforms',(157,2.1,14)),('East_Waiting',(153,1.8,11))]:
        e=origins['RS35District '+group]
        assert e['ActiveSelf'] and e['visible'] and all(
            abs(e['position'][axis]-v)<.001 and abs(e['rotation'][axis])<.001
            and abs(e['scale'][axis]-1)<.001 for axis,v in zip('xyz',pos)),group
    _tower(m)
    _station(m)

"""Meridian evacuation hall, desk, records annex and two stair landings."""
from geometry import xyz
def build(m,scene):
    assert any(e['name']=='Guard room breaker zone' and xyz(e)==(-4.55,1.15,26.83) for e in scene)
    b=m.box
    def panel(x,y,z,w,h,base,side=-1,style='navy'):
        b((x,y,z),(w+.073,h+.073,.058),'dark')
        m.sign((x,y,z+.036*side),w,h,base,0 if side==1 else 180,style)
    def inset(x,y,z,w,h,material,side):
        m.quad([(x+i*w/2,y+j*h/2,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],material,(0,0,side))
    def light(x,h,z,length=1.64):
        b((x,h,z),(length+.105,.091,.397),'dark')
        b((x,h-.052,z),(length,.031,.31),'lamp')
        for i in (-1,1):b((x+i*length*.45,h-.065,z),(.039,.057,.362),'chrome')
    def book(x,y,z,key):
        b((x,y,z),(.24,.42,.28),key)
        inset(x,y+.05,z-.145,.16,.204,'ivory',-1)
        inset(x,y+.107,z-.149,.11,.024,'dark',-1)
    m.group('LobbyFit',(-4,2.5,26))
    # Suspended ceiling ends at the motor head and aligns with the rear office trim.
    for x,w in ((-18.442,6.655),(9.86,3.84),(.547,.653)):
        b((x,4.707,25.922),(w,.094,3.651),'ceiling')
    # The south stair landing sits at 4.20 m, below the original ceiling.
    # Return the soffit against the slab, leaving its entire walking surface exposed.
    b((4.407,4.707,25.296),(7.066,.094,2.4),'ceiling')
    b((4.407,4.302,26.489),(7.066,.765,.114),'panels')
    b((4.407,3.906,26.494),(7.08,.09,.148),'dark')
    b((4.407,3.83,26.478),(6.86,.043,.115),'lamp')
    for x in (.897,7.881):
        b((x,4.289,27.151),(.12,.823,1.196),'metal')
    for x in (-14.992,.21):
        b((x,4.707,25.923),(.25,.135,3.72),'metal')
    for z,x,w in ((24.17,-5,33.55),(27.664,-10.48,22.59),(27.664,9.90,3.75)):
        b((x,4.614,z),(w,.154,.196),'metal')
        b((x,4.52,z),(w-.05,.058,.078),'lamp')
    for x in (-19.4,-15.2,-11.4,-7.6,-3.8,0,3.8,7.6,11.38):
        short=0<x<8
        b((x,4.642,25.34 if short else 25.949),(.064,.067,2.095 if short else 3.31),'chrome')
        b((x+(.5 if x<10 else -.52),4.63,25.11 if short else 26.893),(.81,.055,.332),'vents')
    for x in (-19.21,1.68,10.76):light(x,4.56,25.896)
    # Outside the clear area at the entrance. Edge mats, brass guide and threshold.
    b((0,.212,24.583),(5.868,.013,1.013),'rubber')
    for j in range(14):
        b((0,.223,24.107+j*.072),(5.847,.007,.013),'trim')
    for x in (-3.117,3.117):
        b((x,.216,24.643),(.068,.008,1.264),'amber')
        b((x,3.686,24.135),(.537,.211,.17),'vents')
    for x in (-6.602,5.27):
        b((x,.211,24.697),(10.217 if x<0 else 2.862,.01,.054),'metal')
    # Intake to the right of the shutter, with a map on the end wall.
    for x,w in ((9.885,3.793),(-2.04,4.376),(-10.56,10.681)):
        b((x,4.156,27.945),(w,.991,.11),'panels')
        b((x,3.703,27.843),(w,.117,.12),'dark')
    b((6.354,3.753,27.919),(3.268,.267,.118),'panels')
    b((6.354,3.708,27.821),(3.268,.099,.114),'dark')
    b((8.284,1.964,27.827),(6.89,3.42,.07),'panels')
    b((8.252,.637,27.757),(6.86,.847,.096),'trim')
    for x in (4.93,6.06,8.7,10.71,11.63):
        b((x,1.972,27.722),(.077,3.458,.067),'metal')
    for y in (.318,1.14,3.223):
        b((8.243,y,27.71),(6.875,.068,.058),'chrome')
    panel(7.28,2.028,27.652,2.191,1.23,'@register')
    panel(7.282,2.925,27.663,2.541,.316,'REGISTRATION   /   B',style='green')
    b((7.27,1.284,27.55),(2.773,.107,.44),'wood')
    for x in (6.136,8.374):
        b((x,1.148,27.581),(.083,.34,.192),'metal')
    for j in range(4):
        b((7.85+j*.032,1.356+j*.014,27.584),(.317,.013,.198),'ivory',j*8)
    b((9.68,2.14,27.687),(1.74,1.643,.073),'wood')
    for j in range(3):
        for k in range(2):
            x=9.19+j*.493
            m.sign((x,1.809+.673*k,27.643),.412,.524,'@paper',180)
            b((x,2.062+.673*k,27.631),(.11,.045,.021),'red')
    # Lobby wall is at X 11.81. Nothing projects into the bench.
    b((11.752,2.409,25.98),(.097,4.409,3.765),'panels')
    b((11.67,.751,25.945),(.084,1.032,3.716),'trim')
    b((11.65,2.35,25.928),(.136,1.787,3.292),'dark')
    m.sign((11.573,2.349,25.928),3.148,1.65,'@map',270)
    m.sign((11.623,3.613,25.9),2.35,.397,'WAITING   AREA',270,'green')
    # Bring the previously unsupported counter into the fascia.
    for x in (-11.64,-10.216,-8.741,-7.27,-5.317):
        b((x,.841,25.857),(.13,1.267,.1),'metal')
        b((x,1.303,25.791),(.13,.166,.167),'trim')
    for y in (.35,1.321,3.116):b((-8.5,y,25.923),(6.608,.119,.12),'dark')
    for x in (-11.52,-5.48):
        b((x,3.729,26.008),(.116,1.842,.112),'metal')
    panel(-8.488,3.453,25.905,5.925,.452,'CHECK-IN    /    NIGHT DESK',style='green')
    for x in (-11.237,-10.737,-10.23,-6.562,-6.074,-5.592):
        b((x,.829,25.883),(.344,.566,.035),'wood')
    # Keep the switch live and visually distinct. Emergency faceplate, conduit and striker.
    for x in (-4.916,-4.184):
        b((x,1.59,27.554),(.049,1.132,.103),'metal')
        for y in (1.083,2.074):
            b((x,y,27.483),(.025,.04,.058),'chrome')
    for y in (1.06,2.126):
        b((-4.55,y,27.548),(.789,.047,.092),'metal')
    b((-4.55,2.816,27.64),(1.773,.103,.361),'dark')
    b((-4.55,2.747,27.553),(1.561,.034,.163),'lamp')
    panel(-4.55,.827,27.591,.812,.215,'B   /   04',style='black')
    # Wall behind the transfer shutters and the existing motor case.
    for x in (.156,4.802):
        b((x,1.947,27.675),(.049,3.47,.21),'chrome')
        for y in (.35,3.268):
            b((x,y,27.54),(.18,.124,.074),'dark')
    for x in (1.23,3.77):
        b((x,3.83,27.419),(.94,.26,.065),'vents')
    # Office monitor bank, wall panels and rear archive partition.
    m.group('DutyFit',(-10,2.06,30.5))
    b((-10.99,3.794,30.497),(12.93,.156,4.784),'ceiling')
    for z in (28.184,30.546,32.797):
        b((-10.99,3.671,z),(12.893,.107,.087),'metal')
    for x in (-16.52,-13.219,-9.822,-6.385):
        light(x,3.614,30.125)
        b((x,3.668,32.131),(1.52,.103,.55),'vents')
    for x in (-16.87,-13.393,-11.338,-7.626,-5.446):
        b((x,2.009,28.184),(.082,3.432,.089),'metal')
    for x,w in [(-7.809,7.018),(-13.496,3.942)]:
        b((x,.617,28.174),(w,.797,.085),'trim')
        b((x,1.042,28.219),(w,.067,.092),'chrome')
    for i,x in enumerate((-10.51,-9.45,-8.39)):
        m.sign((x,2.03,28.272),.813,.46,'@ch'+str(i+1))
        b((x+.352,1.754,28.255),(.048,.017,.029),'green')
        b((x,1.64,28.229),(.103,.154,.073),'metal')
    panel(-9.45,2.677,28.199,3.45,.344,'SECURITY    /    CAMERAS    01 - 03',1,'black')
    b((-9.45,2.996,28.203),(3.642,.094,.344),'trim')
    b((-9.45,2.934,28.29),(3.381,.036,.135),'lamp')
    panel(-6.48,1.988,28.239,1.614,.43,'OPERATIONS',1,'green')
    for z in (28.23,32.567):
        b((-17.292,1.938,z),(.062,3.405,.116),'metal')
    # Night shift key return, mounted on the west wall beside the supply shelf.
    b((-17.325,.62,30.48),(.075,.824,4.694),'trim')
    b((-17.266,1.077,30.48),(.061,.065,4.694),'metal')
    b((-17.3,2.02,29.681),(.128,1.387,1.924),'metal')
    b((-17.224,2.02,29.681),(.055,1.278,1.818),'dark')
    for j in range(3):
        for k in range(7):
            y=2.439-.39*j
            z=28.935+k*.249
            b((-17.17,y,z),(.067,.029,.055),'chrome')
            b((-17.19,y+.089,z),(.019,.047,.154),'ivory')
            if (k+j*3)%4!=1:
                b((-17.145,y-.117,z),(.021,.209,.041),'chrome')
                b((-17.122,y-.091,z),(.021,.116,.108),('amber','red','green')[j])
    b((-17.284,2.82,29.681),(.138,.108,1.973),'dark')
    b((-17.241,2.753,29.681),(.082,.036,1.823),'lamp')
    b((-17.309,3.324,30.509),(.105,.318,3.575),'vents')
    for y,col in ((.357,'dark'),(1.112,'trim'),(3.19,'metal')):
        b((-11.023,y,32.821),(12.754,.139,.084),col)
    for x in (-16.042,-12.784,-10.223,-7.92,-5.312):
        b((x,1.915,32.826),(.065,3.486,.089),'metal')
    panel(-9.037,2.052,32.748,2.10,1.37,'@map')
    panel(-9.037,2.942,32.753,2.16,.236,'EVACUATION   ROUTES',style='green')
    b((-6.577,2.067,32.725),(1.847,1.51,.16),'wood')
    for k in range(4):
        for j in range(3):
            x=-7.183+.408*k;y=1.659+.405*j
            m.sign((x,y,32.634),.287,.354,'@paper',180)
            b((x,y+.143,32.607),(.063,.04,.018),'red')
    panel(-11.468,2.149,32.632,2.035,.432,'SHIFT    /    23 00',style='black')
    b((-11.465,1.55,32.592),(1.966,.115,.42),'wood')
    for j in range(7):
        book(-12.3+j*.268,1.815,32.614,['blue','trim','red','green'][j%4])
    # Storage beyond the back partition. Closed metal files, open tray bays
    # and document trolleys sit on the perimeter with individual simple boxes.
    m.group('RecordsFit',(-13,2.4,36.9))
    b((-13.23,4.068,36.89),(17.068,.136,7.59),'ceiling')
    for x in (-20.2,-16.5,-12.85,-9.284,-5.834):
        b((x,3.964,36.592),(.154,.114,6.976),'metal')
        for z in (34.985,38.614):light(x,3.843,z,1.829)
    for x in (-19.823,-16.72,-13.614,-10.489,-7.33):
        b((x,1.76,40.35),(2.98,3.126,.582),'trim')
        m.collision((x,1.76,40.35),(2.98,3.126,.582))
        for j in range(4):
            xx=x-1.092+.728*j
            for t in range(2):
                h=1.01+1.476*t
                b((xx,h,40.01),(.686,1.421,.077),'panels')
                b((xx+.211,h+.121,39.947),(.046,.242,.089),'dark')
                inset(xx,h+.462,39.967,.248,.136,'ivory',-1)
                inset(xx,h+.454,39.961,.151,.028,'trim',-1)
        b((x,3.386,40.243),(3.036,.154,.809),'metal')
    panel(-13.57,3.637,40.162,5.472,.332,'MERIDIAN    /    RECORDS',style='navy')
    for x in (-17.85,-14.55,-11.25,-7.95):
        b((x,1.718,33.483),(3.14,3.038,.606),'dark')
        m.collision((x,1.718,33.578),(3.14,3.038,.796))
        for l in range(5):
            y=.308+l*.596
            b((x,y,33.693),(3.09,.063,.495),'wood')
            for j in range(4):
                if (j*7+l*3+int(-x))%6==0:continue
                xx=x-1.145+.755*j
                b((xx,y+.276,33.845),(.657,.475,.227),('stone','trim','wood','concrete')[(l+j)%4])
                inset(xx,y+.294,33.967,.268,.143,'ivory',1)
                inset(xx,y+.285,33.973,.206,.036,'dark',1)
        m.sign((x,3.365,33.641),2.96,.249,'FILE    /    '+str(round(-x)),style='black')
        b((x,3.365,33.598),(3.171,.311,.065),'metal')
    for j in range(3):
        x=-21.36;z=35.126+j*1.649
        b((x,1.78,z),(.719,3.14,1.512),'metal')
        b((x+.375,1.857,z),(.067,2.846,1.37),'dark')
        for y in (.752,2.356):
            b((x+.434,y,z),(.06,.753,1.221),'vents')
        m.sign((x+.422,1.557,z),1.121,.316,'STORE   0'+str(j+1),90,'gold')
    m.collision((-21.36,1.78,36.775),(.86,3.14,4.88))
    b((-13.414,.212,37.015),(15.177,.009,.062),'amber')
    b((-5.962,.21,36.303),(.066,.009,1.476),'amber')
    # Stair core D. Add wayfinding above head level and an emergency luminaire.
    m.group('StairFit',(4.4,6.8,33.0))
    panel(6.186,10.993,28.744,3.586,.358,'ROOF   /   HELIPAD',1,'green')
    panel(4.418,6.913,26.657,1.524,.433,'02    /    B',1,'navy')
    panel(4.435,9.367,39.013,1.539,.446,'03    /    B',-1,'navy')
    for x in (3.84,5.011):
        b((x,6.913,26.577),(.083,.209,.122),'metal')
        b((x,9.367,39.132),(.083,.209,.203),'metal')
    for x in (4.853,7.544):
        b((x,10.99,28.62),(.079,.214,.22),'metal')
    for x in (1.113,7.685):
        b((x,7.721,26.606),(.416,.141,.177),'dark')
        b((x,7.71,26.721),(.319,.1,.058),'lamp')
        b((x,10.171,39.043),(.146,1.682,.127),'trim')
    for z in (30.204,32.597,35.305,37.607):
        for x in (.932,7.878):
            b((x,9.801,z),(.111,2.89,.081),'metal')
            b((x,8.497,z),(.156,.539,.13),'trim')
            b((x,9.986,z),(.107,.416,.187),'lamp')
    b((4.478,7.717,26.693),(6.731,.059,.11),'chrome')

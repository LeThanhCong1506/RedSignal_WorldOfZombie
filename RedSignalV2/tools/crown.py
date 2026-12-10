"""Park tower C. Units in metres. Local south is the approach from the park.

The existing plinth, shaft, piers, service galleries and red rooftop lantern
are adjusted in place. The tower is independent of the mission in building B.
"""
from math import cos, sin, pi, degrees, atan2, hypot

X, Z = 14., 84.
# Southwest perimeter, clear of both the apron and the B landing sightline.
MX, MZ = 4.80,80.40
PLINTH, DECK = .18, 33.50
SIDES = 16
R_IN, R_OUT = 6.15, 11.40
STEP = 2*pi/SIDES


def _xyz(x,y,z):
    return dict(x=x, y=y, z=z)


def changes(a):
    """Apply against the MCP snapshot, never a generated ID in a different scene."""
    edit = {}
    matches = {
        'z7FZzbXI': ('Rescue tower plinth', .09, (16,.18,16)),
        'PU4lI2v7': ('Tower service shaft', 18.825, (10.8,26.15,10.8)),
        'JZWF6kEj': ('Crown lantern',35.10,(1.56,3.20,1.56)),
        'zrNizh87': ('Tower crown canopy',36.79,(2.55,.22,2.55)),
        'Sgsm5gXc': ('Tower antenna',39.37,(.16,5.00,.16)),
    }
    for item in a:
        name, key, p = item.get('name',''), item['id'], item.get('position',{})
        if item.get('parentId') not in ('ZzmFfpqY','J0qgkTm0'):
            continue
        if key in matches:
            expected,y,size = matches[key]
            if name != expected or p.get('x') != X or p.get('z') != Z:
                raise ValueError(f'Unexpected tower element: {key} {name}')
            pos = _xyz(MX,y,MZ) if y>DECK else _xyz(X,y,Z)
            edit[key] = dict(position=pos,scale=_xyz(*size))
        elif name.startswith('Tower pilaster'):
            edit[key] = dict(position={**p,'y':15.54},scale=_xyz(.85,30.74,.85))
        elif name.startswith('Tower crown gallery'):
            # Structural supports below, not inside, the playable annulus.
            angle = atan2(p['z']-Z,p['x']-X)
            edit[key] = dict(position=_xyz(X+6.12*cos(angle),31.78,Z+6.12*sin(angle)),
                             scale=_xyz(3.00,.86,2.65))
        elif name.startswith('Tower slit window'):
            if item.get('scripts'):
                raise ValueError('Unexpected script on '+key)
            edit[key] = dict(ActiveSelf=False)
    if len(edit) != 36 or not set(matches) <= edit.keys():
        raise ValueError('Check tower hierarchy against the current MCP scene')
    return edit


def _at(x,y,z):
    return X+x,y,Z+z


def _lobby(m):
    m.group('C_Lobby', _at(0,3,0))

    def b(x,y,z,w,h,d,mat,solid=False):
        m.box(_at(x,y,z),(w,h,d),mat)
        if solid:
            m.collision(_at(x,y,z),(w,h,d))

    def sign(x,y,z,w,h,label,style='navy'):
        m.sign(_at(x,y,z),w,h,label,yaw=180,style=style)

    # At-grade arcade. The original plinth top was 2.2 m above ground. The
    # accessible route now has a .11 m lip and a ramp to the park promenade.
    b(0,5.58,0,11.40,.36,11.40,'ceiling')
    b(0,.186,0,11,.012,11,'tile')
    b(0,.188,-6.76,4.0,.016,2.43,'floor')
    m.quad([_at(x,y,z) for x,y,z in [(-1.76,.074,-9.55),(1.76,.074,-9.55),
           (1.76,.198,-7.96),(-1.76,.198,-7.96)]], 'stone', out=(0,1,0))
    # Collision boxes only support yaw. Follow the short ramp to within 16 mm.
    for k in range(4):
        q=(k+.5)/4
        m.collision(_at(0,.074+.124*q-.04,-9.55+1.59*q),(3.52,.08,1.59/4))
    # Two shallow stair treads at the sides of the central ramp.
    for s in (-1,1):
        b(s*3.93,.098,-8.24,4.30,.066,.48,'stone',True)
        b(s*3.93,.134,-8.025,4.30,.092,.05,'metal')
    b(0,2.82,5.39,10.88,5.28,.24,'panels',True)
    for s in (-1,1):
        b(s*5.39,2.82,0,.24,5.28,10.70,'glass',True)
        b(s*5.39,.525,0,.32,.67,10.45,'stone')
        b(s*5.39,3.94,0,.34,.12,10.45,'chrome')
        for z in (-3.7,-1.85,0,1.85,3.7):
            b(s*5.39,2.86,z,.35,5.05,.085,'chrome')
        # Two fixed sidelights leave a 4 m opening aligned with the park.
        b(s*3.60,2.82,-5.39,3.2,5.28,.23,'glass',True)
        b(s*2.035,2.03,-5.4,.14,3.7,.42,'metal')
        b(s*3.60,1.14,-5.39,3.20,.06,.28,'ivory')
        b(s*3.60,.35,-5.39,3.20,.32,.29,'chrome')
        b(s*3.60,2.12,-5.4,.09,3.88,.37,'metal')
        # Keep canopy supports entirely over the podium, clear of lamp at
        # (-2.45,-9) and both paths around the building.
        b(s*3.64,2.1,-7.34,.22,3.84,.25,'metal',True)
        b(s*3.64,.385,-7.34,.31,.41,.34,'chrome')
        b(s*3.64,2.82,-7.49,.048,1.89,.048,'lamp')
        for z in (-4.75,-2.25,.25,2.75,4.70):
            b(s*3.4,5.365,z,2.78,.08,.10,'lamp')
    b(0,4.69,-5.4,4.09,1.48,.29,'glasslit')
    b(0,3.99,-6.6,8.32,.30,2.91,'metal')
    b(0,3.87,-6.64,8.38,.075,2.95,'amber')
    b(0,3.82,-6.63,8.2,.04,2.88,'wood')
    for x in (-2.85,-1.4,0,1.4,2.85):
        b(x,3.789,-6.86,.07,.03,1.68,'lamp')
    b(0,4.20,-8.014,6.45,.81,.18,'dark')
    sign(0,4.2,-8.112,6.28,.69,'NORTH PARK   /   TOWER C','black')
    b(0,5.26,0,1.44,.29,10.15,'wood')
    for s in (-1,1):
        b(s*.62,5.103,0,.044,.04,9.97,'lamp')
        b(s*1.57,.195,-.50,.055,.006,9.78,'amber')
        # Lift doors in their own deep shadow reveal and threshold.
        x=s*2.36
        b(x,1.67,5.10,2.66,2.96,.37,'dark',True)
        for leaf in (-1,1):
            b(x+leaf*.544,1.435,4.897,1.067,2.48,.08,'chrome')
            b(x+leaf*1.16,1.48,4.831,.10,2.57,.12,'metal')
        b(x,.21,4.78,2.28,.032,.24,'grid')
        sign(x,2.90,4.906,1.2,.32,'LIFT 0'+str(1 if s<0 else 2),'black')
        b(x-s*1.35,1.39,5.157,.165,.44,.26,'metal')
        b(x-s*1.35,1.48,5.02,.085,.085,.026,'amber')
    sign(0,3.9,5.25,5.6,.69,'OBSERVATION DECK   /   CLOSED','red')
    # Offset check-in island. No props on the central route to the lifts.
    b(-3.31,.692,-.58,2.78,1,.90,'wood',True)
    b(-3.31,1.226,-.58,2.91,.082,1.01,'stone')
    b(-3.31,.289,-.58,2.80,.18,.94,'metal')
    for n in range(13):
        b(-4.57+.21*n,.789,-1.045,.04,.80,.05,'amber')
    b(-3.55,1.42,-.64,.105,.31,.11,'metal')
    b(-3.55,1.63,-.64,.63,.38,.065,'black')
    b(-2.39,1.288,-.57,.33,.04,.47,'ivory')
    sign(-3.29,.815,-1.078,1.85,.39,'VISITOR DESK','black')
    # Long waiting bench against the east curtain wall.
    b(4.62,.535,.55,.78,.68,4.13,'dark',True)
    b(4.93,1.05,.55,.16,.61,4.13,'wood')
    for i in range(5):
        b(4.54,.88,-1.09+i*.82,.68,.12,.79,'wood')
    for z in (-1.5,.15,2.6):
        b(4.58,1.02,z,.65,.26,.063,'chrome')
    b(-4.40,1.10,3.57,.15,1.82,1.36,'vents',True)
    m.sign(_at(-4.315,1.47,3.57),1.21,.68,'EXIT|SOUTH PLAZA',yaw=90,style='green')


def _shaft(m):
    m.group('C_Facade',_at(0,18,0))
    for side,(nx,nz) in enumerate(((0,-1),(1,0),(0,1),(-1,0))):
        # A continuous set of vertical mullions is shared by eight floors.
        # The window panes are single outward faces against the solid shaft.
        def at(u,y,r):
            return _at(nx*r+nz*u,y,nz*r-nx*u)
        def bar(u,y,r,w,h,d,mat):
            m.box(at(u,y,r),(w,h,d),mat,yaw=90*(2-side))
        def face(l,r,b,t,depth,mat):
            m.quad([at(l,b,depth),at(r,b,depth),at(r,t,depth),at(l,t,depth)],
                   mat,out=(nx,0,nz))
        for j in range(7):
            u=(j-3)*1.736
            major = j in (0,2,4,6)
            bar(u,18.13,5.73,.16 if major else .082,24,.65 if major else .36,'metal')
            if major:
                bar(u,18.13,6.072,.072,24,.046,'chrome')
        for s in (-1,1):
            bar(s*5.59,15.45,6.045,.31,30.52,.08,'chrome')
            bar(s*5.59,16.89,6.097,.08,27.57,.033,'amber')
        for level in range(8):
            base=6.25+level*3
            bar(0,base+2.47,5.62,10.36,.53,.42,'panels')
            bar(0,base+2.15,5.605,10.4,.12,.40,'metal')
            bar(0,base+1.50,5.52,10.32,.064,.144,'chrome')
            for j in range(6):
                u=(j-3)*1.736
                kind='glasslit' if (level*13+j*3+side*7)%17==1 else 'glass'
                if level==7 and j in (0,1,4,5):
                    kind='vents'
                face(u,u+1.736,base-.03,base+2.145,5.485,kind)
        bar(0,30.62,5.70,10.5,.67,.56,'vents')
        for side_y in (6.14,12.14,18.14,24.14,30.14):
            bar(0,side_y,6.12,10.93,.075,.064,'chrome')


def _deck(m):
    m.group('C_Observatory',_at(0,33,0))
    top=DECK
    bottom=top-.54
    def pt(t,r,y):
        return _at(r*sin(t),y,r*cos(t))
    def span(p,q,y,w,h,mat):
        dx,dz=q[0]-p[0],q[2]-p[2]
        m.box(((p[0]+q[0])/2,y,(p[2]+q[2])/2),
              (w,h,hypot(dx,dz)),mat,yaw=degrees(atan2(dx,dz)))
    def band(t,u,r,s,y,mat):
        m.quad([pt(t,r,y),pt(u,r,y),pt(u,s,y),pt(t,s,y)],mat,out=(0,1,0))
    def skirt(t,u,r,a,b,mat,direction=1):
        v=(t+u)*.5
        m.quad([pt(t,r,a),pt(u,r,a),pt(u,r,b),pt(t,r,b)],mat,
               out=(direction*sin(v),0,direction*cos(v)))
    for i in range(SIDES):
        t,u=i*STEP,(i+1)*STEP
        mid=(t+u)*.5
        exterior=i not in (7,8)
        # South sectors end flush with the straight edge of the apron.
        def outer(a,y):
            return pt(a,R_OUT,y) if exterior else _at(R_OUT*sin(a),y,-R_OUT*cos(STEP))
        for y,n,mat in ((top,1,'floor'),(bottom,-1,'metal')):
            m.quad([pt(t,R_IN,y),pt(u,R_IN,y),outer(u,y),outer(t,y)],mat,out=(0,n,0))
        skirt(t,u,R_IN,bottom,top,'warning',-1)
        skirt(t,u,R_IN,31.70,bottom,'vents',-1)
        band(t,u,R_IN,R_IN+.19,top+.008,'amber')
        band(t,u,R_IN+.22,R_IN+.67,top+.006,'grid')
        band(t,u,R_IN+1.15,R_IN+1.225,top+.01,'white')
        span(pt(t,R_IN+.69,top),outer(t,top),top+.007,.041,.013,'metal')
        # Box slices follow the chord. They overlap only below the same top
        # plane, leaving an unobstructed central opening.
        ap=R_IN*cos(STEP/2)
        far=(R_OUT*cos(STEP/2) if exterior else R_OUT*cos(STEP))
        m.collision(pt(mid,(far+ap)/2,top-.20),
                    (2*R_OUT*sin(STEP/2)+.015,.40,far-ap),yaw=degrees(mid))
        m.tube(pt(t,5.55,28.3),outer(t,bottom),.193,'metal',sides=6)
        m.tube(pt(mid,6.05,31.00),outer(u,bottom),.10,'chrome',sides=6)
        if exterior:
            skirt(t,u,R_OUT,bottom,top,'metal')
            skirt(t,u,R_OUT+.014,top-.27,top-.13,'amber' if i%3 else 'lamp')
            band(t,u,R_OUT-.16,R_OUT,top+.01,'warning')
            for level in (.49,1.025):
                span(outer(t,top),outer(u,top),top+level,.068,.08,'metal')
        if i!=8:
            m.box(outer(t,top+.49),(.11,1.05,.11),'chrome')
            m.box(outer(t,top+1.07),(.13,.09,.13),'red')
    # Southern cantilever aligned with the park and B. Full deck width stays
    # available for a continuous loop even when this landing is occupied.
    half=R_OUT*sin(STEP)
    start=R_OUT*cos(STEP)
    centre=-start-4.68
    pad=_at(0,top-.27,centre)
    m.box(pad,(2*half,.54,9.36),'asphalt')
    # Extend under the two transition panels as their end chords project
    # beyond the collision strips on either side of the south axis.
    m.collision(_at(0,top-.27,centre+.45),(2*half,.54,10.26))
    for s in (-1,1):
        x=s*half
        m.box(_at(x,top-.32,centre),(.15,.53,9.38),'metal')
        m.box(_at(x,top+.011,centre),(.09,.018,9.38),'amber')
        for i in range(5):
            m.box(_at(x,top+.05,centre+2*i-4),(.17,.11,.29),'lamp')
        m.tube(_at(s*4.05,25,-5.4),_at(s*4.05,bottom,centre-4.2),.24,'metal')
        # Braces meet the inclined bottom chord at its true elevation.
        for z in (-10.60,-13.4,-16.2):
            y=25+(bottom-25)*((z+5.4)/(centre-4.2+5.4))
            m.tube(_at(s*4.05,bottom,z+1.35),_at(s*4.05,y,z),.139,'chrome')
            m.tube(_at(s*4.05,bottom,z-1.45),_at(s*4.05,y,z),.139,'metal')
            if s==1:
                m.tube(_at(-4.05,y,z),_at(4.05,y,z),.11,'metal')
        m.box(_at(s*.78,top+.012,centre),(.34,.015,2.72),'white')
    m.box(_at(0,top+.011,centre),(1.26,.014,.36),'white')
    for i in range(24):
        def arc(n):
            return _at(3.48*sin(n*pi/12),top,centre+3.48*cos(n*pi/12))
        span(arc(i),arc(i+1),top+.014,.15,.015,'white')
    # The red observation lantern and mast have moved off the central shaft.
    for s in (-1,1):
        for k in (-1,1):
            m.box((MX+s*.83,35.14,MZ+k*.82),(.17,3.31,.17),'metal')
    for y in (33.78,34.72,35.64,36.47):
        m.box((MX,y,MZ),(1.74,.085,1.72),'chrome')
    m.box((MX,37.01,MZ),(1.16,.23,1.16),'vents')
    m.box((MX,41.88,MZ),(.24,.22,.24),'red')


def build(m,a):
    changes(a)  # Assert that the chosen origin and existing supports still fit.
    _lobby(m)
    _shaft(m)
    _deck(m)

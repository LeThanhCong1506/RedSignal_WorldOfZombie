"""Damaged road vehicles. All dimensions are local metres with +Z forward.

Reuse the existing fleet's profile and tire contacts. Rebuild selected panels,
then deform related lamp, trim, pillar and body vertices together. Only the two
solid body boxes from the original fleet are carried over to the scene.
"""
import math
import numpy as np
from geometry import Model, orient, xyz
from ultra_cars import car

PAINT = {'red':'dirtyRed','blue':'dirtyBlue','green':'dirtyGreen',
         'white':'dirtyWhite','ivory':'dirtyWhite','yellow':'dirtyGold',
         'amber':'dirtyGold','metal':'dirtyMetal','dark':'scorched',
         'black':'char','chrome':'dirtyMetal','trim':'dirtyMetal'}


def _door(m, van, s, w, deck, top, paint):
    """Leave the opening dark behind the door and show the interior armrest."""
    length=1.19 if van else .986
    z=1.508 if van else .922
    swing=.634 if van else .68
    along=math.sqrt(length*length-swing*swing)
    origin=np.array([s*(w-.024),0,z])
    gu=np.array([s*swing,0,-along])/length
    gn=np.array([s*along,0,swing])/length
    def p(t,h,d=0.):
        return origin+gu*(length*t)+gn*d+[0,h,0]
    def skin(t0,t1,h0,h1,d,key,side):
        m.quad([p(t0,h0,d),p(t1,h0,d),p(t1,h1,d),p(t0,h1,d)],key,side*gn)
    def face(pts,k,n):
        m.quad([(s*(w+.028),h,v) for v,h in pts],k,n)
    face([(z-length,.259),(z,.259),(z,deck),(z-length,deck)],'char',(s,0,0))
    face([(z-length,.301),(z,.301),(z,.365),(z-length,.365)],'metal',(s,0,0))
    mx=.785 if van else .694
    def opening(t,h):
        frac=(h-deck)/(top-deck)
        return np.array([s*(w-.06+(mx-w+.06)*frac+.027),h,z-t*length])
    m.quad([opening(0,deck),opening(1,deck),opening(1,top-.036),
            opening(.329,top-.036)],'black',(s,0,0))
    skin(.005,1,.265,deck-.018,.044,paint,1)
    skin(.005,1,.265,deck-.018,-.044,'rubber',-1)
    for t,normal in [(1,gu),(.005,-gu)]:
        m.quad([p(t,.265,.044),p(t,.265,-.044),p(t,deck-.018,-.044),
                p(t,deck-.018,.044)],'metal',normal)
    m.quad([p(0,deck,.05),p(1,deck,.05),p(1,deck,-.05),p(0,deck,-.05)],
           'metal',(0,1,0))
    skin(0,1,deck-.079,deck,.05,'trim',1)
    skin(0,1,deck-.079,deck,-.05,'trim',-1)
    skin(.12,.96,.398,deck-.106,-.05,'dark',-1)
    skin(.16,.88,.495,.565,-.066,'metal',-1)
    skin(.65,.859,deck-.202,deck-.159,.052,'chrome',1)
    skin(.003,.993,.29,.376,.052,'black',1)
    # Swept A-pillar, long top weather strip and trailing pillar around missing glass.
    a,b,c,d=p(.008,deck-.04),p(.354,top-.053,-.122),p(.976,top-.053,-.129),p(.985,deck-.04)
    for l,r in ((a,b),(b,c),(c,d)):
        m.tube(l,r,.031,'dark',4)
    for u,v,h in ((.017,.108,.083),(.108,.157,.041),(.71,.825,.058),(.825,.976,.137)):
        tri=[p(u,deck),p(v,deck),p(u+.32*(v-u),deck+h,-.013)]
        m.quad(tri,'glass',gn)
        m.quad(tri,'glass',-gn)


def _lid(m,half,deck,base,edge,side,damage,paint,idx,corner):
    """Fold the hood on a diagonal ridge or lift the boot lid clear of its well."""
    width=half-.068
    v=edge-base
    lift=(side<0 and damage>=2 and idx%3!=2)
    for q in (-1,1):
        m.quad([(q*half,deck,base),(q*width,deck,base),
                (q*width,deck,edge),(q*half,deck,edge)],paint,(0,1,0))
    base_h=deck-.084
    m.box((0,base_h-.063,base+v*.51),(width*2,.125,abs(v)*1.02),'char')
    m.box((0,base_h+.021,base+v*.53),(.88,.052,abs(v)*.666),'vents' if side>0 else 'rubber')
    if lift:
        for x in (-.516,.53):
            m.box((x,base_h+.058,base+v*.52),(.273,.12,abs(v)*.58),'dust' if x>0 else 'dirtyRed')
    up=(0,1,0)
    # Unequal transverse creases. Only the struck corner folds in deeply.
    def cornerpoint(a,t):
        f=(1+a*corner)*.5
        h=(.025+.046*damage)*(1 if t==.53 else .17)*(.23+f)
        if not t:h=0.
        if lift:h=t*abs(v)*.861+.033*f*t
        depth=t*(.5 if lift else 1)
        return (width*a,deck+h,base+v*depth)
    for lo,hi in [(-1,-.26),(-.26,.41),(.41,1)]:
        for u,t in [(0,.53),(.53,1)]:
            a,b,c,d=[cornerpoint(x,y) for x,y in ((lo,u),(hi,u),(hi,t),(lo,t))]
            for tri in ([a,b,d],[d,b,c]):
                m.quad(tri,paint,up)
                m.quad([(x,y-.015,z) for x,y,z in tri],'char',(0,-1,0))
        a,b=cornerpoint(lo,1),cornerpoint(hi,1)
        m.quad([a,b,(b[0],b[1]-.043,b[2]),(a[0],a[1]-.043,a[2])],'rust',(0,0,side))
    if lift:
        for q in (-1,1):
            m.tube((q*.62,base_h,base+v*.58),(q*.62,deck+abs(v)*.82,base+v*.49),.014,'metal',4)


def _lamp(m,corner,nose,belt,side):
    """Exposed reflector and a dangling lamp loom at the crushed corner."""
    cx=corner*.596
    def lens(x,y,z):
        return (cx+x,belt-.116+y,side*(nose+z))
    m.quad([lens(-.14,-.069,.019),lens(.14,-.069,.019),lens(.14,.067,.019),
            lens(.024,.039,.019)],'metal',(0,0,side))
    m.quad([lens(-.14,.071,.024),lens(-.114,-.057,.024),lens(.032,-.031,.024)],
           'glasslit',(0,0,side))
    a=lens(.06,0,.033)
    b=lens(.103,-.151,.063)
    c=lens(.048,-.205,.061)
    m.tube(a,b,.009,'rubber',4)
    m.tube(b,c,.009,'rust',4)
    m.box(c,(.071,.05,.053),'black')


def _response(m,roof,broken_end):
    """Station 07 volunteer vehicle. One lens has separated from its cradle."""
    y,z=roof+.125,-.163
    for s in (-1,1):
        m.box((s*.475,roof+.069,z),(.118,.072,.186),'rubber')
        # The relief pass is taped below the rear door glass, clear of the handle.
        m.quad([(s*.895,h,s*u-.48) for u,h in
                ((-.125,.686),(.125,.686),(.125,.492),(-.125,.492))],'letter',(s,0,0))
    m.box((0,y,z),(1.236,.048,.227),'dirtyMetal')
    m.box((0,y+.077,z),(.328,.115,.218),'vents')
    for s in (-1,1):
        key='dirtyRed' if s<0 else 'dirtyBlue'
        m.box((s*.277,y+.082,z),(.202,.118,.207),key)
        if s!=broken_end:
            m.box((s*.507,y+.082,z),(.226,.118,.207),key)
            m.box((s*.397,y+.086,z),(.025,.13,.222),'metal')
        else:
            m.box((s*.487,y+.055,z),(.164,.058,.131),'dust')
            m.box((s*.534,y+.095,z+.113),(.211,.048,.104),key,s*27)
            # Broken reflector, detached lead dropping back to the roof.
            m.quad([(s*x,y+h,z-.094) for x,h in
                    ((.415,.029),(.457,.126),(.524,.044))],key,(0,0,-1))
            m.tube((s*.54,y+.057,z-.072),(s*.63,y+.017,z-.158),.011,'rubber',4)
            m.tube((s*.63,y+.017,z-.158),(s*.598,roof+.038,z-.321),.011,'rubber',4)


def _luggage(m,roof,deck,style):
    """Two strapped cases on a shallow steel carrier, behind the cab doors."""
    floor=roof+.14
    z=(-.83,-.55,-.69,-.99)[style]
    for s in (-1,1):
        m.box((0,roof+.075,z+s*.55),(1.435,.057,.082),'dark')
        m.box((s*.691,floor+.047,z),(.048,.131,1.53),'metal')
        # Match the slope of the van side panel, above its ventilation slats.
        m.quad([(s*(.886-.075*v),deck+(roof-deck)*v,s*u-.56)
                for u,v in ((-.19,.873),(.19,.873),(.19,.547),(-.19,.547))],
               'notice' if style%2==0 else 'letter',(s,0,0))
    m.box((0,floor-.02,z),(1.34,.042,1.46),'grid')
    paints=[('dirtyRed','dust'),('dirtyMetal','dirtyBlue'),
            ('dirtyGold','dirtyGreen'),('dirtyGreen','dirtyWhite')]
    for i,s in enumerate((-1,1)):
        cx=s*.32
        depth=(.991,1.137,1.293)[(style+i)%3]
        tall=(.283,.416,.353,.229)[(style+i*2)%4]
        cz=z+.052*s
        end=cz-depth*.5
        top=floor+tall
        m.box((cx,floor+tall*.5,cz),(.571,tall,depth),paints[style][i])
        m.box((cx,top-.061,cz),(.581,.026,depth+.009),'char')
        m.box((cx,floor+tall*.47,end-.019),(.182,.042,.047),'dirtyMetal')
        # Each webbing loop conforms to its own case and meets the rack.
        for u in (-.163,.163):
            def strap(y,v):
                return [(cx+u+dx,y,v) for dx in (-.023,.023)]
            a,b=strap(top+.005,end-.008),strap(top+.005,end+depth+.008)
            m.quad(a+b[::-1],'rubber',(0,1,0))
            for q,edge in ((-1,a),(1,b)):
                m.quad(edge+strap(floor,cz+q*(depth*.5+.061))[::-1],'rubber',(0,0,q))


# These parked vehicles are tied to specific incidents in outbreak_layout.
# Using the location keeps their dressing stable across mesh batch reordering.
RESPONSE={(-35.2,18.35):-1, (125.22,17.78):1}
LUGGAGE={(-69.,-137.5):0, (-27.45,10.35):1, (47.05,-68.4):2, (111.78,9.68):3}


def draw(m,c,j):
    """Append a sedan, van or taxi to the supplied geometry.Model group."""
    damage=int(c['damage'])
    door=int(c.get('door',0))
    assert damage in (1,2,3) and door in (-1,0,1)
    van=c['kind']=='van'
    base=Model()
    base.group('Body',(0,0,0))
    variant=int(c.get('variant',0))%4
    # Blue is reserved as a paint-mask colour in the source vehicle.
    car(base,c['kind'],0.,0.,0.,0.,'blue',variant)
    rot=orient(c['yaw'])
    pos=np.array([c['x'],c['y'],c['z']],float)
    for col in base.groups['Body']['colliders']:
        m.collision(pos+rot@np.array(xyz(col)),xyz(col,'size'),c['yaw'])
    w,nose,deck,belt,roof=(.92,2.335,1.087,1.011,2.185) if van else (.883,2.248,.907,.821,1.436)
    corner=(-1 if (j*37+variant)%5<2 else 1)
    side=(-1 if (j%5 in (1,3) and variant!=2) else 1)
    charred=(damage==3 and j%3!=1)
    paint='scorched' if charred else PAINT.get(c['color'],'dirtyMetal')
    dent=damage>=2
    fold=dent and not (side==-1 and van) and variant!=2
    extra=Model()
    extra.group('Repair',(0,0,0))
    if fold:
        _lid(extra,w-.06,deck,(1.748 if van else 1.217) if side>0 else -1.685,
             side*(nose-.128),side,damage,paint,j,corner)
    if door:_door(extra,van,door,w,deck,roof,paint)
    if dent:_lamp(extra,corner,nose,belt,side)
    place=(round(c['x'],2),round(c['z'],2))
    if van and place in LUGGAGE:_luggage(extra,roof,deck,LUGGAGE[place])
    if c['kind']=='sedan' and place in RESPONSE:_response(extra,roof,RESPONSE[place])
    faces=[]
    for vertices,key,normals in base.faces['Body']:
        x,y,z=vertices.mean(axis=0)
        if fold and key=='blue' and y>deck-.001 and abs(y-deck)<1e-4 and side*z>1.38 and abs(x)<.2:
            continue
        if key=='blue':
            key=paint
            if dent and side*z>nose-.42 and x*corner>.12:key='char' if charred else 'rust'
            elif charred and abs(z)<.53 and abs(x)>.5:key='char'
        elif key=='glass':
            if abs(x)<.3:
                key=('broken' if dent and (z*side>0 or damage==3) else 'cracks')
            elif damage>=2 and x*corner>0:
                key='broken' if damage==3 or z*side>.12 else 'cracks'
            elif damage==3 or (j%4==1 and z<0):key='cracks'
        elif key in ('lamp','red','amber') and abs(z)>nose-.12:
            if side*z>0 and corner*x>0:key='black'
            elif charred:key='char'
            elif key=='lamp':key='dust' if j%2==1 else 'glasslit'
        elif key in ('trim','metal','chrome','yellow'):
            if charred and y>.27:key='rust' if y<.46 and abs(z)>1.85 else 'char'
            elif dent and side*z>nose-.24 and corner*x>.11:key='rust'
            elif key=='chrome' and y<.53:key='metal'
        # A broken mirror does not remain suspended over the open door.
        mirror=1.512 if van else .981
        if abs(z-mirror)<.068 and abs(x)>.79 and deck+.03<y<deck+.17 and (
                (door and door*x>0) or (dent and x*corner>0)):continue
        faces.append((vertices,key,normals))
    faces.extend(extra.faces['Repair'])
    # Shared deformation of contact panels. Wheel arch and tread vertices retain
    # their original positions at and below the axle. The bumper drops on one side.
    vs=np.concatenate([q for q,_,_ in faces])
    X,Y,Z=vs.T
    if dent:
        impact=np.clip((side*Z-nose+.45)/.451,0.,1.)
        corner_weight=np.clip(.53+.51*corner*X,0.,1.)
        crush=impact*corner_weight*(1 if damage==3 else .72)
        Z-=side*.261*crush
        Y-=np.minimum(Y-.08, .157)*crush
        X-=corner*.095*crush
        high=np.clip((Y-deck)/(roof-deck),0.,1.)
        lean=high*(.27+.73*corner_weight)
        # Keep the far wing mirror inside the original 1.0235 m envelope.
        X-=corner*.074*lean*np.clip((1.016-np.abs(X))/.14,0.,1.)
        Y-=(.139 if damage==3 else .053)*lean
    world=vs@rot.T+pos
    offset=0
    for q,key,normals in faces:
        pts=world[offset:offset+len(q)]
        m.quad(pts,key,rot@normals[0])
        offset+=len(q)

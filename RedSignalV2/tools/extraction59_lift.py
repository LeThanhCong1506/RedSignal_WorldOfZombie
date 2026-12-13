"""Two open lift stations on the park tower. All locations are in metres.

Both cars face south. Their local Z=0 is the centre of the sill, Y=0 is
the supporting deck. The physical back of the car clears the crown rail.
The two leaves, one display surface and car body are independently bound.
No teleport, timers or activation logic is supplied.
"""
from math import cos,sin,radians,hypot
import numpy as np
from geometry import Model,xyz
import civicinside,crown

STOPS={'Ground':(.18,88.35),'Roof':(33.50,92.35)}
RETIRED={'mT6jT5ug':'RS35District C_Lobby','Bx0pjHKN':'RS42Inside TowerFit',
         'H32Ih6l1':'RS57Finish Park57'}
# Future scripts can close the left and right leaves by these local X offsets.
SHUT_TRAVEL=1.055
DOOR_HALF=.515

def changes(scene):
    by={e['id']:e for e in scene}
    for i,name in RETIRED.items():
        assert by[i]['name']==name and not by[i].get('scripts')
    return {i:dict(ActiveSelf=False) for i in RETIRED}

class _Lobby:
    """Replay the original visible frontage, desk, bench and arcade.

    Reject whole primitives rather than clipping arbitrary faces: the entire
    false door bank, closure signs and cabinets are replaced from Z=88.48.
    """
    def __init__(self,m):
        self.m=m
    def group(self,*args):pass
    def keep(self,p):
        return p[2]<88.48 or p[1]>=5.1
    def box(self,p,size,k,yaw=0):
        if self.keep(p):self.m.box(p,size,k,yaw)
    def tube(self,p,b,*args,**kw):
        if self.keep(p):self.m.tube(p,b,*args,**kw)
    def collision(self,p,*args):
        if self.keep(p):self.m.collision(p,*args)
    def sign(self,p,w,h,label,yaw=0,style='navy'):
        if not self.keep(p):return
        if 'TOWER C' in label:label='NORTH PARK    /    TOWER D'
        self.m.sign(p,w,h,label,yaw,style)
    def quad(self,pts,k,*args,**kw):
        p=np.mean(pts,axis=0)
        if not self.keep(p):return
        if p[1]<.21 and hypot(p[0]-14,p[2]-85.58)<1.:return
        self.m.quad(pts,k,*args,**kw)

def _lobby(m):
    m.group('Lift59Lobby',(14,3,84))
    proxy=_Lobby(m)
    crown._lobby(proxy)
    civicinside._tower(proxy)
    def box(x,y,z,w,h,d,k,solid=False):
        p=(14+x,y,z)
        m.box(p,(w,h,d),k)
        if solid:m.collision(p,(w,h,d))
    # Mineral bands, dark oak ribs and brass markers on the lift lobby.
    for s in (-1,1):
        box(s*3.795,2.79,88.555,3.19,5.22,.43,'stone',True)
        box(s*3.76,.344,88.301,3.13,.305,.084,'dark')
        for j in range(11):
            x=s*(2.609+j*.246)
            box(x,2.89,88.286,.084,4.952,.137,'wood' if j%5 else 'amber')
        box(s*3.81,2.118,88.204,1.334,3.202,.106,'dark')
        box(s*3.81,2.118,88.135,1.218,3.08,.043,'trim')
        for y in (.665,3.577):
            box(s*3.81,y,88.074,1.204,.041,.081,'amber')
        for dx in (-.62,.62):
            box(s*3.81+dx,2.118,88.095,.034,2.85,.039,'lamp')
        box(s*2.085,2.79,88.403,.262,5.22,.25,'metal',True)
        box(s*2.087,2.79,88.246,.116,5.22,.075,'amber')
        box(s*2.085,2.79,88.201,.044,5.18,.029,'lamp')
        # Join the external sheathing to the existing podium.
        box(s*2.106,2.804,89.16,.338,5.238,1.007,'metal')
        box(s*2.13,.32,89.431,.389,.26,.58,'dark')
    # Brass-edged destination board and local 'D' medallion.
    box(0,4.264,88.57,4.075,2.245,.48,'panels',True)
    box(0,4.095,88.285,4.07,.82,.123,'dark')
    box(0,3.63,88.247,4.19,.067,.207,'amber')
    m.sign((14,4.096,88.21),3.965,.736,'09   /   ROOF  EVAC',180,'green')
    box(0,4.971,88.291,4.03,.538,.10,'vents')
    for s in (-1,1):
        box(s*3.98,5.04,88.23,2.37,.523,.17,'vents')
        box(s*3.98,4.723,88.21,2.37,.05,.21,'lamp')
    for i,(y,label,style) in enumerate(((2.86,'09  DECK','gold'),(2.19,'02  OFFICE','black'),(1.52,'00  LOBBY','black'))):
        m.sign((10.19,y,88.102),1.114,.335,label,180,style)
    # Evacuation diagram on the other side. Route goes around the central void.
    for j in range(24):
        u,v=radians(15*j),radians(15*(j+1))
        m.quad([(17.81+r*cos(t),2.55+r*sin(t),88.103)
                for t,r in ((u,.314),(u,.504),(v,.504),(v,.314))],
               'amber' if cos(u)>0 else 'metal',(0,0,-1))
    box(3.81,1.781,88.086,.699,.62,.047,'green')
    for dx in (-.139,.139):box(3.81+dx,1.778,88.052,.058,.389,.024,'white')
    box(3.81,1.778,88.053,.284,.06,.023,'white')
    box(3.81,3.059,88.083,.084,.189,.04,'lamp')
    box(-.532,.204,85.58,.216,.006,1.53,'amber')
    for s in (-1,1):
        box(-.20,.204,85.58+s*.656,.531,.006,.218,'amber')
    for j in range(20):
        t,u=radians(j*9-90),radians((j+1)*9-90)
        m.quad([(14.065+r*cos(a),.207,85.58+r*sin(a)) for r,a in
                ((.55,t),(.762,t),(.762,u),(.55,u))],'amber',(0,1,0))
    # Continue the south face of the solid core above the new service bay.
    # The elevator itself projects out through the former blank rear wall.
    box(0,4.115,89.80,4.17,2.054,2.16,'panels')
    box(0,5.286,89.94,4.45,.305,2.48,'metal')
    box(0,4.525,90.91,3.724,.721,.109,'vents')
    # Return the rear elevation to the existing piers with rainflashings and
    # below-sill skirting rather than leaving a gap behind the lift shoulders.
    for side in (-1,1):
        box(side*3.778,2.785,89.342,3.148,5.21,.207,'panels',True)
        box(side*3.778,2.785,89.009,3.148,5.21,.469,'concrete')
        box(side*3.788,.493,89.479,3.164,.574,.097,'stone')
        box(side*3.782,4.921,89.461,3.167,.45,.083,'vents')
        for j in range(5):
            box(side*(2.291+j*.708),2.73,89.542,.114,4.913,.138,'chrome')
        box(side*1.972,2.825,90.85,.138,5.063,.212,'metal')
        for h in (.85,2.778,4.720):
            box(side*1.979,h,90.932,.211,.105,.119,'amber')
    box(0,.382,90.918,4.08,.366,.14,'stone')
    box(0,5.491,89.94,4.037,.111,2.175,'concrete')
    # Visitor credential, displaced forms and lanyard from the retired desk pack.
    m.box((11.083,1.273,83.59),(.395,.008,.393),'ivory',-13)
    m.box((10.897,1.283,83.49),(.153,.008,.082),'blue',21)
    m.box((10.455,1.273,83.155),(.139,.01,.091),'blue',-5)
    m.box((10.455,1.281,83.155),(.12,.004,.053),'white',-5)
    for s in (-1,1):
        p=(10.689,1.28,83.178+s*.058)
        m.tube((10.522,1.28,83.16),p,.006,'red',5)
        m.tube(p,(10.83,1.28,83.20),.006,'red',5)

def _car(m,name,y0,z0):
    def p(x,y,z):return 14+x,y0+y,z0+z
    def b(x,y,z,w,h,d,k,solid=False):
        pos=p(x,y,z)
        m.box(pos,(w,h,d),k)
        if solid:m.collision(pos,(w,h,d))
    def tube(a,c,r,key,n=8):m.tube(p(*a),p(*c),r,key,n)
    def sign(x,y,z,w,h,t,yaw=180,sty='black'):m.sign(p(x,y,z),w,h,t,yaw,sty)
    m.group('Lift59'+name,p(0,0,1.25))
    # Recessed flooring, grooved sill and wheels below the two sliding panels.
    b(0,.012,1.213,3.76,.026,2.598,'dark',True)
    b(0,.029,1.236,3.437,.014,2.184,'floor')
    b(0,.031,1.252,3.234,.016,1.97,'tile')
    for s in (-1,1):
        b(s*1.65,.038,1.263,.035,.009,2.026,'amber')
        b(0,.038,1.263+s*1.029,3.344,.009,.035,'amber')
    b(0,.028,0,2.35,.025,.338,'chrome')
    for j in (-1,0,1):
        b(0,.042,j*.066,2.26,.006,.021,'dark')
    b(0,.024,-.176,2.024,.021,.052,'warning')
    # Insulated walls with fluted steel stiles, warm service lights and teak dado.
    b(0,1.528,2.451,3.78,3.04,.138,'dark',True)
    b(0,2.882,1.28,3.804,.191,2.411,'ceiling',True)
    for s in (-1,1):
        b(s*1.814,1.449,1.266,.163,2.874,2.392,'trim')
        m.collision(p(s*1.764,1.445,1.279),(.26,2.856,2.362))
        for j in range(3):
            z=.561+j*.704
            b(s*1.718,1.83,z,.046,1.818,.693,'panels')
            b(s*1.717,.495,z,.04,.713,.692,'wood')
        for z in (.218,.911,1.613,2.309):
            b(s*1.696,1.391,z,.044,2.607,.031,'chrome')
        for h,k,d in ((.116,'metal',.139),(.887,'amber',.045),(2.683,'metal',.125)):
            b(s*1.701,h,1.284,.057,d,2.152,k)
        b(s*1.668,1.53,2.299,.073,2.331,.075,'lamp')
        # Handrails have two proper returns per wall instead of floating cylinders.
        tube((s*1.577,.99,.438),(s*1.577,.99,2.17),.037,'chrome')
        for z in (.438,2.17):
            tube((s*1.577,.99,z),(s*1.72,.99,z),.037,'chrome',6)
        b(s*1.173,1.675,2.36,.921,1.506,.053,'glass')
        b(s*1.16,.592,2.358,.942,.771,.054,'wood')
        b(s*.701,1.411,2.332,.034,2.526,.07,'chrome')
        b(s*.661,1.451,2.339,.027,2.252,.081,'lamp')
        tube((s*1.381,.99,2.232),(s*1.381,.99,2.373),.037,'chrome',6)
    tube((-1.381,.99,2.232),(1.381,.99,2.232),.037,'chrome')
    b(0,1.26,2.358,1.282,2.192,.056,'wood')
    b(0,1.78,2.309,1.129,.606,.068,'trim')
    sign(0,1.78,2.263,1.058,.547,'PARK  D|EVAC  LIFT',180,'green')
    b(0,2.59,2.36,3.285,.146,.052,'vents')
    b(0,.115,2.361,3.318,.123,.061,'metal')
    # Luminous recessed ceiling, ventilation plenum and outer water-shedding cap.
    b(0,2.739,1.264,3.405,.119,2.306,'dark')
    b(0,2.656,1.237,.58,.062,1.881,'vents')
    for s in (-1,1):
        for a in (.556,1.244):
            b(s*a,2.655,1.267,.536,.061,1.938,'metal')
            b(s*a,2.62,1.267,.421,.043,1.795,'lamp')
            b(s*a,2.594,1.267,.435,.019,.051,'trim')
    b(0,3.02,1.182,3.932,.198,2.666,'metal',True)
    b(0,3.134,1.197,3.838,.035,2.492,'grid')
    for s in (-1,1):
        b(s*1.911,1.49,1.226,.089,2.821,2.407,'panels')
        b(s*1.96,2.333,1.326,.023,.65,1.68,'vents')
        b(s*1.961,.345,1.23,.036,.47,2.294,'metal')
        for z in (.22,1.209,2.332):
            b(s*1.974,1.597,z,.047,2.708,.096,'chrome')
    # Fixed pockets, full-height jambs and reinforced lintel, clear width 2.07.
    for s in (-1,1):
        b(s*1.535,1.4,.035,1.003,2.8,.348,'metal',True)
        b(s*1.543,1.422,-.155,.905,2.663,.034,'panels')
        b(s*1.061,1.26,-.046,.075,2.475,.351,'chrome')
        b(s*1.203,1.413,-.178,.063,2.474,.032,'lamp')
        b(s*1.082,1.37,.24,.086,2.568,.072,'dark')
        b(s*1.529,1.418,.217,.83,2.55,.025,'wood')
        b(s*1.541,.226,-.18,.863,.196,.036,'dark')
    b(0,2.738,-.004,4.068,.553,.366,'metal',True)
    b(0,2.462,-.007,2.21,.054,.374,'chrome')
    b(0,2.419,-.019,1.932,.036,.068,'lamp')
    # Up and down tactile landing station. The backing and switch are separate
    # surfaces, allowing the status lamp to contrast against brushed metal.
    b(1.51,1.352,-.206,.257,.636,.058,'trim')
    b(1.51,1.352,-.235,.21,.595,.022,'chrome')
    for j in (-1,1):
        y=1.352+j*.129
        tube((1.51,y,-.236),(1.51,y,-.259),.074,'dark',10)
        m.quad([p(1.51+dx*.048,y+j*dy*.039,-.261) for dx,dy in [(-1,-1),(1,-1),(0,1)]],
               'lamp' if (name=='Ground')==(j==1) else 'metal',(0,0,-1))
    # Interior control station. A pair of vertical rows with contrasting control
    # rings, choice light and intercom perforations sit beside the open doors.
    b(-1.378,1.4,.255,.428,1.468,.04,'trim')
    b(-1.378,1.401,.28,.385,1.412,.017,'chrome')
    b(-1.378,1.942,.297,.316,.207,.023,'vents')
    for j in range(6):
        for k in (-1,1):
            x=-1.378+k*.089;y=.864+j*.169
            tube((x,y,.281),(x,y,.308),.055,'black',8)
            ink='red' if j==0 and k==-1 else ('lamp' if j==5 and k==1 else 'metal')
            tube((x,y,.308),(x,y,.318),.039,ink,8)
    # Wall on the back of the ground cabin, and rear rooftop louvres.
    b(0,2.61,2.528,3.296,.37,.025,'vents')
    b(0,.475,2.528,3.546,.747,.034,'trim')
    # Recessed lower kick panels and end caps protect the retracted leaves.
    for s in (-1,1):
        b(s*2.068,1.425,.007,.084,2.85,.254,'trim')
        b(s*2.071,1.419,-.135,.076,2.77,.026,'chrome')
    # Sliding leaves start in the open position, just inside the pockets.
    for s,side in [(-1,'Left'),(1,'Right')]:
        x=s*(SHUT_TRAVEL+DOOR_HALF)
        m.group('Lift59'+name+side,p(x,0,0))
        b(x,1.239,0,2*DOOR_HALF,2.389,.082,'chrome',True)
        for face in (-1,1):
            b(x,1.291,.042*face,.987,.049,.008,'amber')
            b(x,.218,.043*face,.986,.23,.011,'metal')
        b(x-s*.493,1.245,0,.042,2.382,.102,'rubber')
    # Separate numerical display, paired inside and outside on one replaceable
    # mesh. The entrance is visible looking north, interior side looking south.
    m.group('Lift59'+name+'Digits',p(0,2.691,0))
    for face in (-1,1):
        # Inside, lower the display below the recessed ceiling edge.
        cy,sy=(2.705,1.) if face==-1 else (2.553,.768)
        b(0,cy,face*.195,.922,.317*sy,.065,'dark')
        b(0,cy,face*.232,.849,.27*sy,.025,'black')
        def display(x,y,w,h,key):
            m.quad([p(x+dx*w*.5,cy+sy*(y+dy*h*.5),face*.25)
                    for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]],key,(0,0,face))
        label='00' if name=='Ground' else '09'
        for j,digit in enumerate(label):
            x=-face*(j-.5)*.178
            for seg,(dx,dy,w,h) in enumerate(((0,.096,.113,.017),(.061,.051,.018,.083),
                  (.061,-.051,.018,.083),(0,-.096,.113,.017),(-.061,-.051,.018,.083),
                  (-.061,.051,.018,.083),(0,0,.113,.016))):
                lit=seg!=(6 if digit=='0' else 4)
                display(x-face*dx,dy,w,h,'lamp' if lit else 'dark')
        up=1 if name=='Ground' else -1
        m.quad([p(-face*(.283+dx*.063),cy+dy*.063*up,.256*face)
                for dx,dy in [(-1,-1),(1,-1),(0,1)]],'amber',(0,0,face))

def build(m,scene):
    changes(scene)
    _lobby(m)
    for key,(y,z) in STOPS.items():_car(m,key,y,z)

def views():
    out=[('liftApproach',[14,1.76,72.55],[-8,0,0]),
         ('liftLobby',[14,1.83,82.15],[2,0,0]),
         ('liftDesk',[13.33,1.76,80.47],[8,320,0]),
         ('liftLobbyOut',[13.85,1.83,87.66],[3,180,0]),
         ('liftRingEast',[21.38,35.09,86.06],[6,309,0]),
         ('liftTowerBack',[19.21,3.4,96.93],[5,221,0])]
    for key,(y,z) in STOPS.items():
        for name,x,h,d,pitch,yaw in [
            ('Sill',-.41,1.58,-1.84,27,9),('In',.03,1.58,-.92,4,0),
            ('Back',-.639,1.60,1.063,1,26),('West',.562,1.605,1.375,4,270),
            ('East',-.603,1.59,1.39,6,90),('Out',0,1.583,1.935,0,180),
            ('Panel',-.115,1.54,1.807,7,221),('Up',.06,1.64,1.538,-66,180),
            ('Digits',.038,1.543,2.032,-26,180)]:
            out.append(('lift'+key+name,[14+x,y+h,z+d],[pitch,yaw,0]))
    return out

def walks():
    return [[(14,.09,74.64),(14,.18,76.10),(14,.18,87.93),(14,.205,88.35),(14,.205,89.6)],
            [(14,33.525,93.6),(14,33.525,92.35),(14,33.5,91.12),(15.68,33.5,91.12)]+[
                (14+7.55*sin(radians(t)),33.50,84+7.55*cos(radians(t)))
                for t in range(20,181,4)]]

def preflight(scene):
    import buildings_qa as check
    from finishes import PALETTE
    m=Model();build(m,scene)
    edits=changes(scene)
    live=[{**e,**edits.get(e['id'],{})} for e in scene]
    for name,g in m.groups.items():
        live.append(dict(id='preflight_'+name,name=name,entityType='MeshEntity',position=g['pos'],
                         colliders=g['colliders'],collidable=bool(g['colliders'])))
        assert len(g['colliders'])<=28
        assert all(k in PALETTE or k.startswith('sign') for _,k,_ in m.faces[name])
    _,boxes,_=check.unpack(live)
    for path in walks():
        for offset in (-.57,0,.57):
            route=[(x+offset,z) for x,y,z in path]
            for r in (route,route[::-1]):
                v=check.walk(boxes,r,path[0][1])
                assert v['ok'],v
    return m,check.run(live)

if __name__=='__main__':
    from studio_v2 import read
    m,r=preflight(read('extraction59_before'))
    print('signs',len(m.signs),m.signs)
    print('groups and triangles',[(k,len(m.groups[k]['colliders']),sum(len(a)-2 for a,b,c in faces)) for k,faces in m.faces.items()])
    print('failed',r['failed'])

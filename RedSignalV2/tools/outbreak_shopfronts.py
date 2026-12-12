"""Traces of the evacuation at three shuttered municipal and retail entrances."""
import numpy as np
from geometry import xyz
from outbreak_props import Frame, cordon, first_aid

POSES = [
    ('rx',[-111.82,1.823,-50.62],[4,173,0]),
    ('rxSide',[-106.4,1.862,-53.11],[9,230,0]),
    ('press',[-107.8,1.852,7.27],[5,186,0]),
    ('pressSide',[-113.37,1.84,4.71],[9,125,0]),
    ('court',[26.54,1.826,93.46],[5,5,0]),
    ('courtSide',[31.64,1.81,95.47],[10,319,0]),
]

def sheet(f, x, y, z, w, h, key, slope=0, tape=False):
    """Front-facing printed swatches have their own atlas UV orientation."""
    def corner(a,b):
        return f.p(x+a-slope*b, y+b+slope*a, z)
    f.m.quad([corner(i*w/2,j*h/2) for i,j in [(1,1),(-1,1),(-1,-1),(1,-1)]],
             key, f.r[:,2])
    if tape:
        for s in (-1,1):
            a,b = s*w*.454,h*.464
            f.beam((x+a-.052,y+b+s*.041+slope*a,z+.004),
                   (x+a+.052,y+b-s*.041+slope*a,z+.004),.034,.005,'dust')


def placard(f, x, y, z, w, h, text, style):
    f.box((x,y,z),(w+.028,h+.031,.024),'dirtyMetal')
    f.m.sign(f.p(x,y,z+.015),w,h,text,f.yaw,style)
    for s in (-1,1):
        f.box((x+s*(w*.5-.034),y,z+.017),(.024,.031,.012),'rust')


def floor_sheet(f,x,y,z,heading,key,w=.256,d=.321):
    paper=Frame(f.m,f.p(x,y,z),f.yaw+heading)
    paper.m.quad([paper.p(i*w/2,0,j*d/2) for i,j in [(1,-1),(-1,-1),(-1,1),(1,1)]],
                 key,(0,1,0))


def shattered(f, x, seed):
    # Light well between the door stile and the stone column.
    sheet(f,x,1.328,.239,2.09,2.161,'broken')
    # Fragments left along the sill, several extending onto the apron.
    rand=np.random.default_rng(seed)
    for j in range(36):
        u=x+rand.uniform(-.95,.95)
        z=.37+.92*rand.random()**2
        h=.004+j*.00019
        w=rand.uniform(.017,.078)
        part=Frame(f.m,f.p(u,h,z),rand.integers(0,360))
        part.m.quad([part.p(-w,0,0),part.p(.72*w,.003,-.45*w),part.p(w,0,w)],
                    ('shard','stone','glasslit','trim')[j%4],(0,1,0))


def pharmacy(f):
    shattered(f,-2.181,571)
    # Battens at staggered depths, nailed into the same end posts.
    for x in (-3.224,-1.174):
        f.box((x,1.26,.27),(.134,2.494,.054),'wood')
    for j,(a,b) in enumerate(((.364,.69),(.916,.947),(1.27,1.737),(2.119,1.665))):
        z=.324+.056*(j==3)
        f.beam((-3.289,a,z),(-1.116,b,z),.208,.051,'board' if j%2 else 'dust')
        for x in (-3.215,-1.18):
            y=a+(b-a)*(x+3.289)/2.173
            for dy in (-.044,.045):
                f.box((x,y+dy,z+.032),(.019,.019,.014),'char')
    sheet(f,.543,1.226,.241,.63,.759,'notice',-.067,True)
    sheet(f,.699,.684,.244,.325,.428,'letter',.151,True)
    sheet(f,-.53,1.369,.241,.969,1.969,'cracks')
    placard(f,0,1.99,.262,1.82,.39,'NO MEDICINE LEFT','red')
    # A forgotten pickup crate. Smaller supplies have rolled away.
    crate=Frame(f.m,f.p(2.091,0,.814),-13)
    crate.box((0,.032,0),(1.019,.064,.621),'dirtyGreen')
    for s in (-1,1):
        crate.box((s*.49,.254,0),(.044,.495,.641),'green')
        for y in (.117,.264,.406):
            crate.box((0,y,.316*s),(1.028,.09,.044),'dirtyGreen')
        for x in (-.374,.374):
            crate.box((x,.246,s*.361),(.047,.476,.04),'trim')
    crate.m.collision(crate.p(0,.244,0),(1.028,.488,.694),crate.yaw)
    crate.box((-.214,.285,0),(.426,.442,.469),'dirtyWhite')
    crate.box((-.214,.516,0),(.086,.022,.469),'dust')
    for x,z,h in [(.131,-.153,.283),(.308,.067,.386),(.067,.132,.335)]:
        crate.box((x,.064+h/2,z),(.132,h,.124),'ivory')
        crate.box((x,.064+h*.81,z),(.137,.056,.13),'red')
    first_aid(Frame(f.m,f.p(2.967,0,1.274),32))
    for x,z in [(1.37,1.056),(1.071,1.343),(.667,1.321)]:
        bottle=Frame(f.m,f.p(x,.001,z),round(x*500))
        bottle.tube((0,.054,0),(.132,.054,0),.054,'rust',8)
        bottle.tube((.019,.054,0),(.09,.054,0),.055,'ivory',8)
        bottle.tube((.132,.054,0),(.165,.054,0),.035,'dirtyWhite',8)
    floor_sheet(f,.313,.005,1.79,-28,'letter')


def press(f):
    shattered(f,2.181,581)
    # Final print run temporarily pinned to two cork backing boards.
    f.box((-2.202,1.411,.275),(2.03,1.711,.065),'dirtyMetal')
    f.box((-2.202,1.411,.317),(1.935,1.629,.028),'board')
    for j,(x,y,w,h,t,key) in enumerate([
        (-2.763,1.841,.54,.693,.081,'news'),(-2.05,1.899,.566,.533,-.04,'notice'),
        (-1.57,1.721,.296,.421,-.119,'letter'),(-1.817,1.168,.559,.667,.113,'news'),
        (-2.343,1.226,.419,.542,.068,'letter'),(-2.783,1.077,.458,.537,-.091,'notice'),
        (-2.351,.864,.346,.173,-.202,'ticket')]):
        sheet(f,x,y,.341+.008*j,w,h,key,t,True)
    placard(f,-2.203,2.108,.415,1.861,.292,'MISSING PERSONS','navy')
    cordon(f.m,f.p(-1.121,.899,.284),f.p(1.082,1.928,.427),.224)
    cordon(f.m,f.p(-1.084,1.7,.326),f.p(1.105,.704,.42),.106)
    for x,y,z in [(-1.11,.91,.284),(1.09,1.95,.427),(-1.09,1.72,.326),(1.086,.731,.42)]:
        f.box((x,y,z/2+.115),(.078,.093,z-.216),'dirtyMetal')
    # Collating cart with two bundles strapped down and a third split open on the pavement.
    cart=Frame(f.m,f.p(-1.877,0,.931),-14)
    for s in (-1,1):
        for x in (-.47,.47):
            cart.tube((x,.093,.24*s-.033),(x,.093,.24*s+.033),.093,'rubber',12)
            cart.tube((x,.093,.24*s-.038),(x,.093,.24*s+.038),.04,'chrome')
        cart.tube((-.562,.175,s*.268),(-.562,.978,s*.268),.028,'metal')
    cart.tube((-.562,.978,-.268),(-.562,.978,.268),.031,'trim')
    cart.box((0,.202,0),(1.197,.059,.647),'dirtyRed')
    cart.m.collision(cart.p(0,.272,0),(1.197,.544,.647),cart.yaw)
    for x,n in ((-.246,5),(.241,8)):
        for i in range(n):
            cart.box((x,.253+.043*i,0),(.442,.043,.506),'dirtyWhite' if i%2 else 'ivory')
        h=.232+n*.043
        floor_sheet(cart,x,h+.002,0,0,'news',.442,.506)
        cart.box((x,h+.008,0),(.016,.01,.524),'dirtyBlue')
        for s in (-1,1):
            cart.box((x,.232+.0215*n,s*.256),(.016,.043*n,.012),'dirtyBlue')
    for j,(x,z,a) in enumerate([(-.918,.849,-9),(-.586,1.08,24),(-.875,1.405,62),
                                (-.338,1.51,-78),(.087,1.243,-61),(.561,1.609,-22),(.912,1.306,33)]):
        floor_sheet(f,x,.004+j*.0015,z,a,'news' if j%3 else 'notice',.362,.448)


def court(f):
    # Temporary desk for tracing evacuees at the side of the original entrance.
    desk=Frame(f.m,f.p(-2.111,0,.866),f.yaw+6)
    for side in (-1,1):
        for x in (-.689,.689):
            desk.beam((x,.018,.275*side),(-x*.59,.767,.275*side),.043,.046,'dirtyMetal')
            desk.box((x,.027,.275*side),(.128,.054,.081),'rubber')
    desk.box((0,.773,0),(1.863,.067,.742),'wood')
    desk.box((0,.591,.317),(1.637,.327,.044),'dirtyBlue')
    placard(desk,0,.59,.351,1.51,.261,'EVAC   /   ROSTER','navy')
    desk.m.collision(desk.p(0,.404,0),(1.861,.808,.742),desk.yaw)
    # Folders and a battery radio with an extended aerial.
    for i in range(4):
        case=Frame(f.m,desk.p(-.526,.8065+.05*i,.018),desk.yaw+[0,-8,6,2][i])
        case.box((0,.025,0),(.388,.05,.465),'dust')
        floor_sheet(case,0,.052,0,0,'letter',.349,.44)
    floor_sheet(desk,.028,.811,.013,14,'letter',.305,.43)
    desk.tube((.111,.816,.131),(.144,.816,-.071),.009,'dirtyRed')
    desk.box((.622,.958,-.072),(.427,.303,.231),'char')
    desk.box((.561,.956,.051),(.217,.222,.021),'grid')
    for y in (.916,1.022):
        desk.tube((.752,y,.04),(.752,y,.089),.039,'chrome',8)
    desk.tube((.448,1.101,-.118),(.288,1.591,-.16),.009,'chrome')
    sheet(f,-2.501,1.709,.241,.558,.71,'notice',.087,True)
    sheet(f,-1.84,1.608,.241,.465,.585,'letter',-.069,True)
    sheet(f,.518,1.53,.243,.449,.478,'notice',-.088,True)
    # Abandoned retractable queue. Stanchions stay to the side of both door leaves.
    a,b=f.p(1.298,0,1.059),f.p(3.394,0,.744)
    for p in (a,b):
        g=Frame(f.m,p,f.yaw)
        g.tube((0,0,0),(0,.063,0),.179,'dark',12)
        g.tube((0,.061,0),(0,.969,0),.029,'chrome',8)
        g.tube((0,.891,0),(0,1.034,0),.061,'dirtyRed',8)
    cordon(f.m,a+[0,.933,0],b+[0,.933,0],.241)
    belt=Frame(f.m,(a+b)/2,f.yaw+8.55)
    f.m.collision(belt.p(0,.493,0),(2.246,.986,.173),belt.yaw)
    for j,(x,z,t) in enumerate([(1.654,.454,13),(1.981,.653,-32),(2.276,.918,16),
                                (2.557,1.416,-72),(3.088,1.506,-13),(-1.287,1.642,-19)]):
        floor_sheet(f,x,.004+.0015*j,z,t,'ticket' if j%2 else 'letter')


def build(m,scene):
    active={e['name']:e for e in scene if e.get('visible',True) and e.get('ActiveSelf',True)}
    # Reject stale placements if any host entrance is moved in the editor.
    for host, pos, front, grade, yaw, draw in [
        ('Westridge',(-111,0,-64),-57.4,.132,0,pharmacy),
        ('Foundry',(-108.45,0,-6),.75,.1115,0,press),
        ('ParkEast',(27.1,0,106),99.8,.1145,180,court)]:
        entity=active['RS53Quarter New53'+host]
        if not np.allclose(xyz(entity),pos,atol=.001,rtol=0):
            raise ValueError(f'Resurvey moved frontage {host}')
        origin=(pos[0],grade,front)
        m.group('Shop54'+host,origin)
        draw(Frame(m,origin,yaw))

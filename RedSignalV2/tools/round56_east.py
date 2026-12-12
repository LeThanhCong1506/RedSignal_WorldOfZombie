"""RS56. Street-specific evacuation details for nine existing RS53 storefronts."""
import numpy as np
from geometry import xyz
from navigation import active_list
from outbreak_props import Frame, cordon
from outbreak_shopfronts import sheet, floor_sheet, placard
from side_central import glass, batten, rag, flaking, cable

POSES = [
    ('aurora56',[74.55,1.82,-76.29],[3,347,0]),
    ('station56',[158.6,1.76,3.25],[3,168,0]),
    ('records56',[158.54,1.82,46.9],[2,193,0]),
    ('dusk56',[168.62,1.77,46.8],[3,161,0]),
    ('bake56',[127.85,1.77,85.35],[3,194,0]),
    ('dental56',[124.56,1.81,122.2],[3,12,0]),
    ('canal56',[110.9,1.79,154.49],[3,344,0]),
    ('rx56',[-167.42,1.81,121.3],[3,162,0]),
    ('ward56',[-163.22,1.83,124.06],[3,346,0]),
]

def sill(f,y,seed):
    """Kick plate and rain scars below the glass. No raised step across the door."""
    rng=np.random.default_rng(seed)
    for side in (-1,1):
        f.box((side*2.126,(.213+y)/2,.238),(2.193,.213-y,.055),'scorched')
        f.box((side*2.126,.209,.268),(2.204,.026,.022),'dirtyMetal')
        for j in range(14):
            x=side*rng.uniform(1.14,3.14)
            h=rng.uniform(.109,.181)
            z=.269+.0008*j
            f.m.quad([f.p(x,.193,z),f.p(x-.077,.193,z),f.p(x-.041,.193-h,z)],
                     ('rust','dust','char')[j%3],f.r[:,2])
        # A few longer runs from the outside corners of the canopy.
        for j in range(6):
            x=side*(3.35-.077*j)
            f.m.quad([f.p(x,2.728,.327),f.p(x+.044,2.728,.327),
                      f.p(x+.009,2.728-rng.uniform(.09,.42),.327)],
                     ('char','rust','dirtyMetal')[j%3],f.r[:,2])
    flaking(f,2.534 if seed%2 else -2.534,1.175,seed)


def spill(f,y,x,seed):
    """Small triangular chips, arranged directly under the damaged window."""
    rng=np.random.default_rng(seed)
    for j in range(23):
        a=x+rng.uniform(-.92,.92)
        d=.406+.932*rng.random()**2
        w=rng.uniform(.022,.1)
        h=y+.003+.00032*j
        f.m.quad([f.p(a-w,h,d),f.p(a+w,h+.002,d+w*.31),f.p(a+w*.24,h,d-w*.71)],
                 ('chip','shard','trim','glasslit')[j%4],(0,1,0))


def boards(f,s,pattern):
    for x in (1.182,3.206):
        f.box((s*x,1.287,.276),(.098,2.171,.113),'wood')
    for j,(a,b) in enumerate(pattern):
        if j:
            for x,h in [(1.182,a),(3.206,b)]:
                f.box((s*x,h,.329+.023*j),(.076,.102,.046*j+.011),'rust')
        batten(f,(s*1.095,a),(s*3.291,b),.352+.046*j,('board','dust','wood')[j%3],
               .132 if j==2 else .186)


def stanchion(f,s,h):
    f.box((s*1.086,h,.273),(.113,.12,.12),'rust')


def cross(f,x,y,z,k='red'):
    f.box((x,y,.25),(.614,.516,.092),'scorched')
    f.box((x,y,z),(.799,.799,.067),'dirtyWhite')
    f.box((x,y,z+.04),(.569,.171,.021),k)
    f.box((x,y,z+.054),(.171,.573,.021),k)


def trial_box(f,x,y,z,w,h,d,key,degree,solid=False):
    """A tightly wrapped carton or bag with binding and an inventory sticker."""
    g=Frame(f.m,f.p(x,y,z),f.yaw+degree)
    g.box((0,h/2,0),(w,h,d),key,solid)
    g.box((0,h+.006,0),(.074,.012,d+.009),'dust')
    g.box((0,h*.5,d*.5+.006),(.074,h,.011),'dust')
    sheet(g,-.214*w,.61*h,d*.5+.008,.275*w,.366*h,'ticket')


def ration(f,y):
    glass(f,-2.19,2.044,True)
    boards(f,-1,[(.558,.685),(1.174,.81),(1.512,2.165)])
    spill(f,y,-2.128,573)
    sheet(f,.532,1.367,.24,.963,1.999,'cracks')
    sheet(f,-.571,1.646,.255,.564,.692,'letter',.084,True)
    placard(f,-2.226,1.857,.474,1.592,.309,'RATIONS GONE','red')
    # Misaligned wooden trays from a curbside distribution queue.
    g=Frame(f.m,f.p(2.197,y,.79),f.yaw-17)
    for i in range(2):
        tray=Frame(f.m,g.p(-.069*i,.303*i,0),g.yaw+7*i)
        tray.box((0,.033,0),(1.203,.066,.619),'dirtyGold')
        for s in (-1,1):
            tray.box((s*.577,.156,0),(.049,.294,.606),'wood')
            tray.box((0,.157,s*.303),(1.193,.144,.042),'board')
            tray.box((0,.272,s*.303),(1.193,.058,.052),'wood')
    g.m.collision(g.p(-.027,.303,0),(1.24,.606,.632),g.yaw)
    trial_box(f,1.084,y,1.107,.47,.32,.38,'ivory',17)
    floor_sheet(f,.439,y+.007,1.276,42,'letter')


def apartments(f,y):
    glass(f,2.183,2.063,True)
    glass(f,-2.19,2.071,False)
    spill(f,y,2.02,574)
    # Missing family notices are taped onto one pane, not the whole block.
    for j,(x,h,w,k) in enumerate([(-2.614,1.639,.628,'news'),(-2.173,1.719,.419,'letter'),
             (-1.728,1.319,.496,'letter'),(-2.148,1.094,.412,'news'),(-2.65,.919,.294,'ticket')]):
        sheet(f,x,h,.254+j*.009,w,w*1.22,k,.091*(-1)**j,True)
    sheet(f,.55,1.478,.247,.612,.731,'notice',-.091,True)
    cordon(f.m,f.p(-1.084,1.47,.339),f.p(1.082,.805,.339),.211)
    stanchion(f,-1,1.51)
    stanchion(f,1,.847)
    # One suitcase and a smaller bag, set down below the notices.
    c=Frame(f.m,f.p(-2.48,y,.747),f.yaw+18)
    c.box((0,.388,0),(.543,.682,.367),'dirtyBlue',True)
    for s in (-1,1):
        c.box((s*.194,.038,0),(.059,.076,.153),'rubber')
        c.box((s*.143,.396,.188),(.043,.658,.023),'char')
        c.box((s*.103,.833,-.13),(.021,.227,.021),'chrome')
    c.box((0,.945,-.13),(.256,.038,.058),'char')
    trial_box(f,-1.84,y,.914,.462,.288,.357,'dirtyWhite',-26)
    floor_sheet(f,-1.35,y+.007,1.224,17,'ticket')


def records(f,y):
    glass(f,-2.19,2.069,True)
    glass(f,2.189,2.063,False)
    rag(f,-2.239,2.719,.603,1.133,1.194,'dirtyBlue',83)
    slab=Frame(f.m,f.p(2.21,y,.659),f.yaw-6)
    # Mobile file cabinet, lower drawer stuck open.
    slab.box((0,.481,0),(.832,.962,.55),'dirtyMetal',True)
    for j in range(3):
        h=.184+j*.298
        d=.232 if not j else 0
        slab.box((0,h,.285+d),(.751,.257,.045),'trim')
        slab.box((0,h,.319+d),(.273,.049,.041),'chrome')
    for s in (-1,1):
        slab.box((s*.349,.143,.385),(.036,.192,.229),'dark')
    slab.box((0,.068,.385),(.693,.026,.223),'metal')
    for i in range(4):
        slab.box((0,.188,.298+i*.05),(.591,.224,.041),'ivory' if i%2 else 'dust')
    sheet(f,2.077,1.621,.259,.556,.747,'letter',.084,True)
    sheet(f,.511,1.513,.252,.667,.879,'notice',-.052,True)
    for j,x in enumerate((1.622,1.405,1.018,.44,.113,-.662)):
        floor_sheet(f,x,y+.003+j*.002,1.236-.12*(j%2),31-j*29,'letter')


def dusk(f,y):
    glass(f,2.181,2.078,True)
    spill(f,y,2.118,578)
    sheet(f,-.527,1.335,.241,.972,2.041,'cracks')
    # Alternating remnants of a striped café valance.
    for j in range(5):
        rag(f,1.967+j*.296,2.773,.804,.291,[.581,.437,.33,.774,.613][j],
            'dirtyWhite' if j%2 else 'dirtyRed',j+939)
    cable(f,[(-3.064,2.717,.477),(-2.778,2.251,.648),(-2.529,2.122,.68),
             (-2.127,2.088,.679),(-1.897,2.388,.672),(-1.613,2.749,.695)])
    sheet(f,-2.141,1.594,.241,.611,.785,'news',-.058,True)
    # Discarded tray and cold cups under the shade.
    tray=Frame(f.m,f.p(-2.064,y,.837),f.yaw+19)
    tray.box((0,.019,0),(.637,.038,.393),'dirtyGreen')
    for x in (-.172,.022):
        tray.tube((x,.038,0),(x,.21,0),.067,'ivory',7)
        tray.tube((x,.201,0),(x,.227,0),.071,'trim',7)
    tray.tube((.473,.067,.14),(.619,.067,.218),.067,'dirtyRed',8)
    floor_sheet(f,-1.969,y+.005,1.394,61,'news')


def bake(f,y):
    glass(f,2.173,2.06,False)
    glass(f,-2.181,2.062,True)
    spill(f,y,-2.171,582)
    # Hand-built pickup hatch. Three planks close the high part of the broken light.
    boards(f,-1,[(1.396,1.446),(1.812,1.688),(2.215,2.32)])
    f.box((-2.2,.869,.464),(2.163,.091,.571),'board')
    for x in (-2.979,-1.418):
        f.beam((x,.571,.281),(x,.844,.691),.044,.06,'rust',(1,0,0))
    placard(f,-2.192,1.743,.493,1.63,.346,'PICKUP ONLY','navy')
    sheet(f,2.06,1.496,.256,.694,.831,'notice',.122,True)
    trial_box(f,2.761,y,.771,.72,.507,.519,'dust',11,True)
    trial_box(f,2.717,y+.52,.721,.493,.369,.379,'dirtyGold',-2)
    trial_box(f,1.916,y,.94,.618,.428,.364,'board',-19)


def dental(f,y):
    glass(f,-2.172,2.062,False)
    glass(f,2.18,2.063,True)
    spill(f,y,2.164,586)
    # Half-unrolled security grille with the last slats pulled from one rail.
    for x in (-1.102,1.102):
        f.box((x,1.363,.312),(.071,2.576,.186),'trim')
    f.box((0,2.561,.421),(2.332,.181,.319),'dirtyBlue')
    for i in range(6):
        f.box((0,2.397-.125*i,.361),(2.155,.109,.049),'dirtyMetal')
    for j in range(3):
        f.beam((-1.081,1.614-.14*j,.382),(1.067,1.616-.314*j,.432+j*.08),
               .104,.047,'dirtyMetal' if j!=2 else 'rust')
    cross(f,-2.206,1.699,.294,'dirtyBlue')
    sheet(f,-2.128,.919,.262,.471,.529,'letter',-.084,True)
    trial_box(f,-2.94,y,.705,.56,.33,.419,'dirtyWhite',-26)
    floor_sheet(f,-2.152,y+.005,1.043,11,'letter')


def canal(f,y):
    glass(f,2.175,2.052,True)
    boards(f,1,[(.65,.376),(.927,1.31),(1.806,1.562)])
    sheet(f,-.527,1.35,.241,.973,2.104,'cracks')
    sheet(f,.518,1.487,.248,.551,.75,'notice',-.1,True)
    # The sill is on a narrow strip below the elevated sidewalk. Keep all clutter off it.
    cable(f,[(-3.213,2.72,.441),(-2.433,2.199,.576),(-1.76,2.067,.608),
             (-1.526,1.601,.611),(-1.899,1.393,.59)])
    rag(f,-2.517,2.224,.559,.551,.929,'dirtyWhite',113)
    rag(f,-1.878,2.09,.61,.374,.652,'dirtyGreen',114)
    placard(f,2.141,1.229,.431,1.374,.367,'EVACUATED','black')


def pharmacy(f,y):
    glass(f,-2.174,2.059,True)
    glass(f,2.189,2.061,False)
    spill(f,y,-2.187,587)
    cross(f,2.174,1.792,.299,'dirtyGreen')
    sheet(f,2.06,1.069,.249,.566,.578,'letter',.097,True)
    sheet(f,-.547,1.619,.245,.486,.735,'notice',-.093,True)
    rag(f,-2.228,2.729,.641,1.252,1.128,'dirtyGreen',115)
    # Broken cold-chain parcel straps are still in place.
    trial_box(f,2.091,y,.772,.976,.482,.594,'dirtyWhite',1,True)
    trial_box(f,2.075,y+.495,.782,.786,.423,.517,'dirtyWhite',-3)
    for x in (1.801,2.364):
        f.box((x,y+.245,1.082),(.061,.47,.035),'dirtyGreen')
    trial_box(f,1.192,y,1.032,.488,.304,.326,'dirtyBlue',31)


def ward(f,y):
    glass(f,-2.179,2.061,False)
    glass(f,2.169,2.034,True)
    boards(f,1,[(.564,.643),(1.119,.898),(1.873,1.366)])
    spill(f,y,2.161,592)
    # A repurposed reception window and a sagging pair of warning tapes.
    for x,h in [(-1,1.353),(1,.754),(-1,.85),(1,1.694)]:
        stanchion(f,x,h)
    cordon(f.m,f.p(-1.086,1.32,.334),f.p(1.086,.721,.337),.173)
    cordon(f.m,f.p(-1.086,.818,.334),f.p(1.086,1.661,.337),.144)
    placard(f,0,1.952,.238,1.728,.386,'NO ADMISSION','red')
    sheet(f,-2.161,1.564,.25,.735,.937,'notice',.084,True)
    sheet(f,-1.629,1.192,.27,.428,.531,'letter',-.09,True)
    floor_sheet(f,-2.214,y+.004,.754,31,'letter')
    floor_sheet(f,-1.781,y+.005,1.014,21,'ticket')


# Paired blocks share a draw group where near enough. Use the original storefront
# front normal and base elevation, not the underlying tower's prefab pivot.
BLOCKS=[
    ('South', [('South terrace 8',-1,.1155,ration)]),
    ('Station',[('East station cottages 3',1,.006,apartments)]),
    ('East',[('East maintenance terrace 1',1,.006,records),
             ('East maintenance terrace 2',1,.006,dusk)]),
    ('Rail',[('Eastern rail court 1',1,.006,bake)]),
    ('Canal',[('Eastern rail court 2',-1,.006,dental),
              ('Canal cottages 3',-1,.006,canal)]),
    ('West',[('West terrace 9',1,.006,pharmacy),
             ('West terrace 10',-1,.006,ward)])]


def build(m,scene):
    live={e['name']:e for e in active_list(scene)}
    for label,blocks in BLOCKS:
        for j,(name,side,grade,draw) in enumerate(blocks):
            e=live['UD '+name+' occupied floors']
            x,y,z=xyz(e)
            w,h,d=xyz(e,'scale')
            base=y-h/2
            if w<9.7 or abs(base-grade)>.05:
                raise ValueError('Unverified host dimensions for '+name)
            origin=(x,base,z+side*d/2)
            if not j:
                m.group('East56'+label,origin)
            f=Frame(m,origin,0 if side==1 else 180)
            sill(f,grade-base,int(abs(x)+abs(z)))
            draw(f,grade-base)

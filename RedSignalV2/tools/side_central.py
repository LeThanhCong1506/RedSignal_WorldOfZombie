"""Damage to the first row of doors and shop windows on older RS53 blocks.

These host towers are closed volumes. All dressing stays in their existing
canopy depth. Names in the Studio tree can differ from the tenancy on the sign.
"""
import numpy as np

from geometry import xyz
from navigation import active_list
from outbreak_props import Frame, cordon
from outbreak_shopfronts import sheet, placard


def flaking(f, x, span, seed):
    """Flakes along the canopy edge, kept off the tenant's lettering."""
    rng=np.random.default_rng(seed)
    for i in range(19):
        a=x+rng.uniform(-span/2,span/2)
        w=rng.uniform(.014,.129)
        h=rng.uniform(.017,.146)
        z=.924+i*.0005
        y=2.776+rng.uniform(.0,.071)
        f.m.quad([f.p(a,y,z),f.p(a+w,y+.026,z),f.p(a+w*.68,y+h,z)],
                 ('rust','char','dirtyMetal')[i%3],f.r[:,2])


def glass(f,x,width,shattered):
    sheet(f,x,1.312,.243,width,2.199,'broken' if shattered else 'cracks')
    if shattered:
        # Uneven remnants of the old sill rail peel away from the glass.
        tip=x+width*.42
        f.box((x-width*.48,1.117,.253),(.07,.105,.081),'dirtyMetal')
        f.beam((x-width*.49,1.117,.265),(x-.215,1.093,.286),.081,.035,'dirtyMetal')
        f.beam((x+.021,.805,.444),(tip,1.117,.278),.079,.044,'metal')
        f.box((tip,1.117,.261),(.071,.105,.049),'dark')


def batten(f, a, b, z, finish='board', w=.174):
    start,end=np.array([*a,z]),np.array([*b,z])
    f.beam(start,end,w,.044,finish)
    for t in (.038,.962):
        p=start*(1-t)+end*t
        f.box(p+[0,0,.026],(.026,.024,.011),'char')


def rag(f,x,y,z,w,h,key,seed):
    """A scrap snagged on a bracket, with its lower edge ripped into strips."""
    rand=np.random.default_rng(seed)
    def point(i,v):
        return f.p(x+w*(i/10-.5)+.08*v,y-h*v,z+.025*(i%2)+v*(.095+.011*i))
    for i in range(10):
        a,b=point(i,0),point(i+1,0)
        c,d=point(i+1,.67),point(i,.67)
        tip=point(i+rand.uniform(.09,.87),rand.uniform(.715,1.08))
        for s in (-1,1):
            f.m.quad([a,b,c,d][::s],key)
            f.m.quad([d,c,tip][::s],key)
    f.box((x,y,z-.018),(w+.044,.041,.101),'scorched')


def cable(f, points, color='rubber'):
    for a,b in zip(points,points[1:]):
        f.tube(a,b,.015,color,5)


def clinic(f):
    # The right-hand emergency marker has lost one supporting eye.
    glass(f,2.173,2.062,True)
    glass(f,-2.18,2.055,False)
    flaking(f,-2.45,1.118,57)
    f.box((-2.61,2.69,.678),(.134,.105,.117),'rust')
    cable(f,[(-2.61,2.692,.678),(-2.331,2.253,.728)])
    cable(f,[(-1.617,2.727,.668),(-1.67,2.529,.716),(-1.606,2.291,.711),
             (-1.699,2.189,.703)])
    # A tilted, rusted clinic cross on the intact suspension.
    c=np.array([-2.207,1.674,.728])
    u=np.array([.86,-.51,0]); v=np.array([.51,.86,0])
    f.beam(c-u*.521,c+u*.521,.908,.086,'dirtyMetal')
    f.beam(c-u*.483+[0,0,.052],c+u*.483+[0,0,.052],.832,.03,'ivory')
    for axis,z in ((u,.073),(v,.084)):
        f.beam(c-axis*.338+[0,0,z],c+axis*.338+[0,0,z],.241,.015,'dirtyRed')
    placard(f,.026,1.83,.283,1.764,.449,'WARD FULL','red')
    cordon(f.m,f.p(-1.094,1.498,.325),f.p(1.091,.823,.328),.208)
    for x,h in ((-1.094,1.521),(1.091,.844)):
        f.box((x,h,.28),(.074,.093,.134),'rust')
    sheet(f,1.544,1.64,.255,.56,.681,'notice',.044,True)
    sheet(f,1.799,1.256,.271,.253,.313,'letter',-.154,True)


def garage(f):
    # Recover the concrete sill where the workshop yard drops to turf.
    f.box((0,-.054,.44),(5.63,.124,.88),'concrete',True)
    f.box((0,.013,.67),(2.44,.011,.38),'grid')
    glass(f,1.931,1.576,False)
    glass(f,-1.938,1.588,True)
    flaking(f,2.471,.799,92)
    # Buckled, partially lowered roller shutter in front of the locked doors.
    for x in (-1.111,1.111):
        f.box((x,1.351,.292),(.084,2.624,.132),'dirtyMetal')
        f.box((x,1.376,.365),(.054,2.557,.044),'scorched')
    f.box((0,2.553,.409),(2.406,.258,.356),'dirtyGreen')
    f.box((0,1.984,.358),(2.131,.901,.053),'char')
    for i in range(8):
        h=2.376-i*.108
        f.box((0,h,.405),(2.163,.095,.057),'dirtyMetal' if i<6 else 'scorched')
    for i in range(4):
        y=1.514-i*.119
        f.beam((-1.088,y,.417),(-.162,y-.127,.544),.104,.038,'dirtyMetal')
        f.beam((-.162,y-.127,.544),(1.078,y-.117-i*.086,.409),.104,.038,'dirtyMetal')
    f.beam((-1.067,1.04,.423),(.518,.598,.629),.091,.044,'dirtyGold')
    f.beam((.516,.598,.629),(1.091,.674,.418),.091,.044,'rust')
    sheet(f,.507,.655,.237,.89,.44,'cracks')
    rag(f,-2.142,2.725,.625,.731,1.174,'dirtyGold',92)


def printshop(f):
    glass(f,-1.83,1.321,True)
    glass(f,1.829,1.292,False)
    # Retained vertical timber behind two short diagonal braces.
    for x in (-2.424,-1.213):
        f.box((x,1.279,.283),(.111,2.442,.076),'dust')
    batten(f,(-2.45,.493),(-1.171,1.458),.351)
    batten(f,(-2.461,1.874),(-1.178,.844),.41,'wood')
    sheet(f,-.528,1.379,.239,.969,1.982,'broken')
    for i,(x,y,w,h,key,tilt) in enumerate([
        (.511,1.741,.484,.591,'news',.064),(.72,1.211,.454,.488,'letter',-.089),
        (1.71,1.86,.728,.761,'notice',-.087),(2.052,1.406,.433,.541,'news',.165),
        (1.518,.885,.541,.664,'letter',.021),(.388,.892,.326,.374,'notice',.115)]):
        sheet(f,x,y,.252+i*.009,w,h,key,tilt,True)
    # The torn edge of an old hanging advert has caught in its guide.
    rag(f,2.084,2.727,.668,.901,.689,'dirtyBlue',37)
    flaking(f,-2.224,.717,41)


def annex(f):
    glass(f,-2.179,2.049,True)
    # Temporary triage directions suspended on two cables under the awning.
    for x in (-.932,.932):
        cable(f,[(x,2.729,.719),(x,2.13,.719)],'metal')
    placard(f,0,1.964,.72,2.167,.429,'TRIAGE MOVED','red')
    for x in (-.772,.57):
        sheet(f,x,1.278,.255,.4,.58,'letter',-.121 if x>0 else .078,True)
    sheet(f,2.21,1.411,.244,.792,.907,'notice',.064,True)
    for x in (-3.267,-1.139):
        f.box((x,.775,.264),(.126,1.133,.109),'wood')
    batten(f,(-3.32,.536),(-1.081,.798),.338,'dust')
    batten(f,(-3.35,.993),(-1.083,.503),.389,'wood')
    rag(f,-2.453,2.72,.68,1.132,1.302,'dirtyRed',941)
    flaking(f,2.375,.938,11)


def terrace(f):
    glass(f,2.18,2.061,True)
    sheet(f,.518,1.41,.243,.943,1.929,'cracks')
    for x in (1.169,3.234):
        f.box((x,1.279,.278),(.122,2.454,.068),'wood')
    for j,(a,b) in enumerate(((.594,.472),(1.133,.972),(1.518,1.953))):
        batten(f,(1.113,a),(3.298,b),.346,'board' if j!=1 else 'dust')
    sheet(f,2.358,1.752,.379,.597,.643,'notice',.068,True)
    placard(f,-.52,1.739,.252,.926,.266,'VACATED','black')
    flaking(f,-2.381,.827,638)
    cable(f,[(-2.91,2.735,.451),(-2.791,2.26,.375),(-2.431,1.948,.365),
             (-2.114,1.925,.337),(-1.762,2.23,.457),(-1.594,2.742,.703)])


def build(m, scene):
    byname={e['name']:e for e in active_list(scene)}
    for name,group,side,draw in [
        ('Clinic annex','Clinic',-1,clinic),
        ('Garage district workshop','Garage',1,garage),
        ('Corner grocer','Print',1,printshop),
        ('South terrace 4','Annex',-1,annex),
        ('West terraces 2','Terrace',-1,terrace)]:
        e=byname['UD '+name+' occupied floors']
        x,y,z=xyz(e)
        w,h,d=xyz(e,'scale')
        origin=(x,y-h/2,z+side*d/2)
        m.group('Front55'+group,origin)
        draw(Frame(m,origin,0 if side==1 else 180))

"""Six evacuation remnants on surveyed hardstanding, separate from street traffic."""
import math
import numpy as np
from geometry import orient, unit


class Frame:
    """All dimensions in metres, front faces +Z before yaw."""
    def __init__(self, m, pos, yaw=0):
        self.m, self.o, self.yaw = m, np.asarray(pos), yaw
        self.r = orient(yaw)

    def p(self, x, y, z):
        return self.o + self.r @ (x, y, z)

    def box(self, p, size, finish, solid=False):
        self.m.box(self.p(*p), size, finish, self.yaw)
        if solid:
            self.m.collision(self.p(*p), size, self.yaw)

    def tube(self, a, b, r, finish, sides=6):
        self.m.tube(self.p(*a), self.p(*b), r, finish, sides)

    def beam(self, a, b, width, depth, key, normal=(0,0,1)):
        a, b = self.p(*a), self.p(*b)
        y = unit(np.cross(self.r @ normal, b-a))
        z = unit(np.cross(b-a, y))
        axes = [(b-a)/2, y*width/2, z*depth/2]
        for i in range(3):
            for side in (-1,1):
                c = (a+b)/2 + axes[i]*side
                u, v = axes[i-2]*side, axes[i-1]
                self.m.quad([c-u-v,c+u-v,c+u+v,c-u+v], key)


def barrier(f, label, w, style='red'):
    for x in (-w*.38,w*.38):
        for s in (-1,1):
            f.beam((x,.01,s*.273),(x,1.03,0),.061,.059,'metal',(1,0,0))
            f.box((x,.025,s*.273),(.13,.05,.13),'rubber')
        f.tube((x,.965,-.1),(x,.965,.1),.037,'rust')
    f.box((0,.83,.104),(w,.36,.051),'blue')
    f.m.sign(f.p(0,.83,.134),w-.036,.313,label,f.yaw,style)
    f.box((0,.413,.198),(w,.18,.044),'ivory')
    for x in np.arange(-w/2+.15,w/2-.09,.214):
        f.beam((x-.045,.326,.223),(x+.045,.499,.223),.095,.005,'red')
    f.m.collision(f.p(0,.497,.068),(w,.994,.415),f.yaw)


def cordon(m, a, b, sag):
    a, b = np.asarray(a), np.asarray(b)
    def edge(t):
        return a+(b-a)*t - np.array([0,4*sag*t*(1-t),0])
    for j in range(16):
        p, q = edge(j/16), edge((j+1)/16)
        h = np.array([.017,.066,.009])
        strip = [p,q,q+h,p+h]
        for side in (1,-1):
            m.quad(strip[::side], 'black' if j%3==0 else 'yellow')


def cone(f, fallen=False):
    if fallen:
        f.beam((0,.0065,0),(.1,.394,0),.051,.40,'rubber')
        o, d = np.array([.065,.196,0]), unit(np.array([1.,-.253,0]))
    else:
        f.box((0,.029,0),(.392,.058,.392),'rubber')
        o, d = np.array([0,.048,0]), np.array([0.,1.,0.])
    lateral = np.cross(d,[0,0,1])
    def point(j, h):
        t = math.tau*j/9
        return f.p(*(o+d*h+(.162-.19*h)*(lateral*math.cos(t)+[0,0,math.sin(t)])))
    for j in range(9):
        lo = 0
        for hi, finish in ((.21,'red'),(.31,'white'),(.44,'red'),(.52,'white'),(.645,'red')):
            ring = [point(j,lo),point(j+1,lo),point(j+1,hi),point(j,hi)]
            f.m.quad(ring,finish,ring[0]-f.p(*(o+d*lo)))
            lo = hi
        f.m.quad([point(j,lo),point(j+1,lo),f.p(*(o+d*lo))],'char',f.r@d)


def first_aid(f):
    f.box((0,.16,0),(.52,.32,.34),'dust')
    f.box((0,.28,0),(.535,.036,.36),'trim')
    for w,h in ((.065,.18),(.18,.065)):
        f.box((0,.15,.174 if h>.1 else .176),(w,h,.007),'red')
    for x in (-.19,.19):
        f.box((x,.27,.185),(.047,.096,.022),'metal')
    f.box((0,.344,0),(.202,.047,.055),'rubber')


def triage(m, y):
    m.group('Props54Triage',(-47.36,y,-142.17))
    f = Frame(m,(-47.36,y,-142.17),-23)
    # Vacated wheeled stretcher with folded blanket and loose restraints.
    for s in (-1,1):
        for x in (-.79,.79):
            f.tube((x,.1,s*.27-.033),(x,.1,s*.27+.033),.10,'rubber',10)
            f.tube((x,.1,s*.27-.041),(x,.1,s*.27+.041),.05,'chrome')
            f.box((x,.167,s*.27),(.066,.134,.088),'metal')
            f.beam((x,.23,.265*s),(-x*.68,.766,.265*s),.054,.042,'chrome')
        f.box((0,.239,.27*s),(1.81,.067,.069),'amber')
        for x in (-.54,-.06,.54):
            f.tube((x,.77,s*.364),(x,1.08,s*.364),.022,'metal')
        f.tube((-.54,1.08,s*.364),(.54,1.08,s*.364),.031,'chrome')
        f.box((0,.808,s*.36),(1.99,.075,.029),'amber')
    f.box((0,.78,0),(2.09,.098,.72),'trim')
    f.box((0,.877,0),(1.98,.106,.682),'ivory')
    f.box((.725,.983,0),(.395,.115,.567),'white')
    f.box((-.265,.967,0),(.885,.078,.684),'green')
    f.box((-.236,1.026,.024),(.792,.049,.613),'blue')
    for x in (-.56,.09):
        f.box((x,1.056,0),(.077,.013,.723),'char')
        f.box((x,.884,.356),(.077,.346,.031),'rubber')
    m.collision(f.p(0,.516,0),(2.06,1.032,.74),f.yaw)
    barrier(Frame(m,(-49.6,y,-141.23),30),'TRIAGE   07',1.92)
    first_aid(Frame(m,(-45.98,y,-141.11),27))
    cone(Frame(m,(-45.41,y,-141.12),18),True)
    cone(Frame(m,(-48.59,y,-140.61),8))


def market(m, y):
    m.group('Props54Market',(-24.5,y,-101.86))
    f = Frame(m,(-24.5,y,-101.86),166)
    barrier(f,'SOLD OUT',1.89,'navy')
    cone(Frame(m,(-23.12,y,-101.52),28))
    c = Frame(m,(-26.72,y,-102.31),3)
    cone(c)
    cordon(m,f.p(.91,.94,.108),c.p(0,.557,0),.154)
    window = Frame(m,(-24.38,y,-100.297),180)
    for j,(h,lift) in enumerate(((.72,.24),(1.14,-.21),(1.999,.11))):
        window.beam((-1.113,h,0),(1.113,h+lift,0),.16,.051,'wood' if j!=1 else 'dust')
        for s in (-1,1):
            window.box((s*1.058,h+lift*(.5+s*.474),.033),(.031,.031,.019),'rust')
    # Abandoned produce crate and tins.
    b = Frame(m,(-24.94,y,-102.55),24)
    b.box((0,.023,0),(.574,.046,.415),'wood')
    for s in (-1,1):
        b.box((s*.268,.16,0),(.037,.32,.398),'wood')
        for h in (.086,.224):
            b.box((0,h,s*.204),(.57,.095,.027),'dust')
    for x,z,k in [(-.127,0,'amber'),(.123,.055,'green'),(.478,.241,'red'),(.716,.031,'green')]:
        t=.046 if x<.2 else 0
        b.tube((x,t,z),(x,t+.19,z),.071,k,8)
        b.tube((x,t+.19,z),(x,t+.201,z),.072,'metal',8)


def spill(m, y):
    m.group('Props54Spill',(-37.53,y,-66.5))
    f = Frame(m,(-37.53,y,-66.5),-121)
    f.box((0,.046,0),(.73,.092,1.13),'green')
    f.box((0,.663,0),(.73,.074,1.13),'green')
    f.box((0,.35,-.552),(.735,.70,.057),'green')
    for s in (-1,1):
        f.box((s*.335,.351,0),(.061,.697,1.13),'green')
        f.box((s*.36,.364,.48),(.068,.722,.077),'trim')
        f.tube((s*.37,.124,-.545),(s*.423,.124,-.545),.124,'rubber',10)
        for z in (-.31,.17):
            f.box((s*.373,.355,z),(.024,.562,.039),'green')
    f.box((0,.615,0),(.614,.032,.923),'char')
    f.box((0,.698,.49),(.772,.044,.097),'trim')
    f.beam((-.35,.052,.561),(-.872,.042,1.047),.067,.693,'green',(1,0,1))
    f.box((0,.704,0),(.572,.016,.412),'yellow')
    m.collision(f.p(0,.35,0),(.74,.70,1.13),f.yaw)
    for x,z in [(-.17,.75),(.16,.95),(.034,1.43),(.65,.92)]:
        f.tube((x,.058,z),(x+.071,.058,z+.172),.058,'metal')
        f.tube((x+.012,.058,z+.029),(x+.051,.058,z+.124),.059,'red' if x>0 else 'blue')
    barrier(Frame(m,(-36.14,y,-65.35),214),'KEEP OUT',1.82)
    cone(Frame(m,(-36.64,y,-66.27),126),True)


def meridian(m,y):
    m.group('Props54Meridian',(-3,y,23.08))
    a = Frame(m,(-2.07,y,23.074),171)
    b = Frame(m,(-5.01,y,23.122),190)
    barrier(a,'CHECK IN',1.79,'navy')
    barrier(b,'CLOSED',1.54)
    cordon(m,a.p(.823,.878,.118),b.p(-.682,.74,.141),.229)
    cordon(m,a.p(.823,.723,.118),b.p(-.682,1.0,.141),.188)
    first_aid(Frame(m,(-3.59,y,22.838),147))
    cone(Frame(m,(-.893,y,22.915),32))
    cone(Frame(m,(-4.66,y,22.744),-3),True)


def station(m,y):
    m.group('Props54Station',(147.5,y,13.5))
    for x,z,yaw,h,k in [(147.51,12.42,-78,.73,'red'),(147.79,12.956,-116,.538,'dust'),
                        (147.55,14.927,-65,.695,'blue')]:
        f = Frame(m,(x,y,z),yaw)
        f.box((0,.062+h/2,0),(.465,h,.316),k,True)
        f.box((0,h*.5+.062,0),(.474,h+.008,.033),'trim')
        for s in (-1,1):
            f.box((s*.173,.045,0),(.072,.09,.126),'rubber')
            f.box((s*.11,h+.144,-.104),(.019,.19,.023),'metal')
            f.box((s*.138,h*.5+.062,.164),(.032,h,.018),'char')
        f.box((0,h+.24,-.104),(.249,.04,.045),'rubber')
        f.box((.123,h+.023,.178),(.075,.158,.014),'ivory')
    # Half unpacked suitcase lying open on the platform.
    f = Frame(m,(147.546,y,13.928),-82)
    f.box((0,.073,0),(.747,.146,.508),'blue')
    f.box((0,.145,0),(.762,.026,.517),'trim')
    f.box((0,.173,0),(.698,.045,.461),'ivory')
    f.box((-.146,.236,.031),(.32,.09,.41),'red')
    f.box((.149,.22,.002),(.217,.074,.31),'green')
    f.beam((0,.15,-.228),(0,.625,-.366),.068,.746,'blue',(1,0,0))
    f.beam((0,.186,-.203),(0,.57,-.316),.061,.676,'dust',(1,0,0))
    m.collision(f.p(0,.147,0),(.74,.294,.53),f.yaw)


def cafe(m,y):
    m.group('Props54Cafe',(-71,y,3.12))
    f = Frame(m,(-71,y,2.787))
    for j,(a,b) in enumerate([(.639,1.188),(1.097,.532),(1.768,1.987),(2.288,1.185)]):
        z = j*.061
        f.beam((-3.336,a,z),(3.323,b,z),.205,.054,'wood' if j%2==0 else 'dust')
        for x in (-3.19,-1.03,1.051,3.172):
            f.box((x,a+(b-a)*(x+3.336)/6.659,z+.033),(.035,.035,.021),'rust')
    f.box((-.51,1.934,.221),(1.554,.528,.051),'metal')
    m.sign(f.p(-.51,1.934,.251),1.51,.485,'SEALED',0,'red')
    cordon(m,f.p(-3.22,1.11,.224),f.p(3.167,1.747,.22),.31)
    # Sidewalk dining abruptly vacated, one chair on its back.
    c = Frame(m,(-75.149,y,3.715),28)
    c.tube((0,0,0),(0,.063,0),.314,'trim',12)
    c.tube((0,.061,0),(0,.767,0),.045,'metal')
    c.tube((0,.756,0),(0,.797,0),.435,'wood',16)
    c.tube((.089,.797,0),(.089,.974,0),.064,'ivory',8)
    c.tube((.089,.974,0),(.089,.997,0),.069,'trim',8)
    m.collision(c.p(0,.393,0),(.74,.786,.74),c.yaw)
    c = Frame(m,(-74.067,y,3.941),-24)
    for s in (-1,1):
        c.tube((.493,.023,s*.219),(-.46,.023,s*.219),.023,'trim')
        c.tube((.493,.433,s*.219),(.024,.433,s*.219),.023,'trim')
        c.tube((.029,.024,s*.219),(.029,.432,s*.219),.025,'trim')
    for x in (-.38,-.246):
        c.box((x,.049,0),(.097,.052,.472),'wood')
    c.box((0,.244,0),(.057,.447,.476),'wood')
    cone(Frame(m,(-68.11,y,3.456),18))


def build(m,scene):
    # Ground heights captured from the active slabs, including the raised check-in step.
    triage(m,.115)
    market(m,.18)
    spill(m,.1155)
    meridian(m,.2)
    station(m,.1675)
    cafe(m,.1155)

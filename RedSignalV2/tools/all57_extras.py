"""Secondary review of every evacuation trail and both service lanes."""
from geometry import Model,orient,xyz
from studio_v2 import read,write,D
from ultra_views import data
import ultra_traffic as streets
import round56_incidents as fleet
import apron_qa
from outbreak_props import Frame
from outbreak_shopfronts import floor_sheet,sheet
import numpy as np, random
from collections import Counter

def trail_check(scene):
    roads=data()[1]
    groups,_,issues=fleet.calculate(scene)
    assert not issues
    obs=[]
    for c in sum(groups,[]):
        mid,rot,half,pts=streets._sample(c)
        obs.append(('car',mid,(rot*half).T))
        if c['door']:
            z,h=(.55,1.07) if c['kind']=='van' else (.25,.765)
            obs.append(('door',mid+rot@[1.35*c['door'],z],(rot*[.336,h]).T))
    for k,c,h in streets._reservations(roads):obs.append(('landing',c,np.diag(h)))
    for path in streets._paths():
        for a,b in zip(path,path[1:]):
            obs.append(('route',np.mean([a,b],axis=0),np.array([np.subtract(a,b)/2])))
    wear=read('all57_wear')
    report={};minimum={}
    for name,x,z in wear['props']:
        mid=np.array([x,z])
        half=np.array([.256,.573])
        rot=orient(90 if roads[name].axis=='X' else 0)[::2,::2]
        report[name]={}
        for k,c,h in obs:
            margin=round(streets._separation(mid,rot,half,c,h),4)
            report[name][k]=min(margin,report[name].get(k,1e5))
            minimum[k]=min(margin,minimum.get(k,1e5))
    return dict(placements=report,min_clearance_m=minimum,types=dict(Counter(p[-1] for p in wear['patches'])),
                roads=len(set(p[0] for p in wear['patches'])))
def alley(m,scene):
    # The west dental office faces the main street. Its service door faces
    # the back lane. Keep a 2.2 m clear path down the middle of each alley.
    src=apron_qa.setup(scene)
    for j,cx in enumerate([-78,-64]):
        pts=[[x,z] for x in np.linspace(cx-1.365,cx+1.365,15) for z in np.linspace(-40.84,-29.16,39)]
        ht=apron_qa.floors(src,np.array(pts))
        assert np.ptp(ht)<.002 and .08<ht[0]<.256
        base=ht[0]
        rng=random.Random(723+j)
        s=1 if j==0 else -1
        f=Frame(m,(cx-1.4*s,base,-38.97+j*1.79),90*s)
        f.box((0,1.229,.036),(1.499,2.458,.069),'dirtyMetal')
        sheet(f,0,1.203,.079,1.36,2.297,'dirtyBlue' if j==0 else 'dirtyGreen')
        sheet(f,0,1.773,.086,.987,.662,'crackedBay' if j==0 else 'vents')
        sheet(f,.217,1.103,.091,.257,.375,'notice' if j==0 else 'ticket',-.094,True)
        for u in (-.676,.676):f.box((u,1.197,.114),(.048,2.375,.095),'metal')
        f.box((-.499,1.03,.133),(.174,.058,.123),'chrome')
        f.box((0,2.563,.259),(1.82,.102,.528),'dirtyMetal')
        f.box((0,2.517,.308),(.582,.061,.121),'ivory')
        for t in (-.68,.68):f.beam((t,2.318,.068),(t,2.522,.405),.049,.059,'dark',(1,0,0))
        for u in (-.59,-.22,.09,.38):
            f.m.quad([f.p(u,.672,.083),f.p(u+.034,.087,.083),f.p(u-.023,.139,.083)],'rust',f.r[:,2])
        # The source of the loose notices is always at the outer edge of the lane.
        t=-1.43*s
        f.box((t,.161,.202),(.668,.322,.382),'board')
        f.box((t,.324,.209),(.58,.023,.342),'dark')
        f.box((t,.346,.189),(.391,.052,.272),'dust')
        floor_sheet(f,t,.373,.187,-5,'letter',.315,.23)
        for i in range(16):
            u=t-rng.uniform(-.25,1.72)*s
            floor_sheet(f,u,.005+.00053*i,rng.uniform(.556,1.75),rng.uniform(-58,113),
                        rng.choice(['letter','notice','ticket','news']),rng.uniform(.088,.191),rng.uniform(.169,.279))
        # Service riser and damp streaks under a failed elbow opposite the entrance.
        g=Frame(m,(cx+1.4*s,base,-38.311+4*j),-90*s)
        g.tube((0,.423,.136),(0,6.822,.136),.081,'dirtyMetal',8)
        g.tube((0,6.822,.136),(0,6.954,.01),.08,'dirtyMetal',8)
        g.tube((0,.423,.136),(.081,.291,.266),.084,'rust',7)
        for h in (.631,2.515,5.633):g.box((0,h,.111),(.209,.078,.233),'char')
        for i in range(12):
            x=rng.gauss(0,.11)
            g.m.quad([g.p(x,rng.uniform(.626,1.661),.008),g.p(x-.074,.008,.008),
                      g.p(x+.139,.002,.008)],'scorched' if i%2 else 'rust',g.r[:,2])
        from all57_street import water
        water(Frame(m,g.p(.036,.0,.391),g.yaw),rng,1.376,.568)

def dock(m):
    # Existing shoreline barrier as the anchor. The walkway stays clear.
    import math
    for j,x in enumerate((-97.,132.)):
        m.group('Quay57'+str(j),(x,0,195.5))
        f=Frame(m,(x,0,195.5),180)
        # Quay marker, tri-colour closure board and retroreflective beacons.
        f.box((0,.722,.245),(5.39,.698,.07),'dirtyMetal')
        sheet(f,0,.72,.285,5.28,.581,'warning')
        for side in (-1,1):
            f.box((side*2.52,1.364,.094),(.134,.34,.161),'dirtyMetal')
            f.box((side*2.52,1.574,.094),(.127,.143,.154),'amber')
        u=4.26 if j else -4.26
        f.box((u,.719,.234),(1.244,.932,.047),'dirtyBlue')
        for du in (-.459,.459):
            f.box((u+du,.714,.261),(.057,.903,.069),'dirtyWhite')
        def at(i,r):
            a=math.tau*i/16
            return f.p(u+math.sin(a)*r,.749+math.cos(a)*r,.369)
        for i in range(16):
            key='ivory' if i%4==1 else 'dirtyRed'
            f.m.quad([at(i,.435),at(i,.267),at(i+1,.267),at(i+1,.435)],key,f.r[:,2])
            for rad in (.267,.435):
                p,q=at(i,rad),at(i+1,rad)
                f.m.quad([p,q,q+[0,0,.11],p+[0,0,.11]][::1 if rad>.3 else -1],key)
        for k in range(2):
            f.box((u+.16*(k*2-1),1.117,.334),(.058,.23,.152),'trim')
        # Set the chevrons on the existing parapet, not across the road.
        for side in (-1,1):
            for t in (7,9,11):
                a=side*t
                for b in (-1,1):
                    f.m.quad([f.p(a+dx*side,.725+b*dy,.235)
                              for dx,dy in [(.34,.294),(-.035,0),(.193,0),(.568,.294)]],
                             'dirtyGold',f.r[:,2])
        for i in range(3):
            g=Frame(m,(x+.68*i,.012,186.98+i*.84),9*i-25)
            floor_sheet(g,0,.006,0,17,['news','notice','ticket'][i],.22,.276)

def exchange(m,scene):
    # Exchange loading lane, M16. The utility covers stay inside the narrow
    # maintenance strip. The dropped post is on the wider side opposite.
    assets={e['name']:e for e in scene}
    def edge(name,sign):
        obj=assets['DQ '+name+' podium facade']
        return xyz(obj)[2]+sign*xyz(obj,'scale')[2]/2
    m.group('Exchange57',(62.,0.,-17.6))
    f=Frame(m,(61.37,.1155,edge('Telecom',-1)),180)
    g=Frame(m,(63.3,.208,edge('Freight House',1)))
    assert abs(f.o[2]+15.5275)<.001 and abs(g.o[2]+20.9725)<.001
    for i,h in enumerate([.99,1.268,.98]):
        u=.765*i
        f.box((u,.732,.11),(.746,1.454,.211),'dirtyMetal')
        sheet(f,u,.739,.218,.694,1.36,'dirtyBlue' if i==1 else 'dust')
        sheet(f,u,h,.222,.537,.131,'warning')
        sheet(f,u,.344,.223,.59,.401,'vents')
        f.box((u+.21,.727,.246),(.028,.184,.045),'char')
        if i!=1:
            f.tube((u,1.45,.119),(u,3.27,.119),.047,'metal',6)
            f.tube((u,3.27,.119),(u,3.377,0),.047,'dirtyMetal',6)
    f.box((.765,2.161,.033),(1.063,.746,.081),'trim')
    sheet(f,.765,2.168,.079,.842,.62,'notice',-.059)
    # Shipping window. Tape and envelope fragments lead to the returned mail.
    g.box((0,1.586,.048),(3.123,2.843,.103),'trim')
    sheet(g,0,1.599,.108,2.876,2.592,'crackedBay')
    sheet(g,.721,1.621,.122,.376,.559,'ticket',.109,True)
    for j in range(3):
        g.beam((-1.49,.423+.463*j,.154+j*.041),(1.45,1.219-j*.291,.154+j*.041),
               .176,.04,'wood' if j==1 else 'board')
    g.box((0,2.942,.289),(3.19,.177,.614),'dirtyMetal')
    g.box((0,2.909,.574),(3.223,.133,.093),'dirtyRed')
    for j in (-1,1):
        g.beam((1.476*j,2.46,.094),(1.476*j,2.849,.557),.045,.072,'dark',(1,0,0))
    for j in range(3):
        h=(.461,.331,.225)[j]
        box=Frame(m,(61.266+j*.738,.1155,-20.23+j*.272),27-j*29)
        box.box((0,.5*h,0),(.53,h,.382),'board')
        box.box((0,h+.003,0),(.09,.009,.386),'dust')
        sheet(box,.104,h*.612,.196,.171,.096,'ticket')
        floor_sheet(box,.107,h+.009,.044,28,'letter',.17,.178)
    r=random.Random(8712)
    for i in range(22):
        x,z=r.uniform(58.2,67),r.uniform(-19.058,-17.12)
        floor_sheet(Frame(m,(x,.1715,z)),0,.005+.00051*i,0,r.uniform(-122,129),
                    r.choice(['news','letter','ticket','notice']),.167,.234)
    from all57_street import water
    water(Frame(m,(65.171,.1715,-18.681),90),r,.733,2.176)


def build(scene):
    from all57_corners import atlas_uv
    m=Model()
    m.group('Service57',(-71,0,-35))
    alley(m,scene)
    dock(m)
    exchange(m,scene)
    assert all(not q['colliders'] for q in m.groups.values())
    m.save('RS57Lane',atlas_fn=lambda signs,path:atlas_uv())
    write('RS57Lane',[dict(q,material=read('RS57Finish_lib')['material']) for q in read('RS57Lane')])
if __name__=='__main__':
    s=read('all57_release')
    t=trail_check(s);print(t['min_clearance_m'],t['types'],flush=True)
    write('all57_trails',t)
    build(s)

"""Upper storeys above the canal work yards and the southern depots."""
POSES=[
 ('westway57',[-166.21,1.86,-17.9],[-36,176,0]),
 ('yard57',[-167.12,1.87,-21.19],[-45,14,0]),
 ('westSide57',[-144.2,3.24,-38.51],[-27,306,0]),
 ('westBack57',[-172.92,8.9,-50.02],[-6,25,0]),
 ('southcourt57',[-2.36,2.19,-137.85],[-25,109,0]),
 ('southBus57',[22.62,4.01,-132.14],[-28,187,0]),
 ('southPlant57',[66.81,6.73,-134.01],[-18,159,0]),
 ('southRear57',[78.62,9.22,-167.18],[-9,333,0]),
 ('southRail57',[151.43,8.27,-132.42],[-24,132,0]),
 ('westYard57',[-167.33,1.94,-48.93],[-31,170,0])]

import random
from geometry import xyz, orient
from outbreak_props import Frame
from outbreak_shopfronts import sheet


def spall(f,u,y,d,length,rng):
    # The oxidized edge of the sill leaves thin, tapering wash marks on the render.
    for j in range(7):
        a=u+rng.gauss(0,.087)
        w=rng.uniform(.014,.067)
        h=length*rng.uniform(.27,.99)
        f.m.quad([f.p(a+du,y+dy,d+.00067*j)
                  for du,dy in [(0,0),(w,0),(.001,-h)]],
                 rng.choice(['rust','cinder','scorched','chip','asphalt']),f.r[:,2])


def panel(f,x,y,w,kind,seed):
    # Pressed frame replaces a single facade panel and returns to the original wall.
    # Its top and bottom stop inside the existing continuous storey trims.
    rng=random.Random(seed)
    inner=w-.164
    dark='dirtyMetal' if seed%2 else 'trim'
    # Bury the back by 3 mm and return all four sides to the masonry.
    f.box((x,y+1.557,.007),(w,2.858,.020),'stainWall')
    sheet(f,x,y+1.573,.024,inner+.036,2.292,'char')
    sheet(f,x,y+1.573,.032,inner,2.242,
          {'crack':'crackedBay','boarded':'broken','blade':'glass','vent':'vents','shade':'crackedBay'}[kind])
    # Flashing and the lip under the sill give real depth even when seen from below.
    f.box((x,y+.429,.097),(w-.076,.065,.159),dark)
    sheet(f,x,y+.404,.179,w-.079,.032,'rust')
    spall(f,x+(1 if seed%2 else -1)*inner*.27,y+.409,.021,.252,rng)
    if kind=='crack':
        # Former blackout curtains drawn to one side.
        s=(-1 if seed%3==0 else 1)
        for i in range(3):
            u=x+s*(.449-.062*i)*inner
            sheet(f,u,y+1.569,.04+i*.005,.067*inner,2.158,
                  ['dust','dirtyWhite','dust'][i],.019*s)
        return
    if kind=='boarded':
        # Two mismatched plywood planks across the void, fixed into both jambs.
        for i,(left,right) in enumerate([(.781,2.146),(1.872,1.617),(.939,.771)]):
            a=(x-w*.466,y+left,.059+.041*i)
            b=(x+w*.466,y+right,.059+.041*i)
            f.beam(a,b,.196,.039,'board' if i!=1 else 'wood')
            for s in (-1,1):
                u=x+s*w*.414
                h=y+left+(right-left)*(.5+s*.434)
                sheet(f,u,h,.084+.041*i,.046,.043,'char')
        return
    # Thin sheet-metal construction, two-sided bent slats with separate leading edges.
    f.box((x,y+2.709,.149),(w-.082,.117,.257),dark)
    for s in (-1,1):
        sheet(f,x+s*inner*.477,y+1.57,.062,.059,2.201,'rust' if seed%2 else 'dirtyMetal')
    steps={'blade':8,'shade':4,'vent':10}[kind]
    slope=rng.choice((-1,1))
    for i in range(steps):
        a,b=x-inner*.48,x+inner*.48
        h=y+2.589-.218*i
        # Undamaged ends retain their proper seats. Loose slats stay attached on one side.
        torn=i==steps-1 and kind!='vent'
        bend=(.061 if kind=='vent' else .236) if i==steps-2 else .0
        drop=.732 if kind=='shade' else .343
        def pt(t,edge):
            arc=4*t*(1-t)*bend
            tip=(t if slope==1 else 1-t) if torn else 0.
            return f.p(a+(b-a)*t-tip*slope*.144,
                       h-.122*edge-drop*tip-.333*arc,.061+.119*edge+tip*.282+arc)
        for ta,tb in ([(0,.48),(.48,1)] if bend else [(0,1)]):
            corners=[pt(ta,0),pt(tb,0),pt(tb,1),pt(ta,1)]
            for s in (-1,1):
                f.m.quad(corners[::s],('dirtyMetal' if i%3 else 'trim') if s==1 else 'scorched')
            p,q=pt(ta,1),pt(tb,1)
            f.m.quad([p,q,q+[0,-.032,0],p+[0,-.032,0]],'rust' if torn else 'metal',f.r[:,2])
    if kind=='shade':
        # Missing vertical pull rod leaves its short control cord attached to the header.
        u=x+inner*.432*slope
        for a,b in [((u,2.699,.229),(u,1.873,.353)),((u,1.873,.353),(u+.059,1.161,.593))]:
            f.tube((a[0],a[1]+y,a[2]),(b[0],b[1]+y,b[2]),.013,'char',5)


# Entries are (azimuth, zero-based storey, bay index, repair). Front, rear and flank
# layouts are intentionally independent. Keep conspicuous damage local to one incident.
RUNS=[
 ('West terrace 5','WestOptics',[
     (0,1,4,'boarded'),(0,2,4,'crack'),(0,2,5,'shade'),(0,4,6,'crack'),
     (90,2,2,'vent'),(90,3,2,'blade'),(90,6,3,'crack'),
     (180,2,5,'crack'),(180,3,5,'blade'),(180,3,2,'shade'),
     (270,4,2,'crack')]),
 ('West terrace 6','WestCanal',[
     (180,1,5,'blade'),(180,2,5,'blade'),(180,2,4,'crack'),(180,3,3,'shade'),
     (270,1,2,'boarded'),(90,3,1,'crack'),(0,4,3,'vent')]),
 ('West terrace 4','WestPrint',[
     (0,2,4,'shade'),(0,3,4,'crack'),(0,1,6,'vent'),(90,2,2,'boarded'),
     (270,4,1,'crack'),(180,3,5,'crack')]),
 ('South bus works offices','SouthBus',[
     (0,1,3,'boarded'),(0,2,3,'crack'),(0,1,4,'shade'),(0,4,5,'vent'),
     (270,1,2,'blade'),(270,2,2,'crack'),(270,0,1,'crack'),
     (90,3,1,'shade'),(180,2,6,'crack')]),
 ('Municipal supply garage offices','SouthSupply',[
     (0,1,3,'vent'),(0,2,3,'blade'),(0,1,5,'crack'),(90,3,2,'crack'),
     (180,1,4,'boarded'),(180,2,4,'shade'),(180,2,5,'crack'),(270,4,1,'crack')]),
 ('Rail cart repair bays offices','SouthRail',[
     (0,2,3,'crack'),(0,2,4,'blade'),(270,1,2,'vent'),(270,2,2,'vent'),
     (180,3,3,'crack'),(90,4,1,'shade')])]


def build(m,scene):
    data={e['name']:e for e in scene}
    orig=set(m.groups)
    for row,(name,label,run) in enumerate(RUNS):
        e=data['UD '+name+' occupied floors']
        x,y,z=xyz(e)
        w,h,d=xyz(e,'scale')
        assert e['visible'] and e['ActiveSelf'] and xyz(e,'rotation') in ((0,0,0),(0,180,0))
        base=y-h/2
        m.group('Wall57'+label,(x,base+8,z))
        for j,(angle,level,index,kind) in enumerate(run):
            width,depth=(w,d) if angle%180==0 else (d,w)
            n=6  # confirmed across the entire width on both surveyed shells
            if angle%180==0:index-=2 if row<3 else 1
            pitch=width/n
            u=pitch*(index+.5-n*.5)
            assert abs(u)+pitch*.5<=width*.5+.001 and 3.12*(level+1)<=h
            f=Frame(m,orient(angle)[:,2]*depth/2+[x,base,z],angle)
            panel(f,u,3.12*level,pitch-.086,kind,74+row*701+j*123)
    added=set(m.groups)-orig
    assert len(added)==len(RUNS)
    assert sum(len(face)-2 for key in added for face,_,_ in m.faces[key])<=4000
    assert all(not m.groups[key]['colliders'] for key in added)
    return m

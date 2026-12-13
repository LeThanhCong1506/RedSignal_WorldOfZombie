"""Route-only extension to the existing outbreak atlas. World distances in metres."""
import math, random, sys
from collections import Counter,defaultdict
from unittest.mock import patch
import numpy as np
from geometry import Model,orient
from studio_v2 import read, write
from density58_plan import Survey,parts
from density58_ground import deck,paint,mark
from outbreak_props import Frame
from route60_path import PATHS,section,distance
from apron_qa import floors
from density58_motifs import draw,LABELS

def inventory():
    """Replay the same authored units measured in 58, now keeping their world positions."""
    import outbreak_ground as g, density58_inventory as old
    points=[]
    def add(x,z,k,n=1):
        points.append((float(x),float(z),k,n))
    # Capture accepted origins at draw time, after the original floor veto.
    def frame(m,pos,yaw):
        kind=sys._getframe(1).f_locals['kind']
        if kind!='shade':
            add(pos[0],pos[2],dict(stone='chip',shard='chip',leaf='paper',track='skid_strips',post='posts').get(kind,kind))
        return Frame(m,pos,yaw)
    with patch.object(g,'Frame',frame):
        g.build(Model(),read('outbreak_before'),read('RS54Outbreak_layout'))
    for x,z in [(-47.36,-142.17),(-24.5,-101.86),(-37.53,-66.5),(-3,23.08),(147.5,13.5),(-71,3.12),
                (9.04,-5.43),(-15.47,59.515),(8.65,66.95),(-26.92,-87.88),(-27.01,-86.61),(-67.24,-111.76),(-67.27,-111.82)]:
        add(x,z,'scenes')
    for x,z in [(-49.6,-141.23),(-45.41,-141.12),(-48.59,-140.61),(-24.5,-101.86),(-23.12,-101.52),
                (-26.72,-102.31),(-36.14,-65.35),(-36.64,-66.27),(-2.07,23.074),(-5.01,23.122),
                (-.893,22.915),(-4.66,22.744),(-68.11,3.456),(10.219,65.014)]:
        add(x,z,'posts')
    class SurveyModel(Model):
        def quad(self,pts,key,*args,**kwargs):
            caller=sys._getframe(1)
            name=caller.f_globals['__name__'],caller.f_code.co_name
            def record(k):
                x,_,z=np.mean(pts,axis=0)
                add(x,z,k)
            if name in {('side_wear','scatter'),('round56_east','spill'),('outbreak_shopfronts','shattered'),('outbreak_shelter','luggage')}:
                record('chip')
            if name==('side_wear','drain') and key=='slick' or name==('outbreak_backstage','_spill') and key=='slick':
                div=3 if name[1]=='drain' else 17
                number[name]+=1
                if number[name]%div==0:record('film')
            if name==('outbreak_backstage','_spill') and key!='slick':record('paper')
            if name in {('outbreak_shopfronts','floor_sheet'),('outbreak_shelter','sheet'),('outbreak_backstage','_bed')} and key in {'ticket','news','letter','notice'} and max(v[1] for v in pts)<.33:
                record('paper')
    number=Counter()
    for label,mods in [('outbreak_reopen',(old.side_wear,old.side_central,old.outbreak_backstage,old.outbreak_shelter,old.outbreak_shopfronts)),
                        ('district56_before',(old.round56_perimeter,old.round56_west,old.round56_east,old.round56_curb))]:
        m=SurveyModel()
        scene=read(label)
        for mod in mods:mod.build(m,scene)
    # Outlying street clusters and delivery lanes are outside this corridor.
    assert all(not section(q['pos']['x'],q['pos']['z']) for q in read('RS56District')+read('RS57Lane')
               if q['name'].startswith(('Curb56','P56','Traffic','Service57','Exchange57','Quay57')))
    for _,x,z,k in read('all57_wear')['patches']:
        add(x,z,dict(prop='scenes',rain='film',patch='repair',skid='skid_strips')[k],10 if k=='skid' else 1)
        if k=='prop':assert not section(x,z)
    first=True
    for _,x,z,w,d,yaw,k,_,y in read('density58_placements'):
        if k=='skid':
            add(x,z,'skid_strips',7 if first else 10)
            first=False
        else:add(x,z,k)
    for q in read('density58_sites'):add(q['x'],q['z'],'scenes' if q['index']<16 else 'posts')
    for j,c in enumerate(sum(read('density58_car_placements'),[]),73):
        if c['damage']>=2:
            x,y,z=Frame(None,(c['x'],0,c['z']),c['yaw']).p(.17*(-1 if j%2 else 1),0,1.214)
            add(x,z,'film')
    # Exclude the previous pavement now buried beneath the new raised zebra.
    points=[q for q in points if not (48<q[1]<56 and abs(q[0]+7)<2.93)]
    # 59 street-level delivery area, transfer chair, dispatch bags and broken queue.
    for x,z in [(-20.989,42.733),(-11.644,42.01),(10.939,65.81),(-8.45,62.18),(5.895,64.68),(11.19,69.59),(16.62,71.39)]:
        add(x,z,'scenes')
    for x,z,n in [(-20.30,42.721,4),(-11.99,43.045,4),(-7.81,62.64,7),(5.44,63.475,7),(13.01,68.83,7),(14.868,72.1,7)]:
        add(x,z,'paper',n)
    for i in range(5):add(-4.44+i*1.13,60.378,'posts')
    for i in range(2):add(-14.48+.36*i,41.897+.537*i,'film')
    counts={k:Counter() for k in ('AB','BC','CD')}
    for x,z,k,n in points:
        seg=section(x,z)
        if seg:counts[seg][k]+=n
    return counts,points


def survey(scene,cars):
    s=Survey(scene)
    s.paths=[(np.mean([a,b],axis=0),np.array([np.subtract(a,b)/2])) for path in PATHS for a,b in zip(path,path[1:])]
    s.parts.extend(p for c in cars for p in parts(c))
    s.exclusions.append(('M12',np.array([-7.,52.]),np.array([3.94,4.6])))
    s.old.extend((a['x'],a['z'],1.28) for a in read('density58_sites'))
    return s

roads={'AB':('V17','M33'),'BC':('M06','M09','M10','M11','M01','M15'),'CD':('M12',)}
def sites(s,points):
    intended=[
        ('AB',0,-48,-141),('AB',8,-44,-122),('AB',19,-35,-136),('AB',23,-44,-113),('AB',25,-49,-90),
        ('BC',5,-20,-78),('BC',11,-32,-51),('BC',22,-39,-76),('BC',24,-47,-58),
        ('BC',28,-42,-39),('BC',20,-24,-47),('BC',17,-48,-9),('BC',26,-42,11),('BC',18,-5,13),
        ('CD',15,-12,56),('CD',1,7,60),('CD',7,14,59),('CD',14,6,67),('CD',16,-2,54),('CD',21,-22,50)]
    pool=[('CD','Park',3.1,66.53,90),('CD','Park',7.58,65.06,90),('CD','Park',11.08,73.64,0),
          ('CD','Park',16.8,69.07,0),('CD','Park',-2.42,66.80,90),('CD','Park',-10.33,59.02,0)]
    pool.extend(('AB','M33',-46.88,z,0) for z in range(-99,-86))
    pool.extend(('AB','M35',x,z,0) for x in (-44.49,-46.26,-50.06) for z in range(-127,-110,2))
    for seg,names in roads.items():
        for n in names:
            r=s.roads[n]
            for t in np.arange(r.start+2,r.end-2,.694):
                for d in (1,-1):
                    x,z,a=s.point(n,t,d,.548)
                    if section(x,z)==seg and s.along(n,x,z,1.22):pool.append((seg,n,x,z,a))
    grid=np.array([[x,z]+np.array(orient(a)[::2,::2])@[u,v] for seg,n,x,z,a in pool for u in np.linspace(-.39,.39,5) for v in np.linspace(-1.12,1.12,9)])
    levels=floors(s.floor,grid).reshape(-1,45)
    placed=[]
    for seg,j,tx,tz in intended:
        score=[]
        for (zone,n,x,z,a),h in zip(pool,levels):
            if seg!=zone or np.ptp(h)>.0005 or not np.isfinite(h).all() or not .011<h[0]<.186:continue
            if any(math.hypot(x-q['x'],z-q['z'])<3.27 for q in placed):continue
            if any(math.hypot(x-u,z-v)<2.37 for u,v,k,_ in points if k in ('posts','scenes')):continue
            if n=='Park' and j>=16:continue
            score.append((math.hypot(x-tx,z-tz),x,z,n,a,round(float(h[0]),6)))
        for _,x,z,n,a,y in sorted(score):
            clear=s.clear(x,z,a)
            if clear is None:continue
            placed.append(dict(index=j,x=round(x,5),z=round(z,5),y=y,yaw=a,road=n,clearance=clear,section=seg))
            break
        else:raise RuntimeError(('missing site',seg,j,[(q['index'],q['x'],q['z']) for q in placed]))
    return placed



def uncovered(s,accepted):
    loose=[(i,a[1],a[2],math.hypot(a[3],a[4])*.5) for i,(a,_) in enumerate(accepted) if a[6] in ('paper','chip','trim','file')]
    if not loose:return accepted
    ids,x,z,h=np.array(loose).T
    keep=np.ones(len(accepted),bool)
    for _,_,_,c,r,b in s.floor[0]+s.floor[1]:
        e=abs(r)@b
        if c[1]+e[1]<.192 or c[1]-e[1]>.2:continue
        inside=(abs(x-c[0])<h+e[0])&(abs(z-c[2])<h+e[2])
        keep[ids[inside].astype(int)]=False
    return [item for item,ok in zip(accepted,keep) if ok]

def generate(s,scene,places,cars,points,base):
    rng=random.Random(60753)
    shapes=[]
    def wind(n,x,z,a,zone,num):
        for _ in range(num):
            t=rng.random()**1.38*3.06
            u,_,v=orient(a)@[rng.gauss(0,.38+.22*t),0,t]
            if section(x+u,z+v) is None:continue
            k=rng.choices(('chip','paper','trim','file'),(43,46,6,5))[0]
            w={'chip':rng.uniform(.066,.184),'paper':rng.uniform(.161,.255),'trim':.079,'file':.346}[k]
            d={'chip':rng.uniform(.115,.264),'paper':w*1.38,'trim':.49,'file':.42}[k]
            shapes.append([n,float(x+u),float(z+v),w,d,rng.uniform(-177,178),k,zone])
    for q in places:
        for side in (-1,1):
            x,_,z=orient(q['yaw'])@[.23,0,side*1.22]
            wind(q['road'],q['x']+x,q['z']+z,q['yaw']+(180 if side==-1 else 0)+rng.uniform(-29,29),'supply',53)
    for q in cars:
        for side in (-1,1):
            x,_,z=orient(q['yaw'])@[rng.choice([-1,1])*.93,0,side*2.152]
            wind(q['road'],q['x']+x,q['z']+z,q['yaw']+(180 if side==-1 else 0)+rng.uniform(-45,45),'wreck',83)
    for n,x,z,a in [('Park',-6.1,61.65,89),('Park',3.96,63.71,92),('Park',13.23,66.4,6),('Park',15.21,72,175),
                    ('M04',-14,46.3,88),('M33',-47.18,-98,-8),('Market',-23.9,-103.5,-95),
                    ('M40',-29.27,-33,7),('M42',-24.7,-11.6,20),('M06',-41,-71,172),('M11',-30.3,7.07,94)]:
        wind(n,x,z,a,'exit',64)
    for seg,names in roads.items():
        for n in names:
            r=s.roads[n]
            for t in np.arange(r.start+2,r.end-2,.88):
                if section(*r.xz(t,r.center)) is None:continue
                for side in (-1,1):
                    a=0 if r.axis=='Z' else 90
                    for k,w,d,o in [('skid',1.74,rng.uniform(2.53,3.8),r.width*.237),
                      ('film',rng.uniform(.48,1.03),rng.uniform(.81,2.09),rng.uniform(.73,1.36)),
                      ('repair',rng.uniform(.73,1.26),rng.uniform(1.,2.1),r.width*.281)]:
                        if r.width<5 and k=='skid':continue
                        x,z,_=s.point(n,t,side,o)
                        if not section(x,z) or not s.along(n,x,z,1):continue
                        shapes.append([n,x,z,w,d,a+rng.uniform(-1,1),k,'street'])
    rng.shuffle(shapes)
    for q in places:s.parts.append((np.array([q['x'],q['z']]),(orient(q['yaw'])[::2,::2]*[.39,1.12]).T))
    accepted,n=deck(s,shapes,paint(scene))
    # Remove loose debris hidden below planters, stalls and traffic barriers.
    # Tyre strips and stains can continue underneath a car.
    accepted=uncovered(s,accepted)
    sums=sum((Counter(v) for v in base.values()),Counter())
    goals={k:int(v*.4+.5) for k,v in sums.items()}
    counts=Counter()
    seen=[(x,z,1.49 if k=='film' else 2.) for x,z,k,_ in points if k in ('film','repair','skid_strips')]
    cells=defaultdict(list)
    for x,z,k,_ in points:
        if k in ('chip','paper','file','trim'):cells[math.floor(x),math.floor(z)].append((x,z,.061 if k=='chip' else .124))
    chosen=[]
    tally=defaultdict(Counter)
    def take(row,balanced):
        item,y=row
        name,x,z,w,d,a,k,zone=item
        seg=section(x,z)
        key='skid_strips' if k=='skid' else k
        left=goals[key]-counts[key]
        if not left or y>.191:return
        if balanced and tally[seg][key]>=round(.4*base[seg].get(key,0)):return
        if zone=='street':
            if any(math.hypot(x-u,z-v)<.51*(d+b)+.075 for u,v,b in seen if abs(x-u)<5):return
            seen.append((x,z,d))
        else:
            if name=='Park' and (abs(z-62.45)<.7 or abs(x-14)<.63):return
            i,j=math.floor(x),math.floor(z)
            radius=dict(chip=.075,paper=.126,trim=.219,file=.25)[k]
            if any((x-u)**2+(z-v)**2<(r+radius)**2 for xx in range(i-1,i+2) for zz in range(j-1,j+2) for u,v,r in cells[xx,zz]):return
            cells[i,j].append((x,z,radius))
        num=min(10,left) if k=='skid' else 1
        counts[key]+=num;tally[seg][key]+=num
        chosen.append([*item,y])
    for balanced in (True,False):
        for row in accepted:take(row,balanced)
    for q in places:
        k='posts' if q['index']>=16 else 'scenes'
        counts[k]+=1;tally[q['section']][k]+=1
    assert counts==goals,(counts,goals)
    return dict(rows=chosen,sites=places,counts=dict(before=sums,added=counts,after=sums+counts),
                coverage=dict(before=base,added=tally),probes=n)

def plan(scene,cars):
    base,points=inventory()
    s=survey(scene,cars)
    found=sites(s,points)
    return generate(s,scene,found,cars,points,base)


def build(m,plan):
    """One shared static material for four short cell batches, no physics per shard."""
    def start(x,z):
        key=section(x,z)
        if key=='BC':key='BCS' if z<-36 else 'BCN'
        m.group('Curbs60'+key,dict(AB=(-40,0,-115),BCS=(-31,0,-60),BCN=(-26,0,0),CD=(-1,0,54))[key])
    seen=Counter()
    rng=random.Random(74163)
    for q in plan['sites']:
        x,y,z=q['x'],q['y'],q['z']
        start(x,z)
        draw(Frame(m,(x,y,z),q['yaw']),q['index'],random.Random(60514+q['index']))
    for n,x,z,w,d,yaw,k,zone,y in plan['rows']:
        start(x,z)
        f=Frame(m,(x,y,z),yaw)
        if k=='skid':
            # End each pair with smaller fragments as the tyres leave the brakes.
            left=plan['counts']['added']['skid_strips']-seen['skid_strips']
            bias=rng.uniform(-.089,.089)
            for i in range(min(10,left)):
                side=(-1,1)[i%2]
                j=i//2
                a=side*.316+bias*(j/4)**2
                b=-.48+.188*j
                m.quad([f.p(w*(a+u),.0067,d*(b+v)) for u,v in [(-.044,0),(-.041,.178),(.038,.178),(.046,0)]],
                       'rub' if j<3 else 'cinder',(0,1,0))
                seen['skid_strips']+=1
        else:
            mark(f,k,w,d,seen[k],rng)
            seen[k]+=1
    assert all(seen[k]==v for k,v in plan['counts']['added'].items() if k not in ('scenes','posts'))

def check(scene,cars,plan):
    s=survey(scene,cars)
    levels=[]
    checks=[]
    for q in plan['sites']:
        x,z,a=q['x'],q['z'],q['yaw']
        assert section(x,z)==q['section']
        clearance=s.clear(x,z,a)
        assert clearance,q
        checks.append(clearance)
        grid=np.array([[x,z]+orient(a)[::2,::2]@[u,v] for u in np.linspace(-.39,.39,5) for v in np.linspace(-1.12,1.12,9)])
        levels.append(grid)
    vals=floors(s.floor,np.concatenate(levels)).reshape(-1,45)
    assert max(abs(vals-np.array([q['y'] for q in plan['sites']])[:,None]).ravel())<.00055
    for q in plan['sites']:
        s.parts.append((np.array([q['x'],q['z']]),(orient(q['yaw'])[::2,::2]*[.39,1.12]).T))
    rows,n=deck(s,[q[:-1] for q in plan['rows']],paint(scene))
    assert [[*q,y] for q,y in rows]==plan['rows']
    assert len(uncovered(s,rows))==len(rows)
    assert all(section(q[1],q[2]) for q in plan['rows'])
    counts=plan['counts']
    for k,v in counts['before'].items():
        assert counts['after'][k]==v+counts['added'][k]==v+int(.4*v+.5)
    return dict(ground_samples=n,prop_samples=int(vals.size),min_clearances={k:min(c[k] for c in checks) for k in checks[0]})

if __name__=='__main__':
    scene=read('route60_before')
    cars=sum(read('route60_car_placements'),[])
    q=plan(scene,cars)
    print(q['counts'],check(scene,cars,q))
    m=Model()
    build(m,q)
    print({k:sum(len(p)-2 for p,_,_ in faces) for k,faces in m.faces.items()})
    assert not m.signs and all(not g['colliders'] for g in m.groups.values())
    write('route60_decor',q)

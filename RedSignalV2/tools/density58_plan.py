"""Find level, clear curb footprints and keep a separate guard around crossings and story routes."""
import gzip, json,math,random
import numpy as np
import navigation as nav
from geometry import orient,xyz
from studio_v2 import read,write
from ultra_views import data
import ultra_traffic as lanes
from apron_qa import floors
from verify_roads import surface_ok
from round56_curb import SITES
from outbreak_ground import POSTS
from round56_incidents import calculate as vehicles

# Road, preferred station along it, preferred side relative to axis, nearby fallback.
TARGETS=[
 ('V04',-59,1,'V34'),('M11',11,-1,'M12'),('M06',-27,1,'M05'),('V26',-157,-1,'V24'),
 ('V33',132,1,'V31'),('M09',-61,1,'V20'),('M18',-117,1,'M21'),('M10',-15,1,'M19'),
 ('M22',118,-1,'M24'),('V23',123,1,'V25'),('V11',-111,-1,'V19'),
 ('V17',-53,-1,'V18'),('M07',70,-1,'M14'),('M12',23,1,'M13'),
 ('V01',-85,-1,'V22'),('V12',142,1,'V14'),
 ('V04',-68,-1,'V32'),('M10',-4,-1,'M07'),('M06',-66,1,'M05'),
 ('V08',80,1,'V07'),('M11',25,1,'M12'),('M18',-129,-1,'M19'),
 ('V23',135,-1,'M08'),('V11',-120,1,'V19'),('M09',-70,-1,'M07'),
 ('M22',127,1,'M25'),('V28',-161,1,'V30'),('M06',-18,-1,'M01'),('V02',-117,-1,'V21e')]

def parts(c):
    mid,rot,half,_=lanes._sample(c)
    yield mid,(rot*half).T
    if c['door']:
        z,h=(.55,1.07) if c['kind']=='van' else (.25,.765)
        yield mid+rot@[1.35*c['door'],z],(rot*[.336,h]).T

class Survey:
    def __init__(self,scene):
        self.roads=data()[1]
        self.exclusions=list(lanes._reservations(self.roads))
        with gzip.open(nav.QA/'MoiNoiDuongVaVia/hinh-hoc-kiem-chung.json.gz') as f:
            archive=json.load(f)
        live={e['id']:e for e in nav.active_list(scene)}
        match={i:s for i,s in archive['surfaces'].items() if surface_ok(s,live.get(i))}
        boxes,vis,preset,planes,*_=nav.collect(live.values(),match)
        self.floor=(boxes,preset,planes)
        self.blocks=list(lanes._obstacles(live.values(),boxes,vis,preset))
        self.routes=lanes._paths()+[[(-46.5,-132),(-46.5,-81.6)]]
        self.paths=[(np.mean([a,b],axis=0),np.array([np.subtract(a,b)/2])) for path in self.routes for a,b in zip(path,path[1:])]
        self.previous=vehicles(scene)[0]
        self.current=read('density58_car_placements')
        self.cars=sum(self.previous+self.current,[])
        self.parts=[p for c in self.cars for p in parts(c)]
        self.old=[]
        for n,x,z in read('all57_wear')['props']:self.old.append((x,z,1.2))
        for n,side,gap,*_ in SITES:
            road=self.roads[n]
            off=side if road.axis=='Z' else -side
            self.old.append((*road.xz(road.start+gap,road.center+off*(road.width/2-.35)),2.2))
        for x,z,_,kind in POSTS:self.old.append((x,z,1.24 if isinstance(kind,str) else .75))
        self.fixed=np.array([p for _,p,_,_ in self.blocks])
        self.extent=np.array([h for _,_,_,h in self.blocks])
    def clear(self,x,z,yaw):
        mid=np.array([x,z]);r=orient(yaw)[::2,::2];h=np.array([.39,1.12])
        def gap(c,v):return lanes._separation(mid,r,h,c,v)
        query=np.where(np.all(abs(self.fixed-mid)<self.extent+2,axis=1))[0]
        nearby=[(self.blocks[j][1],self.blocks[j][2]) for j in query]
        result=dict()
        for key,obstacles,margin in [('built',nearby,.12),('vehicle',self.parts,.24),
                                     ('route',self.paths,1.45),('crossing',[(c,np.diag(k)) for _,c,k in self.exclusions],.85)]:
            val=min((gap(c,v) for c,v in obstacles if np.all(abs(mid-c)<abs(v).sum(axis=0)+5)),default=5.)
            if val<margin:return None
            result[key]=round(val,4)
        if any((x-a)**2+(z-b)**2<(m+1.47)**2 for a,b,m in self.old):return None
        return result
    def point(self,n,t,side,offset=.526):
        q=self.roads[n]
        x,z=q.xz(t,q.center+side*(q.width/2-offset))
        yaw=(180 if side>0 else 0) if q.axis=='Z' else (90 if side>0 else 270)
        return float(x),float(z),yaw
    def along(self,route,x,z,buffer):
        for n,q in self.roads.items():
            if q.axis==self.roads[route].axis or n=='M35':continue
            t,l=q.xz(x,z)
            if q.start-buffer<t<q.end+buffer and abs(l-q.center)<q.width/2+buffer:return False
        return True

def sites(s):
    pool=[]
    for i,(name,t0,side,spare) in enumerate(TARGETS):
        for n in (name,spare):
            road=s.roads[n]
            t=t0 if n==name else road.start+min(13,.45*(road.end-road.start))
            for dist in range(24):
                for o in (1,-1) if dist else (1,):
                    p=t+o*1.07*dist
                    if p<road.start+3.4 or p>road.end-3.4:continue
                    for direction in (side,-side):
                        x,z,yaw=s.point(n,p,direction)
                        if not s.along(n,x,z,1.67):continue
                        pool.append((i,n,x,z,yaw,dist+2.3*(direction!=side)+21*(n!=name)))
    pattern=np.array([[a,b] for a in np.linspace(-.392,.392,5) for b in np.linspace(-1.122,1.122,9)])
    points=np.concatenate([pattern@orient(yaw)[::2,::2].T+[x,z] for _,_,x,z,yaw,_ in pool])
    samples=floors(s.floor,points).reshape(len(pool),-1)
    out=[]
    for j in range(len(TARGETS)):
        choices=[]
        for k,(i,n,x,z,yaw,penalty) in enumerate(pool):
            if i!=j:continue
            heights=samples[k]
            if not np.isfinite(heights).all() or not .03<heights[0]<.19 or np.ptp(heights)>.0005:continue
            if any(math.hypot(a['x']-x,a['z']-z)<5.6 for a in out):continue
            choices.append((penalty,n,x,z,yaw,heights[0]))
        for _,n,x,z,yaw,y in sorted(choices):
            checks=s.clear(x,z,yaw)
            if checks is not None:
                out.append(dict(index=j,road=n,x=round(x,4),z=round(z,4),yaw=yaw,y=round(float(y),6),clearance=checks))
                break
        else:raise RuntimeError((j,'no placement',TARGETS[j]))
    return out

def poses(rows):
    survey=Survey(read('density58_before'))
    out=[]
    for row in rows:
        i=row['index'];yaw=row['yaw']
        dist=(3.2,4.25,4.73)[i%3]
        side=1 if i%2 else -1
        anchor=np.array([row['x'],row['z']])
        near=[(c,v) for c,v in survey.parts if np.linalg.norm(c-anchor)<10]
        near.extend((c,v) for _,c,v,_ in survey.blocks if np.all(abs(c-anchor)<abs(v).sum(axis=0)+6))
        def visible(a,b):
            delta=orient(yaw)[::2,::2]@[a,b]
            return all(
                lanes._separation(anchor+u*delta,np.eye(2),np.array([.23,.23]),c,v)>.07
                for c,v in near for u in np.linspace(.18,1,18))
        options=[(a,b*side*k) for a,b in [(1.25,dist),(2.6,1.65),(3,.87),(-2.45,1.75),(2.3,.03),(-2.1,.2)] for k in [1,-1]]
        a,b=next(((a,b) for a,b in options if visible(a,b)),(2.4,side*1.04))
        x,y,z=np.array([row['x'],row['y'],row['z']])+orient(yaw)@[a,1.57,b]
        angle=(yaw+math.degrees(math.atan2(-a,-b)))%360
        pitch=math.degrees(math.atan2(1.32,math.hypot(a,b)))
        out.append((f'prop{i:02}',[float(x),float(y),float(z)],[round(pitch,2),round(angle,2),0]))
    return out
if __name__=='__main__':
    s=Survey(read('density58_before'))
    rows=sites(s)
    write('density58_sites',rows)
    write('density58_close',poses(rows))
    print(len(rows),[(q['road'],q['x'],q['z']) for q in rows])

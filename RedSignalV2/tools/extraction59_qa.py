"""Read-only swept player and slope tests over MCP exports, in metres."""
import math,sys
import numpy as np
from unittest.mock import patch
from extraction59_build import BASE,KEY,read,write,escape,park,lift,pad
from studio_v2 import vec
from all57_collision import archive
import navigation as nav
import buildings_qa

def preview():
    patches=read('extraction59_changes')
    scene=[{**e,**patches.get(e['id'],{})} for e in read(BASE)]
    for q in read(KEY):
        scene.append(dict(id='test-'+q['name'],name=KEY+' '+q['name'],entityType='MeshEntity',position=q['pos'],
                     collidable=bool(q['colliders']),colliders=q['colliders'],scale=vec(1,1,1),rotation=vec(0,0,0)))
    return scene

def project(path,offset):
    # Cope with stairs by associating the expected height at each longitudinal station.
    p=np.array(path,dtype=float)
    points=p[:,::2]
    delta=np.diff(points,axis=0)
    n=delta[:,[1,0]]*[1,-1]/np.linalg.norm(delta,axis=1)[:,None]
    arc=n[1:]+n[:-1]
    arc/=np.sum(arc*n[:-1],axis=1)[:,None]
    offset_points=points+np.vstack((n[0],arc,n[-1]))*offset
    v=np.c_[offset_points,p[:,1]]
    return np.vstack([v[:1]]+[np.linspace(a,b,1+math.ceil(np.linalg.norm(a-b)/.048))[1:] for a,b in zip(v,v[1:])])

def route(points,physical,presets,planes):
    xy=points[:,:2]
    expected=points[:,2]
    floor=nav.deck(xy,planes)
    floor[abs(floor-expected)>.276]=-np.inf
    hits=[]
    # Shift the tested slabs into the ground-level query band. The original
    # collector filters by absolute height before doing the oriented box sweep.
    for base in (0.,2.6,5.2,7.8,33.5):
        idx=np.where((expected>=base-.30)&(expected<base+2.30))[0]
        if not len(idx):continue
        def query(boxes):
            return ((a,b,i,p-[0,base,0],r,h) for a,b,i,p,r,h in boxes)
        for k,name,i,ix,under,lo,hi,tilted in nav.intersections(xy[idx],query(physical)):
            j=idx[ix];top=hi+base
            valid=under&(abs(top-expected[j])<.276)
            floor[j[valid]]=np.maximum(floor[j[valid]],top[valid])
            if not (tilted and under.all()):hits.append((name,i,j,lo+base,top))
        for k,name,i,ix,under,lo,hi,tilted in nav.intersections(xy[idx],query(presets)):
            hits.append((name,i,idx[ix],lo+base,hi+base))
    gap=np.flatnonzero(~np.isfinite(floor));bumps=np.flatnonzero(abs(np.diff(floor))>.201)
    blocked={}
    for n,i,j,low,high in hits:
        touch=j[(low<floor[j]+1.78)&(high>floor[j]+.301)]
        if len(touch):blocked[n+' #'+str(i)]=xy[touch[0]].round(3).tolist()
    return dict(points=len(xy),gap_count=len(gap),step_count=len(bumps),
                peak_step=round(float(abs(np.diff(floor)).max()),4) if not len(gap) else None,
                gaps=points[gap[:2]].round(3).tolist(),steps=points[bumps[:2]].round(3).tolist(),blocked=blocked)

def test(scene):
    boxes,_,presets,planes,*_=nav.collect(nav.active_list(scene),archive()['surfaces'])
    checks={};dist={}
    ground,top=lift.walks()
    paths={'Meridian':(escape.walks()[0],[0,.22,-.22]),'Park':(park.walks()[0],[0,.52,-.52]),
           'Lobby':(ground,[0,.57,-.57]),'Ring':(top,[0,.57,-.57]),
           'Pad':(pad.walks()[0],[0,.57,-.57,1.3,-1.3])}
    for name,(path,offsets) in paths.items():
        dist[name]=round(float(np.linalg.norm(np.diff(path,axis=0),axis=1).sum()),3)
        for offset in offsets:
            arr=project(path,offset)
            checks[name+' '+str(offset)]=route(arr,boxes,presets,planes)
    active,b,_=buildings_qa.unpack(scene)
    doors=[]
    for kind,(y,z) in lift.STOPS.items():
        for x in np.linspace(13.33,14.67,29):
            path=[(x,z-1.34),(x,z+1.873)]
            for line in [path,path[::-1]]:doors.append(buildings_qa.walk(b,line,y))
        for delta in (.91,1.67):
            doors.append(buildings_qa.walk(b,[(12.965,z+delta),(15.035,z+delta)],y))
    v=buildings_qa.run(scene)
    failed={key:q for key,q in checks.items() if q['gap_count'] or q['step_count'] or q['blocked']}
    issues=[k for k in v['failed'] if k not in ['Nhóm C_Lobby','C · hai cạnh sân đáp']]
    edge=v['checks']['C · hai cạnh sân đáp']
    if edge['hits'] or edge['first'] or edge['finish']!=pad.TOP:issues.append('Pad sides')
    irregular=[q for q in doors if not q['ok']]
    return dict(routes=checks,length=dist,building_issues=issues,prior_checks=v['failed'],
                failed=failed,door_errors=irregular,door_checks=len(doors),
                door_max_step=max(q['step'] for q in doors),door_headroom=min(q['clearance'] for q in doors if q['clearance'] is not None),
                total=sum(q['points'] for q in checks.values()),edge=edge)

def run(key):
    s=read(key) if key else preview()
    report=test(s)
    write('extraction59_qa_'+(key or 'dry'),report)
    print({k:v for k,v in report.items() if k not in ('routes','door_errors','failed')},flush=True)
    print('Doors',len(report['door_errors']),'routes',len(report['failed']),str(report['failed'])[:1240])
    assert not any(report[k] for k in ('door_errors','failed','building_issues'))
    return report

if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else None)

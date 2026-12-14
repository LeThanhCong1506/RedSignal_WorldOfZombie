"""Check AI entrance points against a Studio export, never against edited scene bytes.
Usage: python director65_qa.py <MCP snapshot key>. Approximate LOS with box colliders.
"""
import re
import sys
import json
import os
from pathlib import Path
import numpy as np
from studio_v2 import PROJECT, read
import navigation as nav
from all57_collision import archive
from extraction59_qa import route

# Examples on the two lanes, given as X, feet Y, Z, heading X, heading Z.
SAMPLES = {
    'A': (1, (-42.1,.23,-153.2,0,1)),
    'fork': (2, (-35,.18,-110.8,0,1)),
    'market': (3, (-20.9,.20,-68,0,1)),
    'avenue': (3, (-40,.18,-68,0,1)),
    'market-exit': (4, (-30.25,.18,-19,0,1)),
    'avenue-exit': (4, (-50.1,.18,-19,0,1)),
    'motor': (5, (-4.55,.2,26.83,0,1)),
    'reserve': (6, (-4.55,.2,26.83,0,1)),
    'lobby-door': (6, (2.5,.2,26.,0,1)),
    'roof': (7, (6.25,8.2,27.85,-1,0)),
    'roof-pad': (7, (-10.3,8.354,31.6,0,1)),
    'escape': (8, (-17,.179,47.2,1,0)),
    'park-entry': (8, (-20.4,.179,46.85,0,1)),
    'park': (9, (-7,.15,62.45,1,0)),
    'court': (10, (14,.20,77.4,1,1)),
    'D': (11, (25.3,.26,99.7,0,1)),
}

def pools(fc):
    block=fc.split('func Entrances(')[1].split('func Offer(')[0]
    lanes=[]
    for line in block.splitlines():
        if 'return List<Vector3>' in line:
            lanes.append([tuple(map(float,raw.split(','))) for raw in
                          re.findall(r'Vector3\{([-., 0-9]+)\}',line)])
    assert len(lanes)==11 and all(lanes)
    return lanes

def elevations(arr,boxes,planes):
    xy=arr[:,:2]
    expected=arr[:,2]
    floor=nav.deck(xy,planes)
    floor[abs(floor-expected)>.276]=-np.inf
    for base in (0.,5.2,7.8):
        idx=np.where((expected>=base-.30)&(expected<base+2.30))[0]
        if not len(idx):
            continue
        shifted=((key,name,i,center-[0,base,0],r,half) for key,name,i,center,r,half in boxes)
        for _,_,_,ix,under,_,hi,_ in nav.intersections(xy[idx],shifted):
            j=idx[ix]
            top=hi+base
            valid=under&(abs(top-expected[j])<.276)
            floor[j[valid]]=np.maximum(floor[j[valid]],top[valid])
    return floor

def screened(boxes, view, position):
    x,y,z,hx,hz=view
    pos=np.asarray(position)
    delta=pos-[x,y,z]
    dist=np.linalg.norm(delta)
    if not 9 <= dist <= 39:
        return False
    bearing=np.array([hx,0,hz],dtype=float)
    bearing/=np.linalg.norm(bearing)
    delta[1]=0
    if dist>=15 and np.linalg.norm(delta)>1 and delta@bearing < -.50*np.linalg.norm(delta):
        return True
    for high in (1.72,.75):
        ray=nav.ray([x,y+1.55,z],pos+[0,high,0],boxes,[])
        length=ray['distance_m']
        if not any(.85 <= hit['t']*length <= length-.55 for hit in ray['blockers']):
            return False
    return True

def audit(scene,fc):
    b,_,p,h,matched,unresolved=nav.collect(nav.active_list(scene),archive()['surfaces'])
    lanes=pools(fc)
    all_points=[a for pool in lanes for a in pool]
    arr=np.array([[x,z,y-.12] for x,y,z in all_points])
    ground=elevations(arr,b,h)
    body=route(arr,b,p,h)
    assert body['gap_count']==0 and not body['blocked'],body
    offsets=arr[:,2]+.12-ground
    assert np.all((offsets>=.065)&(offsets<.075)),offsets
    print('candidates',len(all_points),'unique',len(set(all_points)), 'height offsets',
          round(float(min(offsets)),3),round(float(max(offsets)),3),'meshes',matched,'unresolved',len(unresolved))
    print('Examples, candidate indices after distance and box screening, solo / 3 survivors')
    for label,(lane,eye) in SAMPLES.items():
        pool=lanes[lane-1]
        x,y,z,hx,hz=eye
        trio=[(x+k*hz,y,z-k*hx-.85*abs(k),hx,hz) for k in [0,-1.2,1.2]]
        if label=='A':
            trio=[(e['position']['x'],e['position']['y'],e['position']['z'],0,1)
                  for e in scene if e['name']=='Survivor arrival']
            assert len(trio)==3
        def passes(spot, view):
            if lane==3 and spot[2]<-76 and (spot[0]<-34)!=(view[0]<-34):
                return False
            return screened(b,view,spot)
        single=[i for i,spot in enumerate(pool) if passes(spot,eye)]
        group=[i for i,spot in enumerate(pool) if all(passes(spot,w) for w in trio)]
        print(label,single,group)
        assert single and group, label
    for i,(x,y,z) in enumerate(all_points):
        assert not screened(b,(x+1.,y,z,0,1),(x,y,z)),i
    return all_points,ground

if __name__=='__main__':
    key=sys.argv[1]
    if 'RS_TEST_SNAPSHOT' in os.environ:
        scene=json.loads((Path(os.environ['RS_TEST_SNAPSHOT'])/(key+'.json')).read_text(encoding='utf-8-sig'))
    else:
        scene=read(key)
    audit(scene,(PROJECT/'Assets/RedSignal/Gameplay/DQInfectedDirector.fcg').read_text(encoding='utf-8-sig'))

"""North Park, Meridian Grove, and D court. Work only in staging until Studio mount."""
from pathlib import Path
from collections import Counter
import random,math
import numpy as np
from geometry import Model,export,xyz
from studio_v2 import D,read,write,vec
from publish import eq
from density58_cars import compact
import extraction59_park as park
import park62_garden as garden
import park62_court as court
from grove63_perennials import perennials
import grove63_trees as flora
from grove63_palm import palm
import grove63_atlas as atlas
from unittest.mock import patch

KEY='RS63Botanic'
BASE='grove63_before'
GROUPS=('Garden59','Garden62West','Garden62East','Court62')
PALMS='QuZ3st7U fll1Ommh ycaaESL1 LhTZqHv1 SFzCn3gu UR1IPg2m ySFrHsNC lsCKa8tk NLuHPnse'.split()
BEDS={'Garden59':[(i,variant) for i,variant in enumerate((0,2,1,0,0,1))],
      'Garden62West':list(enumerate((0,1,0,2))),
      'Garden62East':list(enumerate((1,0,2,1,2))),
      'Court62':[(11,0),(13,1),(15,2),(16,0)]}
SOUTH=[(-2.84,68.34,5.89,.122),(4.59,70.86,4.75,-.16),(-12.88,65.27,5.7,-.14),
       (19.94,63.24,5.43,.09),(21.88,73.49,4.98,-.183)]
NORTH={'Garden62West':[(6.12,.354,78.24,5.8,2),(6.24,.584,83.47,6.7,1),(11.43,.474,88.86,5.2,3)],
       'Garden62East':[(28.55,.464,83.44,6.75,0),(28.73,.414,90.88,5.33,2)],
       'Court62':[(3.03,.642,111.83,5.36,3),(14.56,.642,112.06,6.5,1)]}
def observed(scene):
    groups={e['name'].split()[-1]:e for e in scene if e['name'].split() and e['name'].split()[-1] in GROUPS}
    assert groups.keys()==set(GROUPS)
    by={e['id']:e for e in scene}
    assert len({by[k]['mesh'] for k in PALMS})==1
    for k in PALMS:
        e=by[k]
        assert e['name']=='Coconut canopy and trunk' and not e['collidable'] and not e['colliders'] and not e['scripts']
        assert by[e['parentId']]['itemId']==146 and not by[e['parentId']]['visible']
    assert by['fll1Ommh']['parentId']=='IiDf0Rsb'
    return groups

def hardscape(m):
    park.garden(m,random.Random(5912))
    # Retain the bench, wayfinding, litter and light transforms, consuming
    # the exact original RNG sequence. All physical bodies are preserved.
    source=garden.tree
    def retain_stem(model,*args):
        count=len(model.faces[model.k])
        source(model,*args)
        del model.faces[model.k][count:]
    with patch.object(garden,'tree',retain_stem),patch.object(court,'tree',retain_stem):
        garden.gardens(m)
        court.build(m)
    for k in GROUPS:
        def keep(parts):
            vs,key,ns=parts
            if key in ('bay','olive','sage','moss','reed','saffron','russet','butter'):return False
            if k=='Garden59' and (key=='bark' or (key=='wood' and np.max(vs[:,1])<0)):return False
            return True
        m.faces[k]=[f for f in m.faces[k] if keep(f)]

def assemble(scene):
    live=observed(scene)
    m=Model()
    hardscape(m)
    flora.TREES.clear()
    beds=[]
    def triangles(k):return sum(len(v)-2 for v,_,_ in m.faces[k])
    stats={}
    for index,k in enumerate(GROUPS):
        e=live[k]
        assert eq(e['colliders'],m.groups[k]['colliders']) and eq(e['position'],m.groups[k]['pos'])
        m.group(k,xyz(e))
        initial=triangles(k)
        flowers=0
        r=random.Random(63041+index)
        for i,v in BEDS[k]:
            col=e['colliders'][i]
            x,y,z=np.array(xyz(e))+xyz(col)
            w,h,d=xyz(col,'size')
            yaw=xyz(col,'rotation')[1]
            if k=='Court62':soil=.642;w-=.22;d-=.315
            elif k=='Garden59':soil=.306;w-=.32;d-=.32
            else:soil=y+h/2+.094;w-=.26;d-=.26
            params=(float(x),float(soil),float(z),w,d,yaw,v)
            beds.append((k,i,*params))
            flora.shrub(m,r,*params)
            a=triangles(k)
            perennials(m,r,*params)
            flowers+=triangles(k)-a
        planted=triangles(k)
        if k=='Garden59':
            for j,(x,z,h,lean) in enumerate(SOUTH):flora.tree(m,r,x,.015,z,h,j%2,lean)
            # The bare tree is an evacuation landmark. Let long grasses and
            # dry stems colonise its base, without replacing its unique bark.
            for a in range(6):
                angle=a*math.pi/3
                x,z=28.85+.62*math.cos(angle),70.15+.62*math.sin(angle)
                perennials(m,r,x,.015,z,.44,.632,-a*60,0 if a%2 else 2)
        else:
            for p in NORTH[k]:flora.tree(m,r,*p)
        stats[k]=dict(structure=initial,flowers_and_grass=flowers,shrubs=planted-initial-flowers,trees_and_floor=triangles(k)-planted)
    palm(m)
    assert len(beds)==19 and len(flora.TREES)==12
    stats['Palm63']=dict(prototype=triangles('Palm63'))
    return m,dict(beds=beds,trees=flora.TREES.copy(),stats=stats,palms=PALMS)
def generate():
    assert not (D/(KEY+'_lib.json')).exists()
    m,stats=assemble(read(BASE))
    used={k for items in m.faces.values() for _,k,_ in items}
    for name,faces in m.faces.items():
        for v,k,n in faces:
            assert np.isfinite(v).all() and np.isfinite(n).all()
            for j in range(1,len(v)-1):
                assert np.linalg.norm(np.cross(v[j]-v[0],v[j+1]-v[0]))>1.e-7,(name,k,v)
    m.save(KEY,atlas_fn=lambda signs,path:atlas.build(used,signs,path))
    saved,data=compact(D/(KEY+'.obj'))
    src=D/(KEY+'_welded.obj')
    src.write_text(data,encoding='ascii')
    export(src,D/(KEY+'.fbx'))
    write(KEY,[dict(q,triangles=saved[q['name']]['after']) for q in read(KEY)])
    stats['compact']=saved
    stats['flowers']=sum(1 for group in m.faces.values() for _,ink,_ in group if ink=='pollen')
    write('grove63_stats',stats)
    print(stats['stats'],stats['flowers'],saved)
if __name__=='__main__':generate()

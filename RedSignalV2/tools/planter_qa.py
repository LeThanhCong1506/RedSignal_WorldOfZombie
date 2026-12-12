"""Final checks on MCP snapshots. Pixel checks use screen captures, not idealized diagrams."""
from pathlib import Path
import numpy as np
import sys
from PIL import Image
from studio_v2 import read,write,D
from geometry import xyz
from publish import unchanged,eq,props
import junction_qa,apron_qa

def paint():
    def yellow(name):
        img=np.asarray(Image.open(D/'junction_final'/(name+'.png')).convert('RGB'),float)
        assert img.shape==(760,1120,3)
        return (img[:,:,0]>img[:,:,2]+22)&(img[:,:,1]>img[:,:,2]+18)
    east=yellow('cross')
    north=yellow('approach')
    rows=[]
    columns=[]
    for x in [slice(10,105),slice(233,328),slice(892,987)]:
        yy,xx=np.where(east[442:464,x])
        assert len(yy)>400
        rows.append(float((min(yy)+max(yy))/2+442))
    for y in [slice(0,50),slice(154,220),slice(324,337),slice(351,390),slice(585,651),slice(731,760)]:
        yy,xx=np.where(north[y,550:570])
        assert len(xx)>40
        columns.append(float((min(xx)+max(xx))/2+550))
    assert np.ptp(rows)==0 and np.ptp(columns)==0
    return dict(row_px=rows,column_px=columns,reference_size=[1120,760])

def check(name):
    scene=read(name)
    old={e['id']:e for e in read('junction_reopen')}
    new={e['id']:e for e in scene}
    changed=[i for i,q in old.items() if not unchanged(new[i],q)]
    extra,=set(new)-set(old)
    target,=changed
    assert eq(new[extra],props(read('RS50Leaf')[0],read('RS50Leaf_lib')))
    assert eq(new[target],props(read('RS50Garden')[0],read('RS50Garden_lib')))
    assert unchanged(new[target],{**old[target],'mesh':new[target]['mesh']})
    assert new[extra]['colliders']==[] and not new[extra]['collidable']
    court=new[target]
    data=apron_qa.setup(scene)
    stats=read('RS50Leaf_stats')
    tests=[]
    for j,c in enumerate(court['colliders'][19:25]):
        center=np.array(xyz(court))+xyz(c)
        radius=np.array(xyz(c,'size'))*.5
        assert abs(center[0]-stats[j]['x'])<1.e-4 and abs(center[2]-stats[j]['z'])<1.e-4
        points=[(center[0]+a*radius[0],center[2]+b*radius[2]) for a in np.linspace(-.99,.99,15) for b in np.linspace(-.99,.99,15)]
        delta=apron_qa.floors(data,np.array(points))-(center[1]-radius[1])
        tests.append(dict(points=len(delta),max_gap=float(np.max(abs(delta)))))
    assert all(q['max_gap']<.0005 for q in tests)
    feet=apron_qa.floors(data,np.array([(x+shift,-128.017) for x in (-28.99,-19.07) for shift in (-.862,.862)]))
    assert np.max(abs(feet-.145))<.0005
    junction_qa.test(scene,'junction_qa_'+name)
    report=dict(paint=paint(),beds=stats,floors=tests,bench_footing=feet.tolist(),added_entities=1,
                extra_colliders=0,triangle_delta=read('RS50Leaf')[0]['triangles']+read('RS50Garden')[0]['triangles']-read('RS49Returns')[0]['triangles'])
    print(report['paint'],'support',sum(q['points'] for q in tests),'triangles',report['triangle_delta'])
    write(name+'_qa',report)
if __name__=='__main__':check(sys.argv[1])

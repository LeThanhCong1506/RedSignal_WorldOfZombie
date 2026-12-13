"""Regressions for both branches, the roof link, doors, street furniture and fleet."""
from studio_v2 import D,read,write,vec
from route60_build import BASE,PACKS,crown
import math, sys
from collections import Counter
import numpy as np

def items():
    from route60_cars import POSES
    angles=list(POSES)+[
        ('aboveA',[-32,12,-137],[89.99,0,0]),
        ('above06',[-45,22,-33],[89.99,0,0]),
        ('above10',[-23.2,16,-49],[89.99,0,0]),
        ('above11',[-10,19,14],[89.99,0,0]),
        ('above12',[-3,17,52],[89.99,0,0]),
        ('aboveD',[14,85,77],[89.99,0,0]),
        ('exitB2',[-20.91,1.75,-83.04],[9,35,0]),
        ('baseD',[12,2.22,43.89],[-30,3,0]),
        ('lookD',[52,39,56],[14,305,0])]
    for j,q in enumerate(read('route60_decor')['sites']):
        # Offset the camera along the pavement to avoid views from inside moving lanes.
        a=math.radians(q['yaw'])
        x,z=q['x'],q['z']
        dx,dz=2.52*math.sin(a),2.52*math.cos(a)
        if q['road']=='Park':dx,dz=0,2.52
        angles.append(('site%02d'%j,[x-dx,q['y']+1.53,z-dz],[25,math.degrees(math.atan2(dx,dz))%360,0]))
    return angles

def preview():
    delta=read('route60_delta')
    scene=[{**e,**delta.get(e['id'],{})} for e in read(BASE)]
    for key in PACKS:
        for q in read(key):
            scene.append(dict(id='test-'+q['name'],name=key+' '+q['name'],entityType='MeshEntity',position=q['pos'],
                  visible=True,ActiveSelf=True,collidable=bool(q['colliders']),colliders=q['colliders'],
                  materials=[q['material']],scale=vec(1,1,1),rotation=vec(0,0,0)))
    return scene

def audit(scene):
    import extraction59_qa as qa,extraction59_check as old
    from unittest.mock import patch
    import route60_cars as fleet,route60_decor as decor
    import navigation as nav,round56_roads,all57_party
    base=read(BASE)
    with patch.object(qa,'pad',crown):
        r=qa.test(scene)
    assert not any(r[k] for k in ('failed','door_errors','building_issues')),str(r['failed'])[:300]+str(r['building_issues'])
    assert r['door_checks']==120
    r['cabins']=old.lift_checks(scene)
    r['roof']=crown.check(scene)
    print('Roof, cabin and paths',r['roof'],r['total'],flush=True)
    cars,r['fleet'],issues=fleet.calculate(scene)
    assert not issues,issues
    assert read('route60_car_placements')==cars
    plan=read('route60_decor')
    r['decor']=dict(counts=plan['counts'],coverage=plan['coverage'])
    r['decor']['checks']=decor.check([e for e in scene if not e['name'].startswith('RS60Fleet ')],sum(cars,[]),plan)
    print('Cars',r['fleet']['after'],'Street',r['decor']['checks'],flush=True)
    roads=round56_roads.audit(scene,base)
    core=roads['summary']
    assert not any(core[k] for k in ('unsupported','unsupported_crossing','short_slots','old_lane_dashes','changed_bindings')),core
    assert core['routes']==85 and core['sections']==234 and not roads['paint']['elevated']
    assert all(q['name'] in ('Station forecourt','RS59Airbridge Cross59') for q in roads['paint']['pooled_candidates'].values())
    assert not any(q for q in roads['raised_over_road'] if not q['planned'] and q['routes'] not in (['V27'],['M12']))
    r['roads']={k:core[k] for k in ('routes','sections','ends','route_samples','crossing_samples','paint_samples','unsupported','unsupported_crossing')}
    navcheck=nav.audit(scene,nav.QA)
    assert not any(navcheck['summary'][k] for k in ('unsupported','box_contacts','preset_contacts')),navcheck['summary']
    r['old_navigation']=navcheck['summary']
    trials=all57_party.audit(scene,include_option=False)
    r['old_formations']=sum(t['clear'] for g in trials['routes'].values() for t in g['trials'].values())
    assert r['old_formations']==10
    r['entities']=[len(base),len(scene)]
    r['active']=[len(list(nav.active_list(x))) for x in (base,scene)]
    r['culled']={}
    for key in PACKS:
        stats=read(key+'_budget' if 'Fleet' not in key else 'route60_car_budget')
        r['culled'][key]={k:sum(q[k] for q in stats.values()) for k in ('before','after','source_verts','final_verts')}
        assert r['culled'][key]['after']==sum(q['triangles'] for q in read(key))
    r['removed']=sum(q['triangles'] for q in read('RS59Airbridge') if q['name'].startswith('Pad59'))
    r['net']=sum(q['after'] for q in r['culled'].values())-r['removed']
    print(r['active'],r['roads'],r['net'],flush=True)
    return r

def main(tag):
    if tag=='dry':scene=preview()
    else:
        from route60_mount import verify
        scene=read('route60_'+tag)
        verify({e['id']:e for e in scene})
    r=audit(scene)
    if tag!='dry':
        from all57_budget import _library,_summary,_visible
        lib=_library()
        a,b=[_summary(list(_visible(x)),lib,False) for x in (read(BASE),scene)]
        r['budget']={k:[a[k],b[k]] for k in ('instance_triangles','known_atlases','materials','matched_instances','unmeasured_instances')}
        print(r['budget'],flush=True)
        assert b['instance_triangles']-a['instance_triangles']==r['net']
        assert a['materials']==b['materials'] and a['known_atlases']==b['known_atlases']
    write('route60_qa_'+tag,r)

if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else 'dry')

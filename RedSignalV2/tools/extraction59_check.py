"""Post-build integration tests for the route between the Meridian and park roofs."""
from extraction59_qa import *
from extraction59_mount import verify
from copy import deepcopy
from collections import Counter
from all57_budget import _library,_summary,_visible
from publish import eq
import round56_roads
import all57_party
import density58_cars

def lift_checks(scene):
    ids={e['name'].removeprefix(KEY+' '):e for e in scene if e['name'].startswith(KEY+' ')}
    def centre(v):return np.array(nav.v(v['position']))
    floor=ids['Lift59Ground'];roof=ids['Lift59Roof']
    assert np.allclose(centre(roof)-centre(floor),[0,33.32,4.])
    assert eq(floor['colliders'],roof['colliders'],.00001)
    assert len(ids['Lift59Lobby']['colliders'])==22
    # Close the leaves only in an isolated copy, leaving gameplay hooks untouched in Studio.
    shadow=deepcopy(scene)
    for e in shadow:
        n=e['name']
        if n.startswith(KEY+' Lift59') and n.endswith(('Right','Left')):
            e['position']['x']+=lift.SHUT_TRAVEL*(-1 if n.endswith('Right') else 1)
    _,obstacles,_=buildings_qa.unpack(shadow)
    result={}
    for name,(height,z) in lift.STOPS.items():
        a,b=[ids['Lift59'+name+x] for x in ('Left','Right')]
        assert abs(centre(b)[0]-centre(a)[0]-3.14)<.001
        assert not ids['Lift59'+name+'Digits']['colliders']
        close=buildings_qa.walk(obstacles,[(14,z-.85),(14,z+.86)],height)
        assert not close['ok'] and any('Lift59'+name in k for k in close['hits']),close
        result[name]={'floor':height,'centre':[14,height+.025,z+1.25],
                      'projected_closed_blocks':True,'sill_z':z,
                      'bindings':{key:ids['Lift59'+name+key]['id'] for key in ('','Left','Right','Digits')}}
    return result

def main():
    if not __debug__:raise RuntimeError('Checks required')
    scene=read('extraction59_release')
    base=read(BASE)
    for label in ('extraction59_saved','extraction59_release'):
        copy=read(label)
        assert len(copy)==verify({e['id']:e for e in copy})==2291
    assert read('extraction59_release_build')['success']
    r=run('extraction59_release')
    assert r['door_checks']==120 and r['door_headroom']>=2.42
    r['cabins']=lift_checks(scene)
    r['pad_points']=pad.preflight(base)[0]
    p=read('extraction59_hits')
    assert len(p)>716 and not any(not q['hit'] for q in p)
    ground=p[-716:-529];deck=p[-529:]
    r['rays']=dict(total=len(p),cross=len(ground),roof=len(deck),by_name=dict(Counter(q['hitName'] for q in p)))
    assert min(q['y'] for q in ground)>.165
    assert min(q['y'] for q in deck)>=33.639
    print('Cabin and roof checks OK',r['rays'],flush=True)
    roads=round56_roads.audit(scene,base)
    core=roads['summary']
    assert not any(core[k] for k in ('unsupported','unsupported_crossing','short_slots','old_lane_dashes','changed_bindings'))
    assert core['routes']==85 and core['sections']==234 and not roads['paint']['elevated']
    covered=roads['paint']['pooled_candidates']
    assert all(q['name'] in ('Station forecourt',KEY+' Cross59') for q in covered.values()),covered
    assert not any(q for q in roads['raised_over_road'] if not q['planned'] and q['routes'] not in (['V27'],['M12']))
    r['roads']={k:core[k] for k in ('routes','sections','ends','route_samples','crossing_samples','paint_samples','unsupported','unsupported_crossing')}
    r['roads']['legacy_paint_under_decks']=covered
    navcheck=nav.audit(scene,nav.QA)
    assert not any(navcheck['summary'][k] for k in ('unsupported','box_contacts','preset_contacts'))
    r['old_navigation']=navcheck['summary']
    trials=all57_party.audit(scene,include_option=False)
    r['old_formations']=sum(t['clear'] for g in trials['routes'].values() for t in g['trials'].values())
    assert r['old_formations']==10
    _,vehicles,issues=density58_cars.calculate(scene)
    assert not issues,issues
    r['fleet']=vehicles['vehicles']
    lib=_library()
    a,b=[_summary(list(_visible(x)),lib,False) for x in (base,scene)]
    r['geometry']={k:[a[k],b[k]] for k in ('instance_triangles','known_atlases','materials','matched_instances','unmeasured_instances')}
    r['added_triangles']=sum(q['triangles'] for q in read(KEY))
    r['entities']=[len(base),len(scene)]
    r['active']=[len(list(nav.active_list(x))) for x in (base,scene)]
    r['logs']={k:len(v) for k,v in read('extraction59_logs').items()}
    r['build']=read('extraction59_release_build')['success']
    print(r['geometry'],r['logs'],r['roads'],flush=True)
    write('extraction59_checks',r)

if __name__=='__main__':main()

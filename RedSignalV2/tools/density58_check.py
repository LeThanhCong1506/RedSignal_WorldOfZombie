"""Independent recheck of saved scene, group manifests, and curb/crosswalk occupancy."""
from collections import Counter
import json
import numpy as np
import all57_verify
import all57_budget as budget
from geometry import orient
from studio_v2 import read,write,D
from publish import eq
from apron_qa import floors
from density58_plan import Survey
from density58_inventory import baseline,verify_bindings
from density58_install import verify,PACKS
from density58_ground import deck,paint
from density58_cars import calculate,LAYOUT
from density58_motifs import LABELS

def count(scene):
    # Reconstruct the old figures, require all source groups in the live hierarchy.
    raw=baseline()
    assert all(raw[k]==read('density58_summary')[k] for k in raw)
    bindings=verify_bindings(scene)
    groups,report,issues=calculate(scene)
    assert not issues,issues
    assert eq(groups[-len(LAYOUT):],read('density58_car_placements'))
    items=read('density58_sites')
    placements=read('density58_placements')
    props=Counter(q[6] for q in placements)
    props['film']+=sum(c['damage']>=2 for c in sum(groups[-len(LAYOUT):],[]))
    props['skid_strips']=props.pop('skid')*10-3
    props['scraps']=sum(props[k] for k in ('chip','file','trim','paper'))
    assert list(range(len(LABELS)))==[q['index'] for q in items]
    props.update(scenes=sum(q['index']<16 for q in items),posts=sum(q['index']>=16 for q in items))
    assert props==raw['nearest_add']
    rows=list(budget._visible(scene))
    extras=sum(q.get('itemId') in (5,193) or q['name']=='Ambulance chassis' for q in rows)
    assert extras==9
    before=dict(raw['counts'],cars=extras+report['vehicles']-report['added'])
    props['cars']=report['added']
    assert props['cars']==int(.25*before['cars']+.5)
    report['shards']=read('density58_car_checks')['shards']
    roads=sorted({q[0] for q in placements}|{q['road'] for q in items})
    assert set(k for k,_ in LAYOUT)<=set(roads)
    return dict(before=before,added=dict(props),after=dict(Counter(before)+props),
                fleet=report,bindings=bindings,roads=roads,car_roads=[k for k,_ in LAYOUT],
                pieces_per_road=dict(Counter(q[0] for q in placements)))

def recheck(scene):
    # Test both fleets as oriented bodies, so remove their approximating *new* colliders.
    survey=Survey([e for e in scene if not e['name'].startswith('RS58Fleet ')])
    rows=read('density58_placements')
    accepted,n=deck(survey,[q[:-1] for q in rows],paint(scene))
    assert len(accepted)==len(rows) and all(q[-1]==r[1] for q,r in zip(rows,accepted))
    pattern=np.array([[a,b] for a in np.linspace(-.39,.39,9) for b in np.linspace(-1.12,1.12,15)])
    sites=read('density58_sites')
    grid=np.concatenate([pattern@orient(q['yaw'])[::2,::2].T+[q['x'],q['z']] for q in sites])
    y=floors(survey.floor,grid).reshape(len(sites),-1)
    checks=[]
    for q,vals in zip(sites,y):
        assert np.max(abs(vals-q['y']))<.0006
        cleared=survey.clear(q['x'],q['z'],q['yaw'])
        assert cleared,q
        checks.append(cleared)
    return dict(flat_samples=n,prop_samples=int(y.size),
                lower_bounds_m={k:min(q[k] for q in checks) for k in checks[0]})

def geometry(before,after):
    lib=budget._library()
    a,b=[budget._summary(list(budget._visible(scene)),lib,False) for scene in (before,after)]
    for k in ('known_atlases','materials','known_atlas_pixels','unmeasured_instances'):
        assert a[k]==b[k],k
    changes={key:dict(groups=len(read(key)),triangles=sum(q['triangles'] for q in read(key)),
                      colliders=sum(len(q['colliders']) for q in read(key))) for key in PACKS}
    total=sum(q['triangles'] for q in changes.values())
    assert b['instance_triangles']-a['instance_triangles']==total
    return dict(before=a,after=b,added=changes,extra_triangles=total)

def run():
    if not __debug__:raise RuntimeError('Run without -O')
    base=read('density58_before')
    final=(D/'density58_final.json').is_file()
    label='final' if final else 'release'
    scene=read('density58_'+label)
    for tag in ('saved','release')+(('finish_saved','final') if final else ()):
        copy=read('density58_'+tag)
        assert verify({e['id']:e for e in copy},final=tag in ('finish_saved','final'))==len(copy)==2271
    out=dict(counts=count(scene),surfaces=recheck(scene),geometry=geometry(base,scene))
    print('New parts verified',out['surfaces'],flush=True)
    records=read('density58_rays') if (D/'density58_rays.json').exists() else None
    audit=all57_verify.verify(scene,records)
    if (D/'density58_ground_rays.json').exists():
        copy=read('density58_ground_rays')
        points=[(q['x'],q['z'],q['y']) for q in read('density58_sites')]+[(q[1],q[2],q[-1]) for q in read('density58_placements')]
        assert len(copy)==len(points)
        result=Counter()
        for i,((x,z,y),q) in enumerate(zip(points,copy)):
            assert abs(x-q['x'])+abs(z-q['z'])<.0002
            kind='prop' if i<29 else 'ground'
            case=('miss' if not q['hit'] else 'lower' if q['y']<y-.003 else 'higher' if q['y']>y+.003 else 'match')
            result[kind+'_'+case]+=1
        assert not any(result[k] for k in ('prop_miss','prop_lower','ground_miss','ground_lower'))
        amounts=Counter(q.get('hitName') for q in copy)
        measured={q['name']:amounts['RS58Gutter '+q['name']] for q in read('RS58Gutter')}
        assert len(measured)==16 and all(measured.values()),measured
        out['surfaces']['direct_detail_hits']=measured
        out['surfaces']['top_hits']=dict(result)
        out['surfaces']['upper_hits_on_new_detail']=sum(
            q.get('hitName','').startswith('RS58Gutter') and q['y']>pos[-1]+.003 for q,pos in zip(copy,points))
        out['surfaces']['confirmed_ground_rays']=audit['collision']['raycast']['named_samples']
        out['surfaces']['mesh_ray_review']=audit['collision']['raycast']['rejected']
    out['roads_and_paths']=dict(audit['summary'])
    out['roads_and_paths']['fleet_vehicles']=out['counts']['fleet']['vehicles']
    out['roads_and_paths']['paths_m']={k:q['length_m'] for k,q in audit['navigation']['routes'].items()}
    out['roads_and_paths']['lock_flags']=audit['navigation']['summary']['movement_locked']
    out['failed']=audit['failed']
    out['review']=audit['review']
    out['build']=read('density58_'+label+'_build')['success']
    out['errors']={k:len(v) for k,v in read('density58_log_'+label).items()}
    out['before_errors']={k:len(v) for k,v in read('density58_log_pre').items()}
    write('density58_geometry_audit',audit)
    write('density58_verified',out)
    print(json.dumps({k:v for k,v in out.items() if k not in ('geometry','counts')}),flush=True)
    assert not out['failed'] and out['build']

if __name__=='__main__':run()

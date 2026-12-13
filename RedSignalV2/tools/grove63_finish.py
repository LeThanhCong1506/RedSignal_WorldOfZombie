"""Refine street silhouettes and the leafless tree, reusing the pilot's texture."""
import sys,time
from studio_v2 import Studio,D,read,write
from grove63_studio import matched
from grove63_check import verify,changes,identify
from grove63_build import KEY,BASE,PALMS,GROUPS
from grove63_edge import REV
from grove63_mount import material,toggle,sample
from publish import scan,importpack,create,checkbounds,props,eq,unchanged
from all57_pass import build_check

TREE='cZ5C0FEW'
ORDER='gold grass deadwood flower crown hedge palmLeaf bed park62Sky corridor skyward'.split()

def confirm(scene):
    base=read(BASE)
    lib=read(REV+'_lib')
    assert lib['material']==read(KEY+'_lib')['material']
    ids=read(REV+'_ids')
    assert len(ids)==1 and set(ids).isdisjoint({x['id'] for x in base})
    entries={q['id']:q for q in scene}
    for i,q in ids.items():
        a=entries[i]
        assert q['name']=='Snag63' and a['name']==REV+' Snag63'
        assert eq(a,dict(**props(q,lib),visible=True,ActiveSelf=True,modelOptimization=1)) and not a.get('scripts')
    diff=changes(base,read(KEY+'_lib'))
    for i,k in identify(base).items():
        if k in GROUPS:diff[i]['mesh']=lib['meshes'][k]
    diff[TREE]=dict(visible=False)
    verify([q for q in scene if q['id'] not in ids],base,diff)
    assert entries[TREE]['itemId']==86 and entries[TREE]['ActiveSelf']
    return len(entries)

def install(s):
    assert not read('grove63_qa_edge')['contact_faces']
    assert not (D/(REV+'.png')).exists()
    base=read(BASE)
    before=scan(s,'grove63_revisit')
    verify(list(before.values()),base,read('grove63_delta'))
    t=before[TREE]
    assert t['name']=='Old district tree' and t['itemId']==86 and t['visible'] and t['ActiveSelf']
    lib=importpack(s,REV)
    lib['material']=read(KEY+'_lib')['material']
    write(REV+'_lib',lib)
    material(s,read(KEY+'_lib'))
    entries={q['name']:q for q in read(REV)}
    mapping={i:k for i,k in identify(base).items() if k in GROUPS}
    for i,k in mapping.items():
        q=entries[k]
        assert eq(before[i]['colliders'],q['colliders']) and eq(before[i]['position'],q['pos'])
    ids=create(s,REV,lib,[entries['Snag63']],before)
    write(REV+'_ids',ids)
    try:
        s.update(list(ids),modelOptimization=1)
        s.update([TREE],visible=False)
        for i,k in mapping.items():s.update([i],mesh=lib['meshes'][k])
        toggle(s,list(mapping))
        time.sleep(1.4)
        for i,k in mapping.items():checkbounds(s,i,entries[k])
        confirm(list(scan(s,'grove63_refined').values()))
    except Exception:
        s.update(list(ids),ActiveSelf=False)
        s.update([TREE],visible=True)
        for i in mapping:s.update([i],mesh=before[i]['mesh'])
        toggle(s,list(mapping))
        raise
    s.save()
    confirm(list(scan(s,'grove63_refined_saved').values()))

def release(s):
    confirm(list(scan(s,'grove63_recheck').values()))
    build_check(s,'grove63_release')
    after=scan(s,'grove63_release')
    confirm(list(after.values()))
    material(s,read(KEY+'_lib'))
    for i,q in read(REV+'_ids').items():checkbounds(s,i,q)
    logs={k:s.call('game-console-get-logs',category=k,type='error',limit=100)
          for k in ('build','resource','editor','client','server')}
    write('grove63_release_logs',logs)
    print('Verified',len(after),{k:len(v) for k,v in logs.items()},flush=True)
    sample(s)
    from park62_finish import supported
    assert all(supported(h) for h in read('grove63_walk'))
    assert all(h['hit'] for h in read('grove63_hits'))
    at=s.call('scene-ground-height',points=[dict(x=28.85,z=70.15)])['results'][0]
    write('grove63_old_tree',at)
    print('East tree',at,flush=True)

def capture(s):
    from round56_studio import photo
    poses=read('grove63_pre_poses')
    order={k:i for i,k in enumerate(ORDER)}
    photo(s,'grove63_last',sorted(poses,key=lambda a:order.get(a[0],100)),(1120,700))

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Safety checks required')
    cmd=sys.argv[1]
    assert cmd in ('install','release','capture')
    s=Studio();s.prepare();s.resource('game-tools')
    if cmd=='install':install(s)
    if cmd in ('install','release'):release(s)
    capture(s)

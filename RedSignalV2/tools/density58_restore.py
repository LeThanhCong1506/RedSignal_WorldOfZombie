"""Require actual surface hits on every decorative group after replacing a mesh."""
from collections import Counter
import time
from studio_v2 import read,write,D
from publish import checkbounds,scan,props,eq
from density58_install import verify
from round56_studio import photo
from all57_pass import build_check

def confirm(s,label):
    sites=read('density58_sites')
    requests=[dict(x=q['x'],z=q['z']) for q in sites]+[dict(x=q[1],z=q[2]) for q in read('density58_placements')]
    results=[]
    for j in range(0,len(requests),480):
        batch=requests[j:j+480]
        res=s.call('scene-ground-height',points=batch)['results']
        assert len(res)==len(batch)
        results.extend(res)
    write(label,results)
    count=Counter(q.get('hitName') for q in results)
    groups={p['name']:count['RS58Gutter '+p['name']] for p in read('RS58Gutter')}
    print(label,groups,flush=True)
    return [k for k,n in groups.items() if not n]

def restore(s,*args):
    ids=read('RS58Gutter_ids')
    i,q=next((i,q) for i,q in ids.items() if q['name']=='Scatter22')
    live=s.call('asset-entity-get',assetId=s.id,entityId=i)
    lib=read('RS58Margins_lib')
    assert eq(live,props(q,lib))
    bad=confirm(s,'density58_revisit_first')
    if bad:
        assert bad==['Scatter22']
        if 'rebind' in args:
            s.update([i],mesh=read('RS58Gutter_lib')['meshes'][q['name']],materials=[q['material']])
            time.sleep(.45)
            s.update([i],mesh=lib['meshes'][q['name']],materials=[q['material']])
        try:s.update([i],ActiveSelf=False)
        finally:s.update([i],ActiveSelf=True,visible=True,materials=[q['material']])
        time.sleep(1.2)
        checkbounds(s,i,q)
        assert not confirm(s,'density58_revisit_toggle')
        s.save()
        build_check(s,'density58_final')
    verify(scan(s,'density58_final'),final=True)
    s.resource('game-tools')
    write('density58_log_final',{k:s.call('game-console-get-logs',category=k,type='error',limit=100)
                                  for k in ('editor','resource','server','client','build')})
    assert not confirm(s,'density58_ground_rays')
    views=[('density58_pre','focus','park11 wide11',(1024,680)),
           ('density58_items_pre','items','prop01 prop12 prop13 prop20',(950,630)),
           ('density58_pre_roads','roads','M07 M08 M11 M12 M14 M29',(608,408))]
    for tag,k,names,size in views:
        poses=[p for p in read(tag+'_poses') if p[0] in names.split()]
        assert len(poses)==len(names.split())
        photo(s,'density58_revisit_'+k,poses,size)

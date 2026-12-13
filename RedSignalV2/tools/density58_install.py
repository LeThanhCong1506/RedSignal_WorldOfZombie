"""Mount the district's additional street objects in Studio and compare the saved bindings."""
from studio_v2 import D,read,write
from publish import scan,unchanged,eq,props,create,importpack,checkbounds
from round56_studio import photo
from all57_pass import build_check

PACKS=('RS58Fleet','RS58Gutter')

def baseline_check(live):
    before=read('density58_before')
    old={e['id'] for e in before}
    assert len(old)==2245 and old<=set(live)
    for e in before:
        assert unchanged(live[e['id']],e),e['name']
    allowed={key+' '+q['name'] for key in PACKS for q in read(key)}
    assert len(allowed)==26
    assert all(live[i]['name'] in allowed for i in set(live)-old)
    return old

def verify(live,final=False):
    old=baseline_check(live)
    added=set()
    for key in PACKS:
        ids=read(key+'_ids')
        lib=read(key+'_lib')
        assert list(ids.values())==read(key)
        if final and key=='RS58Gutter':
            lib=dict(lib,meshes={**lib['meshes'],**read('RS58Margins_lib')['meshes']})
        for i,q in ids.items():
            e=live[i]
            assert e['name']==key+' '+q['name'] and e['visible'] and e['ActiveSelf'],i
            assert eq(e,props(q,lib)),e['name']
            assert all(c['enable'] for c in e['colliders']),e['name']
            assert all(abs(a-1)<1e-5 for a in e['scale'].values())
            assert all(abs((a+180)%360-180)<1e-5 for a in e['rotation'].values())
            added.add(i)
    assert set(live)-old==added and len(added)==26
    return len(live)

def capture(s):
    from density58_studio import angles,run
    photo(s,'density58_post',angles(),(1024,680))
    run(s,'items_post')
    photo(s,'density58_post_roads',read('all57_road_poses'),(608,408))

def apply(s,cmd,*args):
    if not __debug__:raise RuntimeError('Run without -O')
    if cmd=='restore':
        from density58_restore import restore
        return restore(s,*args)
    if cmd=='swap':
        from density58_margins import swap
        return swap(s)
    if cmd=='finish':
        from density58_margins import finish
        return finish(s)
    if cmd=='rays':
        import all57_collision as collision
        scene=read('density58_finish_saved')
        live=scan(s,'density58_probe_state')
        verify(live,final=True)
        assert all(unchanged(live[e['id']],e) for e in scene)
        def sample(tag,points):
            hits=[]
            for i in range(0,len(points),490):
                group=points[i:i+490]
                rows=s.call('scene-ground-height',points=group)['results']
                assert len(rows)==len(group)
                hits.extend(rows)
            write(tag,hits)
            print(tag,len(hits),flush=True)
        sample('density58_rays',collision.points(scene,mode='dense'))
        sample('density58_ground_rays',[dict(x=q['x'],z=q['z']) for q in read('density58_sites')]+
              [dict(x=q[1],z=q[2]) for q in read('density58_placements')])
        return
    if cmd=='capture':
        verify(scan(s,'density58_resumed'),final=(D/'density58_finish_saved.json').exists())
        return capture(s)
    if cmd!='release':raise ValueError(cmd)
    from density58_studio import angles
    for tag,poses in [('density58_pre',angles()),('density58_pre_roads',read('all57_road_poses')),
                      ('density58_items_pre',read('density58_close'))]:
        assert all((D/tag/(p[0]+'.png')).stat().st_size>1500 for p in poses)
    live=scan(s,'density58_mount_start')
    baseline_check(live)
    shared=read('RS54Outbreak_lib')
    mat=shared['material']
    assert s.call('asset-get',assetId=mat)['paramValue']['_MainTex']['Texture']==shared['png']
    for key in PACKS:
        rows=read(key)
        assert all(q['material']==mat for q in rows) and not (D/(key+'.png')).exists()
        lib=importpack(s,key)
        ids=create(s,key,lib,rows,live)
        write(key+'_ids',ids)
        for i,q in list(ids.items())[2:]:checkbounds(s,i,q)
        for j in range(0,len(ids),10):
            batch=list(ids)[j:j+10]
            try:s.update(batch,ActiveSelf=False)
            finally:s.update(batch,ActiveSelf=True,visible=True,materials=[mat])
    verify(scan(s,'density58_mounted'))
    s.save()
    print('Saved and checked',verify(scan(s,'density58_saved')),flush=True)
    build_check(s,'density58_release')
    print('Build readback',verify(scan(s,'density58_release')),flush=True)
    s.resource('game-tools')
    write('density58_log_release',{k:s.call('game-console-get-logs',category=k,type='error',limit=100)
                                for k in ('editor','resource','server','client','build')})
    capture(s)

"""Controlled switchover from the rectangular pad. Studio owns every scene change."""
import numpy as np
from collections import Counter
from studio_v2 import D,read,write
from route60_build import PACKS,BASE,crown
from publish import scan,eq,unchanged,props,checkbounds,create,importpack
from all57_pass import build_check
from round56_studio import photo

def verify(live,phase='done'):
    old={e['id']:e for e in read(BASE)}
    patches=read('route60_delta')
    assert patches==crown.changes(list(old.values()))
    for i,e in old.items():
        if phase=='start' and unchanged(live[i],e):continue
        patch=patches.get(i,{}) if phase!='trial' else {}
        assert unchanged(live[i],{**e,**patch}),(i,e['name'])
    extra=live.keys()-old.keys()
    keys={key+' '+q['name'] for key in PACKS for q in read(key)}
    assert all(live[i]['name'] in keys for i in extra)
    if phase=='start':return
    assert len(keys)==len(extra)==11
    for key,ref in PACKS.items():
        rows=read(key+'_ids')
        assert list(rows.values())==read(key)
        for i,q in rows.items():
            e=live[i]
            assert i in extra and e['ActiveSelf'] and e['visible'] and e['name']==key+' '+q['name']
            assert q['material']==read(ref+'_lib')['material']
            lib=read(key+'_lib')
            if key=='RS60Curbs' and (D/'RS60Level_lib.json').exists():
                fix=read('RS60Level_lib')['meshes']
                if e['mesh'] in fix.values():
                    lib=dict(lib,meshes={**lib['meshes'],**fix})
            assert eq(e,props(q,lib)),e['name']
            assert all(c['enable'] for c in e['colliders'])
            assert all(abs(x-1)<.0001 for x in e['scale'].values())
            assert all(abs((x+180)%360-180)<.0001 for x in e['rotation'].values())
    return len(live)

def confirm(s):
    for key in set(PACKS.values()):
        shared=read(key+'_lib')
        mat=s.call('asset-get',assetId=shared['material'])
        assert mat['paramValue']['_MainTex']['Texture']==shared['png']

def mount(s):
    assert read('route60_qa_dry')['old_formations']==10
    for tag in ('before','details'):
        name='route60_'+tag
        assert all((D/name/(p[0]+'.png')).stat().st_size>1000 for p in read(name+'_poses'))
    live=scan(s,'route60_start')
    verify(live,'start')
    confirm(s)
    edits=list(read('route60_delta'))
    assert all(live[i]['ActiveSelf'] for i in edits)
    staged=[]
    try:
        for key in PACKS:
            lib=importpack(s,key)
            assert not lib.get('png')
            ids=create(s,key,lib,read(key),live)
            write(key+'_ids',ids)
            staged.extend(ids)
            for i,q in list(ids.items())[2:]:checkbounds(s,i,q)
            s.update(list(ids),ActiveSelf=False)
            s.update(list(ids),ActiveSelf=True,visible=True,materials=[read(PACKS[key]+'_lib')['material']])
        verify(scan(s,'route60_trial'),'trial')
        s.update(edits,ActiveSelf=False)
        verify(scan(s,'route60_current'))
    except Exception:
        s.update(edits,ActiveSelf=True)
        if staged:s.update(staged,ActiveSelf=False)
        raise
    assert s.call('asset-save',assetId=s.id)['success']
    print('Saved',verify(scan(s,'route60_saved')),flush=True)

def sample(s):
    from extraction59_qa import project,lift
    deck=[(14+x,crown.Z+z) for x in np.linspace(-6.89,6.89,25)
          for z in np.linspace(-6.89,6.89,25) if abs(x)+abs(z)<11.65]
    tests={'deck':deck,'ramp':[(x,z) for x,z,_ in project(crown.walks()[0],0)],
           'ring':[(x,z) for x,z,_ in project(lift.walks()[1],0)[::4]],
           'cross':[(x,z) for x in np.linspace(-8.92,-5.08,11) for z in np.linspace(48.25,55.75,17)],
           'cars':[(q['x'],q['z']) for group in read('route60_car_placements') for q in group],
           'props':[(q['x'],q['z']) for q in read('route60_decor')['sites']],
           'street':[(q[1],q[2]) for q in read('route60_decor')['rows']]}
    result={}
    for k,points in tests.items():
        data=[]
        for j in range(0,len(points),470):
            req=[dict(x=float(x),z=float(z)) for x,z in points[j:j+470]]
            data.extend(s.call('scene-ground-height',points=req)['results'])
        assert len(data)==len(points)
        result[k]=data
    write('route60_hits',result)
    for k,items in result.items():
        print('Samples',k,len(items),Counter(q.get('hitName') for q in items).most_common(3),flush=True)
    assert min(q['y'] for q in result['deck'])>=33.639
    assert min(q['y'] for q in result['cross'])>.165
    assert min(q['y'] for q in result['ramp']+result['ring'])>=33.499

def perform(s,cmd,*args):
    s.resource('game-tools')
    if cmd in ('mount','validate'):
        if cmd=='mount':mount(s)
        else:verify(scan(s,'route60_resumed'))
        build_check(s,'route60_release')
        saved=scan(s,'route60_release')
        verify(saved)
        confirm(s)
        assert all(unchanged(saved[e['id']],e) for e in read('route60_saved'))
        logs={k:s.call('game-console-get-logs',category=k,type='error',limit=100)
              for k in ('editor','build','resource','client','server')}
        write('route60_logs',logs)
        print('Release build',read('route60_release_build')['success'],{k:len(v) for k,v in logs.items()},flush=True)
        sample(s)
    elif cmd=='probe':
        verify(scan(s,'route60_probe'))
        return sample(s)
    elif cmd=='photos':verify(scan(s,'route60_resumed'))
    elif cmd=='repeat':
        verify(scan(s,'route60_final'))
        views=[a for tag in ('before','details') for a in read('route60_'+tag+'_poses') if a[0] in args]
        assert len(views)==len(args)
        return photo(s,'route60_repeat',views,(1152,720))
    else:raise ValueError(cmd)
    for old,new in [('details','applied'),('before','after')]:
        poses=read('route60_'+old+'_poses')
        if old=='before':poses.sort(key=lambda p:not p[0].startswith('pad'))
        photo(s,'route60_'+new,poses,(1152,720))
    verify(scan(s,'route60_final'))
    confirm(s)

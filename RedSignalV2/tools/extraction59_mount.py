"""Safe mount, readback, and matched editor capture for the C to D escape."""
import time,numpy as np
from extraction59_build import KEY,BASE,read,write
from studio_v2 import D
from publish import scan,props,unchanged,eq,create,importpack,checkbounds
from all57_pass import build_check
from extraction59_studio import run,parkcams,cams
import extraction59_qa as qa

def verify(live,initial=False):
    delta=read('extraction59_changes')
    previous={e['id']:e for e in read(BASE)}
    assert set(previous)<=live.keys()
    for key,e in previous.items():
        if initial and unchanged(live[key],e):continue
        assert unchanged(live[key],{**e,**delta.get(key,{})}),e['name']
    extras=set(live)-previous.keys()
    assert all(live[i]['name'] in {KEY+' '+q['name'] for q in read(KEY)} for i in extras)
    if initial:return
    meta=read(KEY+'_ids');lib=read(KEY+'_lib')
    assert len(meta)==len(read(KEY))==len(extras) and set(meta)==extras
    for i,q in meta.items():
        e=live[i]
        assert e['ActiveSelf'] and e['visible'] and eq(e,props(q,lib)),e['name']
        assert all(c['enable'] for c in e['colliders'])
        assert all(abs(t-1)<.0001 for t in e['scale'].values())
        assert all(abs((t+180)%360-180)<.0001 for t in e['rotation'].values())
    return len(live)

def probes(s):
    req=[]
    for name,path in [('cross',qa.park.walks()[0]),('roof',qa.pad.walks()[0]),('ring',qa.lift.walks()[1])]:
        req.extend(dict(x=float(x),z=float(z)) for x,z,_ in qa.project(path,0)[::4])
    req.extend(dict(x=float(x),z=float(z)) for x in np.linspace(-8.92,-5.08,11) for z in np.linspace(48.25,55.75,17))
    req.extend(dict(x=float(x),z=float(z)) for x in np.linspace(6.15,21.85,23) for z in np.linspace(57.62,73.31,23))
    hits=[]
    for i in range(0,len(req),480):
        hits.extend(s.call('scene-ground-height',points=req[i:i+480])['results'])
    assert len(req)==len(hits)
    write('extraction59_hits',hits)
    from collections import Counter
    print('Probes',Counter(q.get('hitName') for q in hits).most_common(12),flush=True)

def refresh(s):
    ids=list(read(KEY+'_ids'))
    lib=read(KEY+'_lib')
    mat=s.call('asset-get',assetId=lib['material'])
    write('extraction59_unlit',mat)
    assert mat['paramValue']['_MainTex']['Texture']==lib['png']
    assert s.call('asset-save',assetId=lib['material'])['success']
    write('extraction59_refresh',s.call('asset-refresh',targets=[lib['png'],lib['material']]))
    time.sleep(1)
    for j in range(0,len(ids),12):
        batch=ids[j:j+12]
        try:s.update(batch,ActiveSelf=False)
        finally:s.update(batch,ActiveSelf=True,visible=True,materials=[lib['material']])
    time.sleep(1)
    s.save()
    print('Material loaded',flush=True)

def perform(s,cmd,*args):
    if not __debug__:raise RuntimeError('Require checks')
    if cmd=='refresh':return refresh(s)
    if cmd=='review':
        from round56_studio import photo
        saved=scan(s,'extraction59_last_save')
        verify(saved)
        lib=read(KEY+'_lib')
        mat=s.call('asset-get',assetId=lib['material'])
        assert mat['paramValue']['_MainTex']['Texture']==lib['png']
        build_check(s,'extraction59_final')
        final=scan(s,'extraction59_final')
        verify(final)
        assert all(unchanged(final[i],e) for i,e in saved.items())
        s.resource('game-tools')
        write('extraction59_log_final',{k:s.call('game-console-get-logs',category=k,type='error',limit=100)
                                      for k in ('editor','build','resource','client','server')})
        for tag in ('_lift',''):
            photo(s,'extraction59_review'+tag,read('extraction59_pre'+tag+'_poses'),(1008,656))
        viewpoints=[p for p in cams() if p[0] in ('exitPlan','exitDoor','exitBridge','padHigh','padNorth','padOrbit')]
        photo(s,'extraction59_review_roofs',viewpoints,(1008,656))
        return
    if cmd=='mount':
        qc=read('extraction59_qa_dry')
        assert not qc['failed'] and not qc['door_errors'] and not qc['building_issues']
        for suffix in ('','_escape','_lift','_pad'):
            root='extraction59_pre'+suffix
            assert all((D/root/(p[0]+'.png')).stat().st_size>400 for p in read(root+'_poses'))
        allposes=parkcams()+cams()
        assert len({a for a,_,_ in allposes})==58
        live=scan(s,'extraction59_start')
        verify(live,True)
        lib=importpack(s,KEY)
        rows=read(KEY)
        ids=create(s,KEY,lib,rows,live)
        write(KEY+'_ids',ids)
        for i,q in list(ids.items())[2:]:checkbounds(s,i,q)
        # Check that replacements exist and have the correct materials before
        # retiring the old lifts, cabinet bank and service label.
        for j in range(0,len(ids),8):
            batch=list(ids)[j:j+8]
            try:s.update(batch,ActiveSelf=False)
            finally:s.update(batch,ActiveSelf=True,visible=True,materials=[lib['material']])
        mid=scan(s,'extraction59_trial')
        verify(mid,True)
        assert all(eq(mid[i],props(q,lib)) and mid[i]['visible'] and mid[i]['ActiveSelf'] for i,q in ids.items())
        edits=read('extraction59_changes')
        assert list(edits.values())==[dict(ActiveSelf=False)]*4
        try:
            s.update(list(edits),ActiveSelf=False)
            verify(scan(s,'extraction59_current'))
        except Exception:
            s.update(list(edits),ActiveSelf=True)
            s.update(list(ids),ActiveSelf=False)
            raise
        refresh(s)
        print('Saved',verify(scan(s,'extraction59_saved')),flush=True)
        build_check(s,'extraction59_release')
    elif cmd!='finish':raise ValueError(cmd)
    print('Release',verify(scan(s,'extraction59_release')),flush=True)
    s.resource('game-tools')
    write('extraction59_logs',{k:s.call('game-console-get-logs',category=k,type='error',limit=100)
                               for k in ('editor','build','resource','client','server')})
    probes(s)
    for args in [('lift',),(),('pad',),('escape',)]:
        run(s,'post',*args)

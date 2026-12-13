"""Apply a validated delta through Studio MCP, then rebuild and compare readback."""
from park62_build import *
from publish import eq,unchanged,scan,importpack,props,create,checkbounds
from all57_pass import build_check
from round56_studio import photo
import park62_check as qc
import time
from collections import Counter

def verify(live,stage='after'):
    original={e['id']:e for e in read(BASE)}
    delta=read('park62_delta')
    assert original.keys()<=live.keys()
    for i,e in original.items():
        patch=delta.get(i,{}) if stage in ('after','release') else {}
        assert unchanged(live[i],{**e,**patch}),e['name']
    more=set(live)-original.keys()
    if stage=='before':
        assert not more,more
        return
    rows=read(KEY+'_ids')
    assert set(rows)==more and len(more)==len(read(KEY))
    rev=read('park62_revision') if stage=='after' and (D/'park62_revision.json').exists() else {}
    for i,q in rows.items():
        e=live[i]
        assert eq(e,{**props(q,read(KEY+'_lib')),**rev.get(i,{})}) and e['visible'] and e['ActiveSelf'],q['name']
        assert all(c.get('enable') for c in e['colliders'])
        assert all(abs(a-1)<.0001 for a in e['scale'].values())
        assert all(abs((a+180)%360-180)<.0001 for a in e['rotation'].values())
    return len(live)

def mount(s):
    proof=read('park62_qa_dry')
    assert not proof['failed'] and not proof['door_errors'] and proof['pad']['points']>48000
    assert read('park62_delta')==changes(read(BASE))
    for tag in ('park62_pre','park62_extra'):
        assert all((D/tag/(p[0]+'.png')).stat().st_size>400 for p in read(tag+'_poses'))
    live=scan(s,'park62_start')
    verify(live,'before')
    lib=importpack(s,KEY)
    rows=read(KEY)
    mat=s.call('asset-get',assetId=lib['material'])
    assert mat['paramValue']['_MainTex']['Texture']==lib['png']
    assert s.call('asset-save',assetId=lib['material'])['success']
    write('park62_refresh',s.call('asset-refresh',targets=[lib['png'],lib['material']]))
    time.sleep(1)
    ids=create(s,KEY,lib,rows,live)
    write(KEY+'_ids',ids)
    for i,q in list(ids.items())[2:]:checkbounds(s,i,q)
    try:s.update(list(ids),ActiveSelf=False)
    finally:s.update(list(ids),ActiveSelf=True,visible=True)
    verify(scan(s,'park62_staged'),'staged')
    edits=read('park62_delta')
    retiring=[i for i,p in edits.items() if p==dict(ActiveSelf=False)]
    moving=[i for i,p in edits.items() if 'position' in p]
    assert len(retiring)==11 and len(moving)==13
    try:
        for i in moving:s.update([i],**edits[i])
        s.update(retiring,ActiveSelf=False)
        verify(scan(s,'park62_applied'))
        report=qc.test(read('park62_applied'))
        assert not report['failed'] and not report['door_errors']
    except Exception:
        for i in moving:s.update([i],position=live[i]['position'])
        s.update(retiring,ActiveSelf=True)
        s.update(list(ids),ActiveSelf=False)
        raise
    s.save()
    print('Saved, readback',verify(scan(s,'park62_saved')),flush=True)

def rays(s):
    samples=[]
    for x in np.linspace(18.42,32.18,25):
        for z in np.linspace(100.72,114.48,25):
            samples.append(dict(x=float(x),z=float(z)))
    for offset in (0.,-.85,.85):
        samples.extend(dict(x=float(x),z=float(z)) for x,z,_ in qc.qa.project(garden.walks()[0],offset)[::4])
    hits=[]
    for j in range(0,len(samples),440):
        hits.extend(s.call('scene-ground-height',points=samples[j:j+440])['results'])
    assert len(hits)==len(samples)
    write('park62_hits',hits)
    print('Studio surface samples',len(hits),Counter(q.get('hitName') for q in hits).most_common(12),flush=True)

def release(s,tag):
    verify(scan(s,'park62_prebuild'))
    build_check(s,'park62_'+tag)
    verify(scan(s,'park62_'+tag))
    mat=s.call('asset-get',assetId=read(KEY+'_lib')['material'])
    assert mat['paramValue']['_MainTex']['Texture']==read(KEY+'_lib')['png']
    replacements={q['name']:q for q in read('RS62Paving')} if tag=='final' else {}
    for i,q in read(KEY+'_ids').items():checkbounds(s,i,replacements.get(q['name'],q))
    s.resource('game-tools')
    logs={k:s.call('game-console-get-logs',category=k,type='error',limit=100)
              for k in ('editor','build','resource','client','server')}
    write('park62_'+tag+'_logs',logs)
    print('errors',{k:len(v) for k,v in logs.items()},flush=True)
    rays(s)
def shoot(s,tag,items):
    photo(s,'park62_'+tag,items,(1120,700))

def perform(s,cmd,*args):
    if cmd=='correct':
        from park62_finish import correction
        correction(s)
        cmd='final'
    if cmd=='mount':mount(s)
    if cmd in ('mount','release'):release(s,'release')
    if cmd in ('mount','release','post'):
        shoot(s,'post',read('park62_pre_poses'))
        shoot(s,'more',read('park62_extra_poses'))
    elif cmd=='final':
        release(s,'final')
        from park62_finish import raytest
        if not raytest(s,'final'):
            shoot(s,'last',read('park62_last_list'))
    elif cmd=='shots':
        frames=read('park62_pre_poses')+read('park62_extra_poses')
        shoot(s,args[0],[v for v in frames if v[0] in args[1:]])
    elif cmd=='custom':shoot(s,args[0],read('park62_'+args[0]+'_list'))
    else:raise ValueError(cmd)

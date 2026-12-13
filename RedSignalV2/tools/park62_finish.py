"""Studio revision for the sloped miter, service pavement and branch culling."""
from park62_build import *
from publish import scan,checkbounds,props
import time
REV='RS62Paving'
REVISED={'Garden62Walk','Garden62West','Garden62East','Court62'}
BATCH=REVISED|{'Garden62Basin'}

def generate():
    import park62_check
    assert not (D/(REV+'_lib.json')).exists()
    m,patches=assemble(read(BASE))
    assert [list(x) for x in m.signs]==read(KEY+'_signs')
    m.groups={n:g for n,g in m.groups.items() if n in REVISED}
    def uv(signs,path):
        rects=garden.atlas(signs,path)
        assert path.read_bytes()==(D/(KEY+'.png')).read_bytes()
        path.unlink()
        return rects
    m.save(REV,atlas_fn=uv)
    stats,data=compact(D/(REV+'.obj'))
    src=D/(REV+'_welded.obj')
    src.write_text(data,encoding='ascii')
    export(src,D/(REV+'.fbx'))
    meta=[dict(q,triangles=stats[q['name']]['after']) for q in read(REV)]
    write(REV,meta)
    print('triangles',sum(q['triangles'] for q in read(KEY) if q['name'] in REVISED),
          sum(q['triangles'] for q in meta))
    ids={q['name']:i for i,q in read(KEY+'_ids').items()}
    delta={ids[q['name']]:q['colliders'] for q in meta}
    preview=[dict(e,colliders=delta[e['id']]) if e['id'] in delta else e for e in read('park62_release')]
    r=park62_check.test(preview)
    write('park62_qa_revision',r)
    assert not r['failed'] and not r['door_errors'],r['failed']

def supported(h):
    if not h.get('hit') or h.get('isSea') or not .055<h['y']<.32:return False
    if h['hitName'] in (KEY+' Garden62East',KEY+' Garden62Walk'):return True
    # The first section butts directly against the old walkway. The final
    # samples are on the short overlap with the relocated lobby ramp.
    return ((h['hitName']=='Tower precinct footway' and abs(h['z']-74.64)<.001 and abs(h['y']-.0595)<.0001)
        or (h['hitName']=='RS59Airbridge Lift59Lobby' and 98.05<=h['z']<=98.25 and abs(h['x']-25.3)<1 and .15<h['y']<.19))

def raytest(s,tag):
    from park62_mount import rays
    rays(s)
    hits=read('park62_hits')
    write('park62_rays_'+tag,hits)
    stale=[h for h in hits[625:] if h['z']<94 and (h.get('hitName') in CORE or 'Lift59' in h.get('hitName',''))]
    assert all(h.get('hit') and h.get('hitName')==KEY+' Pad62' and abs(h['y']-33.58)<.062 for h in hits[:625])
    print('Old tower hits',tag,len(stale),flush=True)
    return [h for h in hits[625:] if not supported(h)]

def reset_moved(s):
    changed=[i for i,e in read('park62_delta').items() if 'position' in e]
    try:s.update(changed,ActiveSelf=False)
    finally:s.update(changed,ActiveSelf=True)
    time.sleep(1.4)

def correction(s):
    from park62_mount import verify
    from publish import importpack
    assert not read('park62_qa_revision')['failed']
    before=scan(s,'park62_resurvey')
    verify(before,'release')
    if raytest(s,'later'):
        reset_moved(s)
        raytest(s,'toggled')
    lib=importpack(s,REV)
    lib['material']=read(KEY+'_lib')['material']
    write(REV+'_lib',lib)
    original=read(KEY+'_ids')
    mapping={q['name']:i for i,q in original.items()}
    delta={mapping[n]:dict(modelOptimization=1) for n in BATCH}
    for q in read(REV):
        i=mapping[q['name']]
        assert q['name'] in REVISED and original[i]['pos']==q['pos']
        delta[i].update(props(q,lib))
    write('park62_revision',delta)
    try:
        for i,p in delta.items():s.update([i],**p)
        try:s.update(list(delta),ActiveSelf=False)
        finally:s.update(list(delta),ActiveSelf=True,visible=True)
        time.sleep(1)
        for q in read(REV):checkbounds(s,mapping[q['name']],q)
        saved=scan(s,'park62_corrected')
        verify(saved)
    except Exception:
        for i,p in delta.items():
            s.update([i],modelOptimization=before[i]['modelOptimization'],**props(original[i],read(KEY+'_lib')))
        raise
    s.save()
    if raytest(s,'corrected'):
        assert s.call('asset-save',assetId=s.id)['success']
        from park62_revisit import inspect
        inspect(s)
        verify(scan(s,'park62_reloaded'))
        raytest(s,'reloaded')

if __name__=='__main__':generate()

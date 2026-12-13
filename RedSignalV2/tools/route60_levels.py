"""Move low detail above the rendered kerb cap detected by the first Studio ray pass."""
import sys
from studio_v2 import Studio,read,write,D
from route60_build import stage,Model,shared_uv
from route60_mount import verify,confirm,build_check,scan,checkbounds,importpack,photo
from route60_decor import build

KEY='RS60Level'
def rebuild():
    source=read('route60_decor')
    rays=read('route60_hits')['street']
    edits=[]
    for i,(q,hit) in enumerate(zip(source['rows'],rays,strict=True)):
        if q[6] not in ('chip','paper') or hit['hitName'].startswith('RS60Curbs'):continue
        assert abs(hit['x']-q[1])<.001 and abs(hit['z']-q[2])<.001
        gap=hit['y']-q[8]
        if .005<gap<.019:
            # Front of the kerb is an extra render surface, not a walkable step.
            edits.append(dict(row=i,base=q[8],cap=hit['y'],x=q[1],z=q[2],kind=q[6]))
            q[8]=hit['y']
    assert len(edits)==14
    write('route60_deltas',edits)
    m=Model()
    build(m,source)
    del m.faces['Curbs60CD'],m.groups['Curbs60CD']
    stage(m,KEY,lambda *_:shared_uv())
    prior={q['name']:q for q in read('RS60Curbs')}
    for q in read(KEY):
        assert q['triangles']==prior[q['name']]['triangles']
        assert q['pos']==prior[q['name']]['pos'] and not q['colliders']

def reread(s):
    req=[dict(x=q['x'],z=q['z']) for q in read('route60_deltas')]
    rays=s.call('scene-ground-height',points=req)['results']
    write('route60_resampled',rays)
    assert len(rays)==len(req) and all(q['hitName'].startswith('RS60Curbs') for q in rays),rays
    assert all(.003<q['y']-ref['cap']<.052 for q,ref in zip(rays,read('route60_deltas')))
    print('Surface check',len(rays),flush=True)

def apply(s):
    old=scan(s,'route60_cap_start')
    verify(old)
    lib=importpack(s,KEY)
    ids={q['name']:i for i,q in read('RS60Curbs_ids').items()}
    new=read(KEY)
    try:
        for q in new:
            i=ids[q['name']]
            s.update(i,mesh=lib['meshes'][q['name']],materials=[q['material']])
            checkbounds(s,i,q)
        batch=[ids[q['name']] for q in new]
        try:s.update(batch,ActiveSelf=False)
        finally:s.update(batch,ActiveSelf=True,visible=True)
        current=scan(s,'route60_level_checked')
        verify(current)
        assert all(current[ids[n]]['mesh']==ref for n,ref in lib['meshes'].items())
        reread(s)
    except Exception:
        for q in new:
            i=ids[q['name']]
            s.update(i,mesh=old[i]['mesh'],materials=old[i]['materials'])
        raise
    assert s.call('asset-save',assetId=s.id)['success']
    build_check(s,'route60_level')
    verify(scan(s,'route60_final'))
    confirm(s)
    reread(s)
    write('route60_level_logs',{k:s.call('game-console-get-logs',category=k,type='error',limit=100)
              for k in ('editor','build','resource','client','server')})
    keys='gateA triageA exitB2 carDepot carBridge carNorth site01 site03 site04 site05 site08 site11 aboveA above06 padOrbit padProfile parkCross'
    views=[p for name in ('details','before') for p in read('route60_'+name+'_poses') if p[0] in keys.split()]
    assert len(views)==len(keys.split())
    photo(s,'route60_repeat',views,(1152,720))

def materials(s):
    from collections import Counter
    c=Counter(e['materials'][0] for e in read('route60_release')
              if 'Box001.' in e.get('mesh','') and e.get('ActiveSelf') and e.get('materials'))
    mats={}
    for key,count in c.most_common():
        if count<5:break
        if key in read('palette') and read('palette')[key]['paramValue']['_MainTex']['Texture']:continue
        mats[key]=s.call('asset-get',assetId=key,withEntities='false')
        write('compact61_materials',mats)
        print(count,mats[key].get('name'),flush=True)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run with asserts')
    if sys.argv[1]=='dry':rebuild()
    else:
        s=Studio()
        s.prepare()
        s.resource('game-tools')
        for cmd in sys.argv[1:]:
            {'materials':materials,'apply':apply,'reread':reread}[cmd](s)

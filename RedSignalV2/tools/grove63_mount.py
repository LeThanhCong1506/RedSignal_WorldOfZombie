"""Guarded Studio switchover. Keep every unrelated binding and every collider."""
import time
from collections import Counter
from studio_v2 import D,read,write,vec
from publish import scan,checkbounds,eq,unchanged,importpack
from grove63_check import changes,identify,verify
from grove63_build import KEY,BASE,GROUPS,PALMS
from grove63_studio import matched
from all57_pass import build_check

def material(s,lib):
    shader=read('grove63_RS50Leaf_info_material')['shader']
    mat=s.call('asset-get',assetId=lib['material'])
    assert mat['shader']['id']==shader['id']
    settings=mat['paramValue']
    assert settings['_MainTex']['Texture']==lib['png'] and settings['_CullMode']==0
    assert abs(settings['_Brightness']-1.21)<.0001
    return mat

def assets(s):
    lib=read(KEY+'_lib') if (D/(KEY+'_lib.json')).exists() else {}
    folder='Assets/RedSignal/Architecture/V2'
    if not lib.get('png'):
        tex=s.call('asset-import',sourcePaths=[str(D/(KEY+'.png'))],directoryPath=folder)['imported'][0]
        assert tex['assetType']=='texture'
        lib['png']=tex['id'];write(KEY+'_lib',lib)
    if not lib.get('material'):
        original=read('grove63_RS50Leaf_info_material')
        assert original['paramValue']['_CullMode']==0
        shader=original['shader']['id']
        mat=s.call('material-create',directoryPath=folder,materialName=KEY+'_Finish',shaderId=shader,
                   parameters={'_Color':'#FFFFFFFF','_Brightness':1.21,'_MainTex':{'textureId':lib['png']},'_CullMode':0})
        lib['material']=mat['id'];write(KEY+'_lib',lib)
    lib=importpack(s,KEY)
    write('grove63_material',material(s,lib))
    assert s.call('asset-save',assetId=lib['material'])['success']
    write('grove63_refresh',s.call('asset-refresh',targets=[lib['png'],lib['material']]))
    time.sleep(1)
    return lib

def bounds(s,base):
    rows={q['name']:q for q in read(KEY)}
    for i,k in identify(base).items():
        if k!='Palm63' or i in PALMS[:2]:checkbounds(s,i,rows[k])

def toggle(s,ids):
    try:s.update(ids,ActiveSelf=False)
    finally:s.update(ids,ActiveSelf=True,visible=True)

def mount(s):
    assert not read('grove63_qa_dry')['contact_faces']
    assert all((D/'grove63_pre'/(p[0]+'.png')).stat().st_size>4000 for p in read('grove63_pre_poses'))
    original=read(BASE)
    base={e['id']:e for e in original}
    before=scan(s,'grove63_start')
    assert set(base)==set(before)
    assert not [v['name'] for i,v in base.items() if not unchanged(before[i],v)],'Scene has new edits'
    ids=identify(original)
    lib=assets(s)
    diff=changes(original,lib)
    write('grove63_delta',diff)
    i=PALMS[0]
    for q in (i,'fll1Ommh'):
        write('grove63_palm_bounds_'+q,s.call('asset-entity-get-bounding-box',assetId=s.id,entityId=q))
    # Avoid crossing any binding changed since the pre-pass.
    live=scan(s,'grove63_pilot')
    assert set(live)==set(base) and all(unchanged(live[j],e) for j,e in base.items())
    old={i:{k:base[i][k] for k in d} for i,d in diff.items()}
    try:
        assert all(diff[k]==diff[i] for k in PALMS)
        for j in diff:
            if j not in PALMS:s.update([j],**diff[j])
        s.update(PALMS,**diff[i])
        toggle(s,list(ids))
        time.sleep(1.5)
        bounds(s,original)
        current=scan(s,'grove63_applied')
        verify(list(current.values()),original,diff)
    except Exception:
        for j,d in old.items():s.update([j],**d)
        toggle(s,list(ids))
        raise
    print('Applied and verified',len(diff),'updates',flush=True)
    s.save()
    verify(list(scan(s,'grove63_saved').values()),original,diff)

def release(s):
    original=read(BASE)
    diff=read('grove63_delta')
    verify(list(scan(s,'grove63_check').values()),original,diff)
    build_check(s,'grove63_final')
    after=scan(s,'grove63_final')
    verify(list(after.values()),original,diff)
    material(s,read(KEY+'_lib'))
    bounds(s,original)
    log={k:s.call('game-console-get-logs',category=k,type='error',limit=100)
         for k in ('build','editor','resource','client','server')}
    write('grove63_logs',log)
    print('Verified after build',len(after),{k:len(v) for k,v in log.items()},flush=True)

def sample(s):
    spots=[]
    for _,_,x,_,z,*_ in read('grove63_stats')['beds']:spots.append(dict(x=x,z=z))
    for x,y,z,h,v in read('grove63_stats')['trees']:spots.append(dict(x=x,z=z))
    original={e['id']:e for e in read(BASE)}
    for i in PALMS:
        p=original[original[i]['parentId']]['position']
        spots.append(dict(x=p['x'],z=p['z']))
    points=[dict(x=q['x'],z=q['z']) for q in read('park62_rays_final')[625:]]
    prev=s.call('camera-get-state')
    try:
        for j in range(4):
            hits=s.call('scene-ground-height',points=spots)['results']
            print('Plant surface checks',Counter(q.get('hitName') for q in hits),flush=True)
            if all(q.get('hit') for q in hits):break
            s.call('camera-reset',sceneId=s.id)
            assert s.call('asset-open',assetId=read('active')['assetPath'])['currentSceneAssetId']==s.id
            time.sleep(2)
        write('grove63_hits',hits)
        surface=s.call('scene-ground-height',points=points)['results']
        write('grove63_walk',surface)
        print('Walk',Counter(q.get('hitName') for q in surface),flush=True)
    finally:s.call('camera-set-state',**prev)

def perform(s,cmd,*args):
    if cmd=='mount':mount(s)
    if cmd in ('mount','release'):
        release(s)
        sample(s)
        matched(s,'post')
    elif cmd=='sample':sample(s)
    else:raise ValueError(cmd)

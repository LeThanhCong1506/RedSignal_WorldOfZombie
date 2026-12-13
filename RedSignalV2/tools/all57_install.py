"""Idempotent Studio-only installation and readback. No desktop interaction."""
from studio_v2 import read,write,D
from publish import importpack,scan,eq,unchanged,create,props,checkbounds
from all57_pass import shortlist,build_check,views,SKY
from all57_studio import focal,run as survey
from round56_studio import photo
import time
K='RS57Finish'
O='RS57Compact'

def restore(s):
    sky=read('all57_sky')
    tex=[v['Texture'] for v in sky['paramValue'].values() if isinstance(v,dict) and 'Texture' in v]
    assert len(tex)==6
    write('all57_refreshsky',s.call('asset-refresh',targets=tex+[sky['id']]))
    assert eq(s.call('asset-get',assetId=sky['id'])['paramValue'],sky['paramValue'])
    s.update([SKY],skyMaterial=sky['id'])
    for uid in ('Kv7HjsBw','qjs3p06U'):
        item=read('all57_'+uid)
        assert item['ActiveSelf'] and item['visible']
        assert unchanged(s.call('asset-entity-get',assetId=s.id,entityId=uid),item)
        try:s.update([uid],ActiveSelf=False)
        finally:s.update([uid],ActiveSelf=True,visible=True)
    time.sleep(2)
    s.save()
    photo(s,'all57_restored',[q for q in focal() if q[0] in ('D_exit','B_register','boulevard','greenTree')],(976,648))

def verify(cur,stage):
    pilot=read('all57_pilot')
    mapping=read(O+'_map')
    lib=read(O+'_lib') if (D/(O+'_lib.json')).exists() else {}
    after=set(cur)
    for b in pilot:
        i=b['id'];a=cur[i];after.remove(i)
        if i in mapping and 'meshes' in lib:
            mesh=lib['meshes'][mapping[i]['key']]
            if stage or a['mesh']==mesh:b=dict(b,mesh=mesh)
        assert unchanged(a,b), (i,b['name'])
    if stage:
        ids=read(K+'_ids'); mat=read(K+'_lib')
        assert set(ids)==after
        for i,q in ids.items():
            assert eq(cur[i],props(q,mat)) and cur[i]['ActiveSelf'] and cur[i]['visible'],q['name']
        assert all(cur[i]['modelOptimization']==1 for i in shortlist(pilot))
    else:assert all(cur[i]['name'].startswith(K+' ') for i in after)
def mount(s):
    first=scan(s,'all57_mount_start')
    verify(first,False)
    lib=importpack(s,K)
    ids=create(s,K,lib,read(K),first)
    write(K+'_ids',ids)
    s.save()
    refresh(s)
    cur=scan(s,'all57_mounted')
    for i,q in ids.items():assert eq(cur[i],props(q,lib)),q['name']
def refresh(s):
    lib=read(K+'_lib');ids=list(read(K+'_ids'))
    mat=s.call('asset-get',assetId=lib['material'])
    assert mat['paramValue']['_MainTex']['Texture']==lib['png']
    s.call('asset-save',assetId=lib['material'])
    s.call('asset-refresh',targets=[lib['png'],lib['material']])
    time.sleep(1)
    for j in range(0,len(ids),12):
        batch=ids[j:j+12]
        try:s.update(batch,ActiveSelf=False)
        finally:s.update(batch,ActiveSelf=True,visible=True,materials=[lib['material']])
    s.save()

def optimize(s):
    first=scan(s,'all57_opt_start')
    verify(first,False)
    ids=[i for i in shortlist(read('all57_pilot')) if first[i]['modelOptimization']!=1]
    for j in range(0,len(ids),24):
        s.update(ids[j:j+24],modelOptimization=1)
    print('batched',len(ids),flush=True)
    lib=importpack(s,O)
    mapping=read(O+'_map');stats={e['name']:e for e in read(O)}
    sample=set()
    for j,(i,q) in enumerate(mapping.items()):
        k=q['key'];mesh=lib['meshes'][k]
        if first[i]['mesh']!=mesh:s.update([i],mesh=mesh)
        if q['source'] not in sample:
            checkbounds(s,i,stats[k])
            sample.add(q['source'])
            print(j,k,q['source'],flush=True)
        if j%25==24:s.save()
    s.save()
    verify(scan(s,'all57_opt_saved'),True)

def logs(s):
    s.resource('game-tools')
    report={k:s.call('game-console-get-logs',category=k,type='error',limit=100) for k in ('client','server','build','resource','editor')}
    write('all57_logs_final',report)
    print(str(report)[:430],flush=True)
def run(s,cmd,*args):
    if cmd=='restore':return restore(s)
    if cmd=='logs':return logs(s)
    if cmd=='refresh':return refresh(s)
    if cmd=='mount':return mount(s)
    if cmd=='opt':return optimize(s)
    if cmd=='release':
        mount(s)
        optimize(s)
    if cmd in ('release','rebuild'):
        verify(scan(s,'all57_saved'),True)
        build_check(s,'all57_release')
        verify(scan(s,'all57_release'),True)
        logs(s)
    if cmd in ('survey','release','rebuild'):
        survey(s,'post')
        photo(s,'all57_side_post',views(),(976,648))
        survey(s,'road')
        survey(s,'above')
        return logs(s)
    if cmd=='fix':
        import all57_fix
        return all57_fix.run(s,*args)
    raise ValueError(cmd)

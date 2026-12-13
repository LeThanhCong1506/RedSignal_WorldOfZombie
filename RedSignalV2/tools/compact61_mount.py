"""Batch only verified untextured building parts. Keep the source version until QA passes."""
from studio_v2 import D,read,write
from publish import scan,eq,unchanged,props,create,importpack,checkbounds
from round56_studio import photo
from all57_pass import build_check
import compact61_pack as block,compact61_instances as street
from compact61_pack import KEY
import navigation as nav
from collections import Counter

def batches(ids,n=24):
    ids=list(ids)
    for j in range(0,len(ids),n):yield ids[j:j+n]

def sources():
    return sum(read(KEY+'_sources').values(),[])

def old():
    return {e['id']:e for e in read('compact61_before')}

def options():
    base=old()
    ids=street.shortlist(base)
    children={e.get('parentId') for e in base.values()}
    dq=[e for e in nav.active_list(list(base.values())) if e['name'].startswith('DQ ')
        and e['name'].split()[-1] in ('edge','facade','flank') and 'Box001.' in e.get('mesh','')
        and e['id'] not in children and not e.get('scripts') and e.get('visible')
        and not e.get('modelOptimization') and not e.get('isTrigger') and not any(e.get('ecaProps',{}).values())]
    counts=Counter(tuple(e['materials']) for e in dq)
    building=[e['id'] for e in dq if counts[tuple(e['materials'])]>1]
    assert not set(ids+building).intersection(sources())
    return ids,building

def verify(live,stage='ready'):
    base=old()
    originals=set(sources())
    changed=set(sum(options(),[]))
    after=stage in ('ready','clean')
    removed=originals if stage=='clean' else set()
    assert removed.isdisjoint(live)
    for i,e in base.items():
        if i in removed:continue
        expected=dict(e,ActiveSelf=False) if i in originals and after else e
        assert unchanged(live[i],expected),e['name']
        assert live[i].get('modelOptimization')==(1 if i in changed and after else e.get('modelOptimization')),e['name']
    extra=live.keys()-base.keys()
    assert all(live[i]['name'] in {KEY+' '+q['name'] for q in read(KEY)} for i in extra)
    if stage=='start':return
    ids=read(KEY+'_ids')
    assert extra==set(ids)
    lib=read(KEY+'_lib')
    for i,q in ids.items():
        assert eq(live[i],props(q,lib)) and live[i]['ActiveSelf'] and live[i]['visible'],q['name']
    if after:
        r=block.check(list(base.values()),list(live.values()))
        r.update(street.verify(base,live,options()[0]))
        r['facades']=len(options()[1])
        r['active']=len(list(nav.active_list(list(live.values()))))
        print('Validated',r,flush=True)
        return r

def capture(s):
    poses=read('compact61_pre_poses')
    for tag in ('before','details'):
        poses.extend(a for a in read('route60_'+tag+'_poses') if a[0] in
          'aboveD carBridge carPark carDelivery parkHigh parkCross padOrbit liftGroundIn liftRoofOut padProfile entryC groundB gateA site01'.split())
    photo(s,'compact61_post',poses,(1152,720))

def release(s,name,stage):
    assert s.call('asset-save',assetId=s.id)['success']
    build_check(s,name)
    saved=scan(s,name)
    report=verify(saved,stage)
    write(name+'_cost',s.call('game-console-get-logs',keyword='Cost',limit=40))
    write(name+'_logs',{k:s.call('game-console-get-logs',category=k,type='error',limit=100)
                         for k in ('editor','build','resource','client','server')})
    write(name+'_stats',report)

def run(s):
    assert 'ClassicBatch' in str(read('compact61_schema')['modelOptimization'])
    assert read('compact61_dry')['old_formations']==10
    assert all((D/'compact61_pre'/(q[0]+'.png')).stat().st_size>400 for q in read('compact61_pre_poses'))
    live=scan(s,'compact61_start')
    verify(live,'start')
    lib=importpack(s,KEY)
    assert 'png' not in lib and 'material' not in lib
    ids=create(s,KEY,lib,read(KEY),live)
    write(KEY+'_ids',ids)
    for i,q in list(ids.items())[2:]:checkbounds(s,i,q)
    verify(scan(s,'compact61_trial'),'trial')
    targets=sum(options(),[])
    try:
        for batch in batches(sources()):s.update(batch,ActiveSelf=False)
        for batch in batches(targets):s.update(batch,modelOptimization=street.MODE)
        verify(scan(s,'compact61_current'))
    except Exception:
        for batch in batches(targets):s.update(batch,modelOptimization=0)
        for batch in batches(sources()):s.update(batch,ActiveSelf=True)
        for batch in batches(ids):s.update(batch,ActiveSelf=False)
        raise
    release(s,'compact61_saved','ready')
    capture(s)

def perform(s,cmd,*args):
    if cmd=='apply':return run(s)
    if cmd=='capture':
        verify(scan(s,'compact61_resumed'))
        return capture(s)
    if cmd=='prune':
        from compact61_prune import prune
        return prune(s)
    raise ValueError(cmd)

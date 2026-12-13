"""Retire exactly the static duplicate boxes represented by the validated replacement meshes."""
from compact61_mount import old,verify,release,batches,sources,scan,read,write,unchanged
import json,re
from collections import Counter
from round56_studio import photo
from studio_v2 import D

def isolated(before):
    rows=old()
    ids=sources()
    assert len(set(ids))==len(ids)==read('RS61Blocks_audit')['sources']
    used={e.get('parentId') for e in before.values()}
    # Old identifiers must occur only on the retired leaf, never a reference.
    text=json.dumps(list(before.values()),ensure_ascii=False)
    for i in ids:
        e=before[i]
        assert not e.get('scripts') and not e.get('ActiveSelf') and i not in used and text.count(i)==1
        assert 'Box001.' in e['mesh'] and unchanged(e,dict(rows[i],ActiveSelf=False))
    return ids

def prune(s):
    if not __debug__:raise RuntimeError('Run with verification')
    assert read('compact61_saved_build')['success']
    assert not any(read('compact61_saved_logs').values())
    assert read('compact61_saved_audit')['old_formations']==10
    assert read('compact61_image_review')['accepted']
    before=scan(s,'compact61_cleanup_start')
    verify(before)
    ids=isolated(before)
    # Use the documented re-parent operation only on the identified retired subset.
    info=read('compact61_schema')['parent']
    assert info.get('format')=='entityId' and 're-parent' in info['description']
    group='RS61 Verified duplicate primitives'
    assert not any(e['name']==group for e in before.values())
    val=s.call('asset-entity-create',assetId=s.id,type='EmptyEntity',name=group)
    parent=re.search(r'\(id: ([^)]+)\)',str(val))[1]
    assert parent not in before
    for batch in batches(ids):s.update(batch,parent=parent)
    check=scan(s,'compact61_isolated')
    assert set(check)==set(before)|{parent}
    assert {i for i,e in check.items() if e.get('parentId')==parent}==set(ids)
    for i,e in before.items():
        if i in ids:
            assert unchanged(check[i],dict(e,parentId=parent)) and not check[i]['ActiveSelf']
        else:assert unchanged(check[i],e)
    assert not check[parent].get('scripts')
    assert not ({e.get('parentId') for e in check.values()}&set(ids))
    removed=s.call('asset-entity-remove',assetId=s.id,entityId=parent)
    if isinstance(removed,dict):assert removed.get('success') is not False
    final=scan(s,'compact61_clean_trial')
    assert set(final)==set(before)-set(ids)
    verify(final,'clean')
    release(s,'compact61_final','clean')
    pose=[q for q in read('compact61_post_poses') if q[0] in (
          'A_bay','B_shelves','C_triage','D_landing','parkWide','padOrbit','carPark','district','station')]
    photo(s,'compact61_confirm',pose,(1152,720))
    verify(scan(s,'compact61_readback'),'clean')

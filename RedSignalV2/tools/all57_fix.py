"""Rebind unloaded catalogue props without exposing the intentionally hidden replacements."""
from studio_v2 import read,write,D,vec
from publish import eq,unchanged,scan
from round56_studio import photo
from all57_studio import focal
from navigation import active_list
from all57_pass import SKY
import time

def fixtures(s):
    wanted={e['id']:e for e in active_list(read('all57_pilot')) if e['entityType']=='PresetItem'
            and e.get('ActiveSelf') and e.get('visible') and not e['scripts']}
    live=scan(s,'all57_items_before')
    assert all(unchanged(live[i],e) for i,e in wanted.items())
    for j in range(0,len(wanted),24):
        ids=list(wanted)[j:j+24]
        try:s.update(ids,ActiveSelf=False)
        finally:s.update(ids,ActiveSelf=True,visible=True)
    time.sleep(1)
    end=scan(s,'all57_items_after')
    assert all(unchanged(end[i],e) for i,e in wanted.items())
    print('refreshed',len(wanted),flush=True)

def sky(s):
    sky=read('all57_sky')
    assert s.call('asset-entity-get',assetId=s.id,entityId=SKY)['skyMaterial']==sky['id']
    old=sky['paramValue']['_Exposure']
    assert eq(s.call('asset-get',assetId=sky['id'])['paramValue'],sky['paramValue'])
    def adjust(value):
        resp=s.call('asset-set-property',assetId=sky['id'],propertyPath='paramValue._Exposure',propertyValue=value)
        print(str(resp)[:140],flush=True)
        assert eq(s.call('asset-get',assetId=sky['id'])['paramValue']['_Exposure'],value)
    try:adjust(.74)
    finally:
        if s.call('asset-get',assetId=sky['id'])['paramValue']['_Exposure']!=old:adjust(old)
    assert eq(s.call('asset-get',assetId=sky['id'])['paramValue'],sky['paramValue'])
    s.call('asset-save',assetId=sky['id'])
    s.update([SKY],skyMaterial=sky['id'])
    time.sleep(.8)

def details():
    from round56_studio import extra
    posts=read('all57_verified_pilot')['roads']['trees_lamps']['summary']['lamp_proxies']
    shots=[('base%d'%i,[p['xz'][0]-.72,1.32,p['xz'][1]-2.23],[24,17,0]) for i,p in enumerate(posts)]
    shots.extend([q for q in extra() if q[0] in ('palm66','post107','post113')])
    return shots

def rebind(s):
    from collections import defaultdict
    from all57_install import verify
    now=scan(s,'all57_rebind_start')
    verify(now,True)
    groups=defaultdict(list)
    for i in read('RS57Compact_map'):
        e=now[i]
        assert e['ActiveSelf'] and e['visible'] and not e['scripts']
        groups[tuple(e['materials'])].append(i)
    for mat,ids in groups.items():
        for j in range(0,len(ids),24):
            batch=ids[j:j+24]
            try:s.update(batch,ActiveSelf=False)
            finally:s.update(batch,ActiveSelf=True,visible=True,materials=list(mat))
    check=scan(s,'all57_rebind')
    verify(check,True)
    assert all(unchanged(e,now[i]) for i,e in check.items())
    s.save()
    print('rebound',len(groups),flush=True)

def roots(scene,flush=True):
    # The old bottom test used the deepest hidden root tip. The root flare
    # itself is near the pivot. Sink that wider section into the actual bed.
    revised={}
    for q in active_list(scene):
        if q.get('itemId')!=86:continue
        x,y,z=[q['position'][k] for k in 'xyz']
        ground=.15 if q['name'].startswith('Greenbelt') else {
            -33.75:.1155,25.8:.1155,-52.85:.208,28.85:.015}[x]
        assert q['visible'] and not q['scripts'] and ground+.3<y<ground+.76
        # The wider prongs still pierce the paving if only the pivot is lowered.
        offset=-.245*q['scale']['y'] if flush else .016
        revised[q['id']]=dict(position=vec(x,ground+offset,z))
    assert len(revised)==14
    return revised

def settle(s):
    old=read('all57_release')
    patches=roots(old,False)
    live=scan(s,'all57_tree_start')
    for e in old:
        i=e['id']
        assert unchanged(live[i],e) or unchanged(live[i],dict(e,**patches.get(i,{}))),i
    write('all57_root_delta',patches)
    for i,p in patches.items():
        if not eq(live[i],p):s.update([i],**p)
    now=scan(s,'all57_trees')
    assert all(unchanged(now[e['id']],dict(e,**patches.get(e['id'],{}))) for e in old)
    s.save()
    print('settled',len(patches),flush=True)

def run(s,cmd,*args):
    if cmd=='sink':return flush_beds(s)
    if cmd=='close':return last_review(s)
    if cmd=='final':return finalize(s)
    if cmd=='audit':return final_photos(s)
    if cmd=='complete':return final_save(s)
    if cmd=='settle':return settle(s)
    if cmd=='rebind':return rebind(s)
    if cmd=='return':
        original=read('all57_pre_camera')
        cur=s.call('camera-get-state')
        if eq(cur,read('all57_post_camera'),.001) or eq(cur,original,.001):
            s.call('camera-set-state',**original)
            check=s.call('camera-get-state')
            write('all57_camera_back',check)
            assert eq(check,original,.001)
        return
    if cmd=='fixtures':return fixtures(s)
    if cmd=='sky':return sky(s)
    if cmd=='details':return photo(s,'all57_details',details(),(800,550))
    if cmd=='check':
        poses=[p for p in focal() if p[0] in ('A_dispatch','C_duty','B_register','D_exit','borderSouth','boulevard','Station_seats','greenBelt')]
        return photo(s,'all57_'+args[0],poses,(976,648))
    raise ValueError(cmd)


ADDITIONS=('RS57Lane','RS57Corners')
def valid_final(now,flush=True):
    from publish import props
    by={e['id']:e for e in read('all57_release')}
    edits=roots(list(by.values()),flush)
    for i,b in by.items():
        assert unchanged(now[i],dict(b,**edits.get(i,{}))),i
        assert not b.get('scripts') or eq(now[i],b)
        if 'modelOptimization' in b:assert now[i]['modelOptimization']==b['modelOptimization']
    extra=set(now)-set(by)
    for k in ADDITIONS:
        lib=read(k+'_lib')
        for i,q in read(k+'_ids').items():
            extra.remove(i)
            assert not q['colliders']
            assert eq(now[i],props(q,lib)) and now[i]['ActiveSelf'] and now[i]['visible']
    assert not extra
def finalize(s):
    from publish import importpack,create,checkbounds
    now=scan(s,'all57_finish_start')
    base=read('all57_trees')
    assert all(unchanged(now[b['id']],b) for b in base)
    material=read('RS57Finish_lib')['material']
    for k in ADDITIONS:
        rows=read(k);assert all(q['material']==material and not q['colliders'] for q in rows)
        lib=importpack(s,k)
        ids=create(s,k,lib,rows,now)
        write(k+'_ids',ids)
        for i,q in list(ids.items())[2:]:checkbounds(s,i,q)
        try:s.update(list(ids),ActiveSelf=False)
        finally:s.update(list(ids),ActiveSelf=True,visible=True,materials=[material])
    end=scan(s,'all57_extra')
    valid_final(end,False)
    s.save()
def final_save(s):
    from all57_pass import build_check
    from all57_install import logs
    valid_final(scan(s,'all57_last'))
    build_check(s,'all57_final')
    valid_final(scan(s,'all57_final'))
    logs(s)
def final_photos(s):
    from all57_studio import roads
    mark=['D_exit','greenTree','borderSE','alley','borderQuay','greenBelt','borderSouth','borderEast','A_dispatch','A_tools',
          'A_aid','A_bay','B_register','B_shelves','C_duty','C_triage','Tower_desk','D_landing','rooftop','van22','boulevard']
    poses={p[0]:p for p in focal()}
    photo(s,'all57_review',[poses[k] for k in mark],(976,648))
    photo(s,'all57_endroads',[v for v in roads() if v[0] in ('M16','V34','V35','V36','V37','V01','V02','V03','V10','V12','V14','M15')],(608,408))
    detail=details()+[('padView',[-8,10.7,36],[-9,25,0]),('padPlan',[-8,40,32],[89.99,0,0]),
                      ('terminalWest',[-97,1.8,188],[5,0,0]),('terminalEast',[132,1.8,188],[6,0,0]),
                      ('exchange',[58.12,1.81,-17.43],[8,113,0]),('steps',[5.8,8.91,28.95],[3,183,0])]
    photo(s,'all57_details',detail,(800,550))
    run(s,'return')


def flush_beds(s):
    edits=roots(read('all57_release'))
    now=scan(s,'all57_flare_start')
    valid_final(now,False)
    write('all57_bed_offsets',edits)
    for i,p in edits.items():s.update([i],**p)
    fresh=scan(s,'all57_flush')
    valid_final(fresh)
    s.save()
    print('adjusted root flare',len(edits),flush=True)

def last_review(s):
    from all57_pass import build_check
    from all57_install import logs
    valid_final(scan(s,'all57_check_closed'))
    build_check(s,'all57_closed')
    valid_final(scan(s,'all57_closed'))
    logs(s)
    items=[q for q in focal() if q[0] in ('D_exit','greenTree','greenBelt','greenHedge','borderSE','B_register')]
    photo(s,'all57_lastlook',items,(976,648))
    poses=[]
    for e in read('all57_closed'):
        if e.get('itemId')!=86:continue
        pos=e['position']
        poses.append((e['id'],[pos['x']+1.12,1.64,pos['z']-2.61],[23,337,0]))
    photo(s,'all57_treecheck',poses,(640,440))
    run(s,'return')

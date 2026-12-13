"""Move loose documents and cables clear of the existing shoulder lines."""
import random,math
import numpy as np
from studio_v2 import D,read,write
from publish import scan,importpack,checkbounds,eq
from round56_studio import photo
from all57_pass import build_check
from density58_install import verify,apply
from density58_motifs import draw
from outbreak_props import Frame
from geometry import Model,orient
from density58_ground import paint

INDICES=(1,2,6,8,9,13)
KEY='RS58Margins'

def recheck():
    stripes=paint(read('density58_before'))
    counts=[]
    for i in INDICES:
        site=read('density58_sites')[i]
        m=Model()
        m.group('Test',(0,0,0))
        draw(Frame(m,(0,0,0),0),i,random.Random(42196+i))
        count=0
        for pts,ink,_ in m.faces['Test']:
            if i in (2,9):
                if ink!='rubber':continue
            elif ink not in ('notice','letter','news') or max(pts[:,1])>.012:continue
            p=pts[:,::2]@orient(site['yaw'])[::2,::2].T+[site['x'],site['z']]
            assert not np.any(np.all((p.min(0)<stripes[:,1])&(p.max(0)>stripes[:,0]),axis=1)),(i,ink)
            count+=1
        assert count>0
        counts.append(count)
    return counts

def retake():
    # Include every primary view with a changed piece in or close to its field of view.
    changed=[read('density58_sites')[i] for i in INDICES]
    out=[]
    for tag in ['density58_pre','density58_items_pre','density58_pre_roads']:
        poses=read(tag+'_poses')
        new=[]
        for key,p,r in poses:
            for site in changed:
                x,y,z=orient(r[1]).T@np.subtract([site['x'],site['y'],site['z']],p)
                d=math.hypot(x,z)
                if (d<45 and r[0]<80 and abs(x)<z*1.25+1.) or (d<24 and r[0]>80):
                    new.append((key,p,r))
                    break
        out.append(new)
    return out

def swap(s):
    print('Paper and cable faces',recheck(),flush=True)
    live=scan(s,'density58_margin_start')
    lib=importpack(s,KEY)
    changed={row['name']:row for row in read(KEY)}
    old=read('RS58Gutter_lib')['meshes']
    revised=lib['meshes']
    ids={i:q for i,q in read('RS58Gutter_ids').items() if q['name'] in changed}
    assert len(ids)==len(changed)==len(revised)==5
    initial=live.copy()
    for i,q in ids.items():
        n=q['name']
        assert q==changed[n] and live[i]['mesh'] in (old[n],revised[n])
        initial[i]=dict(live[i],mesh=old[n])
    verify(initial)
    for i,q in ids.items():
        name=q['name']
        if live[i]['mesh']!=revised[name]:
            s.update([i],mesh=revised[name],materials=[q['material']])
        checkbounds(s,i,q)
    # Rebuild the preview for swapped geometry even when ActiveSelf already reads true.
    try:s.update(list(ids),ActiveSelf=False)
    finally:s.update(list(ids),ActiveSelf=True,visible=True)
    verify(scan(s,'density58_adjusted'),final=True)
    s.save()
    print('Revised state',verify(scan(s,'density58_finish_saved'),final=True),flush=True)

def finish(s):
    if not (D/'density58_finish_saved.json').exists():
        swap(s)
    verify(scan(s,'density58_recheck'),final=True)
    build_check(s,'density58_final')
    print('Final readback',verify(scan(s,'density58_final'),final=True),flush=True)
    s.resource('game-tools')
    write('density58_log_final',{k:s.call('game-console-get-logs',category=k,type='error',limit=100)
                                  for k in ('editor','resource','server','client','build')})
    if all((D/(key+'.json')).is_file() for key in ['density58_probe_state','density58_rays','density58_ground_rays']):
        from publish import unchanged
        checks={e['id']:e for e in read('density58_probe_state')}
        assert all(unchanged(checks[e['id']],e) for e in read('density58_final'))
    else:
        apply(s,'rays')
    for poses,tag,size in zip(retake(),('focus','items','roads'),((1024,680),(950,630),(608,408))):
        photo(s,'density58_final_'+tag,poses,size)

if __name__=='__main__':
    print(recheck(),[[p[0] for p in views] for views in retake()])

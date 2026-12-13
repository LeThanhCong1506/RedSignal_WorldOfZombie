"""Synchronized pin flashes. Only the pulse is time-dependent. No physics bodies."""
import re
from studio_v2 import D,read,write,vec
from publish import eq,scan,props,checkbounds
from lights64_studio import guard,view,KEY,FOLDER,BASE,PIN
from all57_pass import build_check

PULSE='lights64_fx'

def settings(s,params):
    if not (D/(PULSE+'.json')).exists():
        write(PULSE,s.call('particle-create',name='RS64D2Pulse',directoryPath=FOLDER))
    ref=read(PULSE)['id']
    start=s.call('asset-get',assetId=ref)
    assert start['assetType']=='particles' and start['name']=='RS64D2Pulse.particles'
    for key,val in params.items():
        assert key in start['propertyDefine']
        if eq(start[key],val):continue
        r=s.call('asset-set-property',assetId=ref,propertyPath=key,propertyValue=val)
        if isinstance(r,dict) and r.get('success') is False:raise RuntimeError(str(r)[:300])
    assert s.call('asset-save',assetId=ref)['success']
    v=s.call('asset-get',assetId=ref)
    write('lights64_pulse_saved',v)
    for key,val in params.items():assert eq(v[key],val),(key,v[key],val)
    assert v['Loop'] and v['Material'] and v['RateOverTime']*v['Lifetime']<1
    print('Pulse settings',params,flush=True)
    return ref

def attach(s,ref,pins):
    live=scan(s,'lights64_fx_start')
    names={e['name']:e for e in live.values()}
    new={}
    for j,p in enumerate(pins):
        name='D2 warning pulse '+str(j+1)
        pos=vec(*p)
        if name in names:i=names[name]['id']
        else:
            r=s.call('asset-entity-create',assetId=s.id,type='ParticleEntity',name=name,
                     position=pos,creationInfo={'particle':ref})
            match=re.search(r'\(id: ([^)]+)\)',str(r))
            assert match and 'NOT set' not in str(r),str(r)[:420]
            i=match[1]
        v=s.call('asset-entity-get',assetId=s.id,entityId=i)
        write('lights64_binding_'+str(j),v)
        assert eq(v,dict(entityType='ParticleEntity',name=name,position=pos,ActiveSelf=True,visible=True)),v
        assert v.get('particle',v.get('ecaProps',{}).get('Particles',{}).get('ResRef'))==ref,v
        new[i]=pos
    write('lights64_pins',new)
    validate(scan(s,'lights64_applied'))
    s.save()

def validate(live):
    ids=read(KEY+'_ids')
    pins=read('lights64_pins')
    from lights64_pulse import PACK
    rim=read(PACK+'_ids')
    assert guard(live)==set(ids)|set(pins)|set(rim)
    for i,q in rim.items():
        assert eq(live[i],props(q,read(PACK+'_lib'))) and not live[i]['colliders']
    for i,q in ids.items():
        assert eq(live[i],props(q,read(KEY+'_lib'))) and live[i]['visible'] and live[i]['modelOptimization']==1
    for i,pos in pins.items():
        t=live[i]
        assert eq(t,dict(position=pos,ActiveSelf=True,visible=True,entityType='ParticleEntity'))
        assert t.get('particle',t.get('ecaProps',{}).get('Particles',{}).get('ResRef'))==read(PULSE)['id']
    return len(live)

def release(s):
    validate(scan(s,'lights64_saved'))
    build_check(s,'lights64_final')
    after=scan(s,'lights64_final')
    validate(after)
    for i,q in read(KEY+'_ids').items():checkbounds(s,i,q)
    fx=s.call('asset-get',assetId=read(PULSE)['id'])
    assert eq(fx,{k:read('lights64_pulse_saved')[k] for k in ('RateOverTime','Loop','Lifetime','Material','RenderMode','MaxParticles','Radius','StartSpeed')})
    logs={k:s.call('game-console-get-logs',category=k,type='error',limit=100)
          for k in ('build','resource','editor','client','server')}
    write('lights64_logs',logs)
    print('Build',len(after),{k:len(v) for k,v in logs.items()},flush=True)
    view(s,'post')

def run(s,cmd,*args):
    if cmd=='release':return release(s)
    if cmd=='burst':
        from lights64_sample import capture
        return capture(s)
    if cmd=='load':
        from lights64_pulse import load
        return load(s)
    raise ValueError(cmd)

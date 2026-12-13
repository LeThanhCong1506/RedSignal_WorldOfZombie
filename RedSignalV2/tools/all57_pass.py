"""Install road repairs, perform a batching trial and check the saved overcast setup."""
from studio_v2 import D,read,write,vec
import math,time
from publish import scan,importpack,eq,unchanged,checkbounds
import all57_signs as signs
from all57_light import weather_patch
from round56_studio import photo
from all57_studio import focal
from install import execute

GATE='G2Ma16aQ'
JOINT='N5iZlv9R'
SKY='U0aquHSf'
def changes():
    # One continuous physical plane matches the fitted visual transition.
    e=next(e for e in read('all57_before') if e['id']==GATE)
    t=math.atan2(-.0625,.78);r=.04
    top=vec(1.29+r*math.sin(t),.09325-r*math.cos(t),0)
    slope=dict(colliderType='Box',position=top,size=vec(math.hypot(.78,.0625),2*r,6),
               rotation=vec(0,0,360+math.degrees(t)))
    return {JOINT:dict(position=vec(-8,.08,-33),scale=vec(4,.22,20)),
            GATE:dict(colliders=e['colliders']+[slope]),SKY:weather_patch()}
def shortlist(scene):
    from navigation import active_list
    return [e['id'] for e in active_list(scene) if e['entityType']=='MeshEntity' and
            e.get('visible') and not e['scripts'] and 'Box001.' in e.get('mesh','') and
            e.get('materials') and e['name'].startswith(('UD ','Block sidewalk ','Collector sidewalk ','Outer foundation','Canal ','West extension','East extension','South extension','North extension','Sidewalk slabs','RS Pavement','RS Road','Inner city lot','Boulevard ','Street block','District ','RS26 ','RS27 ','RS29 '))]
def views():
    from all57_sides import POSES
    return POSES+[('poleA',[-39.21,1.814,-45.31],[0,342,0]),('poleB',[-51.19,1.794,-24.77],[1,167,0])]
def build_check(s,tag):
    execute(s,'build',[tag])
    assert read(tag+'_build')['success']
    assert s.call('asset-open',assetId=s.id)['currentSceneAssetId']==s.id
    time.sleep(2)
def apply(s):
    base=read('all57_before')
    live=scan(s,'all57_pilot_start')
    assert len(base)==len(live) and all(unchanged(live[e['id']],e) for e in base)
    assert eq(live[SKY],weather_patch())
    lib=importpack(s,signs.KEY)
    delta=changes()
    delta[signs.TARGET]=signs.patch(lib)
    write('all57_pilot_delta',delta)
    for i,p in delta.items():
        if i!=SKY:s.update([i],**p)
    checkbounds(s,signs.TARGET,read(signs.KEY)[0])
    pilot=shortlist(base)[:12];write('all57_batch_test',pilot)
    s.update(pilot,modelOptimization=1)
    s.save()
    build_check(s,'all57_pilot')
    now=scan(s,'all57_pilot')
    print('saved',[(i,eq(now[i],p)) for i,p in delta.items()],sum(now[i]['modelOptimization']==1 for i in pilot),flush=True)
    photo(s,'all57_pilot_photos',[q for q in focal() if q[0] in ('B_register','D_exit','greenTree','gate','slabNear','boulevard')],(976,648))
    photo(s,'all57_side_pre',[q for q in views() if not q[0].startswith('pole')],(976,648))
def run(s,cmd):
    if cmd=='pilot':
        photo(s,'all57_poles_pre',views()[-2:],(976,648))
        return apply(s)
    if cmd=='retake':return photo(s,'all57_pilot_photos',[q for q in focal() if q[0] in ('B_register','D_exit','greenTree','gate','slabNear','boulevard')],(976,648))
    if cmd=='sidepre':return photo(s,'all57_side_pre',views()[:-2],(976,648))
    raise ValueError(cmd)

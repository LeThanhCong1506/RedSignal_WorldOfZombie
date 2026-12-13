"""Compare the live route against the exact same geometry tested before mount."""
from park62_build import *
import extraction59_qa as qa
import navigation as nav
from all57_collision import archive
import buildings_qa,sys
def preview():
    d=read('park62_delta')
    out=[{**e,**d.get(e['id'],{})} for e in read(BASE)]
    for q in read(KEY):
        out.append(dict(id='test-'+q['name'],name=KEY+' '+q['name'],entityType='MeshEntity',position=q['pos'],
             ActiveSelf=True,visible=True,collidable=bool(q['colliders']),colliders=q['colliders'],
             scale=vec(1,1,1),rotation=vec(0,0,0)))
    return out
def legs():
    lower=(np.array(qa.lift.walks()[0])+MOVE).tolist()
    assert np.allclose(lower[0],garden.walks()[0][-1])
    return {'Meridian':(qa.escape.walks()[0],[0,.22,-.22]),
            'Cross':(qa.park.walks()[0],[0,.52,-.52]),
            'Garden':(garden.walks()[0],[0,.52,-.52,1.,-1.,1.5,-1.5]),
            'Lobby':(lower,[0,.57,-.57]),'Roof':(pad.walks()[0],[0,.57,-.57]),
            'West':([(5.74,.18,91.16),(20.76,.18,91.16),(20.76,.18,87.5),(22.58,.207,85.64)],[0,.4,-.4]),
            'East':([(25.3,.207,87.15),(34.7,.179,87.15)],[0,.40,-.40]),
            'Reunion':([(9,.114,115.9),(10.92,.114,109.24),(14.13,.114,107.47),(14.13,.114,103.16),
                        (9,.114,102.25),(9,.114,97.43),(25.3,.176,97.43)],[0,.54,-.54])}
def test(scene):
    boxes,_,presets,planes,*_=nav.collect(nav.active_list(scene),archive()['surfaces'])
    checks={};dist={}
    for name,(path,offsets) in legs().items():
        dist[name]=round(float(np.linalg.norm(np.diff(path,axis=0),axis=1).sum()),3)
        for offset in offsets:
            arr=qa.project(path,offset)
            checks[name+' '+str(offset)]=qa.route(arr,boxes,presets,planes)
    active,b,_=buildings_qa.unpack(scene)
    doors=[]
    for kind,(y,z) in qa.lift.STOPS.items():
        y+=MOVE[1];z+=MOVE[2]
        for x in np.linspace(24.63,25.97,29):
            path=[(x,z-1.34),(x,z+1.873)]
            for line in [path,path[::-1]]:doors.append(buildings_qa.walk(b,line,y))
        for delta in (.91,1.67):
            doors.append(buildings_qa.walk(b,[(24.265,z+delta),(26.335,z+delta)],y))
    failed={key:q for key,q in checks.items() if q['gap_count'] or q['step_count'] or q['blocked']}
    irregular=[q for q in doors if not q['ok']]
    return dict(routes=checks,length=dist,failed=failed,door_errors=irregular,door_checks=len(doors),
                door_max_step=max(q['step'] for q in doors),door_headroom=min(q['clearance'] for q in doors if q['clearance'] is not None),
                total=sum(q['points'] for q in checks.values()),pad=pad.check(scene))
def run(tag='dry'):
    s=preview() if tag=='dry' else read('park62_'+tag)
    r=test(s)
    write('park62_qa_'+tag,r)
    print({k:v for k,v in r.items() if k not in ('routes','door_errors','failed')},flush=True)
    print('Doors',len(r['door_errors']),'routes',len(r['failed']),str(r['failed'])[:1650])
    assert not any(r[k] for k in ('door_errors','failed'))
    if tag!='dry':
        from park62_regression import audit
        res=audit(s,read(BASE))
        write('park62_reg_'+tag,res)
        print(str(res)[:1750])
    return r
if __name__=='__main__':run(*sys.argv[1:])

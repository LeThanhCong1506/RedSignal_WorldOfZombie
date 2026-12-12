"""Anchor the fleet door's chipped drip edge and kickplates to the service return."""
from geometry import Model,xyz
from outbreak_props import Frame
from outbreak_fleet import shared_uv
from studio_v2 import D,read,write
from publish import scan,eq,props,unchanged,checkbounds,create,importpack
import time
KEY='RS56Canopy'
def build():
    front=next(q for q in read('district56_final') if q['name']=='UD Rescue fleet stores occupied floors')
    x,y,z=xyz(front);w,h,d=xyz(front,'scale')
    anchor=(x,y-h/2,z+d/2)
    assert all(abs(a-b)<.001 for a,b in zip(anchor,(-63,.11,-83.6)))
    m=Model();m.group('LoadingBay',anchor)
    f=Frame(m,anchor)
    # Front face at .921 is behind the chipped paint at .924. The two drip
    # returns stand at .324 behind the streaks, and connect through to the wall.
    f.box((0,2.917,.453),(6.942,.167,.916),'metal')
    f.box((0,2.854,.875),(6.981,.281,.092),'dirtyBlue')
    f.box((0,2.992,.886),(6.994,.042,.105),'dirtyMetal')
    f.box((0,2.741,.429),(2.088,.154,.198),'dark')
    f.box((0,2.661,.438),(1.953,.031,.122),'lamp')
    f.box((-.622,1.72,.116),(.554,.696,.238),'metal')
    for s in (-1,1):
        f.box((s*2.126,.102,.113),(2.183,.204,.218),'dark')
        f.box((s*3.159,2.478,.159),(.514,.711,.33),'metal')
        f.box((s*3.159,2.128,.166),(.534,.058,.342),'dark')
        f.beam((s*3.15,2.19,.314),(s*3.15,2.782,.868),.085,.079,'scorched',(1,0,0))
        for j in (0,1,2):
            f.box((s*(3.436-.137*j),2.849,.926),(.074,.176,.01),'dirtyGold')
        f.box((s*1.275,2.814,.39),(.052,.069,.751),'dirtyMetal')
    assert not (D/(KEY+'.png')).exists()
    m.save(KEY,atlas_fn=lambda signs,path:shared_uv())

def run(s):
    from install import execute
    from round56_studio import KEY as MAIN,core,photo,logs
    pts=[q for q in core() if q[0]=='stores']+[('sideDoor',[-67.15,1.78,-80.71],[1,123,0])]
    photo(s,'district56_door_before',pts)
    base={e['id']:e for e in read('district56_final')}
    now=scan(s,'district56_warehouse_start')
    assert all(i in now and unchanged(now[i],e) for i,e in base.items())
    assert all(e['name']==KEY+' LoadingBay' for i,e in now.items() if i not in base)
    lib=importpack(s,KEY)
    lib['material']=read(MAIN+'_lib')['material']
    write(KEY+'_lib',lib)
    ids=create(s,KEY,lib,read(KEY),now);write(KEY+'_ids',ids)
    try:s.update(list(ids),ActiveSelf=False)
    finally:s.update(list(ids),ActiveSelf=True,visible=True,materials=[lib['material']])
    s.save()
    execute(s,'build',['district56_release'])
    assert read('district56_release_build')['success']
    assert s.call('asset-open',assetId=s.id)['currentSceneAssetId']==s.id
    time.sleep(2)
    after=scan(s,'district56_release')
    assert set(after)==set(base)|set(ids)
    assert all(unchanged(after[i],e) for i,e in base.items())
    for i,q in ids.items():
        assert eq(after[i],props(q,lib)) and after[i]['visible'] and after[i]['ActiveSelf']
        checkbounds(s,i,q)
    old=read('district56_errors_before')
    for cat,items in logs(s,'release').items():
        errors=[v for v in items if v['id'] not in {e['id'] for e in old[cat]}]
        print(cat,'new errors',len(errors),str(errors[:1])[:159])
    return photo(s,'district56_door_after',pts)

if __name__=='__main__':build()

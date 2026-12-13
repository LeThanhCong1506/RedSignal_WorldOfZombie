"""D2 matched camera checks, import and readback through Studio only."""
from studio_v2 import D,read,write,vec,Studio
from publish import scan,unchanged,create,checkbounds,importpack,props,eq
from lights64_model import KEY,POD,PIN,positions,C
from round56_studio import photo
import sys
FOLDER='Assets/RedSignal/Architecture/V2'
BASE='lights64_survey'
def survey(s):
    from park62_pad import views
    assert not (D/(BASE+'.json')).exists(),'Do not overwrite matched pre-pass'
    s.scan(BASE)
    poses=views()[:4]+[('doors',[25.3,35.18,116.85],[24,180,0]),
        ('lamp',[22.06,37.94,113.81],[17,30,0]),
        ('edge',[19.76,34.46,104.14],[13,200,0]),
        ('park',[15.9,1.8,70.8],[-39,14,0]),
        ('approach',[27,40,87],[11,354,0])]
    photo(s,'lights64_pre',poses,(1024,640))
def guard(live):
    base=read(BASE)
    by={e['id']:e for e in base}
    assert set(by)<=set(live)
    for i,e in by.items():
        assert unchanged(live[i],e) and eq(live[i],{k:e[k] for k in ('isTrigger','modelOptimization','collidable') if k in e}),e['name']
    return set(live)-set(by)
def view(s,tag,names=()):
    pools=read('lights64_pre_poses')
    selected=[a for a in pools if not names or a[0] in names]
    assert len(selected)==(len(names) or len(pools))
    photo(s,'lights64_'+tag,selected,(1024,640))
def save_pack(s):
    file=KEY+'_lib'
    lib=read(file) if (D/(file+'.json')).exists() else {}
    if not lib.get('png'):
        a=s.call('asset-import',sourcePaths=[str(D/(KEY+'.png'))],directoryPath=FOLDER)['imported'][0]
        assert a['assetType']=='texture'
        lib.update(png=a['id']);write(file,lib)
    if not lib.get('material'):
        ref=s.call('asset-get',assetId=read('RS59Airbridge_lib')['material'])
        assert ref['shader']['name']=='BRMobile/UGC/DiffuseColor'
        a=s.call('material-create',directoryPath=FOLDER,materialName=KEY+'_Optics',shaderId=ref['shader']['id'],
                 parameters={'_Color':'#FFFFFFFF','_Brightness':3.8,'_MainTex':{'textureId':lib['png']},'_CullMode':2})
        lib['material']=a['id'];write(file,lib)
    lib=importpack(s,KEY)
    mat=s.call('asset-get',assetId=lib['material'])
    assert mat['paramValue']['_MainTex']['Texture']==lib['png']
    write('lights64_optics',mat)
    assert s.call('asset-save',assetId=lib['material'])['success']
    s.call('asset-refresh',targets=[lib['png'],lib['material']])
    return lib
def fixed(s):
    live=scan(s,'lights64_before')
    assert not guard(live)
    assert all((D/'lights64_pre'/(p[0]+'.png')).stat().st_size>4000 for p in read('lights64_pre_poses'))
    lib=save_pack(s)
    new=create(s,KEY,lib,read(KEY),live)
    write(KEY+'_ids',new)
    s.update(list(new),modelOptimization=1)
    check=scan(s,'lights64_fixed')
    assert guard(check)==set(new)
    for i,q in new.items():assert eq(check[i],props(q,lib)) and not check[i]['collidable']
    s.save()
    view(s,'pilot',('padOrbit62','padLift62','lamp','doors'))
def main():
    if not __debug__:raise ValueError('Safety checks disabled')
    cmd,*args=sys.argv[1:]
    s=Studio();s.prepare();s.resource('game-tools')
    if cmd=='survey':return survey(s)
    if cmd=='fixed':return fixed(s)
    if cmd=='views':return view(s,args[0],args[1:])
    from lights64_fx import run
    run(s,cmd,*args)
if __name__=='__main__':main()

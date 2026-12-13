"""An optical flash shared between the two D2 roof markers and light spill on the fascia."""
import math,numpy as np
from PIL import Image
from studio_v2 import read,write,D,vec
from geometry import Model,orient
from park62_pad import R,FLAT,LANDING
from lights64_model import C,PIN
from lights64_fx import settings,attach
from lights64_studio import FOLDER,KEY,view,guard
from publish import create,importpack,eq,scan

PACK='RS64Fresnel'
def gradient(signs,path):
    # sRGB falloff at the edges of the recess and centre band of the flash.
    tex=Image.new('RGB',(256,256))
    for v in range(256):
        for u in range(256):
            x=(u-127.5)/124
            t=((v%128)-63.5)/60
            if v<128:
                core=math.exp(-1.9*t*t)
                rgb=(255,18+core*107,5+core*56)
            else:
                g=math.exp(-3.1*(abs(x)**8+t*t))
                hot=math.exp(-15*(abs(x)**14+t*t))
                rgb=(6+hot*43,8+g*78+hot*163,11+g*37+hot*77)
            tex.putpixel((u,v),tuple(min(255,int(channel)) for channel in rgb))
    tex.save(path)
    return {'flash':(.01,.512,.99,.989),'strip':(.01,.011,.99,.489)}

def generate():
    assert not (D/(PACK+'_lib.json')).exists()
    m=Model()
    m.group('Pulse64',(0.,0.,0.))
    # Local mesh origin is the optical centre of a single emitter.
    # Small oversize compared to the dormant lens, so the flash reads from all sides.
    rings=[]
    for radius,y in ((.129,-.137),(.169,-.111),(.174,0),(.169,.097),(.134,.116)):
        ring=[np.array([math.sin(i*math.tau/16)*radius,y,math.cos(i*math.tau/16)*radius]) for i in range(16)]
        if rings:
            for i in range(16):
                a,b=rings[-1][i-1],rings[-1][i]
                m.quad([a,b,ring[i],ring[i-1]],'flash',[a[0],0,a[2]])
        rings.append(ring)
    m.group('Rim64',C)
    for i in range(8):
        rot=orient(i*45)
        if i%2: spans=[(0,1.51,.43)]
        elif i:spans=[(side*4.13,2.91,.45) for side in (-1,1)]
        else:spans=[(side*(FLAT+LANDING)*.5,2.25,.447) for side in (-1,1)]
        for x,w,drop in spans:
            points=[C+rot@[x+dx*(w*.5+.104),-drop+dy*.151,R[i%2]+.017]
                    for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1))]
            m.quad(points,'strip',rot[:,2])
    m.save(PACK,atlas_fn=gradient)
def load(s):
    k=PACK+'_lib'
    lib=read(k) if (D/(k+'.json')).exists() else {}
    if not lib.get('png'):
        ref=s.call('asset-import',sourcePaths=[str(D/(PACK+'.png'))],directoryPath=FOLDER)['imported'][0]
        assert ref['assetType']=='texture'
        lib['png']=ref['id'];write(k,lib)
    if not lib.get('material'):
        ref=read('lights64_optics')
        a=s.call('material-create',directoryPath=FOLDER,materialName=PACK+'_Glow',shaderId=ref['shader']['id'],
                 parameters={'_Color':'#FFFFFFFF','_Brightness':3.15,'_MainTex':{'textureId':lib['png']},'_CullMode':2})
        lib['material']=a['id'];write(k,lib)
    lib=importpack(s,PACK)
    assert s.call('asset-save',assetId=lib['material'])['success']
    mat=s.call('asset-get',assetId=lib['material'])
    assert mat['paramValue']['_MainTex']['Texture']==lib['png']
    write('lights64_fresnel',mat)
    ref=settings(s,dict(MaxParticles=1,RateOverTime=1,Duration=4,Loop=True,LifetimeRandomness=0,
                     Lifetime=.38,StartSpeed=0,Radius=0,Angle=0,Size=1,
                     RenderMode=4,RenderMesh=lib['meshes']['Pulse64'],Material=lib['material']))
    before=scan(s,'lights64_second')
    allowed={PACK+' Rim64','D2 warning pulse 1','D2 warning pulse 2'}
    assert all(before[i]['name'] in allowed for i in guard(before)-set(read(KEY+'_ids')))
    rows=[q for q in read(PACK) if q['name']=='Rim64']
    ids=create(s,PACK,lib,rows,before)
    write(PACK+'_ids',ids)
    s.update(list(ids),modelOptimization=1)
    attach(s,ref,PIN)
    view(s,'second',('park','lamp','padOrbit62','padLift62'))

if __name__=='__main__':generate()

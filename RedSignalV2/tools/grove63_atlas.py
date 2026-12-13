"""Procedural foliage materials. Shared 2K texture includes the existing masonry and signs."""
from PIL import Image,ImageDraw
import random,math
import numpy as np
from park62_garden import atlas as district
from finishes import PALETTE
from pathlib import Path

# Palette in sRGB. Brightest tones are reserved for lit edges and flower heads.
LEAVES=dict(blade='609343',blade2='9db454',fern='477b49',wine='94514d',
            dry='d3a563',stalk='759153',ivory='fff1bf',pollen='ffd14a',coral='fd8051',lilac='c8a1d5',
            palmBark='9b785c',palm='47783d',palm2='879e42',palmDry='b79657',nut='9e642c',
            silver='96b687',gold='edab39',fire='dc652c',elm='729944',bark63='755343',twig='69513e')
FIELDS=dict(pine63=('275540','5d834c','8cab53'),lime63=('465e33','889d45','beb947'),
            oak63=('763522','cc6b25','ffb343'),sun63=('95441b','e89926','ffd34c'),
            laurel63=('224337','497751','92a564'),hedge63=('2b502c','728b39','b0bc62'),
            claret63=('4a282d','964637','d36b43'),myrtle63=('233d32','356749','6d9c76'))

def rgb(s):return np.array(list(bytes.fromhex(s)),float)
def color(a):return tuple(int(np.clip(v,0,255)) for v in a)
def stamp(uv,key,im,tile,x,y,size):
    im.paste(tile,(x,y))
    uv[key]=((x+3)/2048,1-(y+size-3)/2048,(x+size-3)/2048,1-(y+3)/2048)

def leaf_tile(rng,k,c):
    y,x=np.indices((128,128));s=(127-y)/127.;u=(x-63.5)/62
    grain=rng.normal(0,4,x.shape)
    if k in ('palmBark','bark63','twig'):
        ridges=np.sin(43*u+np.sin(y*.118+u*3)*.62)+np.sin(113*u+np.sin(y*.215)*.95)*.53
        f=grain*1.4+20*ridges+np.cos(6.28*u)*11
        if k=='palmBark':
            a=np.cos((y+2*np.sin(x*.1))*.195)
            f+=np.where(a>.86,-36,np.where(a<-.96,21,0))
        else:f+=np.where(np.sin(17*u+np.sin(y*.07)*.6)<-.855,-19,0)
    elif k in ('ivory','pollen','coral','lilac'):
        f=grain*.58+18*s-28*(1-s)**3+8*np.cos(u*18+s*2)
        if k=='pollen':f+=rng.normal(0,19,x.shape)
    else:
        vein=abs(np.sin((s-.166*abs(u)**.8-.015*u)*math.pi*11))
        f=grain+22*np.exp(-vein**2*34)+39*np.exp(-u*u*1500)+np.cos(u*101)*4
        f+=np.where(abs(u)>.94,10,0)+(s-.48)*49-11*abs(u)
        if k in ('palm','palm2','palmDry'):f+=np.sin(62*u+s*2)*8
    arr=np.clip(rgb(c)[None,None,:]+f[...,None],0,255).astype(np.uint8)
    return Image.fromarray(arr)

def field(seed,tints):
    """Dappled branchlets, individual almond-shaped blades, midribs and contact shade."""
    r=random.Random(seed);rng=np.random.default_rng(seed)
    a,b,c=map(rgb,tints)
    im=Image.new('RGB',(512,512),color(a*.61))
    d=ImageDraw.Draw(im)
    for layer in range(4):
        for j in range((112,141,158,104)[layer]):
            u,v=r.uniform(-20,532),r.uniform(-20,532)
            direction=r.uniform(0,math.tau)
            size=r.uniform(.65,1.46)*(1.28-.147*layer)
            base=r.uniform(.32,.84)+layer*.132
            delta=r.uniform(.11,.31)
            for n in range(7):
                t=direction+r.uniform(-.19,.19)+(-1 if n%2 else 1)*(.81-n*.054)
                x,y=u+math.cos(direction)*n*7*size,v+math.sin(direction)*n*7*size
                w=r.uniform(4.8,9.3)*size
                l=r.uniform(14,29)*size;X,Y=math.cos(t),math.sin(t)
                def pt(long,side):
                    return (x+l*long*X+w*side*Y,y+l*long*Y-w*side*X)
                q=r.uniform(.12,.82)
                tone=((a*(1-q)+b*q) if layer<2 else (b*q+c*(1-q)))*base
                if layer==2 and r.random()<.33:tone=a*1.13
                side=pt(.53,1.18)
                d.polygon([pt(0,0),pt(.51,-1.17),pt(1.13,.03),side],color(tone*.43))
                d.polygon([pt(0,0),pt(.36,1),pt(.74,.59),pt(1,0)],color(tone))
                d.polygon([pt(0,0),pt(.32,-.87),pt(.7,-.63),pt(1,0)],color(tone*(1+delta)))
                if n%3==1:d.line([pt(.03,0),pt(.95,0)],color(tone*1.33),width=1)
    tile=np.array(im.resize((256,256),Image.Resampling.LANCZOS),float)
    y,x=np.indices((256,256))
    noise=rng.normal(0,3,(256,256))+np.sin(y*.045+x*.023)*3
    return Image.fromarray(np.clip(tile+noise[...,None],0,255).astype('uint8'))

def build(used,signs,path):
    assert len(signs)<=8
    uv=district(signs,path)
    with Image.open(path) as source:im=source.convert('RGB')
    slots=[i for i,k in enumerate(PALETTE) if k not in used]
    assert len(slots)>=len(FIELDS),slots
    for (k,tints),i in zip(FIELDS.items(),slots):
        stamp(uv,k,im,field(71635+i,tints),i%8*256,i//8*256,256)
    rng=np.random.default_rng(6321)
    for i,(k,c) in enumerate(LEAVES.items()):
        stamp(uv,k,im,leaf_tile(rng,k,c),i%16*128,1152+i//16*128,128)
    # Preserve the masonry tones under the same shader, lift vegetation locally.
    assert used<=uv.keys(),used-uv.keys()
    im.save(path)
    return uv

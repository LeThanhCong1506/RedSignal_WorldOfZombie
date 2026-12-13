"""Original repeating road, façade and ground textures with independent padded UVs."""
from PIL import Image,ImageDraw
import numpy as np
from finishes import PALETTE
from outbreak_surface import atlas,SWATCHES,fracture
import random

def tiles():
    rng=np.random.default_rng(9073);r=random.Random(9073)
    y,x=np.indices((256,256),dtype=float)
    def noise(a,b=None):
        return np.array(Image.fromarray(rng.normal(size=(b or a,a)).astype('f')).resize((256,256),Image.Resampling.BICUBIC))
    def im(color,level):
        return Image.fromarray(np.clip(np.asarray(color)+level[:,:,None],0,255).astype('uint8'))
    grain=noise(256);cloud=noise(19);dirt=noise(4);scuff=noise(80,6)
    level=grain*6+cloud*6+dirt*10+scuff*4
    # A single blade with a midrib, veins, insect damage, and a dark base.
    mid=x-127+11*np.sin(y*.021)
    green=grain*4+cloud*6+12*np.sin(y*.012)+10*np.sin((y-abs(mid)*.44)*.156)-abs(mid)*.18
    green+=np.where(abs(mid)<3,39,0)-np.maximum(0,y-129)*.219
    yield 'foliage',im([111,136,67],green)
    mulch=im([85,67,46],grain*12+cloud*9+scuff*8)
    d=ImageDraw.Draw(mulch,'RGBA')
    for j in range(1122):
        u=r.randrange(256);v=r.randrange(256);dx=r.randrange(-10,10);dy=r.randrange(-6,8)
        d.line((u,v,u+dx,v+dy),(42,26,21,133),r.randint(2,4))
        d.line((u,v,u+dx,v+dy),r.choice([(157,109,64,95),(87,73,57,110),(175,146,97,135)]),2)
    yield 'mulch',mulch
    slate=im([114,116,109],level*.57)
    d=ImageDraw.Draw(slate,'RGBA')
    for i in range(4):
        for j in range(4):
            l=6+i*61;t=7+j*61
            c=r.choice([(53,65,72),(72,84,86),(58,75,79),(61,69,78),(65,71,73)])
            d.rectangle((l+2,t+8,l+59,t+57),(40,46,48));d.rectangle((l+4,t+10,l+58,t+54),c)
            d.polygon([(l+5,t+12),(l+54,t+12),(l+8,t+43)],(172,194,207,28))
            for off in (21,40):d.line((l+off,t+9,l+off,t+55),(42,49,52,210),2)
            if (i,j)==(1,1):d.rectangle((l+23,t+13,l+38,t+51),(160,140,97,155))
            d.line((l+2,t+58,l+59,t+58),(155,157,159),2)
    yield 'slate',slate
    plaster=im([150,149,137],level+np.minimum(0,noise(27,4)-.5)*28)
    yield 'stainWall',plaster
    pane=im([52,68,72],level*.51+12*np.sin((x+y)*.027))
    fracture(pane,r,False)
    d=ImageDraw.Draw(pane);d.rectangle((5,5,250,250),outline=(39,47,53),width=10)
    d.line((16,15,238,15),(90,100,103),4)
    yield 'crackedBay',pane
    # Long dark inverted bands and small ripples inside the puddle.
    water=im([68,78,85],grain*3+cloud*2+noise(120,2)*3+noise(10,64)*7+noise(13,2)*10)
    d=ImageDraw.Draw(water,'RGBA')
    for j in range(90):
        u=r.randrange(256);v=r.randrange(256);w=r.randint(3,26)
        d.line((u,v,u+w,v+r.randrange(-1,2)),(166,182,187,r.randrange(12,83)),r.randrange(1,3))
    for i in (0,1,2):
        l=57+i*61;t=43+i*43
        for k in (9,14):d.arc((l-k,t-k/3,l+k,t+k/3),10,273,(181,196,212,82),1)
    yield 'rain',water
    tire=im([41,43,45],level*.49)
    d=ImageDraw.Draw(tire,'RGBA')
    for j in range(0,256,17):
        for u in (16,90,166):
            d.line((u,j,u+40,j+9,u+72,j+3),(105,103,97,103),4)
    yield 'tread',tire
    patch=im([72,71,68],grain*11+cloud*5+scuff*5+noise(9,7)*3)
    d=ImageDraw.Draw(patch,'RGBA')
    for i in range(8):
        px=r.randint(9,244);py=r.randint(0,256)
        for j in range(r.randrange(4,12)):
            nx=px+r.randrange(-11,12);ny=py+r.randrange(2,12)
            d.line((px,py,nx,ny),(16,19,18,162),2)
            d.line((px+2,py,nx+2,ny),(156,138,120,104))
            px=nx;py=ny
    yield 'patch',patch

def provide(m):
    used={k for faces in m.faces.values() for _,k,_ in faces}
    def pack(signs,path):
        uv=atlas(signs,path)
        free=[k for k in list(PALETTE)+list(SWATCHES) if k not in used]
        with Image.open(path) as file:out=file.copy()
        for name,tile in tiles():
            if name not in used:continue
            assert free,name
            key=free.pop()
            l,b,r,t=uv.pop(key)
            uv[name]=l,b,r,t
            out.paste(tile,(round(2048*l)-5,round(2048*(1-t))-5))
        assert not used-set(uv),used-set(uv)
        out.save(path)
        return uv
    return pack

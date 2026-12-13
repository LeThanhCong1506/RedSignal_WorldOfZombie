"""One texture atlas and independent moving parts for the two rescue stops."""
from studio_v2 import D,read,write
from geometry import Model,export
from PIL import Image, ImageDraw,ImageFont
import numpy as np
import finishes
from density58_cars import compact
import extraction59_escape as escape, extraction59_park as park
import extraction59_pad as pad, extraction59_lift as lift
KEY='RS59Airbridge'
BASE='extraction59_before'
MODULES=(escape,park,lift,pad)

def atlas(signs,path):
    assert len(signs)<=48
    uv=finishes.atlas(signs,path)
    with Image.open(path) as sheet:im=sheet.convert('RGB')
    r=np.random.default_rng(5911)
    y,x=np.indices((256,256))
    palette=dict(bay='324637',olive='52623d',sage='65754c',reed='998657',
                 soil='453e32',bark='63534a',flyer59='c9bda3',letter59='ece6d5')
    for i,(key,c) in enumerate(palette.items()):
        field=r.normal(0,6,(256,256))
        if i<4:
            mid=128+np.sin(y*.013)*8
            field+=np.cos((np.abs(x-mid)*.45+y)*.28)*6+(y-128)*.24
            field+=np.where(abs(x-mid)<4,19,0)-abs(x-mid)*.08
        elif key=='soil':field+=r.normal(0,13,(256,256))
        elif key=='bark':field+=np.sin(1.47*x+y*.09)*6+np.cos(x*.27+np.sin(y*.037))*14
        tile=Image.fromarray(np.clip(np.array(finishes.rgb(c))+field[...,None],0,255).astype('uint8'))
        if i>=6:
            d=ImageDraw.Draw(tile)
            d.rectangle((12,12,244,48),fill='#8e3723' if i==6 else '#2f574a')
            font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',24)
            d.text((20,15),'MISSING' if i==6 else 'NORTH PARK',font=font,fill='white')
            for j in range(13):
                d.rectangle((16,60+j*13,105+r.integers(0,78),64+j*13),'#6a6460')
            d.rectangle((138,58,239,145),'#415357')
            d.ellipse((170,63,200,111),'#8f918a')
            d.ellipse((150,105,221,143),'#777e79')
        a=i%8*256;b=1792
        im.paste(tile,(a,b))
        uv[key]=((a+5)/2048,1-(b+251)/2048,(a+251)/2048,1-(b+5)/2048)
    im.save(path)
    return uv

def assemble(scene):
    model=Model()
    patches={}
    for module in MODULES:
        before=set(model.groups)
        module.build(model,scene)
        change=module.changes(scene)
        assert not patches.keys() & change.keys()
        patches.update(change)
        assert before<set(model.groups)
    # Separate roof paint, never parent it to the future sliding panels.
    model.group('Rim59',(14.,33.5,83.))
    for angle in (0,10,28,48,71,94,117,140,161):
        t=np.radians(angle)
        r=7.12 if angle<20 else 7.55
        park.arrow(model,14+r*np.sin(t),33.535,84+r*np.cos(t),90+angle,'yellow',1.085)
        if angle in (28,71,117,161):
            x=14+9.65*np.sin(t)
            z=84+9.65*np.cos(t)
            model.box((x,33.553,z),(.787,.09,.252),'dark',angle-90)
            model.box((x,33.613,z),(.606,.045,.138),'lamp',angle-90)
    return model,patches

def build():
    assert not (D/(KEY+'_lib.json')).exists(),'Create a separately versioned revision for mounted assets'
    scene=read(BASE)
    model,delta=assemble(scene)
    write('extraction59_changes',delta)
    model.save(KEY,atlas_fn=atlas)
    stats,data=compact(D/(KEY+'.obj'))
    src=D/(KEY+'_welded.obj')
    src.write_text(data,encoding='ascii')
    export(src,D/(KEY+'.fbx'))
    write(KEY,[dict(q,triangles=stats[q['name']]['after']) for q in read(KEY)])
    write('extraction59_cost',stats)
    print({k:sum(q[k] for q in stats.values()) for k in next(iter(stats.values()))},len(delta))
if __name__=='__main__':build()

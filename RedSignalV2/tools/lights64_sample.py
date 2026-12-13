"""Observe real frames in Studio. Never synthesize an on/off transition."""
from studio_v2 import Studio,D,write,read,vec
import numpy as np
from PIL import Image
from publish import eq
import time

def signal(path):
    with Image.open(path) as image:
        im=np.asarray(image.convert('RGB'))
    # Frame is 1024 x 640. Tests both lenses separately and ignores sky and trim.
    result=[]
    for x,y in [(538,263),(970,209)]:
        a=im[y-17:y+17,x-16:x+16,:]
        result.append([round(float(a[:,:,i].mean()),2) for i in range(3)])
    return result

def capture(s):
    origin=s.call('camera-get-state')
    _,p,r=next(a for a in read('lights64_pre_poses') if a[0]=='lamp')
    samples=[]
    try:
        s.call('camera-set-state',position=vec(*p),rotation=vec(*r))
        start=time.monotonic()
        for i,pause in enumerate((.4,.17,.53,.31,.76,.23,.62)):
            time.sleep(pause)
            name='lights64_phases/pin'+str(i)
            s.photo(name,1024,640)
            sample=dict(shot=i,received=round(time.monotonic()-start,2),rgb=signal(D/(name+'.png')))
            samples.append(sample)
            write('lights64_samples',samples)
            print(sample,flush=True)
    finally:
        s.call('camera-set-state',**origin)
        assert eq(s.call('camera-get-state'),origin,.001)

if __name__=='__main__':
    s=Studio();s.prepare()
    capture(s)

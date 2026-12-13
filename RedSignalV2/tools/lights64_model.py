"""Flush markers for D2 and the two obstruction lights on its lift housing."""
from studio_v2 import read,write,D
from geometry import Model,orient,xyz
from park62_pad import C,R
import math,numpy as np
from PIL import Image

KEY='RS64Signals'
POD=tuple((25.3+x,36.7315,116.48) for x in (-1.57,1.57))
PIN=tuple((x,y+.482,z) for x,y,z in POD)
def positions():
    greens=[]
    for i in range(8):
        slots=[0] if i%2 else [x for x in (-5.36,-2.68,0,2.68,5.36) if i or abs(x)>3]
        for x in slots:
            greens.append((C+orient(i*45)@[x,.055,R[i%2]-.184],i*45))
    amber=[C+[s*1.033,.009,d] for s in (1,-1) for d in (6.635,7.12,7.605,8.09)]
    return greens,amber

def optics(signs,path):
    assert not signs
    # One small RGB texture shared by the shields, stepped contacts and diffusers.
    swatches=dict(green=(7,229,68),mint=(61,254,147),jade=(3,95,32),
                  gold=(248,119,4),warm=(254,192,31),saffron=(132,57,3),
                  red=(232,7,3),ruby=(122,3,2),rose=(245,22,6),
                  iron=(10,13,17),rim=(25,31,37),seal=(4,5,7),bolt=(46,50,56),
                  garnet=(73,5,4))
    im=Image.new('RGB',(128,128));uv={}
    for i,(key,band) in enumerate(swatches.items()):
        x,y=i%4*32,i//4*32
        for v in range(32):
            for u in range(32):
                k=1 if key in ('seal','iron','bolt','rim') else .806+.184*math.sin(math.pi*v/31)+.045*math.cos(u*1.65)
                im.putpixel((x+u,y+v),tuple(min(255,round(k*a)) for a in band))
        uv[key]=((x+3)/128,1-(y+29)/128,(x+29)/128,1-(y+3)/128)
    im.save(path)
    return uv

def geometry():
    m=Model()
    m.group('Deck64',C)
    greens,amber=positions()
    # Build only the exposed rim and lens facets. Existing bezels remain below.
    def marker(p,yaw,width,depth,keys,height):
        prev=None
        rot=orient(yaw)
        for ratio,h,k in [(1,-.002,keys[0]),(1,.41*height,keys[0]),(.77,.92*height,keys[1]),(.48,height,keys[2])]:
            ring=[p+rot@[width*u*ratio*.5,h,depth*v*ratio*.5] for u,v in ((-1,-1),(-1,1),(1,1),(1,-1))]
            if prev is not None:
                for j in range(4):
                    a,b=prev[j-1],prev[j]
                    m.quad([a,b,ring[j],ring[j-1]],k,(a+b)*.5-p+[0,.006,0])
            prev=ring
        m.quad(ring,keys[2],[0,1,0])
    for p,yaw in greens:
        marker(p,yaw,.349,.163,('jade','green','mint'),.059)
    for p in amber:
        m.box(p+[0,-.002,0],(.169,.010,.357),'seal')
        marker(p+[0,.004,0],0,.105,.284,('saffron','gold','warm'),.011)
    for s in (1,-1):
        for k in range(3):
            p=C+[s*(.75+k*.44),.011,5.82]
            m.quad([p+[x,0,z] for x,z in ((-.118,-.044),(-.118,.044),(.118,.044),(.118,-.044))],'gold',[0,1,0])
    m.group('Cabin64',(25.3,36.7315,116.48))
    for base in POD:
        p=np.array(base)
        m.box(p+[0,.026,0],(.451,.061,.451),'iron')
        for x in (-.177,.177):
            for z in (-.177,.177):
                m.box(p+[x,.061,z],(.044,.015,.044),'bolt')
        def collar(h,b,r,c,n=12):
            m.tube(p+[0,h,0],p+[0,b,0],r,c,n)
        collar(.054,.104,.184,'rim')
        collar(.104,.232,.089,'iron')
        collar(.145,.18,.091,'gold')
        collar(.232,.307,.18,'seal')
        collar(.307,.337,.184,'rim')
        collar(.337,.595,.153,'red',16)
        for h in (.361,.427,.493,.559):
            for i in range(16):
                a,b=[np.array([.157*math.cos(t),0,.157*math.sin(t)]) for t in (math.tau*i/16,math.tau*(i+1)/16)]
                m.quad([p+a+[0,h,0],p+b+[0,h,0],p+b+[0,h+.023,0],p+a+[0,h+.023,0]],'rose',a+b)
        collar(.595,.621,.171,'iron')
        collar(.621,.643,.134,'ruby')
        collar(.643,.657,.09,'red')
    return m

def generate():
    assert not (D/(KEY+'_lib.json')).exists()
    m=geometry()
    m.save(KEY,atlas_fn=optics)
    print([q['triangles'] for q in read(KEY)])
if __name__=='__main__':generate()

"""Exterior steel escape at Meridian. Skin only, on top of the surveyed V2 stairs."""
from geometry import xyz
import numpy as np


def build(m, scene):
    by_id = {e['id']: e for e in scene}
    # The four outboard rails are still independent. St010/11/12 hold the treads.
    rails = [by_id[i] for i in ('Pq2WvtHr','dHoaDIY3','RFEOytRN','ornFnozW')]
    for j, rail in enumerate(rails):
        assert rail['ActiveSelf'] and 'Fire escape outside rail' in rail['name']
        assert np.allclose(xyz(rail), (-13.6,2.3+2*j,41.792 if j%2 else 45.53), atol=.002)
    assert any(e['name']=='RS35Static St011' and e['ActiveSelf'] for e in scene)
    m.group('NorthEscape', (-13.6,4.6,43.5))
    B=m.box

    def beam(a,b,w,h,key):
        """Sloped steel rectangular section with plumb end cuts."""
        dx, dz = b[0]-a[0], b[2]-a[2]
        n = np.array([-dz,0.,dx]) * (.5*w/np.hypot(dx,dz))
        v = np.array([0,h*.5,0])
        a,b=np.array(a),np.array(b)
        for side in (1,-1):
            for f,t in ((n*side,v),(v*side,n)):
                m.quad([a+f-t,b+f-t,b+f+t,a+f+t],key,f)
            c=a if side<0 else b
            m.quad([c-n-v,c+n-v,c+n+v,c-n+v],key,(b-a)*side)

    def tread_face(x,y,z,w,d,key):
        m.quad([(x+s*w*.5,y,z+t*d*.5) for s,t in ((-1,-1),(-1,1),(1,1),(1,-1))],
               key,(0,1,0))

    for j in range(4):
        sign = 1 if j%2==0 else -1
        x0,x1 = -13.6-4.2*sign,-13.6+4.2*sign
        y0 = .2+2*j
        z,w = (44.64,1.831) if sign==1 else (42.477,1.397)
        for k in range(12):
            # High-contrast folded edge, serrated insert and a small exposed end.
            x=x0+sign*(k+.5)*.7
            y=y0+(k+1)/6
            tread_face(x,y+.005,z,.54,w-.21,'grid')
            tread_face(x-.291*sign,y+.009,z,.105,w-.174,'warning' if k in (0,11) else 'chrome')
            tread_face(x-.292*sign,y+.012,z,.038,w-.223,'rubber')
            B((x-.353*sign,y-.023,z),(.026,.054,w-.16),'metal')
            # A thin steel kickplate covers the 17 mm gap between original steps.
            B((x-.287*sign,y-.143,z),(.045,.067,w-.12),'dark')
        for side in (1,-1):
            outer=side==sign
            zz=z+side*(w*.5-.018)
            # Two folded steel channels with contrasting flanges on each flight.
            for height,width,depth,key in [(-.08,.067,.27,'trim'),(-.213,.115,.035,'metal'),(.066,.102,.025,'metal')]:
                beam((x0,y0+height,zz),(x1,y0+2+height,zz),width,depth,key)
            guard=xyz(rails[j])[2] if outer else zz
            # Retain the existing top tube and posts on the outboard side.
            if not outer:
                beam((x0,y0+1.1,guard),(x1,y0+3.1,guard),.075,.075,'warning')
            for h in (.39,.76):
                beam((x0,y0+h,guard),(x1,y0+2+h,guard),.041,.046,'metal')
            for i in range(0,13):
                x=x0+i*.7*sign
                sy=y0+i/6
                thickness=.072 if i%3==0 else .033
                B((x,sy+.562,guard),(thickness,1.045,thickness),'dark' if i%3==0 else 'metal')
                if i%3==0:
                    B((x,sy+.057,guard),(.137,.156,.13),'black')
                    B((x,sy+1.061,guard),(.101,.106,.116),'amber')
                    B((x,sy+.059,guard+side*.071),(.053,.056,.018),'chrome')
        # Close off the short ends of the stair well, leaving passage across the landings.
        if j<3:
            for h in (.39,.76,1.10):
                B((x1,y0+2+h,43.441),(.067,.064,.554),'warning' if h>1 else 'metal')

    def level_guard(a,b,y):
        """Return rails around the exposed perimeter of each switchback deck."""
        x,z=a
        X,Z=b
        for h in (.39,.76,1.10):
            beam((x,y+h,z),(X,y+h,Z),.061,.065,'warning' if h>1 else 'metal')
        length=np.hypot(x-X,z-Z)
        for t in np.linspace(0,1,int(np.ceil(length/.68))+1)[1:]:
            u,v=x+(X-x)*t,z+(Z-z)*t
            B((u,y+.56,v),(.063,1.1,.063),'dark')
            B((u,y+.085,v),(.136,.158,.14),'metal')

    for j in range(4):
        x = -8.4 if j%2==0 else -18.8
        y=2.2+j*2
        side=1 if j%2==0 else -1
        start,end=x-1.00*side,x+.988*side
        level_guard((start,45.53),(end,45.53),y)
        level_guard((end,45.53),(end,41.792),y)
        if j<3:
            level_guard((end,41.792),(start,41.792),y)
        else:
            # Top landing meets the existing roof bridge. No bars across the opening.
            level_guard((end,41.792),(-19.59,41.792),y)
            for xx,depth in [(-19.59,42.66),(-17.71,41.79)]:
                for h in (.34,.67):
                    B((xx,y+h,(depth+40.91)/2),(.051,.05,depth-40.91),'metal')
                for zz in (40.96,depth-.074):
                    B((xx,y+.467,zz),(.061,.947,.066),'dark')
            tread_face(-18.65,8.209,41.35,1.733,.78,'grid')
        for jz in (-1,1):
            zz=43.68+1.93*jz
            B((x,y-.19,zz),(2.115,.069,.039),'chrome')
            B((x,y-.032,zz),(2.129,.058,.044),'metal')
            for u in (-.68,-.46,-.24):
                B((x+side*u,y-.105,zz+jz*.023),(.122,.099,.022),'warning')
            px=-8.5 if side==1 else -18.8
            pz=45.463 if jz==1 else 41.919
            for d in (-1,1):
                beam((px,y-.97,pz),(x+d*.914,y-.257,pz),.081,.122,'metal')
            B((px,y-.888,pz),(.235,.25,.178),'trim')
        B((x+1.05*side,y-.151,43.68),(.067,.148,3.842),'trim')
        for k in range(3):
            tread_face(x,y+.007,42.44+1.241*k,1.842,1.209,'grid')
        # Under-deck joists spanning the bay, outside the walking envelope.
        for z in (42.803,44.512):
            B((x,y-.327,z),(2.053,.149,.128),'metal')

    for x in (-18.8,-8.5):
        for z in (41.919,45.463):
            base=.209 if x<-15 and z>44 else .05
            B((x,base+.047,z),(.317,.093,.275),'metal')
            B((x,base+.225,z),(.205,.289,.178),'trim')
            for yy in (.214,.385):
                B((x,base+yy,z),(.214,.066,.186),'warning')
            # Recessed flanges make the long vertical supports read as structural steel.
            for side in (-1,1):
                B((x+side*.089,4.228,z),(.027,7.866,.181),'trim')

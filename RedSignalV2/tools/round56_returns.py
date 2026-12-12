"""Second visual pass. Service balconies, screen damage and water stains above the shopfront."""
from studio_v2 import D,read,write
from geometry import Model,xyz
from outbreak_props import Frame
from outbreak_fleet import shared_uv
from side_wear import split,leak
from side_central import rag,cable
import random
KEY='RS56Returns'
def cradle(f,u,h,seed,flag=None):
    # Wall-mounted maintenance grating. Open ribs leave the wall visible.
    f.box((u,h,.435),(2.24,.075,.842),'scorched')
    f.box((u,h+.052,.423),(2.161,.036,.792),'grid')
    f.box((u,h,.862),(2.284,.112,.058),'dirtyMetal')
    for s in (-1,1):
        x=u+s*1.062
        f.box((x,h-.293,.055),(.099,.921,.112),'dirtyMetal')
        f.beam((x,h-.685,.078),(x,h-.014,.785),.062,.063,'rust',(1,0,0))
        f.box((x,h+.521,.826),(.053,1.042,.06),'dirtyMetal')
        f.box((x,h+1.03,.417),(.051,.051,.834),'dark')
        f.box((x,h+.574,.423),(.052,.034,.831),'dirtyMetal')
        f.box((x,h+.974,.054),(.171,.214,.108),'dirtyMetal')
    for y in (.531,1.035):
        f.box((u,h+y,.839),(2.229,.055,.05),'dirtyMetal')
    for dx in (-.789,-.54,-.288,0,.28,.569,.835):
        f.box((u+dx,h+.549,.837),(.018,.967,.028),'dark')
    if flag:
        rag(f,u-.234,h+1.051,.871,1.135,1.626,flag,seed)
    else:
        f.box((u+.414,h+.419,.36),(.982,.694,.51),'dirtyWhite')
        f.box((u+.352,h+.411,.623),(.752,.538,.024),'vents')
        f.box((u+.816,h+.354,.629),(.085,.197,.027),'rust')
        cable(f,[(u+.766,h+.388,.36),(u+1.09,h+.321,.218),(u+1.172,h-.529,.196),(u+.952,h-1.34,.399),(u+.71,h-1.54,.398)])
    leak(f,u+.875,h-.029,.019,random.Random(seed),1.813)

def pier(f,x,h,seed):
    # Exterior riser fractured just below a collar. The run is secured to the masonry.
    start=h-3.59
    f.tube((x,start,.32),(x,h+3.187,.32),.075,'dirtyMetal',8)
    f.tube((x,h+3.184,.32),(x,h+3.279,.027),.076,'rust',8)
    for y in (start+.146,h+.603,h+2.951):
        f.box((x,y,.162),(.105,.069,.321),'dark')
        f.tube((x,y-.04,.32),(x,y+.04,.32),.098,'rust',8)
    f.tube((x,start,.32),(x-.14,start-.209,.421),.077,'rust',7)
    f.tube((x-.14,start-.209,.421),(x-.147,start-.222,.428),.064,'black',7)
    leak(f,x-.1,start,.019,random.Random(seed),min(start-3.22,2.21))

def build():
    data={e['name']:e for e in read('district56_reopen')}
    m=Model()
    def wall(stem,side):
        e=data['UD '+stem+' occupied floors']
        x,y,z=xyz(e);w,h,d=xyz(e,'scale');base=y-h/2
        assert abs(base)<.16 and h>25 and xyz(e,'rotation') in ((0,0,0),(0,180,0))
        return Frame(m,(x,base,z+side*d/2),0 if side==1 else 180)
    m.group('WardWest',(-78,8,-40.9))
    f=wall('West terraces 0',-1)
    cradle(f,-2.24,9.506,829,'dirtyRed')
    pier(f,-5.259,9.36,3981)
    split(f,-4.49,7.853,.021,1.753,1.867,random.Random(490))
    f=wall('West terraces 1',-1)
    cradle(f,4.036,6.364,1239)
    split(f,2.218,10.996,.021,1.743,1.84,random.Random(851),False)
    f=wall('West terraces 2',-1)
    pier(f,5.231,9.36,3503)
    # Cable line crosses the service passage well above the walking clearance.
    for z in (-39.29,-38.28):
        for x in (-79.404,-76.596):
            m.box((x,8.391,z),(.175,.214,.14),'rust')
        for j in range(8):
            def point(t):return (-79.4+2.8*t,8.39-4*t*(1-t)*(.34 if z<-39 else .52),z)
            m.tube(point(j/8),point((j+1)/8),.022,'rubber',5)
    m.group('WestShops',(-81,7,2.4))
    cradle(wall('West shops 0',1),1.391,6.369,568)
    pier(wall('West shops 1',1),-5.376,9.36,969)
    m.group('SouthShades',(-70,7,-69.4))
    cradle(wall('South terrace 1',-1),.977,6.338,68,'dirtyWhite')
    pier(wall('South terrace 0',-1),-5.176,9.36,48)
    cradle(wall('South terrace 2',-1),-3.231,9.512,341)
    m.group('RailRisers',(158,9,40))
    cradle(wall('East maintenance terrace 1',1),-2.212,6.331,123,'dirtyBlue')
    pier(wall('East maintenance terrace 2',1),5.31,9.36,237)
    m.group('RailService',(126,8,78))
    cradle(wall('Eastern rail court 1',1),3.268,6.342,323)
    pier(wall('Eastern rail court 1',1),-5.381,12.48,156)
    m.group('NorthService',(-165,8,118))
    cradle(wall('West terrace 9',1),-2.164,6.328,451,'dirtyGold')
    pier(wall('West terrace 9',1),4.42,9.36,507)
    cradle(wall('West terrace 10',-1),4.567,9.529,9)
    uv=shared_uv()
    assert all(k not in ('tile','ceiling') and k in uv for f in m.faces.values() for _,k,n in f)
    assert not m.signs and not (D/(KEY+'.png')).exists()
    m.save(KEY,atlas_fn=lambda labels,path:uv)
    for q in read(KEY):
        assert not q['colliders'] and q['pos']['y']+q['low'][1]>3

if __name__=='__main__':build()

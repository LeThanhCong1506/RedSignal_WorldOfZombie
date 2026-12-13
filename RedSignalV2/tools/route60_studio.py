"""Capture matched images without touching the user's desktop or changing game cameras."""
import sys
from studio_v2 import Studio,read,write,D
from round56_studio import photo
import extraction59_pad as old

def anchors():
    angles=[
        ('gateA',[-42,1.84,-142.8],[4,1,0]),
        ('apronA',[-38,35,-123],[89.985,0,0]),
        ('triageA',[-39,1.75,-112],[5,16,0]),
        ('frontB',[-27,1.83,-104.66],[4,55,0]),
        ('exitB',[-20.93,1.76,-85.37],[5,0,0]),
        ('groundB',[-33.56,44,-92],[89.985,0,0]),
        ('arcB',[-22.65,1.8,-73.8],[4,330,0]),
        ('marketB',[-24,1.8,-54.79],[6,281,0]),
        ('avenueB',[-40.06,1.81,-68.24],[6,339,0]),
        ('middleB',[-36,42,-48],[89.985,0,0]),
        ('alleyB',[-30.33,1.74,-25.8],[4,0,0]),
        ('returnC',[-50.22,1.79,-10.1],[4,16,0]),
        ('meetC',[-26.2,1.84,6.36],[3,88,0]),
        ('entryC',[1.54,1.78,10],[1,355,0]),
        ('blockC',[-20,43,9],[89.985,0,0]),
        ('spireD',[-7.1,10,36],[-13,24,0]),
        ('frontD',[14,1.85,73.29],[4,0,0]),
        ('profileD',[44,30,34],[-1,329,0]),
        ('padProfile',[43,25,52],[-8,315,0]),
        ('padPair',[14,73,75],[89.99,0,0]),
        ('padPark',[-6,2,54],[-39,36,0])]
    for key,pos,angle in old.views():
        if key=='padBack':pos=[14,35.24,60.10]
        if key=='padCorner':pos=[19.5,35.24,60.90]
        angles.append((key,pos,angle))
    for tag in ('','_lift','_escape'):
        angles.extend(a for a in read('extraction59_pre'+tag+'_poses') if a[0] in {
                'parkPlan','parkCross','parkPath','parkHigh','parkReverse','parkGate',
                'exitStreet','exitBridge','liftLobby','liftRingEast','liftGroundIn','liftRoofOut'})
    return angles

def shoot(s,tag,angles):
    assert len(set(a[0] for a in angles))==len(angles)
    photo(s,'route60_'+tag,angles,(1152,720))

def main():
    if not __debug__:raise RuntimeError('Verification requires asserts')
    cmd,*args=sys.argv[1:]
    s=Studio()
    s.prepare()
    if cmd=='before':return shoot(s,cmd,anchors())
    if cmd=='details':
        from route60_check import items
        return shoot(s,cmd,items())
    from route60_mount import perform
    return perform(s,cmd,*args)
if __name__=='__main__':main()

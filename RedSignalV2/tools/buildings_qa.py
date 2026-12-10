"""Check walkable sections and clearances from Craftland MCP snapshots.

Ordinary runs need only Python 3.10+. --project applies the two authored
packages to an in-memory copy of the original baseline for preflight.
"""
import argparse
import csv
import json
from collections import Counter
from dataclasses import dataclass
from math import ceil, cos, sin, hypot, radians, pi
from pathlib import Path


def xyz(v, default=0):
    return tuple(v.get(axis,default) for axis in 'xyz')


def projection(scene):
    from geometry import Model
    import station, crown
    model=Model()
    edits={}
    for mod in (station,crown):
        mod.build(model,scene)
        edits.update(mod.changes(scene))
    result=[{**e,**edits.get(e['id'],{})} for e in scene]
    for name, group in model.groups.items():
        result.append(dict(name='RS35District '+name,id='projected_'+name,entityType='MeshEntity',
                           position=group['pos'],colliders=group['colliders'],
                           collidable=bool(group['colliders'])))
    return result


@dataclass
class Box:
    key: str
    name: str
    x: float
    z: float
    bottom: float
    top: float
    w: float
    d: float
    c: float
    s: float

    def uv(self,x,z):
        return ((x-self.x)*self.c-(z-self.z)*self.s,
                (z-self.z)*self.c+(x-self.x)*self.s)

    def overlaps(self,x,z,radius=0):
        u,v=self.uv(x,z)
        return hypot(max(0,abs(u)-self.w),max(0,abs(v)-self.d)) <= radius+.0002

    def hit(self,start,end):
        a,h=self.uv(start[0],start[2])
        b,k=self.uv(end[0],end[2])
        t0,t1=0.,1.
        for p,d,l,r in ((a,b-a,-self.w,self.w),(h,k-h,-self.d,self.d),
                        (start[1],end[1]-start[1],self.bottom,self.top)):
            if abs(d) < 1e-8:
                if not l<=p<=r:
                    return None
                continue
            v0,v1=sorted(((l-p)/d,(r-p)/d))
            t0,t1=max(t0,v0),min(t1,v1)
            if t0>t1:
                return None
        return t0


def unpack(scene):
    """Respect disabled ancestors. Report unsupported shapes rather than pass them."""
    ents={e['id']:e for e in scene}
    boxes=[]
    skip=Counter()
    active={}
    for e in scene:
        if e.get('entityType')!='MeshEntity' or not e.get('ActiveSelf',True):
            continue
        parent=ents.get(e.get('parentId'))
        while parent:
            if not parent.get('ActiveSelf',True):
                break
            if any(xyz(parent.get('position',{}))) or any(xyz(parent.get('rotation',{}))) or (
                    xyz(parent.get('scale',{}),1)!=(1,1,1)):
                skip['parent_transform']+=1
                break
            parent=ents.get(parent.get('parentId'))
        if parent:
            continue
        active[e['id']]=e
        if not e.get('collidable') or e.get('isTrigger'):
            continue
        x,y,z=xyz(e['position'])
        pitch,theta,roll=xyz(e.get('rotation',{}))
        sx,sy,sz=xyz(e.get('scale',{}),1)
        c,s=cos(radians(theta)),sin(radians(theta))
        if not e.get('colliders'):
            skip['no_explicit_collider']+=1
        for j,collider in enumerate(e.get('colliders',[])):
            if not collider.get('enable',True) or collider.get('isTrigger'):
                continue
            if collider.get('colliderType')!='Box':
                skip['non_box']+=1
                continue
            a,angle,b=xyz(collider.get('rotation',{}))
            if any(abs(v)>1e-4 for v in (pitch,roll,a,b)) or (
                    abs(angle)>.001 and abs(sx-sz)>.0001):
                skip['tilted_or_sheared']+=1
                continue
            ox,oy,oz=xyz(collider['position'])
            w,h,d=xyz(collider['size'])
            ax,az=x+c*ox*sx+s*oz*sz,z+c*oz*sz-s*ox*sx
            mid=y+oy*sy
            yaw=radians(theta+angle)
            boxes.append(Box(e['id'],e['name']+' #'+str(j),ax,az,
                             mid-abs(h*sy)/2,mid+abs(h*sy)/2,
                             abs(w*sx)/2,abs(d*sz)/2,cos(yaw),sin(yaw)))
    return active,boxes,skip


def samples(path):
    """Horizontal intervals no longer than 10 cm."""
    yield path[0]
    for (x,z),(a,b) in zip(path,path[1:]):
        n=max(1,ceil(hypot(a-x,b-z)/.1))
        for j in range(1,n+1):
            yield x+(a-x)*j/n,z+(b-z)*j/n


def walk(boxes,path,y):
    xs,zs=zip(*path)
    xmin,xmax,zmin,zmax=min(xs)-.31,max(xs)+.31,min(zs)-.31,max(zs)+.31
    near=[b for b in boxes if b.x+b.d+b.w>xmin and b.x-b.d-b.w<xmax
          and b.z+b.w+b.d>zmin and b.z-b.w-b.d<zmax]
    issues=Counter()
    first=None
    headroom=None
    maxstep=0.
    n=0
    for x,z in samples(path):
        n+=1
        actual=[b for b in near if b.overlaps(x,z,.30)]
        floor=max((b.top for b in actual if abs(b.top-y)<=.221 and b.overlaps(x,z)),default=None)
        if floor is None:
            issues['Hụt nền hoặc bậc quá cao']+=1
            if first is None:
                first=(x,y,z)
            continue
        maxstep=max(maxstep,abs(y-floor))
        y=floor
        for b in actual:
            if b.top<=floor+.221:
                continue
            if b.bottom<floor+1.78:
                issues[b.name]+=1
                if first is None:
                    first=(x,floor,z)
            else:
                room=b.bottom-floor
                headroom=room if headroom is None else min(room,headroom)
    return dict(ok=not issues,n=n,step=round(maxstep,3),finish=round(y,3),
                clearance=None if headroom is None else round(headroom,3),
                first=None if first is None else [round(a,3) for a in first],hits=dict(issues))


def run(scene):
    active,boxes,skip=unpack(scene)
    checks={}
    def dimensions(label,values,expected):
        checks[label]=dict(ok=len(values)==len(expected) and all(
            abs(v-w)<=.002 for v,w in zip(values,expected)),
            measured=[round(v,4) for v in values],expected=expected)
    # Measure the real supports as well as the authored groups. Clear rays
    # towards an absent lamp or a hidden mast do not count as visibility.
    for label,key,expected in [
        ('C · tọa độ tâm đèn','JZWF6kEj',[4.8,35.1,80.4]),
        ('C · tọa độ tâm cột ăng-ten','Sgsm5gXc',[4.8,39.37,80.4])]:
        ent=active.get(key,{})
        dimensions(label,list(xyz(ent['position'])) if ent.get('visible',True) and 'position' in ent else [],expected)
    for label,key,expected in [
        ('C · bệ từ mặt đất lên sảnh','z7FZzbXI',[0.,.18]),
        ('C · cao độ đáy và đỉnh khối đặc','PU4lI2v7',[5.75,31.90]),
        ('Ga · cao độ dưới và trên tường chính','QjFQlS3V',[4.60,10.113]),
        ('Ga · cao độ dưới và trên tường bên','hDtVBOAm',[4.606,10.099])]:
        item=active.get(key)
        values=[] if not item else [item['position']['y']+s*item['scale']['y']*.5 for s in (-1,1)]
        dimensions(label,values,expected)
    blockers=[e['name'] for e in scene if e['id'] in {
        'FaMWnMVX','E1xKWcRf','EFlDElry','RLuVnVYc'} and e.get('ActiveSelf',True)]
    checks['Ga · gỡ khối kín và bảng cũ']=dict(ok=not blockers,hits=blockers)
    leaves=[active[k] for k in ('TKnGX78u','iPUJYR4h') if k in active]
    opening=[] if len(leaves)!=2 else [leaves[1]['position']['z']-leaves[0]['position']['z']
                                        -sum(leaf['scale']['z']/2 for leaf in leaves)]
    dimensions('Ga · khe giữa hai cánh đã mở',opening,[3.28])
    for name,n in [('East_Station',8),('East_Waiting',7),('East_Platforms',7),
                   ('C_Lobby',18),('C_Facade',0),('C_Observatory',17)]:
        rows=[e for e in active.values() if e['name'].endswith(' '+name)]
        actual=sum(b.key in {e['id'] for e in rows} for b in boxes)
        checks['Nhóm '+name]=dict(ok=len(rows)==1 and actual==n and rows[0].get('visible',True),
                                  count=len(rows),boxes=actual,expected=n)

    def test(label,path,start,end=None):
        row=walk(boxes,path,start)
        if end is not None:
            row['ok'] &= abs(row['finish']-end)<.025
        checks[label]=row

    for dz in (-.52,.52):
        portal=[(146.5,20.10+dz),(155.75,20.10+dz),(158.46,20.10+dz)]
        test('Ga · vào '+str(dz),portal,.125,.199)
        test('Ga · ra '+str(dz),portal[::-1],.199,.125)
    test('Ga · tới quầy vé',[(149.5,20.1),(156.4,20.1),(156.4,11.4),(157.1,11.4)],.199)
    test('Ga · tới ghế chờ',[(155.3,20.1),(151.85,20.1),(151.85,11.1)],.199)
    test('Ga · tới máy bán vé',[(149.4,20.1),(151.92,20.1),(151.92,23.68)],.199)
    for z in [20.1,6.15]:
        gates=[b.name for b in boxes if b.overlaps(159.16,z,.3) and b.bottom<1.9 and b.top>.42]
        checks['Ga · chặn sân ga '+str(z)]=dict(ok=any('East_Platforms' in n for n in gates),hits=gates)
    for x in (13.42,14.58):
        path=[(x,74.64),(x,85.70),(x,87.80)]
        test('C · từ dốc đến thang máy '+str(x),path,.09,.18)
        test('C · từ thang máy ra ngoài '+str(x),path[::-1],.18,.09)
    test('C · tới lễ tân',[(14,79),(14,81.95),(10.8,81.95)],.18)
    test('C · tới ghế chờ',[(14,79),(14,84.4),(17.6,84.4)],.18)

    deck=[b for b in boxes if b.name.split(' #')[0].endswith(' C_Observatory')
          and abs(b.top-33.50)<.01]
    holes=core=0
    for angle in range(360):
        t=radians(angle)
        v=t%(pi/8)-pi/16
        inner=6.15*cos(pi/16)/cos(v)
        outer=11.4*cos(pi/16)/cos(v)
        if abs(angle-180)<22.5:
            outer=-11.4*cos(pi/8)/cos(t)
        def supported(r):
            return any(b.overlaps(14+r*sin(t),84+r*cos(t)) for b in deck)
        holes+=sum(not supported(inner+(outer-inner)*i/11) for i in range(12))
        core+=int(supported(5.90))
    checks['C · nền vành ở 33,50 m']=dict(ok=not holes,n=4320,missing=holes)
    checks['C · chừa tâm ở bán kính 5,90 m']=dict(ok=not core,n=360,blocked=core)
    pads=[b for b in deck if b.overlaps(14,68.79)]
    dimensions('C · rộng và dài vùng va chạm sân đáp',
               [pads[0].w*2,pads[0].d*2] if len(pads)==1 else [],[8.7252,10.26])
    test('C · sân tới vòng quanh lõi',[(14,68.79)]+[(14+7.55*sin(radians(t)),84+7.55*cos(radians(t)))
        for t in range(180,541,2)],33.50,33.50)
    test('C · hai cạnh sân đáp',[(10.1,64.6),(10.1,73.1),(17.9,73.1),(17.9,64.6)],33.50,33.50)

    breaker=[(1.6,22.15),(1.6,25.25),(-3.75,25.25),(-3.75,26.83),(-4.55,26.83)]
    test('B · vỉa hè qua sảnh đến phòng bảo vệ',breaker,.179,.20)
    test('B · phòng bảo vệ trở ra vỉa hè',breaker[::-1],.20,.179)
    zone=active.get('K9DNCcCH',{})
    trigger_ok=zone.get('isTrigger') and zone.get('collidable') and any(
        c.get('enable',True) and c.get('colliderType')=='Box' for c in zone.get('colliders',[]))
    dimensions('B · vị trí vùng cầu dao, chưa kích hoạt',
               list(xyz(zone['position'])) if trigger_ok else [],[-4.55,1.15,26.83])
    # Verify both sides of the saved shutter first. The last check is only
    # a what-if scenario, not a claim that an animation or event fired.
    approach=[breaker[-1],(2.50,26.83),(2.50,27.25)]
    test('B · cầu dao tới trước cửa cuốn',approach,.20,.20)
    stairs=[(2.50,28.72),(2.50,38),(6.30,38),(6.30,27.80),
            (2.50,27.80),(2.50,38),(6.30,38),(6.30,27.0)]
    test('B · bốn vế thang lên mái',stairs,.20,8.20)
    test('B · từ mái về sau cửa',stairs[::-1],8.20,.20)
    shutter=[b.name for b in boxes if b.key=='Xlcm1o1s' and b.overlaps(2.5,27.78) and b.bottom<1.98 and b.top>.42]
    checks['B · cửa cuốn đóng khi lưu']=dict(ok=bool(shutter),hits=shutter)
    checks['B · giả lập bỏ riêng lá cửa tại ngưỡng']=walk(
        [b for b in boxes if b.key!='Xlcm1o1s'],[approach[-1],stairs[0]],.20)
    # Rays stop just in front of their target. Ignore target mast and lamp,
    # but check every other available box, including the skin on building B.
    for label,start,end,occluded in [
        ('B · chiếu nghỉ thấy đèn C',(2.5,3.88,37),(4.8,36.30,80.40),False),
        ('B · chiếu nghỉ thấy chóp C',(2.5,3.88,37),(4.8,41.70,80.40),False),
        ('B · bậu che thân C',(2.5,3.88,37),(14,18.5,77.8),True),
        ('B · sân đáp thấy thân C',(-8,10.70,36),(14,18.5,77.8),False),
        ('B · sân đáp thấy đèn C',(-8,10.70,36),(4.8,36.30,80.40),False),
        ('B · sân đáp thấy chóp C',(-8,10.70,36),(4.8,41.70,80.40),False)]:
        hits=sorted((t,b.name) for b in boxes if b.key not in ('JZWF6kEj','Sgsm5gXc')
                    and (t:=b.hit(start,end)) is not None)
        checks[label]=dict(ok=bool(hits)==occluded,target=end,first=hits[0][1] if hits else None)
    return dict(boxes=len(boxes),ignored=dict(skip),checks=checks,
                failed=[name for name,r in checks.items() if not r['ok']])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scene',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--project',action='store_true',help='Project C and station onto a baseline only')
    args=parser.parse_args()
    scene=json.loads(args.scene.read_text(encoding='utf-8-sig'))
    report=run(projection(scene) if args.project else scene)
    report.update(source=args.scene.name,projected=args.project,
        method='Mẫu cách nhau tối đa 10 cm, bán kính 0,30 m, cao 1,78 m, bước tối đa 0,221 m. '
               'Chỉ xét collider Box không nghiêng. Không kiểm vật thể không có hộp, preset, hình ảnh, '
               'sương, giới hạn vùng chơi hay hành vi client. Tia nhìn là kiểm hình học sơ bộ.')
    args.out.mkdir(parents=True,exist_ok=True)
    path=args.out/('du-kien-cong-trinh' if args.project else 'kiem-tra-cong-trinh')
    path.with_suffix('.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    with path.with_suffix('.csv').open('w',encoding='utf-8-sig',newline='') as fh:
        out=csv.writer(fh)
        out.writerow(['Nguồn','Phép kiểm','Kết quả hình học','Mẫu','Bậc tối đa (m)','Khoảng trống (m)','Điểm hoặc vật cần xem'])
        for name,row in report['checks'].items():
            out.writerow(['Mô phỏng trước nhập' if args.project else args.scene.name,name,
                          'Đạt' if row['ok'] else 'Kiểm lại',row.get('n'),row.get('step'),
                          row.get('clearance'),row.get('first') or row.get('hits') or row.get('measured') or ''])
    print(path,len(report['checks']),'checks,',len(report['failed']),'to review')
    if report['failed']:
        for name in report['failed']:
            print(ascii((name,report['checks'][name])))
        raise SystemExit(1)


if __name__=='__main__':
    main()

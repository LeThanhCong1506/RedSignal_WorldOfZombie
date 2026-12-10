"""Kiểm tra hình học từ ảnh chụp dữ liệu MCP, chỉ đọc scene đã xuất.

python navigation.py --scene .studio-v2/RS35District_post.json --out QA/navigation
"""
import argparse
import gzip
import json
import math
from pathlib import Path

import numpy as np

from routes import ROUTES, END, PREFLIGHT_STREET, distance


ROOT = Path(__file__).resolve().parents[1]
QA = ROOT.parent/'QA/RedSignal_M1'
if not (QA/'MoiNoiDuongVaVia/hinh-hoc-kiem-chung.json.gz').is_file():
    QA = ROOT.parent.parent/'RedSignal_WorldOfZombie/QA/RedSignal_M1'
RADIUS, HEIGHT, STEP = .30, 1.78, .16

# Local center and half-size from the measured M1 QA library. These are review
# envelopes, *not* engine collider data. Keep them separate from confirmed boxes.
PRESETS = {
    163: (0,.34,0,1.08,.34,.53), 182: (0,.52,0,.39,.52,.29),
    170: (0,.68,0,.75,.68,.38), 286: (0,.74,0,.62,.74,.75),
    164: (0,.23,0,.53,.24,.54), 168: (0,.32,-.04,.07,.32,.11),
    23: (-.23,.77,-.16,.08,.86,1.96), 193: (0,1.59,.01,4.22,1.68,1.52),
    5: (-.24,.57,.03,2.32,.77,.94), 88: (0,3.24,.86,.42,3.24,1.28),
    35: (0,.76,-.02,.57,.76,.5), 3: (.01,.85,.06,1.31,.85,.7),
    179: (0,1.15,0,.99,1.15,.24), 169: (0,.48,0,1.6,.48,.41),
    157: (0,.35,0,.63,.35,.17), 100: (0,.58,0,.42,.58,1.06),
    119: (0,.51,0,1.03,.51,.23),
}


def v(q):
    return np.array([q[k] for k in 'xyz'], dtype=float)


def rotation(q):
    x,y,z = np.radians(v(q))
    a,b,c = np.cos([x,y,z])
    u,w,t = np.sin([x,y,z])
    return (np.array([[b,0,w],[0,1,0],[-w,0,b]]) @
            np.array([[1,0,0],[0,a,-u],[0,u,a]]) @
            np.array([[c,-t,0],[t,c,0],[0,0,1]]))


def active_list(entities):
    by_id = {e['id']:e for e in entities}
    for e in entities:
        node = e
        while node and node.get('ActiveSelf',True):
            node = by_id.get(node.get('parentId'))
        if not node:
            yield e


def collect(entities, archive):
    """Read every enabled box, including translated parts of static batches."""
    physical, visual, presets, planes, unresolved = [], [], [], [], []
    matched = 0
    zero = dict(x=0,y=0,z=0)
    for e in entities:
        if 'position' not in e or 'scale' not in e:
            continue
        pos, scale, r = v(e['position']), v(e['scale']), rotation(e['rotation'])
        key = (e['id'],e['name'])
        bd = PRESETS.get(e.get('itemId'))
        if bd and e['entityType']=='PresetItem':
            presets.append((*key,0,pos+r@(scale*bd[:3]),r,abs(scale)*bd[3:]))
        if e.get('visible',True) and 'Box001.' in e.get('mesh',''):
            visual.append((*key,0,pos,r,abs(scale)*.5))
        if not e.get('collidable') or e.get('isTrigger'):
            continue
        for n, col in enumerate(e.get('colliders',[])):
            if not col.get('enable',True):
                continue
            if col['colliderType']=='Box':
                center = pos + r @ (scale*v(col.get('position',zero)))
                axes = r @ rotation(col.get('rotation',zero))
                half = abs(scale)*v(col['size'])*.5
                physical.append((*key,n,center,axes,half))
                if 'Box001.' not in e.get('mesh','') and e.get('visible',True):
                    visual.append(physical[-1])
                continue
            rec = archive.get(e['id'])
            if (rec and rec['meshUUID']==col.get('meshUUID') and
                    all(np.allclose(v(rec[t]),v(e[t]),atol=1e-5,rtol=0)
                        for t in ('position','scale','rotation')) and
                    all(np.allclose(v(col[t]),expected) for t,expected in
                        [('position',0),('rotation',0),('size',1)])):
                planes.extend(rec['topPlanes'])
                matched += 1
            else:
                unresolved.append(dict(id=e['id'], name=e['name'], shape=col['colliderType']))
    return physical,visual,presets,planes,matched,unresolved


def sample(path, lane):
    """Continuous polyline with mitered lane offsets at the turns."""
    pt = np.array(path,dtype=float)
    dv = np.diff(pt,axis=0)
    norms = dv[:,[1,0]]*[1,-1]/np.linalg.norm(dv,axis=1)[:,None]
    middle = norms[1:]+norms[:-1]
    middle /= np.sum(middle*norms[:-1],axis=1)[:,None]
    pt += np.vstack([norms[0],middle,norms[-1]])*lane
    xz = [pt[0]]
    for a,b in zip(pt,pt[1:]):
        xz.extend(np.linspace(a,b,math.ceil(np.linalg.norm(b-a)/STEP)+1)[1:])
    return np.array(xz)


def deck(points, planes):
    """Query matching road/sidewalk polygons from the surveyed top planes."""
    x,z = points.T
    heights = np.full(len(x), -np.inf)
    for poly,(a,b,c) in planes:
        u,w = zip(*poly)
        if min(u)>x.max() or max(u)<x.min() or max(w)<z.min() or min(w)>z.max():
            continue
        idx, = np.where((x>=min(u)-1e-6)&(x<=max(u)+1e-6)&
                        (z>=min(w)-1e-6)&(z<=max(w)+1e-6))
        if not len(idx):
            continue
        X,Z = x[idx],z[idx]
        inside, edge = np.zeros((2,len(X)),dtype=bool)
        for (x1,z1),(x2,z2) in zip(poly,poly[1:]+poly[:1]):
            dx,dz = x2-x1,z2-z1
            side = (X-x1)*dz-(Z-z1)*dx
            if abs(dz)>1e-9:
                inside ^= ((Z<z1)!=(Z<z2)) & (side/dz<0)
            edge |= (abs(side)<1e-7)&((X-x1)*(X-x2)+(Z-z1)*(Z-z2)<=1e-7)
        idx=idx[inside|edge]
        heights[idx] = np.maximum(heights[idx],a*x[idx]+b*z[idx]+c)
    return heights


def intersections(points, elements):
    """Vertical line through each sample, intersected with oriented boxes."""
    x,z = points.T
    xmin,xmax,zmin,zmax = x.min(),x.max(),z.min(),z.max()
    for key,name,k,center,axes,half in elements:
        w,h,d = abs(axes)@half
        cx,cy,cz = center
        if cy-h>3 or cy+h<-.3 or cx+w+RADIUS<xmin or cx-w-RADIUS>xmax or cz+d+RADIUS<zmin or cz-d-RADIUS>zmax:
            continue
        ix, = np.where((abs(x-cx)<=w+RADIUS)&(abs(z-cz)<=d+RADIUS))
        if not len(ix):
            continue
        delta = points[ix]-[cx,cz]
        m = delta @ axes[[0,2]]
        if abs(axes[1,1])>1-1e-8:
            # Exact disc/box test, avoiding false positives at corners.
            edge = np.maximum(abs(m[:,[0,2]])-half[[0,2]],0)
            radial = (edge**2).sum(axis=1)
            selected = radial < RADIUS**2
            if selected.any():
                yield (key,name,k,ix[selected],radial[selected]<1e-8,
                       np.full(selected.sum(),cy-h),np.full(selected.sum(),cy+h),False)
            continue
        # For sloped rails and ramps, expand horizontally for a conservative
        # body test. Query support under the foot using the unexpanded box.
        for radius in (0,RADIUS):
            lo,hi = np.full(len(ix),-np.inf),np.full(len(ix),np.inf)
            for j,rate in enumerate(axes[1]):
                span = half[j]+radius*math.sqrt(max(0,1-rate**2))
                if abs(rate)<1e-8:
                    hi[abs(m[:,j])>span] = -np.inf
                else:
                    a,b = (-span-m[:,j])/rate, (span-m[:,j])/rate
                    lo,hi = np.maximum(lo,np.minimum(a,b)), np.minimum(hi,np.maximum(a,b))
            mask = hi>=lo
            if mask.any():
                yield (key,name,k,ix[mask],np.full(mask.sum(),radius==0),cy+lo[mask],cy+hi[mask],True)


def track(path,lane,physical,presets,planes,lamps):
    points=sample(path,lane)
    floor=deck(points,planes)
    deck_count=int(np.isfinite(floor).sum())
    hits=list(intersections(points,physical))
    for *_,ix,under,lo,hi,tilted in hits:
        support=under & (hi<=.32) & (hi>=-.29)
        j=ix[support]
        floor[j] = np.maximum(floor[j],hi[support])
    gaps, = np.where(~np.isfinite(floor))
    floor[gaps] = np.nan
    dz = abs(np.diff(floor))
    rises, = np.where(dz>.2+1e-5)
    def conflicts(items):
        out=[]
        for key,name,n,ix,under,lo,hi,tilted in items:
            if tilted and under.all():
                continue
            obstruct = (lo<floor[ix]+HEIGHT)&(hi>floor[ix]+.30)
            if not obstruct.any():
                continue
            selected = ix[obstruct]
            out.append(dict(id=key,name=name,box=n,first_xz=points[selected[0]].round(3).tolist(),
                            last_xz=points[selected[-1]].round(3).tolist(),samples=len(selected),
                            tilted=tilted))
        return out
    review,overhang=[],[]
    for item in conflicts(intersections(points,presets)):
        if item['id'] in lamps:
            origin,base=lamps[item['id']]
            line=np.diff(points,axis=0)
            delta=origin-points[:-1]
            frac=np.clip(np.sum(delta*line,axis=1)/np.sum(line*line,axis=1),0,1)
            minimum=np.linalg.norm(delta-line*frac[:,None],axis=1).min()
            gap=float(minimum)-base-RADIUS
            item.update(base_xz=origin.tolist(),base_radius_m=round(base,3),
                        body_clearance_m=round(gap,3))
            if gap>.0:
                overhang.append(item)
                continue
        review.append(item)
    return dict(offset=lane,samples=len(points),matching_road_samples=deck_count,
                unsupported=len(gaps),unsupported_xz=points[gaps[:6]].round(3).tolist(),
                max_step_m=round(float(np.nanmax(dz)),4) if np.isfinite(dz).any() else None,
                high_steps_xz=points[rises[:8]].round(3).tolist(),
                obstructions=conflicts(hits),preset_review=review,lamp_overhang_review=overhang)


def ray(start,end,visual,exclude):
    """Report the first intersection with each box along the finite sightline."""
    a,b=np.asarray(start),np.asarray(end)
    hits=[]
    for key,name,n,center,axes,half in visual:
        if key in exclude:
            continue
        local,rate=(a-center)@axes,(b-a)@axes
        low,high=0.,1.
        for u,w,r in zip(local,rate,half):
            if abs(w)<1e-9:
                if abs(u)>r:
                    high=-1
            else:
                t1,t2=(-r-u)/w,(r-u)/w
                low,high=max(low,min(t1,t2)), min(high,max(t1,t2))
        if low<=high and low<.9999:
            hits.append(dict(id=key,name=name,box=n,t=round(float(low),5),
                             xyz=(a+low*(b-a)).round(3).tolist()))
    return dict(distance_m=round(math.dist(start,end),3),start=list(start),end=list(end),
                blockers=sorted(hits,key=lambda h:h['t']))


def preview(data):
    """Build an in-memory candidate from the unmodified Studio export."""
    from geometry import Model
    import relocate
    changes=relocate.plan(data)
    m=Model()
    relocate.build(m,data)
    out=[{**e,**changes.get(e['id'],{})} for e in data]
    for k,g in m.groups.items():
        out.append(dict(id=k,name=k,entityType='MeshEntity',position=g['pos'],
                        rotation=dict(x=0,y=0,z=0),scale=dict(x=1,y=1,z=1),
                        collidable=True,colliders=g['colliders']))
    return out


def audit(data,qa):
    entities=list(active_list(data))
    ids={e['id']:e for e in entities}
    archive_path=qa/'MoiNoiDuongVaVia/hinh-hoc-kiem-chung.json.gz'
    with gzip.open(archive_path) as src:
        archive=json.load(src)['surfaces']
    physical,visual,presets,planes,matched,unresolved=collect(entities,archive)
    lamps={e['id']:(v(e['position'])[[0,2]],.42*max(e['scale']['x'],e['scale']['z']))
           for e in entities if e.get('itemId')==88}
    routes={}
    for key,points in ROUTES.items():
        routes[key]=dict(length_m=round(distance(points),3),
                         lanes=[track(points,k,physical,presets,planes,lamps) for k in (0,-.4,.4)])
    preflight=[track(PREFLIGHT_STREET,k,physical,presets,planes,lamps) for k in (0,-.4,.4)]
    gate=ROUTES['market'][0]
    spawns=[]
    for e in entities:
        if e.get('ugcType')!='SpawnBox':
            continue
        x,y,z=v(e['position'])
        path=[(x,z),(x,gate[1]),gate] if x!=gate[0] else [(x,z),gate]
        spawns.append(dict(id=e['id'],xyz=[x,y,z],length_m=round(distance(path),3),
                           movement_locked=e.get('propsData.IsMovementLocked'),
                           point_count=e.get('propsData.spawnPointCount'),
                           to_gate=track(path,0,physical,presets,planes,lamps)))
    beacon=v(ids['r8Vu3w6k']['position'])
    sight={}
    for label,start in [('garage',(-42.1,1.83,-143.3)),('market',(-20.9,1.83,-94.5)),
                        ('merge',(END[0][0],1.83,END[0][1]))]:
        sight[label]=ray(start,beacon,visual,{'r8Vu3w6k'})
    all_tracks=[q for g in routes.values() for q in g['lanes']]+[s['to_gate'] for s in spawns]
    counts=dict(active_boxes=len(physical),merged_boxes=sum(1 for k,_,n,*_ in physical
                    if len(ids[k].get('colliders',[]))>1),matched_meshes=matched,
                unprofiled_meshes=len(unresolved),reviewed_presets=len(presets),spawns=len(spawns),
                movement_locked=sum(item['movement_locked'] is True for item in spawns),
                samples=sum(t['samples'] for t in all_tracks),
                unsupported=sum(t['unsupported'] for t in all_tracks),
                box_contacts=sum(len(t['obstructions']) for t in all_tracks),
                preset_contacts=sum(len(t['preset_review']) for t in all_tracks),
                lamp_envelopes=sum(len(t['lamp_overhang_review']) for t in all_tracks))
    m06=dict(original_length_m=round(distance(PREFLIGHT_STREET),3),
             centerline_change_m=round(distance(ROUTES['street'])-distance(PREFLIGHT_STREET),3),
             preflight=[dict(offset=t['offset'],obstructions=t['obstructions']) for t in preflight])
    return dict(summary=counts,routes=routes,spawns=spawns,beacon=sight,unprofiled=unresolved,
                m06_sidewalk_review=m06,
                notes=[
                    'Phép đo XZ theo lối đi, bước tối đa 0,16 m, bán kính 0,30 m, cao 1,78 m. Ba vệt cách nhau 0,4 m.',
                    'Dò các hộp va chạm đang bật, cả vị trí tương đối trong mesh gộp. Với dốc và tay vịn nghiêng, phép mở rộng là ước lượng bảo thủ.',
                    'Đối chiếu mặt đường bằng dữ liệu QA có cùng ID mesh và phép biến đổi. Mặt đỡ bên dưới có thể che lỗ hổng ở lớp lát chưa có số đo.',
                    'preset_review là các giao cắt với hộp bao hình ảnh. Chỉ khoanh vùng để kiểm lại, chưa xác nhận va chạm vật lý.',
                    'lamp_overhang_review ghi hộp bao gồm cả tay đèn. Đối chiếu riêng đế tròn 0,42 m nhân tỷ lệ như QA cũ. Số dương là khoảng hở từ thân người tới đế.',
                    'm06_sidewalk_review giữ cảnh báo ở vệt cũ. Vệt đo mới đi giữa phần vỉa trống ở hai đầu vạch. Trụ biển vẫn ở vị trí ban đầu.',
                    'Tia nhìn chỉ xét hình hộp gốc và hộp va chạm của mesh gộp, chưa tính tán cây, vật liệu, màn sương và khối không có collider.',
                    'Tọa độ spawn mô tả vùng sinh. Chưa xác minh giới hạn di chuyển, FPS hoặc hành vi nhân vật thật trong client.',
                ])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scene',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--qa',type=Path,default=QA)
    parser.add_argument('--preview',action='store_true',help='Mô phỏng từ baseline.json')
    args=parser.parse_args()
    data=json.loads(args.scene.read_text(encoding='utf-8-sig'))
    result=audit(preview(data) if args.preview else data,args.qa)
    result['source']=args.scene.name
    result['preview']=args.preview
    args.out.mkdir(parents=True,exist_ok=True)
    (args.out/'navigation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    print(result['summary'])
    print('beacon', {k:len(v['blockers']) for k,v in result['beacon'].items()})


if __name__=='__main__':
    main()

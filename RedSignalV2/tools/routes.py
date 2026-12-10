"""Đo tuyến A → B trên mặt phẳng XZ và kiểm tra các hộp va chạm của bản MCP."""
import argparse
import csv
import json
import math
from pathlib import Path


# Tim đường lịch sử từ dq_routes và điểm vào sảnh đã dời trong setback_routes.
# Bỏ 9,7 m từ vị trí sinh giữa gara tới cổng để so cùng mốc với hai-tuyen.jpg.
END = [(-19.4,6.35), (-9.7,6.35), (-2.7,6.4), (1.6,9.2), (1.6,17), (2.5,20.6), (2.5,25.1)]
ALLEY = [(-30.25,-47),(-30.25,-31),(-30.25,-17.2),(-28.5,-14.6),
         (-23.35,-13.4),(-23.35,-1),(-22.7,4.1)]
AVENUE = [(-39.9,-69),(-40.1,-55),(-40.2,-46),(-40.2,-36.2),(-45,-36.2),(-49.9,-36.2),
          (-50.2,-16),(-50.1,4.9),(-47.8,5.6),(-40,5.6),(-38,6.35),(-30,6.35)]
OLD = [(-42.1,-105.3),(-42.4,-95),(-42.4,-87),(-42.4,-80),(-39,-76),(-36.3,-72.7)]
PREVIOUS = {
    'market': OLD + [(-30,-73.25),(-21.15,-73.25),(-20.9,-70.7),(-20.9,-66),(-20.9,-61),
                     (-20.9,-55.5),(-20.9,-52.15),(-26.4,-50.9)] + ALLEY + END,
    'street': OLD + AVENUE + END,
}
SHARED = [(-42.1,-143.3),(-42.1,-115),(-35,-110.8),(-35,-104.5)]
# Keep the old street trace as a regression case. On both 2 m pavements
# the signpost base takes up the kerb strip. Use the middle of the free
# strip across the two successive landings, preserving the crossing axis.
PREFLIGHT_STREET = SHARED + [(-40,-103.5),(-40,-72)] + AVENUE + END
CLEAR_AVENUE = AVENUE[:2]+[(-39.9,-46),(-39.9,-36.2),(-45,-36.2),(-50.2,-36.2)]+AVENUE[6:]
ROUTES = {
    'market': SHARED + [(-21.15,-104.5),(-20.9,-101.7),(-20.9,-86.5),(-20.9,-73.5),
                        (-20.9,-56.5),(-22.9,-54.5),(-30.25,-54.5)] + ALLEY + END,
    'street': SHARED + [(-40,-103.5),(-40,-72)] + CLEAR_AVENUE + END,
}
GOALS = {'market': 220, 'street': 235}


def distance(points):
    return sum(math.dist(a,b) for a,b in zip(points,points[1:]))


def report(qa):
    source = (qa/'QuanSoTan/QA.md').read_text(encoding='utf-8-sig')
    lines = {}
    for name, points in ROUTES.items():
        historical = distance(PREVIOUS[name][:-1]+[(2.5,23.4)])
        if f'{historical:.1f}'.replace('.',',')+' m' not in source:
            raise ValueError('Sai tài liệu gốc về cự ly tuyến ' + name)
        now = distance(points)
        previous = distance(PREVIOUS[name])
        lines[name] = {
            'sơ đồ gốc (m)': round(historical,3),
            'sau khi dời ngưỡng B tới Z 25,1 (m)': round(previous,3),
            'phương án V2 (m)': round(now,3),
            'thay đổi so với ngưỡng B hiện tại (%)': round(100*(now/previous-1),2),
            'mục tiêu (m)': GOALS[name],
            'sai lệch (m)': round(now-GOALS[name],3),
        }
    return {
        'cự ly từ cổng A đến ngưỡng B': lines,
        'đi chung đầu tuyến (m)': round(distance(SHARED),3),
        'đi chung cuối tuyến (m)': round(distance(END),3),
        'điểm rẽ XZ': SHARED[-1], 'điểm hội XZ': END[0],
        'lưu ý': [
            'Cự ly theo tim lối đề xuất trên XZ. Chạy cắt góc hoặc tránh đồng đội sẽ làm thay đổi kết quả.',
            'Sơ đồ cũ kết thúc ở Z 23,4. Sau khi chỉnh vỉa hè, lối vào B ở Z 25,1, sâu hơn 1,7 m.',
            'Kiểm riêng đường qua V17, M35 trước gara, M09 tại hai nhánh và M10 trước hẻm nhận hàng.',
            'Ở M06, hai vệt lệch tâm của phép đo ban đầu chạm trụ biển. Dịch tim đo vào giữa phần vỉa trống 0,30 m tại hai đầu vạch. Vị trí trụ không đổi.',
            'Sau khi dời chợ, ngả vào từ sân cũ vẫn có thể dùng để đi tắt. Chợ là nhánh tự chọn.',
            'Chưa kiểm chứng giới hạn vùng chơi ở Z −153,2 bằng client, thời gian chạy hay co-op.',
        ],
    }


def vec(v):
    return tuple(v[t] for t in 'xyz')


def boxes(entities, collision=True):
    """World-space yaw boxes only. Ignore trigger shapes and hidden parents."""
    ids = {e['id']:e for e in entities}
    for e in entities:
        if e.get('entityType') != 'MeshEntity' or e.get('isTrigger'):
            continue
        node = e
        while node and node.get('ActiveSelf', True):
            node = ids.get(node.get('parentId'))
        if node or (collision and not e.get('collidable')):
            continue
        x,y,z = vec(e['position'])
        rx, yaw, rz = vec(e['rotation'])
        if abs(rx)+abs(rz) > .01:
            continue
        sx,sy,sz = vec(e['scale'])
        r = math.radians(yaw)
        c,s = math.cos(r),math.sin(r)
        shapes = e.get('colliders', [])
        if not collision and 'Box001.' in e.get('mesh',''):
            shapes = [{'colliderType':'Box', 'position':dict(x=0,y=0,z=0),'size':dict(x=1,y=1,z=1)}]
        for box in shapes:
            if box.get('colliderType') != 'Box' or not box.get('enable', True):
                continue
            off = box.get('rotation',{})
            if abs(off.get('x',0))+abs(off.get('z',0))>.01:
                continue
            dx,dy,dz = vec(box['position'])
            w,h,d = vec(box['size'])
            center = (x+c*dx*sx+s*dz*sz,y+dy*sy,z-s*dx*sx+c*dz*sz)
            theta = r + math.radians(off.get('y',0))
            yield (e['id'], e['name'], center, (abs(w*sx)/2,abs(h*sy)/2,abs(d*sz)/2),
                   math.cos(theta), math.sin(theta))


def hit(start, end, box, radius=0):
    """Finite segment vs. yawed box, conservatively expanded in X and Z."""
    _, _, (x,y,z), half, c, s = box
    def local(pt):
        u,v,w = pt[0]-x, pt[1]-y, pt[2]-z
        return (c*u-s*w, v, s*u+c*w)
    lo, hi = 0.,1.
    for i,(a,b,width) in enumerate(zip(local(start),local(end),half)):
        width += radius if i!=1 else 0
        if abs(b-a)<1e-8:
            if abs(a) > width:
                return False
        else:
            t1,t2 = (-width-a)/(b-a),(width-a)/(b-a)
            lo,hi = max(lo,min(t1,t2)), min(hi,max(t1,t2))
            if lo>hi:
                return False
    return True


def screen(entities):
    body = [b for b in boxes(entities) if b[2][1]-b[3][1]<1.98 and b[2][1]+b[3][1]>.4]
    visual = list(boxes(entities,collision=False))
    points = {e['id']:vec(e['position']) for e in entities if e.get('position')}
    beacon = points['r8Vu3w6k']
    blockers = {}
    for name, track in ROUTES.items():
        blocks = []
        for index,((x,z),(u,v)) in enumerate(zip(track,track[1:]),1):
            length = math.hypot(x-u,z-v)
            for lane in (-.4,0,.4):
                dx,dz = (v-z)*lane/length, (x-u)*lane/length
                for box in body:
                    if hit((x+dx,1.2,z+dz),(u+dx,1.2,v+dz),box[:2]+
                           ((box[2][0],1.2,box[2][2]),)+box[3:],.30):
                        blocks.append({'đoạn':index,'lệch tâm (m)':lane,'id':box[0],'tên':box[1]})
        blockers[name] = blocks
    rays = {}
    for label,start in [('cổng gara',(-42.1,1.83,-143.3)),('trong chợ',(-20.9,1.83,-94.5)),
                        ('điểm hội',(-19.4,1.83,6.35))]:
        rays[label] = {'khoảng cách (m)':round(math.dist(start,beacon),2),
                       'hộp giữa mắt và đèn':[b[1] for b in visual
                         if b[0]!='r8Vu3w6k' and hit(start,beacon,b)]}
    return {
        'hộp cản cần kiểm lại': blockers,
        'tầm nhìn đèn B': rays,
        'giới hạn': 'Kiểm hộp thẳng đứng trong dải Y 0,4–1,98 m, mở rộng ngang 0,30 m. '
                    'Tia nhìn chỉ xét khối hộp. Chưa xét va chạm mesh, preset, độ dốc, sương, vật liệu hay mặt đỡ.',
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--qa',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--baseline',type=Path,help='Mô phỏng phép dời trên bản MCP trước khi sửa')
    group.add_argument('--scene',type=Path,help='Đọc bản MCP sau khi sửa')
    args = parser.parse_args()
    summary = report(args.qa)
    snapshot = args.baseline or args.scene
    if snapshot:
        entities = json.loads(snapshot.read_text(encoding='utf-8-sig'))
        if args.baseline:
            from relocate import plan, build
            from geometry import Model
            edits = plan(entities)
            m = Model()
            build(m, entities)
            entities = [{**e,**edits.get(e['id'],{})} for e in entities]
            for key,v in m.groups.items():
                entities.append(dict(id=key,name=key,entityType='MeshEntity',position=v['pos'],
                                     rotation=dict(x=0,y=0,z=0), scale=dict(x=1,y=1,z=1),
                                     colliders=v['colliders'], collidable=True))
        summary['nguồn'] = 'Mô phỏng di dời trên bản MCP' if args.baseline else 'Bản MCP sau khi sửa'
        summary['nguồn'] += ' • ' + snapshot.name
        summary['đối chiếu'] = screen(entities)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out/'routes.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2), encoding='utf-8')
    with (args.out/'route-waypoints.csv').open('w',encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(('Tuyến','Điểm','X (m)','Z (m)','Từ cổng (m)','Mốc'))
        for name,path in ROUTES.items():
            markers = {path[0]:'A',SHARED[-1]:'Rẽ nhánh',END[0]:'Điểm hội',path[-1]:'Sảnh B'}
            if name=='market':
                markers.update({path[5]:'Cửa chợ',path[6]:'Khu nhận hàng'})
            for i,(x,z) in enumerate(path):
                w.writerow([name,i+1,x,z,round(distance(path[:i+1]),3),markers.get((x,z),'')])
    print({k:round(distance(v),3) for k,v in ROUTES.items()})


if __name__=='__main__':
    main()

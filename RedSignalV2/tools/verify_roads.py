"""Road support regression on Studio MCP snapshots. No editor or asset I/O."""
import argparse
import csv
import gzip
import json
from pathlib import Path

import numpy as np

import navigation as nav
import roads


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def project(folder, scene):
    """Add the district export to an earlier snapshot, in memory only."""
    edits = read(folder / "RS35District_edits.json")
    out = [{**e, **edits.get(e["id"], {})} for e in scene if not e["name"].startswith("RS35District ")]
    for g in read(folder / "RS35District.json"):
        out.append(dict(id="plan_" + g["name"], name="RS35District "+g["name"],
                        entityType="MeshEntity", scale=dict(x=1,y=1,z=1), rotation=dict(x=0,y=0,z=0),
                        position=g["pos"], colliders=g["colliders"], collidable=bool(g["colliders"])))
    return out


def same_shape(a, b):
    return all(a.get(k) == b.get(k) for k in
               ("name", "mesh", "parentId", "position", "rotation", "scale", "collidable", "colliders", "visible"))


def surface_ok(rec, entity):
    if not entity or not entity.get("collidable") or entity.get("isTrigger"):
        return False
    if not entity.get("visible", True) or rec["meshUUID"] != entity.get("mesh"):
        return False
    if any(not np.allclose(nav.v(rec[k]), nav.v(entity[k]), atol=1e-5, rtol=0)
           for k in ("position", "rotation", "scale")):
        return False
    return any(c.get("meshUUID") == rec["meshUUID"] and c.get("enable", True)
               and all(np.allclose(nav.v(c[k]), value, atol=1e-5, rtol=0)
                       for k, value in (("position",0), ("size",1), ("rotation",0)))
               for c in entity.get("colliders", []))


def verify(scene, base, qa):
    old = {e["id"]:e for e in base}
    live = {e["id"]:e for e in nav.active_list(scene)}
    with gzip.open(qa/"MoiNoiDuongVaVia/hinh-hoc-kiem-chung.json.gz", "rt", encoding="utf-8") as f:
        archive = json.load(f)
    sources = roads.load_roads(qa, archive)
    segments = list(roads.inspect_segments(roads.rows(qa/"HoanThienMangDuong/234-doan-sau-hai-luot.csv"), sources))
    source_ids = {k for road in sources.values() for k in road.mesh.split()}
    missing = {i:r["name"] for i,r in archive["surfaces"].items() if not surface_ok(r,live.get(i))}
    match = {i:r for i,r in archive["surfaces"].items() if i not in missing}
    physical, _, _, _, _, unresolved = nav.collect(live.values(), match)
    road_planes = [p for i,r in match.items() if i in source_ids for p in r["topPlanes"]]
    # Ground beneath the streets and generic foundation boxes cannot certify a paved lane.
    body = [p for p in physical if p[0] in source_ids or p[1].endswith(" RD_V12")]
    changed_sources = [i for i in source_ids if i not in old or i not in live or not same_shape(old[i],live[i])]
    filtered = set(archive["suppressed"])
    unresolved_roads = [i for i in source_ids-filtered if i not in match and not any(v[0]==i for v in body)]

    points = []
    slices = []
    for s in segments:
        rs = [sources[k] for k in s["routes"].split()]
        r = rs[0]
        # M04 was measured at 5.03 m after moving its centre to Z=43.485 m.
        width = max(5.03 if t.key == "M04" else t.width for t in rs)
        lo,hi = s["start_m"],s["end_m"]
        count = max(2, int(np.ceil((hi-lo)/.4))+1)
        start = len(points)
        for offset in np.linspace(-width/2+.55,width/2-.55,5):
            points.extend(r.xz(t,r.center+offset) for t in np.linspace(lo,hi,count))
        slices.append(slice(start,len(points)))
    ends = list(roads.inspect_ends(roads.rows(qa/"CanLeVaLoiBo/140-dau-vach.csv"),sources,[]))
    for rec in ends:
        r = sources[rec["route"]]
        start = len(points)
        edge = rec["x" if r.axis=="Z" else "z"]
        for offset in np.linspace(-1.2,1.2,7):
            points.extend(r.xz(rec["station_m"]+offset,c) for c in
                          np.linspace(r.center,edge-.12*rec["side"],29))
        slices.append(slice(start,len(points)))
    points = np.asarray(points)
    levels = nav.deck(points,road_planes)
    for _,_,_,idx,on,_,high,_ in nav.intersections(points,body):
        levels[idx[on]] = np.maximum(levels[idx[on]],high[on])
    for rec,q in zip(segments+ends,slices):
        gap = np.flatnonzero(~np.isfinite(levels[q]))
        rec.update(samples=q.stop-q.start,unsupported=len(gap),
                   first_gap=points[q][gap[0]].round(3).tolist() if len(gap) else "")
        rec.pop("nearby",None)
        rec.pop("jumps",None)

    approach = [i for i,e in old.items() if e["name"].startswith("RS Crossing approaches ")]
    ramps = [i for i,e in old.items() if e["name"].startswith("RS Pedestrian ramp ")]
    def unchanged(keys):
        return {i:old[i]["name"] for i in keys if i not in live or not same_shape(old[i],live[i])}

    # Full width 2.8 m x extended depth 2.4 m, screening solid walls and poles above curb level.
    for e in ends:
        r = sources[e["route"]]
        dx, dz = r.xz(0,1.2*e["side"])
        cx,cz = e["x"]+dx,e["z"]+dz
        rx,rz = r.xz(1.4,1.2)
        nearby, setbacks = [], []
        for i,name,j,center,axes,half in physical:
            x,y,z = center
            if abs(cx-x)>rx+sum(half) or abs(cz-z)>rz+sum(half):
                continue
            w,h,d = abs(axes) @ half
            if y+h>.33 and y-h<2 and abs(x-cx)<rx+w and abs(z-cz)<rz+d:
                nearby.append(f"{name}#{j}")
                _,dist = r.xz(x-e["x"],z-e["z"])
                _,half_depth = r.xz(w,d)
                setbacks.append(round(max(0,dist*e["side"]-half_depth),3))
        e["review_boxes"] = ", ".join(nearby)
        e["nearest_box_in_2_4m"] = min(setbacks,default="")
    lamps = sorted([[round(float(c[0]),3), round(float(c[2]),3)]
                    for _,name,_,c,_,_ in physical if name.endswith(" RD_EastLamp")])
    stats = dict(routes=len(sources), segments=len(segments), points=sum(s["samples"] for s in segments),
                 unsupported=sum(s["unsupported"] for s in segments),
                 archived=len(match), unmatched=missing, changed_road_sources=sorted(changed_sources),
                 source_collider_unresolved=sorted(unresolved_roads), suppressed=sorted(filtered),
                 crossings=len(ends)//2, ends=len(ends), crossing_samples=sum(s["samples"] for s in ends),
                 unsupported_crossing=sum(s["unsupported"] for s in ends),
                 approach_meshes=len(approach), changed_approaches=unchanged(approach),
                 legacy_ramps=len(ramps), changed_ramps=unchanged(ramps),
                 review_ends={e["end"]:e["review_boxes"] for e in ends if e["review_boxes"]},
                 minimum_setback_m=min((e["nearest_box_in_2_4m"] for e in ends if e["review_boxes"]),default=None),
                 review_within_1_16m=[e["end"] for e in ends if e["review_boxes"] and e["nearest_box_in_2_4m"] < 1.16],
                 v23_lamps=lamps, old_kit_active="IQAfSdLJ" in live,
                 v23_clear=[133.5,-83.45] in lamps and "IQAfSdLJ" not in live and
                           not next(e["review_boxes"] for e in ends if e["end"]==101),
                 extra_mesh_colliders=len(unresolved))
    return stats,segments,ends,unresolved


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--scene",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--qa",type=Path,default=nav.QA)
    p.add_argument("--project",action="store_true")
    args = p.parse_args()
    base = read(args.scene.parent/"baseline.json")
    scene = read(args.scene)
    if args.project:
        scene = project(args.scene.parent,scene)
    result, segments, ends, unresolved = verify(scene,base,args.qa)
    result.update(projected=args.project, snapshot=args.scene.name, notes=[
        "Chỉ đo hình học trong bản kê MCP. Không xác nhận FPS, màu vạch, AI hay nhân vật đi thử.",
        "Năm đường đo mỗi đoạn theo bề rộng gốc, lùi 0,55 m mỗi mép. Bước dọc tối đa 0,4 m. Đã cập nhật tim M04 và điểm cuối M01.",
        "Đo 7 đường từ tim tới cách mép 0,12 m mỗi đầu vạch. So 11 mesh dốc và 19 dốc cũ với baseline. Không có đa giác cho mọi mặt dốc.",
        "Các đầu cần xem xét có hộp bao chạm vùng tiếp cận 2,8 × 2,4 m. Không tính preset và mesh chưa rõ hình. V16 dùng nền tuyến kế bên.",
        "Danh sách mesh ngoài bản kê là phần không thể đo lại bằng phép chiếu, không mặc định là lỗi."])
    args.out.mkdir(parents=True,exist_ok=True)
    prefix = args.out/("roads-projected" if args.project else "roads-live")
    for label,tab in (("segments",segments),("crossings",ends),("unprofiled",unresolved)):
        if not tab:
            continue
        with (args.out/f"{prefix.name}-{label}.csv").open("w",encoding="utf-8-sig",newline="") as f:
            writer = csv.DictWriter(f,fieldnames=tuple(tab[0]))
            writer.writeheader()
            writer.writerows(tab)
    prefix.with_suffix(".json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k!="notes"},ensure_ascii=False))


if __name__ == "__main__":
    main()

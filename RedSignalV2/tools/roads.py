"""Rà mặt cắt và lối vào vạch qua đường trên bản kê QA, không đọc scene."""
import argparse
import csv
import gzip
import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Road:
    key: str
    axis: str
    center: float
    start: float
    end: float
    width: float
    mesh: str
    polygons: tuple

    def xz(self, at, across):
        return (at, across) if self.axis == "X" else (across, at)

    def span(self, at):
        """Only the connected asphalt interval containing the centerline."""
        intervals = []
        for poly in self.polygons:
            hits = sorted(
                y + (at - x) * (v - y) / (u - x)
                for (x, y), (u, v) in zip(poly, poly[1:] + poly[:1])
                if min(x, u) <= at < max(x, u)
            )
            if len(hits) % 2:
                raise ValueError(f"Mặt cắt không ghép cặp tại {self.key}, {at}")
            intervals.extend(zip(hits[::2], hits[1::2]))
        merged = []
        for lo, hi in sorted(intervals):
            if merged and lo <= merged[-1][1] + 1e-5:
                merged[-1][1] = max(merged[-1][1], hi)
            else:
                merged.append([lo, hi])
        return next(((lo, hi) for lo, hi in merged if lo <= self.center <= hi), None)


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load_roads(qa, archive):
    original = {r["Mã"]: r for r in rows(qa / "HoanThienMangDuong/85-tuyen.csv")}
    roads = {}
    for r in rows(qa / "CanLeVaLoiBo/85-tuyen.csv"):
        key, axis = r["Mã"], r["Trục"]
        mesh = original[key]["Mesh mặt đường của nguồn"]
        if axis not in ("X", "Z") or key in roads:
            raise ValueError(f"Trục hoặc mã tuyến không hợp lệ tại {key}")
        shapes = archive["surfaces"].get(mesh, {}).get("footprints", [])
        if mesh in archive["suppressed"]:
            shapes = []
        # Express every vertex as (station along the route, transverse coordinate).
        polys = tuple([(x, z) if axis == "X" else (z, x) for x, z in p] for p in shapes)
        roads[key] = Road(key, axis, float(r["Tim đường hiện tại (m)"]),
                          float(r["Từ (m)"]), float(r["Đến (m)"]),
                          float(original[key]["Rộng ban đầu (m)"]), mesh, polys)
    return roads


def inspect_segments(segments, roads):
    """Probe both sides of polygon vertices, skipping unrecorded junction gaps."""
    for s in segments:
        keys = s["Tuyến gốc"].split()
        sources = [roads[k] for k in keys]
        start = max(float(s["Từ (m)"]), min(r.start for r in sources))
        end = min(float(s["Đến (m)"]), max(r.end for r in sources))
        if start >= end or len({(r.axis, r.center) for r in sources}) != 1:
            raise ValueError(f"Kiểm tra lại phạm vi đoạn {s['Đoạn']}")
        jumps = []
        for road in sources:
            stations = {x for poly in road.polygons for x, _ in poly if start + .01 < x < end - .01}
            for at in sorted(stations):
                a, b = road.span(at - .01), road.span(at + .01)
                # Junctions often split a road between different mesh owners.
                # Report only where this source covers its original lane envelope.
                if not a or not b or any(lo > road.center - road.width/2 + .01 or
                                         hi < road.center + road.width/2 - .01
                                         for lo, hi in (a, b)):
                    continue
                if max(abs(a[i] - b[i]) for i in (0, 1)) >= 1:
                    x, z = road.xz(at, road.center)
                    jumps.append(dict(route=road.key, x=x, z=z,
                                      before_m=round(a[1]-a[0], 3), after_m=round(b[1]-b[0], 3)))
        yield dict(segment=int(s["Đoạn"]), routes=s["Tuyến gốc"], axis=sources[0].axis,
                   center_m=sources[0].center, start_m=start, end_m=end,
                   profiles=" ".join(r.key for r in sources if r.polygons), jumps=jumps)


def inspect_ends(ends, roads, props, depth=2.4):
    """Extend the previous access check and test historical prop centers only."""
    for c in ends:
        road = roads[c["Mã tuyến"]]
        at = float(c["Tọa độ dọc (m)"])
        side = int(c["Phía so với tim đường"])
        width = float(c["Bề rộng cửa mở đã kiểm (m)"])
        if side not in (-1, 1) or not road.start <= at <= road.end:
            raise ValueError(f"Đầu vạch không hợp lệ {c['Số']}")
        span = road.span(at)
        edge = span[int(side > 0)] if span else road.center + side * road.width / 2
        x, z = road.xz(at, edge)
        nearby = []
        for p in props:
            px, pz = float(p["Sau_X"]), float(p["Sau_Z"])
            along, across = road.xz(px - x, pz - z)
            if abs(along) <= width / 2 and 0 <= side * across <= depth:
                nearby.append(dict(id=p["ID"], name=p["Ten"], x=px, z=pz,
                                   depth_m=round(side * across, 3), offset_m=round(along, 3)))
        yield dict(end=int(c["Số"]), route=road.key, station_m=at, side=side,
                   x=round(x, 3), z=round(z, 3), mesh=road.mesh if span else "",
                   catalog_m=road.width, measured_m=round(span[1]-span[0], 3) if span else None,
                   edge_delta_m=round(side * (edge-road.center)-road.width/2, 3) if span else None,
                   nearby=nearby)


def audit(qa):
    with gzip.open(qa / "MoiNoiDuongVaVia/hinh-hoc-kiem-chung.json.gz", "rt", encoding="utf-8") as f:
        archive = json.load(f)
    if archive["unit"] != "metre":
        raise ValueError("Bản kê phải dùng đơn vị mét")
    roads = load_roads(qa, archive)
    segments = list(inspect_segments(rows(qa / "HoanThienMangDuong/234-doan-sau-hai-luot.csv"), roads))
    props = rows(qa / "XeCuuThuongVaMatPho/265-cum-ven-duong.csv")
    ends = list(inspect_ends(rows(qa / "CanLeVaLoiBo/140-dau-vach.csv"), roads, props))
    pairs = Counter((e["route"], e["station_m"], e["side"]) for e in ends)
    if any(n != 1 or pairs[k, t, -s] != 1 for (k, t, s), n in pairs.items()):
        raise ValueError("Đầu vạch bị trùng hoặc thiếu đầu đối diện")
    differences = [e for e in ends if abs(e["edge_delta_m"] or 0) >= .25]
    near = [e for e in ends if e["nearby"]]
    jumps = [dict(segment=s["segment"], **j) for s in segments for j in s["jumps"]]
    summary = dict(routes=len(roads), routes_with_profiles=sum(bool(r.polygons) for r in roads.values()),
                   segments=len(segments), segments_with_source_mesh=sum(bool(s["profiles"]) for s in segments),
                   crossings=len(pairs)//2, ends_measured=sum(bool(e["mesh"]) for e in ends),
                   prop_centers=len(props), edge_differences=len(differences),
                   ends_to_review=len(near), sudden_changes=len(jumps))
    notes = [
        "Chỉ đối chiếu hồ sơ QA đã lưu. Chưa xác nhận scene hiện tại, màu vạch, va chạm hoặc lối đi bằng nhân vật.",
        "Đo từ tim đến mép phần mặt đường liền nhau trên từng mesh nguồn. Bản kê chỉ chứa một phần các mesh. Thiếu mesh không đồng nghĩa thiếu mặt đường.",
        "Tại đầu vạch thiếu mesh, tọa độ ước tính từ bề rộng ban đầu. Đối chiếu chênh mép từ 0,25 m trước khi kẻ lại vạch hoặc đặt dốc.",
        "So tâm đồ vật với cửa mở theo CSV, sâu 2,4 m thay cho 1,16 m. Kiểm tra thực địa trước khi dời vì chưa tính kích thước và hướng đi ngang.",
        "Rà hai phía các đỉnh đa giác trong từng đoạn, cách đỉnh 1 cm. Chỉ đếm khi cả hai mặt cắt bao trọn bề rộng ban đầu. Kiểm tra mép đổi từ 1 m trở lên. Có thể là nhánh rẽ, dốc hoặc chỗ đỗ có chủ đích.",
    ]
    return dict(scene=archive["sceneId"], notes=notes, summary=summary, review_ends=near,
                review_width=differences, review_transitions=jumps), segments, ends


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--qa", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    report, segments, ends = audit(args.qa)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "roads.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    for filename, table in [("road-segments.csv", segments), ("crossing-ends.csv", ends)]:
        with (args.out / filename).open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(table[0]))
            writer.writeheader()
            for row in table:
                writer.writerow({k: json.dumps(v, ensure_ascii=False) if isinstance(v, list) else v
                                 for k, v in row.items()})
    print(json.dumps(report["summary"]))


if __name__ == "__main__":
    main()

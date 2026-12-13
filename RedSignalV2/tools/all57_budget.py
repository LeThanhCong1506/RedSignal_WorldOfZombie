"""Read-only geometry and atlas accounting from local QA staging manifests.

python -B all57_budget.py                       # mounted + compact projection
python -B all57_budget.py all57_saved           # actual readback
python -B all57_budget.py all57_release --packs # include pack details

Counts describe the authored geometry referenced by visible bindings, not
engine Cost, FPS, GPU residency, draw calls or camera-specific visibility.
Only the scratch directory beside tools is used. No editor imports or writes.
"""
import argparse
from collections import Counter
from pathlib import Path
import json
import struct


D = Path(__file__).resolve().parents[1] / '.studio-v2'


def _read(key):
    if not key.isidentifier():
        raise ValueError('Expected a snapshot stem, without path or suffix')
    return json.loads((D / (key + '.json')).read_text(encoding='utf-8'))


def _library():
    meshes, links, images = {}, {}, {}
    for path in sorted(D.glob('RS*_lib.json')):
        key = path.stem[:-4]
        lib = _read(path.stem)
        for row in _read(key):
            ref = lib['meshes'][row['name']]
            entry = key, row['name'], row['triangles']
            if meshes.setdefault(ref, entry) != entry:
                raise ValueError('Ambiguous generated mesh reference ' + ref)
        if lib.get('material') and lib.get('png'):
            mat, tex = lib['material'], lib['png']
            if links.setdefault(mat, tex) != tex:
                raise ValueError('Conflicting atlas link for ' + mat)
            # Several packs reuse the same texture reference. Read only the
            # PNG header from the generating pack, once per texture ID.
            png = D / (key + '.png')
            if png.exists() and tex not in images:
                with png.open('rb') as stream:
                    magic, _, chunk, w, h = struct.unpack('>8sI4sII', stream.read(24))
                if magic != b'\x89PNG\r\n\x1a\n' or chunk != b'IHDR':
                    raise ValueError('Bad staging PNG header for ' + key)
                images[tex] = key, w*h, png.stat().st_size
    return meshes, links, images


def _visible(scene):
    by_id = {e['id']: e for e in scene}
    for e in scene:
        if not e.get('visible', True):
            continue
        node, seen = e, set()
        while node.get('ActiveSelf', True):
            if node['id'] in seen:
                raise ValueError('Parent cycle at ' + node['id'])
            seen.add(node['id'])
            if not node.get('parentId'):
                yield e
                break
            node = by_id[node['parentId']]


def _summary(rows, library, packs):
    meshes, links, images = library
    counts = Counter(e['mesh'] for e in rows if e.get('mesh'))
    matched = counts.keys() & meshes.keys()
    missing = counts.keys() - meshes.keys()
    materials = {m for e in rows if e.get('mesh') for m in e.get('materials', []) if m}
    textures = {links[m] for m in materials if m in links}
    mapped = textures & images.keys()
    result = dict(
        mesh_instances=counts.total(), distinct_meshes=len(counts),
        materials=len(materials), preset_instances=sum(e['entityType']=='PresetItem' for e in rows),
        matched_instances=sum(counts[k] for k in matched), matched_meshes=len(matched),
        instance_triangles=sum(meshes[k][2]*counts[k] for k in matched),
        unique_triangles=sum(meshes[k][2] for k in matched),
        unmeasured_instances=sum(counts[k] for k in missing),
        unmeasured_meshes=len(missing),
        unmeasured_repeats={k.rsplit('-', 1)[-1].split('.')[0]: counts[k]
                             for k in sorted(missing) if counts[k] > 1},
        known_atlases=len(textures), unknown_atlas_dimensions=len(textures-mapped),
        known_atlas_pixels=sum(images[k][1] for k in mapped),
        known_source_png_bytes=sum(images[k][2] for k in mapped),
        materials_without_atlas_manifest=len(materials-links.keys()))
    if packs:
        breakdown = Counter()
        for k in matched:
            breakdown[meshes[k][0]] += meshes[k][2]*counts[k]
        result['triangles_by_pack'] = dict(breakdown.most_common())
        result['atlases'] = sorted(images[k][0] for k in mapped)
    return result


def _delta(start, end):
    return dict(before=start, after=end, change=end-start,
                percent=round((end-start)*100/start, 3) if start else None)


def audit(snapshot='projected', *, packs=False):
    """Return JSON-safe metrics. Only 'projected' applies hypothetical rebinds."""
    library = _library()
    meshes = library[0]
    base = list(_visible(_read('all57_before')))
    projection = snapshot == 'projected'
    target = list(_visible(_read('all57_mounted' if projection else snapshot)))
    previous = {e['id']: e for e in base if e.get('mesh')}
    current = {e['id']: e for e in target if e.get('mesh')}
    plan = _read('RS57Compact_map')
    refs = _read('RS57Compact_lib')['meshes']
    compact = []
    for uid, row in plan.items():
        ref = refs[row['key']]
        old = previous[uid]['mesh']
        if (meshes[old] != (row['source'], row['part'], row['before']) or
                meshes[ref] != ('RS57Compact', row['key'], row['after'])):
            raise ValueError('Stale compact metadata for ' + uid)
        e = current.get(uid)
        if projection:
            if e is None or e['mesh'] not in (old, ref):
                raise ValueError('Mounted binding changed for ' + uid)
            e['mesh'] = ref
        if e and e['mesh'] == ref:
            compact.append(row)
    before = _summary(base, library, packs)
    after = _summary(target, library, packs)
    common = [uid for uid in previous.keys() & current.keys()
              if previous[uid]['mesh'] in meshes and current[uid]['mesh'] in meshes]
    def subtotal(collection):
        return sum(meshes[collection[i]['mesh']][2] for i in common)
    def unmatched(collection):
        return Counter(e['mesh'] for e in collection.values() if e['mesh'] not in meshes)
    def paired(a, b):
        return _delta(sum(e[a] for e in compact), sum(e[b] for e in compact))
    keys = ('instance_triangles', 'unique_triangles', 'mesh_instances', 'materials',
            'known_atlases', 'known_atlas_pixels', 'known_source_png_bytes')
    return dict(
        baseline='all57_before', target=snapshot, projected=projection,
        scope='Visible authored mesh bindings with exact staged IDs. Excludes unmeasured meshes and presets. PNG bytes refer to staged source files, not runtime memory.',
        before=before, after=after, changes={k:_delta(before[k], after[k]) for k in keys},
        same_entities=len(common), same_entity_triangles=_delta(subtotal(previous), subtotal(current)),
        unmeasured_mesh_counts_unchanged=unmatched(previous)==unmatched(current),
        compact=dict(planned=len(plan), bound=len(compact),
                     triangles=paired('before','after'),
                     source_vertices=paired('source_vertices','unique_vertices')))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('snapshot', nargs='?', default='projected')
    cli.add_argument('--packs', action='store_true')
    args = cli.parse_args()
    print(json.dumps(audit(args.snapshot, packs=args.packs), indent=2))

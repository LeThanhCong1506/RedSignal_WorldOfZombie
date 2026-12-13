"""Scenic closures outside the four existing parapets. Generation is offline."""
from functools import lru_cache
from io import BytesIO
from math import atan2, cos, degrees, radians, sin
from pathlib import Path
from random import Random
from shutil import copyfile
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
from PIL import Image
import numpy as np

import all57_surface
import geometry
from all57_periphery import tower, face
from outbreak_props import Frame
from studio_v2 import D, read, write

KEY = 'RS57Corners'


class _DisposablePNG(BytesIO):
    """The atlas builder reopens its PNG between base, wear and final passes."""
    name = 'scratch.png'

    def write(self, data):
        if data == b'\x89PNG\r\n\x1a\n':
            self.seek(0)
            self.truncate()
        return super().write(data)


@lru_cache(maxsize=1)
def _atlas():
    # The original packed UV layout depends on the set of unused keys. Freeze
    # the set that was present in RS57Finish, independently of new props.
    names = set("""
        amber asphalt black blue board brick broken char chip chrome cinder
        concrete crackedBay cracks dark dirtyBlue dirtyGold dirtyGreen
        dirtyMetal dirtyRed dirtyWhite dust foliage glass ivory letter metal
        mulch news notice patch rain red rubber rust scorched slate slip
        stainWall stone ticket tread trim vents warning wood yellow
    """.split())
    signs = read('RS57Finish_signs')
    names.update('sign%d' % i for i in range(len(signs)))
    ref = SimpleNamespace(faces={'Finish': [(None, k, None) for k in names]})
    with _DisposablePNG() as tmp:
        uv = all57_surface.provide(ref)(signs, tmp)
        with Image.open(tmp) as generated, Image.open(D/'RS57Finish.png') as source:
            if not np.array_equal(np.asarray(generated), np.asarray(source)):
                raise ValueError('RS57Finish staging atlas differs from the reconstructed layout')
    return uv


def atlas_uv():
    """Copy of the validated RS57Finish UV map. No output files or new textures."""
    return _atlas().copy()


def _viaduct(m, sx, z0):
    # Carry the three original profiles into a concrete end abutment. The
    # return rail closes the parapet end, leaving a service bay under the span.
    def box(u, h, z, w, dy, d, key):
        m.box((sx*(195.5+u), h, z0-z), (w, dy, d), key)
    for h, z, dy, d, key in [(6.07,5.681,1.129,7.821,'dark'),
                             (6.748,1.803,.76,.428,'dirtyWhite'),
                             (7.536,1.802,.105,.139,'metal')]:
        box(6.5, h, z, 13, dy, d, key)
    for u in (.55, 6.48, 12.89):
        box(u, 7.33, 1.802, .157, .57, .156, 'dirtyMetal')
    box(12.15, 2.72, 5.68, 1.695, 5.573, 7.82, 'concrete')
    box(12.78, 6.748, 5.782, .415, .76, 7.53, 'dirtyWhite')
    box(12.89, 7.536, 5.662, .139, .105, 7.585, 'metal')
    for dz in (5.57, 9.312):
        box(12.89, 7.33, dz, .157, .57, .156, 'dirtyMetal')
    f = Frame(m, (sx*207.65, 0, z0-1.76))
    face(f, 0, 4.48, 0, 1.68, .48, 'warning')


def _quay(m, sx, z0):
    # The dock edge turns inland behind the side tower. The short panel row
    # follows the back of the water channel between the two existing quays.
    def box(u, h, z, w, dy, d, key):
        m.box((sx*(195.5+u), h, z0+z), (w, dy, d), key)
    box(12.9, .369, 21.5, 25.8, .795, 1.02, 'concrete')
    box(25.29, .369, 12.75, 1.02, .795, 16.48, 'concrete')
    box(11.6, 1.817, 22.1, 23.2, 3.688, .75, 'dirtyMetal')
    f = Frame(m, (sx*207.1, 0, z0+21.675), 180)
    for j in range(5):
        face(f, (j-2)*4.61, 2.13, 0, 4.53, 2.93,
             ('dirtyBlue','scorched','dirtyBlue','dirtyRed','vents')[j])
    for u in (1.5, 10.8, 20.1):
        box(u, .931, 21.321, .378, .378, .407, 'rust')


def _skyline(m, sx, sz):
    z0 = 195.5 if sz > 0 else -180.5
    name = ('N' if sz > 0 else 'S') + ('E' if sx > 0 else 'W')
    m.group('Return57'+name, (sx*192, 0, z0-sz*3))
    if sz < 0:
        _viaduct(m, sx, z0)
        sites = [(16.6,23,19,11.8,23,5), (35.9,13.4,17,13,63,8),
                 (33,42,20,15,41,12)]
    else:
        _quay(m, sx, z0)
        sites = [(21.2,34,28,11.8,19,4), (37.2,14,21,13,65,7),
                 (37,51,21,16,41,11)]
    rng = Random(775+sx*11+sz*73)
    for j, (u, v, w, d, angle, floors) in enumerate(sites):
        a = radians(angle)
        yaw = degrees(atan2(-sx*sin(a), -sz*cos(a)))
        f = Frame(m, (sx*(195.5+u), 0, z0+sz*v), yaw)
        h = 3.12*(floors+sx*(1 if j == 1 else -1))
        tower(f, 0, d/2, w, d, h, rng, j == 2)
        if j == 0:
            # A vacant freight exchange behind the street and the waterway.
            for i in range(-1,2):
                face(f, i*w*.301, 1.99, d/2+.061, .264*w, 3.85, 'vents')
            f.box((0,4.028,d/2+.55), (.91*w,.223,1.245), 'dirtyMetal')
    points = np.concatenate([p+m.p for p, _, _ in m.faces[m.k]])
    # Every vertex is in the outer quadrant, including the service rail.
    assert min(sx*points[:,0]) >= 195.5-1.e-6
    assert min(sz*(points[:,2]-z0)) > 1.52
    assert max(sx*points[:,0]-195.5) < 109
    assert max(sz*(points[:,2]-z0)) < 109
    return _horizon(m, sx, sz, z0)


def _horizon(m, sx, sz, z0):
    """Intersect eye-level rays through the angular gap between the old towers."""
    starts, spans = [], []
    for facepts, key, normals in m.faces[m.k]:
        pts = facepts+m.p
        if abs(normals[0][1]) > 1.e-5 or not min(pts[:,1]) < 2.56 < max(pts[:,1]):
            continue
        xz = (pts[:,[0,2]]-[195.5*sx, z0])*[sx, sz]
        starts.append(xz[0])
        spans.append(xz[np.argmax(np.linalg.norm(xz-xz[0], axis=1))]-xz[0])
    def cross(a,b):
        return a[...,0]*b[...,1]-a[...,1]*b[...,0]
    n = 0
    for eye in ([19.04,15.74], [5,5], [2,2], [31,22], [13,28], [39,43]):
        near = np.array([4.54, 28 if sz>0 else 14])+eye
        far = np.array([14,4.54])+eye
        a = np.linspace(atan2(*near), atan2(*far), 241)
        ray = np.stack((np.sin(a),np.cos(a)), axis=1)[:,None,:]
        start = np.asarray(starts)+eye
        span = np.asarray(spans)
        denom = cross(ray,span)
        with np.errstate(divide='ignore', invalid='ignore'):
            along = cross(start,ray)/denom
            dist = cross(start,span)/denom
        hit = np.any((along>=0)&(along<=1)&(dist>0),axis=1)
        assert np.all(hit), (m.k,eye,a[~hit]*180/np.pi)
        n += len(a)
    return n


def build():
    m = geometry.Model()
    tested = sum(_skyline(m, sx, sz) for sx in (-1,1) for sz in (-1,1))
    assert len(m.groups)==4 and all(not q['colliders'] and q['material'] is None
                                    for q in m.groups.values())
    assert sum(len(p)-2 for group in m.faces.values() for p,_,_ in group) < 1200
    uv = atlas_uv()
    manifest = {}
    # Model.save emits an intermediate OBJ and empty sign manifest. Keep both
    # transient, and leave material unset so the exporter uses our tiled UVs.
    with TemporaryDirectory(dir=D) as scratch:
        tmp = Path(scratch)
        with patch.object(geometry,'D',tmp), patch.object(geometry,'write',manifest.__setitem__):
            m.save(KEY, atlas_fn=lambda *_:uv)
        expected = []
        for name in m.groups:
            for p,key,_ in m.faces[name]:
                assert len(p)==4
                l,b,r,t = uv[key]
                expected.extend([(l,b),(r,b),(r,t),(l,t)])
        actual = [[float(x) for x in line.split()[1:]] for line in
                  (tmp/(KEY+'.obj')).read_text().splitlines() if line.startswith('vt ')]
        assert len(actual)==len(expected) and np.allclose(actual,expected,rtol=0,atol=5.1e-8)
        for entry in manifest[KEY]:
            entry['material'] = read('RS57Finish_lib')['material']
        copyfile(tmp/(KEY+'.fbx'), D/(KEY+'.fbx'))
        write(KEY, manifest[KEY])
    print('Verified horizon rays',tested,'UV pairs',len(actual),'new textures',0)


if __name__ == '__main__':
    build()

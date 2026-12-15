"""
Eileen - generator for the Reel of Us player model.

Builds Eileen entirely from code (no external assets): body, face, hair, outfit, painted textures,
an armature with computed skin weights and the animation clips the game plays, then writes
duo/assets/models/eileen.glb and eileen.blend.

  blender -b --factory-startup -P duo/tools/blender/eileen.py -- [--out DIR] [--render DIR] [--no-export]

  --out DIR      where eileen.glb / eileen.blend go (default: duo/assets/models)
  --render DIR   also render preview sheets (turnaround, face, poses) into DIR
  --no-export    build (and render) only

Conventions: Blender Z-up, she faces -Y, her left is +X. The glTF exporter turns that into Y-up
facing +Z, which is what the game expects (models face +Z at yaw 0). Everything is designed in
metres and finally scaled so that platform sole to top of hair is exactly HEIGHT.

Clips: idle, walk, run, jump (one-shot), fall, notice (hand over the eyes), wave. notice and wave
are written so the game can layer their upper-body bones (see OVERLAY_BONES) over the legs of
walk/run.
"""
import bpy
import bmesh
import math
import os
import sys
import json
import struct
import numpy as np
from math import sin, cos, pi, radians, exp, acos, asin, copysign
from mathutils import Vector, Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree

NAME = 'eileen'  # file names: NAME.glb / NAME.blend, preview sheets NAME_*.png
HEIGHT = 1.55  # m, sole to top of hair
FPS = 30
OVERLAY_BONES = ('shoulder_R', 'upper_arm_R', 'forearm_R', 'hand_R', 'neck', 'head')


# --------------------------------------------------------------------------------------------- args
def _args():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    o = {'out': None, 'render': None, 'export': True, 'probe': False}
    i = 0
    while i < len(a):
        if a[i] == '--probe':
            o['probe'] = True; i += 1
            continue
        if a[i] == '--out':
            o['out'] = a[i + 1]; i += 2
        elif a[i] == '--render':
            o['render'] = a[i + 1]; i += 2
        elif a[i] == '--no-export':
            o['export'] = False; i += 1
        else:
            raise SystemExit('unknown argument: ' + a[i])
    return o


OPTS = _args()
if not bpy.app.background:
    # run from inside an open Blender (Text editor / Python console): exec() this file with
    # GUI_OPTS = {...} in its globals; by default it only builds, it doesn't export
    OPTS.update({'export': False}, **globals().get('GUI_OPTS', {}))
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(OPTS['out'] or os.path.join(HERE, '..', '..', 'assets', 'models'))


# --------------------------------------------------------------------------------------------- math
def V(x, y, z):
    return Vector((x, y, z))


def clamp(x, a, b):
    return a if x < a else b if x > b else x


def sstep(e0, e1, x):
    t = clamp((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def ssa(e0, e1, x):
    """smoothstep for numpy arrays"""
    t = np.clip((np.asarray(x) - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def g2(dx, sx, dz, sz):
    return exp(-(dx / sx) ** 2 - (dz / sz) ** 2)


def wrapa(a):
    return (a + pi) % (2 * pi) - pi


def catmull(pts, n):
    P = [pts[0] * 2 - pts[1]] + list(pts) + [pts[-1] * 2 - pts[-2]]
    segs = len(pts) - 1
    out = []
    for k in range(n):
        u = k / (n - 1) * segs
        i = min(int(u), segs - 1)
        t = u - i
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t))
    return out


# --------------------------------------------------------------------------------------------- colour
def hex_srgb(h):
    return ((h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255)


def lin(h):
    c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in hex_srgb(h)]
    return (c[0], c[1], c[2], 1.0)


SKIN = 0xdeae92
HAIR = 0x0b0a0d
SHIRT = 0x141317
LIPS = 0xc23a30  # coral red
IRIS = 0x3d2617


def material(name, col=None, rough=0.75, metal=0.0, image=None, spec=0.3, clip=False):
    """clip: alpha-tested cut-outs (hair cards). Image alpha -> Math Round -> Alpha, which the glTF
    exporter writes as alphaMode MASK (cutoff 0.5); materials stay double-sided."""
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    nodes = m.node_tree.nodes
    p = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
    if col is not None:
        p.inputs['Base Color'].default_value = lin(col)
        m.diffuse_color = lin(col)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    if spec is not None:
        p.inputs['Specular IOR Level'].default_value = spec
    if image is not None:
        t = nodes.new('ShaderNodeTexImage')
        t.image = image
        t.location = (-420, 260)
        m.node_tree.links.new(t.outputs['Color'], p.inputs['Base Color'])
        if clip:
            r = nodes.new('ShaderNodeMath')
            r.operation = 'ROUND'
            r.location = (-200, 0)
            m.node_tree.links.new(t.outputs['Alpha'], r.inputs[0])
            m.node_tree.links.new(r.outputs[0], p.inputs['Alpha'])
            try:
                m.surface_render_method = 'DITHERED'
            except Exception:
                pass
    return m


# --------------------------------------------------------------------------------------------- texture painting
class Paint:
    """RGBA float canvas (sRGB values, row 0 = bottom = v 0) with anti-aliased capsule strokes."""

    def __init__(self, w, h, rgb):
        self.w, self.h = w, h
        self.a = np.zeros((h, w, 4), np.float32)
        self.a[..., :3] = rgb
        self.a[..., 3] = 1.0
        yy, xx = np.mgrid[0:h, 0:w]
        self.xx = xx.astype(np.float32) + 0.5
        self.yy = yy.astype(np.float32) + 0.5

    def mask(self, segs, soft=1.0):
        m = np.zeros((self.h, self.w), np.float32)
        for x0, y0, x1, y1, r in segs:
            pad = r + 2 * soft + 2
            xa, xb = int(max(0, min(x0, x1) - pad)), int(min(self.w, max(x0, x1) + pad + 1))
            ya, yb = int(max(0, min(y0, y1) - pad)), int(min(self.h, max(y0, y1) + pad + 1))
            if xa >= xb or ya >= yb:
                continue
            X, Y = self.xx[ya:yb, xa:xb], self.yy[ya:yb, xa:xb]
            dx, dy = x1 - x0, y1 - y0
            L2 = dx * dx + dy * dy
            t = np.clip(((X - x0) * dx + (Y - y0) * dy) / L2, 0, 1) if L2 > 1e-9 else 0.0
            d = np.hypot(X - (x0 + t * dx), Y - (y0 + t * dy))
            c = np.clip((r - d) / soft + 0.5, 0, 1)
            np.maximum(m[ya:yb, xa:xb], c, out=m[ya:yb, xa:xb])
        return m

    def blend(self, m, rgb, alpha=1.0):
        k = (m * alpha)[..., None]
        self.a[..., :3] = self.a[..., :3] * (1 - k) + np.array(rgb, np.float32) * k

    def gauss(self, cx, cy, sx, sy, rgb, alpha):
        self.blend(np.exp(-(((self.xx - cx) / sx) ** 2 + ((self.yy - cy) / sy) ** 2)), rgb, alpha)

    def image(self, name, alpha=False):
        img = bpy.data.images.new(name, self.w, self.h, alpha=alpha)
        a = np.clip(self.a, 0, 1)
        if not alpha:
            a[..., 3] = 1
        img.pixels.foreach_set(a.ravel())
        img.pack()
        return img

    def poly(self, pts, ss=3):
        """Anti-aliased fill of a closed polygon [(x, y)] in px (even-odd, ss x ss supersampling)."""
        pts = np.array(pts, np.float32)
        xa, ya = np.floor(pts.min(0)).astype(int) - 1
        xb, yb = np.ceil(pts.max(0)).astype(int) + 2
        xa, ya, xb, yb = max(xa, 0), max(ya, 0), min(xb, self.w), min(yb, self.h)
        m = np.zeros((self.h, self.w), np.float32)
        if xa >= xb or ya >= yb:
            return m
        acc = np.zeros((yb - ya, xb - xa), np.float32)
        x1, y1 = pts[:, 0], pts[:, 1]
        x2, y2 = np.roll(x1, -1), np.roll(y1, -1)
        for oy in range(ss):
            for ox in range(ss):
                X = self.xx[ya:yb, xa:xb] - 0.5 + (ox + 0.5) / ss
                Y = self.yy[ya:yb, xa:xb] - 0.5 + (oy + 0.5) / ss
                inside = np.zeros(X.shape, bool)
                for k in range(len(pts)):
                    if y1[k] == y2[k]:
                        continue
                    c = ((y1[k] > Y) != (y2[k] > Y)) & (X < (x2[k] - x1[k]) * (Y - y1[k]) / (y2[k] - y1[k]) + x1[k])
                    inside ^= c
                acc += inside
        m[ya:yb, xa:xb] = acc / (ss * ss)
        return m

    def soften(self, m, r):
        """Cheap separable box blur (r px, 2 passes) of a mask."""
        for _ in range(2):
            for ax in (0, 1):
                c = np.cumsum(np.pad(m, [(r + 1, r) if a == ax else (0, 0) for a in (0, 1)], mode='edge'), axis=ax)
                if ax == 0:
                    m = (c[2 * r + 1:] - c[:-2 * r - 1]) / (2 * r + 1)
                else:
                    m = (c[:, 2 * r + 1:] - c[:, :-2 * r - 1]) / (2 * r + 1)
        return m


def poly_segs(pts, r):
    """pts: [(x, y)] in px, r: px or list of px per point -> capsule segments"""
    rs = r if isinstance(r, (list, tuple)) else [r] * len(pts)
    return [(a[0], a[1], b[0], b[1], (ra + rb) / 2) for a, b, ra, rb in zip(pts, pts[1:], rs, rs[1:])]


# --------------------------------------------------------------------------------------------- mesh building
def make_obj(name, verts, faces, uvs=None, mat=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    if uvs is not None:
        uvl = me.uv_layers.new(name='UVMap')
        uvl.data.foreach_set('uv', [c for f in uvs for uv in f for c in uv])
    me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons))
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if mat is not None:
        me.materials.append(mat)
    return ob


def build_mesh(name, rings, closed=True, cap0=False, cap1=False, wrap=False, vuv=None, face_uv=None,
               mat=None, smooth=True):
    """Quads between consecutive rings (lists of points). closed: rings wrap around; wrap: last ring
    connects to the first. vuv: per-vertex UVs; face_uv(points) -> 4 UVs; else ring/row UVs."""
    n, m = len(rings[0]), len(rings)
    verts = [Vector(p) for r in rings for p in r]
    vuv = list(vuv) if vuv is not None else None
    faces, uvs = [], []
    ni, mj = (n if closed else n - 1), (m if wrap else m - 1)
    for j in range(mj):
        j2 = (j + 1) % m
        for i in range(ni):
            i2 = (i + 1) % n
            f = (j * n + i, j * n + i2, j2 * n + i2, j2 * n + i)
            faces.append(f)
            if face_uv is not None:
                uvs.append(face_uv([verts[k] for k in f]))
            elif vuv is not None:
                uvs.append(tuple(vuv[k] for k in f))
            else:
                du = n if closed else n - 1
                uvs.append(((i / du, j / mj), ((i + 1) / du, j / mj), ((i + 1) / du, (j + 1) / mj), (i / du, (j + 1) / mj)))
    for cap, jr in ((cap0, 0), (cap1, m - 1)):
        if not cap:
            continue
        c = len(verts)
        ring = [verts[jr * n + i] for i in range(n)]
        verts.append(sum(ring, Vector()) / n)
        cuv = (0.5, 0.0 if jr == 0 else 1.0)
        if vuv is not None:
            us = [vuv[jr * n + i] for i in range(n)]
            cuv = (sum(u[0] for u in us) / n, sum(u[1] for u in us) / n)
            vuv.append(cuv)
        for i in range(n):
            i2 = (i + 1) % n
            f = (c, jr * n + i2, jr * n + i) if jr == 0 else (c, jr * n + i, jr * n + i2)
            faces.append(f)
            if face_uv is not None:
                uvs.append(tuple(face_uv([verts[k] for k in f])[:3]))
            elif vuv is not None:
                uvs.append(tuple(vuv[k] for k in f))
            else:
                uvs.append((cuv, cuv, cuv))
    return make_obj(name, verts, faces, uvs, mat, smooth)


def ring(c, ax, ay, rx, ry, n, ex=2.0, fn=None):
    out = []
    for i in range(n):
        a = 2 * pi * i / n
        ca, sa = cos(a), sin(a)
        x = math.copysign(abs(ca) ** (2 / ex), ca) * rx
        y = math.copysign(abs(sa) ** (2 / ex), sa) * ry
        if fn is not None:
            x, y = fn(a, x, y)
        out.append(c + ax * x + ay * y)
    return out


def tube_rings(stations, ref, n, ex=2.0):
    """stations: (point, rx, ry[, ex]); rx along `ref` (made perpendicular), ry along t x ref."""
    pts = [Vector(s[0]) for s in stations]
    rings = []
    for k, s in enumerate(stations):
        t = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
        r = ref(k / (len(pts) - 1)) if callable(ref) else ref
        ax = (r - r.dot(t) * t).normalized()
        ay = t.cross(ax)
        rings.append(ring(pts[k], ax, ay, s[1], s[2], n, s[3] if len(s) > 3 else ex))
    return rings


def tube(name, stations, ref=V(0, -1, 0), n=16, ex=2.0, cap0=True, cap1=True, mat=None, face_uv=None):
    return build_mesh(name, tube_rings(stations, ref, n, ex), True, cap0, cap1, mat=mat, face_uv=face_uv)


def apply_mods(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    bpy.data.meshes.remove(old)


def solidify(ob, t, offset=-1.0):
    md = ob.modifiers.new('solid', 'SOLIDIFY')
    md.thickness = t
    md.offset = offset
    md.use_even_offset = False
    apply_mods(ob)


def orient_out(ob, ref):
    """Flip all faces if they mostly point towards `ref` (for patches whose winding is not obvious)."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.normal_update()
    s = sum(f.normal.dot(f.calc_center_median() - ref) * f.calc_area() for f in bm.faces)
    if s < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()


def vco(ob):
    a = np.empty(len(ob.data.vertices) * 3, np.float32)
    ob.data.vertices.foreach_get('co', a)
    return a.reshape(-1, 3)


# ============================================================================================ design
# Proportions (before the final scale to HEIGHT).
SHOULDER_ANGLE = 45  # A-pose: arms 45 deg from vertical

J = {}  # bone -> (head, tail, parent)


def build_joints():
    J['root'] = (V(0, 0, 0), V(0, 0, 0.12), None)
    J['hips'] = (V(0, 0.005, 0.86), V(0, 0.005, 0.98), 'root')
    J['spine'] = (V(0, 0.005, 0.98), V(0, 0.0, 1.10), 'hips')
    J['chest'] = (V(0, 0.0, 1.10), V(0, 0.008, 1.25), 'spine')
    J['neck'] = (V(0, 0.012, 1.25), V(0, 0.010, 1.37), 'chest')
    J['head'] = (V(0, 0.010, 1.37), V(0, 0.010, 1.535), 'neck')
    J['hair_1'] = (V(0, 0.085, 1.40), V(0, 0.125, 1.22), 'head')
    J['hair_2'] = (V(0, 0.125, 1.22), V(0, 0.150, 1.00), 'hair_1')
    a = radians(SHOULDER_ANGLE)
    for s, sfx in ((1, '_L'), (-1, '_R')):
        S = V(s * 0.158, 0.0, 1.198)
        d = V(s * sin(a), 0, -cos(a))
        E = S + d * 0.27
        W = E + d * 0.235
        T = W + d * 0.17
        J['shoulder' + sfx] = (V(s * 0.025, 0.0, 1.225), S, 'chest')
        J['upper_arm' + sfx] = (S, E, 'shoulder' + sfx)
        J['forearm' + sfx] = (E, W, 'upper_arm' + sfx)
        J['hand' + sfx] = (W, T, 'forearm' + sfx)
        H, K, A = V(s * 0.094, 0.0, 0.80), V(s * 0.086, -0.004, 0.46), V(s * 0.079, 0.014, 0.125)
        J['thigh' + sfx] = (H, K, 'hips')
        J['shin' + sfx] = (K, A, 'thigh' + sfx)
        J['foot' + sfx] = (A, V(s * 0.080, -0.125, 0.045), 'shin' + sfx)


def init_skeleton():
    """(Re)build the joint table and the tables derived from it (other characters override build_joints)."""
    global BONES, REST, ARM_DIR, PALM_REST
    J.clear()
    build_joints()
    BONES = list(J.keys())
    REST = {b: (J[b][1] - J[b][0]).normalized() for b in BONES}
    ARM_DIR = {sfx: REST['upper_arm' + sfx] for sfx in ('_L', '_R')}
    PALM_REST = {'_L': V(-cos(radians(SHOULDER_ANGLE)), 0, -sin(radians(SHOULDER_ANGLE))),
                 '_R': V(cos(radians(SHOULDER_ANGLE)), 0, -sin(radians(SHOULDER_ANGLE)))}


init_skeleton()

# shirt: (z, half depth, half width, y offset) - oversized and boxy, dropped shoulders
SHIRT_T = [
    (0.640, 0.136, 0.212, -0.006),
    (0.740, 0.136, 0.212, -0.007),
    (0.850, 0.134, 0.204, -0.009),
    (0.950, 0.134, 0.196, -0.011),
    (1.030, 0.139, 0.195, -0.012),
    (1.100, 0.142, 0.196, -0.013),
    (1.160, 0.134, 0.196, -0.008),
    (1.215, 0.115, 0.192, -0.002),
    (1.245, 0.096, 0.180, 0.000),
    (1.266, 0.068, 0.108, 0.004),
    (1.280, 0.054, 0.062, 0.008),
]
SHIRT_EX = 2.6


def shirt_dims(z):
    t = np.array(SHIRT_T)
    return tuple(float(np.interp(z, t[:, 0], t[:, k])) for k in (1, 2, 3))


def shirt_y(x, z, front=True):
    hd, hw, yo = shirt_dims(z)
    q = max(0.0, 1 - (abs(x) / hw) ** SHIRT_EX) ** (1 / SHIRT_EX)
    return yo - hd * q if front else yo + hd * q


# head
HC = V(0, 0.004, 1.418)
EYE_X, EYE_Z, NOSE_Z, MOUTH_Z, CHIN_Z = 0.0330, 1.426, 1.386, 1.356, 1.322
ER = 0.0133  # eyeball radius
HEAD_DROP = 0.019  # the head is modelled at HC and then lowered by this much


def head_base(u):
    x, y, z = u
    t = sstep(0.1, -1.0, z)
    sx = 0.074 * (1 - 0.25 * t ** 1.6) * (1 + 0.04 * (1 - z * z))
    if y < 0:
        # lower face: keep the front full down to the chin instead of the ellipsoid falling away
        fz = float(np.interp(z, [-1.0, -0.97, -0.90, -0.75, -0.58, -0.25], [2.4, 2.4, 2.02, 1.45, 1.165, 1.0]))
        sy = 0.089 * (1 - 0.10 * t) * (1 + 0.12 * x * x) * (1 + (fz - 1) * max(0.0, 1 - 1.6 * x * x))
    else:
        sy = 0.099 * (1 - 0.50 * t ** 1.1)
    return HC + V(x * sx, y * sy, z * (0.116 if z > 0 else 0.107))


def face_disp(xw, zw):
    """Relief of the face (negative = forwards). Eyes, brows and lips are painted, so this only
    carries the big forms: a small nose, soft sockets with the eyeball bulge, full cheeks, lips."""
    ax = abs(xw)
    s = clamp((1.436 - zw) / (1.436 - NOSE_Z), 0, 1)
    amt = (0.0032 + 0.0130 * s ** 1.5) * sstep(1.446, 1.430, zw) if zw > NOSE_Z else 0.0158 * exp(-((NOSE_Z - zw) / 0.0060) ** 2)
    sig = 0.0046 + 0.0044 * s
    dy = -amt * exp(-(xw / sig) ** 2)
    dy -= 0.0024 * g2(ax - 0.0098, 0.0040, zw - (NOSE_Z + 0.002), 0.0040)   # nostril wings
    dy += 0.0045 * g2(ax - EYE_X, 0.0150, zw - EYE_Z, 0.0100)                # eye sockets
    dy -= 0.0022 * g2(ax - 0.0326, 0.0115, zw - 1.4262, 0.0056)              # eyeball under the lids
    dy -= 0.0018 * g2(ax - 0.030, 0.020, zw - (EYE_Z + 0.022), 0.006)        # brow ridge
    dy -= 0.0040 * g2(ax - 0.041, 0.016, zw - 1.397, 0.015)                  # cheeks
    dy -= 0.0030 * g2(xw, 0.024, zw - (MOUTH_Z + 0.002), 0.016)              # mouth area (muzzle)
    dy -= 0.0013 * g2(xw, 0.0110, zw - (MOUTH_Z + 0.0032), 0.0030)           # upper lip
    dy -= 0.0020 * g2(xw, 0.0105, zw - (MOUTH_Z - 0.0043), 0.0034)           # lower lip
    dy += 0.0006 * g2(xw, 0.0140, zw - MOUTH_Z, 0.0008)                      # lip line
    dy -= 0.0085 * g2(xw, 0.015, zw - (CHIN_Z + 0.001), 0.011)               # chin
    dy += 0.0006 * g2(xw, 0.0028, zw - 1.371, 0.006)                         # philtrum
    dy += 0.0022 * g2(xw, 0.012, zw - (MOUTH_Z - 0.0115), 0.0040)            # under-lip crease
    return dy


# painted eyes (design units): inner / outer corner, iris; s = +1 her left
EYE_IN = (0.0158, 1.4242)
EYE_OUT = (0.0490, 1.4280)
IRIS_C = (0.0326, 1.4266)
IRIS_R = 0.0064


def eye_lids(xl):
    """Upper and lower lid z at |x| = xl (almond, a little upturned: fox-eye liner shape)."""
    t = np.clip((xl - EYE_IN[0]) / (EYE_OUT[0] - EYE_IN[0]), 0, 1)
    base = EYE_IN[1] + (EYE_OUT[1] - EYE_IN[1]) * t
    up = base + 0.0056 * np.clip(np.sin(pi * t ** 0.85), 0, 1) ** 0.85
    lo = base - 0.0036 * np.clip(np.sin(pi * t ** 1.1), 0, 1)
    return t, up, lo


def brow_line(b):
    """Brow centre z and half thickness along b in [0, 1] (inner -> tail): high, defined arch."""
    b = np.asarray(b, np.float32)
    rise = 1.4412 + 0.0042 * np.sin(pi / 2 * np.clip(b / 0.70, 0, 1)) ** 1.2
    fall = 1.4454 - 0.0034 * np.clip((b - 0.70) / 0.30, 0, 1) ** 1.3
    zc = np.where(b < 0.70, rise, fall)
    h = np.interp(b, [0, 0.12, 0.6, 0.85, 1.0], [0.0027, 0.0029, 0.0025, 0.0016, 0.0005])
    return zc, h


BROW_X = (0.0120, 0.0550)
FRINGE_Z = 1.461  # where the micro fringe ends (mid forehead, well above the brows)


def face_uv_of(p):
    return (0.5 + p.x / 0.16, (p.z - 1.29) / 0.26)


# eyes: lid opening (degrees on the eyeball: th outward, ph up)
TH_IN, TH_OUT, PH_IN, PH_OUT = -44.0, 47.0, -2.0, 7.0


def lid_q(th):
    return clamp((2 * th - TH_IN - TH_OUT) / (TH_OUT - TH_IN), -1, 1)


def upper_edge(th):
    q = lid_q(th)
    return lerp(PH_IN, PH_OUT, (q + 1) / 2) + 21 * (1 - q * q) ** 0.8


def lower_edge(th):
    q = lid_q(th)
    return lerp(PH_IN, PH_OUT, (q + 1) / 2) - 12 * (1 - q * q) ** 0.9


def sph_dir(s, th, ph):
    th, ph = radians(th), radians(ph)
    return V(s * sin(th) * cos(ph), -cos(th) * cos(ph), sin(ph))


# legs: (z, half depth, half width)
LEG_T = [(0.88, 0.084, 0.094), (0.80, 0.092, 0.101), (0.72, 0.090, 0.098), (0.64, 0.083, 0.090),
         (0.57, 0.073, 0.078), (0.51, 0.062, 0.064), (0.465, 0.054, 0.056), (0.43, 0.053, 0.053),
         (0.38, 0.057, 0.054), (0.33, 0.057, 0.052), (0.27, 0.048, 0.044), (0.21, 0.039, 0.037),
         (0.16, 0.033, 0.031), (0.125, 0.031, 0.030), (0.10, 0.030, 0.030)]
LEG_TOP, LEG_BOT = 0.88, 0.10


def leg_dims(z):
    t = np.array(LEG_T)[::-1]
    return float(np.interp(z, t[:, 0], t[:, 1])), float(np.interp(z, t[:, 0], t[:, 2]))


def leg_center(s, z):
    H, K, A = J['thigh' + ('_L' if s > 0 else '_R')][0], J['shin' + ('_L' if s > 0 else '_R')][0], J['shin' + ('_L' if s > 0 else '_R')][1]
    if z >= K.z:
        p = K.lerp(H, (z - K.z) / (H.z - K.z))
    else:
        p = A.lerp(K, (z - A.z) / (K.z - A.z))
    calf = 0.007 * exp(-((z - 0.355) / 0.05) ** 2)
    return V(p.x, p.y + calf, z)


# ============================================================================================ textures
# Late-PS2 look: low-ish poly forms, everything else (eyes, make-up, lips, strands, prints, ink)
# hand-painted into the textures, with soft shading baked in.
SHIRT_TEX = (1024, 1600, 2400.0, 0.2133, 0.62)  # w, h, px per metre, half width, z of row 0


def mix(a, b, t):
    t = np.clip(t, 0, 1)
    if np.ndim(t) == 2:
        t = t[..., None]
    return a * (1 - t) + np.asarray(b, np.float32) * t


def tex_shirt():
    """Washed black tee with a grey-white x-ray skeleton: spine, ribcage, collarbones, pelvis."""
    W, H, S, X0, Z0 = SHIRT_TEX
    P = Paint(W, H, hex_srgb(SHIRT))
    rng = np.random.default_rng(3)
    n = np.kron(rng.random((H // 8 + 1, W // 8 + 1)).astype(np.float32), np.ones((8, 8), np.float32))[:H, :W]
    P.a[..., :3] *= (0.88 + 0.20 * P.soften(n, 6))[..., None]
    bones = []

    def px(x, z):
        return ((x + X0) * S, (z - Z0) * S)

    def cap(x0, z0, x1, z1, r):
        a, b = px(x0, z0), px(x1, z1)
        bones.append((a[0], a[1], b[0], b[1], r * S))

    def poly(pts, r, mirror=True):
        for sg in ((1, -1) if mirror else (1,)):
            for (xa, za), (xb, zb) in zip(pts, pts[1:]):
                cap(sg * xa, za, sg * xb, zb, r)

    # spine: small cervical, then thoracic, big lumbar vertebrae; bodies + transverse processes
    z = 1.235
    while z > 0.76:
        k = sstep(1.18, 0.86, z)
        w, h = 0.010 + 0.013 * k, 0.0075 + 0.0035 * k
        cap(-w + h, z, w - h, z, h)
        cap(-w - 0.010 - 0.008 * k, z + 0.002, w + 0.010 + 0.008 * k, z + 0.002, 0.0028 + 0.0008 * k)
        z -= 0.026 + 0.012 * k
    # ribcage: 10 pairs curving out and down, getting longer then shorter
    for k in range(10):
        zs = 1.190 - k * 0.030
        spread = sin(pi * (k + 1.8) / 12.5)
        Wk, Dk = 0.060 + 0.120 * spread, 0.045 + 0.060 * k / 9
        pts = [(0.020 + Wk * s ** 0.85, zs + 0.008 * sin(min(s / 0.22, 1) * pi / 2) - Dk * max(s - 0.12, 0) ** 1.4)
               for s in np.linspace(0, 1, 16)]
        poly(pts, 0.0036 - 0.0010 * k / 9)
    cap(0, 1.215, 0, 1.06, 0.0095)  # sternum
    cap(0, 1.06, 0, 1.035, 0.0055)
    poly([(0.016, 1.232), (0.06, 1.240), (0.105, 1.246), (0.15, 1.252)], 0.0068)  # collarbones
    m_bones = P.mask(bones, soft=1.4)
    inner = P.mask([(a, b, c, d, max(r - 2.2, 0.6)) for a, b, c, d, r in bones], soft=1.4)
    edge = np.clip(m_bones - inner * 0.75, 0, 1)
    # pelvis: two iliac wings (outlined, translucent), sacrum, the tops of the hip joints
    pel = np.zeros((H, W), np.float32)
    rim = []
    for sg in (1, -1):
        wing = [(sg * (0.030 + 0.092 * (0.5 + 0.5 * cos(a))), 0.735 + 0.050 * sin(a) + 0.012 * cos(a)) for a in np.linspace(-0.3, pi + 0.4, 26)]
        pel = np.maximum(pel, P.poly([px(x, z) for x, z in wing]))
        rim += poly_segs([px(x, z) for x, z in wing], 0.0032 * S)
        cx, cz = sg * 0.112, 0.655
    sac = [(-0.030, 0.775), (0.030, 0.775), (0.012, 0.700), (-0.012, 0.700)]
    pel = np.maximum(pel, P.poly([px(x, z) for x, z in sac]))
    rim += poly_segs([px(x, z) for x, z in sac + sac[:1]], 0.0026 * S)
    m_rim = P.mask(rim, soft=1.4)
    allm = np.maximum(m_bones, pel * 0.15)
    streak = np.clip(0.5 + 0.9 * (P.soften(rng.random((H, W)).astype(np.float32), 3) - 0.5) * 6, 0, 1)
    grit = np.clip(0.45 + 0.35 * rng.random((H, W)).astype(np.float32) + 0.35 * streak, 0, 1)
    P.blend(P.soften(allm, 16), (0.62, 0.70, 0.78), 0.20)                   # wide x-ray haze
    P.blend(P.soften(allm, 5), (0.75, 0.79, 0.84), 0.22)                    # soft glow around the bones
    P.blend(m_bones * grit, (0.82, 0.84, 0.86), 0.34)                       # translucent bone
    P.blend(m_rim * grit, (0.85, 0.87, 0.90), 0.45)                         # faint pelvis outline
    P.blend(edge * grit, (0.96, 0.96, 0.94), 0.88)                          # bright cortical edges
    return P.image('shirt_print')


def shirt_print_uv(pts):
    W, H, S, X0, Z0 = SHIRT_TEX
    c = sum(pts, Vector()) / len(pts)
    hd, hw, yo = shirt_dims(c.z)
    if c.y < yo - 0.03 and abs(c.x) < hw * 0.97:
        return tuple(((p.x + X0) * S / W, (p.z - Z0) * S / H) for p in pts)
    return tuple((0.002, 0.002) for _ in pts)


def leg_circ(z):
    rx, ry = leg_dims(z)
    return pi * (rx + ry)


INK = (0.15, 0.15, 0.19)
BEAD_COLS = [0xf7a8c8, 0xa8e6cf, 0xc9b6f0, 0xfbe7a1, 0xa8d8f0, 0xffc8a8, 0xfafafa, 0xff7eb6, 0x9c9ca3, 0x6a6a72, 0xb9533a]


def cursive(w, h, n_loops, seed, slant=0.25):
    """A scribbled script word, centred, w x h metres."""
    rng = np.random.default_rng(seed)
    t = np.linspace(0, 1, 40 * n_loops)
    ph = t * 2 * pi * n_loops
    amp = 0.5 + 0.5 * np.interp(t, np.linspace(0, 1, n_loops + 1), rng.random(n_loops + 1))
    a = -w / 2 + w * t + 0.22 * w / n_loops * np.sin(ph)
    b = h * 0.5 * amp * np.sin(ph + 1.2)
    a = a + slant * b
    return list(zip(a, b))


def tex_legs():
    """Both legs side by side (her left = left half). u: 0.5 front of each half, v: hip -> ankle."""
    W, H = 2048, 2048
    P = Paint(W, H, hex_srgb(SKIN))
    rng = np.random.default_rng(8)
    n = np.kron(rng.random((H // 16 + 1, W // 16 + 1)).astype(np.float32), np.ones((16, 16), np.float32))[:H, :W]
    P.a[..., :3] *= (0.96 + 0.06 * P.soften(n, 10))[..., None]
    U = P.xx / W
    Vv = P.yy / H
    zz = LEG_TOP - Vv * (LEG_TOP - LEG_BOT)
    for half in (0, 1):
        uu = (U - half * 0.5) * 2
        ok = (uu >= 0) & (uu < 1)
        knee = np.exp(-(((uu - 0.5) / 0.10) ** 2 + ((zz - 0.475) / 0.025) ** 2)) * ok
        P.blend(knee, (0.93, 0.62, 0.58), 0.30)
        inner = np.exp(-(((uu - (0.75 if half == 0 else 0.25)) / 0.12) ** 2)) * ok * ssa(0.60, 0.80, zz)
        P.blend(inner, (0.80, 0.58, 0.52), 0.25)  # shade where the thighs meet
        under = ok * np.exp(-((zz - 0.635) / 0.025) ** 2)
        P.blend(under, (0.70, 0.50, 0.45), 0.30)  # shadow of the shirt hem
    lines, fills = [], []

    def place(leg, u0, z0, pts, r=0.00075, fill=False, closed=False):
        out = []
        for a, b in pts:
            z = z0 + b
            u = (u0 - a / leg_circ(z)) % 1.0
            v = (LEG_TOP - z) / (LEG_TOP - LEG_BOT)
            out.append(((leg * 0.5 + 0.5 * u) * W, v * H))
        if closed:
            out.append(out[0])
        if fill:
            fills.append(out)
        lines.extend(poly_segs(out, r * W / 1.16))

    def mir(pts):
        return [(-a, b) for a, b in pts]

    # her LEFT thigh: a little dragon / bat creature with big scalloped wings, tail and a zigzag
    L, uL, zL = 0, 0.47, 0.598
    for sg, size in ((1, 1.0), (-1, 1.15)):
        k = size
        top = [(sg * 0.002, 0.006), (sg * 0.018 * k, 0.016 * k), (sg * 0.034 * k, 0.024 * k), (sg * 0.048 * k, 0.020 * k)]
        bot = [(sg * 0.048 * k, 0.020 * k), (sg * 0.044 * k, 0.006 * k), (sg * 0.036 * k, 0.011 * k), (sg * 0.030 * k, -0.002 * k),
               (sg * 0.022 * k, 0.006 * k), (sg * 0.015 * k, -0.006 * k), (sg * 0.004, -0.004)]
        place(L, uL, zL, top)
        place(L, uL, zL, bot)
        for fx, fz in ((0.036, 0.011), (0.022, 0.006)):
            place(L, uL, zL, [(sg * 0.004, 0.004), (sg * fx * k, fz * k + 0.012 * k)], 0.0006)
    body = [(0.002 * cos(a) - 0.002 * sin(a), 0.0005 + 0.010 * sin(a)) for a in np.linspace(0, 2 * pi, 16)]
    place(L, uL, zL, body, fill=True)
    place(L, uL, zL, [(0.0, 0.010), (0.004, 0.016), (0.0, 0.020), (-0.004, 0.016), (0.0, 0.010)], fill=True)
    place(L, uL, zL, [(-0.001, 0.019), (-0.003, 0.024)], 0.0005)
    place(L, uL, zL, [(0.001, 0.019), (0.003, 0.024)], 0.0005)
    place(L, uL, zL, [(0.0, -0.010), (-0.004, -0.020), (0.002, -0.030), (0.012, -0.032), (0.016, -0.026), (0.010, -0.022)])
    place(L, uL, zL, [(-0.020, -0.022), (-0.012, -0.030), (-0.020, -0.036), (-0.010, -0.046), (-0.016, -0.052)], 0.0006)
    # left knee, inner side: two tiny figures (a little ghost and a heart)
    place(L, 0.68, 0.505, [(0.004 * cos(a), 0.003 + 0.004 * sin(a)) for a in np.linspace(0, pi, 10)] +
          [(-0.004, -0.004), (-0.002, -0.002), (0.0, -0.004), (0.002, -0.002), (0.004, -0.004), (0.004, 0.003)])
    place(L, 0.68, 0.505, [(-0.0015, 0.004), (-0.0012, 0.0035)], 0.0007)
    place(L, 0.68, 0.505, [(0.0015, 0.004), (0.0012, 0.0035)], 0.0007)
    heart = [(0.00035 * 16 * sin(t) ** 3, 0.00035 * (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t))) for t in np.linspace(0, 2 * pi, 30)]
    place(L, 0.70, 0.475, heart)
    # her RIGHT thigh: big vampire mouth with fangs, a script word under it
    R, uR, zR = 1, 0.50, 0.570
    w = 0.043
    xs = np.linspace(-w, w, 31)
    top = [(a, 0.012 * (1 - (a / w) ** 2) ** 0.6 + 0.004 * exp(-((abs(a) - 0.012) / 0.007) ** 2) - 0.004 * exp(-(a / 0.005) ** 2)) for a in xs]
    lip_in_u = [(a, 0.003 * (1 - (a / w) ** 2) ** 0.5) for a in xs]
    lip_in_l = [(a, -0.008 * (1 - (a / w) ** 2) ** 0.6) for a in xs]
    bot = [(a, -0.020 * (1 - (a / w) ** 2) ** 0.7) for a in xs]
    place(R, uR, zR, top + bot[::-1], fill=True)          # lips (shaded)
    for c in (top, lip_in_u, lip_in_l, bot):
        place(R, uR, zR, c)
    place(R, uR, zR, lip_in_u + lip_in_l[::-1])
    for sg in (1, -1):
        place(R, uR, zR, [(sg * 0.012, 0.0028), (sg * 0.0145, -0.0075), (sg * 0.019, 0.0024)])  # fangs
    for a in np.linspace(-0.026, 0.026, 7):
        place(R, uR, zR, [(a, 0.0026 * (1 - (a / w) ** 2) ** 0.5), (a, -0.002)], 0.0005)  # teeth
    place(R, uR, zR - 0.004, cursive(0.010, 0.004, 3, 5), 0.0005)  # tiny word inside the mouth
    place(R, uR, 0.522, cursive(0.074, 0.011, 9, 2), 0.0008)
    # right shin below the knee: a moth with eared head; three dots beside it
    M, zM = 0.50, 0.385
    for sg in (1, -1):
        wing = [(sg * 0.003, 0.006), (sg * 0.016, 0.016), (sg * 0.024, 0.010), (sg * 0.020, 0.000), (sg * 0.004, -0.002)]
        low = [(sg * 0.004, -0.002), (sg * 0.016, -0.006), (sg * 0.017, -0.014), (sg * 0.009, -0.016), (sg * 0.002, -0.010)]
        place(R, M, zM, wing, closed=True)
        place(R, M, zM, low, closed=True)
        place(R, M, zM, [(sg * 0.006, 0.004), (sg * 0.014, 0.010)], 0.0005)
        place(R, M, zM, [(sg * 0.0012, 0.010), (sg * 0.0035, 0.016), (sg * 0.004, 0.009)], 0.0006)  # ears
    place(R, M, zM, [(0.003 * cos(a), 0.002 + 0.009 * sin(a)) for a in np.linspace(0, 2 * pi, 14)], fill=True)
    for a, b in ((0.030, 0.012), (0.036, 0.004), (0.033, -0.004)):
        place(R, M, zM, [(a, b), (a + 0.0004, b)], 0.0010)
    # right thigh, outer top: a little teddy
    T, zT = 0.66, 0.665
    place(R, T, zT, [(0.006 * cos(a), 0.006 * sin(a)) for a in np.linspace(0, 2 * pi, 16)])
    place(R, T, zT, [(0.008 * cos(a), -0.012 + 0.008 * sin(a)) for a in np.linspace(0, 2 * pi, 18)])
    for sg in (1, -1):
        place(R, T, zT, [(sg * 0.005 + 0.002 * cos(a), 0.006 + 0.002 * sin(a)) for a in np.linspace(0, 2 * pi, 10)])
    for m_pts in fills:
        P.blend(P.poly(m_pts), INK, 0.35)
    P.blend(P.mask(lines, soft=1.0), INK, 0.80)
    return P.image('legs_skin')


ARM_PROF = [(0.015, 0.042, 0.040), (0.04, 0.048, 0.046), (0.08, 0.047, 0.045), (0.17, 0.042, 0.041),
            (0.255, 0.036, 0.035), (0.285, 0.037, 0.035), (0.33, 0.040, 0.038), (0.42, 0.033, 0.031),
            (0.49, 0.028, 0.023), (0.505, 0.027, 0.021), (0.52, 0.027, 0.019)]
ARM_L0, ARM_L1 = 0.015, 0.52


def arm_circ(l):
    t = np.array(ARM_PROF)
    return pi * (float(np.interp(l, t[:, 0], t[:, 1])) + float(np.interp(l, t[:, 0], t[:, 2])))


def tex_arms():
    """Both arms (her left = left half); u around (0 / 1 = front), v: shoulder (top) -> wrist."""
    W, H = 1024, 1024
    P = Paint(W, H, hex_srgb(SKIN))
    Vv = P.yy / H
    ll = ARM_L0 + (1 - Vv) * (ARM_L1 - ARM_L0)
    P.blend(np.exp(-((ll - 0.285) / 0.02) ** 2), (0.90, 0.62, 0.58), 0.18)  # elbows
    lines, fills = [], []

    def place(sfx, u0, l0, pts, r=0.0006, fill=False):
        half = 0 if sfx == '_L' else 1
        out = []
        for a, b in pts:
            l = l0 - b
            u = (u0 + a / arm_circ(l)) % 1.0
            out.append(((half * 0.5 + 0.5 * u) * W, (1 - (l - ARM_L0) / (ARM_L1 - ARM_L0)) * H))
        if fill:
            fills.append(out)
        lines.extend(poly_segs(out, r * W / 0.5))

    # her left forearm, inner side (u 0.25): a sun with a face near the elbow, a script line, wrist flash
    place('_L', 0.25, 0.325, [(0.009 * cos(a), 0.009 * sin(a)) for a in np.linspace(0, 2 * pi, 22)])
    for a in np.linspace(0, 2 * pi, 12, endpoint=False):
        place('_L', 0.25, 0.325, [(0.011 * cos(a), 0.011 * sin(a)), (0.016 * cos(a + 0.13), 0.016 * sin(a + 0.13)),
                                  (0.011 * cos(a + 0.26), 0.011 * sin(a + 0.26))])
    for sg in (1, -1):
        place('_L', 0.25, 0.325, [(sg * 0.003, 0.002), (sg * 0.003, 0.0025)], 0.0009)
    place('_L', 0.25, 0.325, [(0.004 * cos(a), -0.002 + 0.003 * sin(a)) for a in np.linspace(pi + 0.3, 2 * pi - 0.3, 8)])
    script = [(b, a) for a, b in cursive(0.060, 0.006, 8, 9)]
    place('_L', 0.25, 0.405, script, 0.0005)
    place('_L', 0.75, 0.488, [(-0.004, 0.0), (0.004, 0.0)], 0.0006)
    place('_L', 0.75, 0.488, [(0.0, -0.004), (0.0, 0.004)], 0.0006)
    place('_L', 0.70, 0.470, [(0.0, -0.003), (0.003, 0.0), (0.0, 0.003), (-0.003, 0.0), (0.0, -0.003)], 0.0005)
    # her left upper arm, inner: a few words
    place('_L', 0.30, 0.180, [(b, a) for a, b in cursive(0.040, 0.005, 6, 4)], 0.0005)
    # her right inner wrist: a small heart
    heart = [(0.00028 * 16 * sin(t) ** 3, -0.00028 * (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t))) for t in np.linspace(0, 2 * pi, 30)]
    place('_R', 0.75, 0.455, heart)
    for f in fills:
        P.blend(P.poly(f), INK, 0.35)
    P.blend(P.mask(lines, soft=1.0), INK, 0.80)
    return P.image('arms_skin')


FACE_W, FACE_H = 1024, 1664  # face atlas covers x [-0.08, 0.08], z [1.29, 1.55] (square pixels)


def tex_face():
    """The whole face is painted: skin shading, blush, fox-eye liner, lashes, brows, mole, nose, lips."""
    W, H = FACE_W, FACE_H
    P = Paint(W, H, hex_srgb(SKIN))
    X = P.xx / W * 0.16 - 0.08
    Z = P.yy / H * 0.26 + 1.29
    k = W / 0.16
    AX = np.abs(X)

    def px(x, z):
        return ((x + 0.08) / 0.16 * W, (z - 1.29) / 0.26 * H)

    def g(cx, cz, sx, sz):
        return np.exp(-(((X - cx) / sx) ** 2 + ((Z - cz) / sz) ** 2))

    def aa(d, w=1.0):  # signed distance (metres, + inside) -> anti-aliased mask
        return np.clip(d * k / w + 0.5, 0, 1)

    rng = np.random.default_rng(21)
    n = np.kron(rng.random((H // 4 + 1, W // 4 + 1)).astype(np.float32), np.ones((4, 4), np.float32))[:H, :W]
    P.a[..., :3] *= (0.975 + 0.05 * P.soften(n, 2))[..., None]
    # ---- skin shading (baked light from the front-top)
    P.blend(g(0, 1.47, 0.05, 0.03), (0.96, 0.82, 0.72), 0.25)
    P.blend(np.clip((AX - 0.050) / 0.025, 0, 1), (0.74, 0.52, 0.45), 0.40)
    for s in (1, -1):
        P.blend(g(s * 0.041, 1.397, 0.0145, 0.0105), (0.93, 0.55, 0.54), 0.34)   # blush
        P.blend(g(s * 0.033, 1.4380, 0.016, 0.0040), (0.80, 0.58, 0.52), 0.16)   # under the brow bone
        P.blend(g(s * 0.034, 1.4195, 0.012, 0.0032), (0.80, 0.56, 0.52), 0.18)   # under the eyes
        P.blend(g(s * 0.0085, 1.403, 0.0028, 0.013), (0.74, 0.51, 0.45), 0.22)   # nose sides
    P.blend(g(0, 1.392, 0.006, 0.006), (0.93, 0.58, 0.56), 0.25)                 # pink nose tip
    P.blend(g(0, 1.410, 0.0018, 0.016), (1.0, 0.92, 0.86), 0.22)                 # bridge highlight
    P.blend(g(-0.001, 1.3905, 0.0028, 0.0024), (1.0, 0.95, 0.92), 0.38)         # tip highlight
    P.blend(g(0, 1.3793, 0.0065, 0.0016), (0.62, 0.40, 0.36), 0.32)             # under the nose
    P.blend(g(0, MOUTH_Z - 0.0108, 0.010, 0.0025), (0.70, 0.47, 0.42), 0.26)    # under the lip
    P.blend(g(0, CHIN_Z + 0.004, 0.008, 0.005), (0.98, 0.85, 0.77), 0.22)       # chin highlight
    P.blend(np.clip((1.336 - Z) / 0.012, 0, 1) * np.clip((AX - 0.018) / 0.03, 0, 1), (0.68, 0.47, 0.42), 0.32)
    # shadow of the fringe on the forehead, darker skin between the fringe pieces
    P.blend(np.exp(-((Z - (FRINGE_Z - 0.0030)) / 0.0040) ** 2) * (AX < 0.060), (0.62, 0.44, 0.38), 0.30)
    P.blend(np.clip((Z - FRINGE_Z) / 0.008, 0, 1), (0.60, 0.43, 0.38), 0.40)
    # nostrils
    for s in (1, -1):
        dx, dz = X - s * 0.0061, Z - 1.3818
        a = s * 0.35
        u, v = dx * cos(a) + dz * sin(a), -dx * sin(a) + dz * cos(a)
        m = np.clip((1 - (u / 0.0020) ** 2 - (v / 0.0009) ** 2) * 4, 0, 1)
        P.blend(P.soften(m, 2), (0.50, 0.30, 0.27), 0.55)
    # ---- eyes
    for s in (1, -1):
        xl = s * X
        t, up, lo = eye_lids(xl)
        inx = (xl > EYE_IN[0]) & (xl < EYE_OUT[0])
        crease = up + 0.0042 + 0.0010 * np.sin(pi * t)
        zone = ssa(0.0150, 0.0185, xl) * ssa(0.0560, 0.0500, xl)
        lid = np.clip((Z - up) * k / 2, 0, 1) * np.clip((crease + 0.0012 - Z) * k / 6, 0, 1) * zone
        P.blend(lid * (0.45 + 0.55 * t), (0.60, 0.40, 0.36), 0.42)                          # eyeshadow
        P.blend(np.exp(-((Z - crease) / 0.0009) ** 2) * zone, (0.48, 0.31, 0.28), 0.38)       # crease
        P.blend(g(s * 0.0465, 1.4318, 0.0060, 0.0038), (0.42, 0.27, 0.25), 0.28)               # outer V
        P.blend(g(s * 0.0190, 1.4262, 0.0020, 0.0020), (1.0, 0.92, 0.86), 0.25)                # inner-corner light
        # the opening: sclera, iris, pupil, lid shadow, catch-lights
        open_m = aa(up - Z, 0.9) * aa(Z - lo, 0.9) * inx
        E = np.empty((H, W, 3), np.float32)
        E[:] = (0.93, 0.89, 0.86)
        E = mix(E, (0.80, 0.70, 0.68), (np.abs(t - 0.5) * 2) ** 2 * 0.7)
        ix, iz = s * IRIS_C[0], IRIS_C[1]
        d = np.hypot(X - ix, Z - iz)
        ang = np.arctan2(Z - iz, X - ix)
        r = d / IRIS_R
        streak = np.interp(ang, np.linspace(-pi, pi, 64), 0.75 + 0.5 * rng.random(64))
        col = np.empty((H, W, 3), np.float32)
        col[:] = hex_srgb(IRIS)
        col *= (0.80 + 0.30 * streak * np.sin(ang * 29) ** 2)[..., None]
        col = mix(col, (0.47, 0.31, 0.19), np.exp(-((r - 0.55) / 0.18) ** 2) * 0.55)
        col = mix(col, (0.52, 0.36, 0.22), np.clip((iz - Z) / IRIS_R, 0, 1) * 0.35)
        col = mix(col, (0.06, 0.04, 0.035), np.clip((r - 0.78) / 0.22, 0, 1))
        E = mix(E, col, aa(IRIS_R - d, 1.0))
        E = mix(E, (0.02, 0.015, 0.015), aa(0.0021 - d, 0.8))
        E = mix(E, (0.16, 0.10, 0.09), np.exp(-(up - Z) / 0.0016) * 0.60)
        E = mix(E, (0.84, 0.50, 0.48), g(s * 0.0183, 1.4247, 0.0014, 0.0010) * 0.7)
        E = mix(E, (1, 1, 1), aa(0.00095 - np.hypot(X - (ix - 0.0017), Z - (iz + 0.0015)), 0.7) * 0.95)
        E = mix(E, (1, 1, 1), aa(0.00045 - np.hypot(X - (ix + 0.0016), Z - (iz - 0.0018)), 0.7) * 0.6)
        P.blend(open_m, E)
        # upper liner: thin at the inner corner, thicker outwards, then the sharp wing
        ts = np.linspace(0.03, 1.0, 44)
        xs = EYE_IN[0] + ts * (EYE_OUT[0] - EYE_IN[0])
        _t, ups, los = eye_lids(xs)
        rr = 0.00050 + 0.00120 * ts ** 1.3
        liner = poly_segs([px(s * x, z + 0.00025 + r * 0.55) for x, z, r in zip(xs, ups, rr)], list(rr * k))
        tip = (0.0618, 1.4362)
        top = [(x, z + 0.0002 + 2 * r) for x, z, r in zip(xs[ts >= 0.60], ups[ts >= 0.60], rr[ts >= 0.60])]
        lower = [(lerp(EYE_OUT[0], tip[0], q), lerp(EYE_OUT[1] - 0.0002, tip[1], q) - 0.0007 * sin(pi * q)) for q in np.linspace(0, 1, 10)]
        wing = top + [tip] + lower[::-1][1:] + [(x, z) for x, z in zip(xs[ts >= 0.60][::-1], ups[ts >= 0.60][::-1])]
        wing_m = P.poly([px(s * x, z) for x, z in wing])
        # lashes on the outer two thirds, flicking up and out
        lash = []
        for q in np.linspace(0.40, 0.99, 11):
            x0 = EYE_IN[0] + q * (EYE_OUT[0] - EYE_IN[0])
            _q, u0, _l = eye_lids(np.array([x0]))
            z0 = float(u0[0]) + 0.0002 + 1.6 * (0.00050 + 0.00120 * q ** 1.3)
            ang_l = radians(lerp(30, 72, q))
            L = lerp(0.0010, 0.0021, q)
            p0 = (x0, z0)
            p1 = (x0 + sin(ang_l) * L * 0.5, z0 + cos(ang_l) * L * 0.55)
            p2 = (x0 + sin(ang_l + 0.35) * L, z0 + cos(ang_l + 0.35) * L * 0.9)
            lash += poly_segs([px(s * a, b) for a, b in (p0, p1, p2)], [0.00024 * k, 0.00016 * k, 0.00006 * k])
        P.blend(np.maximum(np.maximum(P.mask(liner, 1.0), wing_m), P.mask(lash, 0.9)), (0.015, 0.012, 0.015), 1.0)
        # lower lash line: soft and smudged, outer two thirds
        lowl = poly_segs([px(s * x, z - 0.00030) for x, z, q in zip(xs, los, ts) if q > 0.30],
                         [0.00042 * (0.5 + 0.5 * q) * k for q in ts if q > 0.30])
        P.blend(P.soften(P.mask(lowl, 1.5), 2), (0.10, 0.07, 0.07), 0.82)
        P.blend(g(s * 0.044, 1.4246, 0.0045, 0.0011), (0.35, 0.24, 0.22), 0.22)
        # brows: a soft fill plus drawn hairs, high defined arch
        b = (xl - BROW_X[0]) / (BROW_X[1] - BROW_X[0])
        zc, hh = brow_line(np.clip(b, 0, 1))
        bm = aa(hh - np.abs(Z - zc), 0.8) * np.clip(b * 10, 0, 1) ** 1.5 * (b <= 1.0)
        P.blend(bm, (0.20, 0.14, 0.12), 0.62)
        hairs = []
        for _ in range(230):
            bb = rng.uniform(0.0, 1.0)
            zc1, h1 = brow_line(bb)
            x0 = BROW_X[0] + bb * (BROW_X[1] - BROW_X[0])
            z0 = float(zc1) + rng.uniform(-0.9, 0.7) * float(h1)
            ang_h = radians(72 if bb < 0.13 else (32 if bb < 0.62 else -22)) + rng.normal(0, 0.12)
            L = rng.uniform(0.0022, 0.0034) * (0.6 if bb > 0.85 else 1.0)
            hairs += poly_segs([px(s * x0, z0), px(s * (x0 + cos(ang_h) * L), z0 + sin(ang_h) * L)], [0.00017 * k, 0.00007 * k])
        hm = P.mask(hairs, 0.8) * np.clip(P.soften(bm, 3) * 1.6, 0, 1)
        P.blend(hm, (0.08, 0.055, 0.05), 0.85)
    # beauty mark above her left eye
    P.blend(aa(0.00075 - np.hypot(X - 0.0245, Z - 1.4386), 0.8), (0.33, 0.21, 0.18), 0.85)
    # ---- lips: coral red, full lower lip, defined cupid's bow
    w = 0.0158
    xn = X / w
    inl = np.abs(xn) < 1
    q = np.clip(1 - xn ** 2, 0, 1)
    mid = MOUTH_Z + 0.0003 * q
    top = MOUTH_Z + 0.0004 + 0.0062 * q ** 0.65 + 0.0009 * np.exp(-((AX - 0.0048) / 0.0030) ** 2) - 0.0011 * np.exp(-(X / 0.0020) ** 2)
    bot = MOUTH_Z - 0.0002 - 0.0086 * q ** 0.55
    upm = aa(top - Z, 0.8) * aa(Z - mid, 0.6) * inl
    lom = aa(mid - Z, 0.6) * aa(Z - bot, 0.8) * inl
    Lc = np.empty((H, W, 3), np.float32)
    Lc[:] = (0.80, 0.25, 0.21)
    Lc = mix(Lc, (0.69, 0.18, 0.16), (Z > mid).astype(np.float32))
    Lc = mix(Lc, (0.90, 0.38, 0.32), g(0, MOUTH_Z - 0.0040, 0.008, 0.0025) * 0.6)
    Lc = mix(Lc, (0.55, 0.13, 0.12), np.exp(-((top - Z) / 0.0004) ** 2) * 0.4 + np.exp(-((Z - bot) / 0.0004) ** 2) * 0.35)
    for s in (1, -1):
        Lc = mix(Lc, (1.0, 0.80, 0.74), g(s * 0.0045, MOUTH_Z - 0.0036, 0.0022, 0.0009) * 0.45)
        Lc = mix(Lc, (1.0, 0.75, 0.70), g(s * 0.0042, MOUTH_Z + 0.0040, 0.0020, 0.0006) * 0.25)
    P.blend(np.maximum(upm, lom), Lc, 0.96)
    P.blend(np.exp(-((Z - mid) / 0.00030) ** 2) * inl * np.clip(q * 4, 0, 1), (0.42, 0.09, 0.09), 0.55)
    for s in (1, -1):
        P.blend(g(s * w, MOUTH_Z, 0.0014, 0.0010), (0.45, 0.25, 0.22), 0.35)
    return P.image('face_skin')


def tex_hair():
    """Strand atlas with alpha. Left half: long hair (ragged tips), right half: the micro fringe
    (blunt, piecey ends with a few gaps). v = 1 at the roots, 0 at the tips."""
    W = H = 1024
    P = Paint(W, H, (0.030, 0.027, 0.035))
    rng = np.random.default_rng(13)
    V_ = P.yy / H
    alpha = np.ones((H, W), np.float32)
    col = np.zeros((H, W, 3), np.float32)
    for x0, x1, long_hair in ((0, 512, True), (512, 1024, False)):
        x = x0
        while x < x1:
            cw = int(rng.integers(7, 20) if long_hair else rng.integers(12, 30))
            xb = min(x + cw, x1)
            shade = rng.uniform(0.80, 1.25)
            if long_hair:
                end = rng.uniform(0.01, 0.06)
                gap_top = rng.uniform(0.08, 0.30) if rng.random() < 0.45 else 0
                sheen_c = 0.74 + rng.uniform(-0.06, 0.06)
            else:
                end = 0.200 + rng.uniform(-0.012, 0.012) + (rng.uniform(-0.03, 0.03) if rng.random() < 0.2 else 0)
                gap_top = rng.uniform(0.30, 0.40) if rng.random() < 0.12 else 0
                sheen_c = 0.55 + rng.uniform(-0.03, 0.03)
            for c in range(x, xb):
                f = abs((c - x + 0.5) / max(xb - x, 1) * 2 - 1)       # 0 centre .. 1 edge of the clump
                strand = rng.random()
                e = end + (0.010 * f ** 2 if not long_hair else 0.03 * f ** 1.5 + 0.02 * rng.random() * (strand > 0.6))
                a = np.clip((V_[:, c] - e) * H / 2.5, 0, 1)
                if gap_top and c - x < (1 if long_hair else 2):
                    a = a * (V_[:, c] > gap_top)
                alpha[:, c] = a
                base = np.array((0.030, 0.027, 0.035)) * shade * (0.75 + 0.5 * strand)
                hi = np.array((0.11, 0.11, 0.14)) * strand ** 2
                sheen = (0.55 * np.exp(-((V_[:, c] - sheen_c) / 0.07) ** 2) + 0.25 * np.exp(-((V_[:, c] - 0.42) / 0.10) ** 2)) * (0.3 + 0.7 * strand) ** 2
                col[:, c] = base + hi * 0.7 + np.outer(sheen, (0.20, 0.22, 0.28)) * (0.6 if long_hair else 0.45)
            x = xb
    col *= (0.85 + 0.15 * (1 - np.abs(np.sin(P.xx / W * pi * 90))))[..., None]  # fine strand lines
    P.a[..., :3] = col
    P.a[..., 3] = alpha
    return P.image('hair_strands', alpha=True)


def tex_palette(cols):
    P = Paint(len(cols), 1, (1, 1, 1))
    for i, c in enumerate(cols):
        P.a[0, i, :3] = hex_srgb(c)
    img = P.image('bead_palette')
    img.alpha_mode = 'NONE'
    return img


# ============================================================================================ parts
PARTS = []  # (object, weight spec)
EYE_CENTERS = {}


def part(ob, spec):
    PARTS.append((ob, spec))
    return ob


def build_head(M):
    """Head with the vertex density where it matters (face) and little elsewhere (under the hair)."""
    nlon, nlat = 80, 60
    rings, vuv = [], []
    for j in range(nlat):
        q = -1 + 2 * j / (nlat - 1)
        la = radians(88 * math.copysign(abs(q) ** 1.25, q))
        r = []
        for i in range(nlon):
            q2 = -1 + 2 * i / nlon
            th = pi * math.copysign(abs(q2) ** 1.6, q2)
            u = V(sin(th) * cos(la), -cos(th) * cos(la), sin(la))
            p = head_base(u)
            p.y += face_disp(p.x, p.z) * sstep(0.15, 0.55, -u.y)
            r.append(p)
            vuv.append(face_uv_of(p) if u.y < 0.35 else (0.5, 0.015))
        rings.append(r)
    head = build_mesh('head', rings, True, True, True, vuv=vuv, mat=M['face'])
    part(head, ('rigid', 'head'))
    me = head.data
    bvh = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [list(p.vertices) for p in me.polygons])

    def hit(x, z):
        # straight from the front; near the silhouette fall back to rays aimed at the head's axis
        loc, nor, _i, _d = bvh.ray_cast(V(x, -1.0, z), V(0, 1, 0))
        if loc is None:
            # from inside the head outwards, at the azimuth this x would have on a ~7.5 cm skull
            a = asin(min(abs(x) / 0.075, 1.0))
            d = V(copysign(sin(a), x), -cos(a), 0)
            loc, nor, _i, _d = bvh.ray_cast(V(0, HC.y, z), d)
            if nor is not None and nor.dot(d) < 0:
                nor = -nor
        return loc, nor

    return hit


def hp(th, el, off):
    """Point on the (undisplaced) skull: azimuth th (0 front, 90 her left, 180 back), elevation el
    in degrees, pushed out by off."""
    th, el = radians(th), radians(el)
    p = head_base(V(sin(th) * cos(el), -cos(th) * cos(el), sin(el)))
    return p + (p - HC).normalized() * off


def hair_clear(p, front, off):
    """Keep hair outside the skull and outside the shirt (in front of it or behind it)."""
    if p.z > 1.30:
        d = p - HC
        u = V(d.x / 0.074, d.y / (0.099 if d.y > 0 else 0.089), d.z / (0.116 if d.z > 0 else 0.107))
        if u.length > 1e-6:
            rs = (head_base(u.normalized()) - HC).length
            if d.length < rs + off:
                p = HC + d.normalized() * (rs + off)
    if p.z < 1.285:
        hd, hw, yo = shirt_dims(p.z)
        if abs(p.x) < hw:
            if front:
                p.y = min(p.y, shirt_y(p.x, p.z, True) - off)
            else:
                p.y = max(p.y, shirt_y(p.x, p.z, False) + off)
    return p


def hair_sheet(M, name, keys, ncol, nrow, u_rng, chain, front, inner=False):
    """A card of hair between key curves (root -> tip); strands run along the rows' v."""
    curves = [catmull([Vector(p) for p in key], nrow) for key in keys]
    rows, vuv = [], []
    for j in range(nrow):
        row = []
        for c in range(ncol):
            f = c / (ncol - 1) * (len(keys) - 1)
            i = min(int(f), len(keys) - 2)
            t = f - i
            p = curves[i][j].lerp(curves[i + 1][j], t)
            if inner:
                d = V(p.x, p.y - 0.01, 0)
                if d.length > 1e-6:
                    p = p - d.normalized() * 0.006
            p = hair_clear(p, front, 0.006 if inner else 0.011)
            row.append(p)
            vuv.append((lerp(u_rng[0], u_rng[1], c / (ncol - 1)), 1 - j / (nrow - 1)))
        rows.append(row)
    ob = build_mesh(name, rows, False, vuv=vuv, mat=M['hair'])
    orient_out(ob, V(0, 0.01, 1.25))
    part(ob, ('zchain', chain))
    return ob


def build_hair(M, hit):
    mat = M['hair']

    def phimin(th):
        return -45 + 90 * ((1 + cos(th)) / 2)

    # scalp cap (strands radiate from the crown; the centre part is a soft dent)
    rings, vuv = [], []
    for r in np.linspace(0, 1, 26):
        row = []
        for i in range(64):
            th = pi + 2 * pi * i / 64  # seam at the back, under the back sheet
            ph = radians(lerp(phimin(th), 90.0, r ** 0.85))
            u = V(sin(th) * cos(ph), -cos(th) * cos(ph), sin(ph))
            p = head_base(u)
            nrm = p - HC
            nrm.z *= 0.8
            nrm.normalize()
            off = 0.011 + 0.006 * sstep(0, 1.2, ph) + 0.003 * abs(sin(th)) * (1 - sstep(0, 1, ph))
            off -= 0.0000 * exp(-(wrapa(th) / 0.07) ** 2) * sstep(1.15, 1.35, ph) * sstep(1.54, 1.42, ph)
            row.append(p + nrm * off)
            vuv.append((0.01 + 0.48 * i / 64, 0.86 + 0.13 * r))
        rings.append(row)
    cap = build_mesh("hair_cap", rings, True, False, False, vuv=vuv, mat=mat)
    solidify(cap, 0.004)
    part(cap, ('rigid', 'head'))

    # micro fringe: a card over the forehead, ends painted blunt and piecey around FRINGE_Z
    rows, vuv = [], []
    nx = 40
    for r in np.linspace(0, 1, 12):
        row = []
        for i in range(nx):
            x = -0.055 + 0.110 * i / (nx - 1)
            zb = 1.461 - 0.005 * sstep(0.02, 0.055, abs(x)) + 0.0045 * exp(-(x / 0.007) ** 2)  # arched, split in the middle
            z = lerp(zb, 1.527 - 0.020 * sstep(0.025, 0.055, abs(x)), r)
            loc, nor = hit(x, z)
            off = 0.0045 + 0.0115 * sin(pi * 0.78 * r) + 0.0040 * sstep(0.045, 0.060, abs(x)) * (1 - r) ** 2
            row.append(loc + nor * off)
            vuv.append((0.505 + 0.49 * i / (nx - 1), 0.222 + 0.778 * r))
        rows.append(row)
    fr = build_mesh('fringe', rows, False, vuv=vuv, mat=mat)
    orient_out(fr, HC)
    part(fr, ('rigid', 'head'))

    sf = lambda x, z: shirt_y(x, z, True)
    sb = lambda x, z: shirt_y(x, z, False)
    BACK = [('hair_2', 1.08), ('hair_1', 1.30), ('head', 1.42)]
    FRONT = [('chest', 1.17), ('head', 1.38)]

    # back: one wide sheet from behind one ear to behind the other, down to mid back
    def back_key(th):
        xl = 0.175 * sin(radians(th))
        top = [hp(th, 62, 0.008), hp(th, 35, 0.015), hp(th, 5, 0.019), hp(th, -25, 0.020)]
        x4 = top[-1].x
        low = []
        for z, f in ((1.30, 0.25), (1.22, 0.6), (1.14, 0.85), (1.07, 1.0), (1.00, 1.0), (0.94, 1.0), (0.90, 1.0)):
            x = lerp(x4, xl, f)
            low.append(V(x, max(sb(x, z) if abs(x) < shirt_dims(z)[1] else 0.0, 0.085 if z > 1.26 else 0) + 0.014, z))
        return top + low

    keys = [back_key(th) for th in (100, 125, 150, 180, 210, 235, 260)]
    hair_sheet(M, 'hair_back', keys, 44, 38, (0.005, 0.495), BACK, False)
    hair_sheet(M, "hair_back", keys,
               44, 38, (0.495, 0.005), BACK, False, inner=True)

    # front: on each side a sheet from the temple / over the ear, falling in front of the shoulder
    for s in (1, -1):
        F0 = [hp(s * 50, 38, 0.0115), hp(s * 72, 8, 0.017), V(s * 0.085, -0.032, 1.38), V(s * 0.086, -0.030, 1.33),
              V(s * 0.095, -0.052, 1.275), V(s * 0.094, sf(0.094, 1.20) - 0.012, 1.20), V(s * 0.094, sf(0.094, 1.12) - 0.013, 1.12),
              V(s * 0.094, sf(0.094, 1.03) - 0.014, 1.03), V(s * 0.093, sf(0.093, 0.96) - 0.015, 0.96), V(s * 0.092, sf(0.092, 0.91) - 0.016, 0.91)]
        F1 = [hp(s * 85, 40, 0.0115), hp(s * 90, 5, 0.017), V(s * 0.090, -0.005, 1.37), V(s * 0.098, -0.012, 1.32),
              V(s * 0.118, -0.055, 1.27), V(s * 0.136, sf(0.136, 1.19) - 0.012, 1.19), V(s * 0.138, sf(0.138, 1.11) - 0.013, 1.11),
              V(s * 0.140, sf(0.140, 1.03) - 0.014, 1.03), V(s * 0.141, sf(0.141, 0.97) - 0.015, 0.97), V(s * 0.141, sf(0.141, 0.925) - 0.016, 0.925)]
        F2 = [hp(s * 105, 45, 0.010), hp(s * 105, 5, 0.016), V(s * 0.094, 0.025, 1.36), V(s * 0.108, 0.020, 1.31),
              V(s * 0.140, -0.040, 1.265), V(s * 0.162, sf(0.162, 1.19) - 0.012, 1.19), V(s * 0.170, sf(0.170, 1.11) - 0.013, 1.11),
              V(s * 0.176, sf(0.176, 1.04) - 0.014, 1.04), V(s * 0.178, sf(0.178, 0.99) - 0.015, 0.99), V(s * 0.178, sf(0.178, 0.945) - 0.016, 0.945)]
        keys = [F0, F1, F2] if s > 0 else [F2, F1, F0]
        hair_sheet(M, 'hair_front', keys, 18, 38, (0.02, 0.34) if s > 0 else (0.16, 0.48), FRONT, True)
        hair_sheet(M, 'hair_front', keys, 18, 38, (0.30, 0.48) if s > 0 else (0.02, 0.20), FRONT, True, inner=True)


def build_body(M):
    skin = M['skin']
    # torso (mostly under the shirt; the neckline shows its top)
    T = [(0.73, 0.08, 0.11, 0.0), (0.82, 0.105, 0.165, 0.0), (0.92, 0.102, 0.160, 0.0), (0.98, 0.095, 0.135, 0.0),
         (1.05, 0.11, 0.145, -0.008), (1.10, 0.12, 0.155, -0.012), (1.16, 0.105, 0.16, -0.006),
         (1.22, 0.085, 0.165, 0.0), (1.265, 0.062, 0.10, 0.006), (1.292, 0.045, 0.05, 0.01)]
    st = [(V(0, yo, z), hd, hw) for z, hd, hw, yo in T]
    ob = tube('torso', st, ref=V(0, -1, 0), n=28, mat=skin)
    part(ob, ('near', ['hips', 'spine', 'chest', 'neck', 'thigh_L', 'thigh_R', 'shoulder_L', 'shoulder_R'],
              {'thigh_L': 0.5, 'thigh_R': 0.5, 'shoulder_L': 0.6, 'shoulder_R': 0.6}))
    # neck
    st = [(V(0, 0.012, z), lerp(0.041, 0.039, (z - 1.21) / 0.19), lerp(0.044, 0.041, (z - 1.21) / 0.19))
          for z in np.linspace(1.21, 1.40, 10)]
    ob = tube('neck', st, ref=V(0, -1, 0), n=24, mat=skin)
    part(ob, ('near', ['chest', 'neck', 'head'], {'head': 0.6}))
    # legs
    for s, sfx in ((1, '_L'), (-1, '_R')):
        zs = np.linspace(LEG_TOP, LEG_BOT, 42)
        st = []
        for z in zs:
            rx, ry = leg_dims(z)
            st.append((leg_center(s, z), rx, ry))
        rings = tube_rings(st, V(0, -1, 0), 28)
        lo = 0.0 if s > 0 else 0.5
        ob = build_mesh('leg', rings, True, True, True,
                        face_uv=None, mat=M['legs'])
        # leg UVs: u around (front = 0) into this leg's half of the atlas, v = hip -> ankle
        uvl = ob.data.uv_layers.active.data
        n = 28
        for poly in ob.data.polygons:
            for li in poly.loop_indices:
                vi = ob.data.loops[li].vertex_index
                if vi >= len(zs) * n:
                    uvl[li].uv = (lo + 0.25, 0.0)
                    continue
                j, i = divmod(vi, n)
                uvl[li].uv = (lo + 0.5 * ((i / n + 0.5) % 1.0), (LEG_TOP - zs[j]) / (LEG_TOP - LEG_BOT))
        # fix the seam column (u wraps from (n-1)/n to 1)
        for poly in ob.data.polygons:
            idx = list(poly.loop_indices)
            us = [uvl[li].uv[0] for li in idx]
            if max(us) - min(us) > 0.25:
                for li in idx:
                    if uvl[li].uv[0] - lo < 0.1:
                        uvl[li].uv = (uvl[li].uv[0] + 0.5, uvl[li].uv[1])
        part(ob, ('near', ['hips', 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx], {'hips': 0.5}))
        build_arm(M, s, sfx)


def build_arm(M, s, sfx):
    skin = M['skin']
    S, d = J['upper_arm' + sfx][0], ARM_DIR[sfx]
    n_palm = PALM_REST[sfx]
    t = np.array(ARM_PROF)
    st = []
    nst = 28
    for u in np.linspace(ARM_L0, ARM_L1, nst):
        st.append((S + d * u, float(np.interp(u, t[:, 0], t[:, 1])), float(np.interp(u, t[:, 0], t[:, 2]))))
    ob = tube('arm', st, ref=V(0, -1, 0), n=20, mat=M['arms'])
    # UVs into this arm's half of the tattoo atlas: u around (from the front), v shoulder (1) -> wrist (0)
    lo = 0.0 if s > 0 else 0.5
    uvl = ob.data.uv_layers.active.data
    for poly in ob.data.polygons:
        for li in poly.loop_indices:
            uu, vv = uvl[li].uv
            uvl[li].uv = (lo + 0.5 * uu, 1 - vv)
    part(ob, ('near', ['shoulder' + sfx, 'upper_arm' + sfx, 'forearm' + sfx, 'hand' + sfx], {'shoulder' + sfx: 0.4}))
    # hand: palm, four fingers, thumb (rigid on the hand bone)
    W = J['hand' + sfx][0]
    wy = V(0, 1, 0)
    palm = [(W + d * u, rw, th) for u, rw, th in ((0.0, 0.026, 0.017), (0.03, 0.033, 0.018), (0.06, 0.037, 0.016), (0.085, 0.036, 0.012))]
    ob = tube('palm', palm, ref=wy, n=18, mat=skin)
    part(ob, ('near', ['forearm' + sfx, 'hand' + sfx], {'hand' + sfx: 3.0}))
    fingers = [(-0.024, 0.064, 0.0088, -4), (-0.008, 0.072, 0.0088, 0), (0.008, 0.067, 0.0084, 4), (0.023, 0.053, 0.0078, 9)]
    for off, length, r0, spread in fingers:
        base = W + d * 0.080 + wy * off - n_palm * 0.001
        dirv = Quaternion(n_palm, radians(-spread * (1 if s > 0 else -1))) @ d
        pts, p = [base], base.copy()
        for seg, curl in ((0.45, 12), (0.30, 18), (0.25, 14)):
            axis = dirv.cross(n_palm).normalized()
            dirv = (Quaternion(axis, radians(-curl)) @ dirv).normalized()
            for kk in range(1, 4):
                pts.append(p + dirv * length * seg * kk / 3)
            p = pts[-1]
        st = [(q, lerp(r0, r0 * 0.8, i / (len(pts) - 1)), lerp(r0, r0 * 0.8, i / (len(pts) - 1)) * 0.92) for i, q in enumerate(pts)]
        ob = tube('finger', st, ref=n_palm, n=10, mat=skin)
        part(ob, ('rigid', 'hand' + sfx))
    base = W + d * 0.018 - wy * 0.022 + n_palm * 0.008
    dirv = (d * 0.55 - wy * 0.55 + n_palm * 0.45).normalized()
    pts, p = [base], base.copy()
    for seg, curl in ((0.032, 10), (0.026, 18)):
        axis = dirv.cross(n_palm).normalized()
        dirv = (Quaternion(axis, radians(-curl)) @ dirv).normalized()
        for kk in range(1, 4):
            pts.append(p + dirv * seg * kk / 3)
        p = pts[-1]
    st = [(q, lerp(0.0125, 0.0082, i / (len(pts) - 1)), lerp(0.0115, 0.0078, i / (len(pts) - 1))) for i, q in enumerate(pts)]
    ob = tube('thumb', st, ref=n_palm, n=10, mat=skin)
    part(ob, ('rigid', 'hand' + sfx))


def build_outfit(M):
    # oversized shirt (front print via planar UVs, gentle folds towards the hem)
    zs = list(np.linspace(0.642, 1.20, 22)) + [1.215, 1.23, 1.245, 1.256, 1.266, 1.274, 1.280]
    rings = []
    for z in zs:
        hd, hw, yo = shirt_dims(z)
        amp = 0.004 + 0.012 * sstep(0.95, 0.66, z)

        def folds(a, x, y, amp=amp):
            m = 1 + amp * (0.6 * sin(5 * a + 0.7) + 0.4 * sin(9 * a + 2.1)) / max(0.15, (abs(x) + abs(y)) * 5)
            return x * m, y * m

        rings.append(ring(V(0, yo, z), V(0, -1, 0), V(1, 0, 0), hd, hw, 56, SHIRT_EX, folds))
    ob = build_mesh('shirt', rings, True, face_uv=shirt_print_uv, mat=M['shirt'])
    solidify(ob, 0.0045)
    part(ob, ('near', ['hips', 'spine', 'chest', 'shoulder_L', 'shoulder_R', 'thigh_L', 'thigh_R'],
              {'thigh_L': 0.35, 'thigh_R': 0.35, 'shoulder_L': 0.7, 'shoulder_R': 0.7}, 3.0))
    # rib collar
    hd, hw, yo = shirt_dims(1.280)
    loop = ring(V(0, yo, 1.282), V(0, -1, 0), V(1, 0, 0), hd + 0.002, hw + 0.002, 40, SHIRT_EX)
    rr = []
    for i, p in enumerate(loop):
        t = (loop[(i + 1) % 40] - loop[i - 1]).normalized()
        ax = V(0, 0, 1)
        ay = t.cross(ax)
        rr.append(ring(p, ax, ay, 0.006, 0.0042, 8))
    ob = build_mesh('collar', rr, True, wrap=True, face_uv=lambda pts: tuple((0.003, 0.003) for _ in pts), mat=M['shirt'])
    part(ob, ('near', ['chest', 'neck'], {'neck': 0.3}))
    # sleeves (wide, ending just above the elbow)
    for s, sfx in ((1, '_L'), (-1, '_R')):
        S, d = J['upper_arm' + sfx][0], ARM_DIR[sfx]
        up = V(s * cos(radians(SHOULDER_ANGLE)), 0, sin(radians(SHOULDER_ANGLE)))  # perpendicular, pointing up-out
        st = [(S - up * 0.015 + d * u, rx, ry) for u, rx, ry in ((-0.01, 0.078, 0.072), (0.06, 0.078, 0.072), (0.15, 0.076, 0.070), (0.235, 0.072, 0.066))]
        ob = tube('sleeve', st, ref=V(0, -1, 0), n=30, ex=2.2, cap0=False, cap1=False,
                  face_uv=lambda pts: tuple((0.003, 0.003) for _ in pts), mat=M['shirt'])
        solidify(ob, 0.004)
        part(ob, ('near', ['chest', 'shoulder' + sfx, 'upper_arm' + sfx], {'chest': 0.4}, 3.0))
    # shorts: seat + two short legs (peek out under the shirt)
    st = [(V(0, 0.0, z), hd, hw) for z, hd, hw in ((0.745, 0.075, 0.10), (0.77, 0.108, 0.165), (0.82, 0.114, 0.172), (0.90, 0.112, 0.170), (1.0, 0.105, 0.160))]
    ob = tube('shorts', st, n=28, cap0=True, cap1=False, mat=M['shorts'])
    part(ob, ('near', ['hips', 'thigh_L', 'thigh_R']))
    for s, sfx in ((1, '_L'), (-1, '_R')):
        st = []
        for z in np.linspace(0.84, 0.628, 8):
            rx, ry = leg_dims(z)
            st.append((leg_center(s, z), rx + 0.011, ry + 0.011))
        ob = tube('shorts_leg', st, n=28, cap0=False, cap1=False, mat=M['shorts'])
        solidify(ob, 0.004)
        part(ob, ('near', ['hips', 'thigh' + sfx], {'hips': 0.6}))
        # socks
        st = []
        for z in np.linspace(0.10, 0.295, 14):
            rx, ry = leg_dims(z)
            k = 0.0045 + 0.0022 * sin((z - 0.10) * 95) * sstep(0.2, 0.28, z)
            st.append((leg_center(s, z), rx + k, ry + k))
        ob = tube('sock', st, n=26, cap0=False, cap1=False, mat=M['socks'])
        solidify(ob, 0.003)
        part(ob, ('near', ['shin' + sfx, 'foot' + sfx], {'foot' + sfx: 0.6}))
        # platform shoes: chunky sole + rounded upper
        x = s * 0.080
        sole = [(V(x, y, 0.026), 0.026, w, 4.0) for y, w in ((0.088, 0.030), (0.082, 0.043), (0.04, 0.047), (-0.04, 0.047), (-0.11, 0.052), (-0.155, 0.046), (-0.172, 0.030))]
        ob = tube('sole', sole, ref=V(0, 0, 1), n=24, mat=M['sole'])
        part(ob, ('rigid', 'foot' + sfx))
        upper = [(V(x, y, zc), h, w, 2.4) for y, zc, h, w in ((0.074, 0.085, 0.030, 0.026), (0.066, 0.088, 0.042, 0.040), (0.02, 0.082, 0.036, 0.044),
                                                                (-0.05, 0.072, 0.026, 0.045), (-0.11, 0.065, 0.017, 0.048), (-0.15, 0.060, 0.012, 0.042), (-0.162, 0.058, 0.007, 0.028))]
        ob = tube('shoe', upper, ref=V(0, 0, 1), n=26, mat=M['shoe'])
        part(ob, ('rigid', 'foot' + sfx))
    # pastel bead bracelet on her right wrist (+ a little pink flower)
    cols = BEAD_COLS
    sfx = '_R'
    W, d, n_palm = J['hand' + sfx][0], ARM_DIR[sfx], PALM_REST[sfx]
    c = W - d * 0.014
    wy = V(0, 1, 0)
    verts, faces, uvs = [], [], []

    def bead(p, r, ci):
        pal = ((ci + 0.5) / len(cols), 0.5)
        rings = [[p + V(cos(2 * pi * i / 10) * cos(la), sin(2 * pi * i / 10) * cos(la), sin(la)) * r for i in range(10)]
                 for la in np.linspace(-1.35, 1.35, 7)]
        ob = build_mesh('bead', rings, True, True, True, face_uv=lambda pts: tuple(pal for _ in pts), mat=M['beads'])
        part(ob, ('rigid', 'forearm' + sfx))

    nb = 15
    for i in range(nb):
        a = 2 * pi * i / nb
        p = c + wy * cos(a) * 0.0318 + n_palm * sin(a) * 0.0255
        bead(p, 0.0056, i % 7)
    top = c - n_palm * 0.0262  # back of the wrist
    for i in range(5):
        a = 2 * pi * i / 5
        bead(top + (wy * cos(a) + d * sin(a)) * 0.0058 - n_palm * 0.002, 0.0042, 7)
    bead(top - n_palm * 0.003, 0.003, 3)
    # her left wrist: a grey braided bracelet with a few rust-red beads (two twisted strands)
    sfx = '_L'
    W, d, n_palm = J['hand' + sfx][0], ARM_DIR[sfx], PALM_REST[sfx]
    c = W - d * 0.016
    nb = 22
    for strand in (0, 1):
        for i in range(nb):
            a = 2 * pi * (i + 0.5 * strand) / nb
            p = c + wy * cos(a) * 0.0310 + n_palm * sin(a) * 0.0250 + d * 0.0032 * sin(a * 5 + pi * strand)
            ci = 10 if (i % 7 == 3 and strand == 0) else (8 if (i + strand) % 2 else 9)
            bead(p, 0.0036, ci)
    # grey bracelet beads live in the same palette (indices 8-10)


# ============================================================================================ weights
def seg_dist(P, a, b):
    a, b = np.array(a, np.float32), np.array(b, np.float32)
    ab = b - a
    t = np.clip(((P - a) @ ab) / float(ab @ ab), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1)


def assign(ob, W, bones):
    for k, b in enumerate(bones):
        col = W[:, k]
        idx = np.nonzero(col > 0.003)[0]
        if not len(idx):
            continue
        vg = ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)
        q = np.round(col[idx], 3)
        for val in np.unique(q):
            vg.add(idx[q == val].tolist(), float(val), 'REPLACE')


def apply_weights(ob, spec):
    kind = spec[0]
    P = vco(ob)
    if kind == 'rigid':
        assign(ob, np.ones((len(P), 1), np.float32), [spec[1]])
    elif kind == 'near':
        bones = spec[1]
        mult = spec[2] if len(spec) > 2 else {}
        power = spec[3] if len(spec) > 3 else 4.0
        D = np.stack([seg_dist(P, J[b][0], J[b][1]) for b in bones], 1) + 0.006
        W = D ** -power * np.array([mult.get(b, 1.0) for b in bones], np.float32)
        if len(bones) > 3:
            thr = -np.sort(-W, 1)[:, 2:3]
            W[W < thr] = 0
        W /= W.sum(1, keepdims=True)
        assign(ob, W, bones)
    elif kind == 'zchain':
        chain = sorted(spec[1], key=lambda c: c[1])
        zs = [c[1] for c in chain]
        W = np.stack([np.interp(P[:, 2], zs, np.eye(len(chain))[k]) for k in range(len(chain))], 1)
        assign(ob, W, [c[0] for c in chain])


# ============================================================================================ rig + animation
class Pose:
    """Rotations per bone, expressed in rest-pose armature axes and composed down the chain."""

    def __init__(self):
        self.R = {b: Quaternion() for b in BONES}
        self.off = Vector()

    def rot(self, b, axis, deg):
        if axis.length > 1e-8:
            self.R[b] = Quaternion(axis.normalized(), radians(deg)) @ self.R[b]
        return self

    def dir(self, b):
        return self.R[b] @ REST[b]

    def swing(self, b, deg):  # tip forward (-Y)
        return self.rot(b, self.dir(b).cross(V(0, -1, 0)), deg)

    def spread(self, b, deg):  # tip away from the body's midline
        return self.rot(b, self.dir(b).cross(V(1 if b.endswith('_L') else -1, 0, 0)), deg)

    def twist(self, b, deg):
        return self.rot(b, self.dir(b), deg)

    def eul(self, b, x=0.0, y=0.0, z=0.0):
        self.R[b] = Euler((radians(x), radians(y), radians(z)), 'XYZ').to_quaternion() @ self.R[b]
        return self

    def plant(self, sfx, pitch=0.0):
        chain = self.R['hips'] @ self.R['thigh' + sfx] @ self.R['shin' + sfx]
        self.R['foot' + sfx] = chain.inverted() @ Euler((radians(pitch), 0, 0)).to_quaternion()


def ik_arm(P, sfx, wrist, pole, hand_dir=None, palm=None):
    sh, ua, fa, hd = 'shoulder' + sfx, 'upper_arm' + sfx, 'forearm' + sfx, 'hand' + sfx
    Rsh = P.R[sh]
    S = J[sh][0] + Rsh @ (J[sh][1] - J[sh][0])
    a, b = (J[ua][1] - J[ua][0]).length, (J[fa][1] - J[fa][0]).length
    dv = wrist - S
    dist = min(dv.length, (a + b) * 0.999)
    u = dv.normalized()
    A = acos(clamp((a * a + dist * dist - b * b) / (2 * a * dist), -1, 1))
    v = (pole - pole.dot(u) * u).normalized()
    E = S + u * (a * cos(A)) + v * (a * sin(A))
    Wp = S + u * dist
    P.R[ua] = REST[ua].rotation_difference(Rsh.inverted() @ (E - S).normalized())
    Rup = Rsh @ P.R[ua]
    P.R[fa] = REST[fa].rotation_difference(Rup.inverted() @ (Wp - E).normalized())
    if hand_dir is not None:
        hd_ = hand_dir.normalized()
        pm = (palm - palm.dot(hd_) * hd_).normalized()
        Fd = Matrix((hd_, pm, hd_.cross(pm))).transposed()
        r0, n0 = REST[hd], PALM_REST[sfx]
        Fr = Matrix((r0, n0, r0.cross(n0))).transposed()
        Q = (Fd @ Fr.transposed()).to_quaternion()
        P.R[hd] = (Rup @ P.R[fa]).inverted() @ Q


def legs_stand(P, bend=2.0, spread=2.5):
    for sfx in ('_L', '_R'):
        P.spread('thigh' + sfx, spread)
        P.eul('thigh' + sfx, x=-bend * 0.5)
        P.eul('shin' + sfx, x=bend)
        P.plant(sfx)


def arm_down(P, sfx, swing=5.0, elbow=14.0, spread=-30.0):
    P.spread('upper_arm' + sfx, spread)
    P.swing('upper_arm' + sfx, swing)
    P.swing('forearm' + sfx, elbow)


def hair(P, a, b):
    P.swing('hair_1', a)
    P.swing('hair_2', b)


def a_idle(p):
    P, ph = Pose(), 2 * pi * p
    br = sin(ph)
    P.off = V(0.005 * sin(ph), 0, -0.004 + 0.0015 * sin(2 * ph))
    P.eul('hips', y=1.2 * sin(ph))
    P.eul('spine', x=0.6 * br, y=-0.8 * sin(ph))
    P.eul('chest', x=-1.2 * br)
    P.eul('neck', z=3 * sin(ph + 0.6))
    P.eul('head', x=1.0 * sin(2 * ph), y=1.5 * sin(ph + 1))
    legs_stand(P)
    for sfx, k in (('_L', 0), ('_R', 1.3)):
        arm_down(P, sfx, swing=5 + 1.5 * sin(ph + k), elbow=14 + 2 * sin(ph + 1 + k), spread=-30 + 1.0 * br)
    hair(P, 1.5 * sin(ph + 0.8), 1.0 * sin(ph + 1.4))
    return P


def a_walk(p):
    P, ph = Pose(), 2 * pi * p
    P.off = V(0, 0, -0.0175 + 0.0175 * cos(2 * ph))
    P.eul('hips', z=-5 * sin(ph), y=2.5 * cos(ph))
    P.eul('spine', x=2)
    P.eul('chest', x=2, z=7 * sin(ph))
    P.eul('neck', z=-1.5 * sin(ph))
    P.eul('head', x=-1, z=-0.5 * sin(ph))
    for sfx, o in (('_L', 0.0), ('_R', pi)):
        a = ph + o
        th = 21 * sin(a)
        kn = 5 + 50 * max(0.0, cos(a + 0.5)) ** 2 + 8 * exp(-(wrapa(a - 2.2) / 0.5) ** 2)
        P.spread('thigh' + sfx, 1.5)
        P.eul('thigh' + sfx, x=-th)
        P.eul('shin' + sfx, x=kn)
        toe = -12 * exp(-(wrapa(a - pi / 2) / 0.45) ** 2) + 20 * exp(-(wrapa(a + 1.25) / 0.45) ** 2)
        P.plant(sfx, toe)
        arm_down(P, sfx, swing=4 - 0.8 * th, elbow=16 + 12 * max(0.0, -sin(a)), spread=-30)
    hair(P, -3 + 2 * sin(2 * ph), -2 + 2 * sin(2 * ph + 0.6))
    return P


def a_run(p):
    P, ph = Pose(), 2 * pi * p
    P.off = V(0, 0, -0.03 - 0.02 * cos(2 * ph))
    P.eul('hips', x=6, z=-8 * sin(ph))
    P.eul('spine', x=5)
    P.eul('chest', x=7, z=12 * sin(ph))
    P.eul('neck', x=-6, z=-3 * sin(ph))
    P.eul('head', x=-4)
    for sfx, o in (('_L', 0.0), ('_R', pi)):
        a = ph + o
        th = 10 + 42 * sin(a)
        kn = 20 + 80 * max(0.0, cos(a + 0.6)) ** 1.5 + 12 * exp(-(wrapa(a - 2.0) / 0.5) ** 2)
        P.spread('thigh' + sfx, 1.0)
        P.eul('thigh' + sfx, x=-th)
        P.eul('shin' + sfx, x=kn)
        toe = -8 * exp(-(wrapa(a - pi / 2) / 0.4) ** 2) + 28 * exp(-(wrapa(a + 1.1) / 0.5) ** 2) + 8
        P.plant(sfx, toe)
        arm_down(P, sfx, swing=-4 - 36 * sin(a), elbow=88 + 10 * sin(a), spread=-28)
    hair(P, -20 + 4 * sin(2 * ph), -14 + 4 * sin(2 * ph + 0.8))
    return P


def a_jump(p):
    P = Pose()
    k = sstep(0.0, 0.7, p)
    P.eul('spine', x=-4 * k)
    P.eul('chest', x=-3 * k)
    P.eul('head', x=-6 * k)
    for sfx, th, kn in (('_L', 58, 88), ('_R', 14, 42)):
        P.spread('thigh' + sfx, 2.5 + 3 * k)
        P.eul('thigh' + sfx, x=-th * k)
        P.eul('shin' + sfx, x=2 + kn * k)
        P.plant(sfx, 4 + 22 * k)
        arm_down(P, sfx, swing=5 + 20 * k, elbow=14 + 18 * k, spread=-30 + 100 * k)
    hair(P, 8 * k, 6 * k)
    return P


def a_fall(p):
    P, ph = Pose(), 2 * pi * p
    P.eul('spine', x=-3)
    P.eul('chest', x=-3 + 2 * sin(ph))
    P.eul('head', x=10)
    for sfx, o, th, kn in (('_L', 0.0, 24, 38), ('_R', 1.6, -4, 22)):
        a = ph + o
        P.spread('thigh' + sfx, 4)
        P.eul('thigh' + sfx, x=-(th + 6 * sin(a)))
        P.eul('shin' + sfx, x=kn + 6 * sin(a + 0.8))
        P.plant(sfx, 18)
        arm_down(P, sfx, swing=10 + 6 * sin(a), elbow=30 + 10 * sin(a + 1), spread=74 + 8 * sin(a + 0.5))
    hair(P, -32 + 5 * sin(ph), -22 + 5 * sin(ph + 0.7))
    return P


def a_notice(p):
    P, ph = Pose(), 2 * pi * p
    P.off = V(0, 0, -0.006)
    P.eul('spine', x=3, z=6 * sin(ph))
    P.eul('chest', x=4, z=9 * sin(ph))
    P.eul('neck', x=-2, z=5 * sin(ph))
    P.eul('head', x=-3)
    legs_stand(P, bend=5)
    arm_down(P, '_L', swing=8, elbow=20, spread=-28)
    hd = V(0.92, -0.25, 0.06)
    palm = V(0.0, 0.30, -0.95)
    wrist = V(-0.010, -0.128, 1.468) - hd.normalized() * 0.058
    ik_arm(P, '_R', wrist, V(-0.8, -0.3, -0.5), hd, palm)
    hair(P, 1.5 * sin(ph), 1.0 * sin(ph + 0.6))
    return P


def a_wave(p):
    P, ph = Pose(), 2 * pi * p
    P.eul('hips', y=1.5 * sin(ph))
    P.eul('chest', y=2, z=-3)
    P.eul('neck', y=-4)
    P.eul('head', y=-6, z=4)
    legs_stand(P)
    arm_down(P, '_L', swing=6, elbow=16, spread=-30)
    sw = sin(ph)
    wrist = V(-0.285 + 0.045 * sw, -0.07, 1.43 - 0.008 * abs(sw))
    hd = V(-0.35 * sw, -0.12, 1.0)
    ik_arm(P, '_R', wrist, V(-1.0, 0.4, -0.7), hd, V(0, -1, 0))
    hair(P, 1.0 * sin(ph), 0.8 * sin(ph + 0.6))
    return P


ACTIONS = [('idle', 2.4, a_idle, True), ('walk', 1.0, a_walk, True), ('run', 0.64, a_run, True),
           ('jump', 0.45, a_jump, False), ('fall', 0.8, a_fall, True), ('notice', 2.4, a_notice, True),
           ('wave', 0.8, a_wave, True)]


def build_rig(scale):
    arm = bpy.data.armatures.new(NAME.capitalize() + 'Rig')
    rig = bpy.data.objects.new(NAME.capitalize(), arm)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for b in BONES:
        h, t, parent = J[b]
        eb = arm.edit_bones.new(b)
        eb.head, eb.tail = h * scale, t * scale
        eb.use_deform = b != 'root'
    for b in BONES:
        if J[b][2]:
            arm.edit_bones[b].parent = arm.edit_bones[J[b][2]]
            arm.edit_bones[b].use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT')
    return rig


def bake_actions(rig, scale):
    rig.animation_data_create()
    restq = {b: rig.data.bones[b].matrix_local.to_quaternion() for b in BONES}
    acts = {}
    for name, dur, fn, loop in ACTIONS:
        frames = max(1, round(dur * FPS))
        act = bpy.data.actions.new(name)
        act.use_fake_user = True
        rig.animation_data.action = act
        prev = {}
        for f in range(frames + 1):
            P = fn(f / frames if loop else min(1.0, f / frames))
            for b in BONES:
                pb = rig.pose.bones[b]
                q = restq[b].inverted() @ P.R[b] @ restq[b]
                if b in prev and prev[b].dot(q) < 0:
                    q = -q
                prev[b] = q
                pb.rotation_mode = 'QUATERNION'
                pb.rotation_quaternion = q
                pb.keyframe_insert('rotation_quaternion', frame=f, group=b)
            hp = rig.pose.bones['hips']
            hp.location = restq['hips'].inverted() @ (P.off * scale)
            hp.keyframe_insert('location', frame=f, group='hips')
        act.use_frame_range = True
        act.frame_start, act.frame_end = 0, frames
        acts[name] = act
        tr = rig.animation_data.nla_tracks.new()
        tr.name = name
        tr.strips.new(name, 0, act)
        tr.mute = True
        rig.animation_data.action = None
    for pb in rig.pose.bones:
        pb.rotation_quaternion = Quaternion()
        pb.location = Vector()
    return acts


# ============================================================================================ build
def clear_scene():
    """Inside an open Blender: empty the current file instead of resetting the whole UI."""
    if bpy.app.background:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        return
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.armatures, bpy.data.materials, bpy.data.images,
                 bpy.data.actions, bpy.data.lights, bpy.data.cameras, bpy.data.worlds):
        for item in list(coll):
            coll.remove(item)
    PARTS.clear()


def make_materials():
    return {
        'skin': material('skin', SKIN, 0.7),
        'face': material('face', None, 0.62, image=tex_face(), spec=0.35),
        'legs': material('legs', None, 0.7, image=tex_legs()),
        'arms': material('arms', None, 0.7, image=tex_arms()),
        'hair': material('hair', None, 0.5, image=tex_hair(), spec=0.35, clip=True),
        'shirt': material('shirt', None, 0.95, image=tex_shirt(), spec=0.15),
        'shorts': material('shorts', 0x141317, 0.85),
        'socks': material('socks', 0xf0f0ec, 0.95, spec=0.1),
        'shoe': material('shoes', 0x0d0d10, 0.35, spec=0.5),
        'sole': material('soles', 0x17171a, 0.8),
        'beads': material('beads', None, 0.3, image=tex_palette(BEAD_COLS), spec=0.5),
    }


HAIR_ON_BODY = ('hair_back', 'hair_front', 'hair_side')  # hair parts that rest on the shoulders: not lowered with the head


def build():
    clear_scene()
    sc = bpy.context.scene
    sc.render.fps = FPS
    M = make_materials()
    hit = build_head(M)
    build_hair(M, hit)
    # sit the head a little lower on the neck (hair that rests on the shoulders stays put)
    for ob, _ in PARTS:
        if ob.name.startswith(HAIR_ON_BODY):
            for v in ob.data.vertices:
                v.co.z -= HEAD_DROP * sstep(1.25, 1.36, v.co.z)
        else:
            ob.data.transform(Matrix.Translation(V(0, 0, -HEAD_DROP)))
    build_body(M)
    build_outfit(M)

    for ob, spec in PARTS:
        apply_weights(ob, spec)
    zmax = max(float(vco(ob)[:, 2].max()) for ob, _ in PARTS)
    zmin = min(float(vco(ob)[:, 2].min()) for ob, _ in PARTS)
    scale = HEIGHT / (zmax - zmin)
    print(f'[{NAME}] design height {zmax - zmin:.4f} m (min z {zmin:.4f}) -> scale {scale:.4f}')
    for ob, _ in PARTS:
        ob.data.transform(Matrix.Translation(V(0, 0, -zmin * scale)) @ Matrix.Scale(scale, 4))

    # join into one mesh
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    obs = [ob for ob, _ in PARTS]
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    body = bpy.context.view_layer.objects.active
    body.name = body.data.name = NAME.capitalize() + '_Body'
    # merge duplicate material slots
    seen, remap = {}, []
    for i, slot in enumerate(body.material_slots):
        remap.append(seen.setdefault(slot.material.name, len(seen)))
    mats = list({s.material.name: s.material for s in body.material_slots}.values())
    idx = np.empty(len(body.data.polygons), np.int32)
    body.data.polygons.foreach_get('material_index', idx)
    idx = np.array(remap, np.int32)[idx]
    body.data.materials.clear()
    for m in mats:
        body.data.materials.append(m)
    body.data.polygons.foreach_set('material_index', idx)
    body.data.update()

    rig = build_rig(scale)
    body.parent = rig
    md = body.modifiers.new('Armature', 'ARMATURE')
    md.object = rig
    acts = bake_actions(rig, scale)
    print(f'[{NAME}] mesh: {len(body.data.vertices)} verts, {len(body.data.polygons)} faces, {len(body.data.materials)} materials')
    return rig, body, acts


def tex_face_placeholder():
    return bpy.data.images.new('face_tmp', 4, 4)


# ============================================================================================ export
def export(rig, body):
    os.makedirs(OUT, exist_ok=True)
    glb = os.path.join(OUT, NAME + '.glb')
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    bpy.ops.export_scene.gltf(
        filepath=glb, export_format='GLB', use_selection=False, export_apply=True, export_yup=True,
        export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
        export_skins=True, export_def_bones=False, export_reset_pose_bones=True, export_frame_range=False,
        export_anim_single_armature=True, export_cameras=False, export_lights=False, export_image_format='AUTO')
    bpy.context.preferences.filepaths.save_version = 0  # no .blend1 backups next to it
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, NAME + '.blend'), compress=True)
    check_glb(glb)


def check_glb(path):
    with open(path, 'rb') as f:
        data = f.read()
    n = struct.unpack_from('<I', data, 12)[0]
    g = json.loads(data[20:20 + n])
    lo, hi = [1e9] * 3, [-1e9] * 3
    for m in g['meshes']:
        for p in m['primitives']:
            acc = g['accessors'][p['attributes']['POSITION']]
            lo = [min(a, b) for a, b in zip(lo, acc['min'])]
            hi = [max(a, b) for a, b in zip(hi, acc['max'])]
    print(f'[{NAME}] glb {len(data) / 1e6:.2f} MB, bounds min {[round(v, 3) for v in lo]} max {[round(v, 3) for v in hi]}')
    print(f'[{NAME}] animations:', [(a['name'], len(a['channels'])) for a in g.get('animations', [])])
    print(f'[{NAME}] joints:', len(g['skins'][0]['joints']), 'materials:', [m['name'] for m in g['materials']])


# ============================================================================================ previews
def render_previews(rig, acts, outdir):
    os.makedirs(outdir, exist_ok=True)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    try:
        sc.eevee.taa_render_samples = 32
    except Exception:
        pass
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'
    w = bpy.data.worlds.new('preview')
    sc.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = (0.20, 0.20, 0.23, 1)
    bg.inputs[1].default_value = 0.6
    floor = make_obj('floor', [V(-3, -3, 0), V(3, -3, 0), V(3, 3, 0), V(-3, 3, 0)], [(0, 1, 2, 3)],
                     mat=material('floor', 0x5a5a62, 0.9))

    def light(name, loc, energy, size, col=(1, 1, 1)):
        ld = bpy.data.lights.new(name, 'AREA')
        ld.energy, ld.size, ld.color = energy, size, col
        ob = bpy.data.objects.new(name, ld)
        sc.collection.objects.link(ob)
        ob.location = loc
        ob.rotation_euler = (V(0, 0, 0.9) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

    light('key', (-1.6, -2.4, 2.6), 260, 2.0, (1.0, 0.96, 0.92))
    light('fill', (2.4, -1.8, 1.4), 100, 2.5, (0.85, 0.9, 1.0))
    light('rim', (0.6, 2.6, 2.4), 300, 1.5, (0.9, 0.85, 1.0))
    cam_d = bpy.data.cameras.new('cam')
    cam_d.lens, cam_d.sensor_fit, cam_d.sensor_height = 70, 'VERTICAL', 24
    cam = bpy.data.objects.new('cam', cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam
    half = math.atan(12 / 70)

    def shoot(path, az, target, frame_h, rx=600, ry=900, elev=0.06):
        sc.render.resolution_x, sc.render.resolution_y = rx, ry
        d = frame_h / 2 / math.tan(half)
        t = Vector(target)
        cam.location = t + V(sin(radians(az)), -cos(radians(az)), elev) * d
        cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        return path

    def pose(name, p):
        act = acts[name]
        rig.animation_data.action = act
        sc.frame_set(round(act.frame_start + (act.frame_end - act.frame_start) * p))

    H = HEIGHT
    tmp = os.path.join(outdir, '_tiles')
    os.makedirs(tmp, exist_ok=True)
    tiles = []
    pose('idle', 0.0)
    for az in (0, 35, 90, 180):
        tiles.append(shoot(os.path.join(tmp, f'turn_{az}.png'), az, (0, 0, H * 0.5), H * 1.12))
    sheet(tiles, 4, os.path.join(outdir, NAME + '_turnaround.png'))
    tiles = []
    for az in (0, 30, 75):
        tiles.append(shoot(os.path.join(tmp, f'face_{az}.png'), az, (0, 0, H * 0.912), 0.36, 700, 800, 0.0))
    sheet(tiles, 3, os.path.join(outdir, NAME + '_face.png'))
    tiles = []
    for az in (90, -90):
        tiles.append(shoot(os.path.join(tmp, f'prof_head_{az}.png'), az, (0, 0, H * 0.905), 0.30, 600, 800, 0.0))
    for az in (90, -90):
        tiles.append(shoot(os.path.join(tmp, f'prof_body_{az}.png'), az, (0, 0, H * 0.5), H * 1.08, 600, 800, 0.0))
    sheet(tiles, 4, os.path.join(outdir, NAME + '_profile.png'))
    tiles = []
    for name, p in (('idle', 0.25), ('walk', 0.25), ('run', 0.2), ('jump', 1.0), ('fall', 0.3), ('notice', 0.25), ('wave', 0.25)):
        pose(name, p)
        tiles.append(shoot(os.path.join(tmp, f'pose_{name}.png'), 35, (0, 0, H * 0.55), H * 1.25, 480, 720))
    sheet(tiles, 4, os.path.join(outdir, NAME + '_poses.png'))
    tiles = []
    for p in (0.0, 0.25, 0.5, 0.75):
        pose('walk', p)
        tiles.append(shoot(os.path.join(tmp, f'walk_{p}.png'), 90, (0, 0, H * 0.5), H * 1.15, 420, 640))
    for p in (0.0, 0.25, 0.5, 0.75):
        pose('run', p)
        tiles.append(shoot(os.path.join(tmp, f'run_{p}.png'), 90, (0, 0, H * 0.5), H * 1.15, 420, 640))
    sheet(tiles, 4, os.path.join(outdir, NAME + '_cycles.png'))
    rig.animation_data.action = None


def sheet(paths, cols, out):
    imgs = []
    for p in paths:
        im = bpy.data.images.load(p)
        a = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4)
        imgs.append(a)
        bpy.data.images.remove(im)
    h, w = imgs[0].shape[:2]
    rows = (len(imgs) + cols - 1) // cols
    big = np.zeros((rows * h, cols * w, 4), np.float32)
    big[..., 3] = 1
    for k, a in enumerate(imgs):
        r, c = divmod(k, cols)
        y0 = (rows - 1 - r) * h
        big[y0:y0 + h, c * w:(c + 1) * w] = a
    img = bpy.data.images.new('sheet', cols * w, rows * h, alpha=False)
    img.pixels.foreach_set(big.ravel())
    img.filepath_raw = out
    img.file_format = 'PNG'
    img.save()
    bpy.data.images.remove(img)
    print(f'[{NAME}] wrote', out)


# ============================================================================================ main
def main():
    rig, body, acts = build()
    if OPTS['export']:
        export(rig, body)
    if OPTS['render']:
        render_previews(rig, acts, os.path.abspath(OPTS['render']))
    if OPTS['probe']:
        # sanity check of the cycles: which foot / hand is in front (-Y) at a few phases
        sc = bpy.context.scene
        for name, p in (('walk', 0.25), ('walk', 0.75), ('run', 0.25)):
            act = acts[name]
            rig.animation_data.action = act
            sc.frame_set(round(act.frame_end * p))
            y = {b: round((rig.matrix_world @ rig.pose.bones[b].tail).y, 3) for b in ('foot_L', 'foot_R', 'hand_L', 'hand_R')}
            z = {b: round((rig.matrix_world @ rig.pose.bones[b].tail).z, 3) for b in ('foot_L', 'foot_R')}
            print('[probe]', name, p, 'y', y, 'toe z', z)
    print(f'[{NAME}] done')


if not globals().get('AS_LIBRARY'):  # other characters exec() this file with AS_LIBRARY = True, then override
    main()

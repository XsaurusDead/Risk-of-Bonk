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
from math import sin, cos, pi, radians, exp, acos
from mathutils import Vector, Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree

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


SKIN = 0xebb9a1
HAIR = 0x0b0a0d
SHIRT = 0x121116
LIPS = 0xa3141f
IRIS = 0x5a3418


def material(name, col=None, rough=0.6, metal=0.0, image=None, spec=None):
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

    def image(self, name):
        img = bpy.data.images.new(name, self.w, self.h, alpha=False)
        img.pixels.foreach_set(np.clip(self.a, 0, 1).ravel())
        img.pack()
        return img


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
        H, K, A = V(s * 0.09, 0.0, 0.80), V(s * 0.084, -0.004, 0.46), V(s * 0.079, 0.014, 0.125)
        J['thigh' + sfx] = (H, K, 'hips')
        J['shin' + sfx] = (K, A, 'thigh' + sfx)
        J['foot' + sfx] = (A, V(s * 0.080, -0.125, 0.045), 'shin' + sfx)


build_joints()
BONES = list(J.keys())
REST = {b: (J[b][1] - J[b][0]).normalized() for b in BONES}
ARM_DIR = {sfx: REST['upper_arm' + sfx] for sfx in ('_L', '_R')}
PALM_REST = {'_L': V(-cos(radians(SHOULDER_ANGLE)), 0, -sin(radians(SHOULDER_ANGLE))),
             '_R': V(cos(radians(SHOULDER_ANGLE)), 0, -sin(radians(SHOULDER_ANGLE)))}

# shirt: (z, half depth, half width, y offset) - oversized and boxy, dropped shoulders
SHIRT_T = [
    (0.665, 0.130, 0.200, 0.000),
    (0.740, 0.129, 0.198, 0.000),
    (0.850, 0.126, 0.195, 0.000),
    (0.950, 0.128, 0.194, -0.002),
    (1.030, 0.140, 0.195, -0.010),
    (1.100, 0.146, 0.196, -0.013),
    (1.160, 0.134, 0.196, -0.008),
    (1.215, 0.115, 0.192, -0.002),
    (1.245, 0.096, 0.180, 0.000),
    (1.266, 0.074, 0.128, 0.004),
    (1.280, 0.060, 0.074, 0.008),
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
HEAD_DROP = 0.012  # the head is modelled at HC and then lowered by this much


def head_base(u):
    x, y, z = u
    t = sstep(0.1, -1.0, z)
    sx = 0.074 * (1 - 0.15 * t ** 1.6) * (1 + 0.04 * (1 - z * z))
    if y < 0:
        sy = 0.089 * (1 - 0.10 * t) * (1 + 0.12 * x * x)
    else:
        sy = 0.099 * (1 - 0.50 * t ** 1.1)
    return HC + V(x * sx, y * sy, z * (0.116 if z > 0 else 0.107))


def face_disp(xw, zw):
    ax = abs(xw)
    s = clamp((1.436 - zw) / (1.436 - NOSE_Z), 0, 1)
    amt = (0.0009 + 0.0095 * s ** 2.0) * sstep(1.446, 1.434, zw) if zw > NOSE_Z else 0.0115 * exp(-((NOSE_Z - zw) / 0.0065) ** 2)
    sig = 0.0055 + 0.0055 * s
    dy = -amt * exp(-(xw / sig) ** 2)
    dy -= 0.0030 * g2(ax - 0.0105, 0.0045, zw - (NOSE_Z + 0.002), 0.0045)   # nostril wings
    dy += 0.0058 * g2(ax - EYE_X, 0.0150, zw - EYE_Z, 0.0105)                # eye sockets
    dy -= 0.0020 * g2(ax - 0.030, 0.020, zw - (EYE_Z + 0.022), 0.006)        # brow ridge
    dy -= 0.0040 * g2(ax - 0.042, 0.016, zw - 1.392, 0.016)                  # cheeks
    dy -= 0.0042 * g2(xw, 0.024, zw - (MOUTH_Z + 0.002), 0.017)              # mouth area
    dy -= 0.0060 * g2(xw, 0.015, zw - CHIN_Z, 0.010)                         # chin
    dy += 0.0007 * g2(xw, 0.0028, zw - 1.371, 0.006)                         # philtrum
    dy += 0.0012 * g2(xw, 0.010, zw - (MOUTH_Z - 0.012), 0.004)              # under-lip crease
    return dy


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
LEG_T = [(0.88, 0.080, 0.088), (0.80, 0.086, 0.094), (0.72, 0.083, 0.090), (0.64, 0.077, 0.083),
         (0.57, 0.068, 0.072), (0.51, 0.058, 0.060), (0.465, 0.051, 0.053), (0.43, 0.050, 0.050),
         (0.38, 0.054, 0.051), (0.33, 0.055, 0.050), (0.27, 0.047, 0.043), (0.21, 0.039, 0.037),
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
def tex_shirt():
    W, H, S = 512, 820, 1280.0
    P = Paint(W, H, hex_srgb(SHIRT))
    rng = np.random.default_rng(3)
    P.a[..., :3] *= (0.93 + 0.07 * rng.random((H, W, 1))).astype(np.float32)
    segs = []

    def px(x, z):
        return ((x + 0.20) * S, (z - 0.64) * S)

    def cap(x0, z0, x1, z1, r):
        a, b = px(x0, z0), px(x1, z1)
        segs.append((a[0], a[1], b[0], b[1], r * S))

    def poly(pts, r, mirror=True):
        for sgn in ((1, -1) if mirror else (1,)):
            for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
                cap(sgn * x0, z0, sgn * x1, z1, r)

    z = 1.215
    while z > 0.70:  # vertebrae + processes
        k = sstep(1.0, 0.84, z)
        w, h = 0.015 + 0.011 * k, 0.0105 + 0.002 * k
        cap(-w + h, z, w - h, z, h)
        cap(-w - 0.012, z + 0.002, w + 0.012, z + 0.002, 0.0032)
        z -= 0.031 + 0.004 * k
    for k in range(9):  # ribs
        zs = 1.180 - k * 0.036
        spread = sin(pi * (k + 1.5) / 11.5)
        Wk, Dk = 0.055 + 0.085 * spread, 0.035 + 0.035 * k / 8
        pts = [(0.022 + Wk * sin(s * pi / 2) ** 0.85, zs - 0.006 - Dk * s ** 1.7 + 0.005 * sin(s * pi))
               for s in np.linspace(0, 1, 14)]
        poly(pts, 0.0046 - 0.0010 * k / 8)
    cap(0, 1.205, 0, 1.07, 0.010)  # sternum
    cap(0, 1.07, 0, 1.045, 0.006)
    poly([(0.018, 1.222), (0.06, 1.228), (0.10, 1.236), (0.135, 1.243)], 0.0065)  # collarbones
    m = P.mask(segs, soft=1.2)
    glow = P.mask([(a, b, c, d, r * 2.6) for a, b, c, d, r in segs], soft=7)
    P.blend(glow, (0.55, 0.60, 0.68), 0.14)
    grit = (0.72 + 0.28 * rng.random((H, W))).astype(np.float32)
    P.blend(m * grit, (0.80, 0.80, 0.79), 0.88)
    return P.image('shirt_print')


def shirt_print_uv(pts):
    c = sum(pts, Vector()) / len(pts)
    hd, hw, yo = shirt_dims(c.z)
    if c.y < yo - 0.03 and abs(c.x) < hw * 0.97:
        return tuple(((p.x + 0.20) * 1280 / 512, (p.z - 0.64) * 1280 / 820) for p in pts)
    return tuple((0.003, 0.003) for _ in pts)


def leg_circ(z):
    rx, ry = leg_dims(z)
    return pi * (rx + ry)


def tex_legs():
    W, H = 1024, 1024
    P = Paint(W, H, hex_srgb(SKIN))
    ink = (0.17, 0.17, 0.22)
    segs = []

    def place(leg, u0, z0, pts, r=1.25):
        out = []
        for a, b in pts:
            z = z0 + b
            u = (u0 + a / leg_circ(z)) % 1.0
            v = (LEG_TOP - z) / (LEG_TOP - LEG_BOT)
            out.append(((leg * 0.5 + 0.5 * u) * W, v * H))
        segs.extend(poly_segs(out, r))

    def mirror(pts):
        return [(-a, b) for a, b in pts]

    # her left leg (+X, index 0; u 0 front, 0.75 outer): bat, little star
    wing = [(0.004, 0.004), (0.016, 0.012), (0.03, 0.017), (0.043, 0.012), (0.037, 0.005), (0.031, 0.0),
            (0.025, 0.004), (0.019, -0.002), (0.012, 0.002), (0.004, -0.004)]
    for w in (wing, mirror(wing)):
        place(0, 0.37, 0.585, w)
    place(0, 0.37, 0.585, [(0.004 * cos(a), 0.006 * sin(a)) for a in np.linspace(0, 2 * pi, 12)])
    place(0, 0.37, 0.585, [(-0.003, 0.006), (-0.002, 0.011), (0.0, 0.007), (0.002, 0.011), (0.003, 0.006)])
    for a in (0, pi / 2):
        place(0, 0.55, 0.52, [(0.008 * cos(a), 0.008 * sin(a)), (-0.008 * cos(a), -0.008 * sin(a))])
    place(0, 0.55, 0.52, [(0.004, 0.004), (-0.004, -0.004)], 0.9)
    place(0, 0.55, 0.52, [(0.004, -0.004), (-0.004, 0.004)], 0.9)
    # her right leg (-X, index 1; u 0 front, 0.25 outer): fanged lips, script, moth, heart
    upper = [(a, 0.006 * (1 - (a / 0.025) ** 2) - 0.0015 * exp(-(a / 0.006) ** 2)) for a in np.linspace(-0.025, 0.025, 15)]
    lower = [(a, -0.008 * (1 - (a / 0.025) ** 2)) for a in np.linspace(-0.025, 0.025, 15)]
    place(1, 0.52, 0.548, upper)
    place(1, 0.52, 0.548, lower)
    place(1, 0.52, 0.548, [(-0.025, 0), (0.025, 0)], 0.9)
    for sg in (1, -1):
        place(1, 0.52, 0.548, [(sg * 0.010, 0), (sg * 0.008, -0.008), (sg * 0.006, 0)], 1.0)
    script = [(a, 0.0035 * sin(a * 700) + 0.0015 * sin(a * 1900)) for a in np.linspace(-0.032, 0.032, 60)]
    place(1, 0.52, 0.508, script, 0.95)
    place(1, 0.5, 0.36, [(0, -0.012), (0, 0.012)], 1.4)
    for sg in (1, -1):
        place(1, 0.5, 0.36, [(sg * (0.012 + 0.012 * cos(a)), 0.004 + 0.008 * sin(a)) for a in np.linspace(0, 2 * pi, 20)])
        place(1, 0.5, 0.36, [(sg * (0.009 + 0.008 * cos(a)), -0.008 + 0.006 * sin(a)) for a in np.linspace(0, 2 * pi, 16)])
        place(1, 0.5, 0.36, [(0, 0.012), (sg * 0.006, 0.019)], 0.9)
    heart = [(0.0005 * 16 * sin(t) ** 3, 0.0005 * (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)))
             for t in np.linspace(0, 2 * pi, 30)]
    place(1, 0.71, 0.60, heart)
    m = P.mask(segs, soft=0.9)
    P.blend(m, ink, 0.62)
    return P.image('legs_skin')


def tex_face():
    W = H = 1024

    def px(x, z):
        return ((x + 0.08) / 0.16 * W, (z - 1.29) / 0.26 * H)

    k = W / 0.16
    P = Paint(W, H, hex_srgb(SKIN))
    for s in (1, -1):
        cx, cy = px(s * 0.043, 1.398)
        P.gauss(cx, cy, 0.013 * k, 0.010 * k, (0.93, 0.55, 0.56), 0.22)
        cx, cy = px(s * 0.034, EYE_Z + 0.009)
        P.gauss(cx, cy, 0.016 * k, 0.0065 * k, (0.40, 0.28, 0.31), 0.38)
    cx, cy = px(0, MOUTH_Z - 0.014)
    P.gauss(cx, cy, 0.010 * k, 0.003 * k, (0.75, 0.52, 0.48), 0.25)
    segs, soft_segs, brow = [], [], []
    R = ER + 0.0008
    for s in (1, -1):
        c = EYE_CENTERS[s]
        # upper lash line, getting thicker towards the outer corner
        pts, rr = [], []
        for th in np.linspace(TH_IN + 2, TH_OUT, 24):
            f = (th - TH_IN) / (TH_OUT - TH_IN)
            r = 0.00045 + 0.0009 * f ** 1.5
            p = c + sph_dir(s, th, upper_edge(th)) * R
            pts.append(px(p.x, p.z + r * 0.6))
            rr.append(r * k)
        segs += poly_segs(pts, rr)
        # the wing: from the outer corner out and up, filled towards the lash line
        pc = c + sph_dir(s, TH_OUT, upper_edge(TH_OUT)) * R
        tip = V(pc.x + s * 0.0115, 0, pc.z + 0.0060)
        wing = [px(lerp(pc.x, tip.x, t), lerp(pc.z, tip.z, t) + 0.0004) for t in np.linspace(0, 1, 10)]
        segs += poly_segs(wing, [lerp(0.0012, 0.00022, t) * k for t in np.linspace(0, 1, 10)])
        for th in np.linspace(TH_OUT - 22, TH_OUT - 2, 8):
            p = c + sph_dir(s, th, upper_edge(th)) * R
            segs += poly_segs([px(p.x, p.z + 0.0008), px(tip.x, tip.z)], [0.0008 * k, 0.0002 * k])
        # soft lower lash line
        pts = []
        for th in np.linspace(-5, TH_OUT - 3, 14):
            p = c + sph_dir(s, th, lower_edge(th)) * R
            pts.append(px(p.x, p.z - 0.0005))
        soft_segs += poly_segs(pts, 0.00045 * k)
        # brows (mostly under the fringe)
        pts = [px(s * lerp(0.012, 0.050, t), 1.444 + 0.006 * sin(pi * t ** 0.8)) for t in np.linspace(0, 1, 12)]
        brow += poly_segs(pts, [lerp(0.0016, 0.0007, t) * k for t in np.linspace(0, 1, 12)])
    P.blend(P.mask(brow, soft=1.5), (0.10, 0.08, 0.08), 0.85)
    P.blend(P.mask(soft_segs, soft=1.5), (0.22, 0.15, 0.15), 0.55)
    P.blend(P.mask(segs, soft=1.0), (0.02, 0.02, 0.025), 1.0)
    return P.image('face_skin')


def tex_iris():
    W = 256
    P = Paint(W, W, hex_srgb(0xf2ece6))
    x = (P.xx / W - 0.5) * 2
    y = (P.yy / W - 0.5) * 2
    r = np.hypot(x, y)
    ang = np.arctan2(y, x)
    base = np.array(hex_srgb(IRIS), np.float32)
    rng = np.random.default_rng(5)
    noise = np.interp(ang, np.linspace(-pi, pi, 90), rng.random(90)).astype(np.float32)
    streak = 0.82 + 0.18 * np.sin(ang * 37 + noise * 6) * (0.5 + 0.5 * noise)
    inner = np.clip(1 - (r - 0.30) / 0.25, 0, 1)[..., None]
    col = base[None, None, :] * streak[..., None] * (1 + 0.45 * inner)
    iris = np.clip((0.86 - r) / 0.03 + 0.5, 0, 1)
    P.a[..., :3] = P.a[..., :3] * (1 - iris[..., None]) + col * iris[..., None]
    limbal = np.exp(-((r - 0.83) / 0.06) ** 2)
    P.blend(limbal * iris, (0.12, 0.07, 0.04), 0.7)
    pupil = np.clip((0.30 - r) / 0.02 + 0.5, 0, 1)
    P.blend(pupil, (0.02, 0.015, 0.015), 1.0)
    P.gauss(W * 0.40, W * 0.62, W * 0.035, W * 0.035, (1, 1, 1), 0.85)  # catch light
    return P.image('iris')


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
    nlon, nlat = 120, 84
    rings, vuv = [], []
    for j in range(nlat):
        la = radians(-88 + 176 * j / (nlat - 1))
        r = []
        for i in range(nlon):
            th = 2 * pi * i / nlon
            u = V(sin(th) * cos(la), -cos(th) * cos(la), sin(la))
            p = head_base(u)
            w = sstep(0.15, 0.55, -u.y)
            p.y += face_disp(p.x, p.z) * w
            r.append(p)
            vuv.append(face_uv_of(p))
        rings.append(r)
    head = build_mesh('head', rings, True, True, True, vuv=vuv, mat=M['face'])
    part(head, ('rigid', 'head'))
    me = head.data
    bvh = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [list(p.vertices) for p in me.polygons])

    def hit(x, z):
        # straight from the front; near the silhouette fall back to rays aimed at the head's axis
        loc, nor, _i, _d = bvh.ray_cast(V(x, -1.0, z), V(0, 1, 0))
        k = 0
        while loc is None and k < 40:
            k += 1
            start = V(x * (1 + 0.05 * k), -1.0, z)
            loc, nor, _i, _d = bvh.ray_cast(start, (V(0, HC.y, z) - start).normalized())
        return loc, nor

    return hit


def build_eyes(M, hit):
    R = ER + 0.0008
    for s in (1, -1):
        loc, _n = hit(s * EYE_X, EYE_Z)
        c = V(s * EYE_X, loc.y + ER - 0.0064, EYE_Z)
        EYE_CENTERS[s] = c
        # eyeball
        rings = [[c + sph_dir(s, 360 * i / 24, -86 + 172 * j / 15) * ER for i in range(24)] for j in range(16)]
        ob = build_mesh('eye', rings, True, True, True, mat=M['eyewhite'])
        orient_out(ob, c)
        part(ob, ('rigid', 'head'))
        # iris + pupil cap (textured)
        amax = radians(32)
        rings, vuv = [], []
        f, o, up = V(0, -1, 0), V(s, 0, 0), V(0, 0, 1)
        for j in range(7):
            a = amax * (j + 1) / 7
            r = []
            for i in range(32):
                b = 2 * pi * i / 32
                d = f * cos(a) + (o * cos(b) + up * sin(b)) * sin(a)
                r.append(c + d * (ER + 0.00025))
                vuv.append((0.5 + 0.5 * sin(a) * cos(b) * s / sin(amax), 0.5 + 0.5 * sin(a) * sin(b) / sin(amax)))
            rings.append(r)
        ob = build_mesh('iris', rings, True, True, False, vuv=vuv, mat=M['iris'])
        ob.data.polygons.foreach_set('use_smooth', [True] * len(ob.data.polygons))
        orient_out(ob, c)
        part(ob, ('rigid', 'head'))
        # lids: spherical patches from the lid line to the back of the eye
        for upper in (True, False):
            rows, vuv = [], []
            ths = np.linspace(-72, 72, 37)
            for r in np.linspace(0, 1, 9):
                row = []
                for th in ths:
                    e = upper_edge(th) if upper else lower_edge(th)
                    ph = lerp(e, 80, r ** 1.3) if upper else lerp(e, -80, r ** 1.3)
                    p = c + sph_dir(s, th, ph) * R
                    row.append(p)
                    vuv.append(face_uv_of(p))
                rows.append(row)
            ob = build_mesh('lid', rows, False, vuv=vuv, mat=M['face'])
            orient_out(ob, c)
            part(ob, ('rigid', 'head'))


def build_lips(M, hit):
    for upper in (True, False):
        rows = []
        us = np.linspace(-1, 1, 27)
        for vi in np.linspace(0, 1, 9):
            row = []
            for u in us:
                x = u * 0.0195
                zl = MOUTH_Z + 0.0010 * (1 - u * u) - 0.0003
                if upper:
                    top = zl + 0.0062 * (1 - u * u) ** 0.75 - 0.0013 * exp(-(u / 0.13) ** 2) + 0.0006 * exp(-((abs(u) - 0.22) / 0.1) ** 2)
                    z = lerp(zl, top, vi)
                    bul = 0.0030 * sin(pi * vi ** 0.85) ** 0.7 * (1 - u * u) ** 0.5
                else:
                    z = lerp(zl, zl - 0.0084 * (1 - u * u) ** 0.65, vi)
                    bul = 0.0040 * sin(pi * vi ** 0.9) ** 0.7 * (1 - u * u) ** 0.5
                loc, nor = hit(x, z)
                row.append(loc + nor * (bul + 0.0004))
            rows.append(row)
        ob = build_mesh('lip', rows, False, mat=M['lips'])
        orient_out(ob, HC)
        part(ob, ('rigid', 'head'))


def build_hair(M, hit):
    mat = M['hair']

    def phimin(th):
        return -45 + 85 * ((1 + cos(th)) / 2) ** 1.5

    # scalp cap
    rings = []
    for r in np.linspace(0, 1, 30):
        row = []
        for i in range(72):
            th = 2 * pi * i / 72
            ph = radians(lerp(phimin(th), 89.0, r ** 0.85))
            u = V(sin(th) * cos(ph), -cos(th) * cos(ph), sin(ph))
            p = head_base(u)
            nrm = p - HC
            nrm.z *= 0.8
            nrm.normalize()
            off = 0.011 + 0.006 * sstep(0, 1.2, ph) + 0.003 * abs(sin(th)) * (1 - sstep(0, 1, ph))
            off -= 0.0030 * exp(-(wrapa(th) / 0.07) ** 2) * sstep(1.15, 1.35, ph)  # centre part (top only)
            row.append(p + nrm * off)
        rings.append(row)
    cap = build_mesh('hair_cap', rings, True, False, True, mat=mat)
    solidify(cap, 0.004)
    part(cap, ('rigid', 'head'))

    # blunt fringe, following the forehead
    rows = []
    for r in np.linspace(0, 1, 14):
        row = []
        for x in np.linspace(-0.062, 0.062, 41):
            zb = 1.452 + 0.0008 * sin(x * 520 + 0.5) - 0.012 * sstep(0.042, 0.062, abs(x))
            z = lerp(zb, 1.506, r ** 0.9)
            loc, nor = hit(x, z)
            off = 0.0055 + 0.0035 * r + 0.003 * sstep(0.04, 0.062, abs(x)) + 0.0005 * sin(x * 900)
            row.append(loc + nor * off)
        rows.append(row)
    fr = build_mesh('fringe', rows, False, mat=mat)
    orient_out(fr, HC)
    solidify(fr, 0.0045)
    part(fr, ('rigid', 'head'))

    def strand(name, ctrl, o_top, o_bot, hw, ht, chain, samples=26, n=12, o_mid=(0.25, 0.55), ex=3.0):
        """A flat lock of hair along a spline; o_* is the outward side (top -> bottom)."""
        pts = catmull([Vector(c) for c in ctrl], samples)
        st = []
        for k, p in enumerate(pts):
            s = k / (samples - 1)
            f = 1.0 if s < 0.84 else 1 - 0.82 * ((s - 0.84) / 0.16) ** 1.4
            st.append((p, lerp(ht[0], ht[1], s) * max(f, 0.35), lerp(hw[0], hw[1], s) * f, ex))
        ref = lambda s: Vector(o_top).lerp(Vector(o_bot), sstep(o_mid[0], o_mid[1], s)).normalized()
        ob = tube(name, st, ref=ref, n=n, mat=mat)
        part(ob, ('zchain', chain))

    def mix(c1, c2, t, dz=0.0, dx=0.0):
        out = [tuple(lerp(a, b, t) for a, b in zip(p, q)) for p, q in zip(c1, c2)]
        x, y, z = out[-1]
        out[-1] = (x + dx, y, z + dz)
        return out

    sf = lambda x, z: shirt_y(x, z, True)
    sb = lambda x, z: shirt_y(x, z, False)
    BACK = [('hair_2', 1.08), ('hair_1', 1.30), ('head', 1.42)]
    FRONT = [('chest', 1.17), ('head', 1.38)]
    rng = np.random.default_rng(11)
    # back: a solid under-layer, then 13 locks on top
    strand('hair_back', [(0, 0.050, 1.47), (0, 0.096, 1.40), (0, 0.104, 1.33), (0, max(0.104, sb(0, 1.25) + 0.006), 1.25),
                         (0, sb(0, 1.15) + 0.006, 1.15), (0, sb(0, 1.06) + 0.007, 1.06), (0, sb(0, 1.0) + 0.008, 1.0)],
           (0, 1, 0.5), (0, 1, 0), (0.045, 0.135), (0.006, 0.006), BACK, ex=2.4)
    for k in range(13):
        x0 = -0.088 + 0.176 * k / 12
        ctrl = [(x0 * 0.55, 0.060, 1.50), (x0 * 0.85, 0.104, 1.42), (x0 * 1.0, 0.112, 1.34),
                (x0 * 1.22, max(0.112, sb(x0 * 1.22, 1.25) + 0.012), 1.25),
                (x0 * 1.36, sb(x0 * 1.36, 1.15) + 0.012, 1.15),
                (x0 * 1.38, sb(x0 * 1.38, 1.06) + 0.013, 1.06),
                (x0 * 1.36 + rng.uniform(-0.006, 0.006), sb(x0 * 1.36, 0.99) + 0.014, 0.985 + rng.uniform(-0.018, 0.018))]
        strand('hair_back', ctrl, (x0 * 3, 1, 0.5), (x0 * 2, 1, 0), (0.019, 0.021), (0.0048, 0.0042), BACK)
    for s in (1, -1):
        # front: locks that frame the face and fall over the front of the shoulder onto the chest
        A = [(s * 0.050, -0.036, 1.50), (s * 0.074, -0.042, 1.44), (s * 0.080, -0.040, 1.37), (s * 0.084, -0.042, 1.31),
             (s * 0.096, -0.060, 1.268), (s * 0.100, sf(0.100, 1.19) - 0.010, 1.19), (s * 0.098, sf(0.098, 1.10) - 0.012, 1.10),
             (s * 0.093, sf(0.093, 1.03) - 0.012, 1.025)]
        B = [(s * 0.054, -0.010, 1.50), (s * 0.080, -0.012, 1.43), (s * 0.087, -0.010, 1.36), (s * 0.098, -0.014, 1.30),
             (s * 0.125, -0.050, 1.272), (s * 0.135, sf(0.135, 1.18) - 0.008, 1.18), (s * 0.132, sf(0.132, 1.10) - 0.010, 1.10),
             (s * 0.126, sf(0.126, 1.05) - 0.010, 1.045)]
        for t in (0.0, 0.33, 0.66, 1.0):
            strand('hair_front', mix(A, B, t, rng.uniform(-0.015, 0.015), rng.uniform(-0.004, 0.004)),
                   (s, lerp(-0.3, -0.1, t), 0), (lerp(0.25, 0.35, t) * s, -1, 0.05), (0.018, 0.022), (0.0052, 0.0045), FRONT)
        # side: from the temple over the top of the shoulder / behind the ear, down the back
        E = [(s * 0.054, 0.002, 1.50), (s * 0.084, 0.012, 1.42), (s * 0.093, 0.020, 1.34), (s * 0.118, 0.030, 1.278),
             (s * 0.150, 0.075, 1.24), (s * 0.150, sb(0.150, 1.17) + 0.012, 1.17), (s * 0.145, sb(0.145, 1.07) + 0.013, 1.07),
             (s * 0.140, sb(0.140, 1.01) + 0.013, 1.01)]
        C = [(s * 0.052, 0.025, 1.50), (s * 0.080, 0.040, 1.42), (s * 0.090, 0.055, 1.34), (s * 0.112, 0.085, 1.27),
             (s * 0.135, 0.100, 1.22), (s * 0.140, sb(0.140, 1.16) + 0.010, 1.16), (s * 0.135, sb(0.135, 1.08) + 0.012, 1.08),
             (s * 0.130, sb(0.130, 1.00) + 0.012, 0.995)]
        for t in (0.0, 0.5, 1.0):
            strand('hair_side', mix(E, C, t, rng.uniform(-0.015, 0.015)), (s, lerp(0.2, 0.5, t), 0), (0.35 * s, 1, 0.15),
                   (0.021, 0.025), (0.0052, 0.0045), BACK, o_mid=(0.35, 0.6))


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
    prof = [(0.015, 0.040, 0.038), (0.04, 0.045, 0.043), (0.08, 0.043, 0.042), (0.17, 0.039, 0.038),
            (0.255, 0.034, 0.033), (0.285, 0.035, 0.033), (0.33, 0.038, 0.036), (0.42, 0.032, 0.030),
            (0.49, 0.027, 0.022), (0.505, 0.026, 0.020), (0.52, 0.026, 0.018)]
    t = np.array(prof)
    st = []
    for u in np.linspace(0.015, 0.52, 32):
        st.append((S + d * u, float(np.interp(u, t[:, 0], t[:, 1])), float(np.interp(u, t[:, 0], t[:, 2]))))
    ob = tube('arm', st, ref=V(0, -1, 0), n=22, mat=skin)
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
    zs = list(np.linspace(0.665, 1.20, 22)) + [1.215, 1.23, 1.245, 1.256, 1.266, 1.274, 1.280]
    rings = []
    for z in zs:
        hd, hw, yo = shirt_dims(z)
        amp = 0.004 + 0.010 * sstep(0.95, 0.68, z)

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
    cols = [0xf7a8c8, 0xa8e6cf, 0xc9b6f0, 0xfbe7a1, 0xa8d8f0, 0xffc8a8, 0xfafafa, 0xff7eb6]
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
    arm = bpy.data.armatures.new('EileenRig')
    rig = bpy.data.objects.new('Eileen', arm)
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
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    M = {
        'skin': material('skin', SKIN, 0.55),
        'face': material('face', None, 0.5, image=tex_face_placeholder()),
        'legs': material('legs', None, 0.55, image=tex_legs()),
        'eyewhite': material('eye_white', 0xe9e3dd, 0.15),
        'iris': material('iris', None, 0.15, image=tex_iris()),
        'lips': material('lips', LIPS, 0.42),
        'hair': material('hair', HAIR, 0.5, spec=0.3),
        'shirt': material('shirt', None, 0.9, image=tex_shirt()),
        'shorts': material('shorts', 0x141317, 0.8),
        'socks': material('socks', 0xf2f2ef, 0.9),
        'shoe': material('shoes', 0x0d0d10, 0.3),
        'sole': material('soles', 0x17171a, 0.8),
        'beads': material('beads', None, 0.25, image=tex_palette([0xf7a8c8, 0xa8e6cf, 0xc9b6f0, 0xfbe7a1, 0xa8d8f0, 0xffc8a8, 0xfafafa, 0xff7eb6])),
    }
    hit = build_head(M)
    build_eyes(M, hit)
    # the face texture needs the eye positions (eyeliner follows the lid line)
    face_img = tex_face()
    tex_node = next(n for n in M['face'].node_tree.nodes if n.type == 'TEX_IMAGE')
    old = tex_node.image
    tex_node.image = face_img
    bpy.data.images.remove(old)
    build_lips(M, hit)
    build_hair(M, hit)
    # sit the head a little lower on the neck (hair that rests on the shoulders stays put)
    for ob, _ in PARTS:
        if ob.name.startswith(('hair_back', 'hair_front', 'hair_side')):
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
    print(f'[eileen] design height {zmax - zmin:.4f} m (min z {zmin:.4f}) -> scale {scale:.4f}')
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
    body.name = body.data.name = 'Eileen_Body'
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
    print(f'[eileen] mesh: {len(body.data.vertices)} verts, {len(body.data.polygons)} faces, {len(body.data.materials)} materials')
    return rig, body, acts


def tex_face_placeholder():
    return bpy.data.images.new('face_tmp', 4, 4)


# ============================================================================================ export
def export(rig, body):
    os.makedirs(OUT, exist_ok=True)
    glb = os.path.join(OUT, 'eileen.glb')
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    bpy.ops.export_scene.gltf(
        filepath=glb, export_format='GLB', use_selection=False, export_apply=True, export_yup=True,
        export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
        export_skins=True, export_def_bones=False, export_reset_pose_bones=True, export_frame_range=False,
        export_anim_single_armature=True, export_cameras=False, export_lights=False, export_image_format='AUTO')
    bpy.context.preferences.filepaths.save_version = 0  # no eileen.blend1 backups next to it
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'eileen.blend'), compress=True)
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
    print(f'[eileen] glb {len(data) / 1e6:.2f} MB, bounds min {[round(v, 3) for v in lo]} max {[round(v, 3) for v in hi]}')
    print('[eileen] animations:', [(a['name'], len(a['channels'])) for a in g.get('animations', [])])
    print('[eileen] joints:', len(g['skins'][0]['joints']), 'materials:', [m['name'] for m in g['materials']])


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
    sheet(tiles, 4, os.path.join(outdir, 'eileen_turnaround.png'))
    tiles = []
    for az in (0, 30, 75):
        tiles.append(shoot(os.path.join(tmp, f'face_{az}.png'), az, (0, 0, H * 0.912), 0.36, 700, 800, 0.0))
    sheet(tiles, 3, os.path.join(outdir, 'eileen_face.png'))
    tiles = []
    for name, p in (('idle', 0.25), ('walk', 0.25), ('run', 0.2), ('jump', 1.0), ('fall', 0.3), ('notice', 0.25), ('wave', 0.25)):
        pose(name, p)
        tiles.append(shoot(os.path.join(tmp, f'pose_{name}.png'), 35, (0, 0, H * 0.55), H * 1.25, 480, 720))
    sheet(tiles, 4, os.path.join(outdir, 'eileen_poses.png'))
    tiles = []
    for p in (0.0, 0.25, 0.5, 0.75):
        pose('walk', p)
        tiles.append(shoot(os.path.join(tmp, f'walk_{p}.png'), 90, (0, 0, H * 0.5), H * 1.15, 420, 640))
    for p in (0.0, 0.25, 0.5, 0.75):
        pose('run', p)
        tiles.append(shoot(os.path.join(tmp, f'run_{p}.png'), 90, (0, 0, H * 0.5), H * 1.15, 420, 640))
    sheet(tiles, 4, os.path.join(outdir, 'eileen_cycles.png'))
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
    print('[eileen] wrote', out)


# ============================================================================================ main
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
print('[eileen] done')

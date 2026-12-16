"""Chapter 'beach' — Salt & Sand. A holiday by the sea at golden hour, seen at miniature scale (world x10).

Layout (game coords, the path runs towards -z, the open sea is at +x and beyond z = -206):
  A1  towel camp        z  +30 .. -20   two towels, a black lace umbrella, flip-flops, a windbreak wall
  A2  the cooler        x 6..24, z -20..-34   lid latch (boost), ice-cube Sokoban over a meltwater trench
  A3  tide pools        z -44 .. -100   stepping rocks, crabs, Eileen's hidden stones, a starfish trampoline
  A4  sandcastle        z -100 .. -160  drawbridge (two plates), shell-mosaic code lock, keep stairs, kite-string zipline
  A5  ice cream stand   z -160 .. -206  scoop bounce pads over the dipper well, flavour-order tubs, staff door
  A6  the pier          z -206 .. -300  fishing hooks swinging, timed gangway, fishing-line zipline, rowing boat
  A7  the lighthouse    z -344 .. -384  spiral stairs, vent grate + crawl switch, updraft, the gallery at sunset
Run:  /tmp/claude-0/s/311929795216/scratchpad/bl/bin/python duo/tools/blender/beach.py [--render] [--fast]
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
import random
import kit as K
import bpy
import bmesh
from mathutils import Matrix, Vector

PI = math.pi
TAU = math.tau
FAST = '--fast' in sys.argv
RENDER = '--render' in sys.argv or '--only-render' in sys.argv
rnd = random.Random(11)

K.reset()

# ================================================================ helpers
def tf(o, pos=(0, 0, 0), yaw=0.0, pitch=0.0, roll=0.0, s=1.0):
    """Bake a transform (game coords) into a mesh that was built around the origin."""
    if isinstance(s, (int, float)):
        S = Matrix.Diagonal((s, s, s, 1))
    else:
        S = Matrix.Diagonal((s[0], s[2], s[1], 1))
    R = Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'X') @ Matrix.Rotation(roll, 4, 'Y')
    M = Matrix.Translation(K.B(pos)) @ R @ S
    o.data.transform(M @ o.matrix_world)
    o.matrix_world = Matrix.Identity(4)
    o.data.update()
    return o


def lathe2(profile, base, m, seg=24, fn=None, cap=True, dyn=None, smooth=True, name=None, shadow=True):
    """Like K.lathe, but fn(angle, ring_index, r, h) -> (radius_mul, dh) bends every vertex: rocks, ribs, drips.
    No collider (add one by hand)."""
    bm = bmesh.new()
    rings = []
    for k, (r, h) in enumerate(profile):
        ring = []
        for i in range(seg):
            a = TAU * i / seg
            rm, dh = fn(a, k, r, h) if fn else (1.0, 0.0)
            rr = r * rm
            ring.append(bm.verts.new((math.cos(a) * rr, math.sin(a) * rr, h + dh)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        for i in range(seg):
            j = (i + 1) % seg
            try:
                bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
            except ValueError:
                pass
    if cap:
        if profile[0][0] > 1e-4:
            bm.faces.new(list(reversed(rings[0])))
        if profile[-1][0] > 1e-4:
            bm.faces.new(rings[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name or 'lathe2')
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(me.name, me)
    bpy.context.collection.objects.link(o)
    o.location = K.B(base)
    K._apply(o)
    return K._finish_obj(o, m, None, dyn, shadow, smooth=smooth)


def grid_surface(nu, nv, f, m, name='surf', closed_u=False, dyn=None, smooth=True):
    """Mesh from a parametric function f(u, v) -> game (x, y, z), u, v in 0..1."""
    verts, faces = [], []
    cu = nu if closed_u else nu + 1
    for j in range(nv + 1):
        for i in range(cu):
            verts.append(f(i / nu, j / nv))
    for j in range(nv):
        for i in range(nu):
            i2 = (i + 1) % cu if closed_u else i + 1
            faces.append((j * cu + i, j * cu + i2, (j + 1) * cu + i2, (j + 1) * cu + i))
    return K.poly_mesh(verts, faces, m, name=name, dyn=dyn, smooth=smooth)


def noise_fn(seed, amp=1.0, top_k=None):
    r = random.Random(seed)
    p = [r.uniform(0, TAU) for _ in range(6)]
    jit = [r.uniform(-1, 1) for _ in range(64)]

    def fn(a, k, rad, h):
        n = 1 + amp * (0.13 * math.sin(3 * a + p[0]) + 0.07 * math.sin(5 * a + p[1]) + 0.04 * math.sin(9 * a + p[2]) + 0.025 * jit[(k * 7 + int(a * 6)) % 64])
        return n, 0.0
    return fn


def rock(cx, cz, r, top, seed, m=None, base=-3.2, col=True, squash=1.0, sx=1.0, sz=1.0, mtop=None):
    """A rock with a flat walkable top (organic outline). Returns the collider radius."""
    m = m or MAT['rock']
    fn = noise_fn(seed)
    H = top - base
    prof = [(1.12, base), (1.08, base + H * 0.35), (1.02, top - min(1.2, H * 0.4)), (0.97, top - 0.45), (0.9, top - 0.14), (0.82, top - 0.02), (0.0, top)]
    prof = [(rr * r, hh) for rr, hh in prof]
    o = lathe2(prof, (0, 0, 0), m, seg=18, fn=fn)
    tf(o, (cx, 0, cz), s=(sx, 1, sz))
    if col:
        rc = 0.84 * r * min(sx, sz)
        K.col_cyl((cx, base, cz), rc, top - base)
        return rc
    return 0


def ring_cols(c, y0, y1, r_in, r_out, n=24, skip=None):
    """A round wall as axis-aligned boxes around centre c=(x, z). skip(angle) -> True leaves a gap."""
    rm = (r_in + r_out) / 2
    half = max((r_out - r_in) / 2, rm * math.sin(PI / n) * 1.05)
    for i in range(n):
        a = TAU * (i + 0.5) / n
        if skip and skip(a):
            continue
        x, z = c[0] + math.cos(a) * rm, c[1] + math.sin(a) * rm
        K.col_box((x - half, y0, z - half), (x + half, y1, z + half))


def wall_inv(mn, mx):
    K.col_box(mn, mx, cam=0)




def tube(points, r, m=None, seg=6, col=None, dyn=None, name=None, closed=False, res=3):
    """K.tube with a low curve resolution (keeps the triangle budget sane)."""
    cu = bpy.data.curves.new(name or 'tube', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    cu.bevel_resolution = max(0, seg // 4 - 1)
    cu.resolution_u = res
    cu.use_fill_caps = True
    sp = cu.splines.new('POLY' if len(points) < 3 else 'BEZIER')
    if sp.type == 'POLY':
        sp.points.add(len(points) - 1)
        for i, p in enumerate(points):
            sp.points[i].co = (*K.B(p), 1)
    else:
        sp.bezier_points.add(len(points) - 1)
        for i, p in enumerate(points):
            bp = sp.bezier_points[i]
            bp.co = K.B(p)
            bp.handle_left_type = bp.handle_right_type = 'AUTO'
    sp.use_cyclic_u = closed
    o = bpy.data.objects.new(cu.name, cu)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    for x in bpy.context.selected_objects:
        x.select_set(False)
    o.select_set(True)
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.object
    return K._finish_obj(o, m, col, dyn, smooth=True)


def text(s, pos, size, m=None, yaw=0.0, depth=0.05, align='CENTER', upright=True, dyn=None):
    """K.text with a coarse curve resolution."""
    cu = bpy.data.curves.new('txt', 'FONT')
    cu.body = s
    cu.size = size
    cu.extrude = depth / 2
    cu.resolution_u = 2
    cu.align_x = align
    cu.align_y = 'CENTER'
    o = bpy.data.objects.new(cu.name, cu)
    bpy.context.collection.objects.link(o)
    o.location = K.B(pos)
    o.rotation_euler = (math.pi / 2 if upright else 0, 0, yaw)
    bpy.context.view_layer.objects.active = o
    for x in bpy.context.selected_objects:
        x.select_set(False)
    o.select_set(True)
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.object
    K._apply(o)
    return K._finish_obj(o, m, None, dyn)


_kbox = K.box
def _box(size, pos, m=None, bevel=0.03, segments=2, **kw):
    return _kbox(size, pos, m, bevel=bevel, segments=segments, **kw)
K.box = _box


# ================================================================ materials (≤ 40)
MAT = {}
def M(name, *a, **k):
    MAT[name] = K.mat('b_' + name, *a, **k)
    return MAT[name]

M('sand', 0xe7cc9a, tex='beach_sand2', tile=7, rough=0.95)
M('sandwet', 0xa98a63, tex='beach_sand2', tile=6, rough=0.4, clearcoat=0.25)
M('castle', 0xd9b487, tex='beach_packed', tile=3.0, rough=1.0, normal=0.9)
M('water', 0x2b8fa3, tex='water', tile=9, rough=0.05, alpha=0.62, clearcoat=1.0)
M('towel_n', 0xffffff, tex='beach_towel_n', tile=11, rough=0.95)
M('towel_e', 0xffffff, tex='beach_towel_e', tile=11, rough=0.95)
M('canopy', 0x1e1a26, tex='fabric', tile=2.2, rough=0.8)
M('lace', 0xebe4f1, tex='fabric', tile=0.5, rough=0.9)
M('chrome', 0xd0d4db, tex='metal', tile=1.5, rough=0.22, metal=1.0)
M('blackm', 0x25222b, tex='metal', tile=1.5, rough=0.35, metal=0.7)
M('red', 0xc0283a, tex='plastic', tile=1, rough=0.35, clearcoat=0.4)
M('purple', 0x6b3aa0, tex='plastic', tile=1, rough=0.4, clearcoat=0.3)
M('white', 0xf2eee6, tex='plastic', tile=1, rough=0.45)
M('cooler', 0x2b8d9b, tex='plastic', tile=1.5, rough=0.4, clearcoat=0.3)
M('ice', 0xbfe9f7, tex='ice', tile=2, rough=0.06, alpha=0.8, clearcoat=1.0)
M('frost', 0xddeff5, tex='snow', tile=2.2, rough=0.7)
M('wood', 0x8e6a4a, tex='wood_planks', tile=3.4, rough=0.8)
M('stick', 0xdcbc8c, tex='wood_grain', tile=1.6, rough=0.65)
M('drift', 0xa49c92, tex='wood_grain', tile=2.2, rough=0.9)
M('rock', 0x7d756c, tex='beach_rock', tile=6, rough=0.9)
M('rockwet', 0x4a4440, tex='beach_rock', tile=5, rough=0.3, clearcoat=0.45)
M('weed', 0x4c6a2a, tex='lettuce', tile=1.2, rough=0.45, clearcoat=0.3)
M('shell', 0xf3e2cb, tex='beach_shell', tile=0.9, rough=0.45, clearcoat=0.3)
M('shellp', 0xe59a95, tex='beach_shell', tile=0.9, rough=0.45, clearcoat=0.3)
M('crab', 0xd2522b, tex='plastic', tile=0.8, rough=0.38, clearcoat=0.5)
M('eye', 0x0d0b10, rough=0.08, clearcoat=1.0)
M('glow', 0xffd690, emit=0xffc06a, emit_strength=4.0)
M('paper', 0xf1e8d4, tex='paper', tile=1.6)
M('waffle', 0xd49a55, tex='beach_waffle', tile=1.1, rough=0.7)
M('cherry', 0x5c1736, tex='noise', tile=0.8, rough=0.5, clearcoat=0.3)
M('lemon', 0xf1dc72, tex='noise', tile=0.8, rough=0.55, clearcoat=0.2)
M('pist', 0x9cc36a, tex='noise', tile=0.8, rough=0.55, clearcoat=0.2)
M('straw', 0xf095b0, tex='noise', tile=0.8, rough=0.55, clearcoat=0.2)
M('awning', 0xffffff, tex='beach_awning', tile=7, rough=0.8)
M('windbreak', 0xffffff, tex='beach_windbreak', tile=13, rough=0.85)
M('rope', 0xcbb487, tex='fabric', tile=0.4, rough=0.95)
M('paintw', 0xf1ece2, tex='plaster', tile=3, rough=0.6)
M('paintb', 0x26222c, tex='plaster', tile=3, rough=0.55)
M('mint', 0x9dd6c1, tex='wood_planks', tile=3.2, rough=0.6)
M('grass', 0xa1a45b, tex='grass', tile=2, rough=0.85)
M('glass', 0xd8eef2, rough=0.04, alpha=0.3, clearcoat=1.0)
M('sign', 0x2a1f38, tex='wood_grain', tile=1.2, rough=0.6)


# ================================================================ templates (built once, copied)
TEMPL = {}

def hide_templ(o):
    """Keep a template out of the export (removed before finish)."""
    if o in K._statics:
        K._statics.remove(o)
    TEMPL[o.name] = o
    return o


def cpy(t, pos, yaw=0.0, s=1.0, pitch=0.0, roll=0.0, m=None):
    """A real copy of a template mesh, transformed (game coords)."""
    n = t.copy()
    n.data = t.data.copy()
    bpy.context.collection.objects.link(n)
    n.matrix_world = Matrix.Identity(4)
    tf(n, pos, yaw, pitch, roll, s)
    if m is not None:
        n.data.materials.clear()
        n.data.materials.append(m)
    K._statics.append(n)
    return n


def make_scallop(size=1.0, m=None):
    m = m or MAT['shell']
    R, A = 6, 18
    verts, faces = [], []
    a0, a1 = -1.25, 1.25
    def top(i, j):
        rho = 0.1 + 0.9 * i / R
        a = a0 + (a1 - a0) * j / A
        rib = 0.035 * math.cos(a * 22) * rho
        edge = 1 + 0.05 * math.cos(a * 22) * (rho > 0.95)
        y = 0.24 * math.sqrt(max(0, 1 - rho ** 2)) + rib + 0.02
        return (math.sin(a) * rho * edge * size, y * size, math.cos(a) * rho * edge * size)
    for i in range(R + 1):
        for j in range(A + 1):
            verts.append(top(i, j))
    nb = len(verts)
    for i in range(R + 1):
        for j in range(A + 1):
            x, y, z = verts[i * (A + 1) + j]
            verts.append((x, 0.0, z))
    for i in range(R):
        for j in range(A):
            a, b, c, d = i * (A + 1) + j, (i + 1) * (A + 1) + j, (i + 1) * (A + 1) + j + 1, i * (A + 1) + j + 1
            faces.append((a, d, c, b))
            faces.append((nb + a, nb + b, nb + c, nb + d))
    for j in range(A):
        a, b = R * (A + 1) + j, R * (A + 1) + j + 1
        faces.append((a, b, nb + b, nb + a))
    o = K.poly_mesh(verts, faces, m, smooth=True)
    ear = K.extrude([(-0.42 * size, 0.0), (0.42 * size, 0.0), (0.3 * size, 0.24 * size), (-0.3 * size, 0.24 * size)], 0, 0.06 * size, m, bevel=0.01, col=None)
    tf(ear, (0, 0, -0.08 * size))
    return K.join([o, ear])


def make_cockle(size=1.0, m=None):
    m = m or MAT['shellp']
    prof = [(1.0, 0), (0.98, 0.18), (0.88, 0.42), (0.68, 0.62), (0.4, 0.76), (0.0, 0.8)]
    o = lathe2([(r * size, h * size) for r, h in prof], (0, 0, 0), m, seg=28, fn=lambda a, k, r, h: (1 + 0.07 * abs(math.sin(a * 9)), 0))
    tf(o, s=(1, 1, 1.18))
    return o


def make_snail(size=1.0, m=None):
    m = m or MAT['shell']
    prof = [(0.0, 0), (0.55, 0.02), (0.64, 0.3), (0.56, 0.75), (0.42, 1.2), (0.27, 1.6), (0.14, 1.95), (0.0, 2.2)]
    def fn(a, k, r, h):
        return 1 - 0.16 * (0.5 + 0.5 * math.sin(a + h / size * 9.0)), 0
    o = lathe2([(r * size, h * size) for r, h in prof], (0, 0, 0), m, seg=24, fn=fn)
    lip = K.torus(0.32 * size, 0.1 * size, (0.28 * size, 0.3 * size, 0.0), MAT['shellp'], seg=16, seg2=8, axis='x')
    return K.join([o, lip])


def star_outline(R, n=5, k=0.36, pts=30, rot=0.0):
    out = []
    for i in range(pts):
        a = TAU * i / pts + rot
        r = R * (k + (1 - k) * abs(math.cos(n * a / 2)) ** 1.6)
        out.append((math.sin(a) * r, math.cos(a) * r))
    return out


def make_starfish(size=1.0, m=None, bumps=True):
    m = m or MAT['crab']
    o = K.extrude(star_outline(size), 0, 0.22 * size, m, bevel=0.0, col=None, smooth=True)
    top = K.extrude(star_outline(size * 0.8, k=0.3), 0.22 * size, 0.08 * size, m, bevel=0.0, col=None, smooth=True)
    parts = [o, top]
    if bumps:
        for arm in range(5):
            a = TAU * arm / 5
            for t in (0.35, 0.65):
                parts.append(K.sphere(0.07 * size * (1.2 - t * 0.6), (math.sin(a) * size * t, 0.3 * size, math.cos(a) * size * t), MAT['shellp'], seg=6))
    return K.join(parts)


# -------------------------------------------------------------- enemies
def make_crab():
    parts = []
    shell = lathe2([(1.0, 0.0), (1.02, 0.18), (0.92, 0.42), (0.62, 0.6), (0.0, 0.68)], (0, 0, 0), MAT['crab'], seg=28,
                   fn=lambda a, k, r, h: (1 + 0.05 * math.sin(a * 6) * (k < 3), 0))
    tf(shell, (0, 0.55, 0), s=(1.0, 0.85, 0.72))
    parts.append(shell)
    belly = lathe2([(0.0, 0.0), (0.9, 0.02), (0.95, 0.15)], (0, 0, 0), MAT['shellp'], seg=24)
    tf(belly, (0, 0.42, 0), s=(1.0, 1.0, 0.7))
    parts.append(belly)
    for s in (-1, 1):
        # eye stalks
        parts.append(tube([(s * 0.25, 0.95, 0.42), (s * 0.3, 1.25, 0.5), (s * 0.33, 1.45, 0.48)], 0.05, MAT['crab'], seg=8))
        parts.append(K.sphere(0.13, (s * 0.33, 1.5, 0.48), MAT['eye'], seg=12))
        parts.append(K.sphere(0.045, (s * 0.36, 1.56, 0.59), MAT['white'], seg=8))
        # claws: arm + big pincer + finger
        parts.append(tube([(s * 0.7, 0.65, 0.35), (s * 1.05, 0.8, 0.75), (s * 0.85, 0.85, 1.05)], 0.1, MAT['crab'], seg=8))
        pin = lathe2([(0.0, 0.0), (0.24, 0.08), (0.3, 0.3), (0.24, 0.55), (0.0, 0.7)], (0, 0, 0), MAT['crab'], seg=14)
        tf(pin, (s * 0.8, 0.9, 1.05), pitch=-PI / 2 + 0.2, yaw=-s * 0.25)
        parts.append(pin)
        fin = lathe2([(0.0, 0.0), (0.1, 0.05), (0.09, 0.35), (0.0, 0.5)], (0, 0, 0), MAT['eye'], seg=10)
        tf(fin, (s * 0.92, 0.78, 1.25), pitch=-PI / 2 + 0.6, yaw=-s * 0.3)
        parts.append(fin)
        # legs (3 pairs, two segments each)
        for i, z in enumerate((0.2, -0.1, -0.38)):
            parts.append(tube([(s * 0.85, 0.55, z), (s * 1.35, 0.75, z - 0.05), (s * 1.6, 0.05, z - 0.1 - i * 0.05)], 0.065, MAT['crab'], seg=8))
    # a little grumpy mouth
    parts.append(K.box((0.36, 0.05, 0.05), (0, 0.72, 0.72), MAT['eye'], bevel=0.02, col=None))
    o = K.join(parts)
    K.origin_bottom(o)
    o.location = K.B((0, -200, 0))
    o.name = 'EN_crab'
    o['dyn'] = 1
    if o in K._statics:
        K._statics.remove(o)
    return o


def make_ant():
    parts = []
    body = MAT['eye']
    ab = lathe2([(0.0, 0.0), (0.35, 0.1), (0.48, 0.45), (0.4, 0.85), (0.0, 1.0)], (0, 0, 0), body, seg=18)
    tf(ab, (0, 0.75, -0.55), pitch=-PI / 2 + 0.35, s=(1, 1, 1))
    parts.append(ab)
    parts.append(K.sphere(0.24, (0, 0.85, 0.05), body, seg=14, scale=(1, 0.9, 1.3)))
    parts.append(K.sphere(0.3, (0, 1.05, 0.5), body, seg=16, scale=(1.05, 0.95, 1.0)))
    for s in (-1, 1):
        parts.append(K.sphere(0.1, (s * 0.17, 1.15, 0.74), MAT['white'], seg=10))
        parts.append(K.sphere(0.05, (s * 0.18, 1.16, 0.83), body, seg=8))
        parts.append(tube([(s * 0.1, 1.3, 0.6), (s * 0.3, 1.7, 0.7), (s * 0.45, 1.85, 1.0)], 0.025, body, seg=6))
        parts.append(K.sphere(0.05, (s * 0.45, 1.85, 1.0), body, seg=8))
        parts.append(tube([(s * 0.1, 0.9, 0.75), (s * 0.12, 0.85, 0.85), (s * 0.04, 0.82, 0.92)], 0.035, MAT['blackm'], seg=6))
        for z in (0.25, 0.05, -0.15):
            parts.append(tube([(s * 0.15, 0.85, z), (s * 0.6, 1.1, z + 0.1), (s * 0.85, 0.05, z + 0.2)], 0.04, body, seg=6))
    # carrying a sprinkle overhead (a stolen treasure)
    spr = K.cyl(0.13, 0.9, (0, 1.75, 0.2), MAT['straw'], seg=12, bevel=0.1, axis='x', col=None)
    parts.append(spr)
    o = K.join(parts)
    K.origin_bottom(o)
    o.location = K.B((6, -200, 0))
    o.name = 'EN_ant'
    o['dyn'] = 1
    if o in K._statics:
        K._statics.remove(o)
    return o


def make_gull(dyn=True):
    parts = []
    body = K.sphere(0.6, (0, 1.1, 0), MAT['white'], seg=18, scale=(0.75, 0.7, 1.25))
    parts.append(body)
    parts.append(K.sphere(0.36, (0, 1.75, 0.6), MAT['white'], seg=16))
    beak = lathe2([(0.0, 0.0), (0.1, 0.02), (0.07, 0.3), (0.0, 0.42)], (0, 0, 0), MAT['lemon'], seg=10)
    tf(beak, (0, 1.68, 0.88), pitch=-PI / 2 + 0.15)
    parts.append(beak)
    parts.append(K.sphere(0.04, (0, 1.6, 1.15), MAT['red'], seg=8))
    for s in (-1, 1):
        parts.append(K.sphere(0.07, (s * 0.2, 1.85, 0.82), MAT['eye'], seg=10))
        wing = K.extrude([(0, 0.6), (0.08, -0.2), (0.02, -1.05), (-0.04, -0.2)], 0, 0.5, MAT['paintb'], bevel=0.04, col=None, smooth=True)
        tf(wing, (s * 0.42, 0.95, 0.1), roll=s * 0.25)
        parts.append(wing)
        parts.append(tube([(s * 0.18, 0.8, 0.0), (s * 0.2, 0.4, 0.05), (s * 0.2, 0.05, 0.1)], 0.04, MAT['lemon'], seg=6))
        foot = K.extrude([(s * 0.2 - 0.14, 0.32), (s * 0.2 + 0.14, 0.32), (s * 0.2, 0.0)], 0, 0.04, MAT['lemon'], bevel=0.01, col=None)
        parts.append(foot)
    tail = K.extrude([(-0.25, -0.6), (0.25, -0.6), (0.0, -1.3)], 0, 0.12, MAT['paintb'], bevel=0.03, col=None)
    tf(tail, (0, 1.05, 0), pitch=0.15)
    parts.append(tail)
    o = K.join(parts)
    K.origin_bottom(o)
    if dyn:
        o.location = K.B((12, -200, 0))
        o.name = 'EN_gull'
        o['dyn'] = 1
        if o in K._statics:
            K._statics.remove(o)
    return o


# -------------------------------------------------------------- little props
def make_lantern():
    """Checkpoint lantern: a storm lantern on a driftwood stake."""
    parts = []
    parts.append(K.cyl(0.06, 1.2, (0, 0, 0), MAT['drift'], seg=8, col=None))
    parts.append(K.cyl(0.26, 0.08, (0, 1.2, 0), MAT['blackm'], seg=16, col=None))
    parts.append(lathe2([(0.2, 0), (0.24, 0.1), (0.25, 0.35), (0.2, 0.5)], (0, 1.28, 0), MAT['glow'], seg=16))
    for a in range(4):
        x, z = math.cos(a * PI / 2) * 0.25, math.sin(a * PI / 2) * 0.25
        parts.append(tube([(x, 1.28, z), (x * 1.02, 1.78, z * 1.02)], 0.018, MAT['blackm'], seg=6))
    parts.append(lathe2([(0.28, 0), (0.22, 0.12), (0.06, 0.24), (0.0, 0.26)], (0, 1.78, 0), MAT['blackm'], seg=16))
    parts.append(K.torus(0.12, 0.018, (0, 2.12, 0), MAT['blackm'], seg=16, seg2=6, axis='z'))
    return K.join(parts)


def make_grass_tuft():
    parts = []
    r = random.Random(5)
    for i in range(6):
        a = TAU * i / 6 + r.uniform(-0.2, 0.2)
        h = r.uniform(1.4, 2.6)
        b = lathe2([(0.07, 0), (0.05, h * 0.5), (0.0, h)], (0, 0, 0), MAT['grass'], seg=4, smooth=False)
        tf(b, (math.cos(a) * 0.15, 0, math.sin(a) * 0.15), yaw=a, roll=r.uniform(0.15, 0.45) * (1 if i % 2 else -1), pitch=r.uniform(-0.3, 0.3))
        parts.append(b)
    return K.join(parts)


def make_pebble(seed):
    r = random.Random(seed)
    return K.sphere(1.0, (0, 0, 0), MAT['rock'], seg=8, scale=(r.uniform(0.8, 1.2), r.uniform(0.35, 0.55), r.uniform(0.7, 1.0)))


def make_barnacle():
    return lathe2([(0.32, 0), (0.27, 0.18), (0.15, 0.3), (0.1, 0.26), (0.0, 0.2)], (0, 0, 0), MAT['drift'], seg=7, smooth=False)


def make_mussel():
    o = K.sphere(1.0, (0, 0, 0), MAT['eye'], seg=6, scale=(0.22, 0.13, 0.5))
    return o


def make_weed(seed, h=2.0):
    r = random.Random(seed)
    pts = [(0, 0, 0)]
    for i in range(1, 6):
        pts.append((r.uniform(-0.25, 0.25) * i * 0.3, h * i / 5, r.uniform(-0.25, 0.25) * i * 0.3))
    return tube(pts, 0.08, MAT['weed'], seg=6)


def make_anemone():
    parts = [lathe2([(0.35, 0), (0.3, 0.4), (0.38, 0.55), (0.0, 0.5)], (0, 0, 0), MAT['shellp'], seg=14)]
    for i in range(10):
        a = TAU * i / 10
        t = lathe2([(0.06, 0), (0.0, 0.45)], (0, 0, 0), MAT['straw'], seg=5)
        tf(t, (math.cos(a) * 0.28, 0.5, math.sin(a) * 0.28), yaw=-a, roll=0.5)
        parts.append(t)
    return K.join(parts)


def make_urchin():
    parts = [K.sphere(0.35, (0, 0.25, 0), MAT['cherry'], seg=12, scale=(1, 0.75, 1))]
    r = random.Random(3)
    for i in range(16):
        a, e = r.uniform(0, TAU), r.uniform(0.1, 1.2)
        sp = lathe2([(0.04, 0), (0.0, 0.5)], (0, 0, 0), MAT['cherry'], seg=4, smooth=False)
        tf(sp, (0, 0.25, 0), yaw=a, pitch=-(PI / 2 - e))
        parts.append(sp)
    return K.join(parts)


def make_footprint(left=True):
    s = -1 if left else 1
    pts = []
    for i in range(18):
        a = TAU * i / 18
        w = 0.48 if math.sin(a) > 0 else 0.42
        pts.append((math.cos(a) * w * (1 + 0.15 * math.sin(a)), math.sin(a) * 1.25))
    o = K.extrude(pts, 0.0, 0.025, MAT['sandwet'], bevel=0.0, col=None)
    toes = []
    for i, (x, z) in enumerate([(-0.3, 1.45), (-0.08, 1.55), (0.12, 1.52), (0.3, 1.42), (0.44, 1.25)]):
        toes.append(K.cyl(0.12 - i * 0.012, 0.025, (x * s, 0.0, -z), MAT['sandwet'], seg=8, col=None))
    return K.join([o] + toes)


print('templates…')
T_scallop = hide_templ(make_scallop(1.0))
T_cockle = hide_templ(make_cockle(0.8))
T_snail = hide_templ(make_snail(0.6))
T_star = hide_templ(make_starfish(1.0))
T_lantern = hide_templ(make_lantern())
T_tuft = hide_templ(make_grass_tuft())
T_pebbles = [hide_templ(make_pebble(i)) for i in range(4)]
T_barn = hide_templ(make_barnacle())
T_mussel = hide_templ(make_mussel())
T_weeds = [hide_templ(make_weed(i)) for i in range(3)]
T_anem = hide_templ(make_anemone())
T_urchin = hide_templ(make_urchin())
T_footL = hide_templ(make_footprint(True))
T_footR = hide_templ(make_footprint(False))
T_gull = hide_templ(make_gull(dyn=False))
EN_crab = make_crab()
EN_ant = make_ant()
EN_gull = make_gull()

CPS = {}
def checkpoint(name, pos, lamp_off=(1.6, 0, 0)):
    """Marker cp_<name> + a lantern (dyn lamp_<name>) next to it."""
    K.marker('cp_' + name, pos)
    lp = (pos[0] + lamp_off[0], pos[1] + lamp_off[1], pos[2] + lamp_off[2])
    n = T_lantern.copy()
    n.data = T_lantern.data
    bpy.context.collection.objects.link(n)
    n.location = K.B(lp)
    n.name = 'lamp_' + name
    n['dyn'] = 1
    CPS[name] = pos


def scatter_on(templ, n, xr, zr, y, seed, s=(0.6, 1.4), avoid=None, m=None, yfn=None):
    r = random.Random(seed)
    out = 0
    tries = 0
    while out < n and tries < n * 30:
        tries += 1
        x, z = r.uniform(*xr), r.uniform(*zr)
        if avoid and avoid(x, z):
            continue
        yy = yfn(x, z) if yfn else y
        cpy(templ, (x, yy, z), yaw=r.uniform(0, TAU), s=r.uniform(*s), m=m)
        out += 1


# ================================================================ GROUND, SEA, BOUNDARIES
print('ground…')
SAND, WET, WATER = MAT['sand'], MAT['sandwet'], MAT['water']
# dry sand: three big slabs (the tide-pool basin and the castle moat are holes in between)
K.slab((-70, -4, -44), (38, 0, 40), SAND, bevel=0.0)                  # A1/A2
K.slab((-70, -4, -100), (-12, 0, -44), SAND, bevel=0.0)               # under the cliff
K.slab((-70, -4, -116), (38, 0, -100), SAND, bevel=0.0)               # in front of the castle
K.slab((-70, -4, -160), (-6, 0, -116), SAND, bevel=0.0)               # left of the castle (blocked by beach chairs)
K.slab((-70, -4, -206), (38, 0, -160), SAND, bevel=0.0)               # ice cream stand
# wet sand sloping into the sea along the right-hand shore (z 40 .. -206)
for z0, z1 in ((-44, 40), (-206, -100)):
    o = K.poly_mesh([(38, 0, z0), (38, 0, z1), (50, -1.6, z1), (50, -1.6, z0)], [(0, 1, 2, 3)], WET)
    K.col_ramp((38, -1.6, z0), (50, 0, z1), axis='x', up=-1)
# the sea: one big water sheet, a sandy floor below, and the kill volume
K.plane((900, 900), (60, -0.6, -300), WATER, dyn='sea')
K.slab((-200, -6, -700), (400, -3.0, 200), WET, bevel=0.0, col=None, dyn='seafloor')
K.col_box((38, -12, -800), (500, -1.0, 200), kill=1, cam=0)
K.col_box((-300, -12, -800), (500, -1.0, -206), kill=1, cam=0)
# surf: a soft foam ribbon along the shoreline
def foam_line(x0, z0, z1, seed):
    r = random.Random(seed)
    pts = []
    z = z0
    while z > z1:
        pts.append((x0 + r.uniform(-0.8, 0.8) + math.sin(z * 0.11) * 1.2, -0.55, z))
        z -= 6
    tube(pts, 0.18, MAT['lace'], seg=6)
foam_line(44.5, 40, -44, 1)
foam_line(46.5, 40, -44, 2)
foam_line(44.5, -100, -206, 3)
# boundaries: dunes + fence on the left, invisible walls everywhere
wall_inv((-38, -5, -460), (-34, 80, 40))
wall_inv((-40, -5, 30), (60, 80, 34))
wall_inv((44.5, -5, -206), (48, 80, 40))
wall_inv((-38, -5, -400), (-14, 80, -206))           # behind the stand: sea on both sides of the pier
wall_inv((38, -5, -400), (60, 80, -206))
# dune bank along the left edge with marram grass and a slatted sand fence
K.poly_mesh([(-34, 0, 40), (-34, 0, -44), (-46, 7, -44), (-46, 7, 40)], [(0, 1, 2, 3)], SAND)
K.poly_mesh([(-34, 0, -100), (-34, 0, -206), (-46, 7, -206), (-46, 7, -100)], [(0, 1, 2, 3)], SAND)
for z0, z1 in ((38, -42), (-102, -204)):
    z = z0
    while z > z1:
        h = 3.2 + math.sin(z * 0.7) * 0.4
        K.box((0.55, h, 0.18), (-33.4, h / 2 - 0.3, z), MAT['drift'], bevel=0.0, col=None, yaw=0.04 * math.sin(z))
        z -= 0.95
    tube([(-33.3, 2.2, z0), (-33.3, 2.3, (z0 + z1) / 2), (-33.3, 2.2, z1)], 0.05, MAT['blackm'], seg=6)
    tube([(-33.3, 0.8, z0), (-33.3, 0.85, (z0 + z1) / 2), (-33.3, 0.8, z1)], 0.05, MAT['blackm'], seg=6)
scatter_on(T_tuft, 40, (-45, -35), (-42, 38), 0, 21, s=(1.0, 2.2), yfn=lambda x, z: (-34 - x) * 7 / 12)
scatter_on(T_tuft, 34, (-45, -35), (-204, -102), 0, 22, s=(1.0, 2.2), yfn=lambda x, z: (-34 - x) * 7 / 12)


# ================================================================ A1  TOWEL CAMP
print('A1 towel camp…')
K.marker('spawn_nico', (4.5, 0.12, 9.0), PI)
K.marker('spawn_eileen', (-7.5, 0.12, 9.0), PI)
checkpoint('start', (-1.5, 0.12, 7.0), (0, 0, 3.5))
# towels (Nico: black punk stripes, Eileen: aubergine moons) with fringed ends
K.slab((-1, 0, -6), (10, 0.12, 14), MAT['towel_n'], bevel=0.04)
K.slab((-13, 0, -5), (-2, 0.12, 15), MAT['towel_e'], bevel=0.04)
for (x0, x1, za, zb, m) in ((-1, 10, -6, 14, MAT['red']), (-13, -2, -5, 15, MAT['lace'])):
    for zz, d in ((za, -1), (zb, 1)):
        x = x0 + 0.3
        while x < x1:
            tube([(x, 0.06, zz), (x + 0.05, 0.04, zz + d * 0.45), (x - 0.04, 0.02, zz + d * 0.75)], 0.05, m, seg=4)
            x += 0.42
# a soft fold where Eileen's towel was kicked up
K.cyl(0.35, 10.6, (-7.5, 0.12, -4.6), MAT['towel_e'], seg=10, axis='x', col=None)

# the umbrella: black canopy with a lace valance, chrome ribs, a little bat finial
UX, UZ = -1.5, -8.0
K.cyl(0.24, 18.5, (UX, 0, UZ), MAT['blackm'], seg=16)
K.cyl(0.42, 0.6, (UX, 7.0, UZ), MAT['chrome'], seg=16, col=None)            # the tilt joint
K.cyl(0.5, 1.4, (UX, 0, UZ), MAT['blackm'], r2=0.25, seg=16, col=None)       # base collar dug into the sand
CAN_R, CAN_Y = 11.5, 16.0
canopy = lathe2([(0.0, 3.0), (1.2, 2.85), (4.0, 2.1), (7.5, 1.0), (10.6, 0.15), (CAN_R, 0.0)], (UX, CAN_Y, UZ), MAT['canopy'], seg=32,
                fn=lambda a, k, r, h: (1.0 - 0.035 * (k >= 3) * (1 - abs(math.cos(a * 4))), -0.25 * (k >= 4) * abs(math.sin(a * 4))))
val = lathe2([(CAN_R * 1.0, 0.0), (CAN_R * 1.01, -0.6), (CAN_R * 1.02, -1.2)], (UX, CAN_Y, UZ), MAT['lace'], seg=64, cap=False,
             fn=lambda a, k, r, h: (1.0, -0.25 * abs(math.sin(a * 4)) - (0.35 * abs(math.sin(a * 32)) if k == 2 else 0)))
for i in range(8):
    a = TAU * i / 8 + PI / 8
    pts = []
    for t in (0.0, 0.35, 0.7, 1.0):
        rr = 1.0 + t * (CAN_R - 1.0)
        pts.append((UX + math.cos(a) * rr, CAN_Y + 2.85 - t * 2.95 - 0.15 - 0.25 * t * t, UZ - math.sin(a) * rr))
    tube(pts, 0.09, MAT['chrome'], seg=6)
    K.sphere(0.2, pts[-1], MAT['chrome'], seg=8)
    tube([(UX, CAN_Y - 2.5, UZ), (UX + math.cos(a) * 4.5, CAN_Y + 0.9, UZ - math.sin(a) * 4.5)], 0.05, MAT['chrome'], seg=5)
K.cyl(0.35, 0.8, (UX, CAN_Y + 2.9, UZ), MAT['blackm'], seg=12, col=None)
bat = K.extrude([(-1.3, 0.0), (-0.9, 0.35), (-0.5, 0.15), (-0.2, 0.45), (0.0, 0.25), (0.2, 0.45), (0.5, 0.15), (0.9, 0.35), (1.3, 0.0), (0.7, -0.15), (0.3, -0.05), (0.0, -0.35), (-0.3, -0.05), (-0.7, -0.15)], 0, 0.12, MAT['blackm'], bevel=0.02, col=None)
tf(bat, (UX, CAN_Y + 4.1, UZ), pitch=PI / 2)

# sunglasses on Eileen's towel (cat-eye), a paperback tent on Nico's towel, a phone, earbuds case
def sunglasses(x, z, yaw):
    parts = []
    for s in (-1, 1):
        rim = K.torus(0.62, 0.07, (s * 0.72, 0.0, 0.0), MAT['eye'], seg=24, seg2=6, axis='z')
        tf(rim, s=(1.0, 0.8, 1.0))
        parts.append(rim)
        lens = K.cyl(0.6, 0.04, (s * 0.72, 0.0, 0.0), MAT['purple'], seg=24, axis='z', col=None)
        tf(lens, s=(1.0, 0.8, 1.0))
        parts.append(lens)
        parts.append(tube([(s * 1.32, 0.25, 0.0), (s * 1.42, 0.3, -1.2), (s * 1.38, 0.1, -2.3)], 0.06, MAT['eye'], seg=6))
    parts.append(tube([(-0.12, 0.28, 0.0), (0.0, 0.36, 0.0), (0.12, 0.28, 0.0)], 0.06, MAT['eye'], seg=6))
    o = K.join(parts)
    tf(o, (x, 0.12, z), yaw=yaw, pitch=-1.25)
    return o
sunglasses(-5.5, -1.0, 0.4)
# paperback tent: walkable covers
K.box((2.6, 0.12, 3.6), (5.3, 0.75, -2.2), MAT['sign'], bevel=0.03, col=None, yaw=0)
bk1 = K.box((1.6, 0.14, 3.6), (0, 0, 0), MAT['purple'], bevel=0.03, col=None)
tf(bk1, (4.55, 0.68, -2.2), roll=0.72)
bk2 = K.box((1.6, 0.14, 3.6), (0, 0, 0), MAT['purple'], bevel=0.03, col=None)
tf(bk2, (6.05, 0.68, -2.2), roll=-0.72)
K.box((2.2, 0.9, 3.4), (5.3, 0.55, -2.2), MAT['paper'], bevel=0.05, col=None)
K.col_ramp((3.85, 0.12, -4.0), (5.3, 1.25, -0.4), axis='x', up=1)
K.col_ramp((5.3, 0.12, -4.0), (6.75, 1.25, -0.4), axis='x', up=-1)
text('GRAVE MATTERS', (5.3, 1.33, -2.2), 0.32, MAT['lace'], depth=0.02, upright=False)
# phone face up with a glowing photo
K.box((0.8, 0.09, 1.6), (1.6, 0.17, -3.6), MAT['eye'], bevel=0.1, col=None, yaw=0.3)
K.plane((0.68, 1.42), (1.6, 0.225, -3.6), MAT['glow'], yaw=0.3)
# water bottle lying on Nico's towel
wb = lathe2([(0.0, 0.0), (0.55, 0.0), (0.58, 0.2), (0.58, 2.6), (0.4, 3.1), (0.22, 3.3), (0.22, 3.55), (0.0, 3.55)], (0, 0, 0), MAT['glass'], seg=20)
tf(wb, (7.5, 0.7, 6.5), roll=-PI / 2, yaw=0.5)
cap = K.cyl(0.26, 0.4, (0, 3.5, 0), MAT['purple'], seg=14, col=None)
tf(cap, (7.5, 0.7, 6.5), roll=-PI / 2, yaw=0.5)
K.col_box((6.0, 0.0, 5.3), (9.6, 1.2, 7.9))

# flip-flops (two pairs): rubber sole, top layer, toe-post straps
def flipflop(x, z, yaw, sole, top, strap, flip=False):
    out = []
    for i in range(24):
        a = TAU * i / 24
        w = 0.62 if math.sin(a) > 0 else 0.52
        out.append((math.cos(a) * w * (1.0 + 0.12 * math.sin(a)), math.sin(a) * 1.45))
    pts = [(px * (-1 if flip else 1), pz) for px, pz in out]
    c, s = math.cos(yaw), math.sin(yaw)
    rot = lambda p: (x + p[0] * c + p[1] * s, z - p[0] * s + p[1] * c)
    o1 = K.extrude([rot(p) for p in pts], 0.0, 0.28, sole, bevel=0.08, col=None)
    o2 = K.extrude([rot((p[0] * 0.95, p[1] * 0.97)) for p in pts], 0.28, 0.12, top, bevel=0.05, col=None)
    post = rot((0.05, -0.95))
    l, r = rot((-0.55, 0.05)), rot((0.55, 0.05))
    tube([(l[0], 0.4, l[1]), (post[0] * 0.5 + l[0] * 0.5, 0.95, post[1] * 0.5 + l[1] * 0.5), (post[0], 0.42, post[1])], 0.12, strap, seg=8)
    tube([(r[0], 0.4, r[1]), (post[0] * 0.5 + r[0] * 0.5, 0.95, post[1] * 0.5 + r[1] * 0.5), (post[0], 0.42, post[1])], 0.12, strap, seg=8)
    K.sphere(0.16, (post[0], 0.45, post[1]), strap, seg=10)
    xs = [rot(p)[0] for p in pts]
    zs = [rot(p)[1] for p in pts]
    K.col_box((min(xs) + 0.25, 0, min(zs) + 0.25), (max(xs) - 0.25, 0.4, max(zs) - 0.25))
flipflop(13.5, 5.5, 0.3, MAT['eye'], MAT['paintb'], MAT['red'])
flipflop(15.8, 8.4, 0.1, MAT['eye'], MAT['paintb'], MAT['red'], flip=True)
flipflop(-18.5, 11.0, -0.4, MAT['purple'], MAT['eye'], MAT['purple'])
flipflop(-16.0, 13.8, -0.15, MAT['purple'], MAT['eye'], MAT['purple'], flip=True)

# beach bag: black tote with a purple bat, rope handles, a magazine peeking out
K.box((5.2, 4.4, 2.4), (-19.5, 2.2, 1.5), MAT['canopy'], bevel=0.6, yaw=0.0)
K.box((5.3, 0.5, 2.5), (-19.5, 4.3, 1.5), MAT['blackm'], bevel=0.2, col=None)
for s in (-1, 1):
    tube([(-19.5 + s * 1.5, 4.3, 1.5 + s * 0.6), (-19.5 + s * 0.9, 6.6, 1.5 + s * 0.6), (-19.5 - s * 0.2, 6.8, 1.5 + s * 0.6), (-19.5 - s * 1.1, 4.3, 1.5 + s * 0.6)], 0.14, MAT['rope'], seg=8)
bat2 = K.extrude([(-1.3, 0.0), (-0.9, 0.35), (-0.5, 0.15), (-0.2, 0.45), (0.0, 0.25), (0.2, 0.45), (0.5, 0.15), (0.9, 0.35), (1.3, 0.0), (0.7, -0.15), (0.3, -0.05), (0.0, -0.35), (-0.3, -0.05), (-0.7, -0.15)], 0, 0.08, MAT['purple'], bevel=0.02, col=None)
tf(bat2, (-19.5, 2.4, 2.72), pitch=PI / 2, s=1.2)
mag = K.box((2.6, 3.2, 0.12), (0, 0, 0), MAT['paper'], bevel=0.02, col=None)
tf(mag, (-20.3, 4.6, 1.2), roll=0.2)
text('ROCK', (-20.0, 5.6, 1.29), 0.45, MAT['red'], depth=0.02)

# sunscreen bottle lying in the sand (SPF 50), cap off next to it
sb = lathe2([(0.0, 0.0), (1.05, 0.0), (1.2, 0.3), (1.2, 4.0), (0.9, 4.6), (0.55, 4.9), (0.55, 5.4), (0.0, 5.4)], (0, 0, 0), MAT['white'], seg=24)
tf(sb, (16.0, 1.15, -4.0), roll=-PI / 2)
lab = lathe2([(1.22, 0.9), (1.22, 3.4)], (0, 0, 0), MAT['lemon'], seg=24, cap=False)
tf(lab, (16.0, 1.15, -4.0), roll=-PI / 2)
text('SPF 50', (18.4, 1.15, -2.75), 0.55, MAT['red'], depth=0.04)
K.cyl(0.62, 0.9, (22.5, 0.0, -2.0), MAT['lemon'], seg=16, col=None)
K.col_box((16.0, 0, -5.1), (21.2, 2.2, -2.9))
# squeezed-out blob of sunscreen (glossy)
K.sphere(0.8, (22.0, 0.1, -4.4), MAT['white'], seg=12, scale=(1.6, 0.25, 1.0))

# the sand-bucket tower (Nico bonks it: photo #1 inside) + the red bucket and spade
def bucket_tower(dyn=None):
    parts = [lathe2([(2.4, 0.0), (2.3, 0.4), (2.0, 3.2), (2.05, 3.5), (2.0, 3.5)], (0, 0, 0), MAT['castle'], seg=28,
                    fn=lambda a, k, r, h: (1.0 + 0.02 * math.sin(a * 7), 0.0))]
    for i in range(8):
        a = TAU * i / 8
        parts.append(K.box((0.8, 0.8, 0.9), (math.cos(a) * 1.75, 3.85, math.sin(a) * 1.75), MAT['castle'], bevel=0.2, col=None, yaw=-a))
    parts.append(K.cyl(1.6, 0.4, (0, 3.2, 0), MAT['castle'], seg=20, col=None))
    sh = T_scallop.copy(); sh.data = T_scallop.data.copy(); bpy.context.collection.objects.link(sh); sh.matrix_world = Matrix.Identity(4)
    tf(sh, (0, 1.8, 2.25), pitch=PI / 2 - 0.1, s=0.5)
    K._statics.append(sh)
    parts.append(sh)
    for y in (1.0, 2.1):
        parts.append(K.torus(2.25 - y * 0.08, 0.08, (0, y, 0), MAT['castle'], seg=28, seg2=5))
    return K.join(parts, dyn=dyn)
bt = bucket_tower('bucket_tower')
tf(bt, (-25.0, 0, -6.0))
K.marker('photo1', (-25.0, 1.2, -6.0))
bk = lathe2([(0.0, 0.0), (1.8, 0.0), (1.85, 0.2), (2.3, 3.2), (2.42, 3.4), (2.3, 3.4)], (0, 0, 0), MAT['red'], seg=24, cap=True)
tf(bk, (-19.0, 2.3, -12.0), roll=PI / 2 - 0.08, yaw=0.6)
K.col_box((-22.6, 0, -14.6), (-17.4, 4.6, -9.4))
hand = tube([(-2.3, 3.2, 0), (-2.6, 2.0, 1.8), (-2.3, 0.8, 2.4)], 0.07, MAT['eye'], seg=6)
tf(hand, (-19.0, 0, -12.0), yaw=0.6)
sp = K.box((2.0, 0.1, 2.6), (0, 0, 0), MAT['lemon'], bevel=0.15, col=None)
tf(sp, (-27.5, 0.6, -12.0), yaw=0.8, pitch=0.25)
sph = K.cyl(0.18, 5.0, (0, 0, 0), MAT['lemon'], seg=10, axis='z', col=None)
tf(sph, (-26.3, 1.05, -14.4), yaw=0.8, pitch=0.25)
# starfish sand mould
st = cpy(T_star, (-14.0, 0.0, -10.0), yaw=0.3, s=1.6, m=MAT['purple'])

# giant footprints wandering towards the sea (the "real" people of this world)
for i in range(9):
    z = 22 - i * 7.0
    x = 26 + math.sin(i * 0.8) * 2.5 + (1.3 if i % 2 else -1.3)
    cpy(T_footL if i % 2 == 0 else T_footR, (x, 0.005, z), yaw=0.08 * math.sin(i))
scatter_on(T_scallop, 18, (-30, 42), (-18, 28), 0.0, 31, s=(0.35, 0.7), avoid=lambda x, z: (-14 < x < 11 and -7 < z < 16) or (5 < x < 25 and z < -14))
scatter_on(T_cockle, 16, (-30, 42), (-18, 28), 0.0, 32, s=(0.35, 0.6), avoid=lambda x, z: (-14 < x < 11 and -7 < z < 16) or (5 < x < 25 and z < -14))
scatter_on(T_pebbles[0], 20, (-30, 42), (-18, 28), 0.0, 33, s=(0.2, 0.45), avoid=lambda x, z: (-14 < x < 11 and -7 < z < 16))
scatter_on(T_pebbles[1], 20, (-30, 42), (-18, 28), 0.0, 34, s=(0.2, 0.45), avoid=lambda x, z: (-14 < x < 11 and -7 < z < 16))
# a dried strand of seaweed and a crab moult
for i, (x, z) in enumerate(((30, 8), (34, -6), (-28, 20))):
    tube([(x, 0.1, z), (x + 1.5, 0.12, z - 1.2), (x + 3.0, 0.1, z - 0.6), (x + 4.5, 0.12, z - 1.8)], 0.15, MAT['weed'], seg=6)

# the windbreak (Windschutz): striped canvas on wooden poles, guy ropes, pegs
def windbreak(x0, x1, z):
    K.box((x1 - x0, 12.0, 0.18), ((x0 + x1) / 2, 6.0, z), MAT['windbreak'], bevel=0.04)
    x = x0
    while x <= x1 + 0.01:
        K.cyl(0.32, 13.2, (x, -0.5, z + 0.3), MAT['stick'], seg=10, col=None)
        K.cyl(0.32, 0.6, (x, 12.7, z + 0.3), MAT['stick'], r2=0.05, seg=10, col=None)
        tube([(x, 11.5, z + 0.3), (x - 0.3, 6.0, z - 4.0), (x - 0.4, 0.2, z - 7.5)], 0.05, MAT['rope'], seg=5)
        K.box((0.25, 1.2, 0.25), (x - 0.4, 0.5, z - 7.5), MAT['red'], bevel=0.05, col=None)
        x += 4.4
    wall_inv((x0, 0, z - 0.4), (x1, 80, z + 0.4))
windbreak(-34, 5.6, -20.0)
windbreak(24.4, 44.5, -20.0)


# ================================================================ A2  THE COOLER
print('A2 cooler…')
CX0, CX1, CZ0, CZ1, CH = 6.0, 24.0, -39.0, -20.0, 8.0
WT, FLOOR = 0.8, 1.6
COOL, WHITE = MAT['cooler'], MAT['white']
# shell: walls (rounded), bottom with feet
K.slab((CX0, 0, CZ1 - WT), (CX1, CH, CZ1), COOL, bevel=0.3)                    # front
K.slab((CX0, 0, CZ0), (CX1, CH, CZ0 + WT), COOL, bevel=0.3)                    # back
K.slab((CX0, 0, CZ0 + WT), (CX0 + WT, CH, CZ1 - WT), COOL, bevel=0.3)          # left
K.slab((CX1 - WT, 0, CZ0 + WT), (CX1, CH, CZ1 - WT), COOL, bevel=0.3)          # right
# white rim band and a moulded stripe
for y in (CH - 0.35,):
    K.slab((CX0 - 0.05, y - 0.3, CZ1 - 0.1), (CX1 + 0.05, y, CZ1 + 0.06), WHITE, bevel=0.1, col=None)
    K.slab((CX0 - 0.05, y - 0.3, CZ0 - 0.06), (CX1 + 0.05, y, CZ0 + 0.1), WHITE, bevel=0.1, col=None)
K.slab((CX0 - 0.06, 1.2, CZ1 - 0.1), (CX1 + 0.06, 1.6, CZ1 + 0.08), WHITE, bevel=0.1, col=None)
for x in (CX0 + 0.8, CX1 - 0.8):
    for z in (CZ1 - 0.8, CZ0 + 0.8):
        K.cyl(0.7, 0.25, (x, -0.1, z), MAT['eye'], seg=14, col=None)
text('CHILL BOX', (15.0, 3.8, CZ1 + 0.06), 1.5, WHITE, depth=0.12)
text('keeps it cold. mostly.', (15.0, 2.6, CZ1 + 0.06), 0.42, WHITE, depth=0.06)
# drain plug on the right side, hinges on the left side
K.cyl(0.45, 0.35, (CX1 + 0.15, 1.0, -30.0), MAT['red'], seg=16, axis='x', col=None)
for z in (-36.5, -29.5, -22.5):
    K.cyl(0.32, 2.2, (CX0 - 0.12, 8.2, z), WHITE, seg=12, axis='z', col=None)
# floor (front and back) and the meltwater trench between
TR0, TR1 = -32.0, -25.6
FRO = MAT['frost']
K.slab((CX0 + WT, 0, TR1), (CX1 - WT, FLOOR, CZ1 - WT), FRO, bevel=0.05)
K.slab((CX0 + WT, 0, CZ0 + WT), (CX1 - WT, FLOOR, TR0), FRO, bevel=0.05)
K.slab((CX0 + WT, -1.0, TR0), (CX1 - WT, -0.05, TR1), FRO, bevel=0.0)
K.col_box((CX0 + WT, -0.05, TR0), (CX1 - WT, 0.0, TR1), kill=1, cam=0)
K.plane((CX1 - CX0 - 2 * WT, TR1 - TR0), ((CX0 + CX1) / 2, 0.95, (TR0 + TR1) / 2), WATER)
# frost panels inside and icicles under the rim
for (a, b) in (((CX0 + WT, FLOOR, CZ1 - WT - 0.06), (CX1 - WT, CH - 0.05, CZ1 - WT)), ((CX0 + WT, FLOOR, CZ0 + WT), (CX1 - WT, CH - 0.05, CZ0 + WT + 0.06)),
               ((CX0 + WT, FLOOR, CZ0 + WT), (CX0 + WT + 0.06, CH - 0.05, CZ1 - WT)), ((CX1 - WT - 0.06, FLOOR, CZ0 + WT), (CX1 - WT, CH - 0.05, CZ1 - WT))):
    K.slab(a, b, FRO, bevel=0.0, col=None)
icic = lathe2([(0.18, 0.0), (0.12, -0.5), (0.0, -1.3)], (0, 0, 0), MAT['ice'], seg=6)
hide_templ(icic)
r_ = random.Random(4)
for i in range(26):
    side = i % 4
    t = r_.uniform(0.05, 0.95)
    if side == 0:
        p = (CX0 + WT + t * (CX1 - CX0 - 2 * WT), CH - 0.1, CZ1 - WT - 0.2)
    elif side == 1:
        p = (CX0 + WT + t * (CX1 - CX0 - 2 * WT), CH - 0.1, CZ0 + WT + 0.2)
    elif side == 2:
        p = (CX0 + WT + 0.2, CH - 0.1, CZ0 + WT + t * (CZ1 - CZ0 - 2 * WT))
    else:
        p = (CX1 - WT - 0.2, CH - 0.1, CZ0 + WT + t * (CZ1 - CZ0 - 2 * WT))
    cpy(icic, p, s=r_.uniform(0.6, 1.4))
# the lid (dyn, hinged on the left side) with cup holders and the logo
lid_parts = [K.slab((CX0 - 0.2, CH, CZ0 - 0.2), (CX1 + 0.2, CH + 0.7, CZ1 + 0.2), WHITE, bevel=0.3, col=None)]
lid_parts.append(K.slab((CX0 + 1.0, CH + 0.7, CZ0 + 1.0), (CX1 - 1.0, CH + 0.82, CZ1 - 1.0), WHITE, bevel=0.1, col=None))
for x in (9.0, 12.0):
    for z in (-35.0, -32.0):
        lid_parts.append(K.cyl(1.0, 0.06, (x, CH + 0.8, z), MAT['cooler'], seg=20, col=None))
lid_parts.append(text('CHILL', (17.5, CH + 0.84, -28.5), 2.2, MAT['cooler'], depth=0.06, upright=False))
lid = K.join(lid_parts, dyn='cooler_lid')
K.origin_to(lid, (CX0 - 0.2, CH + 0.35, (CZ0 + CZ1) / 2))
# latch on the front: a white clip with a lever (dyn handle)
K.slab((13.8, 6.6, CZ1), (16.2, 8.0, CZ1 + 0.45), WHITE, bevel=0.12, col=None)
latch = K.join([K.box((1.8, 0.35, 0.3), (15.0, 8.3, CZ1 + 0.45), MAT['red'], bevel=0.1, col=None),
                K.cyl(0.22, 0.6, (15.0, 7.95, CZ1 + 0.45), MAT['red'], seg=10, col=None)], dyn='latch_handle')
K.origin_to(latch, (15.0, 7.9, CZ1 + 0.45))
K.marker('lever_latch', (15.0, 8.0, CZ1 + 0.2))
# carry handle ledge on the front-right (Nico climbs it once the lid is up)
K.slab((19.5, 5.8, CZ1), (23.5, 6.2, CZ1 + 1.0), WHITE, bevel=0.15)
for x in (19.7, 23.3):
    K.slab((x - 0.25, 5.2, CZ1), (x + 0.25, 6.2, CZ1 + 0.9), WHITE, bevel=0.1, col=None)
# bodyboard leaning against the front: the ramp up (black with a purple bat flame)
bb_len = math.hypot(11.9, 5.0)
bbp = []
for i in range(28):
    a = TAU * i / 28
    bbp.append((math.cos(a) * 3.0 * (1 - 0.15 * (math.sin(a) > 0) * abs(math.sin(a)) ** 3), math.sin(a) * bb_len / 2 * (1 + 0.0)))
bbo = K.extrude([(x, z) for x, z in bbp], -0.45, 0.45, MAT['canopy'], bevel=0.15, col=None, smooth=True)
stripe = K.extrude([(x * 0.25, z * 0.96) for x, z in bbp], 0.0, 0.03, MAT['purple'], bevel=0.0, col=None)
bbo = K.join([bbo, stripe])
ang = math.atan2(5.0, 11.9)
tf(bbo, (15.0, 2.5, -13.95), pitch=ang)
K.col_ramp((12.0, 0.0, CZ1 + 0.1), (18.0, 5.0, -8.0), axis='z', up=-1)
tube([(15.0, 0.4, -7.0), (17.0, 0.15, -4.5), (19.5, 0.1, -3.0), (21.0, 0.1, -6.0)], 0.07, MAT['eye'], seg=6)   # leash cord

# Sokoban: two ice cubes (dyn crates) + obstacles. Grid: x = 7.6 + 1.6 i, rows z -21.6/-23.2/-24.8, trench -26.4…-31.2
def ice_cube(pos, dyn=None, s=1.6, col=None):
    parts = [K.box((s, s, s), (0, 0, 0), MAT['ice'], bevel=0.22, col=None)]
    r = random.Random(int(pos[0] * 10))
    for i in range(4):
        parts.append(K.sphere(0.07 + r.random() * 0.06, (r.uniform(-0.5, 0.5) * s, r.uniform(-0.4, 0.4) * s, r.uniform(-0.5, 0.5) * s), WHITE, seg=6))
    o = K.join(parts, dyn=dyn)
    tf(o, pos) if not dyn else None
    if dyn:
        o.location = K.B(pos)
    return o
ice_cube((12.4, FLOOR + 0.8, -23.2), dyn='ice_A')
ice_cube((17.2, FLOOR + 0.8, -23.2), dyn='ice_B')
# an ice pack (static obstacle) right in front of B, a lying can, melon slice
K.slab((16.45, FLOOR, -25.55), (17.95, FLOOR + 1.1, -24.05), MAT['purple'], bevel=0.35)
text('ICE PACK', (17.2, FLOOR + 1.12, -24.8), 0.25, WHITE, depth=0.02, upright=False)
can_prof = [(0.0, 0.0), (0.85, 0.0), (1.0, 0.25), (1.0, 3.6), (0.85, 3.95), (0.82, 4.05), (0.0, 4.0)]
def soda_can(pos, m, lying=False, yaw=0.0, h=1.0):
    o = lathe2([(r, hh * h) for r, hh in can_prof], (0, 0, 0), MAT['chrome'], seg=24)
    band = lathe2([(1.01, 0.6 * h), (1.01, 3.3 * h)], (0, 0, 0), m, seg=24, cap=False)
    tab = K.box((0.3, 0.04, 0.55), (0.2, 4.07 * h, 0.0), MAT['chrome'], bevel=0.02, col=None)
    j = K.join([o, band, tab])
    if lying:
        tf(j, pos, yaw=yaw, roll=PI / 2)
    else:
        tf(j, pos, yaw=yaw)
    return j
soda_can((9.2, FLOOR + 1.0, -36.0), MAT['cherry'], lying=True, yaw=0.3)
K.col_box((7.2, FLOOR, -37.6), (11.6, FLOOR + 2.0, -34.4))
def melon_slice(pos, yaw):
    pts = [(math.cos(PI * i / 18) * 2.2, 0.0) for i in range(19)]
    prof = [(math.cos(PI * i / 18) * 2.2, -math.sin(PI * i / 18) * 1.6) for i in range(19)]
    flesh = K.extrude([(p[0], p[1]) for p in prof], 0, 0.9, MAT['red'], bevel=0.05, col=None)
    rind = K.extrude([(p[0] * 1.08, p[1] * 1.12) for p in prof], -0.001, 0.88, MAT['weed'], bevel=0.05, col=None)
    seeds = [K.sphere(0.09, (math.cos(a) * 1.2, 0.92, -math.sin(a) * 0.8), MAT['eye'], seg=6, scale=(1, 0.5, 1.6)) for a in (0.5, 1.1, 1.7, 2.3, 2.8)]
    o = K.join([flesh, rind] + seeds)
    tf(o, pos, yaw=yaw, pitch=-PI / 2)
    return o
melon_slice((9.5, FLOOR, -24.0), 0.0)
K.col_box((7.4, FLOOR, -24.9), (11.2, FLOOR + 1.7, -24.05))
# exit climb in the back-right corner: juice box -> sandwich box -> can -> lunch box -> rim
def juice_box(mn, mx, m, label):
    K.slab(mn, mx, m, bevel=0.15)
    K.slab((mn[0] + 0.3, mn[1] + 0.5, mx[2] - 0.0), (mx[0] - 0.3, mx[1] - 0.4, mx[2] + 0.04), WHITE, bevel=0.05, col=None)
    text(label, ((mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, mx[2] + 0.06), 0.45, m, depth=0.03)
juice_box((18.0, FLOOR, -38.2), (21.0, 2.9, -36.0), MAT['lemon'], 'LEMONADE')
tube([(20.5, 2.9, -37.0), (20.6, 4.6, -36.9), (21.2, 5.0, -36.8)], 0.12, MAT['straw'], seg=8)
K.slab((21.0, FLOOR, -38.2), (CX1 - WT, 4.2, -35.2), MAT['glass'], bevel=0.25)
K.slab((21.2, FLOOR + 0.1, -38.0), (22.9, 3.4, -35.4), MAT['paper'], bevel=0.3, col=None)    # the sandwich inside
soda_can((22.05, FLOOR, -34.15), MAT['purple'], h=(5.5 - FLOOR) / 4.05)
K.col_cyl((22.05, FLOOR, -34.15), 1.0, 5.5 - FLOOR)
K.slab((18.0, 2.9, -38.2), (20.4, 6.8, -37.2), MAT['red'], bevel=0.3)
text('LUNCH', (19.2, 5.2, -37.16), 0.45, WHITE, depth=0.04)
# loose ice in the corners
for p in ((22.0, FLOOR + 0.5, -22.0), (7.8, FLOOR + 0.5, -33.0), (13.0, FLOOR + 0.45, -37.4), (15.5, FLOOR + 0.45, -37.3)):
    ice_cube(p, s=1.0)
K.col_box((21.4, FLOOR, -22.6), (22.6, FLOOR + 1.0, -21.4))
# reset: a red bottle cap on the floor (step on it: the cubes slide home)
capb = lathe2([(0.0, 0.25), (0.75, 0.25), (0.8, 0.12), (0.82, 0.0)], (0, 0, 0), MAT['red'], seg=24,
              fn=lambda a, k, r, h: (1 + 0.06 * (k >= 2) * abs(math.sin(a * 10)), 0))
capb.name = 'btn_reset'
capb['dyn'] = 1
K._statics.remove(capb)
capb.location = K.B((8.4, FLOOR, -21.7))
checkpoint('cooler', (14.5, FLOOR, -21.9), (6.8, 0, 0.4))
K.marker('cooler_in_min', (CX0 + WT, 0, CZ0 + WT))
K.marker('cooler_in_max', (CX1 - WT, CH + 0.7, CZ1 - WT))


# ================================================================ A3  TIDE POOLS
print('A3 tide pools…')
ROCK, ROCKW = MAT['rock'], MAT['rockwet']
checkpoint('tide', (15.0, 0.0, -41.5), (2.0, 0, 0.8))
K.col_box((-12, -12, -100), (44.5, -1.0, -44), kill=1, cam=0)
# sand bank down into the pool
K.poly_mesh([(-12, 0, -44), (38, 0, -44), (38, -3.2, -47.5), (-12, -3.2, -47.5)], [(0, 3, 2, 1)], WET)
# the cliff on the left (unclimbable): big stacked rocks, grass on top
K.col_box((-34, -5, -100), (-12, 80, -40))
for i, (x, z, r, t) in enumerate([(-16, -43, 6.5, 12), (-15.5, -54, 7.5, 15), (-17, -66, 7.0, 17), (-15, -77, 6.0, 13), (-16.5, -88, 7.5, 16), (-16, -98, 6.5, 12),
                                 (-24, -48, 8, 19), (-25, -62, 9, 21), (-24, -80, 9, 20), (-25, -95, 8, 18)]):
    rock(x, z, r, t, 100 + i, m=ROCK if i % 3 else ROCKW, base=-3.5, col=False, sx=0.8)
    if i >= 6:
        scatter_on(T_tuft, 3, (x - 3, x + 3), (z - 3, z + 3), t, 120 + i, s=(1.2, 2.0))
# rocks: the stepping path (top heights in metres above the sand)
ROCKS = [('R1', 22, -49, 2.8, 0.7), ('R2', 16, -53.5, 2.4, 1.1), ('R2b', 12, -56.5, 1.8, 1.2), ('P1', 7, -62, 6.0, 1.4),
         ('R4', -1, -69.5, 2.3, 1.2), ('R5', 8.5, -87.0, 3.0, 1.4), ('SL', 22, -62.5, 2.0, 1.6), ('ST', 26.5, -66, 3.0, 7.0)]
for i, (nm, x, z, r, t) in enumerate(ROCKS):
    rock(x, z, r, t, 200 + i, m=ROCKW if nm in ('R1', 'R5', 'SL') else ROCK)
    K.marker('rock_' + nm, (x, t, z))
    rr = random.Random(300 + i)
    # barnacles and mussels around the waterline, seaweed hanging off
    for k in range(int(6 + r * 2)):
        a = rr.uniform(0, TAU)
        rad = r * 1.02
        cpy(T_barn, (x + math.cos(a) * rad, rr.uniform(-0.9, t - 0.4), z - math.sin(a) * rad), yaw=rr.uniform(0, TAU), roll=PI / 2 * 0.8, s=rr.uniform(0.6, 1.3))
    for k in range(int(3 + r)):
        a = rr.uniform(0, TAU)
        cpy(T_mussel, (x + math.cos(a) * r * 1.05, rr.uniform(-0.7, 0.1), z - math.sin(a) * r * 1.05), yaw=-a, pitch=rr.uniform(-0.4, 0.4), s=rr.uniform(0.8, 1.4))
    for k in range(2):
        a = rr.uniform(0, TAU)
        w = cpy(T_weeds[k % 3], (0, 0, 0), s=1.0)
        tf(w, (x + math.cos(a) * r * 1.0, -1.6, z - math.sin(a) * r * 1.0), yaw=rr.uniform(0, TAU))
# Eileen's hidden stones (submerged, appear while she notices)
for nm, (x, z) in (('hid_stone1', (0.5, -73.6)), ('hid_stone2', (3.0, -77.8)), ('hid_stone3', (5.8, -82.0))):
    o = lathe2([(1.3, -0.6), (1.25, 0.4), (1.1, 0.82), (0.0, 0.9)], (0, 0, 0), MAT['shellp'], seg=16, fn=noise_fn(len(nm) + int(x * 10), 0.6))
    o.location = K.B((x, 0, z))
    o.name = nm
    o['dyn'] = 1
    K._statics.remove(o)
    K.marker('mk_' + nm, (x, 0.9, z))
# a hidden driftwood plank from P1 to the sea-stack ledge (photo #2 waits on top of the stack)
pl = K.join([K.box((8.4, 0.35, 1.4), (16.25, 1.42, -62.5), MAT['drift'], bevel=0.12, col=None)] +
            [K.cyl(0.08, 1.5, (13 + i * 2.2, 1.6, -62.5), MAT['blackm'], seg=6, axis='z', col=None) for i in range(4)], dyn='hid_plank')
K.marker('photo2', (26.5, 7.6, -66.0))
cpy(T_gull, (25.5, 7.0, -67.6), yaw=2.2, s=1.0)
# the starfish trampoline on R5
sf = cpy(T_star, (8.5, 1.4, -88.2), yaw=0.4, s=2.1)
K.col_cyl((8.5, 1.4, -88.2), 1.5, 0.42, bounce=17)
K.marker('starfish', (8.5, 1.82, -88.2))
# the shelf: a long rock wall rising out of the water, a dune slope on the far side
K.slab((-12, -3.2, -100), (32, 5.6, -91.5), ROCK, bevel=0.6)
for i in range(11):
    x = -10 + i * 4.1
    rock(x, -91.2, 2.6, 5.0 - (i % 3) * 0.9, 400 + i, m=ROCKW if i % 2 else ROCK, base=-3.2, col=False, sz=0.7)
K.poly_mesh([(6, 5.6, -100), (22, 5.6, -100), (22, 0, -108.5), (6, 0, -108.5)], [(0, 3, 2, 1)], SAND)
K.col_ramp((6, 0, -108.5), (22, 5.6, -100), axis='z', up=1)
K.slab((-12, 4.6, -100.8), (6, 5.6, -100), ROCK, bevel=0.3, col=None)
scatter_on(T_tuft, 10, (-10, 30), (-99, -93), 5.6, 41, s=(0.8, 1.4))
checkpoint('rocks', (4.0, 1.4, -59.5), (0, 0, -1.8))
checkpoint('shelf', (14.0, 5.6, -96.5), (2.0, 0, 0))
# pool life: anemones, urchins, little starfish on the floor and on rocks
scatter_on(T_anem, 22, (-10, 42), (-97, -47), -3.0, 51, s=(0.8, 1.6))
scatter_on(T_urchin, 14, (-10, 42), (-97, -47), -3.0, 52, s=(0.8, 1.4))
scatter_on(T_star, 10, (-10, 42), (-97, -47), -3.0, 53, s=(0.4, 0.8), m=MAT['purple'])
scatter_on(T_cockle, 16, (-10, 42), (-97, -47), -3.0, 54, s=(0.4, 0.8))
for (nm, x, z, r, t) in ROCKS[:6]:
    cpy(T_star, (x + r * 0.35, t, z + r * 0.2), yaw=x, s=0.35, m=MAT['red'])
# driftwood log + an old buoy on the sand strip
K.cyl(0.7, 9.0, (30.0, 0.55, -40.5), MAT['drift'], seg=12, axis='x', col=None)
K.col_box((25.5, 0, -41.2), (34.5, 1.1, -39.8))
buoy = lathe2([(0.0, 0.0), (1.0, 0.1), (1.3, 0.8), (1.2, 1.6), (0.6, 2.2), (0.0, 2.3)], (0, 0, 0), MAT['red'], seg=18)
tf(buoy, (36.0, 0.9, -42.0), roll=1.3, yaw=0.4)
tube([(34.8, 0.3, -41.0), (33.0, 0.1, -38.0), (30.5, 0.1, -37.2)], 0.1, MAT['rope'])


# ================================================================ A4  THE SANDCASTLE
print('A4 sandcastle…')
CAS = MAT['castle']
checkpoint('castle', (16.0, 0.0, -111.5), (2.2, 0, 0))
# moat: kill strips (the water sheet and sea floor already exist) + steep sand banks
for mn, mx in (((-6, -12, -122), (44.5, -1.0, -116)), ((-6, -12, -160), (44.5, -1.0, -154)), ((-6, -12, -154), (0, -1.0, -122)), ((32, -12, -154), (44.5, -1.0, -122))):
    K.col_box(mn, mx, kill=1, cam=0)
wall_inv((38, -5, -160), (44.5, 80, -116))
K.slab((0, -4, -154), (32, 0, -122), CAS, bevel=0.0)                          # castle floor (packed sand)
for (a, b) in (((-6, -3.2, -116.4), (38, 0, -116)), ((-6, -3.2, -160), (38, 0, -159.6))):
    K.slab(a, b, WET, bevel=0.0, col=None)

def merlons(x0, z0, x1, z1, y, step=2.3, size=(1.1, 1.2, 1.1), m=None):
    n = max(1, int(math.hypot(x1 - x0, z1 - z0) / step))
    for i in range(n + 1):
        t = i / n
        K.box(size, (x0 + (x1 - x0) * t, y + size[1] / 2, z0 + (z1 - z0) * t), m or CAS, bevel=0.18, segments=1, col=None)

def drip_tower(cx, cz, r0, r1, h, seed):
    """A bucket-moulded tower: mould rings, drips round the top, merlons."""
    fn = lambda a, k, r, hh: (1 + 0.025 * math.sin(a * 7 + seed), 0.0)
    lathe2([(r0 * 1.05, 0.0), (r0, 0.5), (r1 + (r0 - r1) * 0.5, h * 0.5), (r1, h - 0.6), (r1 * 1.08, h - 0.3), (r1 * 1.08, h), (0.0, h)], (cx, 0, cz), CAS, seg=24, fn=fn)
    for yy in (h * 0.3, h * 0.62):
        rr = r0 + (r1 - r0) * yy / h
        K.torus(rr + 0.05, 0.12, (cx, yy, cz), CAS, seg=24, seg2=4)
    r = random.Random(seed)
    for i in range(10):
        a = TAU * i / 10
        K.box((1.0, 1.1, 0.9), (cx + math.cos(a) * r1 * 0.85, h + 0.55, cz - math.sin(a) * r1 * 0.85), CAS, bevel=0.2, segments=1, col=None, yaw=a)
        # drips: wet sand dribbled from the top
        if r.random() < 0.7:
            dl = r.uniform(0.8, 2.6)
            tube([(cx + math.cos(a + 0.3) * (r1 + 0.05), h - 0.1, cz - math.sin(a + 0.3) * (r1 + 0.05)),
                  (cx + math.cos(a + 0.3) * (r1 + 0.12 + dl * 0.05), h - dl, cz - math.sin(a + 0.3) * (r1 + 0.12 + dl * 0.05))], 0.22, CAS, seg=6)
    K.col_cyl((cx, 0, cz), r1 * 0.95, h)

# outer walls (2.5 thick, 9 high) with a gate in the front
WH = 9.0
K.slab((0, 0, -124.5), (13.5, WH, -122), CAS, bevel=0.15)
K.slab((18.5, 0, -124.5), (32, WH, -122), CAS, bevel=0.15)
K.slab((13.5, 6.0, -124.5), (18.5, WH, -122), CAS, bevel=0.15)
K.slab((0, 0, -154), (32, WH, -151.5), CAS, bevel=0.15)
K.slab((0, 0, -151.5), (2.5, WH, -124.5), CAS, bevel=0.15)
K.slab((29.5, 0, -151.5), (32, WH, -124.5), CAS, bevel=0.15)
for (x0, z0, x1, z1) in ((0, -122.1, 32, -122.1), (0, -153.9, 32, -153.9), (0.1, -122, 0.1, -154), (31.9, -122, 31.9, -154)):
    merlons(x0, z0, x1, z1, WH)
# gate arch trim + wall decorations (shells, windows)
for x in (13.1, 18.9):
    K.slab((x - 0.45, 0, -121.95), (x + 0.45, 6.6, -121.6), CAS, bevel=0.15, col=None)
K.slab((12.4, 6.0, -121.95), (19.6, 6.9, -121.6), CAS, bevel=0.15, col=None)
for i in range(7):
    K.box((0.7, 0.9, 0.5), (13.4 + i * 0.85, 7.3, -121.75), CAS, bevel=0.15, segments=1, col=None)
for x in (6, 26):
    K.slab((x - 0.9, 4.0, -121.95), (x + 0.9, 6.2, -121.9), MAT['eye'], bevel=0.0, col=None)
    K.cyl(0.9, 0.06, (x, 6.2, -121.92), MAT['eye'], seg=12, axis='z', col=None)
for i, (x, y) in enumerate(((9.5, 7.6), (22.5, 7.6), (3.5, 2.0), (28.5, 2.0))):
    cpy(T_scallop if i % 2 == 0 else T_cockle, (x, y, -121.9), pitch=PI / 2, s=0.7)
for (cx, cz) in ((0, -122), (32, -122), (0, -154), (32, -154)):
    drip_tower(cx, cz, 4.3, 3.6, 13.0, int(cx + cz))
# flags on the towers: popsicle-stick poles with paper pennants (Nico's red, Eileen's purple)
for i, (cx, cz) in enumerate(((0, -122), (32, -122), (0, -154), (32, -154))):
    K.box((0.35, 5.5, 0.12), (cx, 13.0 + 2.75, cz), MAT['stick'], bevel=0.1, segments=1, col=None)
    fl = K.extrude([(0, 0), (0, 2.0), (2.8, 1.0)], 0, 0.04, MAT['purple'] if i % 2 else MAT['red'], bevel=0.0, col=None)
    tf(fl, (cx + 0.15, 16.4, cz), pitch=PI / 2)
# plates outside (scallop-shell pressure plates) and the popsicle-stick drawbridge
for nm, x in (('plate_L', 5.0), ('plate_R', 27.0)):
    K.cyl(1.6, 0.15, (x, 0, -109.0), CAS, seg=24)
    top = cpy(T_scallop, (0, 0, 0), s=1.5, m=MAT['shellp'])
    K._statics.remove(top)
    tf(top, (0, 0, 0), yaw=PI)
    top.location = K.B((x, 0.15, -109.0 + 0.6))
    top.name = nm
    top['dyn'] = 1
    K.marker('mk_' + nm, (x, 0.15, -109.0))
sticks = []
for i in range(5):
    x = 14.0 + i * 1.0
    sticks.append(K.box((0.92, 0.22, 6.7), (x, 0.18, -118.85), MAT['stick'], bevel=0.11, segments=2, col=None))
for z in (-117.0, -120.6):
    sticks.append(K.box((5.4, 0.2, 0.7), (16.0, 0.38, z), MAT['stick'], bevel=0.09, segments=1, col=None))
for z in (-117.0, -120.6):
    for x in (13.7, 18.3):
        sticks.append(K.cyl(0.12, 0.3, (x, 0.3, z), MAT['rope'], seg=6, col=None))
db = K.join(sticks, dyn='drawbridge')
K.origin_to(db, (16.0, 0.18, -122.0))
for x in (12.8, 19.2):
    K.cyl(0.4, 1.3, (x, 6.8, -121.6), MAT['drift'], seg=10, axis='z', col=None)
K.marker('bridge_hinge', (16.0, 0.0, -122.0))
# courtyard: the keep, mosaics, the lock
KX0, KX1, KZ0, KZ1, KH = 10.0, 22.0, -144.0, -132.0, 14.0
K.slab((KX0, 0, KZ1 - 1.2), (14.8, KH, KZ1), CAS, bevel=0.12)
K.slab((17.2, 0, KZ1 - 1.2), (KX1, KH, KZ1), CAS, bevel=0.12)
K.slab((14.8, 3.6, KZ1 - 1.2), (17.2, KH, KZ1), CAS, bevel=0.12)
K.slab((KX0, 0, KZ0), (KX1, KH, KZ0 + 1.2), CAS, bevel=0.12)
K.slab((KX0, 0, KZ0 + 1.2), (KX0 + 1.2, KH, KZ1 - 1.2), CAS, bevel=0.12)
K.slab((KX1 - 1.2, 0, KZ0 + 1.2), (KX1, KH, KZ1 - 1.2), CAS, bevel=0.12)
K.slab((KX0, KH - 0.6, KZ0), (KX1, KH, -134.8), CAS, bevel=0.05)            # roof (slot open over the front stair band)
for (x0, z0, x1, z1) in ((KX0 + 0.3, KZ1 - 0.3, KX1 - 0.3, KZ1 - 0.3), (KX0 + 0.3, KZ0 + 0.3, KX1 - 0.3, KZ0 + 0.3), (KX0 + 0.3, KZ0 + 0.3, KX0 + 0.3, KZ1 - 0.3), (KX1 - 0.3, KZ0 + 0.3, KX1 - 0.3, KZ1 - 0.3)):
    merlons(x0, z0, x1, z1, KH, step=2.0, size=(0.9, 1.0, 0.9))
for yy in (4.5, 9.0):
    for (a, b) in (((KX0 - 0.1, yy, KZ1 - 0.05), (KX1 + 0.1, yy + 0.25, KZ1 + 0.1)), ((KX0 - 0.1, yy, KZ0 - 0.1), (KX1 + 0.1, yy + 0.25, KZ0 + 0.05))):
        K.slab(a, b, CAS, bevel=0.1, col=None)
# arched windows in the keep, glowing faintly
for (x, z, yaw) in ((16.0, KZ1 + 0.02, 0.0), (KX0 - 0.02, -138.0, -PI / 2), (KX1 + 0.02, -138.0, PI / 2)):
    w = K.plane((1.4, 2.0), (0, 0, 0), MAT['eye'], pitch=90)
    tf(w, (x, 7.5, z), yaw=yaw)
door = K.join([K.box((0.55, 3.5, 0.3), (15.1 + i * 0.6, 1.75, -132.55), MAT['drift'], bevel=0.08, segments=1, col=None) for i in range(4)] +
              [K.box((2.4, 0.3, 0.12), (16.0, y, -132.35), MAT['blackm'], bevel=0.03, segments=1, col=None) for y in (0.9, 2.6)], dyn='keep_door')
# the order board (driftwood) left of the door: scallop -> cockle -> snail -> star
K.slab((11.2, 0.0, -131.7), (11.5, 3.2, -131.4), MAT['drift'], bevel=0.05)
K.slab((10.8, 2.2, -131.5), (14.3, 4.4, -131.2), MAT['drift'], bevel=0.12)
for i, t in enumerate((T_scallop, T_cockle, T_snail, T_star)):
    sc = 0.32 if t is not T_snail else 0.3
    if t is T_snail:
        cpy(t, (11.45 + i * 0.85, 3.05, -131.05), roll=PI / 2, s=sc)
    else:
        cpy(t, (11.45 + i * 0.85, 3.3 - (0.25 if t is not T_star else 0.0), -131.1), pitch=PI / 2, s=sc, m=MAT['purple'] if t is T_star else None)
    if i < 3:
        text('>', (11.88 + i * 0.85, 3.3, -131.15), 0.3, MAT['eye'], depth=0.02)
text('COUNT WHAT THE SEA GAVE', (12.55, 2.55, -131.15), 0.18, MAT['eye'], depth=0.02)
# the lock: a little shell post with four dials
lk = K.join([K.cyl(0.35, 2.4, (18.8, 0, -131.1), MAT['drift'], seg=10, col=None), K.box((1.8, 1.2, 0.5), (18.8, 2.6, -131.1), MAT['drift'], bevel=0.15, segments=1, col=None)] +
            [K.cyl(0.18, 0.12, (18.2 + i * 0.4, 2.6, -130.8), MAT['shell'], seg=10, axis='z', col=None) for i in range(4)] +
            [K.torus(0.35, 0.08, (18.8, 3.45, -131.1), MAT['blackm'], seg=12, seg2=5, axis='z')], dyn='keep_lock')
K.marker('lock_keep', (18.8, 0, -130.6))
# shell mosaics on the four inner walls (each in a pebble frame)
def frame(c, w, h, normal):
    """Pebbles in an oval around c on a wall facing `normal` ('+x', '-x', '+z', '-z')."""
    for i in range(22):
        a = TAU * i / 22
        u, v = math.cos(a) * w, math.sin(a) * h
        if normal in ('+x', '-x'):
            p = (c[0] + (0.15 if normal == '+x' else -0.15), c[1] + v, c[2] + u)
        else:
            p = (c[0] + u, c[1] + v, c[2] + (0.15 if normal == '+z' else -0.15))
        cpy(T_mussel, p, yaw=a, s=1.2)
def mosaic(templ, pts, normal, m=None, scale=0.9, hidden_from=None, hid_prefix=None):
    yaw = {'+x': PI / 2, '-x': -PI / 2, '+z': 0.0, '-z': PI}[normal]
    n = 0
    for i, p in enumerate(pts):
        if hidden_from is not None and i >= hidden_from:
            n += 1
            o = cpy(templ, (0, 0, 0), pitch=PI / 2, s=scale, m=MAT['shellp'])
            tf(o, (0, 0, 0), yaw=yaw)
            K._statics.remove(o)
            o.location = K.B(p)
            o.name = '%s%d' % (hid_prefix, n)
            o['dyn'] = 1
        else:
            o = cpy(templ, (0, 0, 0), pitch=PI / 2, s=scale, m=m)
            tf(o, p, yaw=yaw)
# west wall: 4 scallops
mosaic(T_scallop, [(2.55, 5.8, -138.0), (2.55, 4.2, -136.2), (2.55, 4.2, -139.8), (2.55, 2.6, -138.0)], '+x', scale=1.0)
frame((2.5, 4.2, -138.0), 3.2, 2.8, '+x')
# south wall (inside, left of the gate): 2 cockles
mosaic(T_cockle, [(6.0, 4.5, -124.55), (8.2, 4.5, -124.55)], '-z', scale=1.2)
frame((7.1, 4.5, -124.5), 2.6, 1.8, '-z')
# east wall: 7 snails, 3 of them only visible to Eileen's Notice
mosaic(T_snail, [(29.45, 3.2, -135.2), (29.45, 5.0, -136.4), (29.45, 3.0, -138.6), (29.45, 5.4, -139.8), (29.45, 3.6, -141.0), (29.45, 6.6, -137.9), (29.45, 2.2, -137.0)], '-x', scale=0.9, hidden_from=4, hid_prefix='hid_snail')
frame((29.5, 4.2, -138.0), 3.8, 2.8, '-x')
# north wall: 3 starfish
mosaic(T_star, [(13.0, 4.0, -151.45), (16.0, 5.6, -151.45), (19.0, 4.0, -151.45)], '+z', m=MAT['purple'], scale=1.0)
frame((16.0, 4.6, -151.5), 4.6, 2.6, '+z')
# keep stairs: a square spiral, 40 steps of 0.35 m (one turn up to the roof)
STEPS = []
def ring_pos(s):
    seg_i = int(s // 8) % 4
    t = s - seg_i * 8
    if seg_i == 0:
        return (20.0, -134.0 - t), 'z'
    if seg_i == 1:
        return (20.0 - t, -142.0), 'x'
    if seg_i == 2:
        return (12.0, -142.0 + t), 'z'
    return (12.0 + t, -134.0), 'x'
for k in range(40):
    sc = 0.8 * k + 0.4
    (x, z), ax = ring_pos(sc)
    top = 0.35 * (k + 1)
    corner = (sc % 8) < 0.8 or (sc % 8) > 7.2
    sx, sz = (1.6, 1.6) if corner else ((0.8, 1.6) if ax == 'x' else (1.6, 0.8))
    y0 = 0.0 if k < 6 else top - 0.5
    K.slab((x - sx / 2, y0, z - sz / 2), (x + sx / 2, top, z + sz / 2), CAS, bevel=0.06)
    STEPS.append((x, top, z))
    if k >= 6 and k % 3 == 0:
        lathe2([(0.0, 0.0), (0.45, 0.05), (0.2, 0.6), (0.0, 0.62)], (x, top - 1.1, z), CAS, seg=8)
K.marker('keep_step11', STEPS[11])
# a collapsed sand heap on the stairs (Nico bonks it away)
heap = lathe2([(1.25, 0.0), (1.15, 0.7), (0.8, 1.6), (0.3, 2.2), (0.0, 2.3)], (0, 0, 0), CAS, seg=14, fn=noise_fn(77, 1.5))
tf(heap, s=(0.75, 1.0, 0.7))
heap.location = K.B((16.8, 4.55, -142.0))
heap.name = 'sandpile'
heap['dyn'] = 1
K._statics.remove(heap)
for i in range(5):
    lathe2([(0.35, 0.0), (0.2, 0.3), (0.0, 0.35)], (15.6 + i * 0.5, STEPS[min(39, 14 + i)][1], -141.6 + (i % 2) * 0.6), CAS, seg=7)
# keep roof: the kite-string flagpole
K.box((0.45, 6.5, 0.15), (16.0, KH + 3.25, -143.4), MAT['stick'], bevel=0.12, segments=1, col=None)
pen = K.extrude([(0, 0), (0, 2.4), (3.6, 1.2)], 0, 0.05, MAT['canopy'], bevel=0.0, col=None)
tf(pen, (16.2, KH + 4.0, -143.4), pitch=PI / 2)
batf = K.extrude([(-0.6, 0.0), (-0.4, 0.18), (-0.2, 0.08), (0.0, 0.2), (0.2, 0.08), (0.4, 0.18), (0.6, 0.0), (0.3, -0.07), (0.0, -0.16), (-0.3, -0.07)], 0, 0.03, MAT['lace'], bevel=0.0, col=None)
tf(batf, (17.3, KH + 5.2, -143.33), pitch=PI / 2)
KITE = [(16.0, KH + 2.1, -142.6), (13.0, 15.3, -160.0), (7.5, 13.3, -188.4)]
for i, p in enumerate(KITE):
    K.marker('kite%d' % i, p)
tube([(16.0, KH + 5.6, -143.4), (16.0, KH + 2.4, -143.0), (13.0, 15.55, -160.0), (9.4, 14.1, -180.0), (7.0, 12.0, -189.6)], 0.05, MAT['lace'], seg=4, res=6)
checkpoint('court', (16.0, 0.0, -127.5), (2.2, 0, 0))
checkpoint('keeptop', (18.5, KH, -140.0), (-1.0, 0, -2.5))
# beach chairs (Strandkörbe) blocking the way round the left of the castle
def strandkorb(cx, cz, yaw, cushion):
    parts = [K.box((8.6, 6.0, 6.0), (0, 3.0, 0), MAT['stick'], bevel=0.4, segments=1, col=None)]
    for i in range(9):
        parts.append(K.box((8.8, 0.12, 6.1), (0, 0.4 + i * 0.65, 0), MAT['drift'], bevel=0.03, segments=1, col=None))
    hood = lathe2([(4.3, 0.0), (4.3, 4.0)], (0, 0, 0), MAT['stick'], seg=20, cap=False)
    tf(hood, (0, 6.0, -1.0), pitch=PI / 2, s=(1.0, 1.0, 1.6))
    parts.append(hood)
    parts.append(K.box((8.8, 8.2, 0.6), (0, 10.0, -3.0), MAT['stick'], bevel=0.3, segments=1, col=None))
    parts.append(K.box((7.6, 0.8, 4.2), (0, 6.3, 0.6), cushion, bevel=0.35, segments=1, col=None))
    parts.append(K.box((7.6, 5.2, 0.7), (0, 9.0, -2.4), cushion, bevel=0.3, segments=1, col=None))
    o = K.join(parts)
    tf(o, (cx, 0, cz), yaw=yaw)
    return o
strandkorb(-28.5, -119.0, 0.15, MAT['windbreak'])
strandkorb(-19.0, -119.5, -0.1, MAT['awning'])
strandkorb(-10.5, -119.0, 0.1, MAT['windbreak'])
wall_inv((-34, -5, -122), (-6, 80, -116))
scatter_on(T_scallop, 14, (-4, 36), (-114, -102), 0.0, 61, s=(0.35, 0.7))
scatter_on(T_cockle, 12, (-4, 36), (-114, -102), 0.0, 62, s=(0.35, 0.6))
scatter_on(T_pebbles[2], 20, (2, 30), (-150, -126), 0.0, 63, s=(0.2, 0.4), avoid=lambda x, z: 9.5 < x < 22.5 and -144.5 < z < -131.5)


# ================================================================ A5  THE ICE CREAM STAND
print('A5 ice cream stand…')
MINT, PW = MAT['mint'], MAT['paintw']
CT = 11.0              # counter top
FZ = 9.4               # freezer tops
# cabinet under the counter: left part, right part, the dipper well between (water = kill)
K.slab((1.4, 0, -192.0), (12.0, 10.4, -186.0), MINT, bevel=0.1)
K.slab((20.0, 0, -192.0), (32.6, 10.4, -186.0), MINT, bevel=0.1)
K.slab((12.0, 0, -192.0), (20.0, 6.6, -186.0), MINT, bevel=0.1)
K.slab((12.0, 6.6, -186.6), (20.0, 10.4, -186.0), MINT, bevel=0.05)          # well front panel
K.slab((12.0, 6.6, -192.0), (20.0, 10.4, -191.4), MINT, bevel=0.05)          # well back panel
K.col_box((12.0, 6.0, -191.4), (20.0, 8.0, -186.6), kill=1, cam=0)
K.plane((8.0, 4.8), (16.0, 7.9, -189.0), WATER)
# counter tops (white with a chrome edge)
K.slab((1.0, 10.4, -192.2), (12.0, CT, -185.4), WHITE, bevel=0.08)
K.slab((20.0, 10.4, -192.2), (33.0, CT, -185.4), WHITE, bevel=0.08)
for (a, b) in ((1.0, 12.0), (20.0, 33.0)):
    K.slab((a, 10.25, -185.5), (b, 10.45, -185.3), MAT['chrome'], bevel=0.04, col=None)
K.slab((11.8, 10.2, -186.5), (12.2, CT, -186.0), MAT['chrome'], bevel=0.03, col=None)
K.slab((19.8, 10.2, -186.5), (20.2, CT, -186.0), MAT['chrome'], bevel=0.03, col=None)
# painted front: a giant cone with three scoops, and the name
cone_front = lathe2([(0.0, 0.0), (1.6, 4.2), (1.7, 4.4), (0.0, 4.4)], (0, 0, 0), MAT['waffle'], seg=20)
tf(cone_front, (25.5, 3.9, -185.95), s=(1.0, 1.0, 0.12))
for i, (m, dx, dy) in enumerate(((MAT['pist'], -0.9, 8.6), (MAT['straw'], 0.9, 8.6), (MAT['cherry'], 0.0, 9.6))):
    K.cyl(1.25, 0.2, (25.5 + dx, dy, -185.85), m, seg=20, axis='z', col=None)
text("LUNA'S", (7.0, 7.6, -185.86), 1.5, MAT['purple'], depth=0.1)
text('ICE CREAM · SINCE ALWAYS', (7.0, 5.9, -185.86), 0.55, MAT['eye'], depth=0.05)
text('THE DIPPER WELL', (16.0, 8.6, -185.86), 0.42, WHITE, depth=0.04)
# kiosk shell: back wall, side walls (open beside the counter), corner posts, roof, fascia, awning
K.slab((1.4, 0, -206.6), (15.0, 27.0, -206.0), MINT, bevel=0.1)
K.slab((19.0, 0, -206.6), (32.6, 27.0, -206.0), MINT, bevel=0.1)
K.slab((15.0, 6.0, -206.6), (19.0, 27.0, -206.0), MINT, bevel=0.1)
K.slab((1.4, 0, -206.0), (2.0, 27.0, -192.0), MINT, bevel=0.1)
K.slab((32.0, 0, -206.0), (32.6, 27.0, -192.0), MINT, bevel=0.1)
for x in (1.0, 32.4):
    K.slab((x - 0.4, CT, -186.8), (x + 0.4, 26.0, -185.6), PW, bevel=0.12)
    K.slab((x - 0.3, CT, -192.4), (x + 0.3, 26.0, -191.8), PW, bevel=0.1)
K.slab((0.6, 21.0, -192.4), (33.4, 26.0, -185.6), PW, bevel=0.15)            # fascia
K.slab((0.2, 26.0, -207.4), (33.8, 27.2, -184.8), MAT['paintb'], bevel=0.2)   # roof
text("LUNA'S ICE CREAM", (17.0, 23.6, -185.5), 2.1, MAT['purple'], depth=0.25)
for i in range(16):
    K.sphere(0.28, (2.2 + i * 1.97, 25.5, -185.45), MAT['glow'], seg=8)
    K.sphere(0.28, (2.2 + i * 1.97, 21.6, -185.45), MAT['glow'], seg=8)
# striped awning above the window, scalloped valance, string lights
aw = K.poly_mesh([(0.4, 21.0, -185.6), (33.6, 21.0, -185.6), (33.6, 18.6, -179.6), (0.4, 18.6, -179.6)], [(0, 3, 2, 1)], MAT['awning'])
for i in range(17):
    x = 0.4 + i * 1.95
    v = lathe2([(0.98, 0.0), (0.98, 0.05)], (0, 0, 0), MAT['awning'] if i % 2 else MAT['lace'], seg=12, cap=True)
    tf(v, (x + 0.975, 18.6, -179.6), pitch=PI / 2, s=(1.0, 1.0, 0.9))
pts = [(0.4 + i * 1.65, 18.3 - 0.35 * math.sin(PI * (i % 4) / 4), -179.4) for i in range(21)]
tube(pts, 0.03, MAT['eye'], seg=4, res=2)
for p in pts[1:-1]:
    K.sphere(0.2, (p[0], p[1] - 0.28, p[2]), MAT['glow'], seg=8)
# the big fibreglass cone on the roof (waffle cone, three scoops and a cherry)
lathe2([(0.0, 0.0), (0.4, 0.0), (2.4, 6.0), (2.6, 6.4), (0.0, 6.4)], (17.0, 27.2, -196.0), MAT['waffle'], seg=24)
for (m, y, r) in ((MAT['pist'], 33.4, 2.5), (MAT['straw'], 36.6, 2.2), (MAT['cherry'], 39.4, 1.9)):
    lathe2([(r * 1.05, 0.0), (r * 1.1, 0.4), (r * 0.95, r * 0.9), (r * 0.6, r * 1.35), (0.0, r * 1.5)], (17.0, y - 0.6, -196.0), m, seg=24,
           fn=lambda a, k, rr, hh: (1 + 0.07 * math.sin(a * 6) * (k <= 1), -0.25 * abs(math.sin(a * 6)) * (k == 0)))
K.sphere(0.7, (17.0, 42.6, -196.0), MAT['red'], seg=14)
tube([(17.0, 43.2, -196.0), (17.4, 44.3, -195.8), (18.0, 44.8, -195.7)], 0.08, MAT['weed'], seg=4)
# inside: freezers either side of the staff pit, the tubs, the stepladder, the menu board
K.slab((2.0, 0, -200.0), (11.5, FZ, -192.0), MAT['chrome'], bevel=0.12)
K.slab((20.5, 0, -200.0), (32.0, FZ, -192.0), MAT['chrome'], bevel=0.12)
for (a, b) in ((2.0, 11.5), (20.5, 32.0)):
    K.slab((a + 0.2, FZ - 0.05, -199.8), (b - 0.2, FZ + 0.04, -192.2), MAT['glass'], bevel=0.02, col=None)
# left freezer: tubs to look at (decor) — right freezer: the five flavour tubs (buttons)
for i, m in enumerate((MAT['straw'], MAT['lemon'], MAT['cherry'])):
    lathe2([(0.95, 0.0), (1.0, -1.2)], (4.5 + i * 2.6, FZ + 0.06, -196.0), MAT['chrome'], seg=18, cap=False)
    lathe2([(0.95, -0.3), (0.9, 0.12), (0.6, 0.35), (0.0, 0.4)], (4.5 + i * 2.6, FZ, -196.0), m, seg=16, fn=noise_fn(i, 0.8))
TUBS = [('vanilla', None, 22.2), ('lemon', None, 24.4), ('cherry', None, 26.6), ('strawberry', None, 28.8), ('pistachio', None, 30.9)]
vanilla = MAT['paper']
for nm, _, x in TUBS:
    m = {'vanilla': vanilla, 'lemon': MAT['lemon'], 'cherry': MAT['cherry'], 'strawberry': MAT['straw'], 'pistachio': MAT['pist']}[nm]
    lathe2([(1.0, FZ + 0.08), (1.05, FZ - 0.9)], (x, 0, -196.0), MAT['chrome'], seg=20, cap=False)
    top = lathe2([(0.95, -0.2), (0.95, 0.06), (0.7, 0.16), (0.0, 0.18)], (0, 0, 0), m, seg=18, fn=noise_fn(len(nm), 0.5))
    top.location = K.B((x, FZ, -196.0))
    top.name = 'tub_' + nm
    top['dyn'] = 1
    K._statics.remove(top)
    K.marker('mk_tub_' + nm, (x, FZ, -196.0))
    text(nm.upper(), (x, FZ + 0.06, -194.3), 0.26, MAT['eye'], depth=0.02, upright=False)
# waffle debris piled on the pistachio tub (Nico)
deb = []
r_ = random.Random(9)
for i in range(6):
    b = K.box((r_.uniform(0.6, 1.1), 0.18, r_.uniform(0.5, 0.9)), (0, 0, 0), MAT['waffle'], bevel=0.05, segments=1, col=None)
    tf(b, (30.9 + r_.uniform(-0.5, 0.5), FZ + 0.25 + i * 0.17, -196.0 + r_.uniform(-0.4, 0.4)), yaw=r_.uniform(0, PI), roll=r_.uniform(-0.4, 0.4))
    deb.append(b)
deb.append(lathe2([(0.0, 0.0), (0.25, 0.0), (0.9, 2.2), (0.95, 2.4), (0.0, 2.4)], (0, 0, 0), MAT['waffle'], seg=16))
tf(deb[-1], (30.6, FZ + 0.9, -196.3), roll=1.2, yaw=0.5)
K.join(deb, dyn='debris')
# the staff pit: wooden floor, a stepladder up to the left freezer, a shelf of cone boxes, the staff door
K.slab((2.0, 0.0, -206.0), (32.0, 0.08, -192.0), MAT['wood'], bevel=0.0, col=None)
for i in range(8):
    x = 11.0 - i * 1.0
    top = (i + 1) * (FZ / 8)
    K.slab((x - 0.5, top - 0.3, -205.6), (x + 0.5, top, -200.2), MAT['stick'], bevel=0.05)
K.slab((3.0, 0, -205.9), (3.3, FZ + 0.6, -205.6), MAT['chrome'], bevel=0.02, col=None)
K.slab((3.0, 0, -200.4), (3.3, FZ + 0.6, -200.1), MAT['chrome'], bevel=0.02, col=None)
for i in range(4):
    K.slab((23.0, 1.0 + i * 1.8, -205.9), (31.5, 1.15 + i * 1.8, -203.9), MAT['stick'], bevel=0.03, col=None)
    for j in range(5):
        K.box((1.3, 1.1, 1.6), (23.9 + j * 1.6, 1.15 + i * 1.8 + 0.55, -204.9), MAT['paper'], bevel=0.06, segments=1, col=None)
K.col_box((23.0, 0, -206.0), (31.5, 7.0, -203.9))
sd = K.join([K.box((0.95, 5.6, 0.3), (15.55 + i * 0.97, 2.8, -206.25), MAT['sign'], bevel=0.06, segments=1, col=None) for i in range(4)] +
            [K.box((3.6, 0.9, 0.08), (17.0, 3.6, -206.06), WHITE, bevel=0.02, segments=1, col=None)], dyn='staff_door')
text('STAFF ONLY', (17.0, 3.6, -206.0), 0.42, MAT['red'], depth=0.03)
K.marker('mk_staff_door', (17.0, 0, -206.3))
text('THE TRIO KNOWS THE WAY', (17.0, 6.6, -205.95), 0.5, MAT['purple'], depth=0.03)
# the menu board (chalkboard) above the right freezer, with today's trio
K.slab((19.0, 11.6, -206.0), (31.6, 17.0, -205.7), MAT['sign'], bevel=0.12)
K.slab((18.8, 11.4, -206.0), (31.8, 11.7, -205.5), MAT['stick'], bevel=0.05, col=None)
text("TODAY'S TRIO", (25.3, 16.2, -205.65), 0.6, MAT['lace'], depth=0.02)
lathe2([(0.0, 0.0), (0.12, 0.0), (0.7, 1.6), (0.75, 1.7), (0.0, 1.7)], (22.0, 11.9, -205.6), MAT['waffle'], seg=12)
for i, (m, nm) in enumerate(((MAT['lemon'], 'LEMON'), (MAT['pist'], 'PISTACHIO'), (MAT['cherry'], 'BLACK CHERRY'))):
    y = 13.95 + i * 0.75
    K.sphere(0.55, (22.0, y, -205.45), m, seg=12, scale=(1.0, 0.75, 0.5))
    text(nm, (23.2, y, -205.65), 0.36, MAT['lace'], depth=0.02, align='LEFT')
# hidden chalk numbers (Eileen): the real order — cherry 1, lemon 2, pistachio 3
for nm, i, y in (('hid_num1', '1', 13.95 + 1.5), ('hid_num2', '2', 13.95), ('hid_num3', '3', 13.95 + 0.75)):
    o = text(i, (21.0, y, -205.4), 0.55, MAT['glow'], depth=0.04, dyn=nm)
for i, (nm, pr) in enumerate((('VANILLA', '2.00'), ('STRAWBERRY', '2.50'), ('A HUG', 'FREE'))):
    text(nm + '  ' + pr, (28.5, 14.6 - i * 0.8, -205.65), 0.3, MAT['lace'], depth=0.02)
# shelf over the board: sprinkle jars (and photo #3, reachable with the high scoop)
K.slab((19.0, 17.6, -206.0), (31.6, 18.0, -204.0), MAT['stick'], bevel=0.06)
for i, m in enumerate((MAT['straw'], MAT['lemon'], MAT['purple'], MAT['pist'])):
    lathe2([(0.55, 0.0), (0.6, 0.1), (0.6, 1.4), (0.35, 1.6), (0.35, 1.8), (0.0, 1.8)], (20.0 + i * 1.6, 18.0, -205.0), MAT['glass'], seg=14)
    lathe2([(0.5, 0.05), (0.5, 1.1), (0.0, 1.1)], (20.0 + i * 1.6, 18.0, -205.0), m, seg=12)
K.marker('photo3', (28.5, 18.6, -205.0))
# cones as towers, scoops as bounce pads: three in the dipper well, one high one on the right freezer
def cone_tower(x, y, z, h, m, name, bounce):
    lathe2([(0.0, 0.0), (0.18, 0.0), (0.95, h), (1.02, h + 0.2), (0.85, h + 0.25)], (x, y, z), MAT['waffle'], seg=18)
    lathe2([(1.05, 0.0), (1.12, 0.3), (1.0, 0.85), (0.62, 1.28), (0.0, 1.4)], (x, y + h + 0.05, z), m, seg=18,
           fn=lambda a, k, rr, hh: (1 + 0.08 * math.sin(a * 5) * (k <= 1), -0.2 * abs(math.sin(a * 5)) * (k == 0)))
    K.col_cyl((x, y, z), 0.45, h)
    K.col_cyl((x, y + h, z), 1.0, 1.4, bounce=bounce)
    K.marker('scoop_' + name, (x, y + h + 1.4, z))
cone_tower(13.9, 6.0, -188.2, 4.2, MAT['straw'], 'w1', 12)
cone_tower(16.6, 6.0, -189.8, 4.2, MAT['lemon'], 'w2', 12)
cone_tower(18.8, 6.0, -187.9, 4.2, MAT['pist'], 'w3', 12)
cone_tower(25.5, FZ, -199.3, 3.2, MAT['cherry'], 'high', 15)
# counter clutter: napkin dispenser, spoon cup, sprinkles shaker, register, tip jar (breakable), the stranded kite
K.slab((2.2, CT, -191.6), (4.8, CT + 2.4, -189.8), MAT['chrome'], bevel=0.2)
K.slab((2.4, CT + 2.4, -191.4), (4.6, CT + 2.75, -190.0), WHITE, bevel=0.05, col=None)
lathe2([(0.7, 0.0), (0.75, 1.8), (0.0, 1.8)], (9.8, CT, -191.0), MAT['glass'], seg=16)
for i in range(5):
    sp = K.join([K.cyl(0.07, 2.6, (0, 0, 0), MAT['straw'] if i % 2 else MAT['pist'], seg=6, col=None), K.sphere(0.25, (0, 2.6, 0), MAT['straw'] if i % 2 else MAT['pist'], seg=8, scale=(1, 0.4, 1.4))])
    tf(sp, (9.8 + math.cos(i) * 0.3, CT + 0.2, -191.0 + math.sin(i) * 0.3), roll=0.15 * math.cos(i * 2), pitch=0.15 * math.sin(i * 2))
K.col_cyl((9.8, CT, -191.0), 0.75, 1.8)
lathe2([(0.0, 0.0), (0.6, 0.0), (0.65, 2.0), (0.45, 2.4), (0.0, 2.5)], (7.2, CT, -191.2), MAT['purple'], seg=16)
K.col_cyl((7.2, CT, -191.2), 0.6, 2.5)
K.slab((27.8, CT, -191.8), (31.6, CT + 2.4, -188.8), MAT['paintb'], bevel=0.25)
K.slab((28.0, CT + 2.4, -191.6), (31.4, CT + 3.3, -190.6), MAT['paintb'], bevel=0.2, col=None)
for i in range(9):
    K.box((0.5, 0.18, 0.45), (28.5 + (i % 3) * 0.75, CT + 2.5, -189.5 + (i // 3) * -0.5), WHITE, bevel=0.05, segments=1, col=None)
tip = K.join([lathe2([(0.0, 0.0), (1.0, 0.0), (1.05, 1.6), (0.85, 1.9), (0.9, 2.2), (0.0, 2.2)], (0, 0, 0), MAT['glass'], seg=16),
              K.cyl(0.85, 0.7, (0, 0.02, 0), MAT['lemon'], seg=14, col=None),
              text('TIPS :)', (0, 1.2, 1.06), 0.3, MAT['purple'], depth=0.02)], dyn='tipjar')
tip.location = K.B((23.0, CT, -190.6))
# the kite that got stuck on the counter (its string runs up to the keep)
kite = K.join([K.extrude([(0, 2.2), (1.5, 0), (0, -3.0), (-1.5, 0)], 0, 0.05, MAT['red'], bevel=0.0, col=None),
               K.box((0.12, 0.12, 5.2), (0, 0.06, -0.4), MAT['stick'], bevel=0.03, segments=1, col=None),
               K.box((3.0, 0.12, 0.12), (0, 0.06, 0.0), MAT['stick'], bevel=0.03, segments=1, col=None)])
tf(kite, (5.6, CT + 1.6, -191.4), pitch=1.2, yaw=0.3)
tube([(5.6, CT + 0.2, -190.0), (4.6, CT + 0.05, -188.6), (3.6, CT + 0.1, -187.2), (2.4, CT + 0.05, -186.4)], 0.05, MAT['lace'], seg=4)
for i in range(4):
    K.box((0.7, 0.5, 0.15), (3.8 - i * 0.6, CT + 0.2, -187.4 + i * 0.3), MAT['purple'] if i % 2 else MAT['lemon'], bevel=0.05, segments=1, col=None)
# outside: crates up to the left counter, an A-frame sign, a dropped cone melting into the sand
for i in range(5):
    x0 = -13.0 + i * 2.6
    K.slab((x0, 0, -191.4), (x0 + 2.6, 2.2 * (i + 1), -186.6), MAT['wood'], bevel=0.12)
    text('CONES', (x0 + 1.3, 2.2 * (i + 1) - 1.1, -186.55), 0.4, MAT['red'], depth=0.03)
K.slab((-0.4, 10.6, -191.4), (1.0, 11.0, -186.6), MAT['wood'], bevel=0.05)
af = K.join([K.box((3.0, 4.6, 0.15), (0, 2.2, 0.75), MAT['sign'], bevel=0.05, segments=1, col=None),
             K.box((3.0, 4.6, 0.15), (0, 2.2, -0.75), MAT['sign'], bevel=0.05, segments=1, col=None),
             text('ICE COLD', (0, 3.2, 0.86), 0.42, MAT['lace'], depth=0.02),
             text('& LOVELY', (0, 2.4, 0.86), 0.42, MAT['lace'], depth=0.02)])
tf(af, (24.0, 0, -176.0), yaw=-0.3)
dc = lathe2([(0.0, 0.0), (0.3, 0.0), (1.3, 3.6), (1.4, 3.8), (0.0, 3.8)], (0, 0, 0), MAT['waffle'], seg=16)
tf(dc, (8.2, 1.2, -174.0), roll=-1.75, yaw=0.6)
K.sphere(1.6, (6.0, 0.3, -172.5), MAT['straw'], seg=16, scale=(1.3, 0.45, 1.2))
K.sphere(2.4, (6.4, 0.02, -172.0), MAT['straw'], seg=16, scale=(1.4, 0.03, 1.1))
checkpoint('stand', (6.5, CT, -188.0), (-2.6, 0, -2.4))
checkpoint('freezer', (25.0, FZ, -193.4), (-2.2, 0, 0))


# ================================================================ A6  THE PIER
print('A6 pier…')
WOOD = MAT['wood']
DY = 3.0
plank_t = hide_templ(K.box((8.0, 0.26, 0.86), (0, 0, 0), WOOD, bevel=0.06, segments=1, col=None))
plank_w = hide_templ(K.box((18.0, 0.26, 0.86), (0, 0, 0), WOOD, bevel=0.06, segments=1, col=None))
plank_s = hide_templ(K.box((3.6, 0.26, 0.86), (0, 0, 0), WOOD, bevel=0.06, segments=1, col=None))
def deck(z0, z1, x0=13.0, x1=21.0, templ=None, y=DY):
    """Planked deck between z0 > z1 with a collider."""
    K.col_box((x0, y - 0.3, z1), (x1, y, z0))
    z = z0 - 0.48
    r = random.Random(int(z0))
    while z > z1 + 0.3:
        cpy(templ or plank_t, ((x0 + x1) / 2, y - 0.13 + r.uniform(-0.03, 0.02), z), yaw=r.uniform(-0.01, 0.01))
        z -= 0.96
    for x in (x0 + 0.6, x1 - 0.6):
        K.slab((x - 0.25, y - 1.1, z1), (x + 0.25, y - 0.26, z0), MAT['drift'], bevel=0.05, col=None)
def piling(x, z, top=DY + 1.6):
    K.cyl(0.42, top + 5.0, (x, -5.0, z), MAT['drift'], seg=10, col=None)
    K.cyl(0.46, 1.2, (x, -1.5, z), MAT['weed'], seg=10, col=None)
    cpy(T_barn, (x + 0.4, -0.3, z), roll=PI / 2, s=0.9)
    cpy(T_mussel, (x - 0.35, -0.7, z + 0.1), yaw=0.4, pitch=0.3, s=1.2)
# ramp out of the staff door, then the deck sections (two broken holes)
K.col_ramp((13.0, 0.0, -214.0), (21.0, DY, -206.6), axis='z', up=-1)
ang = math.atan2(DY, 7.4)
for i in range(8):
    z = -207.1 - i * 0.92
    cpy(plank_t, (17.0, DY * (-206.6 - z) / 7.4 - 0.12, z), pitch=-ang)
deck(-214.0, -221.0)
deck(-223.5, -229.0)
deck(-229.0, -232.0, x0=17.4, x1=21.0, templ=plank_s)
deck(-232.0, -260.0)
deck(-268.0, -300.0, x0=8.0, x1=26.0, templ=plank_w)
# splintered plank ends at the holes
for z, x0, x1 in ((-221.1, 13, 21), (-223.4, 13, 21), (-229.1, 13, 17.4), (-231.9, 13, 17.4)):
    r = random.Random(int(z * 7))
    x = x0 + 0.5
    while x < x1 - 0.4:
        l = r.uniform(0.3, 1.3)
        dz = -l / 2 if z > -222 or (-230 < z < -229) else l / 2
        K.box((0.7, 0.2, l), (x, DY - 0.12, z + dz), WOOD, bevel=0.03, segments=1, col=None, yaw=r.uniform(-0.15, 0.15))
        x += 1.1
# pilings, railing posts and rails (left rail open where the rods lean)
for z in range(-212, -262, -6):
    for x in (13.2, 20.8):
        piling(x, z)
for z in range(-270, -302, -6):
    for x in (8.2, 25.8):
        piling(x, z)
for (z0, z1) in ((-207, -221), (-223.5, -260)):
    for x in (13.2, 20.8):
        tube([(x, DY + 1.55, z0), (x, DY + 1.55, z1)], 0.11, MAT['drift'], seg=6)
        tube([(x, DY + 0.8, z0), (x, DY + 0.8, z1)], 0.08, MAT['drift'], seg=6)
for x in (8.2, 25.8):
    tube([(x, DY + 1.55, -268), (x, DY + 1.55, -300)], 0.11, MAT['drift'], seg=6)
tube([(8.2, DY + 1.55, -300), (25.8, DY + 1.55, -300)], 0.11, MAT['drift'], seg=6)
for (x0, z0, x1, z1) in ((13, -207, 13.4, -260), (20.6, -207, 21, -260), (8, -268, 8.4, -300), (25.6, -268, 26, -300), (8, -300.4, 26, -300)):
    wall_inv((x0, DY, z1), (x1, DY + 30, z0))
# lamp posts with lanterns along the pier
for z in (-216, -240, -262.5, -282):
    for x in ((13.4,) if z != -282 else (8.6, 25.4)):
        K.cyl(0.16, 7.0, (x, DY, z), MAT['blackm'], seg=8, col=None)
        tube([(x, DY + 7.0, z), (x + 0.6, DY + 7.6, z), (x + 1.2, DY + 7.3, z)], 0.07, MAT['blackm'], seg=4)
        lathe2([(0.0, 0.0), (0.3, 0.05), (0.35, 0.6), (0.0, 0.7)], (x + 1.2, DY + 6.4, z), MAT['glow'], seg=10)
        lathe2([(0.45, 0.0), (0.0, 0.35)], (x + 1.2, DY + 7.05, z), MAT['blackm'], seg=10)
# props: bench, lifebuoy, rope coil, fish crates, bait bucket, tackle box
K.slab((19.0, DY, -226.5), (20.6, DY + 1.1, -224.2), MAT['stick'], bevel=0.08)
K.slab((20.3, DY + 1.1, -226.5), (20.6, DY + 2.4, -224.2), MAT['stick'], bevel=0.06, col=None)
lb = K.torus(1.1, 0.32, (0, 0, 0), WHITE, seg=24, seg2=10, axis='x')
tf(lb, (13.0, DY + 2.2, -236.0))
for i in range(4):
    band = K.cyl(0.36, 0.5, (0, 0, 0), MAT['red'], seg=10, col=None)
    a = TAU * i / 4 + PI / 4
    tf(band, (13.0, DY + 2.2 + math.sin(a) * 1.1, -236.0 + math.cos(a) * 1.1), pitch=a + PI / 2)
for i in range(5):
    K.torus(0.8 - i * 0.03, 0.12, (19.6, DY + 0.12 + i * 0.22, -248.0), MAT['rope'], seg=16, seg2=5)
for i, (x, z) in enumerate(((19.4, -253.0), (19.4, -255.2), (19.6, -254.1))):
    y = DY + (1.2 if i == 2 else 0.0)
    K.slab((x - 1.0, y, z - 0.9), (x + 1.0, y + 1.2, z + 0.9), MAT['drift'], bevel=0.08)
    text('FRESH FISH', (x, y + 0.6, z + 0.92), 0.22, MAT['eye'], depth=0.02)
lathe2([(0.0, 0.0), (0.7, 0.0), (0.85, 1.2), (0.9, 1.3), (0.0, 1.3)], (15.0, DY, -234.6), MAT['lemon'], seg=16)
K.col_cyl((15.0, DY, -234.6), 0.75, 1.3)
# fishing rods leaning over the railing: their swinging hooks are pendulums (dyn hook1..3)
HOOKS = []
for i, z in enumerate((-240.0, -246.0, -252.0)):
    butt = (13.4, DY + 0.6, z + 0.4)
    tip = (17.0, DY + 9.2, z)
    tube([butt, (14.6, DY + 5.0, z + 0.25), tip], 0.11, MAT['eye'], seg=6)
    K.cyl(0.24, 1.6, (13.5, DY + 0.3, z + 0.4), MAT['stick'], seg=10, col=None)
    K.cyl(0.38, 0.4, (13.9, DY + 1.6, z + 0.35), MAT['chrome'], seg=14, axis='x', col=None)
    K.cyl(0.32, 1.2, (12.9, DY - 0.2, z + 0.4), MAT['blackm'], seg=10, col=None)
    pivot = (17.0, DY + 9.2, z)
    L = 8.0
    parts = [tube([pivot, (pivot[0], pivot[1] - L + 0.6, pivot[2])], 0.025, MAT['lace'], seg=4)]
    lure = lathe2([(0.0, 0.0), (0.22, 0.15), (0.3, 0.55), (0.22, 0.9), (0.0, 1.05)], (pivot[0], pivot[1] - L - 0.4, pivot[2]), [MAT['red'], MAT['lemon'], MAT['purple']][i], seg=10)
    parts.append(lure)
    parts.append(K.sphere(0.09, (pivot[0] + 0.18, pivot[1] - L + 0.35, pivot[2] + 0.12), MAT['eye'], seg=6))
    for a in (0.0, 2.1, 4.2):
        parts.append(tube([(pivot[0], pivot[1] - L - 0.35, pivot[2]), (pivot[0] + math.cos(a) * 0.25, pivot[1] - L - 0.7, pivot[2] + math.sin(a) * 0.25),
                           (pivot[0] + math.cos(a) * 0.45, pivot[1] - L - 0.5, pivot[2] + math.sin(a) * 0.45)], 0.04, MAT['chrome'], seg=4))
    parts.append(K.sphere(0.16, (pivot[0], pivot[1] - L + 0.7, pivot[2]), MAT['red'], seg=8))
    h = K.join(parts, dyn='hook%d' % (i + 1))
    K.origin_to(h, pivot)
    K.marker('pivot%d' % (i + 1), pivot)
# the gangway gap: a raised plank bridge (dyn), its gantry, and two bait-lid buttons far away on either side
GZ0, GZ1 = -260.0, -268.0
gw = [cpy(plank_t, (17.0, DY - 0.13, GZ0 - 0.48 - i * 0.96)) for i in range(8)]
for x in (13.3, 20.7):
    gw.append(K.box((0.25, 0.9, 8.0), (x, DY + 0.35, (GZ0 + GZ1) / 2), MAT['drift'], bevel=0.06, segments=1, col=None))
for o in gw:
    if o in K._statics:
        K._statics.remove(o)
gwo = K.join(gw, dyn='gangway')
if gwo in K._statics:
    K._statics.remove(gwo)
K.origin_to(gwo, (17.0, DY - 0.13, GZ0))
for x in (12.6, 21.4):
    K.cyl(0.35, 12.0, (x, DY - 6, GZ0 + 0.6), MAT['drift'], seg=10, col=None)
K.box((9.6, 0.6, 0.6), (17.0, DY + 6.2, GZ0 + 0.6), MAT['drift'], bevel=0.1, segments=1, col=None)
for x in (13.6, 20.4):
    K.cyl(0.45, 0.4, (x, DY + 5.6, GZ0 + 0.6), MAT['chrome'], seg=12, axis='x', col=None)
for nm, (x, z) in (('btnA', (14.6, -235.6)), ('btnB', (19.6, -293.0))):
    b = lathe2([(0.0, 0.18), (0.85, 0.18), (0.9, 0.1), (0.92, 0.0)], (0, 0, 0), MAT['red'], seg=20, fn=lambda a, k, r, h: (1 + 0.04 * (k >= 2) * abs(math.sin(a * 8)), 0))
    K._statics.remove(b)
    b.location = K.B((x, DY, z))
    b.name = nm
    b['dyn'] = 1
    K.marker('mk_' + nm, (x, DY, z))
    text('HOLD THE BRIDGE', (x, DY + 0.02, z + 1.3), 0.25, WHITE, depth=0.02, upright=False, yaw=PI if nm == 'btnB' else 0.0)
# end platform: the bait shed and crates up to its roof, the big rod whose line is the zipline
K.slab((8.6, DY, -299.2), (14.6, DY + 6.0, -290.8), MAT['paintw'], bevel=0.12)
for i in range(7):
    K.box((0.12, 6.0, 0.2), (8.6 + i * 1.0, DY + 3.0, -290.7), MAT['drift'], bevel=0.02, segments=1, col=None)
K.slab((8.2, DY + 6.0, -299.6), (15.0, DY + 6.2, -290.4), MAT['paintb'], bevel=0.08)
K.slab((10.4, DY, -290.85), (12.6, DY + 4.0, -290.6), MAT['sign'], bevel=0.05, col=None)
text('BAIT & TACKLE', (11.6, DY + 4.9, -290.55), 0.45, MAT['red'], depth=0.03)
for i, h in enumerate((1.3, 2.5, 3.7, 4.9)):
    z0 = -291.0 - i * 2.0
    K.slab((14.8, DY, z0 - 2.0), (16.8, DY + h, z0), MAT['drift'], bevel=0.1)
    text('BAIT', (16.85, DY + h - 0.6, z0 - 1.0), 0.3, MAT['eye'], depth=0.02, yaw=PI / 2)
ROD_TIP = (12.0, DY + 11.0, -301.0)
tube([(11.0, DY + 6.4, -297.0), (11.4, DY + 8.8, -299.0), ROD_TIP], 0.16, MAT['eye'], seg=6)
K.cyl(0.3, 1.6, (11.0, DY + 6.2, -297.0), MAT['stick'], seg=10, col=None)
ZIP = [(11.6, DY + 6.2 + 2.1, -297.4), (13.4, 6.2, -305.0), (16.0, 3.3, -314.0)]
for i, p in enumerate(ZIP):
    K.marker('zip%d' % i, p)
tube([ROD_TIP, (11.7, DY + 8.5, -298.0), (13.4, 6.45, -305.0), (16.0, 3.55, -314.0), (16.0, 0.9, -314.6)], 0.035, MAT['lace'], seg=4, res=6)
checkpoint('pier', (17.0, DY, -217.5), (-2.8, 0, 0))
checkpoint('hooks', (17.0, DY, -234.0), (2.6, 0, 1.0))
checkpoint('gang', (17.0, DY, -271.0), (-2.8, 0, 0))
# the floating jetty and the rowing boat (dyn, a moving platform)
JY = 0.8
K.col_box((10.0, JY - 0.3, -320.0), (22.0, JY, -312.0))
for i in range(9):
    cpy(plank_t, (16.0, JY - 0.13, -312.45 - i * 0.92), s=(1.5, 1, 1))
for x in (11.0, 21.0):
    for z in (-313.5, -318.5):
        K.cyl(0.9, 2.4, (x, -0.5, z), MAT['cooler'], seg=14, axis='x', col=None)
for x in (10.4, 21.6):
    K.cyl(0.25, 2.4, (x, JY - 0.6, -312.4), MAT['drift'], seg=8, col=None)
    tube([(x, JY + 1.6, -312.4), (x * 0.5 + 8.5, JY + 0.6, -310.0), (x * 0.4 + 10, DY - 1.5, -300.2)], 0.08, MAT['rope'], seg=4)
checkpoint('jetty', (16.0, JY, -316.0), (-3.0, 0, 0))
BOAT0 = (16.0, 0.85, -324.5)
K.marker('boat0', BOAT0)
K.marker('boat1', (16.0, 0.85, -340.5))
def hull(u, v):
    zz = -4.6 + 9.2 * v
    t = abs(2 * v - 1)
    w = 2.05 * (1 - t ** 2.4) ** 0.55 if v > 0.5 else 2.05 * (1 - t ** 3.5) ** 0.5
    th = -PI / 2 + PI * u
    d = 1.25 * (1 - 0.35 * t ** 2)
    return (math.sin(th) * w, 1.75 - d * math.cos(th) ** 0.9 if math.cos(th) > 0 else 1.75, zz)
bparts = [grid_surface(16, 18, hull, MAT['paintb'], name='hull')]
bparts.append(grid_surface(16, 18, lambda u, v: (hull(u, v)[0] * 0.92, hull(u, v)[1] + 0.06, hull(u, v)[2] * 0.97), MAT['stick'], name='hullin'))
gun = [hull(0.0, j / 18) for j in range(19)] + [hull(1.0, (18 - j) / 18) for j in range(19)]
bparts.append(tube([(p[0], p[1] + 0.05, p[2]) for p in gun[::2]], 0.13, MAT['stick'], seg=6, closed=True))
bparts.append(K.box((3.4, 0.2, 9.0 * 0.0 + 7.6), (0, 0.95, 0), MAT['stick'], bevel=0.05, segments=1, col=None))
for z in (-1.8, 1.6):
    bparts.append(K.box((3.8, 0.22, 0.9), (0, 1.45, z), MAT['stick'], bevel=0.06, segments=1, col=None))
for s in (-1, 1):
    bparts.append(K.cyl(0.07, 6.5, (s * 1.0, 1.75, 0.4), MAT['stick'], seg=6, axis='z', col=None))
    blade = K.box((0.08, 0.5, 1.6), (s * 1.0, 1.75, 4.1), MAT['stick'], bevel=0.04, segments=1, col=None)
    bparts.append(blade)
bparts.append(text('LITTLE BAT', (2.08, 1.25, -2.4), 0.36, WHITE, depth=0.03, yaw=PI / 2))
bparts.append(lathe2([(0.0, 0.0), (0.25, 0.05), (0.28, 0.5), (0.0, 0.6)], (0.0, 1.5, -1.8), MAT['glow'], seg=10))
boat = K.join(bparts, dyn='boat')
if boat in K._statics:
    K._statics.remove(boat)
K.origin_to(boat, (0, 0, 0))
boat.location = K.B((BOAT0[0], -0.15, BOAT0[2]))       # floor top at 0.9; the JS collider is 0.7..1.0 around boat0


# ================================================================ A7  THE LIGHTHOUSE
print('A7 lighthouse…')
LC = (16.0, -366.0)                     # centre (x, z)
LB = 2.5                                # floor inside
TOP = 31.5                              # lamp-room floor / gallery
R_IN = 5.0
def r_out(y):
    return 7.0 - 1.2 * (y - LB) / (TOP - LB)
# dock, island ground, plinth and steps
K.col_box((12.0, JY - 0.3, -351.0), (20.0, JY, -344.6))
for i in range(7):
    cpy(plank_t, (16.0, JY - 0.13, -345.1 - i * 0.92))
for x in (12.2, 19.8):
    for z in (-345.0, -350.6):
        K.cyl(0.3, 4.0, (x, -2.5, z), MAT['drift'], seg=8, col=None)
K.slab((-4.0, -3.5, -388.0), (36.0, JY, -351.0), ROCK, bevel=0.8)
K.cyl(9.5, LB + 3.5, (LC[0], -3.5, LC[1]), MAT['paintw'], seg=40, bevel=0.15)
K.torus(9.5, 0.2, (LC[0], LB - 0.05, LC[1]), MAT['paintb'], seg=40, seg2=5)
K.stairs((LC[0], JY, -351.4), 'z-', 5, (LB - JY) / 5, 1.02, 4.2, MAT['paintw'])
for i, (x, z, r, t) in enumerate([(-1, -356, 5, 3.6), (0, -372, 6, 4.4), (3, -384, 5, 3.0), (31, -358, 5, 3.2), (33, -374, 6, 4.8), (28, -386, 5, 3.4),
                                 (8, -388, 4, 2.2), (22, -389, 4.5, 2.6), (26, -352, 3, 1.8), (5, -351, 3, 1.6)]):
    rock(x, z, r, t, 600 + i, m=ROCKW if i % 2 else ROCK, base=-3.5, col=False)
    scatter_on(T_barn, 4, (x - r, x + r), (z - r, z + r), t - 0.3, 650 + i, s=(0.6, 1.1))
for i in range(3):
    cpy(T_gull, [(1.0, 4.4, -373.0), (32.0, 4.8, -375.0), (4.0, 3.0, -384.5)][i], yaw=[0.5, -2.0, 2.8][i], s=0.9)
scatter_on(T_weeds[0], 8, (-2, 34), (-387, -353), -0.6, 70)
# the message in a bottle, washed up between the rocks (dyn item, heavy: Nico carries it)
bot = K.join([lathe2([(0.0, 0.0), (0.62, 0.0), (0.7, 0.12), (0.7, 1.7), (0.5, 2.1), (0.26, 2.35), (0.26, 2.75), (0.3, 2.8), (0.0, 2.8)], (0, 0, 0), MAT['glass'], seg=18),
              K.cyl(0.25, 0.45, (0, 2.6, 0), MAT['stick'], seg=10, col=None),
              K.cyl(0.32, 1.5, (0, 0.4, 0), MAT['paper'], seg=12, col=None),
              tube([(0.0, 2.3, 0.0), (0.25, 1.9, 0.1), (0.1, 1.6, 0.3)], 0.03, MAT['red'], seg=4)], dyn='bottle')
K.origin_bottom(bot)
bot.location = K.B((27.0, JY, -357.0))
K.marker('mk_bottle', (27.0, JY, -357.0))
checkpoint('island', (16.0, JY, -348.0), (-2.6, 0, 0))
# the tower: banded black / white, door at the front (+z), little windows up the spiral
DOOR_A = PI / 2
def wall_band(y0, y1, m, gap=None):
    a0, a1 = (gap[1], gap[0] + TAU) if gap else (0.0, TAU)
    closed = gap is None
    nu = 40
    def outer(u, v):
        a = a0 + (a1 - a0) * u
        y = y0 + (y1 - y0) * v
        r = r_out(y)
        return (LC[0] + math.cos(a) * r, y, LC[1] + math.sin(a) * r)
    def inner(u, v):
        a = a0 + (a1 - a0) * u
        y = y0 + (y1 - y0) * v
        return (LC[0] + math.cos(a) * R_IN, y, LC[1] + math.sin(a) * R_IN)
    grid_surface(nu, 1, outer, m, name='lh', closed_u=closed)
    grid_surface(nu, 1, inner, MAT['paintw'], name='lhi', closed_u=closed)
    if gap:
        for a in gap:
            K.poly_mesh([(LC[0] + math.cos(a) * R_IN, y0, LC[1] + math.sin(a) * R_IN), (LC[0] + math.cos(a) * r_out(y0), y0, LC[1] + math.sin(a) * r_out(y0)),
                         (LC[0] + math.cos(a) * r_out(y1), y1, LC[1] + math.sin(a) * r_out(y1)), (LC[0] + math.cos(a) * R_IN, y1, LC[1] + math.sin(a) * R_IN)], [(0, 1, 2, 3)], MAT['paintw'])
GAP = (DOOR_A - 0.25, DOOR_A + 0.25)
wall_band(LB, LB + 4.0, MAT['paintb'], gap=GAP)
wall_band(LB + 4.0, LB + 7.25, MAT['paintb'])
bands = [LB + 7.25, LB + 14.5, LB + 21.75, TOP]
for i in range(3):
    wall_band(bands[i], bands[i + 1], MAT['paintw'] if i % 2 == 0 else MAT['paintb'])
for y in (LB + 7.25, LB + 14.5, LB + 21.75):
    K.torus(r_out(y) + 0.05, 0.14, (LC[0], y, LC[1]), MAT['red'], seg=40, seg2=5)
ring_cols(LC, LB, TOP + 0.5, R_IN, R_IN + 1.6, n=28, skip=lambda a: abs(((a - DOOR_A + PI) % TAU) - PI) < 0.3)
K.col_box((LC[0] - 1.3, LB + 4.0, LC[1] + R_IN), (LC[0] + 1.3, LB + 8.0, LC[1] + 7.2))
# door frame, a lantern over the door, the name plate
for s_ in (-1, 1):
    K.slab((LC[0] + s_ * 1.45 - 0.25, LB, LC[1] + 6.8), (LC[0] + s_ * 1.45 + 0.25, LB + 4.3, LC[1] + 7.2), MAT['red'], bevel=0.08, col=None)
K.slab((LC[0] - 1.8, LB + 4.0, LC[1] + 6.75), (LC[0] + 1.8, LB + 4.5, LC[1] + 7.25), MAT['red'], bevel=0.08, col=None)
text('LUNA POINT', (LC[0], LB + 5.4, LC[1] + 7.05), 0.7, WHITE, depth=0.05)
lathe2([(0.0, 0.0), (0.4, 0.05), (0.45, 0.8), (0.0, 0.9)], (LC[0], LB + 6.0, LC[1] + 7.3), MAT['glow'], seg=10)
for k in range(6):
    a = DOOR_A + 0.9 + k * 1.1
    y = LB + 6.5 + k * 4.0
    rr = r_out(y) + 0.02
    w = K.plane((0.9, 1.5), (0, 0, 0), MAT['glow'] if k % 2 else MAT['eye'], pitch=90)
    tf(w, (LC[0] + math.cos(a) * rr, y, LC[1] + math.sin(a) * rr), yaw=math.atan2(math.cos(a), math.sin(a)))
# interior: floor, central column, spiral stairs (wedge steps, three box colliders each)
K.cyl(R_IN + 0.2, 0.1, (LC[0], LB - 0.1, LC[1]), MAT['wood'], seg=32, col=None)
lathe2([(1.25, 0.0), (1.15, 0.3), (1.15, TOP - LB), (0.0, TOP - LB)], (LC[0], LB, LC[1]), MAT['paintw'], seg=20)
K.col_cyl((LC[0], LB, LC[1]), 1.15, TOP - LB)
LAND = 17.0
NSTEP = 43
RISE = (LAND - LB) / NSTEP
DA = TAU / 16
A0 = 0.3 - (NSTEP - 1) * DA
STEP_POS = []
for k in range(NSTEP):
    a = A0 + k * DA
    top = LB + (k + 1) * RISE
    y0 = LB if k < 3 else top - 0.45
    pts = []
    for rr in (1.15, 5.0):
        for aa in (a - DA / 2, a + DA / 2):
            pts.append((LC[0] + math.cos(aa) * rr, LC[1] + math.sin(aa) * rr))
    p = [pts[0], pts[2], pts[3], pts[1]]
    verts = [(x, y0, z) for x, z in p] + [(x, top, z) for x, z in p]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    K.poly_mesh(verts, faces, MAT['wood'] if k % 2 else MAT['stick'])
    for rr, hh in ((1.9, 0.38), (3.0, 0.5), (4.2, 0.6)):
        x, z = LC[0] + math.cos(a) * rr, LC[1] + math.sin(a) * rr
        K.col_box((x - hh, y0, z - hh), (x + hh, top, z + hh))
    STEP_POS.append((LC[0] + math.cos(a) * 3.2, top, LC[1] + math.sin(a) * 3.2))
    if k % 2 == 0:
        x, z = LC[0] + math.cos(a) * 4.85, LC[1] + math.sin(a) * 4.85
        K.cyl(0.05, 1.1, (x, top, z), MAT['blackm'], seg=5, col=None)
for i, sp in enumerate(STEP_POS):
    K.marker('lstep%02d' % i, sp)
handrail = [(LC[0] + math.cos(A0 + k * DA) * 4.85, LB + (k + 1) * RISE + 1.1, LC[1] + math.sin(A0 + k * DA) * 4.85) for k in range(NSTEP)]
tube(handrail[::2], 0.06, MAT['chrome'], seg=4, res=4)
# landing at 17 m: a ring floor except the sector above the last steps
OPEN_A0, OPEN_A1 = A0 + 34 * DA - 0.15, A0 + 42 * DA + 0.35
def in_open(a):
    a = (a - OPEN_A0) % TAU
    return a < (OPEN_A1 - OPEN_A0)
cells = []
for ix in range(-5, 5):
    for iz in range(-5, 5):
        cx, cz = ix + 0.5, iz + 0.5
        r = math.hypot(cx, cz)
        if r < 1.4 or r > 5.2:
            continue
        if in_open(math.atan2(cz, cx)):
            continue
        cells.append((ix, iz))
for (ix, iz) in cells:
    K.col_box((LC[0] + ix, LAND - 0.4, LC[1] + iz), (LC[0] + ix + 1, LAND, LC[1] + iz + 1))
def ring_sector(y0, y1, r0, r1, a0, a1, m, n=24):
    vs, fs = [], []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        for rr in (r0, r1):
            for yy in (y0, y1):
                vs.append((LC[0] + math.cos(a) * rr, yy, LC[1] + math.sin(a) * rr))
    for i in range(n):
        b = i * 4
        c = b + 4
        fs += [(b + 1, c + 1, c + 3, b + 3), (b, b + 2, c + 2, c), (b + 2, b + 3, c + 3, c + 2), (b, c, c + 1, b + 1)]
    fs += [(0, 1, 3, 2), (n * 4, n * 4 + 2, n * 4 + 3, n * 4 + 1)]
    return K.poly_mesh(vs, fs, m)
ring_sector(LAND - 0.4, LAND, 1.15, R_IN, OPEN_A1, OPEN_A0 + TAU, MAT['wood'], n=28)
for i in range(14):
    a = OPEN_A0 + (OPEN_A1 - OPEN_A0) * i / 13
    if i in (0, 13):
        K.cyl(0.06, 1.1, (LC[0] + math.cos(a) * 1.4, LAND, LC[1] + math.sin(a) * 1.4), MAT['blackm'], seg=5, col=None)
checkpoint('landing', (LC[0] - 2.4, LAND, LC[1] + 2.6), (0.0, 0, 1.6))
# the vent shaft (west), its grate (Nico) and fan, up to the lamp room
_vc = (LC[0] + math.cos(2.356) * 3.2, LC[1] + math.sin(2.356) * 3.2)
VX0, VX1, VZ0, VZ1 = _vc[0] - 1.2, _vc[0] + 1.2, _vc[1] - 1.2, _vc[1] + 1.2
K.slab((VX0 - 0.4, LAND, VZ0 - 0.4), (VX1, TOP - 0.4, VZ0), MAT['chrome'], bevel=0.05)
K.slab((VX0 - 0.4, LAND, VZ1), (VX1, TOP - 0.4, VZ1 + 0.4), MAT['chrome'], bevel=0.05)
K.slab((VX0 - 0.4, LAND, VZ0), (VX0, TOP - 0.4, VZ1), MAT['chrome'], bevel=0.05)
K.slab((VX1, LAND + 2.6, VZ0 - 0.4), (VX1 + 0.3, TOP - 0.4, VZ1 + 0.4), MAT['chrome'], bevel=0.05)
for y in range(int(LAND) + 4, int(TOP), 3):
    K.slab((VX1 + 0.3, y, VZ0 - 0.45), (VX1 + 0.4, y + 0.25, VZ1 + 0.45), MAT['blackm'], bevel=0.02, col=None)
grate = K.join([K.box((0.15, 2.6, 0.12), (VX1 + 0.2, LAND + 1.3, VZ0 + 0.2 + i * 0.4), MAT['blackm'], bevel=0.02, segments=1, col=None) for i in range(6)] +
               [K.box((0.18, 0.15, 2.6), (VX1 + 0.2, LAND + y, (VZ0 + VZ1) / 2), MAT['red'], bevel=0.02, segments=1, col=None) for y in (0.3, 1.3, 2.4)], dyn='vent_grate')
fan = K.join([K.cyl(0.35, 0.3, (0, 0, 0), MAT['chrome'], seg=12, col=None)] +
             [K.box((1.2, 0.06, 0.45), (math.cos(i * TAU / 5) * 0.75, 0.15, -math.sin(i * TAU / 5) * 0.75), MAT['blackm'], bevel=0.02, segments=1, col=None, yaw=i * TAU / 5 + 0.3) for i in range(5)], dyn='vent_fan')
fan.location = K.B(((VX0 + VX1) / 2, LAND + 0.05, (VZ0 + VZ1) / 2))
K.marker('vent_min', (VX0, LAND - 0.6, VZ0))
K.marker('vent_max', (VX1, TOP + 3.2, VZ1))
# the crawl duct with the vent switch (roof at 1.62 m: only Eileen fits)
DA_ = 1.22
dcx, dcz = LC[0] + math.cos(DA_) * 3.5, LC[1] + math.sin(DA_) * 3.5
dx0, dx1, dz0, dz1 = dcx - 1.1, dcx + 1.1, dcz - 1.1, dcz + 1.1
K.slab((dx0, LAND, dz0), (dx0 + 0.5, LAND + 2.4, dz1), MAT['chrome'], bevel=0.08)
K.slab((dx1 - 0.5, LAND, dz0), (dx1, LAND + 2.4, dz1), MAT['chrome'], bevel=0.08)
K.slab((dx0, LAND, dz1 - 0.35), (dx1, LAND + 2.4, dz1), MAT['chrome'], bevel=0.08)
K.slab((dx0, LAND + 1.62, dz0), (dx1, LAND + 2.4, dz1), MAT['chrome'], bevel=0.08)
text('VENT', (dcx, LAND + 2.0, dz0 - 0.02), 0.32, MAT['red'], depth=0.03, yaw=PI)
vl = K.join([K.box((0.5, 0.7, 0.2), (dcx, LAND + 0.55, dz1 - 0.45), MAT['paintb'], bevel=0.05, segments=1, col=None)], dyn='vent_box')
vh = K.join([K.cyl(0.05, 0.6, (dcx, LAND + 0.6, dz1 - 0.65), MAT['chrome'], seg=6, col=None), K.sphere(0.1, (dcx, LAND + 1.2, dz1 - 0.65), MAT['red'], seg=8)], dyn='vent_handle')
K.origin_to(vh, (dcx, LAND + 0.6, dz1 - 0.65))
K.marker('vent_lever', (dcx, LAND, dz1 - 0.8))
# lamp room floor (hatch over the shaft), glass walls, dome, the lens; the gallery outside
for ix in range(-6, 6):
    for iz in range(-6, 6):
        cx, cz = LC[0] + ix + 0.5, LC[1] + iz + 0.5
        if math.hypot(cx - LC[0], cz - LC[1]) > 5.9:
            continue
        if VX0 - 0.2 < cx < VX1 + 0.2 and VZ0 - 0.2 < cz < VZ1 + 0.2:
            continue
        K.col_box((LC[0] + ix, TOP - 0.4, LC[1] + iz), (LC[0] + ix + 1, TOP, LC[1] + iz + 1))
ring_sector(TOP - 0.4, TOP, 1.0, 5.85, 0.0, TAU, MAT['wood'], n=40)
K.slab((VX0, TOP - 0.38, VZ0), (VX1, TOP + 0.02, VZ1), MAT['eye'], bevel=0.0, col=None)
GAL_A = -2.2                        # the glass door to the gallery faces the sunset
for i in range(16):
    a = TAU * i / 16
    K.box((0.18, 5.6, 0.18), (LC[0] + math.cos(a) * 5.0, TOP + 2.8, LC[1] + math.sin(a) * 5.0), MAT['blackm'], bevel=0.03, segments=1, col=None)
glass_gap = (GAL_A - 0.22, GAL_A + 0.22)
def glass(u, v):
    a = glass_gap[1] + (glass_gap[0] + TAU - glass_gap[1]) * u
    return (LC[0] + math.cos(a) * 5.0, TOP + 5.6 * v, LC[1] + math.sin(a) * 5.0)
grid_surface(32, 1, glass, MAT['glass'], name='lamp_glass')
ring_cols(LC, TOP, TOP + 6.0, 4.8, 5.3, n=24, skip=lambda a: abs(((a - GAL_A + PI) % TAU) - PI) < 0.3)
lathe2([(6.2, 0.0), (6.2, 0.4), (5.6, 1.0), (3.5, 2.6), (1.2, 3.6), (0.0, 3.7)], (LC[0], TOP + 5.6, LC[1]), MAT['paintb'], seg=32)
lathe2([(0.0, 0.0), (0.5, 0.1), (0.6, 0.6), (0.0, 1.0)], (LC[0], TOP + 9.2, LC[1]), MAT['chrome'], seg=12)
K.cyl(0.08, 3.0, (LC[0], TOP + 10.0, LC[1]), MAT['blackm'], seg=6, col=None)
vane = K.extrude([(-1.3, 0.0), (-0.9, 0.35), (-0.5, 0.15), (-0.2, 0.45), (0.0, 0.25), (0.2, 0.45), (0.5, 0.15), (0.9, 0.35), (1.3, 0.0), (0.7, -0.15), (0.3, -0.05), (0.0, -0.35), (-0.3, -0.05), (-0.7, -0.15)], 0, 0.08, MAT['blackm'], bevel=0.02, col=None)
tf(vane, (LC[0], TOP + 12.4, LC[1]), pitch=PI / 2, yaw=0.6)
lathe2([(1.3, 0.0), (1.3, 1.4), (0.0, 1.4)], (LC[0], TOP, LC[1]), MAT['chrome'], seg=20)
lens = lathe2([(0.0, 0.0), (1.4, 0.0), (1.9, 0.6), (2.1, 1.6), (1.9, 2.6), (1.4, 3.2), (0.0, 3.3)], (0, 0, 0), MAT['glass'], seg=24,
              fn=lambda a, k, r, h: (1 + 0.05 * abs(math.sin(h * 9)), 0))
lens.location = K.B((LC[0], TOP + 1.4, LC[1]))
lens.name = 'lens'
lens['dyn'] = 1
K._statics.remove(lens)
core = lathe2([(0.0, 0.0), (0.6, 0.2), (0.7, 1.0), (0.0, 1.4)], (LC[0], TOP + 2.3, LC[1]), MAT['glow'], seg=14)
K.col_cyl((LC[0], TOP, LC[1]), 2.0, 4.8)
# gallery outside the glass: ring floor, railing (with colliders), the bottle cradle facing the sunset
ring_sector(TOP - 0.45, TOP, 5.8, 8.6, 0.0, TAU, MAT['paintb'], n=48)
for i in range(32):
    a = TAU * i / 32
    K.cyl(0.07, 1.25, (LC[0] + math.cos(a) * 8.3, TOP, LC[1] + math.sin(a) * 8.3), MAT['blackm'], seg=6, col=None)
for y in (TOP + 0.6, TOP + 1.25):
    K.torus(8.3, 0.06, (LC[0], y, LC[1]), MAT['blackm'], seg=48, seg2=4)
for ix in range(-9, 9):
    for iz in range(-9, 9):
        cx, cz = ix + 0.5, iz + 0.5
        r = math.hypot(cx, cz)
        if 5.2 < r < 8.6:
            K.col_box((LC[0] + ix, TOP - 0.45, LC[1] + iz), (LC[0] + ix + 1, TOP, LC[1] + iz + 1))
ring_cols(LC, TOP, TOP + 3.0, 8.3, 8.9, n=36)
SOCK = (LC[0] + math.cos(GAL_A) * 7.0, TOP, LC[1] + math.sin(GAL_A) * 7.0)
K.marker('sock_bottle', SOCK)
cr = K.join([K.box((1.8, 0.5, 1.0), (0, 0.25, 0), MAT['drift'], bevel=0.1, segments=1, col=None),
             K.torus(0.55, 0.08, (-0.5, 0.6, 0), MAT['drift'], seg=12, seg2=4, axis='x'), K.torus(0.55, 0.08, (0.5, 0.6, 0), MAT['drift'], seg=12, seg2=4, axis='x')])
tf(cr, SOCK, yaw=-GAL_A + PI / 2)
checkpoint('top', (LC[0] + math.cos(GAL_A + 0.8) * 3.2, TOP, LC[1] + math.sin(GAL_A + 0.8) * 3.2), (0.0, 0, 0.0))
# the reel piece (hidden until the cork pops): a small film reel with a strip of film
reel = K.join([lathe2([(0.0, 0.0), (0.9, 0.0), (0.9, 0.1), (0.0, 0.1)], (0, -0.35, 0), MAT['chrome'], seg=28),
               lathe2([(0.0, 0.0), (0.9, 0.0), (0.9, 0.1), (0.0, 0.1)], (0, 0.25, 0), MAT['chrome'], seg=28),
               K.cyl(0.6, 0.5, (0, -0.25, 0), MAT['eye'], seg=24, col=None)] +
              [K.cyl(0.18, 0.75, (math.cos(i * TAU / 5) * 0.55, -0.4, math.sin(i * TAU / 5) * 0.55), MAT['eye'], seg=10, col=None) for i in range(5)] +
              [tube([(0.6, 0.0, 0.0), (1.2, 0.0, 0.5), (1.6, -0.3, 1.2)], 0.12, MAT['eye'], seg=4)], dyn='reel')
tf(reel, pitch=PI / 2)
reel.location = K.B((SOCK[0], TOP + 2.0, SOCK[2]))
# the sun going down over the sea: a glowing disc and a few pink clouds far out
sun = K.cyl(38.0, 1.0, (0, 0, 0), MAT['glow'], seg=40, axis='z', col=None)
tf(sun, (-160.0, 36.0, -640.0), yaw=0.25)
for (x, y, z, s_) in ((-60, 70, -520, 1.0), (90, 85, -560, 1.3), (-220, 60, -480, 0.9), (200, 55, -420, 0.8)):
    cl = K.join([K.sphere(14.0, (x + dx * s_, y + dy * s_, z), MAT['straw'], seg=12, scale=(1.6, 0.6, 1.0)) for dx, dy in ((0, 0), (16, 4), (-15, 2), (6, 8))])
    cl['shadow'] = 0


# ================================================================ FINISH
print('finish…')
for o in list(TEMPL.values()):
    bpy.data.objects.remove(o, do_unlink=True)
SHOTS = {
    'overview': ((40, 45, 40), (5, 0, -20)),
    'towels': ((14, 9, 24), (0, 2, 0)),
    'cooler': ((30, 14, -4), (15, 4, -28)),
    'cooler_in': ((8, 11, -21), (18, 1.6, -32)),
    'tide': ((40, 18, -40), (8, 0, -75)),
    'castle': ((36, 26, -98), (16, 4, -136)),
    'court': ((24, 7, -127), (14, 4, -146)),
    'stand': ((36, 22, -158), (16, 10, -195)),
    'pier': ((34, 14, -222), (16, 3, -262)),
    'light': ((45, 20, -318), (16, 14, -366)),
    'gallery': ((2, 36, -384), (16, 31, -362)),
}
if '--only-render' not in sys.argv:
    stats = []
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.get('col'):
            o.data.calc_loop_triangles()
            stats.append((len(o.data.loop_triangles), o.name))
    stats.sort(reverse=True)
    print('TRIS total', sum(t for t, _ in stats), 'objects', len(stats))
    if '--stats' in sys.argv:
        import collections
        agg = collections.Counter()
        for t, n in stats:
            agg[n.split('.')[0]] += t
        print('by kind', agg.most_common(12))
        print('top', stats[:25])
        sys.exit(0)
    K.finish('beach', ao=not FAST, ao_edge=3.0)
if RENDER:
    want = [a.split('=')[1] for a in sys.argv if a.startswith('--shots=')]
    names = want[0].split(',') if want else list(SHOTS)
    res = (640, 360) if FAST else (960, 540)
    for nm in names:
        K.render('beach', [SHOTS[nm]], res=res, samples=16 if FAST else 32, sun=(72, -150), sky=(1.0, 0.72, 0.5), strength=4.0, world=0.9, suffix='_' + nm)

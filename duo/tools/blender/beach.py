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


# ================================================================ materials (≤ 40)
MAT = {}
def M(name, *a, **k):
    MAT[name] = K.mat('b_' + name, *a, **k)
    return MAT[name]

M('sand', 0xe7cc9a, tex='beach_sand2', tile=7, rough=0.95)
M('sandwet', 0xa98a63, tex='beach_sand2', tile=6, rough=0.4, clearcoat=0.25)
M('castle', 0xd8b483, tex='sand', tile=2.2, rough=1.0, normal=1.0)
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


def star_outline(R, n=5, k=0.36, pts=60, rot=0.0):
    out = []
    for i in range(pts):
        a = TAU * i / pts + rot
        r = R * (k + (1 - k) * abs(math.cos(n * a / 2)) ** 1.6)
        out.append((math.sin(a) * r, math.cos(a) * r))
    return out


def make_starfish(size=1.0, m=None, bumps=True):
    m = m or MAT['crab']
    o = K.extrude(star_outline(size), 0, 0.22 * size, m, bevel=0.09 * size, col=None, smooth=True)
    parts = [o]
    if bumps:
        for arm in range(5):
            a = TAU * arm / 5
            for t in (0.3, 0.55, 0.78):
                parts.append(K.sphere(0.07 * size * (1.2 - t * 0.6), (math.sin(a) * size * t, 0.23 * size, math.cos(a) * size * t), MAT['shellp'], seg=8))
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
        parts.append(K.tube([(s * 0.25, 0.95, 0.42), (s * 0.3, 1.25, 0.5), (s * 0.33, 1.45, 0.48)], 0.05, MAT['crab'], seg=8))
        parts.append(K.sphere(0.13, (s * 0.33, 1.5, 0.48), MAT['eye'], seg=12))
        parts.append(K.sphere(0.045, (s * 0.36, 1.56, 0.59), MAT['white'], seg=8))
        # claws: arm + big pincer + finger
        parts.append(K.tube([(s * 0.7, 0.65, 0.35), (s * 1.05, 0.8, 0.75), (s * 0.85, 0.85, 1.05)], 0.1, MAT['crab'], seg=8))
        pin = lathe2([(0.0, 0.0), (0.24, 0.08), (0.3, 0.3), (0.24, 0.55), (0.0, 0.7)], (0, 0, 0), MAT['crab'], seg=14)
        tf(pin, (s * 0.8, 0.9, 1.05), pitch=-PI / 2 + 0.2, yaw=-s * 0.25)
        parts.append(pin)
        fin = lathe2([(0.0, 0.0), (0.1, 0.05), (0.09, 0.35), (0.0, 0.5)], (0, 0, 0), MAT['eye'], seg=10)
        tf(fin, (s * 0.92, 0.78, 1.25), pitch=-PI / 2 + 0.6, yaw=-s * 0.3)
        parts.append(fin)
        # legs (3 pairs, two segments each)
        for i, z in enumerate((0.2, -0.1, -0.38)):
            parts.append(K.tube([(s * 0.85, 0.55, z), (s * 1.35, 0.75, z - 0.05), (s * 1.6, 0.05, z - 0.1 - i * 0.05)], 0.065, MAT['crab'], seg=8))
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
        parts.append(K.tube([(s * 0.1, 1.3, 0.6), (s * 0.3, 1.7, 0.7), (s * 0.45, 1.85, 1.0)], 0.025, body, seg=6))
        parts.append(K.sphere(0.05, (s * 0.45, 1.85, 1.0), body, seg=8))
        parts.append(K.tube([(s * 0.1, 0.9, 0.75), (s * 0.12, 0.85, 0.85), (s * 0.04, 0.82, 0.92)], 0.035, MAT['blackm'], seg=6))
        for z in (0.25, 0.05, -0.15):
            parts.append(K.tube([(s * 0.15, 0.85, z), (s * 0.6, 1.1, z + 0.1), (s * 0.85, 0.05, z + 0.2)], 0.04, body, seg=6))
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
        parts.append(K.tube([(s * 0.18, 0.8, 0.0), (s * 0.2, 0.4, 0.05), (s * 0.2, 0.05, 0.1)], 0.04, MAT['lemon'], seg=6))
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
        parts.append(K.tube([(x, 1.28, z), (x * 1.02, 1.78, z * 1.02)], 0.018, MAT['blackm'], seg=6))
    parts.append(lathe2([(0.28, 0), (0.22, 0.12), (0.06, 0.24), (0.0, 0.26)], (0, 1.78, 0), MAT['blackm'], seg=16))
    parts.append(K.torus(0.12, 0.018, (0, 2.12, 0), MAT['blackm'], seg=16, seg2=6, axis='z'))
    return K.join(parts)


def make_grass_tuft():
    parts = []
    r = random.Random(5)
    for i in range(9):
        a = TAU * i / 9 + r.uniform(-0.2, 0.2)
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
    o = K.sphere(1.0, (0, 0, 0), MAT['eye'], seg=10, scale=(0.22, 0.13, 0.5))
    return o


def make_weed(seed, h=2.0):
    r = random.Random(seed)
    pts = [(0, 0, 0)]
    for i in range(1, 6):
        pts.append((r.uniform(-0.25, 0.25) * i * 0.3, h * i / 5, r.uniform(-0.25, 0.25) * i * 0.3))
    return K.tube(pts, 0.08, MAT['weed'], seg=6)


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
K.plane((900, 900), (60, -0.6, -300), WATER)
K.slab((-200, -6, -700), (400, -3.0, 200), WET, bevel=0.0, col=None)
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
    K.tube(pts, 0.18, MAT['lace'], seg=6)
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
        K.box((0.55, h, 0.18), (-33.4, h / 2 - 0.3, z), MAT['drift'], bevel=0.05, col=None, yaw=0.04 * math.sin(z))
        z -= 0.95
    K.tube([(-33.3, 2.2, z0), (-33.3, 2.3, (z0 + z1) / 2), (-33.3, 2.2, z1)], 0.05, MAT['blackm'], seg=6)
    K.tube([(-33.3, 0.8, z0), (-33.3, 0.85, (z0 + z1) / 2), (-33.3, 0.8, z1)], 0.05, MAT['blackm'], seg=6)
scatter_on(T_tuft, 70, (-45, -35), (-42, 38), 0, 21, s=(1.0, 2.2), yfn=lambda x, z: (-34 - x) * 7 / 12)
scatter_on(T_tuft, 60, (-45, -35), (-204, -102), 0, 22, s=(1.0, 2.2), yfn=lambda x, z: (-34 - x) * 7 / 12)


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
            K.tube([(x, 0.06, zz), (x + 0.05, 0.04, zz + d * 0.45), (x - 0.04, 0.02, zz + d * 0.75)], 0.05, m, seg=4)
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
    K.tube(pts, 0.09, MAT['chrome'], seg=6)
    K.sphere(0.2, pts[-1], MAT['chrome'], seg=8)
    K.tube([(UX, CAN_Y - 2.5, UZ), (UX + math.cos(a) * 4.5, CAN_Y + 0.9, UZ - math.sin(a) * 4.5)], 0.05, MAT['chrome'], seg=5)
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
        parts.append(K.tube([(s * 1.32, 0.25, 0.0), (s * 1.42, 0.3, -1.2), (s * 1.38, 0.1, -2.3)], 0.06, MAT['eye'], seg=6))
    parts.append(K.tube([(-0.12, 0.28, 0.0), (0.0, 0.36, 0.0), (0.12, 0.28, 0.0)], 0.06, MAT['eye'], seg=6))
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
K.text('GRAVE MATTERS', (5.3, 1.33, -2.2), 0.32, MAT['lace'], depth=0.02, upright=False)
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
    K.tube([(l[0], 0.4, l[1]), (post[0] * 0.5 + l[0] * 0.5, 0.95, post[1] * 0.5 + l[1] * 0.5), (post[0], 0.42, post[1])], 0.12, strap, seg=8)
    K.tube([(r[0], 0.4, r[1]), (post[0] * 0.5 + r[0] * 0.5, 0.95, post[1] * 0.5 + r[1] * 0.5), (post[0], 0.42, post[1])], 0.12, strap, seg=8)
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
    K.tube([(-19.5 + s * 1.5, 4.3, 1.5 + s * 0.6), (-19.5 + s * 0.9, 6.6, 1.5 + s * 0.6), (-19.5 - s * 0.2, 6.8, 1.5 + s * 0.6), (-19.5 - s * 1.1, 4.3, 1.5 + s * 0.6)], 0.14, MAT['rope'], seg=8)
bat2 = K.extrude([(-1.3, 0.0), (-0.9, 0.35), (-0.5, 0.15), (-0.2, 0.45), (0.0, 0.25), (0.2, 0.45), (0.5, 0.15), (0.9, 0.35), (1.3, 0.0), (0.7, -0.15), (0.3, -0.05), (0.0, -0.35), (-0.3, -0.05), (-0.7, -0.15)], 0, 0.08, MAT['purple'], bevel=0.02, col=None)
tf(bat2, (-19.5, 2.4, 2.72), pitch=PI / 2, s=1.2)
mag = K.box((2.6, 3.2, 0.12), (0, 0, 0), MAT['paper'], bevel=0.02, col=None)
tf(mag, (-20.3, 4.6, 1.2), roll=0.2)
K.text('ROCK', (-20.0, 5.6, 1.29), 0.45, MAT['red'], depth=0.02)

# sunscreen bottle lying in the sand (SPF 50), cap off next to it
sb = lathe2([(0.0, 0.0), (1.05, 0.0), (1.2, 0.3), (1.2, 4.0), (0.9, 4.6), (0.55, 4.9), (0.55, 5.4), (0.0, 5.4)], (0, 0, 0), MAT['white'], seg=24)
tf(sb, (16.0, 1.15, -4.0), roll=-PI / 2)
lab = lathe2([(1.22, 0.9), (1.22, 3.4)], (0, 0, 0), MAT['lemon'], seg=24, cap=False)
tf(lab, (16.0, 1.15, -4.0), roll=-PI / 2)
K.text('SPF 50', (18.4, 1.15, -2.75), 0.55, MAT['red'], depth=0.04)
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
hand = K.tube([(-2.3, 3.2, 0), (-2.6, 2.0, 1.8), (-2.3, 0.8, 2.4)], 0.07, MAT['eye'], seg=6)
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
    K.tube([(x, 0.1, z), (x + 1.5, 0.12, z - 1.2), (x + 3.0, 0.1, z - 0.6), (x + 4.5, 0.12, z - 1.8)], 0.15, MAT['weed'], seg=6)

# the windbreak (Windschutz): striped canvas on wooden poles, guy ropes, pegs
def windbreak(x0, x1, z):
    K.box((x1 - x0, 12.0, 0.18), ((x0 + x1) / 2, 6.0, z), MAT['windbreak'], bevel=0.04)
    x = x0
    while x <= x1 + 0.01:
        K.cyl(0.32, 13.2, (x, -0.5, z + 0.3), MAT['stick'], seg=10, col=None)
        K.cyl(0.32, 0.6, (x, 12.7, z + 0.3), MAT['stick'], r2=0.05, seg=10, col=None)
        K.tube([(x, 11.5, z + 0.3), (x - 0.3, 6.0, z - 4.0), (x - 0.4, 0.2, z - 7.5)], 0.05, MAT['rope'], seg=5)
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
K.text('CHILL BOX', (15.0, 3.8, CZ1 + 0.06), 1.5, WHITE, depth=0.12)
K.text('keeps it cold. mostly.', (15.0, 2.6, CZ1 + 0.06), 0.42, WHITE, depth=0.06)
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
lid_parts.append(K.text('CHILL', (17.5, CH + 0.84, -28.5), 2.2, MAT['cooler'], depth=0.06, upright=False))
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
K.tube([(15.0, 0.4, -7.0), (17.0, 0.15, -4.5), (19.5, 0.1, -3.0), (21.0, 0.1, -6.0)], 0.07, MAT['eye'], seg=6)   # leash cord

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
K.text('ICE PACK', (17.2, FLOOR + 1.12, -24.8), 0.25, WHITE, depth=0.02, upright=False)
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
K.col_box((7.2, FLOOR, -24.9), (11.8, FLOOR + 1.7, -23.9))
# exit climb in the back-right corner: juice box -> sandwich box -> can -> lunch box -> rim
def juice_box(mn, mx, m, label):
    K.slab(mn, mx, m, bevel=0.15)
    K.slab((mn[0] + 0.3, mn[1] + 0.5, mx[2] - 0.0), (mx[0] - 0.3, mx[1] - 0.4, mx[2] + 0.04), WHITE, bevel=0.05, col=None)
    K.text(label, ((mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, mx[2] + 0.06), 0.45, m, depth=0.03)
juice_box((18.0, FLOOR, -38.2), (21.0, 2.9, -36.0), MAT['lemon'], 'LEMONADE')
K.tube([(20.5, 2.9, -37.0), (20.6, 4.6, -36.9), (21.2, 5.0, -36.8)], 0.12, MAT['straw'], seg=8)
K.slab((21.0, FLOOR, -38.2), (CX1 - WT, 4.2, -35.2), MAT['glass'], bevel=0.25)
K.slab((21.2, FLOOR + 0.1, -38.0), (22.9, 3.4, -35.4), MAT['paper'], bevel=0.3, col=None)    # the sandwich inside
soda_can((22.05, FLOOR, -34.15), MAT['purple'], h=(5.5 - FLOOR) / 4.05)
K.col_cyl((22.05, FLOOR, -34.15), 1.0, 5.5 - FLOOR)
K.slab((18.0, 2.9, -38.2), (20.4, 6.8, -36.4), MAT['red'], bevel=0.3)
K.text('LUNCH', (19.2, 5.2, -36.36), 0.45, WHITE, depth=0.04)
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


# ================================================================ FINISH
print('finish…')
for o in list(TEMPL.values()):
    bpy.data.objects.remove(o, do_unlink=True)
SHOTS = {
    'overview': ((40, 45, 40), (5, 0, -20)),
    'towels': ((14, 9, 24), (0, 2, 0)),
    'cooler': ((30, 14, -4), (15, 4, -28)),
    'cooler_in': ((8, 11, -21), (18, 1.6, -32)),
}
if '--only-render' not in sys.argv:
    tris = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and not o.get('col'))
    print('faces before finish', tris)
    K.finish('beach', ao=not FAST)
if RENDER:
    want = [a.split('=')[1] for a in sys.argv if a.startswith('--shots=')]
    names = want[0].split(',') if want else list(SHOTS)
    res = (640, 360) if FAST else (960, 540)
    for nm in names:
        K.render('beach', [SHOTS[nm]], res=res, samples=16 if FAST else 32, sun=(72, -150), sky=(1.0, 0.72, 0.5), strength=4.0, world=0.9, suffix='_' + nm)

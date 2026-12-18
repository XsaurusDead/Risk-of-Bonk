"""Grave Matters — a dream: the most goth Halloween ever.

Run:  /tmp/claude-0/s/311929795216/scratchpad/bl/bin/python duo/tools/blender/graveyard.py [render]
Shares the helpers (fast primitives, gothic walls/windows, levers/plates …) of academy.py.

Layout (game coords, y up, start at +z):
  A  graveyard (x -34..34, z 48..-24)          ghosts + skeletons, photo 1 on the mausoleum roof
  B  pumpkin patch (x -66..-36, z 22..-22)     Sokoban: two giant pumpkins onto the carved plates -> gate
  C  chapel (x -9..9, z -29..-73)              organ: bellows plate + pedals in the order of the hidden notes
  D  crypt (y -8, x -14..26, z -62..-98)       crawl hole + lever, breakable wall, hidden bridge, timed gate
  E  mausoleum (x -42..-22, z -86..-98)        escape room: ghost-candle counts = the door code
  F  greenhouse (x 18..54, z -40..-80)         flytraps, lily pads over a poisoned pond, the bell clapper
  G  bell tower (x 59..69, z -45..-55)         ramps, ravens, lift, clapper into the bell, QTE
"""
import sys, os, math, random  # noqa: E401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402
import kit as K  # noqa: E402
import academy as A  # noqa: E402  (patches the kit with the fast primitives)
from academy import bx, sl, vext, arch, lancet, wall, window, rose_window, make_dyn, tpl, drop, xform, light, candle, lantern, fit_uv, emat, boulder  # noqa: E402

TAU = math.tau
CELL = 4.0


def cxz(i, j):
    """Crypt grid cell centre."""
    return (-12 + CELL * i, -64 - CELL * j)


CRYPT = [
    '###S######',
    '#.....G..#',
    '#.#.##v#.#',
    '#.#L...#.#',
    '#.######B#',
    '#C#bPPP..#',
    '########T#',
    'RE.v.....#',
    '##########',
]
PUMP_CELL = 2.5


def pxz(i, j):
    """Pumpkin-patch grid cell centre."""
    return (-64 + PUMP_CELL * i + 1.25, 20 - PUMP_CELL * j - 1.25)


PUMP_BLOCKS = [(4, 7), (4, 13), (9, 6), (1, 9), (7, 3), (6, 15)]
ORGAN = [('Bat', -4.5), ('Rose', -1.5), ('Moon', 1.5), ('Skull', 4.5)]
MAUS_CANDLES = [2, 4, 1, 3]  # ghost candles on coffins I..IV -> code 2413


def ground_slabs(x0, x1, z0, z1, holes, y0, y1, m):
    """Flat ground with rectangular holes [(x0, x1, z0, z1)…] (z0 > z1)."""
    xs = sorted({x0, x1, *[h[0] for h in holes], *[h[1] for h in holes]})
    zs = sorted({z0, z1, *[h[2] for h in holes], *[h[3] for h in holes]})
    xs = [x for x in xs if x0 <= x <= x1]
    zs = [z for z in zs if z1 <= z <= z0]
    for a in range(len(zs) - 1):
        za, zb = zs[a], zs[a + 1]
        run = None
        for b in range(len(xs) - 1):
            xa, xb = xs[b], xs[b + 1]
            cx, cz = (xa + xb) / 2, (za + zb) / 2
            inside = any(h[0] <= cx <= h[1] and h[3] <= cz <= h[2] for h in holes)
            if not inside:
                run = (run[0], xb) if run else (xa, xb)
            elif run:
                sl((run[0], y0, za), (run[1], y1, zb), m, b=0)
                run = None
        if run:
            sl((run[0], y0, za), (run[1], y1, zb), m, b=0)


# ---------------------------------------------------------------- props
def headstone_templates(M):
    t = []
    st, mo = M['stone'], M['moss']
    # 0 rounded top slab
    p = [vext([(-0.45, 0), (0.45, 0)] + [(math.cos(a) * 0.45, 1.0 + math.sin(a) * 0.45) for a in [i / 8 * math.pi for i in range(9)]], 'z', 0, 0.18, mo)]
    p.append(bx((1.1, 0.2, 0.42), (0, 0.1, 0), st))
    t.append(p)
    # 1 cross
    p = [bx((0.22, 1.7, 0.2), (0, 0.85, 0), mo), bx((0.9, 0.22, 0.2), (0, 1.25, 0), mo), bx((0.7, 0.25, 0.5), (0, 0.12, 0), st)]
    p.append(K.torus(0.3, 0.04, (0, 1.25, 0.0), st, seg=16, seg2=4, axis='z'))
    t.append(p)
    # 2 gothic pointed with a carved arch
    p = [vext(lancet(0, 0, 0.9, 0.9, 0.75), 'z', 0, 0.2, mo), vext(lancet(0, 0.35, 0.5, 0.5, 0.75), 'z', 0.11, 0.02, M['dark']), bx((1.2, 0.2, 0.45), (0, 0.1, 0), st)]
    t.append(p)
    # 3 obelisk with an urn
    p = [bx((0.7, 0.4, 0.7), (0, 0.2, 0), st), K.lathe([(0.3, 0), (0.22, 1.6), (0.0, 1.9)], (0, 0.4, 0), mo, seg=4, col=None)]
    p.append(K.lathe([(0.0, 0), (0.14, 0.05), (0.18, 0.2), (0.08, 0.32), (0.12, 0.38), (0, 0.4)], (0, 2.25, 0), st, seg=8, col=None))
    t.append(p)
    # 4 low slab with a skull relief
    p = [bx((0.9, 0.75, 0.16), (0, 0.375, 0), mo), bx((1.1, 0.12, 0.3), (0, 0.06, 0), st)]
    p.append(K.sphere(0.14, (0, 0.5, 0.09), st, seg=8, scale=(1, 1, 0.5)))
    p.append(bx((0.12, 0.06, 0.04), (0, 0.38, 0.1), st))
    t.append(p)
    # 5 broken column
    p = [K.lathe([(0.3, 0), (0.3, 0.15), (0.22, 0.25), (0.2, 1.1), (0.12, 1.3), (0.06, 1.2), (0, 1.25)], (0, 0, 0), mo, seg=8, col=None), bx((0.8, 0.15, 0.8), (0, 0.075, 0), st)]
    t.append(p)
    out = []
    for p in t:
        o = K.join(p)
        A.f_origin_to(o, (0, 0, 0))
        if o in K._statics:
            K._statics.remove(o)
        out.append(o)
    return out


def pumpkin(pos, r, M, face=True, glow=True, dyn=None, rot=0.0):
    """A ribbed pumpkin (optionally a carved jack-o'-lantern) with a curly stem."""
    x, y, z = pos
    bm = bmesh.new()
    seg, rings = 16, 9
    verts = []
    for j in range(rings + 1):
        v = j / rings
        phi = math.pi * v
        row = []
        for i in range(seg):
            a = TAU * i / seg + rot
            rib = 1 - 0.09 * abs(math.sin(a * 4)) ** 0.6
            rr = r * math.sin(phi) * rib
            yy = -math.cos(phi) * r * 0.78
            row.append(bm.verts.new(K.B((x + math.cos(a) * rr, y + r * 0.78 + yy, z + math.sin(a) * rr))))
        verts.append(row)
    for j in range(rings):
        for i in range(seg):
            k = (i + 1) % seg
            try:
                f = bm.faces.new((verts[j][i], verts[j][k], verts[j + 1][k], verts[j + 1][i]))
                f.smooth = True
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    parts = [A._new_obj(bm, K._name('pumpkin'), M['pumpkin'], None, None)]
    parts.append(K.tube([(x, y + r * 1.5, z), (x + r * 0.05, y + r * 1.75, z), (x + r * 0.2, y + r * 1.85, z + r * 0.05)], r * 0.09, M['stem'], seg=6))
    if face:
        fm = M['jackglow'] if glow else M['dark']
        zf = z + r * 0.97
        for s in (-1, 1):
            parts.append(vext([(x + s * r * 0.15, y + r * 0.95), (x + s * r * 0.5, y + r * 0.9), (x + s * r * 0.32, y + r * 1.18)], 'z', zf - r * 0.04, r * 0.08, fm))
        parts.append(vext([(x - r * 0.12, y + r * 0.78), (x + r * 0.12, y + r * 0.78), (x, y + r * 0.95)], 'z', zf - r * 0.02, r * 0.08, fm))
        mouth = [(x - r * 0.55, y + r * 0.55), (x - r * 0.3, y + r * 0.42), (x - r * 0.2, y + r * 0.52), (x, y + r * 0.38), (x + r * 0.2, y + r * 0.52), (x + r * 0.3, y + r * 0.42), (x + r * 0.55, y + r * 0.55), (x + r * 0.3, y + r * 0.32), (x, y + r * 0.26), (x - r * 0.3, y + r * 0.32)]
        parts.append(vext(mouth, 'z', zf - r * 0.06, r * 0.08, fm))
    o = K.join(parts)
    if dyn:
        make_dyn(o, dyn)
    return o


def dead_tree(pos, s, M, seed=0):
    r = random.Random(seed)
    x, y, z = pos
    parts = []

    def branch(p, d, length, rad, depth):
        q = (p[0] + d[0] * length, p[1] + d[1] * length, p[2] + d[2] * length)
        mid = ((p[0] + q[0]) / 2 + r.uniform(-0.3, 0.3) * length * 0.3, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2 + r.uniform(-0.3, 0.3) * length * 0.3)
        parts.append(K.tube([p, mid, q], rad, M['bark'], seg=6 if depth < 2 else 4))
        if depth >= 3:
            return
        for k in range(2 if depth else 3):
            a = r.uniform(0, TAU)
            el = r.uniform(0.35, 0.8)
            nd = (math.cos(a) * math.cos(el) * 0.9 + d[0] * 0.3, math.sin(el) + d[1] * 0.3, math.sin(a) * math.cos(el) * 0.9 + d[2] * 0.3)
            ln = math.sqrt(sum(v * v for v in nd))
            nd = tuple(v / ln for v in nd)
            branch(q, nd, length * r.uniform(0.55, 0.75), rad * 0.55, depth + 1)
    branch((x, y - 0.2, z), (r.uniform(-0.1, 0.1), 1, r.uniform(-0.1, 0.1)), 3.6 * s, 0.32 * s, 0)
    for k in range(5):
        a = k / 5 * TAU + r.uniform(0, 0.5)
        parts.append(K.tube([(x, y + 0.3 * s, z), (x + math.cos(a) * 0.7 * s, y + 0.05, z + math.sin(a) * 0.7 * s), (x + math.cos(a) * 1.3 * s, y - 0.1, z + math.sin(a) * 1.3 * s)], 0.12 * s, M['bark'], seg=5))
    return K.join(parts)


def raven(pos, M, s=1.0, yaw=0.0, dyn=None):
    x, y, z = pos
    feather = M['raven']
    p = [K.lathe([(0.0, 0.0), (0.16, 0.05), (0.2, 0.2), (0.16, 0.38), (0.1, 0.48), (0, 0.5)], (0, 0, 0), feather, seg=10, col=None)]
    p[-1] = xform(p[-1], (0, 0, 0), rot=(math.radians(-60), 0, 0))
    p.append(K.sphere(0.13, (0, 0.42, 0.18), feather, seg=10))
    p.append(K.cyl(0.05, 0.18, (0, 0.42, 0.3), M['beak'], seg=6, r2=0.0, axis='z', col=None))
    for d in (-1, 1):
        p.append(K.sphere(0.03, (d * 0.07, 0.47, 0.27), M['eyeglow'], seg=6))
        w = xform(K.sphere(0.2, (0, 0, 0), feather, seg=8, scale=(0.25, 0.5, 1.2)), (0, 0, 0), rot=(math.radians(15), 0, d * 0.25), move=(d * 0.17, 0.25, -0.05))
        p.append(w)
        p.append(K.tube([(d * 0.06, 0.05, 0.05), (d * 0.07, -0.12, 0.08)], 0.015, M['beak'], seg=4))
    p.append(xform(bx((0.18, 0.04, 0.4), (0, 0, 0), feather), (0, 0, 0), rot=(math.radians(30), 0, 0), move=(0, 0.12, -0.32)))
    o = K.join(p)
    o.data.transform(Matrix.Diagonal((s, s, s, 1)))
    o.data.transform(Matrix.Rotation(yaw, 4, 'Z'))
    o.data.transform(Matrix.Translation(K.B((x, y + 0.12 * s, z))))
    if dyn:
        make_dyn(o, dyn, origin='bottom')
    return o


def iron_fence(p0, p1, M, h=2.2, gap=0.22, col=True):
    x0, z0 = p0
    x1, z1 = p1
    L = math.hypot(x1 - x0, z1 - z0)
    n = max(1, int(L / gap))
    bars = []
    for i in range(n + 1):
        t = i / n
        x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
        bars.append((x, z))
    for (x, z) in bars:
        K.cyl(0.025, h, (x, 0, z), M['iron'], seg=4, col=None, bevel=0)
        K.cyl(0.05, 0.18, (x, h, z), M['iron'], seg=4, r2=0.0, col=None, bevel=0)
    for yy in (0.25, h - 0.3):
        K.tube([(x0, yy, z0), (x1, yy, z1)], 0.035, M['iron'], seg=5)
    if col:
        K.col_box((min(x0, x1) - 0.1, 0, min(z0, z1) - 0.1), (max(x0, x1) + 0.1, h + 2, max(z0, z1) + 0.1), cam=0)


def stone_wall(p0, p1, M, h=1.6, t=0.8):
    x0, z0 = p0
    x1, z1 = p1
    sl((min(x0, x1) - t / 2, 0, min(z0, z1) - t / 2), (max(x0, x1) + t / 2, h, max(z0, z1) + t / 2), M['moss'], b=0.06)
    sl((min(x0, x1) - t / 2 - 0.1, h, min(z0, z1) - t / 2 - 0.1), (max(x0, x1) + t / 2 + 0.1, h + 0.18, max(z0, z1) + t / 2 + 0.1), M['stone'], b=0.04, col=None)
    iron_fence((x0, z0), (x1, z1), M, h=h + 1.6, gap=0.45, col=False)
    K.col_box((min(x0, x1) - t / 2, h, min(z0, z1) - t / 2), (max(x0, x1) + t / 2, h + 3, max(z0, z1) + t / 2), cam=0)


def ghost_tpl(M, name, x0):
    """A cute sheet ghost: wavy hem, big eyes, little arms (template at y -200)."""
    y = -200
    bm = bmesh.new()
    seg, rings = 18, 8
    rows = []
    for j in range(rings + 1):
        v = j / rings
        h = 1.3 * (1 - v)
        rr = 0.5 * math.sin(min(1, v * 1.9) * math.pi / 2) if v < 0.98 else 0.0
        rr = 0.46 * (math.sin(v * math.pi * 0.62 + 0.15)) if j > 0 else 0.0
        if j == rings:
            rr = 0.5
        row = []
        for i in range(seg):
            a = TAU * i / seg
            wave = 0.12 * math.sin(a * 5) if j == rings else 0
            row.append(bm.verts.new(K.B((x0 + math.cos(a) * rr, y + h + 0.15 + wave, math.sin(a) * rr))))
        rows.append(row)
    top = bm.verts.new(K.B((x0, y + 1.47, 0)))
    for i in range(seg):
        bm.faces.new((top, rows[0][(i + 1) % seg], rows[0][i])) if False else None
    for j in range(rings):
        for i in range(seg):
            k = (i + 1) % seg
            f = bm.faces.new((rows[j][i], rows[j][k], rows[j + 1][k], rows[j + 1][i]))
            f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    p = [A._new_obj(bm, K._name('ghost'), M['ghost'], None, None)]
    p.append(K.sphere(0.36, (x0, y + 1.22, 0), M['ghost'], seg=12, scale=(1, 0.9, 1)))
    for d in (-1, 1):
        p.append(K.sphere(0.09, (x0 + d * 0.13, y + 1.24, 0.31), M['dark'], seg=10, scale=(0.9, 1.3, 0.5)))
        p.append(K.sphere(0.03, (x0 + d * 0.11, y + 1.29, 0.36), M['white'], seg=6))
        p.append(xform(K.sphere(0.12, (0, 0, 0), M['ghost'], seg=8, scale=(1.4, 0.6, 0.7)), (0, 0, 0), rot=(0, 0, d * 0.5), move=(x0 + d * 0.48, y + 0.85, 0.05)))
    p.append(K.sphere(0.05, (x0, y + 1.08, 0.34), M['dark'], seg=8, scale=(1.4, 0.8, 0.5)))
    o = K.join(p)
    make_dyn(o, name, origin='bottom')


def skeleton_tpl(M, name, x0):
    y = -200
    bone = M['bone']
    p = [K.lathe([(0.0, 0), (0.16, 0.02), (0.2, 0.14), (0.22, 0.3), (0.17, 0.42), (0, 0.46)], (x0, y + 1.32, 0), bone, seg=12, col=None)]
    p.append(xform(bx((0.24, 0.1, 0.16), (0, 0, 0), bone, b=0.03, seg=2), (0, 0, 0), move=(x0, y + 1.3, 0.08)))
    for d in (-1, 1):
        p.append(K.sphere(0.06, (x0 + d * 0.08, y + 1.52, 0.16), M['dark'], seg=8))
        p.append(K.sphere(0.025, (x0 + d * 0.08, y + 1.52, 0.2), M['eyeglow'], seg=6))
    p.append(K.cyl(0.035, 0.6, (x0, y + 0.72, 0), bone, seg=6, col=None))
    for k in range(4):
        yy = y + 0.9 + k * 0.09
        p.append(K.torus(0.17 - k * 0.012, 0.022, (x0, yy, 0.02), bone, seg=12, seg2=4))
    p.append(K.torus(0.14, 0.035, (x0, y + 0.66, 0), bone, seg=12, seg2=4))
    for d in (-1, 1):
        p.append(K.tube([(x0 + d * 0.1, y + 0.64, 0), (x0 + d * 0.13, y + 0.35, 0.02), (x0 + d * 0.12, y + 0.06, 0)], 0.035, bone, seg=5))
        p.append(bx((0.1, 0.05, 0.2), (x0 + d * 0.12, y + 0.025, 0.05), bone, b=0.02))
        p.append(K.tube([(x0 + d * 0.2, y + 1.16, 0), (x0 + d * 0.3, y + 0.92, 0.08), (x0 + d * 0.34, y + 0.75, 0.22)], 0.03, bone, seg=5))
    p.append(K.tube([(x0 + 0.34, y + 0.75, 0.22), (x0 + 0.34, y + 1.25, 0.25)], 0.04, M['wood'], seg=5))
    p.append(K.lathe([(0.0, 0), (0.12, 0.02), (0.16, 0.06), (0, 0.08)], (x0 + 0.34, y + 1.27, 0.25), M['iron'], seg=8, col=None))
    p.append(K.lathe([(0.0, 0), (0.26, 0.0), (0.27, 0.03), (0.14, 0.05), (0.13, 0.2), (0.0, 0.24)], (x0, y + 1.66, 0), M['dark'], seg=12, col=None))
    o = K.join(p)
    make_dyn(o, name, origin='bottom')


def flytrap_tpl(M, name, x0):
    y = -200
    p = [K.lathe([(0.45, 0), (0.5, 0.45), (0.56, 0.5), (0.5, 0.55), (0, 0.5)], (x0, y, 0), M['terracotta'], seg=14, col=None)]
    p.append(K.tube([(x0, y + 0.5, 0), (x0 + 0.1, y + 0.9, 0.05), (x0, y + 1.3, 0.05)], 0.07, M['plant'], seg=6))
    for d in (-1, 1):
        jaw = xform(K.sphere(0.36, (0, 0, 0), M['plant'], seg=12, scale=(1, 0.42, 1)), (0, 0, 0), rot=(math.radians(d * 22), 0, 0), move=(x0, y + 1.42 + d * 0.13, 0.12))
        p.append(jaw)
        inner = xform(K.sphere(0.3, (0, 0, 0), M['maw'], seg=10, scale=(1, 0.3, 1)), (0, 0, 0), rot=(math.radians(d * 22), 0, 0), move=(x0, y + 1.42 + d * 0.08, 0.16))
        p.append(inner)
        for k in range(6):
            a = (k / 5 - 0.5) * 2.2
            p.append(K.cyl(0.025, 0.16, (x0 + math.sin(a) * 0.33, y + 1.42 + d * 0.02, 0.12 + math.cos(a) * 0.33), M['white'], seg=4, r2=0.0, col=None, bevel=0) if d < 0 else
                     xform(K.cyl(0.025, 0.16, (0, 0, 0), M['white'], seg=4, r2=0.0, col=None, bevel=0), (0, 0, 0), rot=(math.pi, 0, 0), move=(x0 + math.sin(a) * 0.33, y + 1.46, 0.12 + math.cos(a) * 0.33)))
    for d in (-1, 1):
        p.append(K.sphere(0.07, (x0 + d * 0.14, y + 1.68, 0.2), M['white'], seg=8))
        p.append(K.sphere(0.035, (x0 + d * 0.14, y + 1.69, 0.26), M['dark'], seg=6))
        p.append(xform(K.sphere(0.3, (0, 0, 0), M['plant'], seg=8, scale=(1.4, 0.12, 0.5)), (0, 0, 0), rot=(0, 0, d * 0.5), move=(x0 + d * 0.45, y + 0.75, 0)))
    o = K.join(p)
    make_dyn(o, name, origin='bottom')


# ================================================================ the build
def build():
    K.reset()
    rnd = random.Random(21)
    M = {}
    M['grass'] = K.mat('grass', 0x2c3a26, tex='grass', tile=4.0, rough=0.95)
    M['soil'] = K.mat('soil', 0x3a2a20, tex='dirt', tile=3.0, rough=1.0)
    M['path'] = K.mat('path', 0x5c5650, tex='cobble', tile=3.5, rough=0.9)
    M['stone'] = K.mat('stone', 0x8a8690, tex='stone', tile=3.0, rough=0.85)
    M['moss'] = K.mat('moss', 0xffffff, tex='graveyard_moss', tile=2.2, rough=0.9)
    M['mossdark'] = K.mat('mossdark', 0x8c8696, tex='graveyard_moss', tile=3.0, rough=0.9)
    M['ashlar'] = K.mat('ashlar', 0x6e6a74, tex='brick', tile=3.2, rough=0.85)
    M['brick'] = K.mat('cryptbrick', 0x5a4a44, tex='brick', tile=2.0, rough=0.9)
    M['trim'] = K.mat('trim', 0x9a96a0, tex='concrete', tile=2.0, rough=0.7)
    M['flag'] = K.mat('flag', 0x5e5a5c, tex='tiles_large', tile=4.0, rough=0.8)
    M['wood'] = K.mat('wood', 0x3c2a22, tex='wood_planks', tile=2.4, rough=0.75)
    M['oak'] = K.mat('oak', 0x4a3024, tex='wood_grain', tile=1.6, rough=0.6, clearcoat=0.2)
    M['bark'] = K.mat('bark', 0x2e2622, tex='bark', tile=1.5, rough=0.95)
    M['iron'] = K.mat('iron', 0x24222a, tex='metal', tile=1.0, rough=0.45, metal=0.85)
    M['brass'] = K.mat('brass', 0xb89048, tex='metal', tile=0.8, rough=0.35, metal=1.0)
    M['silver'] = K.mat('silver', 0xb8bcc8, tex='metal', tile=0.8, rough=0.25, metal=1.0)
    M['pumpkin'] = K.mat('pumpkin', 0xd86a1a, tex='noise', tile=0.8, rough=0.55)
    M['stem'] = K.mat('stem', 0x4a5a2a, tex='bark', tile=0.4, rough=0.8)
    M['jackglow'] = K.mat('jackglow', 0xffb040, emit=0xff9020, emit_strength=6.0)
    M['flame'] = K.mat('flame', 0xffc56a, emit=0xffb04a, emit_strength=8.0)
    M['ghostflame'] = K.mat('ghostflame', 0x9affc0, emit=0x60ffa8, emit_strength=6.0)
    M['wax'] = K.mat('wax', 0xe8dcc0, rough=0.55)
    M['glowwarm'] = K.mat('glowwarm', 0xffcf80, emit=0xffaa50, emit_strength=4.0)
    M['glowgreen'] = K.mat('glowgreen', 0xb0ffb0, emit=0x70ff90, emit_strength=3.5)
    M['glass'] = emat('stainedglass', 'academy_glass', strength=1.4, tile=2.0)
    M['rose'] = emat('rosewin', 'academy_rose', strength=1.7)
    M['sheet'] = K.mat('sheet', 0xffffff, tex='graveyard_sheet', rough=0.8, normal=0.2)
    M['banner'] = K.mat('banner', 0x3c1450, tex='fabric', tile=1.2, rough=0.9, normal=0)
    M['carpet'] = K.mat('carpet', 0x4a1230, tex='carpet', tile=1.5, rough=0.95, normal=0)
    M['dark'] = K.mat('darkcloth', 0x141018, rough=0.9)
    M['white'] = K.mat('eyewhite', 0xf4f0e8, rough=0.3)
    M['magic'] = K.mat('magic', 0xc8a8ff, emit=0xa070ff, emit_strength=3.0, rough=0.2)
    M['roof'] = K.mat('roof', 0x2a2832, tex='roof', tile=2.4, rough=0.8)
    M['ghost'] = K.mat('ghost', 0xeaf2ff, emit=0x9ab8ff, emit_strength=0.6, rough=0.4)
    M['bone'] = K.mat('bone', 0xe6dcc4, tex='noise', tile=0.5, rough=0.6)
    M['eyeglow'] = K.mat('eyeglow', 0x9affb0, emit=0x40ff80, emit_strength=5.0)
    M['raven'] = K.mat('raven', 0x18161e, tex='fabric', tile=0.3, rough=0.6, normal=0)
    M['beak'] = K.mat('beak', 0x3a3430, rough=0.5)
    M['plant'] = K.mat('plant', 0x3f7a2c, tex='leaves', tile=0.8, rough=0.7)
    M['maw'] = K.mat('maw', 0xb02040, rough=0.5)
    M['terracotta'] = K.mat('terracotta', 0x8a4a32, tex='concrete', tile=0.6, rough=0.85)
    M['leaf'] = K.mat('leaf', 0x2a4a22, tex='leaves', tile=1.5, rough=0.9)
    M['hay'] = K.mat('hay', 0xb8954a, tex='dirt', tile=1.0, rough=1.0)
    M['ooze'] = K.mat('ooze', 0x1a3a1e, tex='water', tile=3.0, emit=0x2a8a34, emit_strength=0.45, rough=0.05, normal=0.4)
    M['glasspane'] = K.mat('glasspane', 0x9fc8b8, rough=0.05, alpha=0.22)
    M['leather'] = K.mat('leather', 0x4a2a20, tex='leather', tile=0.8, rough=0.6, normal=0)
    M['bronze'] = K.mat('bronze', 0x7a5a30, tex='metal', tile=0.8, rough=0.35, metal=1.0)

    build_ground(M, rnd)
    build_graveyard(M, rnd)
    build_patch(M, rnd)
    build_chapel(M, rnd)
    build_crypt(M, rnd)
    build_mausoleum(M, rnd)
    build_greenhouse(M, rnd)
    build_belltower(M, rnd)
    build_backdrop(M, rnd)
    ghost_tpl(M, 'EN_ghost', 0)
    skeleton_tpl(M, 'EN_skeleton', 4)
    flytrap_tpl(M, 'EN_flytrap', 8)
    raven((12, -200, 0), M, 2.2, dyn='EN_raven')
    A.build_reel(M)
    return M


def build_ground(M, rnd):
    holes = [(-1.6, 1.6, -52, -62), (-42, -22, -86, -98), (-22, -19.5, -89.7, -94.3), (18, 54, -40, -80), (59, 69, -45, -55), (-9, 9, -29, -73)]
    ground_slabs(-90, 90, 60, -130, holes, -0.5, 0.0, M['grass'])
    # the map's outer limits
    for (mn, mx) in (((-91, -2, 59), (91, 30, 61)), ((-91, -2, -131), (91, 30, -129)), ((-92, -2, -131), (-90, 30, 61)), ((90, -2, -131), (92, 30, 61))):
        K.col_box(mn, mx, cam=0)


# ---------------------------------------------------------------- A: the graveyard
def build_graveyard(M, rnd):
    # paths
    sl((-2, 0, -24), (2, 0.04, 48), M['path'], b=0, col=None)
    sl((-34, 0, -2), (34, 0.04, 2), M['path'], b=0, col=None)
    # walls with iron fences; the gate at z 48; west opening to the patch at z -4..4; north fence with gate G0
    stone_wall((-34, 48), (-3.2, 48), M)
    stone_wall((3.2, 48), (34, 48), M)
    stone_wall((34, 48), (34, -24), M)
    stone_wall((-34, 48), (-34, 4.5), M)
    stone_wall((-34, -4.5), (-34, -24), M)
    iron_fence((-34, -24), (-3.2, -24), M, h=3.2)
    iron_fence((3.2, -24), (34, -24), M, h=3.2)
    for x in (-3.4, 3.4):
        sl((x - 0.5, 0, 47.5), (x + 0.5, 4.2, 48.5), M['moss'], b=0.06)
        K.lathe([(0.45, 0), (0.3, 0.3), (0.38, 0.5), (0, 0.9)], (x, 4.2, 48), M['stone'], seg=8, col=None)
        sl((x - 0.4, 0, -24.4), (x + 0.4, 4.0, -23.6), M['moss'], b=0.06)
        K.lathe([(0.0, 0), (0.18, 0.05), (0.22, 0.3), (0.12, 0.42), (0, 0.6)], (x, 4.0, -24), M['jackglow'], seg=8, col=None)
    # entrance arch with lettering
    K.tube([(-3.4, 4.6, 48), (-2, 6.4, 48), (0, 7.0, 48), (2, 6.4, 48), (3.4, 4.6, 48)], 0.09, M['iron'], seg=6)
    K.tube([(-3.4, 4.2, 48), (-2, 5.6, 48), (0, 6.1, 48), (2, 5.6, 48), (3.4, 4.2, 48)], 0.07, M['iron'], seg=6)
    K.text('REST IN PEACE', (0, 5.55, 48.1), 0.42, M['iron'], depth=0.05)
    bat = [(-0.5, 0), (-0.3, 0.12), (-0.18, 0.02), (0, 0.14), (0.18, 0.02), (0.3, 0.12), (0.5, 0), (0.25, -0.08), (0, -0.04), (-0.25, -0.08)]
    vext([(u * 1.6, 7.05 + v * 1.6) for (u, v) in bat], 'z', 48, 0.05, M['iron'])
    # the north gate (dyn leaves, hinges at x ±3.2)
    for s in (-1, 1):
        g = []
        for k in range(9):
            x = s * (0.2 + k * 0.35)
            g.append(K.cyl(0.03, 3.0, (x, 0, -24), M['iron'], seg=4, col=None, bevel=0))
            g.append(K.cyl(0.055, 0.2, (x, 3.0, -24), M['iron'], seg=4, r2=0.0, col=None, bevel=0))
        for yy in (0.3, 1.5, 2.7):
            g.append(K.tube([(s * 0.1, yy, -24), (s * 3.1, yy, -24)], 0.04, M['iron'], seg=5))
        g.append(K.torus(0.45, 0.035, (s * 1.6, 2.1, -24), M['iron'], seg=16, seg2=4, axis='z'))
        g.append(bx((0.3, 0.4, 0.12), (s * 0.25, 1.5, -24), M['brass']))
        make_dyn(K.join(g), 'GATE_' + ('R' if s > 0 else 'L'), origin=(s * 3.2, 0, -24))
    # headstones in rows
    tpls = headstone_templates(M)
    for z in range(44, -21, -4):
        for side in (-1, 1):
            for k in range(9):
                x = side * (5 + k * 3.2)
                if abs(z) < 4:
                    continue
                if abs(x) > 31.5 or rnd.random() < 0.12:
                    continue
                if side > 0 and 18 < x < 30 and -18 < z < -6:
                    continue  # the mausoleum
                if side < 0 and 18 < -x < 30 and 24 < z < 36:
                    continue
                t = rnd.choice(tpls)
                o = K.copy(t, pos=(x + rnd.uniform(-0.3, 0.3), 0, z + rnd.uniform(-0.3, 0.3)), yaw=rnd.uniform(-0.25, 0.25) + (math.pi if rnd.random() < 0.08 else 0))
                o.rotation_euler = (rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), o.rotation_euler[2])
                K.col_box((x - 0.55, 0, z - 0.35), (x + 0.55, 1.4, z + 0.35), cam=0)
                if rnd.random() < 0.35:
                    bx((0.9, 0.22, 1.7), (x, 0.08, z + 1.2), M['soil'], b=0.08, seg=2)
                if rnd.random() < 0.18:
                    candle((x + 0.35, 0.0, z + 0.45), M['wax'], M['flame'], h=0.25, r=0.04, seg=5)
    for t in tpls:
        drop(t)
    # dead trees with ravens
    for k, (x, z, s) in enumerate(((-24, 18, 1.4), (22, 36, 1.2), (-14, -16, 1.1), (26, 8, 1.5), (-28, 40, 1.0), (12, -18, 1.2))):
        dead_tree((x, 0, z), s, M, seed=k)
        raven((x + 1.6 * s, 4.6 * s, z + 0.5), M, 1.0, yaw=rnd.uniform(0, TAU))
        K.col_cyl((x, 0, z), 0.45 * s, 4)
    # jack-o'-lanterns
    for k in range(16):
        x, z = rnd.uniform(-30, 30), rnd.uniform(-20, 44)
        if abs(x) < 3 or abs(z) < 3:
            x = 3.6 * (1 if x >= 0 else -1)
        pumpkin((x, 0, z), rnd.uniform(0.3, 0.5), M, rot=rnd.uniform(0, 1))
        if k % 3 == 0:
            light('jack%d' % k, (x, 0.8, z + 0.6), 0xff9a40, 0.8, 8)
    for (x, z) in ((-2.6, 46), (2.6, 46), (-2.6, -21), (2.6, -21)):
        pumpkin((x, 0, z), 0.55, M)
        light('gatejack_%d_%d' % (x, z), (x, 1, z + 0.8), 0xff9a40, 1.0, 9)
    # lantern posts along the main path
    for z in (36, 20, -12):
        for s in (-1, 1):
            K.lathe([(0.2, 0), (0.12, 0.3), (0.07, 0.5), (0.06, 3.2), (0.1, 3.3), (0, 3.35)], (s * 2.6, 0, z), M['iron'], seg=8)
            bx((0.6, 0.05, 0.05), (s * 2.4, 3.3, z), M['iron'])
            lantern((s * 2.15, 2.5, z), M['iron'], M['glowgreen'] if s > 0 else M['glowwarm'], 0.8)
            light('post_%d_%d' % (s, z), (s * 2.15, 2.9, z), 0x9affb0 if s > 0 else 0xffb060, 1.0, 11)
    # a mausoleum (photo 1 on its roof) and an open grave with a shovel
    mx, mz = 24, -12
    sl((mx - 4, 0, mz - 4), (mx + 4, 0.4, mz + 4), M['stone'], b=0.05)
    sl((mx - 3.4, 0.4, mz - 3.4), (mx + 3.4, 4.2, mz + 2.4), M['moss'], b=0.05)
    for x in (mx - 2.8, mx - 1.0, mx + 1.0, mx + 2.8):
        K.lathe([(0.3, 0), (0.24, 0.2), (0.2, 3.4), (0.3, 3.6), (0, 3.6)], (x, 0.4, mz + 3.2), M['trim'], seg=10)
    sl((mx - 3.8, 4.0, mz - 3.8), (mx + 3.8, 4.6, mz + 3.8), M['stone'], b=0.05)
    vext([(mx - 3.8, 4.6), (mx + 3.8, 4.6), (mx, 6.0)], 'z', mz + 3.4, 0.6, M['stone'])
    vext([(mx - 1.0, 0.4), (mx + 1.0, 0.4)] + list(reversed(arch(mx - 1.0, mx + 1.0, 2.4, 0.75, 6))), 'z', mz + 2.42, 0.06, M['iron'])
    K.text('FAMILIE NACHT', (mx, 5.0, mz + 3.75), 0.32, M['brass'], depth=0.03)
    K.marker('photo1', (mx, 5.3, mz - 1.5))
    bx((1.2, 0.3, 2.2), (-9, -0.1, 28), M['dark'])
    bx((1.4, 0.5, 2.4), (-10.6, 0.25, 28), M['soil'], b=0.15, seg=2)
    K.tube([(-11.6, 0.0, 26.8), (-11.0, 1.4, 27.2)], 0.035, M['wood'], seg=5)
    bx((0.3, 0.4, 0.05), (-11.65, 0.1, 26.7), M['iron'])
    K.marker('spawn_nico', (-1.0, 0, 44), yaw=math.pi)
    K.marker('spawn_eileen', (1.0, 0, 44), yaw=math.pi)


# ---------------------------------------------------------------- B: the pumpkin patch
def build_patch(M, rnd):
    sl((-66, 0, -22), (-36, 0.05, 22), M['soil'], b=0, col=None)
    for z in range(20, -22, -2):
        bx((28, 0.06, 0.12), (-51, 0.06, z + 0.5), M['leaf'], b=0)
    # low wooden fence
    for (p0, p1) in (((-66, 22), (-36, 22)), ((-66, -22), (-36, -22)), ((-66, 22), (-66, -22))):
        x0, z0 = p0
        x1, z1 = p1
        n = int(math.hypot(x1 - x0, z1 - z0) / 2.2)
        for i in range(n + 1):
            t = i / n
            K.cyl(0.08, 1.3, (x0 + (x1 - x0) * t, 0, z0 + (z1 - z0) * t), M['wood'], seg=6, col=None, bevel=0)
        for yy in (0.5, 1.05):
            K.tube([(x0, yy, z0), (x1, yy, z1)], 0.05, M['wood'], seg=4)
        K.col_box((min(x0, x1) - 0.2, 0, min(z0, z1) - 0.2), (max(x0, x1) + 0.2, 4, max(z0, z1) + 0.2), cam=0)
    K.col_box((-36.2, 0, 4.5), (-35.6, 4, 22), cam=0)
    K.col_box((-36.2, 0, -22), (-35.6, 4, -4.5), cam=0)
    # vines and lots of small pumpkins as decoration (off the puzzle grid)
    for k in range(26):
        x, z = rnd.choice((rnd.uniform(-65, -63.5), rnd.uniform(-38.5, -37))), rnd.uniform(-21, 21)
        pumpkin((x, 0, z), rnd.uniform(0.25, 0.45), M, face=rnd.random() < 0.3, rot=rnd.uniform(0, 1))
    for k in range(10):
        x, z = rnd.uniform(-63, -39), rnd.uniform(-21, -18.5)
        pumpkin((x, 0, z), rnd.uniform(0.25, 0.4), M, face=False, rot=rnd.uniform(0, 1))
    # the scarecrow (on a post) and its reset plate
    sx, sz = -40.5, 16.5
    K.cyl(0.1, 3.4, (sx, 0, sz), M['wood'], seg=6, col=None)
    bx((2.6, 0.12, 0.12), (sx, 2.5, sz), M['wood'])
    s = [K.lathe([(0.25, 0), (0.42, 0.3), (0.38, 0.9), (0.22, 1.1), (0, 1.12)], (sx, 1.5, sz), M['banner'], seg=10, col=None)]
    s.append(pumpkin((sx, 2.55, sz), 0.42, M, glow=True))
    s.append(K.lathe([(0.75, 0), (0.7, 0.06), (0.28, 0.1), (0.25, 0.5), (0.1, 0.62), (0, 0.6)], (sx, 3.2, sz), M['dark'], seg=14, col=None))
    for d in (-1, 1):
        s.append(K.tube([(sx + d * 0.3, 2.5, sz), (sx + d * 1.2, 2.45, sz)], 0.12, M['banner'], seg=6))
        for k in range(4):
            s.append(K.tube([(sx + d * 1.25, 2.45, sz), (sx + d * (1.4 + k * 0.05), 2.2 - k * 0.06, sz + (k - 1.5) * 0.06)], 0.025, M['hay'], seg=3))
    K.join(s)
    raven((sx + 1.2, 2.58, sz), M, 1.0, yaw=1.0)
    A.plate(M, 'crow', (sx, 0, sz - 2.0), 0.7)
    light('crow', (sx, 2.6, sz + 0.6), 0xff9a40, 1.0, 9)
    # hay bale obstacles (grid cells)
    for (i, j) in A_PUMP_BLOCKS():
        x, z = pxz(i, j)
        o = bx((2.3, 1.3, 2.3), (x, 0.65, z), M['hay'], b=0.42, seg=3)
        for d in (-0.6, 0.6):
            K.tube([(x - 1.16, 0.2, z + d), (x - 1.17, 1.1, z + d), (x - 0.9, 1.32, z + d), (x + 0.9, 1.32, z + d), (x + 1.17, 1.1, z + d), (x + 1.16, 0.2, z + d)], 0.03, M['wood'], seg=4)
        for k in range(8):
            a = k / 8 * TAU
            K.tube([(x + math.cos(a) * 1.0, 1.25, z + math.sin(a) * 1.0), (x + math.cos(a) * 1.3, 1.1 + (k % 3) * 0.1, z + math.sin(a) * 1.35)], 0.025, M['hay'], seg=3)
        K.col_box((x - 1.2, 0, z - 1.2), (x + 1.2, 1.6, z + 1.2))
    # two giant pumpkins (Sokoban crates) and the carved stone plates
    pumpkin(pxz(4, 4) and (pxz(4, 4)[0], 0, pxz(4, 4)[1]), 1.05, M, dyn='PUMPKIN_A', rot=0.1)
    pumpkin((pxz(6, 13)[0], 0, pxz(6, 13)[1]), 1.05, M, dyn='PUMPKIN_B', rot=0.4)
    for nm, (i, j) in (('PA', (8, 10)), ('PB', (2, 13))):
        x, z = pxz(i, j)
        A.plate(M, nm, (x, 0, z), 1.0)
        K.lathe([(1.15, 0), (1.2, 0.05), (1.12, 0.12), (0, 0.12)], (x, -0.04, z), M['jackglow'], seg=20, col=None)
    # hidden seed arrows (Notice)
    seeds = K.mat('seedglow', 0xfff0c0, emit=0xffd070, emit_strength=1.0)
    arrows = [(pxz(4, 5), math.pi / 2), (pxz(6, 6), 0.0), (pxz(8, 8), math.pi / 2), (pxz(6, 12), -math.pi / 2), (pxz(4, 12), math.pi), (pxz(2, 12), math.pi / 2)]
    for k, (c, yaw) in enumerate(arrows):
        a = K.extrude([(-0.6, -0.12), (0.2, -0.12), (0.2, -0.35), (0.65, 0), (0.2, 0.35), (0.2, 0.12), (-0.6, 0.12)], 0, 0.02, seeds, bevel=0, col=None)
        a.rotation_euler = (0, 0, yaw)
        a.location = K.B((c[0], 0.08, c[1]))
        A.f_apply(a)
        make_dyn(a, 'SEED_%d' % k)
    K.marker('cp_patch', (-39, 0, 0))


def A_PUMP_BLOCKS():
    return PUMP_BLOCKS


# ---------------------------------------------------------------- C: the chapel (x -9..9, z -29..-73)
def build_chapel(M, rnd):
    Y = 0.0
    X0, X1, Z0, Z1 = -9, 9, -29, -73
    sl((X0, -0.5, -52), (X1, 0.0, Z0), M['flag'], b=0)
    sl((X0, -0.5, Z1), (X1, 0.0, -62), M['flag'], b=0)
    sl((X0, -0.5, -62), (-1.6, 0.0, -52), M['flag'], b=0)
    sl((1.6, -0.5, -62), (X1, 0.0, -52), M['flag'], b=0)
    bx((3, 0.03, 20), (0, 0.015, -40), M['carpet'], b=0)
    wall('x', X0 - 1, Z0, Z1 - 1, -4, 14, 2.0, M['ashlar'])
    wall('x', X1 + 1, Z0, Z1 - 1, -4, 14, 2.0, M['ashlar'])
    wall('z', Z0 + 1, X0 - 2, X1 + 2, Y, 14, 2.0, M['ashlar'], doors=[(0, 3.6, 3.6)], k=0.75)
    wall('z', Z1 - 1, X0 - 2, X1 + 2, -4, 14, 2.0, M['ashlar'])
    # pointed vault (dark wood boards) + ribs, and the outside roof
    prof = arch(X0, X1, 12, 0.6, 10)
    verts, faces = [], []
    zs = [Z0 + 0.5 - i * 4.4 for i in range(11)]
    for z in zs:
        for (x, y) in prof:
            verts.append((x, y, z))
    n = len(prof)
    for i in range(len(zs) - 1):
        for k in range(n - 1):
            faces.append([i * n + k, (i + 1) * n + k, (i + 1) * n + k + 1, i * n + k + 1])
    K.poly_mesh(verts, faces, M['wood'])
    for z in zs[1:-1]:
        K.tube([(x, y - 0.1, z) for (x, y) in prof], 0.2, M['trim'], seg=6)
    vext([(X0, 12)] + prof[1:-1] + [(X1, 12), (X1, 20), (X0, 20)], 'z', Z0 + 1, 2.0, M['ashlar'])
    vext([(X0, 12)] + prof[1:-1] + [(X1, 12), (X1, 20), (X0, 20)], 'z', Z1 - 1, 2.0, M['ashlar'])
    vext([(-11.5, 13.6), (11.5, 13.6), (0, 22)], 'z', -51, 46, M['roof'])
    # bell-cote / spire over the front + buttresses
    sl((-2, 20, -30), (2, 26, -26), M['ashlar'], b=0.05, col=None)
    K.cyl(2.8, 8, (0, 26, -28), M['roof'], seg=4, r2=0.05, col=None)
    K.lathe([(0.2, 0), (0.08, 1.0), (0.0, 1.2)], (0, 34, -28), M['iron'], seg=6, col=None)
    bx((0.12, 1.2, 0.12), (0, 34.9, -28), M['iron'])
    bx((0.7, 0.12, 0.12), (0, 35.1, -28), M['iron'])
    for z in range(-32, -74, -7):
        for s in (-1, 1):
            sl((s * 11 - 0.8, -0.2, z - 0.8), (s * 11 + 0.8, 10, z + 0.8), M['ashlar'], b=0.06, col=None)
            K.cyl(0.5, 3.0, (s * 11, 10, z), M['trim'], seg=6, r2=0.05, col=None)
    # windows, rose window over the door, outside the front: pointed door trim
    for z in range(-36, -70, -7):
        for s in (-1, 1):
            window('x', s * X1, -s, z, 4.0, 2.2, 5.5, M['glass'], M['trim'])
    rose_window('z', Z0, -1, 0, 8.4, 2.8, M['rose'], M['trim'])
    rose_window('z', Z0 + 2.05, 1, 0, 8.4, 2.8, M['rose'], M['trim'])
    A.arch_trim('z', Z0 + 2.05, 0, 4.2, 0, 3.6, M['trim'], r=0.18, k=0.75)
    # pews
    for z in [-34 - k * 2.0 for k in range(9)]:
        for s in (-1, 1):
            x = s * 5.0
            sl((x - 3.0, 0.42, z - 0.35), (x + 3.0, 0.5, z + 0.25), M['oak'], b=0.02, col=None)
            bx((6.0, 0.9, 0.08), (x, 0.95, z + 0.3), M['oak'], b=0.02)
            for d in (-2.9, 2.9):
                vext([(z - 0.4, 0), (z + 0.35, 0), (z + 0.35, 1.35), (z + 0.1, 1.5), (z - 0.4, 0.5)], 'x', x + d, 0.1, M['oak'])
            K.col_box((x - 3.0, 0, z - 0.4), (x + 3.0, 1.0, z + 0.35))
    # candelabras and chandeliers
    for (x, z) in ((-7.5, -33), (7.5, -33), (-7.5, -60), (7.5, -60)):
        A.candelabra({'brass': M['iron'], 'wax': M['wax'], 'flame': M['flame']}, (x, 0, z), 2.2)
        light('chap_%d_%d' % (x, z), (x, 2.5, z), 0xffb060, 1.1, 12)
    for z in (-40, -55):
        K.tube([(0, 17, z), (0, 9, z)], 0.04, M['iron'], seg=4)
        K.torus(1.6, 0.06, (0, 8.6, z), M['iron'], seg=24, seg2=4)
        for i in range(8):
            a = i / 8 * TAU
            candle((math.cos(a) * 1.6, 8.66, z + math.sin(a) * 1.6), M['wax'], M['flame'], h=0.35, r=0.05, seg=6)
        light('chand%d' % z, (0, 8, z), 0xffb060, 1.2, 16)
    # banners
    for z in (-42, -56):
        for s in (-1, 1):
            bx((0.06, 4.0, 1.4), (s * 8.95, 8.5, z), M['banner'], b=0)
            vext([(z - 0.7, 6.5), (z, 5.8), (z + 0.7, 6.5)], 'x', s * 8.95, 0.06, M['banner'])
    # the trapdoor slab (dyn) over the stair, a ramp down to the crypt (y -8 at z -62)
    td = [bx((3.2, 0.3, 10.0), (0, -0.15, -57), M['flag']), bx((2.0, 0.06, 0.2), (0, 0.02, -57), M['iron'])]
    td.append(K.torus(0.25, 0.04, (0, 0.03, -55), M['iron'], seg=12, seg2=4))
    make_dyn(K.join(td), 'TRAPDOOR')
    for i in range(16):
        z0 = -52 - i * 0.625
        sl((-1.6, -8, z0 - 0.64), (1.6, -0.5 - i * 0.47, z0), M['stone'], b=0.02, col=None)
    K.col_ramp((-1.6, -8, -62), (1.6, 0, -52), axis='z', up=1)
    sl((-2.4, -8, -52), (-1.6, 0, -62), M['brick'])
    sl((1.6, -8, -52), (2.4, 0, -62), M['brick'])
    # the altar, the organ, the pedal plates, the bellows
    sl((-3, 0, -67), (3, 0.4, -64.5), M['stone'], b=0.04)
    sl((-2.2, 0.4, -66.4), (2.2, 1.4, -65.0), M['moss'], b=0.04)
    bx((4.6, 0.06, 1.6), (0, 1.43, -65.7), M['banner'], b=0)
    for x in (-1.6, 1.6):
        candle((x, 1.46, -65.7), M['wax'], M['flame'], h=0.5, r=0.06)
    K.lathe([(0.0, 0), (0.18, 0.02), (0.08, 0.3), (0.2, 0.55), (0, 0.5)], (0, 1.46, -65.8), M['silver'], seg=10, col=None)
    # organ pipes against the back wall
    for k in range(25):
        x = -7.2 + k * 0.6
        h = 6 + 4.5 * math.sin(math.pi * k / 24) + (0.6 if k % 2 else 0)
        K.lathe([(0.2, 0), (0.2, h - 0.6), (0.24, h - 0.5), (0.2, h - 0.45), (0.2, h), (0.0, h)], (x, 3.2, -72.6), M['silver'] if k % 3 else M['brass'], seg=8, col=None)
        bx((0.18, 0.08, 0.06), (x, 3.6, -72.38), M['dark'], b=0)
    sl((-7.8, 0, -73), (7.8, 3.2, -71.4), M['oak'], b=0.05)
    for x in (-7.6, 7.6):
        K.lathe([(0.35, 0), (0.3, 0.3), (0.25, 12), (0.4, 12.3), (0, 12.5)], (x, 0, -72.2), M['oak'], seg=8, col=None)
    # console with keyboards and the music stand
    sl((-2.2, 0, -71.4), (2.2, 1.0, -70.2), M['oak'], b=0.04)
    for row in range(2):
        bx((3.6, 0.06, 0.4), (0, 1.05 + row * 0.18, -70.4 - row * 0.3), M['white'], b=0)
        for k in range(18):
            bx((0.08, 0.05, 0.22), (-1.7 + k * 0.2, 1.11 + row * 0.18, -70.5 - row * 0.3), M['dark'], b=0)
    sl((-1.8, 0, -69.6), (1.8, 0.5, -69.0), M['oak'], b=0.03)
    stand = xform(K.box((1.6, 0.02, 1.1), (0, 1.9, -70.9), M['sheet'], bevel=0, col=None), (0, 1.9, -70.9), rot=(math.radians(70), 0, 0))
    fit_uv(stand)
    # hidden notes: four symbols with order numbers over the sheet (Notice)
    icons = {
        'Bat': [(-0.5, 0), (-0.3, 0.12), (-0.18, 0.02), (0, 0.14), (0.18, 0.02), (0.3, 0.12), (0.5, 0), (0.25, -0.08), (0, -0.04), (-0.25, -0.08)],
        'Rose': [(math.cos(a) * (0.3 if i % 2 else 0.18), math.sin(a) * (0.3 if i % 2 else 0.18)) for i, a in enumerate([k / 10 * TAU for k in range(10)])],
        'Moon': [(math.cos(a) * 0.3, math.sin(a) * 0.3) for a in [math.pi * 0.3 + k / 10 * math.pi * 1.4 for k in range(11)]] + [(math.cos(a) * 0.2 + 0.08, math.sin(a) * 0.22) for a in [math.pi * 1.7 - k / 8 * math.pi * 1.4 for k in range(9)]],
        'Skull': [(-0.22, 0.05), (-0.2, 0.22), (0, 0.3), (0.2, 0.22), (0.22, 0.05), (0.12, -0.05), (0.12, -0.18), (-0.12, -0.18), (-0.12, -0.05)],
    }
    glowm = K.mat('noteglow', 0xd9c2ff, emit=0xb48cff, emit_strength=3.0)
    order = ['Bat', 'Rose', 'Moon', 'Skull']
    for k, name in enumerate(order):
        u = -1.8 + k * 1.2
        parts = [vext([(u + px * 1.2, 3.2 + py * 1.2) for (px, py) in icons[name]], 'z', -69.3, 0.04, glowm)]
        parts.append(K.text(['I', 'II', 'III', 'IV'][k], (u, 2.6, -69.3), 0.3, glowm, depth=0.02))
        make_dyn(K.join(parts), 'NOTE_%d' % k)
    for (name, x) in ORGAN:
        A.plate(M, 'ped_' + name, (x, 0, -67.8), 0.75)
        vext([(x + px * 1.1, 0.95 + py * 1.1) for (px, py) in icons[name]], 'z', -66.9 - 0.0, 0.05, M['brass'])
        K.cyl(0.05, 0.9, (x, 0, -66.95), M['iron'], seg=5, col=None, bevel=0)
    # the bellows (a leather bag on a frame) and its plate
    bx_ = 7.0
    A.plate(M, 'bellows', (bx_, 0, -69.2), 0.8)
    for k in range(4):
        K.lathe([(0.9 - k * 0.05, 0), (0.95 - k * 0.05, 0.15), (0.9 - k * 0.05, 0.3)], (bx_, 1.2 + k * 0.3, -71.4), M['leather'], seg=12, col=None)
    bx((2.0, 0.12, 1.4), (bx_, 2.45, -71.4), M['oak'])
    K.tube([(bx_, 2.5, -71.4), (bx_ - 2.0, 3.0, -72.0), (-6.5, 3.2, -72.3)], 0.08, M['brass'], seg=6)
    K.marker('cp_chapel', (0, 0, -31.5))


# ---------------------------------------------------------------- D: the crypt (y -8)
def build_crypt(M, rnd):
    Y = -8.0
    TOP = -4.2
    rows, cols = len(CRYPT), len(CRYPT[0])
    x0, x1 = -14, -14 + cols * CELL
    z0, z1 = -62, -62 - rows * CELL
    # floor (minus the pit), ceiling
    for j in range(rows):
        for i in range(cols):
            c = CRYPT[j][i]
            x, z = cxz(i, j)
            if c in 'PR':
                continue
            if c == '#':
                sl((x - 2, Y, z - 2), (x + 2, TOP, z + 2), M['brick'], b=0.0)
            else:
                sl((x - 2, Y - 0.5, z - 2), (x + 2, Y, z + 2), M['flag'], b=0)
    sl((x0, TOP, z1), (x1, TOP + 0.5, z0), M['brick'], b=0, col='box')
    # the stair cell (3, 0) opens upward: cut the ceiling there (the ramp from the chapel arrives at z -62)
    # vault ribs in the corridors, cobwebs, coffins in niches, bones
    for j in range(rows):
        for i in range(cols):
            c = CRYPT[j][i]
            if c in '#R':
                continue
            x, z = cxz(i, j)
            K.tube([(x - 2, TOP - 0.2, z), (x, TOP - 0.05, z), (x + 2, TOP - 0.2, z)], 0.12, M['stone'], seg=5)
            if (i + j) % 3 == 0:
                light('cr_%d_%d' % (i, j), (x, Y + 2.6, z), 0x9affb0 if (i + j) % 2 else 0xffb060, 0.9, 9)
                lantern((x + 1.6, Y + 1.8, z), M['iron'], M['glowgreen'] if (i + j) % 2 else M['glowwarm'], 0.7)
    # the low crawl cell (3, 3): ceiling at Y + 1.62
    x, z = cxz(3, 3)
    sl((x - 2, Y + 1.62, z - 2), (x + 2, TOP, z + 2), M['brick'], b=0.02)
    for k in range(6):
        boulder((x + rnd.uniform(-1.6, 1.6), Y, z + rnd.uniform(-1.8, 1.8) * (1 if k % 2 else -1)), (0.4, 0.2, 0.4), M['stone'], seed=300 + k)
    # gate G1 between (5,1) and (6,1) at x 10; lever v1 in (6,2)
    gx = cxz(6, 1)[0] - 2
    g = [bx((0.14, 3.8, 0.14), (gx, Y + 1.9, cxz(6, 1)[1] + d), M['iron']) for d in (-1.6, -0.8, 0, 0.8, 1.6)]
    g += [bx((0.14, 0.14, 4.0), (gx, Y + yy, cxz(6, 1)[1]), M['iron']) for yy in (0.8, 2.0, 3.2)]
    make_dyn(K.join(g), 'DOOR_g1')
    A.lever(M, 'v1', (cxz(6, 2)[0], Y, cxz(6, 2)[1] - 1.0))
    # breakable wall in (8, 4)
    x, z = cxz(8, 4)
    w = [bx((4.0, 3.8, 0.8), (x, Y + 1.9, z), M['brick'], b=0.03)]
    for k in range(5):
        w.append(bx((0.06, 1.2, 0.84), (x - 1.4 + k * 0.7, Y + 1.0 + (k % 2) * 1.2, z), M['dark'], b=0))
    make_dyn(K.join(w), 'BRK_wall')
    # the pit (4..6, 5): a dark drop with glowing ooze, hidden bridge planks
    px0, px1 = cxz(4, 5)[0] - 2, cxz(6, 5)[0] + 2
    pz = cxz(4, 5)[1]
    sl((px0, Y - 7, pz - 2), (px1, Y - 6.5, pz + 2), M['ooze'], b=0, col=None)
    K.col_box((px0, Y - 9, pz - 2), (px1, Y - 5.5, pz + 2), kill=1, cam=0)
    for (a, b) in (((px0, pz - 2), (px1, pz - 2.1)), ((px0, pz + 2), (px1, pz + 2.1))):
        sl((a[0], Y - 6.5, min(a[1], b[1])), (b[0], Y, max(a[1], b[1])), M['brick'], b=0, col=None)
    for xx in (px0 - 0.2, px1):
        sl((xx, Y - 7, pz - 2.1), (xx + 0.2, Y - 0.5, pz + 2.1), M['brick'], b=0, col=None)
    for k in range(10):
        K.cyl(0.05, rnd.uniform(0.4, 1.2), (rnd.uniform(px0 + 0.5, px1 - 0.5), Y - 6.6, pz + rnd.uniform(-1.6, 1.6)), M['bone'], seg=4, r2=0.0, col=None, bevel=0)
    for k in range(3):
        x = cxz(4 + k, 5)[0]
        parts = [bx((4.0, 0.12, 1.6), (x, Y - 0.06, pz), M['wood'], b=0.02)]
        for d in (-0.6, 0.6):
            parts.append(K.tube([(x - 2, Y + 0.05, pz + d), (x + 2, Y + 0.05, pz + d)], 0.04, M['magic'], seg=4))
        make_dyn(K.join(parts), 'HBRIDGE_%d' % k)
    # timed button in (3,5); gate T in (8,6); lever v2 in (3,7)
    A.button(M, 'crypt', (cxz(3, 5)[0], Y, cxz(3, 5)[1]))
    x, z = cxz(8, 6)
    g = [bx((0.14, 3.8, 0.14), (x + d, Y + 1.9, z), M['iron']) for d in (-1.6, -0.8, 0, 0.8, 1.6)]
    g += [bx((4.0, 0.14, 0.14), (x, Y + yy, z), M['iron']) for yy in (0.8, 2.0, 3.2)]
    make_dyn(K.join(g), 'DOOR_t')
    A.lever(M, 'v2', (cxz(3, 7)[0], Y, cxz(3, 7)[1] - 1.2))
    # photo 2 behind a breakable coffin in (1, 5)
    x, z = cxz(1, 5)
    c = [bx((1.4, 0.9, 2.6), (x, Y + 0.45, z - 0.4), M['oak'], b=0.06, seg=2), bx((1.5, 0.2, 2.7), (x, Y + 1.0, z - 0.4), M['wood'], b=0.05)]
    c.append(xform(bx((0.12, 0.9, 0.12), (0, 0, 0), M['brass']), (0, 0, 0), move=(x, Y + 1.15, z - 0.4)))
    make_dyn(K.join(c), 'BRK_coffin')
    K.marker('photo2', (x, Y + 0.6, z - 0.4))
    # coffins and bones along the walls (decor)
    for (i, j) in ((1, 1), (1, 3), (5, 3), (8, 2), (5, 7), (7, 7)):
        x, z = cxz(i, j)
        bx((1.0, 0.7, 2.0), (x + 1.3, Y + 0.35, z), M['wood'], b=0.05, seg=2)
        K.sphere(0.12, (x + 1.2, Y + 0.82, z + 0.5), M['bone'], seg=8)
    # skeleton bits scattered
    for k in range(14):
        i, j = rnd.randrange(cols), rnd.randrange(rows)
        if CRYPT[j][i] in '.v':
            x, z = cxz(i, j)
            K.tube([(x + rnd.uniform(-1.5, 1.5), Y + 0.05, z + rnd.uniform(-1.5, 1.5)), (x + rnd.uniform(-1.5, 1.5), Y + 0.05, z + rnd.uniform(-1.5, 1.5))], 0.04, M['bone'], seg=4)
    # the exit: a ramp from (1,7) west, up to the mausoleum floor (y 0 at x -26)
    ex, ez = cxz(1, 7)
    K.col_ramp((-26, Y, ez - 2), (ex - 2, 0, ez + 2), axis='x', up=-1)
    for k in range(20):
        xa = ex - 2 - k * 0.8
        sl((xa - 0.8, Y, ez - 2), (xa, Y + (k + 1) * 0.4, ez + 2), M['stone'], b=0.02, col=None)
    sl((-26, Y, ez + 2), (ex - 2, 0.0, ez + 2.6), M['brick'], b=0)
    sl((-26, Y, ez - 2.6), (ex - 2, 0.0, ez - 2), M['brick'], b=0)
    for k in range(5):
        xa = ex - 2 - k * 2
        yr = Y + (k * 2 + 1) * 0.5
        sl((xa - 2, yr + 3.4, ez - 2.6), (xa, yr + 4.4, ez + 2.6), M['brick'], b=0)
    K.marker('cp_crypt', (0, Y, -64.5))
    K.marker('cp_crypt2', (cxz(8, 3)[0], Y, cxz(8, 3)[1]))
    K.marker('cp_crypt3', (cxz(8, 5)[0], Y, cxz(8, 5)[1]))


# ---------------------------------------------------------------- E: the mausoleum (x -42..-22, z -86..-98)
def build_mausoleum(M, rnd):
    X0, X1, Z0, Z1 = -42, -22, -86, -98
    sl((X0, -0.5, Z1), (-26, 0, Z0), M['flag'], b=0)
    # walls (door to the south x -34..-30)
    wall('x', X0 - 1, Z0 + 2, Z1 - 2, -0.5, 8, 2.0, M['mossdark'])
    wall('x', X1 + 1, Z0 + 2, Z1 - 2, -9, 8, 2.0, M['mossdark'], doors=[(-92, 4.6, 9.0)], k=0.75)
    for z in [-94.0 + k * 0.45 for k in range(10)]:
        K.cyl(0.04, 3.6, (-21, 0, z), M['iron'], seg=5, col=None, bevel=0)
    for yy in (0.4, 1.8, 3.2):
        K.tube([(-21, yy, -94.3), (-21, yy, -89.7)], 0.04, M['iron'], seg=4)
    K.col_box((-22, 0, -94.3), (-20, 4.0, -89.7), cam=0)
    wall('z', Z0 + 1, X0 - 2, X1 + 2, 0, 8, 2.0, M['mossdark'], doors=[(-32, 3.6, 3.4)], k=0.75)
    wall('z', Z1 - 1, X0 - 2, X1 + 2, -0.5, 8, 2.0, M['mossdark'])
    sl((X0 - 2, 8, Z1 - 2), (X1 + 2, 8.6, Z0 + 2), M['stone'], b=0.05)
    vext([(X0 - 2.5, 8.6), (X1 + 2.5, 8.6), (-32, 12.5)], 'z', -92, 15, M['roof'])
    # stairwell railing (the ramp from the crypt arrives at x -26)
    for z in (-89.7, -94.3):
        K.tube([(-26, 1.0, z), (-22, 1.0, z)], 0.05, M['iron'], seg=5)
        for x in (-26, -24, -22):
            K.cyl(0.04, 1.0, (x, 0, z), M['iron'], seg=5, col=None, bevel=0)
    K.col_box((-26.1, 0, -94.4), (-22, 1.2, -94.2), cam=0)
    K.col_box((-26.1, 0, -89.8), (-22, 1.2, -89.6), cam=0)
    # four sarcophagi in niches (I..IV) with name plaques; ghost candles (hidden) above them
    names = [('I', 'ELSA', '1801'), ('II', 'MORWEN', '1813'), ('III', 'ODILE', '1822'), ('IV', 'RAVENNA', '1840')]
    for k, (nr, nm, yr) in enumerate(names):
        x = -39 + k * 4.2
        z = -96.2
        sl((x - 1.6, 0, z - 1.8), (x + 1.6, 4.4, z - 1.6), M['stone'], b=0, col=None)
        vext(lancet(x, 0, 3.0, 2.6, 0.75), 'z', z - 1.55, 0.1, M['dark'])
        sl((x - 0.9, 0, z - 1.2), (x + 0.9, 0.9, z + 1.2), M['moss'], b=0.06)
        sl((x - 1.0, 0.9, z - 1.3), (x + 1.0, 1.15, z + 1.3), M['stone'], b=0.06)
        K.lathe([(0.0, 0), (0.25, 0.02), (0.3, 0.12), (0.18, 0.24), (0, 0.26)], (x, 1.15, z + 0.6), M['stone'], seg=10, col=None)
        K.text(nr, (x, 3.6, z - 1.45), 0.45, M['bronze'], depth=0.04)
        bx((1.6, 0.5, 0.06), (x, 0.55, z + 1.23), M['bronze'], b=0)
        K.text(nm + ' ' + yr, (x, 0.55, z + 1.27), 0.16, M['dark'], depth=0.01)
        parts = []
        for c in range(MAUS_CANDLES[k]):
            cx = x - 0.6 + c * (1.2 / max(1, MAUS_CANDLES[k] - 1)) if MAUS_CANDLES[k] > 1 else x
            parts.append(candle((cx, 1.15, z - 0.6), M['wax'], M['ghostflame'], h=0.4, r=0.06, seg=6))
        make_dyn(K.join(parts), 'GCANDLE_%d' % k)
        # real (visible) decoy candles: the same number for all
        for c in range(2):
            candle((x - 0.75 + c * 1.5, 1.15, z + 1.0), M['wax'], M['flame'], h=0.3, r=0.05, seg=6)
    K.text('COUNT THE FLAMES', (-32, 6.4, -97.6), 0.42, M['bronze'], depth=0.04)
    K.text('THAT ONLY THE LIVING CANNOT SEE', (-32, 5.8, -97.6), 0.32, M['bronze'], depth=0.04)
    # the bronze doors (dyn) with the code dial
    for s in (-1, 1):
        d = [vext([(0, 0), (s * 1.8, 0)] + ([p for p in reversed(arch(-1.8, 1.8, 3.4, 0.75, 6)) if p[0] >= 0] if s > 0 else [p for p in arch(-1.8, 1.8, 3.4, 0.75, 6) if p[0] <= 0]), 'z', -86.2, 0.2, M['bronze'])]
        d[0].location = K.B((-32, 0, 0))
        A.f_apply(d[0])
        d.append(K.torus(0.3, 0.05, (-32 + s * 0.5, 1.6, -86.05), M['brass'], seg=12, seg2=4, axis='z'))
        make_dyn(K.join(d), 'MDOOR_' + ('R' if s > 0 else 'L'), origin=(-32 + s * 1.8, 0, -86.2))
    sl((-31.3, 1.0, -86.6), (-30.5, 1.9, -86.45), M['brass'], b=0.02, col=None)
    K.marker('lock_pos', (-31, 0, -87.2))
    for (x, z) in ((-40.5, -87.5), (-23.5, -87.5)):
        A.candelabra({'brass': M['iron'], 'wax': M['wax'], 'flame': M['flame']}, (x, 0, z), 2.0)
        light('maus%d' % x, (x, 2.3, z), 0xffb060, 1.0, 10)
    light('ghosts', (-32, 2.5, -95), 0x80ffb0, 0.8, 12)
    K.marker('cp_maus', (-24.5, 0, -92))


# ---------------------------------------------------------------- F: the greenhouse (x 18..54, z -40..-80)
LILY = {'A': ((27.6, -58), (31.8, -58)), 'B': ((40.2, -58), (44.4, -58))}


def build_greenhouse(M, rnd):
    X0, X1, Z0, Z1 = 18, 54, -40, -80
    ground_slabs(X0, X1, Z0, Z1, [(26, 46, -50, -66)], -0.5, 0, M['flag'])
    # brick base wall, iron frame, glass panes; doors: west (z -78), east (z -50)
    for (axis, c, a0, a1, doors) in (('x', X0, Z0, Z1, [(-77.5, 3.0, 2.8)]), ('x', X1, Z0, Z1, [(-50, 3.0, 2.8)]), ('z', Z0, X0, X1, []), ('z', Z1, X0, X1, [])):
        lo, hi = min(a0, a1), max(a0, a1)
        segs = [(lo, hi)]
        for (dc, dw, dh) in doors:
            segs = [(lo, dc - dw / 2), (dc + dw / 2, hi)]
        for (u0, u1) in segs:
            wall(axis, c, u0, u1, 0, 1.0, 0.5, M['brick'], col=False)
            mn = A.gp(axis, u0, 0, c - 0.25)
            mx = A.gp(axis, u1, 7, c + 0.25)
            K.col_box([min(mn[i], mx[i]) for i in range(3)], [max(mn[i], mx[i]) for i in range(3)], cam=0)
            n = max(1, int((u1 - u0) / 2.0))
            for k in range(n + 1):
                u = u0 + (u1 - u0) * k / n
                K.cyl(0.07, 7.0, A.gp(axis, u, 0, c), M['iron'], seg=6, col=None, bevel=0)
            for yy in (1.0, 3.6, 7.0):
                K.tube([A.gp(axis, u0, yy, c), A.gp(axis, u1, yy, c)], 0.06, M['iron'], seg=5)
            mn = A.gp(axis, u0, 1.0, c - 0.02)
            mx = A.gp(axis, u1, 7.0, c + 0.02)
            sl([min(mn[i], mx[i]) for i in range(3)], [max(mn[i], mx[i]) for i in range(3)], M['glasspane'], b=0, col=None)
    # the ridged glass roof with iron trusses
    vext([(X0, 7), (X1, 7), ((X0 + X1) / 2, 13)], 'z', (Z0 + Z1) / 2, Z0 - Z1, M['glasspane'])
    for z in range(int(Z0), int(Z1) - 1, -4):
        K.tube([(X0, 7, z), ((X0 + X1) / 2, 13, z), (X1, 7, z)], 0.08, M['iron'], seg=5)
        K.tube([(X0 + 4, 7, z), ((X0 + X1) / 2, 11.5, z), (X1 - 4, 7, z)], 0.04, M['iron'], seg=4)
    K.tube([((X0 + X1) / 2, 13, Z0), ((X0 + X1) / 2, 13, Z1)], 0.1, M['iron'], seg=5)
    # the poisoned pond (x 26..46, z -50..-66) with the island and lily pads
    sl((26, -0.6, -66), (46, -0.3, -50), M['ooze'], b=0, col=None)
    for (mn, mx) in (((25.5, -0.6, -66.5), (46.5, 0.12, -66)), ((25.5, -0.6, -50), (46.5, 0.12, -49.5)), ((25.5, -0.6, -66), (26, 0.12, -50)), ((46, -0.6, -66), (46.5, 0.12, -50))):
        sl(mn, mx, M['stone'], b=0.03)
    K.col_box((26, -4, -66), (46, -0.25, -50), kill=1, cam=0)
    sl((26, -4, -66), (46, -0.6, -50), M['dark'], b=0, col=None)
    # floor gap under the pond: the greenhouse floor slab is under it, so push the kill above it
    K.lathe([(2.4, 0), (2.5, 0.4), (2.3, 0.5), (0, 0.5)], (36, -0.3, -58), M['moss'], seg=20)
    K.lathe([(0.6, 0), (0.45, 0.3), (0.3, 1.0), (0.55, 1.1), (0, 1.2)], (36, 0.2, -58), M['stone'], seg=10)
    clapper = [K.lathe([(0.0, 0), (0.25, 0.05), (0.32, 0.25), (0.22, 0.5), (0.08, 0.6), (0.06, 1.6), (0.12, 1.7), (0, 1.75)], (36, 1.4, -58), M['bronze'], seg=12, col=None)]
    clapper.append(K.torus(0.12, 0.04, (36, 3.2, -58), M['iron'], seg=10, seg2=4, axis='z'))
    make_dyn(K.join(clapper), 'IT_clapper', origin='bottom')
    light('pond', (36, 2.5, -58), 0x80ff90, 1.2, 14)
    for name, (a, b) in LILY.items():
        x, z = a
        pad = [K.lathe([(1.3, 0), (1.35, 0.05), (1.3, 0.12), (0, 0.12)], (x, -0.12, z), M['plant'], seg=20, col=None)]
        pad.append(bx((0.5, 0.13, 0.08), (x + 1.0, -0.06, z), M['ooze'], b=0))
        pad.append(K.lathe([(0.0, 0), (0.15, 0.1), (0.22, 0.3), (0.0, 0.42)], (x - 0.6, 0.0, z + 0.5), M['maw'], seg=8, col=None))
        make_dyn(K.join(pad), 'LILY_' + name)
    # beds with strange plants, hanging baskets, potting shelves (photo 3 on the high one)
    for (x0_, x1_, z0_, z1_) in ((19.5, 23, -42, -74), (48, 52, -54, -76), (28, 44, -70, -74), (28, 44, -42, -46)):
        sl((x0_, 0, z1_), (x1_, 0.8, z0_), M['brick'], b=0.04)
        sl((x0_ + 0.2, 0.8, z1_ + 0.2), (x1_ - 0.2, 0.9, z0_ - 0.2), M['soil'], b=0, col=None)
        for k in range(int((z0_ - z1_) * (x1_ - x0_) / 6)):
            x, z = rnd.uniform(x0_ + 0.5, x1_ - 0.5), rnd.uniform(z1_ + 0.5, z0_ - 0.5)
            h = rnd.uniform(0.6, 1.8)
            K.tube([(x, 0.9, z), (x + rnd.uniform(-0.3, 0.3), 0.9 + h * 0.6, z + rnd.uniform(-0.3, 0.3)), (x + rnd.uniform(-0.5, 0.5), 0.9 + h, z + rnd.uniform(-0.5, 0.5))], 0.05, M['plant'], seg=4)
            if k % 3 == 0:
                K.sphere(rnd.uniform(0.12, 0.25), (x, 0.9 + h, z), M['maw'] if k % 2 else M['jackglow'], seg=8, scale=(1, 0.7, 1))
    for k in range(8):
        x, z = rnd.uniform(22, 50), rnd.uniform(-44, -76)
        K.tube([(x, 12, z), (x, 5.6, z)], 0.015, M['iron'], seg=3)
        K.lathe([(0.0, 0), (0.45, 0.1), (0.55, 0.45), (0, 0.4)], (x, 5.0, z), M['terracotta'], seg=10, col=None)
        for v in range(5):
            a = v / 5 * TAU
            K.tube([(x, 5.4, z), (x + math.cos(a) * 0.6, 4.4, z + math.sin(a) * 0.6), (x + math.cos(a) * 0.7, 3.4, z + math.sin(a) * 0.7)], 0.03, M['leaf'], seg=3)
    sl((49, 0, -78.5), (53, 4.6, -79.8), M['oak'], b=0.04)
    for k in range(4):
        bx((4.0, 0.08, 1.4), (51, 1.0 + k * 1.15, -79.0), M['oak'])
        for c in range(4):
            K.lathe([(0.0, 0), (0.18, 0.02), (0.22, 0.25), (0, 0.25)], (49.5 + c * 1.0, 1.08 + k * 1.15, -79.0), M['terracotta'], seg=8, col=None)
    K.marker('photo3', (51, 5.4, -79.0))
    for (x, z) in ((20.5, -60), (52, -45), (36, -76))[:2]:
        lantern((x, 2.6, z), M['iron'], M['glowgreen'], 0.8)
    light('gh_w', (21, 3, -66), 0x9affb0, 1.0, 12)
    light('gh_e', (51, 3, -48), 0x9affb0, 1.0, 12)
    light('gh_s', (36, 3, -76), 0xffb060, 0.9, 12)
    K.marker('cp_green', (20.5, 0, -77.5))
    K.marker('cp_green2', (48.5, 0, -50))


# ---------------------------------------------------------------- G: the bell tower (x 59..69, z -45..-55)
def build_belltower(M, rnd):
    X0, X1, Z0, Z1, TOP = 59, 69, -45, -55, 34
    sl((54, -0.5, -48.5), (59, 0, -51.5), M['flag'], b=0)
    sl((54, 0, -47.9), (59, 3.6, -48.5), M['brick'])
    sl((54, 0, -51.5), (59, 3.6, -52.1), M['brick'])
    sl((54, 3.4, -52.1), (59, 4.0, -47.9), M['brick'], col=None)
    sl((X0, -0.5, Z1), (X1, 0, Z0), M['flag'], b=0)
    wall('x', X0 - 1, Z0 + 2, Z1 - 2, 0, 24, 2.0, M['ashlar'], doors=[(-50, 3.0, 3.0)], k=0.75)
    wall('x', X1 + 1, Z0 + 2, Z1 - 2, 0, 24, 2.0, M['ashlar'])
    wall('z', Z0 + 1, X0 - 2, X1 + 2, 0, 24, 2.0, M['ashlar'])
    wall('z', Z1 - 1, X0 - 2, X1 + 2, 0, 24, 2.0, M['ashlar'])
    # belfry: corner piers + arches (open sides), floor at 24 with a hole for the lift
    for (x, z) in ((X0 - 1, Z0 + 1), (X1 + 1, Z0 + 1), (X0 - 1, Z1 - 1), (X1 + 1, Z1 - 1)):
        sl((x - 1.2, 24, z - 1.2), (x + 1.2, 31, z + 1.2), M['ashlar'], b=0.05)
    for (axis, c) in (('z', Z0 + 1), ('z', Z1 - 1), ('x', X0 - 1), ('x', X1 + 1)):
        a0, a1 = (X0 + 0.2, X1 - 0.2) if axis == 'z' else (Z1 + 0.2, Z0 - 0.2)
        vext([(a0, 31)] + arch(a0, a1, 27, 0.7, 8) + [(a1, 31)], axis, c, 2.0, M['ashlar'])
        mn = A.gp(axis, a0, 24, c - 1)
        mx = A.gp(axis, a1, 25.1, c + 1)
        sl([min(mn[i], mx[i]) for i in range(3)], [max(mn[i], mx[i]) for i in range(3)], M['trim'], b=0.04)
        K.col_box([min(mn[i], mx[i]) for i in range(3)], [max(mn[i], mx[i]) + (0 if i != 1 else 2.5) for i in range(3)], cam=0)
    sl((X0 - 2, 31, Z1 - 2), (X1 + 2, 32, Z0 + 2), M['ashlar'], b=0.05, col=None)
    K.cyl(9.0, 12, (64, 32, -50), M['roof'], seg=4, r2=0.1, col=None)
    K.lathe([(0.3, 0), (0.1, 1.2), (0, 1.5)], (64, 44, -50), M['iron'], seg=6, col=None)
    for (mn, mx) in (((X0, 23.4, Z1), (X1, 24, -52)), ((X0, 23.4, -48), (X1, 24, Z0)), ((X0, 23.4, -52), (62, 24, -48)), ((66, 23.4, -52), (X1, 24, -48))):
        sl(mn, mx, M['wood'], b=0.02)
    # spiral ramps along the walls with corner landings
    def ramp(mn, mx, axis, up):
        K.col_ramp(mn, mx, axis=axis, up=up)
        n = 8
        L = (mx[0] - mn[0]) if axis == 'x' else (mx[2] - mn[2])
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n
            h = mn[1] + (mx[1] - mn[1]) * ((k + 1) / n if up > 0 else (n - k) / n)
            if axis == 'x':
                sl((mn[0] + L * t0, mn[1] - 0.3, mn[2]), (mn[0] + L * t1, h, mx[2]), M['stone'], b=0.02, col=None)
            else:
                sl((mn[0], mn[1] - 0.3, mn[2] + L * t0), (mx[0], h, mn[2] + L * t1), M['stone'], b=0.02, col=None)
    ramp((61.5, 0, -47.5), (66.5, 3.2, -45), 'x', 1)
    sl((66.5, 2.6, -47.5), (69, 3.2, -45), M['stone'], b=0.03)
    ramp((66.5, 3.2, -52.5), (69, 6.4, -47.5), 'z', -1)
    sl((66.5, 5.8, -55), (69, 6.4, -52.5), M['stone'], b=0.03)
    ramp((61.5, 6.4, -55), (66.5, 9.6, -52.5), 'x', -1)
    sl((59, 9.0, -55), (61.5, 9.6, -52.5), M['stone'], b=0.03)
    ramp((59, 9.6, -52.5), (61.5, 12.8, -47.5), 'z', 1)
    sl((59, 12.2, -47.9), (61.9, 12.8, -45), M['stone'], b=0.03)
    # the lift (counterweight platform) from 12.8 to 24 in the middle
    lf = [bx((3.8, 0.3, 3.8), (64, 12.65, -50), M['wood'], b=0.03)]
    for (x, z) in ((62.2, -48.2), (65.8, -48.2), (62.2, -51.8), (65.8, -51.8)):
        lf.append(K.tube([(x, 12.8, z), (64, 15.0, -50)], 0.025, M['iron'], seg=4))
    lf.append(K.torus(0.2, 0.05, (64, 15.05, -50), M['iron'], seg=10, seg2=4))
    make_dyn(K.join(lf), 'LIFT')
    K.tube([(64, 31, -50), (64, 15.2, -50)], 0.03, M['iron'], seg=4)
    # the bell (hangs over the shaft) on a beam
    bx((10.5, 0.6, 0.6), (64, 30.4, -50), M['oak'], b=0.04)
    bell = [K.lathe([(0.0, 0), (2.0, 0.0), (2.05, 0.25), (1.75, 0.6), (1.3, 1.6), (1.2, 2.6), (1.0, 3.0), (0.4, 3.2), (0, 3.25)], (64, 26.4, -50), M['bronze'], seg=28, col=None, cap=False)]
    bell.append(K.torus(1.9, 0.08, (64, 26.6, -50), M['brass'], seg=32, seg2=6))
    bell.append(K.lathe([(1.85, 0.02), (1.6, 0.6), (1.18, 1.6), (1.08, 2.6), (0.9, 2.95), (0, 3.1)], (64, 26.4, -50), M['dark'], seg=24, col=None, cap=False))
    bell.append(K.torus(0.3, 0.08, (64, 29.75, -50), M['iron'], seg=12, seg2=4, axis='z'))
    make_dyn(K.join(bell), 'BELL', origin=(64, 30.1, -50))
    for (nm, x, z) in (('ropeA', 60.6, -46.4), ('ropeB', 67.4, -53.6)):
        A.plate(M, nm, (x, 24, z), 0.7)
        K.tube([(x, 30.2, z), (x, 26.0, z)], 0.05, M['hay'], seg=5)
        K.lathe([(0.0, 0), (0.12, 0.1), (0.1, 0.6), (0.0, 0.7)], (x, 25.4, z), M['banner'], seg=8, col=None)
    for (x, y, z) in ((60.2, 2.6, -46), (67.8, 8.2, -54), (60.2, 14.6, -46), (64, 26, -46)):
        lantern((x, y, z), M['iron'], M['glowwarm'], 0.8)
        light('bt_%d' % y, (x, y + 0.5, z), 0xffb060, 1.2, 12)
    K.marker('cp_tower', (60.3, 0, -50))
    K.marker('cp_belfry', (60.5, 24, -46.2))


# ---------------------------------------------------------------- around: hills, more graves outside, the moonlit backdrop
def build_backdrop(M, rnd):
    for k in range(30):
        a = k / 30 * TAU
        r = rnd.uniform(110, 150)
        x, z = math.cos(a) * r, -30 + math.sin(a) * r
        dead_tree((x, 0, z), rnd.uniform(1.5, 2.6), M, seed=100 + k)
    for k in range(10):
        a = rnd.uniform(0, TAU)
        r = rnd.uniform(100, 140)
        boulder((math.cos(a) * r, -6, -30 + math.sin(a) * r), (rnd.uniform(20, 40), rnd.uniform(8, 20), rnd.uniform(20, 40)), M['grass'], seed=500 + k)
    # the path between the mausoleum and the greenhouse, with lanterns, graves and a ghostly fence
    sl((-30, 0, -82), (20, 0.04, -78), M['path'], b=0, col=None)
    for x in range(-24, 18, 8):
        K.lathe([(0.2, 0), (0.12, 0.3), (0.07, 0.5), (0.06, 2.6), (0, 2.7)], (x, 0, -83), M['iron'], seg=6, col=None)
        lantern((x, 1.9, -82.6), M['iron'], M['glowgreen'], 0.7)
        light('back%d' % x, (x, 2.3, -82.5), 0x9affb0, 0.9, 10)
    iron_fence((-44, -100), (56, -100), M, h=3.0)
    iron_fence((-90, -24), (-34, -24), M, h=3.0)
    iron_fence((34, -24), (90, -24), M, h=3.0)


# ================================================================ main
if __name__ == '__main__':
    import time
    t0 = time.time()
    M = build()
    print('built in', round(time.time() - t0, 1), 's;', len(K._statics), 'static objects')
    tris = 0
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.get('col'):
            tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
    print('triangles (before AO dicing):', tris)
    K.finish('graveyard', ao=not os.environ.get('FAST'), ao_distance=3.5, ao_edge=7.0)
    print('finished in', round(time.time() - t0, 1), 's')
    if 'render' in sys.argv:
        shots = [((0, 6, 56), (0, 3, 20)), ((-50, 8, 26), (-50, 0, 0)), ((0, 3, -33), (0, 5, -70)), ((4, -6, -66), (12, -7, -80)),
                 ((-28, 3, -88), (-34, 1, -97)), ((22, 4, -78), (40, 2, -55)), ((61, 27, -46), (64, 27, -52))]
        sel = [int(a) for a in os.environ.get('SHOTS', '').split(',') if a != '']
        if sel:
            shots = [shots[i] for i in sel]
        A.preview_lights()
        K.render('graveyard', shots, res=(960, 540), samples=int(os.environ.get('SAMPLES', '20')), sun=(30, 140), sky=(0.06, 0.03, 0.1), strength=1.2, world=0.5)

"""Snow Globe — memory: the Christmas market in Cologne, inside a giant snow globe (players are tiny).

Run:  /tmp/claude-0/s/311929795216/scratchpad/bl/bin/python duo/tools/blender/snowglobe.py [render]
Shares the helpers of academy.py (fast primitives, plates, levers, buttons, lanterns …).

The globe: centre (0, -20, -60), radius 95 -> the snowy floor (y 0) is a disc of radius ~93.
  A  start plaza (z 26..10)            gift-box Sokoban -> the ribbon gate
  B  market square (z 8..-28)          Christmas tree, carousel (photo 2 on the canopy), nutcrackers
  C  Glühwein stall (z -28..-44)       steam from giant mugs lifts you to the counter, then the roof
     gingerbread hearts (z -49..-61)   swinging platforms to the viewing deck
  D  ice rink (z -76..-104)            ice floes over cold water; hidden floes to photo 3
  E  craftsman's hut (z -106..-128)    escape room: price tags + wish list = code; timed shutter; train key
  F  the toy train (viaduct y 8)       key into the locomotive -> ride the ring to the pyramid terrace
  G  pyramid terrace (x 64..86)        the globe is shaken: snowstorm, rolling snowballs, QTE, the reel
"""
import sys, os, math, random  # noqa: E401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402
import kit as K  # noqa: E402
import academy as A  # noqa: E402
from academy import bx, sl, vext, lancet, make_dyn, tpl, drop, xform, light, candle, lantern, fit_uv  # noqa: E402

TAU = math.tau
GC = (0.0, -20.0, -60.0)
GR = 95.0
RING_R, RING_Y = 74.0, 8.0
GIFT_CELL = 2.5


def gxz(i, j):
    return (-10 + GIFT_CELL * i + 1.25, 22 - GIFT_CELL * j - 1.25)


GIFT_BLOCKS = [(1, 3), (4, 4), (5, 2)]


def ring_pt(a, r=RING_R, y=RING_Y):
    """Point on the train ring; a = 0 at the north station (z = -134), increasing anticlockwise seen from above
    (towards +x first)."""
    return (math.sin(a) * r, y, -60 - math.cos(a) * r)


# ---------------------------------------------------------------- props
def fairy_lights(points, M, n_per=10, sag=0.6, bulbs=('bulbw', 'bulbg')):
    """A sagging string of lights between points."""
    for (p0, p1) in zip(points, points[1:]):
        mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 - sag, (p0[2] + p1[2]) / 2)
        K.tube([p0, mid, p1], 0.025, M['iron'], seg=4)
        for k in range(1, n_per):
            t = k / n_per
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * mid[0] + t * t * p1[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * (mid[1] - sag) + t * t * p1[1]
            z = (1 - t) ** 2 * p0[2] + 2 * (1 - t) * t * mid[2] + t * t * p1[2]
            K.lathe([(0.0, 0), (0.07, 0.04), (0.06, 0.14), (0, 0.18)], (x, y - 0.2, z), M[bulbs[k % len(bulbs)]], seg=5, col=None)


def hut(x0, x1, z0, z1, M, rnd, front='+z', h=10.0, roofc='roofr', sign=None, counter=True, lights=True, solid=True):
    """A market hut: log walls, a pitched roof with a snow cap, an open counter at the front, fairy lights."""
    w, d = x1 - x0, z0 - z1
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    if solid:
        K.col_box((x0, 0, z1), (x1, h + 6, z0))
    sl((x0, 0, z1), (x1, 0.6, z0), M['wood'], b=0.05, col=None)
    for (a0, a1, b0, b1) in ((x0, x0 + 0.8, z1, z0), (x1 - 0.8, x1, z1, z0)):
        sl((a0, 0.6, b0), (a1, h, b1), M['logs'], b=0.08, col=None)
    if front == '+z':
        sl((x0, 0.6, z1), (x1, h, z1 + 0.8), M['logs'], b=0.08, col=None)
        if counter:
            sl((x0 + 0.6, 0.6, z0 - 1.6), (x1 - 0.6, 4.4, z0), M['wood'], b=0.1, col=None)
            sl((x0 + 0.4, 4.4, z0 - 1.8), (x1 - 0.4, 4.9, z0 + 0.4), M['oak'], b=0.08, col=None)
            sl((x0, h - 3.0, z0 - 0.8), (x1, h, z0), M['logs'], b=0.08, col=None)
            sl((x0 + 1, 0.6, z1 + 0.8), (x1 - 1, h - 3, z1 + 1.2), M['shelfback'], b=0, col=None)
            for k in range(3):
                bx((w - 2.4, 0.2, 1.6), (cx, 5.6 + k * 1.3, z1 + 1.8), M['oak'])
                for q in range(int((w - 3) / 1.3)):
                    xq = x0 + 1.8 + q * 1.3
                    m = M[rnd.choice(('ornr', 'orng', 'ornb', 'gold'))]
                    K.sphere(0.42, (xq, 6.1 + k * 1.3, z1 + 1.8), m, seg=10)
        else:
            sl((x0, 0.6, z0 - 0.8), (x1, h, z0), M['logs'], b=0.08, col=None)
    # roof
    ov = 1.6
    A.vext([(x0 - ov, h), (x1 + ov, h), (cx, h + w * 0.42)], 'z', cz, d + ov * 2, M[roofc])
    A.vext([(x0 - ov - 0.1, h + 0.15), (x1 + ov + 0.1, h + 0.15), (cx, h + w * 0.42 + 0.5)], 'z', cz, d + ov * 2 + 0.2, M['snow']) if False else None
    # snow cap: two slanted thick slabs following the roof
    L = math.hypot(w / 2 + ov, w * 0.42)
    ang = math.atan2(w * 0.42, w / 2 + ov)
    for s in (-1, 1):
        cap = bx((L + 0.4, 0.7, d + ov * 2 + 0.3), (0, 0, 0), M['snow'], b=0.3, seg=2)
        xform(cap, (0, 0, 0), rot=(0, s * ang, 0), move=(cx - s * (w / 2 + ov) / 2, h + w * 0.21 + 0.45, cz))
    for k in range(int(w / 1.2)):
        x = x0 - ov + 0.6 + k * 1.2
        hh = 0.5 + ((k * 7) % 5) * 0.25
        K.cyl(0.12, hh, (x, h - hh, z0 + ov), M['ice'], seg=5, r2=0.01, col=None, bevel=0) if front == '+z' else None
    if lights:
        fairy_lights([(x0 - ov, h - 0.2, z0 + ov), (cx, h - 0.2, z0 + ov), (x1 + ov, h - 0.2, z0 + ov)] if front == '+z' else [(x0 - ov, h - 0.2, z1 - ov), (x1 + ov, h - 0.2, z1 - ov)], M, n_per=12, sag=0.4)
    if sign:
        bx((w * 0.7, 1.8, 0.3), (cx, h + 1.4, z0 + 0.3), M['oak'], b=0.06, seg=2)
        K.text(sign, (cx, h + 1.4, z0 + 0.5), 1.0, M['gold'], depth=0.08)


def tree(pos, h, M, star=True, ornaments=60, seed=0, lights=True):
    r = random.Random(seed)
    x, y, z = pos
    K.cyl(h * 0.05, h * 0.25, (x, y, z), M['bark'], seg=8, col=None)
    tiers = 6
    for k in range(tiers):
        t = k / tiers
        rr = h * 0.32 * (1 - t * 0.85)
        K.cyl(rr, h * 0.26, (x, y + h * 0.15 + t * h * 0.72, z), M['fir'], seg=12, r2=rr * 0.25, col=None, bevel=0)
        K.cyl(rr * 1.02, h * 0.06, (x, y + h * 0.15 + t * h * 0.72, z), M['snow'], seg=12, r2=rr * 0.8, col=None, bevel=0)
    for k in range(ornaments):
        t = r.uniform(0.05, 0.85)
        a = r.uniform(0, TAU)
        rr = h * 0.32 * (1 - t * 0.85) * 0.92
        yy = y + h * 0.15 + t * h * 0.72 + r.uniform(0, h * 0.08)
        K.sphere(h * 0.012 + 0.08, (x + math.cos(a) * rr, yy, z + math.sin(a) * rr), M[r.choice(('ornr', 'orng', 'gold', 'ornb', 'bulbw'))], seg=8)
    if lights:
        pts = []
        for k in range(40):
            t = k / 40
            a = t * TAU * 5
            rr = h * 0.33 * (1 - t * 0.85)
            pts.append((x + math.cos(a) * rr, y + h * 0.2 + t * h * 0.7, z + math.sin(a) * rr))
        K.tube(pts, 0.03, M['iron'], seg=4)
        for p in pts[::1]:
            K.sphere(0.12, (p[0], p[1] - 0.12, p[2]), M['bulbw'], seg=6)
    if star:
        st = [(x + math.cos(i / 10 * TAU + math.pi / 2) * (h * 0.06 if i % 2 == 0 else h * 0.025), y + h * 1.0 + math.sin(i / 10 * TAU + math.pi / 2) * (h * 0.06 if i % 2 == 0 else h * 0.025)) for i in range(10)]
        vext(st, 'z', z, h * 0.015, M['starglow'])


def gingerbread_heart(pos, s, M, text=None):
    x, y, z = pos
    pts = []
    for k in range(24):
        t = k / 24 * TAU
        hx = 16 * math.sin(t) ** 3
        hy = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x + hx / 17 * s, y + hy / 17 * s))
    parts = [vext(pts, 'z', z, s * 0.18, M['ginger'])]
    inner = [(x + (px - x) * 0.85, y + (py - y) * 0.85) for (px, py) in pts]
    parts.append(K.tube([(px, py, z + s * 0.1) for (px, py) in inner] + [(inner[0][0], inner[0][1], z + s * 0.1)], s * 0.025, M['icing'], seg=4))
    if text:
        parts.append(K.text(text, (x, y + s * 0.05, z + s * 0.1), s * 0.22, M['icing'], depth=0.02))
    return K.join(parts)


def nutcracker_tpl(M, name, x0):
    y = -200
    p = []
    for d in (-1, 1):
        p.append(K.cyl(0.11, 0.7, (x0 + d * 0.15, y, 0), M['ink'], seg=8, col=None))
        p.append(bx((0.24, 0.12, 0.36), (x0 + d * 0.15, y + 0.06, 0.06), M['ink'], b=0.04, seg=2))
    p.append(K.lathe([(0.3, 0), (0.33, 0.4), (0.3, 0.75), (0, 0.78)], (x0, y + 0.7, 0), M['ornr'], seg=12, col=None))
    p.append(K.torus(0.32, 0.04, (x0, y + 0.82, 0), M['gold'], seg=16, seg2=4))
    for k in range(3):
        p.append(K.sphere(0.04, (x0, y + 0.95 + k * 0.15, 0.31), M['gold'], seg=6))
    for d in (-1, 1):
        p.append(K.tube([(x0 + d * 0.32, y + 1.4, 0), (x0 + d * 0.4, y + 1.05, 0.05), (x0 + d * 0.38, y + 0.85, 0.12)], 0.08, M['ornr'], seg=6))
        p.append(K.sphere(0.12, (x0 + d * 0.33, y + 1.42, 0), M['gold'], seg=8, scale=(1.2, 0.6, 1)))
    p.append(K.lathe([(0.0, 0), (0.24, 0.0), (0.26, 0.3), (0.24, 0.5), (0, 0.52)], (x0, y + 1.48, 0), M['skin'], seg=12, col=None))
    p.append(K.lathe([(0.27, 0), (0.29, 0.5), (0.25, 0.62), (0, 0.65)], (x0, y + 1.9, 0), M['ink'], seg=12, col=None))
    p.append(K.torus(0.28, 0.03, (x0, y + 1.95, 0), M['gold'], seg=14, seg2=4))
    for d in (-1, 1):
        p.append(K.sphere(0.05, (x0 + d * 0.09, y + 1.8, 0.23), M['white'], seg=6))
        p.append(K.sphere(0.025, (x0 + d * 0.09, y + 1.8, 0.27), M['ink'], seg=5))
    p.append(bx((0.36, 0.14, 0.08), (x0, y + 1.6, 0.24), M['white'], b=0.02))
    p.append(bx((0.28, 0.06, 0.06), (x0, y + 1.57, 0.27), M['ink'], b=0.0))
    p.append(K.cyl(0.035, 0.12, (x0, y + 1.72, 0.25), M['skin'], seg=6, axis='z', col=None))
    p.append(K.tube([(x0 + 0.4, y + 0.85, 0.12), (x0 + 0.42, y + 1.9, 0.2)], 0.03, M['gold'], seg=4))
    o = K.join(p)
    make_dyn(o, name, origin='bottom')


def gingerman_tpl(M, name, x0):
    y = -200
    pts = []
    s = 0.9
    body = [(-0.2, 0), (-0.12, 0.45), (-0.45, 0.62), (-0.45, 0.78), (-0.16, 0.82), (-0.22, 1.05), (-0.18, 1.28), (0, 1.36), (0.18, 1.28), (0.22, 1.05), (0.16, 0.82), (0.45, 0.78), (0.45, 0.62), (0.12, 0.45), (0.2, 0), (0.05, 0), (0, 0.32), (-0.05, 0)]
    pts = [(x0 + px * s * 1.4, y + py * s * 1.2) for (px, py) in body]
    p = [vext(pts, 'z', 0, 0.22, M['ginger'])]
    p.append(K.tube([(x0 + px * s * 1.4 * 0.86, y + 0.05 + py * s * 1.2 * 0.95, 0.12) for (px, py) in body[:15]], 0.025, M['icing'], seg=4))
    for d in (-1, 1):
        p.append(K.sphere(0.06, (x0 + d * 0.1, y + 1.3, 0.12), M['white'], seg=6))
        p.append(K.sphere(0.03, (x0 + d * 0.1, y + 1.3, 0.16), M['ink'], seg=5))
    for k in range(3):
        p.append(K.sphere(0.06, (x0, y + 0.95 - k * 0.15, 0.12), M[('ornr', 'orng', 'ornb')[k]], seg=6))
    p.append(K.tube([(x0 - 0.1, y + 1.17, 0.12), (x0, y + 1.12, 0.13), (x0 + 0.1, y + 1.17, 0.12)], 0.02, M['icing'], seg=4))
    o = K.join(p)
    make_dyn(o, name, origin='bottom')


def snowball(name, M):
    bpy.ops.object.select_all(action='DESELECT') if False else None
    p = [K.sphere(1.3, (0, -190, 0), M['snow'], seg=16)]
    r = random.Random(4)
    for k in range(6):
        a, b = r.uniform(0, TAU), r.uniform(-1, 1)
        p.append(K.sphere(0.4, (math.cos(a) * 1.2 * math.sqrt(1 - b * b), -190 + b * 1.2, math.sin(a) * 1.2 * math.sqrt(1 - b * b)), M['snow'], seg=8))
    o = K.join(p)
    make_dyn(o, name, origin=(0, -190, 0))


# ================================================================ build
def build():
    K.reset()
    rnd = random.Random(31)
    M = {}
    M['snow'] = K.mat('snow', 0xeef4ff, tex='snow', tile=3.0, rough=0.7)
    M['snowfield'] = K.mat('snowfield', 0xe4ecfa, tex='snow', tile=6.0, rough=0.75)
    M['ice'] = K.mat('ice', 0xbfe0ff, tex='ice', tile=3.0, rough=0.08, clearcoat=0.6)
    M['lakeice'] = K.mat('lakeice', 0x9fc8ea, tex='ice', tile=6.0, rough=0.05, clearcoat=0.8)
    M['water'] = K.mat('water', 0x0e2a40, tex='water', tile=6.0, rough=0.05, normal=0.4)
    M['wood'] = K.mat('wood', 0x6a4428, tex='wood_planks', tile=2.4, rough=0.7)
    M['logs'] = K.mat('logs', 0x7a5030, tex='wood_planks', tile=1.4, rough=0.75)
    M['oak'] = K.mat('oak', 0x8a5a34, tex='wood_grain', tile=1.6, rough=0.55, clearcoat=0.2)
    M['shelfback'] = K.mat('shelfback', 0x4a2e1c, tex='wood_planks', tile=2.0, rough=0.8)
    M['roofr'] = K.mat('roofr', 0x7a2420, tex='roof', tile=2.4, rough=0.8)
    M['roofg'] = K.mat('roofg', 0x24503a, tex='roof', tile=2.4, rough=0.8)
    M['bark'] = K.mat('bark', 0x3e2c20, tex='bark', tile=1.5, rough=0.95)
    M['fir'] = K.mat('fir', 0x1f4a2c, tex='leaves', tile=2.0, rough=0.9)
    M['iron'] = K.mat('iron', 0x2a2a30, tex='metal', tile=1.0, rough=0.45, metal=0.85)
    M['brass'] = K.mat('brass', 0xc9a04a, tex='metal', tile=0.8, rough=0.3, metal=1.0)
    M['gold'] = K.mat('gold', 0xe0b040, rough=0.25, metal=1.0)
    M['ornr'] = K.mat('ornr', 0xb01828, rough=0.2, metal=0.4, clearcoat=0.8)
    M['orng'] = K.mat('orng', 0x1a7a3a, rough=0.2, metal=0.4, clearcoat=0.8)
    M['ornb'] = K.mat('ornb', 0x2a4ab0, rough=0.2, metal=0.4, clearcoat=0.8)
    M['bulbw'] = K.mat('bulbw', 0xfff0c0, emit=0xffd080, emit_strength=6.0)
    M['bulbg'] = K.mat('bulbg', 0xffe0a0, emit=0xffb040, emit_strength=5.0)
    M['starglow'] = K.mat('starglow', 0xfff0a0, emit=0xffd040, emit_strength=6.0)
    M['glowwarm'] = K.mat('glowwarm', 0xffcf80, emit=0xffaa50, emit_strength=4.0)
    M['flame'] = K.mat('flame', 0xffc56a, emit=0xffb04a, emit_strength=8.0)
    M['wax'] = K.mat('wax', 0xf0e2c8, rough=0.55)
    M['ginger'] = K.mat('ginger', 0x9a5a2a, tex='bread_crust', tile=0.8, rough=0.75)
    M['icing'] = K.mat('icing', 0xfaf6f0, rough=0.4)
    M['mug'] = K.mat('mug', 0xb02a2a, tex='plastic', tile=1.0, rough=0.25, clearcoat=0.6)
    M['wine'] = K.mat('wine', 0x5a0a18, emit=0x300408, emit_strength=0.8, rough=0.05)
    M['glass'] = K.mat('globeglass', 0xcfe4ff, rough=0.02, alpha=0.07)
    M['white'] = K.mat('eyewhite', 0xf4f0e8, rough=0.3)
    M['ink'] = K.mat('ink', 0x141420, rough=0.5)
    M['skin'] = K.mat('skin', 0xf0c8a0, rough=0.6)
    M['fabric'] = K.mat('fabricr', 0xa02030, tex='fabric', tile=0.8, rough=0.85, normal=0)
    M['paper'] = K.mat('paper', 0xefe4c8, tex='paper', tile=0.6, rough=0.8)
    M['stone'] = K.mat('stone', 0x8a8478, tex='stone', tile=3.0, rough=0.85)
    M['cobble'] = K.mat('cobble', 0x77706a, tex='cobble', tile=3.0, rough=0.9)
    M['dark'] = K.mat('darkcloth', 0x16141c, rough=0.9)
    M['magic'] = K.mat('magic', 0xfff0b0, emit=0xffe080, emit_strength=3.0, rough=0.2)
    M['trim'] = M['stone']
    M['banner'] = M['fabric']
    M['hintglow'] = K.mat('hintglow', 0xd8f0ff, emit=0x90d8ff, emit_strength=1.4)

    build_globe(M, rnd)
    build_plaza(M, rnd)
    build_square(M, rnd)
    build_stall(M, rnd)
    build_rink(M, rnd)
    build_hut(M, rnd)
    build_train(M, rnd)
    build_terrace(M, rnd)
    nutcracker_tpl(M, 'EN_nut', 0)
    gingerman_tpl(M, 'EN_ginger', 3)
    snowball('SNOWBALL', M)
    A.build_reel(M)
    return M


# ---------------------------------------------------------------- the globe: floor, glass, base, boundary
def build_globe(M, rnd):
    floor_r = math.sqrt(GR * GR - GC[1] * GC[1])
    # snowy floor: a disc with gentle drifts
    verts, faces = [(GC[0], 0.0, GC[2])], []
    rings, seg = 10, 64
    for j in range(1, rings + 1):
        rr = floor_r * j / rings
        for i in range(seg):
            a = TAU * i / seg
            drift = 0.0  # flat: the plaza sits near the rim, and visible drifts without colliders swallowed the players' legs
            verts.append((GC[0] + math.cos(a) * rr, drift - 0.02, GC[2] + math.sin(a) * rr))
    for i in range(seg):
        faces.append([0, 1 + (i + 1) % seg, 1 + i])
    for j in range(rings - 1):
        for i in range(seg):
            a, b = 1 + j * seg + i, 1 + j * seg + (i + 1) % seg
            c, d = 1 + (j + 1) * seg + (i + 1) % seg, 1 + (j + 1) * seg + i
            faces.append([a, b, c, d])
    K.poly_mesh(verts, faces, M['snowfield'])
    K.col_box((-100, -2, -160), (100, 0, 40))
    # glass dome (inside visible): a UV sphere
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=GR)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -GC[1] - 1.0 + -0.0 and v.co.z < 20 - 0.0 and v.co.z < 19.0 and v.co.z < 19.9 and v.co.z < 20.0 - 0.5 and v.co.z < 19.4 and False], context='VERTS')
    bm.transform(Matrix.Translation(K.B(GC)))
    for f in bm.faces:
        f.smooth = True
    A._new_obj(bm, 'globeglass', M['glass'], None, None)
    # a few bright streaks on the glass (reflections)
    for (a, b, L_) in ((0.6, 0.9, 0.5), (0.9, 0.75, 0.35), (-0.7, 0.85, 0.3)):
        pts = []
        for k in range(12):
            t = a + (k / 11 - 0.5) * L_
            pts.append((GC[0] + math.sin(t) * (GR - 0.4) * math.cos(0.35), GC[1] + (GR - 0.4) * math.sin(b - (k / 11) * 0.1), GC[2] - math.cos(t) * (GR - 0.4) * math.cos(0.35)))
        K.tube(pts, 0.25, M['hintglow'], seg=5)
    # invisible boundary: boxes on a ring of radius 88
    n = 56
    for i in range(n):
        a0, a1 = TAU * i / n, TAU * (i + 1) / n
        x0_, z0_ = GC[0] + math.cos(a0) * 88, GC[2] + math.sin(a0) * 88
        x1_, z1_ = GC[0] + math.cos(a1) * 88, GC[2] + math.sin(a1) * 88
        K.col_box((min(x0_, x1_) - 1.5, 0, min(z0_, z1_) - 1.5), (max(x0_, x1_) + 1.5, 60, max(z0_, z1_) + 1.5), cam=0)
    # snow drifts and little fir trees along the glass
    for k in range(40):
        a = rnd.uniform(0, TAU)
        rr = rnd.uniform(78, 86)
        x, z = GC[0] + math.cos(a) * rr, GC[2] + math.sin(a) * rr
        if k % 3 == 0:
            tree((x, 0, z), rnd.uniform(6, 11), M, star=False, ornaments=0, seed=k, lights=False)
        else:
            A.boulder((x, -0.6, z), (rnd.uniform(3, 6), rnd.uniform(1, 2.2), rnd.uniform(3, 6)), M['snow'], seed=40 + k)
    # the giant room outside: a table top, a candle, a mug (silhouettes behind the glass)
    sl((-400, -22, -400), (400, -21, 300), M['oak'], b=0, col=None)
    K.lathe([(GR * 0.95, 0), (GR * 1.0, 6), (GR * 0.98, 18), (GR * 0.9, 20), (0, 20)], (GC[0], -40, GC[2]), M['wood'], seg=48, col=None)
    K.cyl(14, 70, (-170, -21, -260), M['wax'], seg=16, col=None)
    K.lathe([(0, 0), (3, 3), (2, 9), (0, 14)], (-170, 49, -260), M['flame'], seg=8, col=None)
    K.lathe([(26, 0), (28, 50), (30, 56), (0, 56)], (210, -21, -230), M['mug'], seg=24, col=None)


# ---------------------------------------------------------------- A: the start plaza (Sokoban gift boxes)
def gift_box(name, pos, s, M, colours=('ornr', 'gold')):
    x, y, z = pos
    p = [bx((s, s * 0.9, s), (x, y + s * 0.45, z), M[colours[0]], b=0.08, seg=2)]
    p.append(bx((s + 0.06, s * 0.92, s * 0.18), (x, y + s * 0.46, z), M[colours[1]], b=0.02))
    p.append(bx((s * 0.18, s * 0.92, s + 0.06), (x, y + s * 0.46, z), M[colours[1]], b=0.02))
    for d in (-1, 1):
        loop = xform(K.torus(s * 0.18, s * 0.05, (0, 0, 0), M[colours[1]], seg=12, seg2=5, axis='z'), (0, 0, 0), rot=(0, d * 0.6, 0), move=(x + d * s * 0.16, y + s * 0.98, z))
        p.append(loop)
    o = K.join(p)
    if name:
        make_dyn(o, name)
    return o


def build_plaza(M, rnd):
    sl((-18, 0, 8), (18, 0.04, 28), M['cobble'], b=0, col=None)
    for (i, j) in GIFT_BLOCKS:
        x, z = gxz(i, j)
        K.lathe([(0.55, 0), (0.6, 0.3), (0.5, 0.4), (0, 0.4)], (x, 0, z), M['ornb'], seg=12, col=None)
        K.sphere(1.05, (x, 1.45, z), M[rnd.choice(('ornr', 'orng', 'gold'))], seg=16)
        K.lathe([(0.25, 0), (0.25, 0.4), (0, 0.45)], (x, 2.4, z), M['gold'], seg=10, col=None)
        K.torus(0.14, 0.04, (x, 2.9, z), M['gold'], seg=10, seg2=4, axis='z')
        K.col_box((x - 1.2, 0, z - 1.2), (x + 1.2, 2.6, z + 1.2))
    gift_box('GIFT_A', (gxz(1, 1)[0], 0, gxz(1, 1)[1]), 2.1, M, ('ornr', 'gold'))
    gift_box('GIFT_B', (gxz(6, 1)[0], 0, gxz(6, 1)[1]), 2.1, M, ('orng', 'ornr'))
    for nm, (i, j) in (('GA', (6, 4)), ('GB', (2, 4))):
        x, z = gxz(i, j)
        A.plate(M, nm, (x, 0, z), 1.0)
        st = [(x + math.cos(k / 10 * TAU + math.pi / 2) * (1.3 if k % 2 == 0 else 0.55), z - math.sin(k / 10 * TAU + math.pi / 2) * (1.3 if k % 2 == 0 else 0.55)) for k in range(10)]
        K.extrude(st, 0.0, 0.05, M['gold'], bevel=0, col=None)
    # snowflake hint arrows (hidden)
    arrows = [(gxz(1, 1), math.pi / 2), (gxz(2, 2), 0.0), (gxz(4, 2), math.pi / 2), (gxz(5, 3), 0.0), (gxz(6, 3), math.pi / 2), (gxz(4, 1), math.pi), (gxz(2, 2) if False else gxz(2, 3), math.pi / 2)]
    for k, (c, yaw) in enumerate(arrows):
        a = K.extrude([(-0.6, -0.12), (0.2, -0.12), (0.2, -0.35), (0.65, 0), (0.2, 0.35), (0.2, 0.12), (-0.6, 0.12)], 0, 0.02, M['hintglow'], bevel=0, col=None)
        a.rotation_euler = (0, 0, yaw)
        a.location = K.B((c[0], 0.06, c[1]))
        A.f_apply(a)
        make_dyn(a, 'FLAKE_%d' % k)
    # the market gate: wooden arch with a sign, a ribbon barrier (dyn)
    for s in (-1, 1):
        sl((s * 7 - 0.7, 0, 7.3), (s * 7 + 0.7, 9, 8.7), M['logs'], b=0.08)
        K.lathe([(0.9, 0), (0.6, 0.6), (0.7, 1.0), (0, 1.6)], (s * 7, 9, 8), M['snow'], seg=10, col=None)
        tree((s * 9.5, 0, 9.5), 7, M, star=False, ornaments=12, seed=7 + s)
    bx((15.4, 1.8, 0.6), (0, 8.2, 8), M['oak'], b=0.08, seg=2)
    K.text('WINTER MARKET', (0, 8.2, 8.35), 1.0, M['gold'], depth=0.08)
    fairy_lights([(-7, 9.2, 8.3), (0, 9.4, 8.3), (7, 9.2, 8.3)], M, n_per=14, sag=0.5)
    rib = [bx((12.6, 0.5, 0.15), (0, 1.4, 8), M['fabric'], b=0.02), bx((12.6, 0.5, 0.15), (0, 2.6, 8), M['fabric'], b=0.02)]
    rib.append(xform(K.torus(0.6, 0.15, (0, 0, 0), M['fabric'], seg=16, seg2=6, axis='z'), (0, 0, 0), rot=(0, 0.5, 0), move=(-0.6, 2.0, 8.1)))
    rib.append(xform(K.torus(0.6, 0.15, (0, 0, 0), M['fabric'], seg=16, seg2=6, axis='z'), (0, 0, 0), rot=(0, -0.5, 0), move=(0.6, 2.0, 8.1)))
    make_dyn(K.join(rib), 'RIBBON')
    for s_ in (-1, 1):
        K.col_box((min(s_ * 7.7, s_ * 56), 0, 7.4), (max(s_ * 7.7, s_ * 56), 6, 8.6), cam=0)
        for k in range(12):
            x = s_ * (10.5 + k * 3.8)
            tree((x, 0, 8.0 + (k % 2) * 0.6), 4.2 + (k % 3) * 0.8, M, star=False, ornaments=3, seed=50 + k, lights=False)
            A.boulder((x + s_ * 1.8, -0.3, 8.3), (1.6, 0.9, 1.2), M['snow'], seed=70 + k)
    # side hedges of stalls (backs) to close the plaza
    for s in (-1, 1):
        hut(s * 18 - 6 if s > 0 else -24, s * 18 + 6 if s > 0 else -12, 24, 12, M, rnd, front='+z', h=7, counter=False, roofc='roofg' if s > 0 else 'roofr', lights=True)
    # photo 1: a giant gift tower
    gift_box(None, (-10.6, 0, 22.8), 2.6, M, ('ornb', 'gold'))
    gift_box(None, (-10.6, 2.35, 22.8), 1.9, M, ('ornr', 'icing'))
    K.col_box((-11.9, 0, 21.5), (-9.3, 2.35, 24.1))
    K.col_box((-11.55, 2.35, 21.85), (-9.65, 4.1, 23.75))
    K.marker('photo1', (-10.6, 5.0, 22.8))
    K.marker('spawn_nico', (-1.0, 0, 24.5), yaw=math.pi)
    K.marker('spawn_eileen', (1.0, 0, 24.5), yaw=math.pi)
    for (x, z) in ((-16, 12), (16, 12), (-16, 26), (16, 26)):
        K.lathe([(0.2, 0), (0.12, 0.3), (0.07, 0.5), (0.06, 3.4), (0, 3.45)], (x, 0, z), M['iron'], seg=6, col=None)
        lantern((x, 2.6, z + 0.4), M['iron'], M['glowwarm'], 0.9)
        light('pl_%d_%d' % (x, z), (x, 3, z + 0.4), 0xffc070, 1.1, 12)


# ---------------------------------------------------------------- B: the market square
def build_square(M, rnd):
    sl((-40, 0, -28), (40, 0.04, 8), M['cobble'], b=0, col=None)
    tree((0, 0, -10), 30, M, ornaments=120, seed=3)
    K.col_cyl((0, 0, -10), 2.5, 12)
    K.col_cyl((0, 0, -10), 7.0, 4.2, cam=0)
    for k in range(10):
        a = k / 10 * TAU
        gift_box(None, (math.cos(a) * 6.2, 0, -10 + math.sin(a) * 6.2), 1.2 + (k % 3) * 0.3, M, (('ornr', 'gold'), ('orng', 'icing'), ('ornb', 'gold'))[k % 3])
    light('tree1', (0, 6, -5), 0xffd090, 1.5, 18)
    light('tree2', (0, 12, -14), 0xffd090, 1.2, 18)
    # stalls around the square (fronts facing the tree)
    hut(-38, -22, -2, -16, M, rnd, front='+z', h=9, sign='ROASTED ALMONDS', roofc='roofr')
    hut(22, 38, -14, -26, M, rnd, front='+z', h=9, sign='BAKED APPLES', roofc='roofg')
    hut(-38, -24, -18, -30, M, rnd, front='+z', h=8, sign='SWEETS', roofc='roofg')
    for (x, z) in ((-30, 0.5), (30, -11.5), (-31, -15.5)):
        light('stall_%d_%d' % (x, z), (x, 5.5, z), 0xffc070, 1.3, 14)
    # almond paper cones and apples on the counters
    for k in range(6):
        K.lathe([(0.0, 0), (0.35, 0.9), (0.4, 1.0), (0, 0.95)], (-35 + k * 2.4, 4.9, -2.9), M['paper'], seg=8, col=None)
    for k in range(6):
        K.sphere(0.5, (25 + k * 2.2, 5.4, -14.9), M['ornr'], seg=10, scale=(1, 0.9, 1))
        K.cyl(0.05, 0.4, (25 + k * 2.2, 5.85, -14.9), M['bark'], seg=4, col=None, bevel=0)
    # the carousel: a spinning platform (dyn), its canopy (dyn, same spin) with a flat ring on top
    cx, cz = 22, 6
    K.cyl(7.4, 0.4, (cx, 0, cz), M['oak'], seg=32, col=None)
    plat = [K.cyl(7.0, 0.8, (cx, 0.4, cz), M['wood'], seg=32, col=None), K.torus(7.0, 0.12, (cx, 1.2, cz), M['gold'], seg=40, seg2=4)]
    for k in range(6):
        a = k / 6 * TAU
        hx, hz = cx + math.cos(a) * 5, cz + math.sin(a) * 5
        plat.append(K.cyl(0.08, 3.6, (hx, 1.2, hz), M['gold'], seg=6, col=None))
        horse = [K.sphere(0.6, (0, 0, 0), M['icing'] if k % 2 else M['ornb'], seg=10, scale=(0.6, 0.6, 1.2))]
        horse.append(K.sphere(0.32, (0, 0.55, 0.65), M['icing'] if k % 2 else M['ornb'], seg=8, scale=(0.7, 1, 1.1)))
        horse.append(K.tube([(0, 0.85, 0.5), (0, 0.4, 0.2)], 0.08, M['ornr'], seg=4))
        for (lx, lz) in ((-0.2, 0.5), (0.2, 0.5), (-0.2, -0.5), (0.2, -0.5)):
            horse.append(K.tube([(lx, -0.2, lz), (lx, -0.75, lz + 0.15)], 0.07, M['icing'] if k % 2 else M['ornb'], seg=4))
        h_ = K.join(horse)
        h_.data.transform(Matrix.Rotation(-a + math.pi, 4, 'Z'))
        h_.data.transform(Matrix.Translation(K.B((hx, 2.4, hz))))
        plat.append(h_)
    make_dyn(K.join(plat), 'CAROUSEL', origin=(cx, 0.8, cz))
    can = [K.cyl(8.2, 0.4, (cx, 4.8, cz), M['roofr'], seg=32, col=None), K.cyl(8.0, 3.2, (cx, 5.2, cz), M['fabric'], seg=16, r2=0.6, col=None)]
    for k in range(16):
        a = k / 16 * TAU
        can.append(K.lathe([(0.0, 0), (0.14, 0.04), (0.12, 0.18), (0, 0.22)], (cx + math.cos(a) * 8.1, 4.6, cz + math.sin(a) * 8.1), M['bulbw'], seg=5, col=None))
    can.append(K.lathe([(0.6, 0), (0.3, 0.8), (0.5, 1.2), (0, 1.8)], (cx, 8.4, cz), M['gold'], seg=10, col=None))
    make_dyn(K.join(can), 'CANOPY', origin=(cx, 5.0, cz))
    K.cyl(0.5, 4.0, (cx, 0.8, cz), M['gold'], seg=12, col=None)
    K.marker('photo2', (cx + 5.5, 6.1, cz))
    K.marker('carousel', (cx, 0, cz))
    light('carousel', (cx, 4, cz), 0xffd090, 1.3, 14)
    # fairy-light garlands across the square
    for (p0, p1) in (((-22, 9, -2), (0, 12, -10)), ((22, 9, -14), (0, 12, -10)), ((-24, 8, -18), (0, 12, -10)), ((14, 6, 6), (0, 12, -10))):
        fairy_lights([p0, p1], M, n_per=16, sag=1.2)
    for (x, z) in ((-12, 4), (12, -20), (-14, -24), (14, 2)):
        K.lathe([(0.2, 0), (0.12, 0.3), (0.07, 0.5), (0.06, 3.4), (0, 3.45)], (x, 0, z), M['iron'], seg=6, col=None)
        lantern((x, 2.6, z + 0.4), M['iron'], M['glowwarm'], 0.9)
        light('sq_%d_%d' % (x, z), (x, 3, z + 0.4), 0xffc070, 1.0, 12)
    # benches and snowmen
    for (x, z, s) in ((-10, -4, 1.0), (12, -2, 1.2)):
        K.sphere(1.3 * s, (x, 1.1 * s, z), M['snow'], seg=14)
        K.sphere(0.9 * s, (x, 2.8 * s, z), M['snow'], seg=12)
        K.sphere(0.6 * s, (x, 4.0 * s, z), M['snow'], seg=10)
        K.cyl(0.08 * s, 0.5 * s, (x, 4.05 * s, z + 0.55 * s), M['orng'] if False else M['ornr'], seg=6, r2=0.0, axis='z', col=None)
        K.lathe([(0.55 * s, 0), (0.55 * s, 0.08 * s), (0.38 * s, 0.1 * s), (0.36 * s, 0.6 * s), (0, 0.62 * s)], (x, 4.45 * s, z), M['ink'], seg=12, col=None)
        K.torus(0.65 * s, 0.12 * s, (x, 3.3 * s, z), M['fabric'], seg=16, seg2=5)
        K.col_cyl((x, 0, z), 1.3 * s, 4.5 * s)
    K.marker('cp_square', (0, 0, 4))


# ---------------------------------------------------------------- C: the Glühwein stall (two storeys) + hearts
def mug(pos, r, h, M, name=None):
    x, y, z = pos
    p = [K.lathe([(r * 0.9, 0), (r, 0.1), (r * 1.02, h * 0.95), (r * 1.06, h), (r * 0.94, h), (r * 0.9, h * 0.25), (0, h * 0.2)], (x, y, z), M['mug'], seg=24, col=None)]
    p.append(K.cyl(r * 0.92, 0.05, (x, y + h * 0.88, z), M['wine'], seg=24, col=None))
    p.append(xform(K.torus(r * 0.45, r * 0.1, (0, 0, 0), M['mug'], seg=16, seg2=6, axis='z'), (0, 0, 0), move=(x + r * 1.15, y + h * 0.55, z)))
    p.append(K.text('XMAS', (x, y + h * 0.55, z + r * 1.03), r * 0.3, M['icing'], depth=0.03))
    p.append(xform(K.cyl(r * 0.05, h * 0.5, (0, 0, 0), M['bark'], seg=6, col=None), (0, 0, 0), rot=(0.4, 0, 0), move=(x - r * 0.3, y + h * 0.85, z)))
    K.join(p)
    K.col_cyl((x, y, z), r * 1.02, h * 0.88)


def build_stall(M, rnd):
    X0, X1, Z0, Z1 = -12, 12, -28, -44
    K.col_box((X0, 0, Z1), (X0 + 1, 18, Z0))
    K.col_box((X1 - 1, 0, Z1), (X1, 18, Z0))
    K.col_box((X0, 0, Z1), (X1, 18, Z1 + 1))
    sl((X0, 0.6, Z1), (X0 + 1, 18, Z0), M['logs'], b=0.08, col=None)
    sl((X1 - 1, 0.6, Z1), (X1, 18, Z0), M['logs'], b=0.08, col=None)
    sl((X0, 0.6, Z1), (X1, 18, Z1 + 1), M['logs'], b=0.08, col=None)
    sl((X0, 0, Z1), (X1, 0.6, Z0), M['wood'], b=0.05, col=None)
    # the counter (top y 9) and the upper floor behind it (y 9)
    sl((X0 + 1, 0, Z0 - 3), (X1 - 1, 9, Z0), M['wood'], b=0.1)
    sl((X0 + 0.8, 9, Z0 - 3.2), (X1 - 0.8, 9.4, Z0 + 0.4), M['oak'], b=0.08, col=None)
    K.col_box((X0 + 0.8, 9, Z0 - 3.2), (X1 - 0.8, 9.4, Z0 + 0.4))
    sl((X0 + 1, 8.6, Z1 + 1), (X1 - 1, 9.4, Z0 - 3), M['wood'], b=0.04)
    # roof slab (top 19) with a hole over the second mug (x -2.5..2.5, z -33.5..-38.5)
    for (mn, mx) in (((X0 - 1.5, 18, Z1 - 1.5), (X1 + 1.5, 19, -38.5)), ((X0 - 1.5, 18, -33.5), (X1 + 1.5, 19, Z0 + 1.5)), ((X0 - 1.5, 18, -38.5), (-2.5, 19, -33.5)), ((2.5, 18, -38.5), (X1 + 1.5, 19, -33.5))):
        sl(mn, mx, M['roofr'], b=0.05)
        sl((mn[0], 19, mn[2]), (mx[0], 19.4, mx[2]), M['snow'], b=0.15, col=None)
    # big sign and decorations at the front
    bx((20, 3.2, 0.5), (0, 14.5, Z0 + 0.3), M['oak'], b=0.1, seg=2)
    K.text('MULLED WINE', (0, 14.5, Z0 + 0.6), 1.7, M['gold'], depth=0.1)
    fairy_lights([(X0 - 1.5, 17.6, Z0 + 1.5), (0, 17.6, Z0 + 1.5), (X1 + 1.5, 17.6, Z0 + 1.5)], M, n_per=16, sag=0.6)
    for k, x in enumerate((-8, -4.5, 4.5, 8)):
        gingerbread_heart((x, 11.2, Z0 + 0.5), 1.4, M, text=('LOVE', 'XMAS', 'YOU', 'MINE')[k])
        K.tube([(x - 0.4, 12.4, Z0 + 0.5), (x, 13.2, Z0 + 0.5), (x + 0.4, 12.4, Z0 + 0.5)], 0.04, M['fabric'], seg=4)
    bx((3, 1.4, 0.2), (-6, 10.6, Z0 - 0.2), M['ink'], b=0.02)
    K.text('3,50', (-6, 10.6, Z0 - 0.08), 0.8, M['icing'], depth=0.03)
    for (x, z) in ((-9, -40), (9, -40), (-9, -36)):
        K.lathe([(0.9, 0), (1.05, 1.2), (0.9, 2.4), (0, 2.4)], (x, 9.4, z), M['oak'], seg=14, col=None)
        K.torus(1.0, 0.05, (x, 10.1, z), M['iron'], seg=20, seg2=4)
        K.torus(1.0, 0.05, (x, 11.1, z), M['iron'], seg=20, seg2=4)
        K.col_cyl((x, 9.4, z), 1.05, 2.4)
    # mugs: one on the snow in front (steam to the counter), one on the upper floor (steam through the roof)
    mug((0, 0, -23.5), 1.8, 4.2, M)
    mug((0, 9.4, -36), 1.6, 3.8, M)
    light('mug1', (0, 5, -23.5), 0xff8060, 1.0, 12)
    light('stall_in', (0, 12, -36), 0xffc070, 1.3, 16)
    light('stall_front', (0, 10, -26), 0xffc070, 1.2, 16)
    # the gingerbread hearts (dyn, swinging) on ribbons from a beam; the viewing deck after them
    sl((-14, 27, -62), (14, 28, -46), M['logs'], b=0.08, col=None) if False else None
    for s in (-1, 1):
        K.cyl(0.6, 30, (s * 14, 0, -55), M['logs'], seg=10, col=None)
        K.lathe([(1.2, 0), (0.6, 0.8), (0.9, 1.2), (0, 2.2)], (s * 14, 30, -55), M['snow'], seg=10, col=None)
    K.tube([(-14, 29.6, -55), (14, 29.6, -55)], 0.35, M['logs'], seg=8)
    K.tube([(0, 29.6, -46), (0, 29.6, -61)], 0.3, M['logs'], seg=8)
    for k, z in enumerate((-49, -54.5, -60)):
        h = gingerbread_heart((0, 17.9, z), 1.9, M, text=None)
        top = bx((3.0, 0.35, 2.8), (0, 18.4, z), M['ginger'], b=0.12, seg=2)
        icing = K.tube([(-1.3, 18.6, z - 1.2), (1.3, 18.6, z - 1.2), (1.3, 18.6, z + 1.2), (-1.3, 18.6, z + 1.2), (-1.3, 18.6, z - 1.2)], 0.06, M['icing'], seg=4)
        make_dyn(K.join([h, top, icing]), 'HEART_%d' % k)
        rib = K.tube([(0, 18.6, z), (0, 29.4, z)], 0.07, M['fabric'], seg=4)
        make_dyn(rib, 'RIBBON_%d' % k, origin=(0, 29.6, z))
    sl((-5, 16.6, -68), (5, 17.5, -63.2), M['oak'], b=0.06)
    for x in (-4.6, 4.6):
        K.cyl(0.25, 16.6, (x, 0, -66), M['logs'], seg=8, col=None)
    # the garland zipline from the deck down to the rink (the chapter adds the ride)
    sl((-5.4, 16.6, -68.2), (5.4, 18.6, -67.9), M['oak'], b=0.04, col='box')
    sl((-0.9, 16.6, -68.2), (0.9, 18.6, -67.9), M['oak'], b=0.04, col=None) if False else None
    K.cyl(0.22, 4.0, (0, 17.5, -66.3), M['ornr'], seg=10, col=None)
    K.torus(0.5, 0.12, (0, 21.6, -66.3), M['ornr'], seg=12, seg2=5, axis='x')
    zp = [(0, 19.4, -66.3), (0, 13.5, -71.5), (0, 6.5, -76.5), (0, 2.3, -79.6)]
    K.tube(zp, 0.06, M['iron'], seg=5)
    fairy_lights(zp, M, n_per=8, sag=0.05)
    K.cyl(0.22, 3.0, (0, 0.1, -80.4), M['ornr'], seg=10, col=None)
    K.marker('zip_deck', zp[0])
    K.marker('zip_mid1', zp[1])
    K.marker('zip_mid2', zp[2])
    K.marker('zip_rink', zp[3])
    light('deck', (0, 19, -66), 0xffc070, 1.0, 12)
    # a hedge of snowy firs across the globe: the rink is only reached over the hearts and the deck
    for s_ in (-1, 1):
        for (a_, b_, hh) in ((5.2, 53, 30), (53, 70.6, 30), (70.6, 76.5, 7.3), (76.5, 90, 30)):
            K.col_box((min(s_ * a_, s_ * b_), 0, -68.6), (max(s_ * a_, s_ * b_), hh, -67.4), cam=0)
        for k in range(22):
            x = s_ * (6.0 + k * 3.8)
            tree((x, 0, -68 + (k % 2) * 0.5), 5.0 + (k % 3) * 1.2, M, star=False, ornaments=2, seed=90 + k, lights=(k % 3 == 0))
    for s_ in (-1, 1):
        sl((s_ * 2.0 - (0.3 if s_ < 0 else -0.3) - 0.3, 0, -68.6), (s_ * 2.0 + 0.3 + (3.2 if s_ > 0 else -0.6) * 0 + (2.9 if s_ > 0 else 0), 5, -67.4), M['logs'], b=0.06, col=None) if False else None
    K.col_box((-5.2, 0, -68.6), (-2.0, 30, -67.4), cam=0)
    K.col_box((2.0, 0, -68.6), (5.2, 30, -67.4), cam=0)
    K.marker('cp_stall', (0, 9.4, -31.5))
    K.marker('cp_roof', (-6, 19.4, -41))
    K.marker('cp_deck', (0, 17.5, -66))


# ---------------------------------------------------------------- D: the ice rink
def build_rink(M, rnd):
    X0, X1 = -26, 26
    sl((X0, 0, -82), (X1, 0.1, -76), M['lakeice'], b=0, col='box')
    sl((X0, 0, -104), (X1, 0.1, -98), M['lakeice'], b=0, col='box')
    sl((X0, -0.6, -98), (X1, -0.5, -82), M['water'], b=0, col=None)
    K.col_box((X0, -4, -98), (X1, -0.3, -82), kill=1, cam=0)
    sl((X0, -4, -98), (X1, -0.6, -82), M['dark'], b=0, col=None)
    K.col_box((-100, -2, -98), (X0, 0, -82))
    K.col_box((X1, -2, -98), (100, 0, -82))
    # broken ice edges
    for k in range(30):
        x = rnd.uniform(X0, X1)
        for zz in (-82.3, -97.7):
            o = bx((rnd.uniform(1, 3), 0.25, rnd.uniform(0.6, 1.4)), (x, 0.0, zz), M['ice'], b=0.08, yaw=rnd.uniform(-0.6, 0.6))
    # floes (dyn), hidden floes to the ice island (photo 3)
    for k, z in enumerate((-85, -90, -95)):
        f = [bx((3.4, 0.5, 3.4), (0, -0.1, z), M['ice'], b=0.18, seg=2), bx((3.0, 0.12, 3.0), (0, 0.15, z), M['snow'], b=0.05)]
        make_dyn(K.join(f), 'FLOE_%d' % k)
    for k, x in enumerate((12.5, 17.5)):
        f = [bx((3.0, 0.4, 3.0), (x, -0.05, -90), M['ice'], b=0.15, seg=2)]
        make_dyn(K.join(f), 'HFLOE_%d' % k)
    K.lathe([(3.2, 0), (3.0, 0.3), (2.4, 0.5), (0, 0.5)], (23.5, -0.3, -90), M['snow'], seg=20)
    tree((23.5, 0.2, -90.5), 3.5, M, star=True, ornaments=6, seed=9)
    K.marker('photo3', (22.5, 1.0, -89))
    # rink boards with lights, benches, a skating snowman, the judge hut
    for (p0, p1) in (((X0, -76), (X1, -76)), ((X0, -104), (-3, -104)), ((3, -104), (X1, -104)), ((X0, -76), (X0, -104)), ((X1, -76), (X1, -104))):
        x0, z0 = p0
        x1, z1 = p1
        sl((min(x0, x1) - 0.15, 0, min(z0, z1) - 0.15), (max(x0, x1) + 0.15, 1.2, max(z0, z1) + 0.15), M['oak'], b=0.04, col=None)
        fairy_lights([(x0, 1.5, z0), (x1, 1.5, z1)], M, n_per=int(math.hypot(x1 - x0, z1 - z0) / 1.5), sag=0.15)
    for x in (-3.5, 3.5):
        sl((x - 0.4, 0, -76.6), (x + 0.4, 3, -75.4), M['oak'], b=0.04, col=None) if False else None
    for (x, z) in ((-22, -79), (20, -79), (-22, -101), (20, -101)):
        lantern((x, 1.6, z), M['iron'], M['glowwarm'], 0.8)
        light('rink_%d_%d' % (x, z), (x, 2.2, z), 0xffc070, 1.0, 12)
    light('island', (23.5, 2.5, -90), 0xa8d0ff, 0.8, 10)
    K.marker('cp_rink', (0, 0.1, -79.5))
    K.marker('cp_rink2', (0, 0.1, -100.5))


# ---------------------------------------------------------------- E: the craftsman's hut (escape room)
PRICES = [('STRAW STAR', '2', (-11.0, -111.5)), ('WOODEN HORSE', '9', (-11.0, -115.5)), ('CANDLE', '4', (-11.0, -119.5)), ('NUTCRACKER', '7', (-11.0, -123.5))]


def build_hut(M, rnd):
    X0, X1, Z0, Z1, H = -14, 14, -106, -128, 12
    sl((X0, -0.1, Z1), (X1, 0.1, Z0), M['wood'], b=0)
    A.wall('z', Z0, X0, X1, 0, H, 1.2, M['logs'], doors=[(0, 3.6, 3.4)], k=0.6)
    A.wall('z', Z1, X0, X1, 0, H, 1.2, M['logs'], doors=[(0, 3.6, 3.4)], k=0.6)
    A.wall('x', X0, Z0, Z1, 0, H, 1.2, M['logs'])
    A.wall('x', X1, Z0, Z1, 0, H, 1.2, M['logs'])
    A.vext([(X0 - 2, H), (X1 + 2, H), (0, H + 9)], 'z', (Z0 + Z1) / 2, Z0 - Z1 + 3, M['roofr'])
    Lr = math.hypot(16, 9)
    ang = math.atan2(9, 16)
    for s in (-1, 1):
        xform(bx((Lr + 0.4, 0.8, Z0 - Z1 + 3.4), (0, 0, 0), M['snow'], b=0.3, seg=2), (0, 0, 0), rot=(0, s * ang, 0), move=(-s * 8, H + 4.9, (Z0 + Z1) / 2))
    sl((X0, H - 0.4, Z1), (X1, H, Z0), M['shelfback'], b=0, col=None)
    for x in range(-12, 13, 4):
        bx((0.5, 0.6, Z0 - Z1), (x, H - 0.7, (Z0 + Z1) / 2), M['oak'])
    # windows with snow outside (warm glow), a fireplace, a rocking chair
    for z in (-112, -122):
        A.window('x', X1 - 0.6, -1, z, 3.5, 2.4, 2.4, M['glowwarm'], M['oak'], k=0.6)
    sl((-6, 0, Z1 + 0.6), (-1.8, 4.2, Z1 + 1.8), M['stone'], b=0.05)
    sl((-6.3, 4.2, Z1 + 0.5), (-1.5, 4.6, Z1 + 2.1), M['oak'], b=0.04)
    bx((2.6, 2.0, 0.6), (-3.9, 1.2, Z1 + 1.6), M['dark'], b=0)
    for k in range(5):
        K.lathe([(0.0, 0), (0.22, 0.12), (0.12, 0.5), (0, 0.8 + (k % 2) * 0.2)], (-4.9 + k * 0.5, 0.4, Z1 + 1.5), M['flame'], seg=6, col=None)
    light('hutfire', (-3.9, 1.6, Z1 + 3), 0xff8a30, 1.8, 14)
    for (x, z) in ((5, -110), (-6, -110), (0, -121)):
        lantern((x, 7.5, z), M['iron'], M['glowwarm'], 0.9)
        light('hut_%d_%d' % (x, z), (x, 8, z), 0xffc070, 1.0, 12)
    # the workbench (with the hidden wish list) and the shop shelf with price boards
    sl((-4, 0, -118), (4, 1.0, -114), M['oak'], b=0.06)
    for k in range(5):
        K.tube([(-3.5 + k * 1.6, 1.05, -115), (-3.3 + k * 1.6, 1.05, -115.6)], 0.04, M['bark'], seg=3)
    gingerbread_heart((2.5, 1.5, -116), 0.4, M)
    wl = [bx((2.0, 0.02, 1.4), (-1, 1.02, -116.2), M['hintglow'], b=0)]
    for k, ln in enumerate(('WISH LIST', '1 STRAW STAR', '2 WOODEN HORSE', '3 CANDLE', '4 NUTCRACKER')):
        wl.append(K.text(ln, (-1, 1.06, -115.6 - k * 0.26), 0.18, M['ink'], depth=0.01, upright=False))
    make_dyn(K.join(wl), 'WISHLIST')
    sl((-13.4, 0, -126), (-11.8, 6, -109), M['oak'], b=0.04)
    for k in range(3):
        bx((2.0, 0.15, 17), (-11.6, 1.6 + k * 1.6, -117.5), M['oak'])
    for (nm, price, (x, z)) in PRICES:
        y = 1.75 + 1.6
        bx((0.1, 0.9, 1.6), (-10.55, y + 0.7, z), M['ink'], b=0.02)
        K.text(price, (-10.48, y + 0.82, z), 0.55, M['icing'], depth=0.02, yaw=math.pi / 2)
        K.text(nm, (-10.48, y + 0.38, z), 0.16, M['icing'], depth=0.01, yaw=math.pi / 2)
    # the items themselves
    st = [(-11.3 + math.cos(k / 10 * TAU) * (0.5 if k % 2 == 0 else 0.2), -111.5 + math.sin(k / 10 * TAU) * (0.5 if k % 2 == 0 else 0.2)) for k in range(10)]
    K.extrude(st, 3.4, 0.1, M['paper'], bevel=0, col=None)
    K.sphere(0.4, (-11.3, 3.8, -115.5), M['oak'], seg=10, scale=(0.6, 0.7, 1.3))
    candle((-11.3, 3.4, -119.5), M['wax'], M['flame'], h=0.7, r=0.15)
    K.lathe([(0.2, 0), (0.22, 0.6), (0.2, 0.9), (0.15, 1.2), (0, 1.3)], (-11.3, 3.4, -123.5), M['ornr'], seg=10, col=None)
    # the storeroom (x 6..13.4, z -118..-127.4) with a shutter at x 6; the cuckoo clock button high on the west wall
    sl((6, 0, -118.4), (13.4, H - 0.4, -117.6), M['logs'], b=0.05)
    sl((5.6, 0, -127.4), (6.4, H - 0.4, -125.5), M['logs'], b=0.05)
    sl((5.6, 3.4, -125.5), (6.4, H - 0.4, -118.4), M['logs'], b=0.05)
    sh = [bx((0.25, 3.4, 7.0), (6.0, 1.7, -121.95), M['oak'], b=0.04)]
    for k in range(6):
        sh.append(bx((0.32, 0.08, 7.0), (6.0, 0.4 + k * 0.55, -121.95), M['shelfback'], b=0))
    make_dyn(K.join(sh), 'SHUTTER')
    sl((-10, 4.4, -108.8), (-6, 4.8, -106.6), M['oak'], b=0.04)
    A.button(M, 'cuckoo', (-8, 4.8, -107.7))
    ck = [bx((2.2, 2.4, 0.5), (-8, 7.2, -106.9), M['oak'], b=0.1, seg=2)]
    ck.append(A.vext([(-10.2, 8.4), (-5.8, 8.4), (-8, 9.8)], 'z', -106.9, 0.6, M['roofg']))
    ck.append(K.cyl(0.7, 0.1, (-8, 7.0, -107.2), M['paper'], seg=16, axis='z', col=None))
    for k in range(2):
        ck.append(K.tube([(-8.4 + k * 0.8, 5.9, -107.2), (-8.4 + k * 0.8, 4.9, -107.2)], 0.02, M['brass'], seg=3))
    K.join(ck)
    A.lever(M, 'store', (12.2, 0, -124.8))
    key = [K.torus(0.5, 0.14, (0, 0.5, 0), M['gold'], seg=16, seg2=6, axis='z'), K.cyl(0.12, 1.8, (0, 0.5, 0), M['gold'], seg=8, axis='x', col=None)]
    key[-1].data.transform(Matrix.Translation(Vector((1.3, 0, 0))))
    for d in (1.8, 2.2):
        key.append(bx((0.12, 0.4, 0.1), (d, 0.25, 0), M['gold'], b=0.02))
    kk = K.join(key)
    kk.data.transform(Matrix.Translation(K.B((9.0, 0.0, -124.0))))
    make_dyn(kk, 'IT_key', origin='bottom')
    gift_box('BRK_crate', (11.6, 0, -120.0), 1.8, M, ('ornb', 'icing'))
    K.marker('photo_box', (11.6, 0.6, -120.0))
    for k in range(6):
        gift_box(None, (rnd.uniform(7, 13), 0, rnd.uniform(-126, -119)) if False else (7.2 + (k % 3) * 1.9, 0 if k < 3 else 1.6, -126.4), 1.5, M, (('ornr', 'gold'), ('orng', 'icing'), ('ornb', 'gold'))[k % 3])
    K.col_box((6.4, 0, -127.4), (13.4, 3.1, -125.5))
    hd = [vext(lancet(0, 0, 3.4, 3.2, 0.6), 'z', -127.5, 0.3, M['oak'])]
    for yy in (0.8, 2.0, 3.2):
        hd.append(bx((3.2, 0.12, 0.08), (0, yy, -127.32), M['iron']))
    hd.append(K.torus(0.22, 0.04, (1.1, 1.7, -127.3), M['brass'], seg=12, seg2=4, axis='z'))
    hd.append(gingerbread_heart((0, 3.9, -127.3), 0.5, M))
    make_dyn(K.join(hd), 'HUTDOOR')
    bx((1.0, 1.4, 0.2), (2.6, 1.6, -127.3), M['iron'], b=0.04)
    K.text('2 9 ? ?', (2.6, 1.6, -127.18), 0.16, M['ink'], depth=0.01) if False else None
    K.marker('lock_pos', (0, 0, -126.6))
    K.marker('cp_hut', (0, 0.1, -108.5))


# ---------------------------------------------------------------- F: the toy train on its viaduct ring
def build_train(M, rnd):
    # viaduct: deck ring + rails + sleepers + pillars
    n = 120
    verts, faces = [], []
    for i in range(n):
        a = TAU * i / n
        for rr in (RING_R - 2.0, RING_R + 2.0):
            p = ring_pt(a, rr, RING_Y - 0.4)
            verts.append(p)
        for rr in (RING_R - 2.0, RING_R + 2.0):
            p = ring_pt(a, rr, RING_Y - 1.4)
            verts.append(p)
    for i in range(n):
        j = (i + 1) % n
        a0, b0, c0, d0 = i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3
        a1, b1, c1, d1 = j * 4, j * 4 + 1, j * 4 + 2, j * 4 + 3
        faces += [[a0, a1, b1, b0], [c0, d0, d1, c1], [a0, c0, c1, a1], [b0, b1, d1, d0]]
    K.poly_mesh(verts, faces, M['wood'])
    for rr in (RING_R - 0.7, RING_R + 0.7):
        K.tube([ring_pt(TAU * i / 96, rr, RING_Y - 0.2) for i in range(96)], 0.12, M['iron'], seg=5, closed=True)
    sle = tpl(bx((0.5, 0.2, 2.6), (0, -300, 0), M['oak'], b=0.02))
    for i in range(150):
        a = TAU * i / 150
        K.copy(sle, pos=ring_pt(a, RING_R, RING_Y - 0.4), yaw=-a)
    drop(sle)
    for i in range(30):
        a = TAU * i / 30 + 0.05
        x, y, z = ring_pt(a, RING_R, 0)
        if z > -2 and abs(x) < 30:
            continue
        K.lathe([(1.0, 0), (0.8, 0.6), (0.7, RING_Y - 1.6), (1.1, RING_Y - 1.4), (0, RING_Y - 1.4)], (x, 0, z), M['stone'], seg=10, col=None)
        K.col_cyl((x, 0, z), 0.8, RING_Y - 1.4)
    # the station north (platform y 8 at z -130..-138, x -8..8) with stairs from the hut's back door
    sl((-8, 0, -133), (8, RING_Y, -130), M['stone'], b=0.06)
    K.col_ramp((-2, 0, -130), (2, RING_Y, -128.6 + 0.0), axis='z', up=-1) if False else None
    sl((-8, RING_Y - 0.4, -132.2), (8, RING_Y, -129.8), M['oak'], b=0.04)
    K.col_ramp((8, 0, -133), (16, RING_Y, -130), axis='x', up=-1)
    for k in range(16):
        x0 = 16 - k * 0.5
        sl((x0 - 0.52, 0, -133), (x0, (k + 1) * 0.5, -130), M['stone'], b=0.02, col=None)
    for x in (-8, 8):
        K.lathe([(0.2, 0), (0.12, 0.3), (0.07, 0.5), (0.06, 3.4), (0, 3.45)], (x, RING_Y, -131), M['iron'], seg=6, col=None)
        lantern((x, RING_Y + 2.6, -130.6), M['iron'], M['glowwarm'], 0.9)
        light('st_%d' % x, (x, RING_Y + 3, -130.6), 0xffc070, 1.1, 12)
    bx((6, 1.2, 0.3), (0, RING_Y + 3.6, -131.8), M['oak'], b=0.06)
    K.text('NORTH POLE EXPRESS', (0, RING_Y + 3.6, -131.62), 0.42, M['gold'], depth=0.04)
    K.marker('cp_station', (0, RING_Y, -131))
    # locomotive and two wagons (dyn; the chapter drives them around the ring)
    def car(name, kind):
        p = [bx((2.6, 0.5, 3.4), (0, 1.0, 0), M['ink'], b=0.08, seg=2)]
        for dz in (-1.1, 1.1):
            for dx in (-1.35, 1.35):
                p.append(K.cyl(0.55, 0.25, (dx, 0.75, dz), M['ornr'], seg=14, axis='x', col=None))
                p.append(K.cyl(0.18, 0.3, (dx, 0.75, dz), M['gold'], seg=8, axis='x', col=None))
        if kind == 'loco':
            p.append(K.cyl(0.95, 2.2, (0, 2.2, 0.4), M['orng'], seg=16, axis='z', col=None))
            p.append(K.torus(0.97, 0.06, (0, 2.2, -0.4), M['gold'], seg=20, seg2=4, axis='z'))
            p.append(K.torus(0.97, 0.06, (0, 2.2, 1.2), M['gold'], seg=20, seg2=4, axis='z'))
            p.append(K.lathe([(0.35, 0), (0.3, 0.6), (0.55, 1.0), (0.6, 1.2), (0, 1.2)], (0, 3.0, 1.0), M['ink'], seg=12, col=None))
            p.append(bx((2.4, 2.4, 1.4), (0, 2.4, -1.0), M['ornr'], b=0.08, seg=2))
            p.append(bx((2.7, 0.2, 1.7), (0, 3.7, -1.0), M['ink'], b=0.05))
            p.append(K.sphere(0.25, (0, 2.2, 1.55), M['bulbw'], seg=8))
            p.append(K.lathe([(0.25, 0), (0.25, 0.4), (0, 0.5)], (0, 3.15, -0.0), M['gold'], seg=8, col=None))
        else:
            p.append(bx((2.6, 0.9, 0.12), (0, 1.7, 1.65), M['oak'], b=0.03))
            p.append(bx((2.6, 0.9, 0.12), (0, 1.7, -1.65), M['oak'], b=0.03))
            p.append(gift_box(None, (0.7, 1.25, -1.0), 0.9, M, ('ornb', 'gold')))
            p.append(gift_box(None, (-0.8, 1.25, -1.0), 0.7, M, ('ornr', 'icing')))
        o = K.join(p)
        make_dyn(o, name, origin=(0, 1.0, 0))
    car('LOCO', 'loco')
    car('WAGON_1', 'wagon')
    car('WAGON_2', 'wagon')
    K.marker('loco_socket', (0, RING_Y, -132.0))


# ---------------------------------------------------------------- G: the pyramid terrace (east, around (75, 8, -60))
def build_terrace(M, rnd):
    cx, cz = 62, -60
    sl((cx - 9, 0, cz - 12), (cx + 9, RING_Y, cz + 12), M['stone'], b=0.1)
    sl((cx - 9.3, RING_Y, cz - 12.3), (cx + 9.3, RING_Y + 0.15, cz + 12.3), M['snow'], b=0.1, col=None)
    for (p0, p1) in (((cx - 9, cz - 12), (cx - 9, cz + 12)), ((cx - 9, cz - 12), (cx + 9, cz - 12)), ((cx - 9, cz + 12), (cx + 9, cz + 12))):
        x0, z0 = p0
        x1, z1 = p1
        sl((min(x0, x1) - 0.3, RING_Y, min(z0, z1) - 0.3), (max(x0, x1) + 0.3, RING_Y + 1.1, max(z0, z1) + 0.3), M['stone'], b=0.05)
        K.col_box((min(x0, x1) - 0.3, RING_Y, min(z0, z1) - 0.3), (max(x0, x1) + 0.3, RING_Y + 3, max(z0, z1) + 0.3), cam=0)
    # the Christmas pyramid: tiers with figures, turning; propeller with candles on top
    py = RING_Y + 0.15
    base = [K.cyl(4.2, 0.6, (cx, py, cz), M['oak'], seg=8, col=None)]
    K.col_cyl((cx, py, cz), 4.2, 0.6)
    K.join(base)
    pyr = []
    for k in range(4):
        y0 = py + 0.6 + k * 2.4
        r = 3.8 - k * 0.75
        pyr.append(K.cyl(r, 0.25, (cx, y0, cz), M['oak'], seg=8, col=None))
        for f in range(6):
            a = f / 6 * TAU + k * 0.4
            fx, fz = cx + math.cos(a) * (r - 0.6), cz + math.sin(a) * (r - 0.6)
            pyr.append(K.lathe([(0.25, 0), (0.3, 0.7), (0.15, 0.9), (0.18, 1.1), (0, 1.25)], (fx, y0 + 0.25, fz), M[('ornr', 'orng', 'ornb', 'icing')[(f + k) % 4]], seg=8, col=None))
        for f in range(8):
            a = f / 8 * TAU
            pyr.append(K.cyl(0.07, 2.4, (cx + math.cos(a) * r, y0, cz + math.sin(a) * r), M['gold'], seg=5, col=None))
            candle((cx + math.cos(a) * (r + 0.1), y0 - 0.0, cz + math.sin(a) * (r + 0.1)), M['wax'], M['flame'], h=0.5, r=0.08, seg=6) if k == 0 else None
    pyr.append(K.cyl(0.15, 10.5, (cx, py + 0.6, cz), M['gold'], seg=8, col=None))
    make_dyn(K.join(pyr), 'PYRAMID', origin=(cx, py, cz))
    prop = [K.cyl(0.4, 0.3, (cx, py + 11.0, cz), M['gold'], seg=10, col=None)]
    for b in range(8):
        a = b / 8 * TAU
        blade = xform(bx((2.6, 0.06, 0.6), (0, 0, 0), M['oak'], b=0.02), (0, 0, 0), rot=(0.5, 0, -a), move=(cx + math.cos(a) * 1.6, py + 11.15, cz + math.sin(a) * 1.6))
        prop.append(blade)
    make_dyn(K.join(prop), 'PROPELLER', origin=(cx, py + 11.0, cz))
    light('pyramid', (cx, py + 3, cz), 0xffc070, 1.6, 16)
    light('terrace', (cx - 6, py + 3, cz + 8), 0xffc070, 1.0, 12)
    for (x, z) in ((cx - 6.5, cz - 10.0), (cx - 6.5, cz + 10.0)):
        tree((x, py, z), 6, M, star=True, ornaments=16, seed=int(z))
    K.marker('pyr', (cx, py, cz))
    K.marker('cp_terrace', (cx + 6.5, py, cz + 6))
    K.marker('reel_pos', (cx, py + 12.3, cz))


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
    K.finish('snowglobe', ao=not os.environ.get('FAST'), ao_distance=3.5, ao_edge=7.0)
    print('finished in', round(time.time() - t0, 1), 's')
    if 'render' in sys.argv:
        shots = [((0, 10, 30), (0, 8, -20)), ((-20, 14, -16), (0, 14, -38)), ((0, 8, -72), (0, 1, -92)), ((6, 5, -110), (-8, 2, -122)), ((60, 14, -40), (76, 10, -60))]
        A.preview_lights()
        K.render('snowglobe', shots, res=(960, 540), samples=int(os.environ.get('SAMPLES', '20')), sun=(40, 150), sky=(0.04, 0.06, 0.14), strength=1.4, world=0.5)

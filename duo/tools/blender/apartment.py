"""Chapter 'apartment' — Home Sweet Box. Moving day in their first flat, the heroes miniature (world x10).

Floor plan (game coords, metres, y up; the flat is one storey, floor at y = 0, ceiling at 25):

    z=-92 +------------------------+---------------------+
          |  BEDROOM (pets corner, |   (outside)         |
          |  gaming corner, bed)   |                     |
    z=-62 |                     tunnel  +---------------+
          |                      door  |  BATHROOM     |
    z=-30 +--------------------------+-+-----door------+
          |  LIVING ROOM       |bar|   KITCHEN         |
          |                    |   |  (floor is lava)  |
    z= 20 +----door------------+---+-------------------+
          |  HALLWAY: front door (east), box canyon / Sokoban, baby gate  |
    z= 46 +---------------------------------------------------------------+
         x=-50                 x=0                     x=45

All gameplay spots are exported as markers / dyn objects so the chapter's JS reads them from the map.
Run:  /tmp/claude-0/s/311929795216/scratchpad/bl/bin/python duo/tools/blender/apartment.py
      (APT_RENDER=0 skips the preview renders, APT_SHOTS=0,3 renders only some)
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
import bpy
import bmesh

PI = math.pi
RENDER = os.environ.get('APT_RENDER', '1') == '1'
K.reset()
R = random.Random(42)


# ====================================================================== budget: cheaper primitives
_cyl, _sph, _tor, _lat, _box, _tube = K.cyl, K.sphere, K.torus, K.lathe, K.box, K.tube
K.cyl = lambda *a, seg=14, **kw: _cyl(*a, seg=max(4, min(seg, 14)), **kw)
K.sphere = lambda *a, seg=10, **kw: _sph(*a, seg=max(6, min(seg, 10)), **kw)
K.torus = lambda *a, seg=16, seg2=6, **kw: _tor(*a, seg=min(seg, 20), seg2=min(seg2, 6), **kw)
K.lathe = lambda *a, seg=14, **kw: _lat(*a, seg=min(seg, 16), **kw)
K.box = lambda *a, segments=2, **kw: _box(*a, segments=(1 if kw.get('bevel', 0.03) < 0.12 else min(segments, 2)), **kw)
K.tube = lambda *a, seg=8, **kw: _tube(*a, seg=min(seg, 8), **kw)


def tri_count(tag):
    n = 0
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.get('col'):
            n += sum(len(p.vertices) - 2 for p in o.data.polygons)
    print('[tris]', tag, n, 'objects', len(bpy.data.objects), flush=True)


# ====================================================================== materials
ALIAS = {
    'cardboard_dark': 'cardboard', 'mag0': 'paper', 'mag1': 'red_ink', 'book_2': 'velvet_purple', 'book_3': 'wood_dark', 'book_4': 'ink',
    'spice0': 'red_ink', 'spice1': 'leaf', 'spice2': 'tape', 'crock': 'porcelain', 'foam': 'porcelain', 'milk': 'paper', 'milk_blue': 'book_1',
    'cheese': 'rubber_yellow', 'box_lid': 'glass', 'pudding': 'wood_dark', 'egg': 'porcelain', 'eggbox': 'cardboard', 'jam': 'wine', 'jam_lid': 'paper',
    'drawer': 'glass', 'door_bin': 'glass', 'fridge_in': 'porcelain', 'cup': 'black_gloss', 'brush0': 'ink', 'brush1': 'velvet_purple', 'gel': 'glass',
    'perfume': 'wine', 'soil': 'wood_dark', 'mug_black': 'black_gloss', 'screen_text2': 'screen_text', 'slipper': 'velvet', 'plush': 'wood_light',
    'mattress': 'knit_bone', 'pillow': 'velvet', 'rug_pattern': 'rug_red', 'fringe': 'knit_bone', 'crumb': 'wood_light', 'keycap': 'black_gloss',
    'drawer_unit': 'black_gloss', 'lid_mesh': 'black_metal', 'bowl': 'sticker_red', 'seed': 'ink', 'bottle_blue': 'glass', 'marble_w': 'porcelain',
    'vac_dome': 'black_gloss', 'bag_tie': 'rubber_yellow', 'btn_white': 'porcelain', 'latch': 'chrome', 'gate_white': 'trim', 'hamster': 'wood_light',
    'gecko': 'rubber_yellow', 'apron': 'velvet', 'apron_txt': 'knit_bone', 'door_black': 'front_door', 'dried': 'velvet_purple', 'umbrella_stand': 'curtain',
    'bathmat': 'rug', 'towel': 'knit_bone', 'grip': 'ink', 'stool_white': 'porcelain', 'duct': 'steel', 'grille': 'steel', 'wm_glass': 'glass',
    'mw_window': 'glass', 'mw_glow': 'glow_warm', 'screen_game': 'screen', 'shower_curtain': 'velvet', 'coat': 'velvet', 'leather_black': 'ink',
    'guitar': 'black_gloss', 'hole': 'ink', 'cab_front': 'wood_dark', 'scrub': 'leaf', 'lantern_glass': 'glass', 'chair': 'ink', 'beanbag': 'velvet_purple',
    'reel_hole': 'ink', 'film': 'wood_dark', 'shoebox': 'ink', 'shoebox_lid': 'sticker_red', 'peanuts': 'porcelain', 'drop': 'glass', 'doormat': 'rug',
    'can': 'leaf', 'mirror': 'chrome', 'w_bath_top': 'w_living',
}


def M(name, color, **kw):
    a = ALIAS.get(name)
    if a and ('apt_' + a) in K._mats:
        return K._mats['apt_' + a]
    return K.mat('apt_' + name, color, **kw)


PARQ = M('parquet', 0x9c6c46, tex='apartment_parquet', tile=7, rough=0.45, clearcoat=0.25)
PARQ_D = M('parquet_dark', 0x6a4632, tex='apartment_parquet', tile=7, rough=0.5, clearcoat=0.2)
CHECK = M('checker', 0xe8e4dc, tex='checker', tile=10, rough=0.3, clearcoat=0.3)
HEX = M('hex', 0x2a2c30, tex='apartment_hex', tile=6, rough=0.35, clearcoat=0.3)
CORE = M('wallcore', 0xd8d0c4, tex='plaster', tile=8, rough=0.9)
W_HALL = M('w_hall', 0x40243a, tex='damask', tile=9, rough=0.8)
W_LIV = M('w_living', 0x3c3846, tex='plaster', tile=8, rough=0.9)
W_KIT = M('w_kitchen', 0x56665a, tex='plaster', tile=8, rough=0.9)
SUBWAY = M('subway', 0xf0ece4, tex='apartment_subway', tile=5, rough=0.15, clearcoat=0.6)
W_BATH = M('w_bath', 0x24403e, tex='apartment_subway', tile=5, rough=0.2, clearcoat=0.5)
W_BED = M('w_bed', 0x30141f, tex='damask', tile=9, rough=0.8)
CEIL = M('ceiling', 0xe6e0d8, tex='plaster', tile=10, rough=0.95)
TRIM = M('trim', 0xe8e2d6, tex='wood_grain', tile=3, rough=0.5)
CARD = M('cardboard', 0xc39a68, tex='cardboard', tile=3, rough=0.85)
CARD_D = M('cardboard_dark', 0xa27e52, tex='cardboard', tile=3, rough=0.85)
TAPE = M('tape', 0xdcb47c, rough=0.25, clearcoat=0.4)
INK = M('ink', 0x18161a, rough=0.6)
RED = M('red_ink', 0xb0203a, rough=0.5)
BUBBLE = M('bubble', 0xd8e2ea, tex='apartment_bubble', tile=1.6, rough=0.15, clearcoat=0.8)
WOOD_D = M('wood_dark', 0x3a2418, tex='wood_grain', tile=3, rough=0.45, clearcoat=0.3)
WOOD_L = M('wood_light', 0xc89c6a, tex='wood_grain', tile=3, rough=0.5)
BLKM = M('black_metal', 0x1a1a1e, tex='metal', tile=2, rough=0.35, metal=0.8)
CHROME = M('chrome', 0xd4d8de, rough=0.12, metal=1.0)
BRASS = M('brass', 0xc8a046, rough=0.25, metal=1.0)
VELVET = M('velvet', 0x2c2234, tex='fabric', tile=2, rough=0.85)
PURPLE = M('velvet_purple', 0x5a2e6e, tex='fabric', tile=2, rough=0.8)
KNIT = M('knit', 0x2e2a34, tex='apartment_knit', tile=3, rough=0.9)
KNIT_B = M('knit_bone', 0xd6ccb8, tex='apartment_knit', tile=3, rough=0.9)
GLASS = M('glass', 0xc8dce4, rough=0.05, alpha=0.22)
GLOW = M('glow_warm', 0xffc878, emit=0xffb860, emit_strength=6.0, rough=0.4)
GLOW_C = M('glow_cool', 0xdff2ff, emit=0xcfe8ff, emit_strength=4.0, rough=0.3)
FLAME = M('flame', 0xffd27a, emit=0xffa83a, emit_strength=12.0)
LEAF = M('leaf', 0x2e5a34, tex='leaves', tile=2, rough=0.6)
LEAF_L = M('leaf_light', 0x5a8a3c, tex='leaves', tile=2, rough=0.6)
POT = M('pot_black', 0x222226, rough=0.4, clearcoat=0.4)
TERRA = M('terracotta', 0xa25a3a, tex='concrete', tile=2, rough=0.8)
PAPER = M('paper', 0xf0ece2, tex='paper', tile=2, rough=0.9)
LEAFLET = M('leaflet', 0xffffff, tex='apartment_leaflet', tile=7, rough=0.9, normal=0.1)
P_BAND = M('poster_band', 0xffffff, tex='apartment_poster_band', tile=6, rough=0.6, normal=0.1)
P_MOVIE = M('poster_movie', 0xffffff, tex='apartment_poster_movie', tile=6, rough=0.6, normal=0.1)
P_PHOTO = M('photo', 0xffffff, tex='apartment_photo', tile=2, rough=0.4, normal=0.05)
P_VINYL = M('vinyl', 0xffffff, tex='apartment_vinyl', tile=8, rough=0.5, normal=0.1)
APPL = M('black_gloss', 0x1c1c22, rough=0.18, clearcoat=0.9)
WHITE = M('porcelain', 0xf4f2ee, rough=0.12, clearcoat=0.8)
COUNTER = M('counter', 0x2c2b30, tex='marble', tile=6, rough=0.2, clearcoat=0.6)
CAB = M('cabinet', 0x2e4038, tex='plaster', tile=4, rough=0.5, clearcoat=0.2)
WATER = M('water', 0x6a9ab8, tex='water', tile=4, rough=0.05, alpha=0.72)
YELLOW = M('rubber_yellow', 0xf6c419, rough=0.35, clearcoat=0.6)
ORANGE = M('orange', 0xf07a1a, rough=0.4)
SHAV = M('shavings', 0xe6cf9c, tex='apartment_shavings', tile=3, rough=0.95)
SAND = M('sand', 0xd8b47e, tex='sand', tile=3, rough=0.95)
STONE = M('stone', 0x8a7866, tex='stone', tile=3, rough=0.8)
PLUM = M('plastic_purple', 0x6a3a8c, tex='plastic', tile=2, rough=0.3, clearcoat=0.5)
TUBE_O = M('tube_orange', 0xf08a2a, rough=0.2, alpha=0.75)
DUST = M('dust', 0x8e8a86, tex='carpet', tile=0.8, rough=1.0)
EYE = M('eye_white', 0xf4f0ea, rough=0.3, clearcoat=0.5)
TIN = M('tin_red', 0xb83a3a, tex='metal', tile=1, rough=0.35, metal=0.6)
SKIN = M('skull', 0xe0d8c8, rough=0.6)
FRUIT_R = M('fruit_red', 0xa8202a, rough=0.3, clearcoat=0.5)
FRUIT_O = M('fruit_orange', 0xe8851e, tex='noise', tile=0.5, rough=0.5)
RUG = M('rug', 0x3a2a44, tex='carpet', tile=2, rough=1.0)
RUG2 = M('rug_red', 0x6a1e2a, tex='carpet', tile=2, rough=1.0)
LED_P = M('led_purple', 0xb070ff, emit=0x9a50ff, emit_strength=5.0)
LED_C = M('led_cyan', 0x60e0ff, emit=0x40d0ff, emit_strength=4.0)
SCREEN = M('screen', 0x101018, emit=0x3a2a70, emit_strength=1.5, rough=0.1)
ICE = M('ice', 0xcfeaff, tex='ice', tile=2, rough=0.05, alpha=0.6, emit=0x204060, emit_strength=0.5)


# ====================================================================== geometry helpers
def B(p):
    return K.B(p)


def tilt(o, pivot, rx=0.0, ry=0.0, rz=0.0):
    """Rotate an object (game axes, radians) around a game-coord pivot and bake it."""
    K.origin_to(o, pivot)
    # game x -> blender x, game y -> blender z, game z -> blender -y
    o.rotation_mode = 'XYZ'
    o.rotation_euler = (rx, -rz, ry)
    K._apply(o)
    return o


FONT = [None]


def font():
    if FONT[0] is None:
        try:
            FONT[0] = bpy.data.fonts.load('/usr/share/fonts/opentype/inter/Inter-Black.otf')
        except Exception:
            FONT[0] = False
    return FONT[0] or None


def label(s, pos, size, m=INK, yaw=0.0, depth=0.04, align='CENTER', upright=True, dyn=None):
    """Marker-pen style text (Inter Black). Faces +z at yaw 0 (upright) or lies flat reading from +z."""
    cu = bpy.data.curves.new(K._name('lbl'), 'FONT')
    cu.body = s
    cu.size = size
    cu.extrude = depth / 2
    cu.align_x = align
    cu.align_y = 'CENTER'
    cu.resolution_u = 2 if size >= 0.9 else 1
    f = font()
    if f:
        cu.font = f
    o = bpy.data.objects.new(cu.name, cu)
    bpy.context.collection.objects.link(o)
    o.location = B(pos)
    o.rotation_euler = (PI / 2 if upright else 0, 0, yaw)
    bpy.context.view_layer.objects.active = o
    for x in bpy.context.selected_objects:
        x.select_set(False)
    o.select_set(True)
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.object
    K._apply(o)
    return K._finish_obj(o, m, None, dyn)


def vshape(outline, z0, z1, m, col=None, bevel=0.02, dyn=None, plane='xy'):
    """Extrude a vertical outline. plane 'xy': outline (x, y) extruded along z from z0 to z1.
    plane 'zy': outline (z, y) extruded along x from z0 to z1 (here z0/z1 are x values)."""
    bm = bmesh.new()
    if plane == 'xy':
        vs = [bm.verts.new(B((u, v, z0))) for (u, v) in outline]
        d = B((0, 0, z1)) - B((0, 0, z0))
    else:
        vs = [bm.verts.new(B((z0, v, u))) for (u, v) in outline]
        d = B((z1, 0, 0)) - B((z0, 0, 0))
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    top = [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=top, vec=d)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(K._name('vsh'))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(me.name, me)
    bpy.context.collection.objects.link(o)
    if bevel:
        K._bevel(o, bevel, 2, 35)
        K._apply(o)
    return K._finish_obj(o, m, col, dyn)


def rrect(w, h, r, n=4, cx=0.0, cy=0.0):
    """Rounded rectangle outline (counter-clockwise)."""
    pts = []
    for (ox, oy, a0) in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + ox + math.cos(a) * r, cy + oy + math.sin(a) * r))
    return pts


def arch(w, h, n=12, cx=0.0, y0=0.0):
    """Outline: a rectangle with a round top (headboards, windows)."""
    r = w / 2
    pts = [(cx + r, y0), (cx + r, y0 + h - r)]
    for i in range(1, n):
        a = PI * i / n
        pts.append((cx + math.cos(a) * r, y0 + h - r + math.sin(a) * r))
    pts += [(cx - r, y0 + h - r), (cx - r, y0)]
    return pts


def circle(r, n=20, cx=0.0, cz=0.0):
    return [(cx + math.cos(2 * PI * i / n) * r, cz - math.sin(2 * PI * i / n) * r) for i in range(n)]


def slab(mn, mx, m, col=None, bevel=0.03, **kw):
    return K.slab(mn, mx, m, col=col, bevel=bevel, **kw)


def wall(axis, a0, a1, t0, t1, y0, y1, m, holes=(), col='box', shadow=False, bevel=0.0):
    """A wall along `axis` ('x' or 'z') from a0..a1, thickness t0..t1, with rectangular holes (h0, h1, ylo, yhi)."""
    pieces = []
    cur = a0
    for (h0, h1, lo, hi) in sorted(holes):
        if h0 > cur:
            pieces.append((cur, h0, y0, y1))
        if lo > y0:
            pieces.append((h0, h1, y0, lo))
        if hi < y1:
            pieces.append((h0, h1, hi, y1))
        cur = h1
    if cur < a1:
        pieces.append((cur, a1, y0, y1))
    out = []
    for (p0, p1, q0, q1) in pieces:
        if axis == 'x':
            mn, mx = (p0, q0, t0), (p1, q1, t1)
        else:
            mn, mx = (t0, q0, p0), (t1, q1, p1)
        out.append(K.slab(mn, mx, m, col=col, bevel=bevel, shadow=shadow))
    return out


def skin(axis, a0, a1, face, inward, m, holes=(), y0=0.0, y1=25.0, skirting=True):
    """Wallpaper/paint skin on a room's inner wall face (+ skirting board).
    face: the coordinate of the wall face; inward: +1/-1 direction into the room."""
    t0, t1 = sorted((face, face + inward * 0.06))
    wall(axis, a0, a1, t0, t1, y0, y1, m, holes, col=None)
    if skirting:
        s0, s1 = sorted((face, face + inward * 0.3))
        sh = [(h0, h1, 0, 30) for (h0, h1, lo, hi) in holes if lo <= 0.01]
        wall(axis, a0, a1, s0, s1, 0, 0.9, TRIM, sh, col=None, bevel=0.06)
        c0, c1 = sorted((face, face + inward * 0.5))
        wall(axis, a0, a1, c0, c1, y1 - 0.8, y1, TRIM, [(h0, h1, 0, 30) for (h0, h1, lo, hi) in holes if hi >= y1 - 0.8], col=None, bevel=0.1)


def casing(axis, h0, h1, top, face_a, face_b, m=TRIM, w=1.0):
    """Door/window casing on both faces of a wall opening."""
    for face, d in ((face_a, -1), (face_b, 1)):
        t0, t1 = sorted((face, face + d * 0.25))
        if axis == 'x':
            slab((h0 - w, 0, t0), (h0, top + w, t1), m, bevel=0.08)
            slab((h1, 0, t0), (h1 + w, top + w, t1), m, bevel=0.08)
            slab((h0, top, t0), (h1, top + w, t1), m, bevel=0.08)
        else:
            slab((t0, 0, h0 - w), (t1, top + w, h0), m, bevel=0.08)
            slab((t0, 0, h1), (t1, top + w, h1 + w), m, bevel=0.08)
            slab((t0, top, h0), (t1, top + w, h1), m, bevel=0.08)


# ====================================================================== small props
def candle(pos, h=1.6, r=0.32, lit=True, m=INK):
    x, y, z = pos
    prof = [(0, 0), (r, 0), (r, h * 0.92), (r * 0.9, h * 0.97), (r * 0.55, h), (0, h * 0.98)]
    K.lathe(prof, (x, y, z), m, seg=14, col=None)
    for k in range(3):  # wax drips
        a = R.uniform(0, 2 * PI)
        K.box((0.12, h * R.uniform(0.15, 0.35), 0.1), (x + math.cos(a) * r, y + h * 0.82, z + math.sin(a) * r), m, bevel=0.04, col=None, yaw=a)
    K.cyl(0.03, 0.18, (x, y + h * 0.98, z), INK, seg=6, col=None)
    if lit:
        K.lathe([(0, 0), (0.1, 0.08), (0.13, 0.22), (0.07, 0.42), (0, 0.55)], (x, y + h * 1.07, z), FLAME, seg=10, col=None)


def mug(pos, r=0.45, h=0.9, m=None, yaw=0.0):
    m = m or WHITE
    x, y, z = pos
    K.lathe([(0, 0), (r * 0.9, 0), (r, 0.08), (r, h), (r * 0.88, h), (r * 0.88, 0.1), (0, 0.1)], (x, y, z), m, seg=18, col=None)
    K.torus(h * 0.25, 0.07, (x + math.cos(yaw) * (r + 0.12), y + h * 0.5, z - math.sin(yaw) * (r + 0.12)), m, seg=12, seg2=6, axis='z')


def bottle(pos, r=0.4, h=2.6, m=None, cap=None, label_m=None):
    x, y, z = pos
    K.lathe([(0, 0), (r, 0), (r, h * 0.62), (r * 0.9, h * 0.7), (r * 0.35, h * 0.82), (r * 0.3, h * 0.96), (0, h * 0.96)], (x, y, z), m or APPL, seg=18, col=None)
    K.cyl(r * 0.33, h * 0.07, (x, y + h * 0.95, z), cap or BRASS, seg=12, col=None)
    if label_m:
        K.cyl(r * 1.02, h * 0.25, (x, y + h * 0.25, z), label_m, seg=18, col=None, bevel=0)


def book(mn, mx, m, col=None):
    """A book: cover + pages + spine band."""
    slab(mn, mx, m, col=col, bevel=0.05)
    x0, y0, z0 = mn
    x1, y1, z1 = mx
    # pages (inset on three sides)
    slab((x0 + 0.08, y0 + 0.08, z0 - 0.01), (x1 - 0.02, y1 - 0.08, z0 + 0.02), PAPER, bevel=0)


BOOK_MATS = None


def book_mats():
    global BOOK_MATS
    if BOOK_MATS is None:
        BOOK_MATS = [M('book_' + str(i), c, tex='leather', tile=2, rough=0.6) for i, c in enumerate((0x5a1e2a, 0x1e2a3a, 0x2a2a2e, 0x4a3a20, 0x3a2050))]
    return BOOK_MATS


def book_stack(base, n, w=3.0, d=2.2, t=0.45, col=True, yaw_jit=0.12):
    """A stack of n lying books; returns the top height."""
    x, y, z = base
    for i in range(n):
        ww, dd = w * R.uniform(0.85, 1.0), d * R.uniform(0.85, 1.0)
        yaw = R.uniform(-yaw_jit, yaw_jit)
        K.box((ww, t * 0.96, dd), (x, y + t * (i + 0.5), z), R.choice(book_mats()), bevel=0.06, col=None, yaw=yaw)
        K.box((ww - 0.1, t * 0.7, dd + 0.02), (x - 0.05, y + t * (i + 0.5), z), PAPER, bevel=0.02, col=None, yaw=yaw)
    top = y + t * n
    if col:
        K.col_box((x - w / 2 * 0.85, y, z - d / 2 * 0.85), (x + w / 2 * 0.85, top, z + d / 2 * 0.85))
    return top


def plant(pos, r=1.6, h=2.2, leaves=9, size=3.0, m_pot=POT, col=True, kind='monstera'):
    """Potted plant: lathe pot, soil, leaves on stems."""
    x, y, z = pos
    K.lathe([(0, 0), (r * 0.75, 0), (r, h * 0.9), (r * 1.06, h), (r * 0.98, h), (0, h * 0.94)], (x, y, z), m_pot, seg=24, col=None)
    K.cyl(r * 0.94, 0.1, (x, y + h * 0.86, z), M('soil', 0x2a1e16, tex='dirt', tile=1, rough=1.0), seg=20, col=None)
    rr = random.Random(int(x * 13 + z * 7))
    for i in range(leaves):
        a = 2 * PI * i / leaves + rr.uniform(-0.3, 0.3)
        L = size * rr.uniform(0.7, 1.1)
        lean = rr.uniform(0.35, 0.9)
        tipx, tipz = x + math.cos(a) * L * math.sin(lean), z - math.sin(a) * L * math.sin(lean)
        tipy = y + h + L * math.cos(lean)
        K.tube([(x, y + h * 0.9, z), ((x + tipx) / 2, (y + h + tipy) / 2 + 0.3, (z + tipz) / 2), (tipx, tipy, tipz)], 0.06, LEAF, seg=6)
        if kind == 'monstera':
            ls = L * 0.45
            out = [(0, 0)]
            for k in range(1, 9):
                t = k / 8
                wdt = math.sin(t * PI) * ls * 0.55 * (0.75 if k % 2 else 1.0)
                out.append((t * ls, wdt))
            out.append((ls * 1.02, 0))
            for k in range(8, 0, -1):
                t = k / 8
                wdt = math.sin(t * PI) * ls * 0.55 * (0.75 if k % 2 else 1.0)
                out.append((t * ls, -wdt))
            o = K.extrude([(p, q) for p, q in out[:-1]], 0, 0.06, LEAF if i % 2 else LEAF_L, bevel=0.0, col=None)
        else:  # snake plant / sword leaves
            ls = L * 0.9
            o = K.extrude([(0, -0.25), (ls * 0.8, -0.2), (ls, 0), (ls * 0.8, 0.2), (0, 0.25)], 0, 0.05, LEAF, bevel=0.0, col=None)
        # leaf lies along +x from origin: aim it outward and tilt up
        tilt(o, (0, 0, 0), rz=rr.uniform(0.3, 0.9) if kind == 'monstera' else 1.25, ry=a)
        o.location = B((tipx - math.cos(a) * 0.3, tipy - 0.2, tipz + math.sin(a) * 0.3))
        K._apply(o)
    if col:
        K.col_cyl((x, y, z), r * 0.9, h)


def frame_pic(center, w, h, mat_pic, face='+z', depth=0.25, fm=None):
    """A framed picture on a wall. face: direction it faces ('+z','-z','+x','-x')."""
    fm = fm or INK
    x, y, z = center
    b = 0.35
    if face in ('+z', '-z'):
        s = 1 if face == '+z' else -1
        slab((x - w / 2 - b, y - h / 2 - b, z - depth / 2), (x + w / 2 + b, y + h / 2 + b, z + depth / 2), fm, bevel=0.1)
        K.plane((w, h), (x, y, z + s * (depth / 2 + 0.01)), mat_pic, pitch=90 if s > 0 else -90, yaw=0 if s > 0 else PI)
    else:
        s = 1 if face == '+x' else -1
        slab((x - depth / 2, y - h / 2 - b, z - w / 2 - b), (x + depth / 2, y + h / 2 + b, z + w / 2 + b), fm, bevel=0.1)
        p = K.plane((w, h), (x + s * (depth / 2 + 0.01), y, z), mat_pic, pitch=90, yaw=PI / 2 * s)


def poster(x0, y0, z, size, mat, face='+z', tile=6):
    """Square poster exactly one texture tile (corner aligned to the tile grid so the image is whole)."""
    s = 1 if face == '+z' else -1
    p = K.plane((size, size), (x0 + size / 2, y0 + size / 2, z + s * 0.02), mat, pitch=90 if s > 0 else -90, yaw=0 if s > 0 else PI)
    # tape corners
    for dx in (0.2, size - 0.2):
        for dy in (0.2, size - 0.2):
            K.box((0.5, 0.18, 0.02), (x0 + dx, y0 + dy, z + s * 0.035), TAPE, bevel=0, col=None, yaw=0.0)
    return p


def poster_x(z0, y0, x, size, mat, face='+x'):
    """Square poster on a wall facing +x (u runs toward -z, so the left edge is at the higher z)."""
    s = 1 if face == '+x' else -1
    p = K.plane((size, size), (x + s * 0.02, y0 + size / 2, z0 - size / 2), mat, pitch=90, yaw=PI / 2 * s)
    return p


# ---------------------------------------------------------------- moving boxes
LABEL_WORDS = ['KITCHEN', 'BOOKS', 'BEDROOM', 'VINYL', 'BATHROOM', 'CANDLES', 'SHOES', 'MISC', 'CABLES', 'GAMES', 'PLANTS?', 'WINTER', 'LIVING RM', 'DVDs', 'MUGS']


def mbox(size, pos, word=None, yaw=0.0, col='box', m=None, tape=True, fragile=False, arrows=False, dyn=None, flaps=False, sides=('+z',)):
    """A taped moving box. pos = bottom centre. Returns the list of parts (for joining)."""
    sx, sy, sz = size
    x, y, z = pos
    m = m or (CARD if R.random() < 0.7 else CARD_D)
    parts = [K.box(size, (x, y + sy / 2, z), m, bevel=min(0.08, sx * 0.03), yaw=yaw, col=None)]
    c, s = math.cos(yaw), math.sin(yaw)

    def P(lx, ly, lz):  # local -> game
        return (x + lx * c + lz * s, y + ly, z - lx * s + lz * c)

    tw = min(0.7, sx * 0.22)
    if tape and not flaps:
        parts.append(K.box((tw, 0.03, sz + 0.04), P(0, sy + 0.012, 0), TAPE, bevel=0.0, yaw=yaw, col=None))
        for e in (-1, 1):
            parts.append(K.box((tw, sy * 0.28, 0.03), P(0, sy * 0.86, e * (sz / 2 + 0.012)), TAPE, bevel=0.0, yaw=yaw, col=None))
    if flaps:  # opened box: four flaps folded outwards
        for (lx, lz, w_, d_, ax) in ((0, sz / 2, sx, sz * 0.45, 'z'), (0, -sz / 2, sx, sz * 0.45, 'z'), (sx / 2, 0, sx * 0.45, sz, 'x'), (-sx / 2, 0, sx * 0.45, sz, 'x')):
            f = K.box((w_ if ax == 'z' else w_, 0.08, d_ if ax == 'z' else d_), (0, 0, 0), m, bevel=0.02, col=None)
            sgn = 1 if (lz > 0 or lx > 0) else -1
            if ax == 'z':
                f.location = B(P(0, sy + 0.04, lz + sgn * d_ / 2 * 0.7))
                f.rotation_euler = (sgn * 0.7, 0, yaw)
            else:
                f.location = B(P(lx + sgn * w_ / 2 * 0.7, sy + 0.04, 0))
                f.rotation_euler = (0, -sgn * 0.7, yaw)
            K._apply(f)
            parts.append(f)
    for side in sides:
        if not word:
            break
        fs = 1 if side[0] == '+' else -1
        if side[1] == 'z':
            p = P(0, sy * 0.5, fs * (sz / 2 + 0.02))
            yy = yaw + (0 if fs > 0 else PI)
            wmax = sx
        else:
            p = P(fs * (sx / 2 + 0.02), sy * 0.5, 0)
            yy = yaw + (PI / 2 if fs > 0 else -PI / 2)
            wmax = sz
        size_t = min(sy * 0.22, wmax / max(4, len(word)) * 1.5)
        parts.append(label(word, p, size_t, INK, yaw=yy, depth=0.02))
        if fragile:
            q = (p[0], p[1] - sy * 0.26, p[2])
            parts.append(label('FRAGILE', q, size_t * 0.6, RED, yaw=yy, depth=0.02))
    if arrows:
        fs = 1
        p = P(sx * 0.32, sy * 0.72, sz / 2 + 0.02)
        for k in (-1, 1):
            o = vshape([(-0.15, -0.5), (0.15, -0.5), (0.15, 0.1), (0.4, 0.1), (0, 0.55), (-0.4, 0.1), (-0.15, 0.1)], 0, 0.02, INK, bevel=0)
            o.location = B((p[0] + k * 0.5 * c, p[1], p[2] - k * 0.5 * s))
            o.rotation_euler = (0, 0, yaw)
            K._apply(o)
            parts.append(o)
    if dyn:
        o = K.join(parts, dyn=dyn)
        return o
    if col:
        K.col_box((x - (abs(sx * c) + abs(sz * s)) / 2, y, z - (abs(sx * s) + abs(sz * c)) / 2), (x + (abs(sx * c) + abs(sz * s)) / 2, y + sy, z + (abs(sx * s) + abs(sz * c)) / 2))
    return parts


def stack_cell(x0, x1, z0, z1, top, seed, words=True, col=True):
    """Fill a footprint with stacked moving boxes up to `top` (visual), plus one exact collider."""
    rr = random.Random(seed)
    y = 0.0
    w, d = x1 - x0, z1 - z0
    while y < top - 0.05:
        h = min(top - y, rr.choice((2.5, 2.5, 2.4, 2.6)))
        if top - y - h < 1.0:
            h = top - y
        inset = rr.uniform(0.02, 0.12)
        mbox((w - inset * 2, h, d - inset * 2), ((x0 + x1) / 2 + rr.uniform(-0.05, 0.05), y, (z0 + z1) / 2 + rr.uniform(-0.05, 0.05)),
             word=rr.choice(LABEL_WORDS) if words and rr.random() < 0.2 else None, yaw=rr.uniform(-0.015, 0.015), col=None,
             sides=(rr.choice(('+z', '-z', '+x', '-x')),), fragile=rr.random() < 0.15)
        y += h
    if col:
        K.col_box((x0, 0, z0), (x1, top, z1))


# ====================================================================== the shell: floors, walls, ceiling, windows
def shell():
    # floors (visual), colliders below
    slab((-52, -1, 20), (47, 0, 48), PARQ, bevel=0)                  # hallway
    slab((-52, -1, -30), (-3, 0, 20), PARQ, bevel=0)                 # living
    slab((-3, -1, -30), (47, 0, 20), CHECK, bevel=0)                 # kitchen
    slab((10, -1, -64), (47, -0.0, -30), HEX, bevel=0)               # bathroom
    slab((-52, -1, -94), (10, 0, -30), PARQ_D, bevel=0)              # bedroom
    K.col_box((-52, -1, 20), (47, 0, 48))
    K.col_box((-52, -1, -94), (-3, 0, 20))
    K.col_box((10, -1, -64), (47, 0, -30))
    K.col_box((-3, -1, -94), (10, 0, -30))
    K.col_box((3, -1, -28), (45, 0.25, 20), kill=1, cam=0)            # the kitchen floor is lava

    # wall cores (colliders)
    wall('x', -52, 47, 46, 48, 0, 25, CORE)                                            # south
    wall('z', 20, 48, 45, 47, 0, 25, CORE, [(28, 37, 0, 21)])                          # front door
    wall('z', -94, 48, -52, -50, 0, 25, CORE, [(-11, 5, 10, 22)])                       # west (living window)
    wall('x', -50, 45, 20, 22, 0, 25, CORE, [(-40, -31, 0, 21)])                        # hallway | living, kitchen
    wall('x', -50, 45, -30, -28, 0, 25, CORE, [(30, 39, 0, 21)])                        # living, kitchen | bedroom, bath
    wall('z', -64, 22, 45, 47, 0, 25, CORE, [(-21, -11, 11, 22), (-60, -56, 13, 19)])  # kitchen + bath east
    wall('z', -94, -30, 10, 12, 0, 25, CORE, [(-50, -41, 0, 21), (-63.8, -62.2, 9.8, 11.42)])  # bedroom | bath (door, vent tunnel)
    wall('x', -52, 12, -94, -92, 0, 25, CORE, [(-8, 4, 10, 22)])                        # bedroom north (window)
    # bathroom north wall with the vent tunnel running inside it (x 10..23 at z -63.8..-62.2)
    slab((12, 0, -64), (47, 9.8, -62), CORE, col='box', bevel=0, shadow=False)
    slab((12, 11.42, -64), (47, 25, -62), CORE, col='box', bevel=0, shadow=False)
    slab((12, 9.8, -64), (47, 11.42, -63.8), CORE, col='box', bevel=0, shadow=False)
    slab((12, 9.8, -62.2), (19, 11.42, -62), CORE, col='box', bevel=0, shadow=False)
    slab((23, 9.8, -62.2), (47, 11.42, -62), CORE, col='box', bevel=0, shadow=False)
    slab((23, 9.8, -63.8), (47, 11.42, -62.2), CORE, col='box', bevel=0, shadow=False)
    # tunnel lining (galvanised duct look)
    duct = M('duct', 0xb8bcc2, tex='metal', tile=1.5, rough=0.4, metal=0.8)
    slab((10, 9.7, -63.85), (23.05, 9.8, -62.15), duct, bevel=0)
    slab((10, 11.42, -63.85), (23.05, 11.52, -62.15), duct, bevel=0)
    for xx in range(11, 23, 2):
        K.box((0.15, 1.72, 1.75), (xx, 10.6, -63.0), duct, bevel=0.03, col=None)

    # wall skins per room
    skin('x', -50, 45, 46, -1, W_HALL)
    skin('z', 22, 46, 45, -1, W_HALL, [(28, 37, 0, 21)])
    skin('z', 22, 46, -50, 1, W_HALL)
    skin('x', -50, 45, 22, 1, W_HALL, [(-40, -31, 0, 21)])
    # living
    skin('z', -28, 20, -50, 1, W_LIV, [(-11, 5, 10, 22)])
    skin('x', -50, -3, -28, 1, W_LIV)
    skin('x', -50, -3, 20, -1, W_LIV, [(-40, -31, 0, 21)])
    # kitchen
    skin('z', -28, 20, 45, -1, W_KIT, [(-21, -11, 11, 22)])
    skin('x', 3, 45, -28, 1, W_KIT, [(30, 39, 0, 21)])
    skin('x', 3, 45, 20, -1, W_KIT)
    skin('x', -3, 3, -28, 1, W_KIT, skirting=False)
    skin('x', -3, 3, 20, -1, W_KIT, skirting=False)
    # backsplash tiles
    wall('x', 3, 30, -27.95, -27.85, 9.0, 14.5, SUBWAY, col=None)
    wall('z', -28, 12, 44.85, 44.95, 9.0, 14.5, SUBWAY, [(-21, -11, 11, 22)], col=None)
    # bathroom: tiled to 13, paint above
    skin('x', 12, 45, -30, -1, W_BATH, [(30, 39, 0, 21)], y1=13, skirting=False)
    skin('z', -62, -30, 45, -1, W_BATH, [(-60, -56, 13, 19)], y1=13, skirting=False)
    skin('x', 12, 45, -62, 1, W_BATH, [], y1=13, skirting=False)
    skin('z', -62, -30, 12, 1, W_BATH, [(-50, -41, 0, 21)], y1=13, skirting=False)
    bpaint = M('w_bath_top', 0x1c2a2a, tex='plaster', tile=8, rough=0.9)
    skin('x', 12, 45, -30, -1, bpaint, [(30, 39, 0, 21)], y0=13, skirting=False)
    skin('z', -62, -30, 45, -1, bpaint, [(-60, -56, 13, 19)], y0=13, skirting=False)
    skin('x', 12, 45, -62, 1, bpaint, [(19, 23, 9.8, 11.42)], y0=13, skirting=False)
    skin('z', -62, -30, 12, 1, bpaint, [(-50, -41, 0, 21)], y0=13, skirting=False)
    # tile band trims
    for (ax, a0, a1, f, d, hs) in (('x', 12, 45, -30, -1, [(30, 39, 0, 21)]), ('z', -62, -30, 45, -1, []), ('x', 12, 45, -62, 1, []), ('z', -62, -30, 12, 1, [(-50, -41, 0, 21)])):
        t0, t1 = sorted((f, f + d * 0.25))
        wall(ax, a0, a1, t0, t1, 12.8, 13.3, BLKM, [(h0, h1, 0, 30) for (h0, h1, lo, hi) in hs], col=None)
    # vent tunnel mouth, bathroom side: a dark grille frame (the grille itself lies in the tub)
    slab((18.6, 9.4, -62.1), (23.4, 9.8, -61.7), BLKM, bevel=0.05)
    slab((18.6, 11.42, -62.1), (23.4, 11.8, -61.7), BLKM, bevel=0.05)
    slab((18.6, 9.4, -62.1), (19.0, 11.8, -61.7), BLKM, bevel=0.05)
    slab((23.0, 9.4, -62.1), (23.4, 11.8, -61.7), BLKM, bevel=0.05)
    K.col_box((18.6, 9.0, -62.1), (23.4, 9.8, -61.6))   # a lip to land on
    # bedroom
    skin('x', -50, 10, -30, -1, W_BED)
    skin('z', -92, -30, 10, -1, W_BED, [(-50, -41, 0, 21), (-63.8, -62.2, 9.8, 11.42)])
    skin('x', -50, 10, -92, 1, W_BED, [(-8, 4, 10, 22)])
    skin('z', -92, -30, -50, 1, W_BED)
    slab((9.6, 9.4, -64.2), (10.1, 9.8, -61.8), BLKM, bevel=0.05)   # tunnel mouth (bedroom side)
    slab((9.6, 11.42, -64.2), (10.1, 11.8, -61.8), BLKM, bevel=0.05)

    # door casings
    casing('x', -40, -31, 21, 20, 22)
    casing('x', 30, 39, 21, -30, -28)
    casing('z', -50, -41, 21, 10, 12)
    casing('z', 28, 37, 21, 45, 47, m=TRIM)
    # threshold strips
    slab((-40, 0, 20), (-31, 0.12, 22), BRASS, bevel=0.03)
    slab((30, 0, -30), (39, 0.12, -28), BRASS, bevel=0.03)
    slab((10, 0, -50), (12, 0.12, -41), BRASS, bevel=0.03)

    # ceiling (dyn so previews can lift it off; the game keeps it) + pendant lamps
    slab((-52, 25, -94), (47, 26, 48), CEIL, dyn='CEIL', bevel=0, shadow=False)
    for (x, z, rr) in ((-20, 33, 2.4), (25, 33, 2.4), (-26, -4, 3.0), (24, -6, 2.6), (28, -46, 2.2), (-20, -60, 3.0)):
        K.cyl(0.08, 4.5, (x, 20.5, z), BLKM, seg=8, col=None)
        K.lathe([(0.2, 0), (rr, 0), (rr * 0.6, 1.2), (0.6, 2.0), (0.2, 2.1)], (x, 18.4, z), BLKM, seg=24, col=None)
        K.lathe([(0, 0), (0.55, 0.1), (0.6, 0.6), (0.35, 1.1), (0, 1.1)], (x, 17.8, z), GLOW, seg=16, col=None)
        K.cyl(0.6, 0.5, (x, 25 - 0.5, z), BLKM, seg=16, col=None)

    # windows: frame, mullions, sill, glass, curtains rods
    def window_x(face, z0, z1, y0, y1, inward):
        # face x, window along z
        xo = face
        t0, t1 = sorted((xo - inward * 2.0, xo))
        slab((t0 + 0.6 if inward > 0 else t0, y0 - 0.1, z0), (t1 - 0.6 if inward < 0 else t1, y0, z1), TRIM, bevel=0)
        K.plane((z1 - z0, y1 - y0), ((t0 + t1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), GLASS, pitch=90, yaw=PI / 2)
        xm = (t0 + t1) / 2
        for zz in (z0 + 0.2, z1 - 0.2, (z0 + z1) / 2):
            K.box((0.5, y1 - y0, 0.45), (xm, (y0 + y1) / 2, zz), APPL, bevel=0.06, col=None)
        for yy in (y0 + 0.2, y1 - 0.2, y0 + (y1 - y0) * 0.62):
            K.box((0.5, 0.45, z1 - z0), (xm, yy, (z0 + z1) / 2), APPL, bevel=0.06, col=None)
        # sill (inside)
        sx0, sx1 = sorted((xo, xo + inward * 1.2))
        slab((sx0, y0 - 0.4, z0 - 0.8), (sx1, y0, z1 + 0.8), TRIM, col='box', bevel=0.08)

    def window_zf(face, x0, x1, y0, y1, inward):
        t0, t1 = sorted((face - inward * 2.0, face))
        K.plane((x1 - x0, y1 - y0), ((x0 + x1) / 2, (y0 + y1) / 2, (t0 + t1) / 2), GLASS, pitch=90)
        zm = (t0 + t1) / 2
        for xx in (x0 + 0.2, x1 - 0.2, (x0 + x1) / 2):
            K.box((0.45, y1 - y0, 0.5), (xx, (y0 + y1) / 2, zm), APPL, bevel=0.06, col=None)
        for yy in (y0 + 0.2, y1 - 0.2, y0 + (y1 - y0) * 0.62):
            K.box((x1 - x0, 0.45, 0.5), ((x0 + x1) / 2, yy, zm), APPL, bevel=0.06, col=None)
        s0, s1 = sorted((face, face + inward * 1.2))
        slab((x0 - 0.8, y0 - 0.4, s0), (x1 + 0.8, y0, s1), TRIM, col='box', bevel=0.08)

    window_x(-50, -11, 5, 10, 22, 1)
    window_x(45, -21, -11, 11, 22, -1)
    window_x(45, -60, -56, 13, 19, -1)
    window_zf(-92, -8, 4, 10, 22, 1)

    # outside: an evening city behind the windows (silhouettes with lit windows)
    city = M('city', 0x1a1626, rough=1.0)
    lit = M('city_lit', 0xffd890, emit=0xffc070, emit_strength=3.0)
    rr = random.Random(5)
    for (cx, cz, along, n) in ((-110, -3, 'z', 9), (110, -16, 'z', 7), (-2, -150, 'x', 8)):
        for i in range(n):
            w_ = rr.uniform(10, 22)
            h_ = rr.uniform(20, 70)
            off = (i - n / 2) * 24 + rr.uniform(-4, 4)
            px, pz = (cx, cz + off) if along == 'z' else (cx + off, cz)
            depth = rr.uniform(10, 18)
            K.box((depth if along == 'z' else w_, h_, w_ if along == 'z' else depth), (px, h_ / 2 - 10, pz), city, bevel=0, col=None, shadow=False)
            for k in range(int(h_ / 6)):
                if rr.random() < 0.55:
                    fy = -8 + k * 6 + 3
                    if along == 'z':
                        K.box((0.2, 1.6, 1.2), (px + (depth / 2 + 0.1) * (1 if cx < 0 else -1), fy, pz + rr.uniform(-w_ / 3, w_ / 3)), lit, bevel=0, col=None, shadow=False)
                    else:
                        K.box((1.2, 1.6, 0.2), (px + rr.uniform(-w_ / 3, w_ / 3), fy, pz + depth / 2 + 0.1), lit, bevel=0, col=None, shadow=False)


# ====================================================================== HALLWAY: front door, Sokoban box canyon, baby gate
CELL = 2.5


def cx_(c):
    return 11.25 - CELL * c


def cz_(r):
    return 46 - CELL * r - CELL / 2


GRID = [
    '###########',
    '..#.HHHH...',
    '.C..HHHH.F.',
    'S..#HHHH.h.',
    'S...HHHH...',
    '..C.HHHH..X',
    '.#..HHHH..X',
    '...CHHHH.#.',
    '.R..HHHH...',
    '###########',
]


def hallway():
    # --- front door (east wall), closed behind them
    door = M('front_door', 0x1a181e, tex='plaster', tile=6, rough=0.45, clearcoat=0.4)
    slab((44.4, 0, 28.2), (45.0, 21, 36.8), door, bevel=0.15)
    for (z0, z1, y0, y1) in ((29.2, 35.8, 12, 19.6), (29.2, 35.8, 1.6, 10.6)):
        slab((44.25, y0, z0), (44.45, y1, z1), door, bevel=0.2)
    K.cyl(0.55, 0.5, (44.0, 10.0, 35.4), BRASS, axis='x', seg=20, col=None)
    K.sphere(0.55, (43.6, 10.0, 35.4), BRASS, seg=16)
    K.box((0.3, 2.0, 0.8), (44.2, 9.0, 35.4), BRASS, bevel=0.1, col=None)
    K.cyl(0.25, 0.3, (44.2, 15.5, 32.5), BRASS, axis='x', seg=14, col=None)   # peephole
    K.box((0.25, 0.9, 3.0), (44.2, 7.0, 32.5), BRASS, bevel=0.1, col=None)    # mail slot
    label('13', (44.2, 17.6, 32.5), 1.2, BRASS, yaw=-PI / 2, depth=0.1)
    # a tiny wreath of dried black roses on the door
    K.torus(1.6, 0.35, (44.1, 14.8, 32.5), M('dried', 0x2a1a22, tex='leaves', tile=1, rough=0.9), seg=28, seg2=8, axis='x')
    for i in range(7):
        a = i / 7 * 2 * PI
        K.sphere(0.36, (43.95, 14.8 + math.sin(a) * 1.6, 32.5 + math.cos(a) * 1.6), FRUIT_R, seg=10, scale=(0.9, 1, 1))
    # doormat "HOME SWEET BOX"
    mat_m = M('doormat', 0x5a4a38, tex='carpet', tile=1, rough=1.0)
    slab((33.5, 0, 28.5), (42.5, 0.2, 37.5), mat_m, bevel=0.08)
    label('HOME SWEET', (36.8, 0.22, 33.0), 1.05, INK, yaw=-PI / 2, upright=False, depth=0.04)
    label('BOX', (39.2, 0.22, 33.0), 1.7, INK, yaw=-PI / 2, upright=False, depth=0.04)
    K.marker('spawn_nico', (38.5, 0.25, 34.2), -PI / 2)
    K.marker('spawn_eileen', (38.5, 0.25, 30.8), -PI / 2)
    K.marker('cp_start', (36, 0.25, 32.5))

    # --- boots by the door: Nico's combat boots, Eileen's platform boots
    def boot(x, z, yaw, h, sole, m_up, m_sole, laces=True):
        """A chunky boot: rounded toe cap, flared shaft (lathe), thick treaded sole, straps or laces."""
        o = []
        L = 3.4
        # sole with tread grooves
        o.append(vshape(rrect(L + 0.3, 1.8, 0.8, 4, 0.0, 0.0), 0, 0, m_sole, bevel=0.0) if False else None)
        sl = K.extrude([(p, q) for (p, q) in rrect(L + 0.3, 1.9, 0.85, 5, 0.0, 0.0)], 0, sole, m_sole, bevel=0.12, col=None)
        o.append(sl)
        for k in range(5):
            o.append(K.box((0.12, 0.1, 1.95), (-1.3 + k * 0.65, sole * 0.25, 0), m_up, bevel=0.0, col=None))
        # foot: a squashed sphere toe + a block heel, both slightly inset from the sole
        o.append(K.sphere(1.0, (0.75, sole + 0.55, 0), m_up, seg=12, scale=(1.05, 0.7, 0.85)))
        o.append(K.box((2.0, 1.2, 1.6), (-0.55, sole + 0.6, 0), m_up, bevel=0.45, col=None))
        # shaft: a slightly flared tube with a padded collar
        o.append(K.lathe([(0.82, 0), (0.86, (h - sole) * 0.5), (0.95, h - sole - 0.3), (1.05, h - sole)], (-0.75, sole + 0.6, 0), m_up, seg=14, col=None, cap=False))
        o.append(K.torus(1.0, 0.16, (-0.75, h + 0.55, 0), m_sole, seg=16, seg2=6))
        if laces:
            for k in range(5):
                o.append(K.box((0.12, 0.08, 1.2), (0.1 - k * 0.12, sole + 1.25 + k * 0.55, 0), CHROME, bevel=0, col=None, yaw=0))
                o.append(K.sphere(0.09, (0.15 - k * 0.12, sole + 1.25 + k * 0.55, 0.62), CHROME, seg=6))
                o.append(K.sphere(0.09, (0.15 - k * 0.12, sole + 1.25 + k * 0.55, -0.62), CHROME, seg=6))
        else:  # buckled straps (platform boots)
            for k in range(3):
                yy = sole + 1.3 + k * 0.85
                o.append(K.torus(0.92, 0.09, (-0.75, yy, 0), INK, seg=16, seg2=4))
                o.append(K.box((0.12, 0.34, 0.38), (-0.75 + 0.92, yy, 0), CHROME, bevel=0.03, col=None))
        b = K.join([q for q in o if q])
        b.rotation_euler = (0, 0, yaw)
        b.location = B((x, 0, z))
        K._apply(b)
        return b

    boot(36, 40.5, 0.3, 4.4, 0.4, M('leather_black', 0x18161a, tex='leather', tile=1, rough=0.45, clearcoat=0.3), INK)
    boot(38.5, 42.5, 0.15, 4.4, 0.4, M('leather_black', 0x18161a), INK)
    boot(27, 41.5, -0.2, 3.8, 1.6, PURPLE, INK, laces=False)
    boot(29.5, 43.0, -0.4, 3.8, 1.6, PURPLE, INK, laces=False)
    K.col_box((34, 0, 39), (40.5, 4.8, 44))
    K.col_box((25, 0, 40), (31.5, 5.5, 44.5))

    # --- coat rack + umbrella stand + console with key bowl
    K.lathe([(1.2, 0), (1.3, 0.3), (0.3, 0.6), (0.25, 18), (0.4, 18.4), (0, 18.6)], (42, 0, 24.5), BLKM, seg=16, col=None)
    K.col_cyl((42, 0, 24.5), 0.4, 18)
    for a in range(4):
        aa = a * PI / 2 + 0.4
        K.tube([(42, 16.5, 24.5), (42 + math.cos(aa) * 1.2, 17.6, 24.5 + math.sin(aa) * 1.2), (42 + math.cos(aa) * 1.5, 18.2, 24.5 + math.sin(aa) * 1.5)], 0.1, BLKM)
    coat = M('coat', 0x1e1c22, tex='fabric', tile=2, rough=0.9)
    vshape([(42 + u, 8.2 + v) for (u, v) in [(-1.8, 0), (1.8, 0), (1.2, 7.5), (0.4, 9.2), (-0.4, 9.2), (-1.2, 7.5)]], 25.6, 27.4, coat, bevel=0.4)
    ob = bpy.context.object
    K.lathe([(0, 0), (1.6, 0), (1.8, 5.0), (1.9, 5.2), (0, 5.0)], (24, 0, 24.6), M('umbrella_stand', 0x5a1e2a, tex='concrete', tile=1, rough=0.6), seg=20, col=None)
    K.col_cyl((24, 0, 24.6), 1.8, 5.2)
    umb = []
    umb.append(K.lathe([(0.05, 0), (0.55, 0.6), (0.9, 2.2), (0.75, 4.6), (0.25, 6.4), (0.06, 7.0)], (0, 0, 0), INK, seg=8, col=None))
    for k in range(8):
        a_ = k * PI / 4
        umb.append(K.tube([(math.cos(a_) * 0.5, 0.6, math.sin(a_) * 0.5), (math.cos(a_) * 0.92, 2.6, math.sin(a_) * 0.92), (math.cos(a_) * 0.3, 6.3, math.sin(a_) * 0.3)], 0.05, CHROME, seg=4))
    umb.append(K.torus(0.55, 0.06, (0, 3.6, 0), RED, seg=12, seg2=4))
    umb.append(K.cyl(0.1, 3.2, (0, 7.0, 0), CHROME, seg=6, col=None))
    umb.append(K.tube([(0, 10.2, 0), (0, 10.9, 0), (0.25, 11.4, 0), (0.75, 11.3, 0), (0.85, 10.8, 0)], 0.17, WOOD_D, seg=6))
    u = K.join(umb)
    tilt(u, (0, 0, 0), rz=0.12)
    u.location = B((24.3, 1.0, 24.7))
    K._apply(u)

    # --- the box canyon (Sokoban plateau). Colliders exact, visuals as box piles.
    # rows 0 and 9: tall stacks along the walls
    for c in range(11):
        x0, x1 = cx_(c) - 1.25, cx_(c) + 1.25
        stack_cell(x0, x1, 43.5, 46, 7.5 + (c % 3) * 2.5, 100 + c)
        stack_cell(x0, x1, 22, 23.5, 7.5 + ((c + 1) % 3) * 2.5, 200 + c)
    # plateau east (cols 0..3) and west (8..10): big boxes 5 tall
    for (xa, xb, seed) in ((2.5, 12.5, 300), (-15, -7.5, 400)):
        K.col_box((xa, 0, 23.5), (xb, 5.0, 43.5))
        rr = random.Random(seed)
        zz = 23.5
        while zz < 43.4:
            dz = min(43.5 - zz, rr.choice((5.0, 5.0, 2.5)))
            xx = xa
            while xx < xb - 0.01:
                dx = min(xb - xx, rr.choice((5.0, 2.5)))
                mbox((dx - 0.06, 5.0, dz - 0.06), (xx + dx / 2, 0, zz + dz / 2), word=rr.choice(LABEL_WORDS) if rr.random() < 0.6 else None, col=None, sides=(rr.choice(('+z', '-x', '+x')),), fragile=rr.random() < 0.2, arrows=rr.random() < 0.3)
                xx += dx
            zz += dz
    # chasm: low boxes at the bottom (top 2.4) under bubble wrap (kill)
    K.col_box((-7.5, 0, 23.5), (2.5, 2.4, 43.5))
    K.col_box((-7.5, 2.4, 23.5), (2.5, 2.5, 43.5), kill=1)
    rr = random.Random(9)
    for i, xx in enumerate((-5.0, 0.0)):
        for j, zz in enumerate((26, 31, 36, 41)):
            mbox((4.9, 2.36, 4.9), (xx, 0, zz), word=None, col=None, tape=True)
    # bubble wrap sheets crumpled on the chasm floor
    for k in range(10):
        p = K.plane((rr.uniform(3, 6), rr.uniform(3, 6)), (rr.uniform(-6.5, 1.5), 2.48 + rr.uniform(0, 0.08), rr.uniform(24.5, 42.5)), BUBBLE, yaw=rr.uniform(0, PI))
        p.rotation_euler = (rr.uniform(-0.15, 0.15), rr.uniform(-0.15, 0.15), p.rotation_euler[2])
        K._apply(p)
    pean = M('peanuts', 0xf2ede0, rough=0.8)
    for k in range(28):
        K.torus(0.22, 0.12, (rr.uniform(-7, 2), 2.55 + rr.uniform(0, 0.15), rr.uniform(24, 43)), pean, seg=8, seg2=5, axis=rr.choice('xz'))
    # walls/stacks inside the grid
    for r, row in enumerate(GRID):
        if r in (0, 9):
            continue
        for c, ch in enumerate(row):
            x0, x1 = cx_(c) - 1.25, cx_(c) + 1.25
            z0, z1 = cz_(r) - 1.25, cz_(r) + 1.25
            if ch == '#':
                stack_cell(x0 + 0.02, x1 - 0.02, z0 + 0.02, z1 - 0.02, 5.0, 500 + r * 11 + c, col=False)  # visual from the floor
                K.col_box((x0, 5.0, z0), (x1, 7.5 if (r + c) % 2 else 10.0, z1))
                mbox((2.44, (2.5 if (r + c) % 2 else 5.0) - 0.02, 2.44), (cx_(c), 5.0, cz_(r)), word=R.choice(LABEL_WORDS), col=None, sides=('+z', '-x'))
            elif ch == 'h':
                K.col_box((x0, 5.0, z0), (x1, 7.0, z1))
                mbox((2.44, 1.98, 2.44), (cx_(c), 5.0, cz_(r)), word='VINYL', col=None)
            elif ch == 'F':
                K.col_box((x0, 5.0, z0), (x1, 7.0, z1))
                mbox((2.44, 1.98, 2.44), (cx_(c), 5.0, cz_(r)), word='SHOES', col=None)
                # the fragile box (breakable) on top, photo inside
                mbox((2.2, 2.2, 2.2), (cx_(c), 7.0, cz_(r)), word="NICO'S STUFF", fragile=True, dyn='BRK_fragile', sides=('-x', '+z'))
                K.marker('photo1', (cx_(c), 7.6, cz_(r)))
            elif ch == 'C':
                n = 'CRATE_' + 'abc'[sum(1 for rr_ in GRID[:r] for ch2 in rr_ if ch2 == 'C') + row[:c].count('C')]
                mbox((2.44, 2.44, 2.44), (cx_(c), 5.0, cz_(r)), word={'CRATE_a': 'BOOKS', 'CRATE_b': 'KITCHEN', 'CRATE_c': 'MUGS'}[n], dyn=n, sides=('+z', '-x'), arrows=True)
                K.marker('crate_' + n[-1], (cx_(c), 5.0, cz_(r)))
            elif ch == 'R':
                # reset pad: a big round "UNDO" sticker with Klopsi's paw print
                pad = []
                pad.append(K.cyl(1.05, 0.12, (cx_(c), 5.0, cz_(r)), M('sticker_red', 0xc0283a, rough=0.4, clearcoat=0.6), seg=28, col=None))
                pad.append(label('RESET', (cx_(c), 5.14, cz_(r) + 0.3), 0.42, EYE, yaw=-PI / 2, upright=False, depth=0.02))
                o = vshape([(-0.3, 0), (0.3, 0), (0.3, -0.25), (0.6, 0.05), (0.3, 0.35), (0.3, 0.1), (-0.3, 0.1)], 0, 0.02, EYE, bevel=0)
                o.rotation_euler = (-PI / 2, 0, PI / 2)
                o.location = B((cx_(c) - 0.1, 5.13, cz_(r) - 0.4))
                K._apply(o)
                pad.append(o)
                K.join(pad, dyn='PAD_reset')
                K.marker('sok_reset', (cx_(c), 5.0, cz_(r)))
            elif ch == 'S':
                K.marker('sok_entry', (cx_(c), 5.0, cz_(r)))
            elif ch == 'X':
                pass
    # Eileen's hidden hint: tape arrows on row 5 pointing west into the chasm
    hint = []
    for c in range(0, 4):
        o = vshape([(-0.18, -0.6), (0.18, -0.6), (0.18, 0.2), (0.5, 0.2), (0, 0.8), (-0.5, 0.2), (-0.18, 0.2)], 0, 0.04, TAPE, bevel=0)
        o.rotation_euler = (-PI / 2, 0, PI / 2)
        o.location = B((cx_(c), 5.02, cz_(5)))
        K._apply(o)
        hint.append(o)
    for c in range(4, 7):
        o = label('X', (cx_(c), 2.62, cz_(5)), 1.6, TAPE, upright=False, depth=0.04)
        hint.append(o)
    K.join(hint, dyn='HINT_sok')
    # shoebox stairs up to the plateau (east face, rows 3-4)
    sb = M('shoebox', 0x1e1e24, tex='cardboard', tile=2, rough=0.6)
    lid = M('shoebox_lid', 0xd02a48, tex='cardboard', tile=2, rough=0.5)
    for k, (x0, x1, top) in enumerate(((15.5, 17.5, 1.25), (14.0, 15.5, 2.5), (12.5, 14.0, 3.75))):
        for j, (z0, z1) in enumerate(((33.6, 36.0), (36.0, 38.4))):
            y = 0
            while y < top - 0.01:
                slab((x0 + 0.05, y, z0 + 0.05), (x1 - 0.05, y + 1.15, z1 - 0.05), sb, bevel=0.05)
                slab((x0 - 0.02, y + 1.0, z0 - 0.02), (x1 + 0.02, y + 1.25, z1 + 0.02), lid, bevel=0.04)
                y += 1.25
            if k == 0:
                label('STOMP', (x1 + 0.03, top - 0.6, (z0 + z1) / 2), 0.34, EYE, yaw=PI / 2, depth=0.02)
        K.col_box((x0, 0, 33.5), (x1, top, 38.5))
    # west exit steps down
    for (x0, x1, top) in ((-16.5, -15, 3.75), (-18, -16.5, 2.5), (-19.5, -18, 1.25)):
        stack_cell(x0, x1, 28.6, 33.4, top, int(top * 100), words=False)
    K.marker('sok_exit', (-17.5, 0, 31))

    # --- west part: boost box at the gate, the baby gate, dust bunny land
    stack_cell(-38.5, -34.5, 23.0, 26.5, 2.5, 777)
    mbox((3.6, 1.2, 2.6), (-36.5, 2.5, 24.8), word=None, col=None, flaps=True)
    # baby gate (dyn, hinge at x=-39.8): white metal bars, top rail, latch box
    g = []
    gm = M('gate_white', 0xf0eee8, tex='metal', tile=2, rough=0.35, metal=0.3)
    g.append(K.box((8.6, 0.4, 0.45), (-35.5, 7.3, 21.0), gm, bevel=0.15, col=None))
    g.append(K.box((8.6, 0.4, 0.45), (-35.5, 0.5, 21.0), gm, bevel=0.15, col=None))
    for i in range(15):
        g.append(K.cyl(0.11, 6.6, (-39.4 + i * 0.56, 0.6, 21.0), gm, seg=8, col=None))
    g.append(K.box((0.5, 7.6, 0.6), (-39.6, 3.8, 21.0), gm, bevel=0.15, col=None))
    g.append(K.box((0.6, 1.0, 0.8), (-31.6, 6.6, 21.0), M('latch', 0x9a9aa4, rough=0.3, metal=0.7), bevel=0.15, col=None))
    gate = K.join(g, dyn='DOOR_gate')
    K.origin_to(gate, (-39.8, 0, 21.0))
    # wall cups for the gate's pressure mounts
    for zz in (20.5, 21.5):
        pass
    # latch lever on the living-room side (Eileen pulls it after climbing over)
    lv = []
    lv.append(K.box((0.8, 2.4, 0.5), (-31.4, 5.5, 20.55), M('latch', 0x9a9aa4), bevel=0.15, col=None))
    handle = K.box((0.4, 0.4, 1.4), (-31.4, 5.0, 20.0), M('sticker_red', 0xc0283a), bevel=0.12, col=None)
    lv.append(handle)
    K.join(lv, dyn='LEVER_gate')
    K.marker('lever_gate', (-31.8, 0, 18.6))
    K.marker('gate_boost', (-36.5, 2.5, 24.0))
    # rug runner along the west hallway, a bench, a mirror, a plant
    slab((-48, 0, 25.5), (-22, 0.12, 42.5), RUG2, bevel=0.05)
    for xx in range(-47, -22, 2):
        K.box((0.12, 0.06, 0.5), (xx + 0.5, 0.12, 25.2), M('fringe', 0xd8c8a8, rough=1), bevel=0, col=None)
        K.box((0.12, 0.06, 0.5), (xx + 0.5, 0.12, 42.8), M('fringe', 0xd8c8a8), bevel=0, col=None)
    # bench by the west wall
    slab((-49.8, 4.0, 27), (-45.8, 4.6, 41), WOOD_D, col='box', bevel=0.12)
    for zz in (27.5, 40.5):
        for xx in (-49.3, -46.3):
            K.cyl(0.25, 4.0, (xx, 0, zz), WOOD_D, seg=10, col=None)
    K.col_box((-49.8, 0, 27), (-45.8, 4.0, 41))
    mbox((3.0, 2.2, 3.0), (-47.8, 4.6, 30), word='HATS', col='box', sides=('+x',))
    candle((-47.5, 4.6, 37), 1.8, 0.4)
    candle((-48.5, 4.6, 38.2), 1.3, 0.34)
    # oval mirror with a heavy baroque frame (west wall)
    vshape([(math.cos(a / 24 * 2 * PI) * 4.6 + 34, 13 + math.sin(a / 24 * 2 * PI) * 6.2) for a in range(24)], -49.94, -49.6, BRASS, bevel=0.15, plane='zy')
    vshape([(math.cos(a / 24 * 2 * PI) * 4.0 + 34, 13 + math.sin(a / 24 * 2 * PI) * 5.6) for a in range(24)], -49.6, -49.5, M('mirror', 0xb8c4cc, rough=0.02, metal=1.0), bevel=0.0, plane='zy')
    # oops, mirror centres along z: shift both to z=34
    for o in list(bpy.context.scene.objects)[-2:]:
        pass
    plant((-45, 0, 44), 1.8, 3.0, 8, 4.0, m_pot=TERRA, kind='snake')
    poster(-30, 8, 46 - 0.06, 6, P_BAND, face='-z')
    poster(-22.0, 9.0, 22.06, 6, P_MOVIE, face='+z')


def hallway_fix_mirror():
    """The two oval mirror pieces are built around z=0; move them onto the wall at z=34."""
    pass


# ====================================================================== LIVING ROOM
def living():
    K.marker('cp_living', (-35.5, 0, 16))
    # --- the sofa (west wall): black velvet, tufted, legs leave a 1.62 m gap (Eileen fits under)
    x0, x1, z0, z1 = -50, -41, -14, 8
    under = 1.62
    slab((x0 + 0.3, under, z0 + 0.3), (x1, 3.0, z1 - 0.3), VELVET, bevel=0.5)                  # base
    slab((x0 + 0.2, under, z0), (x0 + 3.6, 9.0, z1), VELVET, bevel=0.9)                       # back
    for (a, b) in ((z0, z0 + 2.6), (z1 - 2.6, z1)):                                            # arms
        slab((x0 + 0.2, under, a), (x1 + 0.2, 6.0, b), VELVET, bevel=0.7)
        K.cyl(1.35, x1 - x0 - 0.6, (x0 + (x1 - x0) / 2 + 0.2, 6.0, (a + b) / 2), VELVET, axis='x', seg=20, col=None)
    K.cyl(1.0, z1 - z0 - 1.0, (x0 + 1.9, 9.0, (z0 + z1) / 2), VELVET, axis='z', seg=20, col=None)
    # tufting buttons on the back
    for i in range(7):
        for j in range(2):
            K.sphere(0.14, (x0 + 3.62, 5.6 + j * 1.7, z0 + 3.4 + i * 2.55 + (j * 1.27)), PURPLE, seg=8)
    # seat cushions (bouncy)
    for k in range(3):
        a = z0 + 2.6 + k * (z1 - z0 - 5.2) / 3
        b = a + (z1 - z0 - 5.2) / 3
        slab((x0 + 3.6, 3.0, a + 0.06), (x1 + 0.3, 4.6, b - 0.06), PURPLE, bevel=0.55)
    # back cushions & throw pillows
    for k in range(3):
        a = z0 + 2.8 + k * 5.6
        o = slab((x0 + 3.0, 4.6, a), (x0 + 4.4, 8.0, a + 5.2), VELVET, bevel=0.6)
    for (zz, mm) in ((-10.0, PURPLE), (5.0, KNIT_B)):
        K.sphere(1.3, (x0 + 4.7, 5.6, zz), mm, seg=16, scale=(0.5, 1.0, 1.0))
    # bat pillow
    bat = vshape([(0, 0.55), (-0.5, 0.95), (-1.3, 1.0), (-1.0, 0.6), (-1.5, 0.3), (-0.6, 0.2), (0, -0.4), (0.6, 0.2), (1.5, 0.3), (1.0, 0.6), (1.3, 1.0), (0.5, 0.95)],
                 0, 0.7, INK, bevel=0.25, plane='zy')
    tilt(bat, (0, 0, 0), rz=-0.25)
    bat.location = B((x0 + 4.5, 5.0, -3.0))
    K._apply(bat)
    # knit blanket draped over the right arm
    slab((x0 + 0.5, 6.0, 3.6), (x1 + 0.6, 6.5, 6.8), KNIT, bevel=0.2)
    slab((x1 + 0.3, 2.8, 3.6), (x1 + 0.7, 6.4, 6.8), KNIT, bevel=0.15)
    # legs: turned dark wood
    for (lx, lz) in ((x0 + 0.8, z0 + 0.8), (x0 + 0.8, z1 - 0.8), (x1 - 0.7, z0 + 0.8), (x1 - 0.7, z1 - 0.8)):
        K.lathe([(0.25, 0), (0.45, 0.2), (0.35, 0.8), (0.55, 1.2), (0.5, under)], (lx, 0, lz), WOOD_D, seg=12, col=None)
        K.col_box((lx - 0.4, 0, lz - 0.4), (lx + 0.4, under, lz + 0.4))
    # colliders: underside at 1.62 (tunnel), seat bounces, back and arms
    K.col_box((x0, under, z0 + 2.6), (x1, 3.0, z1 - 2.6))
    K.col_box((x0 + 3.6, 3.0, z0 + 2.6), (x1, 4.6, z1 - 2.6), bounce=15)
    K.col_box((x0, under, z0 + 2.6), (x0 + 3.6, 9.0, z1 - 2.6))
    K.col_box((x0, under, z0), (x1, 6.0, z0 + 2.6))
    K.col_box((x0, under, z1 - 2.6), (x1, 6.0, z1))
    # under the sofa: dust, a lost guitar pick, crumbs — and the first dowel
    K.marker('dowel1', (-46.5, 0, -8))
    K.extrude([(0, 0.6), (0.5, 0.1), (0, -0.7), (-0.5, 0.1)], 0.0, 0.08, RED, bevel=0.02, col=None)
    o = bpy.context.object
    o.location = B((-44.0, 0, -8))
    K._apply(o)
    for k in range(12):
        K.sphere(0.12, (R.uniform(-49, -42), 0.08, R.uniform(-10, 4)), M('crumb', 0xc8a070, rough=1), seg=6, scale=(1, 0.6, 1))
    # window sill above the sofa: a black gift box with a purple ribbon hides photo 2; candles, a skull
    gift = []
    gift.append(K.box((1.3, 1.1, 1.6), (-49.3, 10.0 + 0.55, -6.0), INK, bevel=0.08, col=None))
    gift.append(K.box((1.36, 1.16, 0.3), (-49.3, 10.0 + 0.55, -6.0), PURPLE, bevel=0.04, col=None))
    gift.append(K.box((0.3, 1.16, 1.66), (-49.3, 10.0 + 0.55, -6.0), PURPLE, bevel=0.04, col=None))
    gift.append(K.torus(0.3, 0.08, (-49.3, 11.25, -6.0), PURPLE, seg=12, seg2=4, axis='z'))
    K.join(gift, dyn='BRK_gift')
    K.marker('photo2', (-49.3, 10.5, -6.0))
    candle((-49.3, 10.0, -9.6), 1.2, 0.3)
    candle((-49.4, 10.0, 3.6), 0.9, 0.28)
    K.sphere(0.55, (-49.3, 10.5, 1.0), SKIN, seg=12, scale=(1, 1.1, 1.2))
    for ez in (-0.25, 0.25):
        K.sphere(0.15, (-48.8, 10.6, 1.0 + ez), INK, seg=8)
    K.marker('dowel2', (-48.6, 9.0, 1.5))
    # framed posters on the window wall around the sofa
    frame_pic((-49.6, 15.5, -16.5), 4.5, 6.0, P_MOVIE, face='+x')
    frame_pic((-49.6, 15.5, 10.5), 4.5, 6.0, P_BAND, face='+x')
    # velvet curtains at the window
    cur = M('curtain', 0x4a1424, tex='fabric', tile=2, rough=0.85)
    K.cyl(0.18, 22, (-49.0, 23.3, -14), BRASS, axis='z', seg=10, col=None)
    for (za, zb) in ((-13.5, -10.0), (4.0, 7.5)):
        for k in range(5):
            zz = za + (zb - za) * (k + 0.5) / 5
            K.cyl(0.42, 23.0, (-49.0, 0.2, zz), cur, seg=10, col=None, bevel=0)
    K.col_box((-50, 0, -14), (-48.4, 23, -10))
    # pouf + magazines (steps up to the seat)
    K.lathe([(0, 0), (2.2, 0), (2.5, 0.8), (2.55, 1.9), (2.3, 2.6), (0, 2.65)], (-38.6, 0, -3), KNIT_B, seg=28, col=None)
    K.col_cyl((-38.6, 0, -3), 2.4, 2.6)
    for i in range(4):
        slab((-34.2 - 1.6 + R.uniform(-0.2, 0.2), i * 0.3, -1.8 - 1.2), (-34.2 + 1.6, i * 0.3 + 0.28, -1.8 + 1.2), R.choice(book_mats()), bevel=0.04)
    K.col_box((-35.8, 0, -3.0), (-32.6, 1.2, -0.6))
    K.marker('pouf', (-38.6, 2.6, -3))

    # --- rug + coffee table with the PARTS bag on it
    K.extrude(circle(12, 40, -26, -4), 0, 0.15, RUG, bevel=0.05, col=None)
    K.extrude(circle(11.2, 40, -26, -4), 0.15, 0.02, M('rug_pattern', 0x5a2a3a, tex='carpet', tile=2), bevel=0, col=None)
    tx0, tx1, tz0, tz1 = -31, -21, -9, 1
    slab((tx0, 4.0, tz0), (tx1, 4.5, tz1), WOOD_D, col='box', bevel=0.12)
    slab((tx0 + 0.5, 1.2, tz0 + 0.5), (tx1 - 0.5, 1.5, tz1 - 0.5), WOOD_D, bevel=0.08)            # lower shelf
    for (lx, lz) in ((tx0 + 0.6, tz0 + 0.6), (tx0 + 0.6, tz1 - 0.6), (tx1 - 0.6, tz0 + 0.6), (tx1 - 0.6, tz1 - 0.6)):
        K.box((0.5, 4.0, 0.5), (lx, 2.0, lz), BLKM, bevel=0.08, col=None)
        K.col_box((lx - 0.25, 0, lz - 0.25), (lx + 0.25, 4.0, lz + 0.25))
    K.col_box((tx0 + 0.5, 1.2, tz0 + 0.5), (tx1 - 0.5, 1.5, tz1 - 0.5))
    # table clutter: black candles, mug, remote, magazines, the record sleeve
    candle((-29.5, 4.5, -7.6), 1.6, 0.36)
    candle((-28.7, 4.5, -8.0), 1.1, 0.3)
    candle((-29.9, 4.5, -6.6), 0.9, 0.28)
    mug((-23, 4.5, -7.5), 0.45, 0.95, M('mug_black', 0x222024, rough=0.3, clearcoat=0.5))
    slab((-24.5, 4.5, -0.4), (-22.0, 4.75, 0.6), INK, bevel=0.1)
    for k, c_ in enumerate((0x2a3a5a, 0x6a2a3a)):
        slab((-30.5, 4.5 + k * 0.08, -1.0 + k * 0.2), (-27.0, 4.58 + k * 0.08, 0.8 + k * 0.2), M('mag' + str(k), c_, tex='paper', tile=2), bevel=0.02)
    # the PARTS bag (breakable): a crinkly plastic bag with screws & Allen key visible through it
    bag = []
    bag.append(K.sphere(1.4, (-26, 4.5 + 0.9, -4), M('bag', 0xdfe6ea, tex='apartment_bubble', tile=0.6, rough=0.1, alpha=0.55), seg=16, scale=(1.3, 0.7, 1.0)))
    bag.append(K.box((0.8, 0.25, 0.4), (-26, 5.55 + 0.4, -4), M('bag_tie', 0xe8c040, rough=0.4), bevel=0.05, col=None))
    bag.append(label('PARTS', (-26, 5.2, -2.65), 0.42, INK, depth=0.02))
    K.join(bag, dyn='BRK_bag')
    K.marker('screw1', (-26.6, 4.5, -4.2))
    K.marker('screw2', (-25.4, 4.5, -3.8))
    # book stacks to climb the table (south side)
    book_stack((-26, 0, 4.6), 3, 3.2, 2.6, 0.45)
    book_stack((-26, 0, 2.6), 6, 3.4, 2.2, 0.47)
    # --- TV stand + TV (north wall). Allen key at its west end, toy robots patrol it.
    sx0, sx1, sz0, sz1 = -36, -14, -28, -23
    slab((sx0, 0.6, sz0), (sx1, 5.0, sz1), WOOD_D, bevel=0.15)
    K.col_box((sx0, 0, sz0), (sx1, 5.0, sz1))
    for k in range(4):
        xx = sx0 + 0.6 + k * 5.25
        slab((xx, 1.2, sz1 - 0.02), (xx + 4.9, 4.4, sz1 + 0.12), M('cab_front', 0x2a1c16, tex='wood_grain', tile=2, rough=0.4), bevel=0.06)
        K.cyl(0.14, 1.2, (xx + 2.45, 3.4, sz1 + 0.2), BRASS, axis='x', seg=8, col=None)
    for (lx, lz) in ((sx0 + 0.6, sz0 + 0.6), (sx1 - 0.6, sz0 + 0.6), (sx0 + 0.6, sz1 - 0.6), (sx1 - 0.6, sz1 - 0.6)):
        K.cyl(0.25, 0.6, (lx, 0, lz), BRASS, seg=10, col=None)
    slab((-32, 5.0, -26.5), (-18, 5.3, -25.5), BLKM, bevel=0.1)                     # TV foot
    K.box((0.6, 1.2, 0.4), (-25, 5.9, -26), BLKM, bevel=0.1, col=None)
    slab((-33, 6.4, -26.4), (-17, 15.2, -25.9), APPL, bevel=0.15)                   # TV body
    K.plane((15.4, 8.4), (-25, 10.8, -25.88), SCREEN, pitch=90)
    label('PRESS START', (-25, 9.4, -25.82), 1.0, M('screen_text', 0xffffff, emit=0xd0b0ff, emit_strength=3.0), depth=0.01)
    label('PLAYER 2 JOINED', (-25, 12.0, -25.82), 0.55, M('screen_text2', 0xffffff, emit=0x80e0ff, emit_strength=3.0), depth=0.01)
    K.col_box((-33, 5.0, -26.6), (-17, 15.2, -25.7))
    # game console + controllers + speaker
    slab((-16.2, 5.0, -27.4), (-14.4, 8.4, -24.0), APPL, bevel=0.15)
    K.box((0.1, 2.6, 0.1), (-14.38, 6.6, -24.6), LED_C, bevel=0, col=None)
    for xx in (-34.5, -34.6):
        pass
    K.lathe([(0, 0), (0.9, 0), (1.0, 4.5), (0.95, 4.8), (0, 4.8)], (-35.2, 5.0, -27.0), APPL, seg=16, col=None)   # speaker
    K.cyl(0.6, 0.1, (-35.2, 7.6, -26.0), BLKM, axis='z', seg=16, col=None)
    K.col_cyl((-35.2, 5.0, -27.0), 1.0, 4.8)
    K.marker('allen', (-33.4, 5.0, -24.2))
    K.marker('robot_tv', (-31.5, 5.0, -24.2))
    # climbing route to the stand: two boxes
    mbox((3.0, 2.0, 3.0), (-10.5, 0, -19.0), word='LIVING RM', col='box', sides=('+z',))
    mbox((4.4, 4.0, 4.4), (-10.6, 0, -23.8), word='GAMES', col='box', sides=('+x', '+z'))
    # --- the step shelf (KLÖPSBØRG): tiers 1-2 built, 3-5 still flat-packed (dyn, rise when assembled)
    shm = M('shelf_white', 0xece6dc, tex='wood_grain', tile=3, rough=0.5)
    shb = M('shelf_black', 0x1e1c22, tex='wood_grain', tile=3, rough=0.45)
    tiers = [(-15.0, -12.6, 1.8), (-12.6, -10.2, 3.6), (-10.2, -7.8, 5.4), (-7.8, -5.4, 7.2), (-5.4, -3.0, 9.0)]
    for i, (ta, tb, top) in enumerate(tiers):
        parts = []
        parts.append(K.slab((ta, top - 0.3, 8.0), (tb, top, 14.0), shb, col=None, bevel=0.06))          # top board
        parts.append(K.slab((ta, 0, 8.0), (ta + 0.25, top, 14.0), shm, col=None, bevel=0.04))            # side
        parts.append(K.slab((ta, 0, 13.7), (tb, top, 14.0), shm, col=None, bevel=0.04))                  # back
        if top > 3:
            parts.append(K.slab((ta + 0.25, top / 2 - 0.15, 8.0), (tb, top / 2 + 0.15, 13.7), shm, col=None, bevel=0.04))
        # books / vinyl / a plant in the compartments
        rr = random.Random(i)
        for k in range(rr.randint(3, 6)):
            bw = rr.uniform(0.25, 0.4)
            bh = min(top / 2 - 0.4, rr.uniform(1.0, 1.5)) if top > 3 else min(top - 0.6, 1.2)
            bx = ta + 0.45 + k * 0.42
            if bx + bw > tb - 0.1:
                break
            parts.append(K.box((bw, bh, 2.2), (bx, bh / 2 + 0.02, 11.4), rr.choice(book_mats()), bevel=0.04, col=None))
        if i < 2:
            K.join(parts)
            K.col_box((ta, 0, 8.0), (tb, top, 14.0))
        else:
            o = K.join(parts, dyn='TIER%d' % (i + 1))
    K.col_box((-3.3, 0, 8.0), (-3.0, 9.0, 14.0))
    # flat-pack panels lying on the floor (disappear when assembled) + the leaflet + sockets
    pk = []
    for k in range(3):
        pk.append(K.slab((-14 + k * 0.4, 0.0 + k * 0.32, 0.5 + k * 0.3), (-4 + k * 0.4, 0.3 + k * 0.32, 6.0 + k * 0.3), shm if k != 1 else shb, col=None, bevel=0.06))
    for (px, pz) in ((-12, 1.5), (-9, 2.8), (-6, 1.8)):
        pk.append(K.cyl(0.25, 0.05, (px, 1.0, pz), INK, seg=10, col=None))
    K.join(pk, dyn='PANELS')
    K.col_box((-14, 0, 0.5), (-3.2, 0.95, 6.8))
    # sockets: five holes drilled into the top panel, with little pencil marks
    for i, (name, px) in enumerate((('s_dowel1', -12.6), ('s_dowel2', -11.0), ('s_screw1', -9.0), ('s_screw2', -7.4), ('s_allen', -5.3))):
        K.marker(name, (px, 0.95, 3.8))
        K.cyl(0.35, 0.04, (px, 0.95, 3.8), M('hole', 0x2a201a, rough=1), seg=14, col=None)
        label(str([1, 1, 2, 2, 3][i]), (px, 0.98, 4.9), 0.5, INK, upright=False, depth=0.01)

    # --- floor lamp (arc), plants, record player, vinyl wall, big moving boxes, guitar
    K.lathe([(0, 0), (2.0, 0), (2.0, 0.5), (0.4, 0.8), (0, 0.8)], (-45.5, 0, 14.5), M('marble_w', 0xe8e4e0, tex='marble', tile=3, rough=0.2), seg=24, col=None)
    K.tube([(-45.5, 0.8, 14.5), (-45.0, 14, 13.5), (-40, 21, 8), (-32, 19.5, 2), (-30.5, 17.5, 0.5)], 0.18, CHROME)
    K.lathe([(0.3, 0), (2.4, -1.6), (2.5, -1.9), (0.3, 0.1)], (-30.5, 17.6, 0.5), BLKM, seg=24, col=None)
    K.lathe([(0, 0), (0.55, 0.1), (0.5, 0.5), (0, 0.6)], (-30.5, 16.2, 0.5), GLOW, seg=12, col=None)
    K.col_cyl((-45.5, 0, 14.5), 0.5, 15)
    plant((-46.5, 0, -22.5), 2.2, 3.2, 10, 5.5)
    plant((-6.5, 0, -25.0), 1.4, 2.0, 7, 3.0, kind='snake')
    # record player on a sideboard by the south wall
    slab((-28, 0.5, 15.5), (-12, 6.0, 19.6), WOOD_D, bevel=0.15)
    K.col_box((-28, 0, 15.5), (-12, 6.0, 19.6))
    for k in range(4):
        slab((-27.6 + k * 3.9, 1.0, 15.4), (-24.0 + k * 3.9, 5.5, 15.55), M('cab_front', 0x2a1c16), bevel=0.05)
    slab((-26, 6.0, 15.8), (-20, 6.8, 19.2), APPL, bevel=0.15)
    K.cyl(2.3, 0.12, (-23.3, 6.8, 17.5), INK, seg=32, col=None)
    K.cyl(0.8, 0.14, (-23.3, 6.8, 17.5), RED, seg=20, col=None)
    K.tube([(-20.6, 7.2, 18.8), (-20.8, 7.4, 17.0), (-22.0, 7.1, 16.5)], 0.07, CHROME)
    # vinyl sleeves in a crate
    for k in range(9):
        K.box((0.1, 3.0, 3.0), (-17.5 + k * 0.32, 6.0 + 1.5, 17.5), R.choice([P_VINYL, INK, RED, PURPLE]), bevel=0.02, col=None, yaw=0.0)
    mbox((3.6, 1.6, 3.6), (-16.2, 6.0, 17.6), word='VINYL', col=None, flaps=True, sides=('-z',))
    # vinyl covers on the wall above (one square tile of the vinyl texture = four covers)
    slab((-24.2, 9.8, 19.75), (-15.8, 18.2, 19.95), INK, bevel=0.1)
    K.plane((8, 8), (-20, 14, 19.7), P_VINYL, pitch=-90, yaw=PI)
    # unpacked moving boxes, one open with a lamp sticking out
    mbox((5.0, 4.0, 4.0), (-44.5, 0, -25.0), word='LIVING RM', col='box', sides=('+z', '+x'))
    mbox((4.0, 3.2, 3.6), (-44.5, 4.0, -25.3), word='CANDLES', col='box', sides=('+x',), fragile=True)
    mbox((4.6, 3.6, 4.6), (-8.0, 0, 17.0), word='BOOKS', col='box', flaps=True, sides=('-z', '-x'))
    for k in range(5):
        K.box((0.6, 2.2, 3.2), (-9.4 + k * 0.7, 3.6 + 0.8, 17.0), R.choice(book_mats()), bevel=0.05, col=None, yaw=0.1 * (k - 2))
    # Nico's bass guitar leaning on the wall
    gb = M('guitar', 0x101014, rough=0.2, clearcoat=1.0)
    body = vshape([(math.cos(a / 20 * 2 * PI) * (1.6 + 0.35 * math.cos(a / 20 * 4 * PI)), 2.0 + math.sin(a / 20 * 2 * PI) * 2.1) for a in range(20)], -0.3, 0.3, gb, bevel=0.15)
    neck = K.box((0.5, 9.0, 0.35), (0, 8.5, 0), WOOD_D, bevel=0.06, col=None)
    head = K.box((0.9, 1.6, 0.3), (0, 13.6, 0), gb, bevel=0.1, col=None)
    strings = K.box((0.3, 11.0, 0.05), (0, 7.8, 0.3), CHROME, bevel=0, col=None)
    gt = K.join([body, neck, head, strings])
    tilt(gt, (0, 0, 0), rx=-0.16)
    gt.location = B((-3.0 - 2.5, 0, 18.6))
    gt.rotation_euler = (0, 0, PI)
    K._apply(gt)
    K.col_box((-7.5, 0, 17.6), (-3.5, 4.0, 19.8))
    poster(-44, 9, 19.94, 6, P_MOVIE, face='-z')


# ====================================================================== KITCHEN (floor is lava)
def kitchen():
    # --- the bar / peninsula (living side is the cabinet back, kitchen side has doors)
    slab((-2.7, 0, -28), (2.7, 8.6, 20), CAB, bevel=0.1)
    slab((-3.3, 8.6, -28), (3.3, 9.0, 20), COUNTER, bevel=0.06)
    K.col_box((-3.3, 0, -28), (3.3, 9.0, 20))
    for k in range(8):
        zz = -27 + k * 6
        slab((2.68, 0.8, zz + 0.1), (2.85, 8.2, zz + 5.8), CAB, bevel=0.08)
        K.box((0.2, 0.25, 2.0), (2.95, 7.4, zz + 3.0), BRASS, bevel=0.08, col=None)
        slab((-2.85, 0.8, zz + 0.1), (-2.68, 8.2, zz + 5.8), CAB, bevel=0.08)
    slab((-2.7, 0, -28), (2.7, 0.8, 20), INK, bevel=0.02)                     # kick plate
    K.marker('cp_bar', (0, 9.0, 13.0))
    # bar stools (living side)
    for zz in (-14, -4):
        K.cyl(1.6, 0.6, (-5.6, 6.4, zz), VELVET, seg=20, col=None)
        K.cyl(0.18, 6.4, (-5.6, 0, zz), CHROME, seg=10, col=None)
        K.torus(1.0, 0.1, (-5.6, 2.6, zz), CHROME, seg=20, seg2=6)
        K.cyl(1.2, 0.2, (-5.6, 0, zz), CHROME, seg=20, col=None)
        K.col_cyl((-5.6, 0, zz), 1.6, 7.0)
    # bar clutter: fruit bowl, wine bottle, bread board, cookbooks, pepper mill, a plant
    K.lathe([(0, 0), (1.0, 0), (2.2, 0.8), (2.4, 1.3), (2.2, 1.3), (1.1, 0.4), (0, 0.4)], (0, 9.0, -6), WHITE, seg=28, col=None)
    K.col_cyl((0, 9.0, -6), 2.3, 1.3)
    for k in range(6):
        a = k / 6 * 2 * PI
        K.sphere(0.75, (math.cos(a) * 1.2, 10.3, -6 + math.sin(a) * 1.2), FRUIT_R if k % 2 else FRUIT_O, seg=14)
    K.tube([(-1.5, 10.6, -5.0), (-0.2, 11.4, -4.6), (1.4, 10.9, -4.2)], 0.32, YELLOW)    # a banana
    bottle((0.8, 9.0, 4.0), 0.48, 3.4, M('wine', 0x2a0a12, rough=0.1, clearcoat=1.0), RED, PAPER)
    K.col_cyl((0.8, 9.0, 4.0), 0.5, 3.2)
    slab((-2.0, 9.0, -17.5), (2.0, 9.3, -12.0), WOOD_L, bevel=0.1, col='box')
    K.lathe([(0, 0), (1.1, 0.05), (1.3, 0.8), (1.0, 1.4), (0, 1.5)], (0, 9.3, -14.8), M('bread', 0xb07a3a, tex='bread_crust', tile=1.5, rough=0.8), seg=16, col=None)
    K.col_box((-1.3, 9.3, -16.3), (1.3, 10.6, -13.3))
    book_stack((-1.2, 9.0, -22.5), 3, 2.0, 2.6, 0.4)
    K.lathe([(0, 0), (0.5, 0), (0.4, 0.4), (0.45, 1.8), (0.3, 2.3), (0.1, 2.5), (0, 2.5)], (1.6, 9.0, 9), WOOD_D, seg=14, col=None)
    K.col_cyl((1.6, 9.0, 9), 0.5, 2.5)
    plant((-1.0, 9.0, 16.5), 1.0, 1.4, 6, 2.0, m_pot=TERRA, kind='snake')
    K.marker('robot_bar', (0, 9.0, -10))

    # --- north counter run: kettle, the hob (3 plates + 2 trivets), utensils, coffee machine
    slab((3.0, 0.8, -28), (29.0, 8.6, -22.4), CAB, bevel=0.1)
    slab((3.0, 8.6, -28), (29.0, 9.0, -21.8), COUNTER, bevel=0.06)
    slab((3.0, 0, -28), (29.0, 0.8, -22.6), INK, bevel=0.02)
    K.col_box((3.0, 0, -28), (29.0, 9.0, -21.8))
    for k in range(5):
        xx = 3.2 + k * 5
        slab((xx, 0.9, -22.45), (xx + 4.8, 8.3, -22.3), CAB, bevel=0.08)
        K.box((2.0, 0.25, 0.2), (xx + 2.4, 7.6, -22.2), BRASS, bevel=0.08, col=None)
    # upper cabinets + range hood
    slab((3.0, 14.5, -28), (28.0, 21.5, -24.6), CAB, bevel=0.12)
    for k in range(5):
        xx = 3.2 + k * 5
        slab((xx, 14.7, -24.65), (xx + 4.8, 21.3, -24.45), CAB, bevel=0.1)
        K.box((0.25, 1.6, 0.2), (xx + 4.2, 15.6, -24.35), BRASS, bevel=0.08, col=None)
    # kettle
    K.lathe([(0, 0), (1.1, 0), (1.25, 0.3), (1.25, 1.6), (0.9, 2.2), (0.3, 2.4), (0, 2.4)], (5.8, 9.0, -26.6), APPL, seg=24, col=None)
    K.tube([(5.0, 11.2, -26.6), (4.2, 11.6, -26.6), (4.0, 10.6, -26.6)], 0.14, CHROME)
    K.tube([(6.9, 9.8, -26.6), (7.6, 10.6, -26.6), (8.0, 10.9, -26.6)], 0.18, APPL)
    K.col_cyl((5.8, 9.0, -26.6), 1.25, 2.4)
    # the hob: black glass, three plates, two cork trivets between them
    slab((9.6, 8.95, -27.6), (20.9, 9.08, -22.4), APPL, bevel=0.05)
    plates = (11.25, 15.25, 19.25)
    for i, px in enumerate(plates):
        ring = []
        ring.append(K.cyl(1.25, 0.03, (px, 9.07, -25.0), M('hob_plate', 0x3a0c08, emit=0xff3a10, emit_strength=0.0, rough=0.2), seg=32, col=None, bevel=0))
        for rr_ in (0.5, 0.9):
            ring.append(K.torus(rr_, 0.04, (px, 9.11, -25.0), M('hob_ring', 0x3a0c08, emit=0xff5020, emit_strength=0.0, rough=0.2), seg=28, seg2=4))
        K.join(ring, dyn='PLATE%d' % (i + 1))
        K.marker('plate%d' % (i + 1), (px, 9.0, -25.0))
    for i, tx in enumerate((13.25, 17.25)):
        K.cyl(0.75, 0.3, (tx, 9.05, -25.0), M('cork', 0xb08a5a, tex='bread_crumb', tile=0.8, rough=0.95), seg=20, col=None)
        K.col_box((tx - 0.6, 9.0, -25.6), (tx + 0.6, 9.35, -24.4))
    # knobs on the counter front
    for k in range(4):
        K.cyl(0.35, 0.3, (11 + k * 2.8, 7.5, -21.6), CHROME, axis='z', seg=14, col=None)
    # range hood above the hob
    K.lathe([(5.5, 0), (5.6, 0.4), (1.6, 3.4), (1.6, 7.6)], (15.25, 14.0, -25.4), BLKM, seg=4, col=None)
    K.box((10, 0.2, 4.8), (15.25, 14.0, -25.4), GLOW_C, bevel=0.05, col=None)
    # spice jars at the back of the hob counter (block the back strip)
    for k in range(6):
        bottle((10.0 + k * 2.0, 9.0, -27.5), 0.35, 1.4 + (k % 3) * 0.3, GLASS, BLKM, M('spice' + str(k % 3), (0xa03020, 0x5a7a2a, 0xd8a030)[k % 3], rough=0.9))
    K.col_box((9.6, 9.0, -28.0), (21.0, 11.0, -27.05))
    # utensil crock, coffee machine, a toaster at the counter end
    K.lathe([(0, 0), (0.9, 0), (1.0, 2.0), (0, 2.0)], (22.5, 9.0, -26.5), M('crock', 0xd8d2c4, rough=0.3, clearcoat=0.5), seg=18, col=None)
    for k in range(4):
        a = k * PI / 2 + 0.3
        K.tube([(22.5 + math.cos(a) * 0.3, 9.6, -26.5 + math.sin(a) * 0.3), (22.5 + math.cos(a) * 0.9, 13.4, -26.5 + math.sin(a) * 0.9)], 0.1, WOOD_L if k % 2 else BLKM)
    K.col_cyl((22.5, 9.0, -26.5), 1.0, 2.0)
    slab((24.2, 9.0, -27.8), (27.8, 13.8, -24.0), APPL, bevel=0.3)
    K.box((2.4, 1.6, 0.3), (26.0, 12.6, -23.9), CHROME, bevel=0.1, col=None)
    mug((26.0, 9.0, -23.0), 0.45, 0.9, WHITE)
    K.col_box((24.2, 9.0, -27.8), (27.8, 13.8, -24.0))
    K.marker('counter_end', (27.0, 9.0, -23.0))

    # --- the bathroom door (dyn, hinge at x=38.8), handle and apron hook on the kitchen side
    dm = M('door_black', 0x1c1a20, tex='wood_grain', tile=4, rough=0.45, clearcoat=0.3)
    d = []
    d.append(K.slab((30.2, 0.1, -29.2), (38.8, 20.9, -28.8), dm, col=None, bevel=0.1))
    for (y0, y1) in ((1.5, 9.0), (11.5, 19.5)):
        d.append(K.slab((31.2, y0, -28.85), (37.8, y1, -28.72), dm, col=None, bevel=0.15))
    # keyhole plate (below the handle)
    d.append(K.box((0.8, 2.6, 0.12), (31.8, 9.9, -28.7), BRASS, bevel=0.06, col=None))
    d.append(K.box((0.22, 0.6, 0.14), (31.8, 9.4, -28.66), INK, bevel=0.05, col=None))
    # apron hook + apron ("KISS THE COOK (IN BLACK)")
    d.append(K.box((1.2, 0.4, 1.2), (36.4, 10.5, -28.1), BRASS, bevel=0.12, col=None))
    d.append(K.box((0.5, 1.0, 0.3), (36.4, 11.0, -28.6), BRASS, bevel=0.1, col=None))
    apron = M('apron', 0x1a1a1e, tex='fabric', tile=1.5, rough=0.9)
    d.append(vshape([(-1.3, 0), (1.3, 0), (1.5, 4.6), (2.4, 6.0), (2.2, 6.6), (1.0, 7.0), (0.8, 8.6), (-0.8, 8.6), (-1.0, 7.0), (-2.2, 6.6), (-2.4, 6.0), (-1.5, 4.6)],
                     -28.55, -28.35, apron, bevel=0.06))
    ob = d[-1]
    ob.location = B((36.4, 1.4, 0))
    K._apply(ob)
    d.append(label('KISS THE COOK', (36.4, 6.8, -28.32), 0.42, M('apron_txt', 0xe8e0d0, rough=0.8), depth=0.02))
    d.append(label('(in black)', (36.4, 6.1, -28.32), 0.3, M('apron_txt', 0xe8e0d0), depth=0.02))
    # bathroom side: a towel hook and a little "WC" plaque
    d.append(label('BATH', (34.5, 15.6, -29.25), 0.9, BRASS, yaw=PI, depth=0.06))
    door = K.join(d, dyn='DOOR_bath')
    K.origin_to(door, (38.8, 0, -29.0))
    # handle (dyn): rosette + lever pointing toward the hinge
    h = []
    h.append(K.cyl(0.45, 0.25, (31.8, 10.5, -28.7), BRASS, axis='z', seg=16, col=None))
    h.append(K.cyl(0.2, 0.7, (31.8, 10.5, -28.35), BRASS, axis='z', seg=10, col=None))
    h.append(K.box((1.7, 0.42, 0.62), (32.55, 10.5, -28.1), BRASS, bevel=0.18, col=None))
    hd = K.join(h, dyn='HANDLE_bath')
    K.origin_to(hd, (31.8, 10.5, -28.6))
    K.marker('handle_bath', (32.4, 10.72, -28.2))
    K.marker('keyhole', (31.8, 9.6, -28.4))
    K.marker('apron_hook', (36.4, 10.7, -28.1))

    # --- corner + east counter: sink (sponge raft) under the window, microwave (photo inside), fridge (code)
    def east_counter(z0, z1):
        slab((39.0, 0.8, z0), (45.0, 8.6, z1), CAB, bevel=0.1)
        slab((38.4, 8.6, z0), (45.0, 9.0, z1), COUNTER, bevel=0.06)
        slab((39.2, 0, z0), (45.0, 0.8, z1), INK, bevel=0.02)
        K.col_box((38.4, 0, z0), (45.0, 9.0, z1))
        n = max(1, int((z1 - z0) / 5))
        for k in range(n):
            za = z0 + 0.2 + k * (z1 - z0) / n
            zb = za + (z1 - z0) / n - 0.4
            slab((38.85, 0.9, za), (39.0, 8.3, zb), CAB, bevel=0.08)
            K.box((0.2, 0.25, 2.0), (38.75, 7.6, (za + zb) / 2), BRASS, bevel=0.08, col=None)

    east_counter(-28, -20)
    east_counter(-12, 12)
    # sink: steel basin through the counter, water at 7.0 (kill), a floating sponge (dyn)
    steel = M('steel', 0xbcc0c6, tex='metal', tile=2, rough=0.25, metal=1.0)
    slab((39.0, 0.8, -20), (45.0, 5.5, -12), CAB, bevel=0.08)
    slab((38.4, 5.0, -20.2), (45.0, 5.5, -11.8), steel, bevel=0.05)
    slab((38.4, 5.5, -20.2), (38.8, 9.0, -11.8), steel, bevel=0.05)
    slab((44.6, 5.5, -20.2), (45.0, 9.0, -11.8), steel, bevel=0.05)
    slab((38.4, 5.5, -20.2), (45.0, 9.0, -19.8), steel, bevel=0.05)
    slab((38.4, 5.5, -12.2), (45.0, 9.0, -11.8), steel, bevel=0.05)
    K.plane((6.0, 8.0), (41.7, 7.0, -16), WATER)
    K.col_box((38.4, 5.5, -20), (45.0, 7.0, -12), kill=1, cam=0)
    # floating plates & bubbles in the sink
    K.cyl(1.4, 0.15, (43.2, 6.95, -13.6), WHITE, seg=24, col=None)
    for k in range(8):
        K.sphere(R.uniform(0.15, 0.4), (R.uniform(39.2, 44.4), 7.05, R.uniform(-19.6, -12.4)), M('foam', 0xf8f8fa, rough=0.2, alpha=0.8), seg=8, scale=(1, 0.6, 1))
    sp = []
    sp.append(K.box((3.0, 0.75, 2.0), (0, 0.38, 0), YELLOW, bevel=0.25, col=None))
    sp.append(K.box((3.0, 0.4, 2.0), (0, 0.95, 0), M('scrub', 0x2a6a3a, tex='carpet', tile=0.6, rough=1.0), bevel=0.12, col=None))
    spo = K.join(sp, dyn='SPONGE')
    spo.location = B((42.0, 6.8, -18.0))
    K.marker('sponge_a', (42.0, 6.8, -18.6))
    K.marker('sponge_b', (42.0, 6.8, -13.4))
    # gooseneck faucet at the back
    K.cyl(0.5, 0.4, (44.2, 9.0, -16), CHROME, seg=16, col=None)
    K.tube([(44.2, 9.2, -16), (44.2, 13.5, -16), (43.6, 14.6, -16), (42.4, 14.0, -16), (42.2, 12.6, -16)], 0.24, CHROME)
    K.col_cyl((44.2, 9.0, -16), 0.5, 5.0, cam=0)
    # window sill: three black candles (the code clue), two little plants, a gecko figurine
    for k, zz in enumerate((-19.5, -17.8, -12.6)):
        candle((44.4, 11.0, zz), 1.2 + 0.3 * k, 0.33)
    plant((44.2, 11.0, -15.2), 0.55, 0.9, 5, 1.2, m_pot=TERRA, col=False, kind='snake')
    plant((44.2, 11.0, -14.0), 0.5, 0.8, 5, 1.0, m_pot=POT, col=False)
    # microwave: shell + turntable inside, door (dyn) + its open button on the counter
    slab((41.0, 9.0, -6.4), (45.0, 9.4, 1.6), APPL, bevel=0.1)
    slab((41.0, 13.1, -6.4), (45.0, 13.5, 1.6), APPL, bevel=0.1)
    slab((44.6, 9.0, -6.4), (45.0, 13.5, 1.6), APPL, bevel=0.05)
    slab((41.0, 9.0, -6.4), (45.0, 13.5, -6.0), APPL, bevel=0.1)
    slab((41.0, 9.0, -0.9), (45.0, 13.5, 1.6), APPL, bevel=0.1)
    K.col_box((41.0, 13.1, -6.4), (45.0, 13.5, 1.6))
    K.col_box((44.6, 9.0, -6.4), (45.0, 13.5, 1.6))
    K.col_box((41.0, 9.0, -6.4), (45.0, 13.5, -6.0))
    K.col_box((41.0, 9.0, -0.9), (45.0, 13.5, 1.6))
    K.box((0.1, 3.6, 4.6), (44.5, 11.2, -3.45), M('mw_glow', 0xffe8b0, emit=0xffd890, emit_strength=1.5), bevel=0, col=None)
    K.cyl(1.9, 0.1, (43.0, 9.2, -3.45), GLASS, seg=28, col=None)
    K.col_cyl((43.0, 9.0, -3.45), 1.9, 0.32, spin=1.0)
    K.marker('photo3', (43.0, 10.4, -3.45))
    # control panel
    K.box((0.1, 1.0, 1.6), (40.95, 12.4, 0.35), SCREEN, bevel=0, col=None)
    label('12:00', (40.9, 12.4, 0.35), 0.4, M('led_green', 0x60ff90, emit=0x40ff70, emit_strength=3.0), yaw=-PI / 2, depth=0.01)
    for k in range(6):
        K.cyl(0.18, 0.08, (40.95, 10.0 + (k // 2) * 0.6, -0.1 + (k % 2) * 0.9), CHROME, axis='x', seg=8, col=None)
    md = []
    md.append(K.slab((40.6, 9.4, -6.0), (41.0, 13.1, -0.9), APPL, col=None, bevel=0.1))
    md.append(K.slab((40.55, 9.9, -5.4), (40.62, 12.6, -1.6), M('mw_window', 0x101418, rough=0.05, alpha=0.6), col=None, bevel=0.02))
    md.append(K.box((0.3, 2.6, 0.3), (40.4, 11.2, -1.3), CHROME, bevel=0.08, col=None))
    mwd = K.join(md, dyn='MW_door')
    K.origin_to(mwd, (40.8, 9.4, -6.0))
    # "OPEN" button on the counter in front of the panel (a big round sticker button)
    bt = []
    bt.append(K.cyl(0.75, 0.2, (39.8, 9.0, 0.4), M('btn_white', 0xf0ece4, rough=0.3, clearcoat=0.6), seg=24, col=None))
    bt.append(label('OPEN', (39.8, 9.22, 0.4), 0.32, INK, yaw=-PI / 2, upright=False, depth=0.02))
    K.join(bt, dyn='BTN_mw')
    K.marker('btn_mw', (39.8, 9.0, 0.4))
    # toaster on the east counter
    slab((42.0, 9.0, 4.0), (44.6, 11.8, 8.0), CHROME, bevel=0.5)
    for zz in (5.2, 6.8):
        K.box((1.6, 0.1, 0.4), (43.3, 11.85, zz), INK, bevel=0.02, col=None)
    K.col_box((42.0, 9.0, 4.0), (44.6, 11.8, 8.0))
    # upper cabinets on the east wall (left/right of the window)
    for (z0, z1) in ((-28, -22), (-10, 4)):
        slab((41.4, 14.5, z0), (45.0, 21.5, z1), CAB, bevel=0.12)
        slab((41.25, 14.7, z0 + 0.2), (41.45, 21.3, z1 - 0.2), CAB, bevel=0.1)
    # --- the fridge: retro black, rounded, chrome handle; front faces -z, hinge on the west side
    fx0, fx1, fz0, fz1 = 37.6, 45.0, 13.2, 20.0
    slab((fx0, 0, fz0), (fx0 + 0.6, 18.5, fz1), APPL, bevel=0.5)      # west side
    slab((fx1 - 0.6, 0, fz0), (fx1, 18.5, fz1), APPL, bevel=0.5)      # east side
    slab((fx0, 17.9, fz0), (fx1, 18.8, fz1), APPL, bevel=0.6)         # top
    slab((fx0, 0, fz1 - 0.6), (fx1, 18.5, fz1), APPL, bevel=0.3)      # back
    slab((fx0, 0, fz0), (fx1, 1.5, fz1), APPL, bevel=0.3)             # bottom
    slab((fx0 + 0.6, 1.5, fz0 + 0.3), (fx1 - 0.6, 17.9, fz1 - 0.6), M('fridge_in', 0xeef2f4, rough=0.3), bevel=0.2)  # liner (back)
    K.col_box((fx0, 0, fz0), (fx0 + 0.7, 18.5, fz1))
    K.col_box((fx1 - 0.7, 0, fz0), (fx1, 18.5, fz1))
    K.col_box((fx0, 17.9, fz0), (fx1, 18.8, fz1))
    K.col_box((fx0, 0, fz1 - 0.7), (fx1, 18.5, fz1))
    K.col_box((fx0, 0, fz0), (fx1, 1.5, fz1))
    # interior light strip
    K.box((5.0, 0.15, 0.4), (41.3, 17.75, 14.2), GLOW_C, bevel=0, col=None)
    # crisper drawers (bottom)
    for xx in (39.6, 43.0):
        slab((xx - 1.5, 1.5, 13.6), (xx + 1.5, 5.4, 19.2), M('drawer', 0xd8f0f0, rough=0.05, alpha=0.45), bevel=0.15)
        for k in range(3):
            K.sphere(0.8, (xx + R.uniform(-0.6, 0.6), 2.4, 15 + k * 1.4), LEAF_L if k % 2 else FRUIT_R, seg=12)
    K.col_box((38.2, 1.5, 13.3), (44.4, 5.4, 19.4))
    # glass shelves: A at 9.0 (entry, flush with the counter), B at 13.0 (front gap 1.4 to jump through)
    slab((38.2, 8.75, 13.3), (44.4, 9.0, 19.4), GLASS, bevel=0.03)
    K.col_box((38.2, 8.75, 13.3), (44.4, 9.0, 19.4))
    slab((38.2, 12.75, 14.7), (44.4, 13.0, 19.4), GLASS, bevel=0.03)
    K.col_box((38.2, 12.75, 14.7), (44.4, 13.0, 19.4))
    slab((38.2, 5.4, 13.3), (44.4, 5.6, 19.4), GLASS, bevel=0.03)
    # shelf A: jam jar under the gap (the step up), milk, cheese, leftovers labelled NICO
    K.lathe([(0, 0), (0.75, 0), (0.8, 1.6), (0.65, 1.75), (0.7, 2.0), (0, 2.0)], (40.6, 9.0, 14.0), M('jam', 0x7a1028, rough=0.1, clearcoat=1.0, alpha=0.9), seg=18, col=None)
    K.cyl(0.78, 0.3, (40.6, 10.9, 14.0), M('jam_lid', 0xd8c8a0, tex='checker', tile=0.4, rough=0.6), seg=18, col=None)
    K.col_cyl((40.6, 9.0, 14.0), 0.75, 2.2)
    slab((42.5, 9.0, 16.8), (44.2, 11.6, 18.8), M('milk', 0xf4f4f2, tex='paper', tile=2, rough=0.6), bevel=0.06)
    vshape([(42.5, 11.6), (44.2, 11.6), (43.35, 12.3)], 16.8, 18.8, M('milk', 0xf4f4f2), bevel=0.04)
    label('MILK', (43.35, 10.4, 16.78), 0.45, M('milk_blue', 0x2a5aa8, rough=0.6), yaw=PI, depth=0.02)
    K.col_box((42.5, 9.0, 16.8), (44.2, 12.3, 18.8))
    K.extrude([(38.8, 17.0), (41.2, 17.0), (41.2, 18.9)], 9.0, 1.0, M('cheese', 0xf0c040, tex='cheese', tile=1, rough=0.5), bevel=0.05, col='box')
    slab((38.6, 9.0, 15.0), (40.0, 10.2, 16.4), M('box_lid', 0x3a6ab8, rough=0.4, alpha=0.8), bevel=0.1, col='box')
    label('NICO', (39.3, 9.7, 16.42), 0.3, INK, yaw=PI, depth=0.01)
    # shelf B: the ice cube with the door key (breakable), a pudding, eggs
    ic = []
    ic.append(K.box((1.7, 1.7, 1.7), (42.0, 13.0 + 0.85, 17.0), ICE, bevel=0.25, col=None, yaw=0.2))
    K.join(ic, dyn='BRK_ice')
    K.marker('doorkey', (42.0, 13.0, 17.0))
    K.lathe([(0, 0), (0.8, 0), (0.95, 1.2), (0, 1.2)], (39.4, 13.0, 18.0), M('pudding', 0x5a3020, rough=0.3), seg=18, col=None)
    slab((38.8, 13.0, 15.2), (41.4, 13.6, 16.6), M('eggbox', 0xc8b8a0, tex='cardboard', tile=1), bevel=0.06)
    for k in range(4):
        K.sphere(0.32, (39.2 + k * 0.6, 13.8, 15.9), M('egg', 0xf2e8d8, rough=0.5), seg=10, scale=(1, 1.3, 1))
    K.marker('fridge_in', (41.5, 9.0, 15.0))
    # the fridge door (dyn): front faces -z at z=13.2, hinge at x=37.6; magnets & note travel with it
    fd = []
    fd.append(K.slab((fx0, 1.5, 12.4), (fx1, 18.4, 13.2), APPL, col=None, bevel=0.55))
    fd.append(K.tube([(38.3, 3.0, 12.2), (38.0, 3.4, 11.6), (38.0, 15.6, 11.6), (38.3, 16.0, 12.2)], 0.25, CHROME))
    fd.append(label('KÜHLSCHRANK', (41.3, 17.3, 12.38), 0.5, CHROME, yaw=PI, depth=0.04))
    # door shelves on the inside (back face of the door)
    for yy in (4.0, 8.0, 12.0):
        fd.append(K.slab((38.4, yy, 13.2), (44.2, yy + 1.0, 13.9), M('door_bin', 0xd8eef0, rough=0.05, alpha=0.5), col=None, bevel=0.05))
    # the note (with the clue) + magnets
    fd.append(K.slab((39.9, 10.0, 12.32), (43.9, 14.6, 12.38), PAPER, col=None, bevel=0.0))
    fd.append(label('NEW FRIDGE PIN', (41.9, 14.0, 12.3), 0.32, RED, yaw=PI, depth=0.01))
    fd.append(label('1. candles on the sill', (41.9, 13.25, 12.3), 0.24, INK, yaw=PI, depth=0.01))
    fd.append(label('2. bats', (41.9, 12.6, 12.3), 0.24, INK, yaw=PI, depth=0.01))
    fd.append(label('3. hamsters', (41.9, 11.95, 12.3), 0.24, INK, yaw=PI, depth=0.01))
    fd.append(label('4. geckos', (41.9, 11.3, 12.3), 0.24, INK, yaw=PI, depth=0.01))
    fd.append(label('(count the magnets!) - E.', (41.9, 10.55, 12.3), 0.2, INK, yaw=PI, depth=0.01))
    fd.append(K.cyl(0.25, 0.2, (41.9, 14.5, 12.2), RED, axis='z', seg=12, col=None))

    def bat_magnet(x, y, z):
        return vshape([(0, 0.25), (-0.25, 0.45), (-0.65, 0.5), (-0.5, 0.3), (-0.75, 0.15), (-0.3, 0.1), (0, -0.2), (0.3, 0.1), (0.75, 0.15), (0.5, 0.3), (0.65, 0.5), (0.25, 0.45)],
                      0, 0.12, INK, bevel=0.03) if False else _bat(x, y, z)

    def _bat(x, y, z, m=INK, s=1.0):
        o = vshape([(px * s, py * s) for px, py in [(0, 0.25), (-0.25, 0.45), (-0.65, 0.5), (-0.5, 0.3), (-0.75, 0.15), (-0.3, 0.1), (0, -0.2), (0.3, 0.1), (0.75, 0.15), (0.5, 0.3), (0.65, 0.5), (0.25, 0.45)]],
                   -0.06, 0.06, m, bevel=0.03)
        o.location = B((x, y, z))
        K._apply(o)
        return o

    for (bx, by) in ((38.8, 16.2), (44.0, 9.0), (39.2, 6.0)):
        fd.append(_bat(bx, by, 12.3, INK, 1.1))
    # hamster magnet (Klopsi-ish) + two gecko magnets
    fd.append(K.sphere(0.55, (44.0, 15.6, 12.3), M('hamster', 0xd8a060, rough=0.7), seg=12, scale=(1.2, 1.0, 0.4)))
    fd.append(K.sphere(0.12, (43.8, 15.8, 12.08), INK, seg=6))
    fd.append(K.sphere(0.12, (44.2, 15.8, 12.08), INK, seg=6))
    gk = M('gecko', 0xe8c070, tex='zoo_gecko', tile=0.6, rough=0.5) if 'zoo_gecko' in __import__('textures').TEXTURES else M('gecko', 0xe8c070, rough=0.5)
    for (gx, gy, rot) in ((39.0, 8.0, 0.4), (43.4, 5.2, -0.3)):
        g = vshape([(0, 0.9), (0.18, 0.7), (0.22, 0.2), (0.45, 0.3), (0.5, 0.15), (0.2, 0.0), (0.18, -0.5), (0.4, -0.55), (0.42, -0.7), (0.12, -0.7), (0.05, -1.4), (-0.05, -1.4), (-0.12, -0.7), (-0.42, -0.7), (-0.4, -0.55), (-0.18, -0.5), (-0.2, 0.0), (-0.5, 0.15), (-0.45, 0.3), (-0.22, 0.2), (-0.18, 0.7)],
                   -0.06, 0.06, gk, bevel=0.03)
        tilt(g, (0, 0, 0), rz=rot)
        g.location = B((gx, gy, 12.3))
        K._apply(g)
        fd.append(g)
    fdoor = K.join(fd, dyn='FRIDGE_door')
    K.origin_to(fdoor, (fx0, 0, 12.8))
    # two bat magnets only Eileen notices (dyn, hidden): under the handle and on the top edge
    _bat(38.6, 11.0, 12.3, INK, 0.9).name = 'tmp'
    K.join([bpy.data.objects['tmp']], dyn='HIDE_bat1')
    _bat(40.6, 17.6, 12.3, INK, 0.9).name = 'tmp2'
    K.join([bpy.data.objects['tmp2']], dyn='HIDE_bat2')
    K.marker('keypad', (42.0, 9.0, 11.0))
    # keypad on the door's front (part of the door) — a little smart display
    kp = []
    kp.append(K.slab((44.0, 9.6, 12.25), (44.9, 11.4, 12.4), INK, col=None, bevel=0.05))
    kp.append(K.box((0.6, 0.35, 0.05), (44.45, 11.0, 12.22), GLOW_C, bevel=0, col=None))
    for k in range(9):
        kp.append(K.box((0.15, 0.15, 0.05), (44.25 + (k % 3) * 0.2, 10.6 - (k // 3) * 0.25, 12.22), CHROME, bevel=0, col=None))
    kpo = K.join(kp)
    bpy.context.view_layer.objects.active = fdoor
    for x in bpy.context.selected_objects:
        x.select_set(False)
    kpo.select_set(True)
    fdoor.select_set(True)
    if kpo in K._statics:
        K._statics.remove(kpo)
    bpy.ops.object.join()



def tub_shell(outer, inner, y0, y1, yin, m_out, m_in):
    """A hollow tub: outer wall + rim (m_out), inner wall + floor (m_in). outer/inner: rings [(x, z)] of equal length."""
    n = len(outer)
    bm = bmesh.new()
    ob = [bm.verts.new(B((x, y0, z))) for (x, z) in outer]
    ot = [bm.verts.new(B((x, y1, z))) for (x, z) in outer]
    it = [bm.verts.new(B((x, y1, z))) for (x, z) in inner]
    ib = [bm.verts.new(B((x, yin, z))) for (x, z) in inner]
    inner_faces = []
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((ob[i], ob[j], ot[j], ot[i]))
        bm.faces.new((ot[i], ot[j], it[j], it[i]))
        inner_faces.append(bm.faces.new((it[i], it[j], ib[j], ib[i])))
    inner_faces.append(bm.faces.new(ib))
    bm.faces.new(list(reversed(ob)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in inner_faces:
        f.material_index = 1
    me = bpy.data.meshes.new(K._name('tub'))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(me.name, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m_out)
    o.data.materials.append(m_in)
    K._bevel(o, 0.0, 1)
    K._apply(o)
    for p in o.data.polygons:
        p.use_smooth = True
    K.world_uv(o)
    K._statics.append(o)
    return o


# ====================================================================== BATHROOM
def bathroom():
    K.marker('cp_bath', (34.5, 0, -34.5))
    # bath mat
    slab((31.5, 0, -37.5), (37.5, 0.15, -32.5), M('bathmat', 0x3a3040, tex='carpet', tile=1, rough=1.0), bevel=0.1)
    # --- the clawfoot tub (black outside, white inside), water at 4.8 (kill)
    tx0, tx1, tz0, tz1 = 13.0, 34.0, -61.6, -53.4
    tub_shell(rrect(tx1 - tx0, tz1 - tz0, 3.6, 6, (tx0 + tx1) / 2, (tz0 + tz1) / 2),
              rrect(tx1 - tx0 - 1.2, tz1 - tz0 - 1.2, 3.0, 6, (tx0 + tx1) / 2, (tz0 + tz1) / 2), 2.0, 5.5, 2.6,
              M('tub_black', 0x141418, rough=0.15, clearcoat=1.0), WHITE)
    rim = [(p, 5.5, q) for (p, q) in rrect(tx1 - tx0 - 0.6, tz1 - tz0 - 0.6, 3.3, 6, (tx0 + tx1) / 2, (tz0 + tz1) / 2)]
    K.tube(rim + [rim[0]], 0.45, WHITE, seg=10)
    K.extrude([(p, q) for (p, q) in reversed(rrect(tx1 - tx0 - 1.3, tz1 - tz0 - 1.3, 3.0, 6, (tx0 + tx1) / 2, (tz0 + tz1) / 2))], 4.75, 0.05, WATER, bevel=0, col=None)
    # gold claw feet
    for (fx, fz) in ((tx0 + 2.5, tz0 + 1.2), (tx0 + 2.5, tz1 - 1.2), (tx1 - 2.5, tz0 + 1.2), (tx1 - 2.5, tz1 - 1.2)):
        K.lathe([(0.7, 0), (0.9, 0.2), (0.5, 0.9), (0.8, 1.6), (1.0, 2.2)], (fx, 0, fz), BRASS, seg=12, col=None)
        for k in range(3):
            a = k * 2 * PI / 3
            K.sphere(0.32, (fx + math.cos(a) * 0.7, 0.2, fz + math.sin(a) * 0.7), BRASS, seg=8)
    # foam / bubbles on the water, the fallen vent grille, a black goth duck in the corner
    for k in range(14):
        K.sphere(R.uniform(0.3, 0.9), (R.uniform(14.5, 32.5), 4.85, R.uniform(-60.4, -54.6)), M('foam', 0xf8f8fa), seg=10, scale=(1, 0.5, 1))
    gr = M('grille', 0xd8dade, rough=0.3, metal=0.8)
    slab((25, 4.6, -60.5), (29.2, 4.75, -58.6), gr, bevel=0.03)
    # tub colliders: the rounded ends are solid perches, the long rims are round and slippery (no collider)
    K.col_box((tx0, 0, tz0), (tx1, 2.0, tz1))
    K.col_box((tx0, 2.0, tz0), (tx0 + 0.9, 5.9, tz1))
    K.col_box((tx1 - 0.9, 2.0, tz0), (tx1, 5.9, tz1))
    K.col_box((tx0, 2.0, tz0), (tx1, 4.6, tz0 + 0.5))
    K.col_box((tx0, 2.0, tz1 - 0.5), (tx1, 4.6, tz1))
    K.col_box((tx0 + 0.9, 2.0, tz0 + 0.5), (tx1 - 0.9, 4.8, tz1 - 0.5), kill=1, cam=0)
    K.col_box((tx0, 4.6, tz0 - 0.2), (tx1, 5.95, tz0 + 0.5), kill=1, cam=0)   # long rims: you slip in
    K.col_box((tx0, 4.6, tz1 - 0.5), (tx1, 5.95, tz1 + 0.2), kill=1, cam=0)
    # rubber duck (dyn) — the raft: flat back to stand on, head at the front (west)
    d = []
    d.append(K.sphere(1.5, (0, 0.45, 0), YELLOW, seg=20, scale=(1.0, 0.55, 0.85)))
    d.append(K.box((2.4, 0.3, 1.9), (0.25, 0.75, 0), YELLOW, bevel=0.14, col=None))
    d.append(K.sphere(0.9, (-1.15, 1.75, 0), YELLOW, seg=18))
    d.append(K.sphere(0.5, (0.95, 1.0, 0), YELLOW, seg=12, scale=(1.4, 0.7, 1.0)))       # tail
    beak = vshape([(-1.9, 1.55), (-2.65, 1.62), (-2.55, 1.82), (-1.9, 1.95)], -0.38, 0.38, ORANGE, bevel=0.12)
    d.append(beak)
    for s in (-1, 1):
        d.append(K.sphere(0.22, (-1.75, 2.05, s * 0.5), EYE, seg=10))
        d.append(K.sphere(0.12, (-1.92, 2.08, s * 0.56), INK, seg=8))
        d.append(K.sphere(0.6, (-0.1, 0.85, s * 1.15), YELLOW, seg=12, scale=(1.4, 0.6, 0.5)))  # wings
    duck = K.join(d, dyn='DUCK')
    duck.location = B((31.0, 4.4, -57.5))
    K.marker('duck_rest', (31.0, 4.4, -57.5))
    K.marker('duck_end', (16.5, 4.4, -57.5))
    K.marker('vent_mouth', (21.0, 9.8, -61.0))
    # freestanding tub filler with a dripping spout over x=28.5
    K.lathe([(1.0, 0), (1.1, 0.3), (0.35, 0.6), (0.3, 9.0)], (35.6, 0, -58.6), BRASS, seg=16, col=None)
    K.col_cyl((35.6, 0, -58.6), 0.5, 9.0)
    K.tube([(35.6, 9.0, -58.6), (35.4, 10.2, -58.4), (33.5, 10.6, -58.0), (30.0, 9.6, -57.8), (28.6, 8.6, -57.8), (28.5, 8.0, -57.8)], 0.3, BRASS)
    for (kx, kz) in ((35.6, -57.6), (35.6, -59.6)):
        K.cyl(0.25, 0.8, (kx, 7.2, kz), BRASS, axis='x', seg=10, col=None)
        K.lathe([(0, 0), (0.5, 0.0), (0.55, 0.3), (0, 0.5)], (kx - 0.7, 6.95, kz), WHITE, seg=10, col=None)
    K.marker('drip', (28.5, 7.9, -57.8))
    dr = K.lathe([(0, 0), (0.18, 0.12), (0.22, 0.32), (0.08, 0.55), (0, 0.7)], (0, 0, 0), M('drop', 0xbfe0ff, rough=0.02, alpha=0.7, emit=0x2a4a6a, emit_strength=0.6), seg=10, col=None, dyn='DROP')
    dr.location = B((28.5, -200, -57.8))
    # --- route up: step stool (1.2, 2.4) -> laundry basket (4.0) -> bath stool (5.6) with the tap button
    stool = M('stool_white', 0xe8e4dc, rough=0.4)
    slab((34.0, 0, -46.5), (39.0, 1.2, -45.0), stool, col='box', bevel=0.1)
    slab((34.0, 0, -49.0), (39.0, 2.4, -46.5), stool, col='box', bevel=0.1)
    for k, zz in enumerate((-47.5, -45.6)):
        K.box((2.0, 0.05, 0.6), (36.5, 1.2 + k * 0 + (1.2 if k == 0 else 0) + 0.03, zz), M('grip', 0x3a3a40, rough=0.9), bevel=0, col=None)
    wick = M('wicker', 0x8a6a46, tex='bark', tile=1.0, rough=0.9)
    K.lathe([(0, 0), (2.1, 0), (2.4, 3.8), (2.5, 4.0), (0, 3.9)], (36.6, 0, -51.8), wick, seg=24, col=None)
    K.col_cyl((36.6, 0, -51.8), 2.4, 4.0)
    for k in range(3):
        K.sphere(1.0, (36.0 + k * 0.6, 4.0, -51.6 + (k - 1) * 0.6), R.choice([KNIT, PURPLE, M('towel', 0xd8d0c8, tex='carpet', tile=1)]), seg=10, scale=(1.2, 0.5, 1.0))
    slab((34.6, 5.0, -60.6), (38.6, 5.6, -55.0), WOOD_L, bevel=0.15)
    for (lx, lz) in ((35.0, -60.2), (35.0, -55.4), (38.2, -60.2), (38.2, -55.4)):
        K.box((0.4, 5.0, 0.4), (lx, 2.5, lz), WOOD_L, bevel=0.06, col=None)
    K.col_box((34.6, 0, -60.6), (38.6, 5.6, -55.0))
    # tap button ("HOT"): runs the tap for a while, the current carries the duck west
    bt = []
    bt.append(K.cyl(0.8, 0.25, (36.6, 5.6, -57.8), RED, seg=24, col=None))
    bt.append(label('HOT', (36.6, 5.87, -57.8), 0.36, EYE, yaw=-PI / 2, upright=False, depth=0.02))
    K.join(bt, dyn='BTN_tap')
    K.marker('btn_tap', (36.6, 5.6, -57.8))
    # bath caddy items on the stool: candles, a skull soap
    candle((35.3, 5.6, -55.8), 1.0, 0.28)
    candle((37.9, 5.6, -56.0), 1.4, 0.32)
    K.sphere(0.55, (37.8, 5.95, -60.0), SKIN, seg=12, scale=(1.0, 0.8, 1.2))
    # --- vanity (south wall) with vessel sink, mirror, toothbrush cup, Eileen's eyeliner, Nico's hair gel
    slab((13.0, 0.6, -36.0), (27.0, 8.1, -30.0), CAB, bevel=0.12)
    slab((12.8, 8.1, -36.3), (27.2, 8.5, -30.0), COUNTER, bevel=0.06)
    K.col_box((12.8, 0, -36.3), (27.2, 8.5, -30.0))
    K.lathe([(0, 0), (1.6, 0.1), (2.3, 1.2), (2.4, 1.6), (2.2, 1.6), (1.4, 0.4), (0, 0.4)], (18.5, 8.5, -33.0), WHITE, seg=28, col=None)
    K.tube([(18.5, 8.5, -30.6), (18.5, 11.5, -30.6), (18.5, 12.0, -31.6), (18.5, 11.2, -32.0)], 0.2, BRASS)
    vshape(arch(9.0, 11.0, 14, 20.0, 12.0), -30.0, -29.7, BRASS, bevel=0.2)
    vshape(arch(8.2, 10.2, 14, 20.0, 12.4), -29.75, -29.62, M('mirror', 0xb8c4cc, rough=0.02, metal=1.0), bevel=0.0)
    K.lathe([(0, 0), (0.5, 0), (0.55, 1.2), (0, 1.2)], (23.5, 8.5, -31.5), M('cup', 0x2a2a30, rough=0.2), seg=14, col=None)
    for k, c_ in enumerate((0x1a1a1e, 0x8a3ab8)):
        K.cyl(0.08, 2.0, (23.3 + k * 0.4, 9.2, -31.5), M('brush' + str(k), c_, rough=0.4), seg=6, col=None)
        K.box((0.25, 0.6, 0.2), (23.3 + k * 0.4, 11.3, -31.5), EYE, bevel=0.05, col=None)
    bottle((25.4, 8.5, -31.0), 0.45, 1.6, M('gel', 0x30a0ff, rough=0.1, alpha=0.8), INK, PAPER)
    K.cyl(0.12, 1.4, (14.6, 8.5, -32.0), INK, seg=8, col=None)
    K.lathe([(0, 0), (0.6, 0), (0.6, 0.9), (0.3, 1.3), (0, 1.3)], (15.6, 8.5, -31.2), M('perfume', 0x6a1a3a, rough=0.05, clearcoat=1, alpha=0.85), seg=16, col=None)
    # toilet (east wall) — lid closed, a tiny "LIFT" joke
    K.lathe([(0, 0), (1.4, 0), (1.6, 2.2), (2.1, 3.6), (2.2, 4.0), (0, 4.0)], (41.5, 0, -46.8), WHITE, seg=24, col=None)
    slab((39.2, 4.0, -49.0), (43.8, 4.3, -44.6), WHITE, bevel=0.3)
    slab((43.0, 3.6, -49.5), (45.0, 8.2, -44.1), WHITE, bevel=0.4)
    K.box((0.3, 0.3, 1.2), (43.1, 7.4, -46.8), CHROME, bevel=0.08, col=None)
    K.col_box((39.2, 0, -49.0), (45.0, 4.3, -44.6))
    K.col_box((43.0, 4.3, -49.5), (45.0, 8.2, -44.1))
    # toilet roll holder + rolls, towel radiator, washing machine with a round window
    for k in range(3):
        K.lathe([(0.5, 0), (1.15, 0), (1.15, 1.1), (0.5, 1.1)], (40.2 + k * 0.1, k * 1.1, -40.2), PAPER, seg=18, col=None, cap=True)
    K.col_box((39.0, 0, -41.4), (41.4, 3.3, -39.0))
    for k in range(9):
        K.cyl(0.18, 5.0, (44.4, 2.0 + k * 1.3, -37.5), CHROME, axis='z', seg=8, col=None)
    for zz in (-40.0, -35.0):
        K.cyl(0.25, 12.0, (44.4, 1.5, zz), CHROME, seg=10, col=None)
    slab((44.0, 6.0, -39.6), (44.3, 11.5, -35.4), M('towel', 0xd8d0c8, tex='carpet', tile=1), bevel=0.1)
    slab((39.0, 0, -62.0), (45.0, 8.5, -55.4), WHITE, bevel=0.4)
    K.col_box((39.0, 0, -62.0), (45.0, 8.5, -55.4))
    K.torus(1.7, 0.3, (41.7, 4.5, -55.35), CHROME, seg=28, seg2=8, axis='z')
    K.cyl(1.5, 0.12, (41.7, 4.5, -55.4), M('wm_glass', 0x203040, rough=0.05, alpha=0.7), axis='z', seg=28, col=None)
    K.box((4.0, 0.8, 0.1), (42.0, 7.7, -55.35), INK, bevel=0.05, col=None)
    K.cyl(0.4, 0.2, (40.0, 7.7, -55.3), CHROME, axis='z', seg=14, col=None)
    # plants, candles, a black shower curtain on a ring rail above the tub
    plant((14.8, 8.5, -35.0), 0.9, 1.2, 6, 1.6, m_pot=POT, col=False)
    cr = [(p, 20.5, q) for (p, q) in rrect(tx1 - tx0 + 0.4, tz1 - tz0 + 0.4, 3.8, 6, (tx0 + tx1) / 2, (tz0 + tz1) / 2)]
    K.tube(cr + [cr[0]], 0.15, BRASS, seg=8)
    K.cyl(0.12, 4.5, (23.5, 20.5, -61.9), BRASS, seg=6, col=None)
    curt = M('shower_curtain', 0x1a161e, tex='fabric', tile=2, rough=0.7)
    for k in range(9):
        K.cyl(0.4, 12.0, (12.9 + 0.0, 8.5, -61.0 + k * 0.85), curt, seg=8, col=None, bevel=0)
    K.col_box((12.0, 0, -61.6), (13.4, 20, -53.6))


# ====================================================================== BEDROOM (pets corner, gaming corner, bed)
def bedroom():
    K.marker('cp_bedroom', (4.0, 0, -45.5))
    K.marker('cp_vent', (7.0, 9.0, -58.0))
    # --- dresser under the tunnel mouth (Eileen drops onto it)
    slab((4.0, 0.6, -64.0), (10.0, 8.6, -50.6), WOOD_D, bevel=0.15)
    slab((3.8, 8.6, -64.2), (10.0, 9.0, -50.4), WOOD_D, bevel=0.08)
    K.col_box((3.8, 0, -64.2), (10.0, 9.0, -50.4))
    for k in range(3):
        for j in range(2):
            slab((3.85, 1.0 + k * 2.5, -63.6 + j * 6.0), (4.0, 3.2 + k * 2.5, -58.2 + j * 6.0), M('cab_front', 0x2a1c16), bevel=0.06)
            K.cyl(0.2, 0.3, (3.7, 2.1 + k * 2.5, -60.9 + j * 6.0), BRASS, axis='x', seg=10, col=None)
    # dresser top: jewellery box, perfume, a skull, black candles (south part, away from the tunnel)
    slab((5.0, 9.0, -55.4), (7.6, 10.4, -53.2), PURPLE, bevel=0.15)
    K.lathe([(0, 0), (0.7, 0), (0.7, 1.0), (0.3, 1.4), (0.35, 1.8), (0, 1.8)], (8.6, 9.0, -54.0), M('perfume', 0x6a1a3a), seg=14, col=None)
    candle((5.2, 9.0, -57.2), 1.6, 0.36)
    # bedroom-side handle (dyn) of the bathroom door + the door itself (dyn, hinge at z=-41.2)
    dm = M('door_black', 0x1c1a20)
    d = []
    d.append(K.slab((10.8, 0.1, -49.8), (11.2, 20.9, -41.2), dm, col=None, bevel=0.1))
    for (y0, y1) in ((1.5, 9.0), (11.5, 19.5)):
        d.append(K.slab((10.72, y0, -48.8), (10.85, y1, -42.2), dm, col=None, bevel=0.15))
        d.append(K.slab((11.15, y0, -48.8), (11.28, y1, -42.2), dm, col=None, bevel=0.15))
    d.append(K.cyl(0.45, 0.25, (10.6, 10.5, -49.0), BRASS, axis='x', seg=16, col=None))
    d.append(K.box((1.1, 0.42, 2.4), (10.2, 10.5, -48.4), BRASS, bevel=0.18, col=None))
    d.append(K.cyl(0.45, 0.25, (11.4, 10.5, -49.0), BRASS, axis='x', seg=16, col=None))
    d.append(K.box((0.6, 0.42, 1.7), (11.75, 10.5, -48.25), BRASS, bevel=0.18, col=None))
    bdoor = K.join(d, dyn='DOOR_bed')
    K.origin_to(bdoor, (11.0, 0, -41.2))
    K.marker('handle_bed', (10.2, 10.72, -48.4))
    # --- the bed: black velvet tufted arched headboard, purple duvet, pillows (bouncy)
    bx0, bx1, bz0, bz1 = -34.0, -14.0, -92.0, -70.0
    slab((bx0, 1.2, bz0 + 1.0), (bx1, 3.2, bz1), BLKM, bevel=0.2)
    for (lx, lz) in ((bx0 + 0.6, bz1 - 0.6), (bx1 - 0.6, bz1 - 0.6)):
        K.lathe([(0.35, 0), (0.5, 0.3), (0.35, 1.2)], (lx, 0, lz), BRASS, seg=10, col=None)
    slab((bx0 + 0.2, 3.2, bz0 + 1.2), (bx1 - 0.2, 5.5, bz1 - 0.2), M('mattress', 0xe8e2d8, tex='fabric', tile=1.5, rough=0.9), bevel=0.4)
    duvet = M('duvet', 0x3a2450, tex='apartment_knit', tile=2.5, rough=0.95)
    slab((bx0 - 0.3, 5.2, bz0 + 7.0), (bx1 + 0.3, 6.0, bz1 + 0.3), duvet, bevel=0.45)
    slab((bx0 - 0.4, 2.0, bz0 + 7.0), (bx0 + 0.1, 5.8, bz1 + 0.3), duvet, bevel=0.2)
    slab((bx1 - 0.1, 2.0, bz0 + 7.0), (bx1 + 0.4, 5.8, bz1 + 0.3), duvet, bevel=0.2)
    # the duvet drapes over the foot end down to the floor: a ramp up onto the bed
    ramp = K.poly_mesh([(bx0 + 1, 0.05, bz1 + 6), (bx1 - 1, 0.05, bz1 + 6), (bx1 - 1, 6.0, bz1 + 0.3), (bx0 + 1, 6.0, bz1 + 0.3),
                        (bx0 + 1, 0.0, bz1 + 5.6), (bx1 - 1, 0.0, bz1 + 5.6), (bx1 - 1, 5.6, bz1), (bx0 + 1, 5.6, bz1)],
                       [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2)], duvet)
    K.col_ramp((bx0 + 1, 0, bz1), (bx1 - 1, 6.0, bz1 + 6), axis='z', up=-1)
    K.col_box((bx0 - 0.4, 0, bz0 + 1.0), (bx1 + 0.4, 6.0, bz1))
    # pillows
    for (px, mm) in ((-28.5, M('pillow', 0x1e1c22, tex='fabric', tile=1.5, rough=0.9)), (-19.5, M('pillow', 0x1e1c22))):
        K.sphere(3.6, (px, 6.6, bz0 + 4.0), mm, seg=20, scale=(1.0, 0.32, 0.62))
    K.sphere(1.6, (-24, 6.9, bz0 + 5.5), PURPLE, seg=16, scale=(1.0, 0.6, 0.45))
    K.col_box((bx0 + 0.5, 6.0, bz0 + 1.0), (bx1 - 0.5, 7.0, bz0 + 7.0), bounce=14)
    # headboard: arched, tufted black velvet with brass studs
    vshape(arch(22.0, 11.0, 16, (bx0 + bx1) / 2, 0.0), bz0 + 0.0, bz0 + 1.2, VELVET, bevel=0.35)
    for i in range(9):
        for j in range(3):
            K.sphere(0.16, ((bx0 + bx1) / 2 - 8 + i * 2.0 + (j % 2), 6.8 + j * 1.3, bz0 + 1.22), BRASS, seg=8)
    K.col_box((bx0 - 1, 0, bz0), (bx1 + 1, 11.0, bz0 + 1.25))
    K.marker('wall_spot', (-24.0, 11.0, -91.4))
    # picture hook position and where the frame will hang (the framed photo is a dyn, shown after the QTE)
    pf = []
    pf.append(K.slab((-27.6, 12.6, -91.95), (-20.4, 18.2, -91.55), INK, col=None, bevel=0.15))
    pf.append(K.slab((-27.0, 13.2, -91.6), (-21.0, 17.6, -91.5), BRASS, col=None, bevel=0.05))
    pf.append(K.plane((5.4, 3.8), (-24.0, 15.4, -91.48), P_PHOTO, pitch=90))
    K.join(pf, dyn='WALL_frame')
    # nightstands with lamps, candles, books, an alarm clock
    for (nx, side) in ((-38.0, -1), (-10.0, 1)):
        slab((nx - 3.0, 0.6, bz0 + 0.2), (nx + 3.0, 5.5, bz0 + 6.0), WOOD_D, bevel=0.15)
        K.col_box((nx - 3.0, 0, bz0 + 0.2), (nx + 3.0, 5.5, bz0 + 6.0))
        slab((nx - 2.8, 2.6, bz0 + 6.0), (nx + 2.8, 4.8, bz0 + 6.15), M('cab_front', 0x2a1c16), bevel=0.06)
        K.lathe([(0, 0), (0.9, 0), (0.9, 0.2), (0.3, 0.4), (0.25, 3.0), (0, 3.0)], (nx, 5.5, bz0 + 2.6), BRASS, seg=14, col=None)
        K.lathe([(1.4, 0), (2.0, 0), (1.2, 2.0), (0.6, 2.0)], (nx, 7.8, bz0 + 2.6), M('shade', 0x3a1a2a, rough=0.8, emit=0xff9050, emit_strength=0.6), seg=20, col=None)
        K.lathe([(0, 0), (0.45, 0.1), (0.4, 0.6), (0, 0.7)], (nx, 8.2, bz0 + 2.6), GLOW, seg=10, col=None)
        candle((nx + side * 1.6, 5.5, bz0 + 4.6), 1.3, 0.3)
    book_stack((-36.5, 5.5, bz0 + 4.6), 3, 1.6, 2.0, 0.3, col=False)
    slab((-11.6, 5.5, bz0 + 4.0), (-9.6, 6.7, bz0 + 4.8), INK, bevel=0.15)
    label('03:00', (-10.6, 6.1, bz0 + 4.82), 0.28, M('led_red', 0xff4040, emit=0xff2020, emit_strength=3.0), depth=0.01)
    # dust under the bed (enemies patrol there in JS), slippers, a book
    K.marker('dust_bed', (-24.0, 0, -80.0))
    for (sx, sz, rot) in ((-30, -66.5, 0.2), (-27.5, -66.0, -0.1)):
        K.sphere(1.2, (sx, 0.45, sz), M('slipper', 0x1a1a1e, tex='carpet', tile=0.6), seg=12, scale=(0.55, 0.4, 1.0))
    # rug under the bed
    slab((-40, 0, -72), (-8, 0.12, -58), RUG, bevel=0.06)
    # --- wardrobe (north-east), window with fairy lights
    slab((-6.0, 0, -92.0), (8.0, 23.0, -84.0), WOOD_D, bevel=0.2)
    K.col_box((-6.0, 0, -92.0), (8.0, 23.0, -84.0))
    for k in range(2):
        slab((-5.8 + k * 7, 1.0, -84.0), (0.8 + k * 7, 22.0, -83.85), M('cab_front', 0x2a1c16), bevel=0.1)
        K.box((0.25, 3.0, 0.3), (0.5 + k * 0.6, 11.0, -83.7), BRASS, bevel=0.08, col=None)
    # fairy lights along the west and north walls
    for (p0, p1) in (((-49.6, 22.5, -31), (-49.6, 22.5, -91)), ((-49.6, 22.5, -91.6), (9.6, 22.5, -91.6))):
        n = 28
        pts = []
        for k in range(n + 1):
            t = k / n
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] - math.sin(t * PI * 6) ** 2 * 1.2, p0[2] + (p1[2] - p0[2]) * t)
            pts.append(p)
            K.sphere(0.2, (p[0], p[1] - 0.2, p[2]), GLOW, seg=6)
        K.tube(pts, 0.04, INK, seg=4)

    # --- gaming corner (west wall, south): desk, monitors, chair (spins), beanbag (bounces), plush step
    gx0, gx1, gz0, gz1 = -50.0, -43.0, -44.0, -31.0
    slab((gx0, 7.0, gz0), (gx1, 7.4, gz1), INK, bevel=0.1)
    for (lx, lz) in ((gx1 - 0.6, gz0 + 0.6), (gx1 - 0.6, gz1 - 0.6)):
        K.box((0.5, 7.0, 0.5), (lx, 3.5, lz), BLKM, bevel=0.08, col=None)
    slab((gx0 + 0.5, 0, gz0 + 0.4), (gx0 + 4.5, 7.0, gz0 + 4.5), M('drawer_unit', 0x1e1e24, rough=0.4), bevel=0.12)
    K.col_box((gx0, 0, gz0), (gx1, 7.4, gz1), cam=1)
    K.box((0.15, 0.15, gz1 - gz0), (gx1 - 0.1, 6.95, (gz0 + gz1) / 2), LED_P, bevel=0, col=None)   # RGB strip
    for (mz, rot) in ((-40.4, 0.2), (-34.6, -0.2)):
        K.box((0.4, 5.2, 5.6), (gx0 + 2.6, 11.0, mz), APPL, bevel=0.15, col=None, yaw=rot)
        K.box((0.05, 4.8, 5.2), (gx0 + 2.82, 11.0, mz + 0.0), M('screen_game', 0x101020, emit=0x5a3ab0, emit_strength=1.6), bevel=0, col=None, yaw=rot)
        K.box((0.5, 1.6, 0.5), (gx0 + 2.4, 8.2, mz), BLKM, bevel=0.1, col=None)
        K.box((2.2, 0.2, 2.2), (gx0 + 2.4, 7.5, mz), BLKM, bevel=0.08, col=None)
    K.col_box((gx0 + 2.0, 7.4, -43.4), (gx0 + 3.2, 13.6, -31.6))
    slab((gx1 - 2.8, 7.4, -40.0), (gx1 - 1.6, 7.75, -35.0), INK, bevel=0.06)                    # keyboard
    for k in range(10):
        K.box((0.7, 0.2, 0.36), (gx1 - 2.2, 7.85, -39.7 + k * 0.48), M('keycap', 0x2a2a30, rough=0.4), bevel=0.04, col=None)
    K.sphere(0.5, (gx1 - 2.0, 7.6, -33.4), INK, seg=12, scale=(0.7, 0.5, 1.0))
    mug((gx1 - 1.8, 7.4, -42.6), 0.45, 0.9, M('mug_black', 0x222024))
    K.lathe([(0, 0), (0.42, 0), (0.42, 1.5), (0.36, 1.6), (0, 1.6)], (gx1 - 1.5, 7.4, -31.8), M('can', 0x20c070, rough=0.2, metal=0.6), seg=14, col=None)
    K.torus(1.3, 0.22, (gx0 + 4.8, 9.2, -32.0), INK, seg=20, seg2=6, axis='x')                    # headset arch
    for s in (-1, 1):
        K.cyl(0.55, 0.4, (gx0 + 4.8, 8.2, -32.0 + s * 1.3), RED, axis='z', seg=14, col=None)
    poster_x(-34.0, 13.0, -50.0 + 0.06, 6, P_BAND)
    # chair: spinning seat (dyn) on a gas lift
    K.lathe([(0, 0), (2.4, 0.0), (2.4, 0.3), (0.4, 0.5), (0.3, 4.0)], (-39.0, 0, -37.5), BLKM, seg=5, col=None)
    for k in range(5):
        a = k * 2 * PI / 5
        K.sphere(0.35, (-39.0 + math.cos(a) * 2.3, 0.3, -37.5 + math.sin(a) * 2.3), INK, seg=8)
    ch = []
    ch.append(K.cyl(2.1, 0.7, (-39.0, 4.0, -37.5), M('chair', 0x1a1a1e, tex='leather', tile=1, rough=0.5), seg=24, col=None))
    ch.append(K.torus(2.05, 0.12, (-39.0, 4.6, -37.5), RED, seg=24, seg2=4))
    ch.append(K.box((0.6, 6.0, 3.6), (-41.0, 7.6, -37.5), M('chair', 0x1a1a1e), bevel=0.4, col=None))
    ch.append(K.box((0.65, 1.0, 2.4), (-41.0, 7.2, -37.5), RED, bevel=0.3, col=None))
    chair = K.join(ch, dyn='CHAIR')
    K.origin_to(chair, (-39.0, 4.0, -37.5))
    K.marker('chair', (-39.0, 4.0, -37.5))
    # beanbag (bounce) + Klopsi plush step
    K.sphere(2.8, (-40.1, 1.2, -46.0), M('beanbag', 0x4a1e5a, tex='leather', tile=1.2, rough=0.6), seg=20, scale=(1.0, 0.5, 1.0))
    K.col_box((-42.8, 0, -48.7), (-37.5, 2.4, -43.3), bounce=16)
    K.marker('beanbag', (-40.1, 2.4, -46.0))
    K.sphere(1.0, (-35.7, 0.8, -46.0), M('plush', 0xd8a060, tex='carpet', tile=0.5, rough=1.0), seg=14, scale=(1.0, 0.85, 0.9))
    for s in (-1, 1):
        K.sphere(0.35, (-35.4, 1.6, -46.0 + s * 0.6), M('plush', 0xd8a060), seg=8)
        K.sphere(0.1, (-34.55, 1.1, -46.0 + s * 0.3), INK, seg=6)
    K.col_box((-36.6, 0, -46.9), (-34.8, 1.3, -45.1))

    # --- the pets' corner: long sideboard (top 7.0); terrarium (south), Klopsi's cage (north)
    sx0, sx1, sz0, sz1 = -50.0, -41.0, -76.0, -46.0
    slab((sx0, 0.8, sz0), (sx1, 6.6, sz1), WOOD_D, bevel=0.15)
    slab((sx0, 6.6, sz0 - 0.2), (sx1 + 0.2, 7.0, sz1 + 0.2), WOOD_D, bevel=0.08)
    K.col_box((sx0, 0, sz0 - 0.2), (sx1 + 0.2, 7.0, sz1 + 0.2))
    for k in range(5):
        slab((sx1 - 0.02, 1.2, sz0 + 0.3 + k * 6.0), (sx1 + 0.12, 6.2, sz0 + 5.7 + k * 6.0), M('cab_front', 0x2a1c16), bevel=0.06)
        K.cyl(0.2, 0.3, (sx1 + 0.2, 5.3, sz0 + 3.0 + k * 6.0), BRASS, axis='x', seg=10, col=None)
    for (lx, lz) in ((sx0 + 0.6, sz0 + 0.6), (sx1 - 0.6, sz0 + 0.6), (sx0 + 0.6, sz1 - 0.6), (sx1 - 0.6, sz1 - 0.6)):
        K.cyl(0.3, 0.8, (lx, 0, lz), BRASS, seg=10, col=None)
    K.marker('cp_pets', (-42.5, 7.0, -48.0))
    # terrarium (Nanami): glass box, sand, rocks, the warm basking rock + updraft through the lid gap
    tx0, tx1, tz0, tz1 = -49.6, -44.6, -56.0, -46.5
    slab((tx0, 7.0, tz0), (tx1, 7.35, tz1), BLKM, bevel=0.06)
    slab((tx0 + 0.2, 7.35, tz0 + 0.2), (tx1 - 0.2, 7.5, tz1 - 0.2), SAND, bevel=0.05)
    K.col_box((tx0, 7.0, tz0), (tx1, 7.35, tz1))
    for (a, b, c, d) in ((tx0, tx0 + 0.15, tz0, tz1), (tx0, tx1, tz0, tz0 + 0.15), (tx0, tx1, tz1 - 0.15, tz1)):
        slab((a, 7.35, c), (b, 13.4, d), GLASS, bevel=0.02)
        K.col_box((a, 7.35, c), (b, 13.4, d))
    # frame edges
    for (ex, ez) in ((tx0, tz0), (tx0, tz1), (tx1, tz0), (tx1, tz1)):
        K.box((0.25, 6.1, 0.25), (ex, 10.35, ez), BLKM, bevel=0.03, col=None)
    slab((tx0, 13.3, tz0), (tx1, 13.5, tz1), BLKM, bevel=0.03)
    # mesh lid (with a gap above the warm rock: z -54.0..-51.6, x -48.6..-46.0)
    lid = M('lid_mesh', 0x2a2a2e, tex='diamond_plate', tile=0.8, rough=0.5, metal=0.6, alpha=0.9)
    gx_a, gx_b, gz_a, gz_b = -48.6, -46.0, -54.0, -51.6
    for (a, b, c, d) in ((tx0, tx1, tz0, gz_a), (tx0, tx1, gz_b, tz1), (tx0, gx_a, gz_a, gz_b), (gx_b, tx1, gz_a, gz_b)):
        slab((a, 13.4, c), (b, 13.55, d), lid, bevel=0)
        K.col_box((a, 13.4, c), (b, 13.55, d))
    # sliding front glass doors (one is the dyn the chapter slides open)
    slab((tx1 - 0.15, 7.35, tz1 - 4.8), (tx1, 13.3, tz1 - 0.15), GLASS, bevel=0.02)
    K.col_box((tx1 - 0.15, 7.35, tz1 - 4.8), (tx1, 13.3, tz1 - 0.15))
    tdoor = []
    tdoor.append(K.slab((tx1 - 0.05, 7.35, tz0 + 0.15), (tx1 + 0.1, 13.3, tz0 + 4.9), GLASS, col=None, bevel=0.02))
    tdoor.append(K.box((0.3, 1.4, 0.3), (tx1 + 0.25, 9.4, tz0 + 4.4), BRASS, bevel=0.08, col=None))
    K.join(tdoor, dyn='TERRA_door')
    K.marker('terra_handle', (tx1 + 0.8, 7.0, tz0 + 4.2))
    # inside: rock wall at the back, the basking rock (warm, glows), a skull hide, water dish, succulents
    for k in range(6):
        K.sphere(R.uniform(1.0, 1.6), (tx0 + 0.8, 8.4 + R.uniform(0, 3.0), tz0 + 1.2 + k * 1.6), STONE, seg=10, scale=(0.6, 1.0, 1.0))
    warm = M('warm_rock', 0x9a6a50, tex='stone', tile=2, rough=0.8, emit=0xff6a20, emit_strength=0.35)
    K.sphere(1.6, (-47.3, 7.5, -52.8), warm, seg=14, scale=(1.0, 0.45, 0.9))
    K.marker('updraft', (-47.3, 7.4, -52.8))
    K.sphere(1.3, (-46.4, 8.2, -48.4), SKIN, seg=14, scale=(1.0, 0.85, 1.15))      # skull hide
    for (ex, ez) in ((-45.4, -48.8), (-45.4, -48.0)):
        K.sphere(0.35, (ex, 8.5, ez), INK, seg=8)
    K.lathe([(0, 0), (0.9, 0), (1.0, 0.35), (0.9, 0.35), (0, 0.15)], (-48.2, 7.5, -48.0), STONE, seg=16, col=None)
    for k in range(3):
        plant((-45.6, 7.5, -55.2 + k * 0.1), 0.3, 0.3, 5, 0.7, m_pot=STONE, col=False, kind='snake') if k == 0 else None
    # heat lamp on a clamp arm over the lid gap + UV tube
    K.tube([(-49.4, 13.5, -50.0), (-49.4, 16.5, -50.6), (-48.0, 17.2, -52.0), (-47.3, 16.6, -52.8)], 0.15, BLKM)
    K.lathe([(0.3, 0), (1.3, -1.2), (1.4, -1.5), (0.3, 0.2)], (-47.3, 16.8, -52.8), BLKM, seg=20, col=None)
    K.lathe([(0, 0), (0.6, 0.15), (0.5, 0.7), (0, 0.8)], (-47.3, 15.5, -52.8), M('heat_bulb', 0xff7a40, emit=0xff5a20, emit_strength=8.0), seg=12, col=None)
    K.box((4.0, 0.25, 0.25), (-47.0, 13.7, -48.0), GLOW_C, bevel=0.05, col=None)
    K.marker('frame', (-46.3, 13.55, -48.6))
    # Klopsi's cage: purple tray, wire top, the tube port (south), guillotine door (front), the wheel, the lift
    cx0, cx1, cz0, cz1 = -49.6, -44.0, -75.0, -61.0
    slab((cx0, 7.0, cz0), (cx1, 8.0, cz1), PLUM, bevel=0.25)
    slab((cx0 + 0.2, 7.0, cz0 + 0.2), (cx1 - 0.2, 7.35, cz1 - 0.2), SHAV, bevel=0.05)
    K.col_box((cx0, 7.0, cz0), (cx1, 7.35, cz1))
    wire = M('wire', 0x2a2a30, rough=0.4, metal=0.8)
    # wire bars: back, north, south (with tube hole) and front (with door gap); roof grid
    def bars(axis, a0, a1, fixed, y0, y1, step=0.7, holes=()):
        a = a0
        while a <= a1 + 1e-6:
            if not any(h0 <= a <= h1 for (h0, h1, lo, hi) in holes):
                if axis == 'z':
                    K.cyl(0.05, y1 - y0, (fixed, y0, a), wire, seg=4, col=None, bevel=0)
                else:
                    K.cyl(0.05, y1 - y0, (a, y0, fixed), wire, seg=4, col=None, bevel=0)
            else:
                for (h0, h1, lo, hi) in holes:
                    if h0 <= a <= h1 and hi < y1:
                        if axis == 'z':
                            K.cyl(0.05, y1 - hi, (fixed, hi, a), wire, seg=4, col=None, bevel=0)
                        else:
                            K.cyl(0.05, y1 - hi, (a, hi, fixed), wire, seg=4, col=None, bevel=0)
            a += step
        for yy in (y0 + 0.05, (y0 + y1) / 2, y1):
            if axis == 'z':
                K.cyl(0.06, a1 - a0, (fixed, yy, (a0 + a1) / 2), wire, axis='z', seg=4, col=None, bevel=0)
            else:
                K.cyl(0.06, a1 - a0, ((a0 + a1) / 2, yy, fixed), wire, axis='x', seg=4, col=None, bevel=0)

    bars('z', cz0, cz1, cx0 + 0.1, 8.0, 13.4)
    bars('x', cx0, cx1, cz0 + 0.1, 8.0, 13.4)
    bars('x', cx0, cx1, cz1 - 0.1, 8.0, 13.4, holes=((-46.1, -44.3, 7.0, 8.7),))
    bars('z', cz0, cz1, cx1 - 0.1, 8.0, 13.4, holes=((-70.0, -66.0, 0, 12.6),))
    for k in range(9):
        K.cyl(0.05, cx1 - cx0, ((cx0 + cx1) / 2, 13.4, cz0 + 0.5 + k * 1.6), wire, axis='x', seg=4, col=None, bevel=0)
    K.cyl(0.06, cz1 - cz0, (cx0 + 2.8, 13.4, (cz0 + cz1) / 2), wire, axis='z', seg=4, col=None, bevel=0)
    # wire colliders
    K.col_box((cx0, 7.0, cz0), (cx0 + 0.2, 13.5, cz1), cam=0)
    K.col_box((cx0, 7.0, cz0), (cx1, 13.5, cz0 + 0.2), cam=0)
    K.col_box((cx0, 7.0, cz1 - 0.2), (-46.2, 13.5, cz1), cam=0)
    K.col_box((-44.2, 7.0, cz1 - 0.2), (cx1, 13.5, cz1), cam=0)
    K.col_box((-46.2, 8.97, cz1 - 0.2), (-44.2, 13.5, cz1), cam=0)
    K.col_box((cx1 - 0.2, 7.0, cz0), (cx1, 13.5, -70.0), cam=0)
    K.col_box((cx1 - 0.2, 7.0, -66.0), (cx1, 13.5, cz1), cam=0)
    K.col_box((cx1 - 0.2, 12.6, -70.0), (cx1, 13.5, -66.0), cam=0)
    K.col_box((cx0, 13.4, cz0), (cx1, 13.6, cz1), cam=0)
    # guillotine door (dyn) — wire panel in the front gap, slides up
    gd = []
    for k in range(6):
        gd.append(K.cyl(0.05, 4.6, (cx1 - 0.1, 8.0, -69.7 + k * 0.7), wire, seg=4, col=None, bevel=0))
    for yy in (8.05, 10.3, 12.55):
        gd.append(K.cyl(0.07, 4.0, (cx1 - 0.1, yy, -68.0), BRASS, axis='z', seg=4, col=None, bevel=0))
    K.join(gd, dyn='CAGE_door')
    K.marker('cage_latch', (-45.6, 7.35, -68.0))
    lt = []
    lt.append(K.box((0.4, 1.4, 0.4), (-44.4, 8.2, -66.4), BRASS, bevel=0.1, col=None))
    lt.append(K.box((0.8, 0.3, 0.3), (-44.7, 8.9, -66.4), BRASS, bevel=0.08, col=None))
    K.join(lt, dyn='LEVER_cage')
    # tube port (south side): orange tube from the gap between cage and terrarium into the cage; roof 1.62
    for (z0, z1) in ((-61.0, -59.0),):
        K.cyl(1.15, z1 - z0 + 0.4, (-45.2, 8.15, (z0 + z1) / 2), TUBE_O, axis='z', seg=20, col=None, bevel=0)
        K.torus(1.15, 0.14, (-45.2, 8.15, z1 + 0.2), TUBE_O, seg=20, seg2=6, axis='z')
        K.col_box((-46.4, 7.0, z0), (-46.0, 9.3, z1))
        K.col_box((-44.4, 7.0, z0), (-44.0, 9.3, z1))
        K.col_box((-46.4, 8.97, z0), (-44.0, 9.3, z1))
        K.col_box((-46.0, 7.0, z0), (-44.4, 7.35, z1 - 0.3))
    K.marker('tube', (-45.2, 7.0, -58.4))
    # food bowl, water bottle on the wire, a wooden hideout, a ladder
    K.lathe([(0, 0), (1.0, 0), (1.1, 0.5), (0.9, 0.5), (0, 0.2)], (-46.0, 7.35, -63.2), M('bowl', 0xd84a6a, rough=0.3, clearcoat=0.5), seg=18, col=None)
    for k in range(10):
        K.sphere(0.18, (-46.0 + R.uniform(-0.6, 0.6), 7.7, -63.2 + R.uniform(-0.6, 0.6)), M('seed', 0x2a2420, rough=0.6), seg=6, scale=(0.6, 0.4, 1.0))
    K.lathe([(0, 0), (0.6, 0), (0.6, 3.8), (0.3, 4.2), (0, 4.2)], (-49.2, 9.2, -63.0), M('bottle_blue', 0x8ad0ff, rough=0.05, alpha=0.55), seg=16, col=None)
    K.tube([(-49.2, 9.2, -63.0), (-48.6, 8.6, -63.0)], 0.08, CHROME)
    # the wheel (vertical, axis x): conveyor inside, walls at the ends approximate the round rim
    wl = []
    wl.append(K.torus(1.9, 0.12, (-48.6, 9.35, -73.0), PLUM, seg=36, seg2=6, axis='x'))
    wl.append(K.torus(1.9, 0.12, (-46.5, 9.35, -73.0), PLUM, seg=36, seg2=6, axis='x'))
    for k in range(18):
        a = k * 2 * PI / 18
        wl.append(K.cyl(0.06, 2.1, (-47.55, 9.35 + math.sin(a) * 1.9, -73.0 + math.cos(a) * 1.9), PLUM, axis='x', seg=4, col=None, bevel=0))
    for k in range(6):
        a = k * PI / 3
        wl.append(K.cyl(0.07, 1.9, (-48.6, 9.35 + math.sin(a) * 0.95, -73.0 + math.cos(a) * 0.95), PLUM, axis='z', seg=4, col=None, bevel=0))
    wheel = K.join(wl, dyn='WHEEL')
    K.origin_to(wheel, (-47.55, 9.35, -73.0))
    K.lathe([(0.5, 0), (0.6, 0.3), (0.25, 0.6), (0.2, 2.0)], (-49.2, 7.35, -73.0), PLUM, seg=12, col=None)
    K.marker('wheel', (-47.55, 7.45, -73.0))
    K.col_box((-48.7, 7.35, -74.9), (-46.4, 9.5, -74.7))
    K.col_box((-48.7, 7.35, -71.3), (-46.4, 9.5, -71.1))
    K.col_box((-48.9, 7.35, -74.9), (-48.7, 11.0, -71.1))
    # upper level (wood) with Klopsi's hideout house and his stash (the picture hook is in it)
    slab((-49.4, 10.7, -67.0), (-45.4, 11.0, -61.4), WOOD_L, bevel=0.06)
    K.col_box((-49.4, 10.7, -67.0), (-45.4, 11.0, -61.4))
    for (lx, lz) in ((-45.6, -66.8), (-45.6, -61.6)):
        K.cyl(0.15, 3.35, (lx, 7.35, lz), WOOD_L, seg=8, col=None)
    hs = []
    hs.append(K.slab((-49.2, 11.0, -64.6), (-47.0, 12.4, -61.8), WOOD_L, col=None, bevel=0.06))
    hs.append(vshape([(-64.8, 12.4), (-61.6, 12.4), (-63.2, 13.2)], -49.3, -46.9, WOOD_D, bevel=0.04, plane='zy'))
    K.col_box((-49.2, 11.0, -64.6), (-47.0, 12.4, -61.8))
    label('KLOPSI', (-46.98, 11.9, -63.2), 0.3, INK, yaw=PI / 2, depth=0.01)
    for k in range(14):
        K.sphere(0.2, (-46.4 + R.uniform(-0.7, 0.7), 11.1 + R.uniform(0, 0.2), -65.6 + R.uniform(-0.7, 0.7)), M('seed', 0x2a2420), seg=6, scale=(0.6, 0.4, 1.0))
    K.marker('hook', (-46.3, 11.0, -65.6))
    # the lift (dyn): a little seed-cup platform on a string, from the bedding up to the upper level
    lf = []
    lf.append(K.slab((-49.2, 7.35, -69.4), (-47.2, 7.65, -67.4), PLUM, col=None, bevel=0.08))
    lf.append(K.cyl(0.04, 5.8, (-48.2, 7.65, -68.4), INK, seg=4, col=None, bevel=0))
    lft = K.join(lf, dyn='LIFT')
    K.marker('lift_lo', (-48.2, 7.35, -68.4))
    K.marker('lift_hi', (-48.2, 10.7, -68.4))
    # sign on the cage: KLOPSI'S ESTATE
    slab((-44.0, 13.6, -71.0), (-43.8, 15.4, -64.0), WOOD_L, bevel=0.06)
    label("KLOPSI'S ESTATE", (-43.75, 14.5, -67.5), 0.5, INK, yaw=PI / 2, depth=0.02)
    label('NO HUMANS', (-43.75, 13.9, -67.5), 0.3, RED, yaw=PI / 2, depth=0.02)


# ====================================================================== templates: enemies, items, checkpoint lantern, reel
def templates():
    Y = -200
    # dust bunny: a fluffy grey cluster with big eyes and little feet
    p = []
    rr = random.Random(77)
    for k in range(16):
        a, b = rr.uniform(0, 2 * PI), rr.uniform(-1, 1)
        r = 0.42
        p.append(K.sphere(rr.uniform(0.22, 0.32), (math.cos(a) * r * math.sqrt(1 - b * b), Y + 0.55 + b * r * 0.8, math.sin(a) * r * math.sqrt(1 - b * b)), DUST, seg=8))
    p.append(K.sphere(0.48, (0, Y + 0.55, 0), DUST, seg=12))
    for s in (-1, 1):
        p.append(K.sphere(0.17, (s * 0.2, Y + 0.72, 0.4), EYE, seg=10))
        p.append(K.sphere(0.09, (s * 0.2, Y + 0.72, 0.53), INK, seg=8))
        p.append(K.sphere(0.12, (s * 0.2, Y + 0.08, 0.1), INK, seg=8, scale=(1, 0.6, 1.4)))
        p.append(K.tube([(s * 0.1, Y + 0.95, 0.1), (s * 0.3, Y + 1.25, 0.15), (s * 0.45, Y + 1.3, 0.05)], 0.03, DUST))
    p.append(K.box((0.26, 0.05, 0.05), (0, Y + 0.5, 0.48), INK, bevel=0.0, col=None, yaw=0))
    o = K.join(p, dyn='EN_dust')
    K.origin_to(o, (0, Y, 0))
    # toy robot: tin body, wind-up key, antenna, arms, treads, glowing eyes
    p = []
    p.append(K.box((0.9, 0.8, 0.7), (0, Y + 0.75, 0), TIN, bevel=0.12, col=None))
    p.append(K.box((0.7, 0.55, 0.6), (0, Y + 1.45, 0), TIN, bevel=0.1, col=None))
    p.append(K.box((0.5, 0.18, 0.05), (0, Y + 1.45, 0.31), INK, bevel=0.02, col=None))
    for s in (-1, 1):
        p.append(K.sphere(0.09, (s * 0.14, Y + 1.47, 0.34), M('robot_eye', 0xffe060, emit=0xffd040, emit_strength=4.0), seg=8))
        p.append(K.box((0.18, 0.5, 0.18), (s * 0.58, Y + 0.8, 0.05), CHROME, bevel=0.06, col=None))
        p.append(K.box((0.24, 0.3, 0.8), (s * 0.32, Y + 0.17, 0), INK, bevel=0.1, col=None))
        p.append(K.box((0.12, 0.12, 0.3), (s * 0.12, Y + 2.1, -0.32), BRASS, bevel=0.03, col=None))
    p.append(K.cyl(0.03, 0.4, (0, Y + 1.72, 0), CHROME, seg=6, col=None))
    p.append(K.sphere(0.08, (0, Y + 2.15, 0), RED, seg=8))
    p.append(K.cyl(0.05, 0.3, (0, Y + 0.85, -0.5), BRASS, axis='z', seg=6, col=None))
    p.append(K.torus(0.14, 0.04, (0.0, Y + 0.85, -0.7), BRASS, seg=12, seg2=4, axis='z'))
    for k in range(3):
        p.append(K.cyl(0.06, 0.04, (-0.25 + k * 0.25, Y + 0.85, 0.36), (RED, LED_C, YELLOW)[k], axis='z', seg=8, col=None))
    o = K.join(p, dyn='EN_robot')
    K.origin_to(o, (0, Y, 0))
    # vacuum robot: disc, bumper, sensor dome, angry LED eyes, side brushes
    p = []
    p.append(K.cyl(1.75, 0.75, (0, Y + 0.1, 0), APPL, seg=36, col=None, bevel=0.2))
    p.append(K.torus(1.75, 0.12, (0, Y + 0.45, 0), CHROME, seg=36, seg2=6))
    p.append(K.cyl(0.55, 0.28, (0, Y + 0.85, -0.3), M('vac_dome', 0x2a2a30, rough=0.1, clearcoat=1.0), seg=20, col=None))
    for s in (-1, 1):
        p.append(K.box((0.36, 0.08, 0.06), (s * 0.35, Y + 0.84, 1.5), M('led_red', 0xff4040), bevel=0.02, col=None, yaw=s * 0.35))
        for k in range(3):
            a = k * 2 * PI / 3
            p.append(K.box((0.6, 0.04, 0.06), (s * 1.3 + math.cos(a) * 0.3, Y + 0.08, 1.2 + math.sin(a) * 0.3), INK, bevel=0, col=None, yaw=a))
    p.append(label('ROOMBO', (0, Y + 0.86, 0.6), 0.22, CHROME, upright=False, depth=0.02))
    o = K.join(p, dyn='VACUUM')
    K.origin_to(o, (0, Y, 0))
    K.marker('vacuum', (-20.0, 0, -50.0))
    # items
    def dowel(name):
        p = [K.cyl(0.22, 1.1, (0, Y, 0), WOOD_L, seg=12, col=None)]
        for k in range(5):
            p.append(K.torus(0.22, 0.025, (0, Y + 0.18 + k * 0.18, 0), WOOD_D, seg=12, seg2=4))
        o = K.join(p, dyn=name)
        K.origin_to(o, (0, Y, 0))

    dowel('ITEM_dowel1')
    dowel('ITEM_dowel2')

    def screw(name):
        p = [K.cyl(0.42, 0.2, (0, Y + 1.0, 0), CHROME, seg=16, col=None), K.cyl(0.14, 1.0, (0, Y, 0), CHROME, seg=10, col=None)]
        p.append(K.box((0.5, 0.06, 0.1), (0, Y + 1.2, 0), INK, bevel=0, col=None))
        for k in range(6):
            p.append(K.torus(0.15, 0.03, (0, Y + 0.1 + k * 0.14, 0), CHROME, seg=10, seg2=4))
        o = K.join(p, dyn=name)
        K.origin_to(o, (0, Y, 0))

    screw('ITEM_screw1')
    screw('ITEM_screw2')
    p = [K.tube([(0, Y + 0.15, 0), (0, Y + 0.15, 1.0), (0, Y + 1.4, 1.0)], 0.13, BLKM, seg=6)]
    o = K.join(p, dyn='ITEM_allen')
    K.origin_to(o, (0, Y, 0.5))
    # the big black iron door key (ornate bow with a bat cut-out)
    p = [K.torus(0.42, 0.1, (0, Y + 1.1, 0), BLKM, seg=20, seg2=6, axis='z'),
         K.cyl(0.08, 1.0, (0, Y + 0.1, 0), BLKM, seg=8, col=None),
         K.box((0.35, 0.12, 0.1), (0.18, Y + 0.18, 0), BLKM, bevel=0.02, col=None),
         K.box((0.25, 0.12, 0.1), (0.13, Y + 0.38, 0), BLKM, bevel=0.02, col=None),
         K.sphere(0.12, (0, Y + 1.1, 0), RED, seg=8)]
    o = K.join(p, dyn='ITEM_doorkey')
    K.origin_to(o, (0, Y, 0))
    # picture hook (brass), the framed photo (to carry)
    p = [K.box((0.5, 0.7, 0.08), (0, Y + 0.45, 0), BRASS, bevel=0.03, col=None),
         K.tube([(0, Y + 0.2, 0.04), (0, Y + 0.05, 0.3), (0, Y + 0.25, 0.45)], 0.05, BRASS),
         K.cyl(0.04, 0.6, (0, Y + 0.6, 0.0), CHROME, axis='z', seg=6, col=None)]
    o = K.join(p, dyn='ITEM_hook')
    K.origin_to(o, (0, Y, 0))
    p = [K.slab((-1.4, Y, -0.12), (1.4, Y + 2.1, 0.12), INK, col=None, bevel=0.1),
         K.slab((-1.2, Y + 0.2, 0.08), (1.2, Y + 1.9, 0.16), BRASS, col=None, bevel=0.03),
         K.plane((2.0, 1.4), (0, Y + 1.05, 0.17), P_PHOTO, pitch=90),
         K.plane((2.0, 1.4), (0, Y + 1.05, -0.13), PAPER, pitch=-90, yaw=PI)]
    o = K.join(p, dyn='ITEM_frame')
    K.origin_to(o, (0, Y, 0))
    # checkpoint lantern: a little black iron lantern with a candle (flame material lights up in JS)
    p = []
    p.append(K.cyl(0.05, 1.3, (0, Y, 0), BLKM, seg=6, col=None))
    p.append(K.box((0.36, 0.05, 0.36), (0, Y + 1.3, 0), BLKM, bevel=0.01, col=None))
    p.append(K.box((0.3, 0.42, 0.3), (0, Y + 1.53, 0), M('lantern_glass', 0xf0e0c0, rough=0.1, alpha=0.35), bevel=0.02, col=None))
    for (sx, sz) in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        p.append(K.box((0.04, 0.46, 0.04), (sx * 0.16, Y + 1.53, sz * 0.16), BLKM, bevel=0, col=None))
    p.append(K.cyl(0.24, 0.12, (0, Y + 1.75, 0), BLKM, r2=0.04, seg=4, col=None))
    p.append(K.torus(0.07, 0.02, (0, Y + 1.92, 0), BLKM, seg=8, seg2=4, axis='z'))
    p.append(K.cyl(0.07, 0.16, (0, Y + 1.34, 0), M('cp_wax', 0xf0eadc, rough=0.6), seg=8, col=None))
    p.append(K.lathe([(0, 0), (0.05, 0.04), (0.06, 0.1), (0.02, 0.2), (0, 0.22)], (0, Y + 1.5, 0), M('cp_flame', 0x4a3020, emit=0x000000, emit_strength=0.0), seg=8, col=None))
    o = K.join(p, dyn='CP_lamp')
    K.origin_to(o, (0, Y, 0))
    # the reel piece: a film reel with spokes, a strip of film curling off it
    p = []
    reel = M('reel', 0x3a3a46, rough=0.25, metal=0.8)
    p.append(K.cyl(1.4, 0.12, (0, Y, -0.2), reel, axis='z', seg=36, col=None))
    p.append(K.cyl(1.4, 0.12, (0, Y, 0.2), reel, axis='z', seg=36, col=None))
    p.append(K.cyl(1.0, 0.3, (0, Y, 0), M('film', 0x2a1e18, rough=0.3), axis='z', seg=36, col=None))
    p.append(K.cyl(0.25, 0.5, (0, Y, 0), CHROME, axis='z', seg=12, col=None))
    for k in range(5):
        a = k * 2 * PI / 5
        p.append(K.cyl(0.32, 0.2, (math.cos(a) * 0.8, Y + math.sin(a) * 0.8, -0.26), M('reel_hole', 0x15121c, rough=0.9), axis='z', seg=12, col=None))
        p.append(K.cyl(0.32, 0.2, (math.cos(a) * 0.8, Y + math.sin(a) * 0.8, 0.26), M('reel_hole', 0x15121c), axis='z', seg=12, col=None))
    strip = [(1.0, Y + 0.2 * k, 0) for k in range(1)] + [(1.3, Y - 0.6, 0.1), (1.6, Y - 1.4, 0.3), (1.2, Y - 2.0, 0.6)]
    p.append(K.tube(strip, 0.15, M('film_strip', 0x3a2a20, rough=0.3, emit=0xffc070, emit_strength=0.4), seg=4))
    o = K.join(p, dyn='REEL')
    K.origin_to(o, (0, Y, 0))


# ====================================================================== build everything
import time
T0 = time.time()
for fn in (shell, hallway, living, kitchen, bathroom, bedroom, templates):
    fn()
    tri_count(fn.__name__)
    K.merge_statics()
    print('[time]', fn.__name__, round(time.time() - T0), flush=True)

# the oval hallway mirror was built at z=0 (plane 'zy' outline uses z directly) — nothing to fix: outline already at z
# leaflet: lay it flat on the floor in front of the step shelf, aligned to the 7 m tile grid
K.plane((7, 7), (-21 + 3.5, 0.2, -7 + 3.5 + 7), LEAFLET)

# remove stale references from deleted objects
K._statics[:] = [o for o in K._statics if o.name in bpy.data.objects]

tris = 0
for o in bpy.data.objects:
    if o.type == 'MESH' and not o.get('col'):
        tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
print('triangles (before AO dicing):', tris, ' materials:', len([m for m in bpy.data.materials if m.users]))

K.finish('apartment', ao_distance=4.0, ao_edge=11.0)
print('[time] finish', round(time.time() - T0), flush=True)

if RENDER:
    os.environ.setdefault('PREVIEW_DIR', os.path.join(K.ROOT, 'assets', 'previews'))
    ceil = bpy.data.objects.get('CEIL')
    if ceil:
        ceil.hide_render = True
    for o in bpy.data.objects:
        if o.name.startswith(('EN_', 'ITEM_', 'CP_', 'REEL', 'VACUUM', 'DROP')):
            o.hide_render = True
    # warm lamps for the stills
    for (x, y, z, e) in ((-20, 16, 33, 60000), (25, 16, 33, 60000), (-26, 16, -4, 90000), (24, 16, -6, 80000), (28, 16, -46, 60000), (-20, 16, -60, 90000)):
        ld = bpy.data.lights.new('pl', 'POINT')
        ld.energy = e
        ld.color = (1.0, 0.78, 0.55)
        ld.shadow_soft_size = 2.0
        lo = bpy.data.objects.new('pl', ld)
        bpy.context.collection.objects.link(lo)
        lo.location = B((x, y, z))
    shots = [
        ((44, 14, 40), (8, 4, 30)),          # 0 hallway from the front door
        ((-2, 26, 46), (-4, 2, 30)),         # 1 sokoban from above
        ((-12, 16, 14), (-36, 4, -6)),       # 2 living room: sofa, table
        ((-30, 18, 16), (-5, 6, 4)),         # 3 living: shelf + bar
        ((5, 20, 15), (25, 8, -20)),         # 4 kitchen overview
        ((30, 16, 6), (40, 10, 14)),         # 5 fridge
        ((30, 14, -36), (22, 5, -57)),       # 6 bathroom tub
        ((-14, 18, -40), (-45, 8, -60)),     # 7 bedroom pets corner
        ((-24, 16, -56), (-24, 8, -90)),     # 8 bed
    ]
    sel = os.environ.get('APT_SHOTS')
    if sel:
        idx = [int(i) for i in sel.split(',')]
        shots = [shots[i] for i in idx]
    K.render('apartment', shots, res=(960, 540), samples=24, sun=(55, -60), strength=2.0, world=0.35, sky=(0.35, 0.3, 0.45), suffix=os.environ.get('APT_SUFFIX', ''))

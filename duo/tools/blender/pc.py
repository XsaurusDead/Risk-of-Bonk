"""Chapter 'pc' — Player Two. A memory of their gaming nights: the heroes are tiny on a giant gaming desk
(about x80 scale), then they get "downloaded" into the PC: Motherboard City (a dream scale inside).

DESK WORLD (desk top at y = 0; the room floor is far below):
    desk B (start, x 40..104): mousepad, mouse + scroll wheel, energy cans, snack bowl, desk clock, the USB stick
    gap x 30..40, bridged by the headphones' headband arch
    desk A (x -74..30): keyboard (Ctrl+Alt+Del Sokoban, type the password), two monitors, USB hub, PC tower, controller
PC INTERIOR (offset x = 400): motherboard floor (y = 0) with capacitor plaza, chips, RAM skyscrapers, CPU cooler,
    GPU with three fans (updrafts), the cable highway, the PSU core (timed bridges), the BIOS chip (code lock).

Run:  /tmp/claude-0/s/311929795216/scratchpad/bl/bin/python duo/tools/blender/pc.py   (PC_RENDER=0 skips previews)
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
import bpy
import bmesh

PI = math.pi
RENDER = os.environ.get('PC_RENDER', '1') == '1'
K.reset()
R = random.Random(7)
T0 = time.time()

_cyl, _sph, _tor, _lat, _box, _tube = K.cyl, K.sphere, K.torus, K.lathe, K.box, K.tube
K.cyl = lambda *a, seg=16, **kw: _cyl(*a, seg=max(4, min(seg, 20)), **kw)
K.sphere = lambda *a, seg=12, **kw: _sph(*a, seg=max(6, min(seg, 14)), **kw)
K.torus = lambda *a, seg=16, seg2=6, **kw: _tor(*a, seg=min(seg, 24), seg2=min(seg2, 6), **kw)
K.lathe = lambda *a, seg=16, **kw: _lat(*a, seg=min(seg, 20), **kw)
K.box = lambda *a, segments=2, **kw: _box(*a, segments=min(segments, 2), **kw)
K.tube = lambda *a, seg=8, **kw: _tube(*a, seg=min(seg, 8), **kw)
B = K.B


def M(name, color, **kw):
    return K.mat('pc_' + name, color, **kw)


def tri_count(tag):
    n = 0
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.get('col'):
            n += sum(len(p.vertices) - 2 for p in o.data.polygons)
    print('[tris]', tag, n, 'objects', len(bpy.data.objects), round(time.time() - T0), 's', flush=True)


# ====================================================================== materials (~45)
DESK = M('desk', 0x1e1c24, tex='concrete', tile=8, rough=0.45, clearcoat=0.3)
DESK_EDGE = M('desk_edge', 0x101014, rough=0.3)
WALL = M('wall', 0x221c2c, tex='plaster', tile=12, rough=0.9)
FLOOR = M('room_floor', 0x2a2026, tex='apartment_parquet', tile=30, rough=0.6)
PAD = M('mousepad', 0x2a2440, tex='stars', tile=14, rough=0.85)
BLACK = M('plastic_black', 0x141418, tex='plastic', tile=2, rough=0.35, clearcoat=0.3)
MATTE = M('matte_black', 0x1c1c22, tex='noise', tile=2, rough=0.7)
ALU = M('aluminium', 0x8a8e98, tex='metal', tile=3, rough=0.3, metal=0.9)
CHROME = M('chrome', 0xd4d8de, rough=0.12, metal=1.0)
GOLD = M('gold', 0xd4a840, rough=0.25, metal=1.0)
KEY = M('keycap', 0x2a2830, tex='plastic', tile=1, rough=0.45)
KEY_P = M('keycap_purple', 0x6a3aa8, tex='plastic', tile=1, rough=0.4)
KEY_W = M('keycap_white', 0xe8e4ea, tex='plastic', tile=1, rough=0.4)
LEGEND = M('legend', 0xe8f0ff, emit=0xb090ff, emit_strength=2.5)
RGB_P = M('rgb_purple', 0xb070ff, emit=0x9a40ff, emit_strength=6.0)
RGB_C = M('rgb_cyan', 0x60f0ff, emit=0x30d8ff, emit_strength=6.0)
RGB_M = M('rgb_magenta', 0xff60c0, emit=0xff3aa0, emit_strength=6.0)
RGB_G = M('rgb_green', 0x70ff90, emit=0x30ff60, emit_strength=5.0)
WARM = M('glow_warm', 0xffc878, emit=0xffb050, emit_strength=6.0)
SCREEN = M('screen', 0x0c0c16, emit=0x1a1438, emit_strength=1.0, rough=0.08)
GLASS = M('glass', 0xc0d8ff, rough=0.04, alpha=0.18)
CAN_A = M('can_green', 0x1a8a4a, tex='metal', tile=1, rough=0.25, metal=0.7)
CAN_B = M('can_purple', 0x5a2a9a, tex='metal', tile=1, rough=0.25, metal=0.7)
CHIP = M('chip', 0xe0b060, tex='bread_crust', tile=2, rough=0.6)
BOWL = M('bowl', 0xe8e2dc, rough=0.2, clearcoat=0.6)
PAPER = M('paper', 0xfff2a0, tex='paper', tile=2, rough=0.9)
INK = M('ink', 0x18161a, rough=0.6)
RED = M('red', 0xc0283a, rough=0.35, clearcoat=0.5)
WHITE = M('white', 0xf0eef2, tex='plastic', tile=2, rough=0.35)
FABRIC = M('fabric', 0x26222e, tex='fabric', tile=1.5, rough=0.9)
LEATHER = M('leather', 0x1e1a22, tex='leather', tile=1.5, rough=0.5)
PCB = M('pcb', 0x14302a, tex='circuit', tile=14, rough=0.55)
PCB_B = M('pcb_black', 0x15151c, tex='circuit', tile=8, rough=0.5)
TRACE = M('trace_gold', 0xc8a040, emit=0x6a4a10, emit_strength=0.6, rough=0.3, metal=0.8)
CAP = M('capacitor', 0x2a2a34, tex='metal', tile=2, rough=0.3, metal=0.6)
SILK = M('silkscreen', 0xf0f0f0, rough=0.5)
FIN = M('fin', 0xc8ccd4, tex='metal', tile=2, rough=0.25, metal=1.0)
COPPER = M('copper', 0xc8784a, rough=0.25, metal=1.0)
PSU = M('psu', 0x24242a, tex='diamond_plate', tile=4, rough=0.4, metal=0.7)
CABLE = M('cable', 0x1a1a20, tex='fabric', tile=1, rough=0.6)
CABLE_R = M('cable_red', 0xa8202a, tex='fabric', tile=1, rough=0.6)
SPARK = M('spark', 0x80c8ff, emit=0x40a0ff, emit_strength=8.0, alpha=0.8)
POSTER = M('poster_band', 0xffffff, tex='apartment_poster_band', tile=24, rough=0.6, normal=0.1)
VINYL = M('vinyl', 0xffffff, tex='apartment_vinyl', tile=24, rough=0.5, normal=0.1)
PLANT = M('leaf', 0x2e5a34, tex='leaves', tile=3, rough=0.6)
SKULL = M('skull', 0xe0d8c8, rough=0.6)
WAX = M('wax', 0x1a1a1e, rough=0.5)
FLAME = M('flame', 0xffd27a, emit=0xffa83a, emit_strength=12.0)
EYE = M('eye_white', 0xf4f0ea, rough=0.3)


# ====================================================================== helpers (same toolbox as apartment.py)
FONT = {}


def font(name='Inter-Black'):
    if name not in FONT:
        path = {'Inter-Black': '/usr/share/fonts/opentype/inter/Inter-Black.otf', 'mono': '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'}[name]
        try:
            FONT[name] = bpy.data.fonts.load(path)
        except Exception:
            FONT[name] = None
    return FONT[name]


def label(s, pos, size, m=INK, yaw=0.0, depth=0.04, align='CENTER', upright=True, dyn=None, fnt='Inter-Black', pitch=None):
    cu = bpy.data.curves.new(K._name('lbl'), 'FONT')
    cu.body = s
    cu.size = size
    cu.extrude = depth / 2
    cu.align_x = align
    cu.align_y = 'CENTER'
    cu.resolution_u = 2
    f = font(fnt)
    if f:
        cu.font = f
    o = bpy.data.objects.new(cu.name, cu)
    bpy.context.collection.objects.link(o)
    o.location = B(pos)
    o.rotation_euler = (pitch if pitch is not None else (PI / 2 if upright else 0), 0, yaw)
    bpy.context.view_layer.objects.active = o
    for x in bpy.context.selected_objects:
        x.select_set(False)
    o.select_set(True)
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.object
    K._apply(o)
    return K._finish_obj(o, m, None, dyn)


def vshape(outline, z0, z1, m, col=None, bevel=0.02, dyn=None, plane='xy'):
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
    pts = []
    for (ox, oy, a0) in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + ox + math.cos(a) * r, cy + oy + math.sin(a) * r))
    return pts


def slab(mn, mx, m, col=None, bevel=0.03, **kw):
    return K.slab(mn, mx, m, col=col, bevel=bevel, **kw)


def tilt(o, pivot, rx=0.0, ry=0.0, rz=0.0):
    K.origin_to(o, pivot)
    o.rotation_mode = 'XYZ'
    o.rotation_euler = (rx, -rz, ry)
    K._apply(o)
    return o


def candle(pos, h=3.0, r=0.6):
    x, y, z = pos
    K.lathe([(0, 0), (r, 0), (r, h * 0.92), (r * 0.9, h * 0.97), (r * 0.55, h), (0, h * 0.98)], (x, y, z), WAX, seg=14, col=None)
    for k in range(3):
        a = R.uniform(0, 2 * PI)
        K.box((0.22, h * R.uniform(0.15, 0.35), 0.18), (x + math.cos(a) * r, y + h * 0.82, z + math.sin(a) * r), WAX, bevel=0.06, col=None, yaw=a)
    K.lathe([(0, 0), (0.2, 0.15), (0.26, 0.45), (0.12, 0.85), (0, 1.1)], (x, y + h * 1.05, z), FLAME, seg=10, col=None)


def plant(pos, r=3.0, h=4.0, leaves=8, size=6.0):
    x, y, z = pos
    K.lathe([(0, 0), (r * 0.75, 0), (r, h * 0.9), (r * 1.06, h), (r * 0.98, h), (0, h * 0.94)], (x, y, z), MATTE, seg=20, col=None)
    rr = random.Random(int(x * 13 + z * 7))
    for i in range(leaves):
        a = 2 * PI * i / leaves + rr.uniform(-0.3, 0.3)
        L = size * rr.uniform(0.7, 1.1)
        o = K.extrude([(0, -0.5), (L * 0.8, -0.4), (L, 0), (L * 0.8, 0.4), (0, 0.5)], 0, 0.08, PLANT, bevel=0.0, col=None)
        tilt(o, (0, 0, 0), rz=1.2, ry=a)
        o.location = B((x, y + h * 0.9, z))
        K._apply(o)
    K.col_cyl((x, y, z), r, h)


# ====================================================================== the room around the desk
def room():
    # back wall with posters, LED strip, a floating shelf with figurines
    slab((-90, -64, -38), (120, 80, -34), WALL, col='box', bevel=0, shadow=False)
    slab((-94, -64, -38), (-90, 80, 50), WALL, col='box', bevel=0, shadow=False)
    slab((120, -64, -38), (124, 80, 50), WALL, col='box', bevel=0, shadow=False)
    slab((-94, -66, -38), (124, -64, 60), FLOOR, bevel=0)
    K.box((180, 0.6, 0.4), (15, 56, -33.8), RGB_P, bevel=0.1, col=None)
    # posters: exactly one texture tile (24 m) each
    for (x0, mat) in ((-72, POSTER), (48, VINYL)):
        K.plane((24, 24), (x0 + 12, 24 + 12, -33.9), mat, pitch=90)
        slab((x0 - 0.6, 23.4, -34.0), (x0 + 24.6, 48.6, -33.95), BLACK, bevel=0)
    # floating shelf: a little skull, a gecko plush, game boxes
    slab((-10, 44, -34), (30, 45, -26), M('shelf_wood', 0x3a2418, tex='wood_grain', tile=4, rough=0.45), bevel=0.2)
    K.sphere(3.0, (0, 48, -30), SKULL, seg=14, scale=(1, 1.1, 1.2))
    for ez in (-1.2, 1.2):
        K.sphere(0.8, (2.5, 48.5, -30 + ez), INK, seg=10)
    for k in range(5):
        slab((10 + k * 1.6, 45, -32.5), (11.4 + k * 1.6, 54, -27.5), [KEY_P, RED, BLACK, CAN_A, WHITE][k], bevel=0.1)
    # the two desks: tops, thick edges with an RGB strip, legs going down into the dark
    for (x0, x1) in ((-74, 30), (40, 104)):
        slab((x0, -3, -34), (x1, 0, 30), DESK, col='box', bevel=0.25)
        K.box((x1 - x0 - 1, 0.35, 0.3), ((x0 + x1) / 2, -1.5, 30.1), RGB_C, bevel=0.05, col=None)
        for lx in (x0 + 3, x1 - 3):
            slab((lx - 1.5, -64, 22), (lx + 1.5, -3, 25), BLACK, bevel=0.2)
            slab((lx - 1.5, -64, -30), (lx + 1.5, -3, -27), BLACK, bevel=0.2)
    # invisible walls at the desk's open sides (you can still fall into the cable gap and off the front)
    K.col_box((-75, 0, -34), (-74, 60, 30), cam=0)
    K.col_box((104, 0, -34), (105, 60, 30), cam=0)
    K.col_box((-74, 0, 30), (104, 60, 31), cam=0)
    # the chair back peeking in at the front edge (goth gaming chair) — decoration
    vshape(rrect(30, 40, 8, 6, 35, 10), 44, 48, LEATHER, bevel=1.0)
    vshape(rrect(26, 6, 2, 4, 35, 22), 43.6, 44.2, RED, bevel=0.3)


# ====================================================================== desk B: start, mouse, cans, snack bowl, USB stick
def desk_b():
    K.marker('spawn_nico', (84, 0.45, 24), -PI / 2)
    K.marker('spawn_eileen', (84, 0.45, 21), -PI / 2)
    K.marker('cp_start', (82, 0.45, 22.5))
    # mousepad with a glowing purple edge
    slab((50, 0, -4), (98, 0.4, 28), PAD, col='box', bevel=0.15)
    for (a, b, c, d) in ((50, 98, -4.2, -3.9), (50, 98, 27.9, 28.2), (49.8, 50.1, -4, 28), (97.9, 98.2, -4, 28)):
        K.box((b - a, 0.45, d - c), ((a + b) / 2, 0.2, (c + d) / 2), RGB_P, bevel=0.05, col=None)
    label('VOID//PAD', (90, 0.42, 25), 1.4, M('pad_print', 0x8a70c0, rough=0.6), yaw=0, upright=False, depth=0.02)
    # the mouse: side profile extruded across x, RGB strip, buttons, scroll wheel (a rolling drum)
    mx0, mx1 = 61.0, 67.4
    prof = [(16.8, 0.4), (16.9, 1.4), (15.8, 2.8), (13.0, 3.6), (10.5, 3.6), (8.4, 3.2), (7.0, 2.4), (6.6, 1.2), (7.0, 0.4)]
    vshape(prof, mx0, mx1, BLACK, bevel=0.6, plane='zy')
    vshape([(p, q - 0.06) for (p, q) in [(11.2, 3.6), (8.4, 3.2), (7.0, 2.4), (7.2, 2.1), (8.6, 2.9), (11.2, 3.3)]], 64.25, 64.35, RGB_C, bevel=0.0, plane='zy')
    K.box((0.12, 0.2, 9.4), (64.3, 0.5, 12), RGB_C, bevel=0.0, col=None)
    whl = []
    whl.append(K.cyl(0.95, 0.9, (64.2, 3.45, 9.6), M('wheel_rubber', 0x2a2a30, tex='diamond_plate', tile=0.4, rough=0.8), axis='x', seg=20, col=None))
    K.join(whl, dyn='SCROLL')
    K.marker('scroll', (64.2, 3.45, 9.6))
    label('DPI', (62.6, 3.35, 12.6), 0.5, RGB_M, yaw=0, upright=False, depth=0.02)
    # mouse colliders: a ramp up from the back, the hump, a ramp down to the front
    K.col_ramp((mx0, 0.4, 13.0), (mx1, 3.6, 16.9), axis='z', up=-1)
    K.col_box((mx0, 0.4, 10.4), (mx1, 3.6, 13.0))
    K.col_ramp((mx0, 0.4, 6.8), (mx1, 3.4, 10.4), axis='z', up=1)
    # mouse cable to the back
    K.tube([(64.2, 1.0, 6.6), (64.5, 1.2, 2), (63.5, 0.6, -10), (60, 0.6, -24), (58, 0.6, -33)], 0.35, CABLE)
    # energy drink cans: two standing towers, one lying on its side (a log bridge) with the chip bag on top
    def can(pos, m, h=9.8, r=2.6, standing=True, ylab='VOLT'):
        x, y, z = pos
        prof = [(0, 0), (r * 0.82, 0), (r, 0.5), (r, h - 0.7), (r * 0.82, h - 0.1), (r * 0.8, h), (0, h)]
        if standing:
            K.lathe(prof, (x, y, z), m, seg=24, col=None)
            K.torus(r * 0.8, 0.12, (x, y + h, z), CHROME, seg=24, seg2=4)
            K.box((0.9, 0.12, 0.5), (x + 0.6, y + h + 0.1, z), CHROME, bevel=0.05, col=None)
            label(ylab, (x, y + h * 0.55, z + r + 0.02), 1.3, M('can_txt', 0xf0f0f0, emit=0xd0ff60, emit_strength=0.8), depth=0.04)
            K.col_cyl((x, y, z), r, h)
        else:
            o = K.lathe(prof, (0, 0, 0), m, seg=24, col=None)
            tilt(o, (0, 0, 0), rz=-PI / 2)
            o.location = B((x - h / 2, y + r, z))
            K._apply(o)
            K.col_box((x - h / 2, y, z - r * 0.85), (x + h / 2, y + 2 * r, z + r * 0.85))

    can((78, 0.4, 6), CAN_A)
    can((90, 0, -18), CAN_B, ylab='HEX')
    can((64, 0.4, 4.2), CAN_A, standing=False)
    # dented can tab clutter, crumbs, a sticky note with a heart
    for k in range(14):
        K.sphere(0.3, (R.uniform(55, 95), 0.45, R.uniform(0, 26)), CHIP, seg=6, scale=(1, 0.4, 1))
    # chip bag (breakable) lying on the can: the USB stick is inside
    bag = []
    bag.append(K.box((3.4, 1.6, 2.6), (64, 5.6 + 0.8, 4.2), M('chipbag', 0xd02a3a, tex='plastic', tile=1, rough=0.3, clearcoat=0.6), bevel=0.6, col=None))
    bag.append(K.box((3.6, 0.4, 0.4), (64, 5.6 + 0.8, 2.85), CHROME, bevel=0.1, col=None))
    bag.append(label('CRUNCH', (64, 6.4, 5.52), 0.6, M('bag_txt', 0xffe060, rough=0.5), depth=0.03))
    K.join(bag, dyn='BRK_chips')
    K.marker('usb', (64, 5.6, 4.2))
    # snack bowl full of chips (photo 1 is on the chip mountain)
    K.lathe([(0, 0), (4.0, 0), (6.6, 3.2), (7.4, 5.0), (7.0, 5.0), (6.2, 3.4), (3.8, 0.5), (0, 0.5)], (86, 0, 4), BOWL, seg=32, col=None)
    K.col_cyl((86, 0, 4), 7.0, 4.6)
    for k in range(18):
        a = R.uniform(0, 2 * PI)
        rr = R.uniform(0, 4.5)
        o = K.sphere(1.3, (86 + math.cos(a) * rr, 4.6 + R.uniform(0, 1.6) * (1 - rr / 5), 4 + math.sin(a) * rr), CHIP, seg=10, scale=(1.2, 0.18, 1.0))
        o.rotation_euler = (R.uniform(-0.4, 0.4), R.uniform(-0.4, 0.4), R.uniform(0, PI))
        K._apply(o)
    K.col_cyl((86, 4.6, 4), 3.5, 1.4)
    K.marker('photo1', (86, 6.6, 4))
    # the desk clock (code clue: SAT 13.12) — chunky black, glowing digits
    slab((92, 0, -26), (102, 5.6, -21), BLACK, col='box', bevel=0.6)
    K.box((8.6, 3.6, 0.1), (97, 2.9, -20.95), SCREEN, bevel=0.0, col=None)
    label('23:47', (97, 3.6, -20.88), 1.4, M('clock_digits', 0xff6070, emit=0xff3050, emit_strength=4.0), depth=0.02, fnt='mono')
    label('SAT  13.12', (97, 1.9, -20.88), 0.8, M('clock_digits', 0xff6070), depth=0.02, fnt='mono')
    K.marker('clock', (97, 0, -18))
    # a black candle and a little plant on desk B (it's still them)
    candle((100, 0, 12), 3.4, 0.7)
    candle((101.5, 0, 14), 2.4, 0.6)
    plant((100, 0, -4), 2.6, 3.4, 7, 6)
    # the headphones: ear cups on both desks, the headband arching over the cable gap (the bridge)
    for (cx, side) in ((45, 1), (25, -1)):
        K.cyl(4.2, 2.2, (cx, 0, 2), LEATHER, seg=24, col=None)
        K.cyl(3.6, 0.3, (cx, 2.0, 2), FABRIC, seg=24, col=None)
        K.torus(4.0, 0.25, (cx, 1.4, 2), RGB_M, seg=24, seg2=4)
        K.col_cyl((cx, 0, 2), 4.2, 2.2)
    arch = [(45 - 4.0 + 0.0, 2.6, 2.0)]
    pts = []
    for i in range(13):
        t = i / 12
        x = 41.0 - t * 12.0
        y = 2.2 + math.sin(t * PI) * 7.0 - 0.4
        pts.append((x, y, 2.0))
    K.tube(pts, 1.0, BLACK, seg=8)
    K.tube([(p[0], p[1] + 0.95, p[2]) for p in pts], 0.25, RGB_M, seg=6)
    # walkable arch: many thin boxes following the curve (each step <= 0.3 m, walked up automatically)
    n = 80
    for i in range(n):
        xa, xb = 41.0 - 12.0 * i / n, 41.0 - 12.0 * (i + 1) / n
        t = (i + 0.5) / n
        top = 2.2 + math.sin(t * PI) * 7.0 + 0.6 * math.sin(t * PI) ** 0.5
        K.col_box((xb, top - 0.8, 1.2), (xa, top, 2.8))
    K.marker('arch_b', (44, 2.2, 2))
    K.marker('arch_a', (26, 2.2, 2))


# ====================================================================== desk A: keyboard, monitors, hub, tower, controller
KX0, KZ0, PITCH = -41.0, 7.0, 2.2   # key (row 0, col 0) centre; rows go +z (towards the front)
KTOP = 2.6
ROWS = [
    'ESC F1 F2 F3 F4 F5 F6 F7 F8 F9 F10 F11 F12 PRT SCR PAU DEL',
    '^ 1 2 3 4 5 6 7 8 9 0 ß ´ BSP BSP INS HOM',
    'TAB Q W E R T Z U I O P Ü + RET RET PUP',
    'CAP A S D F G H J K L Ö Ä # RET RET PDN',
    'SHF < Y X C V B N M , . - SHF SHF ↑ END',
    'CTL WIN ALT SPC SPC SPC SPC SPC SPC SPC AGR FN CTL ← ↓ →',
]
MISSING = {(5, 0), (5, 2)}            # Ctrl and Alt fell off: the two Sokoban targets
LOOSE = {(3, 4): 'alt', (2, 6): 'ctl'}  # loose keycaps (crates) lying on top of these keys
ARTISAN = {(3, 1), (4, 6), (2, 4), (1, 8)}  # tall artisan keycaps (walls for the Sokoban)
LETTERS = {'K', 'L', 'O', 'P', 'S', 'I'}   # the password keys are dyn (they sink)


def kxz(r, c):
    return KX0 + c * PITCH, KZ0 + r * PITCH


def keyboard():
    # case: brushed aluminium frame with RGB underglow, a raised bezel (stops crates falling off)
    x0, x1 = KX0 - 2.2, KX0 + 16 * PITCH + 2.2
    z0, z1 = KZ0 - 2.2, KZ0 + 5 * PITCH + 2.2
    slab((x0, 0, z0), (x1, 1.6, z1), ALU, col='box', bevel=0.4)
    for (a, b, c, d) in ((x0, x1, z0, z0 + 1.0), (x0, x1, z1 - 1.0, z1), (x0, x0 + 1.0, z0, z1), (x1 - 1.0, x1, z0, z1)):
        slab((a, 1.6, c), (b, 3.4, d), ALU, col='box', bevel=0.3)
    K.box((x1 - x0 - 1, 0.25, z1 - z0 - 1), ((x0 + x1) / 2, 0.15, (z0 + z1) / 2), RGB_P, bevel=0.05, col=None)
    slab((x0 + 1, 0, z1 + 0.3), (x1 - 1, 1.7, z1 + 4.6), LEATHER, col='box', bevel=0.7)
    label('NIGHT OWL', (x1 - 6, 1.72, z1 + 2.4), 0.6, RGB_P, upright=False, depth=0.02)
    label('KÖNIG MK.II', (x0 + 8, 2.6, z1 + 0.02), 0.9, CHROME, depth=0.04)
    # coiled cable to the back
    K.tube([((x0 + x1) / 2, 1.0, z0), ((x0 + x1) / 2 + 2, 0.8, z0 - 6), ((x0 + x1) / 2 + 8, 0.6, -24), ((x0 + x1) / 2 + 12, 0.6, -33)], 0.4, CABLE_R)
    # the plate between keys (switch tops) at 1.6, keycaps on top
    for r, row in enumerate(ROWS):
        names = row.split(' ')
        c = 0
        while c < len(names):
            n = names[c]
            w = 1
            while c + w < len(names) and names[c + w] == n and n in ('SPC', 'RET', 'BSP', 'SHF'):
                w += 1
            cxk, czk = kxz(r, c + (w - 1) / 2)
            if (r, c) in MISSING:
                # the empty switch: a coloured stem in a socket
                K.box((1.4, 0.3, 1.4), (cxk, 1.75, czk), BLACK, bevel=0.06, col=None)
                K.box((0.5, 0.5, 0.18), (cxk, 2.0, czk), RED, bevel=0.04, col=None)
                K.box((0.18, 0.5, 0.5), (cxk, 2.0, czk), RED, bevel=0.04, col=None)
                K.marker('hole_%d_%d' % (r, c), (cxk, 1.6, czk))
                c += 1
                continue
            tall = (r, c) in ARTISAN
            h = 2.6 if tall else 1.0
            wpx = PITCH * w - 0.24
            m = KEY_P if n in ('ESC', 'RET', 'SPC', 'DEL') else (KEY_W if tall else KEY)
            parts = []
            parts.append(K.box((wpx, h * 0.55, 2.0), (cxk, 1.6 + h * 0.28, czk), m, bevel=0.12, col=None))
            parts.append(K.box((wpx - 0.35, h * 0.5, 1.6), (cxk, 1.6 + h * 0.72, czk - 0.05), m, bevel=0.2, col=None))
            top = 1.6 + h
            if tall:  # artisan keycap: a little skull on top
                parts.append(K.sphere(0.6, (cxk, top + 0.35, czk), SKULL, seg=10, scale=(1, 0.9, 1.1)))
                for ex in (-0.22, 0.22):
                    parts.append(K.sphere(0.15, (cxk + ex, top + 0.45, czk + 0.5), INK, seg=6))
                top += 0.9
            legend = n if n not in ('SPC',) else ''
            if legend and w == 1 or n in ('RET', 'BSP', 'SHF'):
                if c == 0 or names[c - 1] != n:
                    parts.append(label(legend, (cxk, 1.6 + h + 0.01, czk - 0.1), 0.55 if len(legend) < 3 else 0.32, LEGEND, upright=False, depth=0.02))
            if n in LETTERS:
                o = K.join(parts, dyn='KEY_' + n)
                K.marker('key_' + n, (cxk, 1.6 + h, czk))
            else:
                K.join(parts)
                K.col_box((cxk - wpx / 2, 1.6, czk - 1.0), (cxk + wpx / 2, top - (0.9 if tall else 0), czk + 1.0))
                if n in ('ESC', 'DEL'):
                    K.marker('key_' + n, (cxk, 1.6 + h, czk))
            c += w
    # loose keycaps (crates): Ctrl and Alt, purple
    for (r, c), nm in LOOSE.items():
        cxk, czk = kxz(r, c)
        parts = [K.box((2.0, 0.55, 2.0), (cxk, KTOP + 0.28, czk), KEY_P, bevel=0.12, col=None),
                 K.box((1.65, 0.5, 1.6), (cxk, KTOP + 0.72, czk - 0.05), KEY_P, bevel=0.2, col=None),
                 label(nm.upper(), (cxk, KTOP + 1.01, czk - 0.1), 0.5, LEGEND, upright=False, depth=0.02)]
        K.join(parts, dyn='LOOSE_' + nm)
        K.marker('loose_' + nm, (cxk, KTOP, czk))
    K.marker('cp_keys', (KX0 + 16 * PITCH + 4.0, 0, 16))


def monitors():
    # two big monitors on stands (screens are drawn by the game: SCREEN_L / SCREEN_R markers)
    for (cx, w, name, rot) in ((-30.0, 44.0, 'L', 0.0), (12.0, 32.0, 'R', -0.28)):
        parts = []
        h = w * 0.58
        y0 = 9.0
        parts.append(K.slab((cx - w / 2, y0, -24.0), (cx + w / 2, y0 + h, -22.6), BLACK, col=None, bevel=0.5))
        parts.append(K.slab((cx - w / 2 + 1.2, y0 + 1.2, -24.4), (cx + w / 2 - 1.2, y0 + h - 1.2, -22.55), SCREEN, col=None, bevel=0.0))
        parts.append(K.box((w - 2, 0.4, 0.2), (cx, y0 - 0.1, -23.0), RGB_C if name == 'L' else RGB_M, bevel=0.05, col=None))
        parts.append(label('ONYX', (cx, y0 + 0.55, -22.5), 0.6, CHROME, depth=0.02))
        # stand
        parts.append(K.slab((cx - 2.2, 4.0, -27.5), (cx + 2.2, y0 + h * 0.5, -25.2), ALU, col=None, bevel=0.4))
        parts.append(K.slab((cx - 7.0, 0, -30.0), (cx + 7.0, 0.9, -20.0), ALU, col=None, bevel=0.45))
        mon = K.join(parts)
        if rot:
            tilt(mon, (cx, 0, -24), ry=rot)
        K.marker('screen_' + name, (cx, y0 + h / 2, -22.5), rot, w=w - 2.4, h=h - 2.4)
        # colliders: stand base (a low step), neck, panel
        K.col_box((cx - 7.0, 0, -30.0), (cx + 7.0, 0.9, -20.0))
        K.col_box((cx - 2.2, 0.9, -27.5), (cx + 2.2, y0 + h * 0.5, -25.2))
        if not rot:
            K.col_box((cx - w / 2, y0, -24.4), (cx + w / 2, y0 + h, -22.6))
    # sticky note on the left monitor's bezel: the password hint (the last word only Eileen notices)
    slab((-14.6, 13.0, -22.5), (-9.4, 17.2, -22.45), PAPER, bevel=0.0)
    label('PW = my favourite', (-12.0, 16.2, -22.42), 0.45, INK, depth=0.01)
    label('__________', (-12.0, 14.7, -22.42), 0.5, INK, depth=0.01)
    label('(don\'t tell E.)', (-12.0, 13.6, -22.42), 0.35, INK, depth=0.01)
    hint = label('hamster ♥', (-12.0, 15.1, -22.40), 0.62, RED, depth=0.015)
    K.join([hint], dyn='HIDE_pw')
    K.marker('note', (-12.0, 9.0, -19.0))
    # the USB hub on the desk (socket for the stick): a little aluminium tower with glowing ports
    slab((2.0, 0, -15.0), (8.0, 4.8, -11.0), ALU, col='box', bevel=0.5)
    for k in range(3):
        K.box((1.6, 0.6, 0.1), (5.0, 1.2 + k * 1.2, -10.96), INK, bevel=0.05, col=None)
        K.box((1.2, 0.12, 0.08), (5.0, 1.2 + k * 1.2, -10.92), RGB_C, bevel=0.0, col=None)
    K.tube([(5.0, 2.0, -15.0), (6.0, 1.0, -20), (-6, 0.7, -26), (-30, 0.6, -28), (-58, 0.6, -20)], 0.35, CABLE)
    K.marker('hub', (5.0, 0, -9.6))
    # the USB stick (item, Nico carries it): metal plug, purple body, a lanyard
    p = [K.box((1.2, 0.6, 2.6), (0, -200 + 0.3, 0), KEY_P, bevel=0.2, col=None),
         K.box((0.9, 0.4, 1.2), (0, -200 + 0.3, -1.85), CHROME, bevel=0.05, col=None),
         K.box((0.4, 0.08, 0.3), (0, -200 + 0.52, -1.9), INK, bevel=0.0, col=None),
         K.torus(0.35, 0.08, (0, -200 + 0.3, 1.45), CHROME, seg=12, seg2=4),
         label('P2', (0, -200 + 0.62, 0.2), 0.5, LEGEND, upright=False, depth=0.02)]
    o = K.join(p, dyn='ITEM_usb')
    K.origin_to(o, (0, -200, 0))
    # desk A decoration: mug, a candle, a gecko figurine, a second can, a game case stack, tissue box
    K.lathe([(0, 0), (2.0, 0), (2.2, 0.2), (2.2, 5.2), (1.95, 5.2), (1.95, 0.4), (0, 0.4)], (18, 0, 12), M('mug', 0x2a1e2e, rough=0.25, clearcoat=0.6), seg=24, col=None)
    K.torus(1.2, 0.3, (20.4, 2.6, 12), M('mug', 0x2a1e2e), seg=16, seg2=6, axis='z')
    label('P1', (18, 2.8, 14.22), 1.1, SKULL, depth=0.04)
    K.col_cyl((18, 0, 12), 2.2, 5.2)
    candle((-62, 0, 20), 4.0, 0.8)
    candle((-59.5, 0, 22), 2.6, 0.6)
    # gecko figurine (Nanami's cousin) on the tower side
    gk = M('gecko', 0xe8c070, tex='zoo_gecko', tile=1.2, rough=0.5) if 'zoo_gecko' in __import__('textures').TEXTURES else M('gecko', 0xe8c070, rough=0.5)
    K.sphere(1.4, (-48, 1.0, 24), gk, seg=14, scale=(1.0, 0.6, 1.8))
    K.sphere(0.9, (-48, 1.4, 26.2), gk, seg=12, scale=(1.0, 0.75, 1.1))
    K.tube([(-48, 0.6, 22.6), (-47.2, 0.4, 20.8), (-46.2, 0.3, 19.8)], 0.35, gk)
    for (ex, ez) in ((-0.55, 26.8), (0.55, 26.8)):
        K.sphere(0.2, (-48 + ex, 1.75, ez), INK, seg=6)
    for k in range(4):
        slab((-1 + R.uniform(-0.3, 0.3), k * 1.0, 22 + R.uniform(-0.3, 0.3)), (7, k * 1.0 + 0.95, 28), [KEY_P, RED, BLACK, CAN_A][k], bevel=0.1)
        label(['NEON DRIFT', 'BAT CASTLE III', 'GOTH KART', 'CO-OP ODYSSEY'][k], (3, k * 1.0 + 0.5, 28.05), 0.4, SILK, depth=0.01)
    K.col_box((-1.3, 0, 21.7), (7.3, 4.0, 28.3))
    K.marker('photo2', (3, 4.6, 25))
    # the PC tower (west end): black case, glass side, RGB fans glowing inside, front panel
    tx0, tx1, tz0, tz1, th = -72.0, -56.0, -30.0, 6.0, 36.0
    slab((tx0, 0, tz0), (tx1 - 0.6, th, tz1), M('case', 0x16161c, tex='metal', tile=4, rough=0.35, metal=0.6), col='box', bevel=0.8)
    slab((tx1 - 0.7, 1.0, tz0 + 1.0), (tx1 - 0.4, th - 1.0, tz1 - 1.0), GLASS, bevel=0.1)
    for (fy, fz, m) in ((28, -24, RGB_P), (28, -14, RGB_C), (28, -4, RGB_M)):
        K.torus(3.6, 0.35, (tx1 - 1.2, fy, fz), m, seg=28, seg2=6, axis='x')
        K.cyl(3.2, 0.3, (tx1 - 1.2, fy, fz), MATTE, axis='x', seg=24, col=None)
    K.box((0.2, 6, 14), (tx1 - 1.0, 8, -10), M('gpu_glow', 0x8040ff, emit=0x6020ff, emit_strength=2.0), bevel=0.1, col=None)
    K.box((0.3, 0.4, tz1 - tz0 - 2), (tx1 - 0.8, th - 1.5, (tz0 + tz1) / 2), RGB_C, bevel=0.05, col=None)
    K.cyl(1.2, 0.3, ((tx0 + tx1) / 2, th, 2.5), CHROME, seg=20, col=None)   # power button on top
    K.torus(1.2, 0.12, ((tx0 + tx1) / 2, th + 0.2, 2.5), RGB_C, seg=20, seg2=4)
    # the gaming controller (final QTE: stand on A and B)
    cx, cz = 18.0, 22.0
    body = rrect(14, 7, 3.0, 6, cx, cz)
    K.extrude([(p, q) for (p, q) in body], 0, 2.6, M('controller', 0x1c1a22, tex='plastic', tile=1, rough=0.4), bevel=0.6, col=None)
    for s in (-1, 1):
        K.cyl(3.0, 2.0, (cx + s * 5.0, 0, cz + 3.0), M('controller', 0x1c1a22), seg=20, col=None)
        K.cyl(1.0, 0.8, (cx + s * 3.0 - 1, 2.6, cz - 0.6), INK, seg=16, col=None)   # sticks
        K.cyl(0.8, 0.4, (cx + s * 3.0 - 1, 3.4, cz - 0.6), MATTE, seg=16, col=None)
    K.col_box((cx - 7, 0, cz - 3.5), (cx + 7, 2.6, cz + 3.5))
    for (bx, bz, m, t) in ((cx + 4.6, cz - 1.4, RGB_G, 'A'), (cx + 5.8, cz - 2.6, RED, 'B'), (cx + 3.4, cz - 2.6, RGB_C, 'X'), (cx + 4.6, cz - 3.6, M('btn_y', 0xffd040, emit=0xffc020, emit_strength=2.0), 'Y')):
        if t in ('A', 'B'):
            o = K.cyl(0.62, 0.35, (bx, 2.6, bz), m, seg=16, col=None)
            o.name = 'tmpbtn'
            K.join([o], dyn='BTN_' + t)
            K.marker('btn_' + t, (bx, 2.6, bz))
        else:
            K.cyl(0.55, 0.3, (bx, 2.6, bz), m, seg=14, col=None)
    K.box((2.4, 0.3, 0.6), (cx - 4.0, 2.7, cz - 2.2), M('dpad', 0x2a2a30, rough=0.5), bevel=0.1, col=None)
    K.box((0.6, 0.3, 2.4), (cx - 4.0, 2.7, cz - 2.2), M('dpad', 0x2a2a30), bevel=0.1, col=None)
    K.box((4, 0.2, 0.3), (cx, 2.62, cz - 3.4), RGB_P, bevel=0.05, col=None)
    K.marker('controller', (cx, 2.6, cz))
    K.marker('cp_desk_a', (24, 0, 6))


# ====================================================================== PC INTERIOR: Motherboard City (offset x 400)
X0 = 400.0


def interior():
    # the motherboard floor, golden traces, the case walls rising into the dark (honeycomb mesh)
    slab((X0 - 62, -2, -62), (X0 + 62, 0, 62), PCB, col='box', bevel=0)
    rr = random.Random(11)
    for k in range(70):
        if rr.random() < 0.5:
            x = rr.uniform(X0 - 58, X0 + 58)
            z0 = rr.uniform(-58, 50)
            K.box((0.35, 0.04, rr.uniform(6, 22)), (x, 0.02, z0 + 6), TRACE, bevel=0, col=None)
        else:
            z = rr.uniform(-58, 58)
            x0 = rr.uniform(X0 - 58, X0 + 40)
            K.box((rr.uniform(6, 22), 0.04, 0.35), (x0 + 6, 0.02, z), TRACE, bevel=0, col=None)
    for k in range(40):
        K.cyl(0.4, 0.06, (rr.uniform(X0 - 58, X0 + 58), 0, rr.uniform(-58, 58)), GOLD, seg=8, col=None)
    wallm = M('case_wall', 0x101016, tex='diamond_plate', tile=6, rough=0.4, metal=0.6)
    for (mn, mx) in (((X0 - 64, 0, -64), (X0 - 62, 70, 64)), ((X0 + 62, 0, -64), (X0 + 64, 70, 64)), ((X0 - 64, 0, -64), (X0 + 64, 70, -62)), ((X0 - 64, 0, 62), (X0 + 64, 70, 64))):
        slab(mn, mx, wallm, col='box', bevel=0, shadow=False)
    for (z, m) in ((-61.8, RGB_P), (61.8, RGB_C)):
        K.box((124, 0.5, 0.3), (X0, 3.0, z), m, bevel=0.05, col=None)
        K.box((124, 0.5, 0.3), (X0, 30.0, z), m, bevel=0.05, col=None)
    for (x, m) in ((X0 - 61.8, RGB_M), (X0 + 61.8, RGB_P)):
        K.box((0.3, 0.5, 124), (x, 3.0, 0), m, bevel=0.05, col=None)
    # arrival: the USB header (white connector block with gold pins)
    slab((X0 - 6, 0, 52), (X0 + 6, 3.0, 58), WHITE, col='box', bevel=0.3)
    for k in range(5):
        K.box((0.5, 1.6, 0.5), (X0 - 4 + k * 2, 3.6, 55), GOLD, bevel=0.05, col=None)
    label('USB_3.2', (X0, 3.02, 53.5), 0.8, INK, upright=False, depth=0.02)
    K.marker('arrive_nico', (X0 - 2, 0, 48), PI)
    K.marker('arrive_eileen', (X0 + 2, 0, 48), PI)
    K.marker('cp_city', (X0, 0, 46))

    # --- capacitor plaza (south): capacitors, chips (two hide digits Eileen notices), glitch bugs
    def capacitor(x, z, r=1.6, h=5.0, m=CAP):
        K.lathe([(0, 0), (r, 0), (r, h - 0.3), (r * 0.94, h), (0, h)], (x, 0, z), m, seg=18, col=None)
        K.box((r * 1.4, 0.06, 0.18), (x, h + 0.01, z), SILK, bevel=0, col=None)
        K.box((0.18, 0.06, r * 1.4), (x, h + 0.01, z), SILK, bevel=0, col=None)
        K.cyl(r * 1.02, 0.5, (x, h * 0.3, z), M('cap_band', 0x3a3a6a, rough=0.4), seg=18, col=None)
        K.col_cyl((x, 0, z), r, h)

    for (x, z, h) in ((X0 - 20, 40, 5), (X0 - 16, 40, 5), (X0 - 20, 36, 5), (X0 + 18, 30, 7), (X0 + 22, 30, 7), (X0 + 26, 30, 7), (X0 - 34, 22, 9), (X0 - 30, 22, 9), (X0 + 8, 12, 4), (X0 + 12, 12, 4)):
        capacitor(x, z, 1.6, h)

    def chip(cx, cz, w, d, h=1.6, txt='', num=None):
        slab((cx - w / 2, 0, cz - d / 2), (cx + w / 2, h, cz + d / 2), PCB_B, col='box', bevel=0.15)
        n = int(w / 1.2)
        for k in range(n):
            px = cx - w / 2 + 0.6 + k * (w - 1.2) / max(1, n - 1)
            for s in (-1, 1):
                K.box((0.35, 0.5, 1.0), (px, 0.25, cz + s * (d / 2 + 0.35)), CHROME, bevel=0.05, col=None)
        if txt:
            label(txt, (cx, h + 0.01, cz), min(1.0, w / max(4, len(txt)) * 1.4), SILK, upright=False, depth=0.02)
        K.cyl(0.3, 0.05, (cx - w / 2 + 0.8, h, cz + d / 2 - 0.8), SILK, seg=8, col=None)
        if num:
            o = label(num, (cx, h + 0.02, cz + d * 0.28), 1.6, M('hidden_digit', 0xffe080, emit=0xffc040, emit_strength=3.0), upright=False, depth=0.03)
            return o

    chip(X0 - 6, 34, 10, 6, 1.8, 'NVME-CTRL')
    d1 = chip(X0 + 10, 42, 8, 6, 1.6, 'AUDIO ALC', '4')
    K.join([d1], dyn='HIDE_d1')
    d2 = chip(X0 - 30, 46, 8, 8, 1.6, 'LAN I225', '7')
    K.join([d2], dyn='HIDE_d2')
    K.marker('digit1', (X0 + 10, 1.6, 42))
    K.marker('digit2', (X0 - 30, 1.6, 46))
    chip(X0 + 30, 46, 12, 8, 2.2, 'SUPER I/O')
    K.marker('bugs_plaza', (X0, 0, 36))

    # --- RAM skyscrapers (east): four sticks of rising height; jump stick to stick
    ram_h = (7.0, 8.5, 10.0, 11.5)
    for i, h in enumerate(ram_h):
        x = X0 + 23.4 + i * 4.6
        z0, z1 = -24.0, 6.0
        # slot (black, with white latches)
        slab((x - 1.6, 0, z0 - 1.0), (x + 1.6, 1.6, z1 + 1.0), BLACK, col='box', bevel=0.2)
        for zz in (z0 - 1.6, z1 + 1.6):
            slab((x - 1.0, 0, zz - 0.6), (x + 1.0, 3.4, zz + 0.6), WHITE, col='box', bevel=0.2)
        # the stick: PCB core, black heat spreaders, chips as windows, an RGB light bar on top
        slab((x - 1.4, 1.6, z0), (x + 1.4, h, z1), M('ram_spreader', 0x1a1a22, tex='diamond_plate', tile=2, rough=0.35, metal=0.7), col='box', bevel=0.25)
        for k in range(6):
            zz = z0 + 2.4 + k * 4.8
            for s in (-1, 1):
                K.box((0.12, 2.4, 3.2), (x + s * 1.45, 1.6 + (h - 1.6) * 0.45, zz), PCB_B, bevel=0.05, col=None)
                for wy in range(int((h - 3) / 1.6)):
                    K.box((0.06, 0.4, 2.4), (x + s * 1.52, 2.6 + wy * 1.6, zz), WARM if (wy + k + i) % 3 else RGB_C, bevel=0, col=None)
        K.box((2.6, 0.5, z1 - z0 - 0.4), (x, h + 0.25, (z0 + z1) / 2), [RGB_P, RGB_C, RGB_M, RGB_G][i], bevel=0.15, col=None)
        label('DDR5', (x + 1.48, h - 1.2, z1 - 4), 0.9, CHROME, yaw=PI / 2, depth=0.03)
        K.col_box((x - 1.4, h, z0), (x + 1.4, h + 0.5, z1))
    # the first step: a big capacitor bank beside stick 1
    slab((X0 + 14.5, 0, 2), (X0 + 21.5, 2.0, 7), FIN, col='box', bevel=0.2)
    for k in range(6):
        K.box((6.6, 0.12, 4.6), (X0 + 18, 2.05 + 0.0, 4.5), FIN, bevel=0, col=None) if k == 0 else K.box((0.12, 1.6, 4.6), (X0 + 15.2 + k * 1.1, 1.2, 4.5), FIN, bevel=0, col=None)
    slab((X0 + 16, 0, -6), (X0 + 20.5, 4.0, 2), CAP, col='box', bevel=0.4)
    slab((X0 + 16, 4.0, -6), (X0 + 21.2, 6.2, -2), CAP, col='box', bevel=0.4)
    K.marker('ram_top', (X0 + 37.2, 12.0, -9))

    # --- the CPU cooler (centre): heatpipes, a tall fin stack, a fan on its side, a brand plate on top
    ccx, ccz = X0 - 2, -6
    slab((ccx - 9, 0, ccz - 9), (ccx + 9, 1.6, ccz + 9), ALU, col='box', bevel=0.3)        # socket retention
    for k in range(4):
        px = ccx - 4.5 + k * 3
        K.tube([(px, 1.6, ccz), (px, 6, ccz), (px, 26, ccz)], 0.55, COPPER, seg=8)
    for k in range(22):
        y = 5.0 + k * 1.0
        K.box((16, 0.12, 12), (ccx, y, ccz), FIN, bevel=0, col=None)
    slab((ccx - 8.2, 27.0, ccz - 6.2), (ccx + 8.2, 28.0, ccz + 6.2), BLACK, col='box', bevel=0.3)
    label('FROSTBITE', (ccx, 28.02, ccz), 1.4, RGB_C, upright=False, depth=0.04)
    K.col_box((ccx - 8, 1.6, ccz - 6), (ccx + 8, 27.0, ccz + 6))
    # its fan (vertical, facing +z) with an RGB ring
    K.cyl(9.0, 1.2, (ccx, 16, ccz + 6.7), BLACK, axis='z', seg=28, col=None)
    K.torus(8.4, 0.3, (ccx, 16, ccz + 7.4), RGB_C, seg=36, seg2=4, axis='z')
    fb = []
    for k in range(7):
        a = k * 2 * PI / 7
        b = K.box((7.2, 0.12, 2.0), (ccx + math.cos(a) * 4.0, 16 + math.sin(a) * 4.0, ccz + 7.5), M('fan_blade', 0x2a2a34, alpha=0.9, rough=0.3), bevel=0.05, col=None)
        b.rotation_euler = (0.3, 0, 0)
        K._apply(b)
        tilt(b, (ccx, 16, ccz + 7.5), rz=a)
        fb.append(b)
    fb.append(K.cyl(1.6, 0.8, (ccx, 16, ccz + 7.6), BLACK, axis='z', seg=16, col=None))
    fan = K.join(fb, dyn='COOLER_fan')
    K.origin_to(fan, (ccx, 16, ccz + 7.5))
    K.marker('photo3', (X0 - 50.5, 25.0, -4))

    # --- the GPU (west): lying on its back, three fans facing up = updrafts to the cable highway
    gx0, gx1, gz0, gz1 = X0 - 56, X0 - 24, -16, 8
    slab((gx0, 0, gz0), (gx1, 5.0, gz1), M('gpu_shroud', 0x1a1a20, tex='metal', tile=4, rough=0.3, metal=0.7), col='box', bevel=0.6)
    slab((gx0 + 0.5, 5.0, gz0 + 0.5), (gx1 - 0.5, 5.4, gz1 - 0.5), ALU, bevel=0.1)
    label('RTX', (gx1 - 3.0, 2.5, gz1 + 0.02), 1.6, RGB_G, depth=0.05)
    K.box((gx1 - gx0 - 2, 0.4, 0.2), ((gx0 + gx1) / 2, 4.6, gz1 + 0.05), RGB_G, bevel=0.05, col=None)
    for k in range(3):
        fx = gx0 + 5.5 + k * 10.5
        fz = (gz0 + gz1) / 2
        K.torus(4.6, 0.35, (fx, 5.5, fz), RGB_G, seg=32, seg2=4)
        K.cyl(4.4, 0.2, (fx, 5.2, fz), MATTE, seg=28, col=None)
        fb = []
        for j in range(9):
            a = j * 2 * PI / 9
            b = K.box((3.8, 0.1, 1.5), (fx + math.cos(a) * 2.3, 5.7, fz + math.sin(a) * 2.3), M('fan_blade', 0x2a2a34), bevel=0.04, col=None)
            b.rotation_euler = (0.35, 0, 0)
            K._apply(b)
            tilt(b, (fx, 5.7, fz), ry=-a)
            fb.append(b)
        fb.append(K.cyl(1.4, 0.5, (fx, 5.4, fz), BLACK, seg=16, col=None))
        o = K.join(fb, dyn='GPU_fan%d' % (k + 1))
        K.origin_to(o, (fx, 5.6, fz))
        K.marker('gpu_fan%d' % (k + 1), (fx, 5.4, fz))
    # PCIe slot + a support bracket ramp up onto the GPU
    slab((gx0 + 2, 0, gz1), (gx1 - 2, 1.6, gz1 + 2.4), BLACK, col='box', bevel=0.2)
    slab((gx1, 0, -6), (gx1 + 4, 2.6, 0), ALU, col='box', bevel=0.3)
    K.marker('gpu_top', (gx1 - 4, 5.4, -4))
    K.marker('cp_gpu', (gx1 + 6, 0, -2))

    # --- the cable highway: a fat braided 24-pin bundle from a bracket beside fan 3 to the PSU lid
    hy = 24.0
    slab((X0 - 24, hy - 0.6, -8), (X0 - 16, hy + 0.9, 0), ALU, col='box', bevel=0.2)
    label('24-PIN', (X0 - 20, hy + 0.92, -4), 1.0, RGB_C, upright=False, depth=0.03)
    pts = [(X0 - 20, hy, -8), (X0 - 20, hy, -27), (X0 - 14, hy - 1.6, -30), (X0 + 2, 18.0, -30)]
    for k, off in enumerate((-1.2, 0, 1.2)):
        K.tube([(p[0] + off, p[1], p[2]) for p in pts], 0.9, [CABLE, CABLE_R, CABLE][k], seg=8)
    K.col_box((X0 - 22.4, hy - 0.4, -32), (X0 - 17.6, hy + 0.9, -7))
    K.col_ramp((X0 - 17.6, 18.6, -32), (X0 + 2, hy + 0.9, -28), axis='x', up=-1)
    K.marker('highway', (X0 - 20, hy + 0.9, -4))
    K.marker('ram_zip_end', (X0 - 26, 5.4, -4))
    # --- the PSU (north): a box with a grille top; inside the core: timed light bridges over a spark pit
    px0, px1, pz0, pz1, ph = X0 - 6, X0 + 46, -60, -26, 18.0
    shell = M('psu_shell', 0x1e1e24, tex='diamond_plate', tile=3, rough=0.4, metal=0.7)
    slab((px0, 0, pz0), (px1, 2.0, pz1), shell, col='box', bevel=0.3)                    # floor
    slab((px0, 0, pz0), (px1, ph, pz0 + 1.2), shell, col='box', bevel=0.3, shadow=False)   # back
    slab((px0, 0, pz1 - 1.2), (px1, ph, pz1), shell, col='box', bevel=0.3, shadow=False)   # front (towards the city)
    slab((px0, 0, pz0), (px0 + 1.2, ph, pz1), shell, col='box', bevel=0.3, shadow=False)
    slab((px1 - 1.2, 0, pz0), (px1, ph, pz1), shell, col='box', bevel=0.3, shadow=False)
    # the lid: grille panels with a hole above the entry, a big stopped fan as decoration
    for (mn, mx) in (((px0, ph, pz0), (X0 - 1, ph + 0.6, pz1)), ((X0 - 1, ph, pz0), (X0 + 5, ph + 0.6, -46)),
                     ((X0 + 5, ph, pz0), (X0 + 37, ph + 0.6, pz1)), ((X0 + 43, ph, pz0), (px1, ph + 0.6, pz1)),
                     ((X0 + 37, ph, pz0), (X0 + 43, ph + 0.6, -49)), ((X0 + 37, ph, -43), (X0 + 43, ph + 0.6, pz1))):
        slab(mn, mx, PSU, col='box', bevel=0.2, shadow=False)
    K.torus(10, 0.5, (X0 + 26, ph + 0.7, -43), CHROME, seg=36, seg2=6)
    for k in range(6):
        K.box((19, 0.25, 0.4), (X0 + 26, ph + 0.75, -48 + k * 2), CHROME, bevel=0.05, col=None)
    label('1000W  PLATINUM', (X0 + 26, ph + 0.62, -31), 1.6, GOLD, upright=False, depth=0.04)
    K.marker('psu_hole', (X0 + 2, ph + 0.6, -44))
    # inside: entry ledge (y 8) under the hole, pit with sparks, buttons and light bridges, exit ledge
    slab((X0 - 4.8, 2.0, -46), (X0 + 9, 8.0, -28), M('coil', 0x2a2a30, tex='metal', tile=2, rough=0.4, metal=0.6), col='box', bevel=0.3)
    for k in range(3):
        K.torus(2.4, 0.9, (X0 + 2 + k * 0.0, 8.0 + 1.0 + k * 0.0, -36 + k * 4), COPPER, seg=20, seg2=8, axis='x')
    K.marker('psu_entry', (X0 + 2, 8.0, -40))
    K.marker('cp_psu', (X0 + 2, 8.0, -34))
    # pit floor (sparks: kill), two gaps bridged by timed light bridges, middle island, far ledge
    K.col_box((X0 + 9, 2.0, -58.8), (px1 - 1.2, 2.6, -27.2), kill=1, cam=0)
    K.plane((px1 - 1.2 - X0 - 9, 31.6), ((X0 + 9 + px1 - 1.2) / 2, 2.4, -43), M('spark_floor', 0x2040a0, tex='circuit', tile=4, emit=0x2060ff, emit_strength=1.4, rough=0.3))
    slab((X0 + 19, 2.0, -46), (X0 + 25, 8.0, -36), M('coil', 0x2a2a30), col='box', bevel=0.3)   # island
    slab((X0 + 35, 2.0, -50), (px1 - 1.2, 8.0, -28), M('coil', 0x2a2a30), col='box', bevel=0.3)  # far ledge
    for (bx, bz) in ((X0 + 7, -42), (X0 + 22, -38), (X0 + 37, -40)):
        K.marker('psu_btn_%d' % int(bx - X0), (bx, 8.0, bz))
    holo = M('holo', 0x80d8ff, emit=0x40b0ff, emit_strength=3.0, alpha=0.55, rough=0.1)
    for (i, bx) in ((1, X0 + 14), (2, X0 + 30)):
        bp = [K.slab((bx - 5.2, 7.7, -43), (bx + 5.2, 8.0, -39), holo, col=None, bevel=0.05)]
        for zz in (-43.1, -38.9):
            bp.append(K.box((10.4, 0.15, 0.15), (bx, 8.9, zz), RGB_C, bevel=0, col=None))
            for k in range(6):
                bp.append(K.box((0.1, 0.9, 0.1), (bx - 5 + k * 2, 8.45, zz), RGB_C, bevel=0, col=None))
        for k in range(5):
            bp.append(K.box((0.15, 0.05, 3.8), (bx - 4 + k * 2, 8.02, -41), RGB_C, bevel=0, col=None))
        K.join(bp, dyn='BRIDGE%d' % i)
        K.marker('bridge%d' % i, (bx, 8.0, -41))
    # tall capacitors and coils in the pit (the sparks jump between them)
    for (x, z) in ((X0 + 12, -52), (X0 + 16, -30), (X0 + 28, -54), (X0 + 31, -30)):
        K.lathe([(0, 0), (2.2, 0), (2.2, 12), (2.05, 12.5), (0, 12.5)], (x, 2.0, z), CAP, seg=18, col=None)
        K.col_cyl((x, 2.0, z), 2.2, 12.5)
    # antivirus lever on the far ledge, the exit ramp up through a gap in the PSU's side
    K.marker('lever_av', (X0 + 42, 8.0, -36))
    slab((px1 - 1.2, 8.0, -36), (px1 + 0.2, 16.0, -32), INK, bevel=0)   # dark doorway look
    K.col_box((px1 - 1.3, 8.0, -36), (px1 + 0.1, 16.0, -32))
    K.marker('psu_exit', (X0 + 40, 8.0, -30))
    # lift: from the far ledge up and out of the PSU (a fan-blown elevator plate)
    K.marker('lift_lo', (X0 + 40, 8.0, -46))
    K.marker('lift_hi', (X0 + 40, 18.6, -46))
    lp = [K.slab((X0 + 37.5, 7.6, -48.5), (X0 + 42.5, 8.0, -43.5), ALU, col=None, bevel=0.15),
          K.torus(2.2, 0.15, (X0 + 40, 8.05, -46), RGB_C, seg=24, seg2=4)]
    K.join(lp, dyn='PSU_lift')

    # --- the BIOS chip (north-east): a chip building with a door, a terminal inside
    bx0, bx1, bz0, bz1 = X0 + 44, X0 + 60, -22, -6
    slab((bx0, 0, bz0), (bx1, 9.0, bz1), PCB_B, col=None, bevel=0.3)
    for k in range(6):
        for s in (-1, 1):
            K.box((0.6, 1.2, 1.6), (bx0 + 1.4 + k * 2.4, 0.6, (bz0 if s < 0 else bz1) + s * 0.8), CHROME, bevel=0.05, col=None)
    label('BIOS', (X0 + 52, 9.02, -15), 3.0, SILK, upright=False, depth=0.05)
    label('AMI 2026', (X0 + 52, 9.02, -11.5), 1.0, SILK, upright=False, depth=0.03)
    # walls as colliders around a hollow room (door on the south face, z = -8)
    K.col_box((bx0, 0, bz0), (bx1, 9, bz0 + 1))
    K.col_box((bx0, 0, bz0), (bx0 + 1, 9, bz1))
    K.col_box((bx1 - 1, 0, bz0), (bx1, 9, bz1))
    K.col_box((bx0, 0, bz1 - 1), (X0 + 49, 9, bz1))
    K.col_box((X0 + 55, 0, bz1 - 1), (bx1, 9, bz1))
    K.col_box((X0 + 49, 6, bz1 - 1), (X0 + 55, 9, bz1))
    K.col_box((bx0, 8, bz0), (bx1, 9, bz1))
    dr = [K.slab((X0 + 49, 0, bz1 - 0.9), (X0 + 55, 6, bz1 - 0.3), M('bios_door', 0x2a2a34, tex='metal', tile=2, rough=0.3, metal=0.7), col=None, bevel=0.1),
          K.box((5, 0.3, 0.1), (X0 + 52, 5.2, bz1 - 0.25), RGB_M, bevel=0.0, col=None)]
    K.join(dr, dyn='BIOS_door')
    K.marker('bios_lock', (X0 + 52, 0, bz1 + 2.0))
    K.marker('bios_in', (X0 + 52, 0, -14))
    # inside: a glowing terminal (blue BIOS screen look)
    slab((X0 + 46, 0, -20.5), (X0 + 58, 6.5, -19.5), M('bios_screen', 0x1030a0, emit=0x2050ff, emit_strength=2.5), bevel=0.1)
    label('ENTER SETUP', (X0 + 52, 5.0, -19.45), 0.7, M('bios_txt', 0xffffff, emit=0xffffff, emit_strength=3.0), depth=0.02, fnt='mono')
    label('> BOOT: GAME_NIGHT.EXE', (X0 + 52, 3.6, -19.45), 0.5, M('bios_txt', 0xffffff), depth=0.02, fnt='mono')
    K.marker('cp_bios', (X0 + 46, 0, 10))
    K.marker('virus', (X0 + 52, 0, 1))

    # cables lying around the city, standoffs, a CMOS battery (a giant coin), M.2 drive, jumpers
    K.cyl(6.0, 1.2, (X0 - 30, 0, -40), CHROME, seg=32, col='cyl')
    label('CR2032  3V', (X0 - 30, 1.22, -40), 1.2, INK, upright=False, depth=0.03)
    slab((X0 - 22, 0, 22), (X0 + 4, 1.2, 28), PCB_B, col='box', bevel=0.15)
    label('M.2  2TB', (X0 - 9, 1.22, 25), 1.4, SILK, upright=False, depth=0.03)
    for (x, z) in ((X0 - 58, -58), (X0 + 58, -58), (X0 - 58, 58), (X0 + 58, 58), (X0, 0)):
        pass
    for k in range(4):
        z = 20 - k * 12
        K.tube([(X0 - 58, 0.6, z), (X0 - 50, 2.0, z + 2), (X0 - 46, 0.6, z + 6)], 0.6, [CABLE, CABLE_R][k % 2], seg=6)


# ====================================================================== templates: bugs, virus, reel, lantern
def templates():
    Y = -200
    # glitch bug: a glossy beetle with pixel eyes (two square emissive eyes), six legs, glitchy RGB back stripe
    p = []
    shell = M('bug_shell', 0x1a1030, rough=0.15, clearcoat=1.0)
    p.append(K.sphere(0.7, (0, Y + 0.6, 0), shell, seg=14, scale=(0.9, 0.55, 1.2)))
    p.append(K.sphere(0.42, (0, Y + 0.55, 0.85), M('bug_head', 0x0e0e18, rough=0.3), seg=10, scale=(1, 0.8, 0.8)))
    p.append(K.box((0.08, 0.06, 1.5), (0, Y + 0.98, -0.05), RGB_M, bevel=0, col=None))
    for s in (-1, 1):
        p.append(K.box((0.2, 0.2, 0.06), (s * 0.18, Y + 0.65, 1.2), RGB_G, bevel=0, col=None))
        for k in range(3):
            p.append(K.tube([(s * 0.45, Y + 0.45, -0.4 + k * 0.4), (s * 0.85, Y + 0.5, -0.5 + k * 0.45), (s * 1.0, Y + 0.0, -0.55 + k * 0.5)], 0.05, INK, seg=4))
        p.append(K.tube([(s * 0.15, Y + 0.8, 1.15), (s * 0.35, Y + 1.25, 1.45), (s * 0.5, Y + 1.35, 1.4)], 0.035, INK, seg=4))
        p.append(K.box((0.12, 0.12, 0.12), (s * 0.5, Y + 1.38, 1.4), RGB_C, bevel=0, col=None))
    o = K.join(p, dyn='EN_bug')
    K.origin_to(o, (0, Y, 0))
    # virus (boss-lite): a spiky red/black orb-cage with a shield ring and an evil pixel face
    p = []
    core = M('virus', 0x3a0814, emit=0xff2040, emit_strength=1.2, rough=0.3)
    p.append(K.sphere(1.6, (0, Y + 2.4, 0), core, seg=16))
    for k in range(14):
        a, b = R.uniform(0, 2 * PI), R.uniform(-0.9, 0.9)
        d = (math.cos(a) * math.sqrt(1 - b * b), b, math.sin(a) * math.sqrt(1 - b * b))
        tip = (d[0] * 2.8, Y + 2.4 + d[1] * 2.8, d[2] * 2.8)
        base = (d[0] * 1.4, Y + 2.4 + d[1] * 1.4, d[2] * 1.4)
        p.append(K.tube([base, tip], 0.22, INK, seg=4))
    for s in (-1, 1):
        p.append(K.box((0.45, 0.45, 0.1), (s * 0.55, Y + 2.7, 1.58), M('virus_eye', 0xffffff, emit=0xffe0f0, emit_strength=5.0), bevel=0, col=None))
    p.append(K.box((1.2, 0.18, 0.1), (0, Y + 1.9, 1.58), M('virus_eye', 0xffffff), bevel=0, col=None))
    p.append(K.torus(2.4, 0.12, (0, Y + 2.4, 0), M('virus_shield', 0x60c0ff, emit=0x40a0ff, emit_strength=4.0, alpha=0.7), seg=32, seg2=4))
    o = K.join(p, dyn='EN_virus')
    K.origin_to(o, (0, Y, 0))
    # checkpoint marker: a tiny pixel-heart lantern on a cable post
    p = [K.cyl(0.05, 1.3, (0, Y, 0), INK, seg=6, col=None),
         K.box((0.36, 0.05, 0.36), (0, Y + 1.3, 0), INK, bevel=0.01, col=None)]
    heart = [(0, -0.2), (-0.25, 0.05), (-0.25, 0.18), (-0.13, 0.27), (0, 0.18), (0.13, 0.27), (0.25, 0.18), (0.25, 0.05)]
    h = vshape([(x, y + 1.6 + Y) for (x, y) in heart], -0.08, 0.08, M('cp_flame', 0x40202a, emit=0x000000, emit_strength=0.0), bevel=0.02)
    p.append(h)
    o = K.join(p, dyn='CP_lamp')
    K.origin_to(o, (0, Y, 0))
    # the reel piece
    p = []
    reel = M('reel', 0x3a3a46, rough=0.25, metal=0.8)
    p.append(K.cyl(1.4, 0.12, (0, Y, -0.2), reel, axis='z', seg=36, col=None))
    p.append(K.cyl(1.4, 0.12, (0, Y, 0.2), reel, axis='z', seg=36, col=None))
    p.append(K.cyl(1.0, 0.3, (0, Y, 0), M('film', 0x2a1e18, rough=0.3), axis='z', seg=36, col=None))
    p.append(K.cyl(0.25, 0.5, (0, Y, 0), CHROME, axis='z', seg=12, col=None))
    for k in range(5):
        a = k * 2 * PI / 5
        for zz in (-0.26, 0.26):
            p.append(K.cyl(0.32, 0.2, (math.cos(a) * 0.8, Y + math.sin(a) * 0.8, zz), INK, axis='z', seg=12, col=None))
    p.append(K.tube([(1.0, Y, 0), (1.3, Y - 0.6, 0.1), (1.6, Y - 1.4, 0.3), (1.2, Y - 2.0, 0.6)], 0.15, M('film_strip', 0x3a2a20, emit=0xffc070, emit_strength=0.4), seg=4))
    o = K.join(p, dyn='REEL')
    K.origin_to(o, (0, Y, 0))


for fn in (room, desk_b, keyboard, monitors, interior, templates):
    fn()
    tri_count(fn.__name__)
    K.merge_statics()

K.finish('pc', ao_distance=4.0, ao_edge=6.0)
print('[time] finish', round(time.time() - T0), flush=True)

if RENDER:
    for o in bpy.data.objects:
        if o.name.startswith(('EN_', 'ITEM_', 'CP_', 'REEL')):
            o.hide_render = True
    for (x, y, z, e, c) in ((70, 30, 10, 150000, (1.0, 0.8, 0.6)), (-20, 40, 10, 200000, (0.8, 0.6, 1.0)), (X0, 60, 0, 400000, (0.6, 0.8, 1.0)), (X0 + 20, 14, -42, 60000, (0.5, 0.7, 1.0))):
        ld = bpy.data.lights.new('pl', 'POINT')
        ld.energy = e
        ld.color = c
        ld.shadow_soft_size = 4.0
        lo = bpy.data.objects.new('pl', ld)
        bpy.context.collection.objects.link(lo)
        lo.location = B((x, y, z))
    shots = [
        ((100, 14, 30), (60, 3, 6)),          # 0 desk B start: mousepad, mouse, cans, bowl
        ((44, 16, 22), (-20, 4, 8)),          # 1 headphones bridge + keyboard
        ((-6, 18, 34), (-28, 4, 12)),         # 2 keyboard close
        ((20, 30, 40), (-20, 20, -24)),       # 3 monitors
        ((X0, 40, 60), (X0, 4, 0)),           # 4 city overview
        ((X0 + 30, 14, 26), (X0 + 50, 6, -12)),  # 5 RAM + BIOS
        ((X0 - 20, 20, 24), (X0 - 40, 6, -4)),   # 6 GPU fans
    ]
    sel = os.environ.get('PC_SHOTS')
    if sel:
        shots = [shots[int(i)] for i in sel.split(',')]
    K.render('pc', shots, res=(960, 540), samples=24, sun=(50, -30), strength=1.2, world=0.15, sky=(0.15, 0.1, 0.25), suffix=os.environ.get('PC_SUFFIX', ''))

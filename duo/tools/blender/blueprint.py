"""Chapter 'blueprint' — Blueprint (FINALE). Miniature heroes on a dreamy construction site that sits on a giant
blueprint sheet and grows into the house of their future, room by room, up to the cosy living room of their old age.

Layout (game coords, the path runs towards -z):
  B1  the plan          z  34 .. -22   the blueprint floor (room widths = trailer code), pencil, coffee mug, cardboard model,
                                       site fence: Eileen crawls under a raised panel to unlatch the gate
  B2  scaffolding       z -22 .. -70   stair tower, three plank decks, screwbugs, hoist, swinging buckets, a folding stair
  B3  crane + trailer   z -70 .. -136  crane-cable zipline to the site office roof, code lock 7436, locker (Nico) with the fuse,
                                       a hanging brick load (moving platform) over the wet-concrete pit
  B4  brickyard         z -136 .. -168 the spinning mixing pan, brick-pallet Sokoban up to Nico's timed button, roller door,
                                       the generator (fuse)
  B5  the house         z -168 .. -176 the hoist up to the first-floor door
  B6  memory lane       z -176 .. -236 a hallway whose doors open onto little rooms of every chapter
  B7  the living room   z -236 .. -262 the sofa, the projector, the last reel
Run:  /tmp/claude-0/s/311929795216/scratchpad/bl/bin/python duo/tools/blender/blueprint.py [--render] [--fast] [--stats]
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
K.reset()
MAT = {}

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




def M(name, *a, **k):
    MAT[name] = K.mat('p_' + name, *a, **k)
    return MAT[name]

M('sheet', 0xffffff, tex='blueprint_sheet', tile=26, rough=0.85)
M('paper', 0xf1ede4, tex='paper', tile=2, rough=0.9)
M('ink', 0xe8f0ff, rough=0.7, emit=0x9fb8e8, emit_strength=0.25)
M('pencil', 0xe8b532, tex='plastic', tile=1, rough=0.4, clearcoat=0.4)
M('graphite', 0x2b2b31, rough=0.3, metal=0.4)
M('woodraw', 0xdcb68a, tex='wood_grain', tile=1.5, rough=0.7)
M('eraser', 0xe58ea0, tex='noise', tile=1, rough=0.8)
M('chrome', 0xd0d4db, tex='metal', tile=1.5, rough=0.22, metal=1.0)
M('mug', 0x2a2433, tex='plastic', tile=1, rough=0.15, clearcoat=0.8)
M('coffee', 0x3a2214, rough=0.05, clearcoat=1.0)
M('cardboard', 0xc8a070, tex='cardboard', tile=1.6, rough=0.9)
M('galv', 0xb9bdc3, tex='metal', tile=2, rough=0.35, metal=0.9)
M('mesh', 0xc8ccd2, rough=0.4, metal=0.6, alpha=0.35)
M('concrete', 0xaaa59c, tex='concrete', tile=3, rough=0.9)
M('brick', 0xb05a3e, tex='brick', tile=2.6, rough=0.85)
M('timber', 0xcf9f66, tex='wood_planks', tile=2.4, rough=0.7)
M('osb', 0xffffff, tex='blueprint_osb', tile=3, rough=0.8)
M('yellow', 0xf0bd2a, tex='plastic', tile=1, rough=0.35, clearcoat=0.3)
M('orange', 0xe8702a, tex='plastic', tile=1, rough=0.4)
M('red', 0xc0283a, tex='plastic', tile=1, rough=0.35, clearcoat=0.4)
M('black', 0x1d1b22, tex='plastic', tile=1, rough=0.4)
M('white', 0xf2eee6, tex='plastic', tile=1, rough=0.45)
M('glass', 0xd8eef2, rough=0.04, alpha=0.3, clearcoat=1.0)
M('glow', 0xffd690, emit=0xffc06a, emit_strength=4.0)
M('wetcement', 0x8b877f, tex='noise', tile=3, rough=0.15, clearcoat=0.8)
M('trailer', 0xe3ddd0, tex='metal', tile=1.2, rough=0.5, metal=0.3)
M('render', 0xe8dfd0, tex='plaster', tile=3, rough=0.8)
M('slate', 0x3a3442, tex='roof', tile=2.5, rough=0.6)
M('wallpaper', 0xffffff, tex='blueprint_wallpaper', tile=3, rough=0.8)
M('floor', 0x7a5236, tex='wood_planks', tile=2.6, rough=0.45, clearcoat=0.3)
M('rug', 0x5a2848, tex='carpet', tile=1.5, rough=0.95)
M('velvet', 0x3b1d44, tex='fabric', tile=0.8, rough=0.75)
M('brass', 0xc9a25a, tex='metal', tile=1, rough=0.3, metal=1.0)
M('leaf', 0x4c7a3c, tex='leaves', tile=1, rough=0.6)
M('stone', 0x8f8a84, tex='stone', tile=2, rough=0.85)
M('purple', 0x6b3aa0, tex='plastic', tile=1, rough=0.4, clearcoat=0.3)
M('mint', 0x9dd6c1, tex='plastic', tile=1, rough=0.5)
M('screen', 0xf4efe6, rough=0.9, emit=0xfff0d8, emit_strength=0.4)
M('beam', 0xfff2c8, emit=0xfff0c8, emit_strength=1.5, alpha=0.18)
M('pink', 0xe88aa6, tex='noise', tile=1, rough=0.6)

PAPER, INK = MAT['sheet'], MAT['ink']

# ================================================================ templates
def make_screwbug():
    parts = [lathe2([(0.0, 0.0), (0.18, 0.15), (0.3, 1.2), (0.32, 1.25), (0.0, 1.26)], (0, 0.4, 0), MAT['chrome'], seg=12,
                    fn=lambda a, k, r, h: (1 + 0.12 * math.sin(a + h * 18) * (0 < k < 3), 0))]
    parts.append(lathe2([(0.75, 0.0), (0.78, 0.15), (0.6, 0.42), (0.0, 0.48)], (0, 1.62, 0), MAT['chrome'], seg=20))
    parts.append(K.box((1.1, 0.14, 0.16), (0, 2.08, 0), MAT['black'], bevel=0.03, segments=1, col=None))
    for s in (-1, 1):
        parts.append(K.sphere(0.2, (s * 0.3, 1.85, 0.55), MAT['white'], seg=10))
        parts.append(K.sphere(0.1, (s * 0.3, 1.86, 0.72), MAT['black'], seg=8))
        parts.append(tube([(s * 0.45, 1.92, 0.5), (s * 0.15, 2.0, 0.62)], 0.04, MAT['black'], seg=4))
        for z in (0.35, 0.0, -0.35):
            parts.append(tube([(s * 0.2, 0.9, z), (s * 0.75, 0.75, z + 0.1), (s * 0.95, 0.0, z + 0.2)], 0.06, MAT['black'], seg=4))
    o = K.join(parts)
    K.origin_bottom(o)
    o.location = K.B((0, -200, 0))
    o.name = 'EN_screw'
    o['dyn'] = 1
    if o in K._statics:
        K._statics.remove(o)
    return o


def make_paintpot():
    parts = [lathe2([(0.0, 0.0), (0.85, 0.0), (0.9, 0.1), (0.9, 1.5), (0.95, 1.6), (0.0, 1.6)], (0, 0, 0), MAT['purple'], seg=20)]
    parts.append(lathe2([(0.92, 0.5), (0.92, 1.1)], (0, 0, 0), MAT['white'], seg=20, cap=False))
    parts.append(lathe2([(0.0, 0.0), (0.8, 0.0), (0.6, 0.25), (0.0, 0.3)], (0, 1.6, 0), MAT['pink'], seg=16, fn=noise_fn(3, 1.2)))
    for i in range(3):
        a = 0.6 + i * 0.5
        parts.append(tube([(math.cos(a) * 0.9, 1.55, math.sin(a) * 0.9), (math.cos(a) * 0.95, 1.0 - i * 0.2, math.sin(a) * 0.95)], 0.1, MAT['pink'], seg=4))
    for s in (-1, 1):
        parts.append(K.sphere(0.22, (s * 0.32, 1.2, 0.82), MAT['white'], seg=10))
        parts.append(K.sphere(0.11, (s * 0.32, 1.18, 1.0), MAT['black'], seg=8))
        parts.append(tube([(s * 0.9, 1.4, 0.0), (s * 1.35, 1.8, 0.1), (s * 1.5, 2.2, 0.0)], 0.07, MAT['black'], seg=4))
    parts.append(tube([(-0.25, 0.75, 0.86), (0.0, 0.62, 0.9), (0.25, 0.75, 0.86)], 0.05, MAT['black'], seg=4))
    parts.append(tube([(-0.9, 1.6, 0.0), (0.0, 2.5, 0.0), (0.9, 1.6, 0.0)], 0.05, MAT['chrome'], seg=4))
    o = K.join(parts)
    K.origin_bottom(o)
    o.location = K.B((4, -200, 0))
    o.name = 'EN_paint'
    o['dyn'] = 1
    if o in K._statics:
        K._statics.remove(o)
    return o


T_lantern = hide_templ(make_lantern())
EN_screw = make_screwbug()
EN_paint = make_paintpot()

CPS = {}
def checkpoint(name, pos, lamp_off=(1.6, 0, 0)):
    K.marker('cp_' + name, pos)
    lp = (pos[0] + lamp_off[0], pos[1] + lamp_off[1], pos[2] + lamp_off[2])
    n = T_lantern.copy()
    n.data = T_lantern.data
    bpy.context.collection.objects.link(n)
    n.location = K.B(lp)
    n.name = 'lamp_' + name
    n['dyn'] = 1
    CPS[name] = pos


def flat_text(s, pos, size, m=None, yaw=0.0, dyn=None):
    """Text lying on the floor, readable from +z (the way the players come)."""
    return text(s, pos, size, m or INK, yaw=yaw, depth=0.02, upright=False, dyn=dyn)


def ink_rect(x0, z0, x1, z1, w=0.35):
    for (a, b) in (((x0, z0), (x1, z0 + w)), ((x0, z1 - w), (x1, z1)), ((x0, z1), (x0 + w, z0)), ((x1 - w, z1), (x1, z0))):
        K.slab((min(a[0], b[0]), 0.0, min(a[1], b[1])), (max(a[0], b[0]), 0.025, max(a[1], b[1])), INK, bevel=0.0, col=None)


# ================================================================ THE SHEET (floor of the whole site), edges, sky dressing
print('sheet…')
K.slab((-46, -1.0, -290), (46, 0, 34), PAPER, bevel=0.0)
for (x0, x1, z0, z1, ax) in ((-46.6, -46, -290, 34, 'x'), (46, 46.6, -290, 34, 'x'), (-46, 46, 34, 34.6, 'z')):
    K.slab((x0, -1.0, z0), (x1, 0.6, z1), MAT['paper'], bevel=0.25, col=None)
wall_inv((-50, -5, -290), (-46, 90, 36))
wall_inv((46, -5, -290), (50, 90, 36))
wall_inv((-50, -5, 34), (50, 90, 38))
# the sheet floats among soft dusk clouds
r_ = random.Random(5)
for i in range(16):
    a = TAU * i / 16
    x, z = math.cos(a) * 150, -130 + math.sin(a) * 230
    cl = K.join([K.sphere(r_.uniform(10, 18), (x + dx, -22 + dy, z + dz), MAT['pink'] if i % 3 == 0 else MAT['white'], seg=10, scale=(1.8, 0.6, 1.3))
                 for dx, dy, dz in ((0, 0, 0), (14, 3, 4), (-12, 2, -6), (5, 6, 10))])
    cl['shadow'] = 0

# ================================================================ B1  THE PLAN
print('B1 plan…')
K.marker('spawn_nico', (-1.6, 0, 26.0), PI)
K.marker('spawn_eileen', (1.6, 0, 26.0), PI)
checkpoint('start', (0.0, 0, 22.0), (3.4, 0, 0))
# the drawing itself: room outlines, labels with widths (the trailer code), door arcs, dimension lines
ink_rect(-36, 18, -12, 4)
ink_rect(8, 18, 32, 8)
ink_rect(-30, -4, -6, -18)
ink_rect(10, -6, 34, -18)
flat_text('LIVING', (-24, 0.03, 13.0), 2.0)
flat_text('7 m', (-24, 0.03, 9.6), 2.6)
flat_text('KITCHEN', (20, 0.03, 15.0), 1.8)
flat_text('4 m', (20, 0.03, 11.6), 2.6)
flat_text('LIBRARY', (-18, 0.03, -8.6), 1.8, dyn='hid_library')
flat_text('3 m', (-18, 0.03, -12.2), 2.6, dyn='hid_library3')
flat_text('STUDIO', (22, 0.03, -9.6), 1.8)
flat_text('6 m', (22, 0.03, -13.2), 2.6)
for (x0, x1, z) in ((-36, -12, 21.0), (8, 32, 21.0)):
    K.slab((x0, 0.0, z - 0.08), (x1, 0.025, z + 0.08), INK, bevel=0.0, col=None)
    for x in (x0, x1):
        K.slab((x - 0.08, 0.0, z - 0.8), (x + 0.08, 0.025, z + 0.8), INK, bevel=0.0, col=None)
for (cx, cz, a0) in ((-12, 9, PI / 2), (8, 12, 0.0), (-6, -10, PI), (10, -12, -PI / 2)):
    pts = [(cx + math.cos(a0 + PI / 2 * t / 8) * 3.2, 0.03, cz - math.sin(a0 + PI / 2 * t / 8) * 3.2) for t in range(9)]
    tube(pts, 0.1, INK, seg=4, res=2)
# title block (bottom right of the sheet)
ink_rect(24, 32, 44, 23)
flat_text('OUR HOUSE', (34, 0.03, 29.8), 1.7)
flat_text('DRAWN BY: N. & E.', (34, 0.03, 27.4), 0.8)
flat_text('SCALE: FOREVER : 1', (34, 0.03, 25.6), 0.8)
flat_text('SHEET 12 OF 12', (34, 0.03, 24.0), 0.6)
# the giant pencil (hexagonal, sharpened, with ferrule and eraser)
K.cyl(1.0, 24.0, (-18.0, 1.0, 1.0), MAT['pencil'], seg=6, axis='x', col=None, bevel=0.05)
tip = lathe2([(1.0, 0.0), (0.35, 3.4), (0.3, 3.6), (0.0, 4.4)], (0, 0, 0), MAT['woodraw'], seg=6, smooth=False)
tf(tip, (-6.0, 1.0, 1.0), roll=-PI / 2)
gr = lathe2([(0.3, 0.0), (0.0, 0.8)], (0, 0, 0), MAT['graphite'], seg=6, smooth=False)
tf(gr, (-2.4, 1.0, 1.0), roll=-PI / 2)
K.cyl(1.05, 1.6, (-30.8, 1.0, 1.0), MAT['chrome'], seg=16, axis='x', col=None)
for x in (-31.4, -30.2):
    K.torus(1.07, 0.06, (x, 1.0, 1.0), MAT['chrome'], seg=16, seg2=4, axis='x')
K.cyl(0.98, 1.6, (-32.4, 1.0, 1.0), MAT['eraser'], seg=16, axis='x', col=None)
text('HB  NO. 2  — DREAMS', (-18.0, 1.98, 1.0), 0.45, MAT['black'], depth=0.02, upright=False)
K.col_box((-33.2, 0, 0.1), (-6.0, 1.85, 1.9))
# the coffee mug (goth, of course) with stains on the paper
mx, mz = 36.0, 4.0
lathe2([(0.0, 0.0), (3.1, 0.0), (3.3, 0.3), (3.4, 6.5), (3.55, 7.0), (3.1, 7.0), (3.0, 1.0), (0.0, 1.0)], (mx, 0, mz), MAT['mug'], seg=36)
K.cyl(3.05, 0.1, (mx, 6.1, mz), MAT['coffee'], seg=32, col=None)
hd = K.torus(2.0, 0.42, (0, 0, 0), MAT['mug'], seg=24, seg2=10, axis='z')
tf(hd, (mx - 3.4, 3.6, mz), s=(1.0, 1.2, 1.0))
bat = K.extrude([(-1.3, 0.0), (-0.9, 0.35), (-0.5, 0.15), (-0.2, 0.45), (0.0, 0.25), (0.2, 0.45), (0.5, 0.15), (0.9, 0.35), (1.3, 0.0), (0.7, -0.15), (0.3, -0.05), (0.0, -0.35), (-0.3, -0.05), (-0.7, -0.15)], 0, 0.06, MAT['white'], bevel=0.0, col=None)
tf(bat, (mx, 4.0, mz + 3.42), pitch=PI / 2, s=1.3)
text('WORLD\'S OKAYEST ARCHITECT', (mx, 2.2, mz + 3.43), 0.32, MAT['white'], depth=0.02)
K.col_cyl((mx, 0, mz), 3.4, 7.0)
for (x, z, r) in ((mx - 6.5, mz + 5.0, 3.4), (mx - 1.0, mz - 8.5, 3.3)):
    st = K.torus(r, 0.16, (x, 0.01, z), MAT['coffee'], seg=40, seg2=4)
    tf(st, s=(1.0, 0.08, 1.0))
for i in range(5):
    tube([(mx + math.cos(i) * 1.2, 7.4, mz + math.sin(i) * 1.2), (mx + math.cos(i) * 1.6, 9.5, mz + math.sin(i * 2) * 0.8), (mx + math.cos(i * 3) * 0.8, 11.8, mz)], 0.12, MAT['glass'], seg=4)
# the cardboard model of the house (what they are about to build)
K.slab((-6, 0, -10), (6, 0.3, -2), MAT['osb'], bevel=0.08)
K.slab((-4.5, 0.3, -8.6), (4.5, 4.0, -3.4), MAT['cardboard'], bevel=0.05)
for s_ in (-1, 1):
    rf = K.box((10.4, 0.18, 3.4), (0, 0, 0), MAT['slate'], bevel=0.04, segments=1, col=None)
    tf(rf, (0, 5.3, -6.0 + s_ * 1.45), pitch=-s_ * 0.72)
K.extrude([(-4.5, -8.6), (4.5, -8.6), (4.5, -3.4), (-4.5, -3.4)], 4.0, 0.05, MAT['cardboard'], bevel=0.0, col=None)
for x in (-2.6, 2.6):
    K.slab((x - 0.8, 1.6, -3.38), (x + 0.8, 2.9, -3.32), MAT['glow'], bevel=0.0, col=None)
K.slab((-0.6, 0.3, -3.38), (0.6, 2.4, -3.3), MAT['black'], bevel=0.0, col=None)
K.cyl(0.4, 1.8, (2.5, 5.0, -7.2), MAT['brick'], seg=8, col=None)
lathe2([(0.0, 0.0), (1.1, 0.6), (0.0, 3.0)], (-5.2, 0.3, -3.0), MAT['leaf'], seg=10)
K.col_box((-6, 0, -10), (6, 6.4, -2))
# eraser block + crumbs, a crumpled paper ball over the LIBRARY label (Nico bonks it), a drafting compass
K.slab((26, 0, -2), (31, 2.2, 1.0), MAT['eraser'], bevel=0.4)
for i in range(7):
    K.sphere(0.25, (24.5 + i * 0.6, 0.12, -3.2 - (i % 3) * 0.6), MAT['eraser'], seg=6, scale=(1.5, 0.6, 1.0))
pb = lathe2([(0.0, 0.0), (2.0, 0.3), (2.6, 1.6), (2.3, 3.2), (1.0, 4.2), (0.0, 4.4)], (0, 0, 0), MAT['paper'], seg=18, fn=noise_fn(9, 2.2), smooth=False)
pb.location = K.B((-18, 0, -10.4))
pb.name = 'paperball'
pb['dyn'] = 1
K._statics.remove(pb)
for s_ in (-1, 1):
    tube([(-26.0, 9.0, -14.0), (-26.0 + s_ * 2.6, 0.0, -14.0 + s_ * 0.5)], 0.22, MAT['chrome'], seg=6)
K.cyl(0.5, 1.2, (-26.0, 8.8, -14.0), MAT['black'], seg=12, col=None)
K.cyl(0.12, 1.8, (-26.0, 9.6, -14.0), MAT['chrome'], seg=8, col=None)
# hard hats, a measuring tape snaking over the paper
for (x, z, m) in ((-8, 22, MAT['yellow']), (9, -14, MAT['orange'])):
    lathe2([(1.5, 0.0), (1.55, 0.15), (1.3, 0.9), (0.8, 1.4), (0.0, 1.5)], (x, 0, z), m, seg=20)
    K.cyl(1.9, 0.12, (x, 0.0, z), m, seg=20, col=None)
    K.col_cyl((x, 0, z), 1.5, 1.5)
tp_ = [(-40 + i * 2.5, 0.05, 30 - 3 * math.sin(i * 0.6)) for i in range(10)]
for i in range(len(tp_) - 1):
    a, b = tp_[i], tp_[i + 1]
    yaw_ = math.atan2(b[0] - a[0], b[2] - a[2])
    seg_ = K.box((0.6, 0.05, math.dist(a, b) + 0.1), ((a[0] + b[0]) / 2, 0.05, (a[2] + b[2]) / 2), MAT['yellow'], bevel=0.0, segments=1, col=None, yaw=yaw_)
lathe2([(1.6, 0.0), (1.6, 1.2), (0.0, 1.2)], (-41, 0, 30.5), MAT['yellow'], seg=24)

# the site fence: mesh panels on concrete feet, a gate, one panel propped up on blocks (Eileen crawls under)
FZ_ = -22.0
fr = []
fr.append(tube([(-2.0, 0.4, 0), (-2.0, 4.2, 0), (2.0, 4.2, 0), (2.0, 0.4, 0)], 0.09, MAT['galv'], seg=4, res=1))
fr.append(tube([(-2.0, 0.4, 0), (2.0, 0.4, 0)], 0.09, MAT['galv'], seg=4))
fr.append(K.plane((4.0, 3.8), (0, 2.3, 0), MAT['mesh'], pitch=90))
for x in (-1.0, 0.0, 1.0):
    fr.append(tube([(x, 0.45, 0.0), (x, 4.15, 0.0)], 0.03, MAT['galv'], seg=4))
panel = hide_templ(K.join(fr))
foot = hide_templ(K.box((0.8, 0.35, 1.6), (0, 0.175, 0), MAT['concrete'], bevel=0.08, segments=1, col=None))
x = -46.0
while x < 46:
    cx = x + 2.0
    if -3.5 < cx < 3.5:
        x += 4.0
        continue
    lift = 1.62 if 14 < cx < 18 else 0.0
    cpy(panel, (cx, lift, FZ_))
    for fx in (x, x + 4.0):
        cpy(foot, (fx, 0, FZ_))
    if lift:
        for fx in (x + 0.3, x + 3.7):
            K.slab((fx - 0.35, 0, FZ_ - 0.5), (fx + 0.35, lift + 0.4, FZ_ + 0.5), MAT['concrete'], bevel=0.08, col=None)
    x += 4.0
for (x0, x1) in ((-46, -3.0), (3.0, 14.0), (18.0, 46)):
    K.col_box((x0, 0, FZ_ - 0.3), (x1, 4.3, FZ_ + 0.3))
K.col_box((14.0, 1.62, FZ_ - 0.3), (18.0, 4.3, FZ_ + 0.3))
for x0 in (14.0, 17.3):
    K.col_box((x0, 0, FZ_ - 0.5), (x0 + 0.7, 2.0, FZ_ + 0.5))
wall_inv((-46, 4.3, FZ_ - 0.4), (46, 80, FZ_ + 0.4))
for nm, x0 in (('gate_L', -3.0), ('gate_R', 0.0)):
    g = K.join([tube([(x0 + 0.1, 0.4, FZ_), (x0 + 0.1, 4.2, FZ_), (x0 + 2.9, 4.2, FZ_), (x0 + 2.9, 0.4, FZ_), (x0 + 0.1, 0.4, FZ_)], 0.1, MAT['galv'], seg=4, res=1),
                K.plane((2.8, 3.8), (x0 + 1.5, 2.3, FZ_), MAT['mesh'], pitch=90),
                K.box((2.4, 1.0, 0.08), (x0 + 1.5, 3.0, FZ_ + 0.12), MAT['yellow'], bevel=0.02, segments=1, col=None),
                text('SITE' if nm == 'gate_L' else 'ENTRY', (x0 + 1.5, 3.0, FZ_ + 0.18), 0.45, MAT['black'], depth=0.02)], dyn=nm)
for x in (-3.2, 3.2):
    K.cyl(0.2, 4.6, (x, 0, FZ_), MAT['galv'], seg=10, col=None)
text('HARD HATS ON', (-12.0, 3.0, FZ_ + 0.15), 0.6, MAT['black'], depth=0.04)
K.slab((-14.8, 2.4, FZ_ + 0.05), (-9.2, 3.6, FZ_ + 0.12), MAT['yellow'], bevel=0.03, col=None)
text('(EXCEPT HAMSTERS)', (-12.0, 2.65, FZ_ + 0.15), 0.3, MAT['black'], depth=0.04)
# the gate latch, on the inside, near the propped-up panel
K.slab((15.6, 0, FZ_ - 3.6), (16.4, 1.6, FZ_ - 3.0), MAT['concrete'], bevel=0.08)
lh = K.join([K.cyl(0.07, 0.9, (16.0, 1.6, FZ_ - 3.3), MAT['chrome'], seg=6, col=None), K.sphere(0.16, (16.0, 2.5, FZ_ - 3.3), MAT['red'], seg=8)], dyn='latch_handle')
K.origin_to(lh, (16.0, 1.6, FZ_ - 3.3))
K.marker('lever_gate', (16.0, 0, FZ_ - 3.0))
checkpoint('site', (0.0, 0, -27.0), (3.0, 0, 0))

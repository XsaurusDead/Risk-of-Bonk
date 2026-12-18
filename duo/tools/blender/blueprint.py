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
M('floor', 0x7a5236, tex='wood_planks', tile=1.3, rough=0.45, clearcoat=0.3)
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
M('drift', 0xa49c92, tex='wood_grain', tile=2.2, rough=0.9)
MAT['blackm'] = MAT['black']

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


# ================================================================ B2  SCAFFOLDING
print('B2 scaffold…')
BR, TIM, GALV = MAT['brick'], MAT['timber'], MAT['galv']
DZ0, DZ1 = -61.4, -55.6                     # deck depth (z)
# the half-built brick wall behind the scaffold (stepped, unfinished courses)
K.slab((-22, 0, -66), (22, 12.0, -62), BR, bevel=0.05)
for (x0, x1, top) in ((-22, -16, 18.4), (-16, -8, 15.5), (-8, 0, 13.6), (0, 8, 16.5), (8, 22, 12.8)):
    if top > 12.0:
        K.slab((x0, 12.0, -66), (x1, top, -62), BR, bevel=0.05)
    for i in range(int((x1 - x0) / 2.6)):
        if random.Random(int(x0 * 7 + i)).random() < 0.5:
            K.box((2.3, 0.7, 1.1), (x0 + 1.3 + i * 2.6, top + 0.35, -63.0 - (i % 2) * 1.6), BR, bevel=0.06, segments=1, col=None)
for (x0, y0) in ((-12, 2.0), (6, 2.0), (-12, 7.0), (6, 7.0)):
    K.slab((x0, y0, -62.05), (x0 + 4.0, y0 + 3.0, -61.98), MAT['black'], bevel=0.0, col=None)
    K.slab((x0 - 0.4, y0 + 3.0, -62.4), (x0 + 4.4, y0 + 3.5, -61.9), TIM, bevel=0.05, col=None)
K.marker('photo1', (-19.0, 19.0, -64.0))
# scaffold: standards, ledgers, guard rails, three plank decks (a gap in the first), toe boards
for x in range(-22, 23, 4):
    for z in (DZ0 + 0.2, DZ1 - 0.2):
        K.cyl(0.13, 17.2, (x, 0, z), GALV, seg=8, col=None)
        K.cyl(0.3, 0.2, (x, 0, z), MAT['concrete'], seg=8, col=None)
for y in (5.0, 10.0, 15.0):
    for z in (DZ0 + 0.2, DZ1 - 0.2):
        tube([(-22, y - 0.25, z), (22, y - 0.25, z)], 0.1, GALV, seg=4)
    tube([(-22, y + 1.1, DZ1 - 0.2), (22, y + 1.1, DZ1 - 0.2)], 0.08, GALV, seg=4)
    tube([(-22, y + 0.55, DZ1 - 0.2), (22, y + 0.55, DZ1 - 0.2)], 0.07, GALV, seg=4)
    K.slab((-22, y, DZ1 - 0.35), (22, y + 0.3, DZ1 - 0.2), MAT['yellow'], bevel=0.02, col=None)
    K.col_box((-22, y, DZ1 - 0.35), (22, y + 1.2, DZ1 - 0.05), cam=0)
for i in range(11):
    x = -22 + i * 4
    tube([(x, 0.4, DZ1 - 0.2), (x + 4, 4.6, DZ1 - 0.2)], 0.07, GALV, seg=4)
def deck(x0, x1, y):
    K.slab((x0, y - 0.25, DZ0), (x1, y, DZ1), MAT['timber'], bevel=0.04)
deck(-22, -2, 5.0)
deck(1, 22, 5.0)
deck(-22, 22, 10.0)
deck(-22, 12, 15.0)
deck(16, 22, 15.0)
K.slab((12, 14.75, -58.4), (16, 15.0, DZ1), MAT['timber'], bevel=0.04)       # L3 deck, hatch over the fold stair (back half open)
# stair tower from the ground up to the first deck (right-hand end)
K.stairs((24.5, 0, -53.0), 'z-', 8, 2.5 / 8, 0.9, 3.0, TIM)
K.slab((23, 0, -62.0), (29, 2.5, -60.2), MAT['concrete'], bevel=0.05)
K.stairs((27.5, 2.5, -60.2), 'z+', 8, 2.5 / 8, 0.9, 3.0, TIM)
K.slab((26, 4.75, -53.0), (29, 5.0, -51.8), MAT['timber'], bevel=0.04)
K.slab((20, 4.75, -57.0), (26, 5.0, -51.8), MAT['timber'], bevel=0.04)
for x in (23, 29):
    for z in (-62, -52.6):
        K.cyl(0.13, 7.0, (x, 0, z), GALV, seg=8, col=None)
tube([(29, 6.1, -62), (29, 6.1, -52.6)], 0.08, GALV, seg=4)
K.col_box((29, 0, -62), (29.4, 7, -52.6), cam=0)
# the hoist up to the second deck (dyn, moving), its mast and a little motor box
hp = K.join([K.box((5.0, 0.3, 5.6), (0, 0, 0), MAT['diamond'] if 'diamond' in MAT else GALV, bevel=0.05, segments=1, col=None)] +
            [tube([(sx * 2.4, 0.15, sz * 2.7), (sx * 2.4, 1.2, sz * 2.7)], 0.06, MAT['yellow'], seg=4) for sx in (-1, 1) for sz in (-1, 1)] +
            [tube([(-2.4, 1.2, 2.7), (2.4, 1.2, 2.7)], 0.06, MAT['yellow'], seg=4), tube([(-2.4, 1.2, -2.7), (2.4, 1.2, -2.7)], 0.06, MAT['yellow'], seg=4)], dyn='hoist1')
hp.location = K.B((-24.9, 4.85, -58.5))
for z in (-61.6, -55.4):
    K.cyl(0.18, 16.0, (-27.8, 0, z), MAT['yellow'], seg=8, col=None)
K.slab((-28.6, 0, -60.0), (-27.0, 1.6, -57.0), MAT['yellow'], bevel=0.1)
K.marker('hoist1_lo', (-24.9, 4.85, -58.5))
K.marker('hoist1_hi', (-24.9, 9.85, -58.5))
# swinging buckets on L2 (pendulums hung under the third deck)
for i, x in enumerate((-10.0, 4.0)):
    piv = (x, 14.6, -58.5)
    bk = K.join([tube([piv, (x, 11.9, -58.5)], 0.04, MAT['black'], seg=4),
                 lathe2([(0.0, 0.0), (0.75, 0.0), (0.95, 1.3), (1.0, 1.4), (0.0, 1.4)], (x, 10.5, -58.5), MAT['black'], seg=14),
                 K.torus(0.6, 0.05, (x, 11.9, -58.5), MAT['chrome'], seg=12, seg2=4, axis='x'),
                 lathe2([(0.95, 0.0), (0.95, 0.3), (0.0, 0.3)], (x, 11.6, -58.5), MAT['wetcement'], seg=14)], dyn='bucket%d' % (i + 1))
    K.origin_to(bk, piv)
    K.marker('pivot%d' % (i + 1), piv)
# the folding stair from L2 up through the hatch (appears when Eileen pulls the lever up on L3)
fs = []
for i in range(5):
    x = 15.6 - i * 0.8
    fs.append(K.box((0.8, 0.25, 2.8), (x, 10.9 + i * 1.0, -59.9), MAT['yellow'], bevel=0.04, segments=1, col=None))
for z in (-61.25, -58.55):
    fs.append(tube([(16.2, 10.0, z), (12.2, 15.0, z)], 0.08, GALV, seg=4))
fso = K.join(fs, dyn='foldstair')
for i in range(5):
    K.marker('fstep%d' % i, (15.6 - i * 0.8, 11.0 + i * 1.0, -59.9))
K.slab((19.6, 15.0, -57.4), (20.4, 16.2, -56.6), MAT['concrete'], bevel=0.05)
fh = K.join([K.cyl(0.06, 0.8, (20.0, 16.2, -57.0), MAT['chrome'], seg=6, col=None), K.sphere(0.15, (20.0, 17.0, -57.0), MAT['red'], seg=8)], dyn='fold_handle')
K.origin_to(fh, (20.0, 16.2, -57.0))
K.marker('lever_fold', (20.0, 15.0, -56.4))
# yard dressing: brick pallets, cement bags, a wheelbarrow, cones, a portable toilet, a sand heap
def pallet(x, z, rows=3):
    K.slab((x - 1.4, 0, z - 1.1), (x + 1.4, 0.35, z + 1.1), TIM, bevel=0.05)
    for r in range(rows):
        for c in range(2):
            K.box((2.6, 0.6, 1.05), (x, 0.65 + r * 0.62, z - 0.53 + c * 1.06), BR, bevel=0.05, segments=1, col=None)
    K.col_box((x - 1.4, 0, z - 1.1), (x + 1.4, 0.35 + rows * 0.62, z + 1.1))
for (x, z) in ((-30, -40), (-26, -44), (34, -40), (-38, -60)):
    pallet(x, z)
for i in range(6):
    K.box((1.4, 0.5, 2.2), (32.0 + (i % 3) * 1.5, 0.25 + (i // 3) * 0.5, -66.0), MAT['paper'], bevel=0.2, segments=1, col=None)
lathe2([(0.0, 0.0), (6.0, 0.0), (4.0, 1.8), (1.5, 3.4), (0.0, 3.6)], (-36, 0, -30), MAT['wetcement'], seg=20, fn=noise_fn(4, 1.4))
for (x, z) in ((10, -30), (12, -32), (-14, -36)):
    lathe2([(0.0, 0.0), (0.7, 0.0), (0.65, 0.1), (0.15, 1.6), (0.0, 1.62)], (x, 0, z), MAT['orange'], seg=12)
    lathe2([(0.45, 0.7), (0.4, 1.0)], (x, 0, z), MAT['white'], seg=12, cap=False)
K.slab((36, 0, -50), (40, 7, -46), MAT['mint'], bevel=0.4)
lathe2([(2.0, 0.0), (2.1, 0.4), (0.0, 0.6)], (38, 7, -48), MAT['mint'], seg=16)
text('KLOPSI', (38, 5.0, -45.95), 0.5, MAT['black'], depth=0.03)
text('(OCCUPIED)', (38, 4.3, -45.95), 0.35, MAT['red'], depth=0.03)
wb = K.join([lathe2([(0.0, 0.0), (1.1, 0.0), (1.6, 1.0), (0.0, 1.0)], (0, 0.6, 0), GALV, seg=14),
             K.cyl(0.45, 0.25, (0, 0.45, 1.4), MAT['black'], seg=12, axis='x', col=None),
             tube([(-0.8, 1.2, 0.4), (-0.9, 1.0, -1.8)], 0.07, TIM, seg=4), tube([(0.8, 1.2, 0.4), (0.9, 1.0, -1.8)], 0.07, TIM, seg=4)])
tf(wb, (-6, 0, -44), yaw=0.6)
checkpoint('scaff', (20.0, 0, -45.0), (0, 0, 2.6))
checkpoint('l1', (14.0, 5.0, -58.5), (0, 0, 2.2))
checkpoint('l2', (-18.0, 10.0, -58.5), (0, 0, 2.2))
checkpoint('l3', (18.5, 15.0, -58.5), (2.4, 0, 0))

# ================================================================ B3  THE CRANE AND THE SITE OFFICE
print('B3 crane + trailer…')
# tower crane: lattice mast, slewing ring, cab, jib pointing over the site office, counter-jib with weights
CX, CZ, CH = -32.0, -84.0, 46.0
K.slab((CX - 4, 0, CZ - 4), (CX + 4, 1.5, CZ + 4), MAT['concrete'], bevel=0.1)
yel = MAT['yellow']
for sx in (-1, 1):
    for sz in (-1, 1):
        K.cyl(0.22, CH, (CX + sx * 1.6, 1.5, CZ + sz * 1.6), yel, seg=8, col=None)
for i in range(15):
    y0, y1 = 1.5 + i * 3.0, 1.5 + (i + 1) * 3.0
    for (a, b) in (((-1.6, -1.6), (1.6, -1.6)), ((1.6, -1.6), (1.6, 1.6)), ((1.6, 1.6), (-1.6, 1.6)), ((-1.6, 1.6), (-1.6, -1.6))):
        tube([(CX + a[0], y0, CZ + a[1]), (CX + b[0], y1, CZ + b[1])], 0.08, yel, seg=4)
K.col_box((CX - 1.8, 0, CZ - 1.8), (CX + 1.8, CH, CZ + 1.8))
K.cyl(2.4, 1.2, (CX, CH + 1.5, CZ), MAT['black'], seg=24, col=None)
jib = []
L_J, L_C = 56.0, 16.0
for (y, z) in ((0.0, -1.1), (0.0, 1.1), (2.4, 0.0)):
    jib.append(tube([(-L_C, y, z), (L_J, y, z)], 0.14, yel, seg=4))
for i in range(int((L_J + L_C) / 3)):
    x0 = -L_C + i * 3
    jib.append(tube([(x0, 0.0, -1.1), (x0 + 1.5, 2.4, 0.0)], 0.07, yel, seg=4))
    jib.append(tube([(x0 + 1.5, 2.4, 0.0), (x0 + 3, 0.0, 1.1)], 0.07, yel, seg=4))
jib.append(K.box((6.0, 3.0, 3.2), (-L_C + 3.5, -1.8, 0), MAT['concrete'], bevel=0.15, segments=1, col=None))
jib.append(K.box((3.2, 2.6, 2.6), (2.5, -1.6, 2.2), MAT['white'], bevel=0.3, segments=1, col=None))
jib.append(K.box((2.0, 1.4, 0.1), (2.5, -1.4, 3.52), MAT['glass'], bevel=0.02, segments=1, col=None))
jib.append(K.box((2.4, 0.8, 2.6), (34.0, -0.6, 0), MAT['black'], bevel=0.1, segments=1, col=None))
jo = K.join(jib)
tf(jo, (CX, CH + 2.7, CZ), yaw=0.52)
sgn = K.join([K.box((14, 2.2, 0.2), (0, 0, 0), MAT['white'], bevel=0.05, segments=1, col=None), text('N & E BUILDERS', (0, 0, 0.12), 1.3, MAT['black'], depth=0.05)])
tf(sgn, (CX + math.cos(0.52) * 20, CH + 5.3, CZ - math.sin(0.52) * 20), yaw=0.52)
# the crane-cable zipline: from a hook on the third deck down to the site-office roof
ZIP = [(-17.0, 17.15, -58.2), (-2.0, 15.4, -80.0), (12.0, 12.3, -101.0)]
for i, p in enumerate(ZIP):
    K.marker('zip%d' % i, p)
tube([(-17.0, 17.4, -58.0), (-2.0, 15.65, -80.0), (12.0, 12.55, -101.0), (13.0, 10.2, -102.4)], 0.07, MAT['black'], seg=4, res=6)
hook = K.join([K.box((0.9, 0.9, 0.5), (-17.0, 17.9, -58.0), yel, bevel=0.1, segments=1, col=None),
               tube([(-17.0, 17.4, -58.0), (-17.0, 16.6, -58.0), (-16.6, 16.2, -58.0), (-16.3, 16.6, -58.0)], 0.12, MAT['chrome'], seg=6)])
K.slab((12.0, 10.0, -103.0), (14.0, 10.8, -101.6), MAT['concrete'], bevel=0.08, col=None)
# the site office (portacabin): floor on blocks, steps, windows, door (dyn), keypad (code lock)
TX0, TX1, TZ0, TZ1, TF, TR = 6.0, 30.0, -114.0, -98.0, 1.0, 10.0
TRL = MAT['trailer']
K.slab((TX0, 0, TZ0), (TX1, TF, TZ1), MAT['concrete'], bevel=0.05)
K.slab((TX0, TF, TZ1 - 0.3), (9.0, TR, TZ1), TRL, bevel=0.06)
K.slab((12.0, TF, TZ1 - 0.3), (TX1, TR, TZ1), TRL, bevel=0.06)
K.slab((9.0, 5.6, TZ1 - 0.3), (12.0, TR, TZ1), TRL, bevel=0.06)
K.slab((TX0, TF, TZ0), (TX1, TR, TZ0 + 0.3), TRL, bevel=0.06)
K.slab((TX0, TF, TZ0 + 0.3), (TX0 + 0.3, TR, TZ1 - 0.3), TRL, bevel=0.06)
K.slab((TX1 - 0.3, TF, TZ0 + 0.3), (TX1, TR, TZ1 - 0.3), TRL, bevel=0.06)
K.slab((TX0 - 0.2, TR, TZ0 - 0.2), (TX1 + 0.2, TR + 0.5, TZ1 + 0.2), MAT['white'], bevel=0.12)
for x in range(int(TX0) + 1, int(TX1), 1):
    K.slab((x - 0.05, TF + 0.2, TZ1 + 0.0), (x + 0.05, TR - 0.2, TZ1 + 0.06), TRL, bevel=0.0, col=None)
for (x0, x1) in ((14.0, 19.0), (22.0, 27.0)):
    K.slab((x0, 5.0, TZ1 - 0.32), (x1, 8.0, TZ1 + 0.02), MAT['glass'], bevel=0.0, col=None)
    K.slab((x0 - 0.2, 4.8, TZ1 + 0.0), (x1 + 0.2, 5.0, TZ1 + 0.15), MAT['white'], bevel=0.02, col=None)
K.stairs((10.5, 0, TZ1 + 1.2), 'z-', 3, TF / 3, 0.4, 3.2, MAT['galv'])
text('SITE OFFICE', (19.0, TR - 1.0, TZ1 + 0.08), 0.9, MAT['black'], depth=0.04)
text('knock knock. it is us.', (19.0, TR - 2.0, TZ1 + 0.08), 0.45, MAT['black'], depth=0.03)
od = K.join([K.box((3.0, 4.6, 0.18), (10.5, TF + 2.3, TZ1 - 0.15), MAT['white'], bevel=0.05, segments=1, col=None),
             K.box((1.4, 1.2, 0.05), (10.5, TF + 3.4, TZ1 - 0.04), MAT['glass'], bevel=0.0, segments=1, col=None),
             K.cyl(0.08, 0.6, (11.6, TF + 2.2, TZ1 + 0.02), MAT['chrome'], seg=6, axis='x', col=None)], dyn='office_door')
kp = K.join([K.box((0.8, 1.1, 0.2), (13.0, TF + 2.4, TZ1 + 0.1), MAT['black'], bevel=0.05, segments=1, col=None)] +
            [K.box((0.16, 0.16, 0.06), (12.78 + (i % 3) * 0.22, TF + 2.7 - (i // 3) * 0.22, TZ1 + 0.22), MAT['white'], bevel=0.02, segments=1, col=None) for i in range(9)], dyn='keypad')
K.marker('lock_office', (13.0, TF, TZ1 + 0.6))
# inside: desk with the plan, lockers (one dented: Nico), the fuse, a high shelf (photo #2), whiteboard, coffee machine
K.slab((15.0, TF, -111.0), (21.0, TF + 2.4, -108.0), TIM, bevel=0.08)
K.slab((15.6, TF + 2.4, -110.6), (19.4, TF + 2.45, -108.4), PAPER, bevel=0.0, col=None)
lathe2([(0.0, 0.0), (0.4, 0.0), (0.45, 0.9), (0.0, 0.9)], (20.2, TF + 2.4, -109.0), MAT['mug'], seg=12)
K.slab((16.0, TF, -113.4), (18.0, TF + 2.6, -112.0), MAT['black'], bevel=0.1, col=None)
K.slab((12.0, TF + 3.0, -113.68), (20.0, TF + 7.0, -113.6), MAT['white'], bevel=0.05, col=None)
for i, t in enumerate(('TO DO:', '- walls  ✓', '- roof  ✓', '- love  ✓✓✓', '- tell Klopsi no')):
    text(t, (12.6, TF + 6.3 - i * 0.75, -113.55), 0.45, MAT['red'] if i == 3 else MAT['black'], depth=0.02, align='LEFT')
for i in range(4):
    z0 = -112.6 + i * 2.2
    K.slab((TX0 + 0.3, TF, z0), (TX0 + 2.0, TF + 5.6, z0 + 2.0), MAT['galv'], bevel=0.06)
lk = K.join([K.box((0.15, 5.0, 1.8), (TX0 + 2.08, TF + 2.8, -105.3), MAT['galv'], bevel=0.04, segments=1, col=None)] +
            [K.box((0.05, 0.06, 1.0), (TX0 + 2.17, TF + 4.6 - j * 0.25, -105.3), MAT['black'], bevel=0.0, segments=1, col=None) for j in range(4)] +
            [text('FUSES', (TX0 + 2.18, TF + 3.2, -105.3), 0.3, MAT['red'], depth=0.02, yaw=PI / 2)], dyn='locker')
K.slab((TX0 + 0.3, TF, -106.4), (TX0 + 2.0, TF + 0.2, -104.2), MAT['galv'], bevel=0.02, col=None)
fuse = K.join([lathe2([(0.0, 0.0), (0.35, 0.0), (0.35, 1.2), (0.0, 1.2)], (0, 0, 0), MAT['white'], seg=14),
               K.cyl(0.4, 0.25, (0, -0.05, 0), MAT['chrome'], seg=14, col=None), K.cyl(0.4, 0.25, (0, 1.0, 0), MAT['chrome'], seg=14, col=None),
               lathe2([(0.37, 0.45), (0.37, 0.75)], (0, 0, 0), MAT['red'], seg=14, cap=False)], dyn='fuse')
K.origin_bottom(fuse)
fuse.location = K.B((TX0 + 1.1, TF + 0.2, -105.3))
K.marker('mk_fuse', (TX0 + 1.1, TF + 0.2, -105.3))
K.slab((TX1 - 1.6, TF + 5.0, -110.0), (TX1 - 0.3, TF + 5.3, -102.0), TIM, bevel=0.05)
for i in range(3):
    K.box((1.0, 0.8, 1.2), (TX1 - 1.0, TF + 5.7, -109.0 + i * 1.6), MAT['cardboard'], bevel=0.05, segments=1, col=None)
K.marker('photo2', (TX1 - 1.0, TF + 5.9, -103.6))
K.slab((22.5, TF, -113.6), (25.0, TF + 2.6, -112.0), MAT['black'], bevel=0.1)
lathe2([(0.0, 0.0), (0.35, 0.0), (0.4, 0.8), (0.0, 0.8)], (23.75, TF + 2.6, -112.8), MAT['white'], seg=10)
for i, m in enumerate((MAT['yellow'], MAT['orange'], MAT['white'])):
    lathe2([(0.75, 0.0), (0.7, 0.5), (0.4, 0.75), (0.0, 0.8)], (26.0 + i * 1.3, TF + 4.0, -113.4), m, seg=12)
checkpoint('office', (19.0, 0, -94.0), (2.6, 0, 0))
# the wet-concrete pit across the whole site, formwork edges, rebar, and the hanging brick load (dyn moving platform)
PZ0, PZ1 = -136.0, -122.0
K.col_box((-46, -0.5, PZ0), (46, 0.12, PZ1), kill=1, cam=0)
K.slab((-46, 0.0, PZ0), (46, 0.1, PZ1), MAT['wetcement'], bevel=0.0, col=None)
for z in (PZ0, PZ1):
    K.slab((-46, 0, z - 0.25), (46, 0.6, z + 0.25), TIM, bevel=0.06, col=None)
for i in range(12):
    x = -40 + i * 7.0
    tube([(x, 0.0, -128.0), (x + 0.3, 1.8, -128.4)], 0.07, MAT['rust'] if 'rust' in MAT else MAT['orange'], seg=4)
LOAD0, LOAD1 = (0.0, 2.3, -119.6), (0.0, 2.3, -138.6)
ld = K.join([K.box((4.0, 0.3, 4.0), (0, 0, 0), TIM, bevel=0.05, segments=1, col=None)] +
            [K.box((1.9, 0.62, 0.95), (-1.0 + (i % 2) * 2.0, 0.46, -1.45 + (i // 2) * 1.0), BR, bevel=0.05, segments=1, col=None) for i in range(4)] +
            [tube([(sx * 1.9, 0.15, sz * 1.9), (0, 6.0, 0)], 0.04, MAT['black'], seg=4) for sx in (-1, 1) for sz in (-1, 1)] +
            [tube([(0, 6.0, 0), (0, 30.0, 0)], 0.06, MAT['black'], seg=4), K.box((0.9, 0.9, 0.5), (0, 6.4, 0), yel, bevel=0.1, segments=1, col=None)], dyn='load')
ld.location = K.B(LOAD0)
K.marker('load0', LOAD0)
K.marker('load1', LOAD1)
for (z0, s_) in ((-117.6, 1), (-140.6, -1)):
    for k, (d, top) in enumerate(((3.3, 0.78), (2.2, 1.55), (1.1, 2.3))):
        K.slab((-2.0, 0, min(z0, z0 + s_ * d)), (2.0, top, max(z0, z0 + s_ * d)), BR, bevel=0.06)
checkpoint('pit', (6.0, 0, -116.0), (0, 0, 2.2))


# ================================================================ B4  THE BRICKYARD
print('B4 brickyard…')
checkpoint('yard', (6.0, 0, -144.0), (0, 0, -2.2))
# wet cement round the generator shed: the shed stands on an island; the spinning mixing pan is the way across
for (mn, mx) in (((-34, -0.5, -150), (-2, 0.12, -138)), ((-34, -0.5, -170), (-26, 0.12, -150)), ((-6, -0.5, -170), (-2, 0.12, -150))):
    K.col_box(mn, mx, kill=1, cam=0)
    K.slab((mn[0], 0.0, mn[2]), (mx[0], 0.1, mx[2]), MAT['wetcement'], bevel=0.0, col=None)
for (x0, z0, x1, z1) in ((-34, -138.2, -2, -137.8), (-2.2, -170, -1.8, -138), (-34.2, -170, -33.8, -138)):
    K.slab((x0, 0, z0), (x1, 0.5, z1), TIM, bevel=0.05, col=None)
K.slab((-6.6, 0, -145.0), (-4.6, 0.8, -143.0), MAT['concrete'], bevel=0.1)
PANC = (-14.0, -144.0)
K.col_cyl((PANC[0], 0, PANC[1]), 4.5, 1.0, spin=0.7)
pan = K.join([lathe2([(4.5, 0.0), (4.6, 0.8), (4.7, 1.0), (4.4, 1.0), (4.3, 0.85), (0.0, 0.85)], (0, 0, 0), MAT['galv'], seg=32)] +
             [K.box((3.8, 0.35, 0.3), (math.cos(i * TAU / 3) * 1.9, 1.05, -math.sin(i * TAU / 3) * 1.9), MAT['yellow'], bevel=0.06, segments=1, col=None, yaw=i * TAU / 3) for i in range(3)] +
             [K.cyl(0.6, 0.6, (0, 0.85, 0), MAT['black'], seg=12, col=None)], dyn='pan')
pan.location = K.B((PANC[0], 0, PANC[1]))
K.marker('pan', (PANC[0], 1.0, PANC[1]))
# the drum mixer beside it (decor): tilted drum with fins, frame, motor
dparts = [lathe2([(0.0, 0.0), (1.6, 0.2), (2.6, 1.6), (2.8, 3.0), (2.2, 4.6), (1.2, 5.6), (1.0, 6.2), (0.0, 6.2)], (0, 0, 0), MAT['orange'], seg=28,
                 fn=lambda a, k, r, h: (1 + 0.025 * math.sin(a * 6), 0))]
for i in range(18):
    a = i * 0.7
    y = 0.6 + i * 0.28
    rr = 2.6 if 1.4 < y < 4.4 else 2.0
    dparts.append(K.box((0.9, 0.18, 0.22), (math.cos(a) * (rr + 0.1), y, -math.sin(a) * (rr + 0.1)), MAT['white'], bevel=0.04, segments=1, col=None, yaw=a))
dparts.append(K.torus(1.0, 0.14, (0, 6.2, 0), MAT['chrome'], seg=16, seg2=5))
drum = K.join(dparts)
tf(drum, (-40.0, 3.2, -146.0), pitch=1.05)
K.slab((-44, 1.0, -151), (-36, 1.6, -141), MAT['black'], bevel=0.15)
for (x, z) in ((-43.2, -150.2), (-36.8, -150.2), (-43.2, -141.8), (-36.8, -141.8)):
    K.cyl(0.9, 0.6, (x, 0.9, z), MAT['black'], seg=16, axis='x', col=None)
    K.cyl(0.45, 0.65, (x, 0.9, z), MAT['chrome'], seg=12, axis='x', col=None)
K.slab((-37.6, 1.6, -143.0), (-35.6, 4.4, -140.6), MAT['yellow'], bevel=0.2)
K.col_box((-43, 0, -152), (-36, 8, -140))
# the generator shed on the island, roller door (dyn), hold-open lever inside, the generator
SX0, SX1, SZ0, SZ1, SH = -24.0, -8.0, -166.0, -152.0, 8.0
K.slab((-26, 0, -168), (-6, 0.12, -150), MAT['concrete'], bevel=0.04)
K.slab((SX0, 0, SZ1 - 0.4), (-20, SH, SZ1), MAT['brick'], bevel=0.05)
K.slab((-12, 0, SZ1 - 0.4), (SX1, SH, SZ1), MAT['brick'], bevel=0.05)
K.slab((-20, 6.2, SZ1 - 0.4), (-12, SH, SZ1), MAT['brick'], bevel=0.05)
K.slab((SX0, 0, SZ0), (SX1, SH, SZ0 + 0.4), MAT['brick'], bevel=0.05)
K.slab((SX0, 0, SZ0 + 0.4), (SX0 + 0.4, SH, SZ1 - 0.4), MAT['brick'], bevel=0.05)
K.slab((SX1 - 0.4, 0, SZ0 + 0.4), (SX1, SH, SZ1 - 0.4), MAT['brick'], bevel=0.05)
K.slab((SX0 - 0.4, SH, SZ0 - 0.4), (SX1 + 0.4, SH + 0.5, SZ1 + 0.6), MAT['galv'], bevel=0.1)
rd = K.join([K.box((8.0, 0.36, 0.2), (-16.0, 0.3 + i * 0.4, SZ1 - 0.2), MAT['galv'], bevel=0.05, segments=1, col=None) for i in range(15)] +
            [text('POWER', (-16.0, 3.6, SZ1 - 0.06), 0.8, MAT['red'], depth=0.04)], dyn='roller')
K.slab((-20.6, 6.0, SZ1 - 0.2), (-11.4, 6.9, SZ1 + 0.5), MAT['galv'], bevel=0.25, col=None)
text('DANGER: VOLTS & FEELINGS', (-16.0, 7.4, SZ1 + 0.02), 0.42, MAT['yellow'], depth=0.03)
K.slab((-23.2, 0, -154.2), (-22.4, 1.4, -153.4), MAT['concrete'], bevel=0.08)
hl = K.join([K.cyl(0.07, 0.9, (-22.8, 1.4, -153.8), MAT['chrome'], seg=6, col=None), K.sphere(0.16, (-22.8, 2.3, -153.8), MAT['red'], seg=8)], dyn='hold_handle')
K.origin_to(hl, (-22.8, 1.4, -153.8))
K.marker('lever_hold', (-22.8, 0, -153.2))
gen = []
gen.append(K.box((7.0, 4.0, 4.0), (-16.0, 2.2, -162.6), MAT['yellow'], bevel=0.4, segments=2, col=None))
gen.append(K.box((7.4, 0.4, 4.4), (-16.0, 0.2, -162.6), MAT['black'], bevel=0.1, segments=1, col=None))
for i in range(6):
    gen.append(K.box((0.12, 2.0, 3.0), (-18.8 + i * 0.5, 2.6, -160.55), MAT['black'], bevel=0.02, segments=1, col=None))
gen.append(K.cyl(0.35, 3.5, (-13.6, 4.0, -163.8), MAT['galv'], seg=10, col=None))
gen.append(K.box((2.2, 1.6, 0.2), (-14.0, 2.8, -160.5), MAT['black'], bevel=0.05, segments=1, col=None))
gen.append(text('N&E 3000', (-16.0, 3.9, -160.55), 0.5, MAT['black'], depth=0.03))
K.join(gen)
K.col_box((-19.7, 0, -164.8), (-12.3, 4.2, -160.4))
K.cyl(0.55, 0.5, (-14.0, 1.0, -160.2), MAT['galv'], seg=12, axis='z', col=None)
K.marker('sock_gen', (-14.0, 0, -159.6))
gl = K.join([K.cyl(0.25, 0.1, (-15.0 + i * 0.5, 3.4, -160.4), MAT['glass'], seg=8, axis='z', col=None) for i in range(3)], dyn='gen_lights')
checkpoint('island', (-16.0, 0.12, -150.8), (4.0, 0, 0))
# the brick-pallet Sokoban: push a pallet against the timber stack so Nico can climb to the heavy button
K.slab((18, 0, -166), (24, 3.4, -160), TIM, bevel=0.1)
for i in range(6):
    K.box((6.2, 0.1, 0.2), (21, 0.55 + i * 0.55, -159.9), MAT['drift'] if 'drift' in MAT else MAT['black'], bevel=0.0, segments=1, col=None)
K.marker('btn_roll', (21.0, 3.4, -163.0))
btn = lathe2([(0.0, 0.2), (1.0, 0.2), (1.05, 0.1), (1.1, 0.0)], (0, 0, 0), MAT['red'], seg=20)
K._statics.remove(btn)
btn.location = K.B((21.0, 3.4, -163.0))
btn.name = 'btn_roll_mesh'
btn['dyn'] = 1
text('HEAVY BUTTON', (21.0, 3.42, -161.2), 0.4, MAT['white'], depth=0.02, upright=False)
text('(NICO-SIZED)', (21.0, 3.42, -160.5), 0.3, MAT['white'], depth=0.02, upright=False)
for nm, (x, z) in (('crateA', (11.0, -151.0)), ('crateB', (15.0, -157.0))):
    pc = [K.box((2.0, 0.3, 2.0), (0, -0.85, 0), TIM, bevel=0.04, segments=1, col=None)]
    for r in range(3):
        for c in range(2):
            pc.append(K.box((1.95, 0.52, 0.95), (0, -0.42 + r * 0.55, -0.48 + c * 0.97), BR, bevel=0.05, segments=1, col=None))
    co = K.join(pc, dyn=nm)
    co.location = K.B((x, 1.0, z))
for (mn, mx) in (((7, 0, -160), (12, 1.6, -158)), ((14, 0, -146), (16, 2.4, -141)), ((25, 0, -152), (27, 2.4, -146))):
    K.slab(mn, mx, TIM, bevel=0.08)
checkpoint('stack', (14.0, 0, -148.0), (0, 0, 2.0))

# ================================================================ B5  THE HOUSE (outside) AND THE HOIST
print('B5 house…')
HX0, HX1, HZ0, HZ1, HF = -14.0, 14.0, -264.0, -172.0, 8.0
REN = MAT['render']
K.slab((HX0, 0, HZ0), (HX1, HF, HZ1), REN, bevel=0.1)                       # the (unfinished) ground floor block
K.slab((HX0 - 0.3, HF + 12.0, HZ0 - 0.3), (HX1 + 0.3, HF + 12.4, HZ1 + 0.3), MAT['white'], bevel=0.1)
# facade walls of the upper floor (interior is real-size and cosy), with the door at x -1.6..1.6
K.slab((HX0, HF, HZ1 - 0.5), (-1.6, HF + 12.0, HZ1), REN, bevel=0.06)
K.slab((1.6, HF, HZ1 - 0.5), (HX1, HF + 12.0, HZ1), REN, bevel=0.06)
K.slab((-1.6, HF + 3.0, HZ1 - 0.5), (1.6, HF + 12.0, HZ1), REN, bevel=0.06)
K.slab((HX0, HF, HZ0), (HX1, HF + 12.0, HZ0 + 0.5), REN, bevel=0.06)
K.slab((HX0, HF, HZ0 + 0.5), (HX0 + 0.5, HF + 12.0, HZ1 - 0.5), REN, bevel=0.06)
K.slab((HX1 - 0.5, HF, HZ0 + 0.5), (HX1, HF + 12.0, HZ1 - 0.5), REN, bevel=0.06)
# pitched slate roof with a chimney, gable trims, a bat weathervane
for s_ in (-1, 1):
    rf = K.box((16.6, 0.4, 93.0), (0, 0, 0), MAT['slate'], bevel=0.1, segments=1, col=None)
    tf(rf, (s_ * 7.0, HF + 16.2, (HZ0 + HZ1) / 2), roll=s_ * 0.62)
K.slab((-0.5, HF + 20.6, HZ0 - 0.6), (0.5, HF + 21.2, HZ1 + 0.6), MAT['black'], bevel=0.1, col=None)
gab = K.extrude([(-14.3, 0.0), (14.3, 0.0), (0.0, 9.0)], 0, 0.4, REN, bevel=0.05, col=None)
tf(gab, (0, HF + 12.4, HZ1 + 0.2), pitch=-PI / 2)
gab2 = K.extrude([(-14.3, 0.0), (14.3, 0.0), (0.0, 9.0)], 0, 0.4, REN, bevel=0.05, col=None)
tf(gab2, (0, HF + 12.4, HZ0 - 0.2), pitch=-PI / 2)
K.cyl(1.4, 0.3, (0, HF + 15.6, HZ1 + 0.45), MAT['black'], seg=24, axis='z', col=None)
K.cyl(1.15, 0.2, (0, HF + 15.6, HZ1 + 0.55), MAT['glow'], seg=24, axis='z', col=None)
K.box((2.3, 0.12, 0.1), (0, HF + 15.6, HZ1 + 0.68), MAT['black'], bevel=0.0, segments=1, col=None)
K.box((0.12, 2.3, 0.1), (0, HF + 15.6, HZ1 + 0.68), MAT['black'], bevel=0.0, segments=1, col=None)
K.slab((7.0, HF + 14.0, -200.0), (9.4, HF + 22.0, -197.6), MAT['brick'], bevel=0.05, col=None)
for i in range(3):
    K.sphere(1.0 + i * 0.4, (8.2 + i * 0.6, HF + 23.0 + i * 1.6, -198.8 - i * 0.4), MAT['white'], seg=10).name = 'smoke'
vn = K.extrude([(-1.3, 0.0), (-0.9, 0.35), (-0.5, 0.15), (-0.2, 0.45), (0.0, 0.25), (0.2, 0.45), (0.5, 0.15), (0.9, 0.35), (1.3, 0.0), (0.7, -0.15), (0.3, -0.05), (0.0, -0.35), (-0.3, -0.05), (-0.7, -0.15)], 0, 0.1, MAT['black'], bevel=0.02, col=None)
tf(vn, (0, HF + 23.5, HZ1 + 3.0), pitch=PI / 2, s=1.5)
K.cyl(0.08, 2.4, (0, HF + 21.0, HZ1 + 3.0), MAT['black'], seg=6, col=None)
# facade: glowing windows with flower boxes, the door frame, porch lamps, house number 12, a mailbox
for (x, y) in ((-9.0, HF + 4.0), (9.0, HF + 4.0), (-9.0, 3.0), (9.0, 3.0), (-4.5, HF + 8.5), (4.5, HF + 8.5)):
    lit = y > HF
    K.slab((x - 1.8, y - 1.5, HZ1 - 0.1), (x + 1.8, y + 1.5, HZ1 + 0.08), MAT['glow'] if lit else MAT['black'], bevel=0.0, col=None)
    for dx in (-1.9, 1.9):
        K.slab((x + dx - 0.12, y - 1.6, HZ1), (x + dx + 0.12, y + 1.6, HZ1 + 0.2), MAT['black'], bevel=0.02, col=None)
    K.slab((x - 2.0, y + 1.5, HZ1), (x + 2.0, y + 1.75, HZ1 + 0.22), MAT['black'], bevel=0.02, col=None)
    K.slab((x - 0.06, y - 1.5, HZ1), (x + 0.06, y + 1.5, HZ1 + 0.14), MAT['black'], bevel=0.0, col=None)
    K.slab((x - 1.9, y - 2.0, HZ1), (x + 1.9, y - 1.5, HZ1 + 0.7), MAT['black'] if lit else TIM, bevel=0.06, col=None)
    if lit:
        for i in range(7):
            K.sphere(0.24, (x - 1.5 + i * 0.5, y - 1.35, HZ1 + 0.4), MAT['purple'] if i % 2 else MAT['pink'], seg=6)
    else:
        for dy in (-0.6, 0.6):
            K.box((4.2, 0.4, 0.12), (x, y + dy, HZ1 + 0.2), TIM, bevel=0.03, segments=1, col=None, yaw=0.0)
text('NOT FINISHED YET', (-9.0, 3.0, HZ1 + 0.35), 0.42, MAT['black'], depth=0.03)
for x in (-1.8, 1.8):
    K.slab((x - 0.2, HF, HZ1), (x + 0.2, HF + 3.3, HZ1 + 0.3), MAT['black'], bevel=0.05, col=None)
K.slab((-2.0, HF + 3.1, HZ1), (2.0, HF + 3.5, HZ1 + 0.3), MAT['black'], bevel=0.05, col=None)
text('12', (0, HF + 4.2, HZ1 + 0.1), 0.6, MAT['brass'], depth=0.05)
for x in (-2.8, 2.8):
    lathe2([(0.0, 0.0), (0.25, 0.05), (0.3, 0.7), (0.0, 0.8)], (x, HF + 2.2, HZ1 + 0.3), MAT['glow'], seg=10)
# the balcony at the door, the hoist (dyn moving platform, runs once the generator is on), its yellow mast
K.slab((-5.0, HF - 0.4, HZ1), (5.0, HF, HZ1 + 4.0), MAT['concrete'], bevel=0.08)
for x in (-5.0, 5.0):
    tube([(x, HF, HZ1 + 4.0), (x, HF + 1.1, HZ1 + 4.0)], 0.06, MAT['black'], seg=4)
tube([(-5.0, HF + 1.1, HZ1 + 4.0), (-2.2, HF + 1.1, HZ1 + 4.0)], 0.06, MAT['black'], seg=4)
tube([(2.2, HF + 1.1, HZ1 + 4.0), (5.0, HF + 1.1, HZ1 + 4.0)], 0.06, MAT['black'], seg=4)
HOIST0 = (0.0, 0.15, HZ1 + 5.9)
hpo = K.join([K.box((4.0, 0.3, 3.6), (0, 0, 0), MAT['galv'], bevel=0.05, segments=1, col=None)] +
             [tube([(sx * 1.9, 0.15, 1.7), (sx * 1.9, 1.1, 1.7)], 0.06, MAT['yellow'], seg=4) for sx in (-1, 1)] +
             [tube([(-1.9, 1.1, 1.7), (1.9, 1.1, 1.7)], 0.06, MAT['yellow'], seg=4)], dyn='hoist2')
hpo.location = K.B(HOIST0)
K.marker('hoist2_lo', HOIST0)
K.marker('hoist2_hi', (0.0, HF - 0.15, HZ1 + 5.9))
for x in (-2.3, 2.3):
    K.cyl(0.18, HF + 4.0, (x, 0, HZ1 + 7.9), MAT['yellow'], seg=8, col=None)
K.slab((-2.5, HF + 4.0, HZ1 + 7.6), (2.5, HF + 4.4, HZ1 + 8.2), MAT['yellow'], bevel=0.05, col=None)
checkpoint('house', (0.0, 0, HZ1 + 9.5), (3.4, 0, 0))
# front garden: a black picket fence, stepping-stone path, rose bushes, a little tree, lanterns, mailbox
for x0, x1 in ((-14.0, -3.0), (3.0, 14.0)):
    x = x0
    while x <= x1:
        K.box((0.22, 1.5, 0.12), (x, 0.75, HZ1 + 2.6), MAT['black'], bevel=0.05, segments=1, col=None)
        lathe2([(0.11, 0.0), (0.0, 0.25)], (x, 1.5, HZ1 + 2.6), MAT['black'], seg=4, smooth=False)
        x += 0.6
    for y in (0.4, 1.1):
        K.box((x1 - x0, 0.12, 0.08), ((x0 + x1) / 2, y, HZ1 + 2.66), MAT['black'], bevel=0.0, segments=1, col=None)
    K.col_box((x0, 0, HZ1 + 2.45), (x1, 1.6, HZ1 + 2.75))
r_ = random.Random(12)
for side in (-1, 1):
    for i in range(5):
        x = side * (5.0 + i * 1.8)
        z = HZ1 + 0.9
        lathe2([(0.0, 0.0), (0.7, 0.25), (0.75, 0.8), (0.45, 1.3), (0.0, 1.4)], (x, 0, z), MAT['leaf'], seg=10, fn=noise_fn(i * 3 + side, 1.6))
        for k in range(4):
            K.sphere(0.18, (x + r_.uniform(-0.5, 0.5), r_.uniform(0.8, 1.3), z + r_.uniform(-0.3, 0.5)), MAT['purple'] if k % 2 else MAT['red'], seg=6)
lathe2([(0.0, 0.0), (0.45, 0.0), (0.35, 2.0), (0.28, 4.6), (0.0, 4.8)], (-19.0, 0, HZ1 + 2.0), MAT['woodraw'], seg=10)
for (dx, dy, dz, r) in ((0, 5.6, 0, 2.2), (1.4, 5.0, 0.6, 1.6), (-1.3, 5.2, -0.4, 1.7), (0.3, 6.8, -0.3, 1.5)):
    K.sphere(r, (-19.0 + dx, dy, HZ1 + 2.0 + dz), MAT['leaf'], seg=12, scale=(1.0, 0.85, 1.0))
K.col_cyl((-19.0, 0, HZ1 + 2.0), 0.45, 4.8)
for x in (-2.6, 2.6):
    K.cyl(0.09, 1.8, (x, 0, HZ1 + 2.6), MAT['black'], seg=6, col=None)
    lathe2([(0.0, 0.0), (0.25, 0.05), (0.3, 0.6), (0.0, 0.7)], (x, 1.8, HZ1 + 2.6), MAT['glow'], seg=8)
K.cyl(0.08, 1.4, (6.0, 0, HZ1 + 3.2), MAT['black'], seg=6, col=None)
K.box((0.7, 0.55, 1.0), (6.0, 1.65, HZ1 + 3.2), MAT['black'], bevel=0.2, segments=2, col=None)
text('N & E', (6.36, 1.65, HZ1 + 3.2), 0.18, MAT['brass'], depth=0.02, yaw=PI / 2)
# side windows (the rooms of memory lane glow through them), drainpipes
for sx in (-1, 1):
    xw = sx * (HX1 + 0.05)
    for z in (-180.0, -192.0, -204.0, -216.0, -228.0, -249.0):
        for (y, lit) in ((HF + 4.2, True), (3.6, False)):
            K.slab((xw - 0.08, y - 1.4, z - 1.3), (xw + 0.08, y + 1.4, z + 1.3), MAT['glow'] if lit else MAT['black'], bevel=0.0, col=None)
            K.slab((xw - 0.15, y - 1.5, z - 1.42), (xw + 0.15, y + 1.5, z - 1.28), MAT['black'], bevel=0.02, col=None)
            K.slab((xw - 0.15, y - 1.5, z + 1.28), (xw + 0.15, y + 1.5, z + 1.42), MAT['black'], bevel=0.02, col=None)
            K.slab((xw - 0.15, y - 0.05, z - 1.3), (xw + 0.15, y + 0.05, z + 1.3), MAT['black'], bevel=0.0, col=None)
            K.slab((xw - 0.4 * sx * -1 - 0.2, y - 1.7, z - 1.5), (xw + 0.2 + 0.4 * sx, y - 1.5, z + 1.5), MAT['white'], bevel=0.03, col=None)
    for z in (HZ1 - 0.5, HZ0 + 0.5):
        K.cyl(0.18, HF + 12.0, (sx * (HX1 + 0.25), 0, z), MAT['black'], seg=8, col=None)
# corner quoins and a trim band on the house
for x in (HX0 + 0.25, HX1 - 0.25):
    for i in range(10):
        K.box((0.7 if i % 2 else 0.5, 0.9, 0.55), (x, 0.6 + i * 1.95, HZ1 + 0.1), MAT['stone'], bevel=0.06, segments=1, col=None)
K.slab((HX0 - 0.15, HF - 0.3, HZ1 - 0.1), (HX1 + 0.15, HF + 0.1, HZ1 + 0.25), MAT['white'], bevel=0.05, col=None)


# ================================================================ B6  MEMORY LANE (the upper floor, real size and cosy)
print('B6 memory lane…')
FL, CE = HF, HF + 4.2                          # floor and ceiling of the upper floor
HW = 1.8                                        # half width of the hallway
K.slab((HX0 + 0.5, FL - 0.05, HZ0 + 0.5), (HX1 - 0.5, FL + 0.02, HZ1 - 0.5), MAT['floor'], bevel=0.0, col=None)
K.slab((HX0 + 0.5, CE, HZ0 + 0.5), (HX1 - 0.5, CE + 0.3, HZ1 - 0.5), MAT['white'], bevel=0.0)
DOORS = [-180.0, -192.0, -204.0, -216.0, -228.0]
PARTS = [-174.0, -186.0, -198.0, -210.0, -222.0, -234.0]
# hallway walls with door openings (1.6 wide, 2.6 high), wallpaper, skirting, sconces, a runner rug
for s_ in (-1, 1):
    x0, x1 = (s_ * HW, s_ * (HW + 0.25)) if s_ > 0 else (s_ * (HW + 0.25), s_ * HW)
    z = HZ1 - 0.5
    for dz in DOORS + [-236.0 - 0.8]:
        if dz < -235:
            K.slab((x0, FL, -236.0), (x1, CE, z), MAT['wallpaper'], bevel=0.0)
            break
        K.slab((x0, FL, dz + 0.8), (x1, CE, z), MAT['wallpaper'], bevel=0.0)
        K.slab((x0, FL + 2.6, dz - 0.8), (x1, CE, dz + 0.8), MAT['wallpaper'], bevel=0.0)
        z = dz - 0.8
    K.slab((s_ * (HW - 0.05) - 0.05, FL, -236), (s_ * (HW - 0.05) + 0.05, FL + 0.25, HZ1 - 0.5), MAT['black'], bevel=0.0, col=None)
K.slab((-1.0, FL, -234.5), (1.0, FL + 0.03, -173.0), MAT['rug'], bevel=0.0, col=None)
for z in range(-176, -234, -6):
    for s_ in (-1, 1):
        lathe2([(0.0, 0.0), (0.16, 0.05), (0.22, 0.4), (0.0, 0.45)], (s_ * (HW - 0.15), FL + 2.9, z), MAT['glow'], seg=8)
        K.box((0.12, 0.3, 0.12), (s_ * (HW - 0.06), FL + 2.85, z), MAT['brass'], bevel=0.02, segments=1, col=None)
# coat rack by the door: his leather jacket, her lace coat, the black umbrella from the beach
K.cyl(0.06, 2.4, (-1.4, FL, -174.2), MAT['black'], seg=6, col=None)
for (dz, m) in ((-0.25, MAT['black']), (0.25, MAT['velvet'])):
    K.box((0.5, 1.2, 0.35), (-1.45, FL + 1.6, -174.2 + dz), m, bevel=0.15, segments=1, col=None)
lathe2([(0.0, 0.0), (0.3, 0.25), (0.05, 1.6), (0.0, 1.7)], (1.45, FL, -174.4), MAT['black'], seg=10)
# rooms: partitions, back walls, doors (dyn, slide into the wall), a soft lamp each
for s_ in (-1, 1):
    xo = s_ * 9.8
    K.slab((min(xo, s_ * (HW + 0.25)), FL, -236.0), (max(xo, s_ * (HW + 0.25)), CE, -235.7), MAT['wallpaper'], bevel=0.0)
    for pz in PARTS[:-1]:
        K.slab((min(xo, s_ * (HW + 0.25)), FL, pz - 0.15), (max(xo, s_ * (HW + 0.25)), CE, pz + 0.15), MAT['wallpaper'], bevel=0.0)
    K.slab((min(xo, xo + s_ * 0.3), FL, -236.0), (max(xo, xo + s_ * 0.3), CE, HZ1 - 0.5), MAT['wallpaper'], bevel=0.0)
for i, dz in enumerate(DOORS):
    for s_, side in ((-1, 'L'), (1, 'R')):
        d = K.join([K.box((0.12, 2.55, 1.58), (s_ * (HW + 0.12), FL + 1.28, dz), MAT['floor'], bevel=0.03, segments=1, col=None),
                    K.cyl(0.06, 0.12, (s_ * (HW - 0.0), FL + 1.25, dz + 0.55), MAT['brass'], seg=8, axis='x', col=None)], dyn='door_%s%d' % (side, i + 1))
        K.marker('door_%s%d' % (side, i + 1) + '_m', (s_ * HW, FL, dz))
        lathe2([(0.0, 0.0), (0.5, 0.0), (0.2, 0.3), (0.06, 1.4), (0.4, 1.6), (0.55, 2.2), (0.0, 2.25)], (s_ * 8.6, FL, dz - 3.8), MAT['glow'], seg=10)
# ---- little rooms, one per memory (a pedestal, the memento, a frame on the back wall, a brass plaque)
def plaque(s_, dz, label):
    K.slab((s_ * 9.75 - 0.05, FL + 3.0, dz - 1.6), (s_ * 9.75 + 0.05, FL + 3.6, dz + 1.6), MAT['brass'], bevel=0.02, col=None)
    text(label, (s_ * 9.68, FL + 3.3, dz), 0.26, MAT['black'], depth=0.02, yaw=-s_ * PI / 2)
def pedestal(s_, dz, h=1.0):
    K.slab((s_ * 6.0 - 1.0, FL, dz - 1.0), (s_ * 6.0 + 1.0, FL + h, dz + 1.0), MAT['floor'], bevel=0.08)
    return (s_ * 6.0, FL + h, dz)
def frame(s_, dz, m, w=2.4, h=1.6):
    K.slab((s_ * 9.7 - 0.06, FL + 1.4, dz - w / 2 - 0.15), (s_ * 9.7 + 0.06, FL + 1.4 + h + 0.3, dz + w / 2 + 0.15), MAT['brass'], bevel=0.03, col=None)
    K.slab((s_ * 9.62 - 0.05, FL + 1.55, dz - w / 2), (s_ * 9.62 + 0.05, FL + 1.55 + h, dz + w / 2), m, bevel=0.0, col=None)
# L1 sandwich shop
p = pedestal(-1, DOORS[0])
text('FOOTLONG', (-9.6, FL + 1.9, DOORS[0]), 0.5, MAT['glow'], depth=0.06, yaw=PI / 2)
K.cyl(1.0, 0.06, p, MAT['white'], seg=20, col=None)
K.cyl(0.35, 1.5, (p[0], p[1] + 0.25, p[2]), MAT['woodraw'], seg=10, axis='z', col=None)
for i, m in enumerate((MAT['leaf'], MAT['red'], MAT['yellow'])):
    K.box((0.75, 0.05, 1.4), (p[0], p[1] + 0.45 + i * 0.06, p[2]), m, bevel=0.02, segments=1, col=None)
K.cyl(0.35, 1.5, (p[0], p[1] + 0.68, p[2]), MAT['woodraw'], seg=10, axis='z', col=None)
plaque(-1, DOORS[0], 'THE FIRST SANDWICH')
# R1 zoo: a plush capybara and a poster
p = pedestal(1, DOORS[0], 0.6)
cap_ = [K.sphere(0.7, (p[0], p[1] + 0.6, p[2]), MAT['cardboard'], seg=12, scale=(0.8, 0.75, 1.2)),
        K.sphere(0.4, (p[0], p[1] + 0.95, p[2] + 0.85), MAT['cardboard'], seg=10, scale=(0.9, 0.85, 1.1))]
for s2 in (-1, 1):
    cap_.append(K.sphere(0.06, (p[0] + s2 * 0.2, p[1] + 1.05, p[2] + 1.22), MAT['black'], seg=6))
    cap_.append(K.sphere(0.1, (p[0] + s2 * 0.28, p[1] + 1.3, p[2] + 0.7), MAT['cardboard'], seg=6))
K.join(cap_)
frame(1, DOORS[0], MAT['leaf'])
text('WILD AT HEART', (9.55, FL + 2.3, DOORS[0]), 0.28, MAT['white'], depth=0.02, yaw=-PI / 2)
plaque(1, DOORS[0], 'THE ZOO DAY')
# L2 theme park: a coaster model with a loop
p = pedestal(-1, DOORS[1])
loop = [(p[0] + 0.0, p[1] + 1.0 + math.sin(a) * 0.8, p[2] + math.cos(a) * 0.8) for a in [i * TAU / 12 for i in range(13)]]
tube([(p[0], p[1] + 0.3, p[2] - 0.9), (p[0], p[1] + 1.0, p[2] - 0.8)] + loop[1:-1] + [(p[0], p[1] + 0.3, p[2] + 0.9)], 0.05, MAT['red'], seg=4, res=2)
for z in (-0.8, 0.8):
    K.cyl(0.04, 1.0, (p[0], p[1], p[2] + z), MAT['chrome'], seg=6, col=None)
K.box((0.3, 0.2, 0.4), (p[0], p[1] + 1.9, p[2]), MAT['purple'], bevel=0.05, segments=1, col=None)
plaque(-1, DOORS[1], 'THE LOOPING THAT SCREAMED')
# R2 academy: spellbooks, a candle, a wand
p = pedestal(1, DOORS[1])
for i, m in enumerate((MAT['red'], MAT['purple'], MAT['leaf'], MAT['black'])):
    K.box((0.9, 0.18, 1.2), (p[0], p[1] + 0.09 + i * 0.19, p[2]), m, bevel=0.03, segments=1, col=None, yaw=0.2 * i)
lathe2([(0.12, 0.0), (0.12, 0.6), (0.0, 0.62)], (p[0] + 0.6, p[1], p[2] + 0.6), MAT['white'], seg=8)
lathe2([(0.0, 0.0), (0.06, 0.05), (0.0, 0.25)], (p[0] + 0.6, p[1] + 0.62, p[2] + 0.6), MAT['glow'], seg=6)
tube([(p[0] - 0.5, p[1] + 0.82, p[2] - 0.4), (p[0] + 0.3, p[1] + 0.85, p[2] + 0.5)], 0.03, MAT['woodraw'], seg=4)
plaque(1, DOORS[1], 'THE CASTLE OF SPELLS')
# L3 apartment: moving boxes (one taped shut: Nico, photo #3 inside), a key on a hook
for i, (dx, dy) in enumerate(((0.0, 0.0), (0.2, 0.9), (-1.2, 0.0))):
    K.box((1.0, 0.9, 1.0), (-6.0 + dx, FL + 0.45 + dy, DOORS[2] + 1.0 - i * 0.3), MAT['cardboard'], bevel=0.04, segments=1, col=None)
text('HOME SWEET BOX', (-6.0, FL + 0.6, DOORS[2] + 1.52), 0.16, MAT['black'], depth=0.01)
bx = K.join([K.box((1.2, 1.1, 1.2), (-7.0, FL + 0.55, DOORS[2] - 2.0), MAT['cardboard'], bevel=0.04, segments=1, col=None),
             K.box((1.22, 0.04, 0.3), (-7.0, FL + 1.11, DOORS[2] - 2.0), MAT['yellow'], bevel=0.0, segments=1, col=None),
             text('FRAGILE: US', (-7.0, FL + 0.6, DOORS[2] - 1.38), 0.14, MAT['red'], depth=0.01)], dyn='giftbox')
K.marker('photo3', (-7.0, FL + 0.5, DOORS[2] - 2.0))
K.cyl(0.05, 0.25, (-9.65, FL + 1.8, DOORS[2] + 1.5), MAT['brass'], seg=6, axis='x', col=None)
K.torus(0.12, 0.03, (-9.5, FL + 1.6, DOORS[2] + 1.5), MAT['brass'], seg=10, seg2=4, axis='x')
plaque(-1, DOORS[2], 'OUR FIRST FLAT')
# R3 gaming: a CRT on a low table, two controllers, a beanbag
p = pedestal(1, DOORS[2], 0.7)
K.box((1.3, 1.1, 1.2), (p[0], p[1] + 0.55, p[2]), MAT['black'], bevel=0.12, segments=1, col=None)
K.box((0.05, 0.75, 0.95), (p[0] - 0.66, p[1] + 0.6, p[2]), MAT['screen'], bevel=0.02, segments=1, col=None)
for dz in (-0.5, 0.5):
    K.box((0.35, 0.1, 0.22), (p[0] - 1.6, FL + 0.6, p[2] + dz), MAT['purple'] if dz < 0 else MAT['red'], bevel=0.05, segments=1, col=None)
K.sphere(0.9, (p[0] - 1.9, FL + 0.45, p[2]), MAT['velvet'], seg=12, scale=(1.0, 0.55, 1.1))
plaque(1, DOORS[2], 'PLAYER TWO')
# L4 concert: a guitar on a stand, a band poster
p = pedestal(-1, DOORS[3], 0.3)
body = K.extrude([(math.cos(a) * (0.55 if math.sin(a) > 0 else 0.45) * (1 + 0.25 * math.cos(2 * a)), math.sin(a) * 0.7) for a in [i * TAU / 20 for i in range(20)]], 0, 0.15, MAT['black'], bevel=0.03, col=None)
tf(body, (p[0], p[1] + 0.9, p[2]), pitch=PI / 2, yaw=PI / 2)
K.box((0.12, 1.6, 0.14), (p[0], p[1] + 2.3, p[2]), MAT['woodraw'], bevel=0.02, segments=1, col=None)
frame(-1, DOORS[3], MAT['red'])
text('MOSH PIT', (-9.55, FL + 2.4, DOORS[3]), 0.35, MAT['black'], depth=0.02, yaw=PI / 2)
plaque(-1, DOORS[3], 'FRONT ROW, EARS RINGING')
# R4 graveyard: a jack-o'-lantern and a small tombstone
p = pedestal(1, DOORS[3], 0.4)
lathe2([(0.0, 0.0), (0.55, 0.08), (0.7, 0.4), (0.55, 0.75), (0.0, 0.8)], p, MAT['orange'], seg=16, fn=lambda a, k, r, h: (1 + 0.08 * abs(math.sin(a * 4)), 0))
for dx in (-0.2, 0.2):
    K.box((0.05, 0.14, 0.14), (p[0] - 0.68, p[1] + 0.5, p[2] + dx), MAT['glow'], bevel=0.0, segments=1, col=None)
K.box((0.05, 0.08, 0.4), (p[0] - 0.68, p[1] + 0.25, p[2]), MAT['glow'], bevel=0.0, segments=1, col=None)
K.slab((7.6, FL, DOORS[3] + 1.5), (7.9, FL + 1.2, DOORS[3] + 2.5), MAT['stone'], bevel=0.1)
text("R.I.P. KLOPSI'S DIET", (7.55, FL + 0.8, DOORS[3] + 2.0), 0.1, MAT['black'], depth=0.01, yaw=-PI / 2)
plaque(1, DOORS[3], 'A VERY GOTH HALLOWEEN')
# L5 snow globe on a shelf
p = pedestal(-1, DOORS[4])
lathe2([(0.6, 0.0), (0.65, 0.3), (0.0, 0.32)], p, MAT['woodraw'], seg=16)
lathe2([(0.0, 0.0), (0.55, 0.15), (0.7, 0.6), (0.55, 1.1), (0.0, 1.3)], (p[0], p[1] + 0.3, p[2]), MAT['glass'], seg=18)
K.box((0.3, 0.3, 0.3), (p[0], p[1] + 0.5, p[2]), MAT['red'], bevel=0.03, segments=1, col=None)
lathe2([(0.0, 0.0), (0.18, 0.0), (0.0, 0.4)], (p[0] + 0.25, p[1] + 0.35, p[2] + 0.2), MAT['leaf'], seg=6)
plaque(-1, DOORS[4], 'CHRISTMAS MARKET')
# R5 beach: the message bottle and a jar of shells
p = pedestal(1, DOORS[4])
bt = lathe2([(0.0, 0.0), (0.2, 0.0), (0.22, 0.6), (0.1, 0.8), (0.1, 0.95), (0.0, 0.95)], (0, 0, 0), MAT['glass'], seg=12)
tf(bt, (p[0], p[1] + 0.22, p[2]), roll=PI / 2)
lathe2([(0.3, 0.0), (0.32, 0.7), (0.0, 0.72)], (p[0] + 0.4, p[1], p[2] + 0.6), MAT['glass'], seg=12)
for i in range(5):
    K.sphere(0.08, (p[0] + 0.4 + math.cos(i) * 0.15, p[1] + 0.1 + i * 0.1, p[2] + 0.6 + math.sin(i) * 0.15), MAT['pink'], seg=6)
plaque(1, DOORS[4], 'SALT & SAND (SOMEDAY)')
# the double door to the living room at the end of the hall, and two doormats (plates)
for nm, x0 in (('ldoor_L', -HW), ('ldoor_R', 0.0)):
    K.join([K.box((HW - 0.05, 3.0, 0.15), (x0 + HW / 2, FL + 1.5, -236.0), MAT['floor'], bevel=0.04, segments=1, col=None),
            K.box((HW - 0.6, 1.0, 0.04), (x0 + HW / 2, FL + 2.0, -235.9), MAT['glass'], bevel=0.0, segments=1, col=None),
            K.cyl(0.06, 0.2, (x0 + (HW - 0.3 if x0 < 0 else 0.3), FL + 1.3, -235.85), MAT['brass'], seg=8, axis='z', col=None)], dyn=nm)
K.slab((-HW, FL + 3.0, -236.15), (HW, CE, -235.85), MAT['wallpaper'], bevel=0.0)
for nm, x in (('mat_L', -0.95), ('mat_R', 0.95)):
    m_ = K.box((1.5, 0.05, 1.0), (x, FL + 0.03, -233.6), MAT['rug'], bevel=0.02, segments=1, col=None)
    K._statics.remove(m_)
    m_.name = nm
    m_['dyn'] = 1
    K.marker('mk_' + nm, (x, FL, -233.6))
text('HIS', (-0.95, FL + 0.07, -233.6), 0.25, MAT['white'], depth=0.01, upright=False)
text('HERS', (0.95, FL + 0.07, -233.6), 0.25, MAT['white'], depth=0.01, upright=False)
checkpoint('hall', (0.0, FL, -175.5), (1.2, 0, -0.3))

# ================================================================ B7  THE LIVING ROOM OF THEIR OLD AGE
print('B7 living room…')
LZ0, LZ1, LX = -262.0, -236.0, 12.0
LCE = FL + 5.2
K.slab((-LX, FL, LZ0), (LX, LCE, LZ0 + 0.3), MAT['wallpaper'], bevel=0.0)
K.slab((-LX, FL, LZ0), (-LX + 0.3, LCE, LZ1), MAT['wallpaper'], bevel=0.0)
K.slab((LX - 0.3, FL, LZ0), (LX, LCE, LZ1), MAT['wallpaper'], bevel=0.0)
K.slab((-LX, FL, LZ1 - 0.3), (-HW - 0.25, LCE, LZ1), MAT['wallpaper'], bevel=0.0)
K.slab((HW + 0.25, FL, LZ1 - 0.3), (LX, LCE, LZ1), MAT['wallpaper'], bevel=0.0)
K.slab((-HW - 0.25, CE, LZ1 - 0.3), (HW + 0.25, LCE, LZ1), MAT['wallpaper'], bevel=0.0)
K.slab((-LX, LCE, LZ0), (LX, LCE + 0.3, LZ1), MAT['white'], bevel=0.0)
for x in (-8, -4, 0, 4, 8):
    K.slab((x - 0.25, LCE - 0.4, LZ0), (x + 0.25, LCE, LZ1), MAT['floor'], bevel=0.04, col=None)
K.slab((-5.5, FL, -254.0), (5.5, FL + 0.03, -242.0), MAT['rug'], bevel=0.0, col=None)
# the sofa (velvet, plump cushions), a knitted blanket, two mugs on the coffee table
SZ_ = -246.5
K.slab((-4.4, FL, SZ_ - 0.6), (4.4, FL + 1.0, SZ_ + 1.2), MAT['velvet'], bevel=0.3)
K.slab((-4.4, FL + 1.0, SZ_ + 0.6), (4.4, FL + 2.3, SZ_ + 1.4), MAT['velvet'], bevel=0.35)
for x in (-4.6, 4.6):
    K.slab((x - 0.45, FL, SZ_ - 0.6), (x + 0.45, FL + 1.6, SZ_ + 1.4), MAT['velvet'], bevel=0.35)
for x in (-2.2, 2.2):
    K.box((4.1, 0.45, 1.6), (x, FL + 1.2, SZ_ + 0.2), MAT['velvet'], bevel=0.2, segments=2, col=None)
    K.box((1.3, 1.0, 0.4), (x * 1.5, FL + 1.8, SZ_ + 0.9), MAT['purple'] if x < 0 else MAT['pink'], bevel=0.18, segments=2, col=None)
K.box((2.4, 0.15, 2.0), (3.0, FL + 1.5, SZ_ + 0.4), MAT['rug'], bevel=0.05, segments=1, col=None, yaw=0.3)
K.slab((-2.0, FL, -251.6), (2.0, FL + 0.9, -249.6), MAT['woodraw'], bevel=0.08)
for (x, m) in ((-0.6, MAT['mug']), (0.5, MAT['white'])):
    lathe2([(0.0, 0.0), (0.22, 0.0), (0.25, 0.45), (0.0, 0.45)], (x, FL + 0.9, -250.6), m, seg=12)
K.box((0.8, 0.12, 1.0), (-1.2, FL + 0.96, -250.2), MAT['paper'], bevel=0.02, segments=1, col=None, yaw=0.4)
# the fireplace (left wall), bookshelves (right wall), the big window with the night sky
K.slab((-LX + 0.3, FL, -252.0), (-LX + 1.6, FL + 4.2, -245.0), MAT['stone'], bevel=0.1)
K.slab((-LX + 1.5, FL, -250.2), (-LX + 1.65, FL + 2.0, -246.8), MAT['black'], bevel=0.0, col=None)
for i in range(5):
    K.sphere(0.25 + 0.05 * (i % 2), (-LX + 1.2, FL + 0.4 + 0.1 * i, -249.8 + i * 0.6), MAT['glow'], seg=8, scale=(0.7, 1.4, 0.7))
K.slab((-LX + 0.3, FL + 4.2, -252.4), (-LX + 1.9, FL + 4.5, -244.6), MAT['woodraw'], bevel=0.05)
for i, m in enumerate((MAT['brass'], MAT['glass'], MAT['brass'])):
    lathe2([(0.15, 0.0), (0.12, 0.6), (0.0, 0.62)], (-LX + 1.1, FL + 4.5, -251.5 + i * 3.2), m, seg=8)
for j in range(4):
    K.slab((LX - 1.6, FL + 0.6 + j * 1.2, -258.0), (LX - 0.3, FL + 0.7 + j * 1.2, -240.0), MAT['woodraw'], bevel=0.03)
    r_ = random.Random(j)
    z = -257.6
    while z < -240.4:
        w = r_.uniform(0.15, 0.3)
        h = r_.uniform(0.7, 1.0)
        K.box((1.0, h, w), (LX - 0.95, FL + 0.7 + j * 1.2 + h / 2, z + w / 2), [MAT['red'], MAT['purple'], MAT['black'], MAT['leaf'], MAT['mint']][r_.randint(0, 4)], bevel=0.02, segments=1, col=None)
        z += w + 0.02
K.slab((-10.0, FL + 1.2, LZ0 + 0.25), (-5.0, FL + 4.6, LZ0 + 0.35), MAT['black'], bevel=0.0, col=None)
K.slab((-9.8, FL + 1.4, LZ0 + 0.3), (-5.2, FL + 4.4, LZ0 + 0.4), MAT['glass'], bevel=0.0, col=None)
K.cyl(0.5, 0.05, (-6.2, FL + 3.8, LZ0 + 0.42), MAT['glow'], seg=16, axis='z', col=None)
# the screen on the back wall and the vintage projector on a sideboard behind the sofa
K.slab((-4.0, FL + 1.6, LZ0 + 0.35), (4.0, FL + 4.6, LZ0 + 0.45), MAT['screen'], bevel=0.0, col=None)
K.cyl(0.12, 8.4, (0, FL + 4.75, LZ0 + 0.5), MAT['black'], seg=8, axis='x', col=None)
K.slab((-2.0, FL, -243.6), (2.0, FL + 1.4, -242.2), MAT['woodraw'], bevel=0.08)
PJ = (0.0, FL + 1.4, -242.9)
pj = [K.box((1.0, 0.8, 1.3), (PJ[0], PJ[1] + 0.4, PJ[2]), MAT['black'], bevel=0.12, segments=2, col=None),
      K.cyl(0.22, 0.6, (PJ[0], PJ[1] + 0.45, PJ[2] - 0.9), MAT['brass'], seg=12, axis='z', col=None)]
for dz in (-0.35, 0.45):
    pj.append(tube([(PJ[0], PJ[1] + 0.8, PJ[2] + dz * 0.5), (PJ[0], PJ[1] + 1.5, PJ[2] + dz)], 0.04, MAT['brass'], seg=4))
pj.append(lathe2([(0.0, 0.0), (0.7, 0.0), (0.7, 0.08), (0.0, 0.08)], (0, 0, 0), MAT['chrome'], seg=20))
tf(pj[-1], (PJ[0] - 0.04, PJ[1] + 1.5, PJ[2] - 0.35), roll=PI / 2)
K.join(pj)
K.col_box((-2.0, FL, -243.6), (2.0, FL + 2.3, -242.2))
lastreel = K.join([lathe2([(0.0, 0.0), (0.7, 0.0), (0.7, 0.08), (0.0, 0.08)], (0, 0, 0), MAT['chrome'], seg=20)] +
                  [K.cyl(0.5, 0.06, (0, 0.04, 0), MAT['black'], seg=16, col=None)], dyn='lastreel')
tf(lastreel, roll=PI / 2)
lastreel.location = K.B((PJ[0] - 0.04, PJ[1] + 1.5, PJ[2] + 0.45))
beam = lathe2([(0.15, 0.0), (3.2, 17.5), (0.0, 17.5)], (0, 0, 0), MAT['beam'], seg=16, cap=False, dyn='beam', shadow=False)
tf(beam, pitch=-PI / 2 + 0.05)
beam.location = K.B((PJ[0], PJ[1] + 0.45, PJ[2] - 1.2))
K.marker('projector', (PJ[0], FL, PJ[2] + 1.4))
# Klopsi's villa (a hamster mansion) and Nanami's terrarium; plants; a floor lamp; framed photos
K.slab((7.0, FL, -240.5), (10.5, FL + 1.0, -237.0), MAT['woodraw'], bevel=0.06)
K.slab((7.4, FL + 1.0, -240.0), (9.4, FL + 2.4, -238.0), MAT['mint'], bevel=0.1)
for s_ in (-1, 1):
    rf = K.box((2.4, 0.1, 1.3), (0, 0, 0), MAT['red'], bevel=0.02, segments=1, col=None)
    tf(rf, (8.4, FL + 2.7, -239.0 + s_ * 0.5), pitch=-s_ * 0.6)
K.torus(0.55, 0.05, (9.9, FL + 1.65, -238.7), MAT['chrome'], seg=16, seg2=4, axis='x')
text('KLOPSI MANOR', (8.4, FL + 1.8, -237.95), 0.16, MAT['black'], depth=0.01)
K.slab((-10.5, FL, -240.5), (-7.0, FL + 1.0, -237.0), MAT['woodraw'], bevel=0.06)
K.slab((-10.3, FL + 1.0, -240.3), (-7.2, FL + 2.6, -237.4), MAT['glass'], bevel=0.04)
tube([(-10.0, FL + 1.2, -239.6), (-8.8, FL + 2.0, -238.8), (-7.6, FL + 1.4, -238.2)], 0.08, MAT['woodraw'], seg=4)
lathe2([(0.0, 0.0), (0.35, 0.1), (0.0, 0.2)], (-8.8, FL + 2.7, -238.8), MAT['glow'], seg=10)
for (x, z) in ((10.5, -244.0), (-10.4, -256.0), (10.0, -259.5)):
    lathe2([(0.0, 0.0), (0.5, 0.0), (0.6, 0.9), (0.0, 0.9)], (x, FL, z), MAT['orange'], seg=12)
    lathe2([(0.0, 0.0), (0.9, 0.5), (0.7, 1.6), (0.0, 2.3)], (x, FL + 0.9, z), MAT['leaf'], seg=10, fn=noise_fn(int(x), 1.5))
K.cyl(0.07, 3.6, (-6.5, FL, -244.0), MAT['brass'], seg=6, col=None)
lathe2([(0.7, 0.0), (0.35, 0.8), (0.0, 0.82)], (-6.5, FL + 3.3, -244.0), MAT['velvet'], seg=14)
lathe2([(0.0, 0.0), (0.25, 0.0), (0.0, 0.3)], (-6.5, FL + 3.2, -244.0), MAT['glow'], seg=8)
for i, x in enumerate((-9.0, -6.0, 6.0, 9.0)):
    K.slab((x - 0.8, FL + 2.0, LZ1 - 0.35), (x + 0.8, FL + 3.2, LZ1 - 0.3), MAT['brass'], bevel=0.02, col=None)
    K.slab((x - 0.65, FL + 2.12, LZ1 - 0.38), (x + 0.65, FL + 3.08, LZ1 - 0.34), [MAT['purple'], MAT['pink'], MAT['leaf'], MAT['red']][i], bevel=0.0, col=None)
checkpoint('living', (0.0, FL, -238.5), (2.2, 0, 0))


# ================================================================ FINISH
print('finish…')
for o in list(TEMPL.values()):
    bpy.data.objects.remove(o, do_unlink=True)
SHOTS = {
    'plan': ((30, 26, 40), (0, 0, 0)),
    'scaffold': ((34, 20, -30), (0, 8, -60)),
    'crane': ((50, 34, -70), (0, 10, -110)),
    'office': ((22, 6, -100), (12, 3, -112)),
    'yard': ((34, 22, -126), (-6, 2, -156)),
    'house': ((26, 16, -150), (0, 10, -175)),
    'hall': ((0, FL + 2.0, -175.0), (0, FL + 1.4, -200)),
    'room': ((-3.0, FL + 2.6, -186.0), (-7, FL + 0.8, -180)),
    'living': ((7.5, FL + 3.6, -239.0), (-2, FL + 1.2, -252)),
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
        print('top', stats[:20])
        sys.exit(0)
    K.finish('blueprint', ao=not FAST, ao_edge=3.0)
if RENDER:
    want = [a.split('=')[1] for a in sys.argv if a.startswith('--shots=')]
    names = want[0].split(',') if want else list(SHOTS)
    res = (640, 360) if FAST else (960, 540)
    for nm in names:
        K.render('blueprint', [SHOTS[nm]], res=res, samples=16 if FAST else 32, sun=(60, 140), sky=(0.75, 0.6, 0.85), strength=3.2, world=0.9, suffix='_' + nm)

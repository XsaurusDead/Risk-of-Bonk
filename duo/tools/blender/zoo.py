"""Chapter 'zoo' — "Wild at Heart" (a day at the Kölner Zoo). Miniature heroes in a giant zoo (×10).

Run:  /tmp/claude-0/s/311929795216/scratchpad/bl/bin/python duo/tools/blender/zoo.py
Env:  AREAS=A,B   build only some areas (fast iteration)    FAST=1  skip AO + export, only render
      SHOTS=0,3   render only these preview shots              NORENDER=1  export only

Layout (game coords, the path runs towards -z):
  A  entrance plaza + ticket booth + turnstiles      z  36 … -24
  B  elephant yard (hay-bale Sokoban, scale plates)   z -24 … -96
  C  hippo house (pool, hippos, timed drawbridge)     z -96 … -178
  D  aquarium & terrarium hall (escape room 1)        z -178 … -248
  E  rainforest house (leaves, mist, monkeys, vines)  z -248 … -342
  F  penguin & sea-lion rocks + keeper's shed (ER 2)  z -342 … -422
  G  elephant house (climax)                          z -422 … -492
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
import bpy
import bmesh
from mathutils import Vector, noise

ONLY = set(os.environ.get('AREAS', '').split(',')) - {''}
FAST = bool(os.environ.get('FAST'))


def want(a):
    return not ONLY or a in ONLY


TAU = math.tau


# ---------------------------------------------------------------- phone budget: lighter defaults
# (wraps kit functions in this process only: fewer bevel segments, rounder-but-cheaper curves)
_kbox, _kcyl, _ksph, _klathe, _ktor = K.box, K.cyl, K.sphere, K.lathe, K.torus


def _box(size, pos, m=None, bevel=0.03, yaw=0.0, col='box', dyn=None, name=None, segments=2, shadow=True):
    return _kbox(size, pos, m, bevel=bevel, yaw=yaw, col=col, dyn=dyn, name=name, segments=min(segments, 2), shadow=shadow)


def _cyl(r, h, base, m=None, seg=32, **kw):
    if r < 0.6 and 'bevel' not in kw:
        kw['bevel'] = 0
    return _kcyl(r, h, base, m, seg=max(6, min(seg, 18) if seg > 10 else seg), **kw)


def _sph(r, pos, m=None, seg=24, **kw):
    return _ksph(r, pos, m, seg=max(6, min(seg, 12)), **kw)


def _lathe(profile, base, m=None, seg=32, **kw):
    return _klathe(profile, base, m, seg=max(3, min(seg, 18)) if seg > 6 else seg, **kw)


def _tor(R, r, pos, m=None, seg=32, seg2=12, **kw):
    return _ktor(R, r, pos, m, seg=max(8, min(seg, 16)), seg2=min(seg2, 6), **kw)


def _tube(points, r, m=None, seg=10, col=None, dyn=None, name=None, closed=False):
    cu = bpy.data.curves.new(name or K._name('tube'), 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    cu.bevel_resolution = 0 if seg <= 6 else 1
    cu.resolution_u = 3 if len(points) > 2 else 1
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


def _text(s, pos, size, m=None, yaw=0.0, depth=0.05, align='CENTER', col=None, dyn=None, name=None, upright=True):
    cu = bpy.data.curves.new(name or K._name('txt'), 'FONT')
    cu.body = s
    cu.size = size
    cu.extrude = depth / 2
    cu.align_x = align
    cu.align_y = 'CENTER'
    cu.resolution_u = 2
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
    return K._finish_obj(o, m, col, dyn)


K.box, K.cyl, K.sphere, K.lathe, K.torus, K.tube, K.text = _box, _cyl, _sph, _lathe, _tor, _tube, _text
R = random.Random(7)


# ====================================================================== generic helpers
def rot(p, yaw, o=(0, 0, 0)):
    """Rotate a game-coord point around the vertical axis (yaw, radians; 0 = no turn) and offset."""
    c, s = math.cos(yaw), math.sin(yaw)
    x, y, z = p
    return (o[0] + x * c + z * s, o[1] + y, o[2] - x * s + z * c)


def apply_all(o):
    for x in bpy.context.selected_objects:
        x.select_set(False)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o


def place(objs, pos=(0, 0, 0), yaw=0.0, scale=1.0, name=None, dyn=None, static=True):
    """Join pieces modelled around the origin and move/turn the result to pos (game coords)."""
    objs = [o for o in objs if o]
    for o in objs:
        if o in K._statics:
            K._statics.remove(o)
    for x in bpy.context.selected_objects:
        x.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    bpy.context.scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    o.scale = (scale, scale, scale)
    o.rotation_euler = (0, 0, yaw)
    if dyn:
        # dynamic pieces keep their pivot at `pos` (levers, doors, bridges turn around it)
        K._apply(o)
        o.location = K.B(pos)
    else:
        o.location = K.B(pos)
        apply_all(o)
    if name:
        o.name = name
    if dyn:
        o.name = dyn
        o['dyn'] = 1
    elif static:
        K._statics.append(o)
    return o


def blob(parts, m, voxel=0.2, smooth=6, ratio=None, dyn=None, name=None):
    """Organic shape: ellipsoids ('s', pos, (rx, ry, rz), (pitch, yaw, roll)?) and tubes ('t', pts, r)
    voxel-remeshed into one smooth surface (animals, rocks, statues, hay)."""
    objs = []
    for p in parts:
        if p[0] == 's':
            bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=1, location=K.B(p[1]))
            o = bpy.context.object
            o.scale = K.Bsize(p[2])
            if len(p) > 3:
                o.rotation_mode = 'YXZ'
                o.rotation_euler = (p[3][0], -p[3][2], p[3][1])
        elif p[0] == 't':
            o = K.tube(p[1], p[2], None, seg=10)
            K._statics.remove(o)
        elif p[0] == 'b':
            bpy.ops.mesh.primitive_cube_add(size=1, location=K.B(p[1]))
            o = bpy.context.object
            o.scale = K.Bsize(p[2])
        objs.append(o)
    for x in bpy.context.selected_objects:
        x.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if len(objs) > 1:
        bpy.ops.object.join()
    o = bpy.context.object
    md = o.modifiers.new('rm', 'REMESH')
    md.mode = 'VOXEL'
    md.voxel_size = voxel
    md2 = o.modifiers.new('sm', 'SMOOTH')
    md2.iterations = smooth
    md2.factor = 0.6
    ratio = (ratio or 0.5) * 0.3
    md3 = o.modifiers.new('dc', 'DECIMATE')
    md3.ratio = ratio
    K._apply(o)
    o.name = name or K._name('blob')
    return K._finish_obj(o, m, None, dyn, smooth=True)


def rock(pos, size, m, seed=0, col='box', flat=None, sub=2, amp=0.22, yaw=0.0):
    """Natural rock: a noisy icosphere. flat = fraction of the height cut flat on top (walkable)."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1, location=(0, 0, 0))
    o = bpy.context.object
    o.name = K._name('rock')
    off = Vector((seed * 3.1, seed * 1.7, seed * 2.3))
    for v in o.data.vertices:
        d = v.co.normalized()
        n = noise.noise(v.co * 1.3 + off) * amp + noise.noise(v.co * 3.1 + off) * amp * 0.4
        v.co = d * (1 + n)
    if flat:
        top = 1 - flat
        for v in o.data.vertices:
            if v.co.z > top:
                v.co.z = top + (v.co.z - top) * 0.06
    o.scale = K.Bsize(size)
    o.rotation_euler = (0, 0, yaw)
    o.location = K.B(pos)
    K._apply(o)
    o = K._finish_obj(o, m, None, None, smooth=True)
    if col:
        K.add_col_for(o)
    return o


def leaf(base, length, width, yaw, pitch, droop, m, segs=7, fold=0.15, curl=0.0):
    """A curved leaf (banana / tropical / tulip): a strip with a midrib, drooping towards the tip."""
    fx, fz = math.sin(yaw), math.cos(yaw)
    rx, rz = math.cos(yaw), -math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    verts, faces = [], []
    for i in range(segs + 1):
        t = i / segs
        w = width * (math.sin(math.pi * min(1, t * 1.05)) ** 0.7) * (1 - 0.15 * t)
        d = length * t
        cx = base[0] + fx * d * cp
        cz = base[2] + fz * d * cp
        cy = base[1] + d * sp - droop * length * t * t
        sw = w * (1 - curl * t)
        verts += [(cx - rx * sw, cy - fold * w, cz - rz * sw), (cx, cy, cz), (cx + rx * sw, cy - fold * w, cz + rz * sw)]
        if i:
            a = (i - 1) * 3
            faces += [(a, a + 3, a + 4, a + 1), (a + 1, a + 4, a + 5, a + 2)]
    return K.poly_mesh(verts, faces, m, smooth=True)


def plant(base, n, length, width, m, seed=0, pitch=(0.5, 1.1), droop=0.6, yaw0=0.0):
    r = random.Random(seed)
    out = []
    for i in range(n):
        y = yaw0 + TAU * i / n + r.uniform(-0.3, 0.3)
        out.append(leaf(base, length * r.uniform(0.8, 1.15), width * r.uniform(0.85, 1.1), y, r.uniform(*pitch), droop * r.uniform(0.8, 1.2), m))
    return out


def ring_of(make, n, r, center, phase=0.0):
    for i in range(n):
        a = phase + TAU * i / n
        make((center[0] + math.cos(a) * r, center[1], center[2] + math.sin(a) * r), a, i)


def lamp_post(base, h, m_iron, m_glow, m_glass, arms=1):
    x, y, z = base
    K.lathe([(1.1, 0), (1.1, 0.6), (0.8, 0.8), (0.75, 2.6), (0.5, 3.0), (0.42, 3.4), (0.32, h * 0.55), (0.42, h * 0.56), (0.42, h * 0.6), (0.26, h * 0.62), (0.22, h - 2), (0.5, h - 1.6), (0.5, h - 1.3), (0, h - 1.2)], (x, y, z), m_iron, seg=16)
    K.torus(0.55, 0.12, (x, y + h * 0.58, z), m_iron, seg=16, seg2=6)
    # lantern
    top = y + h - 1.2
    K.lathe([(0.0, 0), (0.9, 0.2), (1.5, 1.2), (1.6, 3.3), (0.0, 3.3)], (x, top, z), m_glass, seg=6, col=None)
    K.lathe([(0.0, 0), (0.6, 0.5), (0.5, 2.6), (0.0, 3.0)], (x, top + 0.3, z), m_glow, seg=6, col=None)
    K.lathe([(1.9, 0), (1.9, 0.25), (1.2, 0.9), (0.3, 1.6), (0.2, 2.3), (0.0, 2.5)], (x, top + 3.3, z), m_iron, seg=6, col=None)


def bench(pos, yaw, m_wood, m_iron, scale=1.0):
    """Park bench, ×10 scale (seat at 4.6 m). Faces +z when yaw = 0."""
    p = []
    L = 18 * scale
    for sx in (-L / 2 + 1.5, L / 2 - 1.5):
        # cast-iron side frame: an outline with a curly armrest
        side = [(-2.6, 0), (-2.0, 0), (-1.6, 4.0), (1.8, 4.2), (2.3, 0), (2.9, 0), (2.4, 4.6), (2.6, 6.4), (2.0, 6.6), (1.7, 5.0), (-1.4, 4.8), (-2.6, 9.6), (-3.2, 9.4)]
        verts = [(sx - 0.25, yy, zz) for (zz, yy) in side] + [(sx + 0.25, yy, zz) for (zz, yy) in side]
        n = len(side)
        faces = [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
        p.append(K.poly_mesh(verts, faces, m_iron))
    for i in range(5):
        p.append(K.box((L, 0.35, 0.85), (0, 4.45, -1.9 + i * 0.98), m_wood, bevel=0.12, col=None))
    for i in range(3):
        a = 0.36
        o = K.box((L, 0.8, 0.32), (0, 6.0 + i * 1.15, -2.0 - i * 0.42), m_wood, bevel=0.12, col=None)
        o.rotation_euler = (a, 0, 0)
        p.append(o)
    o = place(p, pos, yaw)
    # colliders: seat + backrest
    c, s = abs(math.cos(yaw)), abs(math.sin(yaw))
    hx, hz = (L / 2) * c + 2.6 * s, (L / 2) * s + 2.6 * c
    K.col_box((pos[0] - hx, pos[1], pos[2] - hz), (pos[0] + hx, pos[1] + 4.6, pos[2] + hz))
    return o


def bin_(base, m_body, m_rim, m_lid, scale=1.0):
    x, y, z = base
    s = scale
    K.lathe([(2.2 * s, 0), (2.6 * s, 0.4 * s), (2.9 * s, 7.6 * s), (3.1 * s, 7.8 * s), (3.1 * s, 8.2 * s), (0, 8.2 * s)], base, m_body, seg=24)
    for hh in (1.2, 4.0, 6.8):
        K.torus(2.55 * s + hh * 0.045 * s, 0.14 * s, (x, y + hh * s, z), m_rim, seg=24, seg2=6)
    K.lathe([(3.2 * s, 0), (3.2 * s, 0.3 * s), (2.6 * s, 1.0 * s), (1.0 * s, 1.6 * s), (0.6 * s, 2.3 * s), (0, 2.4 * s)], (x, y + 8.2 * s, z), m_lid, seg=24, col=None)


def flower(base, h, m_stem, m_petal, m_leaf, seed=0, kind='tulip'):
    r = random.Random(seed)
    x, y, z = base
    bend = (r.uniform(-1, 1) * h * 0.06, r.uniform(-1, 1) * h * 0.06)
    top = (x + bend[0], y + h, z + bend[1])
    K.tube([(x, y, z), (x + bend[0] * 0.4, y + h * 0.5, z + bend[1] * 0.4), top], 0.18 * h / 6, m_stem, seg=6)
    if kind == 'tulip':
        K.lathe([(0.0, 0), (0.7, 0.2), (1.1, 0.9), (1.15, 1.6), (0.95, 2.2), (0.0, 2.0)], (top[0], top[1] - 0.2, top[2]), m_petal, seg=6, col=None)
    else:  # daisy-ish
        for i in range(8):
            leaf((top[0], top[1], top[2]), 1.3, 0.35, TAU * i / 8, 0.2, 0.2, m_petal, segs=3)
        K.sphere(0.45, (top[0], top[1] + 0.1, top[2]), m_stem, seg=10, scale=(1, 0.5, 1))
    for i in range(2):
        leaf((x, y + 0.2, z), h * 0.55, h * 0.09, r.uniform(0, TAU), 1.0, 0.7, m_leaf, segs=4)


def tree(base, h, r, m_bark, m_leaf, seed=0, crowns=5, spread=1.0):
    """A big (×10) park tree: flared trunk, a few boughs, clumpy leaf crowns."""
    rr = random.Random(seed)
    x, y, z = base
    K.lathe([(r * 1.9, 0), (r * 1.3, r * 0.6), (r * 1.05, r * 1.6), (r, h * 0.4), (r * 0.85, h * 0.62), (r * 0.6, h * 0.75)], base, m_bark, seg=12)
    for i in range(4):
        a = rr.uniform(0, TAU)
        K.tube([(x + math.cos(a) * r * 0.5, y + 0.2, z + math.sin(a) * r * 0.5), (x + math.cos(a) * r * 2.3, y - 0.1, z + math.sin(a) * r * 2.3)], r * 0.32, m_bark, seg=8)
    parts = []
    for i in range(crowns):
        a = TAU * i / crowns + rr.uniform(-0.3, 0.3)
        d = rr.uniform(0.35, 0.8) * h * 0.22 * spread
        cy = y + h * rr.uniform(0.72, 0.95)
        K.tube([(x, y + h * 0.6, z), (x + math.cos(a) * d * 0.7, cy - h * 0.08, z + math.sin(a) * d * 0.7)], r * 0.35, m_bark, seg=8)
        parts.append(('s', (x + math.cos(a) * d, cy, z + math.sin(a) * d), (h * 0.17 * spread, h * 0.12, h * 0.17 * spread)))
    parts.append(('s', (x, y + h, z), (h * 0.2 * spread, h * 0.13, h * 0.2 * spread)))
    return blob(parts, m_leaf, voxel=h * 0.03, smooth=2, ratio=0.25)


def hedge(mn, mx, m):
    o = K.slab(mn, mx, m, bevel=1.2, segments=2)
    return o


def sign_board(pos, w, h, text, yaw, m_board, m_text, m_post=None, post_h=0, size=None, depth=0.3):
    x, y, z = pos
    p = [K.box((w, h, depth), (0, 0, 0), m_board, bevel=min(0.3, h * 0.1), col=None)]
    lines = text.split('\n')
    sz = size or h * 0.55 / len(lines)
    for i, ln in enumerate(lines):
        p.append(K.text(ln, (0, (len(lines) - 1) * sz * 0.65 - i * sz * 1.3, depth / 2 + 0.02), sz, m_text, depth=0.08))
    o = place(p, (x, y, z), yaw)
    if m_post and post_h:
        for sx in (-w * 0.35, w * 0.35):
            px, _, pz = rot((sx, 0, -depth), yaw, (x, 0, z))
            K.cyl(0.25, post_h + h / 2, (px, y - h / 2 - post_h, pz), m_post, seg=10)
    return o


# ---------------------------------------------------------------- split pipeline (big maps)
PARTS = os.path.join(os.environ.get('PARTS_DIR', '/tmp/claude-0/s/311929795216/scratchpad/zoo-park-concert/parts'))


def save_part(name, area):
    """Build one area in a fresh scene, merge its statics and save it as a part .blend."""
    os.makedirs(PARTS, exist_ok=True)
    K.merge_statics(40.0)
    path = os.path.join(PARTS, f'{name}_{area}.blend')
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=False)
    print('part saved', path)


def assemble(name, areas, ao_samples=4, ao_edge=7.0):
    """Append all parts, bake AO into vertex colours, export the map."""
    K.reset()
    for a in areas:
        path = os.path.join(PARTS, f'{name}_{a}.blend')
        with bpy.data.libraries.load(path, link=False) as (src, dst):
            dst.objects = [n for n in src.objects if not n.startswith(('_cam', '_sun'))]
        for o in dst.objects:
            if o is None:
                continue
            bpy.context.collection.objects.link(o)
            if o.type == 'MESH' and not o.get('col') and not o.get('dyn') and not o.get('marker'):
                if len(o.data.polygons) == 0:
                    bpy.data.objects.remove(o)
                    continue
                K._statics.append(o)
    print('assembled', len(K._statics), 'static chunks')
    K.bake_ao(samples=ao_samples, distance=4.0, max_edge=ao_edge)
    K.finish(name, ao=False, merge=False)


# ====================================================================== materials
def materials():
    M = {}
    M['pave'] = K.mat('pave', 0xb9ab97, tex='cobble', tile=9, rough=0.8)
    M['flag'] = K.mat('flag', 0xd9ccb3, tex='tiles_large', tile=14, rough=0.7)
    M['brick'] = K.mat('brick', 0xa95d42, tex='brick', tile=7, rough=0.85)
    M['sandst'] = K.mat('sandst', 0xd8c6a0, tex='stone', tile=9, rough=0.8)
    M['iron'] = K.mat('iron', 0x46524d, tex='metal', tile=3, rough=0.4, metal=0.55)
    M['green'] = K.mat('green_paint', 0x2e6b4f, tex='metal', tile=4, rough=0.45, metal=0.3)
    M['gold'] = K.mat('gold', 0xd9a83a, rough=0.3, metal=1.0)
    M['plaster'] = K.mat('plaster', 0xeadfc6, tex='plaster', tile=6, rough=0.9)
    M['timber'] = K.mat('timber', 0x5a3a26, tex='wood_grain', tile=4, rough=0.7)
    M['wood'] = K.mat('wood', 0x9a6a42, tex='wood_planks', tile=6, rough=0.7)
    M['copper'] = K.mat('copper', 0x5f9c86, tex='roof', tile=6, rough=0.6, metal=0.2)
    M['glass'] = K.mat('glass', 0xbfe0ea, rough=0.05, alpha=0.28)
    M['glow'] = K.mat('glow_warm', 0xffd59a, emit=0xffc977, emit_strength=4.0)
    M['white'] = K.mat('white_plastic', 0xf1efe8, tex='plastic', tile=2, rough=0.35)
    M['red'] = K.mat('red_paint', 0xc23a36, tex='plastic', tile=2, rough=0.35, clearcoat=0.4)
    M['yellow'] = K.mat('yellow_paint', 0xf2c230, tex='plastic', tile=2, rough=0.4)
    M['black'] = K.mat('black', 0x1b1a1e, rough=0.3)
    M['eye'] = K.mat('eye', 0x0d0b10, rough=0.05, clearcoat=1.0)
    M['eyew'] = K.mat('eye_white', 0xfdfbf4, rough=0.2)
    M['leaf'] = K.mat('leaf', 0x4f8a3a, tex='leaves', tile=8, rough=0.7)
    M['leaf2'] = K.mat('leaf_bright', 0x6aa84a, tex='lettuce', tile=5, rough=0.6)
    M['bark'] = K.mat('bark', 0x6a5444, tex='bark', tile=6, rough=0.9)
    M['hedge'] = K.mat('hedge', 0x3f7434, tex='leaves', tile=5, rough=0.85)
    M['grass'] = K.mat('grass', 0x6c9a45, tex='grass', tile=10, rough=0.9)
    M['soil'] = K.mat('soil', 0x5a4130, tex='dirt', tile=6, rough=0.95)
    M['sand'] = K.mat('sand', 0xd4b47c, tex='sand', tile=10, rough=0.95)
    M['rock'] = K.mat('rock', 0x9a8f84, tex='stone', tile=10, rough=0.9)
    M['paper'] = K.mat('paper', 0xf4efe2, tex='paper', tile=4, rough=0.8)
    M['card'] = K.mat('cardboard', 0xb88d5c, tex='cardboard', tile=4, rough=0.85)
    M['water'] = K.mat('water', 0x2f7f86, tex='water', tile=12, rough=0.05, alpha=0.82)
    M['petal_r'] = K.mat('petal_red', 0xd8344a, rough=0.5)
    M['petal_y'] = K.mat('petal_yellow', 0xf5cf3a, rough=0.5)
    M['feather'] = K.mat('feather', 0xf4f1ea, tex='fabric', tile=1.5, rough=0.8)
    M['beak'] = K.mat('beak', 0xf08a24, rough=0.4)
    M['hay'] = K.mat('hay', 0xe3c46a, tex='zoo_hay', tile=2.5, rough=0.9)
    M['twine'] = K.mat('twine', 0x8a5a2a, rough=0.8)
    M['skin'] = K.mat('elephant_skin', 0x8d8782, tex='leather', tile=1.6, rough=0.85)
    M['tusk'] = K.mat('tusk', 0xf0e8d4, rough=0.4)
    M['hippo'] = K.mat('hippo_skin', 0x8a7478, tex='leather', tile=1.2, rough=0.55, clearcoat=0.3)
    M['hippo_pink'] = K.mat('hippo_pink', 0xd89a98, rough=0.5)
    M['palm'] = K.mat('palm_trunk', 0x8a7052, tex='bark', tile=2, rough=0.9)
    M['tile_w'] = K.mat('tile_white', 0xe6efe9, tex='tiles', tile=3, rough=0.25)
    M['tile_pool'] = K.mat('tile_pool', 0x1e6470, tex='tiles', tile=3, rough=0.3)
    M['concrete'] = K.mat('concrete', 0xb5b0a6, tex='concrete', tile=8, rough=0.85)
    M['rock_wet'] = K.mat('rock_wet', 0x6f6a64, tex='stone', tile=6, rough=0.35, clearcoat=0.3)
    M['glass_roof'] = K.mat('glass_roof', 0xd8f0f0, rough=0.05, alpha=0.12)
    M['terracotta'] = K.mat('terracotta', 0xb8603e, tex='plaster', tile=3, rough=0.8)
    M['floor_dark'] = K.mat('floor_dark', 0x23324a, tex='tiles_large', tile=8, rough=0.3)
    M['wall_navy'] = K.mat('wall_navy', 0x1e2b45, tex='concrete', tile=8, rough=0.8)
    M['concrete_dark'] = K.mat('concrete_dark', 0x2a2e36, tex='concrete', tile=8, rough=0.9)
    M['navy'] = K.mat('navy', 0x1d2d4f, rough=0.5)
    M['tank_glow'] = K.mat('tank_glow', 0x2a7fd0, emit=0x1f6fc8, emit_strength=1.6)
    M['tank_glow2'] = K.mat('tank_glow2', 0x45c8e8, emit=0x2fb0e0, emit_strength=2.0)
    M['terra_glow'] = K.mat('terra_glow', 0xe0a050, emit=0xd88a3a, emit_strength=1.2)
    M['tank_side'] = K.mat('tank_side', 0x1b4a6a, rough=0.6)
    M['tank_frame'] = K.mat('tank_frame', 0x2b3036, tex='metal', tile=2, metal=0.6, rough=0.4)
    M['clown'] = K.mat('clownfish', 0xf2702a, rough=0.35, clearcoat=0.5)
    M['seahorse'] = K.mat('seahorse', 0xf0b83a, rough=0.5)
    M['piranha'] = K.mat('piranha', 0x8f98a4, rough=0.3, metal=0.4)
    M['coral_p'] = K.mat('coral_pink', 0xf07a9a, rough=0.7)
    M['coral_o'] = K.mat('coral_orange', 0xf2a04a, rough=0.7)
    M['coral_v'] = K.mat('coral_violet', 0x9a6ad8, rough=0.6)
    M['bubble'] = K.mat('bubble', 0xd8f4ff, rough=0.05, alpha=0.4, emit=0x6fb8e8, emit_strength=0.4)
    M['jelly'] = K.mat('jelly', 0xf0a8e0, alpha=0.55, emit=0xe070d0, emit_strength=1.8)
    M['jelly_core'] = K.mat('jelly_core', 0xffc0f0, emit=0xff80e0, emit_strength=2.5)
    M['jelly_water'] = K.mat('jelly_water', 0x1a2a6a, emit=0x2a2a8a, emit_strength=0.8, alpha=0.6)
    M['gecko'] = K.mat('gecko_skin', 0xf2c45a, tex='zoo_gecko', tile=1.4, rough=0.6)
    M['succulent'] = K.mat('succulent', 0x7aa86a, rough=0.6)
    M['turtle_shell'] = K.mat('turtle_shell', 0x6a5a32, tex='leather', tile=1.0, rough=0.5, clearcoat=0.4)
    M['turtle_skin'] = K.mat('turtle_skin', 0x8a9a6a, tex='leather', tile=0.8, rough=0.6)
    M['brass'] = K.mat('brass', 0xc9a24a, rough=0.3, metal=0.9)
    M['velvet'] = K.mat('velvet', 0x8a1a2a, tex='fabric', tile=1, rough=0.9)
    M['scratch'] = K.mat('scratch', 0x8a7030, rough=0.8)
    M['hint_glow'] = K.mat('hint_glow', 0xd9c2ff, emit=0xb58cff, emit_strength=3.0)
    M['door_grey'] = K.mat('door_grey', 0x6a7480, tex='metal', tile=2, metal=0.4, rough=0.5)
    M['tin'] = K.mat('tin', 0x3a9ab8, rough=0.3, metal=0.6)
    M['glow_cool'] = K.mat('glow_cool', 0xd8f0ff, emit=0xcfe8ff, emit_strength=5.0)
    M['door_green'] = K.mat('door_green', 0x35614a, tex='wood_planks', tile=4, rough=0.6)
    M['fur'] = K.mat('fur', 0x7a5232, tex='carpet', tile=0.6, rough=0.9)
    M['face'] = K.mat('monkey_face', 0xe8c29a, rough=0.6)
    M['capy'] = K.mat('capybara', 0x9a6e48, tex='carpet', tile=0.8, rough=0.9)
    M['leaf_big'] = K.mat('leaf_big', 0x3f8a3a, tex='lettuce', tile=4, rough=0.55)
    M['moss'] = K.mat('moss', 0x5a7a3a, tex='stone', tile=6, rough=0.9)
    M['liana'] = K.mat('liana', 0x5a6a32, tex='bark', tile=2, rough=0.8)
    M['wicker'] = K.mat('wicker', 0xb08a52, tex='fabric', tile=0.6, rough=0.8)
    M['river'] = K.mat('river', 0x3a7a6a, tex='water', tile=10, rough=0.05, alpha=0.85)
    M['waterfall'] = K.mat('waterfall', 0xd8f0f8, tex='water', tile=3, emit=0x9ad0e8, emit_strength=0.8, alpha=0.75)
    M['foam'] = K.mat('foam', 0xf4fbff, tex='noise', tile=2, rough=0.6)
    M['orchid'] = K.mat('orchid', 0xe07ac8, rough=0.5)
    M['rafflesia'] = K.mat('rafflesia', 0xc8403a, tex='zoo_gecko', tile=1.2, rough=0.6)
    M['green_glass'] = K.mat('green_glass', 0x3f6a58, tex='metal', tile=4, rough=0.4, metal=0.3)
    M['chick'] = K.mat('chick_fluff', 0x8a8a90, tex='zoo_feather', tile=0.4, rough=0.95)
    M['peng_black'] = K.mat('penguin_black', 0x22252c, tex='zoo_feather', tile=0.5, rough=0.6)
    M['sealion'] = K.mat('sealion', 0x6a5444, rough=0.3, clearcoat=0.6)
    M['ice'] = K.mat('ice', 0xd8f0fa, tex='ice', tile=4, rough=0.15, clearcoat=0.8)
    M['ice_rock'] = K.mat('ice_rock', 0xc8d6de, tex='stone', tile=8, rough=0.7)
    M['snow'] = K.mat('snow', 0xf4f8fb, tex='snow', tile=6, rough=0.8)
    M['bay'] = K.mat('bay', 0x2a6a9a, tex='water', tile=14, rough=0.05, alpha=0.85)
    M['ice_sign'] = K.mat('ice_sign', 0xbfe6f5, rough=0.4)
    M['shed'] = K.mat('shed', 0x7a8f6a, tex='wood_planks', tile=5, rough=0.75)
    M['shed_door'] = K.mat('shed_door', 0x8a4a3a, tex='wood_planks', tile=4, rough=0.7)
    M['roof_red'] = K.mat('roof_red', 0x9a3a30, tex='roof', tile=5, rough=0.7)
    M['chalkboard'] = K.mat('chalkboard', 0x24302a, rough=0.9)
    M['chalk'] = K.mat('chalk', 0xf0f0e8, rough=0.9)
    M['chalk_faint'] = K.mat('chalk_faint', 0x58665e, rough=0.9)
    M['locker'] = K.mat('locker', 0x5a7a9a, tex='metal', tile=2, rough=0.4, metal=0.4)
    M['boot'] = K.mat('boot', 0x2f5a2f, rough=0.3)
    M['ivy'] = K.mat('ivy', 0x2f6a2f, rough=0.6)
    M['glass_warm'] = K.mat('glass_warm', 0xffe0a0, emit=0xffc070, emit_strength=1.5)
    M['reel'] = K.mat('reel', 0xc8c8d4, rough=0.25, metal=0.9, emit=0x3a2a60, emit_strength=0.6)
    M['reel_hub'] = K.mat('reel_hub', 0xffd060, emit=0xffb030, emit_strength=2.0)
    M['film'] = K.mat('film', 0x2a2030, rough=0.3)
    M['marker_blue'] = K.mat('marker_blue', 0x2a4ac0, rough=0.5)
    return M


# ====================================================================== AREA A: entrance plaza
def area_A(M):
    # ground
    K.slab((-38, -2, -26), (38, 0, 38), M['pave'], bevel=0.05)
    # light sandstone promenade through the middle
    K.slab((-7, -0.02, -22), (7, 0.06, 36), M['flag'], bevel=0.04, col=None)
    for sx in (-7.3, 7.3):
        K.slab((sx - 0.3, 0, -22), (sx + 0.3, 0.25, 36), M['sandst'], bevel=0.08, col=None)

    # ---------------- historic entrance gate (behind the spawn)
    for sx in (-14, 14):
        K.box((7.5, 2.5, 7.5), (sx, 1.25, 35), M['sandst'], bevel=0.25)
        K.box((6, 22, 6), (sx, 13.5, 35), M['brick'], bevel=0.12)
        for hy in (8, 16):
            K.box((6.5, 0.9, 6.5), (sx, hy, 35), M['sandst'], bevel=0.2, col=None)
        K.box((7.2, 1.4, 7.2), (sx, 25.2, 35), M['sandst'], bevel=0.3, col=None)
        K.box((6.4, 1.0, 6.4), (sx, 26.4, 35), M['sandst'], bevel=0.3, col=None)
        # stone elephant on each pillar
        s = 0.42
        P = [('s', (0, 10 * s, 0), (6 * s, 5 * s, 4.6 * s)), ('s', (0, 11.5 * s, 6 * s), (3.8 * s, 4 * s, 3.4 * s)),
             ('t', [(0, 10 * s, 8.5 * s), (0, 6.5 * s, 10.5 * s), (0, 3 * s, 10.8 * s), (0, 1.6 * s, 12 * s)], 1.0 * s)]
        for lx in (-1, 1):
            for lz in (-1, 1):
                P.append(('t', [(lx * 3 * s, 8 * s, lz * 3 * s), (lx * 3.1 * s, 1 * s, lz * 3.2 * s)], 1.8 * s))
            P.append(('s', (lx * 4 * s, 12 * s, 4.4 * s), (0.6 * s, 3.6 * s, 3.2 * s)))
        e = blob(P, M['sandst'], voxel=0.22, smooth=4, ratio=0.3)
        e.rotation_euler = (0, 0, math.radians(180 + (25 if sx < 0 else -25)))
        e.location = K.B((sx, 26.9, 35))
        apply_all(e)
    # the gate: wrought-iron bars, rails, curls, gilded spear tips
    for i in range(17):
        x = -10 + i * 1.25
        K.cyl(0.22, 21, (x, 0, 34.6), M['iron'], seg=8, col=None)
        K.cyl(0.42, 1.4, (x, 21, 34.6), M['gold'], seg=8, r2=0.0, col=None)
    for hy in (1.5, 9.5, 19.5):
        K.box((20.6, 0.6, 0.6), (0, hy, 34.6), M['iron'], bevel=0.1, col=None)
    for i in range(8):
        cx = -8.75 + i * 2.5
        K.torus(1.0, 0.14, (cx, 14.5, 34.6), M['iron'], seg=16, seg2=6, axis='z')
        K.torus(0.5, 0.12, (cx, 14.5, 34.6), M['gold'], seg=12, seg2=6, axis='z')
    K.tube([(-10.5, 22, 34.6), (-5, 26.5, 34.6), (0, 28, 34.6), (5, 26.5, 34.6), (10.5, 22, 34.6)], 0.4, M['iron'])
    K.tube([(-10.5, 23.5, 34.6), (-5, 28, 34.6), (0, 29.5, 34.6), (5, 28, 34.6), (10.5, 23.5, 34.6)], 0.3, M['gold'])
    K.text('ZOO', (0, 31.6, 34.6), 4.2, M['gold'], depth=0.5)
    K.text('KÖLN', (0, 25.8, 34.6), 1.6, M['gold'], depth=0.3)
    K.col_box((-11, 0, 34), (11, 30, 35.4))
    # side walls with railings
    for sgn in (-1, 1):
        x0, x1 = (17, 38) if sgn > 0 else (-38, -17)
        K.slab((x0, 0, 34), (x1, 9, 36.5), M['brick'], bevel=0.1)
        K.slab((x0 - 0.2, 9, 33.8), (x1 + 0.2, 10, 36.7), M['sandst'], bevel=0.2, col=None)
        for i in range(int((x1 - x0) / 1.6)):
            K.cyl(0.14, 5, (x0 + 0.8 + i * 1.6, 10, 35.2), M['iron'], seg=6, col=None)
        K.box((x1 - x0, 0.4, 0.4), (sgn * 27.5, 14.8, 35.2), M['iron'], bevel=0.08, col=None)
    K.col_box((-38, 0, 34), (38, 30, 37), cam=0)

    # ---------------- hedges + trees around the plaza
    for sgn in (-1, 1):
        hedge((sgn * 36 - 2.5, 0, -24) if sgn > 0 else (-38.5, 0, -24), (38.5, 13, 33) if sgn > 0 else (-33.5, 13, 33), M['hedge'])
    K.col_box((-40, 0, -26), (-34, 40, 38), cam=0)
    K.col_box((34, 0, -26), (40, 40, 38), cam=0)
    tree((-30, 0, 26), 64, 2.4, M['bark'], M['leaf'], seed=1)
    tree((31, 0, 22), 58, 2.2, M['bark'], M['leaf'], seed=2)
    tree((30, 0, -14), 62, 2.3, M['bark'], M['leaf'], seed=3)

    # ---------------- ticket booth (Kasse): x -34..-14, z -22..-2
    bx0, bx1, bz0, bz1 = -34, -14, -22, -2
    K.slab((bx0 - 0.6, 0, bz0 - 0.6), (bx1 + 0.6, 0.3, bz1 + 0.6), M['sandst'], bevel=0.1)
    WH = 14
    # west/north/south walls
    K.slab((bx0, 0.3, bz0), (bx0 + 1, WH, bz1), M['plaster'], bevel=0.05)
    K.slab((bx0, 0.3, bz0), (bx1, WH, bz0 + 1), M['plaster'], bevel=0.05)
    # north wall (faces the plaza, +z) with the ticket window
    K.slab((bx0, 0.3, bz1 - 1), (-29, WH, bz1), M['plaster'], bevel=0.05)
    K.slab((-19, 0.3, bz1 - 1), (bx1, WH, bz1), M['plaster'], bevel=0.05)
    K.slab((-29, 0.3, bz1 - 1), (-19, 6, bz1), M['plaster'], bevel=0.05)
    K.slab((-29, 11.5, bz1 - 1), (-19, WH, bz1), M['plaster'], bevel=0.05)
    K.slab((-29.4, 6, bz1 - 1.2), (-18.6, 6.5, bz1 + 1.6), M['timber'], bevel=0.1)  # counter ledge
    K.plane((10, 5.5), (-24, 8.75, bz1 - 0.5), M['glass'], pitch=90)
    K.col_box((-29, 6, bz1 - 1), (-19, 11.5, bz1))
    K.cyl(0.9, 0.3, (-24, 6.5, bz1 - 0.4), M['iron'], seg=16, axis='z', col=None)  # speaking grille
    sign_board((-24, 12.8, bz1 + 0.3), 9, 2.0, 'KASSE  ·  TICKETS', 0, M['green'], M['gold'], size=1.0)
    # price board beside the window
    sign_board((-32, 8, bz1 + 0.3), 3.6, 5.6, 'ADULT\n€ 23\nCHILD\n€ 11', 0, M['black'], M['white'], size=0.7)
    # east wall (faces the plaza) with the mouse hole at z -9 (1.5 wide, 1.62 high)
    hz0, hz1 = -9.8, -8.2
    K.slab((bx1 - 1, 0.3, bz0), (bx1, WH, hz0), M['plaster'], bevel=0.05)
    K.slab((bx1 - 1, 0.3, hz1), (bx1, WH, bz1), M['plaster'], bevel=0.05)
    K.slab((bx1 - 1, 1.92, hz0), (bx1, WH, hz1), M['plaster'], bevel=0.02)
    # arched look around the hole (dark wood trim)
    arch = [(0.85 * math.cos(a), 0.85 * math.sin(a)) for a in [i * math.pi / 10 for i in range(11)]]
    K.tube([(bx1 + 0.05, 0.3, hz0 - 0.1)] + [(bx1 + 0.05, 1.2 + y * 0.8, -9 + x) for x, y in reversed(arch)] + [(bx1 + 0.05, 0.3, hz1 + 0.1)], 0.12, M['timber'])
    # timber frame strips on the outside (half-timbered look)
    for zz in (-20.5, -14, -4.2):
        K.box((0.3, WH - 0.4, 0.6), (bx1 + 0.1, WH / 2 + 0.2, zz), M['timber'], bevel=0.05, col=None)
    K.box((0.3, 0.6, 20), (bx1 + 0.1, 6.5, -12), M['timber'], bevel=0.05, col=None)
    for xx in (-33.2, -29.5, -18.5, -14.8):
        K.box((0.6, WH - 0.4, 0.3), (xx, WH / 2 + 0.2, bz1 + 0.1), M['timber'], bevel=0.05, col=None)
    K.box((20.4, 0.8, 0.4), (-24, WH - 0.2, bz1 + 0.1), M['timber'], bevel=0.05, col=None)
    K.box((0.4, 0.8, 20.4), (bx1 + 0.1, WH - 0.2, -12), M['timber'], bevel=0.05, col=None)
    # copper pyramid roof
    roof = K.lathe([(15.6, 0), (15.6, 0.6), (0.9, 8.5), (0.0, 8.6)], (-24, WH, -12), M['copper'], seg=4, col=None, smooth=False)
    roof.rotation_euler = (0, 0, math.pi / 4)
    K._apply(roof)
    K.lathe([(0.7, 0), (0.5, 1.2), (0.9, 1.6), (0.2, 3.4), (0.0, 3.6)], (-24, WH + 8.5, -12), M['gold'], seg=12, col=None)
    K.col_box((bx0 - 1, WH, bz0 - 1), (bx1 + 1, WH + 1, bz1 + 1))
    # interior: plank floor, desk, chair, power strip, boxes, coins, ticket roll
    K.slab((bx0 + 1, 0.3, bz0 + 1), (bx1 - 1, 0.42, bz1 - 1), M['wood'], bevel=0.02, col=None)
    for lx in (-31.5, -20.5):
        for lz in (-5, -10.5):
            K.box((0.9, 8.6, 0.9), (lx, 4.7, lz), M['timber'], bevel=0.08)
    K.slab((-32.5, 9.0, -11.5), (-19.5, 9.7, -3.4), M['timber'], bevel=0.15)
    K.cyl(2.6, 0.6, (-22, 9.7, -6), M['gold'], seg=24, col=None)          # giant coin on the desk
    K.cyl(2.6, 0.6, (-22.6, 10.3, -6.3), M['gold'], seg=24, col=None)
    K.cyl(0.9, 0.08, (-22, 10.31, -6), M['sandst'], seg=16, col=None)
    # the power strip on the floor with its big rocker switch (the lever)
    K.slab((-31, 0.42, -18.5), (-23, 1.6, -16.4), M['white'], bevel=0.25)
    for i in range(4):
        K.cyl(0.45, 0.06, (-29.6 + i * 1.6, 1.6, -17.45), M['black'], seg=12, col=None)
        for sx in (-0.18, 0.18):
            K.box((0.08, 0.04, 0.18), (-29.6 + i * 1.6 + sx, 1.64, -17.45), M['black'], bevel=0.0, col=None)
    K.tube([(-23, 1.0, -17.4), (-20, 0.6, -17.6), (-16.5, 0.6, -19.5), (-15.2, 0.6, -21.3)], 0.32, M['black'])
    K.tube([(-31, 1.0, -17.4), (-32.5, 0.6, -14), (-31, 0.6, -8), (-26, 2, -6.5), (-24, 9.6, -6)], 0.25, M['black'])
    for i, (cx, cz, s) in enumerate([(-31, -5, 3.4), (-31.4, -9, 2.8), (-17.5, -18.5, 3.6)]):
        K.box((s, s * 0.8, s), (cx, 0.42 + s * 0.4, cz), M['card'], bevel=0.06)
        K.box((s * 0.98, 0.08, 0.5), (cx, 0.42 + s * 0.8 + 0.02, cz), M['card'], bevel=0.0, col=None)
    K.text('TICKETS', (-31, 2.0, -5 + 1.71), 0.55, M['black'], depth=0.04)
    # fallen ticket roll with an unrolled ribbon
    K.cyl(1.6, 1.4, (-27.5, 2.02, -8.5), M['paper'], seg=24, axis='z')
    K.cyl(0.5, 1.45, (-27.5, 2.02, -8.5), M['card'], seg=16, axis='z', col=None)
    K.slab((-27.5, 0.42, -9.1), (-21.0, 0.5, -7.9), M['paper'], bevel=0.0, col=None)
    for i in range(4):
        K.text('ADMIT ONE', (-26 + i * 1.6, 0.52, -8.5), 0.3, M['red'], depth=0.02, upright=False)

    # ---------------- turnstile barrier along z = -22 (x -14 … 38)
    tz = -22
    for (a, b) in ((-14, 2.6), (13.4, 38)):
        K.slab((a, 0, tz - 1), (b, 2.5, tz + 1), M['sandst'], bevel=0.15, col=None)
        K.slab((a - 0.2, 2.5, tz - 1.2), (b + 0.2, 3.0, tz + 1.2), M['sandst'], bevel=0.15, col=None)
    for i in range(int(52 / 1.4)):
        x = -13.3 + i * 1.4
        if 2.5 < x < 13.5:
            continue
        K.cyl(0.16, 9, (x, 3.0, tz), M['green'], seg=6, col=None)
        K.cyl(0.32, 0.9, (x, 12.0, tz), M['gold'], seg=6, r2=0.0, col=None)
    for hy in (5.5, 11.2):
        for (a, b) in ((-14, 2.6), (13.4, 38)):
            K.box((b - a, 0.4, 0.4), ((a + b) / 2, hy, tz), M['green'], bevel=0.08, col=None)
    K.col_box((-14, 0, tz - 1), (2.5, 16, tz + 1))
    K.col_box((13.5, 0, tz - 1), (38, 16, tz + 1))
    # turnstile housings either side of the passage (x 2.5 … 13.5); rotor at x 8 (dyn)
    for hx in (1.2, 14.8):
        K.box((2.8, 12, 4.2), (hx, 6, tz), M['green'], bevel=0.5)
        K.box((3.0, 0.6, 4.4), (hx, 12.2, tz), M['iron'], bevel=0.2, col=None)
        K.cyl(0.6, 0.25, (hx, 9.0, tz + 2.15), M['glow'], seg=16, axis='z', col=None)
    # the overhead canopy
    K.slab((0, 17, tz - 4), (16, 17.8, tz + 4), M['green'], bevel=0.2, col=None)
    for hx in (0.4, 15.6):
        K.cyl(0.35, 5, (hx, 12, tz - 3.5), M['green'], seg=10, col=None)
        K.cyl(0.35, 5, (hx, 12, tz + 3.5), M['green'], seg=10, col=None)
    sign_board((8, 19.6, tz + 4.2), 12, 2.6, 'EINGANG  ·  ENTRANCE', 0, M['green'], M['white'], size=1.1)
    # rotor: a post with two barred wings (dyn, it turns when the way is free)
    rp = [K.cyl(0.55, 15.5, (0, 0.4, 0), M['iron'], seg=16, col=None)]
    for wing in (-1, 1):
        for j in range(7):
            rp.append(K.cyl(0.18, 4.7, (wing * 2.6, 1.6 + j * 2.0, 0), M['iron'], seg=8, axis='x', col=None))
        rp.append(K.cyl(0.18, 13, (wing * 4.9, 1.0, 0), M['iron'], seg=8, col=None))
    rp.append(K.lathe([(0.9, 0), (0.9, 0.4), (0.4, 1.0), (0, 1.2)], (0, 15.9, 0), M['gold'], seg=16, col=None))
    place(rp, (8, 0, tz), 0, dyn='TURNSTILE')
    # the jammed ice-cream cone (breakable)
    ic = [K.lathe([(0.0, 0), (0.7, 2.5), (1.6, 5.6), (1.75, 6.0), (0.0, 6.0)], (0, 0, 0), K.mat('waffle', 0xd9a45a, tex='checker', tile=0.9, rough=0.7), seg=16, col=None)]
    ic.append(blob([('s', (0, 6.6, 0), (2.0, 1.6, 2.0)), ('s', (1.2, 6.0, 0.6), (0.6, 0.9, 0.6)), ('s', (-1.0, 5.9, -0.8), (0.5, 1.1, 0.5)), ('s', (0.2, 8.0, 0.1), (1.2, 0.9, 1.2))], K.mat('strawberry', 0xf29bb0, rough=0.35, clearcoat=0.5), voxel=0.14, smooth=4))
    ic.append(K.cyl(0.25, 1.6, (0.2, 8.5, 0.1), K.mat('wafer', 0xc98a3e, tex='bread_crust', tile=1), seg=8, col=None))
    o = place(ic, (0, 0, 0))
    o.rotation_euler = (math.radians(32), math.radians(15), 0)
    K._apply(o)
    K._statics.remove(o)
    o.location = K.B((10.2, 0.0, tz + 1.1))
    o.name = 'BRK_icecream'
    o['dyn'] = 1
    # melted puddle below it
    K.cyl(2.4, 0.04, (10.4, 0, tz + 2.3), K.mat('strawberry', 0xf29bb0), seg=20, col=None)

    # ---------------- plaza furniture
    bench((-16, 0, 14), math.pi / 2, M['wood'], M['iron'])
    bench((22, 0, -8), -math.pi / 2, M['wood'], M['iron'])
    bin_((-12, 0, -14), M['green'], M['iron'], M['green'])
    bin_((18, 0, 18), M['green'], M['iron'], M['green'])
    for (lx, lz) in ((-11, 28), (11, 28), (-11, 2), (11, 2), (26, -16)):
        lamp_post((lx, 0, lz), 30, M['iron'], M['glow'], M['glass'])
    # round flower beds with tulips
    for (fx, fz, seed) in ((-22, 22, 1), (22, 26, 2)):
        K.lathe([(6.4, 0), (6.4, 1.4), (6.0, 1.6), (5.6, 1.4), (5.6, 1.0), (0, 1.0)], (fx, 0, fz), M['sandst'], seg=28)
        K.cyl(5.6, 0.3, (fx, 1.0, fz), M['soil'], seg=28, col=None)
        rr = random.Random(seed)
        for i in range(11):
            a, d = rr.uniform(0, TAU), rr.uniform(0.5, 4.8)
            flower((fx + math.cos(a) * d, 1.2, fz + math.sin(a) * d), rr.uniform(4, 6.5), M['leaf2'], M['petal_r'] if i % 3 else M['petal_y'], M['leaf2'], seed=i + seed * 20)
    # zoo map board
    bx, bz = 22, 6
    K.box((14, 9, 0.8), (bx, 8.5, bz), M['green'], bevel=0.3, col=None)
    K.box((13, 8, 0.4), (bx, 8.5, bz + 0.3), M['paper'], bevel=0.05, col=None)
    for sx in (-6, 6):
        K.box((0.9, 13, 0.9), (bx + sx, 6.5, bz - 0.4), M['green'], bevel=0.2)
    K.text('ZOO PLAN', (bx, 11.7, bz + 0.55), 0.9, M['green'], depth=0.05)
    mapm = [K.mat('map_green', 0x8fbf6a, rough=0.8), K.mat('map_blue', 0x6fb3d6, rough=0.4)]
    for (cx, cy, rx, ry, mm) in ((bx - 3, 8.2, 2.6, 1.8, 0), (bx + 3, 9.3, 2.2, 1.3, 0), (bx + 2.5, 6.6, 2.0, 1.0, 1), (bx - 3.5, 5.6, 1.6, 0.8, 1)):
        pts = [(cx + math.cos(a) * rx * (1 + 0.15 * math.sin(a * 3)), cy + math.sin(a) * ry) for a in [i * TAU / 14 for i in range(14)]]
        K.poly_mesh([(x, y, bz + 0.52) for x, y in pts], [list(range(len(pts)))], mapm[mm])
    for (cx, cy) in ((bx - 3, 8.2), (bx + 3, 9.3), (bx + 2.5, 6.6), (bx - 1, 5.2)):
        K.cyl(0.2, 0.25, (cx, cy, bz + 0.5), M['red'], seg=8, axis='z', col=None)
    K.text('YOU ARE HERE', (bx - 4.5, 5.0, bz + 0.55), 0.35, M['red'], depth=0.03)
    # a red balloon tied to the bench, a lost ticket, gum, leaflets, a puddle
    K.lathe([(0.0, 0), (0.6, 0.3), (2.0, 1.6), (2.6, 3.4), (2.2, 5.0), (1.2, 5.9), (0.0, 6.1)], (-15, 20, 22), M['red'], seg=20, col=None)
    K.lathe([(0.0, 0), (0.45, 0.0), (0.3, 0.4), (0.0, 0.4)], (-15, 19.7, 22), M['red'], seg=10, col=None)
    K.tube([(-15, 19.7, 22), (-15.6, 14, 20.5), (-15.4, 8, 18), (-16, 6.5, 16)], 0.05, M['paper'])
    tk = K.box((6, 0.12, 3), (4, 0.08, 8), M['paper'], bevel=0.02, yaw=0.4, col=None)
    K.text('KÖLNER ZOO · 1 TAG', (4, 0.16, 8), 0.45, M['green'], yaw=0.4, depth=0.02, upright=False)
    for (gx, gz) in ((-4, -6), (12, 12), (-20, -8)):
        K.cyl(0.9, 0.08, (gx, 0.02, gz), K.mat('gum', 0xe48ab0, rough=0.4), seg=12, col=None)
    K.cyl(2.8, 0.03, (-3, 0.03, -14), M['water'], seg=24, col=None)

    # markers
    K.marker('spawn_nico', (-1.5, 0.1, 24), math.pi)
    K.marker('spawn_eileen', (1.5, 0.1, 24), math.pi)
    K.marker('cp_A', (0, 0.1, 22))
    K.marker('lever_power', (-25, 1.6, -17.4))
    K.marker('photo1', (-16, 5.6, 14))


# ====================================================================== AREA B: elephant yard + hay pen
CELL = 3.0


def cell(c, r):
    """Hay-pen grid: column c (x), row r (z); 6 × 5 cells of 3 m."""
    return (-7.5 + CELL * c, 0, -70 - CELL * r)


def hay_bale(M, name, pos):
    """A rectangular straw bale (3 × 1.8 × 3) with two twine bands; dyn, origin at its bottom centre."""
    p = [K.box((2.96, 1.76, 2.96), (0, 0.88, 0), M['hay'], bevel=0.35, segments=2, col=None)]
    for sx in (-0.75, 0.75):
        p.append(K.box((0.14, 1.8, 3.0), (sx, 0.88, 0), M['twine'], bevel=0.05, col=None))
        p.append(K.box((0.14, 0.06, 3.0), (sx, 1.77, 0), M['twine'], bevel=0.0, col=None))
    # straw sticking out
    rr = random.Random(hash(name) & 255)
    for i in range(10):
        a = rr.uniform(0, TAU)
        x0, z0 = math.cos(a) * 1.45, math.sin(a) * 1.45
        y0 = rr.uniform(0.3, 1.6)
        p.append(K.tube([(x0, y0, z0), (x0 * 1.18, y0 + rr.uniform(-0.3, 0.3), z0 * 1.18)], 0.035, M['hay'], seg=4))
    return place(p, pos, 0, dyn=name)


def goose(M):
    """Escaped goose template: white body, long neck, orange beak and feet, beady eyes. ~1.15 m."""
    P = [('s', (0, 0.62, -0.05), (0.36, 0.3, 0.52)), ('s', (0, 0.72, -0.48), (0.2, 0.16, 0.26), (0.5, 0, 0)),
         ('t', [(0, 0.75, 0.28), (0, 0.95, 0.36), (0, 1.08, 0.33)], 0.1), ('s', (0, 1.08, 0.36), (0.13, 0.12, 0.17))]
    for sx in (-1, 1):
        P.append(('s', (sx * 0.3, 0.68, -0.08), (0.12, 0.2, 0.42), (0.15, 0, sx * 0.2)))
    body = blob(P, M['feather'], voxel=0.035, smooth=4, ratio=0.4)
    p = [body]
    p.append(K.cyl(0.075, 0.26, (0, 1.06, 0.6), M['beak'], seg=10, axis='z', r2=None, col=None))
    p.append(K.lathe([(0.075, 0), (0.08, 0.05), (0.02, 0.24), (0, 0.25)], (0, 0, 0), M['beak'], seg=10, col=None))
    p[-1].rotation_euler = (math.radians(-90), 0, 0)
    p[-1].location = K.B((0, 1.07, 0.47))
    apply_all(p[-1])
    p.append(K.box((0.14, 0.03, 0.05), (0, 1.12, 0.5), M['black'], bevel=0.01, col=None))
    for sx in (-1, 1):
        p.append(K.sphere(0.05, (sx * 0.1, 1.13, 0.43), M['eyew'], seg=10, col=None))
        p.append(K.sphere(0.032, (sx * 0.125, 1.135, 0.46), M['eye'], seg=8, col=None))
        p.append(K.tube([(sx * 0.12, 0.45, -0.05), (sx * 0.13, 0.2, 0.0), (sx * 0.13, 0.05, 0.02)], 0.035, M['beak'], seg=6))
        p.append(K.extrude([(sx * 0.13 - 0.1, 0.02), (sx * 0.13 + 0.1, 0.02), (sx * 0.13, 0.22)], 0.0, 0.03, M['beak'], bevel=0.0, col=None))
    # cheeky tuft
    p.append(K.tube([(0, 1.18, 0.32), (0.02, 1.27, 0.28), (0.06, 1.3, 0.2)], 0.025, M['feather'], seg=4))
    o = place(p, (0, -200, 0), 0, dyn='EN_goose')
    return o


_POSTS = set()


def fence_run(a, b, h, M, posts=4.0, rails=(0.35, 0.65, 0.92), col=True, gap=None):
    """Wooden paddock fence from a to b (straight along x or z)."""
    ax = 'x' if abs(b[0] - a[0]) > abs(b[2] - a[2]) else 'z'
    L = abs((b[0] - a[0]) if ax == 'x' else (b[2] - a[2]))
    n = max(1, int(round(L / posts)))
    for i in range(n + 1):
        t = i / n
        p = (a[0] + (b[0] - a[0]) * t, a[1], a[2] + (b[2] - a[2]) * t)
        key = (round(p[0], 1), round(p[2], 1))
        if key in _POSTS:
            continue
        _POSTS.add(key)
        K.box((0.7, h + 0.6, 0.7), (p[0], a[1] + (h + 0.6) / 2, p[2]), M['timber'], bevel=0.12, col=None)
        K.lathe([(0.45, 0), (0.45, 0.2), (0, 0.45)], (p[0], a[1] + h + 0.6, p[2]), M['timber'], seg=4, col=None)
    for f in rails:
        y = a[1] + h * f
        mid = ((a[0] + b[0]) / 2, y, (a[2] + b[2]) / 2)
        size = (L, 0.5, 0.35) if ax == 'x' else (0.35, 0.5, L)
        K.box(size, mid, M['wood'], bevel=0.1, col=None)
    if col:
        # thickness ±0.4 across the run; along a z run the collider stops exactly at the ends (gaps stay open)
        ez = 0.4 if ax == 'x' else 0.0
        lo = (min(a[0], b[0]) - 0.4, a[1], min(a[2], b[2]) - ez)
        hi = (max(a[0], b[0]) + 0.4, a[1] + h + 0.6, max(a[2], b[2]) + ez)
        K.col_box(lo, hi)


def elephant(M, scale=1.0, trunk_up=False):
    """The big Asian elephant (×10 world: ~26 m tall at scale 1). Modelled facing +z, standing at the origin."""
    s = scale
    P = [('s', (0, 10 * s, 0), (7 * s, 5.6 * s, 5 * s)), ('s', (0, 11 * s, 6.5 * s), (4 * s, 4.2 * s, 3.6 * s)),
         ('s', (0, 13.6 * s, 6.0 * s), (3.4 * s, 3 * s, 3 * s)), ('s', (-1.4 * s, 15.2 * s, 6.6 * s), (1.5 * s, 1.3 * s, 1.5 * s)), ('s', (1.4 * s, 15.2 * s, 6.6 * s), (1.5 * s, 1.3 * s, 1.5 * s))]
    if trunk_up:
        P.append(('t', [(0, 10.5 * s, 9 * s), (0, 8 * s, 11.5 * s), (0, 8.5 * s, 13.5 * s), (0, 11 * s, 14.5 * s), (0, 13 * s, 13.6 * s)], 1.05 * s))
    else:
        P.append(('t', [(0, 10 * s, 9 * s), (0, 7 * s, 11 * s), (0, 3.5 * s, 11.5 * s), (0, 1.6 * s, 12.6 * s)], 1.1 * s))
    for sx in (-1, 1):
        for sz in (-1, 1):
            P.append(('t', [(sx * 3.2 * s, 8 * s, sz * 3.2 * s), (sx * 3.3 * s, 4 * s, sz * 3.4 * s), (sx * 3.3 * s, 0.9 * s, sz * 3.4 * s)], 1.9 * s))
            P.append(('s', (sx * 3.3 * s, 0.8 * s, sz * 3.4 * s), (2.1 * s, 0.9 * s, 2.1 * s)))
        P.append(('s', (sx * 4.2 * s, 12 * s, 4.6 * s), (0.6 * s, 4 * s, 3.6 * s), (0, 0, sx * 0.25)))
    P.append(('t', [(0, 9 * s, -5 * s), (0, 6 * s, -7 * s), (0, 4 * s, -7.2 * s)], 0.25 * s))
    body = blob(P, M['skin'], voxel=0.22 * s, smooth=6, ratio=0.3)
    p = [body]
    for sx in (-1, 1):
        p.append(K.tube([(sx * 1.5 * s, 8.6 * s, 9.0 * s), (sx * 1.9 * s, 7.3 * s, 11.2 * s), (sx * 1.4 * s, 7.9 * s, 12.6 * s)], 0.33 * s, M['tusk']))
        p.append(K.sphere(0.5 * s, (sx * 2.55 * s, 12.6 * s, 8.5 * s), M['eye'], seg=14))
        p.append(K.sphere(0.16 * s, (sx * 2.6 * s, 12.8 * s, 8.95 * s), M['eyew'], seg=8))
        for sz in (-1, 1):
            for k in range(3):
                a = (k - 1) * 0.5 + (0 if sz > 0 else math.pi)
                p.append(K.sphere(0.5 * s, (sx * 3.3 * s + math.sin(a) * 2.05 * s, 0.45 * s, sz * 3.4 * s + math.cos(a) * 2.05 * s), M['tusk'], seg=10, scale=(1, 0.7, 0.6)))
    p.append(K.tube([(0, 4.2 * s, -7.2 * s), (0.2 * s, 3.0 * s, -7.4 * s)], 0.5 * s, M['bark']))
    return p


def area_B(M):
    # floor: paved path, then the sandy yard
    K.slab((-38, -2, -36), (38, 0, -24), M['pave'], bevel=0.05)
    K.slab((-38, -2, -100), (38, 0, -36), M['sand'], bevel=0.05)
    K.slab((-7, -0.02, -36), (7, 0.06, -24), M['flag'], bevel=0.04, col=None)
    # sand ripples, footprints and dung for life
    for i, (fx, fz) in enumerate([(-18, -44), (-14, -50), (-19, -56), (-15, -62), (16, -88), (20, -82)]):
        K.cyl(2.2, 0.06, (fx, 0.0, fz), K.mat('sand_dark', 0xb3925e, tex='sand', tile=10), seg=18, col=None)
        for k in range(4):
            a = -0.9 + k * 0.6
            K.cyl(0.55, 0.07, (fx + math.sin(a) * 2.2, 0.0, fz - math.cos(a) * 2.2), K.mat('sand_dark', 0xb3925e), seg=10, col=None)
    blob([('s', (24, 1.2, -60), (2.6, 1.4, 2.2)), ('s', (25.5, 2.6, -59.4), (1.6, 1.0, 1.5)), ('s', (23, 2.3, -61), (1.4, 0.9, 1.2))], K.mat('dung', 0x6b5236, tex='dirt', tile=3), voxel=0.25, smooth=3)
    for k in range(3):
        K.sphere(0.12, (24 + k * 0.7, 5.2 + k * 0.4, -60 + k * 0.3), M['black'], seg=6)
    # enclosure: artificial rock walls left and right, hedge and trees beyond
    for i in range(9):
        z = -30 - i * 8.2
        rock((-35.5, 7, z), (5.5, 9 + (i % 3) * 2, 5.2), M['rock'], seed=i, amp=0.25)
        if i > 1:
            rock((35.5, 6, z), (5.0, 8 + (i % 2) * 3, 5.2), M['rock'], seed=i + 30, amp=0.25)
    K.col_box((-42, 0, -100), (-33, 40, -24), cam=0)
    K.col_box((33, 0, -100), (42, 40, -24), cam=0)
    tree((-30, 0, -40), 70, 2.6, M['bark'], M['leaf'], seed=5)
    tree((-28, 0, -78), 66, 2.4, M['bark'], M['leaf'], seed=6)
    # big fallen trunk (climbable decor) and a tyre swing
    K.cyl(2.2, 24, (-16, 2.2, -42), M['bark'], seg=16, axis='x')
    K.cyl(2.25, 0.3, (-4, 2.2, -42), K.mat('wood_end', 0xc49a6a, tex='wood_grain', tile=2), seg=16, axis='x', col=None)
    for b in range(3):
        K.tube([(-20 + b * 6, 4.0, -42), (-19 + b * 6, 6.5, -41.4), (-18.4 + b * 6, 7.6, -40.5)], 0.5, M['bark'], seg=8)
    # elephant pool: stone rim, water
    K.lathe([(9.6, 0), (9.6, 0.9), (9.0, 1.1), (8.6, 0.9), (8.6, 0.4), (0, 0.4)], (-20, 0, -60), M['sandst'], seg=32)
    K.cyl(8.6, 0.6, (-20, 0.35, -60), M['water'], seg=32, col=None)
    K.col_box((-29.6, 0, -69.6), (-10.4, 1.1, -50.4))
    for k in range(5):
        a = k * 1.3
        rock((-20 + math.cos(a) * 9.4, 0.6, -60 + math.sin(a) * 9.4), (1.6, 1.2, 1.4), M['rock'], seed=50 + k, col=None)
    # hay rack (feeder) on stilts by the right wall
    hx, hz = 26, -46
    for sx in (-4, 4):
        for sz in (-2.4, 2.4):
            K.box((0.8, 16, 0.8), (hx + sx, 8, hz + sz), M['timber'], bevel=0.15)
    K.box((9.6, 0.8, 5.6), (hx, 10, hz), M['timber'], bevel=0.2, col=None)
    for k in range(9):
        K.cyl(0.14, 5.5, (hx - 4 + k, 10.4, hz + 2.6), M['iron'], seg=6, col=None)
    K.lathe([(0, 0), (4.6, 0), (4.2, 3.0), (0, 4.4)], (hx, 10.5, hz), M['hay'], seg=10, col=None)
    K.lathe([(0.8, 0), (0.6, 1.6), (0, 2.0)], (hx, 26, hz), M['timber'], seg=4, col=None)
    K.slab((hx - 5.8, 16, hz - 3.6), (hx + 5.8, 16.6, hz + 3.6), M['wood'], bevel=0.2, col=None)
    # loose straw scattered around
    rr = random.Random(11)
    for i in range(40):
        x, z = rr.uniform(-28, 28), rr.uniform(-92, -38)
        a = rr.uniform(0, math.pi)
        K.tube([(x, 0.05, z), (x + math.cos(a) * 1.4, 0.06, z + math.sin(a) * 1.4)], 0.05, M['hay'], seg=4)

    # ---------------- the hay pen (Sokoban), x -9 … 9, z -68.5 … -83.5
    x0, x1, z0, z1 = -9.6, 9.6, -84.1, -67.9
    fence_run((x0, 0, z1), (-3, 0, z1), 7, M, posts=3)
    fence_run((3, 0, z1), (x1, 0, z1), 7, M, posts=3)
    fence_run((x0, 0, z0), (x1, 0, z0), 7, M, posts=3.6)
    fence_run((x1, 0, z0), (x1, 0, z1), 7, M, posts=3.75)
    # west fence: the bottom rail is high on one bay (dug-out hole: only Eileen fits under)
    HZ = -73.0
    fence_run((x0, 0, z0), (x0, 0, HZ - 1.0), 7, M, posts=3.7)
    fence_run((x0, 0, HZ + 1.0), (x0, 0, z1), 7, M, posts=4.1)
    for f in (0.35, 0.65, 0.92):
        K.box((0.35, 0.5, 2.0), (x0, 7 * f, HZ), M['wood'], bevel=0.1, col=None)
    K.col_box((x0 - 0.4, 1.62, HZ - 1.0), (x0 + 0.4, 7.6, HZ + 1.0))
    K.cyl(1.4, 0.04, (x0 - 0.6, 0.0, HZ), K.mat('sand_dark', 0xb3925e), seg=16, col=None)
    for k in range(4):
        rock((x0 - 2.0 + k * 0.4, 0.2, HZ + (k - 1.5) * 0.9), (0.5, 0.35, 0.45), M['sand'], seed=70 + k, col=None)
    # pen gate (dyn) across x -3 … 3 on the north side
    gp = []
    for sx in (-2.6, 2.6):
        gp.append(K.box((0.5, 7, 0.4), (sx, 3.5, 0), M['wood'], bevel=0.1, col=None))
    for f in (0.35, 0.65, 0.92):
        gp.append(K.box((5.6, 0.5, 0.35), (0, 7 * f, 0), M['wood'], bevel=0.1, col=None))
    gp.append(K.box((0.4, 8.6, 0.3), (0, 3.6, 0.1), M['wood'], bevel=0.08, col=None))
    gp[-1].rotation_euler = (0, math.atan2(5.2, 6.5), 0)
    apply_all(gp[-1])
    gp.append(K.cyl(0.35, 1.4, (2.4, 4.0, 0.3), M['iron'], seg=10, axis='x', col=None))
    place(gp, (0, 0, z1), 0, dyn='PEN_GATE')
    sign_board((-6, 8.6, z1 + 0.6), 5.4, 1.6, 'HAY PEN', 0, M['wood'], M['white'], size=0.8)
    # the latch lever inside the pen (Eileen) — a big wooden bolt on a post
    K.box((0.9, 3.2, 0.9), (-7.4, 1.6, -71.0), M['timber'], bevel=0.15)
    lv = [K.box((0.5, 0.5, 0.5), (0, 0, 0), M['iron'], bevel=0.1, col=None), K.cyl(0.14, 1.6, (0, 0, 0.0), M['iron'], seg=8, col=None), K.sphere(0.32, (0, 1.6, 0), M['red'], seg=12)]
    o = place(lv, (-7.4, 3.25, -71.0), 0, dyn='LV_pen')
    o.rotation_euler = (0, 0, 0)
    # rocks inside the pen (Sokoban walls) at r2c0, r2c3, r3c5
    for i, (c, r) in enumerate(((0, 2), (3, 2), (5, 3))):
        x, _, z = cell(c, r)
        rock((x, 1.3, z), (1.45, 1.6, 1.45), M['rock'], seed=90 + i, col=None, amp=0.18)
        K.col_box((x - 1.5, 0, z - 1.5), (x + 1.5, 3.0, z + 1.5))
    # the two elephant scales (plates, dyn tops) at r4c0 and r4c5
    for k, (c, r) in enumerate(((0, 4), (5, 4))):
        x, _, z = cell(c, r)
        K.slab((x - 1.5, -0.1, z - 1.5), (x + 1.5, 0.05, z + 1.5), M['iron'], bevel=0.05, col=None)
        top = [K.box((2.8, 0.2, 2.8), (0, 0.1, 0), K.mat('scale_plate', 0x7d8a8c, tex='diamond_plate', tile=1.5, metal=0.8, rough=0.4), bevel=0.06, col=None)]
        top.append(K.box((1.2, 0.04, 0.5), (0, 0.22, 1.0), M['yellow'], bevel=0.0, col=None))
        place(top, (x, 0.0, z), 0, dyn=f'SCALE_{k + 1}')
        # scale display on a post behind it
        px = x + (-1.9 if c == 0 else 1.9)
        K.box((0.6, 6.5, 0.6), (px, 3.25, z - 1.4), M['green'], bevel=0.1, col=None)
        K.cyl(1.3, 0.4, (px, 7.2, z - 1.4), M['green'], seg=24, axis='z', col=None)
        K.cyl(1.1, 0.42, (px, 7.2, z - 1.4), M['paper'], seg=24, axis='z', col=None)
        needle = [K.box((0.12, 0.95, 0.06), (0, 0.42, 0), M['red'], bevel=0.0, col=None), K.cyl(0.14, 0.1, (0, 0, -0.04), M['black'], seg=10, axis='z', col=None)]
        o = place(needle, (px, 7.2, z - 1.15), 0, dyn=f'NEEDLE_{k + 1}')
        for t in range(9):
            a = -2.2 + t * 4.4 / 8
            K.box((0.06, 0.2, 0.04), (px + math.sin(a) * 0.95, 7.2 + math.cos(a) * 0.95, z - 1.17), M['black'], bevel=0.0, col=None).rotation_euler = (0, a, 0)
    K.text('ELEPHANT SCALE', (0, 4.2, z0 + 0.5), 0.8, M['white'], depth=0.08)
    K.box((10, 1.5, 0.3), (0, 4.2, z0 + 0.3), M['green'], bevel=0.1, col=None)
    # the two hay bales (dyn crates) at r1c2 and r1c4
    for k, (c, r) in enumerate(((2, 1), (4, 1))):
        hay_bale(M, f'BALE_{k + 1}', cell(c, r))
    # loose hay heap where they came from + the reset bell outside the pen
    K.lathe([(0, 0), (5, 0), (4.2, 1.6), (2.0, 3.0), (0, 3.4)], (16, 0, -72), M['hay'], seg=12, col='cyl')
    K.box((0.8, 9, 0.8), (12, 4.5, -66.5), M['timber'], bevel=0.15)
    K.box((3.0, 0.6, 0.6), (13, 9.2, -66.5), M['timber'], bevel=0.1, col=None)
    K.lathe([(0.0, 0), (1.2, 0.0), (1.1, 0.3), (0.9, 1.4), (0.55, 2.0), (0.0, 2.2)], (14, 6.8, -66.5), M['gold'], seg=20, col=None)
    K.tube([(14, 7.0, -66.5), (14.2, 3.4, -66.0), (13.6, 1.2, -65.5)], 0.07, M['twine'])
    sign_board((10.2, 6.5, -66.1), 3.6, 1.2, 'NEW HAY', 0, M['wood'], M['white'], size=0.5)
    K.marker('bell', (13.6, 0, -65.0))

    # ---------------- hippo-house facade along z = -92 with the big sliding door
    fz = -92
    for (a, b) in ((-38, -6), (6, 38)):
        K.slab((a, 0, fz - 3), (b, 22, fz), M['brick'], bevel=0.1)
        K.slab((a, 0, fz - 3.2), (b, 2.0, fz + 0.4), M['sandst'], bevel=0.15, col=None)
    K.slab((-6, 13, fz - 3), (6, 22, fz), M['brick'], bevel=0.1)
    K.slab((-38.5, 22, fz - 3.5), (38.5, 23.4, fz + 0.6), M['sandst'], bevel=0.25, col=None)
    for (cx) in (-24, -14, 14, 24):
        K.slab((cx - 3.6, 6, fz - 0.4), (cx + 3.6, 18, fz + 0.15), M['green'], bevel=0.1, col=None)
        K.slab((cx - 3.1, 6.5, fz + 0.1), (cx + 3.1, 17.5, fz + 0.2), K.mat('glass_dark', 0x2f4a52, rough=0.05, metal=0.3), bevel=0.0, col=None)
        K.box((0.25, 11, 0.3), (cx, 12, fz + 0.25), M['green'], bevel=0.05, col=None)
        K.box((6.2, 0.25, 0.3), (cx, 12, fz + 0.25), M['green'], bevel=0.05, col=None)
        K.lathe([(3.6, 0), (3.6, 0.5), (0, 3.8)], (cx, 18, fz - 0.2), M['sandst'], seg=3, col=None)
    K.slab((-7, 0, fz - 0.4), (-6, 13, fz + 0.6), M['sandst'], bevel=0.1, col=None)
    K.slab((6, 0, fz - 0.4), (7, 13, fz + 0.6), M['sandst'], bevel=0.1, col=None)
    K.slab((-7.4, 12.6, fz - 0.4), (7.4, 13.8, fz + 0.8), M['sandst'], bevel=0.15, col=None)
    sign_board((0, 16.5, fz + 0.4), 20, 3.0, 'FLUSSPFERDHAUS · HIPPO HOUSE', 0, M['green'], M['gold'], size=1.1)
    dp = [K.box((12, 13, 0.8), (0, 6.5, 0), M['door_green'], bevel=0.1, col=None)]
    for k in range(6):
        dp.append(K.box((0.25, 12.4, 0.2), (-5 + k * 2, 6.5, 0.45), M['green'], bevel=0.04, col=None))
    for hy in (2, 11):
        dp.append(K.box((12, 0.5, 0.25), (0, hy, 0.45), M['iron'], bevel=0.05, col=None))
    dp.append(K.text('ELEFANTENWAAGE ↓', (0, 7, 0.5), 0.6, M['white'], depth=0.04))
    place(dp, (0, 0, fz - 1.5), 0, dyn='GATE_C')
    K.col_box((-38, 0, fz - 3), (38, 30, fz - 0.01), cam=1) if False else None
    K.marker('cp_B', (0, 0.1, -30))
    K.marker('cp_B2', (0, 0.1, -64))
# ====================================================================== AREA C: hippo house
def hippo(M, mouth=False, s=1.0):
    """Hippo, facing +z, ~3.4 m wide, 7 m long (×10 world: a baby hippo). Origin at its belly bottom."""
    P = [('s', (0, 2.2 * s, -0.5 * s), (2.3 * s, 2.0 * s, 3.4 * s)), ('s', (0, 2.6 * s, 2.6 * s), (1.7 * s, 1.5 * s, 1.6 * s)),
         ('s', (0, 2.1 * s, 4.0 * s), (1.9 * s, 1.15 * s, 1.3 * s))]
    for sx in (-1, 1):
        P.append(('s', (sx * 0.8 * s, 3.9 * s, 2.5 * s), (0.55 * s, 0.45 * s, 0.5 * s)))   # eye bumps
        P.append(('s', (sx * 0.75 * s, 3.1 * s, 4.6 * s), (0.45 * s, 0.35 * s, 0.4 * s)))  # nostril bumps
        for sz in (-1, 1):
            P.append(('t', [(sx * 1.4 * s, 1.4 * s, sz * 1.6 * s - 0.5 * s), (sx * 1.45 * s, 0.25 * s, sz * 1.7 * s - 0.5 * s)], 0.7 * s))
    if mouth:
        P.append(('s', (0, 1.3 * s, 4.0 * s), (1.6 * s, 0.6 * s, 1.4 * s), (0.5, 0, 0)))
    body = blob(P, M['hippo'], voxel=0.09 * s, smooth=5, ratio=0.35)
    p = [body]
    for sx in (-1, 1):
        p.append(K.sphere(0.32 * s, (sx * 0.85 * s, 4.15 * s, 2.75 * s), M['eye'], seg=12))
        p.append(K.sphere(0.1 * s, (sx * 0.9 * s, 4.3 * s, 2.98 * s), M['eyew'], seg=6))
        p.append(K.sphere(0.32 * s, (sx * 0.95 * s, 4.25 * s, 1.85 * s), M['hippo'], seg=10, scale=(0.8, 1.2, 0.6)))
        p.append(K.sphere(0.16 * s, (sx * 0.75 * s, 3.42 * s, 4.75 * s), M['black'], seg=8, scale=(1.2, 0.6, 1)))
        p.append(K.sphere(0.5 * s, (sx * 1.25 * s, 2.3 * s, 4.6 * s), M['hippo_pink'], seg=10, scale=(1, 0.7, 0.6)))
    if mouth:
        p.append(K.sphere(1.3 * s, (0, 1.5 * s, 4.2 * s), M['hippo_pink'], seg=16, scale=(1.1, 0.4, 1.0)))
        for sx in (-0.9, 0.9):
            p.append(K.cyl(0.18 * s, 0.7 * s, (sx * s, 1.6 * s, 4.9 * s), M['tusk'], seg=8, r2=0.05 * s, col=None))
    p.append(K.tube([(0, 2.5 * s, -3.8 * s), (0.1 * s, 2.0 * s, -4.2 * s)], 0.15 * s, M['hippo']))
    return p


def palm(base, h, M, seed=0, lean=(0, 0)):
    rr = random.Random(seed)
    x, y, z = base
    pts = [(x + lean[0] * (t ** 1.5) * h, y + t * h, z + lean[1] * (t ** 1.5) * h) for t in (0, 0.33, 0.66, 1.0)]
    K.tube(pts, 0.55 * h / 14, M['palm'], seg=10)
    top = pts[-1]
    for k in range(int(h * 1.2)):
        t = k / (h * 1.2)
        px = x + lean[0] * (t ** 1.5) * h
        pz = z + lean[1] * (t ** 1.5) * h
        K.torus(0.62 * h / 14, 0.1 * h / 14, (px, y + t * h, pz), M['palm'], seg=10, seg2=4)
    for k in range(9):
        leaf(top, h * 0.55, h * 0.09, TAU * k / 9 + rr.uniform(-0.2, 0.2), rr.uniform(0.2, 0.6), 0.9, M['leaf2'], segs=7, fold=0.25)
    for k in range(4):
        a = rr.uniform(0, TAU)
        K.sphere(0.4 * h / 14, (top[0] + math.cos(a) * 0.5, top[1] - 0.5, top[2] + math.sin(a) * 0.5), M['bark'], seg=8)


def area_C(M):
    z0, z1 = -95, -178
    # side + back walls: tiled base, brick, glass ribbon, green steel
    for sx in (-1, 1):
        xa, xb = (30, 33) if sx > 0 else (-33, -30)
        K.slab((xa, -6, z1), (xb, 26, z0), M['brick'], bevel=0.05)
        K.slab((xa - 0.2 if sx > 0 else xa, 0, z1), (xb if sx > 0 else xb + 0.2, 6, z0), M['tile_w'], bevel=0.02, col=None)
        for k in range(8):
            zz = z0 - 6 - k * 10
            xx = 29.4 if sx > 0 else -29.4
            K.box((1.2, 26, 1.2), (xx, 13, zz), M['green'], bevel=0.2)
            K.box((0.3, 10, 7.6), (xx + 0.4 * sx, 15.5, zz - 5), M['glass'], bevel=0.0, col=None)
    K.slab((-33, -6, z1 - 3), (-3.5, 26, z1), M['brick'], bevel=0.05, col=None)
    K.slab((3.5, -6, z1 - 3), (33, 26, z1), M['brick'], bevel=0.05, col=None)
    K.slab((-33, -6, z0), (33, 0, z0 + 0.1), M['brick'], bevel=0.0, col=None)
    K.col_box((-33, 0, z1 - 3), (-30, 40, z0), cam=0)
    K.col_box((30, 0, z1 - 3), (33, 40, z0), cam=0)
    # glass roof on steel trusses (no shadow from the panes)
    for k in range(9):
        zz = z0 - 1 - k * 10
        K.box((60, 1.0, 0.8), (0, 25.5, zz), M['green'], bevel=0.15, col=None)
        for j in range(7):
            xx = -27 + j * 9
            K.box((0.3, 3.0, 0.3), (xx, 24, zz), M['green'], bevel=0.05, col=None)
    for k in range(2):
        K.box((60, 0.1, 82), (0, 26.2 + k * 0.01, (z0 + z1) / 2), M['glass_roof'], bevel=0.0, col=None, shadow=False)
        break
    # entry walkway
    K.slab((-30, -6, -106), (30, 0, z0), M['concrete'], bevel=0.05)
    K.slab((-30, -0.02, -106.6), (30, 0.12, -105.4), M['sandst'], bevel=0.1, col=None)
    # railings along the walkway edge with gaps at x -6 … 6
    for (a, b) in ((-30, -6), (6, 30)):
        for k in range(int((b - a) / 2) + 1):
            K.cyl(0.12, 4.2, (a + k * 2, 0, -105.8), M['green'], seg=6, col=None)
        K.box((b - a, 0.35, 0.35), ((a + b) / 2, 4.2, -105.8), M['green'], bevel=0.08, col=None)
        K.col_box((a, 0, -106.2), (b, 4.4, -105.4))
    # pool: dark tiled basin + water surface + kill zone
    K.slab((-30, -7, -168), (30, -6, -106), M['tile_pool'], bevel=0.0)
    for (a, b) in ((-30, -29.8), (29.8, 30)):
        K.slab((a, -6, -168), (b, -0.6, -106), M['tile_pool'], bevel=0.0, col=None)
    K.slab((-30, -1.05, -168), (30, -0.95, -106), M['water'], bevel=0.0, col=None)
    K.col_box((-30, -6, -168), (30, -1.15, -106), kill=1, cam=0)
    # ---- stepping section: rocks (flat tops), log (dyn), hippo (dyn)
    stones = [(-4, -109.2, 0.3, 2.2), (4.2, -118.2, 0.5, 2.0), (-3, -126.4, 0.4, 2.0), (-11, -116, 0.2, 2.4), (12, -124, 0.3, 2.0)]
    for i, (x, z, top, r) in enumerate(stones):
        rock((x, top - 3.4, z), (r, 3.4, r * 0.9), M['rock_wet'], seed=120 + i, col=None, flat=0.25, amp=0.15)
        K.col_box((x - r * 0.75, -6, z - r * 0.7), (x + r * 0.75, top, z + r * 0.7))
        K.marker(f'stone_{i}', (x, top, z))
    # floating log (dyn): moves along x in the chapter
    lg = [K.cyl(1.1, 6.4, (0, 0, 0), M['bark'], seg=14, axis='x', col=None),
          K.cyl(1.12, 0.1, (3.2, 0, 0), K.mat('wood_end', 0xc49a6a), seg=14, axis='x', col=None),
          K.cyl(1.12, 0.1, (-3.2, 0, 0), K.mat('wood_end', 0xc49a6a), seg=14, axis='x', col=None),
          K.tube([(1, 0.8, 0.2), (1.6, 1.8, 0.8), (1.9, 2.4, 1.2)], 0.14, M['bark'])]
    for k in range(5):
        lg.append(leaf((1.9, 2.4, 1.2), 1.6, 0.45, k * TAU / 5, 0.3, 0.5, M['leaf2'], segs=4))
    place(lg, (0, -0.85, -122.5), 0, dyn='LOG_1')
    # hippos that surface and dive (dyn): their backs are platforms
    place(hippo(M), (0, -4.6, -113.5), math.pi, dyn='HIPPO_1')
    place(hippo(M), (0, -4.6, -164.0), math.pi * 0.5, dyn='HIPPO_2')
    # a yawning hippo by the wall (decor)
    place(hippo(M, mouth=True, s=1.3), (-22, -3.2, -120), math.pi * 0.35)
    # ---- the island with palms and the keeper's rock ledge
    K.slab((-16, -6, -140), (16, 0.6, -128), M['rock_wet'], bevel=0.4)
    K.slab((-15.6, 0.6, -139.6), (15.6, 0.75, -128.4), M['sand'], bevel=0.3, col=None)
    for i, (x, z) in enumerate(((-12, -131), (-6, -138), (6, -130.5))):
        palm((x, 0.6, z), 15 + i * 2, M, seed=i, lean=(0.08 * (i - 1), 0.06))
    for i in range(6):
        plant((-14 + i * 4.6, 0.7, -139 + (i % 2) * 1.5), 6, 3.0, 0.7, M['leaf2'], seed=200 + i, pitch=(0.4, 1.0))
    # keeper ledge: a fake-rock cliff (x 8 … 16, z -140 … -132), top 4.6
    rock((12, 2.2, -136), (4.6, 2.6, 4.4), M['rock'], seed=140, col=None, flat=0.3, amp=0.12)
    K.col_box((8.2, 0.6, -139.8), (15.8, 4.6, -132.2))
    K.slab((9.5, 4.5, -138.5), (14.5, 4.62, -133.5), M['concrete'], bevel=0.1, col=None)
    K.marker('btn_bridge', (12, 4.62, -136))
    # warning sign: KEEPERS ONLY
    sign_board((8.2, 3, -131.5), 4.4, 1.6, 'KEEPERS\nONLY', 0, M['yellow'], M['black'], m_post=M['iron'], post_h=2.3, size=0.55)
    # drawbridge (dyn): hinged at the island edge z -140, spans to -152 (x -2.5 … 2.5)
    dbp = [K.box((5, 0.5, 12), (0, -0.25, -6), M['wood'], bevel=0.08, col=None)]
    for sx in (-2.4, 2.4):
        dbp.append(K.box((0.25, 0.7, 12), (sx, 0.1, -6), M['green'], bevel=0.05, col=None))
        for k in range(5):
            dbp.append(K.cyl(0.08, 2.4, (sx, 0, -1 - k * 2.5), M['green'], seg=6, col=None))
        dbp.append(K.box((0.2, 0.2, 12), (sx, 2.4, -6), M['green'], bevel=0.05, col=None))
    for k in range(12):
        dbp.append(K.box((5.0, 0.08, 0.08), (0, 0.02, -0.5 - k), M['timber'], bevel=0.0, col=None))
    place(dbp, (0, 0.6, -140), 0, dyn='DRAWBRIDGE')
    # bridge machinery on both banks (chains, winch)
    for sx in (-3.5, 3.5):
        K.box((1.2, 8, 1.2), (sx, 4.6, -139.4), M['green'], bevel=0.2)
        K.cyl(0.9, 1.4, (sx, 8.2, -139.4), M['iron'], seg=16, axis='x', col=None)
    # ---- far bank (x -30 … 30, z -152 … -178), top 0.6
    K.slab((-30, -6, z1), (30, 0.6, -152), M['concrete'], bevel=0.1)
    K.slab((-30, 0.55, -152.6), (30, 0.75, -151.4), M['sandst'], bevel=0.1, col=None)
    for sx in (-3.5, 3.5):
        K.box((1.2, 8, 1.2), (sx, 4.6, -152.6), M['green'], bevel=0.2)
    K.marker('lever_bridge', (5.5, 0.6, -154.5))
    K.box((1.6, 2.0, 1.2), (5.5, 1.6, -155.6), M['iron'], bevel=0.15)
    lv = [K.box((0.4, 0.4, 0.4), (0, 0, 0), M['iron'], bevel=0.08, col=None), K.cyl(0.12, 2.0, (0, 0, 0), M['iron'], seg=8, col=None), K.sphere(0.32, (0, 2.0, 0), M['red'], seg=12)]
    place(lv, (5.5, 2.6, -155.6), 0, dyn='LV_bridge')
    # hidden steps to the photo (only while Eileen notices): from the keeper ledge up the palms
    for k, (x, y, z) in enumerate(((10.5, 6.0, -142.5), (7, 7.3, -145.5), (3.5, 8.6, -147.5))):
        o = K.box((2.4, 0.4, 2.4), (x, y, z), M['leaf2'], bevel=0.15, dyn=f'HID_c{k + 1}', col=None)
    palm((0.5, 0.6, -150.8), 9.0, M, seed=9)
    K.marker('photo2', (0.5, 10.2, -150.0))
    K.slab((-1.0, 9.4, -151.6), (2.0, 9.7, -149.4), M['leaf2'], bevel=0.1)
    # far-bank decor: benches for visitors, info board, plants in tubs
    bench((-18, 0.6, -170), 0, M['wood'], M['iron'], scale=0.7)
    sign_board((18, 7, -176.5), 12, 6, 'HIPPOS\nsleep 16 h a day', 0, M['green'], M['white'], m_post=M['green'], post_h=3.6, size=1.0)
    for (x, z) in ((-26, -158), (26, -158), (-26, -174), (26, -174)):
        K.lathe([(2.2, 0), (2.8, 3.0), (3.0, 3.2), (0, 3.2)], (x, 0.6, z), M['terracotta'], seg=18)
        plant((x, 3.6, z), 7, 4.0, 0.9, M['leaf'], seed=int(x * z) & 255, pitch=(0.6, 1.2))
    # doorway into the aquarium (dark): wall z -178 with a 7 m opening at x -3.5 … 3.5
    K.slab((-3.5, 9, z1 - 3), (3.5, 26, z1), M['brick'], bevel=0.05)
    K.col_box((-33, 0.6, z1 - 3), (-3.5, 26, z1))
    K.col_box((3.5, 0.6, z1 - 3), (33, 26, z1))
    sign_board((0, 11, z1 + 0.3), 12, 2.2, 'AQUARIUM ▸', 0, K.mat('navy', 0x1d2d4f, rough=0.5), M['white'], size=1.0)
    for sx in (-4, 4):
        K.box((1.0, 9.5, 1.0), (sx, 4.75 + 0.6, z1 + 0.3), M['sandst'], bevel=0.15, col=None)
    K.slab((-4, -2, -181), (4, 0.6, -178), M['concrete'], bevel=0.02)
    K.marker('cp_C', (0, 0.1, -100))
    K.marker('cp_C2', (-6, 0.7, -131))
    K.marker('cp_C3', (0, 0.7, -158))


# ====================================================================== AREA D: aquarium & terrarium (escape room 1)
def fish_clown(M):
    p = [blob([('s', (0, 0, 0), (0.28, 0.42, 0.7)), ('s', (0, 0.05, 0.45), (0.22, 0.3, 0.3))], M['clown'], voxel=0.03, smooth=3, ratio=0.5)]
    for z in (0.35, -0.15):
        p.append(K.sphere(1, (0, 0, z), M['eyew'], seg=14, scale=(0.29, 0.44, 0.1)))
    p.append(K.extrude([(-0.0, -0.55), (0.0, -1.05)], 0, 0.1, M['clown']) if False else None)
    tail = leaf((0, 0, -0.62), 0.55, 0.35, math.pi, 0.0, 0.0, M['clown'], segs=3, fold=0.0)
    tail.rotation_euler = (0, math.pi / 2, 0)
    apply_all(tail)
    p.append(tail)
    for sy in (-1, 1):
        f = leaf((0, sy * 0.35, 0.0), 0.4, 0.25, math.pi, sy * 0.9, 0.0, M['black'], segs=3, fold=0.0)
        p.append(f)
    for sx in (-1, 1):
        p.append(K.sphere(0.08, (sx * 0.2, 0.12, 0.52), M['eye'], seg=8))
    return p


def fish_generic(M, body, belly=None, s=1.0):
    p = [blob([('s', (0, 0, 0), (0.25 * s, 0.4 * s, 0.75 * s)), ('s', (0, -0.1 * s, 0.35 * s), (0.22 * s, 0.32 * s, 0.35 * s))], body, voxel=0.03 * s, smooth=3, ratio=0.5)]
    if belly:
        p.append(K.sphere(1, (0, -0.18 * s, 0.1 * s), belly, seg=12, scale=(0.22 * s, 0.25 * s, 0.55 * s)))
    tail = leaf((0, 0, -0.7 * s), 0.55 * s, 0.38 * s, math.pi, 0.0, 0.0, body, segs=3, fold=0.0)
    tail.rotation_euler = (0, math.pi / 2, 0)
    apply_all(tail)
    p.append(tail)
    p.append(leaf((0, 0.35 * s, 0.1 * s), 0.45 * s, 0.2 * s, math.pi, 0.5, 0.0, body, segs=3, fold=0.0))
    for sx in (-1, 1):
        p.append(K.sphere(0.07 * s, (sx * 0.18 * s, 0.08 * s, 0.55 * s), M['eye'], seg=8))
    return p


def seahorse(M):
    pts = []
    for k in range(14):
        t = k / 13
        if t < 0.55:
            pts.append((0, 2.2 - t * 3.2, 0.25 * math.sin(t * 5)))
        else:
            a = (t - 0.55) * 9
            pts.append((0, 0.45 - 0.35 * (1 - math.cos(a)) * 0.9, 0.15 + 0.4 * math.sin(a) * (1 - (t - 0.55))))
    p = [K.tube(pts, 0.28, M['seahorse'], seg=8)]
    p.append(blob([('s', (0, 2.4, 0.2), (0.32, 0.4, 0.4)), ('t', [(0, 2.45, 0.4), (0, 2.38, 1.05)], 0.11)], M['seahorse'], voxel=0.04, smooth=2))
    p.append(K.sphere(0.36, (0, 1.6, 0.15), M['seahorse'], seg=10, scale=(1, 1.4, 1.1)))
    for sx in (-1, 1):
        p.append(K.sphere(0.07, (sx * 0.22, 2.5, 0.38), M['eye'], seg=8))
    p.append(leaf((0, 1.7, -0.25), 0.5, 0.3, math.pi, 0.2, 0.0, M['seahorse'], segs=3, fold=0.0))
    for k in range(5):
        p.append(K.cyl(0.06, 0.25, (0, 2.62, 0.05 - k * 0.12), M['seahorse'], seg=5, r2=0.0, col=None))
    return p


def coral(base, h, m, seed=0, n=5):
    rr = random.Random(seed)
    x, y, z = base
    for k in range(n):
        a = rr.uniform(0, TAU)
        d = rr.uniform(0.2, 0.6) * h
        top = (x + math.cos(a) * d, y + h * rr.uniform(0.6, 1.0), z + math.sin(a) * d)
        mid = (x + math.cos(a) * d * 0.3, y + h * 0.4, z + math.sin(a) * d * 0.3)
        K.tube([(x, y, z), mid, top], 0.12 * h / 2, m, seg=6)
        K.sphere(0.16 * h / 2, top, m, seg=6)
        for j in range(2):
            b = a + rr.uniform(-1.2, 1.2)
            t2 = (top[0] + math.cos(b) * h * 0.25, top[1] + h * 0.2, top[2] + math.sin(b) * h * 0.25)
            K.tube([mid, ((mid[0] + t2[0]) / 2, (mid[1] + t2[1]) / 2 + 0.2, (mid[2] + t2[2]) / 2), t2], 0.08 * h / 2, m, seg=5)
            K.sphere(0.11 * h / 2, t2, m, seg=6) if j == 0 else None


def jelly(M, name):
    p = [K.lathe([(0.0, 0.9), (0.6, 0.85), (1.1, 0.6), (1.3, 0.2), (1.25, 0.0), (0.9, 0.1), (0.0, 0.25)], (0, 0, 0), M['jelly'], seg=20, col=None)]
    p.append(K.lathe([(0.0, 0.7), (0.45, 0.62), (0.5, 0.45), (0.0, 0.4)], (0, 0, 0), M['jelly_core'], seg=12, col=None))
    rr = random.Random(len(name))
    for k in range(9):
        a = TAU * k / 9
        r0 = 1.0
        pts = [(math.cos(a) * r0, 0.05, math.sin(a) * r0)]
        for j in range(1, 5):
            pts.append((math.cos(a) * r0 * (1 - j * 0.1) + rr.uniform(-0.2, 0.2), -j * 0.9, math.sin(a) * r0 * (1 - j * 0.1) + rr.uniform(-0.2, 0.2)))
        p.append(K.tube(pts, 0.04, M['jelly'], seg=4))
    for k in range(4):
        a = TAU * k / 4 + 0.4
        p.append(K.tube([(math.cos(a) * 0.3, 0.1, math.sin(a) * 0.3), (math.cos(a) * 0.5, -1.2, math.sin(a) * 0.4), (math.cos(a) * 0.3, -2.4, math.sin(a) * 0.6)], 0.12, M['jelly_core'], seg=6))
    return p


def gecko(M, s=1.0):
    """Leopard gecko (Nanami's big cousin), facing +z, lying flat. ~3.6 m long at s=1."""
    P = [('s', (0, 0.55 * s, 0), (0.75 * s, 0.45 * s, 1.1 * s)), ('s', (0, 0.62 * s, 1.25 * s), (0.62 * s, 0.42 * s, 0.6 * s)),
         ('t', [(0, 0.5 * s, -0.9 * s), (0, 0.45 * s, -1.6 * s), (0.2 * s, 0.35 * s, -2.2 * s), (0.6 * s, 0.25 * s, -2.6 * s)], 0.42 * s),
         ('s', (0, 0.45 * s, -1.5 * s), (0.5 * s, 0.35 * s, 0.6 * s))]
    for sx in (-1, 1):
        for sz, bend in ((0.65, 0.5), (-0.6, -0.4)):
            P.append(('t', [(sx * 0.6 * s, 0.45 * s, sz * s), (sx * 1.05 * s, 0.35 * s, (sz + bend * 0.3) * s), (sx * 1.15 * s, 0.1 * s, (sz + bend * 0.6) * s)], 0.17 * s))
        P.append(('s', (sx * 0.32 * s, 0.86 * s, 1.35 * s), (0.22 * s, 0.2 * s, 0.24 * s)))
    body = blob(P, M['gecko'], voxel=0.035 * s, smooth=5, ratio=0.4)
    p = [body]
    for sx in (-1, 1):
        p.append(K.sphere(0.2 * s, (sx * 0.4 * s, 0.9 * s, 1.42 * s), M['eye'], seg=12))
        p.append(K.sphere(0.06 * s, (sx * 0.45 * s, 0.98 * s, 1.55 * s), M['eyew'], seg=6))
        for sz, bend in ((0.65, 0.5), (-0.6, -0.4)):
            fx, fz = sx * 1.15 * s, (sz + bend * 0.6) * s
            for t in range(4):
                a = (t - 1.5) * 0.45 + (0 if sx > 0 else math.pi) + (0.3 if sz > 0 else -0.3) * sx
                p.append(K.tube([(fx, 0.08 * s, fz), (fx + math.cos(a) * 0.32 * s, 0.05 * s, fz + math.sin(a) * 0.32 * s)], 0.05 * s, M['gecko'], seg=5))
    p.append(K.tube([(-0.3 * s, 0.6 * s, 1.82 * s), (0, 0.55 * s, 1.88 * s), (0.3 * s, 0.6 * s, 1.82 * s)], 0.025 * s, M['black']))
    return p


def tank(M, side, zc, kind, number, label):
    """A wall tank on the left (side=-1) or right (side=1) wall, glass at x = side*24, centred at zc."""
    gx = side * 24
    back = side * 31
    w = 13.0
    za, zb = zc - w / 2, zc + w / 2
    # cavity: sand floor, back glow wall, ceiling
    K.slab((min(gx, back), 0.6, za), (max(gx, back), 2.2, zb), M['sand'] if kind != 'gecko' else M['sand'], bevel=0.0, col=None)
    glow = M['tank_glow'] if kind != 'gecko' else M['terra_glow']
    K.slab((back - 0.2 * side if side > 0 else back, 2.2, za), (back if side > 0 else back + 0.2, 15, zb), glow, bevel=0.0, col=None)
    for zz in (za - 0.2, zb):
        K.slab((min(gx, back), 0.6, zz), (max(gx, back), 15, zz + 0.2), M['tank_side'], bevel=0.0, col=None)
    K.slab((min(gx, back), 15, za), (max(gx, back), 15.4, zb), M['tank_side'], bevel=0.0, col=None)
    K.slab((min(gx, back) + 1, 14.6, za + 1), (max(gx, back) - 1, 15.0, zb - 1), M['glow_cool'] if kind != 'gecko' else M['glow'], bevel=0.0, col=None)
    # glass + chunky frame
    K.slab((gx - 0.08, 2.2, za), (gx + 0.08, 15, zb), M['glass'] if kind != 'gecko' else M['glass'], bevel=0.0, col=None)
    fx = gx - side * 0.3
    for (a, b) in (((za - 0.8, 1.6), (zb + 0.8, 2.4)), ((za - 0.8, 14.8), (zb + 0.8, 15.8))):
        K.slab((fx - 0.4, a[1], a[0]), (fx + 0.4, b[1], b[0]), M['tank_frame'], bevel=0.12, col=None)
    for zz in (za - 0.4, zb + 0.4):
        K.slab((fx - 0.4, 1.6, zz - 0.4), (fx + 0.4, 15.8, zz + 0.4), M['tank_frame'], bevel=0.12, col=None)
    cx = (gx + back) / 2
    rr = random.Random(number * 7)
    # contents
    if kind == 'gecko':
        rock((cx + side * 1.0, 2.2, zc - 2), (3.4, 1.6, 3.0), M['rock'], seed=301, col=None, flat=0.3, amp=0.15)
        g = place(gecko(M, 1.0), (cx - side * 0.2, 3.3, zc - 2.3), -side * math.pi / 2 + 0.5 * side, scale=1.7, name='gecko')
        K.lathe([(2.0, 0), (2.2, 0.6), (1.8, 0.7), (0, 0.4)], (cx + side * 1.5, 2.2, zc + 4.2), M['terracotta'], seg=16, col=None)
        K.cyl(1.7, 0.1, (cx + side * 1.5, 2.6, zc + 4.2), M['water'], seg=16, col=None)
        # hide cave (half log) + a heat lamp
        K.cyl(1.6, 3.4, (cx + side * 1.2, 2.2, zc + 1.2), M['bark'], seg=12, axis='z', col=None)
        K.lathe([(0.0, 0), (1.4, 0.0), (1.6, 0.6), (1.2, 1.6), (0, 1.8)], (cx, 13.4, zc), M['iron'], seg=16, col=None)
        K.sphere(0.7, (cx, 13.3, zc), M['glow'], seg=12)
        for k in range(5):
            plant((cx + rr.uniform(-2, 2), 2.2, zc + rr.uniform(-5, 5)), 5, 1.6, 0.18, M['succulent'], seed=310 + k, pitch=(0.8, 1.3), droop=0.2)
        # mealworm snack bowl
        K.lathe([(1.0, 0), (1.2, 0.5), (0, 0.3)], (cx - side * 1.6, 2.2, zc - 5.4), M['white'], seg=12, col=None)
    else:
        for k in range(6):
            rock((cx + rr.uniform(-2.5, 2.5), 2.4, zc + rr.uniform(-5, 5)), (rr.uniform(0.8, 1.8), rr.uniform(0.6, 1.6), rr.uniform(0.8, 1.6)), M['rock'], seed=320 + number * 10 + k, col=None)
        for k in range(3):
            coral((cx + rr.uniform(-2.5, 2.5), 2.2, zc + rr.uniform(-5.5, 5.5)), rr.uniform(1.8, 3.2), [M['coral_p'], M['coral_o'], M['coral_v']][k % 3], seed=number * 13 + k)
        for k in range(6):
            a = rr.uniform(0, TAU)
            K.sphere(rr.uniform(0.08, 0.2), (cx + rr.uniform(-2, 2), rr.uniform(4, 14), zc + rr.uniform(-5, 5)), M['bubble'], seg=8)
        sea = []
        for k in range(3 if kind != 'turtle' else 1):
            y = rr.uniform(5, 12)
            z = zc + rr.uniform(-4, 4)
            x = cx + rr.uniform(-1.5, 1.5)
            yaw = rr.choice([0, math.pi]) + rr.uniform(-0.4, 0.4)
            if kind == 'clown':
                o = place(fish_clown(M), (x, y, z), yaw, scale=1.6)
            elif kind == 'seahorse':
                o = place(seahorse(M), (x, y - 1.5, z), yaw + math.pi / 2, scale=1.2)
            elif kind == 'piranha':
                o = place(fish_generic(M, M['piranha'], M['red']), (x, y, z), yaw, scale=1.7)
            elif kind == 'reef':
                o = place(fish_generic(M, [M['coral_v'], M['yellow'], M['tank_glow2']][k % 3]), (x, y, z), yaw, scale=1.2)
            elif kind == 'turtle':
                tp = [K.lathe([(2.2, 0), (2.1, 0.4), (1.6, 1.1), (0.8, 1.45), (0, 1.5)], (0, 0, 0), M['turtle_shell'], seg=10, col=None)]
                tp.append(blob([('s', (0, 0.2, 2.6), (0.6, 0.55, 0.75)), ('s', (0, 0, 0), (2.0, 0.4, 2.3))], M['turtle_skin'], voxel=0.08, smooth=3))
                for sx in (-1, 1):
                    tp.append(leaf((sx * 1.6, 0.1, 1.0), 2.4, 0.7, sx * 1.9, -0.1, 0.1, M['turtle_skin'], segs=4, fold=0.0))
                    tp.append(leaf((sx * 1.4, 0.1, -1.4), 1.2, 0.45, sx * 2.4, -0.1, 0.1, M['turtle_skin'], segs=3, fold=0.0))
                    tp.append(K.sphere(0.12, (sx * 0.35, 0.4, 3.1), M['eye'], seg=8))
                o = place(tp, (x, 8, zc), side * math.pi / 2 + 0.3)
            K._statics.remove(o) if False else None
    # plaque: species name + scratched number plate; the number itself is hidden (Notice)
    px = gx - side * 0.75
    plate_yaw = -side * math.pi / 2
    sign_board((px, 1.35, zc - 2.5), 6.2, 1.1, label, plate_yaw, M['navy'], M['white'], size=0.55, depth=0.2)
    sign_board((px, 1.35, zc + 2.6), 2.2, 1.1, '', plate_yaw, M['brass'], M['brass'], depth=0.2)
    for k in range(4):
        K.box((0.04, 0.06, 1.6), (px - side * 0.12, 1.1 + k * 0.15, zc + 2.6 + (k - 1.5) * 0.1), M['scratch'], bevel=0.0, col=None).rotation_euler = (0.5 - k * 0.3, 0, 0)
    t = K.text(str(number), (0, 0, 0), 0.9, M['hint_glow'], depth=0.1, dyn=f'NUM_{kind}')
    t.rotation_euler = (math.pi / 2, 0, plate_yaw)
    t.location = K.B((px - side * 0.3, 1.38, zc + 2.6))
    apply_all(t)
    K.marker(f'num_{kind}', (px - side * 0.3, 1.38, zc + 2.6))


def area_D(M):
    z0, z1 = -181, -250
    Y = 0.6
    K.slab((-27, -2, z1 - 3), (27, Y, z0), M['floor_dark'], bevel=0.02)
    # walls with tank openings
    for side in (-1, 1):
        xa, xb = (24, 33) if side > 0 else (-33, -24)
        # solid parts between tanks
        for (za, zb) in ((z0, -185.3), (-198.7, -204.3), (-217.7, -223.3), (-236.7, z1)):
            K.slab((xa, Y, za) if side > 0 else (xa, Y, za), (xb, 19, zb), M['wall_navy'], bevel=0.02)
        K.slab((xa, Y, z1), (xb, 1.6, z0), M['wall_navy'], bevel=0.02, col=None)
        K.slab((xa, 15.8, z1), (xb, 19, z0), M['wall_navy'], bevel=0.02, col=None)
        K.col_box((24 if side > 0 else -33, Y, z1), (33 if side > 0 else -24, 30, z0), cam=0)
    K.slab((-33, 18.6, z1 - 3), (33, 20.6, z0), M['concrete_dark'], bevel=0.05, col=None)
    # ceiling details: pipes, lamps
    for k in range(6):
        zz = z0 - 6 - k * 11
        K.cyl(0.4, 48, (0, 18.0, zz), M['iron'], seg=8, axis='x', col=None)
    for k in range(3):
        K.tube([(-23, 17.2, z0 - 2), (-23, 17.2, z1 + 2)], 0.5, M['iron'])
        break
    # back wall with the staff door (dyn) and the code lock
    K.slab((-27, Y, z1 - 3), (-3.5, 19, z1), M['wall_navy'], bevel=0.02)
    K.slab((3.5, Y, z1 - 3), (27, 19, z1), M['wall_navy'], bevel=0.02)
    K.slab((-3.5, 10, z1 - 3), (3.5, 19, z1), M['wall_navy'], bevel=0.02)
    for sx in (-4.0, 4.0):
        K.box((1.0, 10, 0.6), (sx, Y + 5, z1 + 0.2), M['yellow'], bevel=0.1, col=None)
    K.box((9.0, 1.0, 0.6), (0, 10.4, z1 + 0.2), M['yellow'], bevel=0.1, col=None)
    dp = [K.box((7, 9.4, 0.6), (0, 4.7, 0), M['door_grey'], bevel=0.1, col=None),
          K.box((5.2, 1.2, 0.1), (0, 7.6, 0.33), M['white'], bevel=0.02, col=None),
          K.text('STAFF ONLY', (0, 7.6, 0.4), 0.55, M['red'], depth=0.04),
          K.cyl(0.25, 1.4, (2.6, 4.6, 0.5), M['iron'], seg=10, axis='x', col=None)]
    place(dp, (0, Y, z1 - 1.2), 0, dyn='DOOR_staff')
    # keypad box with a lock
    K.box((1.6, 2.4, 0.6), (5.6, Y + 4.4, z1 + 0.3), M['iron'], bevel=0.15, col=None)
    for r in range(4):
        for c in range(3):
            K.box((0.32, 0.32, 0.12), (5.2 + c * 0.4, Y + 3.7 + r * 0.42, z1 + 0.65), M['white'], bevel=0.04, col=None)
    K.box((1.1, 0.4, 0.1), (5.6, Y + 5.35, z1 + 0.62), M['tank_glow2'], bevel=0.02, col=None)
    K.marker('lock_staff', (5.6, Y, z1 + 1.6))
    # the whiteboard (clue) with the toppled shelf of fish-food tins in front (breakable)
    wx = -12
    K.box((10, 6.2, 0.3), (wx, Y + 6.5, z1 + 0.2), M['white'], bevel=0.1, col=None)
    K.box((10.4, 6.6, 0.2), (wx, Y + 6.5, z1 + 0.08), M['iron'], bevel=0.05, col=None)
    K.text('STAFF DOOR CODE', (wx, Y + 8.8, z1 + 0.4), 0.6, M['red'], depth=0.03)
    K.text('tank numbers of:', (wx, Y + 7.8, z1 + 0.4), 0.42, M['marker_blue'], depth=0.03)
    K.text('CLOWNFISH · SEAHORSES · GECKO', (wx, Y + 6.8, z1 + 0.4), 0.48, M['marker_blue'], depth=0.03)
    K.text('(numbers worn off again —', (wx, Y + 5.6, z1 + 0.4), 0.36, M['black'], depth=0.03)
    K.text('look closely!)  - Dirk', (wx, Y + 4.9, z1 + 0.4), 0.36, M['black'], depth=0.03)
    K.tube([(wx - 3.5, Y + 4.3, z1 + 0.4), (wx - 1, Y + 4.1, z1 + 0.4), (wx + 2.5, Y + 4.3, z1 + 0.4)], 0.04, M['red'])
    K.box((8, 0.3, 0.8), (wx, Y + 3.2, z1 + 0.5), M['iron'], bevel=0.05, col=None)
    for k, mm in enumerate((M['red'], M['marker_blue'], M['black'])):
        K.cyl(0.12, 1.0, (wx - 2 + k * 0.6, Y + 3.42, z1 + 0.5), mm, seg=8, axis='x', col=None)
    sh = [K.box((10, 0.5, 2.4), (0, 0, 0), M['iron'], bevel=0.05, col=None)]
    for k in range(3):
        sh.append(K.box((10, 0.3, 2.4), (0, 2.6 + k * 2.6, 0), M['iron'], bevel=0.05, col=None))
    for sx in (-4.9, 4.9):
        for sz in (-1.1, 1.1):
            sh.append(K.box((0.2, 8.6, 0.2), (sx, 4.0, sz), M['iron'], bevel=0.02, col=None))
    rr = random.Random(77)
    for k in range(10):
        sx = -4 + (k % 5) * 2
        sy = 0.25 + (k // 5) * 2.6 + 0.15
        sh.append(K.cyl(0.7, 1.6, (sx + rr.uniform(-0.2, 0.2), sy, rr.uniform(-0.4, 0.4)), [M['red'], M['tin'], M['yellow']][k % 3], seg=14, col=None))
        sh.append(K.text('FISH FOOD', (sx, sy + 0.8, 0.72), 0.18, M['white'], depth=0.02))
    o = place(sh, (0, 0, 0))
    o.rotation_euler = (math.radians(-20), 0, 0)
    apply_all(o)
    K._statics.remove(o)
    o.location = K.B((wx, Y + 1.6, z1 + 3.4))
    o.name = 'BRK_shelf'
    o['dyn'] = 1
    for k in range(4):
        K.cyl(0.7, 1.6, (wx - 3 + k * 2.1, Y + 0.7, z1 + 5.6 + (k % 2)), [M['red'], M['tin'], M['yellow']][k % 3], seg=14, axis='x', col=None)
    # tanks
    tank(M, 1, -192, 'clown', 4, 'CLOWNFISH')
    tank(M, -1, -192, 'seahorse', 7, 'SEAHORSES')
    tank(M, 1, -211, 'piranha', 1, 'PIRANHAS')
    tank(M, -1, -211, 'turtle', 5, 'SEA TURTLE')
    tank(M, 1, -230, 'reef', 8, 'CORAL REEF')
    tank(M, -1, -230, 'gecko', 2, 'LEOPARD GECKO')
    # the jellyfish column in the middle
    jc = (0, Y, -214)
    K.lathe([(5.4, 0), (5.4, 1.6), (5.0, 1.8), (0, 1.8)], jc, M['tank_frame'], seg=32)
    K.lathe([(4.6, 1.8), (4.6, 16.6), (0, 16.6)], jc, M['jelly_water'], seg=32, col=None)
    K.lathe([(4.7, 1.8), (4.7, 16.6)], jc, M['glass'], seg=32, col=None, cap=False)
    K.lathe([(5.4, 16.6), (5.4, 18.1), (0, 18.1)], jc, M['tank_frame'], seg=32, col=None)
    for k in range(5):
        a = k * TAU / 5
        place(jelly(M, f'J{k}'), (math.cos(a) * 2.4, Y + 6 + k * 1.9, -214 + math.sin(a) * 2.4), a, dyn=f'JELLY_{k + 1}')
    K.col_cyl((0, Y, -214), 5.4, 18)
    sign_board((0, Y + 1.0, -208.2), 5.6, 1.0, 'MOON JELLIES', 0, M['navy'], M['white'], size=0.5, depth=0.2)
    # visitor stanchions with velvet ropes, benches, floor decals
    posts = [(-8, -188), (-8, -198), (8, -188), (8, -198), (-8, -228), (-8, -238), (8, -228), (8, -238)]
    for (x, z) in posts:
        K.lathe([(0.9, 0), (0.9, 0.2), (0.25, 0.4), (0.2, 3.4), (0.35, 3.6), (0.0, 3.9)], (x, Y, z), M['brass'], seg=14)
    for (a, b) in ((0, 1), (2, 3), (4, 5), (6, 7)):
        pa, pb = posts[a], posts[b]
        K.tube([(pa[0], Y + 3.3, pa[1]), (pa[0], Y + 2.4, (pa[1] + pb[1]) / 2), (pb[0], Y + 3.3, pb[1])], 0.16, M['velvet'])
    bench((0, Y, -232), 0, M['wood'], M['iron'], scale=0.6)
    for k in range(5):
        x = -14 + k * 7
        K.cyl(1.2, 0.03, (x, Y + 0.01, -205 - (k % 2) * 3), M['tank_glow2'], seg=6, col=None)
    # rope barriers stop nothing gameplay-wise; the aquarium is about the code
    K.marker('cp_D', (0, Y + 0.1, -184))
    K.marker('shelf', (wx, Y, z1 + 3.4))


# ====================================================================== AREA E: rainforest house
def monkey(M):
    """Escaped capuchin-ish monkey template (~1.2 m), holding a banana. Faces +z, origin at its feet."""
    P = [('s', (0, 0.62, 0), (0.3, 0.36, 0.26)), ('s', (0, 1.05, 0.05), (0.27, 0.25, 0.25))]
    for sx in (-1, 1):
        P.append(('t', [(sx * 0.2, 0.85, 0.0), (sx * 0.42, 0.6, 0.15), (sx * 0.45, 0.35, 0.3)], 0.07))
        P.append(('t', [(sx * 0.14, 0.35, 0.0), (sx * 0.2, 0.15, 0.08), (sx * 0.2, 0.03, 0.12)], 0.09))
    P.append(('t', [(0, 0.4, -0.2), (0, 0.3, -0.55), (0, 0.6, -0.8), (0, 0.95, -0.7), (0.0, 1.0, -0.5)], 0.05))
    body = blob(P, M['fur'], voxel=0.03, smooth=4, ratio=0.4)
    p = [body]
    p.append(K.sphere(0.2, (0, 1.02, 0.2), M['face'], seg=14, scale=(1.0, 0.85, 0.6)))
    p.append(K.sphere(0.13, (0, 0.95, 0.3), M['face'], seg=10, scale=(1.0, 0.7, 0.7)))
    for sx in (-1, 1):
        p.append(K.sphere(0.13, (sx * 0.28, 1.1, 0.02), M['face'], seg=10, scale=(0.5, 1, 1)))
        p.append(K.sphere(0.055, (sx * 0.08, 1.08, 0.31), M['eyew'], seg=8))
        p.append(K.sphere(0.035, (sx * 0.085, 1.085, 0.35), M['eye'], seg=6))
    p.append(K.tube([(-0.06, 0.92, 0.37), (0, 0.9, 0.39), (0.06, 0.92, 0.37)], 0.012, M['black']))
    p.append(K.tube([(0.45, 0.32, 0.3), (0.55, 0.45, 0.45), (0.5, 0.62, 0.55)], 0.07, M['yellow'], seg=6))
    p.append(K.tube([(-0.12, 1.28, 0.0), (0.0, 1.32, 0.04), (0.12, 1.28, 0.0)], 0.04, M['fur']))
    return place(p, (0, -200, 6), 0, dyn='EN_monkey')


def capybara(M, pos, yaw):
    P = [('s', (0, 1.0, 0), (0.85, 0.75, 1.3)), ('s', (0, 1.35, 1.25), (0.5, 0.55, 0.7)), ('s', (0, 1.2, 1.75), (0.42, 0.42, 0.45))]
    for sx in (-1, 1):
        for sz in (-0.7, 0.7):
            P.append(('t', [(sx * 0.5, 0.6, sz), (sx * 0.5, 0.05, sz + 0.05)], 0.2))
    p = [blob(P, M['capy'], voxel=0.05, smooth=4, ratio=0.4)]
    for sx in (-1, 1):
        p.append(K.sphere(0.07, (sx * 0.33, 1.6, 1.6), M['eye'], seg=8))
        p.append(K.sphere(0.13, (sx * 0.3, 1.88, 1.2), M['capy'], seg=8, scale=(1, 0.8, 0.5)))
    p.append(K.lathe([(0.25, 0), (0.28, 0.1), (0.0, 0.3)], (0, 2.0, 1.15), K.mat('orange_fruit', 0xf09a2a, rough=0.5), seg=12, col=None))
    return place(p, pos, yaw, scale=1.6)


def big_leaf_pad(M, x, y, z, w, d, yaw=0.0, stem_from=None):
    """A giant leaf you can stand on (one-way collider), with a stem down to its plant."""
    L = max(w, d) * 1.25
    lf = leaf((x - math.sin(yaw) * L * 0.5, y + 0.15, z - math.cos(yaw) * L * 0.5), L, min(w, d) * 0.62, yaw, 0.0, 0.05, M['leaf_big'], segs=8, fold=0.08)
    K.tube([stem_from or (x, -2, z), (x, y - 1.2, z - 0.5), (x - math.sin(yaw) * L * 0.45, y + 0.05, z - math.cos(yaw) * L * 0.45)], 0.16, M['leaf2'], seg=6)
    K.col_box((x - w / 2, y - 0.3, z - d / 2), (x + w / 2, y, z + d / 2), oneWay=1)


def area_E(M):
    z0, z1 = -253, -342
    Y = 0.6
    # corridor from the staff door (z -250 … -253) and the hall walls
    K.slab((-4, -2, z0), (4, Y, -250), M['concrete'], bevel=0.02)
    for side in (-1, 1):
        xa, xb = (30, 33) if side > 0 else (-33, -30)
        K.slab((xa, -6, z1), (xb, 6, z0), M['rock'], bevel=0.05, col=None)
        for k in range(10):
            zz = z0 - 4 - k * 9.5
            xx = 29.4 * side
            K.box((1.0, 40, 1.0), (xx, 20, zz), M['green'], bevel=0.15, col=None)
        K.box((0.3, 34, 88), (30.6 * side, 23, (z0 + z1) / 2), M['glass'], bevel=0.0, col=None, shadow=False)
        K.col_box((xa, -6, z1), (xb, 50, z0), cam=0)
    K.slab((-33, -6, z0 - 0.1), (-4, 40, z0 + 3), M['green_glass'], bevel=0.05, col=None)
    K.slab((4, -6, z0 - 0.1), (33, 40, z0 + 3), M['green_glass'], bevel=0.05, col=None)
    K.slab((-4, 9.6, z0), (4, 40, z0 + 3), M['green_glass'], bevel=0.05, col=None)
    K.col_box((-33, -6, z0), (-4, 50, z0 + 3))
    K.col_box((4, -6, z0), (33, 50, z0 + 3))
    # vaulted glass roof: arched ribs
    for k in range(10):
        zz = z0 - 4 - k * 9.5
        pts = [(-30, 40, zz), (-18, 47, zz), (0, 50, zz), (18, 47, zz), (30, 40, zz)]
        K.tube(pts, 0.5, M['green'])
    K.box((60, 0.1, 90), (0, 48, (z0 + z1) / 2), M['glass_roof'], bevel=0.0, col=None, shadow=False)
    # river + kill zone + river bed
    K.slab((-30, -7, z1), (30, -6, z0), M['rock_wet'], bevel=0.0)
    K.slab((-30, -0.85, z1), (30, -0.75, z0), M['river'], bevel=0.0, col=None)
    K.col_box((-30, -6, z1), (30, -1.0, z0), kill=1, cam=0)
    # entry boardwalk with railings
    K.slab((-8, -6, -262), (8, Y, z0), M['wood'], bevel=0.05)
    for sx in (-8, 8):
        for k in range(5):
            K.cyl(0.18, 3.6, (sx, Y, z0 - 1 - k * 2), M['timber'], seg=8, col=None)
        K.tube([(sx, Y + 3.4, z0 - 0.5), (sx, Y + 3.0, -257.5), (sx, Y + 3.4, -261.5)], 0.14, M['twine'])
        K.col_box((sx - 0.3, Y, -262), (sx + 0.3, Y + 3.6, z0))
    sign_board((-5, 6, -256), 6.6, 2.6, 'RAINFOREST\nHOUSE', math.pi / 2, M['wood'], M['white'], m_post=M['timber'], post_h=3, size=0.8)
    # giant fallen trunk bridge (top 1.4)
    K.cyl(1.5, 12, (0, -0.1, -268), M['bark'], seg=16, axis='z', col=None)
    K.col_box((-1.1, -6, -274), (1.1, 1.4, -262))
    K.cyl(1.52, 0.2, (0, -0.1, -274), K.mat('wood_end', 0xc49a6a), seg=16, axis='z', col=None)
    for k in range(6):
        K.sphere(0.5, (math.sin(k) * 0.9, 1.1, -264 - k * 1.7), M['moss'], seg=8, scale=(1.4, 0.5, 1.2))
    # leaf pads climbing towards the mist rock
    pads = [(-4, 2.6, -277, 4.2, 3.6, 0.3), (-9.5, 3.8, -280.5, 4.2, 3.6, -0.6), (-6.5, 5.0, -285.5, 4.2, 3.6, 2.6), (-1.0, 6.2, -287.5, 4.2, 3.6, 1.6)]
    for (x, y, z, w, d, yw) in pads:
        big_leaf_pad(M, x, y, z, w, d, yw)
    # mist rock (top 6.2) with a mist vent
    rock((5.5, 2.4, -288), (4.0, 3.8, 4.0), M['rock'], seed=501, col=None, flat=0.2, amp=0.15)
    K.col_box((2.2, -6, -291.4), (8.8, 6.2, -284.6))
    K.lathe([(1.8, 0), (1.9, 0.6), (1.4, 0.8), (1.4, 0.4), (0, 0.4)], (5.5, 6.2, -288), M['iron'], seg=16, col=None)
    K.cyl(1.3, 0.05, (5.5, 6.75, -288), M['black'], seg=16, col=None)
    K.marker('fan_mist', (5.5, 6.2, -288))
    # canopy walkway (top 14): two plank bridges with rope rails, a basket ferry between them
    for (za, zb) in ((-291, -304), (-311, -325)):
        K.slab((3, 13.6, zb), (9, 14.0, za), M['wood'], bevel=0.05, col=None)
        K.col_box((3, 13.4, zb), (9, 14.0, za))
        for k in range(int((za - zb) / 1.0)):
            K.box((6.2, 0.12, 0.2), (6, 14.05, zb + 0.5 + k), M['timber'], bevel=0.0, col=None)
        for sx in (3.2, 8.8):
            K.tube([(sx, 16.6, za), (sx, 15.6, (za + zb) / 2), (sx, 16.6, zb)], 0.12, M['twine'])
            for k in range(4):
                zz = za - (za - zb) * k / 3
                K.tube([(sx, 14, zz), (sx, 16.6 - 1.0 * math.sin(math.pi * k / 3), zz)], 0.06, M['twine'])
        if za == -291:
            K.col_box((2.6, 14, -298), (3.2, 16.4, za), cam=0)
            K.col_box((2.6, 14, zb), (3.2, 16.4, -301), cam=0)
        else:
            K.col_box((2.6, 14, zb), (3.2, 16.4, za), cam=0)
        K.col_box((8.8, 14, zb), (9.4, 16.4, za), cam=0)
    # hanging basket (dyn): ferries between z -305 and -310
    bk = [K.lathe([(0, 0), (1.6, 0.0), (1.9, 0.9), (1.95, 1.0), (0, 1.0)], (0, -1.0, 0), M['wicker'], seg=16, col=None)]
    for k in range(4):
        a = k * TAU / 4 + 0.785
        bk.append(K.tube([(math.cos(a) * 1.8, 0, math.sin(a) * 1.8), (0, 5, 0)], 0.05, M['twine'], seg=4))
    bk.append(K.torus(0.4, 0.1, (0, 5.2, 0), M['iron'], seg=12, seg2=6, axis='z'))
    place(bk, (6, 14.0, -307.5), 0, dyn='BASKET')
    K.tube([(6, 19.3, -300), (6, 19.3, -316)], 0.08, M['iron'])
    # giant trunks rising to the roof, lianas everywhere
    for (x, z, r) in ((-18, -270, 3.2), (16, -300, 2.6), (-14, -318, 3.0), (20, -332, 2.4), (-24, -296, 2.0)):
        K.lathe([(r * 1.8, 0), (r * 1.2, 1.5), (r, 8), (r * 0.9, 30), (r * 0.7, 46)], (x, -6, z), M['bark'], seg=14)
        for k in range(3):
            a = k * 2.1 + x
            K.tube([(x + math.cos(a) * r, 40, z + math.sin(a) * r), (x + math.cos(a) * (r + 3), 24, z + math.sin(a) * (r + 3)), (x + math.cos(a) * (r + 1), 10, z + math.sin(a) * (r + 1)), (x + math.cos(a) * (r + 2), 2 + k, z + math.sin(a) * (r + 2))], 0.22, M['liana'], seg=6)
        for k in range(4):
            plant((x, 18 + k * 6, z), 5, 6.0, 1.6, M['leaf_big'], seed=int(abs(x * 7 + z + k)), pitch=(-0.1, 0.5), droop=0.8)
    # undergrowth on the banks: banana plants, monstera, ferns, orchids
    rr = random.Random(55)
    for k in range(22):
        side = -1 if k % 2 else 1
        x = side * rr.uniform(14, 28)
        z = rr.uniform(z1 + 4, z0 - 6)
        rock((x, -1.5, z), (rr.uniform(3, 5), 3.0, rr.uniform(3, 5)), M['moss'], seed=600 + k, col=None, amp=0.2)
        plant((x, 1.2, z), 6, rr.uniform(5, 8), rr.uniform(1.4, 2.2), M['leaf_big'] if k % 3 else M['leaf2'], seed=700 + k, pitch=(0.3, 0.9), droop=0.7)
        if k % 4 == 0:
            for j in range(3):
                fx, fz = x + rr.uniform(-2, 2), z + rr.uniform(-2, 2)
                K.tube([(fx, 1.0, fz), (fx, 3.5, fz + 0.4)], 0.06, M['leaf2'], seg=5)
                for q in range(5):
                    leaf((fx, 3.5, fz + 0.4), 0.7, 0.35, q * TAU / 5, 0.3, 0.3, M['orchid'], segs=3)
    # dense jungle walls along the glass, hanging lianas from the roof
    rj = random.Random(31)
    for side in (-1, 1):
        for k in range(9):
            z = z0 - 4 - k * 10 + rj.uniform(-2, 2)
            cy = rj.uniform(5, 14)
            blob([('s', (side * 27, cy, z), (5, 6, 6)), ('s', (side * 25, cy + 6, z - 3), (4, 4, 4)), ('s', (side * 26, cy - 4, z + 3), (4, 4, 5))], M['leaf' if k % 2 else 'hedge'], voxel=0.9, smooth=2, ratio=0.3)
            plant((side * 23, 1.0, z + 4), 7, 7.0, 1.8, M['leaf_big'], seed=900 + k * 3 + side, pitch=(0.2, 0.8), droop=0.8)
    for k in range(26):
        x, z = rj.uniform(-26, 26), rj.uniform(z1 + 4, z0 - 4)
        if 1 < x < 11 and -326 < z < -289:
            continue
        bot = rj.uniform(10, 30)
        K.tube([(x, 47, z), (x + rj.uniform(-2, 2), (47 + bot) / 2, z + rj.uniform(-2, 2)), (x + rj.uniform(-1, 1), bot, z)], 0.14, M['liana'], seg=5)
        for q in range(3):
            leaf((x, bot + q * 2.5, z), 1.6, 0.6, rj.uniform(0, TAU), -0.2, 0.4, M['leaf2'], segs=3)
    # waterfall at the back left
    rock((-22, 6, -338), (8, 14, 4), M['moss'], seed=801, col=None, amp=0.2)
    K.slab((-25, -1, -336.4), (-19, 16, -336.2), M['waterfall'], bevel=0.0, col=None)
    K.cyl(4, 0.2, (-22, -0.8, -334), M['foam'], seg=16, col=None)
    # capybara cameo on a rock by the entry
    rock((-14, -1.0, -262), (4.0, 2.6, 3.2), M['moss'], seed=802, col=None, flat=0.25, amp=0.12)
    capybara(M, (-14, 1.0, -262), 0.6)
    K.marker('capybara', (-14, 1.0, -262))
    # the side route: leaf, second mist vent, giant flower with the photo
    big_leaf_pad(M, -1.0, 14.0, -299.5, 4.0, 3.6, -1.6, stem_from=(-8, -2, -306))
    K.marker('fan_flower', (-6, 10, -299))
    fl = (-6.5, 21.0, -292.0)
    K.tube([(-6.5, -2, -292), (-7, 8, -293), (-6.5, 20.6, -292)], 0.6, M['leaf2'], seg=8)
    K.lathe([(0.0, 0), (1.2, 0.2), (2.6, 0.5), (3.2, 0.7), (3.0, 0.9), (0.0, 0.5)], (fl[0], fl[1] - 0.6, fl[2]), M['rafflesia'], seg=24, col=None)
    for k in range(6):
        leaf((fl[0], fl[1] - 0.2, fl[2]), 4.0, 1.4, k * TAU / 6, 0.15, 0.25, M['rafflesia'], segs=5, fold=0.1)
    K.col_box((fl[0] - 2.8, fl[1] - 1.0, fl[2] - 2.8), (fl[0] + 2.8, fl[1], fl[2] + 2.8), oneWay=1)
    K.marker('photo3', (fl[0], fl[1] + 1.0, fl[2]))
    # exit boardwalk and the doorway out to the penguin rocks
    K.slab((-8, -6, z1), (8, Y, -332), M['wood'], bevel=0.05)
    K.slab((-33, -6, z1 - 3), (-4, 40, z1), M['green_glass'], bevel=0.05)
    K.slab((4, -6, z1 - 3), (33, 40, z1), M['green_glass'], bevel=0.05)
    K.slab((-4, 9.6, z1 - 3), (4, 40, z1), M['green_glass'], bevel=0.05)
    sign_board((0, 11.4, z1 + 0.4), 9, 1.8, 'PENGUIN BAY ▸', 0, M['green'], M['white'], size=0.9)
    K.slab((-4, -2, z1 - 3), (4, Y, z1), M['wood'], bevel=0.02)
    K.marker('zip_start', (6, 16.2, -323.5))
    K.marker('zip_end', (0, 3.0, -336))
    K.marker('cp_E', (0, Y + 0.1, -256))
    K.marker('cp_E2', (5.5, 6.3, -288))
    K.marker('cp_E3', (6, 14.1, -313))
    K.marker('cp_E4', (0, Y + 0.1, -336))


# ====================================================================== AREA F: penguin rocks + keeper's shed
def penguin(M, chick=True):
    s = 1.0 if chick else 1.8
    P = [('s', (0, 0.55 * s, 0), (0.38 * s, 0.5 * s, 0.34 * s)), ('s', (0, 1.05 * s, 0.02 * s), (0.27 * s, 0.26 * s, 0.26 * s))]
    for sx in (-1, 1):
        P.append(('s', (sx * 0.36 * s, 0.6 * s, 0), (0.08 * s, 0.3 * s, 0.14 * s), (0, 0, sx * 0.35)))
    body = blob(P, M['chick'] if chick else M['peng_black'], voxel=0.03 * s, smooth=4, ratio=0.45)
    p = [body]
    p.append(K.sphere(1, (0, 0.5 * s, 0.14 * s), M['feather'], seg=14, scale=(0.3 * s, 0.4 * s, 0.24 * s)))
    if chick:
        p.append(K.sphere(1, (0, 1.02 * s, 0.12 * s), M['feather'], seg=12, scale=(0.22 * s, 0.17 * s, 0.17 * s)))
    else:
        for sx in (-1, 1):
            p.append(K.sphere(0.06 * s, (sx * 0.12 * s, 1.12 * s, 0.2 * s), M['yellow'], seg=8, scale=(1.4, 0.8, 0.6)))
    p.append(K.cyl(0.06 * s, 0.22 * s, (0, 1.0 * s, 0.33 * s), M['black'], seg=8, r2=0.01 * s, axis='z', col=None))
    for sx in (-1, 1):
        p.append(K.sphere(0.05 * s, (sx * 0.1 * s, 1.1 * s, 0.24 * s), M['eye'], seg=8))
        p.append(K.sphere(0.017 * s, (sx * 0.11 * s, 1.12 * s, 0.285 * s), M['eyew'], seg=5))
        p.append(K.extrude([(sx * 0.13 * s - 0.1 * s, 0.25 * s), (sx * 0.13 * s + 0.1 * s, 0.25 * s), (sx * 0.13 * s, 0.0)], 0.0, 0.04 * s, M['beak'], bevel=0.0, col=None))
    if chick:
        p.append(K.tube([(0, 1.28, 0.0), (0.03, 1.36, 0.02), (0.07, 1.38, 0.0)], 0.03, M['chick']))
    return p


def sea_lion(M):
    P = [('s', (0, 1.0, 0), (1.1, 0.95, 2.0)), ('t', [(0, 1.4, 1.5), (0, 2.4, 2.4), (0, 3.0, 2.6)], 0.7), ('s', (0, 3.2, 2.75), (0.55, 0.5, 0.65)),
         ('s', (0, 3.05, 3.3), (0.3, 0.25, 0.35)), ('t', [(0, 0.6, -1.8), (0, 0.4, -2.6)], 0.4)]
    for sx in (-1, 1):
        P.append(('s', (sx * 1.1, 0.4, 1.2), (0.7, 0.12, 0.35), (0, 0.5 * sx, 0)))
        P.append(('s', (sx * 0.5, 0.2, -2.8), (0.5, 0.1, 0.3), (0, 0.3 * sx, 0)))
    p = [blob(P, M['sealion'], voxel=0.06, smooth=5, ratio=0.4)]
    for sx in (-1, 1):
        p.append(K.sphere(0.16, (sx * 0.32, 3.35, 3.1), M['eye'], seg=10))
        p.append(K.sphere(0.05, (sx * 0.34, 3.42, 3.24), M['eyew'], seg=6))
        for k in range(3):
            p.append(K.tube([(sx * 0.15, 3.05, 3.6), (sx * 0.6, 3.05 + (k - 1) * 0.1, 3.7)], 0.012, M['eyew'], seg=4))
    p.append(K.sphere(0.12, (0, 3.15, 3.62), M['black'], seg=8))
    # a ball balanced on its nose (striped)
    p.append(K.sphere(0.55, (0, 3.9, 3.5), M['red'], seg=14))
    p.append(K.torus(0.55, 0.06, (0, 3.9, 3.5), M['white_plastic'] if 'white_plastic' in M else M['white'], seg=16, seg2=4, axis='x'))
    return p


def area_F(M):
    z0, z1 = -345, -425
    # entry ledge (top 0.6)
    K.slab((-36, -6, -352), (36, 0.6, z0), M['concrete'], bevel=0.1)
    K.slab((-36, 0.5, -352.4), (36, 0.75, -351.4), M['ice_rock'], bevel=0.15, col=None)
    # sky is open here: boundary rock walls left/right, snow-white artificial rocks
    for k in range(11):
        z = z0 - 4 - k * 7.5
        rock((-38, 6, z), (5, 10 + (k % 3) * 2, 4.5), M['ice_rock'], seed=900 + k, col=None, amp=0.25)
        rock((38, 6, z), (5, 9 + (k % 2) * 3, 4.5), M['ice_rock'], seed=930 + k, col=None, amp=0.25)
    K.col_box((-44, -6, z1), (-34, 40, z0), cam=0)
    K.col_box((34, -6, z1), (44, 40, z0), cam=0)
    # the bay: water, kill, floor
    K.slab((-36, -7, -390), (36, -6, -352), M['tile_pool'], bevel=0.0)
    K.slab((-36, -0.05, -390), (36, 0.05, -352), M['bay'], bevel=0.0, col=None)
    K.col_box((-36, -6, -390), (36, -0.3, -352), kill=1, cam=0)
    # ice floes (dyn, moving platforms)
    for k, (x, z) in enumerate(((-4, -355.5), (-10, -373))):
        fl = [rock((0, -0.2, 0), (2.3, 0.8, 2.3), M['ice'], seed=950 + k, col=None, flat=0.5, amp=0.12)]
        fl.append(K.cyl(2.0, 0.1, (0, 0.18, 0), M['snow'], seg=12, col=None))
        place(fl, (x, 0.42, z), 0, dyn=f'FLOE_{k + 1}')
    # rock islands
    for k, (x0, x1, za, zb, top) in enumerate(((-15, -6, -366, -358.5, 1.0), (-15, -3, -386, -378.5, 1.0))):
        cx, cz = (x0 + x1) / 2, (za + zb) / 2
        rock((cx, top - 2.1, cz), ((x1 - x0) / 2 + 0.5, 3.0, (zb - za) / 2 + 0.5), M['ice_rock'], seed=960 + k, col=None, flat=0.3, amp=0.1)
        K.col_box((x0, -6, za), (x1, top, zb))
        for j in range(3):
            K.sphere(1.0, (cx + (j - 1) * (x1 - x0) * 0.25, top - 0.05, cz + (j % 2 - 0.5) * 2), M['snow'], seg=12, scale=((x1 - x0) * 0.22, 0.18, 2.0))
    # the sea lion on island 2 (its back is a bounce pad)
    place(sea_lion(M), (-7.5, 1.0, -382.5), math.pi * 0.5, scale=1.3)
    K.marker('sealion', (-7.5, 1.0, -382.5))
    # the far shore (top 4.6) with the cliff face rising from the bay
    K.slab((-36, -6, z1), (36, 4.6, -386), M['ice_rock'], bevel=0.1)
    for k in range(12):
        rock((-33 + k * 6, 2.0, -386.5), (3.6, 3.0, 1.6), M['ice_rock'], seed=980 + k, col=None, amp=0.18)
    K.slab((-35.5, 4.5, z1), (35.5, 4.7, -386.6), M['snow'], bevel=0.3, col=None)
    rr = random.Random(5)
    for k in range(14):
        x, z = rr.uniform(-10, 32), rr.uniform(-422, -390)
        if -16 < x < 12 and z < -414:
            continue
        rock((x, 4.4, z), (rr.uniform(0.8, 2.0), rr.uniform(0.5, 1.4), rr.uniform(0.8, 2.0)), M['ice_rock'], seed=1000 + k, col=None)
    # icicles under the cliff lip
    for k in range(20):
        x = -34 + k * 3.5
        K.cyl(0.35, 1.6 + (k % 3) * 0.6, (x, 2.6 - (k % 3) * 0.6, -385.9), M['ice'], seg=6, r2=0.0, col=None).rotation_euler = (math.pi, 0, 0)
    # decor penguins (adults, static) and a fish bucket
    for k, (x, z, yw) in enumerate(((22, -398, 2.6), (24, -401, 3.4), (19.5, -403, 2.0), (26, -395, 3.0))):
        place(penguin(M, chick=False), (x, 4.6, z), yw)
    K.lathe([(1.0, 0), (1.3, 1.6), (1.35, 1.7), (0, 1.7)], (16, 4.6, -395), M['white'], seg=16)
    for k in range(4):
        place(fish_generic(M, M['piranha']), (16 + math.cos(k) * 0.5, 6.5, -395 + math.sin(k) * 0.5), k, scale=0.6)
    sign_board((10, 9.5, -388.5), 9, 2.4, 'PENGUIN BAY', 0, M['ice_sign'], M['navy'], m_post=M['iron'], post_h=3.5, size=1.0)
    # template penguin chick enemy
    place(penguin(M, chick=True), (0, -200, 12), 0, dyn='EN_penguin')

    # ---------------- keeper's shed: x -32 … -14, z -414 … -392 (wood), door + cat flap on the east wall
    sx0, sx1, sz0, sz1 = -32, -14, -414, -392
    Y = 4.6
    WH = 13
    K.slab((sx0 - 0.5, Y, sz0 - 0.5), (sx1 + 0.5, Y + 0.3, sz1 + 0.5), M['concrete'], bevel=0.1)
    K.slab((sx0, Y, sz0), (sx0 + 0.8, Y + WH, sz1), M['shed'], bevel=0.05)
    K.slab((sx0, Y, sz0), (sx1, Y + WH, sz0 + 0.8), M['shed'], bevel=0.05)
    K.slab((sx0, Y, sz1 - 0.8), (sx1, Y + WH, sz1), M['shed'], bevel=0.05)
    # east wall: [sz0, -406] wall, [-406, -400] door (dyn), [-400, -397.4] wall, [-397.4, -395.8] cat flap, [-395.8, sz1] wall
    K.slab((sx1 - 0.8, Y, sz0), (sx1, Y + WH, -406), M['shed'], bevel=0.05)
    K.slab((sx1 - 0.8, Y, -400), (sx1, Y + WH, -397.4), M['shed'], bevel=0.05)
    K.slab((sx1 - 0.8, Y, -395.8), (sx1, Y + WH, sz1), M['shed'], bevel=0.05)
    K.slab((sx1 - 0.8, Y + 1.92, -397.4), (sx1, Y + WH, -395.8), M['shed'], bevel=0.02)
    K.slab((sx1 - 0.8, Y + 9.0, -406), (sx1, Y + WH, -400), M['shed'], bevel=0.02)
    K.box((0.12, 1.4, 1.5), (sx1 + 0.12, Y + 2.6, -396.6), M['iron'], bevel=0.04, col=None)
    K.text('CAT', (sx1 + 0.15, Y + 2.0, -396.6), 0.3, M['white'], yaw=math.pi / 2, depth=0.02)
    dp = [K.box((0.6, 9.0, 6.0), (0, 4.5, 0), M['shed_door'], bevel=0.08, col=None)]
    for k in range(5):
        dp.append(K.box((0.1, 8.8, 0.08), (0.32, 4.5, -2.4 + k * 1.2), M['timber'], bevel=0.0, col=None))
    dp.append(K.box((0.15, 0.6, 5.6), (0.36, 2.2, 0), M['timber'], bevel=0.04, col=None))
    dp.append(K.box((0.15, 0.6, 5.6), (0.36, 6.8, 0), M['timber'], bevel=0.04, col=None))
    dp.append(K.sphere(0.25, (0.45, 4.5, 2.2), M['brass'], seg=10))
    place(dp, (sx1 - 0.4, Y, -403), 0, dyn='DOOR_shed')
    sign_board((sx1 + 0.3, Y + 10.6, -403), 5.4, 1.3, "KEEPERS", math.pi / 2, M['white'], M['green'], size=0.7, depth=0.15)
    # pitched roof
    K.poly_mesh([(sx0 - 1, Y + WH, sz1 + 1), (sx1 + 1, Y + WH, sz1 + 1), (sx1 + 1, Y + WH + 5, (sz0 + sz1) / 2), (sx0 - 1, Y + WH + 5, (sz0 + sz1) / 2)], [(0, 1, 2, 3)], M['roof_red'])
    K.poly_mesh([(sx0 - 1, Y + WH, sz0 - 1), (sx0 - 1, Y + WH + 5, (sz0 + sz1) / 2), (sx1 + 1, Y + WH + 5, (sz0 + sz1) / 2), (sx1 + 1, Y + WH, sz0 - 1)], [(0, 1, 2, 3)], M['roof_red'])
    for zz in (sz0, sz1 - 0.8):
        K.poly_mesh([(sx0, Y + WH, zz), (sx1, Y + WH, zz), ((sx0 + sx1) / 2, Y + WH + 5, zz)], [(0, 1, 2)], M['shed'])
    K.col_box((sx0 - 1, Y + WH, sz0 - 1), (sx1 + 1, Y + WH + 1, sz1 + 1))
    # interior: plank floor, lamp, chalkboard, cabinet (dyn door), fuse, clutter
    K.slab((sx0 + 0.8, Y + 0.3, sz0 + 0.8), (sx1 - 0.8, Y + 0.4, sz1 - 0.8), M['wood'], bevel=0.0, col=None)
    K.tube([((sx0 + sx1) / 2, Y + WH, -403), ((sx0 + sx1) / 2, Y + WH - 3, -403)], 0.05, M['black'])
    K.lathe([(0.0, 0), (1.6, 0.0), (0.4, 0.9), (0.2, 1.3), (0, 1.3)], ((sx0 + sx1) / 2, Y + WH - 4.3, -403), M['green'], seg=16, col=None)
    K.sphere(0.5, ((sx0 + sx1) / 2, Y + WH - 4.2, -403), M['glow'], seg=10)
    # unbolt lever inside next to the door
    K.box((0.8, 2.6, 1.2), (sx1 - 1.4, Y + 1.6, -399.0), M['iron'], bevel=0.1)
    lv = [K.box((0.4, 0.4, 0.4), (0, 0, 0), M['iron'], bevel=0.08, col=None), K.cyl(0.12, 1.6, (0, 0, 0), M['iron'], seg=8, col=None), K.sphere(0.28, (0, 1.6, 0), M['red'], seg=10)]
    place(lv, (sx1 - 1.4, Y + 2.9, -399.0), 0, dyn='LV_shed')
    K.marker('lever_shed', (sx1 - 1.4, Y + 0.3, -399.0))
    # chalkboard with the feeding plan (on the north wall, facing +z) — two times faded (hidden)
    bx, by, bz = -23, Y + 6.5, sz0 + 0.85
    K.box((12, 7.4, 0.3), (bx, by, bz + 0.1), M['timber'], bevel=0.1, col=None)
    K.box((11.2, 6.6, 0.1), (bx, by, bz + 0.25), M['chalkboard'], bevel=0.0, col=None)
    K.text('FEEDING TIMES', (bx, by + 2.6, bz + 0.32), 0.6, M['chalk'], depth=0.02)
    rows = [('ELEPHANTS', '09:00', True), ('HIPPOS', '14:00', True), ('PENGUINS', '10:30', False), ('SEA LIONS', '11:15', False)]
    for k, (name, t, faded) in enumerate(rows):
        y = by + 1.3 - k * 1.25
        K.text(name, (bx - 4.8, y, bz + 0.32), 0.55, M['chalk'], depth=0.02, align='LEFT')
        K.tube([(bx - 0.4, y - 0.1, bz + 0.33), (bx + 1.6, y - 0.1, bz + 0.33)], 0.03, M['chalk'], seg=4)
        if faded:
            K.text(t, (bx + 2.2, y, bz + 0.34), 0.62, M['hint_glow'], depth=0.03, align='LEFT', dyn=f'HID_time_{name[:3]}')
            for j in range(3):
                K.tube([(bx + 2.2 + j * 0.6, y - 0.25, bz + 0.33), (bx + 2.5 + j * 0.6, y + 0.25, bz + 0.33)], 0.025, M['chalk_faint'], seg=4)
        else:
            K.text(t, (bx + 2.2, y, bz + 0.34), 0.62, M['chalk'], depth=0.02, align='LEFT')
    K.marker('board', (bx, Y + 0.4, bz + 3))
    # the key cabinet (symbol lock) with the fuse inside
    cx, cz = -29.6, -400
    K.slab((cx - 1.6, Y + 0.3, cz - 3), (cx + 1.4, Y + 8.5, cz + 3), M['locker'], bevel=0.1)
    K.slab((cx + 1.4, Y + 2.8, cz - 2.4), (cx + 1.5, Y + 3.0, cz + 2.4), M['iron'], bevel=0.0, col=None)
    cd = [K.box((0.25, 7.8, 5.8), (0, 3.9, 0), M['locker'], bevel=0.06, col=None)]
    for k in range(6):
        cd.append(K.box((0.1, 0.15, 2.6), (0.15, 6.0 + k * 0.25, 1.2), M['black'], bevel=0.0, col=None))
    cd.append(K.box((0.15, 1.6, 1.6), (0.18, 3.6, -1.6), M['iron'], bevel=0.05, col=None))
    for k in range(4):
        cd.append(K.cyl(0.25, 0.2, (0.3, 3.0 + k * 0.4 - 0.4, -1.6), M['brass'], seg=10, axis='x', col=None))
    cd.append(K.text('KEYS & FUSES', (0.2, 5.0, 0.6), 0.35, M['white'], yaw=math.pi / 2, depth=0.02))
    place(cd, (cx + 1.55, Y + 0.4, cz), 0, dyn='CAB_door')
    K.marker('lock_cab', (cx + 3.0, Y + 0.3, cz - 1.6))
    fz = [K.cyl(0.45, 1.6, (0, 0, 0), M['white'], seg=14, col=None), K.cyl(0.5, 0.3, (0, 0, 0), M['brass'], seg=14, col=None), K.cyl(0.5, 0.3, (0, 1.3, 0), M['brass'], seg=14, col=None),
          K.cyl(0.47, 0.5, (0, 0.55, 0), M['red'], seg=14, col=None)]
    place(fz, (cx, Y + 3.0, cz), 0, dyn='FUSE')
    K.marker('fuse', (cx, Y + 3.0, cz))
    # clutter: fish buckets, boots, broom, hose reel, crates, a desk with a mug and a radio
    for k in range(3):
        K.lathe([(1.0, 0), (1.25, 1.8), (1.3, 1.9), (0, 1.9)], (-17.5, Y + 0.3, -411 + k * 2.8), [M['tin'], M['red'], M['yellow']][k], seg=14)
    for k in range(2):
        K.box((0.9, 2.6, 1.6), (-30.5 + k * 1.2, Y + 1.6, -394), M['boot'], bevel=0.4, col=None)
    K.cyl(0.12, 8, (-19.5, Y + 0.3, -393.4), M['wood'], seg=6, col=None).rotation_euler = (0.2, 0, 0)
    K.cyl(2.0, 1.0, (-26, Y + 2.4, -393.4), M['green'], seg=20, axis='z', col=None)
    K.slab((-22, Y + 0.3, -394.8), (-16.6, Y + 4.4, -392.8), M['timber'], bevel=0.1)
    K.lathe([(0.5, 0), (0.55, 0.9), (0, 0.9)], (-18, Y + 4.4, -393.8), M['white'], seg=12, col=None)
    K.box((1.6, 1.0, 0.8), (-20.2, Y + 4.9, -393.8), M['black'], bevel=0.15, col=None)
    K.box((2.4, 2.4, 2.4), (-17, Y + 1.5, -406), M['card'], bevel=0.06)
    K.box((2.0, 2.0, 2.0), (-17.2, Y + 3.7, -406.2), M['card'], bevel=0.06)
    # a calendar + a photo of a sea lion on the wall
    K.box((2.4, 3.2, 0.1), (-28, Y + 7, sz1 - 0.86), M['paper'], bevel=0.02, col=None)
    K.box((2.2, 1.6, 0.1), (-28, Y + 7.6, sz1 - 0.92), M['bay'], bevel=0.0, col=None)

    # ---------------- elephant-house entrance: fuse box (behind ivy) and the big doors at z -425
    K.slab((-36, Y, z1 - 3), (-7, 34, z1), M['brick'], bevel=0.05)
    K.slab((7, Y, z1 - 3), (36, 34, z1), M['brick'], bevel=0.05)
    K.slab((-7, Y + 14, z1 - 3), (7, 34, z1), M['brick'], bevel=0.05)
    K.slab((-8.4, Y, z1 - 0.3), (-7, Y + 15, z1 + 0.6), M['sandst'], bevel=0.15, col=None)
    K.slab((7, Y, z1 - 0.3), (8.4, Y + 15, z1 + 0.6), M['sandst'], bevel=0.15, col=None)
    K.slab((-8.4, Y + 14, z1 - 0.3), (8.4, Y + 15.4, z1 + 0.8), M['sandst'], bevel=0.15, col=None)
    sign_board((0, Y + 18, z1 + 0.4), 18, 3.0, 'ELEFANTENHAUS', 0, M['green'], M['gold'], size=1.4)
    for k, sxx in enumerate((-1, 1)):
        dd = [K.box((7, 14, 0.8), (0, 7, 0), M['door_green'], bevel=0.1, col=None)]
        for j in range(3):
            dd.append(K.box((6.4, 0.4, 0.2), (0, 2 + j * 5, 0.45), M['iron'], bevel=0.04, col=None))
        dd.append(K.torus(0.6, 0.12, (-sxx * 2.6, 7, 0.5), M['brass'], seg=14, seg2=6, axis='z'))
        place(dd, (sxx * 3.5, Y, z1 - 1.5), 0, dyn=f'DOOR_G{k + 1}')
    # fuse box on the wall right of the door
    K.box((3.4, 4.4, 1.2), (12, Y + 2.6, z1 + 0.6), M['locker'], bevel=0.15, col=None)
    K.box((2.4, 0.3, 0.3), (12, Y + 4.3, z1 + 1.3), M['yellow'], bevel=0.05, col=None)
    K.text('ELEPHANT HOUSE', (12, Y + 5.3, z1 + 1.25), 0.3, M['black'], depth=0.02)
    K.cyl(0.55, 0.3, (12, Y + 2.1, z1 + 1.25), M['black'], seg=14, axis='z', col=None)
    K.marker('fuse_socket', (12, Y, z1 + 2.2))
    K.tube([(12, Y + 4.9, z1 + 0.8), (10, Y + 9, z1 + 0.6), (8.4, Y + 12, z1 + 0.6)], 0.2, M['black'])
    # ivy blanket over it (breakable)
    iv = []
    for k in range(22):
        a = k * 2.4
        iv.append(leaf((math.cos(a) * 1.6, 2.4 + math.sin(a * 1.7) * 2.2, 0.2), 1.3, 0.6, math.pi + math.sin(a) * 0.8, 1.2 + math.sin(a) * 0.3, 0.6, M['ivy'], segs=3, fold=0.2))
    for k in range(26):
        a = k * 1.9
        iv.append(leaf((math.cos(a) * 1.4, 2.6 + math.sin(a * 1.3) * 2.4, 0.5), 1.1, 0.55, math.pi + math.cos(a) * 0.6, 1.3, 0.5, M['ivy'] if k % 2 else M['leaf2'], segs=3, fold=0.2))
    iv.append(blob([('s', (0, 2.6, 0), (2.0, 2.7, 0.35)), ('s', (0.8, 4.2, 0.1), (1.2, 1.2, 0.4)), ('s', (-0.9, 1.2, 0.1), (1.2, 1.2, 0.4))], M['hedge'], voxel=0.15, smooth=3, ratio=0.4))
    for k in range(5):
        iv.append(K.tube([(-2 + k, 5.5, 0.3), (-2.2 + k * 1.1, 2.5, 0.5), (-1.8 + k, -0.2, 0.3)], 0.06, M['liana'], seg=4))
    place(iv, (12, Y + 0.1, z1 + 1.6), 0, dyn='BRK_ivy')
    K.slab((-7, -2, z1 - 3), (7, Y, z1), M['sand'], bevel=0.02)
    K.marker('cp_F', (0, 0.7, -348))
    K.marker('cp_F2', (-10, 1.1, -362))
    K.marker('cp_F3', (0, Y + 0.1, -392))


# ====================================================================== AREA G: elephant house (climax)
def film_reel(M):
    p = [K.cyl(1.4, 0.25, (0, 0, 0), M['reel'], seg=32, axis='z', col=None), K.cyl(0.35, 0.4, (0, 0, 0), M['reel_hub'], seg=16, axis='z', col=None)]
    p.append(K.torus(1.25, 0.12, (0, 0, 0), M['film'], seg=32, seg2=6, axis='z'))
    for k in range(6):
        a = k * TAU / 6
        p.append(K.cyl(0.28, 0.3, (math.cos(a) * 0.8, math.sin(a) * 0.8, 0), M['black'], seg=12, axis='z', col=None))
    p.append(K.tube([(1.2, -0.6, 0), (1.9, -1.2, 0.2), (1.6, -2.0, -0.2)], 0.12, M['film']))
    return p


def area_G(M):
    z0, z1 = -428, -496
    Y = 4.6
    K.slab((-34, -2, z1), (34, Y, z0), M['sand'], bevel=0.05)
    for side in (-1, 1):
        xa, xb = (30, 34) if side > 0 else (-34, -30)
        K.slab((xa, Y, z1), (xb, 34, z0), M['brick'], bevel=0.05)
        for k in range(6):
            zz = z0 - 6 - k * 12
            K.box((1.6, 30, 1.6), (29.2 * side, Y + 15, zz), M['timber'], bevel=0.2, col=None)
            K.slab((29.0 * side - 0.2, Y + 18, zz - 4.6), (29.0 * side + 0.2, Y + 27, zz + 4.6), M['glass_warm'], bevel=0.0, col=None)
    K.slab((-34, Y, z1 - 3), (34, 34, z1), M['brick'], bevel=0.05)
    # timber roof with a skylight strip
    for k in range(7):
        zz = z0 - 2 - k * 11
        K.box((60, 1.6, 1.2), (0, Y + 29, zz), M['timber'], bevel=0.2, col=None)
        K.tube([(-29, Y + 29, zz), (-14, Y + 33, zz), (0, Y + 35, zz), (14, Y + 33, zz), (29, Y + 29, zz)], 0.5, M['timber'])
    K.slab((-34, Y + 35.5, z1), (-6, Y + 36.5, z0), M['wood'], bevel=0.05, col=None)
    K.slab((6, Y + 35.5, z1), (34, Y + 36.5, z0), M['wood'], bevel=0.05, col=None)
    K.slab((-6, Y + 36.2, z1), (6, Y + 36.3, z0), M['glass_roof'], bevel=0.0, col=None, shadow=False)
    # hay everywhere, a water trough, a big enrichment ball, hanging hay nets
    rr = random.Random(9)
    for k in range(30):
        x, z = rr.uniform(-28, 28), rr.uniform(z1 + 3, z0 - 3)
        a = rr.uniform(0, math.pi)
        K.tube([(x, Y + 0.05, z), (x + math.cos(a) * 1.4, Y + 0.06, z + math.sin(a) * 1.4)], 0.05, M['hay'], seg=4)
    for (x, z, r) in ((-22, -440, 5), (22, -488, 6), (24, -446, 4)):
        K.lathe([(0, 0), (r, 0), (r * 0.8, r * 0.35), (r * 0.4, r * 0.6), (0, r * 0.66)], (x, Y, z), M['hay'], seg=12, col='cyl')
    K.slab((14, Y, -466), (28, Y + 3.0, -460), M['concrete'], bevel=0.3)
    K.slab((14.6, Y + 2.0, -465.4), (27.4, Y + 2.6, -460.6), M['water'], bevel=0.0, col=None)
    K.sphere(3.2, (-20, Y + 3.2, -478), K.mat('ball_blue', 0x3a6ad0, tex='plastic', tile=2, rough=0.3), seg=24)
    K.torus(3.22, 0.25, (-20, Y + 3.2, -478), M['yellow'], seg=24, seg2=6, axis='x')
    K.col_cyl((-20, Y, -478), 3.0, 6.4)
    # the elephant: trunk held out, the reel piece at its tip
    s = 0.85
    ep = elephant(M, scale=s, trunk_up=False)
    body = ep[0]
    K._statics.remove(body) if body in K._statics else None
    # re-make the trunk held forward (a separate piece so it can wiggle in the game)
    tr = blob([('t', [(0, 10.3 * s, 9.0 * s), (0, 9.0 * s, 12 * s), (0, 8.6 * s, 15 * s), (0, 9.4 * s, 17 * s), (0, 10.4 * s, 17.4 * s)], 1.0 * s)], M['skin'], voxel=0.2 * s, smooth=4, ratio=0.4)
    eo = place(ep, (0, Y, -481), 0, dyn='ELEPHANT')
    place([tr], (0, Y, -481), 0, dyn='TRUNK')
    K.col_box((-6.5, Y, -490.5), (6.5, Y + 19, -471))
    K.col_box((-3.5, Y + 4, -473), (3.5, Y + 17, -467))
    place(film_reel(M), (0, Y + 10.4 * s + 0.4, -481 + 17.6 * s), 0, dyn='REEL')
    K.marker('reel', (0, Y + 10.4 * s + 0.4, -481 + 17.6 * s))
    # the hay stairs up to the loft in front of the trunk (tops 5.8 … 10.6)
    steps = [(-14, -446, 1.2), (-17, -451, 2.4), (-14, -456, 3.6), (-10, -459, 4.8), (-6, -462, 6.0)]
    for k, (x, z, h) in enumerate(steps):
        K.slab((x - 2.0, Y, z - 2.0), (x + 2.0, Y + h, z + 2.0), M['hay'], bevel=0.3)
        for sx in (-0.8, 0.8):
            K.box((0.12, h + 0.04, 4.04), (x + sx, Y + h / 2, z), M['twine'], bevel=0.0, col=None)
        K.marker(f'hay_{k}', (x, Y + h, z))
    # the loft: a timber feeding platform (top 10.6) right below the reel
    K.slab((-4, Y + 5.6, -466), (4, Y + 6.0, -458), M['wood'], bevel=0.1)
    for (x, z) in ((-3.6, -465.6), (3.6, -465.6), (-3.6, -458.4), (3.6, -458.4)):
        K.box((0.8, 5.6, 0.8), (x, Y + 2.8, z), M['timber'], bevel=0.12)
    for sx in (-4, 4):
        K.box((0.3, 1.6, 8), (sx, Y + 6.8, -462), M['timber'], bevel=0.05, col=None)
        K.col_box((sx - 0.2, Y + 6, -466), (sx + 0.2, Y + 7.6, -458), cam=0)
    K.marker('loft', (0, Y + 6.0, -462))
    # warm hanging lamps
    for k in range(4):
        zz = z0 - 10 - k * 16
        for sx in (-12, 12):
            K.tube([(sx, Y + 29, zz), (sx, Y + 22, zz)], 0.06, M['black'])
            K.lathe([(0, 0), (2.2, 0), (0.6, 1.4), (0.3, 1.8), (0, 1.8)], (sx, Y + 20.4, zz), M['green'], seg=16, col=None)
            K.sphere(0.6, (sx, Y + 20.5, zz), M['glow'], seg=10)
    K.marker('cp_G', (0, Y + 0.1, -432))
    K.marker('cp_G2', (-6, Y + 6.1, -462))


# ====================================================================== build
def build():
    K.reset()
    M = materials()
    if want('A'):
        area_A(M)
    if want('B'):
        area_B(M)
        goose(M)
    if want('C'):
        area_C(M)
    if want('D'):
        area_D(M)
    if want('E'):
        area_E(M)
        monkey(M)
    if want('F'):
        area_F(M)
    if want('G'):
        area_G(M)
    return M


def mannequins(spots):
    """Scale references for previews only (added after export): Nico 1.70 m, Eileen 1.55 m."""
    mn = K.mat('ref_nico', 0x2b3d8f, rough=0.5)
    me = K.mat('ref_eileen', 0x7a3d8f, rough=0.5)
    for (x, y, z) in spots:
        for dx, h, m in ((-0.5, 1.7, mn), (0.5, 1.55, me)):
            K.cyl(0.27, h - 0.27, (x + dx, y, z), m, seg=12, col=None)
            K.sphere(0.27, (x + dx, y + h - 0.27, z), m, seg=12)


REFS = {'A': [(0, 0, 24), (-14.5, 0.3, -9), (8, 0, -18)], 'B': [(0, 0, -66), (-6, 0, -76)], 'C': [(0, 0, -103), (12, 4.62, -136), (0, 0.6, -156)], 'D': [(-12, 0.6, -244), (-20, 0.6, -230), (4, 0.6, -246)], 'E': [(0, 0.6, -256), (6, 14, -298)], 'F': [(0, 0.6, -348), (-10, 1, -362), (-20, 4.9, -403)], 'G': [(0, 4.6, -440), (0, 10.6, -462)]}
SHOTS = {
    'A': [((6, 9, 30), (-4, 5, 4)), ((16, 7, 0), (-20, 6, -12)), ((-17, 2.5, -10), (-27, 2, -17)), ((-6, 6, -4), (8, 5, -22)), ((-2, 30, 30), (0, 20, 36))],
    'B': [((0, 16, -40), (0, 2, -76)), ((14, 7, -62), (-4, 1, -80)), ((-20, 12, -50), (10, 8, -92))],
    'D': [((0, 8, -183), (0, 5, -230)), ((-10, 4, -224), (-24, 5, -230)), ((14, 4, -186), (24, 6, -192)), ((-4, 5, -236), (-8, 4, -250)), ((-14, 3, -232), (-24, 4, -228))],
    'E': [((0, 8, -255), (-4, 6, -285)), ((14, 18, -290), (4, 12, -310)), ((-14, 24, -300), (-4, 18, -292)), ((4, 6, -335), (-10, 8, -320))],
    'F': [((0, 10, -346), (-8, 2, -375)), ((0, 12, -390), (-20, 6, -405)), ((-16, 8, -398), (-28, 7, -410)), ((-18, 6, -396), (-30, 6, -400)), ((18, 10, -410), (8, 8, -425))],
    'G': [((0, 12, -432), (0, 12, -475)), ((-18, 12, -448), (0, 13, -466)), ((6, 12, -455), (0, 14, -466))],
    'C': [((0, 10, -99), (0, 0, -125)), ((-14, 8, -127), (8, 3, -145)), ((14, 9, -160), (-4, 3, -135)), ((0, 4, -170), (0, 5, -178))],
}

if __name__ == '__main__':
    if os.environ.get('PART'):
        ONLY.clear()
        ONLY.add(os.environ['PART'])
        build()
        save_part('zoo', os.environ['PART'])
        sys.exit(0)
    if os.environ.get('ASSEMBLE'):
        assemble('zoo', 'ABCDEFG', ao_edge=14.0)
        sys.exit(0)
    build()
    if not FAST:
        K.merge_statics(40.0)
        K.bake_ao(samples=4, distance=4.0, max_edge=7.0)
        K.finish('zoo', ao=False, merge=False)
    if not os.environ.get('NORENDER'):
        refs = []
        for a in REFS:
            if want(a):
                refs += REFS[a]
        mannequins(refs)
        sel = os.environ.get('SHOTS')
        shots = []
        for a in sorted(SHOTS):
            if want(a):
                shots += [(f'{a}{i}', s) for i, s in enumerate(SHOTS[a])]
        if sel:
            shots = [s for s in shots if s[0] in sel.split(',')]
        for tag, sh in shots:
            K.render(f'zoo_{tag}', [sh], res=(960, 540), samples=int(os.environ.get('SAMPLES', 24)), sun=(50, 35), sky=(0.55, 0.68, 0.9), strength=3.5, world=0.8)

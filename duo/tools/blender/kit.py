"""Map-building kit for Reel of Us (Blender Python, runs headless with the `bpy` module).

Everything is written in GAME coordinates: x right, y UP, z towards the camera at the start
(1 unit = 1 metre; Nico is 1.70, Eileen 1.55). The kit converts to Blender (x, -z, y) itself, so
the exported .glb lines up 1:1 with the chapter's JavaScript.

    import kit as K
    K.reset()
    wood = K.mat('counter', 0x8a5a3c, tex='wood_planks', tile=2.0, rough=0.6)
    K.box((10, 1, 4), (0, 0.5, 0), wood, bevel=0.05)                  # solid, collider added
    K.cyl(1.2, 0.4, (5, 1, 0), K.mat('plate', 0xffffff, rough=0.2))  # cylinder collider
    K.marker('spawn_nico', (0, 1, 5))
    K.finish('subway')                       # -> duo/assets/maps/subway.glb
    K.render('subway', [((0, 8, 20), (0, 2, 0))])   # preview PNGs (Cycles)

Colliders: every solid piece gets an invisible collider object (custom properties col='box'|'ramp'|'cyl',
exported as glTF extras) that the game turns into physics. Pass col=False for decoration, or add
colliders by hand with col_box / col_ramp / col_cyl (e.g. one simple box under a complicated shape).
Dynamic pieces (doors, platforms, levers, enemies…) are created with dyn='name': they stay separate
objects the chapter moves in JS (and do NOT get a collider; the JS piece makes its own).
"""
import math
import os
import random

import bpy  # noqa: E402  (bpy must come before bmesh)
import bmesh
from mathutils import Matrix, Vector

import textures

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
MAPS = os.path.join(ROOT, 'assets', 'maps')
PREVIEW = os.environ.get('PREVIEW_DIR', os.path.join(ROOT, 'assets', 'previews'))

_mats = {}
_count = [0]
_statics = []  # objects that get merged on finish


# ---------------------------------------------------------------- coordinates
def B(p):
    """Game (x, y-up, z) -> Blender vector."""
    return Vector((p[0], -p[2], p[1]))


def Bsize(s):
    return Vector((s[0], s[2], s[1]))


def _name(prefix):
    _count[0] += 1
    return f'{prefix}.{_count[0]:04d}'


def hexrgb(c):
    if isinstance(c, (tuple, list)):
        return tuple(c[:3])
    r, g, b = ((c >> 16) & 255) / 255, ((c >> 8) & 255) / 255, (c & 255) / 255
    # hex colours are sRGB; Blender wants linear
    lin = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (lin(r), lin(g), lin(b))


# ---------------------------------------------------------------- scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()
    _statics.clear()
    _count[0] = 0
    random.seed(1)


# ---------------------------------------------------------------- materials
def mat(name, color=0xcccccc, rough=0.6, metal=0.0, tex=None, tile=1.0, normal=0.6, emit=None, emit_strength=1.0, alpha=None, clearcoat=0.0, transmission=0.0, cull=False):
    """A PBR material. tex: a detail texture from textures.py (tinted by `color`).
    tile: metres per texture repeat. emit: hex colour for glowing things (lamps, screens, neon)."""
    key = name
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = cull  # one-sided (walls the camera may look through from outside)
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    rgb = hexrgb(color)
    bsdf.inputs['Base Color'].default_value = (*rgb, 1)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    if clearcoat:
        bsdf.inputs['Coat Weight'].default_value = clearcoat
    if transmission:
        bsdf.inputs['Transmission Weight'].default_value = transmission
    if emit is not None:
        bsdf.inputs['Emission Color'].default_value = (*hexrgb(emit), 1)
        bsdf.inputs['Emission Strength'].default_value = emit_strength
    if alpha is not None:
        bsdf.inputs['Alpha'].default_value = alpha
        m.blend_method = 'BLEND' if hasattr(m, 'blend_method') else None
        try:
            m.surface_render_method = 'BLENDED'
        except Exception:
            pass
    if tex:
        a, n = textures.ensure(tex)
        img = bpy.data.images.load(a, check_existing=True)
        ti = nt.nodes.new('ShaderNodeTexImage')
        ti.image = img
        mix = nt.nodes.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        mix.blend_type = 'MULTIPLY'
        mix.inputs['Factor'].default_value = 1.0
        mix.inputs[6].default_value = (*rgb, 1)
        nt.links.new(ti.outputs['Color'], mix.inputs[7])
        nt.links.new(mix.outputs[2], bsdf.inputs['Base Color'])
        if normal:
            nimg = bpy.data.images.load(n, check_existing=True)
            nimg.colorspace_settings.name = 'Non-Color'
            tn = nt.nodes.new('ShaderNodeTexImage')
            tn.image = nimg
            nm = nt.nodes.new('ShaderNodeNormalMap')
            nm.inputs['Strength'].default_value = normal
            nt.links.new(tn.outputs['Color'], nm.inputs['Color'])
            nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    m['tile'] = tile if tex else 0
    _mats[key] = m
    return m


# ---------------------------------------------------------------- object helpers
def _finish_obj(o, m, col, dyn, shadow=True, uv=True, smooth=False):
    if m is not None:
        if o.data.materials:
            o.data.materials[0] = m
        else:
            o.data.materials.append(m)
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    if uv:
        world_uv(o)
    if not shadow:
        o['shadow'] = 0
    if dyn:
        o.name = dyn
        o['dyn'] = 1
    else:
        _statics.append(o)
        if col:
            add_col_for(o, col)
    return o


def _apply(o):
    """Apply transforms and modifiers so the mesh data is final."""
    bpy.context.view_layer.objects.active = o
    for x in bpy.context.selected_objects:
        x.select_set(False)
    o.select_set(True)
    for md in list(o.modifiers):
        try:
            bpy.ops.object.modifier_apply(modifier=md.name)
        except Exception:
            o.modifiers.remove(md)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)


def _bevel(o, width, segments=3, angle=None):
    if width and width > 0:
        md = o.modifiers.new('bevel', 'BEVEL')
        md.width = width
        md.segments = segments
        md.limit_method = 'ANGLE'
        md.angle_limit = math.radians(angle or 40)
        md.harden_normals = False
    ws = o.modifiers.new('wn', 'WEIGHTED_NORMAL')
    ws.keep_sharp = True


def box(size, pos, m=None, bevel=0.03, yaw=0.0, col='box', dyn=None, name=None, segments=3, shadow=True):
    """Box centred at pos (game coords), size (sx, sy, sz). Rounded edges by default."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=B(pos))
    o = bpy.context.object
    o.name = name or _name('box')
    o.scale = Bsize(size)
    o.rotation_euler = (0, 0, yaw)
    _apply(o)
    _bevel(o, min(bevel, min(size) * 0.45), segments)
    _apply(o)
    return _finish_obj(o, m, col, dyn, shadow)


def slab(mn, mx, m=None, **kw):
    """Box from min/max corners (game coords)."""
    size = (mx[0] - mn[0], mx[1] - mn[1], mx[2] - mn[2])
    pos = ((mx[0] + mn[0]) / 2, (mx[1] + mn[1]) / 2, (mx[2] + mn[2]) / 2)
    return box(size, pos, m, **kw)


def cyl(r, h, base, m=None, seg=32, bevel=0.02, col='cyl', dyn=None, r2=None, name=None, axis='y', smooth=True, shadow=True):
    """Cylinder standing on `base` (game coords of the bottom centre). r2: top radius (cone/frustum).
    axis 'x'/'z' lays it down (then `base` is its centre and col defaults to a box)."""
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=r, depth=h, location=(0, 0, 0))
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=r, radius2=r2, depth=h, location=(0, 0, 0))
    o = bpy.context.object
    o.name = name or _name('cyl')
    if axis == 'y':
        o.location = B((base[0], base[1] + h / 2, base[2]))
    else:
        o.location = B(base)
        o.rotation_euler = (math.pi / 2, 0, 0) if axis == 'z' else (0, math.pi / 2, 0)
        if col == 'cyl':
            col = 'box'
    _apply(o)
    _bevel(o, min(bevel, h * 0.4, r * 0.4), 3, 50)
    _apply(o)
    return _finish_obj(o, m, col, dyn, shadow, smooth=smooth)


def sphere(r, pos, m=None, seg=24, scale=(1, 1, 1), col=None, dyn=None, name=None, shadow=True):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=max(8, seg // 2), radius=r, location=B(pos))
    o = bpy.context.object
    o.name = name or _name('sph')
    o.scale = Bsize(scale)
    _apply(o)
    return _finish_obj(o, m, col, dyn, shadow, smooth=True)


def torus(R, r, pos, m=None, seg=32, seg2=12, axis='y', col=None, dyn=None, name=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg, minor_segments=seg2, location=B(pos))
    o = bpy.context.object
    o.name = name or _name('tor')
    if axis == 'z':
        o.rotation_euler = (math.pi / 2, 0, 0)
    elif axis == 'x':
        o.rotation_euler = (0, math.pi / 2, 0)
    _apply(o)
    return _finish_obj(o, m, col, dyn, smooth=True)


def lathe(profile, base, m=None, seg=32, col='cyl', dyn=None, name=None, smooth=True, cap=True):
    """Revolve a profile [(radius, height), …] (bottom to top) around the vertical axis at `base`.
    Bottles, cups, vases, lamp posts, cake tiers, columns."""
    bm = bmesh.new()
    rings = []
    for (rr, hh) in profile:
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            ring.append(bm.verts.new((math.cos(a) * rr, math.sin(a) * rr, hh)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
    if cap:
        if profile[0][0] > 1e-4:
            bm.faces.new(list(reversed(rings[0])))
        if profile[-1][0] > 1e-4:
            bm.faces.new(rings[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name or _name('lathe'))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(me.name, me)
    bpy.context.collection.objects.link(o)
    o.location = B(base)
    _apply(o)
    rmax = max(p[0] for p in profile)
    if col == 'cyl':
        col = None
        col_cyl(base, rmax, max(p[1] for p in profile))
    return _finish_obj(o, m, col, dyn, smooth=smooth)


def extrude(poly, y0, h, m=None, bevel=0.02, col='box', dyn=None, name=None, smooth=False):
    """Extrude a 2D outline [(x, z), …] (game coords, counter-clockwise seen from above) from height y0 up by h.
    Signs, counters with curves, odd-shaped platforms, bread slices, stars."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, -z, y0)) for (x, z) in poly]
    f = bm.faces.new(vs)
    bmesh.ops.recalc_face_normals(bm, faces=[f])
    if f.normal.z < 0:
        f.normal_flip()
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    top = [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=top, vec=(0, 0, h))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name or _name('ext'))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(me.name, me)
    bpy.context.collection.objects.link(o)
    _bevel(o, bevel, 2, 35)
    _apply(o)
    return _finish_obj(o, m, col, dyn, smooth=smooth)


def tube(points, r, m=None, seg=10, col=None, dyn=None, name=None, closed=False):
    """A pipe/cable/rail along points (game coords)."""
    cu = bpy.data.curves.new(name or _name('tube'), 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    cu.bevel_resolution = max(2, seg // 4)
    cu.use_fill_caps = True
    sp = cu.splines.new('POLY' if len(points) < 3 else 'BEZIER')
    if sp.type == 'POLY':
        sp.points.add(len(points) - 1)
        for i, p in enumerate(points):
            sp.points[i].co = (*B(p), 1)
    else:
        sp.bezier_points.add(len(points) - 1)
        for i, p in enumerate(points):
            bp = sp.bezier_points[i]
            bp.co = B(p)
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
    return _finish_obj(o, m, col, dyn, smooth=True)


def text(s, pos, size, m=None, yaw=0.0, depth=0.05, align='CENTER', col=None, dyn=None, name=None, upright=True):
    """3D text (signs, menu boards, labels). Faces +z (towards the start camera) when yaw = 0."""
    cu = bpy.data.curves.new(name or _name('txt'), 'FONT')
    cu.body = s
    cu.size = size
    cu.extrude = depth / 2
    cu.align_x = align
    cu.align_y = 'CENTER'
    o = bpy.data.objects.new(cu.name, cu)
    bpy.context.collection.objects.link(o)
    o.location = B(pos)
    o.rotation_euler = (math.pi / 2 if upright else 0, 0, yaw)
    bpy.context.view_layer.objects.active = o
    for x in bpy.context.selected_objects:
        x.select_set(False)
    o.select_set(True)
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.object
    _apply(o)
    return _finish_obj(o, m, col, dyn)


def plane(size, pos, m=None, yaw=0.0, pitch=0.0, col=None, dyn=None, name=None):
    """A flat quad (posters, decals, water surfaces). Horizontal by default; pitch=90 stands it up facing +z."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=B(pos))
    o = bpy.context.object
    o.name = name or _name('pln')
    o.scale = (size[0], size[1], 1)
    o.rotation_euler = (math.radians(pitch), 0, yaw)
    _apply(o)
    return _finish_obj(o, m, col, dyn)


def poly_mesh(verts, faces, m=None, col=None, dyn=None, name=None, smooth=False):
    """Raw mesh from game-coord vertices and faces (index lists)."""
    me = bpy.data.meshes.new(name or _name('poly'))
    me.from_pydata([tuple(B(v)) for v in verts], [], faces)
    me.update()
    o = bpy.data.objects.new(me.name, me)
    bpy.context.collection.objects.link(o)
    return _finish_obj(o, m, col, dyn, smooth=smooth)


def join(objs, name=None, dyn=None):
    """Merge several pieces into one object (e.g. a whole lever, a whole enemy)."""
    objs = [o for o in objs if o]
    for o in objs:
        if o in _statics:
            _statics.remove(o)
    for x in bpy.context.selected_objects:
        x.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.object
    if name:
        o.name = name
    if dyn:
        o.name = dyn
        o['dyn'] = 1
    else:
        _statics.append(o)
    return o


def origin_to(o, pos):
    """Move an object's origin (pivot) to a game-coord point — doors swing / platforms move around it."""
    bpy.context.scene.cursor.location = B(pos)
    for x in bpy.context.selected_objects:
        x.select_set(False)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    return o


def origin_bottom(o):
    """Origin at the bottom centre of the object's bounds (good for enemies / props)."""
    vs = [o.matrix_world @ v.co for v in o.data.vertices]
    cx = sum(v.x for v in vs) / len(vs)
    cy = sum(v.y for v in vs) / len(vs)
    mz = min(v.z for v in vs)
    bpy.context.scene.cursor.location = (cx, cy, mz)
    for x in bpy.context.selected_objects:
        x.select_set(False)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    return o


def copy(o, pos=None, yaw=None, scale=None, dyn=None, col=None):
    """Linked duplicate (shares the mesh: cheap). pos/yaw in game coords."""
    n = o.copy()
    bpy.context.collection.objects.link(n)
    if pos is not None:
        n.location = B(pos)
    if yaw is not None:
        n.rotation_euler = (0, 0, yaw)
    if scale is not None:
        n.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else Bsize(scale)
    if dyn:
        n.name = dyn
        n['dyn'] = 1
    else:
        _statics.append(n)
        if col:
            add_col_for(n, col)
    return n


# ---------------------------------------------------------------- colliders, markers
def _empty_col(mn_b, mx_b, props):
    """Invisible collider cube spanning Blender-space bounds."""
    c = [(mn_b[i] + mx_b[i]) / 2 for i in range(3)]
    s = [max(1e-3, mx_b[i] - mn_b[i]) for i in range(3)]
    me = bpy.data.meshes.new('col')
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(_name('COL'), me)
    bpy.context.collection.objects.link(o)
    o.location = c
    o.scale = s
    for k, v in props.items():
        o[k] = v
    o.hide_render = True
    o.display_type = 'WIRE'
    return o


def col_box(mn, mx, **props):
    """Invisible box collider from game-coord corners. props: oneWay=1, conv=[vx,vz], bounce=12, kill=1, cam=0."""
    a, b = B(mn), B(mx)
    lo = [min(a[i], b[i]) for i in range(3)]
    hi = [max(a[i], b[i]) for i in range(3)]
    return _empty_col(lo, hi, {'col': 'box', **props})


def col_ramp(mn, mx, axis='z', up=1, **props):
    """Slope: top rises from mn.y to mx.y along `axis` ('x' or 'z', game coords); up=-1 flips the direction."""
    a, b = B(mn), B(mx)
    lo = [min(a[i], b[i]) for i in range(3)]
    hi = [max(a[i], b[i]) for i in range(3)]
    return _empty_col(lo, hi, {'col': 'ramp', 'axis': axis, 'up': up, **props})


def col_cyl(base, r, h, **props):
    """Vertical cylinder collider standing on `base` (game coords). spin=rad/s turns riders."""
    return _empty_col([base[0] - r, -base[2] - r, base[1]], [base[0] + r, -base[2] + r, base[1] + h], {'col': 'cyl', **props})


def add_col_for(o, kind='box', **props):
    """Collider from an object's world bounds."""
    vs = [o.matrix_world @ v.co for v in o.data.vertices] if o.type == 'MESH' else [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = [min(v[i] for v in vs) for i in range(3)]
    hi = [max(v[i] for v in vs) for i in range(3)]
    if kind == 'cyl':
        r = min(hi[0] - lo[0], hi[1] - lo[1]) / 2
        cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
        return _empty_col([cx - r, cy - r, lo[2]], [cx + r, cy + r, hi[2]], {'col': 'cyl', **props})
    return _empty_col(lo, hi, {'col': kind if kind in ('box', 'ramp') else 'box', **props})


def marker(name, pos, yaw=0.0, **data):
    """A named point the chapter reads with L.marker(name). yaw in radians (game: 0 faces +z)."""
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location = B(pos)
    o.rotation_euler = (0, 0, yaw)
    o['marker'] = 1
    for k, v in data.items():
        o[k] = v
    return o


# ---------------------------------------------------------------- scatter / repetition helpers
def scatter(make, n, area_min, area_max, seed=3, min_dist=0.0):
    """Call make(pos, yaw, scale, i) at n random spots inside an area (game coords, y from area_min)."""
    r = random.Random(seed)
    pts = []
    tries = 0
    while len(pts) < n and tries < n * 40:
        tries += 1
        p = (r.uniform(area_min[0], area_max[0]), r.uniform(area_min[1], area_max[1]), r.uniform(area_min[2], area_max[2]))
        if min_dist and any((p[0] - q[0]) ** 2 + (p[2] - q[2]) ** 2 < min_dist ** 2 for q in pts):
            continue
        pts.append(p)
        make(p, r.uniform(0, math.tau), r.uniform(0.8, 1.2), len(pts) - 1)
    return pts


# ---------------------------------------------------------------- UVs
def world_uv(o):
    """Box-projected UVs in world space, scaled by each material's `tile` (metres per repeat)."""
    me = o.data
    if not me.polygons:
        return
    if not me.uv_layers:
        me.uv_layers.new(name='UVMap')
    uv = me.uv_layers.active.data
    mw = o.matrix_world
    mats = me.materials
    for p in me.polygons:
        m = mats[p.material_index] if mats and p.material_index < len(mats) else None
        tile = (m.get('tile', 0) if m else 0) or 1.0
        n = (mw.to_3x3() @ p.normal)
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices:
            v = mw @ me.vertices[me.loops[li].vertex_index].co
            if ax == 2:
                u, w = v.x, v.y
            elif ax == 1:
                u, w = v.x, v.z
            else:
                u, w = v.y, v.z
            uv[li].uv = (u / tile, w / tile)


# ---------------------------------------------------------------- finishing: merge, bake AO, export
def _dice(o, max_edge):
    """Split long edges so baked vertex AO has enough points on big flat surfaces."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for _ in range(8):
        long = [e for e in bm.edges if e.calc_length() > max_edge]
        if not long:
            break
        bmesh.ops.subdivide_edges(bm, edges=long, cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(o.data)
    bm.free()


def merge_statics(chunk=40.0):
    """Join static meshes into spatial chunks (fewer draw calls, frustum culling still works)."""
    groups = {}
    for o in list(_statics):
        if o.name not in bpy.data.objects or o.type != 'MESH':
            continue
        c = o.matrix_world.translation
        key = (int(c.x // chunk), int(c.y // chunk), int(c.z // (chunk * 2)), o.get('shadow', 1))
        groups.setdefault(key, []).append(o)
    out = []
    for key, objs in groups.items():
        for x in bpy.context.selected_objects:
            x.select_set(False)
        # instances must become real meshes before joining
        for o in objs:
            if o.data.users > 1:
                o.data = o.data.copy()
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        if len(objs) > 1:
            bpy.ops.object.join()
        j = bpy.context.view_layer.objects.active
        j.name = 'static_%d_%d_%d' % key[:3]
        if key[3] == 0:
            j['shadow'] = 0
        out.append(j)
    _statics[:] = out
    return out


def bake_ao(objs=None, samples=12, distance=3.0, max_edge=2.5):
    """Bake ambient occlusion into vertex colours (exported as COLOR_0; the game multiplies it in).
    Makes corners, contact shadows and crevices read like a rendered still."""
    objs = objs or [o for o in _statics if o.type == 'MESH']
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.world = sc.world or bpy.data.worlds.new('World')
    sc.world.light_settings.distance = distance
    for o in objs:
        _dice(o, max_edge)
        attr = o.data.color_attributes.get('AO') or o.data.color_attributes.new('AO', 'BYTE_COLOR', 'POINT')
        o.data.color_attributes.active_color = attr
    for x in bpy.context.selected_objects:
        x.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    sc.render.bake.target = 'VERTEX_COLORS'
    bpy.ops.object.bake(type='AO')
    # soften: AO * 0.75 + 0.25 so it shades, never blackens
    for o in objs:
        attr = o.data.color_attributes['AO']
        for d in attr.data:
            c = d.color
            v = c[0] * 0.72 + 0.28
            d.color = (v, v, v, 1)


def finish(name, ao=True, merge=True, draco=True, chunk=40.0, ao_distance=3.0, ao_edge=2.5, save_blend=False):
    """Merge, bake AO, export duo/assets/maps/<name>.glb (and optionally the .blend)."""
    os.makedirs(MAPS, exist_ok=True)
    if merge:
        merge_statics(chunk)
    if ao:
        try:
            bake_ao(distance=ao_distance, max_edge=ao_edge)
        except Exception as e:
            print('AO bake failed:', e)
    path = os.path.join(MAPS, name + '.glb')
    kw = dict(filepath=path, export_format='GLB', export_extras=True, export_yup=True, export_apply=True, export_texcoords=True, export_normals=True, export_cameras=False, export_lights=False)
    try:
        bpy.ops.export_scene.gltf(**kw, export_vertex_color='ACTIVE', export_draco_mesh_compression_enable=draco, export_draco_mesh_compression_level=6, export_image_format='JPEG', export_jpeg_quality=85)
    except TypeError:
        bpy.ops.export_scene.gltf(**kw)
    if save_blend:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'assets', 'blend', name + '.blend'), compress=True)
    print('exported', path, round(os.path.getsize(path) / 1e6, 2), 'MB')
    return path


def render(name, shots, res=(1280, 720), samples=48, sun=(40, 30), sky=(0.55, 0.65, 0.85), strength=3.0, world=0.6, suffix=''):
    """Preview stills with Cycles. shots: [(camera_pos, look_at), …] in game coords.
    Colliders are hidden. Writes <PREVIEW>/<name>_<i>.png."""
    os.makedirs(PREVIEW, exist_ok=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    try:
        sc.cycles.use_denoising = True
    except Exception:
        pass
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.view_transform = 'AgX' if 'AgX' in [v.identifier for v in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Filmic'
    for o in bpy.data.objects:
        if o.get('col'):
            o.hide_render = True
    if not sc.world:
        sc.world = bpy.data.worlds.new('World')
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (*sky, 1)
    bg.inputs['Strength'].default_value = world
    sun_o = bpy.data.objects.get('_sun')
    if not sun_o:
        ld = bpy.data.lights.new('_sun', 'SUN')
        sun_o = bpy.data.objects.new('_sun', ld)
        bpy.context.collection.objects.link(sun_o)
    sun_o.data.energy = strength
    sun_o.data.angle = math.radians(3)
    sun_o.rotation_euler = (math.radians(sun[0]), 0, math.radians(sun[1]))
    cam = bpy.data.objects.get('_cam')
    if not cam:
        cd = bpy.data.cameras.new('_cam')
        cam = bpy.data.objects.new('_cam', cd)
        bpy.context.collection.objects.link(cam)
    cam.data.lens = 24
    cam.data.clip_end = 2000
    sc.camera = cam
    outs = []
    for i, (cp, look) in enumerate(shots):
        cam.location = B(cp)
        d = B(look) - B(cp)
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(PREVIEW, f'{name}{suffix}_{i}.png')
        bpy.ops.render.render(write_still=True)
        outs.append(sc.render.filepath)
    return outs


# ---------------------------------------------------------------- reusable little props
def lamp_glow(m_name='glow', color=0xffd38a, strength=3.0):
    return mat(m_name, color, rough=0.4, emit=color, emit_strength=strength)


def stairs(start, direction, steps, rise, run, width, m, col=True):
    """A straight staircase. start: game coords of the first step's front-bottom centre. direction: 'x+','x-','z+','z-'."""
    ax = direction[0]
    s = 1 if direction[1] == '+' else -1
    out = []
    for i in range(steps):
        h = rise * (i + 1)
        along = run * i + run / 2
        if ax == 'x':
            pos = (start[0] + s * along, start[1] + h / 2, start[2])
            size = (run, h, width)
        else:
            pos = (start[0], start[1] + h / 2, start[2] + s * along)
            size = (width, h, run)
        out.append(box(size, pos, m, bevel=0.02, col='box' if col else None))
    return out

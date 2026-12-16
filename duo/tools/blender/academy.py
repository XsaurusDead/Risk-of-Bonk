"""The Enchanted Academy — a dream: a school of magic in a castle on a cliff above a misty lake.

Run:  /tmp/claude-0/s/311929795216/scratchpad/bl/bin/python duo/tools/blender/academy.py [render]
Game coordinates (x right, y up, z towards the start camera). The path runs from the jetty (z = +60)
over the lake to the cliff (z = -10), up into the castle (y = 20) and on towards -z:

  A  lake + boathouse cave (y 0-13)      boats, Sokoban trunks, hoist, lift to the courtyard
  B  courtyard + great hall (y 20)       twin lecterns, suits of armour, hidden candle steps
  C  stair tower (x -12..12, z -112..-136, y 20-66)   moving staircases, timed portcullis
  D  library (x 20..64, z -100..-146, y 46)           flying books, rune lock, secret shelf
  E  potions classroom (x 28..64, z -154..-182, y 42) ingredient order in the cauldron
  F  owlery / astronomy tower (x 34..54, z -190..-210, y 42-90)  gusts, star chart, zipline
  G  clock tower (x -2..16, z -196..-214, y 80-100)   gears, pendulums, QTE, the reel

Shared helpers (gothic arches, walls with doors, windows, portraits, rock sheets, candles …) live at
the top of this file; the graveyard chapter imports them (the build only runs under __main__).
"""
import sys, os, math, random  # noqa: E401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402
import kit as K  # noqa: E402

TAU = math.tau


# ================================================================ fast primitives (no bpy.ops: the kit's
# operator-based ones get slower with every object in the scene; these build meshes with bmesh directly).
# Translation is baked into the mesh (objects sit at the world origin), except where origin_to/tpl moves it.
from mathutils import Matrix


def _new_obj(bm, name, m, col, dyn, shadow=True, smooth=None):
    me = bpy.data.meshes.new(name or K._name('m'))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(me.name, me)
    bpy.context.collection.objects.link(o)
    return K._finish_obj(o, m, col, dyn, shadow, smooth=False)


def _sharp_edges(bm, cos_lim):
    out = []
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.link_faces[0].normal.dot(e.link_faces[1].normal) < cos_lim:
            out.append(e)
    return out


def _bevel_bm(bm, width, segments, angle=40):
    if width <= 1e-4:
        return
    bm.normal_update()
    edges = _sharp_edges(bm, math.cos(math.radians(angle)))
    if not edges:
        return
    try:
        bmesh.ops.bevel(bm, geom=edges, offset=width, offset_type='OFFSET', segments=max(1, segments), profile=0.5, affect='EDGES', clamp_overlap=True)
    except Exception as ex:  # noqa
        print('bevel failed', ex)
    bm.normal_update()
    for f in bm.faces:
        n = f.normal
        f.smooth = max(abs(n.x), abs(n.y), abs(n.z)) < 0.985


def f_box(size, pos, m=None, bevel=0.03, yaw=0.0, col='box', dyn=None, name=None, segments=3, shadow=True):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    s = K.Bsize(size)
    for v in bm.verts:
        v.co = Vector((v.co.x * s.x, v.co.y * s.y, v.co.z * s.z))
    _bevel_bm(bm, min(bevel, min(size) * 0.45), segments)
    bm.transform(Matrix.Translation(K.B(pos)) @ Matrix.Rotation(yaw, 4, 'Z'))
    return _new_obj(bm, name or K._name('box'), m, col, dyn, shadow)


def f_cyl(r, h, base, m=None, seg=32, bevel=0.02, col='cyl', dyn=None, r2=None, name=None, axis='y', smooth=True, shadow=True):
    bm = bmesh.new()
    if r < 0.08:
        seg = min(seg, 6)
    elif r < 0.25:
        seg = min(seg, 10)
    rr2 = r if r2 is None else max(r2, 1e-3)
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=max(r, 1e-3), radius2=rr2, depth=h)
    bm.normal_update()
    if (r2 is None or r2 > 0.05) and r >= 0.2 and h >= 0.1:
        _bevel_bm(bm, min(bevel, h * 0.4, r * 0.4, rr2 * 0.4), 1 if r < 1 else 2, 50)
    for f in bm.faces:
        f.smooth = smooth and abs(f.normal.z) < 0.95
    if axis == 'y':
        M = Matrix.Translation(K.B((base[0], base[1] + h / 2, base[2])))
    else:
        M = Matrix.Translation(K.B(base)) @ (Matrix.Rotation(math.pi / 2, 4, 'X') if axis == 'z' else Matrix.Rotation(math.pi / 2, 4, 'Y'))
        if col == 'cyl':
            col = 'box'
    bm.transform(M)
    return _new_obj(bm, name or K._name('cyl'), m, col, dyn, shadow)


def f_sphere(r, pos, m=None, seg=24, scale=(1, 1, 1), col=None, dyn=None, name=None, shadow=True):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2), radius=r)
    s = K.Bsize(scale)
    bm.transform(Matrix.Translation(K.B(pos)) @ Matrix.Diagonal((s.x, s.y, s.z, 1)))
    for f in bm.faces:
        f.smooth = True
    return _new_obj(bm, name or K._name('sph'), m, col, dyn, shadow)


def f_torus(R, r, pos, m=None, seg=32, seg2=12, axis='y', col=None, dyn=None, name=None):
    bm = bmesh.new()
    vs = []
    for i in range(seg):
        a = i / seg * TAU
        for j in range(seg2):
            b = j / seg2 * TAU
            vs.append(bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
    for i in range(seg):
        for j in range(seg2):
            a, b = i * seg2 + j, i * seg2 + (j + 1) % seg2
            c, d = ((i + 1) % seg) * seg2 + (j + 1) % seg2, ((i + 1) % seg) * seg2 + j
            f = bm.faces.new((vs[a], vs[d], vs[c], vs[b]))
            f.smooth = True
    rot = Matrix.Identity(4)
    if axis == 'z':
        rot = Matrix.Rotation(math.pi / 2, 4, 'X')
    elif axis == 'x':
        rot = Matrix.Rotation(math.pi / 2, 4, 'Y')
    bm.transform(Matrix.Translation(K.B(pos)) @ rot)
    bm.normal_update()
    return _new_obj(bm, name or K._name('tor'), m, col, dyn)


def f_lathe(profile, base, m=None, seg=32, col='cyl', dyn=None, name=None, smooth=True, cap=True):
    bm = bmesh.new()
    rings = []
    for (rr, hh) in profile:
        rings.append([bm.verts.new((math.cos(2 * math.pi * i / seg) * rr, math.sin(2 * math.pi * i / seg) * rr, hh)) for i in range(seg)])
    for k in range(len(rings) - 1):
        for i in range(seg):
            j = (i + 1) % seg
            try:
                bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
            except ValueError:
                pass
    if cap:
        try:
            if profile[0][0] > 1e-4:
                bm.faces.new(list(reversed(rings[0])))
            if profile[-1][0] > 1e-4:
                bm.faces.new(rings[-1])
        except ValueError:
            pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = smooth
    bm.transform(Matrix.Translation(K.B(base)))
    if col == 'cyl':
        col = None
        K.col_cyl(base, max(p[0] for p in profile), max(p[1] for p in profile))
    return _new_obj(bm, name or K._name('lathe'), m, col, dyn)


def _catmull(P, closed, sub):
    n = len(P)
    out = []
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = P[(i - 1) % n] if closed else P[max(i - 1, 0)]
        p1, p2 = P[i], P[(i + 1) % n]
        p3 = P[(i + 2) % n] if closed else P[min(i + 2, n - 1)]
        for k in range(sub):
            t = k / sub
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    if not closed:
        out.append(P[-1])
    return out


def f_tube(points, r, m=None, seg=10, col=None, dyn=None, name=None, closed=False):
    P = [K.B(p) for p in points]
    if len(P) >= 3:
        sub = 4 if len(P) < 6 else (2 if len(P) < 12 else 1)
        P = _catmull(P, closed, sub)
    n = max(4, min(seg, 6 if r < 0.2 else 8))
    bm = bmesh.new()
    rings = []
    N = None
    cnt = len(P)
    for i in range(cnt):
        if closed:
            T = (P[(i + 1) % cnt] - P[(i - 1) % cnt])
        else:
            T = (P[min(i + 1, cnt - 1)] - P[max(i - 1, 0)])
        if T.length < 1e-9:
            T = Vector((0, 0, 1))
        T.normalize()
        if N is None:
            N = T.orthogonal().normalized()
        else:
            N = (N - T * N.dot(T))
            if N.length < 1e-6:
                N = T.orthogonal()
            N.normalize()
        Bn = T.cross(N)
        rings.append([bm.verts.new(P[i] + (N * math.cos(a) + Bn * math.sin(a)) * r) for a in [j / n * TAU for j in range(n)]])
    last = cnt if closed else cnt - 1
    for i in range(last):
        A, Bb = rings[i], rings[(i + 1) % cnt]
        for j in range(n):
            k = (j + 1) % n
            try:
                f = bm.faces.new((A[j], A[k], Bb[k], Bb[j]))
                f.smooth = True
            except ValueError:
                pass
    if not closed:
        try:
            bm.faces.new(list(reversed(rings[0])))
            bm.faces.new(rings[-1])
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _new_obj(bm, name or K._name('tube'), m, col, dyn)


def f_extrude(poly, y0, h, m=None, bevel=0.02, col='box', dyn=None, name=None, smooth=False):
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
    if bevel and len(poly) < 24:
        _bevel_bm(bm, min(bevel, h * 0.4), 2, 35)
    return _new_obj(bm, name or K._name('ext'), m, col, dyn)


def f_plane(size, pos, m=None, yaw=0.0, pitch=0.0, col=None, dyn=None, name=None):
    bm = bmesh.new()
    sx, sy = size[0] / 2, size[1] / 2
    vs = [bm.verts.new(p) for p in ((-sx, -sy, 0), (sx, -sy, 0), (sx, sy, 0), (-sx, sy, 0))]
    bm.faces.new(vs)
    bm.transform(Matrix.Translation(K.B(pos)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(math.radians(pitch), 4, 'X'))
    return _new_obj(bm, name or K._name('pln'), m, col, dyn)


def f_join(objs, name=None, dyn=None, _remove=None):
    """Join objects into one mesh (bmesh; transforms and materials kept). Removes the parts."""
    objs = [o for o in objs if o]
    mats = []
    bm = bmesh.new()
    dead = []
    for o in objs:
        me = o.data
        remap = []
        for s in me.materials:
            if s not in mats:
                mats.append(s)
            remap.append(mats.index(s))
        nv0, nf0 = len(bm.verts), len(bm.faces)
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        mb = o.matrix_basis
        if mb != Matrix.Identity(4):
            bmesh.ops.transform(bm, matrix=mb, verts=[bm.verts[i] for i in range(nv0, len(bm.verts))])
        if remap and any(r != i for i, r in enumerate(remap)):
            for i in range(nf0, len(bm.faces)):
                f = bm.faces[i]
                f.material_index = remap[f.material_index] if f.material_index < len(remap) else 0
        if o in K._statics:
            K._statics.remove(o)
        dead.append(o)
    me = bpy.data.meshes.new(name or dyn or K._name('join'))
    bm.to_mesh(me)
    bm.free()
    for mm in mats:
        me.materials.append(mm)
    o = bpy.data.objects.new(me.name, me)
    bpy.context.collection.objects.link(o)
    if _remove is not None:
        _remove.extend(dead)
    else:
        meshes = [d.data for d in dead]
        bpy.data.batch_remove(dead)
        bpy.data.batch_remove([m for m in set(meshes) if m.users == 0])
    if dyn:
        o.name = dyn
        o['dyn'] = 1
    else:
        K._statics.append(o)
    return o


def f_apply(o):
    if o.type == 'MESH':
        o.data.transform(o.matrix_basis)
        o.matrix_basis = Matrix.Identity(4)


def f_origin_to(o, pos):
    f_apply(o)
    p = K.B(pos)
    o.data.transform(Matrix.Translation(-p))
    o.location = p
    return o


def f_origin_bottom(o):
    f_apply(o)
    vs = [v.co for v in o.data.vertices]
    cx = (min(v.x for v in vs) + max(v.x for v in vs)) / 2
    cy = (min(v.y for v in vs) + max(v.y for v in vs)) / 2
    mz = min(v.z for v in vs)
    p = Vector((cx, cy, mz))
    o.data.transform(Matrix.Translation(-p))
    o.location = p
    return o


def f_merge_statics(chunk=40.0):
    groups = {}
    for o in list(K._statics):
        if o.name not in bpy.data.objects or o.type != 'MESH' or not o.data.polygons:
            continue
        bb = [o.matrix_basis @ Vector(c) for c in o.bound_box]
        c = sum(bb, Vector()) / 8
        key = (int(c.x // chunk), int(c.y // chunk), int(c.z // (chunk * 2)), o.get('shadow', 1))
        groups.setdefault(key, []).append(o)
    out = []
    dead = []
    for key, objs in groups.items():
        j = f_join(objs, name='static_%d_%d_%d' % key[:3], _remove=dead)
        if key[3] == 0:
            j['shadow'] = 0
        out.append(j)
    meshes = set(d.data for d in dead)
    bpy.data.batch_remove(dead)
    bpy.data.batch_remove([m for m in meshes if m.users == 0])
    K._statics[:] = out
    return out


NO_DICE = {'water', 'grass', 'rock', 'roof', 'nightceiling', 'snowfield', 'lakeice', 'globeglass'}


def f_dice(o, max_edge):
    """Like kit._dice, but big terrain/water/roof surfaces stay coarse (they don't need AO detail)."""
    skip = {i for i, m in enumerate(o.data.materials) if m and m.name in NO_DICE}
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for _ in range(6):
        long = [e for e in bm.edges if e.calc_length() > max_edge and not all(f.material_index in skip for f in e.link_faces)]
        if not long:
            break
        bmesh.ops.subdivide_edges(bm, edges=long, cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(o.data)
    bm.free()


def tpl(o, pivot=(0, -300, 0)):
    """Make an object a template for K.copy (origin at its pivot, not exported itself until copied)."""
    f_origin_to(o, pivot)
    if o in K._statics:
        K._statics.remove(o)
    return o


def xform(o, pivot, rot=(0, 0, 0), scale=None, move=None):
    """Rotate (Blender euler) / scale an object around a game-coord pivot, then bake it."""
    f_origin_to(o, pivot)
    o.rotation_euler = rot
    if scale is not None:
        o.scale = scale
    if move is not None:
        o.location = K.B(move)
    f_apply(o)
    return o


def drop(o):
    """Remove a template once all its copies are placed."""
    if o in K._statics:
        K._statics.remove(o)
    bpy.data.objects.remove(o)


def patch_kit():
    K.box, K.cyl, K.sphere, K.torus, K.lathe, K.tube = f_box, f_cyl, f_sphere, f_torus, f_lathe, f_tube
    K.extrude, K.plane, K.join, K._apply = f_extrude, f_plane, f_join, f_apply
    K.origin_to, K.origin_bottom, K.merge_statics = f_origin_to, f_origin_bottom, f_merge_statics
    K._dice = f_dice


patch_kit()



# ================================================================ generic helpers (also used by graveyard.py)
def bx(size, pos, m, b=0.0, seg=1, col=None, **kw):
    """Decorative box (no collider unless col='box'), cheap bevel."""
    return K.box(size, pos, m, bevel=b, segments=seg, col=col, **kw)


def sl(mn, mx, m, b=0.02, seg=1, col='box', **kw):
    """Solid slab from min/max corners (collider by default)."""
    size = (mx[0] - mn[0], mx[1] - mn[1], mx[2] - mn[2])
    pos = ((mx[0] + mn[0]) / 2, (mx[1] + mn[1]) / 2, (mx[2] + mn[2]) / 2)
    return K.box(size, pos, m, bevel=b, segments=seg, col=col, **kw)


def emat(name, tex, color=0xffffff, strength=1.5, rough=0.35, tile=1.0, alpha=None):
    """Material whose texture also drives the emission (stained glass, glowing faces, the night ceiling)."""
    m = K.mat(name, color, tex=tex, tile=tile, rough=rough, normal=0.0, alpha=alpha)
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    ti = [n for n in nt.nodes if n.type == 'TEX_IMAGE'][0]
    nt.links.new(ti.outputs['Color'], bsdf.inputs['Emission Color'])
    bsdf.inputs['Emission Strength'].default_value = strength
    return m


def fit_uv(o):
    """UVs 0..1 across the object's bounds (portraits, clock faces, book pages, rose windows)."""
    me = o.data
    if not me.uv_layers:
        me.uv_layers.new(name='UVMap')
    uv = me.uv_layers.active.data
    mw = o.matrix_world
    vs = [mw @ v.co for v in me.vertices]
    lo = [min(v[i] for v in vs) for i in range(3)]
    hi = [max(v[i] for v in vs) for i in range(3)]
    d = [max(1e-6, hi[i] - lo[i]) for i in range(3)]
    for p in me.polygons:
        n = mw.to_3x3() @ p.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices:
            v = vs[me.loops[li].vertex_index]
            if ax == 2:
                uu, vv = (v.x - lo[0]) / d[0], (v.y - lo[1]) / d[1]
            elif ax == 1:
                uu, vv = (v.x - lo[0]) / d[0], (v.z - lo[2]) / d[2]
                if n.y > 0:
                    uu = 1 - uu
            else:
                uu, vv = (v.y - lo[1]) / d[1], (v.z - lo[2]) / d[2]
                if n.x < 0:
                    uu = 1 - uu
            uv[li].uv = (uu, vv)
    return o


def _mesh_obj(bm, name, m, col, dyn, smooth=False):
    me = bpy.data.meshes.new(name or K._name('m'))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(me.name, me)
    bpy.context.collection.objects.link(o)
    return K._finish_obj(o, m, col, dyn, smooth=smooth)


def gp(axis, u, y, w):
    """Point on a wall plane: axis 'z' -> (u, y, w); axis 'x' -> (w, y, u)."""
    return (u, y, w) if axis == 'z' else (w, y, u)


def vext(poly, axis, c, depth, m, col=None, dyn=None, name=None):
    """Extrude a 2D outline [(u, y), …] standing in a wall plane: axis 'z' = plane facing ±z at z=c
    (u = x), axis 'x' = plane facing ±x at x=c (u = z). Arches, spandrels, glass, signs, gears."""
    bm = bmesh.new()
    f = [bm.verts.new(K.B(gp(axis, u, y, c - depth / 2))) for (u, y) in poly]
    b = [bm.verts.new(K.B(gp(axis, u, y, c + depth / 2))) for (u, y) in poly]
    n = len(poly)
    bm.faces.new(f)
    bm.faces.new(list(reversed(b)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((f[i], f[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh_obj(bm, name, m, col, dyn)


def arch(l, r, ys, k=0.8, n=6):
    """Pointed (gothic) arch from (l, ys) over the apex to (r, ys). k: arc radius / span (0.5 = round)."""
    w = r - l
    mid = (l + r) / 2
    rad = max(k, 0.5) * w
    a1 = math.acos(max(-1, min(1, (w / 2 - rad) / rad)))
    left = []
    for i in range(n + 1):
        a = math.pi + (a1 - math.pi) * i / n
        left.append((l + rad + rad * math.cos(a), ys + rad * math.sin(a)))
    right = [(2 * mid - x, y) for (x, y) in reversed(left[:-1])]
    return left + right


def arch_h(w, k=0.8):
    rad = max(k, 0.5) * w
    return math.sqrt(max(0, rad * rad - (rad - w / 2) ** 2))


def lancet(u, yb, w, hs, k=0.8, n=6):
    """Window/door outline: rectangle up to the spring hs, pointed arch on top."""
    l, r = u - w / 2, u + w / 2
    return [(l, yb), (r, yb)] + list(reversed(arch(l, r, yb + hs, k, n)))


def wall(axis, c, a0, a1, y0, y1, t, m, doors=(), k=0.8, col=True):
    """A thick wall along `axis` ('z': spans x a0..a1 at z=c; 'x': spans z a0..a1 at x=c) with pointed
    door openings doors=[(u_centre, width, spring_height)]."""
    if a0 > a1:
        a0, a1 = a1, a0
    def seg(u0, u1):
        if u1 - u0 < 1e-3:
            return
        mn = gp(axis, u0, y0, c - t / 2)
        mx = gp(axis, u1, y1, c + t / 2)
        sl([min(mn[i], mx[i]) for i in range(3)], [max(mn[i], mx[i]) for i in range(3)], m, b=0.03, col='box' if col else None)
    u = a0
    for (dc, dw, dh) in sorted(doors):
        l, r = dc - dw / 2, dc + dw / 2
        seg(u, l)
        ys = y0 + dh
        vext([(l, y1)] + arch(l, r, ys, k, 8) + [(r, y1)], axis, c, t, m)
        if col:
            ah = arch_h(dw, k)
            mn = gp(axis, l, ys + ah * 0.7, c - t / 2)
            mx = gp(axis, r, y1, c + t / 2)
            K.col_box([min(mn[i], mx[i]) for i in range(3)], [max(mn[i], mx[i]) for i in range(3)])
        u = r
    seg(u, a1)


def arch_trim(axis, face, u, w, y0, hs, m, r=0.13, k=0.8):
    """A moulding around a door/window on a wall face (two tubes meeting at the pointed apex)."""
    pts = [(u - w / 2, y0)] + arch(u - w / 2, u + w / 2, y0 + hs, k, 8) + [(u + w / 2, y0)]
    mid = len(pts) // 2
    for part in (pts[:mid + 1], pts[mid:]):
        K.tube([gp(axis, a, b, face) for (a, b) in part], r, m, seg=6)


def window(axis, face, out, u, yb, w, hs, glass, frame, k=0.8, sill=True, mull=True, rose=None):
    """A gothic window on a wall face (decor: the wall stays solid behind it). out = +1/-1: the side it
    faces. glass: (emissive) material; frame: stone material."""
    vext(lancet(u, yb, w, hs, k), axis, face + out * 0.03, 0.05, glass)
    pts = lancet(u, yb, w, hs, k)
    K.tube([gp(axis, a, b, face + out * 0.1) for (a, b) in pts] + [gp(axis, *pts[0], face + out * 0.1)], 0.11, frame, seg=6)
    ah = arch_h(w, k)
    if mull:
        mn = gp(axis, u - 0.06, yb, face + out * 0.02)
        mx = gp(axis, u + 0.06, yb + hs + ah * 0.35, face + out * 0.16)
        sl([min(mn[i], mx[i]) for i in range(3)], [max(mn[i], mx[i]) for i in range(3)], frame, b=0.0, col=None)
        mn = gp(axis, u - w / 2, yb + hs * 0.55 - 0.05, face + out * 0.02)
        mx = gp(axis, u + w / 2, yb + hs * 0.55 + 0.05, face + out * 0.14)
        sl([min(mn[i], mx[i]) for i in range(3)], [max(mn[i], mx[i]) for i in range(3)], frame, b=0.0, col=None)
        K.torus(w * 0.17, 0.05, gp(axis, u, yb + hs + ah * 0.55, face + out * 0.1), frame, seg=16, seg2=6, axis='z' if axis == 'z' else 'x')
    if sill:
        mn = gp(axis, u - w / 2 - 0.25, yb - 0.22, face)
        mx = gp(axis, u + w / 2 + 0.25, yb, face + out * 0.4)
        sl([min(mn[i], mx[i]) for i in range(3)], [max(mn[i], mx[i]) for i in range(3)], frame, b=0.0, col=None)


def rose_window(axis, face, out, u, yc, R, glass, frame):
    """A round rose window (texture mapped across the disc)."""
    pts = [(u + math.cos(a) * R, yc + math.sin(a) * R) for a in [i / 32 * TAU for i in range(32)]]
    g = vext(pts, axis, face + out * 0.03, 0.05, glass)
    fit_uv(g)
    K.torus(R, 0.2, gp(axis, u, yc, face + out * 0.12), frame, seg=40, seg2=8, axis='z' if axis == 'z' else 'x')
    K.torus(R * 0.2, 0.09, gp(axis, u, yc, face + out * 0.12), frame, seg=20, seg2=6, axis='z' if axis == 'z' else 'x')
    for i in range(12):
        a = i / 12 * TAU
        p0 = gp(axis, u + math.cos(a) * R * 0.2, yc + math.sin(a) * R * 0.2, face + out * 0.12)
        p1 = gp(axis, u + math.cos(a) * R, yc + math.sin(a) * R, face + out * 0.12)
        K.tube([p0, p1], 0.06, frame, seg=5)


def portrait(axis, face, out, u, yc, w, h, canvas, frame):
    """A framed painting on a wall face."""
    c = vext([(u - w / 2, yc - h / 2), (u + w / 2, yc - h / 2), (u + w / 2, yc + h / 2), (u - w / 2, yc + h / 2)], axis, face + out * 0.05, 0.04, canvas)
    fit_uv(c)
    t = 0.16
    for (a0, b0, a1, b1) in ((u - w / 2 - t, yc - h / 2 - t, u + w / 2 + t, yc - h / 2), (u - w / 2 - t, yc + h / 2, u + w / 2 + t, yc + h / 2 + t),
                             (u - w / 2 - t, yc - h / 2, u - w / 2, yc + h / 2), (u + w / 2, yc - h / 2, u + w / 2 + t, yc + h / 2)):
        mn = gp(axis, a0, b0, face)
        mx = gp(axis, a1, b1, face + out * 0.16)
        sl([min(mn[i], mx[i]) for i in range(3)], [max(mn[i], mx[i]) for i in range(3)], frame, b=0.0, seg=1, col=None)
    # a little brass name plate
    mn = gp(axis, u - 0.25, yc - h / 2 - t - 0.16, face)
    mx = gp(axis, u + 0.25, yc - h / 2 - t - 0.04, face + out * 0.05)
    sl([min(mn[i], mx[i]) for i in range(3)], [max(mn[i], mx[i]) for i in range(3)], frame, b=0.01, col=None)


def _noise(x, y, seed=0):
    return (math.sin(x * 0.13 + seed) * math.cos(y * 0.21 + seed * 0.7) * 1.4 + math.sin(x * 0.41 + y * 0.17 + seed * 1.3) * 0.8
            + math.sin(x * 1.1 - y * 0.9 + seed * 2.1) * 0.35 + math.sin(y * 0.55 + seed * 3.3) * 0.6)


def rock_sheet(origin, U, V, nu, nv, Nrm, amp, m, seed=1, skip=None, jitter=0.35, edge_fix=True):
    """A displaced rock surface spanning origin + U*s + V*t, pushed along Nrm (outwards) by noise.
    skip(s, t) -> True leaves a cell out (cave mouths)."""
    r = random.Random(seed)
    o = Vector(origin)
    U, V, Nrm = Vector(U), Vector(V), Vector(Nrm)
    verts = []
    for j in range(nv + 1):
        for i in range(nu + 1):
            s, t = i / nu, j / nv
            p = o + U * s + V * t
            d = _noise(p.x + p.z, p.y, seed) * amp + r.uniform(-jitter, jitter) * amp
            if edge_fix and (i in (0, nu) or j in (0, nv)):
                d *= 0.3
            q = p + Nrm * d
            verts.append((q.x, q.y, q.z))
    faces = []
    flip = U.cross(V).dot(Nrm) < 0
    for j in range(nv):
        for i in range(nu):
            if skip and skip((i + 0.5) / nu, (j + 0.5) / nv):
                continue
            a, b, c, d = j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i
            faces.append([a, d, c, b] if flip else [a, b, c, d])
    return K.poly_mesh(verts, faces, m, smooth=False)


def boulder(pos, size, m, seed=0, col=False):
    """An irregular rock (a displaced icosphere)."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    r = random.Random(seed)
    for v in bm.verts:
        k = 1 + r.uniform(-0.22, 0.22)
        v.co = Vector((v.co.x * k, v.co.y * k, v.co.z * k * 0.8 + 0.1))
    sz = K.Bsize(size)
    bm.transform(Matrix.Translation(K.B(pos)) @ Matrix.Rotation(r.uniform(0, TAU), 4, 'Z') @ Matrix.Diagonal((sz.x, sz.y, sz.z, 1)))
    return _new_obj(bm, K._name('rock'), m, 'box' if col else None, None)


def candle(base, m_wax, m_flame, h=0.8, r=0.08, seg=7):
    """A candle with a wax drip collar and a flame, joined."""
    w = K.lathe([(r, 0), (r * 1.1, h * 0.86), (r * 0.94, h * 0.96), (r * 0.5, h), (0, h)], base, m_wax, seg=seg, col=None)
    fl = K.lathe([(0, 0), (r * 0.45, h * 0.06), (r * 0.3, h * 0.15), (0, h * 0.26)], (base[0], base[1] + h + 0.02, base[2]), m_flame, seg=5, col=None)
    return K.join([w, fl])


def lantern(pos, iron, glow, s=1.0):
    """A hanging/standing iron lantern with a glowing core (pos = bottom centre)."""
    x, y, z = pos
    parts = [
        K.lathe([(0.16 * s, 0), (0.2 * s, 0.04 * s), (0.2 * s, 0.08 * s), (0, 0.08 * s)], (x, y, z), iron, seg=6, col=None),
        K.lathe([(0.13 * s, 0), (0.15 * s, 0.25 * s), (0.13 * s, 0.45 * s), (0, 0.46 * s)], (x, y + 0.08 * s, z), glow, seg=6, col=None),
        K.lathe([(0.24 * s, 0), (0.2 * s, 0.06 * s), (0.04 * s, 0.26 * s), (0.04 * s, 0.32 * s), (0, 0.34 * s)], (x, y + 0.52 * s, z), iron, seg=6, col=None),
        K.torus(0.06 * s, 0.015 * s, (x, y + 0.9 * s, z), iron, seg=10, seg2=4, axis='z'),
    ]
    for i in range(3):
        a = i / 3 * TAU + TAU / 8
        parts.append(K.tube([(x + math.cos(a) * 0.19 * s, y + 0.06 * s, z + math.sin(a) * 0.19 * s), (x + math.cos(a) * 0.19 * s, y + 0.56 * s, z + math.sin(a) * 0.19 * s)], 0.014 * s, iron, seg=4))
    return K.join(parts)


def gear_poly(r, teeth, depth, phase=0.0):
    pts = []
    for i in range(teeth):
        a = TAU * i / teeth + phase
        da = TAU / teeth
        for (f, rr) in ((0.0, r), (0.12, r + depth), (0.38, r + depth), (0.5, r)):
            pts.append((math.cos(a + da * f) * rr, math.sin(a + da * f) * rr))
        pts.append((math.cos(a + da * 0.75) * r, math.sin(a + da * 0.75) * r))
    return pts


def flat_gear(c, r, h, teeth, m, m_hub, dyn=None, spokes=6):
    """A gear lying flat (turntable): teeth outline extruded upwards from c (bottom centre), a raised rim,
    spokes and a hub on top."""
    x0, y0, z0 = c
    parts = [K.extrude([(x0 + px, z0 + pz) for (px, pz) in gear_poly(r, teeth, r * 0.09)], y0, h, m, bevel=0.03, col=None)]
    parts.append(K.torus(r * 0.86, h * 0.18, (x0, y0 + h, z0), m_hub, seg=36, seg2=6))
    parts.append(K.cyl(r * 0.22, h * 1.5, (x0, y0, z0), m_hub, seg=16, col=None))
    parts.append(K.cyl(r * 0.1, h * 1.8, (x0, y0, z0), m, seg=10, col=None))
    for i in range(spokes):
        a = i / spokes * TAU
        cx, cz = x0 + math.cos(a) * r * 0.52, z0 + math.sin(a) * r * 0.52
        parts.append(bx((r * 0.6, h * 0.25, r * 0.1), (cx, y0 + h + h * 0.08, cz), m_hub, yaw=-a))
    o = K.join(parts)
    if dyn:
        o.name = dyn
        o['dyn'] = 1
        if o in K._statics:
            K._statics.remove(o)
        K.origin_to(o, (x0, y0 + h / 2, z0))
    return o


def wall_gear(axis, face, u, yc, r, t, teeth, m, m_hub, dyn=None):
    """A gear standing on a wall plane (decorative, may spin in JS around its centre)."""
    parts = [vext([(u + px, yc + py) for (px, py) in gear_poly(r, teeth, r * 0.1)], axis, face, t, m)]
    parts.append(K.torus(r * 0.85, t * 0.3, gp(axis, u, yc, face), m_hub, seg=32, seg2=6, axis='z' if axis == 'z' else 'x'))
    parts.append(K.cyl(r * 0.2, t * 1.6, gp(axis, u, yc, face), m_hub, seg=14, axis='z' if axis == 'z' else 'x', col=None))
    for i in range(5):
        a = i / 5 * TAU
        p0 = gp(axis, u + math.cos(a) * r * 0.2, yc + math.sin(a) * r * 0.2, face)
        p1 = gp(axis, u + math.cos(a) * r * 0.84, yc + math.sin(a) * r * 0.84, face)
        parts.append(K.tube([p0, p1], t * 0.25, m_hub, seg=5))
    o = K.join(parts)
    if dyn:
        o.name = dyn
        o['dyn'] = 1
        if o in K._statics:
            K._statics.remove(o)
        K.origin_to(o, gp(axis, u, yc, face))
    return o


def make_dyn(o, name, origin=None):
    """Turn a (joined) static object into a named dynamic one."""
    if o in K._statics:
        K._statics.remove(o)
    o.name = name
    o['dyn'] = 1
    if origin == 'bottom':
        K.origin_bottom(o)
    elif origin is not None:
        K.origin_to(o, origin)
    return o


def merlons(axis, c, a0, a1, y, t, m, w=0.9, gap=0.9, h=1.0):
    """Battlements along a wall top."""
    u = a0 + gap / 2
    while u + w <= a1:
        mn = gp(axis, u, y, c - t / 2)
        mx = gp(axis, u + w, y + h, c + t / 2)
        sl([min(mn[i], mx[i]) for i in range(3)], [max(mn[i], mx[i]) for i in range(3)], m, b=0.04, col=None)
        u += w + gap


def pine(pos, s, m_leaf, m_bark):
    x, y, z = pos
    parts = [K.cyl(0.25 * s, 3 * s, (x, y, z), m_bark, seg=6, col=None, r2=0.15 * s)]
    for i, (r, h, yy) in enumerate(((2.6, 4.2, 1.6), (2.0, 3.8, 3.8), (1.4, 3.4, 5.8), (0.8, 2.6, 7.6))):
        parts.append(K.cyl(r * s, h * s, (x, y + yy * s, z), m_leaf, seg=7, r2=0.05 * s, col=None, bevel=0))
    return K.join(parts)


def light(name, pos, color=0xffb766, intensity=1.0, dist=14.0):
    """A point-light spot for the chapter's light pool (L.markers('lt_'))."""
    K.marker('lt_' + name, pos, c=color, i=intensity, d=dist)


# ================================================================ the academy
def build():
    K.reset()
    random.seed(7)
    rnd = random.Random(11)
    M = {}
    # ---- materials (≤ 40)
    M['ashlar'] = K.mat('ashlar', 0x8f8778, tex='brick', tile=3.2, rough=0.85)
    M['stone'] = K.mat('stone', 0xa39a8a, tex='stone', tile=3.0, rough=0.8)
    M['trim'] = K.mat('trim', 0xb8ae9c, tex='concrete', tile=2.0, rough=0.7)
    M['flag'] = K.mat('flag', 0x77706a, tex='tiles_large', tile=5.0, rough=0.75)
    M['cobble'] = K.mat('cobble', 0x6d6760, tex='cobble', tile=4.0, rough=0.9)
    M['rock'] = K.mat('rock', 0x58545a, tex='stone', tile=16.0, rough=0.95, normal=1.0)
    M['caverock'] = K.mat('caverock', 0x4e4a50, tex='stone', tile=4.5, rough=0.95, normal=1.0)
    M['grass'] = K.mat('grass', 0x34502c, tex='grass', tile=4.0, rough=0.95)
    M['wood'] = K.mat('wood', 0x5a3824, tex='wood_planks', tile=2.4, rough=0.7)
    M['oak'] = K.mat('oak', 0x6e4628, tex='wood_grain', tile=1.6, rough=0.55, clearcoat=0.2)
    M['iron'] = K.mat('iron', 0x2b2a30, tex='metal', tile=1.0, rough=0.45, metal=0.85)
    M['brass'] = K.mat('brass', 0xc9a04a, tex='metal', tile=0.8, rough=0.3, metal=1.0)
    M['wax'] = K.mat('wax', 0xf2e6cc, rough=0.55)
    M['flame'] = K.mat('flame', 0xffc56a, emit=0xffb04a, emit_strength=8.0)
    M['glowwarm'] = K.mat('glowwarm', 0xffcf80, emit=0xffaa50, emit_strength=4.0)
    M['glass'] = emat('stainedglass', 'academy_glass', strength=1.6, tile=2.2)
    M['rose'] = emat('rosewin', 'academy_rose', strength=1.9)
    M['ceiling'] = emat('nightceiling', 'academy_sky', strength=2.2, tile=9.0)
    M['banner'] = K.mat('banner', 0x5e1626, tex='fabric', tile=1.2, rough=0.9, normal=0)
    M['banner2'] = K.mat('banner2', 0x1d2d5c, tex='fabric', tile=1.2, rough=0.9, normal=0)
    M['roof'] = K.mat('roof', 0x343a46, tex='roof', tile=2.6, rough=0.8)
    M['water'] = K.mat('water', 0x0c2230, tex='water', tile=9.0, rough=0.06, normal=0.35)
    M['books'] = K.mat('books', 0xffffff, tex='academy_books', tile=1.0, rough=0.8, normal=0.4)
    M['portrait'] = K.mat('portrait', 0xfff2e0, tex='academy_portrait', rough=0.6, normal=0.2)
    M['portrait2'] = K.mat('portrait2', 0xc8e0ff, tex='academy_portrait', rough=0.6, normal=0.2)
    M['paper'] = K.mat('paper', 0xe9dcbc, tex='paper', tile=0.6, rough=0.8)
    M['leather'] = K.mat('leather', 0x5b2c1c, tex='leather', tile=0.8, rough=0.6, normal=0)
    M['potion'] = K.mat('potion', 0x6dff70, emit=0x52ff6a, emit_strength=3.5, rough=0.1)
    M['magic'] = K.mat('magic', 0xc8a8ff, emit=0xa070ff, emit_strength=3.0, rough=0.2)
    M['moon'] = K.mat('moonglow', 0xbfd6ff, emit=0x8fb8ff, emit_strength=2.2, rough=0.2)
    M['carpet'] = K.mat('carpet', 0x6a1824, tex='carpet', tile=1.5, rough=0.95, normal=0)
    M['straw'] = K.mat('straw', 0xb89a52, tex='dirt', tile=2.0, rough=1.0)
    M['leaf'] = K.mat('leaf', 0x1e3524, tex='leaves', tile=2.0, rough=0.9)
    M['bark'] = K.mat('bark', 0x3b2b22, tex='bark', tile=2.0, rough=0.95)
    M['runekey'] = K.mat('runekey', 0xffffff, tex='academy_runekey', rough=0.8, normal=0.5)
    M['recipe'] = K.mat('recipe', 0xffffff, tex='academy_recipe', rough=0.7, normal=0.2)
    M['chart'] = emat('starchart', 'academy_starchart', strength=0.6, rough=0.6)
    M['clock'] = emat('clockface', 'academy_clock', strength=1.6, rough=0.3)
    M['dark'] = K.mat('darkcloth', 0x1c1824, tex='fabric', tile=1.0, rough=0.9, normal=0)
    M['white'] = K.mat('eyewhite', 0xf4f0e8, rough=0.3)

    build_lake(M, rnd)
    build_cliff(M, rnd)
    build_cave(M, rnd)
    build_courtyard(M, rnd)
    build_hall(M, rnd)
    build_stairtower(M, rnd)
    build_library(M, rnd)
    build_potions(M, rnd)
    build_owlery(M, rnd)
    build_clocktower(M, rnd)
    build_skyline(M, rnd)
    build_enemies(M)
    build_reel(M)
    if _barrel[0] is not None:
        drop(_barrel[0])
        _barrel[0] = None
    return M


# ---------------------------------------------------------------- A: the lake
def build_lake(M, rnd):
    K.plane((340, 210), (0, 0.0, 80), M['water'])
    K.col_box((-170, -8, -16), (170, -0.4, 185), kill=1, cam=0)
    # far shores: low hills and pines all round the lake
    for (x0, x1, z0, z1, h) in ((-170, -70, 120, 190, 6), (70, 170, 120, 190, 7), (-170, -95, -10, 120, 9), (95, 170, -10, 120, 8)):
        rock_sheet((x0, -1, z1), (x1 - x0, 0, 0), (0, 0, z0 - z1), 10, 8, (0, 1, 0), 2.5, M['grass'], seed=int(x0) & 255, edge_fix=False)
        bx((x1 - x0, 3, z1 - z0), ((x0 + x1) / 2, -2.4, (z0 + z1) / 2), M['rock'])
    pine_t = tpl(pine((0, -300, 0), 1.0, M['leaf'], M['bark']))
    pts = []
    for i in range(70):
        side = rnd.choice((-1, 1))
        x = side * rnd.uniform(75, 160)
        z = rnd.uniform(-5, 180)
        if abs(x) < 100 and z < 115:
            x = side * rnd.uniform(100, 160)
        pts.append((x, rnd.uniform(1.5, 3), z))
    for i in range(30):
        pts.append((rnd.uniform(-60, 60), rnd.uniform(1.5, 3.5), rnd.uniform(125, 180)))
    for p in pts:
        K.copy(pine_t, pos=p, yaw=rnd.uniform(0, TAU), scale=rnd.uniform(1.3, 2.4))

    # ---- the near shore: a little cove with the jetty
    rock_sheet((-26, 0.4, 96), (52, 0, 0), (0, 0, -34), 13, 8, (0, 1, 0), 0.6, M['grass'], seed=4)
    sl((-26, -2, 62), (26, 0.95, 96), M['grass'], b=0.4, col='box')
    sl((-24, 0.95, 64), (24, 1.0, 94), M['grass'], b=0.0, col='box')
    for i, x in enumerate((-22, -14, -9, 9, 14, 22, -18, 18)):
        boulder((x, 0.6, 63 + (i % 3)), (rnd.uniform(1.5, 3), rnd.uniform(1, 2), rnd.uniform(1.5, 2.5)), M['rock'], seed=i)
    for p in ((-12, 1, 72), (-18, 1, 80), (13, 1, 75), (19, 1, 84), (-7, 1, 86), (6, 1, 90), (-22, 1, 90), (22, 1, 70)):
        K.copy(pine_t, pos=p, yaw=rnd.uniform(0, TAU), scale=rnd.uniform(0.9, 1.4))
    drop(pine_t)
    # invisible walls around the cove
    K.col_box((-26, 0, 94), (26, 12, 97), cam=0)
    K.col_box((-27, 0, 62), (-24, 12, 97), cam=0)
    K.col_box((24, 0, 62), (27, 12, 97), cam=0)
    # a tiny boat shed on the shore
    sl((7, 1.0, 66), (13, 4.2, 71), M['wood'], b=0.05, col='box')
    vext([(6.6, 4.2), (13.4, 4.2), (10, 6.2)], 'x', 0, 0.01, M['roof'])  # placeholder (removed below)
    bpy.data.objects.remove(K._statics.pop())
    vext([(65.6, 4.1), (71.4, 4.1), (68.5, 6.3)], 'x', 10, 7.0, M['roof'])
    bx((1.6, 2.4, 0.12), (10, 2.2, 71.05), M['oak'])
    K.marker('lt_shed', (10, 3.6, 72.5), c=0xffb766, i=0.8, d=10)
    lantern((10, 3.3, 71.4), M['iron'], M['glowwarm'], 0.8)

    # ---- the jetty
    sl((-2, 0.75, 46), (2, 1.0, 66), M['wood'], b=0.03, col='box')
    for z in range(46, 67, 3):
        for x in (-1.85, 1.85):
            K.cyl(0.16, 2.6, (x, -1.5, z), M['bark'], seg=8, col=None)
    for x in (-1.85, 1.85):
        K.tube([(x, 1.75, 46.2), (x, 1.55, 52), (x, 1.75, 58), (x, 1.55, 63), (x, 1.75, 65.8)], 0.035, M['straw'], seg=6)
        for z in (46.2, 52, 58, 63, 65.8):
            K.cyl(0.07, 1.0, (x, 1.0, z), M['oak'], seg=8, col=None)
    for (x, z) in ((-1.85, 46.4), (1.85, 46.4)):
        K.cyl(0.11, 3.2, (x, 1.0, z), M['iron'], seg=8, col=None)
        bx((0.9, 0.08, 0.08), (x * 0.82, 4.1, z), M['iron'])
        lantern((x * 0.64, 3.2, z), M['iron'], M['glowwarm'])
        light('jetty%d' % (x > 0), (x * 0.64, 3.5, z), 0xffb060, 1.2, 12)
    # coils of rope, a crate and a barrel on the jetty
    K.torus(0.32, 0.08, (1.2, 1.08, 60), M['straw'], seg=16, seg2=6)
    K.torus(0.28, 0.08, (1.2, 1.22, 60), M['straw'], seg=16, seg2=6)
    bx((0.8, 0.7, 0.8), (-1.3, 1.35, 62.5), M['wood'], yaw=0.3)
    K.lathe([(0.33, 0), (0.4, 0.45), (0.33, 0.9), (0, 0.9)], (-1.2, 1.0, 57), M['oak'], seg=12, col=None)
    K.marker('spawn_nico', (-0.8, 1.0, 61), yaw=math.pi)
    K.marker('spawn_eileen', (0.8, 1.0, 61), yaw=math.pi)

    # ---- the island with a little ruined gazebo
    rock_sheet((-8, 0.9, 30), (16, 0, 0), (0, 0, -18), 8, 9, (0, 1, 0), 0.35, M['grass'], seed=9)
    sl((-8, -3, 12), (8, 1.1, 30), M['rock'], b=0.6, col='box')
    for i in range(10):
        a = i / 10 * TAU
        boulder((math.cos(a) * 8.5, 0.2, 21 + math.sin(a) * 9.5), (rnd.uniform(1.4, 2.4), rnd.uniform(0.8, 1.6), rnd.uniform(1.4, 2.4)), M['rock'], seed=20 + i)
    # little piers north and south
    sl((-1.4, 0.65, 28.5), (1.4, 0.9, 33.3), M['wood'], b=0.03, col='box')
    sl((-1.4, 0.65, 8.7), (1.4, 0.9, 13.5), M['wood'], b=0.03, col='box')
    for (z0, z1) in ((28.5, 33.3), (8.7, 13.5)):
        for z in (z0 + 0.2, z1 - 0.2):
            for x in (-1.3, 1.3):
                K.cyl(0.12, 2.0, (x, -1.1, z), M['bark'], seg=6, col=None)
    # gazebo: six columns, a ring beam and a flat terrace roof with a balustrade
    gx, gz = 0, 21
    sl((-3.4, 1.1, 17.6), (3.4, 1.5, 24.4), M['stone'], b=0.08, col='box')
    col_t = tpl(K.lathe([(0.34, 0), (0.34, 0.2), (0.24, 0.3), (0.2, 3.0), (0.3, 3.15), (0.36, 3.3), (0, 3.3)], (0, -300, 0), M['trim'], seg=14, col=None))
    for i in range(6):
        a = i / 6 * TAU + 0.3
        p = (gx + math.cos(a) * 2.6, 1.5, gz + math.sin(a) * 2.6)
        if i == 4:  # a broken one
            K.lathe([(0.34, 0), (0.34, 0.2), (0.24, 0.3), (0.21, 1.4), (0.1, 1.6), (0, 1.5)], p, M['trim'], seg=14, col=None)
            boulder((p[0] + 1.2, 1.6, p[2] + 0.5), (0.5, 0.3, 0.4), M['trim'], seed=77)
            continue
        K.copy(col_t, pos=p)
        K.col_cyl(p, 0.28, 3.3)
    drop(col_t)
    K.lathe([(3.3, 0), (3.3, 0.5), (3.5, 0.6), (3.5, 0.85), (0, 0.85)], (gx, 4.8, gz), M['stone'], seg=24, col=None)
    K.col_cyl((gx, 4.8, gz), 3.3, 0.85)
    for i in range(16):
        a = i / 16 * TAU
        K.lathe([(0.1, 0), (0.15, 0.2), (0.08, 0.45), (0.12, 0.6), (0, 0.6)], (gx + math.cos(a) * 3.2, 5.65, gz + math.sin(a) * 3.2), M['trim'], seg=8, col=None)
    K.torus(3.2, 0.08, (gx, 6.3, gz), M['trim'], seg=40, seg2=6)
    K.lathe([(0.5, 0), (0.45, 0.3), (0.15, 0.8), (0.25, 1.2), (0, 1.5)], (gx, 5.65, gz), M['stone'], seg=12, col=None)
    K.marker('photo1', (gx + 1.6, 6.35, gz - 1.2))
    # ivy on the gazebo and the island
    for i in range(14):
        a = rnd.uniform(0, TAU)
        r = rnd.uniform(2, 6)
        boulder((math.cos(a) * r, 1.2, gz + math.sin(a) * r), (rnd.uniform(0.4, 0.9), rnd.uniform(0.3, 0.7), rnd.uniform(0.4, 0.9)), M['leaf'], seed=60 + i)
    light('island', (gx, 3.0, gz), 0xa8c0ff, 0.6, 10)
    lantern((1.2, 0.9, 31.5), M['iron'], M['glowwarm'], 0.9)
    lantern((-1.2, 0.9, 10.5), M['iron'], M['glowwarm'], 0.9)

    # ---- floating lanterns on the water and a few reeds
    for i in range(16):
        x = rnd.uniform(-30, 30)
        z = rnd.uniform(-2, 50)
        if abs(x) < 5:
            x += 8 * (1 if x >= 0 else -1)
        K.lathe([(0.25, 0), (0.3, 0.1), (0.22, 0.4), (0, 0.45)], (x, -0.05, z), M['glowwarm'], seg=8, col=None)
    reed_t = tpl(K.join([K.cyl(0.025, rnd.uniform(1.2, 2.0), (math.cos(a) * 0.3, -0.5, math.sin(a) * 0.3), M['leaf'], seg=4, col=None, bevel=0) for a in (0, 1.2, 2.5, 3.7, 5.0)]), (0, 0, 0))
    for i in range(40):
        side = rnd.choice((-1, 1))
        K.copy(reed_t, pos=(side * rnd.uniform(8, 24), 0, rnd.uniform(58, 66)), yaw=rnd.uniform(0, TAU))
    for i in range(20):
        K.copy(reed_t, pos=(rnd.uniform(-7, 7), 0, rnd.uniform(14, 28) + (8 if i % 2 else -6)), yaw=rnd.uniform(0, TAU))
    drop(reed_t)

    # ---- boats (moving platforms): a little rowing boat with a lantern on a bow pole
    def boat(name, z):
        L, Wd, D = 5.2, 2.5, 0.9
        verts, faces = [], []
        st, ring = 12, 7
        for i in range(st + 1):
            t = i / st
            w = Wd / 2 * max(0.02, (1 - abs(2 * t - 1) ** 2.2)) ** 0.55
            zz = z - L / 2 + L * t
            top = 0.95 + 0.25 * (2 * t - 1) ** 2
            for k in range(ring):
                a = k / (ring - 1) * math.pi
                verts.append((math.cos(a) * w, top - math.sin(a) * D * (0.4 + 0.6 * (1 - abs(2 * t - 1) ** 3)), zz))
        for i in range(st):
            for k in range(ring - 1):
                a, b = i * ring + k, i * ring + k + 1
                c, d = (i + 1) * ring + k + 1, (i + 1) * ring + k
                faces.append([a, b, c, d])
        hullo = K.poly_mesh(verts, faces, M['oak'], smooth=True)
        parts = [hullo]
        parts.append(bx((1.9, 0.1, 4.0), (0, 0.78, z), M['wood']))
        for zz in (z - 1.2, z + 0.4):
            parts.append(bx((2.1, 0.08, 0.36), (0, 1.0, zz), M['oak']))
        sh = [(math.cos(0) * 0, 0, 0)]
        for side in (-1, 1):
            pts = []
            for i in range(st + 1):
                t = i / st
                w = Wd / 2 * max(0.02, (1 - abs(2 * t - 1) ** 2.2)) ** 0.55
                pts.append((side * w, 0.95 + 0.25 * (2 * t - 1) ** 2, z - L / 2 + L * t))
            parts.append(K.tube(pts, 0.05, M['wood'], seg=6))
        parts.append(K.cyl(0.05, 2.0, (0, 1.0, z + 2.3), M['iron'], seg=6, col=None))
        parts.append(K.tube([(0, 2.9, z + 2.3), (0, 3.0, z + 2.6), (0, 2.85, z + 2.9)], 0.03, M['iron'], seg=5))
        parts.append(lantern((0, 2.2, z + 2.9), M['iron'], M['glowwarm'], 0.7))
        for side in (-1, 1):
            parts.append(K.tube([(side * 1.0, 1.1, z - 0.4), (side * 1.9, 0.3, z + 0.6)], 0.04, M['oak'], seg=5))
        del sh
        return make_dyn(K.join(parts), name)
    boat('BOAT_A', 43.2)
    boat('BOAT_B', 9.2)


# ---------------------------------------------------------------- the cliff and the plateau (y = 20)
def build_cliff(M, rnd):
    # the face towards the lake (z ≈ -10), with the cave mouth (x -8..8, y < 10)
    def skip(s, t):
        x = -120 + 240 * s
        y = -4 + 24.5 * t
        return abs(x) < 8.6 and y < 10.4
    rock_sheet((-120, -4, -10), (240, 0, 0), (0, 24.5, 0), 96, 12, (0, 0, 1), 1.6, M['rock'], seed=3, skip=skip)
    # rim stones around the cave mouth and boulders along the foot of the cliff
    for i in range(9):
        a = math.pi * i / 8
        boulder((math.cos(a) * 9.2, 0.5 + math.sin(a) * 10.0, -9.6), (1.6, 1.4, 1.4), M['rock'], seed=100 + i)
    for i in range(26):
        x = rnd.uniform(-110, 110)
        if abs(x) < 12:
            continue
        boulder((x, -0.8, rnd.uniform(-9.5, -6)), (rnd.uniform(2, 5), rnd.uniform(1.5, 3.5), rnd.uniform(2, 4)), M['rock'], seed=120 + i)
    # the solid plateau (colliders) with a hole for the lift shaft at x 9..13, z -22..-27
    for (mn, mx) in (((-120, 8, -12), (120, 20, -10)), ((-120, 8, -48), (-16, 20, -12)), ((16, 8, -48), (120, 20, -12)), ((-120, 8, -280), (120, 20, -48)),
                     ((-16, 13, -48), (9, 20, -22)), ((13, 13, -48), (16, 20, -22)), ((9, 13, -48), (13, 20, -27)), ((-16, 13, -22), (16, 20, -12))):
        K.col_box(mn, mx)
    # grass on top
    sl((-120, 19.8, -60), (-16, 19.95, -12), M['grass'], b=0, col='box')
    sl((16, 19.8, -60), (120, 19.95, -12), M['grass'], b=0, col='box')
    sl((-120, 19.8, -280), (120, 19.95, -60), M['grass'], b=0, col='box')
    # side walls of the cliff (seen from the boats at an angle) and a far back drop
    rock_sheet((-120, -4, -10), (0, 0, -60), (0, 24.5, 0), 12, 6, (-1, 0, 0), 1.4, M['rock'], seed=31)
    rock_sheet((120, -4, -70), (0, 0, 60), (0, 24.5, 0), 12, 6, (1, 0, 0), 1.4, M['rock'], seed=32)


# ---------------------------------------------------------------- A2: the boathouse cave
CELL = 2.0


def cxz(i, j):
    """Sokoban grid in the cave: cell (i, j) -> centre (x, z)."""
    return (-15 + CELL * i, -21 - CELL * j)


SOKO_BLOCKS = [(13, 5), (11, 6), (9, 7), (14, 7), (12, 8), (10, 9), (12, 10), (14, 10), (8, 12)]


def build_cave(M, rnd):
    Y = 1.0
    # floor: quays around the water inlet (x -4..4, z -10..-20) and the whole back part
    sl((-16, -2, -10), (-2, Y, -20), M['flag'], b=0.06)
    sl((2, -2, -10), (14, Y, -20), M['flag'], b=0.06)
    sl((-16, -2, -20), (14, Y, -47), M['flag'], b=0.06)
    K.plane((4, 11), (0, 0.0, -15), M['water'])
    K.col_box((-2, -6, -20), (2, -0.4, -9), kill=1, cam=0)
    for (x0, x1) in ((-2.3, -1.9), (1.9, 2.3)):
        sl((x0, Y - 0.2, -10), (x1, Y + 0.12, -20), M['trim'], col=None)
    sl((-2.3, Y - 0.2, -20.3), (2.3, Y + 0.12, -19.9), M['trim'], col=None)
    # walls and ceiling: rock sheets
    rock_sheet((-16, 0, -10), (0, 0, -37), (0, 14, 0), 15, 6, (1, 0, 0), 0.9, M['caverock'], seed=41)
    rock_sheet((14, 0, -47), (0, 0, 37), (0, 14, 0), 15, 6, (-1, 0, 0), 0.9, M['caverock'], seed=42)
    rock_sheet((-16, 0, -47), (30, 0, 0), (0, 14, 0), 12, 6, (0, 0, 1), 0.9, M['caverock'], seed=43)
    rock_sheet((-16, 13, -10), (30, 0, 0), (0, 0, -37), 12, 15, (0, -1, 0), 1.0, M['caverock'], seed=44, skip=lambda s, t: abs(-16 + 30 * s - 11) < 2.2 and abs(-10 - 37 * t + 24.5) < 2.7)
    K.col_box((-18, 0, -47), (-16, 14, -9), cam=1)
    K.col_box((14, 0, -47), (16, 14, -9), cam=1)
    K.col_box((-18, 0, -49), (16, 14, -47))
    K.col_box((-18, 13, -47), (16, 14, -10))
    # stalactites
    for i in range(36):
        x, z = rnd.uniform(-15, 13), rnd.uniform(-12, -46)
        h = rnd.uniform(0.6, 2.4)
        K.cyl(0.02, h, (x, 13.4 - h, z), M['caverock'], seg=6, r2=rnd.uniform(0.25, 0.6), col=None, bevel=0)
    # mooring posts, ropes, nets and barrels along the inlet
    for z in (-11, -15, -19):
        for x in (-2.8, 2.8):
            K.lathe([(0.22, 0), (0.22, 0.6), (0.28, 0.7), (0.18, 0.8), (0, 0.85)], (x, Y, z), M['iron'], seg=10)
    K.tube([(-2.8, 1.7, -11), (-1.8, 0.4, -12.5), (-1.0, 0.6, -13)], 0.04, M['straw'], seg=5)
    barrel_t = tpl(K.join([K.lathe([(0.42, 0), (0.5, 0.5), (0.42, 1.0), (0, 1.0)], (0, -300, 0), M['oak'], seg=14, col=None),
                       K.torus(0.47, 0.025, (0, -299.75, 0), M['iron'], seg=20, seg2=4), K.torus(0.47, 0.025, (0, -299.25, 0), M['iron'], seg=20, seg2=4)]))
    crate_t = tpl(K.join([bx((1.0, 1.0, 1.0), (0, -299.5, 0), M['wood'], b=0.04, seg=1),
                      bx((1.04, 0.12, 1.04), (0, -299.1, 0), M['oak'], b=0.02), bx((1.04, 0.12, 1.04), (0, -299.9, 0), M['oak'], b=0.02)]))
    for (x, z) in ((-14, -12), (-13, -13.2), (-14.2, -14.5), (12.4, -12), (12.6, -13.3), (-7, -11.5)):
        K.copy(barrel_t, pos=(x, Y, z), yaw=rnd.uniform(0, TAU))
        K.col_cyl((x, Y, z), 0.48, 1.0)
    for (x, z, s) in ((-11, -12, 1.0), (-11, -13.2, 0.9), (-11.1, -12.5, 0.8)):
        K.copy(crate_t, pos=(x, Y + (1.0 if s == 0.8 else 0), z), yaw=rnd.uniform(-0.3, 0.3), scale=s)
    K.col_box((-11.6, Y, -13.8), (-10.4, Y + 1.8, -11.4))
    # a fishing net hung on the wall
    for i in range(8):
        K.tube([(-15.6, 6 - i * 0.4, -16), (-15.4, 5.6 - i * 0.4, -18), (-15.6, 6 - i * 0.4, -20)], 0.015, M['straw'], seg=4)
    for i in range(6):
        K.tube([(-15.6, 6.2, -16 - i * 0.8), (-15.5, 3.0, -16.2 - i * 0.8)], 0.015, M['straw'], seg=4)
    # lanterns on posts around the cave
    for (x, z) in ((-5, -10.6), (5, -10.6), (-13, -22), (8, -22), (-3, -46), (6, -46), (-15, -33)):
        K.cyl(0.08, 3.4, (x, Y, z), M['iron'], seg=8, col=None)
        bx((0.6, 0.06, 0.06), (x + 0.25, Y + 3.4, z), M['iron'])
        lantern((x + 0.45, Y + 2.5, z), M['iron'], M['glowwarm'], 0.9)
        light('cave_%d_%d' % (int(x), int(z)), (x + 0.45, Y + 2.9, z), 0xffb060, 1.2, 12)

    # ---- the loft (Eileen boosts up, pulls the hoist lever) with trunk B
    LY = 4.6
    sl((-16, LY - 0.4, -38), (-6, LY, -47), M['wood'], b=0.04)
    for x in (-15.6, -11, -6.4):
        K.cyl(0.18, LY - 0.4 - Y, (x, Y, -38.4), M['oak'], seg=8)
    for z in (-38.15,):
        K.tube([(-15.8, LY + 1.0, z), (-12.2, LY + 1.0, z)], 0.05, M['oak'], seg=6)
        for x in (-15.8, -14.6, -13.4, -12.2):
            K.cyl(0.05, 1.0, (x, LY, z), M['oak'], seg=6, col=None)
    # the hoist platform (dyn) next to the loft: x -6..-3.6, z -40..-42.4
    hp = [bx((2.4, 0.3, 2.4), (-4.8, Y + 0.15, -41.2), M['wood']),
          bx((2.5, 0.08, 0.1), (-4.8, Y + 0.3, -40.05), M['iron']), bx((2.5, 0.08, 0.1), (-4.8, Y + 0.3, -42.35), M['iron'])]
    for (x, z) in ((-5.9, -40.1), (-3.7, -40.1), (-5.9, -42.3), (-3.7, -42.3)):
        hp.append(K.tube([(x, Y + 0.3, z), (-4.8, Y + 2.8, -41.2)], 0.025, M['straw'], seg=4))
    hp.append(K.torus(0.18, 0.04, (-4.8, Y + 2.85, -41.2), M['iron'], seg=10, seg2=4))
    make_dyn(K.join(hp), 'HOIST')
    K.tube([(-4.8, 13, -41.2), (-4.8, 4.0, -41.2)], 0.03, M['straw'], seg=4)
    K.torus(0.5, 0.08, (-4.8, 12.4, -41.2), M['iron'], seg=16, seg2=6, axis='x')
    # its lever (on the loft) — dyn base + handle
    lever(M, 'hoist', (-8.5, LY, -45.6))
    # chalk arrows (hidden: Notice) showing the trunk routes
    chalk = K.mat('chalk', 0xf4f0ff, emit=0xc0b0ff, emit_strength=0.8, rough=0.9)
    arrows = [((-10, LY + 0.02, -43), 0.0), ((-9, LY + 0.02, -41), math.pi / 2), ((-9, LY + 0.02, -39), math.pi / 2),
              ((cxz(10, 6)[0], Y + 0.02, cxz(10, 6)[1]), math.pi / 2), ((cxz(10, 8)[0] + 1, Y + 0.02, cxz(10, 8)[1]), 0.0),
              ((cxz(11, 10)[0], Y + 0.02, cxz(11, 10)[1]), math.pi / 2), ((cxz(12, 12)[0] + 1, Y + 0.02, cxz(12, 12)[1]), 0.0)]
    for k, (p, yaw) in enumerate(arrows):
        a = K.extrude([(-0.6, -0.12), (0.2, -0.12), (0.2, -0.35), (0.65, 0), (0.2, 0.35), (0.2, 0.12), (-0.6, 0.12)], 0, 0.02, chalk, bevel=0, col=None)
        a.rotation_euler = (0, 0, yaw)
        a.location = K.B(p)
        K._apply(a)
        make_dyn(a, 'CHALK_%d' % k)

    # ---- trunks (Sokoban crates; dyn): A on the floor, B on the loft
    def trunk(name, c, y):
        x, z = c
        parts = [bx((1.8, 1.0, 1.8), (x, y + 0.5, z), M['leather'], b=0.06, seg=2)]
        parts.append(xform(K.cyl(0.9, 1.8, (x, y + 1.0, z), M['leather'], seg=16, axis='x', col=None), (x, y + 1.0, z), scale=(1, 1, 0.25)))
        for dx in (-0.55, 0.55):
            parts.append(bx((0.14, 1.06, 1.86), (x + dx, y + 0.53, z), M['oak'], b=0.02))
        for (dx, dz) in ((-0.88, -0.88), (0.88, -0.88), (-0.88, 0.88), (0.88, 0.88)):
            parts.append(bx((0.16, 1.04, 0.16), (x + dx, y + 0.52, z + dz), M['brass'], b=0.03))
        parts.append(bx((0.3, 0.3, 0.06), (x, y + 0.85, z + 0.92), M['brass'], b=0.02))
        parts.append(K.torus(0.14, 0.03, (x - 0.95, y + 0.6, z), M['iron'], seg=10, seg2=4, axis='x'))
        parts.append(K.torus(0.14, 0.03, (x + 0.95, y + 0.6, z), M['iron'], seg=10, seg2=4, axis='x'))
        make_dyn(K.join(parts), name)
    trunk('TRUNK_A', cxz(10, 5), Y)
    trunk('TRUNK_B', (-11, -43), LY)
    # the two plates (dyn tops) and the bell that resets the trunks
    plate(M, 'P1', (cxz(14, 12)[0], Y, cxz(14, 12)[1]), 0.9)
    plate(M, 'P2', (-9, Y, -37), 0.9)
    plate(M, 'bell', (-1, Y, -45.4), 0.7)
    K.cyl(0.08, 3.0, (-1.9, Y, -46.2), M['iron'], seg=8, col=None)
    bx((1.2, 0.08, 0.08), (-1.4, Y + 3.0, -46.2), M['iron'])
    K.lathe([(0.0, 0), (0.35, 0.02), (0.32, 0.2), (0.22, 0.55), (0.12, 0.62), (0, 0.65)], (-0.9, Y + 2.25, -46.2), M['brass'], seg=16, col=None)
    # obstacles of the Sokoban: barrels and crate stacks on grid cells
    for (i, j) in SOKO_BLOCKS:
        x, z = cxz(i, j)
        if (i + j) % 2:
            K.copy(crate_t, pos=(x, Y, z), yaw=rnd.uniform(-0.2, 0.2), scale=1.6)
            K.copy(crate_t, pos=(x + 0.1, Y + 1.6, z), yaw=rnd.uniform(-0.4, 0.4), scale=1.1)
        else:
            for (dx, dz) in ((-0.45, -0.45), (0.45, -0.45), (0, 0.45)):
                K.copy(barrel_t, pos=(x + dx, Y, z + dz), yaw=rnd.uniform(0, TAU), scale=0.95)
        K.col_box((x - 0.98, Y, z - 0.98), (x + 0.98, Y + 2.4, z + 0.98))
    drop(barrel_t)
    drop(crate_t)
    # grid seams on the floor (the trunks slide on rails)
    for j in range(4, 13):
        x0, z = cxz(8, j)
        K.box((14, 0.02, 0.06), (x0 + 6, Y + 0.01, z + 1), M['iron'], bevel=0, col=None)
    # the lift to the courtyard: cage x 9..13, z -22..-27 with a portcullis on its west side (x = 9)
    lp = [bx((3.8, 0.3, 4.8), (11, Y + 0.15, -24.5), M['wood'])]
    for (x, z) in ((9.2, -22.2), (12.8, -22.2), (9.2, -26.8), (12.8, -26.8)):
        lp.append(K.cyl(0.07, 3.0, (x, Y + 0.3, z), M['iron'], seg=6, col=None))
    lp.append(bx((3.8, 0.12, 4.8), (11, Y + 3.35, -24.5), M['iron']))
    lp.append(K.torus(0.3, 0.06, (11, Y + 3.6, -24.5), M['brass'], seg=14, seg2=4))
    make_dyn(K.join(lp), 'LIFT')
    for (x, z) in ((8.8, -21.8), (13.2, -21.8), (8.8, -27.2), (13.2, -27.2)):
        K.cyl(0.12, 12.0, (x, Y, z), M['iron'], seg=8, col=None)
    sl((13.2, Y, -27.5), (14, 13, -21.5), M['ashlar'], col='box')
    sl((8.6, Y, -21.5), (14, 13, -21.0), M['ashlar'], col='box')
    sl((8.6, Y, -28.0), (14, 13, -27.5), M['ashlar'], col='box')
    sl((8.6, 4.6, -27.5), (9.0, 13, -21.5), M['ashlar'], col='box')
    port = [bx((0.12, 3.6, 0.12), (8.85, Y + 1.8, z), M['iron']) for z in (-22.0, -22.8, -23.6, -24.4, -25.2, -26.0, -26.8)]
    port += [bx((0.12, 0.12, 5.4), (8.85, Y + y, -24.4), M['iron']) for y in (0.6, 1.6, 2.6, 3.4)]
    port += [K.cyl(0.05, 0.25, (8.85, Y - 0.1, z), M['iron'], seg=5, r2=0.0, col=None) for z in (-22.0, -23.6, -25.2, -26.8)]
    make_dyn(K.join(port), 'DOOR_cave')
    # a winch wheel by the gate and a warning sign
    K.torus(0.8, 0.08, (8.4, Y + 2.2, -20.6), M['iron'], seg=20, seg2=6, axis='z')
    for i in range(6):
        a = i / 6 * TAU
        K.tube([(8.4, Y + 2.2, -20.6), (8.4 + math.cos(a) * 0.8, Y + 2.2 + math.sin(a) * 0.8, -20.6)], 0.035, M['iron'], seg=4)
    bx((2.6, 0.9, 0.08), (11, Y + 4.1, -20.95), M['oak'])
    K.text('TO THE CASTLE', (11, Y + 4.1, -20.88), 0.32, M['brass'], depth=0.03)
    K.marker('cp_lake', (0, 1.0, 57))
    K.marker('cp_cave', (-8, Y, -24))


def lever(M, name, pos, yaw=0.0):
    """A wall-less floor lever: base (dyn LV_name) + handle (dyn LVH_name, pivot at its hinge)."""
    x, y, z = pos
    base = K.join([bx((0.7, 0.35, 0.5), (x, y + 0.175, z), M['iron'], b=0.04, seg=2),
                   bx((0.5, 0.06, 0.3), (x, y + 0.37, z), M['brass'], b=0.01),
                   K.cyl(0.09, 0.62, (x, y + 0.42, z), M['brass'], seg=10, axis='x', col=None)])
    make_dyn(base, 'LV_' + name)
    h = K.join([K.cyl(0.04, 0.9, (x, y + 0.42, z), M['oak'], seg=8, col=None),
                K.lathe([(0, 0), (0.08, 0.05), (0.09, 0.14), (0.05, 0.22), (0, 0.24)], (x, y + 1.28, z), M['brass'], seg=10, col=None)])
    make_dyn(h, 'LVH_' + name, origin=(x, y + 0.42, z))
    h.rotation_euler = (0, -0.5, 0)
    return base, h


def plate(M, name, pos, r=0.8):
    """A pressure plate: a stone ring (static) and a brass rune disc (dyn PL_name) that sinks."""
    x, y, z = pos
    K.lathe([(r + 0.1, 0), (r + 0.15, 0.06), (r + 0.05, 0.1), (r - 0.02, 0.1), (r - 0.02, 0.02), (0, 0.02)], (x, y, z), M['trim'], seg=24, col=None)
    top = K.join([K.cyl(r * 0.92, 0.1, (x, y + 0.02, z), M['brass'], seg=24, col=None),
                  K.torus(r * 0.6, 0.03, (x, y + 0.12, z), M['magic'], seg=24, seg2=4),
                  K.extrude([(x + math.cos(a) * r * 0.35, z + math.sin(a) * r * 0.35) for a in [i / 5 * TAU * 2 for i in range(5)]] if False else
                            [(x + math.cos(i / 10 * TAU + math.pi / 2) * (r * 0.42 if i % 2 == 0 else r * 0.17), z - math.sin(i / 10 * TAU + math.pi / 2) * (r * 0.42 if i % 2 == 0 else r * 0.17)) for i in range(10)],
                            y + 0.12, 0.02, M['magic'], bevel=0, col=None)])
    make_dyn(top, 'PL_' + name)
    return top


# ---------------------------------------------------------------- B: courtyard (y = 20)
def build_courtyard(M, rnd):
    Y = 20.0
    sl((-16, Y - 0.6, -12), (9, Y, -48), M['cobble'], b=0.0)
    sl((13, Y - 0.6, -12), (16, Y, -48), M['cobble'], b=0.0)
    sl((9, Y - 0.6, -12), (13, Y, -22), M['cobble'], b=0.0)
    sl((9, Y - 0.6, -27), (13, Y, -48), M['cobble'], b=0.0)
    # parapet along the cliff edge (low wall with merlons; an invisible wall makes it safe)
    sl((-16, Y, -12.8), (16, Y + 1.1, -12.0), M['ashlar'], b=0.05)
    merlons('z', -12.4, -16, 16, Y + 1.1, 0.8, M['ashlar'], w=1.0, gap=1.4, h=0.7)
    K.col_box((-16, Y, -12.8), (16, Y + 4, -11.8), cam=0)
    # curtain walls left and right with a wall walk and battlements
    for s in (-1, 1):
        wall('x', s * 17, -12, -50, Y, Y + 11, 2.0, M['ashlar'])
        merlons('x', s * 17.6, -12, -50, Y + 11, 0.8, M['ashlar'])
        for z in range(-16, -48, -8):
            window('x', s * 16, -s, z, Y + 4.5, 1.4, 2.6, M['glass'], M['trim'], mull=False)
            K.lathe([(0.12, 0), (0.12, 0.3), (0.2, 0.42), (0, 0.45)], (s * 15.6, Y + 3.0, z + 4), M['iron'], seg=8, col=None)
            bx((0.7, 0.07, 0.07), (s * 15.6, Y + 3.0, z + 4), M['iron'])
            lantern((s * 15.15, Y + 2.1, z + 4), M['iron'], M['glowwarm'], 0.8)
            light('court_%d_%d' % (s, z), (s * 15.1, Y + 2.6, z + 4), 0xffb060, 1.2, 12)
        # banners
        for z in (-20, -36):
            bx((0.08, 5.0, 2.0), (s * 15.95, Y + 6.5, z), M['banner2' if s > 0 else 'banner'], b=0.01)
            K.extrude([(s * 15.85 - 0.04, z - 0.5), (s * 15.85 + 0.04, z - 0.5), (s * 15.85 + 0.04, z + 0.5), (s * 15.85 - 0.04, z + 0.5)], Y + 6.6, 0.9, M['brass'], bevel=0, col=None)
            K.cyl(0.05, 2.4, (s * 15.8, Y + 9.0, z), M['brass'], seg=8, axis='z', col=None)
    # corner towers at the cliff edge
    for s in (-1, 1):
        x, z = s * 19, -12
        K.lathe([(4.4, 0), (4.0, 2), (3.8, 34), (4.5, 34.6), (4.5, 36.4), (0, 36.4)], (x, Y - 8, z), M['ashlar'], seg=24, col=None)
        K.col_cyl((x, Y - 8, z), 4.0, 36.4)
        for i in range(12):
            a = i / 12 * TAU
            bx((1.0, 1.2, 0.8), (x + math.cos(a) * 4.3, Y + 29.0, z + math.sin(a) * 4.3), M['ashlar'], yaw=-a)
        K.cyl(4.9, 13, (x, Y + 28.4, z), M['roof'], seg=20, r2=0.1, col=None)
        K.lathe([(0.25, 0), (0.12, 0.8), (0.3, 1.2), (0.05, 2.2), (0, 2.4)], (x, Y + 41.3, z), M['brass'], seg=8, col=None)
        for yy in (Y + 6, Y + 16, Y + 24):
            for a in (math.pi / 2 + s * 0.9, math.pi / 2 + s * 0.3):
                px, pz = x + math.cos(a) * 3.95, z + math.sin(a) * 3.95
                vext(lancet(0, 0, 0.9, 1.4), 'z', 0, 0.1, M['glowwarm'])
                o = K._statics[-1]
                o.location = K.B((px, yy, pz))
                o.rotation_euler = (0, 0, math.atan2(math.sin(a), math.cos(a)) - math.pi / 2)
                K._apply(o)
    # the fountain with an owl on top
    fx, fz = -5, -30
    K.lathe([(4.2, 0), (4.4, 0.2), (4.3, 0.9), (4.0, 1.0), (3.8, 0.4), (0, 0.4)], (fx, Y, fz), M['trim'], seg=36)
    K.cyl(3.85, 0.05, (fx, Y + 0.75, fz), M['water'], seg=36, col=None)
    K.lathe([(0.7, 0), (0.5, 0.6), (0.35, 2.0), (1.6, 2.4), (1.6, 2.6), (0.3, 2.8), (0.25, 3.6), (0, 3.6)], (fx, Y + 0.4, fz), M['trim'], seg=24, col=None)
    K.col_cyl((fx, Y, fz), 0.7, 4.0)
    owl_statue(M, (fx, Y + 4.0, fz), 1.4, M['trim'])
    for i in range(8):
        a = i / 8 * TAU
        K.tube([(fx + math.cos(a) * 1.5, Y + 2.6, fz + math.sin(a) * 1.5), (fx + math.cos(a) * 2.6, Y + 2.2, fz + math.sin(a) * 2.6), (fx + math.cos(a) * 3.2, Y + 0.8, fz + math.sin(a) * 3.2)], 0.04, M['moon'], seg=4)
    light('fountain', (fx, Y + 2.5, fz), 0x9fc0ff, 0.7, 10)
    # stone benches, planters, a statue of a robed figure
    for (x, z, yaw) in ((-12, -20, 0), (-12, -40, 0), (4, -40, math.pi / 2)):
        bx((2.6, 0.12, 0.8), (x, Y + 0.5, z), M['trim'], yaw=yaw)
        for d in (-1, 1):
            bx((0.25, 0.45, 0.7), (x + d * 1.0 * math.cos(yaw), Y + 0.22, z - d * 1.0 * math.sin(yaw)), M['trim'], yaw=yaw)
    for (x, z) in ((-14, -45.5), (14, -45.5), (-14, -15), (5, -15)):
        K.lathe([(0.7, 0), (0.9, 0.7), (1.0, 0.8), (0, 0.8)], (x, Y, z), M['trim'], seg=14)
        boulder((x, Y + 1.1, z), (0.9, 0.8, 0.9), M['leaf'], seed=int(x * 7 + z))
    # the hall's front facade (z = -50): a great portal with doors and a rose window
    build_facade(M)
    # the hoist house over the lift shaft
    for (x0, x1, z0, z1) in ((8.6, 9.0, -21.5, -23.0), (8.6, 9.0, -26.0, -27.5), (8.6, 14, -21.0, -21.5), (8.6, 14, -27.5, -28.0), (13.2, 14, -28, -21)):
        sl((x0, Y, z0 if z0 < z1 else z1), (x1, Y + 3.6, z1 if z1 > z0 else z0), M['ashlar'], col='box')
    vext([(8.2, Y + 3.6), (14.4, Y + 3.6), (11.3, Y + 5.6)], 'z', -24.5, 7.6, M['roof'])
    K.torus(1.1, 0.12, (11.3, Y + 4.8, -20.6), M['oak'], seg=24, seg2=6, axis='z')
    K.marker('cp_court', (0, Y, -22))


def owl_statue(M, base, s, m):
    x, y, z = base
    parts = [K.lathe([(0.0, 0), (0.42 * s, 0.05 * s), (0.5 * s, 0.4 * s), (0.45 * s, 0.75 * s), (0.36 * s, 0.95 * s), (0.4 * s, 1.15 * s), (0.3 * s, 1.35 * s), (0, 1.4 * s)], (x, y, z), m, seg=16, col=None)]
    for d in (-1, 1):
        parts.append(K.cyl(0.04 * s, 0.25 * s, (x + d * 0.22 * s, y + 1.3 * s, z), m, seg=6, r2=0.0, col=None))
        parts.append(K.sphere(0.13 * s, (x + d * 0.15 * s, y + 1.15 * s, z + 0.3 * s), m, seg=12, scale=(1, 1, 0.5)))
        parts.append(K.sphere(0.32 * s, (x + d * 0.38 * s, y + 0.6 * s, z - 0.05 * s), m, seg=10, scale=(0.35, 1, 0.8)))
    parts.append(K.cyl(0.05 * s, 0.14 * s, (x, y + 1.0 * s, z + 0.36 * s), m, seg=6, r2=0.0, col=None))
    return K.join(parts)


def build_facade(M):
    Y = 20.0
    # front wall of the hall with the portal x -3..3 (spring 5.2)
    wall('z', -50, -15, 15, Y, Y + 22, 2.0, M['ashlar'], doors=[(0, 6, 5.2)], k=0.75)
    arch_trim('z', -48.95, 0, 6.6, Y, 5.2, M['trim'], r=0.22, k=0.75)
    arch_trim('z', -48.85, 0, 7.4, Y, 5.4, M['trim'], r=0.16, k=0.75)
    # buttresses
    for x in (-14, -7.5, 7.5, 14):
        sl((x - 0.8, Y, -49), (x + 0.8, Y + 16, -47), M['ashlar'], b=0.06)
        sl((x - 0.6, Y + 16, -49), (x + 0.6, Y + 21, -48), M['ashlar'], b=0.06)
        K.cyl(0.5, 3.0, (x, Y + 21, -48.5), M['trim'], seg=8, r2=0.05, col=None)
    rose_window('z', -48.95, 1, 0, Y + 15, 4.0, M['rose'], M['trim'])
    # the gable
    vext([(-15, Y + 22), (15, Y + 22), (0, Y + 32)], 'z', -49.4, 1.2, M['ashlar'])
    K.lathe([(0.4, 0), (0.25, 1.0), (0.5, 1.4), (0.1, 2.6), (0, 2.8)], (0, Y + 32, -49.4), M['trim'], seg=10, col=None)
    # the door leaves (dyn; the chapter swings them open)
    for s in (-1, 1):
        pts = [(0, 0), (3, 0)] + [p for p in reversed(arch(0, 6, 5.2, 0.75, 8)) if p[0] >= 3 - 1e-6][:]
        leaf_poly = [(0, Y), (3 * s, Y)] if False else None
        parts = []
        poly = [(0, Y), (s * 3, Y)]
        ap = arch(-3, 3, Y + 5.2, 0.75, 8)
        if s > 0:
            poly += [p for p in reversed(ap) if p[0] >= 0]
        else:
            poly += [p for p in ap if p[0] <= 0]
        parts.append(vext(poly, 'z', -49.2, 0.25, M['oak']))
        for yy in (Y + 1.0, Y + 3.0, Y + 5.0):
            parts.append(bx((2.7, 0.14, 0.08), (s * 1.5, yy, -49.0), M['iron']))
        parts.append(K.torus(0.22, 0.04, (s * 0.5, Y + 2.0, -48.98), M['brass'], seg=14, seg2=4, axis='z'))
        o = K.join(parts)
        make_dyn(o, 'HALLDOOR_' + ('R' if s > 0 else 'L'), origin=(s * 3, Y, -49.2))
        del pts, leaf_poly


# ---------------------------------------------------------------- B2: the great hall (x -13..13, z -50..-110)
def build_hall(M, rnd):
    Y = 20.0
    X0, X1, Z0, Z1 = -13, 13, -50, -110
    sl((X0, Y - 1, Z1), (X1, Y, Z0 + 1), M['flag'], b=0.0)
    # a carpet runner down the middle
    bx((3.2, 0.03, 46), (0, Y + 0.015, -75), M['carpet'], b=0)
    # side walls
    for s in (-1, 1):
        wall('x', s * 14, Z0 + 1, Z1 - 2, Y, Y + 24, 2.0, M['ashlar'])
        for k in range(8):
            z = -56 - k * 7.0
            window('x', s * 13, -s, z, Y + 7.0, 2.6, 8.5, M['glass'], M['trim'])
            # half columns between the windows with ribs into the vault
            zc = z - 3.5
            if zc > Z1 + 1:
                K.lathe([(0.75, 0), (0.75, 0.6), (0.55, 0.8), (0.5, 17.4), (0.7, 17.8), (0.8, 18.2), (0, 18.2)], (s * 12.9, Y, zc), M['trim'], seg=12, col=None)
        # outside: buttresses + roof eaves
        for k in range(9):
            z = -52.5 - k * 7.0
            sl((s * 15 - 0.9, Y - 4, z - 0.9), (s * 15 + 0.9, Y + 19, z + 0.9), M['ashlar'], b=0.06, col=None)
            K.cyl(0.6, 3.6, (s * 15, Y + 19, z), M['trim'], seg=8, r2=0.05, col=None)
    K.col_box((X0 - 1, Y, Z1), (X0, Y + 24, Z0 + 1))
    K.col_box((X1, Y, Z1), (X1 + 1, Y + 24, Z0 + 1))
    # the vault: the enchanted night sky (emissive) + transverse ribs
    prof = arch(X0, X1, Y + 18, 0.62, 12)
    verts, faces = [], []
    zs = [Z0 + 1 - i * 3.0 for i in range(21)]
    for z in zs:
        for (x, y) in prof:
            verts.append((x, y, z))
    n = len(prof)
    for i in range(len(zs) - 1):
        for k in range(n - 1):
            a, b = i * n + k, i * n + k + 1
            faces.append([a, (i + 1) * n + k, (i + 1) * n + k + 1, b])
    K.poly_mesh(verts, faces, M['ceiling'])
    for k in range(9):
        z = -52.5 - k * 7.0
        K.tube([(x, y - 0.1, z) for (x, y) in prof], 0.3, M['trim'], seg=6)
    K.tube([(0, prof[n // 2][1] - 0.2, Z0 + 1), (0, prof[n // 2][1] - 0.2, Z1)], 0.35, M['trim'], seg=6)
    # outside roof over the hall (gable prism)
    vext([(X0 - 3, Y + 24), (X1 + 3, Y + 24), (0, Y + 36)], 'x', 0, 0.01, M['roof'])
    bpy.data.objects.remove(K._statics.pop())
    roof_pts = [(-16.5, Y + 23.6), (16.5, Y + 23.6), (0, Y + 36)]
    vext([(z, y) for (z, y) in [(-49.0, 0)]] if False else roof_pts, 'z', -80, 62, M['roof'])
    for x in range(-12, 13, 6):
        K.cyl(0.18, 2.6, (x * 0.0, Y + 36, -52 - (x + 12) * 4.6), M['iron'], seg=6, r2=0.02, col=None)
    # back wall (z = -110) with the door to the stair tower and the rose window above the dais
    wall('z', -111, -15, 15, Y, Y + 22, 2.0, M['ashlar'], doors=[(0, 4.6, 4.2)], k=0.75)
    arch_trim('z', -110.0, 0, 5.0, Y + 1.0, 3.3, M['trim'], r=0.18, k=0.75)
    rose_window('z', -110.0, 1, 0, Y + 14, 4.6, M['rose'], M['trim'])
    vext([(X0, Y + 18)] + prof[1:-1] + [(X1, Y + 18), (X1, Y + 30), (X0, Y + 30)], 'z', -111, 2.0, M['ashlar'])
    vext([(X0, Y + 18)] + prof[1:-1] + [(X1, Y + 18), (X1, Y + 30), (X0, Y + 30)], 'z', -50, 2.0, M['ashlar'])
    # the dais
    sl((X0, Y, -110), (X1, Y + 1.0, -99), M['oak'], b=0.04)
    for i, x in enumerate((-9, 0, 9)):
        K.stairs((x, Y, -98.4 + 0.0), 'z-', 1, 0.5, 0.6, 3.0, M['stone']) if False else None
    sl((X0, Y, -99.0), (X1, Y + 0.67, -98.3), M['stone'], b=0.02)
    sl((X0, Y, -98.3), (X1, Y + 0.34, -97.6), M['stone'], b=0.02)
    for s_ in (-1, 1):
        ap = arch(-2.3, 2.3, Y + 4.2, 0.75, 8)
        poly = [(0, Y), (s_ * 2.3, Y)] + ([p for p in reversed(ap) if p[0] >= 0] if s_ > 0 else [p for p in ap if p[0] <= 0])
        parts = [vext(poly, 'z', -110.15, 0.2, M['oak'])]
        for yy in (Y + 0.8, Y + 2.4, Y + 4.0):
            parts.append(bx((2.1, 0.12, 0.08), (s_ * 1.15, yy, -110.02), M['iron']))
        parts.append(K.torus(0.18, 0.035, (s_ * 0.45, Y + 1.8, -110.0), M['brass'], seg=12, seg2=4, axis='z'))
        make_dyn(K.join(parts), 'HBDOOR_' + ('R' if s_ > 0 else 'L'), origin=(s_ * 2.3, Y, -110.15))
    # the high table and chairs
    sl((-8, Y + 1.0, -104.6), (8, Y + 1.9, -103.0), M['oak'], b=0.05)
    bx((16.4, 0.12, 1.9), (0, Y + 1.95, -103.8), M['oak'], b=0.04)
    bx((16.6, 0.4, 2.0), (0, Y + 1.7, -103.8), M['banner'], b=0.02)
    for i, x in enumerate(range(-7, 8, 2)):
        h = 4.2 if x == -1 or x == 1 else 3.0
        bx((1.2, 0.18, 1.1), (x, Y + 1.55, -105.6), M['oak'])
        bx((1.2, h, 0.2), (x, Y + 1.0 + h / 2 + 0.2, -106.2), M['oak'])
        vext(lancet(x, Y + 1.2 + h - 0.6, 1.0, 0.1, 0.7), 'z', -106.05, 0.08, M['banner'])
        K.lathe([(0.1, 0), (0.06, 0.12), (0.16, 0.34), (0, 0.36)], (x + 0.3, Y + 2.01, -103.6), M['brass'], seg=10, col=None)
        K.lathe([(0.0, 0), (0.24, 0.01), (0.26, 0.04), (0, 0.04)], (x, Y + 2.01, -103.4), M['brass'], seg=14, col=None)
    for x in (-6, 0, 6):
        candelabra(M, (x, Y + 2.01, -104.0), 0.9)
        light('dais%d' % x, (x, Y + 3.2, -104.0), 0xffb766, 1.3, 14)
    # the two lectern plates on the dais (both players)
    for (nm, x) in (('lect_L', -5.0), ('lect_R', 5.0)):
        plate(M, nm, (x, Y + 1.0, -100.6), 0.75)
        K.lathe([(0.4, 0), (0.3, 0.15), (0.12, 0.3), (0.12, 1.2), (0.3, 1.3), (0, 1.3)], (x, Y + 1.0, -102.0), M['oak'], seg=10)
        bx((0.9, 0.08, 0.7), (x, Y + 2.38, -102.0), M['oak'], yaw=0)
        bx((0.8, 0.04, 0.6), (x, Y + 2.44, -101.98), M['paper'])
        owl_statue(M, (x, Y + 2.48, -102.3), 0.35, M['brass'])
    # banners behind the high table
    for (x, m) in ((-9.5, 'banner'), (9.5, 'banner2'), (-4.5, 'banner2'), (4.5, 'banner')):
        bx((2.4, 8.0, 0.08), (x, Y + 7.0, -109.85), M[m], b=0.01)
        vext([(x - 1.2, Y + 3.0), (x, Y + 2.0), (x + 1.2, Y + 3.0)], 'z', -109.85, 0.08, M[m])
        K.extrude([(x + math.cos(i / 10 * TAU + math.pi / 2) * (0.7 if i % 2 == 0 else 0.3), -109.75 - 0.0 + 0 * i) for i in range(10)], 0, 0.01, M['brass'], bevel=0, col=None) if False else None
        star = vext([(x + math.cos(i / 10 * TAU + math.pi / 2) * (0.75 if i % 2 == 0 else 0.3), Y + 8.0 + math.sin(i / 10 * TAU + math.pi / 2) * (0.75 if i % 2 == 0 else 0.3)) for i in range(10)], 'z', -109.75, 0.05, M['brass'])
        del star
        K.cyl(0.06, 2.8, (x, Y + 11.0, -109.7), M['brass'], seg=8, axis='x', col=None)
    # four long tables with benches, plates, goblets, candelabras and food
    plate_t = tpl(K.lathe([(0, 0), (0.24, 0.0), (0.26, 0.03), (0, 0.02)], (0, -300, 0), M['white'], seg=10, col=None))
    gob_t = tpl(K.lathe([(0.09, 0), (0.025, 0.03), (0.025, 0.14), (0.1, 0.24), (0.1, 0.32), (0.0, 0.3)], (0, -300, 0), M['brass'], seg=6, col=None))
    bread_t = tpl(K.sphere(0.2, (0, -300, 0), M['wood'], seg=10, scale=(1.4, 0.6, 0.8)))
    apple_t = tpl(K.sphere(0.09, (0, -300, 0), M['banner'], seg=8))
    for tx in (-8.2, -2.9, 2.9, 8.2):
        z0, z1 = -55.5, -95.5
        sl((tx - 0.75, Y + 0.72, z1), (tx + 0.75, Y + 0.85, z0), M['oak'], b=0.04)
        for z in range(int(z1) + 2, int(z0), 6):
            bx((1.2, 0.72, 0.16), (tx, Y + 0.36, z), M['oak'])
        K.col_box((tx - 0.75, Y, z1), (tx + 0.75, Y + 0.85, z0))
        bx((0.5, 0.02, z0 - z1 - 0.4), (tx, Y + 0.86, (z0 + z1) / 2), M['banner2'], b=0)
        for s in (-1, 1):
            sl((tx + s * 1.25 - 0.25, Y + 0.38, z1 + 0.5), (tx + s * 1.25 + 0.25, Y + 0.48, z0 - 0.5), M['oak'], b=0.03)
            K.col_box((tx + s * 1.25 - 0.25, Y, z1 + 0.5), (tx + s * 1.25 + 0.25, Y + 0.48, z0 - 0.5))
            for z in range(int(z1) + 2, int(z0), 5):
                bx((0.4, 0.38, 0.1), (tx + s * 1.25, Y + 0.19, z), M['oak'])
            for z in [z1 + 1.4 + i * 2.6 for i in range(15)]:
                K.copy(plate_t, pos=(tx + s * 0.42, Y + 0.86, z))
                K.copy(gob_t, pos=(tx + s * 0.6, Y + 0.86, z + 0.35))
        for z in range(int(z1) + 5, int(z0), 9):
            candelabra(M, (tx, Y + 0.86, z), 0.6)
            K.copy(bread_t, pos=(tx, Y + 0.95, z + 2.5), yaw=rnd.uniform(0, TAU))
            for k in range(4):
                K.copy(apple_t, pos=(tx + rnd.uniform(-0.15, 0.15), Y + 0.95, z - 2.2 + rnd.uniform(-0.2, 0.2)))
            K.lathe([(0.0, 0), (0.3, 0.02), (0.34, 0.12), (0.0, 0.1)], (tx, Y + 0.86, z - 2.2), M['brass'], seg=14, col=None)
        light('table%d' % int(tx), (tx, Y + 2.0, -66), 0xffb766, 1.0, 14)
        light('table%db' % int(tx), (tx, Y + 2.0, -86), 0xffb766, 1.0, 14)
    for t in (plate_t, gob_t, bread_t, apple_t):
        drop(t)
    # floating candles (static ones, plus a few dyn groups that bob)
    ct = tpl(candle((0, -300, 0), M['wax'], M['flame'], h=0.9, r=0.09))
    for i in range(85):
        x = rnd.uniform(-12, 12)
        z = rnd.uniform(-54, -100)
        K.copy(ct, pos=(x, Y + rnd.uniform(9, 15), z))
    for g in range(6):
        parts = []
        cx, cz = rnd.uniform(-8, 8), -58 - g * 7
        for i in range(7):
            parts.append(candle((cx + rnd.uniform(-2.5, 2.5), Y + rnd.uniform(9.5, 12), cz + rnd.uniform(-2.5, 2.5)), M['wax'], M['flame'], h=0.9, r=0.09))
        make_dyn(K.join(parts), 'FLOATC_%d' % g)
    drop(ct)
    # hidden floating candle-stands to the rose window ledge (photo 2), from the high table
    steps = [(-3.5, Y + 3.6, -106.5), (-1.0, Y + 5.3, -107.4), (1.6, Y + 7.0, -106.4), (4.0, Y + 8.6, -105.2)]
    for k, p in enumerate(steps):
        parts = [K.lathe([(0.0, -0.25), (0.5, -0.2), (0.75, 0), (0.75, 0.05), (0, 0.05)], p, M['brass'], seg=16, col=None)]
        for a in range(5):
            aa = a / 5 * TAU
            parts.append(candle((p[0] + math.cos(aa) * 0.55, p[1] + 0.05, p[2] + math.sin(aa) * 0.55), M['wax'], M['flame'], h=0.3, r=0.05, seg=6))
        make_dyn(K.join(parts), 'HCANDLE_%d' % k)
    sl((-5, Y + 9.8, -110.0), (5, Y + 10.2, -108.0), M['trim'], b=0.04)
    K.marker('photo2', (3.0, Y + 10.9, -109.0))
    # a great fireplace on the west wall
    fz = -80
    sl((-13, Y, fz - 3.5), (-11.4, Y + 5.6, fz - 2.8), M['stone'])
    sl((-13, Y, fz + 2.8), (-11.4, Y + 5.6, fz + 3.5), M['stone'])
    sl((-13, Y + 4.4, fz - 3.6), (-11.2, Y + 5.8, fz + 3.6), M['stone'], b=0.05)
    bx((1.0, 0.3, 7.8), (-12.0, Y + 5.95, fz), M['trim'])
    bx((0.6, 0.6, 5.4), (-12.6, Y + 0.3, fz), M['dark'])
    for k in range(4):
        K.cyl(0.18, 2.6, (-12.1, Y + 0.4 + (k % 2) * 0.2, fz - 1.2 + k * 0.8), M['bark'], seg=8, axis='z', col=None)
    fire = K.mat('fire', 0xffa040, emit=0xff7a20, emit_strength=7.0)
    ember = K.mat('ember', 0xffd070, emit=0xffc040, emit_strength=9.0)
    for k in range(9):
        hh = 0.8 + ((k * 7) % 5) * 0.18
        K.lathe([(0.0, 0), (0.32, 0.12), (0.34, 0.3), (0.22, hh * 0.65), (0.08, hh * 0.9), (0, hh)], (-12.15 + ((k % 3) - 1) * 0.18, Y + 0.55, fz - 2.0 + k * 0.5), fire, seg=8, col=None)
        K.lathe([(0.0, 0), (0.16, 0.08), (0.14, 0.3), (0, hh * 0.55)], (-12.0 + ((k % 2) - 0.5) * 0.2, Y + 0.6, fz - 1.8 + k * 0.45), ember, seg=6, col=None)
    light('fire', (-11.0, Y + 1.6, fz), 0xff8a30, 2.2, 18)
    for (dz, nm) in ((-6, 'portrait'), (6, 'portrait2')):
        portrait('x', -13.0, 1, fz + dz, Y + 4.0, 2.0, 2.6, M[nm], M['brass'])
    portrait('x', -13.0, 1, fz, Y + 8.6, 3.0, 3.6, M['portrait'], M['brass'])
    # suits of armour standing in the corners (static decoys; the live ones are the enemies)
    for (x, z) in ((-11.8, -52.5), (11.8, -52.5), (-11.8, -96.5), (11.8, -96.5)):
        armour(M, (x, Y, z), 1.0, statue=True)
    K.marker('cp_hall', (0, Y, -54))


def candelabra(M, base, s=1.0):
    x, y, z = base
    parts = [K.lathe([(0.22 * s, 0), (0.18 * s, 0.05 * s), (0.05 * s, 0.15 * s), (0.04 * s, 0.7 * s), (0.08 * s, 0.75 * s), (0, 0.78 * s)], base, M['brass'], seg=10, col=None)]
    for d in (-1, 1):
        parts.append(K.tube([(x, y + 0.55 * s, z), (x + d * 0.2 * s, y + 0.5 * s, z), (x + d * 0.32 * s, y + 0.7 * s, z)], 0.02 * s, M['brass'], seg=5))
        parts.append(candle((x + d * 0.32 * s, y + 0.72 * s, z), M['wax'], M['flame'], h=0.28 * s, r=0.035 * s, seg=6))
    parts.append(candle((x, y + 0.78 * s, z), M['wax'], M['flame'], h=0.32 * s, r=0.035 * s, seg=6))
    return K.join(parts)


def armour(M, base, s=1.0, statue=False, dyn=None):
    """A cute suit of armour (enemy or decoy): big helmet with glowing eyes, round body, sword."""
    x, y, z = base
    st = M['iron'] if statue else K.mat('steel', 0x9aa0ac, tex='metal', tile=0.6, rough=0.28, metal=1.0)
    eye = M['flame'] if not statue else M['dark']
    p = []
    for d in (-1, 1):
        p.append(bx((0.28 * s, 0.14 * s, 0.42 * s), (x + d * 0.16 * s, y + 0.07 * s, z + 0.06 * s), st, b=0.05 * s, seg=2))
        p.append(K.lathe([(0.11 * s, 0), (0.13 * s, 0.3 * s), (0.1 * s, 0.55 * s), (0, 0.56 * s)], (x + d * 0.16 * s, y + 0.12 * s, z), st, seg=10, col=None))
        p.append(K.sphere(0.24 * s, (x + d * 0.42 * s, y + 1.32 * s, z), st, seg=12, scale=(1, 0.7, 1)))
        p.append(K.lathe([(0.08 * s, 0), (0.1 * s, 0.25 * s), (0.08 * s, 0.5 * s), (0, 0.5 * s)], (x + d * 0.46 * s, y + 0.82 * s, z), st, seg=8, col=None))
        p.append(bx((0.18 * s, 0.18 * s, 0.2 * s), (x + d * 0.46 * s, y + 0.74 * s, z + 0.04 * s), st, b=0.05 * s, seg=2))
    p.append(K.lathe([(0.0, 0), (0.3 * s, 0.0), (0.36 * s, 0.15 * s), (0.42 * s, 0.45 * s), (0.4 * s, 0.75 * s), (0.3 * s, 0.85 * s), (0, 0.86 * s)], (x, y + 0.62 * s, z), st, seg=16, col=None))
    p.append(K.torus(0.36 * s, 0.03 * s, (x, y + 0.82 * s, z), M['brass'], seg=20, seg2=4))
    p.append(K.lathe([(0.0, 0), (0.28 * s, 0.0), (0.32 * s, 0.25 * s), (0.3 * s, 0.5 * s), (0.2 * s, 0.6 * s), (0, 0.62 * s)], (x, y + 1.45 * s, z), st, seg=16, col=None))
    p.append(bx((0.42 * s, 0.05 * s, 0.05 * s), (x, y + 1.78 * s, z + 0.3 * s), M['dark'], b=0.01))
    for d in (-1, 1):
        p.append(K.sphere(0.04 * s, (x + d * 0.1 * s, y + 1.78 * s, z + 0.31 * s), eye, seg=8))
    p.append(K.tube([(x, y + 2.05 * s, z), (x, y + 2.3 * s, z - 0.1 * s), (x, y + 2.1 * s, z - 0.45 * s), (x, y + 1.85 * s, z - 0.5 * s)], 0.07 * s, M['banner'], seg=6))
    # sword held up in the right hand
    p.append(bx((0.06 * s, 1.0 * s, 0.14 * s), (x + 0.46 * s, y + 1.3 * s, z + 0.2 * s), st, b=0.02 * s, seg=1))
    p.append(bx((0.36 * s, 0.06 * s, 0.08 * s), (x + 0.46 * s, y + 0.8 * s, z + 0.2 * s), M['brass'], b=0.02 * s))
    p.append(K.cyl(0.035 * s, 0.25 * s, (x + 0.46 * s, y + 0.55 * s, z + 0.2 * s), M['leather'], seg=6, col=None))
    # a little shield on the left
    p.append(vext([(x - 0.75 * s, y + 1.25 * s), (x - 0.35 * s, y + 1.25 * s), (x - 0.35 * s, y + 0.95 * s), (x - 0.55 * s, y + 0.65 * s), (x - 0.75 * s, y + 0.95 * s)], 'z', z + 0.25 * s, 0.06 * s, M['banner2']))
    o = K.join(p)
    if statue:
        sl((x - 0.5, y, z - 0.5), (x + 0.5, y + 0.12, z + 0.5), M['stone'], b=0.03, col=None)
        K.col_box((x - 0.5, y, z - 0.5), (x + 0.5, y + 2.2 * s, z + 0.5))
    if dyn:
        make_dyn(o, dyn, origin='bottom')
    return o


# ---------------------------------------------------------------- C: the stair tower (x -12..12, z -112..-136)
def build_stairtower(M, rnd):
    Y = 20.0
    X0, X1, Z0, Z1, TOP = -12, 12, -112, -136, 66
    sl((X0, Y - 1, Z1), (X1, Y, Z0), M['flag'], b=0.0)
    # compass-rose mosaic on the floor
    K.cyl(6.0, 0.02, (0, Y, -124), M['trim'], seg=40, col=None, bevel=0)
    K.extrude([(math.cos(i / 16 * TAU) * (5.6 if i % 2 == 0 else 1.6), -124 + math.sin(i / 16 * TAU) * (5.6 if i % 2 == 0 else 1.6)) for i in range(16)], Y + 0.02, 0.01, M['banner2'], bevel=0, col=None)
    # walls: south (with the hall door), north, west, east (exit door on E2 at z -119, y 46)
    wall('x', X0 - 1, Z0, Z1, Y, TOP, 2.0, M['ashlar'])
    wall('x', X1 + 1, Z0, Z1, Y, 46, 2.0, M['ashlar'])
    wall('x', X1 + 1, Z0, Z1, 46, TOP, 2.0, M['ashlar'], doors=[(-119, 3.6, 3.4)])
    wall('z', Z1 - 1, X0 - 2, X1 + 2, Y, TOP, 2.0, M['ashlar'])
    sl((X0 - 2, Y + 22, -111.5), (X1 + 2, TOP, -110.5), M['ashlar'])
    # corner pillars (clustered columns)
    for (x, z) in ((X0, Z0), (X1, Z0), (X0, Z1), (X1, Z1)):
        for (dx, dz) in ((0.5, 0.0), (0.0, -0.5), (0.4, -0.4)):
            sx = 1 if x < 0 else -1
            sz = -1 if z > -124 else 1
            K.cyl(0.32, TOP - Y, (x + sx * dx, Y, z + sz * -dz), M['trim'], seg=10, col=None)
    # ceiling: a ribbed vault (flat + ribs) with a moon-glow oculus
    sl((X0 - 1, TOP, Z1 - 1), (X1 + 1, TOP + 1.0, Z0 + 1), M['ashlar'], b=0.0, col=None)
    for d in (-1, 1):
        K.tube([(X0, TOP - 0.2, -124 + d * 0), (0, TOP - 0.5, -124), (X1, TOP - 0.2, -124)], 0.3, M['trim'], seg=6)
        K.tube([(0, TOP - 0.2, Z0), (0, TOP - 0.5, -124), (0, TOP - 0.2, Z1)], 0.3, M['trim'], seg=6)
        K.tube([(X0, TOP - 0.2, Z0), (0, TOP - 0.5, -124), (X1, TOP - 0.2, Z1)], 0.25, M['trim'], seg=6)
        K.tube([(X1, TOP - 0.2, Z0), (0, TOP - 0.5, -124), (X0, TOP - 0.2, Z1)], 0.25, M['trim'], seg=6)
    K.cyl(2.4, 0.1, (0, TOP - 0.2, -124), M['moon'], seg=24, col=None)
    K.torus(2.5, 0.2, (0, TOP - 0.25, -124), M['brass'], seg=32, seg2=6)
    # a great iron chandelier on a chain
    K.tube([(0, TOP - 0.3, -124), (0, 58, -124)], 0.06, M['iron'], seg=5)
    K.torus(3.0, 0.1, (0, 57, -124), M['iron'], seg=32, seg2=6)
    K.torus(1.6, 0.08, (0, 57.6, -124), M['iron'], seg=24, seg2=6)
    for i in range(12):
        a = i / 12 * TAU
        K.tube([(0, 58, -124), (math.cos(a) * 3.0, 57, -124 + math.sin(a) * 3.0)], 0.03, M['iron'], seg=4)
        candle((math.cos(a) * 3.0, 57.1, -124 + math.sin(a) * 3.0), M['wax'], M['flame'], h=0.5, r=0.07, seg=6)
    light('chand', (0, 56, -124), 0xffb766, 1.6, 22)
    # high windows and the moving-portrait gallery
    for (axis, c, out) in (('x', X0, 1), ('x', X1, -1), ('z', Z1, 1)):
        for u in ((-118, -130) if axis == 'x' else (-6, 6)):
            window(axis, c, out, u, 50, 2.2, 6.5, M['glass'], M['trim'])
    k = 0
    for (axis, c, out, us, ys) in (('x', X0, 1, (-115, -128.5, -133), (23, 30, 33, 43, 52)), ('x', X1, -1, (-115, -126, -133), (24, 29, 37, 42, 50)), ('z', Z1, 1, (-8, -2.5, 3, 8.5), (24, 31, 45, 55)), ('z', Z0 - 0.5, -1, (-8, 8), (25, 33, 41))):
        for u in us:
            for yy in ys:
                k += 1
                w, h = (1.6, 2.1) if k % 3 else (2.2, 2.9)
                portrait(axis, c, out, u + rnd.uniform(-0.4, 0.4), yy + rnd.uniform(-0.6, 0.6), w, h, M['portrait' if k % 2 else 'portrait2'], M['brass'])
    # landings with balustrades
    def landing(x0, x1, z0, z1, top, name):
        sl((x0, top - 0.8, z1), (x1, top, z0), M['stone'], b=0.05)
        # corbels below
        for zz in [z1 + 0.8 + i * ((z0 - z1 - 1.6) / 3) for i in range(4)]:
            xx = x1 - 0.6 if x0 < 0 else x0 + 0.6
            K.lathe([(0.2, 0), (0.5, 0.6), (0.5, 1.4), (0, 1.4)], (xx, top - 2.2, zz), M['trim'], seg=8, col=None)
        edge = x1 if x0 < 0 else x0
        bx((0.25, 0.12, z0 - z1), (edge - (0.12 if x0 < 0 else -0.12), top + 0.95, (z0 + z1) / 2), M['trim'])
        for zz in [z1 + 0.3 + i * 0.6 for i in range(int((z0 - z1 - 0.6) / 0.6) + 1)]:
            K.lathe([(0.08, 0), (0.12, 0.2), (0.06, 0.5), (0.1, 0.8), (0.06, 0.9), (0, 0.9)], (edge - (0.12 if x0 < 0 else -0.12), top, zz), M['trim'], seg=6, col=None)
        K.marker('cp_' + name, ((x0 + x1) / 2, top, (z0 + z1) / 2))
    landing(X0, -7, -114, -124.5, 26.5, 'W1')
    landing(7, X1, -125.5, -135.6, 33, 'E1')
    landing(X0, -7, -125.5, -135.6, 39.5, 'W2')
    landing(7, X1, -113, -124.5, 46, 'E2')
    # balustrade colliders only along the open sides that are NOT where staircases dock (cam ignores)
    # staircases: S1 static (floor -> W1), S2/S4 slide in z, S3 moves up/down
    def flight(name, x_low, x_high, y_low, y_high, zc, dyn=True, w=3.0):
        """A staircase flight rising from x_low (y_low) to x_high (y_high)."""
        n = 14
        parts = []
        L = abs(x_high - x_low)
        sgn = 1 if x_high > x_low else -1
        for i in range(n):
            t0 = i / n
            xa = x_low + sgn * L * t0
            yy = y_low + (y_high - y_low) * (i + 1) / n
            parts.append(bx((L / n + 0.02, 0.18, w), (xa + sgn * L / n / 2, yy - 0.09, zc), M['stone'], b=0.03))
            parts.append(bx((0.04, (y_high - y_low) / n, w * 0.98), (xa, yy - (y_high - y_low) / n / 2, zc), M['trim'], b=0.0))
        # stringers (sloped beams) under both sides
        for s in (-1, 1):
            parts.append(K.tube([(x_low, y_low - 0.25, zc + s * (w / 2 - 0.1)), (x_high, y_high - 0.25, zc + s * (w / 2 - 0.1))], 0.18, M['oak'], seg=6))
            parts.append(K.tube([(x_low, y_low + 0.95, zc + s * (w / 2 - 0.05)), (x_high, y_high + 0.95, zc + s * (w / 2 - 0.05))], 0.05, M['brass'], seg=5))
            for i in range(0, n + 1, 2):
                t = i / n
                parts.append(K.cyl(0.035, 0.95, (x_low + sgn * L * t, y_low + (y_high - y_low) * t, zc + s * (w / 2 - 0.05)), M['brass'], seg=5, col=None))
        # a glow underneath (they float by magic)
        parts.append(K.tube([(x_low, y_low - 0.5, zc), (x_high, y_high - 0.5, zc)], 0.06, M['magic'], seg=5))
        o = K.join(parts)
        if dyn:
            make_dyn(o, name)
        return o
    flight('S1', 4, -7, Y, 26.5, -115.5, dyn=False)
    K.col_ramp((-7, Y, -117), (4, 26.5, -114), axis='x', up=-1)
    flight('STAIR_S2', -7, 7, 26.5, 33, -120)
    flight('STAIR_S3', 7, -7, 33, 39.5, -130.6, w=2.8)
    flight('STAIR_S4', -7, 7, 39.5, 46, -133.6, w=2.9)
    # the timed button on W2 and the portcullis on E2's door (x = 12, z -117.2..-120.8)
    button(M, 'tower', (-10.5, 39.5, -128.0))
    port = [bx((0.12, 3.8, 0.12), (12.3, 46 + 1.9, z), M['iron']) for z in (-117.4, -118.1, -118.8, -119.5, -120.2, -120.9)]
    port += [bx((0.12, 0.12, 3.8), (12.3, 46 + y, -119.15), M['iron']) for y in (0.7, 1.8, 2.9)]
    port += [K.cyl(0.05, 0.25, (12.3, 46 - 0.1, z), M['iron'], seg=5, r2=0.0, col=None) for z in (-117.4, -118.8, -120.2)]
    make_dyn(K.join(port), 'DOOR_tower')
    # the passage to the library and its lever (x 12..20)
    sl((12, 45, -116.5), (20, 46, -121.5), M['flag'], b=0.0)
    sl((12, 46, -116.0), (20, 52, -116.5), M['ashlar'])
    sl((12, 46, -121.5), (20, 52, -122.0), M['ashlar'])
    sl((12, 50.5, -122.0), (20, 52.5, -116.0), M['ashlar'])
    lever(M, 'tower', (16.0, 46, -121.0))
    lantern((17.5, 48.4, -116.5), M['iron'], M['glowwarm'], 0.7)
    light('passage', (17.5, 49, -117), 0xffb766, 1.0, 10)
    K.marker('cp_tower', (0, Y, -114.5))


def button(M, name, pos):
    """A timed button: brass mushroom in a stone ring (dyn BT_name)."""
    x, y, z = pos
    K.lathe([(0.9, 0), (0.95, 0.08), (0.8, 0.14), (0, 0.14)], pos, M['trim'], seg=20, col=None)
    top = K.join([K.lathe([(0.62, 0), (0.62, 0.08), (0.5, 0.16), (0, 0.17)], (x, y + 0.1, z), M['banner'], seg=20, col=None),
                  K.torus(0.5, 0.03, (x, y + 0.2, z), M['brass'], seg=20, seg2=4)])
    make_dyn(top, 'BT_' + name)


# ---------------------------------------------------------------- D: the library (x 20..64, z -100..-146, y 46)
RUNE_SPOTS = [  # (letter, position number, wall axis, face, out, u, y)
    ('N', 1, 'z', -114.0, 1, 32.0, 49.8),
    ('O', 2, 'z', -100.0, -1, 47.0, 57.5),
    ('I', 3, 'x', 20.0, 1, -106.0, 57.0),
    ('R', 4, 'x', 64.0, -1, -110.0, 50.0),
]


def build_library(M, rnd):
    Y = 46.0
    X0, X1, Z0, Z1, TOP = 20, 64, -100, -146, 70
    sl((X0, Y - 1, Z1), (X1, Y, Z0), M['oak'], b=0.0)
    bx((X1 - X0 - 2, 0.02, 6), ((X0 + X1) / 2, Y + 0.01, -119), M['carpet'], b=0)
    # walls (entry from the tower passage at x = 20, z -119; secret door south at x 57..61)
    wall('x', X0 - 1, Z0 + 1, Z1 - 1, Y - 26, Y, 2.0, M['ashlar'])
    wall('x', X0 - 1, Z0 + 1, Z1 - 1, Y, TOP, 2.0, M['ashlar'], doors=[(-119, 4.4, 3.6)], k=0.75)
    wall('x', X1 + 1, Z0 + 1, Z1 - 1, Y - 26, TOP, 2.0, M['ashlar'])
    wall('z', Z0 + 1, X0 - 2, X1 + 2, Y - 26, TOP, 2.0, M['ashlar'])
    wall('z', Z1 - 1, X0 - 2, X1 + 2, Y - 26, Y, 2.0, M['ashlar'])
    wall('z', Z1 - 1, X0 - 2, X1 + 2, Y, TOP, 2.0, M['ashlar'], doors=[(59, 3.6, 3.0)], k=0.75)
    # coffered wooden ceiling with beams
    sl((X0 - 2, TOP, Z1 - 2), (X1 + 2, TOP + 0.6, Z0 + 2), M['wood'], b=0.0, col=None)
    for x in range(X0 + 4, X1, 6):
        bx((0.6, 0.9, Z0 - Z1), (x, TOP - 0.45, (Z0 + Z1) / 2), M['oak'])
    for z in range(Z1 + 4, Z0, 6):
        bx((X1 - X0, 0.6, 0.5), ((X0 + X1) / 2, TOP - 0.3, z), M['oak'])
    # tall windows high up
    for x in (26, 36, 48, 58):
        window('z', Z0, -1, x, 60, 2.4, 6, M['glass'], M['trim'])
        window('z', Z1, 1, x - 3 if x == 58 else x, 60, 2.4, 6, M['glass'], M['trim'])
    window('x', X1, -1, -123, 59, 3.0, 7, M['glass'], M['trim'])
    # the gallery (y 53.5) around the walls, 3 m deep, with railing
    GY = 53.5
    for (mn, mx) in (((X0, GY - 0.5, Z0 - 3), (X1, GY, Z0)), ((X0, GY - 0.5, Z1), (X1, GY, Z1 + 3)), ((X0, GY - 0.5, Z1 + 3), (X0 + 3, GY, -123)), ((X0, GY - 0.5, -115), (X0 + 3, GY, Z0 - 3)), ((X1 - 3, GY - 0.5, Z1 + 3), (X1, GY, Z0 - 3))):
        sl(mn, mx, M['oak'], b=0.03)
    def rail(p0, p1):
        K.tube([(p0[0], GY + 1.0, p0[1]), (p1[0], GY + 1.0, p1[1])], 0.06, M['oak'], seg=6)
        d = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        for i in range(int(d / 0.8) + 1):
            t = i / max(1, int(d / 0.8))
            K.cyl(0.04, 1.0, (p0[0] + (p1[0] - p0[0]) * t, GY, p0[1] + (p1[1] - p0[1]) * t), M['oak'], seg=6, col=None)
    rail((27.0, Z0 - 3), (X1 - 3, Z0 - 3))
    rail((X0 + 3, Z1 + 3), (X1 - 3, Z1 + 3))
    rail((X0 + 3, Z0 - 3), (X0 + 3, -115))
    rail((X0 + 3, -123), (X0 + 3, Z1 + 3))
    rail((X1 - 3, Z0 - 3), (X1 - 3, -124))
    rail((X1 - 3, -128), (X1 - 3, Z1 + 3))
    for (a, b) in (((27.0, GY, Z0 - 3), (X1 - 3, GY + 1.1, Z0 - 2.9)), ((X0 + 3, GY, Z1 + 2.9), (X1 - 3, GY + 1.1, Z1 + 3)), ((X0 + 2.9, GY, -115), (X0 + 3.1, GY + 1.1, Z0 - 3)), ((X0 + 2.9, GY, Z1 + 3), (X0 + 3.1, GY + 1.1, -123)), ((X1 - 3.1, GY, Z0 - 3), (X1 - 2.9, GY + 1.1, -124)), ((X1 - 3.1, GY, -128), (X1 - 2.9, GY + 1.1, Z1 + 3))):
        K.col_box(a, b, cam=0)
    # columns holding the gallery
    for x in range(X0 + 5, X1 - 2, 6):
        for z in (Z0 - 3, Z1 + 3):
            K.lathe([(0.4, 0), (0.3, 0.3), (0.25, GY - Y - 0.9), (0.4, GY - Y - 0.5), (0, GY - Y - 0.5)], (x, Y, z), M['oak'], seg=10)
    # two staircases up to the gallery: west side going north, east side going south
    K.col_ramp((X0 + 0.2, Y, -112), (X0 + 2.8, GY, -98.0 - 5.0), axis='z', up=-1) if False else None
    stair_x = [(X0 + 1.5, -123.2, -114.8)]
    for i in range(12):
        z0 = -112.0 + i * 0.7
        z1 = z0 + 0.7 if i < 11 else -103.0
        sl((23.6, Y, z0), (26.4, Y + (i + 1) * (GY - Y) / 12, z1), M['oak'], b=0.02, col=None)
    K.col_ramp((23.6, Y, -112.0), (26.4, GY, -104.3), axis='z', up=1)
    K.col_box((23.6, Y, -104.3), (26.4, GY, -103.0))
    for x in (23.55, 26.45):
        K.tube([(x, Y + 1.0, -112.0), (x, GY + 1.0, -104.3)], 0.05, M['brass'], seg=5)
    # (the staircase runs from z -114.8 down to -123.2 along the west wall, rising towards -z)
    # bookshelves: rows running along z, both sides of the central aisle (z -116..-122)
    def shelf(x, z0, z1, h=7.5, double=True):
        sl((x - 0.7, Y, z1), (x + 0.7, Y + h, z0), M['oak'], b=0.03)
        for zz in (z0, z1):
            sl((x - 0.75, Y, zz - 0.15), (x + 0.75, Y + h + 0.3, zz + 0.15), M['oak'], b=0.04, col=None)
        sl((x - 0.8, Y + h, z1 - 0.2), (x + 0.8, Y + h + 0.35, z0 + 0.2), M['oak'], b=0.05, col=None)
        for s in ((-1, 1) if double else (1,)):
            K.plane((z0 - z1 - 0.3, h - 0.2), (x + s * 0.71, Y + h / 2, (z0 + z1) / 2), M['books'], yaw=s * math.pi / 2, pitch=90)
        for k in range(1, int(h / 0.5)):
            bx((1.5, 0.05, z0 - z1), (x, Y + k * 0.5 + 0.0, (z0 + z1) / 2), M['oak'], b=0.0)
    for x in (26, 32, 38, 44, 50):
        if x > 26:
            shelf(x, -101.5, -114.0)
        shelf(x, -124.0, -144.5 if x < 50 else -138)
    # shelves against the gallery walls (above and below)
    for (x0, x1) in ((X0 + 4, X1 - 4),):
        for z in (Z0 + 0.05, Z1 - 0.05):
            for yy, hh in ((GY, 6.0),):
                K.plane((x1 - x0, hh), ((x0 + x1) / 2, yy + hh / 2, z + (-0.05 if z > -120 else 0.05)), M['books'], yaw=0 if z < -120 else math.pi, pitch=90)
    # reading tables with green lamps, globes, a big atlas and candles
    glass_green = K.mat('greenlamp', 0x60c080, emit=0x70ff9a, emit_strength=2.0, rough=0.2)
    for (x, z) in ((29, -119), (41, -119), (53, -119)):
        sl((x - 2.2, Y + 0.8, z - 1.1), (x + 2.2, Y + 0.95, z + 1.1), M['oak'], b=0.04)
        for (dx, dz) in ((-2, -0.9), (2, -0.9), (-2, 0.9), (2, 0.9)):
            K.lathe([(0.08, 0), (0.12, 0.1), (0.06, 0.4), (0.09, 0.7), (0, 0.8)], (x + dx, Y, z + dz), M['oak'], seg=8, col=None)
        for dx in (-1.2, 1.2):
            K.cyl(0.03, 0.45, (x + dx, Y + 0.95, z - 0.6), M['brass'], seg=6, col=None)
            K.cyl(0.25, 0.18, (x + dx, Y + 1.4, z - 0.6), glass_green, seg=12, r2=0.12, col=None)
            light('lib_%d_%d' % (x, dx > 0), (x + dx, Y + 1.6, z - 0.4), 0xa8ffb0, 0.9, 9)
        for k in range(4):
            bx((0.5, 0.08 + 0.02 * k, 0.36), (x - 0.4 + k * 0.3, Y + 1.0 + 0.04 * k, z + 0.3), M['leather' if k % 2 else 'banner2'], yaw=rnd.uniform(-0.4, 0.4))
        bx((1.1, 0.02, 0.8), (x + 0.6, Y + 0.97, z + 0.2), M['paper'], yaw=0.1)
        for s in (-1, 1):
            sl((x - 1.8, Y + 0.45, z + s * 1.6 - 0.25), (x + 1.8, Y + 0.55, z + s * 1.6 + 0.25), M['oak'], b=0.02, col=None)
        K.col_box((x - 2.2, Y, z - 1.1), (x + 2.2, Y + 0.95, z + 1.1))
    for (x, z) in ((23.5, -106), (35, -116.6)):
        K.lathe([(0.4, 0), (0.1, 0.1), (0.06, 0.8), (0.12, 0.9), (0, 0.9)], (x, Y, z), M['oak'], seg=10, col=None)
        K.sphere(0.5, (x, Y + 1.4, z), M['banner2'], seg=16)
        K.torus(0.56, 0.025, (x, Y + 1.4, z), M['brass'], seg=24, seg2=4, axis='x')
    # the forbidden section: iron fence x = 54 (z -124..-146) and z = -124 (x 54..64), gate at z -134..-138
    FX = 54.5
    for (z0, z1) in ((-124, -133.4), (-138.6, -146)):
        for z in [z0 - i * 0.5 for i in range(int((z0 - z1) / 0.5) + 1)]:
            K.cyl(0.04, 3.6, (FX, Y, z), M['iron'], seg=6, col=None)
            K.cyl(0.05, 0.25, (FX, Y + 3.6, z), M['iron'], seg=5, r2=0.0, col=None)
        for yy in (0.3, 1.8, 3.3):
            K.tube([(FX, Y + yy, z0), (FX, Y + yy, z1)], 0.05, M['iron'], seg=5)
        K.col_box((FX - 0.1, Y, z1), (FX + 0.1, Y + 7.5, z0), cam=0)
    for x in [FX + i * 0.5 for i in range(int((X1 - FX) / 0.5) + 1)]:
        K.cyl(0.04, 3.6, (x, Y, -124), M['iron'], seg=6, col=None)
        K.cyl(0.05, 0.25, (x, Y + 3.6, -124), M['iron'], seg=5, r2=0.0, col=None)
    for yy in (0.3, 1.8, 3.3):
        K.tube([(FX, Y + yy, -124), (X1, Y + yy, -124)], 0.05, M['iron'], seg=5)
    K.col_box((FX, Y, -124.1), (X1, Y + 7.5, -123.9), cam=0)
    K.col_box((FX - 0.1, Y + 3.6, -138.6), (FX + 0.1, Y + 7.5, -133.4), cam=0)
    gate = []
    for z in [-133.6 - i * 0.4 for i in range(13)]:
        gate.append(K.cyl(0.045, 3.4, (FX, Y, z), M['iron'], seg=6, col=None))
    for yy in (0.4, 1.7, 3.0):
        gate.append(K.tube([(FX, Y + yy, -133.5), (FX, Y + yy, -138.5)], 0.05, M['iron'], seg=5))
    for k in range(5):
        gate.append(K.torus(0.12, 0.03, (FX + 0.05, Y + 1.7, -135.0 - k * 0.25), M['iron'], seg=8, seg2=4, axis='z' if k % 2 else 'x'))
    gate.append(bx((0.2, 0.6, 0.5), (FX + 0.1, Y + 1.5, -136), M['brass'], b=0.04))
    make_dyn(K.join(gate), 'DOOR_forbidden')
    K.text('RESTRICTED', (FX - 0.12, Y + 4.2, -136), 0.45, M['brass'], yaw=-math.pi / 2, depth=0.04)
    # the rune key tablet next to the gate
    tab = vext([(-131.5, Y + 0.8), (-128.0, Y + 0.8), (-128.0, Y + 4.3), (-131.5, Y + 4.3)], 'x', FX - 0.6, 0.25, M['runekey'])
    fit_uv(tab)
    bx((0.6, 0.6, 3.9), (FX - 0.6, Y + 0.4, -129.75), M['stone'])
    # inside: dark shelves with chained books, a lectern with a glowing tome, the secret shelf door
    for x in (58, 62):
        sl((x - 0.6, Y, -146), (x + 0.6, Y + 6, -140) if x == 62 else (x + 0.6, Y + 6, -141), M['wood'], b=0.03)
    for z in (-127, -131):
        sl((57, Y, z - 0.6), (63.5, Y + 6, z + 0.6), M['wood'], b=0.03)
        K.plane((6.3, 5.8), (60.25, Y + 3, z + 0.61), M['books'], pitch=90)
        for k in range(5):
            K.tube([(57.2 + k * 1.3, Y + 1 + k * 0.7, z + 0.7), (57.8 + k * 1.3, Y + 0.6 + k * 0.7, z + 0.8), (58.4 + k * 1.3, Y + 1 + k * 0.7, z + 0.7)], 0.03, M['iron'], seg=4)
    K.lathe([(0.45, 0), (0.3, 0.2), (0.15, 0.3), (0.15, 1.1), (0.4, 1.2), (0, 1.2)], (58.5, Y, -136), M['iron'], seg=10)
    bx((1.0, 0.12, 0.7), (58.5, Y + 1.28, -136), M['leather'], yaw=0.2)
    bx((0.9, 0.04, 0.62), (58.5, Y + 1.36, -136), M['magic'], yaw=0.2)
    light('tome', (58.5, Y + 2.0, -136), 0xb890ff, 1.2, 10)
    # the secret door: a bookshelf at the south wall (x 57..61) that slides aside
    sd = [bx((3.8, 3.4, 0.6), (59, Y + 1.7, -145.5), M['oak'], b=0.03)]
    sd.append(K.plane((3.4, 3.0), (59, Y + 1.7, -145.19), M['books'], pitch=90))
    sd.append(bx((0.2, 0.4, 0.3), (60.4, Y + 1.9, -145.1), M['banner']))
    make_dyn(K.join(sd), 'DOOR_secret')
    lever(M, 'book', (60.6, Y, -143.0))
    # hidden runes with their numbers (Notice)
    rune_m = K.mat('runeglow', 0xd9c2ff, emit=0xb48cff, emit_strength=3.0, rough=0.3)
    from textures import ACADEMY_RUNES
    numer = {1: 'I', 2: 'II', 3: 'III', 4: 'IV'}
    for (letter, nr, axis, face, out, u, y) in RUNE_SPOTS:
        parts = []
        for stroke in ACADEMY_RUNES[letter]:
            pts = [gp(axis, u - 0.6 + px * 1.2, y - 0.7 + py * 1.4, face + out * 0.12) for (px, py) in stroke]
            if len(pts) == 2:
                parts.append(K.tube(pts, 0.07, rune_m, seg=5))
            else:
                for a, b in zip(pts, pts[1:]):
                    parts.append(K.tube([a, b], 0.07, rune_m, seg=5))
        t = K.text(numer[nr], gp(axis, u, y - 1.25, face + out * 0.12), 0.45, rune_m, depth=0.03,
                   yaw=(0 if out > 0 else math.pi) if axis == 'z' else (math.pi / 2 if out > 0 else -math.pi / 2))
        parts.append(t)
        make_dyn(K.join(parts), 'RUNE_%d' % nr)
    # candles and lanterns
    for (x, z) in ((23, -103), (61, -103), (23, -143), (36, -127)):
        candelabra(M, (x, Y, z), 2.4)
        light('libc_%d_%d' % (x, z), (x, Y + 2.6, z), 0xffb766, 1.1, 12)
    for (x, z) in ((30, -101), (54, -101), (30, -145)):
        lantern((x, GY + 3.0, z + (0.4 if z > -120 else -0.4)), M['iron'], M['glowwarm'], 0.8)
    # floating books near the ceiling (decor)
    for i in range(18):
        x, y, z = rnd.uniform(24, 60), rnd.uniform(60, 66), rnd.uniform(-104, -142)
        b = bx((0.5, 0.08, 0.36), (x, y, z), M['leather' if i % 2 else 'banner2'], yaw=rnd.uniform(0, TAU))
    K.marker('cp_library', (23.5, Y, -119))
    K.marker('lock_pos', (FX - 0.6, Y, -136))


# ---------------------------------------------------------------- E: potions classroom (x 28..64, z -154..-182, y 42)
def build_potions(M, rnd):
    Y = 42.0
    X0, X1, Z0, Z1, TOP = 28, 64, -154, -182, 54
    # stair corridor from the secret door (x 57..61, z -146 .. -154) down to y 42
    sl((56.5, Y - 1, -148), (61.5, Y, -154), M['flag'], b=0)
    for i in range(10):
        z0 = -148.0 - i * 0.6
        sl((57, Y, z0 - 0.62), (61, Y + 4.0 - i * 0.4, z0), M['stone'], b=0.02, col=None)
    K.col_ramp((57, Y, -154), (61, Y + 4.0, -148.0), axis='z', up=1)
    sl((56.0, Y, -146), (57.0, Y + 8, -154), M['ashlar'])
    sl((61.0, Y, -146), (62.0, Y + 8, -154), M['ashlar'])
    sl((56.0, Y + 7.5, -146), (62.0, Y + 8.5, -154), M['ashlar'], col=None)
    # room shell: floor, walls, vault
    sl((X0, Y - 1, Z1), (X1, Y, Z0), M['flag'], b=0.0)
    wall('z', Z0 - 1 + 2, X0 - 2, X1 + 2, Y, TOP, 2.0, M['ashlar'], doors=[(59, 4.0, 4.2)], k=0.75) if False else None
    wall('z', Z0 + 1, X0 - 2, 57, Y - 22, TOP, 2.0, M['ashlar'])
    wall('z', Z0 + 1, 61, X1 + 2, Y - 22, TOP, 2.0, M['ashlar'])
    sl((57, Y + 8, Z0), (61, TOP, Z0 + 2), M['ashlar'])
    wall('z', Z1 - 1, X0 - 2, X1 + 2, Y - 22, Y, 2.0, M['ashlar'])
    wall('z', Z1 - 1, X0 - 2, X1 + 2, Y, TOP, 2.0, M['ashlar'], doors=[(46, 4.0, 3.6)], k=0.75)
    wall('x', X0 - 1, Z0, Z1, Y - 22, TOP, 2.0, M['ashlar'])
    wall('x', X1 + 1, Z0, -163.5, Y - 22, TOP, 2.0, M['ashlar'])
    wall('x', X1 + 1, -166.5, Z1, Y - 22, TOP, 2.0, M['ashlar'])
    sl((X1, Y - 22, -166.5), (X1 + 2, Y, -163.5), M['ashlar'])
    sl((X1, Y + 4.0, -166.5), (X1 + 2, TOP, -163.5), M['ashlar'])
    # groin vault: a dark plaster ceiling + diagonal ribs on columns
    sl((X0 - 1, TOP, Z1 - 1), (X1 + 1, TOP + 0.5, Z0 + 1), M['stone'], b=0.0, col=None)
    for x in (34, 40, 46, 52, 58):
        for z in (-161, -168, -175):
            K.lathe([(0.55, 0), (0.45, 0.4), (0.35, 0.6), (0.32, 8.4), (0.5, 8.8), (0.6, 9.2), (0, 9.2)], (x, Y, z), M['stone'], seg=10) if (x, z) not in ((46, -168),) and z != -168 else None
            K.tube([(x - 6, TOP - 0.2, z - 7), (x, Y + 10.5, z), (x + 6, TOP - 0.2, z + 7)], 0.22, M['trim'], seg=5) if z != -168 else None
    for z in (-161, -175):
        for x in (34, 40, 52, 58):
            K.col_cyl((x, Y, z), 0.5, 9.2)
    # the great cauldron on a hearth (x 46, z -168) with green fire
    cx, cz = 46.0, -168.0
    K.lathe([(3.0, 0), (3.1, 0.2), (2.9, 0.5), (0, 0.5)], (cx, Y, cz), M['stone'], seg=24)
    fire = K.mat('greenfire', 0x7aff6a, emit=0x40ff50, emit_strength=6.0)
    for k in range(9):
        a = k / 9 * TAU
        K.lathe([(0.0, 0), (0.3, 0.2), (0.18, 0.8), (0, 1.3)], (cx + math.cos(a) * 1.0, Y + 0.5, cz + math.sin(a) * 1.0), fire, seg=6, col=None)
    for d in range(3):
        a = d / 3 * TAU
        K.tube([(cx + math.cos(a) * 1.8, Y + 0.5, cz + math.sin(a) * 1.8), (cx + math.cos(a) * 1.6, Y + 1.4, cz + math.sin(a) * 1.6)], 0.14, M['iron'], seg=6)
    K.lathe([(0.0, 0), (1.2, 0.1), (1.9, 0.6), (2.15, 1.4), (2.0, 2.2), (1.8, 2.5), (1.95, 2.6), (1.95, 2.75), (1.7, 2.7), (0, 2.6)], (cx, Y + 1.2, cz), M['iron'], seg=28, col=None)
    K.col_cyl((cx, Y, cz), 2.1, 3.9)
    K.cyl(1.72, 0.05, (cx, Y + 3.75, cz), M['potion'], seg=28, col=None)
    for k in range(7):
        K.sphere(rnd.uniform(0.12, 0.28), (cx + rnd.uniform(-1.2, 1.2), Y + 3.82, cz + rnd.uniform(-1.2, 1.2)), M['potion'], seg=8, scale=(1, 0.5, 1))
    K.torus(0.4, 0.06, (cx + 2.0, Y + 3.3, cz), M['iron'], seg=12, seg2=4, axis='z')
    K.tube([(cx + 0.4, Y + 3.9, cz), (cx - 0.4, Y + 5.2, cz + 0.3)], 0.06, M['oak'], seg=5)
    light('cauldron', (cx, Y + 4.5, cz), 0x60ff70, 2.0, 18)
    # a hood + chimney over it
    K.lathe([(3.4, 0), (1.2, 3.0), (1.0, 6.0), (0, 6.0)], (cx, Y + 6.0, cz), M['iron'], seg=20, col=None, cap=False)
    # the lectern with the recipe book
    lx, lz = 40.5, -163.0
    K.lathe([(0.6, 0), (0.4, 0.2), (0.2, 0.3), (0.2, 1.3), (0.5, 1.4), (0, 1.4)], (lx, Y, lz), M['oak'], seg=10)
    bx((2.6, 0.1, 1.7), (lx, Y + 1.5, lz), M['oak'])
    pg = xform(K.box((2.4, 0.04, 1.55), (lx, Y + 1.57, lz), M['recipe'], bevel=0, col=None), (lx, Y + 1.57, lz), rot=(math.radians(-18), 0, 0))
    fit_uv(pg)
    candle((lx + 1.4, Y + 1.55, lz - 0.6), M['wax'], M['flame'], h=0.4, r=0.06)
    light('recipe', (lx, Y + 2.6, lz + 0.5), 0xffc070, 1.0, 8)
    # student desks with little cauldrons
    for row, z in enumerate((-159.5, -176.5)):
        for x in (32, 38, 54, 60):
            sl((x - 2.0, Y + 0.85, z - 0.8), (x + 2.0, Y + 1.0, z + 0.8), M['oak'], b=0.03)
            for (dx, dz) in ((-1.8, -0.6), (1.8, -0.6), (-1.8, 0.6), (1.8, 0.6)):
                K.cyl(0.07, 0.85, (x + dx, Y, z + dz), M['oak'], seg=6, col=None)
            K.col_box((x - 2, Y, z - 0.8), (x + 2, Y + 1.0, z + 0.8))
            for dx in (-1.0, 1.0):
                K.lathe([(0.0, 0), (0.25, 0.05), (0.33, 0.25), (0.28, 0.45), (0.3, 0.5), (0, 0.48)], (x + dx, Y + 1.0, z), M['iron'], seg=12, col=None)
                K.cyl(0.26, 0.02, (x + dx, Y + 1.43, z), M['potion'] if (x + row) % 3 else M['magic'], seg=12, col=None)
            bx((0.8, 0.05, 0.5), (x, Y + 1.03, z + 0.3), M['paper'], yaw=rnd.uniform(-0.3, 0.3))
    # wall shelves full of jars (both long walls), herbs hanging from the vault
    jar_ms = [K.mat('jar_r', 0xff6070, emit=0xff3050, emit_strength=1.2, rough=0.1), K.mat('jar_b', 0x60a0ff, emit=0x3070ff, emit_strength=1.2, rough=0.1), M['potion'], K.mat('jar_y', 0xffd060, emit=0xffb020, emit_strength=1.2, rough=0.1)]
    jar_t = [tpl(K.lathe([(0.0, 0), (0.16, 0.0), (0.18, 0.2), (0.12, 0.34), (0.06, 0.38), (0.07, 0.45), (0, 0.45)], (0, -300, 0), jm, seg=10, col=None)) for jm in jar_ms]
    for (axis, face, out) in (('x', X0, 1), ('x', X1, -1)):
        for z0 in (-156, -170):
            for k in range(5):
                yy = Y + 0.9 + k * 1.0
                mn = gp(axis, z0, yy - 0.08, face)
                mx = gp(axis, z0 - 10, yy, face + out * 0.7)
                sl([min(mn[i], mx[i]) for i in range(3)], [max(mn[i], mx[i]) for i in range(3)], M['oak'], b=0.02, col=None)
                for j in range(14):
                    if rnd.random() < 0.25:
                        continue
                    p = gp(axis, z0 - 0.4 - j * 0.68, yy, face + out * 0.35)
                    K.copy(jar_t[rnd.randrange(4)], pos=p, scale=rnd.uniform(0.8, 1.4))
    for t in jar_t:
        drop(t)
    for i in range(16):
        x, z = rnd.uniform(31, 61), rnd.uniform(-157, -179)
        K.tube([(x, TOP, z), (x, TOP - 2.0, z)], 0.015, M['straw'], seg=3)
        for k in range(5):
            a = k / 5 * TAU
            K.tube([(x, TOP - 2.0, z), (x + math.cos(a) * 0.25, TOP - 2.7, z + math.sin(a) * 0.25)], 0.03, M['leaf'], seg=3)
    # ---- ingredient spots
    # 1. moonstone (Nico) in an iron-bound cupboard on the west wall (breakable)
    cup = [bx((1.2, 2.4, 2.2), (X0 + 0.6, Y + 1.2, -165), M['oak'], b=0.04, seg=2)]
    cup += [bx((0.1, 2.2, 0.1), (X0 + 1.22, Y + 1.2, -165 + d), M['iron']) for d in (-0.9, 0, 0.9)]
    cup += [bx((0.1, 0.1, 2.2), (X0 + 1.22, Y + yy, -165), M['iron']) for yy in (0.4, 1.2, 2.0)]
    cup.append(bx((0.15, 0.4, 0.3), (X0 + 1.27, Y + 1.25, -165), M['brass']))
    make_dyn(K.join(cup), 'BRK_moon')
    item_moonstone(M, (X0 + 0.6, Y, -165))
    # 2. owl feather: in the storeroom behind a low crawl hole in the east wall (only Eileen fits)
    sl((X1, Y + 1.62, -166.5), (X1 + 2, Y + 4.0, -163.5), M['ashlar'], b=0.0)
    sl((X1 + 2, Y - 1, -172), (X1 + 9, Y, -158), M['flag'], b=0.0)
    sl((X1 + 9, Y, -172), (X1 + 10, Y + 5, -158), M['ashlar'])
    sl((X1 + 2, Y, -158), (X1 + 10, Y + 5, -157), M['ashlar'])
    sl((X1 + 2, Y, -173), (X1 + 10, Y + 5, -172), M['ashlar'])
    sl((X1 + 1.9, Y + 5, -173), (X1 + 10, Y + 6, -157), M['ashlar'], col='box')
    for k in range(3):
        bx((0.6, 0.08, 13), (X1 + 9.3, Y + 1.0 + k * 1.2, -165), M['oak'])
    for i in range(8):
        K.copy(barrel_tpl(M), pos=(X1 + rnd.uniform(3, 8.4), Y, rnd.uniform(-171, -159) if False else -171 + i * 1.6), yaw=rnd.uniform(0, TAU), scale=0.6) if i % 3 == 0 else None
    light('store', (X1 + 6, Y + 3.5, -165), 0xffc070, 1.0, 8)
    lantern((X1 + 8.6, Y + 2.4, -159), M['iron'], M['glowwarm'], 0.7)
    item_feather(M, (X1 + 6.5, Y, -168.5))
    # 3. glowcap mushroom on a high ledge on the north wall (Eileen off Nico's head)
    sl((33, Y + 4.7, Z0 - 1.6), (37, Y + 5.0, Z0), M['stone'], b=0.03)
    for i in range(5):
        K.lathe([(0.04, 0), (0.05, 0.25), (0.22, 0.28), (0.18, 0.36), (0, 0.4)], (33.6 + i * 0.7, Y + 5.0, Z0 - 0.8 + (i % 2) * 0.4), M['magic'] if i % 2 else M['potion'], seg=8, col=None)
    item_glowcap(M, (35.0, Y + 5.0, Z0 - 0.8))
    # 4. whisper root: on top of the tall jar shelf block, reached over the desks
    sl((X0, Y, -176), (X0 + 3, Y + 2.4, -181), M['oak'], b=0.04)
    sl((X0 + 3, Y, -179), (X0 + 5, Y + 1.2, -181), M['wood'], b=0.04)
    for k in range(3):
        K.lathe([(0.35, 0), (0.45, 0.5), (0.3, 0.6), (0, 0.6)], (X0 + 1 + k * 0.7, Y + 2.4, -178.5 - (k % 2) * 0.8), K.mat('terracotta', 0xa0583a, tex='concrete', tile=0.5, rough=0.8), seg=12, col=None)
    item_root(M, (X0 + 1.6, Y + 2.4, -177.6))
    # 5. photo 3: in a breakable cupboard in the north-west corner
    cup2 = [bx((2.0, 2.0, 1.0), (X0 + 1.6, Y + 1.0, Z0 - 0.6), M['oak'], b=0.04, seg=2)]
    cup2 += [bx((0.08, 1.8, 0.1), (X0 + 1.6 + d, Y + 1.0, Z0 - 1.12), M['iron']) for d in (-0.6, 0.6)]
    cup2.append(K.torus(0.12, 0.03, (X0 + 1.6, Y + 1.1, Z0 - 1.14), M['brass'], seg=10, seg2=4, axis='z'))
    make_dyn(K.join(cup2), 'BRK_photo')
    K.marker('photo3', (X0 + 1.6, Y + 0.7, Z0 - 0.6))
    # the warded exit (south door x 44..48) — the brew opens it
    ward = [vext(lancet(46, Y, 4.0, 3.6, 0.75), 'z', -181.6, 0.3, M['oak'])]
    for k in range(4):
        ward.append(bx((3.8, 0.12, 0.1), (46, Y + 0.6 + k * 1.0, -181.4), M['iron']))
    ward.append(K.torus(1.0, 0.05, (46, Y + 4.0, -181.35), M['potion'], seg=28, seg2=4, axis='z'))
    ward.append(K.torus(0.6, 0.05, (46, Y + 4.0, -181.35), M['potion'], seg=24, seg2=4, axis='z'))
    make_dyn(K.join(ward), 'DOOR_potions')
    for x in (33, 59):
        candelabra(M, (x, Y, -180.6), 2.2)
        light('pot_%d' % x, (x, Y + 2.5, -180), 0xffb766, 1.0, 12)
    K.marker('cp_potions', (59, Y, -156.5))
    K.marker('cauldron', (cx, Y, cz))


_barrel = [None]


def barrel_tpl(M):
    if _barrel[0] is None:
        o = K.join([K.lathe([(0.42, 0), (0.5, 0.5), (0.42, 1.0), (0, 1.0)], (0, -300, 0), M['oak'], seg=14, col=None),
                    K.torus(0.47, 0.025, (0, -299.75, 0), M['iron'], seg=20, seg2=4), K.torus(0.47, 0.025, (0, -299.25, 0), M['iron'], seg=20, seg2=4)])
        _barrel[0] = tpl(o)
    return _barrel[0]


def item_moonstone(M, base):
    x, y, z = base
    p = [K.lathe([(0.0, 0), (0.32, 0.25), (0.36, 0.5), (0.2, 0.85), (0, 0.95)], (x, y + 0.08, z), M['moon'], seg=6, col=None)]
    p.append(K.lathe([(0.4, 0), (0.42, 0.08), (0.3, 0.12), (0, 0.12)], (x, y, z), M['brass'], seg=12, col=None))
    make_dyn(K.join(p), 'IT_moonstone', origin='bottom')


def item_feather(M, base):
    x, y, z = base
    p = [K.tube([(x, y + 0.02, z), (x, y + 0.5, z + 0.05), (x, y + 1.0, z - 0.1)], 0.02, M['white'], seg=4)]
    vane = []
    for i in range(9):
        t = i / 8
        yy = y + 0.25 + t * 0.7
        w = math.sin(t * math.pi) * 0.22 + 0.03
        vane.append((-w, yy))
    pts = [(0, y + 0.22)] + vane + [(0, y + 1.0)] + [(w * -1 * -1, yy) for (w, yy) in reversed([(-a, b) for (a, b) in vane])]
    feather = K.mat('feather', 0xd8c4a0, tex='fabric', tile=0.3, rough=0.8)
    p.append(vext([(x + u, yy) for (u, yy) in pts], 'z', z, 0.02, feather))
    for k in range(4):
        p.append(bx((0.36 - k * 0.05, 0.03, 0.03), (x, y + 0.4 + k * 0.15, z + 0.015), K.mat('featherbar', 0x6a4a30, rough=0.8), b=0.0))
    make_dyn(K.join(p), 'IT_feather', origin='bottom')


def item_glowcap(M, base):
    x, y, z = base
    p = [K.lathe([(0.08, 0), (0.1, 0.3), (0.08, 0.45), (0.0, 0.46)], (x, y, z), M['wax'], seg=10, col=None)]
    p.append(K.lathe([(0.0, 0), (0.42, 0.02), (0.4, 0.12), (0.28, 0.26), (0, 0.32)], (x, y + 0.42, z), M['magic'], seg=14, col=None))
    for k in range(5):
        a = k / 5 * TAU
        p.append(K.sphere(0.04, (x + math.cos(a) * 0.22, y + 0.62, z + math.sin(a) * 0.22), M['white'], seg=6))
    make_dyn(K.join(p), 'IT_glowcap', origin='bottom')


def item_root(M, base):
    x, y, z = base
    rootm = K.mat('root', 0x9a7a52, tex='bark', tile=0.4, rough=0.9)
    p = [K.lathe([(0.0, 0), (0.12, 0.1), (0.2, 0.3), (0.16, 0.5), (0.06, 0.6), (0, 0.62)], (x, y + 0.15, z), rootm, seg=10, col=None)]
    for k in range(4):
        a = k / 4 * TAU + 0.3
        p.append(K.tube([(x, y + 0.25, z), (x + math.cos(a) * 0.25, y + 0.08, z + math.sin(a) * 0.25), (x + math.cos(a) * 0.38, y + 0.0, z + math.sin(a) * 0.4)], 0.035, rootm, seg=4))
    for k in range(3):
        a = k / 3 * TAU
        p.append(K.tube([(x, y + 0.75, z), (x + math.cos(a) * 0.2, y + 1.05, z + math.sin(a) * 0.2)], 0.05, M['leaf'], seg=4))
    for d in (-1, 1):
        p.append(K.sphere(0.03, (x + d * 0.06, y + 0.55, z + 0.16), M['dark'], seg=6))
    p.append(bx((0.08, 0.02, 0.02), (x, y + 0.45, z + 0.18), M['dark'], b=0))
    make_dyn(K.join(p), 'IT_root', origin='bottom')


# ---------------------------------------------------------------- F: owlery & astronomy tower (x 34..54, z -190..-210)
TELESCOPES = {  # name: (position, direction the tube points)
    'Lantern': ((44.0, 90.0, -208.6), (0, 0.55, -1)),
    'Raven': ((52.6, 90.0, -200.0), (1, 0.55, 0)),
    'Cat': ((44.0, 90.0, -191.4), (0, 0.55, 1)),
    'Crown': ((35.4, 90.0, -200.0), (-1, 0.55, 0)),
}


def build_owlery(M, rnd):
    Y = 42.0
    X0, X1, Z0, Z1 = 34, 54, -190, -210
    DECK = 90.0
    # corridor from the potions door (z -182 .. -190)
    sl((43.5, Y - 1, -181), (48.5, Y, -190), M['flag'], b=0)
    sl((43.0, Y, -182), (44.0, Y + 6, -190), M['ashlar'])
    sl((48.0, Y, -182), (49.0, Y + 6, -190), M['ashlar'])
    sl((43.0, Y + 5, -182), (49.0, Y + 6.5, -190), M['ashlar'])
    lantern((44.3, Y + 3, -186), M['iron'], M['glowwarm'], 0.7)
    # floor (straw), walls up to the deck parapet
    sl((X0, Y - 1, Z1), (X1, Y, Z0), M['straw'], b=0)
    wall('z', Z0 + 1, X0 - 2, X1 + 2, Y - 22, Y, 2.0, M['ashlar'])
    wall('z', Z0 + 1, X0 - 2, X1 + 2, Y, DECK + 1.2, 2.0, M['ashlar'], doors=[(46, 4.0, 3.4)], k=0.75)
    wall('z', Z1 - 1, X0 - 2, X1 + 2, Y - 22, DECK + 1.2, 2.0, M['ashlar'])
    wall('x', X0 - 1, Z0, Z1, Y - 22, DECK + 1.2, 2.0, M['ashlar'])
    wall('x', X1 + 1, Z0, Z1, Y - 22, DECK + 1.2, 2.0, M['ashlar'])
    for (axis, c, a0, a1) in (('z', Z0 + 1.6, X0 - 2, X1 + 2), ('z', Z1 - 1.6, X0 - 2, X1 + 2), ('x', X0 - 1.6, Z0 + 2, Z1 - 2), ('x', X1 + 1.6, Z0 + 2, Z1 - 2)):
        merlons(axis, c, min(a0, a1), max(a0, a1), DECK + 1.2, 0.8, M['ashlar'], w=1.0, gap=1.2, h=1.1)
    K.col_box((X0 - 2, DECK, Z0), (X1 + 2, DECK + 3.5, Z0 + 2), cam=0)
    K.col_box((X0 - 2, DECK, Z1 - 2), (X1 + 2, DECK + 3.5, Z1), cam=0)
    K.col_box((X0 - 2, DECK, Z1), (X0, DECK + 3.5, Z0), cam=0)
    K.col_box((X1, DECK, Z1), (X1 + 2, DECK + 3.5, Z0), cam=0)
    # perches (balconies) and the deck with a hatch x 39..49, z -195..-205
    sl((X0, 53.4, Z1), (38.5, 54.0, Z0), M['wood'], b=0.03)
    sl((49.5, 65.4, Z1), (X1, 66.0, Z0), M['wood'], b=0.03)
    sl((X0, 77.4, Z1), (38.5, 78.0, Z0), M['wood'], b=0.03)
    for (x0, x1, top) in ((X0, 38.5, 54.0), (49.5, X1, 66.0), (X0, 38.5, 78.0)):
        edge = x1 if x0 == X0 else x0
        for z in range(Z1 + 2, Z0, 4):
            K.tube([(edge, top - 0.6, z), ((X0 if x0 == X0 else X1), top - 3.0, z)], 0.14, M['oak'], seg=5)
        K.tube([(edge, top + 0.8, Z1 + 0.5), (edge, top + 0.8, Z0 - 0.5)], 0.05, M['oak'], seg=5)
        for z in range(Z1 + 1, Z0, 3):
            K.cyl(0.05, 0.8, (edge, top, z), M['oak'], seg=6, col=None)
        # owl perches (poles) and nest boxes on the wall behind
        for k in range(4):
            z = Z1 + 3 + k * 4.5
            K.cyl(0.06, 3.4, ((X0 + 0.2) if x0 == X0 else (X1 - 0.2), top + 1.6, z), M['oak'], seg=6, axis='x', col=None)
            nb = (X0 + 0.5) if x0 == X0 else (X1 - 0.5)
            bx((1.0, 1.0, 1.0), (nb, top + 2.8, z), M['wood'])
            K.cyl(0.26, 0.05, (nb + (0.51 if x0 == X0 else -0.51), top + 2.9, z), M['dark'], seg=10, axis='x', col=None)
            if k % 2 == 0:
                owl_statue(M, (nb + (0.6 if x0 == X0 else -0.6) * 2, top + 1.66, z + 0.6), 0.45, K.mat('owlfeather', 0x8c6c4c, tex='fabric', tile=0.4, rough=0.9))
    for (mn, mx) in (((X0, DECK - 0.6, Z1), (X1, DECK, -205)), ((X0, DECK - 0.6, -195), (X1, DECK, Z0)), ((X0, DECK - 0.6, -205), (39, DECK, -195)), ((49, DECK - 0.6, -205), (X1, DECK, -195))):
        sl(mn, mx, M['flag'], b=0.02)
    K.torus(7.0, 0.12, (44, DECK + 0.02, -200), M['brass'], seg=48, seg2=6)
    # windows with moonlight and feathers drifting (in JS); straw bales on the floor
    for (axis, c, out, us) in (('x', X0, 1, (-195, -205)), ('x', X1, -1, (-195, -205)), ('z', Z1, 1, (39, 49))):
        for yy in (47, 60, 72, 84):
            window(axis, c, out, us[0] if yy % 2 else us[1], yy, 1.6, 3.0, M['glass'], M['trim'], mull=False)
    for i in range(6):
        x, z = rnd.uniform(35, 53), rnd.uniform(-191, -209)
        if 37 < x < 51 and -207 < z < -193:
            continue
        bx((1.4, 0.8, 1.0), (x, Y + 0.4, z), M['straw'], yaw=rnd.uniform(0, TAU), b=0.15, seg=2)
    # the gust vent in the floor (x 39..49, z -195..-205): an iron grate
    for k in range(9):
        bx((10, 0.1, 0.12), (44, Y + 0.05, -195.5 - k * 1.2), M['iron'], b=0)
    K.torus(5.6, 0.15, (44, Y + 0.05, -200), M['brass'], seg=40, seg2=6)
    for i in range(10):
        a = i / 10 * TAU
        K.cyl(0.3, 0.6, (44 + math.cos(a) * 6.3, Y, -200 + math.sin(a) * 6.3), M['trim'], seg=8, col=None)
    light('owl_low', (44, Y + 4, -200), 0x9fc0ff, 1.0, 16)
    light('owl_p1', (36, 57, -200), 0xffb766, 0.9, 12)
    light('owl_p2', (52, 69, -200), 0xffb766, 0.9, 12)
    light('owl_p3', (36, 81, -200), 0xffb766, 0.9, 12)
    for (x, y, z) in ((35.0, 56.5, -197), (53.0, 68.5, -203), (35.0, 80.5, -197)):
        lantern((x, y, z), M['iron'], M['glowwarm'], 0.8)
    # astronomy deck: telescopes on brass tripods, the star chart table, an armillary sphere
    for name, (p, d) in TELESCOPES.items():
        x, y, z = p
        dv = Vector(d).normalized()
        for k in range(3):
            a = k / 3 * TAU
            K.tube([(x, y + 1.6, z), (x + math.cos(a) * 0.7, y, z + math.sin(a) * 0.7)], 0.04, M['brass'], seg=5)
        tube_pts = [(x - dv.x * 1.2, y + 1.7 - dv.y * 1.2, z - dv.z * 1.2), (x + dv.x * 1.8, y + 1.7 + dv.y * 1.8, z + dv.z * 1.8)]
        K.tube(tube_pts, 0.22, M['brass'], seg=10)
        K.tube([tube_pts[1], (tube_pts[1][0] + dv.x * 0.5, tube_pts[1][1] + dv.y * 0.5, tube_pts[1][2] + dv.z * 0.5)], 0.3, M['iron'], seg=10)
        K.tube([tube_pts[0], (tube_pts[0][0] - dv.x * 0.3, tube_pts[0][1] - dv.y * 0.3, tube_pts[0][2] - dv.z * 0.3)], 0.1, M['iron'], seg=8)
        # the observer's plate behind the eyepiece and a brass plaque with the constellation's name
        px, pz = x - d[0] * 2.0, z - d[2] * 2.0
        plate(M, 'tel_' + name, (px, DECK, pz), 0.75)
        yaw = math.atan2(-d[0], -d[2])
        K.text(name.upper(), (px - d[0] * 0.95, DECK + 0.05, pz - d[2] * 0.95), 0.3, M['brass'], yaw=yaw + math.pi, depth=0.02, upright=False)
        K.marker('tel_' + name, (x, y + 1.7, z), dx=d[0], dz=d[2])
    tx, tz = 40.0, -192.2
    sl((tx - 1.6, DECK + 0.9, tz - 1.1), (tx + 1.6, DECK + 1.05, tz + 1.1), M['oak'], b=0.04)
    for (dx, dz) in ((-1.4, -0.9), (1.4, -0.9), (-1.4, 0.9), (1.4, 0.9)):
        K.cyl(0.07, 0.9, (tx + dx, DECK, tz + dz), M['oak'], seg=6, col=None)
    K.col_box((tx - 1.6, DECK, tz - 1.1), (tx + 1.6, DECK + 1.05, tz + 1.1))
    ch = K.box((2.9, 0.02, 1.9), (tx, DECK + 1.07, tz), M['chart'], bevel=0, col=None)
    fit_uv(ch)
    for k, rr in enumerate((1.2, 0.95, 0.7)):
        K.torus(rr, 0.04, (49.5, DECK + 2.4, -193), M['brass'], seg=32, seg2=4, axis=('x', 'z', 'y')[k])
    K.lathe([(0.6, 0), (0.2, 0.3), (0.1, 1.1), (0.3, 1.2), (0, 1.25)], (49.5, DECK, -193), M['brass'], seg=10)
    K.sphere(0.25, (49.5, DECK + 2.4, -193), M['moon'], seg=12)
    light('deck', (44, DECK + 3, -200), 0x9fc0ff, 0.8, 16)
    K.marker('zip_start', (36.4, DECK, -195.6))
    K.cyl(0.12, 4.6, (36.4, DECK, -194.6), M['brass'], seg=8, col=None)
    K.torus(0.25, 0.06, (36.4, DECK + 4.6, -194.6), M['brass'], seg=12, seg2=4, axis='z')
    K.marker('cp_owlery', (46, Y, -192))
    K.marker('cp_deck', (44, DECK, -193.5))


# ---------------------------------------------------------------- G: the clock tower (x -2..16, z -196..-214)
CLOCK_GEARS = [  # (name, centre x, z, radius, top y, spin)
    ('A', 12.0, -210.0, 2.2, 81.7, 0.6),
    ('B', 7.6, -211.6, 2.0, 83.4, -0.7),
    ('C', 3.2, -210.0, 2.0, 85.1, 0.8),
    ('G', 13.2, -201.0, 2.0, 92.9, 0.75),
    ('H', 13.2, -206.0, 2.0, 94.6, -0.8),
    ('I', 13.2, -210.6, 2.0, 96.3, 0.85),
]


def build_clocktower(M, rnd):
    F = 80.0
    X0, X1, Z0, Z1, TOP = -2, 16, -196, -214, 112
    # body of the tower from the plateau up
    wall('x', X0 - 1, Z0 + 2, Z1 - 2, 20, TOP, 2.0, M['ashlar'])
    wall('x', X1 + 1, Z0 + 2, Z1 - 2, 20, F, 2.0, M['ashlar'])
    wall('x', X1 + 1, Z0 + 2, Z1 - 2, F, TOP, 2.0, M['ashlar'], doors=[(-205, 3.4, 3.2)], k=0.75)
    wall('z', Z0 + 1, X0 - 2, X1 + 2, 20, TOP, 2.0, M['ashlar'])
    wall('z', Z1 - 1, X0 - 2, X1 + 2, 20, TOP, 2.0, M['ashlar'])
    for (x, z) in ((X0 - 2, Z0 + 2), (X1 + 2, Z0 + 2), (X0 - 2, Z1 - 2), (X1 + 2, Z1 - 2)):
        sl((x - 1.0, 20, z - 1.0), (x + 1.0, TOP + 3, z + 1.0), M['ashlar'], b=0.06, col=None)
        K.cyl(0.9, 6, (x, TOP + 3, z), M['roof'], seg=8, r2=0.05, col=None)
    # floor of wooden planks on beams
    sl((X0, F - 0.6, Z1), (X1, F, Z0), M['wood'], b=0.0)
    for x in range(X0 + 2, X1, 4):
        bx((0.4, 0.6, Z0 - Z1), (x, F - 0.9, (Z0 + Z1) / 2), M['oak'])
    # roof / belfry and spire
    sl((X0 - 2, TOP, Z1 - 2), (X1 + 2, TOP + 1.0, Z0 + 2), M['ashlar'], b=0.05, col=None)
    for (axis, c, a0, a1) in (('z', Z0 + 1.6, X0 - 2, X1 + 2), ('z', Z1 - 1.6, X0 - 2, X1 + 2), ('x', X0 - 1.6, Z1 - 2, Z0 + 2), ('x', X1 + 1.6, Z1 - 2, Z0 + 2)):
        merlons(axis, c, a0, a1, TOP + 1.0, 0.9, M['ashlar'], w=1.2, gap=1.2, h=1.2)
    K.cyl(9.5, 22, (7, TOP + 1.0, -205), M['roof'], seg=4, r2=0.2, col=None)
    K.lathe([(0.4, 0), (0.2, 1.4), (0.6, 2.0), (0.1, 4.0), (0, 4.4)], (7, TOP + 22.5, -205), M['brass'], seg=8, col=None)
    # clock faces (outside on all four walls; inside on the north wall) — hands are dyn
    faces = (('z', Z0 + 2.05, 1, 7.0, 'S'), ('z', Z1 - 2.05, -1, 7.0, 'N'), ('x', X0 - 2.05, -1, -205.0, 'W'), ('x', X1 + 2.05, 1, -205.0, 'E'))
    for (axis, face, out, u, nm) in faces:
        yc = 101.0
        if nm == 'E':
            yc = 101.0
        pts = [(u + math.cos(a) * 6.0, yc + math.sin(a) * 6.0) for a in [i / 40 * TAU for i in range(40)]]
        fc = vext(pts, axis, face + out * 0.05, 0.08, M['clock'])
        fit_uv(fc)
        K.torus(6.1, 0.3, gp(axis, u, yc, face + out * 0.2), M['brass'], seg=48, seg2=8, axis='z' if axis == 'z' else 'x')
        hand(M, nm, axis, face + out * 0.3, u, yc)
    pts = [(7.0 + math.cos(a) * 6.0, 101.0 + math.sin(a) * 6.0) for a in [i / 40 * TAU for i in range(40)]]
    fin = vext(pts, 'z', Z1 + 0.05, 0.06, M['clock'])
    fit_uv(fin)
    K.torus(6.1, 0.25, (7, 101, Z1 + 0.15), M['brass'], seg=48, seg2=8, axis='z')
    # the entry balcony on the east (x 16..20, z -203..-207), where the zipline ends
    sl((X1 + 2, F - 0.6, -208.5), (X1 + 6, F, -201.5), M['stone'], b=0.04)
    for z in (-208.3, -201.7):
        K.tube([(X1 + 2, F + 1.0, z), (X1 + 5.8, F + 1.0, z)], 0.06, M['iron'], seg=5)
    K.tube([(X1 + 5.8, F + 1.0, -208.3), (X1 + 5.8, F + 1.0, -201.7)], 0.06, M['iron'], seg=5)
    for (x, z) in ((X1 + 5.8, -208.3), (X1 + 5.8, -201.7), (X1 + 2.2, -208.3), (X1 + 2.2, -201.7), (X1 + 5.8, -205)):
        K.cyl(0.05, 1.0, (x, F, z), M['iron'], seg=6, col=None)
    K.col_box((X1 + 5.6, F, -208.5), (X1 + 6.2, F + 2.5, -201.5), cam=0)
    K.col_box((X1 + 2, F, -208.6), (X1 + 6, F + 2.5, -208.3), cam=0)
    K.col_box((X1 + 2, F, -201.7), (X1 + 6, F + 2.5, -201.4), cam=0)
    for k in range(4):
        K.lathe([(0.2, 0), (0.6, 0.8), (0.6, 1.6), (0, 1.6)], (X1 + 3 + k * 0.9, F - 2.4, -205), M['trim'], seg=8, col=None)
    K.marker('zip_end', (X1 + 4.0, F + 2.15, -205.0))
    # ---- the climb: gears (dyn, spin), beams, a piston, pendulums
    hub = M['iron']
    for (nm, x, z, r, top, sp) in CLOCK_GEARS:
        flat_gear((x, top - 0.5, z), r, 0.5, max(14, int(r * 8)), M['brass'], hub, dyn='GEAR_' + nm)
        # a central axle down to the floor
        K.cyl(0.18, top - 0.5 - F, (x, F, z), M['iron'], seg=8, col=None)
    # beam D along the west wall and beam F along the south wall
    sl((X0 + 0.5, 85.8, -208.5), (1.2, 86.4, -198.5), M['oak'], b=0.03)
    sl((1.5, 90.6, -198.6), (14.0, 91.2, -196.2), M['oak'], b=0.03)
    for (x, z) in ((-1.0, -208), (-1.0, -199), (1.0, -208)):
        K.cyl(0.2, 85.8 - F, (x, F, z), M['oak'], seg=8, col=None)
    for x in (3, 8, 13):
        K.tube([(x, 90.6, -197.4), (x, 88.0, Z0)], 0.15, M['oak'], seg=5)
    # the piston platform in the south-west corner (x -1.5..1.5, z -198.5..-196.2)
    pis = [bx((3.0, 0.5, 2.3), (0, 86.15, -197.35), M['iron'], b=0.04, seg=2), bx((2.6, 0.06, 1.9), (0, 86.43, -197.35), M['diamond'] if 'diamond' in M else M['brass'], b=0.0)]
    pis.append(K.cyl(0.35, 5.0, (0, 81.0, -197.35), M['brass'], seg=12, col=None))
    make_dyn(K.join(pis), 'PISTON')
    K.cyl(0.6, 1.0, (0, F, -197.35), M['iron'], seg=14, col=None)
    # the platform behind the north face (x 2..11, z -214..-211, y 97.8) with the brakes
    sl((2.0, 97.2, Z1), (11.0, 97.8, -211.0), M['oak'], b=0.03)
    for x in (2.5, 10.5):
        K.tube([(x, 97.2, -211.3), (x, 91.0, Z1)], 0.15, M['oak'], seg=5)
    K.tube([(2.0, 98.8, -211.05), (11.0, 98.8, -211.05)], 0.06, M['brass'], seg=5)
    for x in range(2, 12, 1):
        K.cyl(0.04, 1.0, (x + 0.5, 97.8, -211.05), M['brass'], seg=5, col=None)
    plate(M, 'brakeL', (3.6, 97.8, -212.6), 0.7)
    plate(M, 'brakeR', (9.4, 97.8, -212.6), 0.7)
    for x in (3.6, 9.4):
        K.tube([(x, 97.8, -213.6), (x, 99.4, -213.4)], 0.08, M['iron'], seg=6)
        K.lathe([(0, 0), (0.18, 0.1), (0.18, 0.3), (0, 0.4)], (x, 99.4, -213.4), M['banner'], seg=10, col=None)
    # the great escapement and the central axle to the clock face
    K.cyl(0.4, 3.2, (7, 101.0, -212.4), M['iron'], seg=14, axis='z', col=None)
    wall_gear('z', -212.0, 7, 101, 2.6, 0.4, 30, M['brass'], hub, dyn='WG_main')
    wall_gear('x', X0 + 0.3, -203, 92, 3.0, 0.3, 32, M['brass'], hub, dyn='WG_west')
    wall_gear('x', X1 - 0.3, -208, 88, 2.4, 0.3, 24, M['brass'], hub, dyn='WG_east')
    wall_gear('z', Z0 - 0.3, 9, 98, 2.0, 0.3, 20, M['brass'], hub, dyn='WG_south')
    wall_gear('z', Z0 - 0.3, 4.2, 101.5, 1.3, 0.3, 14, M['brass'], hub, dyn='WG_south2')
    # pendulums: rods with brass bobs (origin at the pivot)
    for (nm, pivot, length, axis) in (('P1', (0, 96.0, -205.0), 8.6, 'z'), ('P2', (0, 96.0, -201.0), 8.6, 'z')):
        x, y, z = pivot
        parts = [K.cyl(0.07, length, (x, y - length, z), M['iron'], seg=6, col=None)]
        bob = K.lathe([(0.0, -0.25), (0.6, -0.05), (0.75, 0.1), (0.6, 0.25), (0, 0.4)], (0, 0, 0), M['brass'], seg=16, col=None)
        parts.append(xform(bob, (0, 0, 0), rot=(math.pi / 2, 0, 0) if axis == 'x' else (0, math.pi / 2, 0), move=(x, y - length - 0.05, z)))
        parts.append(K.torus(0.2, 0.05, (x, y, z), M['iron'], seg=10, seg2=4, axis='x' if axis == 'z' else 'z'))
        make_dyn(K.join(parts), 'PEND_' + nm, origin=pivot)
        K.marker('pend_' + nm, pivot, length=length, axis=axis)
    # beetle-patrol cogs on the floor, crates of spare cogs, oil cans
    for i in range(6):
        x, z = rnd.uniform(0, 14), rnd.uniform(-198, -213)
        if 9 < x < 15 and -212 < z < -208:
            continue
        K.cyl(rnd.uniform(0.3, 0.6), 0.12, (x, F, z), M['brass'], seg=12, col=None)
    for (x, z) in ((1, -213), (14.8, -197.5)):
        bx((1.2, 1.0, 1.2), (x, F + 0.5, z), M['wood'])
        K.col_box((x - 0.6, F, z - 0.6), (x + 0.6, F + 1.0, z + 0.6))
    for (x, y, z) in ((15.4, 84, -199), (15.4, 84, -211), (-1.4, 90, -211), (7, 104, -196.6)):
        lantern((x, y, z), M['iron'], M['glowwarm'], 0.8)
        light('ct_%d_%d' % (int(x), int(y)), (x, y + 0.5, z), 0xffb766, 1.2, 14)
    light('clockheart', (7, 99.5, -211), 0xffd890, 1.6, 14)
    K.marker('cp_clock', (14.5, F, -205))
    K.marker('cp_clock2', (7.0, 91.2, -197.4))
    K.marker('reel_pos', (6.5, 99.6, -212.4))


def hand(M, nm, axis, face, u, yc):
    """Hour + minute hand on a clock face, pivoting at its centre (dyn HAND_<nm>_h / _m)."""
    for (k, L, w) in (('h', 3.6, 0.32), ('m', 5.2, 0.22)):
        pts = [(u - w * 0.5, yc - 0.6), (u + w * 0.5, yc - 0.6), (u + w * 0.5, yc + L * 0.75), (u + w * 1.3, yc + L * 0.8), (u, yc + L), (u - w * 1.3, yc + L * 0.8), (u - w * 0.5, yc + L * 0.75)]
        o = vext(pts, axis, face + (0.06 if k == 'm' else 0), 0.08, M['iron'])
        o2 = K.torus(0.35, 0.08, gp(axis, u, yc + L * 0.5, face + (0.06 if k == 'm' else 0)), M['iron'], seg=12, seg2=4, axis='z' if axis == 'z' else 'x')
        make_dyn(K.join([o, o2]), 'HAND_%s_%s' % (nm, k), origin=gp(axis, u, yc, face))


# ---------------------------------------------------------------- outside: the rest of the castle skyline
def build_skyline(M, rnd):
    Y = 20.0
    # exterior shells around the stair tower, library, potions + a few extra towers (all solid masses)
    # stair tower spire
    K.cyl(13.5, 26, (0, 66.5, -124), M['roof'], seg=4, r2=0.2, col=None)
    for (axis, c, a0, a1) in (('z', -110.4, -14, 14), ('z', -137.6, -14, 14), ('x', -13.6, -137, -111), ('x', 13.6, -137, -111)):
        merlons(axis, c, a0, a1, 66.5, 0.8, M['ashlar'], w=1.2, gap=1.0, h=1.2)
    # library roof (hipped prism) and potions roof
    vext([(18, 70.6), (66, 70.6), (42, 84)], 'z', -123, 50, M['roof'])
    vext([(26, 54.5), (66, 54.5), (46, 64)], 'z', -168, 32, M['roof'])
    # buttresses along the library and potions walls (outside)
    for z in range(-102, -146, -7):
        for x in (18.2, 65.8):
            sl((x - 0.9, Y, z - 0.9), (x + 0.9, Y + 46, z + 0.9), M['ashlar'], b=0.06, col=None)
    # warm windows on the outer faces (decor)
    win = M['glowwarm']
    for (axis, face, out, us, ys) in (('z', -98.95, 1, (26, 36, 48, 58), (30, 38, 60)), ('x', 65.95, 1, (-104, -116, -130, -142), (28, 50, 60)),
                                      ('x', -13.95, -1, (-116, -130), (28, 40, 52)), ('x', 13.95, 1, (-130,), (30, 40)),
                                      ('x', 65.95, 1, (-160, -172), (30, 46)), ('x', 55.95, 1, (-195, -205), (50, 62, 74, 86)), ('x', 32.05, -1, (-195, -205), (55, 70)),
                                      ('x', -5.05, -1, (-200, -210), (40, 60, 85))):
        for u in us:
            for yy in ys:
                vext(lancet(u, yy, 1.3, 2.0, 0.8), axis, face + out * 0.06, 0.06, win)
                vext([(u - 0.95, yy - 0.25), (u + 0.95, yy - 0.25), (u + 0.95, yy), (u - 0.95, yy)], axis, face + out * 0.2, 0.3, M['trim'])
    # extra towers on the west side to frame the composition
    for (x, z, r, h, cone) in ((-28, -60, 5, 48, 18), (-34, -100, 6, 62, 22), (-24, -150, 4.5, 40, 15), (-40, -190, 7, 70, 26), (30, -60, 4.5, 44, 16), (74, -120, 5, 58, 20), (72, -175, 4.5, 46, 16), (-20, -230, 5.5, 54, 20)):
        K.lathe([(r + 0.5, 0), (r, 2), (r, h), (r + 0.7, h + 0.6), (r + 0.7, h + 2.2), (0, h + 2.2)], (x, Y, z), M['ashlar'], seg=20, col=None)
        K.cyl(r + 1.2, cone, (x, Y + h + 2.0, z), M['roof'], seg=16, r2=0.1, col=None)
        K.lathe([(0.3, 0), (0.1, 1.0), (0.35, 1.4), (0.05, 2.6), (0, 2.8)], (x, Y + h + 2 + cone - 0.2, z), M['brass'], seg=8, col=None)
        for k in range(5):
            a = rnd.uniform(0, TAU)
            yy = Y + rnd.uniform(6, h - 4)
            o = vext(lancet(0, 0, 0.9, 1.5), 'z', 0, 0.1, win)
            o.location = K.B((x + math.cos(a) * (r + 0.02), yy, z + math.sin(a) * (r + 0.02)))
            o.rotation_euler = (0, 0, -a + math.pi / 2)
            K._apply(o)
    # connecting curtain walls and a keep mass between the hall and the clock tower
    for (x0, z0, x1, z1) in ((-17, -50, -30, -60), (-30, -60, -34, -100), (-34, -100, -24, -150), (-24, -150, -40, -190), (-40, -190, -20, -230), (-20, -230, 20, -230), (17, -50, 30, -60), (30, -60, 20, -100)):
        L = math.hypot(x1 - x0, z1 - z0)
        o = bx((2.4, 14, L), ((x0 + x1) / 2, Y + 7, (z0 + z1) / 2), M['ashlar'], yaw=math.atan2(x1 - x0, z1 - z0) + 0.0)
        o.rotation_euler = (0, 0, 0)
    for (mn, mx) in (((-12, Y, -140), (12, Y + 34, -194)), ((16, Y, -150), (28, Y + 26, -186)), ((-30, Y, -110), (-14, Y + 30, -140))):
        sl(mn, mx, M['ashlar'], b=0.1, col=None)
        vext([(mn[0] - 0.8, mx[1]), (mx[0] + 0.8, mx[1]), ((mn[0] + mx[0]) / 2, mx[1] + (mx[0] - mn[0]) * 0.45)], 'z', (mn[2] + mx[2]) / 2, abs(mx[2] - mn[2]) + 1.6, M['roof'])
    # map boundary walls on the plateau (players can't fall off the castle)
    K.col_box((-130, 0, 100), (130, 140, 101), cam=0)


# ---------------------------------------------------------------- enemy templates (y = -200)
def build_enemies(M):
    armour(M, (0, -200, 0), 0.95, statue=False, dyn='EN_armour')
    # flying book
    x, y, z = 10, -200, 0
    cover = [K.mat('bookcover', 0x6a1f2a, tex='leather', tile=0.4, rough=0.6), K.mat('bookcover2', 0x1f3a5a, tex='leather', tile=0.4, rough=0.6)]
    for vi, cm in enumerate(cover):
        p = []
        xx = x + vi * 3
        for s in (-1, 1):
            p.append(xform(bx((0.5, 0.05, 0.72), (0, 0, 0), cm, b=0.02), (0, 0, 0), rot=(0, s * 0.5, 0), move=(xx + s * 0.24, y + 0.68, z)))
            p.append(xform(bx((0.42, 0.12, 0.64), (0, 0, 0), M['paper'], b=0.03), (0, 0, 0), rot=(0, s * 0.35, 0), move=(xx + s * 0.2, y + 0.58, z)))
            p.append(K.sphere(0.09, (xx + s * 0.16, y + 0.72, z + 0.36), M['white'], seg=10, scale=(1, 1.1, 0.6)))
            p.append(K.sphere(0.045, (xx + s * 0.16, y + 0.71, z + 0.41), M['dark'], seg=8))
            p.append(bx((0.14, 0.03, 0.03), (xx + s * 0.16, y + 0.84, z + 0.37), M['dark'], b=0.0))
        p.append(K.cyl(0.05, 0.72, (xx, y + 0.5, z), M['brass'], seg=8, axis='z', col=None))
        for k in range(5):
            p.append(K.cyl(0.035, 0.08, (xx - 0.16 + k * 0.08, y + 0.52, z + 0.34), M['white'], seg=4, r2=0.0, col=None))
        p.append(K.tube([(xx, y + 0.5, z + 0.3), (xx + 0.1, y + 0.25, z + 0.4), (xx - 0.05, y + 0.05, z + 0.45)], 0.025, M['banner'], seg=4))
        make_dyn(K.join(p), 'EN_book%s' % ('' if vi == 0 else '2'), origin='bottom')
    # owl
    x, y, z = 20, -200, 0
    fe = K.mat('owlbody', 0x8a6a4a, tex='fabric', tile=0.3, rough=0.9)
    belly = K.mat('owlbelly', 0xe8d8b8, tex='fabric', tile=0.2, rough=0.9)
    p = [K.lathe([(0.0, 0.1), (0.32, 0.15), (0.42, 0.45), (0.38, 0.75), (0.34, 0.95), (0.36, 1.1), (0.26, 1.28), (0, 1.32)], (x, y, z), fe, seg=16, col=None)]
    p.append(K.sphere(0.3, (x, y + 0.55, z + 0.17), belly, seg=12, scale=(0.9, 1.2, 0.6)))
    for s in (-1, 1):
        p.append(K.sphere(0.16, (x + s * 0.15, y + 1.05, z + 0.24), M['white'], seg=12, scale=(1, 1, 0.5)))
        p.append(K.sphere(0.1, (x + s * 0.15, y + 1.05, z + 0.3), K.mat('owleye', 0xffc030, emit=0xffa000, emit_strength=2.5), seg=10, scale=(1, 1, 0.5)))
        p.append(K.sphere(0.05, (x + s * 0.15, y + 1.05, z + 0.34), M['dark'], seg=8))
        p.append(K.cyl(0.07, 0.25, (x + s * 0.2, y + 1.2, z), fe, seg=6, r2=0.0, col=None))
        w = K.sphere(0.3, (x + s * 0.36, y + 0.6, z - 0.05), fe, seg=12, scale=(0.3, 1.1, 0.8))
        p.append(w)
        for k in range(3):
            p.append(K.cyl(0.025, 0.14, (x + s * 0.12 + (k - 1) * 0.04, y + 0.0, z + 0.12), M['brass'], seg=4, col=None))
    p.append(K.cyl(0.06, 0.16, (x, y + 0.92, z + 0.32), M['brass'], seg=6, r2=0.0, col=None))
    make_dyn(K.join(p), 'EN_owl', origin='bottom')
    # clockwork beetle
    x, y, z = 30, -200, 0
    p = [K.lathe([(0.0, 0.1), (0.5, 0.12), (0.52, 0.25), (0.4, 0.5), (0.2, 0.62), (0, 0.65)], (x, y, z), M['brass'], seg=18, col=None)]
    p.append(bx((0.02, 0.5, 1.0), (x, y + 0.42, z), M['iron'], b=0))
    for k in range(5):
        a = k / 5 * TAU
        p.append(K.sphere(0.05, (x + math.cos(a) * 0.3, y + 0.48, z + math.sin(a) * 0.3 - 0.05), M['iron'], seg=6))
    p.append(K.lathe([(0.0, 0), (0.2, 0.02), (0.22, 0.15), (0.12, 0.28), (0, 0.3)], (x, y + 0.12, z + 0.45), M['iron'], seg=12, col=None))
    for s in (-1, 1):
        p.append(K.sphere(0.06, (x + s * 0.1, y + 0.3, z + 0.62), M['flame'], seg=8))
        p.append(K.tube([(x + s * 0.06, y + 0.36, z + 0.6), (x + s * 0.2, y + 0.55, z + 0.75), (x + s * 0.28, y + 0.6, z + 0.7)], 0.015, M['iron'], seg=3))
        for k in range(3):
            zz = z + 0.2 - k * 0.25
            p.append(K.tube([(x + s * 0.4, y + 0.2, zz), (x + s * 0.62, y + 0.25, zz + 0.05), (x + s * 0.7, y + 0.0, zz + 0.1)], 0.03, M['iron'], seg=3))
    p.append(K.cyl(0.04, 0.3, (x, y + 0.6, z - 0.1), M['iron'], seg=6, col=None))
    p.append(K.torus(0.14, 0.04, (x, y + 1.0, z - 0.1), M['brass'], seg=12, seg2=4, axis='z'))
    p.append(K.torus(0.14, 0.04, (x, y + 1.0, z - 0.1), M['brass'], seg=12, seg2=4, axis='x'))
    make_dyn(K.join(p), 'EN_beetle', origin='bottom')


def build_reel(M):
    x, y, z = 0, -190, 0
    film = K.mat('film', 0x2a1f1a, rough=0.3, clearcoat=0.6)
    p = []
    for d in (-0.18, 0.18):
        p.append(K.cyl(1.0, 0.04, (x, y, z + d), M['brass'], seg=40, axis='z', col=None))
        for k in range(6):
            a = k / 6 * TAU
            p.append(K.cyl(0.16, 0.06, (x + math.cos(a) * 0.62, y + math.sin(a) * 0.62, z + d), M['dark'], seg=14, axis='z', col=None))
    p.append(K.cyl(0.72, 0.32, (x, y, z), film, seg=36, axis='z', col=None))
    p.append(K.cyl(0.16, 0.5, (x, y, z), M['iron'], seg=14, axis='z', col=None))
    p.append(K.tube([(x + 0.7, y - 0.1, z), (x + 1.2, y - 0.5, z + 0.1), (x + 1.3, y - 1.1, z - 0.1), (x + 1.0, y - 1.5, z)], 0.05, film, seg=4))
    p.append(K.torus(1.25, 0.04, (x, y, z), M['magic'], seg=40, seg2=4, axis='z'))
    make_dyn(K.join(p), 'REEL', origin=(x, y, z))


def preview_lights(scale=1.0):
    """Point lights at the lt_* markers so Cycles previews look like the game's light pool."""
    for o in list(bpy.data.objects):
        if o.name.startswith('lt_'):
            c = o.get('c', 0xffb766)
            ld = bpy.data.lights.new(o.name + '_L', 'POINT')
            ld.color = K.hexrgb(int(c))
            ld.energy = 900 * float(o.get('i', 1.0)) * scale
            ld.shadow_soft_size = 0.3
            lo = bpy.data.objects.new(o.name + '_L', ld)
            bpy.context.collection.objects.link(lo)
            lo.location = o.location


# ================================================================ main
if __name__ == '__main__':
    import time
    t0 = time.time()
    M = build()
    print('built in', round(time.time() - t0, 1), 's;', len(K._statics), 'static objects')
    fast = os.environ.get('FAST')
    tris = sum(len(o.data.loop_triangles) if (o.data.calc_loop_triangles() or True) else 0 for o in bpy.data.objects if o.type == 'MESH' and not o.get('col'))
    print('triangles (before AO dicing):', tris)
    K.finish('academy', ao=not fast, ao_distance=4.0, ao_edge=7.0)
    print('finished in', round(time.time() - t0, 1), 's')
    if 'render' in sys.argv:
        shots = [((0, 26, 95), (0, 30, -60)), ((-4, 10, 70), (0, 8, 20)), ((10, 23.5, -15), (-6, 24, -45)), ((0, 26, -55), (0, 24, -100)),
                 ((-10, 30, -118), (10, 38, -130)), ((22, 51, -102), (50, 50, -135)), ((60, 46, -157), (40, 43, -172)), ((44, 46, -192), (44, 75, -205)),
                 ((14, 84, -199), (4, 90, -210))]
        sel = [int(a) for a in os.environ.get('SHOTS', '').split(',') if a != '']
        if sel:
            shots = [shots[i] for i in sel]
        preview_lights()
        K.render('academy', shots, res=(960, 540), samples=int(os.environ.get('SAMPLES', '24')), sun=(35, -30), sky=(0.05, 0.07, 0.16), strength=1.4, world=0.5)

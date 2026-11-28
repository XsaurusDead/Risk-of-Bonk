# Risk of Bonk — the environment set, built procedurally in Blender (bpy), one shared style.
#
#   blender --background --python tools/blender/env.py -- assets/models/game/env
#
# Writes three files:
#   env.glb       rocks and stone (boulders, mossy / snowy / lava rocks, slabs, pebbles, cliffs, sandstone,
#                 basalt, obsidian, crystals, floating islands) and plants and ground cover (grass tufts,
#                 flowers, ferns, bushes, reeds, mushrooms, giant / glowing shrooms, cacti, dead shrubs,
#                 bones, void tendrils, star lilies, moss patches)
#   sky.glb       sun (core, halo, rays), moon (+ halo), the star field, clouds and a ringed planet
#   lootbeam.glb  the item light beam: core column, spiral ribbons and the rune circle on the ground
#
# Every object is one mesh with vertex colours (COLOR_0) and named materials; the game builds its own
# materials from those names (rock = lit + rock texture, leaf / foliage = swaying, glow / crystal / ice =
# self-lit, sky / skyadd / beam = unlit). Base colours are mostly neutral so each stage can tint them.
# Smooth shading with sharp edges above ~40 degrees (cut rock faces, crystal facets stay crisp).
# Blender is Z-up; models stand on z = 0. Sky discs face -Y (three.js +Z, the side lookAt() turns to the camera).
import bpy, bmesh, math, random, sys, os
from mathutils import Vector, Matrix, Quaternion, Euler, noise

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else '/tmp/env'
os.makedirs(OUT, exist_ok=True)
TAU = math.pi * 2


def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rgb(h):
    return Vector((lin(((h >> 16) & 255) / 255), lin(((h >> 8) & 255) / 255), lin((h & 255) / 255)))


def grey(v):
    return Vector((v, v, v))


def mix(a, b, t):
    return a.lerp(b, max(0.0, min(1.0, t)))


def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def fbm(p, octaves=3):
    s, amp, f = 0.0, 1.0, 1.0
    for _ in range(octaves):
        s += noise.noise(p * f) * amp
        amp *= 0.5
        f *= 2.0
    return s


# ------------------------------------------------------------------ scene + materials
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def material(name):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    vc = nt.nodes.new('ShaderNodeVertexColor')
    vc.layer_name = 'Col'
    nt.links.new(vc.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.25 if name in ('crystal', 'ice') else 0.9
    if name in ('glow', 'sky', 'skyadd', 'beam'):
        nt.links.new(vc.outputs['Color'], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = 1.0
    m.use_backface_culling = name not in ('leaf', 'sky', 'skyadd', 'beam')
    return m


class Kit:
    """One mesh being built: bmesh + point colours + per-face material names."""

    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.col = self.bm.verts.layers.float_color.new('Col')
        self.mats = []

    def mi(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def setmat(self, vs, m):
        i = self.mi(m)
        for f in {f for v in vs for f in v.link_faces}:
            f.material_index = i
        return vs

    def paint(self, vs, fn):
        """fn(co, normal) -> colour Vector (linear)."""
        self.bm.normal_update()
        for v in vs:
            c = fn(v.co, v.normal)
            v[self.col] = (c[0], c[1], c[2], 1.0)
        return vs

    def color(self, vs, c):
        for v in vs:
            v[self.col] = (c[0], c[1], c[2], 1.0)
        return vs

    def done(self, scene, sharp=42, uvfn=None):
        bm = self.bm
        # COLOR_0 is stored normalised: keep every channel in 0..1 (brightness above 1 is set in the game)
        for v in bm.verts:
            c = v[self.col]
            v[self.col] = (min(max(c[0], 0.0), 1.0), min(max(c[1], 0.0), 1.0), min(max(c[2], 0.0), 1.0), 1.0)
        if uvfn:
            uv = bm.loops.layers.uv.new('UVMap')
            for f in bm.faces:
                for l in f.loops:
                    l[uv].uv = uvfn(l.vert.co)
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        for m in self.mats:
            me.materials.append(material(m))
        me.shade_smooth()
        if sharp:
            me.set_sharp_from_angle(angle=math.radians(sharp))
        if me.color_attributes:
            me.color_attributes.active_color_index = 0
            me.color_attributes.render_color_index = 0
        ob = bpy.data.objects.new(self.name, me)
        scene.collection.objects.link(ob)
        return ob


def xform(k, vs, loc=(0, 0, 0), rot=None, scale=(1, 1, 1)):
    M = Matrix.Diagonal((scale[0], scale[1], scale[2], 1))
    if rot is not None:
        q = rot if isinstance(rot, Quaternion) else Euler(rot).to_quaternion()
        M = q.to_matrix().to_4x4() @ M
    bmesh.ops.transform(k.bm, matrix=Matrix.Translation(Vector(loc)) @ M, verts=list(vs))
    return vs


# ------------------------------------------------------------------ primitives
def ico(k, sub=2, r=1.0):
    # built in its own bmesh and copied in: create_icosphere may touch other geometry of the target
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=sub, radius=r)
    vm = {v: k.bm.verts.new(v.co) for v in tmp.verts}
    for f in tmp.faces:
        k.bm.faces.new([vm[v] for v in f.verts])
    tmp.free()
    return list(vm.values())


def displace(vs, amp, freq, seed, octaves=3):
    off = Vector((seed * 17.31 % 97, seed * 7.77 % 89, seed * 3.13 % 83))
    for v in vs:
        d = v.co.normalized() if v.co.length > 1e-6 else Vector((0, 0, 1))
        v.co += d * (fbm(v.co * freq + off, octaves) * amp)


def lathe(k, prof, seg=16, loc=(0, 0, 0), radial=None):
    """Revolve a profile [(r, z), ...] around Z. radial(angle, r, z) -> radius multiplier (ribs)."""
    loc = Vector(loc)
    rings = []
    for (r, z) in prof:
        if r < 1e-5:
            rings.append([k.bm.verts.new(loc + Vector((0, 0, z)))])
        else:
            ring = []
            for i in range(seg):
                a = i / seg * TAU
                rr = r * (radial(a, r, z) if radial else 1.0)
                ring.append(k.bm.verts.new(loc + Vector((math.cos(a) * rr, math.sin(a) * rr, z))))
            rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        if len(r0) == 1 and len(r1) == 1:
            continue
        if len(r0) == 1:
            for i in range(seg):
                k.bm.faces.new((r0[0], r1[i], r1[(i + 1) % seg]))
        elif len(r1) == 1:
            for i in range(seg):
                k.bm.faces.new((r0[i], r1[0], r0[(i + 1) % seg]))
        else:
            for i in range(seg):
                k.bm.faces.new((r0[i], r1[i], r1[(i + 1) % seg], r0[(i + 1) % seg]))
    return [v for r in rings for v in r]


def tube(k, pts, radii, seg=8, cap=True, ribs=0, rib_amp=0.0):
    """Swept tube along a polyline (parallel-transport frames). radii per point (0 = pointed)."""
    pts = [Vector(p) for p in pts]
    n = len(pts)
    tans = [(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(n)]
    ref = Vector((1, 0, 0)) if abs(tans[0].x) < 0.9 else Vector((0, 1, 0))
    nrm = (ref - tans[0] * ref.dot(tans[0])).normalized()
    rings = []
    for i, p in enumerate(pts):
        t = tans[i]
        nrm = (nrm - t * nrm.dot(t)).normalized()
        b = t.cross(nrm)
        r = radii[i]
        if r < 1e-5:
            rings.append([k.bm.verts.new(p)])
            continue
        ring = []
        for j in range(seg):
            a = j / seg * TAU
            rr = r * (1 + rib_amp * math.cos(a * ribs)) if ribs else r
            ring.append(k.bm.verts.new(p + (nrm * math.cos(a) + b * math.sin(a)) * rr))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        if len(r0) == 1 and len(r1) == 1:
            continue
        if len(r1) == 1:
            for j in range(seg):
                k.bm.faces.new((r0[j], r0[(j + 1) % seg], r1[0]))
        elif len(r0) == 1:
            for j in range(seg):
                k.bm.faces.new((r0[0], r1[(j + 1) % seg], r1[j]))
        else:
            for j in range(seg):
                k.bm.faces.new((r0[j], r0[(j + 1) % seg], r1[(j + 1) % seg], r1[j]))
    if cap:
        if len(rings[0]) > 1:
            k.bm.faces.new(list(reversed(rings[0])))
        if len(rings[-1]) > 1:
            k.bm.faces.new(rings[-1])
    return [v for r in rings for v in r]


def leaf(k, pts, widths, side, cols, fold=0.25):
    """A folded leaf / blade strip: left, raised middle and right edge per row; zero width = one tip vertex."""
    pts = [Vector(p) for p in pts]
    side = Vector(side).normalized()
    n = len(pts)
    rows = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        nn = t.cross(side).normalized()
        w = widths[i] / 2
        c = cols[i]
        if w < 1e-5:
            v = k.bm.verts.new(p)
            v[k.col] = (c[0], c[1], c[2], 1)
            rows.append([v])
            continue
        row = [k.bm.verts.new(p - side * w), k.bm.verts.new(p + nn * w * fold), k.bm.verts.new(p + side * w)]
        for v in row:
            v[k.col] = (c[0], c[1], c[2], 1)
        rows.append(row)
    for r0, r1 in zip(rows, rows[1:]):
        if len(r1) == 1 and len(r0) == 3:
            k.bm.faces.new((r0[0], r0[1], r1[0]))
            k.bm.faces.new((r0[1], r0[2], r1[0]))
        elif len(r0) == 3 and len(r1) == 3:
            k.bm.faces.new((r0[0], r0[1], r1[1], r1[0]))
            k.bm.faces.new((r0[1], r0[2], r1[2], r1[1]))
    return [v for r in rows for v in r]


def curve(p0, d, length, bend, segs, up=Vector((0, 0, 1)), droop=0.0):
    """Points along a blade growing from p0 in direction d, bending away by `bend` (x t^2)."""
    p0, d = Vector(p0), Vector(d).normalized()
    hor = Vector((d.x, d.y, 0))
    hor = hor.normalized() if hor.length > 1e-4 else Vector((1, 0, 0))
    out = []
    for i in range(segs + 1):
        t = i / segs
        out.append(p0 + d * length * t + hor * bend * length * t * t - up * droop * length * t * t * t)
    return out


def rock(k, seed, sub=4, cuts=6, rough=0.2, scale=(1, 1, 0.75), base=0.42, loc=(0, 0, 0), rot=0.0, mat='rock'):
    """A stylised rock: noisy icosphere, chopped by random planes (flat faces) and a flat base."""
    rnd = random.Random(seed)
    vs = ico(k, sub)
    displace(vs, rough, 1.3, seed)
    planes = [(Vector((0, 0, -1)), base)]
    for _ in range(cuts):
        n = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.25, 1.0))).normalized()
        planes.append((n, rnd.uniform(0.66, 0.92)))
    for v in vs:
        for n, d in planes:
            t = v.co.dot(n)
            if t > d:
                v.co -= n * (t - d)
    xform(k, vs, loc=(loc[0], loc[1], loc[2] + base * scale[2]), rot=(0, 0, rot), scale=scale)
    k.setmat(vs, mat)
    return vs


def rock_paint(base_col, dark=0.55, var=0.4, freq=2.2, seed=0, top=None, top_amt=0.0, top_thresh=0.55):
    off = Vector((seed * 3.7, seed * 1.3, seed * 5.1))

    def fn(co, n):
        c = base_col * (1 - var / 2 + var * (0.5 + 0.5 * fbm(co * freq + off)))
        c = c * (dark + (1 - dark) * sstep(-0.1, 1.0, co.z))
        c = c * (0.9 + 0.15 * max(n.z, 0))
        if top is not None:
            t = sstep(top_thresh, top_thresh + 0.25, n.z + 0.25 * fbm(co * 3.1 + off)) * top_amt
            c = mix(c, top, t)
        return c
    return fn


# ================================================================== ROCKS AND STONE
def m_boulder(sc, i):
    k = Kit('B_Boulder_%d' % i)
    vs = rock(k, 10 + i * 7, cuts=5 + i, rough=0.2 + 0.03 * i, scale=(1.0 + 0.1 * i, 0.9, 0.7 + 0.08 * (i % 2)))
    k.paint(vs, rock_paint(grey(0.42), seed=i))
    return k.done(sc)


def m_mossrock(sc, i):
    k = Kit('B_MossRock_%d' % i)
    vs = rock(k, 40 + i * 5, cuts=6, rough=0.24, scale=(1.1, 1.0, 0.75 + 0.1 * i))
    k.paint(vs, rock_paint(rgb(0x8a8478), seed=i + 3, top=rgb(0x5c8f34), top_amt=1.0, top_thresh=0.45))
    return k.done(sc)


def m_snowrock(sc, i):
    k = Kit('B_SnowRock_%d' % i)
    vs = rock(k, 70 + i * 9, cuts=6, rough=0.22, scale=(1.1, 1.0, 0.8))
    k.paint(vs, rock_paint(rgb(0x7d8896), seed=i + 7, top=rgb(0xf4f8ff), top_amt=1.0, top_thresh=0.35))
    return k.done(sc)


def m_cluster(sc, i):
    k = Kit('B_RockCluster_%d' % i)
    rnd = random.Random(90 + i)
    allv = []
    for j in range(4 + i):
        a = j * 2.1 + rnd.random()
        d = 0 if j == 0 else rnd.uniform(0.7, 1.3)
        s = 1.0 if j == 0 else rnd.uniform(0.35, 0.6)
        allv += rock(k, 100 + i * 13 + j, sub=3 if j else 4, cuts=5, rough=0.2,
                     scale=(s * 1.1, s, s * rnd.uniform(0.7, 1.2)), loc=(math.cos(a) * d, math.sin(a) * d, 0), rot=rnd.random() * TAU)
    k.paint(allv, rock_paint(grey(0.45), seed=i + 11))
    return k.done(sc)


def m_slab(sc, i):
    """Flat stone slabs half sunk into the ground (ground structure, walkable)."""
    k = Kit('B_Slab_%d' % i)
    rnd = random.Random(130 + i)
    allv = []
    for j in range(3 + i):
        a, d = rnd.random() * TAU, (0 if j == 0 else rnd.uniform(0.9, 1.6))
        s = rnd.uniform(0.6, 1.0)
        allv += rock(k, 140 + j * 3 + i, sub=3, cuts=7, rough=0.1, scale=(s, s * rnd.uniform(0.6, 0.9), 0.22), base=0.3,
                     loc=(math.cos(a) * d, math.sin(a) * d, -0.03), rot=rnd.random() * TAU)
    k.paint(allv, rock_paint(grey(0.5), dark=0.8, var=0.3, seed=i + 17))
    return k.done(sc)


def m_pebbles(sc, i):
    k = Kit('B_Pebbles_%d' % i)
    rnd = random.Random(160 + i)
    allv = []
    for j in range(9):
        a, d = rnd.random() * TAU, rnd.uniform(0, 0.7)
        s = rnd.uniform(0.07, 0.16)
        allv += rock(k, 170 + j + i * 20, sub=2, cuts=3, rough=0.12, scale=(s * 1.2, s, s * 0.7), loc=(math.cos(a) * d, math.sin(a) * d, 0), rot=rnd.random() * TAU)
    k.paint(allv, rock_paint(grey(0.5), dark=0.75, var=0.6, seed=i))
    return k.done(sc, sharp=60)


def m_cliff(sc, i):
    """Tall layered rock: stacked chopped blocks, slightly offset."""
    k = Kit('B_Cliff_%d' % i)
    rnd = random.Random(200 + i)
    allv, z = [], 0.0
    for j in range(4):
        s = 1.2 - j * 0.18
        h = rnd.uniform(0.55, 0.8)
        allv += rock(k, 210 + j + i * 10, sub=3, cuts=6, rough=0.12, scale=(s * 1.1, s, h), base=0.5,
                     loc=(rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15), z), rot=rnd.random() * TAU)
        z += h * 0.85
    k.paint(allv, rock_paint(grey(0.45), dark=0.6, seed=i + 23))
    return k.done(sc)


def m_sandstone(sc, i):
    """Banded desert mesa / hoodoo."""
    k = Kit('B_Sandstone_%d' % i)
    rnd = random.Random(240 + i)
    allv, z = [], 0.0
    widths = [1.3, 1.0, 1.15, 0.8] if i == 1 else [1.0, 0.7, 0.55, 0.9]
    for j, w in enumerate(widths):
        h = rnd.uniform(0.45, 0.7)
        allv += rock(k, 250 + j + i * 10, sub=3, cuts=7, rough=0.08, scale=(w, w * 0.9, h), base=0.5, loc=(0, 0, z), rot=rnd.random() * TAU)
        z += h * 0.88
    bands = [rgb(0xd9a066), rgb(0xc07a46), rgb(0xe8c08a), rgb(0xb0643a)]

    def fn(co, n):
        b = bands[int((co.z * 3.2 + 0.4 * fbm(co * 1.5)) % 4)]
        return b * (0.82 + 0.25 * (0.5 + 0.5 * fbm(co * 4))) * (0.9 + 0.12 * max(n.z, 0))
    k.paint(allv, fn)
    return k.done(sc)


def m_lavarock(sc, i):
    """Dark basalt rock with glowing magma cracks."""
    k = Kit('B_LavaRock_%d' % i)
    vs = rock(k, 280 + i * 3, cuts=6, rough=0.26, scale=(1.1, 1.0, 0.8))
    off = Vector((i * 5.0, 2.0, 1.0))
    crack = lambda co: abs(noise.noise(co * 1.8 + off)) < 0.045
    k.paint(vs, lambda co, n: rgb(0xff6a10) * 1.0 if crack(co) else rock_paint(grey(0.11), dark=0.7, var=0.5, seed=i)(co, n))
    gi = k.mi('glow')
    for f in k.bm.faces:
        if sum(1 for v in f.verts if crack(v.co)) >= 2:
            f.material_index = gi
    return k.done(sc)


def m_basalt(sc, i):
    """Cluster of hexagonal basalt columns."""
    k = Kit('B_Basalt_%d' % i)
    rnd = random.Random(300 + i)
    allv = []
    pos = [(0, 0)] + [(math.cos(a) * 0.36, math.sin(a) * 0.36) for a in [j * TAU / 6 + 0.5 for j in range(6)]]
    for (x, y) in pos:
        h = rnd.uniform(0.6, 1.8) * (1.2 if (x, y) == (0, 0) else 1)
        tilt = rnd.uniform(-0.06, 0.06)
        vs = lathe(k, [(0, 0), (0.2, 0), (0.2, h), (0.17, h + 0.04), (0, h + 0.05)], seg=6, loc=(x, y, 0))
        xform(k, vs, rot=(tilt, tilt, 0))
        allv += vs
    k.setmat(allv, 'rock')
    k.paint(allv, lambda co, n: grey(0.12) * (0.7 + 0.6 * max(n.z, 0)) * (0.85 + 0.3 * (0.5 + 0.5 * fbm(co * 5))))
    return k.done(sc, sharp=35)


def shard(k, base, d, length, r, seg=6, tip=0.3):
    """Crystal / shard: prism with a pointed tip along direction d."""
    vs = lathe(k, [(0, 0), (r * 0.8, 0), (r, length * 0.12), (r, length * (1 - tip)), (0, length)], seg=seg)
    q = Vector((0, 0, 1)).rotation_difference(Vector(d).normalized())
    xform(k, vs, loc=base, rot=q)
    return vs


def crystal_cluster(k, seed, n=7, length=1.6, r=0.18, seg=6, spread=0.55):
    rnd = random.Random(seed)
    allv = []
    for j in range(n):
        if j == 0:
            d, L = Vector((0, 0, 1)), length
        else:
            a = rnd.random() * TAU
            d = Vector((math.cos(a) * spread, math.sin(a) * spread, 1)).normalized()
            L = length * rnd.uniform(0.4, 0.8)
        base = Vector((rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15), -0.05)) if j else Vector((0, 0, -0.05))
        allv.append(shard(k, base, d, L, r * (1 if j == 0 else rnd.uniform(0.55, 0.85)), seg))
    return allv


def m_crystal(sc, i):
    """Light crystal cluster on a small rock (tinted per stage: cyan in the hollow, gold on the throne)."""
    k = Kit('B_Crystal_%d' % i)
    rv = rock(k, 330 + i, sub=2, cuts=5, rough=0.15, scale=(0.6, 0.55, 0.3))
    k.paint(rv, rock_paint(grey(0.3), seed=i))
    for vs in crystal_cluster(k, 340 + i, n=6 + i * 2, length=1.5 + 0.3 * i):
        k.setmat(vs, 'crystal')
        k.paint(vs, lambda co, n: mix(grey(0.55), grey(1.0), sstep(0.0, 1.4, co.z)) * (0.85 + 0.2 * max(n.z, 0)))
    return k.done(sc, sharp=30)


def m_voidcrystal(sc, i):
    k = Kit('B_VoidCrystal_%d' % i)
    rv = rock(k, 360 + i, sub=2, cuts=5, rough=0.15, scale=(0.7, 0.6, 0.3))
    k.paint(rv, rock_paint(rgb(0x2a1a40), seed=i))
    for vs in crystal_cluster(k, 370 + i, n=5 + i * 2, length=2.0, r=0.2, seg=5, spread=0.7):
        k.setmat(vs, 'crystal')
        k.paint(vs, lambda co, n: mix(rgb(0x2a0a50), rgb(0xc070ff), sstep(0.2, 1.8, co.z)))
    return k.done(sc, sharp=30)


def m_icecrystal(sc, i):
    k = Kit('B_IceCrystal_%d' % i)
    for vs in crystal_cluster(k, 390 + i, n=6 + i * 2, length=1.8, r=0.22, seg=6, spread=0.6):
        k.setmat(vs, 'ice')
        k.paint(vs, lambda co, n: mix(rgb(0x7ab8e8), rgb(0xf0fbff), sstep(0.0, 1.6, co.z)))
    rv = rock(k, 395 + i, sub=2, cuts=5, rough=0.15, scale=(0.7, 0.6, 0.25))
    k.paint(rv, rock_paint(rgb(0x7d8896), seed=i, top=rgb(0xf4f8ff), top_amt=1, top_thresh=0.3))
    return k.done(sc, sharp=30)


def m_obsidian(sc, i):
    k = Kit('B_Obsidian_%d' % i)
    for vs in crystal_cluster(k, 410 + i, n=4 + i * 2, length=2.2, r=0.26, seg=4, spread=0.5):
        k.setmat(vs, 'ice')
        k.paint(vs, lambda co, n: mix(rgb(0x120a14), rgb(0x4a2050), sstep(0.8, 2.2, co.z)))
    rv = rock(k, 415 + i, sub=2, cuts=5, rough=0.2, scale=(0.8, 0.7, 0.3))
    k.paint(rv, rock_paint(grey(0.08), seed=i))
    return k.done(sc, sharp=30)


def m_floatrock(sc, i):
    """Floating island: grassy top, rocky cone hanging below, dangling roots, small crystals."""
    k = Kit('B_FloatRock_%d' % i)
    rnd = random.Random(430 + i)
    vs = ico(k, 3)
    displace(vs, 0.18, 1.6, 431 + i)
    for v in vs:
        if v.co.z > 0.15:
            v.co.z = 0.15 + (v.co.z - 0.15) * 0.15
        else:
            v.co.x *= 0.55 + 0.45 * (1 + v.co.z)
            v.co.y *= 0.55 + 0.45 * (1 + v.co.z)
            v.co.z = 0.15 + (v.co.z - 0.15) * 1.6
    xform(k, vs, scale=(1.3, 1.2, 1.0))
    k.setmat(vs, 'rock')
    k.paint(vs, lambda co, n: mix(rock_paint(grey(0.4), dark=0.5, seed=i)(co, n), rgb(0x5a9a3a), sstep(0.5, 0.8, n.z) if co.z > 0.05 else 0))
    for j in range(7):
        a = rnd.random() * TAU
        p = Vector((math.cos(a) * 0.7, math.sin(a) * 0.6, -0.2))
        pts = [p + Vector((math.sin(t * 3 + j) * 0.06, 0, -t * rnd.uniform(0.6, 1.2))) for t in [s / 4 for s in range(5)]]
        rv = tube(k, pts, [0.04, 0.035, 0.03, 0.02, 0.0], seg=5)
        k.setmat(rv, 'env')
        k.color(rv, rgb(0x4a3422))
    for vs in crystal_cluster(k, 440 + i, n=3, length=0.6, r=0.08, spread=0.6):
        xform(k, vs, loc=(0.3, -0.2, 0.15))
        k.setmat(vs, 'crystal')
        k.color(vs, rgb(0xd0a0ff))
    return k.done(sc)


# ================================================================== PLANTS AND GROUND
def m_grass(sc, i):
    """Grass tuft: curved, folded blades (greyscale-ish so each stage tints it)."""
    k = Kit('B_Grass_%d' % i)
    rnd = random.Random(500 + i)
    allv = []
    for j in range(12 + i * 4):
        a = rnd.random() * TAU
        r = rnd.uniform(0, 0.16)
        p0 = Vector((math.cos(a) * r, math.sin(a) * r, -0.02))
        d = Vector((math.cos(a) * rnd.uniform(0.15, 0.45), math.sin(a) * rnd.uniform(0.15, 0.45), 1))
        L = rnd.uniform(0.35, 0.7) * (1.25 if i == 2 else 1)
        pts = curve(p0, d, L, rnd.uniform(0.1, 0.4), 4)
        w = rnd.uniform(0.04, 0.07)
        side = Vector((-math.sin(a), math.cos(a), 0))
        lo, hi = rnd.uniform(0.45, 0.55), rnd.uniform(0.95, 1.0)
        cols = [mix(grey(lo), Vector((hi, hi, hi * 0.85)), t / 4) for t in range(5)]
        allv += leaf(k, pts, [w, w * 0.9, w * 0.7, w * 0.4, 0], side, cols, fold=0.35)
    k.setmat(allv, 'leaf')
    return k.done(sc, sharp=0)


FLOWER_COLS = [[0xff4a5a, 0xffd23a, 0xffffff], [0x9a6aff, 0x4ab0ff, 0xffffff], [0xffa030, 0xff6ab0, 0xfff27a]]


def flower(k, p, h, petal_col, center_col, n=6, size=0.09, rnd=None):
    stem = curve(p, Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), 1)), h, 0.1, 4)
    sv = tube(k, stem, [0.012, 0.011, 0.01, 0.009, 0.008], seg=5, cap=False)
    k.setmat(sv, 'leaf')
    k.color(sv, rgb(0x3f7a2a))
    top = stem[-1]
    cv = ico(k, 1, size * 0.35)
    xform(k, cv, loc=top + Vector((0, 0, 0.01)), scale=(1, 1, 0.6))
    k.setmat(cv, 'leaf')
    k.color(cv, rgb(center_col))
    for j in range(n):
        a = j / n * TAU + rnd.random() * 0.3
        d = Vector((math.cos(a), math.sin(a), 0.35))
        pts = curve(top, d, size, -0.3, 3)
        side = Vector((-math.sin(a), math.cos(a), 0))
        c = rgb(petal_col)
        pv = leaf(k, pts, [size * 0.25, size * 0.6, size * 0.55, 0], side, [c * 0.8, c, c, c * 1.05], fold=0.2)
        k.setmat(pv, 'leaf')
    # two leaves at the stem
    for s in (-1, 1):
        a = rnd.random() * TAU
        d = Vector((math.cos(a), math.sin(a), 0.6))
        pts = curve(stem[1], d, h * 0.35, 0.3, 3, droop=0.4)
        lv = leaf(k, pts, [0.01, 0.04, 0.03, 0], Vector((-math.sin(a), math.cos(a), 0)), [rgb(0x3f7a2a)] * 4, fold=0.4)
        k.setmat(lv, 'leaf')


def m_flowers(sc, i):
    k = Kit('B_Flowers_%d' % i)
    rnd = random.Random(540 + i)
    pal = FLOWER_COLS[i - 1]
    for j in range(7):
        a, r = rnd.random() * TAU, rnd.uniform(0, 0.35)
        flower(k, Vector((math.cos(a) * r, math.sin(a) * r, -0.02)), rnd.uniform(0.3, 0.55), pal[j % 2], pal[2] if j % 2 == 0 else 0xffd23a, n=5 + (j % 3), rnd=rnd)
    return k.done(sc, sharp=0)


def m_fern(sc, i):
    k = Kit('B_Fern_%d' % i)
    rnd = random.Random(560 + i)
    allv = []
    for j in range(11):
        a = j / 11 * TAU + rnd.random() * 0.3
        d = Vector((math.cos(a) * 0.8, math.sin(a) * 0.8, 1))
        L = rnd.uniform(0.7, 1.0)
        spine = curve(Vector((0, 0, 0)), d, L, 0.5, 8, droop=0.5)
        side = Vector((-math.sin(a), math.cos(a), 0))
        sv = leaf(k, spine, [0.03] * 8 + [0], side, [rgb(0x2f6a24)] * 9, fold=0.2)
        allv += sv
        for s in range(1, 8):
            t = s / 8
            p = spine[s]
            for sd in (-1, 1):
                ld = (side * sd + (spine[min(s + 1, 8)] - p).normalized() * 0.6).normalized()
                L2 = 0.3 * (1 - t * 0.6)
                pts = [p, p + ld * L2 * 0.5 + Vector((0, 0, -0.02)), p + ld * L2 + Vector((0, 0, -0.05))]
                c = mix(rgb(0x2f7a2a), rgb(0x8ad050), t)
                allv += leaf(k, pts, [0.03, 0.07 * (1 - t * 0.5), 0], Vector((0, 0, 1)).cross(ld), [c * 0.8, c, c * 1.1], fold=0.3)
    k.setmat(allv, 'leaf')
    return k.done(sc, sharp=0)


def m_bush(sc, i):
    """Rounded bush: overlapping leafy blobs plus small leaves poking out (blossoms on #2)."""
    k = Kit('B_Bush_%d' % i)
    rnd = random.Random(580 + i)
    blobs = []
    for j in range(6):
        a = rnd.random() * TAU
        d = 0 if j == 0 else rnd.uniform(0.35, 0.6)
        r = 0.6 if j == 0 else rnd.uniform(0.35, 0.5)
        c = Vector((math.cos(a) * d, math.sin(a) * d, r * 0.8 + (0.25 if j == 0 else 0)))
        vs = ico(k, 2, r)
        displace(vs, 0.12 * r / 0.5, 3.0, 590 + j + i * 7)
        xform(k, vs, loc=c, scale=(1, 1, 0.85))
        blobs.append((c, r))
        k.setmat(vs, 'foliage')
        k.paint(vs, lambda co, n: mix(rgb(0x2f5a22), rgb(0x8ac850), sstep(0.0, 1.3, co.z) * 0.7 + 0.3 * max(n.z, 0)) * (0.85 + 0.3 * (0.5 + 0.5 * noise.noise(co * 6))))
    for j in range(36):
        c, r = blobs[rnd.randrange(len(blobs))]
        u = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.2, 1))).normalized()
        p = c + u * r * 0.95
        if p.z < 0.1:
            continue
        pts = [p, p + u * 0.08, p + u * 0.16]
        side = u.cross(Vector((0, 0, 1))).normalized() if abs(u.z) < 0.95 else Vector((1, 0, 0))
        cc = mix(rgb(0x2f6a24), rgb(0x8ad050), p.z / 1.3)
        lv = leaf(k, pts, [0.03, 0.09, 0], side, [cc, cc * 1.1, cc * 1.2], fold=0.3)
        k.setmat(lv, 'leaf')
    if i == 2:
        for j in range(14):
            c, r = blobs[rnd.randrange(len(blobs))]
            u = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0, 1))).normalized()
            bv = ico(k, 1, 0.05)
            xform(k, bv, loc=c + u * r)
            k.setmat(bv, 'env')
            k.color(bv, rgb(0xff5a8a) if j % 2 else rgb(0xfff0f0))
    return k.done(sc, sharp=0)


def m_reeds(sc, i):
    """Reeds and cattails (grow by the water)."""
    k = Kit('B_Reeds_%d' % i)
    rnd = random.Random(620 + i)
    for j in range(16):
        a, r = rnd.random() * TAU, rnd.uniform(0, 0.3)
        p0 = Vector((math.cos(a) * r, math.sin(a) * r, -0.05))
        L = rnd.uniform(0.9, 1.6)
        d = Vector((math.cos(a) * 0.12, math.sin(a) * 0.12, 1))
        pts = curve(p0, d, L, 0.15 if j % 3 else 0.05, 5)
        side = Vector((-math.sin(a), math.cos(a), 0))
        cols = [mix(rgb(0x4a6a2a), rgb(0xa8c060), t / 5) for t in range(6)]
        v = leaf(k, pts, [0.05, 0.045, 0.04, 0.03, 0.02, 0], side, cols, fold=0.5)
        k.setmat(v, 'leaf')
        if j % 4 == 0:
            top = pts[-2]
            cv = lathe(k, [(0, -0.12), (0.035, -0.1), (0.04, 0.05), (0.03, 0.1), (0, 0.12)], seg=8, loc=top)
            k.setmat(cv, 'leaf')
            k.color(cv, rgb(0x5a3a22))
    return k.done(sc, sharp=0)


def mushroom(k, p, h, r, cap_col, stem_col, spots=None, glow=False, rnd=None, lean=0.0):
    stem = curve(p, Vector((lean, lean * 0.5, 1)), h, 0.05, 4)
    sv = tube(k, stem, [r * 0.38, r * 0.3, r * 0.27, r * 0.25, r * 0.24], seg=10, cap=False)
    k.setmat(sv, 'env')
    k.paint(sv, lambda co, n: rgb(stem_col) * (0.75 + 0.25 * sstep(p.z, p.z + h, co.z)))
    top = stem[-1]
    cap = lathe(k, [(0, -r * 0.1), (r * 0.9, -r * 0.18), (r * 1.0, -r * 0.05), (r * 0.92, r * 0.25), (r * 0.6, r * 0.5), (0, r * 0.6)], seg=18, loc=top,
                radial=lambda a, rr, z: 1 + 0.04 * math.sin(a * 5))
    k.setmat(cap, 'env')
    k.paint(cap, lambda co, n: rgb(cap_col) * (0.55 + 0.5 * max(n.z, 0)) if n.z > -0.3 else rgb(0xf0e0c8) * 0.7)
    if glow:
        gills = lathe(k, [(r * 0.25, -r * 0.08), (r * 0.88, -r * 0.16)], seg=18, loc=top)
        k.setmat(gills, 'glow')
        k.color(gills, rgb(cap_col) * 1.2)
    if spots:
        for j in range(int(5 + r * 6)):
            a = rnd.random() * TAU
            rr = rnd.uniform(0.2, 0.8) * r
            z = r * 0.55 * (1 - (rr / r) ** 2) + r * 0.02
            sp = ico(k, 1, r * rnd.uniform(0.07, 0.12))
            xform(k, sp, loc=top + Vector((math.cos(a) * rr, math.sin(a) * rr, z)), scale=(1, 1, 0.45))
            k.setmat(sp, 'glow' if glow else 'env')
            k.color(sp, rgb(spots))


def m_mushrooms(sc, i):
    k = Kit('B_Mushrooms_%d' % i)
    rnd = random.Random(650 + i)
    for j in range(5):
        a, d = rnd.random() * TAU, (0 if j == 0 else rnd.uniform(0.15, 0.35))
        s = 1 if j == 0 else rnd.uniform(0.45, 0.7)
        mushroom(k, Vector((math.cos(a) * d, math.sin(a) * d, -0.02)), 0.28 * s, 0.17 * s, 0xd23a2a if i == 1 else 0xc89a5a, 0xf0e6d6,
                 spots=0xfff4ea if i == 1 else None, rnd=rnd, lean=rnd.uniform(-0.2, 0.2))
    return k.done(sc, sharp=0)


def m_giantshroom(sc, i):
    k = Kit('B_GiantShroom_%d' % i)
    rnd = random.Random(680 + i)
    col = [0x8a4ad8, 0x2ab8a8][i - 1]
    mushroom(k, Vector((0, 0, 0)), 3.0 + i * 0.6, 1.5, col, 0xd8d0e0, spots=0xb8fff4 if i == 1 else 0xf0b8ff, glow=True, rnd=rnd, lean=0.12)
    for j in range(3):
        a = rnd.random() * TAU
        mushroom(k, Vector((math.cos(a) * 0.7, math.sin(a) * 0.7, 0)), rnd.uniform(0.6, 1.1), rnd.uniform(0.3, 0.45), col, 0xd8d0e0, spots=0xb8fff4, glow=True, rnd=rnd, lean=rnd.uniform(-0.3, 0.3))
    return k.done(sc, sharp=0)


def m_glowshroom(sc, i):
    k = Kit('B_GlowShroom_%d' % i)
    rnd = random.Random(700 + i)
    for j in range(7):
        a, d = rnd.random() * TAU, rnd.uniform(0, 0.3)
        s = rnd.uniform(0.5, 1.0)
        p = Vector((math.cos(a) * d, math.sin(a) * d, -0.02))
        stem = curve(p, Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), 1)), 0.3 * s, 0.1, 3)
        sv = tube(k, stem, [0.025 * s, 0.02 * s, 0.018 * s, 0.016 * s], seg=6, cap=False)
        k.setmat(sv, 'env')
        k.color(sv, rgb(0xb8c8d0))
        cap = lathe(k, [(0, -0.01), (0.08 * s, -0.015), (0.075 * s, 0.03 * s), (0, 0.06 * s)], seg=10, loc=stem[-1])
        k.setmat(cap, 'glow')
        k.paint(cap, lambda co, n: mix(rgb(0x30a0ff if i == 1 else 0x40ffb0), rgb(0xd0fff8), max(n.z, 0)))
    return k.done(sc, sharp=0)


def m_cactus(sc, i):
    k = Kit('B_Cactus_%d' % i)
    rnd = random.Random(720 + i)
    green = rgb(0x4a8a3a)
    paint = lambda co, n: green * (0.6 + 0.4 * max(n.z, 0) + 0.25 * (0.5 + 0.5 * math.cos(math.atan2(co.y, co.x) * 10)))
    if i == 1:  # saguaro with arms
        trunk = tube(k, [(0, 0, -0.1), (0, 0, 1.0), (0, 0, 2.0), (0, 0, 2.6), (0, 0, 2.85)], [0.26, 0.26, 0.25, 0.22, 0.0], seg=16, ribs=10, rib_amp=0.07)
        k.setmat(trunk, 'env')
        allv = trunk
        for s, z, h in ((1, 1.0, 1.0), (-1, 1.4, 0.7)):
            arm = tube(k, [(0, 0, z), (s * 0.45, 0, z + 0.05), (s * 0.6, 0, z + 0.35), (s * 0.6, 0, z + h), (s * 0.6, 0, z + h + 0.2)], [0.16, 0.16, 0.16, 0.15, 0.0], seg=12, ribs=8, rib_amp=0.07)
            k.setmat(arm, 'env')
            allv += arm
        k.paint(allv, paint)
        for z in (2.78,):
            fl = ico(k, 1, 0.09)
            xform(k, fl, loc=(0, 0, z), scale=(1, 1, 0.6))
            k.setmat(fl, 'env')
            k.color(fl, rgb(0xff7ab0))
    elif i == 2:  # barrel cactus with a flower crown
        b = lathe(k, [(0, -0.05), (0.38, 0), (0.48, 0.25), (0.45, 0.55), (0.3, 0.75), (0, 0.8)], seg=24, radial=lambda a, r, z: 1 + 0.08 * math.cos(a * 12))
        k.setmat(b, 'env')
        k.paint(b, paint)
        for j in range(6):
            a = j / 6 * TAU
            fl = ico(k, 1, 0.06)
            xform(k, fl, loc=(math.cos(a) * 0.15, math.sin(a) * 0.15, 0.8), scale=(1, 1, 0.6))
            k.setmat(fl, 'env')
            k.color(fl, rgb(0xffd040))
    else:  # prickly pear: flat oval pads
        def pad(c, ang, s):
            v = ico(k, 2, 1)
            xform(k, v, loc=c, rot=(0, ang, rnd.random() * TAU), scale=(0.32 * s, 0.09 * s, 0.4 * s))
            k.setmat(v, 'env')
            k.paint(v, lambda co, n: green * (0.7 + 0.35 * abs(n.y) + 0.1 * noise.noise(co * 8)))
            return v
        pad((0, 0, 0.35), 0, 1)
        pad((0.25, 0, 0.85), 0.5, 0.8)
        pad((-0.22, 0.05, 0.8), -0.4, 0.75)
        pad((0.1, 0, 1.25), 0.2, 0.6)
        for c in ((0.3, 0, 1.17), (-0.3, 0.05, 1.1)):
            fl = ico(k, 1, 0.06)
            xform(k, fl, loc=c)
            k.setmat(fl, 'env')
            k.color(fl, rgb(0xff4a6a))
    return k.done(sc, sharp=0)


def branch(k, p, d, L, r, depth, rnd, allv):
    pts = curve(p, d, L, rnd.uniform(-0.15, 0.15), 3)
    allv += tube(k, pts, [r, r * 0.85, r * 0.7, r * 0.55 if depth else 0.0], seg=5, cap=False)
    if depth:
        for _ in range(2):
            a = rnd.random() * TAU
            nd = (Vector(d).normalized() + Vector((math.cos(a), math.sin(a), rnd.uniform(0, 0.6))) * 0.8).normalized()
            branch(k, pts[-1], nd, L * 0.65, r * 0.55, depth - 1, rnd, allv)


def m_deadshrub(sc, i):
    k = Kit('B_DeadShrub_%d' % i)
    rnd = random.Random(760 + i)
    allv = []
    for j in range(4):
        a = j / 4 * TAU + rnd.random()
        branch(k, Vector((0, 0, -0.05)), Vector((math.cos(a) * 0.5, math.sin(a) * 0.5, 1)), 0.5, 0.05, 2, rnd, allv)
    k.setmat(allv, 'env')
    k.paint(allv, lambda co, n: rgb(0x6a5040) * (0.7 + 0.3 * sstep(0, 1, co.z)))
    return k.done(sc, sharp=0)


def m_bones(sc, i):
    """Bleached ribcage half buried in the sand, with a skull."""
    k = Kit('B_Bones_%d' % i)
    bone = rgb(0xe8dcc0)
    allv = tube(k, [(-1.2, 0, 0.05), (-0.4, 0, 0.12), (0.4, 0, 0.12), (1.0, 0, 0.0)], [0.07, 0.08, 0.07, 0.05], seg=8)
    for j in range(7):
        x = -0.9 + j * 0.28
        L = 0.9 - abs(j - 3) * 0.1
        for s in (-1, 1):
            pts = [(x, 0, 0.12), (x, s * 0.35 * L, 0.55 * L), (x + 0.05, s * 0.6 * L, 0.35 * L), (x + 0.1, s * 0.7 * L, -0.05)]
            allv += tube(k, pts, [0.035, 0.032, 0.028, 0.022], seg=6)
    sk = ico(k, 2, 0.32)
    xform(k, sk, loc=(1.3, 0, 0.18), scale=(1.3, 1, 0.9))
    allv += sk
    for s in (-1, 1):
        allv += tube(k, [(1.25, s * 0.25, 0.3), (1.15, s * 0.6, 0.5), (0.95, s * 0.75, 0.75), (0.8, s * 0.7, 0.95)], [0.07, 0.05, 0.03, 0.0], seg=8)
    k.setmat(allv, 'env')
    off = Vector((1.3, 0, 0.18))
    k.paint(allv, lambda co, n: bone * (0.12 if ((co - off - Vector((0.36, 0.13, 0.04))).length < 0.09 or (co - off - Vector((0.36, -0.13, 0.04))).length < 0.09) else 0.8 + 0.25 * max(n.z, 0)))
    return k.done(sc, sharp=0)


def m_tendril(sc, i):
    """Void tendril plant: curling tentacles with glowing bulbs."""
    k = Kit('B_Tendril_%d' % i)
    rnd = random.Random(800 + i)
    for j in range(5):
        a = rnd.random() * TAU
        H = rnd.uniform(0.8, 1.6)
        pts = []
        for s in range(9):
            t = s / 8
            ang = a + t * 2.5
            rr = 0.1 + 0.25 * t * t
            pts.append(Vector((math.cos(ang) * rr, math.sin(ang) * rr, H * math.sin(t * 1.4) / math.sin(1.4))))
        v = tube(k, pts, [0.06 * (1 - t * 0.85) for t in [s / 8 for s in range(9)]], seg=7)
        k.setmat(v, 'foliage')
        k.paint(v, lambda co, n: mix(rgb(0x1a0a2a), rgb(0x6a2a9a), co.z / 1.6))
        b = ico(k, 2, 0.07)
        xform(k, b, loc=pts[-1])
        k.setmat(b, 'glow')
        k.color(b, rgb(0xe080ff))
    return k.done(sc, sharp=0)


def m_starlily(sc, i):
    """Celestial star lily: pale petals around a glowing heart."""
    k = Kit('B_StarLily_%d' % i)
    rnd = random.Random(830 + i)
    for j in range(4):
        a, d = rnd.random() * TAU, (0 if j == 0 else rnd.uniform(0.25, 0.45))
        p = Vector((math.cos(a) * d, math.sin(a) * d, -0.02))
        h = rnd.uniform(0.35, 0.6)
        stem = curve(p, Vector((0, 0, 1)), h, 0.05, 4)
        sv = tube(k, stem, [0.015, 0.013, 0.012, 0.011, 0.01], seg=5, cap=False)
        k.setmat(sv, 'leaf')
        k.color(sv, rgb(0x6a9a7a))
        top = stem[-1]
        for s in range(6):
            aa = s / 6 * TAU
            dd = Vector((math.cos(aa), math.sin(aa), 0.9))
            pts = curve(top, dd, 0.16, 0.4, 3)
            c = rgb(0xfff8f0)
            pv = leaf(k, pts, [0.02, 0.07, 0.05, 0], Vector((-math.sin(aa), math.cos(aa), 0)), [rgb(0xffd890), c, c, c], fold=0.3)
            k.setmat(pv, 'leaf')
        g = ico(k, 1, 0.035)
        xform(k, g, loc=top + Vector((0, 0, 0.03)))
        k.setmat(g, 'glow')
        k.color(g, rgb(0xffe08a))
    return k.done(sc, sharp=0)


def m_moss(sc, i):
    """Moss / clover patch: a low irregular cushion hugging the ground."""
    k = Kit('B_Moss_%d' % i)
    rnd = random.Random(860 + i)
    prof = [(0, 0.07), (0.3, 0.07), (0.6, 0.06), (0.85, 0.04), (1.0, 0.0), (1.02, -0.05)]
    v = lathe(k, prof, seg=28, radial=lambda a, r, z: 1 + 0.25 * noise.noise(Vector((math.cos(a) * 2 + i * 3, math.sin(a) * 2, 0))))
    for vv in v:
        vv.co.z += 0.03 * noise.noise(vv.co * 6 + Vector((i, 0, 0))) if vv.co.z > 0 else 0
    k.setmat(v, 'foliage')
    k.paint(v, lambda co, n: mix(grey(0.45), grey(1.0), 0.5 + 0.5 * noise.noise(co * 5 + Vector((i * 2.0, 0, 0)))))
    for j in range(10):
        a, d = rnd.random() * TAU, rnd.uniform(0, 0.8)
        p = Vector((math.cos(a) * d, math.sin(a) * d, 0.05))
        for s in range(3):
            aa = s / 3 * TAU + rnd.random()
            dd = Vector((math.cos(aa), math.sin(aa), 0.5))
            pts = curve(p, dd, 0.08, 0.2, 2)
            lv = leaf(k, pts, [0.02, 0.06, 0], Vector((-math.sin(aa), math.cos(aa), 0)), [grey(0.7), grey(1.0), grey(1.0)], fold=0.2)
            k.setmat(lv, 'leaf')
    return k.done(sc, sharp=0)


def build_env():
    sc = reset()
    for i in (1, 2, 3, 4):
        m_boulder(sc, i)
    for i in (1, 2):
        m_mossrock(sc, i); m_snowrock(sc, i); m_cluster(sc, i); m_slab(sc, i); m_pebbles(sc, i); m_cliff(sc, i)
        m_sandstone(sc, i); m_lavarock(sc, i); m_crystal(sc, i); m_voidcrystal(sc, i); m_icecrystal(sc, i); m_obsidian(sc, i)
        m_floatrock(sc, i); m_giantshroom(sc, i); m_glowshroom(sc, i); m_bush(sc, i); m_moss(sc, i); m_mushrooms(sc, i)
    m_basalt(sc, 1)
    for i in (1, 2, 3):
        m_grass(sc, i); m_flowers(sc, i); m_cactus(sc, i)
    m_fern(sc, 1); m_reeds(sc, 1); m_deadshrub(sc, 1); m_deadshrub(sc, 2); m_bones(sc, 1); m_tendril(sc, 1); m_tendril(sc, 2)
    m_starlily(sc, 1)
    return export(sc, 'env.glb')


# ================================================================== SKY
def disc(k, radii, cols, seg=48, mat='skyadd'):
    """Concentric disc in the XZ plane facing -Y. radii[0] may be 0 (centre)."""
    rings = []
    for r, c in zip(radii, cols):
        if r < 1e-6:
            v = k.bm.verts.new((0, 0, 0))
            rings.append([v])
        else:
            rings.append([k.bm.verts.new((math.cos(i / seg * TAU) * r, 0, math.sin(i / seg * TAU) * r)) for i in range(seg)])
        for v in rings[-1]:
            v[k.col] = (c[0], c[1], c[2], 1)
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(seg):
            if len(r0) == 1:
                k.bm.faces.new((r0[0], r1[i], r1[(i + 1) % seg]))
            else:
                k.bm.faces.new((r0[i], r1[i], r1[(i + 1) % seg], r0[(i + 1) % seg]))
    vs = [v for r in rings for v in r]
    k.setmat(vs, mat)
    return vs


def build_sky():
    sc = reset()
    # --- sun: bright core, soft halo, long thin rays
    k = Kit('Sun_Core')
    disc(k, [0, 0.6, 0.92, 1.0], [Vector((1.0, 1.0, 0.95)), Vector((1.0, 0.95, 0.8)), Vector((1.0, 0.85, 0.6)), Vector((0.9, 0.6, 0.3))], mat='sky')
    k.done(sc, sharp=0)
    k = Kit('Sun_Halo')
    disc(k, [1.0, 1.4, 2.2, 3.4, 5.0], [Vector((0.9, 0.7, 0.4)), Vector((0.5, 0.38, 0.2)), Vector((0.2, 0.14, 0.07)), Vector((0.06, 0.04, 0.02)), grey(0)])
    k.done(sc, sharp=0)
    k = Kit('Sun_Rays')
    for j in range(18):
        a = j / 18 * TAU
        L = 3.4 if j % 2 == 0 else 2.2
        w = 0.07 if j % 2 == 0 else 0.05
        d, s = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
        v0, v1, v2 = k.bm.verts.new(d * 0.9 - s * w), k.bm.verts.new(d * 0.9 + s * w), k.bm.verts.new(d * L)
        for v, c in ((v0, Vector((0.6, 0.45, 0.25))), (v1, Vector((0.6, 0.45, 0.25))), (v2, grey(0))):
            v[k.col] = (c[0], c[1], c[2], 1)
        k.bm.faces.new((v0, v2, v1))
    k.setmat(list(k.bm.verts), 'skyadd')
    k.done(sc, sharp=0)

    # --- moon: cratered sphere, maria, limb darkening towards the viewer (-Y)
    k = Kit('Moon')
    vs = ico(k, 4)
    rnd = random.Random(7)
    craters = [(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 0.2), rnd.uniform(-1, 1))).normalized(), rnd.uniform(0.08, 0.28)) for _ in range(22)]
    for v in vs:
        p = v.co.normalized()
        h = 0.0
        for c, r in craters:
            d = (p - c).length / r
            if d < 1.3:
                h += (-0.06 * (1 - d * d) if d < 1 else 0.025 * (1 - (d - 1) / 0.3)) * r / 0.2
        v.co = p * (1 + h * 0.5)
    k.setmat(vs, 'sky')

    def moon_col(co, n):
        p = co.normalized()
        maria = sstep(0.1, 0.35, fbm(p * 1.6 + Vector((3, 1, 2))))
        cr = 0.0
        for c, r in craters:
            d = (p - c).length / r
            if d < 1:
                cr = max(cr, 1 - d)
        base = mix(Vector((0.95, 0.94, 0.9)), Vector((0.55, 0.56, 0.62)), maria * 0.8) * (1 - 0.25 * cr)
        return base * (0.55 + 0.6 * max(-n.y, 0))
    k.paint(vs, moon_col)
    k.done(sc, sharp=0)
    k = Kit('Moon_Halo')
    disc(k, [0.98, 1.3, 2.0, 3.2], [Vector((0.35, 0.38, 0.45)), Vector((0.16, 0.18, 0.24)), Vector((0.04, 0.05, 0.07)), grey(0)])
    k.done(sc, sharp=0)

    # --- star field: four-pointed stars on the upper unit sphere, facing the centre
    k = Kit('Stars')
    rnd = random.Random(11)
    tints = [Vector((1, 1, 1)), Vector((0.75, 0.85, 1.0)), Vector((1.0, 0.9, 0.7)), Vector((1.0, 0.75, 0.75))]
    for j in range(1500):
        z = rnd.uniform(-0.12, 1.0)
        z = math.copysign(abs(z) ** 0.8, z)
        a = rnd.random() * TAU
        rr = math.sqrt(max(0, 1 - z * z))
        p = Vector((math.cos(a) * rr, math.sin(a) * rr, z))
        big = rnd.random() < 0.06
        s = rnd.uniform(0.0035, 0.007) * (2.2 if big else 1)
        u = p.cross(Vector((0, 0, 1)) if abs(p.z) < 0.99 else Vector((1, 0, 0))).normalized()
        w = p.cross(u).normalized()
        bright = rnd.uniform(0.35, 1.0) * (1.6 if big else 1)
        c = tints[rnd.randrange(4) if rnd.random() < 0.35 else 0] * bright
        ctr = k.bm.verts.new(p)
        ctr[k.col] = (c[0], c[1], c[2], 1)
        tips = []
        for t in range(8):
            ang = t / 8 * TAU
            L = s * (1.0 if t % 2 == 0 else 0.32)
            v = k.bm.verts.new(p + (u * math.cos(ang) + w * math.sin(ang)) * L)
            cc = c * (0.15 if t % 2 == 0 else 0.5)
            v[k.col] = (cc[0], cc[1], cc[2], 1)
            tips.append(v)
        for t in range(8):
            k.bm.faces.new((ctr, tips[t], tips[(t + 1) % 8]))
    k.setmat(list(k.bm.verts), 'skyadd')
    k.done(sc, sharp=0)

    # --- clouds: puffy blob clusters with a flat underside, white tops and blue-grey bellies
    for i in range(1, 5):
        k = Kit('Cloud_%d' % i)
        rnd = random.Random(30 + i)
        allv = []
        n = 6 + i
        for j in range(n):
            x = (j / (n - 1) - 0.5) * (2.6 + i * 0.3)
            r = (0.55 + 0.45 * math.sin(j / (n - 1) * math.pi)) * rnd.uniform(0.75, 1.05)
            vs = ico(k, 3, r)
            displace(vs, 0.08, 2.0, 40 + j + i * 10)
            xform(k, vs, loc=(x, rnd.uniform(-0.35, 0.35), r * 0.35 + rnd.uniform(0, 0.25)))
            allv += vs
        for v in allv:
            if v.co.z < 0:
                v.co.z *= 0.15
        k.setmat(allv, 'sky')
        k.paint(allv, lambda co, n: mix(Vector((0.62, 0.68, 0.8)), Vector((1.0, 1.0, 1.0)), sstep(-0.05, 0.9, co.z) * 0.75 + 0.25 * max(n.z, 0)))
        k.done(sc, sharp=0)

    # --- ringed planet for the void / celestial skies
    k = Kit('Planet')
    vs = ico(k, 4)
    k.setmat(vs, 'sky')
    k.paint(vs, lambda co, n: mix(rgb(0x6a4ab0), rgb(0xe0a0d0), 0.5 + 0.5 * math.sin(co.z * 9 + 1.5 * fbm(co * 2))) * (0.35 + 0.75 * max(-n.y * 0.6 + n.z * 0.5, 0)))
    k.done(sc, sharp=0)
    k = Kit('Planet_Ring')
    seg = 64
    radii = [1.45, 1.7, 1.8, 2.25]
    cols = [rgb(0x9a80d0) * 0.6, rgb(0xd0b8f0) * 0.8, rgb(0x806aa0) * 0.4, rgb(0xc0a8e0) * 0.5]
    rings = []
    for r, c in zip(radii, cols):
        ring = [k.bm.verts.new((math.cos(i / seg * TAU) * r, math.sin(i / seg * TAU) * r, 0)) for i in range(seg)]
        for v in ring:
            v[k.col] = (c[0], c[1], c[2], 1)
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(seg):
            k.bm.faces.new((r0[i], r1[i], r1[(i + 1) % seg], r0[(i + 1) % seg]))
    xform(k, list(k.bm.verts), rot=(0.45, 0.25, 0))
    k.setmat(list(k.bm.verts), 'skyadd')
    k.done(sc, sharp=0)
    return export(sc, 'sky.glb')


# ================================================================== LOOT BEAM
def build_beam():
    sc = reset()
    # core column: radius 1, height 1 (scaled in the game); u = around, v = up
    k = Kit('Beam_Core')
    seg, rows = 24, 10
    rings = []
    for j in range(rows + 1):
        t = j / rows
        r = 1.0 - 0.45 * t
        rings.append([k.bm.verts.new((math.cos(i / seg * TAU) * r, math.sin(i / seg * TAU) * r, t)) for i in range(seg + 1)])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(seg):
            k.bm.faces.new((r0[i], r0[i + 1], r1[i + 1], r1[i]))
    k.color(list(k.bm.verts), grey(1))
    k.setmat(list(k.bm.verts), 'beam')
    k.done(sc, sharp=0, uvfn=lambda co: (math.atan2(co.y, co.x) / TAU % 1.0, co.z))

    # two spiral ribbons winding up around the column
    k = Kit('Beam_Spiral')
    for s in range(2):
        n = 80
        left, right = [], []
        for j in range(n + 1):
            t = j / n
            a = s * math.pi + t * TAU * 2.5
            r = 1.35 - 0.5 * t
            p = Vector((math.cos(a) * r, math.sin(a) * r, t))
            left.append(k.bm.verts.new(p - Vector((0, 0, 0.012))))
            right.append(k.bm.verts.new(p + Vector((0, 0, 0.012))))
        for j in range(n):
            k.bm.faces.new((left[j], left[j + 1], right[j + 1], right[j]))
    k.color(list(k.bm.verts), grey(1))
    k.setmat(list(k.bm.verts), 'beam')
    k.done(sc, sharp=0, uvfn=lambda co: (0.5, co.z))

    # rune circle on the ground: outer ring, inner ring, twelve rune marks between them
    k = Kit('Beam_Rune')
    seg = 64

    def annulus(r0, r1, a0=0.0, a1=TAU, n=seg):
        vs0 = [k.bm.verts.new((math.cos(a0 + (a1 - a0) * i / n) * r0, math.sin(a0 + (a1 - a0) * i / n) * r0, 0)) for i in range(n + 1)]
        vs1 = [k.bm.verts.new((math.cos(a0 + (a1 - a0) * i / n) * r1, math.sin(a0 + (a1 - a0) * i / n) * r1, 0)) for i in range(n + 1)]
        for i in range(n):
            k.bm.faces.new((vs0[i], vs0[i + 1], vs1[i + 1], vs1[i]))
    annulus(0.9, 1.0)
    annulus(0.55, 0.6)
    for j in range(12):
        a = j / 12 * TAU
        if j % 3 == 0:
            annulus(0.66, 0.84, a - 0.05, a + 0.05, 2)
        else:
            annulus(0.7, 0.8, a - 0.11, a + 0.11, 4)
            annulus(0.66, 0.7, a - 0.025, a + 0.025, 1)
    for j in range(4):
        a = j / 4 * TAU + math.pi / 4
        annulus(0.6, 0.9, a - 0.012, a + 0.012, 1)
    k.color(list(k.bm.verts), grey(1))
    k.setmat(list(k.bm.verts), 'beam')
    k.done(sc, sharp=0, uvfn=lambda co: (math.atan2(co.y, co.x) / TAU % 1.0, co.length))
    return export(sc, 'lootbeam.glb')


def export(sc, fname):
    path = os.path.join(OUT, fname)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=False, export_yup=True, export_materials='EXPORT',
                              export_vertex_color='ACTIVE', export_animations=False)
    print('EXPORTED', fname, len(sc.objects), 'objects', os.path.getsize(path) // 1024, 'KB', sorted(o.name for o in sc.objects))
    return path


build_env()
build_sky()
build_beam()

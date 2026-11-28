# Risk of Bonk — animated world props built in Blender (bpy): stage portal (arch + dais + orbiting
# rune stones), charge pillar, healing / combat / mountain shrines, Moai, magnet statue, jump pad.
#
#   blender --background --python tools/blender/props.py -- assets/models/game/props [name ...]
#
# Each prop is exported to its own GLB with ONE looping animation (4 s, 30 fps) that moves its
# animated parts (object animation, no skinning). Node names the game looks for:
#   CoreAnchor (portal vortex centre), Rune.N (portal rune stones), Crystal (pillar crystal),
#   Emblem (shrine / Moai / magnet floating emblem). Stone parts are plain grey/brown so the game
#   lays its rock texture over them; glowing parts are emissive.
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix, Quaternion, Euler

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else '/tmp/props'
ONLY = set(argv[1:])
os.makedirs(OUT, exist_ok=True)
FPS, LEN = 30, 120  # 4 second loop

def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

class Prop:
    def __init__(self, name):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.scene = bpy.context.scene
        self.scene.render.fps = FPS
        self.scene.frame_start, self.scene.frame_end = 1, LEN + 1
        self.name = name
        self.mats = {}
        self.root = bpy.data.objects.new(name, None)
        self.scene.collection.objects.link(self.root)

    def mat(self, key, hexcol, rough=0.85, metal=0.0, emit=0.0):
        if key in self.mats:
            return self.mats[key]
        m = bpy.data.materials.new(key)
        m.use_nodes = True
        b = m.node_tree.nodes['Principled BSDF']
        r, g, bl = ((hexcol >> 16) & 255) / 255, ((hexcol >> 8) & 255) / 255, (hexcol & 255) / 255
        b.inputs['Base Color'].default_value = (lin(r), lin(g), lin(bl), 1)
        b.inputs['Roughness'].default_value = rough
        b.inputs['Metallic'].default_value = metal
        if emit:
            b.inputs['Emission Color'].default_value = (lin(r), lin(g), lin(bl), 1)
            b.inputs['Emission Strength'].default_value = emit
        self.mats[key] = m
        return m

    # a mesh object made of primitives
    def obj(self, name, parent=None, loc=(0, 0, 0)):
        o = _Mesh(self, name)
        o.parent = parent or self.root
        o.loc = Vector(loc)
        return o

    def empty(self, name, parent=None, loc=(0, 0, 0)):
        e = bpy.data.objects.new(name, None)
        self.scene.collection.objects.link(e)
        e.parent = parent or self.root
        e.location = loc
        return e

    # ---------------- animation helpers (looping over LEN frames)
    def keys(self, ob, path, fn, step=4, linear=False):
        """fn(t in 0..1) -> value; keyframes every `step` frames, first == last."""
        for f in range(0, LEN + 1, step):
            v = fn(f / LEN)
            setattr(ob, path, v)
            ob.keyframe_insert(path, frame=f + 1)
        if ob.animation_data and ob.animation_data.action:
            for fc in ob.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR' if linear else 'BEZIER'

    def spin(self, ob, axis='Z', turns=1.0, base=(0, 0, 0)):
        idx = 'XYZ'.index(axis)
        def f(t):
            e = list(base)
            e[idx] += t * turns * math.pi * 2
            return Euler(e)
        ob.rotation_mode = 'XYZ'
        self.keys(ob, 'rotation_euler', f, step=2, linear=True)

    def bob(self, ob, amp=0.1, cycles=1, phase=0.0, axis=2):
        base = Vector(ob.location)
        def f(t):
            v = base.copy()
            v[axis] += math.sin((t * cycles + phase) * math.pi * 2) * amp
            return v
        self.keys(ob, 'location', f)

    def pulse(self, ob, amp=0.08, cycles=2, phase=0.0):
        base = Vector(ob.scale)
        self.keys(ob, 'scale', lambda t: base * (1 + math.sin((t * cycles + phase) * math.pi * 2) * amp))

    def export(self):
        for o in self.scene.objects:
            if o.type == 'MESH':
                o.data.shade_smooth()
                o.data.set_sharp_from_angle(angle=math.radians(40))
        bpy.ops.object.select_all(action='SELECT')
        path = os.path.join(OUT, self.name + '.glb')
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=False, export_yup=True, export_materials='EXPORT',
                                  export_animations=True, export_animation_mode='SCENE', export_force_sampling=True, export_frame_range=True)
        return path


class _Mesh:
    def __init__(self, prop, name):
        self.prop, self.name = prop, name
        self.bm = bmesh.new()
        self.mats = []
        self.parent = None
        self.loc = Vector()

    def _m(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def _set(self, verts, m):
        i = self._m(m)
        for f in {f for v in verts for f in v.link_faces}:
            f.material_index = i

    def box(self, c, s, m, rot=None, bevel=0.0):
        r = bmesh.ops.create_cube(self.bm, size=1.0)
        M = Matrix.Diagonal((s[0], s[1], s[2], 1))
        if rot is not None:
            M = (rot if isinstance(rot, Quaternion) else Euler(rot).to_quaternion()).to_matrix().to_4x4() @ M
        bmesh.ops.transform(self.bm, matrix=Matrix.Translation(Vector(c)) @ M, verts=r['verts'])
        vs = r['verts']
        if not bevel and min(s) > 0.08:
            bevel = min(min(s) * 0.1, 0.08)  # polish: chiselled, slightly rounded stone edges
        if bevel:
            res = bmesh.ops.bevel(self.bm, geom=list({e for v in vs for e in v.link_edges}), offset=bevel, segments=2, profile=0.6, affect='EDGES', clamp_overlap=True)
            vs = [v for v in vs if v.is_valid] + list(res['verts'])
        self._set(vs, m)

    def cyl(self, a, b, r1, m, r2=None, seg=12):
        seg = seg if seg < 9 else int(round(seg * 1.5))  # octagons and other facets stay on purpose
        a, b = Vector(a), Vector(b)
        d = b - a
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r1 if r2 is None else r2, depth=max(d.length, 1e-4))
        q = d.normalized().to_track_quat('Z', 'Y')
        bmesh.ops.transform(self.bm, matrix=Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4(), verts=res['verts'])
        self._set(res['verts'], m)

    def cone(self, a, b, r, m, seg=8):
        self.cyl(a, b, r, m, 0.0, seg)

    def sphere(self, c, r, m, s=(1, 1, 1), seg=12, rings=8):
        seg, rings = int(round(seg * 1.6)), int(round(rings * 1.5))
        res = bmesh.ops.create_uvsphere(self.bm, u_segments=seg, v_segments=rings, radius=r)
        bmesh.ops.transform(self.bm, matrix=Matrix.Translation(Vector(c)) @ Matrix.Diagonal((s[0], s[1], s[2], 1)), verts=res['verts'])
        self._set(res['verts'], m)

    def ico(self, c, r, m, s=(1, 1, 1), sub=1):
        res = bmesh.ops.create_icosphere(self.bm, subdivisions=sub, radius=r)
        bmesh.ops.transform(self.bm, matrix=Matrix.Translation(Vector(c)) @ Matrix.Diagonal((s[0], s[1], s[2], 1)), verts=res['verts'])
        self._set(res['verts'], m)


    def _torus_mesh(self, c, R, r, seg, axis, arc, rseg=8):
        """Welded torus (smooth shaded, no seams between segments)."""
        c = Vector(c)
        n = seg + (0 if arc >= 1.0 else 1)
        rings = []
        for i in range(n):
            a = i / seg * math.pi * 2 * arc
            if axis == 'Z':
                ctr, rad, up = Vector((math.cos(a) * R, math.sin(a) * R, 0)), Vector((math.cos(a), math.sin(a), 0)), Vector((0, 0, 1))
            else:
                ctr, rad, up = Vector((math.cos(a) * R, 0, math.sin(a) * R)), Vector((math.cos(a), 0, math.sin(a))), Vector((0, -1, 0))
            rings.append([self.bm.verts.new(c + ctr + (rad * math.cos(b) + up * math.sin(b)) * r) for b in [k / rseg * math.pi * 2 for k in range(rseg)]])
        vs = [v for ring in rings for v in ring]
        for i in range(n if arc >= 1.0 else n - 1):
            r0, r1 = rings[i], rings[(i + 1) % n]
            for k in range(rseg):
                self.bm.faces.new((r0[k], r1[k], r1[(k + 1) % rseg], r0[(k + 1) % rseg]))
        return vs

    def torus(self, c, R, r, m, seg=24, axis='Z', arc=1.0):
        self._set(self._torus_mesh(c, R, r, max(seg, 32), axis, arc), m)

    def done(self):
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me)
        self.prop.scene.collection.objects.link(ob)
        ob.parent = self.parent if not isinstance(self.parent, _Mesh) else self.parent.ob
        ob.location = self.loc
        self.ob = ob
        return ob


# =========================================================================== props
def portal():
    P = Prop('portal')
    stone, stone2, stone3 = P.mat('stone', 0x5e5c6e), P.mat('stone_light', 0x6e6c80), P.mat('stone_dark', 0x45435a)
    rune = P.mat('rune', 0xff3355, 0.3, 0, 2.0)
    gold = P.mat('trim_gold', 0xc8a050, 0.4, 0.3)
    base = P.obj('Base')
    # stepped octagonal dais
    for z, r, m in ((0.2, 4.1, stone3), (0.55, 3.3, stone), (0.8, 2.6, stone2)):
        base.cyl((0, 0, z - 0.2 if z > 0.3 else 0), (0, 0, z + 0.15 if z > 0.3 else z + 0.2), r, m, seg=8)
    # arch of 16 cut blocks with a keystone
    R, CY = 2.75, 3.55
    for i in range(16):
        a = i / 16 * math.pi * 2 + math.pi / 2
        key = i == 0
        base.box((math.cos(a) * R, 0, CY + math.sin(a) * R), (1.35 if key else 1.12, 1.15 if key else 0.95, 1.15 if key else 0.78),
                 stone2 if i % 2 else stone, rot=Euler((0, -(a - math.pi / 2), 0)), bevel=0.06)
    # carved rune grooves on every other block (glowing slits)
    for i in range(1, 16, 2):
        a = i / 16 * math.pi * 2 + math.pi / 2
        base.box((math.cos(a) * R, -0.49, CY + math.sin(a) * R), (0.35, 0.02, 0.12), rune, rot=Euler((0, -(a - math.pi / 2), 0)))
    # buttresses with capitals and a gold band
    for sx in (-1, 1):
        base.box((sx * 3.05, 0, 2.0), (0.95, 1.15, 3.4), stone3, bevel=0.06)
        base.box((sx * 3.05, 0, 3.85), (1.25, 1.35, 0.35), stone, bevel=0.05)
        base.box((sx * 3.05, 0, 0.9), (1.25, 1.35, 0.4), stone, bevel=0.05)
        base.box((sx * 3.05, 0, 2.6), (1.0, 1.2, 0.1), gold)
    base.done()
    # keystone gem: pulses
    gem = P.obj('Gem', loc=(0, -0.62, CY + R))
    gem.ico((0, 0, 0), 0.22, rune, s=(1, 0.6, 1.3))
    gem.done()
    P.pulse(gem.ob, 0.18, cycles=2)
    # where the game puts the swirling vortex core
    P.empty('CoreAnchor', loc=(0, 0, CY))
    # six rune stones float around the arch on a slowly turning ring, each bobbing
    ring = P.empty('RuneRing', loc=(0, 0, 0))
    for i in range(6):
        a = i / 6 * math.pi * 2
        st = P.obj(f'Rune.{i}', parent=ring, loc=(math.cos(a) * 4.0, math.sin(a) * 4.0, 1.5))
        st.box((0, 0, 0), (0.32, 0.32, 0.6), stone2, rot=Euler((0, 0, a)), bevel=0.04)
        st.box((0, 0, 0), (0.34, 0.34, 0.12), rune, rot=Euler((0, 0, a)))
        st.done()
        P.bob(st.ob, 0.22, cycles=2, phase=i / 6)
    P.spin(ring, 'Z', turns=0.25)
    return P


def pillar():
    P = Prop('pillar')
    stone, dark = P.mat('stone', 0x8c8a96), P.mat('stone_dark', 0x5c5a66)
    glow = P.mat('crystal', 0x7fd6ff, 0.2, 0, 2.0)
    base = P.obj('Base')
    base.cyl((0, 0, -1.5), (0, 0, 0.5), 1.7, dark, seg=8)
    base.cyl((0, 0, 0.45), (0, 0, 0.85), 1.3, stone, seg=8)
    base.box((0, 0, 2.6), (1.1, 1.1, 3.8), stone, rot=Euler((0, 0, math.pi / 4)), bevel=0.05)
    base.cone((0, 0, 4.45), (0, 0, 5.35), 0.75, dark, seg=4)
    # glowing runes carved into the four faces
    for i in range(4):
        a = i / 4 * math.pi * 2
        for k, z in enumerate((1.6, 2.4, 3.2)):
            base.box((math.cos(a) * 0.56, math.sin(a) * 0.56, z), (0.04, 0.22 if k != 1 else 0.12, 0.3), glow, rot=Euler((0, 0, a)))
    base.done()
    cr = P.obj('Crystal', loc=(0, 0, 6.3))
    cr.ico((0, 0, 0), 0.55, glow, s=(1, 1, 1.6), sub=0)
    cr.done()
    P.spin(cr.ob, 'Z', turns=1.0)
    # (the bob is applied on a parent so it doesn't fight the spin)
    holder = P.empty('CrystalBob', loc=(0, 0, 0))
    cr.ob.parent = holder
    P.bob(holder, 0.2, cycles=1)
    # two thin orbit rings of light circling the crystal
    for k, tilt in enumerate((0.5, -0.5)):
        rg = P.obj(f'Halo.{k}', loc=(0, 0, 6.3))
        rg.torus((0, 0, 0), 0.95, 0.025, glow, seg=28)
        rg.done()
        rg.ob.rotation_mode = 'XYZ'
        P.spin(rg.ob, 'Z', turns=-1.0 if k else 1.0, base=(tilt, 0, 0))
    return P


def shrine(kind):
    P = Prop('shrine_' + kind)
    stone, dark, light = P.mat('stone', 0x6a6a72), P.mat('stone_dark', 0x4a4a52), P.mat('stone_light', 0x8a8a92)
    col = {'heal': 0x55ff88, 'combat': 0xff5544, 'boss': 0xb070ff}[kind]
    glow = P.mat('glow', col, 0.3, 0, 2.0)
    base = P.obj('Base')
    base.cyl((0, 0, -0.6), (0, 0, 0.4), 1.6, dark, seg=8)
    base.cyl((0, 0, 0.4), (0, 0, 0.7), 1.25, stone, seg=8)
    em = P.empty('EmblemBob', loc=(0, 0, 0))
    emb = P.obj('Emblem', parent=em, loc=(0, 0, 2.6))
    if kind == 'heal':
        # a stone fountain bowl with glowing water and a floating heart gem
        base.cyl((0, 0, 0.7), (0, 0, 1.5), 0.35, light, seg=8)
        base.cyl((0, 0, 1.5), (0, 0, 1.85), 1.05, stone, r2=1.15, seg=12)
        water = P.obj('Water', loc=(0, 0, 1.82))
        water.cyl((0, 0, 0), (0, 0, 0.04), 0.95, P.mat('water', 0x55ffaa, 0.1, 0, 1.2), seg=16)
        water.done()
        P.pulse(water.ob, 0.04, cycles=2)
        for i in range(4):
            a = i / 4 * math.pi * 2 + math.pi / 4
            base.box((math.cos(a) * 1.0, math.sin(a) * 1.0, 2.0), (0.22, 0.22, 0.5), light, rot=Euler((0, 0, a)), bevel=0.03)
        for x in (-0.13, 0.13):
            emb.sphere((x, 0, 0.08), 0.2, glow)
        emb.cone((0, 0, 0.0), (0, 0, -0.38), 0.3, glow, seg=10)
    elif kind == 'combat':
        # a weapon rack pedestal; two crossed swords float and slowly turn
        base.box((0, 0, 1.3), (0.9, 0.9, 1.2), stone, bevel=0.05)
        base.box((0, 0, 1.95), (1.2, 1.2, 0.15), light, bevel=0.03)
        steel = P.mat('steel', 0xd0d4dc, 0.35, 0.3)
        for s in (-1, 1):
            r = Euler((0, s * 0.6, 0))
            q = r.to_quaternion()
            emb.box(q @ Vector((0, 0, 0.35)), (0.09, 0.03, 0.9), steel, rot=r)
            emb.box(q @ Vector((0, 0, -0.18)), (0.32, 0.05, 0.06), P.mat('gold', 0xd8b048, 0.4, 0.3), rot=r)
            emb.box(q @ Vector((0, 0, -0.35)), (0.05, 0.05, 0.25), P.mat('grip', 0x5a3a22), rot=r)
        emb.sphere((0, 0, 0.05), 0.12, glow)
    else:
        # mountain shrine: a dark altar with a horned skull hovering over it
        base.box((0, 0, 1.2), (1.3, 1.0, 1.0), dark, bevel=0.06)
        for s in (-1, 1):
            base.cone((s * 0.75, 0, 0.7), (s * 0.95, 0, 2.6), 0.28, stone, seg=5)
        bone = P.mat('bone', 0xe6dcc0, 0.7)
        emb.sphere((0, 0, 0), 0.32, bone, s=(1, 0.95, 1.05))
        emb.box((0, -0.15, -0.22), (0.34, 0.24, 0.16), bone)
        for x in (-0.12, 0.12):
            emb.sphere((x, -0.27, 0.03), 0.07, glow)
        for s in (-1, 1):
            emb.cone((s * 0.28, 0, 0.12), (s * 0.62, 0.05, 0.5), 0.09, P.mat('horn', 0x2a2228), seg=6)
        # three stones orbit the skull
        orb = P.empty('Orbit', loc=(0, 0, 2.6))
        for i in range(3):
            a = i / 3 * math.pi * 2
            rk = P.obj(f'Stone.{i}', parent=orb, loc=(math.cos(a) * 0.85, math.sin(a) * 0.85, 0))
            rk.ico((0, 0, 0), 0.16, stone, sub=0)
            rk.done()
        P.spin(orb, 'Z', turns=1.0)
    base.done()
    emb.done()
    if kind == 'combat':
        emb.ob.scale = (2.2, 2.2, 2.2)
        emb.ob.location.z = 3.0
    P.spin(emb.ob, 'Z', turns=1.0 if kind != 'heal' else 0.5)
    P.bob(em, 0.15, cycles=1)
    return P


def moai():
    P = Prop('moai')
    stone, dark = P.mat('stone', 0x8a8478), P.mat('stone_dark', 0x5a554c)
    eye = P.mat('eye_glow', 0xffd060, 0.3, 0, 1.6)
    base = P.obj('Base')
    base.box((0, 0, 0.35), (2.4, 2.0, 0.7), dark, bevel=0.06)
    # the head: long face, heavy brow, long nose, pursed lips, long ears, topknot
    base.box((0, 0, 2.2), (1.5, 1.3, 3.0), stone, bevel=0.12)
    base.box((0, -0.58, 3.05), (1.45, 0.3, 0.32), dark, bevel=0.05)  # brow
    base.box((0, -0.72, 2.45), (0.34, 0.4, 1.05), stone, bevel=0.06)  # nose
    base.box((0, -0.62, 1.55), (0.75, 0.2, 0.18), dark, bevel=0.04)  # lips
    base.box((0, -0.55, 1.15), (0.95, 0.35, 0.4), stone, bevel=0.06)  # chin
    for s in (-1, 1):
        base.box((s * 0.82, 0, 2.5), (0.2, 0.45, 1.3), stone, bevel=0.05)  # ears
        base.box((s * 0.36, -0.62, 2.82), (0.3, 0.1, 0.14), eye)  # glowing eyes
    base.cyl((0, 0, 3.7), (0, 0, 4.15), 0.55, P.mat('pukao', 0x8a4a3a), seg=10)  # topknot
    base.done()
    # the gift it offers floats in front of it
    em = P.empty('EmblemBob', loc=(0, 0, 0))
    emb = P.obj('Emblem', parent=em, loc=(0, -1.5, 2.4))
    emb.ico((0, 0, 0), 0.28, P.mat('gift', 0xff4a5a, 0.3, 0, 1.6), sub=0)
    emb.done()
    P.spin(emb.ob, 'Z', turns=1.0)
    P.bob(em, 0.15, cycles=2)
    return P


def magnet():
    P = Prop('magnet')
    stone, dark = P.mat('stone', 0x8a8478), P.mat('stone_dark', 0x5a554c)
    red = P.mat('magnet_red', 0xd8283a, 0.45, 0.2)
    tip = P.mat('magnet_tip', 0xe8eef8, 0.3, 0, 1.2)
    base = P.obj('Base')
    base.box((0, 0, 0.3), (2.4, 2.4, 0.6), dark, bevel=0.06)
    base.box((0, 0, 1.4), (1.4, 1.4, 1.6), stone, bevel=0.06)
    base.box((0, 0, 2.3), (1.8, 1.8, 0.3), dark, bevel=0.04)
    base.done()
    em = P.empty('EmblemBob', loc=(0, 0, 0))
    emb = P.obj('Emblem', parent=em, loc=(0, 0, 3.6))
    emb.torus((0, 0, 0.1), 0.6, 0.2, red, seg=16, axis='Y', arc=0.5)
    for s in (-1, 1):
        emb.box((s * 0.6, 0, -0.35), (0.42, 0.42, 0.9), red, bevel=0.03)
        emb.box((s * 0.6, 0, -0.9), (0.44, 0.44, 0.3), tip)
    emb.done()
    P.spin(emb.ob, 'Z', turns=1.0)
    P.bob(em, 0.15, cycles=2)
    # field lines: little sparks circling
    sp = P.empty('Sparks', loc=(0, 0, 3.0))
    for i in range(5):
        a = i / 5 * math.pi * 2
        s = P.obj(f'Spark.{i}', parent=sp, loc=(math.cos(a) * 1.2, math.sin(a) * 1.2, (i % 2) * 0.4))
        s.ico((0, 0, 0), 0.06, tip, sub=0)
        s.done()
    P.spin(sp, 'Z', turns=-2.0)
    return P


def jumppad():
    P = Prop('jumppad')
    base = P.obj('Base')
    base.cyl((0, 0, 0), (0, 0, 0.3), 1.3, P.mat('stone_dark', 0x4a4a55), seg=10)
    base.cyl((0, 0, 0.3), (0, 0, 0.36), 1.0, P.mat('stone', 0x5a5a66), seg=10)
    g = P.mat('pad_glow', 0x55ffdd, 0.3, 0, 2.0)
    for i in range(3):
        a = i / 3 * math.pi * 2
        base.box((math.cos(a) * 0.55, math.sin(a) * 0.55, 0.38), (0.15, 0.4, 0.03), g, rot=Euler((0, 0, a)))
    base.done()
    for k in range(3):
        rg = P.obj(f'Ring.{k}', loc=(0, 0, 0.45))
        rg.torus((0, 0, 0), 0.8, 0.04, g, seg=24)
        rg.done()
        # rings rise and fade (scale) one after another
        base_loc = Vector(rg.ob.location)
        P.keys(rg.ob, 'location', lambda t, k=k: base_loc + Vector((0, 0, ((t * 2 + k / 3) % 1) * 1.6)))
        P.keys(rg.ob, 'scale', lambda t, k=k: Vector([1.0 - ((t * 2 + k / 3) % 1) * 0.6] * 3))
    return P


BUILD = {'portal': portal, 'pillar': pillar, 'shrine_heal': lambda: shrine('heal'), 'shrine_combat': lambda: shrine('combat'),
         'shrine_boss': lambda: shrine('boss'), 'moai': moai, 'magnet': magnet, 'jumppad': jumppad}
for name, fn in BUILD.items():
    if ONLY and name not in ONLY:
        continue
    P = fn()
    path = P.export()
    print('EXPORTED', name, os.path.getsize(path) // 1024, 'KB')

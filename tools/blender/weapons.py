# Risk of Bonk — projectile and weapon models, built in Blender (bpy), one GLB library.
#
#   blender --background --python tools/blender/weapons.py -- assets/models/game/weapons.glb
#
# Every model is its own top-level object, centred near the origin, pointing FORWARD along
# Blender -Y (glTF / three.js +Z, so Object3D.lookAt() aims it), about 1 unit long; the game
# scales it. Glowing parts use emissive materials so bloom picks them up.
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix, Quaternion

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/weapons.glb'
# --lod: a low-detail copy for far-away / crowded projectiles (assets/models/game/weapons_lod.glb)
LOD = '--lod' in sys.argv
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

MATS = {}
def mat(name, hexcol, rough=0.6, metal=0.0, emit=0.0):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    r, g, bl = ((hexcol >> 16) & 255) / 255, ((hexcol >> 8) & 255) / 255, (hexcol & 255) / 255
    b.inputs['Base Color'].default_value = (lin(r), lin(g), lin(bl), 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (lin(r), lin(g), lin(bl), 1)
        b.inputs['Emission Strength'].default_value = emit
    MATS[name] = m
    return m

class Part:
    """Collects primitives for one model, then makes it a single mesh object."""
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.mats = []

    def _m(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def _set(self, verts, m):
        idx = self._m(m)
        for f in {f for v in verts for f in v.link_faces}:
            f.material_index = idx

    def box(self, c, s, m, rot=None):
        r = bmesh.ops.create_cube(self.bm, size=1.0)
        M = Matrix.Diagonal((s[0], s[1], s[2], 1))
        if rot is not None:
            M = rot.to_matrix().to_4x4() @ M
        bmesh.ops.transform(self.bm, matrix=Matrix.Translation(Vector(c)) @ M, verts=r['verts'])
        vs = r['verts']
        if min(s) > 0.02 and not LOD:
            res = bmesh.ops.bevel(self.bm, geom=list({e for v in vs for e in v.link_edges}), offset=min(s) * 0.15, segments=2, profile=0.6, affect='EDGES', clamp_overlap=True)
            vs = [v for v in vs if v.is_valid] + list(res['verts'])
        self._set(vs, m)

    def cyl(self, a, b, r1, m, r2=None, seg=10):
        seg = (max(4, seg // 2) if seg >= 7 else seg) if LOD else (seg if seg < 7 else int(round(seg * 1.6)))
        a, b = Vector(a), Vector(b)
        d = b - a
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r1 if r2 is None else r2, depth=max(d.length, 1e-4))
        q = d.normalized().to_track_quat('Z', 'Y')
        bmesh.ops.transform(self.bm, matrix=Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4(), verts=res['verts'])
        self._set(res['verts'], m)

    def cone(self, a, b, r, m, seg=8):
        self.cyl(a, b, r, m, 0.0, seg)

    def sphere(self, c, r, m, s=(1, 1, 1), seg=10, rings=7):
        seg, rings = (max(6, seg // 2), max(4, rings // 2)) if LOD else (int(round(seg * 1.7)), int(round(rings * 1.6)))
        res = bmesh.ops.create_uvsphere(self.bm, u_segments=seg, v_segments=rings, radius=r)
        bmesh.ops.transform(self.bm, matrix=Matrix.Translation(Vector(c)) @ Matrix.Diagonal((s[0], s[1], s[2], 1)), verts=res['verts'])
        self._set(res['verts'], m)

    def ico(self, c, r, m, s=(1, 1, 1)):
        res = bmesh.ops.create_icosphere(self.bm, subdivisions=1 if LOD else 2, radius=r)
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

    def ring(self, c, r, thick, m, axis='Y', seg=16):
        """A smooth torus around `axis`."""
        self._set(self._torus_mesh(c, r, thick, 12 if LOD else max(seg, 28), 'Y' if axis == 'Y' else 'Z', 1.0, 4 if LOD else 8), m)

    def done(self):
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(45))
        ob = bpy.data.objects.new(self.name, me)
        scene.collection.objects.link(ob)
        return ob

F = (0, -1, 0)  # forward
steel = mat('steel', 0xc8ccd6, 0.4, 0.3)
dark = mat('darksteel', 0x4a4e56, 0.5, 0.3)
wood = mat('wood', 0x7a5230, 0.8)
gold = mat('gold', 0xf0c048, 0.35, 0.35)
brass = mat('brass', 0xd8a84a, 0.4, 0.35)
leather = mat('leather', 0x4a3422, 0.9)
feather = mat('feather', 0xf2efe2, 0.8)
bone = mat('bone', 0xece2c8, 0.7)
rock = mat('rock', 0x6a625a, 0.95)
glass = mat('glass', 0xd8ecf0, 0.15)

# ---- energy bolt (twin blasters)
p = Part('bolt'); g = mat('bolt_glow', 0x7fd0ff, 0.2, 0, 1.8)
p.cyl((0, 0.3, 0), (0, -0.3, 0), 0.06, g, 0.07, seg=8); p.sphere((0, -0.3, 0), 0.075, mat('bolt_core', 0xe8f8ff, 0.2, 0, 2.2)); p.done()
# ---- tracer round (minigun / rifle): brass slug + long glowing streak behind it
p = Part('bullet'); g = mat('tracer', 0xffe9a0, 0.2, 0, 2.1)
p.cyl((0, -0.42, 0), (0, -0.5, 0), 0.03, brass, 0.0, seg=8); p.cyl((0, -0.3, 0), (0, -0.42, 0), 0.03, brass, seg=8)
p.cyl((0, 0.5, 0), (0, -0.3, 0), 0.004, g, 0.026, seg=6); p.done()
# ---- fireball: bright core, flame tongues streaming back
p = Part('fireball'); core = mat('fire_core', 0xfff0a0, 0.2, 0, 2.2); flame = mat('fire', 0xff6a22, 0.3, 0, 1.5); flame2 = mat('fire2', 0xffb02e, 0.3, 0, 1.8)
p.ico((0, 0, 0), 0.32, core); p.ico((0, 0.05, 0), 0.4, flame2, s=(1, 1.1, 1))
for i in range(7):
    a = i / 7 * math.pi * 2
    o = Vector((math.cos(a) * 0.22, 0, math.sin(a) * 0.22))
    p.cone(o + Vector((0, 0.1, 0)), o * 0.4 + Vector((0, 0.95 + 0.15 * (i % 3), 0)), 0.16, flame if i % 2 else flame2, seg=5)
p.done()
# ---- ice shard cluster
p = Part('ice_shard'); ice = mat('ice', 0xaaf0ff, 0.1, 0, 1.2); ice2 = mat('ice_deep', 0x6ac8f0, 0.15, 0, 1.2)
p.cone((0, 0.35, 0), (0, -0.55, 0), 0.13, ice, seg=6); p.cone((0, 0.2, 0), (0, 0.55, 0), 0.13, ice2, seg=6)
for a in (0.0, 2.1, 4.2):
    o = Vector((math.cos(a) * 0.08, 0, math.sin(a) * 0.08))
    p.cone(o + Vector((0, 0.1, 0)), o * 2.2 + Vector((0, -0.25, 0)), 0.05, ice2, seg=5)
p.done()
# ---- arrow
p = Part('arrow')
p.cyl((0, 0.5, 0), (0, -0.38, 0), 0.016, wood, seg=6); p.cone((0, -0.36, 0), (0, -0.52, 0), 0.04, steel, seg=4)
for a in (0, 2.09, 4.19):
    p.box((math.cos(a) * 0.03, 0.42, math.sin(a) * 0.03), (0.01, 0.14, 0.05), feather, rot=Quaternion((0, 1, 0), a))
p.done()
# ---- crossbow bolt (short, heavy)
p = Part('crossbow_bolt')
p.cyl((0, 0.3, 0), (0, -0.25, 0), 0.022, dark, seg=6); p.cone((0, -0.24, 0), (0, -0.4, 0), 0.05, steel, seg=4)
for a in (0, 1.57, 3.14, 4.71):
    p.box((math.cos(a) * 0.035, 0.24, math.sin(a) * 0.035), (0.008, 0.1, 0.04), mat('red_fletch', 0xc8402a), rot=Quaternion((0, 1, 0), a))
p.done()
# ---- grenade (pineapple + lever + glowing fuse)
p = Part('grenade'); olive = mat('grenade_olive', 0x55663a, 0.7)
p.sphere((0, 0, 0), 0.3, olive, s=(1, 1.15, 1), seg=10, rings=8)
for z in (-0.14, 0.0, 0.14):
    p.cyl((0, 0, z), (0, 0, z + 0.02), 0.31, mat('grenade_groove', 0x3a4626), seg=10)
p.cyl((0, 0, 0.3), (0, 0, 0.4), 0.09, dark, seg=8); p.box((0.08, 0, 0.32), (0.04, 0.06, 0.3), steel, rot=Quaternion((0, 1, 0), 0.3))
p.sphere((0, 0, 0.44), 0.05, mat('fuse', 0xffd060, 0.2, 0, 1.8)); p.done()
# ---- wind crescent (Swift Palm)
p = Part('wind'); wg = mat('wind', 0xd8f0ff, 0.2, 0, 1.2)
for i in range(9):
    a0 = math.pi * (0.15 + 0.7 * i / 9)
    a1 = math.pi * (0.15 + 0.7 * (i + 1) / 9)
    r = 0.5
    th = 0.07 * math.sin(math.pi * (i + 0.5) / 9) + 0.01
    p.cyl((math.cos(a0) * r, -math.sin(a0) * r * 0.6 + 0.2, 0), (math.cos(a1) * r, -math.sin(a1) * r * 0.6 + 0.2, 0), th, wg, seg=5)
p.done()
# ---- soul skull (Soul Bolt)
p = Part('skull'); sg = mat('soul', 0x7dff9a, 0.2, 0, 1.5)
p.sphere((0, 0, 0.03), 0.22, bone, s=(1, 1.05, 1)); p.box((0, -0.12, -0.13), (0.22, 0.14, 0.1), bone)
for x in (-0.08, 0.08):
    p.sphere((x, -0.18, 0.05), 0.05, sg)
for i in range(5):
    a = i / 5 * math.pi * 2
    p.cone((math.cos(a) * 0.12, 0.12, math.sin(a) * 0.12), (math.cos(a) * 0.05, 0.75, math.sin(a) * 0.05), 0.09, sg, seg=5)
p.done()
# ---- throwing knife
p = Part('knife')
p.cone((0, -0.05, 0), (0, -0.48, 0), 0.07, steel, seg=4); p.box((0, 0.0, 0), (0.16, 0.03, 0.03), gold)
p.cyl((0, 0.02, 0), (0, 0.24, 0), 0.025, leather, seg=6); p.sphere((0, 0.26, 0), 0.035, gold); p.done()
# ---- judgment hammer (Sol): big golden hammer, head down along -Z
p = Part('hammer'); hg = mat('holy', 0xfff0a0, 0.2, 0, 1.2)
p.cyl((0, 0, 0.9), (0, 0, -0.2), 0.05, wood, seg=8); p.box((0, 0, -0.35), (0.6, 0.32, 0.32), gold)
for x in (-1, 1):
    p.box((x * 0.33, 0, -0.35), (0.06, 0.36, 0.36), mat('white_trim', 0xf4efe2, 0.5))
p.sphere((0, -0.17, -0.35), 0.07, hg); p.sphere((0, 0.17, -0.35), 0.07, hg); p.sphere((0, 0, 0.92), 0.07, gold); p.done()
# ---- toxic flask (Vex / Poison Flask)
p = Part('flask'); tox = mat('toxic', 0x8bd450, 0.2, 0, 1.2)
p.sphere((0, 0, -0.05), 0.22, tox, seg=10, rings=7); p.cyl((0, 0, 0.12), (0, 0, 0.32), 0.07, glass, seg=8); p.cyl((0, 0, 0.3), (0, 0, 0.38), 0.085, leather, seg=8)
p.done()
# ---- clock gear (Time Bolt)
p = Part('gear'); tg = mat('time', 0x7ff5e6, 0.2, 0, 1.2)
p.cyl((0, 0.03, 0), (0, -0.03, 0), 0.3, brass, seg=16); p.cyl((0, 0.04, 0), (0, -0.04, 0), 0.1, tg, seg=12)
for i in range(10):
    a = i / 10 * math.pi * 2
    p.box((math.cos(a) * 0.34, 0, math.sin(a) * 0.34), (0.08, 0.05, 0.08), brass, rot=Quaternion((0, 1, 0), -a))
for i in range(3):
    a = i / 3 * math.pi * 2 + 0.3
    p.box((math.cos(a) * 0.2, -0.04, math.sin(a) * 0.2), (0.22, 0.02, 0.04), tg, rot=Quaternion((0, 1, 0), -a))
p.done()
# ---- spear / javelin
p = Part('spear')
p.cyl((0, 0.6, 0), (0, -0.45, 0), 0.022, wood, seg=6); p.cone((0, -0.45, 0), (0, -0.72, 0), 0.06, steel, seg=4)
p.cyl((0, -0.4, 0), (0, -0.47, 0), 0.035, leather, seg=6)
for x in (-1, 1):
    p.box((x * 0.04, -0.36, 0), (0.02, 0.08, 0.02), mat('tan_feather', 0xd8c8a0))
p.done()
# ---- coin
p = Part('coin')
p.cyl((0, 0.025, 0), (0, -0.025, 0), 0.25, gold, seg=16); p.cyl((0, 0.03, 0), (0, -0.03, 0), 0.17, mat('coin_glow', 0xffe27a, 0.2, 0, 1.2), seg=16)
p.box((0, -0.035, 0), (0.06, 0.01, 0.2), gold); p.done()
# ---- mini club (Bonk)
p = Part('club'); bonk = mat('bonk_glow', 0xffa040, 0.3, 0, 1.2)
p.cyl((0, 0.35, 0), (0, 0.05, 0), 0.04, wood, seg=8); p.cyl((0, 0.05, 0), (0, -0.4, 0), 0.08, wood, 0.13, seg=10)
for i in range(6):
    a = i / 6 * math.pi * 2
    base = Vector((math.cos(a) * 0.11, -0.28, math.sin(a) * 0.11))
    p.cone(base, base + Vector((math.cos(a) * 0.08, -0.02, math.sin(a) * 0.08)), 0.03, steel, seg=5)
p.ico((0, -0.32, 0), 0.2, bonk); p.done()
# ---- orbiting blade (curved sword)
p = Part('orbit_blade'); edge = mat('blade_glow', 0xbfe8ff, 0.2, 0.6, 1.2)
pts = [Vector((0.08 * math.sin(i / 6 * math.pi * 0.8), -0.1 * i, 0)) for i in range(7)]
for i, (a, b) in enumerate(zip(pts, pts[1:])):
    p.box((a + b) / 2, (0.1 - i * 0.012, 0.11, 0.025), steel if i < 5 else edge)
p.cone(pts[-1], pts[-1] + Vector((0.02, -0.14, 0)), 0.045, edge, seg=4)
p.box((0, 0.04, 0), (0.22, 0.04, 0.05), gold); p.cyl((0, 0.06, 0), (0, 0.24, 0), 0.025, leather, seg=6)
p.done()
# ---- throwing axe
p = Part('axe')
p.cyl((0, 0.35, 0), (0, -0.25, 0), 0.03, wood, seg=8)
p.box((0.12, -0.2, 0), (0.22, 0.14, 0.04), steel); p.box((0.25, -0.2, 0), (0.06, 0.3, 0.035), mat('axe_edge', 0xe8eef8, 0.3, 0.3))
p.box((-0.06, -0.2, 0), (0.1, 0.06, 0.05), dark); p.done()
# ---- earth spike (rock bursting up, along +Z)
p = Part('earth_spike'); rock2 = mat('rock_dark', 0x4a443e, 0.95)
p.cone((0, 0, -0.1), (0, 0, 1.0), 0.28, rock, seg=6)
for a in (0.5, 2.6, 4.4):
    p.cone((math.cos(a) * 0.18, math.sin(a) * 0.18, -0.1), (math.cos(a) * 0.32, math.sin(a) * 0.32, 0.5), 0.14, rock2, seg=5)
p.done()
# ---- void orb
p = Part('void_orb'); vg = mat('void_glow', 0xb070ff, 0.2, 0, 1.5)
p.ico((0, 0, 0), 0.4, mat('void', 0x14081e, 0.3)); p.ring((0, 0, 0), 0.55, 0.035, vg, axis='Z', seg=18)
p.ring((0, 0, 0), 0.48, 0.025, vg, axis='Y', seg=18); p.done()

bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=False, export_yup=True, export_materials='EXPORT', export_animations=False)
print('EXPORTED', OUT, [o.name for o in scene.objects])

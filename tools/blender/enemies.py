# Risk of Bonk — every enemy and boss, built procedurally in Blender (bpy), one shared style.
#
#   blender --background --python tools/blender/enemies.py -- assets/models/game/enemies [id ...]
#
# Nine body plans (biped, quadruped, insect, slime, orb, bat, fish, worm, ghost) with their own
# rigs and animation sets; each enemy picks a plan plus its own parts and colours. To keep 600+
# enemies cheap to draw, a model has at most two materials: "body" (white, coloured by vertex
# colours) and "glow" (one emissive colour). Parts are rigidly skinned to one bone each.
# Clips: idle, walk, run, attack, death; bosses also roar, leap, crouch, spin.
# Characters face -Y in Blender (glTF / three.js +Z).
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix, Quaternion, Euler

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else '/tmp/enemies'
ONLY = set(argv[1:])
os.makedirs(OUT, exist_ok=True)
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)

def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def lrgb(h):
    return (lin(((h >> 16) & 255) / 255), lin(((h >> 8) & 255) / 255), lin((h & 255) / 255), 1.0)


class Creature:
    def __init__(self, cid, glow=0xffffff):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.cid = cid
        self.scene = bpy.context.scene
        self.scene.render.fps = 30
        self.bones = {}
        self.bm = bmesh.new()
        self.deform = self.bm.verts.layers.deform.verify()
        self.col = self.bm.loops.layers.float_color.new('Col')
        body = bpy.data.materials.new('body')
        body.use_nodes = True
        bs = body.node_tree.nodes['Principled BSDF']
        bs.inputs['Base Color'].default_value = (1, 1, 1, 1)
        bs.inputs['Roughness'].default_value = 0.8
        g = bpy.data.materials.new('glow')
        g.use_nodes = True
        gs = g.node_tree.nodes['Principled BSDF']
        gs.inputs['Base Color'].default_value = lrgb(glow)
        gs.inputs['Emission Color'].default_value = lrgb(glow)
        gs.inputs['Emission Strength'].default_value = 2.0
        self.mats = [body, g]
        self.glowcol = glow
        self.actions = []

    # ---------------- skeleton
    def bone(self, name, head, tail, parent=None):
        self.bones[name] = (Vector(head), Vector(tail), parent)

    def build_rig(self):
        arm = bpy.data.armatures.new(self.cid + 'Rig')
        self.arm_obj = bpy.data.objects.new(self.cid, arm)
        self.scene.collection.objects.link(self.arm_obj)
        bpy.context.view_layer.objects.active = self.arm_obj
        bpy.ops.object.mode_set(mode='EDIT')
        for n, (h, t, p) in self.bones.items():
            eb = arm.edit_bones.new(n)
            eb.head, eb.tail, eb.roll = h, t, 0
        for n, (h, t, p) in self.bones.items():
            if p:
                arm.edit_bones[n].parent = arm.edit_bones[p]
        bpy.ops.object.mode_set(mode='OBJECT')
        self.arm = arm
        self.GI = {n: i for i, n in enumerate(self.bones)}

    # ---------------- parts (vertex coloured, rigid)
    def _fin(self, vs, bone, color, glow=False, bevel=0.0):
        vs = list(vs)
        if bevel > 0:
            res = bmesh.ops.bevel(self.bm, geom=list({e for v in vs for e in v.link_edges}), offset=bevel, segments=3, profile=0.55, affect='EDGES', clamp_overlap=True)
            vs = [v for v in vs if v.is_valid] + list(res['verts'])
        c = lrgb(color if not glow else self.glowcol)
        faces = set()
        for v in vs:
            v[self.deform][self.GI[bone]] = 1.0
            faces.update(v.link_faces)
        for f in faces:
            f.material_index = 1 if glow else 0
            for l in f.loops:
                l[self.col] = c

    def box(self, c, s, bone, color, rot=None, glow=False, bevel=0.0):
        r = bmesh.ops.create_cube(self.bm, size=1.0)
        M = Matrix.Diagonal((s[0], s[1], s[2], 1))
        if rot is not None:
            M = (rot if isinstance(rot, Quaternion) else Euler(rot).to_quaternion()).to_matrix().to_4x4() @ M
        bmesh.ops.transform(self.bm, matrix=Matrix.Translation(Vector(c)) @ M, verts=r['verts'])
        if not bevel and min(s) > 0.05:
            bevel = min(s) * 0.26  # polish: soft, rounded blocks instead of hard boxes
        self._fin(r['verts'], bone, color, glow, bevel)

    def cyl(self, a, b, r1, bone, color, r2=None, seg=8, glow=False):
        seg = seg if seg < 7 else int(round(seg * 1.4))  # polish: rounder (facets below 7 are on purpose)
        a, b = Vector(a), Vector(b)
        d = b - a
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r1 if r2 is None else r2, depth=max(d.length, 1e-4))
        q = d.normalized().to_track_quat('Z', 'Y')
        bmesh.ops.transform(self.bm, matrix=Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4(), verts=res['verts'])
        self._fin(res['verts'], bone, color, glow)

    def cone(self, a, b, r, bone, color, seg=6, glow=False):
        self.cyl(a, b, r, bone, color, 0.0, seg, glow)

    def sphere(self, c, r, bone, color, s=(1, 1, 1), seg=10, rings=7, glow=False):
        seg, rings = int(round(seg * 1.5)), int(round(rings * 1.4))
        if r * max(s) > 0.45:  # big round bodies: smooth silhouette
            seg, rings = max(seg, 24), max(rings, 14)
        res = bmesh.ops.create_uvsphere(self.bm, u_segments=seg, v_segments=rings, radius=r)
        bmesh.ops.transform(self.bm, matrix=Matrix.Translation(Vector(c)) @ Matrix.Diagonal((s[0], s[1], s[2], 1)), verts=res['verts'])
        self._fin(res['verts'], bone, color, glow)

    def ico(self, c, r, bone, color, s=(1, 1, 1), glow=False, sub=1):
        res = bmesh.ops.create_icosphere(self.bm, subdivisions=sub + 1, radius=r)
        bmesh.ops.transform(self.bm, matrix=Matrix.Translation(Vector(c)) @ Matrix.Diagonal((s[0], s[1], s[2], 1)), verts=res['verts'])
        self._fin(res['verts'], bone, color, glow)

    def limb(self, bone, r1, r2, color, seg=7):
        h, t, _ = self.bones[bone]
        self.cyl(h, t, r1, bone, color, r2, seg)

    def eyes(self, c, dx, r, bone, glow=True, color=0x111111):
        for s in (-1, 1):
            self.sphere(Vector(c) + Vector((s * dx, 0, 0)), r, bone, color, s=(1, 0.6, 1.2), glow=glow)

    # ---------------- mesh + export
    def finish(self):
        mesh = bpy.data.meshes.new(self.cid + 'Mesh')
        self.bm.to_mesh(mesh)
        self.bm.free()
        for m in self.mats:
            mesh.materials.append(m)
        mesh.shade_smooth()
        mesh.set_sharp_from_angle(angle=math.radians(50))
        if mesh.color_attributes:
            # make 'Col' both the active and the render colour attribute (exported as COLOR_0)
            mesh.color_attributes.active_color_index = 0
            mesh.color_attributes.render_color_index = 0
        body = bpy.data.objects.new(self.cid + 'Body', mesh)
        self.scene.collection.objects.link(body)
        for n in self.bones:
            body.vertex_groups.new(name=n)
        body.parent = self.arm_obj
        mod = body.modifiers.new('Armature', 'ARMATURE')
        mod.object = self.arm_obj
        self.mesh = mesh
        self.REST = {b.name: b.matrix_local.to_3x3() for b in self.arm.bones}

    def qrot(self, bone, axis, deg):
        ax = (self.REST[bone].inverted() @ Vector(axis)).normalized()
        return Quaternion(ax, math.radians(deg))

    def action(self, name, keys, cyclic=False):
        """keys: [(frame, {bone: [(axis, deg), ...]}, {bone: (x, y, z) local loc}, {bone: scale})]"""
        self.arm_obj.animation_data_create()
        act = bpy.data.actions.new(name)
        act.use_fake_user = True
        self.arm_obj.animation_data.action = act
        for k in keys:
            frame, rots = k[0], k[1]
            locs = k[2] if len(k) > 2 and k[2] else {}
            scls = k[3] if len(k) > 3 and k[3] else {}
            for pb in self.arm_obj.pose.bones:
                q = Quaternion()
                for axis, deg in rots.get(pb.name, []):
                    q = self.qrot(pb.name, axis, deg) @ q
                pb.rotation_mode = 'QUATERNION'
                pb.rotation_quaternion = q
                pb.keyframe_insert('rotation_quaternion', frame=frame)
                pb.location = Vector(locs.get(pb.name, (0, 0, 0)))
                pb.keyframe_insert('location', frame=frame)
                sc = scls.get(pb.name, 1.0)
                pb.scale = Vector(sc) if isinstance(sc, (tuple, list)) else Vector((sc, sc, sc))
                pb.keyframe_insert('scale', frame=frame)
        if cyclic:
            for fc in act.fcurves:
                fc.modifiers.new('CYCLES')
        self.actions.append(name)

    def loop(self, name, n, fn, step=2):
        """A looping clip of n frames: fn(phase 0..2pi) -> (rots, locs, scales)."""
        keys = []
        for f in range(0, n + 1, step):
            r = fn(f / n * math.pi * 2)
            keys.append((f + 1,) + tuple(r))
        self.action(name, keys, cyclic=True)

    def export(self):
        self.arm_obj.animation_data.action = bpy.data.actions['idle']
        bpy.ops.object.select_all(action='SELECT')
        path = os.path.join(OUT, self.cid + '.glb')
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=False, export_animations=True,
                                  export_animation_mode='ACTIONS', export_force_sampling=True, export_skins=True,
                                  export_yup=True, export_materials='EXPORT', export_vertex_color='ACTIVE',
                                  export_optimize_animation_size=True)
        return path


S = math.sin
C = math.cos

# =========================================================================== body plans
def biped(cid, p):
    """p: h (height), w (width), leg (leg fraction), head, colours, parts(fn), attack style, boss."""
    k = Creature(cid, p.get('glow', 0xffffff))
    H, W = p.get('h', 2.0), p.get('w', 1.0)
    hip = H * p.get('leg', 0.45)
    torso = H * 0.32
    hz = hip + torso
    hs = H * 0.13 * p.get('head', 1.0)
    hunch = p.get('hunch', 0.0)
    k.bone('hips', (0, 0, hip), (0, 0, hip + torso * 0.35))
    k.bone('chest', (0, 0, hip + torso * 0.35), (0, -hunch, hz), 'hips')
    k.bone('head', (0, -hunch, hz), (0, -hunch, hz + hs * 2), 'chest')
    sx = 0.24 * W * H / 2
    ua = H * 0.2 * p.get('arm', 1.0)
    for s, sd in ((-1, 'L'), (1, 'R')):
        sh = Vector((s * sx, -hunch * 0.7, hz - 0.05 * H))
        k.bone('arm.' + sd, sh, sh + Vector((s * 0.05 * H, -0.03 * H, -ua)), 'chest')
        e = sh + Vector((s * 0.05 * H, -0.03 * H, -ua))
        k.bone('fore.' + sd, e, e + Vector((0, -ua * 0.55, -ua * 0.75)), 'arm.' + sd)
        x = s * 0.1 * W * H / 2
        k.bone('thigh.' + sd, (x, 0, hip), (x, 0, hip * 0.5), 'hips')
        k.bone('shin.' + sd, (x, 0, hip * 0.5), (x, 0.02, 0.05), 'thigh.' + sd)
    for extra in p.get('bones', []):
        k.bone(*extra)
    k.build_rig()
    c1, c2, c3 = p['c1'], p['c2'], p.get('c3', p['c2'])
    L = p.get('limb', 1.0) * H
    # default body: legs, torso, arms, head (plans can replace parts via p['parts'])
    if not p.get('no_legs'):
        for sd in ('L', 'R'):
            k.limb('thigh.' + sd, 0.06 * L, 0.05 * L, c2)
            k.limb('shin.' + sd, 0.05 * L, 0.045 * L, c2)
            h = k.bones['shin.' + sd][1]
            k.box(h + Vector((0, -0.04 * H, 0.02 * H)), (0.09 * L, 0.16 * L, 0.05 * L), 'shin.' + sd, c3, bevel=0.01 * H)
    k.box((0, 0.0, hip + torso * 0.15), (0.32 * W * H / 2, 0.22 * W * H / 2, torso * 0.4), 'hips', c2, bevel=0.02 * H)
    k.box((0, -hunch * 0.5, hip + torso * 0.65), (0.5 * W * H / 2, 0.3 * W * H / 2, torso * 0.7), 'chest', c1, bevel=0.03 * H)
    for sd in ('L', 'R'):
        k.limb('arm.' + sd, 0.05 * L * p.get('armthick', 1), 0.045 * L * p.get('armthick', 1), c1)
        k.limb('fore.' + sd, 0.045 * L * p.get('armthick', 1), 0.04 * L * p.get('armthick', 1), c1)
        t = k.bones['fore.' + sd][1]
        k.sphere(t, 0.055 * L * p.get('hand', 1), 'fore.' + sd, c3)
    hc = Vector((0, -hunch, hz + hs))
    if not p.get('no_head'):
        k.sphere(hc, hs, 'head', p.get('cskin', c1), s=(1, 1, 1.05), seg=10, rings=7)
        k.eyes(hc + Vector((0, -hs * 0.9, hs * 0.1)), hs * 0.4, hs * 0.18, 'head', glow=p.get('glow_eyes', True))
    if 'parts' in p:
        p['parts'](k, dict(H=H, W=W, hip=hip, hz=hz, hs=hs, hc=hc, L=L, hunch=hunch))
    k.finish()
    biped_anims(k, p)
    return k


def biped_anims(k, p):
    boss = p.get('boss', False)
    style = p.get('attack', 'claw')
    k.loop('idle', 60, lambda ph: ({'chest': [(X, 2 * S(ph))], 'head': [(Z, 6 * S(ph * 0.5 + 1))], 'arm.L': [(X, 3 * S(ph))], 'arm.R': [(X, 3 * S(ph))]},
                                  {'hips': (0, 0.01 * S(ph) * p.get('h', 2), 0)}))
    def walk(amp, lean, bob):
        return lambda ph: ({
            'hips': [(Z, 6 * S(ph))], 'chest': [(X, lean), (Z, -5 * S(ph))],
            'thigh.L': [(X, -amp * S(ph))], 'thigh.R': [(X, amp * S(ph))],
            'shin.L': [(X, amp * 1.1 * max(0, C(ph)))], 'shin.R': [(X, amp * 1.1 * max(0, -C(ph)))],
            'arm.L': [(X, amp * 0.8 * S(ph))], 'arm.R': [(X, -amp * 0.8 * S(ph))],
        }, {'hips': (0, bob * abs(C(ph)) * p.get('h', 2), 0)})
    k.loop('walk', 30, walk(28, 6, 0.02))
    k.loop('run', 20, walk(45, 14, 0.035))
    ATT = {
        # right-hand claw / weapon swipe
        'claw': [(1, {}), (5, {'arm.R': [(X, -110), (Y, -20)], 'chest': [(Z, 20)]}), (9, {'arm.R': [(X, 30)], 'fore.R': [(X, -20)], 'chest': [(Z, -25), (X, 12)]}), (16, {})],
        # both arms overhead, smash down
        'slam': [(1, {}), (7, {'arm.L': [(X, -150)], 'arm.R': [(X, -150)], 'chest': [(X, -12)]}), (11, {'arm.L': [(X, 10)], 'arm.R': [(X, 10)], 'chest': [(X, 25)]}, {'hips': (0, -0.06 * p.get('h', 2), 0)}), (20, {})],
        # bow draw (left arm out, right pulls back)
        'shoot': [(1, {}), (6, {'arm.L': [(X, -80)], 'arm.R': [(X, -70)], 'fore.R': [(X, 50)]}), (9, {'arm.L': [(X, -80)], 'arm.R': [(X, -60)], 'fore.R': [(X, -10)]}), (16, {})],
        # cast: both hands forward
        'cast': [(1, {}), (6, {'arm.L': [(X, -80)], 'arm.R': [(X, -80)], 'chest': [(X, -8)]}), (10, {'arm.L': [(X, -95)], 'arm.R': [(X, -95)], 'chest': [(X, 10)]}), (18, {})],
        # head-butt / bite
        'bite': [(1, {}), (5, {'chest': [(X, -15)], 'head': [(X, -20)]}), (8, {'chest': [(X, 30)], 'head': [(X, 25)]}), (14, {})],
    }[style]
    k.action('attack', [(f, r, (rest[0] if rest else None)) for f, r, *rest in ATT])
    k.action('death', [(1, {}), (8, {'hips': [(X, -30)], 'chest': [(X, -25)], 'arm.L': [(X, -60)], 'arm.R': [(X, -50)]}, {'hips': (0, -0.1 * p.get('h', 2), 0)}),
                       (18, {'hips': [(X, -85)], 'chest': [(X, -10)], 'head': [(X, -20)], 'thigh.L': [(X, -60)], 'thigh.R': [(X, -40)], 'arm.L': [(X, -120)], 'arm.R': [(X, -100)]},
                        {'hips': (0, -p.get('leg', 0.45) * p.get('h', 2) * 0.7, 0)})])
    if boss:
        k.action('roar', [(1, {}), (8, {'chest': [(X, -20)], 'head': [(X, -25)], 'arm.L': [(X, -40), (Y, 50)], 'arm.R': [(X, -40), (Y, -50)]}),
                          (22, {'chest': [(X, -24)], 'head': [(X, -30)], 'arm.L': [(X, -45), (Y, 60)], 'arm.R': [(X, -45), (Y, -60)]}), (32, {})])
        k.action('crouch', [(1, {'hips': [(X, 15)], 'thigh.L': [(X, -60)], 'thigh.R': [(X, -60)], 'shin.L': [(X, 90)], 'shin.R': [(X, 90)], 'chest': [(X, 25)], 'head': [(X, -15)]}, {'hips': (0, -0.18 * p['h'], 0)}),
                            (20, {'hips': [(X, 15)], 'thigh.L': [(X, -62)], 'thigh.R': [(X, -62)], 'shin.L': [(X, 92)], 'shin.R': [(X, 92)], 'chest': [(X, 28)], 'head': [(X, -18)]}, {'hips': (0, -0.19 * p['h'], 0)})], cyclic=True)
        k.action('leap', [(1, {}), (8, {'thigh.L': [(X, -60)], 'thigh.R': [(X, -60)], 'shin.L': [(X, 90)], 'shin.R': [(X, 90)], 'chest': [(X, 25)], 'arm.L': [(X, 30)], 'arm.R': [(X, 30)]}, {'hips': (0, -0.18 * p['h'], 0)}),
                          (14, {'thigh.L': [(X, 10)], 'thigh.R': [(X, 10)], 'arm.L': [(X, -160)], 'arm.R': [(X, -160)], 'chest': [(X, -15)]}, {'hips': (0, 0.1 * p['h'], 0)}),
                          (22, {'arm.L': [(X, 20)], 'arm.R': [(X, 20)], 'chest': [(X, 30)], 'thigh.L': [(X, -40)], 'thigh.R': [(X, -40)], 'shin.L': [(X, 60)], 'shin.R': [(X, 60)]}, {'hips': (0, -0.12 * p['h'], 0)}),
                          (32, {})])
        k.loop('spin', 20, lambda ph: ({'hips': [(Z, math.degrees(ph))], 'arm.L': [(Y, 70)], 'arm.R': [(Y, -70)]}, {}))


def quad(cid, p):
    k = Creature(cid, p.get('glow', 0xffffff))
    H, Lb = p.get('h', 1.4), p.get('len', 1.0)
    hip = H * 0.55
    k.bone('hips', (0, 0.35 * Lb * H, hip), (0, 0.1 * Lb * H, hip))
    k.bone('chest', (0, 0.1 * Lb * H, hip), (0, -0.35 * Lb * H, hip + 0.05 * H), 'hips')
    k.bone('head', (0, -0.35 * Lb * H, hip + 0.1 * H), (0, -0.6 * Lb * H, hip + 0.18 * H), 'chest')
    k.bone('tail', (0, 0.38 * Lb * H, hip + 0.05 * H), (0, 0.7 * Lb * H, hip + 0.15 * H), 'hips')
    for s, sd in ((-1, 'L'), (1, 'R')):
        for end, y, par in (('f', -0.3, 'chest'), ('b', 0.32, 'hips')):
            top = Vector((s * 0.16 * H, y * Lb * H, hip))
            k.bone(f'leg{end}.{sd}', top, top + Vector((0, 0.02 * H, -hip * 0.5)), par)
            k.bone(f'low{end}.{sd}', top + Vector((0, 0.02 * H, -hip * 0.5)), top + Vector((0, -0.02 * H, -hip + 0.03)), f'leg{end}.{sd}')
    k.build_rig()
    c1, c2, c3 = p['c1'], p['c2'], p.get('c3', p['c2'])
    k.box((0, 0.12 * Lb * H, hip + 0.02), (0.36 * H, 0.42 * Lb * H, 0.3 * H), 'hips', c1, bevel=0.04 * H)
    k.box((0, -0.18 * Lb * H, hip + 0.05 * H), (0.42 * H, 0.38 * Lb * H, 0.36 * H), 'chest', c1, bevel=0.05 * H)
    hc = Vector((0, -0.5 * Lb * H, hip + 0.16 * H))
    k.box(hc, (0.28 * H, 0.32 * H, 0.26 * H), 'head', c1, bevel=0.03 * H)
    k.box(hc + Vector((0, -0.2 * H, -0.05 * H)), (0.18 * H, 0.18 * H, 0.14 * H), 'head', c2, bevel=0.02 * H)
    k.eyes(hc + Vector((0, -0.16 * H, 0.05 * H)), 0.08 * H, 0.03 * H, 'head', glow=True)
    k.limb('tail', 0.05 * H, 0.02 * H, c2)
    for sd in ('L', 'R'):
        for end in ('f', 'b'):
            k.limb(f'leg{end}.{sd}', 0.07 * H, 0.06 * H, c1)
            k.limb(f'low{end}.{sd}', 0.055 * H, 0.05 * H, c2)
            t = k.bones[f'low{end}.{sd}'][1]
            k.box(t + Vector((0, -0.03 * H, 0.0)), (0.1 * H, 0.12 * H, 0.05 * H), f'low{end}.{sd}', c3)
    if 'parts' in p:
        p['parts'](k, dict(H=H, hip=hip, hc=hc, Lb=Lb))
    k.finish()
    k.loop('idle', 60, lambda ph: ({'chest': [(X, 2 * S(ph))], 'head': [(Z, 8 * S(ph * 0.5)), (X, 3 * S(ph))], 'tail': [(Z, 15 * S(ph * 2))]}, {}))
    def gait(amp, bob):
        return lambda ph: ({
            'legf.L': [(X, -amp * S(ph))], 'legb.R': [(X, -amp * S(ph))], 'legf.R': [(X, amp * S(ph))], 'legb.L': [(X, amp * S(ph))],
            'lowf.L': [(X, amp * 0.8 * max(0, C(ph)))], 'lowb.R': [(X, amp * 0.8 * max(0, C(ph)))], 'lowf.R': [(X, amp * 0.8 * max(0, -C(ph)))], 'lowb.L': [(X, amp * 0.8 * max(0, -C(ph)))],
            'head': [(X, 5 * S(ph * 2))], 'tail': [(Z, 20 * S(ph))], 'chest': [(X, 3 * S(ph * 2))],
        }, {'hips': (0, bob * H * abs(S(ph)), 0)})
    k.loop('walk', 24, gait(30, 0.02))
    k.loop('run', 16, gait(50, 0.06))
    k.action('attack', [(1, {}), (5, {'chest': [(X, -15)], 'head': [(X, -25)], 'legf.L': [(X, -30)], 'legf.R': [(X, -30)]}),
                        (9, {'chest': [(X, 15)], 'head': [(X, 30)], 'legb.L': [(X, 25)], 'legb.R': [(X, 25)]}, {'hips': (0, -0.04 * H, 0)}), (16, {})])
    k.action('death', [(1, {}), (10, {'hips': [(Y, 70)], 'chest': [(Y, 10)], 'legf.L': [(X, -50)], 'legb.L': [(X, 40)]}, {'hips': (0, -hip * 0.45, 0)}),
                       (18, {'hips': [(Y, 88)], 'legf.L': [(X, -60)], 'legb.L': [(X, 50)], 'head': [(X, 20)]}, {'hips': (0, -hip * 0.55, 0)})])
    return k


def insect(cid, p):
    k = Creature(cid, p.get('glow', 0xffffff))
    H, Lb = p.get('h', 0.9), p.get('len', 1.0)
    bz = H * 0.5
    k.bone('body', (0, 0.3 * Lb * H, bz), (0, -0.3 * Lb * H, bz))
    k.bone('head', (0, -0.3 * Lb * H, bz), (0, -0.55 * Lb * H, bz), 'body')
    for s, sd in ((-1, 'L'), (1, 'R')):
        for i, y in enumerate((-0.25, 0.0, 0.25)):
            root = Vector((s * 0.25 * H, y * Lb * H, bz))
            k.bone(f'leg{i}.{sd}', root, root + Vector((s * 0.4 * H, y * 0.3 * H, -bz + 0.02)), 'body')
        if p.get('claws'):
            root = Vector((s * 0.2 * H, -0.45 * Lb * H, bz))
            k.bone('claw.' + sd, root, root + Vector((s * 0.2 * H, -0.5 * H, 0.1 * H)), 'body')
    if p.get('tail'):
        prev, pt = 'body', Vector((0, 0.35 * Lb * H, bz + 0.05 * H))
        for i in range(4):
            nt = pt + Vector((0, 0.18 * H, 0.22 * H)) if i < 3 else pt + Vector((0, -0.05 * H, 0.2 * H))
            k.bone(f'tail{i}', pt, nt, prev)
            prev, pt = f'tail{i}', nt
    k.build_rig()
    c1, c2 = p['c1'], p['c2']
    k.sphere((0, 0.08 * Lb * H, bz), 0.42 * H, 'body', c1, s=(1, 1.35 * Lb, 0.7), seg=12, rings=8)
    k.box((0, 0.08 * Lb * H, bz + 0.12 * H), (0.04 * H, 0.9 * Lb * H, 0.05 * H), 'body', c2)  # shell seam
    hc = Vector((0, -0.45 * Lb * H, bz))
    k.sphere(hc, 0.2 * H, 'head', c2, s=(1.1, 1, 0.8))
    k.eyes(hc + Vector((0, -0.15 * H, 0.06 * H)), 0.09 * H, 0.04 * H, 'head', glow=True)
    for s in (-1, 1):
        k.cone(hc + Vector((s * 0.08 * H, -0.12 * H, -0.02 * H)), hc + Vector((s * 0.03 * H, -0.32 * H, -0.04 * H)), 0.04 * H, 'head', c2)  # mandibles
    for sd in ('L', 'R'):
        for i in range(3):
            h, t, _ = k.bones[f'leg{i}.{sd}']
            mid = h.lerp(t, 0.45) + Vector((0, 0, 0.18 * H))
            k.cyl(h, mid, 0.04 * H, f'leg{i}.{sd}', c2, 0.035 * H, seg=5)
            k.cyl(mid, t, 0.035 * H, f'leg{i}.{sd}', c2, 0.015 * H, seg=5)
        if p.get('claws'):
            h, t, _ = k.bones['claw.' + sd]
            k.cyl(h, h.lerp(t, 0.6), 0.07 * H, 'claw.' + sd, c1, seg=6)
            k.box(t + Vector((0, 0.05 * H, 0)), (0.22 * H, 0.3 * H, 0.12 * H), 'claw.' + sd, c1, bevel=0.03 * H)
            k.cone(t, t + Vector((0, -0.2 * H, 0)), 0.06 * H, 'claw.' + sd, c2, seg=5)
    if p.get('tail'):
        for i in range(4):
            h, t, _ = k.bones[f'tail{i}']
            k.sphere(h.lerp(t, 0.5), 0.12 * H * (1 - i * 0.12), f'tail{i}', c1, s=(1, 1, 1.3))
        h, t, _ = k.bones['tail3']
        k.cone(t, t + Vector((0, -0.25 * H, -0.1 * H)), 0.07 * H, 'tail3', c2, glow=True)
    if 'parts' in p:
        p['parts'](k, dict(H=H, bz=bz, hc=hc, Lb=Lb))
    k.finish()
    k.loop('idle', 60, lambda ph: ({'head': [(Z, 8 * S(ph))], 'body': [(X, 2 * S(ph))]} | ({'claw.L': [(Z, 10 * S(ph))], 'claw.R': [(Z, -10 * S(ph))]} if p.get('claws') else {}) | ({'tail0': [(X, 5 * S(ph))]} if p.get('tail') else {}), {}))
    def tripod(amp):
        def f(ph):
            r = {'body': [(Z, 3 * S(ph))]}
            for i in range(3):
                for sd, sgn in (('L', 1), ('R', -1)):
                    ph2 = ph + (math.pi if (i % 2 == 0) == (sd == 'L') else 0)
                    r[f'leg{i}.{sd}'] = [(Z, amp * S(ph2)), (Y, sgn * 12 * max(0, C(ph2)))]
            return r, {'body': (0, 0, 0.015 * H * abs(S(ph * 2)))}
        return f
    k.loop('walk', 20, tripod(22))
    k.loop('run', 12, tripod(30))
    if p.get('tail'):
        att = [(1, {}), (6, {'tail0': [(X, -30)], 'tail1': [(X, -30)], 'tail2': [(X, -25)]}), (9, {'tail0': [(X, 25)], 'tail1': [(X, 30)], 'tail2': [(X, 40)], 'claw.L': [(Z, 25)], 'claw.R': [(Z, -25)]}), (16, {})]
    else:
        att = [(1, {}), (5, {'head': [(X, -20)], 'body': [(X, -8)]}), (8, {'head': [(X, 20)], 'body': [(X, 10)]}), (14, {})]
    k.action('attack', att)
    k.action('death', [(1, {}), (10, {'body': [(Y, 120)]}, {'body': (0, 0, 0.2 * H)}), (18, {'body': [(Y, 180)]} | {f'leg{i}.{sd}': [(Y, (1 if sd == 'L' else -1) * 40)] for i in range(3) for sd in 'LR'}, {'body': (0, 0, 0.25 * H)})])
    if p.get('boss'):
        k.action('roar', [(1, {}), (8, {'body': [(X, -20)], 'head': [(X, -20)], 'claw.L': [(Z, 40), (X, -40)], 'claw.R': [(Z, -40), (X, -40)]}), (26, {'body': [(X, -22)], 'claw.L': [(Z, 45), (X, -45)], 'claw.R': [(Z, -45), (X, -45)]}), (34, {})])
        k.action('crouch', [(1, {'body': [(X, 8)]}, {'body': (0, 0, -0.1 * H)}), (20, {'body': [(X, 9)]}, {'body': (0, 0, -0.11 * H)})], cyclic=True)
        k.action('leap', [(1, {}), (8, {'body': [(X, 10)]}, {'body': (0, 0, -0.12 * H)}), (14, {'body': [(X, -20)]}, {'body': (0, 0, 0.1 * H)}), (22, {'body': [(X, 15)], 'claw.L': [(X, 30)], 'claw.R': [(X, 30)]}, {'body': (0, 0, -0.08 * H)}), (32, {})])
        k.loop('spin', 20, lambda ph: ({'body': [(Z, math.degrees(ph))]}, {}))
    return k


def slime(cid, p):
    k = Creature(cid, p.get('glow', 0xffffff))
    H = p.get('h', 1.2)
    k.bone('base', (0, 0, 0), (0, 0, H * 0.3))
    k.bone('body', (0, 0, H * 0.3), (0, 0, H * 0.8), 'base')
    k.build_rig()
    c1, c2 = p['c1'], p['c2']
    k.sphere((0, 0, H * 0.45), H * 0.5, 'body', c1, s=(1.1, 1.1, 0.95), seg=14, rings=9)
    k.sphere((0, 0, H * 0.2), H * 0.52, 'base', c2, s=(1.15, 1.15, 0.45), seg=14, rings=6)
    k.sphere((0, -H * 0.18, H * 0.68), H * 0.12, 'body', 0xffffff, s=(1.2, 0.5, 0.7))  # highlight
    for s in (-1, 1):
        k.sphere((s * H * 0.17, -H * 0.5, H * 0.52), H * 0.08, 'body', 0xffffff, s=(1, 0.5, 1.2))
        k.sphere((s * H * 0.17, -H * 0.55, H * 0.52), H * 0.045, 'body', 0x111111, s=(1, 0.5, 1.2))
    k.box((0, -H * 0.53, H * 0.36), (H * 0.18, H * 0.02, H * 0.05), 'body', 0x222222)
    if 'parts' in p:
        p['parts'](k, dict(H=H))
    k.finish()
    k.loop('idle', 40, lambda ph: ({}, {}, {'body': (1 + 0.04 * S(ph), 1 + 0.04 * S(ph), 1 - 0.05 * S(ph))}))
    k.loop('walk', 24, lambda ph: ({'body': [(X, 8 * S(ph))]}, {'base': (0, 0.25 * H * max(0, S(ph)), 0)},
                                   {'body': (1 + 0.12 * C(ph), 1 + 0.12 * C(ph), 1 - 0.18 * C(ph))}))
    k.loop('run', 16, lambda ph: ({'body': [(X, 12 * S(ph))]}, {'base': (0, 0.4 * H * max(0, S(ph)), 0)},
                                  {'body': (1 + 0.15 * C(ph), 1 + 0.15 * C(ph), 1 - 0.22 * C(ph))}))
    k.action('attack', [(1, {}, None, {'body': (1.2, 1.2, 0.7)}), (6, {'body': [(X, 25)]}, {'base': (0, 0.3 * H, 0)}, {'body': (0.85, 0.85, 1.3)}), (10, {}, None, {'body': (1.25, 1.25, 0.65)}), (16, {})])
    k.action('death', [(1, {}), (8, {}, None, {'body': (1.4, 1.4, 0.4), 'base': (1.3, 1.3, 0.5)}), (16, {}, {'base': (0, -0.1 * H, 0)}, {'body': (1.8, 1.8, 0.05), 'base': (1.8, 1.8, 0.1)})])
    if p.get('boss'):
        k.action('roar', [(1, {}), (10, {}, None, {'body': (0.85, 0.85, 1.35)}), (24, {}, None, {'body': (0.8, 0.8, 1.4)}), (32, {})])
        k.action('crouch', [(1, {}, None, {'body': (1.3, 1.3, 0.6)}), (20, {}, None, {'body': (1.32, 1.32, 0.58)})], cyclic=True)
        k.action('leap', [(1, {}), (8, {}, None, {'body': (1.3, 1.3, 0.6)}), (14, {}, {'base': (0, 0.2 * H, 0)}, {'body': (0.8, 0.8, 1.4)}), (22, {}, None, {'body': (1.4, 1.4, 0.5)}), (32, {})])
        k.loop('spin', 20, lambda ph: ({'body': [(Z, math.degrees(ph))]}, {}))
    return k


def orb(cid, p):
    """Floating orb creatures: a core plus orbiting/streaming parts."""
    k = Creature(cid, p.get('glow', 0xffffff))
    H = p.get('h', 1.0)
    cz = H * 0.6
    k.bone('core', (0, 0, cz - H * 0.2), (0, 0, cz + H * 0.2))
    k.bone('ring', (0, 0, cz), (0, 0, cz + H * 0.3), 'core')
    k.bone('tail', (0, 0, cz), (0, H * 0.4, cz - H * 0.2), 'core')
    k.build_rig()
    p['parts'](k, dict(H=H, cz=cz))
    k.finish()
    k.loop('idle', 40, lambda ph: ({'ring': [(Z, math.degrees(ph))], 'tail': [(Z, 15 * S(ph))]}, {'core': (0, 0.06 * H * S(ph), 0)}, {'core': 1 + 0.05 * S(ph * 2)}))
    k.loop('walk', 30, lambda ph: ({'ring': [(Z, math.degrees(ph) * 2)], 'core': [(X, 12)], 'tail': [(Z, 25 * S(ph))]}, {'core': (0, 0.08 * H * S(ph), 0)}, {'core': 1 + 0.06 * S(ph * 2)}))
    k.loop('run', 20, lambda ph: ({'ring': [(Z, math.degrees(ph) * 3)], 'core': [(X, 20)], 'tail': [(Z, 30 * S(ph))]}, {'core': (0, 0.08 * H * S(ph), 0)}))
    k.action('attack', [(1, {}), (6, {'core': [(X, -15)]}, None, {'core': 0.8}), (9, {'core': [(X, 20)]}, None, {'core': 1.3}), (16, {})])
    k.action('death', [(1, {}), (6, {}, None, {'core': 1.4}), (12, {}, None, {'core': 0.05})])
    return k


def bat(cid, p):
    k = Creature(cid, p.get('glow', 0xff3355))
    H = p.get('h', 0.8)
    cz = H * 0.6
    k.bone('body', (0, 0.1 * H, cz), (0, -0.2 * H, cz))
    k.bone('head', (0, -0.2 * H, cz), (0, -0.4 * H, cz + 0.05 * H), 'body')
    for s, sd in ((-1, 'L'), (1, 'R')):
        k.bone('wing.' + sd, (s * 0.12 * H, 0, cz + 0.05 * H), (s * 0.6 * H, 0.05 * H, cz + 0.12 * H), 'body')
        k.bone('tip.' + sd, (s * 0.6 * H, 0.05 * H, cz + 0.12 * H), (s * 1.0 * H, 0.15 * H, cz), 'wing.' + sd)
    k.build_rig()
    c1, c2 = p['c1'], p['c2']
    k.sphere((0, 0, cz), 0.2 * H, 'body', c1, s=(1, 1.3, 1))
    hc = Vector((0, -0.3 * H, cz + 0.05 * H))
    k.sphere(hc, 0.15 * H, 'head', c1)
    k.eyes(hc + Vector((0, -0.12 * H, 0.03 * H)), 0.06 * H, 0.03 * H, 'head')
    for s in (-1, 1):
        k.cone(hc + Vector((s * 0.08 * H, 0, 0.08 * H)), hc + Vector((s * 0.14 * H, 0.02 * H, 0.3 * H)), 0.05 * H, 'head', c1, seg=4)
        sd = 'L' if s < 0 else 'R'
        for b, w in (('wing.' + sd, 0.32), ('tip.' + sd, 0.26)):
            h, t, _ = k.bones[b]
            k.box(h.lerp(t, 0.5) + Vector((0, 0.08 * H, -0.04 * H)), (abs(t.x - h.x) + 0.05 * H, w * H, 0.02 * H), b, c2)
            k.cyl(h, t, 0.025 * H, b, c1, seg=4)
    k.finish()
    flap = lambda amp, n: (lambda ph: ({'wing.L': [(Y, amp * S(ph))], 'wing.R': [(Y, -amp * S(ph))], 'tip.L': [(Y, amp * 0.6 * S(ph - 0.6))], 'tip.R': [(Y, -amp * 0.6 * S(ph - 0.6))]}, {'body': (0, 0, 0.05 * H * C(ph))}))
    k.loop('idle', 14, flap(40, 1))
    k.loop('walk', 10, flap(50, 1))
    k.loop('run', 8, flap(55, 1))
    k.action('attack', [(1, {}), (5, {'body': [(X, -25)], 'head': [(X, -20)]}), (8, {'body': [(X, 25)], 'head': [(X, 30)]}), (13, {})])
    k.action('death', [(1, {}), (12, {'body': [(Y, 160), (X, 40)], 'wing.L': [(Y, -60)], 'wing.R': [(Y, 60)]}, {'body': (0, 0, -cz * 0.8)})])
    return k


def fish(cid, p):
    k = Creature(cid, p.get('glow', 0x55ffe0))
    H = p.get('h', 1.7)
    cz = H * 0.45
    k.bone('body', (0, -0.1 * H, cz), (0, 0.2 * H, cz))
    k.bone('tail1', (0, 0.2 * H, cz), (0, 0.45 * H, cz), 'body')
    k.bone('tail2', (0, 0.45 * H, cz), (0, 0.7 * H, cz), 'tail1')
    k.bone('jaw', (0, -0.3 * H, cz - 0.05 * H), (0, -0.55 * H, cz - 0.1 * H), 'body')
    k.build_rig()
    c1, c2 = p['c1'], p['c2']
    k.sphere((0, -0.05 * H, cz), 0.3 * H, 'body', c1, s=(0.75, 1.5, 1))
    k.sphere((0, -0.05 * H, cz - 0.08 * H), 0.25 * H, 'body', c2, s=(0.7, 1.3, 0.6))
    k.sphere((0, 0.32 * H, cz), 0.16 * H, 'tail1', c1, s=(0.6, 1.4, 0.9))
    k.box((0, 0.58 * H, cz), (0.04 * H, 0.24 * H, 0.42 * H), 'tail2', c2)
    k.box((0, 0.0, cz + 0.28 * H), (0.03 * H, 0.3 * H, 0.18 * H), 'body', c2, rot=(0.3, 0, 0))  # dorsal fin
    k.box((0, -0.45 * H, cz - 0.08 * H), (0.32 * H, 0.22 * H, 0.06 * H), 'jaw', c2)
    for s in (-1, 1):
        for i in range(3):
            k.cone((s * (0.04 + i * 0.05) * H, -0.5 * H, cz - 0.05 * H), (s * (0.04 + i * 0.05) * H, -0.5 * H, cz + 0.05 * H), 0.02 * H, 'jaw', 0xffffff, seg=4)
        k.sphere((s * 0.16 * H, -0.3 * H, cz + 0.08 * H), 0.05 * H, 'body', 0x111111, glow=True)
    k.finish()
    k.loop('idle', 30, lambda ph: ({'tail1': [(Z, 15 * S(ph))], 'tail2': [(Z, 25 * S(ph - 0.8))], 'jaw': [(X, 6 + 4 * S(ph))]}, {}))
    k.loop('walk', 20, lambda ph: ({'body': [(Z, 8 * S(ph))], 'tail1': [(Z, 25 * S(ph))], 'tail2': [(Z, 35 * S(ph - 0.8))]}, {}))
    k.loop('run', 14, lambda ph: ({'body': [(Z, 10 * S(ph))], 'tail1': [(Z, 30 * S(ph))], 'tail2': [(Z, 40 * S(ph - 0.8))]}, {}))
    k.action('attack', [(1, {}), (5, {'jaw': [(X, 40)], 'body': [(X, -10)]}), (8, {'jaw': [(X, -5)], 'body': [(X, 12)]}), (14, {})])
    k.action('death', [(1, {}), (14, {'body': [(Y, 170)], 'tail1': [(Z, 20)]}, {'body': (0, -cz * 0.5, 0)})])
    return k


def worm(cid, p):
    k = Creature(cid, p.get('glow', 0xffaa33))
    H = p.get('h', 2.0)
    n = 6
    prev = None
    for i in range(n):
        z0 = i / n * H * 0.9
        k.bone(f'seg{i}', (0, 0, z0), (0, 0, z0 + H * 0.9 / n), prev)
        prev = f'seg{i}'
    top = H * 0.9
    k.bone('jaw.L', (-0.05 * H, 0, top), (-0.25 * H, -0.2 * H, top + 0.15 * H), prev)
    k.bone('jaw.R', (0.05 * H, 0, top), (0.25 * H, -0.2 * H, top + 0.15 * H), prev)
    k.build_rig()
    c1, c2 = p['c1'], p['c2']
    for i in range(n):
        h, t, _ = k.bones[f'seg{i}']
        r = 0.28 * H * (1 - i * 0.06)
        k.cyl(h, t, r, f'seg{i}', c1 if i % 2 else c2, r * 0.95, seg=10)
        k.cyl(t - Vector((0, 0, 0.03 * H)), t, r * 1.08, f'seg{i}', c2, seg=10)
    for sd, s in (('L', -1), ('R', 1)):
        h, t, _ = k.bones['jaw.' + sd]
        k.cone(h, t, 0.09 * H, 'jaw.' + sd, 0xe8dcc0, seg=5)
    k.sphere((0, -0.12 * H, top - 0.05 * H), 0.12 * H, prev, 0x220000, s=(1, 0.5, 1))
    for s in (-1, 1):
        k.sphere((s * 0.12 * H, -0.2 * H, top - 0.12 * H), 0.04 * H, prev, 0x111111, glow=True)
    k.finish()
    wig = lambda amp: (lambda ph: ({f'seg{i}': [(X, amp * S(ph + i * 0.7)), (Y, amp * 0.6 * C(ph + i * 0.7))] for i in range(1, n)} | {'jaw.L': [(Y, 10 * S(ph))], 'jaw.R': [(Y, -10 * S(ph))]}, {}))
    k.loop('idle', 40, wig(6))
    k.loop('walk', 24, wig(10))
    k.loop('run', 16, wig(14))
    k.action('attack', [(1, {}), (6, {**{f'seg{i}': [(X, -10)] for i in range(2, n)}, 'jaw.L': [(Y, 40)], 'jaw.R': [(Y, -40)]}), (10, {**{f'seg{i}': [(X, 12)] for i in range(2, n)}, 'jaw.L': [(Y, -10)], 'jaw.R': [(Y, 10)]}), (16, {})])
    k.action('death', [(1, {}), (16, {f'seg{i}': [(X, 20)] for i in range(n)}, {'seg0': (0, -H * 0.6, 0)})])
    return k


def ghost(cid, p):
    k = Creature(cid, p.get('glow', 0x8ffff0))
    H = p.get('h', 2.4)
    cz = H * 0.55
    k.bone('body', (0, 0, H * 0.15), (0, 0, cz))
    k.bone('chest', (0, 0, cz), (0, 0, H * 0.75), 'body')
    k.bone('head', (0, 0, H * 0.75), (0, 0, H * 0.95), 'chest')
    for s, sd in ((-1, 'L'), (1, 'R')):
        k.bone('arm.' + sd, (s * 0.22 * H, 0, H * 0.72), (s * 0.35 * H, -0.2 * H, H * 0.5), 'chest')
    k.build_rig()
    c1, c2 = p['c1'], p['c2']
    k.cone((0, 0.05 * H, cz), (0, 0.25 * H, 0.05 * H), 0.3 * H, 'body', c1, seg=10)
    k.sphere((0, 0, cz + 0.06 * H), 0.3 * H, 'chest', c1, s=(1, 0.8, 1.1))
    hc = Vector((0, -0.02 * H, H * 0.84))
    k.sphere(hc, 0.17 * H, 'head', c2 if p.get('hood') else c1)
    if p.get('hood'):
        k.sphere(hc + Vector((0, 0.04 * H, 0.02 * H)), 0.2 * H, 'head', c1, s=(1, 1.05, 1.1))
        k.sphere(hc + Vector((0, -0.08 * H, 0)), 0.13 * H, 'head', 0x05050a, s=(1, 0.6, 1))
    k.eyes(hc + Vector((0, -0.16 * H, 0.01 * H)), 0.06 * H, 0.03 * H, 'head')
    for sd in ('L', 'R'):
        h, t, _ = k.bones['arm.' + sd]
        k.cyl(h, t, 0.06 * H, 'arm.' + sd, c1, 0.035 * H, seg=6)
        for i in range(3):
            k.cone(t, t + Vector(((i - 1) * 0.04 * H, -0.08 * H, -0.08 * H)), 0.015 * H, 'arm.' + sd, c2, seg=4)
    if 'parts' in p:
        p['parts'](k, dict(H=H, hc=hc))
    k.finish()
    k.loop('idle', 40, lambda ph: ({'body': [(Z, 8 * S(ph))], 'arm.L': [(X, 10 * S(ph))], 'arm.R': [(X, -10 * S(ph))]}, {'body': (0, 0.08 * H * S(ph), 0)}))
    k.loop('walk', 30, lambda ph: ({'body': [(X, 15), (Z, 10 * S(ph))], 'arm.L': [(X, 20 * S(ph))], 'arm.R': [(X, -20 * S(ph))]}, {'body': (0, 0.06 * H * S(ph), 0)}))
    k.loop('run', 20, lambda ph: ({'body': [(X, 30), (Z, 10 * S(ph))], 'arm.L': [(X, 40)], 'arm.R': [(X, 40)]}, {'body': (0, 0.05 * H * S(ph), 0)}))
    k.action('attack', [(1, {}), (5, {'arm.L': [(X, -100)], 'arm.R': [(X, -100)], 'chest': [(X, -15)]}), (9, {'arm.L': [(X, 20)], 'arm.R': [(X, 20)], 'chest': [(X, 20)]}), (15, {})])
    k.action('death', [(1, {}), (14, {'body': [(X, -20)], 'arm.L': [(X, -150)], 'arm.R': [(X, -150)]}, {'body': (0, 0.4 * H, 0)}, {'body': 0.05})])
    return k


# =========================================================================== the enemies
def horns(k, d, color=0xe8dcc0, size=1.0, up=True):
    hc, hs = d['hc'], d['hs']
    for s in (-1, 1):
        k.cone(hc + Vector((s * hs * 0.6, 0, hs * 0.5)), hc + Vector((s * hs * 1.3 * size, 0.1 * hs, hs * (1.4 if up else 0.6) * size)), hs * 0.25 * size, 'head', color, seg=6)

def weapon_r(k, d, kind, c=0xc8ccd4):
    t = k.bones['fore.R'][1]
    if kind == 'sword':
        k.box(t + Vector((0, -0.05, d['H'] * 0.25)), (0.05 * d['H'], 0.02 * d['H'], 0.5 * d['H']), 'fore.R', c)
        k.box(t + Vector((0, -0.05, 0.0)), (0.16 * d['H'], 0.04 * d['H'], 0.03 * d['H']), 'fore.R', 0x8a6a3a)
    elif kind == 'bow':
        lt = k.bones['fore.L'][1]
        for i in range(6):
            a0, a1 = (i / 6 - 0.5) * 2.2, ((i + 1) / 6 - 0.5) * 2.2
            k.cyl(lt + Vector((0, 0.1 * d['H'] - 0.12 * d['H'] * C(a0), 0.35 * d['H'] * S(a0))), lt + Vector((0, 0.1 * d['H'] - 0.12 * d['H'] * C(a1), 0.35 * d['H'] * S(a1))), 0.015 * d['H'], 'fore.L', 0x7a5230, seg=4)
    elif kind == 'staff':
        k.cyl(t + Vector((0, 0, -0.5 * d['H'])), t + Vector((0, 0, 0.55 * d['H'])), 0.02 * d['H'], 'fore.R', 0x6a4a2a, seg=5)
        k.ico(t + Vector((0, 0, 0.6 * d['H'])), 0.06 * d['H'], 'fore.R', 0xffffff, glow=True)
    elif kind == 'scythe':
        k.cyl(t + Vector((0, 0, -0.6 * d['H'])), t + Vector((0, 0, 0.5 * d['H'])), 0.02 * d['H'], 'fore.R', 0x2a2a2a, seg=5)
        k.cone(t + Vector((0, 0, 0.5 * d['H'])), t + Vector((0, -0.45 * d['H'], 0.35 * d['H'])), 0.06 * d['H'], 'fore.R', 0xb8c4d0, seg=3)
    elif kind == 'axe':
        k.cyl(t + Vector((0, 0, -0.35 * d['H'])), t + Vector((0, 0, 0.45 * d['H'])), 0.025 * d['H'], 'fore.R', 0x4a3422, seg=6)
        for sx in (-1, 1):
            k.box(t + Vector((sx * 0.13 * d['H'], 0, 0.38 * d['H'])), (0.2 * d['H'], 0.03 * d['H'], 0.22 * d['H']), 'fore.R', c)
        k.sphere(t + Vector((0, 0, 0.47 * d['H'])), 0.03 * d['H'], 'fore.R', 0xffffff, glow=True)
    elif kind == 'blades':
        for side in ('L', 'R'):
            tt = k.bones['fore.' + side][1]
            k.cone(tt, tt + Vector((0, -0.4 * d['H'], -0.15 * d['H'])), 0.05 * d['H'], 'fore.' + side, c, seg=3)

def skeleton_parts(bone_col, weapon='sword', glow=0x55ffe0):
    def f(k, d):
        H, hc, hs = d['H'], d['hc'], d['hs']
        for i in range(4):
            k.box((0, -0.12 * H, d['hip'] + 0.12 * H + i * 0.07 * H), (0.22 * H, 0.03 * H, 0.025 * H), 'chest', bone_col)  # ribs
        k.box(hc + Vector((0, -hs * 0.7, -hs * 0.55)), (hs * 1.1, hs * 0.5, hs * 0.35), 'head', bone_col)  # jaw
        weapon_r(k, d, weapon)
        # round shield on the left forearm
        lt = k.bones['fore.L'][0].lerp(k.bones['fore.L'][1], 0.6)
        k.cyl(lt + Vector((-0.05 * H, 0, 0)), lt + Vector((-0.08 * H, 0, 0)), 0.18 * H, 'fore.L', 0x6a4a2a, seg=10)
    return f

SPECS = {
    # ---------------- slimes
    'slime': (slime, dict(h=1.2, c1=0x5fd85a, c2=0x3aa83a, glow=0x9dff7a)),
    'snow_slime': (slime, dict(h=1.3, c1=0xe8f6ff, c2=0xa8d8f0, glow=0xc8f0ff)),
    # ---------------- bipeds
    'goblin_archer': (biped, dict(h=1.6, w=0.95, leg=0.4, head=1.25, c1=0x6a9a3a, c2=0x5a3a22, c3=0x3a2a1a, cskin=0x7aaa45, attack='shoot', glow=0xffe14a,
                                  parts=lambda k, d: (weapon_r(k, d, 'bow'), [k.cone(d['hc'] + Vector((s * d['hs'] * 0.8, 0, 0)), d['hc'] + Vector((s * d['hs'] * 1.8, 0.05, d['hs'] * 0.3)), d['hs'] * 0.22, 'head', 0x7aaa45, seg=4) for s in (-1, 1)]))),
    'ice_imp': (biped, dict(h=1.6, w=0.9, leg=0.42, head=1.2, c1=0x7fc8f0, c2=0x3a6aa0, cskin=0x9fdcff, attack='claw', glow=0xc8f4ff,
                            parts=lambda k, d: (horns(k, d, 0xe8f8ff), k.cone(k.bones['hips'][0] + Vector((0, 0.1, 0)), k.bones['hips'][0] + Vector((0, 0.6, -0.3)), 0.04, 'hips', 0x3a6aa0, seg=4)))),
    'fire_imp': (biped, dict(h=1.6, w=0.9, leg=0.42, head=1.2, c1=0xd8402a, c2=0x5a1a14, cskin=0xe8583a, attack='cast', glow=0xffa030,
                             parts=lambda k, d: (horns(k, d, 0x2a1a14), [k.ico(k.bones['fore.' + s][1], 0.08, 'fore.' + s, 0xffffff, glow=True) for s in 'LR']))),
    'shroom_shaman': (biped, dict(h=2.2, w=0.9, leg=0.38, head=1.0, c1=0x8a6a8a, c2=0x4a3a4a, cskin=0xe8dcc8, attack='cast', glow=0xff7af0,
                                  parts=lambda k, d: (k.sphere(d['hc'] + Vector((0, 0, d['hs'] * 0.9)), d['hs'] * 1.9, 'head', 0xc03a6a, s=(1, 1, 0.55)),
                                                      [k.sphere(d['hc'] + Vector((math.cos(a) * d['hs'] * 1.2, math.sin(a) * d['hs'] * 1.2, d['hs'] * 1.55)), d['hs'] * 0.22, 'head', 0xffffff) for a in (0.3, 1.9, 3.4, 4.9)],
                                                      weapon_r(k, d, 'staff')))),
    'sporeling': (biped, dict(h=1.3, w=1.0, leg=0.35, head=1.4, c1=0xd8c8a8, c2=0x8a7a5a, cskin=0xf0e8d8, attack='bite', glow=0xd8ff6a,
                              parts=lambda k, d: (k.sphere(d['hc'] + Vector((0, 0, d['hs'] * 0.7)), d['hs'] * 1.6, 'head', 0x9ad040, s=(1, 1, 0.6)),
                                                  [k.sphere(d['hc'] + Vector((math.cos(a) * d['hs'], math.sin(a) * d['hs'], d['hs'] * 1.25)), d['hs'] * 0.2, 'head', 0xffffff, glow=True) for a in (0.5, 2.6, 4.4)]))),
    'bone_warrior': (biped, dict(h=2.1, w=0.85, leg=0.45, head=1.0, limb=0.7, c1=0xe8dcc0, c2=0xc8bc9c, cskin=0xf0e6cc, attack='claw', glow=0xffd060, parts=skeleton_parts(0xe8dcc0))),
    'frost_skeleton': (biped, dict(h=2.1, w=0.85, leg=0.45, head=1.0, limb=0.7, c1=0xcfe8f0, c2=0x8ab8c8, cskin=0xe0f4fa, attack='claw', glow=0x55ffe0, parts=skeleton_parts(0xcfe8f0))),
    'shadow_skeleton': (biped, dict(h=2.1, w=0.85, leg=0.45, head=1.0, limb=0.7, c1=0x3a3448, c2=0x2a2436, cskin=0x4a4458, attack='claw', glow=0xb070ff, parts=skeleton_parts(0x3a3448))),
    'void_reaver': (biped, dict(h=2.4, w=1.0, leg=0.45, head=0.9, hunch=0.15, c1=0x3a1a5a, c2=0x1a0a2a, cskin=0x2a1440, attack='claw', glow=0xd266ff,
                                parts=lambda k, d: (weapon_r(k, d, 'blades', 0xd8a0ff), horns(k, d, 0x14081e, 1.2)))),
    'null_shade': (ghost, dict(h=2.0, c1=0x1a1426, c2=0x3a2a5a, glow=0xb070ff, hood=True)),
    'yeti': (biped, dict(h=3.0, w=1.35, leg=0.38, head=0.9, hunch=0.18, armthick=1.5, arm=1.2, hand=1.6, c1=0xe8eef4, c2=0xb8c4d0, cskin=0x8aa0b4, attack='slam', glow=0x55c8ff,
                         parts=lambda k, d: (horns(k, d, 0x5a6a7a, 0.9, up=False), k.box(d['hc'] + Vector((0, -d['hs'] * 0.85, -d['hs'] * 0.35)), (d['hs'] * 0.9, d['hs'] * 0.3, d['hs'] * 0.35), 'head', 0x6a8aa0)))),
    'stone_golem': (biped, dict(h=3.2, w=1.4, leg=0.36, head=0.75, hunch=0.12, armthick=1.8, arm=1.25, hand=2.0, c1=0x7a7468, c2=0x5a554c, cskin=0x6a655a, attack='slam', glow=0x7ae0ff,
                                parts=lambda k, d: [k.ico(k.bones['chest'][1] + Vector((s * 0.4, 0.05, -0.05)), 0.32, 'chest', 0x6a655a, sub=0) for s in (-1, 1)] + [k.box((0, -0.36, d['hz'] - 0.35), (0.35, 0.05, 0.12), 'chest', 0xffffff, glow=True)])),
    'obsidian_brute': (biped, dict(h=3.2, w=1.4, leg=0.36, head=0.75, hunch=0.12, armthick=1.8, arm=1.25, hand=2.0, c1=0x2a2228, c2=0x1a1418, cskin=0x2a2228, attack='slam', glow=0xff6a22,
                                   parts=lambda k, d: [k.box((s * 0.25, -0.36, d['hz'] - 0.2 - abs(s) * 0.1), (0.05, 0.04, 0.4), 'chest', 0xffffff, glow=True) for s in (-1, 0, 1)] + [horns(k, d, 0x3a2a2a, 1.1)])),
    'cactus_spitter': (biped, dict(h=2.4, w=1.0, leg=0.3, head=1.3, c1=0x4a9a4a, c2=0x3a7a3a, cskin=0x4a9a4a, attack='cast', glow=0xffe05a,
                                   parts=lambda k, d: [k.cone(k.bones['chest'][1] + Vector((math.cos(a) * 0.3, math.sin(a) * 0.2, -0.2 - i * 0.25)), k.bones['chest'][1] + Vector((math.cos(a) * 0.45, math.sin(a) * 0.3, -0.2 - i * 0.25)), 0.03, 'chest', 0xf0e8c0, seg=4) for a in (0, 1.6, 3.1, 4.7) for i in range(3)] + [k.sphere(d['hc'] + Vector((0, 0, d['hs'] * 1.1)), d['hs'] * 0.4, 'head', 0xff6a9a)])),
    'pumpkin_creeper': (biped, dict(h=1.9, w=0.85, leg=0.45, head=1.6, limb=0.75, c1=0x3a6a2a, c2=0x2a4a1a, cskin=0xe8782a, attack='claw', glow=0xffc040,
                                    parts=lambda k, d: (k.cyl(d['hc'] + Vector((0, 0, d['hs'] * 0.9)), d['hc'] + Vector((0, 0.03, d['hs'] * 1.4)), d['hs'] * 0.12, 'head', 0x4a3a1a, seg=5),
                                                        k.box(d['hc'] + Vector((0, -d['hs'] * 0.95, -d['hs'] * 0.35)), (d['hs'] * 1.1, d['hs'] * 0.1, d['hs'] * 0.18), 'head', 0xffffff, glow=True)))),
    # ---------------- quadrupeds
    'dune_ram': (quad, dict(h=1.8, len=1.0, c1=0xd8c09a, c2=0x8a6a4a, c3=0x3a2a1a, glow=0xffe0a0,
                            parts=lambda k, d: [k.cone(d['hc'] + Vector((s * 0.12 * d['H'], 0.05 * d['H'], 0.1 * d['H'])), d['hc'] + Vector((s * 0.3 * d['H'], -0.05 * d['H'], -0.05 * d['H'])), 0.07 * d['H'], 'head', 0x8a7a5a, seg=6) for s in (-1, 1)])),
    'magma_hound': (quad, dict(h=1.3, len=1.1, c1=0x3a2420, c2=0x1a1210, c3=0x1a1210, glow=0xff6a22,
                               parts=lambda k, d: [k.box((0, y * d['H'], d['hip'] + 0.2 * d['H']), (0.05 * d['H'], 0.12 * d['H'], 0.06 * d['H']), 'chest' if y < 0.1 else 'hips', 0xffffff, glow=True) for y in (-0.3, -0.1, 0.1, 0.3)] + [k.cone(d['hc'] + Vector((s * 0.1 * d['H'], 0.05 * d['H'], 0.12 * d['H'])), d['hc'] + Vector((s * 0.14 * d['H'], 0.1 * d['H'], 0.3 * d['H'])), 0.05 * d['H'], 'head', 0x3a2420, seg=4) for s in (-1, 1)])),
    # ---------------- insects
    'scarab': (insect, dict(h=0.8, c1=0x2a8a7a, c2=0x1a3a3a, glow=0x55ffe0)),
    'glow_beetle': (insect, dict(h=1.3, c1=0x3a5a2a, c2=0x1a2a14, glow=0xb8ff4a,
                                 parts=lambda k, d: k.sphere((0, 0.25 * d['H'], d['bz'] + 0.1 * d['H']), 0.22 * d['H'], 'body', 0xffffff, glow=True))),
    # ---------------- floating orbs
    'wisp': (orb, dict(h=1.0, glow=0x9ff5ff, parts=lambda k, d: (k.ico((0, 0, d['cz']), 0.28, 'core', 0xffffff, glow=True), k.ico((0, 0, d['cz']), 0.38, 'core', 0x9ff5ff, s=(1, 1, 1)),
                                                                [k.cone((math.cos(a) * 0.15, 0.1, d['cz']), (math.cos(a) * 0.05, 0.7, d['cz'] - 0.2 + math.sin(a) * 0.1), 0.12, 'tail', 0x9ff5ff, glow=True) for a in (0, 2.1, 4.2)],
                                                                [k.ico((math.cos(a) * 0.55, math.sin(a) * 0.55, d['cz'] + 0.1), 0.06, 'ring', 0xffffff, glow=True) for a in (0, 2.1, 4.2)]))),
    'frost_wisp': (orb, dict(h=1.0, glow=0xbfe8ff, parts=lambda k, d: (k.ico((0, 0, d['cz']), 0.3, 'core', 0xffffff, glow=True), [k.cone((0, 0, d['cz']), (math.cos(a) * 0.55, math.sin(a) * 0.55, d['cz'] + math.sin(a * 2) * 0.2), 0.08, 'ring', 0xd8f6ff, seg=4) for a in [i * 1.047 for i in range(6)]]))),
    'ember_wisp': (orb, dict(h=1.0, glow=0xff8a2a, parts=lambda k, d: (k.ico((0, 0, d['cz']), 0.3, 'core', 0xffffff, glow=True), [k.cone((math.cos(a) * 0.12, 0.05, d['cz'] + 0.1), (math.cos(a) * 0.1, 0.25, d['cz'] + 0.75), 0.13, 'tail', 0xff8a2a, glow=True) for a in (0, 2.1, 4.2)],
                                                                      [k.ico((math.cos(a) * 0.5, math.sin(a) * 0.5, d['cz']), 0.07, 'ring', 0xffc040, glow=True) for a in (0, 1.6, 3.1, 4.7)]))),
    'eye_stalker': (orb, dict(h=1.4, glow=0xff3355, parts=lambda k, d: (k.sphere((0, 0, d['cz']), 0.45, 'core', 0xe8dcd0), k.sphere((0, -0.38, d['cz']), 0.22, 'core', 0xffffff, s=(1, 0.4, 1), glow=True), k.sphere((0, -0.47, d['cz']), 0.1, 'core', 0x101010, s=(1, 0.4, 1)),
                                                                       [k.cone((math.cos(a) * 0.3, 0.2, d['cz'] + math.sin(a) * 0.3), (math.cos(a) * 0.55, 0.85, d['cz'] - 0.3 + math.sin(a) * 0.4), 0.07, 'tail', 0x8a3a5a, seg=5) for a in [i * 1.257 for i in range(5)]]))),
    'void_bomber': (orb, dict(h=1.2, glow=0xd266ff, parts=lambda k, d: (k.ico((0, 0, d['cz']), 0.4, 'core', 0x1a0a2a, sub=0), [k.cone((0, 0, d['cz']), (math.cos(a) * math.cos(b) * 0.7, math.sin(a) * math.cos(b) * 0.7, d['cz'] + math.sin(b) * 0.7), 0.09, 'core', 0x3a1a5a, seg=4) for a in (0, 1.57, 3.14, 4.71) for b in (-0.6, 0.6)],
                                                                        k.ico((0, 0, d['cz']), 0.16, 'ring', 0xffffff, glow=True)))),
    'storm_cloud': (orb, dict(h=1.5, glow=0xfff27a, parts=lambda k, d: ([k.sphere((x, y, d['cz'] + z), r, 'core', 0x6a7488) for x, y, z, r in ((0, 0, 0, 0.45), (0.4, 0.1, -0.05, 0.35), (-0.4, 0.05, -0.05, 0.35), (0.15, -0.2, 0.2, 0.3), (-0.2, 0.25, 0.15, 0.3))],
                                                                        [k.cone((x, 0, d['cz'] - 0.35), (x * 1.2 + 0.05, 0, d['cz'] - 0.95), 0.06, 'tail', 0xffffff, seg=3, glow=True) for x in (-0.25, 0.2)],
                                                                        k.eyes((0, -0.42, d['cz'] + 0.05), 0.14, 0.06, 'core')))),
    # ---------------- bat / fish / worm / ghosts
    'cave_bat': (bat, dict(h=0.8, c1=0x3a2a3a, c2=0x5a3a4a, glow=0xff4a6a)),
    'reef_lurker': (fish, dict(h=1.7, c1=0x2a9a8a, c2=0x8ae0d0, glow=0xffe14a)),
    'cave_lurker': (fish, dict(h=1.7, c1=0x5a5a62, c2=0xa8a8b0, glow=0xff7a3a)),
    'ice_lurker': (fish, dict(h=1.7, c1=0x4a8ac8, c2=0xc8e8ff, glow=0xaef0ff)),
    'sand_wurm': (worm, dict(h=2.0, c1=0xc8a06a, c2=0x8a6a3a, glow=0xffa030)),
    'cursed_spirit': (ghost, dict(h=2.4, c1=0x8ac8c0, c2=0x3a6a6a, glow=0x8ffff0)),
    'reaper': (ghost, dict(h=2.6, c1=0x2a3a48, c2=0x5ae0d0, glow=0x8ffff0, hood=True, parts=lambda k, d: weapon_r(k, {'H': d['H']}, 'scythe') if 'fore.R' in k.bones else (
        k.cyl(k.bones['arm.R'][1] + Vector((0, 0, -0.9)), k.bones['arm.R'][1] + Vector((0, 0, 0.9)), 0.04, 'arm.R', 0x1a1a1a, seg=5),
        k.cone(k.bones['arm.R'][1] + Vector((0, 0, 0.9)), k.bones['arm.R'][1] + Vector((0, -0.9, 0.6)), 0.1, 'arm.R', 0xb8f0e8, seg=3)))),
    # ---------------- bosses (big versions with extra clips)
    'stone_colossus': (biped, dict(h=6.5, w=1.4, leg=0.42, head=0.85, hunch=0.15, armthick=1.4, arm=1.1, hand=1.4, c1=0x3a3028, c2=0x241c16, cskin=0x4a3a2e, attack='slam', glow=0xff7a3a, boss=True,
                                   parts=lambda k, d: (horns(k, d, 0xe8dcc0, 1.6), k.box(d['hc'] + Vector((0, -d['hs'] * 0.9, -d['hs'] * 0.3)), (d['hs'] * 0.8, d['hs'] * 0.5, d['hs'] * 0.5), 'head', 0x4a3a2e),
                                                       k.cyl(d['hc'] + Vector((0, -d['hs'] * 1.15, -d['hs'] * 0.45)), d['hc'] + Vector((0, -d['hs'] * 1.2, -d['hs'] * 0.45)), d['hs'] * 0.2, 'head', 0xd8b048, seg=10),
                                                       [k.sphere(k.bones['arm.' + s][0] + Vector((0, 0, 0.15)), 0.75, 'chest', 0x5a5048, s=(1.2, 1.1, 0.75)) for s in 'LR'],
                                                       [k.cone(k.bones['arm.' + s][0] + Vector(((-1 if s == 'L' else 1) * 0.2, 0, 0.55)), k.bones['arm.' + s][0] + Vector(((-1 if s == 'L' else 1) * 0.5, 0, 1.4)), 0.16, 'chest', 0xe8dcc0, seg=5) for s in 'LR'],
                                                       k.box((0, 0, d['hip'] + 0.25), (1.9, 1.2, 0.35), 'hips', 0x4a3422), k.box((0, -0.62, d['hip'] + 0.25), (0.45, 0.06, 0.4), 'hips', 0xd8b048),
                                                       weapon_r(k, d, 'axe', 0xb8bcc4)))),  # Blackhorn: minotaur
    'scorpion_king': (insect, dict(h=6.0 / 2.2, len=1.2, c1=0x6a645a, c2=0x3a362e, glow=0x55ffe0, claws=True, tail=True, boss=True)),  # Cragmaw: giant rock scorpion
    'frost_titan': (biped, dict(h=4.6, w=1.25, leg=0.45, head=1.0, hunch=0.3, armthick=1.2, arm=1.3, hand=1.5, c1=0x4a4a52, c2=0x2a2a32, cskin=0x5a5a62, attack='claw', glow=0x99eeff, boss=True,
                                parts=lambda k, d: (k.box(d['hc'] + Vector((0, -d['hs'] * 1.0, -d['hs'] * 0.25)), (d['hs'] * 0.6, d['hs'] * 0.9, d['hs'] * 0.45), 'head', 0x3a3a42),
                                                    [k.cone(d['hc'] + Vector((s * d['hs'] * 0.6, 0, d['hs'] * 0.6)), d['hc'] + Vector((s * d['hs'] * 0.8, 0.1, d['hs'] * 1.5)), d['hs'] * 0.25, 'head', 0x3a3a42, seg=4) for s in (-1, 1)],
                                                    [k.cone(k.bones['fore.' + s][1] + Vector((dx, 0, 0)), k.bones['fore.' + s][1] + Vector((dx * 1.5, -0.7, -0.35)), 0.06, 'fore.' + s, 0xe8f0ff, seg=3) for s in 'LR' for dx in (-0.12, 0, 0.12)],
                                                    [k.cone(d['hc'] + Vector((math.cos(a) * 0.55, math.sin(a) * 0.45 + 0.15, -d['hs'] * 0.9)), d['hc'] + Vector((math.cos(a) * 0.95, math.sin(a) * 0.8 + 0.35, -d['hs'] * 1.9)), 0.22, 'chest', 0x2a2a32, seg=4) for a in [i * 0.785 for i in range(8)]]))),  # Ravenhide: werewolf
    'spore_mother': (slime, dict(h=5.5 / 1.0, c1=0x5aa0e8, c2=0x3a70b8, glow=0xffe14a, boss=True,
                                 parts=lambda k, d: [k.cone((math.cos(a) * 0.9, math.sin(a) * 0.9, d['H'] * 0.85), (math.cos(a) * 1.0, math.sin(a) * 1.0, d['H'] * 1.15), 0.25, 'body', 0xffd040, seg=4) for a in [i * 1.257 for i in range(5)]] + [k.cyl((0, 0, d['H'] * 0.82), (0, 0, d['H'] * 0.92), 1.05, 'body', 0xe8b030, seg=12)])),  # King Slime
    'inferno_drake': (biped, dict(h=7.0, w=1.3, leg=0.42, head=1.0, hunch=0.2, armthick=1.4, arm=1.2, hand=1.5, c1=0x8a2a1a, c2=0x3a0a08, cskin=0xa83a24, attack='claw', glow=0xff8a2a, boss=True,
                                  bones=[('wing.L', (-0.6, 0.4, 4.8), (-3.2, 1.2, 6.4), 'chest'), ('wing.R', (0.6, 0.4, 4.8), (3.2, 1.2, 6.4), 'chest')],
                                  parts=lambda k, d: (horns(k, d, 0x2a1a14, 1.5), [k.box(k.bones['wing.' + s][0].lerp(k.bones['wing.' + s][1], 0.5) + Vector((0, 0.3, -0.6)), (2.8, 0.08, 1.8), 'wing.' + s, 0x5a1a14, rot=(0, (0.5 if s == 'L' else -0.5), 0)) for s in 'LR'],
                                                      [k.box((0, -0.75, d['hz'] - 1.0 - i * 0.35), (0.5, 0.06, 0.12), 'chest', 0xffffff, glow=True) for i in range(3)]))),  # Gorehorn: demon
    'void_herald': (ghost, dict(h=7.0, c1=0x2a1440, c2=0x6a2aa0, glow=0xd266ff, hood=True, boss=True,
                                parts=lambda k, d: [k.ico((math.cos(a) * 1.6, math.sin(a) * 1.6, d['H'] * 0.85), 0.25, 'chest', 0xffffff, glow=True) for a in [i * 1.047 for i in range(6)]])),
    'apex_sovereign': (biped, dict(h=8.0, w=1.2, leg=0.45, head=1.0, armthick=1.3, c1=0xe8c048, c2=0x5a2a8a, cskin=0xf0e0c0, attack='slam', glow=0xffd27a, boss=True,
                                   bones=[('wing.L', (-0.7, 0.4, 5.6), (-3.8, 1.4, 7.6), 'chest'), ('wing.R', (0.7, 0.4, 5.6), (3.8, 1.4, 7.6), 'chest')],
                                   parts=lambda k, d: ([k.cone(d['hc'] + Vector((math.cos(a) * d['hs'] * 0.8, math.sin(a) * d['hs'] * 0.8, d['hs'] * 0.8)), d['hc'] + Vector((math.cos(a) * d['hs'] * 0.85, math.sin(a) * d['hs'] * 0.85, d['hs'] * 1.6)), d['hs'] * 0.18, 'head', 0xffd040, seg=4) for a in [i * 1.257 for i in range(5)]],
                                                       [k.box(k.bones['wing.' + s][0].lerp(k.bones['wing.' + s][1], 0.5) + Vector((0, 0.3, -0.5)), (3.2, 0.08, 2.0), 'wing.' + s, 0xf4efe2, rot=(0, (0.5 if s == 'L' else -0.5), 0)) for s in 'LR'],
                                                       weapon_r(k, d, 'staff')))),
}

# boss extra clips for non-biped plans that need them (ghost boss: void herald)
def ghost_boss_clips(k):
    k.action('roar', [(1, {}), (10, {'chest': [(X, -20)], 'arm.L': [(X, -120), (Y, 40)], 'arm.R': [(X, -120), (Y, -40)]}), (26, {'chest': [(X, -22)], 'arm.L': [(X, -130), (Y, 45)], 'arm.R': [(X, -130), (Y, -45)]}), (34, {})])
    k.action('crouch', [(1, {'body': [(X, 15)]}, {'body': (0, -0.1, 0)}), (20, {'body': [(X, 16)]}, {'body': (0, -0.12, 0)})], cyclic=True)
    k.action('leap', [(1, {}), (10, {'arm.L': [(X, -150)], 'arm.R': [(X, -150)]}, {'body': (0, 0.4, 0)}), (20, {'arm.L': [(X, 20)], 'arm.R': [(X, 20)], 'chest': [(X, 25)]}), (30, {})])
    k.loop('spin', 20, lambda ph: ({'body': [(Z, math.degrees(ph))], 'arm.L': [(Y, 60)], 'arm.R': [(Y, -60)]}, {}))

for cid, (plan, p) in SPECS.items():
    if ONLY and cid not in ONLY:
        continue
    k = plan(cid, p)
    if plan is ghost and p.get('boss'):
        ghost_boss_clips(k)
    path = k.export()
    print('EXPORTED', cid, len(k.mesh.vertices), 'verts', os.path.getsize(path) // 1024, 'KB', k.actions)

# Risk of Bonk — all 17 survivors, built procedurally in Blender (bpy) in ONE consistent style.
#
#   blender --background --python tools/blender/survivors.py -- assets/models/game/chars [id ...]
#   (or any Python with the `bpy` module: python tools/blender/survivors.py -- <out dir> [id ...])
#
# Every survivor shares the same skeleton, proportions system, low-poly faceted look and
# animation set (idle, run, jump, fall, attack, land). Mesh parts are rigidly skinned to one
# bone each. The weapon a survivor uses is modelled in the hand (or both hands) and the attack
# clip matches it: swing, thrust, throw, cast, bow, pistols, rifle or minigun. An empty named
# "Muzzle" (and "MuzzleL" for the off hand) marks where shots leave the weapon.
#
# Blender is Z-up and the characters face -Y (glTF / three.js: Y-up, facing +Z).
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix, Quaternion

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT_DIR = argv[0] if argv else '/tmp/chars'
ONLY = set(argv[1:])
os.makedirs(OUT_DIR, exist_ok=True)

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)

def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def rgb(h):
    return ((h >> 16) & 255) / 255, ((h >> 8) & 255) / 255, (h & 255) / 255

# ======================================================================= survivor specs
# body: build (normal / heavy / slim / small), palette: main, second, accent, skin, hair, metal
# head: headgear style, outfit: garment style, extras: list, weapon: weapon style, hold: arm pose,
# attack: attack clip style
SPECS = {
    'vanguard': dict(build='normal', main=0x3f7fd0, second=0x26324a, accent=0x7fd0ff, skin=0xe2b48c, hair=0x3a2a20, metal=0x9aa6b8,
                     head='visor_helmet', outfit='armor', extras=['shoulders', 'belt', 'backpack_small'], weapon='pistols', hold='pistols', attack='pistols'),
    'bonker': dict(build='heavy', main=0xe07a2a, second=0x5a3a22, accent=0xffc23d, skin=0xd99b6c, hair=0x2a1a10, metal=0x8a8f99,
                   head='bandana', outfit='vest_open', extras=['belt', 'wristbands'], weapon='club', hold='onehand', attack='swing'),
    'pyra': dict(build='slim', main=0xc8321e, second=0x3a1418, accent=0xffa02a, skin=0xf0c09a, hair=0xff5a2a, metal=0xc8a050,
                 head='witch_hat', outfit='robe', extras=['belt', 'cape'], weapon='fire_staff', hold='staff', attack='cast'),
    'glacia': dict(build='slim', main=0x8fd8f5, second=0x2a4a6a, accent=0xd8f6ff, skin=0xf2d6c8, hair=0xeaf6ff, metal=0xc0d8e8,
                   head='ice_hood', outfit='robe', extras=['cape', 'shoulders_ice'], weapon='ice_staff', hold='staff', attack='cast'),
    'kestrel': dict(build='slim', main=0x4fa85a, second=0x5a4026, accent=0xc8e080, skin=0xe8b890, hair=0x8a5a2a, metal=0x9aa0a8,
                    head='ranger_hood', outfit='tunic', extras=['quiver', 'belt', 'cape_short'], weapon='bow', hold='bow', attack='bow'),
    'tinker': dict(build='small', main=0xe8b830, second=0x4a3a2a, accent=0x5ad0ff, skin=0x9fc070, hair=0x2a2a2a, metal=0x8a8f99,
                   head='goggles_cap', outfit='overalls', extras=['tank_pack', 'belt', 'wrench'], weapon='launcher', hold='onehand', attack='shoot1'),
    'kaze': dict(build='slim', main=0xf0f0fa, second=0x3a4a8a, accent=0x9ad0ff, skin=0xe8c09a, hair=0x1a1a24, metal=0x9aa0a8,
                 head='headband', outfit='gi', extras=['sash'], weapon='fists', hold='fists', attack='palm'),
    'morrow': dict(build='slim', main=0x2a2a36, second=0x14141c, accent=0x7dff9a, skin=0xd8d8c8, hair=0x14141c, metal=0x6a6a72,
                   head='skull_hood', outfit='robe', extras=['cape', 'bones'], weapon='skull_staff', hold='staff', attack='cast'),
    'bulwark': dict(build='heavy', main=0x8a929e, second=0x3a3f48, accent=0xffb02e, skin=0xd9a47c, hair=0x2a2a2a, metal=0x5a6068,
                    head='heavy_helmet', outfit='heavy_armor', extras=['shoulders_big', 'belt', 'ammo_pack'], weapon='minigun', hold='rifle', attack='minigun'),
    'nyx': dict(build='slim', main=0x6a3aa8, second=0x1c1428, accent=0xd08aff, skin=0xe0b8a0, hair=0x1c1428, metal=0xc0c4d0,
                head='assassin_hood', outfit='leather', extras=['belt', 'scarf_long', 'knife_belt'], weapon='daggers', hold='daggers', attack='throw'),
    'sol': dict(build='heavy', main=0xf0c030, second=0xf4efe2, accent=0xffe890, skin=0xd9a47c, hair=0xc89040, metal=0xe8c048,
                head='paladin_helm', outfit='plate', extras=['shoulders_gold', 'tabard', 'cape'], weapon='hammer_shield', hold='shield', attack='swing'),
    'rook': dict(build='normal', main=0x84a352, second=0x4d5c36, accent=0x9bff6a, skin=0xd9a47c, hair=0x3a2a1c, metal=0x2c2f33,
                 head='boonie', outfit='vest_tactical', extras=['backpack', 'belt', 'grenades'], weapon='rifle', hold='rifle', attack='rifle'),
    'vex': dict(build='slim', main=0x3a4a2a, second=0x1a1a14, accent=0x8bd450, skin=0xd8c8a8, hair=0x1a1a14, metal=0x8a7a5a,
                head='plague_mask', outfit='long_coat', extras=['belt', 'flask_belt'], weapon='flask', hold='onehand', attack='throw'),
    'echo': dict(build='slim', main=0x2fb0a0, second=0x1a2a3a, accent=0x7ff0e0, skin=0xe8c8b0, hair=0xe8f8ff, metal=0xd8c070,
                 head='chrono_hood', outfit='robe', extras=['halo', 'cape'], weapon='hourglass_staff', hold='staff', attack='cast'),
    'grizzle': dict(build='heavy', main=0x8a5a2a, second=0x3a2a1a, accent=0xd8c8a0, skin=0xd09a70, hair=0x4a2a14, metal=0xb0b4bc,
                    head='bear_hood', outfit='fur', extras=['belt', 'fur_cape'], weapon='spear', hold='onehand', attack='thrust'),
    'spark': dict(build='small', main=0xf0d040, second=0x2a3a6a, accent=0xfff27a, skin=0xf0c8a0, hair=0xffe04a, metal=0x9aa6b8,
                  head='storm_hair', outfit='jacket', extras=['belt', 'coil_pack'], weapon='lightning_rod', hold='staff', attack='cast'),
    'mimic': dict(build='normal', main=0x7a3ab0, second=0x1c1426, accent=0xffd45a, skin=0xe2b48c, hair=0x1c1426, metal=0xe8c048,
                  head='top_hat', outfit='suit', extras=['belt', 'cards'], weapon='coin', hold='onehand', attack='throw'),
}

BUILDS = {
    #          W (width), L (limb), leg (hip height), head, torso
    'normal': dict(W=1.0, L=1.0, leg=0.98, head=1.0, torso=1.0),
    'heavy': dict(W=1.25, L=1.25, leg=0.94, head=1.0, torso=1.08),
    'slim': dict(W=0.92, L=0.9, leg=1.0, head=1.0, torso=1.0),
    'small': dict(W=1.0, L=0.95, leg=0.72, head=1.22, torso=0.88),
}

# ======================================================================= builder
class Builder:
    def __init__(self, cid, sp):
        self.cid, self.sp = cid, sp
        self.b = BUILDS[sp['build']]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.scene = bpy.context.scene
        self.scene.render.fps = 30
        self.mats, self.mi = [], {}
        self.bm = bmesh.new()
        self.deform = self.bm.verts.layers.deform.verify()
        self.muzzles = {}

    # ---------------------------------------------------------- materials
    def mat(self, key, hexcol, rough=0.85, metal=0.0, emit=False):
        name = f'{self.cid}_{key}'
        if name in self.mi:
            return name
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        bs = m.node_tree.nodes['Principled BSDF']
        r, g, b = rgb(hexcol)
        bs.inputs['Base Color'].default_value = (lin(r), lin(g), lin(b), 1)
        bs.inputs['Roughness'].default_value = rough
        bs.inputs['Metallic'].default_value = metal
        if emit:
            bs.inputs['Emission Color'].default_value = (lin(r), lin(g), lin(b), 1)
            bs.inputs['Emission Strength'].default_value = 2.5
        self.mi[name] = len(self.mats)
        self.mats.append(m)
        return name

    def palette(self):
        sp = self.sp
        return dict(
            main=self.mat('main', sp['main']), second=self.mat('second', sp['second']), accent=self.mat('accent', sp['accent'], 0.6),
            skin=self.mat('skin', sp['skin'], 0.7), hair=self.mat('hair', sp['hair']), metal=self.mat('metal', sp['metal'], 0.4, 0.65),
            dark=self.mat('dark', 0x1e1e24, 0.8), white=self.mat('white', 0xf4f4f0, 0.6), glow=self.mat('glow', sp['accent'], 0.3, 0, True),
            leather=self.mat('leather', 0x4a3422), wood=self.mat('wood', 0x7a5230), gold=self.mat('gold', 0xe8c048, 0.35, 0.8),
            eye=self.mat('eye', 0x141418, 0.4),
        )

    # ---------------------------------------------------------- skeleton
    def skeleton(self):
        b, hold = self.b, self.sp['hold']
        W, hip = b['W'], b['leg']
        t = b['torso']
        sh_z = hip + 0.58 * t
        sx = 0.27 * W
        J = {}
        J['hips'] = ((0, 0, hip), (0, 0, hip + 0.14 * t), None)
        J['spine'] = ((0, 0, hip + 0.14 * t), (0, 0, hip + 0.34 * t), 'hips')
        J['chest'] = ((0, 0, hip + 0.34 * t), (0, 0, hip + 0.64 * t), 'spine')
        J['neck'] = ((0, 0, hip + 0.64 * t), (0, 0, hip + 0.76 * t), 'chest')
        J['head'] = ((0, 0, hip + 0.76 * t), (0, 0, hip + 0.76 * t + 0.3 * b['head']), 'neck')
        kz = hip * 0.57
        for s, side in ((-1, 'L'), (1, 'R')):
            x = s * 0.13 * W
            J['thigh.' + side] = ((x, 0, hip), (x + s * 0.01, 0, kz), 'hips')
            J['shin.' + side] = ((x + s * 0.01, 0, kz), (x + s * 0.01, 0.02, 0.12), 'thigh.' + side)
            J['foot.' + side] = ((x + s * 0.01, 0.02, 0.12), (x + s * 0.01, -0.2, 0.04), 'shin.' + side)
        # arm poses: (elbow, hand, hand tip) per side, relative to the shoulder
        ua = 0.26 * t  # upper arm length
        fa = 0.25 * t
        poses = {
            'rifle': {'R': ((0.06, -0.06, -ua), (-0.12, -0.22, -ua), (-0.17, -0.3, -ua)), 'L': ((0.0, -0.22, -ua * 0.85), (0.2, -0.5, -ua * 0.78), (0.24, -0.58, -ua * 0.78))},
            'pistols': {'R': ((0.04, -0.08, -ua), (0.0, -0.36, -ua * 0.95), (0.0, -0.44, -ua * 0.95)), 'L': ((-0.04, -0.08, -ua), (0.0, -0.36, -ua * 0.95), (0.0, -0.44, -ua * 0.95))},
            'onehand': {'R': ((0.06, 0.02, -ua), (0.06, -0.24, -ua * 1.02), (0.06, -0.31, -ua * 1.02)), 'L': ((-0.05, 0.03, -ua), (-0.07, -0.04, -ua - fa), (-0.07, -0.06, -ua - fa - 0.08))},
            'staff': {'R': ((0.07, 0.0, -ua), (0.08, -0.2, -ua * 1.05), (0.08, -0.27, -ua * 1.05)), 'L': ((-0.05, 0.03, -ua), (-0.07, -0.04, -ua - fa), (-0.07, -0.06, -ua - fa - 0.08))},
            'bow': {'R': ((0.04, -0.05, -ua * 0.8), (-0.12, -0.16, -ua * 0.62), (-0.16, -0.2, -ua * 0.62)), 'L': ((0.03, -0.24, -ua * 0.35), (0.06, -0.5, -ua * 0.25), (0.06, -0.58, -ua * 0.25))},
            'fists': {'R': ((0.06, -0.04, -ua), (-0.02, -0.26, -ua * 0.35), (-0.03, -0.32, -ua * 0.3)), 'L': ((-0.06, -0.04, -ua), (0.02, -0.26, -ua * 0.35), (0.03, -0.32, -ua * 0.3))},
            'daggers': {'R': ((0.06, -0.02, -ua), (0.02, -0.28, -ua * 0.9), (0.02, -0.35, -ua * 0.9)), 'L': ((-0.06, -0.02, -ua), (-0.02, -0.26, -ua * 0.95), (-0.02, -0.33, -ua * 0.95))},
            'shield': {'R': ((0.06, 0.02, -ua), (0.06, -0.24, -ua * 1.02), (0.06, -0.31, -ua * 1.02)), 'L': ((-0.06, -0.12, -ua * 0.9), (0.02, -0.34, -ua * 0.7), (0.04, -0.4, -ua * 0.7))},
        }[hold]
        for s, side in ((-1, 'L'), (1, 'R')):
            shoulder = Vector((s * sx, 0, sh_z))
            e, h, tip = (Vector(p) for p in poses[side])
            if side == 'L':
                # poses are written for the right side; mirror x for the left unless it's explicit
                pass
            e = shoulder + Vector((s * abs(e.x) if hold not in ('rifle', 'bow') else (e.x if side == 'R' else e.x - s * 0.0), e.y, e.z))
            hh = shoulder + Vector((h.x * (1 if side == 'R' else 1), h.y, h.z)) if hold in ('rifle', 'bow') else shoulder + Vector((s * h.x if hold != 'fists' and hold != 'daggers' and hold != 'pistols' and hold != 'shield' else (h.x if side == 'R' else h.x), h.y, h.z))
            if hold in ('rifle', 'bow'):
                e = shoulder + Vector(poses[side][0])
                hh = shoulder + Vector(poses[side][1])
                tp = shoulder + Vector(poses[side][2])
            elif hold in ('fists', 'daggers', 'pistols', 'shield'):
                ex, ey, ez = poses[side][0]
                hx, hy, hz = poses[side][1]
                tx, ty, tz = poses[side][2]
                e = shoulder + Vector((ex, ey, ez))
                hh = shoulder + Vector((hx, hy, hz))
                tp = shoulder + Vector((tx, ty, tz))
            else:
                ex, ey, ez = poses[side][0]
                hx, hy, hz = poses[side][1]
                tx, ty, tz = poses[side][2]
                e = shoulder + Vector((s * abs(ex), ey, ez))
                hh = shoulder + Vector((s * abs(hx), hy, hz))
                tp = shoulder + Vector((s * abs(tx), ty, tz))
            J['upper_arm.' + side] = (tuple(shoulder), tuple(e), 'chest')
            J['forearm.' + side] = (tuple(e), tuple(hh), 'upper_arm.' + side)
            J['hand.' + side] = (tuple(hh), tuple(tp), 'forearm.' + side)
        self.J = {k: (Vector(h), Vector(t), p) for k, (h, t, p) in J.items()}
        self.sh_z, self.sx, self.hip = sh_z, sx, hip

        arm = bpy.data.armatures.new(self.cid + 'Rig')
        self.arm_obj = bpy.data.objects.new(self.cid.capitalize(), arm)
        self.scene.collection.objects.link(self.arm_obj)
        bpy.context.view_layer.objects.active = self.arm_obj
        bpy.ops.object.mode_set(mode='EDIT')
        for name, (h, t, par) in self.J.items():
            eb = arm.edit_bones.new(name)
            eb.head, eb.tail, eb.roll = h, t, 0
        for name, (h, t, par) in self.J.items():
            if par:
                arm.edit_bones[name].parent = arm.edit_bones[par]
                arm.edit_bones[name].use_connect = False
        bpy.ops.object.mode_set(mode='OBJECT')
        self.arm = arm
        self.GI = {n: i for i, n in enumerate(self.J)}

    # ---------------------------------------------------------- primitives (rigidly skinned)
    def _finish(self, vs, bone, material, bevel=0.0):
        bm, d = self.bm, self.deform
        vs = list(vs)
        if bevel > 0:
            edges = list({e for v in vs for e in v.link_edges})
            res = bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=2 if bevel >= 0.012 else 1, profile=0.6, affect='EDGES', clamp_overlap=True)
            vs = [v for v in vs if v.is_valid] + list(res.get('verts', []))
        faces = set()
        for v in vs:
            v[d][self.GI[bone]] = 1.0
            faces.update(v.link_faces)
        for f in faces:
            f.material_index = self.mi[material]
        return vs

    def box(self, c, size, bone, material, rot=None, bevel=0.015):
        r = bmesh.ops.create_cube(self.bm, size=1.0)
        m = Matrix.Diagonal((size[0], size[1], size[2], 1))
        if rot is not None:
            m = rot.to_matrix().to_4x4() @ m
        bmesh.ops.transform(self.bm, matrix=Matrix.Translation(Vector(c)) @ m, verts=r['verts'])
        return self._finish(r['verts'], bone, material, bevel)

    def cyl(self, a, b, r1, bone, material, r2=None, seg=10, cap=True):
        seg = seg if seg < 7 else int(round(seg * 1.6))  # polish: rounder (facets below 7 are on purpose)
        a, b = Vector(a), Vector(b)
        d = b - a
        res = bmesh.ops.create_cone(self.bm, cap_ends=cap, cap_tris=False, segments=seg, radius1=r1, radius2=r1 if r2 is None else r2, depth=max(d.length, 1e-4))
        q = d.normalized().to_track_quat('Z', 'Y')
        bmesh.ops.transform(self.bm, matrix=Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4(), verts=res['verts'])
        return self._finish(res['verts'], bone, material)

    def sphere(self, c, r, bone, material, s=(1, 1, 1), seg=10, rings=7):
        seg, rings = int(round(seg * 1.7)), int(round(rings * 1.6))
        res = bmesh.ops.create_uvsphere(self.bm, u_segments=seg, v_segments=rings, radius=r)
        bmesh.ops.transform(self.bm, matrix=Matrix.Translation(Vector(c)) @ Matrix.Diagonal((s[0], s[1], s[2], 1)), verts=res['verts'])
        return self._finish(res['verts'], bone, material)

    def cone(self, a, b, r, bone, material, seg=8):
        return self.cyl(a, b, r, bone, material, r2=0.0, seg=seg)

    def limb(self, bone, r1, r2, material, seg=8):
        h, t, _ = self.J[bone]
        return self.cyl(h, t, r1, bone, material, r2, seg)

    def muzzle(self, name, bone, pos):
        self.muzzles[name] = (bone, Vector(pos))

    # ---------------------------------------------------------- body
    def body(self):
        P, J, b, sp = self.P, self.J, self.b, self.sp
        W, L, hip, t = b['W'], b['L'], self.hip, b['torso']
        outfit = sp['outfit']
        pants = P['second'] if outfit not in ('gi', 'overalls', 'robe') else (P['main'] if outfit == 'gi' else P['second'])
        boots = P['dark'] if outfit not in ('plate', 'heavy_armor', 'armor') else P['metal']
        # legs
        for s, side in ((-1, 'L'), (1, 'R')):
            self.limb('thigh.' + side, 0.1 * L, 0.082 * L, pants)
            self.limb('shin.' + side, 0.078 * L, 0.068 * L, pants)
            kh = J['shin.' + side][0]
            self.sphere(kh + Vector((0, -0.01, 0)), 0.08 * L, 'shin.' + side, P['metal'] if outfit in ('armor', 'plate', 'heavy_armor') else pants, s=(1, 1.05, 1))
            fx = J['foot.' + side][0].x
            self.cyl((fx, 0.01, 0.3), (fx, 0.015, 0.1), 0.085 * L, 'shin.' + side, boots, 0.09 * L)
            self.box((fx, -0.05, 0.055), (0.15 * L, 0.3, 0.11), 'foot.' + side, boots, bevel=0.03)
            self.box((fx, -0.06, 0.008), (0.16 * L, 0.31, 0.02), 'foot.' + side, P['dark'], bevel=0.005)
        # pelvis + torso
        self.box((0, 0.01, hip + 0.05), (0.4 * W, 0.25 * W, 0.17), 'hips', pants, bevel=0.03)
        self.box((0, 0.01, hip + 0.22 * t), (0.38 * W, 0.24 * W, 0.24 * t), 'spine', P['main'], bevel=0.04)
        self.box((0, 0.0, hip + 0.49 * t), (0.48 * W, 0.29 * W, 0.34 * t), 'chest', P['main'], bevel=0.05)
        cz = hip + 0.49 * t
        if outfit in ('armor', 'plate', 'heavy_armor'):
            self.box((0, -0.01, cz - 0.02), (0.5 * W, 0.32 * W, 0.3 * t), 'chest', P['metal'] if outfit != 'armor' else P['second'], bevel=0.04)
            self.box((0, -0.17 * W, cz + 0.02), (0.22 * W, 0.03, 0.14), 'chest', P['accent'] if outfit != 'heavy_armor' else P['dark'], bevel=0.01)
            self.box((0, 0.0, hip + 0.22 * t), (0.4 * W, 0.26 * W, 0.12), 'spine', P['second'], bevel=0.02)
        if outfit == 'vest_tactical':
            self.box((0, -0.005, cz - 0.05), (0.46 * W, 0.31 * W, 0.3 * t), 'chest', P['second'], bevel=0.03)
            for x in (-0.13, 0.0, 0.13):
                self.box((x * W, -0.17 * W, cz - 0.11), (0.1, 0.05, 0.12), 'chest', P['second'], bevel=0.012)
        if outfit == 'vest_open':
            self.box((0, -0.12 * W, cz - 0.02), (0.2 * W, 0.08, 0.32 * t), 'chest', P['skin'], bevel=0.02)  # bare chest in the open vest
        if outfit in ('robe', 'long_coat'):
            # a skirt / coat tails from the waist down to the knees
            top = hip + 0.06
            self.cyl((0, 0.01, top), (0, 0.02, hip * 0.5), 0.23 * W, 'hips', P['main'] if outfit == 'robe' else P['main'], r2=0.3 * W, seg=12)
            self.cyl((0, 0.01, top + 0.01), (0, 0.01, top - 0.05), 0.24 * W, 'hips', P['accent'], seg=12)
        if outfit == 'gi':
            self.box((0, -0.12 * W, cz), (0.06, 0.06, 0.3 * t), 'chest', P['second'], rot=Quaternion((0, 1, 0), 0.35), bevel=0.0)
        if outfit == 'overalls':
            self.box((0, -0.13 * W, cz - 0.04), (0.3 * W, 0.04, 0.26 * t), 'chest', P['second'], bevel=0.02)
            for x in (-0.11, 0.11):
                self.box((x * W, -0.02, cz + 0.12), (0.06, 0.3 * W, 0.03), 'chest', P['second'], bevel=0.0)
        if outfit == 'fur':
            self.cyl((0, 0, cz + 0.12), (0, 0, cz + 0.2), 0.3 * W, 'chest', P['accent'], r2=0.22 * W, seg=12)
        if outfit == 'suit':
            self.box((0, -0.14 * W, cz), (0.12 * W, 0.03, 0.3 * t), 'chest', P['white'], bevel=0.01)
            self.box((0, -0.16 * W, cz + 0.08), (0.06, 0.02, 0.05), 'chest', P['accent'], bevel=0.005)  # bow tie
        if outfit == 'leather':
            for x in (-0.1, 0.1):
                self.box((x * W, -0.15 * W, cz), (0.04, 0.02, 0.32 * t), 'chest', P['dark'], rot=Quaternion((0, 1, 0), 0.4 if x < 0 else -0.4), bevel=0.0)
        if outfit == 'jacket':
            self.box((0, -0.14 * W, cz - 0.02), (0.05, 0.03, 0.32 * t), 'chest', P['accent'], bevel=0.0)  # zip
            self.cyl((0, 0, cz + 0.15), (0, 0, cz + 0.2), 0.2 * W, 'chest', P['second'], seg=10)  # collar
        if outfit == 'tunic':
            self.box((0, -0.005, cz - 0.07), (0.47 * W, 0.3 * W, 0.12), 'chest', P['second'], bevel=0.02)
        # neck + arms
        nk = J['neck']
        self.cyl(nk[0] - Vector((0, 0, 0.02)), nk[1], 0.07, 'neck', P['skin'])
        sleeve = P['main']
        for side in ('L', 'R'):
            self.sphere(J['upper_arm.' + side][0], 0.1 * L, 'upper_arm.' + side, sleeve)
            self.limb('upper_arm.' + side, 0.075 * L, 0.065 * L, sleeve)
            self.sphere(J['forearm.' + side][0], 0.067 * L, 'forearm.' + side, sleeve)
            self.limb('forearm.' + side, 0.062 * L, 0.052 * L, sleeve)
            h, tt, _ = J['forearm.' + side]
            glove = P['dark'] if outfit not in ('gi', 'robe') else P['skin']
            if self.sp['weapon'] == 'fists':
                glove = P['white']
            self.cyl(h.lerp(tt, 0.62), tt, 0.058 * L, 'forearm.' + side, glove if outfit != 'robe' else sleeve, 0.052 * L, seg=8)
            hh, ht, _ = J['hand.' + side]
            self.sphere(hh.lerp(ht, 0.4), 0.056 * L * (1.25 if self.sp['weapon'] == 'fists' else 1), 'hand.' + side, glove, s=(1, 1.25, 0.85))

    def hood(self, c, r, col, peak=False):
        """A hood around the head, pushed back so the face pokes out of the opening."""
        self.sphere(c + Vector((0, 0.075, 0.025)), r * 1.24, 'head', col, s=(1.04, 1.06, 1.06), seg=12, rings=8)
        if peak:
            self.cone(c + Vector((0, 0.0, r * 1.0)), c + Vector((0, -r * 0.55, r * 1.35)), r * 0.45, 'head', col, seg=8)
        # the hood drapes onto the shoulders
        self.cyl(c + Vector((0, 0.05, -r * 0.75)), c + Vector((0, 0.06, -r * 1.35)), r * 1.15, 'head', col, r2=r * 1.45, seg=12)

    # ---------------------------------------------------------- head
    def head(self):
        P, J, b, sp = self.P, self.J, self.b, self.sp
        hs = b['head']
        h0 = J['head'][0]
        c = h0 + Vector((0, -0.005, 0.12 * hs))
        r = 0.14 * hs
        style = sp['head']
        face = style not in ('heavy_helmet', 'plague_mask', 'skull_hood')
        self.sphere(c, r, 'head', P['skin'] if style != 'skull_hood' else P['white'], s=(0.95, 1.0, 1.08), seg=12, rings=8)
        def eyes(col=None, z=0.0, size=1.0, glow=False):
            for x in (-0.05, 0.05):
                self.sphere(c + Vector((x * hs, -r * 0.93, 0.01 * hs + z)), 0.024 * hs * size, 'head', P['glow'] if glow else (col or P['eye']), s=(1, 0.6, 1.3))
        if face and style not in ('visor_helmet', 'assassin_hood', 'boonie', 'top_hat', 'ice_hood', 'ranger_hood', 'chrono_hood', 'bear_hood', 'paladin_helm'):
            eyes()
        # brows + hair cap for open faces
        top = c + Vector((0, 0, r * 0.9))
        if style == 'visor_helmet':
            self.sphere(c + Vector((0, 0.01, 0.025)), r * 1.12, 'head', P['main'], s=(1, 1.05, 0.95), seg=12, rings=8)
            self.box(c + Vector((0, -r * 1.02, 0.01)), (r * 1.6, 0.05, r * 0.5), 'head', P['glow'], bevel=0.02)
            for x in (-1, 1):
                self.cyl(c + Vector((x * r * 1.05, 0, 0)), c + Vector((x * r * 1.2, 0, 0)), 0.045, 'head', P['metal'], seg=8)
        elif style == 'bandana':
            self.sphere(c + Vector((0, 0.01, 0.05)), r * 1.02, 'head', P['main'], s=(1, 1, 0.75), seg=12, rings=6)
            self.box(c + Vector((0, r * 0.95, 0.03)), (0.06, 0.05, 0.12), 'head', P['main'], rot=Quaternion((1, 0, 0), 0.4))
            self.box(c + Vector((0, -r * 0.75, -0.08 * hs)), (r * 1.1, 0.06, 0.06), 'head', P['skin'], bevel=0.02)  # jaw
        elif style == 'witch_hat':
            self.cyl(c + Vector((0, 0, r * 0.55)), c + Vector((0, 0, r * 0.65)), r * 2.0, 'head', P['second'], seg=14)
            self.cone(c + Vector((0, 0, r * 0.6)), c + Vector((0, 0.08, r * 2.6)), r * 0.95, 'head', P['second'], seg=12)
            self.cyl(c + Vector((0, 0, r * 0.62)), c + Vector((0, 0, r * 0.78)), r * 1.0, 'head', P['accent'], seg=12)
            for x in (-1, 1):
                self.box(c + Vector((x * r * 0.85, 0.02, -r * 0.4)), (0.05, 0.1, 0.24), 'head', P['hair'], bevel=0.02)
        elif style == 'ice_hood':
            self.hood(c, r, P['main'])
            eyes()
            for i, x in enumerate((-0.07, 0, 0.07)):
                self.cone(c + Vector((x, -r * 0.9, r * 0.75)), c + Vector((x * 1.3, -r * 0.95, r * (1.35 if i == 1 else 1.15))), 0.03, 'head', P['glow'], seg=5)
        elif style == 'ranger_hood':
            self.hood(c, r, P['main'])
            eyes()
            self.cone(c + Vector((0, r * 1.0, r * 0.55)), c + Vector((0, r * 2.2, -r * 0.4)), r * 0.5, 'head', P['main'], seg=8)
            self.cone(c + Vector((0, r * 0.8, r * 0.5)), c + Vector((0, r * 2.1, -r * 0.3)), r * 0.55, 'head', P['main'], seg=8)
        elif style == 'goggles_cap':
            self.sphere(c + Vector((0, 0.0, 0.05)), r * 1.04, 'head', P['second'], s=(1, 1, 0.72), seg=12, rings=6)
            self.box(c + Vector((0, -r * 1.05, 0.06)), (r * 1.2, 0.08, 0.05), 'head', P['second'], bevel=0.01)  # cap peak
            for x in (-0.055, 0.055):
                self.cyl(c + Vector((x * hs, -r * 0.92, r * 0.42)), c + Vector((x * hs, -r * 1.12, r * 0.42)), 0.045 * hs, 'head', P['metal'], seg=10)
                self.cyl(c + Vector((x * hs, -r * 1.1, r * 0.42)), c + Vector((x * hs, -r * 1.14, r * 0.42)), 0.036 * hs, 'head', P['glow'], seg=10)
            for x in (-1, 1):
                self.cone(c + Vector((x * r * 0.9, 0, 0)), c + Vector((x * r * 1.6, 0.02, 0.06)), 0.04, 'head', P['skin'], seg=6)  # goblin ears
        elif style == 'headband':
            self.sphere(c + Vector((0, 0.01, 0.05)), r * 1.02, 'head', P['hair'], s=(1, 1, 0.72), seg=12, rings=6)
            self.cyl(c + Vector((0, 0, r * 0.25)), c + Vector((0, 0, r * 0.45)), r * 1.03, 'head', P['white'], seg=12)
            self.sphere(c + Vector((0, 0.02, r * 1.0)), 0.05, 'head', P['hair'])  # topknot
            for x in (-0.03, 0.03):
                self.box(c + Vector((x, r * 1.1, r * 0.25)), (0.03, 0.14, 0.03), 'head', P['white'], rot=Quaternion((1, 0, 0), -0.5), bevel=0.0)
        elif style == 'skull_hood':
            for x in (-0.05, 0.05):
                self.sphere(c + Vector((x, -r * 0.9, 0.02)), 0.034, 'head', P['dark'], s=(1, 0.45, 1.2))
                self.sphere(c + Vector((x, -r * 0.97, 0.02)), 0.016, 'head', P['glow'])
            self.box(c + Vector((0, -r * 0.86, -0.075)), (0.08, 0.04, 0.03), 'head', P['dark'], bevel=0.0)
            self.hood(c, r, P['main'], peak=True)
        elif style == 'heavy_helmet':
            self.box(c + Vector((0, 0, 0.02)), (r * 2.1, r * 2.1, r * 2.2), 'head', P['metal'], bevel=0.05)
            self.box(c + Vector((0, -r * 1.06, 0.02)), (r * 1.5, 0.03, 0.04), 'head', P['glow'], bevel=0.0)
            self.box(c + Vector((0, -r * 0.95, -0.07)), (r * 1.2, 0.06, 0.08), 'head', P['dark'], bevel=0.01)
            self.box(c + Vector((0, 0, r * 1.15)), (0.05, r * 1.8, 0.05), 'head', P['accent'], bevel=0.0)
        elif style == 'assassin_hood':
            self.sphere(c + Vector((0, -r * 0.35, -0.045)), r * 0.78, 'head', P['dark'], s=(1.15, 0.95, 0.62), seg=12, rings=6)  # face mask
            for x in (-0.045, 0.045):
                self.box(c + Vector((x, -r * 0.97, 0.035)), (0.045, 0.02, 0.014), 'head', P['glow'], bevel=0.0)
            self.hood(c, r, P['main'], peak=True)
        elif style == 'paladin_helm':
            self.sphere(c + Vector((0, 0.0, 0.02)), r * 1.15, 'head', P['gold'], s=(1, 1.05, 1.0), seg=12, rings=8)
            self.box(c + Vector((0, -r * 0.95, -0.02)), (r * 1.1, 0.05, r * 0.7), 'head', P['skin'], bevel=0.02)
            eyes(z=0.0)
            self.box(c + Vector((0, -r * 1.05, -0.01)), (0.025, 0.03, r * 0.9), 'head', P['gold'], bevel=0.0)  # nose guard
            self.box(c + Vector((0, 0.0, r * 1.25)), (0.04, r * 1.6, 0.12), 'head', P['accent'], bevel=0.02)  # crest
            for x in (-1, 1):
                self.box(c + Vector((x * r * 1.15, 0.03, r * 0.4)), (0.02, 0.12, 0.2), 'head', P['white'], rot=Quaternion((0, 1, 0), x * 0.3), bevel=0.0)  # wings
        elif style == 'boonie':
            self.sphere(c + Vector((0, -0.06, -0.07)), r * 0.75, 'head', P['accent'] if False else self.mat('tan', 0xc9b48a), s=(1.15, 0.9, 0.62), seg=12, rings=6)
            self.box(c + Vector((0, -r * 0.86, 0.03)), (r * 1.9, 0.05, 0.06), 'head', P['dark'], bevel=0.01)
            for x in (-0.055, 0.055):
                self.cyl(c + Vector((x, -r * 0.96, 0.03)), c + Vector((x, -r * 1.12, 0.03)), 0.034, 'head', P['glow'], seg=10)
            self.cyl(c + Vector((0, 0, r * 0.55)), c + Vector((0, 0, r * 1.5)), r * 1.07, 'head', P['main'], r2=r * 0.93, seg=12)
            self.cyl(c + Vector((0, 0, r * 0.6)), c + Vector((0, 0, r * 0.75)), r * 2.05, 'head', P['main'], seg=14)
            self.cyl(c + Vector((0, 0, r * 0.75)), c + Vector((0, 0, r * 0.95)), r * 1.1, 'head', P['second'], seg=12)
        elif style == 'plague_mask':
            self.sphere(c, r * 1.08, 'head', P['leather'], s=(1, 1, 1.05), seg=12, rings=8)
            self.cone(c + Vector((0, -r * 0.8, -0.02)), c + Vector((0, -r * 2.6, -0.12)), r * 0.42, 'head', self.mat('bone', 0xe6dcc0), seg=8)
            for x in (-0.055, 0.055):
                self.cyl(c + Vector((x, -r * 0.92, 0.04)), c + Vector((x, -r * 1.1, 0.04)), 0.038, 'head', P['glow'], seg=10)
            self.cyl(c + Vector((0, 0, r * 0.7)), c + Vector((0, 0, r * 0.82)), r * 2.3, 'head', P['second'], seg=14)
            self.cyl(c + Vector((0, 0, r * 0.8)), c + Vector((0, 0, r * 1.7)), r * 1.0, 'head', P['second'], r2=r * 0.9, seg=12)
        elif style == 'chrono_hood':
            self.hood(c, r, P['main'])
            eyes(glow=True)
        elif style == 'bear_hood':
            self.hood(c, r * 1.06, P['main'])
            eyes()
            self.sphere(c + Vector((0, -r * 1.05, r * 0.85)), r * 0.45, 'head', P['main'], s=(1, 1.2, 0.8))  # bear snout on top
            self.sphere(c + Vector((0, -r * 1.42, r * 0.88)), r * 0.13, 'head', P['dark'])
            for x in (-1, 1):
                self.sphere(c + Vector((x * r * 0.85, 0.02, r * 1.1)), r * 0.3, 'head', P['main'], s=(1, 0.6, 1))
                self.box(c + Vector((x * r * 0.5, -r * 1.25, r * 0.55)), (0.02, 0.04, 0.05), 'head', P['white'], bevel=0.0)  # fangs
            self.box(c + Vector((0, -r * 0.9, -0.08)), (r * 0.9, 0.05, 0.08), 'head', P['hair'], bevel=0.02)  # beard
        elif style == 'storm_hair':
            for i in range(7):
                a = (i / 7) * math.pi * 2
                self.cone(c + Vector((math.cos(a) * r * 0.5, math.sin(a) * r * 0.5 + 0.03, r * 0.55)),
                          c + Vector((math.cos(a) * r * 1.2, math.sin(a) * r * 1.0 + 0.08, r * 1.6)), 0.07, 'head', P['hair'], seg=5)
            self.sphere(c + Vector((0, 0.01, 0.05)), r * 1.02, 'head', P['hair'], s=(1, 1, 0.75), seg=12, rings=6)
            for x in (-1, 1):
                self.cyl(c + Vector((x * r * 0.95, 0, 0)), c + Vector((x * r * 1.18, 0, 0)), 0.06, 'head', P['second'], seg=10)  # headphones
            self.cyl(c + Vector((-r * 1.1, 0, 0)), c + Vector((-r * 1.1, 0, r * 1.05)), 0.012, 'head', P['second'], seg=4)
        elif style == 'top_hat':
            eyes()
            self.cyl(c + Vector((0, 0, r * 0.62)), c + Vector((0, 0, r * 0.72)), r * 1.55, 'head', P['second'], seg=14)
            self.cyl(c + Vector((0, 0, r * 0.7)), c + Vector((0, 0, r * 2.2)), r * 0.95, 'head', P['second'], seg=12)
            self.cyl(c + Vector((0, 0, r * 0.72)), c + Vector((0, 0, r * 0.95)), r * 0.97, 'head', P['main'], seg=12)
            self.cyl(c + Vector((0.05, -r * 0.95, 0.03)), c + Vector((0.05, -r * 1.0, 0.03)), 0.034, 'head', P['gold'], seg=10)  # monocle
            self.box(c + Vector((0, -r * 0.92, -0.06)), (0.09, 0.02, 0.025), 'head', P['hair'], bevel=0.0)  # moustache
        # hair at the back for open faces
        if style in ('bandana', 'headband', 'top_hat', 'paladin_helm'):
            pass

    # ---------------------------------------------------------- extras
    def extras(self):
        P, J, b = self.P, self.J, self.b
        W, hip, t = b['W'], self.hip, b['torso']
        cz = hip + 0.49 * t
        for ex in self.sp['extras']:
            if ex == 'belt':
                self.box((0, 0.01, hip + 0.11), (0.43 * W, 0.27 * W, 0.06), 'hips', P['leather'], bevel=0.01)
                self.box((0, -0.14 * W, hip + 0.11), (0.07, 0.02, 0.05), 'hips', P['gold'], bevel=0.005)
            elif ex == 'shoulders':
                for s in (-1, 1):
                    self.sphere(J['upper_arm.' + ('L' if s < 0 else 'R')][0] + Vector((0, 0, 0.04)), 0.12, 'chest', P['second'], s=(1.1, 1.0, 0.7))
            elif ex in ('shoulders_big', 'shoulders_gold', 'shoulders_ice'):
                col = {'shoulders_big': P['metal'], 'shoulders_gold': P['gold'], 'shoulders_ice': P['glow']}[ex]
                for s in (-1, 1):
                    sh = J['upper_arm.' + ('L' if s < 0 else 'R')][0]
                    if ex == 'shoulders_ice':
                        self.cone(sh + Vector((0, 0, 0.05)), sh + Vector((s * 0.08, 0, 0.25)), 0.06, 'chest', col, seg=5)
                    else:
                        self.sphere(sh + Vector((s * 0.02, 0, 0.05)), 0.16 if ex == 'shoulders_big' else 0.14, 'chest', col, s=(1.15, 1.05, 0.75))
            elif ex in ('backpack', 'backpack_small'):
                big = ex == 'backpack'
                self.box((0, 0.21 * W, cz - 0.05), (0.34 * W if big else 0.26, 0.14, 0.34 if big else 0.24), 'chest', P['second'], bevel=0.04)
                if big:
                    self.cyl((-0.2, 0.22 * W, cz + 0.16), (0.2, 0.22 * W, cz + 0.16), 0.065, 'chest', self.mat('tan', 0xc9b48a), seg=10)
                else:
                    self.box((0, 0.29 * W, cz - 0.05), (0.18, 0.03, 0.06), 'chest', P['glow'], bevel=0.0)
            elif ex == 'grenades':
                for x in (-0.19, 0.19):
                    self.sphere((x * W, -0.16 * W, cz + 0.05), 0.045, 'chest', P['main'], seg=8, rings=5)
            elif ex in ('cape', 'cape_short', 'fur_cape'):
                short = ex == 'cape_short'
                col = P['second'] if ex != 'fur_cape' else P['accent']
                top = cz + 0.15
                bot = hip * (0.7 if short else 0.42)
                self.box((0, 0.17 * W, (top + bot) / 2), (0.46 * W, 0.04, top - bot), 'chest', col, rot=Quaternion((1, 0, 0), -0.08), bevel=0.01)
            elif ex == 'quiver':
                self.cyl((0.12, 0.2, cz - 0.2), (-0.1, 0.2, cz + 0.25), 0.07, 'chest', P['leather'], seg=10)
                for i in range(3):
                    self.cyl((-0.1 + i * 0.03, 0.2, cz + 0.22), (-0.13 + i * 0.03, 0.2, cz + 0.36), 0.012, 'chest', P['white'], seg=4)
            elif ex == 'tank_pack':
                for x in (-0.08, 0.08):
                    self.cyl((x, 0.2, cz - 0.15), (x, 0.2, cz + 0.2), 0.08, 'chest', P['metal'], seg=10)
                self.cyl((0, 0.28, cz + 0.2), (0, 0.28, cz + 0.32), 0.02, 'chest', P['glow'], seg=6)
            elif ex == 'wrench':
                self.box((0.24 * W, -0.04, hip + 0.02), (0.04, 0.03, 0.26), 'hips', P['metal'], bevel=0.005)
            elif ex == 'sash':
                self.box((0, 0.01, hip + 0.11), (0.42 * W, 0.27 * W, 0.08), 'hips', P['second'], bevel=0.01)
                self.box((0.12, -0.14, hip - 0.02), (0.06, 0.03, 0.2), 'hips', P['second'], bevel=0.0)
            elif ex == 'bones':
                for x in (-0.12, 0.0, 0.12):
                    self.sphere((x, -0.15, hip + 0.04), 0.045, 'hips', P['white'], seg=8, rings=5)
            elif ex == 'ammo_pack':
                self.box((0, 0.22 * W, cz - 0.05), (0.36 * W, 0.16, 0.34), 'chest', P['second'], bevel=0.03)
                self.cyl((0.18 * W, 0.22 * W, cz - 0.1), (0.3 * W, 0.0, cz - 0.2), 0.03, 'chest', P['accent'], seg=6)  # ammo belt
            elif ex == 'tabard':
                self.box((0, -0.16 * W, hip - 0.05), (0.22 * W, 0.03, 0.42), 'hips', P['white'], bevel=0.01)
                self.box((0, -0.18 * W, hip + 0.02), (0.08, 0.01, 0.08), 'hips', P['gold'], bevel=0.0)
            elif ex == 'scarf_long':
                self.cyl((0, 0, cz + 0.14), (0, 0, cz + 0.22), 0.14, 'chest', P['accent'], r2=0.12, seg=12)
                self.box((0.06, 0.16, cz - 0.05), (0.08, 0.03, 0.4), 'chest', P['accent'], rot=Quaternion((1, 0, 0), -0.2), bevel=0.0)
            elif ex == 'knife_belt':
                for x in (-0.16, -0.08, 0.08, 0.16):
                    self.box((x * W, -0.15 * W, hip + 0.04), (0.02, 0.02, 0.12), 'hips', P['metal'], bevel=0.0)
            elif ex == 'flask_belt':
                for x in (-0.15, 0.15):
                    self.sphere((x * W, -0.14 * W, hip + 0.03), 0.05, 'hips', P['glow'], seg=8, rings=5)
            elif ex == 'halo':
                hz = self.J['head'][0].z + 0.17
                for i in range(14):
                    a = i / 14 * math.pi * 2
                    self.sphere((math.cos(a) * 0.24, 0.2, hz + math.sin(a) * 0.24), 0.028 if i % 2 else 0.04, 'head', P['glow'] if i % 2 else P['gold'], seg=6, rings=4)
            elif ex == 'coil_pack':
                self.box((0, 0.2 * W, cz - 0.05), (0.22, 0.12, 0.26), 'chest', P['second'], bevel=0.03)
                for i in range(3):
                    self.cyl((-0.06 + i * 0.06, 0.26 * W, cz + 0.08), (-0.06 + i * 0.06, 0.26 * W, cz + 0.22), 0.015, 'chest', P['glow'], seg=5)
            elif ex == 'cards':
                for i in range(3):
                    self.box((0.18 * W - i * 0.02, -0.14 * W, hip + 0.03), (0.06, 0.01, 0.09), 'hips', P['white'], rot=Quaternion((0, 1, 0), 0.2 * i), bevel=0.0)
            elif ex == 'wristbands':
                for side in ('L', 'R'):
                    h, tt, _ = self.J['forearm.' + side]
                    self.cyl(h.lerp(tt, 0.55), h.lerp(tt, 0.8), 0.07, 'forearm.' + side, P['accent'], seg=8)

    # ---------------------------------------------------------- weapons (in the hands)
    def weapon(self):
        P, J = self.P, self.J
        kind = self.sp['weapon']
        hR = J['hand.R'][0].lerp(J['hand.R'][1], 0.4)
        hL = J['hand.L'][0].lerp(J['hand.L'][1], 0.4)
        fwd = Vector((0, -1, 0))
        if kind == 'pistols':
            for side, h in (('R', hR), ('L', hL)):
                bone = 'hand.' + side
                self.box(h + Vector((0, 0.0, -0.06)), (0.05, 0.07, 0.12), bone, P['dark'], rot=Quaternion((1, 0, 0), 0.25), bevel=0.01)
                self.box(h + Vector((0, -0.1, 0.02)), (0.06, 0.26, 0.08), bone, P['metal'], bevel=0.012)
                self.box(h + Vector((0, -0.1, 0.065)), (0.03, 0.2, 0.015), bone, P['glow'], bevel=0.0)
                self.cyl(h + Vector((0, -0.22, 0.02)), h + Vector((0, -0.3, 0.02)), 0.025, bone, P['dark'], seg=8)
                self.muzzle('Muzzle' if side == 'R' else 'MuzzleL', bone, h + Vector((0, -0.32, 0.02)))
        elif kind == 'club':
            self.cyl(hR + Vector((0, 0, -0.12)), hR + Vector((0, -0.06, 0.25)), 0.035, 'hand.R', P['wood'], seg=8)
            self.cyl(hR + Vector((0, -0.06, 0.25)), hR + Vector((0, -0.16, 0.75)), 0.08, 'hand.R', P['wood'], r2=0.13, seg=10)
            for i in range(6):
                a = i / 6 * math.pi * 2
                base = hR + Vector((math.cos(a) * 0.1, -0.13 + math.sin(a) * 0.1, 0.62))
                self.cone(base, base + Vector((math.cos(a) * 0.09, math.sin(a) * 0.09, 0.02)), 0.025, 'hand.R', P['metal'], seg=5)
            self.cyl(hR + Vector((0, -0.04, 0.12)), hR + Vector((0, -0.05, 0.2)), 0.045, 'hand.R', P['accent'], seg=8)  # grip tape
            self.muzzle('Muzzle', 'hand.R', hR + Vector((0, -0.16, 0.78)))
        elif kind in ('fire_staff', 'ice_staff', 'skull_staff', 'hourglass_staff', 'lightning_rod'):
            bot, top = hR + Vector((0, 0.04, -0.85)), hR + Vector((0, -0.04, 0.75))
            shaft = P['wood'] if kind in ('fire_staff', 'skull_staff') else P['metal']
            self.cyl(bot, top, 0.028, 'hand.R', shaft, seg=8)
            tip = top + Vector((0, 0, 0.12))
            if kind == 'fire_staff':
                for i in range(3):
                    a = i / 3 * math.pi * 2
                    self.cone(top, top + Vector((math.cos(a) * 0.09, math.sin(a) * 0.09, 0.2)), 0.025, 'hand.R', P['gold'], seg=5)
                self.sphere(tip, 0.085, 'hand.R', P['glow'], seg=10, rings=7)
            elif kind == 'ice_staff':
                for i, (dx, dz, rr) in enumerate(((0, 0.24, 0.06), (0.06, 0.14, 0.04), (-0.06, 0.15, 0.045))):
                    self.cone(top + Vector((dx * 0.3, 0, 0)), top + Vector((dx, 0, dz)), rr, 'hand.R', P['glow'], seg=5)
                self.sphere(top, 0.045, 'hand.R', P['white'])
                tip = top + Vector((0, 0, 0.2))
            elif kind == 'skull_staff':
                self.sphere(tip, 0.09, 'hand.R', P['white'], s=(1, 1.1, 1), seg=10, rings=7)
                for x in (-0.03, 0.03):
                    self.sphere(tip + Vector((x, -0.08, 0.01)), 0.02, 'hand.R', P['glow'])
                for x in (-1, 1):
                    self.cone(top, top + Vector((x * 0.14, 0, 0.26)), 0.02, 'hand.R', P['dark'], seg=5)
            elif kind == 'hourglass_staff':
                self.cyl(top + Vector((0, 0, 0.02)), top + Vector((0, 0, 0.05)), 0.09, 'hand.R', P['gold'], seg=10)
                self.cone(top + Vector((0, 0, 0.06)), top + Vector((0, 0, 0.16)), 0.07, 'hand.R', P['glow'], seg=8)
                self.cone(top + Vector((0, 0, 0.26)), top + Vector((0, 0, 0.16)), 0.07, 'hand.R', P['glow'], seg=8)
                self.cyl(top + Vector((0, 0, 0.26)), top + Vector((0, 0, 0.29)), 0.09, 'hand.R', P['gold'], seg=10)
                self.cyl(top + Vector((0, 0.0, 0.16)), top + Vector((0, 0.02, 0.16)), 0.17, 'hand.R', P['gold'], seg=16, cap=False)
                tip = top + Vector((0, 0, 0.18))
            elif kind == 'lightning_rod':
                for i in range(4):
                    self.cyl(top + Vector((0, 0, -0.1 - i * 0.06)), top + Vector((0, 0, -0.08 - i * 0.06)), 0.05, 'hand.R', P['accent'], seg=8)
                self.cone(top, top + Vector((0, 0, 0.18)), 0.04, 'hand.R', P['metal'], seg=6)
                self.sphere(top + Vector((0, 0, 0.2)), 0.05, 'hand.R', P['glow'])
                tip = top + Vector((0, 0, 0.22))
            self.muzzle('Muzzle', 'hand.R', tip)
        elif kind == 'bow':
            # vertical bow in the left hand, arrow nocked, string to the right hand
            pts = []
            for i in range(9):
                a = (i / 8 - 0.5) * 2.0
                pts.append(hL + Vector((0, -0.12 * math.cos(a * 0.8) + 0.1, 0.5 * math.sin(a * 0.9))))
            for a, b2 in zip(pts, pts[1:]):
                self.cyl(a, b2, 0.022, 'hand.L', P['wood'], seg=6)
            self.cyl(pts[0], pts[-1], 0.005, 'hand.L', P['white'], seg=4)
            self.cyl(hL + Vector((0, 0.32, 0.0)), hL + Vector((0, -0.12, 0.0)), 0.01, 'hand.L', P['wood'], seg=4)  # arrow shaft
            self.cone(hL + Vector((0, -0.12, 0.0)), hL + Vector((0, -0.2, 0.0)), 0.025, 'hand.L', P['metal'], seg=4)
            self.muzzle('Muzzle', 'hand.L', hL + Vector((0, -0.2, 0.0)))
        elif kind == 'launcher':
            self.box(hR + Vector((0, 0.02, -0.07)), (0.05, 0.06, 0.12), 'hand.R', P['wood'], rot=Quaternion((1, 0, 0), 0.25), bevel=0.01)
            self.cyl(hR + Vector((0, 0.06, 0.03)), hR + Vector((0, -0.34, 0.06)), 0.07, 'hand.R', P['metal'], r2=0.08, seg=10)
            self.cyl(hR + Vector((0, -0.34, 0.06)), hR + Vector((0, -0.4, 0.065)), 0.095, 'hand.R', P['accent'], seg=10)
            self.cyl(hR + Vector((0, -0.08, 0.11)), hR + Vector((0, -0.2, 0.12)), 0.03, 'hand.R', P['glow'], seg=8)
            self.muzzle('Muzzle', 'hand.R', hR + Vector((0, -0.42, 0.065)))
        elif kind == 'fists':
            for side, h in (('R', hR), ('L', hL)):
                self.box(h + Vector((0, -0.04, 0.0)), (0.13, 0.08, 0.1), 'hand.' + side, P['metal'], bevel=0.02)
                self.box(h + Vector((0, -0.085, 0.0)), (0.12, 0.02, 0.07), 'hand.' + side, P['glow'], bevel=0.0)
            self.muzzle('Muzzle', 'hand.R', hR + Vector((0, -0.12, 0.0)))
            self.muzzle('MuzzleL', 'hand.L', hL + Vector((0, -0.12, 0.0)))
        elif kind == 'minigun':
            body = hR + Vector((-0.08, -0.25, 0.04))
            self.box(body, (0.2, 0.36, 0.2), 'hand.R', P['metal'], bevel=0.03)
            self.box(body + Vector((0, 0.05, -0.15)), (0.14, 0.18, 0.12), 'hand.R', P['accent'], bevel=0.02)  # ammo box
            for i in range(6):
                a = i / 6 * math.pi * 2
                o = Vector((math.cos(a) * 0.055, 0, math.sin(a) * 0.055))
                self.cyl(body + Vector((0, -0.18, 0)) + o, body + Vector((0, -0.78, 0)) + o, 0.02, 'hand.R', P['dark'], seg=6)
            for y in (-0.3, -0.72):
                self.cyl(body + Vector((0, y, 0)), body + Vector((0, y - 0.03, 0)), 0.09, 'hand.R', P['metal'], seg=10)
            self.box(body + Vector((0, 0.06, 0.15)), (0.05, 0.24, 0.05), 'hand.R', P['dark'], bevel=0.01)  # handle
            self.muzzle('Muzzle', 'hand.R', body + Vector((0, -0.8, 0)))
        elif kind == 'daggers':
            for side, h in (('R', hR), ('L', hL)):
                bone = 'hand.' + side
                self.box(h + Vector((0, 0.0, -0.02)), (0.04, 0.04, 0.1), bone, P['leather'], bevel=0.005)
                self.box(h + Vector((0, -0.02, 0.04)), (0.1, 0.03, 0.025), bone, P['gold'], bevel=0.0)
                self.cone(h + Vector((0, -0.03, 0.05)), h + Vector((0, -0.2, 0.3)), 0.035, bone, P['metal'], seg=4)
            self.muzzle('Muzzle', 'hand.R', hR + Vector((0, -0.12, 0.2)))
            self.muzzle('MuzzleL', 'hand.L', hL + Vector((0, -0.12, 0.2)))
        elif kind == 'hammer_shield':
            self.cyl(hR + Vector((0, 0.03, -0.18)), hR + Vector((0, -0.05, 0.55)), 0.03, 'hand.R', P['wood'], seg=8)
            head = hR + Vector((0, -0.06, 0.62))
            self.box(head, (0.34, 0.18, 0.18), 'hand.R', P['gold'], bevel=0.03)
            for x in (-1, 1):
                self.box(head + Vector((x * 0.19, 0, 0)), (0.04, 0.2, 0.2), 'hand.R', P['white'], bevel=0.01)
            self.sphere(head + Vector((0, -0.1, 0)), 0.04, 'hand.R', P['glow'])
            # round shield on the left forearm
            fl = J['forearm.L'][0].lerp(J['forearm.L'][1], 0.55)
            self.cyl(fl + Vector((-0.08, 0, 0)), fl + Vector((-0.13, 0, 0)), 0.27, 'forearm.L', P['gold'], seg=16)
            self.cyl(fl + Vector((-0.13, 0, 0)), fl + Vector((-0.15, 0, 0)), 0.2, 'forearm.L', P['white'], seg=16)
            self.sphere(fl + Vector((-0.16, 0, 0)), 0.07, 'forearm.L', P['glow'], s=(0.5, 1, 1))
            self.muzzle('Muzzle', 'hand.R', head)
        elif kind == 'rifle':
            RY = hR.z + 0.03
            x = hR.x - 0.05
            y0 = hR.y + 0.1
            self.box((x, y0 + 0.12, RY - 0.03), (0.05, 0.22, 0.1), 'hand.R', P['main'], bevel=0.012)
            self.box((x, y0 - 0.04, RY - 0.04), (0.045, 0.12, 0.07), 'hand.R', P['main'], bevel=0.01)
            self.box((x, y0 - 0.23, RY), (0.06, 0.3, 0.07), 'hand.R', P['metal'], bevel=0.01)
            self.box((x, y0 - 0.2, RY - 0.08), (0.04, 0.07, 0.11), 'hand.R', P['metal'], bevel=0.005)
            self.box((x, y0 - 0.46, RY - 0.01), (0.055, 0.2, 0.06), 'hand.R', P['main'], bevel=0.01)
            self.cyl((x, y0 - 0.36, RY + 0.005), (x, y0 - 1.0, RY + 0.005), 0.018, 'hand.R', P['metal'], seg=8)
            self.cyl((x, y0 - 0.94, RY + 0.005), (x, y0 - 1.16, RY + 0.005), 0.032, 'hand.R', P['metal'], seg=8)
            self.cyl((x, y0 - 0.1, RY + 0.08), (x, y0 - 0.38, RY + 0.08), 0.03, 'hand.R', P['metal'], seg=10)
            self.cyl((x, y0 - 0.37, RY + 0.08), (x, y0 - 0.43, RY + 0.08), 0.042, 'hand.R', P['metal'], r2=0.045, seg=10)
            self.cyl((x, y0 - 0.43, RY + 0.08), (x, y0 - 0.435, RY + 0.08), 0.04, 'hand.R', P['glow'], seg=10)
            self.muzzle('Muzzle', 'hand.R', (x, y0 - 1.18, RY + 0.005))
        elif kind == 'flask':
            self.sphere(hR + Vector((0, -0.04, 0.09)), 0.075, 'hand.R', P['glow'], seg=10, rings=7)
            self.cyl(hR + Vector((0, -0.04, 0.15)), hR + Vector((0, -0.04, 0.24)), 0.025, 'hand.R', self.mat('glass', 0xd8e8d0, 0.2), seg=8)
            self.cyl(hR + Vector((0, -0.04, 0.24)), hR + Vector((0, -0.04, 0.27)), 0.03, 'hand.R', P['leather'], seg=8)
            self.muzzle('Muzzle', 'hand.R', hR + Vector((0, -0.04, 0.12)))
        elif kind == 'spear':
            self.cyl(hR + Vector((0, 0.5, -0.35)), hR + Vector((0, -0.7, 0.55)), 0.025, 'hand.R', P['wood'], seg=8)
            tip0 = hR + Vector((0, -0.7, 0.55))
            d = (Vector((0, -1.2, 0.9))).normalized()
            self.cone(tip0, tip0 + d * 0.28, 0.06, 'hand.R', P['metal'], seg=4)
            self.cyl(tip0 - d * 0.05, tip0, 0.04, 'hand.R', P['leather'], seg=6)
            for s in (-1, 1):
                self.box(tip0 - d * 0.08 + Vector((s * 0.04, 0, 0)), (0.02, 0.02, 0.1), 'hand.R', P['accent'], bevel=0.0)  # feathers
            self.muzzle('Muzzle', 'hand.R', tip0 + d * 0.3)
        elif kind == 'coin':
            self.cyl(hR + Vector((0.0, -0.06, 0.08)), hR + Vector((0.0, -0.06, 0.1)), 0.07, 'hand.R', P['gold'], seg=14)
            self.cyl(hR + Vector((0.0, -0.06, 0.1)), hR + Vector((0.0, -0.06, 0.105)), 0.05, 'hand.R', P['glow'], seg=14)
            self.muzzle('Muzzle', 'hand.R', hR + Vector((0, -0.08, 0.1)))

    # ---------------------------------------------------------- finish mesh + muzzles
    def finish_mesh(self):
        mesh = bpy.data.meshes.new(self.cid + 'Mesh')
        self.bm.to_mesh(mesh)
        self.bm.free()
        for m in self.mats:
            mesh.materials.append(m)
        # smooth shading; edges sharper than ~48 degrees (box sides, facets) stay crisp
        mesh.shade_smooth()
        mesh.set_sharp_from_angle(angle=math.radians(48))
        body = bpy.data.objects.new(self.cid + 'Body', mesh)
        self.scene.collection.objects.link(body)
        for n in self.J:
            body.vertex_groups.new(name=n)
        body.parent = self.arm_obj
        mod = body.modifiers.new('Armature', 'ARMATURE')
        mod.object = self.arm_obj
        self.mesh = mesh
        # muzzle empties, parented to their bone
        for name, (bone, pos) in self.muzzles.items():
            e = bpy.data.objects.new(name, None)
            self.scene.collection.objects.link(e)
            e.parent = self.arm_obj
            e.parent_type = 'BONE'
            e.parent_bone = bone
            e.matrix_world = Matrix.Translation(pos)

    # ---------------------------------------------------------- animation
    def qrot(self, bone, axis, deg):
        ax = (self.REST[bone].inverted() @ Vector(axis)).normalized()
        return Quaternion(ax, math.radians(deg))

    def pose(self, frame, rots, locs=None):
        for pb in self.arm_obj.pose.bones:
            q = Quaternion()
            for axis, deg in rots.get(pb.name, []):
                q = self.qrot(pb.name, axis, deg) @ q
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = q
            pb.keyframe_insert('rotation_quaternion', frame=frame)
            pb.location = Vector(locs.get(pb.name, (0, 0, 0))) if locs else Vector()
            pb.keyframe_insert('location', frame=frame)

    def action(self, name, keys, cyclic=False):
        self.arm_obj.animation_data_create()
        act = bpy.data.actions.new(name)
        act.use_fake_user = True
        self.arm_obj.animation_data.action = act
        for frame, rots, locs in keys:
            self.pose(frame, rots, locs)
        for fc in act.fcurves:
            if cyclic:
                fc.modifiers.new('CYCLES')
        return act

    def animations(self):
        self.REST = {b.name: b.matrix_local.to_3x3() for b in self.arm.bones}
        hold, attack = self.sp['hold'], self.sp['attack']
        two_hand = hold in ('rifle', 'pistols', 'bow', 'fists', 'daggers')
        heavy = self.sp['build'] == 'heavy'
        # ---- idle
        idle = []
        for i, f in enumerate((1, 16, 31, 46, 61)):
            k = math.sin(i / 4 * math.pi * 2)
            r = {'chest': [(X, 1.5 * k)], 'spine': [(X, 0.8 * k)], 'head': [(Z, 6 * math.sin(i / 4 * math.pi * 2 + 1)), (X, -1.5 * k)],
                 'upper_arm.R': [(X, 1.2 * k)], 'upper_arm.L': [(X, 1.2 * k)]}
            if hold == 'staff':
                r['upper_arm.R'] = [(X, 2.0 * k)]
            idle.append((f, r, {'hips': (0, 0.008 * k, 0)}))
        self.action('idle', idle, cyclic=True)
        # ---- run (20 frames)
        run = []
        N = 20
        for f in range(0, N + 1, 2):
            ph = f / N * math.pi * 2
            s, c = math.sin(ph), math.cos(ph)
            lean = 9 if not heavy else 6
            r = {
                'hips': [(Z, 7 * s)], 'spine': [(X, lean), (Z, -4 * s)], 'chest': [(X, 4), (Z, -5 * s)], 'head': [(X, -10), (Z, 6 * s)],
                'thigh.L': [(X, -38 * s - 6)], 'thigh.R': [(X, 38 * s - 6)],
                'shin.L': [(X, 45 * max(0, c) + 12)], 'shin.R': [(X, 45 * max(0, -c) + 12)],
                'foot.L': [(X, -12 * s)], 'foot.R': [(X, 12 * s)],
            }
            if two_hand:
                r['upper_arm.R'] = [(X, 4 * s - lean)]
                r['upper_arm.L'] = [(X, -4 * s - lean)]
            else:
                r['upper_arm.L'] = [(X, 32 * s)]
                r['forearm.L'] = [(X, -25)]
                r['upper_arm.R'] = [(X, -10 * s - 4)]
            run.append((f + 1, r, {'hips': (0, -0.035 + 0.045 * abs(c), 0)}))
        self.action('run', run, cyclic=True)
        # ---- jump / fall / land
        self.action('jump', [
            (1, {'thigh.L': [(X, -25)], 'thigh.R': [(X, -25)], 'shin.L': [(X, 40)], 'shin.R': [(X, 40)], 'spine': [(X, 12)]}, {'hips': (0, -0.08, 0)}),
            (5, {'thigh.L': [(X, 10)], 'thigh.R': [(X, 5)], 'shin.L': [(X, 5)], 'shin.R': [(X, 8)], 'foot.L': [(X, 25)], 'foot.R': [(X, 25)], 'spine': [(X, -4)],
                 'upper_arm.L': [(X, -8 if two_hand else -40)]}, {'hips': (0, 0.04, 0)}),
            (14, {'thigh.L': [(X, -55)], 'thigh.R': [(X, -30)], 'shin.L': [(X, 85)], 'shin.R': [(X, 55)], 'spine': [(X, 6)], 'head': [(X, -6)],
                  'upper_arm.L': [(X, -6 if two_hand else -60), (Y, 0 if two_hand else -20)]}, None),
        ])
        self.action('fall', [
            (1, {'thigh.L': [(X, -18)], 'thigh.R': [(X, 8)], 'shin.L': [(X, 25)], 'shin.R': [(X, 15)], 'spine': [(X, -5)], 'upper_arm.L': [(Y, -10 if two_hand else -35)]}, None),
            (11, {'thigh.L': [(X, -10)], 'thigh.R': [(X, 0)], 'shin.L': [(X, 18)], 'shin.R': [(X, 22)], 'spine': [(X, -7)], 'upper_arm.L': [(Y, -14 if two_hand else -45)]}, None),
            (21, {'thigh.L': [(X, -18)], 'thigh.R': [(X, 8)], 'shin.L': [(X, 25)], 'shin.R': [(X, 15)], 'spine': [(X, -5)], 'upper_arm.L': [(Y, -10 if two_hand else -35)]}, None),
        ], cyclic=True)
        self.action('land', [
            (1, {}, None),
            (3, {'thigh.L': [(X, -35)], 'thigh.R': [(X, -35)], 'shin.L': [(X, 60)], 'shin.R': [(X, 60)], 'foot.L': [(X, -25)], 'foot.R': [(X, -25)], 'spine': [(X, 14)]}, {'hips': (0, -0.16, 0)}),
            (10, {}, None),
        ])
        # ---- attack: matches the weapon
        A = {
            # overhead swing: wind up high, chop through forward-down, recover
            'swing': [
                (1, {}, None),
                (4, {'upper_arm.R': [(X, -115), (Y, -20)], 'forearm.R': [(X, -20)], 'chest': [(Z, 18), (X, -8)], 'spine': [(Z, 8)], 'upper_arm.L': [(X, -25)]}, None),
                (8, {'upper_arm.R': [(X, 35), (Y, 10)], 'forearm.R': [(X, 10)], 'chest': [(Z, -22), (X, 14)], 'spine': [(Z, -10), (X, 8)], 'upper_arm.L': [(X, 20)]}, {'hips': (0, -0.05, 0)}),
                (12, {'upper_arm.R': [(X, 25)], 'chest': [(Z, -12), (X, 8)], 'spine': [(X, 4)]}, {'hips': (0, -0.03, 0)}),
                (18, {}, None),
            ],
            # spear thrust: draw back, lunge forward
            # the spear stays level: the thrust comes from the shoulders twisting and the body lunging
            'thrust': [
                (1, {}, None),
                (4, {'upper_arm.R': [(X, 28)], 'forearm.R': [(X, -8)], 'chest': [(Z, 28), (X, -6)], 'spine': [(Z, 10)], 'upper_arm.L': [(X, -20)]}, None),
                (7, {'upper_arm.R': [(X, -18)], 'forearm.R': [(X, 12)], 'chest': [(Z, -30), (X, 16)], 'spine': [(Z, -12), (X, 10)], 'hips': [(Z, -10)],
                     'thigh.R': [(X, 18)], 'thigh.L': [(X, -26)], 'shin.L': [(X, 20)], 'upper_arm.L': [(X, 25)]}, {'hips': (0, -0.06, 0)}),
                (10, {'upper_arm.R': [(X, -14)], 'forearm.R': [(X, 10)], 'chest': [(Z, -24), (X, 12)], 'spine': [(Z, -9), (X, 8)], 'thigh.L': [(X, -18)]}, {'hips': (0, -0.04, 0)}),
                (17, {}, None),
            ],
            # overhand throw: arm back and up, whip forward
            'throw': [
                (1, {}, None),
                (4, {'upper_arm.R': [(X, -150), (Y, -15)], 'forearm.R': [(X, -40)], 'chest': [(Z, 20), (X, -8)], 'upper_arm.L': [(X, -40)]}, None),
                (7, {'upper_arm.R': [(X, -40), (Y, 10)], 'forearm.R': [(X, 10)], 'chest': [(Z, -20), (X, 12)], 'upper_arm.L': [(X, 15)]}, None),
                (14, {}, None),
            ],
            # staff cast: raise and thrust the staff forward, off hand pushes out
            'cast': [
                (1, {}, None),
                (4, {'upper_arm.R': [(X, -35)], 'forearm.R': [(X, -10)], 'upper_arm.L': [(X, -70), (Y, -10)], 'forearm.L': [(X, -20)], 'chest': [(X, -6)]}, None),
                (7, {'upper_arm.R': [(X, -60)], 'forearm.R': [(X, -25)], 'upper_arm.L': [(X, -85)], 'forearm.L': [(X, -5)], 'chest': [(X, 10)], 'spine': [(X, 5)]}, None),
                (14, {}, None),
            ],
            # bow: draw the string back, release
            'bow': [
                (1, {}, None),
                (5, {'upper_arm.R': [(Z, 12)], 'forearm.R': [(X, 18), (Z, 20)], 'chest': [(Z, 10)]}, None),
                (7, {'upper_arm.R': [(Z, -6)], 'forearm.R': [(X, -10), (Z, -10)], 'upper_arm.L': [(X, -6)], 'chest': [(Z, -4)]}, None),
                (13, {}, None),
            ],
            # palm strike: alternate a straight push with each hand
            # palm strike: pull back, then a full straight push with a step and a shoulder twist
            'palm': [
                (1, {}, None),
                (3, {'upper_arm.R': [(X, 20)], 'forearm.R': [(X, 30)], 'chest': [(Z, 20)], 'upper_arm.L': [(X, -30)]}, None),
                (6, {'upper_arm.R': [(X, -70)], 'forearm.R': [(X, -50)], 'chest': [(Z, -28), (X, 10)], 'spine': [(X, 8), (Z, -10)],
                     'thigh.R': [(X, 16)], 'thigh.L': [(X, -22)], 'upper_arm.L': [(X, 25)]}, {'hips': (0, -0.05, 0)}),
                (9, {'upper_arm.R': [(X, -60)], 'forearm.R': [(X, -45)], 'chest': [(Z, -22), (X, 8)]}, {'hips': (0, -0.03, 0)}),
                (15, {}, None),
            ],
            # twin pistols: right then left recoil
            'pistols': [
                (1, {}, None),
                (3, {'upper_arm.R': [(X, -12)], 'forearm.R': [(X, -10)], 'chest': [(Z, -5), (X, -3)]}, None),
                (6, {'upper_arm.L': [(X, -12)], 'forearm.L': [(X, -10)], 'chest': [(Z, 5), (X, -3)]}, None),
                (10, {}, None),
            ],
            'shoot1': [
                (1, {}, None),
                (3, {'upper_arm.R': [(X, -14)], 'forearm.R': [(X, -14)], 'chest': [(X, -6)], 'spine': [(X, -3)]}, None),
                (8, {'upper_arm.R': [(X, -4)], 'chest': [(X, -2)]}, None),
                (12, {}, None),
            ],
            'rifle': [
                (1, {}, None),
                (3, {'upper_arm.R': [(X, -12)], 'upper_arm.L': [(X, -12)], 'forearm.R': [(X, -6)], 'chest': [(X, -9)], 'spine': [(X, -4)], 'head': [(X, -6)]}, None),
                (7, {'upper_arm.R': [(X, -4)], 'upper_arm.L': [(X, -4)], 'chest': [(X, -3)]}, None),
                (12, {}, None),
            ],
            # minigun: a rapid rattle
            'minigun': [
                (1, {}, None),
                (2, {'upper_arm.R': [(X, -4)], 'upper_arm.L': [(X, -4)], 'chest': [(X, -3)]}, None),
                (3, {'upper_arm.R': [(X, 1)], 'upper_arm.L': [(X, 1)], 'chest': [(X, -1)]}, None),
                (4, {'upper_arm.R': [(X, -4)], 'upper_arm.L': [(X, -4)], 'chest': [(X, -3)]}, None),
                (5, {'upper_arm.R': [(X, 1)], 'upper_arm.L': [(X, 1)], 'chest': [(X, -1)]}, None),
                (6, {'upper_arm.R': [(X, -4)], 'upper_arm.L': [(X, -4)], 'chest': [(X, -3)]}, None),
                (8, {}, None),
            ],
        }[attack]
        self.action('attack', A)
        self.emotes()
        self.arm_obj.animation_data.action = bpy.data.actions['idle']

    def emotes(self):
        """One showcase emote per skin (character select, and when idling in a run)."""
        def k(frame, *parts, locs=None):
            r = {}
            for p in parts:
                for bone, rots in p.items():
                    r.setdefault(bone, []).extend(rots)
            return (frame, r, locs)
        # Classic: a big wave
        up = {'upper_arm.R': [(X, -155), (Y, -15)], 'head': [(Z, -8), (X, -6)], 'chest': [(Z, -4)]}
        self.action('emote_wave', [
            k(1), k(8, up, {'forearm.R': [(Y, -15)]}),
            k(13, up, {'forearm.R': [(Y, 30)]}), k(18, up, {'forearm.R': [(Y, -25)]}),
            k(23, up, {'forearm.R': [(Y, 30)]}), k(28, up, {'forearm.R': [(Y, -25)]}),
            k(33, up, {'forearm.R': [(Y, 20)]}), k(42),
        ])
        # Rival: turn side-on and beckon "come at me", then puff the chest
        tw = {'chest': [(Z, 18)], 'spine': [(Z, 6)], 'upper_arm.L': [(X, -78)], 'head': [(Z, 10)]}
        self.action('emote_taunt', [
            k(1), k(7, tw, {'forearm.L': [(X, -10)]}), k(12, tw, {'forearm.L': [(X, -75)]}),
            k(17, tw, {'forearm.L': [(X, -10)]}), k(22, tw, {'forearm.L': [(X, -75)]}), k(27, tw, {'forearm.L': [(X, -10)]}),
            k(34, {'chest': [(X, -10)], 'head': [(X, -14)], 'upper_arm.R': [(Y, -22)], 'upper_arm.L': [(Y, 22)]}, locs={'hips': (0, 0.03, 0)}),
            k(44, {'chest': [(X, -10)], 'head': [(X, -14)], 'upper_arm.R': [(Y, -22)], 'upper_arm.L': [(Y, 22)]}), k(52),
        ])
        # Arctic: hug yourself and shiver, then throw the arms wide and breathe out frost
        hug = {'upper_arm.R': [(X, -42), (Y, 28)], 'upper_arm.L': [(X, -42), (Y, -28)], 'forearm.R': [(X, -95), (Y, 30)], 'forearm.L': [(X, -95), (Y, -30)],
               'spine': [(X, 8)], 'thigh.L': [(Y, -4)], 'thigh.R': [(Y, 4)]}
        keys = [k(1), k(8, hug, locs={'hips': (0, -0.03, 0)})]
        for i, f in enumerate(range(10, 34, 3)):
            sgn = 1 if i % 2 else -1
            keys.append(k(f, hug, {'chest': [(Z, 3 * sgn)], 'head': [(Z, -4 * sgn), (X, 6)]}, locs={'hips': (0, -0.03, 0)}))
        wide = {'upper_arm.R': [(Y, -95), (X, -10)], 'upper_arm.L': [(Y, 95), (X, -10)], 'chest': [(X, -12)], 'head': [(X, -18)]}
        keys += [k(42, wide, locs={'hips': (0, 0.02, 0)}), k(56, wide, {'head': [(X, -6)]}), k(66)]
        self.action('emote_frost', keys)
        # Inferno: crouch and gather power, then burst upward with both arms raised
        crouch = {'thigh.L': [(X, -48)], 'thigh.R': [(X, -48)], 'shin.L': [(X, 85)], 'shin.R': [(X, 85)], 'foot.L': [(X, -37)], 'foot.R': [(X, -37)],
                  'spine': [(X, 22)], 'chest': [(X, 10)], 'upper_arm.R': [(X, 28)], 'upper_arm.L': [(X, 28)], 'forearm.R': [(X, -45)], 'forearm.L': [(X, -45)], 'head': [(X, 12)]}
        low = {'hips': (0, -0.22, 0)}
        burst = {'spine': [(X, -14)], 'chest': [(X, -10)], 'upper_arm.R': [(Y, -145)], 'upper_arm.L': [(Y, 145)], 'head': [(X, -20)], 'thigh.L': [(Y, 6)], 'thigh.R': [(Y, -6)]}
        self.action('emote_power', [
            k(1), k(10, crouch, locs=low), k(14, crouch, {'chest': [(Z, 2)]}, locs=low), k(17, crouch, {'chest': [(Z, -2)]}, locs=low),
            k(20, crouch, {'chest': [(Z, 2)]}, locs=low), k(23, crouch, {'chest': [(Z, -2)]}, locs=low),
            k(28, burst, locs={'hips': (0, 0.14, 0)}), k(32, burst, locs={'hips': (0, 0.06, 0)}), k(46, burst, {'head': [(X, -8)]}), k(60),
        ])
        # Shadow: sweep the cloak, spin, sink low into the shadows and rise again
        sweep = {'upper_arm.R': [(X, -60), (Y, 50)], 'forearm.R': [(X, -40)], 'chest': [(X, 12)]}
        bend = {'thigh.L': [(X, -26)], 'thigh.R': [(X, -26)], 'shin.L': [(X, 48)], 'shin.R': [(X, 48)], 'foot.L': [(X, -22)], 'foot.R': [(X, -22)]}
        sink = {'thigh.L': [(X, -62)], 'thigh.R': [(X, -62)], 'shin.L': [(X, 105)], 'shin.R': [(X, 105)], 'foot.L': [(X, -43)], 'foot.R': [(X, -43)],
                'chest': [(X, 25)], 'head': [(X, 15)], 'upper_arm.R': [(Y, -40)], 'upper_arm.L': [(Y, 40)]}
        tall = {'upper_arm.R': [(X, -38), (Y, 30)], 'upper_arm.L': [(X, -38), (Y, -30)], 'forearm.R': [(X, -70)], 'forearm.L': [(X, -70)], 'head': [(X, 4)]}
        self.action('emote_vanish', [
            k(1), k(6, sweep, bend, locs={'hips': (0, -0.1, 0)}),
            k(9, sweep, bend, {'hips': [(Z, 120)]}, locs={'hips': (0, -0.1, 0)}),
            k(12, bend, {'hips': [(Z, 240)], 'upper_arm.R': [(Y, -80)], 'upper_arm.L': [(Y, 80)]}, locs={'hips': (0, -0.1, 0)}),
            k(15, bend, {'hips': [(Z, 360)], 'upper_arm.R': [(Y, -80)], 'upper_arm.L': [(Y, 80)]}, locs={'hips': (0, -0.1, 0)}),
            k(24, sink, {'hips': [(Z, 360)]}, locs={'hips': (0, -0.3, 0)}), k(30, sink, {'hips': [(Z, 360)]}, locs={'hips': (0, -0.3, 0)}),
            k(40, tall, {'hips': [(Z, 360)]}, locs={'hips': (0, 0.03, 0)}), k(48, tall, {'hips': [(Z, 360)]}), k(58, {'hips': [(Z, 360)]}),
        ])
        # Golden: hop and thrust a fist to the sky, other hand on the hip, pump it
        hand_hip = {'upper_arm.L': [(Y, 38), (X, 12)], 'forearm.L': [(X, -85), (Y, -30)]}
        fist = {'upper_arm.R': [(X, -168)], 'chest': [(X, -10)], 'head': [(X, -16)]}
        self.action('emote_victory', [
            k(1), k(6, {'thigh.L': [(X, -30)], 'thigh.R': [(X, -30)], 'shin.L': [(X, 55)], 'shin.R': [(X, 55)], 'spine': [(X, 12)]}, locs={'hips': (0, -0.12, 0)}),
            k(12, fist, hand_hip, {'thigh.L': [(X, 6)], 'foot.L': [(X, 20)], 'foot.R': [(X, 20)]}, locs={'hips': (0, 0.24, 0)}),
            k(19, fist, hand_hip, {'thigh.L': [(X, -20)], 'thigh.R': [(X, -20)], 'shin.L': [(X, 35)], 'shin.R': [(X, 35)]}, locs={'hips': (0, -0.07, 0)}),
            k(26, fist, hand_hip), k(31, hand_hip, {'upper_arm.R': [(X, -140)], 'forearm.R': [(X, -30)], 'chest': [(X, -6)]}),
            k(36, fist, hand_hip), k(41, hand_hip, {'upper_arm.R': [(X, -140)], 'forearm.R': [(X, -30)], 'chest': [(X, -6)]}),
            k(46, fist, hand_hip), k(58, fist, hand_hip), k(68),
        ])

    def export(self, path):
        bpy.ops.object.select_all(action='SELECT')
        bpy.ops.export_scene.gltf(
            filepath=path, export_format='GLB', use_selection=False,
            export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
            export_skins=True, export_apply=False, export_yup=True, export_materials='EXPORT',
            export_optimize_animation_size=True,
        )

    def build(self, path):
        self.P = self.palette()
        self.skeleton()
        self.body()
        self.head()
        self.extras()
        self.weapon()
        self.finish_mesh()
        self.animations()
        self.export(path)
        return len(self.mesh.vertices)


for cid, sp in SPECS.items():
    if ONLY and cid not in ONLY:
        continue
    path = os.path.join(OUT_DIR, cid + '.glb')
    n = Builder(cid, sp).build(path)
    print('EXPORTED', cid, n, 'verts', os.path.getsize(path) // 1024, 'KB')

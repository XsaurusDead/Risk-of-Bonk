# Rook "The Marksman" — procedural low-poly character for Risk of Bonk.
# Built entirely in Blender (bpy): mesh parts rigidly skinned to an armature in a
# rifle-holding rest pose, six actions (idle, run, jump, fall, attack, land), glTF export.
# Blender is Z-up and the character faces -Y (glTF / three.js: Y-up, facing +Z).
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix, Quaternion

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/rook.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 30

# ------------------------------------------------------------------ materials
def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def mat(name, hexcol, rough=0.85, metal=0.0, emit=None, emit_s=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    r, g, bl = ((hexcol >> 16) & 255) / 255, ((hexcol >> 8) & 255) / 255, (hexcol & 255) / 255
    b.inputs['Base Color'].default_value = (lin(r), lin(g), lin(bl), 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit is not None:
        er, eg, eb = ((emit >> 16) & 255) / 255, ((emit >> 8) & 255) / 255, (emit & 255) / 255
        b.inputs['Emission Color'].default_value = (lin(er), lin(eg), lin(eb), 1)
        b.inputs['Emission Strength'].default_value = emit_s
    return m

MATS = [
    mat('Jacket', 0x84a352),       # 0 olive jacket (Rook's colour)
    mat('Vest', 0x4d5c36),         # 1 dark tactical vest
    mat('Pants', 0x5d6644),        # 2 cargo pants
    mat('Boots', 0x3a2a1c),        # 3 boots / belt
    mat('Skin', 0xd9a47c, 0.7),    # 4 skin
    mat('Scarf', 0xc9b48a),        # 5 tan shemagh / bedroll
    mat('Gun', 0x2c2f33, 0.45, 0.6),  # 6 gunmetal
    mat('Stock', 0x5a6b3a, 0.7),   # 7 olive rifle furniture
    mat('Lens', 0x9bff6a, 0.2, 0.0, 0x9bff6a, 2.5),  # 8 glowing scope / goggle lenses
    mat('Glove', 0x2a2a26),        # 9 gloves / straps
    mat('Hat', 0x92b05e),          # 10 boonie hat
    mat('Brass', 0xc8a050, 0.4, 0.7),  # 11 buckles, grenade pins
]
MI = {m.name: i for i, m in enumerate(MATS)}

# ------------------------------------------------------------------ armature (rest = holding the rifle)
BONES = {
    # name: (head, tail, parent)
    'hips': ((0, 0, 0.98), (0, 0, 1.12), None),
    'spine': ((0, 0, 1.12), (0, 0, 1.32), 'hips'),
    'chest': ((0, 0, 1.32), (0, 0, 1.62), 'spine'),
    'neck': ((0, 0, 1.62), (0, 0, 1.74), 'chest'),
    'head': ((0, 0, 1.74), (0, 0, 2.02), 'neck'),
    'thigh.L': ((-0.13, 0, 0.98), (-0.14, 0, 0.56), 'hips'),
    'shin.L': ((-0.14, 0, 0.56), (-0.14, 0.02, 0.12), 'thigh.L'),
    'foot.L': ((-0.14, 0.02, 0.12), (-0.14, -0.2, 0.04), 'shin.L'),
    'thigh.R': ((0.13, 0, 0.98), (0.14, 0, 0.56), 'hips'),
    'shin.R': ((0.14, 0, 0.56), (0.14, 0.02, 0.12), 'thigh.R'),
    'foot.R': ((0.14, 0.02, 0.12), (0.14, -0.2, 0.04), 'shin.R'),
    # right arm: grip hand by the chest, elbow out
    'upper_arm.R': ((0.27, 0, 1.56), (0.33, -0.06, 1.3), 'chest'),
    'forearm.R': ((0.33, -0.06, 1.3), (0.15, -0.22, 1.3), 'upper_arm.R'),
    'hand.R': ((0.15, -0.22, 1.3), (0.1, -0.3, 1.3), 'forearm.R'),
    # left arm: reaching forward to the handguard
    'upper_arm.L': ((-0.27, 0, 1.56), (-0.27, -0.22, 1.34), 'chest'),
    'forearm.L': ((-0.27, -0.22, 1.34), (-0.07, -0.5, 1.36), 'upper_arm.L'),
    'hand.L': ((-0.07, -0.5, 1.36), (-0.03, -0.58, 1.36), 'forearm.L'),
    # the rifle hangs off the chest (both hands rest on it)
    'rifle': ((0.08, -0.12, 1.36), (0.08, -0.62, 1.36), 'chest'),
}

arm_data = bpy.data.armatures.new('RookRig')
arm_obj = bpy.data.objects.new('Rook', arm_data)
scene.collection.objects.link(arm_obj)
bpy.context.view_layer.objects.active = arm_obj
bpy.ops.object.mode_set(mode='EDIT')
for name, (h, t, par) in BONES.items():
    eb = arm_data.edit_bones.new(name)
    eb.head = Vector(h)
    eb.tail = Vector(t)
    eb.roll = 0
for name, (h, t, par) in BONES.items():
    if par:
        eb = arm_data.edit_bones[name]
        eb.parent = arm_data.edit_bones[par]
        eb.use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')

# ------------------------------------------------------------------ mesh (rigid parts)
bm = bmesh.new()
deform = bm.verts.layers.deform.verify()
GROUPS = list(BONES.keys())
GI = {n: i for i, n in enumerate(GROUPS)}

def finish(geom_verts, bone, material, bevel=0.0):
    faces = set()
    for v in geom_verts:
        v[deform][GI[bone]] = 1.0
        faces.update(v.link_faces)
    for f in faces:
        f.material_index = MI[material]
    if bevel > 0:
        edges = list({e for v in geom_verts for e in v.link_edges})
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=1, affect='EDGES', clamp_overlap=True)

def box(center, size, bone, material, rot=None, bevel=0.012):
    r = bmesh.ops.create_cube(bm, size=1.0)
    vs = r['verts']
    m = Matrix.Diagonal((size[0], size[1], size[2], 1))
    if rot:
        m = rot.to_matrix().to_4x4() @ m
    bmesh.ops.transform(bm, matrix=Matrix.Translation(center) @ m, verts=vs)
    finish(vs, bone, material, bevel)
    return vs

def cyl(a, b, r1, bone, material, r2=None, seg=10, cap=True):
    """Cylinder / cone from point a to point b."""
    a, b = Vector(a), Vector(b)
    d = b - a
    res = bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=seg, radius1=r1, radius2=r2 if r2 is not None else r1, depth=d.length)
    vs = res['verts']
    q = d.normalized().to_track_quat('Z', 'Y')
    bmesh.ops.transform(bm, matrix=Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4(), verts=vs)
    finish(vs, bone, material)
    return vs

def sphere(center, r, bone, material, sx=1, sy=1, sz=1, seg=10, rings=6):
    res = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    vs = res['verts']
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(center)) @ Matrix.Diagonal((sx, sy, sz, 1)), verts=vs)
    finish(vs, bone, material)
    return vs

def limb(bone, r1, r2, material, inset=0.0, seg=8):
    h, t, _ = BONES[bone]
    h, t = Vector(h), Vector(t)
    d = (t - h).normalized()
    return cyl(h + d * inset, t - d * inset * 0.3, r1, bone, material, r2, seg)

# --- legs
for s, side in ((-1, 'L'), (1, 'R')):
    limb('thigh.' + side, 0.105, 0.085, 'Pants')
    box(Vector((s * 0.2, -0.01, 0.78)), (0.05, 0.12, 0.13), 'thigh.' + side, 'Pants', bevel=0.01)  # cargo pocket
    limb('shin.' + side, 0.08, 0.07, 'Pants')
    sphere((s * 0.14, -0.015, 0.56), 0.085, 'shin.' + side, 'Vest', sy=1.1)  # knee pad
    cyl((s * 0.14, 0.01, 0.3), (s * 0.14, 0.015, 0.12), 0.085, 'shin.' + side, 'Boots', 0.09)  # boot shaft
    box(Vector((s * 0.14, -0.05, 0.05)), (0.15, 0.3, 0.1), 'foot.' + side, 'Boots', bevel=0.03)  # boot
    box(Vector((s * 0.14, -0.06, 0.005)), (0.16, 0.31, 0.02), 'foot.' + side, 'Glove', bevel=0.005)  # sole

# --- pelvis, belt, torso, vest
box(Vector((0, 0.01, 1.03)), (0.4, 0.25, 0.17), 'hips', 'Pants', bevel=0.03)
box(Vector((0, 0.01, 1.11)), (0.43, 0.27, 0.06), 'hips', 'Boots', bevel=0.01)  # belt
box(Vector((0, -0.14, 1.11)), (0.07, 0.02, 0.05), 'hips', 'Brass', bevel=0.005)  # buckle
for x in (-0.17, 0.17):
    box(Vector((x, -0.1, 1.06)), (0.08, 0.06, 0.09), 'hips', 'Vest', bevel=0.01)  # belt pouches
box(Vector((0, 0.01, 1.23)), (0.38, 0.24, 0.22), 'spine', 'Jacket', bevel=0.04)
box(Vector((0, 0.0, 1.47)), (0.48, 0.29, 0.34), 'chest', 'Jacket', bevel=0.05)
box(Vector((0, -0.005, 1.42)), (0.46, 0.31, 0.3), 'chest', 'Vest', bevel=0.03)  # plate carrier
for x in (-0.13, 0.0, 0.13):
    box(Vector((x, -0.17, 1.36)), (0.1, 0.05, 0.12), 'chest', 'Vest', bevel=0.012)  # mag pouches
    box(Vector((x, -0.195, 1.41)), (0.1, 0.01, 0.025), 'chest', 'Glove', bevel=0)  # pouch flaps
# grenades on the vest (Concussion Grenade)
for x in (-0.19, 0.19):
    sphere((x, -0.16, 1.52), 0.045, 'chest', 'Stock', seg=8, rings=5)
    box(Vector((x, -0.16, 1.57)), (0.02, 0.02, 0.02), 'chest', 'Brass', bevel=0)
# shoulder straps
for x in (-0.14, 0.14):
    box(Vector((x, 0.0, 1.62)), (0.07, 0.31, 0.03), 'chest', 'Glove', bevel=0.005)
# backpack + bedroll + grapple hook coil
box(Vector((0, 0.21, 1.42)), (0.34, 0.14, 0.34), 'chest', 'Vest', bevel=0.04)
cyl((-0.2, 0.22, 1.63), (0.2, 0.22, 1.63), 0.065, 'chest', 'Scarf', seg=10)
cyl((0.12, 0.29, 1.35), (0.12, 0.31, 1.35), 0.06, 'chest', 'Gun', r2=0.06, seg=10)
cyl((0.12, 0.3, 1.43), (0.12, 0.3, 1.47), 0.025, 'chest', 'Gun', seg=6)

# --- neck, scarf, head, face, hat
cyl((0, 0, 1.6), (0, 0, 1.75), 0.07, 'neck', 'Skin')
cyl((0, 0, 1.6), (0, 0, 1.7), 0.135, 'neck', 'Scarf', r2=0.11, seg=12)  # shemagh wrap
box(Vector((0, 0.1, 1.55)), (0.16, 0.06, 0.12), 'chest', 'Scarf', bevel=0.02)  # scarf tail
sphere((0, -0.005, 1.86), 0.14, 'head', 'Skin', sx=0.95, sy=1.0, sz=1.08, seg=12, rings=8)
sphere((0, -0.06, 1.79), 0.105, 'head', 'Scarf', sx=1.15, sy=0.9, sz=0.62, seg=12, rings=6)  # face wrap (lower face)
box(Vector((0, -0.12, 1.89)), (0.27, 0.05, 0.06), 'head', 'Glove', bevel=0.01)  # goggle band
for x in (-0.055, 0.055):
    cyl((x, -0.135, 1.89), (x, -0.16, 1.89), 0.034, 'head', 'Lens', seg=10)  # goggle lenses
# boonie hat
cyl((0, 0, 1.94), (0, 0, 2.08), 0.15, 'head', 'Hat', r2=0.13, seg=12)
cyl((0, 0, 1.95), (0, 0, 1.97), 0.29, 'head', 'Hat', seg=14)
cyl((0, 0, 1.975), (0, 0, 2.0), 0.155, 'head', 'Vest', seg=12)  # hat band

# --- arms (sleeves, elbow joints, gloves)
for side in ('L', 'R'):
    sphere(BONES['upper_arm.' + side][0], 0.1, 'upper_arm.' + side, 'Jacket')  # shoulder
    limb('upper_arm.' + side, 0.075, 0.065, 'Jacket')
    sphere(BONES['forearm.' + side][0], 0.068, 'forearm.' + side, 'Jacket')  # elbow
    limb('forearm.' + side, 0.062, 0.05, 'Jacket')
    h, t, _ = BONES['forearm.' + side]
    h, t = Vector(h), Vector(t)
    cyl(h.lerp(t, 0.6), t, 0.056, 'forearm.' + side, 'Glove', 0.05, seg=8)  # glove cuff
    hh, ht, _ = BONES['hand.' + side]
    sphere(Vector(hh).lerp(Vector(ht), 0.4), 0.055, 'hand.' + side, 'Glove', sx=1.0, sy=1.3, sz=0.8)

# --- the rifle (along -Y, from the shoulder stock to the suppressor)
RY = 1.36
box(Vector((0.08, 0.02, RY - 0.02)), (0.05, 0.22, 0.1), 'rifle', 'Stock', bevel=0.012)   # stock
box(Vector((0.08, -0.14, RY - 0.03)), (0.045, 0.12, 0.07), 'rifle', 'Stock', bevel=0.01)  # grip area
box(Vector((0.08, -0.33, RY)), (0.06, 0.3, 0.07), 'rifle', 'Gun', bevel=0.01)            # receiver
box(Vector((0.08, -0.3, RY - 0.08)), (0.04, 0.07, 0.11), 'rifle', 'Gun', bevel=0.005)     # magazine
box(Vector((0.08, -0.56, RY - 0.01)), (0.055, 0.2, 0.06), 'rifle', 'Stock', bevel=0.01)  # handguard
cyl((0.08, -0.46, RY + 0.005), (0.08, -1.1, RY + 0.005), 0.018, 'rifle', 'Gun', seg=8)   # barrel
cyl((0.08, -1.04, RY + 0.005), (0.08, -1.26, RY + 0.005), 0.032, 'rifle', 'Gun', seg=8)  # suppressor
cyl((0.08, -0.2, RY + 0.08), (0.08, -0.48, RY + 0.08), 0.03, 'rifle', 'Gun', seg=10)     # scope tube
cyl((0.08, -0.47, RY + 0.08), (0.08, -0.53, RY + 0.08), 0.042, 'rifle', 'Gun', r2=0.045, seg=10)  # objective bell
cyl((0.08, -0.53, RY + 0.08), (0.08, -0.535, RY + 0.08), 0.04, 'rifle', 'Lens', seg=10)  # scope lens
cyl((0.08, -0.17, RY + 0.08), (0.08, -0.2, RY + 0.08), 0.034, 'rifle', 'Gun', seg=10)    # eyepiece
for y in (-0.28, -0.4):
    box(Vector((0.08, y, RY + 0.045)), (0.03, 0.025, 0.04), 'rifle', 'Gun', bevel=0)       # scope rings
for x in (0.06, 0.1):
    cyl((x, -0.62, RY - 0.03), (x + (x - 0.08) * 0.4, -0.78, RY - 0.05), 0.008, 'rifle', 'Gun', seg=5)  # folded bipod

mesh = bpy.data.meshes.new('RookMesh')
bm.to_mesh(mesh)
bm.free()
for m in MATS:
    mesh.materials.append(m)
for p in mesh.polygons:
    p.use_smooth = False
body = bpy.data.objects.new('RookBody', mesh)
scene.collection.objects.link(body)
for n in GROUPS:
    body.vertex_groups.new(name=n)
body.parent = arm_obj
mod = body.modifiers.new('Armature', 'ARMATURE')
mod.object = arm_obj

# ------------------------------------------------------------------ animation helpers
REST = {b.name: b.matrix_local.to_3x3() for b in arm_data.bones}

def qrot(bone, axis, deg):
    """Rotation of `bone` about an armature-space axis, expressed in the bone's local frame."""
    ax = (REST[bone].inverted() @ Vector(axis)).normalized()
    return Quaternion(ax, math.radians(deg))

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
# conventions (character faces -Y): rotating an upward bone by +deg about X leans it FORWARD;
# rotating a downward bone (leg) by -deg about X swings it FORWARD.

def pose(frame, rots, locs=None):
    """rots: {bone: [(axis, deg), ...]}, locs: {bone: (x, y, z) in bone local space}"""
    for pb in arm_obj.pose.bones:
        q = Quaternion()
        for axis, deg in rots.get(pb.name, []):
            q = qrot(pb.name, axis, deg) @ q
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = q
        pb.keyframe_insert('rotation_quaternion', frame=frame)
        pb.location = Vector(locs.get(pb.name, (0, 0, 0))) if locs else Vector()
        pb.keyframe_insert('location', frame=frame)

def action(name, keys, cyclic=False):
    arm_obj.animation_data_create()
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm_obj.animation_data.action = act
    for frame, rots, locs in keys:
        pose(frame, rots, locs)
    for fc in act.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'BEZIER'
        if cyclic:
            fc.modifiers.new('CYCLES')
    act.frame_range = (keys[0][0], keys[-1][0])
    return act

# ------------------------------------------------------------------ actions
# idle: slow breathing, the rifle bobs, the head looks around a little
idle = []
for i, f in enumerate((1, 16, 31, 46, 61)):
    k = math.sin(i / 4 * math.pi * 2)
    idle.append((f, {
        'chest': [(X, 1.5 * k)], 'spine': [(X, 0.8 * k)],
        'head': [(Z, 6 * math.sin(i / 4 * math.pi * 2 + 1)), (X, -1.5 * k)],
        'rifle': [(X, -1.2 * k)],
        'upper_arm.R': [(X, 1.0 * k)], 'upper_arm.L': [(X, 1.0 * k)],
    }, {'hips': (0, 0.008 * k, 0)}))
action('idle', idle, cyclic=True)

# run: 20 frames per cycle, legs swing, body leans and bobs, the rifle stays up
run = []
N = 20
for f in range(0, N + 1, 2):
    ph = f / N * math.pi * 2
    s = math.sin(ph)
    c = math.cos(ph)
    run.append((f + 1, {
        'hips': [(Z, 7 * s)],
        'spine': [(X, 9), (Z, -4 * s)],
        'chest': [(X, 4), (Z, -5 * s)],
        'head': [(X, -10), (Z, 6 * s)],
        'thigh.L': [(X, -38 * s - 6)], 'thigh.R': [(X, 38 * s - 6)],
        'shin.L': [(X, 45 * max(0, c) + 12)], 'shin.R': [(X, 45 * max(0, -c) + 12)],
        'foot.L': [(X, -12 * s)], 'foot.R': [(X, 12 * s)],
        'upper_arm.R': [(X, 5 * s)], 'upper_arm.L': [(X, -5 * s)],
        'rifle': [(X, -12 + 3 * math.sin(ph * 2)), (Z, -4 * s)],  # level out the body lean
    }, {'hips': (0, -0.035 + 0.045 * abs(math.cos(ph)), 0)}))
action('run', run, cyclic=True)

# jump: crouch, push off, knees tucked in the air (held at the end)
action('jump', [
    (1, {'thigh.L': [(X, -25)], 'thigh.R': [(X, -25)], 'shin.L': [(X, 40)], 'shin.R': [(X, 40)], 'spine': [(X, 12)]}, {'hips': (0, -0.08, 0)}),
    (5, {'thigh.L': [(X, 10)], 'thigh.R': [(X, 5)], 'shin.L': [(X, 5)], 'shin.R': [(X, 8)], 'foot.L': [(X, 25)], 'foot.R': [(X, 25)], 'spine': [(X, -4)], 'upper_arm.L': [(X, -8)]}, {'hips': (0, 0.04, 0)}),
    (14, {'thigh.L': [(X, -55)], 'thigh.R': [(X, -30)], 'shin.L': [(X, 85)], 'shin.R': [(X, 55)], 'spine': [(X, 6)], 'head': [(X, -6)], 'rifle': [(X, -6)]}, None),
])

# fall: legs reach down, arms brace (loop)
action('fall', [
    (1, {'thigh.L': [(X, -18)], 'thigh.R': [(X, 8)], 'shin.L': [(X, 25)], 'shin.R': [(X, 15)], 'spine': [(X, -5)], 'upper_arm.L': [(Y, -10)], 'rifle': [(X, -8)]}, None),
    (11, {'thigh.L': [(X, -10)], 'thigh.R': [(X, 0)], 'shin.L': [(X, 18)], 'shin.R': [(X, 22)], 'spine': [(X, -7)], 'upper_arm.L': [(Y, -14)], 'rifle': [(X, -10)]}, None),
    (21, {'thigh.L': [(X, -18)], 'thigh.R': [(X, 8)], 'shin.L': [(X, 25)], 'shin.R': [(X, 15)], 'spine': [(X, -5)], 'upper_arm.L': [(Y, -10)], 'rifle': [(X, -8)]}, None),
], cyclic=True)

# attack: a heavy rifle shot — the muzzle kicks up, the shoulders rock back, then settle
action('attack', [
    (1, {'rifle': [(X, 0)], 'chest': [(X, 2)]}, None),
    (3, {'rifle': [(X, -14)], 'chest': [(X, -9)], 'spine': [(X, -4)], 'head': [(X, -6)], 'upper_arm.R': [(X, -10)], 'upper_arm.L': [(X, -12)]}, {'rifle': (0, -0.07, 0)}),
    (7, {'rifle': [(X, -5)], 'chest': [(X, -3)], 'spine': [(X, -1)], 'upper_arm.R': [(X, -4)], 'upper_arm.L': [(X, -4)]}, {'rifle': (0, -0.02, 0)}),
    (12, {'rifle': [(X, 0)], 'chest': [(X, 0)]}, None),
])

# land: knees absorb the impact
action('land', [
    (1, {}, None),
    (3, {'thigh.L': [(X, -35)], 'thigh.R': [(X, -35)], 'shin.L': [(X, 60)], 'shin.R': [(X, 60)], 'foot.L': [(X, -25)], 'foot.R': [(X, -25)], 'spine': [(X, 14)]}, {'hips': (0, -0.16, 0)}),
    (10, {}, None),
])

arm_obj.animation_data.action = bpy.data.actions['idle']

# ------------------------------------------------------------------ export
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(
    filepath=OUT, export_format='GLB', use_selection=False,
    export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
    export_skins=True, export_apply=False, export_yup=True, export_materials='EXPORT',
)
print('EXPORTED', OUT, 'verts', len(mesh.vertices), 'tris', sum(len(p.vertices) - 2 for p in mesh.polygons), 'actions', [a.name for a in bpy.data.actions])

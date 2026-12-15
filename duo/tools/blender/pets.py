"""
Klopsi (Djungarian dwarf hamster) and Nanami (leopard gecko) - generator for the companion models.

Same late-PS2 style as eileen.py / nico.py (whose helpers it reuses): simple round forms, all
detail painted into generated textures. Each pet is a skinned mesh on a small armature; the game
animates the bones procedurally (hop, breathing, cheek puff and mouth while talking, blinking,
looking around, tail sway), see js/story/companions.js.

  blender -b --factory-startup -P duo/tools/blender/pets.py -- [--out DIR] [--render DIR] [--no-export]

Writes duo/assets/models/klopsi.glb, nanami.glb and pets.blend. Z-up, facing -Y in Blender;
exported Y-up facing +Z. Nanami sits on Klopsi's head: the game parents her to his 'seat' bone.
"""
import os

AS_LIBRARY = True
_lib = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'eileen.py')
exec(compile(open(_lib, encoding='utf-8').read(), _lib, 'exec'), globals())


# ============================================================================================ helpers
def blob(name, center, radii, mat, disp=None, nlon=44, nlat=26):
    """UV sphere with the seam at the back: u = azimuth (0.5 = front, -Y), v = elevation (0 bottom).
    disp(d, p) -> p may reshape it; the texture painters work in the same (u, v) <-> direction map."""
    rows, vuv = [], []
    for j in range(nlat + 1):
        v = j / nlat
        el = -pi / 2 + pi * v
        row = []
        for i in range(nlon + 1):
            u = i / nlon
            az = -pi + 2 * pi * u
            d = V(sin(az) * cos(el), -cos(az) * cos(el), sin(el))
            p = center + V(d.x * radii[0], d.y * radii[1], d.z * radii[2])
            if disp is not None:
                p = disp(d, p)
            row.append(p)
            vuv.append((u, v))
        rows.append(row)
    ob = build_mesh(name, rows, False, vuv=vuv, mat=mat)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)   # poles and seam
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def dir_canvas(W, H):
    """Paint canvas plus the direction of every texel for blob() UVs."""
    P = Paint(W, H, (1, 1, 1))
    az = -pi + 2 * pi * P.xx / W
    el = -pi / 2 + pi * P.yy / H
    return P, np.sin(az) * np.cos(el), -np.cos(az) * np.cos(el), np.sin(el)


def fur_noise(P, rng, streak=4, gain=2.7):
    """Agouti fur: fine dark/light speckle smeared along v (the fur runs down the body)."""
    H, W = P.h, P.w
    n = rng.random((H, W)).astype(np.float32)
    n = (n + np.roll(n, 1, 1) * 0.6 + np.roll(n, -1, 1) * 0.6) / 2.2
    c = np.cumsum(np.pad(n, ((streak + 1, streak), (0, 0)), mode='edge'), 0)
    n = (c[2 * streak + 1:] - c[:-2 * streak - 1]) / (2 * streak + 1)
    return np.clip((n - 0.5) * gain + 0.5, 0, 1)


def assign_group(ob, bone):
    vg = ob.vertex_groups.new(name=bone)
    vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
    return ob


def shell(name, c, nrm, up, H2, W2, mat, cup=0.0050, back=0.0068):
    """A cupped oval shell (ear): front side hollow with a rolled rim, back side bulging."""
    up = (up - up.dot(nrm) * nrm).normalized()
    wd = up.cross(nrm).normalized()
    na, rings = 26, []

    def ring_at(r, depth):
        out = []
        for i in range(na):
            a = 2 * pi * i / na
            ca, sa = cos(a), sin(a)
            w = W2 * (1 - 0.18 * max(0.0, -sa))
            out.append(c + wd * (w * r * ca) + up * (H2 * r * sa) + nrm * depth)
        return out

    for r in np.linspace(0.10, 1.0, 7):
        rings.append(ring_at(r, 0.0010 + cup * r ** 4))
    for r in np.linspace(1.0, 0.10, 7)[1:]:
        rings.append(ring_at(r, cup + 0.0012 - back * (1 - r * r) ** 0.5))
    ob = build_mesh(name, rings, True, True, True, mat=mat)
    orient_out(ob, c - nrm * 0.05)
    return ob


def tex_shell(name, bowl, rim, back):
    P = Paint(8, 128, bowl)
    Vv = P.yy / 128
    P.blend(np.clip((Vv - 0.30) / 0.15, 0, 1), rim, 1.0)
    P.blend(np.clip((Vv - 0.56) / 0.08, 0, 1), back, 1.0)
    return P.image(name)


def make_rig(name, bones):
    """bones: [(name, head, tail, parent)] in metres; returns the armature object."""
    arm = bpy.data.armatures.new(name + 'Rig')
    rig = bpy.data.objects.new(name, arm)
    bpy.context.scene.collection.objects.link(rig)
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for b, h, t, parent in bones:
        eb = arm.edit_bones.new(b)
        eb.head, eb.tail = h, t
        eb.use_deform = b not in ('root', 'seat')
    for b, h, t, parent in bones:
        if parent:
            arm.edit_bones[b].parent = arm.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    return rig


def join_skin(name, obs, rig):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    body = bpy.context.view_layer.objects.active
    body.name = body.data.name = name
    seen, remap = {}, []
    for slot in body.material_slots:
        remap.append(seen.setdefault(slot.material.name, len(seen)))
    mats = list({s.material.name: s.material for s in body.material_slots}.values())
    idx = np.empty(len(body.data.polygons), np.int32)
    body.data.polygons.foreach_get('material_index', idx)
    idx = np.array(remap, np.int32)[idx]
    body.data.materials.clear()
    for m in mats:
        body.data.materials.append(m)
    body.data.polygons.foreach_set('material_index', idx)
    body.parent = rig
    md = body.modifiers.new('Armature', 'ARMATURE')
    md.object = rig
    print(f'[pets] {name}: {len(body.data.vertices)} verts, {len(body.data.polygons)} faces, {len(mats)} materials')
    return body


# ============================================================================================ Klopsi
K_HEAD_C, K_HEAD_R = V(0, -0.048, 0.258), (0.130, 0.120, 0.112)
K_BODY_C, K_BODY_R = V(0, 0.015, 0.142), (0.168, 0.165, 0.158)


def fuzz(d, amt):
    return amt * (sin(31 * d.x + 2.0) * sin(27 * d.y + 1.0) * sin(29 * d.z + 0.5) + 0.5 * sin(57 * d.x - 41 * d.z))


def k_head_disp(d, p):
    snout = exp(-((d.x / 0.38) ** 2) - ((d.z + 0.16) / 0.36) ** 2) * clamp(-d.y, 0, 1) ** 2
    p = p + V(0, -0.040 * snout, -0.006 * snout)
    p.x *= 1 + 0.20 * exp(-((d.z + 0.45) / 0.45) ** 2)           # full lower cheeks, merging into the body
    p.y *= 1 + 0.12 * exp(-((d.z + 0.6) / 0.4) ** 2) * clamp(d.y, 0, 1)
    if d.z < -0.6:
        p.z += (d.z + 0.6) * -0.030                                # flatter chin / throat
    return p + (p - K_HEAD_C).normalized() * fuzz(d, 0.0025)


def k_head_point(az, el, inset=0.0):
    az, el = radians(az), radians(el)
    d = V(sin(az) * cos(el), -cos(az) * cos(el), sin(el))
    p = k_head_disp(d, K_HEAD_C + V(d.x * K_HEAD_R[0], d.y * K_HEAD_R[1], d.z * K_HEAD_R[2]))
    return p - (p - K_HEAD_C).normalized() * inset, (p - K_HEAD_C).normalized()


def k_body_disp(d, p):
    if p.z < 0.034:
        p.z = 0.034 - (0.034 - p.z) * 0.30                          # sits flat
    p.y += 0.020 * clamp(-d.y, 0, 1) * clamp(-d.z + 0.2, 0, 1)      # belly forward a little
    return p + (p - K_BODY_C).normalized() * fuzz(d, 0.0030)


AG_DARK, AG_MID, AG_LIGHT = (0.15, 0.135, 0.125), (0.34, 0.31, 0.28), (0.58, 0.53, 0.46)
K_WHITE, K_CREAM, K_STRIPE = (0.93, 0.91, 0.87), (0.72, 0.68, 0.61), (0.07, 0.065, 0.065)


def agouti(P, rng):
    n = fur_noise(P, rng)
    col = mix(np.broadcast_to(np.array(AG_DARK, np.float32), (P.h, P.w, 3)).copy(), AG_MID, np.clip(n * 1.6, 0, 1))
    return mix(col, AG_LIGHT, np.clip((n - 0.62) * 3, 0, 1))


def tex_k_body():
    P, dx, dy, dz = dir_canvas(512, 256)
    rng = np.random.default_rng(41)
    col = agouti(P, rng)
    side = np.clip((np.abs(dx) - 0.55) / 0.3, 0, 1) * np.clip((0.0 - dz) / 0.35, 0, 1)
    col = mix(col, K_CREAM, side * 0.55 * (0.6 + 0.4 * fur_noise(P, rng)))
    belly = np.clip((-dz - 0.40) / 0.25, 0, 1) + np.clip((-dy - 0.55) / 0.25, 0, 1) * np.clip((0.15 - dz) / 0.35, 0, 1)
    col = mix(col, K_WHITE, np.clip(belly, 0, 1) * (0.80 + 0.20 * fur_noise(P, rng)))
    stripe = np.exp(-(dx / 0.085) ** 2) * np.clip((dy + 0.15) / 0.25 + np.clip((dz - 0.55) / 0.2, 0, 1), 0, 1) * np.clip((dz + 0.35) / 0.3, 0, 1)
    col = mix(col, K_STRIPE, stripe * 0.95)
    P.a[..., :3] = col
    return P.image('klopsi_body')


def tex_k_head():
    P, dx, dy, dz = dir_canvas(512, 256)
    rng = np.random.default_rng(42)
    col = agouti(P, rng)
    face = np.clip((-dy - 0.30) / 0.3, 0, 1) * np.clip((dz + 0.15) / 0.3, 0, 1) * np.clip((0.75 - np.abs(dx)) / 0.3, 0, 1)
    col = mix(col, (0.20, 0.175, 0.165), face * 0.55)                                        # darker face
    brows = np.exp(-((np.abs(dx) - 0.50) / 0.16) ** 2 - ((dz - 0.50) / 0.18) ** 2)
    col = mix(col, K_CREAM, brows * 0.55)                                                    # light patches by the ears
    fn = 0.75 + 0.25 * fur_noise(P, rng)
    cheeks = np.clip((0.02 - dz) / 0.22, 0, 1) * np.clip((np.abs(dx) - 0.28) / 0.25, 0, 1)
    col = mix(col, K_WHITE, cheeks * 0.85 * fn)
    muzzle = np.exp(-(dx / 0.26) ** 2 - ((dz + 0.26) / 0.20) ** 2) * np.clip((-dy - 0.5) / 0.3, 0, 1) * 1.6
    col = mix(col, K_WHITE, np.clip(muzzle + np.clip((-dz - 0.55) / 0.25, 0, 1), 0, 1) * 0.92 * fn)
    stripe = np.exp(-(dx / 0.075) ** 2) * np.clip((dz - 0.05) / 0.15, 0, 1) * np.clip((dy + 0.92) / 0.2, 0, 1)
    col = mix(col, K_STRIPE, stripe * 0.95)
    P.a[..., :3] = col
    return P.image('klopsi_head')


def tex_k_cheek():
    P, dx, dy, dz = dir_canvas(128, 64)
    rng = np.random.default_rng(43)
    col = mix(agouti(P, rng), K_WHITE, 0.80)
    P.a[..., :3] = col
    return P.image('klopsi_cheek')


def build_klopsi():
    M = {
        'body': material('k_fur_body', None, 0.95, image=tex_k_body(), spec=0.1),
        'head': material('k_fur_head', None, 0.95, image=tex_k_head(), spec=0.1),
        'cheek': material('k_fur_cheek', None, 0.95, image=tex_k_cheek(), spec=0.1),
        'ear': material('k_ears', None, 0.7, image=tex_shell('k_ear_tex', (0.80, 0.60, 0.56), (0.74, 0.69, 0.64), (0.27, 0.24, 0.22)), spec=0.15),
        'pink': material('k_pink', 0xe6b0a8, 0.6, spec=0.25),
        'nose': material('k_nose', 0xc4847e, 0.45, spec=0.4),
        'eye': material('k_eyes', 0x050405, 0.08, spec=1.0),
        'mouth': material('k_mouth', 0x4a2026, 0.8),
        'whisker': material('k_whiskers', 0xd8d2ca, 0.5),
    }
    obs = []

    def add(ob, bone):
        obs.append(assign_group(ob, bone))
        return ob

    add(blob('k_body', K_BODY_C, K_BODY_R, M['body'], k_body_disp), 'body')
    add(blob('k_head', K_HEAD_C, K_HEAD_R, M['head'], k_head_disp, 52, 30), 'head')
    add(blob('k_tail', V(0, 0.176, 0.062), (0.013, 0.011, 0.011), M['body'], nlon=12, nlat=8), 'body')
    B = [('root', V(0, 0, 0), V(0, 0, 0.08), None),
         ('body', V(0, 0.015, 0.06), V(0, 0.015, 0.22), 'root'),
         ('head', V(0, -0.032, 0.180), V(0, -0.032, 0.33), 'root'),
         ('seat', V(0, -0.052, 0.368), V(0, -0.052, 0.40), 'head')]
    for s, sfx in ((1, '_L'), (-1, '_R')):
        # eyes: glossy black beads
        p, n = k_head_point(s * 43, 12, 0.011)
        add(blob('k_eye', p, (0.020, 0.020, 0.020), M['eye'], nlon=20, nlat=12), 'eye' + sfx)
        B.append(('eye' + sfx, p, p + V(0, 0, 0.03), 'head'))
        # cheek pouches (puff up while he talks)
        p, n = k_head_point(s * 60, -26, 0.050)
        add(blob('k_cheek', p, (0.046, 0.044, 0.041), M['cheek']), 'cheek' + sfx)
        B.append(('cheek' + sfx, p, p + V(0, 0, 0.03), 'head'))
        # ears: round, pink-tan inside, pale rim, dark back
        p, n = k_head_point(s * 56, 50, 0.010)
        nrm = (V(s * 0.55, -0.80, 0.25)).normalized()
        add(shell('k_ear', p + n * 0.010, nrm, V(s * 0.25, 0.10, 1.0), 0.031, 0.028, M['ear'], 0.006, 0.008), 'ear' + sfx)
        B.append(('ear' + sfx, p, p + V(0, 0, 0.03), 'head'))
        # front paws by the chest, feet in front
        pp = V(s * 0.040, -0.160, 0.150)
        add(blob('k_paw', pp, (0.016, 0.015, 0.019), M['pink']), 'paw' + sfx)
        for k in range(3):
            add(blob('k_toe', pp + V(s * 0.005 * (k - 1), -0.012, -0.013), (0.0050, 0.0058, 0.0055), M['pink'], nlon=10, nlat=6), 'paw' + sfx)
        B.append(('paw' + sfx, pp + V(0, 0.02, 0.030), pp + V(0, 0.02, 0.060), 'body'))
        add(blob('k_foot', V(s * 0.068, -0.100, 0.009), (0.021, 0.030, 0.010), M['pink']), 'body')
        # whiskers
        root, _ = k_head_point(s * 22, -14, 0.004)
        for k, (ang, rise) in enumerate(((10, 0.012), (0, 0.0), (-12, -0.010))):
            a = radians(ang)
            tip = root + V(s * 0.115 * cos(a), -0.030 + s * 0.0, rise - 0.004) + V(0, -0.02 * sin(abs(a)), 0)
            st = [(root.lerp(tip, t) + V(0, 0, -0.012 * t * t), 0.0013 * (1 - 0.7 * t), 0.0013 * (1 - 0.7 * t)) for t in np.linspace(0, 1, 5)]
            add(tube('k_whisker', st, ref=V(0, 0, 1), n=4, cap0=False, cap1=False, mat=M['whisker']), 'head')
    # nose and mouth
    tip, _ = k_head_point(0, -14, -0.002)
    add(blob('k_nose', tip + V(0, 0.004, 0.005), (0.011, 0.007, 0.008), M['nose']), 'head')
    mp = tip + V(0, 0.010, -0.0115)
    add(blob('k_mouth', mp, (0.0075, 0.0030, 0.0035), M['mouth'], nlon=16, nlat=8), 'mouth')
    B.append(('mouth', mp, mp + V(0, 0, 0.02), 'head'))
    rig = make_rig('Klopsi', B)
    return rig, join_skin('Klopsi_Body', obs, rig)


# ============================================================================================ Nanami
N_SPINE = [V(0, -0.080, 0.030), V(0, -0.045, 0.034), V(0, -0.005, 0.035), V(0, 0.035, 0.032), V(0, 0.068, 0.026),
           V(0, 0.098, 0.014), V(0, 0.125, -0.004), V(0, 0.148, -0.026), V(0, 0.166, -0.050), V(0, 0.178, -0.074)]
N_PROF = [(0.0, 0.020, 0.028), (0.10, 0.023, 0.038), (0.30, 0.025, 0.045), (0.46, 0.024, 0.041), (0.55, 0.022, 0.033),
          (0.66, 0.020, 0.027), (0.78, 0.016, 0.020), (0.88, 0.011, 0.013), (0.96, 0.006, 0.007), (1.0, 0.002, 0.002)]
N_SCALE = 0.62
N_TAIL0 = 0.55  # where along the spine the tail starts
N_HEAD_C, N_HEAD_R = V(0, -0.118, 0.036), (0.040, 0.052, 0.030)
N_ORANGE, N_YELLOW, N_PALE, N_SPOT = (0.93, 0.47, 0.10), (0.97, 0.62, 0.17), (0.98, 0.86, 0.78), (0.28, 0.14, 0.06)


def spots(P, rng, n, rmin, rmax, where=None):
    segs = []
    for _ in range(n):
        x, y = rng.uniform(0, P.w), rng.uniform(0, P.h)
        if where is not None and not where(x / P.w, y / P.h):
            continue
        r = rng.uniform(rmin, rmax)
        a = rng.uniform(0, pi)
        segs.append((x - cos(a) * r * 0.4, y - sin(a) * r * 0.4, x + cos(a) * r * 0.4, y + sin(a) * r * 0.4, r))
    return P.mask(segs, 0.8)


def tex_n_body():
    """Body + tail tube: u around (0 = top), v along (0 neck -> 1 tail tip)."""
    W, H = 512, 1024
    P = Paint(W, H, N_ORANGE)
    rng = np.random.default_rng(51)
    U, Vv = P.xx / W, P.yy / H
    top = np.cos(2 * pi * U)                                   # 1 on top, -1 on the belly
    col = np.broadcast_to(np.array(N_ORANGE, np.float32), (H, W, 3)).copy()
    col = mix(col, N_YELLOW, np.clip((0.55 - np.abs(top)) / 0.4, 0, 1) * 0.8)              # yellow flanks
    col = mix(col, N_PALE, np.clip((-top - 0.35) / 0.3, 0, 1))                             # pale belly
    col = mix(col, N_PALE, np.clip((0.12 - Vv) / 0.08, 0, 1) * 0.85)                      # pale neck
    tail = np.clip((Vv - N_TAIL0) / 0.06, 0, 1)
    col = mix(col, (0.99, 0.84, 0.60), tail * 0.55)                                        # paler tail
    bands = tail * np.clip(np.sin((Vv - N_TAIL0) * 2 * pi * 5.5) * 3 - 2, 0, 1) * (top > -0.3)
    col = mix(col, (1.0, 0.95, 0.88), bands * 0.6)
    P.a[..., :3] = col
    tub = spots(P, rng, 2600, 0.8, 1.6, lambda u, v: cos(2 * pi * u) > -0.2)
    P.blend(tub, (1.0, 0.86, 0.50), 0.55)                                                  # tubercles
    m = spots(P, rng, 950, 2.5, 5.5, lambda u, v: cos(2 * pi * u) > 0.05 + 0.15 * (v < N_TAIL0))
    P.blend(m * np.where(Vv > N_TAIL0, 1.0, 0.75), N_SPOT, 0.9)
    return P.image('nanami_body')


def tex_n_head():
    P, dx, dy, dz = dir_canvas(512, 256)
    rng = np.random.default_rng(52)
    col = np.broadcast_to(np.array(N_PALE, np.float32), (P.h, P.w, 3)).copy()
    col = mix(col, N_ORANGE, np.clip((dy - 0.15) / 0.4, 0, 1) * 0.8)                       # back of the head
    col = mix(col, (0.99, 0.78, 0.62), np.clip((dz - 0.2) / 0.5, 0, 1) * 0.4)
    P.a[..., :3] = col
    m = spots(P, rng, 900, 1.6, 3.2)
    P.blend(m * np.clip((dz + 0.05) / 0.25, 0, 1) * np.clip((0.97 + dy) / 0.1, 0, 1), N_SPOT, 0.85)
    # the smile: from the snout round to below the eyes, corners turned up
    az = np.arctan2(dx, -dy)
    el = np.arcsin(np.clip(dz, -1, 1))
    elm = -0.30 + 0.20 * (np.abs(az) / 1.35) ** 2
    line = np.exp(-((el - elm) / 0.022) ** 2) * (np.abs(az) < 1.40)
    P.blend(line, (0.42, 0.20, 0.14), 0.85)
    P.blend(np.exp(-((el - elm + 0.05) / 0.04) ** 2) * (np.abs(az) < 1.3), (0.97, 0.72, 0.66), 0.35)   # pink lips
    for s in (1, -1):
        P.blend(np.exp(-((az - s * 0.16) / 0.05) ** 2 - ((el - 0.02) / 0.05) ** 2), (0.35, 0.18, 0.12), 0.8)  # nostrils
    return P.image('nanami_head')


def n_head_disp(d, p):
    p.x *= 1 - 0.30 * clamp(-d.y, 0, 1) ** 1.5                 # narrower snout
    p.z += 0.006 * clamp(-d.y, 0, 1) * (1 if d.z > 0 else -0.4)
    p.y -= 0.006 * clamp(-d.y, 0, 1) ** 3                       # rounded nose
    return p


def n_head_point(az, el, inset=0.0):
    az, el = radians(az), radians(el)
    d = V(sin(az) * cos(el), -cos(az) * cos(el), sin(el))
    p = n_head_disp(d, N_HEAD_C + V(d.x * N_HEAD_R[0], d.y * N_HEAD_R[1], d.z * N_HEAD_R[2]))
    return p - (p - N_HEAD_C).normalized() * inset, (p - N_HEAD_C).normalized()


def build_nanami():
    M = {
        'body': material('n_skin_body', None, 0.6, image=tex_n_body(), spec=0.35),
        'head': material('n_skin_head', None, 0.6, image=tex_n_head(), spec=0.35),
        'pale': material('n_pale', 0xf6dccb, 0.6, spec=0.3),
        'eye': material('n_eyes', 0x1a1410, 0.05, spec=1.0),
        'lid': material('n_lids', 0xf4e3cc, 0.6, spec=0.2),
    }
    obs = []

    def add(ob, bone):
        obs.append(ob)
        if bone:
            assign_group(ob, bone)
        return ob

    # body + tail: one tube along the spine, weighted down the chain
    pts = catmull(N_SPINE, 44)
    L = [0.0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + (b - a).length)
    t = np.array(L) / L[-1]
    prof = np.array(N_PROF)
    st = [(p, float(np.interp(tt, prof[:, 0], prof[:, 1])), float(np.interp(tt, prof[:, 0], prof[:, 2])), 2.4) for p, tt in zip(pts, t)]
    body = tube('n_body', st, ref=V(0, 0, 1), n=24, cap0=True, cap1=True, mat=M['body'])
    chain = [('body', -0.10), ('body', 0.040), ('tail_1', 0.075), ('tail_2', 0.110), ('tail_3', 0.140), ('tail_4', 0.163), ('tail_5', 0.180)]
    P = vco(body)
    ys = [c[1] for c in chain]
    names = []
    for c in chain:
        if c[0] not in names:
            names.append(c[0])
    W = np.zeros((len(P), len(names)), np.float32)
    for k, (nm, _) in enumerate(chain):
        W[:, names.index(nm)] += np.interp(P[:, 1], ys, np.eye(len(chain))[k])
    for k, nm in enumerate(names):
        vg = body.vertex_groups.new(name=nm)
        for vi in np.nonzero(W[:, k] > 0.003)[0]:
            vg.add([int(vi)], float(W[vi, k]), 'REPLACE')
    add(body, None)
    # head
    add(blob('n_head', N_HEAD_C, N_HEAD_R, M['head'], n_head_disp, 48, 28), 'head')
    B = [('root', V(0, 0, 0), V(0, 0, 0.04), None),
         ('body', V(0, -0.010, 0.000), V(0, -0.010, 0.050), 'root'),
         ('head', V(0, -0.082, 0.022), V(0, -0.082, 0.070), 'root')]
    tail_pts = [V(0, 0.062, 0.028), V(0, 0.098, 0.014), V(0, 0.128, -0.006), V(0, 0.152, -0.030), V(0, 0.168, -0.054), V(0, 0.180, -0.080)]
    for k in range(5):
        B.append((f'tail_{k + 1}', tail_pts[k], tail_pts[k + 1], 'root' if k == 0 else f'tail_{k}'))
    for s, sfx in ((1, '_L'), (-1, '_R')):
        # big dark eyes with a pale lid ring
        p, n = n_head_point(s * 58, 24, 0.006)
        add(blob('n_eye', p, (0.0135, 0.0135, 0.0125), M['eye'], nlon=20, nlat=12), 'eye' + sfx)
        up = V(0, 0, 1)
        a1 = (up - up.dot(n) * n).normalized()
        a2 = n.cross(a1)
        ringc = p + n * 0.0060
        loop = [ringc + (a1 * cos(a) + a2 * sin(a)) * 0.0128 for a in np.linspace(0, 2 * pi, 24, endpoint=False)]
        rr = []
        for i, q in enumerate(loop):
            tng = (loop[(i + 1) % 24] - loop[i - 1]).normalized()
            rr.append(ring(q, n, tng.cross(n), 0.0030, 0.0030, 8))
        add(build_mesh('n_lid', rr, True, wrap=True, mat=M['lid']), 'eye' + sfx)
        B.append(('eye' + sfx, p, p + V(0, 0, 0.02), 'head'))
        # legs splayed, gripping
        for ly, fwd in ((-0.052, 1), (0.048, -1)):
            hip = V(s * 0.030, ly, 0.022)
            knee = V(s * 0.062, ly - fwd * 0.004, 0.012)
            foot = V(s * 0.074, ly - fwd * 0.012, -0.016)
            st = [(hip.lerp(knee, q), 0.0095 - 0.002 * q, 0.0085 - 0.002 * q) for q in np.linspace(0, 1, 5)] + \
                 [(knee.lerp(foot, q), 0.0075 - 0.0015 * q, 0.0070 - 0.0015 * q) for q in np.linspace(0.2, 1, 4)]
            add(tube('n_leg', st, ref=V(0, 0, 1), n=10, mat=M['pale']), 'body')
            for k in range(5):
                a = radians(-60 + 30 * k) * (1 if fwd > 0 else -1)
                dirv = V(s * sin(a + s * 0.3) * 0.6 + s * 0.4, -fwd * cos(a) * 0.9, -0.15).normalized()
                st = [(foot + dirv * (0.013 * q), 0.0026 * (1 - 0.3 * q), 0.0022 * (1 - 0.3 * q)) for q in np.linspace(0, 1, 4)]
                add(tube('n_toe', st, ref=V(0, 0, 1), n=6, mat=M['pale']), 'body')
    rig = make_rig('Nanami', B)
    body = join_skin('Nanami_Body', obs, rig)
    # designed at gecko-plush size, shrunk to fit on Klopsi's head
    rig.scale = (N_SCALE,) * 3
    for o in bpy.context.view_layer.objects:
        o.select_set(o in (rig, body))
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return rig, body


# ============================================================================================ export / previews
def export_pet(name, rig, body):
    global NAME
    NAME = name
    os.makedirs(OUT, exist_ok=True)
    glb = os.path.join(OUT, name + '.glb')
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    rig.select_set(True)
    body.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=glb, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
        export_animations=False, export_skins=True, export_def_bones=False, export_cameras=False,
        export_lights=False, export_image_format='AUTO')
    check_glb(glb)


def pose_bone(rig, b, rot=(0, 0, 0), scale=None):
    pb = rig.pose.bones[b]
    pb.rotation_mode = 'XYZ'
    pb.rotation_euler = [radians(a) for a in rot]
    if scale is not None:
        pb.scale = scale


def render_pets(k_rig, n_rig, outdir):
    os.makedirs(outdir, exist_ok=True)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('preview')
    sc.world = w
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = (0.20, 0.20, 0.23, 1)
    bg.inputs[1].default_value = 0.6
    make_obj('floor', [V(-3, -3, 0), V(3, -3, 0), V(3, 3, 0), V(-3, 3, 0)], [(0, 1, 2, 3)], mat=material('floor', 0x5a5a62, 0.9))

    def light(name, loc, energy, size):
        ld = bpy.data.lights.new(name, 'AREA')
        ld.energy, ld.size = energy, size
        ob = bpy.data.objects.new(name, ld)
        sc.collection.objects.link(ob)
        ob.location = loc
        ob.rotation_euler = (V(0, 0, 0.25) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

    light('key', (-0.8, -1.2, 1.3), 60, 1.0)
    light('fill', (1.2, -0.9, 0.7), 25, 1.2)
    light('rim', (0.3, 1.3, 1.2), 70, 0.8)
    cam_d = bpy.data.cameras.new('cam')
    cam_d.lens, cam_d.sensor_fit, cam_d.sensor_height = 70, 'VERTICAL', 24
    cam = bpy.data.objects.new('cam', cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam
    half = math.atan(12 / 70)
    # Nanami rides on the seat bone, as in the game
    n_rig.parent = k_rig
    n_rig.parent_type = 'BONE'
    n_rig.parent_bone = 'seat'
    seat = k_rig.data.bones['seat']
    n_rig.matrix_world = Matrix.Translation(k_rig.matrix_world @ seat.head_local)
    tmp = os.path.join(outdir, '_tiles')
    os.makedirs(tmp, exist_ok=True)

    def shoot(path, az, target, frame_h, el=0.12, rx=640, ry=640):
        sc.render.resolution_x, sc.render.resolution_y = rx, ry
        d = frame_h / 2 / math.tan(half)
        t = Vector(target)
        cam.location = t + V(sin(radians(az)), -cos(radians(az)), el).normalized() * d
        cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        return path

    tiles = [shoot(os.path.join(tmp, f'turn_{az}.png'), az, (0, 0, 0.27), 0.62) for az in (0, 35, 90, 180)]
    sheet(tiles, 4, os.path.join(outdir, 'pets_turnaround.png'))
    tiles = [shoot(os.path.join(tmp, f'k_face_{az}.png'), az, (0, -0.06, 0.27), 0.30, 0.05) for az in (0, 30, 70)]
    tiles += [shoot(os.path.join(tmp, f'n_face_{az}.png'), az, (0, -0.07, 0.40), 0.16, 0.25) for az in (0, 40, 90)]
    sheet(tiles, 3, os.path.join(outdir, 'pets_faces.png'))
    # expressions / animation poses (what the game does with the bones)
    tiles = []
    poses = {
        'talk': lambda: ([pose_bone(k_rig, 'cheek' + s, scale=(1.3, 1.3, 1.3)) for s in ('_L', '_R')],
                         pose_bone(k_rig, 'mouth', scale=(1, 3.2, 1)), pose_bone(k_rig, 'head', (6, 0, 0))),
        'blink': lambda: ([pose_bone(k_rig, 'eye' + s, scale=(1, 0.12, 1)) for s in ('_L', '_R')],
                          [pose_bone(n_rig, 'eye' + s, scale=(1, 0.15, 1)) for s in ('_L', '_R')]),
        'look': lambda: (pose_bone(k_rig, 'head', (0, 22, 0)), pose_bone(n_rig, 'head', (0, -40, 0)),
                         [pose_bone(n_rig, f'tail_{k}', (0, 0, 12)) for k in range(1, 6)]),
        'paws': lambda: ([pose_bone(k_rig, 'paw' + s, (-35, 0, 0)) for s in ('_L', '_R')],
                         [pose_bone(n_rig, f'tail_{k}', (0, 0, -14)) for k in range(1, 6)]),
    }
    for name, fn in poses.items():
        for r in (k_rig, n_rig):
            for pb in r.pose.bones:
                pb.rotation_mode = 'XYZ'
                pb.rotation_euler = (0, 0, 0)
                pb.scale = (1, 1, 1)
        fn()
        bpy.context.view_layer.update()
        tiles.append(shoot(os.path.join(tmp, f'pose_{name}.png'), 25, (0, -0.02, 0.24), 0.52, 0.15))
    sheet(tiles, 4, os.path.join(outdir, 'pets_poses.png'))


def main():
    clear_scene()
    k_rig, k_body = build_klopsi()
    n_rig, n_body = build_nanami()
    if OPTS['export']:
        export_pet('klopsi', k_rig, k_body)
        export_pet('nanami', n_rig, n_body)
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'pets.blend'), compress=True)
    if OPTS['render']:
        render_pets(k_rig, n_rig, os.path.abspath(OPTS['render']))
    print('[pets] done')


NAME = 'pets'
if not globals().get('NO_MAIN'):
    main()

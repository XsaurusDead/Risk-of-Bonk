"""
Nico - generator for the Reel of Us player model, in the same style as Eileen.

Runs eileen.py as a library (same rig, weights, clips, export and previews) and replaces what makes
Nico Nico: male proportions, his face (blue-grey eyes, ginger chevron moustache, stubble, ears),
the messy short crop with a heavy piecey fringe, the black camp-collar bowling shirt with the white
double stripes, the tattoo on his right forearm, dark trousers and sneakers.

  blender -b --factory-startup -P duo/tools/blender/nico.py -- [--out DIR] [--render DIR] [--no-export]

Writes duo/assets/models/nico.glb and nico.blend. Conventions as in eileen.py (Z-up, faces -Y, his
left is +X; exported Y-up facing +Z). All textures are painted by this script.
"""
import os

AS_LIBRARY = True
_lib = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'eileen.py')
exec(compile(open(_lib, encoding='utf-8').read(), _lib, 'exec'), globals())

NAME = 'nico'
HEIGHT = 1.70  # m, sole to top of hair (matches LOOKS.nico in js/models.js)

SKIN = 0xe7bba3
SHIRT = 0x111114
PANTS = 0x18191e
IRIS = 0x7d93a0  # blue-grey
HAIR_RGB = (0.085, 0.060, 0.047)  # dark brown
STACHE = (0.37, 0.205, 0.12)  # ginger / auburn
WHITE = (0.92, 0.92, 0.89)
ARM_EXTRA = 5.0  # arms hang a little further out than hers (broader, boxier shirt)


# ============================================================================================ skeleton
def build_joints():
    J['root'] = (V(0, 0, 0), V(0, 0, 0.12), None)
    J['hips'] = (V(0, 0.005, 0.86), V(0, 0.005, 0.98), 'root')
    J['spine'] = (V(0, 0.005, 0.98), V(0, 0.0, 1.10), 'hips')
    J['chest'] = (V(0, 0.0, 1.10), V(0, 0.008, 1.25), 'spine')
    J['neck'] = (V(0, 0.012, 1.25), V(0, 0.010, 1.37), 'chest')
    J['head'] = (V(0, 0.010, 1.37), V(0, 0.010, 1.535), 'neck')
    J['hair_1'] = (V(0, 0.085, 1.40), V(0, 0.125, 1.30), 'head')
    J['hair_2'] = (V(0, 0.125, 1.30), V(0, 0.150, 1.22), 'hair_1')
    a = radians(SHOULDER_ANGLE)
    for s, sfx in ((1, '_L'), (-1, '_R')):
        S = V(s * 0.166, 0.0, 1.200)
        d = V(s * sin(a), 0, -cos(a))
        E = S + d * 0.275
        W = E + d * 0.240
        T = W + d * 0.175
        J['shoulder' + sfx] = (V(s * 0.028, 0.0, 1.228), S, 'chest')
        J['upper_arm' + sfx] = (S, E, 'shoulder' + sfx)
        J['forearm' + sfx] = (E, W, 'upper_arm' + sfx)
        J['hand' + sfx] = (W, T, 'forearm' + sfx)
        H, K, A = V(s * 0.093, 0.0, 0.80), V(s * 0.090, -0.004, 0.46), V(s * 0.088, 0.014, 0.125)
        J['thigh' + sfx] = (H, K, 'hips')
        J['shin' + sfx] = (K, A, 'thigh' + sfx)
        J['foot' + sfx] = (A, V(s * 0.089, -0.135, 0.040), 'shin' + sfx)


init_skeleton()

# shirt: (z, half depth, half width, y offset) - boxy bowling shirt, worn open at the neck
SHIRT_T = [
    (0.745, 0.117, 0.183, -0.004),
    (0.820, 0.114, 0.177, -0.006),
    (0.950, 0.110, 0.169, -0.006),
    (1.030, 0.110, 0.172, -0.005),
    (1.100, 0.112, 0.178, -0.004),
    (1.160, 0.110, 0.182, -0.003),
    (1.215, 0.100, 0.181, -0.001),
    (1.245, 0.086, 0.169, 0.000),
    (1.266, 0.067, 0.112, 0.004),
    (1.280, 0.055, 0.064, 0.008),
]
SHIRT_HEM = 0.747
SHIRT_EX = 2.8

# trousers (the leg tubes are the trousers): straight, a little loose
LEG_T = [(0.88, 0.084, 0.072), (0.80, 0.089, 0.077), (0.74, 0.090, 0.082), (0.66, 0.087, 0.085),
         (0.58, 0.082, 0.083), (0.50, 0.076, 0.078), (0.42, 0.072, 0.074), (0.34, 0.069, 0.071),
         (0.26, 0.067, 0.069), (0.18, 0.066, 0.068), (0.13, 0.066, 0.068), (0.10, 0.067, 0.069)]

ARM_PROF = [(0.015, 0.047, 0.045), (0.04, 0.054, 0.051), (0.08, 0.053, 0.050), (0.17, 0.047, 0.045),
            (0.255, 0.040, 0.038), (0.285, 0.041, 0.039), (0.33, 0.045, 0.042), (0.42, 0.037, 0.034),
            (0.49, 0.031, 0.026), (0.505, 0.030, 0.024), (0.52, 0.030, 0.022)]

# ============================================================================================ head
NOSE_Z, MOUTH_Z, CHIN_Z = 1.384, 1.354, 1.317
EYE_IN = (0.0160, 1.4250)
EYE_OUT = (0.0480, 1.4264)
IRIS_C = (0.0322, 1.4262)
IRIS_R = 0.0061
BROW_X = (0.0105, 0.0560)
FRINGE_Z = 1.452  # the fringe ends a little above the brows


def head_base(u):
    x, y, z = u
    t = sstep(0.1, -1.0, z)
    sx = 0.076 * (1 - 0.21 * t ** 1.4) * (1 + 0.03 * (1 - z * z))
    if y < 0:
        fz = float(np.interp(z, [-1.0, -0.97, -0.90, -0.75, -0.58, -0.25], [2.25, 2.25, 1.93, 1.40, 1.14, 1.0]))
        sy = 0.090 * (1 - 0.10 * t) * (1 + 0.12 * x * x) * (1 + (fz - 1) * max(0.0, 1 - 1.5 * x * x))
    else:
        sy = 0.101 * (1 - 0.50 * t ** 1.1)
    # jaw: below the ears the head ends higher than at the chin, so the jaw line rises to the ear
    zl = 0.111 * (1 - 0.36 * sstep(-0.45, 0.40, y))
    return HC + V(x * sx, y * sy, z * (0.118 if z > 0 else zl))


def face_disp(xw, zw):
    """Relief (negative = forwards): a long straight nose, deeper sockets under a stronger brow,
    a moustache over the upper lip, a defined chin."""
    ax = abs(xw)
    s = clamp((1.440 - zw) / (1.440 - NOSE_Z), 0, 1)
    amt = (0.0040 + 0.0168 * s ** 1.4) * sstep(1.449, 1.432, zw) if zw > NOSE_Z else 0.0192 * exp(-((NOSE_Z - zw) / 0.0062) ** 2)
    sig = 0.0050 + 0.0042 * s
    dy = -amt * exp(-(xw / sig) ** 2)
    dy -= 0.0026 * g2(ax - 0.0104, 0.0042, zw - (NOSE_Z + 0.002), 0.0040)   # nostril wings
    dy += 0.0050 * g2(ax - EYE_X, 0.0150, zw - EYE_Z, 0.0095)                # eye sockets
    dy -= 0.0018 * g2(ax - 0.0322, 0.0110, zw - 1.4262, 0.0050)              # eyeball under the lids
    dy -= 0.0032 * g2(ax - 0.026, 0.024, zw - (EYE_Z + 0.019), 0.0065)       # brow ridge
    dy -= 0.0022 * g2(ax - 0.044, 0.016, zw - 1.400, 0.014)                  # cheekbones
    dy -= 0.0030 * g2(xw, 0.024, zw - (MOUTH_Z + 0.002), 0.016)              # mouth area
    dy -= 0.0017 * g2(xw, 0.018, zw - (MOUTH_Z + 0.0095), 0.0050)            # moustache
    dy -= 0.0008 * g2(xw, 0.0110, zw - (MOUTH_Z + 0.0030), 0.0028)           # upper lip
    dy -= 0.0019 * g2(xw, 0.0110, zw - (MOUTH_Z - 0.0042), 0.0034)           # lower lip
    dy += 0.0006 * g2(xw, 0.0145, zw - MOUTH_Z, 0.0008)                      # lip line
    dy -= 0.0095 * g2(xw, 0.017, zw - (CHIN_Z + 0.001), 0.011)               # chin
    dy += 0.0020 * g2(xw, 0.013, zw - (MOUTH_Z - 0.0120), 0.0040)            # under-lip crease
    return dy


def eye_lids(xl):
    """Upper and lower lid z at |x| = xl: a calm, slightly hooded almond, no upturn."""
    t = np.clip((xl - EYE_IN[0]) / (EYE_OUT[0] - EYE_IN[0]), 0, 1)
    base = EYE_IN[1] + (EYE_OUT[1] - EYE_IN[1]) * t
    up = base + 0.0050 * np.clip(np.sin(pi * t ** 0.95), 0, 1) ** 0.9
    lo = base - 0.0033 * np.clip(np.sin(pi * t ** 1.05), 0, 1)
    return t, up, lo


def brow_line(b):
    """Brow centre z and half thickness along b in [0, 1] (inner -> tail): thick and fairly straight."""
    b = np.asarray(b, np.float32)
    zc = 1.4392 + 0.0030 * np.sin(pi / 2 * np.clip(b / 0.55, 0, 1)) - 0.0018 * np.clip((b - 0.62) / 0.38, 0, 1) ** 1.2
    h = np.interp(b, [0, 0.15, 0.6, 0.88, 1.0], [0.0033, 0.0036, 0.0031, 0.0021, 0.0009])
    return zc, h


_head_base_mesh = build_head


def build_head(M):
    hit = _head_base_mesh(M)
    for s in (1, -1):
        build_ear(M, s)
    return hit


def build_ear(M, s):
    """A cupped shell: the front (outer) side is hollow with a raised rim, the back bulges to the head."""
    c0 = hp(s * 97, -3, 0.0)
    nrm = V(s * cos(radians(24)), -sin(radians(24)), 0)    # the bowl faces out and a little forward
    up = V(0, 0.22, 1.0)
    up = (up - up.dot(nrm) * nrm).normalized()
    wd = up.cross(nrm).normalized()
    if wd.y < 0:
        wd = -wd                                            # across the ear, towards the back
    c = c0 + nrm * 0.0022 + wd * 0.0060
    H2, W2 = 0.0285, 0.0160
    na = 26
    rings = []

    def ring_at(r, depth):
        pts = []
        for i in range(na):
            a = 2 * pi * i / na
            ca, sa = cos(a), sin(a)
            w = W2 * (1 - 0.30 * max(0.0, -sa)) * (1 + 0.08 * max(0.0, sa))   # lobe narrower, top wider
            h = H2 * (1 - 0.06 * max(0.0, -ca))
            pts.append(c + wd * (w * r * ca) + up * (h * r * sa) + nrm * depth)
        return pts

    for r in np.linspace(0.10, 1.0, 8):           # outer side, centre -> rim: a cup with a rolled rim
        rings.append(ring_at(r, 0.0012 + 0.0052 * r ** 4))
    for r in np.linspace(1.0, 0.10, 8)[1:]:       # back side, rim -> centre, bulging towards the skull
        rings.append(ring_at(r, 0.0064 - 0.0068 * (1 - r * r) ** 0.5))
    ob = build_mesh('ear', rings, True, True, True, mat=M['ear'])
    orient_out(ob, c - nrm * 0.02)
    part(ob, ('rigid', 'head'))


# ============================================================================================ textures
def tex_face():
    """Painted face: fair skin with rosy cheeks, blue-grey eyes, thick brows, ginger chevron moustache,
    light stubble, sideburns, natural lips."""
    W, H = FACE_W, FACE_H
    P = Paint(W, H, hex_srgb(SKIN))
    X = P.xx / W * 0.16 - 0.08
    Z = P.yy / H * 0.26 + 1.29
    k = W / 0.16
    AX = np.abs(X)

    def px(x, z):
        return ((x + 0.08) / 0.16 * W, (z - 1.29) / 0.26 * H)

    def g(cx, cz, sx, sz):
        return np.exp(-(((X - cx) / sx) ** 2 + ((Z - cz) / sz) ** 2))

    def aa(d, w=1.0):
        return np.clip(d * k / w + 0.5, 0, 1)

    rng = np.random.default_rng(31)
    n = np.kron(rng.random((H // 4 + 1, W // 4 + 1)).astype(np.float32), np.ones((4, 4), np.float32))[:H, :W]
    front = np.clip((0.062 - AX) / 0.010, 0, 1)
    P.a[..., :3] *= (1.0 + (0.06 * P.soften(n, 2) - 0.03) * front)[..., None]
    # ---- skin shading
    P.blend(g(0, 1.47, 0.05, 0.03), (0.97, 0.85, 0.77), 0.22)
    P.blend(np.clip((AX - 0.052) / 0.025, 0, 1), (0.76, 0.54, 0.48), 0.40)
    for s in (1, -1):
        P.blend(g(s * 0.043, 1.399, 0.017, 0.013), (0.92, 0.58, 0.55), 0.24)   # rosy cheeks
        P.blend(g(s * 0.033, 1.4362, 0.017, 0.0042), (0.72, 0.52, 0.47), 0.24)  # under the brow bone
        P.blend(g(s * 0.034, 1.4188, 0.013, 0.0036), (0.76, 0.53, 0.50), 0.24)  # under the eyes
        P.blend(g(s * 0.0094, 1.405, 0.0030, 0.016), (0.72, 0.50, 0.45), 0.26)  # nose sides
    P.blend(g(0, 1.391, 0.0068, 0.0068), (0.94, 0.63, 0.58), 0.24)              # nose tip
    P.blend(g(0, 1.413, 0.0020, 0.019), (1.0, 0.93, 0.88), 0.20)                # bridge highlight
    P.blend(g(-0.001, 1.3885, 0.0030, 0.0026), (1.0, 0.95, 0.92), 0.30)        # tip highlight
    P.blend(g(0, MOUTH_Z - 0.0118, 0.011, 0.0028), (0.66, 0.45, 0.41), 0.26)   # under the lip
    P.blend(g(0, CHIN_Z + 0.004, 0.009, 0.005), (0.98, 0.86, 0.79), 0.16)      # chin highlight
    P.blend(np.clip((1.332 - Z) / 0.012, 0, 1) * np.clip((AX - 0.018) / 0.03, 0, 1), (0.66, 0.46, 0.41), 0.30)
    P.blend(np.exp(-((Z - (FRINGE_Z - 0.003)) / 0.005) ** 2) * (AX < 0.064), (0.60, 0.43, 0.38), 0.32)
    P.blend(np.clip((Z - FRINGE_Z) / 0.008, 0, 1), (0.58, 0.42, 0.37), 0.42)
    # ---- stubble: soft ginger-brown shadow plus fine dots over jaw, chin and lower cheeks
    zb = 1.366 + 0.95 * np.maximum(AX - 0.024, 0)
    beard = np.clip((zb - Z) / 0.007, 0, 1) * np.clip((Z - 1.296) / 0.008, 0, 1) * np.clip((0.058 - AX) / 0.008, 0, 1)
    P.blend(beard, (0.74, 0.56, 0.46), 0.14)
    dots = P.soften((rng.random((H, W)) > 0.80).astype(np.float32), 1)
    P.blend(beard * dots, (0.50, 0.34, 0.24), 0.40)
    # nostrils
    for s in (1, -1):
        dx, dz = X - s * 0.0064, Z - (NOSE_Z - 0.0040)
        a = s * 0.35
        u, v = dx * cos(a) + dz * sin(a), -dx * sin(a) + dz * cos(a)
        m = np.clip((1 - (u / 0.0021) ** 2 - (v / 0.0009) ** 2) * 4, 0, 1)
        P.blend(P.soften(m, 2), (0.48, 0.29, 0.26), 0.55)
    P.blend(g(0, NOSE_Z - 0.0058, 0.0068, 0.0015), (0.58, 0.38, 0.34), 0.30)  # under the nose
    # ---- eyes
    for s in (1, -1):
        xl = s * X
        t, up, lo = eye_lids(xl)
        inx = (xl > EYE_IN[0]) & (xl < EYE_OUT[0])
        crease = up + 0.0036 + 0.0008 * np.sin(pi * t)
        zone = ssa(0.0150, 0.0185, xl) * ssa(0.0560, 0.0500, xl)
        lid = np.clip((Z - up) * k / 2, 0, 1) * np.clip((crease + 0.0010 - Z) * k / 6, 0, 1) * zone
        P.blend(lid, (0.80, 0.58, 0.54), 0.30)                                               # lid skin
        P.blend(np.exp(-((Z - crease) / 0.0010) ** 2) * zone, (0.55, 0.37, 0.34), 0.34)       # crease
        P.blend(g(s * 0.0190, 1.4262, 0.0020, 0.0020), (0.95, 0.72, 0.68), 0.22)               # pink inner corner
        open_m = aa(up - Z, 0.9) * aa(Z - lo, 0.9) * inx
        E = np.empty((H, W, 3), np.float32)
        E[:] = (0.92, 0.89, 0.87)
        E = mix(E, (0.82, 0.70, 0.68), (np.abs(t - 0.5) * 2) ** 2 * 0.7)
        ix, iz = s * IRIS_C[0], IRIS_C[1]
        d = np.hypot(X - ix, Z - iz)
        ang = np.arctan2(Z - iz, X - ix)
        r = d / IRIS_R
        streak = np.interp(ang, np.linspace(-pi, pi, 64), 0.75 + 0.5 * rng.random(64))
        col = np.empty((H, W, 3), np.float32)
        col[:] = hex_srgb(IRIS)
        col *= (0.82 + 0.30 * streak * np.sin(ang * 31) ** 2)[..., None]
        col = mix(col, (0.66, 0.74, 0.76), np.exp(-((r - 0.50) / 0.20) ** 2) * 0.55)     # pale inner ring
        col = mix(col, (0.62, 0.56, 0.40), np.exp(-((r - 0.34) / 0.10) ** 2) * 0.35)     # a little warm round the pupil
        col = mix(col, (0.16, 0.21, 0.25), np.clip((r - 0.80) / 0.20, 0, 1))             # dark limbal ring
        E = mix(E, col, aa(IRIS_R - d, 1.0))
        E = mix(E, (0.02, 0.02, 0.025), aa(0.0020 - d, 0.8))
        E = mix(E, (0.18, 0.13, 0.12), np.exp(-(up - Z) / 0.0017) * 0.62)
        E = mix(E, (0.86, 0.55, 0.52), g(s * 0.0185, 1.4255, 0.0014, 0.0010) * 0.7)
        E = mix(E, (1, 1, 1), aa(0.00095 - np.hypot(X - (ix - 0.0017), Z - (iz + 0.0015)), 0.7) * 0.95)
        E = mix(E, (1, 1, 1), aa(0.00045 - np.hypot(X - (ix + 0.0016), Z - (iz - 0.0018)), 0.7) * 0.6)
        P.blend(open_m, E)
        # natural lash lines
        ts = np.linspace(0.02, 1.0, 40)
        xs = EYE_IN[0] + ts * (EYE_OUT[0] - EYE_IN[0])
        _t, ups, los = eye_lids(xs)
        rr = 0.00042 + 0.00045 * np.sin(pi * np.clip(ts * 0.9 + 0.1, 0, 1))
        upl = poly_segs([px(s * x, z + 0.0002) for x, z in zip(xs, ups)], list(rr * k))
        lash = []
        for q in np.linspace(0.25, 0.97, 9):
            x0 = EYE_IN[0] + q * (EYE_OUT[0] - EYE_IN[0])
            _q, u0, _l = eye_lids(np.array([x0]))
            z0 = float(u0[0]) + 0.0004
            ang_l = radians(lerp(15, 55, q))
            lash += poly_segs([px(s * x0, z0), px(s * (x0 + sin(ang_l) * 0.0011), z0 + cos(ang_l) * 0.0010)], [0.00016 * k, 0.00005 * k])
        P.blend(np.maximum(P.mask(upl, 1.0), P.mask(lash, 0.9)), (0.07, 0.05, 0.05), 0.92)
        lowl = poly_segs([px(s * x, z - 0.0003) for x, z, q in zip(xs, los, ts) if q > 0.15],
                         [0.00030 * k for q in ts if q > 0.15])
        P.blend(P.soften(P.mask(lowl, 1.5), 2), (0.45, 0.30, 0.28), 0.45)
        # brows: dark brown fill + drawn hairs
        b = (xl - BROW_X[0]) / (BROW_X[1] - BROW_X[0])
        zc, hh = brow_line(np.clip(b, 0, 1))
        bm = aa(hh - np.abs(Z - zc), 0.8) * np.clip(b * 10, 0, 1) ** 1.2 * (b <= 1.0)
        P.blend(bm, (0.17, 0.12, 0.09), 0.70)
        hairs = []
        for _ in range(300):
            bb = rng.uniform(0.0, 1.0)
            zc1, h1 = brow_line(bb)
            x0 = BROW_X[0] + bb * (BROW_X[1] - BROW_X[0])
            z0 = float(zc1) + rng.uniform(-0.95, 0.8) * float(h1)
            ang_h = radians(78 if bb < 0.12 else (26 if bb < 0.6 else -12)) + rng.normal(0, 0.15)
            L = rng.uniform(0.0024, 0.0038)
            hairs += poly_segs([px(s * x0, z0), px(s * (x0 + cos(ang_h) * L), z0 + sin(ang_h) * L)], [0.00019 * k, 0.00008 * k])
        hm = P.mask(hairs, 0.8) * np.clip(P.soften(bm, 3) * 1.6, 0, 1)
        P.blend(hm, (0.06, 0.04, 0.035), 0.85)
    # ---- lips: natural pink, thin upper lip (half under the moustache), fuller lower lip
    w = 0.0152
    xn = X / w
    inl = np.abs(xn) < 1
    q = np.clip(1 - xn ** 2, 0, 1)
    mid = MOUTH_Z + 0.0002 * q
    top = MOUTH_Z + 0.0004 + 0.0040 * q ** 0.7 + 0.0005 * np.exp(-((AX - 0.0045) / 0.0030) ** 2)
    bot = MOUTH_Z - 0.0002 - 0.0076 * q ** 0.6
    upm = aa(top - Z, 0.8) * aa(Z - mid, 0.6) * inl
    lom = aa(mid - Z, 0.6) * aa(Z - bot, 0.8) * inl
    Lc = np.empty((H, W, 3), np.float32)
    Lc[:] = (0.80, 0.50, 0.48)
    Lc = mix(Lc, (0.68, 0.40, 0.39), (Z > mid).astype(np.float32))
    Lc = mix(Lc, (0.92, 0.68, 0.65), g(0, MOUTH_Z - 0.0040, 0.008, 0.0024) * 0.55)
    Lc = mix(Lc, (0.62, 0.38, 0.36), np.exp(-((Z - bot) / 0.0005) ** 2) * 0.35)
    P.blend(np.maximum(upm, lom) * (0.55 + 0.45 * q), Lc, 0.90)
    P.blend(np.exp(-((Z - mid) / 0.00032) ** 2) * inl * np.clip(q * 4, 0, 1), (0.45, 0.24, 0.23), 0.60)
    for s in (1, -1):
        P.blend(g(s * w, MOUTH_Z, 0.0014, 0.0010), (0.48, 0.30, 0.27), 0.35)
    # ---- moustache: a thick chevron from under the nose over the lip, a little past the corners
    def stache_top(ax):
        return NOSE_Z - 0.0048 - 0.0012 * np.exp(-(ax / 0.004) ** 2) - 0.0060 * (ax / 0.022) ** 1.6 - 0.0060 * ssa(0.014, 0.0242, ax)

    def stache_bot(ax):
        return MOUTH_Z + 0.0024 + 0.0010 * np.exp(-(ax / 0.005) ** 2) - 0.0062 * (np.minimum(ax, 0.025) / 0.022) ** 2.2

    ztop, zbot = stache_top(AX), stache_bot(AX)
    ends = np.clip((0.0245 - AX) / 0.0020, 0, 1)
    sm = np.clip((ztop - Z) * k / 1.2, 0, 1) * np.clip((Z - zbot) * k / 1.5, 0, 1) * ends
    P.blend(P.soften(sm, 1), STACHE, 0.95)
    P.blend(sm * np.clip((Z - zbot) / 0.010, 0, 1) * np.clip(1 - AX / 0.02, 0, 1), (0.64, 0.40, 0.24), 0.35)   # lighter at the top middle
    P.blend(sm * np.clip((zbot + 0.0025 - Z) / 0.0025, 0, 1), (0.30, 0.15, 0.08), 0.35)                     # darker ends of the hairs
    strokes_dark, strokes_lite = [], []
    for _ in range(420):
        x0 = rng.uniform(-0.021, 0.021)
        sgn = 1 if x0 >= 0 else -1
        zt, zbm = float(stache_top(abs(x0))), float(stache_bot(abs(x0)))
        if zt <= zbm:
            continue
        z0 = rng.uniform(zbm, zt)
        ang = radians(lerp(78, 32, min(abs(x0) / 0.021, 1.0)))       # strands comb down and outwards
        L = rng.uniform(0.0025, 0.0042)
        seg = poly_segs([px(x0, z0), px(x0 + sgn * cos(ang) * L, z0 - sin(ang) * L)], [0.00020 * k, 0.00007 * k])
        (strokes_dark if rng.random() < 0.55 else strokes_lite).extend(seg)
    P.blend(P.mask(strokes_dark, 0.8) * P.soften(sm, 2), (0.33, 0.16, 0.08), 0.65)
    P.blend(P.mask(strokes_lite, 0.8) * P.soften(sm, 2), (0.80, 0.52, 0.32), 0.45)
    return P.image('face_skin')


def tex_hair():
    """Strand atlas with alpha: left half short tufts with pointed, piecey tips; right half the
    fringe (separate clumps of uneven length with gaps). v = 1 at the roots; v > 0.86 is opaque."""
    W = H = 1024
    P = Paint(W, H, HAIR_RGB)
    rng = np.random.default_rng(17)
    V_ = P.yy / H
    alpha = np.ones((H, W), np.float32)
    col = np.zeros((H, W, 3), np.float32)
    for x0, x1, tuft in ((0, 512, True), (512, 1024, False)):
        x = x0
        while x < x1:
            cw = int(rng.integers(10, 26) if tuft else rng.integers(8, 22))
            xb = min(x + cw, x1)
            shade = rng.uniform(0.75, 1.25)
            if tuft:
                end, taper = rng.uniform(0.02, 0.20), rng.uniform(0.25, 0.42)
            else:
                end = rng.uniform(0.02, 0.30) if rng.random() > 0.15 else rng.uniform(0.40, 0.55)
                taper = rng.uniform(0.18, 0.34)
            for c in range(x, xb):
                f = abs((c - x + 0.5) / max(xb - x, 1) * 2 - 1)
                strand = rng.random()
                e = end + taper * f ** 1.3 + 0.04 * rng.random() * (strand > 0.7)
                alpha[:, c] = np.clip((V_[:, c] - e) * H / 2.5, 0, 1)
                base = np.array(HAIR_RGB) * shade * (0.75 + 0.5 * strand)
                hi = np.array((0.17, 0.12, 0.085)) * strand ** 2
                sheen = 0.30 * np.exp(-((V_[:, c] - 0.60) / 0.12) ** 2) * (0.3 + 0.7 * strand) ** 2
                root = 0.70 + 0.30 * np.clip((1.0 - V_[:, c]) / 0.35, 0, 1)
                col[:, c] = (base + hi * 0.6 + np.outer(sheen, (0.15, 0.11, 0.08))) * root[:, None]
            x = xb
    col *= (0.85 + 0.15 * (1 - np.abs(np.sin(P.xx / W * pi * 90))))[..., None]
    P.a[..., :3] = col
    P.a[..., 3] = alpha
    return P.image('hair_strands', alpha=True)


SHIRT_TEX = (1024, 1600, 2400.0, 0.2133, 0.62)  # w, h, px per metre, half width, z of row 0
STRIPES_X = (0.068, 0.081)  # the two white stripes on each front panel (centre lines)
BUTTONS_Z = (0.815, 0.905, 0.995, 1.085)
V_PT = (0.004, 1.150)  # bottom of the open neck (V)
V_TOP = (0.050, 1.277)
NECK_CUT = 1.236  # above this the shirt front inside the V is cut away (the real neck / torso shows)


def tex_shirt():
    """Black bowling shirt front: white double stripes, buttons, the open neck (skin, a small chest
    tattoo) and an unreadable white script embroidery on his right chest."""
    W, H, S, X0, Z0 = SHIRT_TEX
    P = Paint(W, H, hex_srgb(SHIRT))
    rng = np.random.default_rng(4)
    n = np.kron(rng.random((H // 8 + 1, W // 8 + 1)).astype(np.float32), np.ones((8, 8), np.float32))[:H, :W]
    P.a[..., :3] *= (0.90 + 0.18 * P.soften(n, 6))[..., None]
    X = P.xx / S - X0
    Z = P.yy / S + Z0

    def px(x, z):
        return ((x + X0) * S, (z - Z0) * S)

    def aa(d, w=1.0):
        return np.clip(d * S / w + 0.5, 0, 1)

    # soft vertical drape folds
    P.blend(np.clip(0.5 + 0.5 * np.sin(X * 95 + 0.8 * np.sin(Z * 13)), 0, 1) * np.clip((1.10 - Z) / 0.25, 0, 1), (0.0, 0.0, 0.0), 0.18)
    for s in (1, -1):
        for xc in STRIPES_X:
            m = aa(0.0029 - np.abs(X - s * xc), 1.0)
            P.blend(m, WHITE, 0.95)
        P.blend(aa(0.0007 - np.abs(X - s * 0.011), 1.0) * (Z < V_PT[1]), (0.0, 0.0, 0.0), 0.6)   # button stand
    for zb in BUTTONS_Z:
        d = np.hypot(X, Z - zb)
        P.blend(aa(0.0047 - d, 1.0), (0.20, 0.20, 0.22), 1.0)
        P.blend(aa(0.0047 - d, 1.0) * aa(d - 0.0034, 1.0), (0.32, 0.32, 0.35), 0.8)
        P.blend(aa(0.0010 - np.hypot(X + 0.0016, Z - zb - 0.0016), 1.0), (0.6, 0.6, 0.62), 0.7)
    # open neck
    vx0, vz0 = V_PT
    vx1, vz1 = V_TOP
    vpoly = [px(-vx1, 1.30), px(-vx1, vz1), px(-vx0, vz0), px(vx0, vz0), px(vx1, vz1), px(vx1, 1.30)]
    vm = P.poly(vpoly)
    skin = np.array(hex_srgb(SKIN), np.float32)
    P.blend(vm, skin)
    edge = np.clip(vm - P.soften(vm, 7) * 1.0, 0, 1) * 2.5 + (1 - P.soften(vm, 10)) * vm
    P.blend(np.clip(edge, 0, 1) * (Z < NECK_CUT - 0.004), (0.45, 0.30, 0.26), 0.45)   # shadow under the lapels
    hair_dots = P.soften((rng.random((H, W)) > 0.93).astype(np.float32), 1)
    P.blend(vm * hair_dots * np.clip((1.24 - Z) / 0.05, 0, 1), (0.40, 0.28, 0.22), 0.35)
    # small chest tattoo: a little star flower
    ink = []
    cx, cz = -0.008, 1.188
    for i in range(6):
        a0 = 2 * pi * i / 6
        pts = [(cx + 0.0085 * cos(a0 + da) * sin(pi * (j / 8)) * 1.0, cz + 0.0085 * sin(a0 + da) * sin(pi * (j / 8)))
               for j, da in enumerate(np.linspace(-0.35, 0.35, 9))]
        ink += poly_segs([px(x, z) for x, z in pts], 0.00055 * S)
    ink += poly_segs([px(cx + 0.0022 * cos(a), cz + 0.0022 * sin(a)) for a in np.linspace(0, 2 * pi, 12)], 0.0005 * S)
    P.blend(P.mask(ink, 1.0) * vm, (0.16, 0.17, 0.22), 0.80)
    # embroidery on his right chest (-X): two lines of loose white script, unreadable on purpose
    emb = []
    for (ex, ez, ew, eh, nl, seed) in ((-0.128, 1.134, 0.066, 0.016, 8, 3), (-0.120, 1.110, 0.046, 0.010, 6, 7)):
        pts = cursive(ew, eh, nl, seed, slant=0.35)
        emb += poly_segs([px(ex + a, ez + b) for a, b in pts], 0.0009 * S)
    P.blend(P.mask(emb, 1.0), WHITE, 0.92)
    return P.image('shirt_print')


def lapel_uv(pts):
    """Lapels sample the shirt print 0.30 m lower: plain black with the stripes in the same columns."""
    W, H, S, X0, Z0 = SHIRT_TEX
    return tuple(((p.x + X0) * S / W, (p.z - 0.30 - Z0) * S / H) for p in pts)


def tex_sleeve():
    """u around the sleeve, v shoulder (0) -> hem (1): black with the white double trim near the hem."""
    W, H = 256, 512
    P = Paint(W, H, hex_srgb(SHIRT))
    rng = np.random.default_rng(6)
    n = np.kron(rng.random((H // 8 + 1, W // 8 + 1)).astype(np.float32), np.ones((8, 8), np.float32))[:H, :W]
    P.a[..., :3] *= (0.90 + 0.18 * P.soften(n, 4))[..., None]
    Vv = P.yy / H
    for v0 in (0.805, 0.870):
        P.blend(np.clip((0.017 - np.abs(Vv - v0)) * H / 1.2 + 0.5, 0, 1), WHITE, 0.95)
    P.blend(np.clip((Vv - 0.955) / 0.045, 0, 1), (0.0, 0.0, 0.0), 0.35)
    return P.image('sleeve_trim')


def tex_legs():
    """Dark trousers, both legs side by side (his left = left half); u 0.5 front, v hip -> hem."""
    W, H = 1024, 1024
    P = Paint(W, H, hex_srgb(PANTS))
    rng = np.random.default_rng(9)
    n = np.kron(rng.random((H // 4 + 1, W // 4 + 1)).astype(np.float32), np.ones((4, 4), np.float32))[:H, :W]
    P.a[..., :3] *= (0.88 + 0.22 * P.soften(n, 2))[..., None]
    P.a[..., :3] *= (0.94 + 0.06 * np.sin((P.xx + P.yy) * 0.9))[..., None]     # twill
    U = P.xx / W
    Vv = P.yy / H
    zz = LEG_TOP - Vv * (LEG_TOP - LEG_BOT)
    for half in (0, 1):
        uu = (U - half * 0.5) * 2
        ok = ((uu >= 0) & (uu < 1)).astype(np.float32)
        for us in (0.25, 0.75):
            P.blend(ok * np.clip((0.004 - np.abs(uu - us)) * W / 1.5, 0, 1), (0.30, 0.30, 0.34), 0.55)   # side seams
            stitch = (np.sin(Vv * 900) > 0.2) * ok * np.clip((0.002 - np.abs(uu - us - 0.008)) * W, 0, 1)
            P.blend(stitch, (0.38, 0.38, 0.42), 0.35)
        for zk, amp in ((0.49, 1.0), (0.47, 0.8), (0.445, 0.6), (0.51, 0.5)):  # knee folds
            line = np.exp(-((zz - zk - 0.012 * np.sin((uu - 0.5) * 9)) / 0.0035) ** 2) * np.exp(-((uu - 0.5) / 0.16) ** 2) * ok
            P.blend(line, (0.0, 0.0, 0.0), 0.35 * amp)
        for zk in (0.15, 0.18, 0.21):  # bunching over the shoes
            line = np.exp(-((zz - zk - 0.008 * np.sin(uu * 12)) / 0.004) ** 2) * ok
            P.blend(line, (0.0, 0.0, 0.0), 0.30)
        P.blend(ok * np.exp(-((zz - 0.70) / 0.08) ** 2) * np.exp(-((uu - (0.80 if half == 0 else 0.20)) / 0.12) ** 2), (0, 0, 0), 0.30)
    P.blend(np.clip((0.12 - zz) / 0.02, 0, 1), (0.0, 0.0, 0.0), 0.35)          # hem
    P.blend(np.exp(-((zz - (SHIRT_HEM - 0.01)) / 0.03) ** 2), (0.0, 0.0, 0.0), 0.40)  # shadow of the shirt
    return P.image('trousers')


def tex_arms():
    """Both arms (his left = left half); u around (0 = front), v shoulder (top) -> wrist. The tattoo
    sleeve on his right forearm: a bare tree with roots, a red and a navy band, dates and numerals,
    a treble clef and a dotted line by the elbow."""
    W, H = 1024, 1024
    P = Paint(W, H, hex_srgb(SKIN))
    rng = np.random.default_rng(12)
    Vv = P.yy / H
    ll = ARM_L0 + (1 - Vv) * (ARM_L1 - ARM_L0)
    P.blend(np.exp(-((ll - 0.285) / 0.02) ** 2), (0.88, 0.62, 0.58), 0.16)  # elbows
    hair = P.soften((rng.random((H, W)) > 0.90).astype(np.float32), 1) * np.clip((ll - 0.33) / 0.05, 0, 1)
    P.blend(hair, (0.62, 0.45, 0.35), 0.25)                                 # light forearm hair
    lines = {}

    def place(sfx, u0, l0, pts, r=0.0008, col=(0.11, 0.12, 0.18), fill=False):
        half = 0 if sfx == '_L' else 1
        out = []
        for a, b in pts:
            l = l0 - b
            u = (u0 + a / arm_circ(l)) % 1.0
            out.append(((half * 0.5 + 0.5 * u) * W, (1 - (l - ARM_L0) / (ARM_L1 - ARM_L0)) * H))
        key = (col, fill)
        lines.setdefault(key, [])
        lines[key].append(out if fill else poly_segs(out, r * W / 0.5))

    R, U0 = '_R', 0.84   # his right forearm, between the front (u 0 = the texture seam) and the inside (0.75)
    # tree: trunk towards the wrist, branches / roots spreading towards the elbow
    place(R, U0, 0.392, [(0.0, 0.0), (0.0006, 0.012), (0.0, 0.024)], 0.0016)

    def branch(a, b, ang, L, r, depth):
        a2, b2 = a + sin(ang) * L, b + cos(ang) * L
        mid = ((a + a2) / 2 + rng.normal(0, L * 0.12), (b + b2) / 2)
        place(R, U0, 0.392, [(a, b), mid, (a2, b2)], r)
        if depth > 0:
            for da in (-1, 1):
                branch(a2, b2, ang + da * rng.uniform(0.35, 0.65), L * rng.uniform(0.62, 0.78), r * 0.68, depth - 1)
            if rng.random() < 0.5:
                branch(a2, b2, ang + rng.normal(0, 0.15), L * 0.6, r * 0.6, depth - 1)

    for ang in (-0.55, -0.15, 0.2, 0.6):
        branch(0.0, 0.024, ang, 0.012, 0.0011, 4)
    # red and navy bands below the tree
    for l0, c in ((0.402, (0.72, 0.13, 0.13)), (0.412, (0.12, 0.15, 0.36))):
        place(R, U0, l0, [(-0.016, -0.0022), (0.016, -0.0022), (0.016, 0.0022), (-0.016, 0.0022)], col=c, fill=True)
    # dates and roman numerals in two columns along the arm (reading towards the wrist)
    glyphs = {'1': [[(0.0, 0.0), (0.0, 1.0), (-0.35, 0.75)]],
              '2': [[(-0.4, 0.75), (-0.1, 1.0), (0.35, 0.85), (0.3, 0.55), (-0.4, 0.0), (0.4, 0.0)]],
              '7': [[(-0.4, 1.0), (0.4, 1.0), (-0.1, 0.0)]],
              '.': [[(0.0, 0.0), (0.0, 0.08)]],
              'X': [[(-0.4, 0.0), (0.4, 1.0)], [(-0.4, 1.0), (0.4, 0.0)]],
              'I': [[(0.0, 0.0), (0.0, 1.0)]]}

    def write(text, a0, l0, h=0.0050, adv=0.0042):
        for i, ch in enumerate(text):
            for stroke in glyphs[ch]:
                # glyph x runs along the arm (towards the wrist), glyph y across it
                place(R, U0, l0, [(a0 + (gy - 0.5) * h, -(i * adv + (gx + 0.4) * h * 0.55)) for gx, gy in stroke], 0.00045)

    write('12.11.17', -0.006, 0.425)
    write('XIX', 0.008, 0.430, adv=0.0050)
    # treble clef and a dotted line on the inside near the elbow crease
    clef = [(0.0040 * sin(t) * (1 - t / 14), 0.0060 * cos(t) * (1 - t / 14) - 0.004 + t * 0.0009) for t in np.linspace(0, 4 * pi, 40)]
    place(R, 0.82, 0.318, clef + [(0.0, 0.012), (0.0, -0.010), (-0.002, -0.012)], 0.00045)
    for i in range(5):
        place(R, 0.82, 0.318, [(0.008 + i * 0.0045, 0.0), (0.0083 + i * 0.0045, 0.0)], 0.0008)
    for (col, fill), items in lines.items():
        if fill:
            for f in items:
                P.blend(P.poly(f), col, 0.85)
        else:
            P.blend(P.mask([s for sg in items for s in sg], soft=1.0), col, 0.90)
    return P.image('arms_skin')


def tex_ear():
    """v runs over the ear shell: 0 bowl centre -> 0.5 rim -> 1 back. Darker bowl, light rim."""
    P = Paint(8, 128, (0.90, 0.67, 0.58))
    Vv = P.yy / 128
    P.blend(np.clip((0.40 - Vv) / 0.25, 0, 1), (0.70, 0.44, 0.40), 0.75)
    P.blend(np.exp(-((Vv - 0.49) / 0.06) ** 2), (0.97, 0.80, 0.71), 0.55)
    P.blend(np.clip((Vv - 0.60) / 0.2, 0, 1), hex_srgb(SKIN), 0.6)
    return P.image('ear_skin')


def make_materials():
    return {
        'skin': material('skin', SKIN, 0.7),
        'ear': material('ears', None, 0.75, image=tex_ear(), spec=0.12),
        'face': material('face', None, 0.62, image=tex_face(), spec=0.3),
        'legs': material('trousers', None, 0.9, image=tex_legs(), spec=0.15),
        'arms': material('arms', None, 0.7, image=tex_arms()),
        'hair': material('hair', None, 0.72, image=tex_hair(), spec=0.18, clip=True),
        'shirt': material('shirt', None, 0.85, image=tex_shirt(), spec=0.25),
        'sleeve': material('sleeves', None, 0.85, image=tex_sleeve(), spec=0.25),
        'pants': material('pants', PANTS, 0.9, spec=0.15),
        'shoe': material('shoes', 0x161618, 0.55, spec=0.35),
        'sole': material('soles', 0xe6e2d8, 0.8, spec=0.1),
    }


# ============================================================================================ hair
def build_hair(M, hit):
    mat = M['hair']
    rng = np.random.default_rng(5)

    def phimin(thd):
        """lowest elevation of the hair at azimuth thd: hairline high on the forehead, temples, a short
        sideburn in front of the ear, above the ear, down to the nape"""
        a = abs(((thd + 180) % 360) - 180)
        return float(np.interp(a, [0, 40, 64, 76, 86, 99, 110, 122, 140, 180], [44, 38, 25, 4, 4, 15, 4, -24, -36, -40]))

    def capoff(thd, el):
        front = sstep(70, 0, abs(((thd + 180) % 360) - 180))
        return 0.0030 + 0.0130 * sstep(8, 58, el) + 0.0045 * front * sstep(25, 55, el)

    # scalp cap: thick on top, close-cropped on the sides and the nape
    rings, vuv = [], []
    for r in np.linspace(0, 1, 26):
        row = []
        for i in range(72):
            thd = 180 + 360 * i / 72
            el = lerp(phimin(thd), 90.0, r ** 0.85)
            th, ph = radians(thd), radians(el)
            u = V(sin(th) * cos(ph), -cos(th) * cos(ph), sin(ph))
            p = head_base(u)
            nrm = p - HC
            nrm.z *= 0.8
            nrm.normalize()
            row.append(p + nrm * capoff(thd, el) * (0.30 + 0.70 * sstep(0.0, 0.14, r)))
            # the lowest band samples the strand tips: a ragged, faded hairline instead of a hard edge
            vuv.append((0.01 + 0.48 * i / 72, lerp(0.45, 0.86, sstep(0.0, 0.10, r)) if r < 0.10 else 0.86 + 0.13 * r))
        rings.append(row)
    cap = build_mesh('hair_cap', rings, True, False, False, vuv=vuv, mat=mat)
    solidify(cap, 0.003)
    part(cap, ('rigid', 'head'))

    # fringe base: a card hugging the forehead, piecey clumps of uneven length, longer on his left
    rows, vuv = [], []
    nx = 36
    for r in np.linspace(0, 1, 12):
        row = []
        for i in range(nx):
            x = -0.066 + 0.132 * i / (nx - 1)
            zb = FRINGE_Z - 0.0045 * (x / 0.066) + 0.010 * sstep(0.034, 0.066, abs(x))
            z = lerp(zb, 1.505 - 0.010 * sstep(0.03, 0.066, abs(x)), r)
            loc, nor = hit(x, z)
            off = 0.0028 + 0.0095 * r ** 1.3 + 0.0025 * sstep(0.045, 0.066, abs(x)) * (1 - r)
            row.append(loc + nor * off)
            vuv.append((0.505 + 0.49 * i / (nx - 1), 0.18 + 0.82 * r))
        rows.append(row)
    fr = build_mesh('hair_fringe', rows, False, vuv=vuv, mat=mat)
    orient_out(fr, HC)
    part(fr, ('rigid', 'head'))

    # fringe pieces: separate strands over the base, swept a little towards his left
    def fringe_piece(x0, width, zend, drift, lift):
        rows, vuv = [], []
        u0 = rng.uniform(0.52, 0.90)
        n = 9
        for kk in range(n):
            t = kk / (n - 1)                       # 0 root (up) -> 1 tip (down)
            z = lerp(1.512, zend, t)
            x = x0 + drift * t ** 1.4
            loc, nor = hit(x, z)
            off = 0.0048 + 0.0105 * (1 - t) ** 1.2 + lift * sin(pi * t) * 0.6
            p = loc + nor * off
            w = width * (1 - 0.35 * t)
            side = V(1, 0, 0) - nor * nor.x
            side.normalize()
            rows.append([p - side * w / 2, p + nor * 0.0016 * (1 - t), p + side * w / 2])
            v = 0.15 + 0.85 * (1 - t)
            vuv += [(u0, v), (u0 + 0.04, v), (u0 + 0.08, v)]
        ob = build_mesh('hair_fringe', rows, False, vuv=vuv, mat=mat)
        part(ob, ('rigid', 'head'))

    for x0 in np.linspace(-0.056, 0.050, 11):
        x0 += rng.uniform(-0.004, 0.004)
        zend = FRINGE_Z - 0.0045 * (x0 / 0.066) + 0.010 * sstep(0.034, 0.066, abs(x0)) + rng.uniform(-0.002, 0.009)
        fringe_piece(x0, rng.uniform(0.016, 0.024), zend, rng.uniform(0.002, 0.012), rng.uniform(0.0, 0.003))

    # tufts: little strand cards lying on the cap, each with a raised ridge, pointed tips
    def tuft(th0, el0, th1, el1, width, lift, n=7):
        pts = []
        for kk in range(n):
            t = kk / (n - 1)
            thd, el = lerp(th0, th1, t), lerp(el0, el1, t)
            off = capoff(thd, max(el, phimin(thd))) + 0.0014 + lift * sin(pi * min(t * 1.2, 1.0)) - 0.0012 * t
            pts.append(hp(thd, el, off))
        u0 = rng.uniform(0.0, 0.43)
        rows, vuv = [], []
        for kk, p in enumerate(pts):
            t = kk / (n - 1)
            d = (pts[min(kk + 1, n - 1)] - pts[max(kk - 1, 0)]).normalized()
            nr = (p - HC).normalized()
            side = d.cross(nr).normalized()
            w = width * (1 - 0.40 * t)
            rows.append([p - side * w / 2, p + nr * 0.0020 * (1 - t), p + side * w / 2])
            v = 0.85 * (1 - t)
            vuv += [(u0, v), (u0 + 0.03, v), (u0 + 0.06, v)]
        ob = build_mesh('hair_tuft', rows, False, vuv=vuv, mat=mat)
        part(ob, ('rigid', 'head'))

    # top and front: combed forwards and down onto the fringe
    for _ in range(70):
        th0 = rng.uniform(-80, 80)
        el0 = rng.uniform(56, 86)
        el1 = max(el0 - rng.uniform(24, 36), 36 if abs(th0) < 45 else phimin(th0) + 3)
        tuft(th0, el0, th0 * 1.12 + rng.uniform(-9, 9), el1, rng.uniform(0.024, 0.034), rng.uniform(0.002, 0.005))
    # sides and back: short, lying flat, falling down
    for _ in range(60):
        th0 = rng.uniform(70, 290)
        lo = phimin(th0)
        el0 = rng.uniform(max(lo + 14, 20), 80)
        el1 = max(el0 - rng.uniform(14, 22), lo + 2)
        tuft(th0, el0, th0 + rng.uniform(-8, 8), el1, rng.uniform(0.022, 0.030), rng.uniform(0.001, 0.003))
    # a few unruly ones on top
    for _ in range(9):
        th0 = rng.uniform(-120, 120)
        el0 = rng.uniform(70, 86)
        tuft(th0, el0, th0 + rng.uniform(-35, 35), el0 - rng.uniform(14, 20), rng.uniform(0.022, 0.028), rng.uniform(0.004, 0.007), 6)


# ============================================================================================ body + outfit
def build_body(M):
    skin = M['skin']
    T = [(0.86, 0.082, 0.125, 0.0), (0.92, 0.090, 0.138, 0.0), (0.98, 0.092, 0.142, 0.0),
         (1.05, 0.094, 0.155, 0.002), (1.10, 0.097, 0.163, 0.002), (1.16, 0.095, 0.168, 0.002),
         (1.22, 0.078, 0.152, 0.0), (1.265, 0.056, 0.092, 0.006), (1.292, 0.046, 0.052, 0.01)]
    st = [(V(0, yo, z), hd, hw) for z, hd, hw, yo in T]
    ob = tube('torso', st, ref=V(0, -1, 0), n=28, mat=skin)
    part(ob, ('near', ['hips', 'spine', 'chest', 'neck', 'thigh_L', 'thigh_R', 'shoulder_L', 'shoulder_R'],
              {'thigh_L': 0.5, 'thigh_R': 0.5, 'shoulder_L': 0.6, 'shoulder_R': 0.6}))
    st = [(V(0, 0.012, z), lerp(0.047, 0.044, (z - 1.21) / 0.19), lerp(0.050, 0.046, (z - 1.21) / 0.19))
          for z in np.linspace(1.21, 1.40, 10)]
    ob = tube('neck', st, ref=V(0, -1, 0), n=24, mat=skin)
    part(ob, ('near', ['chest', 'neck', 'head'], {'head': 0.6}))
    for s, sfx in ((1, '_L'), (-1, '_R')):
        zs = np.linspace(LEG_TOP, LEG_BOT, 42)
        st = [(leg_center(s, z), *leg_dims(z)) for z in zs]
        rings = tube_rings(st, V(0, -1, 0), 28)
        lo = 0.0 if s > 0 else 0.5
        ob = build_mesh('leg', rings, True, True, True, mat=M['legs'])
        uvl = ob.data.uv_layers.active.data
        n = 28
        for poly in ob.data.polygons:
            for li in poly.loop_indices:
                vi = ob.data.loops[li].vertex_index
                if vi >= len(zs) * n:
                    uvl[li].uv = (lo + 0.25, 0.999)
                    continue
                j, i = divmod(vi, n)
                uvl[li].uv = (lo + 0.5 * ((i / n + 0.5) % 1.0), (LEG_TOP - zs[j]) / (LEG_TOP - LEG_BOT))
        for poly in ob.data.polygons:
            idx = list(poly.loop_indices)
            us = [uvl[li].uv[0] for li in idx]
            if max(us) - min(us) > 0.25:
                for li in idx:
                    if uvl[li].uv[0] - lo < 0.1:
                        uvl[li].uv = (uvl[li].uv[0] + 0.5, uvl[li].uv[1])
        part(ob, ('near', ['hips', 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx], {'hips': 0.5}))
        build_arm(M, s, sfx)


def build_outfit(M):
    # bowling shirt body (front print via planar UVs, gentle folds towards the hem)
    zs = list(np.linspace(SHIRT_HEM, 1.20, 20)) + [1.215, 1.23, 1.245, 1.256, 1.266, 1.274, 1.280]
    rings = []
    for z in zs:
        hd, hw, yo = shirt_dims(z)
        amp = 0.004 + 0.010 * sstep(1.0, SHIRT_HEM, z)

        def folds(a, x, y, amp=amp):
            m = 1 + amp * (0.6 * sin(5 * a + 0.7) + 0.4 * sin(9 * a + 2.1)) / max(0.15, (abs(x) + abs(y)) * 5)
            return x * m, y * m

        rings.append(ring(V(0, yo, z), V(0, -1, 0), V(1, 0, 0), hd, hw, 56, SHIRT_EX, folds))
    ob = build_mesh('shirt', rings, True, face_uv=shirt_print_uv, mat=M['shirt'])

    def in_neck(c):
        hd, hw, yo = shirt_dims(c.z)
        vh = lerp(V_PT[0], V_TOP[0], (c.z - V_PT[1]) / (V_TOP[1] - V_PT[1]))
        return c.y < yo - 0.012 and c.z > NECK_CUT and abs(c.x) < vh + 0.010

    delete_faces(ob, in_neck)
    solidify(ob, 0.0045)
    part(ob, ('near', ['hips', 'spine', 'chest', 'shoulder_L', 'shoulder_R', 'thigh_L', 'thigh_R'],
              {'thigh_L': 0.35, 'thigh_R': 0.35, 'shoulder_L': 0.7, 'shoulder_R': 0.7}, 3.0))
    # camp collar: two flat lapels lying open on the chest
    vx0, vz0 = V_PT
    vx1, vz1 = V_TOP
    for s in (1, -1):
        rows = []
        dx, dz = vx1 - vx0, vz1 - vz0
        L = (dx * dx + dz * dz) ** 0.5
        px_, pz_ = dz / L, -dx / L             # perpendicular in the x-z plane, outwards and down
        for a in np.linspace(0, 1, 12):
            xi, zi = lerp(vx0, vx1, a), lerp(vz0, vz1, a)
            w = 0.050 * sstep(0.0, 0.55, a) * (1 - 0.45 * sstep(0.78, 1.0, a)) + 0.002
            row = []
            for c in np.linspace(0, 1, 6):
                x, z = xi + px_ * w * c, zi + pz_ * w * c
                y = shirt_y(x, z, True) - 0.0030 - 0.0022 * c * (1 - a) - 0.002 * (1 - c) * sstep(0.6, 1.0, a)
                row.append(V(s * x, y, z))
            rows.append(row)
        ob = build_mesh('lapel', rows, False, face_uv=lapel_uv, mat=M['shirt'])
        orient_out(ob, V(0, 0.0, 1.15))
        solidify(ob, 0.0028)
        part(ob, ('near', ['chest', 'shoulder' + sfx_of(s)], {'chest': 2.0}))
    # collar band round the back of the neck, folded down
    hd, hw, yo = shirt_dims(1.280)
    loop = ring(V(0, yo, 1.283), V(0, -1, 0), V(1, 0, 0), hd + 0.003, hw + 0.003, 40, SHIRT_EX)
    rr = []
    for i in range(5, 36):
        p = loop[i]
        t = (loop[(i + 1) % 40] - loop[i - 1]).normalized()
        ax = V(0, 0, 1)
        ay = t.cross(ax)
        rr.append(ring(p + V(0, 0, -0.006), ax, ay, 0.012, 0.0045, 8))
    ob = build_mesh('collar', rr, True, face_uv=lambda pts: tuple((0.003, 0.003) for _ in pts), mat=M['shirt'])
    part(ob, ('near', ['chest', 'neck'], {'neck': 0.3}))
    # short, wide sleeves with the white trim
    for s, sfx in ((1, '_L'), (-1, '_R')):
        S, d = J['upper_arm' + sfx][0], ARM_DIR[sfx]
        up = V(s * cos(radians(SHOULDER_ANGLE)), 0, sin(radians(SHOULDER_ANGLE)))
        prof = [(-0.03, 0.058, 0.056), (0.02, 0.080, 0.076), (0.05, 0.084, 0.080), (0.08, 0.082, 0.077), (0.13, 0.081, 0.075),
                (0.17, 0.079, 0.073), (0.20, 0.078, 0.072), (0.215, 0.077, 0.071)]
        st = [(S - up * 0.018 + d * u, rx, ry) for u, rx, ry in prof]
        ob = tube('sleeve', st, ref=V(0, -1, 0), n=30, ex=2.2, cap0=False, cap1=False, mat=M['sleeve'])
        solidify(ob, 0.004)
        part(ob, ('near', ['chest', 'shoulder' + sfx, 'upper_arm' + sfx], {'chest': 0.4}, 3.0))
    # trouser seat (under the shirt hem, between the legs)
    st = [(V(0, 0.0, z), hd, hw) for z, hd, hw in ((0.735, 0.072, 0.095), (0.765, 0.102, 0.158), (0.83, 0.106, 0.164),
                                                   (0.90, 0.102, 0.158), (1.0, 0.096, 0.148))]
    ob = tube('seat', st, n=28, cap0=True, cap1=False, mat=M['pants'])
    part(ob, ('near', ['hips', 'thigh_L', 'thigh_R']))
    # sneakers: white rubber sole, dark upper with a rounded toe and a padded collar
    for s, sfx in ((1, '_L'), (-1, '_R')):
        x = s * 0.089
        sole = [(V(x, y, 0.017), 0.017, w, 4.0) for y, w in ((0.078, 0.030), (0.071, 0.043), (0.03, 0.048), (-0.05, 0.048),
                                                             (-0.12, 0.054), (-0.168, 0.048), (-0.190, 0.031))]
        ob = tube('sole', sole, ref=V(0, 0, 1), n=24, mat=M['sole'])
        part(ob, ('rigid', 'foot' + sfx))
        upper = [(V(x, y, zc), h, w, 2.4) for y, zc, h, w in ((0.066, 0.082, 0.046, 0.030), (0.056, 0.086, 0.054, 0.043),
                                                                (0.01, 0.080, 0.050, 0.047), (-0.06, 0.066, 0.034, 0.049),
                                                                (-0.12, 0.055, 0.024, 0.051), (-0.16, 0.050, 0.018, 0.046),
                                                                (-0.180, 0.048, 0.011, 0.032))]
        ob = tube('shoe', upper, ref=V(0, 0, 1), n=26, mat=M['shoe'])
        part(ob, ('rigid', 'foot' + sfx))


def delete_faces(ob, pred):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    kill = [f for f in bm.faces if pred(f.calc_center_median())]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()


def sfx_of(s):
    return '_L' if s > 0 else '_R'


# ============================================================================================ animation tweaks
_arm_down_base = arm_down


def arm_down(P, sfx, swing=5.0, elbow=14.0, spread=-30.0):
    _arm_down_base(P, sfx, swing, elbow, spread + ARM_EXTRA)


if not globals().get('NO_MAIN'):
    main()

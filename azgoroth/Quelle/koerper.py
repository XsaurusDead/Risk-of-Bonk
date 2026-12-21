"""Körper von Azgoroth: weich verschmolzene Distanzfelder -> Marching Cubes -> Schuppen/Bauchplatten -> Farben, Gewichte."""
import numpy as np
import fast_simplification
from skelett import *
from sdf import *

# ---------------------------------------------------------------- Grundformen: (f, Knochen, Übergangsradius, Bereich)
PRIMS = []


def prim(fn, bone_, k, group):
    PRIMS.append((fn, bone_, k, group))


C = lambda *p: np.array(p, float)
HIPS, SPINE, CHEST = head('Hips'), head('Spine'), head('Chest')

# Rumpf: tief und schlank, breite Brust, Hüfte schmaler
prim(lambda P: ellipsoid(P, (0, 2.14, 0.62), (0.78, 0.88, 1.0)), 'Chest', 0.0, 'torso')
prim(lambda P: ellipsoid(P, (0, 1.98, -0.25), (0.7, 0.74, 1.08)), 'Spine', 0.35, 'torso')
prim(lambda P: ellipsoid(P, (0, 1.93, -1.08), (0.62, 0.65, 0.8)), 'Hips', 0.3, 'torso')
prim(lambda P: ellipsoid(P, (0, 1.62, 0.25), (0.5, 0.42, 1.05)), 'Spine', 0.35, 'torso')      # Brustkiel und Bauch
prim(lambda P: cone(P, (0, 2.62, 0.95), (0, 2.45, -1.2), 0.2, 0.12, sx=0.9), 'Spine', 0.3, 'torso')  # Rückgrat
for sx, s in ((1, 'L'), (-1, 'R')):
    prim(lambda P, sx=sx: ellipsoid(P, (sx * 0.56, 2.12, 0.78), (0.4, 0.58, 0.5), rot(0, 0, sx * -18)), 'Chest', 0.18, 'torso')
    prim(lambda P, sx=sx: ellipsoid(P, (sx * 0.4, 2.64, 0.5), (0.28, 0.3, 0.46)), 'Chest', 0.2, 'torso')      # Flügelmuskel
    prim(lambda P, sx=sx: ellipsoid(P, (sx * 0.57, 1.72, -0.9), (0.38, 0.58, 0.54), rot(18, 0, sx * -10)), 'Thigh' + s, 0.18, 'legR')

# Hals: S-Bogen, Querschnitt hochoval, unten dicker
NECK = [C(0, 2.3, 1.0), head('Neck1'), head('Neck2'), head('Neck3'), head('Neck4'), C(0, 4.1, 2.34)]
NR = [0.66, 0.55, 0.42, 0.34, 0.3, 0.285]
for i, b in enumerate(['Chest', 'Neck1', 'Neck2', 'Neck3', 'Neck4']):
    prim(lambda P, a=NECK[i], c=NECK[i + 1], ra=NR[i], rb=NR[i + 1]: cone(P, a, c, ra, rb, sx=0.9, sy=1.1), b, 0.16 if i == 0 else 0.1, 'neck')

# Schwanz
TPTS = [C(0, 1.93, -1.35)] + [np.array(p, float) for p in TAIL] + [TAIL_TIP]
TR = [0.6, 0.47, 0.39, 0.32, 0.26, 0.205, 0.16, 0.12, 0.085, 0.035]
for i in range(len(TPTS) - 1):
    b = 'Hips' if i == 0 else f'Tail{i}'
    prim(lambda P, a=TPTS[i], c=TPTS[i + 1], ra=TR[i], rb=TR[i + 1]: cone(P, a, c, ra, rb, sx=0.92, sy=1.06), b, 0.12 if i == 0 else 0.06, 'tail')

# Kopf (Oberkopf) in Koordinaten relativ zum Kopfknochen; die Mundebene schneidet unten ab
HB = head('Head')
hp = lambda x, y, z: HB + [x, y, z]
prim(lambda P: ellipsoid(P, hp(0, 0.09, 0.3), (0.31, 0.28, 0.46)), 'Head', 0.1, 'head')
prim(lambda P: cone(P, hp(0, 0.03, 0.6), hp(0, -0.05, 1.27), 0.26, 0.15, sx=1.14, sy=0.85), 'Head', 0.12, 'head')
prim(lambda P: cone(P, hp(0, 0.21, 0.6), hp(0, 0.06, 1.12), 0.07, 0.045), 'Head', 0.07, 'head')                 # Nasenrücken
prim(lambda P: ellipsoid(P, hp(0, -0.02, 1.29), (0.18, 0.125, 0.14)), 'Head', 0.06, 'head')                      # Schnauzenspitze
for sx in (1, -1):
    prim(lambda P, sx=sx: cone(P, hp(sx * 0.25, 0.3, 0.12), hp(sx * 0.16, 0.165, 0.9), 0.1, 0.035), 'Head', 0.045, 'head')  # Brauenwulst
    prim(lambda P, sx=sx: ellipsoid(P, hp(sx * 0.25, -0.02, 0.3), (0.13, 0.19, 0.32)), 'Head', 0.07, 'head')      # Kaumuskel
    prim(lambda P, sx=sx: cone(P, hp(sx * 0.27, -0.03, 0.5), hp(sx * 0.135, -0.125, 1.28), 0.065, 0.05), 'Head', 0.04, 'head')  # Lefzenwulst
    prim(lambda P, sx=sx: sphere(P, hp(sx * 0.105, 0.065, 1.28), 0.07), 'Head', 0.04, 'head')                       # Nüstern

# Beine
TOES = {}
for sx, s in ((1, 'L'), (-1, 'R')):
    A, F_, H, G = (head(n + s) for n in ('Arm', 'Fore', 'Hand', 'Fingers'))
    prim(lambda P, a=A, c=F_: cone(P, a, c, 0.35, 0.21), 'Arm' + s, 0.2, 'legF')
    prim(lambda P, a=A, sx=sx: ellipsoid(P, a + [sx * 0.05, -0.32, 0.05], (0.24, 0.37, 0.29), rot(18, 0, 0)), 'Arm' + s, 0.1, 'legF')   # Bizeps
    prim(lambda P, a=F_: sphere(P, a + [0, 0.0, -0.06], 0.185), 'Fore' + s, 0.08, 'legF')                      # Ellbogen
    prim(lambda P, a=F_, c=H: cone(P, a, c, 0.205, 0.145), 'Fore' + s, 0.08, 'legF')
    prim(lambda P, a=F_, c=H: ellipsoid(P, a * 0.62 + c * 0.38 + [0, 0.0, 0.05], (0.18, 0.28, 0.2), rot(-28, 0, 0)), 'Fore' + s, 0.08, 'legF')
    prim(lambda P, a=H, c=G: cone(P, a, c, 0.15, 0.15, sx=1.3, sy=0.9), 'Hand' + s, 0.06, 'legF')
    for dx in (-0.15, 0.0, 0.15):
        tip = G + [dx * 1.35, -0.045, TOE_TIP_F - 0.05]
        TOES.setdefault('Fingers' + s, []).append((G + [dx, 0.0, 0.05], tip))
        prim(lambda P, a=G + [dx, 0.0, 0.02], c=tip: cone(P, a, c, 0.088, 0.062), 'Fingers' + s, 0.04, 'toe')
    TOES['Fingers' + s].append((H + [0, -0.1, -0.06], H + [0, -0.24, -0.16]))
    prim(lambda P, a=H + [0, -0.08, -0.02], c=H + [0, -0.22, -0.14]: cone(P, a, c, 0.062, 0.045), 'Hand' + s, 0.04, 'toe')      # Afterkralle

    T, K, An, B = (head(n + s) for n in ('Thigh', 'Shin', 'Foot', 'Toes'))
    prim(lambda P, a=T, c=K: cone(P, a, c, 0.42, 0.25), 'Thigh' + s, 0.2, 'legR')
    prim(lambda P, a=T, sx=sx: ellipsoid(P, a + [sx * 0.08, -0.42, 0.12], (0.27, 0.45, 0.36), rot(-25, 0, 0)), 'Thigh' + s, 0.12, 'legR')
    prim(lambda P, a=K: sphere(P, a + [0, 0.02, 0.04], 0.215), 'Shin' + s, 0.08, 'legR')
    prim(lambda P, a=K, c=An: cone(P, a, c, 0.225, 0.13), 'Shin' + s, 0.08, 'legR')
    prim(lambda P, a=K, c=An: ellipsoid(P, a * 0.7 + c * 0.3 + [0, 0.02, -0.06], (0.18, 0.3, 0.22), rot(35, 0, 0)), 'Shin' + s, 0.08, 'legR')  # Wade
    prim(lambda P, a=An, c=B: cone(P, a, c, 0.14, 0.14), 'Foot' + s, 0.05, 'legR')
    prim(lambda P, a=B: ellipsoid(P, a + [0, 0.0, 0.02], (0.21, 0.12, 0.2)), 'Toes' + s, 0.05, 'toe')
    for dx in (-0.18, 0.0, 0.18):
        tip = B + [dx * 1.3, -0.05, TOE_TIP_R - 0.05]
        TOES.setdefault('Toes' + s, []).append((B + [dx, 0, 0.06], tip))
        prim(lambda P, a=B + [dx, 0.0, 0.02], c=tip: cone(P, a, c, 0.098, 0.068), 'Toes' + s, 0.04, 'toe')
    TOES['Toes' + s].append((B + [0, -0.02, -0.14], B + [0, -0.06, -0.3]))
    prim(lambda P, a=B + [0, 0.0, -0.1], c=B + [0, -0.05, -0.28]: cone(P, a, c, 0.072, 0.052), 'Toes' + s, 0.04, 'toe')

# ---------------------------------------------------------------- Mund
M0 = hp(0, -0.10, 0.2); M1 = hp(0, -0.175, 1.5)
MD = (M1 - M0) / np.linalg.norm(M1 - M0); MN = np.array([0, MD[2], -MD[1]])   # Normale der Mundebene, zeigt nach oben
EYE = hp(0.238, 0.15, 0.68); EYE_R = 0.066


def body(P):
    d = None
    for f, _, k, _ in PRIMS:
        v = f(P)
        d = v if d is None else smin(d, v, k)
    if P[:, 2].max() > HB[2] and P[:, 1].max() > HB[1] - 0.6:
        for sx in (1, -1):   # Augenhöhlen und Nüstern ausnehmen
            d = smax(d, -ellipsoid(P, EYE * [sx, 1, 1] + [sx * 0.05, -0.002, 0], (0.075, 0.05, 0.092)), 0.022)
            d = smax(d, -cone(P, hp(sx * 0.155, 0.075, 1.35), hp(sx * 0.1, 0.07, 1.3), 0.034, 0.02), 0.015)
        # alles unterhalb der Mundebene und vor dem Kiefergelenk gehört zum Unterkiefer; Gaumen aushöhlen
        front = smax(plane(P, M0, MN), HB[2] + 0.24 - P[:, 2], 0.04)
        d = smax(d, -front, 0.02)
        d = smax(d, -ellipsoid(P, M0 + MD * 0.62, (0.15, 0.09, 0.5)), 0.03)
    return d


JAW_PRIMS = [
    (lambda P: cone(P, hp(0, -0.17, 0.26), hp(0, -0.225, 1.17), 0.25, 0.14, sx=1.12, sy=0.72), 0.0),
    (lambda P: ellipsoid(P, hp(0.215, -0.13, 0.36), (0.1, 0.14, 0.26)), 0.06),
    (lambda P: ellipsoid(P, hp(-0.215, -0.13, 0.36), (0.1, 0.14, 0.26)), 0.06),
    (lambda P: ellipsoid(P, hp(0, -0.25, 1.17), (0.125, 0.1, 0.12)), 0.05)]


def jaw(P):
    d = None
    for f, k in JAW_PRIMS:
        v = f(P); d = v if d is None else smin(d, v, k)
    d = smax(d, plane(P, M0 - MN * 0.008, MN), 0.015)
    return smax(d, -ellipsoid(P, M0 + MD * 0.58, (0.155, 0.08, 0.47)), 0.03)


# Der Kopf wird feiner aufgelöst als der Rumpf. Beide Netze beschreiben dieselbe Fläche und überlappen am Hals ein Stück.
CUT_P = C(0, 3.72, 2.02); CUT_N = np.array([0, 0.86, 0.51])


def cut(P): return (P - CUT_P) @ CUT_N


def build_raw(h_body=0.022, h_head=0.0125):
    V, F = polygonize(body, (-1.7, -0.05, -7.3), (2.4, 4.4, 2.75), h=h_body)
    Vh, Fh = polygonize(body, (-0.6, 3.4, 1.4), (0.6, 4.75, 3.9), h=h_head)
    Vj, Fj = polygonize(jaw, (-0.5, 3.4, 2.1), (0.5, 4.3, 3.8), h=h_head)
    t = cut(V); F = F[(t[F].max(1) < 0.045)]
    t = cut(Vh); keep = (t[Fh].min(1) > 0) & (Vh[Fh][:, :, 2].min(1) > 1.42) & (Vh[Fh][:, :, 1].min(1) > 3.42); Fh = Fh[keep]
    return pack(V, F), pack(Vh, Fh), pack(Vj, Fj)


def pack(V, F):
    u, inv = np.unique(F, return_inverse=True); return V[u], inv.reshape(F.shape)


# ---------------------------------------------------------------- Mittellinie (für Bauchplatten, Stacheln, Farben)
CL = [hp(0, -0.05, 1.4), hp(0, 0.02, 0.7), hp(0, 0.04, 0.2), C(0, 4.08, 2.24)] + [NECK[4], NECK[3], NECK[2], NECK[1], C(0, 2.35, 1.0), C(0, 2.1, 0.3), C(0, 2.0, -0.4)] + TPTS
CL = np.array(CL)
_seg = np.diff(CL, axis=0); _len = np.linalg.norm(_seg, axis=1); CUM = np.r_[0, np.cumsum(_len)]


def centerline(P):
    """Nächster Punkt auf der Mittellinie: (Bogenlänge, Punkt, Richtung)."""
    best = np.full(len(P), 1e9); s = np.zeros(len(P)); Q = np.zeros_like(P); D = np.zeros_like(P)
    for i in range(len(_seg)):
        t = seg_t(P, CL[i], CL[i + 1]); c = CL[i] + t[:, None] * _seg[i]
        d = np.linalg.norm(P - c, axis=1); m = d < best
        best[m] = d[m]; s[m] = CUM[i] + t[m] * _len[i]; Q[m] = c[m]; D[m] = _seg[i] / _len[i]
    return s, Q, D


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- Zugehörigkeit und Gewichte
GROUPS = ['torso', 'neck', 'tail', 'head', 'legF', 'legR', 'toe']


def region(V):
    """Abstände aller Grundformen (Zeilen) je Ecke; dazu Bereich mit kleinstem Abstand."""
    D = np.stack([f(V) for f, _, _, _ in PRIMS])
    g = np.array([GROUPS.index(p[3]) for p in PRIMS])
    return D, g[np.argmin(D, 0)]


def skin_weights(V, D=None, tau=0.055):
    """Weiche Gewichte: jede Grundform gehört einem Knochen; nahe Formen teilen sich die Ecke."""
    if D is None: D, _ = region(V)
    nb = len(BONES); W = np.zeros((len(V), nb))
    dmin = D.min(0)
    for (f, b, k, g), d in zip(PRIMS, D):
        w = np.exp(-np.maximum(0, d - dmin) / tau)
        W[:, IDX[b]] = np.maximum(W[:, IDX[b]], w)
    return W


def top4(W):
    idx = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, idx, 1)
    w[w < 0.02] = 0; w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
    return idx.astype(np.uint16), w.astype(np.float32)


# ---------------------------------------------------------------- Schuppen und Bauchplatten
def belly_factor(V, Nrm, grp, s, Q):
    r = V - Q; r /= np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-9)
    b = ss(0.25, 0.6, -r[:, 1]) * np.isin(grp, [0, 1, 2])
    # am Hals zeigt die Unterseite nach vorn (Hals steht aufrecht)
    front = ss(0.3, 0.65, r[:, 2]) * (grp == 1); b = np.maximum(b, front)
    return b * ss(0.0, 0.35, 1 - np.abs(Nrm[:, 0]) * 0.8)


def displace(V, F, scale=1.0):
    N = vnormals(V, F)
    D, grp = region(V)
    s, Q, _ = centerline(V)
    bf = belly_factor(V, N, grp, s, Q)
    cell = np.where(grp == 3, 0.055, np.where(grp >= 4, 0.07, 0.1))
    amp = np.where(grp == 3, 0.006, np.where(grp >= 4, 0.008, 0.013))
    out = np.zeros(len(V)); edge = np.zeros(len(V))
    for c in np.unique(cell):
        m = cell == c; f1, f2, _ = worley(V[m], c, 7)
        e = np.clip((f2 - f1) / (0.28 * c), 0, 1); edge[m] = e
        out[m] = 0.55 * (1 - np.clip(f1 / (0.62 * c), 0, 1) ** 2) - (1 - ss(0, 1, e))
    # Bauchplatten: überlappende Schindeln quer zur Mittellinie
    pw = np.where(grp == 1, 0.14, np.where(grp == 2, 0.13, 0.17))
    u = (s / pw) % 1.0
    plate = (ss(0.0, 0.18, u) * (1 - ss(0.86, 1.0, u))) * (0.6 + 0.4 * u) - 0.3 * (1 - ss(0.0, 0.1, np.minimum(u, 1 - u)))
    amp_p = np.where(grp == 2, 0.014, 0.024)
    d = (1 - bf) * out * amp + bf * plate * amp_p
    # Zehen, Mundränder und Augenhöhlen nur leicht
    d *= np.where(grp == 6, 0.4, 1.0) * scale
    return V + N * d[:, None], edge, bf


def simplify(V, F, target):
    if len(F) <= target: return V, F
    red = 1 - target / len(F)
    v, f = fast_simplification.simplify(V.astype(np.float32), F.astype(np.int32), target_reduction=float(red), agg=5)
    return np.asarray(v, float), np.asarray(f, np.int64)

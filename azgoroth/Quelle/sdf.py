"""Distanzfelder (SDF) für organische Formen und dünn besetzte Marching Cubes."""
import multiprocessing as mp
import numpy as np
from skimage.measure import marching_cubes


def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def seg_t(P, a, b):
    ab = b - a; L2 = max(1e-12, float(ab @ ab))
    t = np.clip(((P - a) @ ab) / L2, 0, 1)
    return t


def cone(P, a, b, ra, rb, sx=1.0, sy=1.0, side=(1, 0, 0)):
    """Kegelstumpf mit runden Enden zwischen a und b (Radien ra, rb). sx/sy stauchen den Querschnitt
    (sx entlang 'side', sy senkrecht dazu)."""
    a = np.asarray(a, float); b = np.asarray(b, float)
    t = seg_t(P, a, b)
    c = a + t[:, None] * (b - a)
    v = P - c
    r = ra + (rb - ra) * t
    if sx == 1.0 and sy == 1.0:
        return np.linalg.norm(v, axis=1) - r
    d = (b - a) / max(1e-9, np.linalg.norm(b - a))
    s = np.asarray(side, float); s = s - d * (s @ d); s /= max(1e-9, np.linalg.norm(s))
    u = np.cross(d, s)
    vs = v @ s; vu = v @ u; vd = v @ d
    q = np.sqrt((vs / sx) ** 2 + (vu / sy) ** 2 + vd ** 2)
    return (q - r) * min(sx, sy)


def ellipsoid(P, c, r, R=None):
    q = P - np.asarray(c, float)
    if R is not None: q = q @ R
    r = np.asarray(r, float)
    k0 = np.linalg.norm(q / r, axis=1)
    k1 = np.linalg.norm(q / (r * r), axis=1)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)


def sphere(P, c, r):
    return np.linalg.norm(P - np.asarray(c, float), axis=1) - r


def plane(P, p0, n):
    n = np.asarray(n, float); n = n / np.linalg.norm(n)
    return (P - np.asarray(p0, float)) @ n


def rot(rx=0, ry=0, rz=0):
    rx, ry, rz = np.radians([rx, ry, rz])
    X = np.array([[1, 0, 0], [0, np.cos(rx), -np.sin(rx)], [0, np.sin(rx), np.cos(rx)]])
    Y = np.array([[np.cos(ry), 0, np.sin(ry)], [0, 1, 0], [-np.sin(ry), 0, np.cos(ry)]])
    Z = np.array([[np.cos(rz), -np.sin(rz), 0], [np.sin(rz), np.cos(rz), 0], [0, 0, 1]])
    return Z @ Y @ X


_JOB = None


def _poly_block(bi):
    f, lo, h, block, G = _JOB
    o = lo + bi * block * h
    vals = f(G + o).reshape(block + 1, block + 1, block + 1)
    if vals.min() > 0 or vals.max() < 0: return None
    v, fc, _, _ = marching_cubes(vals, 0.0, spacing=(h, h, h), allow_degenerate=False)
    return v + o, fc


def polygonize(f, lo, hi, h=0.02, block=32, margin=1.6, workers=4):
    """Nullfläche von f (N,3 -> N) im Quader lo..hi mit Zellgröße h. Nur Blöcke nahe der Fläche werden ausgewertet."""
    lo = np.asarray(lo, float); hi = np.asarray(hi, float)
    n = np.ceil((hi - lo) / h).astype(int)
    nb = np.ceil(n / block).astype(int)
    half = block * h * 0.5 * np.sqrt(3)
    # grob: Blockmitten
    idx = np.stack(np.meshgrid(*[np.arange(k) for k in nb], indexing='ij'), -1).reshape(-1, 3)
    centers = lo + (idx + 0.5) * block * h
    dc = f(centers)
    act = idx[np.abs(dc) < half * margin + 0.05]
    g = np.arange(block + 1) * h
    G = np.stack(np.meshgrid(g, g, g, indexing='ij'), -1).reshape(-1, 3)
    global _JOB
    _JOB = (f, lo, h, block, G)
    # Blöcke auf mehrere Kerne verteilen (fork: f darf eine beliebige Funktion sein); Reihenfolge bleibt fest
    if workers > 1 and len(act) > 8:
        with mp.get_context('fork').Pool(workers) as pool: res = pool.map(_poly_block, list(act), chunksize=4)
    else: res = [_poly_block(b_) for b_ in act]
    VV, FF = [], []; off = 0
    for r in res:
        if r is None: continue
        VV.append(r[0]); FF.append(r[1] + off); off += len(r[0])
    V = np.concatenate(VV); F = np.concatenate(FF)
    # Nähte zwischen Blöcken schließen
    key = np.round(V / (h * 1e-3)).astype(np.int64)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    V = V[first]; F = inv.ravel()[F]
    # Rest der Nähte: Punkte, die genau auf einer Rundungsgrenze lagen, blieben doppelt und rissen haarfeine Lücken
    E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); _, i1, nz = np.unique(E[:, 0] * len(V) + E[:, 1], return_index=True, return_counts=True); rand = np.unique(E[i1[nz == 1]])
    if len(rand):
        from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        q = cKDTree(V[rand]).query_pairs(h * 4e-3, output_type='ndarray'); _, gr = connected_components(coo_matrix((np.ones(len(q)), (q[:, 0], q[:, 1])), (len(rand),) * 2), False)
        _, erst = np.unique(gr, return_index=True); zu = np.arange(len(V)); zu[rand] = rand[erst[gr]]
        F = zu[F]
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    # Ausrichtung: Normalen nach außen
    vol = np.einsum('ij,ij->i', V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])).sum()
    if vol < 0: F = F[:, ::-1]
    return V, F


def vnormals(V, F):
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    N = np.zeros_like(V)
    for k in range(3): np.add.at(N, F[:, k], fn)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


def worley(P, cell, seed=0):
    """F1 und F2 (Abstände zum nächsten und zweitnächsten Zellpunkt) eines 3D-Zellrauschens."""
    q = P / cell
    base = np.floor(q).astype(np.int64)
    F1 = np.full(len(P), 9.0); F2 = np.full(len(P), 9.0); ID = np.zeros(len(P), np.int64)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = base + [dx, dy, dz]
                hsh = (c[:, 0] * 73856093) ^ (c[:, 1] * 19349663) ^ (c[:, 2] * 83492791) ^ (seed * 2654435761)
                hsh = hsh & 0x7fffffff
                j = np.stack([(hsh % 1009) / 1009.0, ((hsh // 1009) % 1013) / 1013.0, ((hsh // 1022117) % 1019) / 1019.0], 1)
                pt = c + 0.15 + 0.7 * j
                d = np.linalg.norm(q - pt, axis=1)
                m1 = d < F1
                F2 = np.where(m1, F1, np.minimum(F2, d)); ID = np.where(m1, hsh, ID); F1 = np.where(m1, d, F1)
    return F1 * cell, F2 * cell, ID


def smooth_mesh(V, F, it=2, lam=0.5):
    """Laplace-Glättung (für weiche Übergänge nach dem Verschieben)."""
    n = len(V)
    for _ in range(it):
        S = np.zeros_like(V); C = np.zeros(n)
        for a, b in ((0, 1), (1, 2), (2, 0)):
            np.add.at(S, F[:, a], V[F[:, b]]); np.add.at(C, F[:, a], 1)
            np.add.at(S, F[:, b], V[F[:, a]]); np.add.at(C, F[:, b], 1)
        V = V + lam * (S / np.maximum(C, 1)[:, None] - V)
    return V

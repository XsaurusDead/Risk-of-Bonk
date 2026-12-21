"""Anbauteile: Hörner, Stacheln, Krallen, Zähne, Flügelknochen und Flughäute. Jedes Teil: Ecken, Flächen, Normalen,
Farben (sRGB), Glut (0..1) und Gewichte (Ecke x Knochen)."""
import numpy as np
from skelett import *
from sdf import vnormals, seg_t

NB = len(BONES)
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255


class Teil:
    def __init__(self, V, F, N=None, C=None, G=None, W=None):
        self.V = np.asarray(V, float); self.F = np.asarray(F, np.int64)
        self.N = vnormals(self.V, self.F) if N is None else N
        n = len(self.V)
        self.C = np.ones((n, 3)) * 0.5 if C is None else np.broadcast_to(np.asarray(C, float), (n, 3)).copy()
        self.G = np.zeros(n) if G is None else np.broadcast_to(np.asarray(G, float), (n,)).copy()
        self.W = np.zeros((n, NB)) if W is None else W

    def bind(self, name):
        self.W[:] = 0; self.W[:, IDX[name]] = 1; return self


def join(ts):
    off = 0; F = []
    for t in ts: F.append(t.F + off); off += len(t.V)
    cat = lambda k: np.concatenate([getattr(t, k) for t in ts])
    return Teil(cat('V'), np.concatenate(F), cat('N'), cat('C'), cat('G'), cat('W'))


def spline(pts, n):
    """Catmull-Rom durch pts, n Punkte."""
    P = np.asarray(pts, float)
    if len(P) == 2: return P[0] + np.linspace(0, 1, n)[:, None] * (P[1] - P[0])
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    u = np.linspace(0, len(P) - 3 - 1e-9, n); i = u.astype(int); t = (u - i)[:, None]
    a, b, c, d = P[i], P[i + 1], P[i + 2], P[i + 3]
    return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)


def ramp(t, stops):
    """Farbverlauf: stops = [(t0, '#hex'), ...]"""
    x = [s[0] for s in stops]; cs = np.array([hexc(s[1]) for s in stops])
    return np.stack([np.interp(t, x, cs[:, k]) for k in range(3)], 1)


def tube(pts, rad, rings=16, seg=12, stops=None, flat=1.0, flat_dir=None, sharp=True, start_cap=False):
    """Röhre entlang einer Kurve. rad: Funktion t -> Radius. flat < 1 drückt den Querschnitt entlang flat_dir zusammen."""
    P = spline(pts, rings); t = np.linspace(0, 1, rings)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    ref = np.array([1.0, 0, 0]) if flat_dir is None else np.asarray(flat_dir, float)
    if abs(T[0] @ ref) > 0.95: ref = np.array([0, 1.0, 0])
    V = []
    for i in range(rings):
        a = ref - T[i] * (ref @ T[i]); a /= np.linalg.norm(a); b = np.cross(T[i], a); ref = a if flat_dir is None else ref
        ph = np.arange(seg) / seg * 2 * np.pi; r = max(1e-4, float(rad(t[i])))
        V.append(P[i] + r * (np.cos(ph)[:, None] * a * flat + np.sin(ph)[:, None] * b))
    V = np.concatenate(V); F = []
    for i in range(rings - 1):
        for j in range(seg):
            a, b = i * seg + j, i * seg + (j + 1) % seg; c, d = a + seg, b + seg
            F += [(a, b, d), (a, d, c)]
    tt = np.repeat(t, seg)
    V = np.vstack([V, P[-1] + T[-1] * float(rad(1.0)) * 0.7]); k = len(V) - 1; tt = np.r_[tt, 1.0]
    F += [((rings - 1) * seg + j, (rings - 1) * seg + (j + 1) % seg, k) for j in range(seg)]
    if start_cap:
        V = np.vstack([V, P[0]]); tt = np.r_[tt, 0.0]; F += [((j + 1) % seg, j, k + 1) for j in range(seg)]
    F = np.array(F)
    vol = np.einsum('ij,ij->i', V[F[:, 0]] - P[0], np.cross(V[F[:, 1]] - P[0], V[F[:, 2]] - P[0])).sum()
    if vol < 0: F = F[:, ::-1]
    m = Teil(V, F, C=None if stops is None else ramp(tt, stops)); m.t = tt; m.st = stops
    return m


def spike(base, d, length, r, bend=(0, 0, 0), rings=10, seg=10, stops=None, flat=1.0, flat_dir=None, power=1.0):
    """Gebogener Dorn: Basis, Richtung, Länge, Basisradius, Krümmung (Versatz der Spitze)."""
    base = np.asarray(base, float); d = np.asarray(d, float) / np.linalg.norm(d); bend = np.asarray(bend, float)
    pts = [base + d * length * t + bend * t * t for t in (0, 0.33, 0.66, 1)]
    return tube(pts, lambda t: r * (1 - t) ** power + 0.004, rings, seg, stops, flat, flat_dir)


def poly_dist(P, L):
    """Abstand zu einem Linienzug."""
    d = np.full(len(P), 1e9)
    for a, b in zip(L[:-1], L[1:]):
        t = seg_t(P, np.asarray(a, float), np.asarray(b, float)); d = np.minimum(d, np.linalg.norm(P - (a + t[:, None] * (np.asarray(b) - a)), axis=1))
    return d


def sheet(grid, thick, col_top, col_bot, weights, glow=None):
    """Zweiseitige Haut aus einem Punktgitter (nu, nv, 3); Farben je Seite als (nu*nv, 3), Rand geschlossen."""
    nu, nv, _ = grid.shape; P = grid.reshape(-1, 3); F = []
    for i in range(nu - 1):
        for j in range(nv - 1):
            a, b, c, d = i * nv + j, i * nv + j + 1, (i + 1) * nv + j, (i + 1) * nv + j + 1
            if (i + j) % 2: F += [(a, b, d), (a, d, c)]
            else: F += [(a, b, c), (b, d, c)]
    F = np.array(F); area = np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1)
    F = F[area > 1e-9]
    N = vnormals(P, F); n = len(P)
    # Randstreifen verbindet beide Seiten
    ring = [i * nv for i in range(nu)] + [(nu - 1) * nv + j for j in range(1, nv)] + [i * nv + nv - 1 for i in range(nu - 2, -1, -1)] + [j for j in range(nv - 2, 0, -1)]
    R = []
    for a, b in zip(ring, ring[1:] + ring[:1]): R += [(a, a + n, b), (b, a + n, b + n)]
    V = np.vstack([P + N * thick, P - N * thick]); FF = np.vstack([F, F[:, ::-1] + n, np.array(R)])
    return Teil(V, FF, np.vstack([N, -N]), np.vstack([col_top, col_bot]), None if glow is None else np.r_[glow, glow], np.vstack([weights, weights]))

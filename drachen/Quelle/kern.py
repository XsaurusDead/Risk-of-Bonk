"""Rechenkern der neuen Drachen: Distanzfeld (numba), Rauschen, Marching Cubes auf ungleichmäßigem Gitter, Vereinfachen, Backen in Texturen.
Achsen: Y oben, Blick nach +Z, linke Körperseite +X. Der Körper wird nur für x >= 0 gebaut und gespiegelt."""
import numpy as np
from numba import njit, prange
from math import sqrt, floor, sin, cos, exp

hexc = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
unit = lambda v: np.asarray(v, float) / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
mix = lambda a, b, t: a + (b - a) * t
def mixc(a, b, t): t = np.asarray(t, float); return np.asarray(a) + (np.asarray(b) - np.asarray(a)) * t[..., None]
def verlauf(x, *stufen):
    """Farbverlauf: stufen = (Lage, '#hex') …"""
    x = np.asarray(x, float); p = [s[0] for s in stufen]; c = np.array([hexc(s[1]) for s in stufen]); return np.stack([np.interp(x, p, c[:, k]) for k in range(3)], -1)


# ================================================================ Distanzfeld
# Grundkörper als Zeilen: [Art, Verknüpfung (0 weiche Vereinigung, 1 weicher Abzug), k, Gruppe, Werte …]
KAP, ELL, ROHR, SEIL = 0, 1, 2, 3
class Feld:
    """Sammelt Grundkörper. Der Rumpf (Hals bis Schwanz) ist ein Schlauch entlang einer Mittellinie in der Ebene x = 0 mit eigenem Querschnitt."""
    def __init__(self): self.z = []; self.lofts = []; self.off = [0]
    def kapsel(self, a, b, ra, rb, k=0.08, g=0, ab=0): self.z.append([KAP, ab, k, g, *a, *b, ra, rb, 0, 0, 0, 0, 0]); return self
    def kette(self, pts, k=0.08, g=0, ab=0, n=None):
        """Glatter Strang durch Punkte (x, y, z, Dicke), ohne Verdickung an den Stützen."""
        from scipy.interpolate import CubicSpline, PchipInterpolator
        t = np.array(pts, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(t[:, :3], axis=0), axis=1))]; n = n or max(3, 5 * (len(t) - 1) + 1); s = np.linspace(0, l[-1], n)
        A = np.zeros((n, 10)); A[:, :3] = (CubicSpline(l, t[:, :3]) if len(t) > 2 else PchipInterpolator(l, t[:, :3]))(s); A[:, 3] = PchipInterpolator(l, t[:, 3])(s); i = len(self.off) - 1; self.lofts.append(A); self.off.append(self.off[-1] + n); self.z.append([SEIL, ab, k, g, self.off[i], self.off[i + 1], *[0] * 11]); return self
    def ell(self, c, r, k=0.1, g=0, ab=0, rot=(0, 0, 0)):
        """Ellipsoid, Drehung rot in Grad (x, y, z)."""
        R = drehung(*rot); self.z.append([ELL, ab, k, g, *c, *r, *R[0], *R[1], 0][:17]); return self
    def schlauch(self, tab, k=0.08, g=0, n=200, ab=0):
        """Schlauch entlang einer Mittellinie in der Ebene x = 0. tab: Zeilen (z, y, Breite, Höhe oben, Höhe unten, Eckigkeit[, Verjüngung nach oben])"""
        from scipy.interpolate import CubicSpline, PchipInterpolator
        t = np.array(tab, float); l = np.r_[0, np.cumsum(np.hypot(np.diff(t[:, 0]), np.diff(t[:, 1])))]; s = np.linspace(0, l[-1], n)
        c = CubicSpline(l, t[:, :2]); d = c(s, 1); d /= np.linalg.norm(d, axis=1, keepdims=True); q = PchipInterpolator(l, t[:, 2:])(s); q = np.c_[q, np.zeros(n)] if q.shape[1] == 4 else q; A = np.c_[c(s), q[:, :4], s, d, q[:, 4]]
        i = len(self.off) - 1; self.lofts.append(A); self.off.append(self.off[-1] + n); self.z.append([ROHR, ab, k, g, self.off[i], self.off[i + 1], *[0] * 11]); return self
    rumpf = schlauch
    def fertig(self): self.P = np.array(self.z, float); self.lin = np.concatenate(self.lofts) if self.lofts else np.zeros((2, 10)); return self
    def __call__(self, V):
        V = np.ascontiguousarray(V, float); return (feld_viele if len(V) > 6000 else feld_wenige)(V, self.P, self.lin)   # wenige Punkte ohne Faden-Start, das ist um ein Vielfaches schneller
    def gruppen(self, V): return feld_gruppen(np.ascontiguousarray(V, float), self.P, self.lin)
    def normal(self, V, h=0.004):
        e = np.eye(3) * h; return unit(np.stack([self(V + e[k]) - self(V - e[k]) for k in range(3)], -1))
    def auf(self, V, n=6):
        """Punkte auf die Oberfläche ziehen."""
        V = np.array(V, float)
        for _ in range(n): V -= self.normal(V) * np.clip(self(V), -0.12, 0.12)[:, None] * 0.9
        return V


def drehung(x=0, y=0, z=0):
    x, y, z = np.radians([x, y, z]); cx, sx, cy, sy, cz, sz = cos(x), sin(x), cos(y), sin(y), cos(z), sin(z)
    return np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])


@njit(fastmath=True, cache=True)
def _smin(a, b, k):
    if k <= 1e-6: return min(a, b)
    h = max(k - abs(a - b), 0.0) / k; return min(a, b) - h * h * h * k / 6.0


@njit(fastmath=True, cache=True)
def _prim(P, x, y, z):
    if P[0] == 0.0:
        ax, ay, az = P[4], P[5], P[6]; bx, by, bz = P[7] - ax, P[8] - ay, P[9] - az; px, py, pz = x - ax, y - ay, z - az
        h = min(1.0, max(0.0, (px * bx + py * by + pz * bz) / max(bx * bx + by * by + bz * bz, 1e-12))); px -= h * bx; py -= h * by; pz -= h * bz
        return sqrt(px * px + py * py + pz * pz) - (P[10] + (P[11] - P[10]) * h)
    px, py, pz = x - P[4], y - P[5], z - P[6]; r0x, r0y, r0z, r1x, r1y, r1z = P[10], P[11], P[12], P[13], P[14], P[15]   # erste zwei Zeilen der Drehung, die dritte aus dem Kreuzprodukt
    # lokale Lage = R^T p; R steht zeilenweise, also Spalten nehmen
    r2x, r2y, r2z = r0y * r1z - r0z * r1y, r0z * r1x - r0x * r1z, r0x * r1y - r0y * r1x
    a = (r0x * px + r1x * py + r2x * pz) / P[7]; b = (r0y * px + r1y * py + r2y * pz) / P[8]; c = (r0z * px + r1z * py + r2z * pz) / P[9]
    k0 = sqrt(a * a + b * b + c * c)
    if k0 < 1e-6: return -min(P[7], P[8], P[9])
    a2, b2, c2 = a / P[7], b / P[8], c / P[9]; k1 = sqrt(a2 * a2 + b2 * b2 + c2 * c2); return k0 * (k0 - 1.0) / k1


@njit(fastmath=True, cache=True)
def _rumpf(L, n0, n1, x, y, z):
    """Abstand zum Schlauch. Rückgabe: Abstand, Lauflänge, seitlich, senkrecht (in Querschnittslage). Die Lage auf der Mittellinie ist stetig
    (Schnitt mit der Querschnittsebene, Richtungen zwischen den Stützen gemischt), darum entstehen keine Stufen."""
    best = 1e18; bi = -1; bh = 0.0; x = abs(x)
    f0 = (z - L[n0, 0]) * L[n0, 7] + (y - L[n0, 1]) * L[n0, 8]
    for i in range(n0, n1 - 1):
        f1 = (z - L[i + 1, 0]) * L[i + 1, 7] + (y - L[i + 1, 1]) * L[i + 1, 8]
        if f0 >= 0 and f1 < 0:
            h = f0 / (f0 - f1); ez, ey = z - (L[i, 0] + h * (L[i + 1, 0] - L[i, 0])), y - (L[i, 1] + h * (L[i + 1, 1] - L[i, 1])); q = ez * ez + ey * ey
            if q < best: best = q; bi = i; bh = h
        f0 = f1
    zu = 0.0
    for e in range(2):   # Enden
        i = n0 if e == 0 else n1 - 1; q = (z - L[i, 0]) ** 2 + (y - L[i, 1]) ** 2
        if q < best * 0.9999 and (bi < 0 or q < best): 
            l = (z - L[i, 0]) * L[i, 7] + (y - L[i, 1]) * L[i, 8]
            if (e == 0 and l < 0) or (e == 1 and l >= 0): best = q; bi = n0 if e == 0 else n1 - 2; bh = 0.0 if e == 0 else 1.0; zu = abs(l)
    i, h = max(bi, n0), bh; g = 1 - h; tz, ty = g * L[i, 7] + h * L[i + 1, 7], g * L[i, 8] + h * L[i + 1, 8]; l = sqrt(tz * tz + ty * ty); tz /= l; ty /= l
    ez, ey = z - (g * L[i, 0] + h * L[i + 1, 0]), y - (g * L[i, 1] + h * L[i + 1, 1]); b = -ez * ty + ey * tz
    w = g * L[i, 2] + h * L[i + 1, 2]; hu = g * L[i, 3] + h * L[i + 1, 3]; hd = g * L[i, 4] + h * L[i + 1, 4]; e = g * L[i, 5] + h * L[i + 1, 5]; s = g * L[i, 6] + h * L[i + 1, 6]
    hh = hu if b > 0 else hd; w = w * (1 - (g * L[i, 9] + h * L[i + 1, 9]) * min(1.0, max(-0.4, b / hh))); u, v = x / w, abs(b) / hh; k = (u ** e + v ** e) ** (1.0 / e); r = sqrt(x * x + b * b)
    d = r * (1 - 1 / k) if k > 0.05 else -min(w, hh)
    if zu > 0: d = sqrt(max(d, 0.0) ** 2 + zu * zu)
    return d, s, x, b


@njit(fastmath=True, cache=True)
def _seil(L, n0, n1, x, y, z):
    m = 1e9
    for i in range(n0, n1 - 1):
        ax, ay, az = L[i, 0], L[i, 1], L[i, 2]; bx, by, bz = L[i + 1, 0] - ax, L[i + 1, 1] - ay, L[i + 1, 2] - az; px, py, pz = x - ax, y - ay, z - az
        h = min(1.0, max(0.0, (px * bx + py * by + pz * bz) / max(bx * bx + by * by + bz * bz, 1e-12))); px -= h * bx; py -= h * by; pz -= h * bz
        m = min(m, sqrt(px * px + py * py + pz * pz) - (L[i, 3] + (L[i + 1, 3] - L[i, 3]) * h))
    return m


@njit(fastmath=True, cache=True)
def _wert(P, L, x, y, z):
    if P[0] == 2.0: return _rumpf(L, int(P[4]), int(P[5]), x, y, z)[0]
    if P[0] == 3.0: return _seil(L, int(P[4]), int(P[5]), x, y, z)
    return _prim(P, x, y, z)


@njit(fastmath=True, cache=True)
def feld_eins(P, L, x, y, z):
    x = abs(x); d = 1e3
    for i in range(P.shape[0]):
        q = _wert(P[i], L, x, y, z)
        if P[i, 1] == 0.0: d = _smin(d, q, P[i, 2])
        else: d = -_smin(-d, q, P[i, 2])
    return d


@njit(parallel=True, fastmath=True, cache=True)
def feld_viele(V, P, L):
    o = np.empty(V.shape[0])
    for i in prange(V.shape[0]): o[i] = feld_eins(P, L, V[i, 0], V[i, 1], V[i, 2])
    return o


@njit(fastmath=True, cache=True)
def feld_wenige(V, P, L):
    o = np.empty(V.shape[0])
    for i in range(V.shape[0]): o[i] = feld_eins(P, L, V[i, 0], V[i, 1], V[i, 2])
    return o


@njit(parallel=True, fastmath=True, cache=True)
def feld_gruppen(V, P, L):
    """Abstand je Gruppe, dazu Lauflänge und Querschnittslage des ersten Schlauchs (Rumpf)."""
    ng = 1
    for i in range(P.shape[0]): ng = max(ng, int(P[i, 3]) + 1)
    D = np.full((V.shape[0], ng), 1e3); S = np.empty((V.shape[0], 3))
    for i in prange(V.shape[0]):
        x, y, z = abs(V[i, 0]), V[i, 1], V[i, 2]; d, s, a, b = _rumpf(L, int(P[0, 4]), int(P[0, 5]), x, y, z); S[i, 0] = s; S[i, 1] = a; S[i, 2] = b
        for j in range(P.shape[0]):
            if P[j, 1] == 0.0: g = int(P[j, 3]); D[i, g] = min(D[i, g], _wert(P[j], L, x, y, z))
    return D, S


@njit(parallel=True, fastmath=True, cache=True)
def _gitter(X, Y, Z, P, L):
    """Feld auf dem Gitter; Blöcke, die weit von der Oberfläche liegen, werden nur einmal berechnet."""
    nx, ny, nz = len(X), len(Y), len(Z); F = np.empty((nx, ny, nz), np.float32); B = 8
    for bx in prange((nx + B - 1) // B):
        for by in range((ny + B - 1) // B):
            for bz in range((nz + B - 1) // B):
                i0, i1, j0, j1, k0, k1 = bx * B, min(nx, bx * B + B), by * B, min(ny, by * B + B), bz * B, min(nz, bz * B + B)
                cx, cy, cz = (X[i0] + X[i1 - 1]) / 2, (Y[j0] + Y[j1 - 1]) / 2, (Z[k0] + Z[k1 - 1]) / 2; r = sqrt((X[i1 - 1] - X[i0]) ** 2 + (Y[j1 - 1] - Y[j0]) ** 2 + (Z[k1 - 1] - Z[k0]) ** 2) / 2
                d = feld_eins(P, L, cx, cy, cz)
                if abs(d) > r * 1.6 + 0.25:
                    F[i0:i1, j0:j1, k0:k1] = d; continue
                for i in range(i0, i1):
                    for j in range(j0, j1):
                        for k in range(k0, k1): F[i, j, k] = feld_eins(P, L, X[i], Y[j], Z[k])
    return F


def achse(*st):
    """Ungleichmäßige Achse: achse(von, (bis, Schritt), (bis, Schritt) …)"""
    a = [st[0]]
    for bis, h in st[1:]: n = max(1, int(round((bis - a[-1]) / h))); a += list(np.linspace(a[-1], bis, n + 1)[1:])
    return np.array(a)


def netz(feld, X, Y, Z):
    """Marching Cubes auf dem Gitter X (ab 0), Y, Z. Rückgabe: Ecken, Dreiecke (halber Körper, offen bei x = 0)."""
    from skimage.measure import marching_cubes
    F = _gitter(X, Y, Z, feld.P, feld.lin); V, T, _, _ = marching_cubes(F, 0.0); V = np.stack([np.interp(V[:, k], np.arange(len(A)), A) for k, A in enumerate((X, Y, Z))], 1); T = T[:, ::-1].copy()
    # größtes zusammenhängendes Stück
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n, l = connected_components(coo_matrix((np.ones(len(T) * 2), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), (len(V), len(V))), False); k = np.bincount(l).argmax(); T = T[l[T[:, 0]] == k]
    V, T = knapp(V, T); m = V[:, 0] < 1e-5; V[m, 0] = 0
    a = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); c = V[T].mean(1)
    if (a * feld.normal(c)).sum(1).mean() < 0: T = T[:, ::-1].copy()
    return V, T


def knapp(V, T): u, i = np.unique(T, return_inverse=True); return V[u], i.reshape(T.shape)


def einfacher(V, T, ziel, feld=None, agg=4):
    import fast_simplification as fs
    v, t = fs.simplify(V.astype(np.float32), T.astype(np.int32), target_count=int(ziel), agg=agg); v = v.astype(float); m = v[:, 0] < 2e-3; v[m, 0] = 0
    if feld is not None: q = ~m; v[q] = feld.auf(v[q], 3)
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; a = np.linalg.norm(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), axis=1); return knapp(v, t[a > 1e-9])


# ================================================================ Rauschen und Zellen
@njit(fastmath=True, cache=True)
def _h(i, j, k, s):
    n = (i * 374761393 + j * 668265263 + k * 2147483647 + s * 1274126177) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; n = ((n ^ (n >> 16)) * 2246822519) & 0xffffffff; return ((n ^ (n >> 13)) & 0xffffff) / 16777215.0


@njit(fastmath=True, cache=True)
def rausch1(x, y, z, s):
    i, j, k = int(floor(x)), int(floor(y)), int(floor(z)); a, b, c = x - i, y - j, z - k; a = a * a * a * (a * (a * 6 - 15) + 10); b = b * b * b * (b * (b * 6 - 15) + 10); c = c * c * c * (c * (c * 6 - 15) + 10); r = 0.0
    for di in range(2):
        for dj in range(2):
            for dk in range(2): r += _h(i + di, j + dj, k + dk, s) * (a if di else 1 - a) * (b if dj else 1 - b) * (c if dk else 1 - c)
    return r


@njit(parallel=True, fastmath=True, cache=True)
def rausch(V, f, okt, s):
    """Fraktales Rauschen 0..1"""
    o = np.empty(V.shape[0])
    for n in prange(V.shape[0]):
        a, r, w, q = 1.0, 0.0, 0.0, f
        for k in range(okt): r += a * rausch1(V[n, 0] * q, V[n, 1] * q, V[n, 2] * q, s + k); w += a; a *= 0.5; q *= 2.03
        o[n] = r / w
    return o


@njit(parallel=True, fastmath=True, cache=True)
def zellen(V, g, s):
    """Worley: Abstand zur nächsten und zweitnächsten Zelle in Zellgrößen, echter Kantenabstand, Zufallszahl der Zelle."""
    o = np.empty((V.shape[0], 3))
    for n in prange(V.shape[0]):
        x, y, z = V[n, 0] / g, V[n, 1] / g, V[n, 2] / g; i, j, k = int(floor(x)), int(floor(y)), int(floor(z)); b = 1e9; bx = by = bz = 0.0; r = 0.0
        for di in range(-1, 2):
            for dj in range(-1, 2):
                for dk in range(-1, 2):
                    a, c, e = i + di, j + dj, k + dk; px, py, pz = a + _h(a, c, e, s) - x, c + _h(a, c, e, s + 1) - y, e + _h(a, c, e, s + 2) - z; d = px * px + py * py + pz * pz
                    if d < b: b = d; bx, by, bz = px, py, pz; r = _h(a, c, e, s + 3)
        m = 1e9
        for di in range(-2, 3):
            for dj in range(-2, 3):
                for dk in range(-2, 3):
                    a, c, e = i + di, j + dj, k + dk; px, py, pz = a + _h(a, c, e, s) - x, c + _h(a, c, e, s + 1) - y, e + _h(a, c, e, s + 2) - z; qx, qy, qz = px - bx, py - by, pz - bz; l = sqrt(qx * qx + qy * qy + qz * qz)
                    if l > 1e-6: m = min(m, ((px + bx) * qx + (py + by) * qy + (pz + bz) * qz) / (2 * l))
        o[n, 0] = sqrt(b); o[n, 1] = m; o[n, 2] = r
    return o


# ================================================================ Schuppen: überlappende Schilde an frei verteilten Punkten
@njit(parallel=True, fastmath=True, cache=True)
def schuppen(V, N, idx, C, U, W, G, spitz, sd):
    """V, N: Punkte mit Normale; idx: nächste Schuppen je Punkt; C, U, W: Mitte, Laufrichtung, Querrichtung; G: (halbe Länge, halbe Breite).
    Rückgabe: Höhe 0..1, Kantenabstand 0..1, Kiel, Nummer. Oben liegt die Schuppe, deren hinteres Ende den Punkt deckt (wie Dachziegel)."""
    n, K = idx.shape; o = np.zeros((n, 6))
    for i in prange(n):
        bu = -9.0; bj = -1; be = 0.0; bv = 0.0
        for k in range(K):
            j = idx[i, k]
            if j >= C.shape[0]: continue
            dx, dy, dz = V[i, 0] - C[j, 0], V[i, 1] - C[j, 1], V[i, 2] - C[j, 2]; u = (dx * U[j, 0] + dy * U[j, 1] + dz * U[j, 2]) / G[j, 0]; v = (dx * W[j, 0] + dy * W[j, 1] + dz * W[j, 2]) / G[j, 1]
            if u < -1.25 or u > 1.0 or abs(v) > 1: continue
            br = 1.0 if u < 0 else (1 - u ** spitz) ** (1 / spitz) if spitz >= 1 else (1 - u)
            br = br * (1.0 - 0.10 * max(0.0, u)); e = br - abs(v)
            if e <= 0: continue
            if u > bu: bu = u; bj = j; be = min(e, (1 - u) * 1.1); bv = v
        if bj < 0: o[i, 3] = -1; continue
        o[i, 0] = 0.30 + 0.70 * (0.5 + 0.5 * bu) ; o[i, 1] = min(1.0, be * 2.2); o[i, 2] = max(0.0, 1 - abs(bv) * 2.6) * min(1.0, be * 3) ; o[i, 3] = bj; o[i, 4] = bu; o[i, 5] = bv
    return o


# ================================================================ Backen
@njit(cache=True, fastmath=True)
def _raster(uv, T, n):
    I = np.full((n, n), -1, np.int32); B = np.zeros((n, n, 2), np.float32)
    for t in range(T.shape[0]):
        ax, ay = uv[T[t, 0], 0] * n - 0.5, uv[T[t, 0], 1] * n - 0.5; bx, by = uv[T[t, 1], 0] * n - 0.5, uv[T[t, 1], 1] * n - 0.5; cx, cy = uv[T[t, 2], 0] * n - 0.5, uv[T[t, 2], 1] * n - 0.5
        d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(d) < 1e-12: continue
        x0, x1 = max(0, int(floor(min(ax, bx, cx) - 1))), min(n - 1, int(floor(max(ax, bx, cx) + 2))); y0, y1 = max(0, int(floor(min(ay, by, cy) - 1))), min(n - 1, int(floor(max(ay, by, cy) + 2)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                u = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / d; v = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / d; w = 1 - u - v; m = min(u, v, w)
                if m >= -1e-6: I[y, x] = t; B[y, x, 0] = u; B[y, x, 1] = v
                elif I[y, x] < 0 and m > -0.35 and abs(d) > 0.02:   # knapp außerhalb: Rand mitnehmen, solange nichts darüber liegt
                    e = -m * abs(d) / max(1e-6, max(sqrt((bx - cx) ** 2 + (by - cy) ** 2), sqrt((ax - cx) ** 2 + (ay - cy) ** 2), sqrt((ax - bx) ** 2 + (ay - by) ** 2)))
                    if e < 1.0: I[y, x] = -2 - t; B[y, x, 0] = u; B[y, x, 1] = v
    return I, B


class Backen:
    """Texel eines Netzes: Lage, Normale, Tangentenrahmen wie im Spiel (three.js: Ableitung der UV), beliebige Eckwerte."""
    def __init__(self, V, N, uv, T, n):
        self.n = n; I, B = _raster(np.asarray(uv, float), np.asarray(T, np.int64), n); I = np.where(I < -1, -2 - I, I); self.m = I >= 0; self.y, self.x = np.nonzero(self.m); self.t = I[self.m]; self.T = T; b = B[self.m].astype(float); self.b = np.c_[b, 1 - b.sum(1)]
        self.P = self.wert(V); self.N = unit(self.wert(N)); tr = T; a, q, c = V[tr[:, 0]], V[tr[:, 1]], V[tr[:, 2]]; ua, uq, uc = uv[tr[:, 0]], uv[tr[:, 1]], uv[tr[:, 2]]
        e1, e2 = q - a, c - a; nn = np.cross(e1, e2); A = np.maximum((nn ** 2).sum(1), 1e-18)[:, None]; g1, g2 = np.cross(e2, nn) / A, np.cross(nn, e1) / A; d1, d2 = uq - ua, uc - ua
        Tu = g1 * d1[:, :1] + g2 * d2[:, :1]; Tv = g1 * d1[:, 1:] + g2 * d2[:, 1:]; self.Tu, self.Tv = Tu[self.t], Tv[self.t]   # Anstieg von u und v auf der Fläche (1/m)
    def wert(self, A): A = np.asarray(A, float); q = A[self.T[self.t]]; return (q * self.b.reshape(self.b.shape + (1,) * (q.ndim - 2))).sum(1)
    def tangenten(self):
        t = self.Tu - self.N * (self.Tu * self.N).sum(1)[:, None]; b = self.Tv - self.N * (self.Tv * self.N).sum(1)[:, None]; s = 1 / np.sqrt(np.maximum(np.maximum((t * t).sum(1), (b * b).sum(1)), 1e-18))[:, None]; return t * s, b * s
    def normalkarte(self, Z):
        """Z: gewünschte Normalen in Modelllage -> Farben der Normalkarte."""
        t, b = self.tangenten(); M = np.stack([t, b, self.N], 2); det = np.linalg.det(M); ok = np.abs(det) > 1e-3; k = np.zeros_like(Z); k[:, 2] = 1; k[ok] = np.linalg.solve(M[ok], Z[ok][..., None])[..., 0]; k[:, 2] = np.maximum(k[:, 2], 0.05); return unit(k) * 0.5 + 0.5
    def bild(self, A, rand=8, leer=0.0):
        """Werte je Texel -> Bild, mit übergezogenem Rand."""
        A = np.asarray(A, float); A = A[:, None] if A.ndim == 1 else A; im = np.full((self.n, self.n, A.shape[1]), leer, np.float32); im[self.m] = A
        from scipy.ndimage import distance_transform_edt
        d, (iy, ix) = distance_transform_edt(~self.m, return_indices=True); q = im[iy, ix]; return q   # überall der nächste Texel: keine Nähte in den kleineren Stufen


def verdeckung(P, N, V, T, strahlen=48, weit=2.5, seed=1, ab=0.012):
    """Umgebungsverschattung mit Strahlen gegen das Netz (Embree). 1 = frei."""
    from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
    sc = rs.EmbreeScene(); TriangleMesh(sc, V[T].astype(np.float32)); r = np.random.default_rng(seed); o = np.zeros(len(P)); t = unit(np.where(np.abs(N[:, :1]) < 0.8, np.cross(N, [1.0, 0, 0]), np.cross(N, [0, 1.0, 0]))); b = np.cross(N, t); org = (P + N * ab).astype(np.float32)
    phi0 = r.random(len(P)) * 6.283
    for k in range(strahlen):
        u = (k + 0.5) / strahlen; w = sqrt(1 - u); s = sqrt(u); ph = phi0 + k * 2.399963; d = (t * (np.cos(ph) * s)[:, None] + b * (np.sin(ph) * s)[:, None] + N * w).astype(np.float32)
        h = sc.run(org, d, query='DISTANCE'); o += np.clip(h / weit, 0, 1) ** 0.6
    return o / strahlen


def spiegeln(V, T, *felder):
    """Halbes Netz verdoppeln: Ecken bei x = 0 werden geteilt. felder: (Feld, Art) mit Art 'v' (Vektor, x wird gespiegelt) oder 's' (bleibt)."""
    m = V[:, 0] > 1e-6; idx = np.full(len(V), -1); idx[~m] = np.nonzero(~m)[0]; idx[m] = len(V) + np.arange(m.sum()); V2 = np.r_[V, V[m] * [-1, 1, 1]]; T2 = np.r_[T, idx[T][:, ::-1]]; out = []
    for A, art in felder: out.append(np.r_[A, A[m] * ([-1, 1, 1] if art == 'v' else 1)])
    return V2, T2, *out, m

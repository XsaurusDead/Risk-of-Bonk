"""Facettierte Low-Poly-Geometrie für Raureif. Ein Mesh ist eine indizierte Dreiecksliste mit Farbe,
Material-Kennung und Knochen je Fläche. Beim Export wird jede Fläche flach schattiert (eigene Ecken)."""
import numpy as np

# ---------------------------------------------------------------------- Farben
def hexrgb(h):
    if isinstance(h, (tuple, list, np.ndarray)): return np.asarray(h[:3], float)
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])

def lin(c):
    c = np.asarray(c, float); return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

def mix(a, b, t): return hexrgb(a) * (1 - t) + hexrgb(b) * t


def rotmat(rx=0, ry=0, rz=0):
    x, y, z = np.radians([rx, ry, rz])
    Rx = np.array([[1, 0, 0], [0, np.cos(x), -np.sin(x)], [0, np.sin(x), np.cos(x)]])
    Ry = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]])
    Rz = np.array([[np.cos(z), -np.sin(z), 0], [np.sin(z), np.cos(z), 0], [0, 0, 1]])
    return Rx @ Ry @ Rz


def _hash(p, seed):
    """Deterministisches Rauschen je Ecke aus der (gerundeten) Position: gleiche Stelle -> gleicher Versatz."""
    q = np.round(np.asarray(p) * 1000).astype(np.int64)
    h = (q[:, 0] * 73856093) ^ (q[:, 1] * 19349663) ^ (q[:, 2] * 83492791) ^ (seed * 2654435761)
    h = (h ^ (h >> 13)) * 1274126177
    out = []
    for k in range(3):
        hk = (h * (k * 2 + 1) + k * 97531) & 0xFFFFFF
        out.append(hk / 0xFFFFFF * 2 - 1)
    return np.stack(out, 1)


class M:
    def __init__(self, V=None, F=None, col='#ffffff', mat='solid', bone=0):
        self.V = np.zeros((0, 3)) if V is None else np.asarray(V, float).reshape(-1, 3)
        self.F = np.zeros((0, 3), int) if F is None else np.asarray(F, int).reshape(-1, 3)
        n = len(self.F)
        self.C = np.tile(hexrgb(col), (n, 1))
        self.T = np.array([mat] * n, dtype=object)
        self.B = np.full(n, bone, int)

    def copy(self):
        m = M(); m.V = self.V.copy(); m.F = self.F.copy(); m.C = self.C.copy(); m.T = self.T.copy(); m.B = self.B.copy(); return m

    def __add__(self, o):
        if o is None: return self.copy()
        m = M(); m.V = np.vstack([self.V, o.V]); m.F = np.vstack([self.F, o.F + len(self.V)])
        m.C = np.vstack([self.C, o.C]); m.T = np.concatenate([self.T, o.T]); m.B = np.concatenate([self.B, o.B]); return m

    __radd__ = lambda self, o: self.copy() if (o is None or o == 0) else o + self

    # ---------------------------------------------------------- Transformationen
    def t(self, x=0, y=0, z=0):
        if isinstance(x, (tuple, list, np.ndarray)): x, y, z = x
        self.V = self.V + [x, y, z]; return self

    def r(self, rx=0, ry=0, rz=0, about=None):
        R = rotmat(rx, ry, rz)
        if about is not None: self.V = (self.V - about) @ R.T + about
        else: self.V = self.V @ R.T
        return self

    def rm(self, R):
        self.V = self.V @ np.asarray(R).T; return self

    def s(self, x=1, y=None, z=None):
        if y is None: y = z = x
        self.V = self.V * [x, y, z]
        if x * y * z < 0: self.F = self.F[:, ::-1]
        return self

    def fn(self, f):
        self.V = np.asarray(f(self.V.copy()), float); return self

    def mx(self):
        """Gespiegelte Kopie (an der YZ-Ebene)."""
        return self.copy().s(-1, 1, 1)

    def jitter(self, a=0.03, seed=1, axes=(1, 1, 1)):
        self.V = self.V + _hash(self.V, seed) * a * np.asarray(axes, float); return self

    def taper(self, k_top=0.5, y0=None, y1=None, axis=1):
        y = self.V[:, axis]; y0 = y.min() if y0 is None else y0; y1 = y.max() if y1 is None else y1
        f = 1 + (k_top - 1) * np.clip((y - y0) / ((y1 - y0) or 1), 0, 1)
        o = [i for i in range(3) if i != axis]
        self.V[:, o[0]] *= f; self.V[:, o[1]] *= f; return self

    def bend(self, k, axis_from=1, axis_to=2):
        """Biegt entlang axis_from (meist Y) in Richtung axis_to: Versatz = k * h^2."""
        h = self.V[:, axis_from]; self.V[:, axis_to] += k * h * h; return self

    def twist(self, deg_per_m, axis=1):
        h = self.V[:, axis]; a = np.radians(deg_per_m) * h
        o = [i for i in range(3) if i != axis]
        x, z = self.V[:, o[0]].copy(), self.V[:, o[1]].copy()
        self.V[:, o[0]] = x * np.cos(a) - z * np.sin(a); self.V[:, o[1]] = x * np.sin(a) + z * np.cos(a); return self

    # ---------------------------------------------------------- Flächen-Eigenschaften
    def normals(self):
        a, b, c = self.V[self.F[:, 0]], self.V[self.F[:, 1]], self.V[self.F[:, 2]]
        n = np.cross(b - a, c - a); l = np.linalg.norm(n, axis=1, keepdims=True); l[l == 0] = 1
        return n / l

    def centers(self): return self.V[self.F].mean(1)

    def c(self, col): self.C[:] = hexrgb(col); return self

    def m(self, mat): self.T[:] = mat; return self

    def b(self, bone): self.B[:] = bone; return self

    def grad(self, c0, c1, axis=1, lo=None, hi=None):
        y = self.centers()[:, axis]; lo = y.min() if lo is None else lo; hi = y.max() if hi is None else hi
        t = np.clip((y - lo) / ((hi - lo) or 1), 0, 1)[:, None]
        self.C = hexrgb(c0) * (1 - t) + hexrgb(c1) * t; return self

    def vary(self, a=0.06, seed=3):
        rnd = _hash(self.centers(), seed)[:, 0]
        self.C = np.clip(self.C * (1 + a * rnd[:, None]), 0, 1); return self

    def snow(self, thresh=0.5, col='#f4f8fc', mat=None, jit=0.0, seed=7):
        """Flächen, die nach oben zeigen, werden zu Schnee."""
        ny = self.normals()[:, 1]
        if jit: ny = ny + _hash(self.centers(), seed)[:, 0] * jit
        sel = ny > thresh
        self.C[sel] = hexrgb(col); 
        if mat: self.T[sel] = mat
        return self

    def where(self, pred, col=None, mat=None):
        cen = self.centers(); nrm = self.normals(); sel = pred(cen, nrm)
        if col is not None: self.C[sel] = hexrgb(col)
        if mat is not None: self.T[sel] = mat
        return self

    # ---------------------------------------------------------- Export (flach schattiert)
    def clean(self, eps=1e-9):
        """Entartete Dreiecke (ohne Fläche) entfernen."""
        a, b, c = self.V[self.F[:, 0]], self.V[self.F[:, 1]], self.V[self.F[:, 2]]
        keep = np.linalg.norm(np.cross(b - a, c - a), axis=1) > eps
        m = self.copy(); m.F = m.F[keep]; m.C = m.C[keep]; m.T = m.T[keep]; m.B = m.B[keep]
        return m

    def flat(self):
        P = self.V[self.F].reshape(-1, 3)
        N = np.repeat(self.normals(), 3, axis=0)
        C = np.repeat(self.C, 3, axis=0)
        return P, N, C

    def bounds(self):
        return self.V.min(0), self.V.max(0)

    def ntris(self): return len(self.F)


def merge(ms):
    out = M()
    for m in ms:
        if m is not None: out = out + m
    return out


# ====================================================================== Grundkörper
def box(w=1, h=1, d=1, col='#ffffff', mat='solid', center_y=False):
    x, y, z = w / 2, h, d / 2
    y0 = -h / 2 if center_y else 0; y1 = y0 + h
    V = [(-x, y0, -z), (x, y0, -z), (x, y1, -z), (-x, y1, -z), (-x, y0, z), (x, y0, z), (x, y1, z), (-x, y1, z)]
    F = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (3, 7, 6), (3, 6, 2), (0, 4, 7), (0, 7, 3), (1, 2, 6), (1, 6, 5)]
    return M(V, F, col, mat)


def lathe(prof, n=8, col='#ffffff', mat='solid', cap0=True, cap1=True, phase=0.0):
    """prof: Liste (radius, y) von unten nach oben. Radius 0 erzeugt eine Spitze."""
    prof = [(float(r), float(y)) for r, y in prof]
    V, F, rings = [], [], []
    for r, y in prof:
        if r < 1e-6: rings.append([len(V)]); V.append((0, y, 0)); continue
        ring = []
        for i in range(n):
            a = (i + phase) / n * 2 * np.pi; ring.append(len(V)); V.append((np.sin(a) * r, y, np.cos(a) * r))
        rings.append(ring)
    for a, b in zip(rings[:-1], rings[1:]):
        if len(a) == 1 and len(b) == 1: continue
        if len(a) == 1:
            for i in range(n): F.append((a[0], b[i], b[(i + 1) % n]))
        elif len(b) == 1:
            for i in range(n): F.append((a[i], b[0], a[(i + 1) % n]))
        else:
            for i in range(n):
                j = (i + 1) % n; F += [(a[i], b[i], b[j]), (a[i], b[j], a[j])]
    if cap0 and len(rings[0]) > 1:
        c = len(V); V.append((0, prof[0][1], 0)); r0 = rings[0]
        for i in range(n): F.append((c, r0[(i + 1) % n], r0[i]))
    if cap1 and len(rings[-1]) > 1:
        c = len(V); V.append((0, prof[-1][1], 0)); r1 = rings[-1]
        for i in range(n): F.append((c, r1[i], r1[(i + 1) % n]))
    return M(V, np.asarray(F)[:, ::-1], col, mat)


def cyl(r=0.5, h=1, n=8, r2=None, col='#ffffff', mat='solid', caps=True, phase=0.0):
    return lathe([(r, 0), (r if r2 is None else r2, h)], n, col, mat, caps, caps, phase)


def cone(r=0.5, h=1, n=8, col='#ffffff', mat='solid', phase=0.0):
    return lathe([(r, 0), (0, h)], n, col, mat, True, False, phase)


def ico(r=0.5, sub=1, col='#ffffff', mat='solid'):
    t = (1 + 5 ** 0.5) / 2
    V = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
         (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    V = [np.array(v, float) / np.linalg.norm(v) for v in V]
    for _ in range(sub):
        cache, F2 = {}, []
        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in cache:
                v = V[a] + V[b]; V.append(v / np.linalg.norm(v)); cache[k] = len(V) - 1
            return cache[k]
        for a, b, c in F:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a); F2 += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        F = F2
    return M(np.array(V) * r, F, col, mat)


def sphere(r=0.5, nu=8, nv=5, col='#ffffff', mat='solid'):
    prof = [(r * np.sin(np.pi * i / nv), -r * np.cos(np.pi * i / nv)) for i in range(nv + 1)]
    prof[0] = (0, -r); prof[-1] = (0, r)
    return lathe(prof, nu, col, mat, False, False)


def crystal(r=0.3, h=1.2, n=6, tip=0.35, base=0.12, col='#bfe8ff', mat='ice', phase=0.0):
    """Kristallsäule: Prisma mit Spitze oben und kurzer Spitze unten."""
    return lathe([(0, -base * h), (r, 0), (r * 0.92, h * (1 - tip)), (0, h)], n, col, mat, phase=phase)


def extrude(poly, depth=0.2, col='#ffffff', mat='solid', center=True):
    """poly: Umriss (k,2) in der XY-Ebene gegen den Uhrzeigersinn, ausgezogen entlang Z."""
    P = np.asarray(poly, float); k = len(P)
    z0, z1 = (-depth / 2, depth / 2) if center else (0, depth)
    V = [(x, y, z1) for x, y in P] + [(x, y, z0) for x, y in P]
    F = []
    # Deckflächen per Ohrenschnitt
    tri = _earcut(P)
    for a, b, c in tri: F.append((a, b, c)); F.append((k + a, k + c, k + b))
    for i in range(k):
        j = (i + 1) % k; F += [(i, k + i, k + j), (i, k + j, j)]
    return M(V, F, col, mat)


def _earcut(P):
    idx = list(range(len(P))); tris = []
    area = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
    if area < 0: idx = idx[::-1]
    def inside(p, a, b, c):
        d1 = (p[0] - b[0]) * (a[1] - b[1]) - (a[0] - b[0]) * (p[1] - b[1])
        d2 = (p[0] - c[0]) * (b[1] - c[1]) - (b[0] - c[0]) * (p[1] - c[1])
        d3 = (p[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (p[1] - a[1])
        return not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0))
    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1; n = len(idx)
        for i in range(n):
            a, b, c = idx[(i - 1) % n], idx[i], idx[(i + 1) % n]
            pa, pb, pc = P[a], P[b], P[c]
            if (pb[0] - pa[0]) * (pc[1] - pa[1]) - (pb[1] - pa[1]) * (pc[0] - pa[0]) <= 1e-12: continue
            if any(inside(P[o], pa, pb, pc) for o in idx if o not in (a, b, c)): continue
            tris.append((a, b, c)); idx.pop(i); break
        else:
            break
    if len(idx) == 3: tris.append(tuple(idx))
    if area < 0: tris = [(a, c, b) for a, b, c in tris]
    return tris


def tube(path, r=0.1, n=6, col='#ffffff', mat='solid', r_end=None, caps=True):
    """Röhre entlang einer Punktfolge; Radius läuft linear von r nach r_end."""
    P = np.asarray(path, float); k = len(P)
    rr = np.linspace(r, r if r_end is None else r_end, k)
    V, F = [], []
    up = np.array([0, 1, 0.0])
    prev_n = None
    for i in range(k):
        d = P[min(i + 1, k - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d) or 1
        if prev_n is None:
            ref = up if abs(d @ up) < 0.9 else np.array([1, 0, 0.0])
            nrm = np.cross(d, ref); nrm /= np.linalg.norm(nrm)
        else:
            nrm = prev_n - d * (prev_n @ d); nrm /= np.linalg.norm(nrm) or 1
        prev_n = nrm; bi = np.cross(d, nrm)
        for j in range(n):
            a = j / n * 2 * np.pi
            V.append(P[i] + (nrm * np.cos(a) + bi * np.sin(a)) * rr[i])
    for i in range(k - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n; c, d2 = a + n, b + n
            F += [(a, c, d2), (a, d2, b)]
    if caps:
        if rr[0] > 1e-6:
            c0 = len(V); V.append(P[0]); F += [(c0, (j + 1) % n, j) for j in range(n)]
        if rr[-1] > 1e-6:
            c1 = len(V); V.append(P[-1]); F += [(c1, (k - 1) * n + j, (k - 1) * n + (j + 1) % n) for j in range(n)]
    return M(V, np.asarray(F)[:, ::-1], col, mat)


def torus(R=1, r=0.1, n=12, m=5, col='#ffffff', mat='solid', arc=360):
    V, F = [], []
    full = arc >= 359.9; nn = n if full else n + 1
    for i in range(nn):
        a = np.radians(arc) * i / n
        cx, cz = np.cos(a), np.sin(a)
        for j in range(m):
            b = j / m * 2 * np.pi
            rr = R + r * np.cos(b)
            V.append((cx * rr, r * np.sin(b), cz * rr))
    for i in range(n):
        i2 = (i + 1) % nn if full else i + 1
        for j in range(m):
            j2 = (j + 1) % m
            a, b, c, d = i * m + j, i * m + j2, i2 * m + j2, i2 * m + j
            F += [(a, b, c), (a, c, d)]
    return M(V, F, col, mat)


def plane(w=1, d=1, nx=1, nz=1, col='#ffffff', mat='solid'):
    V, F = [], []
    for i in range(nz + 1):
        for j in range(nx + 1):
            V.append((-w / 2 + w * j / nx, 0, -d / 2 + d * i / nz))
    for i in range(nz):
        for j in range(nx):
            a = i * (nx + 1) + j; b = a + 1; c = a + nx + 1; d2 = c + 1
            F += [(a, c, b), (b, c, d2)]
    return M(V, F, col, mat)


def disc(r=1, n=12, col='#ffffff', mat='solid', y=0):
    V = [(0, y, 0)] + [(np.sin(i / n * 2 * np.pi) * r, y, np.cos(i / n * 2 * np.pi) * r) for i in range(n)]
    F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    return M(V, F, col, mat)


def blob(r=0.5, sub=1, sq=0.6, a=0.12, seed=1, col='#f4f8fc', mat='solid'):
    """Unregelmäßiger, flachgedrückter Klumpen (Schnee, Fels)."""
    m = ico(r, sub, col, mat).s(1, sq, 1).jitter(r * a, seed)
    return m


def rock(r=1, sub=1, sq=0.7, a=0.22, seed=1, col='#8a96a6', mat='solid', flat_bottom=True):
    m = ico(r, sub, col, mat).jitter(r * a, seed).s(1, sq, 1)
    if flat_bottom:
        y0 = m.V[:, 1].min() * 0.55; m.V[:, 1] = np.maximum(m.V[:, 1], y0); m.t(0, -y0, 0)
    return m


def around(fn, n, radius, y=0, phase=0.0, turn=True):
    """n Kopien von fn(i) im Kreis; turn: lokale +Z zeigt nach außen."""
    out = M()
    for i in range(n):
        a = (i + phase) / n * 360
        p = fn(i).t(0, 0, radius)
        if turn: p.r(0, a, 0)
        else:
            p.t(0, 0, -radius); p.t(np.sin(np.radians(a)) * radius, 0, np.cos(np.radians(a)) * radius)
        out = out + p.t(0, y, 0)
    return out


def icicles(xs, y, lens, r=0.06, n=5, col='#cfefff', mat='ice', z=0.0):
    out = M()
    for x, L in zip(xs, lens):
        out = out + lathe([(r, 0), (r * 0.7, -L * 0.45), (0, -L)], n, col, mat).t(x, y, z)
    return out

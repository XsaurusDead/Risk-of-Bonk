"""Formen für das Magierschloss: Netze mit Lage, Normale, Textur-Koordinate (Atlas-Streifen), Farbton und Glanz.
S.q = Feinheit: 1.0 für die volle Fassung, darunter für die leichte (Quest)."""
import numpy as np
import mapbox_earcut as earcut
from textur import STREIFEN, W as TW

TAU = 2 * np.pi
MATS = ['atlas', 'farbe', 'flamme', 'aqua', 'lila', 'gruen', 'gluehen']   # farbe = einfärbbarer Stoff (Sessel, Banner, Vorhang)


class S:
    q = 1.0
    spar = False   # Bausteine, die sehr oft vorkommen (Regale, Säulen): gröbere Einteilung bei gleicher Form
    rng = np.random.default_rng(1)
    offen = False  # Texturlage ungespiegelt mitführen, falten() teilt die Dreiecke an den Spiegelkanten


def voll(): return S.q > 0.5
def ganz(): return S.q > 0.9   # Einzeldatei; darunter, aber über 0.5: PC-Fassung im Spiel
def det(n, mn=3): return max(mn, int(round(n * S.q * (0.72 if S.spar and voll() else 1))))
def zuf(a=0.0, b=1.0, n=None): return S.rng.uniform(a, b, n)


def lin(h):
    if isinstance(h, str):
        h = h.lstrip('#'); c = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255
    else: c = np.asarray(h, float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


class M:
    """Netz: P Lage, N Normale, U Textur, C Farbton (linear), G Glanz, F Dreiecke, K Stoff je Dreieck."""
    __slots__ = ('P', 'N', 'U', 'C', 'G', 'F', 'K')

    def __init__(s, P=None, N=None, U=None, C=None, G=None, F=None, K=None):
        s.P = np.zeros((0, 3)) if P is None else P; n = len(s.P)
        s.N = np.zeros((0, 3)) if N is None else N; s.U = np.zeros((n, 2)) if U is None else U
        s.C = np.ones((n, 3)) if C is None else C; s.G = np.zeros(n) if G is None else G
        s.F = np.zeros((0, 3), int) if F is None else F; s.K = np.zeros(len(s.F), int) if K is None else K

    def __add__(a, b):
        if b is None or not len(b.P): return a
        if not len(a.P): return b
        return M(np.concatenate([a.P, b.P]), np.concatenate([a.N, b.N]), np.concatenate([a.U, b.U]), np.concatenate([a.C, b.C]),
                 np.concatenate([a.G, b.G]), np.concatenate([a.F, b.F + len(a.P)]), np.concatenate([a.K, b.K]))
    __radd__ = lambda b, a: b if a == 0 or a is None else a + b
    def kopie(s): return M(s.P.copy(), s.N.copy(), s.U.copy(), s.C.copy(), s.G.copy(), s.F.copy(), s.K.copy())
    def t(s, x=0, y=0, z=0): m = s.kopie(); m.P = m.P + [x, y, z]; return m
    def mat(s, A):
        m = s.kopie(); A = np.asarray(A, float); m.P = m.P @ A.T; B = np.linalg.inv(A).T; n = m.N @ B.T
        m.N = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        if np.linalg.det(A) < 0: m.F = m.F[:, ::-1]
        return m
    def r(s, x=0, y=0, z=0): return s.mat(rot(x, y, z))
    def s_(s, x=1, y=None, z=None): y = x if y is None else y; z = x if z is None else z; return s.mat(np.diag([x, y, z]))
    def sx(s): return s.mat(np.diag([-1, 1, 1]))
    def sz(s): return s.mat(np.diag([1, 1, -1]))
    def f(s, c, g=None):
        m = s.kopie(); m.C = m.C * lin(c)
        if g is not None: m.G = np.full(len(m.P), g)
        return m
    def stoff(s, k): m = s.kopie(); m.K = np.full(len(m.F), MATS.index(k)); return m
    def an(s, x, y=None, z=None, dreh=0):
        """An eine Reihe von Punkten setzen: Liste (x, y, z)."""
        return sum(s.r(0, dreh, 0).t(*p) for p in x)
    def verlauf(s, unten, oben, y0=None, y1=None):
        m = s.kopie(); y = m.P[:, 1]; y0 = y.min() if y0 is None else y0; y1 = y.max() if y1 is None else y1
        t = np.clip((y - y0) / max(1e-6, y1 - y0), 0, 1)[:, None]; m.C = m.C * (lin(unten) * (1 - t) + lin(oben) * t); return m
    def biege(s, fn):
        """Lage verformen und Normalen neu berechnen (glatt innerhalb gemeinsamer Ecken)."""
        m = s.kopie(); m.P = fn(m.P); alt = m.N; m.N = normalen(m.P, m.F, alt); return m
    @property
    def tris(s): return len(s.F)
    def box(s): return s.P.min(0), s.P.max(0)


def rot(x=0, y=0, z=0):
    x, y, z = np.radians([x, y, z]); cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])


def normalen(P, F, alt=None):
    fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = np.zeros_like(P)
    key = np.round(P * 20000).astype(np.int64)
    if alt is not None: key = np.hstack([key, np.round(alt * 6).astype(np.int64)])   # harte Kanten bleiben hart
    _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); Q = np.zeros((inv.max() + 1, 3))
    for k in range(3): np.add.at(Q, inv[F[:, k]], fn)
    N = Q[inv]; l = np.linalg.norm(N, axis=1, keepdims=True); N = np.where(l > 1e-14, N / np.maximum(l, 1e-14), alt if alt is not None else [0, 1, 0]); return N


def kreuz2(a, b): return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]
def pingpong(v): v = np.abs(v) % 2.0; return np.where(v > 1, 2 - v, v)


def uv(stoff, u, v, u0=None, skal=1.0, band=False):
    """u, v in Metern -> Atlas. band: v läuft schon von 0 bis 1 über den ganzen Streifen."""
    y0, h, LU, HV = STREIFEN[stoff]; u0 = zuf() if u0 is None else u0; pad = 0.6 if band else 3.0
    if S.offen and not band: return np.stack([np.asarray(u) / LU * skal + u0, KENN * (1 + NR[stoff]) + KENN / 2 + np.asarray(v) / HV * skal], -1)   # noch ungespiegelt, falten() teilt an den Spiegelkanten
    vv = np.clip(v, 0, 1) if band else pingpong(np.asarray(v) / HV * skal)
    return np.stack([np.asarray(u) / LU * skal + u0, (y0 + pad + vv * (h - 2 * pad)) / TW], -1)


KENN = 10000.0; NR = {k: i for i, k in enumerate(STREIFEN)}


def falten(m, spiel=0.12):
    """Die Streifen des Atlas sind quer gespiegelt aneinandergesetzt. Liegt die Spiegelkante mitten in einem Dreieck, verschmiert das Bild dort zu Strichen.
    Hier werden solche Dreiecke genau an der Kante geteilt. spiel: so weit (in Streifenbreiten) darf ein Dreieck über die Kante ragen, dann wird die Ecke auf die Kante gezogen."""
    if not len(m.F): return m
    V = m.U[:, 1]; roh = V > KENN / 2
    if not roh.any(): return m
    P, N, U, C, G = [list(x) for x in (m.P, m.N, m.U, m.C, m.G)]; F, K, neu = [], [], {}
    st = np.floor(V / KENN)
    if not voll(): roh = roh & np.isin(st - 1, [NR[k] for k in ('eiche', 'nuss', 'stein', 'email')])   # Quest: bei Leder, Stoff und Buchschnitt fällt es nicht auf, die Dreiecke spart man
    def ecke(i, j, k):
        a, b = (i, j) if i < j else (j, i); q = neu.get((a, b, k))
        if q is None:
            t = (k - U[a][1]) / (U[b][1] - U[a][1]); q = neu[(a, b, k)] = len(P); P.append(P[a] * (1 - t) + P[b] * t); n = N[a] * (1 - t) + N[b] * t; N.append(n / max(1e-9, np.linalg.norm(n)))
            u = U[a] * (1 - t) + U[b] * t; u[1] = k; U.append(u); C.append(C[a] * (1 - t) + C[b] * t); G.append(G[a] * (1 - t) + G[b] * t)
        return q
    T = m.F; v3 = V[T]; lo, hi = v3.min(1), v3.max(1); teilen = roh[T].all(1) & (st[T].min(1) == st[T].max(1)) & (np.ceil(lo + spiel) <= np.floor(hi - spiel))
    F += [tuple(t) for t in T[~teilen]]; K += list(m.K[~teilen])
    for t, kk, l, h in zip(T[teilen], m.K[teilen], lo[teilen], hi[teilen]):
        rest = [list(t)]
        for k in np.arange(np.ceil(l + spiel), np.floor(h - spiel) + 1):
            n2 = []
            for poly in rest:
                w = [U[i][1] - k for i in poly]
                if max(w) <= 1e-6 or min(w) >= -1e-6: n2.append(poly); continue
                A, B = [], []
                for x in range(len(poly)):
                    i, j, wi, wj = poly[x], poly[(x + 1) % len(poly)], w[x], w[(x + 1) % len(poly)]
                    if wi <= 1e-6: A.append(i)
                    if wi >= -1e-6: B.append(i)
                    if (wi > 1e-6 and wj < -1e-6) or (wi < -1e-6 and wj > 1e-6): q = ecke(i, j, k); A.append(q); B.append(q)
                n2 += [q for q in (A, B) if len(q) > 2]
            rest = n2
        for poly in rest:
            for x in range(1, len(poly) - 1): F.append((poly[0], poly[x], poly[x + 1])); K.append(kk)
    m.P, m.N, m.U, m.C, m.G = np.array(P), np.array(N), np.array(U), np.array(C), np.array(G); m.F = np.array(F, int); m.K = np.array(K, int)
    V = m.U[:, 1]; roh = V > KENN / 2; nr = np.floor(V / KENN).astype(int) - 1; T = np.array([STREIFEN[k][:2] for k in STREIFEN], float); y0, h = T[np.clip(nr, 0, len(T) - 1)].T
    m.U = np.stack([m.U[:, 0], np.where(roh, (y0 + 3.0 + pingpong(V - KENN * (nr + 1) - KENN / 2) * (h - 6.0)) / TW, V)], -1); return m


def _gitter(nu, nv):
    i = np.arange(nu * nv).reshape(nu, nv); a, b, c, d = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()
    return np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])


def ton(n, streu=0.08): return np.full((n, 3), 1.0 + zuf(-streu, streu))


# ------------------------------------------------------------------ Quader mit runden Kanten
def quader(sx, sy, sz, stoff='eiche', f=0.006, ax=None, c=None, tl=0.07, bs=2, kante=0.3, streu=0.09, g=0.0, skal=1.0, lf=False, u0=None, v0=None):
    """Mittelpunkt im Ursprung. ax = Faserrichtung (0 x, 1 y, 2 z; sonst längste Seite). f = Rundung der Kanten. lf: auch leicht mit Fase."""
    H = np.array([sx, sy, sz], float) / 2; ax = int(np.argmax(H)) if ax is None else ax; f = min(f, H.min() * 0.95)
    if S.spar or not ganz(): bs = 1; tl = max(tl * 2, 0.3)
    if not ganz() and S.spar: tl = 2.5
    if not ganz() and not lf and f < 0.0055 and max(H) < 0.30: f = 0.0   # winzige Kanten sieht im Spiel niemand
    if not voll():
        tl = max(sx, sy, sz) + 1; bs = 1
        if not lf or S.spar: f = 0
    teile = []; u0 = zuf() if u0 is None else u0; v0 = zuf(0, 0.1) if v0 is None else v0; T = 1.0 + zuf(-streu, streu)
    def linien(h):
        if f <= 0: a = np.array([-h, h])
        else:
            n = max(1, int(np.ceil((2 * (h - f)) / tl))); th = np.tan(np.linspace(np.pi / 4, 0, bs + 1))[:-1] * f if f > 0 else []
            a = np.concatenate([-(h - f) - th, np.linspace(-(h - f), h - f, n + 1), (h - f) + th[::-1]])
            return a
        n = max(1, int(np.ceil(2 * h / tl))); return np.linspace(-h, h, n + 1)
    for a in range(3):
        b, d = (a + 1) % 3, (a + 2) % 3; gb, gd = linien(H[b]), linien(H[d]); B, D = np.meshgrid(gb, gd, indexing='ij')
        for s in (1, -1):
            p = np.zeros(B.shape + (3,)); p[..., a] = s * H[a]; p[..., b] = B; p[..., d] = D; p = p.reshape(-1, 3)
            if f > 0:
                q = np.clip(p, -(H - f), H - f); e = p - q; n = e / np.linalg.norm(e, axis=1, keepdims=True); P = q + n * f; hell = 1 + kante * (1 - np.abs(n[:, a])) * 3.4
            else: P = p; n = np.zeros_like(p); n[:, a] = s; hell = np.ones(len(p))
            F = _gitter(len(gb), len(gd)); F = F if s > 0 else F[:, ::-1]
            lang = ax if a != ax else b; quer = d if (a != ax and b == ax) else (b if a != ax else d)
            if a == ax: U = uv(stoff, P[:, lang] * 0.35, P[:, quer] * 1.0 + H[quer] + v0, u0 + 0.37, skal)   # Hirnholz
            else: U = uv(stoff, P[:, lang], P[:, quer] + H[quer] + v0 * (1 if 2 * H[quer] < 0.1 else 0), u0 + 0.13 * a + (0.31 if s < 0 else 0), skal)
            C = np.repeat((hell * T * (0.8 if a == ax else 1.0))[:, None], 3, 1); teile.append(M(P, n, U, C, np.full(len(P), g), F))
    m = sum(teile); return m.f(c) if c else m


def wackel(m, amp=0.002, freq=9.0, seed=None):
    """Handgemacht: Kanten leicht unregelmäßig (stetiges Rauschen aus Sinuswellen)."""
    if not voll(): return m
    r = np.random.default_rng(int(zuf(0, 1e6)) if seed is None else seed); ph = r.uniform(0, TAU, (3, 4)); w = r.normal(0, freq, (3, 4, 3))
    def fn(P): return P + amp * np.stack([sum(np.sin(P @ w[k, j] + ph[k, j]) for j in range(4)) / 2 for k in range(3)], 1)
    return m.biege(fn)


# ------------------------------------------------------------------ Drehkörper
def spline(pts, n=6, ecken=()):
    """Weiche Linie durch Punkte; ecken = Nummern der Punkte, an denen die Linie knickt."""
    P = np.asarray(pts, float); n = max(1, int(round(n * min(1, S.q * 1.1) * (0.67 if S.spar else 1)))) if n > 1 else 1
    if n == 1 or len(P) < 3: return P
    out = []
    for i in range(len(P) - 1):
        p1, p2 = P[i], P[i + 1]; p0 = P[i - 1] if i > 0 and i not in ecken else 2 * p1 - p2; p3 = P[i + 2] if i + 2 < len(P) and i + 1 not in ecken else 2 * p2 - p1
        t = np.linspace(0, 1, n + 1)[:-1, None]; out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return np.vstack(out + [P[-1:]])


def duenn(A, tol):
    """Linienzug ausdünnen (Douglas-Peucker): Punkte weglassen, die weniger als tol von der Verbindung abweichen."""
    if len(A) < 3: return A
    d = A[-1] - A[0]; l = np.linalg.norm(d); e = np.linalg.norm(A - A[0], axis=1) if l < 1e-12 else np.linalg.norm((A - A[0]) - np.outer((A - A[0]) @ d / l ** 2, d), axis=1); i = int(e.argmax())
    return np.vstack([duenn(A[:i + 1], tol)[:-1], duenn(A[i:], tol)]) if e[i] > tol else A[[0, -1]]


def dreh(prof, n=32, stoff='nuss', c=None, g=0.0, hart=38, mod=None, laengs=True, skal=1.0, band=None, streu=0.06, hohl=False):
    """Profil (r, y) um die Hochachse drehen. mod(winkel, y) -> Faktor auf r (Kanneluren, Drehung). laengs: Faser läuft nach oben.
    band: v über den ganzen Streifen (Zierband um den Körper)."""
    A = np.asarray(prof, float); keep = np.r_[True, np.linalg.norm(np.diff(A, axis=0), axis=1) > 1e-7]; A = A[keep]; n = det(n, 5 if S.spar else 6)
    if voll() and not ganz(): A = duenn(A, max(0.0002, min(A[:, 0].max(), np.ptp(A, 0).max()) * 0.006))
    if not voll() and mod is None or (S.spar and not voll()): A = duenn(A, max(0.0008, min(A[:, 0].max(), np.ptp(A, 0).max()) * (0.14 if S.spar else 0.022)))
    r0, r1 = A[:-1, 0], A[1:, 0]; vol = np.sum((r0 * r0 + r0 * r1 + r1 * r1) * np.diff(A[:, 1]))
    if vol < -1e-13 and not hohl: A = A[::-1]   # Profil von oben nach unten angegeben: umdrehen, sonst wäre der Körper umgestülpt
    d = np.diff(A, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); nr = np.stack([d[:, 1], -d[:, 0]], 1)
    if hohl: nr = -nr
    cosg = np.cos(np.radians(hart)); R = []   # (r, y, nr, ny)
    for i in range(len(A)):
        a = nr[i - 1] if i > 0 else nr[0]; b = nr[i] if i < len(nr) else nr[-1]
        if a @ b > cosg: q = a + b; q /= np.linalg.norm(q); R.append((*A[i], *q, 0))
        else: R.append((*A[i], *a, 0)); R.append((*A[i], *b, 1))
    R = np.array(R); m = len(R); th = np.linspace(0, TAU, n + 1); rr = R[:, 0][None] * np.ones((n + 1, 1))
    if mod is not None: rr = rr * mod(th[:, None], R[:, 1][None])
    P = np.stack([np.cos(th)[:, None] * rr, np.broadcast_to(R[:, 1], rr.shape), np.sin(th)[:, None] * rr], -1).reshape(-1, 3)
    N = np.stack([np.cos(th)[:, None] * R[:, 2], np.broadcast_to(R[:, 3], rr.shape), np.sin(th)[:, None] * R[:, 2]], -1).reshape(-1, 3)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(R[:, :2], axis=0).T))]; umf = TAU * max(1e-3, R[:, 0].max()); u0 = zuf()
    if band is not None:
        k = max(1, round(umf / STREIFEN[stoff][2] * band)) if band else 1; U = uv(stoff, (th / TAU)[:, None] * k * STREIFEN[stoff][2] * np.ones((1, m)), np.broadcast_to((s - s[0]) / (s[-1] - s[0]), rr.shape), u0=0, band=True)
    elif laengs: rep = max(1, round(umf / (2 * STREIFEN[stoff][3]) * skal)); U = uv(stoff, np.broadcast_to(s, rr.shape), (th / TAU)[:, None] * rep * 2 * STREIFEN[stoff][3] / skal * np.ones((1, m)), u0, skal)
    else: k = max(1, round(umf / STREIFEN[stoff][2] * skal)); U = uv(stoff, (th / TAU)[:, None] * k * STREIFEN[stoff][2] / skal * np.ones((1, m)), np.broadcast_to(s, rr.shape), u0, skal)
    i = np.arange((n + 1) * m).reshape(n + 1, m); F = []
    for j in range(m - 1):
        if R[j + 1, 4] == 1 and np.allclose(R[j, :2], R[j + 1, :2]): continue
        a, b, cc, e = i[:-1, j], i[1:, j], i[1:, j + 1], i[:-1, j + 1]
        if R[j, 0] > 1e-6: F.append(np.stack([a, cc, b], 1))        # an der Spitze nur je ein Dreieck
        if R[j + 1, 0] > 1e-6: F.append(np.stack([a, e, cc], 1))
    F = np.concatenate(F); F = F if not hohl else F[:, ::-1]; P2 = P
    fn = np.cross(P2[F[:, 1]] - P2[F[:, 0]], P2[F[:, 2]] - P2[F[:, 0]]); F = F[np.linalg.norm(fn, axis=1) > 1e-13]
    out = M(P, N, U.reshape(-1, 2), ton(len(P), streu), np.full(len(P), g), F)
    if np.sum(np.einsum('ij,ij->i', np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), N[F].sum(1))) < 0: out.F = F[:, ::-1]
    if mod is not None: out.N = normalen(out.P, out.F, out.N)
    return out.f(c) if c else out


# ------------------------------------------------------------------ Rohr entlang eines Pfades
def bogen(pts, n=12): return spline(pts, n)


def _spiegel(z, n):
    """Wie oft das gespiegelte Muster um n Ecken läuft: nur Zahlen, bei denen jede Spiegelkante auf einer Ecke liegt – sonst wäre die Fläche darüber verzogen."""
    z = min(z, max(1, n // 2)); L = [r for r in range(1, n // 2 + 1) if n % (2 * r) == 0]
    return min(L, key=lambda r: abs(np.log(r / max(z, 1e-6)))) if L else round(z)


def rohr(pfad, r=0.01, n=10, stoff='metall', c=None, g=0.0, quer=None, dreh_=0.0, zu=True, geschlossen=False, up=None, skal=1.0, band=False, streu=0.05, runde=True):
    """Querschnitt (Kreis oder Punkte quer [(x, y)...]) entlang pfad ziehen. r: Zahl oder Funktion t->Radius. dreh_: Verdrehung in Umdrehungen."""
    A = np.asarray(pfad, float)
    if geschlossen and not np.allclose(A[0], A[-1]): A = np.vstack([A, A[:1]])   # Ring schließen
    if len(A) == 2:   # gerade Stäbe unterteilen, sonst zieht der Schatten der verdeckten Enden durch
        A = A[0] + (A[1] - A[0]) * np.array([0, 0.07, 0.93, 1.0] if voll() else [0, 1.0] if S.spar else [0, 0.5, 1.0])[:, None]
    m = len(A); nq = det(n, 4) if quer is None else len(quer)
    t = np.gradient(A, axis=0)
    if geschlossen: t = np.roll(A, -1, 0) - np.roll(A, 1, 0); t[0] = A[1] - A[-2] if np.allclose(A[0], A[-1]) else t[0]; t[-1] = t[0]
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-12); U0 = np.asarray(up, float) if up is not None else np.array([0, 1, 0]) if abs(t[0][1]) < 0.9 else np.array([1, 0, 0])
    X = np.zeros_like(A); Y = np.zeros_like(A); x = np.cross(U0, t[0]); x /= np.linalg.norm(x)
    for i in range(m):
        if up is not None: x = np.cross(U0, t[i])
        else: x = x - t[i] * (x @ t[i])
        x = x / max(1e-9, np.linalg.norm(x)); X[i] = x; Y[i] = np.cross(t[i], x)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; tt = s / s[-1]; rad = np.array([r(k) for k in tt]) if callable(r) else np.full(m, r)
    if quer is None: a = np.linspace(0, TAU, nq + 1); Q = np.stack([np.cos(a), np.sin(a)], 1); NQ = Q
    else:
        Q = np.asarray(quer, float); Q = np.vstack([Q, Q[:1]]); d = np.diff(Q, axis=0); nn = np.stack([d[:, 1], -d[:, 0]], 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True)
        if not runde: Q = np.repeat(Q, 2, 0)[1:-1]; NQ = np.repeat(nn, 2, 0)   # scharfe Kanten
        else: e = np.vstack([nn[-1:], nn]); NQ = e[:-1] + e[1:]; NQ = np.vstack([NQ, NQ[:1]]) if len(NQ) < len(Q) else NQ; NQ /= np.linalg.norm(NQ, axis=1, keepdims=True)
    k = len(Q); w = dreh_ * TAU * tt; cw, sw = np.cos(w)[:, None], np.sin(w)[:, None]
    qx = Q[:, 0][None] * cw - Q[:, 1][None] * sw; qy = Q[:, 0][None] * sw + Q[:, 1][None] * cw; nx = NQ[:, 0][None] * cw - NQ[:, 1][None] * sw; ny = NQ[:, 0][None] * sw + NQ[:, 1][None] * cw
    P = A[:, None] + (X[:, None] * qx[..., None] + Y[:, None] * qy[..., None]) * rad[:, None, None]; N = X[:, None] * nx[..., None] + Y[:, None] * ny[..., None]
    um = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; um = um / um[-1]
    if band: U = uv(stoff, s[:, None] * np.ones((1, k)), pingpong(um * 2)[None] * np.ones((m, 1)), band=True, skal=skal)
    else: umf = um * 2 * np.pi * rad.mean() * 1.0; rep = STREIFEN[stoff][3] * 2 / skal; umf = um * max(rep * _spiegel(umf[-1] / rep, len(Q) - 1), min(rep, umf[-1] * 2)); U = uv(stoff, s[:, None] * np.ones((1, k)), umf[None] * np.ones((m, 1)), None, skal)
    F = _gitter(m, k)[:, ::-1]; out = M(P.reshape(-1, 3), N.reshape(-1, 3), U.reshape(-1, 2), ton(m * k, streu), np.full(m * k, g), F)
    fn = np.cross(out.P[F[:, 1]] - out.P[F[:, 0]], out.P[F[:, 2]] - out.P[F[:, 0]])
    if (fn * out.N[F[:, 0]]).sum() < 0: out.F = F[:, ::-1]
    ok = np.linalg.norm(fn, axis=1) > 1e-14; out.F = out.F[ok]; out.K = out.K[ok]
    if zu and not geschlossen:
        for i, sgn in ((0, -1), (m - 1, 1)):
            if rad[i] < 1e-5: continue
            q = P[i]; ce = A[i]; PP = np.vstack([ce, q]); NN = np.repeat(sgn * t[i][None], k + 1, 0); f = np.stack([np.zeros(k - 1, int), np.arange(1, k), np.arange(2, k + 1)], 1)
            if np.cross(PP[f[0, 1]] - ce, PP[f[0, 2]] - ce) @ (sgn * t[i]) < 0: f = f[:, ::-1]
            out = out + M(PP, NN, uv(stoff, (PP - ce) @ X[i], (PP - ce) @ Y[i] + rad[i], None, skal), out.C[:1].repeat(k + 1, 0) * 0.9, np.full(k + 1, g), f)
    return out.f(c) if c else out


# ------------------------------------------------------------------ flache Formen mit runder Kante
def _innen(P, f):
    a = np.roll(P, 1, 0); b = np.roll(P, -1, 0); d1 = P - a; d2 = b - P; d1 /= np.maximum(np.linalg.norm(d1, axis=1, keepdims=True), 1e-9); d2 /= np.maximum(np.linalg.norm(d2, axis=1, keepdims=True), 1e-9)
    n1 = np.stack([-d1[:, 1], d1[:, 0]], 1); n2 = np.stack([-d2[:, 1], d2[:, 0]], 1); n = n1 + n2; l = np.maximum((n1 * n).sum(1), 0.35); return P + n / l[:, None] * f, n1, n2


def platte(form, d=0.02, f=0.003, stoff='metall', c=None, g=0.0, skal=1.0, kante=0.25, hart=40, unten=True, woelb=0.0, streu=0.06, u0=None):
    """Umriss (gegen den Uhrzeigersinn, xy) mit Dicke d nach +z ausziehen; Vorderkante gerundet. woelb: Mitte hebt sich (z. B. Sterne)."""
    Q = np.asarray(form, float); a = 0.5 * np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1])
    if a < 0: Q = Q[::-1]
    n = len(Q); I, _, _ = _innen(Q, f) if f > 0 else (Q, 0, 0); hoehe = max(1e-6, np.ptp(Q[:, 1])); sk = min(skal, STREIFEN[stoff][3] / hoehe * 0.98) if stoff not in ('samt', 'stein') else skal
    u0 = zuf() if u0 is None else u0; mn = Q.min(0); teile = []
    def U(P): return uv(stoff, P[:, 0], P[:, 1] - mn[1], u0, sk)
    tri = earcut.triangulate_float64(I, np.array([n], np.uint32)).reshape(-1, 3).astype(int)
    tri = tri[np.abs(kreuz2(I[tri[:, 1]] - I[tri[:, 0]], I[tri[:, 2]] - I[tri[:, 0]])) > 1e-13]
    if kreuz2(I[tri[0, 1]] - I[tri[0, 0]], I[tri[0, 2]] - I[tri[0, 0]]) < 0: tri = tri[:, ::-1]
    if woelb:   # Fächer zur Mitte: gewölbter Stern
        ce = I.mean(0); PP = np.vstack([np.c_[I, np.full(n, d)], [*ce, d + woelb]]); F = np.array([[i, (i + 1) % n, n] for i in range(n)]); PF = PP[F].reshape(-1, 3); FF = np.arange(3 * n).reshape(-1, 3); fn = np.cross(PF[1::3] - PF[0::3], PF[2::3] - PF[0::3]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12); teile.append(M(PF, np.repeat(fn, 3, 0), U(PF), None, None, FF))
    else: teile.append(M(np.c_[I, np.full(n, d)], np.tile([0, 0, 1.0], (n, 1)), U(I), None, None, tri))
    if unten: teile.append(M(np.c_[Q, np.zeros(n)], np.tile([0, 0, -1.0], (n, 1)), U(Q), None, None, earcutq(Q)[:, ::-1]))
    # Seite und Rundung: je Kante eigene Ecken, an flachen Knicken geglättet
    _, n1, n2 = _innen(Q, 0); glatt = (n1 * n2).sum(1) > np.cos(np.radians(hart)); nm = n1 + n2; nm /= np.maximum(np.linalg.norm(nm, axis=1, keepdims=True), 1e-9)
    A_ = -np.where(glatt[:, None], nm, n2); B_ = -np.roll(np.where(glatt[:, None], nm, n1), -1, 0); Q2 = np.roll(Q, -1, 0); I2 = np.roll(I, -1, 0); z1 = d - f
    L = np.linalg.norm(Q2 - Q, axis=1); s0 = np.r_[0, np.cumsum(L)[:-1]]; bs = ((1 if S.spar else 3) if voll() else 1) if f > 0 else 0
    ringe = [(0.0, 0.0, 0.0)] + [(np.sin(w) if False else 1 - np.cos(w), np.sin(w), w) for w in np.linspace(0, np.pi / 2, bs + 1)] if f > 0 else [(0, 0, 0), (0, 1, 0)]
    PP, NN, UU, HH = [], [], [], []
    for j, (ein, auf, w) in enumerate(ringe):
        z = 0.0 if j == 0 else (z1 + f * auf if f > 0 else d)
        for X, X2, NA in ((Q, I, A_), (Q2, I2, B_)):
            p = X + (X2 - X) * ein; PP.append(np.c_[p, np.full(n, z)]); NN.append(np.c_[NA * np.cos(w), np.full(n, np.sin(w))]); HH.append(np.full(n, 1 + kante * np.sin(2 * w) * 1.3))
        UU.append(uv(stoff, s0, np.full(n, z), u0 + 0.2, sk)); UU.append(uv(stoff, s0 + L, np.full(n, z), u0 + 0.2, sk))
    F = []; i = np.arange(n)
    for j in range(len(ringe) - 1): a, b, cc, e = 2 * j * n + i, (2 * j + 1) * n + i, (2 * j + 3) * n + i, (2 * j + 2) * n + i; F += [np.stack([a, b, cc], 1), np.stack([a, cc, e], 1)]
    H = np.concatenate(HH); teile.append(M(np.vstack(PP), np.vstack(NN), np.vstack(UU), np.repeat(H[:, None], 3, 1), None, np.vstack(F)))
    m = sum(teile); m.C = m.C * (1 + zuf(-streu, streu)); m.G = np.full(len(m.P), g); return m.f(c) if c else m


def earcutq(Q):
    t = earcut.triangulate_float64(np.ascontiguousarray(Q, float), np.array([len(Q)], np.uint32)).reshape(-1, 3).astype(int); t = t[np.abs(kreuz2(Q[t[:, 1]] - Q[t[:, 0]], Q[t[:, 2]] - Q[t[:, 0]])) > 1e-13]
    return t[:, ::-1] if kreuz2(Q[t[0, 1]] - Q[t[0, 0]], Q[t[0, 2]] - Q[t[0, 0]]) < 0 else t


def stern2d(n=8, r0=0.4, r1=1.0, r2=None, dreh_=90):
    a = np.radians(dreh_) + np.arange(2 * n) * np.pi / n; r = np.where(np.arange(2 * n) % 2 == 0, r1, r0)
    if r2 is not None: r = np.where(np.arange(2 * n) % 4 == 2, r2, r)
    return np.stack([np.cos(a) * r, np.sin(a) * r], 1)
def raute2d(a, b): return np.array([[a, 0], [0, b], [-a, 0], [0, -b]], float)
def kreis2d(r, n=24, ry=None): a = np.linspace(0, TAU, det(n, 8) + 1)[:-1]; return np.stack([np.cos(a) * r, np.sin(a) * (ry or r)], 1)
def mond2d(r=1.0, dicke=0.45, n=16):
    n = det(n, 6); a = np.linspace(-2.2, 2.2, n + 1); aus = np.stack([-np.cos(a) * r, np.sin(a) * r], 1); e = aus[-1], aus[0]
    b = np.linspace(2.2, -2.2, n + 1)[1:-1]; inn = np.stack([-np.cos(b) * r * (1 - dicke) - r * dicke * 0.42 * -1, np.sin(b) * r * 0.86], 1); return np.vstack([aus, inn]) * [1, 1]
def recht2d(w, h, r=0.0, n=4):
    if r <= 0: return np.array([[-w, -h], [w, -h], [w, h], [-w, h]], float) / 2
    n = det(n, 2); out = []
    for cx, cy, a0 in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)): a = np.radians(a0 + np.linspace(0, 90, n + 1)); out.append(np.stack([cx * (w / 2 - r) + r * np.cos(a), cy * (h / 2 - r) + r * np.sin(a)], 1))
    return np.vstack(out)


def ring(aussen, innen, d=0.02, f=0.003, **k):
    """Flacher Rahmen zwischen zwei Umrissen mit gleicher Punktzahl."""
    n = len(aussen); out = M(); Q = np.vstack([aussen, aussen[:1]]); I = np.vstack([innen, innen[:1]]); pf = (Q + I) / 2
    return sum(platte(np.array([Q[i], Q[i + 1], I[i + 1], I[i]]), d, 0, **k) for i in range(n))


# ------------------------------------------------------------------ Flächen aus Formeln (Stoff, Blätter, Seiten, Schnitzerei)
def flaeche(fn, nu, nv, stoff='samt', c=None, g=0.0, dick=0.0, LU=None, LV=None, skal=1.0, band=False, col=None, minu=2, minv=2, u0=None, beid=True, streu=0.05, uvfn=None):
    """fn(u, v) mit u, v in 0..1 -> (.., 3). dick > 0: geschlossene Schale, sonst (beid) Vorder- und Rückseite."""
    nu, nv = det(nu, minu), det(nv, minv); u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing='ij'); P = np.asarray(fn(u, v), float)
    du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1); N = np.cross(du, dv); l = np.linalg.norm(N, axis=-1, keepdims=True); N = np.where(l > 1e-12, N / np.maximum(l, 1e-12), [0, 1, 0])
    LU = np.linalg.norm(np.diff(P, axis=0), axis=-1).sum(0).max() if LU is None else LU; LV = np.linalg.norm(np.diff(P, axis=1), axis=-1).sum(1).max() if LV is None else LV; u0 = zuf() if u0 is None else u0
    U = uvfn(u, v) if uvfn else uv(stoff, u * LU, v if band else v * LV, u0, skal, band); C = ton((nu + 1) * (nv + 1), streu)
    if col is not None: C = C * np.asarray(col(u, v)).reshape(-1, 3)
    F = _gitter(nu + 1, nv + 1); G = np.full(len(C), g); fl = lambda X: X.reshape(-1, X.shape[-1])
    if dick > 0:
        h = dick / 2; a = M(fl(P + N * h), fl(N), fl(U), C, G, F); b = M(fl(P - N * h), fl(-N), fl(U), C, G, F[:, ::-1]); i = np.arange((nu + 1) * (nv + 1)).reshape(nu + 1, nv + 1)
        rand = np.concatenate([i[:, 0], i[-1, 1:], i[::-1, -1][1:], i[0, ::-1][1:]]); T = fl(P)[rand]; tg = np.gradient(T, axis=0); nn = np.cross(tg, fl(N)[rand]); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-12)
        k = len(rand); PR = np.vstack([a.P[rand], b.P[rand]]); j = np.arange(k - 1); FR = np.concatenate([np.stack([j, j + k, j + 1], 1), np.stack([j + 1, j + k, j + 1 + k], 1)]); e = M(PR, np.vstack([nn, nn]), np.vstack([fl(U)[rand]] * 2), np.vstack([C[rand]] * 2), np.full(2 * k, g), FR)
        fnn = np.cross(PR[FR[:, 1]] - PR[FR[:, 0]], PR[FR[:, 2]] - PR[FR[:, 0]]); flip = (fnn * e.N[FR[:, 0]]).sum(1).sum() < 0
        if flip: e.F = FR[:, ::-1]
        m = a + b + e
    else:
        m = M(fl(P), fl(N), fl(U), C, G, F)
        if beid: m = m + M(fl(P), fl(-N), fl(U), C, G, F[:, ::-1])
    return m.f(c) if c else m


def relief(w, h, hoch, nx=60, ny=60, stoff='eiche', c=None, senkrecht=False, skal=1.0, g=0.0, streu=0.05):
    """Tafel w x h in der xy-Ebene (Mitte im Ursprung) mit Höhenfeld hoch(x, y) nach +z: Schnitzerei."""
    def fn(u, v): x = (u - 0.5) * w; y = (v - 0.5) * h; return np.stack([x, y, hoch(x, y)], -1)
    def uvf(u, v): a, b = (v * h, u * w) if senkrecht else (u * w, v * h); return uv(stoff, a, b, u0, skal)
    u0 = zuf(); return flaeche(fn, nx, ny, stoff, c, g, uvfn=uvf, beid=False, minu=1, minv=1, streu=streu)


def kugel(r=0.05, n=20, stoff='metall', c=None, g=0.0, sy=1.0, **k):
    m = max(3, det(n, 6) // 2); a = np.linspace(-np.pi / 2, np.pi / 2, m + 1); return dreh(np.stack([np.maximum(np.cos(a) * r, 0), np.sin(a) * r * sy], 1), n, stoff, c, g, hart=180, **k)


def kristall(r=0.03, h=0.1, n=6, mat='aqua', c='#8ff6ff', oben=0.35, schlank=0.55, unten=None):
    """Geschliffener Kristall mit harten Flächen, Mitte im Ursprung."""
    a = np.arange(n) * TAU / n; o, u = h * oben, -(h * oben if unten is None else unten)
    R = [(0, h / 2, 0)], [(np.cos(x) * r, o * 0.55, np.sin(x) * r) for x in a], [(np.cos(x + TAU / n / 2) * r * 0.92, u * 0.55, np.sin(x + TAU / n / 2) * r * 0.92) for x in a], [(0, -h / 2, 0)]
    T = []
    for i in range(n): j = (i + 1) % n; T += [(R[0][0], R[1][j], R[1][i]), (R[1][i], R[1][j], R[2][i]), (R[1][j], R[2][j], R[2][i]), (R[2][i], R[2][j], R[3][0])]
    P = np.array(T, float).reshape(-1, 3); F = np.arange(len(P)).reshape(-1, 3); fn = np.cross(P[1::3] - P[0::3], P[2::3] - P[0::3]); fn /= np.linalg.norm(fn, axis=1, keepdims=True)
    if (fn * P[0::3]).sum() < 0: F = F[:, ::-1]; fn = -fn
    hell = 0.62 + 0.38 * np.repeat(np.clip(fn @ np.array([0.35, 0.75, 0.55]) * 0.5 + 0.5 + zuf(-0.12, 0.12, len(fn)), 0, 1), 3); return M(P, np.repeat(fn, 3, 0), uv('metall', P[:, 0], P[:, 1] + h), np.repeat(hell[:, None], 3, 1), None, F).stoff(mat).f(c)


def kissen(w, h, d, stoff='samt', c=None, n=26, falten=0.004, p=5.0, naht=None, seed=1, skal=1.0):
    """Weiches Kissen (Breite x, Tiefe y, Dicke z), Mitte im Ursprung; naht = Farbe der Kordel."""
    r = np.random.default_rng(seed); ph = r.uniform(0, TAU, 6)
    def hh(x, y): e = np.clip((1 - np.abs(x) ** p) * (1 - np.abs(y) ** p), 0, 1) ** 0.42; return e * (1 + 0.10 * np.cos(x * 1.4 + ph[0]) * np.cos(y * 1.2 + ph[1]))
    def ein(x, y): return 1 - 0.07 * (1 - np.abs(y) ** 2) * (np.abs(x) > 0) * np.abs(x) ** 3, 1 - 0.07 * (1 - np.abs(x) ** 2) * np.abs(y) ** 3
    def seite(s):
        def fn(u, v):
            x, y = np.sin((u - 0.5) * np.pi) * 0.35 + (u * 2 - 1) * 0.65, np.sin((v - 0.5) * np.pi) * 0.35 + (v * 2 - 1) * 0.65; kx, ky = ein(x, y); z = hh(x, y) * d / 2
            z = z - falten * np.abs(np.sin(6 * x + 4 * y + ph[2]) * np.sin(3 * y - 5 * x + ph[3])) * (np.abs(x) ** 2 + np.abs(y) ** 2) * 1.4 * (z > 1e-6)
            return np.stack([x * kx * w / 2, y * ky * h / 2, z * s], -1)
        m = flaeche(fn, n, n, stoff, None, beid=False, LU=w, LV=h, skal=skal, minu=5, minv=5); return m if s > 0 else M(m.P, m.N * [1, 1, 1], m.U, m.C, m.G, m.F)
    a, b = seite(1), seite(-1); b.F = b.F[:, ::-1]; b.N = -b.N; m = a + b
    if c: m = m.f(c)
    if naht and voll():
        t = np.linspace(-1, 1, 14); u = np.concatenate([np.stack([t, -np.ones(14)], 1), np.stack([np.ones(14), t], 1)[1:], np.stack([-t, np.ones(14)], 1)[1:], np.stack([-np.ones(14), -t], 1)[1:]]); kx, ky = ein(u[:, 0], u[:, 1])
        m = m + rohr(np.c_[u[:, 0] * kx * w / 2, u[:, 1] * ky * h / 2, np.zeros(len(u))], min(0.006, d * 0.08), 6, 'seil', naht, geschlossen=True)
    return m


def polster(w, h, d, knoepfe=(), stoff='samt', c=None, n=40, m_=30, tief=0.55, breite=0.04, rauten=True, knopf='#d8a83c', skal=1.0, rund=0.35, basis=0.0):
    """Gepolsterte Fläche in xy, wölbt sich um d nach +z; knoepfe = Abheftpunkte (x, y). basis: Dicke des Sockels."""
    K = np.asarray(knoepfe, float).reshape(-1, 2); paare = []
    if rauten and len(K) > 1:
        for i in range(len(K)):
            e = np.linalg.norm(K - K[i], axis=1); lim = np.partition(e, min(4, len(e) - 1))[min(4, len(e) - 1)] * 1.15
            paare += [(i, j) for j in range(i + 1, len(K)) if e[j] <= lim]
    def z(x, y):
        rx, ry = np.clip(1 - np.abs(x) / (w / 2), 0, 1), np.clip(1 - np.abs(y) / (h / 2), 0, 1); rk = rund * min(w, h) ; ex, ey = np.clip(rx * w / 2 / rk, 0, 1), np.clip(ry * h / 2 / rk, 0, 1)
        e = np.sqrt(1 - (1 - ex) ** 2) * np.sqrt(1 - (1 - ey) ** 2); s = np.zeros_like(x)
        for k in K: s = np.maximum(s, np.exp(-((x - k[0]) ** 2 + (y - k[1]) ** 2) / breite ** 2))
        if voll():
            for i, j in paare: a, b = K[i], K[j]; v = b - a; t = np.clip(((x - a[0]) * v[0] + (y - a[1]) * v[1]) / (v @ v), 0, 1); q = np.hypot(x - a[0] - t * v[0], y - a[1] - t * v[1]); s = np.maximum(s, 0.42 * np.exp(-(q / (breite * 0.42)) ** 2))
        return basis + d * e * (1 - tief * s)
    def fn(u, v): x, y = (u - 0.5) * w, (v - 0.5) * h; return np.stack([x, y, z(x, y)], -1)
    m = flaeche(fn, n, m_, stoff, None, beid=False, LU=w, LV=h, skal=skal, minu=6, minv=5)
    if basis > 0: m = m + quader(w, h, basis, stoff, min(basis * 0.4, 0.01), 0, kante=0.1).t(0, 0, basis / 2)
    if c: m = m.f(c)
    if knopf:
        for k in K: zz = float(z(np.array([k[0]]), np.array([k[1]]))[0]); m = m + dreh([(0, 0.006), (0.006, 0.0055), (0.010, 0.002), (0.0105, -0.002)], 12, 'metall', knopf, 0.9, hart=180).r(90, 0, 0).t(k[0], k[1], zz + 0.001)
    return m


def spirale(r0, r1, a0, a1, n=24, cx=0, cy=0):
    t = np.linspace(0, 1, det(n, 6) + 1); a = np.radians(a0 + (a1 - a0) * t); r = r0 + (r1 - r0) * t; return np.stack([cx + np.cos(a) * r, cy + np.sin(a) * r, np.zeros_like(t)], 1)


def sdfteil(f, lo, hi, vox, stoff='stein', c=None, tris=None, skal=1.0, g=0.0, leicht=0.12):
    """Organische Form aus einem Abstandsfeld; tris = Zahl der Dreiecke (volle Fassung)."""
    import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'azgoroth', 'Quelle'))
    import sdf, fast_simplification as fs
    V, F = sdf.polygonize(f, lo, hi, vox, workers=1); ziel = int((tris or len(F)) * (1 if voll() else leicht))
    if len(F) > ziel: V, F = fs.simplify(V.astype(np.float32), F.astype(np.int32), target_reduction=1 - ziel / len(F), agg=4); V = V.astype(float); F = F.astype(int)
    if np.einsum('ij,ij->i', V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])).sum() < 0: F = F[:, ::-1]
    N = normalen(V, F); return wuerfeluv(V, N, F, stoff, skal, g, c)


def wuerfeluv(V, N, F, stoff, skal=1.0, g=0.0, c=None):
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ax = np.argmax(np.abs(fn), 1); teile = []; u0 = zuf()
    for a in range(3):
        s = F[ax == a]
        if not len(s): continue
        i, inv = np.unique(s, return_inverse=True); P = V[i]; u, v = {0: (P[:, 2], P[:, 1]), 1: (P[:, 0], P[:, 2]), 2: (P[:, 0], P[:, 1])}[a]; teile.append(M(P, N[i], uv(stoff, u, v + 5, u0 + a * 0.3, skal), None, np.full(len(i), g), inv.reshape(-1, 3)))
    m = sum(teile); return m.f(c) if c else m


def reihe(n, a, b): return [a + (b - a) * (i / (n - 1) if n > 1 else 0.5) for i in range(n)]
def kreisweise(m, n, phase=0.0): return sum(m.r(0, -(i / n * 360 + phase), 0) for i in range(n))

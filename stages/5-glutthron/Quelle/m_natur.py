"""Natur und Funde des Höllenschlunds: Drachenei, Kristalldruse, Lavalilie, Gerippe, Schädel, Urne, Geysir, Schlote, verkohlte Bäume, Glutpilze und Aschefarn."""
from formen import *
from drachen import drachenkopf, klaue, zahn
import sdf, ding

G = 'Glutgarten'; GB = 'Gebein und Funde'


# ---------------------------------------------------------------- Helfer
def haut(X, stoff, b, c='#ffffff', mat='atlas', col=None, W=None, innen=False, g=0.0, hoch=False, glutrand=None):
    """Gitter aus Punkten (m, k, 3) -> glatte Haut mit ebener Abwicklung. Außen ist weg von der Mitte jeder Reihe (hoch: nach oben). col(P, N, W) -> Faktor."""
    X = np.asarray(X, float); m, k = X.shape[:2]; q = X.reshape(-1, 3); F = gitter(m, k); fn = np.cross(q[F[:, 1]] - q[F[:, 0]], q[F[:, 2]] - q[F[:, 0]]); mi = np.repeat(X.mean(1), k, 0); s = fn[:, 1].sum() if hoch else np.einsum('ij,ij->', fn, (q - mi)[F].mean(1))
    if (s < 0) != innen: F = F[:, ::-1]
    F = F[np.linalg.norm(fn, axis=1) > 1e-12]; N = normalen(q, F); W = np.zeros((len(q), 1)) if W is None else np.asarray(W, float).reshape(len(q), -1); o, w = feldnetz(q, N, F, stoff, sk(stoff, b * je(voll=1, pc=1.5, q=2.6, pcm=3, qm=4, pcf=6, qf=6)), W); C = np.broadcast_to(lin(c) if isinstance(c, str) else c, o.P.shape)
    if col: C = C * np.asarray(col(o.P, o.N, w)).reshape(len(o.P), -1)
    if glutrand: k_ = np.clip(glutrand(o.P), 0, 1)[:, None]; C = C * (1 - k_) + lin('#ff4204') * 1.4 * k_
    o.C = np.clip(C, 0, 1).copy(); o.G = np.full(len(o.P), g); return o.stoff(mat)


def rund(prof, nt, nr, stoff, b, c='#ffffff', form=None, rau=0.0, rf=4.0, seed=1, glatt=4, bieg=None, **k):
    """Drehkörper mit Eigenleben: Profil [(r, y), …] von unten nach oben (auch über einen Rand nach innen); form(Winkel, Lauf 0..1) -> Faktor auf r."""
    A = spline(np.asarray(prof, float), glatt) if glatt > 1 else np.asarray(prof, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; t = np.linspace(0, 1, nr + 1); r, y = (np.interp(t * s[-1], s, A[:, i]) for i in (0, 1)); th = np.linspace(0, TAU, nt + 1); R = r[:, None] * (form(th[None], t[:, None]) if form else np.ones((1, nt + 1))); X = np.stack([np.cos(th)[None] * R, np.broadcast_to(y[:, None], R.shape), np.sin(th)[None] * R], -1)
    if rau: q = X.reshape(-1, 3); n = rauschen(q, rf, seed, 3).reshape(R.shape); X = X + np.stack([np.cos(th)[None] * n, 0.6 * n, np.sin(th)[None] * n], -1) * rau * np.minimum(1, R / 0.08)[..., None]
    X[:, -1] = X[:, 0]
    if bieg: X = X + np.asarray(bieg(y))[:, None]
    return haut(X, stoff, b, c, **k)


def _index_normalen(P, F):
    fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = np.zeros_like(P)
    for i in range(3): np.add.at(N, F[:, i], fn)
    return norm(N)


def saat(V, F, P, L, O, la, br, ho, C, stoff, mat='atlas', seed=1):
    """Eine Vorlage (Länge 0..1 in x, Breite -1..1 in y, Höhe in z) n-mal setzen: L Längsrichtung, O Außenrichtung. C: (k,3) oder (n,k,3)."""
    n, k = len(P), len(V); g = g_(seed); q = lambda v: np.broadcast_to(np.asarray(v, float), n)[:, None]; la, br, ho = q(la), q(br), q(ho); L = norm(L); Y = norm(np.cross(O, L)); Z = np.cross(L, Y)
    PP = (P[:, None] + L[:, None] * (V[None, :, 0] * la)[..., None] + Y[:, None] * (V[None, :, 1] * br / 2)[..., None] + Z[:, None] * (V[None, :, 2] * ho)[..., None]).reshape(-1, 3); FF = (F[None] + np.arange(n)[:, None, None] * k).reshape(-1, 3)
    b = np.maximum(br, 0.02); U = uv(stoff, V[None, :, 0] * la, (V[None, :, 1] * 0.5 + 0.5) * b, g.uniform(0, 1, (n, 1)), bau.STREIFEN[stoff][3] / b); C = np.broadcast_to(C, (n, k, 3)).reshape(-1, 3); return netz(PP, _index_normalen(PP, FF), U.reshape(-1, 2), FF, np.clip(C, 0, 1), mat)


def schild_v(nu, nv, kiel=0.35):
    """Schuppe: Schildform mit gewölbtem Rand und Kiel."""
    u = np.linspace(0, 1, nu + 1); v = np.linspace(-1, 1, nv + 1); v = np.sign(v) * np.abs(v) ** 0.75; w = np.where(u < 0.45, 0.62 + 0.38 * np.sin(np.pi / 2 * u / 0.45), np.cos(np.pi / 2 * np.clip((u - 0.45) / 0.55, 0, 1) ** 1.5) ** 0.8); w[-1] = 0.0; X, Y = np.meshgrid(u, v, indexing='ij'); Z = (1 - np.abs(Y) ** 2.6) * (0.55 + 0.45 * np.sin(np.pi * np.clip(X * 1.05, 0, 1))) * np.where(X > 0.98, 0.15, 1) + kiel * np.exp(-(Y / 0.22) ** 2) * (1 - X ** 3)
    return np.stack([X, Y * w[:, None], Z], -1).reshape(-1, 3), richt_v(np.stack([X, Y * w[:, None], Z], -1).reshape(-1, 3), gitter(nu + 1, nv + 1)), X.ravel(), Y.ravel()
def richt_v(P, F):
    fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); F = F[np.linalg.norm(fn, axis=1) > 1e-9]; fn = fn[np.linalg.norm(fn, axis=1) > 1e-9]; return F[:, ::-1] if fn[:, 2].sum() < 0 else F


BLATT = lambda t: np.sin(np.pi * np.clip(t, 0, 1) ** 0.66) ** 0.85; LANZE = lambda t: np.clip(t * 6 + 0.25, 0, 1) * np.clip(1 - t, 0, 1) ** 0.75; ZUNGE = lambda t: np.sin(np.pi * np.clip(t * 0.93 + 0.07, 0, 1) ** 1.05) ** 0.7


def wedel(wi, pfad, br, farben, nu, nv, form=BLATT, napf=0.25, stoff='blatt', mat='atlas', gr=1.0, seed=1, welle=0.0, zacken=0.0, dick=0.004, hoch=0.0, p=(0, 0, 0), rand=None, beid=True, g=0.0, rippe=0.0, unter=0.85):
    """Blüten- oder Rosettenblätter: Mittellinie pfad [(außen, hoch), …], je Winkel in wi (rad) ein Blatt; napf wölbt quer, welle kräuselt den Rand, rand = Farbe am Saum."""
    wi = np.atleast_1d(wi); n = len(wi); rg = g_(seed); gr = np.broadcast_to(gr, n)[:, None, None] * rg.uniform(0.93, 1.06, (n, 1, 1)); A = spline(np.asarray(pfad, float), 8); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; t = np.linspace(0, 1, nu + 1); A = np.stack([np.interp(t * s[-1], s, A[:, i]) for i in (0, 1)], 1); T = norm(np.gradient(A, axis=0)); Q = np.stack([-T[:, 1], T[:, 0]], 1); v = np.linspace(-1, 1, nv + 1); w = form(t) * br / 2; w[-1] = 0; ph = rg.uniform(0, TAU, (n, 1, 1))
    W = w[:, None] * (1 + zacken * np.sin(t[:, None] * 34) * np.abs(v[None]) ** 3); H = napf * w[:, None] * v[None] ** 2 + hoch + rippe * np.exp(-(v[None] / 0.16) ** 2) * (1 - t[:, None]); H = H[None] + welle * np.sin(t[None, :, None] * 17 + ph + 1.6 * np.sign(v)[None, None]) * np.abs(v[None, None]) ** 2 * t[None, :, None]; ro = (A[:, 0, None][None] + Q[:, 0, None][None] * H) * gr; y = (A[:, 1, None][None] + Q[:, 1, None][None] * H) * gr; q = (W * v[None])[None] * gr; c, z = np.cos(wi)[:, None, None], np.sin(wi)[:, None, None]
    P = np.stack([c * ro - z * q, y, z * ro + c * q], -1); k = (nu + 1) * (nv + 1); PP = P.reshape(-1, 3) + np.asarray(p, float); F = (gitter(nu + 1, nv + 1)[None] + np.arange(n)[:, None, None] * k).reshape(-1, 3); F = F[np.linalg.norm(np.cross(PP[F[:, 1]] - PP[F[:, 0]], PP[F[:, 2]] - PP[F[:, 0]]), axis=1) > 1e-11]; N = _index_normalen(PP, F); O = np.stack([c * Q[:, 0][None, :, None], np.broadcast_to(Q[:, 1][None, :, None], c.shape[:1] + (nu + 1, 1)), z * Q[:, 0][None, :, None]], -1); O = np.broadcast_to(O, P.shape).reshape(-1, 3)
    if (N * O).sum() < 0: F = F[:, ::-1]; N = -N
    TT, VV = np.broadcast_to(t[None, :, None], P.shape[:3]), np.broadcast_to(v[None, None], P.shape[:3]); C = rampe(farben, TT + rg.uniform(-0.05, 0.05, (n, 1, 1))) * (0.90 + 0.18 * np.abs(VV))[..., None]
    if rand: e = (np.clip((np.maximum(np.abs(VV), TT ** 3 * 1.05) - 0.72) / 0.28, 0, 1) ** 1.5)[..., None]; C = C * (1 - e) + lin(rand) * e
    U = streif(stoff, (rg.integers(0, 8, (n, 1, 1)) + 0.02 + 0.96 * TT) / 8, VV * 0.48 + 0.5) if stoff == 'blatt' else uv(stoff, TT * s[-1], (VV * 0.5 + 0.5), rg.uniform(0, 1, (n, 1, 1)), max(0.3, 0.1 / br), True) if stoff == 'ader' else bahnuv(stoff, TT * s[-1], VV * 0.5 + 0.5, br, rg.uniform(0, 1, (n, 1, 1)))
    o = netz(PP, N, U.reshape(-1, 2), F, np.clip(C, 0, 1).reshape(-1, 3), mat); o.G[:] = g
    if beid: r = o.kopie(); r.P = r.P - N * dick; r.N = -N; r.F = F[:, ::-1]; r.C = r.C * unter; o = o + r
    return o


ROTGLAS = ((0, '#7a060c'), (0.20, '#e01018'), (0.62, '#ff2a1a'), (0.86, '#ff5420'), (1, '#ffa848'))
GLUTGLAS = ((0, '#a81a06'), (0.5, '#ff5a14'), (1, '#ffe08a'))
def farb(stops, t): return rampe([c for _, c in stops], np.interp(t, [x for x, _ in stops], np.linspace(0, 1, len(stops))))


def quarz(a, b, r, n=6, seed=1, farben=ROTGLAS, mat='obsidian', stoff='obsidian', spitz=None, fuss=0.80):
    """Kristallsäule: sechs Flächen mit gebrochenen, hellen Kanten, Spitze aus schiefen Endflächen."""
    g = g_(seed); a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; X = norm(np.cross(d, [0.3, 0.2, 1.0])[None])[0]; Y = np.cross(d, X); w = (np.arange(n) + g.uniform(-0.13, 0.13, n)) * TAU / n + g.uniform(0, TAU); E = np.stack([np.cos(w), np.sin(w)], 1) * (r * g.uniform(0.86, 1.12, n))[:, None]; fa = je(voll=0.13, pc=0.11, q=0, pcf=0, qf=0); sp = spitz or min(0.42, 1.55 * r / L); kante = []
    if fa: E2 = []; [E2.extend([E[i] + (E[i - 1] - E[i]) * fa, E[i] + (E[(i + 1) % n] - E[i]) * fa]) for i in range(n)]; E3 = np.array(E2); kante = [i % 2 == 0 for i in range(2 * n)]; ti = np.repeat(g.uniform(-0.06, 0.05, n), 2)
    else: E3 = E; kante = [False] * n; ti = g.uniform(-0.06, 0.05, n)
    m = je(voll=7, pc=3, q=2, pcf=1, qf=1); T = np.linspace(0, 1, m + 1) ** (1 if nah() and S.art != 'q' else 1.5) * (1 - sp); R = np.interp(T / (1 - sp), [0, 0.5, 1], [fuss, 1.0, 0.94]); k = len(E3); P = np.array([[a + d * L * (T[i] + (ti[j] if i == m else 0)) + (X * E3[j, 0] + Y * E3[j, 1]) * R[i] * (1 + (g.uniform(-0.02, 0.02) if 0 < i < m else 0)) for j in range(k)] for i in range(m + 1)]); ap = b + (X * g.uniform(-0.2, 0.2) + Y * g.uniform(-0.2, 0.2)) * r; um = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([E3, E3[:1]]), axis=0), axis=1))]; ba = max(0.10, r * 1.2) * (2.5 if mat == 'obsidian' else 1); stoff = stoff if S.art in ('voll', 'pc') else 'weiss'; PT, UT, TT, KT = [], [], [], []
    for j in range(k):
        q = (j + 1) % k; he = (1.75 if kante[j] else 1.0) * g.uniform(0.72, 1.18)
        for i in range(m): Q = [P[i, j], P[i + 1, j], P[i + 1, q], P[i, j], P[i + 1, q], P[i, q]]; PT += Q; TT += [T[i], T[i + 1], T[i + 1], T[i], T[i + 1], T[i]]; UT += [(T[z] * L, um[h]) for z, h in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j), (i + 1, j + 1), (i, j + 1))]; KT += [he] * 6
        PT += [P[m, j], ap, P[m, q]]; TT += [1 - sp, 1, 1 - sp]; UT += [((1 - sp) * L, um[j]), (L, (um[j] + um[j + 1]) / 2), ((1 - sp) * L, um[j + 1])]; KT += [he * 1.12] * 3
    PT, UT, TT = np.array(PT), np.array(UT), np.array(TT); fn = np.cross(PT[1::3] - PT[0::3], PT[2::3] - PT[0::3]); mi = PT.reshape(-1, 3, 3).mean(1) - a; mi = mi - np.outer(mi @ d, d); fn = norm(fn); fl = (fn * mi).sum(1) < 0; F = np.arange(len(PT)).reshape(-1, 3); F[fl] = F[fl][:, ::-1]; fn[fl] = -fn[fl]
    return netz(PT, np.repeat(fn, 3, 0), bahnuv(stoff, UT[:, 0], UT[:, 1] / ba, ba, g.uniform()), F, np.clip(farb(farben, TT) * np.array(KT)[:, None], 0, 1), mat)


def auf_achse(m, A, R, laeufe, b, seed=1, hoch=0.006, schritt=0.07):
    """Glutrisse auf einen Stamm oder Schlot: laeufe = [(t0, t1, Winkel°, Drall°), …]; Strahlen von außen zur Achse A treffen die Haut."""
    g = g_(seed); A = np.asarray(A, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; o = M(); st = schritt * je(voll=0.6, pc=1.15, q=2.2, pcf=4, qf=4); achse = lambda t: np.stack([np.interp(t * s[-1], s, A[:, i]) for i in range(3)], 1); alle = []
    for t0, t1, w, dr in laeufe:
        n = max(3, int(abs(t1 - t0) * s[-1] / st)); t = np.linspace(t0, t1, n + 1); k = np.arange(0, n + 1, max(1, int(round(0.10 / st)))); zz = np.interp(np.arange(n + 1), k, g.normal(0, 11, len(k))); W = np.radians(w + dr * (t - t0) / (t1 - t0) + zz); alle.append((t, W, b))
        if S.art in ('voll', 'pc'):
            for _ in range(max(1, int(abs(t1 - t0) * s[-1] / 0.45))): i = int(g.integers(1, n)); l = g.uniform(0.10, 0.24); q = np.linspace(0, 1, 5); sg = g.choice([-1, 1]); alle.append((np.clip(t[i] + q * l * 0.7 / s[-1] * g.choice([-1, 1]), 0, 1), W[i] + sg * q * l * 0.7 / max(0.03, R(t[i])), b * 0.55))
    for t, W, bb in alle:
        C = achse(t); D = np.stack([np.cos(W), 0 * W, np.sin(W)], 1); weit = np.array([R(x) for x in t])[:, None] * 2.5 + 0.1; ok, P, N = treffer(m, C + D * weit, -D); sp = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > st * 3.2] | ~ok; i = 0
        while i < len(P):
            j = i + 1
            while j < len(P) and not sp[j]: j += 1
            if ok[i] and j - i >= 3: o = o + glutader(P[i:j], bb, norm(N[i:j] + D[i:j] * 0.6), hoch, seed=seed + i)
            i = j
    return o


def kiesel(halb, seed, c=None, **k):
    """Kleiner loser Stein: im Spiel ein zwanzigflächiger Bruchstein statt eines gefasten Klotzes."""
    if S.art == 'voll': return steinchen(halb, seed, c, **k)
    g = g_(seed); f = (1 + 5 ** 0.5) / 2; V = norm(np.array([(-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1)], float)); F = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    h = np.asarray(halb, float); P = V @ rot3(g.normal(0, 1, 3)).T * g.uniform(0.80, 1.14, (12, 1)); P = np.clip(P, -0.88, 0.88) * h * 1.12; b = max(0.06, 2.2 * h.max()); U = bahnuv('stein', P[:, 0] + P[:, 1] * 0.4, (P[:, 2] + P[:, 1] * 0.5) / b, b, g.uniform()); C = np.tile(lin(c or BAS[seed % 4]) * g.uniform(0.9, 1.15), (12, 1)) * (0.72 + 0.38 * np.clip(P[:, 1:2] / h[1] * 0.5 + 0.5, 0, 1)); m = hart(netz(P, V, U, F, C)); m.C = np.clip(m.C * (0.85 + 0.35 * np.clip(m.N[:, 1:2], 0, 1)), 0, 1); return m


def kranz(n, R, halb, seed, y=0.0, streu=0.10, c=None, **k):
    """Lose Bruchsteine im Kreis."""
    g = g_(seed); o = M(); h = np.asarray(halb, float)
    for i in range(n): w = (i + g.uniform(-0.3, 0.3)) * TAU / n; r = R * g.uniform(1 - streu, 1 + streu); s = h * g.uniform(0.72, 1.18); o = o + (kiesel if h.max() < 0.085 or S.art not in ('voll', 'pc') else steinchen)(s, seed * 13 + i, c or BAS[(seed + i) % 4], **k).r(0, g.uniform(0, 360), 0).t(np.cos(w) * r, y + s[1] * 0.35, np.sin(w) * r)
    return o


def grob(f, *a, **k):
    """Kleinteil eine Feinheitsstufe sparsamer bauen."""
    alt = S.art, S.q; S.art = {'voll': 'voll', 'pc': 'q', 'q': 'qm'}.get(S.art, S.art); S.q = ding.STUFEN[S.art][0]
    try: return f(*a, **k)
    finally: S.art, S.q = alt


# ---------------------------------------------------------------- Drachenei
def _ei(t, w, f=1.0): y = 0.70 + 0.62 * np.sin(t) * f; r = 0.505 * np.cos(t) * (1 - 0.14 * np.sin(t)) * f; return np.stack([np.cos(w) * r, y, np.sin(w) * r], -1)


@modell('Ei', 'Drachenei', G, stufen=2, ao=0.35, note='Drachenei im Nest aus Basaltbrocken: rund zweihundert gekielte Schuppen mit Goldsaum; dazwischen pulsiert die Glut, die Schuppen heben und senken sich wie im Atem.')
def ei(a):
    a += grob(kranz, je(voll=13, pc=12, q=11, pcf=9, qf=8), 0.47, (0.145, 0.125, 0.125), 5)
    if nah(): a += grob(kranz, je(voll=11, pc=6, q=1), 0.36, (0.10, 0.09, 0.09), 9, 0.10); a += lavaspiegel(0.50, 18, 0.015, 4, 0.045)
    if S.art in ('voll', 'pc'): a += scherben([(np.cos(w) * 0.52, 0.04, np.sin(w) * 0.52, 0.045, 0.24, 34, np.degrees(w)) for w in (0.5, 1.9, 3.1, 4.4, 5.5)], 4)
    T, W = np.meshgrid(np.linspace(-1.35, np.pi / 2, je(voll=22, pc=11, q=6, pcf=5, qf=4) + 1), np.linspace(0, TAU, je(voll=40, pc=20, q=11, pcf=9, qf=7) + 1), indexing='ij'); c = (0, 0.70, 0)
    if fern(): w = np.linspace(-1.2, np.pi / 2, 7); a += dreh(np.stack([0.505 * np.cos(w) * (1 - 0.14 * np.sin(w)), 0.70 + 0.62 * np.sin(w)], 1), je(pcf=10, qf=8) / S.q, 'schuppe', '#b82a28', 0.4, hart=180, skal=sk('schuppe', 0.45)).stoff('glanz'); a += sum((kristall(0.045, 0.13, 4, 'gluehen', '#ff8a2a').r(0, 0, 0).t(*(_ei(0.1 + 0.25 * (i % 2), i * TAU / 5, 1.0))) for i in range(5)), M()); return
    a.teil(haut(_ei(T, W, 0.968), 'lava', 0.42, '#ffffff', 'lava'), c, pulst(0.016, 4))
    n = je(voll=210, pc=140, q=78); f = (np.arange(n) + 0.5) / n; g = g_(7); y = -0.90 + 1.897 * f; t = np.arcsin(np.clip(y, -1, 1)); w = np.arange(n) * TAU * 0.61803398875; P = _ei(t, w); e = 1e-3; L = norm(_ei(t + e, w) - _ei(t - e, w)); O = norm(np.cross(L, norm(_ei(t, w + e) - _ei(t, w - e)))); O = np.where(((P - c) * O).sum(1, keepdims=True) < 0, -O, O); s = np.sqrt(4 * np.pi * 0.27 / n) * je(voll=1, q=1.12) * (1 - 0.14 * np.clip(y, 0, 1) ** 6 - 0.3 * np.clip(-y, 0, 1) ** 4) * g.uniform(0.96, 1.04, n)
    V, F, X, Y = schild_v(*je(voll=(9, 8), pc=(4, 4), q=(2, 2))); C = rampe(('#3a080c', '#8a1016', '#d42420', '#f03a24'), X)[None] * g.uniform(0.75, 1.30, (n, 1, 1)); r = np.clip((np.maximum(np.abs(Y) * (S.art != 'q'), X * 1.02) - 0.80) / 0.16, 0, 1)[None, :, None]; C = C * (1 - r) + lin(AUH) * r; k = np.exp(-(Y / 0.2) ** 2)[None, :, None] * 0.55 * (1 - r); C = C * (1 + k)
    a.teil(saat(V, F, P - L * s[:, None] * 0.60 - O * s[:, None] * 0.04, L + O * (0.13 - 0.30 * np.clip(y, 0, 1) ** 8)[:, None], O, s * 1.46, s * 1.16, s * 0.24, C, 'horn', 'glanz', 3), c, pulst(0.012, 4, ph=0.35))
    a.licht.append((0, 0.7, 0)); funken(a, 0, 0.35, 0, 1.1, 4, 0.010, 0.48, 3)


# ---------------------------------------------------------------- Kristalldruse
@modell('Druse', 'Rotglutdruse', G, stufen=2, ao=0.5, boden=False, note='Rote Kristallsäulen mit gebrochenen Kanten brechen aus einer Basaltknolle, am Fuß glühen junge Spitzen; zwei Ringe aus Splittern kreisen gegenläufig.')
def druse(a):
    g = g_(15); a += klotz((0.52, 0.13, 0.52), 22, 14, BASD, hell=0.6).t(0, 0.045, 0); a += kranz(je(voll=12, pc=10, q=11, pcf=9, qf=8), 0.62, (0.17, 0.15, 0.15), 6, -0.04)
    gr = [((0.02, -0.05, -0.04), (0.15, 1.61, -0.10), 0.190), ((-0.24, -0.05, 0.02), (-0.66, 1.04, -0.14), 0.150), ((-0.12, -0.05, 0.24), (-0.36, 0.94, 0.52), 0.140), ((0.26, -0.05, 0.18), (0.62, 0.86, 0.40), 0.130), ((0.08, -0.05, 0.34), (0.12, 0.70, 0.76), 0.115), ((0.30, -0.05, -0.22), (0.68, 0.80, -0.50), 0.125), ((-0.18, -0.05, -0.30), (-0.34, 0.86, -0.66), 0.120), ((0.10, -0.05, -0.34), (0.22, 0.58, -0.78), 0.100)]
    for i, (p, q, r) in enumerate(gr if not fern() else gr[:7]): a += quarz(p, q, r * (1.15 if fern() else 1), 6 if not fern() else 5, 40 + i)
    if not fern():
        for i in range(je(voll=30, pc=18, q=7)):   # junge Kristalle am Fuß, glühend
            w = i * 2.4 + 0.3; r = g.uniform(0.26, 0.62); l = g.uniform(0.14, 0.34); ne = r * 0.9; p = A_(np.cos(w) * r, 0.08, np.sin(w) * r); a += quarz(p, p + A_(np.cos(w) * ne * l, l, np.sin(w) * ne * l) + g.normal(0, 0.03, 3), l * g.uniform(0.15, 0.22), 6 if S.art == 'voll' else 5, 70 + i, GLUTGLAS if i % 3 else ROTGLAS, 'gluehen' if i % 3 else 'obsidian', fuss=1.0)
        for k, (R, y, n, sp) in enumerate(((0.62, 0.98, 6, 1), (0.50, 1.28, 5, -1))):
            m = M()
            for i in range(je(voll=n, pc=n, q=n - 2)): w = i * TAU / je(voll=n, pc=n, q=n - 2) + k; l = 0.10 + 0.05 * ((i * 7) % 3); q = A_(np.cos(w) * R, y + 0.07 * np.sin(3 * w), np.sin(w) * R); e = A_(-np.sin(w) * 0.25, 1, np.cos(w) * 0.25) * l / 2; m = m + quarz(q - e, q + e, 0.026, 5, 200 + 10 * k + i, GLUTGLAS, 'gluehen', spitz=0.45, fuss=0.25)
            a.teil(m, (0, y, 0), Motion('starr', spin=sp, bob=0.05, bob_c=3 + k, ph=0.4 * k))
    a.licht.append((0, 0.8, 0))
def A_(*v): return np.array(v, float)


# ---------------------------------------------------------------- Lavalilie
@modell('Lilie', 'Lavalilie', G, stufen=2, ao=0.16, note='Blüte aus gewellten, glutroten Blättern über einer Rosette mit glühenden Adern; der Kelch wiegt sich, die Staubfäden glimmen, Glutstaub steigt auf.')
def lilie(a):
    n = je(voll=11, pc=10, q=7, pcf=6, qf=5); w = np.arange(n) * TAU / n + 0.2; nu, nv = je(voll=(22, 8), pc=(7, 4), q=(4, 2), pcf=(2, 2), qf=(2, 2)); R = [(0.03, 0.0), (0.12, 0.10), (0.27, 0.19), (0.41, 0.15), (0.52, 0.005)]; gr = np.where(np.arange(n) % 2, 0.80, 1.0)
    a += wedel(w, R, 0.155, ('#160508', '#4a0a14', '#8c1420', '#c02a1c'), nu, nv, BLATT, 0.42, 'blatt', 'atlas', gr, 3, 0.012, 0.0, 0.005, rand='#ff8a30' if S.art in ('voll', 'pc') else None, rippe=0.004, beid=not fern())
    if nah(): a += wedel(w, R, 0.030, ('#ffffff', '#ffffff'), nu, 2, LANZE, 0, 'ader', 'lava', gr, 3, hoch=0.010, beid=False)
    if S.art in ('voll', 'pc'): a += wedel(w + 0.3, [(0.02, 0.02), (0.09, 0.13), (0.17, 0.20), (0.23, 0.17)], 0.085, ('#2a0810', '#7a1420', '#d84a20'), nu, nv, BLATT, 0.5, 'blatt', 'atlas', 1.0, 5, 0.006)
    a += kranz(je(voll=8, pc=6, q=4, pcf=0, qf=0), 0.13, (0.05, 0.04, 0.045), 4)
    # Kelch: Stiel, drei Lagen Blütenblätter, Staubfäden
    St = spline([(0, 0, 0), (0.035, 0.16, 0.01), (0.02, 0.33, -0.015), (-0.005, 0.47, 0), (0, 0.55, 0)], 5); m = rohr(St, lambda t: 0.024 - 0.008 * t + 0.016 * np.clip(t - 0.86, 0, 1) * 7, je(voll=14, pc=8, q=5, pcf=3, qf=3) / max(S.q, 1e-6), 'horn', '#8a3a3a', 0.2, zu=False); m.C = np.clip(m.C * (0.7 + 1.5 * np.clip(m.P[:, 1:2] / 0.55, 0, 1) ** 2), 0, 1)
    if S.art in ('voll', 'pc'):
        for i, t in enumerate((0.28, 0.45, 0.62, 0.78)): p = St[int(t * (len(St) - 1))]; v = i * 2.3; d = A_(np.cos(v), 0.5, np.sin(v)); m = m + horn([p + d * 0.012, p + d * 0.035, p + d * 0.052 + [0, 0.014, 0]], 0.0085, ('#2a1018', '#a04020', '#ffb060'), 7)
    k = (0, 0.545, 0); nu, nv = je(voll=(20, 10), pc=(7, 4), q=(4, 2), pcf=(2, 2), qf=(2, 2)); q6 = np.arange(6) * TAU / 6
    m = m + wedel(q6, [(0.012, -0.01), (0.075, 0.020), (0.165, 0.090), (0.245, 0.175), (0.290, 0.215)], 0.185, ('#ffd860', '#ffa030', '#ff6420', '#e8301a'), nu, nv, BLATT, 0.42, 'blatt', 'atlas', 1.0, 11, 0.010, p=k, rand='#8a0e14' if S.art in ('voll', 'pc') else None, rippe=0.003, unter=1.0)
    if not fern():
        m = m + wedel(q6 + 0.52, [(0.010, 0), (0.050, 0.055), (0.105, 0.145), (0.155, 0.235), (0.185, 0.285)], 0.160, ('#fff0a0', '#ffc040', '#ff7a20', '#f0381a'), nu, nv, BLATT, 0.45, 'blatt', 'atlas', 1.0, 13, 0.008, p=k, rand='#a01216' if S.art in ('voll', 'pc') else None, unter=1.0)
    m = m + wedel(np.arange(5) * TAU / 5 + 0.2, [(0.008, 0.01), (0.032, 0.09), (0.055, 0.18), (0.075, 0.27)], 0.105, ('#fff0b0', '#ffd050', '#ff9a24', '#ff6a18'), nu, nv, BLATT, 0.55, 'blatt', 'gluehen', 1.0, 17, 0.004, p=k, unter=1.0)
    mo = lambda ph=0: Motion('starr', osc=5.5, osc_c=3, axis=(0.5, 0, 1), ph=ph); a.teil(m, (0, 0, 0), mo())
    if nah():
        f = M(); g = g_(5)
        for i in range(je(voll=9, pc=7, q=4)): v = i * 2.4; r = 0.018 + 0.035 * g.uniform(); e = A_(np.cos(v) * r * 2.2, 0.545 + g.uniform(0.21, 0.295), np.sin(v) * r * 2.2); f = f + rohr(spline([(np.cos(v) * r * 0.3, 0.56, np.sin(v) * r * 0.3), (np.cos(v) * r * 0.9, 0.68, np.sin(v) * r * 0.9), e], 3), 0.0032, je(voll=6, pc=4, q=3) / max(S.q, 1e-6), 'metall', '#ffc860', zu=False).stoff('gluehen') + kugel(0.0125, je(voll=12, pc=7, q=5) / max(S.q, 1e-6), 'metall', '#fff0a8').s_(1, 1.35, 1).stoff('gluehen').t(*e)
        a.teil(f, (0, 0, 0), mo()); funken(a, 0, 0.72, 0, 0.55, 4, 0.0065, 0.09, 2, 4)
    a.licht.append((0, 0.7, 0))


# ---------------------------------------------------------------- Drachengerippe
def _wirbel():
    def f(P):
        x = np.abs(P[:, 0]); y, z = P[:, 1], P[:, 2]; Q = np.stack([x, y, z], 1); K = sdf.cone; sm_ = sdf.smin
        d = np.hypot(x, y) - (0.110 + 2.6 * z ** 2); d = sdf.smax(d, np.abs(z) - 0.140, 0.022); d = sm_(d, K(Q, A_(0.05, 0.02, 0.0), A_(0.285, 0.075, -0.045), 0.062, 0.030, 1.0, 0.62, (0, 0, 1)), 0.05); d = sm_(d, sdf.sphere(Q, (0.292, 0.078, -0.047), 0.041), 0.02)
        d = sm_(d, K(Q, A_(0, 0.08, 0.05), A_(0, 0.235, -0.075), 0.055, 0.016, 0.45, 1.0), 0.045); d = sm_(d, K(Q, A_(0.06, 0.07, 0.09), A_(0.105, 0.135, 0.165), 0.036, 0.022), 0.03); d = sm_(d, K(Q, A_(0.05, -0.06, 0), A_(0.10, -0.20, -0.04), 0.05, 0.03), 0.05)
        d = sdf.smax(d, -K(Q, A_(0.105, -0.01, 0.0), A_(0.15, -0.02, 0.0), 0.028, 0.028), 0.012); return d + 0.0035 * np.sin(x * 60 + 9 * z) * np.sin(z * 75)
    return f


def _gebein(P, N, dunkel=0.0): t = np.clip(0.55 + 0.42 * N[:, 1] + 0.18 * rauschen(P, 6, 4, 2) - dunkel, 0, 1); return rampe((BEIND, '#c8a878', BEIN, '#fff4d8'), t)


def rippe(A, r, seed=1, bruch=False):
    """Rippe mit Gelenkkopf: flacher Querschnitt mit Furche, zur Spitze auslaufend; bruch: abgebrochen, das Mark glimmt."""
    n = je(voll=14, pc=7, q=6, pcf=3, qf=3); m = je(voll=46, pc=14, q=8, pcf=4, qf=3); A = spline(np.asarray(A, float), 8); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; t = np.linspace(0, 1, m + 1) if S.art != 'q' else np.array([0, 0.035, 0.085, 0.20, 0.36, 0.53, 0.70, 0.86, 1.0]); A = np.stack([np.interp(t * s[-1], s, A[:, i]) for i in range(3)], 1); T = norm(np.gradient(A, axis=0)); Z = np.array([0, 0, 1.0]); X = norm(np.cross(Z, T)); Y = np.cross(T, X); th = np.linspace(0, TAU, n + 1); ra = r * (1.0 + 0.9 * np.exp(-(t / 0.045) ** 2) + 0.22 * np.sin(np.pi * t) ** 2) * (np.clip(1 - t, 0, 1) ** 0.42 * 0.94 + 0.06 if not bruch else 1 - 0.25 * t); ra[0] *= 0.30
    q = ra[:, None] * (1 + (0.05 * rauschen(A, 5, seed, 2)[:, None] if S.art == 'voll' else 0)); fu = 1 - 0.20 * np.exp(-((np.abs(((th - np.pi) + np.pi) % TAU - np.pi)) / 0.5) ** 2); a_, b_ = 0.66 * np.cos(th) * fu, 1.22 * np.sin(th); P = A[:, None] + X[:, None] * (a_[None] * q)[..., None] + Y[:, None] * (b_[None] * q)[..., None]; P[:, -1] = P[:, 0]
    if bruch: P[-1] += T[-1] * (r * 1.6 * g_(seed).uniform(-1, 1, n + 1))[:, None]; P[-1, -1] = P[-1, 0]
    q = P.reshape(-1, 3); F = gitter(m + 1, n + 1); C = rampe(('#7a5f48', '#b89a72', BEIN, '#fff6de', '#d8b888'), np.clip(np.repeat(t, n + 1) * 0.9 + 0.08 + 0.10 * rauschen(q, 5, seed, 2), 0, 1)); N = normalen(q, F); s_ = np.sign((N * (q - np.repeat(A, n + 1, 0))).sum()) or 1; o = richten(netz(q, N * s_, bahnuv('knochen', np.repeat(t * s[-1], n + 1), np.tile(th / TAU * 2, m + 1), r * 3.2, seed * 0.13), F, C))
    if bruch and nah(): o = o + kugel(r * 0.72, 9, 'weiss', '#ff7a20').s_(1, 0.7, 1).stoff('gluehen').t(*(A[-1] - T[-1] * r * 0.15))
    return o


@modell('Rippen', 'Drachengerippe', GB, stufen=2, ao=0.55, boden=False, note='Halb versunkener Brustkorb eines Drachen: Wirbel mit Fortsätzen, zwölf Rippen mit Gelenkkopf, zwei davon gebrochen. Zwischen den Knochen schlägt noch ein Rest Herzglut.')
def rippen(a):
    g = g_(18); q = je(voll=30, pc=14, q=8, pcf=6, qf=5); r = je(voll=14, pc=6, q=3, pcf=2, qf=2); T, R = np.meshgrid(np.linspace(0, TAU, q + 1), np.linspace(0, 1, r + 1), indexing='ij'); x, z = np.cos(T) * R * 0.98 * (1 + 0.12 * np.sin(3 * T + 1)), np.sin(T) * R * 1.60; P = np.stack([x, 0 * x, z], -1); P[..., 1] = -0.13 + 0.25 * (1 - R ** 2.6) + 0.045 * rauschen(P.reshape(-1, 3), 3.4, 3, 3).reshape(x.shape) * (1 - R ** 4); a += haut(P, 'erde', 0.34, '#7a6a66', hoch=True, col=lambda p, N, w: 0.75 + 0.55 * np.clip(p[:, 1:2] * 5 + 0.4, 0, 1))
    zs = np.linspace(-1.40, 1.40, 8)
    for i, z in enumerate(zs):
        s = 1.32 - 0.22 * abs(z / 1.4) ** 2; k = skulptur('wirbel', _wirbel(), (-0.36, -0.26, -0.19), (0.36, 0.27, 0.21), 0.0085, dict(voll=5800, pc=340, q=100, pcf=22, qf=16), 'knochen', _gebein, mat='atlas', b=0.13 * je(voll=1, pc=2, q=4)); a += k.s_(s).r(g.uniform(-5, 5), g.uniform(-6, 6), g.uniform(-7, 7)).t(0.03 * np.sin(i * 1.3), 0.095 + g.uniform(-0.02, 0.02), z)
    zp = np.linspace(-1.0, 1.0, 6) - 0.05
    for i, z in enumerate(zp):
        h = 1 - 0.30 * abs(z / 1.2) ** 2.2
        for s in (-1, 1):
            u = g.uniform(-0.05, 0.05); L = [(s * 0.36, 0.19, z), (s * 0.80, 0.17, z + 0.05), (s * (1.36 + u) * (0.86 + 0.14 * h), 0.62 * h, z + 0.10), (s * 1.50 * (0.84 + 0.16 * h), 1.28 * h, z + 0.10 + u), (s * 1.20 * h, 2.06 * h, z + 0.06), (s * (0.62 + u), 2.50 * h, z - 0.06 + u)]; br = (i, s) in ((1, 1), (4, -1))
            if br: L = L[:3] + [np.array(L[2]) * 0.55 + np.array(L[3]) * 0.45]
            a += rippe(L, 0.084 * (0.85 + 0.2 * h), 30 + i * 2 + (s > 0), br)
    if nah():
        a += rippe([(0.62, 0.03, 0.75), (0.82, 0.10, 0.35), (0.92, 0.05, -0.12), (0.84, 0.03, -0.50)], 0.055, 60); a += rippe([(-0.70, 0.0, -0.9), (-0.98, 0.07, -0.60), (-1.04, 0.02, -0.2)], 0.05, 61)
        for i in range(je(voll=16, pc=9, q=4)): w = g.uniform(0, TAU); s = g.uniform(0.05, 0.12); a += kiesel((s, s * 0.7, s), 90 + i).t(np.cos(w) * g.uniform(0.6, 1.0), -0.05 + s * 0.4, np.sin(w) * g.uniform(0.8, 1.45))
        # Herzglut: ein Klumpen, der noch schlägt
        h = rund([(0, -0.17), (0.11, -0.13), (0.165, 0.0), (0.145, 0.10), (0.06, 0.17), (0, 0.175)], je(voll=30, pc=14, q=8), je(voll=20, pc=9, q=5), 'lava', 0.24, form=lambda t, u: 1 + 0.12 * np.sin(3 * t + 5 * u) + 0.05 * np.sin(5 * t), mat='lava'); a.teil(h.t(0.02, 0.46, 0.05), (0.02, 0.46, 0.05), Motion('flackern', smin=0.88, smax=1.12, s_c=12)); a.licht.append((0, 0.5, 0)); funken(a, 0.02, 0.5, 0.05, 1.7, 5, 0.012, 0.14, 8)


# ---------------------------------------------------------------- Dämonenschädel
def _schaedel():
    def f(P):
        x = np.abs(P[:, 0]); Q = np.stack([x, P[:, 1], P[:, 2]], 1); K = sdf.cone; E = sdf.ellipsoid; sm_ = sdf.smin; sx = sdf.smax
        d = E(Q, (0, 0.318, -0.030), (0.168, 0.152, 0.180)); d = sm_(d, E(Q, (0, 0.265, 0.06), (0.135, 0.125, 0.125)), 0.05); d = sx(d, -E(Q, (0.205, 0.255, 0.075), (0.050, 0.075, 0.085)), 0.03)               # Schläfe eingezogen
        d = sm_(d, K(Q, A_(0.02, 0.292, 0.195), A_(0.135, 0.315, 0.115), 0.030, 0.032), 0.025); d = sm_(d, K(Q, A_(0.055, 0.175, 0.175), A_(0.165, 0.195, 0.015), 0.027, 0.023), 0.022)                                # Brauen, Jochbogen
        d = sm_(d, K(Q, A_(0, 0.215, 0.165), A_(0, 0.135, 0.200), 0.070, 0.060, 1.05, 0.72), 0.03); d = sm_(d, K(Q, A_(0.0, 0.275, 0.205), A_(0, 0.232, 0.232), 0.022, 0.017), 0.015)                                      # Oberkiefer, Nasenbein
        d = sx(d, -E(Q, (0.073, 0.238, 0.205), (0.050, 0.041, 0.095), sdf.rot(0, 14, -13)), 0.010); d = sx(d, -K(Q, A_(0.006, 0.208, 0.27), A_(0.022, 0.168, 0.26), 0.010, 0.017, 1, 1), 0.007); d = sx(d, -E(Q, (0, 0.10, 0.07), (0.075, 0.050, 0.11)), 0.02)
        u = K(Q, A_(0.150, 0.165, -0.020), A_(0.122, 0.055, 0.010), 0.024, 0.031, 0.6, 1.25, (1, 0, 0)); u = sm_(u, K(Q, A_(0.120, 0.050, 0.010), A_(0.040, 0.030, 0.185), 0.031, 0.030, 0.75, 1.0), 0.02); u = sm_(u, K(Q, A_(0.045, 0.030, 0.183), A_(0, 0.026, 0.198), 0.031, 0.034), 0.015); u = sm_(u, K(Q, A_(0.0, 0.018, 0.205), A_(0, -0.004, 0.238), 0.020, 0.008), 0.015)
        d = np.minimum(d, u); r = np.abs(0.6 * np.sin(P[:, 0] * 31 + 3 * np.sin(P[:, 2] * 23)) + P[:, 2] * 9 + 0.4); d = d + 0.0045 * np.clip(1 - r / 0.10, 0, 1) * np.clip((P[:, 1] - 0.33) * 14, 0, 1); return d + 0.0016 * np.sin(P[:, 0] * 70 + 5 * P[:, 1]) * np.sin(P[:, 2] * 66 + 3)
    return f


@modell('Schaedel', 'Gehörnter Schädel', GB, stufen=2, ao=0.13, note='Dämonenschädel mit Jochbögen, Zähnen und Unterkiefer, geringelten Hörnern und einem Glutriss; in den Augenhöhlen glimmt es.')
def schaedel(a):
    def col(P, N): t = np.clip(0.52 + 0.36 * N[:, 1] + 0.75 * (P[:, 1] - 0.22) + 0.14 * rauschen(P, 11, 4, 2), 0, 1); C = rampe(('#5a3c26', '#a88258', '#dcc498', '#fff2d2'), t); h = ((np.abs(np.abs(P[:, 0]) - 0.073) < 0.052) & (np.abs(P[:, 1] - 0.238) < 0.042) & (P[:, 2] < 0.198) & (P[:, 2] > 0.05)); return np.where(h[:, None], C * 0.20, C)
    a += skulptur('schaedel', _schaedel(), (-0.24, -0.04, -0.28), (0.24, 0.50, 0.30), 0.0058, dict(voll=17000, pc=2500, q=640, pcf=170, qf=90), 'knochen', col, mat='atlas', b=0.12 * je(voll=1, pc=1.6, q=3))
    for s in (-1, 1):
        a += horn([(s * 0.112, 0.395, -0.010), (s * 0.170, 0.430, -0.030), (s * 0.235, 0.428, -0.040), (s * 0.288, 0.468, -0.010), (s * 0.292, 0.575, 0.040)], 0.043, HORN, 14, ringe=0.09)
        if nah(): a += dreh([(0.040, 0), (0.049, 0.007), (0.052, 0.018), (0.044, 0.030), (0.036, 0.032)], 16, 'knochen', BEIND).r(0, 0, -s * 58).t(s * 0.105, 0.390, -0.008)
        for i in range(je(voll=7, pc=6, q=3, pcf=0, qf=0)):   # Zähne oben und unten
            t = (i + 0.5) / 7; z = 0.238 - 0.098 * t ** 2.0; x = s * (0.006 + 0.082 * t); l = 0.052 if i == 2 else 0.031; a += zahn((x, 0.121, z), (x * 1.02, 0.121 - l, z + 0.004), 0.0085 if i != 2 else 0.0105)
            if S.art != 'q': a += zahn((x * 0.92, 0.055, z - 0.026), (x * 0.93, 0.055 + (0.045 if i == 3 else 0.028), z - 0.022), 0.0075)
        a.teil(kugel(0.0165, je(voll=16, pc=9, q=6, pcf=4, qf=4) / max(S.q, 1e-6), 'weiss', '#ff8a24').stoff('gluehen').t(s * 0.075, 0.236, 0.136), (s * 0.075, 0.236, 0.136), flackert(0.22, 11, ph=0.2 * s))
    if nah(): a += risse_auf(a.fest, (0.25, 0.75, 0.5), [[(0.02, 0.05), (0.05, 0.13), (0.03, 0.22), (0.07, 0.30)]], 0.010, 4, 0.0018, 0.020)
    a.licht.append((0, 0.24, 0.2))


# ---------------------------------------------------------------- Zerbrochene Urne
URNE = [(0.150, 0.0), (0.172, 0.012), (0.168, 0.034), (0.122, 0.062), (0.118, 0.085), (0.178, 0.165), (0.262, 0.300), (0.300, 0.430), (0.282, 0.550), (0.212, 0.650), (0.166, 0.700), (0.172, 0.735), (0.205, 0.760)]


@modell('Urne', 'Geborstene Urne', GB, stufen=2, ao=0.22, note='Blutrot glasierte Urne mit Goldbändern, oben ausgebrochen; ringsum liegen Scherben, drinnen glimmt die Asche weiter.')
def urne(a):
    g = g_(31); A = spline(np.array(URNE), 5); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; s = s / s[-1]; nt = je(voll=84, pc=36, q=18, pcf=10, qf=8); nr = je(voll=46, pc=14, q=7, pcf=5, qf=4); th = np.linspace(0, TAU, nt + 1); kn = 15; kw = np.sort(g.uniform(0, TAU, kn)); kh = 0.80 + 0.20 * np.cos(kw - 4.2) + np.where(np.arange(kn) % 2, 0.075, -0.075) + g.uniform(-0.03, 0.03, kn); smax = np.clip(np.interp(th, np.r_[kw - TAU, kw, kw + TAU], np.tile(kh, 3)), 0.60, 1.0); smax[-1] = smax[0]
    def wand(dr): t = np.linspace(0, 1, nr + 1)[:, None] * smax[None]; R = np.interp(t, s, A[:, 0]) - dr; Y = np.interp(t, s, A[:, 1]) + (0.012 * (t < 0.12) if dr else 0); return np.stack([np.cos(th)[None] * R, Y, np.sin(th)[None] * R], -1)
    X0, X1 = wand(0), wand(0.017)
    def glasur(P, N, w): y = P[:, 1]; t = np.clip(y / 0.6, 0, 1); C = rampe(('#1c0608', '#4a0a10', '#9a141a', '#c42420'), t); laeuft = np.clip((0.215 + 0.045 * np.sin(np.arctan2(P[:, 2], P[:, 0]) * 7) + 0.02 * np.sin(np.arctan2(P[:, 2], P[:, 0]) * 17) - y) / 0.012, 0, 1)[:, None]; return C * (1 - laeuft) + lin('#38262a') * laeuft
    a += haut(X0, 'stein', 0.22, '#ffffff', 'glanz', col=glasur); a += haut(X1, 'stein', 0.22, '#7a4a3c', innen=True)
    q = np.stack([X0[-1], X1[-1]]); o = haut(q, 'stein', 0.2, '#e0a070'); o.N = np.where(o.N[:, 1:2] < 0, -o.N, o.N); a += richten(o)
    B = A[A[:, 1] > 0.09]; rr = lambda y: float(np.interp(y, B[:, 1], B[:, 0])); ri = lambda y, d: [(rr(y) - 0.004, y - d), (rr(y) + d * 0.75, y), (rr(y) - 0.004, y + d)]
    n = je(voll=64, pc=30, q=14, pcf=8, qf=8) / max(S.q, 1e-6); a += dreh([(0.166, 0.0), (0.186, 0.010), (0.186, 0.026), (0.160, 0.040)], n, 'metall', AU, 1.0, laengs=False).stoff('glanz'); a += dreh(ri(0.262, 0.013), n, 'metall', AU, 1.0, laengs=False).stoff('glanz'); a += dreh(ri(0.380, 0.013), n, 'metall', AU, 1.0, laengs=False).stoff('glanz')
    if nah():
        for i in range(je(voll=16, pc=12, q=8)): w = i * 360 / je(voll=16, pc=12, q=8); a += (edelglut(0.030, 0.062, 0.010, fass=S.art == 'voll') if i % 2 == 0 else platte(raute2d(0.014, 0.036), 0.007, 0.002, 'metall', AU, 1.0).stoff('glanz')).r(-22, 0, 0).t(0, 0.321, 0.274).r(0, w, 0)
        if S.art == 'voll': a += sum((kugel(0.0075, 8, 'metall', AU, 1.0).stoff('glanz').t(np.cos(w) * 0.286, 0.350, np.sin(w) * 0.286) for w in np.arange(40) * TAU / 40), M())
        a += risse_auf(a.fest, (0.3, 0.15, 1), [[(0.02, 0.02), (0.06, 0.10), (0.03, 0.17), (0.10, 0.25)]], 0.018, 6, 0.003, 0.03)
    # Scherben
    for i in range(je(voll=11, pc=8, q=5, pcf=3, qf=2)):
        w = i * 2.4 + 0.5; r = g.uniform(0.40, 0.56); k = 5 + i % 3; e = np.sort(g.uniform(0, TAU, k) * 0.35 + np.arange(k) * TAU / k); gr = g.uniform(0.045, 0.085); Q = np.stack([np.cos(e), np.sin(e) * 0.8], 1) * (gr * g.uniform(0.7, 1.1, k))[:, None]; m = platte(Q, 0.015, 0.003 if nah() else 0, 'stein', ('#b01c1c', '#6a1014', '#8c1418')[i % 3], woelb=gr * 0.22).stoff('glanz'); a += (m + (leiste(gr * 1.1, 0.010, 0.006, AU).stoff('glanz').t(0, 0, 0.022) if i % 3 == 0 and nah() else M())).r(-90 + g.uniform(-16, 16), g.uniform(0, 360), g.uniform(-14, 14)).t(np.cos(w) * r, 0.012, np.sin(w) * r)
    if nah(): a.teil(lavaspiegel(0.262, 16, 0.018, 3, 0.335), (0, 0.335, 0), pulst(0.02, 5, 3.0)); a += kranz(je(voll=9, pc=6, q=0) or 1, 0.36, (0.028, 0.022, 0.026), 8); funken(a, 0, 0.40, 0, 0.8, 4, 0.0075, 0.12, 6)
    else: a += dreh([(0.26, 0.33), (0, 0.35)], 8, 'lava', None).stoff('lava')
    a.licht.append((0, 0.45, 0))


# ---------------------------------------------------------------- Geysir und Schlote
def lavatropfen(r, c=None, lang=1.7): return dreh(spline([(0, -r), (r * 0.72, -r * 0.70), (r, 0), (r * 0.62, r * 0.75), (r * 0.2, r * lang * 0.85), (0, r * lang)], 2), je(voll=14, pc=8, q=5) / max(S.q, 1e-6), 'lava', c, hart=180).stoff('gluehen' if c else 'lava')


def strahl(h, r, seed=1, dr=1.6, kappe=0.48, mat='gluehen', farben=('#6a0e02', '#d8380a', '#ff7416', '#ffc84c')):
    """Aufschießender Lavastrahl: verdrehte Stränge, oben zu Tropfen aufgelöst; am heißesten am Fuß, an den Säumen kühlt er zu dunkler Kruste ab."""
    m, n = je(voll=44, pc=17, q=11, pcf=7, qf=7), je(voll=48, pc=18, q=12, pcf=6, qf=6); g = g_(seed); th = np.linspace(0, TAU, n + 1); ph = g.uniform(0, TAU, 3); K = np.array([(1.0, 0), (0.70, 0.20), (0.52, 0.46), (0.50, 0.70), (0.66, 0.83), (1.05, 0.885), (1.55, 0.86), (1.95, 0.79), (1.85, 0.87), (1.35, 0.965), (0.70, 1.01), (0, 1.0)]) * [1, 1]; K[4:, 0] = 0.5 + (K[4:, 0] - 0.5) * kappe / 0.75; K[-1, 0] = 0; u = np.linspace(0, 1, m + 1); kk = np.linspace(0, 1, len(K)); R, T = (np.interp(u, kk, spline(K, 1)[:, i] if len(K) == len(spline(K, 1)) else K[:, i]) for i in (0, 1)); kr = np.interp(u, [0, 0.36, 0.63, 0.80, 1], [0, 0.15, 1, 0.45, 0]); L = 5 if n >= 12 else 3
    q = th[None] + dr * np.pi * T[:, None]; z = np.cos(L * th[None] + ph[1]) + 0.5 * np.cos((L + 2) * th[None] + ph[0]); str_ = np.cos(3 * th[None]) * (1 - kr[:, None]); F_ = 1 + 0.24 * str_ + 0.40 * kr[:, None] * z; Y = T[:, None] * h * (1 - 0.12 * kr[:, None] * (z + 0.3)); X = np.stack([np.cos(q) * R[:, None] * r * F_ + (0.04 * h * np.sin(T * 3 + ph[2]) * T)[:, None], np.broadcast_to(Y, q.shape), np.sin(q) * R[:, None] * r * F_ + (0.03 * h * np.sin(T * 4 + ph[0]) * T)[:, None]], -1); X[:, -1] = X[:, 0]
    return haut(X, 'lava' if mat == 'lava' else 'weiss', 0.4, mat=mat, col=lambda P, N, w: rampe(farben, np.clip(w[:, 0], 0, 1)) * (0.80 + 0.25 * np.clip(N[:, 1:2] + 0.3, 0, 1)), W=np.clip(1.02 - 0.52 * T[:, None] - 0.62 * kr[:, None] + 0.14 * np.cos(3 * th[None]), 0, 1).ravel())


@modell('Geysir', 'Lavageysir', G, stufen=2, ao=0.45, boden=False, note='Aufgeworfener Kraterrand aus Stricklava mit glühenden Abflussrinnen; ein verdrehter Strahl schießt auf und zerfällt in Tropfen, die wieder herabfallen.')
def geysir(a):
    form = lambda t, u: 1 + (0.085 * np.sin(5 * t + 1) + 0.05 * np.sin(8 * t + 2.2) + 0.03 * np.sin(13 * t)) * np.clip(1 - np.abs(u - 0.35) * 0.9, 0.25, 1); g = g_(44); prof = [(0.80, -0.22), (0.72, -0.10), (0.60, 0.03), (0.50, 0.13), (0.42, 0.20), (0.355, 0.215), (0.31, 0.16), (0.285, 0.05), (0.26, -0.06)]; nt, nr = je(voll=(110, 60), pc=(36, 14), q=(18, 7), pcf=(10, 4), qf=(8, 3))
    wulst = lambda t, u: form(t, u) * (1 + (0.030 * np.abs(np.sin(u * 30 + 1.1 * np.sin(4 * t) + 0.7 * np.sin(7 * t))) if S.art in ('voll', 'pc') else 0)); kegel = rund(prof, nt, nr, 'kruste', 0.26, form=wulst, rau=0.030, rf=6, seed=4, col=lambda P, N, w: rampe(('#38262a', '#5c4a4e', '#8a7678', '#a89290'), np.clip(0.35 + 1.2 * P[:, 1] + 0.35 * N[:, 1] + 0.12 * rauschen(P, 5, 2, 2), 0, 1)), glutrand=lambda P: 0.85 * np.clip(1 - np.abs(np.hypot(P[:, 0], P[:, 2]) - 0.27) / 0.12, 0, 1) * np.clip((P[:, 1] + 0.1) * 5, 0, 1)); a += kegel
    a += lavaspiegel(0.33, 16, 0.02, 5, 0.075) if nah() else dreh([(0.34, 0.09), (0, 0.13)], 8, 'lava', None).stoff('lava')
    if not fern():   # Abflussrinnen
        for i, w in enumerate(np.radians([20, 95, 160, 235, 305])[:je(voll=5, pc=5, q=3)]): r = np.linspace(0.34, 0.83, je(voll=16, pc=8, q=5)); W = w + 0.16 * np.sin(r * 11 + i) + 0.05 * np.sin(r * 31); D = np.stack([np.cos(W) * r, 0 * r + 1.0, np.sin(W) * r], 1); ok, P, N = treffer(kegel, D, np.tile([0, -1.0, 0], (len(r), 1))); a += glutader(P[ok], 0.095 - 0.01 * (i % 3), norm(N[ok] + [0, 0.5, 0]), 0.012, seed=i)
    a += kranz(je(voll=14, pc=9, q=5, pcf=4, qf=0) or 1, 0.72, (0.12, 0.10, 0.11), 7, -0.14, 0.12)
    if S.art == 'voll': a += kranz(20, 0.62, (0.035, 0.03, 0.03), 11, -0.02, 0.22)
    # Strahl und Tropfen
    if fern(): a += strahl(2.42, 0.17, 3).t(0, 0.05, 0); a.licht.append((0, 1, 0)); return
    a.teil(strahl(2.12, 0.160, 3).t(0, 0.06, 0), (0, 0.06, 0), Motion('flackern', smin=0.80, smax=1.10, sy=1.4, s_c=10)); a.teil(strahl(1.30, 0.120, 8, -1.3, farben=('#6a0e02', '#c8300a', '#ff6a14', '#ffb43c')).r(7, 0, 9).t(0.05, 0.06, 0.04), (0.05, 0.06, 0.04), Motion('flackern', smin=0.72, smax=1.25, sy=1.7, s_c=14, ph=0.4))
    if S.art != 'q': a.teil(strahl(1.10, 0.10, 12, 1.1, farben=('#6a0e02', '#c8300a', '#ff6a14', '#ffb43c')).r(-9, 0, -7).t(-0.06, 0.06, -0.04), (-0.06, 0.06, -0.04), Motion('flackern', smin=0.70, smax=1.28, sy=1.7, s_c=12, ph=0.75))
    for i in range(je(voll=11, pc=9, q=5)): w = i * 2.4; r = 0.05 + 0.10 * g.uniform(); p = (np.cos(w) * r, 0.25, np.sin(w) * r); a.teil(lavatropfen(g.uniform(0.028, 0.052), ('#ffb030', '#ff7a1a', '#ffe080')[i % 3]).t(*p), p, funkelt(g.uniform(1.7, 2.3), 5 + i % 4, ph=i * 0.37 % 1))
    for i in range(je(voll=9, pc=7, q=4)): w = i * 2.4 + 0.8; r = 0.22 + 0.30 * g.uniform(); p = (np.cos(w) * r, g.uniform(1.85, 2.48), np.sin(w) * r); a.teil(lavatropfen(g.uniform(0.026, 0.048), ('#ff9a24', '#ff6a14')[i % 2]).t(*p), p, Motion('tropfen', bob=(p[1] - 0.12) / 2, bob_c=7 + i % 4, smin=0.6, smax=1, ph=(i * 0.29 + 0.1) % 1))
    for i in range(je(voll=4, pc=3, q=2)): w = i * 1.7 + 0.4; p = (np.cos(w) * 0.21, 0.10, np.sin(w) * 0.21); a.teil(kugel(0.052, 12, 'lava', None).stoff('lava').t(*p), p, pulst(0.42, 7 + 2 * i, ph=i * 0.3))
    a.licht.append((0, 0.9, 0))


def _schlot(a, x, z, r, h, seed, feuer_=False):
    """Schlot aus übereinandergeflossener Kruste: Längswülste, Kragen am Mund, Glutrisse, Lavanasen."""
    g = g_(seed); ph = g.uniform(0, TAU, 5); rm = r * 0.50; prof = [(r, 0.0), (r * 0.86, h * 0.10), (r * 0.70, h * 0.32), (r * 0.58, h * 0.58), (rm, h * 0.80), (rm * 1.12, h * 0.90), (rm * 1.24, h * 0.965), (rm * 1.10, h), (rm * 0.86, h * 0.985), (rm * 0.78, h * 0.93)]; nt, nr = je(voll=(72, 84), pc=(22, 22), q=(12, 9), pcf=(7, 3), qf=(6, 3)); prof = [(r, 0.0), (r * 0.66, h * 0.36), (rm, h * 0.78), (rm * 1.16, h * 0.97)] if fern() else prof; kn = A_(np.cos(ph[0]), 0, np.sin(ph[0])) * 0.06 * h
    form = lambda t, u: 1 + (0.10 * np.sin(5 * t + ph[0] + 2.0 * u) + 0.07 * np.sin(9 * t + ph[1] - 3 * u) + (0.085 * np.abs(np.sin(u * h * 6.5 + 1.1 * np.sin(3 * t + ph[2]) + 0.5 * np.sin(7 * t))) if S.art in ('voll', 'pc') else 0)) * np.clip(1.25 - u, 0.35, 1); bi = lambda y: np.stack([kn[0] * np.sin(y / h * 2.6), 0 * y, kn[2] * np.sin(y / h * 2.6)], 1)
    k = rund(prof, nt, nr, 'kruste', 0.30, form=form, rau=0 if fern() else 0.055 * r, rf=3.2 / r, seed=seed, glatt=1 if fern() else 4, bieg=bi, col=lambda P, N, w: rampe(('#2c2226', '#54464c', '#82727a', '#a8969a'), np.clip(0.18 + 0.55 * P[:, 1] / h + 0.25 * N[:, 1] + 0.16 * rauschen(P, 3, seed, 2), 0, 1)), glutrand=lambda P: 0.95 * np.clip((P[:, 1] / h - 0.88) / 0.12, 0, 1) ** 2 * (0.45 + 0.55 * np.clip(rauschen(P, 5 / r, seed + 4, 2) + 0.5, 0, 1))); ys = np.linspace(0, h * 0.95, 9); Ax = bi(ys) + np.stack([0 * ys, ys, 0 * ys], 1); q = k
    if not fern(): q = q + auf_achse(k, Ax, lambda t: r, [(0.03, 0.62, 40 + 30 * seed, 45), (0.25, 0.97, 165 + 30 * seed, -40), (0.02, 0.50, 285 + 30 * seed, 35), (0.35, 0.90, 95 + 30 * seed, 30), (0.45, 0.80, 330 + 30 * seed, -25)][:je(voll=5, pc=5, q=3)], 0.090 * (r / 0.55) ** 0.5, seed)
    oben = bi(np.array([h]))[0]; y1 = h * 0.955; q = q + (lavaspiegel(rm * 0.92, 12, 0.015, seed, y1) if nah() else dreh([(rm * 1.18, y1 + 0.015 * h), (0, y1 + 0.05 * h)], 10 / S.q, 'lava', None).stoff('lava')).t(oben[0], 0, oben[2])
    if nah():   # Lavanasen über den Rand
        for i in range(je(voll=6, pc=5, q=3)): w = np.degrees(ph[3]) + i * 67; l = g.uniform(0.14, 0.36); q = q + auf_achse(k, Ax, lambda t: r, [(1.0, 1.0 - l, w, 8)], 0.13 * (r / 0.55) ** 0.5, seed + i, 0.016)
    a += q.t(x, 0, z); return (x + oben[0], y1, z + oben[2]), rm


@modell('Schlot', 'Drei Glutschlote', G, stufen=2, ao=0.55, note='Drei Schlote aus geflossener Kruste mit Glutrissen und Lavanasen; aus dem hohen lodert Feuer, in den kleinen werfen sich Lavablasen auf.')
def schlot(a):
    (x, y, z), rm = _schlot(a, 0.0, -0.06, 0.72, 2.22, 3); B = [_schlot(a, 0.76, 0.62, 0.47, 1.06, 5), _schlot(a, 0.52, -0.72, 0.42, 0.92, 8), ]
    if not fern(): a += kranz(je(voll=12, pc=8, q=5), 0.70, (0.14, 0.12, 0.13), 9, 0, 0.12).t(0.1, 0, 0); a += buendel([(-0.52, 0.42, 0.17, 0.42), (-0.34, 0.66, 0.15, 0.27), (-0.68, 0.16, 0.14, 0.24)][:je(voll=3, pc=3, q=2)], 5)
    feuer(a, x, y + 0.02, z, 0.73, 0.21, 4, 6, takt=16)
    if nah():
        funken(a, x, y + 0.2, z, 1.2, 5, 0.012, 0.14, 7)
        for j, ((u, v, w), r) in enumerate(B):
            for i in range(je(voll=3, pc=2, q=1)): p = (u + np.cos(i * 2.2 + j) * r * 0.35 * (i > 0), v + 0.015, w + np.sin(i * 2.2 + j) * r * 0.35 * (i > 0)); a.teil(kugel(r * (0.42 - 0.09 * i), je(voll=20, pc=12, q=7) / max(S.q, 1e-6), 'lava', None).stoff('lava').t(*p), p, pulst(0.34, 6 + 2 * i + 3 * j, 1.4, ph=0.3 * i + 0.2 * j))
            funken(a, u, v + 0.05, w, 0.8, 3, 0.009, 0.08, 20 + j)


# ---------------------------------------------------------------- Verkohlte Bäume
def geaest(g, p, d, l, r, tiefe, maxt, heb=0.35, krumm=0.30):
    """Äste als Liste (Pfad, r0, r1, Tiefe, Nummer des Hauptasts); knorrig, zur Spitze dünner."""
    L = [np.asarray(p, float)]; d = norm(np.asarray(d, float)[None])[0]; k = 4 if tiefe < 2 else 3; out = []
    for i in range(k): d = norm((d + g.normal(0, krumm, 3) + [0, heb * 0.45, 0])[None])[0]; L.append(L[-1] + d * l / k)
    out.append((np.array(L), r, r * 0.42 if tiefe < maxt else r * 0.12, tiefe))
    if tiefe < maxt:
        for i, t in enumerate((0.50, 0.76, 1.0) if tiefe < 2 else (0.55, 1.0)):
            q = bei(L, t); u = norm((bei(L, min(1, t + 0.04)) - bei(L, max(0, t - 0.08)))[None])[0]; s = norm(np.cross(u, g.normal(0, 1, 3))[None])[0]; w = g.uniform(0.55, 0.95) if t < 1 else g.uniform(0.1, 0.4); out += geaest(g, q - u * r * 0.2, u * np.cos(w) + s * np.sin(w), l * g.uniform(0.50, 0.68), r * (0.42 if t >= 1 else 0.40), tiefe + 1, maxt, heb, krumm)
    return out


KOHLE = '#8a7c7a'
def _ast(L, r0, r1, n, c=KOHLE, seed=1, seg=5): m = stamm(L, np.linspace(r0, r1, len(L)), n, 'eiche', c, rille=0.07 if S.art == 'voll' else 0, seg=seg, zu=False, seed=seed, mat='atlas', dunkel=1.0, skal=max(1.0, sk('eiche', 0.24))); return m


def _baum(a, g, St, R, haupt, seed, wurzeln, maxt=4, risse=()):
    """Stamm mit Wurzeln und Rissen, dazu Hauptäste (Punkt, Richtung, Länge, Radius), die je für sich schwanken."""
    m = stamm(St, R, je(voll=30, pc=20, q=18), 'eiche', KOHLE, wurzel=0.55, wh=0.30, lappen=5, rille=0.075, dreh_=1.2, seed=seed, seg=9, skal=sk('eiche', 0.40), mat='atlas', dunkel=0.75, zu=False); W = M()
    for i, (w, l, r) in enumerate(wurzeln if not fern() else wurzeln[:3]): w = np.radians(w); e = lambda q, y, dw=0.0: (St[0][0] + np.cos(w + dw) * q, y, St[0][2] + np.sin(w + dw) * q); W = W + _ast([e(R[0] * 0.55, 0.30), e(R[0] * 1.15, 0.10), e(R[0] + l * 0.5, 0.045, 0.25), e(R[0] + l, -0.05, 0.15)], r, r * 0.25, je(voll=12, pc=9, q=9), KOHLE, 60 + i)
    a += m + W; lim = je(voll=maxt, pc=maxt, q=maxt - 1, pcf=2, qf=2); Ax = spline(np.asarray(St, float), 5); sr = lambda t: float(np.interp(t, np.linspace(0, 1, len(R)), R)) * 1.6
    if risse: a += auf_achse(m, Ax, sr, risse if not fern() else risse[:2], 0.080 if not fern() else 0.12, seed, 0.010, 0.08)
    alle = [geaest(g, p, d, l, r, 1, maxt) for p, d, l, r in haupt]
    for j, (p, d, l, r) in enumerate(haupt):
        T = alle[j]; o = M(); gl = M()
        for i, (L, r0, r1, t) in enumerate(T):
            if t > lim: continue
            o = o + _ast(L, r0, max(r1, 0.004), je(voll={1: 16, 2: 11, 3: 8, 4: 6}.get(t, 5), pc={1: 12, 2: 8, 3: 5, 4: 3}.get(t, 3), q={1: 15, 2: 11}.get(t, 9), pcf=12, qf=12), KOHLE, seed + i, 5 if t < 3 else 4 if t < 4 else 3)
            if t == lim or t == maxt:   # Zweigspitzen glimmen
                q = norm((L[-1] - L[-2])[None])[0]
                if nah(): gl = gl + kristall(0.013 + 0.010 * g.uniform(), 0.085, 4 if S.art != 'voll' else 6, 'gluehen', ('#ff7a1c', '#ffb040', '#ff5210')[i % 3]).mat(_richt(q)).t(*(L[-1] + q * 0.02))
        if nah() and S.art != 'q' or S.art == 'q' and j < 2:
            L, r0, r1, _ = T[0]; B = spline(L, 4); hm = _ast(L, r0, r1, je(voll=16, pc=13, q=15), KOHLE, seed); gl = gl + auf_achse(o, B, lambda t: r0 * 1.5, [(0.02, 0.85, 40 + 80 * j, 120)], 0.034, seed + j, 0.007, 0.07) if abs(norm((L[-1] - L[0])[None])[0][1]) > 0.55 else gl + _oben_ader(o, B, 0.032, seed + j)
        if fern(): a += o
        else: a.teil(o + gl, p, Motion('starr', osc=0.9, osc_c=2 + j % 3, axis=(np.cos(j * 2.1), 0, np.sin(j * 2.1)), ph=0.23 * j))
    if nah(): a += kranz(je(voll=9, pc=6, q=3), R[0] * 1.9, (0.08, 0.065, 0.07), seed + 2, 0, 0.22)


def _richt(q): x = norm(np.cross(q, [0.3, 0.1, 1.0])[None])[0]; return np.stack([x, q, np.cross(x, q)], 1)
def _oben_ader(m, B, b, seed):
    """Glutader auf der Oberseite eines waagrechten Asts."""
    n = max(4, int(len(B) * je(voll=2, pc=1, q=0.6))); P = np.stack([np.interp(np.linspace(0.05, 0.9, n), np.linspace(0, 1, len(B)), B[:, i]) for i in range(3)], 1); g = g_(seed); P = P + np.stack([g.normal(0, 0.012, n), 0 * P[:, 0], g.normal(0, 0.012, n)], 1); ok, Q, N = treffer(m, P + [0, 0.5, 0], np.tile([0, -1.0, 0], (n, 1))); ok &= np.linalg.norm(Q - P, axis=1) < 0.16; return glutader(Q[ok], b, norm(N[ok] + [0, 0.4, 0]), 0.007, seed=seed) if ok.sum() > 3 else M()


@modell('Glutbaum1', 'Glutbaum, ausladend', G, ersetzt=None, stufen=2, ao=0.6, note='Verkohlter, gedrehter Baum, 3,9 m hoch: In den Rissen der Rinde glüht es, die Zweigspitzen glimmen, Funken steigen; die Äste schwanken einzeln.')
def glutbaum1(a):
    g = g_(81); St = [(0, -0.05, 0), (0.06, 0.45, 0.03), (-0.05, 1.00, -0.04), (0.08, 1.55, 0.05), (0.02, 1.95, 0.0)]; _baum(a, g, St, [0.27, 0.20, 0.165, 0.15, 0.125], [((0.03, 1.88, 0.0), (0.15, 1, 0.1), 1.05, 0.105), ((0.02, 1.62, 0.03), (0.9, 0.75, 0.3), 1.05, 0.090), ((0.0, 1.42, 0.0), (-0.9, 0.7, 0.35), 1.00, 0.085), ((0.02, 1.78, 0.0), (-0.3, 0.8, -0.9), 0.95, 0.080), ((-0.02, 1.20, 0.02), (0.2, 0.55, 0.95), 0.70, 0.062)], 5, [(10, 0.62, 0.105), (85, 0.50, 0.090), (150, 0.66, 0.100), (225, 0.52, 0.095), (300, 0.60, 0.10)], 4, [(0.02, 0.60, 70, 90), (0.10, 0.95, 200, 120), (0.02, 0.52, 320, 70), (0.45, 0.98, 20, -90), (0.05, 0.42, 130, -60), (0.30, 0.80, 270, 80)])
    if nah(): funken(a, 0, 1.6, 0, 2.2, 7, 0.013, 0.7, 12, 4)
    a.licht.append((0, 1.2, 0))


@modell('Glutbaum2', 'Glutbaum, geborsten', G, ersetzt=None, stufen=2, ao=0.6, note='Vom Blitz gespaltener Stamm, 3,2 m hoch; im hohlen Kern steht noch die Glut und flackert, drei Äste sind geblieben.')
def glutbaum2(a):
    g = g_(97); St = [(0, -0.05, 0), (-0.08, 0.50, 0.02), (0.02, 1.02, 0.05), (0.20, 1.50, 0.02), (0.32, 1.88, -0.04)]; _baum(a, g, St, [0.31, 0.235, 0.20, 0.155, 0.10], [((0.30, 1.80, -0.03), (0.75, 0.9, -0.1), 0.98, 0.092), ((0.14, 1.36, 0.03), (-0.75, 0.85, 0.5), 0.92, 0.084), ((0.06, 1.16, 0.03), (0.35, 0.5, -0.95), 0.72, 0.066)], 9, [(30, 0.66, 0.115), (105, 0.52, 0.10), (185, 0.70, 0.105), (260, 0.50, 0.09), (325, 0.55, 0.10)], 4, [(0.02, 0.55, 150, -80), (0.12, 0.85, 270, 60), (0.55, 0.98, 60, 80), (0.02, 0.48, 30, 50), (0.20, 0.70, 350, -50)])
    # Bruchstelle: Splitterkranz um den abgerissenen zweiten Stamm, darin offene Glut
    c = A_(-0.10, 1.00, 0.10); d = norm(A_(-0.45, 0.80, 0.30)[None])[0]
    if nah():
        a += _ast([c - d * 0.16, c + d * 0.05, c + d * 0.26, c + d * 0.40], 0.165, 0.150, je(voll=22, pc=16, q=22), KOHLE, 7); X = _richt(d)
        for i in range(je(voll=14, pc=10, q=6)): w = i * TAU / je(voll=14, pc=10, q=6); u = X[:, 0] * np.cos(w) + X[:, 2] * np.sin(w); p = c + d * 0.37 + u * 0.135; a += zacke(p - d * 0.05, p + d * g.uniform(0.14, 0.42) + u * g.uniform(-0.02, 0.07), 0.042, 4, 50 + i, KOHLE, 'eiche', 'atlas', eben=S.art != 'voll', knick=0.2)
        p = c + d * 0.36; a.teil(kugel(0.125, je(voll=22, pc=12, q=8) / max(S.q, 1e-6), 'lava', None).stoff('lava').t(*p), p, pulst(0.07, 9)); feuer(a, *(p + d * 0.02), 0.44, 0.10, 3, 14, kern=S.art != 'q', takt=17); funken(a, *(p + d * 0.1), 1.8, 7, 0.012, 0.12, 15, 4)
    else: a += _ast([c - d * 0.16, c + d * 0.2, c + d * 0.55], 0.16, 0.05, 14, KOHLE, 7)
    if S.art in ('voll', 'pc'): a += _ast([(-0.42, 0.075, 0.42), (-0.62, 0.085, 0.70), (-0.60, 0.075, 0.98), (-0.72, 0.09, 1.16)], 0.085, 0.05, 11, KOHLE, 8)
    a.licht.append(tuple(c + d * 0.5))


# ---------------------------------------------------------------- Glutpilze
def _pilz(a, x, z, h, R, neig, w, seed, flach=0.55):
    """Pilz: gekrümmter Stiel mit Ring, Hut mit Schollenhaut und Glutwarzen, darunter leuchtende Lamellen."""
    g = g_(seed); w = np.radians(w); K = A_(np.cos(w) * neig, 0, np.sin(w) * neig); St = [(x, -0.01, z), (x + K[0] * 0.2, h * 0.35, z + K[2] * 0.2), (x + K[0] * 0.75, h * 0.70, z + K[2] * 0.75), (x + K[0], h, z + K[2])]; c = A_(*St[-1]); r = R * 0.16
    m = stamm(St, [r * 1.5, r * 0.95, r * 0.85, r * 1.05], je(voll=20, pc=11, q=14), 'knochen', '#b88a78', rille=0.05, seg=4, zu=False, mat='atlas', dunkel=0.35, seed=seed, skal=sk('knochen', 0.10)); Rm = rot3(K * 2.2); H = R * flach; pr = [(R * 0.30, -H * 0.10), (R * 0.75, -H * 0.16), (R * 0.985, -H * 0.10), (R, 0.0), (R * 0.93, H * 0.30), (R * 0.70, H * 0.68), (R * 0.36, H * 0.93), (0, H)]
    hut = rund(pr, je(voll=48, pc=16, q=10, pcf=7, qf=6), je(voll=26, pc=7, q=5, pcf=4, qf=3), 'kruste', max(0.08, R * 0.55), form=lambda t, u: 1 + 0.035 * np.sin(3 * t + seed) + 0.025 * np.sin(7 * t + 2 * seed), rau=R * 0.035, rf=7 / R * 0.5, seed=seed, col=lambda P, N, q: rampe(('#ff7a28', '#7a1a16', '#3c1016', '#7a2622', '#d0582c'), np.clip(P[:, 1] / H * 0.80 + 0.17 + 0.10 * rauschen(P, 9, seed, 2), 0, 1)))
    if nah():
        for i in range(je(voll=16, pc=10, q=4)): v = i * 2.4; q = 0.90 * ((i + 0.6) / 16) ** 0.5 if S.art == 'voll' else 0.88 * ((i + 0.6) / je(voll=16, pc=10, q=4)) ** 0.5; y = H * np.sqrt(max(0, 1 - q ** 2)) * 0.985; hut = hut + kugel(R * g.uniform(0.045, 0.085), je(voll=10, pc=5, q=4) / max(S.q, 1e-6), 'weiss', ('#ffa838', '#ff7420', '#ffd070')[i % 3]).s_(1, 0.55, 1).stoff('gluehen').r(np.degrees(q) * np.sin(v), 0, -np.degrees(q) * np.cos(v)).t(np.cos(v) * q * R, y, np.sin(v) * q * R)
    m = m + hut.mat(Rm).t(*c)
    if nah(): m = m + dreh([(r * 0.8, 0.02), (r * 1.75, -0.012 - R * 0.05), (r * 1.6, -0.018 - R * 0.05), (r * 0.8, 0.0)], je(voll=22, pc=12, q=7) / max(S.q, 1e-6), 'blatt', '#d89a78', laengs=False).mat(Rm).t(*(A_(*St[2]) * 0.75 + c * 0.25 - [0, R * 0.05, 0]))
    a += m
    if fern(): return
    nl = je(voll=44, pc=20, q=10); v = np.arange(nl) * TAU / nl; D = np.stack([np.cos(v), 0 * v, np.sin(v)], 1); ri, ra = r * 0.95, R * 0.955; y0, y1 = -H * 0.02, -H * 0.12; tief = R * 0.20; P = np.stack([D * ri + [0, y0, 0], D * ra + [0, y1 + H * 0.03, 0], D * (ra * 0.80) + [0, y1 - tief * 0.55, 0], D * (ri * 1.4) + [0, y0 - tief, 0]], 1); F = (np.array([[0, 1, 2], [0, 2, 3]])[None] + np.arange(nl)[:, None, None] * 4).reshape(-1, 3); Q = P.reshape(-1, 3); T = np.repeat(np.stack([-np.sin(v), 0 * v, np.cos(v)], 1), 4, 0); C = np.tile(np.stack([lin('#ff5a14'), lin('#c82a08'), lin('#ff8a28'), lin('#ffd070')]), (nl, 1)); l = netz(Q, T, 0 * Q[:, :2], F, C, 'gluehen'); l2 = netz(Q, -T, 0 * Q[:, :2], F[:, ::-1], C, 'gluehen'); a.teil((l + l2).mat(Rm).t(*c), c, pulst(0.035, 3 + seed % 3, 2.4, ph=0.21 * seed))


def rot3(k):
    """Kippung in Richtung k (waagrecht), Winkel = Länge von k."""
    w = np.linalg.norm(k); return np.eye(3) if w < 1e-6 else (lambda u, c, s: c * np.eye(3) + s * np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]]) + (1 - c) * np.outer(u, u))(np.cross([0, 1.0, 0], k / w), np.cos(w), np.sin(w))


@modell('Glutpilz', 'Glutpilze', G, ersetzt=None, stufen=2, ao=0.22, note='Pilzgruppe mit rissigen Hüten und Glutwarzen; die Lamellen darunter leuchten und pulsieren, Sporen steigen auf.')
def glutpilz(a):
    L = [(0.02, -0.04, 0.545, 0.275, 0.07, 200, 3, 0.55), (0.27, 0.18, 0.335, 0.185, 0.07, 40, 4, 0.60), (-0.27, 0.17, 0.255, 0.165, 0.06, 140, 5, 0.62), (0.14, -0.34, 0.225, 0.125, 0.05, 290, 6, 0.75), (-0.24, -0.25, 0.375, 0.150, 0.08, 235, 7, 0.70), (0.02, 0.40, 0.130, 0.085, 0.03, 90, 8, 0.85), (0.44, -0.10, 0.115, 0.075, 0.03, 0, 9, 0.9)]
    for q in L[:je(voll=7, pc=7, q=5, pcf=5, qf=4)]: _pilz(a, *q)
    if nah(): a += grob(kranz, je(voll=12, pc=7, q=4), 0.42, (0.07, 0.05, 0.06), 6, 0, 0.3); funken(a, 0, 0.36, 0, 0.75, 6, 0.007, 0.30, 4, 3)
    if S.art in ('voll', 'pc'): q = je(voll=36, pc=16); T, R = np.meshgrid(np.linspace(0, TAU, q + 1), np.linspace(0, 1, q // 3 + 1), indexing='ij'); P = np.stack([np.cos(T) * R * 0.52, 0 * R, np.sin(T) * R * 0.50], -1); P[..., 1] = -0.02 + 0.055 * (1 - R ** 2) + 0.012 * rauschen(P.reshape(-1, 3), 14, 3, 2).reshape(R.shape); a += haut(P, 'erde', 0.20, '#6a5650', hoch=True)
    a.licht.append((0, 0.45, 0))


# ---------------------------------------------------------------- Aschefarn
@modell('Aschefarn', 'Aschefarn', G, ersetzt=None, stufen=2, ao=0.12, note='Farn aus Asche: graue Fiedern mit glimmenden Spitzen, eingerollte junge Wedel mit Glutkern; wiegt sich im Luftzug.')
def aschefarn(a):
    if fern():
        for L, br, dw in (([(0.01, 0), (0.12, 0.31), (0.33, 0.44), (0.49, 0.31)], 0.20, 0), ([(0.01, 0), (0.08, 0.36), (0.22, 0.50), (0.34, 0.42)], 0.17, 0.5))[:je(voll=2, qf=2)]: a += wedel(np.arange(5) * TAU / 5 + dw, L, br, ('#5c5254', '#958a88', '#c8a898', '#ff6a18'), 3, 2, lambda t: np.sin(np.pi * np.clip(t * 0.9 + 0.05, 0, 1)) ** 0.7, 0.3, 'blatt', 'gras', 1.0, 5, beid=False)
        return
    g = g_(55); n = je(voll=13, pc=11, q=8, pcf=6, qf=5); m = [M(), M(), M()]
    for i in range(n):
        w = i * TAU / n + g.uniform(-0.18, 0.18); l = g.uniform(0.86, 1.06) * (0.52 if i % 3 else 0.44); ho = g.uniform(0.74, 1.0) * (0.5 if i % 3 == 0 else 0.40); d = A_(np.cos(w), 0, np.sin(w)); s = A_(-np.sin(w), 0, np.cos(w)); Q = spline([d * 0.015, d * l * 0.22 + [0, ho * 0.62, 0], d * l * 0.62 + [0, ho * 0.97, 0], d * l * 0.95 + [0, ho * 0.68, 0]], 8); o = M()
        k = je(voll=22, pc=13, q=8, pcf=4, qf=3); t = np.linspace(0.16, 0.985, k); P = np.stack([np.interp(t, np.linspace(0, 1, len(Q)), Q[:, j]) for j in range(3)], 1); T = norm(np.stack([np.interp(t, np.linspace(0, 1, len(Q)), np.gradient(Q[:, j])) for j in range(3)], 1)); O = norm(np.cross(T, np.broadcast_to(s, T.shape))); O = np.where(O[:, 1:2] < 0, -O, O); fl = 0.150 * np.sin(np.pi * np.clip(t * 0.80 + 0.17, 0, 1)) ** 0.9 * (1 - t ** 4) + 0.012
        for z in (-1, 1):
            C = rampe(('#5c5254', '#958a88', '#c8bcb4'), np.clip(0.25 + 0.6 * t + g.uniform(-0.12, 0.12, k), 0, 1)); b = blaetter(P, T * 0.55 + s * z + O * 0.12, O, fl, fl * 0.42 * je(voll=1, pc=1.35, q=2.1, pcf=3.4, qf=4), C, 'spitz', je(voll=3, pc=1, q=0, pcf=0, qf=0), 'blatt', 'gras', 0.5, g, 0.14, 0.25, verl=(0.80, 1.0)); q = np.clip((np.tile(vorlage('spitz', je(voll=3, pc=1, q=0, pcf=0, qf=0), 0.14, 0.25)[0][:, 0], k) - 0.42) / 0.50, 0, 1)[:, None] ** 1.2 * (0.35 + 0.65 * np.repeat(t, len(b.P) // k)[:, None]) * je(voll=1, q=0.62); b.C = np.clip(b.C * (1 - q) + lin('#ff5a08') * 1.3 * q, 0, 1); o = o + b
        if not fern(): r = rohr(Q, lambda x: 0.0072 * (1 - x) + 0.0014, je(voll=6, pc=4, q=3) / max(S.q, 1e-6), 'eiche', '#6a5a58', zu=False); o = o + r.stoff('gras')
        m[i % 3] = m[i % 3] + o
    for i, o in enumerate(m): a.wiege(o, (0, 0, 0), 2.6, 3 + i, axis=(np.cos(i * 2.1), 0, np.sin(i * 2.1)), ph=0.3 * i)
    if nah():
        for i in range(je(voll=4, pc=3, q=2)):   # eingerollte Triebe
            w = 0.9 + i * 1.9; d = A_(np.cos(w), 0, np.sin(w)); h = 0.20 + 0.05 * (i % 2); q = np.linspace(0, 1, je(voll=34, pc=16, q=9)); wi = q * 2.3 * TAU; rr = 0.036 * (1 - 0.80 * q); ce = d * 0.10 + [0, h, 0]; K = ce + d[None] * (np.cos(np.pi - wi) * rr)[:, None] + A_(0, 1, 0)[None] * (np.sin(np.pi - wi) * rr)[:, None]; A = np.vstack([[d * 0.01, d * 0.045 + [0, h * 0.5, 0]], K]); r = rohr(A, lambda x: 0.0085 * (1 - 0.6 * x), je(voll=8, pc=5, q=3) / max(S.q, 1e-6), 'eiche', '#7a6a66', zu=False); k = np.clip(1 - np.linalg.norm(r.P - ce, axis=1) / 0.035, 0, 1)[:, None]; r.C = r.C * (1 - k) + lin('#ff6a18') * k; a.teil(r + kugel(0.009, je(voll=10, pc=6, q=4) / max(S.q, 1e-6), 'weiss', '#ffb040').stoff('gluehen').t(*ce), tuple(d * 0.01), pendelt(3.0, 4, (d[2], 0, -d[0]), ph=0.27 * i))
        a += kranz(je(voll=8, pc=5, q=0) or 1, 0.08, (0.035, 0.025, 0.03), 12); funken(a, 0, 0.3, 0, 0.55, je(voll=3, pc=3, q=2), 0.0055, 0.22, 21, 3)

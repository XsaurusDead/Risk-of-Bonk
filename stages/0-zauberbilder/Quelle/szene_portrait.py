"""Drei Bildnisse in Lebensgröße: Magier mit Eule, Zauberin mit Funkenstab, Alchemist mit dampfendem Tee. Kopf, Augen, Lider, Brauen und Arm sind eigene Teile; Blick, Blinzeln und Gruß rechnet zauberbilder.js."""
from dinge import *


def kopfform(haut, rot, d):
    """d: Maße (backe, kinn, nase, alter)."""
    t = Ton(.020); b, k, n, br = d['backe'], d['kinn'], d['nase'], d['breit']
    t.ei((0, .035, -.012), (.076 * br, .096, .090), haut).ei((0, -.040, .014), (.056 * br, .062, .066), haut)
    for s in (1, -1): t.ei((s * .040, -.012, .052), (.027 * b, .022 * b, .023), haut).ei((s * .082 * br, .000, -.006), (.010, .029, .019), haut, k=.010, dreh=(0, s * 18, 0))
    t.kap((-.014, .040, .078), (-.054, .037, .056), .0115, .009, haut, k=.018).kap((.014, .040, .078), (.054, .037, .056), .0115, .009, haut, k=.018)
    t.ei((0, -.092 * k, .056 + .008 * d.get('spitz', 0)), (.021, .017, .019), haut, k=.022 - .008 * d.get('spitz', 0)); ha_ = d.get('hals', 1); t.kap((0, -.05, -.02), (0, -.16, -.03), .044 * ha_, .050 * ha_, haut, k=.03)
    for s in (1, -1): t.ei((s * .0325, .0145, .096), (.0235, .0150, .0200), haut, k=.010, minus=True)
    t.kap((0, .026, .082), (0, -.012, .100 + .012 * n), .0085, .0115 * n ** .5, haut, k=.012).ei((0, -.017, .101 + .012 * n), (.0125 * n ** .5, .0105, .0115), haut, k=.008)
    for s in (1, -1): t.ei((s * .0115, -.019, .092 + .006 * n), (.0085, .0075, .0095), haut, k=.007); t.ei((s * .0062, -.0275, .101 + .006 * n), (.0032, .0030, .0040), '#6a3426', k=.004, minus=True); t.ei((s * .084 * br, .002, .008), (.006, .016, .010), haut, k=.006, minus=True)
    t.ei((0, -.050, .078), (.026, .013, .014), haut, k=.012)
    alt = d.get('alter', 0); m = t.netz(.0036, 30000, (lambda P: alt * .0011 * np.sin(P[..., 1] * 420 + 9 * np.abs(P[..., 0]) * 30) * np.exp(-((P[..., 1] - .072) / .018) ** 2) * (P[..., 2] > .03)) if alt else None)
    def f(P, N, C):
        g = lambda x, y, r: np.exp(-((np.abs(P[:, 0]) - x) ** 2 + (P[:, 1] - y) ** 2) / r ** 2) * (P[:, 2] > .02); C = mix(C, rot, .50 * g(.045, -.018, .024)); C = mix(C, rot, .60 * g(0, -.018, .015)); C = mix(C, rot, .45 * (np.abs(P[:, 0]) > .080)); C = mix(C, '#7a4a48', .12 * g(.033, .006, .022)); return C * (1 + .05 * rausch(P, 90, 3))[:, None]
    return faerbe(m, f)


def auge(iris, hell, r=.0190):
    def f(P, N): 
        n = P / r; w = np.degrees(np.arccos(np.clip(n[:, 2], -1, 1))); a = np.arctan2(n[:, 1], n[:, 0]); c = np.tile(lin('#fbf4ea'), (len(P), 1)); c = mix(c, '#e8a898', stufe(w, 40, 75) * .7); i = w < 33; c[i] = mix(iris, hell, np.clip(.5 + .35 * np.sin(a[i] * 23) + .3 * (w[i] < 20) - .5 * n[i, 1], 0, 1)); c[(w >= 29) & i] = lin('#1a1420'); c[w < 13.5] = lin('#07060a'); return c
    v = np.radians(je(np.r_[0, 6, 11, 13.4, 13.6, 18, 24, 28.9, 29.1, 32.9, 33.1, 40, 52, 66, 82, 100], np.r_[0, 9, 13.4, 13.6, 20, 28.9, 29.1, 32.9, 33.1, 50, 75, 100], np.r_[0, 13.4, 13.6, 28.9, 29.1, 33.1, 62, 95])); nu_ = je(41, 25, 15); u = np.linspace(0, TAU, nu_); U, W = np.meshgrid(u, v, indexing='ij'); P = np.stack([np.cos(U) * np.sin(W), np.sin(U) * np.sin(W), np.cos(W) + .03 * np.exp(-(W / .45) ** 2)], -1).reshape(-1, 3) * r; F = bau._gitter(nu_, len(v)); m = M(P, P / np.linalg.norm(P, axis=1, keepdims=True), None, f(P, None), np.full(len(P), 1.0), F)
    if (np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]) * m.N[F[:, 0]]).sum() < 0: m.F = F[:, ::-1]
    return m, kugel(.0032, (-.0062, .0072, .0175), '#ffffff', 8, 6) + kugel(.0014, (.0055, -.0045, .0184), '#ffffff', 6, 4)
def lid(haut, von, bis, r=.0208, wimper=None, unten=False):
    """Kugelschale um den Augenpunkt: Winkel um die x-Achse, 0 = geradeaus, positiv = oben."""
    def fn(u, v): p = np.radians(von + (bis - von) * v); q = np.radians((u * 2 - 1) * 82); rr = r + .0012 * np.exp(-(v / .10) ** 2); return np.stack([np.sin(q), np.cos(q) * np.sin(p + .10 * np.sin(q) ** 2 * (-1 if not unten else 1) * (1 - v)), np.cos(q) * np.cos(p)], -1) * rr[..., None]
    m = land(fn, 22, 10, lambda P, N: mix(haut, '#a8604c', np.clip(1.2 - np.linalg.norm(P - fn(np.array(.5), np.array(0.)), axis=1) / .02, 0, .35)), (0, .3, 1)); m.N = np.where((m.N * m.P).sum(1)[:, None] < 0, -m.N, m.N); F = m.F; fnn = np.cross(m.P[F[:, 1]] - m.P[F[:, 0]], m.P[F[:, 2]] - m.P[F[:, 0]]); m.F = np.where(((fnn * m.P[F[:, 0]]).sum(1) < 0)[:, None], F[:, ::-1], F)
    if wimper:
        u = np.linspace(.04, .96, 21); k = fn(u, 0 * u); m += rohr(k * 1.01, .0011, 5, c=wimper)
        for i in range(2, 19) if L.stufe == 'voll' else (range(3, 19, 3) if L.stufe == 'pc' else ()): d = k[i] / np.linalg.norm(k[i]); m += rohr([k[i], k[i] + d * .004 + V((u[i] - .5) * .004, .0010 if not unten else -.002, 0), k[i] + d * (.0065 if not unten else .003) + V((u[i] - .5) * .010, .0042 if not unten else -.003, 0)], lambda t: .0006 * (1 - t) + .0001, 4, c=wimper)
    return m
def straehne(pts, r, farbe, m=6, flach_=.6): return rohr(spline(pts, 6), lambda t: r * (.55 + .45 * min(1, t * 6)) * (1 - t) ** .55 + .0003, m, c=farbe)


def figur(s, K, haut='#efc09a', rot='#d8705a', iris=('#2a6fb0', '#8fd0ff'), mass=None, brauen='#e8e4e0', wimper='#4a3a34', braue_dick=1.0, lippe='#b85a4c'):
    """Kopf am Punkt K (Augenhöhe etwa K + 0,014). Gibt eine Funktion kopf(netz) zum Anheften."""
    mass = dict(backe=1, kinn=1, nase=1, breit=1, alter=0) | (mass or {}); T = s.teil('Kopf', K + V(0, -.10, -.02), [('s', 1, .0016, .24, 0), ('s', 5, .012, .09, .2)]); an = lambda m, **k: s.dazu(m.t(*K), T, **k); s.mild |= {T}
    an(kopfform(haut, rot, mass), w=2.6)
    for n, x in (('R', -.0325), ('L', .0325)):
        p = K + V(x, .0145, .0665); a, g = auge(*iris); A = s.teil('Auge' + n, p, [], T); s.dazu(a.t(*p), A, g=1.0, starr=True); s.dazu(g.t(*p), A, GLUT, w=3, starr=True); L = s.teil('Lid' + n, p, [], T); s.dazu(lid(haut, 27, 150, wimper=wimper).t(*p), L, w=2.4); U = s.teil('Unterlid' + n, p, [], T); s.mild |= {A, L, U}; s.dazu(lid(haut, -27, -120, wimper=wimper, unten=True).t(*p), U, w=1.6)
        B = s.teil('Braue' + n, K + V(x * 1.1, .044, .085), [], T); sg = np.sign(x); ub = np.linspace(0, 1, 9); b = rohr(np.stack([sg * (.012 + .047 * ub), .0420 + .0078 * np.sin(ub * 2.4) - .004 * ub, .0905 - .022 * ub ** 1.6], 1), lambda t: .0004 + .0034 * braue_dick ** .7 * np.sin(np.pi * np.clip(t * .92 + .08, 0, 1)) ** .7, 7, c=brauen)   # Grundform, darauf die Haare
        for i in range(je(24, 12, 7)): u = i / (je(24, 12, 7) - 1); bx = sg * (.013 + .044 * u); by = .0415 + .0075 * np.sin(u * 2.4) - .004 * u; bz = .0905 - .022 * u ** 1.6; b += straehne([(bx, by - .003, bz), (bx + sg * .006, by + .002 + .002 * (i % 3), bz + .003 * braue_dick), (bx + sg * .015 * (1 + .2 * (i % 2)), by + .0015 + .003 * (i % 3) * braue_dick, bz - .002)], .0021 * je(1, 1.5, 2.2) * braue_dick * (1 - .35 * u), mix(brauen, '#ffffff', V(.1 * (i % 3)))[0] ** .4545 if False else brauen, 5)
        s.dazu(streu(b, .2, 300).t(*K), B, w=1.6)
    MU = s.teil('Mund', K + V(0, -.050, .085), [('s', 6, .015, .11, 0)], T); u = np.linspace(-1, 1, 15); ob = np.stack([u * .0235, -.0475 + .0036 * np.exp(-((np.abs(u) - .28) / .25) ** 2) + .0025 * u ** 2, .0905 - .012 * u ** 2], 1); un = np.stack([u * .021, -.0545 + .0035 * u ** 2, .0895 - .011 * u ** 2], 1); l = rohr(ob, lambda t: .0009 + .0036 * np.sin(np.pi * t) ** .7, 8, c=lippe) + rohr(un, lambda t: .0009 + .0046 * np.sin(np.pi * t) ** .8, 8, c=lippe) + rohr((ob + un) / 2 + V(0, .0004, .0012), .0012, 5, c='#5a2420'); s.dazu(l.t(*K), MU, g=.45, w=1.6)
    return an, T


def hand(haut, seite=1):
    """Offene Hand, Handfläche nach +z, Finger nach +y, Handgelenk im Ursprung."""
    t = Ton(.007).ei((0, .045, 0), (.034, .042, .014), haut).kap((0, -.03, 0), (0, .02, 0), .021, .024, haut)
    for i, (x, l, a) in enumerate(((-.028, .055, -9), (-.010, .068, -3), (.009, .064, 3), (.026, .050, 10))): r = np.radians(a); d = V(np.sin(r), np.cos(r), 0); p = V(x * seite, .078 - .006 * abs(i - 1.3), 0); d[0] *= seite; t.kette([p, p + d * l * .42 + V(0, 0, .003), p + d * l * .75 + V(0, 0, .008), p + d * l + V(0, 0, .015)], [.0098, .0088, .0080, .0068], haut, .005)
    t.kette([(-.024 * seite, .020, .006), (-.050 * seite, .046, .014), (-.060 * seite, .072, .018)], [.013, .0105, .0085], haut, .008); return streu(t.netz(.0032, 9000), .05, 120)


def gewand(farbe, hell, saat, breit=1.0, tief=-.62, falten=.010):
    """Schultern und Brust mit Falten, Mitte des Halses im Ursprung."""
    t = Ton(.05); t.kap((-.135 * breit, -.075, -.03), (.135 * breit, -.075, -.03), .070, .070, farbe).ei((0, -.20, -.01), (.175 * breit, .20, .115), farbe).ei((0, -.45, -.01), (.185 * breit, .30, .13), farbe).kap((0, -.02, -.02), (0, -.08, -.02), .062, .10, farbe)
    for s in (1, -1): t.kap((s * .19 * breit, -.09, -.03), (s * .245 * breit, -.36, -.01), .064, .070, farbe).kap((s * .245 * breit, -.36, -.01), (s * .20 * breit, -.60, .05), .070, .075, farbe)
    def r(P): a = np.arctan2(P[..., 0], P[..., 2] + .06); return falten * (np.sin(a * 13 + 5 * P[..., 1] + 1.4 * np.sin(P[..., 1] * 14 + saat)) * stufe(-P[..., 1], .06, .30) + .5 * np.sin(P[..., 1] * 55 + np.abs(P[..., 0]) * 40) * stufe(np.abs(P[..., 0]), .13, .22))
    m = t.netz(.0082, 26000, r, rand=(V(-.40, tief, -.2), V(.40, .1, .22))); return faerbe(m, lambda P, N, C: mix(C * .72, hell, stufe(N[:, 2] * .5 + N[:, 1] * .5 + .3 * rausch(P, 40, saat), .1, 1.1) * .8))


def hut(farbe, hell, band, r=.098, h=.30, krempe=.090, knick=(.10, -.03), saat=0):
    """Spitzhut, Kopfband im Ursprung (Höhe Stirn), Spitze geknickt. Gibt Netz."""
    def weg(v): return V(knick[0], 0, 0) * (np.clip(v - .45, 0, 1) ** 1.7 * 2.2)[..., None] + V(0, 0, -.05) * v[..., None] ** 1.5 + V(0, 1, 0) * (h * (v - .30 * np.clip(v - .70, 0, 1) ** 1.5 * 3.0 * (knick[1] < 0)))[..., None]
    def kg(u, v): rr = r * (1 - v) ** .82 + .004; rr = rr * (1 + .05 * np.sin(v * 40 + 3 * np.sin(u * TAU)) * v * (1 - v) * 3 + .03 * np.sin(u * TAU * 3 + v * 9)); return np.stack([np.cos(u * TAU) * rr, 0 * u, np.sin(u * TAU) * rr * 1.08], -1) + weg(v)
    kf = lambda P, N: mix(farbe, hell, stufe(N[:, 1] * .3 + N[:, 2] * .4 + .5 * rausch(P, 30, saat), -.2, 1)); m = land(kg, 56, 40, kf, (0, 0, 0)); m.N = normalen(m.P, m.F, None); c = m.P - V(0, 0, 0); a = c * [1, 0, 1]
    if (m.N * a).sum() < 0: m.F = m.F[:, ::-1]; m.N = -m.N
    m.C = kf(m.P, m.N)
    def kr(u, v, d=0): rr = r + v * krempe; w = .020 * np.sin(u * TAU * 2 + 1.0 + saat) * v ** 1.4 + .012 * np.sin(u * TAU * 3 + saat) * v; return np.stack([np.cos(u * TAU) * rr, w - .030 * v ** 1.6 + d, np.sin(u * TAU) * rr * 1.05], -1)
    o = gitter(lambda u, v: kr(u, v, .003), 72, 10, kf); un = gitter(lambda u, v: kr(u, v, -.001), 72, 10, lambda P, N: np.tile(lin(farbe) * .55, (len(P), 1)))
    if o.N[:, 1].mean() < 0: o.F = o.F[:, ::-1]; o.N = -o.N
    if un.N[:, 1].mean() > 0: un.F = un.F[:, ::-1]; un.N = -un.N
    nr = je(72, 43, 24); a = np.linspace(0, TAU, nr + 1); ra = rohr(kr(a / TAU, np.ones(nr + 1), .001), .0034, je(7, 5, 4), geschlossen=True, c=band); bd = gitter(lambda u, v: np.stack([np.cos(u * TAU) * (r * (1 - v * .10) + .0035 + .002 * np.sin(v * np.pi)), .004 + v * .030, np.sin(u * TAU) * (r * (1 - v * .10) + .0035 + .002 * np.sin(v * np.pi)) * 1.08], -1), 60, 5, band)
    if (bd.N * bd.P * [1, 0, 1]).sum() < 0: bd.F = bd.F[:, ::-1]; bd.N = -bd.N
    return m + o + un, ra + bd, weg
def sternchen(p, n, r, farbe='#ffd76a', z=5): n = V(*n) / np.linalg.norm(n); x = np.cross([0, 1, 0], n); x /= max(1e-6, np.linalg.norm(x)); y = np.cross(n, x); q = platte(stern2d(z, r * .42, r), r * .2, 0, c=farbe, g=.8, woelb=r * .2, unten=False); return q.mat(np.stack([x, y, n], 1)).t(*(V(*p) + n * .0006))


def arm(s, K, haut, farbe, hell, borte, seite=1, eb=(.30, -.40, .02)):
    """Grüßender Arm: liegt unten außerhalb des Bildes, schwenkt beim Gruß herein."""
    E = K + V(eb[0] * seite, eb[1], eb[2]); s.licht['x'] = 0; A = s.teil('Arm', E, [('k', 1, 0, 0, [[0, 0, 0, 0, 0, 0, -2.85 * seite, 1]])]); d = V(-.03 * seite, .24, .02); q = Ton(.02).kette([(0, 0, 0), tuple(d * .5), tuple(d * .86)], [.055, .058, .070], farbe); m = q.netz(.0062, 7000, lambda P: .005 * np.sin(np.arctan2(P[..., 0], P[..., 2]) * 7 + P[..., 1] * 30)); m = faerbe(m, lambda P, N, C: mix(C * .7, hell, stufe(N[:, 2] + .3 * rausch(P, 40), -.3, 1)))
    # Oberarm von der Schulter zum Ellbogen, damit der Ärmel in Ruhe nicht frei neben dem Leib hängt
    sch = K + V((eb[0] - .125) * seite, eb[1] + .175, eb[2] - .02); q = Ton(.02).kette([(0, 0, 0), tuple((E - sch) * .55 + V(.012 * seite, 0, 0)), tuple(E - sch)], [.066, .064, .057], farbe); o_ = q.netz(.0062, 7000, lambda P: .005 * np.sin(P[..., 1] * 60 + P[..., 0] * 45)); s.dazu(faerbe(o_, lambda P, N, C: mix(C * .7, hell, stufe(N[:, 2] + .3 * rausch(P, 40), -.3, 1))).t(*sch), 0, w=1.2)
    a = np.linspace(0, TAU, 33); y = d * .95; m += rohr(np.stack([y[0] + np.cos(a) * .066, 0 * a + y[1], y[2] + np.sin(a) * .066], 1), .006, 8, geschlossen=True, c=borte, g=.6); s.dazu(m.t(*E), A, w=1.3); H = s.teil('Hand', E + d, [], A); s.dazu(hand(haut, seite).s_(1.02).r(-6, 0, 0).t(*(E + d + V(0, .035, 0))), H, w=1.8); s.dazu(rohr(np.stack([np.cos(a) * .0112, 0 * a, np.sin(a) * .0112], 1), .0022, 6, geschlossen=True, c='#f4c860', g=.9).t(*(E + d + V(.009 * seite, .035 + .098, .003))), H, w=1.4)
    return A


def haar_aussen(n, f, farben, saat=0, r=.006, **k):
    q = np.random.default_rng(saat); m = M(); n = max(6, round(n * je(1, .52, .24))); r = r * je(1, 1.4, 2.1)
    for i in range(n): m += straehne(f(i, n, q), r * q.uniform(.7, 1.3), farben[i % len(farben)], **k)
    return m
def ornament(s, K, m, **k): s.dazu(m.t(*K), 0, **k)


def baue_magier():
    s = Szene('Magier', 'Erzmagier Alwin', .85, 1.1, 1.15, sonne=[-.60, .50, .62], licht='#fff0d2', schatten='#3a3160', himmel='#7a6ac0', nebel='#1c1838', dunst=.25, rand=.6, art=2, hell=1.0); K = V(.02, .085, -.30); q = np.random.default_rng(5)
    himmel(s, [(-.8, '#241a30'), (0, '#4a3350'), (.6, '#2a2348')]); an, T = figur(s, K, '#eebc98', '#d86a55', ('#2f62b8', '#8cc8ff'), dict(nase=1.7, breit=1.02, alter=1, backe=1.08), '#f4f2f4', '#b8b0b0', 1.7)
    W = ['#fbfaff', '#dfe0ee', '#f4efe8', '#cfd2e6']
    def bart(i, n, r):
        a = (i / (n - 1) * 2 - 1); re = r.uniform(0, 1); x = np.sin(a * 1.45) * (.068 - .012 * re); y = -.030 - .066 * np.cos(a * 1.45) + .012 * re; z = .078 * np.cos(a * 1.15) - .004 + .018 * re; l = .34 * (1 - .55 * abs(a) ** 1.5) * r.uniform(.72, 1.05); w = r.uniform(-.018, .018); return [(x * .9, y + .014, z - .012), (x * 1.18, y - l * .22, z + .030 * (1 - abs(a))), (x * .95 + w, y - l * .55, z + .036 - .01 * abs(a)), (x * .55 - w * .6, y - l * .82, z + .034), (x * .25 + w, y - l, z + .030)]
    t = Ton(.03).kap((0, -.09, .045), (0, -.22, .075), .050, .040, '#c9cce0').kap((0, -.22, .075), (.004, -.36, .085), .038, .008, '#c9cce0').kap((-.055, -.05, .02), (0, -.11, .05), .020, .04, '#c9cce0').kap((.055, -.05, .02), (0, -.11, .05), .020, .04, '#c9cce0'); an(t.netz(.006, 5000), w=.8); an(haar_aussen(120, bart, W, 1, .0085, m=7), w=2.0)
    for sg in (1, -1): an(haar_aussen(16, lambda i, n, r: [(sg * .004, -.030 - .0006 * i, .104), (sg * (.022 + .0010 * i), -.036 - .0010 * i, .102), (sg * (.048 + .0016 * i), -.054 - .0022 * i, .078), (sg * (.066 + .001 * i), -.066 - .0022 * i + .010 * (i % 3), .062)], W, 3, .0058), w=1.8)
    an(haar_aussen(70, lambda i, n, r: (lambda a: [(np.sin(a) * .072, .060, -.012 + np.cos(a) * .070), (np.sin(a) * .098, .0, -.02 + np.cos(a) * .080), (np.sin(a) * .112 + r.uniform(-.01, .01), -.10, -.02 + np.cos(a) * .085), (np.sin(a) * .108 + r.uniform(-.02, .02), -.20 - r.uniform(0, .05), -.01 + np.cos(a) * .080)])((1 if i % 2 else -1) * (1.32 + (i // 2) / 35 * 1.75)), W, 4, .0095), w=1.5)
    m, bd, weg = hut('#2a3488', '#5f78e0', '#d8a83c', .100, .30, .092, (.12, -.03), 1); hm = lambda x: x.r(-9, 0, 3).t(0, .062, -.006); an(hm(m), w=2.0); an(hm(bd), art=FEST, g=.7, w=1.2, starr=True); an(hm(platte(recht2d(.040, .036, .006), .006, .002, c='#f4d070', g=.9).t(0, .019, .112)), g=.9); an(hm(stein(.011, .010, '#58e0ff', 8).t(0, .019, .117)), art=GLUT, p=.2, q=.3, w=2)
    st = M(); 
    for i in range(20): a = q.uniform(.2, np.pi - .2); v = q.uniform(.18, .80); r_ = .100 * (1 - v) ** .82 + .004; p = V(np.cos(a) * r_, 0, np.sin(a) * r_ * 1.08) + weg(np.array(v)); st += sternchen(p, (np.cos(a), .25, np.sin(a)), q.uniform(.005, .010), z=[5, 4, 5][i % 3])
    an(hm(st + rohr(spline([weg(np.array(.97)) + V(0, 0, 0), weg(np.array(1.)) + V(.018, -.012, .006), weg(np.array(1.)) + V(.022, -.040, .008)], 4), .0012, 5, c='#d8a83c') + kugel(.008, weg(np.array(1.)) + V(.022, -.046, .008), '#ffd76a', 10, 8)), g=.8, w=1.5)
    B = s.teil('Brust', K + V(0, -.45, 0), [('s', 6, .010, .24, 0), ('s', 1, .002, .24, 0)]); g = K + V(0, -.115, 0); s.dazu(gewand('#2c3a94', '#5a70da', 1).t(*g), B, w=1.8)
    # Kragen, Borten, Umhang, Kette mit Mondanhänger
    def kragen(u, v): b_ = (u * 2 - 1) * 2.5; a = np.pi + b_; r_ = .078 + .055 * v; return np.stack([np.sin(a) * r_ * 1.05, -.012 + .085 * v * (.30 + .70 * np.cos(b_ * .55) ** 2) - .02, -.03 + np.cos(a) * r_], -1)
    kr = zwei(gitter(kragen, 40, 7, lambda P, N: mix('#6a2338', '#c04a5e', stufe(P[:, 1], -.04, .06)))); s.dazu(kr.t(*g), B, w=1.4, starr=True); nk = je(40, 24, 14); s.dazu(rohr(kragen(np.linspace(0, 1, nk + 1), np.ones(nk + 1)), .0040, je(7, 5, 4), c='#e8bc50', g=.8).t(*g), B, w=1.4, starr=True)
    u = np.linspace(0, 1, 26); 
    for sg in (1, -1): p = np.stack([sg * (.085 - .040 * u + .010 * np.sin(u * 9)), -.055 - .50 * u, .078 + .075 * np.sin(np.clip(u * 1.6, 0, 1) * np.pi / 2)], 1); s.dazu((rohr(p, .0065, 8, c='#e8bc50', g=.8) + rohr(p + V(sg * .016, 0, -.004), .0026, 6, c='#e8bc50', g=.8) + sum(sternchen(p[i] + V(sg * .030, 0, -.004), (sg * .3, .1, 1), .0075) for i in range(2, 25, 3))).t(*g), B, w=1.3)
    for i in range(44): a = (i / 43 * 2 - 1) * 1.35; p = V(np.sin(a) * .112, -.050 - .115 * np.cos(a), .070 + .050 * np.cos(a)); s.dazu(kugel(.0052, p, ['#f4cf70', '#e8a83c'][i % 2], 9, 6).t(*g), B, g=.9, w=.8)
    p = g + V(0, -.190, .126); s.dazu(platte(mond2d(.030, .5, 18), .007, .002, c='#f6d880', g=.9).r(0, 0, 90).t(*p), B, w=1.4); s.dazu(stein(.010, .010, '#8fe8ff', 8).t(*(p + V(0, -.004, .004))), B, GLUT, .6, .5, w=2)
    arm(s, K, '#eebc98', '#2c3a94', '#5a70da', '#e8bc50', -1); s.licht['gruss'] = [0, 0, -2.85]
    # Eule auf der Schulter: dreht den Kopf, putzt sich, blinzelt
    E = K + V(.205, -.080, -.020); EU = s.teil('Eule', E, [('s', 6, .015, .33, .4), ('s', 5, .02, .13, .1)]); t = Ton(.016).ei((0, .0, 0), (.046, .062, .042), '#8a5f3c').ei((0, -.012, .022), (.034, .048, .026), '#f2e2c4').kap((0, -.05, -.02), (0, -.105, -.045), .022, .012, '#6a4528'); m = streu(t.netz(.0036, 7000, lambda P: .0014 * np.sin(P[..., 1] * 420 + 3 * np.sin(P[..., 0] * 190))), .22, 90); 
    for i in range(6):
        for j in range(5): x, y = (j - 2 + .5 * (i % 2)) * .012, .030 - i * .013; m += platte(np.array([[-.0035, .004], [0, -.005], [.0035, .004]]), .0012, 0, c='#a8744a').t(x, y, .046 - abs(x) * .35 - abs(y + .012) * .10)
    for sg in (1, -1):
        for j in range(8): m += zwei(gitter(lambda u, v: np.stack([sg * (.040 + .010 * np.sin(v * 3)) + (u - .5) * .004, .034 - .010 * j * .6 - v * (.055 + .004 * j), .024 - .008 * j + (u - .5) * .016 - .03 * v], -1), 3, 6, lambda P, N: mix('#5a3a22', '#b8875a', .5 + .5 * np.sin(P[:, 1] * 260))))
        for j in (-1, 0, 1): m += rohr([(sg * .016 + j * .006, -.058, .018), (sg * .016 + j * .008, -.063, .032), (sg * .016 + j * .008, -.072, .036)], .0028, 6, c='#e8b050')
    s.dazu(m.t(*E), EU, w=1.6); EP = E + V(0, .058, .006); KK = [[0, 0, 0, 0, 0, 0, 0, 1], [1.4, 0, 0, 0, 0, 0, 0, 1], [1.8, 0, 0, 0, 0, .9, 0, 1], [3.4, 0, 0, 0, 0, .9, .25, 1], [3.8, 0, 0, 0, 0, -.6, 0, 1], [5.2, 0, 0, 0, 0, -.6, -.2, 1], [5.8, 0, -.012, .008, 1.0, -.7, .3, 1], [6.1, 0, -.018, .008, 1.2, -.7, .3, 1], [6.4, 0, -.012, .008, 1.0, -.7, .3, 1], [6.7, 0, -.018, .008, 1.2, -.7, .3, 1], [7.0, 0, -.012, .008, 1.0, -.7, .3, 1], [7.6, 0, 0, 0, 0, 0, 0, 1], [12, 0, 0, 0, 0, 0, 0, 1]]; EK = s.teil('Eulenkopf', EP, [('k', 12, 0, 1, KK)], EU)
    t = Ton(.012).ei((0, .022, 0), (.044, .037, .038), '#8a5f3c'); [t.ei((sg * .018, .022, .026), (.020, .020, .012), '#f6ead2').kap((sg * .022, .044, .008), (sg * .036, .068, .004), .010, .002, '#6a4528') for sg in (1, -1)]; h = streu(t.netz(.0032, 6000), .15, 120) + rohr([(0, .018, .038), (0, .012, .048), (0, .002, .048)], lambda u: .0052 * (1 - u) + .0008, 8, c='#e89a30')
    for sg in (1, -1): a = np.linspace(0, TAU, 25); h += rohr(np.stack([sg * .018 + np.cos(a) * .0165, .023 + np.sin(a) * .0165, .0375 - .004 * np.cos(a) * sg], 1), .0022, 6, geschlossen=True, c='#5a3a22')
    s.dazu(h.t(*EP), EK, w=1.8); s.dazu(sum(kugel((.0118, .0118, .007), (sg * .018, .023, .0345), '#ffb428', 14, 9) + kugel((.0062, .0062, .003), (sg * .018, .023, .0398), '#0a0808', 10, 6) + kugel(.0018, (sg * .018 - .003, .027, .0428), '#ffffff', 6, 4) for sg in (1, -1)).t(*EP), EK, g=1.0, w=2.4)
    # Hintergrund: Bücherwand, Fensternische mit Nacht, Kerzen
    ZB = -.78; nische(s, .80, ZB + .02, '#c08a60', '#e0a870'); s.dazu(kiste((-1.7, -1.5, ZB - .24), (1.7, 1.3, ZB - .20), '#3a2438'), w=.6); 
    for x in (-1.25, -.86, -.47, -.08, .31, .70, 1.09): s.dazu(kiste((x - .016, -.95, ZB - .18), (x + .016, .95, ZB + .03), '#6a3f26', .004), art=HOLZ); s.dazu(rohr([(x, -.9, ZB + .034), (x, .95, ZB + .034)], .008, 8, c='#a8703a'), w=.6)
    F_ = ['#8a2f3a', '#2f5a8a', '#3a7a4a', '#c8963a', '#6a3a7a', '#a85a2c', '#2a7a7a', '#d8c090']
    for iy, y in enumerate((-.78, -.50, -.22, .06, .34, .62)):
        s.dazu(kiste((-1.25, y - .018, ZB - .18), (1.1, y, ZB + .024), '#7a4a2c', .003), art=HOLZ, w=.7)
        for x0 in (-1.25, -.86, -.47, -.08, .31, .70):
            x = x0 + .024; bu = M(); go = M()
            while x < x0 + .36:
                b_, h_, tf = q.uniform(.018, .038) * je(1, 1.15, 1.7), q.uniform(.15, .225), q.uniform(0, .03); f_ = F_[q.integers(8)]; ki = q.uniform(-7, 7) if q.random() < .15 else 0; bk = (quader(b_, h_, .12, f=.0035, c=f_, g=.3) if L.stufe == 'voll' else klotz(b_, h_, .12, f_, L.stufe == 'pc')).r(0, 0, ki).t(x + b_ / 2, y + h_ / 2, ZB - .06 - tf); bu += bk; go += sum((quader(b_ + .0016, .0035, .010, f=0, c='#e8bc50') if L.stufe == 'voll' else flach([(-b_ / 2, -.0025), (b_ / 2, -.0025), (b_ / 2, .0025), (-b_ / 2, .0025)], '#e8bc50', .0055)).t(x + b_ / 2, y + h_ * k, ZB - .004 - tf) for k in je((.16, .24, .80), (.20, .80), (.20,))); x += b_ + .003
                if q.random() < .06: x += .05
            s.dazu(bu, w=.7, starr=True); s.dazu(go, g=.8, w=.4, starr=L.stufe == 'pc')
    BF = s.teil('Buch', (-.30, .10, ZB + .05), [('k', 14, 0, 1, [[0, 0, 0, 0, 0, 0, 0, 1], [3, 0, 0, 0, 0, 0, 0, 1], [4.5, 0, .01, .10, .25, 0, 0, 1], [7, .02, .05, .14, .35, .5, .1, 1], [9.5, 0, .01, .10, .25, 0, 0, 1], [11, 0, 0, 0, 0, 0, 0, 1], [14, 0, 0, 0, 0, 0, 0, 1]])]); s.dazu(quader(.034, .20, .14, f=.004, c='#b8353f', g=.4).t(-.30, .165, ZB - .02) + sum(quader(.0365, .004, .142, f=0, c='#ffd76a').t(-.30, .165 + k, ZB - .02) for k in (-.07, -.05, .07)), BF, g=.5, w=1.5)
    for x, y, z in ((-.33, -.30, -.52), (-.27, -.35, -.48), (.36, -.33, -.50)): s.dazu(dreh([(0, -.25), (.020, -.25), (.021, 0), (.017, .004), (.008, -.002), (0, -.003)], 14, c='#f4e6c8').t(x, y, z) + sum(kugel((.004, .014, .004), (x + np.cos(a) * .020, y - .012 - .008 * (i % 2), z + np.sin(a) * .020), '#fbf0d8', 7, 5) for i, a in enumerate(np.arange(6) * 1.05)) + stab((x, y - .004, z), (x, y + .010, z), .0011, '#2a2020', 5)); s.dazu(kugel((.0075, .021, .0075), (x, y + .030, z), lambda P, N, y=y: mix('#ff8a28', '#fff0a8', stufe(P[:, 1], y + .012, y + .040)), 10, 8), art=GLUT, p=x + .5, q=.7, w=2)
    funken(s, -.30, -.28, -.50, 8, '#ffd27a', .0026, .35, saat=2)
    rahmen(s, 'portrait', 'Erzmagier Alwin', '#4a1428', '#ff6a7a'); return s


def baue_zauberin():
    s = Szene('Zauberin', 'Sternhexe Liora', .8, 1.05, 1.25, sonne=[.55, .55, .62], licht='#ffeede', schatten='#30356a', himmel='#58b8c8', nebel='#142a48', dunst=.35, rand=.7, art=1, hell=1.0); K = V(-.02, .075, -.30); q = np.random.default_rng(8)
    himmel(s, [(-.8, '#143048'), (-.1, '#2a6a80'), (.2, '#34589a'), (.8, '#121a4a')]); HA = '#d99a78'; an, T = figur(s, K, HA, '#e06a62', ('#2c8a5a', '#a8f0a0'), dict(nase=.75, breit=.95, kinn=.96, backe=.96, hals=.80, spitz=1), '#5a2418', '#1c1014', .75, '#c83a50')
    R_ = ['#c8481c', '#e8702c', '#a83414', '#f09040']
    an(kugel((.088, .098, .096), (0, .042, -.024), '#a83a18', 28, 18), w=.7)
    def lang(i, n, r):
        sg = 1 if i % 2 else -1; k = (i // 2) / (n / 2); a = sg * (.62 + k * 2.35); ro = .080 + .010 * r.random(); w = r.uniform(-.016, .016); l = r.uniform(.34, .48); vor = .06 * (k < .4); return [(sg * .012, .122, .046 - k * .09), (np.sin(a) * ro * .95, .085, np.cos(a) * ro - .015), (np.sin(a) * ro * 1.22, .0, np.cos(a) * ro * .9 - .02), (np.sin(a) * ro * 1.30 + sg * .014 + w, -.12, np.cos(a) * ro * .8 - .01 + vor), (np.sin(a) * ro * 1.55 + w, -.12 - l * .5, np.cos(a) * ro * .8 + vor * 1.4), (np.sin(a) * ro * 1.35 - w * 1.4, -.12 - l, np.cos(a) * ro * .8 + vor * 1.4)]
    an(haar_aussen(150, lang, R_, 1, .0100, m=7), w=2.4); an(haar_aussen(14, lambda i, n, r: [(.010, .124, .040), (-.030 - .003 * i, .108 - .002 * i, .076 - .002 * i), (-.068 - .001 * i, .058 - .003 * i, .056 - .003 * i), (-.086, -.004 - .006 * i, .030 - .002 * i)], R_, 3, .0075), w=1.6)
    # Sternendiadem, Ohrringe, Hut
    a = np.linspace(-1.7, 1.7, 41); p = np.stack([np.sin(a) * .0905, .078 + .010 * np.cos(a * 1.0) - .012 * np.exp(-(a / .16) ** 2), np.cos(a) * .096 - .010], 1); an(rohr(p, .0026, 7, c='#ffe08a', g=.9) + sum(sternchen(p[i] + V(0, .006, .002), (np.sin(a[i]), .1, np.cos(a[i])), .0075, z=4) for i in range(6, 35, 4)), g=.9, w=1.3); an(stein(.0085, .008, '#6affc8', 8).t(0, .0745, .0885), art=GLUT, p=.4, q=.4, w=2.5)
    for sg in (1, -1): O = s.teil(f'Ohr{"L" if sg > 0 else "R"}', K + V(sg * .080, -.030, .004), [('s', 5, .10, .7, sg * .1), ('s', 3, .06, .53, 0)], T); s.dazu((rohr([(sg * .080, -.030, .004), (sg * .081, -.046, .006)], .0011, 5, c='#ffe08a') + platte(mond2d(.0125, .5, 14), .003, .001, c='#ffe08a', g=.9).r(0, 0, 90).t(sg * .081, -.058, .005) + sternchen((sg * .081, -.057, .007), (0, 0, 1), .005)).t(*K), O, g=.9, w=1.8)
    m, bd, weg = hut('#1f5a5a', '#46b0a0', '#e8bc50', .098, .33, .100, (-.13, -.03), 4); hm = lambda x: x.r(-14, 0, -6).t(0, .088, -.018); an(hm(m), w=2.0); an(hm(bd), g=.7, w=1.2, starr=True)
    bl = M(); 
    for j, (x, y, c, r_) in enumerate(((.050, .022, '#ff7a9a', .020), (.076, .016, '#ffd24a', .016), (.030, .030, '#f4f0ff', .015))): bl += (sum(blatt(r_ * 1.2, r_ * .38, .7, 1, c, 6).f(c).r(0, 0, i * 60 + j * 20) for i in range(6)) + kugel(r_ * .22, (0, 0, .007), '#ffe9a0', 8, 6)).r(0, 30 + 20 * j, 0).t(x, y, .092 - .014 * j)
    bl += sum(blatt(.035, .009, .5, 3, '#4a8a3a').f('#7ac05a').r(0, 30, w_).t(.055, .018, .086) for w_ in (-120, -90, 60, 95)); an(hm(bl), w=1.6)
    # Kleid mit Mieder, Borten, Amulett
    B = s.teil('Brust', K + V(0, -.45, 0), [('s', 6, .010, .27, 0), ('s', 1, .0018, .27, 0)]); g = K + V(0, -.118, 0); t = Ton(.03).kap((0, .03, -.03), (0, -.05, -.015), .042, .05, HA).ei((0, -.095, .012), (.105, .055, .062), HA); s.dazu(streu(t.netz(.006, 6000), .04, 60).t(*g), B, w=1.4); kl = gewand('#1c5c66', '#3fa89c', 5, .84, falten=.008); w_ = ~((kl.P[:, 1] > -.135 + 1.6 * np.abs(kl.P[:, 0]) ** 1.5) & (np.abs(kl.P[:, 0]) < .125) & (kl.P[:, 2] > -.02)); kl.F = kl.F[w_[kl.F].all(1)]; s.dazu(kl.t(*g), B, w=1.8)
    u = np.linspace(-1, 1, 31); x = u * .125; p = np.stack([x, -.135 + 1.6 * np.abs(x) ** 1.5, .108 - 1.9 * np.abs(x) ** 1.35 * 1.6], 1); s.dazu((rohr(p, .0062, 8, c='#ffd98a', g=.8) + sum(kugel(.0055, p[i] + V(0, -.010, .003), '#f6f2ff', 9, 6) for i in range(1, 30, 2)) + sum(rohr([(sg * .030, y, .118 - .1 * (y + .18) * 0), (0, y - .014, .124), (-sg * .030, y - .028, .118)], .0026, 6, c='#ffd98a', g=.8) for y in (-.18, -.21, -.24, -.27, -.30, -.33) for sg in (1, -1))).t(*g), B, w=1.4)
    a = np.linspace(-1.1, 1.1, 33); p = np.stack([np.sin(a) * .066, -.030 - .072 * np.cos(a), .036 + .042 * np.cos(a)], 1); s.dazu(rohr(p, .0018, 6, c='#ffe08a', g=.9).t(*g), B); s.dazu((platte(kreis2d(.018, 24), .005, .002, c='#ffd76a', g=.9) + sum(sternchen((np.cos(i * TAU / 8) * .018, np.sin(i * TAU / 8) * .018, .003), (0, 0, 1), .005, z=4) for i in range(8))).t(*(g + V(0, -.118, .078))), B, g=.9, w=1.4); s.dazu(stein(.0125, .012, '#5affc0', 10).t(*(g + V(0, -.118, .083))), B, GLUT, .1, .5, w=3)
    # Zauberstab in der erhobenen Hand, Funkenspirale
    P0 = K + V(.205, -.265, .045); ST = s.teil('Stabhand', P0, [('s', 5, .10, .16, 0), ('s', 3, .06, .21, .3), ('s', 1, .008, .19, .1)]); t = Ton(.007).ei((0, 0, 0), (.026, .030, .018), HA).kap((.004, -.03, -.006), (.016, -.10, -.02), .019, .024, HA)
    for i in range(4): y = .020 - i * .0135; t.kette([(.016, y, .004), (.006, y + .002, .023), (-.014, y, .020), (-.018, y - .002, .006)], [.0082, .0080, .0074, .0062], HA, .004)
    t.kette([(.012, .022, .0), (-.004, .036, .016), (-.014, .034, .020)], [.009, .0078, .0068], HA, .005); s.dazu(t.netz(.0030, 7000).t(*P0), ST, w=1.8); ae = Ton(.02).kette([(.010, -.050, -.012), (.020, -.12, -.03), (.03, -.32, -.05)], [.040, .062, .075], '#1c5c66').netz(.0062, 6000, lambda P: .005 * np.sin(np.arctan2(P[..., 0], P[..., 2]) * 7 + P[..., 1] * 34)); a = np.linspace(0, TAU, 29); s.dazu(faerbe(ae, lambda P, N, C: mix(C * .75, '#3fa89c', stufe(N[:, 2], 0, 1))).t(*P0) + rohr(np.stack([.010 + np.cos(a) * .042, 0 * a - .048, -.012 + np.sin(a) * .042], 1), .005, 7, geschlossen=True, c='#ffd98a', g=.8).t(*P0), ST, w=1.4)
    sp = spline([(.012, -.055, .016), (-.002, .0, .013), (-.012, .08, .018), (-.030, .165, .022), (-.040, .215, .026)], 6); s.dazu((rohr(sp, lambda t: .0072 * (1 - .55 * t) * (1 + .12 * np.sin(t * 40)), 9, c='#7a4a2c') + rohr([sp[min(len(sp) - 1, round(i / 24 * (len(sp) - 1)))] + V(np.cos(i * 1.3) * .0062, 0, np.sin(i * 1.3) * .0062) for i in range(8, 24)], .0014, 5, c='#ffd76a', g=.9)).t(*P0), ST, w=1.6); SP = P0 + V(-.041, .228, .026); s.dazu(kristall(.0105, .034, '#a8fff0').t(*(P0 + V(-.041, .212, .026))), ST, GLUT, .2, .5, w=3)
    fu = s.teil('Funken', SP, [('k', 1, 0, 0, [[0, *SP, 0, 0, 0, 1]])], 0); funken(s, *SP, 34, '#c8fff0', .0042, .26, saat=4); funken(s, *(SP + V(0, .004, 0)), 16, '#ffd27a', .0036, .34, saat=5)
    for i in range(3): L = s.teil(f'Licht{i}', K + V(-.04, .05, -.02), [('o', .24 + .03 * i, .07, .17, .07 + .013 * i, i / 3, 0)]); s.dazu(karo(.0085, ['#aef8ff', '#ffe08a', '#ffb0e0'][i]).t(*(K + V(-.04, .05, -.02))) + kugel(.0040, K + V(-.04, .05, -.02), '#ffffff', 8, 6), L, GLUT, i / 3, .5, w=2)
    # Hintergrund: Steinbogen, Nachtgarten mit Leuchtblumen, Mond, Katze auf der Mauer
    s.dazu(kugel(.12, (-.30, .32, -1.10), '#fdf6d0', 34, 22) if je(1, 0, 0) else flach(np.stack([np.cos(np.arange(28) * TAU / 28), np.sin(np.arange(28) * TAU / 28)], 1) * .12, '#fdf6d0').t(-.30, .32, -1.10), art=GLUT, starr=True); s.dazu(gitter(lambda u, v: np.stack([np.cos(u * TAU) * (.122 + .05 * v) - .30, np.sin(u * TAU) * (.122 + .05 * v) + .32, 0 * v - 1.12], -1), 36, 1, '#4a7ab8'), art=GLUT)
    for i in range(15): a = i / 14 * np.pi; rr = .50; st_ = quader(.125 if i % 7 else .15, .1105, .17 if i % 7 else .19, f=.008, c=['#8a90b0', '#7a80a4', '#989cbc'][i % 3]); st_.P[:, 1] *= (rr + st_.P[:, 0]) / rr; s.dazu(st_.r(0, 0, np.degrees(a)).t(np.cos(a) * rr, .10 + np.sin(a) * rr, -.74), art=FEST, w=1.0)   # Keilsteine ohne Lücken
    def bogenwand(u, v): a = u * np.pi; c, si = np.cos(a), np.sin(a); k = np.minimum(1.06 / np.maximum(np.abs(c), 1e-6), 1.0 / np.maximum(si, 1e-6)); r = .452 + (k - .452) * v; return np.stack([c * r, .10 + si * r, 0 * r - .715], -1)
    s.dazu(land(bogenwand, 60, 6, lambda P, N: mix('#565c80', '#7c82a6', stufe(P[:, 1] + .2 * rausch(P, 6, 4), -.1, .8)), (0, 0, 1)), art=MAUER, w=.8); [s.dazu(kiste((min(sg * .55, sg * 1.06), -.30, -.75), (max(sg * .55, sg * 1.06), .10, -.715), '#646a8e', 0), art=MAUER, w=.6) for sg in (1, -1)]; nische(s, 1.0, -.70, '#a8aed0', '#c4c8e4', MAUER, 1.05, -1.2)
    for sg in (1, -1):
        for j in range(7): s.dazu(quader(.13, .092, .17, f=.008, c=['#8a90b0', '#7a80a4', '#989cbc'][(j + (sg > 0)) % 3]).t(sg * .505, .05 - j * .097, -.74), w=.9)
        q2 = M()
        for j in range(60): t_ = j / 60; x = sg * (.43 + .03 * np.sin(j * .5)); y = -.60 + t_ * 1.0; L_ = blatt(.040, .014, .6, 1, '#3a8a5a', 7).f(['#4aa86a', '#2f7a4a', '#7ac87a'][j % 3]).r(q.uniform(-30, 20), q.uniform(-50, 50), q.uniform(-140, 140)).t(x + q.uniform(-.03, .03), y, -.655 + q.uniform(-.01, .02)); q2 += L_
        s.dazu(q2, art=WIND, p=.3 + sg * .2, q=.3, w=1.0, beid=True)
    s.dazu(land(lambda u, v: np.stack([(u * 2 - 1) * 1.4, -.30 - .22 * v + .05 * rausch(np.stack([u * 5, v, 0 * u], -1), 2, 3), -1.15 + .5 * v], -1), 60, 14, lambda P, N: mix('#1c4a52', '#3a8a72', stufe(rausch(P, 12, 3), -.6, .6))), w=.8); s.dazu(kiste((-1.5, -1.3, -.70), (1.5, -.30, -.60), '#6a7298', .006), art=MAUER); s.dazu(kiste((-1.5, -.31, -.71), (1.5, -.285, -.585), '#9aa0c0', .005))
    for i in range(12): x, z = q.uniform(-.55, .55), q.uniform(-1.05, -.78); h_ = q.uniform(.08, .20); c = ['#7af0ff', '#ff9ae0', '#fff08a'][i % 3]; y = -.36; s.dazu(rohr(spline([(x, y, z), (x + .01, y + h_ * .6, z), (x + .03, y + h_, z + .01)], 4), .0028, 6, c='#2f7a5a'), art=WIND, p=.1, q=.2); s.dazu(sum(blatt(.034, .012, 1.0, 1, c, 6).f(c).r(28, 0, 0).r(0, j * 72, 0) for j in range(5)).r(0, 0, -10).t(x + .03, y + h_, z + .01), art=GLUT, p=q.random(), q=.35, w=1.2)
    C = V(-.40, -.285, -.63); t = Ton(.014).ei((0, .042, 0), (.028, .044, .030), '#1a1824').ei((0, .012, .010), (.034, .016, .036), '#1a1824').ei((0, .098, .012), (.025, .022, .022), '#1a1824'); [t.kap((sg * .013, .112, .012), (sg * .018, .130, .010), .007, .0015, '#1a1824').kap((sg * .012, .04, .026), (sg * .012, .004, .034), .008, .008, '#1a1824') for sg in (1, -1)]; KA = s.teil('Katze', C, [('s', 6, .015, .3, 0)]); s.dazu(streu(t.netz(.0032, 6000), .3, 150).t(*C), KA, w=1.6); s.dazu(sum(kugel((.0055, .0060, .003), (sg * .0098, .100, .0325), '#c8ff6a', 9, 6) + kugel((.0014, .0050, .0014), (sg * .0098, .100, .0352), '#101010', 6, 5) for sg in (1, -1)).t(*C), KA, g=.9, w=2.5); SW = s.teil('Schwanz', C + V(.028, .012, -.004), [('s', 5, .22, .27, 0), ('s', 5, .10, .61, .3)]); s.dazu(rohr(spline([(.024, .012, -.004), (.060, .008, .012), (.074, .040, .016), (.062, .070, .014), (.072, .092, .012)], 5), lambda t_: .0075 * (1 - .35 * t_), 9, c='#1a1824').t(*C), SW, w=1.6)
    arm(s, K, HA, '#1c5c66', '#3fa89c', '#ffd98a', -1, (.29, -.42, .02)); s.licht['gruss'] = [0, 0, -2.85]; rahmen(s, 'portrait', 'Sternhexe Liora', '#123a44', '#6affc8'); return s


def baue_alchemist():
    s = Szene('Alchemist', 'Meister Tobin', .75, 1.0, 1.1, sonne=[-.45, .42, .75], licht='#ffe6b8', schatten='#403048', himmel='#c08a58', nebel='#2a1a1e', dunst=.25, rand=.5, art=2, hell=1.0); K = V(.0, .070, -.30); q = np.random.default_rng(11)
    himmel(s, [(-.8, '#2a1a18'), (0, '#6a4430'), (.6, '#3a2430')]); HA = '#e8a888'; an, T = figur(s, K, HA, '#d85a48', ('#7a4a1c', '#e8a850'), dict(nase=2.1, breit=1.14, backe=1.32, kinn=1.0, alter=1), '#8a5232', '#5a3424', 1.35, '#b0584a')
    F_ = ['#9a5a34', '#b87444', '#7a4426', '#c88a58']
    for sg in (1, -1):   # gezwirbelter Schnurrbart, Koteletten, wirres Haar
        an(haar_aussen(18, lambda i, n, r: [(sg * .004, -.031 - .0005 * i, .112), (sg * (.026 + .0006 * i), -.040 - .0007 * i, .106), (sg * (.056 + .0008 * i), -.040 - .0010 * i, .084), (sg * (.080 + .0002 * i), -.020 - .0004 * i, .074), (sg * (.082 - .0004 * i), -.002 - .0003 * i, .078), (sg * (.070 - .0003 * i), .002, .082)], F_, 3, .0062, m=7), w=2.0)
        an(haar_aussen(26, lambda i, n, r: [(sg * .084, .040 - .003 * i, .012 - .002 * i), (sg * (.104 + r.uniform(-.004, .01)), .038 - .0036 * i, .016 - .002 * i), (sg * (.122 + r.uniform(-.01, .02)), .012 - .004 * i + r.uniform(-.02, .02), .010 - .004 * i)], F_, 5, .0085), w=1.6)
    def kinnbart(i, n, r): a = (i / (n - 1) * 2 - 1); l = .115 * (1 - .4 * abs(a)) * r.uniform(.8, 1.1); x = np.sin(a * 1.5) * .070; y = -.040 - .056 * np.cos(a * 1.45); z = .072 * np.cos(a * 1.2); return [(x * .9, y + .012, z - .010), (x * 1.18, y - l * .35, z + .018), (x * 1.0 + r.uniform(-.012, .012), y - l * .75, z + .022), (x * .7, y - l, z + .012)]
    an(Ton(.03).kap((-.05, -.06, .02), (.05, -.06, .02), .030, .030, '#7a4426').ei((0, -.105, .046), (.052, .040, .034), '#7a4426').netz(.006, 3000), w=.6); an(haar_aussen(90, kinnbart, F_, 6, .0080, m=7), w=2.0)
    # Goldbrille, Lederkappe mit Schutzbrille
    br = M(); 
    for sg in (1, -1): br += ringrohr(.0255, .0021, '#ffd06a', 32, 7, .9).r(0, sg * 9, 0).t(sg * .034, .008, .100) + rohr(spline([(sg * .059, .012, .096), (sg * .084, .016, .060), (sg * .098, .014, .010)], 5), .0016, 6, c='#ffd06a', g=.9)
    br += rohr(spline([(-.010, .012, .104), (0, .017, .110), (.010, .012, .104)], 5), .0020, 6, c='#ffd06a', g=.9); an(br, g=.95, w=2.4)
    kp = land(lambda u, v: np.stack([np.cos(u * TAU) * np.cos(v * np.pi / 2) * .097, .062 + np.sin(v * np.pi / 2) * .092, np.sin(u * TAU) * np.cos(v * np.pi / 2) * .104 - .010], -1), 48, 16, lambda P, N: mix('#7a4a2a', '#c08850', stufe(N[:, 1] * .4 + N[:, 2] * .4 + .5 * rausch(P, 40, 3), -.2, 1)), (0, .5, .1)); an(kp, g=.35, w=1.5); a = np.linspace(0, TAU, 49); an(rohr(np.stack([np.cos(a) * .099, 0 * a + .064, np.sin(a) * .106 - .010], 1), .0072, 8, geschlossen=True, c='#5a3420') + sum(rohr([(np.cos(b_) * np.cos(v) * .0985, .062 + np.sin(v) * .0935, np.sin(b_) * np.cos(v) * .1055 - .010) for v in np.linspace(0, np.pi / 2, 9)], .0016, 5, c='#e8c890') for b_ in np.arange(6) * TAU / 6 + .5), w=1.0)
    for sg in (1, -1): an(dreh([(0, 0), (.026, 0), (.030, .006), (.028, .016), (.023, .018), (.022, .012), (0, .012)], 24, c='#d8963c', g=.85).r(68, 0, 0).t(sg * .034, .094, .085), g=.85, w=1.4); an(kugel((.021, .021, .006), (0, 0, 0), '#4ad0b8', 18, 10).r(-22, 0, 0).t(sg * .034, .100, .101), g=1.0, w=1.5, starr=L.stufe != 'voll')
    # Weste, Hemd, Halstuch
    B = s.teil('Brust', K + V(0, -.45, 0), [('s', 6, .013, .22, 0), ('s', 1, .002, .22, 0)]); g = K + V(0, -.110, 0); s.dazu(gewand('#e8d8b8', '#fff6e0', 3, 1.06, falten=.007).t(*g), B, w=1.3); we = gewand('#5a2f4a', '#a8587a', 3, 1.09, falten=.004); w_ = (np.abs(we.P[:, 0]) > np.interp(-we.P[:, 1], [0, .06, .30, .6], [.10, .078, .014, .004])) & (np.abs(we.P[:, 0]) < .178) | (we.P[:, 2] < -.02) & (np.abs(we.P[:, 0]) < .178); we.F = we.F[w_[we.F].all(1)]; we.P = we.P * [1, 1, 1.05] + we.N * .008; s.dazu(we.t(*g), B, w=1.5)
    s.dazu(sum(kugel((.0085, .0085, .005), (.020, -.31 - i * .055, .139), '#ffd06a', 12, 8) for i in range(4)).t(*g), B, g=.9, w=1.4); a = np.linspace(0, 1, 30); s.dazu(rohr(np.stack([.025 + .10 * a, -.365 - .035 * np.sin(a * np.pi), .142 - .035 * a ** 2], 1), .0024, 6, c='#ffd06a', g=.9).t(*g), B)
    t = Ton(.012).ei((-.034, -.030, .078), (.036, .020, .014), '#2f8a8a', dreh=(0, 0, -16)).ei((.034, -.030, .078), (.036, .020, .014), '#2f8a8a', dreh=(0, 0, 16)).ei((0, -.032, .088), (.012, .013, .012), '#46b0a8'); s.dazu(faerbe(t.netz(.0036, 4000, lambda P: .0016 * np.sin(P[..., 0] * 300)), lambda P, N, C: np.where((np.sin(P[:, 0] * 420) * np.sin(P[:, 1] * 420) > .72)[:, None], lin('#ffe8a8'), C)).t(*(g + V(0, .004, .034))), B, w=1.6)
    # Teetasse in der Hand, dampft; der Löffel rührt von selbst
    P0 = K + V(-.17, -.285, .085); TT = s.teil('Tasse', P0, [('s', 1, .006, .15, 0), ('s', 5, .025, .13, .2), ('k', 13, 0, 1, [[0, 0, 0, 0, 0, 0, 0, 1], [6, 0, 0, 0, 0, 0, 0, 1], [7.4, .045, .045, .0, -.10, 0, -.10, 1], [9.6, .045, .045, 0, -.10, 0, -.10, 1], [11, 0, 0, 0, 0, 0, 0, 1], [13, 0, 0, 0, 0, 0, 0, 1]])])
    ta = dreh([(0, -.034), (.022, -.034), (.024, -.030), (.036, -.012), (.041, .012), (.043, .026), (.0405, .026), (.038, .010), (.030, -.012), (0, -.020)], 32, c='#f6f0e6', g=.8, hart=60); ta = faerbe(ta, lambda P, N, C: np.where(((np.abs(P[:, 1] - .004) < .0055) & (np.hypot(P[:, 0], P[:, 2]) > .037))[:, None], np.where((np.sin(np.arctan2(P[:, 2], P[:, 0]) * 12) > 0)[:, None], lin('#2f6ab8'), lin('#ffd06a')), C)); ta += ringrohr(.0155, .0042, '#f6f0e6', 20, 8, .8).t(-.052, .0, 0) + ringrohr(.0425, .0016, '#ffd06a', 32, 5).r(90, 0, 0).t(0, .0265, 0) + kugel((.0385, .002, .0385), (0, .014, 0), '#8a3f1a', 24, 6); s.dazu(ta.t(*P0), TT, g=.75, w=1.8); lo = s.teil('Loeffel', P0 + V(0, .014, 0), [('d', 1, 1.6)], TT); s.dazu((rohr([(.012, .006, 0), (.022, .040, 0), (.030, .072, 0)], .0018, 6, c='#e8e8f0', g=.9) + kugel((.006, .003, .008), (.031, .076, 0), '#ffd06a', 10, 7)).t(*P0), lo, g=.9, w=1.6)
    hd = Ton(.007); 
    for i in range(4): y = .012 - i * .0125; hd.kette([(.052, y, -.004), (.040, y, .026), (.014, y - .001, .045), (-.014, y - .002, .044)], [.0098, .0095, .0088, .0074], HA, .004)
    hd.ei((.052, -.010, -.012), (.018, .032, .026), HA).kette([(.050, .020, -.014), (.044, .032, .012), (.032, .034, .030)], [.0105, .0092, .0078], HA, .006).kap((.060, -.02, -.02), (.085, -.10, -.05), .021, .030, HA); s.dazu(hd.netz(.0032, 7000).t(*P0), TT, w=1.8); ae = Ton(.02).kette([(.078, -.075, -.045), (.095, -.14, -.075), (.10, -.34, -.08)], [.042, .060, .075], '#e8d8b8').netz(.0062, 6000, lambda P: .005 * np.sin(P[..., 1] * 95)); s.dazu(faerbe(ae, lambda P, N, C: mix(C * .8, '#fff6e0', stufe(N[:, 2], 0, 1))).t(*P0), TT, w=1.2)
    key = _rauch_teil(s, 'Dampf', P0 + V(0, .03, 0), TT); 
    for i in range(6): s.dazu(faerbe(_ball(.013, i), lambda P, N, C: C * .9).f('#c4ab98'), key, RAUCH, (i + .5) / 6, .17, w=2)
    # Labor: Regal mit leuchtenden Fläschchen, Destille mit Blasen, Kräuterbündel
    ZR_ = -.72; nische(s, .80, ZR_ + .02, '#d09a68', '#ecba80'); s.dazu(kiste((-1.6, -1.5, ZR_ - .24), (1.6, 1.2, ZR_ - .20), '#5a3828'), art=HOLZ, w=.6)
    FL = ['#5affb0', '#ff6ab0', '#ffb040', '#6ab8ff', '#c08aff', '#e8ff6a']
    for iy, y in enumerate((-.72, -.42, -.12, .18, .48)):
        s.dazu(kiste((-1.2, y - .022, ZR_ - .20), (1.2, y, ZR_ + .03), '#8a5a34', .004), art=HOLZ, w=.7); s.dazu(rohr([(-1.2, y - .011, ZR_ + .032), (1.2, y - .011, ZR_ + .032)], .006, 7, c='#b87a44'), w=.5); x = -1.1
        while x < 1.1:
            k_ = q.integers(5); h_ = q.uniform(.09, .16); r_ = q.uniform(.024, .040); c = FL[q.integers(6)]; z = ZR_ - .06 - q.uniform(0, .03)
            if k_ < 4 and je(0, 0, 1):
                pr = np.array([[(1, 0), (1, .55), (.35, .75), (.35, 1)], [(.7, 0), (1.1, .28), (.3, .66), (.3, 1)], [(1.15, 0), (.35, .62), (.35, 1)], [(.8, 0), (.8, .8), (.4, .86), (.4, 1)]][k_], float) * [r_, h_]; fm = flach(np.vstack([pr, pr[::-1] * [-1, 1]]), c); fm.C = mix(c, '#c8d8dc', stufe(fm.P[:, 1], h_ * .50, h_ * .70)) * (.75 + .5 * (fm.P[:, 0] < 0))[:, None]; s.dazu(fm.t(x, y, z), art=GLUT, p=q.random(), q=.22, starr=True)
            elif k_ < 4:
                pf = [[(0, 0), (r_, 0), (r_, h_ * .55), (r_ * .35, h_ * .75), (r_ * .35, h_)], [(0, 0), (r_ * .7, 0), (r_ * 1.1, h_ * .28), (r_ * .7, h_ * .55), (r_ * .3, h_ * .66), (r_ * .3, h_)], [(0, 0), (r_ * 1.15, 0), (r_ * .35, h_ * .62), (r_ * .35, h_)], [(0, 0), (r_ * .8, 0), (r_ * .8, h_ * .8), (r_ * .4, h_ * .86), (r_ * .4, h_)]][k_]; s.dazu(faerbe(dreh(pf, 20, c='#ffffff', g=.9, hart=50), lambda P, N, C: mix(c, '#c8d8dc', stufe(P[:, 1], h_ * .52, h_ * .60)) * (.55 + .6 * stufe(N[:, 0] * -.6 + N[:, 2] * .3, -.5, .8))[:, None]).t(x, y, z), art=GLUT, p=q.random(), q=.22, w=1.0); s.dazu(dreh([(0, h_ - .004), (r_ * .32, h_ - .004), (r_ * .36, h_ + .014), (0, h_ + .016)], 10, c='#a8784a').t(x, y, z) + ringrohr(r_ * .42, .0022, '#e8c890', 14, 5).r(90, 0, 0).t(x, y + h_ * .97, z), w=.6)
            else: s.dazu(quader(.030, h_ * 1.1, .10, f=.004, c=['#7a2f3a', '#2f5a6a', '#c8963a'][q.integers(3)]).t(x, y + h_ * .55, z), w=.7)
            x += r_ * 2.2 + .012 + q.uniform(0, .02)
    D = V(.27, -.40, -.50); s.dazu(faerbe(kugel(.062, D, '#ffffff', 28, 18), lambda P, N, C: mix('#ff7a3a', '#ffe0a8', stufe(P[:, 1], D[1] - .02, D[1] + .02)) * (.6 + .5 * stufe(N[:, 2] - N[:, 0], -.6, 1.2))[:, None]), art=GLUT, p=.7, q=.35, w=1.4); s.dazu(rohr(spline([D + V(0, .055, 0), D + V(0, .12, 0), D + V(.03, .16, 0), D + V(.08, .14, 0), D + V(.12, .05, 0)], 6), lambda t_: .013 * (1 - .5 * t_), 10, c='#d88a4a', g=.9) + ringrohr(.064, .004, '#b8763a', 28, 7, .9).r(90, 0, 0).t(*D) + sum(stab(D + V(np.cos(a_) * .06, 0, np.sin(a_) * .06), D + V(np.cos(a_) * .085, -.25, np.sin(a_) * .085), .004, '#6a4a34', 7) for a_ in (0.4, 2.5, 4.6)), g=.8, w=1.2); funken(s, *(D + V(0, -.02, .02)), 9, '#ffe8b8', .0040, .10, saat=3)
    for i in range(5):
        x = -.55 + i * .26; m = M(); 
        for j in range(12): a_ = j * 2.4; m += rohr(spline([(0, .02, 0), (np.cos(a_) * .012, -.06, np.sin(a_) * .012), (np.cos(a_) * .035, -.13 - .02 * (j % 3), np.sin(a_) * .035)], 3), .0022, 5, c='#6a7a3a') + kugel((.008, .013, .008), (np.cos(a_) * .036, -.135 - .02 * (j % 3), np.sin(a_) * .036), ['#a87ac8', '#c8b04a', '#8aa85a'][i % 3], 7, 5)
        s.dazu(m.t(x, .52, -.56), art=WIND, p=i / 5, q=.35, w=.9)
    arm(s, K, HA, '#e8d8b8', '#fff6e0', '#5a2f4a', 1, (.29, -.42, .02)); s.licht['gruss'] = [0, 0, 2.85]; rahmen(s, 'portrait', 'Meister Tobin', '#3a2414', '#ffb04a'); return s


def _ball(r, saat): q = np.random.default_rng(saat); t = Ton(r * .3).ei((0, 0, 0), r * .7); [t.ei(q.normal(size=3) * r * .45, r * q.uniform(.4, .65)) for _ in range(4)]; return t.netz(r * .13, 900)
def _rauch_teil(s, n, p, e): return s.teil(n, V(0, 0, 0), [('k', 1, 0, 0, [[0, *p, 0, 0, 0, 1]])], e)

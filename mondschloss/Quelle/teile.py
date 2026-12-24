"""Wiederkehrende Bauteile: Goldbeschläge, Kristalle in Fassung, Kerzen mit Flamme, Bücher, gedrechselte Beine, Zierleisten."""
from bau import *
from asset import *

GOLD, GOLD2, KUPFER, EISEN, SILBER = '#f6bc50', '#dc9c38', '#d8855a', '#747280', '#d4dae6'
KORDEL = '#fff0b4'
NACHT, WEIN, TANNE, PFLAUME, CREME = '#2f58a4', '#b8304a', '#38845a', '#7c4a9c', '#f6ecd6'
LEDER = ['#c4483c', '#3f78c0', '#48a066', '#9458b4', '#dca040', '#b0744a', '#3fa0a8', '#c84c74', '#5c5c84', '#d8703c', '#e4d0a4']
REG = {}


def modell(name, de, gruppe, ersetzt=True, anzahl=1, note='', kit='beide', **k):
    """ersetzt: True = gleicher Name im Schloss, Text = dort anders (oder bisher nur aus Code gebaut), None = neu.
    kit: 'beide' = Einzeldatei und Kit, 'einzeln' = nur Einzeldatei (Schaustück), 'kit' = nur Bauteil fürs Kit."""
    def d(fn):
        REG[name] = dict(name=name, de=de, gruppe=gruppe, ersetzt=name if ersetzt is True else ersetzt, anzahl=anzahl, note=note, kit=kit, k=k, fn=fn); return fn
    return d


def gold(m, c=GOLD): return m.f(c, 1.0)
def _facette(P, c, stoff='metall', g=1.0):
    """Flache Raute mit erhabener Mitte: P = Randpunkte + Mitte, zeigt nach +z (für die leichte Fassung)."""
    P = np.asarray(P, float); k = len(P) - 1; V = np.array([(P[i], P[(i + 1) % k], P[k]) for i in range(k)]).reshape(-1, 3); fn = np.cross(V[1::3] - V[0::3], V[2::3] - V[0::3]); fn /= np.linalg.norm(fn, axis=1, keepdims=True); hell = np.repeat(np.clip(0.72 + 0.3 * (fn @ [0.4, 0.8, 0.3]), 0, 1), 3)
    return M(V, np.repeat(fn, 3, 0), uv(stoff, V[:, 0], V[:, 1] + 1), np.repeat(hell[:, None], 3, 1), np.full(len(V), g), np.arange(len(V)).reshape(-1, 3)).f(c)


def stern(r, d=0.004, n=8, c=GOLD, woelb=None, f=0.0, innen=0.40, r2=0.62):
    if S.spar and not voll(): q = stern2d(4, r * 0.34, r); return _facette(np.vstack([np.c_[q, np.full(len(q), d * 0.5)], [[0, 0, d + r * 0.16]]]), c)
    return platte(stern2d(n, r * innen, r, r * r2 if r2 else None), d, f, 'metall', c, 1.0, woelb=r * 0.16 if woelb is None else woelb, unten=False)
def niete(r=0.008, c=GOLD): return dreh([(0, r * 0.7), (r * 0.6, r * 0.55), (r, 0.0)], 10, 'metall', c, 1.0, hart=180).r(90, 0, 0)
def leiste(l, h=0.02, d=0.012, c=GOLD, stoff='metall', g=1.0, **k): return quader(l, h, d, stoff, min(h, d) * 0.35, 0, c, kante=0.12, g=g, bs=1, **k)
def band(l, h, stoff='gold', skal=1.0, rueck=False):
    """Flaches Zierband (Breite l in x, Höhe h, Vorderseite +z)."""
    m = max(1, int(l / 0.12)) if voll() else 1; HV = STREIFEN[stoff][3]; k = HV / h
    return flaeche(lambda u, v: np.stack([(u - 0.5) * l, (0.5 - v) * h, u * 0], -1).copy(), m / max(S.q, 1e-6) if voll() else 1, 1, stoff, uvfn=lambda u, v: uv(stoff, u * l * k * skal, v, 0.0, band=True), beid=rueck, minu=1, minv=1, streu=0).r(0, 0, 0).biege(lambda P: P) if False else _band(l, h, stoff, k * skal, m, rueck)
def _band(l, h, stoff, k, m, rueck):
    x = np.linspace(-l / 2, l / 2, m + 1); P = np.concatenate([np.c_[x, np.full(m + 1, h / 2), 0 * x], np.c_[x, np.full(m + 1, -h / 2), 0 * x]]); U = np.concatenate([uv(stoff, x * k, 0 * x, 0.0, band=True), uv(stoff, x * k, 0 * x + 1, 0.0, band=True)])
    i = np.arange(m); F = np.concatenate([np.stack([i, i + m + 1, i + 1], 1), np.stack([i + 1, i + m + 1, i + m + 2], 1)]); r = M(P, np.tile([0, 0, 1.0], (len(P), 1)), U, None, np.full(len(P), 0.25), F); return r


def juwel(b=0.03, h=0.05, mat='aqua', c='#8ff6ff', d=0.012):
    """Rautenkristall in Goldfassung (Vorderseite +z) – das Erkennungszeichen des Schlosses."""
    if S.spar and not voll(): o, i = raute2d(b * 1.38, h * 1.38), raute2d(b, h); return _facette(np.vstack([np.c_[o, np.full(4, 0.001)], [[0, 0, d * 0.9]]]), GOLD) + _facette(np.vstack([np.c_[i, np.full(4, d * 0.55)], [[0, 0, d * 1.7]]]), c, g=0).stoff(mat)
    s = M(); o = raute2d(b * 1.38, h * 1.38); i = raute2d(b, h)
    for k in range(4): s = s + platte(np.array([o[k], o[(k + 1) % 4], i[(k + 1) % 4], i[k]]), d, 0, 'metall', GOLD, 1.0, unten=False)
    P = np.array([[b, 0, d * 0.5], [0, h, d * 0.5], [-b, 0, d * 0.5], [0, -h, d * 0.5], [0, 0, d * 1.6]]); F = []
    T = [(P[k], P[(k + 1) % 4], P[4]) for k in range(4)]; V = np.array(T).reshape(-1, 3); fn = np.cross(V[1::3] - V[0::3], V[2::3] - V[0::3]); fn /= np.linalg.norm(fn, axis=1, keepdims=True); hell = np.repeat([1.0, 0.86, 0.62, 0.72], 3)
    s = s + M(V, np.repeat(fn, 3, 0), uv('metall', V[:, 0], V[:, 1] + 1), np.repeat(hell[:, None], 3, 1), None, np.arange(12).reshape(-1, 3)).stoff(mat).f(c)
    if voll():
        for x, y in ((b * 1.38, 0), (-b * 1.38, 0), (0, h * 1.38), (0, -h * 1.38)): s = s + kugel(b * 0.17, 8, 'metall', GOLD, 1.0).t(x, y, d * 0.5)
    return s


def flamme(h=0.075, r=0.014):
    """Kerzenflamme: heller Kern, orange Hülle. Ursprung am Docht."""
    a = dreh(spline([(0, -0.012 * h / 0.075), (r * 0.85, h * 0.10), (r, h * 0.28), (r * 0.55, h * 0.62), (0, h)], 4), 12, 'metall', '#ffb04a', hart=180).stoff('flamme').verlauf('#fff0a0', '#ff6a10')
    return a


def kerze(a, x, y, z, h=0.12, r=0.018, c='#fffaf0', fl=0.075, seed=0):
    """Kerze mit Wachsnasen; setzt Flamme als bewegtes Teil und den Lichtpunkt."""
    ph = seed * 1.7; n = 18
    w = dreh(spline([(0, 0), (r * 1.08, 0), (r * 1.02, h * 0.5), (r, h * 0.93), (r * 0.86, h), (r * 0.55, h * 0.985), (0, h * 0.975)], 3, (1, 4)), n, 'papier', c, 0.0, mod=(lambda th, yy: 1 + 0.05 * np.sin(5 * th + ph) + 0.03 * np.sin(9 * th + 2 * ph)) if voll() else None)
    w.C = w.C * (0.92 + 0.2 * np.clip(w.P[:, 1:2] / h, 0, 1) ** 2); w.C = np.clip(w.C, 0, 1)
    if voll():
        for k in range(4):
            th = ph + k * 1.7; l = h * (0.18 + 0.32 * ((k * 0.37 + seed * 0.21) % 1)); w = w + rohr([(np.cos(th) * r * 1.0, h * 0.99 - l * t, np.sin(th) * r * 1.0) for t in np.linspace(0, 1, 5)], lambda t: r * 0.15 + r * 0.16 * t ** 2, 6, 'papier', c)
            w = w + kugel(r * 0.3, 8, 'papier', c).t(np.cos(th) * r, h * 0.99 - l, np.sin(th) * r)
    w = w + rohr([(0, h * 0.97, 0), (r * 0.06, h + r * 0.35, 0), (r * 0.2, h + r * 0.8, 0)], r * 0.09, 5, 'metall', '#2a2024')
    a += w.t(x, y, z); y1 = y + h + r * 0.7; a.teil(flamme(fl, r * 0.72).t(x, y1, z), (x, y1, z), flackert(0.1, 20 + (seed % 3) * 2, ph=(seed * 0.29) % 1)); a.licht.append((x, y1 + fl * 0.35, z)); return a


def buch(b, h, t, c, seed=0, baender=3, lesez=True, fein=None):
    """Stehendes Buch: Rücken nach +z, Breite b in x, Höhe h, Tiefe t (Mitte in x und z, Unterkante y = 0)."""
    fein = voll() if fein is None else fein; d = min(0.006, b * 0.13); r = np.random.default_rng(seed); ov = 0.004
    m = quader(d, h, t * 0.94, 'leder', 0.0015, 1, c, kante=0.2, tl=0.12, streu=0.02).t(-b / 2 + d / 2, h / 2, -t * 0.03) + quader(d, h, t * 0.94, 'leder', 0.0015, 1, c, kante=0.2, tl=0.12, streu=0.02).t(b / 2 - d / 2, h / 2, -t * 0.03)
    n = 8 if fein else 2; aus = min(b * 0.28, 0.014)
    def rue(u, v): w = (u - 0.5) * np.pi; return np.stack([np.sin(w) * b / 2, v * h, t * 0.44 + np.cos(w) * aus], -1)
    m = m + flaeche(rue, n / S.q, 4 if fein else 1, 'leder', c, dick=0, minu=1, minv=1, beid=False, uvfn=lambda u, v: uv('leder', v * h, u * b * 1.5, 0.2), streu=0.02)
    s = quader(b - 2 * d, h - 2 * ov, t * 0.88, 'seiten', 0.0, 1, '#fff6de', tl=9, streu=0.03).t(0, h / 2, -t * 0.045); m = m + s
    if baender:
        ys = [0.12, 0.30, 0.70, 0.88] if fein else [0.2, 0.8]
        for y in ys[:4 if fein else baender]:
            hh = h * 0.012 + 0.0015
            if fein: m = m + rohr([(np.sin(w) * (b / 2 + 0.0008), y * h, t * 0.44 + np.cos(w) * (aus + 0.0008)) for w in np.linspace(-np.pi / 2, np.pi / 2, 7)], hh * 0.55, 5, 'metall', GOLD, 0.9, zu=False)
            else: m = m + quader(b * 0.8, hh * 2, 0.002, 'metall', 0, 0, GOLD, g=0.6).t(0, y * h, t * 0.44 + aus * 0.9)
        if fein:
            zi = int(r.integers(4)); z0 = t * 0.44 + aus + 0.0006; q = min(b * 0.34, 0.013)
            if zi == 0: m = m + stern(q, 0.0012, 8).t(0, h * 0.5, z0)
            elif zi == 1: m = m + platte(raute2d(q * 0.75, q * 1.5), 0.0014, 0, 'metall', GOLD, 1).t(0, h * 0.5, z0)
            elif zi == 2: m = m + platte(mond2d(q), 0.0014, 0, 'metall', GOLD, 1).t(0, h * 0.5, z0)
            else: m = m + quader(q * 1.7, h * 0.14, 0.0016, 'papier', 0.0004, 1, '#f5e2b0').t(0, h * 0.5, z0)
    return m


def buch_ecken(b, h, t):
    """Goldecken und Schließe für große Bücher (auf Vorder- und Rückdeckel, x-Richtung)."""
    m = M(); e = 0.028 * h / 0.28
    for s in (-1, 1):
        for y, z, dr in ((0, -t * 0.5, 0), (h, -t * 0.5, 1)):
            f = np.array([[0, 0], [e, 0], [e * 0.45, e * 0.45], [0, e]]); q = platte(f if not dr else f * [1, -1], 0.0022, 0.0008, 'metall', GOLD, 1.0); q = q.r(0, 90 if s > 0 else -90, 0); q = q if s < 0 else q.s_(1, 1, -1); m = m + q.t(s * (b / 2), y, z)
    return m


def drehbein(h, r, stoff='nuss', c=None, n=22, kopf=None):
    """Gedrechseltes Tischbein mit Goldringen, Unterkante y = 0."""
    k = 0.16 * h if kopf is None else kopf
    p = [(0, 0), (r * 0.52, 0), (r * 0.66, h * 0.018), (r * 0.66, h * 0.05), (r * 0.42, h * 0.085), (r * 0.40, h * 0.10), (r * 0.80, h * 0.20), (r * 0.92, h * 0.30), (r * 0.62, h * 0.46), (r * 0.46, h * 0.53), (r * 0.78, h * 0.60), (r * 0.80, h * 0.63), (r * 0.5, h * 0.67), (r * 0.52, h - k - 0.004), (r * 0.9, h - k)]
    m = dreh(spline(p, 5, (1, 2, 3, 13)), n, stoff, c, 0.12, mod=(lambda th, y: 1 + 0.05 * np.cos(8 * th) * np.exp(-((y - h * 0.28) / (h * 0.12)) ** 2)) if voll() else None)
    m = m + quader(r * 1.9, k, r * 1.9, stoff, 0.006, 1, c, lf=False).t(0, h - k / 2, 0)
    for y, q in ((0.092, 0.50), (0.53, 0.55), (0.665, 0.58)): m = m + dreh(spline([(r * q * 0.8, h * y - h * 0.012), (r * (q + 0.12), h * y), (r * q * 0.8, h * y + h * 0.012)], 3), n, 'metall', GOLD, 1.0, hart=180, laengs=False)
    if voll():
        for s, w in ((0, 0), (1, 90), (2, 180), (3, 270)): m = m + stern(min(k, r * 1.9) * 0.36, 0.002).t(0, h - k / 2, r * 0.95).r(0, w, 0)
    return m


def tatze(h=0.08, r=0.045, c=GOLD2):
    """Löwentatze als Möbelfuß (nach +z), Oberkante h."""
    if not voll(): return dreh([(0, 0), (r * 1.1, 0), (r * 1.15, h * 0.35), (r * 0.7, h)], 6, 'metall', c, 1.0).s_(1, 1, 1.15)
    m = kugel(r, 18, 'metall', c, 1.0, sy=0.62).s_(1.0, 1, 1.05).t(0, r * 0.6, 0) + dreh(spline([(r * 0.8, r * 0.5), (r * 0.62, h * 0.7), (r * 0.8, h)], 4), 16, 'metall', c, 1.0)
    for k in range(4): a = (k - 1.5) * 0.42; m = m + kugel(r * 0.36, 12, 'metall', c, 1.0, sy=0.95).s_(0.9, 1, 1.5).r(0, np.degrees(a), 0).t(np.sin(a) * r * 1.0, r * 0.35, np.cos(a) * r * 1.0) + rohr([(np.sin(a) * r * 1.42, r * 0.38, np.cos(a) * r * 1.42), (np.sin(a) * r * 1.62, r * 0.28, np.cos(a) * r * 1.62), (np.sin(a) * r * 1.68, 0.002, np.cos(a) * r * 1.68)], lambda t: r * 0.12 * (1 - t) + 0.0005, 6, 'papier', '#f3e4c0')
    return m


def bretter(w, h, n, d=0.02, stoff='eiche', senkrecht=True, f=0.004, fuge=0.002, c=None, **k):
    """Wand aus n Brettern in xy (Mitte im Ursprung), Vorderseite +z."""
    out = M(); L = (w if senkrecht else h) / n
    for i in range(n):
        q = quader(L - fuge, h, d, stoff, f, 1, c, **k) if senkrecht else quader(w, L - fuge, d, stoff, f, 0, c, **k); p = -((w if senkrecht else h) / 2) + (i + 0.5) * L; out = out + (q.t(p, 0, 0) if senkrecht else q.t(0, p, 0))
    return out


def kurvbrett(xs, unten, oben, d=0.03, f=0.006, stoff='nuss', c=None, senkrecht=False, nx=None, ny=4, skal=1.0, g=0.0):
    """Brett mit geschwungener Ober- und Unterkante: unten(x), oben(x); Mitte in z, Kanten gerundet."""
    x0, x1 = xs; nx = nx or 40; nx = det(nx, 4) if voll() or not S.spar else 6; ny = det(ny, 1); f = f if voll() else min(f, d * 0.2); bs = 2 if voll() else 1; u0 = zuf(); x = np.linspace(x0, x1, nx + 1); yu, yo = unten(x), oben(x); out = M()
    L = yo - yu; X = np.repeat(np.clip(x, x0 + f, x1 - f)[:, None], ny + 1, 1); T = np.linspace(0, 1, ny + 1)[None]; Y = (yu + f)[:, None] + (L - 2 * f)[:, None] * T
    U = uv(stoff, Y if senkrecht else X, X if senkrecht else Y, u0, skal).reshape(-1, 2); F = _g(nx + 1, ny + 1)
    for s in (1, -1): out = out + M(np.stack([X, Y, np.full(X.shape, s * d / 2)], -1).reshape(-1, 3), np.tile([0, 0, float(s)], (X.size, 1)), U + (0 if s > 0 else [0.3, 0]), None, None, F if s > 0 else F[:, ::-1])
    rand = np.concatenate([np.c_[x, yu], np.c_[np.full(ny + 1, x1), yu[-1] + (yo[-1] - yu[-1]) * T[0]][1:], np.c_[x, yo][::-1][1:], np.c_[np.full(ny + 1, x0), yu[0] + (yo[0] - yu[0]) * T[0]][::-1][1:-1]])
    n = len(rand); I, n1, n2 = bau_innen(rand, f); k = n1 + n2; ecke = (n1 * n2).sum(1) < 0.7; k /= np.maximum(np.linalg.norm(k, axis=1, keepdims=True), 1e-9); w = np.linspace(0, np.pi, 2 * bs + 1) if f > 0 else np.array([0, np.pi]); PP, NN, HH, UU = [], [], [], []; s0 = np.r_[0, np.cumsum(np.linalg.norm(np.roll(rand, -1, 0) - rand, axis=1))]
    R = np.vstack([rand, rand[:1]]); I = np.vstack([I, I[:1]]); k = np.vstack([k, k[:1]])
    zz = [(d / 2 - f * (1 - np.sin(a)), 1 - np.cos(a), a) for a in np.linspace(np.pi / 2, 0, bs + 1)] + [(-(d / 2 - f * (1 - np.sin(a))), 1 - np.cos(a), -a) for a in np.linspace(0, np.pi / 2, bs + 1)]
    for z, ein, a in zz: PP.append(np.c_[R + (I - R) * ein, np.full(n + 1, z)]); NN.append(np.c_[-k * np.cos(a), np.full(n + 1, np.sin(a))]); HH.append(np.full(n + 1, 1 + 0.35 * abs(np.sin(2 * a)))); UU.append(uv(stoff, s0, np.full(n + 1, z + d), u0 + 0.5, skal))
    H = np.concatenate(HH); F = _g(len(zz), n + 1); m = M(np.vstack(PP), np.vstack(NN), np.vstack(UU), np.repeat(H[:, None], 3, 1), None, F); fn = np.cross(m.P[F[:, 1]] - m.P[F[:, 0]], m.P[F[:, 2]] - m.P[F[:, 0]])
    if (fn * m.N[F].sum(1)).sum() < 0: m.F = F[:, ::-1]
    out = out + m; out.C = out.C * (1 + zuf(-0.06, 0.06)); out.G = np.full(len(out.P), g); return out.f(c) if c else out


import bau as _b
_g = _b._gitter; bau_innen = _b._innen


def schnecke(r=0.05, um=1.6, d=0.008, c=GOLD, g=1.0, spiegel=False, stoff='metall', n=26):
    """Voluten-Schnörkel in xy."""
    s = spirale(r, r * 0.16, -90, -90 + um * 360, n); m = rohr(s, lambda t: d * (1 - 0.35 * t), 8, stoff, c, g) + kugel(d * 1.5, 10, stoff, c, g).t(*s[-1]); return m.sx() if spiegel else m


def schnecke_flach(r=0.05, um=1.6, d=0.008, c=GOLD, g=1.0, spiegel=False, n=13):
    """Schnörkel als flaches Band (Vorderseite +z), für die Quest: wenige Dreiecke, bleibt aber eine saubere Ranke."""
    t = np.linspace(0, 1, n); w = np.radians(-90 + um * 360 * t); ra = r * (1 - 0.84 * t); s = np.stack([np.cos(w) * ra, np.sin(w) * ra], 1); q = np.gradient(s, axis=0); q = np.stack([-q[:, 1], q[:, 0]], 1) / np.maximum(np.hypot(q[:, 0], q[:, 1]), 1e-9)[:, None]
    b = (d * 1.25 * (1 - 0.35 * t))[:, None]; b[-1] *= 1.5; P = np.concatenate([s[:, :2] + q * b, s[:, :2] - q * b]); P = np.c_[P, np.zeros(2 * n)]; i = np.arange(n - 1); F = np.concatenate([np.stack([i, i + n, i + 1], 1), np.stack([i + 1, i + n, i + n + 1], 1)])
    m = M(P, np.tile([0, 0, 1.0], (2 * n, 1)), uv('metall', P[:, 0], P[:, 1]), None, np.full(2 * n, g), F).f(c); return m.sx() if spiegel else m


def girlande(p0, p1, durch=0.06, r=0.006, stoff='seil', c=KORDEL, n=16):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); t = np.linspace(0, 1, det(n, 5)); P = p0 + (p1 - p0) * t[:, None]; P[:, 1] -= durch * 4 * t * (1 - t); return rohr(P, r, 7, stoff, c)


def quaste(l=0.09, r=0.014, c=KORDEL):
    """Quaste, hängt vom Ursprung nach unten."""
    return kugel(r * 0.75, 12, 'seil', c).t(0, -r * 0.7, 0) + dreh(spline([(r * 0.45, -r * 1.3), (r * 0.95, -r * 2.2), (r * 1.05, -l * 0.7), (r * 1.25, -l), (0, -l * 0.97)][::-1], 3, (1,)), 14, 'seil', c, mod=(lambda th, y: 1 + 0.10 * np.cos(9 * th)) if voll() else None) + dreh([(r * 0.62, -r * 1.75), (r * 0.72, -r * 1.55), (r * 0.62, -r * 1.35)], 12, 'metall', GOLD, 1.0, hart=180)


def flasche(prof, c, fuell, fr=0.6, n=28, korken=True, mat=None):
    """Glasflasche: unten leuchtende Füllung bis zur Höhe fr, darüber farbiges Glas. prof = Außenprofil (r, y) ohne Boden."""
    P = spline([(0, prof[0][1])] + list(prof), 5, (1,)); h = P[:, 1].max(); yf = fr * h
    i = int(np.argmax((P[:, 1] > yf) & (np.arange(len(P)) > 1))); t = (yf - P[i - 1][1]) / max(1e-9, P[i][1] - P[i - 1][1]); X = P[i - 1] + (P[i] - P[i - 1]) * np.clip(t, 0, 1)
    g = dreh(np.vstack([X, P[i:]]), n, 'metall', c, 1.0, hart=60); g.C = np.clip(g.C * 0.9 + 0.10 * lin('#dfe8f0'), 0, 1)
    q = dreh(np.vstack([P[:i], X]), n, 'metall', fuell or c, 1.0, hart=60); k = np.clip(q.P[:, 1:2] / yf, 0, 1); q.C = q.C * (0.50 + 0.75 * k ** 1.5); q = q.stoff(mat) if mat else q; g = g + q
    if voll(): g = g + dreh([(X[0] * 1.004, yf - 0.0008), (X[0] * 1.01, yf), (X[0] * 1.004, yf + 0.0008)], n, 'metall', '#ffffff', 0.5, hart=180)
    if korken: r = prof[-1][0]; g = g + dreh([(0, h - 0.004), (r * 0.9, h - 0.004), (r * 1.02, h + r * 0.5), (r * 0.95, h + r * 1.25), (0, h + r * 1.3)], 14, 'erde', '#ffe0b0')
    return g

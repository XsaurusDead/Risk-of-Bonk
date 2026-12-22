"""Seerosen und Lotus: gekerbte Blätter mit Adern, aufgebogenem Rand und Tropfen, Blüten aus gewölbten Blättern, Knospen."""
from formen import *

GRUENE = [('#5c9c30', '#2f7a34'), ('#78b03a', '#3a8a3c'), ('#4a9040', '#1f6a3a'), ('#98b83c', '#5c8c34'), ('#6a9c44', '#7a6a34')]


def umriss(R, n, kerbe, g, wellig=0.02, lappen=0.0):
    """Umriss in Polarkoordinaten: Winkel ab der Kerbe, Halbmesser. Kerbe = halber Öffnungswinkel in Grad (0 = rundes Lotusblatt)."""
    ph = g.uniform(0, TAU, 3)
    if kerbe <= 0: w = np.linspace(0, TAU, n + 1); r = R * (1 + wellig * np.sin(5 * w + ph[0]) + wellig * 0.6 * np.sin(9 * w + ph[1])); r[-1] = r[0]; return w, r
    k = np.radians(kerbe); a = np.array([0.0, 0.55, 0.92, 1.0, 1.10, 1.45]) * k if S.art != 'q' else np.array([0.0, 0.9, 1.25]) * k; ra = np.array([0.07, 0.10, 0.42, 0.80, 0.95, 1.0]) if S.art != 'q' else np.array([0.07, 0.42, 0.97]); m = np.linspace(a[-1], TAU - a[-1], n + 1); w = np.r_[a[:-1], m, TAU - a[::-1][1:]]; r = np.r_[ra[:-1], np.ones(n + 1), ra[::-1][1:]]
    f = 1 + wellig * np.sin(5 * w + ph[0]) + wellig * 0.6 * np.sin(11 * w + ph[1]) - 0.045 * (1 - np.cos(w)) * 0.5; r = R * r * f; r[-1] = r[0]; return w, r


def blatt(R, seed, farben=GRUENE[0], kerbe=13, rand=0.10, dreh_=0.0, trichter=0.0, welle=0.012, unten='#a85a58', tr=6, tief=0.02, heb=0.0):
    """Schwimmblatt: Mitte im Ursprung, liegt bei y≈0,006. rand = Höhe des aufgebogenen Randes (mal R), trichter: Mitte liegt tiefer (Lotus)."""
    g = np.random.default_rng(seed); n = je(voll=112, pc=26, q=11, pcf=8, qf=6); w, r = umriss(R, n, kerbe, g); q = np.array(je(voll=[0, .10, .2, .3, .4, .5, .6, .68, .76, .83, .89, .94, .975, 1.0], pc=[0, .22, .48, .74, .92, 1.0], q=[0, .55, 1.0], pcf=[0, 1.0], qf=[0, 1.0])); ph = g.uniform(0, TAU, 4); W, Qq = np.meshgrid(w, q, indexing='ij'); rr = r[:, None] * Qq; v = rr / R
    um = np.clip((r / R - 0.75) / 0.25, 0, 1)[:, None]; hebt = 0.55 + 0.30 * np.sin(2 * W + ph[0]) + 0.25 * np.sin(5 * W + ph[1]) + 0.12 * np.sin(9 * W + ph[2]); y = 0.004 + R * (rand * np.clip(hebt, 0.05, 1.2) * Qq ** 9 * um + welle * np.sin(3 * W + ph[3]) * v ** 2 + trichter * (v ** 1.6 - 1) + heb * v ** 2)
    if S.art in ('voll', 'pc'): d = np.abs(((W / TAU + 0.006 * np.sin(W * 7 + 5 * v)) * 20 + 0.5) % 1 - 0.5); y = y - R * 0.010 * np.exp(-(d / 0.12) ** 2) * (1 - v) * np.clip(v * 6, 0, 1) + (R * 0.007 * np.cos((W / TAU) * 40 * np.pi) * v * (1 - v) * 2 if S.art == 'voll' else 0)
    P = np.stack([np.sin(W) * rr, y, np.cos(W) * rr], -1); F = bau._gitter(len(w), len(q)); X = P.reshape(-1, 3); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); F = F[np.linalg.norm(fn, axis=1) > 1e-12]
    if fn[:, 1].sum() < 0: F = F[:, ::-1]
    N = normalen(X, F); U = streif('pad', W / TAU + g.uniform(0, 1), np.clip(v, 0, 1)); f1, f2 = lin(farben[0]), lin(farben[1]); t = np.clip(v + 0.12 * np.sin(4 * W + ph[1]), 0, 1)[..., None]; C = (f1 * (1 - t) + f2 * t) * 1.45 * (1 + 0.10 * np.sin(W * 2 + ph[2]))[..., None]; m = M(X, N, U.reshape(-1, 2), np.clip(C, 0, 1).reshape(-1, 3), np.zeros(len(X)), F)
    # Rand: fällt außen ab, zeigt die rötliche Unterseite und schließt das Blatt unter der Wasserlinie
    o = P[:, -1]; mi = np.stack([np.sin(w), 0 * w, np.cos(w)], 1); tg = np.gradient(o, axis=0); nn = norm(np.cross(tg, [0, 1.0, 0])); nn *= np.sign((nn * mi).sum(1).sum()); ringe = [(0.0, 0.0), (0.006, -0.004), (-0.006, -0.012), (-0.06, None)] if S.art == 'voll' else [(0.0, 0.0), (0.004, -0.006), (-0.05, None)] if S.art == 'pc' else [(0.0, 0.0), (-0.05, None)]; L = []
    for a, b in ringe: p = o + nn * a * R; p[:, 1] = np.minimum(o[:, 1] - 0.004, -tief if trichter == 0 else o[:, 1] - 0.10 * R) if b is None else o[:, 1] + b * R; L.append(p)
    K = np.stack(L, 1); Fk = bau._gitter(len(w), len(ringe)); Xk = K.reshape(-1, 3); fk = np.cross(Xk[Fk[:, 1]] - Xk[Fk[:, 0]], Xk[Fk[:, 2]] - Xk[Fk[:, 0]])
    if (fk * nn.repeat(len(ringe), 0)[Fk[:, 0]]).sum() < 0: Fk = Fk[:, ::-1]
    c = lin(unten); Ck = np.stack([np.repeat(np.clip(c * h, 0, 1)[None], len(w), 0) for h in ([1.5, 1.3, 1.0, 0.7] if len(ringe) == 4 else [1.5, 1.2, 0.7] if len(ringe) == 3 else [1.35, 0.7])], 1); m = m + M(Xk, normalen(Xk, Fk), streif('pad', np.repeat(w[:, None] / TAU, len(ringe), 1), 0.55).reshape(-1, 2), Ck.reshape(-1, 3), np.zeros(len(Xk)), Fk)
    if trichter and S.art != 'q': u = M(X.copy(), -N, m.U[:len(X)], np.clip(C * [0.85, 0.95, 0.75], 0, 1).reshape(-1, 3), np.zeros(len(X)), F[:, ::-1]); m = m + u.t(0, -0.002, 0)
    elif trichter: m = m + M(X.copy(), -N, m.U[:len(X)], np.clip(C * 0.8, 0, 1).reshape(-1, 3), np.zeros(len(X)), F[:, ::-1])
    z = je(voll=tr, pc=max(0, tr // 3), q=0)
    if z: wi = g.uniform(0.6, TAU - 0.6, z); ra = R * g.uniform(0.15, 0.82, z); D = []; [D.append(X[np.argmin(((X - [np.sin(a) * b, 0, np.cos(a) * b]) ** 2 * [1, 0, 1]).sum(1))]) for a, b in zip(wi, ra)]; m = m + tropfen(np.array(D) - [0, 0.0006, 0], R * g.uniform(0.014, 0.038, z))
    return m.r(0, dreh_, 0)


def schaukel(k, g, h=0.004, grad=1.6): w = g.uniform(0, TAU); return Motion('starr', osc=grad * g.uniform(0.8, 1.25), osc_c=2 + k % 3, axis=(np.cos(w), 0, np.sin(w)), bob=h, bob_c=2 + (k + 1) % 3, ph=(k * 0.37) % 1)


def staubgefaesse(r, h, n, seed, c=('#f0a010', '#ffe060'), mat='bluet', y=0.0, stempel='#ffd23c'):
    g = np.random.default_rng(seed); z = je(voll=n, pc=n // 3, q=7); lagen = je(voll=3, pc=2, q=1); m = M()
    for j in range(lagen): k = max(5, z // lagen); w = np.arange(k) * TAU / k + j * 0.4; q = 1 - 0.28 * j; d = np.stack([np.cos(w), np.zeros(k), np.sin(w)], 1); m = m + blaetter(d * r * 0.45 * q + [0, y, 0], norm(d * (0.62 - 0.2 * j) + [0, 1.0, 0]), norm(-d + [0, 0.5, 0]), h * g.uniform(0.85, 1.1, k), r * je(voll=0.16, pc=0.26, q=0.5), rampe(c, g.uniform(0.3, 1, k)), 'lanze', je(voll=2, pc=1, q=0), 'bluete', mat, 0.4, g, haeng=-0.35, verl=(0.75, 1.25))
    return m + kugel(r * 0.42, je(voll=16, pc=8, q=5) / max(S.q, 1e-6), 'pilz', stempel, sy=0.55).stoff(mat).t(0, y + h * 0.10, 0)


def seerosenbluete(a, p, R, seed, farben, innen, mat='bluet', cyc=2, staub=('#f0a010', '#ffe060'), offen=1.0, kelch='#5c8a3c'):
    """Offene Blüte in vier Kränzen; jeder Kranz atmet mit eigener Phase, die ganze Blüte schwimmt mit."""
    g = np.random.default_rng(seed); L = [(8, 1.00, 0.50, 8, farben, 0.30, 0.0), (9, 0.94, 0.46, 26, farben, 0.18, 0.35), (8, 0.80, 0.38, 48, innen, 0.05, 0.1), (7, 0.56, 0.24, 64, innen, 0.0, 0.5)]; L = L if S.art != 'q' else [(7, 1.0, 0.52, 12, farben, 0.25, 0.0), (6, 0.80, 0.44, 42, innen, 0.05, 0.45)]; p = np.asarray(p, float)
    if S.art != 'q': a.teil(kranz(5, R * 0.98, R * 0.40, 2, [kelch, '#8cb45c', '#c88a7c'], seed + 9, 0.4, r0=R * 0.05, y=-R * 0.02, stoff='blatt', mat='bluet', rueck=0.35).t(*p), tuple(p), Motion('starr', bob=0.004, bob_c=3))
    for k, (n, l, b, auf, fa, ru, dr) in enumerate(L): a.teil(kranz(n, R * l, R * b, auf * offen + (1 - offen) * 60, fa, seed + k, 0.55, r0=R * 0.06, y=R * (0.02 + 0.035 * k), mat=mat, rueck=ru, dreh_=dr).t(*p), tuple(p), Motion('starr', smin=1 - 0.045 - 0.01 * k, smax=1.045 + 0.01 * k, sy=-1.2, s_c=cyc, bob=0.004, bob_c=3, ph=0.0))
    a.teil(staubgefaesse(R * 0.46, R * 0.44, 54, seed + 20, staub, mat, R * 0.10).t(*p), tuple(p), Motion('starr', bob=0.004, bob_c=3, osc=2.0, osc_c=cyc, axis=(1, 0, 0.4)))


def knospe(a, p, R, h, seed, farben, neig=(0.12, 0.05), kelch=('#3c6a30', '#7ca850', '#c4a060'), mat='bluet', stielc=('#6a4038', '#7ca048')):
    p = np.asarray(p, float); m = knospenform(R, R * 3.0, farben, kelch, seed, mat).t(0, -R * 0.1, 0)
    m = m.r(neig[1] * 90, 0, -neig[0] * 90).t(p[0] + neig[0] * h, p[1] + h, p[2] + neig[1] * h) + rohr(spline([p - [0.02, 0.06, 0], p + [neig[0] * h * 0.3, h * 0.5, neig[1] * h * 0.3], p + [neig[0] * h * 1.02, h * 1.02, neig[1] * h * 1.02]], je(voll=8, pc=3, q=2)), R * 0.20, je(voll=14, pc=7, q=4) / max(S.q, 1e-6), 'pilz', stielc[1], zu=False); a.teil(m, tuple(p), Motion('starr', osc=2.6, osc_c=3, axis=(0.4, 0, 1), bob=0.003, bob_c=2, ph=0.3))


def pads(a, L, seed, farben=None, **k):
    g = np.random.default_rng(seed)
    for i, (x, z, R, dr) in enumerate(L):
        m = blatt(R, seed + i, (farben or GRUENE)[(seed + i * 2) % len(farben or GRUENE)], dreh_=dr, rand=g.uniform(0.035, 0.09), tr=int(9 * R / 0.2), **k); o = 0.0012 * (i % 4); a.teil(m.t(x, o, z), (x, 0, z), schaukel(i, g))
        if S.art == 'voll': a.teil(rohr(spline([(x, 0.002, z), (x * 0.9, -0.10, z * 0.9), (x * 0.55, -0.26, z * 0.55), (x * 0.3, -0.36, z * 0.3)], 6), 0.0055, 8, 'halm', '#8a5a48', zu=False), (x, 0, z), None)


ROSA = ['#ffffff', '#ffeaf0', '#ff9cc0']; ROSA2 = ['#ffffff', '#fff2f4', '#ffb4cc']
P1 = [(0.0, 0.02, 0.23, 20), (0.34, 0.16, 0.18, 130), (-0.27, 0.26, 0.17, 250), (0.10, -0.34, 0.19, 200), (-0.33, -0.13, 0.15, 300)]
P2 = [(-0.10, 0.10, 0.24, 160), (0.31, -0.02, 0.20, 60), (0.10, 0.40, 0.17, 10), (-0.42, -0.10, 0.17, 280), (0.02, -0.30, 0.18, 210), (0.42, 0.33, 0.13, 100), (-0.30, 0.40, 0.12, 330)]
P3 = [(0.0, 0.0, 0.22, 90), (0.33, 0.12, 0.15, 200), (-0.18, 0.31, 0.16, 330)]


@modell('Seerose_1', 'Seerosenblätter', 'Seerosen', None, ao=0.12, boden=False, note='Jedes Blatt schaukelt für sich; Tropfen auf den Blättern')
def seerose1(a): pads(a, P1, 11)


@modell('Seerose_2', 'Seerose mit offener Blüte', 'Seerosen', None, ao=0.12, boden=False, note='Blüte öffnet und schließt sich leicht, Blätter schaukeln versetzt')
def seerose2(a): pads(a, P2, 21); seerosenbluete(a, (0.17, 0.02, 0.18), 0.155, 25, ROSA, ROSA2)


@modell('Seerose_3', 'Seerose mit Knospe', 'Seerosen', None, ao=0.12, boden=False, note='Knospe wiegt sich auf ihrem Stiel')
def seerose3(a): pads(a, P3, 31); knospe(a, (0.13, 0.0, 0.24), 0.034, 0.10, 33, ['#ffd0e0', '#ff9cc0', '#f0608c'])


@modell('Seerose_Blau', 'Blaue Nachtblüte', 'Seerosen', None, ao=0.12, boden=False, note='Leuchtet im Dunkeln, atmet; Blätter bläulich mit hellen Tropfen')
def seerose_blau(a):
    pads(a, [(0.0, 0.0, 0.23, 40), (0.34, 0.12, 0.17, 150), (-0.30, 0.20, 0.18, 270), (0.08, -0.33, 0.16, 190)], 41, [('#3c8a78', '#1c5a6a'), ('#4a9c80', '#24687c'), ('#2f7a74', '#1a4a62')], unten='#4c3a8a'); seerosenbluete(a, (0.05, 0.016, 0.12), 0.165, 45, ['#b4ecff', '#3c84f0', '#2a3cd8'], ['#e4fbff', '#6cc0ff', '#3460ec'], 'nacht', 2, ('#7cf0e0', '#f0fff0'), kelch='#2c6a70')
    knospe(a, (-0.12, 0.0, 0.33), 0.026, 0.085, 47, ['#7cc4ff', '#3a6cf0', '#2c34c8'], kelch=('#1c4a50', '#3c8a80', '#6cb0b0'), mat='nacht')
    if S.art != 'q':
        g = np.random.default_rng(48)
        for k in range(je(voll=9, pc=4)): w = k * GOLDW; r = 0.06 + 0.10 * g.uniform(); p = (0.05 + np.cos(w) * r, 0.17, 0.12 + np.sin(w) * r); a.teil(kugel(0.0045, je(voll=8, pc=4) / S.q, 'weiss', '#a8f4ff').stoff('leucht').t(*p), p, Motion('funken', bob=0.11, bob_c=2 + k % 3, smax=1.0, ph=k * 0.23 % 1))


@modell('Lotus_Rosa', 'Rosa Lotus', 'Seerosen', None, ao=0.25, boden=False, note='Für die Oase: Blüte und große Blätter auf Stielen über dem Wasser, schwanken und atmen')
def lotus(a):
    g = np.random.default_rng(61); ST = ('#5c8a40', '#8cb85c')
    for k, (x, z, h, R, nx, nz) in enumerate([(-0.24, -0.10, 0.44, 0.30, -10, 8), (0.27, -0.20, 0.58, 0.27, 9, -10), (0.05, 0.28, 0.24, 0.24, 14, 6), (-0.36, 0.30, 0.02, 0.20, 0, 0)]):
        m = blatt(R, 63 + k, [('#7cbc58', '#3c8c50'), ('#68ac50', '#2f8048'), ('#94c45c', '#4c9450')][k % 3], kerbe=0, rand=0.10, trichter=0.20 if h > 0.1 else 0, welle=0.05 if h > 0.1 else 0.012, unten='#7cae64' if h > 0.1 else '#8a5a4c', tr=12).r(nx, 0, nz).t(x, h + (R * 0.20 if h > 0.1 else 0), z)
        if h > 0.1: m = m + rohr(spline([(x * 0.45, -0.12, z * 0.45), (x * 0.7, h * 0.45, z * 0.62), (x, h + 0.004, z)], je(voll=10, pc=4, q=2)), lambda t: 0.013 - 0.004 * t, je(voll=14, pc=7, q=4) / max(S.q, 1e-6), 'pilz', ST[1], zu=False)
        if h > 0.1 and S.art == 'voll': A = spline([(x * 0.45, -0.12, z * 0.45), (x * 0.7, h * 0.45, z * 0.62), (x, h, z)], 6); m = m + sum((dreh([(0, 0.010), (0.0022, 0), (0.0026, -0.002)], 6, 'halm', '#a8843c').r(0, 0, -90).r(0, -np.degrees(w), 0).t(*(bei(A, t) + np.array([np.cos(w), 0, np.sin(w)]) * (0.012 - 0.004 * t))) for t, w in zip(np.linspace(0.2, 0.95, 26), np.arange(26) * GOLDW)), M())
        w = np.arctan2(z, x); a.teil(m, (x * 0.45, -0.05, z * 0.45), Motion('starr', osc=1.6 if h > 0.1 else 1.2, osc_c=2 + k % 2, axis=(np.sin(w), 0, -np.cos(w)), ph=k * 0.31))
    H = 0.78; R = 0.17; top = np.array([0.03, H, 0.02]); st = rohr(spline([(0, -0.12, 0), (0.035, H * 0.5, 0.0), tuple(top)], je(voll=12, pc=4, q=2)), lambda t: 0.014 - 0.004 * t, je(voll=14, pc=7, q=4) / max(S.q, 1e-6), 'pilz', ST[1], zu=False); mo = lambda **q: Motion('starr', osc=1.3, osc_c=2, axis=(0.5, 0, 1), **q); a.teil(st, (0, -0.05, 0), mo()); rosa = ['#fff6e8', '#ffb8d0', '#f0508c']
    lag = [(8, 1.02, 0.86, 14, 0.15), (8, 1.00, 0.84, 38, -0.15), (6, 0.90, 0.78, 58, -0.45)] if S.art != 'q' else [(7, 1.02, 0.92, 18, 0.1), (5, 0.94, 0.90, 48, -0.3)]; bl = M()
    for k, (n, l, b, auf, ru) in enumerate(lag): bl = bl + kranz(n, R * l, R * b, auf, rosa, 71 + k, 0.75, r0=R * 0.10, y=0.012 * k, rueck=ru, dreh_=k * 0.4)
    nn = je(voll=30, pc=12, q=7) / max(S.q, 1e-6); kopf = dreh(spline([(0.020, 0.0), (0.036, 0.035), (0.046, 0.062), (0.044, 0.068), (0, 0.066)], 3, ecken=(2,)), nn, 'pilz', '#d8d85c', hart=40).stoff('bluet') + staubgefaesse(R * 0.36, R * 0.42, 60, 75, y=0.01).t(0, 0, 0)
    if S.art == 'voll': kopf = kopf + sum((kugel(0.0045, 8, 'pilz', '#8a9c3c').t(np.cos(i * GOLDW) * 0.036 * np.sqrt((i + 0.3) / 14), 0.067, np.sin(i * GOLDW) * 0.036 * np.sqrt((i + 0.3) / 14)) for i in range(14)), M()).stoff('bluet')
    a.teil((bl + kopf).t(*top), (0, -0.05, 0), mo()); knospe(a, (-0.10, -0.05, 0.10), 0.040, 0.50, 77, ['#ffe0ec', '#ff9cc0', '#e84c88'], neig=(-0.10, 0.10), kelch=('#6a9a4c', '#a8c86c', '#f0a0b0'), stielc=ST)

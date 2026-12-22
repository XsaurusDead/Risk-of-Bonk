"""Am Ufer: nasse Steine mit Moos, Treibholz mit Trieb, Rohrkolben, Steg mit Laterne, Ruderboot. Wasserlinie bei y = 0."""
from formen import *
from gestein import brocken, MOOS
from grund import leihen
D_ = leihen('m_dorf'); PF = leihen('m_pflanzen'); HA = leihen('m_haeuser')
holz, nieten, EI, EI2 = D_.holz, D_.nieten, D_.EI, D_.EI2
GRAU, GRAU2, BRAUN = '#d8c8b4', '#b8a48e', '#a07c5c'
def je_n(v, p, q): return je(voll=v, pc=p, q=q) / max(S.q, 1e-6)


def nass(m, y1=0.05, dunkel=0.50, seed=1, alge=0.5, glanz=0.45):
    """Nasser Saum an der Wasserlinie: darunter dunkel und grünlich, darüber trocken; feuchte Kante glänzt."""
    n = rauschen(m.P, 14.0, seed, 2) * 0.018 if len(m.P) else 0; w = np.clip((y1 + n - m.P[:, 1]) / 0.035, 0, 1); al = np.clip(1 - np.abs(m.P[:, 1] - 0.004 - n * 0.5) / 0.022, 0, 1) * alge; C = m.C * (1 - w[:, None] * (1 - dunkel)); hell = C.mean(1, keepdims=True); m.C = np.clip(C * (1 - al[:, None]) + lin('#5c8a34') * hell * 3.2 * al[:, None], 0, 1); m.G = np.maximum(m.G, w * glanz); return m


# ---------------------------------------------------------------- Steine
STEINF = [('#a8a49c', '#87909a'), ('#9a948c', '#b4a894'), ('#8a92a0', '#a4a8ac'), ('#b0a496', '#8e8a88')]


def ufersteine(a, L, seed, gras=(), farn=()):
    g = np.random.default_rng(seed)
    for i, (x, z, r, h, mo) in enumerate(L):
        c = STEINF[(seed + i) % 4]; m = brocken((r, h, r * g.uniform(0.74, 0.95)), seed * 10 + i, je(voll=34 if r > 0.2 else 24, pc=19 if r > 0.2 else 14, q=12 if r > 0.2 else 7), 3.2, 5, 0.35, (0.86, 1.08), 0.030, c[0], c[1], moos=MOOS if mo else None, mh=mo or 0, unten=0.0, moosdick=0.055 if mo and S.art != 'q' else 0, nmin=3, hell=0.18, mat='atlas').r(0, g.uniform(0, 360), g.uniform(-8, 8)); m = nass(m.t(x, h * 0.42, z), 0.075 + 0.025 * g.uniform(), 0.40, seed=seed + i); a += m
        if S.art == 'voll' and mo:   # Moospolster mit Sporenkapseln
            i_ = np.flatnonzero((m.N[:, 1] > 0.80) & (m.P[:, 1] > h * 0.8)); k = g.choice(i_, min(26, len(i_)), replace=False) if len(i_) else []; a += sum((rohr([m.P[q], m.P[q] + [g.normal(0, 0.006), 0.028, g.normal(0, 0.006)]], 0.0009, 4, 'halm', '#b0823c', zu=False) + kugel(0.0026, 6, 'pilz', '#c8642c', sy=1.7).t(*(m.P[q] + [0, 0.029, 0])) for q in k), M())
    for k, (x, y, z, h) in enumerate(gras): n = je(voll=26, pc=12, q=6); w = np.arange(n) * GOLDW; a.wiege(halme(np.stack([np.cos(w) * 0.03, 0 * w, np.sin(w) * 0.03], 1) + [x, y, z], np.stack([np.cos(w), 0 * w, np.sin(w)], 1), h * g.uniform(0.55, 1.1, n), 0.012 * je(voll=1, pc=1.3, q=1.9), ['#2c5e24', '#5e9e34', '#a2d058', '#e6f8a0'], 0.55, seed=k), (x, y, z), 2.4, 2 + k % 3, ph=k * 0.3)
    for k, (x, y, z, l) in enumerate(farn): D2 = Ding('t', '', ''); PF.wedel(D2, je(voll=6, pc=5, q=3), l, ['#1c5a24', '#3c9038', '#78c850', '#c8f088'], 90 + k, 0.55, 0.6, l * 0.24, 11); [a.wiege(w_['m'].t(x, y, z), (x, y, z), 1.6, 2 + j % 3, tuple(w_['mo'].axis), ph=j * 0.21 % 1) for j, w_ in enumerate(D2.wiegt)]


@modell('Ufersteine_1', 'Ufersteine mit Moos', 'Ufer', None, ao=0.3, boden=False, note='Rund gewaschen, nasser Saum an der Wasserlinie, Gras und Farn wiegen sich')
def ufersteine1(a): ufersteine(a, [(0.0, 0.0, 0.34, 0.24, 0.42), (0.43, 0.16, 0.22, 0.15, 0.55), (-0.40, 0.14, 0.20, 0.13, None), (0.16, 0.36, 0.13, 0.085, None), (-0.17, 0.36, 0.11, 0.07, None), (0.36, -0.20, 0.17, 0.14, 0.5), (-0.33, -0.18, 0.15, 0.12, 0.45), (0.56, 0.38, 0.075, 0.05, None)], 3, gras=[(0.22, 0.10, 0.16, 0.26), (-0.24, 0.08, 0.10, 0.22), (0.16, 0.12, -0.24, 0.30)], farn=[(-0.16, 0.16, -0.24, 0.30)])


@modell('Ufersteine_2', 'Steinband am Ufer', 'Ufer', None, ao=0.3, boden=False, note='Zum Aneinanderreihen, 1,8 m breit; nasser Saum, Moos, Gras')
def ufersteine2(a): ufersteine(a, [(-0.74, 0.02, 0.22, 0.15, 0.5), (-0.40, -0.06, 0.25, 0.18, 0.40), (-0.02, 0.03, 0.21, 0.13, None), (0.34, -0.05, 0.26, 0.19, 0.45), (0.73, 0.03, 0.22, 0.14, 0.55), (-0.56, 0.24, 0.10, 0.06, None), (-0.20, 0.24, 0.12, 0.075, None), (0.16, 0.22, 0.09, 0.055, None), (0.52, 0.24, 0.115, 0.07, None), (0.87, 0.25, 0.07, 0.045, None)], 5, gras=[(-0.58, 0.06, -0.12, 0.26), (0.15, 0.06, -0.08, 0.24), (0.55, 0.06, -0.12, 0.28)])


# ---------------------------------------------------------------- Treibholz
@modell('Treibholz', 'Treibholz mit jungem Trieb', 'Ufer', None, ao=0.3, boden=False, note='Dümpelt auf dem Wasser; Trieb und Gras wiegen sich')
def treibholz(a):
    g = np.random.default_rng(51); pf = np.array([(-0.95, 0.015, 0.05), (-0.55, 0.055, -0.02), (-0.05, 0.045, 0.05), (0.45, 0.075, 0.00), (0.88, 0.16, -0.10)]); ra = [0.105, 0.125, 0.115, 0.095, 0.050]; mo = dict(osc=1.1, osc_c=2, axis=(1, 0, 0.25), bob=0.009, bob_c=3); m = stamm(pf, ra, 40, 'rinde', '#b49a80', rille=0.10, seg=12, seed=52, dunkel=1.0, zu=True, mat='atlas')
    def ast(P, R, n=22, s=1): return stamm(P, R, n, 'rinde', '#a88c70', rille=0.08, seg=8, seed=s, dunkel=1.0, zu=True, mat='atlas')
    m = m + ast([(0.30, 0.08, 0.02), (0.44, 0.21, 0.10), (0.50, 0.34, 0.22), (0.62, 0.44, 0.27)], [0.055, 0.042, 0.030, 0.014], 20, 53) + ast([(0.50, 0.34, 0.22), (0.46, 0.44, 0.26), (0.47, 0.52, 0.31)], [0.020, 0.014, 0.006], 12, 54) + ast([(-0.42, 0.08, 0.04), (-0.46, 0.13, 0.17), (-0.50, 0.15, 0.24)], [0.045, 0.036, 0.028], 16, 55) + ast([(0.62, 0.10, -0.05), (0.70, 0.06, -0.20), (0.84, 0.09, -0.32)], [0.034, 0.022, 0.008], 14, 56)
    if S.art == 'voll':   # abgesplitterte Fasern am Bruch
        for k in range(26): w = k * GOLDW; r = 0.095 * np.sqrt((k + 0.4) / 26); p = np.array([-0.94, 0.015 + np.cos(w) * r, 0.05 + np.sin(w) * r]); l = g.uniform(0.03, 0.10); m = m + rohr([p, p + [-l * 0.6, 0, 0], p + [-l, g.normal(0, 0.006), g.normal(0, 0.006)]], lambda t: 0.010 * (1.02 - t), 6, 'eiche', '#e0c09c', zu=False)
    m = nass(m, 0.040, 0.52, 57, 0.6); teil = lambda q, **k: a.teil(q, (0, 0, 0), Motion('starr', **mo), **k)
    # Moospolster auf der Oberseite: eigene, abgehobene Haut
    n_ = m.N; h = np.clip((n_[:, 1] - 0.35 + 0.45 * rauschen(m.P, 5.0, 58, 2)) * 2.4, 0, 1) * np.clip((m.P[:, 1] - 0.05) / 0.03, 0, 1) * np.clip((0.42 - m.P[:, 0]) / 0.25, 0, 1); keep = (h[m.F] > 0.15).all(1) if len(m.F) else []
    if np.any(keep): F2 = m.F[keep]; P2 = m.P + n_ * (0.020 * h * (1 + 0.6 * rauschen(m.P, 60, 59, 1)) - 0.003)[:, None]; i, inv = np.unique(F2, return_inverse=True); F2 = inv.reshape(-1, 3); P2 = P2[i]; N2 = normalen(P2, F2); q = wuerfeluv(P2, N2, F2, 'moos', 1.0); q.C = np.clip(rampe(MOOS, 0.40 + 0.35 * q.N[:, 1] + 0.35 * rauschen(q.P, 26, 60, 2)), 0, 1); m = m + q
    teil(m, name=asset.PFX + a.name + '_Stamm')
    for x, y, z, w, r in ((-0.20, 0.09, 0.155, 0, 0.075), (-0.08, 0.055, 0.165, 8, 0.055), (-0.28, 0.045, 0.14, -14, 0.050)): teil(PF.konsole((x, y, z), w, r, 0.018, '#e8a85c', '#fff0c8', 865 + int(r * 1000)))
    st = M(); A = np.array([(0.02, 0.13, 0.03), (0.03, 0.26, 0.05), (0.00, 0.38, 0.03), (0.02, 0.47, 0.04)]); st = st + stiel(A, 0.0075, 0.003, ('#7a5a34', '#8cc04c'), 10, 5, mat='laub'); n = je(voll=11, pc=8, q=5); t = np.linspace(0.30, 1.0, n); w = np.arange(n) * GOLDW; P = np.stack([bei(A, x) for x in t]); D = np.stack([np.cos(w), 0.45 + 0.5 * t, np.sin(w)], 1); st = st + blaetter(P, D, norm(np.stack([-np.cos(w) * 0.5, np.ones(n), -np.sin(w) * 0.5], 1)), 0.135 * (1.15 - 0.45 * t) * je(voll=1, pc=1, q=1.3), 0.070 * (1.1 - 0.4 * t) * je(voll=1, pc=1, q=1.3), rampe(['#4a9434', '#84cc4c', '#d0f484'], 0.25 + 0.6 * t), 'spitz', je(voll=3, pc=2, q=1), 'blatt', 'laub', 0.35, g, haeng=0.3)
    teil(st, name=asset.PFX + a.name + '_Trieb')


# ---------------------------------------------------------------- Rohrkolben
@modell('Rohrkolben_Gruppe', 'Schilf mit Rohrkolben', 'Ufer', None, ao=0.3, boden=False, schatten=False, note='Dichtes Schilf, Kolben schwanken im Wind, vier Bündel versetzt')
def rohrkolben(a):
    g = np.random.default_rng(71); BL = ['#2f6a34', '#5c9a3c', '#a0c858', '#eef4a4']; bl_n, ko_n = je(voll=26, pc=13, q=6), je(voll=5, pc=4, q=2)
    for b, (bx, bz, hf) in enumerate(((-0.20, -0.10, 1.0), (0.20, -0.14, 1.08), (0.02, 0.18, 0.92), (0.30, 0.16, 0.80), (-0.30, 0.20, 0.76))[:je(voll=5, pc=5, q=4)]):
        w = np.arange(bl_n) * GOLDW + b; q = 0.17 * np.sqrt((np.arange(bl_n) + 0.4) / bl_n); P = np.stack([bx + np.cos(w) * q, np.full(bl_n, -0.16), bz + np.sin(w) * q], 1); R = norm(np.stack([np.cos(w), 0 * w, np.sin(w)], 1) + g.normal(0, 0.4, (bl_n, 3)) * [1, 0, 1]); h = 1.62 * hf * g.uniform(0.62, 1.05, bl_n); m = halme(P, R, h, je(voll=0.026, pc=0.036, q=0.054) * g.uniform(0.8, 1.2, bl_n), BL, g.uniform(0.08, 0.42, bl_n), je(voll=12, pc=6, q=3), seed=72 + b, dreh_=0.5, falz=0.3)
        knick = g.integers(0, bl_n, je(voll=3, pc=1, q=0))   # geknickte, vergilbte Blätter
        for k in knick: p = P[k] + [0, 0, 0]; e = p + np.array([0, h[k] * 0.55, 0]) + R[k] * 0.06; m = m + halme(e[None] - [0, 0.01, 0], R[k:k + 1], 0.12, 0.028, ['#a89040', '#d8c068', '#f0e0a0'], 2.6, 6, seed=k, nick=0.4)
        for k in range(ko_n):
            v = b * 1.3 + k * GOLDW; r = 0.05 + 0.09 * g.uniform(); p = np.array([bx + np.cos(v) * r, -0.16, bz + np.sin(v) * r]); H = 1.86 * hf * g.uniform(0.78, 1.04); n = np.array([np.cos(v), 0, np.sin(v)]) * H * g.uniform(0.04, 0.13); A = np.array([p, p + [0, H * 0.4, 0] + n * 0.15, p + [0, H * 0.75, 0] + n * 0.55, p + [0, H, 0] + n]); m = m + stiel(A, 0.0085, 0.0045, ('#5a8a34', '#c8c070'), 9, 6, stoff='pilz'); ax = norm(A[-1] - A[-2]); e = bei(A, 0.885); l = 0.105 * g.uniform(0.85, 1.15); X = PF._zu(ax)
            pf = spline([(0, -l), (0.016, -l * 0.97), (0.0235, -l * 0.82), (0.0245, 0), (0.0235, l * 0.82), (0.015, l * 0.97), (0, l)], 3) if S.art != 'q' else [(0, -l), (0.026, -l * 0.75), (0.026, l * 0.75), (0, l)]; c = dreh(pf, je_n(26, 10, 5), 'samt', None, hart=180, mod=(lambda w_, y: 1 + 0.018 * np.sin(w_ * 13 + y * 260)) if S.art == 'voll' else None); c.C = np.clip(rampe(['#5c3018', '#8a4a24', '#b06a38'], 0.45 + 0.5 * c.P[:, 1] / l * 0.5 + 0.2 * c.N[:, 0]), 0, 1); m = m + c.mat(X).t(*e).stoff('gras')
            if S.art != 'q': s_ = dreh([(0.0062, 0), (0.0095, 0.05), (0.0065, 0.10), (0, 0.13)], je_n(10, 5, 3), 'stroh' if 'stroh' in STREIFEN else 'halm', '#e0c878', hart=180).mat(X).t(*(e + ax * (l + 0.012))); m = m + s_.stoff('gras')
        a.wiege(m, (bx, -0.16, bz), 2.6, 2 + b % 3, (np.sin(b * 1.7), 0, np.cos(b * 1.7)), ph=b * 0.23)
    n = je(voll=30, pc=14, q=6); w = np.arange(n) * GOLDW; q = 0.42 * np.sqrt((np.arange(n) + 1) / n); a.wiege(halme(np.stack([np.cos(w) * q, 0 * w - 0.05, np.sin(w) * q * 0.85], 1), np.stack([np.cos(w), 0 * w, np.sin(w)], 1), g.uniform(0.25, 0.60, n), je(voll=0.012, pc=0.017, q=0.030), BL, 0.5, seed=79), (0, 0, 0), 3.0, 3, ph=0.5)


# ---------------------------------------------------------------- Seil, Steg
def seil(A, r=0.012, c='#ecd09a'):
    """Geschlagenes Seil: in der vollen Fassung drei gewundene Litzen."""
    A = np.asarray(A, float)
    if S.art != 'voll': return rohr(A, r, je_n(8, 6, 4), 'seil', c, skal=0.7)
    l = np.linalg.norm(np.diff(A, axis=0), axis=1).sum(); n = max(24, int(l / r * 1.6)); B = np.stack([bei(A, t) for t in np.linspace(0, 1, n)]); t = norm(np.gradient(B, axis=0)); u = np.where(np.abs(t[:, 1:2]) > 0.9, [1.0, 0, 0], [0, 1.0, 0]); x = norm(np.cross(u, t)); y = np.cross(t, x); w = np.linspace(0, l / (r * 7.0) * TAU, n); return sum((rohr(B + (x * np.cos(w + k * TAU / 3)[:, None] + y * np.sin(w + k * TAU / 3)[:, None]) * r * 0.48, r * 0.60, 7, 'seil', c, skal=0.5) for k in range(3)), M())


def durchhang(p, q, d=0.10, n=14): t = np.linspace(0, 1, n)[:, None]; return np.asarray(p, float) * (1 - t) + np.asarray(q, float) * t - [0, 1.0, 0] * (4 * d * t * (1 - t))
def wicklung(p, r, n=3, d=0.012, c='#ecd09a'): n = min(n, je(voll=9, pc=9, q=2)); d = d * je(voll=1, pc=1, q=1.4); w = np.linspace(0, n * TAU, je(voll=20 * n, pc=9 * n, q=5 * n)); return rohr(np.stack([p[0] + np.cos(w) * (r + d * 0.7), p[1] + (w / TAU - n / 2) * d * 1.9, p[2] + np.sin(w) * (r + d * 0.7)], 1), d, je_n(9, 6, 3), 'seil', c, skal=0.6)


def pfosten(x, z, h, r=0.068, tief=-0.85, seed=1, kappe=True):
    g = np.random.default_rng(seed); x1, z1 = x + g.normal(0, 0.008), z + g.normal(0, 0.008); m = stamm([(x, tief, z), (x, 0.0, z), (x1, h, z1)], [r * 1.05, r, r * 0.94], 30, 'eiche', '#c8a888', rille=0.035, seg=8, seed=seed, dunkel=1.0, zu=False, mat='atlas')
    k = dreh([(r * 0.95, h - 0.004), (r * 0.88, h + 0.014), (r * 0.55, h + 0.026), (0, h + 0.030)] if kappe else [(r * 0.95, h), (0, h)], je_n(30, 12, 6), 'eiche', '#f0d4b0', hart=35, laengs=False).t(x1, 0, z1); m = nass(m + k, 0.06, 0.48, seed, 0.75)
    if S.art != 'q':   # Algenbart an der Wasserlinie
        n = je(voll=26, pc=7); w = np.arange(n) * TAU / n + g.uniform(-0.1, 0.1, n); d = np.stack([np.cos(w), 0 * w, np.sin(w)], 1); m = m + blaetter(np.array([x, 0.028, z]) + d * r * 1.03, np.array([0, -1.0, 0]) + d * 0.16, d, g.uniform(0.05, 0.11, n), 0.022 * je(voll=1, pc=2.2), rampe(['#2c5a24', '#5c9434', '#94c050'], g.uniform(0, 1, n)), 'lanze', je(voll=2, pc=0), 'moos', 'atlas', 0.8, g, haeng=0.05)
    return m


@modell('Steg', 'Holzsteg mit Laterne', 'Ufer', None, ao=0.45, boden=False, note='3 m lang (Ufer bei -Z, Wasser bei +Z), Trittfläche bei y = 0,40; Laterne pendelt und leuchtet')
def steg(a):
    g = np.random.default_rng(81); B = 1.10; yo = 0.40; n = 17; l = 3.0 / n; ST = [(-1.32, 0.43), (0.02, 0.43), (1.36, 0.98)]
    for k, (z, h) in enumerate(ST):
        for sg in (-1, 1): a += pfosten(sg * (B / 2 + 0.02), z, h if not (k == 2 and sg > 0) else 1.62, seed=82 + 2 * k + (sg > 0))
        a += holz((-B / 2 - 0.10, yo - 0.105, z + 0.085), (B / 2 + 0.10, yo - 0.105, z + 0.085), 0.085, 0.055, GRAU2, n=(0, 0, 1), krumm=0.006)
        if S.art != 'q': a += holz((-B / 2 - 0.05, -0.16, z - 0.075), (B / 2 + 0.05, yo - 0.13, z - 0.075), 0.055, 0.030, BRAUN)
        a += nieten([((sg * (B / 2 + 0.02), yo - 0.105, z + 0.140), (0, 0, 1)) for sg in (-1, 1)], 0.014, EI)
    for x in (-0.40, 0.40): a += holz((x, yo - 0.062, -1.48), (x, yo - 0.062, 1.48), 0.075, 0.065, BRAUN, n=(1, 0, 0))
    for i in range(n):   # Bohlen: leicht schief, verschieden lang und hell
        z = -1.5 + (i + 0.5) * l; w = B * g.uniform(0.95, 1.05); p = quader(w, 0.034, l - 0.014, 'eiche', 0.007 if S.art != 'q' else 0.0, 0, [GRAU, '#e8d4ba', GRAU2, '#cdb498'][int(g.integers(4))], tl=0.09 if S.art == 'voll' else 0.4, streu=0.12).r(g.uniform(-0.6, 0.6), g.uniform(-1.3, 1.3), g.uniform(-0.5, 0.5))
        if S.art == 'voll': p = wackel(p, 0.0022, 7.0)
        a += p.t(g.uniform(-0.02, 0.02), yo - 0.014 + g.uniform(-0.002, 0.003), z)
        if S.art != 'q': a += sum((dreh([(0, 0.0045), (0.006, 0.0035), (0.0085, 0)], je_n(9, 5, 3), 'metall', '#6a5c58', 0.6, hart=180).t(x + g.normal(0, 0.008), yo + 0.003, z + zz) for x in (-0.40, 0.40) for zz in ((-0.035, 0.035) if S.art == 'voll' else (0,))), M())
    # Seil von Pfosten zu Pfosten, Seilrolle, Poller
    e = [(-(B / 2 + 0.02), 0.86, 1.36), (B / 2 + 0.02, 0.86, 1.36)]; a += wicklung(e[0], 0.066) + wicklung(e[1], 0.066)
    if S.art != 'q': a += wicklung((-(B / 2 + 0.02), 0.355, 0.02), 0.068, 2)
    a.teil(seil(durchhang(np.add(e[0], [0.07, 0, 0]), np.add(e[1], [-0.07, 0, 0]), 0.15, je(voll=24, pc=12, q=6))), (0, 0.86, 1.36), pendelt(4.0, 3, (1, 0, 0)))
    q = np.linspace(0, 1, je(voll=150, pc=52, q=15)); w = q * je(voll=3.6, pc=3.6, q=1.9) * TAU; r = 0.135 - 0.018 * q; a += rohr(np.stack([-0.30 + np.cos(w) * r, yo + 0.016 + 0.020 * np.floor(w / TAU) * np.clip((w / TAU) % 1 * 6, 0, 1) + 0.020 * np.maximum(0, np.floor(w / TAU) - 1) * 0, 1.05 + np.sin(w) * r], 1), 0.0125, je_n(9, 6, 3), 'seil', '#ecd09a', skal=0.6)
    # Laternenarm
    p = np.array([B / 2 + 0.02, 1.62, 1.36]); a += rohr(spline([p + [0, -0.16, -0.055], p + [0, 0.00, -0.08], p + [-0.02, 0.10, -0.02], p + [-0.16, 0.14, 0.02], p + [-0.29, 0.09, 0.02], p + [-0.30, 0.055, 0.02]], je(voll=8, pc=4, q=2)), 0.0125, je_n(12, 7, 4), 'metall', EI2, 0.6); lp = p + [-0.30, 0.055, 0.02]
    s = 0.86; la = laterne(); a.teil(la.s_(s).t(*lp), tuple(lp), pendelt(4.5, 4, (1, 0, 0.5))); fl = dreh(spline([(0, 0), (0.014, 0.012), (0.017, 0.028), (0.008, 0.055), (0, 0.078)], 2), je_n(14, 7, 4), 'weiss', '#ffd070', hart=180).stoff('flamme') if S.art != 'q' else None
    if fl: a.teil(fl.s_(s).t(*(lp + [0, -0.355 * s, 0])), tuple(lp), pendelt(4.5, 4, (1, 0, 0.5)))
    a.licht.append(tuple(lp - [0, 0.28 * s, 0])); a.wiege(halme(np.array([[-0.62, -0.02, -1.42], [-0.66, -0.02, -1.36], [0.63, -0.02, -1.40], [0.68, -0.02, -1.45], [0.60, -0.02, -1.33]] * je(voll=5, pc=3, q=1)) + g.normal(0, 0.03, (5 * je(voll=5, pc=3, q=1), 3)) * [1, 0, 1], g.normal(0, 1, (5 * je(voll=5, pc=3, q=1), 3)) * [1, 0, 1], 0.42, 0.018 * je(voll=1, pc=1.2, q=2), ['#2f6a34', '#5c9a3c', '#a0c858', '#eef4a4'], 0.45, seed=83), (0, 0, -1.4), 2.4, 3)


def laterne(c='#2c8a9c'):
    """Hängelaterne aus Blech: Haube, Glaskorb mit Stäben, Ring; hängt bei (0, 0, 0)."""
    n6 = 6 / max(S.q, 1e-6); m = dreh([(0.0, -0.035), (0.020, -0.045), (0.034, -0.075), (0.105, -0.130), (0.128, -0.150), (0.122, -0.162), (0, -0.160)], n6, 'metall', c, 0.45, hart=20) + dreh([(0, -0.405), (0.070, -0.400), (0.100, -0.388), (0.104, -0.368), (0.080, -0.360), (0, -0.360)], n6, 'metall', c, 0.45, hart=20); k = dreh([(0.074, -0.362), (0.090, -0.158)], n6, 'weiss', None, hart=20, streu=0)
    k.C = np.tile(HA.SCHEIBE, (len(k.P), 1)); m = m + k.stoff('fenster')
    if S.art == 'q': return m + rohr([(0, 0.004, 0), (0, -0.045, 0)], 0.007, 3 / S.q, 'metall', EI2, 0.6)
    w = np.radians(np.arange(6) * 60); m = m + sum((rohr([(np.cos(t) * 0.080, -0.365, np.sin(t) * 0.080), (np.cos(t) * 0.096, -0.155, np.sin(t) * 0.096)], 0.0060, je_n(8, 4, 3), 'metall', EI2, 0.6) for t in w), M()); t = np.linspace(0, TAU, je(voll=24, pc=10)); m = m + rohr(np.stack([np.cos(t) * 0.022, -0.020 + np.sin(t) * 0.022, 0 * t], 1), 0.0045, je_n(8, 4, 3), 'metall', EI2, 0.7, geschlossen=True)
    if S.art == 'voll': m = m + dreh([(0.086, -0.262), (0.0905, -0.258), (0.086, -0.254)], n6, 'metall', EI2, 0.6) + kugel(0.012, 12, 'metall', '#f6bc50', 1.0).t(0, -0.412, 0) + nieten([((np.cos(t) * 0.099, -0.378, np.sin(t) * 0.099), (np.cos(t), 0, np.sin(t))) for t in w + 0.52], 0.006)
    return m


# ---------------------------------------------------------------- Boot
@modell('Boot', 'Ruderboot', 'Ufer', None, ao=0.35, boden=False, note='2,7 m lang, Bug bei +Z; schaukelt, Ruder bewegen sich mit, Clip „Rudern“')
def boot(a):
    Lb = 2.7; Z = [0, .06, .18, .35, .52, .70, .86, 1.0]; g = np.random.default_rng(91); T = asset.PFX + a.name   # Z = 0 Bug … 1 Heck
    br = lambda s: linie(Z, [.012, .115, .295, .455, .520, .490, .400, .300], s); bord = lambda s: linie(Z, [.520, .470, .400, .345, .325, .335, .365, .400], s); kiel = lambda s: linie(Z, [.060, -.060, -.120, -.135, -.135, -.130, -.105, -.070], s); zl = lambda s: (0.5 - s) * Lb
    def rumpf(s, t, sg=1, aus=0.0): b, o, k = br(s), bord(s), kiel(s); f = np.sin(np.clip(t, 0, 1.2) * np.pi / 2) ** 0.62; h = np.clip(t, 0, 1.2) ** 1.55; vor = np.clip(1 - s / 0.10, 0, 1); return np.stack([sg * (0.016 + (b - 0.012) * f + aus * (0.35 + 0.65 * t)), k + (o - k) * h - aus * (1 - t) * 0.9, zl(s) + 0.10 * vor * t], -1)
    rumpf_ = M(); FARB = ['#a07450', '#b08058', '#a87a54', '#b88860', '#c09068']; n = 6; schal = je(voll=1, pc=1, q=0)
    for sg in (-1, 1):
        if schal:
            for i in range(n):   # Klinkerplanken, jede überlappt die untere
                t0, t1 = i / n - (0.022 if i else 0), (i + 1) / n
                def fn(u, v, t0=t0, t1=t1, sg=sg): t = t0 + (t1 - t0) * v; return rumpf(u, t, sg, 0.017 * (1 - v) + 0.003)
                c = FARB[i] if i < 5 else '#2c8a94'; m = flaeche(fn, je_n(52, 15, 7), je_n(5, 1, 1), 'eiche', c, dick=0.015, beid=False, minu=6, minv=1, streu=0.10, LU=Lb, LV=0.15); rumpf_ = rumpf_ + m
        else:
            for aus, um in ((0.012, 1), (0.0, -1)):
                m = flaeche(lambda u, v, aus=aus: rumpf(u, v ** 0.9, sg, aus), 8 / S.q, 4 / S.q, 'eiche', '#b08058', beid=False, minu=8, minv=4, LU=Lb, LV=0.55); m.C = np.where((m.P[:, 1] > bord(np.clip(0.5 - m.P[:, 2] / Lb, 0, 1)) - 0.075)[:, None] & (um > 0), lin('#2c8a94'), m.C); fnn = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); s_ = (fnn[:, 0] * sg).sum() * um
                if s_ < 0: m.F = m.F[:, ::-1]
                m.N = normalen(m.P, m.F); rumpf_ = rumpf_ + m
        s = np.linspace(0.0, 1.0, je(voll=40, pc=14, q=8)); R = rumpf(s, np.ones_like(s), sg, 0.004); rumpf_ = rumpf_ + rohr(R + [0, 0.006, 0], 1.0, 4, 'eiche', '#ecc898', quer=np.array([[-0.024, -0.017], [0.024, -0.017], [0.024, 0.017], [-0.024, 0.017]]) if S.art == 'q' else np.array([[-0.024, -0.012], [-0.019, -0.017], [0.019, -0.017], [0.024, -0.012], [0.024, 0.012], [0.019, 0.017], [-0.019, 0.017], [-0.024, 0.012]]), up=(0, 1, 0))
    # Kiel mit Steven, Heckspiegel
    s = np.linspace(0, 1, je(voll=30, pc=12, q=6)); K = np.stack([0 * s, kiel(s) - 0.010, zl(s)], 1); bug = spline([(0, 0.560, zl(0) + 0.155), (0, 0.40, zl(0) + 0.085), (0, 0.20, zl(0) + 0.030), tuple(K[0])], je(voll=6, pc=3, q=1)); rumpf_ = rumpf_ + rohr(np.vstack([bug[:-1], K]), 1.0, 4, 'eiche', '#8c6040', quer=np.array([[-0.020, -0.030], [0.020, -0.030], [0.020, 0.030], [-0.020, 0.030]]), up=(1, 0, 0)) + kugel(0.034, je_n(20, 10, 5), 'eiche', '#ecc898').t(0, 0.580, zl(0) + 0.160)
    t = np.linspace(0, 1, je(voll=12, pc=7, q=4)); H = rumpf(np.ones_like(t), t, 1, 0.004)[:, :2]; form = np.vstack([H, (H * [-1, 1])[::-1]]); rumpf_ = rumpf_ + platte(form, 0.034, 0.006 if S.art != 'q' else 0, 'eiche', '#a87a54').t(0, 0, zl(1) - 0.017)
    if S.art != 'q':
        for x in np.linspace(0.10, 0.94, je(voll=12, pc=7)):   # Spanten
            tt = np.linspace(1, 0, je(voll=16, pc=6)); A = np.vstack([rumpf(np.full_like(tt, x), tt, 1, -0.012), rumpf(np.full_like(tt, x), tt, -1, -0.012)[::-1][1:]]); A[:, 1] += 0.004; rumpf_ = rumpf_ + rohr(A, 1.0, 4, 'eiche', '#c89c70', quer=np.array([[-0.013, -0.012], [0.013, -0.012], [0.013, 0.012], [-0.013, 0.012]]), up=(0, 0, 1))
    yb = 0.075   # Bodenbretter über der Wasserlinie und über die ganze Breite: sonst stünde die Wasserfläche im Boot
    def breit(s): k, o = kiel(s), bord(s); return rumpf(s, ((yb - k) / (o - k)) ** (1 / 1.55), 1, 0.0)[..., 0] - 0.003
    def boden(v0, v1, y): return lambda u, v: (lambda s: np.stack([breit(s) * (v0 + (v1 - v0) * v), np.full_like(s, y), zl(s)], -1))(0.075 + 0.915 * u)
    def brett(v0, v1, y, c, nu, d=0.0):
        m = flaeche(boden(v0, v1, y), nu, je_n(3, 1, 1), 'eiche', c, dick=d, beid=False, minu=2, minv=1, streu=0.12, LU=Lb, LV=0.16)
        if d == 0 and m.N[:, 1].mean() < 0: m.F = m.F[:, ::-1]; m.N = -m.N
        return m
    if S.art == 'q': rumpf_ = rumpf_ + sum((brett(-1 + 0.5 * i, -0.5 + 0.5 * i, yb, [GRAU2, GRAU][i % 2], je_n(1, 1, 5)) for i in range(4)), M())
    else:
        rumpf_ = rumpf_ + brett(-1, 1, yb - 0.012, '#4a3426', je_n(30, 10, 5)); nb = 7
        for i in range(nb): rumpf_ = rumpf_ + brett(-1 + 2 * i / nb + 0.012, -1 + 2 * (i + 1) / nb - 0.012, yb, [GRAU2, GRAU, '#cdb498'][i % 3], je_n(30, 10, 5), 0.010)
    for s0, y, d in ((0.20, 0.215, 0.20), (0.47, 0.185, 0.24), (0.76, 0.195, 0.24)):   # Ruderbänke
        b = float(np.interp(y, rumpf(np.full(20, s0), np.linspace(0, 1, 20))[:, 1], rumpf(np.full(20, s0), np.linspace(0, 1, 20))[:, 0])); m = quader(2 * b - 0.012, 0.030, d, 'eiche', 0.008 if S.art != 'q' else 0, 0, '#ecc898'); rumpf_ = rumpf_ + (wackel(m, 0.002, 6) if S.art == 'voll' else m).t(0, y, zl(s0))
        if S.art != 'q': rumpf_ = rumpf_ + sum((holz((sg * (b - 0.10), y - 0.012, zl(s0)), (sg * (b - 0.010), y - 0.10, zl(s0)), 0.05, 0.025, '#c89c70', n=(0, 0, 1)) for sg in (-1, 1)), M())
    dol = [np.array([sg * (float(br(np.array([0.60]))[0]) + 0.012), float(bord(np.array([0.60]))[0]) + 0.062, zl(0.60)]) for sg in (-1, 1)]
    for sg, p in zip((-1, 1), dol):   # Dollen
        q = np.linspace(-0.3, np.pi + 0.3, je(voll=18, pc=8, q=4)); rumpf_ = rumpf_ + rohr(np.stack([np.full_like(q, p[0]), p[1] + 0.012 - np.sin(q) * 0.034, p[2] + np.cos(q) * 0.034], 1), 0.0065, je_n(10, 6, 3), 'metall', EI, 0.8) + rohr([p + [0, -0.022, 0], p + [0, -0.070, 0]], 0.009, je_n(10, 6, 3), 'metall', EI, 0.8)
        if S.art != 'q': rumpf_ = rumpf_ + quader(0.040, 0.012, 0.13, 'metall', 0.003, 2, EI2, g=0.6).t(p[0] - sg * 0.008, p[1] - 0.040, p[2])
    if S.art == 'voll': rumpf_ = rumpf_ + nieten([(tuple(rumpf(np.array([x]), np.array([(i + 0.93) / n]), sg, 0.019)[0] + [sg * 0.001, 0, 0]), (sg, 0.1, 0)) for sg in (-1, 1) for i in range(n - 1) for x in np.linspace(0.08, 0.95, 17)], 0.0065, '#d89058')
    # Seil am Bug: Ring, Schlaufe über den Bord, Rolle auf dem Boden
    rg = np.array([0, 0.36, zl(0) + 0.105]); q = np.linspace(0, TAU, je(voll=22, pc=9, q=5)); rumpf_ = rumpf_ + rohr(np.stack([np.cos(q) * 0.028, rg[1] - 0.02 + np.sin(q) * 0.028, np.full_like(q, rg[2])], 1), 0.006, je_n(9, 5, 3), 'metall', EI, 0.8, geschlossen=True) + seil(spline([rg + [0, -0.045, 0.002], rg + [0.05, -0.20, 0.03], rg + [0.16, -0.27, -0.07], rg + [0.21, -0.02, -0.20], rg + [0.20, 0.090, -0.24], rg + [0.10, -0.10, -0.32], rg + [0.03, yb + 0.012 - rg[1], -0.36]], je(voll=8, pc=4, q=2)), 0.0105)
    if S.art != 'q': q = np.linspace(0, 1, je(voll=120, pc=40)); w = q * 3.2 * TAU; r = 0.105 - 0.02 * q; rumpf_ = rumpf_ + rohr(np.stack([0.02 + np.cos(w) * r, yb + 0.012 + 0.018 * q * 3.2, zl(0.145) - 0.10 + np.sin(w) * r * 1.1], 1), 0.0105, je_n(9, 5, 3), 'seil', '#ecd09a', skal=0.6)
    rumpf_ = nass(rumpf_, 0.030, 0.62, 95, 0.35, 0.35); mo = lambda **k: Motion('starr', osc=2.4, osc_c=3, axis=(0.35, 0, 1), bob=0.016, bob_c=2, **k); a.teil(rumpf_, (0, 0, 0), mo(), name=T + '_Rumpf')
    for sg, p, nm in zip((-1, 1), dol, ('Rechts', 'Links')):   # Ruder: Griff innen, Blatt außen knapp über dem Wasser
        d = norm(np.array([sg * 0.93, -0.235, 0.26])); gr = p - d * 0.50 + [0, 0.012, 0]; en = p + d * 1.02 + [0, 0.012, 0]; m = rohr(np.array([gr, gr + d * 0.10, gr + d * 0.13, gr + d * 0.5, gr + d * 1.0, en]), lambda t: float(np.interp(t, [0, 0.065, 0.085, 0.5, 1.0], [0.0145, 0.0145, 0.021, 0.021, 0.015])), je_n(20, 9, 4), 'eiche', '#ecc898'); X = np.stack([d, norm(np.cross([0, 0, 1.0], d)) * 1.0, np.zeros(3)], 1); s_ = norm(np.cross(d, [0, 1.0, 0])); o = np.cross(s_, d)
        def bl(u, v): l = 0.47 * u; b = 0.068 * np.clip(0.20 + 1.6 * u, 0, 1) ** 0.8 * np.clip((1.03 - u) * 9, 0, 1) ** 0.4; return en + d * (l[..., None] - 0.05) + s_ * ((v - 0.5) * 2 * b)[..., None] + o * (-0.018 * u ** 2 + 0.010 * np.cos((v - 0.5) * np.pi) * (1 - u))[..., None]
        m = m + flaeche(bl, je_n(26, 8, 4), je_n(10, 4, 2), 'eiche', '#2c8a94', dick=0.013, minu=3, minv=2, col=lambda u, v: np.where(((u > 0.78) | (u < 0.10))[..., None], lin('#fff0d0') / lin('#2c8a94') * 0.8, 1.0) * np.ones(u.shape + (3,)))
        m.C = np.clip(m.C, 0, 1); m = m + (dreh([(0.0215, -0.05), (0.026, -0.048), (0.026, 0.048), (0.0215, 0.05)], je_n(18, 9, 4), 'leder', '#8a5434', hart=30).mat(PF._zu(d)).t(*(p + [0, 0.012, 0])) if S.art != 'q' else M()); a.teil(m, (0, 0, 0), mo(), name=T + '_Ruder' + nm)
    a.dollen = [tuple(p) for p in dol]; a.clips.append(('Rudern', rudern))


def rudern(q):
    """Zwei Ruderschläge in 4 Sekunden: ausholen, eintauchen, durchziehen, anheben; das Boot nickt und schiebt mit."""
    from m_c_tiere import rot_achse; t = np.linspace(0, 4, 97); w = TAU * t / 2; nick = np.radians(1.5) * np.sin(w + 0.6); roll = np.radians(1.2) * np.sin(w * 0.5); heb = 0.012 * np.sin(w + 1.2); out = []
    for p in q.teile:
        n = p.get('name') or ''; sg = -1 if 'Rechts' in n else 1; d = np.array(q.dollen[0 if sg < 0 else 1]) + [0, 0.012, 0]; R_, T_ = [], []
        for i, x in enumerate(w):
            R0 = rot_achse((1, 0, 0), nick[i]) @ rot_achse((0, 0, 1), roll[i]); r0 = qmul(quat_axis((1, 0, 0), nick[i]), quat_axis((0, 0, 1), roll[i])); T0 = np.array([0, heb[i], 0.02 * np.sin(x + 2.2)])
            if 'Ruder' in n: sch, tau = np.radians(26) * np.cos(x) * sg, np.radians(9) * np.sin(x) * sg - np.radians(1.5) * sg; r = qmul(quat_axis((0, 1, 0), sch), quat_axis((0, 0, 1), tau)); R = rot_achse((0, 1, 0), sch) @ rot_achse((0, 0, 1), tau); T1 = d - R @ d; r0, T0 = qmul(r0, r), T0 + R0 @ T1
            R_.append(r0); T_.append(T0)
        out += [(p['_k'], 'rotation', t, qfix(R_)), (p['_k'], 'translation', t, np.array(T_))]
    return out

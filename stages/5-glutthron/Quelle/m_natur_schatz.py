"""Beute des Höllenschlunds: Drachentruhe (Korpus, Deckel, ganz mit Clip „Oeffnen“), Trank mit Korken, Zauberrolle, Schlüssel und Münze. Maße, Ursprünge und der Stoff „Inhalt“ wie in Morgenhain."""
from formen import *
from drachen import drachenkopf, klaue, zahn, _schaedel as _drache
from m_natur import schild_v, saat, haut, A_, _richt, grob
from asset import Motion, dreht
from gltf import quat_axis

G = 'Schatz'

def schuppenfeld(P, L, O, s, seed=1, voll_=(7, 6)):
    """Drachenschuppen mit Goldsaum auf gegebenen Plätzen (nur PC und Einzeldatei)."""
    V, F, X, Y = schild_v(*je(voll=voll_, pc=(2, 2), q=(1, 2))); g = g_(seed); n = len(P); C = rampe(('#30070a', '#7a0e14', '#c01c1e', '#e0301f'), X)[None] * g.uniform(0.75, 1.25, (n, 1, 1)); r = np.clip((np.maximum(np.abs(Y), X * 1.02) - (0.78 if S.art == 'voll' else 0.96)) / 0.2, 0, 1)[None, :, None]; C = C * (1 - r) + lin(AU) * r
    return saat(V, F, P, L, O, s * 1.5, s * 1.12, s * 0.20, C, 'horn', 'glanz', seed)


def zug(A, x, b, h, c=FE, stoff='eisen', f=0.004, mat='glanz', g=0.5):
    """Metallband entlang einer Linie A [(z, y), …] in der Ebene quer zu x: Breite b, Höhe h nach außen, gefaste Kanten."""
    A = np.asarray(A, float); T = norm(np.gradient(A, axis=0)); N = np.stack([-T[:, 1], T[:, 0]], 1); N = N if (N[:, 1].sum() > 0) else -N; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; Q = [(-b / 2, 0), (-b / 2, h - f), (-b / 2 + f, h), (b / 2 - f, h), (b / 2, h - f), (b / 2, 0)] if S.art == 'voll' else [(-b / 2, 0), (-b / 2, h), (b / 2, h), (b / 2, 0)]; o = M(); m = len(A)
    for (x0, h0), (x1, h1) in zip(Q[:-1], Q[1:]):
        d = np.array([x1 - x0, h1 - h0]); d = d / np.linalg.norm(d); n = (-d[1], d[0]); P = np.stack([np.stack([np.full(m, x + xx), A[:, 1] + N[:, 1] * hh, A[:, 0] + N[:, 0] * hh], 1) for xx, hh in ((x0, h0), (x1, h1))], 1); NN = np.stack([np.full(m, n[0]), N[:, 1] * n[1], N[:, 0] * n[1]], 1); he = 1.5 if abs(n[0]) > 0.1 and abs(n[1]) > 0.1 else 1.0; e = np.array([0.0, np.hypot(x1 - x0, h1 - h0)]); ba = max(0.05, b * 1.02); k = netz(P.reshape(-1, 3), np.repeat(NN, 2, 0), bahnuv(stoff, np.repeat(s, 2), np.tile((e + (0 if abs(n[0]) < 0.1 else 0.3 * b)) / ba, m), ba, 0.31), gitter(m, 2), np.tile(np.clip(lin(c) * he, 0, 1), (2 * m, 1)), mat); k.G[:] = g; o = o + richten(k)
    return o


# ---------------------------------------------------------------- Drachentruhe
def edelsteine(L):
    o = M()
    for x, y, z, r, c, w in L: o = o + dreh([(0, 0.7 * r), (0.62 * r, 0.62 * r), (r, 0.15 * r), (0, -r)], 8 / max(S.q, 1e-6), 'weiss', c, hart=5).r(18 * w, 40 * w, 14).t(x, y, z)
    return o


def truhe_unten(a):
    for s in (-1, 1):
        a += grob(schiene, 0.86, 0.33, 0.022, FED).t(0, 0.205, s * 0.262); a += grob(schiene, 0.52, 0.33, 0.022, FED).r(0, 90, 0).t(s * 0.436, 0.205, 0)
        for y, h in ((0.052, 0.058), (0.373, 0.050)):
            a += (schiene(0.90, h, 0.046, FE) if s > 0 else grob(schiene, 0.90, h, 0.046, FE)).t(0, y, s * 0.268); a += grob(schiene, 0.50, h, 0.046, FE).r(0, 90, 0).t(s * 0.442, y, 0)
        for y in (0.087, 0.343):
            if s > 0 or nah() and S.art != 'q': a += grob(goldleiste, 0.90, 0.011, 0.010).t(0, y, s * 0.292)
            a += grob(goldleiste, 0.50, 0.011, 0.010).r(0, 90, 0).t(s * 0.466, y, 0)
        for x in (-0.152, 0.152): a += schiene(0.26, 0.052, 0.040, FE).r(0, 0, 90).t(x, 0.215, s * 0.268); a += nagelreihe([(x, y, s * 0.289) for y in (0.115, 0.215, 0.315)], 0.013, AU, (0, 0 if s > 0 else 180, 0))
        for z in (-1, 1):   # Eckpfosten mit Goldkappe, Klauenfuß
            a += schiene(0.335, 0.078, 0.078, FE, fase=0.016).r(0, 0, 90).t(s * 0.434, 0.215, z * 0.260); a += quader(0.088, 0.020, 0.088, 'metall', 0.006, 0, AU, g=1.0).stoff('glanz').t(s * 0.434, 0.090, z * 0.260); a += quader(0.088, 0.020, 0.088, 'metall', 0.006, 0, AU, g=1.0).stoff('glanz').t(s * 0.434, 0.342, z * 0.260)
            if S.art == 'q': a += quader(0.10, 0.045, 0.10, 'metall', 0, 0, AUD, g=1.0).stoff('glanz').t(s * 0.434, 0.022, z * 0.262)
            else: a += grob(klaue, 0.036).r(0, s * (45 if z > 0 else 135), 0).t(s * 0.430, 0, z * 0.258)
        t = np.linspace(0, np.pi, je(voll=19, pc=8, q=5)); a += rohr(np.stack([s * (0.474 + 0.030 * np.sin(t)), 0.250 - 0.068 * np.sin(t), 0.078 * np.cos(t)], 1), 0.0095, je(voll=10, pc=6, q=4) / max(S.q, 1e-6), 'metall', AU, 1.0).stoff('glanz')   # Griff
        for z in (-1, 1): a += kugel(0.019, je(voll=14, pc=8, q=5) / max(S.q, 1e-6), 'metall', AU, 1.0).stoff('glanz').t(s * 0.468, 0.252, z * 0.078)
    a += quader(0.86, 0.02, 0.52, 'eisen', 0, 0, FED, bs=1).t(0, 0.040, 0)
    # Schuppenfelder und Glutsteine an der Front
    if S.art != 'q':
        P = []; r_ = 0
        for x0 in (-0.290, 0.290):
            for j in range(5):
                for i in range(4 if j % 2 else 5): P.append((x0 + (i - (1.5 if j % 2 else 2)) * 0.047, 0.330 - 0.048 * j, 0.2745))
        P = np.array(P); a += schuppenfeld(P, np.tile([0, -1.0, 0.10], (len(P), 1)), np.tile([0, 0, 1.0], (len(P), 1)), 0.047, 3)
    for s in (-1, 1):
        a += edelglut(0.062, 0.096, 0.026).t(s * 0.290, 0.215, 0.284)
        if S.art != 'q': a += grob(edelglut, 0.050, 0.078, 0.020).r(0, 180, 0).t(s * 0.290, 0.215, -0.274); a += grob(edelglut, 0.048, 0.070, 0.018).r(0, s * 90, 0).t(s * 0.448, 0.155, 0)
    k = grob(drachenkopf, 'truhe', 0.30, tris=dict(voll=9000, q=900 if S.art == 'pc' else 240, qm=240), vox=0.022, hoerner='gold', b=0.5); a += k.s_(0.150, 0.135, 0.105).t(0, 0.222, 0.292)
    # Goldhaufen
    hf = lambda r: 0.10 + 0.205 * (1 - r ** 1.6); n, m = je(voll=44, pc=18, q=9), je(voll=16, pc=6, q=3); T, R = np.meshgrid(np.linspace(0, TAU, n + 1), np.linspace(0, 1, m + 1), indexing='ij'); q = np.stack([np.cos(T) * 0.412 * R, hf(R), np.sin(T) * 0.244 * R], -1).reshape(-1, 3); F = gitter(n + 1, m + 1); N = normalen(q, F); N = np.where(N[:, 1:2] < 0, -N, N); h = richten(netz(q, N, uv('metall', q[:, 0], q[:, 2] + 1), F, np.tile(lin('#ffc83a'), (len(q), 1)), 'glanz')); h.G[:] = 1.0; a += h; g = g_(2200)
    mz = lambda c: dreh([(0.0, 0.0045), (0.020, 0.0045), (0.023, 0.007), (0.026, 0.006), (0.027, 0.0), (0.026, -0.004)] if S.art == 'voll' else [(0, 0.005), (0.0245, 0.006), (0.027, -0.002)], je(voll=16, pc=8, q=6) / max(S.q, 1e-6), 'metall', c, 1.0, laengs=False).stoff('glanz'); mm = [mz(c) for c in ('#ffd860', '#ffb838', '#ffe890')]
    for i in range(je(voll=150, pc=40, q=12)): r = np.sqrt(g.uniform(0, 1)) * 0.94; w = g.uniform(0, TAU); a += mm[int(g.integers(3))].r(g.uniform(-28, 28) + 35 * np.sin(w) * r, 0, g.uniform(-28, 28) - 35 * np.cos(w) * r).t(np.cos(w) * 0.402 * r, hf(r) + 0.012, np.sin(w) * 0.234 * r)
    a += edelsteine([(0.16, 0.292, 0.06, 0.036, '#ff3a30', 1), (0.02, 0.310, -0.07, 0.034, '#ffb030', -1)]).stoff('gluehen') + edelsteine([(-0.17, 0.290, 0.08, 0.034, '#c040ff', 0.5), (-0.27, 0.245, -0.06, 0.026, '#ff4a30', 2), (0.28, 0.240, -0.05, 0.026, '#c81420', -2)]).stoff('obsidian')
    if S.art == 'voll': a += horn([(-0.06, 0.28, 0.12), (-0.02, 0.34, 0.10), (0.05, 0.35, 0.08), (0.10, 0.325, 0.09)], 0.018, HORN, 12)


def truhe_oben(a):
    """Deckel, Scharnierachse bei (0,0,0); reicht nach +z."""
    n = je(voll=26, pc=10, q=6); w = np.linspace(0, np.pi, n + 1); R = np.stack([0.287 - 0.287 * np.cos(w), 0.186 * np.sin(w) ** 0.85], 1); mi = np.array([0.287, 0.0]); I = mi + (R - mi) * 0.935
    X = np.linspace(-0.436, 0.436, je(voll=13, pc=5, q=3)); P = np.stack([np.broadcast_to(X[None], (n + 1, len(X))), np.broadcast_to(I[:, 1:2], (n + 1, len(X))), np.broadcast_to(I[:, :1], (n + 1, len(X)))], -1); a += haut(P, 'schuppe' if S.art == 'q' else 'eisen', 0.10, '#b01c1e' if S.art == 'q' else FED, 'glanz', hoch=True, g=0.4)
    Q = mi + (R - mi) * 0.90; P2 = np.stack([np.broadcast_to(X[None], (n + 1, len(X))), np.broadcast_to(Q[:, 1:2], (n + 1, len(X))), np.broadcast_to(Q[:, :1], (n + 1, len(X)))], -1); i_ = haut(P2, 'samt', 0.10, '#7a1418', hoch=True); i_.N = -i_.N; i_.F = i_.F[:, ::-1]; a += i_   # Futter
    for s in (-1, 1): q = np.stack([mi[0] + (R[:, 0] - mi[0]) * 0.94, R[:, 1] * 0.94], 1); a += platte(q[::-1], 0.020, 0.003 if S.art == 'voll' else 0, 'eisen', FE, 0.45, skal=min(1, sk('eisen', 0.2))).stoff('glanz').r(0, -90, 0).t(s * 0.432 + 0.010, 0, 0); a += edelglut(0.055, 0.075, 0.018).r(0, s * 90, 0).t(s * 0.446, 0.075, 0.287)
    if S.art != 'q':   # Schuppenreihen, Spitzen zeigen zur Vorderkante
        P, L, O = [], [], []
        for j in range(11):
            u = (0.03 + 0.80 * j / 10) * np.pi; z, y = 0.287 - 0.273 * np.cos(u), 0.176 * np.sin(u) ** 0.85 + 0.002; u2 = u + 0.02; d = np.array([0, 0.176 * np.sin(u2) ** 0.85 - y + 0.002, 0.287 - 0.273 * np.cos(u2) - z]); d = d / np.linalg.norm(d); o = np.array([0, d[2], -d[1]])
            for x0 in (-0.290, 0.0, 0.290):
                for i in range(4 if j % 2 else 5): P.append((x0 + (i - (1.5 if j % 2 else 2)) * 0.052, y, z)); L.append(d + o * 0.10); O.append(o)
        a += schuppenfeld(np.array(P), np.array(L), np.array(O), 0.052, 5, (6, 6))
    for x, b in ((-0.152, 0.052), (0.152, 0.052), (-0.418, 0.050), (0.418, 0.050)):
        a += zug(I, x, b, 0.026); 
        if S.art != 'q':
            for q in (-1, 1): a += zug(mi + (I - mi) * 1.0, x + q * b * 0.5, 0.008, 0.030, AU, 'metall', 0.002, g=1.0)
        elif abs(x) < 0.3: a += zug(I, x, 0.014, 0.030, AU, 'metall', g=1.0)
        if S.art != 'q':
            for u in np.linspace(0.35, np.pi - 0.35, 6): z, y = 0.287 - 0.296 * np.cos(u), 0.200 * np.sin(u) ** 0.85; nn = norm(np.array([[0, np.sin(u), -np.cos(u) * 0.8]]))[0]; a += dreh([(0, 0.010), (0.0075, 0.0068), (0.0115, 0.0)], je(voll=12, pc=6) / max(S.q, 1e-6), 'metall', AU, 1.0, hart=180).stoff('glanz').mat(_richt(nn)).t(x, y - 0.004, z)
    for s, z in ((1, 0.568), (-1, 0.006)):
        if s > 0 or S.art != 'q': a += (schiene(0.90, 0.034, 0.030, FE) if s > 0 else grob(schiene, 0.90, 0.034, 0.030, FE)).t(0, 0.017, z); a += grob(goldleiste, 0.90, 0.010, 0.010).t(0, 0.037, z + s * 0.010)
    if S.art != 'q':   # Rückenkamm
        for x in np.linspace(-0.36, 0.36, 9): a += dorn(0.040 if abs(abs(x) - 0.152) > 0.03 else 0.028, 0.024, 0.014, AU, False, -0.25).t(x, 0.180, 0.287)
    a += platte(np.array([(-0.045, 0.045), (-0.050, 0.0), (-0.026, -0.040), (0, -0.066), (0.026, -0.040), (0.050, 0.0), (0.045, 0.045)]), 0.014, 0.004 if S.art == 'voll' else 0, 'metall', AU, 1.0).stoff('glanz').t(0, 0.018, 0.584); a += edelglut(0.036, 0.058, 0.010, fass=S.art == 'voll').t(0, 0.012, 0.596); a += rohr([(-0.40, 0, -0.004), (0.40, 0, -0.004)], 0.011, 8, 'eisen', FE, 0.7).stoff('glanz')


def deckel_auf(q):
    p = next(t for t in q.teile if t.get('name') == 'GT_Truhe_Deckel'); t = np.array([0, 0.25, 0.6, 1.0, 1.25, 1.5]); w = np.radians([0, 4, -70, -112, -104, -108]); return [(p['_k'], 'rotation', t, [quat_axis(A_(1, 0, 0), x) for x in w])]


@modell('Truhe', 'Drachentruhe', G, 'Truhe_Korpus', kit='einzeln', ao=0.3, note='Schwarzes Eisen mit Goldrand auf Drachenklauen, Schuppenpanzer, Drachenkopf mit Glutaugen als Wächter; Clip „Oeffnen“: Deckel springt auf, darin Münzen und Glutsteine.')
def truhe(a): import ding; truhe_unten(a); b = ding.Ding('d', '', ''); truhe_oben(b); a.teil(b.fest.t(0, 0.4, -0.28), (0, 0.4, -0.28), None, name='GT_Truhe_Deckel'); a.clips.append(('Oeffnen', deckel_auf))


modell('Truhe_Korpus', 'Drachentruhe, Korpus', G, 'Truhe_Korpus', kit='kit', ao=0.3)(truhe_unten)
modell('Truhe_Deckel', 'Drachentruhe, Deckel', G, 'Truhe_Deckel', kit='kit', boden=False, ao=0.12)(truhe_oben)


# ---------------------------------------------------------------- Trank
def flakon(a, c='#ff3048'):
    n = je(voll=48, pc=20, q=11) / max(S.q, 1e-6); f = dreh(spline([(0, 0.004), (0.030, 0.004), (0.044, 0.022), (0.0465, 0.042), (0.040, 0.062), (0.030, 0.073), (0, 0.073)], je(voll=5, pc=2, q=1), (1,)), n, 'weiss', c, hart=180, streu=0).stoff('inhalt'); f.C = np.clip(f.C * (0.62 + 9.0 * np.clip(f.P[:, 1:2] - 0.01, 0, 0.07)), 0, 1); a += f; au = lambda m: m.stoff('glanz')
    a += au(dreh(spline([(0.0295, 0.0735), (0.0235, 0.083), (0.0185, 0.092), (0.0175, 0.105), (0.0180, 0.118), (0.0215, 0.126), (0.0205, 0.131), (0.0160, 0.131), (0.0150, 0.122)], je(voll=4, pc=2, q=1)), n, 'weiss', '#8a6a72', hart=180, streu=0))
    for p in ([(0.0170, 0.0905), (0.0212, 0.0905), (0.0226, 0.0940), (0.0212, 0.0975), (0.0170, 0.0975)], [(0.030, 0.0695), (0.0350, 0.0735), (0.030, 0.0775)]): a += au(dreh(p, n, 'metall', AU, 1.0, laengs=False))
    a += au(dreh(spline([(0, 0.0), (0.033, 0.0), (0.0380, 0.004), (0.0355, 0.010), (0.030, 0.013)], 2), n, 'eisen', FE, 0.8, laengs=False))
    for k in range(4 if S.art != 'q' else 3):   # Drachenkrallen greifen den Bauch
        w = (k + 0.5) * TAU / (4 if S.art != 'q' else 3); d = A_(np.sin(w), 0, np.cos(w)); r = [(0.034, 0.006), (0.0465, 0.016), (0.0495, 0.034), (0.0470, 0.052), (0.0415, 0.066)]; A = spline([d * x + [0, y, 0] for x, y in r], je(voll=6, pc=2, q=1)); a += au(rohr(A, lambda t: 0.0046 * (1 - t) ** 0.7 * (1 + 0.18 * np.cos(t * 16) ** 2 * (t < 0.7)) + 0.0005, je(voll=10, pc=5, q=4) / max(S.q, 1e-6), 'metall', AU, 1.0, zu=False))
        if nah() and S.art != 'q': a += au(rohr([(0.0185 * d + [0, 0.094, 0]), d * 0.0255 + [0, 0.0985, 0], d * 0.0275 + [0, 0.1055, 0]], lambda t: 0.0024 * (1 - t) + 0.0003, 6 / max(S.q, 1e-6), 'metall', AU, 1.0, zu=False))
    a += edelglut(0.0155, 0.0215, 0.0042, fass=S.art != 'q').t(0, 0.043, 0.0462)
    if S.art != 'q': a += au(platte(np.array([[np.cos(t) * 0.0145, np.sin(t) * 0.0175] for t in np.linspace(0, TAU, je(voll=25, pc=11))[:-1]]), 0.0018, 0.0006 if S.art == 'voll' else 0, 'eisen', FE, 0.8)).t(0, 0.043, 0.0448)


def korken(a):
    n = je(voll=26, pc=12, q=8) / max(S.q, 1e-6); a += dreh(spline([(0, 0.112), (0.0145, 0.112), (0.0155, 0.130), (0.0200, 0.133), (0.0205, 0.142), (0.0165, 0.146), (0, 0.147)], je(voll=3, pc=1, q=1), (1, 3)), n, 'eiche', '#c89070', hart=50).stoff('glanz'); a += dreh([(0.0195, 0.1345), (0.0222, 0.1380), (0.0195, 0.1415)], n, 'metall', AU, 1.0, laengs=False).stoff('glanz')
    a += dreh([(0.0060, 0.1455), (0.0085, 0.1490), (0, 0.1560)], je(voll=8, pc=6, q=4) / max(S.q, 1e-6), 'weiss', '#ff7a1c', hart=5).stoff('gluehen')
    if S.art != 'q':
        for w in np.arange(4) * TAU / 4: d = A_(np.cos(w), 0, np.sin(w)); a += rohr([d * 0.0150 + [0, 0.1440, 0], d * 0.0125 + [0, 0.1500, 0], d * 0.0075 + [0, 0.1530, 0]], lambda t: 0.0021 * (1 - t) + 0.0003, 6 / max(S.q, 1e-6), 'metall', AU, 1.0, zu=False).stoff('glanz')


@modell('Trank_Ganz', 'Höllentrank', G, 'Trank', kit='einzeln', ao=0.02, note='Flakon in goldenen Drachenkrallen, Glutstein als Siegel; im Spiel wird er entkorkt.')
def trank(a): import ding; flakon(a); b = ding.Ding('k', '', ''); korken(b); a.teil(b.fest, (0, 0.112, 0), Motion('starr', bob=0.0008, bob_c=6))


modell('Trank', 'Trank, Flakon', G, 'Trank', kit='kit', ao=0.02)(flakon)
modell('Trank_Korken', 'Trank, Korken', G, 'Trank_Korken', kit='kit', boden=False, ao=0.02)(korken)


# ---------------------------------------------------------------- Zauberrolle
@modell('Zauberrolle', 'Höllenrolle', G, 'Zauberrolle', boden=False, ao=0.03, note='Angesengtes Pergament auf Eisenstäben mit Hornspitzen, blutrotes Band und Glutsiegel.')
def zauberrolle(a):
    m, k = je(voll=90, pc=36, q=12), je(voll=20, pc=6, q=2); t = np.linspace(0, 1, m + 1); w = t * 2.6 * TAU; r = 0.013 + 0.0125 * t; L = 0.108; v = np.linspace(-1, 1, k + 1); rs = np.random.default_rng(4); za = (0.0035 * np.sin(w * 3.1) + 0.0025 * np.sin(w * 7.3 + 1)) if S.art != 'q' else 0 * w; x = v[None] * (L - za[:, None] * np.abs(v[None]) ** 6); P = np.stack([x, np.broadcast_to((np.cos(w) * r)[:, None], x.shape), np.broadcast_to((np.sin(w) * r)[:, None], x.shape)], -1); q = P.reshape(-1, 3); F = gitter(m + 1, k + 1); N = normalen(q, F); rad = q * [0, 1, 1]; N = np.where((N * rad).sum(1, keepdims=True) < 0, -N, N); ax = np.abs(q[:, 0]); C = rampe(('#ffe9c0', '#f0cc94', '#a86a38', '#3a1c12', '#1a0c0a'), np.clip((ax / L - 0.60 + 0.05 * np.sin(np.repeat(w, k + 1) * 5)) / 0.42, 0, 1)); u = uv('papier', np.repeat(t * 0.33, k + 1), np.tile((v + 1) * L, m + 1), 0.2); p = richten(netz(q, N, u, F, C)); i = p.kopie(); i.P = i.P - i.N * 0.0004; i.N = -i.N; i.F = i.F[:, ::-1]; a += p + i
    a += rohr([(-0.140, 0, 0), (0.140, 0, 0)], 0.0085, je(voll=14, pc=8, q=6) / max(S.q, 1e-6), 'eisen', FE, 0.7).stoff('glanz')
    for s in (-1, 1):
        a += dreh(spline([(0.0085, 0.108), (0.0170, 0.110), (0.0190, 0.115), (0.0150, 0.119), (0.0105, 0.1215), (0.0140, 0.126), (0.0120, 0.132), (0.0060, 0.140), (0, 0.149)], 2), je(voll=22, pc=10, q=6) / max(S.q, 1e-6), 'metall', AU, 1.0).stoff('glanz').r(0, 0, -90 * s)
        if S.art != 'q':
            for j in range(4): w_ = j * TAU / 4 + 0.785; d = A_(0, np.cos(w_), np.sin(w_)); a += horn([d * 0.013 + [s * 0.119, 0, 0], d * 0.0215 + [s * 0.123, 0, 0], d * 0.0225 + [s * 0.132, 0, 0]], 0.0034, HORN, 8, seg=4)
    n = je(voll=32, pc=16, q=9) / max(S.q, 1e-6); a += dreh([(0.0262, -0.0095), (0.0288, -0.0095), (0.0288, 0.0095), (0.0262, 0.0095)], n, 'samt', ROT, laengs=False, hart=30).r(0, 0, 90)
    for s in ((-1, 1) if S.art != 'q' else ()): a += dreh([(0.0280, -0.0008), (0.0296, 0), (0.0280, 0.0008)], n, 'metall', AU, 1.0, laengs=False).stoff('glanz').r(0, 0, 90).t(s * 0.0086, 0, 0)
    z = je(voll=10, pc=8, q=6); a += platte(np.array([[np.cos(x), np.sin(x)] for x in np.linspace(0, TAU, z * 2 + 1)[:-1]]) * (0.0140 + 0.0016 * np.cos(np.arange(z * 2) * np.pi))[:, None], 0.004, 0.0012 if S.art == 'voll' else 0, 'metall', AU, 1.0).stoff('glanz').t(0, 0, 0.0272); a += edelglut(0.0160, 0.0200, 0.0055, fass=False).t(0, 0, 0.0312)
    for s in (-1, 1): a += platte(np.array([[-0.0055, 0], [-0.0065, -0.024], [0, -0.019], [0.0065, -0.024], [0.0055, 0]]), 0.0012, 0, 'samt', ROT).r(0, 0, s * 14).t(s * 0.003, -0.012, 0.0275)


# ---------------------------------------------------------------- Schlüssel
@modell('KeyGold', 'Höllenschlüssel', G, 'KeyGold', boden=False, ao=0.02, note='Gehörnte Reide mit Glutstein, gedrehter Schaft, Bart aus Drachenzähnen.')
def schluessel(a):
    n = je(voll=14, pc=8, q=5) / max(S.q, 1e-6); k = je(voll=41, pc=17, q=10); t = np.linspace(0, TAU, k); ring = lambda x, z, r, d, f=1.0: rohr(np.c_[x + np.cos(t) * r, 0 * t, z + np.sin(t) * r * f], d, n, 'metall', AU, 1.0, geschlossen=True).stoff('glanz')
    a += ring(0, -0.0320, 0.0135, 0.0032, 1.05)
    for s in (-1, 1): a += horn([(s * 0.0110, 0, -0.0405), (s * 0.0195, 0, -0.0405), (s * 0.0262, 0, -0.0360), (s * 0.0285, 0, -0.0270), (s * 0.0240, 0, -0.0190)][::1], 0.0040, (AUD, AU, AUH), je(voll=12, pc=7, q=5), mat='glanz', seg=je(voll=6, pc=3, q=1)); a += horn([(s * 0.0060, 0, -0.0445), (s * 0.0090, 0, -0.0500), (s * 0.0070, 0, -0.0530)], 0.0026, (AUD, AU, AUH), je(voll=10, pc=6, q=4), mat='glanz', seg=je(voll=5, pc=2, q=1))
    e = dreh([(0, 0.0068), (0.0052, 0.0030), (0.0078, 0.0), (0.0052, -0.0030), (0, -0.0068)], 8 / max(S.q, 1e-6), 'weiss', '#ff7a1c', hart=5).stoff('gluehen'); e.C = np.clip(e.C * (0.7 + 0.6 * np.abs(e.N[:, 1:2])), 0, 1); a += e.t(0, 0, -0.0320)
    if nah() and S.art != 'q': a += sum((rohr([(np.cos(w) * 0.007, 0, -0.0320 + np.sin(w) * 0.007), (np.cos(w) * 0.0130, 0, -0.0320 + np.sin(w) * 0.0130)], 0.0011, 5 / max(S.q, 1e-6), 'metall', AU, 1.0).stoff('glanz') for w in np.radians([45, 135, 225, 315])), M())
    a += dreh(spline([(0.0030, -0.018), (0.0066, -0.0135), (0.0040, -0.0105), (0.0072, -0.0065), (0.0040, -0.002), (0.0034, 0.0)], je(voll=3, pc=1, q=1)), je(voll=20, pc=10, q=6) / max(S.q, 1e-6), 'metall', AU, 1.0).stoff('glanz').r(90, 0, 0)
    q = np.array([[1, 0], [0.45, 0.45], [0, 1], [-0.45, 0.45], [-1, 0], [-0.45, -0.45], [0, -1], [0.45, -0.45]]); m = je(voll=36, pc=12, q=3); a += rohr(np.stack([0 * np.linspace(0, 1, m + 1), 0 * np.linspace(0, 1, m + 1), np.linspace(-0.002, 0.040, m + 1)], 1), 0.0040, 8, 'metall', AU, 1.0, quer=q if S.art != 'q' else q[::2], dreh_=1.5 if S.art != 'q' else 0, runde=False, zu=False).stoff('glanz')
    a += dreh([(0.0034, 0.039), (0.0056, 0.0400), (0.0056, 0.0425), (0.0034, 0.0435), (0.0034, 0.0640), (0.0052, 0.0650), (0.0046, 0.0680), (0, 0.0720)], je(voll=20, pc=10, q=6) / max(S.q, 1e-6), 'metall', AU, 1.0).stoff('glanz').r(90, 0, 0)
    for s in (1, -1):   # Bart: Platte mit Zähnen
        B = np.array([[0.002, 0.0445], [0.0120, 0.0445], [0.0195, 0.0425], [0.0165, 0.0480], [0.0120, 0.0500], [0.0120, 0.0535], [0.0200, 0.0525], [0.0165, 0.0580], [0.0120, 0.0600], [0.0110, 0.0635], [0.002, 0.0635]]) * [s, 1]; a += platte(B if s > 0 else B[::-1], 0.0045, 0.0008 if S.art == 'voll' else 0, 'metall', AU, 1.0).stoff('glanz').t(0, 0, -0.00225).r(90, 0, 0)


# ---------------------------------------------------------------- Münze
@modell('Muenze', 'Höllenmünze', G, 'Muenze', boden=False, ao=0.05, note='Geprägter Drachenkopf mit Glutaugen, Kranz aus Schuppen, geriffelte Kante; dreht sich.')
def muenze(a):
    n = je(voll=72, pc=24, q=14) / max(S.q, 1e-6); m = M()
    k = dreh(spline([(0, 0.045), (0.262, 0.045), (0.275, 0.060), (0.290, 0.085), (0.330, 0.088), (0.358, 0.075), (0.366, 0.050), (0.366, -0.050)], je(voll=2, pc=1, q=1)), n, 'metall', AU, 1.0, laengs=False, mod=(lambda t, y: 1 + 0.010 * np.sign(np.sin(48 * t)) * (np.abs(y) < 0.055)) if S.art == 'voll' else None).stoff('glanz'); r = np.hypot(k.P[:, 0], k.P[:, 2]); k.C = np.where(((r < 0.268) & (k.N[:, 1] > 0.8))[:, None], k.C * lin('#c88a50'), k.C)
    for s in (0, 180):
        d = skulptur('muenze', _drache(0.30, False), (-0.95, -1.25, -1.35), (0.95, 0.95, 1.15), 0.024, dict(voll=4000, pc=200, q=84), 'metall', lambda P, N: np.tile(lin(AUH), (len(P), 1)) * (0.55 + 0.55 * np.clip(P[:, 1:2] * 0.4 + 0.6 + 0.3 * N[:, 1:2], 0, 1)), g=1.0, b=je(voll=0.5, pc=1.6, q=3.0))
        for x in (-1, 1):
            for L, u in (([(0.30, 0.34, 0.10), (0.58, 0.58, 0.15), (0.88, 0.68, 0.12), (1.00, 0.98, 0.08), (0.78, 1.26, 0.05)], 0.19), ([(0.42, 0.05, 0.0), (0.78, 0.00, 0.08), (0.98, 0.14, 0.06), (1.02, 0.38, 0.05)], 0.11)): d = d + horn([(x * p, q, z) for p, q, z in L], u, (AU, AUH), je(voll=10, pc=4, q=3) / max(S.q, 1e-6), mat='glanz', seg=je(voll=4, pc=2, q=1))
            d = d + kugel(0.085, je(voll=10, pc=5, q=4) / max(S.q, 1e-6), 'weiss', '#ff6a18').stoff('gluehen').t(x * 0.300, 0.150, 0.235)
        q = k + d.s_(0.205, 0.205, 0.055).t(0, -0.035, 0).r(-90, 0, 0).t(0, 0.056, 0)
        if S.art != 'q': z = je(voll=28, pc=10); q = q + sum(((kristall(0.012, 0.052, 4, 'glanz', AUH).r(90, 0, 0) if i % 2 else kugel(0.0125, je(voll=8, pc=4) / max(S.q, 1e-6), 'metall', AUH, 1.0).stoff('glanz')).t(0, 0.050, 0.246).r(0, i * 360 / z, 0) for i in range(z)), M())
        m = m + q.r(90, 0, 0).r(0, s, 0)
    a.teil(m, (0, 0, 0), dreht(3))

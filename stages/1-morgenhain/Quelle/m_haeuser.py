"""Die drei Fachwerkhäuser: begehbar, mit Ziegeldach, Fenstern, Läden, Blumenkästen, Laterne und eingerichtetem Gebälk innen."""
from teile import *
from natur import *
from gestein import *
from dach import *
import shapely.geometry as sg

DUNKEL, MITTEL, HELL = '#a88074', '#ecbc98', '#ffe6c0'
TYP = {'A': dict(w=3.0, l=4.0, h=6.15, dach=['#ff8054', '#ff9a70', '#ee6844', '#ffb490', '#e05a38'], laden='#3cb4cc', tuer=0.0, vorn=[-2, 2], hinten=[2], rechts=[1, -3], links=[-1, 3], kr=[3, -1], kl=[1, -3], kamin=(1.61, -1.62), putz=('#fbf0d8', '#e2cda2'), wappen='#30a4bc'),
       'B': dict(w=3.0, l=3.0, h=6.15, dach=['#4cb0c8', '#68c4d8', '#3694ae', '#88d6e4', '#2c829c'], laden='#f07058', tuer=0.0, vorn=[-2, 2], hinten=[2], rechts=[0], links=[0], kr=[2, -2], kl=[2, -2], kamin=(-1.6, 0.47), putz=('#fbf0d8', '#e2cda2'), wappen='#ec6450'),
       'C': dict(w=2.0, l=3.0, h=5.58, dach=['#90c8a8', '#a8dcc0', '#74b090', '#c4ecd4', '#64a080'], laden='#ff9450', tuer=1.0, vorn=[-1], hinten=[1], rechts=[0], links=[0], kr=[2, -2], kl=[2, -2], kamin=None, putz=('#f6dcaa', '#d8b076'), wappen='#fc8a44')}
WY, WH, WB = 1.63, 1.10, 0.86   # Fenstermitte, Höhe, Breite


def dachlinie(W, H, ye=2.98, xe=None, n=None):
    """Geschweifte Dachlinie vom First (0, H) zur Traufe (xe, ye), gleichmäßig nach Länge."""
    xe = xe or W + 0.62; t = np.linspace(0, 1, 60); x = xe * t; y = H - (H - ye) * (1.32 * t - 0.32 * t ** 2); s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]; f = lambda q: (np.interp(q, s, x), np.interp(q, s, y)); return f, s[-1], lambda X: np.interp(abs(X), x, y)


def fenster(a, x, y, laden, kasten=False, seed=1, bl=0):
    """Fenster an der Wandebene z = 0 (außen +z), Mitte (x, y)."""
    b, h = WB, WH; m = M(); m = m + scheibe(b - 0.10, h - 0.10, 0.18)
    for s in (-1, 1): m = m + balken((s * (b / 2 - 0.02), -h / 2 - 0.02, 0.06), (s * (b / 2 - 0.02), h / 2 + 0.02, 0.06), 0.09, 0.17, HELL)
    m = m + balken((-b / 2 - 0.07, h / 2 + 0.03, 0.05), (b / 2 + 0.07, h / 2 + 0.03, 0.05), 0.10, 0.21, HELL) + balken((-b / 2 - 0.12, -h / 2 - 0.05, 0.05), (b / 2 + 0.12, -h / 2 - 0.05, 0.05), 0.08, 0.26, HELL)
    m = m + balken((0, -h / 2 + 0.02, 0.15), (0, h / 2 - 0.02, 0.15), 0.045, 0.06, MITTEL, f=0.008) + balken((-b / 2 + 0.03, 0.08, 0.15), (b / 2 - 0.03, 0.08, 0.15), 0.045, 0.06, MITTEL, f=0.008)
    for s in (-1, 1):   # Läden aus Brettern mit Bändern
        w = 0.33; n = 3 if S.art != 'q' else 1
        for i in range(n): m = m + quader(w / n - 0.006, h + 0.02, 0.035, 'metall', 0.008 if S.art == 'voll' else 0, 1, laden, tl=0.3).t(s * (b / 2 + 0.05 + w * (i + 0.5) / n), 0, 0.105)
        for y_ in (-0.36, 0.36):
            m = m + quader(w - 0.02, 0.055, 0.014, 'metall', 0.005 if S.art == 'voll' else 0, 0, '#5a5668', g=0.5).t(s * (b / 2 + 0.05 + w / 2), y_, 0.130)
            if S.art == 'voll': m = m + sum((niete(0.013, '#7c7888').t(s * (b / 2 + 0.05 + w * q), y_, 0.137) for q in (0.18, 0.5, 0.82)), M())
    a += m.t(x, y, 0)
    if kasten:
        g = np.random.default_rng(seed); K = M(); kb = b + 0.24
        K = K + quader(kb, 0.24, 0.035, 'eiche', 0.01, 0, MITTEL).t(0, 0, 0.36) + quader(kb, 0.03, 0.28, 'eiche', 0.006, 0, MITTEL).t(0, -0.11, 0.24) + quader(kb - 0.05, 0.02, 0.24, 'erde', 0, 0, '#c8a888', bs=1).t(0, 0.07, 0.23)
        for s in (-1, 1): K = K + quader(0.035, 0.24, 0.28, 'eiche', 0.01, 1, MITTEL).t(s * kb / 2, 0, 0.24) + balken((s * 0.32, -0.12, 0.30), (s * 0.32, -0.34, 0.06), 0.05, 0.05, DUNKEL, n=(1, 0, 0))
        a += K.t(x, y - h / 2 - 0.20, 0); y0 = y - h / 2 - 0.11; z = je(voll=11, pc=6, q=3); B = M()
        for i in range(z): p = np.array([x - kb / 2 + 0.08 + (kb - 0.16) * (i + 0.5) / z, y0, 0.20 + g.uniform(-0.05, 0.10)]); t = p + [g.uniform(-0.04, 0.04), g.uniform(0.13, 0.24), g.uniform(0.0, 0.10)]; f = [('#d83a1c', '#ff8050'), ('#f0e8e0', '#ffffff'), ('#e05a78', '#ffb4c0')][i % 3]; B = B + stiel([p, (p + t) / 2 + [0, 0.01, -0.01], t], 0.006, 0.004) + bluete(t, norm(np.array([g.uniform(-0.3, 0.3), 0.7, 0.6])), 0.075, 6, f, 'oval', 0.2, 0.7, 1, '#ffd24a', 0.26, seed=i)
        L = je(voll=70, pc=26, q=10); P = np.stack([x + g.uniform(-kb / 2 + 0.03, kb / 2 - 0.03, L), y0 + g.uniform(-0.05, 0.10, L), 0.24 + g.uniform(-0.08, 0.15, L)], 1); d = norm(np.stack([g.normal(0, 0.6, L), g.uniform(-0.5, 0.7, L), g.uniform(0.2, 1, L)], 1)); s_ = (70 / L) ** 0.4; B = B + blaetter(P, d, norm(np.stack([d[:, 0] * 0.2, np.ones(L), np.full(L, 0.5)], 1)), 0.11 * s_, 0.065 * s_, rampe(['#24602a', '#4c9a38', '#90cc54'], g.uniform(0.1, 0.9, L)), 'oval', None, 'blatt', 'gras', 0.5, g)
        a.wiege(B.stoff('gras'), (x, y0, 0.2), 1.0, 3, (1, 0, 0), ph=seed * 0.2 % 1) if False else a.__iadd__(B)


def kreuz(x, l=1.72, y0=0.62, y1=2.56, z=0.0, d=0.07): h = l / 2; return balken((x - h, y0, z), (x + h, y1, z), 0.11, d, MITTEL) + balken((x - h, y1, z), (x + h, y0, z), 0.11, d * 0.86, MITTEL)


def wand(a, W, T, fen, kr, seed, tuer=None, laden=None, putz=None, giebel=None, kasten=False, H=None):
    """Eine Wand in der xy-Ebene (außen +z bei 0, Breite 2 W): Putz, Sockel, Fachwerk, Fenster; danach vom Aufrufer gedreht. giebel = Dachlinie f(x)."""
    alt = a.fest; a.fest = M(); y1 = 3.12; Rg = np.random.default_rng(seed)
    form = sg.box(-W, 0, W, y1) if giebel is None else sg.Polygon([(-W, 0), (W, 0)] + [(x, giebel(x) - 0.03) for x in np.linspace(W, -W, 25)]); L = [(tuer - 0.62, -0.1, tuer + 0.62, 2.28)] if tuer is not None else []; f = loch(form, L + [(x - WB / 2 + 0.04, WY - WH / 2 + 0.04, x + WB / 2 - 0.04, WY + WH / 2 - 0.04) for x in fen]); fi = loch(form, L)
    a += putzflaeche(f, 0.30, *putz, seed=seed); i = putzflaeche(fi, 0.42, '#fff2d8', '#e4cfa6', seed=seed + 1); i = i.mat(np.diag([-1, 1, -1.0])); i.P[:, 0] *= 1; 
    if tuer is not None: i = putzflaeche(loch(form, [(-tuer - 0.62, -0.1, -tuer + 0.62, 2.28)]), 0.42, '#fff2d8', '#e4cfa6', seed=seed + 1).mat(np.diag([-1, 1, -1.0]))
    a += i.t(0, 0, -T)
    # Sockel aus Quadern
    n = max(3, int(round(2 * W / 0.5))); b = Rg.uniform(0.75, 1.25, n); xs = -W - 0.10 + np.r_[0, np.cumsum(b)] / b.sum() * (2 * W + 0.2)
    for x0, x1 in zip(xs[:-1], xs[1:]):
        for A, E in ([(x0, x1)] if tuer is None else [(x0, min(x1, tuer - 0.70)), (max(x0, tuer + 0.70), x1)]):
            if E - A > 0.06: a += mauerstein(A, E, -0.20, 0.47, 0.16, int(Rg.integers(1e9)), ['#b0a4a6', '#c4b6a4', '#988c9a', '#bcae9c'][int(Rg.integers(4))], 9, 0.006, z=0.04, vor=0.02, moos=MOOS, mh=0.95, unten=0.35)
    # Pfosten, Riegel, Kopfbänder
    st = [-W + 0.02, W - 0.02] + ([-1.0, 1.0] if W > 2.5 else [0.0]) if tuer is not None or giebel is not None else [-W + 0.02, W - 0.02] + [x for x in np.arange(-W + 2, W - 1, 2)]
    if tuer is not None and W < 2.5: st = [-W + 0.02, 0.0, W - 0.02]
    for x in st: a += balken((x, -0.02, 0.0), (x, 3.12, 0.0), 0.19, 0.17, DUNKEL, krumm=0.006); a += balken((x, 0.02, -T), (x, 3.05, -T), 0.17, 0.06, MITTEL, n=(0, 0, -1))
    R = [(-W, W)] if tuer is None else [(-W, tuer - 0.74), (tuer + 0.74, W)]
    for A, E in R:
        if E - A > 0.2: a += balken((A, 0.55, 0), (E, 0.55, 0), 0.15, 0.12, MITTEL); a += balken((A, 0.10, -T), (E, 0.10, -T), 0.20, 0.03, MITTEL, n=(0, 0, -1))
    a += balken((-W, 2.66, 0), (W, 2.66, 0), 0.13, 0.12, MITTEL); a += balken((-W, 2.66, -T), (W, 2.66, -T), 0.15, 0.05, MITTEL, n=(0, 0, -1)); a += balken((-W - 0.12, 3.10, 0), (W + 0.12, 3.10, 0), 0.22, 0.20, HELL)
    for s in (-1, 1): a += balken((s * (W - 0.05), 2.18, 0), (s * (W - 0.80), 3.00, 0), 0.12, 0.13, DUNKEL, krumm=0.02 * s)
    for x in kr: a += kreuz(x)
    for k, x in enumerate(fen):
        fenster(a, x, WY, laden, kasten, seed + k)
        # innen: Rahmen mit mattem Licht
        q = quader(WB - 0.12, WH - 0.12, 0.02, 'weiss', 0, 0, '#ffe9b8', bs=1).t(0, 0, 0.0) if S.art != 'q' else quader(WB - 0.12, WH - 0.12, 0.02, 'weiss', 0, 0, '#ffe9b8', bs=1); q = q + sum((balken((s * (WB / 2 - 0.02), -WH / 2 - 0.05, 0), (s * (WB / 2 - 0.02), WH / 2 + 0.05, 0), 0.10, 0.05, HELL, n=(0, 0, -1)) + balken((-WB / 2 - 0.05, s * WH / 2, 0), (WB / 2 + 0.05, s * WH / 2, 0), 0.10, 0.06, HELL, n=(0, 0, -1)) for s in (-1, 1)), M()) + balken((0, -WH / 2, 0), (0, WH / 2, 0), 0.045, 0.035, MITTEL, n=(0, 0, -1)) + balken((-WB / 2, 0.08, 0), (WB / 2, 0.08, 0), 0.045, 0.035, MITTEL, n=(0, 0, -1)); a += q.t(x, WY, -T - 0.005)
    if giebel is not None:
        for s in (-1, 1): a += balken((s * 0.72, 3.15, 0), (s * 0.72, giebel(0.72) - 0.10, 0) if giebel(0.72) < 4.2 else (s * 0.72, 4.12, 0), 0.14, 0.13, DUNKEL); a += balken((s * (W - 0.55), 3.22, 0), (s * 0.76, min(3.95, giebel(0.76) - 0.2), 0), 0.12, 0.10, MITTEL)
        if giebel(0) > 5: a += balken((0, 4.55, 0), (0, giebel(0) - 0.12, 0), 0.13, 0.10, DUNKEL)
    if tuer is not None:
        for s in (-1, 1): a += balken((tuer + s * 0.70, 0.0, -T - 0.02), (tuer + s * 0.70, 2.30, -T - 0.02), 0.17, T + 0.16, MITTEL); a += quader(0.20, 0.10, 0.20, 'eiche', 0.02, 0, HELL).t(tuer + s * 0.70, 2.23, 0.06)
        a += balken((tuer - 0.92, 2.40, -T - 0.02), (tuer + 0.92, 2.40, -T - 0.02), 0.22, T + 0.20, DUNKEL); a += quader(1.30, 0.09, T + 0.42, 'stein', 0.02, 0, '#cfc0ac').t(tuer, 0.0, -T / 2 + 0.10); n = 9 if S.art == 'voll' else 5 if S.art == 'pc' else 1   # Vordach aus Schindeln
        for i in range(n): a += quader(2.0 / n - 0.012, 0.035, 0.42, 'metall', 0.008, 2, laden).r(24, 0, 0).t(tuer - 1.0 + 2.0 * (i + 0.5) / n, 2.70, 0.24)
        for s in (-1, 1): a += balken((tuer + s * 0.86, 2.38, 0.12), (tuer + s * 0.86, 2.62, 0.36), 0.07, 0.06, MITTEL, n=(1, 0, 0))
    r = a.fest; a.fest = alt; return r


def laterne_klein(c='#2c8a9c'):
    """Wandlaterne, hängt bei (0,0,0) am Haken."""
    m = rohr(spline([(0, 0.06, -0.26), (0, 0.13, -0.12), (0, 0.06, 0.0)], 4), 0.014, 8, 'metall', '#4a4658', 0.5) + dreh([(0, 0.06), (0.02, 0.03), (0.02, 0.0), (0.12, -0.10), (0.125, -0.12), (0, -0.12)], 6 / max(S.q, 1e-6), 'metall', c, 0.4, hart=20)
    k = dreh([(0.075, -0.38), (0.10, -0.13)], 6 / max(S.q, 1e-6), 'weiss', None, hart=20, streu=0); k.C = np.tile(SCHEIBE, (len(k.P), 1)); m = m + k.stoff('fenster') + dreh([(0, -0.46), (0.03, -0.43), (0.085, -0.39), (0.09, -0.365), (0, -0.365)], 6 / max(S.q, 1e-6), 'metall', '#4a4658', 0.5, hart=20)
    for i in range(6): w = np.radians(60 * i); m = m + rohr([(np.cos(w) * 0.078, -0.38, np.sin(w) * 0.078), (np.cos(w) * 0.104, -0.13, np.sin(w) * 0.104)], 0.007, 5, 'metall', '#4a4658', 0.5)
    return m


def wappen(c):
    k = platte(kreis2d(0.50, 8 / max(S.q, 1e-6)) if False else np.array([[np.cos(w) * 0.50, np.sin(w) * 0.50] for w in np.radians(np.arange(8) * 45 + 22.5)]), 0.07, 0.014, 'eiche', DUNKEL) + platte(np.array([[np.cos(w) * 0.42, np.sin(w) * 0.42] for w in np.radians(np.arange(8) * 45 + 22.5)]), 0.09, 0.012, 'metall', c)
    R = [(0, 0.33), (0.20, 0), (0, -0.33), (-0.20, 0), (0, 0.33)]; k = k + sum((leiste(np.hypot(x1 - x0, y1 - y0) + 0.02, 0.030, 0.022, GOLD).r(0, 0, np.degrees(np.arctan2(y1 - y0, x1 - x0))).t((x0 + x1) / 2, (y0 + y1) / 2, 0.10) for (x0, y0), (x1, y1) in zip(R[:-1], R[1:])), M()) + leiste(0.62, 0.02, 0.014, GOLD).r(0, 0, 90).t(0, 0, 0.096); return k + stern(0.13, 0.03, 8, '#d8fff8').t(0, 0, 0.11)


def haus(a, typ):
    T = TYP[typ]; W, L, H = T['w'], T['l'], T['h']; g = np.random.default_rng(ord(typ)); dl, ln, gf = dachlinie(W, H); D = 0.14; giebel = lambda x: gf(x) - 0.10
    k = dict(laden=T['laden'], putz=T['putz']); a += wand(a, W, D, T['vorn'], [], 11, T['tuer'], giebel=giebel, kasten=True, **k).t(0, 0, L); hk = [x for x in ([-2, 0] if W > 2.5 else [-1])]
    a += wand(a, W, D, [-x for x in T['hinten']], [-x for x in hk], 21, giebel=giebel, **k).r(0, 180, 0).t(0, 0, -L); a += wand(a, L, D, [-z for z in T['rechts']], [-z for z in T['kr']], 31, **k).r(0, 90, 0).t(W, 0, 0); a += wand(a, L, D, T['links'], T['kl'], 41, **k).r(0, -90, 0).t(-W, 0, 0)
    for s in (-1, 1): a += wappen(T['wappen']).r(0, 0 if s > 0 else 180, 0).t(0, 3.88, s * (L + 0.02))
    la = laterne_klein(T['laden']); a.teil(la, (T['tuer'] - 0.94, 2.32, L + 0.44), pendelt(3.0, 3, (1, 0, 0.35)))
    a.teile[-1]['m'] = la.t(0, 0, 0)
    # Schwelle, Boden, Deckenbalken
    a += quader(2 * W - 0.1, 0.16, 2 * L - 0.1, 'erde', 0, 0, '#a08468', bs=1).t(0, -0.12, 0); n = je(voll=int(W * 7), pc=int(W * 5), q=int(W * 2.4)); br = (2 * W - 2 * D) / n
    for i in range(n):
        x = -W + D + br * (i + 0.5); q = g.uniform(-0.6, 0.6) * L * 0.5; c = [MITTEL, '#c88458', '#e09c6c', '#b8744c'][int(g.integers(4))]
        for z0, z1 in ((-L + D, q), (q, L - D)): a += quader(z1 - z0 - 0.008, br - 0.008, 0.04, 'eiche', 0.006 if S.art == 'voll' else 0, 0, c, bs=1, tl=2.0).r(-90, 90, 0).t(x, 0.02 + g.uniform(-0.002, 0.002), (z0 + z1) / 2)
    for z in ([-2, 0, 2] if L > 3.5 else [-1, 1]): a += balken((-W, 3.08, z), (W, 3.08, z), 0.20, 0.18, MITTEL, n=(0, 0, 1)).t(0, 0, -0.09); a += balken((0, 3.15, z - 0.07), (0, H - 0.25, z - 0.07), 0.16, 0.14, MITTEL)
    # Dach: innen Bretter und Sparren, außen Ziegel
    zz = L + 0.62; m_ = je(voll=12, pc=7, q=4); S_ = np.linspace(0, ln, m_ + 1); C = [np.array(dl(s)) for s in S_]
    for sd in (-1, 1):
        for i in range(m_):   # Schalung (von innen und unter der Traufe zu sehen)
            p, q = C[i], C[i + 1]; w = np.degrees(np.arctan2(q[1] - p[1], q[0] - p[0])); nn = np.array([-(q[1] - p[1]), q[0] - p[0]]); nn = nn / np.linalg.norm(nn); mi = (p + q) / 2 - nn * 0.05; m = quader(np.linalg.norm(q - p) + 0.004, 0.03, 2 * zz - 0.10, 'eiche', 0, 2, ['#a87450', '#94644a', '#b88058'][i % 3], bs=1, skal=0.5, tl=0.8 if S.art == 'voll' else 3).r(0, 0, w).t(mi[0], mi[1], 0); a += m if sd > 0 else m.r(0, 180, 0)
        def ort(s, x, sd=sd): X, Y = dl(np.clip(s, 0, ln)); X2, Y2 = dl(np.clip(s + 0.05, 0.05, ln)); X1, Y1 = dl(np.clip(s - 0.05, 0, ln - 0.05)); T_ = np.array([sd * (X2 - X1), Y2 - Y1, 0]); T_ /= np.linalg.norm(T_); return np.array([sd * X, Y, zz - x]), T_, np.array([-T_[1] * sd, abs(T_[0]), 0.0]) * 1.0
        a += ziegeldach(ort, ln + 0.06, 2 * zz, 17, int(zz * 9), T['dach'], 51 + sd, moos=0.30)
        for z in (zz - 0.02, -zz + 0.02):   # Ortgangbretter, geschweift
            Q = [np.array([sd * p[0], p[1] - 0.05, 0]) for p in (dl(s) for s in np.linspace(0, ln + 0.10, je(voll=16, pc=8, q=5)))]
            for (b1, b2, c, d_) in ((0.20, 0.06, MITTEL, 0.0), (0.07, 0.10, HELL, 0.10)): a += rohr([q + [0, d_, z] for q in Q], 1.0, stoff='eiche', c=c, quer=np.array([[-b2 / 2, -b1 / 2], [b2 / 2, -b1 / 2], [b2 / 2, b1 / 2], [-b2 / 2, b1 / 2]]), up=(0, 0, 1)) if False else sum((balken(q, p, b1, b2 + 0.02, c, n=(0, 0, 1 if z > 0 else -1), f=0.010).t(0, d_, z - (0.03 if z > 0 else -0.03)) for q, p in zip(Q[:-1], Q[1:])), M())
            e = np.array([*dl(ln)]); a += quader(0.26, 0.13, 0.16, 'eiche', 0.02, 0, HELL).r(0, 0, sd * 38).t(sd * (e[0] + 0.05), e[1] + 0.05, z)
        for i in range(je(voll=int(2 * zz / 0.62), pc=int(2 * zz / 0.62), q=0)):   # Sparrenköpfe
            z = -zz + 0.35 + 0.62 * i; p, q = np.array(dl(ln * 0.80)), np.array(dl(ln * 0.985)); a += balken((sd * p[0], p[1] - 0.14, z), (sd * q[0], q[1] - 0.13, z), 0.10, 0.10, DUNKEL, n=(0, 0, 1))
        a += balken((sd * (W + 0.02), 2.86, -zz + 0.2), (sd * (W + 0.02), 2.86, zz - 0.2), 0.16, 0.14, DUNKEL, n=(sd, 0, 0))
        for z in (L + 0.02, -L - 0.02): a += balken((sd * W, 2.05, z), (sd * (W + 0.46), 2.84, z), 0.10, 0.10, MITTEL, n=(0, 0, 1), krumm=0.03).t(0, 0, -0.05)
    a += firstziegel((0, H + 0.02, -zz - 0.04), (0, H + 0.02, zz + 0.04), 0.135, int(zz * 5), T['dach'][1:4:2], 61); a += balken((0, H - 0.18, -zz + 0.1), (0, H - 0.18, zz - 0.1), 0.18, 0.14, DUNKEL, n=(1, 0, 0)).t(-0.07, 0, 0)
    for z in (-zz + 0.05, zz - 0.05): a += dreh(spline([(0, 0.66), (0.012, 0.60), (0.10, 0.42), (0.085, 0.36), (0.05, 0.33), (0.075, 0.26), (0.06, 0.18), (0.09, 0.08), (0.10, 0.0)], 3), 20, 'metall', GOLD, 1.0, hart=60).t(0, H + 0.08, z)
    if T['kamin']: x, z = T['kamin']; y = gf(x) - 0.55; a += ziegelkamin(0.66, 0.66, 6.02 - y, 12, seed=71).t(x, y, z); a += quader(0.60, gf(x) - 0.4, 0.60, 'stein', 0.03, 0, '#c8b8a0').t(x, (gf(x) - 0.4) / 2, z) if False else M()


for t_, de_ in (('A', 'Langhaus mit rotem Dach'), ('B', 'Haus mit blaugrünem Dach'), ('C', 'Kleines Haus mit grünem Dach')): modell('House' + t_, de_, 'Dorf', 'RW_House' + t_, stufen=2, ao=0.55, note='Einzeln gedeckte Ziegel, Fachwerk, Läden, Blumenkästen; begehbar; Laterne pendelt')(lambda a, t=t_: haus(a, t))

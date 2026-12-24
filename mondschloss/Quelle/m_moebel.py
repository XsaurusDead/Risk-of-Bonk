"""Möbel. Maße, Ursprung und Blickrichtung (+z) wie bei den bisherigen Bausteinen."""
from teile import *


# ================================================================ Bücherregal
def regalgestell(a):
    st, bo = 'nuss', 'eiche'; b, h = 1.462, 2.40; w = b / 2
    for s in (-1, 1):   # Wangen mit vorgesetzter Säule
        a += quader(0.05, 2.16, 0.40, st, 0.006, 1, tl=0.2).t(s * (w - 0.055), 1.20, 0)
        a += quader(0.085, 0.16, 0.05, st, 0.006, 1).t(s * (w - 0.06), 0.62, 0.19); a += quader(0.085, 0.10, 0.05, st, 0.006, 1).t(s * (w - 0.06), 2.20, 0.19)
        a += dreh(spline([(0.03, 0.70), (0.036, 0.72), (0.026, 0.75), (0.030, 1.0), (0.030, 1.9), (0.026, 2.10), (0.036, 2.13), (0.03, 2.15)], 3), 14, st, None, 0.1, mod=(lambda t, y: 1 + 0.07 * np.cos(8 * t + 14 * y)) if voll() else None).t(s * (w - 0.06), 0, 0.185)
        for y in (0.735, 2.115): a += dreh([(0.028, y - 0.012), (0.041, y), (0.028, y + 0.012)], 14, 'metall', GOLD, 1.0, hart=180).t(s * (w - 0.06), 0, 0.185)
        a += stern(0.026, 0.004).t(s * (w - 0.06), 0.62, 0.2155); a += stern(0.022, 0.004).t(s * (w - 0.06), 2.20, 0.2155)
    a += bretter(b - 0.14, 1.67, 6 if voll() else 2, 0.018, bo, c='#b98f74', tl=0.4).t(0, 1.455, -0.17)   # Rückwand
    for y in (0.737, 1.117, 1.502, 1.887): a += quader(b - 0.15, 0.03, 0.33, bo, 0.005, 0, tl=0.24).t(0, y - 0.015, -0.005); a += leiste(b - 0.17, 0.012, 0.006).t(0, y - 0.016, 0.163)
    a += quader(b - 0.02, 0.045, 0.425, st, 0.01, 0, tl=0.3).t(0, 0.0225, 0); a += quader(b - 0.06, 0.05, 0.41, st, 0.012, 0, tl=0.3).t(0, 0.07, 0)   # Sockel
    a += quader(b - 0.10, 0.60, 0.34, st, 0.0, 0, tl=0.5, c='#8a7a74').t(0, 0.40, -0.01)
    for s in (-1, 1):   # Schubladen mit Goldgriff
        x = s * 0.325; a += quader(0.60, 0.215, 0.022, bo, 0.007, 0, lf=True).t(x, 0.565, 0.172); a += quader(0.50, 0.125, 0.012, st, 0.006, 0).t(x, 0.565, 0.185); a += juwel(0.018, 0.028).t(x, 0.565, 0.190)
        a += quader(0.60, 0.30, 0.022, bo, 0.007, 0, lf=True).t(x, 0.285, 0.172); a += quader(0.50, 0.205, 0.010, st, 0.006, 0).t(x, 0.285, 0.184)
        if voll(): a += schnecke(0.05, 1.4, 0.0045).t(x - 0.075, 0.285, 0.193); a += schnecke(0.05, 1.4, 0.0045, spiegel=True).t(x + 0.075, 0.285, 0.193)
        a += stern(0.045, 0.005).t(x, 0.285, 0.190)
    a += quader(b - 0.12, 0.05, 0.30, st, 0.008, 0, tl=0.4).t(0, 0.695, -0.01)
    a += quader(b - 0.04, 0.05, 0.40, st, 0.010, 0, tl=0.3).t(0, 2.295, 0); a += quader(b, 0.035, 0.425, st, 0.010, 0, tl=0.3).t(0, 2.335, 0); a += band(b - 0.12, 0.05).t(0, 2.262, 0.2035); a += quader(b - 0.10, 0.075, 0.04, st, 0.004, 0).t(0, 2.262, 0.181)
    a += kurvbrett((-0.60, 0.60), lambda x: 2.35 + 0 * x, lambda x: 2.372 + 0.118 * np.cos(np.clip(x / 0.60, -1, 1) * np.pi / 2) ** 2 + 0.012 * np.cos(x * 21) * (np.abs(x) < 0.45), 0.045, 0.008, st).t(0, 0, 0.15)
    a += juwel(0.026, 0.042).t(0, 2.415, 0.172)
    if voll():
        for s in (-1, 1): q = schnecke(0.042, 1.5, 0.005, spiegel=s > 0); a += q.t(s * 0.115, 2.405, 0.176); a += schnecke(0.028, 1.3, 0.004, spiegel=s < 0).t(s * 0.235, 2.392, 0.176)
    for s in (-1, 1): a += dreh(spline([(0.0, 0.10), (0.012, 0.085), (0.006, 0.066), (0.024, 0.045), (0.026, 0.025), (0.012, 0.01), (0.026, 0.0)][::-1], 3), 14, 'metall', GOLD, 1.0).t(s * (w - 0.06), 2.352, 0.13)


def regalbuch(b, h, t, c, r):
    """Buch im Regal: nur sichtbare Seiten (Rücken, Kopf, Flanken)."""
    n = 5 if ganz() else 2 if voll() else 1; aus = min(b * 0.30, 0.013); z0 = 0.135 - aus - r.uniform(0, 0.028); w = np.linspace(-np.pi / 2, np.pi / 2, n + 1) if voll() else np.array([-np.pi / 2, np.pi / 2]); X, Z = np.sin(w) * b / 2, z0 + np.cos(w) * aus if voll() else np.full(2, z0 + aus); u0 = r.uniform()
    def st(x, z, y0, y1, nx, nz, stoff, c, g=0.0, sk=1.0):
        k = len(x); P = np.concatenate([np.c_[x, np.full(k, y0), z], np.c_[x, np.full(k, y1), z]]); i = np.arange(k - 1); F = np.concatenate([np.stack([i, i + 1, i + k + 1], 1), np.stack([i, i + k + 1, i + k], 1)]); N = np.tile(np.c_[nx, 0 * nx, nz], (2, 1)); q = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(z)))]
        U = uv(stoff, np.repeat([y0, y1], k), np.tile(q, 2) + 0.01, u0, sk); return M(P, N, U, None, np.full(2 * k, g), F).f(c)
    nx, nz = np.sin(w), np.cos(w)
    if not voll(): nx, nz = np.array([-0.62, 0.62]), np.full(2, 0.785); sk = 0.28   # Quest: eine Fläche, aber wie gewölbt beleuchtet
    else: sk = 1.0
    m = st(X, Z, 0, h, nx, nz, 'leder', c, 0.0, 1.0 if voll() else 0.6); s = np.ones(2)
    m = m + st(np.array([-b / 2] * 2), np.array([-t + z0, Z[0]]), 0, h, -s, 0 * s, 'leder', c, 0.0, sk) + st(np.array([b / 2] * 2), np.array([Z[-1], -t + z0]), 0, h, s, 0 * s, 'leder', c, 0.0, sk)
    P = np.array([[-b / 2, h, Z[0]], [b / 2, h, Z[-1]], [b / 2, h, z0 - t], [-b / 2, h, z0 - t]]) + ([0, -0.004, 0] if voll() else 0); m = m + M(P, np.tile([0, 1.0, 0], (4, 1)), uv('seiten', P[:, 2], P[:, 0] + 0.1, u0), None, None, np.array([[0, 1, 2], [0, 2, 3]])).f('#fff2d4')
    if voll():
        for y in sorted(r.uniform(0.1, 0.9, 3)) if r.uniform() < 0.3 else (0.13, 0.27, 0.86): m = m + st(X * 1.02, Z + 0.0012, y * h - 0.0035, y * h + 0.0035, nx, nz, 'metall', GOLD, 0.9)
        if r.uniform() < 0.6: m = m + st(X * 0.8, Z + 0.0010, h * 0.45, h * 0.70, nx, nz, 'papier' if r.uniform() < 0.4 else 'leder', '#f0d898' if r.uniform() < 0.5 else '#2a1c20')
        elif b > 0.03: m = m + stern(b * 0.36, 0.0015, 8).t(0, h * 0.55, z0 + aus + 0.0005)
    else:   # Quest: dieselben Bücher wie am PC (gleiche Zufallszahlen), Goldbänder und Schildchen als einzelne Flächen
        if r.uniform() < 0.3: r.uniform(0.1, 0.9, 3)
        for y in (0.16, 0.86): m = m + st(X, Z + 0.0016, y * h - 0.0055, y * h + 0.0055, nx, nz, 'metall', GOLD, 0.7)
        if r.uniform() < 0.6: pa, he = r.uniform() < 0.4, r.uniform() < 0.5; m = m + st(X * 0.74, Z + 0.0014, h * 0.45, h * 0.70, nx, nz, 'papier' if pa else 'leder', '#f0d898' if he else '#2a1c20')
    return m


def fuellen(a, plan, seed):
    """Vier Bretter füllen. plan: je Brett eine Zeichenkette, B Bücher, S Stapel, G Glaskugel, F Fläschchen, R Rollen, K Kristall, T Totenkopf, L Lücke."""
    r = np.random.default_rng(seed)
    for brett, teileliste in zip((0.737, 1.117, 1.502, 1.887), plan):
        hmax = 0.335 if brett < 1.8 else 0.33; bl = len(teileliste); grenze = np.linspace(-0.60, 0.60, bl + 1)
        for i, was in enumerate(teileliste):
            x0, x1 = grenze[i] + 0.004, grenze[i + 1] - 0.004; xm = (x0 + x1) / 2
            if was == 'B':
                x = x0
                while x < x1 - 0.02:
                    b = min(x1 - x, r.uniform(0.026, 0.058)); h = r.uniform(0.21, hmax - 0.01); c = LEDER[int(r.integers(len(LEDER)))]; m = regalbuch(b, h, r.uniform(0.16, 0.2), c, r)
                    if b < 0.018: break
                    if x1 - x - b < 0.05 and r.uniform() < 0.5: w = -r.uniform(6, 13); m = m.r(0, 0, w).t(0, abs(np.sin(np.radians(w))) * b / 2, 0); x += h * np.sin(np.radians(-w)) * 0.4
                    a += m.t(min(x + b / 2, x1 - b / 2), brett, 0); x += b + 0.0015
            elif was == 'S':
                y = brett
                for k in range(4): h = r.uniform(0.034, 0.055); bb = min(x1 - x0, 0.25) - 0.02 * k; q = buch(h, bb, 0.17, LEDER[int(r.integers(len(LEDER)))], k + seed, 2, fein=False); a += q.r(0, 0, -90).t(-bb / 2, h / 2, 0).r(0, r.uniform(-8, 8), 0).t(xm, y, 0.02); y += h
                if voll(): a += dreh([(0, 0), (0.03, 0), (0.026, 0.02), (0.012, 0.03), (0.02, 0.05), (0, 0.055)], 14, 'metall', GOLD, 1).t(xm, y, 0.02)
            elif was == 'G':
                a += dreh(spline([(0, 0), (0.055, 0), (0.05, 0.014), (0.026, 0.03), (0.03, 0.045), (0.046, 0.055)], 3, (1,)), 20, 'metall', GOLD, 1).t(xm, brett, 0.02); a += kugel(0.075, 26, 'metall', '#7fd8ff').stoff('aqua').verlauf('#3a5ac8', '#b0f0ff').t(xm, brett + 0.118, 0.02)
                if voll():
                    for k in range(3): a += rohr([(np.cos(k * 2.09) * 0.045, 0.05, np.sin(k * 2.09) * 0.045), (np.cos(k * 2.09) * 0.075, 0.09, np.sin(k * 2.09) * 0.075), (np.cos(k * 2.09) * 0.077, 0.13, np.sin(k * 2.09) * 0.077)], 0.004, 6, 'metall', GOLD, 1).t(xm, brett, 0.02)
            elif was == 'F':
                nf = 4 if x1 - x0 > 0.25 else 3
                for k in range(nf):
                    x = x0 + (k + 0.5) * (x1 - x0) / nf; s = r.uniform(0.85, 1.25); mat, gl, fu = (('aqua', '#4a90c0', '#8ff6ff'), ('lila', '#8a50b0', '#e0a0ff'), ('gruen', '#4a9a60', '#a0ffb0'), ('flamme', '#c08040', '#ffc060'))[int(r.integers(4))]; rad = 0.028 * s
                    a += flasche([(rad * 0.8, 0), (rad, 0.012), (rad * 1.05, 0.05 * s), (rad * 0.55, 0.082 * s), (rad * 0.36, 0.095 * s), (rad * 0.36, 0.125 * s), (rad * 0.48, 0.130 * s)], gl, fu, 0.55, 14, True, mat).t(x, brett, r.uniform(0.0, 0.07))
            elif was == 'R':
                for k in range(6):
                    y = brett + 0.022 + (0.037 if k >= 3 else 0) + (0.036 if k == 5 else 0); x = xm + ((k % 3) - 1) * 0.045 + (0.022 if k >= 3 else 0) if k < 5 else xm; rr = 0.02; a += dreh([(0, -0.10), (rr, -0.10), (rr, 0.10), (rr * 0.72, 0.10), (rr * 0.72, 0.085), (0, 0.085)] if voll() else [(rr, -0.08), (rr, 0.10), (0, 0.10)], 12, 'papier', '#f2dfb0').r(90, 0, 0).t(x, y, 0.02); 
                    if voll(): a += dreh([(rr * 1.02, -0.012), (rr * 1.12, 0), (rr * 1.02, 0.012)], 12, 'samt', WEIN, hart=180).r(90, 0, 0).t(x, y, 0.05)
            elif was == 'K':
                a += dreh([(0, 0), (0.06, 0), (0.055, 0.02), (0.03, 0.03), (0, 0.032)], 10, 'stein', '#8a7a90').t(xm, brett, 0.02)
                for k, (dx, h, w) in enumerate(((0, 0.19, 0), (0.03, 0.12, -18), (-0.028, 0.14, 15))): a += kristall(0.022, h, 6, 'lila', '#d8a0ff').t(0, h * 0.42, 0).r(0, k * 70, w).t(xm + dx * 0.6, brett + 0.02, 0.02)
            elif was == 'T': a += schaedel(0.075).r(0, r.uniform(-25, 25), 0).t(xm, brett, 0.03)


def schaedel(r=0.075):
    """Kleiner Schädel, Blick nach +z, Unterkante y = 0."""
    import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'azgoroth', 'Quelle')); import sdf as D
    def f(P):
        Q = P / r; Q = Q * [1, 1, 1]; q = Q.copy(); q[:, 0] = np.abs(q[:, 0])
        d = D.ellipsoid(Q, (0, 1.12, -0.12), (0.80, 0.86, 0.98)); d = D.smin(d, D.ellipsoid(Q, (0, 0.55, 0.45), (0.46, 0.44, 0.46)), 0.25); d = D.smin(d, D.ellipsoid(q, (0.46, 0.72, 0.52), (0.20, 0.13, 0.26)), 0.15); d = D.smin(d, D.ellipsoid(Q, (0, 0.20, 0.42), (0.36, 0.17, 0.42)), 0.10)
        d = D.smax(d, -D.ellipsoid(q, (0.31, 0.92, 0.86), (0.21, 0.20, 0.32)), 0.06); d = D.smax(d, -D.ellipsoid(q, (0.05, 0.64, 0.98), (0.07, 0.13, 0.2)), 0.04); zahn = np.maximum(np.abs(Q[:, 1] - 0.37) - 0.012, np.abs(Q[:, 0]) - 0.30); d = D.smax(d, -np.maximum(zahn, 0.4 - Q[:, 2]), 0.02)
        for k in range(-3, 4): d = D.smax(d, -np.maximum(np.maximum(np.abs(Q[:, 0] - k * 0.085) - 0.008, np.abs(Q[:, 1] - 0.37) - 0.10), 0.5 - Q[:, 2]), 0.015)
        return D.smax(d, -Q[:, 1] - 0.0 + 0.02, 0.02) * r
    lo, hi = np.array([-1, 0, -1.2]) * r, np.array([1, 2.05, 1.1]) * r; return sdfteil(f, lo, hi, r * (0.045 if voll() else 0.12), 'papier', '#efe2c4', 2600, leicht=0.06)


PLAENE = {'': ['BBBB', 'BSB', 'BBBB', 'BBG'], '_B': ['SBB', 'BBBB', 'FBB', 'BRB'], '_C': ['BBK', 'BBSB', 'BBBB', 'TBB'], '_D': ['BRBB', 'GBB', 'BBSB', 'BBBF']}
for _v, _p in PLAENE.items():
    def _mach(v=_v, p=_p):
        @modell('Bookcase_2_hub' + v, 'Bücherregal' + {'': '', '_B': ' mit Fläschchen und Rollen', '_C': ' mit Kristall und Schädel', '_D': ' mit Glaskugel'}[v], 'Möbel', 'Bookcase_2_hub' if v else True, 59 if not v else 0, 'Vier Füllungen im Wechsel, damit sich die 59 Regale nicht gleichen', ao=0.22, wand=True)
        def f(a): S.spar = True; regalgestell(a); fuellen(a, p, 11 + sum(map(ord, v)))
    _mach()


# ================================================================ Eule (Schnitzfigur an Kamin, Bett und Regal)
def eule(h=0.3, stoff='metall', c=GOLD, g=1.0, tris=5200):
    import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'azgoroth', 'Quelle')); import sdf as D
    def f(P):
        Q = P / h; q = Q.copy(); q[:, 0] = np.abs(q[:, 0]); schupp = 0.010 * np.maximum(0, np.sin(Q[:, 1] * 46 + 2.2 * np.cos(np.arctan2(Q[:, 0], Q[:, 2]) * 11))) * (Q[:, 1] < 0.60) * (Q[:, 1] > 0.12)
        d = D.ellipsoid(Q, (0, 0.38, 0), (0.205, 0.30, 0.185)) - schupp; d = D.smin(d, D.ellipsoid(Q, (0, 0.73, 0.01), (0.205, 0.175, 0.175)), 0.05); d = D.smin(d, D.cone(q, np.array([0.12, 0.82, 0.02]), np.array([0.185, 0.985, 0.0]), 0.055, 0.008), 0.05)
        d = D.smin(d, D.ellipsoid(q, (0.088, 0.735, 0.135), (0.098, 0.098, 0.045)), 0.02); d = D.smax(d, -D.sphere(q, (0.088, 0.735, 0.205), 0.045), 0.01); d = D.smin(d, D.sphere(q, (0.088, 0.735, 0.158), 0.036), 0.004); d = D.smin(d, D.cone(Q, np.array([0, 0.70, 0.165]), np.array([0, 0.63, 0.205]), 0.030, 0.006), 0.012)
        fl = D.ellipsoid(q, (0.195, 0.40, -0.03), (0.055, 0.27, 0.15)) - 0.010 * np.maximum(0, np.sin(Q[:, 1] * 38 - Q[:, 2] * 26)); d = D.smin(d, fl, 0.018); d = D.smin(d, D.ellipsoid(q, (0.085, 0.085, 0.10), (0.06, 0.05, 0.085)), 0.02); d = D.smin(d, D.cone(Q, np.array([0, 0.16, -0.12]), np.array([0, 0.03, -0.24]), 0.09, 0.05, 1.2, 0.5), 0.05)
        return D.smax(d, 0.03 - Q[:, 1], 0.01) * h
    return sdfteil(f, np.array([-0.3, 0, -0.32]) * h, np.array([0.3, 1.04, 0.28]) * h, h * (0.017 if voll() else 0.05), stoff, c, tris, g=g, leicht=0.035)


# ================================================================ Himmelbett
@modell('BedTwin1', 'Himmelbett mit Sternendecke', 'Möbel', note='Vorhänge und Baldachin wehen leicht, Laterne pendelt', ao=0.45)
def bett(a):
    st = 'nuss'; w, l = 0.90, 1.165; hp = 2.05
    for sx in (-1, 1):   # Pfosten
        for sz in (-1, 1):
            q = 0.92 if sz > 0 else 1.0; x, z = sx * (w - 0.02), sz * (l - 0.01)
            a += quader(0.105, 0.10, 0.105, st, 0.012, 1).t(x, 0.09, z); a += tatze(0.05, 0.036).t(x, 0, z) if voll() else quader(0.07, 0.04, 0.07, 'metall', 0, c=GOLD).t(x, 0.02, z)
            a += quader(0.09, 0.40, 0.09, st, 0.010, 1).t(x, 0.34, z)
            a += dreh(spline([(0.040, 0.54), (0.050, 0.56), (0.050, 0.58), (0.028, 0.62), (0.036, 0.72), (0.044, 0.80), (0.030, 0.96), (0.027, 1.02), (0.040, 1.05), (0.027, 1.08), (0.030, 1.30), (0.026, 1.72), (0.040, 1.80), (0.040, 1.83), (0.024, 1.88), (0.030, 1.94), (0.030, 1.96)], 5), 22, st, None, 0.12, mod=(lambda t, y: 1 + 0.10 * np.cos(4 * t + 26 * y) * ((y > 1.10) & (y < 1.70))) if voll() else None).t(x, 0, z)
            for y, r in ((0.60, 0.034), (1.05, 0.044), (1.80, 0.044)): a += dreh([(r * 0.8, y - 0.012), (r, y), (r * 0.8, y + 0.012)], 18, 'metall', GOLD, 1.0, hart=180, laengs=False).t(x, 0, z)
            a += stern(0.034, 0.005).t(x, 0.44, z + 0.045 if sz > 0 else z - 0.045) if sz > 0 else stern(0.034, 0.005).r(0, 180, 0).t(x, 0.44, z - 0.045)
            a += dreh(spline([(0.0, 0.15), (0.012, 0.125), (0.007, 0.10), (0.036, 0.065), (0.040, 0.04), (0.018, 0.015), (0.034, 0.0)][::-1], 4), 18, 'metall', GOLD, 1.0).t(x, 2.03, z)
    # Kopfteil: Bretter mit geschwungener Krone, Mond und Sterne, davor gepolstert
    kopf = lambda x: 1.02 + 0.26 * np.cos(np.clip(x / 0.86, -1, 1) * np.pi / 2) ** 1.6 + 0.02 * np.cos(x * 15)
    n = 8 if voll() else 1
    for i in range(n): x0 = -0.84 + 1.68 * i / n; a += kurvbrett((x0 + 0.001, x0 + 1.68 / n - 0.001), lambda x: 0.30 + 0 * x, lambda x: kopf(x) - 0.035, 0.035, 0.003, 'eiche', '#e8c8a8', True, 5 if n > 1 else 12).t(0, 0, -l + 0.01)
    x = np.linspace(-0.85, 0.85, det(48, 10)); a += rohr(np.c_[x, kopf(x) - 0.018, 0 * x], 1, 0, st, quer=recht2d(0.075, 0.05, 0.012, 2) if voll() else recht2d(0.07, 0.05), up=(0, 1, 0), runde=voll()).t(0, 0, -l + 0.01)
    if voll(): a += rohr(np.c_[x, kopf(x) - 0.046, 0 * x + 0.026], 0.0045, 6, 'metall', GOLD, 1.0).t(0, 0, -l + 0.01)
    a += platte(mond2d(0.085), 0.010, 0.003, 'metall', GOLD, 1.0).r(0, 0, 20).t(-0.02, 1.145, -l + 0.029); a += stern(0.045, 0.008).t(0.045, 1.155, -l + 0.029)
    for x, y, r in ((-0.24, 1.09, 0.026), (0.26, 1.10, 0.028), (-0.42, 1.03, 0.02), (0.44, 1.03, 0.02), (0.14, 1.21, 0.014), (-0.15, 1.20, 0.014)): a += stern(r, 0.006, 6).t(x, y, -l + 0.029)
    kn = [(x * 0.21, y * 0.13) for y in (-0.5, 0.5) for x in (-3, -2, -1, 0, 1, 2, 3)] + [((x + 0.5) * 0.21, 0) for x in (-3, -2, -1, 0, 1, 2)]; a += polster(1.62, 0.34, 0.055, kn, 'samt', WEIN, 54, 20, basis=0.015, breite=0.05).t(0, 0.81, -l + 0.028)
    # Fußteil
    fuss = lambda x: 0.60 + 0.085 * np.cos(np.clip(x / 0.86, -1, 1) * np.pi / 2) ** 1.4
    a += kurvbrett((-0.84, 0.84), lambda x: 0.16 + 0.05 * np.cos(x * np.pi / 0.84) * 0 + 0.045 * np.cos(np.clip(x / 0.8, -1, 1) * np.pi / 2), lambda x: fuss(x) - 0.03, 0.036, 0.008, st).t(0, 0, l - 0.01); x = np.linspace(-0.85, 0.85, det(40, 8)); a += rohr(np.c_[x, fuss(x) - 0.012, 0 * x], 1, 0, st, quer=recht2d(0.07, 0.045, 0.012, 2) if voll() else recht2d(0.07, 0.045), up=(0, 1, 0), runde=voll()).t(0, 0, l - 0.01)
    for sx in (-1, 0, 1): a += quader(0.50 if sx else 0.52, 0.25, 0.016, 'eiche', 0.007, 0).t(sx * 0.545, 0.405, l + 0.012)
    a += band(1.64, 0.055, 'schnitz').t(0, 0.565, l + 0.0095)
    a += juwel(0.045, 0.07, d=0.016).t(0, 0.405, l + 0.020)
    for sx in (-1, 1):
        a += stern(0.075, 0.009).t(sx * 0.545, 0.405, l + 0.020)
        if voll(): a += schnecke(0.06, 1.6, 0.006, spiegel=sx > 0).t(sx * 0.15, 0.415, l + 0.022); a += schnecke(0.045, 1.4, 0.005, spiegel=sx < 0).t(sx * 0.225, 0.39, l + 0.022)
        # Seitenwangen
        a += quader(0.045, 0.17, 2 * l - 0.10, st, 0.010, 2, tl=0.12).t(sx * (w - 0.015), 0.335, 0); a += band(2 * l - 0.16, 0.055, 'schnitz').r(0, 90 * sx, 0).t(sx * (w + 0.0085), 0.345, 0); a += leiste(2 * l - 0.12, 0.012, 0.01).r(0, 90, 0).t(sx * (w + 0.009), 0.405, 0)
    # Matratze, Laken, Decke mit Steppnähten, Kissen
    a += quader(1.66, 0.20, 2 * l - 0.14, 'samt', 0.06, 2, '#fbf3e2', tl=0.12, bs=4, kante=0, lf=True).t(0, 0.46, 0.0)
    def decke(u, v):
        s = (u - 0.5) * 2; z = -0.50 + v * 1.585; br = 0.875; t = np.abs(s); arc = np.clip((t - 0.80) / 0.20, 0, 1); x = np.sign(s) * np.where(t < 0.80, t / 0.80 * 0.80, 0.80 + 0.105 * np.sin(np.clip(arc * 2.2, 0, 1) * np.pi / 2)); y = 0.585 - 0.20 * np.clip(arc * 1.25 - 0.25, 0, 1) - 0.028 * (1 - np.cos(np.clip(arc * 2, 0, 1) * np.pi / 2))
        gx, gz = x / 0.20, (z + 0.50) / 0.20; stepp = np.maximum(np.abs(np.sin((gx + gz) * np.pi / 2)), 0) * np.abs(np.sin((gx - gz) * np.pi / 2)); y = y + 0.030 * stepp ** 0.55 * (t < 0.86) + 0.010 * np.sin(z * 7 + x * 3) * (arc < 0.3); x = x + np.sign(s) * 0.014 * np.sin(z * 24) * np.clip(arc * 1.5 - 0.4, 0, 1)
        y = y - 0.05 * np.clip((v - 0.965) / 0.035, 0, 1); return np.stack([x, y, z], -1)
    a += flaeche(decke, 72, 76, 'samt', NACHT, beid=True, LU=2.1, LV=1.6, minu=12, minv=9).s_(1, 1, 1)
    def saum(u, v): P = decke(u, np.full_like(u, 0.0)); w_ = v * np.pi * 1.1; P[..., 1] += 0.028 * np.sin(w_) + 0.004; P[..., 2] += -0.03 + 0.17 * v; return P + np.stack([0 * u, 0.012 + 0 * u, 0 * u], -1)
    a += flaeche(saum, 48, 8, 'samt', CREME, dick=0.010, minu=12, minv=2)
    if voll():
        for i in range(-3, 4):
            for j in range(0, 5):
                x, z = i * 0.20 + (0.10 if j % 2 else 0), -0.30 + j * 0.30
                if abs(x) < 0.68: a += stern(0.030, 0.003, 6).r(-90, 0, 0).t(x, 0.612, z)
    for sx in (-1, 1): a += kissen(0.70, 0.40, 0.19, 'samt', '#fffaf0', 26, 0.006, naht=KORDEL, seed=3 + sx).r(-62, 0, 0).r(0, sx * -4, 0).t(sx * 0.40, 0.70, -0.93)
    a += kissen(0.40, 0.40, 0.15, 'samt', WEIN, 24, 0.004, naht=KORDEL, seed=9).r(-58, 0, 8).t(0.05, 0.70, -0.76); a += stern(0.10, 0.006).r(-58, 0, 0).t(0.055, 0.742, -0.692)
    # Baldachin: Rahmen mit Goldband, Stoffhimmel, Schabracke, Eckvorhänge
    for sx in (-1, 1): a += quader(0.05, 0.075, 2 * l - 0.04, st, 0.010, 2, tl=0.2).t(sx * (w - 0.02), 2.0, 0); a += band(2 * l - 0.12, 0.045).r(0, 90 * sx, 0).t(sx * (w + 0.0065), 2.0, 0)
    for sz in (-1, 1): a += quader(2 * w - 0.08, 0.075, 0.05, st, 0.010, 0, tl=0.2).t(0, 2.0, sz * (l - 0.01)); a += band(2 * w - 0.14, 0.045).r(0, 0 if sz > 0 else 180, 0).t(0, 2.0, sz * (l + 0.0165))
    a += flaeche(lambda u, v: np.stack([(u - 0.5) * 1.74, 2.035 + 0.10 * np.sin(u * np.pi) * np.sin(v * np.pi) + 0.008 * np.sin(u * 40) * np.sin(v * np.pi), (0.5 - v) * 2.26], -1), 40, 20, 'samt', NACHT, minu=6, minv=5)
    if voll():
        r = np.random.default_rng(4)
        for k in range(26): u, v = r.uniform(0.08, 0.92, 2); a += stern(r.uniform(0.014, 0.036), 0.003, 6).r(90, r.uniform(0, 60), 0).t((u - 0.5) * 1.74, 2.028 + 0.10 * np.sin(u * np.pi) * np.sin(v * np.pi), (0.5 - v) * 2.26)
    def schabracke(L, n):
        def fn(u, v): x = (u - 0.5) * L; t = np.abs(np.sin(u * n * np.pi)); return np.stack([x, -v * (0.10 + 0.075 * t), 0.012 * np.sin(u * n * 2 * np.pi * 2) * v + 0.004], -1)
        m = flaeche(fn, n * 12, 5, 'samt', WEIN, dick=0.004, minu=n * 2, minv=1); x = np.linspace(0, 1, n * 10 + 1) if voll() else None
        if voll(): m = m + rohr(np.stack([(x - 0.5) * L, -(0.10 + 0.075 * np.abs(np.sin(x * n * np.pi))), 0.012 * np.sin(x * n * 4 * np.pi) + 0.006], 1), 0.005, 6, 'seil', KORDEL); m = m + sum(quaste(0.05, 0.009).t((k + 0.5) / n * L - L / 2, -0.178, 0.006) for k in range(n))
        return m
    a.tuch(schabracke(2 * w - 0.12, 7).t(0, 1.97, l + 0.018), 0.012, 3, (0, 0, 1)); a.tuch(schabracke(2 * w - 0.12, 7).r(0, 180, 0).t(0, 1.97, -l - 0.018), 0.012, 3, (0, 0, -1))
    for sx in (-1, 1): a.tuch(schabracke(2 * l - 0.12, 9).r(0, 90 * sx, 0).t(sx * (w + 0.008), 1.97, 0), 0.012, 3, (sx, 0, 0))
    def eck(u, v):   # Vorhang, in der Mitte mit Kordel gerafft
        y = 1.96 - v * 1.62; eng = np.exp(-((v - 0.60) / 0.13) ** 2); br = 0.20 * (1 - 0.62 * eng) * (1 + 0.25 * np.clip(v - 0.7, 0, 1)); x = (u - 0.5) * 2 * br; z = 0.034 * (1 - 0.3 * eng) * np.sin(u * 7 * np.pi + 0.5 * v); return np.stack([x - 0.05 * np.sin(v * np.pi), y, z], -1)
    for sx in (-1, 1):
        for sz in (-1, 1):
            m = flaeche(eck, 40, 26, 'samt', WEIN, dick=0.004, minu=8, minv=6); m = m + dreh(spline([(0.058, -0.02), (0.072, 0), (0.058, 0.02)], 3), 18, 'seil', KORDEL, hart=180, laengs=False).s_(1.25, 1, 0.75).t(-0.05, 0.988, 0); 
            if voll(): m = m + quaste(0.10, 0.013).t(0.0, 0.985, 0.055)
            a.tuch(m.r(0, 90 * sx, 0).t(sx * (w + 0.025), 0, sz * (l - 0.26)), 0.03, 2, (sx, 0, 0), oben=1.96)
    # Laterne unter dem Himmel
    q = M(); q += rohr([(0, 0, 0), (0, -0.16, 0)], 0.003, 6, 'metall', GOLD, 1.0); q += dreh(spline([(0.0, -0.15), (0.03, -0.165), (0.055, -0.20)], 3), 6 if not voll() else 24, 'metall', GOLD, 1.0); q += kugel(0.045, 20, 'metall', '#ffd98a').stoff('flamme').verlauf('#ffb050', '#fff0b8').t(0, -0.245, 0)
    for k in range(5 if voll() else 3): w_ = k * TAU / (5 if voll() else 3); q += rohr([(np.cos(w_) * r_, y, np.sin(w_) * r_) for r_, y in ((0.052, -0.20), (0.058, -0.245), (0.036, -0.292))], 0.003, 5, 'metall', GOLD, 1.0)
    q += dreh([(0, -0.315), (0.02, -0.305), (0.038, -0.29), (0.036, -0.285)], 18, 'metall', GOLD, 1.0); a.teil(q.t(0, 2.10, 0.1), (0, 2.10, 0.1), pendelt(3.5, 3, (0, 0, 1))); a.licht.append((0, 1.855, 0.1))


# ================================================================ Nachttisch mit Fächern
@modell('NightstandShelf', 'Nachttisch', 'Möbel', ao=0.25)
def nachttisch(a):
    for sx in (-1, 1):
        for sz in (-1, 1): a += dreh(spline([(0, 0), (0.016, 0), (0.024, 0.02), (0.024, 0.05), (0.014, 0.07), (0.022, 0.12), (0.024, 0.16), (0.018, 0.22), (0.018, 0.42), (0.024, 0.455), (0.018, 0.50), (0.018, 0.74), (0.024, 0.79), (0.024, 0.82)], 4, (1,)), 18, 'nuss', None, 0.1, mod=(lambda t, y: 1 + 0.08 * np.cos(6 * t + 30 * y) * (((y > 0.22) & (y < 0.42)) | ((y > 0.5) & (y < 0.74)))) if voll() else None).t(sx * 0.275, 0, sz * 0.145); a += dreh([(0.020, 0.045), (0.028, 0.055), (0.020, 0.065)], 16, 'metall', GOLD, 1.0, hart=180).t(sx * 0.275, 0, sz * 0.145)
    for y in (0.17, 0.455): a += quader(0.60, 0.028, 0.34, 'eiche', 0.006, 0, tl=0.08).t(0, y - 0.014, 0); a += leiste(0.50, 0.010, 0.006).t(0, y - 0.014, 0.172)
    a += quader(0.60, 0.33, 0.33, 'nuss', 0.008, 0).t(0, 0.985, 0); a += quader(0.50, 0.12, 0.02, 'eiche', 0.007, 0).t(0, 1.065, 0.170); a += quader(0.50, 0.14, 0.02, 'eiche', 0.007, 0).t(0, 0.915, 0.170); a += juwel(0.018, 0.028).t(0, 1.065, 0.180)
    a += dreh([(0.012, 0), (0.007, 0.01), (0.014, 0.022), (0, 0.027)], 14, 'metall', GOLD, 1.0).r(90, 0, 0).t(0, 0.915, 0.18)
    if voll():
        for s in (-1, 1): a += schnecke(0.030, 1.5, 0.0032, spiegel=s > 0).t(s * 0.075, 1.065, 0.182); a += stern(0.02, 0.004).t(s * 0.16, 0.915, 0.180)
    a += band(0.56, 0.028).t(0, 1.155, 0.1655); a += quader(0.68, 0.034, 0.385, 'nuss', 0.010, 0, tl=0.06).t(0, 1.192, 0.003)
    a += kurvbrett((-0.25, 0.25), lambda x: 0.775 - 0.055 * np.cos(np.clip(x / 0.25, -1, 1) * np.pi) ** 2 * (np.abs(x) > 0.1), lambda x: 0.82 + 0 * x, 0.014, 0.004, 'nuss').t(0, 0, 0.155)


# ================================================================ Schrank (im Schloss gestreckt: 1,2 x 1,8)
@modell('Cabinet', 'Zaubererschrank', 'Möbel', anzahl=2, wand=True, ao=0.25)
def schrank(a):
    z = lambda m: m.s_(1, 0.667, 1); st = 'nuss'
    a += quader(1.30, 0.90, 0.30, st, 0.004, 1, tl=0.3).t(0, 0.50, -0.02); a += quader(1.362, 0.035, 0.355, st, 0.010, 0, tl=0.1).t(0, 0.045, 0); a += quader(1.34, 0.03, 0.345, st, 0.008, 0, tl=0.1).t(0, 0.075, 0)
    for s in (-1, 1): a += z(tatze(0.05, 0.03)).t(s * 0.60, 0, 0.12); a += z(tatze(0.05, 0.03)).t(s * 0.60, 0, -0.13)
    a += quader(1.35, 0.028, 0.35, st, 0.009, 0, tl=0.1).t(0, 0.925, 0); a += band(1.28, 0.036).t(0, 0.894, 0.1345); a += quader(1.28, 0.05, 0.02, st, 0.003, 0).t(0, 0.894, 0.123)
    a += kurvbrett((-0.60, 0.60), lambda x: 0.938 + 0 * x, lambda x: 0.945 + 0.052 * np.cos(np.clip(x / 0.60, -1, 1) * np.pi / 2) ** 2, 0.04, 0.006, st).t(0, 0, 0.135); a += z(platte(mond2d(0.034), 0.007, 0.002, 'metall', GOLD, 1.0)).t(-0.008, 0.965, 0.156); a += z(stern(0.018, 0.006)).t(0.018, 0.967, 0.156)
    for s in (-1, 0, 1): a += dreh(spline([(0.024, 0.10), (0.030, 0.115), (0.020, 0.14), (0.024, 0.30), (0.024, 0.70), (0.020, 0.82), (0.030, 0.845), (0.024, 0.86)], 4), 18, st, None, 0.1, mod=(lambda t, y: 1 + 0.09 * np.cos(4 * t + 34 * y) * ((y > 0.17) & (y < 0.80))) if voll() else None).t(s * 0.63, 0, 0.14)
    for s in (-1, 1):   # Türen mit Bogenfüllung
        x = s * 0.315; a += quader(0.575, 0.565, 0.024, 'eiche', 0.007, 1, tl=0.12).t(x, 0.575, 0.138)
        bo = lambda w_, h_, n=20: np.vstack([[[-w_, -h_], [w_, -h_]], np.c_[w_ * np.cos(np.linspace(0, np.pi, det(n, 6))), h_ * 0.35 + 0.667 * w_ * np.sin(np.linspace(0, np.pi, det(n, 6)))]])
        F1, F2 = bo(0.225, 0.215), bo(0.195, 0.190); a += platte(F1, 0.012, 0.004, st).t(x, 0.585, 0.150); a += platte(F2, 0.004, 0.0, 'email', '#ffffff', 0.3, u0=0.36).t(x, 0.585, 0.1625)
        if voll(): a += rohr([(p[0], p[1], 0) for p in np.vstack([F1, F1[:1]])], 0.0045, 6, 'metall', GOLD, 1.0).t(x, 0.585, 0.163)
        a += z(stern(0.105, 0.008)).t(x, 0.60, 0.1665); a += z(juwel(0.024, 0.024)).t(x, 0.60, 0.176)
        for px, py, r in ((-0.13, 0.51, 0.02), (0.13, 0.51, 0.02), (0, 0.45, 0.024), (-0.12, 0.68, 0.016), (0.12, 0.68, 0.016)): a += z(stern(r, 0.004, 6)).t(x + px, py, 0.1665)
        a += dreh(spline([(0.010, 0), (0.006, 0.012), (0.015, 0.024), (0.011, 0.034), (0, 0.037)], 3), 16, 'metall', GOLD, 1.0).r(90, 0, 0).t(s * 0.055, 0.575, 0.150)
        a += quader(0.575, 0.145, 0.024, 'eiche', 0.007, 0, tl=0.12).t(x, 0.195, 0.138); a += quader(0.47, 0.085, 0.010, st, 0.005, 0).t(x, 0.195, 0.153)
        rg = [(np.cos(t) * 0.032, np.sin(t) * 0.0215 - 0.0215, 0) for t in np.linspace(0, TAU, 25 if voll() else 9)]; a += rohr(rg, 0.004, 7, 'metall', GOLD, 1.0, geschlossen=True).r(-14, 0, 0).t(x, 0.205, 0.166); a += z(niete(0.013)).t(x, 0.205, 0.158)
        a += z(kugel(0.03, 18, 'metall', GOLD, 1.0)).t(s * 0.63, 0.958, 0.13)


# ================================================================ Hocker, Tische, Stühle
@modell('Stool', 'Hocker des Stabhalters', 'Möbel')
def hocker(a):
    for k in range(3):
        w = np.radians(90 + k * 120); m = dreh(spline([(0, 0), (0.014, 0), (0.022, 0.02), (0.016, 0.05), (0.024, 0.16), (0.026, 0.22), (0.015, 0.34), (0.022, 0.40), (0.018, 0.54)], 4, (1,)), 18, 'nuss', None, 0.1); m = m + dreh([(0.018, 0.385), (0.027, 0.40), (0.018, 0.415)], 16, 'metall', GOLD, 1.0, hart=180) + kugel(0.018, 14, 'metall', GOLD, 1.0).t(0, 0.014, 0)
        A = rot(np.degrees(np.arctan2(0.055 * np.sin(w) * -1, 0.54)), 0, np.degrees(np.arctan2(0.055 * np.cos(w), 0.54))); a += m.mat(A).t(np.cos(w) * 0.205, 0, np.sin(w) * 0.205)
    t = np.linspace(0, TAU, 37 if voll() else 13); a += rohr(np.c_[np.cos(t) * 0.172, 0.20 + 0 * t, np.sin(t) * 0.172], 0.011, 10, 'nuss', None, 0.1, geschlossen=True)
    a += dreh(spline([(0.0, 0.525), (0.20, 0.525), (0.225, 0.535), (0.236, 0.553), (0.230, 0.573), (0.215, 0.5805), (0, 0.5805)], 4, (1, 5)), 40, 'eiche', None, 0.05, laengs=False, hart=30); a += dreh([(0.210, 0.5806), (0.212, 0.582), (0.198, 0.582), (0.196, 0.5806)], 40, 'metall', GOLD, 1.0, laengs=False)
    a += platte(stern2d(8, 0.055, 0.15, 0.10), 0.0012, 0, 'metall', GOLD, 1.0, unten=False).r(-90, 0, 0).t(0, 0.5806, 0); a += dreh([(0.232, 0.535), (0.240, 0.548), (0.232, 0.561)], 40, 'metall', GOLD, 1.0, hart=180, laengs=False)


@modell('TableLarge', 'Lesetisch', 'Möbel', anzahl=5, note='Tischplatte exakt auf alter Höhe', ao=0.5)
def lesetisch(a):
    for sx in (-1, 1):
        for sz in (-1, 1): a += drehbein(0.70, 0.058).t(sx * 1.24, 0, sz * 0.40)
    for sz in (-1, 1): a += kurvbrett((-1.19, 1.19), lambda x: 0.625 - 0.055 * np.exp(-(x / 0.22) ** 2) + 0.012 * np.cos(x * 9) - 0.02 * np.clip((np.abs(x) - 0.9) / 0.29, 0, 1), lambda x: 0.742 + 0 * x, 0.032, 0.005, 'nuss').t(0, 0, sz * 0.41); a += band(0.80, 0.042).r(0, 0 if sz > 0 else 180, 0).t(-0.66, 0.70, sz * 0.4265); a += band(0.80, 0.042).r(0, 0 if sz > 0 else 180, 0).t(0.66, 0.70, sz * 0.4265); a += juwel(0.028, 0.040).r(0, 0 if sz > 0 else 180, 0).t(0, 0.668, sz * 0.427)
    for sx in (-1, 1): a += kurvbrett((-0.35, 0.35), lambda x: 0.62 + 0.02 * np.cos(x * 9), lambda x: 0.742 + 0 * x, 0.032, 0.005, 'nuss').r(0, 90, 0).t(sx * 1.25, 0, 0); a += stern(0.045, 0.006).r(0, 90 * sx, 0).t(sx * 1.267, 0.69, 0)
    n = 5
    for i in range(n): a += quader(2.70, 0.036, 0.94 / n - 0.0015, 'eiche', 0.003, 0, tl=0.09).t(0, 0.792 - 0.0005 * (i % 2), -0.47 + (i + 0.5) * 0.94 / n)
    a += quader(2.80, 0.022, 1.04, 'nuss', 0.006, 0, tl=0.10).t(0, 0.763, 0)
    for sz in (-1, 1): a += quader(2.84, 0.042, 0.068, 'nuss', 0.012, 0, tl=0.06, lf=True).t(0, 0.790, sz * 0.504); a += leiste(2.72, 0.009, 0.006).t(0, 0.768, sz * 0.5385)
    for sx in (-1, 1): a += quader(0.068, 0.042, 0.94, 'nuss', 0.012, 2, tl=0.06, lf=True).t(sx * 1.386, 0.790, 0); a += leiste(0.96, 0.009, 0.006).r(0, 90, 0).t(sx * 1.4205, 0.768, 0)
    a += quader(1.10, 0.0022, 0.66, 'leder', 0, 0, '#3f8a78', tl=0.05).t(0, 0.8112, 0)
    for sz in (-1, 1): a += quader(1.10, 0.0026, 0.010, 'metall', 0, 0, GOLD, g=1.0).t(0, 0.8114, sz * 0.315); a += quader(1.02, 0.0026, 0.004, 'metall', 0, 0, GOLD, g=1.0).t(0, 0.8114, sz * 0.285)
    for sx in (-1, 1): a += quader(0.010, 0.0026, 0.64, 'metall', 0, 2, GOLD, g=1.0).t(sx * 0.535, 0.8114, 0); a += quader(0.004, 0.0026, 0.57, 'metall', 0, 2, GOLD, g=1.0).t(sx * 0.508, 0.8114, 0)
    if voll():
        for sx in (-1, 1):
            for sz in (-1, 1): a += platte(stern2d(4, 0.012, 0.035), 0.0014, 0, 'metall', GOLD, 1.0, unten=False).r(-90, 45, 0).t(sx * 0.47, 0.8113, sz * 0.25)
    a += rohr([(-1.18, 0.16, 0), (1.18, 0.16, 0)], 0.028, 14, 'nuss', None, 0.1); a += dreh(spline([(0.028, -0.12), (0.05, -0.05), (0.062, 0), (0.05, 0.05), (0.028, 0.12)], 4), 20, 'nuss', None, 0.1).r(0, 0, 90).t(0, 0.16, 0); a += dreh([(0.056, -0.012), (0.067, 0), (0.056, 0.012)], 20, 'metall', GOLD, 1.0, hart=180).r(0, 0, 90).t(0, 0.16, 0)
    for sx in (-1, 1): a += rohr([(sx * 1.20, 0.16, -0.39), (sx * 1.20, 0.16, 0.39)], 0.026, 12, 'nuss', None, 0.1)


@modell('Chair_1', 'Lesestuhl', 'Möbel', anzahl=13, ao=0.3)
def stuhl(a):
    S.spar = True
    for sx in (-1, 1):
        a += drehbein(0.43, 0.030, n=18, kopf=0.06).t(sx * 0.215, 0, 0.205); w = -0.045   # Hinterbein mit Lehnenpfosten, nach hinten geneigt
        p = bogen([(sx * 0.215, 0.0, -0.245), (sx * 0.215, 0.22, -0.205), (sx * 0.215, 0.46, -0.20), (sx * 0.215, 0.80, -0.222), (sx * 0.215, 1.05, -0.245)], 5); a += rohr(p, 1, 0, 'nuss', None, 0.08, quer=recht2d(0.040, 0.042, 0.008, 2) if voll() else recht2d(0.04, 0.042), up=(1, 0, 0), runde=voll())
        a += dreh(spline([(0.020, 0), (0.026, 0.010), (0.013, 0.022), (0.022, 0.045), (0.020, 0.058), (0.007, 0.075), (0, 0.095)], 4), 18, 'metall', GOLD, 1.0).t(sx * 0.215, 1.05, -0.245)
        a += rohr([(sx * 0.215, 0.13, -0.215), (sx * 0.215, 0.13, 0.205)], 0.012, 10, 'nuss')
    a += rohr([(-0.215, 0.13, 0.0), (0.215, 0.13, 0.0)], 0.012, 10, 'nuss'); a += dreh([(0.012, -0.03), (0.024, 0), (0.012, 0.03)], 14, 'metall', GOLD, 1.0, hart=180).r(0, 0, 90).t(0, 0.13, 0)
    for sz, z in ((1, 0.225), (-1, -0.215)): a += quader(0.40, 0.065, 0.024, 'nuss', 0.005, 0, tl=0.1).t(0, 0.40, z)
    a += band(0.36, 0.032).t(0, 0.40, 0.2385)
    for sx in (-1, 1): a += quader(0.024, 0.065, 0.40, 'nuss', 0.005, 2, tl=0.1).t(sx * 0.225, 0.40, 0)
    a += polster(0.49, 0.47, 0.050, [], 'samt', NACHT, 24, 24, basis=0.022, rund=0.28).r(-90, 0, 0).t(0, 0.430, 0.010)
    if voll(): u = recht2d(0.488, 0.468, 0.02, 3); u = np.vstack([u, u[:1]]); a += rohr(np.c_[u[:, 0], 0 * u[:, 0] + 0.436, u[:, 1] + 0.010], 0.0055, 6, 'seil', KORDEL)
    R = lambda m: m.r(-5.0, 0, 0).t(0, 0.52, -0.212)
    a += R(kurvbrett((-0.20, 0.20), lambda x: 0.0 + 0 * x, lambda x: 0.05 + 0 * x, 0.030, 0.006, 'nuss')); a += R(kurvbrett((-0.215, 0.215), lambda x: 0.455 + 0 * x, lambda x: 0.505 + 0.075 * np.cos(np.clip(x / 0.215, -1, 1) * np.pi / 2) ** 1.5, 0.034, 0.008, 'nuss')); a += R(polster(0.385, 0.405, 0.028, [(x * 0.11, y * 0.105) for x in (-1, 1) for y in (-1, 1)] if voll() else [], 'samt', NACHT, 22, 22, basis=0.012, knopf=GOLD, breite=0.03, rauten=False).t(0, 0.2525, 0.0)); a += R(polster(0.385, 0.405, 0.015, [], 'samt', NACHT, 8, 8, basis=0.004).r(0, 180, 0).t(0, 0.2525, 0.002))
    a += R(stern(0.062, 0.006).t(0, 0.2525, 0.036)); a += R(platte(mond2d(0.026), 0.006, 0.0015, 'metall', GOLD, 1.0).t(-0.004, 0.525, 0.017)); a += R(stern(0.012, 0.005, 6).t(0.012, 0.527, 0.017))


@modell('Sessel', 'Ohrensessel', 'Möbel', anzahl=7, note='Stoff bleibt einfärbbar (rot, grün, blau, violett)', ao=0.9)
def sessel(a):
    S.spar = not ganz()
    K = 1 / 0.42; m = M(); f = lambda q: q.stoff('farbe')
    for sx in (-1, 1): m += tatze(0.085, 0.045).t(sx * 0.42, 0, 0.36); m += tatze(0.085, 0.040).r(0, 180, 0).t(sx * 0.40, 0, -0.34)
    m += quader(0.98, 0.085, 0.84, 'nuss', 0.016, 0, lf=True).t(0, 0.125, 0.01); m += band(0.90, 0.045, 'schnitz').t(0, 0.127, 0.4315)
    for sx in (-1, 1): m += band(0.74, 0.045, 'schnitz').r(0, 90 * sx, 0).t(sx * 0.4915, 0.127, 0.01)
    m += f(quader(0.94, 0.13, 0.80, 'samt', 0.03, 0, bs=4, kante=0, lf=True).t(0, 0.225, 0.01))
    m += f(polster(0.76, 0.66, 0.065, [], 'samt', None, 30, 30, basis=0.10, rund=0.30).r(-90, 0, 0).t(0, 0.275, 0.085))   # Sitzkissen
    if voll(): u = recht2d(0.755, 0.662, 0.012, 4); u = np.vstack([u, u[:1]]); m += rohr(np.c_[u[:, 0], 0 * u[:, 0] + 0.374, u[:, 1] + 0.085], 0.007, 6, 'seil', KORDEL)
    kn = [(x * 0.15, y * 0.135) for y in (-1, 1) for x in (-1.5, -0.5, 0.5, 1.5)] + [(x * 0.15, y * 0.135) for y in (-2, 0, 2) for x in (-1, 0, 1)]
    r = polster(0.70, 0.78, 0.085, kn, 'samt', None, 52, 58, basis=0.02, breite=0.050, knopf=GOLD); gk = r.K == 0; pk = r   # Rücken mit Knöpfen
    st, kn_ = trenne(r); R = lambda q: q.r(-8, 0, 0).t(0, 0.645, -0.270); m += R(f(st)); m += R(kn_) if kn_ is not None else M()
    kontur = lambda x: 0.40 + 0.060 * np.cos(np.clip(x / 0.40, -1, 1) * np.pi / 2) ** 1.2
    m += R(f(kurvbrett((-0.41, 0.41), lambda x: -0.52 + 0 * x, kontur, 0.075, 0.028, 'samt', None).t(0, 0, -0.035))); x = np.linspace(-0.40, 0.40, det(30, 7)); m += R(rohr(np.c_[x, kontur(x) + 0.004, 0 * x - 0.030], 1, 0, 'nuss', None, 0.12, quer=recht2d(0.085, 0.040, 0.014, 2) if voll() else recht2d(0.085, 0.040), up=(0, 1, 0), runde=voll())); m += R(platte(mond2d(0.030), 0.008, 0.002, 'metall', GOLD, 1.0).t(-0.006, 0.450, 0.012)); m += R(stern(0.015, 0.007, 6).t(0.012, 0.452, 0.012))
    lehne = lambda z: 0.545 + 0.44 * (lambda k: k * k * (3 - 2 * k))(np.clip((-0.03 - z) / 0.25, 0, 1)) + 0.012 * np.cos((z - 0.38) * 9) * (z > 0)
    for sx in (-1, 1):   # Armlehne mit gerolltem Rand, die hinten zum Ohr aufsteigt; vorn Rosette und Nägel
        m += f(kurvbrett((-0.392, 0.375), lambda x: 0.17 + 0 * x, lambda x: lehne(-x) - 0.01, 0.092, 0.030, 'samt', None, nx=44).r(0, 90, 0).t(sx * 0.432, 0, 0))
        z = np.linspace(0.400, -0.372, det(40, 9)); m += f(rohr(np.c_[0 * z + sx * 0.438, lehne(z), z], lambda t: 0.066 - 0.016 * np.clip((t - 0.45) / 0.4, 0, 1), 20, 'samt'))
        m += dreh(spline([(0, 0.020), (0.016, 0.017), (0.026, 0.009), (0.044, 0.006), (0.050, -0.002)], 3), 24, 'metall', GOLD, 1.0, hart=60).r(90, 0, 0).t(sx * 0.438, lehne(0.40), 0.402); m += stern(0.030, 0.003).t(sx * 0.438, lehne(0.40), 0.417) if voll() else M()
        if voll():
            for i in range(9): m += niete(0.0085).t(sx * 0.432 + sx * 0.034, 0.215 + i * 0.030, 0.3915); m += niete(0.0085).t(sx * 0.432 - sx * 0.034, 0.215 + i * 0.030, 0.3915)
    if voll():
        for i in range(27): m += niete(0.0085).t(-0.455 + i * 0.035, 0.190, 0.4215)
    q = kissen(0.36, 0.36, 0.13, 'samt', CREME, 24, 0.004, naht=KORDEL, seed=5) + stern(0.085, 0.008).t(0, 0, 0.060); m += q.r(-16, 0, 9).t(0.05, 0.575, -0.085)
    a += m.t(0, 0, 0.0).s_(K)


def trenne(m):
    """Polster und Knöpfe eines tufted-Teils trennen (Knöpfe haben Glanz)."""
    g = m.G[m.F[:, 0]] > 0.5
    def nimm(s):
        F = m.F[s]
        if not len(F): return None
        i, inv = np.unique(F, return_inverse=True); return M(m.P[i], m.N[i], m.U[i], m.C[i], m.G[i], inv.reshape(-1, 3), m.K[s])
    return nimm(~g), nimm(g)


@modell('D_Chair', 'Thron des Händlers', 'Möbel', ao=0.35)
def thron(a):
    st = 'nuss'
    for sx in (-1, 1):
        a += drehbein(0.42, 0.034, n=20).t(sx * 0.255, 0, 0.275); a += dreh(spline([(0.030, 0.42), (0.034, 0.44), (0.020, 0.47), (0.028, 0.53), (0.020, 0.60), (0.030, 0.63), (0.030, 0.645)], 4), 18, st, None, 0.1).t(sx * 0.255, 0, 0.275)
        p = bogen([(sx * 0.255, 0, -0.335), (sx * 0.255, 0.24, -0.285), (sx * 0.255, 0.46, -0.275), (sx * 0.255, 0.80, -0.300), (sx * 0.255, 1.08, -0.330)], 6); a += rohr(p, 1, 0, st, None, 0.1, quer=recht2d(0.05, 0.052, 0.010, 3) if voll() else recht2d(0.05, 0.052), up=(1, 0, 0), runde=voll())
        a += eule(0.115, 'metall', GOLD, 1.0, 2600).t(sx * 0.255, 1.078, -0.325)
        arm = bogen([(sx * 0.255, 0.70, -0.285), (sx * 0.268, 0.672, -0.12), (sx * 0.272, 0.662, 0.10), (sx * 0.265, 0.655, 0.27), (sx * 0.262, 0.635, 0.335)], 6); a += rohr(arm, 1, 0, st, None, 0.1, quer=recht2d(0.060, 0.034, 0.012, 3) if voll() else recht2d(0.06, 0.034), up=(0, 1, 0), runde=voll())
        if voll(): a += schnecke(0.028, 1.5, 0.009, st and GOLD).r(0, 90, 0).t(sx * 0.262, 0.628, 0.318); a += rohr([(sx * 0.255, 0.12, -0.31), (sx * 0.255, 0.12, 0.27)], 0.015, 12, st)
        a += f_polster(0.05, 0.26, 0.016).r(-90, 0, 0).t(sx * 0.270, 0.680, -0.02)
    a += rohr([(-0.25, 0.12, 0.27), (0.25, 0.12, 0.27)], 0.015, 12, st)
    for z in (0.275, -0.275): a += quader(0.47, 0.075, 0.030, st, 0.006, 0).t(0, 0.385, z)
    for sx in (-1, 1): a += quader(0.030, 0.075, 0.51, st, 0.006, 2).t(sx * 0.255, 0.385, 0)
    a += band(0.44, 0.045, 'schnitz').t(0, 0.385, 0.2915); a += f_polster(0.54, 0.58, 0.060, 0.02, [], WEIN).r(-90, 0, 0).t(0, 0.42, 0.0)
    R = lambda m: m.r(-5.2, 0, 0).t(0, 0.52, -0.285)
    kn = [(x * 0.105, y * 0.11) for y in (-1, 1) for x in (-0.5, 0.5, -1.5, 1.5)] + [(x * 0.105, 0) for x in (-1, 0, 1)]; a += R(polster(0.44, 0.44, 0.045, kn, 'samt', WEIN, 40, 40, basis=0.012, breite=0.036).t(0, 0.245, 0.004)); a += R(quader(0.45, 0.46, 0.02, st, 0.004, 1).t(0, 0.245, -0.008))
    a += R(kurvbrett((-0.245, 0.245), lambda x: 0.47 + 0 * x, lambda x: 0.535 + 0.11 * np.cos(np.clip(x / 0.245, -1, 1) * np.pi / 2) ** 1.4, 0.04, 0.010, st)); a += R(juwel(0.030, 0.045).t(0, 0.565, 0.021))
    if voll():
        for s in (-1, 1): a += R(schnecke(0.036, 1.6, 0.0045, spiegel=s > 0).t(s * 0.090, 0.548, 0.022)); a += R(schnecke(0.024, 1.4, 0.0035, spiegel=s < 0).t(s * 0.165, 0.520, 0.022))


def f_polster(w, h, d, basis=0.006, kn=(), c=WEIN): return polster(w, h, d, kn, 'samt', c, 22, 22, basis=basis, rund=0.30)


# ================================================================ Theke, runder Tisch, Bank
@modell('Workbench', 'Ladentheke', 'Möbel', anzahl=2, ao=0.35)
def theke(a):
    st = 'nuss'; a += quader(1.94, 0.80, 0.98, st, 0.004, 0, tl=0.4).t(0, 0.44, 0); a += quader(2.0, 0.07, 1.05, st, 0.012, 0, tl=0.16).t(0, 0.035, 0); a += quader(1.98, 0.035, 1.02, st, 0.012, 0, tl=0.2).t(0, 0.085, 0)
    a += quader(1.99, 0.03, 1.04, st, 0.010, 0, tl=0.2).t(0, 0.832, 0)
    n = 4
    for i in range(n): a += quader(2.012, 0.052, 1.08 / n - 0.0015, 'eiche', 0.012 if voll() else 0, 0, tl=0.12).t(0, 0.873, -0.54 + (i + 0.5) * 1.08 / n)
    a += leiste(1.96, 0.012, 0.008).t(0, 0.842, 0.523)
    for sz, nz in ((1, 3), (-1, 3)):
        L = M()
        for i in range(nz):
            x = (i - 1) * 0.635; w = 0.255
            L += ring(recht2d(2 * w + 0.07, 0.62), recht2d(2 * w, 0.55), 0.020, stoff=st).t(x, 0.46, 0.490); B = 0.225
            L += platte(recht2d(2 * w, 0.55), 0.004, 0, 'email', '#ffffff', 0.25, unten=False, u0=0.36).t(x, 0.46, 0.4915)
            L += ring(recht2d(2 * w - 0.03, 0.52), recht2d(2 * w - 0.046, 0.504), 0.007, stoff='metall', c=GOLD, g=1.0).t(x, 0.46, 0.494)
            L += juwel(0.055, 0.085, d=0.018).t(x, 0.46, 0.496)
            if voll():
                for sx in (-1, 1):
                    for sy in (-1, 1): L += schnecke(0.045, 1.6, 0.005, spiegel=(sx * sy) > 0).s_(1, sy, 1).t(x + sx * 0.10, 0.46 + sy * 0.125, 0.4985); L += stern(0.020, 0.004, 6).t(x + sx * 0.195, 0.46 + sy * 0.215, 0.4955)
                L += rohr([(x - 0.17, 0.46, 0.499), (x - 0.10, 0.46, 0.499)], 0.0035, 6, 'metall', GOLD, 1.0) + rohr([(x + 0.10, 0.46, 0.499), (x + 0.17, 0.46, 0.499)], 0.0035, 6, 'metall', GOLD, 1.0)
            else:
                for sx in (-1, 1):
                    for sy in (-1, 1): L += schnecke_flach(0.045, 1.6, 0.005, spiegel=(sx * sy) > 0).s_(1, sy, 1).t(x + sx * 0.10, 0.46 + sy * 0.125, 0.4972)
        for i in range(4): L += dreh(spline([(0.030, 0.105), (0.040, 0.125), (0.028, 0.16), (0.032, 0.30), (0.032, 0.64), (0.028, 0.755), (0.040, 0.79), (0.032, 0.815)], 4), 18, st, None, 0.1, mod=(lambda t, y: 1 + 0.08 * np.cos(6 * t + 22 * y) * ((y > 0.2) & (y < 0.72))) if voll() else None).t((i - 1.5) * 0.635, 0, 0.500)
        L += band(1.90, 0.030).t(0, 0.800, 0.4915 + 0.004); a += L if sz > 0 else L.r(0, 180, 0)
    for sx in (-1, 1):
        L = ring(recht2d(0.80, 0.62), recht2d(0.72, 0.55), 0.018, stoff=st).t(0, 0.46, 0.970) + platte(recht2d(0.72, 0.55), 0.004, 0, 'email', '#ffffff', 0.25, unten=False, u0=0.36).t(0, 0.46, 0.971) + stern(0.16, 0.010).t(0, 0.46, 0.975) + ring(recht2d(0.69, 0.52), recht2d(0.674, 0.504), 0.006, stoff='metall', c=GOLD, g=1.0).t(0, 0.46, 0.974); a += L.r(0, 90 * sx, 0)


@modell('Tisch_Rund', 'Runder Sternentisch', 'Möbel', anzahl=6, note='Bücher und Kerzen stehen auf der Platte', ao=0.6)
def rundtisch(a):
    st = 'nuss'
    a += dreh(spline([(0, 1.060), (0.60, 1.060), (0.86, 1.066), (0.935, 1.082), (0.962, 1.100), (0.971, 1.118), (0.955, 1.134), (0.930, 1.1385), (0.0, 1.1385)], 3, (1, 7)), 60, st, None, 0.1, laengs=False, hart=30)
    a += dreh([(0.958, 1.085), (0.978, 1.097), (0.958, 1.109)], 60, 'metall', GOLD, 1.0, hart=180, laengs=False)
    n = 16; r = 0.86; y = 1.1392   # Intarsie: Keile aus Eiche und Nachtblau, Sternrose und Goldringe
    for i in range(n):
        w0, w1 = i * TAU / n, (i + 1) * TAU / n; t = np.linspace(w0, w1, 5 if voll() else 2); q = np.vstack([[[0, 0]], np.c_[np.cos(t) * r, np.sin(t) * r]]); a += platte(q, 0.001, 0, 'eiche', None, unten=False).r(-90, 0, 0).t(0, y - 0.0005, 0) if i % 2 else platte(q, 0.001, 0, 'email', '#ffffff', 0.2, unten=False, u0=0.36).r(-90, 0, 0).t(0, y - 0.0005, 0)
    a += platte(stern2d(8, 0.20, 0.72, 0.46), 0.003, 0, 'metall', GOLD, 1.0, unten=False).r(-90, 0, 0).t(0, y, 0); a += platte(stern2d(8, 0.15, 0.62, 0.38), 0.0045, 0, 'papier', '#fff4d8', unten=False).r(-90, 0, 0).t(0, y, 0); a += platte(stern2d(8, 0.09, 0.30, 0.20), 0.0058, 0, 'email', '#ffffff', 0.3, unten=False).r(-90, 0, 0).t(0, y, 0)
    for r0, r1 in ((0.850, 0.875), (0.775, 0.785)): a += dreh([(r0, y), (r0, y + 0.003), (r1, y + 0.003), (r1, y)][::-1], 60, 'metall', GOLD, 1.0, laengs=False)
    if voll():
        for i in range(16): w = (i + 0.5) * TAU / 16; a += platte(stern2d(4, 0.010, 0.030), 0.003, 0, 'metall', GOLD, 1.0, unten=False).r(-90, -np.degrees(w), 0).t(np.cos(w) * 0.818, y, np.sin(w) * 0.818)
    a += dreh(spline([(0.0, 0.17), (0.17, 0.17), (0.19, 0.20), (0.12, 0.27), (0.10, 0.33), (0.17, 0.43), (0.205, 0.53), (0.18, 0.64), (0.10, 0.74), (0.09, 0.80), (0.14, 0.88), (0.24, 0.96), (0.34, 1.01), (0.36, 1.062)], 5, (1,)), 36, st, None, 0.12, mod=(lambda t, y: 1 + 0.045 * np.cos(10 * t) * np.exp(-((y - 0.53) / 0.10) ** 2)) if voll() else None)
    for yy, q in ((0.285, 0.125), (0.725, 0.118), (0.90, 0.165)): a += dreh(spline([(q * 0.88, yy - 0.018), (q * 1.08, yy), (q * 0.88, yy + 0.018)], 3), 32, 'metall', GOLD, 1.0, hart=180, laengs=False)
    for k in range(4):   # geschwungene Füße mit Tatze
        p = bogen([(0.10, 0.30, 0), (0.24, 0.34, 0), (0.40, 0.24, 0), (0.52, 0.10, 0), (0.62, 0.075, 0)], 6); m = rohr(p, lambda t: 1.15 - 0.45 * t, 0, st, None, 0.12, quer=recht2d(0.085, 0.115, 0.022, 3) if voll() else recht2d(0.085, 0.115), up=(0, 1, 0), runde=voll()) + tatze(0.075, 0.060).r(0, 90, 0).t(0.60, 0, 0) + stern(0.034, 0.004).r(-60, 0, 0).r(0, 90, 0).t(0.375, 0.325, 0); a += m.r(0, k * 90 + 45, 0)


@modell('Bench', 'Polsterbank', 'Möbel', anzahl=4, ao=0.35)
def bank(a):
    st = 'nuss'
    for sx in (-1, 0, 1):
        for sz in (-1, 1): a += drehbein(0.36, 0.046, n=20, kopf=0.09).t(sx * 1.28, 0, sz * 0.195)
    for sz in (-1, 1): a += quader(2.56, 0.085, 0.035, st, 0.008, 0, tl=0.2).t(0, 0.355, sz * 0.225); L = band(1.16, 0.042) ; a += L.r(0, 0 if sz > 0 else 180, 0).t(0.63, 0.355, sz * 0.2435); a += L.r(0, 0 if sz > 0 else 180, 0).t(-0.63, 0.355, sz * 0.2435)
    for sx in (-1, 1): a += quader(0.035, 0.085, 0.40, st, 0.008, 2, tl=0.2).t(sx * 1.30, 0.355, 0); a += stern(0.040, 0.005).r(0, 90 * sx, 0).t(sx * 1.318, 0.355, 0)
    a += quader(2.74, 0.028, 0.52, st, 0.010, 0, tl=0.2).t(0, 0.410, 0)
    for i in range(3):
        x = (i - 1) * 0.905; kn = [(p * 0.22, q * 0.115) for q in (-1, 1) for p in (-1.5, -0.5, 0.5, 1.5)] + [(p * 0.22, 0) for p in (-1, 0, 1)]
        a += polster(0.895, 0.505, 0.062, kn if voll() else [], 'samt', PFLAUME, 50, 30, basis=0.055, breite=0.045, rund=0.28, knopf=GOLD).r(-90, 0, 0).t(x, 0.422, 0)
        if voll(): u = recht2d(0.892, 0.502, 0.012, 3); u = np.vstack([u, u[:1]]); a += rohr(np.c_[u[:, 0] + x, 0 * u[:, 0] + 0.476, u[:, 1]], 0.0055, 6, 'seil', KORDEL)
    if voll():
        for sx in (-1, 1):
            for sz in (-1, 1): a += quaste(0.10, 0.016).t(sx * 1.352, 0.470, sz * 0.252)
    a += rohr([(-1.28, 0.105, 0), (1.28, 0.105, 0)], 0.018, 12, st)
    for sx in (-1, 0, 1): a += rohr([(sx * 1.28, 0.105, -0.195), (sx * 1.28, 0.105, 0.195)], 0.018, 12, st)


# ================================================================ Lesepult mit Eule und offenem Buch
def offenes_buch(b=0.62, t=0.44, d=0.045, c=WEIN, zeilen=True):
    """Aufgeschlagenes Buch in xz, Mitte im Ursprung, Oberseite +y, Leserichtung aus +z."""
    m = quader(b, 0.010, t, 'leder', 0.004, 0, c, tl=0.15).t(0, 0.005, 0); w = b / 2 - 0.012; tt = t - 0.022
    prof = lambda u: 0.010 + d * (0.25 + 0.95 * np.sin(np.clip(u, 0, 1) ** 0.55 * np.pi * 0.80) ** 0.8) * (1 - 0.30 * u ** 3)
    for s in (-1, 1):
        o = lambda u, v, s=s: np.stack([s * (0.002 + u * w), prof(u), (v - 0.5) * tt], -1)
        q = flaeche(o, 18, 8, 'papier', '#fffaf0', beid=False, minu=5, minv=1, streu=0.01); q = q if (q.N[:, 1].mean() > 0) else M(q.P, -q.N, q.U, q.C, q.G, q.F[:, ::-1]); m = m + q
        for sz in (-1, 1):
            f = lambda u, v, s=s, sz=sz: np.stack([s * (0.002 + u * w), 0.010 + (prof(u) - 0.010) * v, 0 * u + sz * tt / 2], -1); q = flaeche(f, 18, 1, 'seiten', None, beid=False, minu=5, minv=1, uvfn=lambda u, v: uv('seiten', u * w, v, 0.1, band=True)); ok = np.sign(q.N[:, 2].mean()) == sz; m = m + (q if ok else M(q.P, -q.N, q.U, q.C, q.G, q.F[:, ::-1]))
        f = lambda u, v, s=s: np.stack([0 * u + s * (0.002 + w), 0.010 + (prof(1.0) - 0.010) * v, (u - 0.5) * tt], -1); q = flaeche(f, 1, 1, 'seiten', None, beid=False, minu=1, minv=1, uvfn=lambda u, v: uv('seiten', u * tt, v, 0.4, band=True)); ok = np.sign(q.N[:, 0].mean()) == s; m = m + (q if ok else M(q.P, -q.N, q.U, q.C, q.G, q.F[:, ::-1]))
        if zeilen:
            def auf(x0, x1, z0, z1, stoff='leder', c='#6a4636', n=6, h=0.0006):   # Streifen, der der Wölbung folgt
                g = lambda u, v: np.stack([s * (0.002 + (x0 + (x1 - x0) * u) * w), prof(x0 + (x1 - x0) * u) + h, z0 + (z1 - z0) * v], -1); q = flaeche(g, n, 1, stoff, c, beid=False, minu=2, minv=1, streu=0.02); return q if q.N[:, 1].mean() > 0 else M(q.P, -q.N, q.U, q.C, q.G, q.F[:, ::-1])
            nz = 11 if voll() else 5
            for i in range(nz):
                z = -tt * 0.36 + i * tt * 0.72 / (nz - 1); zz = tt * 0.012 if voll() else tt * 0.025
                if s < 0 and i < nz * 0.45: continue
                l = 0.86 - 0.12 * ((i * 7) % 4) / 3; m = m + auf(0.18, l, z - zz, z + zz)
            m = m + auf(0.12, 0.90, -tt * 0.455, -tt * 0.44, 'metall', GOLD) + auf(0.12, 0.90, tt * 0.44, tt * 0.455, 'metall', GOLD)
            if s < 0: m = m + platte(stern2d(8, 0.022, 0.060, 0.040), 0.001, 0, 'metall', GOLD, 1.0, unten=False).s_(b / 0.62, t / 0.44, 1).r(-90, 0, 0).t(-w * 0.52, prof(0.52) + 0.002, -tt * 0.20)
    if voll():   # Lesebändchen und Goldecken
        m = m + flaeche(lambda u, v: np.stack([(u - 0.5) * 0.014 + 0.004 + 0.01 * np.sin(v * 5), prof(0.02 + 0 * u) + 0.002 - 0.045 * np.clip((v - 0.86) / 0.14, 0, 1), -tt * 0.2 + v * (tt * 0.75)], -1), 2, 14, 'samt', NACHT)
        for sx in (-1, 1):
            for sz in (-1, 1): m = m + platte(np.array([[0, 0], [0.05, 0], [0, 0.05]]), 0.013, 0.002, 'metall', GOLD, 1.0).r(-90, 0, 0).t(0, -0.0008, 0).s_(-sx, 1, sz).t(sx * (b / 2 + 0.001), 0, sz * (t / 2 + 0.001))
    return m, prof, w, tt


def buchseite(prof, w, tt, k=0.97):
    """Einzelne Seite, die sich um die Buchmitte (z-Achse) blättert."""
    return flaeche(lambda u, v: np.stack([0.002 + u * w * k, prof(u) + 0.0016 + 0.010 * np.sin(u * np.pi), (v - 0.5) * tt * 0.985], -1), 14, 4, 'papier', '#fffaf0', minu=4, minv=1)


@modell('BookStand', 'Eulenpult mit Zauberbuch', 'Möbel', note='Eine Seite blättert um, Runensterne schweben über dem Buch', ao=0.3)
def pult(a):
    st = 'nuss'; a += dreh(spline([(0, 0), (0.29, 0), (0.300, 0.02), (0.285, 0.05), (0.24, 0.065), (0.22, 0.10), (0.13, 0.135), (0.07, 0.17), (0.055, 0.22), (0.075, 0.30), (0.080, 0.36), (0.050, 0.44), (0.042, 0.60), (0.060, 0.66), (0.075, 0.70), (0, 0.70)], 4, (1, 14)), 34, st, None, 0.12, mod=(lambda t, y: 1 + 0.08 * np.cos(5 * t + 16 * y) * ((y > 0.20) & (y < 0.62))) if voll() else None)
    for y, r in ((0.052, 0.283), (0.175, 0.074), (0.655, 0.068)): a += dreh(spline([(r * 0.94, y - 0.010), (r * 1.06, y), (r * 0.94, y + 0.010)], 3), 32, 'metall', GOLD, 1.0, hart=180, laengs=False)
    for k in range(3): a += tatze(0.05, 0.036).r(0, k * 120, 0).t(np.sin(np.radians(k * 120)) * 0.255, 0, np.cos(np.radians(k * 120)) * 0.255)
    a += eule(0.33, 'metall', GOLD, 1.0, 9000).t(0, 0.695, 0.02)
    # Flügel tragen das Pultbrett
    R = lambda m: m.r(24, 0, 0).t(0, 1.105, -0.03)
    for s in (-1, 1):
        nf = 6
        for i in range(nf if voll() else 3):
            q = i / (nf - 1 if voll() else 2); l = 0.27 - 0.09 * q; f = flaeche(lambda u, v, l=l: np.stack([(u - 0.5) * 0.055 * np.sin(np.clip(v * 0.93 + 0.07, 0, 1) * np.pi) ** 0.55, v * l, 0.012 * (1 - (2 * u - 1) ** 2) + 0.05 * v ** 2], -1), 6, 10, 'metall', GOLD, 1.0, dick=0.005, minu=2, minv=3); a += f.r(-22, 0, -s * (22 + 46 * q)).t(s * 0.045, 0.835 - 0.035 * q, -0.04 - 0.004 * i)
    a += R(kurvbrett((-0.30, 0.30), lambda x: -0.222 - 0.014 * np.cos(x * 10.5), lambda x: 0.215 + 0.028 * np.cos(np.clip(x / 0.30, -1, 1) * np.pi / 2), 0.026, 0.007, st).r(-90, 0, 0)); a += R(quader(0.56, 0.030, 0.020, st, 0.006, 0).t(0, 0.026, 0.222)); a += R(leiste(0.50, 0.008, 0.006).t(0, 0.026, 0.2335))
    m, prof, w, tt = offenes_buch(0.52, 0.36, 0.036, WEIN); a += R(m.t(0, 0.0135, 0.02))
    A = rot(24, 0, 0); o = A @ np.array([0, 0.0135, 0.02]) + [0, 1.105, -0.03]; ax = A @ np.array([0, 0, 1.0]); a.teil(R(buchseite(prof, w, tt).t(0, 0.0135, 0.02)), o + A @ np.array([0, prof(0.0), 0]), blaettert(83, 2, ax))
    for k, (x, y, z, r) in enumerate(((-0.13, 1.255, 0.02, 0.022), (0.02, 1.32, -0.05, 0.030), (0.16, 1.27, 0.0, 0.020))): q = platte(stern2d(8, r * 0.4, r, r * 0.62), 0.006, 0.001, 'metall', '#8ff6ff').t(0, 0, -0.003).stoff('aqua'); a.teil(q.t(x, y, z), (x, y, z), dreht(3 + k, (0, 1, 0), bob=0.022, bob_c=3 + k, ph=k * 0.3))


# ================================================================ Wandregale, Garderobe
@modell('ShelfArch', 'Bogenregal für die Wand', 'Möbel', anzahl=2, boden=False, wand=True, ao=0.25)
def wandregal(a):
    st = 'nuss'; oben = lambda x: 0.72 + 0.235 * np.sqrt(np.clip(1 - (x / 0.60) ** 2, 0, 1))
    a += kurvbrett((-0.575, 0.575), lambda x: -0.56 + 0 * x, oben, 0.022, 0.003, 'eiche', '#d8b8a0', True, nx=30).t(0, 0, 0.011)
    x = np.linspace(-0.600, 0.600, det(34, 9)); a += rohr(np.c_[x, 0.70 + 0.262 * np.sqrt(np.clip(1 - (x / 0.602) ** 2, 0, 1)), 0 * x + 0.075], 1, 0, st, quer=recht2d(0.15, 0.034, 0.008, 2) if voll() else recht2d(0.15, 0.034), up=(0, 1, 0), runde=voll())
    for sx in (-1, 1): a += kurvbrett((-0.60, 0.72), lambda y: 0 * y, lambda y: 0.255 + 0.025 * np.cos(y * 12.2 + 0.7) * (np.abs(y) < 0.7), 0.034, 0.007, st, nx=36).r(0, 0, 90).r(0, -90, 0).t(sx * 0.592, 0, 0).s_(1, 1, 1) if False else quader(0.034, 1.32, 0.262, st, 0.007, 1, tl=0.2).t(sx * 0.592, 0.06, 0.134)
    for i, y in enumerate((-0.402, 0.112, 0.600)):
        a += quader(1.16, 0.030, 0.285, 'eiche', 0.007, 0, tl=0.2).t(0, y - 0.015, 0.150); a += leiste(1.10, 0.012, 0.006).t(0, y - 0.015, 0.2935)
        if i: a += band(1.12, 0.026).t(0, y - 0.045, 0.272); a += quader(1.13, 0.034, 0.012, st, 0.002, 0).t(0, y - 0.045, 0.2645)
    a += juwel(0.036, 0.056).t(0, 0.835, 0.024); a += platte(mond2d(0.05), 0.008, 0.002, 'metall', GOLD, 1.0).t(-0.17, 0.80, 0.022); a += stern(0.045, 0.006).t(0.17, 0.80, 0.022)
    a += kurvbrett((-0.575, 0.575), lambda x: -0.56 - 0.045 * np.cos(np.clip(x / 0.575, -1, 1) * np.pi / 2) + 0.010 * np.cos(x * 26), lambda x: -0.44 + 0 * x, 0.022, 0.005, st).t(0, 0, 0.245); a += stern(0.040, 0.006).t(0, -0.51, 0.256)
    for sx in (-1, 1):
        a += dreh(spline([(0, -0.055), (0.010, -0.045), (0.006, -0.03), (0.020, -0.012), (0.018, 0.0)], 3), 14, 'metall', GOLD, 1.0).t(sx * 0.592, -0.60, 0.235)
        if voll(): a += schnecke(0.045, 1.5, 0.005, spiegel=sx > 0).t(sx * 0.33, -0.505, 0.258)
    # etwas Ware: ein Farn und drei Bücher oben
    if voll():
        for k, c in enumerate((WEIN, NACHT, TANNE)): a += buch(0.040, 0.20 + 0.02 * k, 0.16, c, k).t(-0.42 + k * 0.045, 0.600, 0.14)
    a += dreh(spline([(0, 0), (0.045, 0), (0.060, 0.05), (0.058, 0.08), (0.066, 0.085), (0.066, 0.095), (0.05, 0.095)], 3, (1,)), 20, 'leder', TANNE).t(0.40, 0.600, 0.145)
    for k in range(9 if voll() else 5):
        w = k * 2.4; l = 0.13 + 0.05 * ((k * 0.37) % 1); p = [(np.cos(w) * l * q * 0.8, 0.09 + 0.16 * q - 0.18 * q * q, np.sin(w) * l * q * 0.55) for q in np.linspace(0, 1, 7)]; a += blattband(p, 0.022, TANNE).t(0.40, 0.600, 0.145)


def blattband(p, b, c, sp=0.55, stoff='blatt', dick=0.0025, hell=None):
    """Blatt entlang einer Linie; Breite b, Mittelrippe leicht gefaltet."""
    P = np.asarray(p, float); P = spline(P, 3) if voll() else P; t = np.linspace(0, 1, len(P)); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    X = np.cross(T, [0, 1.0, 0]); l = np.linalg.norm(X, axis=1, keepdims=True); X = np.where(l > 0.05, X / np.maximum(l, 1e-9), [1, 0, 0]); Y = np.cross(X, T); br = b * np.sin(np.clip(t * 0.97 + 0.03, 0, 1) ** sp * np.pi) ** 0.8 + b * 0.02
    def fn(u, v): i = v * (len(P) - 1); k = np.clip(i.astype(int), 0, len(P) - 2); f = (i - k)[..., None]; L = lambda A: A[k] * (1 - f) + A[k + 1] * f; s = (u * 2 - 1); return L(P) + L(X) * (s * np.interp(v, t, br))[..., None] + L(Y) * (np.abs(s) * np.interp(v, t, br) * 0.35)[..., None]
    k0 = int(zuf(0, 4)) * 0.25; m = flaeche(fn, 4 / (1 if voll() else S.q) if False else 4, (len(P) - 1) / S.q, stoff, None, dick=dick if voll() else 0, minu=2, minv=2, uvfn=lambda u, v: uv(stoff, k0 * 4 + 0.04 + v * 0.92, u, 0, band=True), streu=0.12)
    cc = np.array([lin(c) * 0.75, lin(hell or c) * 1.35]); vv = np.clip(((m.U[:, 0] - k0 * 1.0) - 0.01) / 0.23, 0, 1)[:, None]; m.C = m.C * (cc[0] * (1 - vv) + cc[1] * vv); return m


@modell('PegRack', 'Garderobe mit Zauberhut', 'Möbel', boden=False, wand=True, ao=0.2, note='Schlüsselbund und Schal schaukeln leicht')
def garderobe(a):
    a += kurvbrett((-0.585, 0.585), lambda x: -0.075 - 0.028 * np.cos(x * 10.8), lambda x: 0.085 + 0.055 * np.cos(np.clip(x / 0.585, -1, 1) * np.pi / 2) ** 2, 0.026, 0.007, 'nuss').t(0, 0, 0.013); a += band(1.08, 0.030).t(0, 0.052, 0.0268); a += juwel(0.018, 0.026).t(0, 0.103, 0.026)
    for i in range(5): x = (i - 2) * 0.235; a += dreh(spline([(0.022, 0), (0.026, 0.006), (0.011, 0.014), (0.009, 0.042), (0.017, 0.054), (0.016, 0.066), (0, 0.070)], 4), 16, 'metall', GOLD, 1.0).r(78, 0, 0).t(x, -0.015, 0.026); a += stern(0.030, 0.003).t(x, -0.015, 0.0265)
    for sx in (-1, 1): a += stern(0.036, 0.004).t(sx * 0.545, 0.03, 0.027)
    hut = dreh(spline([(0.0, 0.0), (0.150, -0.012), (0.155, -0.006), (0.150, 0.0), (0.078, 0.012), (0.070, 0.05), (0.050, 0.13), (0.026, 0.21), (0.0, 0.27)], 5, (1, 4)), 28, 'samt', NACHT, mod=(lambda t, y: 1 + 0.05 * np.sin(3 * t + y * 9)) if voll() else None).biege(lambda P: P + np.stack([0.9 * np.clip(P[:, 1], 0, 1) ** 2, 0 * P[:, 0] - 0.4 * np.clip(P[:, 1] - 0.15, 0, 1) ** 1.0 * 0.5, 0 * P[:, 0]], 1))
    hut = hut + dreh([(0.075, 0.010), (0.0805, 0.022), (0.0755, 0.042)], 28, 'metall', GOLD, 0.9, hart=60, laengs=False); hut = hut + stern(0.026, 0.004).r(-10, 0, 0).t(0, 0.075, 0.066) + stern(0.014, 0.003, 6).r(-10, 0, 0).t(0.03, 0.135, 0.050)
    a += hut.r(58, 0, -6).t(-0.47, -0.045, 0.085)
    b = rohr([(np.cos(t) * 0.030, np.sin(t) * 0.030 - 0.030, 0) for t in np.linspace(0, TAU, 21)], 0.003, 6, 'metall', GOLD, 1.0, geschlossen=True)
    for k, (w, c) in enumerate(((-14, GOLD), (4, KUPFER), (20, SILBER))):
        q = rohr([(0, 0, 0), (0, -0.085, 0)], 0.0042, 8, 'metall', c, 1.0) + rohr([(np.cos(t) * 0.014, 0.012 + np.sin(t) * 0.014, 0) for t in np.linspace(0, TAU, 13)], 0.0035, 6, 'metall', c, 1.0, geschlossen=True) + quader(0.022, 0.007, 0.004, 'metall', 0.001, c=c, g=1.0).t(0.012, -0.080, 0) + quader(0.016, 0.007, 0.004, 'metall', 0.001, c=c, g=1.0).t(0.009, -0.062, 0); b = b + q.r(0, k * 24 - 20, w).t(0, -0.070, 0.004 * k - 0.004)
    a.teil(b.t(0.235, -0.008, 0.082), (0.235, -0.008, 0.082), pendelt(7, 5, (0, 0, 1)))
    s = flaeche(lambda u, v: np.stack([(u - 0.5) * (0.075 + 0.045 * v) + 0.01 * np.sin(v * 6), 0.012 - 0.40 * v, 0.012 * np.sin(u * 3 * np.pi) * (0.4 + v) + 0.010], -1), 14, 18, 'samt', WEIN, dick=0.006, minu=4, minv=4)
    for k in range(3): v0 = 0.70 + k * 0.10; s = s + flaeche(lambda u, v: np.stack([(u - 0.5) * (0.075 + 0.045 * v0) * 1.01 + 0.01 * np.sin(v0 * 6), 0.012 - 0.40 * (v0 + v * 0.045), 0.012 * np.sin(u * 3 * np.pi) * (0.4 + v0) + 0.0142], -1), 14, 1, 'samt', '#ffd070', minu=4, minv=1, beid=False)
    s = s + sum(rohr([((k / 6 - 0.5) * 0.115 - 0.003, -0.385, 0.012), ((k / 6 - 0.5) * 0.125 - 0.003, -0.430, 0.012)], 0.0035, 5, 'seil', KORDEL) for k in range(7)) if voll() else s
    a.teil(s.t(0.0, -0.005, 0.070), (0.0, 0.007, 0.080), pendelt(2.2, 3, (0, 0, 1), ph=0.3))


def fl_form(k, h):
    """Fünf Flaschenformen (r, y), Höhe h ohne Korken."""
    return [[(0.30, 0), (0.34, 0.04), (0.34, 0.55), (0.28, 0.66), (0.13, 0.76), (0.12, 0.94), (0.15, 1.0)], [(0.24, 0), (0.42, 0.14), (0.45, 0.34), (0.34, 0.56), (0.13, 0.68), (0.12, 0.92), (0.16, 1.0)], [(0.40, 0), (0.42, 0.03), (0.26, 0.42), (0.13, 0.66), (0.12, 0.92), (0.16, 1.0)], [(0.22, 0), (0.25, 0.04), (0.25, 0.72), (0.14, 0.82), (0.13, 0.95), (0.16, 1.0)], [(0.26, 0), (0.36, 0.08), (0.30, 0.26), (0.36, 0.44), (0.22, 0.62), (0.12, 0.72), (0.12, 0.93), (0.16, 1.0)]][k % 5]


FUELL = [('aqua', '#7fdcff', '#3a6a9a'), ('lila', '#e6a0ff', '#6a4a8a'), ('gruen', '#9cf09a', '#3a7a50'), ('gluehen', '#ffc070', '#8a5a34'), ('aqua', '#8ff6e0', '#3a7a78'), ('lila', '#ff9ad0', '#8a3a60')]


def fl(k, h, f, n=18): F = FUELL[f % len(FUELL)]; return flasche([(r * h * 0.72, y * h) for r, y in fl_form(k, h)], F[2], F[1], 0.34 + 0.12 * (k % 3), n, True, F[0])


@modell('ShelfSmallBottles', 'Fläschchenregal', 'Möbel', wand=True, ao=0.18, note='Tinkturen leuchten, ein Kristall pulst')
def flaschenregal(a):
    st = 'nuss'
    for sx in (-1, 1): a += quader(0.032, 0.60, 0.25, st, 0.007, 1, tl=0.2).t(sx * 0.545, 0.285, 0.145); a += dreh(spline([(0.017, 0), (0.021, 0.008), (0.009, 0.018), (0.016, 0.034), (0, 0.047)], 3), 14, 'metall', GOLD, 1.0).t(sx * 0.545, 0.584, 0.145); a += stern(0.045, 0.005).r(0, 90 * sx, 0).t(sx * 0.5615, 0.30, 0.145)
    a += bretter(1.06, 0.56, 7, 0.014, 'eiche', c='#c8a088', tl=0.4).t(0, 0.29, 0.030)
    for y in (0.030, 0.315): a += quader(1.07, 0.024, 0.235, 'eiche', 0.006, 0, tl=0.2).t(0, y - 0.012, 0.150); a += rohr([(-0.53, y + 0.045, 0.255), (0.53, y + 0.045, 0.255)], 0.0045, 8, 'metall', GOLD, 1.0); a += leiste(1.05, 0.010, 0.006).t(0, y - 0.012, 0.2695)
    a += kurvbrett((-0.53, 0.53), lambda x: 0.545 + 0 * x, lambda x: 0.565 + 0.060 * np.cos(np.clip(x / 0.53, -1, 1) * np.pi / 2) ** 2, 0.022, 0.006, st).t(0, 0, 0.045); a += juwel(0.018, 0.024).t(0, 0.588, 0.056); r = np.random.default_rng(8); n = 10 if voll() else 6
    for b, y in enumerate((0.030, 0.315)):
        for i in range(n):
            x = -0.47 + 0.94 * i / (n - 1)
            if b == 1 and i == n // 2: a.teil(sum((kristall(0.016, h, 6, 'lila', '#e8a0ff').t(0, h * 0.45, 0).r(0, 0, w).t(q, y, 0.15) for h, w, q in ((0.15, 0, 0), (0.10, 24, -0.012), (0.11, -22, 0.012))), M()).t(x, 0, 0), (x, y, 0.15), pulst(0.05, 4)); continue
            a += fl(int(r.integers(5)), r.uniform(0.135, 0.175), int(r.integers(6)), 16).t(x, y, 0.150 + r.uniform(-0.03, 0.02))


# ================================================================ Fass, Kiste
@modell('Barrel', 'Eichenfass mit Zapfhahn', 'Möbel', anzahl=3, ao=0.3)
def fass(a):
    n = 18 if voll() else 10; H = 0.878; prof = lambda y: 0.272 + 0.072 * np.sin(np.clip(y / H, 0, 1) * np.pi) ** 0.9; r = np.random.default_rng(3)
    for i in range(n):
        w0 = i * TAU / n; dw = TAU / n; gap = 0.010 if voll() else 0; h0, h1 = r.uniform(-0.004, 0.004, 2)
        def fn(u, v, w0=w0): t = w0 + gap / 2 + (dw - gap) * u; y = h0 + v * (H + h1 - h0); R = prof(y) - 0.006 * (np.abs(2 * u - 1) ** 8 if voll() else 0); return np.stack([np.sin(t) * R, y, np.cos(t) * R], -1)
        k = 1 + r.uniform(-0.16, 0.10); u0 = r.uniform(); m = flaeche(fn, 5 if voll() else 1 / S.q, 12, 'eiche', None, beid=False, minu=1, minv=4, uvfn=lambda u, v: uv('eiche', v * H, (u + i % 3) * 0.095, u0), streu=0); m = m if (m.N[:, [0, 2]] * m.P[:, [0, 2]]).sum() > 0 else M(m.P, -m.N, m.U, m.C, m.G, m.F[:, ::-1]); m.C = m.C * k; a += m
        t = np.array([w0 + gap / 2, w0 + dw - gap / 2])   # Kopf der Daube
        for y, s in ((H + h1, 1), (h0, -1)): R1 = prof(y) if s > 0 else 0.272; P = np.array([[np.sin(q) * R, y, np.cos(q) * R] for q in t for R in (R1, 0.246)]); F = np.array([[0, 2, 1], [1, 2, 3]]); F = F if s > 0 else F[:, ::-1]; a += M(P, np.tile([0, float(s), 0], (4, 1)), uv('eiche', P[:, 0], P[:, 2] + 1), None, None, F).f('#c8a080')
    a += dreh([(0.246, 0.83), (0.246, H)], n * 2, 'eiche', '#a07858', hohl=True, hart=180)
    for i in range(5): x0, x1 = -0.246 + i * 0.0984, -0.246 + (i + 1) * 0.0984 - 0.0015; t = np.linspace(x0, x1, 5); z = np.sqrt(np.clip(0.2465 ** 2 - t ** 2, 0, 1)); a += platte(np.vstack([np.c_[t, -z], np.c_[t[::-1], z[::-1]]]), 0.02, 0.003, 'eiche', None).r(-90, 0, 0).r(0, 90, 0).t(0, 0.826, 0)
    a += platte(stern2d(8, 0.045, 0.12, 0.08), 0.003, 0, 'leder', '#4a2a1c', unten=False).r(-90, 0, 0).t(0, 0.846, 0)
    for y, b in ((0.055, 0.050), (0.255, 0.042), (0.620, 0.042), (0.820, 0.050)):
        a += dreh([(prof(y - b / 2) - 0.002, y - b / 2), (prof(y - b / 2) + 0.006, y - b / 2), (prof(y) + 0.0075, y), (prof(y + b / 2) + 0.006, y + b / 2), (prof(y + b / 2) - 0.002, y + b / 2)], 36, 'metall', '#8a8794', 0.8, laengs=False, hart=30)
        if voll():
            for k in range(8): w = k * TAU / 8 + y; a += niete(0.009, '#b0aeb8').r(0, np.degrees(w), 0).t(np.sin(w) * (prof(y) + 0.007), y, np.cos(w) * (prof(y) + 0.007))
    z = prof(0.40); a += stern(0.075, 0.006).t(0, 0.475, z + 0.001)   # Zapfhahn
    a += dreh(spline([(0.020, 0), (0.024, 0.006), (0.012, 0.012), (0.012, 0.05), (0.017, 0.056), (0.017, 0.080), (0, 0.082)], 3), 16, 'metall', GOLD, 1.0).r(90, 0, 0).t(0, 0.345, z - 0.004); a += rohr([(0, 0.345, z + 0.062), (0, 0.325, z + 0.075), (0, 0.300, z + 0.075)], lambda t: 0.011 - 0.002 * t, 12, 'metall', GOLD, 1.0); a += rohr([(0, 0.35, z + 0.055), (0, 0.385, z + 0.055)], 0.0055, 8, 'metall', GOLD, 1.0); a += quader(0.055, 0.012, 0.012, 'metall', 0.005, c=GOLD, g=1.0, lf=True).t(0, 0.390, z + 0.055)


@modell('CrateWooden', 'Vorratskiste', 'Möbel', anzahl=7, ao=0.25)
def kiste(a):
    S.spar = True; b, h, t = 0.80, 0.80, 0.86; y0 = 0.015
    for sz in (-1, 1): m = bretter(b - 0.02, h - 0.02, 5, 0.022, 'eiche', True, tl=0.4); a += (m if sz > 0 else m.r(0, 180, 0)).t(0, y0 + h / 2, sz * (t / 2 - 0.025))
    for sx in (-1, 1): a += bretter(t - 0.06, h - 0.02, 5, 0.022, 'eiche', True, tl=0.4).r(0, 90 * sx, 0).t(sx * (b / 2 - 0.02), y0 + h / 2, 0)
    a += quader(b, 0.05, t, 'nuss', 0.006, 0, tl=0.4).t(0, -0.022, 0); a += bretter(t + 0.03, b + 0.025, 5, 0.036, 'eiche', True, tl=0.4).r(-90, 90, 0).t(0, 0.842, 0)
    for sz in (-1, 1):
        R = lambda m: (m if sz > 0 else m.r(0, 180, 0)).t(0, 0, sz * (t / 2 - 0.004))
        for y in (0.075, 0.755): a += R(quader(b - 0.02, 0.085, 0.024, 'nuss', 0.006, 0).t(0, y + y0 * 0, 0))
        for x in (-1, 1): a += R(quader(0.085, h - 0.19, 0.024, 'nuss', 0.006, 1).t(x * (b / 2 - 0.052), 0.415, 0))
        L = np.hypot(b - 0.19, h - 0.21); w = np.degrees(np.arctan2(h - 0.21, b - 0.19)); a += R(quader(L, 0.075, 0.020, 'nuss', 0.006, 0).r(0, 0, w * sz).t(0, 0.415, -0.003)); a += R(platte(stern2d(8, 0.05, 0.13, 0.085), 0.004, 0, 'metall', GOLD, 1.0, unten=False, woelb=0.012).t(0, 0.415, 0.009))
    for sx in (-1, 1):
        R = lambda m: m.r(0, 90 * sx, 0).t(sx * (b / 2 + 0.0), 0, 0)
        for y in (0.075, 0.755): a += R(quader(t - 0.05, 0.085, 0.024, 'nuss', 0.006, 0).t(0, y, 0))
        for x in (-1, 1): a += R(quader(0.085, h - 0.19, 0.024, 'nuss', 0.006, 1).t(x * (t / 2 - 0.068), 0.415, 0))
        p = bogen([(-0.11, 0.52, 0.012), (-0.10, 0.44, 0.022), (0, 0.41, 0.026), (0.10, 0.44, 0.022), (0.11, 0.52, 0.012)], 5); a += R(rohr(p, 0.0135, 9, 'seil', '#fff0d0')); a += R(sum(dreh([(0.022, 0), (0.024, 0.006), (0.012, 0.012), (0, 0.012)], 12, 'metall', '#8a8794', 0.8).r(90, 0, 0).t(x * 0.11, 0.52, 0.006) for x in (-1, 1)))
    for sx in (-1, 1):   # Eisenbänder über den Deckel, Eckbeschläge
        a += quader(0.055, 0.008, t + 0.045, 'metall', 0.002, 2, '#8a8794', g=0.8, tl=0.5).t(sx * 0.27, 0.866, 0)
        for sz in (-1, 1): a += quader(0.055, 0.075, 0.008, 'metall', 0.002, 1, '#8a8794', g=0.8).t(sx * 0.27, 0.834, sz * (t / 2 + 0.0185)); a += niete(0.010, '#c0beca').r(-90, 0, 0).t(sx * 0.27, 0.870, sz * 0.36) if voll() else M(); a += quader(0.075, 0.075, 0.075, 'metall', 0.006, 0, '#8a8794', g=0.8).t(sx * (b / 2 - 0.022), 0.010, sz * (t / 2 - 0.022))


# ================================================================ Kessel, Käfig, Sockel
@modell('Cauldron', 'Brodelnder Zauberkessel', 'Möbel', ao=0.35, note='Blasen steigen, Dampf, Kelle rührt, Glut pulst')
def kessel(a):
    P = spline([(0, 0.185), (0.18, 0.195), (0.36, 0.27), (0.465, 0.42), (0.478, 0.58), (0.42, 0.74), (0.365, 0.83), (0.40, 0.875), (0.445, 0.90)], 6); T = '#55607c'
    a += dreh(P, 52, 'metall', T, 0.7); a += dreh(spline([(0.445, 0.900), (0.462, 0.915), (0.452, 0.935), (0.425, 0.935), (0.405, 0.915), (0.37, 0.85), (0.36, 0.80)][::-1], 4), 52, 'metall', T, 0.8, hart=180); a += dreh(spline([(0.440, 0.900), (0.470, 0.918), (0.440, 0.938)], 4), 52, 'metall', GOLD, 1.0, hart=180, laengs=False)
    a += dreh([(0.470, 0.475), (0.4845, 0.485), (0.4875, 0.55), (0.480, 0.625), (0.464, 0.632)], 52, 'runen', None, 0.4, band=0.2, laengs=False)
    for y, r in ((0.475, 0.482), (0.632, 0.470)): a += dreh(spline([(r - 0.012, y - 0.011), (r + 0.009, y), (r - 0.012, y + 0.011)], 3), 52, 'metall', GOLD, 1.0, hart=180, laengs=False)
    for k in range(6): w = k * 60 + 30; a += juwel(0.030, 0.045, 'gruen', '#a8ff9a').r(24, 0, 0).t(0, 0.325, 0.405).r(0, w, 0)
    for k in range(3):   # Klauenfüße
        p = bogen([(0.36, 0.32, 0), (0.46, 0.24, 0), (0.47, 0.13, 0), (0.44, 0.05, 0)], 5); a += (rohr(p, lambda t: 0.050 - 0.022 * t, 14, 'metall', GOLD, 1.0) + tatze(0.06, 0.055).r(0, 90, 0).t(0.445, 0, 0)).r(0, 120 * k + 30, 0)
    for sx in (-1, 1):
        a += kugel(0.032, 14, 'metall', GOLD, 1.0).t(sx * 0.452, 0.735, 0); m = rohr([(sx * 0.0 + np.sin(t) * 0.012 * sx, -0.062 + np.cos(t) * 0.066, np.sin(t) * 0.066) for t in np.linspace(0, TAU, 29 if voll() else 10)], 0.0105, 10, 'metall', GOLD, 1.0, geschlossen=True); a.teil(m.t(sx * 0.482, 0.735, 0), (sx * 0.482, 0.735, 0), pendelt(5, 4, (1, 0, 0), ph=0.3 * sx))
    def bruehe(u, v): t = u * TAU; r = v * 0.362; return np.stack([np.cos(t) * r, 0.862 + 0.010 * np.sin(3 * t + 9 * v) * v + 0.006 * np.sin(5 * t - 14 * v), np.sin(t) * r], -1)
    m = flaeche(bruehe, 48, 12, 'metall', beid=False, minu=14, minv=3, col=lambda u, v: (lin('#2f9a52') * (1 - (0.5 + 0.5 * np.sin(3 * u * TAU + 11 * v))[..., None]) + lin('#c6ff9a') * (0.5 + 0.5 * np.sin(3 * u * TAU + 11 * v))[..., None]) * 1.0); m = m if m.N[:, 1].mean() > 0 else M(m.P, -m.N, m.U, m.C, m.G, m.F[:, ::-1]); a.teil(m.stoff('gruen'), (0, 0.862, 0), dreht(-1))
    r = np.random.default_rng(2)
    for k in range(7): w, q = r.uniform(0, TAU), r.uniform(0.05, 0.30); s = r.uniform(0.020, 0.048); x, z = np.cos(w) * q, np.sin(w) * q; a.teil(kugel(s, 16, 'metall', '#d8ffb0').stoff('gruen').verlauf('#4ab060', '#f0ffd0').t(x, 0.868, z), (x, 0.862, z), Motion('starr', smin=0.35, smax=1.45, s_c=5 + k % 4, ph=r.uniform()))
    for k in range(4): w = k * 1.6; x, z = np.cos(w) * 0.17, np.sin(w) * 0.17; q = sum((kugel(0.05 * f, 10, 'metall', '#d9ffe0').s_(1, 0.8, 1).t(dx, dy, dz) for f, dx, dy, dz in ((1, 0, 0, 0), (0.8, 0.045, 0.012, 0.01), (0.7, -0.04, 0.014, 0.02), (0.7, 0.0, 0.03, -0.03))), M()).stoff('gruen'); a.teil(q.s_(0.8).t(x, 0.93, z), (x, 0.93, z), dampft(0.34, 3, 1.25, ph=k / 4)) if k % 2 == 0 else None
    for k in range(6): w = k * 1.05 + 0.4; x, z = np.cos(w) * 0.24, np.sin(w) * 0.24; a.teil(kristall(0.009, 0.026, 6, 'gruen', '#d8ff9a').t(x, 0.93, z), (x, 0.93, z), funkelt(0.42, 4 + k % 3, ph=k / 6))
    q = rohr(bogen([(-0.02, 0.80, 0.06), (0.10, 0.98, 0.02), (0.22, 1.13, -0.03), (0.255, 1.18, -0.045)], 6), 0.013, 12, 'nuss', None, 0.1) + kugel(0.019, 12, 'metall', GOLD, 1.0).t(0.258, 1.185, -0.046); a.teil(q, (0.09, 0.90, 0.02), Motion('starr', osc=9, osc_c=4, axis=(0.3, 0.9, 0.3)))
    if voll():   # Glut und Scheite unter dem Kessel
        for k in range(5): w = k * 72; a += scheit(0.34, 0.036, k).r(0, w, 0).t(np.cos(np.radians(-w)) * 0.12, 0.036, np.sin(np.radians(-w)) * 0.12)
    for k in range(7 if voll() else 4): w = k * 0.95; x, z = np.cos(w) * 0.10 * (1 + k % 2), np.sin(w) * 0.10 * (1 + k % 2); a.teil(kristall(0.034, 0.05, 6, 'gluehen', '#ff8a3a').r(k * 40, k * 70, 0).t(x, 0.055, z), (x, 0.055, z), pulst(0.10, 5 + k % 3, ph=k / 7))


def scheit(l=0.5, r=0.05, seed=0, glut=False):
    """Holzscheit in x-Richtung mit Rinde und hellen Schnittflächen."""
    g = np.random.default_rng(seed); ph = g.uniform(0, TAU, 4); x = np.linspace(-l / 2, l / 2, det(9, 3)); p = np.c_[x, 0.10 * r * np.sin(x * 9 + ph[0]), 0.10 * r * np.sin(x * 7 + ph[1])]
    m = rohr(p, lambda t: r * (1 + 0.06 * np.sin(t * 9 + ph[2])), 16, 'erde', '#d8a888', zu=False, skal=0.5)
    if voll(): m = m.biege(lambda P: P * [1, 1, 1] + np.stack([0 * P[:, 0], P[:, 1] * 0.07 * np.sin(np.arctan2(P[:, 2], P[:, 1]) * 7 + P[:, 0] * 14), P[:, 2] * 0.07 * np.sin(np.arctan2(P[:, 2], P[:, 1]) * 7 + P[:, 0] * 14)], 1))
    for s in (-1, 1): e = p[0 if s < 0 else -1]; m = m + dreh([(0, 0.004), (r * 0.45, 0.0035), (r * 0.94, 0.001), (r * 1.0, -0.004)], 16, 'eiche', '#fff0d0', laengs=False, hart=60).r(0, 0, -90 * s).t(e[0], e[1], e[2])
    return m


@modell('CageSmall', 'Käfig mit Irrlicht', 'Möbel', ao=0.25, note='Irrlicht schwebt und schlägt mit den Flügeln, Schaukel pendelt')
def kaefig(a):
    a += dreh(spline([(0, 0), (0.36, 0), (0.385, 0.012), (0.392, 0.035), (0.375, 0.058), (0.365, 0.062), (0, 0.062)], 4, (1, 5)), 44, 'nuss', None, 0.1, laengs=False); a += dreh([(0.383, 0.020), (0.397, 0.033), (0.383, 0.046)], 44, 'metall', GOLD, 1.0, hart=180, laengs=False); a += dreh([(0, 0.0635), (0.33, 0.0635)][::-1], 30, 'samt', TANNE, laengs=False)
    n = 20 if voll() else 12; dome = lambda t: (0.352 * np.cos(t), 0.50 + 0.235 * np.sin(t))
    for k in range(n):
        w = k * TAU / n; p = [(0.352, 0.06, 0), (0.352, 0.28, 0), (0.352, 0.50, 0)] + [(*dome(t), 0) for t in np.linspace(0, np.pi / 2 * 0.95, det(9, 3))[1:]]; a += rohr(np.array(p), 0.0062, 7, 'metall', GOLD, 1.0, zu=False).r(0, -np.degrees(w), 0)
    for y, r in ((0.075, 0.352), (0.285, 0.352), (0.50, 0.352)): a += dreh(spline([(r - 0.012, y - 0.010), (r + 0.010, y), (r - 0.012, y + 0.010)], 3) if False else [(r - 0.009, y - 0.009), (r + 0.010, y - 0.006), (r + 0.010, y + 0.006), (r - 0.009, y + 0.009)], 44, 'metall', GOLD, 1.0, hart=100, laengs=False) + dreh([(r - 0.009, y - 0.009), (r - 0.009, y + 0.009)], 44, 'metall', GOLD, 1.0, hohl=True, laengs=False)
    a += band_rund(0.3535, 0.470, 0.042, 'gold'); a += dreh(spline([(0.03, 0.722), (0.05, 0.734), (0.024, 0.744), (0.012, 0.756)], 3), 20, 'metall', GOLD, 1.0); a += rohr([(np.cos(t) * 0.026, 0.775 + np.sin(t) * 0.022, 0) for t in np.linspace(0, TAU, 21)], 0.0055, 8, 'metall', GOLD, 1.0, geschlossen=True)
    # Schaukel, Moos, Pilze
    q = rohr([(-0.07, 0.70, 0), (-0.07, 0.34, 0)], 0.003, 5, 'seil', KORDEL) + rohr([(0.07, 0.70, 0), (0.07, 0.34, 0)], 0.003, 5, 'seil', KORDEL) + rohr([(-0.10, 0.34, 0), (0.10, 0.34, 0)], 0.010, 10, 'nuss'); a.teil(q.t(0, 0, -0.08), (0, 0.70, -0.08), pendelt(7, 4, (1, 0, 0)))
    r = np.random.default_rng(4)
    for k in range(9 if voll() else 4): w, d = r.uniform(0, TAU), r.uniform(0.05, 0.28); a += kugel(r.uniform(0.03, 0.06), 10, 'samt', '#5a9a44', sy=0.5).t(np.cos(w) * d, 0.066, np.sin(w) * d)
    for x, z, h in ((0.17, 0.12, 0.075), (0.21, 0.09, 0.05), (-0.18, 0.13, 0.06)): a += dreh(spline([(0.010, 0), (0.007, h * 0.6), (0.008, h * 0.8)], 3), 10, 'papier', '#fff0d8').t(x, 0.066, z); a += dreh(spline([(0.004, h * 0.72), (0.030, h * 0.74), (0.026, h * 0.98), (0, h * 1.12)], 3), 16, 'metall', '#8ff6ff').stoff('aqua').verlauf('#4ab0d0', '#d0ffff').t(x, 0.066, z)
    # Irrlicht mit vier Flügeln
    o = np.array([0.02, 0.33, 0.05]); m = kugel(0.040, 20, 'metall', '#c8ffff').stoff('aqua').verlauf('#60d8f0', '#ffffff') + kristall(0.016, 0.10, 6, 'aqua', '#b8ffff').t(0, -0.055, 0); a.teil(m.t(*o), o, Motion('starr', bob=0.045, bob_c=4, smin=0.92, smax=1.08, s_c=6, spin=1))
    for sx in (-1, 1):
        f = flaeche(lambda u, v: np.stack([sx * v * 0.125, 0.030 * v + 0.050 * np.sin(v * np.pi * 0.9 + 0.1) * (u * 2 - 1) + 0.02 * v, -0.015 - 0.01 * v + 0 * u], -1), 6, 8, 'metall', '#a8f4ff', minu=2, minv=3).stoff('aqua'); a.teil(f.t(*o), o, Motion('starr', osc=32, osc_c=24, axis=(0, 1, 0), bob=0.045, bob_c=4))


def band_rund(r, y, h, stoff='gold', c=None, g=0.3, n=44, k=None):
    """Zierband rund um einen Zylinder, außen und innen sichtbar."""
    p = [(r, y - h / 2), (r, y + h / 2)]; w = STREIFEN[stoff][3] / h; m = max(1, round(TAU * r / STREIFEN[stoff][2] * w)) if k is None else k
    q = dreh(p, n, stoff, c, g, band=1, laengs=False); i = dreh(p, n, stoff, c, g, band=1, laengs=False, hohl=True)
    for z in (q, i): u = z.U[:, 0]; z.U[:, 0] = u / max(1e-9, u.max()) * m
    return q + i


@modell('D_Pedestal2', 'Runder Kristallsockel', 'Möbel', anzahl=8, ao=0.5, note='Trägt Beutefiguren, Weltenglobus und Magierpuppe')
def sockel(a):
    st = 'stein'; K = '#c8c0d8'
    a += dreh(spline([(0, 0), (0.86, 0), (0.885, 0.05), (0.885, 0.16), (0.84, 0.22), (0.76, 0.25), (0.75, 0.33), (0.70, 0.42), (0.60, 0.50), (0.56, 0.56)], 4, (1, 3, 5, 6)), 56, st, '#e8e2f0', laengs=False)
    a += dreh(spline([(0.545, 0.54), (0.525, 0.75), (0.515, 1.15), (0.525, 1.60), (0.55, 1.80)], 4), 56, 'email', '#ffffff', 0.3, laengs=False)
    a += dreh(spline([(0.55, 1.78), (0.60, 1.83), (0.62, 1.90), (0.72, 1.98), (0.80, 2.03), (0.80, 2.10), (0.865, 2.14), (0.885, 2.19), (0.885, 2.29), (0.865, 2.322), (0.84, 2.33), (0, 2.33)], 4, (5, 10)), 56, st, '#e8e2f0', laengs=False)
    a += band_rund(0.8955, 2.24, 0.085)
    for y, r in ((0.105, 0.890), (0.355, 0.752), (0.575, 0.560), (1.775, 0.562), (2.055, 0.806)): a += dreh(spline([(r - 0.02, y - 0.024), (r + 0.012, y), (r - 0.02, y + 0.024)], 3), 56, 'metall', GOLD, 1.0, hart=180, laengs=False)
    for k in range(8):   # Goldsäulchen und Kristalle
        w = k * 45 + 22.5; a += dreh(spline([(0.030, 0.58), (0.040, 0.62), (0.022, 0.68), (0.026, 1.15), (0.022, 1.66), (0.040, 1.72), (0.030, 1.77)], 4), 12, 'metall', GOLD, 1.0).t(0, 0, 0.545).r(0, w, 0)
        a += juwel(0.075, 0.150, d=0.026).t(0, 1.16, 0.512).r(0, k * 45, 0)
        if voll():
            for s in (-1, 1): a += stern(0.050, 0.008).t(0, 1.16 + s * 0.33, 0.522).r(0, k * 45, 0)
            a += stern(0.040, 0.006).t(0, 2.0, 0).r(0, 0, 0).t(0, 0, 0) if False else M()
    a += platte(stern2d(8, 0.30, 0.78, 0.52), 0.003, 0, 'metall', GOLD, 1.0, unten=False).r(-90, 0, 0).t(0, 2.3305, 0); a += platte(stern2d(8, 0.24, 0.68, 0.44), 0.0055, 0, 'email', '#ffffff', 0.3, unten=False).r(-90, 0, 0).t(0, 2.3305, 0); a += dreh([(0.800, 2.330), (0.800, 2.334), (0.825, 2.334), (0.825, 2.330)][::-1], 56, 'metall', GOLD, 1.0, laengs=False)

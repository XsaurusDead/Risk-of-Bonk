"""Drachenköpfe und -klauen als Bildhauerei: ein Abstandsfeld für Schädel, Kiefer und Schuppen, dazu Hörner, Zähne, Augen. Blick nach +z, Breite des Schädels etwa 1."""
from formen import *
import sdf


def _schaedel(offen, stein):
    def f(P):
        x = np.abs(P[:, 0]); Q = np.stack([x, P[:, 1], P[:, 2]], 1); K = sdf.cone; E = sdf.ellipsoid; sm_ = sdf.smin
        d = E(Q, (0, 0.13, -0.28), (0.43, 0.36, 0.52)); d = sm_(d, K(Q, np.array([0, 0.05, 0.0]), np.array([0, -0.045, 0.80]), 0.31, 0.185, 1.18, 0.80), 0.16)
        d = sm_(d, K(Q, np.array([0, 0.24, 0.10]), np.array([0, 0.095, 0.80]), 0.10, 0.055), 0.08)                 # Nasenrücken
        d = sm_(d, E(Q, (0.115, 0.055, 0.86), (0.085, 0.075, 0.105)), 0.06)                                          # Nüstern
        d = sm_(d, K(Q, np.array([0.12, 0.235, 0.40]), np.array([0.44, 0.375, -0.06]), 0.062, 0.105, 1, 1), 0.045)   # Brauenwulst
        d = sm_(d, K(Q, np.array([0.44, 0.375, -0.06]), np.array([0.56, 0.50, -0.42]), 0.10, 0.035), 0.05)
        d = sm_(d, K(Q, np.array([0.27, -0.03, 0.22]), np.array([0.45, -0.10, -0.30]), 0.095, 0.17), 0.07)           # Jochbein
        d = sm_(d, K(Q, np.array([0.185, -0.125, 0.80]), np.array([0.37, -0.19, -0.02]), 0.052, 0.075), 0.04)        # Lefze
        for y, z, a, b in ((0.03, -0.34, 0.80, 0.02), (-0.13, -0.38, 0.78, -0.17), (-0.27, -0.34, 0.68, -0.38)): d = sm_(d, K(Q, np.array([0.40, y, z]), np.array([a, b, z - 0.34]), 0.085, 0.012), 0.04)   # Wangenstacheln
        for k in range(5): z = 0.02 - k * 0.19; d = sm_(d, K(Q, np.array([0, 0.36 + 0.02 * k, z]), np.array([0, 0.56 + 0.05 * k - 0.012 * k * k, z - 0.17]), 0.075, 0.010, 0.55, 1.0), 0.035)      # Kamm
        d = sdf.smax(d, -E(Q, (0.315, 0.165, 0.245), (0.135, 0.062, 0.115), sdf.rot(0, 0, 0) if False else None), 0.03)   # Augenhöhle
        d = sdf.smax(d, -E(Q, (0.125, 0.082, 0.955), (0.036, 0.026, 0.055)), 0.015)
        d = sdf.smax(d, -E(Q, (0, -0.255, 0.36), (0.255, 0.135, 0.60)), 0.04)                                          # Gaumen
        w = offen; c, s = np.cos(w), np.sin(w); J = Q - [0, -0.20, -0.24]; J = np.stack([J[:, 0], J[:, 1] * c + J[:, 2] * s, -J[:, 1] * s + J[:, 2] * c], 1)        # Unterkiefer klappt auf
        u = K(J, np.array([0, -0.06, 0.02]), np.array([0, -0.075, 0.96]), 0.24, 0.125, 1.28, 0.55); u = sm_(u, K(J, np.array([0.28, -0.02, -0.02]), np.array([0.15, -0.015, 0.92]), 0.085, 0.055), 0.05); u = sm_(u, K(J, np.array([0, -0.15, 0.80]), np.array([0, -0.36, 0.92]), 0.07, 0.012), 0.05); u = sm_(u, K(J, np.array([0.18, -0.13, 0.42]), np.array([0.24, -0.33, 0.40]), 0.055, 0.010), 0.04)
        u = sdf.smax(u, -E(J, (0, 0.085, 0.42), (0.20, 0.13, 0.52)), 0.03); d = sm_(d, u, 0.05)
        F1, F2, _ = sdf.worley(Q * [1.0, 1.0, 0.72], 0.105 if not stein else 0.125, 3); m = np.clip((0.55 - Q[:, 2]) / 0.5, 0, 1) * np.clip(0.5 + (Q[:, 1] + 0.2) * 3, 0, 1); d = d - 0.020 * m * np.clip((F2 - F1) / 0.035, 0, 1) * np.clip(1.2 - F1 / 0.09, 0, 1)
        return d
    return f


def drachenkopf(name='kopf', offen=0.42, c=FE, chell=FEH, stoff='eisen', mat='glanz', g=0.35, tris=None, hoerner='gold', auge='#ffd040', glut=True, vox=0.015, b=0.22, stein=False, hz=1.0, relief=False):
    """Kompletter Kopf als Netz (Schädelbreite ~1, Ursprung zwischen den Augen). hoerner: gold, horn oder stein."""
    tris = tris or dict(voll=26000, pc=5200, q=1500, pcm=700, pcf=320, qm=420, qf=220)
    def col(P, N):
        t = np.clip(0.55 + 0.45 * N[:, 1] + 0.9 * (np.abs(P[:, 1]) - 0.1) * 0.3, 0.15, 1); C = lin(c) + (lin(chell) - lin(c)) * (np.clip(t, 0, 1) ** 1.6)[:, None]; z = (P[:, 1] < -0.10) & (P[:, 2] > -0.3) & (np.abs(P[:, 0]) < 0.24) & (N[:, 1] * np.sign(P[:, 1] + 0.30) < 0.2); C = np.where(z[:, None], C * 0.45 + lin('#8a1c08') * 0.35, C); return C
    o = skulptur(name, _schaedel(offen, stein), (-0.95, -1.25, -1.35), (0.95, 0.95, 1.15), vox, tris, stoff, col, mat=mat, g=g, b=b)
    F = {'gold': (AUD, AU, AU, AUH), 'horn': HORN, 'stein': (BAS[1], BAS[0], BAS[2], BASH)}[hoerner]; hm = 'glanz' if hoerner == 'gold' else 'atlas'
    for s in (-1, 1):
        if relief: o = o + horn([(s * 0.36, 0.40, -0.12), (s * 0.62, 0.52, 0.02), (s * 0.84, 0.76, 0.10), (s * 0.80, 1.08, 0.20)], 0.120, F, 14, mat=hm) + horn([(s * 0.44, 0.10, -0.16), (s * 0.70, 0.06, -0.04), (s * 0.88, 0.20, 0.06)], 0.070, F, 10, mat=hm)
        else: o = o + horn([(s * 0.33, 0.36, -0.34), (s * 0.52, 0.62, -0.62), (s * 0.82, 0.86, -0.70), (s * 1.02, 1.22, -0.42), (s * 1.00, 1.58 * hz, -0.05)], 0.150, F, 14, mat=hm); o = o + horn([(s * 0.44, 0.10, -0.46), (s * 0.74, 0.12, -0.66), (s * 0.98, 0.30, -0.62), (s * 1.06, 0.52, -0.40)], 0.082, F, 10, mat=hm)
        n = je(voll=16, pc=10, q=6, pcf=5, qf=4); o = o + kugel(0.078, n, 'weiss', auge).s_(1, 0.72, 1).stoff('gluehen').t(s * 0.300, 0.150, 0.225)
        if nah(): o = o + kugel(0.034, 10, 'obsidian', '#120808').s_(0.42, 1.35, 0.5).t(s * 0.338, 0.150, 0.292)
        for k in range(je(voll=7, pc=6, q=3, pcm=2, qm=2, pcf=0, qf=0)):   # Oberzähne
            t = k / 6; l = (0.20 if k == 1 else 0.115 if k % 2 else 0.085) * (1.1 - 0.4 * t); p = np.array([s * (0.135 + 0.20 * t ** 0.8), -0.150 - 0.03 * t, 0.86 - 0.70 * t]); o = o + zahn(p, p + [s * 0.015, -l, 0.03], 0.030 * (1.15 - 0.35 * t) * (1.35 if k == 1 else 1))
        c_, s_ = np.cos(offen), np.sin(offen)
        for k in range(je(voll=6, pc=5, q=2, pcm=0, qm=0, pcf=0, qf=0)):   # Unterzähne stehen im geklappten Kiefer
            t = k / 6; l = (0.17 if k == 0 else 0.085); q = np.array([s * (0.11 + 0.13 * t), 0.02, 0.90 - 0.62 * t]); r = q + [0, l, 0.02]; w = lambda v: np.array([v[0], -0.20 + v[1] * c_ - v[2] * s_, -0.24 + v[1] * s_ + v[2] * c_]); o = o + zahn(w(q), w(r), 0.027)
    if glut: o = o + kugel(0.17, 14, 'lava', None).stoff('lava').s_(1.05, 0.62, 1.5).t(0, -0.255, -0.02)
    return o


def zahn(a, b, r):
    a, b = np.asarray(a, float), np.asarray(b, float); m = (a + b) / 2 + [0, 0, 0.12 * np.linalg.norm(b - a)]; A = spline([a - (b - a) * 0.12, m, b], 5); return rohr(A, lambda t: r * (1 - t) ** 0.7 + 0.001, 7, 'knochen', '#fff0d0', 0.2, zu=False)


def klaue(r=0.16, c=FE, ck=(AUD, AU, AUH, '#fff0b0'), zehen=3, mat='glanz', g=0.5):
    """Geschmiedete Drachenklaue als Fuß oder Armlehne: greift nach +z, liegt auf y = 0."""
    o = M()
    for i in range(zehen):
        w = (i - (zehen - 1) / 2) * 0.52; d = np.array([np.sin(w), 0, np.cos(w)]); A = spline([(0, r * 0.95, 0) + d * r * 0.1, (0, r * 1.25, 0) + d * r * 0.9, (0, r * 0.85, 0) + d * r * 1.55, (0, r * 0.38, 0) + d * r * 1.95], 5); o = o + rohr(A, lambda t: r * (0.44 - 0.10 * t) * (1 + 0.16 * np.cos(t * 9.4) ** 2), 10, 'schuppe', c, g).stoff(mat); o = o + horn([(0, r * 0.42, 0) + d * r * 1.80, (0, r * 0.42, 0) + d * r * 2.25, (0, 0.02 * r, 0) + d * r * 2.65], r * 0.27, ck, 10, mat=mat, spitze=0.05)
    return o + kugel(r * 0.72, 14, 'schuppe', c, g).s_(1.1, 0.9, 1).t(0, r * 0.80, 0).stoff(mat)

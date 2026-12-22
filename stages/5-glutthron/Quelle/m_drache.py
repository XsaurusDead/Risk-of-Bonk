"""Bögen, Thron und Drachenmasken: die großen Bauten des Höllenschlunds."""
from formen import *
from drachen import drachenkopf, klaue, zahn
from m_schmiede import RUNEN, _strich, ring_

G = 'Bauten'
VIO, AQU = ('#8a2cff', '#b878ff', '#5a14c8'), ('#12c49a', '#5cf0cc', '#0c7a62')


def biegen(m, R):
    """Ein gerades Stück (Länge in x, Höhe in y ab R) um die z-Achse biegen: x wird Bogenlänge auf dem Radius R."""
    m = m.kopie(); w = m.P[:, 0] / R; r = R + m.P[:, 1]; c, s = np.cos(w), np.sin(w); m.P = np.stack([s * r, c * r, m.P[:, 2]], 1); n = m.N; m.N = np.stack([n[:, 0] * c + n[:, 1] * s, -n[:, 0] * s + n[:, 1] * c, n[:, 2]], 1); return m


def teilen_(m, l):
    """Kanten über der Länge l halbieren."""
    for _ in range(5):
        n = len(m.P); k = len(m.F); E = np.sort(np.concatenate([m.F[:, [0, 1]], m.F[:, [1, 2]], m.F[:, [2, 0]]]), 1); u, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.ravel(); lang = np.linalg.norm(m.P[u[:, 0]] - m.P[u[:, 1]], axis=1) > l
        if not lang.any(): break
        idx = np.full(len(u), -1); idx[lang] = n + np.arange(lang.sum()); ul = u[lang]; mid = lambda A: (A[ul[:, 0]] + A[ul[:, 1]]) / 2; T, K = [], []
        for f, a, b, c, kk in zip(m.F, idx[inv[:k]], idx[inv[k:2 * k]], idx[inv[2 * k:]], m.K):
            x, y, z = f; s = int(a >= 0) + int(b >= 0) + int(c >= 0)
            if s == 0: q = [(x, y, z)]
            elif s == 3: q = [(x, a, c), (a, y, b), (c, b, z), (a, b, c)]
            elif s == 1: q = [(x, a, z), (a, y, z)] if a >= 0 else [(x, y, b), (x, b, z)] if b >= 0 else [(x, y, c), (c, y, z)]
            else: q = [(a, y, b), (x, a, b), (x, b, z)] if c < 0 else [(b, z, c), (x, y, b), (x, b, c)] if a < 0 else [(x, a, c), (a, y, z), (a, z, c)]
            T += q; K += [kk] * len(q)
        m = M(np.vstack([m.P, mid(m.P)]), np.vstack([m.N, norm(mid(m.N))]), np.vstack([m.U, mid(m.U)]), np.vstack([m.C, mid(m.C)]), np.r_[m.G, mid(m.G)], np.array(T), np.array(K))
    return m


def keil(R0, R1, w, t, seed, c, d=0.04):
    """Keilstein eines Bogens, um den Bogen gebogen. w = Winkel in Grad, t = Tiefe."""
    l = np.radians(w) * R0 * 0.985; h = R1 - R0; m = quader(l, h, t, 'stein', d if nah() else 0, c=c, kante=0.55, skal=0.30)
    if S.art == 'voll': m = teilen_(m, 0.12); w_ = rauschen(m.P + seed * 3.1, 3.5, seed, 3)[:, None]; m.P = m.P + m.N * w_ * 0.022
    return biegen(m.t(0, h / 2, 0), R0)


def bogen(a, x0, rp, hs, Ri, Ra, t, F, seed, stacheln=9, krone=0.8, hoch=0.62):
    """Portalbogen aus Basalt und schwarzem Eisen. x0 = Pfeilermitte, rp = Pfeilerradius, hs = Kämpferhöhe, Ri/Ra = Bogenradien, t = Tiefe, F = Leuchtfarben."""
    glas = lambda b, h, d: edelglut(b, h, d, F[0])
    for s in (-1, 1):
        P = saeule(0.30, rp * 1.36, 8, seed + 1, BAS[1], fugen=False, jit=0.02) + saeule(hs - 0.30, rp, 8, seed + 2 + (s > 0), BAS[0], jit=0.03, y0=0.26, fein=1.2)
        for k, (wx, wz, r, h) in enumerate(((1, -0.35, 0.62, 0.80), (0.55, 0.85, 0.42, 0.52), (0.75, -1.0, 0.50, 0.64), (1.25, 0.45, 0.36, 0.34))): P = P + saeule(hs * h, rp * r, 6, seed * 7 + k + 9 * (s > 0), BAS[(k + 1) % 4], y0=0, kopf='bruch' if k % 2 else 'flach').t(s * wx * rp * 1.05, 0, wz * rp * 0.95)
        for y in (0.42, hs - 0.40): P = P + reif(rp * 1.07, 0.22, 0.05, FE, y, 32)
        P = P + dreh([(rp * 1.02, hs - 0.16), (rp * 1.24, hs - 0.04), (rp * 1.32, hs + 0.02), (rp * 1.32, hs + 0.12), (rp * 1.10, hs + 0.16), (0, hs + 0.16)], 24, 'eisen', FE, 0.45, laengs=False, hart=30).stoff('glanz') + (reif(rp * 1.30, 0.04, 0.02, AU, hs + 0.05, 24, False, 'metall') if nah() else M())
        for w in ((0, 180) if not fern() else (0,)): P = P + (platte(raute2d(rp * 0.42, hs * 0.13), 0.05, 0.012 if nah() else 0, 'eisen', FED, 0.4).stoff('glanz').t(0, hs * 0.52, rp * 0.94) + glas(rp * 0.56, hs * 0.19, 0.08).t(0, hs * 0.52, rp * 0.985)).r(0, w, 0)
        if nah():
            for i, y in enumerate((0.30, 0.74)): P = P + sum((_strich(np.array(z, float) * [rp * 0.17, 0.13], 0.028, F[1]) for z in RUNEN[(seed + i + 2 * (s > 0)) % len(RUNEN)]), M()).t(0, hs * y, rp * 0.985)
            for w in (35, -35): P = P + klaue(rp * 0.27).t(0, 0.28, rp * 1.0).r(0, w, 0)
        a += P.t(s * x0, 0, 0)
        a += horn([(s * (x0 + rp * 0.75), hs * 0.80, -0.10), (s * (x0 + rp * 1.25), hs * 0.98, -0.08), (s * (x0 + rp * 1.42), hs * 1.22, 0.0), (s * (x0 + rp * 1.18), hs * 1.22 + Ri * 0.55, 0.10)], rp * 0.40, HORN, 16); a += dreh([(rp * 0.38, -0.05), (rp * 0.47, -0.03), (rp * 0.48, 0.03), (rp * 0.38, 0.06)], 20, 'metall', AU, 1, laengs=False).stoff('glanz').r(0, 0, -s * 58).t(s * (x0 + rp * 0.86), hs * 0.84, -0.10) if not fern() else M()
    n = 11; dw = 180 / n; o = M()
    for i in range(n): o = o + keil(Ri + 0.10, Ra * (1.0 if i % 2 else 0.965), dw, t * (0.98 if i % 2 else 0.88), seed * 11 + i, BAS[i % 4]).r(0, 0, 90 - dw * (i + 0.5))
    m = je(voll=48, pc=24, q=12, pcm=10, qm=8, pcf=6, qf=6); lei = lambda r0, h, d, c, st, g, z=0.0: biegen(teilen_(quader(np.pi * r0, h, d, st, 0.012 if S.art == 'voll' else 0, c=c, g=g, skal=0.18 if st == 'metall' else 0.4), np.pi * r0 / m * 1.05 + 0.02).t(0, h / 2, z), r0).stoff('glanz')
    o = o + lei(Ri, 0.13, t * 1.06, FE, 'eisen', 0.5)
    if not fern():
        for z in (-1, 1): o = o + lei(Ri - 0.02, 0.05, 0.05, AU, 'metall', 1.0, z * t * 0.53) + lei(Ra - 0.12, 0.05, 0.04, AU, 'metall', 1.0, z * t * 0.485)
        for i in range(n):
            w = 90 - dw * (i + 0.5); rm = (Ri + Ra) / 2
            for z in ((0, 180) if nah() else (0,)): o = o + (sum((_strich(np.array(q, float) * [0.11, 0.16], 0.040, F[1]) for q in RUNEN[(i * 3 + seed) % len(RUNEN)]), M()).t(0, rm, t * (0.49 if i % 2 else 0.44) + 0.012) + (nagelreihe([(0.18, rm + q * 0.20, t * 0.44 + 0.02) for q in (-1, 1)], 0.022) if nah() else M())).r(0, z, 0).r(0, 0, w)
    for i in range(stacheln):   # Krone aus Vulkanglas und Eisen
        u = (i + 0.5) / stacheln; w = np.radians(180 * (0.5 + (u - 0.5) * hoch)); f = 1 - abs(2 * u - 1) ** 1.5; l = krone * (0.45 + 0.55 * f) * (1.0 if i % 2 == 0 else 0.72); d = np.array([np.cos(w), np.sin(w), 0]); p = d * (Ra - 0.10); o = o + (zacke(p, p + d * (l + 0.10), 0.115 + 0.05 * f, 5, seed + i) if i % 2 == 0 else dorn(l + 0.1, 0.20, 0.13, krumm=0).r(0, 0, np.degrees(w) - 90).t(*p))
    a += o.t(0, hs, 0)


def _portal(a, F, seed):
    bogen(a, 2.28, 0.46, 2.62, 1.80, 2.52, 0.86, F, seed)
    R = 0.62; p = (0, 4.51, 0.466); m = ring_(p, R, 0.034, AU, (0, 0, 1)) + ring_(p, R * 0.86, 0.014, AUH, (0, 0, 1))
    for i in range(8): m = m + (dorn(0.15, 0.09, 0.05, AU, False, 0) if i % 2 == 0 else edelglut(0.085, 0.12, 0.03, F[1]).t(0, 0.0, 0.03)).t(0, R, 0).r(0, 0, i * 45).t(*p)
    a.teil(m, p, dreht(-1, (0, 0, 1))); a += dreh([(0, -0.02), (0.36, 0), (0.33, 0.10), (0, 0.12)], 24, 'eisen', FE, 0.45, laengs=False).stoff('glanz').r(90, 0, 0).t(0, 4.51, 0.38)
    a.teil((kristall(0.21, 0.80, 8, 'gluehen', F[0]) + kristall(0.225, 0.40, 8, 'gluehen', F[1]).s_(1, 0.42, 1)).t(*p), p, Motion('starr', spin=2, axis=(0, 1, 0), bob=0.03, bob_c=3))
    if nah(): funken(a, 0, 3.6, 0.45, 1.6, 6, 0.012, 0.8, seed, 3)


@modell('Ankunft', 'Ankunftstor', G, stufen=1, ao=0.8, note='Bogen aus Basaltkeilen in schwarzem Eisen, violette Runen, Krone aus Vulkanglas; Ring und Kristall drehen sich.')
def ankunft(a): _portal(a, VIO, 3)
@modell('Heimkehr', 'Heimtor', G, stufen=1, ao=0.8, note='Schwestertor in Türkis, erscheint nach dem Sieg.')
def heimkehr(a): _portal(a, AQU, 8)


@modell('DammTor', 'Drachentor am Damm', G, stufen=1, ao=1.0, note='Neun Meter hoher Torbogen, darüber ein Drachenschädel mit goldenen Hörnern, der über den Damm wacht.')
def dammtor(a):
    bogen(a, 3.48, 0.60, 4.05, 2.86, 3.66, 1.10, ('#ff7a1c', '#ffc060', '#ff4a10'), 5, 10, 1.05, 0.86)
    a += drachenkopf('kopf', 0.42, FE, FEH, tris=dict(voll=52000, pc=9000, q=2200, pcm=1500, pcf=420, qm=700, qf=260), vox=0.012, b=0.26).s_(1.32).r(14, 0, 0).t(0, 7.62, 0.42)
    for s in (-1, 1): a += dreh([(0.05, 0), (0.09, 0.02), (0.09, 0.06), (0.05, 0.08)], 14, 'metall', AU, 1, laengs=False).stoff('glanz').t(s * 2.08, 5.76, 0); a += rohr([(s * 2.08, 5.8, 0), (s * 2.08, 6.35, 0)], 0.035, 8, 'eisen', FE, 0.5).stoff('glanz')
    if nah(): funken(a, 0, 5.4, 0.8, 2.4, 6, 0.018, 1.2, 4, 4)


@modell('FallMaul', 'Drachenmaul über dem Lavafall', G, stufen=2, ao=0.5, boden=False, note='In den Fels gehauener Drachenkopf, aus dessen Rachen Lava schießt.')
def fallmaul(a):
    a += drachenkopf('kopf_stein', 0.62, BAS[0], BASH, 'stein', 'atlas', 0.0, dict(voll=30000, pc=5200, q=1400, pcf=300, qf=240), 'horn', '#ffb040', True, 0.015, 0.55, True, 0.9).s_(1.62).r(10, 0, 0).t(0, 0.42, 0.02)
    for s in (-1, 1): a += saeule(1.6, 0.34, 6, 5 + (s > 0), BAS[1], y0=-0.6).r(0, 0, -s * 12).t(s * 1.02, 0.1, -0.62); a += saeule(1.1, 0.28, 6, 9 + (s > 0), BAS[2], y0=-0.6).r(0, 0, -s * 20).t(s * 1.40, -0.02, -0.45)
    n, m = je(voll=16, pc=8, q=4, pcf=2, qf=2), je(voll=24, pc=10, q=6, pcf=3, qf=3)
    def f(u, v): w = 0.30 + 0.20 * v; x = (u - 0.5) * 2 * w; z = 0.35 + 1.05 * np.sin(np.minimum(v * 1.35, 1) * np.pi / 2) * 0.92; y = -0.28 - 0.10 * v - 1.05 * np.maximum(v - 0.36, 0) ** 1.35 * 1.6; return np.stack([x, y + 0.10 * (1 - (2 * u - 1) ** 2), z + 0.06 * (1 - (2 * u - 1) ** 2)], -1)
    a += flaeche(f, n, m, 'lava', None, beid=True, skal=sk('lava', 0.55)).stoff('lava')


@modell('Thron', 'Thron des Drachenkönigs', G, stufen=2, ao=1.1, note='Drei Basaltstufen, Sitz mit rotem Samt, Armlehnen als Drachen, Rückwand aus Vulkanglas mit Schwingen und gekröntem Drachenschädel, zwei Feuerschalen.')
def thron(a):
    for i, (w, d, h, z) in enumerate(((6.0, 4.9, 0.34, 0.0), (5.3, 4.2, 0.32, -0.22), (4.6, 3.5, 0.30, -0.44))):
        y = (0, 0.34, 0.66)[i]; a += quader(w, h, d, 'stein', 0.035, c=BAS[(i + 1) % 4], kante=0.6, skal=0.35).t(0, y + h / 2, z)
        if not fern(): a += schiene(w * 0.985, 0.13, 0.05, FE).t(0, y + h * 0.60, z + d / 2 + 0.01) + goldleiste(w * 0.985, 0.03, 0.03).t(0, y + h * 0.60 + 0.085, z + d / 2 + 0.03) + goldleiste(w * 0.985, 0.03, 0.03).t(0, y + h * 0.60 - 0.085, z + d / 2 + 0.03)
        if nah(): n = 9 - i; X = np.linspace(-w * 0.44, w * 0.44, n); a += sum((edelglut(0.12, 0.12, 0.035).t(x, y + h * 0.60, z + d / 2 + 0.045) for x in X), M()) + nagelreihe([(x, y + h * 0.60, z + d / 2 + 0.036) for x in (X[:-1] + X[1:]) / 2], 0.022)
    Y = 0.96
    a += quader(2.9, 0.78, 2.2, 'basalt', 0.04, c=BAS[1], kante=0.55, skal=0.35).t(0, Y + 0.39, -0.55); a += kissen_(2.10, 0.26, 1.72).t(0, Y + 0.80, -0.38)
    a += quader(2.98, 0.15, 2.28, 'eisen', 0.02, c=FE, g=0.4, skal=0.3).stoff('glanz').t(0, Y + 0.70, -0.55) + quader(3.02, 0.05, 2.32, 'metall', 0.01, c=AU, g=1.0, skal=0.18).stoff('glanz').t(0, Y + 0.62, -0.55)
    if not fern():
        a += platte(raute2d(0.62, 0.44), 0.05, 0.012, 'eisen', FED, 0.4).stoff('glanz').t(0, Y + 0.30, 0.56) + edelglut(0.72, 0.50, 0.12).t(0, Y + 0.30, 0.60)
        for x in (-0.95, 0.95): a += sum((_strich(np.array(z, float) * [0.13, 0.17], 0.045) for z in RUNEN[1 if x < 0 else 5]), M()).t(x, Y + 0.30, 0.563)
    for s in (-1, 1):
        a += quader(0.52, 0.95, 2.0, 'basalt', 0.03, c=BAS[0], kante=0.5, skal=0.3).t(s * 1.62, Y + 0.76, -0.45); a += quader(0.62, 0.16, 2.12, 'eisen', 0.03, c=FE, g=0.45, skal=0.3).stoff('glanz').t(s * 1.62, Y + 1.30, -0.43); a += quader(0.66, 0.045, 2.16, 'metall', 0.01, c=AU, g=1.0, skal=0.18).stoff('glanz').t(s * 1.62, Y + 1.21, -0.43)
        a += drachenkopf('kopf', 0.42, FE, FEH, tris=dict(voll=16000, pc=3000, q=750, pcf=200, qf=160), vox=0.015, b=0.26, relief=True).s_(0.62).t(s * 1.62, Y + 1.36, 0.74)
        if nah(): a += rohr(spline([(s * 1.62, Y + 1.42, 0.45), (s * 1.62, Y + 1.50, 0.0), (s * 1.62, Y + 1.44, -0.6), (s * 1.62, Y + 1.40, -1.2)], 5), lambda t: 0.20 - 0.09 * t, 14, 'schuppe', FE, 0.4, skal=0.6).stoff('glanz'); a += sum((dorn(0.24 - 0.03 * k, 0.12, 0.05, AU, False).t(s * 1.62, Y + 1.62 - 0.03 * k, 0.28 - 0.28 * k) for k in range(5)), M()); a += klaue(0.15).t(s * 1.62, Y, 0.56)
        a += (platte(raute2d(0.17, 0.26), 0.04, 0.01, 'eisen', FED, 0.4).stoff('glanz').r(0, s * 90, 0).t(s * 1.88, Y + 0.72, 0.0) + edelglut(0.24, 0.36, 0.08).r(0, s * 90, 0).t(s * 1.91, Y + 0.72, 0.0)) if not fern() else M()
        a += dreh([(0.0, 0.34), (0.30, 0.34), (0.26, 0.42), (0.10, 0.52), (0.09, 0.78), (0.20, 0.90), (0.40, 1.08), (0.44, 1.18), (0.38, 1.18), (0.32, 1.10), (0, 1.08)], 28, 'eisen', FE, 0.45, laengs=False, hart=35).stoff('glanz').t(s * 2.55, 0, 1.95); a += reif(0.42, 0.05, 0.02, FED, 1.12, 28).t(s * 2.55, 0, 1.95) if not fern() else M(); feuer(a, s * 2.55, 1.10, 1.95, 1.05, 0.26, 3, 20 + s, takt=15)
    zb = -1.62; a += quader(2.7, 4.1, 0.46, 'basalt', 0.05, c=BAS[1], kante=0.5, skal=0.35).t(0, Y + 2.55, zb); a += quader(1.80, 2.75, 0.10, 'samt', 0.04, c=ROT, skal=0.3).t(0, Y + 2.35, zb + 0.25)
    rahmen = [(-0.98, 0.88), (-0.98, 3.35), (0, 4.10), (0.98, 3.35), (0.98, 0.88)]
    for d, st, c, g, z in ((0.085, 'eisen', FE, 0.5, 0.26), (0.034, 'metall', AU, 1.0, 0.33)): a += rohr([(x, Y + y, zb + z) for x, y in rahmen] + [(rahmen[0][0], Y + rahmen[0][1], zb + z)], d, je(voll=12, pc=8, q=6, pcf=4, qf=4), st, c, g, geschlossen=True, runde=False).stoff('glanz')
    if nah():
        for j in range(5):
            for i in range(3 + j % 2): a += kugel(0.045, 8, 'metall', AU, 1.0).s_(1, 1, 0.5).stoff('glanz').t((i - (2 + j % 2) / 2) * 0.46, Y + 1.25 + 0.46 * j, zb + 0.305)
        a += nagelreihe([(s * 1.20, Y + 0.9 + 0.36 * k, zb + 0.235) for k in range(9) for s in (-1, 1)], 0.040)
    L = [(0.0, 7.85, 0.44, 0), (0.55, 7.10, 0.36, 9), (-0.55, 7.10, 0.36, -9), (1.02, 6.40, 0.34, 17), (-1.02, 6.40, 0.34, -17), (1.42, 5.40, 0.30, 25), (-1.42, 5.40, 0.30, -25)]
    for i, (x, h, r, w) in enumerate(L): b = np.array([x * 0.80, Y + 1.6, zb - 0.38 - 0.05 * (i % 3)]); q = np.radians(w); a += zacke(b, b + np.array([np.sin(q), np.cos(q), 0]) * (h - 1.5), r, 6, 70 + i)
    for s in (-1, 1):   # Schwingen
        hand = np.array([s * 1.75, Y + 4.55, zb - 0.10]); a += rohr(spline([(s * 1.10, Y + 2.0, zb - 0.05), (s * 1.75, Y + 3.0, zb - 0.02), tuple(hand)], 5), lambda t: 0.15 - 0.05 * t, 10, 'schuppe', FE, 0.4, skal=0.6).stoff('glanz'); a += horn([tuple(hand), tuple(hand + [s * 0.05, 0.35, 0.05]), tuple(hand + [s * 0.22, 0.62, 0.12])], 0.10, (AUD, AU, AUH), 10, mat='glanz')
        sp = [np.array(p, float) for p in ((s * 2.92, Y + 3.55, zb + 0.10), (s * 2.95, Y + 2.60, zb + 0.10), (s * 2.70, Y + 1.70, zb + 0.06), (s * 2.10, Y + 1.10, zb + 0.02))]; heb = np.array([s * 0.16, 0.18, 0.05])
        for p in sp: a += rohr(spline([hand, (hand + p) / 2 + heb, p], 5), lambda t: 0.055 - 0.042 * t, 8, 'knochen', '#5a4238', 0.3) + (horn([tuple(p + (hand - p) * 0.03), tuple(p), tuple(p + [s * 0.06, -0.20, 0.03])], 0.035, (AUD, AU, AUH), 8, mat='glanz') if nah() else M())
        for p, q in zip(sp[:-1], sp[1:]):
            def haut(u, v, p=p, q=q): k = heb * (4 * v * (1 - v))[..., None]; X = hand + ((p - hand) * (1 - u[..., None]) + (q - hand) * u[..., None]) * v[..., None] + k; bu = 4 * u * (1 - u); X = X + (hand - (p + q) / 2) * (0.16 * bu * v ** 3)[..., None]; X[..., 2] -= 0.12 * bu * v; return X
            a += flaeche(haut, je(voll=14, pc=7, q=4, pcf=2, qf=2), je(voll=16, pc=7, q=4, pcf=2, qf=2), 'leder', '#c03a24', 0.2, beid=True, skal=0.4)
    a += drachenkopf('kopf', 0.42, FE, FEH, tris=dict(voll=60000, pc=11000, q=2600, pcf=420, qf=300), vox=0.012, b=0.26).s_(1.30).r(12, 0, 0).t(0, Y + 5.05, zb + 0.72)
    if nah(): a += edelglut(0.24, 0.40, 0.10).r(-52, 0, 0).t(0, Y + 5.60, zb + 1.02); funken(a, 0, 2.2, 0.8, 4.5, 8, 0.03, 2.0, 7, 3)


def kissen_(b, h, t):
    m = quader(b, h, t, 'samt', min(b, h, t) * 0.42 if not fern() else 0, c=ROT, skal=0.35)
    if nah(): m = m + sum((kugel(0.05, 10, 'metall', AU, 1).stoff('glanz').t(x, h * 0.52, z) for x in (-0.6, 0, 0.6) for z in (-0.45, 0.1, 0.6)), M()) + sum((quaste(0.16, 0.04, AU).t(sx * b / 2, -0.02, t / 2) for sx in (-1, 1)), M())
    return m


@modell('Falllippe', 'Lavalippe', G, ersetzt='Felsbrocken (Code)', stufen=2, ao=0.8, boden=False, note='Auslass im Fels: gebrochene Säulen rahmen den Austritt der Lava. Zwei Meter breit, wird je Fall gestreckt.')
def falllippe(a):
    for s in (-1, 1):
        for i, (x, z, r, h, y) in enumerate(((1.18, 0.10, 0.36, 1.9, -1.1), (1.62, -0.25, 0.40, 2.7, -1.5), (1.10, -0.50, 0.38, 2.3, -0.9), (2.10, -0.05, 0.34, 1.5, -1.2), (2.05, -0.65, 0.42, 3.1, -1.3))): a += saeule(h, r, 6, 400 + i + 10 * (s > 0), y0=y, kopf='bruch' if i % 2 else 'flach').t(s * x, 0, z)
    for i, x in enumerate((-0.72, -0.05, 0.62)): a += saeule(1.3, 0.40, 6, 430 + i, y0=-1.45, unten=True, kopf='bruch').t(x, 0, -0.12 - 0.05 * i)
    for i, x in enumerate((-0.8, -0.15, 0.5, 1.0)): a += saeule(1.1 + 0.3 * (i % 2), 0.36, 6, 440 + i, y0=0.62, unten=True).t(x, 0, -0.42)
    a += flaeche(lambda u, v: np.stack([(u - 0.5) * 2.0, 0.22 - 0.10 * v ** 2 + 0.05 * np.sin(u * 9 + 2), -0.75 + 1.05 * v], -1), 8, 5, 'lava', None, beid=False, skal=sk('lava', 0.7)).stoff('lava')


@modell('Beckenrand', 'Rand des Lavabeckens', G, ersetzt='Steinkranz (Code)', stufen=2, ao=0.35, boden=False, note='Aufgebrochene Bodenplatten und Schlacke rund um ein Lavabecken (Radius 2), Kanten glühen.')
def beckenrand(a):
    g = g_(3); n = 19; alt = S.art
    for i in range(n):
        w = i * TAU / n + g.uniform(-0.05, 0.05); r = 2.05 + g.uniform(-0.05, 0.10); s = g.uniform(0.24, 0.38); hh = g.uniform(0.13, 0.25); S.art = {'voll': 'pc', 'pc': 'q', 'q': 'qf'}.get(alt, alt); m = klotz((s * 1.25, hh, s), 500 + i, 9 if nah() else 6, BAS[i % 4], hell=0.5); S.art = alt
        if not fern() or i % 2 == 0: a += m.r(g.uniform(-6, 14), 90 - np.degrees(w), 0).t(np.cos(w) * r, 0.03, np.sin(w) * r)
    if S.art in ('voll', 'pc'):
        for i in range(26): w = g.uniform(0, TAU); r = g.uniform(2.3, 2.75); s = g.uniform(0.05, 0.12); a += steinchen((s, s * 0.7, s), 540 + i).t(np.cos(w) * r, s * 0.4, np.sin(w) * r)
        for i in range(12): w = i * TAU / 12 + 0.2; r = 1.84; s = g.uniform(0.07, 0.13); a += steinchen((s, s * 0.6, s), 570 + i, '#ffffff', stoff='lava', mat='lava', hell=0).t(np.cos(w) * r, 0.0, np.sin(w) * r)

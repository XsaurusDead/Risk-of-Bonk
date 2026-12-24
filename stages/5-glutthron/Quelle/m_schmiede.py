"""Schwarzes Eisen mit Goldrand: Fackeln, Becken, Türme, Banner, Ketten, Käfige, Räder, Waffen, Schmiede."""
from formen import *
from drachen import drachenkopf, klaue, zahn

G = 'Schwarzes Eisen'


@modell('Fackel', 'Drachenfackel', G, stufen=1, ao=0.3, note='Gedrehter Eisenschaft auf drei Klauen, Glutschale mit Dornenkranz; das Feuer besteht aus einzeln flackernden Zungen.')
def fackel(a):
    for i in range(3): a += klaue(0.095).t(0, 0, 0.03).r(0, i * 120 + 30, 0)
    a += dreh([(0.11, 0.07), (0.15, 0.10), (0.15, 0.15), (0.09, 0.20), (0.062, 0.30)], 24, 'eisen', FE, 0.45, laengs=False).stoff('glanz')
    n = je(voll=26, pc=7, q=3, pcf=1, qf=1); t = np.linspace(0, 1, n + 1); q = np.array([[1, 0], [0.42, 0.42], [0, 1], [-0.42, 0.42], [-1, 0], [-0.42, -0.42], [0, -1], [0.42, -0.42]])
    a += rohr(np.stack([0 * t, 0.26 + 1.20 * t, 0 * t], 1), lambda x: 0.066 - 0.012 * x, 8, 'eisen', FE, 0.5, quer=q if nah() else q[::2], dreh_=je(voll=1.75, pc=1.75, q=0.5, pcf=0, qf=0), runde=False, zu=False).stoff('glanz')
    for y, r in ((0.30, 0.060), (0.86, 0.058), (1.42, 0.056)): a += dreh([(r, y - 0.03), (r + 0.030, y - 0.018), (r + 0.036, y), (r + 0.030, y + 0.018), (r, y + 0.03)], 20, 'metall', AU, 1.0, laengs=False, hart=60).stoff('glanz')
    for s in (0, 90, 180, 270): a += (edelglut(0.075, 0.125, 0.03).t(0, 0.86, 0.092) if s == 0 or nah() else M()).r(0, s, 0)
    a += dreh([(0.055, 1.42), (0.10, 1.50), (0.26, 1.62), (0.315, 1.78), (0.325, 1.86), (0.29, 1.86), (0.27, 1.80), (0.0, 1.76)], 28, 'eisen', FE, 0.45, laengs=False, hart=30).stoff('glanz'); a += reif(0.306, 0.05, 0.022, FED, 1.80, 32)
    m = je(voll=8, pc=8, q=4, pcf=4, qf=4)
    for i in range(m): a += dorn(0.40 if i % 2 == 0 else 0.26, 0.085, 0.045).r(15, 0, 0).t(0, 1.72, 0.315).r(0, i * 360 / m, 0)
    for i in range(je(voll=12, pc=7, q=0, pcf=0, qf=0)): w = i * 2.4; d = 0.20 * (i / 12) ** 0.5; a += steinchen((0.055, 0.045, 0.05), 60 + i, '#ffffff', stoff='lava', mat='lava', hell=0).t(np.cos(w) * d, 1.83, np.sin(w) * d)
    if not nah(): a += dreh([(0.28, 1.84), (0, 1.87)], 8, 'lava', None).stoff('lava')
    feuer(a, 0, 1.84, 0, 0.82, 0.17, 4, 3)
    if nah(): funken(a, 0, 2.1, 0, 1.3, 4, 0.010, 0.1, 5)


@modell('Becken', 'Feuerbecken', G, stufen=2, ao=0.45, note='Schwere Glutschale auf drei Drachenklauen, Goldbänder, Dornenkranz; Kohlen glühen, das Feuer lodert in Zungen.')
def becken(a):
    a += saeule(0.20, 0.86, 8, 4, BAS[1], fugen=False, jit=0.02)
    for i in range(3): a += klaue(0.21).t(0, 0.20, 0.30).r(0, i * 120, 0)
    a += dreh((spline([(0.0, 0.34), (0.20, 0.34), (0.34, 0.44), (0.62, 0.60), (0.86, 0.86), (0.93, 1.08)], 4).tolist() if nah() else [(0, 0.34), (0.2, 0.34), (0.62, 0.6), (0.93, 1.08)]) + [(0.97, 1.10), (0.97, 1.16), (0.88, 1.17), (0.80, 1.06), (0.0, 0.98)], 40, 'eisen', FE, 0.45, laengs=False, hart=40).stoff('glanz'); a += reif(0.905, 0.10, 0.045, FED, 1.00, 48)
    m = je(voll=12, pc=12, q=6, pcf=6, qf=6)
    for i in range(m): a += dorn(0.62 if i % 2 == 0 else 0.40, 0.16, 0.085).r(20, 0, 0).t(0, 0.94, 0.97).r(0, i * 360 / m, 0)
    for i in range(je(voll=6, pc=6, q=3, pcf=0, qf=0)): a += (edelglut(0.12, 0.19, 0.05).r(-34, 0, 0).t(0, 0.76, 0.80)).r(0, i * 60 + 15, 0)
    if nah():
        for i in range(je(voll=34, pc=15, q=6)): w = i * 2.4; d = 0.72 * ((i + 0.5) / je(voll=34, pc=15, q=6)) ** 0.5; s = 0.10 + 0.04 * (i % 3); a += steinchen((s, s * 0.7, s * 0.9), 90 + i, '#ffffff', stoff='lava', mat='lava', hell=0).t(np.cos(w) * d, 1.06, np.sin(w) * d)
    else: a += dreh([(0.84, 1.07), (0, 1.14)], 10, 'lava', None).stoff('lava')
    feuer(a, 0, 1.08, 0, 1.75, 0.44, 5, 7, takt=14)
    if nah(): funken(a, 0, 1.6, 0, 2.4, 6, 0.016, 0.3, 9, 4)


@modell('Banner', 'Drachenbanner', G, stufen=1, ao=0.35, note='Blutroter Samt mit Goldborte und gesticktem Drachenkopf an einem geschmiedeten Mast; das Tuch weht vom Saum her.')
def banner(a):
    a += dreh([(0.0, 0), (0.36, 0), (0.36, 0.08), (0.27, 0.14), (0.15, 0.20), (0.075, 0.32), (0.05, 0.36)], 28, 'eisen', FE, 0.45, laengs=False).stoff('glanz'); a += reif(0.345, 0.05, 0.02, FED, 0.02, 32)
    a += rohr([(0, 0.3, 0), (0, 4.12, 0)], 0.042, 12, 'eisen', FE, 0.5).stoff('glanz')
    for y in (0.9, 2.4, 3.86): a += dreh([(0.04, y - 0.04), (0.068, y - 0.02), (0.075, y), (0.068, y + 0.02), (0.04, y + 0.04)], 16, 'metall', AU, 1, laengs=False, hart=60).stoff('glanz')
    a += dorn(0.46, 0.17, 0.09, AU, False, 0).t(0, 4.10, 0); a += rohr([(-1.02, 4.0, 0.06), (1.02, 4.0, 0.06)], 0.036, 12, 'eisen', FE, 0.5).stoff('glanz')
    for s in (-1, 1): a += dorn(0.26, 0.11, 0.07, AU, False, 0).r(0, 0, -90 * s).t(s * 1.0, 4.0, 0.06); a += horn([(s * 0.05, 4.05, 0.03), (s * 0.24, 4.30, 0.02), (s * 0.44, 4.36, 0.0), (s * 0.55, 4.54, 0.0)], 0.042, (AUD, AU, AUH), 10, mat='glanz')
    if nah():
        for x in np.linspace(-0.80, 0.80, 7): a += ring_((x, 4.0, 0.06), 0.055, 0.011)
    W, H, y0 = 0.84, 2.62, 3.93
    form = lambda u: 0.42 * np.abs(np.abs(2 * u - 1) * 2 % 2 - 1) if False else 0.40 * (1 - np.abs(np.abs(2 * u - 1) * 2 - 1))
    def fl(off, breit=1.0, lu=0.0, lo=1.0, v0=0.0, v1=1.0):
        def f(u, v): uu = lu + (lo - lu) * u; x = (uu - 0.5) * 2 * W; l = H + form(uu) - 0.0; vv = v0 + (v1 - v0) * v; return np.stack([x, y0 - l * vv, 0.075 + off + 0.040 * np.sin(uu * 21 + 0.6) * (0.25 + vv) + 0.02 * np.sin(uu * 9 + vv * 5)], -1)
        return f
    nu, nv = je(voll=60, pc=32, q=18, pcf=10, qf=10), je(voll=60, pc=22, q=12, pcf=5, qf=5)
    def flach(fn, nu, nv, st, c, b, col=None): u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing='ij'); P = fn(u, v); q = P.reshape(-1, 3); F = gitter(nu + 1, nv + 1); N = normalen(q, F); N = np.where(N[:, 2:] < 0, -N, N); m, _ = feldnetz(q, N, F, st, sk(st, b), np.zeros((len(q), 1))); m = richten(m); m.C = np.clip(m.C * lin(c) * (col(m.P) if col else 1), 0, 1); r = m.kopie(); r.F = r.F[:, ::-1]; r.N = -r.N; r.P = r.P - [0, 0, 0.004]; return m + r
    tuch = flach(fl(0), nu, nv, 'samt', ROT, 0.25, lambda P: (0.72 + 0.5 * np.clip((P[:, 1:2] - 1.2) / 2.8, 0, 1)) * (0.86 + 0.28 * np.sin(P[:, :1] / (2 * W) * 21 + 11)))
    if not fern():
        ein = lambda u0, u1, v0, v1, n, m: flach(fl(0.008, lu=u0, lo=u1, v0=v0, v1=v1), n, m, 'metall', AU, 0.09)
        tuch = tuch + ein(0.015, 0.065, 0.0, 0.955, 2, max(6, nv)) + ein(0.935, 0.985, 0.0, 0.955, 2, max(6, nv)) + ein(0.015, 0.985, 0.925, 0.965, max(12, nu), 1)
        # Wappen: Drachenkopf mit Hörnern in Gold, Glutraute
        def auf(Q, d=0.012, c=AU): m = platte(Q, d, d * 0.4 if voll() else 0, 'metall', c, 1.0, unten=False).stoff('glanz'); u = m.P[:, 0] / (2 * W) + 0.5; v = (y0 - m.P[:, 1]) / (H + form(u)); m.P[:, 2] += 0.085 + 0.040 * np.sin(u * 21 + 0.6) * (0.25 + v) + 0.02 * np.sin(u * 9 + v * 5); return m
        kopf = np.array([(0, 2.10), (0.10, 2.22), (0.13, 2.42), (0.24, 2.60), (0.20, 2.74), (0.42, 2.86), (0.56, 3.10), (0.54, 3.40), (0.42, 3.16), (0.26, 3.00), (0.10, 2.92), (0, 3.06)]); kopf = np.vstack([kopf, (kopf * [-1, 1])[1:-1][::-1]]); fein = np.vstack([np.linspace(kopf[i], kopf[(i + 1) % len(kopf)], je(voll=5, pc=3, q=1) + 1)[:-1] for i in range(len(kopf))]); tuch = tuch + auf(fein)
        for s in (-1, 1): tuch = tuch + auf(np.array([(0.05, 2.62), (0.19, 2.70), (0.13, 2.60)]) * [s, 1], 0.020, '#ff7a1c').stoff('gluehen')
        tuch = tuch + auf(raute2d(0.075, 0.12) + [0, 2.93], 0.022, '#ff9a2c').stoff('gluehen')
        for s in (-1, 1):
            for k in range(3): w = np.radians(-28 - 24 * k); e = np.array([np.cos(w), np.sin(w)]); b = np.array([-e[1], e[0]]); p = np.array([0.12 + 0.02 * k, 2.36 - 0.10 * k]); tuch = tuch + auf(np.array([p + b * 0.035, p - b * 0.035, p + e * (0.42 - 0.07 * k)]) * [s, 1], 0.010, AUD)
        if nah():
            for u in (0.25, 0.75, 0.5): l = H + form(u); x = (u - 0.5) * 2 * W; tuch = tuch + (quaste(0.20, 0.032, AU)).t(x, y0 - l + 0.02, 0.085)
    else:
        ein = lambda u0, u1, v0, v1, n, m: flach(fl(0.012, lu=u0, lo=u1, v0=v0, v1=v1), n, m, 'metall', AU, 0.09); tuch = tuch + ein(0.015, 0.07, 0.0, 0.955, 1, 5) + ein(0.93, 0.985, 0.0, 0.955, 1, 5) + ein(0.015, 0.985, 0.92, 0.965, 10, 1)
        kopf = np.array([(0, 2.10), (0.13, 2.42), (0.24, 2.60), (0.20, 2.74), (0.42, 2.86), (0.56, 3.10), (0.54, 3.40), (0.42, 3.16), (0.26, 3.00), (0.10, 2.92), (0, 3.06)]); w = platte(np.vstack([kopf, (kopf * [-1, 1])[1:-1][::-1]]), 0.012, 0, 'metall', AU, 1.0, unten=False); u = w.P[:, 0] / (2 * W) + 0.5; v = (y0 - w.P[:, 1]) / (H + form(u)); w.P[:, 2] += 0.10 + 0.040 * np.sin(u * 21 + 0.6) * (0.25 + v) + 0.02 * np.sin(u * 9 + v * 5); tuch = tuch + w
    a.tuch(tuch, 0.10, 4, (0, 0.05, 1), y0)


def ring_(p, r, d, c=AU, achse=(1, 0, 0)):
    n = je(voll=18, pc=10, q=6, pcf=4, qf=4); t = np.linspace(0, TAU, n + 1); X = norm(np.cross(achse, [0.1, 1, 0.2])[None])[0]; Y = np.cross(achse, X); return rohr(np.asarray(p) + r * (np.cos(t)[:, None] * X + np.sin(t)[:, None] * Y), d, 7, 'metall', c, 1.0, geschlossen=True).stoff('glanz')


@modell('Kette', 'Schwere Kette', G, stufen=1, ao=0.25, boden=False, note='Handgeschmiedete Kette, 3,7 m lang, jedes siebte Glied vergoldet, mit Haken; pendelt träge.')
def kette1(a):
    m = kette(3.35, 0.44, 0.29, 0.060, FE, 7, 3); A = spline([(0, -3.30, 0), (0, -3.46, 0), (0.12, -3.62, 0), (0.30, -3.60, 0), (0.40, -3.44, 0), (0.42, -3.34, 0)], 5); m = m + rohr(A, lambda t: 0.048 * (1 - 0.75 * t), 10, 'eisen', FE, 0.6).stoff('glanz'); a.teil(m, (0, 0, 0), pendelt(2.6, 2, (0, 0, 1)))


@modell('Kaefig', 'Glutlaterne', G, stufen=1, ao=0.3, boden=False, note='Achteckige Eisenlaterne an der Kette, darin ein schwebender Glutkristall.')
def kaefig(a):
    m = kette(1.25, 0.34, 0.22, 0.045, FE, 4, 5); n8 = 8
    m = m + dreh([(0.0, -1.18), (0.05, -1.20), (0.09, -1.28), (0.05, -1.34)], 16, 'metall', AU, 1, laengs=False).stoff('glanz'); m = m + dreh([(0.04, -1.32), (0.16, -1.40), (0.34, -1.62), (0.47, -1.76), (0.47, -1.82), (0.0, -1.80)], 8, 'eisen', FE, 0.45, laengs=False, hart=20).stoff('glanz')
    for i in range(n8):
        w = (i + 0.0) * 45; x, z = np.cos(np.radians(w)), np.sin(np.radians(w)); m = m + rohr([(x * 0.43, -1.80, z * 0.43), (x * 0.43, -2.72, z * 0.43)], 0.018, 8, 'eisen', FE, 0.6).stoff('glanz'); m = m + dorn(0.22, 0.09, 0.05).r(118, 0, 0).t(0, -1.76, 0.45).r(0, 90 - w, 0)
        if nah(): m = m + kugel(0.032, 10, 'metall', AU, 1).stoff('glanz').t(x * 0.43, -2.26, z * 0.43)
    m = m + dreh([(0.0, -2.96), (0.05, -2.94), (0.10, -2.88), (0.36, -2.82), (0.49, -2.74), (0.49, -2.69), (0.0, -2.70)], 8, 'eisen', FE, 0.45, laengs=False, hart=20).stoff('glanz'); m = m + reif(0.455, 0.035, 0.02, AU, -1.85, 24, False, 'metall') + reif(0.455, 0.035, 0.02, AU, -2.70, 24, False, 'metall')
    for i in range(je(voll=9, pc=6, q=2, pcf=0, qf=0)): w = i * 2.4; m = m + steinchen((0.07, 0.05, 0.06), 30 + i, '#ffffff', stoff='lava', mat='lava', hell=0).t(np.cos(w) * 0.2 * (i / 9) ** 0.5 * 1.3, -2.66, np.sin(w) * 0.26 * (i / 9) ** 0.5)
    m = m + kristall(0.13, 0.56, 7, 'gluehen', '#b45cff').t(0, -2.26, 0) + kristall(0.055, 0.26, 5, 'gluehen', '#e6b8ff').r(12, 0, 14).t(0.13, -2.46, 0.05) + kristall(0.05, 0.22, 5, 'gluehen', '#8a34e8').r(-10, 0, -16).t(-0.12, -2.48, -0.04); a.teil(m, (0, 0, 0), pendelt(5.0, 2, (0, 0, 1))); a.licht.append((0, -2.3, 0))


@modell('Rad', 'Dornenrad', G, stufen=2, ao=0.4, boden=False, note='Mannshohes Schwungrad aus Eisen mit Goldreifen, Glutspeichen und Dornen; dreht sich unter der Kuppel.')
def rad(a):
    n = je(voll=96, pc=48, q=24, pcf=16, qf=14); m = M(); F2 = lambda r0, r1, d: [(r0, -d), (r1 - 0.03, -d), (r1, -d + 0.03), (r1, d - 0.03), (r1 - 0.03, d), (r0, d), (r0, -d)]
    reif3 = lambda r0, r1, d, c, st, g: dreh(F2(r0, r1, d), n / max(S.q, 1e-3), st, c, g, laengs=False, hart=40).stoff('glanz').r(90, 0, 0)
    m = m + reif3(2.18, 2.48, 0.17, FE, 'eisen', 0.45) + reif3(2.12, 2.20, 0.20, AU, 'metall', 1.0) + reif3(2.46, 2.53, 0.20, AU, 'metall', 1.0) + reif3(0.42, 0.60, 0.24, FE, 'eisen', 0.45) + reif3(0.60, 0.65, 0.20, AU, 'metall', 1.0)
    for i in range(12):
        w = i * 30; s = dorn(0.72 if i % 3 == 0 else 0.48, 0.30, 0.20, krumm=0).t(0, 2.44, 0); m = m + s.r(0, 0, w)
        if nah(): m = m + (edelglut(0.17, 0.26, 0.06).t(0, 2.33, 0.175) + edelglut(0.17, 0.26, 0.06).r(0, 180, 0).t(0, 2.33, -0.175)).r(0, 0, w + 15) + nagelreihe([(x, 2.33, 0.172) for x in (-0.24, 0.24)], 0.035).r(0, 0, w + 15)
    for i in range(8):
        w = i * 45; q = np.array([[1, 0], [0.5, 0.75], [-0.5, 0.75], [-1, 0], [-0.5, -0.75], [0.5, -0.75]]); m = m + rohr([(0, 0.55, 0), (0, 0.9, 0), (0, 1.4, 0), (0, 2.2, 0)], lambda t: 0.075 + 0.075 * np.sin(np.pi * np.clip(t, 0, 1)) ** 1.4, 6, 'eisen', FE, 0.5, quer=q, runde=False, zu=False).stoff('glanz').r(0, 0, w)
        if not fern(): m = m + platte(raute2d(0.055, 0.46), 0.02, 0, 'weiss', '#ff7a1c', woelb=0.03, unten=False).stoff('gluehen').t(0, 1.36, 0.098).r(0, 0, w) + platte(raute2d(0.055, 0.46), 0.02, 0, 'weiss', '#ff7a1c', woelb=0.03, unten=False).stoff('gluehen').r(0, 180, 0).t(0, 1.36, -0.098).r(0, 0, w)
    m = m + kugel(0.40, 24, 'lava', None).stoff('lava').s_(1, 1, 0.62)
    for s in (0, 180): m = m + sum((dorn(0.34, 0.16, 0.08, AU, False).r(0, 0, 0).t(0, 0.30, 0.18).r(0, 0, k * 60) for k in range(6)), M()).r(0, s, 0)
    a.teil(m, (0, 0, 0), dreht(-1, (0, 0, 1)))


@modell('Siegel', 'Siegelstein mit Rune', G, stufen=2, ao=0.4, note='Basaltsockel mit Goldreif, zwei gebogene Hörner halten einen schwebenden Runenkristall.')
def siegel(a):
    a += saeule(0.32, 1.10, 8, 3, BAS[1], fugen=False, jit=0.02); a += saeule(0.95, 0.70, 8, 5, BAS[0], fugen=False, jit=0.02, y0=0.30, fuss=0.10); a += reif(0.735, 0.13, 0.03, FE, 0.42, 40) + reif(0.72, 0.13, 0.03, FE, 1.06, 40); a += dreh([(0.62, 1.24), (0.62, 1.32), (0.55, 1.36), (0, 1.36)], 32, 'metall', AU, 1.0, laengs=False).stoff('glanz')
    for i in range(je(voll=8, pc=8, q=4, pcf=0, qf=0)): a += edelglut(0.13, 0.26, 0.04).t(0, 0.80, 0.675).r(0, i * 360 / je(voll=8, pc=8, q=4, pcf=1, qf=1), 0)
    for s in (-1, 1): a += horn([(s * 0.55, 1.16, 0), (s * 0.98, 1.40, 0), (s * 1.18, 1.95, 0), (s * 1.12, 2.55, 0), (s * 0.86, 3.12, 0.05)], 0.21, HORN, 16); a += dreh([(0.19, -0.05), (0.245, -0.03), (0.255, 0.02), (0.20, 0.06)], 20, 'metall', AU, 1, laengs=False).stoff('glanz').r(0, 0, -s * 62).t(s * 0.76, 1.26, 0)
    k = kristall(0.24, 0.98, 8, 'gluehen', '#b45cff') + kristall(0.255, 0.50, 8, 'gluehen', '#e6b8ff').s_(1, 0.42, 1); a.teil(k.t(0, 2.38, 0), (0, 2.38, 0), Motion('starr', spin=2, axis=(0, 1, 0), bob=0.07, bob_c=3))
    m = ring_((0, 2.38, 0), 0.62, 0.026, AU, (0, 0, 1))
    for i in range(8): m = m + dorn(0.13, 0.07, 0.04, AU, False, 0).t(0, 0.62, 0).r(0, 0, i * 45).t(0, 2.38, 0)
    a.teil(m, (0, 2.38, 0), dreht(-1, (0, 0, 1)))
    m2 = ring_((0, 2.38, 0), 0.47, 0.018, FEH, (1, 0, 0)); a.teil(m2, (0, 2.38, 0), dreht(2, (0.3, 1, 0)))
    if nah(): funken(a, 0, 1.45, 0, 1.6, 5, 0.012, 0.35, 11, 3)


@modell('Turm', 'Leuchtturm der Glut', G, stufen=2, ao=1.0, note='Fünfzehn Meter hoher Turm im Lavasee: Säulenbündel, eiserne Rippen mit Glutfugen, Krone aus Klauen um ein loderndes Feuer.')
def turm(a):
    for i in range(8): w = i * TAU / 8; a += saeule(9.2 - (i % 2) * 1.3, 0.86, 6, 200 + i, BAS[i % 4], kipp=0.0, fuss=0.25, fein=0.6).r(0, 0, 4.6).t(-1.95, 0, 0).r(0, -np.degrees(w), 0)
    a += dreh([(1.62, 0), (1.30, 5.0), (1.15, 9.4)], 24, 'lava', None, skal=sk('lava', 1.3)).stoff('lava')
    for i in range(8): w = i * 45 + 22.5; q = rohr(spline([(1.95, 0.2, 0), (1.70, 4.0, 0), (1.52, 8.0, 0), (1.72, 9.9, 0), (2.02, 10.8, 0)], 4), lambda t: 0.16 - 0.03 * t, 4, 'eisen', FE, 0.5, quer=np.array([[1, 0.5], [-1, 0.5], [-1, -0.5], [1, -0.5]]) * 1.0, runde=False).stoff('glanz'); a += q.r(0, w, 0)
    for y, r in ((3.2, 1.86), (6.4, 1.70), (8.9, 1.62)): a += reif(r, 0.34, 0.09, FE, y, 48)
    a += dreh([(1.35, 9.2), (1.75, 9.6), (1.95, 10.2), (1.95, 10.75), (2.25, 11.05), (2.25, 11.35), (1.85, 11.40), (1.70, 11.15), (0, 11.05)], 32, 'eisen', FE, 0.45, laengs=False, hart=25).stoff('glanz'); a += reif(1.94, 0.36, 0.09, FED, 10.25, 48) + reif(2.24, 0.12, 0.05, AU, 11.10, 48, False, 'metall')
    for i in range(8): a += dorn(3.4 if i % 2 == 0 else 2.2, 0.62, 0.34, krumm=-0.12).r(17, 0, 0).t(0, 11.0, 2.06).r(0, i * 45, 0)
    if not fern():
        for i in range(8): a += (edelglut(0.36, 0.56, 0.12).t(0, 10.43, 2.03)).r(0, i * 45 + 22.5, 0) + (edelglut(0.26, 0.40, 0.09).t(0, 6.57, 1.79)).r(0, i * 45, 0)
        for i in range(je(voll=20, pc=10, q=5)): w = i * 2.4; d = 1.35 * ((i + 0.5) / 20) ** 0.5; a += steinchen((0.30, 0.22, 0.28), 60 + i, '#ffffff', stoff='lava', mat='lava', hell=0).t(np.cos(w) * d, 11.28, np.sin(w) * d)
    feuer(a, 0, 11.2, 0, 3.9, 0.95, 5, 11, takt=9)


# ---------------------------------------------------------------- Dämme und Plattform
@modell('Pfosten', 'Dammpfosten', G, ersetzt=None, stufen=1, ao=0.35, note='Geländerpfosten der Dämme: Basaltstumpf, Eisenkappe, Glutstein, Dorn.')
def pfosten(a):
    a += saeule(0.62, 0.17, 6, 8, BAS[2], fugen=False, jit=0.03, y0=-0.15, fuss=0.15); a += reif(0.172, 0.10, 0.022, FE, 0.36, 24); a += dreh([(0.19, 0.46), (0.215, 0.50), (0.20, 0.58), (0.12, 0.66), (0.07, 0.74)], 6 / max(S.q, 0.01) if False else 20, 'eisen', FE, 0.5, laengs=False, hart=30).stoff('glanz')
    for i in range(3): a += edelglut(0.075, 0.12, 0.03).t(0, 0.545, 0.195).r(0, i * 120 + 90, 0) if nah() or i == 0 else M()
    a += dorn(0.42, 0.13, 0.13, krumm=0).t(0, 0.70, 0)
@modell('Gelaender', 'Kettengeländer', G, ersetzt=None, stufen=1, ao=0.2, boden=False, note='Durchhängende Kette zwischen zwei Pfosten, 1,8 m weit.')
def gelaender(a):
    L = 1.8; n = 13; x = np.linspace(-L / 2 + 0.05, L / 2 - 0.05, 60); y = 0.50 + 0.26 * ((2 * x / L) ** 2 - 1); s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]; m = M()
    if fern(): a += rohr(np.stack([x, y, 0 * x], 1)[::12], 0.022, 4, 'eisen', FE, 0.5).stoff('glanz'); return
    for i in range(n): t = (i + 0.5) / n * s[-1]; px, py = np.interp(t, s, x), np.interp(t, s, y); w = np.degrees(np.arctan2(np.interp(t + 0.02, s, y) - np.interp(t - 0.02, s, y), np.interp(t + 0.02, s, x) - np.interp(t - 0.02, s, x))); m = m + glied(0.185, 0.115, 0.026, AU if i == n // 2 else FE, 8).r(0, 90 if i % 2 else 0, 0).r(0, 0, w - 90).t(px, py, 0)
    a.teil(m, (0, 0.5, 0), pendelt(2.4, 3, (1, 0, 0)))


@modell('Ringstueck', 'Runenring im Boden', G, ersetzt=None, stufen=1, ao=0.05, note='Zwölftel des Eisenrings im Plattformboden (r 21,6), Goldränder und glühende Runen, bodengleich eingelassen.')
def ringstueck(a):
    R, B, W = 21.6, 0.50, np.radians(30); n = je(voll=60, pc=20, q=8, pcf=3, qf=3)
    def bogenband(r0, r1, y, st, c, g, mat, b, nn=n, w0=0.0, w1=1.0): t = np.linspace(w0, w1, nn + 1) * W - W / 2; P = np.stack([np.stack([np.sin(t) * r, np.full(nn + 1, y), np.cos(t) * r], 1) for r in (r0, r1)]).reshape(-1, 3); U = bahnuv(st, np.r_[t, t] * R, np.r_[np.zeros(nn + 1), np.ones(nn + 1)], b); return richten(M(P, np.tile([0, 1.0, 0], (len(P), 1)), U, np.tile(lin(c), (len(P), 1)), np.full(len(P), g), gitter(2, nn + 1)).stoff(mat))
    a += bogenband(R - B, R + B, 0.012, 'eisen', FE, 0.25, 'glanz', 0.5)
    for r in (R - B, R + B): a += bogenband(r - 0.05, r + 0.05, 0.022, 'metall', AU, 0.9, 'glanz', 0.05)
    if fern(): return
    nh = S.art in ('voll', 'pc', 'q'); fl = lambda m: richten(m.r(-90, 0, 0))
    for s in (-1, 1):   # feine Innenlinie mit vertiefter dunkler Kehle daneben
        if nh: a += bogenband(R + s * 0.385 - 0.012, R + s * 0.385 + 0.012, 0.0205, 'metall', AUH, 0.8, 'glanz', 0.03) + bogenband(R + s * 0.42 - 0.028, R + s * 0.42 + 0.028, 0.0165, 'eisen', '#151217', 0.1, 'glanz', 0.06)
    def raute(b, h, y, c, mat, st='metall'): X = np.array([(0, -h), (b, 0), (0, h), (-b, 0)], float); m = M(np.c_[X, np.zeros(4)], np.tile([0, 0, 1.0], (4, 1)), uv(st, X[:, 0], X[:, 1]), np.tile(lin(c), (4, 1)), np.full(4, 0.9), np.array([[0, 1, 2], [0, 2, 3]])).stoff(mat); return fl(m).t(0, y, 0)
    def kegel(b, h, y0, y1, c): X = np.array([(0, 0, y1), (0, -h, y0), (b, 0, y0), (0, h, y0), (-b, 0, y0)], float); T = X[np.array([[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 1]])].reshape(-1, 3); N = np.repeat(np.cross(T[1::3] - T[::3], T[2::3] - T[::3]), 3, 0); N /= np.linalg.norm(N, axis=1, keepdims=True); return fl(M(T, N, uv('metall', T[:, 0], T[:, 1]), np.tile(lin(c), (12, 1)), np.full(12, 0.9), np.arange(12).reshape(-1, 3)).stoff('glanz'))
    knopf = dreh([(0.034, 0), (0.030, 0.012), (0.016, 0.020), (0, 0.022)], je(voll=14, pc=10, q=7) / max(S.q, 1e-6), 'metall', AU) if S.art != 'voll' else dreh(spline([(0.034, 0), (0.030, 0.012), (0.016, 0.020), (0, 0.022)], 3), 16, 'metall', AU)
    for i in range(6):
        w = (i + 0.5) / 6 * 30 - 15; Z = [np.array(z, float) for z in RUNEN[(i * 5) % len(RUNEN)]]; X = M()
        for z in Z: X = X + (richten(_strich(z * [0.20, 0.26], 0.085, '#5a1406').t(0, 0, 0).r(-90, 0, 0).t(0, 0.0195, R)) if nh else M()) + richten(_strich(z * [0.20, 0.26], 0.036).r(-90, 0, 0).t(0, 0.026, R))   # Glutrinne: dunkelroter Grund, heller Kern
        a += X.r(0, w, 0)
        if nh:   # zwischen den Runen: Goldraute mit Glutkern, beidseits ein runder Nagel
            v = i / 6 * 30 - 15; D = raute(0.105, 0.185, 0.021, AUD, 'glanz') + kegel(0.085, 0.155, 0.0, 0.0065, AU).t(0, 0.022, 0) + raute(0.040, 0.075, 0.0292, '#ff8a28', 'gluehen', 'weiss')
            for s in (-1, 1): D = D + knopf.stoff('glanz').t(0, 0.018, s * 0.285)
            a += D.t(0, 0, R).r(0, v, 0)
RUNEN = [[[(-0.6, -1), (-0.6, 1), (0.6, 0.3), (-0.6, -0.2)]], [[(0, -1), (0, 1)], [(-0.8, 0.5), (0, 1), (0.8, 0.5)], [(-0.6, -0.3), (0, 0.1), (0.6, -0.3)]], [[(-0.7, 1), (0.7, -1)], [(0.7, 1), (-0.7, -1)], [(-0.7, 1), (-0.7, -1)]], [[(-0.6, -1), (0, 1), (0.6, -1)], [(-0.35, -0.2), (0.35, -0.2)]], [[(0.6, 1), (-0.5, 0.4), (0.6, -0.2), (-0.5, -1)]], [[(0, 1), (0.7, 0), (0, -1), (-0.7, 0), (0, 1)], [(0, 0.4), (0, -0.4)]], [[(-0.6, -1), (-0.6, 1)], [(-0.6, 0.6), (0.6, 0)], [(0.6, 1), (0.6, -1)]]]
def _strich(P, b, c='#ff8a28'):
    """Runenstrich als leuchtendes Band in der xy-Ebene."""
    P = np.asarray(P, float); o = M()
    for p, q in zip(P[:-1], P[1:]): d = (q - p) / np.linalg.norm(q - p); n = np.array([-d[1], d[0]]) * b / 2; p, q = p - d * b * 0.35, q + d * b * 0.35; X = np.array([p + n, p - n, q - n, q + n]); o = o + M(np.c_[X, np.zeros(4)], np.tile([0, 0, 1.0], (4, 1)), uv('weiss', X[:, 0], X[:, 1]), np.tile(lin(c), (4, 1)), None, np.array([[0, 1, 2], [0, 2, 3]])).stoff('gluehen')
    return o


# ---------------------------------------------------------------- Waffen und Schmiede
def _schild(gr=1.0):
    H = np.array([(0, 0), (0.24, 0.16), (0.42, 0.42), (0.50, 0.78), (0.49, 1.06), (0.26, 1.10), (0, 1.16)]); H = np.vstack([H, (H * [-1, 1])[1:-1][::-1]]); fein = spline(np.c_[np.vstack([H, H[:1]]), np.zeros(len(H) + 1)], 4, (0, 4, 6, 8))[:-1, :2]; o = M()
    def w(m, k=0.55): m = m.kopie(); m.P[:, 2] += 0.16 * (1 - (m.P[:, 0] / 0.5) ** 2) - 0.05 * ((m.P[:, 1] - 0.6) / 0.6) ** 2; return m
    def feld(s, z, st, c, g, mat='glanz', b=0.12, nu=je(voll=34, pc=12, q=6), nv=je(voll=34, pc=10, q=5)):
        m0 = fein.mean(0); Q = m0 + (fein - m0) * s; n = len(Q); k = je(voll=10, pc=4, q=2); rr = np.linspace(0, 1, k + 1); P = (m0 + (Q[None] - m0) * rr[:, None, None]); P = np.concatenate([P, P[:, :1]], 1); q = np.c_[P.reshape(-1, 2), np.full(P.shape[0] * P.shape[1], z)]; F = gitter(k + 1, n + 1); mm, _ = feldnetz(q, np.tile([0, 0, 1.0], (len(q), 1)), F, st, sk(st, b), np.zeros((len(q), 1))); mm.C = mm.C * lin(c); mm.G = np.full(len(mm.P), g); mm = w(richten(mm)); mm.N = normalen(mm.P, mm.F); return mm.stoff(mat)
    o = o + feld(1.0, 0.0, 'eisen', FE, 0.4) + feld(0.80, 0.014, 'samt', ROT, 0.0, 'atlas', 0.2)
    A = np.vstack([fein, fein[:1]]); o = o + w(rohr(np.c_[A, np.full(len(A), 0.0)], 0.030, 10, 'metall', AU, 1.0, geschlossen=True).stoff('glanz')); m0 = fein.mean(0); B = m0 + (A - m0) * 0.80; o = o + w(rohr(np.c_[B, np.full(len(B), 0.016)], 0.013, 8, 'metall', AU, 1.0, geschlossen=True).stoff('glanz'))
    if nah():
        i = np.linspace(0, len(fein) - 1, je(voll=20, pc=14, q=7)).astype(int); C = m0 + (fein[i] - m0) * 0.90; o = o + w(nagelreihe([(x, y, 0.012) for x, y in C], 0.019))
    r = o.kopie(); r = M(r.P - [0, 0, 0.02], -r.N, r.U, r.C * 0.6, r.G, r.F[:, ::-1], r.K); r.F = r.F[: len(r.F)]; return o + feld(0.99, -0.02, 'eiche', '#8a6a5a', 0, 'atlas', 0.18).biege(lambda P: P) * 0 if False else o


M.__mul__ = lambda s, k: M() if k == 0 else s


@modell('Schild', 'Drachenschild', G, stufen=0, ao=0.25, wand=True, note='Gewölbter Eisenschild mit rotem Samtfeld, Goldrand und kleinem Drachenkopf als Buckel.')
def schild(a):
    a += _schild(); a += drachenkopf('kopf', 0.42, FE, FEH, tris=dict(voll=14000, pc=2600, q=700), vox=0.015, b=0.30, relief=True).s_(0.30).r(-8, 0, 0).t(0, 0.66, 0.24)


@modell('Helm', 'Gehörnter Helm', G, stufen=0, ao=0.25, note='Schwarzer Eisenhelm mit Goldbraue, Nasenschutz, Wangenplatten und zwei gewundenen Hörnern.')
def helm(a):
    n = 36; a += dreh(spline([(0.285, 0.12), (0.30, 0.26), (0.285, 0.40), (0.22, 0.53), (0.12, 0.60), (0, 0.625)], 5), n, 'eisen', FE, 0.5, laengs=False, mod=lambda th, y: 1 + 0.05 * np.cos(th * 2 + np.pi)).stoff('glanz').s_(0.94, 1, 1.08); a += dreh([(0.262, 0.40), (0.268, 0.26), (0.262, 0.12)], n, 'leder', '#2a1a18', hohl=True).s_(0.94, 1, 1.08)
    a += reif(0.292, 0.055, 0.018, AU, 0.30, n, False, 'metall', 1.08).s_(0.945, 1, 1)
    grat = rohr(spline([(0, 0.27, 0.335), (0, 0.43, 0.315), (0, 0.58, 0.18), (0, 0.645, 0), (0, 0.56, -0.20), (0, 0.38, -0.31)], 5), 0.022, 8, 'metall', AU, 1).stoff('glanz'); a += grat
    a += platte([(-0.03, 0.30), (0.03, 0.30), (0.042, 0.08), (0, 0.03), (-0.042, 0.08)], 0.022, 0.006, 'eisen', FEH, 0.6).stoff('glanz').t(0, 0, 0.315)
    for s in (-1, 1):
        a += flaeche(lambda u, v: np.stack([s * (0.283 - 0.05 * u - 0.03 * v) * np.cos((u - 0.1) * 1.15), 0.29 - 0.29 * v * (1 - 0.25 * u), 0.05 + 0.30 * np.sin((u - 0.1) * 1.15) + 0.0 * v], -1), 10, 10, 'eisen', FE, 0.5, dick=0.018, skal=0.6).stoff('glanz'); a += horn([(s * 0.26, 0.40, 0), (s * 0.40, 0.46, 0.0), (s * 0.50, 0.60, 0.05), (s * 0.44, 0.78, 0.12), (s * 0.34, 0.86, 0.2)], 0.062, HORN, 14); a += dreh([(0.060, -0.03), (0.078, -0.015), (0.080, 0.015), (0.060, 0.03)], 18, 'metall', AU, 1, laengs=False).stoff('glanz').r(0, 0, -s * 68).t(s * 0.285, 0.408, 0)
        if nah(): a += nagelreihe([(s * (0.27 - 0.02 * k), 0.24 - 0.05 * k, 0.10) for k in range(3)], 0.010, dreh_=(0, s * 70, 0))
    a += edelglut(0.075, 0.12, 0.03).r(-12, 0, 0).t(0, 0.40, 0.335)


@modell('Klinge', 'Schwert im Stein', G, stufen=0, ao=0.3, note='Breitschwert mit glühender Hohlkehle steckt in gespaltenem Basalt; Drachenflügel als Parierstange.')
def klinge(a):
    for i, (x, z, s, h) in enumerate(((-0.16, 0.05, 0.24, 0.20), (0.17, -0.04, 0.23, 0.16), (0.02, 0.26, 0.20, 0.11), (-0.03, -0.26, 0.21, 0.13), (0.32, 0.20, 0.13, 0.08), (-0.34, -0.14, 0.14, 0.09))): a += saeule(h, s, 6, 300 + i, fugen=False).r(4 * (-1) ** i, 0, 5 * (-1) ** (i // 2)).t(x, -0.02, z)
    m = je(voll=24, pc=8, q=4); y = np.linspace(0.08, 0.98, m + 1); w = 0.074 - 0.016 * (1 - (y - 0.08) / 0.9) ** 3; k = np.array([[1, 0], [0.30, 0.17], [0.16, 0.10], [-0.16, 0.10], [-0.30, 0.17], [-1, 0], [-0.30, -0.17], [-0.16, -0.10], [0.16, -0.10], [0.30, -0.17]]); a += rohr(np.stack([0 * y, y, 0 * y], 1), lambda t: 0.066 + 0.012 * t, 8, 'metall', '#aab0bc', 0.9, quer=k, runde=False, up=(0, 0, 1)).stoff('glanz').r(0, 0, 0)
    for s in (0, 180): a += glutader([(0, yy, 0.0085) for yy in np.linspace(0.14, 0.95, je(voll=16, pc=8, q=4))], 0.032, (0, 0, 1), 0.002).r(0, s, 0)
    for s in (-1, 1): a += horn([(s * 0.03, 1.00, 0), (s * 0.16, 1.01, 0), (s * 0.27, 1.06, 0), (s * 0.36, 1.18, 0)], 0.036, (AUD, AU, AUH), 12, mat='glanz'); a += horn([(s * 0.05, 0.99, 0), (s * 0.15, 0.94, 0), (s * 0.21, 0.86, 0)], 0.020, (AUD, AU, AUH), 8, mat='glanz')
    a += edelglut(0.10, 0.15, 0.04).t(0, 1.01, 0.032) + edelglut(0.10, 0.15, 0.04).r(0, 180, 0).t(0, 1.01, -0.032); a += rohr([(0, 1.03, 0), (0, 1.40, 0)], 0.024, 12, 'leder', '#5a2018').t(0, 0, 0)
    if nah():
        t = np.linspace(0, 1, je(voll=90, pc=40, q=16)); a += rohr(np.stack([0.026 * np.cos(t * 44), 1.06 + 0.31 * t, 0.026 * np.sin(t * 44)], 1), 0.0042, 6, 'metall', AU, 1).stoff('glanz')
    a += dreh(spline([(0, 1.39), (0.035, 1.40), (0.052, 1.45), (0.035, 1.50), (0, 1.52)], 4), 14, 'metall', AU, 1).stoff('glanz'); a += dorn(0.09, 0.045, 0.045, AU, False, 0).t(0, 1.50, 0)


@modell('Hammer', 'Schmiedehammer', G, stufen=0, ao=0.25, note='Kriegshammer mit Glutstein; der Kopf hat blanke Schlagflächen und Goldbeschläge.')
def hammer(a):
    a += quader(0.84, 0.36, 0.36, 'eisen', 0.045, c=FE, g=0.4, kante=0.8, skal=0.25).stoff('glanz').t(0, 0.20, 0)
    for s in (-1, 1): a += quader(0.09, 0.42, 0.42, 'metall', 0.02, c=AU, g=1.0, skal=0.18).stoff('glanz').t(s * 0.27, 0.20, 0); a += quader(0.08, 0.30, 0.30, 'metall', 0.03, c='#b8bcc8', g=0.9, skal=0.2).stoff('glanz').t(s * 0.45, 0.20, 0); a += dorn(0.13, 0.12, 0.09, AU, False, 0).t(s * 0.27, 0.40, 0) + (nagelreihe([(s * 0.27, 0.20 + q * 0.14, 0.212) for q in (-1, 1)], 0.018, AUH) if nah() else M())
    a += edelglut(0.20, 0.26, 0.05).t(0, 0.20, 0.182) + edelglut(0.20, 0.26, 0.05).r(0, 180, 0).t(0, 0.20, -0.182); a += rohr([(0, 0.36, 0), (0, 1.26, 0)], 0.040, 14, 'eiche', '#7a5a50'); a += dreh([(0.04, 0.36), (0.075, 0.38), (0.075, 0.44), (0.045, 0.48)], 20, 'metall', AU, 1, laengs=False).stoff('glanz')
    if nah():
        t = np.linspace(0, 1, je(voll=130, pc=56, q=20)); a += rohr(np.stack([0.043 * np.cos(t * 50), 0.72 + 0.44 * t, 0.043 * np.sin(t * 50)], 1), 0.011, 6, 'leder', '#7a2018')
    a += dreh(spline([(0.04, 1.22), (0.065, 1.24), (0.070, 1.29), (0.03, 1.33), (0, 1.34)], 4), 18, 'metall', AU, 1).stoff('glanz')


@modell('Amboss', 'Amboss', G, stufen=0, ao=0.35, note='Schwerer Amboss mit blanker Bahn, Horn und Goldbändern auf einem Basaltstumpf; ein glühender Rohling liegt auf.')
def amboss(a):
    a += saeule(0.36, 0.52, 8, 6, BAS[1], fugen=False, jit=0.03); a += reif(0.525, 0.08, 0.025, FE, 0.18, 32)
    f = lambda w, d: np.array([[w, d], [-w, d], [-w, -d], [w, -d]]); ys = [0.36, 0.42, 0.50, 0.58, 0.66, 0.70]; ws = [0.40, 0.37, 0.24, 0.22, 0.36, 0.46]; ds = [0.27, 0.25, 0.15, 0.14, 0.20, 0.22]; m = M(); st = je(voll=4, pc=2, q=1); Y = np.concatenate([np.linspace(p, q, st + 1)[:-1] for p, q in zip(ys[:-1], ys[1:])] + [[ys[-1]]]); Wx, Dz = np.interp(Y, ys, ws), np.interp(Y, ys, ds)
    ec = lambda w, d: np.array([(w - 0.03, d), (-w + 0.03, d), (-w, d - 0.03), (-w, -d + 0.03), (-w + 0.03, -d), (w - 0.03, -d), (w, -d + 0.03), (w, d - 0.03)]); P = np.stack([np.c_[ec(w, d)[:, 0], np.full(8, y), ec(w, d)[:, 1]] for w, d, y in zip(Wx, Dz, Y)]); P = np.concatenate([P, P[:, :1]], 1); q = P.reshape(-1, 3); F = gitter(len(Y), 9); m, _ = feldnetz(q, normalen(q, F), F, 'eisen', sk('eisen', 0.2), np.zeros((len(q), 1))); m = hart(m); ce = m.P - [0, 0.5, 0]; 
    if np.einsum('ij,ij->', m.N, ce) < 0: m.F = m.F[:, ::-1]; m.N = -m.N
    a += m.f(FE, 0.45).stoff('glanz'); a += quader(1.02, 0.14, 0.44, 'eisen', 0.018, c=FE, g=0.5, kante=0.7, skal=0.3).stoff('glanz').t(0, 0.77, 0); a += quader(0.98, 0.02, 0.40, 'metall', 0.006, c='#c4c8d2', g=1.0, skal=0.12).stoff('glanz').t(0, 0.845, 0)
    a += rohr(spline([(0.50, 0.755, 0), (0.72, 0.765, 0), (0.95, 0.80, 0), (1.14, 0.85, 0)], 5), lambda t: 0.105 * (1 - t) ** 0.55 + 0.006, 18, 'metall', '#a8acb8', 0.9).stoff('glanz'); a += quader(0.26, 0.10, 0.30, 'eisen', 0.015, c=FE, g=0.5, skal=0.4).stoff('glanz').t(-0.62, 0.785, 0)
    for x in (-0.30, 0.30): a += quader(0.07, 0.17, 0.47, 'metall', 0.01, c=AU, g=1.0, skal=0.2).stoff('glanz').t(x, 0.765, 0)
    a += edelglut(0.13, 0.12, 0.03).t(0, 0.765, 0.224); b = platte([(-0.34, -0.035), (0.20, -0.045), (0.34, 0), (0.20, 0.045), (-0.34, 0.035)], 0.022, 0.006, 'ader', None).stoff('lava').r(-90, 0, 0).r(0, 24, 0).t(0.02, 0.856, 0.02); a += b


@modell('Altar', 'Drachenaltar', G, stufen=1, ao=0.5, note='Opfertisch der Schmiede: Basaltblock mit Eisenrahmen und Drachenmaske, Kerzen auf der Platte.')
def altar(a):
    a += quader(2.50, 0.20, 1.24, 'stein', 0.03, c=BAS[1], kante=0.6, skal=0.25).t(0, 0.10, 0); a += quader(2.10, 0.86, 0.90, 'basalt', 0.02, c=BAS[1], kante=0.5, skal=0.22).t(0, 0.62, 0); a += quader(2.54, 0.17, 1.26, 'stein', 0.035, c=BAS[2], kante=0.7, skal=0.25).t(0, 1.135, 0)
    a += schiene(2.58, 0.05, 1.30, FE).t(0, 1.035, 0) + schiene(2.54, 0.04, 1.28, AU, 'metall').t(0, 0.215, 0)
    for x in (-1.06, 1.06):
        for z in (-0.46, 0.46): a += rohr([(x, 0.2, z), (x, 1.02, z)], 0.075, 6, 'eisen', FE, 0.5, quer=np.array([[1, 1], [-1, 1], [-1, -1], [1, -1]]) * 0.9, runde=False).stoff('glanz'); a += klaue(0.10).r(0, 90 * np.sign(x), 0).t(x, 0.20, z) if nah() else M(); a += dorn(0.18, 0.10, 0.07, AU, False).t(x * 1.10, 1.22, z * 1.15)
    for x in (-0.68, 0.68): a += platte(raute2d(0.24, 0.34), 0.04, 0.01, 'eisen', FED, 0.4).stoff('glanz').t(x, 0.62, 0.44) + edelglut(0.24, 0.36, 0.07).t(x, 0.62, 0.482)
    a += drachenkopf('kopf', 0.42, FE, FEH, tris=dict(voll=20000, pc=3600, q=900, pcf=260, qf=200), vox=0.015, b=0.26, relief=True).s_(0.52).t(0, 0.66, 0.50)
    if nah():
        for x, z, h, sd in ((-1.02, 0.12, 0.26, 1), (-0.90, -0.12, 0.17, 2), (-1.08, -0.20, 0.12, 3), (1.02, 0.02, 0.24, 4), (0.90, 0.24, 0.14, 5), (1.10, -0.22, 0.19, 6)): kerze(a, x, 1.22, z, h, 0.034, '#f0dcc0', 0.13, sd)


@modell('Kelch', 'Glutkelch', G, stufen=0, ao=0.18, note='Goldkelch mit Drachenhenkeln, gefüllt mit flüssiger Lava; Funken steigen auf.')
def kelch(a):
    a += dreh(spline([(0, 0), (0.23, 0.0), (0.24, 0.035), (0.13, 0.075), (0.055, 0.14), (0.045, 0.22), (0.085, 0.26), (0.05, 0.30), (0.17, 0.36), (0.27, 0.47), (0.295, 0.60), (0.31, 0.62), (0.29, 0.635), (0.265, 0.60), (0.24, 0.52)], 4, (1, 2, 10, 11, 12, 13)), 40, 'metall', AU, 1.0, laengs=False).stoff('glanz'); a += lavaspiegel(0.262, 20, 0.008, 3, 0.575, b=0.55)
    a += reif(0.262, 0.05, 0.02, FE, 0.44, 36); 
    for i in range(je(voll=8, pc=8, q=4)): a += edelglut(0.045, 0.06, 0.02).t(0, 0.465, 0.284).r(0, i * 45, 0)
    for s in (-1, 1): a += horn([(s * 0.275, 0.575, 0), (s * 0.40, 0.61, 0), (s * 0.455, 0.50, 0), (s * 0.37, 0.385, 0), (s * 0.215, 0.415, 0)], 0.026, (AU, AUH, AU), 10, mat='glanz', spitze=0.45)
    funken(a, 0, 0.60, 0, 0.55, 5, 0.008, 0.14, 4, 4)

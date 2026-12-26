"""Garten, Fest und Spiel: Spielplatz, Rosenpavillon, Maibaum, Hühnerstall, Gemüsebeet, Vogeltränke, Lampionmasten, Wegweiser, Zaun mit Rosen."""
from kern import *
from kern import _brocken, _brett
from m_baumbauten import _gelaender, farnwedel, _teppich, _ringscheibe, _treppe
from m_markt import _platten, _stumpf, kuerbis_, eimer, topf, giesskanne, markise
from m_natur import rose_, _moosig, riesenpilz


@modell('Spielplatz', 'Dorfspielplatz', G, stufen=2, ao=.6, note='Rutschenturm mit Zipfeldach, zwei schwingende Schaukeln, Wippe, drehendes Karussell mit Tieren, Sandkasten mit Burg, Wimpel. Fläche 9 × 7 m; Turmplattform 1,5 m begehbar, übriges Spielgerät bewegt sich von selbst')
def spielplatz(a):
    g = rng(11000)
    # Turm mit Rutsche (links)
    tx, tz, Y, b = -2.7, -1.6, 1.50, .85
    for sx in (-1, 1):
        for sz in (-1, 1): a += holz((tx + sx * b, 0, tz + sz * b), (tx + sx * b, Y + 1.75, tz + sz * b), .13, .13, MITTEL)
    a += dielen(2 * b + .1, 2 * b + .1, 7, Y, seed=11001).t(tx, 0, tz); _gelaender(a, [(tx - b, Y, tz + b), (tx - b, Y, tz - b), (tx + b, Y, tz - b)], .72, abst=.9)
    kd = _stumpf(b + .28, b + .28, 0, .04, .04, 1.55, 'ziegel', ROT) if False else kegeldach(b + .62, 1.6, Y + 1.70, [ROT, CREME, '#ff9a70', CREME], 11002, 8, .92, 0, 5, .55); a += kd.t(tx, 0, tz)
    if nah():
        for sx in (-1, 1): a += holz((tx + sx * b, Y + 1.68, tz - b), (tx + sx * b, Y + 1.68, tz + b), .09, .09, DUNKEL) + holz((tx - b, Y + 1.68, tz + sx * b), (tx + b, Y + 1.68, tz + sx * b), .09, .09, DUNKEL)
    # Leiter vorn, Rutsche nach +x
    for s in (-.24, .24): a += holz((tx + s, 0, tz + b + .42), (tx + s, Y + .65, tz + b + .02), .06, .06, HELL, n=(1, 0, 0))
    a += sum((rohr([(tx - .26, y, tz + b + .42 - .40 * y / 2.15), (tx + .26, y, tz + b + .42 - .40 * y / 2.15)], .026, 6, 'eiche', MITTEL) for y in np.linspace(.25, Y - .02, je(voll=6, pc=6, q=5, pcf=3, qf=2))), M())
    n = je(voll=26, pc=15, q=8, pcf=4, qf=3); T = np.linspace(0, 1, n + 1); X = tx + b + 2.75 * T; H = .22 + (Y - .20) * (1 - T) ** 1.15 * (1 - .25 * np.sin(np.pi * T)) + .02; pr = [(-.36, .20), (-.32, .22), (-.29, .02), (0, 0), (.29, .02), (.32, .22), (.36, .20)]; k = len(pr); P = np.array([[x, h + v, tz + u] for x, h in zip(X, H) for u, v in pr]); i = (np.arange(n)[:, None] * k + np.arange(k - 1)[None]).ravel(); F = np.r_[np.stack([i, i + 1, i + k + 1], 1), np.stack([i, i + k + 1, i + k], 1)]; N = normalen(P, F); F, N = (F[:, ::-1], -N) if N[3, 1] < 0 else (F, N); C = np.tile(lin('#ffc848'), (len(P), 1)); C[np.arange(len(P)) % k < 2] = lin(ROT); C[np.arange(len(P)) % k > k - 3] = lin(ROT); a += beide(M(P, N, uv('metall', P[:, 0], np.tile([p[0] for p in pr], n + 1) + .4, 0, .3), C, None, F), .8)
    for x, h in ((tx + b + 1.2, .80), (tx + b + 2.35, .28)): a += sum((holz((x, 0, tz + s * .30), (x, h, tz + s * .30), .08, .08, MITTEL) for s in (-1, 1)), M())
    # Schaukeln
    sx0, sz0, sb = 2.35, -1.9, 1.45
    for s in (-1, 1): a += holz((sx0 + s * sb, 0, sz0 - .85), (sx0 + s * (sb - .12), 2.45, sz0), .11, .11, MITTEL, n=(1, 0, 0)) + holz((sx0 + s * sb, 0, sz0 + .85), (sx0 + s * (sb - .12), 2.45, sz0), .11, .11, MITTEL, n=(1, 0, 0)) + holz((sx0 + s * (sb - .03), .85, sz0 - .55), (sx0 + s * (sb - .03), .85, sz0 + .55), .07, .06, HELL, n=(1, 0, 0))
    a += holz((sx0 - sb - .05, 2.47, sz0), (sx0 + sb + .05, 2.47, sz0), .14, .14, DUNKEL)
    for i, s in enumerate((-.65, .65)):
        x = sx0 + s; m = quader(.50, .045, .24, 'eiche', .012 if pc_() else 0, 0, [ROT, TUERKIS][i]).t(x, .55, sz0) + sum((rohr([(x + q * .21, .53, sz0), (x + q * .21, 2.42, sz0)], .014, 5, 'seil', '#ffeab8') for q in (-1, 1)), M()); regt(a, m, (x, 2.42, sz0), pendelt(22 - 5 * i, 4 - i, (1, 0, 0), ph=i * .35))
    # Wippe
    wx, wz = 2.4, 1.35; W = quader(2.9, .06, .28, 'eiche', .014 if pc_() else 0, 0, TUERKIS).t(0, .06, 0)
    for s in (-1, 1): W = W + (rohr([(s * 1.05, .08, -.13), (s * 1.05, .34, -.13), (s * 1.05, .34, .13), (s * 1.05, .08, .13)], .018, 6, 'metall', GOLD2, .8) + kissen(.34, .26, .06, 'samt', ROT, je(voll=14, pc=8, q=5)).r(-90, 0, 0).t(s * 1.27, .11, 0) if nah() else M())
    regt(a, W.t(wx, .52, wz), (wx, .55, wz), pendelt(13, 3, (0, 0, 1))); a += sum((holz((wx + s * .26, 0, wz + q * .20), (wx, .56, wz + q * .20), .09, .08, MITTEL) for s in (-1, 1) for q in (-1, 1)), M()) + rohr([(wx, .55, wz - .26), (wx, .55, wz + .26)], .035, 8, 'metall', EI2, .6)
    # Karussell
    kx, kz, R = -.15, 1.35, 1.15; K = dreh([(R, -.04), (R, .04), (0, .04)], nq(je(voll=40, pc=24, q=13, pcf=8, qf=6)), 'eiche', HELL, hart=30, laengs=False, skal=.5); F8 = [ROT, CREME, TUERKIS, CREME, GELB, CREME, GRUEN, CREME]
    for i in range(8): w0, w1 = TAU * i / 8, TAU * (i + 1) / 8; q = platte_(sg.Polygon([(0, 0)] + [(np.sin(w) * (R - .05), np.cos(w) * (R - .05)) for w in np.linspace(w0, w1, je(voll=5, pc=4, q=3, pcf=2, qf=2))]), .012, F8[i], 'eiche'); P_ = q.P.copy(); q.P = np.stack([P_[:, 0], P_[:, 2] + .046, P_[:, 1]], 1); q.N = np.stack([q.N[:, 0], q.N[:, 2], q.N[:, 1]], 1); q.F = q.F[:, ::-1]; K = K + q
    K = K + rohr([(0, 0, 0), (0, 1.25, 0)], .055, 8, 'eiche', MITTEL) + kugel(.09, nq(10), 'metall', GOLD, 1.).t(0, 1.30, 0)
    for i in range(4 if nah() else 0):   # Tiere: Schnecke, Ente, Hase, Fuchs (als bemalte Bretter)
        w = TAU * i / 4; c = [ROT, '#fff0d0', '#c8a078', '#ff8a40'][i]; fo = [sg.Point(0, .22).buffer(.17, 5).union(sg.box(-.22, .02, .26, .12)).union(sg.Point(.24, .22).buffer(.07, 3)).union(sg.box(.21, .1, .27, .24)), sg.Point(-.02, .17).buffer(.17, 5).union(sg.Point(.14, .36).buffer(.10, 4)).union(sg.Polygon([(.22, .38), (.33, .34), (.22, .31)])), sg.Point(-.02, .17).buffer(.17, 5).union(sg.Point(.14, .32).buffer(.09, 4)).union(sg.Polygon([(.08, .36), (.04, .60), (.12, .60), (.14, .38)])), sg.Point(-.02, .17).buffer(.15, 5).union(sg.Point(.15, .30).buffer(.10, 4)).union(sg.Polygon([(.10, .36), (.10, .50), (.20, .38)])).union(sg.Polygon([(-.12, .14), (-.36, .34), (-.24, .06)]))][i]
        K = K + (_brett(fo.simplify(.012 if pc_() else .03), .07, c) + _brett(sg.box(-.16, 0, .16, .05), .20, MITTEL) + sum((kugel(.018, nq(6), 'pilz', '#3a2820').t([.24, .16, .17, .18][i], [.24, .39, .34, .33][i], s * .036) for s in (-1, 1)), M()) + rohr([(.02, .30, -.12), (.02, .30, .12)], .014, 5, 'eiche', HELL)).t(0, .05, .78).r(0, 90 * i, 0)
    regt(a, K.t(kx, .16, kz), (kx, .16, kz), dreht(1)); a += dreh([(.34, 0), (.30, .12), (0, .12)], nq(14), 'eiche', DUNKEL).t(kx, 0, kz)
    # Sandkasten
    bx, bz, q = -2.75, 1.75, .95; a += sum((holz((bx - q, .12, bz + s * q), (bx + q, .12, bz + s * q), .22, .16, [HELL, MITTEL][s > 0]) + holz((bx + s * q, .12, bz - q), (bx + s * q, .12, bz + q), .22, .16, HELL, n=(1, 0, 0)) for s in (-1, 1)), M()); a += flaeche(lambda u, v: np.stack([bx + (u - .5) * 1.85, .13 + .05 * np.sin(u * 7) * np.sin(v * 5 + 1), bz + (.5 - v) * 1.85], -1), nq(je(voll=16, pc=9, q=4)), nq(je(voll=16, pc=9, q=4)), 'putz', '#ffe4a8', minu=2, minv=2, beid=False, skal=.4)
    if nah():
        for i, (x, z, h) in enumerate(((-.3, -.3, .34), (.05, -.42, .26), (-.05, -.08, .22))): a += dreh([(.11, 0), (.09, h), (.12, h + .01), (.12, h + .06), (0, h + .06)], nq(je(voll=16, pc=10, q=7)), 'putz', '#f0cc88', hart=40).t(bx + x, .14, bz + z) + rohr([(bx + x, .14 + h, bz + z), (bx + x, h + .40, bz + z)], .006, 4, 'eiche', HELL) + platte_(sg.Polygon([(0, 0), (.12, .035), (0, .07)]), .006, [ROT, TUERKIS, GELB][i], 'samt').t(bx + x, h + .32, bz + z)
        a += eimer(.10, .16).t(bx + .45, .15, bz + .35) + rohr([(bx + .15, .17, bz + .5), (bx + .38, .19, bz + .62)], .012, 5, 'eiche', HELL) + quader(.12, .015, .10, 'metall', 0, 0, ROT).r(0, -28, 0).t(bx + .10, .175, bz + .46)
        wimpel(a, (tx + b, Y + 1.62, tz - b), (sx0 - sb, 2.45, sz0), 12, .42, 11010); wimpel(a, (sx0 + sb - .1, 2.4, sz0), (4.1, 1.9, .9), 8, .35, 11011); a += holz((4.1, 0, .9), (4.1, 1.95, .9), .09, .09, MITTEL) + kugel(.06, nq(8), 'metall', GOLD, 1.).t(4.1, 1.99, .9)
        a += sum((_brett(sg.Point(0, 0).buffer(.16, 3), .30, HELL, 'eiche').r(90, 0, 0).t(x, .15, z) for x, z in ((-1.3, 3.0), (-.6, 3.2), (.1, 3.1))), M()); tuffs(a, [(-3.8, 0, -.4), (-3.9, 0, 2.8), (4.3, 0, -1.2), (3.6, 0, 2.5), (.6, 0, -2.7), (-1.2, 0, -2.9), (1.2, 0, 2.9)], .34, 11, 11020)


@modell('Rosenpavillon', 'Rosenpavillon', G, stufen=2, ao=.65, note='Achteckiger Gartenpavillon mit geschwungenem Zwiebeldach, Kletterrosen an allen Pfosten, runde Bank, Kissen, Lampions und schwebende Blütenblätter. Begehbar, r = 2,2 m, Boden 0,30 m, zwei Stufen bei +z, Pfosten r = 0,1')
def rosenpavillon(a):
    g = rng(11100); R, Y, H = 2.15, .30, 2.55; n = 8; W = [TAU * (i + .5) / n for i in range(n)]; E = [A3(np.sin(w) * R, 0, np.cos(w) * R) for w in W]
    ok = sg.Polygon([(np.sin(w) * (R + .18), np.cos(w) * (R + .18)) for w in W]); q = platte_(ok, Y - .06, '#e4d6bc', 'stein'); P = q.P.copy(); q.P = np.stack([P[:, 0], P[:, 2] + (Y - .06) / 2, P[:, 1]], 1); q.N = np.stack([q.N[:, 0], q.N[:, 2], q.N[:, 1]], 1); q.F = q.F[:, ::-1]; a += q
    nb = je(voll=14, pc=12, q=7, pcf=2, qf=1); b = 2 * (R + .1) / nb
    for i in range(nb): x = -(R + .1) + b * i; F = sg.box(x + .005, -3, x + b - .005, 3).intersection(sg.Polygon([(np.sin(w) * (R + .12), np.cos(w) * (R + .12)) for w in W])); q = platte_(F, .06, DIELE[i * 3 % 4], 'eiche'); P = q.P.copy(); q.P = np.stack([P[:, 0], P[:, 2] + Y - .03, P[:, 1]], 1); q.N = np.stack([q.N[:, 0], q.N[:, 2], q.N[:, 1]], 1); q.F = q.F[:, ::-1]; q.U = uv('eiche', P[:, 1], P[:, 0] - x, .17 * i, 1.); a += q
    a += quader(1.5, .15, .75, 'stein', .02 if pc_() else 0, 0, '#d4c4a8').t(0, .075, R + .28) if False else quader(1.5, .15, .5, 'stein', .02 if pc_() else 0, 0, '#d4c4a8').t(0, .075, R + .16)
    WE = '#f8f2e4'
    for i in range(n):
        p, q = E[i], E[(i + 1) % n]; a += holz(p + [0, Y, 0], p + [0, Y + H, 0], .13, .13, WE); a += holz(p + [0, Y + H, 0], q + [0, Y + H, 0], .14, .12, WE)
        if nah():
            for u, v in ((p, q), (q, p)): d = (v - u) / np.linalg.norm(v - u); a += rohr(spline([u + [0, Y + H - .75, 0] + d * .05, u + [0, Y + H - .30, 0] + d * .22, u + [0, Y + H - .06, 0] + d * .66], je(voll=5, pc=3, q=1)), .030, nq(je(voll=8, pc=6, q=4)), 'eiche', WE)
        if i != 7 and nah():   # Brüstung mit Bank innen (offen bei +z: zwischen 7 und 0)
            a += holz(p + [0, Y + .86, 0], q + [0, Y + .86, 0], .09, .08, WE) + holz(p + [0, Y + .12, 0], q + [0, Y + .12, 0], .07, .06, WE); k = je(voll=9, pc=7, q=4); a += sum((dreh([(.014, 0), (.030, .12), (.016, .30), (.030, .50), (.014, .70)], nq(je(voll=9, pc=6, q=4)), 'eiche', WE).t(*(p + (q - p) * (j + 1) / (k + 1) + [0, Y + .14, 0])) for j in range(k)), M())
            if i in (1, 2, 3, 4, 5): u, v = p * .80, q * .80; a += balken(u + [0, Y + .44, 0], v + [0, Y + .44, 0], .42, .05, HELL, n=(0, 1, 0), f=.01 if pc_() else 0) + sum((holz(o + [0, Y, 0], o + [0, Y + .43, 0], .07, .07, WE) for o in (u * .98, )), M()); mi = (u + v) / 2; a += kissen(.44, .40, .10, 'samt', [ROT, TUERKIS, GELB, WEIN_, GRUEN][i - 1], je(voll=18, pc=9, q=5)).r(-90, 0, 0).r(0, np.degrees(np.arctan2(mi[0], mi[2])), 0).t(mi[0], Y + .53, mi[2])
    # Zwiebeldach: acht Segel
    pr = spline([(R + .42, 0), (R * .86, .30), (R * .62, .80), (R * .34, 1.12), (.20, 1.42), (.09, 1.80)], je(voll=5, pc=3, q=2, pcf=1, qf=1)); m = M(); D2 = [D_TUERKIS[0], D_TUERKIS[1]]
    for i in range(n):
        w0, w1 = W[i], W[(i + 1) % n] + (TAU if i == n - 1 else 0); k = len(pr); P = np.array([[np.sin(w) * r, y, np.cos(w) * r] for w in (w0, w1) for r, y in pr]); j = np.arange(k - 1); F = np.r_[np.stack([j, j + k, j + k + 1], 1), np.stack([j, j + k + 1, j + 1], 1)]; f = np.cross(P[F[0, 1]] - P[F[0, 0]], P[F[0, 2]] - P[F[0, 0]]); F = F if f[1] > 0 else F[:, ::-1]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]; br = np.array([r for r, _ in pr]) * 2 * np.sin(np.pi / n); q = M(P, normalen(P, F), uv('ziegel', np.r_[-br / 2, br / 2], np.r_[l, l], .1 * i, .25), np.tile(lin(D2[i % 2]), (2 * k, 1)), None, F); m = m + beide(q, .55)
        m = m + rohr([(np.sin(w0) * r, y + .02, np.cos(w0) * r) for r, y in pr], .035, nq(je(voll=8, pc=5, q=4, pcf=3, qf=3)), 'metall', GOLD2, .8)
    a += m.t(0, Y + H + .04, 0) + knauf_(.75).t(0, Y + H + 1.80, 0)
    if nah():
        for i in range(n):   # Rosen
            p = E[i]; d = norm(p); L = [p + d * .02 + [np.sin(t * 7 + i) * .09, Y + .05 + t * (H - .05), np.cos(t * 7 + i) * .09] for t in np.linspace(0, 1, 7)]; q = E[(i + 1) % n]; L += [p + (q - p) * t + [0, Y + H + .05 + .06 * np.sin(t * 9), 0] + d * .06 for t in (.15, .32, .5)]; a += efeu(L, je(voll=90, pc=70, q=34), 11110 + i, .11, .10, normale=tuple(d), streu=.13); Q = np.array(spline(L, 6))
            for j in range(je(voll=9, pc=7, q=3)): t = Q[int(g.integers(4, len(Q)))]; a += rose_(t + d * .09 + g.normal(0, .06, 3), d + g.normal(0, .5, 3) + [0, .3, 0], g.uniform(.05, .08), ['#e84868', '#ff9ab8', '#fff0f0', '#ffb070'][(i + j) % 4], i * 9 + j)
        a.teil(lampion(.24, ROT).t(0, Y + H - .08, 0) + rohr([(0, Y + H + .1, 0), (0, Y + H + 1.2, 0)], .008, 4, 'seil', '#ffeab8'), (0, Y + H + 1.2, 0), pendelt(3, 2, (1, 0, .3))); a.licht.append((0, Y + H - .45, 0))
        for i in range(je(voll=9, pc=7, q=3)): w = i * 2.4; r = 1.0 + .3 * (i % 5); p = (np.sin(w) * r, 1.0 + .35 * (i % 5), np.cos(w) * r); b_ = blaetter(np.zeros((1, 3)), np.array([[1., 0, 0]]), np.array([[0, 1., 0]]), .06, .05, np.array([lin(['#ff9ab8', '#fff0f0'][i % 2])]), 'oval', 1, 'bluete', 'gras', .4, g); a.teil(b_.t(*p), (p[0] * .6, p[1], p[2] * .6), dreht((-1) ** i, bob=.30, bob_c=2 + i % 2, ph=i * .13))
        a += _teppich(.85, Y + .01, ('#f8d890', '#c03848', '#f8d890', '#3694ae')); grasring(a, 14, 2.6, 3.2, 11130, .34, 12, lambda x, y, z: z > 1.6 and abs(x) < 1)


@modell('Maibaum', 'Maibaum', G, stufen=2, ao=.6, note='Bemalter Festbaum, 7,2 m hoch, zwei Blumenkränze, acht schwingende Bänder, Wimpelketten zu vier Pfosten, Wetterhahn dreht sich. Fester Kern r = 0,35, Fläche 7 × 7 m')
def maibaum(a):
    g = rng(11200); H = 6.6; n = je(voll=16, pc=11, q=7, pcf=5, qf=4); k = je(voll=110, pc=78, q=32, pcf=2, qf=2); A = [(0, y, 0) for y in np.linspace(0, H, k)]; m = rohr(A, lambda t: .13 - .06 * t, nq(n), 'eiche', '#ffffff', skal=.8); w = np.arctan2(m.P[:, 0], m.P[:, 2]); st = np.floor((w / TAU * 2 + m.P[:, 1] / .9)) % 2 if False else ((w / TAU + m.P[:, 1] / 1.1) % 1 < .42); m.C = np.where(st[:, None], lin('#3a8cc8'), lin('#fff6e4')); a += m
    a += _moosig(dreh([(.62, 0), (.60, .16), (.52, .20), (.48, .34), (.40, .38), (0, .38)], nq(je(voll=30, pc=18, q=10, pcf=6, qf=5)), 'stein', '#d8c8b4', hart=35, laengs=False), 11201, .5)
    # Hahn
    h = _brett(sg.Polygon([(-.05, 0), (.05, 0), (.10, .10), (.26, .14), (.20, .20), (.26, .28), (.16, .26), (.02, .22), (-.06, .32), (-.10, .40), (-.16, .36), (-.24, .33), (-.15, .29), (-.16, .16)]), .025, GOLD, 'metall') + rohr([(-.35, -.10, 0), (.35, -.10, 0)], .010, 4, 'metall', GOLD2) + dreh([(0, .05), (.03, -.03), (0, -.03)], 5, 'metall', GOLD2).r(0, 0, 90).t(-.36, -.10, 0); regt(a, h.t(0, H + .30, 0), (0, H + .3, 0), pendelt(32, 1, (0, 1, 0))); a += rohr([(0, H, 0), (0, H + .32, 0)], .015, 5, 'metall', GOLD2) + kugel(.10, nq(10), 'metall', GOLD, 1.).t(0, H + .02, 0)
    for j, (y, r) in enumerate(((5.35, .85), (4.35, .52))):   # Kränze
        a_ = rohr([(np.cos(t) * r, y, np.sin(t) * r) for t in np.linspace(0, TAU, je(voll=41, pc=25, q=13, pcf=7, qf=6))[:-1]], .075, nq(je(voll=10, pc=7, q=5, pcf=4, qf=3)), 'blatt' if False else 'moos', '#7cb848', geschlossen=True); a += a_ + sum((rohr([(np.cos(t) * r, y, np.sin(t) * r), (0, y + .62, 0)], .010, 4, 'seil', '#ffeab8') for t in np.arange(4) * np.pi / 2), M())
        if nah():
            q = je(voll=60, pc=36, q=14); w = g.uniform(0, TAU, q); v = g.uniform(0, TAU, q); d = np.stack([np.cos(w) * np.cos(v), np.sin(v), np.sin(w) * np.cos(v)], 1); a += blaetter(np.stack([np.cos(w) * r, 0 * w + y, np.sin(w) * r], 1) + d * .05, d + np.stack([-np.sin(w), 0 * w, np.cos(w)], 1) * .8, d, .15, .07, rampe(['#3c7a28', '#78b840', '#c0e060'], g.uniform(0, 1, q)), 'oval', je(voll=2, pc=1, pcm=0), 'blatt', 'gras', .5, g)
            for i in range(je(voll=16, pc=13, q=6)): t = TAU * i / je(voll=16, pc=13, q=6); a += rose_((np.cos(t) * (r + .05), y + .05, np.sin(t) * (r + .05)), (np.cos(t), .7, np.sin(t)), .075, ['#e84868', '#ffc850', '#fff0f0', '#ff9ab8'][i % 4], i)
    if nah():
        FA = [ROT, TUERKIS, GELB, '#e05080', GRUEN, '#a878d8', CREME, BLAU_]
        for i in range(8 if pc_() else 6): w = TAU * i / (8 if pc_() else 6); d, t = A3(np.sin(w), 0, np.cos(w)), A3(np.cos(w), 0, -np.sin(w)); m = flaeche(lambda u, v, d=d, t=t: (d * .85)[None, None] + d * (.75 * v * (1 - .35 * v))[..., None] + t * ((u - .5) * .10 + .10 * np.sin(v * 9 + i))[..., None] + np.stack([0 * v, 5.32 - 3.5 * v + .5 * v * v, 0 * v], -1), nq(2), nq(je(voll=26, pc=14, q=7)), 'samt', FA[i], minu=1, minv=5, beid=True, skal=.5); a.teil(m, tuple(d * .85 + [0, 5.32, 0]), pendelt(6, 2 + i % 3, tuple(t), ph=i * .12))
        for i in range(4): w = TAU * (i + .5) / 4; p = (np.sin(w) * 3.6, 0, np.cos(w) * 3.6); a += holz(p, (p[0], 2.3, p[2]), .10, .10, MITTEL) + kugel(.075, nq(9), 'metall', GOLD, 1.).t(p[0], 2.36, p[2]); wimpel(a, (0, 5.0, 0), (p[0], 2.28, p[2]), 13, .55, 11210 + i, gruppen=2); o = (p[0] * .985, 2.02, p[2] * .985); a.teil(lampion(.14, FA[i]).t(*o), o, pendelt(5, 3, (1, 0, 0), ph=i * .2)); a.licht.append((o[0], 1.9, o[2])); a += holz((p[0], 2.06, p[2]), (p[0] * .97, 2.06, p[2] * .97), .04, .04, DUNKEL)
        for i in range(je(voll=16, pc=12, q=5)): w = g.uniform(0, TAU); a += blume_((np.sin(w) * .85, 0, np.cos(w) * .85), [('#7a5cd0', '#cbb8ff'), ('#f0a020', '#ffe080'), ('#e05080', '#ffb0c8')][i % 3], g.uniform(.2, .34), .06, 11230 + i)


def huhn(c='#fff0dc', c2='#e8c8a0', s=1.):
    """Henne, Blick +x, Füße bei 0."""
    n = je(voll=20, pc=12, q=8); k = kugel(.13, nq(n), 'pilz', c, sy=.92).s_(1.25, 1, .92).t(0, .22, 0); k.C = np.where((k.P[:, 1:2] < .18), lin(c2), k.C); h = rohr(spline([(.08, .26, 0), (.14, .36, 0), (.16, .42, 0)], 3), lambda t: .075 - .025 * t, nq(n * .7), 'pilz', c) + kugel(.052, nq(n * .7), 'pilz', c).t(.165, .43, 0) + dreh([(.018, 0), (0, .05)], nq(5), 'pilz', '#ffb030').r(0, 0, -95).t(.21, .425, 0) + _brett(sg.Polygon([(-.05, 0), (.05, 0), (.045, .05), (.02, .03), (0, .06), (-.02, .03), (-.045, .045)]), .014, '#e83828', 'pilz').t(.165, .47, 0) + kugel(.018, nq(6), 'pilz', '#e83828', sy=1.5).t(.20, .385, 0) + sum((kugel(.009, nq(5), 'pilz', '#2a1c18').t(.185, .44, q * .045) for q in (-1, 1)), M())
    f = sum((flaeche(lambda u, v, q=q: np.stack([.05 - .19 * u, .24 + .055 * np.sin(np.pi * v) * (1 - u * .5) - .02 * u, q * (.118 + .015 * np.sin(np.pi * u)) + 0 * v], -1), nq(5), nq(4), 'pilz', c2, minu=3, minv=2, beid=True) for q in (-1, 1)), M()); t = sum((_brett(sg.Polygon([(0, 0), (-.13 - .02 * i, .10 + .05 * i), (-.09, .14 + .05 * i), (.04, .06)]), .012, [c, c2][i % 2], 'pilz').r(0, 14 * (i - 1), 0).t(-.12, .24, 0) for i in range(3)), M()); b = sum((rohr([(0, .11, q * .045), (.01, .0, q * .045)], .008, 4, 'pilz', '#ffb030') + rohr([(-.02, .006, q * .045), (.05, .006, q * .045 + .02)], .006, 3, 'pilz', '#ffb030') + rohr([(0, .006, q * .045), (.05, .006, q * .045 - .02)], .006, 3, 'pilz', '#ffb030') for q in (-1, 1)), M()); return (k + f + t + b).s_(s, s, s), h.s_(s, s, s)


@modell('Huehnerstall', 'Hühnerstall', G, stufen=2, ao=.6, note='Hühnerhaus auf Stelzen mit Leiter, Nestkästen und Strohdach, eingezäunter Auslauf, vier Hennen picken, Küken laufen im Kreis, Futtertrog, Eierkorb. 4,6 × 3,4 m, Zaun 0,8 m hoch')
def huehnerstall(a):
    g = rng(11300); xc, zc, W, L, Y = -1.1, -.7, .85, .75, .62; dl, ln, gf = dachlinie(W, 2.05, 1.05); gb = lambda x: gf(x) - .04; H = Samm()
    for sx in (-1, 1):
        for sz in (-1, 1): a += holz((xc + sx * W, 0, zc + sz * L), (xc + sx * W, Y + 1.05, zc + sz * L), .10, .10, DUNKEL)
    H += dielen(2 * W, 2 * L, 6, .02, seed=11301) + brettwand(2 * W, 1.05, 9, [(-.62, .05, -.22, .60), (.15, .35, .60, .78)], giebel=gb, seed=11302, d=.04).t(0, 0, L) + brettwand(2 * W, 1.05, 8, giebel=gb, seed=11303, d=.04).r(0, 180, 0).t(0, 0, -L) + brettwand(2 * L, 1.05, 8, seed=11304, d=.04).r(0, -90, 0).t(-W, 0, 0) + brettwand(2 * L, 1.05, 8, seed=11305, d=.04).r(0, 90, 0).t(W, 0, 0); da, _ = strohdach(W, L, 2.05, 1.05, 11306, .28, .26, .17, lagen=3); H += da
    # Nestkasten rechts
    H += quader(.42, .38, 1.1, 'eiche', .012 if pc_() else 0, 2, TUERKIS).t(W + .22, .30, 0) + quader(.52, .04, 1.2, 'eiche', .01 if pc_() else 0, 2, MITTEL).r(0, 0, -14).t(W + .24, .53, 0); H.nach(a, xc, Y, zc)
    a += holz((xc - .42, Y + .04, zc + L + .02), (xc - .42, .0, zc + L + 1.05), .30, .035, HELL, n=(0, 1, 0)) if False else balken((xc - .42, Y + .03, zc + L), (xc - .42, .03, zc + L + 1.0), .30, .035, HELL, n=(0, 1, 0)) + sum((quader(.30, .022, .03, 'eiche', 0, 0, MITTEL).r(31, 0, 0).t(xc - .42, Y + .055 - .60 * q, zc + L + 1.0 * q) for q in np.linspace(.08, .94, je(voll=7, pc=6, q=4, pcf=0, qf=0))), M())
    # Zaun
    P = [(-2.3, -1.7), (2.3, -1.7), (2.3, 1.7), (.55, 1.7)], [(-.35, 1.7), (-2.3, 1.7), (-2.3, -1.7)]
    for Z in P:
        for (x0, z0), (x1, z1) in zip(Z[:-1], Z[1:]):
            p, q = A3(x0, 0, z0), A3(x1, 0, z1); l = np.linalg.norm(q - p); k = max(2, int(l / je(voll=.17, pc=.20, q=.34, pcf=1.2, qf=1.6))); a += sum((holz(p + [0, y, 0], q + [0, y, 0], .055, .04, MITTEL) for y in (.24, .60)), M()) + sum((holz(p + (q - p) * t, p + (q - p) * t + [0, .72 + .08 * ((i * 7) % 3) / 2, 0], .07 if k > 6 else .10, .025, DIELE[i % 4], n=tuple(np.cross((q - p) / l, [0, 1., 0]))) for i, t in enumerate(np.linspace(0, 1, k + 1))), M())
    a += sum((holz((x, 0, 1.7), (x, .95, 1.7), .09, .09, DUNKEL) for x in (-.38, .58)), M())
    if nah():
        for i, (x, z, r, c, c2) in enumerate(((.7, .3, 30, '#fff0dc', '#e8c8a0'), (1.5, -.7, 200, '#c87848', '#a05830'), (-.3, 1.0, -60, '#fff0dc', '#d8b088'), (1.3, 1.05, 120, '#8a6a58', '#6a4c40'))): ru, ko = huhn(c, c2, 1.05); a += ru.r(0, r, 0).t(x, .01, z); w = np.radians(r); hin = A3(np.cos(w) * .07, .28, -np.sin(w) * .07); a.teil(ko.r(0, r, 0).t(x, .01, z), tuple(A3(x, 0, z) + hin), pendelt(26, 5 + i, tuple(A3(np.sin(w), 0, np.cos(w)) * -1), ph=i * .23))
        K = M()
        for i in range(je(voll=4, pc=4, q=3)): w = .55 * i; K = K + (kugel(.038, nq(je(voll=12, pc=8, q=5)), 'pilz', '#ffe060', sy=.9).t(0, .045, 0) + kugel(.024, nq(je(voll=10, pc=7, q=5)), 'pilz', '#ffe878').t(.030, .085, 0) + dreh([(.007, 0), (0, .018)], 4, 'pilz', '#ff9a30').r(0, 0, -90).t(.052, .083, 0)).r(0, 90, 0).t(.55, 0, 0).r(0, np.degrees(-w), 0)
        a.teil(K.t(.9, .0, .15), (.9, 0, .15), dreht(-1, bob=.006, bob_c=24) if False else dreht(-1))
        a += quader(.75, .10, .18, 'eiche', 0, 0, HELL).t(1.6, .06, .3) + quader(.66, .02, .12, 'stroh', 0, 0, '#f0d070').t(1.6, .115, .3) + eimer(.13, .22, WASSER).t(-1.9, 0, 1.3); a += korb(.17, .14).t(xc + W + .55, 0, zc + .75) + sum((kugel(.036, nq(8), 'pilz', ['#fff4e0', '#f0c8a0'][i % 2], sy=1.25).t(xc + W + .55 + np.cos(i * 2.4) * .07, .13, zc + .75 + np.sin(i * 2.4) * .07) for i in range(5)), M())
        k = je(voll=60, pc=36, q=12); P_ = np.stack([g.uniform(-2, 2, k), 0 * g.uniform(size=k) + .012, g.uniform(-1.4, 1.5, k)], 1); w = g.uniform(0, TAU, k); a += blaetter(P_, np.stack([np.cos(w), 0 * w + .05, np.sin(w)], 1), np.tile([0, 1., 0], (k, 1)), .20, .024, rampe(STROH, g.uniform(.3, 1, k)), 'lanze', 1, 'stroh', 'atlas', .5, g); tuffs(a, [(-2.5, 0, -.6), (2.5, 0, .4), (1.2, 0, -1.9), (-1.0, 0, 1.95), (1.5, 0, 1.95)], .32, 11, 11330)


@modell('Gemuesebeet', 'Gemüsebeet', G, stufen=2, ao=.6, note='Vier Reihen im Weidenzaun: Karotten, Kohlköpfe, Kürbisse mit Ranken, Bohnenstangen; Gießkanne, Spaten, Schild, Schmetterlinge. 4,2 × 3,2 m, Zaun 0,4 m')
def gemuesebeet(a):
    g = rng(11400); B, T = 2.05, 1.55; nr = 4
    for j in range(nr): z = -T + .45 + (2 * T - .9) * j / (nr - 1); n = je(voll=26, pc=16, q=7, pcf=3, qf=2); a += flaeche(lambda u, v, z=z, j=j: np.stack([(u - .5) * 2 * (B - .2), .13 * np.sin(np.pi * v) ** .8 * (1 + .12 * np.sin(u * 19 + j)), z + (.5 - v) * .62], -1), nq(n), nq(je(voll=8, pc=5, q=3, pcf=2, qf=2)), 'erde', '#ffc890', minu=n, minv=2, beid=False, skal=.4)
    Z = [-T + .45 + (2 * T - .9) * j / (nr - 1) for j in range(nr)]
    if nah():
        for i in range(je(voll=10, pc=9, q=6)):   # Karotten
            n = je(voll=10, pc=9, q=6); x = -B + .4 + (2 * B - .8) * i / (n - 1); p = A3(x, .12, Z[3]); a += rohr([p - [0, .06, 0], p + [0, .05, 0]], lambda t: .034 + .006 * t, 7, 'pilz', '#ff8a30'); k = je(voll=9, pc=6, q=4); w = np.arange(k) * GOLDW; K = blaetter(np.tile(p + [0, .04, 0], (k, 1)), np.stack([np.sin(w) * .55, 0 * w + 1, np.cos(w) * .55], 1), np.stack([-np.sin(w), 0 * w + .5, -np.cos(w)], 1), g.uniform(.20, .32, k), .055, rampe(['#3c8a28', '#90d048'], g.uniform(0, 1, k)), 'lanze', 1, 'blatt', 'gras', .5, g, haeng=.3); a.wiege(K, tuple(p), 4, 3 + i % 2, (1, 0, 0), i * .13) if i % 3 == 0 else a.__iadd__(K)
        for i in range(je(voll=6, pc=6, q=4)):   # Kohl
            n = je(voll=6, pc=6, q=4); x = -B + .5 + (2 * B - 1.) * i / (n - 1); p = A3(x, .13, Z[2]); fa = [['#5a9a40', '#a8d868', '#e0f0a0'], ['#6a4c8c', '#a878c0', '#e0c0e8']][i % 2]; a += kugel(.12, nq(je(voll=18, pc=11, q=7)), 'blatt', fa[2], sy=.9).t(*(p + [0, .10, 0])); k = je(voll=14, pc=10, q=6); w = np.arange(k) * GOLDW; q = np.linspace(0, 1, k); a += blaetter(p + np.stack([np.sin(w) * .05, .02 + .05 * q, np.cos(w) * .05], 1), np.stack([np.sin(w), .35 + .9 * q, np.cos(w)], 1), np.stack([-np.sin(w) * .4, 0 * w + 1, -np.cos(w) * .4], 1), .26 - .05 * q, .20, rampe(fa, q), 'oval', je(voll=2, pc=2, pcm=0), 'blatt', 'gras', .5, g, haeng=-.4)
        for i, (x, r, c) in enumerate(((-1.4, .19, '#ff9030'), (-.45, .24, '#ff8020'), (.55, .16, '#ffb040'), (1.35, .21, '#ff9030'))): a += kuerbis_(r, c).r(0, 60 * i, 0).t(x, .09, Z[1])
        k = je(voll=26, pc=18, q=9); x = np.linspace(-B + .3, B - .3, k); a += rohr([(q, .15 + .03 * np.sin(q * 9), Z[1] + .17 * np.sin(q * 4)) for q in np.linspace(-B + .3, B - .3, je(voll=30, pc=17, q=9))], .012, 5, 'rinde', '#7ca040') + blaetter(np.stack([x, .16 + 0 * x, Z[1] + .17 * np.sin(x * 4)], 1), np.stack([np.cos(x * 9) * .6, 0 * x + .35, np.where(np.arange(k) % 2, 1., -1.)], 1), np.tile([0, 1., 0], (k, 1)), .24, .22, rampe(['#3c7a28', '#6cae40', '#a8d048'], g.uniform(0, 1, k)), 'oval', je(voll=2, pc=1, pcm=0), 'blatt', 'gras', .5, g)
        for i in range(je(voll=5, pc=4, q=3)):   # Bohnenstangen
            n = je(voll=5, pc=4, q=3); x = -B + .55 + (2 * B - 1.1) * i / (n - 1); z = Z[0]; a += sum((rohr([(x + s * .24, .05, z + q * .18), (x, 1.75, z)], .014, 5, 'eiche', HELL) for s in (-1, 1) for q in (-1, 1)), M()); k = je(voll=34, pc=22, q=9); t = g.uniform(.05, .95, k); s = g.choice([-1, 1], k); q = g.choice([-1, 1], k); P = np.stack([x + s * .24 * (1 - t), .05 + 1.7 * t, z + q * .18 * (1 - t)], 1); w = g.uniform(0, TAU, k); K = blaetter(P, np.stack([np.cos(w), 0 * w - .1, np.sin(w)], 1), np.stack([0 * w, 0 * w + 1, 0 * w], 1), .16, .13, rampe(['#3c7a28', '#6cae40', '#b0d850'], g.uniform(0, 1, k)), 'oval', je(voll=2, pc=1, pcm=0), 'blatt', 'gras', .5, g) + sum((rohr([P[j], P[j] - [0.02, .16, 0]], .010, 4, 'pilz', '#90d048') for j in range(0, k, 3)), M()); a.wiege(K, (x, 1.75, z), 1., 2 + i % 2, (0, 0, 1), i * .2)
        a += giesskanne().r(0, 40, 0).t(1.75, 0, 1.95) + rohr([(-1.95, .0, 1.5), (-1.90, 1.0, 1.42)], .018, 6, 'eiche', HELL) + rohr([(-1.99, 1.0, 1.42), (-1.81, 1.0, 1.42)], .016, 5, 'eiche', HELL) + _brett(sg.Polygon([(-.10, .22), (.10, .22), (.10, .06), (0, -.04), (-.10, .06)]), .014, '#a0a4b4', 'metall').t(-1.945, .06, 1.505)
        a += holz((0, 0, T + .12), (0, .72, T + .12), .06, .05, MITTEL) + _brett(sg.box(-.30, -.13, .30, .13).buffer(.03, 1), .035, HELL).t(0, .74, T + .15) + rohr([(-.10, .74, T + .18), (.10, .74, T + .18)], lambda t: .012 + .026 * t, 7, 'pilz', '#ff8a30') + rohr([(.10, .74, T + .18), (.17, .78, T + .18)], .010, 4, 'blatt', '#6cae40')
        for i in range(3): s_ = schmetterling([ROT, CREME, TUERKIS][i], [GELB, '#ffd0e0', CREME][i]); a.teil(s_.t(.7, .8 + .2 * i, .2 * i), (0, .8 + .2 * i, 0), dreht((-1) ** i, bob=.16, bob_c=3 + i))
    # Weidenzaun
    E = [(-B, -T), (B, -T), (B, T), (-B, T)]
    for i in range(4):
        p, q = A3(E[i][0], 0, E[i][1]), A3(E[(i + 1) % 4][0], 0, E[(i + 1) % 4][1]); l = np.linalg.norm(q - p); k = max(1, int(round(l / je(voll=.4, pc=.5, q=.8, pcf=2.2, qf=4)))); no = np.cross((q - p) / l, [0, 1., 0]); T_ = np.linspace(0, 1, k + 1); a += sum((rohr([p + (q - p) * t - [0, .05, 0], p + (q - p) * t + [0, .46, 0]], .026, 5, 'rinde', RINDE_ := '#a07850') for t in T_[:-1]), M())
        for j in range(je(voll=6, pc=5, q=3, pcf=1, qf=1)): nn = je(voll=6, pc=5, q=3, pcf=1, qf=1); y = .06 + .34 * (j + .5) / nn; a += rohr([p + (q - p) * t + no * .034 * (-1) ** (m_ + j) + [0, y, 0] for m_, t in enumerate(T_)] if k > 1 else [p + [0, y, 0], q + [0, y, 0]], .17 / nn if nah() else .15, je(voll=6, pc=5, q=4, pcf=4, qf=4) / S.q, 'seil', ['#c89458', '#e0b070'][j % 2])


@modell('Vogeltraenke', 'Vogeltränke', G, stufen=2, ao=.6, note='Steinschale auf Säule mit sprudelndem Wasser, zwei badende Vögel, Moos und Blumen. Fester Kern r = 0,45, 1,1 m hoch')
def vogeltraenke(a):
    n = je(voll=40, pc=24, q=13, pcf=8, qf=6); a += _moosig(dreh([(.40, 0), (.42, .06), (.34, .12), (.18, .20), (.13, .45), (.16, .70), (.26, .78), (.52, .90), (.58, .99), (.55, 1.01), (.48, .94), (0, .90)], nq(n), 'stein', '#dcd0bc', hart=45, laengs=False, skal=.6), 11501, .6) + dreh([(.50, .955), (0, .955)], nq(n), 'weiss', WASSER, laengs=False)
    if nah():
        g = rng(11500); a.teil(wellenringe([(0, .962, 0)], (.10, .20, .32), '#e8fbff'), (0, .962, 0), pulst(.10, 4, 0)); a += rohr([(0, .92, 0), (0, 1.05, 0)], lambda t: .035 - .01 * t, 7, 'metall', GOLD2, .8)
        for i in range(je(voll=9, pc=7, q=4)): w = TAU * i / je(voll=9, pc=7, q=4); p = (np.sin(w) * .05, 1.10, np.cos(w) * .05); a.teil(kugel(.013, nq(5), 'weiss', SCHAUM).t(*(A3(*p) + [np.sin(w) * .10, 0, np.cos(w) * .10])), p, Motion('blase', bob=.10, bob_c=10 + i, smin=.6, ph=i * .11))
        for i, (w, c, c2) in enumerate(((.6, '#5aa8e8', '#ffb070'), (2.9, '#f06848', '#fff0dc'))): v = kugel(.055, nq(je(voll=14, pc=9, q=6)), 'pilz', c, sy=.85).s_(1.25, 1, 1); v.C = np.where(v.P[:, 1:2] < -.012, lin(c2), v.C); v = v + kugel(.036, nq(je(voll=12, pc=8, q=6)), 'pilz', c).t(.055, .048, 0) + dreh([(.010, 0), (0, .032)], 5, 'pilz', '#ffb030').r(0, 0, -92).t(.088, .045, 0) + sum((kugel(.006, 5, 'pilz', '#241814').t(.075, .055, s * .027) for s in (-1, 1)), M()) + _brett(sg.Polygon([(0, -.018), (-.12, -.03), (-.12, .03), (0, .018)]), .008, c, 'pilz').r(90, 0, 14).t(-.05, .012, 0); p = (np.sin(w) * .54, 1.06, np.cos(w) * .54); a.teil(v.r(0, np.degrees(w) + 90 + 30 * i, 0).t(*p), (p[0], 1.02, p[2]), pendelt(16, 4 + 2 * i, (np.cos(w), 0, -np.sin(w)), ph=i * .4))
        for i in range(je(voll=12, pc=9, q=4)): w = g.uniform(0, TAU); r = g.uniform(.5, .8); a += blume_((np.sin(w) * r, 0, np.cos(w) * r), [('#7a5cd0', '#cbb8ff'), ('#f0e8e0', '#ffffff'), ('#e05080', '#ffb0c8')][i % 3], g.uniform(.16, .30), .05, 11510 + i)
        for i, (x, z, s) in enumerate(((.52, .3, .15), (-.5, .35, .12), (-.2, -.55, .17))): a += klotz((s, s * .6, s * .8), 11520 + i, 9, GRAU[0], moos=MOOS, mh=.7).t(x, s * .3, z)
        grasring(a, 7, .5, .9, 11530, .26, 10)


@modell('Lampionkette', 'Lampionkette zwischen zwei Masten', G, stufen=2, ao=.5, note='Zwei geschnitzte Masten im Abstand von 6 m (entlang x), sieben bunte Lampions schwingen im Wind; aneinanderreihbar. Masten r = 0,12, 3,2 m hoch, darunter frei')
def lampionkette(a):
    for s in (-1, 1): a += holz((s * 3, 0, 0), (s * 3, 3.2, 0), .15, .15, MITTEL) + kugel(.11, nq(je(voll=14, pc=10, q=7, pcf=5, qf=4)), 'metall', GOLD, 1.).t(s * 3, 3.28, 0) + klotz((.26, .13, .26), 11600 + s, 9, GRAU[1], moos=MOOS, mh=.9).t(s * 3, .07, 0) + (ringband(.115, .0, .06, .02, EI2, nq(8)).t(s * 3, 2.7, 0) + holz((s * 3 - s * .02, 2.6, 0), (s * 3 - s * .55, 3.02, 0), .07, .07, DUNKEL) if nah() else M())
    a += seil_((-3, 3.05, 0), (3, 3.05, 0), .55, .014, 25); FA = [ROT, GELB, TUERKIS, '#e878b0', GRUEN, '#a878d8', ROT]; n = 7
    for i in range(n):
        o = kettenlinie((-3, 3.05, 0), (3, 3.05, 0), .55, (i + .75) / (n + .5)); r = .17 + .03 * (i % 2); regt(a, lampion(r, FA[i]).t(*o), tuple(o), pendelt(7, 2 + i % 3, (1, 0, .3), ph=i * .17)); a.licht.append(tuple(o - [0, .22, 0]))
    if nah(): grasring(a.__class__ and a, 3, .2, .4, 11610, .26, 9) if False else tuffs(a, [(-3.25, 0, .15), (3.2, 0, -.2), (-2.8, 0, -.2)], .28, 9, 11610)

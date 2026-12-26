"""Natur, Ruinen und Spiel: Feenring, Riesenpilze, Wasserfall, Baumstammbrücke, Ruinen, Spielplatz, Rosenpavillon, Maibaum."""
from kern import *
from kern import _brocken, _brett
from m_baumbauten import rindenrohr, pilzhut, farnwedel, _gelaender, ast, RI
from m_markt import _platten, _stumpf, kuerbis_, eimer, topf


def riesenpilz(h, R, c='#ff6048', c2='#fff4dc', seed=1, neig=(0, 0), tupfen=14, spitz=.62, lamellen=True, licht=None):
    """Großer Pilz mit gewölbtem Hut, Tupfen, Lamellen, Ring am Stiel; Standfläche im Ursprung."""
    g = rng(seed); top = A3(neig[0], h, neig[1]); st = rohr(spline([(0, -.08, 0), (neig[0] * .15, h * .35, neig[1] * .15), (neig[0] * .6, h * .72, neig[1] * .6), tuple(top)], je(voll=5, pc=3, q=2, pcf=1, qf=1)), lambda t: R * (.30 - .20 * t + .10 * (1 - t) ** 4 + .05 * t ** 4), nq(je(voll=22, pc=14, q=8, pcf=5, qf=4)), 'pilz', c2, skal=.6)
    n = je(voll=48, pc=28, q=14, pcf=8, qf=7); P = spline([(0, R * spitz), (R * .38, R * spitz * .90), (R * .78, R * spitz * .50), (R, 0), (R * .97, -R * .10), (R * .90, -R * .09)], je(voll=4, pc=2, q=1, pcf=1, qf=1)); hu = dreh(P, nq(n), 'pilz', c, hart=170, laengs=False, skal=.5, mod=lambda t, y=None: 1 + .0 * t) if False else dreh(P, nq(n), 'pilz', c, hart=170, laengs=False, skal=.5); y = np.clip(hu.P[:, 1:2] / (R * spitz), -.2, 1); hu.C = np.clip(lin(c) * (.70 + .42 * y), 0, 1)
    un = dreh([(R * .92, -R * .085), (R * .55, R * .05), (R * .10, R * .10)], nq(n), 'lamelle' if lamellen else 'pilz', '#ffe8cc', hart=170, laengs=True, skal=.5); f = np.cross(un.P[un.F[:, 1]] - un.P[un.F[:, 0]], un.P[un.F[:, 2]] - un.P[un.F[:, 0]]); k = f[:, 1] > 0; un.F[k] = un.F[k][:, ::-1]; un.N = np.where(un.N[:, 1:2] > 0, -un.N, un.N); un = un if licht is None else un
    m = hu + un; S_ = je(voll=tupfen, pc=tupfen, q=tupfen * 2 // 3, pcf=4, qf=3); pr = np.array(spline(P[:1] + P[1:], 1)) if False else np.array(P)
    for i in range(S_):
        w = i * GOLDW + g.uniform(-.3, .3); q = np.sqrt((i + .6) / S_) * .93; r = R * q; j = np.argmin(abs(pr[:max(3, len(pr) * 3 // 4), 0] - r)); yy = np.interp(r, pr[:, 0][:np.argmax(pr[:, 0]) + 1], pr[:, 1][:np.argmax(pr[:, 0]) + 1]); e = 1e-2 * R; ab = (np.interp(r + e, pr[:, 0][:np.argmax(pr[:, 0]) + 1], pr[:, 1][:np.argmax(pr[:, 0]) + 1]) - yy) / e; s = R * g.uniform(.07, .13) * (1.15 - .4 * q); t = dreh([(0, s * .42), (s * .72, s * .28), (s, -s * .12)], nq(je(voll=14, pc=8, q=6, pcf=4, qf=4)), 'pilz', c2, hart=170, laengs=False).r(0, 0, np.degrees(np.arctan(ab)) if abs(ab) < 6 else -80).r(0, -np.degrees(w), 0); m = m + t.t(np.cos(w) * r, yy, np.sin(w) * r)
    kipp = (np.degrees(np.arctan2(neig[1], h)) * .8, 0, -np.degrees(np.arctan2(neig[0], h)) * .8); m = m.r(*kipp).t(*top); st = st + (dreh([(R * .15, .04), (R * .34, -.02), (R * .36, -.07), (R * .16, 0)], nq(je(voll=22, pc=14, q=8)), 'pilz', c2, hart=170, laengs=False).t(neig[0] * .55, h * .70, neig[1] * .55) if nah() else M()); return st, m, top


@modell('Riesenpilze', 'Riesenpilzgruppe', G, stufen=2, ao=.8, note='Drei Riesenpilze bis 3,4 m Höhe, Hüte wippen sacht, leuchtende Sporen steigen auf, Trittpilze, Farn und Moossteine. Fester Kern je Stiel (r ≈ 0,45), unter den Hüten 2 m frei')
def riesenpilze(a):
    for i, (x, z, h, R, c, nx, nz) in enumerate(((0, 0, 2.55, 1.65, '#ff6048', .25, .15), (-1.9, .9, 1.65, 1.05, '#ff9a50', -.28, .10), (1.7, 1.05, 1.15, .78, '#a878e8', .20, .18))):
        st, hu, top = riesenpilz(h, R, c, '#fff4dc', 9700 + i, (nx, nz), 18 - 4 * i); a += st.t(x, 0, z); regt(a, hu.t(x, 0, z), (x + top[0], h, z + top[2]), pulst(.018, 2 + i, 1.6, ph=i * .3))
    for i, (x, z, h, R, c) in enumerate(((.95, 1.75, .42, .30, '#ff6048'), (-.75, 1.65, .30, .22, '#ff9a50'), (-1.1, -.9, .55, .34, '#a878e8'), (2.35, .2, .36, .26, '#ff6048'), (-2.6, -.1, .33, .24, '#ff9a50'))[:5 if nah() else 2]): st, hu, _ = riesenpilz(h, R, c, '#fff4dc', 9710 + i, (.03, .04), 8); a += (st + hu).t(x, 0, z)
    if nah():
        g = rng(9720)
        for i in range(je(voll=14, pc=10, q=4)): w, r = i * 2.4, .5 + 1.4 * (i % 4) / 3; p = (np.cos(w) * r, 1.2 + .3 * (i % 5), np.sin(w) * r); a.teil(kugel(.022 + .010 * (i % 3), nq(6), 'weiss', ['#fff0a0', '#c8ff9a', '#ffd0ff'][i % 3]).stoff(['flamme', 'gruen', 'lila'][i % 3]).t(*p), p, funkelt(1.4, 2 + i % 3, ph=i * .17 % 1))
        for i, (x, z, s) in enumerate(((-1.0, .6, .3), (1.1, -.7, .36), (2.3, 1.5, .24))): a += klotz((s, s * .6, s * .8), 9730 + i, 10, GRAU[0], moos=MOOS, mh=.7).t(x, s * .3, z)
        for i, (x, z) in enumerate(((-.4, -.9), (1.0, .9), (-2.2, 1.6))): K = sum((farnwedel((x, 0, z), (np.sin(k), 0, np.cos(k)), g.uniform(.45, .7), i * 7 + j) for j, k in enumerate(np.linspace(0, TAU, je(voll=7, pc=6, q=4))[:-1])), M()); a.wiege(K, (x, 0, z), 2, 3, (1, 0, 0), i * .3)
        grasring(a, 12, 1.2, 2.8, 9740, .34, 12)


@modell('Feenring', 'Feenring', G, stufen=2, ao=.6, note='Ring aus leuchtenden Pilzen und Blumen (r = 2,6 m) um ein Runenmosaik, in der Mitte ein schwebender Kristall mit kreisenden Feenlichtern und Funken. Mitte begehbar (Boden 0,04 m), schön als Heil- oder Reiseplatz')
def feenring(a):
    g = rng(9750); R = 2.6; n = je(voll=17, pc=15, q=11, pcf=8, qf=6)
    for i in range(n):
        w = TAU * i / n + g.uniform(-.08, .08); r = R + g.uniform(-.12, .12); s = g.uniform(.75, 1.25); c, m_ = [('#7ce8ff', 'aqua'), ('#e0a8ff', 'lila'), ('#c0ff90', 'gruen')][i % 3]; h = .34 * s; ru = .20 * s; x, z = np.sin(w) * r, np.cos(w) * r
        a += rohr([(x, -.03, z), (x + .02, h * .5, z), (x, h, z)], lambda t: ru * (.30 - .10 * t), nq(je(voll=12, pc=8, q=5, pcf=4, qf=3)), 'pilz', '#fff4dc'); hu = dreh(spline([(0, ru * .85), (ru * .55, ru * .62), (ru, 0), (ru * .8, -ru * .05), (0, ru * .05)], je(voll=4, pc=2, q=1, pcf=1, qf=1)), nq(je(voll=22, pc=13, q=8, pcf=5, qf=4)), 'weiss', c, hart=170, laengs=False).stoff(m_); regt(a, hu.t(x, h, z), (x, h, z), pulst(.05, 2 + i % 3, ph=i * .11 % 1)); a.licht.append((x, h + .2, z))
        if nah():
            for k in range(2): v = w + .10 + .13 * k; q = R + g.uniform(-.25, .25); a += blume_((np.sin(v) * q, 0, np.cos(v) * q), [('#7a5cd0', '#cbb8ff'), ('#f0e8e0', '#ffffff'), ('#e05080', '#ffb0c8')][(i + k) % 3], g.uniform(.16, .30), .048, 9760 + i * 3 + k)
    # Mosaik: drei Steinringe mit Runen und Leuchtband
    for r0, r1, k, c in ((.42, .98, 8, '#d8c8b4'), (1.10, 1.72, 13, '#c8b8a8')):
        k = je(voll=k, pc=k, q=k, pcf=k // 2, qf=k // 2)
        for i in range(k): w0, w1 = TAU * i / k + .015 / r0, TAU * (i + 1) / k - .015 / r0; F = sg.Polygon([(np.sin(w) * r1, np.cos(w) * r1) for w in np.linspace(w0, w1, je(voll=7, pc=4, q=3, pcf=2, qf=2))] + [(np.sin(w) * r0, np.cos(w) * r0) for w in np.linspace(w1, w0, je(voll=5, pc=3, q=2, pcf=2, qf=2))]); q = platte_(F, .10, ['#d8c8b4', '#c8b8a8', '#e4d4bc'][i % 3], 'stein'); P = q.P.copy(); q.P = np.stack([P[:, 0], P[:, 2] - .01, P[:, 1]], 1); q.N = np.stack([q.N[:, 0], q.N[:, 2], q.N[:, 1]], 1); q.F = q.F[:, ::-1]; a += q
    from m_baumbauten import _ringscheibe
    a += _ringscheibe(1.01, 1.07, .045, 'weiss', '#8ff6ff').stoff('aqua') + _ringscheibe(1.76, 1.81, .045, 'weiss', '#8ff6ff').stoff('aqua') + _ringscheibe(0, .40, .035, 'moos', '#b8d860', skal=.5)
    if nah():
        for i in range(13): w = TAU * (i + .5) / 13; L = [[(-.06, -.1), (0, .1), (.06, -.1)], [(0, -.1), (0, .1), (.06, .03)], [(-.05, .1), (.05, 0), (-.05, -.1)], [(-.05, -.1), (-.05, .1), (.05, .1), (.05, -.1)]][i % 4]; Q = np.array(L); d, t = A3(np.sin(w), 0, np.cos(w)), A3(np.cos(w), 0, -np.sin(w)); a += rohr([d * (1.41 + y) + t * x + [0, .042, 0] for x, y in Q], .011, 4, 'weiss', '#a8f8ff', zu=True).stoff('aqua')
    kr = kristall(.17, .62, 6, 'aqua', '#8ff6ff') if nah() else kristall(.17, .62, 5, 'aqua', '#8ff6ff'); regt(a, kr.t(0, 1.05, 0), (0, 1.35, 0), dreht(1, bob=.08, bob_c=2)); a.licht.append((0, 1.4, 0))
    if nah():
        for i in range(3): m = rohr([(np.cos(t) * (.42 + .10 * i), 0, np.sin(t) * (.42 + .10 * i)) for t in np.linspace(0, TAU * .62, je(voll=26, pc=16, q=9))], lambda t: .012 * np.sin(np.pi * t) + .001, 5, 'weiss', ['#8ff6ff', '#e0a8ff', '#fff0a0'][i]).stoff(['aqua', 'lila', 'flamme'][i]).r([18, -22, 8][i], 0, [10, 14, -20][i]); a.teil(m.t(0, 1.35, 0), (0, 1.35, 0), dreht([2, -2, 3][i]))
        for i in range(je(voll=8, pc=7, q=4)):   # Feen: Lichtkugel mit Flügeln
            c, m_ = [('#fff0a0', 'flamme'), ('#8ff6ff', 'aqua'), ('#ffb0f0', 'lila')][i % 3]; f = kugel(.035, nq(8), 'weiss', c).stoff(m_) + sum((flaeche(lambda u, v, s=s: np.stack([s * u * .10, .03 + .05 * u, (v - .5) * .07 * np.sin(np.pi * np.clip(u * .85 + .1, 0, 1))], -1), nq(4), nq(2), 'weiss', '#e8fbff', minu=3, minv=2, beid=True) for s in (-1, 1)), M()); r = 1.0 + .22 * (i % 4); y = .7 + .28 * (i % 5); a.teil(f.t(r, y, 0).r(0, 45 * i, 0), (0, y, 0), dreht((-1) ** i * (1 + i % 2), bob=.18, bob_c=2 + i % 3, ph=i * .13)); 
        for i in range(je(voll=8, pc=6, q=3)): w = i * 2.4; p = (np.cos(w) * .8, .3, np.sin(w) * .8); a.teil(kugel(.013, nq(5), 'weiss', '#c8fbff').stoff('aqua').t(*p), p, funkelt(1.5, 3 + i % 3, ph=i * .19 % 1))
        grasring(a, 16, 2.2, 3.1, 9790, .26, 11)


# ================================================================ Wasserfall, Baumstammbrücke
@modell('Felswasserfall', 'Wasserfall mit Felsbecken', G, stufen=2, ao=.6, note='Moosige Felswand, 5,6 m hoch, zweistufiger Wasserfall, Gischt, klares Becken (r ≈ 2,6 m) mit Trittsteinen, Seerosen und Farn; hinter dem Fall eine Nische (1,6 m tief) für eine Truhe. Becken 0,25 m tief, Rand als Stufe')
def felswasserfall(a):
    g = rng(9800); BL = [((0, 3.9, -2.2), (1.9, 1.7, 1.2)), ((-2.2, 1.7, -1.7), (1.35, 1.9, 1.35)), ((2.2, 1.6, -1.7), (1.35, 1.8, 1.35)), ((-1.75, 3.7, -1.95), (1.1, 1.4, 1.0)), ((1.8, 3.6, -1.95), (1.15, 1.35, 1.0)), ((-3.3, .8, -.6), (1.0, 1.0, 1.0)), ((3.25, .75, -.55), (1.0, .95, 1.05)), ((0, 1.6, -3.4), (1.7, 1.8, .7)), ((.9, 5.2, -2.6), (.9, .6, .8)), ((-1.0, 5.1, -2.6), (.95, .6, .85))]
    for i, (p, h) in enumerate(BL if nah() else BL[:7]): c = (GRAU, WARM, BLAU)[i % 3]; a += klotz(h, 9801 + i, je(voll=18, pc=14, q=10, pcf=7, qf=6), c[0], c[1], moos=MOOS, mh=.45, unten=.45, g=0 if nah() else 0).t(*p)
    a += klotz((1.15, .22, .85), 9820, 10, GRAU[1], moos=MOOS, mh=.8).t(0, 5.15, -1.75) + klotz((1.25, .20, .62), 9821, 10, WARM[1], moos=MOOS, mh=.6).t(0, 2.35, -.90)
    st = strahl([(0, 5.42, -2.1), (0, 5.42, -1.35), (0, 5.15, -.92), (0, 4.0, -.72), (0, 2.62, -.66)], lambda t: 1.35 + .25 * t, seed=3); regt(a, st, (0, 5.4, -1.3), pulst(.012, 9, .4)); st = strahl([(0, 2.60, -.75), (0, 2.58, -.42), (0, 2.35, -.16), (0, 1.4, -.02), (0, .30, .04)], lambda t: 1.75 + .35 * t, seed=4); regt(a, st, (0, 2.6, -.5), pulst(.012, 10, .4, ph=.3))
    k = je(voll=30, pc=20, q=12, pcf=8, qf=6); Q = [(np.sin(w) * (2.65 + .22 * np.sin(3 * w + 1)), .95 + np.cos(w) * (2.1 + .15 * np.sin(4 * w))) for w in np.linspace(0, TAU, k + 1)[:-1]]; a += wasserflaeche(Q, .27, '#48bcd4', zelle=je(voll=.4, pc=.6, q=1.1, pcf=9, qf=9))
    n = je(voll=17, pc=15, q=10, pcf=6, qf=5)
    for i in range(n): w = -2.05 + 4.10 * i / (n - 1); r = 2.85 + .2 * np.sin(3 * w + 1); s = g.uniform(.30, .46); a += klotz((s, .24, s * .8), 9830 + i, 9, (GRAU, WARM, BLAU)[i % 3][0], moos=MOOS, mh=.6).r(0, np.degrees(w), 0).t(np.sin(w) * r, .14, .95 + np.cos(w) * r * .80)
    if nah():
        for i, (x, z) in enumerate(((-1.25, 1.9), (-.45, 1.45), (.45, 1.65), (1.3, 2.0))): a += klotz((.34, .16, .30), 9850 + i, 10, WARM[1], moos=MOOS, mh=1.1).t(x, .26, z)
        for i in range(je(voll=9, pc=7, q=3)): p = (g.uniform(-.9, .9), 2.2 - .2 * (i % 5), .10 + g.uniform(0, .2)); a.teil(kugel(.026, nq(5), 'weiss', SCHAUM).s_(1, 1.8, 1).t(*p), p, Motion('tropfen', bob=.95, bob_c=9 + i, smin=.5, ph=i * .17 % 1))
        a.teil(wellenringe([(0, .28, .35)], (.6, 1.0, 1.4), '#e8fbff'), (0, .28, .35), pulst(.10, 5)); a.teil(wellenringe([(1.6, .28, 1.4), (-1.5, .28, 1.1)], (.16, .30)), (0, .28, 1.2), pulst(.03, 3, 0))
        for i, (x, z, r) in enumerate(((-1.7, 1.35, .24), (-1.95, .95, .18), (1.75, 1.1, .26), (1.5, .65, .17), (-1.35, .75, .20))): q = _brett(sg.Polygon([(0, 0)] + [(np.cos(w) * r, np.sin(w) * r) for w in np.linspace(.22, TAU - .22, je(voll=18, pc=11, q=7))]), .012, '#6cb050', 'blatt').r(-90, 37 * i, 0); q.C = np.tile(lin(['#5a9a3c', '#78b850'][i % 2]), (len(q.P), 1)); K = q + (bluete((0, .03, 0), (0, 1, 0), .11, 9, ('#ff9ac8', '#fff0f8'), auf=.55) if i in (0, 2) else M()); a.wiege(K.t(x, .285, z), (x, .28, z), 1.5, 2 + i % 2, (1, 0, .4), i * .2)
        for i, (x, y, z) in enumerate(((-2.9, 0, 1.2), (2.9, 0, 1.4), (-1.5, 2.6, -.8), (1.6, 2.5, -.75), (-2.3, 3.3, -.8), (2.4, 0, 2.5), (-2.5, 0, 2.4))): K = sum((farnwedel((x, y, z), (np.sin(k), .2, np.cos(k)), g.uniform(.5, .8), i * 7 + j) for j, k in enumerate(np.linspace(-1.6, 1.6, je(voll=6, pc=5, q=3)) if y else np.linspace(0, TAU, je(voll=7, pc=6, q=4))[:-1])), M()); a.wiege(K, (x, y, z), 2, 2 + i % 3, (1, 0, 0), i * .15)
        a += efeu([(-1.35, 4.9, -1.0), (-1.45, 4.0, -.85), (-1.4, 3.0, -.6)], 80, 9870, .17, .15, streu=.3) + efeu([(1.35, 4.9, -1.0), (1.5, 3.9, -.85), (1.6, 3.0, -.55)], 80, 9871, .17, .15, streu=.3); tuffs(a, [(-3.4, 0, .9), (3.5, 0, 1.0), (-1.8, 0, 3.0), (1.7, 0, 3.1), (0, 0, 3.2), (-.9, 5.6, -2.3), (.9, 5.7, -2.3)], .38, 13, 9875)
        a.licht.append((0, .6, .6))


@modell('Baumstammbruecke', 'Baumstammbrücke', G, stufen=2, ao=.6, note='Umgestürzter Riesenstamm mit abgeflachter Lauffläche, Seilgeländer, Moos, Pilzen und Farn, 6,6 m lang (entlang x). Begehbar, 1,0 m breit, Lauffläche y = 0,95 gerade durchgehend, an beiden Enden Stufen aus Wurzelholz')
def baumstammbruecke(a):
    g = rng(9900); L, R, yt = 3.3, .62, .95; nu, nv = je(voll=60, pc=34, q=17, pcf=7, qf=5), je(voll=26, pc=16, q=9, pcf=6, qf=5); X = np.linspace(-L, L, nu + 1); W = np.linspace(-np.pi * .5 - 1.02, np.pi * .5 + 1.02, nv + 1)  # offen oben
    f = lambda x, w: (lambda r: (yt - .52 - r * np.cos(w), r * np.sin(w)))(R * (1 + .10 * (x / L) ** 2 + .05 * np.sin(9 * w + 1.3 * x) + .05 * np.sin(1.7 * x + 3 * w))); U, V = np.meshgrid(X, W, indexing='ij'); y, z = f(U, V); y = np.minimum(y, yt - .02); P = np.stack([U, y, z], -1).reshape(-1, 3); n = nv + 1; i = (np.arange(nu)[:, None] * n + np.arange(nv)[None]).ravel(); F = np.r_[np.stack([i, i + 1, i + n + 1], 1), np.stack([i, i + n + 1, i + n], 1)]; N = normalen(P, F); mi = P - np.c_[P[:, 0], np.full(len(P), yt - .5), 0 * P[:, 0]]
    if (N * mi).sum() < 0: F = F[:, ::-1]; N = -N
    C = np.tile(lin(RI), (len(P), 1)); mo = np.clip(rauschen(P, 1.3, 9901, 3) * 1.8 + .9 * (P[:, 1] - .55), 0, .9)[:, None]; C = C * (1 - mo) + lin('#7ea83c') * mo; a += M(P, N, uv('rinde', P[:, 0], V.ravel() * R, 0, .5), np.clip(C, 0, 1), None, F)
    a += quader(2 * L, .06, 1.02, 'eiche', 0, 0, HELL, skal=.45).t(0, yt - .035, 0) if not nah() else sum((quader(2 * L / 5 - .01, .07, 1.04 + g.uniform(-.06, .06), 'eiche', .012 if pc_() else 0, 0, DIELE[k % 4], skal=.45).t(-L + 2 * L / 5 * (k + .5), yt - .035 + g.uniform(-.004, .004), 0) for k in range(5)), M())
    for s in (-1, 1): a += dreh([(0, .02), (R * .3, .025), (R * .6, .018), (R * 1.08, 0)], nq(je(voll=28, pc=18, q=10, pcf=7, qf=6)), 'eiche', '#f0c890', hart=170, laengs=False, skal=.5).r(0, 0, -90 * s).t(s * (L - .02), yt - .52, 0); _ = [a.__iadd__(quader(.46, .20, 1.15 - .1 * j, 'eiche', .02 if pc_() else 0, 2, [MITTEL, HELL][j % 2]).t(s * (L + .22 + .42 * (2 - j)), .10 + .27 * j, 0)) for j in range(3)]
    for s in (-1, 1):
        Q = [(x, yt, s * .56) for x in np.linspace(-L + .1, L - .1, 5 if nah() else 3)]
        for x, y_, z_ in Q: a += holz((x, y_ - .30, z_), (x, y_ + .92, z_), .09, .09, HELL)
        for p, q in zip(Q[:-1], Q[1:]): a += seil_(A3(*p) + [0, .86, 0], A3(*q) + [0, .86, 0], .12, .022, 9) + (seil_(A3(*p) + [0, .46, 0], A3(*q) + [0, .46, 0], .10, .014, 7) if nah() else M())
    if nah():
        for i in range(je(voll=11, pc=9, q=5)): x = g.uniform(-L + .3, L - .3); s = (-1) ** i; w = g.uniform(.9, 1.6); y, z = f(np.array(x), np.array(s * w)); a += pilzhut(g.uniform(.10, .20), ['#ff8a50', '#f8b850', '#ff9a78'][i % 3], i).r(0, 0 if s > 0 else 180, 0).t(x, min(float(y), yt - .2), float(z) - s * .02)
        for i, (x, s) in enumerate(((-2.2, 1), (.4, -1), (2.3, 1), (-.8, 1))): K = sum((farnwedel((x, .1, s * .62), (np.sin(k), 0, s * abs(np.cos(k))), g.uniform(.45, .7), i * 7 + j) for j, k in enumerate(np.linspace(-1.3, 1.3, je(voll=5, pc=5, q=3)))), M()); a.wiege(K, (x, .1, s * .62), 2, 2 + i % 2, (1, 0, 0), i * .2)
        for i, (x, s) in enumerate(((-L + .1, 1), (L - .1, -1))): la = laterne_klein([TUERKIS, ROT][i]); a += holz((x, yt + .85, s * .56), (x, yt + 1.35, s * .56), .07, .07, DUNKEL) + holz((x, yt + 1.32, s * .56), (x, yt + 1.32, s * .86), .05, .05, DUNKEL, n=(1, 0, 0)); a.teil(la.t(x, yt + 1.14, s * .82), (x, yt + 1.30, s * .82), pendelt(5, 3, (1, 0, 0), ph=i * .4)); a.licht.append((x, yt + .95, s * .82))
        a += efeu([(-1.6, .85, .62), (-1.0, .5, .66), (-.4, .3, .6)], 60, 9910, .13, .12, streu=.22); grasring(a, 12, 1.0, 1.3, 9911, .30, 11, lambda x, y, z: abs(z) < .7)


# ================================================================ Ruinen
SAND = ['#e4d6bc', '#d4c4a8', '#f0e4cc', '#c8b8a4']


def saeule_(h, r=.34, seed=1, bruch=0., c='#ecdfc6', kapitell=True, sockel=True):
    """Kannelierte Säule aus Trommeln; bruch > 0: oben schräg abgebrochen."""
    m = M(); n = je(voll=40, pc=28, q=14, pcf=8, qf=6); g = rng(seed); k = max(1, int(round(h / .95))) if nah() else 1; hh = h / k
    for i in range(k):
        y0, y1 = hh * i, hh * (i + 1) - .012; q = lambda y: r * (1 - .13 * (y / h) ** 1.4); mod = (lambda t: 1 + .045 * np.cos(12 * t)) if False else None; T = dreh([(q(y0) * .97, y0), (q(y0), y0 + .02), (q(y1), y1 - .02), (q(y1) * .97, y1)] + ([(0, y1 + .002)] if i == k - 1 else []), nq(n), 'stein', c, hart=45, laengs=False, skal=.6)
        if nah(): w = np.arctan2(T.P[:, 0], T.P[:, 2]); rr = np.hypot(T.P[:, 0], T.P[:, 2]); ka = np.where(rr > .01, 1 - .05 * (.5 + .5 * np.cos(14 * w)) ** 2, 1); T.P[:, 0] *= ka; T.P[:, 2] *= ka; T.C = np.clip(T.C * (1 - .16 * (.5 + .5 * np.cos(14 * w)) ** 2)[:, None], 0, 1)
        m = m + T.r(0, g.uniform(0, 25), 0).t(g.uniform(-.012, .012), 0, g.uniform(-.012, .012))
    if bruch: w = np.arctan2(m.P[:, 0], m.P[:, 2]); lim = h - bruch * (.55 + .45 * np.sin(w + seed)) + .07 * np.sin(5 * w + seed) ; m.P[:, 1] = np.where(m.P[:, 1] > lim, lim, m.P[:, 1])
    if sockel: m = m.t(0, .34, 0) + quader(r * 2.7, .16, r * 2.7, 'stein', .03 if pc_() else 0, 0, c).t(0, .08, 0) + dreh([(r * 1.28, .16), (r * 1.30, .22), (r * 1.18, .27), (r * 1.05, .28), (r * 1.10, .34), (r * .9, .35)], nq(n), 'stein', c, hart=50, laengs=False)
    if kapitell and not bruch: y = h + (.34 if sockel else 0); m = m + dreh([(r * .88, y), (r * .95, y + .05), (r * .90, y + .08), (r * 1.25, y + .26), (0, y + .26)], nq(n), 'stein', c, hart=50, laengs=False) + quader(r * 2.8, .14, r * 2.8, 'stein', .025 if pc_() else 0, 0, c).t(0, y + .33, 0)
    return m


def _moosig(m, seed, st=.55, y0=0.):
    """Moos auf nach oben gerichteten und unteren Flächen."""
    o = np.clip(rauschen(m.P, 1.6, seed, 3) * 1.6 + .75 * (m.N[:, 1] - .35) + .35 * np.exp(-(m.P[:, 1] - y0) / .4) - .15, 0, 1)[:, None] * st; m.C = np.clip(m.C * (1 - o) + lin('#8cb848') * o, 0, 1); return m


@modell('Ruine_Tempel', 'Tempelruine', G, stufen=2, ao=.6, note='Runder Säulentempel auf drei Stufen (r = 4,1 m), Teil des Gebälks steht noch, umgestürzte Trommeln, Altar mit schwebender Sonnenscheibe und leuchtenden Runen, Efeu. Begehbar, Boden 0,54 m, Stufen 0,18 m rundum, Säulen r = 0,45')
def ruine_tempel(a):
    g = rng(10000); n = je(voll=64, pc=40, q=20, pcf=11, qf=8)
    for j, r in enumerate((4.1, 3.7, 3.3)):
        k = je(voll=22, pc=18, q=12, pcf=0, qf=0); y = .18 * (j + 1)
        if k:
            for i in range(k):
                if j < 2 and g.uniform() < .06: continue
                w0, w1 = TAU * i / k + .006, TAU * (i + 1) / k - .006; F = sg.Polygon([(np.sin(w) * r, np.cos(w) * r) for w in np.linspace(w0, w1, 4 if pc_() else 3)] + [(np.sin(w) * (r - .62), np.cos(w) * (r - .62)) for w in np.linspace(w1, w0, 3 if pc_() else 2)]); q = platte_(F, .18 - .008, SAND[int(g.integers(4))], 'stein'); P = q.P.copy(); q.P = np.stack([P[:, 0], P[:, 2] + y - .09 + g.uniform(-.006, .006), P[:, 1]], 1); q.N = np.stack([q.N[:, 0], q.N[:, 2], q.N[:, 1]], 1); q.F = q.F[:, ::-1]; a += _moosig(q, 10001 + j, .5)
        else: a += dreh([(r, y - .18), (r, y), (0, y)], nq(n), 'stein', SAND[j], hart=30, laengs=False, skal=.4)
    a += pflasterkreis(2.70, .54, 10009)
    H = 3.1; ns = 8; ganz_ = {0: 0, 1: 0, 2: 0, 3: 1.5, 4: 2.5, 5: 0, 6: 0, 7: 1.9}
    for i in range(ns):
        w = TAU * (i + .5) / ns; x, z = np.sin(w) * 2.95, np.cos(w) * 2.95; m = saeule_(H - (0 if not ganz_[i] else 0), .33, 10010 + i, ganz_[i]); a += _moosig(m, 10020 + i, .5).r(0, np.degrees(w), 0).t(x, .54, z)
    yb = .54 + .34 + H + .40
    for i in (0, 1, 5):   # Gebälkbögen zwischen heilen Säulen
        w0, w1 = TAU * (i + .5) / ns - .10, TAU * (i + 1.5) / ns + .10
        for dy, h, r0, r1, c in ((0, .34, 2.66, 3.24, SAND[0]), (.34, .16, 2.60, 3.34, SAND[2]), (.50, .20, 2.68, 3.22, SAND[1])): k = je(voll=9, pc=6, q=4, pcf=2, qf=2); F = sg.Polygon([(np.sin(w) * r1, np.cos(w) * r1) for w in np.linspace(w0, w1, k)] + [(np.sin(w) * r0, np.cos(w) * r0) for w in np.linspace(w1, w0, k)]); q = platte_(F, h, c, 'stein'); P = q.P.copy(); q.P = np.stack([P[:, 0], P[:, 2] + yb + dy + h / 2, P[:, 1]], 1); q.N = np.stack([q.N[:, 0], q.N[:, 2], q.N[:, 1]], 1); q.F = q.F[:, ::-1]; a += _moosig(q, 10040 + i, .6, 99)
    # Altar mit Sonnenscheibe
    a += _moosig(dreh([(.62, .54), (.60, .70), (.46, .78), (.42, 1.20), (.56, 1.32), (.58, 1.42), (0, 1.42)], nq(je(voll=32, pc=20, q=11, pcf=7, qf=6)), 'stein', '#ecdfc6', hart=40, laengs=False), 10050, .4)
    s = dreh([(0, .05), (.30, .045), (.34, .02), (.34, -.02), (.30, -.045), (0, -.05)], nq(je(voll=32, pc=20, q=11, pcf=7, qf=6)), 'metall', GOLD, 1., hart=40, laengs=False).r(90, 0, 0) + sum((_brett(sg.Polygon([(-.055, .37), (.055, .37), (0, .37 + (.24 if i % 2 else .16))]), .03, GOLD, 'metall').r(0, 0, 360 / 12 * i) for i in range(12)), M()); s = s + dreh([(0, .065), (.12, .055), (.13, .03)], nq(12), 'weiss', '#ffe080').r(90, 0, 0).stoff('flamme') + dreh([(0, .065), (.12, .055), (.13, .03)], nq(12), 'weiss', '#ffe080').r(-90, 0, 0).stoff('flamme') if nah() else s; regt(a, s.t(0, 2.15, 0), (0, 2.15, 0), dreht(1, bob=.06, bob_c=2)); a.licht.append((0, 2.15, 0))
    if nah():
        for i in range(8): w = TAU * i / 8; a += rohr([(np.sin(w) * .435, .92, np.cos(w) * .435), (np.sin(w + .08) * .435, 1.02, np.cos(w + .08) * .435), (np.sin(w - .02) * .435, 1.10, np.cos(w - .02) * .435)], .010, 4, 'weiss', '#ffe080').stoff('flamme')
        for i in range(je(voll=7, pc=6, q=3)): w = i * 2.4; p = (np.cos(w) * .35, 1.5, np.sin(w) * .35); a.teil(kugel(.014, nq(5), 'weiss', '#ffe890').stoff('flamme').t(*p), p, funkelt(1.2, 3 + i % 3, ph=i * .19 % 1))
        # gefallene Trommeln und Brocken
        for i, (x, z, r, l, dr) in enumerate(((4.7, .8, .33, .9, 20), (-3.9, 2.9, .32, .8, 70), (5.1, 1.9, .30, .7, -50))): m = dreh([(0, -l / 2), (r * .97, -l / 2), (r, -l / 2 + .02), (r, l / 2 - .02), (r * .97, l / 2), (0, l / 2)], nq(je(voll=40, pc=28, q=13)), 'stein', '#e4d6bc', hart=45, laengs=False, skal=.6); w = np.arctan2(m.P[:, 0], m.P[:, 2]); m.C = m.C * (1 - .16 * (.5 + .5 * np.cos(14 * w)) ** 2)[:, None]; a += _moosig(m.r(0, 0, 90).r(0, dr, 0).t(x, r * .85, z), 10060 + i, .7)
        for i in range(je(voll=13, pc=10, q=5)): w = g.uniform(0, TAU); r = g.uniform(4.2, 5.0); s_ = g.uniform(.12, .30); a += klotz((s_, s_ * .7, s_ * .85), 10070 + i, 9, SAND[i % 4], moos=MOOS, mh=.6).t(np.sin(w) * r, s_ * .35, np.cos(w) * r)
        for i, k in enumerate((0, 5, 7)): w = TAU * (k + .5) / 8; x, z = np.sin(w) * 2.95, np.cos(w) * 2.95; d = A3(np.sin(w), 0, np.cos(w)); a += efeu([A3(x, .9, z) + d * .36, A3(x + .1, 1.8, z) + d * .35, A3(x - .05, 2.7, z) + d * .33, A3(x, 3.4 if k != 7 else 2.6, z) + d * .32], 90, 10090 + i, .16, .14, normale=tuple(d), streu=.24)
        grasring(a, 18, 4.15, 4.9, 10095, .36, 12); tuffs(a, [(1.6, .54, 1.2), (-1.4, .54, -1.7), (2.0, .54, -.9)], .22, 9, 10096)


@modell('Ruine_Bogen', 'Ruinenbogen', G, stufen=2, ao=.6, note='Verfallener Torbogen mit Mauerresten und leuchtendem Schlussstein, Efeuvorhang und Kletterrosen. Durchgang 2,6 m breit, 3,2 m hoch (entlang z), Gesamtbreite 7 m')
def ruine_bogen(a):
    g = rng(10100); d = .85; stufe = lambda x: 3.5 - .62 * max(0, abs(x) - 1.9) ** 1.2 - (.35 if x > 2.2 else 0) + .14 * np.sin(x * 5)
    for s in (-1, 1): w = 2.1; a += bruchwand(w, 3.6, d, 10101 + s, farben=SAND, feld=je(voll=.62, pc=.62, q=.42), reihen=je(voll=9, pc=9, q=12), giebel=lambda x, s=s: float(stufe(x + s * (1.3 + w / 2)) - .55 * (.5 - .5 * np.cos(np.pi * np.clip((s * x + w / 2) / w * 1.0, 0, 1)))), rueck=True).t(s * (1.3 + w / 2), 0, 0)
    n = 13
    if S.art == 'q':   # Leibungen und Außenkanten
        for s in (-1, 1): a += steinkissen(steinzellen(d - .02, 1.76, 5, .42, 10103 + s), 0, .05, 10104 + s, SAND, MOOS, .5).r(0, -90 * s, 0).t(s * 1.32, 0, 0) + steinkissen(steinzellen(d - .02, 1.6, 5, .42, 10106 + s), 0, .05, 10107 + s, SAND, MOOS, .5, oben=lambda x, s=s: float(stufe(s * 3.4)) - .1).r(0, 90 * s, 0).t(s * 3.38, 0, 0)
    for i in range(n if nah() else 5):   # Bogensteine, etwas versetzt
        nn = n if nah() else 5; w0, w1 = np.pi * i / nn, np.pi * (i + 1) / nn; w = (w0 + w1) / 2; r0, r1 = 1.32, 1.90 + .05 * (-1) ** i; b = (r0 + r1) / 2 * (w1 - w0) / 2 - .012; key = i == nn // 2; m = _brocken((b * (1.0 if not key else 1.12), (r1 - r0) / 2 + (.10 if key else 0), d / 2 + (.10 if key else .03)), 10120 + i, je(voll=9, pc=6, q=3, pcf=2, qf=2), 26, 3, .04, (.95, 1.06), .016, SAND[i % 4], moos=MOOS, mh=.6, nmin=2 if pc_() else 1); a += m.r(0, 0, np.degrees(w) - 90).t(np.cos(w) * (r0 + r1) / 2, 1.85 + np.sin(w) * (r0 + r1) / 2 + (.05 if key else 0), 0)
    a += _moosig(sum((quader(.62, .20, d + .18, 'stein', .03 if pc_() else 0, 0, SAND[2]).t(s * 1.60, 1.78, 0) for s in (-1, 1)), M()), 10130, .6)
    if nah():
        for s in (-1, 1): z = s * (d / 2 + .125); a += rohr([(-.10, 3.40, z), (0, 3.62, z), (.10, 3.40, z), (-.13, 3.53, z), (.13, 3.53, z), (-.10, 3.40, z)], .016, 5, 'weiss', '#8ff6ff').stoff('aqua'); a.licht.append((0, 3.5, s * .8))
        for i in range(je(voll=9, pc=8, q=4)):   # hängende Ranken
            x = -1.15 + 2.3 * i / (je(voll=9, pc=8, q=4) - 1); y = 1.85 + np.sqrt(max(.05, 1.32 ** 2 - x * x)) - .02; l = g.uniform(.45, 1.1); z = g.uniform(-.25, .3); K = efeu([(x, y, z), (x + .03, y - l * .5, z + .02), (x, y - l, z)], je(voll=26, pc=20, q=12), 10140 + i, .12, .10, streu=.09); a.wiege(K, (x, y, z), 4, 2 + i % 3, (0, 0, 1), i * .13)
        a += efeu([(-3.0, .1, .46), (-2.6, 1.0, .48), (-2.2, 2.0, .48), (-1.8, 2.8, .48)], 130, 10150, .16, .14, streu=.32); P = [(2.9, .05, .5), (2.7, .9, .5), (2.2, 1.7, .5), (1.75, 2.6, .5), (1.2, 3.45, .5)]; a += efeu(P, 90, 10151, .13, .11, streu=.28); Q = np.array(spline(P, 6))
        for i in range(je(voll=15, pc=12, q=6)): p = Q[int(i / 15 * (len(Q) - 1)) if False else int(g.integers(len(Q)))] + g.normal(0, .14, 3) * [1, 1, .15] + [0, 0, .06]; a += rose_(p, (g.uniform(-.4, .4), .3, 1), g.uniform(.055, .085), ['#e84868', '#ff9ab8', '#fff0f0'][i % 3], i)
        for i in range(je(voll=12, pc=9, q=5)): s = g.uniform(.14, .34); x = g.choice([-1, 1]) * g.uniform(1.6, 3.9); a += klotz((s, s * .7, s * .85), 10160 + i, 9, SAND[i % 4], moos=MOOS, mh=.6).t(x, s * .35, g.choice([-1, 1]) * g.uniform(.6, 1.3))
        tuffs(a, [(-2.0, 0, .7), (2.4, 0, .75), (-3.5, 0, 0), (3.6, 0, .2), (-1.7, 0, -.7), (2.9, 0, -.7)], .38, 13, 10180); tuffs(a, [(-2.2, 3.0, 0), (1.9, 2.85, 0)], .24, 9, 10181)


def rose_(p, d, r=.07, c='#e84868', seed=1):
    """Gefüllte Blüte aus drei Kränzen."""
    p, d = A3(*p), norm(A3(*d)); g = rng(seed); t = norm(np.cross(d, [0, 1., .01])); b = np.cross(d, t); m = M()
    for k, (n, q, h, auf) in enumerate(((5, 1., 0, .55), (4, .68, .25, 1.0), (3, .38, .42, 1.8))[:3 if pc_() else 2]):
        w = TAU * np.arange(n) / n + k * .6 + seed; dd = np.cos(w)[:, None] * t + np.sin(w)[:, None] * b; m = m + blaetter(np.tile(p + d * r * h * .4, (n, 1)), norm(dd + d * auf), np.tile(d, (n, 1)), r * (1.15 - .15 * k) * q ** .5, r * 1.2 * q ** .4, np.tile(np.clip(lin(c) * (1.0 - .13 * k), 0, 1), (n, 1)), 'oval', je(voll=2, pc=1, pcm=0), 'bluete', 'gras', .4, g)
    return m


@modell('Ruine_Turm', 'Turmruine', G, stufen=2, ao=.55, note='Halb eingestürzter Rundturm (r = 2,7 m, 6,4 m hoch) mit Wendeltreppe an der Innenwand zu einem Rest der Holzdecke, Nest mit glimmendem Ei auf der Krone, Banner. Begehbar, Tür 1,3 × 2,3 m bei +z, Boden 0,08 m, Treppe rechts herum bis y = 3,05')
def ruine_turm(a):
    g = rng(10200); R, d = 2.45, .52; krone = lambda w: 3.6 + 2.7 * (.5 + .5 * np.cos(w - np.pi * .93)) ** .8 + .22 * np.sin(5 * w) + .12 * np.sin(11 * w); fe = [(np.pi * .72, 2.2, .28, .9), (np.pi * 1.22, 3.9, .30, .95), (np.pi * .95, 4.3, .30, .9)]
    def auf(w, y, r=0): w = np.arctan2(np.sin(w), np.cos(w)); return (abs(w) < .275 + r and y < 1.75 + .62 * np.sqrt(max(0, 1 - (w / .275) ** 2))) or any(abs(np.arctan2(np.sin(w - a_), np.cos(w - a_))) < b_ / R * .9 + r and y0 < y < y0 + h_ for a_, y0, b_, h_ in fe)
    reihen = je(voll=17, pc=16, q=11, pcf=4, qf=3); hh = 6.45 / reihen; feld = je(voll=.62, pc=.66, q=.84, pcf=2.2, qf=3.0)
    if S.art == 'q':   # Brille: Kissensteine außen und innen
        nr, U = 14, TAU * R; h_ = 6.45 / nr; Z = [(U * (i + .5 * (j % 2)) / 21 - U / 2, U * (i + 1 + .5 * (j % 2)) / 21 - U / 2, h_ * j, h_ * (j + 1)) for j in range(nr) for i in range(21)]; Z2 = []
        for x0, x1, y0, y1 in Z:
            v = (x0 + x1) / 2 / R; y = (y0 + y1) / 2
            if y1 > min(krone(x0 / R % TAU), krone(x1 / R % TAU)) + .10: continue
            A, B = x0, x1; T = [x for x in np.linspace(x0, x1, 13) if not auf(x / R, y)]
            if len(T) < 5: continue
            Z2.append((min(T), max(T), y0, y1))
        for s in (1, -1):
            def um(P, N, s=s):
                w, r = P[:, 0] / R, R + s * (d / 2 - .075 + P[:, 2]); return np.stack([np.sin(w) * r, P[:, 1], np.cos(w) * r], 1), np.stack([np.sin(w) * N[:, 2] * s + np.cos(w) * N[:, 0], N[:, 1], np.cos(w) * N[:, 2] * s - np.sin(w) * N[:, 0]], 1)
            m = steinkissen(Z2, 0, .10, 10201 + s, SAND, MOOS, .35, lage=um)
            if s < 0: m.F = m.F[:, ::-1]
            a += m
        reihen = 0
    for j in range(reihen):
        n = int(round(TAU * R / feld)); y = hh * (j + .5)
        for i in range(n):
            w0, w1 = TAU * (i + .5 * (j % 2)) / n, TAU * (i + 1 + .5 * (j % 2)) / n; w = (w0 + w1) / 2
            if y > krone(w) + g.uniform(-.1, .12) or auf(w, y): continue
            c = SAND[int(g.integers(4))]
            for K0, K1 in ([(w0, w1)] if not (auf(w0, y, -.02) or auf(w1, y, -.02)) else [(w0 + (.5 if auf(w0, y, -.02) else 0) * (w1 - w0), w1 - (.5 if auf(w1, y, -.02) else 0) * (w1 - w0))]):
                v = (K0 + K1) / 2; b = R * (K1 - K0) / 2; m = _brocken((b * 1.02 + .012, hh / 2 - .006, d / 2 + g.uniform(-.02, .03)), 10201 + j * 40 + i, je(voll=7, pc=4, q=3, pcf=2, qf=2), 24, 3, .03, (.95, 1.06), .016, c, moos=MOOS if j < 2 or y > krone(v) - hh * 1.2 else None, mh=.7, nmin=je(voll=2, pc=2, q=1, pcf=1, qf=1)); a += m.r(0, np.degrees(v), 0).t(np.sin(v) * R, y, np.cos(v) * R)
    if nah():   # Mörtelkern
        nw = je(voll=48, pc=40, q=22); W = np.linspace(0, TAU, nw + 1); P, F = [], []
        for i in range(nw):
            w = (W[i] + W[i + 1]) / 2; ho = min(krone(W[i]), krone(W[i + 1])) - (.15 if pc_() else 0); T = [(0, ho)]
            Y = np.arange(0, ho, .15); o = [y for y in Y if auf(w, y + .07, .03)]
            if o: T = [(0, min(o)), (max(o) + .15, ho)]
            for y0, y1 in T:
                if y1 - y0 < .05: continue
                for r, s in ((R + d / 2 - .06, 1), (R - d / 2 + .06, -1)): k = len(P); P += [(np.sin(q) * r, y, np.cos(q) * r) for q, y in ((W[i], y0), (W[i + 1], y0), (W[i + 1], y1), (W[i], y1))]; F += [(k, k + 1, k + 2), (k, k + 2, k + 3)] if s > 0 else [(k, k + 2, k + 1), (k, k + 3, k + 2)]
            if not pc_(): b_ = 1.0; q0, q1, ri, ro = W[i] - .005, W[i + 1] + .005, R - d / 2 - .02, R + d / 2 + .02; a += quader((q1 - q0) * R, .54, ro - ri, 'stein', 0, 0, SAND[i % 4] if i % 3 else '#b0c070', skal=.5).r(0, np.degrees((q0 + q1) / 2), 0).t(np.sin((q0 + q1) / 2) * R, ho - .17 + .05 * (i % 2), np.cos((q0 + q1) / 2) * R)
        P, F = np.array(P), np.array(F); w = np.arctan2(P[:, 0], P[:, 2]); a += M(P, normalen(P, F), uv('putz', w * R, P[:, 1], 0, .4), np.tile(lin('#b0a090' if pc_() else '#7c6e60'), (len(P), 1)), None, F)
    a += bogensteine(0, 1.75, .68, .62, d + .10, 10250, 9, .26, SAND, R + .02, 1.75, .26) if nah() else M()
    # Boden, Treppe, Deckenrest
    a += pflasterkreis(R - .1, .08, 10251); ns = je(voll=14, pc=14, q=11, pcf=5, qf=4)
    for i in range(ns): w = -.62 - 2.95 * (i + .5) / ns; y = 3.05 * (i + 1) / ns; a += _brocken((.40, .11, .50), 10260 + i, je(voll=7, pc=4, q=3, pcf=2, qf=2), 26, 3, .03, (.95, 1.06), .014, SAND[i % 4], moos=MOOS if i % 3 == 0 else None, mh=1.2, nmin=1).r(0, np.degrees(w), 0).t(np.sin(w) * (R - d / 2 - .42), y - .11, np.cos(w) * (R - d / 2 - .42))
    if nah():
        w0, w1 = -3.55, -5.25   # Deckenrest über der Rückseite
        for i in range(je(voll=11, pc=10, q=6)):
            n = je(voll=11, pc=10, q=6); w = w0 + (w1 - w0) * (i + .5) / n; l = 1.25 + g.uniform(-.35, .25) if 0 < i < n - 1 else 1.2; a += quader(abs(w1 - w0) / n * 1.65 - .02, .06, l, 'eiche', .012 if pc_() else 0, 2, DIELE[int(g.integers(4))]).t(0, 0, R - d / 2 - l / 2).r(0, np.degrees(w), 0).t(0, 3.02, 0)
        for w in (-3.7, -4.4, -5.1): a += holz((np.sin(w) * (R - .1), 2.90, np.cos(w) * (R - .1)), (np.sin(w) * .95, 2.90, np.cos(w) * .95), .16, .15, DUNKEL)
        a += kiste_(.6, .34, .42, HELL, 10270).r(0, 60, 0).t(np.sin(-4.6) * 1.7, 3.05, np.cos(-4.6) * 1.7)
        w = np.pi * .93; p = A3(np.sin(w) * R, krone(w) + .02, np.cos(w) * R)   # Nest
        for i in range(je(voll=46, pc=32, q=12)): v = g.uniform(0, TAU); r = g.uniform(.40, .56); q = v + g.uniform(.4, .9); a += rohr([p + [np.cos(v) * r, .06 + .24 * g.uniform(), np.sin(v) * r], p + [np.cos(q) * r, .06 + .24 * g.uniform(), np.sin(q) * r]], .014, 4, 'rinde', ['#a07850', '#c89868'][i % 2])
        a += dreh([(.44, .10), (.2, .05), (0, .04)], nq(12), 'stroh', '#e0b050', laengs=False).t(*p); ei = dreh(spline([(0, 0), (.15, .08), (.17, .20), (.10, .36), (0, .42)], 3), nq(je(voll=22, pc=14, q=8)), 'weiss', '#ffd070', hart=170).stoff('flamme'); a.teil(ei.t(*(p + [0, .06, 0])), tuple(p + [0, .06, 0]), pulst(.035, 3)); a.licht.append(tuple(p + [0, .5, 0]))
        # Banner innen, Efeu außen, Schutt
        w = 1.22; m = flaeche(lambda u, v: np.stack([(u - .5) * .9, -1.5 * v + (.18 * (1 - abs(2 * u - 1)) if False else 0) * v, .03 + .05 * np.sin(u * 8 + v * 3) * v], -1), nq(je(voll=14, pc=9, q=5)), nq(je(voll=12, pc=7, q=4)), 'samt', '#4c8cb8', minu=5, minv=4, beid=True, skal=.5); st = (abs(m.P[:, 0]) > .36) | (m.P[:, 1] < -1.38); m.C = np.where(st[:, None], lin(GOLD2), m.C) if False else np.where(st[:, None], lin('#f8c050'), m.C); m = m + _brett(sg.Point(0, 0).buffer(.19, 2), .02, '#f8c050', 'samt').t(0, -.65, .08); o = A3(np.sin(w) * (R - d / 2 - .10), 3.35, np.cos(w) * (R - d / 2 - .10)); a.teil(m.r(0, np.degrees(w) + 180, 0).t(*o), tuple(o), pendelt(2.5, 2, (np.cos(w), 0, -np.sin(w)))); a += rohr([(np.cos(w) * -.5 + o[0], o[1], o[2]), (np.cos(w) * .5 + o[0], o[1], o[2])], .022, 6, 'eiche', DUNKEL)
        for i, (v, h) in enumerate(((.75, 2.6), (2.4, 4.2), (-2.1, 3.4))): D = A3(np.sin(v), 0, np.cos(v)); a += efeu([A3(np.sin(v + .06 * k) * (R + d / 2 + .02), .1 + h * k / 5, np.cos(v + .06 * k) * (R + d / 2 + .02)) for k in range(6)], 130, 10280 + i, .17, .15, normale=tuple(D), streu=.34)
        for i in range(je(voll=16, pc=13, q=6)): s = g.uniform(.14, .36); v = g.uniform(-.9, 1.4) + (np.pi if i % 3 == 0 else 0); r = g.uniform(3.1, 4.0); a += klotz((s, s * .7, s * .85), 10290 + i, 9, SAND[i % 4], moos=MOOS, mh=.6).t(np.sin(v + .5) * r, s * .35, np.cos(v + .5) * r)
        grasring(a, 14, 2.9, 3.6, 10295, .38, 13, lambda x, y, z: z > 2 and abs(x) < 1)

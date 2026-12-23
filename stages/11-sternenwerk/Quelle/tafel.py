"""Tafelrahmen des Sternenwerks: Leiste mit Emailkehle, Eckrosetten mit Edelstein, Astrolabium als Krone, Mondphasen am Fuß, Sonne und Mond an den Seiten."""
from schmiede import *
W, H = 1.0, .75


def ecke(s, i, sx, sy):
    ex, ey = W / 2 + BR * .5, H / 2 + BR * .5; S2 = lambda q: q.s_(sx, sy, 1).t(sx * ex, sy * ey, 0)
    # Grundscheibe mit Gradring und Emailband
    n = je(48, 32, 16); b = platte(kreis2d(.050, n), .013, .003, c=G1, g=.6, unten=False); a = np.linspace(0, TAU, je(49, 33, 17))
    for r_, d_, z_ in ((.0485, .0020, .0128), (.0400, .0014, .0134), (.0265, .0018, .0140)): b += rohr(np.stack([np.cos(a) * r_, np.sin(a) * r_, 0 * a + z_], 1), d_, je(8, 6, 4), geschlossen=True, c=G3, g=.7)
    b += teilung(.0470, je(48, 48, 16), .0058, .0032, .0005, .0134)
    s.dazu(S2(b), art=GOLD, w=1.0)
    e = gitter(lambda u, v: np.stack([np.cos(u * TAU) * (.0275 + .0118 * v), np.sin(u * TAU) * (.0275 + .0118 * v), .0136 + .0012 * np.sin(v * np.pi)], -1), 40, 3, lambda P, N: mix(BLAU, TIEF, np.clip((np.hypot(P[:, 0], P[:, 1]) - .0275) / .0118, 0, 1))); e.F = e.F if e.N[:, 2].mean() > 0 else e.F[:, ::-1]; e.N = e.N * np.sign(e.N[:, 2:3] + 1e-9); e.G = np.full(len(e.P), .9); s.dazu(S2(e), art=EMAIL)
    for k in range(8): q = k * 45 + 22.5; s.dazu(S2((platte(stern2d(4, .0011, .0040 if k % 2 else .0028), .0008, 0, c=G3, g=.8, unten=False, woelb=.0008)).t(.0334, 0, .0146).r(0, 0, q)), art=GOLD, w=.8, nur=('voll', 'pc'))
    # drehender Strahlenkranz mit Stein in der Mitte
    t = s.teil(f'Kranz{i}', (sx * ex, sy * ey, 0), [('d', 2, .22 * sx * sy)]); s.dazu(kranz(je(16, 16, 8), .0120, .0262, .0030, .0150, .0016, G3, .0).t(sx * ex, sy * ey, 0), t, GOLD, w=1.2)
    fassung_stein(s, .0118, EIS, sx * ex, sy * ey, .0195, p=i * .25, n=je(10, 8, 6), krallen=je(6, 6, 4))
    # Ranken und Blätter laufen in beide Leisten, Spitze zeigt nach außen
    for d_ in (0, 1):
        z = M(); v = 1 if d_ == 0 else -1
        z += ranke([(-.040, .010, .013), (-.062, .021, .017), (-.092, .016, .020), (-.120, .002, .021), (-.150, .004, .019), (-.178, .012, .016)], .0036, .0010)
        z += ranke([(-.082, .017, .019), (-.094, .030, .018), (-.110, .033, .017), (-.118, .026, .017), (-.112, .020, .018)], .0022, .0013) + ranke([(-.118, .003, .021), (-.130, -.012, .021), (-.146, -.014, .020), (-.150, -.006, .020), (-.143, -.002, .020)], .0020, .0012)
        z += kugel(.0027, (-.112, .020, .0185), G3, 10, 7) + kugel(.0024, (-.143, -.002, .0205), G3, 10, 7) + kugel(.0022, (-.180, .0125, .0165), G3, 10, 7)
        for x_, y_, l_, w_ in ((-.052, .016, .030, 62), (-.066, .020, .027, 118), (-.088, .014, .028, 100), (-.104, .008, .024, 62), (-.128, .002, .022, 118), (-.150, .004, .018, 72), (-.160, .006, .018, 112)): z += blatt(l_, l_ * .27, zack=je(5, 4, 2), dick=.0015).r(0, 0, w_).t(x_, y_, .0155)
        z = z if d_ == 0 else z.mat([[0, 1, 0], [1, 0, 0], [0, 0, 1]]); s.dazu(S2(z), art=GOLD, w=.75)
    sp = blatt(.050, .0125, zack=5, dick=.002).r(0, 0, -45).t(.028, .028, .008) + blatt(.034, .0090, zack=4, dick=.0015).r(0, 0, -17).t(.018, .036, .007) + blatt(.034, .0090, zack=4, dick=.0015).r(0, 0, -73).t(.036, .018, .007) + kugel(.0034, (.0590, .0590, .0165), G3, 12, 8); s.dazu(S2(sp), art=GOLD, w=.9)


def krone(s):
    y = H / 2 + BR * .62
    # Sockel: Kartusche mit Email, darüber eine liegende Mondsichel als Wiege
    a = np.linspace(0, np.pi, je(41, 27, 13)); form = np.vstack([np.stack([np.cos(a) * .088, np.sin(a) * .040 - .004], 1), [[-.098, -.012], [-.060, -.022], [0, -.026], [.060, -.022], [.098, -.012]]]); k = platte(form, .020, .004, c=G1, g=.6, unten=False); rnd = np.vstack([form, form[:1]]); k += rohr(np.c_[rnd * [.965, .93], np.full(len(rnd), .0205)], .0019, je(8, 6, 4), geschlossen=True, c=G3, g=.75); s.dazu(k.t(0, y, .004), art=GOLD)
    e = platte(form * [.90, .80], .003, .0012, c=NACHT, g=.95, unten=False); s.dazu(e.t(0, y, .0232), art=EMAIL)
    for x_, y_, r_, n_ in ((0, .004, .0125, 8), (-.034, .010, .0062, 4), (.034, .010, .0062, 4), (-.020, -.010, .0034, 4), (.020, -.010, .0034, 4), (-.052, -.002, .0046, 4), (.052, -.002, .0046, 4), (-.045, .017, .0028, 4), (.045, .017, .0028, 4), (-.068, -.006, .0030, 4), (.068, -.006, .0030, 4)): s.dazu(platte(stern2d(n_, r_ * .28, r_), .001, 0, c=G3, g=.8, unten=False, woelb=.001).t(x_, y + y_, .0262), art=GOLD, w=.7)
    m = platte(mond2d(.052, .42, 30) @ rot(0, 0, 90)[:2, :2].T, .012, .0035, c=G3, g=.75, unten=True, woelb=0); s.dazu(m.t(0, y + .064, .012), art=GOLD, w=1.2)
    # Armillarsphäre: drei Ringe mit Gradteilung, Kernstern aus Kristall
    c = (0, y + .070, .020)
    for i, (r_, b_, ax, v_, n_) in enumerate(((.0560, .0044, (0, .55), .50, 72), (.0470, .0038, (62, -.45), -.72, 60), (.0385, .0032, (-58, .85), 1.0, 48))):
        q = np.array([[-.0011, -b_], [.0011, -b_], [.0011, b_], [-.0011, b_]]) if L.stufe != 'voll' else recht2d(.0024, b_ * 2, .0009); an = np.linspace(0, TAU, je(81, 49, 21)); g = rohr(np.stack([np.cos(an) * r_, 0 * an, np.sin(an) * r_], 1), 1.0, quer=q, up=(0, 1, 0), geschlossen=True, c=G1, g=.7, runde=False)
        for y_ in (b_, -b_): g += rohr(np.stack([np.cos(an) * r_, 0 * an + y_, np.sin(an) * r_], 1), .0007, je(6, 4, 3), geschlossen=True, c=G3, g=.8) if L.stufe != 'q' else M()
        nt = je(n_, n_ // 2, 12); g += sum((quader(.0012, b_ * (1.5 if j % 6 == 0 else .9), .0006, f=0, c=G3, g=.8).t(0, 0, r_ + .0012).r(0, j * 360 / nt, 0) for j in range(nt)), M()); g += kugel(.0033, (r_, 0, 0), G3, 12, 8) + kugel(.0033, (-r_, 0, 0), G3, 12, 8)
        bew = [('d', 1, v_)]; t0 = s.teil(f'RingT{i}', c, [('s', 3, .10, .07, i * .3), ('s', 5, .08, .05, i * .4)] if i else [('s', 5, .05, .06, 0)]); t = s.teil(f'Ring{i}', c, bew, e=t0)
        s.T[t0]['b'] = [list(x) for x in ([('s', 3, .10, .07, i * .3), ('s', 3, np.radians(ax[0]), 0, .25)] if i else [('s', 5, .10, .06, 0), ('s', 3, .35, 0, .25)])]
        s.dazu(g.t(*c), t, GOLD, w=1.6)
    t = s.teil('Kern', c, [('d', 1, .9), ('s', 6, .06, .35, 0)]); st = M()
    for i, d in enumerate([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)] + [(x, y_, z) for x in (-1, 1) for y_ in (-1, 1) for z in (-1, 1)]):
        d = V(*d); d /= np.linalg.norm(d); l = .0225 if i < 6 else .0140; b = .0062 if i < 6 else .0050; u = np.cross(d, V(.3, .9, .1)); u /= np.linalg.norm(u); w_ = np.cross(d, u); q = np.arange(4) * np.pi / 2; F0 = [u * np.cos(k) * b + w_ * np.sin(k) * b + d * .004 for k in q]
        P = np.array([x for k in range(4) for x in (F0[k], F0[(k + 1) % 4], d * l)]); fn = np.cross(P[1::3] - P[::3], P[2::3] - P[::3]); fn /= np.linalg.norm(fn, axis=1, keepdims=True); st += M(P, np.repeat(fn, 3, 0), None, np.tile(lin(EIS), (12, 1)) * np.repeat(.75 + .5 * R.random((4, 1)), 3, 0), np.ones(12), np.arange(12).reshape(-1, 3))
    s.dazu(st.t(*c), t, KRISTALL, p=.5, w=3, starr=True); s.dazu(scheinkarte(.085, '#2f8fa0').t(*c), 0, SCHEIN, p=0.0, starr=True); s.schein = c
    s.dazu(ringrohr(.0598, .0015, G3, je(72, 48, 20), je(8, 6, 4), .8).t(*c), 0, GOLD)   # stehender Bogen, trägt die Spitze
    s.dazu(kugel(.0052, (0, y + .070 + .0615, .020), G3, 14, 10) + dreh([(.0012, 0), (.0035, .003), (.0015, .007), (.0026, .010), (0, .022)], 12, c=G3, g=.8).t(0, y + .1345, .020), 0, GOLD)
    # Schwingen aus Blättern und Ranken zu beiden Seiten, Kettchen mit Sternen
    for v in (1, -1):
        z = M()
        for j, (x_, y_, l_, w_) in enumerate(((.072, .012, .062, -38), (.088, .004, .058, -56), (.102, -.003, .052, -72), (.114, -.008, .044, -88), (.066, .024, .050, -18))): z += blatt(l_, l_ * .22, .7, zack=je(6, 5, 3), dick=.002).r(0, 0, w_).t(x_, y_, .012 - j * .0012)
        z += ranke([(.090, -.006, .014), (.125, .002, .020), (.158, -.004, .021), (.190, -.012, .018), (.222, -.008, .015), (.250, -.012, .012)], .0040, .0010) + schnecke(.0125, 1.5, .0026, seite=1, start=2.2).t(.262, -.006, .004)
        for x_, y_, l_, w_ in ((.140, .000, .028, -60), (.160, -.004, .026, -118), (.184, -.010, .024, -62), (.206, -.010, .022, -116), (.232, -.010, .018, -66)): z += blatt(l_, l_ * .26, zack=je(5, 4, 2), dick=.0015).r(0, 0, w_).t(x_, y_, .014)
        s.dazu(z.s_(v, 1, 1).t(0, y, 0), art=GOLD, w=.8)
        t = s.teil('Pendel' + ('L' if v < 0 else 'R'), (v * .1115, y - .004, .024), [('s', 5, .20, .31, .2 * v), ('s', 3, .10, .23, 0)]); p_ = kette((v * .1115, y - .004, .024), (v * .1115, y - .030, .024), je(6, 6, 3)); p_ += platte(stern2d(8, .0032, .0080, .0056), .0022, .0006, c=G3, g=.8, woelb=.0014).t(v * .1115, y - .038, .0228); s.dazu(p_, t, GOLD, w=1.5)


def fuss(s):
    y = -H / 2 - BR * .5; n = 7
    a = np.linspace(-1, 1, je(41, 27, 13)); bg = lambda x: -.018 + .012 * (x / .15) ** 2; form = np.vstack([np.stack([a * .165, bg(a * .165) - .012], 1), np.stack([a[::-1] * .165, np.full(len(a), .010)], 1)])
    k = platte(form, .015, .004, c=G1, g=.6, unten=False); r = np.vstack([form, form[:1]]); k += rohr(np.c_[r * [.985, .93] + [0, -.0003], np.full(len(r), .0155)], .0015, je(8, 6, 4), geschlossen=True, c=G3, g=.75); s.dazu(k.t(0, y, .004), art=GOLD); e = platte(form * [.965, .80] + [0, -.0012], .002, .0008, c=NACHT, g=.95, unten=False); s.dazu(e.t(0, y, .0182), art=EMAIL)
    for i in range(n):
        x = (i - 3) * .0415; yy = y + bg(x) + .010 + (.002 if i == 3 else 0); r_ = .0165 if i == 3 else .0118; t = s.teil(f'Mond{i}', (x, yy, .024), [('d', 1, .42), ('s', 4, i * TAU / n, 0, .25)]); m = kugel(r_, (0, 0, 0), '#ffffff', 28, 18); hell = .5 + .5 * np.tanh(m.P[:, 2] / r_ * 9); kr = np.clip(rausch(m.P, 420, 4, 2) * .5 + .5, 0, 1); m.C = mix(mix('#0a1840', '#16306e', kr), mix('#c9bfae', PERLE, kr), hell); m.G = np.full(len(m.P), .55); s.dazu(m.t(x, yy, .024), t, EMAIL, w=1.6)
        an = np.linspace(0, TAU, je(33, 21, 11)); g = rohr(np.stack([np.cos(an) * r_ * 1.16, np.sin(an) * r_ * 1.16, 0 * an], 1), r_ * je(.13, .13, .16), je(8, 6, 4), geschlossen=True, c=G3, g=.75)
        if L.stufe != 'q': g += perlkette([(np.cos(q) * r_ * 1.34, np.sin(q) * r_ * 1.34, -.001) for q in np.arange(8) * TAU / 8 + .39], r_ * .13, G3, 6, 5)
        s.dazu(g.t(x, yy, .0215), art=GOLD, w=.9)
    for v in (1, -1):
        z = ranke([(.158, -.004, .012), (.185, .006, .016), (.215, -.002, .017), (.245, .003, .013)], .0036, .0010) + schnecke(.0100, 1.4, .0022, seite=1, start=2.0).t(.256, .006, .003)
        for x_, y_, l_, w_ in ((.165, -.006, .034, -104), (.172, .004, .030, -74), (.198, .004, .022, -60), (.214, -.002, .020, -116), (.232, .001, .016, -70)): z += blatt(l_, l_ * .26, zack=je(5, 4, 2), dick=.0015).r(0, 0, w_).t(x_, y_, .010)
        s.dazu(z.s_(v, 1, 1).t(0, y, 0), art=GOLD, w=.8)
    # hängender Tropfen in der Mitte und zwei kleine daneben
    for x_, l_, r_, f_ in ((0, .030, .0088, EIS), (-.060, .018, .0052, '#9fb8ff'), (.060, .018, .0052, '#9fb8ff')):
        yy = y + bg(x_) - .010; t = s.teil('Tropfen%d' % round(x_ * 1000), (x_, yy, .012), [('s', 5, .16, .27, x_ * 7), ('s', 3, .08, .19, x_ * 3)]); s.dazu(kette((x_, yy, .012), (x_, yy - .012, .012), je(3, 3, 2)) + dreh([(0, .0035), (.0022, .003), (.0030, .0010), (.0022, 0)], 10, c=G3, g=.8).t(x_, yy - .0155, .012), t, GOLD); s.dazu(tropfen(r_, l_, f_, je(8, 8, 6)).t(x_, yy - .0145, .012), t, KRISTALL, p=.3 + x_ * 4, w=3)


def seite(s, v):
    x = v * (W / 2 + BR * .5); n = je(40, 28, 14); b = platte(kreis2d(.0300, n), .012, .003, c=G1, g=.6, unten=False); a = np.linspace(0, TAU, je(41, 29, 15))
    for r_, d_ in ((.0290, .0016), (.0205, .0013)): b += rohr(np.stack([np.cos(a) * r_, np.sin(a) * r_, 0 * a + .0125], 1), d_, je(8, 6, 4), geschlossen=True, c=G3, g=.75)
    for o in (1, -1):
        for w_, l_ in ((0, .042), (30, .032), (-30, .032)): b += blatt(l_, l_ * .24, zack=je(5, 4, 2), dick=.0015).r(0, 0, w_ + (0 if o > 0 else 180)).t(np.sin(np.radians(-w_)) * .024 * o, np.cos(np.radians(w_)) * .024 * o, .008)
    s.dazu(b.t(x, 0, .003), art=GOLD, w=.9); em = platte(kreis2d(.0200, n), .002, .0006, c=NACHT, g=.95, unten=False); s.dazu(em.t(x, 0, .0148), art=EMAIL)
    if v < 0:   # Sonne
        t = s.teil('Sonne', (x, 0, .018), [('d', 2, -.16)]); s.dazu(kranz(je(16, 16, 8), .0085, .0185, .0021, .0170, .0014, G3).t(x, 0, 0), t, GOLD, w=1.3); s.dazu(kugel((.0088, .0088, .0045), (x, 0, .0185), '#ffd76a', 20, 12), art=GLUT, p=.2)
    else:   # Mond mit umlaufendem Stern
        s.dazu(platte(mond2d(.0135, .45, 24) @ rot(0, 0, 200)[:2, :2].T, .003, .0010, c=PERLE, g=.8, unten=False).t(x, 0, .0168), art=SILBER, w=1.3); t = s.teil('Mondstern', (x, 0, .018), [('d', 2, .35)]); s.dazu(platte(stern2d(4, .0014, .0052), .0014, .0003, c='#ffffff', g=.9, unten=False, woelb=.001).t(x + .0155, 0, .0185), t, KRISTALL, p=.7, w=2)


def baue_rahmen():
    s = Stueck('Rahmen', 'Tafelrahmen', 1.0, .030, w=W, h=H, br=BR)
    for fein, nur in ((1, ('voll',)), (0, ('pc', 'q', 'fern'))):   # im Spiel: glatte Leiste, das Schnitzwerk rechnet der Shader (scharf aus jeder Nähe)
        if L.stufe not in nur: continue
        a, e = leisten(W, H, fein); s.dazu(a, art=GOLD, q=0.0 if fein else 1.0, w=.55, starr=L.stufe == 'pc'); s.dazu(e, art=EMAIL, p=e.U[:, 0], q=1.0, w=.5, starr=L.stufe == 'pc')
    if L.stufe != 'fern':
        um = 2 * (W + H); xm = (KEHLE[0] + KEHLE[1]) / 2; na, nb = 13, 10   # Sterne in der Emailkehle, dazwischen Punkte
        for k, (lg, c) in enumerate(((W, H), (H, W), (W, H), (H, W))):
            n = na if lg == W else nb
            for i in range(n * 2 - 1):
                a = ((i + 1) / (2 * n) - .5) * lg; st = i % 2 == 0
                if L.stufe == 'q' and not st: continue
                g = platte(stern2d(8 if L.stufe != 'q' else 4, .0016, .0052, .0036) if st else kreis2d(.0011, 6), .0010, 0, c=G3, g=.85, unten=False, woelb=.0009 if st else 0); s.dazu(g.t(a, -c / 2 - xm, .0022).r(0, 0, k * 90), art=GOLD, w=.7)
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))): ecke(s, i, sx, sy)
    krone(s); fuss(s); seite(s, -1); seite(s, 1)
    # Himmelsscheibe hinter dem Glas und Rückseite
    b = .004; s.dazu(M(np.array([[-W / 2 - b, -H / 2 - b, -.010], [W / 2 + b, -H / 2 - b, -.010], [W / 2 + b, H / 2 + b, -.010], [-W / 2 - b, H / 2 + b, -.010]]), np.tile([0, 0, 1.], (4, 1)), None, np.tile(lin(NACHT), (4, 1)), None, np.array([[0, 1, 2], [0, 2, 3]])), art=SCHEIBE, starr=True)
    q = [W / 2 + BR, H / 2 + BR]; s.dazu(M(np.array([[-q[0], -q[1], -.0102], [q[0], -q[1], -.0102], [q[0], q[1], -.0102], [-q[0], q[1], -.0102]]), np.tile([0, 0, -1.], (4, 1)), None, np.tile(lin('#5a3a18'), (4, 1)), np.full(4, .4), np.array([[0, 2, 1], [0, 3, 2]])), art=EMAIL, starr=True)
    s.dazu((platte(stern2d(16, .055, .20, .13), .004, .001, c=G1, g=.6, unten=False, woelb=.006) + ringrohr(.235, .005, G1, 48, 6)).r(0, 180, 0).t(0, 0, -.0166), art=GOLD, w=.3, nur=('voll', 'pc', 'q'))
    for i in range(18): s.dazu(karo(.0010 + .0009 * R.random(), '#bff6ff' if i % 3 else '#ffe2a0'), art=STAUB, p=(i + .5) / 18, starr=True)
    return s

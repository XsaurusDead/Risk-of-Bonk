"""Kettenpfeiler, Kettenanker, Kettenvorhang, Seelenkäfig, Dornenbogen, Klauenfackel und Klauenbecken."""
from kern import *
from m_gebein import _laterne

GK = 'Eisen und Ketten'


def _pfeilerfuss(b, h, seed, farben=SAND, n=8):
    """Achteckiger Sockel aus Quadern mit Gesims und Eisenreif."""
    Q = vieleck(n, b / 2 / np.cos(np.pi / n), 180 / n); s_ = 2 * b / 2 * np.tan(np.pi / n); m = leiste(Q, [(.16, -.2), (.16, .30), (.04, .46), (-.04, .46)], 'stein', farben[1], dl=.6)
    m = m + (summe(wandstueck(s_ - .08, h - .46, 2, s_ * .62, seed + i, farben, .06, z=b / 2 - .07).t(0, .46, 0).r(0, i * 360 / n, 0) for i in range(n)) if nah() else M()) + leiste(vieleck(n, b / 2 / np.cos(np.pi / n) - .06, 180 / n), [(0, .2), (0, h)], 'stein', KERN if nah() else FUGE) + leiste(Q, [(-.08, h - .02), (.10, h + .06), (.14, h + .22), (.02, h + .34), (-.16, h + .40)], 'stein', farben[2], deckel=farben[2], dl=.6)
    return m


@modell('Kettenpfeiler', 'Kettenpfeiler', GK, stufen=2, ao=.6, note='Pfeiler aus schwarzem Basalt, von armdicken Ketten umschlungen und von Eisenreifen gehalten; Drachenmasken blicken nach vorn und hinten, aus den Rissen glüht es. Grundfläche 2,4 m, 9,8 m hoch.')
def kettenpfeiler(a):
    a += _pfeilerfuss(2.3, 1.25, 11); R0, R1, y0, y1 = .80, .72, 1.55, 8.55; g = rng(12)
    # Schaft: acht Basaltsäulen um einen glühenden Kern
    n = 8; a += dreh([(.52, y0 - .1), (.50, (y0 + y1) / 2), (.52, y1 + .1)], voll_(je(voll=14, pc=9, q=6, pcf=5, qf=4)), 'lava', None, 0, skal=sk('lava', .6)).stoff('lava')
    for i in range(n if nah() else 6): w = (i + .5) * TAU / (n if nah() else 6); r = (.245 if nah() else .42) * g.uniform(.95, 1.03); a += saeule(y1 - y0 + .2, r, 6 if nah() else 5, 700 + i, y0=y0 - .1, fein=.55, fuss=0, fugen=pc_()).t(np.cos(w) * .53, 0, np.sin(w) * .53)
    for y, h in ((1.62, .42), (4.70, .52), (8.10, .40)):
        a += dreh([(.86, y), (.95, y + .05), (.95, y + h - .05), (.86, y + h)], voll_(je(voll=32, pc=20, q=12, pcf=7, qf=6)), 'eisen', FE, .5, hart=30, laengs=False, skal=.12 if nah() else .3).stoff('glanz')
        if nah():
            for yy in (y + .03, y + h - .03): a += dreh([(.94, yy - .035), (1.0, yy), (.94, yy + .035)], voll_(je(voll=32, pc=20, q=12)), 'metall', AU, 1., hart=60, laengs=False).stoff('glanz')
            if pc_(): a += nagelreihe([(np.sin(w) * .955, y + h / 2, np.cos(w) * .955) for w in ()], .04)
            for w in range(0, 360, 45 if pc_() else 90): a += edelglut(.17, .24, .06).t(0, y + h / 2, .955).r(0, w + 22.5, 0)
    # Kette: anderthalb Umläufe unten, anderthalb oben, dazwischen hinter die Maske
    for y_a, y_b, ph, um in ((2.30, 4.55, 40, 1.55), (5.45, 7.95, 200, 1.55)):
        t = np.linspace(0, 1, 30); w = np.radians(ph) + t * um * TAU; k = 1.02; P = np.stack([np.sin(w) * k, y_a + (y_b - y_a) * t, np.cos(w) * k], 1)
        a += kettenweg(P, .62, .40, .095, FE, 7, int(ph)) if nah() else kettenweg(P[::3], .62, .40, .095, FE)
    # Drachenmasken
    for w in ((0, 180) if pc_() else (0,)):
        a += drachenkopf('kopf', .42, FE, FEH, tris=dict(voll=15000, pc=2600, q=900, pcf=160, qf=110), b=.30, hz=.7).s_(1.12).r(6, 0, 0).t(0, 5.02, 1.0).r(0, w, 0)
    # Kapitell: umgekehrte Säulenstümpfe
    q = vieleck(8, .92, 22.5); a += leiste(q, [(-.06, 8.46), (.04, 8.56), (.10, 8.72), (.42, 9.12), (.50, 9.16), (.50, 9.44), (.38, 9.52), (.38, 9.8)], 'stein', SAND[2], deckel=SAND[1], dl=.6)
    if nah():
        a += goldband(vieleck(8, 1.42, 22.5), 9.20, .07, .03) + summe(dorn(.75, .20, .16, FE, True, .30).r(155, 0, 0).t(0, 9.10, 1.10).r(0, i * 45, 0) for i in range(8))
        for i in range(je(voll=8, pc=4, q=0)): a += klaue(.20, FE).t(0, 1.60, .92).r(0, i * 360 / je(voll=8, pc=4, q=4) + 22.5, 0)
        funken(a, 0, 2, 0, 3.2, 4, .018, .9, 6, 3)
    a.licht.append((0, 5.2, 1.8)); a.licht.append((0, 2.2, 1.4))


@modell('Kettenanker', 'Kettenanker', GK, stufen=2, ao=.5, boden=False, note='Drachenmaske an der Wand mit einem Ring im Maul, von dem zwei schwere Ketten zur Decke gespannt sind; der Ring zittert. Wandteil: Rückseite z = 0, Schild 2,9 m breit, Ketten enden 9,6 m hoch und 3,2 m vor der Wand.')
def kettenanker(a):
    Y = 3.0; S6 = sg.Polygon([(0, -1.75), (.95, -1.05), (1.45, .15), (1.15, 1.35), (.45, 1.60), (0, 1.95), (-.45, 1.60), (-1.15, 1.35), (-1.45, .15), (-.95, -1.05)]); a += platte_(S6, .30, FED, 'eisen', .45, 'vr', .22).stoff('glanz').t(0, Y, .15)
    if nah(): P = np.array(S6.exterior.coords)[:-1][::-1]; a += rahmen(P, [(-.16, .30), (-.13, .40), (.0, .42), (.04, .30)], 'eisen', FE, .5, zu=True).stoff('glanz').t(0, Y, 0) + rahmen(P, [(-.22, .30), (-.20, .345), (-.16, .345)], 'metall', AU, 1., zu=True).stoff('glanz').t(0, Y, 0)
    if pc_(): a += summe(nagel(.055, AU).t(p[0] * .93, Y + p[1] * .93, .41) for p in P)
    a += drachenkopf('kopf', .42, FE, FEH, tris=dict(voll=22000, pc=5200, q=1400, pcf=260, qf=180), b=.26, hz=.8).s_(1.22).r(4, 0, 0).t(0, Y + .30, 1.05)
    if nah():
        for s in (-1, 1): a += summe((dorn(.62, .20, .14, FE, True, .12).r(0, 0, -s * (62 + 26 * i)).t(s * (1.22 - .12 * i * i * .5), Y + .85 - .62 * i, .30) for i in range(3)))
    p = A3(0, Y - .40, 2.12); R = .62; k = M(); t = np.linspace(0, TAU, je(voll=33, pc=21, q=13, pcf=9, qf=8)); k = k + rohr(np.stack([np.cos(t) * R, p[1] - R * .72 + np.sin(t) * R, p[2] - np.sin(t) * R * .25], 1), .095, voll_(je(voll=12, pc=8, q=5, pcf=3, qf=3)), 'eisen', FE, .55, geschlossen=True).stoff('glanz')
    for s in (-1, 1): k = k + kettenweg([p + [s * .50, -R * .72 + .36, .02], p + [s * .85, 2.0, .22], (s * 1.35, 9.6, 3.2)], .56, .36, .085, FE, 6, 40 + s)
    a.teil(k, (0, 9.6, 3.2), pendelt(.55, 7, (0, 0, 1))) if nah() else a.__iadd__(k)
    if nah(): a += kugel(.16, voll_(8), 'gluehen', None) if False else M()
    a.licht.append((0, Y + .2, 2.6))


@modell('Kettenvorhang', 'Kettenvorhang', GK, stufen=2, ao=.3, boden=False, note='Eisenbalken unter der Decke, daran elf Ketten mit Haken, Gewichten, Schädeln und Glutlaternen; jede schwingt für sich. 4,6 m breit, Balken auf 9,4 m, unterster Haken 2,9 m über dem Boden.')
def kettenvorhang(a):
    Y = 9.4; a += quader(4.7, .34, .30, 'eisen', .03 if nah() else 0, c=FE, g=.5, skal=.2).stoff('glanz').t(0, Y, 0)
    for s in (-1, 1):
        a += (drachenkopf('kopf', .42, FE, FEH, tris=dict(voll=6000, pc=1500, q=420, pcf=120, qf=80), b=.3, hz=.6).s_(.42).r(0, s * 90, 0).t(s * 2.45, Y + .02, 0) if nah() else M()) + kettenweg([(s * 1.6, Y + .15, 0), (s * 1.6, Y + 1.3, 0)], .42, seed=5)
        if nah(): a += summe(reif(.24, .12, .02, FE, 0, voll_(4)).r(0, 45, 0).r(0, 0, 90).t(s * x, Y, 0) for x in (.55, 1.6)) if False else goldleiste(4.4, .05, .03).t(0, Y + s * .11, .16)
    g = rng(9); L = [5.4, 3.6, 6.3, 4.6, 3.1, 5.8, 3.4, 6.0, 4.3, 5.2, 3.8] if S.art != 'q' else [5.4, 3.6, 6.3, 4.6, 3.1, 6.0, 4.3, 5.2]; n = len(L)
    for i, l in enumerate(L):
        if fern() and i % 2: continue
        x = -2.1 + 4.2 * i / (n - 1); z = .10 * (1 if i % 2 else -1); gl = (.40 if i % 3 else .54) * je(voll=1, pc=1, q=1.4); m = haengekette(l, gl, 50 + i, gold=8 if pc_() else 0); art = i % 4; u = -l - .04
        if art == 0: A = spline([(0, u + .1, 0), (0, u - .16, 0), (.16, u - .42, 0), (.42, u - .44, 0), (.58, u - .20, 0), (.60, u - .02, 0)], je(voll=6, pc=4, q=2, pcf=1, qf=1)); m = m + rohr(A, lambda t: .062 * (1 - .8 * t ** 2), voll_(je(voll=10, pc=7, q=5, pcf=3, qf=3)), 'eisen', FEH, .6).stoff('glanz')
        elif art == 1: m = m + (dreh([(0, u - .95), (.10, u - .80), (.27, u - .62), (.27, u - .24), (.18, u - .12), (.06, u - .04), (0, u)], voll_(je(voll=16, pc=10, q=7, pcf=5, qf=4)), 'eisen', FE, .5, hart=30, laengs=False, skal=.2).stoff('glanz') + (summe(dorn(.20, .10, .10, FE, False, 0).r(90, 0, 0).t(0, u - .42, .25).r(0, w, 0) for w in range(0, 360, 60)) if pc_() else M()))
        elif art == 2: m = m + _laterne(.62).t(0, u + .08, 0); a.licht.append((x, Y + u - .6, z))
        else: m = m + _kleinschaedel(1.5).t(0, u - .80, 0)
        a.teil(m.t(x, Y - .12, z), (x, Y - .12, z), pendelt(g.uniform(1.6, 3.6), int(g.integers(2, 5)), (g.uniform(.4, 1), 0, g.uniform(.3, 1)), ph=g.uniform())) if nah() else a.__iadd__(m.t(x, Y - .12, z))


def _kleinschaedel(s, mit=True):
    from m_natur import _schaedel
    m = skulptur('schaedelg' if s > 3 else 'schaedel', _schaedel(), (-0.24, -0.04, -0.28), (0.24, 0.50, 0.30), 0.0058, dict(voll=9000, pc=2600, q=900, pcf=220, qf=170) if s > 3 else dict(voll=5000, pc=900, q=260, pcf=60, qf=44), 'knochen', lambda P, N: rampe(KNOCHEN, np.clip(.50 + .34 * N[:, 1] + .8 * (P[:, 1] - .24) + .16 * rauschen(P, 9, 4, 2), 0, 1)), mat='atlas', b=.24 * (1 if s > 3 else je(voll=1, pc=1.6, q=3)))
    for t in (-1, 1): m = m + (horn([(t * .112, .395, -.01), (t * .20, .44, -.04), (t * .30, .48, .0), (t * .30, .62, .05)], .045, HORN, voll_(je(voll=12, pc=7, q=4)), seg=je(voll=6, pc=4, q=2)) if nah() and mit else M()) + kugel(.034 if s < 3 else .042, voll_(je(voll=10, pc=6, q=4, pcf=3, qf=3)), 'weiss', '#ff8a24').stoff('gluehen').t(t * .075, .236, .115)
    return m.s_(s, s, s)


SEELE = ('#d8fff0', '#58f0b8', '#12a878')
@modell('Seelenkaefig', 'Seelenkäfig', GK, stufen=2, ao=.35, boden=False, note='Mannshoher Käfig mit Krone aus Dornen, darin kreist eine gefangene Seele aus grünem Licht. Aufhängung im Ursprung, 6,2 m lang (3 m Kette, 3,2 m Käfig), schwingt langsam.')
def seelenkaefig(a):
    m = haengekette(3.0, .56, 7, gold=5 if pc_() else 0); Y = -3.0; k = je(voll=12, pc=10, q=8, pcf=6, qf=5); vo = voll_(je(voll=32, pc=20, q=12, pcf=7, qf=6)); r = .92
    m = m + dreh([(0, Y), (.12, Y - .02), (.16, Y - .14), (.10, Y - .24), (.30, Y - .34), (.62, Y - .52), (r + .06, Y - .82), (r + .10, Y - .92), (r, Y - .98), (0, Y - .90)], vo, 'eisen', FE, .5, hart=30, laengs=False, skal=.2).stoff('glanz')
    for y, h, d in ((Y - 1.02, .10, .05), (Y - 1.95, .13, .05), (Y - 2.86, .16, .07)):
        m = m + dreh([(r - .03, y), (r + d, y - .02), (r + d, y - h + .02), (r - .03, y - h)], vo, 'eisen', FE, .5, hart=30, laengs=False, skal=.3).stoff('glanz')
        if pc_(): m = m + dreh([(r + d - .005, y - h * .28), (r + d + .025, y - h * .5), (r + d - .005, y - h * .72)], vo, 'metall', AU, 1., hart=60, laengs=False).stoff('glanz')
    for i in range(k):
        w = (i + .5) * 360 / k; A = [(0, Y - .92, r), (0, Y - 1.45, r + .05), (0, Y - 2.4, r + .05), (0, Y - 2.95, r)]; m = m + rohr(spline(A, je(voll=4, pc=2, q=1, pcf=1, qf=1)) if nah() else np.array(A)[[0, 3]], .042 if nah() else .06, voll_(je(voll=8, pc=5, q=4, pcf=3, qf=3)), 'eisen', FEH if i % 2 else FE, .55, zu=False).stoff('glanz').r(0, w, 0)
        if nah(): m = m + dorn(.55 if i % 2 else .36, .13, .09, FE, True, -.14).t(0, Y - .86, r + .02).r(0, w, 0) + dorn(.40, .12, .09, FE, False, .30).r(172, 0, 0).t(0, Y - 2.96, r - .02).r(0, w, 0)
    m = m + dreh([(0, Y - 3.22), (.10, Y - 3.18), (.30, Y - 3.02), (r - .02, Y - 2.94), (r - .02, Y - 2.88), (0, Y - 2.86)], vo, 'eisen', FED, .5, hart=30, laengs=False, skal=.3).stoff('glanz')
    mo = pendelt(2.2, 2, (.6, 0, 1)); a.teil(m, (0, 0, 0), mo) if nah() else a.__iadd__(m)
    # Seele: kreisende Schleier um einen hellen Kern
    p = (0, Y - 1.95, 0); c = kristall(.20, .95, je(voll=8, pc=6, q=5, pcf=4, qf=4), 'gruen', SEELE[0]).t(*p); a.teil(c, p, Motion('starr', spin=2, bob=.16, bob_c=2)) if nah() else a.__iadd__(c)
    for i in range(je(voll=3, pc=3, q=2, pcf=0, qf=0)):
        t = np.linspace(0, 1, je(voll=30, pc=16, q=8)); w = i * TAU / 3 + t * 4.2; R = .22 + .44 * np.sin(np.pi * np.clip(t * .9 + .05, 0, 1)); A = np.stack([np.cos(w) * R, -.80 + 1.7 * t, np.sin(w) * R], 1); b = rohr(A, lambda u: .15 * np.sin(np.pi * np.clip(u * .96 + .02, 0, 1)) ** .8 * (1 - .45 * u) + .003, voll_(je(voll=8, pc=5, q=3)), 'weiss', None, 0, quer=None, zu=False); b.C = rampe(SEELE[::-1], np.clip((b.P[:, 1] + .8) / 1.7, 0, 1)); a.teil(b.stoff('gruen').t(*p), p, Motion('starr', spin=3 if i % 2 == 0 else -2, bob=.10, bob_c=3, ph=i / 3))
    if nah(): funken(a, 0, Y - 2.6, 0, 1.6, 4, .02, .5, 3, 3)
    a.licht.append(p)


@modell('Dornenbogen', 'Dornenbogen', GK, stufen=2, ao=.5, note='Spitzbogen aus zwei geschmiedeten Klingen, nach innen und außen mit Dornen besetzt, am Scheitel ein glühendes Auge. Für Gänge von 9,6 m Breite: lichte Weite 8,8 m, 9,5 m hoch.')
def dornenbogen(a):
    Z = spitzbogen(4.55, 9.1, 2.2, je(voll=16, pc=11, q=7, pcf=4, qf=3)); prof = [(-.34, 0), (-.05, .24), (.30, .16), (.42, 0), (.30, -.16), (-.05, -.24), (-.34, 0)]
    P3, sb = bogenlaenge(np.c_[Z, np.zeros(len(Z))]); a += rahmen(Z, prof, 'eisen', FE, .5).stoff('glanz')
    if nah():
        for z in (-1, 1): a += rahmen(Z, [(.16, z * .20), (.19, z * .245), (.25, z * .23), (.27, z * .175)][::z], 'metall', AU, 1.).stoff('glanz')
    f = lambda t: (np.array([np.interp(t * sb[-1], sb, P3[:, i]) for i in range(2)]), norm(np.array([np.interp(min(1, t + .01) * sb[-1], sb, P3[:, i]) - np.interp(max(0, t - .01) * sb[-1], sb, P3[:, i]) for i in range(2)])))
    k = je(voll=26, pc=26, q=16, pcf=8, qf=6)
    for i in range(k):
        t = .07 + .86 * (i + .5) / k; p, T = f(t); n = A3(-T[1], T[0]); n = n if n @ (p - A3(0, 4.5)) > 0 else -n; gross = i % 2 == 0; y = p[1]
        if abs(t - .5) > .03: l = (1.05 if gross else .62) * (1.15 - .5 * abs(2 * t - 1)); w = np.degrees(np.arctan2(-n[0], n[1])); a += dorn(l, .26, .17, FE, nah() and gross, .0).r(0, 0, w).t(p[0] + n[0] * .32, p[1] + n[1] * .32, 0)
        if y > 3.4 and abs(t - .5) > .06 and not fern(): l = .95 if gross else .5; w = np.degrees(np.arctan2(n[0], -n[1])); a += dorn(l, .20, .14, FEH if gross else FE, False, .0).r(0, 0, w).t(p[0] - n[0] * .28, p[1] - n[1] * .28, 0)
    for s in (-1, 1):
        a += _pfeilerfuss(1.25, .85, 60 + s, n=6).t(s * 4.55, 0, 0)
        if nah(): a += klaue(.24, FE).t(s * 4.55, 1.15, .30) + klaue(.24, FE).r(0, 180, 0).t(s * 4.55, 1.15, -.30) + reif(.40, .30, .06, FE, 1.20, voll_(je(voll=20, pc=12, q=8))).t(s * 4.55, 0, 0)
        a += kettenweg([(s * 4.35, 4.9, .15), (s * 2.6, 3.95 + 1.3, .25), (s * .9, 7.4, .2), (0, 8.35, .1)], .42, gold=6 if pc_() else 0, seed=61 + s) if False else M()
    # Auge am Scheitel
    q = (0, 8.62, 0); a += (dreh([(.62, -.20), (.78, -.10), (.78, .10), (.62, .20)], voll_(je(voll=28, pc=18, q=11, pcf=7, qf=6)), 'eisen', FE, .5, hart=30, laengs=False, skal=.2).stoff('glanz') + (summe(dorn(.42, .18, .12, AU, False, 0).t(0, .74, 0).r(0, 0, w) .r(90, 0, 0) for w in range(0, 360, 45)) if nah() else M())).r(90, 0, 0).t(*q)
    for z in (-1, 1) if nah() else (1,): a.teil((_auge(.58) if z > 0 else _auge(.58).r(0, 180, 0)).t(*q), q, Motion('starr', smin=.97, smax=1.05, s_c=4)) if nah() else a.__iadd__(_auge(.58).t(*q))
    if nah(): k_ = haengekette(1.1, .36, 66) + _laterne(.7).t(0, -1.05, 0); a.teil(k_.t(0, 7.75, 0), (0, 7.75, 0), pendelt(3.2, 2, (1, 0, .4)))
    a.licht.append((0, 6.0, 0)); a.licht.append((0, 8.6, 1.0))


def _auge(r):
    """Glühendes Drachenauge nach +z, Pupille als Schlitz."""
    n = je(voll=28, pc=16, q=10, pcf=7, qf=6); m = je(voll=8, pc=4, q=3, pcf=1, qf=1); t = np.linspace(0, 1, m + 1); th = np.linspace(0, TAU, n + 1); R, TH = np.meshgrid(t, th, indexing='ij'); P = np.stack([np.cos(TH) * R * r, np.sin(TH) * R * r, r * .55 * np.sqrt(np.clip(1 - R ** 2, 0, 1))], -1).reshape(-1, 3); st = .5 + .5 * np.sin(TH.ravel() * 17 + 3 * np.sin(TH.ravel() * 5)); C = rampe(('#fff4b0', '#ffb030', '#ff5a10', '#6a1004'), np.clip(R.ravel() ** 1.4 + .16 * (st - .5) * R.ravel(), 0, 1)); F = gitter(m + 1, n + 1); N = norm(P * [1, 1, 2.]); o = M(P, N, uv('weiss', P[:, 0], P[:, 1]), C, None, F); fn = np.cross(o.P[F[:, 1]] - o.P[F[:, 0]], o.P[F[:, 2]] - o.P[F[:, 0]])[:, 2]; o.F = np.where((fn < 0)[:, None], F[:, ::-1], F); o = o.stoff('gluehen')
    return o + kugel(r * .30, voll_(je(voll=14, pc=9, q=6, pcf=4, qf=4)), 'obsidian', '#0c0404').s_(.42, 2.05, .5).stoff('obsidian').t(0, 0, r * .50)


@modell('Klauenfackel', 'Klauenfackel', GK, stufen=2, ao=.25, boden=False, note='Eiserner Drachenarm aus der Wand, der eine lodernde Fackel hält. Wandteil: Rückseite z = 0, Flamme 1,3 m vor der Wand, 2,6 m hoch.')
def klauenfackel(a):
    a += platte_(sg.Polygon([(0, -.62), (.34, -.30), (.42, .20), (.22, .52), (0, .78), (-.22, .52), (-.42, .20), (-.34, -.30)]), .14, FED, 'eisen', .45, 'vr', .3).stoff('glanz').t(0, .2, .07)
    if nah(): a += rahmen(np.array([(0, -.62), (.34, -.30), (.42, .20), (.22, .52), (0, .78), (-.22, .52), (-.42, .20), (-.34, -.30)])[::-1], [(-.07, .14), (-.05, .19), (.01, .19), (.03, .13)], 'metall', AU, 1., zu=True).stoff('glanz').t(0, .2, 0) + nagelreihe([(x, y, .15) for x, y in ((0, -.18), (0, .72), (-.22, .42), (.22, .42))], .035)
    A = spline([(0, .22, .10), (0, .10, .38), (0, -.06, .66), (0, .02, .92), (0, .28, 1.12)], je(voll=8, pc=5, q=2, pcf=1, qf=1)); a += rohr(A, lambda t: .19 - .075 * np.sin(np.pi * min(1, t * 1.15)) - .02 * t, voll_(je(voll=20, pc=14, q=8, pcf=5, qf=4)), 'schuppe', FE, .5, skal=.35, up=(1, 0, 0)).stoff('glanz')
    if nah():
        for t in (.22, .42, .62): p, T = auf_weg(A, t); a += dorn(.30, .13, .10, FE, False, .25).r(-28, 0, 180).t(0, p[1] - .10, p[2])
        p, T = auf_weg(A, .16); a += entlang(dreh([(.17, -.07), (.215, -.05), (.215, .05), (.17, .07)], voll_(je(voll=22, pc=14, q=8)), 'metall', AU, 1., laengs=False, hart=30).stoff('glanz'), T).t(*p)
    a += rohr([(0, -.55, 1.34), (0, .95, 1.34)], lambda t: .080 + .045 * t, voll_(je(voll=14, pc=9, q=6, pcf=4, qf=4)), 'eiche', '#6a4a3a', .1, skal=.4)
    a += kugel(.20, voll_(je(voll=18, pc=12, q=7, pcf=5, qf=4)), 'schuppe', FE, .5).s_(.95, 1.45, .62).stoff('glanz').t(0, .36, 1.16)
    for i in range(je(voll=4, pc=4, q=3, pcf=0, qf=0)):   # drei Finger vorn herum, der Daumen dagegen
        s = 1 if i < 3 else -1; y = .16 + .20 * i if i < 3 else .44; K = [(s * .10, y, 1.14), (s * .24, y + .05, 1.26), (s * .22, y + .06, 1.44), (s * .06, y + .03, 1.55), (-s * .07, y - .01, 1.53)]; B = spline(K, je(voll=5, pc=3, q=2)); a += rohr(B, lambda t: .078 * (1 - .40 * t) * (1 + .14 * np.cos(t * 12.6) ** 2), voll_(je(voll=12, pc=8, q=5)), 'schuppe', FEH, .5, skal=.6).stoff('glanz') + horn([K[-1], (-s * .16, y - .04, 1.49), (-s * .20, y - .09, 1.40)], .050, (AUD, AU, AUH, AUH), voll_(je(voll=8, pc=6, q=4)), seg=je(voll=4, pc=3, q=1), mat='glanz')
    k = je(voll=7, pc=6, q=5, pcf=4, qf=3); a += dreh([(.06, .86), (.24, .94), (.31, 1.10), (.26, 1.16), (0, 1.08)], voll_(je(voll=20, pc=12, q=8, pcf=5, qf=4)), 'eisen', FE, .5, hart=30, laengs=False, skal=.4).stoff('glanz').t(0, 0, 1.34)
    if nah(): a += summe(dorn(.42, .11, .07, FE, True, .22).r(16, 0, 0).t(0, 1.08, .27).r(0, i * 360 / k, 0) for i in range(k)).t(0, 0, 1.34)
    feuer(a, 0, 1.12, 1.34, 1.25, .30, 5, 31); 
    if nah(): funken(a, 0, 1.3, 1.34, 1.8, 5, .014, .18, 8, 5)


@modell('Klauenbecken', 'Klauenbecken', GK, stufen=2, ao=.45, note='Eine Drachenklaue bricht aus dem Boden und trägt eine Feuerschale. Grundfläche 2,4 m, Schale 2,6 m hoch, Flamme bis 4,6 m.')
def klauenbecken(a):
    g = rng(21)
    for i in range(je(voll=11, pc=11, q=7, pcf=4, qf=3)): w = i * TAU / je(voll=11, pc=11, q=7, pcf=4, qf=3) + g.uniform(-.2, .2); r = g.uniform(.72, .98); a += saeule(g.uniform(.35, .95), g.uniform(.24, .36), 6, 300 + i, kopf='schraeg' if i % 2 else 'bruch', y0=-.2).r(np.degrees(np.sin(w)) * .16, 0, -np.degrees(np.cos(w)) * .16).t(np.cos(w) * r, 0, np.sin(w) * r)
    a += dreh([(.86, .06), (.55, .20), (0, .30)], voll_(je(voll=20, pc=12, q=7, pcf=5, qf=4)), 'lava', None, 0, skal=sk('lava', .6)).stoff('lava')
    a += rohr(spline([(0, -.1, 0), (.04, .55, -.05), (0, 1.15, 0)], je(voll=6, pc=4, q=2, pcf=1, qf=1)), lambda t: .46 - .20 * np.sin(np.pi * t * .8) + .05 * t, voll_(je(voll=22, pc=14, q=8, pcf=6, qf=5)), 'schuppe', FE, .45, skal=.25).stoff('glanz')
    if nah(): a += reif(.36, .16, .05, FE, .78, voll_(je(voll=24, pc=14, q=9)))
    k = 5
    for i in range(k):
        w = i * 360 / k + 18; B = spline([(0, 1.0, .12), (0, 1.25, .55), (0, 1.75, 1.02), (0, 2.35, 1.10), (0, 2.72, .98)], je(voll=7, pc=4, q=2, pcf=1, qf=1)); f = rohr(B, lambda t: .185 * (1 - .42 * t) * (1 + .16 * np.cos(t * 12.6) ** 2), voll_(je(voll=14, pc=9, q=6, pcf=4, qf=3)), 'schuppe', FE, .5, skal=.4).stoff('glanz') + horn([(0, 2.66, 1.0), (0, 2.95, .92), (0, 3.18, .70), (0, 3.26, .52)], .12, (AUD, AU, AUH, '#fff0b0'), voll_(je(voll=12, pc=8, q=5, pcf=4, qf=3)), mat='glanz', seg=je(voll=5, pc=3, q=2, pcf=1, qf=1))
        if pc_(): f = f + dorn(.24, .10, .08, FE, False, .1).r(75, 0, 0).t(0, 1.75, 1.14) + dorn(.20, .09, .08, FE, False, .1).r(95, 0, 0).t(0, 2.30, 1.18)
        a += f.r(0, w, 0)
    vo = voll_(je(voll=32, pc=20, q=12, pcf=7, qf=6)); a += dreh([(0, 1.42), (.42, 1.50), (.82, 1.86), (.98, 2.30), (1.04, 2.34), (1.04, 2.46), (.92, 2.46), (.80, 2.28), (0, 2.16)], vo, 'eisen', FE, .5, hart=30, laengs=False, skal=.2).stoff('glanz')
    if nah(): a += dreh([(1.02, 2.36), (1.085, 2.40), (1.02, 2.44)], vo, 'metall', AU, 1., hart=60, laengs=False).stoff('glanz')
    a += lavaspiegel(.84, 18, .03, 4, 2.32) if nah() else M(); feuer(a, 0, 2.28, 0, 2.3, .62, 6, 41)
    if nah(): funken(a, 0, 2.6, 0, 2.8, 7, .02, .5, 9, 4)

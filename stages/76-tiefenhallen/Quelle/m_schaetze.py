"""Kristalladern, Gerüste, Aufzug und Einrichtung der Tiefen Hallen."""
from kern import *

def trag(p, q, b=.16, c=EIS, d=None, n=(0, 0, 1)): return balken(p, q, b, d or b, c, n, 0, 'eisen')
def holz(p, q, b=.2, c=HOLZ, n=(0, 0, 1), d=None): return kante(p, q, b, d or b, c, n, 0)
LILA = ('lila', (LIT, LI, LI2)); AQUA = ('aqua', (AQT, AQ, AQ2))
F1, F2 = '#8c8484', '#646470'

def felsen(L, seed):
    """Felsblöcke: L = [(x, y, z, halbe Maße x y z, Drehung)]."""
    return summe(fels((hx, hy, hz_), seed + i, 12, F1 if i % 3 else NAVY, F2, .16, 3.).r(0, w, 0).t(x, y, z) for i, (x, y, z, hx, hy, hz_, w) in enumerate(L))
def buschel(a, L, seed, art, p, puls_=True):
    """Kristallbüschel L, atmet als Ganzes; p = Fuß."""
    m = druse(L, seed, art[0], art[1]); m = m.t(*p) if any(p) else m
    if fern() or not puls_: a += m
    else: a.teil(m, p, pulst(.012, 2 + seed % 2, ph=seed * .31 % 1))
def staub(a, n, bereich, seed, art, h=1.2):
    if fern(): return
    g = rng(seed); (x0, y0, z0), (x1, y1, z1) = bereich
    for i in range(je(voll=n, pc=n, q=max(2, n // 3))): p = (g.uniform(x0, x1), g.uniform(y0, y1), g.uniform(z0, z1)); s = g.uniform(.03, .06); a.teil(kristall(s, s * 3, 4, art[0], art[1][2], .4).t(*p), p, funkelt(h, 2 + i % 3, ph=float(g.uniform())))


@modell('Kristallader_Wand', 'Kristallader in der Wand', G, stufen=2, ao=.4, note='Aufgebrochene Felswand, aus der mannshohe türkise und violette Kristalle wachsen; sie atmen, Splitter schweben. 9 m breit, 6,8 m hoch, 3,2 m tief; Rückseite z = 0 an die Wand')
def ader_wand(a):
    a += felsen([(-3.5, 1.5, .55, 1.3, 1.7, .9, 8), (-3.1, 4.4, .45, 1.2, 1.5, .8, -12), (-1.1, 5.7, .40, 1.5, 1.0, .8, 5), (1.4, 5.6, .45, 1.4, 1.1, .85, -6), (3.3, 4.2, .5, 1.2, 1.6, .85, 14), (3.6, 1.4, .6, 1.2, 1.6, 1.0, -10), (0, .55, .75, 2.6, .75, 1.0, 3), (-1.9, .5, 1.6, .8, .55, .6, 30), (2.1, .45, 1.7, .9, .5, .6, -25), (0, 3.2, .1, 2.5, 2.6, .35, 0), (-2.0, 3.6, .15, 1.5, 1.5, .5, 20), (2.2, 3.0, .15, 1.4, 1.8, .5, -20)], 7900)
    if nah(): a += summe(brocken_((s, s * .7, s), 7920 + i, 8, [F1, NAVY, F2][i % 3], stoff='stein').r(0, i * 47, 0).t(x, s * .4, z) for i, (x, z, s) in enumerate([(-3.4, 2.0, .3), (-2.6, 2.6, .2), (-.6, 2.6, .24), (.9, 2.9, .18), (3.2, 2.2, .32), (3.9, 1.9, .2)]))
    B = [(AQUA, (0, 3.0, .35), [(0, 0, 0, .42, 3.3, 38, 8), (.5, .5, 0, .30, 2.4, 34, 50), (-.5, .6, 0, .32, 2.6, 36, -48), (.2, -.6, 0, .34, 2.4, 66, 12), (-.6, -.5, 0, .24, 1.9, 74, -30), (.8, -.2, 0, .22, 1.7, 62, 60), (-.1, 1.1, 0, .24, 2.0, 16, 0), (0, -.2, .2, .18, 1.5, 88, 0)]),
         (LILA, (-1.9, 3.6, .4), [(0, 0, 0, .28, 2.1, 44, -30), (-.3, .5, 0, .22, 1.6, 26, -50), (.1, -.6, 0, .22, 1.6, 78, -36), (-.45, -.3, 0, .16, 1.1, 66, -60)]),
         (LILA, (1.95, 2.3, .5), [(0, 0, 0, .30, 2.2, 52, 34), (.4, .5, 0, .22, 1.7, 34, 52), (.2, -.6, 0, .20, 1.4, 82, 40), (-.3, .7, 0, .16, 1.3, 28, 6)]),
         (AQUA, (-1.2, .75, 1.35), [(0, 0, 0, .26, 1.8, 20, -20), (.35, 0, .1, .18, 1.2, 34, 40), (-.35, 0, .1, .18, 1.1, 42, -70), (0, 0, .3, .14, .8, 52, 0)]),
         (AQUA, (3.3, 5.2, .7), [(0, 0, 0, .20, 1.4, 30, 40), (-.3, 0, 0, .15, 1.0, 34, -40), (.1, 0, .2, .12, .8, 60, 10)])]
    for i, (art, p, L) in enumerate(B): buschel(a, L if S.art != 'q' else L[:max(3, int(len(L) * .7))], 7930 + i, art, p)
    staub(a, 10, ((-2.5, 1.5, 1.8), (2.5, 4.5, 3.0)), 7940, AQUA); a.licht += [(0, 3.4, 2.0), (-1.6, 1.4, 2.2)]


@modell('Kristallader_Decke', 'Hängende Kristallkrone', G, stufen=2, ao=.4, boden=False, note='Kristallbüschel an einer Felsscholle für die Hallendecke, hängt nach unten. 5,2 m breit, 5,0 m tief herab; Oberkante y = 0 an die Decke')
def ader_decke(a):
    a += felsen([(0, -.30, 0, 1.7, .55, 1.6, 0), (1.5, -.22, .6, .9, .42, .9, 30), (-1.4, -.22, -.6, 1.0, .42, .9, -20), (-.6, -.22, 1.5, .9, .4, .7, 60), (.7, -.2, -1.5, .9, .38, .7, 10)], 7950)
    dr = lambda L: [(x, 0, z, r, h, ne, ri) for x, z, r, h, ne, ri in L]
    for i, (art, p, L) in enumerate([(AQUA, (0, -.55, 0), [(0, 0, .50, 4.4, 0, 0), (.6, .2, .34, 3.0, 9, 70), (-.55, .3, .36, 3.3, 8, -60), (.1, -.6, .32, 2.8, 10, 170), (-.3, .8, .24, 2.0, 16, -10), (.6, -.6, .22, 1.8, 20, 130)]), (LILA, (1.5, -.45, .6), [(0, 0, .28, 2.0, 14, 60), (.4, .1, .20, 1.4, 26, 90), (0, .4, .18, 1.2, 28, 20)]), (LILA, (-1.4, -.45, -.6), [(0, 0, .30, 2.3, 12, -110), (-.4, .2, .20, 1.5, 24, -70), (0, -.4, .18, 1.2, 30, 180)])]):
        m = druse(dr(L), 7955 + i, art[0], art[1]); m = m.r(180, 0, 0).t(*p)
        a.teil(m, p, pulst(.012, 2 + i % 2, ph=i * .3)) if nah() else a.__iadd__(m)
    staub(a, 9, ((-1.6, -4.5, -1.6), (1.6, -2, 1.6)), 7960, AQUA); a.licht += [(0, -3.0, 0)]


@modell('Kristallader_Boden', 'Kristallinsel', G, stufen=2, ao=.45, note='Freistehendes Büschel riesiger Kristalle auf Felsen, dazwischen ein leuchtender Quelltümpel. 6,4 × 6,0 m, 5,2 m hoch')
def ader_boden(a):
    a += felsen([(-1.0, .4, -1.0, 1.5, .7, 1.3, 10), (1.2, .35, -1.0, 1.4, .6, 1.2, -20), (-2.2, .3, .6, .9, .45, 1.0, 40), (2.3, .3, .5, .8, .45, 1.0, -30), (0, .15, 2.2, 1.6, .32, .6, 4), (-1.5, .2, 1.8, .7, .34, .6, 60), (1.6, .2, 1.8, .7, .34, .6, -50)], 7970)
    a += wasser(sg.Polygon([(np.cos(w) * 1.7, .75 + np.sin(w) * 1.25) for w in np.arange(12) * TAU / 12]), .30, 7975, .4); ringe(a, (.1, .32, .9), (.4, .8))
    for i, (art, p, L) in enumerate([(AQUA, (-.6, .7, -1.0), [(0, 0, 0, .55, 4.5, 5, -30), (.7, 0, .1, .40, 3.4, 13, 60), (-.7, 0, .2, .38, 3.0, 18, -80), (.1, 0, .7, .30, 2.2, 24, 10), (-.4, 0, -.6, .32, 2.6, 16, 200), (.9, 0, -.5, .26, 2.0, 26, 120)]), (LILA, (1.7, .6, -.7), [(0, 0, 0, .34, 2.7, 14, 60), (.5, 0, .2, .26, 1.9, 28, 80), (0, 0, .5, .22, 1.5, 32, 20), (.2, 0, -.5, .22, 1.6, 28, 150)]), (AQUA, (-2.3, .45, .6), [(0, 0, 0, .22, 1.6, 18, -70), (-.3, 0, .3, .16, 1.0, 36, -50), (.2, 0, .4, .14, .8, 34, 10)]), (LILA, (2.0, .35, 1.6), [(0, 0, 0, .16, 1.1, 14, 40), (.3, 0, 0, .12, .7, 36, 90), (-.1, 0, .25, .11, .6, 34, 0)])]): buschel(a, L, 7980 + i, art, p)
    staub(a, 10, ((-1.8, .6, -.5), (1.8, 2.5, 1.8)), 7990, AQUA); a.licht += [(0, 2.0, .4), (1.7, 1.6, -.4)]


@modell('Geruest_Turm', 'Gerüstturm', G, stufen=2, ao=.45, note='Holzgerüst mit zwei Bühnen und Treppenlauf, Kisten, Laterne, Flaschenzug mit pendelndem Eimer. 4,0 × 4,0 m, Bühnen begehbar auf y = 3,00 und y = 6,00 (gleiche Höhe wie das Viadukt), 8,6 m hoch. Treppen auf der Rückseite sind Schmuck; Aufstieg über Steg oder Viadukt')
def geruest_turm(a):
    n = lambda k, q: je(voll=k, pc=k, q=q, pcf=1, qf=1)
    for sx in (-1, 1):
        for sz in (-1, 1): a += holz((sx * 1.85, 0, sz * 1.85), (sx * 1.85, 7.1 if sz < 0 else 7.1, sz * 1.85), .30, HOLZ3); a += (leiste(rechteck(.62, .62), [(0, 0), (0, .22), (-.08, .28)], c=SAND[1], deckel=SAND[2]).t(sx * 1.85, 0, sz * 1.85) + summe(leiste(rechteck(.30, .30), [(0, y), (.03, y + .01), (.03, y + .13), (0, y + .14)], 'eisen', EIS, .4).t(sx * 1.85, 0, sz * 1.85) for y in ((1.4, 4.4) if pc_() else (1.4,)))) if nah() else M()
    for y in (3.0, 6.0):
        for s in (-1, 1): a += holz((-2.1, y - .24, s * 1.85), (2.1, y - .24, s * 1.85), .28, HOLZ, d=.22) + holz((s * 1.85, y - .44, -2.1), (s * 1.85, y - .44, 2.1), .26, HOLZ3, (1, 0, 0), .22)
        k = n(13, 7); g = rng(8000 + int(y))
        for i in range(k): b = 4.1 / k; a += holz((-2.05 + b * (i + .5), y - .045 + g.uniform(-.012, .0), -2.05 + g.uniform(-.06, .04)), (-2.05 + b * (i + .5), y - .045, 2.05 + g.uniform(-.04, .06)), b - .02, [HOLZ, HOLZ3, HOLZ2, DUNKEL][int(g.integers(4))], (0, 1, 0), .09)
        for s in (-1, 1):   # Geländer links und rechts
            a += holz((s * 1.95, y + 1.0, -1.9), (s * 1.95, y + 1.0, 1.9), .14, HOLZ2, (1, 0, 0), .10) + (holz((s * 1.95, y + .52, -1.9), (s * 1.95, y + .52, 1.9), .10, HOLZ3, (1, 0, 0), .07) + summe(holz((s * 1.95, y, z), (s * 1.95, y + 1.0, z), .11, HOLZ3) for z in (-.62, .62)) if nah() else M())
    if nah():
        for s in (-1, 1): a += holz((s * 1.85, .4, -1.7), (s * 1.85, 2.5, 1.7), .15, HOLZ3, (1, 0, 0), .09) + holz((s * 1.85, 3.4, 1.7), (s * 1.85, 5.5, -1.7), .15, HOLZ3, (1, 0, 0), .09) + holz((s * 1.7, .4, -1.85), (-s * 1.7, 2.5, -1.85), .15, DUNKEL, d=.09)
        for y in (0, 3.0):   # Leitern
            for s in (-1, 1): a += holz((1.0 * (1 if y else -1) + s * .28, y, 1.95 + .32), (1.0 * (1 if y else -1) + s * .28, y + 3.9, 1.98), .09, HOLZ2)
            a += summe(holz((1.0 * (1 if y else -1) - .28, y + .3 * i, 2.27 - .29 * i * .3 / 3.9), (1.0 * (1 if y else -1) + .28, y + .3 * i, 2.27 - .29 * i * .3 / 3.9), .06, BLASS) for i in range(1, 13, 1 if pc_() else 2))
    # Galgen mit Eimer
    a += holz((-1.85, 7.0, -1.85), (-1.85, 7.0, 3.2), .24, HOLZ, (1, 0, 0)) + holz((1.85, 7.0, -1.85), (1.85, 7.0, 1.95), .22, HOLZ, (1, 0, 0)) + holz((-2.0, 7.15, -1.85), (2.0, 7.15, -1.85), .22, HOLZ3) + holz((-2.0, 7.15, 1.85), (2.0, 7.15, 1.85), .22, HOLZ3) + (holz((-1.85, 5.9 + .3, 1.9), (-1.85, 6.95, 3.0), .14, HOLZ3, (1, 0, 0)))
    if nah():
        p = (-1.85, 6.85, 3.0); w = gross_rad(.26, .12, 5).r(0, 90, 0).t(*p); a.teil(w, p, pendelt(60, 1, (1, 0, 0))); L = seil([(-1.85, 6.6, 3.0), (-1.85, 2.6, 3.0)], .025, SEILC, je(voll=6, pc=5, q=3)) + haken(.12, .03).t(-1.85, 2.62, 3.0); e = rund([(0, 1.62), (.30, 1.62), (.38, 2.2), (.40, 2.2), (.40, 2.24), (.33, 2.24), (.30, 1.95), (0, 1.95)], (18, 11, 7), 'eiche', HOLZ, 0) + rund([(.31, 1.75), (.345, 1.76), (.36, 1.86), (.33, 1.87)], (18, 11, 7), 'eisen', EIS, .4) + rohr([(-.37, 2.2, 0), (-.26, 2.4, 0), (0, 2.47, 0), (.26, 2.4, 0), (.37, 2.2, 0)], .02, nq(5), 'eisen', EIS3, .5) + (haufen(12, .28, .28, .22, (.07, .12), 8010, ('#e0a040', '#c88830', '#f0c060'), stoff='metall').t(0, 2.05, 0) if pc_() else M()); a.teil(L + e.t(-1.85, 0, 3.0), (-1.85, 6.8, 3.0), pendelt(3, 2, (0, 0, 1)))
        a += summe((leiste(rechteck(.8, .8), [(0, 0), (0, .74)], 'eiche', [HOLZ, HOLZ3][i % 2], deckel=HOLZ2) + summe(leiste(rechteck(.8, .8), [(0, yy), (.03, yy), (.03, yy + .1), (0, yy + .1)], 'eiche', DUNKEL) for yy in (0, .64))).s_(s, s, s).r(0, w, 0).t(x, y, z) for i, (x, y, z, s, w) in enumerate([(-1.2, 3.0, -1.2, 1., 8), (-.3, 3.0, -1.3, .75, -14), (1.2, 6.0, -1.2, .9, 20)]))
    laterne_gross(a, (1.4, 3.0, 1.45), .62) if S.art != 'qf' else None; laterne_gross(a, (-1.4, 6.0, -1.45), .62)


@modell('Geruest_Steg', 'Hängesteg', G, stufen=2, ao=.4, note='Holzbrücke auf Seilen und Ketten, 8,0 m lang entlang x, 2,2 m breit, Lauffläche y = 6,00, passt an Gerüstturm und Viadukttreppe; begehbar. Pfosten an beiden Enden stehen auf dem Boden')
def geruest_steg(a):
    k = je(voll=26, pc=26, q=13, pcf=1, qf=1); g = rng(8020)
    for i in range(k): b = 8.0 / k; x = -4 + b * (i + .5); a += holz((x, 5.955, -1.1 - g.uniform(0, .08)), (x, 5.955, 1.1 + g.uniform(0, .08)), b - .03 if nah() else b, [HOLZ, HOLZ3, HOLZ2, DUNKEL][int(g.integers(4))], (0, 1, 0), .09)
    for s in (-1, 1):
        a += holz((-4, 5.80, s * .9), (4, 5.80, s * .9), .24, HOLZ3, d=.20)
        for x in (-3.9, 3.9): a += holz((x, 0, s * 1.12), (x, 7.5, s * 1.12), .28, HOLZ3) + (rund([(0, 0), (.22, 0), (.22, .08), (.10, .22), (0, .26)], (10, 8, 5), 'metall', GOLD, .9).t(x, 7.48, s * 1.12) + leiste(rechteck(.28, .28), [(0, 5.3), (.03, 5.32), (.03, 5.48), (0, 5.5)], 'eisen', EIS, .4).t(x, 0, s * 1.12) + leiste(rechteck(.60, .60), [(0, 0), (0, .24), (-.08, .30)], c=SAND[1], deckel=SAND[2]).t(x, 0, s * 1.12) if nah() else M())
        P = lambda t, y0, h: [(x, y0 + h * (x / 3.9) ** 2, s * 1.12) for x in np.linspace(-3.9, 3.9, t)]; a += seil(P(je(voll=15, pc=11, q=7, pcf=3, qf=3), 6.75, .55), .045, SEILC, je(voll=8, pc=6, q=4, pcf=3, qf=3)); a += seil(P(je(voll=11, pc=7, q=4), 6.35, .35), .03, SEILC, je(voll=6, pc=5, q=3)) if nah() else M()
        a += summe(seil([(x, 5.95, s * 1.12), (x, 6.75 + .55 * (x / 3.9) ** 2, s * 1.12)], .022, SEILC, je(voll=5, pc=4, q=3)) for x in np.linspace(-3.2, 3.2, je(voll=9, pc=9, q=5))) if nah() else M()
        if nah(): a += summe(trag((x, 1.0, s * 1.12), (x * .60, 5.7, s * .95), .16, HOLZ3) if False else holz((x, 3.4, s * 1.05), (x * .55, 5.7, s * .92), .18, HOLZ3) for x in (-3.9, 3.9))
    if nah():
        a += summe(holz((x, .5, -1.1), (x, 4.6, 1.1), .14, DUNKEL, (1, 0, 0)) + holz((x, .5, 1.1), (x, 4.6, -1.1), .14, DUNKEL, (1, 0, 0)) for x in (-3.9, 3.9))
        for i, x in enumerate((-2.0, 0., 2.0)): f = flaeche(lambda u, v: np.stack([(u - .5) * .42, -v * .62 * (1 - np.abs(u * 2 - 1) * .55), .015 * np.sin(u * 7)], -1), nq(je(voll=6, pc=4, q=2)), nq(je(voll=6, pc=4, q=3)), 'samt', [GRUENT, ROT, '#e0a040'][i], minu=2, minv=2, beid=True).t(x, 6.72 + .55 * (x / 3.9) ** 2, 1.15); a.tuch(f, .05, 3)
    for x, s in ((-3.9, 1), (3.9, -1)): laterne_gross(a, (x, 6.35, s * 1.42), .55); a += trag((x, 7.0, s * 1.1), (x, 7.0, s * 1.5), .08, GOLD) if nah() else M()


@modell('Aufzug', 'Zwergenaufzug', G, stufen=2, ao=.4, note='Offene Plattform zwischen vier Führungssäulen: fährt mit Rädern, Ketten und Gegengewicht zwischen y = 0,35 und y = 6,00. 4,4 × 4,0 m, 9,6 m hoch, Plattform 3,0 × 3,0 m. Höhe der Lauffläche zur Spielzeit t: 3,175 + 2,825 · sin(2π · t / 12)')
def aufzug(a):
    a += leiste(rechteck(4.4, 4.0), [(0, 0), (.10, .02), (.10, .16), (0, .22)], c=SAND[1], deckel=BASALT[0]); H = 8.6
    for sx in (-1, 1):
        for sz in (-1, 1): a += fachwerk((sx * 1.85, .2, sz * 1.65), (sx * 1.85, H, sz * 1.65), .30, .30, 14, EIS2) + (leiste(rechteck(.7, .7), [(0, .2), (0, .55), (-.12, .66)], c=SAND[2], deckel=SAND[2]).t(sx * 1.85, 0, sz * 1.65) if nah() else M())
        a += trag((sx * 1.85, 6.0 - .22, -1.65), (sx * 1.85, 5.78, 1.65), .22, KUPFER) + (rautenband(3.2, .34, d=.04).r(0, 90 * sx, 0).t(sx * 2.03, 7.9, 0) if nah() else M())
    a += leiste(rechteck(4.2, 3.8), [(0, H), (.12, H + .06), (.12, H + .34), (0, H + .40)], 'eisen', EIS2, .4, deckel=EIS, boden=EIS2) + goldband(rechteck(4.44, 4.04), H + .12, .14, .02)
    w0, hub, ym = 0, 2.825, 3.175; bob = Gleichtakt('starr', bob=hub, bob_c=1); r = .62
    for s in (-1, 1): p = (0, H + .72, s * 1.05); g_ = gross_rad(r, .20, je(voll=6, pc=6, q=5)).r(0, 90, 0).t(*p); a.teil(g_, p, Gleichtakt('starr', osc=np.degrees(hub / r), osc_c=1, axis=(1, 0, 0))) if nah() else a.__iadd__(g_); a += summe(trag((t * .28, H + .3, p[2]), (t * .28, H + .8, p[2]), .14, EIS) for t in (-1, 1)) if nah() else M()
    # Plattform
    m = leiste(rechteck(3.0, 3.0), [(-.1, -.34), (0, -.30), (.05, -.22), (.05, -.06), (0, -.02)], 'eisen', EIS, .4, boden=EIS2) + gold(rechteck(3.1, 3.1), [(0, -.22), (.03, -.20), (.03, -.10), (0, -.08)]); k = je(voll=9, pc=9, q=5, pcf=1, qf=1)
    m = m + summe(holz((-1.5 + 3 / k * (i + .5), -.035, -1.5), (-1.5 + 3 / k * (i + .5), -.035, 1.5), 3 / k - .02, [HOLZ, HOLZ3, HOLZ2][i % 3], (0, 1, 0), .07) for i in range(k))
    if nah():
        m = m + summe(trag((sx * 1.45, 0, z), (sx * 1.45, 1.0, z), .09, GOLD) for sx in (-1, 1) for z in (-1.4, -.47, .47, 1.4)) + summe(trag((sx * 1.45, y, -1.45), (sx * 1.45, y, 1.45), .08, EIS) for sx in (-1, 1) for y in (.52, 1.0)); m = m + summe(raute_(.26, .30, d=.04).r(0, 90 * sx, 0).t(sx * 1.47, .52, 0) for sx in (-1, 1))
        m = m + summe(rund([(0, -.08), (.16, -.08), (.16, .08), (0, .08)], (12, 9, 6), 'metall', KUPFER, .8).r(90, 0, 0).t(sx * 1.62, -.18, sz * 1.40) for sx in (-1, 1) for sz in (-1, 1))
    m = m.t(0, ym, 0); a.teil(m, (0, ym, 0), bob) if nah() else a.__iadd__(m)
    # Ketten laufen als feste Stränge, Gegengewicht hinten gegenläufig
    for s in (-1, 1): a += grosskette((0, H + .7, s * 1.05 + r * s * 0 + (.0)), H + .4, .30, dick=.035) if pc_() and False else seil([(-1.6, H + .7, s * 1.05), (-1.6, .3, s * 1.05)], .035, EIS3, je(voll=6, pc=5, q=3, pcf=3, qf=3)) + seil([(1.6, H + .7, s * 1.05), (1.6, .3, s * 1.05)], .035, EIS3, je(voll=6, pc=5, q=3, pcf=3, qf=3))
    c = (0, 4.4, -2.02); q = leiste(rechteck(1.5, .30), [(-.03, -.7), (0, -.66), (0, .66), (-.03, .7)], 'eisen', EIS2, .4, deckel=EIS, boden=EIS2) + (summe(gold(rechteck(1.5, .30), [(0, y), (.03, y + .02), (.03, y + .12), (0, y + .14)]) for y in (-.5, .36)) + rune(2, .5, AQ2, 'aqua', .03).r(0, 180, 0).t(0, 0, -.16) if nah() else M()); a.teil(q.t(*c), c, Gleichtakt('starr', bob=-hub, bob_c=1)) if nah() else a.__iadd__(q.t(*c)); a += summe(trag((s * .85, .2, -2.02), (s * .85, H, -2.02), .12, EIS) for s in (-1, 1))
    for s in (-1, 1): laterne_gross(a, (s * 2.05, .22, 2.0) if False else (s * 1.85, H + .40, 1.65), .7)


@modell('Kronleuchter', 'Großer Hallenleuchter', G, stufen=2, ao=.35, boden=False, note='Zweistufiger Goldring mit acht Laternen und Kristallen an Ketten, dreht sich sacht. 5,2 m Durchmesser, hängt 5,0 m unter der Decke; Aufhängung y = 0')
def kronleuchter(a):
    Y, y2 = -4.5, -3.1; n = 8; Q, Q2 = vieleck(n, 2.35, 22.5), vieleck(n, 1.25, 22.5); m = M()
    for q_, y, t in ((Q, Y, 1.), (Q2, y2, .7)): m = m + leiste(q_, [(-.12, y), (0, y), (.06, y + .05), (.06, y + .27 * t), (0, y + .32 * t), (-.12, y + .32 * t), (-.12, y)], 'eisen', EIS2, .4) + (gold(q_, [(.055, y + .06), (.09, y + .08), (.09, y + .24 * t), (.055, y + .26 * t)]) if nah() else M())
    if nah():
        for i in range(n): (x0, z0), (x1, z1) = Q[i], Q[(i + 1) % n]; w = np.degrees(np.arctan2((x0 + x1) / 2, (z0 + z1) / 2)); o = lambda k: k.r(0, w, 0); m = m + o(raute_(.24, .30, KUPFER, d=.05).t(0, Y + .15, 2.35 * np.cos(np.pi / 8) + .09)) + (o(druse([(0, 0, 0, .10, .75, 0, 0)], 8030 + i, *LILA).r(180, 0, 0).t(0, Y + .02, 2.12)) if i % 2 == 0 or pc_() else M())
    for i, ((x, z), (u, v)) in enumerate(zip(Q, Q2)):
        m = m + trag((x, Y + .3, z), (u, y2 + .1, v), .07, GOLD) if i % 2 == 0 or nah() else m; m = m + trag((u, y2 + .2, v), (0, -.75, 0), .05, EIS3) if i % 2 == 0 else m
        b = SS(m, a, (x * 1.02, Y + .34, z * 1.02), .8, i); m = b
    m = m + rund([(0, -5.0), (.10, -4.9), (.34, -4.55), (.40, -4.2), (.20, -3.9), (.10, -3.6), (.10, -.8), (.24, -.7), (.24, -.5), (.05, -.42), (0, -.42)], (18, 11, 6), 'metall', GOLD, .9) + (summe(trag((0, Y + .1, 0), (x * .98, Y + .15, z * .98), .10, EIS2) for x, z in Q[::2]) if nah() else M()) + druse([(0, 0, 0, .22, 1.3, 0, 0)], 8040, *AQUA).r(180, 0, 0).t(0, -4.85, 0)
    a.teil(m, (0, -2.5, 0), Gleichtakt('starr', osc=16, osc_c=1, axis=(0, 1, 0))) if nah() else a.__iadd__(m)
    a += kette(-.42, 0, .20, .13, .03, EIS3) if nah() else M(); a.licht.append((0, Y + .5, 0))
def SS(m, a, p, s, i):
    """Laterne, die mit dem Leuchter schwenkt (kein eigenes Teil)."""
    L = type('L', (), dict(licht=[], fest=M(), teil=lambda s_, m_, *k: setattr(s_, 'fest', s_.fest + m_)))(); L.__class__.__iadd__ = lambda s_, o: (setattr(s_, 'fest', s_.fest + o), s_)[1]; laterne_gross(L, p, s); return m + L.fest


def _krug(c=GOLD): return rund([(0, 0), (.10, 0), (.115, .03), (.10, .08), (.105, .20), (.12, .23), (.09, .23), (.085, .18), (0, .18)], (14, 9, 6), 'metall', c, .9) + (rohr([(.10, .19, 0), (.18, .17, 0), (.18, .08, 0), (.10, .06, 0)], .018, nq(5), 'metall', c, .9) if pc_() else M())
@modell('Zwergentafel', 'Festtafel der Zwerge', G, stufen=2, ao=.4, note='Steinerne Tafel mit Goldkante, zwei Bänken und Thronsessel, gedeckt mit Krügen, Braten, Broten und brennenden Leuchtern. 7,4 × 3,6 m, Tischplatte 1,02 m, Lehne des Throns 3,1 m hoch')
def zwergentafel(a):
    a += leiste(rechteck(5.6, 1.35), [(-.18, .80), (0, .84), (.04, .88), (.04, 1.0), (.02, 1.02)], c=SAND[2], deckel=SAND[0], boden=SAND[1]) + gold(rechteck(5.6, 1.35), [(.03, .885), (.06, .90), (.06, .97), (.03, .985)])
    for x in (-2.1, 0, 2.1): a += leiste(rechteck(.62, .95), [(.12, 0), (.12, .14), (0, .22), (0, .66), (.12, .82)], c=SAND[1]).t(x, 0, 0) + (summe(raute_(.18, .20, d=.05).t(0, .44, .475).r(0, w, 0).t(x, 0, 0) for w in (0, 180)) if nah() else M())
    lae = flaeche(lambda u, v: np.stack([(u - .5) * 6.3, 1.032 - .32 * np.clip(np.abs(u - .5) * 6.3 - 2.86, 0, 1) / .29 * 1., (v - .5) * .56], -1) * [1, 1, 1], nq(je(voll=24, pc=18, q=10, pcf=4, qf=4)), 1, 'samt', GRUENT, minu=2, minv=1, beid=True); lae.P[:, 0] = np.clip(lae.P[:, 0], -2.87, 2.87); a += lae
    for s in (-1, 1):
        a += holz((-2.7, .50, s * 1.3), (2.7, .50, s * 1.3), .46, HOLZ, (0, 1, 0), .11) + summe(leiste(rechteck(.24, .40), [(.05, 0), (.05, .08), (0, .12), (0, .45)], c=SAND[1]).t(x, 0, s * 1.3) for x in (-2.3, 0, 2.3)) + (gold(rechteck(5.4, .46), [(0, .42), (.02, .43), (.02, .48), (0, .49)]).t(0, 0, s * 1.3) if pc_() else M())
    # Thron am Kopfende (−x), blickt nach +x
    o = lambda m: m.r(0, 90, 0).t(-3.35, 0, 0); a += o(leiste(rechteck(1.15, .95), [(.08, 0), (.08, .16), (0, .22), (0, .52), (.05, .56)], c=SAND[2], deckel=GRUENT) + summe(leiste(rechteck(.22, .85), [(0, .5), (0, .92), (.04, .95), (.04, 1.02)], c=SAND[2], deckel=GOLD).t(s * .52, 0, .02) for s in (-1, 1)))
    V = [(-.62, .5), (-.62, 2.3), (-.36, 2.75), (0, 3.1), (.36, 2.75), (.62, 2.3), (.62, .5)]; a += o(platte_(sg.Polygon(V), .22, SAND[0]).t(0, 0, -.42) + (rahmen(V, [(0, .11), (0, .16), (-.13, .16), (-.13, .11)], 'metall', GOLD, .9, seite=1).t(0, 0, -.42) + raute_(.34, .42, d=.07).t(0, 2.3, -.31) + edelstein(.17).t(0, 2.3, -.30) + kasten_(.86, 1.0, .06, GRUENT, 1., None, 'samt').t(0, .75, -.29) + (rahmen(V, [(0, .11), (0, .16), (-.13, .16), (-.13, .11)], 'metall', GOLD, .9, seite=1).r(0, 180, 0) + raute_(.34, .42, d=.07).t(0, 2.1, .11).r(0, 180, 0) + raute_(.20, .55, d=.05).t(0, 1.2, .11).r(0, 180, 0)).t(0, 0, -.42) if nah() else M()))
    if fern(): a += kasten_(4.6, .18, .5, '#c89858', 1., '#c89858', 'metall').t(0, 1.02, 0); return
    g = rng(8050)
    for i in range(je(voll=8, pc=8, q=4)):   # Gedecke
        x, s = -2.1 + (i // 2) * 1.4 * (1 if S.art != 'q' else 2), 1 if i % 2 else -1; a += rund([(0, 0), (.15, .0), (.19, .03), (.14, .025), (0, .02)], (16, 10, 7), 'metall', GOLD, .9).t(x, 1.025, s * .45) + _krug([GOLD, KUPFER][i % 2]).r(0, g.uniform(0, 360), 0).t(x + .30, 1.02, s * .42); a += rund([(0, .20), (.075, .205), (.085, .235), (.04, .27), (0, .275)], (10, 8, 5), 'papier', '#fff4dc').t(x + .30, 1.02, s * .42) if pc_() else M()
    a += rund([(0, 0), (.42, 0), (.50, .05), (.38, .045), (0, .04)], (22, 14, 8), 'metall', GOLD, .9).s_(1.2, 1, .75).t(0, 1.03, 0) + kugel(.24, 14, 'leder', '#c06830', sy=.72).s_(1.35, 1, 1).t(0, 1.20, 0) + (summe(rohr([(s * .26, 1.18, .04), (s * .42, 1.22, .06), (s * .52, 1.30, .07)], lambda t: .055 * (1 - .5 * t), nq(6), 'leder', '#d88848').t(0, 0, 0) for s in (-1, 1)) if pc_() else M())
    a += summe(kugel(.13, 10, 'leder', '#d8a058', sy=.6).s_(1.4, 1, 1).r(0, 30 * i, 0).t(x, 1.10, z) for i, (x, z) in enumerate([(1.35, .05), (1.55, -.08), (-1.3, .06)]))
    for i, x in enumerate((-1.75, .78 + .1, 2.3)): a += rund([(0, 0), (.13, 0), (.13, .03), (.035, .06), (.03, .30), (.09, .34), (.09, .37), (0, .37)], (14, 9, 6), 'metall', GOLD, .9).t(x, 1.03, 0) + rund([(.05, .37), (.05, .60), (0, .61)], (10, 7, 5), 'papier', '#fff0d0').t(x, 1.03, 0); f = zunge_(.16, .035).t(x, 1.63, 0); a.teil(f, (x, 1.63, 0), flackert(.14, 14 + i * 3)); a.licht.append((x, 1.7, 0))
def zunge_(h, b): return T_.zunge(h, b)


@modell('Goldlager', 'Goldlager', G, stufen=2, ao=.45, note='Berg aus Münzen mit Barrenstapeln, zwei Truhen, Krone und Pokalen vor einer Runenplatte; Münzen glitzern, Edelsteine atmen. 5,4 × 4,0 m, 3,4 m hoch')
def goldlager(a):
    G3 = (GOLD, '#f4bc50', '#d09030'); a += leiste(rechteck(5.2, .7), [(.08, 0), (.08, .3), (0, .4), (0, 2.7), (.10, 2.8), (.10, 3.0), (-.10, 3.4)], c=SAND[1], deckel=SAND[2]).t(0, 0, -1.55) + goldband(rechteck(5.4, .9), 2.84, .12, .02).t(0, 0, -1.55); runentafel(a, 3.6, .8, (4, 0, 6, 2, 5, 1, 3), 4, ort=lambda m: m.t(0, 2.05, -1.18))
    k = je(voll=26, pc=20, q=11, pcf=7, qf=6); A = np.linspace(0, TAU, k + 1)[:-1]; ringe_ = [(1, .02), (.80, .32), (.55, .68), (.28, .95), (0, 1.02)] if nah() else [(1, .02), (.6, .62), (0, 1.0)]; g = rng(8060)
    P = np.array([[np.cos(w) * f * 2.35 * (1 + .10 * np.sin(3 * w + 1)), h * 1.25 + (g.uniform(-.04, .04) if 0 < f < 1 else 0), np.sin(w) * f * 1.55 * (1 + .08 * np.sin(2 * w)) + .15] for f, h in ringe_ for w in A]); F = [t for i in range(len(ringe_) - 1) for j in range(k) for t in ((i * k + j, (i + 1) * k + j, i * k + (j + 1) % k), (i * k + (j + 1) % k, (i + 1) * k + j, (i + 1) * k + (j + 1) % k))]; F = np.array(F); a += M(P, normalen(P, F), uv('stein', P[:, 0], P[:, 2], .3, .35), np.clip(lin('#f0a020') * g.uniform(.8, 1.15, (len(P), 1)), 0, 1), np.full(len(P), .95), F)
    hoehe = lambda x, z: 1.25 * np.interp(np.hypot(x / 2.35, (z - .15) / 1.55), [0, .28, .55, .80, 1.], [1.02, .95, .68, .32, .02])
    for i in range(je(voll=260, pc=210, q=44, pcf=0, qf=0)):
        w, d = g.uniform(0, TAU), np.sqrt(g.uniform(0, 1.02)); x, z = np.cos(w) * d * 2.45, np.sin(w) * d * 1.65 + .15; r = .085 * (1 if S.art != 'q' else 1.5); a += rund([(r, 0), (r * .96, .022), (0, .020)], (12, 7, 5), 'metall', G3[i % 3], .95, 20).r(g.uniform(-34, 34), g.uniform(0, 360), g.uniform(-20, 20)).t(x, hoehe(x, z) + .015, z)
    n = 0
    for bx, bz, L in ((-2.35, .9, (4, 3, 2)), (2.45, 1.0, (3, 2, 1))):
        for lage, m in enumerate(L):
            for i in range(m if nah() else 1): b = .26 if nah() else .26 * m; a += leiste(rechteck(b * .92, .60), [(0, 0), (-.035, .16)], 'metall', G3[n % 3], .95, deckel='#f4c060').t(((i - (m - 1) / 2) * .26 if nah() else 0), lage * .165, 0).r(0, 12 if bx < 0 else -18, 0).t(bx, 0, bz); n += 1
    if fern(): return
    for x, z, w, y in ((-1.35, .85, 24, .42), (1.5, .35, -28, .62)):   # Truhen
        t = leiste(rechteck(.95, .62), [(0, 0), (.03, .52)], 'eiche', HOLZ3) + summe(leiste(rechteck(.95, .62), [(.0, y_), (.05, y_ + .01), (.05, y_ + .08), (.02, y_ + .09)], 'metall', GOLD, .9) for y_ in (.0, .44)) + summe(trag((u * .32, 0, .335), (u * .32, .52, .365), .08, GOLD, .03) for u in (-1, 1)) + kasten_(.92, .02, .6, '#e0a030', 1., '#f0b848', 'metall').t(0, .47, 0)
        d = rund([(0, -.49), (.33, -.49), (.33, .49), (0, .49)], (20, 14, 8), 'eiche', HOLZ, 0).r(0, 0, 90); d.P[:, 1] = np.maximum(d.P[:, 1], 0); t = t + (d + summe(rund([(.32, s * .32 - .045), (.355, s * .32 - .03), (.355, s * .32 + .03), (.32, s * .32 + .045)], (20, 14, 8), 'metall', GOLD, .9).r(0, 0, 90) for s in (-1, 1)) if False else d).r(-62, 0, 0).t(0, .54, -.33); a += t.r(4, w, -5).t(x, y, z)
        a += haufen(16, .40, .24, .16, (.05, .09), 8070 + int(x), G3, stoff='metall').r(4, w, -5).t(x, y + .48, z)
    a += (rund([(.24, 0), (.26, .02), (.25, .14), (.22, .14), (.22, .02)], (20, 14, 8), 'metall', '#f4bc50', .95) + summe(rund([(0, .28), (.045, .20), (.05, .12), (0, .10)], (8, 6, 4), 'metall', GOLD, .95).t(np.cos(v) * .24, 0, np.sin(v) * .24) for v in np.arange(6) * TAU / 6)).r(14, 0, 10).t(0, 1.24, .15); a += _krug().s_(1.6, 1.6, 1.6).r(0, 0, 62).t(.55, .95, .95) + _krug('#f4bc50').s_(1.5, 1.7, 1.5).r(12, 0, -8).t(-.55, .98, .55)
    for i, (x, z, r, c) in enumerate([(-.5, 1.1, .13, 'aqua'), (.95, 1.0, .11, 'lila'), (.1, .85, .10, 'aqua'), (-1.0, .1, .12, 'lila'), (1.0, -.3, .12, 'aqua')]): p = (x, hoehe(x, z) + r * .6, z); e = kristall(r, r * 1.5, 6, c, AQ2 if c == 'aqua' else LI2, .4).r(20, i * 60, 25).t(*p); a.teil(e, p, pulst(.07, 3 + i % 3, ph=i * .2))
    funken(a, [(-1.2, 1.2, .6), (.6, 1.5, .4), (0, 1.8, .2), (1.6, 1.1, .6)], 'licht', '#fff0b0', .03, .7, 2, 8080)


@modell('Runenamboss', 'Runenschmiede', G, stufen=2, ao=.4, note='Riesiger Amboss mit glühender Klinge, darüber ein Fallhammer im Bock, der auf und ab geht; Esse mit Feuer daneben, Funken steigen. 5,6 × 3,2 m, 5,4 m hoch')
def runenamboss(a):
    x = -.9; a += block(2.6, .9, 2.0, 2, .8, 8090, hub=.06).t(x, 0, 0) + goldband(rechteck(2.6, 2.0), .70, .14, .05).t(x, 0, 0)
    a += leiste(rechteck(1.2, .8), [(.20, .9), (.20, 1.05), (0, 1.2), (-.06, 1.45), (.12, 1.66), (.12, 1.92)], 'eisen', EIS2, .5, deckel=STAHL).t(x, 0, 0) + rund([(.40, 0), (.30, .4), (.12, .9), (0, 1.02)], (16, 10, 6), 'eisen', EIS2, .5).s_(1, 1, .34).r(0, 0, 90).t(x - .66, 1.76, 0) + kasten_(.5, .22, .7, EIS2, 1., STAHL, 'eisen', boden=True).t(x + .92, 1.70, 0)
    runentafel(a, 1.5, .42, (3, 0, 5, 2), 6, ort=lambda m: m.t(x, .42, 1.02)); k = platte(np.array([(-.75, -.09), (.55, -.11), (.80, 0), (.55, .11), (-.75, .09)]), .05, 0, 'weiss', '#ff8a20').stoff('gluehen').r(-90, 0, 0).t(x + .05, 1.97, .05); a += k + holz((x - 1.15, 1.98, .05), (x - .70, 1.98, .05), .09, DUNKEL); a.licht.append((x, 2.2, .2))
    for s in (-1, 1): a += trag((x + s * 1.18, .9, 0), (x + s * 1.18, 4.9, 0), .30, EIS2) + (gold(rechteck(.30, .30), [(0, 2.4), (.04, 2.42), (.04, 2.6), (0, 2.62)]).t(x + s * 1.18, 0, 0) + trag((x + s * 1.18, 3.9, 0), (x + s * .5, 4.8, 0), .14, EIS) if nah() else M())
    a += leiste(rechteck(3.0, .7), [(0, 4.75), (.08, 4.8), (.08, 5.05), (-.10, 5.4)], 'eisen', EIS, .4, deckel=EIS2, boden=EIS2).t(x, 0, 0) + (rautenband(2.8, .24, d=.04).t(x, 4.93, .43) if nah() else M())
    h = leiste(rechteck(.95, .72), [(-.06, 0), (0, .06), (0, .74), (-.06, .80)], 'eisen', EIS, .5, deckel=EIS, boden=STAHL) + gold(rechteck(.95, .72), [(0, .30), (.03, .32), (.03, .50), (0, .52)]) + (raute_(.22, .28, d=.05).t(0, .40, .39) + rune(4, .24, AQ2, 'aqua', .02).t(0, .40, .40) if nah() else M()) + welle((0, .75, 0), (0, 2.35, 0), .11, STAHL, (12, 8, 5)) + summe(kasten_(.16, .5, .42, EIS2, 1., None, 'eisen', boden=True).t(s * .55, .15, 0) for s in (-1, 1)); y = 2.62; h = h.t(x, y, 0); a.teil(h, (x, y, 0), Motion('starr', bob=.56, bob_c=6)) if nah() else a.__iadd__(h)
    # Esse
    e = 1.75; a += block(1.7, 1.0, 1.7, 2, .75, 8095, hub=.06).t(e, 0, -.1) + leiste(rechteck(1.7, 1.7), [(.05, .98), (.10, 1.02), (.10, 1.2), (.0, 1.24), (-.22, 1.24), (-.28, 1.0)], c=SAND[2], deckel='#30242a').t(e, 0, -.1)
    a += glutkohle((e, 1.14, -.1), .58, 60, 8096, (.06, .10)); feuer(a, (e, 1.12, -.1), .42, .95, 7, 8097, 5); a += leiste(rechteck(1.6, 1.5), [(.05, 2.75), (.05, 2.95), (-.50, 3.75), (-.50, 5.2), (-.42, 5.25), (-.42, 5.4), (-.55, 5.4)], 'metall', KUPFER, .8).t(e, 0, -.1) + goldband(rechteck(1.7, 1.6), 2.78, .13, .02).t(e, 0, -.1); a += summe(trag((e + s * .75, 1.2, -.85), (e + s * .75, 2.8, -.85), .13, EIS2) for s in (-1, 1)) + (summe(trag((e + s * .75, 1.2, .62), (e + s * .75, 2.8, .62), .13, EIS2) for s in (-1, 1)) if nah() else M())
    if nah(): funken(a, [(x + .3, 2.2, .2), (x - .3, 2.2, .3), (x, 2.3, -.2), (x + .5, 2.2, 0)], 'flamme', '#ffd070', .02, .9, 6, 8099)


@modell('Kristallschleife', 'Kristallschleife', G, stufen=2, ao=.4, note='Großer Schleifstein mit Wassertrog schärft einen Kristall im Greifarm; Zahnräder treiben ihn an, Splitter sprühen, Rohlinge und fertige Steine liegen bereit. 5,0 × 3,0 m, 3,9 m hoch')
def kristallschleife(a):
    p = (0, 1.95, 0); r = 1.42; a += leiste(rechteck(3.4, 1.0), [(.10, 0), (.10, .2), (0, .3), (0, .95), (.08, 1.0), (.08, 1.14), (-.10, 1.14), (-.10, .6)], c=SAND[2]) + goldband(rechteck(3.4, 1.0), .55, .16, .04) + wasser(sg.box(-1.6, -.4, 1.6, .4), .92, 8100, .35)
    s_ = rund([(0, -.26), (r * .96, -.26), (r, -.20), (r, .20), (r * .96, .26), (0, .26)], (44, 32, 34), 'stein', '#c8b8a8').r(90, 0, 0) + (rund([(r * .55, .255), (r * .62, .275), (r * .69, .255)], (30, 20, 12), 'metall', GOLD, .9).r(90, 0, 0) + rund([(r * .55, .255), (r * .62, .275), (r * .69, .255)], (30, 20, 12), 'metall', GOLD, .9).r(-90, 0, 0) + summe(raute_(.16, .24, d=.04).t(0, .52, .27).r(0, 0, i * 60) for i in range(6)) if nah() else M()) + rund([(0, -.42), (.20, -.42), (.20, .42), (0, .42)], (14, 9, 6), 'metall', GOLD, .9).r(90, 0, 0)
    a.teil(s_.t(*p), p, Gleichtakt('starr', spin=-6, axis=(0, 0, 1))) if nah() else a.__iadd__(s_.t(*p))
    for s in (-1, 1): a += summe(trag((u * .95, 1.1, s * .62), (0, 1.95, s * .55), .17, EIS2) for u in (-1, 1)) + rund([(0, -.12), (.24, -.12), (.24, .12), (0, .12)], (14, 9, 6), 'metall', KUPFER, .9).r(90, 0, 0).t(0, 1.95, s * .62)
    m = .11; z1 = zahnrad(20 * m / 2, 20, .16, KUPFER, je(voll=6, pc=6, q=4)).t(0, 1.95, -.98); z2 = zahnrad(12 * m / 2, 12, .16, GOLD, je(voll=5, pc=5, q=3), ph=15).t(-32 * m / 2, 1.95, -.98)
    a += welle((0, 1.95, -1.1), (0, 1.95, .7), .09, STAHL, (10, 8, 5)); q2 = (-32 * m / 2, 1.95, -.98); a.teil(z1, (0, 1.95, -.98), Gleichtakt('starr', spin=-6, axis=(0, 0, 1))) if nah() else a.__iadd__(z1); a.teil(z2, q2, Gleichtakt('starr', spin=10, axis=(0, 0, 1))) if nah() else a.__iadd__(z2); a += trag((q2[0], 0, -.98), (q2[0], 2.0, -.98), .16, EIS2, n=(1, 0, 0)).t(0, 0, -.2)
    # Greifarm mit Kristall
    a += trag((2.15, 0, 0), (2.15, 3.3, 0), .28, EIS2) + leiste(rechteck(.7, .7), [(0, 0), (0, .3), (-.12, .4)], c=SAND[1], deckel=SAND[2]).t(2.15, 0, 0) + rund([(0, -.24), (.22, -.24), (.22, .24), (0, .24)], (14, 9, 6), 'metall', GOLD, .9).r(90, 0, 0).t(2.15, 3.3, 0)
    A = trag((2.15, 3.3, 0), (1.35, 3.75, 0), .18, EIS) + trag((1.35, 3.75, 0), (.98, 3.45, 0), .16, EIS) + (summe(trag((.98, 3.5, s * .16), (.86, 3.05, s * .15), .07, GOLD) for s in (-1, 1)) if nah() else M()) + stab(.17, 1.05, 8103, 'lila', (LIT, LI, LI2)).r(180, 0, 0).r(0, 0, 40).t(1.08, 3.62, 0) if False else trag((2.15, 3.3, 0), (1.35, 3.75, 0), .18, EIS) + trag((1.35, 3.75, 0), (1.12, 3.50, 0), .16, EIS) + (summe(trag((1.18, 3.55, s * .19), (1.02, 3.20, s * .19), .07, GOLD) for s in (-1, 1)) if nah() else M()) + kristall(.17, .52, 6, 'lila', LI2, .4).r(0, 0, -38).t(1.00, 3.12, 0)
    a.teil(A, (2.15, 3.3, 0), pendelt(1.2, 6, (0, 0, 1))) if nah() else a.__iadd__(A); a.licht.append((.9, 3.1, .3))
    if nah(): funken(a, [(.85, 2.98, .1), (.95, 3.0, -.1), (.75, 3.05, 0), (.9, 2.95, .15)], 'lila', LI2, .025, .8, 8, 8104)
    # Tisch mit Steinen
    a += holz((-1.9, .92, 1.35), (.4, .92, 1.35), .62, HOLZ, (0, 1, 0), .10) + summe(holz((u, 0, 1.35 + s * .22), (u, .87, 1.35 + s * .22), .12, HOLZ3) for u in (-1.75, .25) for s in (-1, 1))
    for i, (x, z, rr, art) in enumerate([(-1.65, 1.3, .13, AQUA), (-1.25, 1.42, .11, LILA), (-.9, 1.28, .14, AQUA), (-.5, 1.42, .10, LILA), (-.1, 1.3, .12, AQUA)][:je(voll=5, pc=5, q=3, pcf=0, qf=0)]): k = rund([(0, 0), (.13, 0), (.10, .05), (0, .05)], (10, 8, 5), 'metall', GOLD, .9).t(x, .97, z); a += k; e = kristall(rr, rr * 1.2, 6, art[0], art[1][2], .4).t(x, .97 + rr * 1.05 + .05, z); a.teil(e, (x, .97 + rr * 1.05 + .05, z), Motion('starr', spin=1 + i % 2, axis=(0, 1, 0), bob=.02, bob_c=2 + i % 2))
    a += felsen([(1.5, .28, 1.45, .42, .34, .38, 20)], 8106) + druse([(1.5, .45, 1.45, .13, .75, 10, 40), (1.3, .4, 1.5, .10, .5, 30, -60), (1.68, .4, 1.55, .09, .45, 32, 70)], 8107, *LILA) if nah() else M()


@modell('Erzbunker', 'Erzbunker mit Schurre', G, stufen=2, ao=.45, note='Hölzerner Vorratsbunker auf Stelzen über einem Gleis: Erz rieselt durch die Schurre in eine Lore, die Klappe wippt. 5,2 × 4,2 m, 7,4 m hoch; Durchfahrt entlang x 2,4 m breit, 3,0 m hoch')
def erzbunker(a):
    for sx in (-1, 1):
        for sz in (-1, 1): a += holz((sx * 2.2, 0, sz * 1.75), (sx * 2.2, 6.9, sz * 1.75), .36, HOLZ3) + (leiste(rechteck(.7, .7), [(0, 0), (0, .3), (-.10, .38)], c=SAND[1], deckel=SAND[2]).t(sx * 2.2, 0, sz * 1.75) if nah() else M())
        a += holz((sx * 2.2, 3.4, -1.95), (sx * 2.2, 3.4, 1.95), .34, HOLZ, (1, 0, 0)) + (holz((sx * 2.2, 1.6, -1.7), (sx * 2.2, 3.3, -.7), .2, HOLZ3, (1, 0, 0)) + holz((sx * 2.2, 1.6, 1.7), (sx * 2.2, 3.3, .7), .2, HOLZ3, (1, 0, 0)) if nah() else M())
    for sz in (-1, 1): a += holz((-2.4, 3.4, sz * 1.75), (2.4, 3.4, sz * 1.75), .34, HOLZ, d=.30) + (holz((-2.1, .6, sz * 1.75), (2.1, 3.2, sz * 1.75), .16, DUNKEL) if nah() else M())
    y0, y1 = 3.6, 6.9; k = je(voll=9, pc=9, q=5, pcf=1, qf=1); g = rng(8110)
    for i in range(k):
        h = (y1 - y0) / k; y = y0 + h * (i + .5); c = [HOLZ, HOLZ3, HOLZ2, DUNKEL][int(g.integers(4))]
        for s in (-1, 1): a += holz((-2.25, y, s * 1.62), (2.25, y, s * 1.62), h - .02, c, d=.12) + holz((s * 2.07, y, -1.6), (s * 2.07, y, 1.6), h - .02, c, (1, 0, 0), .12)
    a += summe(leiste(rechteck(4.42, 3.56), [(0, y), (.04, y + .01), (.04, y + .20), (0, y + .21)], 'eisen', EIS, .45) + (gold(rechteck(4.50, 3.64), [(0, y + .07), (.02, y + .08), (.02, y + .13), (0, y + .14)]) if pc_() else M()) for y in ((3.9, 6.45) if nah() else (6.45,)))
    a += haufen(46, 1.95, 1.45, .95, (.18, .38), 8112, ('#a89c94', '#788098', '#c89858', '#8a8088'), stoff='stein').t(0, 6.72, 0) if nah() else kasten_(4.0, .3, 3.1, FELS2, 1., '#988c88').t(0, 6.62, 0)
    if nah(): a += raute_(.62, .62, d=.08).t(0, 5.2, 1.69) + rune(1, .55, AQ2, 'aqua', .03).t(0, 5.2, 1.70) + raute_(.62, .62, d=.08).r(0, 180, 0).t(0, 5.2, -1.69)
    # Schurre
    a += leiste(rechteck(1.5, 1.2), [(-.42, 2.65), (-.42, 2.85), (.10, 3.5), (.10, 3.65)], 'eisen', EIS2, .45).t(0, 0, 0); f = kasten_(.7, .05, .55, EIS, 1., None, 'eisen', boden=True).r(0, 0, -28).t(.12, 2.6, 0); a.teil(f, (-.25, 2.75, 0), pendelt(7, 5, (0, 0, 1))) if nah() else None
    for i in range(je(voll=9, pc=9, q=4, pcf=0, qf=0)): s = .06 + .015 * (i % 3); p = (-.12 + .06 * (i % 5), 2.7, -.12 + .08 * (i % 4)); a.teil((brocken_((s, s, s), 8120 + i, 6, ['#a89c94', '#e0a040', '#788098'][i % 3], stoff='stein') if S.art != 'q' else wuerfelstein(np.ones(3) * s, 8120 + i, ['#a89c94', '#e0a040', '#788098'][i % 3])).t(*p), p, Motion('tropfen', bob=.72, bob_c=12, smax=1., ph=i / 9))
    # Gleis und Lore
    a += gleis_(5.2, 0.); L = leiste(rechteck(1.5, 1.0), [(-.10, .42), (0, .55), (.08, 1.15), (.12, 1.16), (.12, 1.24), (.02, 1.24), (-.06, .8)], 'eisen', EIS, .45) + goldband(rechteck(1.62, 1.12), .92, .12, .0) + kasten_(1.5, .16, .8, HOLZ3, 1., None, 'eiche', y=.30, boden=True) + haufen(22, .72, .48, .34, (.10, .18), 8130, ('#a89c94', '#e0a040', '#788098'), stoff='stein').t(0, 1.08, 0)
    L = L + summe(T_.rad_(.20, .10, 5, spur=.24).r(0, 90 if s > 0 else -90, 0).t(x, .38, s * .40) for x in (-.48, .48) for s in (-1, 1)); a.teil(L, (0, .4, 0), Motion('starr', bob=.006, bob_c=24)) if nah() else a.__iadd__(L)
    laterne_gross(a, (-2.2, 6.9, 1.75), .7) if False else laterne_gross(a, (2.55, 2.2, 1.75), .62); a += trag((2.2, 3.05, 1.75), (2.6, 3.05, 1.75), .08, GOLD) if nah() else M()

"""Standbilder: Sphinx, sitzender Koloss, Anubis, Horusfalke, Widdersphinx."""
from wueste import *
G = 'Standbilder'


def augen(a, x, y, z, r, c='#8ff6ff', mat='aqua', ph=0.0):
    """Glimmende Augen links und rechts, blinzeln im Shader."""
    m = sum((kugel(r, seg(12, 6, 4), 'weiss', c, sy=0.55).stoff(mat).t(s * x, y, z) for s in (-1, 1)), M()); a.teil(m, (0, y, z), Motion('starr', smin=0.80, smax=1.20, sy=0.3, s_c=2, ph=ph))


def loewe(g, c=HELLS, l=1.0, schwanz=True):
    """Liegender Löwenleib nach +z; Maße der großen Sphinx (Sockeloberkante y = 0.8)."""
    g.kette('k', [(0, 1.95, -4.6, 1.10), (0, 2.05, -2.6, 1.02), (0, 2.10, -0.4, 1.10), (0, 2.25, 1.3, 1.10)], c, k=.25, sx=1.05, sy=1.0)
    for s in (-1, 1):
        g.ei('k', (s * 1.18, 1.72, -4.1), (.80, 1.22, 1.45), c, k=.22); g.kette('k', [(s * 1.62, 1.10, -4.6, .36), (s * 1.72, 1.06, -2.9, .34), (s * 1.70, 1.02, -1.9, .32)], c, k=.12); g.ei('k', (s * 1.70, 1.00, -1.55), (.36, .26, .46), c, k=.08)
        g.kette('k', [(s * 1.05, 2.0, 0.7, .70), (s * 1.30, 1.45, 1.5, .62), (s * 1.38, 1.22, 3.0, .50), (s * 1.38, 1.16, 4.6, .46)], c, k=.18); g.ei('k', (s * 1.38, 1.14, 5.05), (.60, .42, .62), c, k=.12)
        for j in range(4): g.kette('k', [(s * 1.38 + (j - 1.5) * .28, 1.20, 5.10, .19), (s * 1.38 + (j - 1.5) * .29, 1.02, 5.50, .17)], c, k=.035)
        for j in range(3): g.kette('k', [(s * 1.70 + (j - 1) * .22, 1.02, -1.45, .14), (s * 1.70 + (j - 1) * .23, .92, -1.18, .12)], c, k=.03)
    g.ei('k', (0, 2.15, 1.95), (1.15, 1.35, .85), c, k=.25)
    if schwanz: g.kette('k', [(.2, 1.4, -5.5, .20), (1.3, 1.02, -5.95, .18), (2.18, .98, -5.2, .17), (2.36, .98, -3.8, .17), (2.30, 1.02, -2.6, .18), (2.22, 1.10, -2.1, .26)], c, k=.06)
    return g
def rippen(P): return np.where((np.abs(P[:, 0]) > 0.6) & (P[:, 1] > 1.4), 0.030 * np.sin(P[:, 2] * 4.2) * np.exp(-((P[:, 2] + 1.6) / 1.3) ** 2), 0) if S.art == 'voll' else 0 * P[:, 0]


@modell('Sphinx', 'Sphinx', G, 'SG_Sphinx', stufen=2, ao=0.45, misch=1.0, note='Löwenleib mit Pranken und Schweif, bemaltes Nemes-Tuch, Traumstele zwischen den Pranken; Augen glimmen')
def sphinx(a):
    a += block(5.36, 0.44, 11.7, 1, OCKER, 0.05, 10, ohne='-y', bahn=je(voll=0.4, pc=0.6)).t(0, 0.22, -0.30) + block(5.0, 0.40, 11.3, 2, HELLS, 0.04, 8, ohne='-y', bahn=je(voll=0.4, pc=0.6)).t(0, 0.62, -0.32)
    for s in (-1, 1): a += inschrift(10.6, 0.30, 5 + s, 34, HELLS, LAPIS, 0.022).r(0, s * 90, 0).t(s * 2.538, 0.63, -0.32)
    a += inschrift(4.5, 0.30, 9, 13, HELLS, LAPIS, 0.022).t(0, 0.63, 5.375)
    g = loewe(gruppe(.08)); a += bildwerk(g, (-2.75, .72, -6.35), (2.75, 3.6, 5.85), 0.055, (46000, 4200, 900, 260, 130), skal=0.5, hoehe=rippen if S.art == 'voll' else None, patina=0.45)
    k = pharao(2.62, HELLS, (HELLS, LAPIS), streifen=11, tri=(14000, 1000, 200, 80, 50), vox=.010).t(0, 2.44, 1.75); a += k; augen(a, .225, 4.10, 2.49, .085)
    st = block(1.25, 1.75, 0.24, 11, GRANIT, 0.025, 2, ohne='-y').t(0, 1.68, 3.35); a += st + dreh([(0, 0), (.625, 0), (.625, .24), (0, .24)], seg(36, 16, 8), 'stein', GRANIT, laengs=False).r(90, 0, 0).t(0, 2.52, 3.23) if nah() else st
    if nah(): a += inschrift(1.0, 1.05, 13, 5, '#d8947e', LAPIS, 0.012, spalten=True, rand=0.12).t(0, 1.45, 3.495) if S.art == 'q' else sum((inschrift(1.05, 0.27, 13 + i, 5, '#d8947e', LAPIS, 0.012).t(0, 1.05 + i * 0.30, 3.49) for i in range(4)), M()); f, so, fl, fr = fluegelsonne(1.0, 0.30, 0.03, schlangen=False); a += (f + so + fl + fr).t(0, 2.50, 3.48)
    a += wehe(1.6, 0.9, 0.42, 14).t(-2.0, -0.03, 4.9) + wehe(2.6, 0.8, 0.5, 15).r(0, 90, 0).t(2.75, -0.03, -3.2) + (wehenring(2.68, 5.85, 0.7, 0.34, 16).t(0, 0, -0.3) if nah() else M())


@modell('Kolossstatue', 'Pharaonenkoloss', G, 'SG_Kolossstatue', stufen=2, ao=0.45, misch=1.0, note='Sitzender Pharao auf dem Reichsthron, Flammen in goldenen Schalen; die Augen glimmen')
def koloss(a):
    a += block(6.4, 0.50, 5.3, 21, ROT, 0.05, 8, ohne='-y').t(0, 0.25, 0.10) + block(5.9, 0.42, 4.9, 22, OCKER, 0.04, 6, ohne='-y').t(0, 0.71, 0.05); a += inschrift(5.5, 0.32, 23, 17, HELLS, LAPIS, 0.022).t(0, 0.71, 2.535)
    a += quaderwand(3.5, 3.05, 5, 1.1, 24, f=0.02).r(0, 90, 0).t(1.80, 0.92, -0.85) + quaderwand(3.5, 3.05, 5, 1.1, 25, f=0.02).r(0, -90, 0).t(-1.80, 0.92, -0.85) + block(3.60, 0.20, 3.46, 26, HELLS, 0.03, 4).t(0, 4.02, -0.85) + block(3.60, 2.95, 1.2, 27, OCKER, 0.03, 2, ohne='-y').t(0, 2.40, 0.10)
    a += block(3.60, 2.75, 0.55, 28, OCKER, 0.04, 4).t(0, 5.35, -2.32) + quaderwand(3.5, 5.7, 9, 1.1, 29, grob=True).r(0, 180, 0).t(0, 0.92, -2.60) + kranz(3.60, 0.55, 0.50, 0.14).t(0, 6.72, -2.32)
    for s in (-1, 1): a += inschrift(3.1, 0.52, 30 + s, 7, HELLS, KARNEOL, 0.024).r(0, s * 90, 0).t(s * 1.842, 3.52, -0.85); a += figur('mensch' if s < 0 else 'ibis', 1.75, 0.07, 'federn', stab=False).r(0, s * 90, 0).t(s * 1.835, 1.15, -0.75) if nah() else M()
    g = gruppe(.09); c = HELLS
    for s in (-1, 1):
        g.kette('k', [(s * .66, 1.15, 1.02, .30), (s * .66, 1.7, .98, .34), (s * .66, 2.8, .95, .44), (s * .66, 3.75, 1.02, .42), (s * .66, 4.18, .92, .46)], c, k=.10); g.ei('k', (s * .66, 4.10, 1.22), (.34, .34, .22), c, k=.10); g.ei('k', (s * .68, 1.10, 1.55), (.36, .24, .78), c, k=.12)
        for j in range(5): g.ei('k', (s * (.68 + (j - 2) * .135), 1.02, 2.28 - abs(j - 1.0) * .05), (.085, .095, .15), c, k=.03)
        g.kette('k', [(s * .66, 4.42, 1.05, .50), (s * .60, 4.45, -.3, .62)], CREME_, k=.12); g.kette('k', [(s * 1.52, 6.62, -.85, .44), (s * 1.68, 5.7, -.80, .36), (s * 1.62, 4.95, -.55, .33), (s * 1.05, 4.98, .35, .27), (s * .74, 5.00, .82, .22)], c, k=.12); g.ei('k', (s * .70, 4.96, 1.10), (.27, .12, .34), c, k=.08); g.kette('k', [(s * 1.72, 5.95, -.82, .40), (s * 1.72, 5.70, -.81, .40)], GOLD, k=.02); g.kette('k', [(s * 1.18, 4.96, .12, .32), (s * 1.02, 4.97, .38, .30)], GOLD, k=.02)
    g.quader('k', (0, 4.25, .30), (1.14, .32, 1.02), .18, CREME_, k=.10); g.kette('k', [(0, 4.6, -.85, .92), (0, 5.4, -.85, .88), (0, 6.3, -.80, 1.02), (0, 6.75, -.85, .85)], c, k=.2, sx=1.25, sy=.80); g.ei('k', (0, 5.02, -.72), (1.16, .16, .82), GOLD, k=.03); g.quader('k', (0, 4.2, 1.36), (.20, .60, .05), .04, GOLD, k=.02)
    def falten(P): return np.where((P[:, 1] > 3.85) & (P[:, 1] < 4.95), .018 * np.sin(P[:, 0] * 34), 0)
    a += bildwerk(g, (-2.3, .80, -2.1), (2.3, 7.6, 2.6), 0.050, (52000, 4600, 1000, 280, 150), skal=0.5, hoehe=falten if S.art == 'voll' else None, patina=0.35)
    a += pharao(3.05, HELLS, (GOLD, LAPIS), streifen=11, tri=(16000, 1100, 220, 90, 50), vox=.010).t(0, 6.72, -.72); augen(a, .26, 8.62, .145, .10)
    for s in (-1, 1):
        x, z = s * 3.2, 2.4; a += gefaess([(0, .0), (.42, 0), (.44, .08), (.20, .22), (.13, .70), (.17, 1.10), (.42, 1.36), (.62, 1.62), (.60, 1.70), (.50, 1.62), (.0, 1.42)], GOLD, 32, [(.70, .10, LAPIS), (.46, .06, TUERKIS), (1.36, .16, 'gold')], 'metall', 1.0).t(x, 0, z); feuer(a, (x, 1.52, z), .50, 1.25, 33 + s, funken=1)
    a += wehenring(3.2, 2.65, 0.6, 0.32, 34).t(0, 0, 0.1) + wehe(1.4, .7, .4, 35).t(-1.9, -0.03, 2.9)


def goettin(g, y0, h, haut, schurz, haar, rechts=None, links=None):
    """Schreitender Körper; Maße als Anteile der Größe h. rechts/links = Handpunkte (Anteile) der Arme bei −x und +x."""
    p = lambda x, y, z, r=None: (x * h, y0 + y * h, z * h) + (() if r is None else (r * h,)); K = lambda P, c, k=.02, **o: g.kette('k', [p(*q) for q in P], c, k=k * h, **o); E = lambda q, r, c, k=.02: g.ei('k', p(*q), tuple(x * h for x in r), c, k=k * h)
    for s, z in ((-1, -.045), (1, .075)):   # linkes Bein vor
        K([(s * .052, .045, z, .024), (s * .054, .14, z - .008, .036), (s * .052, .26, z + .004, .033), (s * .052, .40, z * .6, .050), (s * .05, .50, z * .25, .056)], haut); E((s * .054, .018, z + .035), (.030, .020, .066), haut, .012)
        for j in range(4): E((s * .054 + (j - 1.5) * .0145, .012, z + .098 - j * s * .004), (.0085, .010, .017), haut, .004)
    K([(0, .50, 0, .088), (0, .58, 0, .074), (0, .68, 0, .090), (0, .76, -.004, .098), (0, .80, -.006, .066), (0, .86, -.004, .036)], haut, .03, sx=1.22, sy=.80)
    for s in (-1, 1): E((s * .048, .735, .052), (.050, .036, .026), haut, .02); E((s * .125, .785, -.004), (.044, .038, .040), haut, .025)
    for s, hand in ((-1, rechts), (1, links)):
        e, d = hand; K([(s * .132, .785, 0, .038), (s * e[0], e[1], e[2], .030), (s * d[0], d[1], d[2], .021)], haut); E((s * d[0], d[1] - .012, d[2]), (.022, .030, .026), haut, .012); m = [(.132 + (e[0] - .132) * t, .785 + (e[1] - .785) * t, e[2] * t) for t in (.45, .58)]; K([(s * q[0], q[1], q[2], .041) for q in m], GOLD, .003); m = [tuple(np.array(e) + (np.array(d) - e) * t) for t in (.62, .82)]; K([(s * q[0], q[1], q[2], .031) for q in m], GOLD, .003)
    return p, K, E


def schurz(h, y0, c=CREME_, g=GOLD):
    """Gefältelter Leinenschurz mit Goldgürtel und Mittelstück als eigenes, scharf begrenztes Netz (Maße wie goettin)."""
    fa = (lambda th, y: 1 + .035 * np.sin(th * 26) * np.clip((.55 * h + y0 - y) / (.2 * h), 0, 1) - .03 * np.clip(np.cos(th), 0, 1) * 0) if S.art == 'voll' else None; P = [(.094, .568), (.104, .50), (.120, .42), (.136, .335), (.134, .325)]; m = dreh([(r * h, y0 + y * h) for r, y in P][::-1], seg(104, 18, 9, 7, 5), 'samt', c, mod=fa, hart=80, skal=.6); i = dreh([(r * h * .97, y0 + y * h) for r, y in P[:4]], seg(40, 12, 7), 'samt', c, skal=.6)
    if nah(): m = m + M(i.P, -i.N, i.U, i.C * .55, i.G, i.F[:, ::-1])
    m = m + dreh([(.094 * h, y0 + .548 * h), (.104 * h, y0 + .552 * h), (.104 * h, y0 + .574 * h), (.094 * h, y0 + .578 * h)], seg(48, 16, 8), 'metall', g, 1., hart=30, laengs=False)
    m = m.s_(1.16, 1, .92).t(0, 0, .006 * h); form = np.array([(-.026, 0), (.026, 0), (.036, -.235), (0, -.262), (-.036, -.235)]) * h; q = platte(form, .012 * h, .003 * h, 'metall', g, 1., unten=False) if S.art == 'voll' else lochplatte(form, [], .012 * h, 'metall', g, g=1.)
    if S.art in ('voll', 'pc'): q = q + sum((lochplatte(np.array([(-.022, y), (.022, y), (.024, y - .022), (-.024, y - .022)]) * h, [], .0135 * h, 'email', f, g=.3) for y, f in ((-.03, LAPIS), (-.08, TUERKIS), (-.13, KARNEOL), (-.18, LAPIS))), M())
    return m + q.r(-11, 0, 0).t(0, y0 + .560 * h, .094 * h)


def was_stab(h, r=0.03, c=GOLD):
    """Was-Zepter: gegabelter Fuß, Schaft mit Ringen, stilisierter Tierkopf."""
    m = rohr([(0, .12, 0), (0, h, 0)], r, seg(12, 6, 4), 'metall', c, 1.0) + sum((rohr([(0, .16, 0), (0, .06, s * .035), (0, 0, s * .06)], r * .7, seg(8, 5, 3), 'metall', c, 1.0) for s in (-1, 1)), M()); k = h * .045
    m = m + rohr(spline([(0, h - .02, 0), (0, h + k * .8, -k * .1), (0, h + k * 1.4, k * .6), (0, h + k * 1.0, k * 2.4)], je(voll=5, pc=2, q=1)), lambda t: r * (1.3 - .7 * t), seg(10, 5, 4), 'metall', c, 1.0) + sum((rohr([(s * k * .25, h + k * 1.3, 0), (s * k * .35, h + k * 2.6, -k * .5)], lambda t: r * (.6 - .45 * t), seg(7, 4, 3), 'metall', c, 1.0) for s in (-1, 1)), M())
    return m + (sum((dreh([(r, y), (r * 1.5, y + .02), (r, y + .04)], seg(12, 6, 4), 'email', [LAPIS, TUERKIS, KARNEOL][i % 3], .3, laengs=False) for i, y in enumerate(np.linspace(h * .25, h * .95, 5))), M()) if nah() else M())


@modell('Anubis', 'Anubiswächter', G, 'SG_Anubis', stufen=2, ao=0.4, note='Schakalgott aus dunklem Stein mit Gold; Augen glimmen, das Juwel am Zepter pulsiert')
def anubis(a):
    B = '#34375c'; a += block(1.60, 0.34, 1.60, 41, GRANIT, 0.03, 4, ohne='-y').t(0, 0.17, 0) + block(1.36, 0.42, 1.36, 42, NACHTS, 0.025, 2, ohne='-y').t(0, 0.55, 0)
    for f in range(4): a += (inschrift(1.20, 0.26, 43 + f, 5, GOLD, LAPIS, 0.012, gold=True).t(0, 0.55, 0.697) if S.art != 'q' else fries(1.2, .26, 'gold').t(0, .55, .69)).r(0, f * 90, 0) if nah() else M()
    y0, h = 0.76, 3.84; g = gruppe(.03); p, K, E = goettin(g, y0, h, B, CREME_, LAPIS, ((.178, .64, -.015), (.185, .505, .03)), ((.215, .65, -.02), (.232, .665, .080)))
    K([(0, .85, -.004, .036), (0, .905, .004, .046)], B); E((0, .915, .012), (.050, .048, .060), B); K([(0, .908, .055, .034), (0, .893, .105, .023), (0, .885, .150, .017)], B, .015); E((0, .892, .164), (.013, .010, .010), '#14162c', .003)
    for s in (-1, 1): K([(s * .030, .945, -.006, .022), (s * .040, 1.00, -.014, .018), (s * .044, 1.080, -.016, .004)], B, .008); K([(s * .034, .965, .008, .010), (s * .043, 1.045, -.002, .003)], GOLD, .003); K([(s * .040, .935, -.030, .032), (s * .066, .87, .010, .030), (s * .072, .80, .052, .024)], LAPIS, .008)
    E((0, .915, -.030), (.056, .062, .046), LAPIS, .008)
    def malen(P, N, C, G):
        y = (P[:, 1] - y0) / h; blau = np.abs(C - lin(LAPIS)).sum(1) < .25; st = blau & (np.sin(y * 230) > .55) & (y > .78); C[st] = lin(GOLD); G[st] = 1; return C, G
    a += bildwerk(g, (-.95, y0 - .02, -.55), (1.1, 5.0, .85), .022, (42000, 3000, 640, 220, 110), skal=.6, malen=malen if S.art in ('voll', 'pc') else None, patina=.10); a += schurz(h, y0) + halskragen(.062 * h, .150 * h, .10 * h).t(0, y0 + .845 * h, -.01) if nah() else schurz(h, y0)
    a += was_stab(3.95, .032).t(.89, y0, .33); a += ankh(.62, .05).t(-.185 * h, y0 + .335 * h, .115 + .03) if nah() else M(); augen(a, .125, y0 + .926 * h, .235, .034, ph=.3)
    a.teil((edelstein(.085, '#8ff6ff', n=8, fass=True, mat='aqua') + edelstein(.085, '#8ff6ff', n=8, fass=True, mat='aqua').r(0, 180, 0)).t(.89, 4.60, .36), (.89, 4.60, .34), pulst(.20, 3)); a += wehenring(.82, .82, .36, .18, 47)


@modell('Horus', 'Falkenstatue', G, 'SG_Horus', stufen=2, ao=0.4, note='Horusfalke mit Doppelkrone auf Säulenstumpf; die Schwingen heben sich')
def horus(a):
    a += ohne_unten(dreh(spline([(0, 0), (.70, 0), (.72, .10), (.60, .22), (.54, .45), (.50, 1.20), (.58, 1.48), (.70, 1.62), (.70, 1.76), (0, 1.76)], je(voll=3, pc=2, q=1), (1, 2, 7, 8)), seg(48, 16, 8), 'stein', NACHTS, .1, laengs=False)) + friesring(.522, .82, .40, 'gold', int(je(voll=48, pc=16, q=8)), .512)
    a += sum((dreh([(r_, y), (r_ + .03, y + .03), (r_, y + .06)], seg(48, 16, 8), 'metall', GOLD, 1., laengs=False) for r_, y in ((.555, .36), (.50, 1.12), (.70, 1.66))), M()) if nah() else M()
    B = '#33477e'; g = gruppe(.05); E = lambda q, r, c, k=.05, d=None: g.ei('k', q, r, c, dreh=d or (0, 0, 0), k=k)
    E((0, 2.42, -.02), (.36, .58, .38), B, d=(-12, 0, 0)); E((0, 2.42, .13), (.29, .50, .29), GOLD, .03, (-12, 0, 0)); g.kette('k', [(0, 2.80, .02, .25), (0, 3.05, .07, .22)], B, k=.08); E((0, 3.15, .10), (.235, .225, .27), B); E((0, 3.07, .20), (.16, .13, .16), CREME_, .02); g.kette('k', [(0, 3.17, .33, .075), (0, 3.13, .42, .055), (0, 3.05, .455, .015)], GOLD, k=.015)
    for s in (-1, 1):
        g.kette('k', [(s * .16, 2.10, .06, .17), (s * .17, 1.88, .10, .075), (s * .17, 1.80, .12, .06)], GOLD, k=.04)
        for q in (-1, 0, 1): g.kette('k', [(s * .17, 1.80, .14, .045), (s * .17 + q * .10, 1.80, .32, .036), (s * .17 + q * .12, 1.765, .40, .012)], GOLD, k=.012)
    g.quader('k', (0, 1.98, -.40), (.17, .36, .045), .03, B, dreh=(14, 0, 0), k=.05)
    def schuppen(P): r = np.floor(P[:, 1] * 15); u = np.arctan2(P[:, 0], P[:, 2]) * 7 + (r % 2) * .5; return np.where((P[:, 1] < 2.95) & (P[:, 1] > 1.95), .012 * (1 - (P[:, 1] * 15 - r)) * (1 - .8 * np.abs((u % 1) * 2 - 1) ** 2), 0)
    def malen(P, N, C, G):
        X = np.abs(P[:, 0]); st = (P[:, 2] > .12) & (X > .10) & ((np.abs(X - .195) < .028) & (P[:, 1] < 3.16) & (P[:, 1] > 2.92) | (np.abs(P[:, 1] - 3.235) < .016) & (X > .11)); C[st] = lin('#171b3a'); return C, G
    a += bildwerk(g, (-.55, 1.70, -.62), (.55, 3.5, .60), .014, (34000, 2200, 520, 180, 90), skal=.4, hoehe=schuppen if S.art == 'voll' else None, malen=malen if S.art in ('voll', 'pc') else None, patina=.05)
    a += dreh(spline([(.235, 3.24), (.25, 3.30), (.26, 3.52), (.235, 3.50), (.20, 3.36)], je(voll=3, pc=1, q=1)), seg(32, 12, 7), 'email', KARNEOL, .3, laengs=False).t(0, 0, .06) + dreh(spline([(.21, 3.28), (.20, 3.50), (.135, 3.74), (.10, 3.82), (.115, 3.88), (.08, 3.94), (0, 3.95)], je(voll=4, pc=2, q=1)), seg(28, 10, 6), 'email', CREME_, .25, laengs=False).t(0, 0, .06); a += (uraeus(.30).t(0, 3.28, .30) + rohr(spline([(0, 3.44, .30), (0, 3.62, .40), (0, 3.70, .34), (0, 3.64, .29)], je(voll=6, pc=3, q=1)), .012, seg(7, 4, 3), 'metall', GOLD, 1.)) if nah() else M(); augen(a, .185, 3.185, .245, .034, '#ffc050', 'sonne')
    for s in (-1, 1):   # Schwingen: drei Lagen Federn, am Bug aufgehängt
        w = M(); L = ((6, .98, .15, LAPIS, .0), (5, .66, .15, TUERKIS, .035), (4, .38, .16, KARNEOL, .065)) if S.art != 'qf' else ((3, .98, .28, LAPIS, 0),)
        for n, l, b, c, vor in L if S.art != 'pcf' else L[:2]:
            for i in range(n): t = i / max(1, n - 1); w = w + feder(l * (1 - .16 * t), b, .022, c, GOLD).r(0, 0, -90 + 9 * (t - .3)).t(.02 - t * .015, .10 - .06 * t, 0).r(0, 90, 0).t(vor + .02 * np.sin(t * 3), 0, .20 - .50 * t)
        w = w + rohr(spline([(.03, .02, .28), (.075, .14, .12), (.07, .13, -.12), (.02, .02, -.34)], je(voll=5, pc=2, q=1)), .055, seg(10, 5, 4), 'metall', GOLD, 1.); q = w if s > 0 else w.sx(); a.teil(q.t(s * .345, 2.82, -.05), (s * .35, 2.92, -.05), pendelt(6, 2, (0, 0, 1), ph=.5 if s > 0 else 0))
    a += wehenkreis(.72, .34, .17, 51)


@modell('Widdersphinx', 'Widdersphinx', G, 'SG_Widdersphinx', stufen=2, ao=0.4, misch=1.3, note='Widder der Prozessionsallee mit Königsfigur zwischen den Pranken; die Sonnenscheibe glimmt')
def widdersphinx(a):
    a += block(1.42, 0.24, 3.26, 61, OCKER, 0.025, 6, ohne='-y').t(0, .12, -.065) + block(1.28, .26, 3.08, 62, ST, .02, 3, ohne='-y').t(0, .36, -.075)
    for s in (-1, 1): a += (inschrift(2.8, .18, 63 + s, 15, HELLS, LAPIS, .012).r(0, s * 90, 0).t(s * .656, .365, -.075)) if nah() else M()
    a += inschrift(1.08, .18, 66, 6, HELLS, LAPIS, .012).t(0, .365, 1.482) if nah() else M()
    g = gruppe(.03); c = HELLS; g2 = loewe(gruppe(.03), c)   # großer Löwenleib verkleinert
    def einf(m): m = m.kopie(); m.P = m.P * [.255, .34, .262] + [0, .49 - .8 * .34, -.02]; m.N = norm(m.N / [.255, .34, .262]); return m
    a += einf(bildwerk(g2, (-2.75, .72, -6.35), (2.75, 3.7, 5.85), .062, (24000, 1500, 420, 110, 60), skal=.9, hoehe=rippen if S.art == 'voll' else None, patina=.45))
    g.kette('k', [(0, 1.30, .30, .25), (0, 1.62, .42, .20), (0, 1.84, .52, .20)], c, k=.08); g.ei('k', (0, 1.95, .60), (.21, .21, .25), c); g.kette('k', [(0, 1.90, .74, .155), (0, 1.80, .96, .115), (0, 1.76, 1.04, .10)], c, k=.05); g.ei('k', (0, 1.70, 1.10), (.075, .03, .05), TIEF, k=.012)
    for s in (-1, 1): g.ei('k', (s * .05, 1.80, 1.125), (.022, .016, .02), TIEF, k=.008); g.ei('k', (s * .165, 1.99, .74), (.05, .035, .04), '#2a2430', k=.012); g.kette('k', [(s * .20, 2.0, .52, .045), (s * .36, 1.90, .50, .05), (s * .42, 1.86, .50, .02)], c, k=.02)
    def wolle(P): return .016 * np.abs(np.sin(P[:, 1] * 38 + 1.5 * np.sin(P[:, 0] * 30))) * (P[:, 2] < .62) * (P[:, 1] < 1.95)
    a += bildwerk(g, (-.5, 1.05, .0), (.5, 2.25, 1.25), .013, (14000, 1000, 260, 70, 40), skal=.6, hoehe=wolle if S.art == 'voll' else None, patina=.25)
    for s in (-1, 1):   # gedrehte Hörner
        w = np.linspace(-.5, 5.0, je(voll=40, pc=12, q=7, pcf=5, qf=4)); r_ = .235 - .024 * w; H_ = rohr(np.stack([.17 + .055 * w * .6, 1.93 + np.cos(w) * r_, .60 - np.sin(w) * r_ * 1.05], 1), lambda t: .078 * (1 - .80 * t) * (1 + (.09 * np.sin(t * 90) if S.art == 'voll' else 0)), seg(14, 7, 5, 4, 4), 'metall', GOLD, 1.); a += H_ if s > 0 else H_.sx()
    a += halskragen(.17, .34, .12).r(18, 0, 0).t(0, 1.52, .36) if nah() else M()
    if S.art in ('voll', 'pc'):   # Königsfigur unter dem Kinn
        q = gruppe(.012); q.kette('k', [(0, .50, .82, .115), (0, .80, .80, .085), (0, 1.02, .79, .12), (0, 1.10, .79, .055)], OCKER, k=.03, sx=1.1, sy=.7)
        for s in (-1, 1): q.kette('k', [(s * .115, 1.04, .80, .036), (s * .12, .86, .86, .030), (-s * .03, .92, .90, .024)], OCKER, k=.015)
        a += bildwerk(q, (-.25, .47, .6), (.25, 1.25, 1.05), .010, (5000, 300, 80, 40, 30), skal=1, patina=.1) + pharao(.40, OCKER, (HELLS, LAPIS), streifen=6, kragen=False, tri=(3000, 160, 60, 30, 20), vox=.024).t(0, 1.04, .80)
    so = dreh(spline([(0, .05), (.14, .045), (.20, .02), (.21, 0), (.20, -.02), (.14, -.045), (0, -.05)], je(voll=3, pc=1, q=1)), seg(32, 12, 8), 'weiss', '#ffc258').r(90, 0, 0).stoff('sonne') + dreh([(.20, -.03), (.235, -.02), (.235, .02), (.20, .03)], seg(36, 14, 8), 'metall', GOLD, 1., hart=30).r(90, 0, 0); a.teil(so.t(0, 2.485, .55), (0, 2.5, .55), pulst(.06, 3)); a += uraeus(.22).t(0, 2.20, .74) if nah() else M()
    a += wehenring(.72, 1.65, .30, .18, 68).t(0, 0, -.065)

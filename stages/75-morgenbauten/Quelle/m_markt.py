"""Handwerk und Handel: Schmiede, Gewächshaus, Marktstände, Heuwagen, Bienenhaus."""
from kern import *
from kern import _brocken, _brett


def amboss(c='#8a8c9c'):
    """Amboss auf Eichenklotz, Bahn auf 0,86 m, Horn nach +x."""
    F = sg.Polygon([(-.13, 0), (.13, 0), (.11, .04), (.055, .08), (.055, .15), (.13, .20), (.20, .22), (.22, .26), (-.20, .26), (-.20, .20), (-.055, .15), (-.055, .08), (-.11, .04)]); m = platte_(F, .13, c, 'metall').t(0, .56, 0); m = m + rohr([(.18, .775, 0), (.30, .785, 0), (.42, .815, 0)], lambda t: .045 * (1 - .82 * t), nq(je(voll=14, pc=9, q=6, pcf=4, qf=4)), 'metall', c, .6)
    return m + dreh([(.27, 0), (.26, .05), (.23, .30), (.24, .56), (0, .57)], nq(je(voll=24, pc=14, q=9, pcf=6, qf=5)), 'rinde', '#a07050', hart=50) + (ringband(.245, .46, .04, .010, EI2, nq(je(voll=24, pc=14, q=9))) if nah() else M())


def zange(l=.6, c='#6a6c7c'): return rohr([(-.03, 0, 0), (.02, l * .7, 0), (-.03, l * .85, 0), (0, l, 0)], .010, 5, 'metall', c, .6) + rohr([(.03, 0, .01), (-.02, l * .7, .01), (.03, l * .85, .01), (0, l, .01)], .010, 5, 'metall', c, .6)
def hammer(l=.42, k=.07, c='#7c7e90'): return rohr([(0, 0, 0), (0, l, 0)], .014, 6, 'eiche', HELL) + quader(k * 2.2, k, k, 'metall', .008 if S.art == 'voll' else 0, 0, c, g=.6).t(0, l, 0)
def schwert(l=.95, c='#cfd4e4', gr=ROT):
    F = sg.Polygon([(-.030, .20), (.030, .20), (.026, l - .10), (0, l), (-.026, l - .10)]); return platte_(F, .012, c, 'metall') + quader(.20, .028, .034, 'metall', 0, 0, GOLD, g=1.).t(0, .19, 0) + rohr([(0, .03, 0), (0, .18, 0)], .014, 6, 'leder', gr) + kugel(.024, nq(7), 'metall', GOLD).t(0, .015, 0)
def schild_(r=.30, c=TUERKIS, c2=CREME): return dreh([(0, .075), (r * .30, .070), (r * .8, .030), (r * .96, 0)], nq(je(voll=28, pc=16, q=9)), 'eiche', c, hart=170, laengs=False).r(90, 0, 0) + ringband(r * .95, 0, .05, .02, EI, nq(je(voll=28, pc=16, q=9))).r(90, 0, 0) + kugel(.06, nq(9), 'metall', GOLD, 1.).t(0, 0, .07) + (sum((quader(.06, r * .62, .012, 'eiche', 0, 1, c2).t(0, r * .55, .052).r(0, 0, 90 * i) for i in range(4)), M()) if nah() else M())
def eimer(r=.15, h=.27, inhalt=None): return dreh([(0, .01), (r * .8, .01), (r * .82, 0), (r, h), (r * .92, h), (r * .75, .03)], nq(je(voll=20, pc=12, q=7, pcf=5, qf=4)), 'eiche', HELL, hart=40) + (ringband(r * .87, h * .25, .025, .008, EI2, nq(12)) + ringband(r * .97, h * .8, .025, .008, EI2, nq(12)) if nah() else M()) + (rohr([(np.cos(t) * r, h + np.sin(t) * r * .9, 0) for t in np.linspace(0, np.pi, 7)], .008, 4, 'metall', EI2, .6) if nah() else M()) + (dreh([(r * .92, h * .78), (0, h * .80)], nq(10), 'weiss', inhalt, laengs=False) if inhalt else M())


# ================================================================ Schmiede
@modell('Schmiede', 'Dorfschmiede', G, stufen=2, ao=.55, note='Offene Halle mit Schieferdach, gemauerte Esse mit Rauchfang, lodernder Glut und pumpendem Blasebalg, Amboss mit glühendem Eisen und Funken, Löschtrog, Werkzeugwand, fertige Schwerter und Schilde, Schleifstein dreht sich. Begehbar, vorn und rechts offen, Boden 0,08 m')
def schmiede(a):
    W, L = 3.0, 2.5; yT = 2.65; dl, ln, gf0 = dachlinie(W, 5.0, yT); d = .40
    for x in np.linspace(-W + .1, W - .1, 7 if nah() else 2):   # Plattenboden
        for z in np.linspace(-L + .4, L - .2, 5 if nah() else 1): pass
    a += _platten(2 * W + .3, 2 * L + .3, 9001)
    a += bruchwand(2 * W, yT, d, 9002, giebel=lambda x: gf0(x) - .14, rueck=2).r(0, 180, 0).t(0, 0, -L + d / 2); a += bruchwand(2 * L - d, 1.15, d, 9003, rueck=2).r(0, -90, 0).t(-W + d / 2, 0, d / 2)
    for x, z in ((-W + .15, L - .1), (-1.0, L - .1), (1.0, L - .1), (W - .15, L - .1), (W - .15, 0), (-W + .18, 0)): a += holz((x, .0 if x > -2.5 else .9, z), (x, yT, z), .22, .22, MITTEL); a += klotz((.22, .14, .22), 9010 + int(x * 7 + z), 9, GRAU[1], moos=MOOS, mh=1.).t(x, .06, z) if nah() and x > -2.5 else M()
    for s in (-1, 1):
        a += holz((s * (W - .15), yT + .06, -L - .3), (s * (W - .15), yT + .06, L + .35), .20, .20, DUNKEL, n=(1, 0, 0))
        if nah():
            for z in (0, L - .1): a += holz((s * (W - .15), yT - .75, z), (s * (W - .85), yT + .05, z), .12, .11, MITTEL)
            for x in (-1., 1.): a += holz((x, yT - .7, L - .1), (x + s * .62, yT + .03, L - .1), .12, .11, MITTEL)
    for z in (0, L - .1): a += holz((-W + .1, yT + .06, z), (W - .1, yT + .06, z), .20, .20, DUNKEL)
    a += holz((0, yT + .1, L - .1), (0, 4.85, L - .1), .16, .16, DUNKEL) + holz((-1.7, yT + .1, L - .1), (0, 4.0, L - .1), .13, .12, MITTEL) + holz((1.7, yT + .1, L - .1), (0, 4.0, L - .1), .13, .12, MITTEL)
    da, gf = ziegelhaube(W, L, 5.0, yT, D_VIOLETT, 5, .50, .50, 15, 9); a += da
    # Esse mit Fang und Schornstein
    xe, ze = -1.35, -1.55; H = .82
    a += bruchwand(1.9, H, .30, 9020, [(-.42, 0, .42, .30, .28)], feld=.42, reihen=3, rueck=False).t(xe, 0, ze + .62) + bruchwand(1.25, H, .30, 9021, feld=.42, reihen=3, rueck=False).r(0, 90, 0).t(xe + .80, 0, ze) + bruchwand(1.25, H, .30, 9022, feld=.42, reihen=3, rueck=False).r(0, -90, 0).t(xe - .80, 0, ze)
    if nah(): a += sum((_brocken((.23, .055, .16), 9030 + i, 6, 22, 3, .05, (.95, 1.06), .012, ST[i % 4], nmin=1).t(xe - .72 + .48 * i, H + .04, ze + .64) for i in range(4)), M()) + sum((_brocken((.15, .055, .20), 9040 + i, 6, 22, 3, .05, (.95, 1.06), .012, ST[(i + 1) % 4], nmin=1).t(xe + s * .82, H + .04, ze - .42 + .42 * i + .1) for s in (-1, 1) for i in range(2)), M())
    a += quader(1.45, .06, 1.2, 'erde', 0, 0, '#4a3c38').t(xe, H - .10, ze); a += glut((xe, H - .06, ze + .05), .46, 46, 9050); feuer(a, (xe, H - .02, ze + .02), .62, .24, 9051, 5)
    ho = [(-.98, 1.90), (-.98, 2.05), (-.34, 3.05), (-.34, 6.05), (.34, 6.05), (.34, 3.05), (.98, 2.05), (.98, 1.90)]; hz_ = [(.80, 1.90), (.80, 2.05), (.32, 3.05), (.32, 6.05)]
    for i in range(3):   # Fang als Pyramidenstumpf, dann Schaft
        (w0, y0), (w1, y1) = [(.98, 1.90), (.98, 2.08), (.36, 3.05), (.36, 5.75)][i:i + 2]; (t0, _), (t1, _) = [(.80, 0), (.80, 0), (.33, 0), (.33, 0)][i:i + 2]; a += _stumpf(w0, t0, y0, w1, t1, y1, ['eiche', 'ziegel', 'ziegel'][i], [DUNKEL, '#c8866a', '#b87258'][i]).t(xe, 0, ze - .05)
    a += quader(.98, .12, .92, 'stein', .02 if pc_() else 0, 0, '#a89898').t(xe, 5.80, ze - .05) + sum((quader(.12, .26, .12, 'stein', 0, 1, '#b8a8a0').t(xe + sx * .34, 5.98, ze - .05 + sz * .30) for sx in (-1, 1) for sz in (-1, 1)), M()) + quader(1.02, .09, .96, 'stein', .02 if pc_() else 0, 0, '#c8b8a8').t(xe, 6.14, ze - .05)
    if nah():
        for s in (-1, 1): a += holz((xe + s * .92, H, ze + .70), (xe + s * .92, 1.95, ze + .70), .12, .12, DUNKEL)
        # Blasebalg
        bx, bz = xe - 1.12 + 2.35, ze + .05; F = [(-.42, -.02), (-.30, .26), (.10, .30), (.38, .10), (.38, -.10), (.10, -.30), (-.30, -.26), (-.42, -.02)]; O = sg.Polygon([(x * 1.25, y) for x, y in F[:-1]]); br = _brett(O, .04, HELL).r(-90, 0, 0); a += br.t(bx + .1, .62, bz) + rohr([(bx - .36, .64, bz), (bx - .62, .70, bz)], lambda t: .055 - .025 * t, 8, 'metall', EI2, .6) + sum((holz((bx + x, .08, bz + z), (bx + x, .60, bz + z), .08, .08, MITTEL) for x in (-.18, .36) for z in (-.18, .18)), M())
        a.teil(br.r(0, 0, 12).t(bx + .12, .88, bz) + rohr([(bx + .5, .97, bz), (bx + 1.0, 1.10, bz)], .022, 6, 'eiche', MITTEL), (bx - .36, .70, bz), pendelt(8, 6, (0, 0, 1)))
        for k in range(3): q = (k + .5) / 3; m = flaeche(lambda u, v: np.stack([np.interp(u * 7, range(8), [p[0] * 1.25 * (.93 + .05 * np.sin(np.pi * 1)) for p in F]) * (1 + .05 * np.sin(v * np.pi)), (v - .5) * .085, np.interp(u * 7, range(8), [p[1] for p in F]) * (1 + .10 * np.sin(v * np.pi))], -1), nq(14), nq(3), 'leder', '#b87048', minu=7, minv=2, beid=True); a.teil(m.r(0, 0, 11 * q).t(bx + .11, .66 + .21 * q, bz), (bx - .36, .70, bz), pendelt(8 * q, 6, (0, 0, 1)))
        # Amboss, Eisen, Funken
        ax, az = .55, .25; a += amboss().r(0, -25, 0).t(ax, .06, az); g = rng(9060); ei = quader(.34, .028, .04, 'metall', 0, 0, '#ffb050'); ei = ei.stoff('gluehen'); a.teil(ei.r(0, -25, 0).t(ax - .06, .895, az), (ax, .895, az), pulst(.04, 9)); a.licht.append((ax, 1.0, az)); a += hammer(.44, .075).r(88, 40, 0).t(ax + .10, .93, az - .20)
        for i in range(je(voll=9, pc=7, q=3)): p = (ax - .06 + g.uniform(-.06, .06), .96, az + g.uniform(-.05, .05)); a.teil(kugel(.010, nq(5), 'weiss', '#ffd070').s_(1, 1.8, 1).stoff('flamme').t(*p), p, funkelt(.8 + .1 * (i % 3), 6 + i % 5, ph=i * .13))
        # Löschtrog mit Wasser und Dampf, Schleifstein
        tx, tz = 2.05, -.95; a += sum((quader(1.05, .42, .05, 'eiche', .010 if pc_() else 0, 0, HELL).t(tx, .30, tz + s * .24) + quader(.05, .42, .44, 'eiche', 0, 2, HELL).t(tx + s * .50, .30, tz) + quader(.05, .46, .54, 'metall', 0, 1, EI2).t(tx + s * .34, .30, tz) for s in (-1, 1)), M()) + quader(.98, .02, .44, 'weiss', 0, None, WASSER, bs=1, tl=9).t(tx, .42, tz); a += zange(.62).r(0, 20, 62).t(tx + .22, .40, tz)
        sx, sz = 2.15, 1.35; st = dreh([(.05, .05), (.33, .05), (.34, .04), (.34, -.04), (.33, -.05), (.05, -.05), (.05, .05)], nq(je(voll=32, pc=20, q=11)), 'stein', '#d8c8b8', hart=30, laengs=False).r(90, 0, 0) + rohr([(0, 0, -.22), (0, 0, .24), (.12, 0, .24), (.12, 0, .34)], .018, 6, 'metall', EI2, .6); a.teil(st.t(sx, .72, sz), (sx, .72, sz), dreht(3, (0, 0, 1))); a += sum((holz((sx + s * .26, .06, sz + q * .16), (sx, .74, sz + q * .16), .07, .06, MITTEL) for s in (-1, 1) for q in (-1, 1)), M()) + quader(.62, .12, .22, 'eiche', 0, 0, HELL).t(sx, .34, sz)
        # Werkzeugwand, Schwerter, Schilde, Hufeisen
        zb = -L + d + .06; a += holz((.05, 1.95, zb), (2.55, 1.95, zb), .10, .05, HELL) + holz((.05, 1.25, zb), (2.55, 1.25, zb), .10, .05, HELL)
        for i, m in enumerate((zange(.55), hammer(.42, .07), zange(.62), hammer(.36, .055), hammer(.5, .085))): a += m.r(180, 0, 0).t(.22 + .22 * i, 1.93 if i != 1 else 1.93, zb + .06)
        for i, c in enumerate((ROT, TUERKIS, GELB)): a += schwert(.95, gr=c).r(0, 0, 180).t(1.45 + .22 * i, 1.98, zb + .05)
        a += schild_(.30, TUERKIS).t(2.35, 1.62, zb + .06) + schild_(.26, ROT, CREME).t(-W + d + .10, 1.62, .95 - .0).r(0, 0, 0) if False else schild_(.30, TUERKIS).t(2.35, 1.60, zb + .06)
        for i in range(4): a += rohr([(np.sin(t) * .075, np.cos(t) * .085, 0) for t in np.linspace(-2.5, 2.5, 9)], .014, 4, 'metall', '#8a8ca0', .6).r(0, 0, 0).t(.3 + .24 * i, 1.13, zb + .04)
        a += fass_(.27, .72, HELL, False, '#5a4a48').t(-W + .8, .06, .9) + sum((schwert(.95, gr=[ROT, GRUEN, WEIN_][i]).r(6 - 5 * i, 50 * i, 178).t(-W + .72 + .08 * i, 1.35, .88) for i in range(3)), M())
        a += kiste_(.62, .34, .5, HELL, 3).t(-W + .85, .06, 1.75) + sum((_brocken((.085, .07, .08), 9070 + i, 5, 8, 4, .3, c='#3c3438', nmin=1, hell=.4).t(-W + .85 + g.uniform(-.2, .2), .36 + g.uniform(0, .07), 1.75 + g.uniform(-.15, .15)) for i in range(je(voll=12, pc=9, q=4))), M()); a += eimer(.15, .27, WASSER).t(1.35, .06, -.35)
        for s, x in ((0, -1.), (1, 1.)): la = laterne_klein([TUERKIS, ROT][s]); a.teil(la.t(x, yT - .28, L + .08), (x, yT - .12, L + .08), pendelt(4, 3, (0, 0, 1), ph=s * .4)); a.licht.append((x, yT - .5, L + .08)); a += holz((x, yT - .10, L - .1), (x, yT - .10, L + .16), .05, .05, DUNKEL, n=(1, 0, 0))
        # Schild über dem Eingang: Hammer und Hufeisen
        sc = _brett(sg.Point(0, 0).buffer(.36, 6), .05, HELL) + rohr([(np.sin(t) * .20, np.cos(t) * .22 + .02, .04) for t in np.linspace(-2.45, 2.45, 13)], .030, 6, 'metall', EI, .8) + hammer(.40, .08).r(0, 0, 35).t(.12, -.20, .05); a.teil(sc.t(0, yT + .42, L + .25) + rohr([(-.2, yT + .70, L + .25), (-.2, yT + 1.02, L + .22)], .008, 4, 'metall', EI2) + rohr([(.2, yT + .70, L + .25), (.2, yT + 1.02, L + .22)], .008, 4, 'metall', EI2), (0, yT + 1.02, L + .23), pendelt(4, 2, (1, 0, 0))); a += holz((-.4, yT + 1.04, L + .2), (.4, yT + 1.04, L + .2), .07, .10, DUNKEL)
        tuffs(a, [(-W - .2, 0, 1.6), (W + .3, 0, -1.6), (W + .3, 0, 1.2), (-1.7, 0, L + .35), (-W - .2, 0, -1.2)], .36, 12, 9080)


def _stumpf(w0, t0, y0, w1, t1, y1, stoff, c):
    """Vierseitiger Stumpf ohne Deckel (halbe Maße unten/oben), Texturen in Metern."""
    m = M(); E0 = [(-w0, t0), (w0, t0), (w0, -t0), (-w0, -t0)]; E1 = [(-w1, t1), (w1, t1), (w1, -t1), (-w1, -t1)]; n = je(voll=8, pc=4, q=2, pcf=1, qf=1) if y1 - y0 > .5 else 1
    for i in range(4):
        a, b, p, q = (A3(E0[i][0], y0, E0[i][1]), A3(E0[(i + 1) % 4][0], y0, E0[(i + 1) % 4][1]), A3(E1[i][0], y1, E1[i][1]), A3(E1[(i + 1) % 4][0], y1, E1[(i + 1) % 4][1])); l = np.linalg.norm(b - a); h = np.linalg.norm((p + q) / 2 - (a + b) / 2); T = np.linspace(0, 1, n + 1); L_, R_ = a + (p - a) * T[:, None], b + (q - b) * T[:, None]; P = np.r_[L_, R_]; no = norm(np.cross(b - a, p - a)); k = np.arange(n); F = np.r_[np.stack([k, k + n + 1, k + n + 2], 1), np.stack([k, k + n + 2, k + 1], 1)]; br = np.linalg.norm(R_ - L_, axis=1); m = m + M(P, np.tile(no, (len(P), 1)), uv(stoff, np.r_[l / 2 - br / 2, l / 2 + br / 2], np.r_[T * h, T * h], .13 * i, .5), np.tile(lin(c), (len(P), 1)), None, F)
    return beide(m, .55) if nah() else m


def _platten(b, t, seed, farben=('#d8c8b4', '#c8b8a8', '#e4d4bc', '#bcb0a4'), y=.08, feld=.75):
    """Steinplattenboden, Oberkante y, leicht unregelmäßige Fugen."""
    g = rng(seed); nx, nz = (max(2, int(round(b / feld))), max(2, int(round(t / feld)))) if nah() else (1, 1); nx, nz = (max(2, nx * 2 // 3), max(2, nz * 2 // 3)) if S.art == 'q' else (nx, nz); X = np.linspace(-b / 2, b / 2, nx + 1); m = quader(b - .06, .10, t - .06, 'erde', 0, 0, '#6a5c50', skal=.2).t(0, y - .075, 0)
    for j in range(nz):
        z0, z1 = -t / 2 + t * j / nz, -t / 2 + t * (j + 1) / nz; v = g.uniform(-.15, .15, nx + 1) * (b / nx); v[0] = v[-1] = 0; x = X + v
        for i in range(nx): m = m + quader(x[i + 1] - x[i] - .022, .07, z1 - z0 - .022, 'stein', .014 if pc_() else 0, 0, farben[int(g.integers(4))], bs=1, tl=3., skal=.6).t((x[i] + x[i + 1]) / 2, y - .035 + g.uniform(-.006, .006), (z0 + z1) / 2)
    return m


# ================================================================ Gewächshaus
@modell('Gewaechshaus', 'Gewächshaus', G, stufen=2, ao=.65, note='Zierliches Glashaus mit weißem Gerüst, geschwungenem Dach und Laterne; innen Hochbeete mit Tomaten, Kürbissen, Zauberblumen und leuchtenden Setzlingen, Topfbank, Gießkanne, Hängekörbe. Begehbar, Tür 1,3 × 2,2 m bei +z, Mittelgang 1,3 m, Boden 0,08 m')
def gewaechshaus(a):
    W, L, ye, H = 1.9, 2.8, 1.95, 3.35; g = rng(9200); RA_, D2 = '#f4f0e4', '#d8ecdc'; dl, ln, gf = dachlinie(W, H, ye, W + .12)
    a += _platten(2 * W + .1, 2 * L + .1, 9201, y=.08); ho = .55
    for s in (-1, 1): a += bruchwand(2 * L, ho, .26, 9202 + s, reihen=2, feld=.5).r(0, s * 90, 0).t(s * W, 0, 0)
    a += bruchwand(2 * W - .2, ho, .26, 9204, reihen=2, feld=.5).r(0, 180, 0).t(0, 0, -L) + sum((bruchwand(W - .80, ho, .26, 9205 + s, reihen=2, feld=.5).t(s * (W / 2 + .36), 0, L) for s in (-1, 1)), M())
    st = lambda p, q, b=.055, c=RA_: rohr([p, q], b / 2 * 1.2, 4, 'metall', c, 0., dreh_=45) if False else (lambda P, Q, n: sum((balken(P + (Q - P) * i / n, P + (Q - P) * (i + 1) / n, b, b, c, f=0, stoff='metall') for i in range(n)), M()))(A3(*p), A3(*q), 3 if S.art == 'q' and np.linalg.norm(A3(*p) - A3(*q)) > 3 else 1)
    nz = 6 if nah() else 2; Z = np.linspace(-L, L, nz + 1); ks = np.linspace(0, ln, je(voll=7, pc=5, q=4, pcf=3, qf=3))
    for s in (-1, 1):
        for z in Z:
            a += st((s * W, ho - .02, z), (s * W, ye + .02, z), .07); Q = [(s * dl(k)[0], dl(k)[1], z) for k in ks]; a += sum((st(p, q, .06) for p, q in zip(Q[:-1], Q[1:])), M())
        a += st((s * W, ho + .03, -L), (s * W, ho + .03, L), .10); a += st((s * W, ye, -L), (s * W, ye, L), .09)
        if nah(): a += st((s * W, (ho + ye) / 2, -L), (s * W, (ho + ye) / 2, L), .045) + sum((st((s * dl(k)[0], dl(k)[1], -L), (s * dl(k)[0], dl(k)[1], L), .040) for k in ks[1:-1]), M())
    a += st((0, H, -L - .1), (0, H, L + .1), .10)
    # Glas: helle, leicht spiegelnde Scheiben im Dach (nur jede zweite), Spiegelstreifen in den übrigen
    for zz in (-L, L):
        T = [(-W, W)] if zz < 0 else [(-W, -.72), (.72, W)]
        for x0, x1 in T: a += st((x0, ho + .03, zz), (x1, ho + .03, zz), .09)
        a += st((-W, ye, zz), (W, ye, zz), .09); X = [-1.27, -.64, 0, .64, 1.27] if zz < 0 else [-1.31, -.72, .72, 1.31]
        for x in X: a += st((x, ho if abs(x) != .72 or zz < 0 else .08, zz), (x, min(gf(x), H) - .02, zz), .055 if abs(x) != .72 else .08)
        if zz > 0: a += st((-.72, 2.2, zz), (.72, 2.2, zz), .07) + st((0, 2.2, zz), (0, H, zz), .055)
    if nah():
        for s in (-1, 1):   # schwache Glasflächen: Streifen, die das Licht fangen
            for i in range(nz):
                z0, z1 = Z[i] + .05, Z[i + 1] - .05
                for j in range(2): u = .18 + .30 * j; w = .16 - .06 * j; P = np.array([(s * W, ho + .15, z0 + (z1 - z0) * u), (s * W, ho + .15, z0 + (z1 - z0) * (u + w)), (s * W, ye - .12, z0 + (z1 - z0) * (u + w + .28)), (s * W, ye - .12, z0 + (z1 - z0) * (u + .28))]); a += _streif(P)
                for k0, k1 in zip(ks[:-1], ks[1:]): u = .20 + .1 * (i % 2); p, q = dl(k0 + .06), dl(k1 - .06); P = np.array([(s * p[0], p[1], z0 + (z1 - z0) * (u + .3)), (s * p[0], p[1], z0 + (z1 - z0) * (u + .46)), (s * q[0], q[1], z0 + (z1 - z0) * (u + .16)), (s * q[0], q[1], z0 + (z1 - z0) * u)]); a += _streif(P)
        for s in (-1, 1):   # Türflügel, offen
            K = Samm(); K += st((0, .02, 0), (0, 2.08, 0), .05) + st((.66, .02, 0), (.66, 2.08, 0), .05) + sum((st((0, y, 0), (.66, y, 0), .05) for y in (.04, .55, 1.32, 2.06)), M()) + quader(.60, .46, .02, 'eiche', 0, 1, TUERKIS).t(.33, .30, 0) + _streif(np.array([(.12, .66, 0), (.24, .66, 0), (.50, 1.9, 0), (.38, 1.9, 0)])); K.nach(a, s * .68, .08, L + .03, 0) if False else K.nach(a, s * .68, .08, L + .03, -70 if s > 0 else -110)
        # Dachzier
        n = je(voll=26, pc=16, q=8); a += sum((dreh([(0, .15), (.018, .08), (.030, .04), (.012, 0)], nq(6), 'metall', GOLD, 1.).t(0, H + .04, -L + 2 * L * i / (n - 1)) for i in range(n)), M()); a += knauf_(.55).t(0, H, L + .08) + knauf_(.55).t(0, H, -L - .08)
        # Hochbeete
        for s in (-1, 1): a += quader(.62, .46, 2 * L - .7, 'eiche', 0, 2, MITTEL).t(s * 1.38, .30, -.15) if False else sum((quader(.045, .15, 2 * L - .7, 'eiche', .008 if pc_() else 0, 2, DIELE[(j + (s > 0)) % 4], bs=1, tl=3.).t(s * 1.08, .16 + .155 * j, -.15) for j in range(3)), M()) + quader(.62, .04, 2 * L - .72, 'erde', 0, 2, '#ffd8a8', skal=.25).t(s * 1.38, .50, -.15) + sum((quader(.07, .50, .07, 'eiche', 0, 1, DUNKEL).t(s * 1.06, .30, z) for z in (-2.6, -.9, .7, 2.3)), M()) + quader(.62, .46, .045, 'eiche', 0, 0, HELL).t(s * 1.38, .31, 2.32)
        g = rng(9210)
        for i in range(je(voll=5, pc=5, q=4)):   # Tomaten an Stäben
            z = -2.45 + 1.02 * i * (4 / max(1, je(voll=5, pc=5, q=4) - 1)); p = A3(-1.38, .50, z); a += rohr([p, p + [0, 1.15, 0]], .012, 5, 'eiche', HELL); P = [p + [np.sin(t * 9) * .05, t * 1.05, np.cos(t * 9) * .05] for t in np.linspace(0, 1, 6)]; k = je(voll=22, pc=14, q=7); t = np.linspace(.12, 1, k); w = np.arange(k) * GOLDW; o = p + np.stack([np.sin(w) * .05, t * 1.05, np.cos(w) * .05], 1); K = stiel(P, .012, .006) + blaetter(o, np.stack([np.sin(w), 0 * w + .15, np.cos(w)], 1), np.tile([0, 1., 0], (k, 1)), .20, .14, rampe(['#3c7a28', '#6cae40', '#a8d048'], g.uniform(0, 1, k)), 'oval', je(voll=2, pc=1, pcm=0), 'blatt', 'gras', .5, g) + sum((frucht(.046, ['#f04028', '#ff7038', '#f8b040'][j % 3]).t(p[0] + np.sin(j * 2.4) * .12, p[1] + .30 + .12 * j, z + np.cos(j * 2.4) * .12) for j in range(je(voll=6, pc=5, q=3))), M()); a.wiege(K, tuple(p), 1.2, 2 + i % 3, (0, 0, 1), i * .19)
        for i in range(je(voll=7, pc=6, q=4)):   # Zauberblumen, leuchtende Setzlinge
            z = -2.45 + 4.1 * i / max(1, je(voll=7, pc=6, q=4) - 1); p = A3(1.38 + .10 * (-1) ** i, .50, z); c = [('#7a5cd0', '#cbb8ff'), ('#e05080', '#ffb0c8'), ('#3aa8d8', '#c8f4ff')][i % 3]; K = sum((blume_(p + [.13 * np.cos(q), 0, .13 * np.sin(q)], c, .42 + .12 * (j % 2), .075, 9220 + 7 * i + j, 6) for j, q in enumerate((0., 2.1, 4.2))), M()); a.wiege(K, tuple(p), 2, 2 + i % 3, (0, 0, 1), i * .17); o = p + [.02, .30, .22]; kn = kristall(.035, .13, 5, 'aqua' if i % 2 else 'gruen', '#8ff6ff' if i % 2 else '#c8ff9a'); a.teil(kn.t(*(o - [0, .26, 0])), tuple(o - [0, .26, 0]), pulst(.08, 3, ph=i * .2)); a.licht.append(tuple(o))
        KU = lambda r, c: dreh([(0, r * .10), (r * .3, 0), (r * .85, r * .18), (r, r * .62), (r * .78, r * 1.1), (r * .3, r * 1.22), (0, r * 1.12)], nq(je(voll=30, pc=18, q=9)), 'pilz', c, hart=170, mod=lambda t, P: 1 + .07 * np.cos(8 * t)) if False else kuerbis_(r, c)
        for x, z, r, c in ((-1.45, 1.95, .19, '#ff9030'), (-1.20, 1.60, .13, '#ffb040'), (-1.50, 1.45, .12, '#e87828')): a += kuerbis_(r, c).t(x, .50, z)
        # Topfbank hinten, Gießkanne, Hängekörbe
        a += quader(1.35, .05, .42, 'eiche', .010 if pc_() else 0, 0, HELL).t(0, .86, -L + .38) + sum((holz((x, .08, -L + z), (x, .84, -L + z), .06, .06, MITTEL) for x in (-.6, .6) for z in (.22, .54)), M()) + quader(1.3, .04, .38, 'eiche', 0, 0, MITTEL).t(0, .36, -L + .38)
        for i in range(je(voll=6, pc=5, q=4)): x = -.50 + 1.0 * i / max(1, je(voll=6, pc=5, q=4) - 1); a += topf(.085, .15, ['#e07848', '#f09060', '#c86840'][i % 3]).t(x, .885, -L + .38 + .05 * (-1) ** i) + blume_((x, 1.02, -L + .38 + .05 * (-1) ** i), [('#f0a020', '#ffe080'), ('#f0e8e0', '#ffffff'), ('#e05080', '#ffb0c8')][i % 3], .22, .05, 9240 + i)
        a += sum((topf(.10, .17, '#c86840').t(x, .38, -L + .38) for x in (-.4, -.15)), M()) + giesskanne().r(0, 40, 0).t(.42, .08, -1.7); a += sack_(.20, .40, '#c8b088', '#6a4630', 3).t(.35, .38, -L + .38)
        for i, z in enumerate((-1.6, 0, 1.6)): K = korb(.17, .15, henkel=False) + rohr([(-.16, .14, 0), (0, .62, 0), (.16, .14, 0)], .008, 4, 'seil', '#ffeab8'); k = je(voll=26, pc=16, q=8); w = np.arange(k) * GOLDW; o = np.stack([np.sin(w) * .12, 0 * w + .15, np.cos(w) * .12], 1); K = K + blaetter(o, np.stack([np.sin(w), .5 - 1.3 * g.uniform(0, 1, k), np.cos(w)], 1), np.tile([0, 1., 0], (k, 1)), g.uniform(.18, .34, k), .10, rampe(['#3c7a28', '#78b840', '#c0e060'], g.uniform(0, 1, k)), 'oval', je(voll=2, pc=1, pcm=0), 'blatt', 'gras', .5, g, haeng=.4) + sum((bluete((np.sin(q) * .17, .19, np.cos(q) * .17), (np.sin(q), .8, np.cos(q)), .05, 6, ('#e05080', '#ffb0c8') if i != 1 else ('#f0a020', '#ffe080'), auf=.4) for q in (0, 1.6, 3.1, 4.7)), M()); a.teil(K.t(0, H - .92, z) + rohr([(0, H - .32, z), (0, H - .04, z)], .008, 4, 'seil', '#ffeab8'), (0, H - .04, z), pendelt(4, 2 + i, (1, 0, .3), ph=i * .3))
        for i in range(je(voll=3, pc=3, q=2)): s_ = schmetterling([ROT, TUERKIS, GELB][i], CREME); a.teil(s_.t(.5, 1.6 + .2 * i, -1.2 + 1.2 * i), (0, 1.6 + .2 * i, -1.2 + 1.2 * i), dreht((-1) ** i, bob=.12, bob_c=3))
        tuffs(a, [(-W - .35, 0, 1.6), (W + .35, 0, 1.), (W + .35, 0, -1.7), (-W - .35, 0, -1.), (-1.3, 0, L + .4), (1.4, 0, L + .4)], .36, 12, 9250)


def _streif(P): P = (P - P.mean(0)) * [1, 1, .62] + P.mean(0); n = A3(0, 1, 0); m = M(P, np.tile(n, (4, 1)), uv('weiss', [0, 1, 1, 0], [0, 0, 1, 1], 0, .1), np.tile(lin('#c4ecfa'), (4, 1)), None, np.array([[0, 1, 2], [0, 2, 3]])); r = m.kopie(); r.F = r.F[:, ::-1]; return m + r


def misch_(c): return '#' + ''.join('%02x' % int(int(c[i:i + 2], 16) * .72) for i in (1, 3, 5))


def kuerbis_(r=.2, c='#ff9030'):
    n = je(voll=40, pc=24, q=14, pcf=8, qf=6); nv = je(voll=9, pc=6, q=4, pcf=3, qf=3); m = flaeche(lambda u, v: (lambda w, t: np.stack([np.sin(w) * r * np.sin(t) ** .8 * (1 - .10 * np.abs(np.cos(4 * w)) ** .6 * np.sin(t)), r * (.62 - .60 * np.cos(np.pi - t) * -1 * -1) - r * .14 * np.exp(-(t / .5) ** 2), np.cos(w) * r * np.sin(t) ** .8 * (1 - .10 * np.abs(np.cos(4 * w)) ** .6 * np.sin(t))], -1))(u * TAU, v * np.pi), nq(n), nq(nv), 'pilz', c, minu=n, minv=nv, beid=False); w = np.arctan2(m.P[:, 0], m.P[:, 2]); m.C = np.clip(lin(c) * (.78 + .30 * np.abs(np.sin(4 * w)))[:, None], 0, 1); mi = m.P - [0, r * .6, 0]; Q = m.P[m.F]; f = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); um = (f * (Q.mean(1) - [0, r * .6, 0])).sum(1) < 0; m.F[um] = m.F[um][:, ::-1]; k = (m.N * mi).sum(1) < 0; m.N[k] *= -1
    return m + rohr([(0, r * 1.02, 0), (r * .06, r * 1.25, .01), (r * .22, r * 1.42, .02)], lambda t: r * (.13 - .05 * t), 5, 'rinde', '#7a8a40')


def topf(r=.09, h=.16, c='#e07848'): return dreh([(0, 0), (r * .72, 0), (r * .94, h * .78), (r * 1.08, h * .80), (r * 1.08, h), (r * .92, h), (r * .90, h * .86), (0, h * .86)], nq(je(voll=20, pc=12, q=7, pcf=5, qf=4)), 'pilz', c, hart=40)


def giesskanne(c=TUERKIS): return dreh([(0, 0), (.13, 0), (.14, .02), (.12, .24), (.10, .25), (.10, .20)], nq(je(voll=22, pc=13, q=8)), 'metall', c, hart=50) + rohr([(.10, .06, 0), (.22, .14, 0), (.34, .30, 0)], .020, 6, 'metall', c) + dreh([(.02, 0), (.05, .05), (0, .06)], nq(10), 'metall', GOLD, .8).r(0, 0, -50).t(.33, .29, 0) + rohr([(-.12, .05, 0), (-.24, .14, 0), (-.16, .30, 0), (0, .32, 0), (.09, .24, 0)], .012, 5, 'metall', c)


# ================================================================ Marktstände
def markise(b, t, y0, y1, farben, n=10, zack=.20, seed=1):
    """Gestreifte Markise: hinten y1, vorn y0 (z = +t/2), leicht durchhängend, vorn und seitlich mit gerundeten Zacken."""
    n = je(voll=n, pc=n, q=n, pcf=5, qf=5); m = M(); w = b / n; nv = je(voll=9, pc=5, q=3, pcf=1, qf=1); g = rng(seed)
    for i in range(n):
        x0 = -b / 2 + w * i; c = farben[i % len(farben)]; f = lambda u, v: np.stack([x0 + w * u, y1 + (y0 - y1) * v - .07 * np.sin(np.pi * v) + .012 * np.sin(np.pi * u), -t / 2 + t * v], -1)
        q = flaeche(f, nq(2), nq(nv), 'samt', c, minu=1 if not pc_() else 2, minv=nv, beid=True, skal=.4); m = m + q
        k = je(voll=7, pc=5, q=5, pcf=2, qf=2); T = np.linspace(0, np.pi, k); P = [(x0, y0, t / 2), (x0 + w, y0, t / 2)] + [(x0 + w / 2 + np.cos(a) * w / 2, y0 - zack * .45 - np.sin(a) * zack * .55, t / 2 + .015) for a in T]; P = np.array(P); F = np.array([[0, 1 if False else j + 1, j + 2] for j in range(1, len(P) - 2)] + [[0, 1, 2]] if False else [[0, j + 1, j] for j in range(1, len(P) - 1)]); m = m + beide(M(P, np.tile([0, 0.3, 1.], (len(P), 1)), uv('samt', P[:, 0], P[:, 1], 0, .4), np.tile(lin(c) * .92, (len(P), 1)), None, F[:, ::-1]), .85)
    return m + rohr([(-b / 2 - .04, y0 - .01, t / 2 - .01), (b / 2 + .04, y0 - .01, t / 2 - .01)], .028, 6, 'eiche', MITTEL)


def stand_(a, B, T, farben, seed, th=.86, tafel=True, theke='#ffffff'):
    """Grundgerüst eines Marktstands: vier Pfosten, Markise, Theke mit Brettfront, Schild."""
    for x in (-B / 2, B / 2):
        a += holz((x, 0, T / 2 - .15), (x, 2.28, T / 2 - .15), .10, .10, MITTEL) + holz((x, 0, -T / 2 + .1), (x, 2.78, -T / 2 + .1), .10, .10, MITTEL) + holz((x, 2.70, -T / 2 + .05), (x, 2.22, T / 2 - .05), .08, .08, DUNKEL, n=(1, 0, 0))
        if nah(): a += holz((x, 1.05, -T / 2 + .1), (x, .25, T / 2 - .15), .07, .05, MITTEL, n=(1, 0, 0)) + holz((x, 1.95, T / 2 - .15), (x - np.sign(x) * .38, 2.30, T / 2 - .15), .07, .06, MITTEL)
    a += holz((-B / 2 - .1, 2.72, -T / 2 + .1), (B / 2 + .1, 2.72, -T / 2 + .1), .09, .09, DUNKEL) + holz((-B / 2 - .1, 2.26, T / 2 - .15), (B / 2 + .1, 2.26, T / 2 - .15), .08, .08, DUNKEL)
    mk = markise(B + .55, T + .75, 2.18, 2.86, farben, 11, .22, seed).t(0, 0, .12); a += mk
    a += quader(B + .16, .055, .78, 'eiche', .012 if pc_() else 0, 0, HELL, bs=1).t(0, th, T / 2 - .42); n = je(voll=12, pc=11, q=6, pcf=2, qf=2); w = (B - .10) / n
    for i in range(n): a += quader(w - .012, th - .12, .035, 'eiche', .006 if S.art == 'voll' else 0, 1, DIELE[(i * 3 + seed) % 4], bs=1).t(-B / 2 + .05 + w * (i + .5), th / 2, T / 2 - .10)
    if nah(): a += quader(B, .09, .05, 'eiche', 0, 0, DUNKEL).t(0, th - .10, T / 2 - .07) + quader(B, .09, .05, 'eiche', 0, 0, DUNKEL).t(0, .16, T / 2 - .07) + quader(B - .1, .04, .55, 'eiche', 0, 0, MITTEL).t(0, .36, T / 2 - .42)


def schildchen(a, txt, x, y, z, b=1.0, c=HELL, zeichen=None):
    K = _brett(sg.box(-b / 2, -.20, b / 2, .20).buffer(.05, 2), .045, c); K = K + zeichen.t(0, 0, .03) if zeichen is not None else K
    z += .18; K = K + sum((holz((q * b * .36, -.40, -.05), (q * b * .36, .34, -.05), .06, .05, MITTEL) for q in (-1, 1)), M()); a += K.t(x, y + .04, z)


@modell('Marktstand_Obst', 'Marktstand Obst und Gemüse', G, stufen=2, ao=.6, note='Gestreifte Markise, schräge Lattenkisten voller Äpfel, Birnen, Orangen, Trauben, Kürbisse, Kohl und Karotten, Waage, Schild mit Apfel')
def stand_obst(a):
    B, T = 2.7, 1.5; stand_(a, B, T, [ROT, CREME], 9301); g = rng(9302); zt = T / 2 - .42
    AR = [[('#e83c28', '#ff6a40'), 'a'], [('#f8a020', '#ffc040'), 'o'], [('#a8c838', '#d0e050'), 'b'], [('#8c5cc0', '#6a3c9c'), 't'], [('#f05a38', '#f8c050'), 'a']]
    for i, (fa, art) in enumerate(AR if nah() else AR[::2]):
        n = len(AR) if nah() else 3; x = -B / 2 + .30 + (B - .60) * i / (n - 1); K = kiste_(.50, .17, .62, HELL, 9310 + i, 2); r = {'a': .058, 'o': .062, 'b': .056, 't': .030}[art]
        K = K + (haufen(je(voll=34, pc=26, q=11) if art != 't' else je(voll=80, pc=50, q=16), .2, .11, r, fa, 9320 + i, (.20, .26)).t(0, .10, 0) + (quader(.45, .10, .57, 'pilz', 0, 0, misch_(fa[0])).t(0, .10, 0) if S.art == 'q' else M()) if nah() else quader(.44, .12, .56, 'pilz', 0, 0, fa[0]).t(0, .15, 0)); a += K.r(13, 0, 0).t(x, .94, zt + .02)
    if nah():
        for x, z, r, c in ((-1.0, .95, .20, '#ff9030'), (-.62, 1.02, .15, '#ffb040'), (-1.28, 1.12, .13, '#e87828')): a += kuerbis_(r, c).t(x, 0, z)
        for i, x in enumerate((.35, .75)): a += korb(.22, .22, seed=i) + M() if False else korb(.22, .22, seed=i).t(x, 0, .98) + (haufen(9, .16, .12, .06, ['#7cb848', '#a8d868'], 9330).t(x, .14, .98) if i else sum((rohr([(0, 0, 0), (.02, .16, 0)], lambda t: .010 + .022 * t, 6, 'pilz', '#ff8a30').r(g.uniform(-14, 14), 0, g.uniform(-14, 14)).t(x + g.uniform(-.11, .11), .16, .98 + g.uniform(-.11, .11)) + stiel([(x, .30, .98), (x + g.uniform(-.1, .1), .46, .98 + g.uniform(-.1, .1))], .010, .004) for _ in range(je(voll=9, pc=8, q=4))), M()))
        # Waage auf der Theke, Hängebüschel
        wx = 1.06; a += dreh([(0, .03), (.10, .02), (.11, 0)], nq(14), 'metall', GOLD2, 1.).t(wx, .89, zt - .24) + rohr([(wx, .90, zt - .24), (wx, 1.34, zt - .24)], .012, 6, 'metall', GOLD2, 1.); W = rohr([(-.22, 0, 0), (.22, 0, 0)], .010, 5, 'metall', GOLD2, 1.) + sum((dreh([(.02, -.26), (.09, -.24), (.10, -.22), (.02, -.24)], nq(12), 'metall', GOLD, 1.).t(s * .21, 0, 0) + sum((rohr([(s * .21, 0, 0), (s * .21 + np.cos(q) * .09, -.23, np.sin(q) * .09)], .003, 3, 'metall', GOLD2) for q in (0, 2.1, 4.2)), M()) for s in (-1, 1)), M()); a.teil(W.t(wx, 1.33, zt - .24), (wx, 1.33, zt - .24), pendelt(6, 3, (0, 0, 1)))
        for i, x in enumerate((-1.0, -.35, .35, 1.0)): K = sum((frucht(.035, ['#e83c28', '#f8c050', '#c8a0e0', '#f0e0c0'][i], False).t(np.sin(q * 2.4) * .045, -.10 - .045 * q, np.cos(q * 2.4) * .045) for q in range(je(voll=9, pc=7, q=4))), M()) + rohr([(0, 0, 0), (0, -.45, 0)], .008, 4, 'seil', '#e8cc90'); a.teil(K.t(x, 2.24, T / 2 - .13), (x, 2.24, T / 2 - .13), pendelt(5, 3, (0, 0, 1), ph=i * .22))
        a += sack_(.22, .44, '#f0dcb0', '#f8d070', 9340).t(-1.0, 0, -.35) + kiste_(.55, .30, .42, HELL, 9341).t(.8, 0, -.30)
    schildchen(a, '', 0, 2.55, T / 2 + .32, .9, HELL, frucht(.12, '#f04028').s_(1, 1, .35) if nah() else None)


@modell('Marktstand_Brot', 'Marktstand Bäckerei', G, stufen=2, ao=.6, note='Honiggelbe Markise, Etagenregal mit Broten, Brezeln, Zöpfen und Kuchen unter der Glasglocke, Mehlsäcke, dampfende Pasteten, Brezel-Schild')
def stand_brot(a):
    B, T = 2.7, 1.5; stand_(a, B, T, [GELB, CREME], 9351); g = rng(9352); zt = T / 2 - .42
    if fern(): a += quader(2.3, .16, .5, 'pilz', 0, 0, '#d08c44').t(0, .97, zt); schildchen(a, '', 0, 2.55, T / 2 + .32, .9); return
    a += tuch(B - .14, .86, .16, CREME, GELB, 13).t(0, .895, zt)
    for j, (y, z) in enumerate(((1.10, zt - .12), (1.32, zt - .26))): a += quader(1.45, .035, .24, 'eiche', .008 if pc_() else 0, 0, HELL).t(-.45, y, z) + sum((quader(.035, y - .89, .22, 'eiche', 0, 1, MITTEL).t(-.45 + s * .68, (y + .89) / 2, z) for s in (-1, 1)), M())
    for i in range(je(voll=5, pc=5, q=4)): a += brot(.30, .070, 9360 + i).r(0, 70 + 10 * (i % 3), 0).t(-1.05 + .30 * i, .955, zt + .16)
    for i in range(je(voll=6, pc=6, q=4)): a += laib(.095, 9370 + i).t(-1.02 + 1.14 * i / max(1, je(voll=6, pc=6, q=4) - 1), 1.165, zt - .12)
    for i in range(je(voll=7, pc=7, q=4)): a += brezel(.10).r(-62, 0, 0).t(-1.03 + 1.16 * i / max(1, je(voll=7, pc=7, q=4) - 1), 1.41, zt - .28)
    for i, x in enumerate((.52, .85)): a += dreh([(0, .0), (.13, .0), (.155, .05), (.16, .06), (.13, .085), (0, .105)], nq(je(voll=26, pc=16, q=9)), 'pilz', ['#e8a854', '#d08c44'][i], hart=60).t(x, .90, zt + .14) + teller(.18, CREME, ROT).t(x, .895, zt + .14)
    x = 1.10; a += dreh([(0, .02), (.05, .015), (.03, .0), (.03, -.10), (.09, -.12)][::-1], nq(12), 'metall', GOLD2, 1.).t(x, 1.02, zt - .1) + dreh([(0, .13), (.14, .13), (.15, .10), (.15, 0), (0, 0)][::-1], nq(je(voll=26, pc=16, q=9)), 'pilz', '#fff0e0', hart=50).t(x, 1.04, zt - .1) + sum((frucht(.024, '#e83c28', False).t(x + np.cos(q) * .10, 1.185, zt - .1 + np.sin(q) * .10) for q in np.linspace(0, TAU, je(voll=9, pc=7, q=5))[:-1]), M())
    for i, (x, z) in enumerate(((-1.05, -.35), (-.55, -.42), (1.0, -.38))): a += sack_(.24, .52, ['#f0dcb0', '#fbeccb', '#e4cc9c'][i], '#fff8ea' if i == 1 else None, 9380 + i).r(0, 50 * i, 0).t(x, 0, z)
    a += korb(.24, .26).t(-1.0, 0, 1.0) + sum((brot(.42, .045, 9385 + i, ('#b87434', '#e8b060', '#ffe0a0')).r(0, 0, 74 + 5 * i).t(-1.05 + .05 * i, .36, 1.0 - .05 * (i % 2)) for i in range(4)), M())
    schildchen(a, '', 0, 2.55, T / 2 + .32, .9, HELL, brezel(.15).t(0, 0, .02))


def brezel(r=.10, c='#c07838'):
    t = np.linspace(-.5, .5, je(voll=27, pc=17, q=11)); w = t * TAU * .80; P = np.stack([np.sin(w) * r * 1.05, -np.cos(w) * r * .85 + r * .1, 0 * t], 1); P = [(-r * .35, -r * .72, .10 * r * 2), (.05 * r, -r * .25, .14 * r * 2), (r * .35, r * .05, .05 * r)] + [(np.sin(a) * r * 1.05, np.cos(a) * r * .72 + .12 * r, 0) for a in np.linspace(.75, TAU - .75, je(voll=17, pc=11, q=7))] + [(-r * .35, r * .05, .05 * r), (-.05 * r, -r * .25, .20 * r * 2 * .4), (r * .35, -r * .72, .10 * r * 2)]
    P = [(x, -y if False else y, z) for x, y, z in P]; m = rohr(spline(P, je(voll=3, pc=2, q=1)), lambda t: r * (.13 + .10 * np.sin(np.pi * t)), nq(je(voll=9, pc=6, q=4)), 'pilz', c); m.C = np.clip(m.C * (1 + .25 * m.N[:, 2:3]), 0, 1); return m.r(0, 0, 180)


@modell('Marktstand_Stoffe', 'Marktstand Tuchhändler', G, stufen=2, ao=.6, note='Violette Markise, wehende Stoffbahnen an der Stange, Ballen in allen Farben, gefaltete Decken, Garnrollen, Teppichrollen, Spiegel')
def stand_stoffe(a):
    B, T = 2.7, 1.5; stand_(a, B, T, ['#a878d8', CREME], 9401); zt = T / 2 - .42; FA = [ROT, TUERKIS, GELB, WEIN_, GRUEN, '#a878d8', BLAU_]
    if fern(): a += sum((quader(.34, .16, .5, 'samt', 0, 0, FA[i]).t(-1 + .5 * i, .97, zt) for i in range(5)), M()); schildchen(a, '', 0, 2.55, T / 2 + .32, .9); return
    nb = je(voll=7, pc=7, q=5)
    for i in range(nb):   # Ballen mit herabhängendem Ende
        x = -B / 2 + .28 + (B - .56) * i / (nb - 1); c = FA[i]; a += rohr([(x, .965, zt - .28), (x, .965, zt + .22)], .078, nq(je(voll=20, pc=12, q=7)), 'samt', c, skal=.5) + rohr([(x, .965, zt - .31), (x, .965, zt + .25)], .022, 6, 'eiche', HELL); f = lambda u, v, x=x: np.stack([x + .078 + .012 * np.sin(v * 7 + u * 5), .965 - .02 - .60 * v, zt - .24 + .42 * u], -1)
        m = flaeche(lambda u, v, x=x: np.stack([x - .15 + .30 * u, .955 - .42 * v ** 1.2 + .0 * u, zt + .24 + .20 * np.minimum(1, v * 2.2) + .016 * np.sin(u * 14 + i) * v], -1), nq(je(voll=14, pc=9, q=5)), nq(je(voll=9, pc=5, q=3)), 'samt', c, minu=4, minv=3, beid=True, skal=.5); st = np.floor((m.P[:, 1] - .5) / .035) % 6 == 0; m.C = np.where((st & (m.P[:, 1] < .72))[:, None], lin(CREME), m.C); a += m
        if nah() and i < nb - 1 and pc_(): a += rohr([(x + .19, .92, zt - .25), (x + .19, .92, zt + .18)], .045, nq(9), 'samt', FA[(i + 3) % 7], skal=.5)
    ya = 2.16   # Stange mit wehenden Bahnen hinten
    a += rohr([(-B / 2, ya, -T / 2 + .22), (B / 2, ya, -T / 2 + .22)], .022, 6, 'eiche', DUNKEL); nh = je(voll=6, pc=5, q=4)
    for i in range(nh):
        x = -B / 2 + .30 + (B - .6) * i / (nh - 1); w = .44; c, c2 = FA[(i * 2 + 1) % 7], [GELB, CREME, GOLD, CREME, ROT, CREME][i % 6]; ph = i * 1.3; h = 1.15 + .15 * (i % 2); m = flaeche(lambda u, v, x=x, ph=ph, h=h: np.stack([x - w / 2 + w * u, ya - h * v, -T / 2 + .24 + .045 * np.sin(u * 9 + ph) * (.4 + v)], -1), nq(je(voll=20, pc=13, q=6)), nq(je(voll=14, pc=8, q=4)), 'samt', c, minu=6, minv=4, beid=True, skal=.5); v_ = (ya - m.P[:, 1]) / h; st = ((v_ > .74) & (v_ < .80)) | (v_ > .93); m.C = np.where(st[:, None], lin(c2), m.C); a.teil(m, (x, ya, -T / 2 + .22), pendelt(4.5, 2 + i % 2, (1, 0, 0), ph=i * .19))
    for i in range(je(voll=4, pc=4, q=3)): a += rohr([(-1.15 + .17 * i, 0, 1.0 + .03 * (i % 2)), (-1.12 + .17 * i, 1.0 + .12 * (i % 3), .86)], .075, nq(je(voll=18, pc=11, q=6)), 'samt', FA[(i + 2) % 7], skal=.5)
    for i in range(je(voll=5, pc=4, q=3)): a += kissen(.52, .40, .075, 'samt', FA[(i * 3 + 1) % 7], je(voll=20, pc=10, q=5)).r(-90, 0, 0).t(.75, .42 + .072 * i, zt - .02) if False else quader(.56, .085, .42, 'samt', .032, 0, FA[(i * 3 + 1) % 7], bs=2, lf=True).r(0, 6 * (-1) ** i, 0).t(.98, .045 + .087 * i, 1.0)
    for i in range(je(voll=6, pc=5, q=3)): x = -1.0 + .22 * i; a += dreh([(.055, 0), (.055, .015), (.018, .02), (.018, .11), (.055, .115), (.055, .13), (0, .13)], nq(10), 'eiche', HELL, hart=40).t(x, .38, zt - .05) + dreh([(.018, .02), (.048, .03), (.048, .10), (.018, .11)], nq(10), 'seil', FA[(i + 1) % 7], skal=.4).t(x, .38, zt - .05)
    schildchen(a, '', 0, 2.55, T / 2 + .32, .9, HELL, (dreh([(.13, -.10), (.13, -.075), (.05, -.06), (.05, .06), (.13, .075), (.13, .10), (0, .10)], nq(14), 'eiche', DUNKEL, hart=40) + dreh([(.05, -.06), (.10, -.045), (.10, .045), (.05, .06)], nq(14), 'seil', ROT)).s_(1, 1, .5).t(0, 0, .05))


@modell('Marktstand_Traenke', 'Marktstand Trankbrauer', G, stufen=2, ao=.6, note='Nachtblaue Markise mit Sternen, leuchtende Tränke in Etagen, brodelnder Kessel, Kristallkugel, Kräuterbüschel, Zauberbücher, schwebende Kerzen')
def stand_traenke(a):
    B, T = 2.7, 1.5; stand_(a, B, T, ['#5c6cc8', '#7c8ce0'], 9451); g = rng(9452); zt = T / 2 - .42; FA = ['aqua', 'lila', 'gruen', 'flamme']; HF = dict(aqua='#8ff6ff', lila='#d8a8ff', gruen='#c0ff90', flamme='#ffc060')
    if fern(): a += sum((quader(.12, .24, .12, 'weiss', 0, 0, HF[FA[i % 4]]).stoff(FA[i % 4]).t(-1 + .4 * i, 1.02, zt) for i in range(6)), M()); schildchen(a, '', 0, 2.55, T / 2 + .32, .9); return
    a += tuch(B - .14, .86, .20, '#6a5cb8', GELB, 11).t(0, .895, zt)
    a += quader(1.7, .035, .22, 'eiche', .008 if pc_() else 0, 0, HELL).t(-.35, 1.12, zt - .20) + sum((quader(.035, .22, .20, 'eiche', 0, 1, MITTEL).t(-.35 + s * .80, 1.0, zt - .20) for s in (-1, 1)), M())
    def fl(art, r, h, seed):
        P = {0: [(0, 0), (r * .9, 0), (r, h * .10), (r, h * .42), (r * .35, h * .60), (r * .30, h * .82), (r * .42, h * .85), (r * .42, h * .90)], 1: [(0, 0), (r * .5, .0), (r, h * .22), (r * .92, h * .42), (r * .28, h * .62), (r * .28, h * .86), (r * .42, h * .90)], 2: [(0, 0), (r * .85, 0), (r * .25, h * .62), (r * .25, h * .85), (r * .36, h * .90)]}[seed % 3]
        return dreh(spline(P, je(voll=3, pc=1, q=1)), nq(je(voll=18, pc=10, q=6)), 'weiss', HF[art], hart=170).stoff(art) + dreh([(r * .30, h * .86), (r * .26, h), (0, h)], nq(8), 'rinde', '#c89060') + (ringband(r * .33, h * .70, .018, .006, GOLD, nq(8)) if pc_() else M())
    for j, (y, z, n, x0, x1) in enumerate(((.905, zt + .18, je(voll=9, pc=8, q=5), -1.15, .45), (1.14, zt - .20, je(voll=8, pc=7, q=5), -1.10, .40))):
        for i in range(n): x = x0 + (x1 - x0) * i / (n - 1); a += fl(FA[(i * 3 + j) % 4], .055 + .012 * (i % 3), .20 + .04 * ((i + j) % 3), i + j).t(x, y, z + .02 * (-1) ** i)
        a.licht += [(x0 + .3, y + .15, z), (x1 - .2, y + .15, z)]
    # Kessel
    kx, kz = .92, 1.02; a += dreh(spline([(0, .10), (.20, .12), (.31, .30), (.27, .50), (.24, .53), (.30, .57), (.26, .57), (.23, .50)], 3), nq(je(voll=30, pc=18, q=10)), 'metall', '#5a5c70', .5, hart=60).t(kx, .06, kz) + sum((rohr([(kx + np.cos(q) * .20, .20, kz + np.sin(q) * .20), (kx + np.cos(q) * .27, 0, kz + np.sin(q) * .27)], .022, 5, 'metall', '#5a5c70', .5) for q in (0, 2.1, 4.2)), M()) + dreh([(.25, 0), (0, .01)], nq(je(voll=26, pc=16, q=9)), 'weiss', '#a8ff80', laengs=False).stoff('gruen').t(kx, .55, kz); a.licht.append((kx, .8, kz))
    for i in range(je(voll=7, pc=6, q=3)): w = i * 2.4; p = (kx + np.cos(w) * .13, .57, kz + np.sin(w) * .13); a.teil(kugel(.026 + .008 * (i % 3), nq(8), 'weiss', '#c0ff90').stoff('gruen').t(*p), p, Motion('blase', bob=.18, bob_c=3 + i, smin=.4, ph=i * .17 % 1) if i % 2 == 0 else funkelt(.6, 3 + i, ph=i * .21 % 1))
    # Kristallkugel, Bücher, Kräuter, schwebende Kerzen
    a += dreh([(.10, 0), (.10, .02), (.05, .04), (.07, .09)], nq(16), 'metall', GOLD, 1.).t(1.05, .90, zt + .02); a.teil(kugel(.13, nq(je(voll=26, pc=16, q=10)), 'weiss', '#c8b0ff').stoff('lila').t(1.05, 1.10, zt + .02), (1.05, 1.10, zt + .02), pulst(.03, 2)); a.licht.append((1.05, 1.15, zt + .02)); a += stern(.05, .008).t(1.05, 1.02, zt + .15) if pc_() else M()
    for i, c in enumerate((WEIN_, TUERKIS, GELB)): a += quader(.24, .055, .18, 'leder', .008 if S.art == 'voll' else 0, 0, c).r(0, 14 * i - 10, 0).t(.70, .925 + .057 * i, zt - .20)
    for i, x in enumerate((-1.05, -.55, -.05, .45, .95)): k = je(voll=18, pc=11, q=5); w = np.arange(k) * GOLDW; K = blaetter(np.stack([np.sin(w) * .02, -.10 - .012 * np.arange(k) * 11 / k, np.cos(w) * .02], 1), np.stack([np.sin(w) * .45, 0 * w - 1, np.cos(w) * .45], 1), np.stack([np.sin(w), 0 * w + .2, np.cos(w)], 1), .22, .07, rampe([['#3c7a28', '#8cc850'], ['#7a5cd0', '#cbb8ff'], ['#5a8a50', '#c0d8a0']][i % 3], g.uniform(0, 1, k)), 'oval', 1 if pc_() else 1, 'blatt', 'gras', .5, g) + rohr([(0, 0, 0), (0, -.14, 0)], .010, 4, 'seil', '#e8cc90'); a.teil(K.t(x, 2.24, T / 2 - .13), (x, 2.24, T / 2 - .13), pendelt(5, 2 + i % 3, (0, 0, 1), ph=i * .2))
    for i, (x, z) in enumerate(((-1.0, -.1), (0, -.25), (1.0, -.05))): K = Samm(); kerze(K, 0, 0, 0, .15, .030, '#fffaf0', .10, i) if False else None; p = (x, 1.72 + .1 * (i % 2), z); m = dreh([(0, 0), (.030, 0), (.032, .15), (.02, .155), (0, .15)], nq(9), 'weiss', '#fff4dc', hart=50) + flamme(.09, .018).t(0, .155, 0); a.teil(m.t(*p), p, schwebt(.06, 2 + i, ph=i * .3)); a.licht.append((x, p[1] + .22, z))
    a += kiste_(.6, .34, .45, HELL, 9470).t(-1.0, 0, 1.0) + sum((fl(FA[i % 4], .055, .22, i).r(0, 0, 8 * (-1) ** i).t(-1.2 + .13 * i, .05, .95 + .1 * (i % 2)) for i in range(4)), M())
    schildchen(a, '', 0, 2.55, T / 2 + .32, .9, HELL, fl('lila', .11, .30, 1).s_(1, 1, .5).t(0, -.14, .04))


# ================================================================ Heuwagen und Bienenhaus
def rad_gross(R=.55, b=.09, n=10):
    k = je(voll=40, pc=24, q=14, pcf=9, qf=7); m = dreh([(R * .84, -b / 2), (R, -b / 2), (R, b / 2), (R * .84, b / 2), (R * .84, -b / 2)], nq(k), 'eiche', MITTEL, hart=30, laengs=False).r(0, 0, 90) + dreh([(R, -b / 2 - .004), (R + .014, -b / 2 - .004), (R + .014, b / 2 + .004), (R, b / 2 + .004)], nq(k), 'metall', EI2, .7, hart=30, laengs=False).r(0, 0, 90) + dreh([(0, -b * 1.4), (.05, -b * 1.4), (.085, -b * .6), (.085, b * .6), (.05, b * 1.4), (0, b * 1.4)], nq(je(voll=18, pc=12, q=8, pcf=6, qf=5)), 'eiche', DUNKEL, hart=40).r(0, 0, 90)
    for i in range(je(voll=n, pc=n, q=8, pcf=5, qf=4)): w = TAU * i / je(voll=n, pc=n, q=8, pcf=5, qf=4); d = A3(0, np.cos(w), np.sin(w)); m = m + holz(d * .07, d * R * .87, .055, .045, HELL, n=(1, 0, 0))
    return m


@modell('Heuwagen', 'Heuwagen', G, stufen=2, ao=.6, note='Leiterwagen mit vier Speichenrädern, hoch beladen mit lockerem Heu, Heugabel, Kürbis und schlafende Katze obendrauf (atmet, Schwanz wedelt), Deichsel mit Laterne')
def heuwagen(a):
    g = rng(9500); W, L = .72, 1.55; y0 = .86
    for z, R in ((-L + .35, .62), (L - .35, .50)):
        for s in (-1, 1): a += rad_gross(R).r(g.uniform(0, 60), 0, 0).t(s * (W + .24), R, z)
        a += rohr([(-W - .30, R, z), (W + .30, R, z)], .045, nq(je(voll=10, pc=8, q=6, pcf=4, qf=4)), 'eiche', DUNKEL) + quader(.9, .20 if R > .55 else .30, .14, 'eiche', 0, 0, MITTEL).t(0, (y0 + R) / 2, z)
    a += dielen(2 * W, 2 * L, 6, y0, seed=9501) + sum((holz((s * W * .7, y0 - .10, -L - .1), (s * W * .7, y0 - .10, L + .1), .12, .10, DUNKEL, n=(1, 0, 0)) for s in (-1, 1)), M())
    for s in (-1, 1):   # Leitern
        for y, x in ((y0 + .10, W + .04), (y0 + .82, W + .34)): a += holz((s * x, y, -L - .12), (s * x, y, L + .12), .08, .07, HELL, n=(1, 0, 0))
        n = je(voll=11, pc=10, q=6, pcf=3, qf=3); a += sum((holz((s * (W + .02), y0 - .05, z), (s * (W + .38), y0 + .92, z), .045, .045, MITTEL, n=(0, 0, 1)) for z in np.linspace(-L, L, n)), M())
    for z in (-L - .02, L + .02): a += holz((-W, y0 + .30, z), (W, y0 + .30, z), .10, .05, HELL) + holz((-W, y0 + .60, z), (W, y0 + .60, z), .10, .05, HELL) + sum((holz((x, y0 - .05, z), (x, y0 + .74, z), .07, .06, MITTEL) for x in (-W + .06, W - .06)), M())
    # Heu: Kern und abstehende Halme
    nu, nv = je(voll=40, pc=24, q=13, pcf=7, qf=6), je(voll=18, pc=11, q=6, pcf=3, qf=3); f = lambda u, v: np.stack([np.sin(u * TAU) * (W + .26) * np.sin(v * np.pi / 2) ** .5 * (1 + .05 * np.sin(u * 31 + v * 9)), y0 + .10 + 1.18 * np.cos(v * np.pi / 2) ** .8 + .05 * np.sin(u * 25) * v, np.cos(u * TAU) * (L + .06) * np.sin(v * np.pi / 2) ** .5 * (1 + .04 * np.sin(u * 23 + v * 7))], -1); m = flaeche(f, nq(nu), nq(nv), 'stroh', None, minu=nu, minv=nv, beid=False, skal=.55); mi = A3(0, y0 + .3, 0); Q = m.P[m.F]; n_ = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); um = (n_ * (Q.mean(1) - mi)).sum(1) < 0; m.F[um] = m.F[um][:, ::-1]; k = (m.N * (m.P - mi)).sum(1) < 0; m.N[k] *= -1; m.C = rampe(STROH, np.clip(.30 + .55 * (m.P[:, 1] - y0) / 1.2 + .3 * rauschen(m.P, 3, 9502, 3), 0, 1)); a += m
    k = je(voll=700, pc=420, q=110, pcf=0, qf=0)
    if k: u, v = g.uniform(0, 1, k), np.sqrt(g.uniform(.02, 1, k)); P = f(u, v); d = norm(P - mi + g.normal(0, .35, (k, 3)) + [0, -.15, 0]); a += blaetter(P - d * .06, d, norm(P - mi), g.uniform(.20, .42, k), je(voll=.028, pc=.040, q=.07), rampe(STROH, g.uniform(.15, .95, k)), 'lanze', 1, 'stroh', 'atlas', .5, g, falz=.1, haeng=.3)
    # Deichsel
    a += rohr([(0, .56, L), (0, .50, L + .9), (0, .62, L + 1.75)], .040, nq(je(voll=10, pc=7, q=5, pcf=4, qf=3)), 'eiche', HELL) + holz((-.45, .62, L + 1.70), (.45, .62, L + 1.70), .06, .06, MITTEL)
    if nah():
        a += rohr([(.55, y0 + .55, -.5), (.18, y0 + 1.95, -.75)], .018, 6, 'eiche', HELL) + sum((rohr([(.18, y0 + 1.95, -.75), (.18 + s * .09 - .05, y0 + 2.02, -.76), (.18 + s * .09 - .13, y0 + 2.34, -.80)], .009, 4, 'metall', EI, .7) for s in (-1, 0, 1)), M()); a += kuerbis_(.17, '#ff9030').t(.35, y0 + 1.02, .75) + kuerbis_(.12, '#ffb040').t(.12, y0 + 1.10, 1.0)
        # Katze, eingerollt
        o = A3(-.18, y0 + 1.27, .05); K = kugel(.21, nq(je(voll=26, pc=16, q=9)), 'pilz', '#f8a850', sy=.55).s_(1.25, 1, 1).t(0, .06, 0); st = (np.sin(K.P[:, 0] * 46) > .45) & (K.P[:, 1] > .06); K.C = np.where(st[:, None], lin('#d87828'), K.C); ko = kugel(.095, nq(je(voll=20, pc=13, q=8)), 'pilz', '#f8a850', sy=.85).t(.20, .09, .10) + kugel(.042, nq(9), 'pilz', '#fff0dc', sy=.7).t(.265, .070, .145) + kugel(.012, nq(6), 'pilz', '#e87878').t(.297, .083, .165) + sum((dreh([(.034, 0), (0, .075)], nq(7), 'pilz', '#f8a850').r(-14 * s, 0, -12).t(.185 + .02 * s, .155, .10 - .055 * s) for s in (-1, 1)), M()) + sum((rohr([(.262, .108, .118 + s * .036 + .02), (.274, .101, .125 + s * .036 + .02), (.264, .099, .137 + s * .036 + .02)], .005, 4, 'pilz', '#4a3428') for s in (-1, 1)), M()); a.teil((K + ko).t(*o), tuple(o), pulst(.025, 2, 1.8)); sw = rohr(spline([(-.20, .05, .06), (-.24, .04, .20), (-.10, .04, .29), (.06, .05, .27)], 4), lambda t: .034 * (1 - .35 * t), nq(7), 'pilz', '#f0983c'); a.teil(sw.t(*o), tuple(o + [-.20, .05, .06]), pendelt(9, 3, (0, 1, 0)))
        la = laterne_klein(ROT); a.teil(la.t(-.40, .44, L + 1.70), (-.40, .60, L + 1.70), pendelt(6, 3, (1, 0, 0))); a.licht.append((-.40, .3, L + 1.70)); grasring(a, 6, 1.0, 1.8, 9510, .3, 10)
        k = je(voll=40, pc=26, q=9); w = g.uniform(0, TAU, k); r = g.uniform(.7, 1.6, k); P = np.stack([np.sin(w) * r, 0 * w + .015, np.cos(w) * r * 1.4], 1); d = np.stack([np.cos(w * 3), 0 * w + .06, np.sin(w * 3)], 1); a += blaetter(P, d, np.tile([0, 1., 0], (k, 1)), .26, .03, rampe(STROH, g.uniform(.3, 1, k)), 'lanze', 1, 'stroh', 'atlas', .5, g)


@modell('Bienenhaus', 'Bienenhaus', G, stufen=2, ao=.6, note='Bunter Bienenstand mit zwei Etagen bemalter Beuten unter Strohdach, Bienen schwirren ein und aus, Honiggläser leuchten, Honig tropft in den Topf, Blumen davor')
def bienenhaus(a):
    g = rng(9600); W, T = 1.75, .62; Y = (.52, 1.22); FA = [TUERKIS, GELB, ROT, GRUEN, CREME, '#c8a0e8']
    for x in (-W, W):
        for z in (-T + .06, T - .06): a += holz((x, 0, z), (x, 2.05, z), .11, .11, MITTEL)
    for y in Y: a += quader(2 * W + .2, .055, 2 * T, 'eiche', .010 if pc_() else 0, 0, HELL).t(0, y, 0)
    n = 4
    for j, y in enumerate(Y):
        for i in range(n):
            x = -W + .42 + (2 * W - .84) * i / (n - 1); c = FA[(i + 3 * j) % 6]; b, h, t = .64, .46, .80; a += quader(b, h, t, 'eiche', .016 if pc_() else 0, 1, c).t(x, y + .03 + h / 2, -.02); a += quader(b + .07, .045, t + .08, 'eiche', .010 if pc_() else 0, 0, MITTEL).t(x, y + .05 + h, -.02)
            if nah():
                a += quader(.30, .035, .06, 'eiche', 0, 0, '#3c2820').t(x, y + .085, t / 2 - .03) + quader(.42, .022, .14, 'eiche', 0, 0, HELL).t(x, y + .055, t / 2 + .04); q = [bluete((x, y + .32, t / 2 - .015), (0, 0, 1), .075, 6, ('#ffffff', '#fff0c0'), auf=.05), stern(.075, .008, 6).t(x, y + .32, t / 2 - .012), _brett(sg.Point(0, 0).buffer(.07, 2), .012, GELB).t(x, y + .32, t / 2 - .014)][(i + j) % 3]; a += q
    da, gf = strohdach(W + .02, T + .05, 2.95, 2.02, 9601, .32, .34, .22) if False else strohdach(T + .05, W + .05, 2.72, 2.02, 9601, .38, .30, .22, lagen=3); a += da.r(0, 90, 0); a += dachhimmel(T + .05, W + .05, 2.72, 2.02, .38, .30, sparren=4).r(0, 90, 0) if nah() else M()
    for z in (-T + .06, T - .06): a += holz((-W - .15, 2.02, z), (W + .15, 2.02, z), .10, .10, DUNKEL)
    if nah():
        a += brettwand(2 * W, 1.95, 13, seed=9602, d=.035).r(0, 180, 0).t(0, .05, -T + .02) if False else M()
        for i in range(je(voll=12, pc=9, q=4)):   # Bienen auf Kreisbahnen
            x = g.uniform(-1.4, 1.4); y = Y[i % 2] + .30 + g.uniform(0, .25); r = g.uniform(.22, .6); B = biene(1.15).t(r, 0, 0) if i % 2 else biene(1.15).r(0, 180, 0).t(r, 0, 0); p = (x, y, T + .30 + .3 * (i % 3)); a.teil(B.t(*p), p, dreht(-(1 + i % 3) if i % 2 else 1 + i % 3, bob=.12, bob_c=3 + i % 4, ph=i * .13 % 1))
        # Honigbank rechts
        x0 = W + .75; a += tisch(.85, .5, .62, HELL, 2).t(x0, 0, .05)
        for i in range(3): p = (x0 - .26 + .20 * i, .62, .0 + .08 * (i % 2)); a += dreh([(0, 0), (.065, 0), (.07, .02), (.07, .12), (.055, .14)], nq(je(voll=16, pc=10, q=7)), 'weiss', '#ffb830').stoff('flamme').t(*p) + dreh([(.062, .14), (.062, .17), (0, .175)], nq(10), 'samt', [ROT, TUERKIS, CREME][i], hart=40).t(*p)
        a.licht.append((x0, .8, .1)); a += dreh(spline([(0, 0), (.13, 0), (.20, .12), (.18, .26), (.13, .30), (.16, .33)], 2), nq(je(voll=22, pc=13, q=8)), 'pilz', '#e8a850', hart=170).t(x0 + .30, 0, .55) + dreh([(.13, .29), (0, .30)], nq(12), 'weiss', '#ffb830', laengs=False).stoff('flamme').t(x0 + .30, 0, .55)
        o = (x0 + .30, .98, .55); a += holz((x0 + .30, .60, .18), (x0 + .30, 1.05, .50), .05, .05, MITTEL, n=(1, 0, 0)) + _brett(sg.Point(0, 0).buffer(.10, 1), .10, GELB).t(*o); m = dreh([(0, -.012), (.012, 0), (.006, .03), (0, .045)], nq(7), 'weiss', '#ffb830', hart=170).stoff('flamme'); a.teil(m.t(o[0], o[1] - .12, o[2]), (o[0], o[1] - .12, o[2]), Motion('tropfen', bob=.55, bob_c=3, smin=.6))
        for i in range(je(voll=16, pc=13, q=6)): a += blume_((g.uniform(-W, W), 0, T + g.uniform(.25, .8)), [('#7a5cd0', '#cbb8ff'), ('#f0a020', '#ffe080'), ('#e05080', '#ffb0c8'), ('#f0e8e0', '#ffffff')][i % 4], g.uniform(.24, .42), .062, 9610 + i)
        tuffs(a, [(-W - .3, 0, .2), (W + .2, 0, -.5), (-.8, 0, T + .5), (.7, 0, T + .6), (0, 0, -T - .3)], .34, 11, 9640)

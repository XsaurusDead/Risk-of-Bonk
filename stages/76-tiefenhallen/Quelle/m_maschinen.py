"""Maschinen der Tiefen Hallen: Förderturm, Hochofen, Gießerei, Drehkran, Pumpwerk, Kessel, Räderwand, Steinbrecher, Gerüste, Aufzug."""
from kern import *

def trag(p, q, b=.16, c=EIS, d=None, n=(0, 0, 1)): return balken(p, q, b, d or b, c, n, 0, 'eisen')
def holz(p, q, b=.2, c=HOLZ, n=(0, 0, 1), d=None): return kante(p, q, b, d or b, c, n, 0)
def sockel(w, d, h, c=SAND[1], y=0.): return leiste(rechteck(w, d), [(.14, y), (.14, y + h * .45), (0, y + h * .7), (0, y + h)], c=c, deckel=SAND[2])
def nietreihe(p, q, n, r, no, c=GOLD): n = je(voll=n, pc=max(2, n // 2), q=0, pcf=0, qf=0); return bolzen([(A3(*p) + (A3(*q) - A3(*p)) * t, no) for t in np.linspace(0, 1, n)], r, c) if n else M()


@modell('Foerderturm_Gross', 'Förderturm der Haupthalle', G, stufen=2, ao=.4, note='Stählerner Turm über dem Schacht: zwei Seilscheiben drehen sich im Takt des Korbs, der 6,6 m auf und ab fährt; Schrägstützen zum Windenhaus, Kupferdach, Laternen. 14,2 m hoch, Turm 6,2 × 5,2 m, mit Schrägstützen 11,4 m lang. Schachtkragen 0,95 m hoch, nicht begehbar')
def foerderturm(a):
    R = rechteck(3.6, 3.2); a += leiste(R, [(.30, 0), (.30, .24), (.12, .34), (.12, .80), (.24, .86), (.24, .98), (-.22, .98), (-.22, .10)], c=SAND[2]) + goldband(rechteck(3.84, 3.44), .46, .16); a += kasten_(3.2, .04, 2.8, '#0c0a10', 1., '#0c0a10').t(0, .06, 0)
    y1, y2 = 11.0, 11.2
    F = [((s * 2.75, .55, t * 2.25), (s * 1.05, y1, t * 1.05)) for s in (-1, 1) for t in (-1, 1)]
    for i, (p, q) in enumerate(F): a += fachwerk(p, q, .40, .40, 13); a += (sockel(1.05, 1.05, .62) + (goldband(rechteck(1.05, 1.05), .46, .09) if nah() else M())).t(p[0], 0, p[2])
    for k, y in enumerate((3.7, 7.0)):   # Riegel und Kreuzverbände
        t = (y - .55) / (y1 - .55); x, z = 2.75 + (1.05 - 2.75) * t, 2.25 + (1.05 - 2.25) * t; t2 = ((3.7, 7.0, 10.6)[k + 1] - .55) / (y1 - .55); x2, z2, yo = 2.75 - 1.7 * t2, 2.25 - 1.2 * t2, (3.7, 7.0, 10.6)[k + 1]
        for s in (-1, 1):
            a += trag((-x, y, s * z), (x, y, s * z), .24, EIS2) + trag((s * x, y, -z), (s * x, y, z), .24, EIS2)
            if nah(): a += trag((-x, y, s * z), (x2, yo, s * z2), .10, KUPFER) + trag((x, y, s * z), (-x2, yo, s * z2), .10, KUPFER) + trag((s * x, y, -z), (s * x2, yo, z2), .10, KUPFER) + trag((s * x, y, z), (s * x2, yo, -z2), .10, KUPFER)
            a += raute_(.36, .36, d=.05).t(0, y, s * (z + .13)).r(0, 0, 0) if pc_() else M()
    a += leiste(rechteck(3.3, 3.0), [(0, y1), (.12, y1 + .06), (.12, y1 + .26), (0, y1 + .30)], 'eisen', EIS2, .4, deckel=EIS, boden=EIS2) + goldband(rechteck(3.54, 3.24), y1 + .10, .12, .02)
    for s in (-1, 1): a += fachwerk((-1.0, y1 - .1, s * .95), (-7.2, .5, s * 1.35), .36, .36, 14); a += sockel(1.0, 1.0, .6).t(-7.3, 0, s * 1.35)
    if nah(): a += summe(trag((-1.0 - 6.2 * t, y1 - .1 - 10.4 * t, -(.95 + .4 * t)), (-1.0 - 6.2 * t, y1 - .1 - 10.4 * t, .95 + .4 * t), .14, EIS2) for t in ((.25, .5, .75) if pc_() else (.5,)))
    # Seilscheiben, Dach
    HUB, r = 3.3, 1.05; yr = y1 + 1.45; g_ = Gleichtakt('starr', osc=-np.degrees(HUB / r), osc_c=1, axis=(0, 0, 1))
    for s in (-1, 1):
        w = gross_rad(r, .16, je(voll=8, pc=8, q=5)).t(-.35, yr, s * .42)
        a.teil(w, (-.35, yr, s * .42), g_) if nah() else a.__iadd__(w)
        for t in (-.24, .24): a += trag((-.95, y1 + .3, s * .42 + t), (-.35, yr, s * .42 + t), .15, EIS2) + trag((.25, y1 + .3, s * .42 + t), (-.35, yr, s * .42 + t), .15, EIS2) if nah() and (pc_() or t * s > 0) else M()
        a += seil([(-.35 + r, yr, s * .42), (-.35 + r, .4, s * .42)], .032, EIS3, je(voll=7, pc=5, q=3, pcf=3, qf=3)) + seil([(-.35 - r * .55, yr + r * .83, s * .42), (-7.4, 1.6, s * .42)], .032, EIS3, je(voll=7, pc=5, q=3, pcf=3, qf=3))
    yd = y1 + 2.65
    for x in (-1.5, 1.5):
        for z in (-1.35, 1.35): a += trag((x, y1 + .3, z), (x, yd, z), .14, EIS2)
    a += leiste(rechteck(3.9, 3.5), [(0, yd), (.06, yd + .04), (.06, yd + .16), (-.55, yd + .58), (-1.10, yd + .74), (-1.55, yd + 1.05)], 'metall', '#5c9c88', .5, deckel='#5c9c88', boden=EIS2) + (goldband(rechteck(3.9, 3.5), yd + .02, .14, .09) if nah() else M())
    a += rund([(0, 0), (.10, 0), (.16, .12), (.06, .24), (.03, .55), (0, .6)], (14, 10, 6), 'metall', GOLD, .9).t(0, yd + 1.03, 0) if nah() else M()
    # Korb
    x0, y0 = -.35 + r, 1.35; k = M(); h = 2.1
    k = k + kasten_(1.5, .12, 1.9, EIS2, 1., '#c0a088', 'eisen', boden=True) + kasten_(1.6, .10, 2.0, KUPFER, 1., None, 'metall', y=h, boden=True)
    for sx in (-1, 1):
        for sz in (-1, 1): k = k + trag((sx * .70, .1, sz * .9), (sx * .70, h, sz * .9), .10, GOLD)
        if nah(): k = k + trag((sx * .70, 1.0, -.9), (sx * .70, 1.0, .9), .07, EIS) + trag((sx * .70, .15, -.9), (sx * .70, 1.0, .9), .05, EIS) + trag((sx * .70, .15, .9), (sx * .70, 1.0, -.9), .05, EIS)
    k = k + trag((0, h + .1, -.42), (0, h + .1, .42), .16, EIS2) + (summe(rund([(0, 0), (.13, 0), (.09, .3), (.04, .42)], (10, 8, 5), 'metall', GOLD, .9).t(0, h + .08, s * .42) for s in (-1, 1)) if nah() else M()); k = k + haufen(20, .55, .7, .55, (.12, .24), 7801, (FELS, FELS2, NAVY), stoff='stein').t(0, .12, 0) if nah() else k; k = k.t(x0 - .15, y0, 0)
    a.teil(k, (x0 - .15, y0, 0), Gleichtakt('starr', bob=HUB, bob_c=1)) if False else a.teil(k.t(0, HUB, 0), (x0 - .15, y0 + HUB, 0), Gleichtakt('starr', bob=HUB, bob_c=1)) if nah() else a.__iadd__(k)
    for s in (-1, 1): laterne_gross(a, (1.45, 4.0 + .15, s * 1.75) if False else (s * 1.62, .98, 1.55), .62)


@modell('Hochofen', 'Großer Hochofen', G, stufen=2, ao=.45, note='Achteckiger Ofen mit gekröntem Zwergengesicht, aus dessen Maul die Schmelze in ein Becken und durch eine Rinne läuft; Blasebälge atmen, Kamin glüht und raucht. 7,4 m breit, 11,6 m hoch, 9,2 m tief; Rinne endet bei z = +5,6 auf 0,45 m Höhe')
def hochofen(a):
    z0 = -1.9; q = lambda r: vieleck(8, r / np.cos(np.pi / 8), 22.5); o = lambda m: m.t(0, 0, z0)
    a += o(leiste(q(2.75), [(.20, 0), (.20, .42), (.0, .60)], c=SAND[1])); H = [(2.75, .55), (2.75, 3.3), (2.35, 5.9), (1.55, 7.9)]
    for i, ((r0, y0), (r1, y1)) in enumerate(zip(H[:-1], H[1:])):
        a += o(leiste(q(r0), [(-.07, y0), (r1 - r0 - .07, y1)], c=FUGE if fern() else KERN)); a += o(gold(q(r1), [(0, y1 - .10), (.09, y1 - .08), (.09, y1 + .10), (0, y1 + .14)], deckel=GOLD if i == 2 else None))
        if True:
            L = np.hypot(y1 - y0, r0 - r1); w = np.degrees(np.arctan2(r0 - r1, y1 - y0)); b0, b1 = 2 * r0 * np.tan(np.pi / 8), 2 * r1 * np.tan(np.pi / 8); zz = zellen(1, L, max(3, int(L / .52)), .36 * 2.2 / b0, 7810 + i)
            for k in range(8): bm = lambda y: b0 + (b1 - b0) * y / L; Z = [(x0_ * bm((ya + yb) / 2), x1_ * bm((ya + yb) / 2), ya, yb) for x0_, x1_, ya, yb in zz]; a += o(kissen(Z, 0, .075, 7820 + i * 8 + k, BASALT[:3] if i == 1 else SAND).r(-w, 0, 0).t(0, y0, r0 - .07).r(0, k * 45, 0))
    a += o(leiste(q(1.35), [(0, 8.0), (0, 10.6), (.22, 10.9), (.22, 11.25), (0, 11.4), (-.25, 11.4), (-.35, 10.7)], c=SAND[1])); a += o(goldband(q(1.35), 8.7, .18, .05) + goldband(q(1.35), 10.0, .18, .05))
    gl = o(schmelze(sg.Polygon(vieleck(8, 1.12, 22.5)), 10.8, 7830, .4)); a += gl
    if nah(): a += o(summe(raute_(.40, .62, d=.08).t(0, 9.35, 1.36).r(0, k * 45, 0) for k in range(0, 8, 1 if pc_() else 2)))
    f, l = statue('Ofen', je(voll=20000, pc=12000, q=4200, pcf=1400, qf=800), 1.14, 1.16, auge=('gluehen', '#ff9a30')); y = .72; zf = .55; a += f.t(0, y, zf)
    if len(l.P): l = l.t(0, y, zf); a.teil(l, tuple(l.P.mean(0)), pulst(.004, 4)) if nah() else a.__iadd__(l)
    a += schmelze(sg.box(-1.9, -.1, 1.9, 1.5), 1.35, 7831, .32).t(0, 0, .1) + kasten_(3.7, 2.0, .3, '#f05000', .8, None, 'weiss').stoff('gluehen').t(0, 1.0, .15); a.licht += [(0, 1.8, 2.0), (0, .8, 4.0)]
    a += block(6.4, 1.4, 1.7, 3, .9, 7835, hub=.08, seiten='vlr').t(0, 0, .55)
    gussstrahl(a, [(0, 1.42, 1.2), (0, 1.40, 1.75), (0, 1.1, 2.15), (0, .48, 2.35)], .95, 7836, blasen=4)
    B = [(-1.45, 1.45), (-1.45, 3.4), (-.42, 3.9), (-.42, 5.6), (.42, 5.6), (.42, 3.9), (1.45, 3.4), (1.45, 1.45)]; a += schmelze(sg.Polygon(B), .46, 7837, .24); a += (leiste(rechteck(2.9, 1.9), [(0, .02), (0, .10)], c=KERN, deckel=KERN).t(0, 0, 2.4) + leiste(rechteck(.9, 2.3), [(0, .02), (0, .10)], c=KERN, deckel=KERN).t(0, 0, 4.45)) if nah() else M()
    for p, r in zip(B[:-1], B[1:]) if nah() else zip(B[1:3], B[2:4]):
        if abs(p[1] - 5.6) < .01 and abs(r[1] - 5.6) < .01 and fern(): continue
        p, r = A3(p[0], 0, p[1]), A3(r[0], 0, r[1]); d = r - p; L = np.linalg.norm(d); w = np.degrees(np.arctan2(-d[2], d[0])); m = (p + r) / 2; n = A3(-d[2], 0, d[0]) / L * -1; t = leiste(rechteck(L + .32, .34), [(.06, 0), (.06, .30), (0, .36), (0, .64 if abs(p[1] - 5.6) > .01 else .36)], c=SAND[2], deckel=SAND[2]).r(0, w, 0).t(*(m + n * .17)); a += t
    # Blasebälge
    for s in (-1, 1):
        x, z = s * 3.55, -.4 + z0 * .3; a += sockel(1.3, 2.3, 1.1).t(x, 0, z); hz_ = .22
        a += holz((x, 1.18, z - 1.05), (x, 1.18, z + 1.05), 1.0, HOLZ3, (0, 1, 0), .12)
        o_ = M(); n = je(voll=5, pc=5, q=3, pcf=1, qf=1)
        for i in range(n): b = .92 - .10 * (i % 2); u = .72 / n; o_ = o_ + leiste(rechteck(b, 1.9 - .1 * (i % 2)), [(0, u * i), (.07, u * (i + .5)), (0, u * (i + 1))], 'leder', '#a8603c').t(0, 0, 0)
        o_ = o_ + holz((0, .79, -1.05), (0, .79, 1.05), 1.0, HOLZ, (0, 1, 0), .12) + (gold(rechteck(1.0, 2.1), [(0, .74), (.03, .76), (.03, .82), (0, .84)]) if nah() else M()); o_ = o_.t(x, 1.24, z)
        a.teil(o_, (x, 1.24, z), Motion('starr', smin=.997, smax=1.003, sy=95, s_c=4, ph=.25 * (s > 0))) if nah() else a.__iadd__(o_)
        a += rohr_([(x, 1.55, z - 1.0), (x, 1.75, z - 1.6), (x - s * .5, 2.0, z - 1.9), (x - s * 1.4, 2.1, z - 1.9)], .20, KUPFER, (16, 9, 6), 'metall', .8)
        if nah(): uhr(a, (x - s * .15, 3.0, z0 + 2.45), .30, 15 * s, 30 + 20 * s, 0, 2 + s) if False else None
    for s in (-1, 1): laterne_gross(a, (s * 2.45, 1.4, 1.05), .7) if False else None
    if nah(): a += summe(rohr_([(s * 2.0, .2, z0 - 2.2), (s * 2.0, 5.2, z0 - 2.2), (s * 1.6, 6.4, z0 - 1.7), (s * 1.2, 8.6, z0 - 1.2), (s * .8, 9.4, z0 - .9)], .17, KUPFER, (14, 8, 5), 'metall', .8) for s in (-1, 1))


@modell('Giesserei', 'Gießerei mit Pfannenkran', G, stufen=2, ao=.4, note='Gießpfanne an einem Bock über sechs Barrenformen: Die Pfanne kippt sacht, Schmelze läuft in die Verteilrinne, fertige Goldbarren daneben. 7,2 × 4,4 m, 5,4 m hoch; Formen 0,6 m hoch')
def giesserei(a):
    a += leiste(rechteck(7.2, 3.0), [(.0, 0), (0, .22), (-.06, .28)], c=SAND[1], deckel=BASALT[0])
    for i in range(6):   # Formen
        x = -2.75 + i * 1.1; z = .75; a += leiste(rechteck(.92, 1.3), [(0, .27), (0, .52), (-.08, .58), (-.14, .58), (-.17, .44)], 'eisen', EIS2, .4).t(x, 0, z); a += schmelze(sg.box(-.30, -.48, .30, .48), .50, 7841 + i, .22, .2 + i * .22).t(x, 0, z); a += (nietreihe((x - .4, .4, z + .655), (x + .4, .4, z + .655), 5, .03, (0, 0, 1)))
    a += leiste(rechteck(6.6, .62), [(.0, .27), (.0, .74), (-.08, .80), (-.15, .80), (-.18, .56)], c=SAND[2]).t(0, 0, -.42) + schmelze(sg.box(-3.1, -.16, 3.1, .16), .66, 7850, .2, .15).t(0, 0, -.42)
    if nah(): a += summe(schmelze(sg.box(-.09, -.05, .09, .34), .64, 7851 + i, .16, 0).r(28, 0, 0).t(-2.75 + i * 1.1, .33, -.02) for i in range(0, 6))
    for s in (-1, 1):   # Bock
        for t in (-1, 1): a += trag((s * 3.3, .1, -.42 + t * 1.25), (s * 3.0, 5.0, -.42 + t * .22), .26, EIS2); a += sockel(.7, .7, .3).t(s * 3.3, 0, -.42 + t * 1.25)
        a += trag((s * 3.17, 2.2, -1.2), (s * 3.17, 2.2, .36), .16, EIS) + (raute_(.3, .3, d=.06).r(0, 90 * s, 0).t(s * 3.18, 3.2, -.42) if nah() else M())
    a += trag((-3.4, 5.05, -.42), (3.4, 5.05, -.42), .36, EIS, .44) + gold(rechteck(6.8, .44), [(0, 5.18), (.03, 5.20), (.03, 5.24), (0, 5.26)]).t(0, 0, -.42)
    a += kasten_(.9, .5, .75, KUPFER, 1., None, 'metall', boden=True).t(-.8, 5.0 - .24, -.42) + (summe(rund([(0, -.4), (.16, -.4), (.16, .4), (0, .4)], (12, 8, 5), 'eisen', EIS3).r(90, 0, 0).t(-.8 + s * .28, 5.30, -.42) for s in (-1, 1)) if nah() else M())
    # Pfanne: kippt nach −z? nein: um die z-Achse zur Rinne hin
    P = (-.8, 2.35, -.42); m = rund([(0, -.72), (.55, -.72), (.66, -.60), (.80, .55), (.88, .58), (.88, .70), (.74, .70), (.66, .42)], (30, 18, 16), 'eisen', EIS2, .3) + rund([(.70, -.12), (.77, -.10), (.80, .10), (.74, .12)], (30, 18, 16), 'metall', GOLD, .9)
    m = m + kasten_(.34, .12, .36, EIS2, 1., None, 'eisen', boden=True).t(.95, .56, 0); s_ = schmelze(sg.Polygon([(np.cos(w) * .70, np.sin(w) * .70) for w in np.arange(10) * TAU / 10]), .56, 7860, .22, .1); m = (m + s_).r(0, 0, -16).t(*P)
    a.teil(m, P, Gleichtakt('starr', osc=3.5, osc_c=2, axis=(0, 0, 1))) if nah() else a.__iadd__(m)
    for s in (-1, 1): a += trag((P[0], P[1], P[2] + s * .92), (P[0], 3.9, P[2] + s * .92), .13, GOLD) + (rund([(0, -.1), (.15, -.1), (.15, .1), (0, .1)], (12, 8, 5), 'metall', GOLD, .9).r(90, 0, 0).t(P[0], P[1], P[2] + s * .92) if nah() else M())
    a += trag((P[0], 3.9, P[2] - 1.0), (P[0], 3.9, P[2] + 1.0), .20, EIS) + (kette(3.95, 4.8, .22, .14, .028, EIS3).t(P[0], 0, P[2]) if nah() else trag((P[0], 3.9, P[2]), (P[0], 4.8, P[2]), .1, EIS3))
    gussstrahl(a, [(P[0] + 1.02, P[1] + .30, P[2]), (P[0] + 1.18, P[1] + .15, P[2]), (P[0] + 1.24, 1.5, P[2]), (P[0] + 1.24, .66, P[2])], .20, 7862, blasen=4); a.licht += [(.4, 1.6, -.1), (0, .8, .7)]
    # Barrenstapel
    n = 0
    for lage, k in enumerate((4, 3, 2)):
        for i in range(k if nah() else 1): L = .30 if nah() else .30 * k; a += leiste(rechteck(L * .92, .62), [(0, 0), (-.04, .18)], 'metall', [GOLD, '#f0b850', '#d89838'][n % 3], .95, deckel='#f4c060').t((i - (k - 1) / 2) * .30 if nah() else 0, .28 + lage * .185, 0).t(2.6, 0, -1.15); n += 1


@modell('Drehkran', 'Großer Drehkran', G, stufen=2, ao=.4, note='Säulenkran mit Gitterausleger: Der Ausleger schwenkt langsam, die Last pendelt am Haken, das Tretrad dreht sich. 10,2 m hoch, Ausleger 6,6 m nach +x (Schwenk ±24°), Sockel 3,2 × 3,2 m, Last hängt frei auf 2,3 m')
def drehkran(a):
    Q = vieleck(8, 1.65, 22.5); a += leiste(Q, [(.18, 0), (.18, .34), (0, .48), (0, 1.25), (.12, 1.34), (.12, 1.55), (-.3, 1.62)], c=SAND[1], deckel=SAND[2]) + goldband(Q, .72, .20)
    a += rund([(.95, 1.6), (.95, 1.85), (.62, 2.0), (.52, 2.2), (.46, 8.6), (.62, 8.75), (.62, 8.95), (0, 8.95)], (28, 16, 14), 'eisen', EIS2, .4) + rund([(.52, 2.9), (.60, 2.95), (.60, 3.2), (.51, 3.25)], (28, 16, 14), 'metall', GOLD, .9)
    if pc_(): a += bolzen([((x * .82, 1.86, z * .82), (0, 1, 0)) for x, z in vieleck(10, 1.)], .05, GOLD)
    m = M(); Y = 6.9; X = 6.4   # Oberwagen
    m = m + rund([(.56, 6.35), (.78, 6.4), (.78, 6.75), (.56, 6.8)], (28, 16, 14), 'metall', KUPFER, .8)
    for s in (-1, 1): m = m + fachwerk((-1.7, Y, s * .55), (X, Y + .75, s * .18), .30, .34, 12) + trag((0, 9.6, s * .3), (X - .3, Y + 1.0, s * .18), .10, GOLD) + trag((0, 9.6, s * .3), (-1.6, Y + .1, s * .55), .10, GOLD) + trag((-.0, Y, s * .62), (0, 9.7, s * .3), .20, EIS)
    m = m + trag((0, 9.65, -.45), (0, 9.65, .45), .24, EIS2) + kasten_(1.5, 1.2, 1.7, EIS2, 1., EIS, 'eisen', boden=True).t(-2.2, Y - .75, 0) + (gold(rechteck(1.5, 1.7), [(0, Y - .5), (.04, Y - .48), (.04, Y - .30), (0, Y - .28)]).t(-2.2, 0, 0) + summe(raute_(.34, .30, d=.06).t(0, Y + .02, .86).r(0, w, 0).t(-2.2, 0, 0) for w in (0, 180)) if nah() else M())
    if nah(): m = m + summe(trag((-1.4 + i * 1.3, Y + .06 * i + .1, -.55 + .06 * i), (-1.4 + i * 1.3, Y + .06 * i + .1, .55 - .06 * i), .12, EIS2) for i in range(6 if pc_() else 3))
    w = gross_rad(.42, .16, 5).t(X - .15, Y + .95, 0); m = m + w + seil([(X + .27, Y + .95, 0), (X + .27, 4.05, 0)], .035, SEILC, je(voll=7, pc=5, q=3, pcf=3, qf=3)) + seil([(X - .3, Y + 1.36, 0), (-.0, 9.75, 0), (-1.9, Y + .5, 0)], .035, SEILC, je(voll=7, pc=5, q=3, pcf=3, qf=3))
    # Last: Steinblock im Netz an Ketten
    x = X + .27; L = haken(.20, .05).t(x, 4.05, 0) if nah() else M(); L = L + kasten_(.34, .34, .22, KUPFER, 1., None, 'metall', boden=True).t(x, 3.95, 0)
    b = leiste(rechteck(1.15, 1.15), [(-.05, 2.3), (0, 2.35), (0, 3.05), (-.05, 3.10)], c=SAND[2], deckel=SAND[2], boden=SAND[1]).t(x, 0, 0) + gold(rechteck(1.17, 1.17), [(0, 2.6), (.03, 2.62), (.03, 2.76), (0, 2.78)]).t(x, 0, 0); L = L + b + summe(seil([(x, 3.62, 0), (x + s * .56, 3.1, t * .56)], .03, SEILC, 4) for s in (-1, 1) for t in (-1, 1)); m = m + L
    mo = Gleichtakt('starr', osc=24, osc_c=1, axis=(0, 1, 0)); a.teil(m, (0, 0, 0), mo) if nah() else a.__iadd__(m)
    # Tretrad am Fuß
    p = (-1.55, 2.95, 0); t = rund([(1.12, -.34), (1.24, -.34), (1.24, -.24), (1.14, -.22), (1.14, .22), (1.24, .24), (1.24, .34), (1.12, .34), (1.12, -.34)] if nah() else [(0, -.34), (1.24, -.34), (1.24, .34), (0, .34)], (30, 20, 20), 'eiche', HOLZ).r(90, 0, 0)
    if nah(): t = t + summe(holz((np.cos(w) * .1, np.sin(w) * .1, s * .28), (np.cos(w) * 1.15, np.sin(w) * 1.15, s * .28), .11, HOLZ3) for w in np.arange(6 if pc_() else 4) * TAU / (6 if pc_() else 4) for s in (-1, 1)) + (summe(holz((np.cos(w) * 1.10, np.sin(w) * 1.10, -.3), (np.cos(w) * 1.10, np.sin(w) * 1.10, .3), .10, DUNKEL, (np.cos(w), np.sin(w), 0), .05) for w in np.arange(20) * TAU / 20) if pc_() else M()) + rund([(0, -.42), (.15, -.42), (.15, .42), (0, .42)], (12, 9, 6), 'metall', GOLD, .9).r(90, 0, 0)
    a.teil(t.t(p[0], p[1], p[2]), p, Gleichtakt('starr', osc=170, osc_c=1, axis=(0, 0, 1))) if nah() else a.__iadd__(t.t(*p))
    for s in (-1, 1): a += trag((-1.05, 1.55, s * .55), (p[0], p[1], s * .50), .16, EIS) + trag((-1.95, 0, s * .60), (p[0], p[1], s * .50), .16, EIS)


@modell('Pumpwerk', 'Balancier-Pumpwerk', G, stufen=2, ao=.4, note='Dampfmaschine mit schwingendem Balken: Kolben, Schwungrad und Pumpenstange laufen im Gleichtakt, Wasser läuft in den Trog, Ventile dampfen. 9,4 m lang, 3,8 m breit, 7,6 m hoch')
def pumpwerk(a):
    a += block(9.0, 1.0, 3.2, 2, .9, 7870, hub=.07, deckel=False) + leiste(rechteck(9.0, 3.2), [(0, .95), (.12, 1.0), (.12, 1.14), (.05, 1.18)], c=SAND[2], deckel=SAND[1]) + goldband(rechteck(9.24, 3.44), 1.02, .10, .02)
    Y, L, A, C = 6.1, 3.5, 11., 3; hub = L * np.sin(np.radians(A)); ze = 1.18
    # Lagerturm
    for s in (-1, 1):
        for t in (-1, 1): a += trag((t * 1.1, ze, s * .78), (t * .22, Y - .1, s * .62), .26, EIS)
        a += trag((-.7, ze + 2.3, s * .72), (.7, ze + 2.3, s * .72), .16, EIS2) + rund([(0, -.16), (.34, -.16), (.34, .16), (0, .16)], (18, 11, 7), 'metall', GOLD, .9).r(90, 0, 0).t(0, Y, s * .62); a += raute_(.36, .44, d=.08).t(0, ze + 3.35, s * .66).r(0, 0, 0) if nah() else M()
    # Balken
    V = np.array([(-L - .25, -.16), (-L - .25, .16), (-1.6, .46), (0, .58), (1.6, .46), (L + .25, .16), (L + .25, -.16), (1.6, -.36), (0, -.46), (-1.6, -.36)]); m = platte_(sg.Polygon(V), .34, EIS2 if fern() else EIS, 'eisen', .4)
    if nah():
        m = m + summe(rahmen(V, [(-.02, .17), (-.02, .23), (-.15, .23), (-.15, .17)], 'metall', GOLD, .9, zu=True, seite=1).r(0, w, 0) for w in (0, 180)) + summe(raute_(.42, .24, d=.05).t(x, .06, .19).r(0, w, 0) for x in (-1.9, 1.9) for w in (0, 180)) + rund([(0, -.42), (.20, -.42), (.20, .42), (0, .42)], (14, 9, 6), 'metall', KUPFER, .9).r(90, 0, 0)
        m = m + summe(rund([(0, -.32), (.15, -.32), (.15, .32), (0, .32)], (12, 8, 5), 'metall', GOLD, .9).r(90, 0, 0).t(s * L, 0, 0) for s in (-1, 1))
    m = m.t(0, Y, 0); a.teil(m, (0, Y, 0), Gleichtakt('starr', osc=A, osc_c=C, axis=(0, 0, 1))) if nah() else a.__iadd__(m)
    # Zylinder links
    x = -L; a += (rund([(1.0, ze), (1.0, ze + .22), (.80, ze + .26), (.80, ze + 2.2), (1.0, ze + 2.24), (1.0, ze + 2.44), (.30, ze + 2.5), (.24, ze + 2.75), (0, ze + 2.75)], (32, 20, 17), 'lack', PETROL2, .2) + rund([(.80, ze + .9), (.86, ze + .92), (.86, ze + 1.08), (.80, ze + 1.10)], (32, 20, 17), 'metall', GOLD, .9) + rund([(.80, ze + 1.7), (.86, ze + 1.72), (.86, ze + 1.82), (.80, ze + 1.84)], (32, 20, 17), 'metall', GOLD, .9)).t(x, 0, 0)
    if pc_(): a += bolzen([((x + u * .90, ze + 2.45, w * .90), (0, 1, 0)) for u, w in vieleck(12, 1.)], .05, GOLD)
    def st(x, y0, y1, s, r=.09):
        k = welle((x, y0, 0), (x, y1, 0), r, STAHL, (14, 8, 5)) + (summe(trag((x, y1 - .1, t * .24), (x, Y, t * .24), .10, EIS2, .06) for t in (-1, 1)) + kasten_(.3, .26, .62, GOLD, 1., None, 'metall', boden=True).t(x, y1 - .2, 0) if nah() else M()); a.teil(k, (x, y1, 0), Gleichtakt('starr', bob=s * hub, bob_c=C)) if nah() else a.__iadd__(k)
    st(x, ze + 1.9, Y - .75, -1)
    # Pumpe rechts
    x = L; a += (rund([(.70, ze), (.70, ze + .2), (.48, ze + .26), (.48, ze + 1.9), (.62, ze + 1.94), (.62, ze + 2.1), (.16, ze + 2.14)], (26, 16, 14), 'metall', KUPFER, .8) + rund([(.48, ze + 1.0), (.54, ze + 1.02), (.54, ze + 1.14), (.48, ze + 1.16)], (26, 16, 14), 'metall', GOLD, .9)).t(x, 0, 0); st(x, ze + 1.3, Y - .75, 1)
    a += rohr_([(x + .4, ze + 1.5, 0), (x + .85, ze + 1.5, 0), (x + .95, ze + 1.42, .0), (x + .95, ze + 1.1, 0)], .17, KUPFER, (14, 9, 6), 'metall', .8); a += leiste(rechteck(1.1, 2.0), [(.10, 0), (.10, .9), (.16, .96), (.16, 1.08), (-.06, 1.08), (-.06, .7)], c=SAND[2]).t(x + 1.05, 0, .0) + wasser(sg.box(-.5, -.95, .5, .95), .92, 7875, .3).t(x + 1.05, 0, 0); gussstrahl(a, [(x + .95, ze + 1.12, 0), (x + .95, ze + .5, 0), (x + .95, .94, 0)], .26, 7876, blasen=4, farben=['#f4ffff', '#a4f0f4', '#48bccc', '#2890a8'], stoff='aqua', tropf=('#f4ffff', '#c8fbff'))
    # Schwungrad vorn
    p = (1.75, 3.15, 1.62); g_ = gross_rad(1.95, .30, je(voll=8, pc=8, q=6), ROT if False else EIS).t(*p); a.teil(g_, p, Gleichtakt('starr', spin=C, axis=(0, 0, 1))) if nah() else a.__iadd__(g_)
    a += welle((p[0], p[1], .3), (p[0], p[1], 2.05), .12, STAHL, (14, 8, 5)); a += trag((p[0] - .6, ze, 1.15), (p[0], p[1], 1.15), .18, EIS2) + trag((p[0] + .6, ze, 1.15), (p[0], p[1], 1.15), .18, EIS2)
    z1 = zahnrad(.62, 18, .16, KUPFER, je(voll=6, pc=6, q=4)).t(p[0], p[1], .55); z2 = zahnrad(.41, 12, .16, GOLD, je(voll=5, pc=5, q=3), ph=15).t(p[0] - 1.03 - .0, p[1], .55)
    if nah(): a.teil(z1, (p[0], p[1], .55), Gleichtakt('starr', spin=C * 1, axis=(0, 0, 1))); a.teil(z2, (p[0] - 1.03, p[1], .55), Gleichtakt('starr', spin=-C * 1.5, axis=(0, 0, 1)))
    # Rohre und Uhren
    a += rohr_([(-4.3, ze + 1.9, 0), (-4.75, ze + 1.9, 0), (-4.9, ze + 1.6, 0), (-4.9, .2, 0)], .16, KUPFER, (14, 9, 6), 'metall', .8) + rohr_([(-2.7, ze + .55, .3), (-1.9, ze + .55, .9), (-.6, ze + .55, 1.1), (.4, ze + .4, 1.0)], .12, KUPFER, (12, 8, 5), 'metall', .8)
    if nah(): uhr(a, (-1.55, ze + 1.05, 1.15), .32, 0, 25, 0, 1); uhr(a, (-2.35, ze + 1.45, .85), .22, -20, 60, 0, 2); a += welle((-1.55, ze, 1.08), (-1.55, ze + .8, 1.08), .05, GOLD, (8, 6, 4)); h = handrad(.30).t(-.6, ze + .62, 1.42); a.teil(h, (-.6, ze + .62, 1.42), pendelt(40, 1, (0, 0, 1)))


@modell('Dampfkessel', 'Großer Dampfkessel', G, stufen=2, ao=.4, note='Liegender Kessel mit Feuertür, Dampfdom, Manometern, Nietreihen und gemauertem Kamin; Feuer lodert, Handräder drehen, Ventil und Kamin dampfen. 7,6 m lang, 3,6 m breit, 9,4 m hoch (Kamin)')
def dampfkessel(a):
    r, y = 1.45, 2.55; n = (40, 24, 20); k = rund([(0, -3.0), (r * .55, -2.96), (r * .90, -2.80), (r, -2.55), (r, 2.55), (r * .90, 2.80), (r * .55, 2.96), (0, 3.0)], n, 'lack', PETROL2, .25, 34)
    for x in (-2.45, -1.25, 0, 1.25, 2.45): k = k + rund([(r, x - .11), (r + .05, x - .09), (r + .05, x + .09), (r, x + .11)], n, 'metall', GOLD, .9)
    a += k.r(0, 0, -90).t(0, y, 0)
    if pc_(): a += bolzen([((x + d, y + np.sin(w) * (r + .05), np.cos(w) * (r + .05)), (0, np.sin(w), np.cos(w))) for x in (-2.45, 0, 2.45) for d in (0,) for w in np.radians(np.arange(-40, 221, 26))], .045, KUPFER)
    for x in (-1.85, 1.85): a += leiste(rechteck(.85, 3.1), [(.16, 0), (.16, .35), (0, .48), (0, 1.55)], c=SAND[1], deckel=SAND[2]).t(x, 0, 0) + goldband(rechteck(.85, 3.1), .9, .14).t(x, 0, 0); a += summe(block(.80, .9, .5, 1, .9, 7880, hub=.05, deckel=True).t(x, 1.5, s * 1.25) for s in (-1, 1)) if nah() else M()
    # Dom, Ventil
    a += (rund([(.62, 0), (.62, .18), (.52, .22), (.52, .85), (.40, 1.10), (.16, 1.24), (0, 1.26)], (26, 16, 14), 'metall', KUPFER, .85) + rund([(.52, .5), (.58, .52), (.58, .66), (.52, .68)], (26, 16, 14), 'metall', GOLD, .9)).t(.4, y + r - .08, 0); a += rund([(.10, 0), (.10, .35), (.17, .40), (.17, .52), (.05, .60), (0, .60)], (12, 8, 5), 'metall', GOLD, .9).t(1.7, y + r - .04, 0) if nah() else M()
    # Feuerbüchse vorn (−x)
    a += block(1.3, 3.3, 3.0, 5, .75, 7885, hub=.06).t(-3.3, 0, 0) + leiste(rechteck(1.3, 3.0), [(0, 3.25), (.12, 3.35), (.12, 3.6), (0, 3.68)], c=SAND[2], deckel=SAND[0]).t(-3.3, 0, 0)
    f = lambda m: m.r(0, -90, 0).t(-3.98, 0, 0); P = zwergenbogen(.62, 1.55, .4); a += f(rahmen(P, [(0, -.05), (0, .16), (.20, .20), (.28, .0)], 'metall', GOLD, .9).t(0, .55, 0) + kasten_(1.24, 1.5, .02, '#3a1008', 1., None).t(0, .56, .015) + kasten_(1.5, .12, .5, EIS2, 1., None, 'eisen', boden=True).t(0, .42, .22))
    a += summe(f(kasten_(.05, 1.35, .05, EIS2, 1., None, 'eisen').t(x, .6, .12)) for x in np.linspace(-.45, .45, je(voll=6, pc=6, q=4))) if nah() else M(); feuer(a, (-4.02, .62, 0), .30, 1.05, 6, 7886, 3); a += glutkohle((-4.1, .60, 0), .40, 40, 7887, (.05, .08)); uhr(a, (-4.03, 2.72, .72), .34, -90, 20, 0, 1); uhr(a, (-4.03, 2.72, -.72), .34, -90, 55, 0, 2)
    if nah():
        o = lambda m: m.r(0, -90, 0).t(-4.05, 2.72, 0); h = o(handrad(.30)); a.teil(h, (-4.05, 2.72, 0), pendelt(60, 1, (1, 0, 0)))
    # Kamin
    q = lambda s: rechteck(s, s); a += block(1.35, 5.6, 1.35, 8, .7, 7888, hub=.06, deckel=False).t(3.35, 0, 0) + leiste(q(1.35), [(.2, 0), (.2, .4), (0, .55)], c=SAND[1]).t(3.35, 0, 0) + leiste(q(1.35), [(0, 5.5), (.16, 5.65), (.16, 5.95), (-.12, 6.1), (-.12, 8.6), (.14, 8.85), (.14, 9.2), (-.02, 9.3), (-.22, 9.3), (-.25, 8.9)], c=SAND[2], deckel='#241c20').t(3.35, 0, 0) + goldband(q(1.11), 7.2, .22, .05).t(3.35, 0, 0)
    a += rohr_([(.4, y + r + 1.1, 0), (.4, y + r + 1.5, 0), (.9, y + r + 1.75, 0), (2.4, y + r + 1.75, 0), (2.75, y + r + 1.75, 0)], .17, KUPFER, (14, 9, 6), 'metall', .8) + rohr_([(1.0, 1.2, 1.35), (1.0, .5, 1.7), (.3, .3, 1.75), (-2.4, .3, 1.75), (-2.7, .3, 1.5)], .13, KUPFER, (14, 9, 6), 'metall', .8)
    if nah():
        for x, s in ((.2, 1), (-1.0, 1)): h = handrad(.26).t(x, .62, 1.86); a += welle((x, .3, 1.75), (x, .62, 1.80), .045, GOLD, (8, 6, 4)); a.teil(h, (x, .62, 1.86), pendelt(45, 1, (0, 0, 1), ph=.3 * x))


@modell('Zahnradwand', 'Räderwerk an der Wand', G, stufen=2, ao=.4, note='Wandhohes Uhrwerk aus sieben ineinandergreifenden Zahnrädern in einem Steinrahmen, in der Mitte ein leuchtender Kristall. 8,2 m breit, 7,2 m hoch, 1,2 m tief; Rückseite z = 0 an die Wand')
def zahnradwand(a):
    w, h = 7.0, 6.0; y0 = .6; a += kasten_(w, h, .16, NACHT, 1., None, 'eisen').t(0, y0, .1)
    if nah(): a += summe(kasten_(.10, h, .05, EIS2, 1., None, 'eisen').t(x, y0, .20) for x in np.linspace(-3, 3, je(voll=7, pc=7, q=4))) + summe(nietreihe((x, y0 + .3, .23), (x, y0 + h - .3, .23), 10, .05, (0, 0, 1)) for x in np.linspace(-3, 3, 7))
    P = [(-w / 2, y0), (w / 2, y0), (w / 2, y0 + h - .9), (w / 2 - .9, y0 + h), (-w / 2 + .9, y0 + h), (-w / 2, y0 + h - .9)]
    a += rahmen(P, [(0, .0), (0, .62), (.10, .72), (.50, .72), (.60, .62), (.60, 0)], c=SAND[2], zu=True, seite=-1) + rahmen(P, [(.16, .71), (.16, .77), (.36, .77), (.36, .71)], 'metall', GOLD, .9, zu=True, seite=-1); a += leiste(rechteck(8.0, 1.0), [(.1, 0), (.1, .3), (0, .4), (0, .55)], c=SAND[1], deckel=SAND[1]).t(0, 0, .5)
    m = .105   # Zahnteilung: Halbmesser = Zähne · m/2·…
    D = []; add = lambda i, z, win, c, sp, dz=0.: D.append((D[i][0] + np.cos(np.radians(win)) * (D[i][2] + z * m / 2), D[i][1] + np.sin(np.radians(win)) * (D[i][2] + z * m / 2), z * m / 2, z, -D[i][4] * D[i][3] / z, c, sp, win, i))
    D.append((0, y0 + 2.95, 28 * m / 2, 28, 1, KUPFER, 7, 0, None)); add(0, 14, 22, GOLD, 5); add(0, 14, 158, GOLD, 5); add(0, 14, 270 - 28, EIS3, 5); add(0, 14, 270 + 28, EIS3, 5); add(1, 14, 78, EIS3, 5); add(2, 14, 102, EIS3, 5)
    ph = []
    for x, y, r, z, sp, c, s, win, i in D:
        if i is None: ph.append(0.)
        else: # Zahn trifft Lücke: Winkel des Vorgängers an der Berührstelle übernehmen
            t = 360 / D[i][3]; v = ((win - ph[i]) % t) / t; ph.append((win + 180 - (1 - v + .5) % 1 * 360 / z) if True else 0)
        g = zahnrad(r + .03, z, .22, c, je(voll=s, pc=s, q=max(3, s - 2), pcf=0, qf=0), ph=ph[-1]).t(x, y, .42); a.teil(g, (x, y, .42), Gleichtakt('starr', spin=sp, axis=(0, 0, 1))) if nah() else a.__iadd__(g)
        a += welle((x, y, .12), (x, y, .62), .10, STAHL, (10, 8, 5)) if nah() else M()
    e = edelstein(.42).t(0, D[0][1], .56); a.teil(e, (0, D[0][1], .6), pulst(.05, 3)) if nah() else a.__iadd__(e)
    a += rautenband(5.4, .44, d=.05).t(0, y0 + h + .30 - .0, .74) if nah() else M()
    for s in (-1, 1): laterne_gross(a, (s * 3.8, y0 + h - 3.4, .95), .8); a += trag((s * 3.8, y0 + h - 2.55, .7), (s * 3.8, y0 + h - 2.55, 1.05), .10, GOLD) if nah() else M()


@modell('Steinbrecher', 'Steinbrecher mit Förderband', G, stufen=2, ao=.4, note='Trichter, Brechbacken und Schwungräder; auf dem Band wandern Brocken zum Trichter der Lore. 9,6 m lang, 3,2 m breit, 5,6 m hoch; Band auf 1,5 m Höhe')
def steinbrecher(a):
    x0 = -2.9; a += block(2.6, 1.0, 2.8, 2, .85, 7890, hub=.07).t(x0, 0, 0) + goldband(rechteck(2.6, 2.8), .78, .14, .05).t(x0, 0, 0)
    a += leiste(rechteck(2.0, 2.0), [(0, 1.0), (.10, 1.05), (.10, 1.2), (0, 1.25), (0, 3.2), (.14, 3.3), (.14, 3.5), (.62, 4.9), (.70, 4.95), (.70, 5.12), (.56, 5.12), (.0, 3.5)], 'eisen', EIS, .4).t(x0, 0, 0) + gold(rechteck(2.0, 2.0), [(.40, 4.2), (.46, 4.25), (.52, 4.42), (.50, 4.48)]).t(x0, 0, 0)
    a += haufen(34, 1.45, 1.45, .95, (.20, .38), 7891, ('#a89c94', '#8a8088', '#788098'), stoff='stein').t(x0, 4.85, 0) if nah() else kasten_(2.9, .3, 2.9, FELS2, 1., FELS).t(x0, 4.75, 0)
    for s in (-1, 1):
        p = (x0, 2.25, s * 1.28); g_ = gross_rad(.98, .22, je(voll=6, pc=6, q=5), KUPFER if False else EIS2).t(*p); a.teil(g_, p, Gleichtakt('starr', spin=4, axis=(0, 0, 1))) if nah() else a.__iadd__(g_)
        a += raute_(.4, .5, d=.06).t(0, 2.25, 1.02).r(0, 90 * s, 0).t(x0, 0, 0) if nah() and s < 0 else M()
    # Band
    L0, L1, y = -1.7, 4.0, 1.42
    for s in (-1, 1): a += trag((L0, y - .02, s * .72), (L1, y - .02, s * .72), .22, EIS2, .10) + (gold(rechteck(L1 - L0, .12), [(0, y - .06), (.02, y - .05), (.02, y + .02), (0, y + .03)]).t((L0 + L1) / 2, 0, s * .74) if pc_() else M())
    for x in np.linspace(L0 + .5, L1 - .3, 4):
        for s in (-1, 1): a += trag((x, 0, s * .85), (x, y, s * .72), .14, EIS)
        a += trag((x, .45, -.8), (x, .45, .8), .09, EIS) if nah() else M()
    a += kasten_(L1 - L0, .06, 1.24, '#8a5038', 1., '#a86848', 'leder').t((L0 + L1) / 2, y + .04, 0); n = je(voll=11, pc=11, q=6, pcf=0, qf=0)
    for i in range(n): x = L0 + (L1 - L0) * (i + .5) / n; w = rund([(0, -.60), (.11, -.60), (.11, .60), (0, .60)], (12, 8, 5), 'eisen', EIS3).r(90, 0, 0); a += w.t(x, y - .08, 0)
    if nah():
        w = rund([(0, -.64), (.17, -.64), (.17, .64), (0, .64)], (14, 10, 6), 'leder', '#7a4430').r(90, 0, 0) + (summe(trag((0, 0, -.65), (np.cos(v) * .15, np.sin(v) * .15, -.65), .05, GOLD) for v in (0, 2.1, 4.2)) if pc_() else M()); a.teil(w.t(L1, y - .06, 0), (L1, y - .06, 0), Gleichtakt('starr', spin=-6, axis=(0, 0, 1)))
        g = rng(7892); k = je(voll=8, pc=8, q=4)
        for i in range(k): s = g.uniform(.15, .24); f = i / k; c = ['#a89c94', '#788098', '#c0a890'][i % 3]; m = (brocken_((s, s * .8, s * 1.1), 7893 + i, 8, c, stoff='stein') if S.art != 'q' else wuerfelstein(np.array([1, .8, 1.1]) * s, 7893 + i, c)).r(0, g.uniform(0, 360), 0); mi = (L0 + L1) / 2; z = g.uniform(-.28, .28); a.teil(m.t(mi, y + .07 + s * .7, z), (mi, y + .07 + s * .7, z), Gleichtakt('schimmern', slide=(L1 - L0) / 2 + .15, ph=f))
    a += leiste(rechteck(.9, 1.7), [(.10, y + .35), (.14, y + .40), (.10, y - .25), (-.12, y - .8), (-.12, y - .85)][::-1], 'eisen', EIS, .4).t(L1 + .45, 0, 0) if nah() else kasten_(.9, .9, 1.7, EIS, 1., None, 'eisen').t(L1 + .45, y - .6, 0)
    a += summe(trag((L1 + .45 + u * .4, 0, s * .8), (L1 + .45 + u * .4, y, s * .8), .14, EIS2) for u in (-1, 1) for s in (-1, 1)) + haufen(16, .75, .8, .4, (.10, .2), 7899, (FELS, FELS2, NAVY), stoff='stein').t(L1 + .45, 0, 0)
    a += rohr_([(x0 - 1.0, 1.7, .5), (x0 - 1.6, 1.7, .5), (x0 - 1.75, 1.4, .5), (x0 - 1.75, .1, .5)], .13, KUPFER, (12, 8, 5), 'metall', .8); uhr(a, (x0 + 1.04, 2.75, .45), .26, 90, 35, 0, 3)

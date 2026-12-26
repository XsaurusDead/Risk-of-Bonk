"""Tragwerk der Tiefen Hallen: Pfeiler, Bögen, Schienenviadukt, Zwergentor, Wächter, Quellkopf."""
from kern import *

@modell('Hallensaeule', 'Pfeiler der großen Halle', G, stufen=2, ao=.55, note='Gemauerter Pfeiler mit Stufensockel, Goldbändern, Runentafeln auf allen Seiten und weitem Kapitell, zwei Laternen an Auslegern. 12,0 m hoch, Schaft 2,4 × 2,4 m, Sockel 3,4 m, Kapitell 3,8 m')
def hallensaeule(a):
    R = rechteck(2.4, 2.4); a += leiste(R, [(.50, 0), (.50, .34), (.42, .42), (.42, .82), (.22, 1.02), (.10, 1.10)], c=SAND[1], deckel=SAND[2]) + goldband(rechteck(3.24, 3.24), .54, .16)
    a += block(2.4, 7.75, 2.4, 14, .82, 7600, hub=.075, deckel=False).t(0, 1.05, 0)
    a += leiste(R, [(.0, 8.75), (.14, 8.86), (.14, 9.10), (.42, 9.62), (.42, 10.05), (.70, 10.60), (.70, 11.35), (.62, 11.45), (.62, 12.0)], c=SAND[2], deckel=SAND[0])
    a += goldband(R, 1.22, .15, .06) + goldband(R, 8.52, .18, .07) + goldband(rechteck(2.4 + .84, 2.4 + .84), 9.72, .20, .03) + goldband(rechteck(3.8, 3.8), 11.18, .14, .03)
    for i, w in enumerate((0, 90, 180, 270)):
        z = 1.2 + .015; o = lambda m, w=w, z=z: m.t(0, 4.6, z).r(0, w, 0); runentafel(a, .86, 5.2, [(i * 3 + k) % 7 for k in range(6)], i, ort=o, puls=S.art != 'q' or i == 0)
        if nah(): a += rautenband(3.7, .50, d=.03).t(0, 10.98, 1.92).r(0, w, 0) if pc_() else M(); a += (raute_(.42, .42, d=.06).t(0, 7.86, z + .02) + edelstein(.15).t(0, 7.86, z + .03)).r(0, w, 0) if S.art != 'q' or i % 2 == 0 else M()
    for s in (-1, 1):   # Ausleger mit Laterne
        a += summe([gold(rechteck(.16, .34), [(0, 0), (0, .5)], deckel=GOLD).r(90, 0, 0).r(0, 90 * s, 0).t(s * 1.2, 5.6, .72)]) if nah() else M(); a += rohr([(s * 1.22, 5.55, .72), (s * 1.75, 5.72, .72), (s * 2.02, 5.50, .72)], .05, nq(je(voll=10, pc=7, q=4, pcf=3, qf=3)), 'metall', GOLD, .9); laterne_gross(a, (s * 2.02, 4.42, .72), 1.05)


@modell('Hallenbogen', 'Bogen zwischen zwei Pfeilern', G, stufen=2, ao=.5, boden=False, note='Eckiger Zwergenbogen für Pfeiler im Abstand von 10 m (Mitte zu Mitte): 7,8 m breit, Unterkante der Mitte 10,1 m, Oberkante 12,0 m, 1,5 m tief; Schlussstein mit pulsierendem Kristall, Zierband. Hängt zwischen den Kapitellen, darunter frei')
def hallenbogen(a):
    P = [(-3.9, 7.4), (-3.9, 8.3), (-2.7, 9.6), (-1.2, 10.15), (1.2, 10.15), (2.7, 9.6), (3.9, 8.3), (3.9, 7.4)]; d = 1.5; a += bogenband(P[1:-1], .72, d, 7610, feld=.70)
    innen = sg.Polygon([(x * 1.0, y + (.62 if 0 < i < 7 else 0)) for i, (x, y) in enumerate(P)]); F = sg.box(-3.9, 7.4, 3.9, 11.9).difference(sg.box(-3.9, 7.4, 3.9, 8.9).union(innen)); F = max(getattr(F, 'geoms', [F]), key=lambda g: g.area); a += platte_(F, d - .22, KERN if nah() else FUGE)
    if True:
        frei = lambda x0, x1, y0, y1: [(x0, x1, y0, y1)] if F.contains(sg.Point((x0 + x1) / 2, (y0 + y1) / 2)) else []
        Z = [(x0, x1, max(y0, np.interp(abs((x0 + x1) / 2), [0, 1.2, 2.7, 3.9], [10.7, 10.7, 10.15, 8.9]) if False else y0), y1) for x0, x1, y0, y1 in [(x0, x1, y0 + 8.9, y1 + 8.9) for x0, x1, y0, y1 in zellen(7.8, 3.0, 5, .80, 7615)] if F.contains(sg.Point((x0 + x1) / 2, (y0 + y1) / 2))]
        a += kissen(Z, d / 2 - .06, .06, 7616, SAND) + kissen(Z, d / 2 - .06, .06, 7617, SAND).r(0, 180, 0)
    a += leiste(rechteck(7.8, d), [(.0, 11.62), (.16, 11.74), (.16, 12.0)], c=SAND[2], deckel=SAND[0])
    for w in (0, 180): a += rautenband(7.6, .42, d=.04).t(0, 11.40, d / 2 + .02).r(0, w, 0); o = lambda m, w=w: m.t(0, 10.52, d / 2 + .08).r(0, w, 0); a += o(raute_(.52, .52, d=.08)) if nah() else M(); e = o(edelstein(.24)); a.teil(e, tuple(e.P.mean(0)), pulst(.05, 3)) if nah() else None
    if nah(): a += grosskette((0, 10.2, 0), .8, .24, dick=.030)


def _deck(a, L, y, seed, schienen=True, breit=1.70):
    """Fahrbahn des Viadukts: Gesims, Platten, Gleis, Brüstung mit Goldkante."""
    a += leiste(rechteck(L, 2 * breit), [(0, y - .55), (.02, y - .50), (.20, y - .30), (.20, y - .02)], c=SAND[2], deckel=BASALT[2] if fern() else SAND[1])
    if nah():
        for s in (-1, 1): a += rautenband(L, .24, d=.03).r(0, 0 if s > 0 else 180, 0).t(0, y - .16, s * (breit + .20))
        a += kissen(zellen(L, 2 * breit - .5, 4, .95, seed), 0, .035, seed, SAND, .03, tief=.6).r(-90, 0, 0).t(0, y - .01, breit - .25)
    if schienen: a += gleis_(L, y)
    for s in (-1, 1): z = s * (breit - .02); a += (block(L, .62, .26, 2, .85, seed + 5 + s, hub=.04, seiten='vh', deckel=False) if nah() else kasten_(L, .62, .26, SAND[0])).t(0, y, z) + leiste(rechteck(L, .26), [(.05, y + .60), (.07, y + .66), (.07, y + .74), (0, y + .80)], c=SAND[2], deckel=SAND[2]).t(0, 0, z)


@modell('Viadukt_Bogen', 'Schienenviadukt: Bogen 8 m', G, stufen=2, ao=.5, note='Gemauerter Bogen mit Gleis, 8,0 m lang entlang x, reiht sich lückenlos. Fahrbahn auf y = 6,00, zwischen den Brüstungen 3,1 m breit, begehbar; Durchfahrt darunter 6,2 m breit, 4,9 m hoch; 3,8 m tief')
def viadukt_bogen(a):
    d = 3.4; P = zwergenbogen(3.1, 4.9, 1.7); O = [(-3.1, 0, 3.1, 4.9, 1.7)]
    if fern(): a += summe(kasten_(.9, 5.6, d, FUGE).t(s * 3.55, 0, 0) + platte_(sg.Polygon([(s * 3.1, 3.2), (s * 3.1, 4.9), (s * 1.4, 4.9)]), d, FUGE) for s in (-1, 1)) + kasten_(6.2, .7, d, FUGE, boden=True).t(0, 4.9, 0) + summe(wandstueck(8, 5.5, 11, .80, 7620 + w, O=[(-3.75, -.1, 3.75, 5.5, 1.95)], z=d / 2).r(0, w, 0) for w in (0, 180)) + bogenband(P, .66, d + .16, 7625, SAND[::-1], .72)
    else:
        a += platte_(sg.box(-4, 0, 4, 5.6).difference(sg.Polygon([(x * 1.04, y * 1.02 if y else -.1) for x, y in P])), d - .14, KERN, seiten='vh'); O2 = [(-3.75, -.1, 3.75, 5.5, 1.95)]
        for w in (0, 180): a += wandstueck(8, 5.5, 11, .80, 7620 + w, O=O2, z=d / 2 - .07).r(0, w, 0)
        a += bogenband(P, .66, d + .06, 7625, SAND[::-1], .72)
    for w in (0, 180): o = lambda m, w=w: m.t(0, 5.22, d / 2 + .12).r(0, w, 0); a += o(raute_(.40, .40, d=.08) + edelstein(.17, 'licht', '#ffc060')) if nah() else M()
    for s in (-1, 1): a += leiste(rechteck(.94, d), [(.14, 0), (.14, .42), (.02, .60)], c=SAND[1], deckel=SAND[1]).t(s * 3.53, 0, 0) if nah() else M()
    _deck(a, 8, 6.0, 7630)
    for s in (-1, 1): laterne_gross(a, (0, 6.80, s * 1.68), .85) if S.art != 'qf' else None


@modell('Viadukt_Turm', 'Schienenviadukt: Torturm', G, stufen=2, ao=.5, note='Starker Pfeiler mit Tor über dem Gleis, 4,0 m lang entlang x, zwischen zwei Bögen zu setzen. Fahrbahn auf y = 6,00, Durchgang 2,9 m breit, 3,9 m hoch, begehbar; vier Banner wehen, oben drehen sich zwei Zahnräder; 12,6 m hoch')
def viadukt_turm(a):
    d = 4.2; a += block(4, 5.5, d, 10, .85, 7640, hub=.08, deckel=False) + leiste(rechteck(4, d), [(.22, 0), (.22, .5), (.0, .74)], c=SAND[1]); _deck(a, 4, 6.0, 7645)
    P = zwergenbogen(1.45, 3.9, .9)
    for sz in (-1, 1): a += block(4, 4.4, .62, 8, .8, 7650 + sz, hub=.06, deckel=False).t(0, 6.0, sz * 1.78)
    O = sg.box(-2.1, 2.9, 2.1, 5.0).difference(sg.Polygon([(x * 1.06, y * 1.03 if y else -.1) for x, y in P]))
    for sx in (-1, 1):   # Stirnseiten mit Zwergenbogen, quer zum Gleis
        t = platte_(O, .5, KERN if nah() else SAND[0]) + (bogenband(P[1:-1], .55, .62, 7660 + sx, feld=.6, tief=pc_()) if nah() else M()); a += t.r(0, 90, 0).t(sx * 1.7, 6.0, 0)
    a += block(4, 1.1, d, 2, .8, 7670, hub=.07, deckel=False).t(0, 10.35, 0) + leiste(rechteck(4, d), [(0, 11.3), (.24, 11.5), (.24, 11.8), (.16, 11.86)], c=SAND[2], deckel=SAND[1]) + goldband(rechteck(4.44, d + .44), 11.55, .15)
    for x in (-1.5, 0, 1.5):
        for z in (-1.9, 1.9): a += leiste(rechteck(.7, .5), [(0, 11.8), (0, 12.35), (-.1, 12.6)], c=SAND[2], deckel=SAND[2]).t(x, 0, z)
    for sz in (0, 180):   # Banner und Zahnräder außen
        for x in (-1.15, 1.15):
            b = flaeche(lambda u, v: np.stack([(u - .5) * .82, -v * 2.9 - .20 * (1 - np.abs(u * 2 - 1)) * (v > .93), .03 * np.sin(u * 9 + v * 4)], -1), nq(je(voll=8, pc=6, q=4)), nq(je(voll=14, pc=9, q=5)), 'samt', GRUENT, minu=3, minv=3, beid=True); g_ = nah() and raute_(.26, .34, d=.02).t(0, -1.4, .035)
            t = b + (g_ or M()); a += (kasten_(1.0, .07, .07, GOLD, 1., None, 'metall').t(x, 10.18, d / 2 + .10)).r(0, sz, 0); t = t.t(x, 10.18, d / 2 + .11).r(0, sz, 0)
            if fern(): a += t
            else: a.tuch(t, .07, 2, (0, 0, 1) if sz == 0 else (0, 0, -1))
        if nah():
            z1 = zahnrad(.52, 14, .12, KUPFER, 5).t(-.36, 10.85, d / 2 + .10).r(0, sz, 0); z2 = zahnrad(.37, 10, .12, GOLD, 4, ph=18).t(.53, 10.85, d / 2 + .10).r(0, sz, 0); s = 1 if sz == 0 else -1; p1, p2 = A3(-.36 * s, 10.85, s * (d / 2 + .1)), A3(.53 * s, 10.85, s * (d / 2 + .1)); a.teil(z1, tuple(p1), T_.Gleichtakt('starr', spin=5, axis=(0, 0, 1))); a.teil(z2, tuple(p2), T_.Gleichtakt('starr', spin=-7, axis=(0, 0, 1)))
    for s in (-1, 1): laterne_gross(a, (s * 2.12, 8.1, 0), .7) if False else None


@modell('Viadukt_Treppe', 'Schienenviadukt: Ende mit Treppe', G, stufen=2, ao=.5, note='Abschluss des Viadukts: 2,0 m Fahrbahn auf y = 6,00 mit Prellbock, dann breite Treppe nach +x hinab auf den Boden. Schließt mit x = −5,0 an einen Bogen an. Begehbar: y = 6,00 bis x = −3,0, dann y = 6,00 − 0,75 · (x + 3,0) bis x = 5,0; 2,8 m breit, 10,4 m lang')
def viadukt_treppe(a):
    d = 3.4; hang = lambda x: 6.0 - .75 * max(0, x + 3.0); n = je(voll=24, pc=24, q=12, pcf=6, qf=6)
    F = sg.Polygon([(-5, 0), (5.1, 0), (-2.95, 5.95), (-5, 5.95)]); a += platte_(F, d - .12, KERN if nah() else FUGE)
    for w in (0, 180):
        s = 1 if w == 0 else -1; ob = lambda x, s=s: max(.0, hang(x * s) - .05); Z = [z for z in zellen(10, 6, 12, .82, 7680 + w) if z[2] < ob((z[0] + z[1]) / 2) - .06]
        a += kissen(Z, d / 2 - .06, .07, 7681 + w, SAND, oben=ob).r(0, w, 0)
        a += rahmen([(-5, 6.0), (-3.0, 6.0), (5.0, 0)], [(0, -.02), (0, .16), (.62, .16), (.70, .20), (.82, .20), (.82, -.22), (.0, -.22)], 'stein', SAND[2], seite=1).t(0, 0, s * (d / 2 - .02))
        if nah(): a += rahmen([(-5, 6.0), (-3.0, 6.0), (5.0, 0)], [(.24, .0), (.24, .05), (.38, .05), (.38, .0)], 'metall', GOLD, .9, enden=False).t(0, 0, s * (d / 2 - .02) + (.16 if s > 0 else -.27))
    for i in range(n): h = 6.0 / n; x = -3.0 + 8.0 / n * (i + .5); y = 6.0 - h * (i + 1); a += leiste(rechteck(8.0 / n + .04, 2.9), [(0, y - (.3 if nah() else .1)), (0, y + h - .05), (.03, y + h - .04), (.03, y + h)][:4 if pc_() else 2] if pc_() else [(0, y - .2), (0, y + h)], c=SAND[i % 4], deckel=SAND[(i + 2) % 4]).t(x, 0, 0)
    a += gleis_(1.9, 6.0).t(-4.05, 0, 0) + kasten_(2.0, .06, 2.9, SAND[1], 1., SAND[1]).t(-4, 5.95, 0)
    a += summe(kante((-3.35, 6.0, s * .45), (-3.35, 6.9, s * .45), .2, .2, DUNKEL, f=0) for s in (-1, 1)) + kante((-3.38, 6.72, -.85), (-3.38, 6.72, .85), .26, .22, '#e8b0a0', n=(1, 0, 0), f=0)
    for s in (-1, 1):
        a += leiste(rechteck(.62, .62), [(.10, 0), (.10, .3), (0, .4), (0, 1.5), (.10, 1.6), (.10, 1.78)], c=SAND[2], deckel=SAND[2]).t(5.05, 0, s * 1.72) + goldband(rechteck(.62, .62), .62, .1).t(5.05, 0, s * 1.72); laterne_gross(a, (5.05, 1.78, s * 1.72), 1.0)


@modell('Zwergenwaechter', 'Steinerner Wächter', G, stufen=2, ao=.35, note='Riesige Statue eines Zwergenkönigs auf seinem Kriegshammer, die Augen und Runen glimmen; Runentafel am Sockel. 9,9 m hoch, Sockel 4,2 × 3,6 m')
def zwergenwaechter(a):
    _waechter(a, je(voll=21000, pc=13000, q=4600, pcf=1500, qf=900), 1.86, 1.35)
def _waechter(a, n, s, h, ort=None):
    ort = ort or (lambda m: m); f, l = statue('Koenig', n, 1.56, s); mitte = -.96 * s
    a += ort(f.t(0, h, mitte))
    if len(l.P):
        l = ort(l.t(0, h, mitte))
        if fern(): a += l
        else: a.teil(l, tuple(l.P.mean(0)), pulst(.004, 2))
    R = rechteck(2.2 * s, 1.75 * s); a += ort(leiste(R, [(.12, 0), (.12, .28), (.0, .40), (0, h - .30), (.10, h - .22), (.10, h)], c=SAND[1], deckel=SAND[2]) + goldband(R, .46, .10) + goldband(rechteck(2.2 * s + .2, 1.75 * s + .2), h - .18, .10, .03)); runentafel(a, 1.5 * s, (h - .3) * .52, (2, 5, 1, 4, 6), 3, ort=lambda m: ort(m.t(0, h * .54, .875 * s)))


@modell('Zwergentor', 'Tor der Zwergenhallen', G, stufen=2, ao=.45, note='Riesiges Tor mit zwei steinernen Wächtern, goldbeschlagenen Flügeln (stehen offen), laufendem Räderwerk über dem Sturz, Runen und Feuerschalen. 16 m breit, 12,8 m hoch, 5 m tief (dazu 2,6 m Flügel nach hinten). Begehbar: Durchgang 4,6 m breit, 6,4 m hoch, entlang z')
def zwergentor(a):
    b, h, k = 2.3, 6.4, 1.5; P = zwergenbogen(b, h, k); d = 2.2; H = 11.2; W = 6.0
    if fern(): a += summe(kasten_(W - b, H, d, FUGE).t(s * (W + b) / 2, 0, 0) for s in (-1, 1)) + kasten_(2 * b, H - h, d, FUGE, boden=True).t(0, h, 0) + summe(platte_(sg.Polygon([(s * b, h - k), (s * b, h), (s * (b - k), h)]), d, FUGE) for s in (-1, 1)) + summe(wandstueck(2 * W, H, 18, .95, 7700 + (w > 0), O=[(-b - .75, -.1, b + .75, h + .7, k + .3), (-2.0, h + .9, 2.0, h + 3.6, 0)][:1 if w else 2], z=d / 2).r(0, w, 0) for w in (0, 180))
    else:
        a += platte_(sg.box(-W, 0, W, H).difference(sg.Polygon([(x * 1.05, y * 1.02 if y else -.1) for x, y in P])), d - .16, KERN, seiten='vhr'); O = [(-b - .75, -.1, b + .75, h + .7, k + .3), (-2.0, h + .9, 2.0, h + 3.6, 0)]
        a += wandstueck(2 * W, H, 18, .95, 7700, O=O, hub=.09, z=d / 2 - .08) + wandstueck(2 * W, H, 18, .95, 7701, O=O[:1], hub=.09, z=d / 2 - .08).r(0, 180, 0)
        for s in (-1, 1): a += wandstueck(d - .2, H, 18, .95, 7702 + s, hub=.07, z=W - .06).r(0, 90 * s, 0)
    a += bogenband(P, .62, d + .30, 7705, SAND[::-1], .80); a += rahmen(P, [(.62, .0), (.62, .20), (.78, .24), (.92, .20), (.92, .0)], 'metall', GOLD, .9).t(0, 0, d / 2) + (rahmen(P, [(.98, .0), (.98, .34), (1.26, .34), (1.26, .0)], 'stein', SAND[2]).t(0, 0, d / 2) if nah() else M())
    a += leiste(rechteck(2 * W, d), [(0, H - .1), (.25, H + .2), (.25, H + .55), (.55, H + .95), (.55, H + 1.3)], c=SAND[2], deckel=SAND[0]) + goldband(rechteck(2 * W + .5, d + .5), H + .26, .22, .04)
    for x in np.linspace(-5.4, 5.4, 7): a += leiste(rechteck(.95, 1.5), [(0, H + 1.3), (0, H + 1.75), (-.18, H + 2.0)], c=SAND[1], deckel=SAND[2]).t(x, 0, 0) if nah() else M()
    if nah(): a += rautenband(2 * W, .60, d=.05).t(0, H - .42, d / 2 + .02)
    # Räderwerk in der Nische über dem Sturz
    y0 = h + 2.25; a += kasten_(4.0, 2.7, .10, NACHT, 1., None, 'eisen').t(0, h + .9, d / 2 - .06) + rahmen([(-2, h + .9), (2, h + .9), (2, h + 3.6), (-2, h + 3.6)], [(0, .0), (0, .22), (.20, .26), (.26, .0)], 'metall', GOLD, .9, zu=True, seite=-1).t(0, 0, d / 2)
    def rd(r, z, x, y, dr, ph, c, dz=0): m = zahnrad(r, z, .16, c, je(voll=6, pc=6, q=4, pcf=0, qf=0), ph=ph).t(x, y, d / 2 + .13 + dz); a.teil(m, (x, y, d / 2 + .13 + dz), T_.Gleichtakt('starr', spin=dr, axis=(0, 0, 1))) if nah() else a.__iadd__(m)
    rd(.90, 24, 0, y0, 2, 0, KUPFER); rd(.45, 12, -1.35, y0, -4, 15, EIS2); rd(.45, 12, 1.35, y0, -4, 15, EIS2); e = edelstein(.30).t(0, y0, d / 2 + .26); a.teil(e, (0, y0, d / 2 + .3), pulst(.06, 3)) if nah() else a.__iadd__(e)
    # Runen an den Pfosten
    for s in (-1, 1):
        runentafel(a, .72, 4.4, [(k_ * 2 + (s > 0)) % 7 for k_ in range(6)], 5 + s, ort=lambda m, s=s: m.t(s * 4.05, 8.0, d / 2 + .03) if False else m.t(s * 5.2, 8.6, d / 2 + .03).t(0, 0, 0))
        _waechter(a, je(voll=15000, pc=8000, q=2600, pcf=900, qf=600), 1.20, 1.05, ort=lambda m, s=s: m.t(s * 4.75, 0, d / 2 + 1.05 + .10))
        # Feuerschale
        x, z = s * 7.35, d / 2 + .9; Q = vieleck(6, .42); a += leiste(Q, [(.12, 0), (.12, .22), (-.10, .40), (-.14, 1.30), (.16, 1.62), (.20, 1.80), (.04, 1.80), (-.06, 1.62)], c=SAND[2], deckel='#3a3034').t(x, 0, z) + goldband(vieleck(6, .60), 1.66, .10).t(x, 0, z); a += glutkohle((x, 1.66, z), .34, 40, 7720 + s, (.05, .09)); feuer(a, (x, 1.62, z), .26, 1.0, 7, 7722 + s)
        # Flügel: offen nach hinten geschwenkt
        T = sg.Polygon([(0, .06), (b - .04, .06), (b - .04, h - .06), (k - .02, h - .06), (0, h - k - .02)]); t = platte_(T, .20, NACHT, 'eisen', .35); R = [(.0, .06), (b - .04, .06), (b - .04, h - .06), (k - .02, h - .06), (0, h - k - .02)]
        for w in (0, 180) if nah() else ():
            q = rahmen(R, [(-.0, .0), (.0, .07), (.17, .07), (.17, .0)], 'metall', GOLD, .9, zu=True, seite=1).t(0, 0, .10) + summe(rautenband(b - .42, .34, d=.04).t(b / 2, y, .13) for y in (1.0, 3.0, 4.7)[:3 if pc_() else 1]) + raute_(.72, .82, d=.09).t(b / 2, 2.02, .10) + raute_(.55, .62, d=.09).t(b / 2, 3.86, .10) + edelstein(.22).t(b / 2, 2.02, .12); q = q if w == 0 else (lambda m: (setattr(m, 'P', m.P * [1, 1, -1]), setattr(m, 'N', m.N * [1, 1, -1]), setattr(m, 'F', m.F[:, ::-1]), m)[-1])(q.kopie()); t = t + q
        t = t.r(0, 74, 0) if s < 0 else (lambda m: (setattr(m, 'P', m.P * [-1, 1, 1]), setattr(m, 'N', m.N * [-1, 1, 1]), setattr(m, 'F', m.F[:, ::-1]), m)[-1])(t.r(0, 74, 0).kopie()); a += t.t(s * b, 0, -d / 2 + .15)
    a += leiste(rechteck(4.6, d + 1.2), [(0, 0), (0, .03)], c=SAND[1], deckel=SAND[1]) if nah() else M()


@modell('Quellkopf', 'Brunnen des Quellkopfs', G, stufen=2, ao=.4, note='Riesiger gehörnter Zwergenkopf aus Stein speit Wasser in ein achteckiges Becken mit Goldrand; Augen glimmen türkis, Ringe laufen. 6,4 m breit, 6,3 m hoch, 6,8 m tief, Rückseite an die Wand (z = −2,4). Becken 0,75 m hoch')
def quellkopf(a):
    f, l = statue('Ofen', je(voll=20000, pc=13000, q=4600, pcf=1500, qf=900), 1.14, 1.16, auge=('aqua', AQ2)); z = -1.35; a += f.t(0, .55, z)
    if len(l.P): l = l.t(0, .55, z); a.teil(l, tuple(l.P.mean(0)), pulst(.004, 2)) if nah() else a.__iadd__(l)
    a += block(6.2, 1.7, 1.0, 3, .9, 7740, hub=.08, seiten='vlr').t(0, 0, -1.9) + kasten_(3.6, 1.9, .3, '#1c3038', 1., None).t(0, 1.0, -1.35) + block(4.6, 3.3, .7, 4, .9, 7742, hub=.08, seiten='vlr').t(0, 1.7, -2.0)
    Q = vieleck(8, 2.55, 22.5); a += leiste(Q, [(.30, 0), (.30, .16), (.12, .26), (.12, .52), (.26, .60), (.26, .75), (-.10, .75), (-.10, .20)], c=SAND[2]).t(0, 0, 1.55) + goldband(vieleck(8, 2.67, 22.5), .30, .16, .03).t(0, 0, 1.55)
    a += wasser(sg.Polygon([(x, z_ + 1.55) for x, z_ in vieleck(8, 2.46, 22.5)]), .58, 7745)
    gussstrahl(a, [(0, 2.05, -1.0), (0, 2.02, -.35), (0, 1.55, .30), (0, .58, .62)], .85, 7746, blasen=6, farben=['#f4ffff', '#a4f0f4', '#48bccc', '#2890a8'], stoff='aqua', tropf=('#f4ffff', '#c8fbff')); ringe(a, (0, .60, .85), (.75, 1.15, 1.6))
    if nah():
        g = rng(7750)
        for i in range(je(voll=16, pc=12, q=4)): w = g.uniform(0, TAU); r = g.uniform(.3, .75); s = g.uniform(.05, .09); p = (np.cos(w) * r, .66, .62 + np.sin(w) * r * .7); a.teil(kugel(s, voll_(je(voll=8, pc=6, q=4)), 'weiss', '#f4ffff').stoff('aqua').t(*p), p, Motion('fontaene', smax=.5, ph=i * .13 % 1, bob_c=12) if False else funkelt(.45, 9 + i % 4, ph=i * .137 % 1))
        a += summe(druse([(s * 2.75, .0, -1.0, .13, 1.1, 10, 40 * s), (s * 2.95, 0, -.7, .09, .7, 22, 60 * s), (s * 2.55, 0, -.75, .08, .55, 24, -20 * s)], 7760 + s) for s in (-1, 1))

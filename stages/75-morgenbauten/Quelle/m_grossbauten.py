"""Große Bauten: Feldkapelle, Steinbogenbrücke, Wassermühle."""
from kern import *
from kern import _brocken


def buntglas(b, h, seed=1, farben=('#ff5a48', '#ffc83c', '#4ca8ff', '#58d088', '#b868ff', '#ff8ac8', '#fff0b0'), spitz=.55):
    """Spitzbogenfenster aus Buntglas (Mitte unten im Ursprung, Fläche xy): Rauten und eine Rosette, Bleiruten; von beiden Seiten zu sehen."""
    g = rng(seed); r = b / 2; hb = h - r * 1.15; bog = [(np.cos(t) * r * (1 - .0), hb + np.sin(t) * r * 1.15 + (.10 * r * np.sin(t) ** 6)) for t in np.linspace(0, np.pi, je(voll=17, pc=13, q=11, pcf=5, qf=4))]; F = sg.Polygon([(-r, 0), (r, 0)] + bog); m = M()
    if fern(): return beide(schein(_flach(F), farben[1]), .95)
    n = je(voll=5, pc=4, q=3); ny = int(round(h / (b / n) * .72)); z = b / n; zh = h / ny; Z = []
    ro = sg.Point(0, hb + r * .10).buffer(r * .56, 5)
    for j in range(ny + 1):
        for i in range(n + 1):
            x, y = -r + z * (i + .5 * (j % 2)), zh * j; q = sg.Polygon([(x - z / 2, y), (x, y - zh), (x + z / 2, y), (x, y + zh)]).intersection(F).difference(ro)
            for t in getattr(q, 'geoms', [q]):
                if t.geom_type == 'Polygon' and t.area > 1e-4: Z.append((t, farben[int(g.integers(len(farben)))]))
    k = je(voll=8, pc=8, q=6)
    for i in range(k): w0, w1 = TAU * i / k, TAU * (i + 1) / k; t = sg.Polygon([(np.cos(w0) * r * .16, hb + r * .10 + np.sin(w0) * r * .16)] + [(np.cos(w) * r * .56, hb + r * .10 + np.sin(w) * r * .56) for w in np.linspace(w0, w1, 4)] + [(np.cos(w1) * r * .16, hb + r * .10 + np.sin(w1) * r * .16)]); Z.append((t, farben[(i % 2) * 2]))
    Z.append((sg.Point(0, hb + r * .10).buffer(r * .16, 3), farben[1]))
    for t, c in Z: m = m + schein(_flach(t.buffer(-.004) if t.buffer(-.004).geom_type == 'Polygon' and not t.buffer(-.004).is_empty else t), c)
    m = beide(m, .97)
    if S.art != 'q':
        L = set()
        for t, _ in Z:
            Q = np.array(t.exterior.coords)
            for a, b_ in zip(Q[:-1], Q[1:]): L.add(tuple(sorted([tuple(np.round(a, 2)), tuple(np.round(b_, 2))])))
        for a, b_ in L:
            if np.hypot(a[0] - b_[0], a[1] - b_[1]) > .03: m = m + _stab(a, b_)
    return m


def rosette(r, farben=('#ff5a48', '#4ca8ff', '#ffc83c', '#58d088'), n=8):
    """Runde Fensterrose, Mitte im Ursprung."""
    m = schein(_flach(sg.Point(0, 0).buffer(r * .26, 4)), '#ffe08a')
    for i in range(n):
        w0, w1 = TAU * i / n + .03, TAU * (i + 1) / n - .03; bo = lambda q, a, b, k: [(np.cos(w) * r * q, np.sin(w) * r * q) for w in np.linspace(a, b, k)]; m = m + schein(_flach(sg.Polygon(bo(.30, w0, w1, 2) + bo(.66, w1, w0, 3))), farben[i % 2]) + schein(_flach(sg.Polygon(bo(.70, w0 + .2, w1 + .2, 3) + bo(.98, w1 + .2, w0 + .2, 4))), farben[2 + i % 2])
    return m


def _stab(a, b, w=.010, z=.012, c='#4a4658'):
    """Bleirute als flache Leiste, vorn und hinten."""
    a, b = np.asarray(a, float), np.asarray(b, float); t = (b - a) / np.linalg.norm(b - a); n = np.array([-t[1], t[0]]) * w; Q = np.array([a - n, b - n, b + n, a + n]); P = np.r_[np.c_[Q, np.full(4, z)], np.c_[Q, np.full(4, -z)]]
    return M(P, np.r_[np.tile([0, 0, 1.], (4, 1)), np.tile([0, 0, -1.], (4, 1))], uv('metall', P[:, 0], P[:, 1], 0, .3), np.tile(lin(c), (8, 1)), None, np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6]]))


def _flach(F): m = platte_(F, .001, '#ffffff', 'weiss'); k = np.flatnonzero((m.N[:, 2] > .5)[m.F].all(1)); m.F = m.F[k]; m.K = m.K[k]; return m


def gewaende(b, h, d=.5, seed=1, c='#e8dcc4'):
    """Steinrahmen um ein Buntglasfenster."""
    r = b / 2 + .07; hb = h - b / 2 * 1.15; P = [(-r, -.04, 0), (-r, hb, 0)] + [(-np.cos(t) * r, hb + np.sin(t) * r * 1.15, 0) for t in np.linspace(.25, np.pi - .25, je(voll=11, pc=9, q=8, pcf=3, qf=3))] + [(r, hb, 0), (r, -.04, 0)]
    m = M()
    for p, q in zip(P[:-1], P[1:]): m = m + holz(p, q, .16, d, c, stoff='stein', f=.012 if pc_() else 0)
    return m + quader(b + .44, .12, d + .16, 'stein', .02 if pc_() else 0, 0, c).t(0, -.09, .03)


# ================================================================ Feldkapelle
@modell('Kapelle', 'Feldkapelle', G, stufen=2, ao=.45, note='Bruchsteinkapelle mit Buntglasfenstern, Schindeldach und Glockenturm; die Glocke schwingt, innen Bänke, Altar mit Kerzen, Teppich und Blumen. Begehbar, Tür 1,4 × 2,6 m, Boden 0,14 m')
def kapelle(a):
    g = rng(7500); W, L, H = 2.75, 4.4, 6.0; d = .42; ye = 3.35; dach, gf = ziegelhaube(W, L, H, ye, D_TUERKIS, 1, .50, .42, 17, 9); a += dach; PU = ('#f8eedc', '#dcc8a4'); fb, fh, fy = .92, 2.05, .95
    gieb = lambda x: gf(x) - .12
    a += bruchwand(2 * W, ye, d, 7501, [(-.72, 0, .72, 1.95, .72)], giebel=gieb, putz=PU).t(0, 0, L - d / 2) + bruchwand(2 * W, ye, d, 7502, [(-.62, 1.5, .62, 3.4, .70)], giebel=gieb, putz=PU).r(0, 180, 0).t(0, 0, -L + d / 2)
    Z = [-2.75, -.45, 1.85]
    for s in (-1, 1): a += bruchwand(2 * L - 2 * d, ye - .05, d, 7503 + s, [((z * -s) - fb / 2, fy, (z * -s) + fb / 2, fy + fh - fb * .575, fb * .575) for z in Z], putz=PU).r(0, 90 * s, 0).t(s * (W - d / 2), 0, 0)
    for s in (-1, 1):
        for k, z in enumerate(Z): a += (buntglas(fb, fh, 7510 + k + 3 * (s > 0)) + gewaende(fb, fh, d + .06)).r(0, 90 * s, 0).t(s * (W - d / 2), fy, z)
        for z in (-3.95, -1.6, .7, 3.95):   # Strebepfeiler
            if not fern(): a += sum((_brocken((.24 - .05 * i, .54, .24), 7530 + int(z * 10) + i, je(voll=12, pc=7, q=6), 30, 3, .04, (.95, 1.06), .016, ST[i % 4], moos=MOOS, mh=.9, nmin=2).t(s * (W + .16 - .05 * i), .50 + i * 1.02, z) for i in range(3)), M()) + quader(.46, .10, .56, 'stein', .02 if pc_() else 0, 0, '#dccdb4').r(0, 0, -s * 24).t(s * (W + .14), 3.05, z)
            else: a += quader(.4, 3.0, .45, 'stein', 0, 1, ST[1]).t(s * (W + .12), 1.5, z)
    a += (buntglas(1.24, 2.60, 7519) + gewaende(1.24, 2.60, d + .06)).t(0, 1.5, -L + d / 2)
    a += bogensteine(0, 1.95, .72, .72, d + .10, 7540, 11, .26, ['#e8dcc4', '#d8c8ac', '#f4ead4'], L - d / 2, 1.95, .24) + rosette(.46).t(0, 4.08, L + .03) if nah() else M()
    if nah(): a += rohr([(np.cos(t) * .50, 4.08 + np.sin(t) * .52, L + .02) for t in np.linspace(0, TAU, je(voll=33, pc=21, q=12))[:-1]], .07, 7, 'stein', '#e8dcc4', geschlossen=True)
    a += ecksteine(W, L, ye - .05, d, 7590)
    # Türflügel, nach innen geöffnet
    for s in (-1, 1): t = tuer(.70, 1.95, '#f07058', 0, n=3); t = t if s < 0 else t.r(0, 180, 0).t(0, 0, 0); a += t.r(0, s * 74, 0).t(s * .70, .14, L - d - .02)
    a += klotz((1.15, .10, .45), 7545, 10, '#c8b8a4', moos=MOOS, mh=1.2).t(0, .02, L + .42) + klotz((.95, .10, .28), 7546, 10, '#d8c8b0').t(0, .10, L + .20)
    # Boden: Steinplatten, Teppichläufer
    a += quader(2 * W - .3, .20, 2 * L - .3, 'stein', 0, None, '#a89c94', tl=99, skal=.3).t(0, .02, 0)
    if nah():
        nx, nz = je(voll=6, pc=6, q=3), je(voll=10, pc=10, q=5); bx, bz = (2 * W - 2 * d) / nx, (2 * L - 2 * d) / nz
        for i in range(nx):
            for j in range(nz): a += quader(bx - .02, .04, bz - .02, 'stein', .006 if S.art == 'voll' else 0, None, ['#d8ccbc', '#c4b4a8', '#e4dac8', '#b8aca8'][int(g.integers(4))], bs=1).t(-W + d + bx * (i + .5), .125, -L + d + bz * (j + .5))
        a += quader(1.05, .014, 2 * L - 2.0, 'samt', 0, 2, '#c03848', bs=1).t(0, .152, .3); a += sum((quader(.05, .016, 2 * L - 2.0, 'samt', 0, 2, GOLD, bs=1).t(s * .46, .153, .3) for s in (-1, 1)), M())
        # Bänke
        for z in (2.2, 1.1, 0., -1.1):
            for s in (-1, 1):
                x = s * 1.42; a += quader(1.55, .05, .38, 'eiche', .012 if pc_() else 0, 0, MITTEL).t(x, .56, z) + quader(1.55, .42, .045, 'eiche', .012 if pc_() else 0, 0, HELL).r(-8, 0, 0).t(x, .84, z + .20)
                for q in (-.72, .72): a += quader(.055, .95, .46, 'eiche', .012 if pc_() else 0, 1, DUNKEL).t(x + q, .60, z + .03)
    # Altar mit Tuch, Kerzen, Blumen, goldener Sonne
    if nah():
        a += quader(2.6, .16, 1.5, 'stein', .02 if pc_() else 0, 0, '#d8ccbc').t(0, .20, -3.25) + quader(1.7, .82, .70, 'stein', .03 if pc_() else 0, 0, '#e8dcc4').t(0, .69, -3.35) + quader(1.95, .10, .86, 'stein', .02 if pc_() else 0, 0, '#f4ead4').t(0, 1.14, -3.35)
        tu = flaeche(lambda u, v: np.stack([(u - .5) * 1.1 * (1 + .0 * v), 1.20 - np.maximum(0, v - .5) * 1.1, -3.35 - .43 + np.minimum(v, .5) * 1.76 + .015 * np.sin(u * 22) * np.maximum(0, v - .5) * 2], -1), nq(je(voll=30, pc=16, q=7)), nq(je(voll=14, pc=8, q=5)), 'samt', CREME, minu=7, minv=5); a += tu
        a += stern(.14, .012, 8, GOLD).t(0, .98, -2.885)
        for i, (x, h) in enumerate(((-.78, .30), (-.62, .20), (.62, .20), (.78, .30))): kerze(a, x, 1.19, -3.45, h, .030, '#fffaf0', .11, i)
        v = krug(.10, .24, TUERKIS, CREME, False).t(0, 1.20, -3.42); B = sum((blume_((np.cos(i * 2.4) * .04, 1.40, -3.42 + np.sin(i * 2.4) * .04), [('#e05080', '#ffb0c8'), ('#f0e8e0', '#ffffff'), ('#f0a020', '#ffe080')][i % 3], .22, .06, i, blatt=2) for i in range(je(voll=9, pc=7, q=4))), M()); a += v + B
        for s in (-1, 1): sl = laterne_klein(TUERKIS); a.teil(sl.r(0, 180 + s * 90, 0).t(s * (W - d - .30), 2.65, -1.55), (s * (W - d - .30), 2.65, -1.55), pendelt(2.5, 3, (0, 0, 1), ph=.3 * s % 1)); a.licht.append((s * (W - d - .30), 2.45, -1.55))
        for z in (-2.2, .3, 2.8): a += holz((-W + d, 3.30, z), (W - d, 3.30, z), .20, .18, MITTEL) + (holz((0, 3.35, z), (0, H - .35, z), .15, .13, MITTEL) if pc_() else M())
    # Glockenturm auf dem First vorn
    T = Samm(); b = .82; y0 = 4.75
    T += quader(2 * b, 1.25, 2 * b, 'eiche', .02 if pc_() else 0, 1, MITTEL, tl=.6).t(0, y0 + .35, 0)
    if pc_(): T += sum((quader(2 * b / 5 - .012, 1.22, .04, 'eiche', .008, 1, [HELL, MITTEL][i % 2], bs=1).t(-b + 2 * b / 5 * (i + .5), y0 + .35, b + .01).r(0, 90 * k, 0) for k in range(4) for i in range(5)), M())
    T += quader(2 * b + .22, .14, 2 * b + .22, 'eiche', .02 if pc_() else 0, 0, HELL).t(0, y0 + 1.02, 0)
    for sx in (-1, 1):
        for sz in (-1, 1): T += holz((sx * (b - .08), y0 + 1.05, sz * (b - .08)), (sx * (b - .08), y0 + 2.45, sz * (b - .08)), .15, .15, HELL)
    if nah():
        for k in range(4): T += (holz((-b + .1, y0 + 1.42, b - .08), (b - .1, y0 + 1.42, b - .08), .07, .07, HELL) + holz((-b + .08, y0 + 2.12, b - .08), (-b + .42, y0 + 2.42, b - .08), .08, .07, MITTEL) + holz((b - .08, y0 + 2.12, b - .08), (b - .42, y0 + 2.42, b - .08), .08, .07, MITTEL)).r(0, 90 * k, 0)
    T += holz((-b, y0 + 2.45, 0), (b, y0 + 2.45, 0), .16, .16, DUNKEL)
    for k in range(4):   # vierseitiges Zeltdach
        def ort(s, x, k=k): q = s / LD; r = max(.0, (b + .34) * q ** .86); return A3(x - (b + .34), y0 + 2.42 + 2.15 * (1 - q) - .12 * np.sin(np.pi * q), r + .0), norm(A3(0, -2.15, b + .34)), norm(A3(0, b + .34, 2.15))
        LD = np.hypot(b + .34, 2.15); a_ = ziegeldach(ort, LD, 2 * (b + .34), 11, 7, D_TUERKIS, 7560 + k, moos=.15, breite=lambda s: ((b + .34) * (1 - (s / LD) ** .86), (b + .34) * (1 + (s / LD) ** .86))); T += a_.r(0, 90 * k, 0)
    T += knauf_(.75).t(0, y0 + 4.52, 0); T += stern(.17, .02, 8, GOLD).t(0, y0 + 5.42, 0) if nah() else M(); T += quader(2 * b + .5, .06, 2 * b + .5, 'eiche', 0, 0, DUNKEL).t(0, y0 + 2.46, 0)
    gl = dreh(spline([(0, 0), (.06, -.01), (.13, -.08), (.17, -.26), (.22, -.40), (.31, -.50), (.31, -.53), (.27, -.52), (.19, -.40), (.14, -.24), (0, -.10)], je(voll=4, pc=2, q=1, pcf=1, qf=1)), nq(je(voll=32, pc=20, q=11, pcf=6, qf=5)), 'metall', GOLD, 1., hart=60) + rohr([(0, .16, 0), (0, -.02, 0)], .03, 6, 'metall', EI2, .7) + rohr([(0, -.10, 0), (0, -.50, 0)], .016, 6, 'metall', EI2, .6) + kugel(.05, nq(8), 'metall', EI2, .7).t(0, -.54, 0)
    if fern(): T += gl.t(0, y0 + 2.22, 0)
    else: T.teil(gl.t(0, y0 + 2.22, 0), (0, y0 + 2.40, 0), pendelt(17, 5, (0, 0, 1)))
    T.nach(a, 0, .15, 2.9)
    # Efeu, Gras, Blumen am Sockel
    if nah():
        for s, z0 in ((-1, 2.6), (1, -2.0)): a += efeu([(s * (W + .03), .1, z0), (s * (W + .03), 1.3, z0 - .3), (s * (W + .03), 2.4, z0 + .1), (s * (W + .03), 3.1, z0 + .5)], 150, 7570 + s, .15, .13, normale=(s, 0, 0), streu=.30)
        tuffs(a, [(s * (W + .30 + g.uniform(0, .3)), 0, z) for s in (-1, 1) for z in (-3.3, -1.0, 1.4, 3.2)] + [(-1.6, 0, L + .3), (1.7, 0, L + .35)], .34, 12, 7571)
        for i in range(je(voll=14, pc=10, q=5)): s = (-1) ** i; a += blume_((s * (1.35 + g.uniform(0, 1.2)), 0, L + .22 + g.uniform(0, .3)), [('#e05080', '#ffb0c8'), ('#f0a020', '#ffe080'), ('#7a5cd0', '#cbb8ff')][i % 3], g.uniform(.24, .38), .06, 7580 + i)


# ================================================================ Steinbogenbrücke
BR_L, BR_H, BR_B = 5.6, 1.75, 1.45
def bruecke_y(x): return BR_H * np.cos(np.clip(np.abs(x) / BR_L, 0, 1) * np.pi / 2) ** 1.35 + .05


@modell('Steinbogenbruecke', 'Steinbogenbrücke', G, stufen=2, ao=.45, note='Geschwungene Brücke aus Bruchstein mit Pflaster, Brüstung, Laternen und Efeu; Bogen darunter 5 m breit und 1,5 m hoch. Länge 11,2 m entlang x, Gehbreite 2,3 m')
def steinbruecke(a):
    g = rng(7600); n = je(voll=44, pc=36, q=20, pcf=10, qf=8); X = np.linspace(-BR_L, BR_L, n + 1); br, bh = 2.55, 1.52; unten = lambda x: bh * np.sqrt(max(0, 1 - (x / br) ** 2)) - .15 if abs(x) < br else -.25
    # Körper: Stirnwände aus Steinlagen, Gewölbe, Pflaster
    for s in (-1, 1):
        F = sg.Polygon([(-BR_L, -.25)] + [(x, bruecke_y(x)) for x in X] + [(BR_L, -.25)]).difference(sg.Polygon([(-br, -.4)] + [(br * np.cos(t), bh * np.sin(t) - .15) for t in np.linspace(np.pi, 0, je(voll=25, pc=17, q=11, pcf=7, qf=5))] + [(br, -.4)])); m = platte_(F, .30, '#9c8f88'); a += m.t(0, 0, s * (BR_B - .12))
        if nah():   # vorgesetzte Steine in Lagen
            rh = je(voll=.27, pc=.29, q=.40); fb = je(voll=.42, pc=.46, q=.80)
            for j in range(int((BR_H + .4) / rh)):
                y = -.2 + rh * (j + .5); x = -BR_L + g.uniform(0, .3)
                while x < BR_L:
                    w = fb * g.uniform(.75, 1.3); xm = x + w / 2; x += w
                    if y + rh * .55 > min(bruecke_y(xm - w / 2), bruecke_y(xm + w / 2)) or (abs(xm) - w / 2 < br + .22 and y - rh / 2 < bh + .10 and (max(0, abs(xm) - w / 2) / (br + .24)) ** 2 + ((y - rh / 2 + .15) / (bh + .28)) ** 2 < 1): continue
                    a += brocken((w / 2 - .008, rh / 2 - .006, .09), int(g.integers(1e9)), 7, 18, 3, .05, (.93, 1.06), .018, ST[int(g.integers(4))], moos=MOOS, mh=.7, nmin=2).t(xm, y, s * (BR_B + .06))
            nk = je(voll=19, pc=17, q=11)
            for i in range(nk): t = np.pi * (i + .5) / nk; x, y = br * np.cos(t), bh * np.sin(t) - .15; w = np.degrees(np.arctan2(np.sin(t) / bh, np.cos(t) / br)) - 90; a += brocken((np.pi * (br + bh) / 2 / nk / 2 + .01, .20, .16), 7610 + i + 40 * (s > 0), 7, 18, 3, .04, (.94, 1.06), .015, ['#e4d6bc', '#d4c4a8', '#f0e4cc'][i % 3], nmin=2).r(0, 0, w).t(x * 1.055, y * 1.0 + np.sin(t) * .14, s * (BR_B + .05))
        # Brüstung
        k = je(voll=26, pc=24, q=13, pcf=6, qf=5); XB = np.linspace(-BR_L, BR_L, k + 1)
        for i, (x0, x1) in enumerate(zip(XB[:-1], XB[1:])):
            y0, y1 = bruecke_y(x0), bruecke_y(x1); w = np.degrees(np.arctan2(y1 - y0, x1 - x0)); l = np.hypot(x1 - x0, y1 - y0); xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            a += (brocken((l / 2 + .01, .33, .16), 7650 + i + 60 * (s > 0), 7, 18, 3, .04, (.95, 1.05), .015, ST[(i * 3 + (s > 0)) % 4], moos=MOOS, mh=1.0, nmin=2) if nah() else quader(l + .02, .66, .30, 'stein', 0, 0, ST[1])).r(0, 0, w).t(xm, ym + .28, s * (BR_B - .02)); a += (brocken((l / 2 + .012, .075, .22), 7750 + i + 60 * (s > 0), 6, 18, 2, .03, (.95, 1.04), .01, ['#e4d6bc', '#d8c8ac'][i % 2], moos=MOOS, mh=1.0, nmin=2) if nah() else quader(l + .02, .14, .42, 'stein', 0, 0, '#e4d6bc')).r(0, 0, w).t(xm, ym + .66, s * (BR_B - .02))
        for sx in (-1, 1):   # Endpfeiler mit Laterne
            x = sx * (BR_L + .05); a += klotz((.30, .72, .30), 7800 + sx + s * 3, 10, ST[1], moos=MOOS, mh=.8).t(x, .55, s * (BR_B - .02)) + klotz((.38, .09, .38), 7810 + sx + s * 3, 8, '#e4d6bc').t(x, 1.25, s * (BR_B - .02))
            P = (x, 1.34, s * (BR_B - .02)); c = TUERKIS if s * sx > 0 else ROT
            a += dreh([(.10, 0), (.10, .04), (.04, .08), (.035, .16), (.13, .20), (.13, .24), (.115, .24)], nq(je(voll=8, pc=8, q=6, pcf=4, qf=4)), 'metall', EI2, .6, hart=30).t(*P) + schein(dreh([(.112, .24), (.13, .58)], nq(je(voll=8, pc=8, q=6, pcf=4, qf=4)), 'weiss', '#ffe0a0', hart=20), '#ffd890').t(*P) + dreh([(.19, .56), (.19, .60), (.05, .74), (.035, .80), (.05, .84), (0, .89)], nq(je(voll=8, pc=8, q=6, pcf=4, qf=4)), 'metall', c, .5, hart=30).t(*P)
            if nah(): a += sum((rohr([(np.cos(t) * .118, .24, np.sin(t) * .118), (np.cos(t) * .137, .58, np.sin(t) * .137)], .010, 5, 'metall', EI2, .6) for t in np.arange(8 if pc_() else 4) * TAU / (8 if pc_() else 4)), M()).t(*P)
            a.licht.append((x, 1.75, s * (BR_B - .02)))
    # Gewölbe von unten
    nu = je(voll=24, pc=16, q=9, pcf=5, qf=4); gw = flaeche(lambda u, v: np.stack([br * np.cos(np.pi * u), bh * np.sin(np.pi * u) - .15, (v - .5) * 2 * (BR_B - .05)], -1), nq(nu), nq(je(voll=6, pc=4, q=2, pcf=1, qf=1)), 'stein', '#8c7f78', minu=nu, minv=je(voll=6, pc=4, q=2, pcf=1, qf=1), beid=False, skal=.35); f = np.cross(gw.P[gw.F[0, 1]] - gw.P[gw.F[0, 0]], gw.P[gw.F[0, 2]] - gw.P[gw.F[0, 0]]); c = gw.P[gw.F[0]].mean(0); f = f @ (A3(0, 0, 0) - A3(c[0], c[1], 0)); a += gw if f > 0 else _wende(gw)
    # Pflaster: Unterbau und Steinreihen
    nv = 2; pf = flaeche(lambda u, v: np.stack([(u - .5) * 2 * BR_L, np.vectorize(bruecke_y)((u - .5) * 2 * BR_L) - .02, (v - .5) * 2 * (BR_B - .12)], -1), nq(n), nq(nv), 'stein', '#8c7f78', minu=n, minv=nv, beid=False, skal=.35); f = np.cross(pf.P[pf.F[0, 1]] - pf.P[pf.F[0, 0]], pf.P[pf.F[0, 2]] - pf.P[pf.F[0, 0]])[1]; a += pf if f > 0 else _wende(pf)
    if nah():
        rl = je(voll=.36, pc=.40, q=.62); nr = int(2 * BR_L / rl); nb = je(voll=7, pc=6, q=4)
        for i in range(nr):
            x0, x1 = -BR_L + 2 * BR_L * i / nr, -BR_L + 2 * BR_L * (i + 1) / nr; w = np.degrees(np.arctan2(bruecke_y(x1) - bruecke_y(x0), x1 - x0)); l = np.hypot(x1 - x0, bruecke_y(x1) - bruecke_y(x0)); z = -(BR_B - .17); T = 2 * (BR_B - .17); c = g.uniform(.75, 1.25, nb); c = np.cumsum(c / c.sum()) * T; za = z
            for e in c: ze = z + e; b = ze - za; a += brocken((l / 2 - .012, .05, b / 2 - .012), int(g.integers(1e9)), 6, 12, 3, .05, (.92, 1.04), .012, ['#c8bab0', '#b4a6a0', '#d8ccbc', '#a4989c'][int(g.integers(4))], nmin=2 if pc_() else 1, moos=MOOS if g.uniform() < .22 else None, mh=1.1).r(0, 0, w).t((x0 + x1) / 2, (bruecke_y(x0) + bruecke_y(x1)) / 2 - .005, (za + ze) / 2); za = ze
        for s, x0 in ((1, -3.6), (-1, 3.2), (1, 4.3)): a += efeu([(x0, bruecke_y(x0) + .62, s * (BR_B + .14)), (x0 + .3, bruecke_y(x0) * .6 + .2, s * (BR_B + .18)), (x0 + .1, .1, s * (BR_B + .20))], 110, 7850 + int(x0 * 10), .14, .12, normale=(0, 0, s), streu=.34)
        tuffs(a, [(sx * (BR_L * q), -.05 if q > .9 else 0, sz * (BR_B + .3)) for sx in (-1, 1) for sz in (-1, 1) for q in (.68, .84, 1.)], .36, 12, 7860)


def _wende(m): m.F = m.F[:, ::-1]; m.N = -m.N; return m


# ================================================================ Wassermühle
def wasserrad(R=1.85, b=.86):
    """Rad in der yz-Ebene (Achse x), Mitte im Ursprung: zwei Felgen, Speichen, Schaufeln mit Wasser."""
    m = M(); n = je(voll=48, pc=32, q=16, pcf=10, qf=8); ns = 8; nk = je(voll=20, pc=20, q=14, pcf=8, qf=6)
    for s in (-1, 1): m = m + dreh([(R * .84, -.045), (R, -.045), (R, .045), (R * .84, .045), (R * .84, -.045)], nq(n), 'eiche', MITTEL, hart=30, laengs=False).r(0, 0, 90).t(s * b / 2, 0, 0) + (dreh([(R, -.05), (R + .018, -.05), (R + .018, .05), (R, .05)], nq(n), 'metall', EI2, .6, hart=30, laengs=False).r(0, 0, 90).t(s * b / 2, 0, 0) if nah() else M())
    for k in range(ns):
        w = TAU * k / ns; d = A3(0, np.cos(w), np.sin(w))
        for s in (-1, 1): m = m + balken(A3(s * b / 2, 0, 0) + d * .10, A3(s * b / 2, 0, 0) + d * R * .88, .13, .09, HELL, n=(s, 0, 0), f=.012 if pc_() else 0).t(-s * .045, 0, 0)
        if nah(): m = m + holz(d * R * .55 + A3(-b / 2, 0, 0), d * R * .55 + A3(b / 2, 0, 0), .07, .07, MITTEL)
    for k in range(nk):   # Zellen: Boden schräg, dazu Wasser in den abwärts laufenden
        w = TAU * (k + .5) / nk; d, t = A3(0, np.cos(w), np.sin(w)), A3(0, -np.sin(w), np.cos(w)); p, q = d * R * .80 - t * .04, d * R * 1.0 + t * .20; m = m + balken((p + q) / 2 + A3(-b / 2 + .02, 0, 0), (p + q) / 2 + A3(b / 2 - .02, 0, 0), np.linalg.norm(q - p), .035, [HELL, '#f4d0a4', MITTEL][k % 3], n=tuple(np.cross([1., 0, 0], (q - p) / np.linalg.norm(q - p))), f=.006 if S.art == 'voll' else 0)
        if nah() and .15 < w < 2.6: c = d * R * .90 + t * .10; m = m + quader(b - .10, .10, .24, 'weiss', 0, None, '#8ce4f0', bs=1).r(np.degrees(w), 0, 0).t(*(c + A3(0, .03, 0)))
    m = m + dreh(spline([(0, -b * .72), (.16, -b * .72), (.21, -b * .55), (.21, b * .55), (.16, b * .72), (0, b * .72)], 1), nq(je(voll=20, pc=12, q=8, pcf=6, qf=5)), 'eiche', DUNKEL, hart=40).r(0, 0, 90)
    return m


@modell('Wassermuehle', 'Wassermühle', G, stufen=2, ao=.55, note='Bruchsteingeschoss mit Fachwerk darüber, großes oberschlächtiges Rad dreht sich, Wasser stürzt aus der Holzrinne vom Quellfelsen; innen Mahlwerk mit laufendem Mühlstein, Zahnrad, Mehlsäcke. Begehbar, Tür 1,3 × 2,2 m bei x = −0,9, Boden 0,12 m')
def wassermuehle(a):
    g = rng(7900); W, L = 2.6, 3.1; H0 = 2.75; d = .42; PU = ('#f0e2c8', '#d0b890')
    # Erdgeschoss aus Bruchstein
    a += bruchwand(2 * W, H0, d, 7901, [(-1.55, 0, -.25, 1.85, .42), (.75, 1.05, 1.55, 1.85, .30)], putz=PU).t(0, 0, L - d / 2) + bruchwand(2 * W, H0, d, 7902, [(-.5, 1.05, .5, 1.85, .35)], putz=PU).r(0, 180, 0).t(0, 0, -L + d / 2)
    a += bruchwand(2 * L - 2 * d, H0, d, 7903, [(-1.4, 1.05, -.6, 1.85, .30), (.6, 1.05, 1.4, 1.85, .30)], putz=PU).r(0, -90, 0).t(-W + d / 2, 0, 0) + bruchwand(2 * L - 2 * d, H0, d, 7904, [(-.34, 1.55, .34, 2.15, .2)], putz=PU).r(0, 90, 0).t(W - d / 2, 0, 0)
    a += bogensteine(-.90, 1.85, .65, .42, d + .08, 7905, 9, .24, ['#e8dcc4', '#d8c8ac', '#f4ead4'], L - d / 2, 1.85, .24); a += tuer(1.28, 1.85, TUERKIS, .40).r(0, -118, 0).t(-1.54, .10, L - .03)
    for (x, z, r) in ((1.15, L - .16, 0), (0, -L + .16, 180), (-W + .16, -1.0, -90), (-W + .16, 1.0, -90)): a += fensterchen(.78, .90, None, HELL, None, .0).r(0, r, 0).t(x, 1.58, z)
    a += ecksteine(W, L, H0, d, 7996)
    # Balkenkranz und Obergeschoss in Fachwerk
    a += quader(2 * W + .34, .20, 2 * L + .34, 'eiche', .02 if pc_() else 0, 0, DUNKEL).t(0, H0 + .08, 0); T = TYP['A']; H1 = H0 + .18; W1, L1 = W + .08, L + .08; dl, ln, gf0 = dachlinie(W1, 5.55, 2.98)
    U = Samm(); gieb = lambda x: gf0(x) - .10; kk = dict(laden='#f07058', putz=('#fbf0d8', '#e2cda2'))
    Y0 = H1 - 1.02   # Fachwerkwände beginnen unter der Decke, damit die Fenster auf Brusthöhe sitzen
    A = Samm(); A += wand(A, W1, .14, [0], [2, -2], 7911, giebel=gieb, kasten=True, **kk).t(0, 0, L1); A += wand(A, W1, .14, [-1.2, 1.2], [], 7912, giebel=gieb, **kk).r(0, 180, 0).t(0, 0, -L1); A += wand(A, L1, .14, [-1.5, 1.5], [0], 7913, **kk).r(0, -90, 0).t(-W1, 0, 0); A += wand(A, L1, .14, [], [-1.5, 1.5], 7914, **kk).r(0, 90, 0).t(W1, 0, 0)
    F = A.fest.t(0, Y0, 0); y = F.P[F.F][:, :, 1]; k = (y > H1 - .06).any(1); F.F = F.F[k]; F.K = F.K[k]; F.P[:, 1] = np.maximum(F.P[:, 1], H1 - .10); a += F
    da, gf = ziegelhaube(W1, L1, 5.55, 2.98, D_ROT, 2, .55, .55, 16, 9); a += da.t(0, Y0, 0); a += ziegelkamin(.62, .62, 1.5, 6, seed=7915).t(-1.45, Y0 + gf(1.45) - .35, -1.2)
    if nah():   # Aufzug am Giebel
        yf = Y0 + 4.55; a += holz((0, yf, L1 - .3), (0, yf, L1 + 1.15), .14, .16, DUNKEL, n=(1, 0, 0)); a += rad(.15, .06, 5).r(0, 90, 0).t(0, yf - .20, L1 + .98); s = sack_(.22, .52, '#f0dcb0', seed=3).t(0, 1.75, L1 + 1.12) + rohr([(0, 2.24, L1 + 1.12), (0, yf - .22, L1 + 1.12)], .016, 6, 'seil', '#ffeab8'); a.teil(s, (0, yf - .2, L1 + 1.12), pendelt(2.5, 3, (.4, 0, 1)))
    # Wasserrad rechts (+x) mit Wellenbock und Becken
    xr, yr, R = W + .86, 1.98, 1.85; regt(a, wasserrad(R, .86).t(xr, yr, 0), (xr, yr, 0), dreht(-1.5, (1, 0, 0)) if False else dreht(1, (1, 0, 0))); a += rohr([(W - 1.6, yr, 0), (xr + .95, yr, 0)], .11, nq(je(voll=14, pc=9, q=6, pcf=5, qf=4)) * S.q, 'eiche', DUNKEL)
    a += klotz((.30, .95, .42), 7920, 10, ST[1], moos=MOOS, mh=.7).t(xr + .86, .88, 0) + quader(.40, .16, .44, 'eiche', .02 if pc_() else 0, 0, DUNKEL).t(xr + .82, yr - .16, 0)
    x0, x1, z0, z1 = W + .10, W + 1.66, -2.35, 3.3; a += wasserflaeche([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], .26, '#48b8d0')
    if nah():
        n = je(voll=11, pc=9, q=6)
        for i in range(n): z = z0 + (z1 - z0) * (i + .5) / n; a += brocken((.17, .27, (z1 - z0) / n / 2 - .01), 7930 + i, 7, 18, 3, .06, (.92, 1.05), .02, ST[i % 4], moos=MOOS, mh=.6).t(x1 + .10, .20, z) if abs(z) > .45 else M()
        for i in range(4): x = x0 + (x1 - x0) * (i + .5) / 4; a += brocken(((x1 - x0) / 8 - .01, .27, .17), 7950 + i, 7, 18, 3, .06, (.92, 1.05), .02, ST[i % 4], moos=MOOS, mh=.6).t(x, .20, z0 - .10) + brocken(((x1 - x0) / 8 - .01, .22, .17), 7960 + i, 7, 18, 3, .06, (.92, 1.05), .02, ST[(i + 1) % 4], moos=MOOS, mh=.6).t(x, .12, z1 + .10)
        a.teil(wellenringe([(xr - .1, .265, .9), (xr + .1, .265, 1.6), (xr, .265, 2.5)], (.16, .30)), (xr, .265, 1.6), pulst(.05, 3, 0)); a.teil(wellenringe([(xr + .05, .27, .55)], (.22, .42, .60), '#e8fbff'), (xr, .27, .55), pulst(.10, 5, 0, ph=.4))
    # Rinne vom Quellfelsen, auf Böcken
    yg = yr + R + .18; zf = -6.1
    a += quader(.74, .05, abs(zf) - .15, 'eiche', 0, 2, MITTEL, bs=1, tl=1.).t(xr, yg, (zf - .15) / 2 - .10)
    for s in (-1, 1): a += quader(.06, .30, abs(zf) - .15, 'eiche', .01 if pc_() else 0, 2, HELL, bs=1, tl=1.).t(xr + s * .37, yg + .13, (zf - .15) / 2 - .10)
    a += quader(.68, .02, abs(zf) - .1, 'weiss', 0, None, '#6cd4e4', bs=1, tl=99).t(xr, yg + .20, (zf - .15) / 2 - .06)
    for z in (-1.15, -2.95, -4.75):
        for s in (-1, 1): a += holz((xr + s * .62, 0, z), (xr + s * .30, yg - .02, z), .14, .14, MITTEL)
        a += holz((xr - .50, yg - .08, z), (xr + .50, yg - .08, z), .13, .15, DUNKEL)
        if nah(): a += holz((xr - .52, .9, z + .05), (xr + .42, 2.7, z + .05), .08, .06, HELL) + holz((xr + .52, .9, z - .05), (xr - .42, 2.7, z - .05), .08, .06, HELL)
    # Wasser: Fall auf das Rad, Fall am Felsen
    st = strahl([(xr, yg + .21, -.32), (xr, yg + .20, .05), (xr, yg - .02, .32), (xr, yg - .45, .55), (xr, yg - 1.1, .95)], .60, seed=1); regt(a, st, (xr, yg + .2, 0), pulst(.018, 9, .2))
    if nah():
        for i in range(je(voll=7, pc=5, q=2)): p = (xr + g.uniform(-.3, .3), yg - .25 - .2 * i, .75 + .15 * i); a.teil(kugel(.028, nq(5), 'weiss', SCHAUM).s_(1, 1.6, 1).t(*p), p, Motion('tropfen', bob=.75, bob_c=11 + i, smin=.5, ph=i * .23 % 1))
    # Quellfelsen
    FE = [((0, 1.55, 0), (1.15, 1.95, 1.05)), ((-1.05, .85, .45), (.75, 1.15, .70)), ((1.05, 1.0, .25), (.70, 1.35, .75)), ((.25, .45, 1.05), (.55, .60, .45)), ((-.35, 2.9, -.45), (.75, .85, .65)), ((.75, 2.7, -.55), (.60, .80, .60))]
    for i, (p, h) in enumerate(FE[:len(FE) if nah() else 3]): p, h = (p[0], p[1] * 1.28, p[2]), (h[0], h[1] * 1.30, h[2]); c = (GRAU, WARM, BLAU)[i % 3]; a += klotz(h, 7970 + i, je(voll=16, pc=13, q=9, pcf=6, qf=5), c[0], c[1], moos=MOOS, mh=.42, unten=.4).t(xr + p[0], p[1], zf - .75 + p[2] - .15)
    st = strahl([(xr, 4.75, zf - 1.25), (xr, 4.72, zf - .75), (xr, 4.45, zf - .42), (xr, yg + .22, zf - .20)], .52, seed=2); regt(a, st, (xr, 4.6, zf - .9), pulst(.02, 8, .1)); a += quader(.75, .14, .9, 'stein', .03 if pc_() else 0, 0, GRAU[0]).t(xr, 4.62, zf - 1.25)
    if nah(): a += PF.farn_(xr) if hasattr(PF, 'farn_') else M(); tuffs(a, [(xr - 1.2, 0, zf + .5), (xr + 1.3, 0, zf + .4), (xr - .3, 0, zf + 1.1), (xr + .1, 3.45, zf - .3), (-1.9, 0, L + .3), (.4, 0, L + .25), (2.0, 0, L + .3), (-W - .25, 0, 1.6), (-W - .25, 0, -1.3), (x1 + .4, 0, 1.4), (x1 + .4, 0, -1.5)], .38, 13, 7980)
    if nah():
        # Innen: Mahlwerk, Zahnrad, Trichter, Säcke, Leiter
        a += quader(2 * W - .5, .16, 2 * L - .5, 'eiche', 0, None, DUNKEL, tl=99, skal=.2).t(0, .01, 0); a += dielen(2 * W - 2 * d, 2 * L - 2 * d, 14, .12, seed=7981); a += quader(2 * W - .3, .10, 2 * L - .3, 'eiche', 0, 2, MITTEL, tl=99, skal=.25).t(0, H0 - .04, 0)
        for z in (-1.9, 0, 1.9): a += holz((-W + d, H0 - .16, z), (W - d, H0 - .16, z), .18, .16, DUNKEL)
        zr = rad(.60, .10, 8, MITTEL, EI2).r(0, 90, 0); zz = je(voll=28, pc=20, q=10); zr = zr + sum((quader(.09, .11, .07, 'eiche', 0, 0, HELL, bs=1).t(0, .63, 0).r(360 / zz * i, 0, 0) for i in range(zz)), M()); a.teil(zr.t(W - 1.25, yr - .30 if False else yr, 0), (W - 1.25, yr, 0), dreht(1, (1, 0, 0)))
        xm, zm = .55, -1.65; a += dreh([(0, .12), (.92, .12), (.92, .62), (.84, .66), (0, .66)], nq(je(voll=30, pc=18, q=10)), 'eiche', HELL, hart=30) + ringband(.92, .25, .06, .014, EI2) + ringband(.92, .54, .06, .014, EI2) if False else (dreh([(.92, .12), (.92, .62), (.84, .66), (0, .66)], nq(je(voll=30, pc=18, q=10)), 'eiche', HELL, hart=30) + ringband(.92, .25, .06, .014, EI2, nq(je(voll=30, pc=18, q=10))) + ringband(.92, .54, .06, .014, EI2, nq(je(voll=30, pc=18, q=10)))).t(xm, 0, zm)
        ms = dreh([(.72, 0), (.74, .02), (.74, .20), (.70, .23), (.14, .23), (.14, .05)], nq(je(voll=32, pc=20, q=11)), 'stein', '#d0c4b4', hart=30, laengs=False) + sum((quader(.42, .012, .03, 'stein', 0, 0, '#8c8078').t(.42, .236, 0).r(0, 60 * i + 10, 0) for i in range(6)), M()) + kugel(.05, nq(8), 'eiche', DUNKEL).t(.55, .26, 0); a.teil(ms.t(xm, .68, zm), (xm, .68, zm), dreht(3))
        a += (dreh([(.09, 0), (.40, .48), (.43, .48), (.12, -.02), (.09, 0)], 4 / S.q, 'eiche', HELL, hart=20).r(0, 45, 0).t(xm, 1.02, zm) + dreh([(.36, .40), (0, .46)], 4 / S.q, 'erde', '#f0d890', hart=20, laengs=False).r(0, 45, 0).t(xm, 1.02, zm)); a += sum((holz((xm + sx * .62, .6, zm + sz * .62), (xm + sx * .33, 1.42, zm + sz * .33), .06, .06, MITTEL) for sx in (-1, 1) for sz in (-1, 1)), M())
        a += rohr([(xm, 1.5, zm), (xm, H0 - .1, zm)], .05, 8, 'eiche', DUNKEL)
        for i, (x, z, y) in enumerate(((-1.75, -2.2, .12), (-1.25, -2.3, .12), (-1.5, -2.22, .62), (-1.85, -1.65, .12))): a += sack_(.25, .56, ['#f0dcb0', '#e4cc9c', '#fbeccb'][i % 3], seed=i).r(0, 40 * i, 0).t(x, y, z)
        a += sack_(.25, .5, '#f0dcb0', '#fff8ea', 5).t(-.35, .12, -2.2); a += fass_(.26, .7, HELL, False, '#f8f0dc').t(-1.85, .12, .1)
        for s in (-.22, .22): a += holz((-1.2 + s, .1, -.55), (-1.2 + s, H0, .15), .07, .06, HELL, n=(1, 0, 0))
        a += sum((rohr([(-1.44, .12 + (H0 - .12) * q, -.55 + .7 * q), (-.96, .12 + (H0 - .12) * q, -.55 + .7 * q)], .022, 6, 'eiche', MITTEL) for q in np.linspace(.10, .92, 8)), M())
        la = laterne_klein(TUERKIS); a.teil(la.t(-.2, H0 - .18, .6), (-.2, H0 - .12, .6), pendelt(3, 3, (1, 0, .3))); a.licht.append((-.2, H0 - .5, .6))
        # Vor der Tür: Säcke, Mühlstein, Stufe, Blumen
        a += klotz((.95, .10, .40), 7990, 10, '#c8b8a4', moos=MOOS, mh=1.2).t(-.9, .03, L + .34)
        for i, (x, z, r) in enumerate(((-2.3, L + .45, 10), (-1.95, L + .75, -25))): a += sack_(.25, .56, ['#f0dcb0', '#e4cc9c'][i], seed=i + 8).r(0, r, 0).t(x, 0, z)
        a += (dreh([(.12, .09), (.55, .09), (.58, .07), (.58, -.07), (.55, -.09), (.12, -.09), (.12, .09)], nq(je(voll=36, pc=22, q=12)), 'stein', '#d0c4b4', hart=30, laengs=False)).r(76, 0, 0).t(.35, .58, L + .22)
        blumenkasten(a, 1.15, .92, L + .02, 1.0, 7991); a += efeu([(W - .2, .1, L + .04), (W - .3, 1.2, L + .06), (W - .1, 2.4, L + .06)], 120, 7992, .15, .13, normale=(0, 0, 1), streu=.28)
        for i in range(je(voll=10, pc=8, q=4)): a += blume_((.3 + g.uniform(0, 1.8), 0, L + .35 + g.uniform(0, .5)), [('#f0a020', '#ffe080'), ('#7a5cd0', '#cbb8ff'), ('#f0e8e0', '#ffffff')][i % 3], g.uniform(.24, .4), .06, 7995 + i)

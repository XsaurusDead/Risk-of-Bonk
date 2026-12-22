"""Sternkarte: Pergament mit Goldzierrat; in der Mitte öffnet sich ein Fenster ins All mit goldenem Planetenlauf. Sechs Sternbilder zeichnen sich nacheinander nach und werden zu Tieren aus Licht."""
from dinge import *
# Umrisse der Tiere (Einheit etwa ±1), dazu die Sterne des Bildes (Nummern der Ecken) und Innenlinien
TIERE = {
 'Hirsch': ([(-.62, -.75), (-.56, -.30), (-.62, .02), (-.44, .16), (-.05, .14), (.20, .26), (.30, .50), (.22, .66), (.36, .72), (.62, .60), (.60, .52), (.46, .46), (.44, .20), (.34, -.08), (.30, -.36), (.34, -.76), (.24, -.76), (.18, -.32), (.04, -.12), (-.30, -.14), (-.42, -.30), (-.46, -.75)], [[(.26, .68), (.10, .92), (-.06, 1.0)], [(.16, .84), (.02, .80)], [(.36, .72), (.46, .96), (.62, 1.04)], [(.42, .86), (.54, .84)]]),
 'Eule': ([(0, .74), (.28, .92), (.38, .66), (.46, .30), (.52, -.10), (.38, -.52), (.14, -.74), (.0, -.92), (-.14, -.74), (-.38, -.52), (-.52, -.10), (-.46, .30), (-.38, .66), (-.28, .92)], [[(np.cos(a) * .15 + .17, np.sin(a) * .15 + .46) for a in np.linspace(0, TAU, 13)], [(np.cos(a) * .15 - .17, np.sin(a) * .15 + .46) for a in np.linspace(0, TAU, 13)], [(-.05, .34), (0, .20), (.05, .34)], [(-.22, .02), (0, -.12), (.22, .02)], [(-.22, -.20), (0, -.34), (.22, -.20)], [(-.7, -.76), (.7, -.76)]]),
 'Fuchs': ([(.92, .18), (.70, .30), (.66, .56), (.52, .38), (.38, .30), (.10, .22), (-.24, .22), (-.46, .10), (-.70, .30), (-1.0, .36), (-.92, .08), (-.66, -.10), (-.44, -.12), (-.48, -.62), (-.38, -.62), (-.28, -.18), (.18, -.14), (.26, -.62), (.36, -.62), (.38, -.08), (.52, .08), (.72, .10)], [[(-1.0, .36), (-.84, .22), (-.80, .06)], [(.66, .22), (.70, .21)]]),
 'Drache': ([(.95, .42), (.74, .56), (.56, .50), (.44, .26), (.22, .10), (-.10, .72), (-.26, .40), (-.48, .56), (-.44, .18), (-.70, .16), (-.36, -.10), (-.60, -.34), (-.92, -.30), (-1.0, -.56), (-.70, -.56), (-.34, -.40), (.02, -.28), (.10, -.60), (.22, -.60), (.24, -.22), (.50, -.02), (.66, .26), (.86, .30)], [[(.22, .10), (-.26, .40)], [(.22, .10), (-.44, .18)], [(.74, .56), (.60, .76)], [(.74, .44), (.77, .44)]]),
 'Hase': ([(.52, .16), (.60, .30), (.46, .46), (.34, .46), (.22, .94), (.10, .92), (.14, .44), (.02, .26), (-.24, .22), (-.52, .02), (-.62, -.24), (-.78, -.22), (-.76, -.38), (-.56, -.46), (-.40, -.60), (-.04, -.60), (-.10, -.46), (.10, -.36), (.18, -.60), (.40, -.60), (.32, -.38), (.36, -.06)], [[(.30, .46), (.32, .90), (.42, .84), (.40, .46)], [(.44, .30), (.47, .30)], [(-.30, .0), (-.10, -.16), (-.12, -.40)]]),
 'Wal': ([(-.95, .52), (-.76, .30), (-.96, .16), (-.62, .16), (-.36, .02), (-.02, .26), (.40, .28), (.74, .10), (.84, -.12), (.62, -.32), (.22, -.40), (.16, -.62), (.02, -.40), (-.26, -.26), (-.52, .0), (-.66, .06)], [[(.84, -.12), (.56, -.10), (.40, -.18)], [(.56, .06), (.59, .06)], [(.42, .30), (.40, .52), (.26, .62)], [(.42, .30), (.46, .52), (.60, .60)]])}


L_ = L
def _strich(k, b):
    """Flacher Strich statt Röhre (Quest): zwei Dreiecke je Stück, Vorderseite +z."""
    k = np.asarray(k, float); t = np.gradient(k, axis=0); q = np.stack([-t[:, 1], t[:, 0], 0 * t[:, 0]], 1); q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9); n = len(k); i = np.arange(n - 1); P = np.vstack([k - q * b, k + q * b])
    return M(P, np.tile([0, 0, 1.0], (2 * n, 1)), None, np.tile(lin('#bfe8ff'), (2 * n, 1)), None, np.concatenate([np.stack([i, i + 1, i + n], 1), np.stack([i + 1, i + n + 1, i + n], 1)])[:, ::-1] if ((P[1] - P[0])[0] * (P[n] - P[0])[1] - (P[1] - P[0])[1] * (P[n] - P[0])[0]) < 0 else np.concatenate([np.stack([i, i + 1, i + n], 1), np.stack([i + 1, i + n + 1, i + n], 1)]))


def baue():
    s = Szene('Sternkarte', 'Karte der Wandelsterne', .9, 1.2, .95, sonne=[-.35, .55, .76], licht='#fff2d8', schatten='#6a5a78', himmel='#c0a888', nebel='#101a48', dunst=.15, rand=.25, art=1, hell=1.0); q = np.random.default_rng(17); w, h = s.w, s.h; RM = .385; M0 = V(0, .02, 0); GO, GH = '#d8a03a', '#ffe08a'
    s.dazu(kuppel(lambda P: mix('#2a1c62', '#0a1442', stufe(rausch(P, 4, 2, 3), -.6, .6)) + lin('#7a3a9a') * (.35 * np.exp(-(rausch(P, 3, 5, 3) / .25) ** 2))[:, None], 1.1, 1.0, .85, n=44, m=30, tief=.5), art=HIMMEL)
    # Pergament mit rundem Ausschnitt, gewellt, Rand eingerollt
    zp = lambda x, y: -.075 + (.006 * np.sin(x * 9 + y * 5) + .005 * np.sin(y * 13 - x * 4)) * (1 - np.exp(-np.maximum(0, np.hypot(x, y - M0[1]) - RM - .03) / .05))
    def per(u, v):
        a = u * TAU; c, si = np.cos(a), np.sin(a); k = np.minimum((w / 2 + .10) / np.maximum(np.abs(c), 1e-6), (h / 2 + .10) / np.maximum(np.abs(si), 1e-6)); r = RM + (k - RM) * v; x, y = c * r, si * r + M0[1] * (1 - v); return np.stack([x, y, zp(x, y) + .008 * np.exp(-v / .03)], -1)
    def pf(P, N): f = stufe(rausch(P, 7, 3, 4), -.7, .7); c = mix('#c89a5a', '#f6e4b8', f); r = np.hypot(P[:, 0], P[:, 1] - M0[1]); c = mix(c, '#7a4a20', np.exp(-(r - RM) / .012) * .8); fl = stufe(rausch(P, 16, 9, 2), .42, .62) * .30; return mix(c, '#8a5a2a', fl)
    s.dazu(land(per, 200, 34, pf, (0, 0, 1)), w=1.3)
    # Goldringe um das Fenster, Gradteilung, Tierkreiszeichen als Kerben
    ri = lambda r, d, z, c=GO, n=96: ringrohr(r, d, c, n, je(9, 9, 4), .85).t(0, M0[1], z); s.dazu(ri(RM, .0088, -.052) + ri(RM + .034, .0042, -.060, GH) + ri(RM - .016, .0030, -.066, GH), g=.9, w=2.0, starr=L_.stufe == 'q')
    m = M()
    for i in range(120): a = i / 120 * TAU; l = .020 if i % 10 == 0 else .012 if i % 5 == 0 else .007; c, si = np.cos(a), np.sin(a); m += quader(l, .0022 if i % 10 else .0042, .003, f=0, c='#8a5418' if i % 10 else GO).r(0, 0, np.degrees(a)).t(c * (RM + .020), si * (RM + .020) + M0[1], -.060)
    s.dazu(m, g=.7, w=.9)
    # Ecken: Sonne, Mond, Komet, Windrose – erhaben und vergoldet, darum Tuscheranken
    ex, ey = .355, .505
    for k, (sx, sy) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))):
        p = V(sx * ex, sy * ey, -.056); g = M()
        if k == 0: g += kugel((.030, .030, .012), (0, 0, 0), GH, 24, 12) + sum(rohr(spline([(0, .030, 0), (.005 * (-1) ** i, .046, .002), (0, .062 if i % 2 else .052, .001)], 4), lambda t: .0050 * (1 - t) + .0005, 7, c=GO).r(0, 0, i * 360 / 14) for i in range(14)) + sum(kugel((.0032, .0042, .002), (sg * .010, .006, .0115), '#6a3a10', 7, 5) for sg in (1, -1)) + rohr([(-.011, -.008, .0112), (0, -.0135, .0112), (.011, -.008, .0112)], .0016, 5, c='#6a3a10') + kugel((.0035, .006, .003), (0, -.002, .012), GH, 7, 5)
        elif k == 1: g += platte(mond2d(.044, .5, 26), .012, .005, c='#f2ecd8', g=.8) + sum(sternchen_(V(np.cos(a) * .056, np.sin(a) * .056, .002), .008) for a in np.arange(7) * TAU / 7) + kugel((.0034, .0044, .002), (-.022, .010, .013), '#6a4a20', 7, 5)
        elif k == 2: g += platte(stern2d(8, .012, .030), .010, .003, c=GH, g=.9, woelb=.006).t(-.014, .014, 0) + sum(rohr(spline([(-.006 + i * .004, .006 - i * .004, 0), (.022, -.012 - .006 * i, .002), (.050, -.026 - .012 * i + .02, 0)], 5), lambda t: .0040 * (1 - t) + .0005, 7, c=[GO, GH, '#e8784a'][i % 3]) for i in range(4))
        else: g += sum(platte(np.array([[-.0065, .0], [0, .058 if i % 2 == 0 else .036], [.0065, .0]]), .006, .001, c=[GO, '#a8402a'][i % 2], g=.7, woelb=.004).r(0, 0, i * 45) for i in range(8)) + ringrohr(.030, .0022, GH, 32, 6) + kugel((.008, .008, .006), (0, 0, .006), GH, 12, 7)
        s.dazu(g.t(*p), g=.85, w=1.5); ran = M()
        for j, (a0, l) in enumerate(((0, .20), (90, .22))):
            sg = 1; z = rohr(spline([(.066, 0, 0), (.10, .012, 0), (.14, -.010, 0), (l, .006, 0)], 6), lambda t: .0040 * (1 - .6 * t) + .0006, 7, c='#a8701c') + sum(schnecke(.021, 1.4, .0036, farbe='#a8701c', seite=(-1) ** n_, start=n_).s_(1, 1, .4).t(.088 + n_ * .038, .021 * (-1) ** n_, -.002) for n_ in range(3)) + sum(blatt(.030, .012, .5, 1, '#c8902c', 6).r(0, 0, -70 * (-1) ** n_).t(.074 + n_ * .040, .004, .001) for n_ in range(3)); z = z.mat([[0, 1, 0], [1, 0, 0], [0, 0, 1]]) if j else z; ran += z.s_(-sx, -sy, 1).t(p[0], p[1], p[2] - .010)
        s.dazu(ran, g=.7, w=2.4)
    # Planetenlauf: Sonne, sieben Bahnen auf gestaffelten Tiefen, Planeten mit Ringen und Monden
    SO = V(0, M0[1], -.36); s.dazu(faerbe(kugel(.040, (0, 0, 0), '#ffffff', 36, 24, ), lambda P, N, C: mix('#ff9a20', '#fff2a0', stufe(rausch(P, 60, 2, 2), -.5, .5))).t(*SO), art=GLUT, p=.2, q=.25, w=2); ST = s.teil('Strahlen', SO, [('d', 2, .12)]); s.dazu(sum(rohr([(0, .046, 0), (0, .060 if i % 2 else .078, 0)], lambda t: .0044 * (1 - t) + .0004, 7, c=GH).r(0, 0, i * 22.5) for i in range(16)).t(*SO), ST, GLUT, .5, .2, w=1.4); s.dazu(ringrohr(.046, .0028, GO, 40, 7).t(*SO), g=.9)
    PL = [(.085, .0085, '#b8a898', '#e8dcc8', .060, 0), (.125, .0125, '#e8a850', '#fff0c0', .042, 0), (.168, .0140, '#2a78c8', '#6ae0a0', .032, 1), (.206, .0110, '#c8482a', '#f09a6a', .025, 0), (.258, .0245, '#c88a5a', '#fff0d8', .017, 2), (.312, .0200, '#d8b060', '#fff4c8', .012, 3), (.352, .0140, '#3a8ad8', '#a8f0ff', .009, 0)]; neig = np.radians(24)
    for i, (r, d, c1, c2, hz, ex_) in enumerate(PL):
        Bn = s.teil(f'Bahn{i}', SO, [('k', 1, 0, 0, [[0, 0, 0, 0, neig + .05 * i, 0, .10 * (-1) ** i, 1]]), ('s', 5, .03, .03, i * .2)]); s.dazu(ringrohr(r, .0014 + .0002 * i, GO, 80, 6, .9).t(*SO) + sum(kugel(.0028, SO + V(np.cos(a) * r, np.sin(a) * r, 0), GH, 7, 5) for a in np.arange(4) * TAU / 4 + i), Bn, g=.9, w=1.3)
        PT = s.teil(f'Planet{i}', SO, [('k', 1 / hz, i * .37 % 1, 0, [[0, 0, 0, 0, 0, 0, 0, 1], [1 / hz, 0, 0, 0, 0, 0, TAU, 1]])], Bn); pp = SO + V(r, 0, 0); pl = faerbe(kugel(d, (0, 0, 0), '#ffffff', 30, 20), lambda P, N, C: mix(c1, c2, stufe(rausch(P, 2.6 / d, i, 3), -.3, .4)) if i in (0, 2, 3) else mix(c1, c2, .5 + .5 * np.sin(P[:, 1] / d * 9 + 1.2 * rausch(P, 1.6 / d, i, 2)))); s.dazu(pl.t(*pp), PT, g=.5, w=2.6)
        if ex_ == 3: s.dazu(zwei(gitter(lambda u, v: np.stack([np.cos(u * TAU) * d * (1.35 + .85 * v), np.sin(u * TAU) * d * (1.35 + .85 * v), 0 * u], -1), 48, 4, lambda P, N: mix('#b88a4a', '#fff0c8', .5 + .5 * np.sin(np.hypot(P[:, 0], P[:, 1]) / d * 22)))).r(68, 0, 22).t(*pp), PT, w=1.8, beid=True)
        if ex_ in (1, 2): MO = s.teil(f'Mond{i}', pp, [('d', 2, 1.7 if ex_ == 1 else 1.1)], PT); [s.dazu(kugel(.0036 + .001 * j, pp + V(np.cos(j * 2.2) * d * (1.75 + .3 * j), np.sin(j * 2.2) * d * (1.75 + .3 * j), .004), ['#f0ecf8', '#ffd8a0', '#c8d8ff'][j], 9, 6), MO, w=1.6) for j in range(1 if ex_ == 1 else 3)]
    # Sternbilder: Linien aus Licht; p = Fortschritt, q = Nummer/8 (Zeitplan im Shader)
    ORT = [(-.215, .235), (.215, .225), (-.225, -.175), (.225, -.180), (0, .285), (0, -.250)]
    for nr, ((name, (um, inn)), (ox, oy)) in enumerate(zip(TIERE.items(), ORT)):
        sk = .092; z0 = -.130; L = V(ox, oy + M0[1], z0); Q = np.array(um + um[:1]); fein = (spline(np.c_[Q, 0 * Q[:, 0]], 4) if L_.stufe != 'q' else Q)[:, :2]; T = s.teil(f'Stern{nr}', L, [('s', 6, .03, .12, nr / 6), ('s', 5, .05, .07, nr / 6), ('s', 2, .012, .09, nr / 5)]); quer = lambda k: rohr(k, .0017, 6, c='#bfe8ff') if L_.stufe != 'q' else _strich(k, .0021)
        k = np.c_[fein * sk, .012 * np.sin(fein[:, 0] * 2.5)] + L; m = quer(k); d = np.abs(m.P[:, None] - k[None]).sum(2).argmin(1) / len(k); s.dazu(m, T, LINIE, .02 + .70 * d, nr / 8 + .002, w=1.8, starr=L_.stufe == 'q')
        for li in inn: k = np.c_[np.array(li) * sk, np.full(len(li), .012)] + L; m = quer(k) if len(li) > 2 else quer(k); s.dazu(m, T, LINIE, .80, nr / 8 + .002, w=1.4, starr=L_.stufe == 'q')
        F_ = flach(np.array(fein[:-1]) * sk, '#3a6ac8').t(*(L + V(0, 0, -.004))); s.dazu(faerbe(F_, lambda P, N, C: C * .42), T, LINIE, .86, nr / 8 + .002, w=1.0)
        for j in range(0, len(um), 2): p = V(um[j][0] * sk, um[j][1] * sk, .012 * np.sin(um[j][0] * 2.5)) + L; s.dazu(karo(.0062 if j % 4 == 0 else .0045, '#ffffff', .0085 if j % 4 == 0 else .006).t(*p), T, STERN, (j * .13 + nr * .1) % 1, w=2)
    for i in range(46): a, r = q.uniform(0, TAU), .40 * np.sqrt(q.random()); s.dazu(karo(q.uniform(.0014, .0036), ['#ffffff', '#ffe8b0', '#b0d8ff'][i % 3]).t(np.cos(a) * r * 1.3, np.sin(a) * r * 1.3, -q.uniform(.20, .75)), art=STERN, p=q.random(), w=1)
    T = s.teil('Komet', (0, 0, 0), [('k', 13, .3, 0, [[0, -.5, .42, -.5, 0, 0, 0, 0], [.1, -.45, .40, -.5, 0, 0, 0, 1], [1.7, .38, -.02, -.42, 0, 0, 0, 1], [1.9, .48, -.08, -.42, 0, 0, 0, 0], [13, .48, -.08, -.42, 0, 0, 0, 0]])]); s.dazu(rohr([(-.13, .066, 0), (-.05, .025, 0), (0, 0, 0)], lambda t: .0004 + .0045 * t ** 2, 8, c='#dff4ff') + karo(.0085, '#ffffff'), T, GLUT, w=2)
    rahmen(s, 'sterne', 'Karte der Wandelsterne', '#1a1c58', '#ffd86a'); return s
def sternchen_(p, r): return platte(stern2d(5, r * .42, r), .003, .0006, c='#ffe08a', g=.9, woelb=.002).t(*p)

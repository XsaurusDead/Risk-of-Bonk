"""Möbel für die Stuben der Dorfhäuser: Bauernmalerei, Kissen, Geschirr, alles mit kleiner Bewegung."""
from kern import *
from kern import _brocken, _brett
from m_baumbauten import _teppich
from m_markt import rad_gross, eimer, topf, brezel
from m_natur import rose_
MAL = ['#e84868', '#ffc850', '#4cb0c8', '#fff0f0']


def malerei(b, h, seed=1, z=.004):
    """Bauernmalerei: Blumenstrauß mit Ranken, flach auf der xy-Ebene (Mitte im Ursprung)."""
    if not nah(): return M()
    g = rng(seed); m = M(); s = min(b, h)
    for q in (-1, 1): m = m + rohr([(0, -h * .38, z), (q * b * .10, -h * .10, z), (q * b * .26, h * .06, z), (q * b * .22, h * .26, z)], s * .012, 4, 'farbe' if False else 'weiss', '#6cae40')
    m = m + rohr([(0, -h * .38, z), (0, h * .18, z)], s * .014, 4, 'weiss', '#6cae40')
    for i, (x, y, r) in enumerate(((0, .20, .17), (-.24, .24, .12), (.24, .24, .12), (-.20, -.02, .09), (.20, -.02, .09))): m = m + bluete((b * x, h * y, z), (0, 0, 1), s * r, 6 if i else 8, (MAL[(i + seed) % 4], '#fff4c0'), auf=.03)
    k = je(voll=8, pc=6, q=4); w = np.linspace(-1, 1, k); m = m + blaetter(np.stack([w * b * .20, -h * .20 + h * .18 * np.abs(w), 0 * w + z], 1), np.stack([np.sign(w + .01), 0 * w + .6, 0 * w], 1), np.tile([0, 0, 1.], (k, 1)), s * .17, s * .07, np.tile(lin('#78b840'), (k, 1)), 'oval', 1, 'blatt', 'gras', .4, g)
    return m


@modell('Tafel_gedeckt', 'Gedeckter Esstisch', G, stufen=2, ao=.6, note='Tisch 2,2 × 1,0 m mit Tuch, vier Stühle mit Herzlehne, Braten, Brot, Suppe, Krüge, Kerzenleuchter, Blumenvase. Grundfläche 2,6 × 2,3 m, Höhe 0,78 m')
def tafel(a):
    a += tisch(*((2.08, .90) if nah() else (2.2, 1.0)), .78, HELL)
    for x in (-.52, .52):
        for s in (-1, 1): a += stuhl(HELL, [ROT, TUERKIS][s > 0]).r(0, 0 if s < 0 else 180, 0).t(x, 0, s * .78)
    a += tuch(2.26, 1.06, .20, CREME, ROT, 15).t(0, .789, 0) if nah() else quader(2.24, .03, 1.04, 'samt', 0, 0, CREME).t(0, .79, 0)
    if nah():
        a += _bahn(2.32, .34, .800, TUERKIS)
        for x in (-.52, .52):
            for s in (-1, 1): a += teller(.13, CREME, [TUERKIS, ROT][s > 0]).t(x, .797, s * .34) + krug(.045, .10, [ROT, TUERKIS][s > 0]).t(x + .20, .795, s * .30) + rohr([(x - .17, .80, s * .28), (x - .17, .80, s * .42)], .006, 4, 'metall', EI, .9) + rohr([(x + .165, .80, s * .36), (x + .165, .80, s * .45)], .006, 4, 'metall', EI, .9)
        a += teller(.24, CREME, GOLD).t(0, .803, 0) + kugel(.13, nq(je(voll=24, pc=14, q=9)), 'pilz', '#c87838', sy=.75).s_(1.25, 1, 1).t(0, .87, 0) + sum((rohr([(.10, .87, s * .07), (.20, .92, s * .10)], lambda t: .034 - .018 * t, 7, 'pilz', '#b86828') + kugel(.020, nq(6), 'pilz', '#fff0dc').t(.215, .925, s * .105) for s in (-1, 1)), M()) + sum((frucht(.030, ['#90d048', '#ff8a30', '#e83c28'][i % 3], False).t(np.cos(i * .9) * .19, .82, np.sin(i * .9) * .17) for i in range(7)), M())
        a += brot(.30, .065, 12001).r(0, 25, 0).t(-.78, .85, .05) + laib(.09, 12002).t(-.86, .84, -.12) + krug(.075, .20, TUERKIS).t(.80, .795, .08) + dreh([(0, 0), (.09, 0), (.12, .06), (.11, .065), (.02, .03)], nq(14), 'pilz', CREME).t(.80, .795, -.16) + dreh([(.105, .05), (0, .055)], nq(12), 'weiss', '#ff9a50', laengs=False).t(.80, .795, -.16)
        for x in (-.36, .36): a += dreh([(.07, 0), (.06, .02), (.015, .04), (.015, .14), (.03, .16), (0, .16)], nq(12), 'metall', GOLD, 1.).t(x, .795, 0); kerze(a, x, .955, 0, .12, .018, '#fffaf0', .08, int(x > 0))
        a += krug(.05, .14, BLAU_, henkel=False).t(0, .795, -.32) + sum((rose_((np.cos(i * 2.1) * .05, .99 + .03 * (i % 2), -.32 + np.sin(i * 2.1) * .05), (np.cos(i * 2.1), 1.2, np.sin(i * 2.1)), .045, MAL[i % 4], i) + rohr([(0, .92, -.32), (np.cos(i * 2.1) * .05, .98, -.32 + np.sin(i * 2.1) * .05)], .005, 3, 'blatt', '#6cae40') for i in range(3 if pc_() else 2)), M())
        p = (.80, .90, -.16)


def _tafel(b, h, d, c, unten=.72, n=None):
    """Kopfteil aus senkrechten Brettern mit rundem oberem Abschluss."""
    n = n or je(voll=8, pc=7, q=5); f = lambda x: h * (unten + (1 - unten) * np.sqrt(max(0, 1 - (x / (b / 2) * .97) ** 2))); E = np.linspace(-b / 2, b / 2, n + 1); m = M()
    for i in range(n): x0, x1 = E[i], E[i + 1]; X = np.linspace(x0 + .002, x1 - .002, je(voll=5, pc=3, q=2)); q = platte_(sg.Polygon([(x0 + .002, 0), (x1 - .002, 0)] + [(x, f(x)) for x in X[::-1]]), d, c, 'eiche'); q.U = uv('eiche', q.P[:, 1], q.P[:, 0] - x0, .19 * i, 1.); q.C = q.C * (.90 + .10 * ((i * 3) % 4) / 3); m = m + q
    return m + sum((rohr([(E[i], f(E[i]), 0), (E[i + 1], f(E[i + 1]), 0)], d * .62, 5, 'eiche', HELL) for i in range(n)), M())


def _bahn(b, t, y, c):
    """Schmaler Tischläufer entlang x, hängt an beiden Enden herab."""
    P = [(-b / 2 - .035, y - .26), (-b / 2 - .03, y - .03), (-b / 2 + .02, y), (b / 2 - .02, y), (b / 2 + .03, y - .03), (b / 2 + .035, y - .26)]; q = M()
    for (x0, y0), (x1, y1) in zip(P[:-1], P[1:]): v = np.array([(x0, y0, -t / 2), (x1, y1, -t / 2), (x1, y1, t / 2), (x0, y0, t / 2)]); n = norm(np.cross(v[3] - v[0], v[1] - v[0])); q = q + beide(M(v, np.tile(n, (4, 1)), uv('samt', v[:, 0] + v[:, 1], v[:, 2] + t / 2, 0, .5), np.tile(lin(c), (4, 1)), None, np.array([[0, 2, 1], [0, 3, 2]])), .8)
    return q


@modell('Bauernbett', 'Bemaltes Bauernbett', G, stufen=2, ao=.6, note='Breites Holzbett mit bemaltem Kopf- und Fußteil, Flickendecke, Federkissen, schlafendem Teddy, Nachttisch mit Kerze. 2,5 × 2,2 m, Höhe 1,5 m')
def bauernbett(a):
    B, L = 1.5, 2.1; hb = lambda h, d=.05, c=TUERKIS: _tafel(B + .06, h, d, c) if nah() else _brett(sg.Polygon([(-B / 2 - .06, 0), (B / 2 + .06, 0), (B / 2 + .06, h * .72)] + [(np.cos(t) * (B / 2 - .10), h * .72 + np.sin(t) * h * .28) for t in np.linspace(.15, np.pi - .15, je(voll=17, pc=11, q=7, pcf=4, qf=3))] + [(-B / 2 - .06, h * .72)]), d, c)
    for z, h in ((-L / 2, 1.30), (L / 2, .82)):
        a += hb(h).t(0, .10, z) + sum((holz((s * (B / 2 + .06), 0, z), (s * (B / 2 + .06), h * .80 + .14, z), .11, .11, MITTEL) + kugel(.07, nq(je(voll=14, pc=9, q=6, pcf=4, qf=4)), 'eiche', HELL).t(s * (B / 2 + .06), h * .80 + .18, z) for s in (-1, 1)), M())
        if nah(): zz = z + (.03 if z > 0 else .03); a += malerei(.62, .42, 3 + int(z > 0), .0).t(0, h * .66 if z < 0 else h * .56, zz); a += malerei(.62, .30, 5).r(0, 180, 0).t(0, h * .55, z - .03) if z > 0 and False else M()
    a += sum((quader(.05, .24, L, 'eiche', .01 if pc_() else 0, 2, HELL).t(s * (B / 2 + .02), .36, 0) for s in (-1, 1)), M()) + quader(B, .22, L - .08, 'samt', .05 if pc_() else 0, 0, '#fff4e0', bs=2, lf=True).t(0, .48, 0)
    if fern(): a += quader(B + .06, .12, L * .72, 'samt', 0, 0, ROT).t(0, .60, .22); return
    # Flickendecke
    nu, nv = 8, 8; FA = [ROT, CREME, TUERKIS, GELB, CREME, GRUEN, '#e878b0', BLAU_]; fk = je(voll=3, pc=2, q=1); n1, n2 = nu * fk, nv * fk; X = np.linspace(-1, 1, n1 + 1); Z = np.linspace(0, 1, n2 + 1); U, V = np.meshgrid(X, Z, indexing='ij'); w = B / 2 + .06; x = np.clip(U * (w + .26), -w, w); f = np.maximum(0, abs(U * (w + .26)) - w); y = .655 + .035 * np.sin(np.pi * np.clip((U + 1) / 2, 0, 1)) + .018 * np.sin(U * 9 + V * 5) * np.sin(V * 11) - f; x = x + np.sign(U) * f * .10; P = np.stack([x, y, -L * .24 + V * (L * .74)], -1); m = M()
    for i in range(nu):
        for j in range(nv): Q = P[i * fk:(i + 1) * fk + 1, j * fk:(j + 1) * fk + 1].reshape(-1, 3); k = fk + 1; r = np.arange(fk); I = np.concatenate([np.r_[np.stack([r + a_ * k, r + a_ * k + 1, r + (a_ + 1) * k + 1], 1), np.stack([r + a_ * k, r + (a_ + 1) * k + 1, r + (a_ + 1) * k], 1)] for a_ in range(fk)]); N = normalen(Q, I); I, N = (I[:, ::-1], -N) if N[:, 1].mean() < -.05 or (abs(N[:, 1].mean()) < .05 and (N[:, 0] * Q[:, 0]).sum() < 0) else (I, N); m = m + M(Q, N, uv('samt', Q[:, 0] + Q[:, 1], Q[:, 2], .1 * i, .5), np.tile(lin(FA[(i * 3 + j * 5) % 8]) * (.92 + .08 * ((i + j) % 2)), (len(Q), 1)), None, I)
    r = m.kopie(); r.F = r.F[:, ::-1]; r.N = -r.N; r.C = r.C * .7; a += m + r
    for s in (-1, 1): a += kissen(.62, .42, .17, 'samt', '#fffaf0', je(voll=26, pc=14, q=7)).r(-68, 0, 0).t(s * .36, .74, -L / 2 + .30)
    a += kissen(.36, .32, .12, 'samt', ROT, je(voll=20, pc=11, q=6)).r(-60, 0, 0).t(0, .80, -L / 2 + .50)
    T = kugel(.10, nq(je(voll=18, pc=12, q=7)), 'samt', '#c88850').t(0, .08, 0) + kugel(.075, nq(je(voll=18, pc=12, q=7)), 'samt', '#d89858').t(0, .20, .02) + sum((kugel(.030, nq(8), 'samt', '#c88850').t(s * .055, .265, .01) + kugel(.036, nq(8), 'samt', '#c88850', sy=1.5).r(0, 0, s * 40).t(s * .10, .10, .03) + kugel(.038, nq(8), 'samt', '#c88850').t(s * .06, .02, .09) + kugel(.008, 5, 'pilz', '#241814').t(s * .026, .215, .090) for s in (-1, 1)), M()) + kugel(.030, nq(8), 'samt', '#fff0d8').t(0, .185, .080) + kugel(.010, 5, 'pilz', '#241814').t(0, .195, .108); a.teil(T.t(.42, .70, .05), (.42, .70, .05), pulst(.02, 2, 1.6))
    x = B / 2 + .42; a += quader(.46, .04, .40, 'eiche', .01 if pc_() else 0, 0, HELL).t(x, .56, -L / 2 + .25) + quader(.42, .38, .36, 'eiche', .01 if pc_() else 0, 1, TUERKIS).t(x, .35, -L / 2 + .25) + sum((quader(.05, .18, .05, 'eiche', 0, 1, MITTEL).t(x + p * .18, .08, -L / 2 + .25 + q * .14) for p in (-1, 1) for q in (-1, 1)), M()) + kugel(.018, nq(7), 'metall', GOLD, 1.).t(x, .42, -L / 2 + .445) + malerei(.34, .22, 7, 0).t(x, .29, -L / 2 + .435); kerze(a, x + .08, .58, -L / 2 + .22, .14, .024, '#fffaf0', .09, 5); a += quader(.20, .045, .15, 'leder', 0, 0, WEIN_).r(0, 20, 0).t(x - .09, .605, -L / 2 + .28)
    a += quader(1.2, .02, .7, 'samt', 0, 0, '#c03848').t(-B / 2 - .75, .012, .1) if False else M()


@modell('Bauernschrank', 'Bemalter Bauernschrank', G, stufen=2, ao=.6, note='Zweitüriger Schrank mit Rosenmalerei, eine Tür steht offen (Kleider, Hüte, Wäsche), Hutschachteln obenauf, Tür bewegt sich leicht. 1,7 × 0,9 m, Höhe 2,3 m')
def bauernschrank(a):
    B, H, T = 1.5, 1.95, .56; c = TUERKIS
    a += sum((quader(.045, H, T, 'eiche', .01 if pc_() else 0, 1, c).t(s * (B / 2 - .02), .12 + H / 2, 0) for s in (-1, 1)), M()) + quader(B, H, .03, 'eiche', 0, 1, MITTEL).t(0, .12 + H / 2, -T / 2 + .015) + quader(B, .05, T, 'eiche', 0, 0, c).t(0, .14, 0) + quader(B + .16, .10, T + .12, 'eiche', .025 if pc_() else 0, 0, HELL).t(0, .12 + H + .03, 0) + quader(B + .12, .12, T + .08, 'eiche', .02 if pc_() else 0, 0, MITTEL).t(0, .06, 0)
    a += (_tafel(B, .30, .05, c, .2) if nah() else _brett(sg.Polygon([(-B / 2, 0), (B / 2, 0), (.4, .26), (-.4, .26)]), .05, c)).t(0, .12 + H + .08, T / 2) + malerei(.5, .22, 11, 0).t(0, .12 + H + .19, T / 2 + .03)
    def fl(seed): return quader(B / 2 - .03, H - .08, .045, 'eiche', .01 if pc_() else 0, 1, c).t((B / 2 - .03) / 2, H / 2, 0) + (sum((quader(B / 2 - .18, .66, .02, 'eiche', .008 if S.art == 'voll' else 0, 1, CREME).t((B / 2 - .03) / 2, y, .025) + malerei(.42, .52, seed + i, 0).t((B / 2 - .03) / 2, y, .037) for i, y in enumerate((.50, 1.36))), M()) + sum((quader(B / 2 - .18, .66, .012, 'eiche', 0, 1, HELL).t((B / 2 - .03) / 2, y, -.026) for y in (.50, 1.36)), M()) if nah() else M())
    a += fl(21).t(.012, .16, T / 2) + kugel(.026, nq(8), 'metall', GOLD, 1.).t(.07, 1.05, T / 2 + .045)
    t = fl(25); t = t + kugel(.026, nq(8), 'metall', GOLD, 1.).t(B / 2 - .09, .90, .045); regt(a, t.r(0, -62, 0).t(-B / 2 + .01, .16, T / 2), (-B / 2 + .01, 1, T / 2), pendelt(3.5, 1, (0, 1, 0)))
    if nah():
        a += rohr([(-B / 2 + .04, 1.86, 0), (B / 2 - .04, 1.86, 0)], .018, 6, 'eiche', DUNKEL)
        for i, x in enumerate((-.60, -.42, -.24, -.06)):   # Kleider
            cc = [ROT, '#a878d8', GELB, GRUEN][i]; m = flaeche(lambda u, v, x=x, i=i: np.stack([x + .055 * np.sin(u * 13 + i) * v * .6, 1.76 - 1.05 * v, .02 + (u - .5) * (.20 + .28 * v)], -1), nq(je(voll=16, pc=9, q=5)), nq(je(voll=8, pc=5, q=3)), 'samt', cc, minu=5, minv=3, beid=True, skal=.5); y = m.P[:, 1]; m.C = np.where((y < .80)[:, None], lin(CREME), m.C); a.teil(m + rohr([(x, 1.75, -.10), (x, 1.80, .02), (x, 1.75, .14)], .008, 4, 'eiche', HELL) + rohr([(x, 1.80, .02), (x, 1.88, .02)], .005, 4, 'metall', EI), (x, 1.86, .02), pendelt(3, 2 + i % 2, (0, 0, 1), ph=i * .2))
        a += sum((quader(.34, .06, .34, 'samt', .02 if pc_() else 0, 0, [CREME, ROT, TUERKIS, GELB][i], lf=True).t(-.42, .20 + .062 * i, .02) for i in range(4)), M())
        for i, (x, y, r, h, cc) in enumerate(((-.45, 0, .22, .24, ROT), (.05, 0, .20, .30, GELB), (-.43, .24, .17, .18, CREME))): a += dreh([(r, 0), (r, h * .72), (r * 1.05, h * .72), (r * 1.05, h), (0, h)], nq(je(voll=26, pc=16, q=9)), 'papier', cc, hart=40, laengs=False).t(x, .12 + H + .08 + y, -.04) + ringband(r * 1.07, .12 + H + .08 + y + h * .86, .025, .008, TUERKIS, nq(12)).t(x, 0, -.04)
        a += korb(.19, .18, henkel=False).t(.48, .12 + H + .08, -.04)


@modell('Bauernkamin', 'Kamin mit Sims', G, stufen=2, ao=.55, note='Gemauerter Stubenkamin mit loderndem Feuer, Kessel am Schwenkarm, Holzsims mit Uhr (Pendel schwingt), Kräutern und Bildern, Feuerholz, Schaukelstuhl davor. 3,0 × 2,3 m, Höhe 2,7 m, Rückseite an die Wand')
def bauernkamin(a):
    B = 2.0; a += bruchwand(B, 1.28, .62, 12101, [(-.58, 0, .58, .62, .34)], feld=je(voll=.34, pc=.34, q=.24), reihen=je(voll=6, pc=6, q=8), rueck=False, farben=['#d8c8b4', '#c8b8a8', '#e4d4bc', '#b8a8a0']).t(0, 0, 0)
    a += _platten_(B + .5, .75, .06).t(0, 0, .55); a += quader(B + .36, .12, .86, 'eiche', .025 if pc_() else 0, 0, MITTEL).t(0, 1.34, .05)
    for i in range(3):   # Haube
        w0, w1 = [.86, .66, .50][i], [.66, .50, .42][i]; y0 = 1.40 + .44 * i; from_ = _haube(w0, .30 - .02 * i, y0, w1, .28 - .02 * i, y0 + .44); a += from_
    a += quader(.94, .10, .60, 'stein', .02 if pc_() else 0, 0, '#c8b8a8').t(0, 2.74, -.02)
    if nah(): V = np.array([(-.60, 0, .20), (-.60, 1.0, .20), (.60, 1.0, .20), (.60, 0, .20), (-.52, 0, -.24), (-.52, 1.0, -.24), (.52, 1.0, -.24), (.52, 0, -.24)]); I = [(4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (3, 7, 6), (3, 6, 2), (1, 2, 6), (1, 6, 5)]; from m_baumbauten import _innen; a += _innen(V, np.array(I), uv('stein', V[:, 0] + V[:, 2], V[:, 1], 0, .3), '#5a4a48', A3(0, .5, .6))
    a += quader(1.0, .05, .5, 'erde', 0, 0, '#5a4a44').t(0, .07, 0); hz = [((-.32, .13, .10), (.32, .13, .06), .055), ((-.28, .13, -.10), (.30, .14, -.08), .060), ((-.22, .24, -.06), (.24, .23, .08), .050)]
    for p, q, r in hz: a += rohr([p, q], r, nq(je(voll=12, pc=8, q=6, pcf=4, qf=4)), 'rinde', '#8c5c40')
    a += glut((0, .09, -.02), .25, 26, 12110); feuer(a, (0, .20, .02), .50, .19, 12111, 5)
    if nah():
        a += rohr([(-.50, .10, .16), (-.50, .86, .16), (0, .92, .16)], .016, 5, 'metall', EI2, .5); K = dreh(spline([(0, 0), (.10, .01), (.155, .09), (.13, .18), (.15, .20), (.12, .19)], 3), nq(je(voll=22, pc=13, q=8)), 'metall', '#5a5c70', .5, hart=60) + rohr([(np.cos(t) * .14, .19 + np.sin(t) * .17, 0) for t in np.linspace(0, np.pi, 8)], .007, 4, 'metall', EI2, .5); a.teil(K.t(0, .55, .16), (0, .91, .16), pendelt(3, 2, (1, 0, 0)))
        # Sims: Uhr, Kerzen, Teller, Kräuter
        a += _brett(sg.box(-.15, 0, .15, .30).union(sg.Polygon([(-.20, .30), (.20, .30), (0, .48)])), .14, WEIN_).t(-.52, 1.40, .40) + dreh([(.10, 0), (.10, .012), (0, .016)], nq(14), 'papier', '#fff4dc', laengs=False).r(90, 0, 0).t(-.52, 1.58, .472) + rohr([(-.52, 1.58, .492), (-.52, 1.65, .492)], .005, 3, 'metall', '#3a3038') + rohr([(-.52, 1.58, .492), (-.47, 1.60, .492)], .005, 3, 'metall', '#3a3038') + ringband(.10, 0, .02, .008, GOLD, nq(14)).r(90, 0, 0).t(-.52, 1.58, .48); a.teil(rohr([(-.52, 1.44, .29), (-.52, 1.26, .50)], .005, 3, 'metall', GOLD2) if False else rohr([(-.52, 1.40, .51), (-.52, 1.16, .51)], .005, 3, 'metall', GOLD2) + dreh([(.035, 0), (0, .012)], nq(9), 'metall', GOLD, 1.).r(90, 0, 0).t(-.52, 1.15, .51), (-.52, 1.40, .51), pendelt(16, 8, (0, 0, 1)))
        kerze(a, -.12, 1.40, .40, .16, .028, '#fffaf0', .09, 1); kerze(a, .06, 1.40, .42, .11, .028, '#fffaf0', .09, 2)
        for i, (x, cc) in enumerate(((.40, TUERKIS), (.72, ROT))): a += teller(.13, CREME, cc).r(74, 0, 0).t(x, 1.53, .37)
        a += krug(.07, .17, GRUEN).t(.95, 1.40, .36)
        for i, x in enumerate((-.75, .30, .75)): k = je(voll=14, pc=9, q=5); w = np.arange(k) * GOLDW; g = rng(12120 + i); K = blaetter(np.stack([np.sin(w) * .015, -.06 - .01 * np.arange(k) * 9 / k, np.cos(w) * .015], 1), np.stack([np.sin(w) * .4, 0 * w - 1, np.cos(w) * .4], 1), np.stack([np.sin(w), 0 * w + .2, np.cos(w)], 1), .19, .06, rampe([['#3c7a28', '#8cc850'], ['#7a5cd0', '#cbb8ff'], ['#c85838', '#ffb060']][i], g.uniform(0, 1, k)), 'oval', 1, 'blatt', 'gras', .5, g); a.teil(K.t(x, 1.26, .50), (x, 1.28, .50), pendelt(4, 2 + i, (0, 0, 1), ph=i * .3))
        # Holzkorb und Schaukelstuhl
        a += sum((rohr([(1.02 + .0, .10 + .13 * j, .28 - .18 * i + .09 * (j % 2)), (1.45, .10 + .13 * j, .28 - .18 * i + .09 * (j % 2))], .064, nq(je(voll=12, pc=8, q=5)), 'rinde', ['#a87850', '#8c5c40'][(i + j) % 2]) + sum((dreh([(.062, 0), (0, .004)], nq(9), 'eiche', '#f0c890', laengs=False).r(0, 0, -90 * s).t(1.235 + s * .216, .10 + .13 * j, .28 - .18 * i + .09 * (j % 2)) for s in (-1, 1)), M()) for j in range(3) for i in range(3 - (j % 2))), M())
        St = schaukelstuhl(); a.teil(St.r(0, 155, 0).t(-.85, .0, 1.45), (-.85, 0.0, 1.45), pendelt(6, 3, tuple(A3(np.cos(np.radians(155)), 0, -np.sin(np.radians(155))))))
        a.licht.append((0, .6, .5))


def _haube(w0, t0, y0, w1, t1, y1, c='#f4e8d0'):
    from m_markt import _stumpf
    m = M(); E0 = [(-w0, t0), (w0, t0), (w0, -t0), (-w0, -t0)]; E1 = [(-w1, t1), (w1, t1), (w1, -t1), (-w1, -t1)]; n = je(voll=5, pc=3, q=2, pcf=1, qf=1)
    for i in (0, 1, 3): a, b, p, q = (A3(E0[i][0], y0, E0[i][1]), A3(E0[(i + 1) % 4][0], y0, E0[(i + 1) % 4][1]), A3(E1[i][0], y1, E1[i][1]), A3(E1[(i + 1) % 4][0], y1, E1[(i + 1) % 4][1])); T = np.linspace(0, 1, n + 1); L_, R_ = a + (p - a) * T[:, None], b + (q - b) * T[:, None]; P = np.r_[L_, R_]; no = norm(np.cross(b - a, p - a)); k = np.arange(n); F = np.r_[np.stack([k, k + n + 1, k + n + 2], 1), np.stack([k, k + n + 2, k + 1], 1)]; m = m + M(P, np.tile(no, (len(P), 1)), uv('putz', P[:, 0] + P[:, 2], P[:, 1], .1 * i, .5), np.tile(lin(c), (len(P), 1)), None, F)
    return m


def _platten_(b, t, y): from m_markt import _platten; return _platten(b, t, 12199, y=y, feld=.5)


def schaukelstuhl(c=HELL, k=ROT):
    m = stuhl(c, k, .46).t(0, .05, 0)
    for s in (-1, 1): m = m + rohr(spline([(s * .21, .12, -.52), (s * .21, .02, -.18), (s * .21, .015, .12), (s * .21, .09, .44)], je(voll=5, pc=3, q=2)), .022, 6, 'eiche', MITTEL) + rohr([(s * .23, .74, -.20), (s * .25, .72, .12), (s * .23, .52, .16)], .018, 6, 'eiche', c)
    return m


@modell('Vorratsregal', 'Vorratsregal', G, stufen=2, ao=.6, note='Regal 2,0 m breit mit Einmachgläsern, Krügen, Käse, Broten, Säcken, Würsten und Zwiebelzopf an der Stange (schaukeln), Maus holt sich Käse. 2,0 × 0,6 m, Höhe 2,2 m')
def vorratsregal(a):
    B, T = 1.9, .46; Y = (.18, .72, 1.22, 1.70); g = rng(12200)
    for s in (-1, 1): a += holz((s * B / 2, 0, T / 2 - .03), (s * B / 2, 2.15, T / 2 - .03), .07, .07, MITTEL) + holz((s * B / 2, 0, -T / 2 + .03), (s * B / 2, 2.15, -T / 2 + .03), .07, .07, MITTEL)
    for i, y in enumerate(Y): a += quader(B + .06, .045, T, 'eiche', .01 if pc_() else 0, 0, DIELE[i % 4]).t(0, y, 0)
    a += quader(B + .16, .07, T + .08, 'eiche', .015 if pc_() else 0, 0, DUNKEL).t(0, 2.16, 0)
    if fern(): a += sum((quader(B * .85, .24, .3, 'pilz', 0, 0, [HELL, '#e8a854', ROT][i]).t(0, y + .15, 0) for i, y in enumerate(Y[:3])), M()); return
    a += sum((quader(B / 5 - .01, 2.0, .025, 'eiche', 0, 1, DIELE[i % 4]).t(-B / 2 + B / 5 * (i + .5), 1.12, -T / 2 + .012) for i in range(5)), M()) if pc_() else quader(B, 2.0, .025, 'eiche', 0, 1, MITTEL).t(0, 1.12, -T / 2 + .012)
    def glas(c, h=.18, r=.062): return dreh([(0, 0), (r * .92, 0), (r, .015), (r, h * .74), (r * .72, h * .88)], nq(je(voll=16, pc=10, q=6)), 'weiss', c, hart=60) + dreh([(r * .82, h * .86), (r * .82, h), (0, h * 1.03)], nq(10), 'samt', [ROT, TUERKIS, CREME, GELB][int(g.integers(4))], hart=40)
    n = je(voll=11, pc=10, q=6); a += sum((glas(['#e83c28', '#ffb030', '#90d048', '#a04878', '#ffe060', '#ff8a30'][i % 6], .17 + .03 * (i % 3)).t(-B / 2 + .14 + (B - .28) * i / (n - 1), Y[2] + .022, .03 * (-1) ** i) for i in range(n)), M())
    a += kaese(.17).t(-.62, Y[1] + .022, 0) + kaese(.13, '#ffe890', False).t(-.62, Y[1] + .022 + .13, 0) + laib(.14, 1).t(-.18, Y[1] + .10, .02) + laib(.12, 2).t(.12, Y[1] + .09, -.02) + krug(.10, .27, TUERKIS).t(.42, Y[1] + .022, 0) + krug(.085, .23, ROT).t(.68, Y[1] + .022, .04) + krug(.06, .16, GELB, henkel=False).t(.84, Y[1] + .022, -.04)
    a += sack_(.17, .36, '#f0dcb0', '#fff8ea', 1).t(-.70, Y[0] + .022, 0) + sack_(.16, .34, '#e4cc9c', '#e8b050', 2).t(-.34, Y[0] + .022, .02) + kiste_(.46, .22, .36, HELL).t(.10, Y[0] + .022, 0) + haufen(14, .16, .10, .055, ['#e83c28', '#f8c050', '#a8c838'], 3).t(.10, Y[0] + .17, 0) + korb(.17, .18, henkel=False).t(.62, Y[0] + .022, 0) + haufen(9, .12, .08, .040, ['#d8a870', '#c08850'], 4).t(.62, Y[0] + .17, 0)
    a += sum((quader(.055, .24 - .02 * (i % 3), .17, 'leder', 0, 1, [WEIN_, TUERKIS, GELB, GRUEN][i % 4]).t(-.80 + .062 * i, Y[3] + .14, 0) for i in range(je(voll=7, pc=7, q=4))), M()) + fass_(.13, .26, HELL).r(0, 0, 90).t(.20, Y[3] + .16, 0) + topf(.10, .16).t(.55, Y[3] + .022, 0) + topf(.08, .13, '#f09060').t(.76, Y[3] + .022, .03)
    a += rohr([(-B / 2, 2.02, T / 2 + .06), (B / 2, 2.02, T / 2 + .06)], .014, 5, 'eiche', DUNKEL) if False else M(); z = T / 2 + .03
    for i, x in enumerate((-.45, .0, .45)):
        if i == 1: K = sum((kugel(.034, nq(je(voll=10, pc=7, q=5)), 'pilz', ['#e8a050', '#c86858'][j % 2], sy=.9).t(np.sin(j * 2.4) * .032, -.08 - .045 * j, np.cos(j * 2.4) * .032) for j in range(je(voll=9, pc=8, q=5))), M())
        else: K = sum((rohr(spline([(-.05 + .10 * (j % 2), -.06 - .10 * j, 0), (0, -.11 - .10 * j, .02), (.05 - .10 * (j % 2), -.06 - .10 * (j + 1), 0)], 2), lambda t: .022 * np.sin(np.pi * np.clip(t, .08, .92)) ** .4, nq(6), 'pilz', '#b85038') for j in range(je(voll=4, pc=4, q=2))), M())
        a.teil((K + rohr([(0, 0, 0), (0, -.08, 0)], .006, 3, 'seil', '#ffeab8')).t(x, 2.12, z + .05), (x, 2.12, z + .05), pendelt(6, 2 + i, (0, 0, 1), ph=i * .3))
    mz = kugel(.032, nq(je(voll=12, pc=8, q=6)), 'pilz', '#b0a098', sy=.85).s_(1.3, 1, 1).t(0, .028, 0) + kugel(.022, nq(7), 'pilz', '#b0a098').t(.045, .036, 0) + sum((kugel(.012, nq(6), 'pilz', '#ffb8b0').s_(.5, 1, 1).t(.036, .058, s * .016) + kugel(.004, 4, 'pilz', '#1c1410').t(.060, .042, s * .010) for s in (-1, 1)), M()); a.teil(mz.t(-.40, Y[1] + .022, .12), (-.40, Y[1] + .022, .12), pendelt(9, 6, (0, 0, 1))); a += rohr([(-.445, Y[1] + .045, .12), (-.51, Y[1] + .035, .14), (-.55, Y[1] + .05, .11)], .005, 4, 'pilz', '#ffb8b0')


def kaese(r=.17, c='#ffd050', ecke=True):
    w = np.linspace(.0 if not ecke else .55, TAU, je(voll=26, pc=16, q=9)); F = sg.Polygon([(0, 0)] * ecke + [(np.cos(t) * r, np.sin(t) * r) for t in w]); m = _brett(F, r * .75, c, 'pilz').r(-90, 0, 0).t(0, r * .375, 0); return m + (sum((dreh([(.020, 0), (0, .003)], 7, 'pilz', '#d8a030').r(90, 0, 0).t(r * q, r * h, .004) for q, h in ((.3, .4), (.6, .25), (.75, .52))), M()) if ecke and pc_() else M())


@modell('Webstuhl', 'Webstuhl', G, stufen=2, ao=.6, note='Großer Webstuhl mit halbfertigem Mustertuch, Lade schlägt vor und zurück, Schiffchen fliegt, Schäfte heben sich; Garnkorb, Hocker. 1,9 × 1,9 m, Höhe 1,9 m')
def webstuhl(a):
    B, T = 1.4, 1.2
    for s in (-1, 1):
        for z in (-T / 2, T / 2): a += holz((s * B / 2, 0, z), (s * B / 2, 1.85 if z < 0 else 1.05, z), .11, .11, MITTEL)
        a += holz((s * B / 2, .16, -T / 2), (s * B / 2, .16, T / 2), .10, .08, HELL, n=(1, 0, 0)) + holz((s * B / 2, .98, -T / 2), (s * B / 2, .98, T / 2), .10, .08, HELL, n=(1, 0, 0)) + holz((s * B / 2, 1.80, -T / 2), (s * B / 2, 1.80, .10), .10, .08, HELL, n=(1, 0, 0)) + holz((s * B / 2, 1.0, T / 2 - .25), (s * B / 2, 1.80, .06), .08, .07, HELL, n=(1, 0, 0))
    a += holz((-B / 2, 1.82, -T / 2), (B / 2, 1.82, -T / 2), .10, .09, DUNKEL) + holz((-B / 2, 1.82, .06), (B / 2, 1.82, .06), .10, .09, DUNKEL) + holz((-B / 2, .30, T / 2), (B / 2, .30, T / 2), .10, .08, DUNKEL)
    n = nq(je(voll=16, pc=11, q=7, pcf=5, qf=4)); a += rohr([(-B / 2, .93, T / 2 - .04), (B / 2, .93, T / 2 - .04)], .055, n, 'eiche', HELL) + rohr([(-B / 2, .93, -T / 2 + .04), (B / 2, .93, -T / 2 + .04)], .065, n, 'seil', CREME, skal=.4) + rohr([(-B / 2 + .06, .52, T / 2 - .05), (B / 2 - .06, .52, T / 2 - .05)], .085, n, 'samt', TUERKIS, skal=.5)
    # Kette und fertiges Tuch
    b = B - .24; FA = [ROT, CREME, TUERKIS, CREME, GELB, CREME, WEIN_, CREME]; k = 8
    for i in range(k): z0, z1 = T / 2 - .04 - .34 * i / k, T / 2 - .04 - .34 * (i + 1) / k; y = .987; V = np.array([(-b / 2, y, z0), (b / 2, y, z0), (b / 2, y - .003, z1), (-b / 2, y - .003, z1)]); a += beide(M(V, np.tile([0, 1., 0], (4, 1)), uv('samt', V[:, 0], V[:, 2], 0, .5), np.tile(lin(FA[i]), (4, 1)), None, np.array([[0, 1, 2], [0, 2, 3]])), .75)
    if pc_():
        for i in range(9): x = -b / 2 + b * (i + .5) / 9; a += _brett(sg.Polygon([(0, .035), (.035, 0), (0, -.035), (-.035, 0)]), .004, GELB, 'samt').r(-90, 0, 0).t(x, .990, T / 2 - .21)
    a += beide(M(V := np.array([(-b / 2, .985, T / 2 + .018), (b / 2, .985, T / 2 + .018), (b / 2, .55, T / 2 + .035), (-b / 2, .55, T / 2 + .035)]), np.tile([0, 0, 1.], (4, 1)), uv('samt', V[:, 0], V[:, 1], 0, .5), np.tile(lin(TUERKIS), (4, 1)), None, np.array([[0, 2, 1], [0, 3, 2]])), .75)
    m_ = je(voll=40, pc=26, q=12, pcf=4, qf=3); a += sum((rohr([(x, .975, .22), (x, .985, -T / 2 + .06)], .0035 if pc_() else .006, 3, 'seil', [CREME, '#ffe0a0'][i % 2], zu=False) for i, x in enumerate(np.linspace(-b / 2 + .02, b / 2 - .02, m_))), M())
    for j, z in enumerate((-.10, -.20)): Q = quader(B - .16, .04, .025, 'eiche', 0, 0, HELL).t(0, 1.24, z) + quader(B - .16, .04, .025, 'eiche', 0, 0, HELL).t(0, .74, z) + sum((rohr([(x, .75, z), (x, 1.23, z)], .003 if pc_() else .005, 3, 'seil', CREME, zu=False) for x in np.linspace(-b / 2 + .03, b / 2 - .03, je(voll=22, pc=15, q=7, pcf=2, qf=2))), M()) + sum((rohr([(s * .45, 1.25, z), (s * .45, 1.78, z)], .006, 3, 'seil', '#ffeab8') for s in (-1, 1)), M()); regt(a, Q, (0, 1, z), schwebt(.05, 4, ph=.5 * j))
    La = quader(B - .10, .10, .06, 'eiche', .012 if pc_() else 0, 0, MITTEL).t(0, 1.12, .12) + quader(B - .10, .10, .07, 'eiche', .012 if pc_() else 0, 0, MITTEL).t(0, .88, .12) + sum((holz((s * (B / 2 - .10), .84, .12), (s * (B / 2 - .10), 1.78, .06), .06, .04, HELL) for s in (-1, 1)), M()) + (sum((quader(.004, .15, .03, 'metall', 0, 1, GOLD2).t(x, 1.0, .12) for x in np.linspace(-b / 2, b / 2, je(voll=40, pc=22, q=0)))
        , M()) if pc_() else M()); regt(a, La, (0, 1.80, .06), pendelt(7, 4, (1, 0, 0)))
    if nah():
        sh = _brett(sg.Polygon([(-.17, 0), (-.08, .03), (.08, .03), (.17, 0), (.08, -.03), (-.08, -.03)]), .035, '#d89050').r(-90, 0, 0) + rohr([(-.06, .02, 0), (.06, .02, 0)], .016, 6, 'seil', ROT); a.teil(sh.t(-.40, 1.01, .26), (0, 1.01, .26), pendelt(0, 1) if False else Motion('starr', osc=0, osc_c=1, axis=(0, 1, 0))) if False else a.__iadd__(sh.t(-.30, 1.01, .30))
        a += dreh([(0, .46), (.18, .46), (.20, .43), (.18, .41)][::-1], nq(16), 'eiche', HELL, hart=40).t(0, 0, 1.0) + sum((rohr([(np.cos(q) * .10, .43, 1.0 + np.sin(q) * .10), (np.cos(q) * .19, 0, 1.0 + np.sin(q) * .19)], .020, 5, 'eiche', MITTEL) for q in (.5, 2.6, 4.7)), M()) + kissen(.34, .34, .07, 'samt', ROT, je(voll=16, pc=9, q=5)).r(-90, 0, 0).t(0, .49, 1.0)
        a += korb(.20, .20, henkel=False).t(.95, 0, .55) + sum((kugel(.075, nq(je(voll=16, pc=10, q=6)), 'seil', FA[(i * 2) % 8], skal=.4).t(.95 + np.cos(i * 2.1) * .09, .19 + .05 * (i == 3), .55 + np.sin(i * 2.1) * .09) for i in range(4)), M()) + kugel(.07, nq(je(voll=16, pc=10, q=6)), 'seil', ROT, skal=.4).t(.62, .07, .95) + rohr([(.62, .02, .95), (.48, .01, 1.12), (.55, .01, 1.30), (.35, .01, 1.36)], .005, 3, 'seil', ROT)


@modell('Bauernkueche', 'Küchenzeile mit Herd', G, stufen=2, ao=.6, note='Gemauerter Herd mit Feuer, zwei dampfende Töpfe, Spülstein mit Pumpe, Arbeitsplatte mit Gemüse, Pfannen und Kellen an der Stange (schaukeln), Wandbord mit Tellern. 3,2 × 0,9 m, Höhe 2,1 m, Rückseite an die Wand')
def kueche(a):
    H = .88; T = .72; a += ziegelwand(1.25, H - .06, T, 12301, [(-.28, .16, .28, .56)]).t(-.95, 0, 0); a += quader(1.32, .07, T + .08, 'metall', .015 if pc_() else 0, 0, '#5a5c70', g=.4).t(-.95, H - .03, 0)
    a += quader(1.85, .07, T + .06, 'eiche', .015 if pc_() else 0, 0, HELL).t(.66, H - .03, 0) + quader(1.75, .70, T - .08, 'eiche', .01 if pc_() else 0, 1, TUERKIS).t(.66, .47, -.02) + quader(1.75, .10, T - .16, 'eiche', 0, 0, DUNKEL).t(.66, .05, -.02)
    if fern(): return
    for i, x in enumerate((.10, .66, 1.22)): a += quader(.50, .58, .025, 'eiche', .008 if pc_() else 0, 1, CREME).t(x, .47, T / 2 - .05) + malerei(.36, .42, 31 + i, 0).t(x, .47, T / 2 - .035) + kugel(.018, nq(7), 'metall', GOLD, 1.).t(x + .20, .62, T / 2 - .03)
    from m_baumbauten import _innen
    V = np.array([(-.29, .16, .33), (-.29, .60, .33), (.29, .60, .33), (.29, .16, .33), (-.29, .16, -.1), (-.29, .60, -.1), (.29, .60, -.1), (.29, .16, -.1)]) + [-.95, 0, 0]; a += _innen(V, np.array([(4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (3, 7, 6), (3, 6, 2), (1, 2, 6), (1, 6, 5), (0, 4, 7), (0, 7, 3)]), uv('stein', V[:, 0] + V[:, 2], V[:, 1], 0, .3), '#4a3c3c', A3(-.95, .35, .6)); a += glut((-.95, .18, .12), .20, 16, 12310); feuer(a, (-.95, .20, .12), .26, .12, 12311, 2)
    # Töpfe
    for i, (x, z, r, c) in enumerate(((-1.22, -.02, .17, '#c87048'), (-.68, .04, .14, '#6a6c80'))): a += dreh([(0, 0), (r * .94, 0), (r, .02), (r, r * 1.05), (r * 1.06, r * 1.08), (r * .94, r * 1.05), (r * .92, r * .8)], nq(je(voll=24, pc=15, q=9)), 'metall', c, .8, hart=45).t(x, H, z) + sum((rohr([(x + s * r, H + r * .8, z - .035), (x + s * (r + .05), H + r * .82, z), (x + s * r, H + r * .8, z + .035)], .009, 4, 'metall', c, .8) for s in (-1, 1)), M())
    a += dreh([(.16, .13), (0, .14)], nq(13), 'weiss', '#ffb050', laengs=False).t(-1.22, H, -.02) + sum((frucht(.022, ['#e83c28', '#90d048', '#ffd850'][i % 3], False).t(-1.22 + np.cos(i * 2.4) * .09, H + .145, -.02 + np.sin(i * 2.4) * .09) for i in range(6)), M()); de = dreh([(.145, 0), (.10, .035), (0, .045)], nq(13), 'metall', '#6a6c80', .8).t(0, .148, 0) + kugel(.022, nq(7), 'eiche', DUNKEL).t(0, .21, 0); a.teil(de.t(-.68, H, .04), (-.68, H + .15, .04), pendelt(3.5, 14, (.3, 0, 1)))
    a += rohr([(-1.16, H + .14, .0), (-1.05, H + .42, .08)], .011, 5, 'eiche', HELL)
    # Spülstein mit Pumpe
    a += quader(.52, .16, .44, 'stein', .02 if pc_() else 0, 0, '#dcd0bc').t(1.20, H - .01, .02) + quader(.42, .015, .34, 'weiss', 0, 0, WASSER).t(1.20, H + .075, .02) + rohr(spline([(1.20, H + .05, -.24), (1.20, H + .42, -.24), (1.20, H + .50, -.12), (1.20, H + .40, -.02)], 3), .026, nq(je(voll=10, pc=7, q=5)), 'metall', GOLD2, .9); a.teil(rohr([(1.20, H + .40, -.26), (1.40, H + .62, -.30)], .014, 5, 'metall', EI2) + kugel(.028, nq(7), 'eiche', ROT).t(1.41, H + .63, -.30), (1.20, H + .40, -.26), pendelt(14, 2, (0, 0, 1))); p = (1.20, H + .36, -.02); a.teil(kugel(.013, nq(5), 'weiss', '#c8f4ff').s_(1, 1.5, 1).t(*p), p, Motion('tropfen', bob=.14, bob_c=5, smin=.6))
    # Brett mit Gemüse
    a += quader(.46, .025, .30, 'eiche', .008 if pc_() else 0, 0, MITTEL).t(.42, H + .02, .06) + sum((rohr([(.30 + .05 * i, H + .05, -.04), (.33 + .05 * i, H + .05, .14)], lambda t: .010 + .014 * t, 6, 'pilz', '#ff8a30') for i in range(3)), M()) + frucht(.05, '#e83c28').t(.56, H + .08, .02) + frucht(.045, '#f8c050').t(.60, H + .075, .13) + _brett(sg.Polygon([(0, 0), (.16, .0), (.16, .035), (.02, .045)]), .006, EI, 'metall').r(-90, 30, 0).t(.44, H + .040, .17) + brot(.28, .06, 12330).r(0, 60, 0).t(.0, H + .06, .05); a += krug(.07, .20, ROT).t(.82, H, -.15) + sum((rohr([(.82, H + .15, -.15), (.82 + .04 * (i - 1), H + .36, -.15 + .03 * (i % 2))], .009, 4, 'eiche', [HELL, MITTEL][i % 2]) for i in range(3)), M())
    # Stange mit Pfannen, Wandbord mit Tellern
    y = 1.55; a += rohr([(-1.6, y, -.26), (1.55, y, -.26)], .016, 6, 'metall', EI2, .7)
    for i in range(je(voll=6, pc=6, q=5)):
        x = -1.45 + .27 * i; c = ['#c87048', '#6a6c80', '#c89050'][i % 3]; K = (dreh([(0, 0), (.085 + .015 * (i % 2), 0), (.10 + .015 * (i % 2), .035), (.09 + .015 * (i % 2), .035), (.08, .010)], nq(je(voll=18, pc=12, q=7)), 'metall', c, .8, hart=40).r(90, 0, 0).t(0, -.36, 0) if i % 2 == 0 else dreh([(0, 0), (.035, .010), (.045, .035)], nq(9), 'metall', c, .8, hohl=True).r(70, 0, 0).t(0, -.32, 0)) + rohr([(0, 0, 0), (0, -.28, 0)], .009, 4, 'metall', c, .8); a.teil(K.t(x, y, -.235), (x, y, -.235), pendelt(5, 2 + i % 3, (0, 0, 1), ph=i * .17))
    a += quader(1.55, .04, .20, 'eiche', .01 if pc_() else 0, 0, HELL).t(.72, 1.72, -.26) + quader(1.55, .04, .20, 'eiche', .01 if pc_() else 0, 0, HELL).t(.72, 2.06, -.26) + sum((quader(.04, .42, .20, 'eiche', 0, 1, MITTEL).t(.72 + s * .76, 1.88, -.26) for s in (-1, 1)), M()) + sum((teller(.13, CREME, [TUERKIS, ROT, GELB][i % 3]).r(76, 0, 0).t(.12 + .30 * i, 1.875, -.29) for i in range(5 if pc_() else 4)), M()) + sum((krug(.05, .13, [ROT, GRUEN, BLAU_, GELB][i]).t(.20 + .32 * i, 2.08, -.26) for i in range(4)), M())


@modell('Wiege', 'Wiege mit Mobile', G, stufen=2, ao=.6, note='Bemalte Schaukelwiege mit Himmel, schlafendes Kätzchen unter der Decke, drehendes Sternen-Mobile. 1,1 × 0,8 m, Höhe 1,8 m')
def wiege_(a):
    L, B = .95, .56; K = Samm(); sr = sg.Polygon([(-B / 2 + .06, 0), (B / 2 - .06, 0), (B / 2 + .02, .36), (.12, .44), (0, .40), (-.12, .44), (-B / 2 - .02, .36)])
    for s in (-1, 1): K += _brett(sr if s < 0 else sg.Polygon([(-B / 2 + .06, 0), (B / 2 - .06, 0), (B / 2 + .02, .30), (-B / 2 - .02, .30)]), .035, TUERKIS).r(0, 90, 0).t(s * L / 2, .16, 0) + rohr([(s * L / 2, .15 - .055 * np.cos(t * 1.1) + .0, np.sin(t) * .38) for t in np.linspace(-1.2, 1.2, je(voll=13, pc=9, q=6, pcf=3, qf=3))], .024, nq(je(voll=8, pc=6, q=4)), 'eiche', MITTEL)
    for s in (-1, 1): K += quader(L, .32, .028, 'eiche', .008 if pc_() else 0, 0, TUERKIS).r(-s * 13, 0, 0).t(0, .32, s * (B / 2 - .015)) + (malerei(.62, .24, 41, 0).r(0, 0 if s > 0 else 180, 0).r(-13 * s if s > 0 else 13, 0, 0).t(0, .32, s * (B / 2 + .005)) if nah() else M())
    K += quader(L - .06, .03, B - .14, 'eiche', 0, 0, HELL).t(0, .18, 0) + kissen(L - .10, B - .06, .14, 'samt', '#fff4e0', je(voll=22, pc=12, q=6)).r(-90, 0, 0).t(0, .26, 0) if nah() else quader(L - .06, .16, B - .1, 'samt', 0, 0, CREME).t(0, .27, 0)
    if nah():
        K += kissen(.60, B - .02, .16, 'samt', ROT, je(voll=22, pc=12, q=6)).r(-90, 0, 0).t(.14, .34, 0) + kissen(.26, .34, .10, 'samt', '#fffaf0', je(voll=16, pc=9, q=5)).r(-90, 0, 0).t(-.32, .35, 0); ko = kugel(.075, nq(je(voll=18, pc=12, q=7)), 'pilz', '#e8e0d8', sy=.88) + kugel(.034, nq(8), 'pilz', '#ffffff', sy=.7).t(.018, -.012, .062) + kugel(.009, 5, 'pilz', '#ff9aa0').t(.018, .0, .094) + sum((dreh([(.026, 0), (0, .055)], nq(6), 'pilz', '#d0c8c0').r(0, 0, -s * 18).t(s * .042, .052, 0) + rohr([(s * .032 - .012, .018, .068), (s * .032, .010, .071), (s * .032 + .012, .018, .068)], .003, 3, 'pilz', '#4a3c38') for s in (-1, 1)), M()); K += ko.r(-50, 90, 0).t(-.30, .45, 0)
    # Himmel
        m = M()
        for sg_ in (-1, 1): m = m + flaeche(lambda u, v, sg_=sg_: (lambda w, r: np.stack([-L / 2 - .02 + r * np.cos(w), 1.36 - .92 * v ** 1.15, sg_ * r * np.sin(w)], -1))(np.radians(38 + 105 * u) , (.02 + .33 * v ** .8) * (1 + .05 * np.sin(u * 26) * v)), nq(je(voll=22, pc=13, q=7)), nq(je(voll=10, pc=6, q=4)), 'samt', '#fff0f4', minu=7, minv=4, beid=True, skal=.5)
        m.C = np.where((m.P[:, 1] < .50)[:, None], lin('#ffb0c8'), m.C)
        K += m + rohr([(-L / 2 - .02, .30, 0), (-L / 2 - .02, 1.40, 0)], .016, 5, 'eiche', MITTEL) + kugel(.03, nq(8), 'metall', GOLD, 1.).t(-L / 2 - .02, 1.42, 0)
    o = (0, .05, 0)
    if fern(): a += K.fest
    else: a.teil(K.fest, o, pendelt(6, 3, (1, 0, 0)))
    if nah():
        a += rohr(spline([(L / 2 + .16, 0, 0), (L / 2 + .16, 1.35, 0), (L / 2 + .02, 1.72, 0), (.05, 1.78, 0)], 4), .018, nq(je(voll=8, pc=6, q=4)), 'eiche', HELL) + dreh([(.18, 0), (.17, .03), (.03, .05), (0, .05)], nq(14), 'eiche', MITTEL).t(L / 2 + .16, 0, 0); m = rohr([(-.24, 1.60, 0), (.24, 1.60, 0)], .007, 4, 'eiche', HELL) + rohr([(0, 1.60, -.24), (0, 1.60, .24)], .007, 4, 'eiche', HELL) + rohr([(0, 1.60, 0), (0, 1.77, 0)], .004, 3, 'seil', CREME)
        for i in range(4): w = i * np.pi / 2; x, z = np.cos(w) * .23, np.sin(w) * .23; m = m + rohr([(x, 1.60, z), (x, 1.40 - .05 * (i % 2), z)], .003, 3, 'seil', CREME) + (stern(.060, .014, 5, GOLD).t(x, 1.35 - .05 * (i % 2), z) if i % 2 == 0 else _brett(sg.Point(0, 0).buffer(.055, 6).difference(sg.Point(.028, .014).buffer(.046, 6)), .014, '#fff0a0', 'metall').t(x, 1.34 - .05, z))
        a.teil(m, (0, 1.6, 0), dreht(1))


@modell('Badezuber', 'Badezuber', G, stufen=2, ao=.6, note='Großer Holzzuber mit Schaum, badender Ente, Seifenblasen, Bürste, Handtuchständer, Fußbank. 2,2 × 1,6 m, Höhe 1,3 m')
def badezuber(a):
    n = je(voll=48, pc=28, q=15, pcf=8, qf=6); m = dreh([(.66, 0), (.72, .30), (.78, .66), (.72, .66), (.66, .10)], nq(n), 'eiche', HELL, hart=35).s_(1.18, 1, 1); a += m; k = je(voll=22, pc=20, q=14, pcf=0, qf=0)
    if nah(): a += sum((dreh([(r, y - .035), (r + .014, y - .035), (r + .014, y + .035), (r, y + .035)], nq(n), 'metall', EI2, .6, hart=30, laengs=False).s_(1.18, 1, 1) for y, r in ((.12, .69), (.50, .755))), M())
    a += dreh([(.72, .54), (0, .54)], nq(n), 'weiss', '#7cd8e8', laengs=False).s_(1.18, 1, 1)
    if fern(): return
    g = rng(12500)
    for i in range(je(voll=26, pc=18, q=8)): w = i * 2.4; r = .60 * np.sqrt((i + .5) / 26); s = g.uniform(.07, .13); a += kugel(s, nq(je(voll=12, pc=8, q=6)), 'weiss', '#fbfeff', sy=.75).t(np.cos(w) * r * 1.1 + (.12 if i % 3 else 0), .55 + .02 * (i % 3), np.sin(w) * r) if not (abs(np.cos(w) * r + .25) < .18 and abs(np.sin(w) * r) < .16) else M()
    e = kugel(.075, nq(je(voll=16, pc=11, q=7)), 'pilz', '#ffd840', sy=.8).s_(1.25, 1, 1) + kugel(.050, nq(je(voll=14, pc=10, q=6)), 'pilz', '#ffd840').t(.065, .080, 0) + _brett(sg.Polygon([(0, .012), (.05, 0), (0, -.012)]), .035, '#ff8a30', 'pilz').t(.105, .078, 0) + sum((kugel(.007, 5, 'pilz', '#1c1410').t(.092, .096, s * .030) for s in (-1, 1)), M()) + dreh([(.03, 0), (0, .05)], 6, 'pilz', '#ffc820').r(0, 0, 60).t(-.085, .02, 0); a.teil(e.t(-.25, .60, 0), (-.25, .58, 0), pendelt(9, 3, (1, 0, .4), bob=.012, bob_c=4))
    for i in range(je(voll=10, pc=8, q=4)): p = (g.uniform(-.6, .6), .75, g.uniform(-.45, .45)); a.teil(kugel(.030 + .012 * (i % 3), nq(je(voll=12, pc=8, q=6)), 'weiss', ['#d8f8ff', '#ffe0f8', '#e8ffe0'][i % 3]).stoff('aqua' if i % 3 == 0 else 'lila' if i % 3 == 1 else 'gruen').t(*p), p, funkelt(1.3, 2 + i % 3, ph=i * .13 % 1))
    # Handtuchständer, Fußbank, Bürste, Eimer
    x = -1.18; a += sum((holz((x, 0, s * .32), (x, 1.05, s * .32), .05, .05, MITTEL) + holz((x - .20, .03, s * .32), (x + .20, .03, s * .32), .06, .05, MITTEL) for s in (-1, 1)), M()) + rohr([(x, 1.03, -.36), (x, 1.03, .36)], .020, 6, 'eiche', HELL) + rohr([(x, .62, -.32), (x, .62, .32)], .016, 6, 'eiche', HELL)
    m = flaeche(lambda u, v: np.stack([x + np.where(v < .5, 1, -1) * (.028 + .03 * abs(2 * v - 1)), 1.05 - .55 * abs(2 * v - 1) ** 1.2 + 0 * u, (u - .5) * .46 + .012 * np.sin(v * 20)], -1), nq(je(voll=10, pc=6, q=4)), nq(je(voll=18, pc=12, q=8)), 'samt', ROT, minu=3, minv=8, beid=True, skal=.5); y = m.P[:, 1]; m.C = np.where((abs(y - .60) < .035)[:, None], lin(CREME), m.C); a.teil(m, (x, 1.05, 0), pendelt(3, 2, (0, 0, 1)))
    a += quader(.62, .05, .30, 'eiche', .012 if pc_() else 0, 0, HELL).t(.1, .24, 1.0) + sum((quader(.05, .23, .26, 'eiche', 0, 1, MITTEL).t(.1 + s * .24, .115, 1.0) for s in (-1, 1)), M()) + quader(.13, .05, .08, 'samt', .02 if pc_() else 0, 0, '#ffd0e0', lf=True).t(-.02, .29, 1.0) + quader(.15, .03, .06, 'eiche', 0, 0, HELL).t(.24, .30, 1.0) + quader(.14, .03, .05, 'stroh', 0, 0, '#fff0c0').t(.24, .275, 1.0) + eimer(.15, .26, WASSER).t(1.12, 0, .55)

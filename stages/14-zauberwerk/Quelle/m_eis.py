"""Eis, Wasser und Sturm: Splitter, Lanzen, Schildplatte, Eiswall, Schneestern, Flutschlange, Delfin, Sturmring, Windsichel, Donnerkeil."""
from hilfe import *
TIEF, HELL = '#1668b0', '#c8f6ff'


@modell('Eissplitter', 'Eissplitter', 'Eis', None)
def _(a):
    m = spitze((0, 0, 0), (0, 1, 0), .30, .046, 6, ('#3c9ce0', '#f4feff'), seed=3, bauch=.2, ringe=5, schief=.05) + spitze((0, .02, 0), (0, -1, 0), .20, .042, 6, ('#3c9ce0', '#8ad8ff'), seed=4, bauch=.2, ringe=3, schief=.05)
    for i in range(5): w = i * TAU / 5; d = A3(np.cos(w), 0, np.sin(w)); m = m + spitze(d * .024 + UP * (-.03 - .012 * (i % 2)), d * .75 - UP * .65, .115, .018, 5, (TIEF, HELL), seed=10 + i, bauch=.2, ringe=2)
    a += vorn(m) + vorn(torus(.050, .0055, 24, 6, stoff='weiss', c='#dffaff').stoff('leucht'))


@modell('Eislanze', 'Eislanze', 'Eis', None)
def _(a):
    m = spitze((0, .16, 0), (0, 1, 0), .52, .058, 6, ('#3c9ce0', '#f8ffff'), seed=5, bauch=.12, ringe=8, schief=.04)
    t = np.linspace(0, 1, je(voll=60, pc=30, q=12))
    for s in range(3): w = t * 7.5 + s * TAU / 3; m = m + rohr(np.stack([np.cos(w) * .020 * (1 - .4 * t), .20 - t * .78, np.sin(w) * .020 * (1 - .4 * t)], 1), lambda k: .017 * (1 - k * .75), je(voll=7, pc=5, q=4), 'eis', ('#8ad4ff', '#4aa4e8', '#d8f8ff')[s]).stoff('leucht')
    for i in range(6): w = i * TAU / 6; d = A3(np.cos(w), 0, np.sin(w)); m = m + spitze(d * .03 + UP * .19, d * .9 + UP * (.45 if i % 2 else -.55), .17 if i % 2 else .13, .026, 5, (TIEF, HELL), seed=20 + i, bauch=.2, ringe=3)
    m = m + sum(torus(r, .006, 26, 6, stoff='metall', c=SI).t(0, y, 0) for r, y in ((.052, .16), (.036, .02), (.030, -.12))) + kristallkranz(5, .012, .15, .018, (TIEF, HELL), (0, -1.6, 0), 9, y=-.44); a += vorn(m)


@modell('Gletscherspeer', 'Gletscherspeer', 'Eis', None)
def _(a):
    m = spitze((0, .10, 0), (0, 1, 0), 1.05, .150, 8, ('#2c80cc', '#f8ffff'), seed=8, bauch=.10, ringe=11, schief=.05) + spitze((0, .16, 0), (0, -1, 0), .80, .120, 8, ('#2c80cc', '#7accf6'), seed=9, bauch=.10, ringe=7, schief=.08)
    for i in range(8): w = i * TAU / 8; d = A3(np.cos(w), 0, np.sin(w)); m = m + spitze(d * .10 + UP * .12, d * .8 + UP * (.75 if i % 2 else .2), .40 if i % 2 else .27, .052, 6, (TIEF, HELL), seed=30 + i, bauch=.2, ringe=4)
    m = m + kristallkranz(je(voll=12, pc=10, q=6), .085, .24, .034, (TIEF, HELL), (0, -1.5, 0), 5, y=-.18) + kristallkranz(je(voll=9, pc=8, q=4), .05, .18, .026, (TIEF, HELL), (0, -1.9, 0), 6, y=-.42) + brocken((.155, .075, .155), 6, 16, 8, 6, c='#e8f8ff', c2='#8cc8ec', stoff='eis', mat='leucht').t(0, .11, 0)
    H = m; a += vorn(m); [a.__iadd__(vorn(ader([(np.cos(w) * .14, .30, np.sin(w) * .14), (np.cos(w + .2) * .115, .55, np.sin(w + .2) * .115), (np.cos(w - .1) * .072, .82, np.sin(w - .1) * .072)], .008, '#f0ffff'))) for w in (0.4, 2.5, 4.6)]


def strauch(a, L, seed, r=1.0):
    for i, (x, z, nx, nz, h, w) in enumerate(L[:je(voll=99, pc=99, q=max(3, len(L) - 3))]): a += spitze((x, -.05, z), (nx, 1, nz), h, w * r, 6 if i % 2 else 7, (TIEF, HELL), seed=seed + i, ringe=6)
    a += kristallkranz(je(voll=15, pc=9, q=3), .22, .14, .030, (TIEF, '#eaffff'), (0, 1.1, 0), seed * 7, y=-.02, ringe=2) + erdkranz(.20, 7, seed, '#cfe6f4', 'eis', .065, '#8fc0e0', mat='leucht')
@modell('Eisstachel1', 'Eisstachel', 'Eis', None)
def _(a): strauch(a, [(0, 0, .03, .10, 1.04, .125), (.12, .05, .42, .16, .66, .080), (-.12, .03, -.46, .10, .58, .074), (.02, -.12, .06, -.50, .50, .070), (.05, .13, .14, .62, .42, .060), (-.09, -.10, -.55, -.5, .33, .05), (.13, -.08, .7, -.4, .30, .046)], 11)
@modell('Eisstachel2', 'Eisklinge', 'Eis', None)
def _(a): strauch(a, [(-.03, 0, -.10, .16, .98, .105), (.09, .02, .26, .10, .84, .092), (-.12, -.03, -.62, -.08, .50, .066), (.02, .12, -.04, .56, .54, .062), (.12, -.09, .52, -.42, .42, .058), (-.05, -.12, -.2, -.72, .36, .05)], 27)


@modell('Eisplatte', 'Schildplatte aus Eis', 'Eis', None)
def _(a):
    """Sechseck in der xy-Ebene, Vorderseite nach +z, Umkreis 0.5."""
    h = np.radians(np.arange(6) * 60 + 30); H = lambda r: np.stack([np.cos(h) * r, np.sin(h) * r], 1); a += platte(H(.44), .035, .012, 'eis', '#58b4ec', woelb=.055).stoff('leucht').t(0, 0, -.018)
    for i in range(6): p, q = H(.47)[i], H(.47)[(i + 1) % 6]; a += rohr([(*p, 0), (*q, 0)], .022, je(voll=8, pc=6, q=4), 'metall', SI) + kristall(.036, .10, 6, 'leucht', '#e8ffff').r(90, 0, 0).t(*p, .01) + spitze((*(p * .3), .045), (*p, .10), .24, .032, 5, ('#5ab8f0', '#f0ffff'), seed=40 + i, ringe=3)
    a += kristall(.065, .10, 6, 'leucht', '#f8ffff').r(90, 0, 0).t(0, 0, .075) + rune('raute', .16, .008, '#f0ffff').t(0, 0, -.026)


@modell('Eiswall1', 'Eiswall, Säulenblock', 'Eis', None)
def _(a):
    """Gut 1 m breit (x), 0,5 m tief, etwa 2,3 m hoch: gewachsene Eissäulen hinter kleineren."""
    g = np.random.default_rng(5); L = [(-.36, -.06, 1.85, .20), (.02, -.08, 2.30, .235), (.38, -.05, 1.98, .205), (-.18, .12, 1.36, .17), (.21, .13, 1.54, .175), (-.44, .15, .86, .14), (.46, .16, .98, .14), (.02, .21, .74, .13), (-.20, -.20, 1.5, .15), (.24, -.21, 1.3, .15)]
    for i, (x, z, h, r) in enumerate(L[:je(voll=10, pc=10, q=6)]): a += spitze((x, -.10, z), (g.uniform(-.05, .05), 1, g.uniform(-.04, .07)), h + .1, r, 7 if i % 2 else 6, (TIEF, HELL), seed=50 + i, bauch=.5, ringe=7, schief=.05)
    n = je(voll=20, pc=14, q=5)
    for i in range(n): x = -.5 + (i + .5) / n; a += spitze((x, -.04, g.uniform(.20, .30)), (g.uniform(-.4, .4), 1, g.uniform(.2, .7)), g.uniform(.16, .40), g.uniform(.035, .06), 5, (TIEF, '#eaffff'), seed=80 + i, ringe=2)
    for i in range(je(voll=9, pc=7, q=3)): a += brocken((g.uniform(.07, .13), .06, .09), 90 + i, 10, 8, 5, c='#eaf8ff', c2='#9cd0f0', stoff='eis', mat='leucht').t(-.48 + i * .12 * (1 if S.art != 'q' else 3), .02, .33 + g.uniform(-.04, .04))


@modell('Eisstern', 'Schneestern', 'Eis', None)
def _(a):
    """Sechsstrahliger Stern in der xy-Ebene, Umkreis 0.5."""
    for i in range(6):
        m = spitze((0, .04, 0), (0, 1, 0), .46, .034, 6, ('#6ac4f8', '#f8ffff'), seed=3, bauch=.4, ringe=4, schief=0)
        for y, l in ((.15, .10), (.24, .15), (.33, .11)):
            for s in (1, -1): m = m + spitze((0, y, 0), (s * .8, .6, 0), l, .017, 5, ('#6ac4f8', '#f8ffff'), seed=int(y * 100) + s, bauch=.3, ringe=2, schief=0)
        a += m.r(0, 0, i * 60)
    a += kristall(.075, .11, 6, 'leucht', '#e0fbff').r(90, 0, 0) + platte(stern2d(6, .055, .125), .024, .006, 'eis', '#a8e4ff').stoff('leucht').t(0, 0, -.012)


@modell('Eisbrocken', 'Eisbrocken', 'Eis', None)
def _(a): a += klotz((.5, .42, .46), 3, 16, c='#7cc4ec', c2='#d8f6ff', stoff='eis', schief=.4, schnitt=(.66, .92), mat='leucht') + spitze((.28, .20, .1), (.8, .7, .3), .42, .10, 6, (TIEF, HELL), seed=4) + spitze((-.2, .22, -.12), (-.5, .9, -.4), .34, .08, 5, (TIEF, HELL), seed=5)


@modell('Flutschlange', 'Flutschlange', 'Wesen', None)
def _(a):
    """Kopf eines Wasserdrachen, Hals läuft nach +z aus; windet sich im Shader."""
    B = lambda *p: A3(*p)
    def f(P):
        Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); k = sdf.smin(sdf.cone(Q, B(.02, .02, -.18), B(.018, -.005, -.36), .062, .030), sdf.cone(Q, B(0, .02, -.16), B(0, 0, .18), .072, .058), .05); k = sdf.smin(k, sdf.cone(Q, B(0, 0, .18), B(0, 0, .72), .058, .012), .05)
        k = sdf.smin(k, sdf.cone(Q, B(.045, .068, -.24), B(.060, .072, -.15), .015, .017), .02); k = sdf.smax(k, -sdf.ellipsoid(Q, B(.062, .040, -.22), B(.018, .013, .024)), .006); return sdf.smax(k, -np.maximum(np.abs(Q[:, 1] + .018 + .10 * np.minimum(0, Q[:, 2] + .22)) - .006 - .11 * np.clip(-Q[:, 2] - .24, 0, 1), Q[:, 2] + .19), .008)
    a += weichform(f, (-.14, -.14, -.42), (.14, .16, .76), .0065, 8000, c='#808080')
    for s in (1, -1):
        X = A3(s, 1, 1); a += kugel(.012, 10, 'weiss', '#ffffff').stoff('geist').t(s * .058, .042, -.222) + dorn(spline(np.array([(.04, .075, -.12), (.07, .12, -.02), (.08, .14, .12)]) * X, 4), .017, .002, 9, 'weiss', ('#8a8a8a', '#ffffff'), 4, 'geist', 3, .05)
        for i in range(je(voll=6, pc=5, q=3)): a += federn([(s * .065, .01 - i * .008, -.12 + i * .02)], [(s * (.9 - i * .06), .35 - i * .16, .7)], [(0, .3, -1)], .17 - i * .010, .045, .9, haeng=.15)
        a += rohr(spline(np.array([(.025, .0, -.35), (.075, -.03, -.36), (.11, -.02, -.25), (.12, .03, -.10)]) * X, 5), lambda t: .006 * (1 - t) + .0015, 6, 'weiss', '#ffffff').stoff('geist')
    n = je(voll=15, pc=12, q=6)
    for i in range(n): u = i / (n - 1); z = -.12 + u * .72; r = np.interp(z, [-.16, .18, .72], [.08, .058, .014]); a += federn([(0, r * .8, z)], [(0, 1, .8)], [(0, .6, -1)], .10 * (1.2 - u), .055 * (1.2 - u), 1.0, form='spitz', haeng=.1)
    for s in (1, -1): a += federn([(0, 0, .66)] * 3, [(s * .9, .5, 1), (s * .55, .2, 1.2), (s * .9, -.4, 1)], (0, 1, 0), [.20, .24, .18], .060, .95, haeng=.1)


@modell('Delfin', 'Wasserdelfin', 'Wesen', None)
def _(a):
    """Springt nach -z, Länge gut 1 m."""
    B = lambda *p: A3(*p)
    def f(P):
        Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); k = sdf.smin(sdf.ellipsoid(Q, B(0, 0, -.14), B(.115, .125, .30)), sdf.cone(Q, B(0, .0, .08), B(0, .02, .50), .095, .022), .08); k = sdf.smin(k, sdf.cone(Q, B(0, -.018, -.42), B(0, -.032, -.55), .036, .020, 1.2, 1.0), .035); return sdf.smax(k, -sdf.ellipsoid(Q, B(.105, .015, -.325), B(.012, .010, .014)), .004)
    a += weichform(f, (-.2, -.2, -.62), (.2, .2, .58), .009, 6000, c='#909090')
    def flosse(u, v, l, b, z0, q): return np.stack([0 * u, u * l, z0 + (v - .5) * b * (1 - u) ** .8 + u ** 1.4 * q], -1) + np.stack([(np.sin(v * np.pi) * .018 * (1 - u)), 0 * u, 0 * u], -1)
    fin = lambda l, b, q: flaeche(lambda u, v: flosse(u, v, l, b, 0, q), je(voll=8, pc=5, q=3), je(voll=8, pc=6, q=4), 'weiss', '#b0b0b0', beid=True, dick=.012).stoff('geist'); a += fin(.17, .17, .13).t(0, .10, -.02)
    for s in (1, -1): a += fin(.20, .12, .12).r(0, 0, -s * 118).t(s * .08, -.05, -.20) + fin(.20, .11, .15).r(0, 0, -s * 88).t(s * .006, .02, .47) + kugel(.012, 8, 'weiss', '#ffffff').stoff('geist').t(s * .098, .018, -.327)


@modell('Sturmring', 'Sturmring', 'Sturm', None, note='Drei gegenläufige Reife halten den Kugelblitz.')
def _(a):
    """Reif um die y-Achse, Radius 0.5."""
    a += reif(.485, profil(.014, .036), 72, c='#8a94b8', stoff='eisen') + reif(.470, profil(.006, .046, .4), 72, c=GO) + runenkranz(.5005, 0, .042, .0042, '#c8e8ff', 16)
    for i in range(4):
        w = i * 90; k = kristall(.034, .13, 6, 'leucht', '#a8d8ff').t(.505, 0, 0) + reif(.034, profil(.006, .010), 16, c=GO).t(.505, 0, 0) + sum(dorn([(.50, .03 * s, 0), (.545, .06 * s, 0), (.555, .115 * s, 0)], .013, .002, 7, 'metall', (GO2, '#ffe8b0'), 3, rille=.02) for s in (1, -1)); a += k.r(0, w, 0) + spitze((0, 0, 0), (-1, 0, 0), .09, .018, 5, ('#6ab0ff', '#ffffff'), 'eis', 'leucht', 5, ringe=2).t(.462, 0, 0).r(0, w + 45, 0)


@modell('Windsichel', 'Windsichel', 'Sturm', None)
def _(a):
    """Liegt in der xz-Ebene, Schneide nach -z, Halbmesser 1: drei gestaffelte Klingen."""
    for j, (R, y, b, h, w0) in enumerate(((1.0, 0, .30, 1.0, 1.22), (.86, .050, .20, .7, 1.05), (.86, -.050, .20, .7, 1.05))[:je(voll=3, pc=3, q=2)]):
        def fn(u, v): w = (u - .5) * 2 * w0; d = b * np.cos(np.clip(w / w0, -1, 1) * np.pi / 2) ** .6; r = R - d * v; return np.stack([np.sin(w) * r, y + .022 * np.sin(v * np.pi) * 0 + 0 * w, -np.cos(w) * r], -1)
        for s in (1, -1): a += flaeche(lambda u, v: fn(u, v) + np.stack([0 * u, s * .020 * np.sin(np.clip(v, 0, 1) * np.pi) * np.cos((u - .5) * 3), 0 * u], -1), je(voll=44, pc=30, q=14), je(voll=5, pc=4, q=2), 'weiss', None, beid=False, col=lambda u, v: np.repeat((h * (1.0 - .62 * v))[..., None], 3, -1)).stoff('geist')
    n = je(voll=16, pc=14, q=7); w = np.linspace(-.95, .95, n); a += federn(np.stack([np.sin(w) * .74, 0 * w, -np.cos(w) * .74], 1), np.stack([np.sin(w) * .25 + .05 * w, 0 * w, .55 + 0 * w], 1), (0, 1, 0), .34 * np.cos(w * 1.2) + .10, .085, .55, haeng=.02)


@modell('Donnerkeil', 'Donnerkeil', 'Sturm', None)
def _(a):
    """Zackiger Keil, Spitze nach -y."""
    Z = [(.10, .62), (-.13, .12), (.0, .15), (-.10, -.22), (.03, -.18), (-.03, -.70), (.17, -.02), (.05, -.05), (.17, .27), (.04, .24), (.26, .62)]; P = np.array(Z) - A3(.05, 0)[:2]; a += platte(P * .92, .070, .022, 'weiss', '#d8ecff', kante=.4).stoff('leucht').t(0, 0, -.035) + sum(rohr([(*(P[i]), 0), (*(P[(i + 1) % len(P)]), 0)], .018, je(voll=8, pc=6, q=4), 'metall', GO) for i in range(len(P)))
    a += sum(kugel(.024, 10, 'metall', GO).t(*p, 0) for p in P) + reif(.17, profil(.012, .02), 30, c=GO).t(.10, .50, 0) + sum(kristall(.022, .08, 6, 'leucht', '#8ac8ff').t(.10 + np.cos(w) * .18, .50, np.sin(w) * .18) for w in np.arange(6) * TAU / 6)

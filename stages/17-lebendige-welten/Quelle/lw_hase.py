"""Hase für mehrere Welten (Feldhase, Schneehase); Farben: Fell, dunkel, hell, Stirn."""
from tierbau import *


def hase_bauen(name, de, farben, iris):
    O, D, W, H = farben; r = np.random.default_rng(2)
    G = dict(hi=(.185, -.115), br=(.190, .050), ha=(.225, .110), ko=(.275, .150), ki=(.248, .185), auge=(.050, .300, .185), ohr=(.030, .350, .130), ohr2=(.046, .445, .095), schw=[(.185, -.225)], v=((.045, .135, .085), (.050, .080, .070), (.050, .020, .095)), h=((.070, .160, -.110), (.095, .105, -.020), (.092, .030, -.135)), box=[[-.2, 0, -.32], [.2, .62, .30]])
    w = vierbein(name, de, .55, G, (6500, 2100), weich=.03); g = w.g('leib', 'fell', amp=.75)
    g.kette(['Hinten', 'Body', 'Body'], [(0, .175, -.130, .105), (0, .195, -.045, .102), (0, .180, .050, .084), (0, .190, .100, .068)], O, k=.03); g.kette(['Body', 'Neck'], [(0, .200, .095, .070), (0, .245, .135, .062)], O, k=.02); g.ei('Body', (0, .150, .110), (.058, .072, .050), W, None, .02)
    g.ei('Head', (0, .288, .165), (.072, .066, .080), O, (12, 0, 0), .02); g.ei('Head', (0, .268, .222), (.045, .038, .044), H, None, .02); g.kette('Kiefer', [(0, .246, .195, .030), (0, .243, .232, .018)], W, k=.010)
    for s in SEITEN:
        g.ei('Head', (s * .020, .259, .246), (.024, .019, .021), W, None, .008); g.ei('Head', (s * .042, .268, .190), (.034, .036, .044), O, None, .014)
        g.kette([f'Ear{s}', f'Ear2{s}'], [(s * .030, .335, .135, .024), (s * .046, .445, .095, .036), (s * .062, .585, .060, .006)], [O, O], sy=.42, seite=(1, 0, -s * .35), k=.012); g.kette([f'Ear{s}', f'Ear2{s}'], [(s * .036, .370, .140, .012), (s * .049, .450, .110, .022), (s * .061, .555, .078, .004)], '#f0a898', sy=.40, seite=(1, 0, -s * .35), k=.004, op=1)
        g.ei(f'H{s}', (s * .078, .130, -.095), (.046, .078, .082), O, (-10, 0, s * 6), .02); g.kette([f'H{s}', f'HK{s}'], [(s * .092, .105, -.040, .044), (s * .096, .092, -.030, .034), (s * .093, .040, -.130, .021)], O, k=.012); g.kette(f'HF{s}', [(s * .092, .026, -.140, .022), (s * .094, .022, -.070, .021), (s * .095, .022, -.010, .023)], W, k=.008, sx=1.1)
        g.kette([f'V{s}', f'VK{s}'], [(s * .045, .150, .080, .036), (s * .050, .080, .072, .022), (s * .050, .034, .090, .017)], O, k=.012); g.ei(f'VF{s}', (s * .050, .018, .102), (.019, .016, .027), W, None, .008)
        for f, z in ((f'HF{s}', .008), (f'VF{s}', .124)):
            x = .095 if 'H' in f else .050
            for i in (-1, 0, 1): g.ei(f, (s * x + i * .0115, .0145, z), (.0085, .0100, .0115), W, None, .004)
    for i, d in enumerate(((0, .195, -.245), (.018, .212, -.240), (-.018, .212, -.240), (0, .222, -.252), (0, .180, -.262), (0, .205, -.272))): g.ei('Tail0', d, .031, W, None, .008)
    def malen(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 15, 7, 3); C = misch(C, D, .55 * maske(N[:, 1] + .25 * n, .45, 1.0) * maske(y, .22, .27) * maske(z, .12, .05)); C = misch(C, W, .85 * maske(-N[:, 1] + .22 * n, .25, .8) * maske(y, .13, .11)); C = misch(C, D, .7 * maske(y, .52, .565) * maske(y, .40, .42)); C = misch(C, H, .5 * maske(np.abs(x), .022, .008) * maske(z, .20, .23) * maske(N[:, 1], .1, .5))
        for s in SEITEN: d = np.linalg.norm((P - [s * .056, .301, .190]) * [.8, 1.15, .85], axis=1); C = misch(C, W, .75 * maske(d, .040, .030)); C = misch(C, '#f0a898', .40 * maske(np.linalg.norm(P - [s * .050, .262, .215], axis=1), .026, .008))
        return misch(C, '#8a4a40', .85 * maske(np.abs(x), .0022, .0008) * maske(z, .244, .250) * maske(y, .262, .258) * maske(y, .240, .244))
    g.malen.append(malen); w.teil(kugelteil((0, .276, .264), (.0100, .0070, .0070), '#e88a88', 9), 'Head'); w.teil(quader(.013, .013, .006, 'weiss', .002, 0, '#fffaf0').t(0, .2425, .2555), 'Head'); augen(w, g, (.0610, .303, .194), .0215, (.80, .08, .60), iris, D, .80, 4, pup=.80, gross=1.3)
    for s in SEITEN:
        for i in range(4): w.teil(rohr(np.array([(s * .026, .262 - .004 * i, .252), (s * .066, .268 - .012 * i, .262 - .006 * i), (s * .100, .262 - .018 * i, .250 - .010 * i)]), lambda k: .0011 * (1.2 - k), 4 / S.q, 'weiss', '#fff6e8'), 'Head')
    from wteile import zotteln
    zotteln(w, g, [(x, .19 - abs(x) * .6, .155) for x in np.linspace(-.05, .05, 7)], (0, -1, .15), .055, .022, W, (W, H), 'Body', .5); zotteln(w, g, [(s * .062, .255 - .012 * i, .160 - .008 * i) for s in SEITEN for i in range(3)], (0, -.5, -1), .042, .018, O, (H, W), 'Head', .5)
    w.fokus((0, .28, .20), .10, 1.7)
    vier_leben(w, 3.8, .024, 20, 9, 16, 5, 26, (30, 26), 9, dict(T=.72, schritt=.075, hub=.045, art='hopp', stand=.44, fuss=24, wipp=.075, kipp=9), dict(T=.44, schritt=.14, hub=.07, art='galopp', stand=.36, fuss=30, wipp=.16, kipp=15), pos=(0, -.02, .01))
    # Männchen machen: aufrichten, schnuppern, Ohren drehen
    F = {}; auf = {'Hinten': (-46, 0, 0), 'Hinten.pos': (0, .015, -.010), 'Body': (-14, 0, 0), 'Neck': (26, 0, 0), 'Head': (30, 0, 0), 'V1': (38, 0, 0), 'V-1': (38, 0, 0), 'VK1': (-62, 0, 0), 'VK-1': (-62, 0, 0)}
    beine = w.beine; w.beine = {k: v for k, v in beine.items() if k[0] == 'H'}
    posen(w, 'Aufrichten', 3.4, [(0, {k: (0, 0, 0) for k in auf}), (.45, auf), (1.1, {**auf, 'Head': (26, 26, 6), 'Ear1': (0, 20, 0), 'Ear-1': (8, 0, 0)}), (1.8, {**auf, 'Head': (30, -26, -6), 'Ear1': (8, 0, 0), 'Ear-1': (0, -20, 0)}), (2.5, {**auf, 'Head': (22, 0, 0)}), (3.4, {k: (0, 0, 0) for k in (*auf, 'Ear1', 'Ear-1')})]); w.beine = beine
    w.dazu('Aufrichten', 'Head', lambda p: (2.5 * sin(p * TAU * 13) * glocke(p, .45, .2), 0 * p, 0 * p)); return w

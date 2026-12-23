"""Tiere des Mondschlosses: Schlosskatze (schläft, putzt sich, macht einen Buckel) und Bibliothekseule."""
from tierbau import *
from lw_eule import eule_bauen


@wesen('schlosskatze', 'Schlosskatze', 'Tier')
def schlosskatze():
    A, D, H, W = '#e8903c', '#a84c1c', '#ffc880', '#fff4e4'
    G = dict(hi=(.225, -.150), br=(.235, .050), ha=(.265, .130), ko=(.325, .165), ki=(.300, .205), auge=(.034, .345, .212), ohr=(.042, .385, .150), schw=[(.235, -.215), (.270, -.290), (.330, -.345), (.395, -.360)], v=((.042, .190, .100), (.048, .110, .090), (.048, .022, .100)), h=((.046, .185, -.145), (.054, .110, -.095), (.052, .022, -.155)), box=[[-.22, 0, -.48], [.22, .62, .36]])
    w = vierbein('schlosskatze', 'Schlosskatze', .55, G, (7500, 2400), weich=.03, tex=1024); g = w.g('leib', 'fell', amp=.7)
    g.kette(['Hinten', 'Hinten', 'Body', 'Body'], [(0, .215, -.170, .064), (0, .222, -.090, .070), (0, .222, .010, .068), (0, .232, .095, .062)], A, k=.022); g.kette(['Body', 'Neck', 'Head'], [(0, .245, .110, .056), (0, .285, .145, .050), (0, .320, .165, .050)], A, k=.02)
    g.ei('Head', (0, .335, .178), (.066, .058, .060), A, None, .018); g.ei('Head', (0, .312, .222), (.032, .022, .026), W, None, .014); g.ei('Kiefer', (0, .297, .214), (.022, .014, .022), W, None, .010); g.kette(['Tail0', 'Tail1', 'Tail2', 'Tail3'], [(0, .240, -.215, .024), (0, .272, -.290, .022), (0, .332, -.345, .022), (0, .400, -.360, .016)], [A, A, D], k=.012)
    for s in SEITEN:
        g.kette(f'Ear{s}', [(s * .038, .372, .160, .026), (s * .050, .412, .156, .013), (s * .055, .432, .154, .004)], A, k=.008, sy=1.0); g.ei('Head', (s * .030, .312, .212), (.024, .022, .022), A, None, .014); g.ei(f'H{s}', (s * .048, .165, -.135), (.036, .062, .056), A, None, .018); g.kette([f'H{s}', f'HK{s}'], [(s * .052, .125, -.100, .030), (s * .053, .070, -.140, .018), (s * .052, .026, -.150, .016)], A, k=.010); g.ei(f'HF{s}', (s * .052, .018, -.130), (.021, .017, .032), W, None, .008)
        g.kette([f'V{s}', f'VK{s}'], [(s * .042, .195, .100, .032), (s * .047, .110, .092, .020), (s * .048, .030, .098, .016)], A, k=.012); g.ei(f'VF{s}', (s * .048, .018, .112), (.021, .017, .027), W, None, .008)
        w.teil(blatt3((s * .042, .380, .168), (s * .22, 1, -.10), (s * -.1, .1, 1), .044, .028, '#f0a090', '#ffc8b8', 'spitz', 5, 0, .2, .03, 'weiss'), f'Ear{s}')
        for i in range(3): w.teil(rohr(np.array([(s * .020, .312 - .004 * i, .236), (s * .064, .318 - .012 * i, .240 - .006 * i), (s * .100, .312 - .018 * i, .226 - .010 * i)]), lambda k: .0010 * (1.2 - k), 4 / S.q, 'weiss', '#fffaf0'), 'Head')
    def malen(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 13, 6, 3); st = maske(np.abs(sin(z * 62 + 2.0 * n)), .62, .92); C = misch(C, D, .75 * st * maske(N[:, 1] + .5 * n, -.25, .4) * maske(z, .13, .10)); C = misch(C, D, .75 * maske(np.abs(sin((y + z) * 44 + n)), .55, .9) * maske(y, .235, .25) * maske(z, -.22, -.24)); C = misch(C, D, .7 * maske(np.abs(sin(x * 105)), .55, .92) * maske(y, .368, .380) * maske(z, .145, .16)); C = misch(C, W, .9 * maske(-N[:, 1] + .3 * n, .30, .8) * maske(y, .10, .14) * maske(z, -.12, -.06)); C = misch(C, W, .9 * maske(z, .125, .150) * maske(y, .275, .255) * maske(np.abs(x), .045, .030)); C = misch(C, W, .95 * maske(y, .048, .036)); C = misch(C, W, .85 * maske(z, -.352, -.362) * maske(y, .37, .385))
        return misch(C, H, .3 * maske(n, .2, .8))
    g.malen.append(malen); w.teil(kugelteil((0, .322, .2465), (.0080, .0060, .0050), '#e87878', 9), 'Head'); augen(w, g, (.0310, .345, .2140), .0180, (.36, .06, .93), '#58c868', None, .95, -4, pup=.80, gross=1.32, schlitz=.50)
    w.teil(rohr(np.array([(np.cos(t) * .057, .262 + .012 * np.sin(t), .136 + .052 * np.sin(t)) for t in np.linspace(0, TAU, 25)]), .0075, 7 / S.q, 'weiss', '#3a5ac8', geschlossen=True), 'Neck'); w.teil(kugelteil((0, .262, .194), .0135, '#ffd050', 13, 'metall'), 'Neck'); w.teil(platte_stern((0, .240, .200), .018), 'Neck')
    w.fokus((0, .335, .20), .08, 1.6)
    vier_leben(w, 4.2, .014, 30, 8, 14, 2, 22, (52, 14), 11, dict(T=.95, schritt=.105, hub=.045, art='schritt', stand=.62, fuss=16, wipp=.018, nick=2, seit=2), dict(T=.44, schritt=.22, hub=.075, art='galopp', stand=.38, fuss=22, wipp=.09, kipp=10))
    # Hinsetzen und die Pfote lecken, Schlafen zusammengerollt, Katzenbuckel
    sitz = {'Hinten': (-30, 0, 0), 'Hinten.pos': (0, -.115, .03), 'Body': (6, 0, 0), 'Neck': (12, 0, 0), 'Head': (20, 0, 0), 'Tail0': (10, 40, 170), 'Tail1': (-40, -40, 0), 'Tail2': (-30, -40, 0), 'Tail3': (0, -20, 0)}; putz = {**sitz, 'V1': (-62, 0, 8), 'VK1': (-74, 0, 0), 'VF1': (40, 0, 0), 'Head': (40, 12, 10), 'Neck': (26, 6, 0)}; nu_ = {k: (0, 0, 0) for k in putz}; B_ = w.beine
    L = [(0, nu_), (.7, sitz), (1.2, putz)] + [(1.45 + .28 * i, {**putz, 'Head': (46 if i % 2 else 34, 12, 10), 'V1': (-66 if i % 2 else -58, 0, 8), 'Kiefer': (10 if i % 2 else 2, 0, 0)}) for i in range(8)] + [(4.0, {**sitz, 'Kiefer': (0, 0, 0)}), (4.7, nu_)]
    w.beine = {k: v for k, v in B_.items() if k == 'V-1' or k[0] == 'H'}; posen(w, 'Putzen', 4.7, L)
    bu = {'Body': (18, 0, 0), 'Body.pos': (0, .045, 0), 'Hinten': (-16, 0, 0), 'Hinten.pos': (0, .040, .02), 'Neck': (22, 0, 0), 'Head': (12, 0, 0), 'Tail0': (-52, 0, 0), 'Tail1': (-22, 0, 0), 'Tail2': (12, 0, 0), 'Tail3': (18, 0, 0), 'Kiefer': (0, 0, 0)}; nb = {k: (0, 0, 0) for k in bu}; w.beine = B_
    posen(w, 'Strecken', 3.2, [(0, nb), (.8, bu), (1.5, {**bu, 'Kiefer': (30, 0, 0), 'Head': (0, 0, 0)}), (2.0, {**bu, 'Kiefer': (0, 0, 0)}), (3.2, nb)])
    sl = {'Hinten.pos': (0, -.135, .0), 'Body.pos': (0, 0, 0), 'Hinten': (0, 24, 0), 'Body': (0, -22, 0), 'Neck': (46, -52, 0), 'Head': (6, -48, 16), 'Tail0': (0, 75, 180), 'Tail1': (-47, -48, 0), 'Tail2': (-30, -48, 0), 'Tail3': (0, -20, 0), 'V1': (-58, 0, 0), 'V-1': (-58, 0, 0), 'VK1': (-28, 0, 0), 'VK-1': (-28, 0, 0), 'VF1': (78, 0, 0), 'VF-1': (78, 0, 0), 'H1': (-46, 0, 0), 'H-1': (-46, 0, 0), 'HK1': (88, 0, 0), 'HK-1': (88, 0, 0), 'HF1': (-40, 0, 0), 'HF-1': (-40, 0, 0)}; w.beine = {}
    posen(w, 'Schlafen', 4.0, [(0, sl), (2.0, {**sl, 'Body.pos': (0, .006, 0), 'Ear1': (0, 0, -8)}), (2.3, {**sl, 'Body.pos': (0, .0055, 0), 'Ear1': (0, 0, 6)}), (4.0, sl)]); w.beine = B_
    for s in SEITEN: w.dehn('Schlafen', f'Eye{s}', lambda p: (1.04, .10, .98))
    return w


def platte_stern(p, r):
    from teile import stern
    return stern(r, .004).t(*p)


@wesen('schlosseule', 'Bibliothekseule', 'Tier')
def schlosseule(): return eule_bauen('schlosseule', 'Bibliothekseule', ('#8a6ab0', '#e0ccf4', '#4c3474', '#f0e4fa', '#fbf4ff'), '#ffb428', ohren=True, gr=.55)

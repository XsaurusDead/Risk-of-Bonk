"""Neue Tiere der Wiese: Hase, Schaf, Igel, Huhn."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), '..'))
from tierbau import *
from lw_hase import hase_bauen


@wesen('hase', 'Hase', 'Tier')
def hase(): return hase_bauen('hase', 'Hase', ('#b5845a', '#7c5238', '#f6e6cc', '#d8a878'), '#6a3c1c')


@wesen('schaf', 'Schaf', 'Tier')
def schaf():
    F, FD, W, WD = '#6c5852', '#3c2e2c', '#fff4e0', '#d8c0a4'; r = np.random.default_rng(3)
    G = dict(hi=(.64, -.30), br=(.64, .20), ha=(.78, .42), ko=(.88, .60), ki=(.79, .64), auge=(.092, .905, .700), ohr=(.115, .925, .590), schw=[(.70, -.52), (.60, -.60)], v=((.15, .50, .24), (.155, .28, .215), (.155, .055, .25)), h=((.15, .50, -.30), (.16, .30, -.25), (.16, .055, -.33)))
    w = vierbein('schaf', 'Schaf', 1.05, G, (9000, 2600)); g = w.g('leib', 'fell', amp=.5); m = w.g('wolle', 'fell', amp=1.8, mass=.6, anteil=1.25)
    # Gesicht, Hals, Läufe
    g.kette('Head', [(0, .895, .600, .112), (0, .865, .720, .092), (0, .815, .830, .066)], F, sx=.94, k=.03); g.ei('Head', (0, .800, .858), (.058, .046, .034), '#8a6a64', None, .02); g.kette('Kiefer', [(0, .805, .690, .055), (0, .772, .800, .040)], F, k=.02); g.kette(['Body', 'Neck'], [(0, .70, .30, .20), (0, .80, .46, .15), (0, .88, .58, .11)], F, k=.05)
    for s in SEITEN:
        g.kette(f'Ear{s}', [(s * .100, .930, .590, .034), (s * .190, .900, .580, .044), (s * .285, .845, .575, .010)], F, sy=.42, seite=(0, .3, 1), k=.02); g.kette(f'Ear{s}', [(s * .145, .925, .608, .014), (s * .200, .902, .602, .022), (s * .250, .872, .592, .006)], '#a06c64', sy=.35, seite=(0, .3, 1), k=.006, op=1)
        for k, x, z0 in (('V', .155, .25), ('H', .16, -.33)):
            a, b, c = w.P[f'{k}{s}'], w.P[f'{k}K{s}'], w.P[f'{k}F{s}']; g.kette([f'{k}{s}', f'{k}K{s}'], [(*a, .085), (*b, .046), (*(c + V3(0, .02, 0)), .034)], F, k=.03); g.ei(f'{k}F{s}', c, (.038, .036, .044), F, None, .02)
            for dx in (-1, 1): w.teil(dreh([(.0, .062), (.020, .060), (.030, .030), (.032, 0), (0, 0)], 9 / S.q, 'stein', '#2a2022', hart=40).s_(.86, 1, 1.5).t(c[0] + dx * .021, 0, c[2] + .012), f'{k}F{s}')
            w.teil(kugelteil((s * .024, .806, .888), (.010, .013, .006), '#120a0c', 6), 'Head')
    # Wollknäuel: viele weiche Löckchen über Rumpf, Stirn und Oberschenkeln
    m.kette(['Hinten', 'Body'], [(0, .66, -.36, .27), (0, .68, -.05, .30), (0, .69, .24, .27)], W, k=.04, sx=1.05)
    from natur import fib
    for i, d in enumerate(fib(96, .7)):
        z = d[2]; q = V3(d[0] * .315, .675 + d[1] * .285, -.06 + z * .56); rr = .082 * r.uniform(.85, 1.2); m.ei('Body' if q[2] > -.10 else 'Hinten', q, (rr, rr, rr), W if i % 5 else '#fff9ec', None, .018)
    for i in range(16): a = i * 2.4; q = np.sqrt(i / 16) * .085; m.ei('Head', (np.cos(a) * q, .988 + .020 * np.cos(i) - q * .35, .605 + np.sin(a) * q * 1.1), .043, '#fff9ec', None, .014)
    for s in SEITEN:
        for y, z, q in ((.50, .25, .098), (.52, .34, .085), (.51, .17, .085)): m.ei(f'V{s}', (s * .17, y, z), q, W, None, .02)
        for y, z, q in ((.49, -.30, .105), (.52, -.40, .095), (.52, -.20, .090)): m.ei(f'H{s}', (s * .175, y, z), q, W, None, .02)
        for i in range(5): a = i * .55 - 1.0; m.ei('Neck', (s * .15 * np.cos(a), .80 + .13 * np.sin(a), .43), .078, W, None, .018)
    for i, p in enumerate(((0, .70, -.60), (0, .63, -.63), (0, .56, -.63))): m.ei('Tail0' if i < 1 else 'Tail1', p, .070 - .008 * i, W, None, .018)
    def locken(P, C, N, g):
        z = S3.zellen(P, 13, 4); n = S3.nz(P, 9, 5, 3); C = misch(C, WD, .60 * maske(z[:, 0], .30, .60)); C = misch(C, '#b89c80', .55 * maske(-N[:, 1] + .3 * n, .30, .95)); return misch(C, '#fffdf4', .55 * maske(N[:, 1] + .2 * n, .55, 1.0))
    m.malen.append(locken)
    def lf(P, g, _=None): z = S3.zellen(P, 13, 4); n = S3.nz(P, 30, 3, 3); v = np.clip(1 - z[:, 0] * 2.0, 0, 1); return .016 * v + .0025 * n, (.86 + .20 * v + .05 * n)[:, None]
    m.fein = lf
    def gesicht(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 9, 5, 3); C = misch(C, FD, .7 * maske(y + .02 * n, .24, .10)); C = misch(C, '#94786e', .6 * maske(N[:, 1] + .2 * n, .3, .9) * maske(z, .62, .70)); C = misch(C, '#c09088', .75 * maske(z, .845, .875)); return misch(C, '#160e10', .85 * maske(np.abs(y - .790 + (z - .80) * .12), .008, .003) * maske(z, .76, .80))
    g.malen.append(gesicht); augen(w, g, (.101, .905, .706), .037, (.74, .05, .66), '#f0b048', F, .80, 4, schlitz=1.5, pup=.60)
    # Halsband mit Glöckchen
    w.teil(reif((0, .765, .455), (0, .62, .78), .195, .040, .012, '#d84a34', 24, 1.0, 'leder'), 'Neck'); w.teil(dreh([(0, .075), (.018, .072), (.034, .040), (.042, .004), (.046, 0), (0, 0)], 14, 'metall', '#f0bc4a', 1.0).t(0, .545, .600), 'Neck'); w.teil(kugelteil((0, .545, .600), .013, '#8a5a2a', 8, 'metall'), 'Neck')
    w.fokus((0, .87, .70), .20, 1.6); return vier_leben(w, 4.6, .012, 18, 5, 14, 5, 22, (50, 34), 13, dict(T=1.15, schritt=.17, hub=.06, art='schritt', stand=.66, fuss=24, wipp=.018), dict(T=.52, schritt=.22, hub=.10, art='trab', stand=.48, wipp=.05), pos=(0, -.03, 0))


@wesen('igel', 'Igel', 'Tier')
def igel():
    B, H, D = '#c89a70', '#f2dcb8', '#5a3a2a'; r = np.random.default_rng(5)
    G = dict(hi=(.110, -.070), br=(.110, .050), ha=(.105, .105), ko=(.105, .135), ki=(.083, .160), auge=(.036, .122, .168), ohr=(.050, .150, .125), schw=[(.085, -.165)], v=((.060, .075, .070), (.064, .045, .062), (.064, .014, .076)), h=((.058, .075, -.075), (.066, .045, -.062), (.066, .014, -.080)))
    w = vierbein('igel', 'Igel', .36, G, (7000, 3000), weich=.03); g = w.g('leib', 'fell', amp=.7)
    g.kette(['Hinten', 'Body'], [(0, .110, -.095, .078), (0, .125, -.010, .096), (0, .115, .070, .082)], D, k=.02); g.kette('Head', [(0, .108, .115, .064), (0, .096, .175, .038), (0, .092, .222, .017)], H, k=.016); g.ei('Head', (0, .096, .238), (.0145, .0130, .012), '#1c1214', None, .003); g.kette('Kiefer', [(0, .080, .150, .026), (0, .078, .200, .012)], H, k=.008)
    g.ei('Body', (0, .070, .01), (.072, .040, .12), H, None, .02); g.kette('Tail0', [(0, .085, -.165, .014), (0, .080, -.190, .005)], B, k=.006)
    for s in SEITEN:
        g.ei(f'Ear{s}', (s * .056, .156, .128), (.021, .024, .012), B, (0, s * 25, 0), .006); g.ei(f'Ear{s}', (s * .058, .157, .138), (.013, .015, .008), '#e0a08c', (0, s * 25, 0), .003, 1)
        for k in 'VH':
            a, b, c = w.P[f'{k}{s}'], w.P[f'{k}K{s}'], w.P[f'{k}F{s}']; g.kette([f'{k}{s}', f'{k}K{s}'], [(*a, .024), (*b, .018), (*c, .013)], B, k=.008); g.ei(f'{k}F{s}', c + V3(0, -.002, .010), (.015, .010, .021), '#d8a88c', None, .005)
            for i in (-1, 0, 1): w.teil(dorn(c + V3(i * .009, -.004, .026), c + V3(i * .012, -.012, .040), .0035, '#4a342c', '#c8a888', (0, .2, 0), 5, 2, 'weiss'), f'{k}F{s}')
    def malen(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 34, 5, 3); C = misch(C, '#a8744c', .5 * maske(y + .010 * n, .110, .150) * maske(z, .12, .15)); C = misch(C, '#8a5a3c', .7 * maske(np.abs(y - .083), .0035, .0012) * maske(z, .185, .195))
        for s in SEITEN: C = misch(C, '#6a4632', .6 * maske(np.linalg.norm((P - [s * .040, .122, .170]) * [.9, 1.2, .8], axis=1), .030, .018)); C = misch(C, '#f0a090', .5 * maske(np.linalg.norm(P - [s * .040, .096, .172], axis=1), .020, .006))
        return C
    g.malen.append(malen); augen(w, g, (.0375, .120, .170), .0125, (.72, .15, .68), '#2a1810', None, pup=.9, gross=1.3)
    # Stacheln in drei Längen, nach hinten gelegt
    from natur import fib
    for i, d in enumerate(fib(330, .3)):
        if d[1] < -.10 or d[2] > .86: continue
        q = V3(d[0] * .092, .118 + d[1] * .092, -.018 + d[2] * .142)
        if q[2] > .10 and q[1] < .155: continue
        n = norm(V3(d[0] / .092, d[1] / .092 * .8, d[2] / .142)); u = norm(n + V3(0, .10, -.62) + r.normal(0, .10, 3)); l = r.uniform(.050, .068); w.teil(dorn(q, q + u * l, .0080, ['#4a3024', '#6a4632', '#3a261e'][i % 3], ['#f8e8c8', '#e8cc9c'][i % 2], (0, .04, 0), 3, 1, 'weiss', .55), 'Body' if q[2] > -.01 else 'Hinten')
    # Apfel und Blatt trägt er auf dem Rücken
    w.teil(dreh(spline([(0, .78), (.22, .98), (.70, .90), (1.0, .25), (.86, -.45), (.45, -.92), (0, -.80)], 3), 15 / S.q, 'weiss', '#e8342a', hart=170).s_(.034).r(16, 0, 12).t(.012, .252, -.045), 'Hinten'); w.teil(blatt3((.018, .290, -.045), (.8, .5, .2), (0, 1, 0), .036, .020, '#3f8c3a', '#a8d850', 'oval', 3), 'Hinten'); w.teil(blatt3((-.045, .222, .000), (-.7, .4, -.4), (0, 1, .1), .060, .036, '#c86a2c', '#f0b04a', 'spitz', 4), 'Body')
    w.fokus((0, .11, .17), .08, 1.6); return vier_leben(w, 3.8, .022, 20, 8, 12, 4, 20, (18, 20), 10, dict(T=.62, schritt=.030, hub=.014, art='trab', stand=.58, fuss=22, wipp=.02, seit=3), dict(T=.34, schritt=.036, hub=.018, art='trab', stand=.5, wipp=.03))


@wesen('huhn', 'Huhn', 'Tier')
def huhn():
    C0, C1, C2, R, Y = '#c8703a', '#f2b468', '#fff0d0', '#ff4030', '#f4b02c'; r = np.random.default_rng(6)
    G = dict(br=(.270, -.01), ha=(.340, .095), ko=(.475, .130), ki=(.462, .160), schw=(.330, -.150), auge=(.034, .490, .150), fl=((.098, .320, .040), (.105, .275, -.090)), b=((.052, .205, -.005), (.054, .125, .030), (.054, .016, -.005)))
    w = zweibein('huhn', 'Huhn', .56, G, (7000, 2200)); g = w.g('leib', 'federn', amp=.8)
    g.ei('Body', (0, .275, -.02), (.112, .112, .158), C0, (10, 0, 0)); g.ei('Body', (0, .270, .060), (.098, .100, .090), C1, None, .03); g.kette(['Body', 'Neck', 'Head'], [(0, .320, .070, .080), (0, .390, .108, .054), (0, .445, .126, .042), (0, .484, .134, .044)], C1, k=.03); g.kette('Tail', [(0, .315, -.130, .062), (0, .375, -.205, .040)], C0, sx=.8, k=.03)
    for s in SEITEN:
        g.ei(f'B{s}', (s * .052, .190, .002), (.045, .058, .052), C1, None, .02); g.ei(f'Wing{s}', (s * .100, .290, -.030), (.028, .066, .110), C0, (14, s * -6, 0), .012); g.kette([f'B{s}', f'K{s}'], [(s * .054, .150, .018, .020), (s * .054, .125, .030, .0125), (s * .054, .030, -.002, .0100)], [C1, Y], k=.006)
        f = w.P[f'F{s}']
        for a, l in ((-.55, .050), (0, .060), (.55, .050), (np.pi, .034)): d = V3(np.sin(a), 0, np.cos(a)); q = V3(f[0], .010, f[2]); g.kette(f'F{s}', [(*(q + V3(0, .006, 0)), .0095), (*(q + d * l * .6 + V3(0, .003, 0)), .0080), (*(q + d * l), .0060)], Y, k=.004); w.teil(dorn(q + d * l * .95, q + d * (l + .018) + V3(0, -.006, 0), .0048, '#e8d0a0', '#6a4a34', (0, .2, 0), 5, 2, 'weiss'), f'F{s}')
    def malen(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 16, 5, 3); q = S3.zellen(P * [1, 1, .8], 26, 4); C = misch(C, '#8a4424', .45 * maske(q[:, 0], .30, .55) * maske(y, .22, .27) * maske(y, .40, .34)); C = misch(C, C2, .55 * maske(z + .02 * n, .06, .13) * maske(y, .40, .30) * maske(y, .16, .20)); C = misch(C, '#a04c24', .5 * maske(N[:, 1] + .2 * n, .4, .95) * maske(y, .33, .36) * maske(z, .06, .0))
        for s in SEITEN: C = misch(C, R, .95 * maske(np.linalg.norm((P - [s * .040, .487, .152]) * [.8, 1.1, .8], axis=1), .032, .024))
        return misch(C, '#c87a18', .5 * maske(np.abs(sin(y * 420)), .25, .05) * maske(y, .11, .10) * maske(y, .016, .022))
    g.malen.append(malen); augen(w, g, (.0400, .492, .148), .0130, (.93, .06, .36), '#f09020', None, pup=.55, gross=1.0)
    # Schnabel, Kamm, Kehllappen
    w.teil(dorn((0, .480, .168), (0, .468, .212), .0165, Y, '#ffdc80', (0, .10, 0), 9, 5, 'weiss', .8), 'Head'); w.teil(dorn((0, .464, .166), (0, .458, .198), .0110, '#e09a20', Y, (0, -.05, 0), 8, 4, 'weiss', .8), 'Kiefer')
    K = np.array([(.040, -.012), (.052, .012), (.036, .008), (.036, .036), (.018, .020), (.010, .050), (-.006, .024), (-.020, .046), (-.028, .016), (-.046, .024), (-.042, -.016), (0, -.012)]); w.teil(platte(K, .012, .004, 'weiss', R).r(0, -90, 0).t(.006, .528, .130), 'Head')
    for s in SEITEN: w.teil(kugelteil((s * .013, .436, .168), (.0095, .020, .0105), R, 10), 'Kiefer')
    # Gefieder: Hals, Brust, Flügel, Schwanz
    B = lambda u, w_: np.stack([np.sin(w_) * u, 0 * w_, np.cos(w_) * u], 1)
    for j, (y, z, R_, m_, l, f) in enumerate(((.415, .115, .06, 10, .046, .42), (.385, .103, .07, 12, .052, .46), (.350, .085, .09, 14, .058, .40), (.312, .060, .11, 15, .062, .22), (.275, .050, .12, 13, .062, .14), (.238, .045, .12, 11, .058, .10))):
        b = np.linspace(-1, 1, m_) * (np.pi * .96 if j < 3 else 1.9) + (j % 2) * .12; gefieder(w, g, B(R_, b) + V3(0, y, z), B(.30, b) - V3(0, 1, 0), l, l * .60, [(C1, C2), ('#f6c078', '#fff6e0'), ('#eaa85c', '#ffe4b8')] if j > 1 else [(C1, '#ffd890'), ('#eaa85c', '#ffe4b8')], 'Neck' if j < 2 else 'Body', f, tief=.04, leicht=True)
    for z in (-.02, -.07, -.12): x = np.linspace(-1, 1, 7); gefieder(w, g, np.stack([x * .085, .40 - .5 * (x * .085) ** 2 * 20 - .2 * np.abs(z), 0 * x + z], 1), (0, .05, -1), .075, .046, [(C0, '#e89a54'), ('#b05c2c', '#e0904a')], 'Body', .10, tief=.04, leicht=True)
    for s in SEITEN:
        for j, (z0, y0, n, l, c) in enumerate(((.040, .335, 5, .070, ('#d8803e', C2)), (.010, .318, 6, .080, (C0, C1)), (-.025, .300, 6, .092, ('#a8542a', '#f0a85c')), (-.065, .285, 6, .108, ('#7c3c22', '#e0904a')))): t = np.linspace(-1, 1, n); gefieder(w, g, np.stack([0 * t + s * .135, y0 + t * .050, z0 + .014 * t], 1), (s * .05, -.26, -1), l, .040, c, f'Wing{s}' if j < 3 else f'Spitze{s}', .12 + .03 * j, tief=.03, leicht='beide')
    for i, x in enumerate(np.linspace(-1, 1, 9)):
        for j in (0, 1): w.teil(blatt3((x * .020, .365 - .02 * j, -.185), (x * .42, .95 - .30 * abs(x) - .35 * j, -.75), (x * .8, .4, .9), .135 - .03 * abs(x) - .02 * j, .036, ['#7c3c22', '#4a2a20'][i % 2], ['#e0904a', '#2c5a4a'][i % 2], 'oval', 5, .12, .35, .04, 'weiss'), 'Tail')
    w.fokus((0, .47, .15), .10, 1.6); return zwei_leben(w, 3.6, .018, 34, (44, 40), dict(T=.74, schritt=.050, hub=.030, stand=.60, fuss=40, wipp=.03, nick=9), dict(T=.36, schritt=.075, hub=.045, stand=.48, wipp=.05, nick=7, fl=34, vor=12))


@wesen('waldkauz', 'Waldkauz', 'Tier')
def waldkauz():
    from lw_eule import eule_bauen
    return eule_bauen('waldkauz', 'Waldkauz', ('#a87848', '#e8c898', '#5c3c22', '#f4e2c0', '#f0dcb8'), '#3a2414', gr=.50)

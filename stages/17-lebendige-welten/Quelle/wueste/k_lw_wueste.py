"""Tiere der Versunkenen Wüste: Erdmännchen, Reitkamel, Gecko, Ibis."""
from tierbau import *


@wesen('erdmaennchen', 'Erdmännchen', 'Tier')
def erdmaennchen():
    A, D, H, W = '#d0a068', '#7a5236', '#f0cc94', '#fff0d4'
    G = dict(hi=(.150, -.130), br=(.158, .030), ha=(.185, .110), ko=(.228, .150), ki=(.205, .190), auge=(.032, .250, .186), ohr=(.050, .258, .140), schw=[(.150, -.180), (.110, -.250), (.070, -.330), (.045, -.410)], v=((.040, .140, .085), (.046, .085, .070), (.046, .018, .090)), h=((.050, .130, -.120), (.058, .085, -.070), (.056, .018, -.125)), box=[[-.24, 0, -.52], [.24, .52, .32]])
    w = vierbein('erdmaennchen', 'Erdmännchen', .45, G, (6500, 2000), weich=.024); g = w.g('leib', 'fell', amp=.65)
    g.kette(['Hinten', 'Hinten', 'Body', 'Body'], [(0, .140, -.140, .058), (0, .152, -.070, .062), (0, .155, .010, .058), (0, .162, .080, .054)], A, k=.02); g.kette(['Body', 'Neck', 'Head'], [(0, .165, .090, .046), (0, .195, .122, .038), (0, .225, .145, .038)], A, k=.016); g.ei('Body', (0, .132, .060), (.040, .036, .070), W, None, .016)
    g.ei('Head', (0, .240, .158), (.050, .044, .050), A, None, .014); g.kette('Head', [(0, .232, .180, .030), (0, .222, .218, .017)], W, k=.010); g.kette('Kiefer', [(0, .212, .180, .020), (0, .208, .210, .011)], W, k=.008); g.kette(['Tail0', 'Tail1', 'Tail2', 'Tail3'], [(0, .150, -.175, .026), (0, .110, -.250, .018), (0, .070, -.330, .015), (0, .045, -.415, .009)], [A, A, D], k=.012)
    for s in SEITEN:
        g.ei(f'Ear{s}', (s * .052, .258, .140), (.010, .018, .016), D, (0, s * 10, 0), .006); g.ei(f'H{s}', (s * .050, .118, -.110), (.032, .048, .044), A, None, .016); g.kette([f'H{s}', f'HK{s}'], [(s * .058, .092, -.080, .026), (s * .058, .078, -.068, .020), (s * .056, .030, -.128, .013)], A, k=.010); g.kette(f'HF{s}', [(s * .056, .018, -.128, .013), (s * .057, .014, -.070, .014)], H, k=.006, sx=1.1)
        g.kette([f'V{s}', f'VK{s}'], [(s * .040, .148, .082, .026), (s * .046, .085, .070, .016), (s * .046, .032, .086, .011)], A, k=.010); g.ei(f'VF{s}', (s * .046, .015, .096), (.013, .011, .020), H, None, .006)
        for f, z, x in ((f'HF{s}', -.056, .057), (f'VF{s}', .114, .046)):
            for i in (-1, 0, 1): w.teil(dorn((s * x + i * .008, .014, z), (s * x + i * .010, .006, z + .024), .0036, D, '#2a1a14', (0, .25, 0), 6, 2, 'weiss'), f)
        for i in range(3): w.teil(rohr(np.array([(s * .012, .222 - .004 * i, .216), (s * .040, .226 - .010 * i, .224 - .005 * i), (s * .064, .220 - .014 * i, .214 - .008 * i)]), lambda k: .0008 * (1.2 - k), 4 / S.q, 'weiss', '#fff6e8'), 'Head')
    def malen(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 22, 6, 3); C = misch(C, D, .55 * maske(np.abs(sin(z * 105 + 1.5 * n)), .55, .9) * maske(N[:, 1] + .3 * n, .1, .8) * maske(z, .06, .02) * maske(z, -.19, -.15)); C = misch(C, W, .6 * maske(-N[:, 1] + .2 * n, .2, .8) * maske(z, -.15, -.10)); C = misch(C, D, .9 * maske(z, -.36, -.40))
        for s in SEITEN: d = np.linalg.norm((P - [s * .036, .249, .184]) * [.8, 1.1, .8], axis=1); C = misch(C, '#2e1c18', .92 * maske(d, .024, .015))
        return misch(C, H, .5 * maske(y, .262, .275) * maske(z, .1, .14))
    g.malen.append(malen); w.teil(kugelteil((0, .226, .234), (.0085, .0070, .0070), '#1c1214', 9), 'Head'); augen(w, g, (.0350, .250, .1880), .0135, (.52, .10, .84), '#7a4a24', None, .9, 0, pup=.74, gross=1.30); w.fokus((0, .24, .18), .07, 1.7)
    vier_leben(w, 3.4, .022, 34, 8, 10, 2, 14, (34, 22), 10, dict(T=.56, schritt=.075, hub=.028, art='trab', stand=.58, fuss=22, wipp=.05, seit=2), dict(T=.36, schritt=.13, hub=.05, art='galopp', stand=.42, fuss=30, wipp=.10, kipp=12))
    # Wache stehen: ganz aufrichten, in alle Richtungen spähen
    auf = {'Hinten': (-62, 0, 0), 'Hinten.pos': (0, .040, -.012), 'Body': (-22, 0, 0), 'Neck': (30, 0, 0), 'Head': (50, 0, 0), 'V1': (52, 0, 4), 'V-1': (52, 0, -4), 'VK1': (-58, 0, 0), 'VK-1': (-58, 0, 0), 'VF1': (30, 0, 0), 'VF-1': (30, 0, 0), 'Tail0': (46, 0, 0), 'Tail1': (14, 0, 0)}; nu_ = {k: (0, 0, 0) for k in auf}; B_ = w.beine; w.beine = {k: v for k, v in B_.items() if k[0] == 'H'}
    posen(w, 'Wachen', 5.0, [(0, nu_), (.45, auf), (.9, {**auf, 'Head': (50, 44, 0), 'Neck': (30, 14, 0)}), (1.6, {**auf, 'Head': (48, 44, 0), 'Neck': (30, 14, 0)}), (1.8, {**auf, 'Head': (50, -40, 0), 'Neck': (30, -14, 0)}), (2.7, {**auf, 'Head': (46, -40, 0), 'Neck': (30, -14, 0)}), (2.9, {**auf, 'Head': (56, 0, 12)}), (3.6, {**auf, 'Head': (42, 0, 0)}), (4.3, auf), (5.0, nu_)]); w.beine = B_; return w


@wesen('kamel', 'Reitkamel', 'Tier')
def kamel():
    A, D, H, R, B = '#d8a868', '#9a6c3c', '#f4d8a4', '#d0402e', '#2456b8'
    G = dict(hi=(1.32, -.48), br=(1.36, .12), ha=(1.36, .60), ko=(1.98, 1.02), ki=(1.88, 1.16), auge=(.125, 2.05, 1.14), ohr=(.105, 2.12, .98), schw=[(1.36, -.76), (1.08, -.86)], v=((.19, 1.12, .40), (.20, .64, .42), (.20, .10, .42)), h=((.19, 1.10, -.52), (.20, .64, -.42), (.20, .10, -.54)), box=[[-.9, 0, -1.3], [.9, 2.5, 1.8]])
    w = vierbein('kamel', 'Reitkamel', 2.2, G, (9000, 2800), weich=.08, tex=1024); g = w.g('leib', 'fell', amp=.7)
    g.kette(['Hinten', 'Hinten', 'Body', 'Body'], [(0, 1.30, -.62, .26), (0, 1.32, -.35, .32), (0, 1.32, .05, .36), (0, 1.30, .42, .29)], A, k=.10, sx=.88); g.ei('Hinten', (0, 1.62, -.30), (.17, .27, .23), A, None, .12); g.ei('Body', (0, 1.66, .24), (.17, .25, .22), A, None, .12)
    g.kette(['Body', 'Neck', 'Neck', 'Head'], [(0, 1.28, .52, .22), (0, 1.22, .80, .165), (0, 1.52, 1.00, .130), (0, 1.90, 1.02, .118)], A, k=.07); g.ei('Head', (0, 2.03, 1.06), (.118, .120, .150), A, None, .05); g.kette('Head', [(0, 1.99, 1.18, .092), (0, 1.94, 1.36, .078)], H, k=.04); g.kette('Kiefer', [(0, 1.89, 1.16, .070), (0, 1.86, 1.34, .056)], H, k=.03); g.kette(['Tail0', 'Tail1'], [(0, 1.38, -.82, .050), (0, 1.10, -.90, .032), (0, .92, -.90, .022)], A, k=.03)
    for s in SEITEN:
        g.ei('Head', (s * .034, 1.95, 1.40), (.045, .046, .045), H, None, .02); g.kette(f'Ear{s}', [(s * .095, 2.11, .98, .030), (s * .135, 2.20, .95, .032), (s * .150, 2.26, .93, .010)], A, k=.012, sy=.5)
        for k in 'VH':
            p, q, f = G[k.lower()]; g.kette([f'{k}{s}', f'{k}{s}', f'{k}K{s}'], [(s * p[0], p[1] + .06, p[2], .185), (s * (p[0] + .01), .86, (p[2] + q[2]) / 2, .115), (s * q[0], q[1], q[2], .085), (s * f[0], .16, f[2], .052)], A, k=.05); g.ei(f'{k}K{s}', (s * q[0], q[1], q[2] + .02), (.078, .080, .078), D, None, .03); g.ei(f'{k}F{s}', (s * f[0], .055, f[2] + .05), (.105, .058, .135), D, None, .03)
            for i in (-1, 1): g.ei(f'{k}F{s}', (s * f[0] + i * .045, .045, f[2] + .165), (.034, .032, .034), '#4a3424', None, .008)
    def malen(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 5, 5, 3); C = misch(C, D, .5 * maske(y + .05 * n, 1.62, 1.86) * maske(z, .55, .45)); C = misch(C, D, .35 * maske(n, .2, .8)); C = misch(C, H, .45 * maske(-N[:, 1] + .3 * n, .2, .9)); C = misch(C, D, .6 * maske(y, .16, .06)); C = misch(C, D, .5 * maske(z, .80, .72) * maske(y, 1.30, 1.10) * maske(z, .45, .58))
        for s in SEITEN: C = misch(C, '#6a4428', .55 * maske(np.linalg.norm(P - [s * .110, 2.05, 1.14], axis=1), .058, .038)); C = misch(C, '#3a2418', .9 * maske(np.linalg.norm((P - [s * .045, 1.965, 1.445]) * [1, 1.8, 1], axis=1), .022, .012))
        return misch(C, '#6a4030', .8 * maske(np.abs(y - 1.905), .006, .002) * maske(z, 1.24, 1.30) * maske(np.abs(x), .11, .09))
    g.malen.append(malen); augen(w, g, (.1080, 2.055, 1.130), .0370, (.84, .02, .54), '#5a3418', D, .74, 8, pup=.84, gross=1.30)
    for s in SEITEN:
        for i in range(4): w.teil(dorn((s * (.128 + .004 * i), 2.084 + .002 * i, 1.115 + .016 * i), (s * (.172 + .004 * i), 2.092, 1.125 + .020 * i), .0050, '#3a2418', '#5a3a28', (0, .2, 0), 5, 2, 'weiss'), 'Head')
    from wteile import zotteln
    zotteln(w, g, [(x, 2.14 - abs(x) * .4, .96) for x in np.linspace(-.07, .07, 6)], (0, .5, .6), .11, .04, D, (D, A), 'Head', .7); zotteln(w, g, [(s * .02, 1.20 + .09 * i, 1.0 + .012 * i) for s in SEITEN for i in range(5)], (0, -1, .35), .20, .06, D, (D, A), 'Neck', .4); zotteln(w, g, [(0, .92, -.90), (.015, .94, -.91), (-.015, .94, -.91)], (0, -1, 0), .22, .05, D, ('#5a3a22', D), 'Tail1', .3)
    # Satteldecke zwischen den Höckern, Zaumzeug, Quasten, Glocke
    def decke(u, v): t = (u - .5) * 2; a = t * 1.45; rr = .385 - .02 * np.cos(v * 9); return np.stack([np.sin(a) * rr * .98, 1.33 + np.cos(a) * rr * 1.03 - .10 * np.abs(t) ** 3 * 0, -.03 + (v - .5) * .44], -1)
    for i, (f0, f1, c) in enumerate(((0, 1, R), (.10, .90, '#f0b83a'), (.14, .86, B))):
        m = flaeche(lambda u, v, f0=f0, f1=f1: decke(.5 + (u - .5) * (f1 - f0) * 1.0, .5 + (v - .5) * (f1 - f0)), (34 if S.art == 'voll' else 18 if S.art == 'pc' else 10) / S.q, (12 if S.art == 'voll' else 5 if S.art == 'pc' else 2) / S.q, 'samt', c, dick=.02); m.P = m.P + norm(m.P * [1, 1, 0] - [0, 1.33, 0]) * (.022 + .007 * i); w.teil(m, lambda Q: {'Body': np.clip((Q[:, 2] + .30) / .5, 0, 1), 'Hinten': 1 - np.clip((Q[:, 2] + .30) / .5, 0, 1)})
    def zuegel(Q): k = np.clip((Q[:, 2] - .95) / .34, 0, 1); b = np.clip((.62 - Q[:, 2]) / .42, 0, 1); return {'Head': k, 'Neck': (1 - k) * (1 - b), 'Body': (1 - k) * b}
    for s in SEITEN:
        for i in range(5): z = -.22 + .095 * i; w.teil(dorn((s * .392, 1.292, z), (s * .398, 1.17, z), .020, '#f0b83a', R, (0, 0, 0), 7, 3, 'samt', .4, .7), 'Body')
        w.teil(rohr(spline(np.array([(s * .080, 1.955, 1.29), (s * .118, 2.00, 1.16), (s * .112, 2.085, 1.02), (0, 2.150, .985)]), 5), .010, 6 / S.q, 'leder', R), 'Head'); w.teil(rohr(spline(np.array([(s * .080, 1.955, 1.29), (s * .20, 1.55, 1.12), (s * .22, 1.45, .70), (s * .18, 1.70, .12)]), 6), .009, 5 / S.q, 'leder', R), zuegel); w.teil(kugelteil((s * .100, 1.955, 1.255), .022, '#f0b83a', 10, 'metall'), 'Head')
    w.teil(rohr(np.array([(np.cos(t) * .092, 1.955 + .012 * np.sin(t), 1.28 + 0 * t) if False else (np.cos(t) * .094, 1.935 + np.sin(t) * .086, 1.29) for t in np.linspace(0, TAU, 19)]), .010, 6 / S.q, 'leder', R, geschlossen=True), 'Head'); w.teil(rohr(np.array([(np.cos(t) * .185, 1.27 + .10 * np.sin(t), .80 - .14 * np.sin(t)) for t in np.linspace(0, TAU, 23)]), .018, 7 / S.q, 'samt', R, geschlossen=True), 'Neck'); w.teil(dreh([(0, .0), (.045, .0), (.040, .035), (.022, .065), (0, .075)], 14 / S.q, 'metall', '#f0b83a', .9).t(0, 1.075, .945), 'Neck')
    w.fokus((0, 2.02, 1.18), .22, 1.6)
    vier_leben(w, 5.4, .014, 22, 7, 14, 2, 18, (54, 20), 9, dict(T=1.45, schritt=.44, hub=.16, art='schritt', stand=.64, fuss=14, wipp=.020, nick=5), dict(T=.82, schritt=.70, hub=.26, art='trab', stand=.48, fuss=18, wipp=.05, nick=6), pos=(0, -.05, .04))
    nu_ = {k: (0, 0, 0) for k in ('Neck', 'Head', 'Kiefer', 'Ear1', 'Ear-1', 'Body')}; ho = {'Neck': (-16, 0, 0), 'Head': (-22, 0, 0), 'Kiefer': (20, 0, 0), 'Ear1': (-20, 0, 0), 'Ear-1': (-20, 0, 0), 'Body': (-3, 0, 0)}
    posen(w, 'Roehren', 3.4, [(0, nu_), (.6, {**nu_, 'Neck': (8, 0, 0), 'Head': (8, 0, 0)}), (1.1, ho), (1.4, {**ho, 'Kiefer': (12, 0, 0), 'Head': (-22, 12, 4)}), (1.7, {**ho, 'Kiefer': (24, 0, 0)}), (2.1, {**ho, 'Kiefer': (14, 8, 0), 'Head': (-20, -12, -4)}), (3.4, nu_)]); return w


@wesen('gecko', 'Leopardgecko', 'Tier')
def gecko():
    A, D, H, W = '#f0c050', '#5a3a4c', '#ffe49a', '#fff4dc'
    G = dict(hi=(.050, -.070), br=(.052, .020), ha=(.056, .080), ko=(.066, .115), ki=(.054, .125), auge=(.034, .078, .140), schw=[(.046, -.110), (.038, -.170), (.028, -.235), (.020, -.300)], v=((.032, .050, .060), (.075, .046, .072), (.095, .010, .092)), h=((.030, .046, -.075), (.078, .044, -.062), (.098, .010, -.085)), box=[[-.2, 0, -.38], [.2, .2, .24]])
    w = vierbein('gecko', 'Leopardgecko', .36, G, (5500, 1700), weich=.016); g = w.g('leib', 'schuppen', amp=.7)
    g.kette(['Hinten', 'Hinten', 'Body', 'Body', 'Neck'], [(0, .044, -.095, .030), (0, .048, -.040, .040), (0, .050, .020, .041), (0, .052, .060, .034), (0, .056, .092, .027)], A, k=.012, sx=1.12, sy=.85); g.ei('Head', (0, .066, .130), (.044, .030, .042), A, None, .012); g.kette('Head', [(0, .062, .155, .027), (0, .058, .178, .018)], A, k=.008); g.kette('Kiefer', [(0, .047, .130, .026), (0, .046, .168, .015)], W, k=.008, sy=.6)
    g.kette(['Tail0', 'Tail0', 'Tail1', 'Tail2', 'Tail3'], [(0, .044, -.105, .026), (0, .042, -.140, .032), (0, .038, -.190, .030), (0, .028, -.250, .019), (0, .018, -.325, .005)], A, k=.010)
    for s in SEITEN:
        for k in 'VH':
            p, q, f = G[k.lower()]; g.kette([f'{k}{s}', f'{k}K{s}'], [(s * p[0], p[1], p[2], .018), (s * q[0], q[1], q[2], .0125), (s * f[0], .018, f[2], .0090)], A, k=.008); g.ei(f'{k}F{s}', (s * f[0], .010, f[2] + .004), (.012, .007, .012), H, None, .004)
            for i in range(5): a = np.radians(-74 + 37 * i) + s * .55; d = V3(np.sin(a), 0, np.cos(a)); c0 = V3(s * f[0], .008, f[2] + .004); g.kette(f'{k}F{s}', [(*(c0 + d * .008), .0052), (*(c0 + d * .023), .0036)], H, k=.003); g.ei(f'{k}F{s}', tuple(c0 + d * .025), (.0052, .0036, .0052), H, None, .002)
    def malen(P, C, N, g):
        x, y, z = P.T; q = S3.zellen(P, 34, 4); n = S3.nz(P, 28, 5, 3); o = maske(N[:, 1], -.15, .30); C = misch(C, W, .9 * (1 - o)); C = misch(C, D, .88 * maske(q[:, 0] + .05 * n, .36, .24) * o * maske(z, -.12, -.09)); C = misch(C, D, .85 * maske(np.abs(sin(z * 62)), .45, .75) * maske(z, -.115, -.14) * maske(N[:, 1], -.5, -.1)); return misch(C, '#ff9a50', .5 * maske(np.abs(x), .010, .002) * o)
    g.malen.append(malen); augen(w, g, (.0330, .080, .1400), .0135, (.78, .24, .56), '#e8a040', A, .95, -6, pup=.62, gross=1.30, schlitz=.42)
    for s in SEITEN: w.teil(kugelteil((s * .008, .063, .194), (.0020, .0018, .0014), '#3a2430', 6), 'Head')
    w.fokus((0, .07, .14), .06, 1.7); vier_leben(w, 3.8, .030, 26, 7, 16, 2, 0, (14, 10), 12, dict(T=.62, schritt=.040, hub=.016, art='kriech', stand=.62, fuss=0, wipp=.015, seit=11), dict(T=.30, schritt=.055, hub=.020, art='kriech', stand=.54, fuss=0, wipp=.02, seit=15))
    nu_ = {k: (0, 0, 0) for k in ('Head', 'Neck', 'Kiefer', 'Tail0', 'Tail1', 'Tail2', 'Tail3')}; w_ = lambda s: {'Tail0': (10, 22 * s, 0), 'Tail1': (6, 26 * s, 0), 'Tail2': (4, 30 * s, 0), 'Tail3': (0, 34 * s, 0), 'Head': (-16, 10 * s, 0), 'Neck': (-8, 0, 0), 'Kiefer': (22, 0, 0)}
    posen(w, 'Winken', 2.6, [(0, nu_), (.4, w_(1)), (.75, w_(-1)), (1.1, w_(1)), (1.45, w_(-1)), (1.8, {**nu_, 'Head': (-10, 0, 16)}), (2.6, nu_)]); return w


@wesen('ibis', 'Heiliger Ibis', 'Tier')
def ibis():
    W, G_, K, R = '#fbf6ea', '#d8d0c4', '#26242e', '#d88a5a'
    G = dict(br=(.400, -.030), ha=(.460, .100), ko=(.680, .150), ki=(.660, .185), schw=(.410, -.190), auge=(.026, .705, .185), fl=((.075, .455, .020), (.090, .410, -.130)), b=((.042, .330, -.010), (.045, .190, -.045), (.045, .018, .005)), pol=(0, 0, -1))
    w = zweibein('ibis', 'Heiliger Ibis', .78, G, (6500, 2000), weich=.03); g = w.g('leib', 'federn', amp=.6)
    g.ei('Body', (0, .410, -.050), (.088, .092, .165), W, (12, 0, 0)); g.kette(['Body', 'Neck', 'Neck', 'Head'], [(0, .440, .070, .060), (0, .490, .128, .034), (0, .590, .125, .025), (0, .672, .148, .026)], [W, K, K], k=.022); g.ei('Head', (0, .700, .172), (.029, .030, .042), K, None, .012); g.kette('Tail', [(0, .425, -.180, .045), (0, .420, -.255, .024)], W, sx=1.3, k=.02)
    for s in SEITEN:
        g.ei(f'Wing{s}', (s * .082, .430, -.040), (.022, .062, .118), W, (8, s * -4, 0), .012); g.ei(f'B{s}', (s * .044, .335, -.012), (.036, .062, .042), W, None, .02); g.kette([f'B{s}', f'K{s}'], [(s * .045, .285, -.020, .018), (s * .045, .190, -.045, .0125), (s * .045, .030, .000, .0085)], K, k=.006)
        f = w.P[f'F{s}']
        for a, l in ((-.50, .062), (0, .076), (.50, .062), (np.pi, .040)): d = V3(np.sin(a), 0, np.cos(a)); q = V3(f[0], .009, f[2]); g.kette(f'F{s}', [(*(q + V3(0, .005, 0)), .0082), (*(q + d * l), .0048)], K, k=.004)
    def malen(P, C, N, g): x, y, z = P.T; n = S3.nz(P, 14, 5, 3); C = misch(C, G_, .5 * maske(n, .1, .8) * maske(y, .52, .48)); return misch(C, '#4a4454', .5 * maske(N[:, 1] + .3 * n, .5, 1) * maske(y, .52, .56))
    g.malen.append(malen); augen(w, g, (.0265, .706, .1840), .0095, (.90, .08, .40), '#a83a20', None, pup=.55, gross=1.15)
    B0 = spline(np.array([(0, .702, .205), (0, .694, .270), (0, .660, .330), (0, .600, .372)]), 6); w.teil(rohr(B0, lambda t: .0135 * (1 - t) ** .7 + .0035, 9 / S.q, 'weiss', K), 'Head'); w.teil(rohr(B0 - [0, .010, .004], lambda t: .0090 * (1 - t) ** .7 + .0028, 7 / S.q, 'weiss', '#3a3644'), 'Kiefer')
    ku = [(W, '#ffffff'), (G_, W)]
    for s in SEITEN:
        for j, (z0, y0, n, l, c) in enumerate(((.045, .470, 5, .085, ku[0]), (.000, .450, 6, .100, ku[1]), (-.050, .430, 6, .120, ku[0]), (-.100, .410, 6, .150, (K, '#3c4a6a')))): t = np.linspace(-1, 1, n); gefieder(w, g, np.stack([0 * t + s * .115, y0 + t * .045, z0 + .010 * t], 1), (s * .04, -.20, -1), l, .036, [c], f'Wing{s}' if j < 2 else f'Spitze{s}', .10 + .02 * j, tief=.03)
    for i, x in enumerate(np.linspace(-1, 1, 11)): w.teil(blatt3((x * .034, .440 - .012 * abs(x), -.205), (x * .30, -.12 - .10 * abs(x), -1), (x * .5, 1, -.1), .170 - .02 * abs(x), .034, K, ['#3c4a6a', '#4a3a5c'][i % 2], 'oval', 5, .12, .30, .04, 'weiss'), 'Tail')
    for i in range(9): x = (i - 4) / 4; w.teil(blatt3((x * .060, .455 - .03 * abs(x), .098 - .02 * abs(x)), (x * .3, -.9, .55), (x * .3, .3, 1), .085, .026, G_, W, 'spitz', 4, .1, .2, .04, 'weiss'), 'Body')
    w.fokus((0, .69, .19), .09, 1.6); zwei_leben(w, 4.4, .014, 30, (62, 30), dict(T=1.0, schritt=.105, hub=.070, stand=.62, fuss=34, wipp=.03, nick=6), dict(T=.52, schritt=.16, hub=.10, stand=.48, wipp=.05, nick=6, fl=46, vor=10), fluegel=4, schwanz=4)
    gr_ = {'Wing1': (0, -66, 34), 'Wing-1': (0, 66, -34), 'Spitze1': (0, -18, 14), 'Spitze-1': (0, 18, -14), 'Neck': (-14, 0, 0), 'Body': (-8, 0, 0)}; nu_ = {k: (0, 0, 0) for k in gr_}; ab = {**gr_, 'Wing1': (0, -66, -14), 'Wing-1': (0, 66, 14)}
    posen(w, 'Strecken', 3.0, [(0, nu_), (.45, gr_), (.75, ab), (1.05, gr_), (1.35, ab), (1.65, gr_), (3.0, nu_)]); return w

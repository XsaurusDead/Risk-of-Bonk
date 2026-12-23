"""Tiere der Kohlemine: Maulwurf mit Grubenhelm, Fledermaus."""
from tierbau import *


@wesen('maulwurf', 'Maulwurf mit Grubenhelm', 'Tier')
def maulwurf():
    A, D, H, R = '#3e3a50', '#24222e', '#6c6684', '#ff9aa0'; r = np.random.default_rng(3)
    G = dict(hi=(.120, -.110), br=(.130, .040), ha=(.150, .110), ko=(.175, .165), ki=(.148, .215), auge=(.050, .203, .230), schw=[(.120, -.215)], v=((.085, .110, .105), (.125, .075, .130), (.140, .030, .165)), h=((.060, .085, -.115), (.080, .055, -.095), (.080, .020, -.120)), box=[[-.3, 0, -.34], [.3, .36, .38]])
    w = vierbein('maulwurf', 'Maulwurf mit Grubenhelm', .42, G, (6500, 2000), weich=.024); g = w.g('leib', 'fell', amp=.9)
    g.kette(['Hinten', 'Hinten', 'Body', 'Body', 'Neck', 'Head'], [(0, .125, -.160, .085), (0, .140, -.070, .118), (0, .145, .030, .122), (0, .150, .110, .104), (0, .165, .165, .088), (0, .172, .215, .064)], A, k=.03); g.kette('Head', [(0, .166, .245, .046), (0, .158, .300, .026)], H, k=.02); g.kette('Kiefer', [(0, .142, .225, .034), (0, .138, .270, .018)], H, k=.012); g.kette('Tail0', [(0, .125, -.225, .020), (0, .150, -.285, .010)], R, k=.012)
    for s in SEITEN:
        g.kette([f'V{s}', f'VK{s}'], [(s * .075, .120, .100, .058), (s * .118, .080, .128, .044)], A, k=.02); g.ei(f'VF{s}', (s * .148, .040, .165), (.050, .022, .050), R, (0, s * 18, s * 12), .014); g.kette([f'H{s}', f'HK{s}'], [(s * .062, .080, -.120, .046), (s * .080, .050, -.100, .030)], A, k=.016); g.ei(f'HF{s}', (s * .082, .018, -.090), (.026, .016, .042), R, None, .010)
        for i in range(5): a = np.radians(-46 + 26 * i) * s; d = V3(np.sin(a + s * .25), -.10, np.cos(a + s * .25)); q = V3(s * .148, .040, .165) + d * .044; g.kette(f'VF{s}', [(*q, .0115), (*(q + d * .022), .0090)], R, k=.006); w.teil(dorn(q + d * .020, q + d * .062 + V3(0, -.010, 0), .0080, '#fff0d8', '#d8b890', (0, .25, 0), 7, 3, 'weiss'), f'VF{s}')
        for i in (-1, 0, 1): w.teil(dorn((s * .082 + i * .013, .018, -.052), (s * .082 + i * .016, .008, -.032), .0050, '#fff0d8', '#d8b890', (0, .2, 0), 6, 2, 'weiss'), f'HF{s}')
        for i in range(4): w.teil(rohr(np.array([(s * .014, .152 - .004 * i, .305), (s * .050, .158 - .012 * i, .322 - .006 * i), (s * .080, .148 - .016 * i, .312 - .010 * i)]), lambda k: .0011 * (1.2 - k), 4 / S.q, 'weiss', '#fff6e8'), 'Head')
    def malen(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 15, 6, 3); C = misch(C, H, .55 * maske(-N[:, 1] + .3 * n, .2, .9) * maske(y, .13, .09)); C = misch(C, D, .4 * maske(N[:, 1] + .3 * n, .5, 1.1)); C = misch(C, R, .95 * maske(z, .296, .306)); C = misch(C, R, .6 * maske(np.abs(x), .012, .004) * maske(y, .148, .144) * maske(z, .24, .27))
        for s in SEITEN: C = misch(C, H, .8 * maske(np.linalg.norm(P - [s * .050, .203, .230], axis=1), .032, .022)); C = misch(C, R, .45 * maske(np.linalg.norm(P - [s * .046, .168, .240], axis=1), .022, .008))
        return C
    g.malen.append(malen); w.teil(kugelteil((0, .164, .322), (.0190, .0165, .0140), '#ff8a94', 12), 'Head'); w.teil(quader(.018, .016, .006, 'weiss', .002, 0, '#fffaf0').t(0, .142, .292), 'Head'); augen(w, g, (.0500, .203, .2300), .0150, (.62, .18, .76), '#33241c', None, .95, -4, pup=.92, gross=1.34, platt=.85)
    # Grubenhelm mit Lampe, Halstuch
    H_ = dreh([(0, .070), (.030, .064), (.054, .044), (.064, .012), (.066, 0), (.084, -.006), (.086, -.012), (.060, -.010)], 26 / S.q, 'lack', '#f0b82c', .3, hart=40) + rohr([(0, .012, .066), (0, .050, .052), (0, .074, 0), (0, .050, -.052), (0, .012, -.066)], .006, 6 / S.q, 'lack', '#d89a18', .3); L_ = dreh([(.012, 0), (.022, .004), (.024, .022), (.018, .026)], 14 / S.q, 'metall', '#e0a040', .9).r(90, 0, 0).t(0, .030, .058); X = lambda m: m.r(-14, 0, 0).t(0, .226, .168)
    w.teil(X(H_ + L_), 'Head'); w.teil(X(dreh([(0, .029), (.012, .028), (.018, .024)][::-1], 12 / S.q, 'weiss', '#fff4c0').r(90, 0, 0).t(0, .030, .058)), 'Head', glut='#ffd870')
    w.teil(rohr(np.array([(np.cos(t) * .100, .152 + .088 * np.sin(t), .148 + .030 * np.sin(t)) for t in np.linspace(0, TAU, 21)]), .013, 7 / S.q, 'samt', '#d8433a', geschlossen=True), 'Neck'); w.teil(blatt3((0, .078, .152), (.35, -.7, .8), (0, .3, 1), .075, .052, '#d8433a', '#ff7060', 'oval', 4, .1, .2, .05, 'samt'), 'Neck')
    w.fokus((0, .18, .25), .09, 1.7); vier_leben(w, 3.6, .026, 20, 9, 14, 4, 0, (20, 10), 10, dict(T=.80, schritt=.065, hub=.030, art='trab', stand=.60, fuss=14, wipp=.05, seit=3), dict(T=.44, schritt=.095, hub=.040, art='trab', stand=.50, fuss=18, wipp=.08, seit=4))
    # Graben: Vorderpfoten schaufeln abwechselnd
    B_ = w.beine; w.beine = {}; ru = {k: (0, 0, 0) for k in ('Hinten', 'Body', 'Neck', 'Head', 'V1', 'V-1')}; ge = {'Hinten': (10, 0, 0), 'Body': (14, 0, 0), 'Neck': (12, 0, 0), 'Head': (10, 0, 0), 'V1': (0, 0, 0), 'V-1': (0, 0, 0)}; sl = lambda s: {**ge, 'V1': (-34 * (s > 0) + 10, s * 6, 0), 'V-1': (-34 * (s < 0) + 10, s * 6, 0), 'Body': (14, s * 7, s * 4)}
    posen(w, 'Graben', 2.8, [(0, ru), (.35, ge), *[(.55 + .22 * i, sl(1 if i % 2 else -1)) for i in range(8)], (2.35, {**ru, 'Head': (-16, 0, 14)}), (2.8, ru)]); w.beine = B_; return w


@wesen('hoehlenflatterer', 'Fledermaus', 'Tier')
def fledermaus():
    A, D, H, F_ = '#8a5a48', '#4a2e30', '#e0a878', '#7a4450'; r = np.random.default_rng(4)
    L = [('Root', None, (0, 0, 0)), ('Body', 'Root', (0, .30, 0)), ('Head', 'Body', (0, .375, .010)), ('Kiefer', 'Head', (0, .392, .050))]
    for s in SEITEN: L += [(f'Eye{s}', 'Head', (s * .026, .428, .050)), (f'Ear{s}', 'Head', (s * .036, .458, .010)), (f'Wing{s}', 'Body', (s * .045, .355, -.010)), (f'Mitte{s}', f'Wing{s}', (s * .185, .415, -.020)), (f'Spitze{s}', f'Mitte{s}', (s * .345, .360, -.025)), (f'F{s}', 'Body', (s * .025, .225, 0))]
    w = Wesen('hoehlenflatterer', 'Fledermaus', skelett('hoehlenflatterer', L, [[-.6, .1, -.3], [.6, .62, .3]]), .60, (6000, 1800), 1024, 3, .02, 'Pelt'); g = w.g('leib', 'fell', amp=.8)
    g.kette('Body', [(0, .250, -.005, .034), (0, .300, .002, .056), (0, .345, .004, .052)], A, k=.02); g.ei('Body', (0, .320, .034), (.040, .050, .030), H, None, .014); g.ei('Head', (0, .418, .014), (.054, .050, .048), A, None, .018); g.ei('Head', (0, .405, .056), (.026, .020, .020), H, None, .012); g.ei('Kiefer', (0, .390, .050), (.018, .010, .018), H, None, .006)
    for s in SEITEN:
        g.kette(f'Ear{s}', [(s * .034, .452, .008, .022), (s * .052, .500, .002, .026), (s * .066, .548, -.004, .006)], A, k=.008, sx=1.0, sy=.42, seite=(1, 0, -s * .3)); g.kette(f'Ear{s}', [(s * .037, .470, .018, .010), (s * .052, .500, .014, .016), (s * .062, .532, .006, .004)], '#ffb0a0', k=.004, sx=1.0, sy=.42, seite=(1, 0, -s * .3), op=1)
        g.kette(f'F{s}', [(s * .024, .235, 0, .014), (s * .028, .200, .012, .009)], D, k=.008)
        for i in (-1, 0, 1): w.teil(dorn((s * .028 + i * .008, .202, .012), (s * .028 + i * .011, .182, .022), .0040, D, '#1c1214', (0, .2, 0), 6, 2, 'weiss'), f'F{s}')
        # Flügelknochen und Haut
        A0, E, Ha, Sp = V3(s * .045, .355, -.010), V3(s * .185, .415, -.020), V3(s * .345, .360, -.025), V3(s * .520, .300, -.020); g.kette([f'Wing{s}', f'Mitte{s}', f'Spitze{s}', f'Spitze{s}'], [(*A0, .016), (*E, .011), (*Ha, .008), (*Sp, .004)], A, k=.006)
        Fi = [Sp, V3(s * .430, .200, -.022), V3(s * .315, .165, -.022), V3(s * .190, .190, -.018), V3(s * .035, .235, -.008)]
        for f in Fi[1:3]: g.kette(f'Spitze{s}' if f[0] * s > .40 else f'Mitte{s}', [(*Ha, .0070), (*((Ha + f) / 2 + V3(s * .012, .010, 0)), .0050), (*f, .0030)], A, k=.004)
        oben = spline(np.array([A0 + V3(-s * .01, -.01, 0), (A0 + E) / 2 + V3(0, .008, 0), E, (E + Ha) / 2 + V3(0, .008, 0), Ha, (Ha + Sp) / 2 + V3(0, .006, 0), Sp]), 6); un = []
        P_ = [Fi[4], Fi[3], Fi[2], Fi[1], Fi[0]]
        for i in range(4): t = np.linspace(0, 1, 9)[: 9 if i == 3 else 8]; m = (P_[i] + P_[i + 1]) / 2 + V3(-s * .004, .034, 0); un.append(((1 - t) ** 2)[:, None] * P_[i] + (2 * t * (1 - t))[:, None] * m + (t ** 2)[:, None] * P_[i + 1])
        un = np.concatenate(un); q = lambda X, u: np.stack([np.interp(u, np.linspace(0, 1, len(X)), X[:, k]) for k in range(3)], -1)
        def haut(u, v, oben=oben, un=un): return q(oben, u) * (1 - v[..., None]) + q(un, u) * v[..., None] + np.stack([0 * u, 0 * u, -.012 * np.sin(np.pi * v) * (1 + .5 * np.sin(u * 14))], -1)
        m = flaeche(haut, 30 / S.q if S.art == 'voll' else (22 if S.art == 'pc' else 13) / S.q, (12 if S.art == 'voll' else 7 if S.art == 'pc' else 4) / S.q, 'leder', F_, dick=.0035); x = np.abs(m.P[:, 0]); m.C = np.clip(m.C * (0.75 + .9 * np.clip(x / .5, 0, 1))[:, None], 0, 1)
        def gew(Q, s=s): x = np.abs(Q[:, 0]); an, b2, b3 = np.clip((x - .045) / .14, 0, 1), np.clip((x - .150) / .07, 0, 1), np.clip((x - .310) / .07, 0, 1); return {'Body': 1 - an, f'Wing{s}': an * (1 - b2), f'Mitte{s}': b2 * (1 - b3), f'Spitze{s}': b2 * b3}
        w.teil(m, gew)
    def malen(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 22, 6, 3); C = misch(C, D, .5 * maske(n, .1, .7) * maske(np.abs(x), .10, .05)); C = misch(C, H, .7 * maske(z + .01 * n, .020, .046) * maske(np.abs(x), .06, .03)); return misch(C, D, .7 * maske(np.abs(x), .05, .12))
    g.malen.append(malen); w.teil(kugelteil((0, .414, .076), (.0090, .0075, .0065), '#3a2024', 9), 'Head'); augen(w, g, (.0270, .428, .0500), .0150, (.40, .10, .90), '#ffb040', None, .94, -4, pup=.70, gross=1.30, platt=.85)
    for s in SEITEN: w.teil(dorn((s * .007, .397, .066), (s * .007, .385, .068), .0030, '#fffaf0', '#fff0e0', (0, 0, 0), 5, 2, 'weiss'), 'Head')
    w.fokus((0, .42, .05), .07, 1.7)
    # Clips: Idle (hängt eingehüllt kopfüber), Fly, Strecken
    zu = lambda s: {f'Wing{s}': (0, s * -62, s * -46), f'Mitte{s}': (0, s * -96, s * 26), f'Spitze{s}': (0, s * 46, s * -128)}
    leer(w, 'Idle', 4.6); w.dazu('Idle', 'Root', lambda p: (0 * p, 0 * p, 180 + 2.5 * sin(p * TAU))); w.schieb('Idle', 'Root', lambda p: (.0 * p, .0 * p, 0 * p)); w.dehn('Idle', 'Body', lambda p: (1 + .03 * sin(p * TAU * 2), 1, 1 + .03 * sin(p * TAU * 2)))
    for s in SEITEN:
        for k, v in zu(s).items(): w.dazu('Idle', k, lambda p, v=v, s=s, k=k: tuple(v[i] * (1 - .30 * glocke(p, .62, .07) * (k[0] != 'S')) + 0 * p for i in range(3)))
        w.dehn('Idle', f'Eye{s}', lambda p: (1, np.clip(1 - .9 * (glocke(p, .15, .10) + glocke(p, .55, .012) + glocke(p, .90, .03)), .08, 1), 1)); w.dazu('Idle', f'Ear{s}', lambda p, s=s: (0 * p, 0 * p, s * 16 * glocke(p, .4 + .1 * s, .03)))
    w.dazu('Idle', 'Head', lambda p: (-8 + 0 * p, 30 * (glocke(p, .35, .08) - glocke(p, .72, .08)), 6 * sin(p * TAU)))
    for n, T, am in (('Fly', .52, 1.0), ('Strecken', 2.4, .0)):
        leer(w, n, T)
        if n == 'Fly':
            w.dazu(n, 'Body', lambda p: (32 + 6 * cos(p * TAU), 0 * p, 0 * p)); w.dazu(n, 'Head', lambda p: (-28 - 4 * cos(p * TAU), 0 * p, 0 * p)); w.schieb(n, 'Body', lambda p: (0 * p, -.030 * cos(p * TAU + .4), 0 * p))
            for s in SEITEN: w.dazu(n, f'Wing{s}', lambda p, s=s: (0 * p, s * 8 * sin(p * TAU), s * (8 + 48 * cos(p * TAU)))); w.dazu(n, f'Mitte{s}', lambda p, s=s: (0 * p, 0 * p, s * (-10 + 30 * cos(p * TAU - .9)))); w.dazu(n, f'Spitze{s}', lambda p, s=s: (0 * p, 0 * p, s * (-6 + 34 * cos(p * TAU - 1.5)))); w.dazu(n, f'F{s}', lambda p: (30 + 0 * p, 0 * p, 0 * p)); w.dazu(n, f'Ear{s}', lambda p: (-14 + 6 * sin(p * TAU), 0 * p, 0 * p))
        else:
            w.dazu(n, 'Root', lambda p: (0 * p, 0 * p, 180 + 0 * p)); f = lambda p: maske(p, .08, .30) * (1 - maske(p, .72, .95))
            for s in SEITEN:
                for k, v in zu(s).items(): w.dazu(n, k, lambda p, v=v: tuple(v[i] * (1 - f(p)) + 0 * p for i in range(3)))
                w.dazu(n, f'Wing{s}', lambda p, s=s: (0 * p, 0 * p, s * 14 * f(p) * sin(p * TAU * 4)))
            w.dazu(n, 'Kiefer', lambda p: (26 * glocke(p, .5, .12), 0 * p, 0 * p))
    return w


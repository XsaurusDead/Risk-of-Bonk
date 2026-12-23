"""Tiere des Höllenschlunds: Lavaschildkröte mit Vulkanpanzer, Phönixküken."""
from tierbau import *


@wesen('lavaschildkroete', 'Lavaschildkröte', 'Tier')
def lavaschildkroete():
    A, D, H, P_, G_ = '#7a5a64', '#33222c', '#c89a86', '#4a3844', '#ff8a2c'
    G = dict(hi=(.26, -.24), br=(.27, .10), ha=(.27, .38), ko=(.40, .58), ki=(.35, .62), auge=(.092, .435, .640), schw=[(.18, -.52), (.12, -.68)], v=((.28, .22, .32), (.40, .16, .38), (.42, .04, .42)), h=((.28, .20, -.32), (.40, .16, -.34), (.42, .04, -.38)), box=[[-.62, 0, -.8], [.62, .95, .85]])
    w = vierbein('lavaschildkroete', 'Lavaschildkröte', .85, G, (8000, 2500), weich=.05, tex=1024); g = w.g('leib', 'schuppen', amp=.9)
    g.kette(['Hinten', 'Body'], [(0, .24, -.28, .20), (0, .25, 0, .25), (0, .25, .26, .20)], A, k=.05, sy=.75); g.kette(['Body', 'Neck', 'Head'], [(0, .27, .34, .115), (0, .34, .48, .098), (0, .40, .57, .105)], H, k=.04); g.ei('Head', (0, .425, .625), (.112, .092, .118), H, None, .03); g.kette('Head', [(0, .405, .70, .070), (0, .392, .755, .044)], H, k=.025); g.kette('Kiefer', [(0, .355, .64, .062), (0, .352, .725, .034)], H, k=.02, sy=.6); g.kette(['Tail0', 'Tail1'], [(0, .20, -.46, .065), (0, .14, -.62, .036), (0, .10, -.74, .010)], A, k=.03)
    for s in SEITEN:
        for k in 'VH':
            p, q, f = G[k.lower()]; g.kette([f'{k}{s}', f'{k}K{s}'], [(s * p[0], p[1], p[2], .105), (s * q[0], q[1], q[2], .092), (s * f[0], .065, f[2], .085)], A, k=.04); g.ei(f'{k}F{s}', (s * f[0], .040, f[2] + .02), (.092, .042, .098), A, None, .03)
            for i in (-1, 0, 1): w.teil(dorn((s * f[0] + i * .045, .035, f[2] + .092), (s * f[0] + i * .052, .010, f[2] + .150), .020, D, H, (0, .25, 0), 8, 3, 'weiss'), f'{k}F{s}')
    def malen(P, C, N, g):
        x, y, z = P.T; q = S3.zellen(P, 13, 4); n = S3.nz(P, 9, 6, 3); C = misch(C, D, .70 * maske(q[:, 1] - q[:, 0], .10, .02)); C = misch(C, '#a87c78', .4 * maske(n, .1, .7)); C = misch(C, '#e87838', .55 * maske(q[:, 1] - q[:, 0], .035, .0) * maske(y, .20, .08))
        for s in SEITEN: C = misch(C, '#2a1a1c', .85 * maske(np.linalg.norm(P - [s * .020, .405, .797], axis=1), .012, .006))
        return misch(C, D, .8 * maske(np.abs(y - .372), .006, .002) * maske(z, .67, .70))
    g.malen.append(malen); augen(w, g, (.0900, .440, .665), .0320, (.80, .16, .56), '#ffb030', H, .94, -5, pup=.60, gross=1.35)
    # Panzer: Kuppel aus Platten, dazwischen Glut, oben ein kleiner Vulkan
    s_ = w.g('panzer', 'stein', amp=1.0, dichte=(1.0, 1.0)) if False else w.g('panzer', 'stein', amp=1.0)
    s_.ei('Body', (0, .30, -.02), (.42, .30, .50), P_); s_.kette('Body', [(0, .52, -.04, .20), (0, .68, -.05, .125), (0, .76, -.05, .100)], P_, k=.09)
    for i in range(18): a = i * TAU / 18; s_.ei('Body', (np.cos(a) * .42, .235, -.02 + np.sin(a) * .50), (.085, .050, .085), D, None, .03)
    def mp(P, C, N, g): q = S3.zellen(P, 5.2, 9); d = q[:, 1] - q[:, 0]; n = S3.nz(P, 12, 6, 3); C = misch(C, '#7a5c66', .7 * maske(d, .20, .5)); C = misch(C, '#2a1c24', .8 * maske(d, .16, .06)); C = misch(C, G_, .95 * maske(d + .05 * n, .075, .02) * maske(P[:, 1], .26, .32)); C = misch(C, '#ffd860', .9 * maske(d + .05 * n, .03, .0) * maske(P[:, 1], .28, .36)); return misch(C, '#ffb040', maske(np.linalg.norm(P - [0, .86, -.05], axis=1), .085, .05))
    s_.malen.append(mp)
    if hasattr(s_, 'glut'): pass
    w.teil(kugelteil((0, .845, -.05), (.078, .022, .078), '#ffc040', 18, 'weiss'), 'Body')
    for i in range(7): a = i * 2.4; r = .035 + .006 * i; w.teil(kugelteil((np.cos(a) * r, .862, -.05 + np.sin(a) * r), .014 + .004 * (i % 3), ['#ffe890', '#ff8a30'][i % 2], 9, 'weiss'), 'Body')
    for i, (x, y, z, h) in enumerate(((.26, .50, .16, .15), (-.30, .46, .06, .17), (.24, .52, -.26, .14), (-.20, .54, -.28, .16), (-.16, .56, .22, .11), (.36, .38, -.06, .12), (-.36, .36, -.20, .11), (.10, .52, .30, .10))): d = norm(V3(x, .22, z)); p = V3(x, y, z); w.teil(dorn(p - d * .05, p + d * h, .034, '#5a2430', '#ffb050', (0, .1, 0), 6, 3, 'weiss', .3), 'Body')
    for i, (x, z) in enumerate(((.33, .24), (-.30, .28), (-.38, -.10))):   # kleine Glutpilze
        y = .40 + .02 * i; w.teil(dorn((x, y, z), (x * 1.10, y + .085, z * 1.05), .014, '#f0d0b0', '#ffe8d0', (0, 0, 0), 7, 3, 'weiss', .2), 'Body'); w.teil(kugelteil((x * 1.10, y + .085, z * 1.05), (.042, .026, .042), '#ff6a30', 13, 'weiss'), 'Body')
    w.fokus((0, .42, .66), .15, 1.5)
    vier_leben(w, 6.0, .010, 26, 5, 14, 2, 0, (30, 8), 7, dict(T=2.4, schritt=.10, hub=.045, art='kriech', stand=.70, fuss=8, wipp=.014, seit=3, nick=3), dict(T=1.2, schritt=.14, hub=.06, art='kriech', stand=.62, fuss=10, wipp=.02, seit=5))
    ein = {'Neck': (12, 0, 0), 'Neck.pos': (0, -.03, -.20), 'Head': (8, 0, 0), 'Head.pos': (0, -.03, -.06), 'Tail0': (30, 0, 0), 'Body': (0, 0, 0)}; nu_ = {k: (0, 0, 0) for k in ein}
    posen(w, 'Verstecken', 5.0, [(0, nu_), (.4, ein), (1.6, ein), (2.2, {**ein, 'Neck.pos': (0, -.02, -.13), 'Head': (4, 0, 0)}), (2.6, {**ein, 'Neck.pos': (0, -.02, -.13), 'Head': (0, 24, 0)}), (3.2, {**ein, 'Neck.pos': (0, -.02, -.13), 'Head': (0, -24, 0)}), (4.2, nu_), (5.0, nu_)]); return w


@wesen('phoenixkueken', 'Phönixküken', 'Tier')
def phoenixkueken():
    A, D, H, F, B = '#ff7a24', '#c02c14', '#ffd45a', '#ffb030', '#f0a030'
    G = dict(br=(.175, -.010), ha=(.225, .040), ko=(.290, .055), ki=(.270, .085), schw=(.175, -.120), auge=(.046, .318, .120), fl=((.085, .215, .010), (.105, .175, -.060)), b=((.042, .110, 0), (.045, .060, -.015), (.045, .012, .005)), pol=(0, 0, -1))
    w = zweibein('phoenixkueken', 'Phönixküken', .42, G, (6000, 1900), weich=.03); g = w.g('leib', 'federn', amp=.7)
    g.ei('Body', (0, .175, -.010), (.098, .098, .105), A); g.ei('Body', (0, .160, .040), (.080, .080, .066), H, None, .04); g.ei('Head', (0, .300, .055), (.082, .078, .080), A, None, .035); g.kette('Tail', [(0, .185, -.095, .042), (0, .205, -.140, .020)], A, k=.02)
    for s in SEITEN:
        g.ei(f'Wing{s}', (s * .094, .180, -.012), (.018, .052, .062), D, (0, 0, s * 8), .012); g.ei('Head', (s * .046, .280, .098), (.030, .026, .026), H, None, .02); g.kette([f'B{s}', f'K{s}'], [(s * .042, .110, 0, .024), (s * .044, .060, -.012, .013), (s * .045, .018, 0, .010)], [A, B], k=.010); f = w.P[f'F{s}']
        for a, l in ((-.6, .044), (0, .054), (.6, .044), (np.pi, .026)): d = V3(np.sin(a), 0, np.cos(a)); q = V3(f[0], .010, f[2]); g.kette(f'F{s}', [(*(q + V3(0, .004, 0)), .0085), (*(q + d * l), .0050)], B, k=.004)
    def malen(P, C, N, g): x, y, z = P.T; n = S3.nz(P, 26, 6, 3); C = misch(C, D, .5 * maske(N[:, 1] + .4 * n, .45, 1) * maske(z, .05, -.02)); C = misch(C, H, .4 * maske(n, .25, .8)); return misch(C, '#fff0a0', .5 * maske(z, .07, .10) * maske(y, .22, .19))
    g.malen.append(malen); augen(w, g, (.0440, .312, .1180), .0205, (.50, .10, .86), '#b83a10', None, .96, -5, pup=.66, gross=1.35)
    w.teil(dorn((0, .294, .125), (0, .278, .178), .0175, '#ffc850', B, (0, .20, 0), 10, 5, 'weiss', .22), 'Head'); w.teil(dorn((0, .278, .122), (0, .264, .160), .0130, B, '#e08a20', (0, -.10, 0), 9, 4, 'weiss', .25), 'Kiefer')
    # Feuerschopf, Schwanzflammen, Flaum
    for i in range(9): t = (i - 4) / 4; w.teil(blatt3((t * .030, .368 - .010 * abs(t), .052 - .010 * (i % 2)), (t * .55, 1, -.35 - .15 * (i % 2)), (0, .3, 1), .105 - .035 * abs(t), .030, D, ['#ffe070', '#ffb030'][i % 2], 'spitz', 6, .15, -.25, .04, 'weiss'), 'Head')
    for i in range(9): t = (i - 4) / 4; w.teil(blatt3((t * .022, .205, -.130), (t * .60, .75 - .3 * abs(t), -1), (0, 1, .6), .150 - .04 * abs(t), .036, D, ['#ffd050', '#ff9a28'][i % 2], 'spitz', 6, .12, -.22, .04, 'weiss'), 'Tail')
    for s in SEITEN:
        for j, (n, y, z, l) in enumerate(((5, .205, .015, .060), (5, .175, -.010, .068), (4, .148, -.030, .062))): u = np.linspace(-1, 1, n); gefieder(w, g, np.stack([0 * u + s * .115, y + 0 * u, z + u * .030], 1), (s * .15, -.55, -.8), l, .030, [(D, F), (A, H)], f'Wing{s}' if j < 1 else f'Spitze{s}', .14, tief=.03)
    w.fokus((0, .30, .11), .10, 1.6)
    zwei_leben(w, 3.2, .024, 26, (52, 22), dict(T=.52, schritt=.052, hub=.034, stand=.56, fuss=24, wipp=.07, roll=7), dict(T=.30, schritt=.085, hub=.050, stand=.46, wipp=.11, roll=4, fl=62, vor=12), fluegel=7, schwanz=12)
    f_ = lambda q, y=0, h=0: {'Wing1': (0, -20, q), 'Wing-1': (0, 20, -q), 'Spitze1': (0, 0, q * .5), 'Spitze-1': (0, 0, -q * .5), 'Root.pos': (0, y, 0), 'Head': (-h, 0, 0)}; L = [(0, f_(0))]
    for i in range(8): L += [(.25 + i * .22, f_(88, .02 + .055 * (i % 2 == 0), 14)), (.36 + i * .22, f_(12, .05, 18))]
    posen(w, 'Flattern', 2.8, L + [(2.8, f_(0))]); return w

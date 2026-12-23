"""Tiere des Frostschlosses: Pinguin, Pinguinküken, Robbe, Mammutkalb, Schneehase, Schneeeule."""
from tierbau import *
from lw_hase import hase_bauen
from lw_eule import eule_bauen


@wesen('schneehase', 'Schneehase', 'Tier')
def schneehase(): return hase_bauen('schneehase', 'Schneehase', ('#f0f4fc', '#a8b8d4', '#ffffff', '#fdfdff'), '#5a86c8')


@wesen('schneeeule', 'Schneeeule', 'Tier')
def schneeeule(): return eule_bauen('schneeeule', 'Schneeeule', ('#eef2fa', '#ffffff', '#8a9ab8', '#ffffff', '#fbfdff'), '#ffc828')


def pinguin_bauen(name, de, s_, kind):
    k_ = 1.16 if kind else 1.0; q = lambda x, y, z: (x * s_, y * s_, z * s_); D, D2, W, Y, O = ('#7c8aa4', '#a8b4ca', '#f0f4fa', '#e8ecf4', '#8a8088') if kind else ('#26304e', '#46588c', '#ffffff', '#ffc838', '#ff9a3c')
    ky = lambda y: .70 + (y - .70) * k_   # Kopf des Kükens etwas größer
    G = dict(br=q(0, .34, -.01)[1:], ha=q(0, .59, .02)[1:], ko=q(0, .68, .03)[1:], ki=q(0, ky(.715), .115 * k_)[1:], schw=q(0, .13, -.14)[1:], auge=q(.066 * k_, ky(.752), .098 * k_), fl=(q(.150, .555, .0), q(.200, .36, -.01)), b=(q(.075, .17, .02), q(.080, .10, .045), q(.080, .025, .02)))
    w = zweibein(name, de, .85 * s_, G, (6500, 2000), weich=.03 * s_); g = w.g('leib', 'federn' if not kind else 'fell', amp=.55 if not kind else .8); e = lambda kn, p, r, c, dr=None, k=.05, **o: g.ei(kn, q(*p), tuple(np.array(r) * s_), c, dr, k * s_, **o); kt = lambda kn, L, c, k=.05, **o: g.kette(kn, [(*q(*p[:3]), p[3] * s_) for p in L], c, k=k * s_, **o)
    e('Body', (0, .355, -.010), (.178, .255, .160), D); e('Body', (0, .245, .000), (.180, .165, .165), D, k=.06); e('Body', (0, .320, .050), (.155, .240, .125), W, k=.03); kt(['Body', 'Neck', 'Head'], [(0, .56, .0, .115), (0, .64, .015, .098), (0, .70, .022, .092)], D)
    e('Head', (0, ky(.735), .028), (.102 * k_, .096 * k_, .104 * k_), D, k=.04); kt('Tail', [(0, .17, -.115, .055), (0, .085, -.185, .022)], D, sx=1.4)
    for s in SEITEN:
        kt([f'Wing{s}', f'Spitze{s}', f'Spitze{s}'], [(s * .158, .565, .000, .040), (s * .205, .400, -.008, .050), (s * .222, .245, -.020, .020)], [D, D], k=.025, sx=.42, sy=1.15); e(f'B{s}', (s * .080, .115, .020), (.062, .070, .066), W, k=.05); kt([f'K{s}', f'F{s}'], [(s * .080, .085, .030, .036), (s * .080, .040, .030, .030)], O, k=.02)
        for a, l in ((-.42, .088), (0, .102), (.42, .088)): kt(f'F{s}', [(s * .080, .026, .035, .030), (s * .080 + np.sin(a) * l, .018, .035 + np.cos(a) * l, .0165)], O, k=.018, sy=.72); w.teil(dorn(q(s * .080 + np.sin(a) * l, .022, .040 + np.cos(a) * l), q(s * .080 + np.sin(a) * l * 1.28, .008, .040 + np.cos(a) * l * 1.28), .0085 * s_, '#5a4a4a', '#2a2028', (0, .3, 0), 6, 2, 'weiss'), f'F{s}')
    def malen(P, C, N, g):
        x, y, z = (P / s_).T; n = S3.nz(P / s_, 14, 5, 3); vorn = maske(z + .012 * n + .15 * np.clip(.42 - np.abs(y - .34), -.2, .1), .040, .066); b = vorn * maske(y, .605, .575) * maske(np.abs(x), .150, .128); C = misch(misch(C, D, 1 - b), W, b); C = misch(C, D2, .45 * maske(N[:, 1] * .4 - N[:, 2] + .3 * n, .4, 1.1) * (1 - b)); C = misch(C, O, 1.0 * maske(y, .070, .052))
        if kind: C = misch(C, W, .96 * maske(np.linalg.norm(((P / s_) - [0, ky(.735), .115]) * [.72, 1, 1], axis=1), .088, .072)); return misch(C, D, .9 * maske(y, ky(.775), ky(.785)) * maske(np.abs(x), .060, .030))
        C = misch(C, Y, .85 * b * maske(y, .47, .58))
        for s in SEITEN: d = np.linalg.norm((P / s_ - [s * .092, .720, .015]) * [1, .68, .9], axis=1); C = misch(C, Y, .96 * maske(d, .050, .038)); C = misch(C, O, .7 * maske(d, .022, .008)); C = misch(C, '#7c94cc', .75 * maske(np.linalg.norm(P / s_ - [s * .066, .752, .094], axis=1), .040, .026))
        return C
    g.malen.append(malen); augen(w, g, q(.0660 * k_, ky(.752), .0955 * k_), (.0240 if kind else .0200) * s_, (.56, .06, .82), '#3a4a78' if kind else '#8a5a2c', W if kind else D, .90, -7, pup=.74, gross=1.25)
    r0 = .024 * s_; w.teil(dorn(q(0, ky(.728), .118 * k_), q(0, ky(.708), (.178 if kind else .222) * k_), r0, '#3a3a50', O if not kind else '#5a5468', (0, .16, 0), 10, 5, 'weiss', .8), 'Head'); w.teil(dorn(q(0, ky(.710), .114 * k_), q(0, ky(.698), (.166 if kind else .200) * k_), r0 * .66, O, '#3a3a50', (0, -.06, 0), 8, 4, 'weiss', .8), 'Kiefer')
    from wteile import zotteln
    if kind:
        r = np.random.default_rng(4); P = np.array([(np.sin(a) * .17, y, np.cos(a) * .15) for i, a in enumerate(np.arange(46) * 2.4) for y in [.14 + .44 * (i / 46)]]) * s_; zotteln(w, g, P, (0, -.6, 0), .060 * s_, .026 * s_, D2, (D2, W), 'Body', .75)
        zotteln(w, g, np.array([(x, ky(.83), .0) for x in np.linspace(-.05, .05, 6)]) * s_, (0, 1, -.35), .055 * s_, .018 * s_, D, (D, D2), 'Head', .8)
    else:
        for i, x in enumerate(np.linspace(-1, 1, 7)): w.teil(blatt3(q(x * .030, .110, -.165), (x * .4, -.55, -1), (0, 1, -.3), .085 * s_, .030 * s_, D, D2, 'oval', 4, .1, .1, .05, 'weiss'), 'Tail')
    w.fokus(q(0, ky(.74), .09), .11 * s_, 1.6)
    zwei_leben(w, 4.2, .022, 26, (30, 34), dict(T=.92, schritt=.075 * s_, hub=.040 * s_, stand=.62, fuss=16, wipp=.045, nick=3), dict(T=.50, schritt=.110 * s_, hub=.055 * s_, stand=.52, wipp=.07, nick=4, fl=30, vor=9), watschel=9, fluegel=7, ruck=False, schwanz=7)
    au = {'Wing1': (0, 0, 62), 'Wing-1': (0, 0, -62), 'Spitze1': (0, 0, 20), 'Spitze-1': (0, 0, -20), 'Head': (-24, 0, 0), 'Neck': (-8, 0, 0)}; ab = {**au, 'Wing1': (0, 0, 24), 'Wing-1': (0, 0, -24)}; nu_ = {k: (0, 0, 0) for k in (*au, 'Body')}; h = .13 * s_
    B_ = w.beine; w.beine = {}; posen(w, 'Freude', 2.4, [(0, {**nu_, 'Body.pos': (0, 0, 0)}), (.30, {**ab, 'Body.pos': (0, -.012 * s_, 0)}), (.48, {**au, 'Body.pos': (0, h, 0)}), (.68, {**ab, 'Body.pos': (0, 0, 0)}), (.88, {**au, 'Body.pos': (0, h, 0)}), (1.08, {**ab, 'Body.pos': (0, 0, 0)}), (1.35, {**au, 'Head': (-20, 0, 18), 'Body.pos': (0, 0, 0)}), (1.65, {**ab, 'Head': (-20, 0, -18), 'Body.pos': (0, 0, 0)}), (2.4, {**nu_, 'Body.pos': (0, 0, 0)})]); w.beine = B_
    return w


@wesen('pinguin', 'Kaiserpinguin', 'Tier')
def pinguin(): return pinguin_bauen('pinguin', 'Kaiserpinguin', 1.15, False)


@wesen('pinguinkueken', 'Pinguinküken', 'Tier')
def pinguinkueken(): return pinguin_bauen('pinguinkueken', 'Pinguinküken', .62, True)


@wesen('robbe', 'Robbe', 'Tier')
def robbe():
    A, D, H, W = '#a4b0c6', '#5c6884', '#d8e0ee', '#ffffff'
    G = dict(hi=(.200, -.260), br=(.235, .060), ha=(.330, .285), ko=(.440, .390), ki=(.410, .470), auge=(.078, .490, .478), schw=[(.150, -.480), (.095, -.680)], v=((.165, .200, .200), (.225, .110, .230), (.290, .030, .250)), h=((.06, .15, -.24), (.06, .09, -.21), (.06, .03, -.24)), box=[[-.5, 0, -1.1], [.5, .75, .75]])
    w = vierbein('robbe', 'Robbe', 1.3, G, (7000, 2100), weich=.05); g = w.g('leib', 'fell', amp=.35)
    g.kette(['Tail1', 'Tail0', 'Hinten', 'Body', 'Body', 'Neck', 'Head'], [(0, .085, -.760, .055), (0, .120, -.560, .110), (0, .185, -.280, .180), (0, .225, .000, .218), (0, .265, .200, .195), (0, .345, .320, .150), (0, .420, .390, .125)], A, k=.06, sy=.94)
    g.ei('Head', (0, .455, .420), (.128, .118, .130), A, (8, 0, 0), .04); g.ei('Head', (0, .420, .520), (.066, .050, .060), H, None, .03); g.kette('Kiefer', [(0, .390, .470, .050), (0, .384, .535, .034)], H, k=.02)
    for s in SEITEN:
        g.ei('Head', (s * .034, .412, .556), (.040, .034, .036), W, None, .016)
        g.kette([f'V{s}', f'VK{s}', f'VF{s}'], [(s * .150, .200, .200, .070), (s * .230, .105, .225, .050), (s * .310, .030, .215, .030)], A, k=.035, sx=1.5, sy=.6, seite=(0, 0, 1)); g.kette(f'VF{s}', [(s * .275, .034, .245, .040), (s * .385, .024, .170, .022)], D, k=.03, sx=1.6, sy=.55, seite=(0, 0, 1))
        g.kette('Tail1', [(s * .020, .075, -.780, .040), (s * .085, .055, -.900, .042), (s * .145, .045, -1.000, .016)], D, k=.025, sx=1.25, sy=.45, seite=(1, 0, 0))
        for i in range(4): w.teil(dorn((s * (.345 + .013 * i), .030, .215 - .022 * i), (s * (.375 + .013 * i), .018, .205 - .030 * i), .0075, '#4a5068', '#1e2030', (0, .1, 0), 6, 2, 'weiss'), f'VF{s}')
        for i in range(5): w.teil(rohr(np.array([(s * (.036 + .006 * (i % 2)), .418 - .009 * i, .584 - .003 * i), (s * .100, .424 - .020 * i, .600 - .010 * i), (s * .150, .408 - .028 * i, .575 - .014 * i)]), lambda k: .0022 * (1.15 - k), 4 / S.q, 'weiss', '#fffaf0'), 'Head')
    def malen(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 7, 5, 3); q = S3.zellen(P, 11, 6); o = maske(N[:, 1] + .3 * n, -.15, .55); C = misch(C, H, .8 * (1 - o) * maske(z, -.8, -.5)); C = misch(C, D, .72 * maske(q[:, 0] + .10 * n, .30, .20) * o * maske(np.linalg.norm(P - [0, .43, .53], axis=1), .10, .16)); C = misch(C, D, .35 * o * maske(np.abs(x), .10, .02) * maske(z, .36, .2))
        for s in SEITEN: d = np.linalg.norm(P - [s * .078, .486, .480], axis=1); C = misch(C, D, .55 * maske(d, .058, .040)); C = misch(C, W, .85 * maske(np.linalg.norm(P - [s * .056, .540, .455], axis=1), .024, .015))
        q2 = np.stack([np.sin(x * 190), np.sin(y * 190)], 1); return misch(C, D, .55 * maske(q2.prod(1), .55, .85) * maske(np.linalg.norm(P - [0, .408, .575], axis=1), .055, .045))
    g.malen.append(malen); w.teil(kugelteil((0, .446, .576), (.024, .017, .016), '#1c1824', 12), 'Head'); augen(w, g, (.0800, .488, .484), .0290, (.60, .10, .80), '#33241c', D, .92, -6, pup=.90, gross=1.34, platt=.8)
    w.fokus((0, .44, .50), .14, 1.6)
    vier_leben(w, 4.6, .024, 26, 10, 12, 2, 0, (26, -14), 12, dict(T=1.1, schritt=.13, hub=.035, art='hopp', stand=.52, fuss=0, wipp=.05, kipp=9), dict(T=.62, schritt=.20, hub=.06, art='galopp', stand=.44, fuss=0, wipp=.09, kipp=13))
    hoch = {'Hinten': (-10, 0, 0), 'Body': (-20, 0, 0), 'Neck': (-14, 0, 0), 'Head': (8, 0, 0), 'V1': (0, 0, 46), 'V-1': (0, 0, -46), 'Tail0': (-14, 0, 0), 'Tail1': (-26, 0, 0), 'Kiefer': (12, 0, 0)}; zu = {**hoch, 'V1': (0, 0, -10), 'V-1': (0, 0, 10), 'VK1': (0, 0, -40), 'VK-1': (0, 0, 40)}; nu_ = {k: (0, 0, 0) for k in zu}; B_ = w.beine; w.beine = {}
    posen(w, 'Klatschen', 3.0, [(0, nu_), (.5, hoch), (.75, zu), (.95, hoch), (1.15, zu), (1.35, hoch), (1.55, zu), (1.75, {**hoch, 'Head': (-14, 0, 14)}), (2.2, {**hoch, 'Head': (-14, 0, -14)}), (3.0, nu_)]); w.beine = B_; return w


@wesen('mammut', 'Mammutkalb', 'Tier')
def mammut():
    A, D, H, S_ = '#a8703f', '#6a4028', '#e0ac70', '#b8907c'; r = np.random.default_rng(5)
    G = dict(hi=(1.02, -.42), br=(1.10, .10), ha=(1.30, .46), ko=(1.44, .72), ki=(1.13, .90), auge=(.225, 1.40, .985), ohr=(.270, 1.52, .72), ohr2=(.42, 1.36, .66), schw=[(1.06, -.80), (.84, -.90)], ruessel=[(1.24, 1.08), (.98, 1.22), (.70, 1.27), (.44, 1.25), (.24, 1.32)], v=((.24, .90, .36), (.25, .50, .37), (.25, .10, .37)), h=((.24, .88, -.46), (.25, .50, -.42), (.25, .10, -.48)), box=[[-1, 0, -1.3], [1, 2.2, 1.8]])
    w = vierbein('mammut', 'Mammutkalb', 2.0, G, (9500, 2900), weich=.09, tex=1024); g = w.g('leib', 'fell', amp=1.1)
    g.kette(['Hinten', 'Hinten', 'Body', 'Body'], [(0, 1.00, -.56, .36), (0, 1.08, -.30, .44), (0, 1.14, .05, .47), (0, 1.22, .34, .42)], A, k=.12); g.ei('Body', (0, 1.52, .22), (.24, .20, .30), A, None, .14); g.kette(['Body', 'Neck', 'Head'], [(0, 1.26, .40, .34), (0, 1.36, .58, .32)], A, k=.10)
    g.ei('Head', (0, 1.44, .80), (.300, .330, .290), A, (-8, 0, 0), .06); g.ei('Head', (0, 1.72, .76), (.190, .170, .180), A, None, .08); g.kette(['Head', 'Nase0', 'Nase1', 'Nase2', 'Nase3', 'Nase4', 'Nase4'], [(0, 1.34, .98, .175), (0, 1.22, 1.10, .135), (0, .98, 1.22, .108), (0, .70, 1.27, .088), (0, .44, 1.25, .074), (0, .26, 1.31, .064), (0, .20, 1.40, .056)], [A, A, A, S_, S_, S_], k=.05); g.ei('Nase4', (0, .195, 1.425), (.030, .030, .040), '#5a3a34', None, .012, op=1); g.kette('Kiefer', [(0, 1.14, .88, .130), (0, 1.06, .99, .070)], A, k=.05)
    for s in SEITEN:
        g.ei('Head', (s * .135, 1.24, 1.00), (.090, .085, .110), A, None, .05); g.kette([f'Ear{s}', f'Ear2{s}'], [(s * .27, 1.56, .74, .085), (s * .42, 1.42, .69, .125), (s * .50, 1.24, .66, .060)], A, k=.03, sx=1.1, sy=.30, seite=(0, 0, 1)); g.kette([f'Ear{s}', f'Ear2{s}'], [(s * .32, 1.52, .785, .035), (s * .43, 1.40, .740, .080), (s * .48, 1.27, .700, .030)], '#e0a088', k=.01, sx=1.1, sy=.30, seite=(0, 0, 1), op=1)
        for k, (hx, hy, hz) in (('V', G['v'][0]), ('H', G['h'][0])):
            a, b_ = G[k.lower()][1], G[k.lower()][2]; g.kette([f'{k}{s}', f'{k}K{s}', f'{k}K{s}'], [(s * (hx + .02), hy - .02, hz, .235), (s * a[0], a[1], a[2], .170), (s * b_[0], .20, b_[2], .150), (s * b_[0], .10, b_[2] + .02, .165)], A, k=.07); g.ei(f'{k}F{s}', (s * b_[0], .075, b_[2] + .035), (.185, .080, .195), A, None, .04)
            for i in (-1, 0, 1): w.teil(kugelteil((s * b_[0] + i * .082, .050, b_[2] + .195 - .030 * abs(i)), (.042, .044, .030), '#f0dcc0', 11), f'{k}F{s}')
    g.kette(['Tail0', 'Tail1'], [(0, 1.08, -.84, .065), (0, .94, -.92, .040), (0, .78, -.92, .030)], A, k=.03)
    def malen(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 3.2, 5, 4); f = S3.nz(P * [1, .28, 1], 16, 6, 3); C = misch(C, D, .55 * maske(y + .12 * n, .75, .40)); C = misch(C, H, .55 * maske(y + .10 * n, 1.42, 1.72) * maske(N[:, 1], 0, .7)); C = misch(C, D, .40 * maske(f, .05, .5)); C = misch(C, H, .28 * maske(-f, .1, .5)); nase = maske(z, 1.10, 1.22); C = misch(C, S_, .8 * nase * maske(y, .95, .75)); C = misch(C, '#8a6050', .6 * nase * maske(np.abs(sin(y * 62)), .30, .08))
        for s in SEITEN: C = misch(C, D, .5 * maske(np.linalg.norm(P - [s * .235, 1.40, .97], axis=1), .11, .07))
        return C
    g.malen.append(malen); augen(w, g, (.2350, 1.400, .965), .0520, (.86, .04, .50), '#7a4a24', D, .80, 6, pup=.78, gross=1.28)
    for s in SEITEN:
        T = spline(np.array([(s * .150, 1.17, 1.05), (s * .235, .96, 1.24), (s * .310, .86, 1.52), (s * .285, .96, 1.76), (s * .190, 1.14, 1.84)]), 5); m = rohr(T, lambda t: .058 * (1 - t) ** .55 + .006, 12 / S.q, 'weiss', '#fff4dc'); w.teil(m, 'Head'); w.teil(reif((s * .162, 1.140, 1.078), norm(V3(s * .085, -.21, .19)), .066, .040, .012, '#e0ac70', 14), 'Head')
    B = lambda n, y, rx, rz, z0, a0=0, a1=TAU: np.stack([np.sin(np.linspace(a0, a1, n, endpoint=a1 - a0 < 6)) * rx, np.full(n, y), np.cos(np.linspace(a0, a1, n, endpoint=a1 - a0 < 6)) * rz + z0], 1)
    from wteile import zotteln
    for n, y, rx, rz, z0, l, c in ((30, .84, .44, .72, -.05, .34, (D, A)), (30, .98, .46, .76, -.05, .34, (A, H)), (26, 1.16, .47, .74, -.05, .32, (A, H))): zotteln(w, g, B(n, y, rx, rz, z0), (0, -1, 0), l, .105, c[0], c, lambda q: 'Hinten' if q[2] < -.15 else 'Body', .30)
    zotteln(w, g, B(11, 1.80, .13, .13, .80, -1.9, 1.9), (0, -.25, 1), .32, .085, D, (A, H), 'Head', .55); zotteln(w, g, B(8, 1.86, .08, .08, .76), (0, .5, .5), .24, .07, A, (A, H), 'Head', .9); zotteln(w, g, [(0, .80, -.92), (.02, .82, -.93), (-.02, .82, -.93), (0, .84, -.95)], (0, -1, -.1), .26, .06, D, (D, A), 'Tail1', .3)
    for s in SEITEN:
        for k in 'VH': b_ = G[k.lower()][2]; zotteln(w, g, B(9, .34, .16, .16, b_[2]) + V3(s * b_[0], 0, 0), (0, -1, 0), .20, .085, D, (D, A), f'{k}K{s}', .35)
        zotteln(w, g, [(s * .10, 1.10, .95), (s * .05, 1.05, .98), (s * .15, 1.14, .90)], (0, -1, 0), .20, .07, A, (A, H), 'Kiefer', .3)
    w.fokus((0, 1.38, .98), .34, 1.5)
    vier_leben(w, 5.2, .014, 14, 6, 26, 3, 20, (16, 10), 6, dict(T=1.5, schritt=.34, hub=.13, art='schritt', stand=.66, fuss=10, wipp=.022, nick=4), dict(T=.80, schritt=.52, hub=.20, art='trab', stand=.52, fuss=14, wipp=.045, nick=5))
    R = [-34, -44, -46, -44, -36]; hoch = {'Body': (-5, 0, 0), 'Neck': (-10, 0, 0), 'Head': (-12, 0, 0), 'Kiefer': (14, 0, 0), 'Ear1': (0, -26, 0), 'Ear-1': (0, 26, 0), **{f'Nase{i}': (R[i], 0, 0) for i in range(5)}}; nu_ = {k: (0, 0, 0) for k in hoch}
    posen(w, 'Troeten', 3.6, [(0, nu_), (.35, {**nu_, 'Nase0': (12, 0, 0), 'Nase1': (14, 0, 0), 'Head': (6, 0, 0)}), (.95, hoch), (1.3, {**hoch, 'Head': (-16, 5, 0), 'Ear1': (0, 14, 0), 'Ear-1': (0, -14, 0)}), (1.7, {**hoch, 'Head': (-14, -5, 0)}), (2.1, {**hoch, 'Ear1': (0, 14, 0), 'Ear-1': (0, -14, 0)}), (3.6, nu_)]); return w

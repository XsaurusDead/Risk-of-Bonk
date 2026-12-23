"""Neue Bauten und Kleinode des Frostschlosses: Iglu, Schneemann, Blockhütte, Schmucktanne, Schneeburg, Eisschwan, Totempfahl, Schneeglöckchen, Nordlichtbaum."""
from lwbau import *
from grund import leihen
F_ = leihen('frost'); LG = leihen('m_lager'); from frost import SCHNEE, CYAN, NADELN
HOLZ, HOLZ_D, HOLZ_H, GOLD_ = F_.HOLZ, F_.HOLZ_D, F_.HOLZ_H, F_.GOLD
ROT, BLAU, CREME = '#e0465a', '#4a86d8', '#fff2dc'


def haufen(rx, h, rz=None, seed=1, c='#f4f9ff', n=(40, 24, 12)):
    """Flacher Schneehügel mit weichem Rand, Mitte bei (0, 0, 0)."""
    rz = rz or rx; g = np.random.default_rng(seed); p = g.uniform(0, TAU, 4); q = int(je(voll=n[0], pc=n[1], q=n[2], pcf=8, qf=7))
    def fn(u, v): w = u * TAU; r = v * (1 + .10 * np.sin(3 * w + p[0]) + .06 * np.sin(5 * w + p[1])); return np.stack([np.cos(w) * r * rx, h * (1 - v ** 1.8) * (1 + .12 * np.sin(2 * w + p[2]) * v + .06 * np.sin(5 * w + 6 * v)) - .03, -np.sin(w) * r * rz], -1)
    m = flaeche(fn, q / qn(), max(3, q * .3) / qn(), 'schnee', c, minu=q if fern() else 8, minv=3, beid=False); fn_ = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]])
    if fn_[:, 1].sum() < 0: m.F = m.F[:, ::-1]
    m.N = np.where(m.N[:, 1:2] < 0, -m.N, m.N); return m


def schneeball(r, seed=1, sy=.92, c='#f6faff'):
    n = n_(44, 24, 14); m = kugel(r, n, 'schnee', c, sy=sy); p = rauschen(m.P, 2.4 / r, seed, 3); m.P = m.P * (1 + .035 * p)[:, None]; return faerbe(m, lambda P, N: np.stack([.80 + .20 * np.clip(P[:, 1] / r + .9, 0, 1)] * 3, 1) * [1, 1, 1] + np.clip(-P[:, 1] / r, 0, 1)[:, None] * [-.05, 0, .10])


@modell('Iglu', 'Iglu mit Licht', 'Bauten', stufen=2, ao=.7, note='Eisblöcke mit warmem Licht in den Fugen, Fellvorhang, Fischleine schaukelt')
def iglu(a):
    g = np.random.default_rng(2); R = 1.95; reihen = int(je(voll=8, pc=7, q=5, pcf=4, qf=3)); a += haufen(3.0, .16, 2.9, 3); BL = ['#e8f4ff', '#d4e8fa', '#f6fbff', '#c4def6']
    a += dreh([(np.cos(t) * (R - .12), np.sin(t) * (R - .12) * .92) for t in np.linspace(np.pi / 2, 0, 9)], n_(30, 20, 10), 'schnee', '#c8def4')
    for i in range(reihen):
        t0, t1 = np.pi / 2 * i / (reihen + .35), np.pi / 2 * (i + 1) / (reihen + .35); tm = (t0 + t1) / 2; rr = np.cos(tm) * R; z = max(5, int(je(voll=22, pc=20, q=13, pcf=9, qf=7) * np.cos(tm))); hh = R * (t1 - t0) * .92
        for k in range(z):
            w = (k + .5 * (i % 2)) * TAU / z + g.uniform(-.01, .01)
            if np.sin(tm) * R < .80 and abs(np.arctan2(np.sin(w - np.pi / 2), np.cos(w - np.pi / 2))) * rr < .62 - .22 * (z < 12): continue
            b = brocken((TAU * rr / z * .475, hh * .475, .15), 300 + i * 40 + k, je(voll=8, pc=6, q=8), 18, 4, .05, (.92, 1.05), .022, BL[int(g.integers(4))], stoff='schnee', nmin=2).r(-np.degrees(tm), 0, 0).t(0, np.sin(tm) * R * .94, rr - .10); a += b.r(0, 90 - np.degrees(w), 0)
    a += schneeball(.42, 5, .55).t(0, R * .92, 0)
    # Eingangstunnel mit Fellvorhang
    for j in range(int(je(voll=3, pc=3, q=2, pcf=1, qf=1))):
        for k in range(7): w = np.pi * (k + .5) / 7; a += brocken((.20, .15, .20 if S.art in ('voll', 'pc') else .30), 700 + j * 9 + k, je(voll=8, pc=6, q=8), 18, 4, .05, (.92, 1.05), .02, BL[(k + j) % 4], stoff='schnee', nmin=2).r(0, 0, np.degrees(w) - 90).t(np.cos(w) * .74, .02 + np.sin(w) * .98, 1.80 + .42 * j)
    a += platte(kreis2d(.66, n_(20, 14, 8), .88), .02, 0, 'weiss', '#ffb860').stoff('flamme').t(0, .02, 1.96) if nah() else M()
    a.tuch(flaeche(lambda u, v: np.stack([-.60 + .72 * u + .10 * v * u, .92 - .90 * v, 2.28 + .06 * np.sin(u * 13) * (.3 + v) + .10 * v], -1), n_(26, 14, 6) , n_(18, 9, 4), 'fell', '#c8a68c', dick=.03), .045, 3, (0, 0, 1), oben=.92)
    for x in (-1, 1): a += LG.stamm_((x * .84, -.1, 2.62), (x * .80, 1.0, 2.60), .06, seed=8 + x) if nah() else latte((x * .84, 0, 2.62), (x * .80, 1.0, 2.60), .1, .1, HOLZ)
    # Fischleine und Lampe
    if nah():
        a += LG.stamm_((1.70, -.1, 1.70), (1.76, 1.55, 1.68), .05, seed=11); a += LG.stamm_((2.65, -.1, .55), (2.60, 1.55, .58), .05, seed=12); a += rohr(spline([(1.76, 1.48, 1.68), (2.18, 1.34, 1.13), (2.60, 1.48, .58)], 5), .012, 5, 'seil', '#f4dcae')
        for i, t in enumerate((.22, .40, .58, .76)): p = a3([1.76, 1.48, 1.68]) * (1 - t) + a3([2.60, 1.48, .58]) * t - a3([0, .52 * t * (1 - t), 0]); a.teil(fisch(.17, ['#7ac0e8', '#f4a07a', '#9ad0c0', '#7ac0e8'][i]).r(0, 0, 90).r(0, 35, 0).t(p[0], p[1] - .20, p[2]), tuple(p), pendelt(9, 3, (.8, 0, -.6), ph=i * .23))
    a.teil(LG.eisenlampe(.13, .26).t(-1.05, 1.30, 2.62), (-1.05, 1.30, 2.62), pendelt(6, 3, (0, 0, 1))); a += rohr(spline([(-.80, .95, 2.60), (-.86, 1.38, 2.60), (-1.05, 1.42, 2.62), (-1.05, 1.30, 2.62)], 3), .022, 6, 'metall', LG.EI2, .6)
    LG.glitzer(a, [(np.cos(w) * 1.3, 1.65 + .2 * np.sin(w * 3), np.sin(w) * 1.2) for w in np.arange(5) * 1.26], .028, .08, 4); a += haufen(.62, .22, .5, 7).t(-1.75, 0, 1.55)


def fisch(l=.2, c='#7ac0e8'):
    n = n_(16, 9, 6); m = kugel(1, n, 'schnee' if 'schnee' in STREIFEN else 'weiss', c).s_(l * .20, l * .34, l * .95).r(0, 90, 0); y = m.P[:, 1] / (l * .34); misch_(m, '#f8fcff', np.clip(-y * 1.4, 0, .9)); f = platte(np.array([(0, 0), (.34, .30), (.26, 0), (.34, -.30)]) * l, l * .03, 0, 'weiss', c).t(-l * 1.22, 0, -l * .015).sx() ; m = m + platte(np.array([(0, 0), (-.34, .30), (-.26, 0), (-.34, -.30)]) * l, l * .03, 0, 'weiss', c).t(-l * .88, 0, -l * .015)
    m = m + platte(np.array([(-.3, 0), (.25, 0), (-.1, .26)]) * l, l * .03, 0, 'weiss', c).t(0, l * .28, -l * .015)
    for s in (-1, 1): m = m + kugel(l * .055, n_(8, 6, 5), 'weiss', '#1a1420').t(l * .62, l * .07, s * l * .12)
    return m


STREIFEN = __import__('stage').STREIFEN


@modell('Schneemann', 'Winkender Schneemann', 'Bauten', stufen=2, ao=.45, note='Winkt mit dem Astarm, Schal weht, Rotkehlchen wippt auf dem Hut')
def schneemann(a):
    a += haufen(1.05, .13, .95, 5); a += schneeball(.62, 1).t(0, .52, 0) + schneeball(.44, 2).t(.02, 1.32, 0); k = schneeball(.31, 3).t(0, 1.95, 0)
    for s in (-1, 1):
        k = k + kugel(.040, n_(14, 9, 6), 'weiss', '#1c1822').t(s * .105, 2.03, .275) + kugel(.011, n_(7, 5, 4), 'weiss', '#ffffff').t(s * .105 + .012, 2.045, .310); k = k + kugel(.055, n_(12, 8, 5), 'weiss', '#ffb0b8').s_(1, .7, .35).t(s * .185, 1.92, .238)
    for i in range(7): w = np.radians(205 + 130 * i / 6); k = k + kugel(.021, n_(9, 6, 4), 'weiss', '#1c1822').t(np.cos(w) * .165, 1.975 + np.sin(w) * .135, .285 - .03 * abs(i - 3) / 3) if not fern() else k
    k = k + rohr([(0, 1.95, .28), (.02, 1.945, .46), (.035, 1.955, .62)], lambda t: .050 * (1 - t) + .008, n_(12, 9, 6), 'weiss', '#ff8a2c')
    h = dreh([(0, .40), (.205, .40), (.215, .385), (.200, .06), (.200, .035)], n_(30, 20, 11), 'samt', '#34406c', hart=40) + dreh([(.19, .035), (.34, .02), (.35, 0), (.33, -.015), (0, -.012)], n_(30, 20, 11), 'samt', '#34406c', hart=40, laengs=False) + dreh([(.206, .055), (.212, .06), (.212, .125), (.206, .13)][::-1], n_(30, 20, 11), 'samt', ROT, hart=40, laengs=False)
    k = k + h.r(-7, 0, -10).t(-.03, 2.20, -.02); k = k + rohr([(np.cos(t) * .27, 2.215 + .04 * np.sin(t * 2), np.sin(t) * .26) for t in np.linspace(0, TAU, 15)], .032, 6, 'schnee', '#ffffff', geschlossen=True) if nah() else k
    a.teil(k, (0, 1.66, 0), pendelt(4.5, 2, (.25, 0, 1)))
    if nah(): a.teil(vogel_('#5a7ac0', '#ff9a50').r(0, 30, 0).t(-.10, 2.585, 0), (-.10, 2.58, 0), pendelt(11, 6, (1, 0, 0)))
    # Schal, Knöpfe, Arme
    a += rohr([(np.cos(t) * .335, 1.665 + .025 * np.sin(2 * t), np.sin(t) * .33) for t in np.linspace(0, TAU, int(je(voll=37, pc=21, q=11, pcf=8, qf=7)))], .075, n_(10, 8, 6), 'samt', ROT, geschlossen=True); st = lambda P: ((np.floor(P * 13) % 2) > 0)
    def tuch(u, v): return np.stack([.14 + .19 * (u - .5) + .10 * v, 1.62 - .62 * v, .34 + .12 * np.sin(v * 2.2) + .03 * np.sin(u * 5 + v * 7)], -1)
    t_ = flaeche(tuch, n_(8, 5, 3), n_(24, 13, 5), 'samt', ROT, dick=.028); t_.C = np.where(st(t_.P[:, 1])[:, None], lin(CREME), t_.C); a.tuch(t_, .07, 4, (0, 0, 1), oben=1.62)
    a += sum((kugel(.042, n_(12, 8, 5), 'weiss', '#1c1822').s_(1, 1, .6).t(.02, y, z) for y, z in ((1.50, .405), (1.32, .440), (1.13, .405))), M())
    def arm(s): L = [rohr(spline([(0, 0, 0), (.30, .16, .03), (.58, .20, .02), (.80, .38, .05)], 4), lambda t: .032 * (1 - .55 * t), n_(8, 6, 4), 'rinde', '#a88474')] + [rohr([(x, y, z), (x + dx, y + dy, z + .03)], lambda t: .016 * (1 - .5 * t), n_(6, 5, 4), 'rinde', '#a88474') for x, y, z, dx, dy in ((.80, .38, .05, .16, .02), (.79, .37, .05, .03, .18), (.56, .20, .02, .15, -.10), (.70, .29, .04, .14, .15))]; m = sum(L, M()); return m if s > 0 else m.sx()
    a.teil(arm(1).r(0, 0, 18).t(.36, 1.42, .05), (.36, 1.42, .05), pendelt(20, 5, (0, 0, 1))); a.teil(arm(-1).t(-.34, 1.40, .05), (-.34, 1.40, .05), pendelt(4, 2, (0, 0, 1)))
    b = rohr([(-1.10, -.02, .30), (-1.06, 1.95, .16)], .026, n_(8, 6, 4), 'eiche', HOLZ_H); a += b + sum((rohr([(-1.10 + .05 * np.cos(w), .55, .30 + .05 * np.sin(w)), (-1.11 + .13 * np.cos(w), .02, .31 + .13 * np.sin(w))], .010, 4 if S.art != 'voll' else 6, 'halm', '#e8c070') for w in np.arange(int(je(voll=16, pc=10, q=6, pcf=4, qf=3))) * 2.4), M()) + ring(.06, .52, .012, ROT, 'seil', n=(17, 11, 7)).t(-1.10, 0, .30)


def vogel_(c='#5a7ac0', b='#ff9a50'):
    m = kugel(1, n_(16, 10, 6), 'weiss', c).s_(.050, .052, .070).t(0, .055, 0); misch_(m, b, np.clip((m.P[:, 2] + m.P[:, 1] * .4 - .045) * 60, 0, 1)); k = kugel(1, n_(14, 9, 6), 'weiss', c).s_(.040, .038, .040).t(0, .118, .034); misch_(k, b, np.clip((k.P[:, 2] - .050) * 90, 0, 1)); m = m + k + dreh([(0, .035), (.010, 0), (0, 0)], n_(7, 6, 4), 'weiss', '#4a3428').r(92, 0, 0).t(0, .112, .070)
    for s in (-1, 1): m = m + kugel(.0085, n_(7, 5, 4), 'weiss', '#140c0a').t(s * .028, .128, .056) + kugel(1, n_(10, 7, 5), 'weiss', c).s_(.012, .030, .058).r(-14, 0, 0).t(s * .048, .062, -.012)
    return m + quader(.040, .010, .090, 'weiss', 0, 2, c).r(8, 0, 0).t(0, .058, -.092)


@modell('Blockhuette', 'Verschneite Blockhütte', 'Bauten', stufen=2, ao=.9, note='Rauch aus dem Schornstein, warme Fenster, Laterne schaukelt, Holzstoß und Schlitten vor der Tür')
def huette(a):
    B, T, H = 2.35, 1.85, 2.35; r = .15; n = int(je(voll=9, pc=9, q=6, pcf=4, qf=3)); r = H / n / 2 * 1.04; g = np.random.default_rng(3); C = ['#c89a78', '#b88a6a', '#d8ac88', '#a87c60']; st = lambda p, q, i: LG.stamm_(p, q, r, C[i % 4], 40 + i, 14) if S.art in ('voll', 'pc') else rohr([p, q], r, n_(8, 8, 6), 'rinde', C[i % 4])
    a += haufen(3.9, .20, 3.3, 11); y0 = .30
    for i in range(n):
        y = y0 + r + i * H / n; off = r * .9 if i % 2 else 0
        for s in (-1, 1): a += st((-B - .22, y, s * T), (B + .22, y, s * T), i * 4 + s) if s < 0 or i >= n * .86 else st((-B - .22, y, T), (-.52, y, T), i * 4) + st((.52, y, T), (B + .22, y, T), i * 4 + 1); a += st((s * B, y + off * 0 + r * .5, -T - .22), (s * B, y + r * .5, T + .22), i * 4 + 2 + s)
    a += quader(B * 2, H, T * 2, 'eiche', 0, 0, '#5a4034', bs=1).t(0, y0 + H / 2, 0) if fern() else quader(B * 2 - .1, H, T * 2 - .1, 'eiche', 0, 0, '#5a4034', bs=1).t(0, y0 + H / 2 - .02, 0)
    a += sum((brocken((.34, .20, .28), 60 + i, je(voll=12, pc=8, q=9), 14, 5, .10, c='#8c9ebe', moos=SCHNEE, mh=.5, nmin=2).t(x, .12, z) for i, (x, z) in enumerate([(sx * q, sz * T) for sz in (-1, 1) for sx in (-1, 1) for q in (.9, 1.7, B)])), M()) if not fern() else M()
    # Giebel, Dach mit dicker Schneedecke, Zapfen
    yt = y0 + H; hf = 1.70; ub = .55; W = np.degrees(np.arctan2(hf, T + .02)); L = np.hypot(T + ub, hf * (T + ub) / T); giebel = np.array([(-T, 0), (T, 0), (0, hf)])
    for s in (-1, 1): a += platte(giebel, .12, 0, 'eiche', '#b88a6a').r(0, 90 * s, 0).t(s * (B - .02), yt, 0); a += sum((latte((s * (B + .14), yt + .05 + k * .32, -(T - .05 - k * .32 * T / hf)), (s * (B + .14), yt + .05 + k * .32, T - .05 - k * .32 * T / hf), .30, .06, C[k % 4], (1, 0, 0)) for k in range(5)), M()) if nah() else M()
    for s in (-1, 1):
        q = quader(B * 2 + .9, .10, L, 'eiche', .01, 0, '#94705c', bs=1).t(0, -.05, L / 2).r(W, 0, 0); nx, nz = n_(60, 34, 18), n_(26, 13, 9)
        def decke(u, v): x = (u - .5) * (B * 2 + 1.05); z = v * (L + .10); ra = np.minimum(1, np.minimum(u, 1 - u) * 14) ** .5 * np.minimum(1, (1 - v) * 10) ** .5; return np.stack([x, .26 * ra + .03 * np.sin(x * 2.1 + s) * np.sin(z * 2.6) - .12 * (1 - np.minimum(1, (1 - v) * 10)) * (1 + .5 * np.sin(x * 5 + s)), z], -1)
        q = q + faerbe(flaeche(decke, nx, nz, 'schnee', '#f6faff', minu=4, minv=3), lambda P, N: .82 + .18 * np.clip(P[:, 1] * 5, 0, 1)).r(W, 0, 0); q = q if s > 0 else q.r(0, 180, 0); a += q.t(0, yt + hf, 0)
        if nah():
            yk, zk = yt + hf - np.sin(np.radians(W)) * L, np.cos(np.radians(W)) * L * s
            for i in range(int(je(voll=22, pc=15, q=7))): x = -B - .3 + (B * 2 + .6) * (i + g.uniform(.2, .8)) / je(voll=22, pc=15, q=7); l = g.uniform(.12, .42); a += dreh([(0, -l), (.012, -l * .7), (.040, 0), (0, .02)][::-1], n_(8, 6, 4), 'eis', '#d8f0ff').stoff('eis').t(x, yk - .02, zk)
    a += rohr([(-B - .5, yt + hf + .10, 0), (B + .5, yt + hf + .10, 0)], .20, n_(12, 9, 6), 'schnee', '#f6faff')
    # Tür, Fenster, Vordach
    a += sum((quader(.30, 1.72, .08, 'weiss', .01, 1, ['#3f74b8', '#4f86cc', '#3f74b8'][i]).t((i - 1) * .31, y0 + .88, T + .02) for i in range(3)), M()); a += sum((latte((-.40, y0 + y, T + .08), (.40, y0 + y, T + .08), .09, .03, '#98a0b8', stoff='metall') for y in (.40, 1.35)), M()) + kugel(.045, n_(12, 8, 6), 'metall', GOLD_, 1.0).t(.33, y0 + .88, T + .10)
    for s in (-1, 1): a += latte((s * .56, y0 - .05, T + .05), (s * .56, y0 + 1.86, T + .05), .15, .20, HOLZ_H)
    a += latte((-.68, y0 + 1.86, T + .06), (.68, y0 + 1.86, T + .06), .17, .24, HOLZ_H)
    def fenster_(x, z, w_, b=.72, h=.66):
        q = scheibe(b, h) + sum((latte((sx * b / 2, -h / 2 - .06, .03), (sx * b / 2, h / 2 + .06, .03), .09, .10, HOLZ_H) for sx in (-1, 1)), M()) + sum((latte((-b / 2 - .08, sy * h / 2, .04), (b / 2 + .08, sy * h / 2, .04), .09, .13, HOLZ_H) for sy in (-1, 1)), M()) + latte((0, -h / 2, .02), (0, h / 2, .02), .035, .04, HOLZ_H) + latte((-b / 2, 0, .02), (b / 2, 0, .02), .035, .04, HOLZ_H)
        for sx in (-1, 1): q = q + latte((sx * (b / 2 + .24), -h / 2, .02), (sx * (b / 2 + .24), h / 2, .02), .32, .04, ROT, (0, 0, 1))
        return (q + (haufen(.42, .10, .09, 6, n=(18, 12, 8)).t(0, -h / 2 + .05, .08) if nah() else M())).r(0, w_, 0).t(x, y0 + 1.30, z)
    a += fenster_(-1.45, T + r + .01, 0) + fenster_(1.45, T + r + .01, 0) + fenster_(B + r + .02, 0, 90) + fenster_(-B - r - .02, 0, -90)
    a += latte((-.9, y0 + 2.02, T + .55), (.9, y0 + 2.02, T + .55), .07, 1.0, '#94705c', (0, .25, 1)) if False else M(); a += sum((brocken((.70 - .12 * i, .085, .26), 90 + i, je(voll=12, pc=8, q=9), 14, 4, .06, c='#9aabc6', moos=SCHNEE, mh=.55, nmin=2).t(0, .10 + .13 * i, T + .62 - .24 * i) for i in range(2)), M())
    # Schornstein mit Rauch
    for i in range(int(je(voll=7, pc=7, q=4, pcf=1, qf=1))):
        N_ = je(voll=7, pc=7, q=4, pcf=1, qf=1); h_ = 1.9 / N_
        for k in range(4 if nah() else 1): q = brocken((.30, h_ * .49, .16), 120 + i * 5 + k, je(voll=9, pc=6, q=8), 16, 4, .06, c=['#8c9ebe', '#a4b4d0', '#7e90b4'][(i + k) % 3], nmin=2).t(.05, 0, .19).r(0, 90 * k, 0) if nah() else quader(.62, h_, .62, 'stein', 0, 0, '#8c9ebe', bs=1); a += q.t(1.25, yt + .45 + h_ * (i + .5), -.75)
    a += schneeball(.34, 9, .35).t(1.25, yt + 2.40, -.75); rauch(a, (1.25, yt + 2.55, -.75), .20, 2.4, int(je(voll=5, pc=4, q=3)), 2, '#f0f4fa', 2.1)
    # Laterne am Arm, Holzstoß, Schlitten, Skier
    a += rohr(spline([(.98, y0 + 1.70, T + .10), (1.00, y0 + 2.02, T + .30), (.98, y0 + 2.04, T + .52), (.98, y0 + 1.94, T + .54)], 3), .022, 6, 'metall', LG.EI2, .6) if nah() else M(); LG.regt(a, LG.eisenlampe(.12, .24).t(.98, y0 + 1.94, T + .54), (.98, y0 + 1.94, T + .54), pendelt(6, 3, (0, 0, 1)))
    k = 0
    for j, z in enumerate((5, 4, 3) if nah() else (1,)):
        for i in range(z): a += (LG.stamm_((B + .55 + .02 * j, .20 + j * .21, -.95 + (i + j * .5) * .25), (B + 1.35, .20 + j * .21, -.95 + (i + j * .5) * .25), .115, C[k % 4], 160 + k, 10) if S.art in ('voll', 'pc') else rohr([(B + .55, .20 + j * .21, -.95 + (i + j * .5) * .25), (B + 1.35, .20 + j * .21, -.95 + (i + j * .5) * .25)], .115, n_(8, 7, 6), 'rinde', C[k % 4]) if nah() else quader(.8, .7, 1.2, 'rinde', 0, 0, C[0], bs=1).t(B + .95, .35, -.45)); k += 1
    if nah():
        a += haufen(.55, .16, .60, 13, n=(20, 14, 9)).t(B + .95, .74, -.45)
        for s in (-1, 1): a += rohr(spline([(-1.95 + s * .09, .05, T + .34), (-1.92 + s * .09, 1.5, T + .24), (-1.90 + s * .09, 1.92, T + .20), (-1.90 + s * .09, 2.05, T + .30)], 3), .035, 6, 'eiche', [ROT, BLAU][s > 0], quer=np.array([(-1.5, -.35), (1.5, -.35), (1.5, .35), (-1.5, .35)]) * .035)
    a += haufen(1.0, .32, .7, 14).t(-B - .4, 0, 1.6) + haufen(.9, .26, .7, 15).t(1.9, 0, T + .75)


@modell('Schmucktanne', 'Geschmückte Lichtertanne', 'Pflanzen', stufen=1, ao=.7, note='Lichter funkeln, Kugeln pendeln, Stern dreht sich, Geschenke darunter')
def schmucktanne(a):
    B_ = leihen('m_baeume'); B_.fichte(a, .55, 5.4, 1.95, NADELN['mittel'], .18, 1301, 17, 9, .40, .40); g = np.random.default_rng(7); H0, H1, R = .75, 5.2, 1.86; rad = lambda y: R * (1 - (y - .5) / (H1 - .25)) ** .85 + .06
    n = int(je(voll=54, pc=40, pcm=24, pcf=12, q=20, qm=12, qf=8)); F = ['#ff5a6a', '#ffd04a', '#4ab0ff', '#ffffff', '#c080ff']
    for k in range(n):   # Lichterkette in Spirale
        t = (k + .5) / n; y = H0 + (H1 - H0) * t ** .9; w = t * TAU * 6.5; r = rad(y) * .90; p = (np.cos(w) * r, y - .02, np.sin(w) * r); q = kugel(.042 * (1 if nah() else 1.8), n_(8, 6, 4), 'weiss', ['#fff0b0', '#ffc860'][k % 2]).stoff('flamme')
        if nah(): a.teil(q.t(*p), p, pulst(.35, 3 + k % 4, ph=k * .382 % 1)) if k % 2 == 0 else a.__iadd__(q.t(*p))
        else: a += q.t(*p)
    z = int(je(voll=26, pc=20, pcm=12, pcf=7, q=11, qm=7, qf=5))
    for k in range(z):
        t = (k + .5) / z; y = H0 + .1 + (H1 - H0 - .6) * t; w = k * 2.4; r = rad(y) * .90; p = (np.cos(w) * r, y, np.sin(w) * r); s = .10 * (1 - .3 * t) * (1 if nah() else 1.3); m = kugel(s, n_(18, 10, 7), 'metall', F[k % 5], .35).t(p[0], y - s - .05, p[2])
        if nah(): m = m + dreh([(0, .035), (s * .3, .03), (s * .3, 0)][::-1], n_(8, 6, 4), 'metall', GOLD_, 1.0).t(p[0], y - .07, p[2])
        a.wiege(m, p, 7, 3, (np.sin(w), 0, -np.cos(w)), ph=k * .29 % 1) if hasattr(a, 'wiege') else None
    st = platte(stern2d(5, .13, .33), .06, .015, 'metall', '#ffd850', 1.0, woelb=.05).t(0, 0, 0); st = st + st.kopie().r(0, 180, 0); LG.regt(a, st.t(0, 5.72, 0), (0, 5.72, 0), dreht(1, (0, 1, 0)))
    if fern(): return
    for i, (x, zz, b, h, c, d) in enumerate(((.75, .85, .44, .34, ROT, '#ffe08a'), (.18, 1.18, .34, .42, BLAU, '#ffffff'), (-.55, 1.02, .50, .28, '#4ab08a', ROT), (1.18, .30, .32, .30, '#ffd04a', ROT), (-1.10, .55, .34, .38, '#a070e0', '#ffe08a'))):
        q = quader(b, h, b * .85, 'papier', .012, 1, c).t(0, h / 2, 0) + quader(b * 1.06, h * .22, b * .91, 'papier', .010, 0, c).t(0, h * .95, 0) + quader(b * .16, h * 1.07, b * .92, 'samt', 0, 1, d).t(0, h * .535, 0) + quader(b * 1.07, h * 1.07, b * .14, 'samt', 0, 1, d).t(0, h * .535, 0)
        for s in (-1, 1): q = q + rohr(spline([(0, h * 1.06, 0), (s * b * .22, h * 1.30, 0), (s * b * .36, h * 1.16, 0), (0, h * 1.07, 0)], 4), .022, n_(7, 5, 4), 'samt', d)
        a += q.r(0, 25 * i - 40, 0).t(x, .02, zz)


@modell('Schneeburg', 'Schneeburg', 'Bauten', stufen=2, ao=.6, note='Fahnen wehen auf der Schneemauer, Schneebälle gestapelt')
def schneeburg(a):
    g = np.random.default_rng(9); a += haufen(2.6, .14, 2.2, 21); n = int(je(voll=15, pc=13, q=9, pcf=6, qf=5))
    for i in range(int(je(voll=4, pc=4, q=3, pcf=2, qf=2))):
        N_ = je(voll=4, pc=4, q=3, pcf=2, qf=2); h = 1.05 / N_
        for k in range(n):
            w = np.radians(-28 + 236 * (k + .5 * (i % 2) + .25) / n)
            if w > np.radians(208): continue
            a += brocken((1.9 * np.radians(236) / n * .49, h * .49, .24), 400 + i * 20 + k, je(voll=10, pc=7, q=8), 16, 5, .07, (.9, 1.04), .03, ['#eef6ff', '#dcebfa', '#f8fcff'][int(g.integers(3))], stoff='schnee', nmin=2).t(0, h * (i + .5), 1.9).r(0, 90 - np.degrees(w), 0)
    for k in range(int(je(voll=8, pc=8, q=6, pcf=4, qf=3))): w = np.radians(-18 + 216 * k / (je(voll=8, pc=8, q=6, pcf=4, qf=3) - 1)); a += brocken((.20, .17, .20), 480 + k, je(voll=10, pc=7, q=8), 14, 5, .08, c='#f4faff', stoff='schnee', nmin=2).t(0, 1.20, 1.9).r(0, 90 - np.degrees(w), 0)
    for w, h, c in ((-24, 2.1, ROT), (204, 2.1, BLAU)):
        x, z = np.cos(np.radians(w)) * 1.9, np.sin(np.radians(w)) * 1.9; a += dreh([(0, 1.55), (.36, 1.42), (.40, 1.30), (.42, 0)], n_(22, 14, 8), 'schnee', '#eef6ff', hart=60).t(x, 0, z); a += rohr([(x, 1.3, z), (x, 1.5 + h * .55, z)], .025, n_(8, 6, 4), 'eiche', HOLZ_H) + kugel(.05, n_(10, 7, 5), 'metall', GOLD_, 1.0).t(x, 1.52 + h * .55, z)
        a.tuch(flaeche(lambda u, v, x=x, z=z: np.stack([x + .03 + .74 * u, 1.45 + h * .55 - .10 - (.42 - .42 * u) * v - .21 * u, z + .05 * np.sin(u * 7)], -1), n_(20, 10, 5), n_(8, 5, 3), 'samt', c, dick=.012), .09, 4, (0, 0, 1), oben=9 if False else None) if False else a.teil(flaeche(lambda u, v, x=x, z=z: np.stack([x + .03 + .74 * u, 1.45 + h * .55 - .06 - .42 * (1 - u) * v - .21 * u, z + .07 * np.sin(u * 7)], -1), n_(20, 10, 5), n_(8, 5, 3), 'samt', c, dick=.012), (x, 1.4 + h * .55, z), pendelt(13, 4, (0, 1, 0)))
    P = [(x, .11, z) for x in (-.24, 0, .24) for z in (-.24, 0, .24)] + [(x, .29, z) for x in (-.12, .12) for z in (-.12, .12)] + [(0, .47, 0)]
    a += sum((schneeball(.128, i, .97).t(p[0] + .55, p[1], p[2] + .35) for i, p in enumerate(P if S.art in ('voll', 'pc') else P[::2])), M())
    if nah(): a.teil(schneeball(.12, 31, 1).t(-.45, .95, .55), (-.45, .95, .55), Motion('starr', bob=.35, bob_c=5, spin=2, axis=(1, .3, 0))); a += latte((-.95, .02, .35), (-.70, .78, .10), .05, .04, HOLZ_H) + quader(.30, .34, .03, 'metall', .006, 1, ROT).r(-16, 45, 0).t(-1.02, .14, .42)
    LG.glitzer(a, [(np.cos(w) * 1.9, 1.35, np.sin(w) * 1.9) for w in np.radians([10, 60, 110, 160])], .026, .08, 5)


@modell('Eisschwan', 'Eisskulptur Schwan', 'Kleinode', stufen=2, ao=.45, note='Klares Eis auf Steinsockel, Reif funkelt, Schwan atmet Licht')
def eisschwan(a):
    a += haufen(1.15, .12, 1.1, 31); a += dreh([(.62, 0), (.66, .04), (.66, .16), (.56, .22), (.50, .60), (.58, .66), (.60, .74), (.52, .78), (0, .78)], n_(40, 24, 12), 'eisstein', '#c4d5ec', hart=30); a += ring(.565, .665, .022, GOLD_, g=1.0) + ring(.60, .10, .018, GOLD_, g=1.0)
    L = [('e', (0, 1.05, -.08), (.25, .22, .46)), ('k', (0, 1.02, -.46), (0, 1.20, -.80), .14, .03), ('k', (0, 1.08, .24), (0, 1.26, .46), .15, .085), ('k', (0, 1.26, .46), (0, 1.50, .52), .080, .060), ('k', (0, 1.50, .52), (0, 1.74, .40), .058, .050), ('k', (0, 1.74, .40), (0, 1.96, .34), .050, .048), ('k', (0, 1.96, .34), (0, 2.07, .42), .048, .050), ('e', (0, 2.07, .47), (.062, .062, .088)), ('k', (0, 2.05, .53), (0, 1.99, .68), .038, .014)]
    m = form(L, .06, .028, 'eis', '#dff4ff', 9000).stoff('eis'); m = faerbe(m, lambda P, N: .80 + .25 * np.clip(N[:, 1], 0, 1))
    for s in (-1, 1):   # gefiederte Schwingen
        for j, (n, l, y, z0) in enumerate(((8, .78, 1.10, .20), (7, .56, 1.16, .17), (6, .34, 1.20, .14))):
            k = int(je(voll=n, pc=n, q=max(3, n - 3), pcf=3, qf=2)); t = np.linspace(0, 1, k); P = np.stack([s * (.22 + .03 * j + 0 * t), y + .05 * t, z0 - .34 * t], 1); D = norm(np.stack([s * (.30 + .12 * t), 1.05 - .62 * t, -.50 - .75 * t], 1)); m = m + blaetter(P, D, norm(np.stack([s * np.ones(k), .3 + 0 * t, .25 + 0 * t], 1)), l * (1 - .18 * t), .13 * (1 + .5 * (n - k) / n), np.tile(lin(['#bfe4fa', '#dff4ff', '#ffffff'][j]), (k, 1)), 'oval', je(voll=2, pc=1, q=0), 'eis', 'eis', .3, falz=.25, haeng=.18)
    for s in (-1, 1): m = m + kugel(.014, n_(8, 6, 4), 'weiss', '#4ab0ff').stoff('aqua').t(s * .056, 2.085, .50)
    a.teil(m, (0, .8, 0), pulst(.012, 2, sy=.6)); a += haufen(.50, .10, .56, 33, n=(26, 16, 9)).t(0, .77, 0); a += F_.raute(.15, .22, 'aqua', CYAN).t(0, .42, .54)
    LG.glitzer(a, [(0, 2.14, .44), (.34, 1.62, -.2), (-.36, 1.58, -.1), (.22, 1.3, -.4), (-.2, 1.2, .3), (0, 1.25, -.7)], .030, .08, 6)


@modell('Totempfahl', 'Totempfahl der Nordleute', 'Kleinode', stufen=2, ao=.5, note='Bär, Eule und Fisch geschnitzt, Augen glimmen, Federn wehen')
def totem(a):
    a += haufen(1.1, .15, 1.05, 41); C = ['#c89a78', '#94705c', '#d8ac88']; r = .36; H = 4.1; nd = n_(36, 22, 11)
    prof = [(0, H), (r * .9, H), (r * .98, H - .06), (r * .98, 2.86), (r * .86, 2.80), (r * .86, 2.72), (r, 2.66), (r, 1.46), (r * .88, 1.40), (r * .88, 1.32), (r * 1.06, 1.26), (r * 1.08, -.1)]; a += dreh(prof, nd, 'eiche', '#c89a78', hart=30)
    for y in (2.76, 1.36): a += ring(r * .92, y, .050, BLAU, 'weiss') + ring(r * .98, y + .085, .022, '#ffd04a', 'weiss') + ring(r * .98, y - .085, .022, ROT, 'weiss')
    def auge(y, x, z, s, c='#ffd04a', rr=.085): q = dreh([(0, .03), (rr * .7, .028), (rr, 0)][::-1], n_(16, 10, 7), 'weiss', '#fff2dc').r(90, 0, 0); q = q + dreh([(0, .05), (rr * .5, .045), (rr * .58, .02)][::-1], n_(12, 8, 6), 'weiss', c).r(90, 0, 0).stoff('flamme') + ring(rr * 1.05, 0, rr * .22, '#2c2230', 'weiss', n=(21, 13, 9)).r(90, 0, 0); return q.r(0, np.degrees(np.arcsin(np.clip(x / r, -1, 1))), 0).t(x, y, z)
    # Bär unten
    a += form([('e', (0, .72, .36), (.21, .16, .22)), ('e', (0, .78, .52), (.10, .07, .06))], .06, .025, 'eiche', '#d8ac88', 1800); a += kugel(.055, n_(12, 8, 6), 'weiss', '#2a1e26').s_(1.3, .8, .8).t(0, .82, .575)
    for s in (-1, 1): a += auge(1.02, s * .17, .31, s); a += form([('e', (s * .30, 1.20, .10), (.11, .12, .06))], .02, .02, 'eiche', '#94705c', 700); a += form([('k', (s * .34, .50, .18), (s * .20, .24, .38), .10, .085)], .02, .022, 'eiche', '#94705c', 900); a += sum((LG.eisdorn(.018, .10, 5 + i).r(100, 0, 0).t(s * .20 + (i - 1) * .055, .20, .44) for i in range(3)), M()) if nah() else M()
    a += rohr(spline([(-.15, .60, .50), (0, .56, .56), (.15, .60, .50)], 3), .016, 6, 'eiche', '#5a3a34')
    # Fisch in der Mitte, um den Pfahl gebogen
    for s in (-1, 1): a += auge(2.22, s * .15, .32, s, '#8ff6ff', .075); a += flaeche(lambda u, v, s=s: np.stack([s * (r * .9 + .52 * u), 2.02 + .10 * u + (.24 + .10 * u) * (v - .5) * 2 * (1 - .15 * u), .02 - .10 * u + .02 * np.sin(v * 22)], -1), n_(12, 7, 4), n_(18, 9, 4), 'weiss', '#d8404e', dick=.05)
    for i in range(int(je(voll=4, pc=4, q=3, pcf=0, qf=0))):
        for k in range(7): w = np.radians(-54 + 18 * k + 9 * (i % 2)); a += dreh([(0, .03), (.075, .012), (.085, 0)][::-1], n_(12, 7, 5), 'weiss', ['#3a74c8', '#7abcf0'][(i + k) % 2]).r(90, 0, 0).t(0, 1.88 - .12 * i, r * .985).r(0, np.degrees(w), 0)
    a += rohr(spline([(-.17, 2.00, .33), (0, 1.97, .39), (.17, 2.00, .33)], 3), .030, 7, 'weiss', '#fff2dc')
    # Eule oben mit Flügeln
    for s in (-1, 1):
        a += auge(3.62, s * .165, .325, s, '#ffd04a', .125); a += dorn_((s * .20, 4.0, .10), (s * .34, 4.42, .04), .10, '#94705c')
        k = int(je(voll=7, pc=7, q=4, pcf=3, qf=2)); t = np.linspace(0, 1, k); F = blaetter(np.stack([s * (r * .85 + .18 * t), 3.42 - .10 * t, -.02 - .02 * t], 1), norm(np.stack([s * (.9 - .55 * t), -.05 - .9 * t, 0 * t], 1)), np.tile([0, .1, 1.0], (k, 1)), 1.15 - .40 * t, .24 * 7 / k, np.where((np.arange(k) % 2 == 0)[:, None], lin(BLAU), lin(CREME)), 'oval', je(voll=2, pc=1, q=0), 'weiss', 'atlas', .1, haeng=.05, falz=.1); F2 = F.kopie(); F2.F = F2.F[:, ::-1]; F2.N = -F2.N; a += F + F2.t(0, 0, -.012)
    a += dorn_((0, 3.54, .32), (0, 3.28, .52), .085, '#ffb040', stoff='weiss'); a += haufen(.40, .16, .40, 43, n=(24, 15, 9)).t(0, H - .01, 0)
    for s in (-1, 1): a += haufen(.34, .07, .10, 44, n=(18, 12, 8)).t(s * .62, 3.50, 0) if nah() else M()
    if nah():
        for i, x in enumerate((-.24, 0, .24)): a.teil(rohr([(x, 2.78, .33), (x, 2.60, .37)], .008, 5, 'seil', '#f4dcae') + blaetter(np.array([[x, 2.60, .37]]), np.array([[0, -1.0, .05]]), np.array([[0, 0, 1.0]]), .26, .075, lin([ROT, CREME, BLAU][i])[None], 'oval', 1, 'blatt', 'gras', .3), (x, 2.78, .33), pendelt(14, 4, (1, 0, .3), ph=i * .3))


def dorn_(p, q, r, c, n=(10, 7, 5), stoff='eiche'): p, q = a3(p), a3(q); return rohr(np.stack([p, p * .5 + q * .5 + [0, .02, .02], q]), lambda t: r * max(.06, 1 - t) ** .8, n_(*n), stoff, c)


@modell('Schneegloeckchen', 'Schneeglöckchen', 'Pflanzen', stufen=2, ao=.2, note='Glocken nicken, Reif glitzert')
def schneegloeckchen(a):
    g = np.random.default_rng(51); a += haufen(.42, .06, .40, 52, n=(26, 16, 9)); n = int(je(voll=11, pc=9, q=6, pcf=4, qf=3)); W = np.arange(n) * 2.4; R = .27 * np.sqrt((np.arange(n) + .4) / n)
    for i in range(n):
        x, z = np.cos(W[i]) * R[i], np.sin(W[i]) * R[i]; h = g.uniform(.26, .40); d = a3([np.cos(W[i] + .5), 0, np.sin(W[i] + .5)]); K = a3([x, h, z]) + d * .085; m = stiel([(x, .02, z), a3([x, h * .92, z]), a3([x, h + .035, z]) + d * .04, K + [0, -.005, 0]], .006, .003, ('#3c8a5a', '#a8d890'), n=6, seg=4)
        q = K + [0, -.012, 0]; b = bluete(q, (d[0] * .25, -1, d[2] * .25), .085, 3, ('#e0eefa', '#ffffff'), 'oval', .72, .62, 1, None, seed=i, haeng=-.1) + (bluete(q, (d[0] * .25, -1, d[2] * .25), .050, 3, ('#8cd890', '#ffffff'), 'oval', .80, .8, 1, None, seed=i + 40, haeng=-.1, dreh_=60) + kugel(.012, n_(8, 6, 5), 'weiss', '#7cc87a').t(*(K + [0, -.006, 0])).stoff('gras') if nah() else M()); b.N = norm((b.P - q) * [1, 0, 1] + [0, .045, 0]); m = m + b; a.wiege(m, (x, .02, z), 6, 3 + i % 2, (d[2], 0, -d[0]), ph=i * .17 % 1)
    k = int(je(voll=26, pc=18, q=9, pcf=5, qf=4)); w = np.arange(k) * 2.4 + 1; r = .28 * np.sqrt((np.arange(k) + .5) / k); a.wiege(halme(np.stack([np.cos(w) * r, 0 * w + .02, np.sin(w) * r], 1), np.stack([np.cos(w), 0 * w, np.sin(w)], 1), .22, .024 * (26 / k) ** .5, ['#2f7a5a', '#5cae78', '#a8dca0'], .4, seed=5), (0, 0, 0), 1.5, 3); LG.glitzer(a, [(.1, .10, .22), (-.2, .09, .05), (.05, .11, -.2)], .014, .05, 8)


@modell('Nordlichtbaum', 'Nordlichtbaum', 'Pflanzen', stufen=2, ao=.8, note='Baum aus Eis, Lichttropfen in Nordlichtfarben pendeln und klingen')
def nordlichtbaum(a):
    g = np.random.default_rng(61); pf = [(0, -.2, 0), (.20, .8, .10), (-.12, 1.9, .05), (.14, 3.0, -.10), (.02, 3.9, 0)]; a += haufen(1.5, .18, 1.4, 62); a += stamm(pf, [.44, .30, .24, .17, .08], 14, 'eis', '#a8d8f4', wurzel=1.4, wh=.6, seed=9, rille=.07, mat='eis', moos=None)
    Z = [(np.cos(w) * r, y, np.sin(w) * r) for w, r, y in ((.2, 1.75, 3.7), (1.3, 1.5, 4.3), (2.4, 1.8, 3.9), (3.5, 1.55, 4.5), (4.5, 1.8, 3.8), (5.5, 1.5, 4.4), (.8, .7, 5.0), (3.0, .6, 5.1))]; SP = []
    for i, z in enumerate(Z):
        b = bei(spline(a3(pf), 6), .50 + .055 * (i % 7)); z = a3(z); P = [b, b * .55 + z * .45 + [0, .28, 0], z]; A = spline(a3(P), 6); a += rohr(A, lambda t: .10 * (1 - t) ** .8 + .018, n_(9, 6, 4), 'eis', '#c4e8fc').stoff('eis'); SP.append(A)
        for k in range(int(je(voll=5, pc=4, q=2, pcf=1, qf=0))): t = .45 + .13 * k; p = bei(A, min(1, t)); e = p + norm(g.normal(0, 1, 3) * [1, .5, 1] + [0, .5, 0]) * g.uniform(.35, .65); a += rohr([p, (p + e) / 2 + [0, .06, 0], e], lambda s: .028 * (1 - s) + .006, n_(6, 5, 4), 'eis', '#dff4ff').stoff('eis'); SP.append(np.stack([p, e]))
    F = [('#7affc8', 'aqua'), ('#8ff6ff', 'aqua'), ('#c890ff', 'lila'), ('#7affc8', 'aqua'), ('#ff9ae0', 'lila')]; n = int(je(voll=150, pc=96, q=34, pcf=20, qf=12))
    for k in range(n):
        A = SP[k % len(SP)]; p = bei(A, g.uniform(.35, 1.0)); l = g.uniform(.25, .85); s = g.uniform(.07, .125) * (je(voll=1, pc=1, q=1.35) if nah() else 2.0); c, mt = F[k % 5]; q = dreh([(0, -s * 1.3), (s * .62, -s * .5), (s * .50, .1 * s), (0, s * 1.6)], n_(8, 6, 4), 'weiss', c, hart=20).stoff(mt).t(p[0], p[1] - l, p[2])
        if nah() and S.art != 'q': q = q + rohr([p, p - [0, l - s, 0]], .005, 3 if S.art != 'voll' else 4, 'weiss', '#e8f8ff', zu=False)
        a.wiege(q, tuple(p), 6, 2 + k % 3, (np.cos(k), 0, np.sin(k)), ph=k * .382 % 1)
    a += sum((LG.eisdorn(.10, h, 70 + i, 6, (dx, dz)).t(x, -.05, z) for i, (x, z, h, dx, dz) in enumerate(((.72, .42, .72, .10, .05), (-.62, .56, .55, -.08, .06), (.34, -.70, .60, .03, -.10), (-.74, -.30, .85, -.12, -.03)))), M()); funken(a, [(np.cos(i * 2.4) * 1.3, 1.2 + .35 * (i % 5), np.sin(i * 2.4) * 1.3) for i in range(int(je(voll=10, pc=8, q=4)))], .020, '#a8ffe0', 'aqua', 1.6)

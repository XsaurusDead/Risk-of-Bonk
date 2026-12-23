"""Neue Fundstücke der Kohlemine: Kanarienkäfig, Riesenkristalle, Pilzgarten, Wasserrad, Schmelzofen, Fossilienwand, Grubenlok, Sinterbecken, Edelsteinbaum, Koboldtür."""
from lwbau import *
from grund import leihen
GR = leihen('gruben'); FE = leihen('m_fels'); TE = leihen('m_technik'); EN = leihen('m_einrichtung')
from gruben import fels, stab, tropfstein, brocken_, rad, FELS, FELS2, NAVY, EIS, EIS2, EIS3, STAHL, MESSING, ROT, PETROL, PETROL2, HOLZ, HOLZ2, DUNKEL, AQ, AQ2, AQT, LI, LI2, LIT
from gruben import funken as glimm
AQF, LIF, GRF, GOF = (AQT, AQ, AQ2), (LIT, LI, LI2), ('#0c5a34', '#4ae89a', '#d8ffe8'), ('#a85a10', '#ffb83c', '#fff0b0')


def steine(L, seed): return sum((fels((hx, hy, hz), seed + i, 9, [FELS, NAVY, FELS2][i % 3], FELS2, .10, klein=True).t(x, y, z) for i, (x, y, z, hx, hy, hz) in enumerate(L[:3] if fern() else L)), M())


@modell('Kanarienkaefig', 'Kanarienkäfig', 'Kleinode', stufen=2, ao=.35, note='Der Käfig schwingt, der Kanarienvogel hüpft und singt')
def kaefig(a):
    a += steine([(0, .07, 0, .34, .12, .30), (.26, .05, .12, .13, .08, .11), (-.24, .05, .14, .12, .07, .10)], 11); a += GR.stempel((0, .05, 0), (0, 2.02, 0), .065, .055, HOLZ, 21) if nah() else latte((0, 0, 0), (0, 2, 0), .12, .12, HOLZ)
    a += latte((-.08, 1.94, 0), (.66, 1.94, 0), .10, .09, HOLZ2) + latte((.02, 1.52, 0), (.38, 1.90, 0), .07, .06, HOLZ); a += ring(.075, 1.72, .012, EIS2, 'eisen', .4) + ring(.075, .62, .012, EIS2, 'eisen', .4); GO = '#ffc850'; R, y0, y1 = .20, 1.05, 1.44; n = int(je(voll=20, pc=14, q=9, pcf=6, qf=5))
    k = GR.kette(1.905, 1.70, .06, .038, .006, MESSING) if nah() else M(); k = k + dreh([(0, 1.70), (.018, 1.69), (.03, 1.66), (.012, 1.645), (0, 1.64)], n_(12, 8, 5), 'metall', GO, 1.0) + dreh([(0, y0 - .02), (R + .02, y0 - .02), (R + .025, y0 + .03), (R + .005, y0 + .035), (0, y0 + .02)], n_(28, 16, 9), 'metall', GO, 1.0)
    for i in range(n):
        w = i * TAU / n; P = [(np.cos(w) * R, y0 + .02, np.sin(w) * R), (np.cos(w) * R, y1, np.sin(w) * R)] + [(np.cos(w) * R * np.cos(t), y1 + .20 * np.sin(t), np.sin(w) * R * np.cos(t)) for t in np.linspace(.25, 1.50, int(je(voll=8, pc=4, q=3, pcf=2, qf=2)))]; k = k + rohr(P, .0045, n_(5, 4, 3), 'metall', GO, 1.0, zu=False)
    k = k + ring(R, y1, .008, GO, g=1.0) + ring(R, (y0 + y1) / 2 + .02, .006, GO, g=1.0); k = k + rohr([(-R, 1.20, 0), (R, 1.20, 0)], .008, n_(6, 5, 4), 'eiche', HOLZ2) + dreh([(.030, 1.075), (.036, 1.11), (.030, 1.11), (0, 1.09)], n_(12, 8, 5), 'weiss', '#7ab8e8').t(.12, 0, .07)
    a.teil(k, (.60, 1.90, 0), pendelt(4, 2, (.3, 0, 1))) if False else a.teil(k.t(.58, 0, 0), (.58, 1.90, 0), pendelt(4, 2, (.3, 0, 1)))
    if nah(): a.teil(vogel_('#ffd028', '#ffe88a').r(0, 35, 0).t(.56, 1.205, 0), (.56, 1.20, 0), Motion('starr', osc=12, osc_c=5, axis=(1, 0, 0), bob=.028, bob_c=8))
    a += tafel_(.34, .20, 'lack', PETROL).t(-.0, 1.30, .07) if nah() else M()


def tafel_(w, h, stoff, c): q = quader(w, h, .025, stoff, .005, 0, c).t(0, 0, .012); n = vogel_('#ffd028', '#ffd028'); n.P = n.P * [1, 1, .16]; return q + n.r(0, 90, 0).s_(.16, 1, 1).t(0, -.07, .028) if False else q + sum((quader(w + .02, .02, .032, 'metall', 0, 0, MESSING, g=.9).t(0, s * h / 2, .014) for s in (-1, 1)), M()) + dreh([(0, .010), (.05, .006), (.055, 0)][::-1], n_(16, 9, 6), 'metall', '#ffc850', 1.0).r(90, 0, 0).t(0, 0, .026)


@modell('Riesenkristalle', 'Riesenkristalle', 'Kristalle', stufen=2, ao=.6, note='Mannshohe Kristalle pulsieren in zwei Farben, Funken steigen auf')
def riesen(a):
    a += fels((1.05, .30, .90), 31, 15, FELS, FELS2, .08).t(0, .10, 0); a += steine([(.95, .12, .55, .30, .20, .26), (-.92, .10, .48, .28, .18, .30), (.62, .09, -.72, .32, .17, .24), (-.55, .08, -.78, .24, .16, .22), (.10, .07, .95, .20, .12, .16)], 40)
    L = [(0, .15, 0, .24, 2.55, 4, 20, 0), (.34, .15, .12, .18, 1.75, 20, 70, 1), (-.36, .15, .06, .19, 1.95, 18, -80, 0), (.05, .15, -.36, .16, 1.60, 22, 175, 1), (-.10, .15, .40, .15, 1.20, 30, -10, 0), (.60, .12, -.18, .11, 1.00, 38, 100, 0), (-.62, .12, -.24, .12, 1.10, 36, -115, 1), (.42, .10, .52, .09, .70, 44, 42, 0), (-.48, .10, .52, .10, .78, 42, -48, 1), (.28, .12, -.62, .08, .62, 46, 150, 0), (.86, .14, .30, .06, .42, 40, 70, 1), (-.86, .12, .16, .06, .45, 44, -90, 0), (.02, .20, .74, .05, .36, 50, 5, 1)]
    for i, (x, y, z, r, h, ne, ri, f) in enumerate(L[:int(je(voll=13, pc=13, q=9, pcf=6, qf=5))]):
        m = stab(r, h, 900 + i, ('aqua', 'lila')[f], (AQF, LIF)[f], 6).r(ne, 0, 0).r(0, ri, 0).t(x, y, z); a.teil(m, (x, y, z), pulst(.010 + .006 * (i % 3), 2 + i % 3, sy=1.0, ph=i * .382 % 1)) if nah() and i < 5 else a.__iadd__(m)
    glimm(a, [(.3, 1.9, .3), (-.4, 1.5, .4), (.5, 1.2, -.3), (-.2, 2.3, -.1), (.1, .9, .7), (-.7, .9, 0)], gr=.016, h=.8, seed=5); glimm(a, [(-.3, 1.7, -.4), (.6, 1.5, .1), (.0, 1.1, .8)], 'lila', LI2, .015, .7, seed=6)


@modell('Pilzgarten', 'Pilzgarten der Kobolde', 'Pflanzen', stufen=2, ao=.5, note='Riesenpilze leuchten, Sporen schweben, Gießkanne am Zaun')
def pilzgarten(a):
    FE._pilze(a, [(0, .06, -.1, 1.75, .74, 5, 20), (-.72, .03, .15, 1.10, .46, 9, -80), (.70, .03, .10, .92, .42, 10, 75), (.10, .03, .72, .52, .24, 14, 10), (-.36, .03, .66, .36, .17, 18, -30), (.52, .03, .62, .30, .14, 20, 50)], 71); a += fels((1.10, .10, .95), 72, 13, '#4a4a50', FELS2, .10, 1.8).t(0, 0, .05)
    P = [(np.cos(w) * 1.28, np.sin(w) * 1.12) for w in np.radians(np.linspace(-52, 232, int(je(voll=15, pc=15, q=11, pcf=7, qf=5))))]; g = np.random.default_rng(3)
    for i, (x, z) in enumerate(P): h = g.uniform(.36, .46); a += latte((x, -.05, z), (x * 1.02, h, z * 1.02), .075, .035, [HOLZ, HOLZ2, DUNKEL][i % 3], (x, 0, z), f=.004) + (dreh([(0, .05), (.026, 0)], 4, 'eiche', HOLZ2).r(0, 45, 0).t(x * 1.02, h, z * 1.02) if S.art == 'voll' else M())
    for y in (.14, .29): a += rohr([(x * .985, y, z * .985) for x, z in P], .016, n_(6, 5, 4), 'eiche', HOLZ)
    if nah():   # Gießkanne, Schild, Beetsteine
        k = dreh([(0, 0), (.10, 0), (.105, .02), (.095, .17), (.080, .19), (.07, .19)], n_(20, 11, 7), 'lack', PETROL, .4) + rohr(spline([(.09, .05, 0), (.17, .08, 0), (.23, .18, 0)], 3), lambda t: .020 - .006 * t, n_(8, 6, 4), 'lack', PETROL, .4) + dreh([(0, .02), (.036, .012), (.018, -.01)][::-1], n_(12, 7, 5), 'metall', MESSING, .9).r(0, 0, -52).t(.238, .19, 0) + rohr(spline([(-.09, .05, 0), (-.17, .12, 0), (-.12, .22, 0), (0, .24, 0), (.07, .19, 0)], 3), .010, n_(7, 5, 4), 'metall', MESSING, .9)
        a += k.r(0, -30, 0).t(1.02, .02, .98); a += latte((-1.0, 0, 1.02), (-1.0, .62, 1.02), .05, .04, HOLZ) + quader(.34, .20, .03, 'eiche', .006, 0, HOLZ2).r(0, 0, 5).t(-1.0, .58, 1.05) + dreh([(0, .05), (.055, .02), (.06, 0), (.02, 0), (.018, -.05), (0, -.05)][::-1], n_(12, 8, 5), 'weiss', AQ2).stoff('aqua').s_(1, 1, .3).t(-1.0, .59, 1.075)


@modell('Wasserrad', 'Grubenwasserrad', 'Technik', stufen=2, ao=.6, note='Dreht sich gleichmäßig, Wasser stürzt aus der Rinne, das Zahnrad treibt mit')
def wasserrad(a):
    R, B = 1.02, .52; cy = 1.12; W = M(); n = int(je(voll=14, pc=14, q=10, pcf=8, qf=6)); H3 = [HOLZ, HOLZ2, DUNKEL]
    for s in (-1, 1):
        x = s * B / 2; k = int(je(voll=n * 2, pc=n, q=n, pcf=n, qf=n))
        for r0, r1 in ((R - .13, R + .01),):
            for i in range(k): w0, w1 = i * TAU / k, (i + .96) * TAU / k; F_ = np.array([(np.cos(w0) * r1, np.sin(w0) * r1), (np.cos(w1) * r1, np.sin(w1) * r1), (np.cos(w1) * r0, np.sin(w1) * r0), (np.cos(w0) * r0, np.sin(w0) * r0)]); W = W + platte(F_, .05, .004 if S.art == 'voll' else 0, 'eiche', H3[i % 3]).r(0, 90, 0).t(x - .025, 0, 0)
        for i in range(6 if nah() else 4): w = i * TAU / (6 if nah() else 4); W = W + latte((x, np.cos(w) * .10, np.sin(w) * .10), (x, np.cos(w) * (R - .08), np.sin(w) * (R - .08)), .085, .055, H3[i % 3], (1, 0, 0))
    for i in range(n): w = i * TAU / n; q = latte((-B / 2, 0, 0), (B / 2, 0, 0), .24, .024, H3[(i + 1) % 3], (0, 1, .55)); W = W + q.t(0, R - .02, 0).r(np.degrees(w), 0, 0)
    W = W + rohr([(-.72, 0, 0), (.95, 0, 0)], .070, n_(16, 9, 6), 'eiche', DUNKEL) + (sum((ring(.078, 0, .014, EIS2, 'eisen', .4).r(0, 0, 90).t(x, 0, 0) for x in (-.36, .36, .60)), M()) if nah() else M()) + TE.zahnrad(.30, 14, .06, MESSING, 5).r(0, 90, 0).t(.84, 0, 0)
    a.teil(W.t(0, cy, 0), (0, cy, 0), dreht(-1, (1, 0, 0)))
    kl = TE.zahnrad(.15, 7, .06, EIS3, 3).r(0, 90, 0).t(.84, cy - .452, 0); a.teil(kl, (.84, cy - .452, 0), dreht(2, (1, 0, 0))) if nah() else a.__iadd__(kl)
    for x in (-.62, .66):   # Böcke
        for s in (-1, 1): a += latte((x, 0, s * .62), (x, cy - .02, s * .07), .13, .12, HOLZ, (1, 0, 0))
        a += quader(.16, .16, .30, 'eiche', .01, 2, HOLZ2).t(x, cy - .04, 0) + latte((x, .30, -.52), (x, .30, .52), .10, .07, HOLZ, (1, 0, 0)); a += quader(.18, .05, .22, 'eisen', .006, 2, EIS2, g=.4).t(x, cy + .075, 0)
    a += latte((-.62, .08, .66), (.66, .08, .66), .13, .12, HOLZ2) + latte((-.62, .08, -.66), (.66, .08, -.66), .13, .12, HOLZ2)
    # Rinne von hinten, Wasser
    yr = cy + R + .16
    for s in (-1, 1): a += latte((s * .20, yr + .08, -1.75), (s * .20, yr, -.02), .20, .035, H3[s], (1, 0, 0))
    a += latte((0, yr - .02, -1.75), (0, yr - .10, -.02), .40, .035, HOLZ, (0, 1, 0))
    for z in (-1.55, -.95): a += latte((-.26, 0, z), (-.20, yr - .02, z), .10, .10, HOLZ) + latte((.26, 0, z), (.20, yr - .02, z), .10, .10, HOLZ) + latte((-.32, yr - .10, z), (.32, yr - .10, z), .10, .08, HOLZ2)
    u = flaeche(lambda u, v: np.stack([(u - .5) * .34, yr + .11 - .08 * v + .008 * np.sin(v * 40 + u * 5), -1.75 + 1.75 * v], -1), n_(8, 4, 2), n_(40, 14, 5), 'weiss', '#1b7486').stoff('aqua'); faerbe(u, lambda P, N: .45 + .75 * np.sin(P[:, 0] * 46 + np.sin(P[:, 2] * 7)) ** 2); a += u
    def fall(u, v): t = v; return np.stack([(u - .5) * (.34 + .05 * t) + .015 * np.sin(u * 30 + v * 9), yr + .03 - .95 * t ** 1.7, -.02 + .80 * t ** .62 + .02 * np.sin(u * 19)], -1)
    f = flaeche(fall, n_(18, 8, 4), n_(30, 10, 5), 'weiss', '#2e93a6', dick=.012).stoff('aqua'); faerbe(f, lambda P, N: .30 + 1.0 * np.sin(P[:, 0] * 40 + 1.3 * np.sin(P[:, 1] * 6)) ** 2 + .5 * np.clip((yr - .55 - P[:, 1]) * 2, 0, 1)); a.teil(f, (0, yr, 0), pulst(.030, 12, sy=.3)) if nah() else a.__iadd__(f)
    # Becken mit Wasser
    a += fels((1.05, .10, .95), 86, 13, FELS, FELS2, .10, 1.8).t(0, -.02, .2); q = dreh([(0, .115), (.78, .105), (.86, .06)][::-1], n_(30, 16, 9), 'weiss', '#0d5a6a', hart=60).stoff('aqua').s_(1, 1, .86).t(0, 0, .28); faerbe(q, lambda P, N: .22 + 1.0 * np.clip(np.hypot(P[:, 0], P[:, 2] - .28) / .8, 0, 1) ** 2); a += q
    if nah():
        for i in range(3): a.teil(ring(.30, 0, .010, '#d8ffff', 'weiss', n=(33, 17, 10), z=4).stoff('aqua').t(0, .125, .72), (0, .125, .72), Motion('starr', smin=.3, smax=1.35, s_c=4, ph=i / 3))
        glimm(a, [(-.2, .5, .82), (.2, .6, .78), (0, .35, .9), (.3, .3, .7)], gr=.014, h=.28, cyc=6, seed=8)
    a += steine([(.98, .10, .75, .22, .15, .20), (-.95, .10, .70, .20, .14, .22), (-.30, .08, 1.15, .18, .11, .14), (.45, .08, 1.12, .20, .12, .15)], 90)


@modell('Schmelzofen', 'Schmelzofen', 'Technik', stufen=2, ao=.6, note='Glut flackert, Metall fließt in die Form, Blasebalg pumpt, Funken stieben')
def schmelzofen(a):
    g = np.random.default_rng(7); C = [FELS, FELS2, '#6a6058', '#94897e']; N_ = int(je(voll=8, pc=8, q=5, pcf=4, qf=3)); H = 1.75
    rad_ = lambda y: .82 - .10 * y - .06 * np.sin(y * 2.2)
    for i in range(N_):
        h = H / N_; y = h * (i + .5); k = int(je(voll=13, pc=12, q=8, pcf=6, qf=5))
        for j in range(k):
            w = (j + .5 * (i % 2)) * TAU / k; dw = abs(np.arctan2(np.sin(w - np.pi / 2), np.cos(w - np.pi / 2)))
            if y < .82 and dw < .42 and nah(): continue
            r = rad_(y); a += brocken((TAU * r / k * .49, h * .50, .17), 500 + i * 20 + j, je(voll=9, pc=6, q=8), 16, 5, .07, c=C[int(g.integers(4))], nmin=2).t(0, y, r - .10).r(0, 90 - np.degrees(w), 0)
    a += dreh([(.52, H - .1), (.50, .1)][::-1], n_(20, 12, 7), 'stein', '#2a2226'); a += ring(.66, H + .02, .055, EIS2, 'eisen', .4) + ring(.80, .92, .035, EIS2, 'eisen', .4)
    a += dreh([(.60, H), (.34, H + .42), (.27, H + .55), (.27, H + 1.05), (.33, H + 1.10), (.33, H + 1.18), (.22, H + 1.18), (.20, H + .4)][::-1], n_(28, 14, 8), 'eisen', EIS, .4, hart=30) + ring(.285, H + .72, .022, MESSING, g=.9)
    # Ofenmaul
    B_ = [(np.cos(w) * .40, .52 + np.sin(w) * .34) for w in np.linspace(0, np.pi, 9)]
    for i in range(8 if nah() else 4): w = np.pi * (i + .5) / (8 if nah() else 4); a += brocken((.10 * (1 if nah() else 2), .085, .16), 640 + i, je(voll=9, pc=6, q=8), 12, 4, .06, c='#b89a82', nmin=2).r(0, 0, np.degrees(w) - 90).t(np.cos(w) * .42, .50 + np.sin(w) * .38, .80)
    for s in (-1, 1): a += brocken((.11, .26, .17), 660 + s, je(voll=10, pc=7, q=8), 14, 5, .06, c='#a8897a', nmin=2).t(s * .43, .25, .80)
    a += platte(np.array([(-.40, .08), (.40, .08), *B_[0:]]), .02, 0, 'weiss', '#a83c08').stoff('licht').t(0, 0, .56)
    for i, (x, h, r) in enumerate(((-.18, .42, .10), (.02, .56, .13), (.20, .38, .10), (-.05, .30, .09))): flamme_(a, (x, .16, .64 + .02 * i), h, r, ['#ffb040', '#ffd870', '#ff8a30', '#fff0a0'][i], takt=14 + 3 * i)
    # Rinne, Strom, Form
    a += latte((0, .16, .86), (0, .06, 1.55), .24, .06, EIS2, (0, 1, 0), 'eisen', g=.3); s_ = flaeche(lambda u, v: np.stack([(u - .5) * (.12 + .02 * np.sin(v * 14)), .215 - .10 * v + .012 * np.sin(np.pi * u) - .10 * np.clip(v - .82, 0, 1) * 5 * .6, .80 + .86 * v], -1), n_(8, 4, 2), n_(24, 10, 4), 'weiss', '#d07a10').stoff('licht'); a.teil(s_, (0, .2, .8), pulst(.06, 5, sy=.2)) if nah() else a.__iadd__(s_)
    a += quader(.62, .12, .36, 'eisen', .012, 0, EIS2, g=.3).t(0, .06, 1.72); 
    for i in range(3): a += quader(.15, .02, .26, 'weiss', 0, 0, ['#d08a20', '#c86a10', '#a84808'][i]).stoff('licht').t((i - 1) * .19, .124, 1.72)
    if nah(): a += sum((quader(.15, .09, .30, 'metall', .02, 2, '#ffc850', g=1.0).r(0, 8 * i - 10, 0).t(-.92 + .17 * (i % 3) + .08 * (i // 3), .045 + .09 * (i // 3), 1.35) for i in range(5)), M())
    # Blasebalg
    bx = 1.18; a += latte((bx - .02, 0, -.32), (bx - .02, .46, -.32), .10, .10, HOLZ) + latte((bx - .02, 0, .32), (bx - .02, .46, .32), .10, .10, HOLZ) + latte((.80, .50, 0), (bx - .12, .50, 0), .09, .09, EIS2, stoff='eisen', g=.4)
    U = np.array([(.0, -.05), (.12, -.20), (.42, -.26), (.62, -.16), (.62, .16), (.42, .26), (.12, .20), (0, .05)]); br = lambda c: platte(U, .035, .006, 'eiche', c).r(-90, 0, 0); a += br(HOLZ).t(bx - .14, .44, 0)
    a.teil(br(HOLZ2).r(0, 0, 16).t(bx - .14, .52, 0) + latte((bx + .40, .70, 0), (bx + .82, .86, 0), .05, .045, HOLZ2, (0, 0, 1)), (bx - .14, .50, 0), pendelt(8, 6, (0, 0, 1)))
    a.teil(sum((platte(U * [1 - .03 * i, 1 - .05 * (i % 2)], .022, 0, 'leder', '#a8643c').r(-90, 0, 0).r(0, 0, 3.6 * i + 1).t(bx - .14, .47 + .008 * i, 0) for i in range(int(je(voll=5, pc=4, q=3, pcf=1, qf=1)))), M()), (bx - .14, .47, 0), pendelt(5, 6, (0, 0, 1)))
    if nah(): EN_ = EN.schaufel((-.95, .05, .62), (-.78, 1.18, .30), (.3, 0, 1)); a += EN_; a += TE.haken(.05) .t(.52, 1.52, .55) if False else M(); a += GR.haufen(40, .42, .34, .26, (.05, .10), 9).t(-1.05, 0, -.10)
    funken(a, [(-.1, .7, .9), (.15, .6, .95), (0, .3, 1.5), (.1, .25, 1.7)], .014, '#ffe070', 'flamme', .9, 4)


@modell('Fossilienwand', 'Fossilienwand', 'Gestein', stufen=2, ao=.5, note='Riesenammonit, Urfisch und Trilobiten, Laterne schwingt am Gerüst')
def fossil(a):
    W, H = 2.5, 1.9; g = np.random.default_rng(4); rz = lambda x, y: .035 * np.sin(x * 3 + y) + .025 * np.sin(y * 7 + 2 * x) + .018 * np.sin(11 * x - 4 * y)
    a += brocken((W / 2, H / 2, .30), 810, 34, 15, 8, .10, (.90, 1.0), .03, '#8c8078', '#5c5650', stoff='stein').t(0, H / 2 - .05, -.32) if nah() else fels((W / 2, H / 2, .34), 810, 12, '#8c8078', FELS2, .08).t(0, H / 2 - .05, -.30)
    R0 = .52; cx, cy = -.68, 1.06; n = int(je(voll=170, pc=64, q=30, pcf=18, qf=14)); t = np.linspace(0, 1, n); A = t * 3.1 * TAU; r = .045 * (R0 / .045) ** t; P = np.stack([cx + np.cos(A) * r, cy + np.sin(A) * r, .06 + .02 * t], 1); rk = lambda s: np.interp(s, np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))] / np.linalg.norm(np.diff(P, axis=0), axis=1).sum(), .018 + .135 * (r / R0)) * (1 + (.10 * np.sin(s * 210) if S.art == 'voll' else 0))
    a += scheibe_(R0 * 1.16, '#5c5450').t(cx, cy, .02); m = rohr(P, rk, n_(14, 8, 5), 'knochen', '#ffe2b0'); m.P[:, 2] = .05 + (m.P[:, 2] - .05) * .75; a += m
    if nah():
        for k in range(int(je(voll=34, pc=18, q=0))): s = .42 + .58 * k / je(voll=34, pc=18, q=1); w = s * 3.1 * TAU; q = .045 * (R0 / .045) ** s; d = .020 + .135 * q / R0; a += rohr([(cx + np.cos(w) * (q - d * .85), cy + np.sin(w) * (q - d * .85), .06), (cx + np.cos(w) * q, cy + np.sin(w) * q, .06 + d * .82), (cx + np.cos(w) * (q + d * .85), cy + np.sin(w) * (q + d * .85), .06)], .011 * (q / R0) ** .5 + .003, n_(6, 4, 3), 'knochen', '#fff4d8')
    # Urfisch
    fx, fy = .72, 1.40; S0 = lambda u: np.stack([fx - .48 + .92 * u, fy + .05 * np.sin(u * 4 - .6), .05 + 0 * u], -1); a += rohr(S0(np.linspace(0, 1, int(je(voll=24, pc=12, q=6, pcf=5, qf=4)))), lambda u: .020 * (1.1 - .7 * u), n_(8, 6, 4), 'knochen', '#ffe8c0'); a += platte(np.array([(-.02, 0), (-.20, .17), (-.42, .10), (-.52, -.02), (-.40, -.13), (-.18, -.15)]), .05, .012, 'knochen', '#ffdca8', woelb=.02).t(fx - .44, fy - .03, .02) + kugel(.032, n_(12, 8, 6), 'weiss', '#3a2a26').s_(1, 1, .6).t(fx - .74, fy + .02, .080)
    z = int(je(voll=17, pc=12, q=7, pcf=0, qf=0))
    for i in range(z):
        u = .06 + .80 * i / max(1, z - 1); p = S0(np.array(u)); l = .23 * np.sin(np.pi * (u * .86 + .12)) ** .8 + .02
        for s in (-1, 1): a += rohr([p, p + [.035, s * l * .55, .020], p + [.10, s * l, .0]], lambda q: .0085 * (1 - .6 * q), n_(6, 4, 3), 'knochen', '#fff0d0')
    a += sum((rohr([(fx + .43, fy + .0, .05), (fx + .62, fy + k * .075, .06)], lambda q: .010 * (1.2 - .8 * q), n_(6, 4, 3), 'knochen', '#ffe8c0') for k in ((-3, -2, -1, 1, 2, 3) if nah() else (-3, 3))), M())
    # Trilobiten, Farn
    for i, (x, y, s, w) in enumerate(((.42, .66, .20, 20), (.95, .55, .15, -35), (-.02, .42, .13, 70))[:3 if nah() else 1]):
        k = int(je(voll=9, pc=7, q=4, pcf=2, qf=2)); q = platte(np.stack([np.cos(np.linspace(0, np.pi, 11)) * .62, np.sin(np.linspace(0, np.pi, 11)) * .46 + .42], 1) * s, .22 * s, .05 * s, 'knochen', '#ffdca8', woelb=.12 * s) + sum((rohr([(-.56 * s * (1 - .07 * j), (.34 - j * 1.1 / k) * s, 0), (0, (.40 - j * 1.1 / k) * s, .26 * s), (.56 * s * (1 - .07 * j), (.34 - j * 1.1 / k) * s, 0)], .55 * s / k, n_(6, 5, 3), 'knochen', ['#ffe8c0', '#f4cf98'][j % 2]) for j in range(k)), M()); a += q.r(0, 0, w).t(x, y, .03)
    if nah():
        F = spline([(-1.02, .22, .03), (-.80, .45, .05), (-.40, .58, .04)], 6); a += rohr(F, .008, 5, 'kohle', '#4a4a56')
        for i in range(int(je(voll=22, pc=14, q=8))): t_ = (i // 2 + .5) / (je(voll=22, pc=14, q=8) / 2); p = bei(F, t_); s = 1 if i % 2 else -1; d = norm(a3([.5 * s * .8 + .35, .55 * -s + .30, 0])); a += platte(np.array([(0, -.012), (.09, -.02), (.17, 0), (.09, .02), (0, .012)]) * (1.15 - .5 * t_), .012, 0, 'kohle', '#565664').r(0, 0, np.degrees(np.arctan2(d[1], d[0]))).t(p[0], p[1], .045)
    # Gerüst, Laterne, Werkzeug
    for x in (-1.32, 1.32): a += latte((x, -.05, .20), (x, 2.12, -.10), .10, .10, HOLZ, (1, 0, 0))
    a += latte((-1.42, 2.02, -.06), (1.42, 2.02, -.06), .11, .09, HOLZ2)
    if nah(): a.teil(laterne_().t(1.02, 1.98, .06), (1.02, 1.98, .06), pendelt(7, 3, (0, 0, 1))); a += GR.stempel((-.2, .10, .62), (.62, .10, .74), .10, .10, HOLZ, 5) if False else M(); a += EN.hacke((-1.12, .06, .58), (-1.34, 1.02, .22)); a += latte((.20, .03, .55), (.44, .03, .62), .025, .025, HOLZ2) + quader(.10, .03, .06, 'seil', 0, 0, '#ffe8b8').r(0, -16, 0).t(.50, .03, .64)
    a += steine([(.75, .08, .22, .22, .13, .18), (-.60, .06, .26, .20, .10, .16), (1.05, .06, .42, .13, .09, .12), (0, .05, .30, .16, .08, .13)], 830)


def scheibe_(r, c): return platte(kreis2d(r, n_(40, 22, 11)), .03, .008, 'stein', c)
def laterne_(h=.24, r=.075):
    m = GR.kette(0, -.10, .045, .028, .005, EIS3) if S.art == 'voll' else rohr([(0, 0, 0), (0, -.11, 0)], .006, 4 / qn() if S.art == 'q' else 4, 'eisen', EIS2); m = m + dreh([(0, -.10), (.02, -.105), (r * 1.25, -.15), (r * 1.25, -.165), (0, -.165)][::-1], n_(14, 9, 6), 'eisen', EIS2, .4, hart=25) + dreh([(r * .85, -.165 - h), (r, -.165 - h * .5), (r * .85, -.165)], n_(14, 9, 6), 'weiss', '#ffd070').stoff('flamme') + dreh([(0, -.20 - h), (r * 1.2, -.20 - h), (r * 1.2, -.165 - h), (0, -.165 - h)], n_(14, 9, 6), 'eisen', EIS2, .4, hart=25)
    return m + sum((rohr([(np.cos(w) * r * 1.08, -.165, np.sin(w) * r * 1.08), (np.cos(w) * r * 1.08, -.17 - h, np.sin(w) * r * 1.08)], .007, n_(6, 4, 3), 'metall', MESSING, .9) for w in np.arange(4) * TAU / 4), M())


@modell('Grubenlok', 'Grubenlok', 'Technik', stufen=2, ao=.5, note='Dampft im Leerlauf, Lampe flackert, Druckmesser zittert, Kessel bebt')
def lok(a):
    for z in (-.36, .36):   # Gleis
        a += latte((-1.70, .075, z), (1.70, .075, z), .05, .07, EIS3, stoff='eisen', g=.6)
    for i in range(int(je(voll=8, pc=8, q=6, pcf=4, qf=3))): x = -1.55 + 3.1 * i / (je(voll=8, pc=8, q=6, pcf=4, qf=3) - 1); a += latte((x, .02, -.58), (x, .02, .58), .17, .07, [HOLZ, DUNKEL][i % 2], (0, 1, 0))
    for x in (-.82, 0, .82):
        for s in (-1, 1): a += rad(.21, .06, 8, 3, EIS2, spur=.245).r(0, 0 if s < 0 else 180, 0).r(0, 90, 0).t(x, .32, s * .365)
    a += quader(2.35, .13, .66, 'eisen', .015, 0, EIS2, g=.35).t(0, .52, 0) + quader(.10, .24, .78, 'eisen', .015, 2, ROT, g=.3).t(1.22, .50, 0) + quader(.10, .24, .78, 'eisen', .015, 2, ROT, g=.3).t(-1.22, .50, 0)
    for x in (1.27, -1.27):
        for s in (-1, 1): a += dreh([(0, .09), (.075, .08), (.085, .055), (.03, .04), (.03, 0)][::-1], n_(16, 9, 6), 'eisen', EIS3, .5).r(0, 0, -90 if x > 0 else 90).t(x, .50, s * .26)
    K = dreh([(0, 1.16), (.30, 1.13), (.335, 1.08), (.335, .02), (.29, 0), (0, 0)], n_(40, 20, 11), 'lack', PETROL, .35, hart=35).r(0, 0, -90).t(-.10, .95, 0)
    for x in (.02, .40, .78, 1.0): K = K + ring(.342, 0, .016, MESSING, g=.95, z=6).r(0, 0, 90).t(x, .95, 0)
    K = K + dreh([(0, .05), (.10, .045), (.12, .01), (.12, 0)][::-1], n_(20, 11, 7), 'metall', MESSING, .95).r(0, 0, -90).t(1.06, .95, 0) + (bolz_([(1.07, .95 + np.cos(w) * .245, np.sin(w) * .245) for w in np.arange(10) * TAU / 10], .018) if nah() else M())
    K = K + dreh([(.20, .50), (.17, .52), (.11, .40), (.095, .10), (.13, 0)][::-1] if False else [(.13, 0), (.095, .10), (.105, .36), (.18, .50), (.185, .54), (.12, .54), (.08, .30)], n_(26, 14, 8), 'eisen', EIS2, .4, hart=30).t(.80, 1.24, 0) + ring(.185, 1.77, .014, MESSING, g=.95).t(.80, 0, 0); K = K + dreh([(.15, 0), (.15, .10), (.11, .17), (.04, .20), (0, .20)], n_(22, 12, 7), 'metall', MESSING, .95).t(.36, 1.26, 0)
    a.teil(K, (.4, .6, 0), Motion('starr', bob=.006, bob_c=24)) if nah() else a.__iadd__(K)
    # Führerstand
    a += quader(.72, .50, .70, 'lack', .02, 0, PETROL, g=.3).t(-.66, .84, 0)
    for sx in (-1.0, -.32):
        for s in (-1, 1): a += rohr([(sx, 1.06, s * .32), (sx, 1.62, s * .32)], .022, n_(8, 6, 4), 'metall', MESSING, .95)
    a += flaeche(lambda u, v: np.stack([-1.12 + .92 * u, 1.62 + .10 * np.sin(np.pi * v), -.42 + .84 * v], -1), n_(4, 3, 2), n_(16, 8, 4), 'lack', ROT, .2, dick=.035); a += quader(.05, .46, .64, 'lack', .01, 1, PETROL2, g=.3).t(-.30, 1.30, 0) if False else M()
    a += quader(.30, .06, .46, 'leder', .02, 2, '#b06a40').t(-.92, 1.12, 0) + quader(.07, .34, .46, 'leder', .02, 1, '#b06a40').r(0, 0, 8).t(-1.05, 1.28, 0)
    if nah():
        TE.uhr(a, (-.30, 1.30, .14), .075, -90) if S.art != 'q' else None; a += rohr([(-.36, 1.05, -.12), (-.46, 1.36, -.12)], .012, 6, 'eisen', EIS3, .5) + kugel(.028, n_(10, 7, 5), 'lack', ROT, .4).t(-.46, 1.38, -.12) + rohr([(-.36, 1.05, -.02), (-.42, 1.28, -.02)], .012, 6, 'eisen', EIS3, .5) + kugel(.024, n_(10, 7, 5), 'metall', MESSING, 1.0).t(-.42, 1.30, -.02)
        a += rohr(spline([(.02, 1.20, .30), (.50, 1.24, .31), (.95, 1.10, .30), (1.0, .80, .30)], 3), .020, n_(8, 6, 4), 'metall', '#d8784c', .9); a += GR.haufen(26, .30, .26, .20, (.04, .08), 12).t(-1.0, 1.02, 0) if False else M()
        a.teil(rohr([(-.05, .32, .43), (.82, .32, .43)], .022, n_(8, 6, 4), 'eisen', EIS3, .5) + sum((kugel(.035, n_(10, 7, 5), 'metall', MESSING, .9).t(x, .32, .44) for x in (-.05, .82)), M()), (.4, .32, .43), Motion('starr', bob=.004, bob_c=24))
    a += dreh([(0, .02), (.10, .02), (.115, .05), (.115, .16), (.07, .20), (0, .20)][::-1] if False else [(0, 0), (.08, 0), (.12, .06), (.13, .17), (.115, .175), (.105, .16)], n_(22, 12, 7), 'metall', MESSING, .95).r(0, 0, -90).t(1.02, 1.40, 0); li = dreh([(0, .03), (.07, .024), (.105, 0)][::-1], n_(18, 10, 6), 'weiss', '#fff0b8').stoff('licht').r(0, 0, -90).t(1.165, 1.40, 0); a.teil(li, (1.165, 1.40, 0), flackert(.04, 8)) if nah() else a.__iadd__(li)
    a += latte((.98, 1.24, 0), (1.06, 1.32, 0), .05, .05, EIS2, (0, 0, 1), 'eisen'); TE.dampf(a, (.80, 1.82, 0), 1.0, .11, 4, 4)
def bolz_(P, r): return sum((kugel(r, n_(8, 5, 4), 'metall', MESSING, .9).s_(.6, 1, 1).t(*p) for p in P), M()) if S.art != 'q' else M()


@modell('Sinterbecken', 'Sinterbecken', 'Gestein', stufen=2, ao=.5, note='Leuchtendes Wasser rinnt über Terrassen, Ringe breiten sich aus, Blindfisch zieht Kreise')
def sinter(a):
    def becken(x, z, y, r, h, s, sd):
        n = int(je(voll=56, pc=28, q=14, pcf=11, qf=8)); g = np.random.default_rng(sd); p = g.uniform(0, TAU, 3); m = dreh([(r * 1.18, -.12), (r * 1.10, h * .4), (r * 1.06, h * .86), (r * 1.01, h), (r * .95, h * .97), (r * .91, h * .80), (r * .80, h * .62), (0, h * .55)], n / qn(), 'stein', '#e8d4b4', hart=60, mod=lambda t, yy: 1 + .07 * np.sin(3 * t + p[0]) + .04 * np.sin(7 * t + p[1]) + (.012 * np.sin(23 * t) if S.art == 'voll' else 0), streu=.03); m = m.s_(1, 1, s); faerbe(m, lambda P, N: .62 + .46 * np.clip(P[:, 1] / h, 0, 1)); w = dreh([(0, h * .90), (r * .95, h * .90)][::-1], n / qn(), 'weiss', '#0e6672', mod=lambda t, yy: 1 + .07 * np.sin(3 * t + p[0]) + .04 * np.sin(7 * t + p[1])).stoff('aqua').s_(1, 1, s); faerbe(w, lambda P, N: .22 + 1.0 * np.clip(np.hypot(P[:, 0], P[:, 2] / s) / (r * .9), 0, 1) ** 2); return (m + w).t(x, y, z)
    a += becken(-.15, -.30, .30, .86, .32, .80, 1) + becken(.62, .42, .10, .62, .26, .86, 2) + becken(-.62, .58, 0, .56, .20, .84, 3) + (becken(.10, 1.02, -.04, .38, .15, .8, 4) if nah() else M())
    for i, (x, z, r, h) in enumerate(((-1.02, -.42, .20, 1.15), (.78, -.62, .24, 1.50), (1.02, -.28, .14, .75), (-.62, -.92, .17, .85), (1.22, .30, .10, .48), (-1.16, .30, .11, .52), (.40, -.98, .12, .58))[:7 if nah() else 3]): a += tropfstein(r, h, 40 + i, ('#8a745c', '#cdb494', '#fff0d4')).t(x, -.02, z)
    a += fels((1.15, .10, 1.0), 45, 13, '#8c7c6c', FELS2, .10, 1.8).t(0, -.02, .15)
    # Überläufe
    for p, q in (((.30, .60, .15), (.44, .30, .36)), ((-.45, .60, .28), (-.55, .18, .42)), ((.42, .33, .92), (.22, .10, 1.0))):
        p, q = a3(p), a3(q); s = flaeche(lambda u, v, p=p, q=q: p * (1 - v[..., None]) + q * v[..., None] + np.stack([(u - .5) * .16, .05 * np.sin(np.pi * v), .06 * np.sin(np.pi * v)], -1), n_(6, 4, 2), n_(12, 6, 3), 'weiss', '#36a0aa').stoff('aqua'); a.teil(s, tuple(p), pulst(.04, 10, sy=.3)) if nah() else a.__iadd__(s)
    if nah():
        for i, (x, y, z, r) in enumerate(((-.15, .598, -.30, .45), (.62, .342, .42, .30), (-.62, .190, .58, .28))):
            for k in range(2): a.teil(ring(r, 0, .008, '#d8ffff', 'weiss', n=(33, 19, 11), oval=.82, z=4).stoff('aqua').t(x, y, z), (x, y, z), Motion('starr', smin=.08, smax=1.4, s_c=2 + i, ph=k / 2 + i * .2))
        f = kugel(1, n_(14, 9, 6), 'weiss', '#fff4ec').s_(.035, .028, .095) + platte(np.array([(0, 0), (.05, .05), (.04, 0), (.05, -.05)]), .006, 0, 'weiss', '#ffd0c0').r(0, 90, 0).t(0, 0, -.085); a.teil(f.r(0, 90, 0).t(-.15, .605, .02), (-.15, .605, -.30), dreht(1, (0, 1, 0))); glimm(a, [(-.2, .8, -.2), (.6, .5, .4), (-.6, .4, .6), (.1, .7, -.5)], gr=.012, h=.5, seed=9)
    a += GR.druse([(-.98, .05, .72, .05, .34, 20, -60), (-1.05, .05, .62, .04, .24, 35, -90), (1.18, .05, .72, .05, .30, 25, 60)], 6, 'lila', LIF) if nah() else M()


@modell('Edelsteinbaum', 'Edelsteinbaum', 'Pflanzen', stufen=2, ao=.6, note='Goldene Zweige, geschliffene Blätter in vier Farben, Früchte pendeln')
def edelbaum(a):
    g = np.random.default_rng(12); pf = [(0, -.1, 0), (.12, .45, .06), (-.10, .95, .02), (.06, 1.45, -.06)]; GO = '#d8963c'; a += stamm(pf, [.24, .17, .14, .08], 12, 'metall', GO, wurzel=1.3, wh=.4, seed=3, rille=.10, mat='atlas', moos=None); a += fels((.72, .22, .64), 51, 12, FELS, FELS2, .09).t(0, .02, 0)
    Z = [(np.cos(w) * r, y, np.sin(w) * r) for w, r, y in ((.3, .85, 1.55), (1.5, .75, 1.80), (2.6, .88, 1.60), (3.7, .78, 1.85), (4.8, .86, 1.58), (5.7, .62, 2.05), (.9, .34, 2.25), (3.1, .28, 2.35))]; F = [('#5ff0e8', 'aqua'), ('#c07aff', 'lila'), ('#6aff9e', 'gruen'), ('#ff7a92', 'glanz')]; nb = int(je(voll=34, pc=24, q=12, pcf=7, qf=5))
    A0 = spline(a3(pf), 6)
    for i, z in enumerate(Z[:8 if nah() else 6]):
        b = bei(A0, .62 + .045 * i); z = a3(z); P = spline(np.stack([b, b * .5 + z * .5 + [0, .16, 0], z]), 5); a += rohr(P, lambda t: .055 * (1 - t) ** .8 + .010, n_(8, 6, 4), 'metall', GO, .9); L = M(); 
        for k in range(nb):
            t = .30 + .70 * (k + .5) / nb; p = bei(P, t); w = k * 2.4 + i; d = norm(a3([np.cos(w), .35 + .3 * np.sin(k), np.sin(w)])); l = g.uniform(.15, .24) * (je(voll=1, pc=1, q=1.25) if nah() else 2.0); q = p + d * .13; c, mt = F[(i + (k % 5 == 0)) % 4]
            if S.art in ('voll', 'pc'): a += rohr([p, q], .006, 3 if S.art == 'pc' else 5, 'metall', GO, .9, zu=False)
            V = dreh([(0, -.5), (.27, -.06), (.17, .20), (0, .5)], je(voll=6, pc=4, q=4, pcf=4, qf=4) / qn(), 'weiss', c, hart=5, streu=.12).s_(l, l * 1.25, l * .5).r(90, 0, 0).r(0, np.degrees(np.arctan2(d[0], d[2])), 0).t(*(q + d * l * .55)); L = L + V.stoff(mt)
        a.teil(L, tuple(b), pendelt(1.6, 2 + i % 3, (z[2], 0, -z[0]), ph=i * .3)) if nah() else a.__iadd__(L)
    for k in range(int(je(voll=9, pc=8, q=5, pcf=0, qf=0))):
        z = a3(Z[k % 6]) * [.8, 1, .8] - [0, .04, 0]; c, mt = F[k % 4]; q = kugel(.055, n_(12, 8, 6), 'weiss', ['#ffe07a', '#ffd050'][k % 2], hart=10) if False else dreh([(0, -.075), (.055, -.01), (.040, .035), (0, .045)], 6 / qn() if S.art == 'q' else 6, 'weiss', '#ffe070', hart=5).stoff('licht'); a.wiege(rohr([z, z - [0, .20, 0]], .004, 3, 'metall', GO, .9, zu=False) + q.t(*(z - [0, .25, 0])), tuple(z), 9, 3 + k % 2, (np.cos(k), 0, np.sin(k)), ph=k * .3 % 1)
    glimm(a, [(.5, 1.9, .4), (-.6, 1.8, .2), (.1, 2.4, -.3), (-.2, 1.5, .7)], c='#fff0b0', mat='flamme', gr=.012, h=.5, seed=4); a += GR.druse([(.52, .1, .30, .05, .26, 25, 60), (-.50, .1, .26, .045, .22, 30, -70), (.10, .1, .55, .04, .18, 35, 10)], 8, 'aqua', AQF) if nah() else M()


@modell('Koboldtuer', 'Koboldtür', 'Bauten', stufen=2, ao=.45, note='Augen blinzeln hinter dem Fensterchen, Laterne schaukelt, Rauch aus dem Ofenrohr')
def kobold(a):
    a += fels((.95, .72, .55), 61, 18, FELS, FELS2, .08).t(0, .42, -.28); a += steine([(.82, .16, .18, .28, .24, .24), (-.80, .14, .16, .26, .22, .25), (.55, .07, .46, .15, .10, .12), (-.60, .07, .44, .14, .10, .13)], 63)
    k = int(je(voll=5, pc=5, q=3, pcf=1, qf=1))
    for i in range(k): x0, x1 = -.30 + .60 * i / k, -.30 + .60 * (i + 1) / k; xs = np.linspace(x0 + .003, x1 - .003, 5); a += platte(np.r_[np.array([(x0 + .003, .05), (x1 - .003, .05)]), np.stack([xs[::-1], .38 + np.sqrt(np.maximum(0, .305 ** 2 - xs[::-1] ** 2)) * 1.05], 1)], .05, .006 if S.art == 'voll' else 0, 'lack', ['#c8503a', '#b8402e', '#d86044'][i % 3], .15).t(0, 0, .26)
    n = int(je(voll=11, pc=11, q=7, pcf=5, qf=4))
    for i in range(n): w = np.pi * (i + .5) / n; a += brocken((.075 * 11 / n, .070, .10), 70 + i, je(voll=8, pc=6, q=8), 12, 4, .06, c=['#a89684', '#8c7c6e', '#c0ae98'][i % 3], nmin=2).r(0, 0, np.degrees(w) - 90).t(np.cos(w) * .385, .37 + np.sin(w) * .40, .25)
    for s in (-1, 1): a += brocken((.075, .17, .10), 90 + s, je(voll=8, pc=6, q=8), 12, 4, .06, c='#94846f', nmin=2).t(s * .385, .18, .25)
    a += platte(kreis2d(.095, n_(20, 12, 7)), .012, 0, 'weiss', '#ffcf70').stoff('flamme').t(0, .47, .305) + ring(.10, 0, .018, MESSING, g=.95, n=(27, 15, 9)).r(90, 0, 0).t(0, .47, .318) + kugel(.026, n_(12, 8, 5), 'metall', MESSING, 1.0).t(.20, .33, .335)
    if nah():
        for s in (-1, 1): a.teil((kugel(.026, n_(12, 8, 6), 'weiss', '#fffbe0').s_(1, 1.1, .5) + kugel(.013, n_(8, 6, 5), 'weiss', '#20140c').s_(1, 1.2, .6).t(0, 0, .010)).t(s * .034, .468, .322), (s * .034, .468, .322), Motion('starr', osc=16, osc_c=2, axis=(0, 1, 0), bob=.004, bob_c=3))
        a += sum((latte((-.27, y, .318), (-.04, y, .318), .035, .012, EIS2, stoff='eisen', g=.4) for y in (.16, .60)), M()); a += rohr(spline([(.40, .80, .30), (.50, .92, .38), (.62, .92, .42), (.66, .86, .42)], 3), .014, 6, 'eisen', EIS2, .4); a.teil(laterne_(.13, .045).t(.66, .86, .42), (.66, .86, .42), pendelt(8, 3, (0, 0, 1)))
        a += quader(.52, .07, .24, 'stein', .015, 0, '#a89684').t(0, .035, .44) + quader(.40, .018, .22, 'samt', .004, 0, PETROL).t(0, .012, .72)
        for s in (-1, 1): a += (dreh([(.036, .13), (.034, .05), (.03, .02)][::-1], n_(12, 8, 5), 'leder', '#a86a3c') + kugel(1, n_(12, 8, 5), 'leder', '#a86a3c').s_(.036, .030, .062).t(0, .026, .034) + ring(.037, .13, .008, '#ffe0a8', 'leder', n=(17, 11, 7))).r(0, s * 12, 0).t(-.34 + s * .045, 0, .56)
        a += quader(.30, .12, .03, 'eiche', .006, 0, HOLZ2).r(0, 0, -4).t(0, .93, .30) + sum((quader(.045, .012, .008, 'metall', 0, 0, MESSING, g=.9).r(0, 0, [70, -60, 80, 50][i]).t(-.09 + .06 * i, .93, .318) for i in range(4)), M())
    a += dreh([(.055, 0), (.055, .42), (.09, .43), (.10, .46), (0, .54)], n_(14, 9, 6), 'eisen', EIS2, .4, hart=30).t(-.42, .95, -.25); rauch(a, (-.42, 1.55, -.25), .055, .8, int(je(voll=3, pc=3, q=2)), 2, '#cfcad8', 1.9)
    if nah(): FP = [(.30 + .10 * i, .02, .52 - .07 * i, .15 - .03 * (i % 2), .06, 12, 60 * i) for i in range(3)]; b = a; [FE_pilz(b, *p, i) for i, p in enumerate(FP)]


def FE_pilz(a, x, y, z, h, r, ne, ri, i): a += (dreh([(r * .36, 0), (r * .26, h * .5), (r * .24, h)], n_(9, 6, 4), 'pilz', '#e8dcc8') + dreh(spline([(r, h - .01), (r * .92, h + r * .25), (r * .5, h + r * .62), (0, h + r * .74)], 3), n_(16, 9, 6), 'weiss', AQ, hart=180).stoff('aqua') + dreh([(0, h - .004), (r, h - .01)][::-1], n_(16, 9, 6), 'lamelle', '#54c8c0').stoff('aqua')).r(ne * np.cos(ri), 0, ne * np.sin(ri)).t(x, y, z)

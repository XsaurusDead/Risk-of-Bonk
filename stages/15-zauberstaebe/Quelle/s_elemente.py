"""Stäbe der Elemente: Eis, Feuer, Blitz, Gift und Wasser."""
from stabteile import *
from s_holz import aus, ri, kralle


def y3(v): return np.stack([0 * v, v, 0 * v], -1)
def s3(v): return np.stack([1 + 0 * v, v, 1 + 0 * v], -1)
def flocke(r, c0='#5ab8f0', c1='#e8fcff', b=.011):
    """Sechsarmiger Schneekristall in der Ebene x/z."""
    m = facetten([(0, -b * .9, 0), (r * .16, 0, 0), (0, b * .9, 0)], 6, c0, c1, seed=2)
    def stab(p, d, l, s, i): return setz(facetten([(0, 0, 0), (s, l * .12, 0), (s * .8, l * .82, 0), (0, l, 0)], 4, c0, c1, seed=i), p, d).s_(1, .75, 1)
    for i in range(6):
        w = i * TAU / 6; m = m + stab(ri(w, r * .08), ri(w), r * .92, b, i)
        for j, (t, l) in enumerate([(.36, .24), (.58, .30), (.78, .17)]):
            for q in (1, -1): m = m + stab(ri(w, r * t), ri(w + q * 1.02), r * l, b * .72, i * 7 + j)
    return m


@stab('Eisbruch', 'Eisbruch', '#9cefff', note='Klares Eis, aus dem Silber herausgewachsen. Der große Kristall zerspringt beim Laden in schwebende Splitter, dazwischen dreht sich eine Schneeflocke.')
def _(a):
    pr = [(.098, -.62), (.112, -.48), (.120, -.26), (.118, .0), (.104, .22), (.098, .34)]; R = rad(pr); a += gl(schaft(pr, 'eis', '#5a9ad8', 40, mod=lambda w, y: 1 + .045 * np.abs(np.cos(4 * w)) - .02), .55)
    for i in range(8): w = (i + .5) * TAU / 8; a += rohr(kurve([ri(w, R(y) * .985, y) for y in (-.40, -.25, -.08, .08, .18)], 3), lambda t: .0065 * np.sin(np.pi * np.clip(t, .06, .94)) + .001, 6, 'metall', SI, 1.0)
    a += zierband(-.50, -.42, .118, .121, SI) + zierband(.21, .30, .112, .106, SI) + knauf(-.55, .106, SI) + setz(facetten([(0, 0, 0), (.060, .02, 0), (.052, .05, 1), (0, .095, 1)], 6, '#2a80d0', '#d8f8ff', seed=5), (0, -.645, 0), (0, -1, 0))
    for i in range(6): w = i * TAU / 6; a += me(dorn(kurve([ri(w, .100, .28), ri(w, .112, .36), ri(w, .088, .48), ri(w, .074, .60)]), .017, .002, 9, 'metall', (SI, '#ffffff'), 3, rille=0), '#ffffff')
    # Schaft: gedrehte Eissäule mit eingeschlossenem Licht, darauf wachsende Kristalle
    n = 11; yy = np.linspace(.32, 1.94, n); rr = np.interp(yy, [.32, .8, 1.4, 1.94], [.082, .062, .056, .070]); a += facetten([(rr[i] * (1 + .10 * (i % 2)), yy[i], i) for i in range(n)], 7, '#1c5aa8', '#b8f0ff', 'eis', seed=8, streu=.24)
    g = np.random.default_rng(4)
    for i in range(je(voll=20, pc=16, q=9)): t = (i + .5) / je(voll=20, pc=16, q=9); y = .50 + t * 1.36; w = i * 2.4; r = float(np.interp(y, yy, rr)); k = f'Wuchs{i % 4}'; d = ri(w, .42 + .2 * g.random(), 1); m = spitze(ri(w, r * .55, y), d, .15 + .10 * g.random(), .022 + .012 * g.random(), 6, ('#2a78c8', '#d8f8ff'), 'eis', 'leucht', i + 3, ringe=3); a += m
    for i, y in enumerate([.72, 1.22, 1.72]): a += ringe(y, float(np.interp(y, yy, rr)) + .012, .009, .013, SI, art='kordel') + sum(tropfenstein(.012, .040, 6, ('#1a70d0', '#c8f4ff'), j).t(*ri(j * TAU / 3 + i, float(np.interp(y, yy, rr)) + .026, y)) for j in range(3))
    # Fassung aus Silbereis
    a += me(dreh(spline([(.066, 1.86), (.090, 1.93), (.096, 1.99), (.062, 2.02), (0, 2.02)], je(voll=5, pc=3, q=1)), 32, 'metall', SI, mod=lambda w, y: 1 + .06 * np.cos(6 * w)), SI) + ringe(1.875, .070, .011, .014, SI, art='perl')
    a.kn('Kern', (0, 2.24, 0), auf=dict(t=(0, .02, 0), s0=1, s=1.08), ruhe=dict(t=[((0, .006, 0), 2, 0)]), dreh=((0, 1, 0), .04, .4, 1.2, 3), stoss=dict(s=1.25)); a.teil(facetten([(0, 1.98, 0), (.046, 2.06, 0), (.066, 2.17, 1), (.056, 2.31, 2), (.026, 2.43, 3), (0, 2.535, 3)], 6, '#1468d8', '#9aecff', seed=6) + schein((0, 2.24, 0), .22, '#58c8ff', (0, 0, 1)) + schein((0, 2.24, 0), .22, '#58c8ff', (1, 0, 0)), 'Kern')
    # Hülle aus neun Splittern: liegt an, zerspringt beim Laden und kreist
    a.kn('Huelle', (0, 2.18, 0), dreh=((0, 1, 0), -.03, -.25, -.8, -2.2))
    for i in range(9):
        w = i * TAU / 9 + .2; o = i % 3; h = [.40, .30, .22][o]; y0 = [2.00, 1.99, 2.03][o]; r = [.074, .092, .084][o]; p = ri(w, r, y0 + h * .45); k = a.kn(f'Splitter{i}', p, 'Huelle', auf=dict(t=ri(w, .085 + .03 * o, .05 + .03 * o), r=[(aus(w), 14 + 6 * o), (ri(w, 0, 1), 25)]), ruhe=dict(t=[(ri(w, .008, .004), 2, i / 9)], r=[(aus(w), 2, 3, i / 9)]), stoss=dict(t=ri(w, .10, .06), r=[(aus(w), 30)]), von=.05 * i); a.teil(spitze(ri(w, r, y0), ri(w, .16 + .10 * o, 1), h, .034 - .004 * o, 6, ('#1c68c0', '#d8f8ff'), 'eis', 'leucht', i + 40, ringe=4), k)
    # Schneeflocken: große um den Kern, zwei kleine dahinter
    k0 = a.kn('Neige', (0, 2.16, 0), ruhe=dict(r=[((1, 0, 0), 5, 2, 0), ((0, 0, 1), 5, 2, .25)]), auf=dict(t=(0, .07, 0), s0=.74, s=1.12), stoss=dict(s=1.4, t=(0, .08, 0))); a.kn('Flocke', (0, 2.16, 0), k0, dreh=((0, 1, 0), .06, .4, 1.0, 2.6)); a.teil(flocke(.30).t(0, 2.16, 0), 'Flocke')
    for j, (y, r, u) in enumerate([(1.47, .125, .09), (.98, .115, -.08)]): k = a.kn(f'Flocke{j + 2}', (0, y, 0), auf=dict(s0=.86, s=1.2), dreh=((0, 1, 0), u, u * 6, u * 14, u * 30), stoss=dict(s=1.5)); m = flocke(r, b=.0075); a.teil(m.t(0, y, 0), k)


@stab('Feuerschwinge', 'Feuerschwinge', '#ff4b11', note='Zwei Phönixschwingen aus Glutfedern bergen das ewige Feuer. Geladen reißen sie auf, Flammen schlagen hoch und die Schweiffedern wehen am Schaft entlang.')
def _(a):
    pr = [(.098, -.62), (.110, -.46), (.122, -.22), (.114, .04), (.100, .22), (.094, .34), (.076, .50), (.070, .9), (.062, 1.4), (.062, 1.80), (.072, 1.94)]; R = rad(pr); g = schaft(pr, 'rinde', '#4a1c16', 40, mod=lambda w, y: 1 + .05 * np.cos(3 * w + y * 8) * np.clip((y - .4) * 5, 0, 1)); a += g
    a += wickel(-.40, .16, R, .066, .015, 'leder', '#a01c14', naht='#ffd070') + zierband(-.52, -.44, .116, .118, GO) + zierband(.19, .30, .112, .104, GO) + knauf(-.55, .100, GO) + setz(facetten([(0, 0, 0), (.052, .01, 0), (.056, .05, 1), (.030, .085, 2), (0, .115, 2)], 7, '#c01804', '#ffb040', seed=5), (0, -.625, 0), (0, -1, 0))
    for i in range(5): w = i * TAU / 5; a += me(dorn(kurve([ri(w, .092, -.60), ri(w, .110, -.66), ri(w, .078, -.73)]), .018, .002, 8, 'metall', (GO, '#fff0b0'), 3, rille=0), '#ffffff')
    for s in range(2): P = helix(.34, 1.92, lambda y: R(y) + .008, 2.4, n=je(voll=90, pc=56, q=26), ph=s / 2); a += rohr(P, lambda t: .013 * (.6 + .4 * np.sin(t * np.pi)), je(voll=9, pc=7, q=4) / S.q, 'metall', GO, 1.0)
    for i in range(7): y0 = .44 + i * .20; w0 = i * 2.3; a += adern(g, [(np.cos(w0 + t * .8) * .06, y0 + t * .17 + .016 * np.sin(t * 11 + i), np.sin(w0 + t * .8) * .06) for t in np.linspace(0, 1, 6)], ri(w0 + .4), .0075, '#ff5a10', tol=.03)
    # Federkragen am Schaft (Goldfedern) und Schweif, der nach hinten weht
    for j, y in enumerate([.42, 1.90]):
        for i in range(je(voll=9, pc=9, q=6)): n = je(voll=9, pc=9, q=6); w = (i + .5 * j) * TAU / n; k = a.kn(f'Kragen{j}_{i}', ri(w, R(y), y), auf=dict(r=[(aus(w), 26)]), ruhe=dict(r=[(aus(w), 3, 3, i / n)]), stoss=dict(r=[(aus(w), 20)])); a.teil(gl(feder(ri(w, R(y) * .9, y), ri(w, .20, 1), ri(w), .22, .070, ('#f08c14', '#ffd850'), '#fff0b0', -.10, n=je(voll=10, pc=8, q=4), seed=i, schlitz=1), .35), k)
    for i in range(3):
        w = -np.pi / 2 + (i - 1) * .75; p = ri(w, .066, 1.84); n = a.kette(f'Schweif{i}_', [p, p + ri(w, .045, -.16), p + ri(w, .055, -.36)], fn=lambda j, w=w, i=i: dict(ruhe=dict(r=[(aus(w), -4 - 3 * j, 3, i * .2 - j * .14), ((0, 1, 0), 5, 2, i * .2 - j * .1)]), auf=dict(r=[(aus(w), 14 - 4 * j)]), stoss=dict(r=[(aus(w), 26 - 8 * j)]))); a.entlang(gl(feder(p, ri(w, .16, -1), ri(w), .74 - .10 * abs(i - 1), .090, ('#d01404', '#ff9a18'), '#ffd870', .05, n=je(voll=26, pc=16, q=7), seed=i + 5, schlitz=4), .12), n, 1.0); q = p + ri(w, .095, -.68 + .10 * abs(i - 1)); a.teil(tropfenstein(.020, .075, 7, ('#e02a04', '#ffe060'), i).t(*q), n[-1])
    # Kelch
    a += me(dreh(spline([(.070, 1.92), (.092, 1.97), (.086, 2.03), (.052, 2.05), (0, 2.05)], je(voll=5, pc=3, q=1)), 32, 'metall', GO), GO) + ringe(1.925, .074, .012, .016, GO, art='kordel')
    # Schwingen: links und rechts je zehn Handschwingen und zwei Reihen Deckfedern, umschließen das Feuer
    for q in (1, -1):
        s = 'r' if q > 0 else 'l'; w0 = 0 if q > 0 else np.pi; A = A3(q * .070, 1.98, 0); k0 = a.kn('Schwinge' + s, A, auf=dict(r=[((0, 0, 1), -q * 20)]), ruhe=dict(r=[((0, 0, 1), -q * 2.2, 2, 0)]), extra={'Wirken': lambda p, q=q: dict(r=[((0, 0, 1), q * 34 * np.sin(np.clip(p * 1.5, 0, 1) * TAU) * (1 - p) ** .6)]), 'Zeichnen': lambda p, q=q: dict(r=[((0, 0, 1), -q * 5 * np.sin(TAU * p * 2))])})
        a.teil(me(rohr(kurve([A - A3(q * .02, 0, 0), A + A3(q * .055, .05, 0), A + A3(q * .085, .15, 0), A + A3(q * .075, .24, 0)]), lambda t: .022 * (1 - .72 * t), je(voll=12, pc=9, q=5) / S.q, 'metall', GO), GO) + auge_stein(A + A3(q * .072, .075, 0), (q, .1, 0), .017, ('#c01004', '#ffb060'), GO, 8), k0)
        n = 9
        for i in range(n):   # Fächer in Bogenform um die Achse: Feder i sitzt bei Winkel v
            v = (i / (n - 1) - .5) * 2.3; w = w0 + v; p = ri(w, .072, 2.00 + .02 * np.cos(v)); l = .50 - .13 * abs(v) / 1.15; k = a.kn(f'Feder{s}{i}', p, k0, auf=dict(r=[(aus(w), 23 + 10 * np.cos(v))]), ruhe=dict(r=[(aus(w), 2.2, 3, i * .09)]), stoss=dict(r=[(aus(w), 18)]), von=.03 * i); a.teil(gl(feder(p, ri(w, .30, 1), ri(w), l, .098, (['#c81404', '#e02a04', '#b00c04'][i % 3], '#ff8a10'), '#ffd870', -.42, n=je(voll=20, pc=13, q=6), seed=i + 11, schlitz=3), .12) + tropfenstein(.013, .05, 6, ('#ff5a08', '#fff080'), i).t(*(p + ri(w, .30 * l * .955 * .8 - .42 * l * .42, .62 * l) + ri(w, .10 * l + .012))), k)
        for i in range(6): v = (i / 5 - .5) * 1.9; w = w0 + v; p = ri(w, .082, 1.99); a.teil(gl(feder(p, ri(w, .42, 1), ri(w), .24 - .03 * abs(v), .074, ('#ff7a10', '#ffd040'), '#fff0b0', -.30, n=je(voll=12, pc=8, q=4), seed=i + 31, schlitz=1), .3), k0)
    # Ewiges Feuer
    a.kn('Glut', (0, 2.24, 0), auf=dict(t=(0, .03, 0), s0=1, s=1.12), ruhe=dict(s=[(.03, 3, 0)]), dreh=((0, 1, 0), .06, .5, 1.4, 3), stoss=dict(s=1.3)); a.teil(facetten([(0, 2.04, 0), (.050, 2.12, 0), (.070, 2.21, 1), (.050, 2.33, 2), (.020, 2.43, 3), (0, 2.51, 3)], 7, '#d82404', '#ffd850', seed=4) + schein((0, 2.24, 0), .23, '#ff5a10', (0, 0, 1)) + schein((0, 2.24, 0), .23, '#ff5a10', (1, 0, 0)), 'Glut')
    a.kn('Feuer', (0, 2.10, 0), auf=dict(s0=.62, s=1.2), ruhe=dict(s=[(.08, 5, 0)]), dreh=((0, 1, 0), -.05, -.25, -.6, -1.2), stoss=dict(s=(1.3, 1.7, 1.3))); a.teil(sum(flammen(ri(i * TAU / 5, .040, 2.07), ri(i * TAU / 5, .16, 1), .40 - .10 * (i % 2), .115, '#ff6a14', 2, 0, 3 + i) for i in range(5)), 'Feuer')


@stab('Donnerkeil', 'Donnerkeil', '#ffeb38', note='Sturmgerät der Zwerge: Kupferspule, Isolatoren und drei Elektroden. In ihrer Mitte schwebt ein goldener Blitz, geladen springen Lichtbögen über.')
def _(a):
    ST, S2, ME, KP = '#7a7a92', '#3a3848', '#e8b850', '#d87840'; pr = [(.100, -.60), (.112, -.46), (.120, -.24), (.112, .04), (.102, .24), (.100, .34)]; R = rad(pr); a += gl(schaft(pr, 'leder', '#2a2438', 36), .2) + wickel(-.38, .14, R, .054, .016, 'leder', '#322a48', naht='#e8c860')
    a += me(ringe(-.43, .124, .020, .034, ST, art='stufe'), ST) + zierband(-.54, -.47, .116, .118, ME) + me(ringe(.18, .118, .022, .030, ST, art='stufe'), ST) + zierband(.215, .30, .114, .110, ME) + me(ringe(.335, .110, .022, .032, ST, art='stufe'), ST) + knauf(-.55, .108, ST, stein=('#c88a08', '#fff890'))
    for i in range(6): w = i * TAU / 6; a += me(setz(kugel(.012, 8, 'metall', ME).s_(1, .6, 1), ri(w, .137, -.43), ri(w)) + setz(kugel(.012, 8, 'metall', ME).s_(1, .6, 1), ri(w, .131, .335), ri(w)), ME)
    # Spule: Glasrohr mit Glühfaden, Kupferdraht, vier Streben
    a += facetten([(.040, .36, 0), (.040, .98, 0)], 10, '#c89010', '#ffe860', seed=1, streu=.05); P = helix(.40, .95, .072, 13, n=je(voll=260, pc=150, q=66)); a += rohr(P, .0145, je(voll=8, pc=6, q=4) / S.q, 'metall', KP, 1.0)
    for i in range(4): w = i * TAU / 4 + .3; a += me(rohr(kurve([ri(w, .106, .36), ri(w, .113, .50), ri(w, .113, .84), ri(w, .104, .97)], 3), .0125, je(voll=9, pc=7, q=4) / S.q, 'metall', S2), S2) + me(ringe(0, .013, .004, .012, ME).t(*ri(w, .113, .56)) + ringe(0, .013, .004, .012, ME).t(*ri(w, .113, .78)), ME)
    a += me(ringe(.985, .104, .022, .030, ST, art='stufe'), ST) + me(ringe(1.02, .096, .012, .012, ME), ME)
    # Isolatoren aus glasierter Keramik, dazwischen laufen Rippen
    prf = [(.090, 1.02)]
    for i in range(6): y = 1.05 + i * .075; r = .092 - i * .004; prf += [(.054, y), (r * .92, y + .018), (r, y + .034), (r * .82, y + .044), (.052, y + .050)]
    a += gl(dreh(spline(prf, je(voll=3, pc=2, q=1)), 32, 'lack', '#4a3a78'), .8) + me(schaft([(.060, 1.49), (.052, 1.55), (.052, 1.70), (.066, 1.76), (.080, 1.80), (.084, 1.86), (.060, 1.90), (.036, 1.92), (0, 1.93)], 'metall', ST, 32), ST) + zierband(1.575, 1.665, .058, None, ME, rand=.010) + me(ringe(1.80, .084, .014, .018, ME, art='perl'), ME)
    for i in range(3): w = i * TAU / 3 + .5; a += me(rohr(kurve([ri(w, .104, .98), ri(w, .135, 1.10), ri(w, .118, 1.34), ri(w, .108, 1.56), ri(w, .078, 1.72)]), .0095, je(voll=8, pc=6, q=4) / S.q, 'metall', KP), KP)
    # Kreisel aus zwei Funkenrädern
    for j, (y, r, u) in enumerate([(1.62, .098, .15), (1.80, .118, -.12)]): k = a.kn(f'Rad{j}', (0, y, 0), dreh=((0, 1, 0), u, u * 7, u * 18, u * 36)); a.teil(me(platte(np.concatenate([[(np.cos(q) * rr, np.sin(q) * rr) for q, rr in [((i + .0) * TAU / 14, r), ((i + .42) * TAU / 14, r), ((i + .5) * TAU / 14, r * .84), ((i + .92) * TAU / 14, r * .84)]] for i in range(14)]), .012, .003, 'metall', ME).r(-90, 0, 0).t(0, y - .006, 0), ME), k)
    # Elektroden: drei Arme mit Kugelkopf, klappen auf
    for i in range(3):
        w = i * TAU / 3 + .1; A = ri(w, .066, 1.86); k0 = a.kn(f'Arm{i}', A, auf=dict(r=[(aus(w), 13)]), ruhe=dict(r=[(aus(w), 1.4, 2, i / 3)]), stoss=dict(r=[(aus(w), 16)]), von=.1 * i); B = ri(w, .188, 2.08); k1 = a.kn(f'Hand{i}', B, k0, auf=dict(r=[(aus(w), 16)]), ruhe=dict(r=[(aus(w), 1.6, 3, i / 3)]), stoss=dict(r=[(aus(w), 14)]), von=.15 + .1 * i)
        a.teil(me(rohr(kurve([A, ri(w, .130, 1.90), ri(w, .178, 1.98), B]), lambda t: .024 - .005 * t, je(voll=12, pc=9, q=5) / S.q, 'metall', ST), ST) + sum(setz(ringe(0, .026, .008, .010, ME), p, d) for p, d in ((ri(w, .118, 1.893), ri(w, 1, .35)), (ri(w, .172, 1.968), ri(w, .4, 1)))), k0)
        a.teil(setz(gl(dreh(spline([(.018, -.02), (.034, -.008), (.038, .010), (.022, .020), (.036, .034), (.036, .048), (.018, .060)], je(voll=3, pc=2, q=1)), 20, 'lack', '#4a3a78'), .8), B, ri(w, -.08, 1)) + me(rohr(kurve([B + ri(w, 0, .05), ri(w, .180, 2.22), ri(w, .150, 2.31), ri(w, .118, 2.355)]), lambda t: .018 - .006 * t, je(voll=11, pc=8, q=5) / S.q, 'metall', ST), ST) + me(kugel(.030, 18, 'metall', ME).t(*ri(w, .108, 2.365)), ME) + kugel(.012, 8, 'weiss', '#fff490').stoff('leucht').t(*ri(w, .080, 2.375)), k1)
        a.teil(blitz(ri(w, .088, 2.37), (0, 2.30 + .05 * i, 0), .050, '#ffe850', i + 2, .30, 5), k1)
    # Der schwebende Blitz
    Z = np.array([(.006, .300), (.030, .115), (.078, .125), (.034, -.045), (.078, -.035), (.036, -.265), (-.040, -.265), (-.016, -.100), (-.062, -.108), (-.018, .060), (-.058, .052)])
    a.kn('Blitz', (0, 2.24, 0), auf=dict(t=(0, .035, 0), s0=1, s=1.12), ruhe=dict(t=[((0, .010, 0), 2, 0)]), dreh=((0, 1, 0), .10, .6, 1.6, 4), stoss=dict(s=(1.2, 1.4, 1.2), t=(0, .06, 0))); m = platte(Z, .052, .020, 'kristall', '#ffd820').t(0, 0, -.026).stoff('leucht'); m.C = misch('#ff7a04', '#ffe840', np.clip((m.P[:, 1] + .24) / .54, 0, 1)) * (.70 + .35 * np.abs(m.N[:, 2:3])); a.teil(m.t(0, 2.235, 0) + me(platte(Z * [1.22, 1.04], .022, .006, 'metall', ME).t(-.002, -.004, -.011), ME).t(0, 2.235, 0) + schein((0, 2.27, 0), .21, '#ffd020', (0, 0, 1)) + schein((0, 2.27, 0), .21, '#ffd020', (1, 0, 0)), 'Blitz')
    a.kn('Boegen', (0, 2.0, 0), auf=dict(s0=.80, s=1.15), dreh=((0, 1, 0), .3, .9, 1.7, 4), stoss=dict(s=1.4)); a.teil(sum(blitz(ri(i * TAU / 4, .070, 1.90), ri(i * TAU / 4 + .9, .150, 2.20), .042, '#fff070', i + 8, .28, 6) for i in range(4)) + sum(blitz(ri(i * TAU / 3 + 1, .084, 1.03), ri(i * TAU / 3 + 2.4, .080, 1.48), .032, '#ffe850', i + 20, .22, 7) for i in range(3)), 'Boegen')


@stab('Jadekobra', 'Jadekobra', '#95ff36', note='Eine Kobra aus Jade kriecht um den Schaft. Beim Zeichnen züngelt sie, geladen spreizt sie die Haube und beim Wirken stößt sie zu.')
def _(a):
    JA, J2 = '#1c9a5a', '#8ae890'; HO = '#7a3420'; pr = [(.098, -.62), (.112, -.46), (.120, -.22), (.112, .04), (.100, .24), (.094, .34), (.074, .50), (.068, .9), (.062, 1.4), (.058, 1.86), (.058, 1.90)]; R = rad(pr); a += gl(schaft(pr, 'eiche', HO, 36), .35) + me(dreh(spline([(.062, 1.875), (.070, 1.90), (.060, 1.94), (.034, 1.965), (.030, 1.98), (0, 1.98)], je(voll=4, pc=3, q=1)), 30, 'metall', GO), GO) + tropfenstein(.036, .12, 8, ('#0a8a3a', '#a0ff70'), 7).t(0, 2.03, 0) + sum(me(dorn(kurve([ri(w, .056, 1.93), ri(w, .056, 1.985), ri(w, .034, 2.03)]), .011, .001, 7, 'metall', (GO, '#ffe090'), 2, rille=0), '#ffffff') for w in np.arange(5) * TAU / 5)
    # Griff: Jadeschuppen zwischen Goldbändern
    for y0, y1 in ((-.40, -.22), (-.18, .0), (.04, .20)): a += gl(schaft([(R(y) + .012 * np.sin(np.pi * (y - y0) / (y1 - y0)) + .008, y) for y in np.linspace(y0, y1, 5)], 'schuppe', JA, 40), .65)
    a += sum(ringe(y, R(y) + .008, .011, .014, GO, art='rund') for y in (-.20, .02)) + zierband(-.50, -.42, .117, .120, GO) + zierband(.215, .310, .112, .104, GO) + knauf(-.55, .104, GO, stein=('#3a9a08', '#d8ff80'))
    for i in range(6): w = i * TAU / 6; a += gl(dorn(kurve([ri(w, .088, -.58), ri(w, .118, -.63), ri(w, .110, -.71)]), .017, .001, 8, 'knochen', ('#f8f0d8', '#ffffff'), 3, rille=0), .6)
    for y in (.52, .96, 1.40, 1.82): a += zierband(y - .022, y + .022, R(y) + .006, None, GO, rand=.007)
    a += runenreihe(.66, 1.68, lambda y: R(y) * 1.01, ['sigma', 'omega', 'haken', 'gamma', 'sigma'], .080, .006, '#78e01c', ph=30, seiten=2)
    # Schlangenleib: Schraube um den Schaft, dann schwingt der Hals nach oben (+z) und vor zum Kopf
    n0 = je(voll=70, pc=52, q=26); u = np.linspace(0, 1, n0); y = .40 + 1.40 * u ** .96; rr = np.interp(u, [0, .08, .5, 1], [.014, .026, .044, .054]); w = -np.pi / 2 + (1 - u) * TAU * 3.05 + np.pi; K = np.stack([np.cos(w) * (np.array([R(q) for q in y]) + rr * .86), y, np.sin(w) * (np.array([R(q) for q in y]) + rr * .86)], 1)
    e = K[-1]; hs = je(voll=6, pc=5, q=3); H = spline([tuple(K[-3]), tuple(e), tuple(e + A3(.012, .060, .050)), (.008, 1.945, .215), (0, 2.045, .262), (0, 2.145, .240), (0, 2.225, .185), (0, 2.275, .150)], hs)[hs:]; W = np.vstack([K, H[1:]]); rW = np.concatenate([rr, np.interp(np.linspace(0, 1, len(H) - 1), [0, .5, 1], [.054, .050, .044])])
    t = np.linspace(0, 1, len(W)); seg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(W, axis=0), axis=1))]); seg /= seg[-1]
    m = rohr(W, lambda q: float(np.interp(q, seg, rW)), je(voll=20, pc=15, q=8) / S.q, 'schuppe', JA, band=False, quer=None); zu = m.P - W[np.argmin(((m.P[:, None] - W[None]) ** 2).sum(-1), 1)] if len(m.P) * len(W) < 2e7 else m.N
    s_ = np.argmin(((m.P[:, None] - W[None]) ** 2).sum(-1), 1) / (len(W) - 1); inn = np.clip(-(m.N * norm(m.P * [1, 0, 1])).sum(1) * 1.4, 0, 1); mus = np.clip(np.sin(s_ * TAU * 17) * 3 - 1.4, 0, 1) * np.clip((m.N * norm(m.P * [1, 0, 1])).sum(1) * 2, 0, 1); m.C = m.C / max(1e-6, m.C.mean()) * m.C.mean(); m.C = np.clip(misch(misch(lin(JA), lin('#d8f0a0'), inn), np.broadcast_to(lin('#ffd050'), m.C.shape), mus) * (.9 + .2 * np.random.default_rng(1).random((len(m.P), 1))), 0, 1.2)
    # Knochen: acht am Schaft (Welle läuft durch den Leib), drei im Hals
    idx = np.linspace(0, n0 - 1, 9).astype(int)[:-1]; pts = [W[i] for i in idx]; nam = []
    for i, p in enumerate(pts): wi = np.arctan2(p[2], p[0]); nam.append(a.kn(f'Leib{i}', p, 'Stab', ruhe=dict(t=[(ri(wi, .008, 0), 2, -i * .19), ((0, .010, 0), 2, -i * .19 + .25)]), auf=dict(t=ri(wi, .004, .012)), stoss=dict(t=(0, .03 + .006 * i, 0)), extra={'Zeichnen': lambda p_, i=i: dict(t=y3(.012 * np.sin(TAU * (p_ * 2 - i * .19))))}))
    hp = [W[n0 - 1], W[n0 - 1 + (len(H) - 1) // 3], W[n0 - 1 + 2 * (len(H) - 1) // 3]]; hn = a.kette('Hals', hp, 'Stab', fn=lambda j: dict(ruhe=dict(r=[((1, 0, 0), 2.2, 2, -j * .12), ((0, 0, 1), 3.0, 1, -j * .1)]), auf=dict(r=[((1, 0, 0), [9, 5, -10][j])]), stoss=dict(r=[((1, 0, 0), [-34, -14, 34][j])], t=[(0, .035, 0), (0, .04, 0), (0, .02, 0)][j]), extra={'Zeichnen': lambda p_, j=j: dict(r=[((0, 0, 1), 5 * np.sin(TAU * (p_ - j * .12)))])})); a.entlang(gl(m, .55), nam + hn, 1.0)
    # Kopf (blickt nach +y, Oberseite +z)
    B = lambda *p: A3(*p); kg = np.radians(-20); Kp = lambda p: A3(p[0], 2.262 + (p[1] - 2.27) * np.cos(kg) - (p[2] - .045) * np.sin(kg), .150 + (p[1] - 2.27) * np.sin(kg) + (p[2] - .045) * np.cos(kg))
    def Kf(m): m = m.kopie().t(0, -2.27, -.045).r(-20, 0, 0).t(0, 2.262, .150); return m
    kk = a.kn('Kopf', Kp((0, 2.27, .045)), hn[-1], ruhe=dict(r=[((0, 0, 1), 4, 1, .2), ((1, 0, 0), 2, 3, 0)]), auf=dict(r=[((1, 0, 0), -6)]), stoss=dict(t=(0, .03, 0)))
    def f(P): Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); k = sdf.smin(sdf.ellipsoid(Q, B(0, 2.315, .050), B(.066, .072, .044)), sdf.cone(Q, B(0, 2.34, .050), B(0, 2.445, .036), .046, .028), .03); k = sdf.smin(k, sdf.ellipsoid(Q, B(.044, 2.300, .046), B(.030, .046, .032)), .02); k = sdf.smin(k, sdf.cone(Q, B(.040, 2.350, .082), B(.034, 2.395, .068), .013, .006), .012); k = sdf.smax(k, -sdf.ellipsoid(Q, B(.054, 2.368, .062), B(.014, .018, .014)), .006); return sdf.smax(k, -sdf.ellipsoid(Q, B(.016, 2.462, .052), B(.005, .010, .006)), .004)
    q = weichform(f, (-.12, 2.18, -.02), (.12, 2.50, .13), .005, 3600, 'atlas', '#ffffff', 'schuppe', pc=.65, q=.18); q.C = q.C * misch('#c8f0a0', JA, np.clip((q.P[:, 2] - .036) / .030, 0, 1)); a.teil(Kf(gl(q, .6)), kk)
    ki = a.kn('Kiefer', Kp((0, 2.300, .022)), kk, auf=dict(r=[((1, 0, 0), -34)]), ruhe=dict(r=[((1, 0, 0), -2, 2, .1)]), stoss=dict(r=[((1, 0, 0), -26)]), extra={'Zeichnen': lambda p_: dict(r=[((1, 0, 0), -7 * np.abs(np.sin(TAU * p_ * 2)))])}); a.teil(Kf(gl(weichform(lambda P: sdf.smin(sdf.cone(np.abs(P) * [1, 0, 0] + P * [0, 1, 1], B(.030, 2.30, .018), B(.010, 2.430, .012), .020, .014), sdf.cone(P, B(0, 2.31, .012), B(0, 2.42, .008), .024, .014), .02), (-.08, 2.26, -.03), (.08, 2.46, .05), .005, 1400, 'atlas', '#c8f0a0', 'schuppe', pc=.65, q=.2), .5) + flaeche(lambda u, v: np.stack([(u - .5) * .050, 2.305 + v * .110, .0225 + 0 * u], -1), 3, 3, 'bluete', '#e0506a')), ki)
    zu_ = a.kn('Zunge', Kp((0, 2.34, .022)), ki, ruhe=dict(s=[((0, .10, 0), 3, 0)]), auf=dict(s0=1, s=(1, 1.35, 1)), extra={'Zeichnen': lambda p_: dict(s=s3(1 + .9 * np.maximum(0, np.sin(TAU * p_ * 3))), r=[((0, 0, 1), 10 * np.sin(TAU * p_ * 6))]), 'Idle': lambda p_: dict(s=s3(1 + 1.1 * np.maximum(0, np.sin(TAU * p_ * 2)) ** 6 * np.abs(np.sin(TAU * p_ * 14))))}); a.teil(Kf(rohr([(0, 2.33, .024), (0, 2.40, .023), (0, 2.445, .021)], .0055, 6, 'bluete', '#ff3a5a') + sum(rohr([(0, 2.443, .021), (s * .008, 2.462, .022), (s * .020, 2.480, .025)], lambda t: .0045 * (1 - .8 * t), 5, 'bluete', '#ff3a5a') for s in (1, -1))), zu_)
    for s in (1, -1):
        a.teil(Kf(kugel(.0145, 14, 'weiss', '#d8ff30').stoff('leucht').t(s * .0535, 2.368, .062) + kugel(.0080, 9, 'weiss', '#081004').s_(.7, 1.3, .6).t(s * .0640, 2.372, .064)), kk); a.teil(Kf(gl(dorn(kurve([(s * .020, 2.425, .026), (s * .021, 2.436, .000), (s * .019, 2.426, -.022)]), .0070, .0008, 8, 'knochen', ('#fffaf0', '#ffffff'), 3, rille=0), .7)), kk)
        # Haube: gewölbter Schild, je Seite zwei Knochen
        o0, o1 = len(K) + int(len(H) * .30), len(W) - 1; hp_ = W[o0:o1]; ht = norm(np.gradient(hp_, axis=0)); hn_ = np.stack([0 * ht[:, 0], -ht[:, 2], ht[:, 1]], 1); hn_ = norm(hn_); hk = np.linspace(0, 1, len(hp_)); mi_ = hp_[len(hp_) // 2]
        h0 = a.kn('Haube' + 'lr'[s > 0], mi_, hn[1], auf=dict(s0=(.44, 1, 1), s=(1.14, 1, 1)), ruhe=dict(s=[((.07, .01, 0), 2, 0)]), stoss=dict(s=(1.15, 1.06, 1)))
        def fl(u, v, s=s):
            c = np.stack([np.interp(v, hk, hp_[:, z]) for z in range(3)], -1); n_ = np.stack([np.interp(v, hk, hn_[:, z]) for z in range(3)], -1); b = .185 * np.sin(np.pi * np.clip(v * .90 + .07, 0, 1)) ** .60; x = u * b; r_ = -.010 - .046 * u ** 2 + .014 * np.sin(np.pi * u) + .0035 * np.sin(v * 40) * u; return c * [0, 1, 1] + n_ * r_[..., None] + np.stack([s * (x + .012), 0 * x, 0 * x], -1)
        nu, nv = je(voll=14, pc=11, q=6), je(voll=22, pc=16, q=8); hb = flaeche(fl, nu, nv, 'schuppe', '#ffffff', dick=.012); ux = np.abs(hb.P[:, 0]) / .185; al = ((hb.P[:, None] - hp_[None]) ** 2)[..., 1:].sum(-1).argmin(1); vv = al / (len(hp_) - 1); rueck = (hb.N * hn_[al]).sum(1) > 0; w2 = np.hypot((ux - .50) / .85, (vv - .56) * 1.0); aug = np.clip(1.6 - w2 / .13, 0, 1); rg = np.exp(-((w2 - .235) / .050) ** 2); v3 = lambda h: np.broadcast_to(lin(h), hb.C.shape)
        C = misch(v3(JA), v3('#0c5a3c'), np.clip(ux * 1.2 - .3, 0, 1) * .6); C = misch(C, v3('#ffd050'), np.clip(rg * 1.1 + np.clip((ux - .86) * 9, 0, 1) * .8, 0, 1)); C = misch(C, v3('#0a2014'), aug); C = np.where(rueck[:, None], C, misch(v3('#e0f4a8'), v3('#3aa860'), np.clip(np.sin(vv * 50) * .5 + .2, 0, 1))); hb.C = np.clip(C * hb.C / max(1e-6, hb.C.mean()) * .92, 0, 1.2); a.teil(gl(hb, .55), h0)
    # Stirnjuwel und Giftperle
    a.teil(Kf(auge_stein((0, 2.352, .094), (0, .25, 1), .017, ('#3a9a08', '#e8ff90'), GO, 8)), kk)
    a.kn('Gift', (0, 2.490, .045), auf=dict(t=(0, .045, 0), s0=.80, s=1.45), ruhe=dict(t=[((0, .008, 0), 2, 0)]), dreh=((0, 1, 0), .1, .6, 1.6, 4), stoss=dict(s=1.5, t=(0, .06, 0))); a.teil(tropfenstein(.028, .095, 8, ('#3a9a08', '#e0ff70'), 5).t(0, 2.495, .045) + schein((0, 2.495, .045), .14, '#80ff20', (0, 0, 1)) + schein((0, 2.495, .045), .14, '#80ff20', (1, 0, 0)), 'Gift')


@stab('Flutkrone', 'Flutkrone', '#36fce6', note='Dreizack aus Meeresglas und Silber. Eine Muschel öffnet sich um die schwebende Perle, Wasserbänder kreisen, Korallen wiegen sich in der Strömung.')
def _(a):
    TK, T2, NB = '#1c8a98', '#a0fff0', '#1a3a78'; pr = [(.098, -.62), (.112, -.46), (.122, -.22), (.114, .04), (.102, .24), (.094, .34)]; R = rad(pr); a += gl(schaft(pr, 'schuppe', TK, 40), .6)
    for i in range(6): y = -.36 + i * .096; a += ringe(y, R(y) + .001, .006, .011, SI, art='rund')
    a += zierband(-.50, -.42, .117, .121, SI) + zierband(.20, .30, .112, .104, SI)
    # Knauf: Schneckenhaus
    m = M(); q = np.linspace(0, 1, je(voll=70, pc=46, q=20)); w = q * TAU * 3.2; r = .100 * (1 - q) ** .9 + .006; P = np.stack([np.cos(w) * r * .55, -.565 - .165 * q, np.sin(w) * r * .55], 1); a += gl(rohr(P, lambda t: .056 * (1 - t) ** .85 + .004, je(voll=16, pc=12, q=6) / S.q, 'knochen', '#e8f8f4'), .7) + ringe(-.535, .104, .014, .018, SI, art='perl')
    # Schaft: Meeresglas, von Silberbändern umflossen
    pg = [(.080, .34), (.066, .56), (.060, 1.0), (.055, 1.5), (.060, 1.86)]; RG = rad(pg); a += gl(schaft(pg, 'eis', '#1c5a9a', 36, mod=lambda w, y: 1 + .09 * np.cos(3 * w - y * 9)), .75)
    for s in range(3): P = helix(.34, 1.88, lambda y: RG(y) + .012 + .010 * np.sin((y - .34) * 7 + s * 2), 1.9, n=je(voll=96, pc=60, q=26), ph=s / 3); a += (rohr(P, lambda t: .012 * (.5 + .5 * np.sin(np.pi * np.clip(t, .05, .95))) + .003, je(voll=9, pc=7, q=4) / S.q, 'metall', SI, 1.0) if s else rohr(P, lambda t: .015 * (.4 + .6 * np.sin(np.pi * np.clip(t, .05, .95))) + .002, je(voll=9, pc=7, q=4) / S.q, 'kristall', '#1cd8c8').stoff('leucht'))
    a += ringe(.36, .092, .014, .018, SI, art='kordel') + ringe(1.86, .066, .013, .018, SI, art='kordel')
    # Korallen und kleine Perlen
    for i, (y, w, s, c) in enumerate([(.52, .5, 1.0, '#ff7a70'), (.95, 2.7, .85, '#ff9a80'), (1.36, 4.9, .8, '#ff6a80'), (1.62, 1.5, .6, '#ffa890')]):
        p = ri(w, RG(y) * .85, y); k = a.kn(f'Koralle{i}', p, ruhe=dict(r=[(aus(w), 5, 2, i * .25), ((0, 1, 0), 7, 3, i * .2)]), auf=dict(r=[(aus(w), 12)], s0=1, s=1.12), stoss=dict(r=[(aus(w), 22)])); g = np.random.default_rng(i + 3); m = M()
        for j in range(5): d = norm(ri(w + (j - 2) * .42, .9, .55 + .25 * g.random())); l = (.10 + .05 * g.random()) * s; q1 = p + d * l * .5; q2 = p + d * l + UP * .03 * s; m = m + rohr(kurve([p, q1, q2]), lambda t: .0125 * s * (1 - .45 * t), je(voll=8, pc=7, q=4) / S.q, 'stein', c) + sum(rohr(kurve([q1, q1 + (d * .3 + norm(np.cross(d, UP)) * z * .5 + UP * .3) * l * .5, q1 + (d * .45 + norm(np.cross(d, UP)) * z * .55 + UP * .75) * l * .6]), lambda t: .0092 * s * (1 - .4 * t), je(voll=7, pc=6, q=4) / S.q, 'stein', c) for z in (1, -1))
        a.teil(gl(m, .3) + gl(kugel(.013 * s, 12, 'knochen', '#ffffff').t(*(p + ri(w + 1.0, .03, .02))), .9), k)
    # Krone: Fassung, vier Zinken mit Widerhaken, Mittelspitze
    a += me(dreh(spline([(.064, 1.84), (.090, 1.90), (.110, 1.95), (.098, 2.00), (.050, 2.02), (0, 2.02)], je(voll=5, pc=3, q=1)), 36, 'metall', SI, mod=lambda w, y: 1 + .05 * np.cos(8 * w)), SI) + ringe(1.95, .110, .009, .010, SI, art='perl')
    def zinke(p0, pf, r, c=('#0a7a98', '#58ffe0')):   # Klinge aus Meeresglas mit Silbergrat
        return dorn(kurve(pf), r, .002, 4, 'kristall', c, je(voll=5, pc=4, q=2), 'leucht', rille=0, quer=None)
    for i in range(4):
        w = i * TAU / 4 + TAU / 8; A = ri(w, .092, 1.96); k = a.kn(f'Zinke{i}', A, auf=dict(r=[(aus(w), 17)]), ruhe=dict(r=[(aus(w), 1.8, 2, i / 4)]), stoss=dict(r=[(aus(w), -12)]), von=.08 * i); B = ri(w, .188, 2.05); C_ = ri(w, .180, 2.20); E = ri(w, .128, 2.45)
        a.teil(me(rohr(kurve([A - ri(w, .02), ri(w, .150, 1.985), B, ri(w, .196, 2.13)]), lambda t: .024 - .007 * t, je(voll=12, pc=9, q=5) / S.q, 'metall', SI), SI) + setz(ringe(0, .022, .008, .012, SI), ri(w, .194, 2.115), ri(w, .15, 1)) + zinke(B, [ri(w, .196, 2.12), C_ + ri(w, .012), ri(w, .172, 2.32), E], .030) + me(rohr(kurve([ri(w, .216, 2.13), ri(w, .216, 2.20), ri(w, .194, 2.32), ri(w, .134, 2.452)]), lambda t: .0065 * (1 - .7 * t), 6, 'metall', SI), SI) + zinke(0, [ri(w, .200, 2.18), ri(w, .238, 2.21), ri(w, .252, 2.17)], .013) + auge_stein(ri(w, .178, 2.035), ri(w, 1, -.4), .015, ('#0a7a90', '#a8fff0'), SI, 8, i), k)
    # Muschel: zwei gerippte Schalen (oben und unten) öffnen sich
    for q in (1, -1):
        w = np.pi / 2 * q; p = ri(w, .030, 2.01); k = a.kn('Schale' + 'ab'[q > 0], p, auf=dict(r=[(aus(w), 40)]), ruhe=dict(r=[(aus(w), 3, 2, 0)]), stoss=dict(r=[(aus(w), 24)]))
        def sf(u, v, q=q): x = (u - .5) * 2; th = x * 1.05; l = .235 * v * (1 - .10 * x ** 2 + .025 * np.cos(x * 22) * v); t = .075 * np.sin(np.pi * np.clip(v * .92 + .02, 0, 1)) ** .8 * (1 - .45 * x ** 2) + .0065 * np.cos(x * 22) * v; return np.stack([np.sin(th) * l * .80, 2.01 + np.cos(th * .72) * l, q * (.022 + t)], -1)
        m = flaeche(sf, je(voll=64, pc=44, q=16), je(voll=14, pc=10, q=5), 'knochen', '#ffffff', dick=.009); v_ = np.clip(np.linalg.norm(m.P - A3(0, 2.01, q * .03), axis=1) / .24, 0, 1); inn = (m.N[:, 2] * q < 0); C = misch(np.broadcast_to(lin('#ff9a90'), m.C.shape), np.broadcast_to(lin('#fff4ec'), m.C.shape), np.clip(np.sin(v_ * 26) * .35 + v_ * .8, 0, 1)); C[inn] = lin('#d8f8ff'); m.C = m.C / max(1e-6, m.C.mean()) * C; m.C = np.clip(m.C, 0, 1.2); a.teil(gl(m, .75), k)
    a.kn('Perle', (0, 2.15, 0), auf=dict(t=(0, .10, 0), s0=.88, s=1.22), ruhe=dict(t=[((0, .006, 0), 2, 0)]), dreh=((0, 1, 0), .06, .5, 1.2, 3), stoss=dict(s=1.3)); a.teil(kugel(.052, 30, 'weiss', '#8ff4ea').stoff('leucht').t(0, 2.15, 0) + schein((0, 2.17, 0), .22, '#20e8d8', (0, 0, 1)) + schein((0, 2.17, 0), .22, '#20e8d8', (1, 0, 0)), 'Perle')
    a.kn('Spitze', (0, 2.42, 0), auf=dict(t=(0, .05, 0)), ruhe=dict(t=[((0, .007, 0), 2, .3)]), dreh=((0, 1, 0), -.06, -.5, -1.4, -3), stoss=dict(s=1.3)); a.teil(tropfenstein(.036, .24, 6, ('#0a88a8', '#70ffe8'), 4).t(0, 2.425, 0), 'Spitze')
    for j, (r, y, h, u) in enumerate([(.215, 2.14, .11, .16), (.150, 2.30, .08, -.22)]):
        k = a.kn(f'Welle{j}', (0, y, 0), auf=dict(s0=.80, s=1.12, t=(0, .02, 0)), ruhe=dict(r=[((1, 0, 0), 7, 2, j * .5), ((0, 0, 1), 7, 2, .25 + j * .5)]), dreh=((0, 1, 0), u, u * 4, u * 9, u * 18), stoss=dict(s=1.4)); w = np.linspace(0, 5.2, je(voll=44, pc=30, q=14)); a.teil(lichtband(np.stack([np.cos(w) * r, y + h * .5 * np.sin(w * 1.2 + j), np.sin(w) * r], 1), lambda t: .062 * np.sin(np.pi * np.clip(t, .02, .98)) + .004, '#40f0e8', BAND, (0, 1, 0)), k)

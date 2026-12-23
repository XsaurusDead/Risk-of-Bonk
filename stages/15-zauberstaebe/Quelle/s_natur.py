"""Stäbe der Natur: Rose, Kobra, Weltenbaum, Feder."""
from stabteile import *
from s_holz import aus, ri, kralle


@stab('Rosenhain', 'Rosenhain', '#ff487b', note='Lebende Rose auf dornigem Stiel. Sie atmet im Schlaf, öffnet beim Zeichnen die äußeren Blätter und blüht beim Einrasten ganz auf; Knospen und Laub gehen mit.')
def _(a):
    P = [(0, .28, 0), (.012, .55, .01), (-.012, .85, .012), (.012, 1.15, -.012), (-.008, 1.45, .010), (.006, 1.72, 0), (0, 1.96, 0)]; RS = [.090, .076, .068, .064, .058, .054, .064]
    st = stamm(P, RS, 26, 'rinde', '#ffffff', rille=.10, seed=4, seg=7, dunkel=1.0, mat='atlas'); st.C = np.clip(st.C / st.C.mean(), .5, 1.5) * misch('#5a3420', '#4f7a34', np.clip((st.P[:, 1] - .3) / 1.5, 0, 1)); a += st
    v, V = ranke(.30, 1.86, .066, 2.6, .026, .014, 'rinde', '#5f8a3c', ph=.1, seed=7); a += v
    # Dornen am Stiel und an der Ranke
    for i in range(15): t = (i + .5) / 15; y = .42 + 1.42 * t; w = i * 2.4; r = float(np.interp(y, [q[1] for q in P], RS)); d = ri(w, 1, .35); a += dorn([ri(w, r * .8, y), ri(w, r + .032, y + .008), ri(w, r + .062, y + .040)], .017, .002, 8, 'horn', ('#6a4a28', '#f0d8a0'), 3, seed=i, rille=0)
    # Griff: Samt mit Goldranke
    pr = [(.104, -.60), (.114, -.44), (.126, -.22), (.120, .02), (.106, .24), (.100, .32)]; R = rad(pr); a += schaft(pr, 'samt', '#0f6a46', 40, mod=lambda w, y: 1 + .018 * np.cos(12 * w)) + kreuzband(-.42, .22, R, 1.5, .0105, 'metall', GO, 8, 1.0) + ringe(-.452, .118, .016, .022, art='perl') + zierband(.225, .315, .114, .108, GO)
    for i in range(6): w = i * TAU / 6; y = -.10 + (.11 if i % 2 else -.11); a += auge_stein(ri(w, R(y) + .004, y), ri(w), .019, ('#d01848', '#ffb0c4'), n=8, seed=i)
    a += knauf(-.50, .112, GO, stein=('#c01040', '#ff9ab0')) + sum(me(blatt(ri(i * TAU / 5, .098, .33), ri(i * TAU / 5, .30, 1), ri(i * TAU / 5), .15, .075, (GO2, '#ffe090')), GO) for i in range(5))
    # Laub an Stielen, vier Blätter wiegen einzeln
    for i, (y, w, l) in enumerate([(.72, .6, .26), (1.02, 2.9, .28), (1.34, 5.0, .25), (1.62, 1.4, .22)]):
        d = ri(w, 1, .55); p = ri(w, .055, y); q = p + norm(d) * .10; k = a.kn(f'Laub{i}', p, auf=dict(r=[(aus(w), -16)]), ruhe=dict(r=[(aus(w), 5, 2, i * .23), ((0, 1, 0), 6, 3, i * .4)]), stoss=dict(r=[(aus(w), 26)]), von=.2 * i)
        s = norm(np.cross(d, UP)); m = rohr(kurve([p, p + norm(d) * .06, q]), lambda t: .010 * (1 - .4 * t), 7, 'rinde', '#5a8a3a') + blatt([q, q - norm(d) * .015 + s * .008, q - norm(d) * .015 - s * .008], [norm(d), norm(d) * .5 + s, norm(d) * .5 - s], [UP + d * -.3] * 3, [l, l * .72, l * .72], [l * .56, l * .44, l * .44], ('#1f6a2c', '#7ac84a'), 'oval', seed=i); a.teil(m, k)
    # zwei Knospen
    for i, (y, w) in enumerate([(1.18, 1.2), (1.50, 3.9)]):
        d = norm(ri(w, .8, 1)); p = ri(w, .05, y); q = p + d * .15; kk = a.kn(f'Knospe{i}', p, ruhe=dict(r=[(aus(w), 6, 3, i * .5)]), auf=dict(r=[(aus(w), 14)]), stoss=dict(r=[(aus(w), 20)])); a.teil(rohr(kurve([p, p + d * .08 + ri(w, .02), q]), lambda t: .012 * (1 - .3 * t), 7, 'rinde', '#5a8a3a') + setz(kugel(.024, 12, 'blatt', '#4a8a38').s_(1, .8, 1), q, d), kk)
        for j in range(4): u = j * TAU / 4; B, o = achse(q, d); x = B @ ri(u); k = a.kn(f'Knospe{i}b{j}', q, kk, auf=dict(r=[(np.cross(d, x), 34)]), von=.1 * j); m = rosenblatt(.085, .11, .024, '#8a0830', '#f04878', .25, nu=je(voll=9, pc=7, q=4), nv=je(voll=9, pc=7, q=5), dick=je(voll=.005, pc=.005, q=0), seed=j).t(0, 0, -.018).r(-6, 0, 0); X = np.stack([np.cross(d, -x), d, -x], 1); m = m.mat(X); m.P = m.P + q; a.teil(m, k)
    # Kelch und Blüte
    a += dreh(spline([(.060, 1.92), (.082, 1.97), (.088, 2.03), (.060, 2.07), (0, 2.08)], je(voll=5, pc=3, q=1)), 30, 'blatt', '#4a8a3a') + ringe(1.925, .062, .010, .013, art='kordel')
    a.kn('Rose', (0, 2.0, 0), auf=dict(s0=(.78, 1, .78), s=(.84, 1, .84)), stoss=dict(s=(1.08, 1, 1.08)))
    for i in range(5):
        w = i * TAU / 5 + .3; k = a.kn(f'Kelch{i}', ri(w, .070, 2.02), 'Rose', auf=dict(r=[(aus(w), 46)]), ruhe=dict(r=[(aus(w), 3, 2, i / 5)]), stoss=dict(r=[(aus(w), 20)]), von=.06 * i); a.teil(blatt([ri(w, .066, 2.02)], [ri(w, .62, 1)], [ri(w)], .30, .105, ('#2f7a34', '#8ad05a'), 'lanze', haeng=.32, seed=20 + i), k)
    # Blütenblätter in vier Lagen: außen kürzer und weiter ausgerollt, innen höher und enger gewickelt
    lag = [(5, .150, 2.045, .36, .56, 34, '#7a0628', '#e83868', 1.05, .30, 0.0), (5, .118, 2.055, .41, .56, 30, '#8a0830', '#f04878', .80, .13, .5), (4, .082, 2.07, .44, .66, 22, '#980a34', '#f85a88', .48, .05, .2), (3, .046, 2.09, .44, .90, 12, '#a80c3a', '#ff6c96', .26, 0.0, .7)]
    for L, (n, r, y, h, sp, auf_, c0, c1, ro, of, ph) in enumerate(lag):
        R = lambda v, r=r: r * (.42 + .62 * np.sin(np.pi * np.clip(v * .70 + .10, 0, 1)))
        for i in range(n):
            w = (i + ph) * TAU / n; k = a.kn(f'Blatt{L}_{i}', ri(w, r * .45, y), 'Rose', auf=dict(r=[(aus(w), auf_), ((0, 1, 0), 9 - L * 4)], t=ri(w, .010 * (3 - L))), ruhe=dict(r=[(aus(w), 2.6 - L * .4, 2, L * .12 + i * .05)]), stoss=dict(r=[(aus(w), 16)], s=1.10), von=.16 * L + .05 * i)
            nn = je(voll=20, pc=17, q=9) - L; a.teil(gl(kelchblatt(w, y, h, R, TAU / n * (1.45 + sp), c0, c1, ro, of, .14, je(voll=.008, pc=.008, q=0), nn, nn, L * 9 + i), .12), k)
    # Herz der Blüte: Staubfäden und glühender Kern
    a.kn('Herz', (0, 2.12, 0), 'Rose', auf=dict(t=(0, .03, 0), s0=.80, s=1.18), dreh=((0, 1, 0), .05, .3, .8, 2), stoss=dict(s=1.3)); a.teil(tropfenstein(.050, .20, 8, ('#d80a48', '#ff86aa'), 3).t(0, 2.23, 0) + sum(rohr(kurve([ri(i * TAU / 12, .02, 2.12), ri(i * TAU / 12, .055, 2.23), ri(i * TAU / 12, .075 + .01 * (i % 3), 2.32)]), .0045, 5, 'weiss', '#ffd890') + kugel(.011, 8, 'weiss', '#ffd040').stoff('leucht').t(*ri(i * TAU / 12, .075 + .01 * (i % 3), 2.325)) for i in range(12)), 'Herz')
    a.teil(schein((0, 2.24, 0), .26, '#ff3a70', (0, 1, 0)) + schein((0, 2.26, 0), .19, '#ff3a70', (0, 0, 1)), 'Herz')


@stab('Urholz', 'Urholz', '#9aff5a', note='Junger Weltenbaum: Moosiger Stamm mit leuchtenden Jahresringen, dessen Krone einen Samenkristall birgt. Die Äste breiten sich beim Zaubern aus und die Blüten gehen auf.')
def _(a):
    HO, H2 = '#4a4a26', '#8a8a4a'; g = np.random.default_rng(5); y = np.linspace(-.60, 1.92, 16); P = np.stack([.012 * np.sin(y * 4), y, .012 * np.cos(y * 3.1)], 1); r = np.interp(y, [-.60, -.40, -.10, .30, .9, 1.5, 1.92], [.112, .116, .124, .098, .076, .066, .074]); m = stamm(P, r, 34, 'rinde', '#ffffff', rille=.13, seed=9, seg=je(voll=7, pc=5, q=2), dunkel=1.0, mat='atlas'); mo = np.clip((m.N @ np.array([.5, .3, -.75])) * 1.6 + .25 * np.sin(m.P[:, 1] * 9), 0, 1) * np.clip((m.P[:, 1] - .28) * 5, 0, 1); C = misch(HO, H2, np.clip((m.P[:, 1] + .4) / 2.2, 0, 1)); m.C = np.clip(m.C / m.C.mean() * (C * (1 - mo[:, None]) + lin('#6a9a34') * mo[:, None]), 0, 1.2); a += m
    R = lambda q: float(np.interp(q, y, r)); a += wickel(-.36, .10, R, .066, .014, 'leder', '#4a5228', naht='#c8d880') + ringe(-.43, .120, .016, .022, '#5a7a2a', stoff='rinde', art='rund', g=.1) + ringe(.175, .116, .016, .022, '#5a7a2a', stoff='rinde', art='rund', g=.1)
    # Jahresringe als leuchtende Bänder, dazu Runen
    for i, q in enumerate([.42, .80, 1.18, 1.56]):
        for k_, (dy, b) in enumerate([(-.020, .0058), (0, .0085), (.020, .0058)]): t = np.linspace(0, TAU, je(voll=40, pc=28, q=12) + 1)[:-1]; a += rohr(np.stack([np.cos(t) * (R(q) * 1.03 + .004 * np.sin(5 * t + i)), q + dy + .006 * np.sin(3 * t + i + k_), np.sin(t) * (R(q) * 1.03 + .004 * np.sin(5 * t + i))], 1), b, je(voll=7, pc=6, q=4) / S.q, 'weiss', '#8af03a', geschlossen=True).stoff('leucht')
    a += runenreihe(.62, 1.38, lambda q: R(q) * 1.03, ['haus', 'omega', 'haken'], .085, .0065, '#8af03a', ph=20, seiten=2)
    # Knauf: Wurzelknolle mit Wurzeln
    a += gl(kugel(.118, 26, 'rinde', '#5a5630').s_(1, .72, 1).t(0, -.62, 0), 0) + sum(dorn(kurve([ri(w, .075, -.52), ri(w + .1, .122, -.60), ri(w + .3, .104, -.68), ri(w + .6, .046, -.725)]), .024, .004, 9, 'rinde', ('#6a6636', '#a8a060'), 3, seed=int(w * 9)) for w in np.arange(7) * TAU / 7)
    # Farne, Pilze, kleine Triebe am Stamm
    for i, (q, w) in enumerate([(.36, 1.9), (.70, 4.4), (1.08, .6), (1.46, 3.0)]):
        p = ri(w, R(q) * .9, q); k = a.kn(f'Farn{i}', p, ruhe=dict(r=[(aus(w), 6, 2, i * .3), ((0, 1, 0), 7, 3, i * .2)]), auf=dict(r=[(aus(w), 14)], s0=.92, s=1.12), stoss=dict(r=[(aus(w), 24)])); L = [norm(ri(w + v, 1, u)) for v, u in ((-.9, .5), (-.3, .9), (.3, .8), (.9, .4), (0, 1.5))]; a.teil(blatt([p] * 5, L, [UP * .4 + ri(w)] * 5, [.17, .21, .20, .16, .18], [.036] * 5, ('#3a7a24', '#a8e04a'), 'lanze', haeng=.45, seed=i + 3), k)
    # Krone: acht Äste in zwei Gliedern mit Laub, dazwischen der Samenkristall
    for i in range(8):
        w = i * TAU / 8 + .1; o = i % 2; A, B, C_ = ri(w, .048, 1.88), ri(w + .15, .150 if not o else .185, 2.08 if not o else 2.02), ri(w + .05, .165 if not o else .235, 2.27 if not o else 2.16); E = ri(w - .1, .085, 2.42) if not o else ri(w - .1, .235, 2.31); k0 = a.kn(f'Ast{i}a', A, auf=dict(r=[(aus(w), 14)]), ruhe=dict(r=[(aus(w), 1.6, 2, i / 8)]), stoss=dict(r=[(aus(w), 11)]), von=.05 * i); k1 = a.kn(f'Ast{i}b', B, k0, auf=dict(r=[(aus(w), 24 if not o else 10)]), ruhe=dict(r=[(aus(w), 3, 3, i / 8), ((0, 1, 0), 3, 2, i / 5)]), stoss=dict(r=[(aus(w), 16)]), von=.15 + .05 * i)
        a.entlang(dorn(kurve([A, B, C_, E]), .034, .005, 11, 'rinde', ('#5a5630', '#a09a58'), 2, seed=i, rille=.10), [k0, k1], .5)
        n = je(voll=17, pc=13, q=6); t = g.uniform(.25, 1, n); K = kurve([A, B, C_, E], 10); q = K[(t * (len(K) - 1)).astype(int)]; d = norm(g.normal(0, .5, (n, 3)) + (q - A3(0, 2.18, 0)) * 4 + UP * .35); la = g.uniform(.070, .108, n); C2 = misch('#4aa028', '#d0ff5a', g.uniform(.1, 1, n)); m = blaetter(q, d, norm(d * .3 + UP + ri(w) * .5), la, la * .74, C2, 'oval', je(voll=4, pc=3, q=1), 'blatt', 'atlas', weich=.45, falz=.12, haeng=.30, verl=(.62, 1.35), r=g); a.teil(beidseits(m, .002), k1)
        if not o:   # Blüten, gehen beim Einrasten auf
            p = E; d = norm(ri(w, .5, 1)); kb = a.kn(f'Bluete{i}', p, k1, auf=dict(s0=.30, s=1.10, r=[(d, 60)]), von=.4); a.teil(setz(bluete((0, 0, 0), (0, 1, 0), .048, 5, ('#f0ffd0', '#ffffff'), 'oval', auf=.55, mitte='#ffe060', mat='atlas', seed=i), p, d) + kugel(.012, 8, 'weiss', '#e8ff80').stoff('leucht').t(*(p + d * .012)), kb)
    a.kn('Same', (0, 2.23, 0), auf=dict(t=(0, .05, 0), s0=1, s=1.12), ruhe=dict(t=[((0, .008, 0), 2, 0)]), dreh=((0, 1, 0), .05, .4, 1.2, 3), stoss=dict(s=1.25)); a.teil(facetten([(0, 1.99, 0), (.052, 2.10, 0), (.082, 2.20, 1), (.066, 2.32, 2), (.030, 2.43, 3), (0, 2.52, 3)], 7, '#3a8a08', '#d0ff5a', seed=6) + schein((0, 2.24, 0), .23, '#7aff2a', (0, 0, 1)) + schein((0, 2.24, 0), .23, '#7aff2a', (1, 0, 0)), 'Same')
    a.kn('Leuchtkaefer', (0, 2.24, 0), auf=dict(s0=.8, s=1.1), dreh=((.1, 1, .1), .05, .25, .5, 1)); a.teil(sum(kugel(.0085, 8, 'weiss', '#e0ff70').stoff('leucht').t(*ri(i * 1.7, .20 + .03 * (i % 3), 2.10 + .06 * i)) for i in range(6)), 'Leuchtkaefer')


@stab('Falkenfeder', 'Falkenfeder', '#ffc04a', note='Goldener Falke mit echten Federschwingen, die Krallen um den Schaft. Beim Zeichnen lupft er die Flügel, geladen spannt er sie weit und beim Wirken schlägt er zu.')
def _(a):
    HO = '#c08a4a'; pr = [(.098, -.62), (.110, -.46), (.122, -.22), (.112, .06), (.098, .26), (.088, .36), (.070, .60), (.066, 1.00), (.060, 1.45), (.056, 1.80)]; R = rad(pr); a += gl(schaft(pr, 'eiche', HO, 40, mod=lambda w, y: 1 + .03 * np.cos(3 * w + y * 9) * np.clip((y - .5) * 6, 0, 1)), .15)
    a += wickel(-.40, .18, R, .072, .015, 'leder', '#8a5a34', naht='#f8e0b0') + ringe(-.45, .114, .015, .020, '#a86c34', art='kordel') + zierband(.215, .310, .108, .100, '#d8944a') + knauf(-.55, .104, '#d8944a', stein=('#b05a08', '#ffd880'))
    a += ringe(.62, .073, .010, .013, '#d8944a') + ringe(1.02, .068, .010, .013, '#d8944a', art='kordel') + runenreihe(.74, .92, lambda y: R(y) * 1.02, ['pfeil', 'keil'], .080, .006, '#ff9a10', seiten=3) + runenreihe(1.14, 1.46, lambda y: R(y) * 1.02, ['dach', 'pfeil', 'gamma'], .080, .006, '#ff9a10', seiten=2)
    # Falkenfedern am Riemen: drei an kurzen Ketten, baumeln
    for i, (w, l) in enumerate([(4.4, .44), (4.85, .52), (5.3, .40)]):
        p = ri(w, .108, .20); q = p + A3(0, -.06, 0) + ri(w, .030); n = a.kette(f'Haenger{i}_', [p, q, q + ri(w, .02, -.20)], fn=lambda j, w=w, i=i: dict(ruhe=dict(r=[(aus(w), -5 - 2 * j, 3, i * .17 - j * .12), ((0, 1, 0), 6, 2, i * .2 - j * .1)]), auf=dict(r=[(aus(w), 13 - 3 * j)]), stoss=dict(r=[(aus(w), 26 - 8 * j)]))); a.teil(rohr(kurve([p, (p + q) / 2 + ri(w, .012), q]), .006, 6, 'leder', '#6a4428') + me(kugel(.014, 10, 'metall', GO).t(*q), GO) + tropfenstein(.012, .034, 6, ('#0a7aa0', '#80f0ff'), i, mat='atlas', g=.5).t(*(p * .5 + q * .5 + ri(w, .016))), n[0]); a.entlang(feder(q, ri(w, .16, -1), ri(w), l, .105, ('#7a4a24', '#f0d0a0'), '#f8ecd0', .12, seed=i + 2, bind=6), n[1:], 1.0)
    # Falke: Rumpf blickt nach +y, Rücken nach +z
    B = lambda *p: A3(*p); GF, GB = '#e8b050', '#a86a24'; kr = a.kn('Rumpf', (0, 1.86, .02), ruhe=dict(r=[((1, 0, 0), 1.6, 2, 0)], t=[((0, .003, .004), 2, .2)]), auf=dict(r=[((1, 0, 0), -5)], t=(0, .015, .012)), stoss=dict(t=(0, .045, 0), r=[((1, 0, 0), 9)]))
    def f(P):
        Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); k = sdf.smin(sdf.cone(Q, B(0, 1.76, .045), B(0, 2.10, .052), .060, .078), sdf.cone(Q, B(0, 1.50, .070), B(0, 1.78, .045), .022, .052), .05); k = sdf.smin(k, sdf.ellipsoid(Q, B(0, 2.22, .048), B(.052, .10, .052)), .05); return sdf.smin(k, sdf.ellipsoid(Q, B(.064, 2.04, .062), B(.032, .080, .030)), .035)
    a.teil(gl(weichform(f, (-.16, 1.42, -.06), (.16, 2.36, .18), .0085, 4200, 'atlas', GF, 'gefieder', pc=.6, q=.14), .75), kr)
    # Deckfedern auf Rücken und Brust
    if S.art != 'q':
        for j in range(8):
            for i in range(7): w = (i - 3) * .38 + .19 * (j % 2); y = 2.16 - j * .058; rr = float(np.interp(y, [1.7, 2.0, 2.2], [.060, .084, .060])); p = A3(np.sin(w) * rr, y, .050 + np.cos(w) * rr * .92); o = norm(A3(np.sin(w), .1, np.cos(w))); a.teil(me(beidseits(blaetter(p[None], np.array([[np.sin(w) * .1, -1, .10]]), o[None], .088, .046, misch(GF, '#ffe8a8', g_ := np.array([.2 + .1 * ((i * 3 + j) % 5)])), 'oval', 2, 'gefieder', 'atlas', weich=.2, falz=.10, haeng=.10, verl=(.6, 1.2)), .002), '#ffffff'), kr)
    kh = a.kn('Kopf', (0, 2.24, .052), kr, ruhe=dict(r=[((0, 1, 0), 9, 1, 0), ((1, 0, 0), 3, 3, .2)]), auf=dict(r=[((1, 0, 0), -10)]), stoss=dict(r=[((1, 0, 0), 16)], t=(0, .03, 0)))
    def kf(P): Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); k = sdf.smin(sdf.ellipsoid(Q, B(0, 2.315, .066), B(.052, .060, .050)), sdf.ellipsoid(Q, B(0, 2.255, .058), B(.048, .062, .050)), .03); k = sdf.smin(k, sdf.ellipsoid(Q, B(0, 2.362, .056), B(.026, .026, .026)), .025); k = sdf.smin(k, sdf.cone(Q, B(.030, 2.300, .098), B(.034, 2.352, .088), .010, .007), .012); return sdf.smax(k, -sdf.ellipsoid(Q, B(.056, 2.332, .076), B(.016, .018, .015)), .008)
    m = weichform(kf, (-.09, 2.16, -.02), (.09, 2.42, .15), .0045, 2600, 'atlas', '#ffffff', 'gefieder', pc=.7, q=.18); o = np.clip((m.P[:, 2] - .070) / .02 + .5, 0, 1); bart = np.exp(-(((m.P[:, 1] - 2.315) / .012) ** 2)) * (np.abs(m.P[:, 0]) > .03) * (m.P[:, 2] < .070); m.C = misch('#fff0d4', '#c8843a', o) * m.C; m.C = m.C * (1 - bart[:, None] * .75) + lin('#4a2a14') * bart[:, None] * .75; a.teil(gl(m, .30), kh)
    a.teil(gl(dorn(kurve([(0, 2.368, .062), (0, 2.402, .066), (0, 2.424, .052), (0, 2.420, .030)]), .0185, .0015, 13, 'horn', ('#f0b040', '#2a2024'), 4, rille=0), .65) + gl(kugel(.017, 12, 'horn', '#ffd060').s_(1, .7, .9).t(0, 2.370, .062), .5), kh); ks = a.kn('Schnabel', (0, 2.355, .044), kh, auf=dict(r=[((1, 0, 0), -24)]), stoss=dict(r=[((1, 0, 0), -14)])); a.teil(gl(dorn(kurve([(0, 2.352, .046), (0, 2.388, .044), (0, 2.402, .036)]), .0125, .002, 9, 'horn', ('#e8a030', '#3a2a20'), 3, rille=0), .6), ks)
    for q in (1, -1): a.teil(kugel(.0145, 14, 'weiss', '#ffb010').stoff('leucht').t(q * .0415, 2.332, .076) + kugel(.0078, 9, 'weiss', '#140a04').t(q * .0498, 2.336, .078), kh)
    for i in range(5): u = (i - 2) / 2; a.teil(gl(feder((u * .020, 2.318, .108 - .012 * abs(u)), (u * .28, -1, .30 - .1 * abs(u)), (u * .3, .3, 1), .105 - .02 * abs(u), .030, ('#c87a2a', '#ffe090'), '#ffe8a8', -.10, n=6, seed=i + 60, schlitz=0), .45), kh)
    # Schwingen: Schulter, Flügelbug und je Handschwinge ein eigener Knochen (fächern beim Laden weit auf)
    for q in (1, -1):
        s = 'r' if q > 0 else 'l'; A, El, W = A3(q * .058, 2.06, .075), A3(q * .112, 1.99, .088), A3(q * .108, 2.135, .092); fl = lambda b, v=0: lambda p: dict(r=[((0, 1, 0), -q * b * np.sin(np.clip(p * 1.5 - v, 0, 1) * TAU) * (1 - p) ** .6)])
        k0 = a.kn('Fluegel' + s, A, kr, auf=dict(r=[((0, 0, 1), -q * 40), ((0, 1, 0), -q * 14)]), ruhe=dict(r=[((0, 0, 1), -q * 1.6, 2, 0)]), extra={'Wirken': fl(58), 'Zeichnen': lambda p, q=q: dict(r=[((0, 1, 0), q * 9 * np.sin(TAU * p * 2))])}); k1 = a.kn('Bug' + s, El, k0, auf=dict(r=[((0, 0, 1), -q * 36)]), ruhe=dict(r=[((0, 0, 1), -q * 2, 2, .1)]), extra={'Wirken': fl(30, .08)}, von=.1)
        a.teil(gl(rohr(kurve([A - A3(q * .015, .02, 0), (A + El) / 2 + A3(q * .012, -.008, .004), El]), lambda t: .034 - .012 * t, je(voll=14, pc=11, q=5) / S.q, 'gefieder', GF), .5), k0); a.teil(gl(rohr(kurve([El, (El + W) / 2 + A3(q * .010, 0, .006), W]), lambda t: .023 - .012 * t, je(voll=14, pc=11, q=5) / S.q, 'gefieder', GF), .5) + setz(gl(kugel(.013, 12, 'gefieder', GF).s_(1, 1.5, 1), .5), W, UP), k1)
        for i in range(8):   # Handschwingen
            t = i / 7; p = El + (W - El) * (.15 + .85 * t) + A3(q * .004 * i, 0, .002 * i); k = a.kn(f'Schwinge{s}{i}', p, k1, auf=dict(r=[((0, 0, 1), q * (12 + 13.5 * i))]), ruhe=dict(r=[((0, 0, 1), q * 1.0, 2, i * .06)]), stoss=dict(r=[((1, 0, 0), 9)]), von=.02 * i); a.teil(gl(feder(p, (q * .045, -1, -.02 - .010 * i), (q * .30, .02, 1), .44 + .10 * t - .10 * max(0, t - .8) * 5, .078, ('#8a4e22', '#e8b878'), '#f8e0a8', .07, n=je(voll=18, pc=12, q=5), seed=i + 5, schlitz=3, bind=5), .25), k)
        for i in range(6): t = i / 5; p = A + (El - A) * t + A3(0, 0, .004); a.teil(gl(feder(p, (q * (.02 + .05 * t), -1, .0), (q * .25, .05, 1), .32 + .05 * t, .070, ('#a8642c', '#f0c888'), '#f8e0a8', .08, n=je(voll=14, pc=9, q=4), seed=i + 15, schlitz=2, bind=4), .25), k0)
        for L, (n, l, b, z, c) in enumerate([(je(voll=9, pc=8, q=4), .19, .060, .016, ('#b0702e', '#f8d090')), (je(voll=8, pc=7, q=3), .115, .050, .026, ('#e0a03c', '#ffe8a0'))]):   # Deckfedern in zwei Reihen
            for i in range(n): t = i / (n - 1); p = El + (W - El) * (.02 + .98 * t) + A3(q * .012, 0, z); a.teil(gl(feder(p, (q * .10, -1, -.05), (q * .45, .05, 1), l, b, c, '#ffe8a8', .06, n=je(voll=8, pc=6, q=3), seed=i + 25 + L * 9, schlitz=0), .4), k1)
        # Fang
        for i in range(3): w = q * (.5 + i * .55); a.teil(gl(dorn(kurve([(q * .040, 1.80, .02), (np.sin(w) * .082, 1.76, np.cos(w) * -.062), (np.sin(w + q * .3) * .080, 1.69 - .01 * i, np.cos(w + q * .3) * -.080), (np.sin(w + q * .5) * .064, 1.655 - .01 * i, np.cos(w + q * .5) * -.066)]), .017, .0015, 9, 'horn', ('#e8a030', '#2a1c14'), 3, seed=i, rille=.08), .5), kr)
    for i in range(5): u = (i - 2) / 2; a.teil(gl(feder((u * .016, 1.60, .070), (u * .30, -1, .10), (0, .1, 1), .34, .070, ('#8a4e22', '#e8b878'), '#f8e0a8', .06, n=je(voll=14, pc=9, q=4), seed=i + 35, schlitz=2, bind=5), .25), kr)
    # Bernstein über dem Falken
    a.kn('Bernstein', (0, 2.47, .03), auf=dict(t=(0, .03, -.02), s0=.95, s=1.25), ruhe=dict(t=[((0, .008, 0), 2, 0)]), dreh=((0, 1, 0), .08, .5, 1.4, 3), stoss=dict(s=1.3)); a.teil(tropfenstein(.030, .125, 7, ('#d86a04', '#ffe070'), 5).t(0, 2.480, .03) + schein((0, 2.475, .03), .13, '#ffa020', (0, 0, 1)) + schein((0, 2.475, .03), .13, '#ffa020', (1, 0, 0)), 'Bernstein')

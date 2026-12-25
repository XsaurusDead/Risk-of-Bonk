"""Die sechs Grundformen, je Rang eine."""
from besenteile import *


@besen('gewoehnlich', 0, 'Reisigbesen', '#ffb050', fq=.5, note='Krumm gewachsener Haselstock mit Birkenreisig, Strohkissen und einer kleinen Laterne am Bug.')
def _(a):
    a.biegung = standardbogen(.20, .06, wx=.07, wz=.05); HO, HE = '#86603c', '#caa070'
    pr = [(.070, -1.95), (.095, -1.7), (.104, -1.2), (.108, -.6), (.106, 0), (.103, .7), (.098, 1.5), (.094, 2.3), (.090, 3.1), (.088, 3.72)]; R = rad(pr); st = koernung(pr, 'rinde', HO, [(.6, .95, .34, .10), (2.6, 1.62, .42, .11), (4.6, 2.2, .30, .09), (1.7, 2.75, .48, .12), (5.4, .75, .3, .08), (3.4, 3.25, .30, .08)], wel=.07); a += st
    a += gl(dreh([(0, 3.735), (.030, 3.734), (.055, 3.730), (.078, 3.722), (.088, 3.70)], 28, 'eiche', '#e6c89a', hart=20), .05) + summe(gl(torus(r, .0045, 22, 5, stoff='eiche', c='#9a6a3c'), 0).t(0, 3.734 - .002 * i, 0) for i, r in enumerate((.022, .044, .066)))   # Sägeschnitt mit Jahresringen
    # Astansätze, einer mit Zweig und Blättern
    for w, y in ((2.6, 1.62),): a += gl(rohr([ri(w, .08, y), ri(w, .150, y + .03)], lambda t: .040 - .006 * t, 9, 'rinde', HO), 0) + setz(gl(dreh([(0, .003), (.030, .001), (.036, -.006)], 12, 'eiche', HE), 0), ri(w, .150, y + .03), ri(w, 1, .2))
    p0 = ri(1.7, .08, 2.78); zw = [p0, p0 + A3(-.03, .16, .13), p0 + A3(.01, .34, .20), p0 + A3(.09, .50, .22)]; k = a.kette('Zweig', zw[:3], fn=lambda j: dict(ruhe=dict(r=[(X_, 3 + 2 * j, 2, -j * .15), (Z_, 3, 3, .2)]), auf=dict(r=[(X_, 14 + 5 * j)]), extra={'Ladung': lambda p, j=j: dict(r=[(X_, 5 * sin(TAU * (p * 7 - j * .2)))])})); a.entlang(gl(dorn(kurve(zw), .034, .006, 9, 'rinde', (HO, '#6a8a3c'), 3), 0), k)
    for i in range(nq(9, 8, 5)): t = .35 + .65 * i / 8; q = np.array([np.interp(t, np.linspace(0, 1, 4), np.array(zw)[:, j]) for j in range(3)]); w = i * 2.4; a.teil(blatt1(q, (cos(w), .9, sin(w) * .8), .20 + .03 * (i % 3), .15, [('#3f7a26', '#a6d048'), ('#4d8a2c', '#c8dc58'), ('#8a7a24', '#e8c040')][i % 3], (-cos(w) * .4, -.2, 1), 'eiche', i), k[min(2, int(t * 3))])
    # geschnitzte Zeichen auf geschälter Rinde
    for y, n in zip((1.02, 1.22, 1.42), ('pfeil', 'raute', 'emm')): a += rune(n, .13, .0085, '#2a180c', mat='atlas').r(-90, 0, 0).t(0, y, R(y) * 1.03) if n != 'raute' else rune(n, .13, .0085, '#2a180c', mat='atlas').r(-90, 0, 0).t(0, y, R(y) * 1.03)
    ob = sattel(a, '#b89058', '#e0c890', 'samt', 'seil', w=(.42, .22), hoch=.12, heck=.10, nase=.03, g=0, drape=1.15, dick=.034)
    a.teil(flaeche(lambda u, v: ob(.28, .5) * 0 + np.stack([ob(.22 + .30 * uu, .46 + .22 * vv, .034) for uu, vv in zip(np.ravel(u), np.ravel(v))]).reshape(*np.shape(u), 3), 6 / S.q, 6 / S.q, 'samt', '#7a3a34'), 'Stab')   # Flicken
    P = [ob(u, v, .040) for u, v in ((.22, .46), (.52, .46), (.52, .68), (.22, .68))]; a += summe(rohr([P[i] * (1 - t) + P[(i + 1) % 4] * t, P[i] * (1 - t - .10) + P[(i + 1) % 4] * (t + .10) + A3(0, 0, .010)], .008, 4, 'seil', '#f4e4c0') for i in range(4) for t in np.linspace(.04, .84, nq(6, 5, 3)))
    buegel(a, '#d8b880', '#7a5a34', art='seil', zier='#a8784a')
    bund(a, -1.42, .150, 'seil', '#d8b070', n=6); bund(a, -1.92, .325, 'seil', '#c89a58', n=2, b=.020)
    w0, KE, en = reisig(a, -1.36, 2.02, .44, n=(300, 200, 84), farben=('#4a2e1a', '#9a6a3c', '#d8ac6c'), wirr=1.35, seed=3)
    for i in range(nq(10, 9, 5)): kt = KE[i % len(KE)]; e = en[i % len(KE)][0]; a.teil(blatt1(e * [1, 1, 1] + A3(0, .25 + .1 * (i % 3), 0), (sin(i * 2.), -1, cos(i * 1.7)), .19, .10, [('#a8761c', '#f0c040'), ('#8a3a14', '#e8782a'), ('#5a7a24', '#b8cc50')][i % 3], ri(i * 2.1), 'eiche', i), kt[-1])
    laterne(a, 'Laterne', (0, 3.42, -.07), 1.15); a += rohr(np.stack([cos(w := np.linspace(0, TAU, 14)) * .106, 3.42 + 0 * w, sin(w) * .106], 1), .017, 6, 'seil', '#d8b070')
    # Strohbüschel an der Bindung
    g = np.random.default_rng(5); n = nq(26, 18, 8); w = g.uniform(0, TAU, n); t = np.linspace(0, 1, 4); P = np.stack([cos(w)[:, None] * (.15 + .16 * t ** 1.4), -1.26 + .30 * t * g.uniform(.5, 1, (n, 1)), sin(w)[:, None] * (.15 + .16 * t ** 1.4)], -1); a += zweige(P, .012, .002, rampe(('#a87a34', '#e8c878'), g.uniform(0, 1, n)), rampe(('#c89a4c', '#f8e0a0'), g.uniform(0, 1, n)), 'blatt', 3, 0, 4)


@besen('selten', 0, 'Silberschweif', '#6ac8ff', note='Blau gebeizte Eiche mit Silberdraht. Ein silberner Mauersegler führt, vier Federflossen steuern in den Kurven mit.')
def _(a):
    a.biegung = standardbogen(.26, .06); ST, S2, BL, HB = '#8a9ac0', '#dfe8f8', '#2456b0', '#2a4688'
    pr = [(.080, -1.9), (.096, -1.5), (.104, -.9), (.106, -.2), (.102, .6), (.096, 1.4), (.090, 2.2), (.086, 2.9), (.092, 3.25), (.110, 3.45)]; R = rad(pr); a += gl(schaft(pr, 'eiche', HB, 40, fein=5), .52)
    for s in range(2): a += me(rohr(helix(.74, 3.10, lambda y: R(y) + .004, 2.6, n=nq(110, 66, 26), ph=s / 2), lambda t: .013 * (.45 + .55 * sin(t * pi)), nq(8, 6, 4) / S.q, 'metall', S2), S2)
    for y0, y1 in ((-.92, -.76), (.68, .82), (3.02, 3.20)): a += zierband(y0, y1, R(y0) + .010, R(y1) + .010, S2)
    a += runenreihe(1.05, 2.70, lambda y: R(y) * 1.02, ['pfeil', 'gamma', 'raute', 'haken', 'keil', 'pfeil'], .10, .0075, '#58b8ff', ph=0, seiten=1)
    sattel(a, '#2a4a9a', S2, 'leder', 'metall', muster='raute', nieten=S2, knopf=('#1050c0', '#a0e8ff'), g=.35); buegel(a, S2, '#26407e', zier='#6ac8ff')
    # Segler
    a += me(ringe(3.27, .094, .020, .022, S2, art='kordel'), S2); k = vogelkopf(a, 'Kopf', A3(0, 3.62, .02), 2.75, oben='#6a8cd8', unten='#f4f8ff', schnabel=('#e8eefc', '#4a5a80'), auge='#48c0ff', haken=.35, lang=.95, kamm='#d8ecff', g=.45, bart='#24407c')
    for i in range(nq(12, 11, 7)): n = nq(12, 11, 7); w = i * TAU / n; a.teil(gl(feder(ri(w, .105, 3.50), ri(w, .20, -1), ri(w), .40, .13, ('#3a68c0', '#c8dcff'), S2, .12, n=nq(12, 8, 4), seed=i, schlitz=1), .45), 'Stab')
    a.teil(auge_stein(A3(0, 3.62, .02) + A3(0, .115, .050) * 2.75, (0, .45, 1), .030, ('#1060e0', '#b8f0ff'), S2, 8), k)
    # Steuerflossen vorn und hinten
    for nm, y, sp, la in (('Flosse', 2.55, .62, 1.0), ('Leit', -1.08, .50, 1.05)):
        for q in (1, -1): federfluegel(a, nm, q, A3(q * .085, y, .02), sp, schwung=('#2c58b4', '#b0d0ff'), deck=('#7088c0', '#f0f6ff'), kiel=S2, haut=S2, nh=(7, 7, 4), breit=.26, laenge=la, hoch=.16, vor=-.06, g=.4, lagen=1, b=dict(idle=(5, 2), fahrt=(3, 5), kraft=24, fege=16, ruhe=0, v=.0 if y > 0 else .3))
    # Schweif: dunkle Ruten, darüber lange Silberfedern
    a += me(dreh(spline([(.10, -1.16), (.150, -1.22), (.176, -1.32), (.168, -1.46), (.190, -1.56), (.172, -1.62), (.12, -1.63)], 4), 36, 'metall', ST, hart=50), ST) + zierband(-1.50, -1.36, .176, .172, S2) + summe(auge_stein(ri(w, .176, -1.43), ri(w), .034, ('#1050c0', '#a0e8ff'), S2, 8, i) for i, w in enumerate(np.arange(4) * TAU / 4 + OBEN))
    w0, KE, en = reisig(a, -1.58, 1.95, .40, n=(220, 140, 60), farben=('#16284e', '#3a66b8', '#a8ccff'), stoff='horn', form=SCHLANK, wirr=.45, g=.35, seed=5, tempo=(6, 8))
    for i in range(nq(16, 14, 8)):
        n = nq(16, 14, 8); w = (i + .5) * TAU / n; kt = KE[int(((w % TAU) / TAU) * len(KE)) % len(KE)]; l = 1.95 - .32 * (i % 2); c = [('#3a68c8', '#d8ecff'), ('#c8d8f4', '#ffffff')][i % 2]; f = feder(ri(w, .16, -1.60), ri(w, .22, -1), ri(w), l, .25, c, S2, .16, n=nq(26, 15, 6), seed=i + 20, schlitz=4); a.entlang(gl(f, .35), kt)
        if i % 2 == 0: a.teil(tropfenstein(.024, .10, 6, ('#2a80f0', '#d0f4ff'), i).t(*(ri(w, .16 + l * .215 - .16 * l * .95, -1.60 - l * .95))), kt[-1])
    fahrtlicht(a, -1.7, 2.7, .55, ['#4ab0ff', '#b8e4ff'], 6, .10)


@besen('episch', 0, 'Amethystkralle', '#b45cff', fq=.4, note='Drei Dornenranken winden sich um einen Lichtkern. Vorn hält eine Silberkralle den schwebenden Amethyst, hinten wächst ein Schweif aus Kristall.')
def _(a):
    a.biegung = standardbogen(.24, .06); V1, V2, SI_, LI = '#3a2058', '#6a3a9a', '#cfc4ea', '#b050ff'
    pr = [(.085, -1.9), (.104, -1.5), (.108, -.8), (.108, .0), (.106, .72), (.100, .84)]; R = rad(pr); a += gl(schaft(pr, 'eiche', V1, 36, mod=lambda w, y: 1 + .04 * cos(3 * w + y * 5), fein=5), .45); a += adern_rund(schaft(pr, 'eiche', V1, 24), 7, -1.0, .8, .008, LI, 3)
    a += zierband(.70, .88, .118, .118, SI_, rand=.020)
    # Drei Ranken um den Lichtkern (offener Vorderstiel)
    RR = lambda y: .070 + .055 * sin(pi * np.clip((y - .85) / 2.25, 0, 1)) ** .7
    for s in range(3):
        m, P = ranke(.80, 3.16, RR, 1.35, .052, .040, 'rinde', V2, ph=s / 3, n=12, rille=.07, seed=s + 2, wob=.006); a += gl(m, .25)
        for j in range(nq(8, 7, 4)): p = P[int((j + .6) / nq(8, 7, 4) * (len(P) - 1))]; d = norm(p * [1, 0, 1]); a += gl(dorn([p + d * .03, p + d * .10 + A3(0, .05, 0)], .017, .001, 6, 'horn', (V2, '#e8d0ff'), 1, rille=0), .5)
    k = a.kn('Kern', (0, 2, 0), ruhe=dict(s=[((.18, 0, .18), 3, 0)]), auf=dict(s0=(1, 1, 1), s=(1.5, 1, 1.5))); a.teil(facetten([(0, .86, 0), (.030, .96, 0), (.044, 1.5, 1), (.050, 2.0, 2), (.044, 2.5, 3), (.030, 3.02, 4), (0, 3.12, 4)], 6, '#7a1ce0', '#f0b0ff', seed=4) + lichtband([(0, y, 0) for y in np.linspace(.9, 3.1, 14)], .30, LI, BAND, X_) + lichtband([(0, y, 0) for y in np.linspace(.9, 3.1, 14)], .30, LI, BAND, Z_), k)
    sattel(a, '#4a2080', SI_, 'samt', 'metall', muster='raute', nieten=SI_, knopf=('#6a10d0', '#f0a8ff'), g=.12); buegel(a, SI_, '#3a2058', zier=LI)
    # Kralle mit Amethyst
    a += me(dreh(spline([(.075, 3.06), (.120, 3.12), (.135, 3.20), (.112, 3.28), (.125, 3.36), (.09, 3.40), (0, 3.40)], 4), 36, 'metall', SI_, hart=50), SI_) + zierband(3.13, 3.24, .134, .126, SI_, rand=.014)
    for i in range(5):
        w = i * TAU / 5 + OBEN; k = a.kn(f'Finger{i}', ri(w, .10, 3.34), auf=dict(r=[(aus(w), 20)]), ruhe=dict(r=[(aus(w), 3, 2, i / 5)]), stoss=dict(r=[(aus(w), 24)]), von=.1 * i); a.teil(kralle(w, .10, 3.33, .30, 4.02, .10, .040, SI_, haken=.05, g=.8), k); a.teil(auge_stein(ri(w, .285, 3.62), ri(w, 1, -.15), .024, ('#6a10d0', '#f0a8ff'), SI_, 7), k)
    k = a.kn('Amethyst', (0, 3.74, 0), auf=dict(t=(0, .10, 0), s0=1, s=1.14), ruhe=dict(t=[((0, .025, 0), 2, 0)]), dreh=(Y_, .06, .3, .9, 3), stoss=dict(s=1.3)); a.teil(tropfenstein(.165, .62, 8, ('#4a08c0', '#f4a0ff'), 5).t(0, 3.74, 0) + schein((0, 3.74, 0), .50, LI, X_) + schein((0, 3.74, 0), .50, LI, Z_), k)
    kreisend(a, 'Splitter', 3.80, .46, nq(6, 6, 4), lambda i: tropfenstein(.034, .17, 5, ('#6a14e0', '#f0b8ff'), i + 3).r(0, 0, 20 * (i % 3)), (.12, .7))
    kz = a.kn('Bogen', (0, 3.74, 0), auf=dict(s0=.004, s=1.0), stoss=dict(s=1.4), dreh=(Y_, .3, .5, 1.1, 2)); a.teil(summe(blitz(ri(i * 2.1, .16, 3.70), ri(i * 2.1 + .5, .46, 3.80 + .1 * (i % 2)), .05, '#d8a0ff', i, .20, 6) for i in range(nq(5, 4, 3))), kz)
    # Schweif: Kristallspieße, dazwischen dunkle Ruten und Lichtfäden
    a += me(dreh(spline([(.10, -1.16), (.165, -1.22), (.190, -1.36), (.170, -1.50), (.205, -1.60), (.16, -1.64)], 4), 36, 'metall', SI_, hart=50), SI_) + summe(kralle(i * TAU / 6 + OBEN, .17, -1.24, .235, -1.95, .24, .026, SI_, g=.8) for i in range(6))
    w0, KE, en = reisig(a, -1.55, 1.75, .36, n=(120, 80, 34), farben=('#1e0e34', '#4a2880', '#a070e0'), wirr=.7, g=.3, seed=7, eng=.15)
    g = np.random.default_rng(2)
    for i in range(nq(44, 32, 16)):
        w = i * 2.39996; kt = KE[int(((w % TAU) / TAU) * len(KE)) % len(KE)]; t = g.uniform(0, 1); y = -1.56 - .75 * t; rr = .10 + .18 * sin(pi * min(1, t + .2)); a.teil(spitze(ri(w, rr, y), ri(w, .42 - .18 * t, -1), g.uniform(.55, 1.15) * (1 - .15 * t), g.uniform(.040, .072), 5, ('#4a10b0', '#f0b0ff') if i % 3 else ('#7a30e0', '#ffe0ff'), 'kristall', 'leucht', i, ringe=3), kt[min(len(kt) - 1, int(t * 1.6))])
    fahrtlicht(a, -1.7, 2.5, .60, ['#a040ff', '#e8a0ff'], 5, .11, BLITZ); a.teil(schein((0, -1.62, 0), .55, LI, Y_), w0)


@besen('legendaer', 0, 'Phönixschwinge', '#ff7a18', note='Goldener Phönix mit zwei großen Schwingen, die wirklich schlagen. Der Schweif brennt aus langen Glutfedern, in voller Fahrt schlagen Flammen heraus.')
def _(a):
    a.biegung = standardbogen(.30, .08); RT, G2, OR = '#7a1410', '#ffe090', '#ff6a14'
    pr = [(.085, -1.9), (.100, -1.5), (.108, -.8), (.110, .0), (.106, .8), (.100, 1.6), (.096, 2.3), (.104, 2.8), (.120, 3.1)]; R = rad(pr); a += gl(schaft(pr, 'lack', RT, 40, fein=5), .55)
    for y0, y1 in ((-1.02, -.80), (.70, .92), (1.95, 2.12)): a += zierband(y0, y1, R(y0) + .012, R(y1) + .012, GO, rand=.018)
    for s in range(3): a += me(rohr(helix(.95, 1.92, lambda y: R(y) + .006, .9, n=nq(50, 34, 14), ph=s / 3), lambda t: .014 * (.4 + .6 * sin(t * pi)), nq(8, 6, 4) / S.q, 'metall', GO), GO)
    a += runenreihe(1.12, 1.76, lambda y: R(y) * 1.03, ['omega', 'blitz', 'omega'], .11, .0085, OR, ph=0)
    sattel(a, '#8a1a14', GO, 'samt', 'metall', muster='raute', nieten=GO, knopf=('#d02004', '#ffd060'), heck=.22, g=.12); buegel(a, GO, '#5a120e', zier='#ff9a20')
    # Brust und Hals aus Goldfedern, Kopf mit Federkrone
    KO = '#ffc040'
    for j in range(nq(7, 6, 4)):
        y = 2.30 + j * (.98 / nq(7, 6, 4)); n = nq(12, 11, 7); r = R(y) + .02 + .035 * sin(pi * j / nq(7, 6, 4))
        for i in range(n): w = (i + .5 * (j % 2)) * TAU / n; a += gl(feder(ri(w, r, y + .10), ri(w, .16, -1), ri(w), .36, .115, (['#c02008', '#e04a0c', '#ff8a14'][min(2, j * 3 // nq(7, 6, 4))], '#ffd050'), G2, .10, n=nq(9, 6, 3), seed=i + j * 13, schlitz=0), .5)
    k = vogelkopf(a, 'Kopf', A3(0, 3.42, .03), 3.1, oben='#d8400c', unten='#ffb83a', schnabel=('#ffd040', '#b05a08'), auge='#fff080', kamm='#ff4a10', g=.40, bart='#a01408')
    for i in range(nq(7, 7, 5)): n = nq(7, 7, 5); u = (i - (n - 1) / 2) / ((n - 1) / 2); q = a.kn(f'Krone{i}', (u * .06, 3.66, .20), k, ruhe=dict(r=[(X_, 5, 2, i * .1)]), auf=dict(r=[(X_, 24)]), stoss=dict(r=[(X_, -26)]), extra={'Ladung': lambda p, i=i: dict(r=[(X_, 5 * sin(TAU * (p * 7 + i * .13)))])}); l = .72 - .20 * abs(u); a.teil(gl(feder((u * .06, 3.68, .20), (u * .45, -.75, .80 - .2 * abs(u)), (u * .2, .75, .75), l, .085, ('#e02808', '#ffc030'), G2, .22, n=nq(16, 10, 5), seed=i, schlitz=2), .3) + tropfenstein(.026, .10, 6, ('#ff5a08', '#fff080'), i).t(*(A3(u * .06, 3.68, .20) + norm(A3(u * .45, -.75, .80 - .2 * abs(u))) * l * .97 - A3(0, .75, .75) * .20 * l)), q)
    # Schwingen
    for q in (1, -1): federfluegel(a, 'Schwinge', q, A3(q * .10, 2.62, .05), 1.95, schwung=('#c01c06', '#ff9a1c'), deck=('#e85a10', '#ffd458'), kiel=G2, haut=GO, nh=(12, 10, 7), breit=.27, laenge=.66, hoch=.18, vor=.10, g=.22, lagen=2, b=dict(idle=(11, 3), fahrt=(9, 5), kraft=48, fege=14, ruhe=4), spitz=('#ff5a08', '#fff080') if S.art != 'q' else None, stein=('#c01004', '#ffb060'))
    # Schweif aus Glutfedern
    a += me(dreh(spline([(.10, -1.14), (.160, -1.20), (.186, -1.34), (.164, -1.48), (.196, -1.58), (.15, -1.62)], 4), 36, 'metall', GO, hart=50), GO) + zierband(-1.42, -1.26, .186, .186, GO, rand=.016) + summe(auge_stein(ri(w, .196, -1.34), ri(w), .036, ('#c01004', '#ffb060'), G2, 8, i) for i, w in enumerate(np.arange(5) * TAU / 5 + OBEN))
    w0, KE, en = reisig(a, -1.55, 1.7, .34, n=(110, 74, 30), farben=('#3a0a06', '#a02408', '#ff8a18'), wirr=.8, seed=9, eng=.14)
    for L, (n, l, b, sp) in enumerate(((nq(14, 12, 7), 1.75, .26, .26), (nq(11, 9, 6), 2.45, .22, .16))):
        for i in range(n):
            w = (i + .5 * L) * TAU / n; kt = KE[int(((w % TAU) / TAU) * len(KE)) % len(KE)]; l_ = l * (1 - .10 * (i % 3)); a.entlang(gl(feder(ri(w, .15, -1.58), ri(w, sp, -1), ri(w), l_, b, [('#b81404', '#ff8a14'), ('#d83408', '#ffc02c'), ('#a00c06', '#ff6a10')][(i + L) % 3], G2, .14, n=nq(24, 13, 6), seed=i + 40 + L * 20, schlitz=4), .2), kt)
            if L: a.teil(tropfenstein(.034, .13, 7, ('#e02a04', '#ffe060'), i).t(*ri(w, .15 + l_ * (sp - .14) * .97, -1.58 - l_ * .96)), kt[-1])
    k = a.kn('Feuer', (0, -1.7, 0), w0, auf=dict(s0=(.45, .30, .45), s=(1.25, 1.25, 1.25)), ruhe=dict(s=[(.07, 5, 0)]), stoss=dict(s=(1.3, 1.7, 1.3)), dreh=(Y_, .04, .3, .8, 2)); n = nq(9, 8, 5); a.teil(summe(flammen(ri(i * TAU / n, .16, -1.66), ri(i * TAU / n, .24, -1), 1.75 - .5 * (i % 2), .42, OR if i % 2 else '#ffae30', 2, 0, 3 + i) for i in range(n)), k)


@besen('mythisch', 0, 'Drachenwyrm', '#ff3a1a', fq=.22, note='Der Besen ist ein Drache: Er blickt in die Kurve, reißt in voller Fahrt das Maul auf, schlägt mit den Hautflügeln und zieht einen Schweif aus Stacheln und Glut.')
def _(a):
    a.biegung = lambda y: (0 * y, .34 * np.clip((y - .9) / 2.4, 0, 2) ** 1.6 - .16 * np.clip((y - 2.9) / 1.0, 0, 2) ** 2 - .06 * np.clip((-y - .7) / 2, 0, 2) ** 1.6); H = ('#1c0c12', '#5a141c', '#b84a28'); GL = '#ff4a12'; HR = ('#1a1016', '#c8a888')
    pr = [(.105, -1.95), (.128, -1.5), (.136, -.9), (.132, -.2), (.128, .5), (.134, 1.1), (.150, 1.7), (.158, 2.2), (.150, 2.7), (.160, 3.05), (.17, 3.2)]; R = rad(pr); m = schaft(pr, 'schuppe', '#ffffff', 40, mod=lambda w, y: 1 + .05 * cos(2 * w) - .05 * sin(w), fein=5); h = np.clip(m.P[:, 2] / .16 * .5 + .5, 0, 1); m.C = m.C * rampe(H[::-1], .12 + .88 * h); a += gl(m, .42)
    a += adern_rund(schaft(pr, 'schuppe', '#ffffff', 24), 10, -1.2, 2.6, .0095, GL, 4, .7)
    # Bauchschienen und Rückenzacken
    for i in range(nq(26, 20, 10)): n = nq(26, 20, 10); y = .75 + 2.35 * i / n; r = R(y); w = np.linspace(-2.35, -.79, nq(9, 7, 5)); a += gl(rohr(np.stack([cos(w) * r * 1.01, y + .02 * sin((w + 2.35) / 1.56 * pi), sin(w) * r * 1.05], 1), 1.0, stoff='horn', c='#c87848', quer=[(-.010, -.052), (.020, -.040), (.024, .030), (-.010, .056)], up=(0, 1, 0)), .35)
    for i in range(nq(17, 15, 9)): n = nq(17, 15, 9); y = .92 + 2.2 * i / n; g_ = .13 + .10 * sin(pi * (i + 1) / (n + 1)); a += gl(dorn(kurve([(0, y, R(y) * .92), (0, y - .03, R(y) + g_ * .55), (0, y - .11, R(y) + g_)]), .034, .002, 8, 'horn', HR, 2, seed=i, rille=.05).s_(.62, 1, 1), .45)
    sattel(a, '#2a1216', '#8a7060', 'leder', 'metall', z0=.150, muster='streif', nieten='#b89a80', knopf=('#c01004', '#ff9050'), heck=.24, g=.3); buegel(a, '#6a5a5a', '#2a1216', zier='#ff5a20')
    drachenkopf(a, 'Kopf', A3(0, 3.34, .02), 1.28, haut=H, horn=HR, auge='#ffd020', maul=(-6, -27))
    for q in (1, -1):
        hautfluegel(a, 'Fluegel', q, A3(q * .12, 1.72, .08), 1.05, haut=('#3a0a10', '#c03a18'), knochen=('#2a0e14', '#7a2a24'), ader=GL, b=dict(idle=(12, 2), fahrt=(9, 4), kraft=50, fege=20, ruhe=8))
        for j in range(2):   # Beine mit Krallen, angelegt
            y = 2.32 if j == 0 else -.98; k = a.kn(f'Bein{j}{"r" if q > 0 else "l"}', (q * .12, y, -.06), ruhe=dict(r=[(X_, 4, 2, j * .3 + q * .1)]), auf=dict(r=[(X_, -16)]), lenk=dict(k=(Y_, 10), s=(X_, 10), z=.5)); P = kurve([(q * .10, y, -.05), (q * .24, y - .12, -.14), (q * .20, y - .02, -.30), (q * .22, y + .02, -.38)]); a.teil(gl(dorn(P, .075, .026, 12, 'schuppe', (H[2 - 1], H[0]), 3, rille=.04), .4), k)
            for i in range(3): w = (i - 1) * .5; a.teil(gl(dorn(kurve([(q * .22, y + .02, -.38), (q * .22 + sin(w) * .08, y + .10 * cos(w), -.40), (q * .22 + sin(w) * .12, y + .17 * cos(w), -.46)]), .024, .002, 8, 'horn', ('#3a2024', '#f0e0c8'), 2, rille=0), .5), k)
    # Schwanz: Stachelbündel mit Glut
    a += gl(schaft([(.13, -1.30), (.175, -1.42), (.185, -1.56), (.16, -1.70), (.12, -1.74)], 'schuppe', H[1], 34), .4)
    for j in range(2):
        for i in range(nq(12, 11, 7)): n = nq(12, 11, 7); w = (i + .5 * j) * TAU / n; a += gl(dorn(kurve([ri(w, .15, -1.32 - .16 * j), ri(w, .27, -1.40 - .16 * j), ri(w, .33, -1.66 - .16 * j)]), .034, .002, 8, 'horn', HR, 2, seed=i, rille=.06), .45)
    w0, KE, en = reisig(a, -1.62, 1.95, .42, n=(150, 100, 42), farben=('#140a0c', '#4a1a1a', '#a03a1c'), stoff='horn', r=.024, wirr=.6, g=.4, seed=11, spitze=.05)
    g = np.random.default_rng(3)
    for i in range(nq(26, 20, 11)):
        w = i * 2.39996; kt = KE[int(((w % TAU) / TAU) * len(KE)) % len(KE)]; l = g.uniform(1.2, 2.1); t = np.linspace(0, 1, 5); a.entlang(dorn(np.stack([cos(w) * (.12 + .34 * sin(t * 2.2)), -1.66 - l * t, sin(w) * (.12 + .34 * sin(t * 2.2))], 1), .030, .003, 7, 'weiss', ('#ffb030', '#d01804'), 2, seed=i, rille=0, mat='leucht'), kt)
    k = a.kn('Feuer', (0, -1.8, 0), w0, auf=dict(s0=(.35, .22, .35), s=(1.2, 1.2, 1.2)), ruhe=dict(s=[(.07, 5, 0)]), stoss=dict(s=(1.3, 1.7, 1.3)), dreh=(Y_, -.04, -.3, -.8, -2)); n = nq(8, 7, 4); a.teil(summe(flammen(ri(i * TAU / n, .16, -1.75), ri(i * TAU / n, .24, -1), 1.8 - .5 * (i % 2), .44, ['#ff3a08', '#c01430'][i % 2], 2, 0, 3 + i) for i in range(n)), k)


@besen('goettlich', 0, 'Himmelsthron', '#ffe08a', fq=.05, pc=.66, note='Elfenbein und Gold. Vorn kreisen vier Himmelsreife um eine kleine Sonne, sechs Lichtschwingen tragen ihn, und der Schweif besteht aus goldenen Strahlen und Sternen.')
def _(a):
    a.biegung = standardbogen(.34, .08); EL, WG, LG, LB = '#fff6e4', '#fff4d0', '#ffd060', '#a8dcff'
    pr = [(.080, -1.9), (.098, -1.5), (.108, -.8), (.110, .0), (.104, .7), (.092, 1.1), (.086, 1.7), (.092, 2.3), (.106, 2.7), (.120, 2.92)]; R = rad(pr); a += gl(schaft(pr, 'knochen', EL, 44, fein=5, mod=lambda w, y: 1 + .035 * cos(8 * w + y * 3) * np.clip((y - .9) * 3, 0, 1) * np.clip((2.6 - y) * 3, 0, 1)), .55)
    for y0, y1 in ((-1.04, -.80), (.70, .94), (2.42, 2.62)): a += zierband(y0, y1, R(y0) + .014, R(y1) + .014, GO, rand=.020)
    for s in range(2): a += me(ranke(.98, 2.38, lambda y: R(y) + .002, 1.6, .017, .012, 'metall', GO, ph=s / 2, n=8, rille=0, mat='atlas')[0], '#ffffff').f(GO)
    for i in range(nq(12, 10, 6)): n = nq(12, 10, 6); y = 1.05 + 1.28 * i / n; w = 1.6 * TAU * (y - .98) / 1.4 + (i % 2) * pi; a += me(blaetter(ri(w, R(y) + .02, y)[None], norm(ri(w + 1.2, .5, .9))[None], ri(w)[None], .17, .075, lin(GO)[None], 'spitz', nq(2, 2, 1), 'metall', 'atlas', weich=.2), '#ffffff')
    a += runenreihe(1.14, 2.22, lambda y: R(y) * 1.05, ['omega', 'raute', 'dach', 'sanduhr'], .11, .0085, '#ffb820', ph=0)
    sattel(a, '#fff0d0', GO, 'samt', 'metall', muster='raute', nieten=GO, knopf=('#ffb010', '#fff8c0'), heck=.30, g=.25); buegel(a, GO, '#e8d8b8', zier=LB)
    # Sonne mit Himmelsreifen
    C = A3(0, 3.62, 0); a += me(dreh(spline([(.10, 2.88), (.155, 2.96), (.135, 3.06), (.075, 3.12), (.060, 3.18), (0, 3.18)], 4), 40, 'metall', GO, hart=50), GO)
    for q in (1, -1): a += me(rohr(kurve([(q * .07, 3.08, 0), (q * .34, 3.18, 0), (q * .585, 3.42, 0), (q * .60, 3.62, 0)]), lambda t: .034 - .012 * t, nq(12, 9, 5) / S.q, 'metall', GO), GO) + me(kugel(.045, 14, 'metall', GO).t(q * .60, 3.62, 0), GO)
    kv = 'Stab'
    for i, (r, ax, tp) in enumerate(((.545, X_, (.05, .22)), (.455, Z_, (-.07, -.34)), (.365, X_, (.10, .50)), (.28, Z_, (-.14, -.8)))):
        kv = a.kn(f'Reif{i}', C, kv, dreh=(ax, tp[0], tp[0] * 2, tp[1], tp[1] * 2), stoss=dict(s=1.08)); m = me(reif(r, profil(.014, .030, .3), nq(60, 44, 26), 'metall', [GO, SI][i % 2], fl=True), [GO, SI][i % 2]) + summe(auge_stein(ri(w, r + .012), ri(w), .022, (('#ffb010', '#fff8c0') if i % 2 == 0 else ('#2a88ff', '#d8f4ff')), WG, 7, j) for j, w in enumerate(np.arange(nq(4, 4, 2)) * TAU / nq(4, 4, 2) + .4)); m = m + summe(rune(list(RUNEN)[(i * 3 + j) % 14], .055, .0055, '#ffc840').r(0, 0, 0).t(0, 0, r + .016).r(0, j * 360 / 8 + 20, 0) for j in range(nq(8, 6, 0)))
        m = m.r(0, 0, 90) if ax == X_ and i == 0 else m.r(90, 0, 0) if ax == Z_ else m; a.teil(ort(m, C), kv)
    k = a.kn('Sonne', C, auf=dict(s0=.85, s=1.18), ruhe=dict(s=[(.05, 3, 0)]), dreh=(Y_, .05, .2, .6, 2), stoss=dict(s=1.5)); a.teil(ort(facetten([(0, -.14, 0), (.085, -.105, 0), (.135, -.02, 1), (.125, .06, 2), (.07, .12, 3), (0, .145, 3)], 9, '#ffa010', '#fffbd0', seed=4), C) + summe(ort(spitze(d * .13, d, .16 if i % 2 else .11, .022, 4, ('#ffb020', '#fffce0'), 'weiss', 'leucht', i, ringe=1, schief=0), C) for i, d in enumerate(kug(nq(18, 14, 8)))) + summe(schein(C, .62, '#ffb030', d) for d in (X_, Y_, Z_)), k)
    # Sechs Lichtschwingen
    for j, (y, sp, ru, z) in enumerate(((2.30, 1.55, 14, .05), (1.72, 1.15, 40, .06), (2.02, 1.0, -26, -.02))):
        for q in (1, -1): federfluegel(a, f'Schwinge{j}', q, A3(q * .085, y, z), sp, schwung=('#ffe6a8', '#ffffff'), deck=('#ffd878', '#fffaf0'), kiel=GO, haut='#ffe8b0', nh=(10, 8, 5), breit=.26, laenge=.74, hoch=.14, vor=.10, g=.35, lagen=nq(2, 2, 1) if j == 0 else 1, b=dict(idle=(8, 2), fahrt=(7, 4), kraft=40, fege=18, ruhe=ru, v=j * .16))
    # Heiligenschein hinter dem Sattel
    k = a.kn('Schein', (0, -.86, .62), ruhe=dict(t=[((0, 0, .02), 2, 0)]), dreh=(Y_, .03, .08, .22, .8), auf=dict(s0=1, s=1.06), stoss=dict(s=1.2)); H = me(reif(.40, profil(.010, .024, .3), nq(56, 40, 24), 'metall', GO, fl=True), GO) + me(reif(.31, profil(.007, .014, .3), nq(48, 36, 20), 'metall', GO, fl=True), GO)
    for i in range(nq(16, 16, 8)): n = nq(16, 16, 8); w = i * TAU / n; l = .20 if i % 2 == 0 else .12; H = H + me(dorn([ri(w, .40), ri(w, .40 + l)], .020, .001, 5, 'metall', (GO, '#fff8d0'), 1, rille=0), '#ffffff')
    H = H + schein((0, 0, 0), .62, '#ffc850', Y_); a.teil(ort(H, (0, -.86, .62)), k)
    # Schweif: goldene Strahlen, Lichtfäden, Sterne
    a += me(dreh(spline([(.10, -1.14), (.165, -1.20), (.195, -1.36), (.170, -1.50), (.21, -1.60), (.16, -1.64)], 4), 40, 'metall', GO, hart=50), GO) + zierband(-1.44, -1.28, .194, .192, GO, rand=.016) + summe(auge_stein(ri(w, .200, -1.36), ri(w), .036, ('#2a88ff', '#d8f4ff'), WG, 8, i) for i, w in enumerate(np.arange(6) * TAU / 6 + OBEN))
    w0, KE, en = reisig(a, -1.55, 2.1, .44, n=(170, 116, 48), farben=('#b07818', '#ffd060', '#fff8d8'), stoff='metall', r=.0135, form=BUSCH, wirr=.35, g=.9, seed=13, spitze=.08); g = np.random.default_rng(4)
    for i in range(nq(26, 20, 10)):
        w = i * 2.39996; kt = KE[int(((w % TAU) / TAU) * len(KE)) % len(KE)]; l = g.uniform(1.3, 2.4); t = np.linspace(0, 1, nq(10, 8, 5)); P = np.stack([cos(w) * (.13 + .42 * sin(t * 2.4)), -1.60 - l * t, sin(w) * (.13 + .42 * sin(t * 2.4))], 1); a.entlang(lichtband(P, .075, [LG, LB, '#ffffff'][i % 3], FADEN, ri(w + pi / 2)), kt)
        if i % 2 == 0: a.teil(ort(facetten([(0, -.05, 0), (.034, 0, 0), (0, .05, 0)], 4, '#ffc030', '#ffffff', seed=i).r(0, 0, 0), P[-1]) + schein(P[-1], .11, [LG, LB][i // 2 % 2], ri(w)), kt[-1])
    fahrtlicht(a, -1.7, 2.9, .68, ['#ffc040', '#fff0b0', '#90d0ff'], 6, .12, BAND)
    kreisend(a, 'Stern', -.95, .56, nq(5, 5, 3), lambda i: ort(facetten([(0, -.06, 0), (.026, 0, 0), (0, .06, 0)], 4, '#ffd040', '#ffffff', seed=i) + facetten([(0, -.045, 0), (.02, 0, 0), (0, .045, 0)], 4, '#ffd040', '#ffffff', seed=i).r(0, 0, 90), (0, 0, 0)) + schein((0, 0, 0), .10, LG, Y_), (.06, .35))

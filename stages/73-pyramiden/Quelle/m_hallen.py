"""Die sechs Innenhallen zu den neuen Pyramiden: Wände, Boden, Decke, Wandleuchten. Grundriss wie bisher (Wände bei ±9,4, Wandhöhe 2,9, Boden 4 cm über
dem Nullpunkt, Tür bei +z); bis 3 m vor der Wand folgt die Decke der bisherigen Schräge, dort hängt das Spiel Wurzeln und Sandfälle auf."""
from kern import *
from kern import _figur, _netz
from m_aussen import busch, glasdorn, leiterbahn, medaillon, djed, GOLD as _g
G = 'Neue Pyramiden innen'
def waende(a, seed, **k): a += sum((saalwand(tor=TOR if f == 0 else 0, seed=seed + f * 5, **k).t(0, 0, -HI).r(0, f * 90 + 180, 0) for f in range(4)), M())
def lichter(a, art, seed):
    if nah():
        for i, (x, z, w) in enumerate(FACKELN): leuchte(a, art, x, z, w, seed + i)
def kanten(L, c=GOLD, st='metall', r=.05, g=1.):
    """Zierleisten an den Knicken der Decke: L = (halbe Weite, Höhe)."""
    return sum((rohr([(-q, y, -q), (q, y, -q)], r, seg(8, 5, 3), st, c, g, zu=False).r(0, k * 90, 0) for q, y in L for k in range(4)), M()) if nah() else M()
def grate(L, c=GOLD, r=.06, st='metall', g=1.):
    return sum((rohr([(q, y, q) for q, y in L], r, seg(8, 5, 3), st, c, g, zu=False).r(0, k * 90, 0) for k in range(4)), M()) if nah() else M()
def unten(m, y): return m.r(90, 0, 0).t(0, y, 0)   # Vorderseite schaut nach unten


@modell('PyrStufen_Halle', 'Halle der blauen Kacheln', G, stufen=2, ao=0.30, misch=.01, note='Kraggewölbe in fünf Absätzen mit blauen Fayencekacheln, Djed-Fries, Lotusleuchten')
def halle_stufen(a):
    a.ausmisten = alles_behalten; BL = ['#1f8fa8', '#2cbcab', '#2c6fc0', '#38a8c8', '#1c6f9c']
    waende(a, 3000, farben=('#f0dcb4', '#e8cc9a'), cm=HELLS, kachel=(.42, 2.30, BL, 30, 9), baender=((.36, .16, 'borte', '#ffffff'), (2.42, .26, 'gold', '#ffffff')), kehle=(TUERKIS, CREME_, LAPIS, CREME_))
    a += saalboden(HI, 10, seed=3010, muster_=lambda i, j, n: '#f2e2c0' if (i + j) % 2 else ('#2f8fa6' if min(i, j, n - 1 - i, n - 1 - j) in (1, 3) else '#d8b88a'), stoff='stein')
    if nah(): a += sum((block(.02, .02, .02, 1, GOLD, 0, 0),), M()) if False else scheibe_(1.35, .052, 'email', '#1c6f9c', .35, n=(48, 28, 14)) + dreh([(1.35, .045), (1.40, .062), (1.48, .062), (1.52, .045)], seg(48, 28, 14), 'metall', GOLD, 1., laengs=False, hohl=False)
    L = [(HI, WH, None, None, 0, 'atlas')]; r, y = HI, WH
    for i in range(6):   # Absätze: Stirn mit Kacheln, Untersicht aus Stein
        y2 = y + .74; L.append((r, y2, 'email' if i % 2 == 0 else 'stein', BL[i % 5] if i % 2 == 0 else '#f0dcb4', .3 if i % 2 == 0 else 0, 'atlas')); r2 = r - .62; L.append((r2, y2, 'stein', '#d8b88a', 0, 'atlas')); r, y = r2, y2
        if nah():
            if i % 2 == 0: a += sum((kacheln(2 * r + 1.2, .60, 30 - 3 * i, 2, BL, 3020 + i * 4 + k, z=.03).t(0, y2 - .68, -(r + .62)).r(0, k * 90, 0) for k in range(4)), M())
            elif S.art != 'q': a += sum((fries(2 * r + 1.2, .44, 'gold').t(0, y2 - .40, -(r + .62) + .03).r(0, k * 90, 0) for k in range(4)), M())
            a += kanten([(r + .62, y2 - .03)], r=.045)
    L += [(r, y + .9, 'email', '#2a6ab4', .3, 'atlas')]; a += ringe4(L) + deckel(r, y + .9, 'email', '#2a5cae', .3); yd = y + .9
    if nah():   # Himmelsgöttin als goldener Sonnenlauf: Strahlen, geflügelte Sonne
        a += sum((unten(lochplatte(np.array([(-.10, 1.2), (.10, 1.2), (.03, 3.6 if k % 2 else 2.7), (-.03, 3.6 if k % 2 else 2.7)]), [], 0, 'metall', GOLD, g=1.).r(0, 0, k * 22.5), yd - .03) for k in range(16)), M()) + unten(dreh([(1.05, 0), (1.10, .05), (.96, .08), (.90, .02), (0, .02)], seg(40, 22, 12), 'metall', GOLD, 1., laengs=False).r(90, 0, 0), yd - .02); a.teil(unten(scheibe_(.86, .06, 'weiss', '#ffd070', 0., n=(40, 22, 12), mat='sonne').r(90, 0, 0), yd), (0, yd, 0), pulst(.03, 3)); a += sterne(a, r - .2, yd, 60, 3050)
    lichter(a, 'lotus', 3060)


@modell('PyrKnick_Halle', 'Sternwarte', G, stufen=2, ao=0.28, misch=.01, note='Nachtblaues Zeltdach voller Sterne, drehender Tierkreis mit Planeten an der Decke, Mondleuchten')
def halle_knick(a):
    a.ausmisten = alles_behalten; NB = '#2c46a4'
    waende(a, 3100, farben=('#f6ecd6', '#fffaf0'), cm='#fbf4e4', baender=((.28, .34, 'gold', '#ffffff'), (2.36, .30, 'borte', '#ffffff')), figuren=('mensch', 'ibis', None, 'falke'), fig_farben=(LAPIS, GOLD, CREME_))
    a += saalboden(HI, 10, seed=3110, muster_=lambda i, j, n: '#f6eedc' if (i + j) % 2 else '#33478c'); y1, r1 = 8.60, 4.65
    a += ringe4([(HI, WH, None, None, 0, 0), (HI - .02, WH + .02, 'metall', GOLD, 1., 'atlas'), (r1, y1, 'email', NB, .3, 'atlas')], nu=je(voll=14, pc=5, q=3)) + deckel(r1, y1, 'email', '#243a90', .3) + grate([(HI - .05, WH + .02), (r1, y1 - .05)]) + kanten([(r1, y1 - .04)], r=.07)
    if fern(): return
    a += sterne_schraeg(HI - .4, WH + .45, r1 + .2, y1 - .15, 46, 3120, .15); q = [(2.0, '#e8c46a'), (3.05, '#c8a050'), (4.35, '#e8c46a')]
    for r, c in q: a += unten(dreh([(r - .06, 0), (r - .04, .06), (r + .04, .06), (r + .06, 0)], seg(64, 34, 18), 'metall', c, 1., laengs=False, hohl=False).r(90, 0, 0), y1 - .01)
    bilder = ('auge', 'skarab', 'kobra', 'falke', 'ankh', 'feder', 'krug', 'berg', 'schilf2', 'was', 'djed', 'mann'); T = M()   # Tierkreis dreht sich langsam
    for k, b in enumerate(bilder): z = zeichen(b, .72, .03, GOLD, f=0); lo, hi = z.box(); T = T + z.t(-(lo[0] + hi[0]) / 2, 0, 0).t(0, 3.36, .02).r(0, 0, k * 30) + (rohr([(np.sin(np.radians(k * 30 + 15)) * 3.1, np.cos(np.radians(k * 30 + 15)) * 3.1, .03), (np.sin(np.radians(k * 30 + 15)) * 4.3, np.cos(np.radians(k * 30 + 15)) * 4.3, .03)], .022, 4, 'metall', GOLD2, 1.) if S.art != 'q' else M())
    a.teil(unten(T, y1 - .03), (0, y1, 0), Motion('starr', osc=30, osc_c=1, axis=(0, 1, 0)))
    P = sum((dreh([(0, .10), (r * .7, .08), (r, 0)], seg(20, 12, 8), 'weiss', c, 0.).r(90, 0, 0).t(np.sin(w) * R_, np.cos(w) * R_, .04) for w, R_, r, c in ((.4, 2.5, .22, '#ff9a60'), (2.1, 2.55, .16, '#bfe0ff'), (3.6, 2.5, .26, '#ffe0a0'), (5.0, 2.52, .14, '#ff7050'))), M()); a.teil(unten(P, y1).stoff('licht'), (0, y1, 0), dreht(1))
    a += unten(platte(mond2d(1.15, .42, je(voll=26, pc=14, q=8)), .08, .012, 'metall', '#fff0c0', 1.).stoff('licht') if False else platte(mond2d(1.15, .42, je(voll=26, pc=14, q=8)), .08, .012, 'metall', '#ffe9b0', 1.), y1 - .02) + sterne(a, 1.0, y1, 10, 3130, .12) + sterne(a, 4.5, y1, 40, 3131, .10); lichter(a, 'mond', 3160)


@modell('PyrZiegel_Halle', 'Halle der Löwin', G, stufen=2, ao=0.32, misch=.01, note='Rote Ziegel, schwarz-türkise Glasurbänder mit goldenen Löwen, Löwenkopf-Leuchten, Kassettendecke')
def halle_ziegel(a):
    a.ausmisten = alles_behalten; F = ('#c0604a', '#b0503a', '#a84a36'); G1 = '#25b0a6'
    waende(a, 3200, farben=F, cm='#c8705a', kachel=(.55, 1.95, ['#184a7c', '#1c5a92', '#144068'], 26, 6), baender=((.46, .20, 'borte', '#ffffff'), (2.06, .24, 'borte', '#ffffff'), (2.50, .14, 'gold', '#ffffff')), kehle=(G1, CREME_, KARNEOL, CREME_), reihen=9)
    if nah():
        n = je(voll=5, pc=4, q=2)
        for f in range(4):   # goldene Löwen auf blauen Kacheln schreiten zur Rückwand
            for k in range(n):
                x = (k + .5 - n / 2) * 2 * (HI - .8) / n
                if f == 0 and abs(x) < 2.6: continue
                a += loewenbild(1.25).sx(1 if False else 1).t(x, .62, -HI + .055).r(0, f * 90 + 180, 0) if False else loewenbild(1.25).t(x, .62, -HI + .055).r(0, f * 90 + 180, 0)
    a += saalboden(HI, 10, seed=3210, stoff='mauer', muster_=lambda i, j, n: '#c87858' if (i + j) % 2 else '#9c4a38'); a += rundum(lambda k: feld4((-7.6, .056, 7.6), (7.6, .056, 7.6), (7.2, .056, 7.2), (-7.2, .056, 7.2), 'email', G1, 1.5, 1, .3)) if nah() else M()
    a += ringe4([(HI, WH, 0, 0, 0, 0), (7.95, 4.64, 'mauer', '#b0503a', 0, 'atlas'), (7.45, 5.24, 'email', '#1c5a92', .3, 'atlas'), (6.05, 6.92, 'mauer', '#a84a36', 0, 'atlas'), (5.6, 7.46, 'email', G1, .3, 'atlas'), (5.0, 8.0, 'mauer', '#b0503a', 0, 'atlas')]) + deckel(5.0, 8.0, 'mauer', '#8c3c2c') + kanten([(7.95, 4.64), (7.45, 5.24), (6.05, 6.92), (5.6, 7.46), (5.0, 7.97)], r=.05) + grate([(HI - .05, WH), (5.0, 7.95)], G1, .10, 'email', .35)
    if nah():
        for r, y, n in ((7.70, 4.94, 6), (5.82, 7.19, 5)):   # Rosetten auf den Bändern
            for f in range(4): a += sum((MP.rosette(.42, [GOLD, CREME_][k % 2]).r(-90 if False else 0, 0, 0).r(130, 0, 0).t((k + .5 - n / 2) * 2 * r * .92 / n, y - .02, -r + .02).r(0, f * 90, 0) for k in range(n)), M()) if S.art != 'q' else M()
        for i in range(4):   # Kassetten mit Löwenköpfen
            for j in range(4):
                x, z = (i - 1.5) * 2.4, (j - 1.5) * 2.4; a += unten(block(2.0, 2.0, .10, 3230 + i * 4 + j, ['#1c5a92', G1][(i + j) % 2], .02, 0, 'email', g=.35).t(x, z, 0), 7.97) + (unten(dreh([(.78, 0), (.80, .08), (.66, .10), (.62, .03)], seg(24, 14, 8), 'metall', GOLD, 1., laengs=False).r(90, 0, 0).t(x, z, .05), 7.97) + unten(MP.rosette(.5, GOLD).r(90, 0, 0).t(x, z, .07), 7.97) if S.art != 'q' else unten(scheibe_(.6, .02, 'metall', GOLD, 1., n=(20, 12, 8)).r(90, 0, 0).t(x, z, .05), 7.97))
    lichter(a, 'loewe', 3260)
def loewenbild(h):
    """Schreitender Löwe als flaches Goldrelief, schaut nach +x, Fuß y = 0."""
    p = np.array([(-.86, .02), (-.70, .02), (-.66, .30), (-.52, .42), (-.44, .20), (-.52, .02), (-.34, .02), (-.28, .26), (-.10, .40), (.22, .38), (.30, .24), (.24, .02), (.42, .02), (.46, .26), (.52, .34), (.58, .16), (.66, .02), (.84, .02), (.80, .12), (.76, .40), (.80, .56), (.98, .60), (1.02, .70), (.98, .80), (.90, .92), (.76, 1.0), (.58, .98), (.40, .86), (.10, .78), (-.30, .78), (-.62, .82), (-.80, .74), (-.94, .52), (-1.10, .50), (-1.22, .62), (-1.20, .74), (-1.28, .74), (-1.32, .56), (-1.18, .40), (-.98, .40), (-.88, .24)]) * h
    m = platte(p, .05, .012, 'metall', GOLD, 1., unten=False) if S.art in ('voll', 'pc') else lochplatte(p, [], .03, 'metall', GOLD, g=1.)
    return m + (sum((rohr([(h * (.52 + .06 * k), h * (.92 - .02 * k), .055), (h * (.48 + .05 * k), h * (.62 - .03 * k), .055)], .012 * h, 4, 'email', KARNEOL, .3) for k in range(4)), M()) + kugel(.03 * h, 5, 'email', LAPIS, .4).t(.86 * h, .78 * h, .05) if S.art in ('voll', 'pc') else M())


@modell('PyrObsidian_Halle', 'Halle des wachenden Auges', G, stufen=2, ao=0.25, misch=.01, note='Schwarzes Glas mit glühenden Rinnen, die zur Decke laufen; dort schlägt ein großes violettes Auge')
def halle_obsidian(a):
    a.ausmisten = alles_behalten; L1 = '#b07cff'; F = ('#3a2f60', '#2e254e'); ST_ = 'email'
    for f in range(4):
        w = quaderwand(2 * HI, WH, 3, 3.4, 3300 + f, list(F), .10, .02, frei=torfrei(TOR if f == 0 else 0, TH), cm='#4a3e78', fein=.2, ab=0, grob=True); w = w.kopie() if hasattr(w, 'kopie') else w; w.G = np.maximum(w.G, .4); a += w.t(0, 0, -HI).r(0, f * 90 + 180, 0)
        if nah():
            for s, b in ([(0, 2 * HI)] if f else [(s * (HI + TOR / 2) / 2, HI - TOR / 2) for s in (-1, 1)]): a += (fries(b, .36, 'gold', c='#c8a8ff').t(s, 1.62, .05) + leiterbahn([(s - b / 2, 1.36, .06), (s + b / 2, 1.36, .06)], .022) + leiterbahn([(s - b / 2, 1.88, .06), (s + b / 2, 1.88, .06)], .022)).t(0, 0, -HI).r(0, f * 90 + 180, 0)
    a += saalboden(HI, 8, seed=3310, stoff='email', g=.55, muster_=lambda i, j, n: '#2e254e' if (i + j) % 2 else '#463a74')
    r1, y1 = 4.35, 8.60; a += ringe4([(HI, WH, 0, 0, 0, 0), (r1, y1, 'email', '#40346a', .5, 'atlas')]) + deckel(r1, y1, 'email', '#2e2550', .5) + grate([(HI - .04, WH), (r1, y1 - .04)], '#caa0ff', .05) + kanten([(r1, y1 - .04)], '#caa0ff')
    if fern(): return
    g = rng(3320); al = (y1 - WH) / (HI - r1); p = lambda x, t: (x * (1 - t * .5), WH + .05 + (y1 - WH) * t, -(HI - (HI - r1) * t) + .07)
    for f in range(4):   # Rinnen laufen die Schräge hinauf
        for k in range(je(voll=9, pc=7, q=4)):
            n = je(voll=9, pc=7, q=4); x = (k + .5 - n / 2) * 2 * 7.8 / n; d = g.uniform(-.7, .7); t1 = g.uniform(.2, .45); a += leiterbahn([p(x, 0), p(x, t1), p(x + d, t1 + .12), p(x + d, 1.)], .035).r(0, f * 90, 0)
            if S.art != 'q': a += leiterbahn([A(*p(x, t1)) + A(np.cos(w) * .22, np.sin(w) * .22 * .75, np.sin(w) * .22 * .65) for w in np.linspace(0, TAU, 8)], .025).r(0, f * 90, 0)
        a += leiterbahn([(x_, .058, z_) for x_, z_ in ((0, -HI), (0, -5.2), (1.6, -3.6), (1.6, -2.2))], .035).r(0, f * 90, 0) + leiterbahn([(-6.2, .058, -6.2), (6.2, .058, -6.2)], .03).r(0, f * 90, 0)
    au = unten(lochplatte(np.array([(np.cos(w) * 2.9, np.sin(w) * (1.35 if np.sin(w) > 0 else 1.1) * abs(np.sin(w)) ** .25) for w in np.linspace(0, TAU, je(voll=44, pc=26, q=16) + 1)[:-1]]), [], .0, 'weiss', '#7a48d8').stoff('lila'), y1 - .05); a += au + unten(leiterbahn([(np.cos(w) * 3.1, np.sin(w) * 1.42 * abs(np.sin(w)) ** .25, 0) for w in np.linspace(0, TAU, je(voll=44, pc=26, q=16) + 1)], .07, '#e8d0ff'), y1 - .06) + unten(leiterbahn([(-.6, -1.4, 0), (-.9, -2.4, 0), (-.3, -3.1, 0)], .09, '#e8d0ff') + leiterbahn([(1.0, -1.3, 0), (2.0, -2.2, 0), (3.0, -2.3, 0), (3.2, -1.8, 0)], .09, '#e8d0ff') + leiterbahn([(-3.2, 1.7, 0), (-1.2, 2.5, 0), (1.4, 2.5, 0), (3.4, 1.9, 0)], .09, '#e8d0ff'), y1 - .06)
    a.teil(unten(dreh([(1.05, 0), (.8, .10), (.4, .16), (0, .18)], seg(36, 20, 12), 'weiss', '#f0dcff', 0.).r(90, 0, 0).stoff('lila') + dreh([(.42, .17), (.2, .22), (0, .23)], seg(24, 14, 9), 'email', '#140c28', .6).r(90, 0, 0), y1 - .05), (0, y1, 0), Motion('starr', smin=.92, smax=1.06, sy=1, s_c=4, osc=6, osc_c=2, axis=(0, 1, 0))); lichter(a, 'kristall', 3360)


@modell('PyrSchief_Halle', 'Verschüttete Halle', G, stufen=2, ao=0.38, misch=.01, note='Abgeplatzter Putz mit Resten der Malerei, niedrige gerissene Decke auf Balken, Loch mit Lichtschacht und rieselndem Sand, Öllampen der Ausgräber')
def halle_schief(a):
    a.ausmisten = alles_behalten; F = ('#c89458', '#b88450', '#d4a468')
    waende(a, 3400, farben=F, cm='#d8a868', baender=((.30, .26, 'borte', '#d8b088'),), reihen=6); g = rng(3405)
    if nah():   # Putzflächen mit verblassten Figuren, Ränder abgeplatzt
        for f in range(4):
            for s in (-1, 1):
                b, h_ = g.uniform(4.2, 5.6), 2.0; n = je(voll=26, pc=16, q=9); w = np.linspace(0, TAU, n + 1)[:-1]; P = np.c_[np.sign(np.cos(w)) * np.abs(np.cos(w)) ** .55 * b / 2, 1.42 + np.sign(np.sin(w)) * np.abs(np.sin(w)) ** .6 * h_ / 2] + g.uniform(-.14, .14, (n, 2)); P[:, 1] = np.clip(P[:, 1], .46, 2.5); m = platte(P, .03, .01, 'stein', '#f0dcb8', unten=False) if S.art in ('voll', 'pc') else lochplatte(P, [], .03, 'stein', '#f0dcb8')
                fi = [_figur(k_, 1.45, .05, None, stab=False, rock=c_).t((q - 1) * 1.35, .60, .035) for q, (k_, c_) in enumerate(zip((('schakal', 'mensch', 'falke') if f % 2 else ('mensch', 'ibis', 'mensch')), ('#b8603a', '#4a8a80', '#c89a4a')))]; a += (m + sum(fi[:je(voll=3, pc=3, q=1)], M())).t(s * 5.0, 0, -HI + .04).r(0, f * 90 + 180, 0)
    a += saalboden(HI, 9, seed=3410, farben=('#d8b07c', '#b88c58')); r1, y1 = 6.35, 6.45
    a += ringe4([(HI, WH, 0, 0, 0, 0), (r1, y1, 'mauer', '#b07c48', 0, 'atlas')]); LO = A(-2.1, 2.3); R0 = 1.15; n = je(voll=26, pc=16, q=10, pcf=6, qf=6); w = np.linspace(0, TAU, n + 1)[:-1]; K = np.c_[LO[0] + np.cos(w) * R0 * g.uniform(.75, 1.25, n), LO[1] + np.sin(w) * R0 * g.uniform(.75, 1.25, n)]
    a += unten(lochplatte(np.array([(-r1, -r1), (r1, -r1), (r1, r1), (-r1, r1)]), [K[::-1] * [1, -1] if False else np.c_[K[:, 0], -K[:, 1]][::-1]], 0, 'mauer', '#a87444'), y1)
    # Schacht nach oben: Wände, Himmelslicht am Ende
    Q = np.array([[(x, y1 + t * 1.9, z) for x, z in np.vstack([K, K[:1]]) * (1 - .12 * t) + LO * .12 * t] for t in (0, 1)]); sch = _netz(Q, 'schicht', '#d8a060', 0., None, .3); sch.F = sch.F[:, ::-1] if (np.cross(sch.P[sch.F[0, 1]] - sch.P[sch.F[0, 0]], sch.P[sch.F[0, 2]] - sch.P[sch.F[0, 0]]) @ (A(LO[0], sch.P[sch.F[0], 1].mean(), LO[1]) - sch.P[sch.F[0]].mean(0))) < 0 else sch.F; sch.N = norm(A(LO[0], 0, LO[1]) * [1, 0, 1] - sch.P * [1, 0, 1]); a += sch
    a += unten(lochplatte(np.c_[K[:, 0], -K[:, 1]] * 1., [], 0, 'weiss', '#cfe8ff'), y1 + 1.85).stoff('himmel')
    if fern(): return
    a.teil(dreh([(R0 * 1.55, .06), (R0 * .95, y1 + .2)], seg(24, 14, 9), 'weiss', '#fff0c8', laengs=False, hohl=False).stoff('strahl').t(LO[0], 0, LO[1]), (LO[0], 3, LO[1]), pulst(.03, 2))
    for k in range(3):   # rieselnder Sand im Licht
        m = M()
        for i in range(je(voll=22, pc=12, q=6)): v, h_ = g.uniform(0, TAU), g.uniform(0, 3.0); q = g.uniform(0, .28); m = m + rohr([(np.cos(v) * q, -h_, np.sin(v) * q), (np.cos(v) * q, -h_ - .45, np.sin(v) * q)], .014, 3, 'weiss', '#ffe6b0')
        a.teil(m.stoff('licht').t(LO[0] + .5, y1 + .3, LO[1]), (LO[0] + .5, y1 + .3, LO[1]), Motion('tropfen', bob=1.45, bob_c=8, smin=.8, ph=k / 3))
    a += wehenkreis(1.5, .62, 3420).t(LO[0] + .5, .03, LO[1]) + wehe(7.0, 2.2, 1.5, 3421).r(0, 90, 0).t(-HI + .9, .02, -4.6) + wehe(5.0, 1.6, 1.0, 3422).t(5.6, .02, -HI + .8)
    H_ = '#a8763e'   # Balkendecke der Ausgräber
    for z in (-3.9, 0.2, 4.6): a += LAG.brett((-r1 - 1.6, y1 - .42 - .01 * z, z), (r1 + 1.6, y1 - .30 + .02 * z, z), .34, .30, H_) if S.art != 'q' or z != .2 else M()
    for x in (-4.4, 4.2): a += LAG.brett((x, y1 - .12, -r1 - 1.), (x, y1 - .12, r1 + 1.), .24, .20, '#b98a54') if S.art != 'q' else M()
    ri = [rohr(spline([(x + g.uniform(-.2, .2) * k, y1 - .012, z + k * dz) for k in range(6)], 1), lambda t: .035 * (1 - t) + .006, 4, 'samt', '#2a1c12') for x, z, dz in ((1.2, -5.2, .9), (3.6, 1.0, .75), (-4.6, -3.0, .7))]; a += sum(ri, M()) if S.art in ('voll', 'pc') else M(); lichter(a, 'oel', 3460)


@modell('PyrGarten_Halle', 'Gartensaal', G, stufen=2, ao=0.32, misch=.01, note='Türkisgewölbe mit Goldgitter und hängenden Ranken, großes Rundfenster zum Himmel, Beete an den Wänden, schwebende Blütenblätter')
def halle_garten(a):
    a.ausmisten = alles_behalten; GR = ['#2c6a2c', '#4a9a34', '#8cc848']; TK = '#2aa79a'; g = rng(3500)
    waende(a, 3500, farben=('#f0dcb4', '#e8d0a4'), cm='#f0dcb4', kachel=(.42, 1.10, [TK, '#38b8a8', '#1f8f88', '#4a9a5a'], 30, 3), baender=((.34, .16, 'gold', '#ffffff'), (1.22, .22, 'borte', '#ffffff'), (2.40, .24, 'borte', '#ffffff')), kehle=(TK, CREME_, '#4a9a34', CREME_))
    a += saalboden(HI, 10, seed=3510, muster_=lambda i, j, n: '#f0e2c4' if (i + j) % 2 else ('#5ab0a0' if min(i, j, n - 1 - i, n - 1 - j) == 2 else '#d8c090'))
    r1, y1, r2, y2, ro = 7.0, 5.75, 5.2, 7.4, 2.6; a += ringe4([(HI, WH, 0, 0, 0, 0), (r1, y1, 'email', TK, .3, 'atlas'), (r2, y2, 'email', '#1f8f88', .3, 'atlas')]); n = je(voll=40, pc=24, q=14, pcf=8, qf=8); w = np.linspace(0, TAU, n + 1)[:-1]; K = np.c_[np.cos(w), np.sin(w)] * ro
    a += unten(lochplatte(np.array([(-r2, -r2), (r2, -r2), (r2, r2), (-r2, r2)]), [K[::-1]], 0, 'email', '#186f70', g=.3), y2) + dreh([(ro - .16, y2 - .04), (ro - .10, y2 - .14), (ro + .14, y2 - .12), (ro + .22, y2)][::-1], n / max(S.q, 1e-6), 'metall', GOLD, 1., laengs=False, hohl=False) + kanten([(r1, y1 - .02), (r2, y2 - .04)], r=.055) + grate([(HI - .05, WH), (r1, y1 - .04), (r2, y2 - .04)])
    zy = dreh([(ro - .02, y2 - .1), (ro - .12, y2 + 1.0)], n / max(S.q, 1e-6), 'stein', '#f0dcb4', laengs=False, hohl=False); zy = M(zy.P, -zy.N, zy.U, zy.C, zy.G, zy.F[:, ::-1]); a += zy + unten(lochplatte(K, [], 0, 'weiss', '#a8dcff'), y2 + .98).stoff('himmel')
    if fern(): return
    a += sum((rohr([(np.cos(q) * ro, y2 + .05, np.sin(q) * ro), (-np.cos(q) * ro, y2 + .05, -np.sin(q) * ro)], .045, seg(7, 4, 3), 'metall', GOLD, 1.) for q in np.arange(4) * np.pi / 4), M()) + dreh([(1.05, y2 + .02), (1.12, y2 + .08), (1.18, y2 + .02), (1.12, y2 - .03)], seg(36, 20, 12), 'metall', GOLD, 1., laengs=False)
    a.teil(dreh([(ro * .98, .06), (ro * .80, y2 + .2)], seg(32, 18, 10), 'weiss', '#fff6d8', laengs=False, hohl=False).stoff('strahl'), (0, 3, 0), pulst(.02, 2))
    for f in range(4):   # Goldgitter auf der Schräge, Ranken, Beete
        al = lambda x, t: A(x * (1 - t * (1 - r1 / HI)), WH + (y1 - WH) * t - .05, -(HI + (r1 - HI) * t) + .05)
        if S.art != 'q': a += sum((rohr([al(x, .06), al(x + s * 1.9, .97)], .025, 4, 'metall', GOLD, 1.) for x in np.arange(-6.8, 7, 1.9) for s in (-1, 1) if abs(x + s * 1.9) < 8.6), M()).r(0, f * 90, 0)
        B = M(); nr = je(voll=9, pc=6, q=3)
        for k in range(nr):
            x = (k + .5 - nr / 2) * 13.2 / nr + g.uniform(-.5, .5); L_ = g.uniform(1.0, 2.2); p = al(x, g.uniform(.45, .95)); p = A(p[0], max(p[1], 4.6), p[2])
            B = B + efeu([p, p + A(.06, -L_ * .4, .10), p + A(-.05, -L_, .06)], int(je(voll=70, pc=44, q=40) * L_), 3520 + f * 12 + k, je(voll=.17, pc=.21, q=.24), je(voll=.15, pc=.19, q=.22), ['#1e5a26', '#3c8a30', '#78b840', '#b4e060'], streu=.12, akzent=['#ff8ac0', '#ffd24a', '#c98cff'][k % 3], akz=.25, stiele=S.art == 'voll')
        t = np.radians(f * 90); a.wiege(B.r(0, f * 90, 0), (-np.sin(t) * 7.6, 5.4, -np.cos(t) * 7.6), 1.4, 3, (np.cos(t), 0, -np.sin(t)), ph=f * .23)
        for s in (-1, 1):   # Pflanztröge in den Ecken der Wand
            x = s * 7.4; b = 2.3; a += (block(b, .46, .62, 3560 + f * 2 + s, '#f0dcb4', .03, 4, ohne='-y -z').t(x, .25, -HI + .33) + (fries(b, .26, 'borte').t(x, .26, -HI + .65) if S.art != 'q' else M()) + feld4((x - b / 2 + .06, .46, -HI + .58), (x + b / 2 - .06, .46, -HI + .58), (x + b / 2 - .06, .46, -HI + .06), (x - b / 2 + .06, .46, -HI + .06), 'sand', '#6a4a30', 1, 1)).r(0, f * 90, 0)
            if s == (1 if f % 2 else -1) or S.art != 'q': a += sum((busch(.50, 3570 + f * 9 + int(s) + q * 3, GR if q else ['#1f5a3a', '#3a8a4a', '#7cc060'], ['#ff7aa8', '#ffd24a', '#c98cff'][(f + q) % 3]).t(x + (q - .5) * 1.15, .42, -HI + .36) for q in range(2)), M()).r(0, f * 90, 0)
    for k in range(je(voll=4, pc=3, q=2)):   # Blütenblätter sinken durch das Licht
        m = sum((lochplatte(np.array([(0, -.05), (.035, 0), (0, .06), (-.035, 0)]), [], 0, 'bluete', ['#ffb0d4', '#fff0f6', '#ffd0a0'][i % 3]).r(*g.uniform(0, 360, 3)).t(g.uniform(-1.8, 1.8), g.uniform(0, 4.0), g.uniform(-1.8, 1.8)) for i in range(je(voll=16, pc=10, q=6))), M()); a.teil((m + M(m.P, -m.N, m.U, m.C, m.G, m.F[:, ::-1])).stoff('farbe').t(0, 2.6, 0), (0, 2.6, 0), Motion('starr', spin=1 if k % 2 else -1, axis=(0, 1, 0), bob=.5, bob_c=1, ph=k / 4))
    lichter(a, 'lotus', 3590)

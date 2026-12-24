"""Leuchten und Geräte: Fackeln, Feuerschalen, Öllampe, Glutbecken, Lotuslaterne, Schlangenfackel, dazu Schreiberpult, Sonnenkristall, Sonnenuhr, Sonnenzeichen und Gong."""
from m_grab import *
from m_grab import _netz_
G = 'Leuchten und Geräte'


def oben(m):
    """Flache Scheiben und Ringe so drehen, dass die Vorderseite nach +y schaut."""
    return m if len(m.P) == 0 or m.N[:, 1].sum() > 0 else M(m.P, -m.N, m.U, m.C, m.G, m.F[:, ::-1])


def feuer(a, p, r, h, seed=1, glut_=True, funken=1, n=None):
    """Zweifarbiges Feuer: helle Zungen innen, glutrote außen, beide Gruppen flackern gegeneinander; Glutstücke und Funken."""
    g = rng(seed); n = n or je(voll=9, pc=6, q=4, pcf=2, qf=1); T = [M(), M()]
    for i in range(n):
        w = i * 2.4 + g.uniform(0, .6); q = 0 if i == 0 else r * np.sqrt(g.uniform(.15, .62)); k = 1 - .55 * q / r; b = i % 2; z = zunge(h * k * g.uniform(.8, 1.0) * (.86 if b else 1), r * (.52 if i == 0 else .40) * (1 + max(0, 9 - n) * .06) * (1.12 if b else .95), seed + i)
        if b: z = z.stoff('gluehen').verlauf('#ffb03c', '#ff4410'); q = min(r * .80, q * 1.18)
        T[b] = T[b] + z.t(np.cos(w) * q, 0, np.sin(w) * q)
    for k, m in enumerate(T):
        if len(m.P): a.teil(m.t(*p), p, flackert(.13 + .04 * k, 22 + 9 * k, ph=(.37 * k + seed * .21) % 1))
    if glut_ and not fern():
        for i in range(je(voll=14, pc=5, q=0)): w = g.uniform(0, TAU); q = r * np.sqrt(g.uniform(0, .95)); s_ = r * g.uniform(.12, .22); a += brocken_(s_, seed + 40 + i, ['#4a2a20', '#ff8a30', '#ff5a18'][i % 3]).stoff('atlas' if i % 3 == 0 else 'gluehen').t(p[0] + np.cos(w) * q, p[1] + s_ * .2, p[2] + np.sin(w) * q)
    if nah():
        for i in range(funken): f = sum((kristall(r * .045, r * .13, 4, 'flamme', '#ffd070').t(g.uniform(-.5, .5) * r, g.uniform(0, .4) * h, g.uniform(-.5, .5) * r) for _ in range(je(voll=5, pc=3, q=2))), M()); q = A(*p) + [0, h * .75, 0]; a.teil(f.t(*q), q, Motion('funken', bob=h * .55, bob_c=8, smax=1.0, ph=(.5 * i + seed * .13) % 1))


def schlange(pfad, r, c=GOLD, ringe_=0, n=(14, 7, 4)):
    """Schlangenleib entlang pfad mit verjüngtem Schwanz und Bauchschuppen."""
    P = spline(pfad, je(voll=6, pc=3, q=2, pcf=1, qf=1)); f = lambda t: r * np.interp(t, [0, .12, .5, .85, 1], [.25, .7, 1, .95, .8]); m = rohr(P, f, seg(*n), 'metall', c, 1.0)
    if S.art == 'voll' and ringe_:   # Rückenschild aus Schuppen
        for i in range(ringe_): j = int((len(P) - 2) * (i + .5) / ringe_) + 1; d = norm((P[j] - P[j - 1])[None])[0]; q = f(j / (len(P) - 1)); e = np.cross(d, [0, 1.0, .01]); e /= np.linalg.norm(e); o = np.cross(e, d); w = np.linspace(0, TAU, 11)[:-1]; m = m + rohr([P[j] + (e * np.cos(x) + o * np.sin(x)) * q * 1.01 for x in w], r * .10, 4, 'metall', '#ffe08a' if i % 2 else GOLD2, 1.0, geschlossen=True)
    return m


@modell('Wandfackel', 'Wandfackel', G, 'SG_Wandfackel', stufen=2, ao=0.12, wand=True, boden=False, note='Kobra aus Gold hält die Fackel, Ursprung an der Wand (Vorderseite +Z)')
def wandfackel(a):
    a += block(.24, .40, .040, 900, NACHTS, .010, 0, ohne='-z', g=.15).t(0, 0, .020) + (ringe([(x, y, .042) for x, y in ((-.105, -.185), (.105, -.185), (.105, .185), (-.105, .185))], .009) if fein_() else M()); a += edelstein(.026, KARNEOL).t(0, -.13, .040) if nah() else M()
    a += schlange([(0, -.09, .045), (0, -.17, .13), (0, -.10, .24), (0, .02, .22), (0, .10, .27)], .024, GOLD, 16, (12, 6, 3))
    if fein_(): a += sum((zier(l, .010, .012, GOLD).r(0, 0, w).t(x, .06, .042) for l, w, x in ((.10, 90, -.06), (.10, 90, .06))), M()) + skarabaeus(.10, TUERKIS, GOLD, False).t(0, .06, .042)
    k = dreh(spline([(0, -.20), (.020, -.195), (.026, -.13), (.032, .10), (.044, .17)], je(voll=3, pc=2, q=1)), seg(18, 8, 4), 'eiche', HOLZ2); k = k + dreh(spline([(.040, .13), (.060, .16), (.088, .20), (.100, .245), (.088, .245), (.05, .21)], je(voll=3, pc=2, q=1), (3,)), seg(28, 10, 5), 'metall', GOLD, 1.0)
    if fein_(): k = k + sum((dreh([(q, y), (q + .008, y + .008), (q, y + .016)], seg(18, 8, 4), *lack(c)[:1], c, lack(c)[1], hart=30) for y, q, c in ((-.16, .026, GOLD), (-.02, .030, LAPIS), (.05, .032, GOLD))), M()) + sum((_netz_(np.array([[(.040 + .052 * t ** 1.2 + .012 * np.sin(np.pi * t), .13 + .125 * t, s_ * .020 * np.sin(np.pi * np.clip(t * .9 + .1, 0, 1))) for s_ in (-1, 0, 1)] for t in np.linspace(0, 1, je(voll=6, pc=3))]), 'email', [LAPIS, TUERKIS][i % 2], .3, aus=(1, -.3, 0)).r(0, i * 45, 0) for i in range(8)), M())
    a += k.t(0, .235, .32); feuer(a, (0, .465, .32), .075, .36, 7, n=je(voll=8, pc=5, q=3, pcf=2, qf=1))


@modell('Feuerschale', 'Feuerschale', G, 'SG_Feuerschale', stufen=2, ao=0.3, misch=1.3, note='Große Goldschale mit Türkisspitzen auf dunklem Sockel, tanzende Flammen und Funken')
def feuerschale(a):
    a += sockel8(1.08, .50, .36, 11, NACHTS, 8); n = je(voll=64, pc=36, q=30, pcf=60, qf=50)
    a += gefaess([(0, 1.05), (.28, 1.05), (.34, 1.075), (.36, 1.12), (.56, 1.20), (.72, 1.295), (.765, 1.36), (.755, 1.395), (.70, 1.385), (.60, 1.33), (0, 1.27)], GOLD, n, ((1.255, .085, 'gold'),), 'metall', 1.0, ecken=(1, 2, 7)); a += oben(dreh([(.0, 1.372), (.70, 1.372)], seg(40, 14, 8), 'weiss', '#d8481c', laengs=False).stoff('gluehen'))
    if nah():
        m = je(voll=16, pc=8, q=8)
        for i in range(m): w = i * 360 / m; a += (dreh([(0, .11), (.028, 0), (0, -.045)], 6 / max(S.q, 1e-6), 'weiss', TUERKIS if i % 2 == 0 else KARNEOL, .6, hart=5) + (dreh([(.022, .012), (.034, 0), (.022, -.014)], seg(10, 6, 4), 'metall', GOLD, 1.0) if fein_() else M())).t(.775, 1.42, 0).r(0, w, 0)
        for i in range(3 if fein_() else 0): a += (schlange([(.30, .86, .02), (.50, .92, .10), (.60, 1.05, .05), (.66, 1.18, -.02), (.80, 1.26, 0), (.84, 1.38, 0)], .030, GOLD, 26, (12, 6, 3)) + uraeus(.20).r(0, 90, 0).t(.835, 1.36, 0)).r(0, 60 + i * 120, 0)
    feuer(a, (0, 1.37, 0), .50, .92, 9, funken=2, n=je(voll=15, pc=9, q=5, pcf=3, qf=2))


@modell('Oellampe', 'Öllampe', G, 'SG_Oellampe', ao=0.12, misch=1.3, note='Goldene Lampe mit drei Tüllen, Widderkopf am Griff; Flämmchen flackern')
def oellampe(a):
    n = je(voll=48, pc=36, q=33); K = gefaess([(0, 0), (.10, 0), (.115, .012), (.10, .035), (.150, .055), (.195, .100), (.180, .140), (.110, .165), (.055, .172)], GOLD, n, ((.098, .040, 'gold'),) if S.art != 'q' else (), 'metall', 1.0, ecken=(1, 3)).s_(1, 1, .93); a += K.t(-.05, 0, 0); a += dreh([(.055, .168), (.062, .178), (.05, .186), (.028, .190), (.018, .205), (.022, .218), (0, .226)], seg(24, 9, 5), 'email', LAPIS, .35).t(-.05, 0, 0)
    a += sum((zeichen(['ankh', 'auge', 'skarab', 'djed'][i], .035, .003, KARNEOL, 'email', .3).r(-52, 0, 0).t(0, .143, .155).r(0, i * 90, 0).t(-.05, 0, 0) for i in range(4)), M()) if S.art == 'voll' else M()
    for i, (w, l) in enumerate(((-52, .16), (0, .21), (52, .16))):   # drei Tüllen
        c, s = np.cos(np.radians(w)), np.sin(np.radians(w)); p0 = A(-.05 + .13 * c, .095, .13 * s); p1 = A(-.05 + (.17 + l) * c, .215, (.12 + l * .42) * s if i != 1 else 0); d = p1 - p0
        a += rohr(spline([p0, p0 + d * [.55, .15, .55], p1], je(voll=6, pc=3, q=1)), lambda t: np.interp(t, [0, .7, 1], [.050, .030, .036]), seg(16, 7, 5), 'metall', GOLD, 1.0, zu=False) + dreh([(.036, -.006), (.044, .004), (.036, .014), (.022, .010), (0, .002)], seg(18, 8, 5), 'metall', GOLD2, 1.0).t(*(p1 + [0, .002, 0])); a += rohr([p1, p1 + [0, .03, 0]], .008, seg(7, 4, 3), 'seil', '#4a3a30') if fein_() else M()
        feuer(a, tuple(p1 + [0, .018, 0]), .028, .165, 3 + i, glut_=False, funken=0, n=je(voll=4, pc=3, q=2))
    a += rohr(spline([(-.22, .085, 0), (-.33, .10, 0), (-.385, .19, 0), (-.34, .29, 0), (-.25, .295, 0), (-.185, .235, 0), (-.150, .150, 0)], je(voll=8, pc=4, q=2)), lambda t: .017 + .004 * np.sin(np.pi * t), seg(12, 6, 4), 'metall', GOLD, 1.0)
    if fein_(): a += skarabaeus(.075, TUERKIS).r(0, -90, 0).t(-.395, .19, 0) + sum((dreh([(.018, -.006), (.026, 0), (.018, .006)], seg(12, 6, 4), 'email', c, .35).r(0, 0, w).t(x, y, 0) for x, y, w, c in ((-.29, .092, 85, LAPIS), (-.375, .245, -20, KARNEOL), (-.30, .305, 75, LAPIS))), M())


@modell('Glutbecken', 'Glutbecken', G, 'SZ_Glutbecken', stufen=2, ao=0.3, misch=1.3, note='Sechs Skarabäusbeine aus Gold halten die Glutschale, hohe Flammen')
def glutbecken(a):
    a += sockel8(1.00, .56, .42, 12, NACHTS, 8); n = je(voll=64, pc=36, q=30, pcf=60, qf=50); a += gefaess([(0, .98), (.30, .98), (.36, 1.02), (.42, 1.12), (.62, 1.24), (.715, 1.35), (.70, 1.38), (.60, 1.35), (0, 1.27)], NACHTS, n, ((1.18, .10, 'gold'), (1.05, .03, GOLD)), 'stein', .15, ecken=(1, 5)); a += dreh([(.70, 1.335), (.745, 1.345), (.755, 1.375), (.735, 1.40), (.69, 1.395)], seg(48, 18, 9), 'metall', GOLD, 1.0) + oben(dreh([(0, 1.368), (.66, 1.368)], seg(40, 14, 8), 'weiss', '#d8481c', laengs=False).stoff('gluehen'))
    for i in range(6 if nah() else 3):
        w = 30 + i * (60 if nah() else 120); P = spline([(.40, .80, 0), (.62, .76, 0), (.80, .92, 0), (.93, 1.22, 0), (.92, 1.50, 0), (.80, 1.70, 0)], je(voll=7, pc=2, q=1, pcf=1, qf=1), (2,)); m = rohr(P, lambda t: np.interp(t, [0, .30, .40, .7, 1], [.060, .048, .062, .044, .010]), seg(14, 6, 4), 'metall', GOLD, 1.0)
        if fein_(): m = m + kugel(.070, seg(16, 7, 5), 'email', LAPIS, .35).t(.80, .92, 0) + dreh([(.060, -.02), (.074, 0), (.060, .02)], seg(16, 7, 5), 'metall', GOLD2, 1.0).r(0, 0, -75).t(.47, .785, 0) + edelstein(.030, KARNEOL).r(0, 90, 0).t(.862, .92, 0)
        if S.art == 'voll': m = m + sum((dreh([(.0, .045), (.011, 0), (0, -.004)], 6, 'metall', GOLD2, 1.0).r(0, 0, -90 + 10 * q).t(.965 - .012 * q, 1.10 + .10 * q, 0) for q in range(5)), M())
        a += m.r(0, w, 0)
    feuer(a, (0, 1.37, 0), .52, 1.12, 13, funken=2, n=je(voll=15, pc=9, q=5, pcf=3, qf=2))


@modell('Lotuslaterne', 'Lotuslaterne', G, 'SZ_Lotuslaterne', stufen=2, ao=0.13, note='Aufgeblühte Seerose um eine leuchtende Kugel auf dunklem Sockel; das Licht atmet')
def lotuslaterne(a):
    a += sockel8(.62, .30, .24, 13, NACHTS, 8); a += dreh([(0, .62), (.15, .62), (.10, .66), (0, .66)], seg(20, 8, 5), 'metall', GOLD, 1.0)
    b = lotosbluete(.40, '#ff7cb8', 3, False); a += b.t(0, .635, 0); a += (lotosbluete(.47, '#5aa86a', 1, False, offen=1.5).r(0, 20, 0).t(0, .622, 0) if fein_() else M())
    r = .155; k = kugel(r, seg(28, 12, 7), 'weiss', '#ffd890').stoff('sonne'); k = k + (sum((rohr([(np.cos(w) * r * 1.02 * np.cos(e), np.sin(e) * r * 1.02, np.sin(w) * r * 1.02 * np.cos(e)) for e in np.linspace(-1.4, 1.4, je(voll=13, pc=6))], .007, seg(6, 3, 3), 'metall', GOLD, 1.0) for w in np.arange(6) * TAU / 6), M()) + dreh([(0, r * 1.0), (.03, r * 1.02), (.012, r * 1.18), (.018, r * 1.28), (0, r * 1.42)], seg(12, 6, 4), 'metall', GOLD, 1.0) if fein_() else M()); a.teil(k.t(0, .915, 0), (0, .915, 0), Motion('starr', spin=1, bob=.012, bob_c=3, smin=.96, smax=1.05, s_c=4))
    for i in range(3 if nah() else 0): w = i * TAU / 3; p = (.20 * np.cos(w), .92, .20 * np.sin(w)); a.teil(kristall(.012, .034, 5, 'flamme', '#ffe8a0').t(*p), p, Motion('funken', bob=.28, bob_c=4, smax=1.0, ph=i / 3))


@modell('Schlangenfackel', 'Schlangenfackel', G, 'SZ_Schlangenfackel', stufen=2, ao=0.25, note='Zwei Kobras winden sich um die Säule und halten die Flamme zwischen ihren Hauben')
def schlangenfackel(a):
    a += dreh([(0, 0), (.27, 0), (.27, .05), (.235, .07), (.235, .15), (.20, .17), (0, .17)] if nah() else [(0, 0), (.25, 0), (.22, .15), (0, .15)], 8 / max(S.q, 1e-6), 'stein', NACHTS, .12, hart=12, laengs=False).r(0, 22.5, 0) + (dreh([(.236, .09), (.246, .10), (.246, .125), (.236, .135)], 8 / max(S.q, 1e-6), 'metall', GOLD, 1.0, hart=20, laengs=False).r(0, 22.5, 0) if nah() else M())
    a += dreh([(.16, .15), (.135, .22), (.105, .60), (.095, 1.05), (.12, 1.20), (.17, 1.32), (.21, 1.40), (.215, 1.44), (.19, 1.44), (.0, 1.40)], seg(28, 10, 5), 'stein', NACHTS, .12, laengs=False)
    if nah(): a += friesring(.112, .62, .13, 'gold', int(je(voll=28, pc=10, q=6)), .108) + sum((dreh([(q, y), (q + .010, y + .010), (q, y + .02)], seg(28, 10, 5), *lack(c)[:1], c, lack(c)[1], hart=30) for y, q, c in ((.20, .142, GOLD), (.52, .113, GOLD), (.70, .106, GOLD), (1.10, .104, TUERKIS), (1.13, .108, GOLD), (1.40, .213, GOLD))), M()) + (sum((_netz_(np.array([[(.125 + .10 * t ** 1.4, 1.19 + .20 * t, s_ * .042 * np.sin(np.pi * np.clip(t * .85 + .15, 0, 1))) for s_ in (-1, 0, 1)] for t in np.linspace(0, 1, je(voll=6, pc=3))]), 'email', [LAPIS, TUERKIS][i % 2], .3, aus=(1, -.4, 0)).r(0, i * 36, 0) for i in range(10)), M()) if fein_() else M())
    for s in (0, 1):
        t = np.linspace(0, 1, je(voll=30, pc=14, q=8, pcf=4, qf=3)); w = np.pi * s + t * TAU * 1.5; r = .155 + .02 * np.sin(t * 9); P = np.c_[np.cos(w) * r, .19 + 1.00 * t, np.sin(w) * r]; e = np.pi * s + TAU * 1.5; aus_ = A(np.cos(e), 0, np.sin(e)); P = np.vstack([P[:-1], P[-1] + aus_ * .012, P[-1] + aus_ * .045 + [0, .12, 0], P[-1] + aus_ * .055 + [0, .26, 0]])
        a += rohr(P, lambda t: np.interp(t, [0, .15, .7, 1], [.010, .032, .034, .030]), seg(12, 6, 3), 'metall', GOLD, 1.0)
        if S.art == 'voll': a += sum((rohr([P[j] + .036 * (np.cos(x) * A(0, 1, 0) + np.sin(x) * A(np.cos(w[j]), 0, np.sin(w[j]))) for x in np.linspace(-.6, np.pi + .6, 7)], .0035, 4, 'metall', '#ffe08a', 1.0) for j in range(3, 28)), M())
        h = uraeus(.38).s_(1, 1.1, .78) if nah() else kristall(.05, .4, 4, 'atlas', GOLD); a += h.r(0, 90 - np.degrees(e), 0).t(*(P[-2] + aus_ * .015 + [0, -.02, 0])); a += (edelstein(.022, '#ff5a40').r(0, 90 - np.degrees(e), 0).t(*(P[-2] + aus_ * .085 + [0, .30, 0])) if S.art == 'voll' else M())
    feuer(a, (0, 1.43, 0), .15, .84, 17, funken=1, n=je(voll=11, pc=6, q=4, pcf=2, qf=1))


@modell('Schreiberpult', 'Schreiberpult', G, 'SZ_Schreiberpult', stufen=2, ao=0.25, misch=.8, note='Tisch des Schreibers: Papyrus, Palette mit Farben, Tuschekrug mit wippender Feder, Öllampe')
def schreiberpult(a):
    for sx in (-1, 1):
        for sz in (-1, 1): a += dreh([(0, 0), (.070, 0), (.078, .025), (.050, .06), (.046, .30), (.060, .62), (.078, .74), (.085, .82), (0, .82)], seg(18, 8, 4), 'stein', NACHTS, .12, laengs=False).t(-.10 + sx * .70, 0, sz * .27); a += sum((dreh([(q, y), (q + .008, y + .012), (q, y + .024)], seg(18, 8, 5), 'metall', GOLD, 1.0, laengs=False).t(-.10 + sx * .70, 0, sz * .27) for y, q in ((.06, .049), (.60, .059))), M()) if nah() else M()
    a += brett(-.94, .74, .82, .93, -.395, .395, HOLZ2, .010) + brett(-.97, .77, .93, .985, -.430, .430, HOLZ, .014); a += sum((fries(1.62, .092, 'gold').r(0, 0 if s > 0 else 180, 0).t(-.10, .875, s * .399) + fries(.76, .092, 'gold').r(0, s * 90, 0).t(-.10 + s * .844, .875, 0) for s in (-1, 1)), M()) if nah() else M(); a += sum((rohr([(-.75, .22, s * .27), (.55, .22, s * .27)], .020, seg(9, 5, 3), 'metall', GOLD2, 1.0) for s in (-1, 1)), M()) if nah() else M(); y = .985
    a += schriftbogen(.62, .52, 90, 8, True).r(-90, 0, 0).r(0, 6, 0).t(.14, y + .006, .06); a += (rolle(.52, .026, 3).r(0, 6, 0).t(.46, y + .026, .03) + rolle(.52, .022, 4).r(0, 6, 0).t(-.17, y + .022, .09)) if nah() else M()
    a += gefaess([(0, 0), (.06, 0), (.072, .012), (.088, .06), (.070, .115), (.046, .135), (.058, .160), (.045, .158)], '#20305e', je(voll=36, pc=30, q=24), ((.062, .036, GOLD), (.150, .012, GOLD)), ecken=(1, 6)).t(-.62, y, -.16)
    fe = feder(.64, .13, .006, TUERKIS, GOLD).r(0, 0, 90); fe = fe + fe.r(0, 180, 0) + (rohr([(0, -.10, 0), (0, .02, 0)], .006, 6, 'metall', GOLD, 1.0) if nah() else M()) + (sum((rohr([(0, .10 + .028 * i, .008), (s * .055 * min(1, (20 - i) / 7), .125 + .028 * i, .007)], .0012, 3, 'weiss', '#88e8dc') for i in range(17) for s in (-1, 1)), M()) if S.art == 'voll' else M()); q = fe.r(0, 0, 0).biege(lambda P: P + np.c_[-.28 * np.clip(P[:, 1], 0, 1) ** 2, 0 * P[:, 1], 0 * P[:, 1]]); a.teil(q.r(-6, 30, 14).t(-.62, y + .14, -.16), (-.62, y + .14, -.16), pendelt(3.0, 3, (0, 0, 1)))
    if nah():   # Schreiberpalette mit Farbnäpfen und Binsen
        a += block(.12, .026, .40, 910, HOLZ, .006, 0, 'eiche').r(0, -14, 0).t(-.46, y + .013, .16) + sum((dreh([(0, .002), (.026, .002), (.030, .008), (.034, .006), (.034, 0)], seg(16, 7, 5), 'weiss', c, .2).r(0, 0, 0).t(-.46 + .02 * q, y + .026, .16 - .13 + .068 * j) for j, (c, q) in enumerate(((KARNEOL, 1.6), ('#20202c', .7), (LAPIS, 0), (TUERKIS, -.8)))), M())
        a += sum((rohr([(-.36 + .02 * i, y + .008, .30), (-.33 + .02 * i, y + .008, .05 - .02 * i)], .005, seg(6, 4, 3), 'halm', '#c8a868') for i in range(3)), M()) if fein_() else M()
        a += skarabaeus(.13, LAPIS).r(-90, 0, 0).r(0, 20, 0).t(.62, y, .28) if fein_() else M(); a += gefaess([(0, 0), (.05, 0), (.058, .01), (.085, .10), (.072, .20), (.045, .24), (.056, .28), (.045, .28)], KARNEOL, je(voll=32, pc=27, q=24), ((.13, .05, 'gold'), (.235, .016, GOLD))).t(-.84, y, .02); a += sum((rolle(.42, .020, q).r(90 + 8 * np.cos(q), 0, 9 * np.sin(q)).t(-.84 + .02 * np.cos(q * 2.1), y + .36, .02 + .02 * np.sin(q * 2.1)) for q in range(3)), M()) if fein_() else M()


@modell('Sonnenkristall', 'Sonnenkristall', G, 'SZ_Sonnenkristall', boden=False, stufen=2, ao=2.5, note='Hängender Kranz glühender Kristallsäulen unter dem Höhlendach, die großen drehen sich langsam')
def sonnenkristall(a):
    g = rng(31); R = 7.9; n = je(voll=72, pc=28, q=14, pcf=10, qf=8); w = np.linspace(0, TAU, n + 1)[:-1]; a += rohr(np.c_[np.cos(w) * R, 0 * w - .25, np.sin(w) * R], .34, seg(10, 6, 4), 'stein', NACHTS, .1, geschlossen=True)
    if nah(): a += sum((rohr(np.c_[np.cos(w) * r_, 0 * w + y, np.sin(w) * r_], .09, seg(8, 4, 3), 'metall', GOLD, 1.0, geschlossen=True) for r_, y in ((R + .30, -.30), (R - .30, -.42))), M()) + sum((rohr([(np.cos(e) * R, -.25, np.sin(e) * R), (np.cos(e + .5) * 3.6, -.10, np.sin(e + .5) * 3.6), (np.cos(e + 1.0) * .8, -.05, np.sin(e + 1.0) * .8)], .16, seg(8, 5, 3), 'stein', ROT) for e in np.arange(6) * TAU / 6), M())
    def saeule_k(h, r, s, c=('#ffb040', '#fff0b8')):   # sechsseitiger Kristall, hängt von y = 0 nach unten
        k = dreh([(r * .55, .5), (r * .95, -h * .06), (r, -h * .30), (r * .80, -h * .74), (0, -h)] if nah() else [(r * .8, 0), (r, -h * .4), (0, -h)], 6 / max(S.q, 1e-6), 'weiss', '#ffffff', hart=5, streu=0).r(0, g.uniform(0, 60), 0); u = np.clip(-k.P[:, 1:2] / h, 0, 1); k.C = np.clip((lin(c[0]) * (1 - u) + lin(c[1]) * u) * (.62 + .60 * np.clip(k.N @ norm(A(.5, -.2, .8)), -.2, 1))[:, None], 0, 1); k = k.stoff('sonne')
        if fein_():
            for i in range(je(voll=7, pc=2)): e = g.uniform(0, TAU); q = h * g.uniform(.10, .40); k = k + dreh([(r * .10, .1), (r * .24, -q * .3), (0, -q)], 5 / max(S.q, 1e-6), 'weiss', '#ffc868', hart=5).stoff('sonne').r(g.uniform(-24, 24), 0, g.uniform(-24, 24)).t(np.cos(e) * r * 1.05, -g.uniform(0, h * .12), np.sin(e) * r * 1.05)
            k = k + sum((brocken_(r * g.uniform(.35, .6), int(g.integers(1e6)), [ROT, OCKER, TIEF][i % 3]).t(np.cos(e) * r * 1.1, .05, np.sin(e) * r * 1.1) for i, e in enumerate(np.linspace(0, TAU, je(voll=8, pc=4))[:-1])), M())
        return k
    P = [(0, 0, 14.9, 1.20)] + [(np.cos(e) * d, np.sin(e) * d, h, r) for e, d, h, r in [(i * TAU / 6 + .3, 3.4 + .5 * (i % 2), 9.4 - 1.6 * (i % 3), .92 - .08 * (i % 2)) for i in range(6)] + [(i * TAU / 9, 6.1 + .4 * (i % 2), 6.6 - 1.3 * (i % 3) + .4 * (i % 2), .72 - .06 * (i % 3)) for i in range(9)]]
    P = P if not fern() else P[:10]
    for i, (x, z, h, r) in enumerate(P):
        k = saeule_k(h, r, i).t(x, -.1, z)
        if i < 7 and nah(): a.teil(k, (x, -.1, z), Motion('starr', smin=.97, smax=1.03, s_c=3, sy=.3, ph=i / 7))
        else: a += k
    for i in range(je(voll=8, pc=6, q=4, pcf=0, qf=0)): e = i * 2.4; p = (np.cos(e) * 4.2, -6.5 - (i % 3), np.sin(e) * 4.2); a.teil(kristall(.09, .28, 5, 'flamme', '#ffe8a0').t(*p), p, Motion('tropfen', bob=2.6, bob_c=2, smin=.2, ph=i / 8))


@modell('Sonnenuhr', 'Sonnenuhr', G, 'SZ_Sonnenuhr', stufen=2, ao=0.3, note='Stundenplatte mit zwölf Zeichen, goldener Schattenzeiger mit Skarabäus; ein Lichtpunkt wandert')
def sonnenuhr(a):
    a += sockel8(1.12, .72, .62, 14, NACHTS, 8); a += dreh([(0, 1.10), (.66, 1.10), (.70, 1.125), (.70, 1.17), (.67, 1.195), (0, 1.195)] if S.art != 'q' else [(0, 1.1), (.69, 1.1), (.69, 1.195), (0, 1.195)], seg(60, 24, 12, 8, 6), 'stein', HELLS, laengs=False)
    if nah(): a += friesring(.704, 1.148, .055, 'gold', int(je(voll=60, pc=24, q=12))); a += sum((dreh([(q - b, 1.196), (q - b * .8, 1.196 + d), (q + b * .8, 1.196 + d), (q + b, 1.196)], seg(60, 24, 12), *lack(c)[:1], c, lack(c)[1], hart=30) for q, b, d, c in ((.63, .025, .012, GOLD), (.55, .045, .007, LAPIS), (.485, .016, .012, GOLD), (.20, .012, .010, GOLD))), M())
    if nah():
        for i in range(12): z_ = zeichen(['ankh', 'falke', 'sonne', 'djed', 'auge', 'schilf2', 'skarab', 'was', 'stern', 'krug', 'papyrus', 'kobra'][i], .19 if i % 3 else .22, .006, [TIEF, ROT, LAPIS][i % 3], 'stein', .1) if fein_() else M(); a += z_.r(-90, 0, 0).t(0, 1.196, .44).r(0, i * 30, 0) if fein_() else M(); a += zier(.09, .016, .016, KARNEOL if i % 3 == 0 else GOLD).r(0, 90, 0).t(0, 1.206, .55).r(0, i * 30, 0)
    B = np.array([(0, 0), (.40, 0), (.40, .03), (.05, .62), (0, .62)]); m = platte(B, .05, .012 if S.art == 'voll' else 0, 'metall', GOLD, 1.0, unten=S.art in ('voll', 'pc', 'q')); a += m.t(-.12, 1.20, -.025)
    if fein_(): a += sum((zeichen(q, .10, .006, LAPIS, 'email', .3).r(0, r_, 0).t(x, y, z) for z, r_ in ((.026, 0), (-.026, 180)) for q, x, y in (('sonne', -.075, 1.52), ('auge', -.01, 1.39), ('ankh', .05, 1.26))), M())
    a += dreh([(0, 0), (.032, .002), (.026, .03), (0, .045)], seg(14, 6, 4), 'email', LAPIS, .3).t(-.095, 1.815, 0) if nah() else M()
    a.teil(edelstein(.034, '#ffb040', mat='sonne').r(-90, 0, 0).t(0, 1.206, .345), (0, 1.2, 0), dreht(1)) if nah() else None


@modell('Sonnenzeichen', 'Sonnenzeichen', G, 'SZ_Sonnenzeichen', stufen=2, boden=False, ao=0.2, note='Drei Sonnen über dem Tor: Strahlenkränze um geschliffene Sonnensteine auf Lapisgrund')
def sonnenzeichen(a):
    a += block(3.46, .98, .19, 930, NACHTS, .02, 0, ohne='-z', g=.15, fein=.7, lf=True).t(0, 0, -.005); a += sum((zier(3.40, .05, .06, GOLD).t(0, s * .455, .095) for s in (-1, 1)), M()) + sum((zier(.90, .05, .06, GOLD).r(0, 0, 90).t(s * 1.695, 0, .095) for s in (-1, 1)), M()) if nah() else M(); a += sum((fries(3.30, .085, 'gold').t(0, s * .375, .096) for s in (-1, 1)), M()) if nah() else M()
    if fein_(): a += sum((zeichen(q, .34, .02, c, *(('metall', 1.0) if edel(c) else ('email', .3))).t(x, -.17, .092) for q, x, c in (('ankh', -.575, TUERKIS), ('ankh', .575, TUERKIS))), M())
    for i, x in enumerate((-1.15, 0, 1.15)):
        k = 1.0 if i == 1 else .90; r = .185 * k; n = je(voll=24, pc=16, q=8, pcf=6, qf=5)
        a += dreh([(r * .98, 0), (r * 1.18, 0), (r * 1.20, .055), (r * 1.08, .075), (r * .98, .055)], seg(44, 18, 8), 'metall', GOLD, 1.0, hart=30).r(90, 0, 0).t(x, 0, .095); a += dreh([(r * 1.22, .0), (r * 1.22, .026), (r * 1.36, .026), (r * 1.36, 0)], seg(44, 18, 8), 'email', TUERKIS, .35, hart=30).r(90, 0, 0).t(x, 0, .092) if nah() else M()
        for j in range(n): l = (.155 if j % 2 == 0 else .085) * k; c = GOLD if j % 2 == 0 else KARNEOL; st, gg = lack(c); w = 360 * j / n; P = np.array([(-.028, 0), (.028, 0), (0, l)]) * [24 / n if n < 24 else 1, 1]; a += (platte(P, .030, .008, st, c, gg, unten=False) if S.art == 'voll' else lochplatte(P, [], .03, st, c, g=gg)).t(0, r * 1.36, 0).r(0, 0, w).t(x, 0, .094)
        so = sum((dreh([(0, .165 * k), (r * .42, .150 * k), (r * .78, .090 * k), (r * .97, .0)], je(voll=16, pc=12, q=8, pcf=6, qf=5) / max(S.q, 1e-6), 'weiss', '#ffb448', hart=5, streu=0) for _ in (0,)), M()).r(90, 0, 0); so.C = np.clip(so.C * (.70 + .50 * np.clip(so.N @ norm(A(.4, .8, .5)), 0, 1))[:, None], 0, 1); a.teil(so.stoff('sonne').t(x, 0, .13), (x, 0, .13), pulst(.035, 3, ph=i / 3))


@modell('Gong', 'Tempelgong', G, 'SG_Gong', stufen=2, ao=0.3, misch=1.2, note='Gehämmerter Bronzegong mit Sonnenrelief zwischen Papyrussäulen; er schwingt nach')
def gong(a):
    for s in (-1, 1): a += saeule(2.28, .150, 5, 'papyrus', 40, 8, HELLS, deck=False).t(s * .83, 0, 0)
    a += block(2.08, .18, .36, 940, HOLZ2, .016, 0, 'eiche', lf=True).t(0, 2.37, 0) + kranz(1.98, .26, .19, .06, blatt=.07, rundstab=False).t(0, 2.46, 0); a += sum((fries(1.98, .13, 'gold').r(0, 0 if s > 0 else 180, 0).t(0, 2.37, s * .184) for s in (-1, 1)), M()) if nah() else M()
    fe, so, fl, fr = fluegelsonne(.90, .20, .028, 'sonne', False, 8); a += (fe + so + fl + fr).t(0, 2.54, .20) if nah() else M()
    R = .60; n = seg(72, 28, 12, 8, 6); y = lambda r: .030 + .035 * np.exp(-((r - .12) / .10) ** 2) + .022 * np.exp(-((r - .47) / .05) ** 2); r_ = np.linspace(0, R, je(voll=34, pc=9, q=5, pcf=2, qf=2))
    def scheibe(vor):
        q = dreh([(r, y(r)) for r in r_] + [(R + .012, .012), (R + .012, -.012)] if nah() else [(0, .05), (R, .03), (R, -.01)], n, 'metall', '#e8a848', 1.0, hart=70, laengs=False)
        if S.art == 'voll': k = np.hypot(q.P[:, 0], q.P[:, 2]); h = .0045 * rauschen(q.P, 26, 4 + vor, 1) * (k < R - .02); q.P[:, 1] += h; q.N = normalen(q.P, q.F, q.N)
        return q.r(90, 0, 0)
    g = scheibe(0) + scheibe(1).r(0, 180, 0)
    if nah():
        D = sum((dreh([(q - b, .03), (q, .03 + d), (q + b, .03)], n, *lack(c)[:1], c, lack(c)[1], hart=80) for q, b, d, c in ((.545, .030, .030, GOLD), (.36, .028, .016, LAPIS), (.31, .012, .020, GOLD), (.41, .012, .020, GOLD))), M()).r(90, 0, 0) + edelstein(.075, TUERKIS).t(0, 0, .060)
        if fein_(): D = D + sum(((platte(np.array([(-.022, 0), (.022, 0), (0, .10)]), .012, .003 if S.art == 'voll' else 0, 'metall', GOLD if j % 2 else KARNEOL, 1.0, unten=False)).t(0, .19, .035).r(0, 0, j * 22.5) for j in range(16)), M()) + sum((zeichen(['ankh', 'auge', 'falke', 'djed', 'sonne', 'kobra', 'skarab', 'was'][j], .085, .008, NACHTS, 'email', .3).t(0, .425, .042).r(0, 0, j * 45) for j in range(8)), M()) + sum((kugel(.013, 8, 'metall', '#fff0b0', 1.0).t(0, .582, .022).r(0, 0, j * 15) for j in range(24 if S.art == 'voll' else 0)), M())
        g = g + D + (D.r(0, 180, 0) if S.art == 'voll' else M())
    sl = sum((rohr([(s * .40, .43, 0), (s * .40, 1.0, 0)], .013, seg(8, 4, 3), 'seil', '#ffe0a8') + (dreh([(.0, .0), (.030, .0), (.030, .05), (0, .05)], seg(12, 6, 4), 'metall', GOLD, 1.0).t(s * .40, .95, 0) + ringe([(s * .40 + .032 * np.cos(e), .455 + .032 * np.sin(e), 0) for e in np.linspace(0, TAU, je(voll=15, pc=9))[:-1]], .008) if fein_() else M()) for s in (-1, 1)), M()); a.teil((g + sl).t(0, 1.30, 0), (0, 2.28, 0), pendelt(3.7, 3, (1, 0, 0)))
    if fein_():   # Schlägel lehnt an der Säule
        a += rohr([(.56, .02, .16), (.66, .86, .10)], .016, seg(9, 5, 3), 'eiche', HOLZ2) + kugel(.075, seg(18, 8, 5), 'samt', KARNEOL, sy=.85).t(.668, .92, .097) + dreh([(.017, 0), (.030, .01), (.017, .02)], seg(12, 6, 4), 'metall', GOLD, 1.0).t(.655, .82, .104)
    a += wehenkreis(.19, .12, .05, 6).t(-.83, 0, 0) + wehenkreis(.19, .12, .05, 7).t(.83, 0, 0) if nah() else M()

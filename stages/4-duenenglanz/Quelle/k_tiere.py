"""Vierbeiner der versunkenen Wüste: Wüstenschakal (Gegner) und Fennek (Tier). Beide teilen sich Gerüst und Bewegungen (k_bewegung.vier_bewegung)."""
import mimik
from k_gegner import *


def geruest(w, k):
    """Knie, Fuß- und Ohrknochen in Einheiten des Schakals (k = Maßstab)."""
    P = w.P; v = lambda *q: V3(*q) * k
    for s, L in LR:
        P['LegF' + L] = v(s * .135, .780, .400); P['LegB' + L] = v(s * .135, .800, -.450); w.knochen('KneeF' + L, 'LegF' + L, v(s * .150, .500, .365)); w.knochen('KneeB' + L, 'LegB' + L, v(s * .160, .520, -.335)); w.knochen('FootF' + L, 'KneeF' + L, v(s * .155, .110, .440)); w.knochen('FootB' + L, 'KneeB' + L, v(s * .165, .110, -.500)); [beinchen(w, f'Leg{q}{L}', f'Knee{q}{L}', f'Foot{q}{L}') for q in 'FB']; w.knochen('Ohr' + L, 'Head', v(s * .072, 1.140, .640))
def pfoten(w, g, k, c, kr0, kr1):
    v = lambda *q: V3(*q) * k
    for s, L in LR:
        for q, x, z in (('F', .155, .440), ('B', .165, -.500)):
            F = f'Foot{q}{L}'; g.ei(F, v(s * x, .062, z + .035), tuple(v(.052, .048, .070)), c, k=.02 * k)
            for i, dx in enumerate((-.036, -.012, .012, .036)): zz = z + .090 + (.013 if i in (1, 2) else 0); g.ei(F, v(s * x + dx, .036, zz), tuple(v(.0165, .030, .032)), c, k=.006 * k); w.teil(dorn(v(s * x + dx, .036, zz + .022), v(s * x + dx * 1.1, .008, zz + .066), .0095 * k, kr0, kr1, (0, .12, 0), 5, 2, 'weiss'), F)


# ------------------------------------------------------------------ Wüstenschakal
@wesen('DesertJackal', 'Wüstenschakal')
def schakal():
    w = Wesen('DesertJackal', 'Wüstenschakal', f'{ALT}/DesertJackal.json', 1.45, (11500, 3400), 1024, 3, .024); P = w.P; geruest(w, 1.0); S0, SD, N0, N1, W = '#c98a4a', '#8a5228', '#2c2a4c', '#4a4878', '#f2deb0'
    P['Head'] = V3(0, 1.00, .60); P['Jaw'] = V3(0, .985, .770); P['Tail0'] = V3(0, .850, -.58); P['Tail1'] = V3(0, .790, -.88); w.knochen('Tail2', 'Tail1', (0, .680, -1.07), (110, 8, 1.2)); w.knochen('Anh', 'Body', (0, .735, .600), (120, 7, 1.2)); w.spitze = {'Tail2': V3(0, -.12, -.12), 'Anh': V3(0, -.10, 0)}
    g = w.g('leib', 'fell', amp=.75); g.kette('Body', [(0, .800, -.480, .150), (0, .815, -.250, .128), (0, .790, .040, .152), (0, .785, .300, .182)], S0, sx=.90, k=.05); g.ei('Body', (0, .690, .270), (.125, .150, .200), W, None, .05); g.ei('Body', (0, .860, .300), (.125, .110, .19), N0, None, .05); g.kette(['Body', 'Head'], [(0, .840, .380, .155), (0, .945, .520, .122), (0, 1.030, .620, .105)], S0, k=.04)
    g.ei('Head', (0, 1.075, .680), (.108, .100, .125), S0); g.ei('Head', (0, 1.125, .680), (.070, .050, .09), N0, k=.03); g.kette('Head', [(0, 1.055, .770, .080), (0, 1.034, .930, .050), (0, 1.026, 1.080, .036), (0, 1.024, 1.150, .029)], S0, sx=1.05, k=.03, zieh=.4); g.kette('Head', [(0, 1.100, .800, .024), (0, 1.066, .930, .018), (0, 1.044, 1.06, .012)], N0, k=.018); g.kette('Jaw', [(0, .980, .770, .046), (0, .962, .930, .031), (0, .966, 1.075, .022)], W, sx=1.15, sy=.85, k=.008, zieh=.4); g.quader('Head', (0, .9985, 1.03), (.10, .0105, .215), .002, '#7a2436', None, .004, 1)
    for s, L in LR:
        g.kette('Head', [(s * .022, 1.098, .840, .015), (s * .062, 1.130, .775, .021), (s * .098, 1.135, .700, .010)], N0, k=.010); g.ei('Head', (s * .072, 1.030, .700), (.045, .050, .08), W, k=.02)
        for y, z, l, dy in ((1.03, .63, .115, -.05), (1.07, .60, .125, .01), (.985, .66, .095, -.07)): g.kette('Head', [(s * .085, y, z, .032), (s * (.085 + l * .55), y + dy, z - l * .85, .004)], S0, k=.02)
        O = 'Ohr' + L; se = (1, 0, -s * .3); g.kette(O, [(s * .072, 1.135, .640, .060), (s * .100, 1.300, .620, .052), (s * .118, 1.500, .590, .005)], [N0], sy=.42, seite=se, k=.02, zieh=.7); g.kette(O, [(s * .078, 1.175, .672, .037), (s * .103, 1.310, .646, .031), (s * .115, 1.445, .612, .004)], '#e09a78', sy=.5, seite=se, k=.008, op=1); hohl(g, '#e09a78', 2)
        A_, K_, F_ = 'LegF' + L, 'KneeF' + L, 'FootF' + L; g.ei(A_, (s * .110, .745, .365), (.075, .150, .110), S0, (-12, 0, s * 4), .04); g.kette(A_, [(s * .135, .660, .375, .070), (*P[K_], .050)], S0, k=.02); g.kette(K_, [(*P[K_], .048), (s * .154, .330, .400, .038), (s * .155, .130, .432, .036)], [S0, SD], k=.015); g.kette(F_, [(s * .155, .120, .435, .036), (s * .155, .070, .465, .040)], SD, k=.012)
        A_, K_, F_ = 'LegB' + L, 'KneeB' + L, 'FootB' + L; g.ei(A_, (s * .100, .735, -.420), (.085, .165, .135), S0, (16, 0, s * 4), .04); g.kette(A_, [(s * .135, .655, -.375, .082), (*P[K_], .054)], S0, k=.02); g.kette(K_, [(*P[K_], .052), (s * .163, .400, -.455, .040), (s * .165, .305, -.545, .034), (s * .165, .130, -.505, .032)], [S0, S0, SD], k=.015); g.kette(F_, [(s * .165, .120, -.503, .033), (s * .165, .070, -.475, .040)], SD, k=.012)
        w.teil(reif((s * .155, .205, .420), (0, 1, -.22), .040, .042, .011, GOLD, 14), K_.replace('B', 'F')); w.teil(reif((s * .165, .205, -.522), (0, 1, -.16), .037, .042, .011, GOLD, 14), K_); w.teil(reif((s * .104, 1.335, .616), (s * .10, 1, -.13), .046, .013, .006, GOLD, 12, .5), O); w.teil(reif((s * .108, 1.375, .610), (s * .10, 1, -.13), .042, .008, .006, TUERKIS, 12, .5, 'email', False), O)
    pfoten(w, g, 1.0, '#3a2a34', '#2a2030', '#d8c8b0'); g.kette(['Tail0', 'Tail1', 'Tail2'], [(0, .855, -.560, .052), (0, .795, -.860, .080), (0, .690, -1.050, .074), (0, .580, -1.215, .008)], [S0, N0, N0], k=.03)
    def sattel(P): x, y, z = P.T; n = S3.nz(P, 9, 9, 3); return maske(y + .025 * n + .06 * maske(np.abs(z - .25), .25, .0) * 0, .800, .865) * maske(z, .60, .46) + maske(z, -.60, -.68)
    def zeichen_(P): x, y, z = P.T; q = np.abs(x); return np.maximum(glyphen((z - .30) / .17 * -np.sign(x) + .5, (y - .640) / .17, ('auge',)) * (np.abs(z - .30) < .085) * (q > .08), glyphen((z + .455) / .15 * -np.sign(x) + .5, (y - .655) / .15, ('ankh',)) * (np.abs(z + .455) < .075) * (q > .08))
    def mal(P, C, N, g):
        x, y, z = P.T; q = np.abs(x); n = S3.nz(P, 9, 9, 3); m = np.clip(sattel(P), 0, 1); C = misch(C, '#e2ac66', .45 * maske(n, .1, .8)); C = misch(C, W, .8 * maske(-N[:, 1] + .3 * n, .30, .85) * maske(y, .60, .68) * maske(z, -.62, -.55)); C = misch(C, N0, .95 * m * maske(y, .45, .55)); C = misch(C, N1, .5 * m * maske(N[:, 1] + .3 * n, .6, 1.1)); C = misch(C, '#8a88b8', .35 * m * maske(np.sin(z * 60 + 5 * n + 9 * q), .55, .95)); C = misch(C, '#3a2a34', .9 * maske(y + .02 * n, .20, .10))
        C = misch(C, W, .85 * maske(z, .80, .87) * maske(y + .006 * n - .08 * (1.08 - z), 1.018, 1.002)); C = misch(C, N0, .75 * maske(q, .034, .014) * maske(z, .60, .70) * maske(N[:, 1], .2, .5)); C = misch(C, '#120e18', maske(z, 1.140, 1.165) * maske(y, 1.000, 1.010)); C = misch(C, '#6a2436', .85 * maske(np.abs(y - 1.000 + (z - .8) * .0), .010, .004) * maske(z, .79, .84))
        d = np.sqrt(((z - .765) / .048) ** 2 + ((y - 1.098) / .0225) ** 2); C = misch(C, '#120e18', maske(d, 1.35, 1.1) * maske(q, .04, .055)); C = misch(C, GOLD, .95 * linie(d, 1.55, .16) * maske(q, .04, .055) * maske(y, .9, 1.0)); C = misch(C, GOLD, .9 * maske(np.abs(y - 1.075 + (.72 - z) * .25), .007, .003) * maske(z, .725, .715) * maske(z, .62, .635) * maske(q, .05, .07)); return misch(C, GOLD, .95 * zeichen_(P))
    g.malen += [mal, hohlfarbe(.010)]; g.glut = lambda P, C, N, g: lin('#c88a20') * (.28 * zeichen_(P))[:, None]; w.haut = 'leib'
    # Halskragen, Rückenschmuck
    ax = norm(V3(0, .55, .80)); pr = [(.150, -.030), (.166, -.026), (.170, -.010), (.166, .010), (.158, .026), (.140, .030)]; w.teil(richten(dreh(pr[::-1], 30 / S.q, 'metall', GOLD, hart=50).s_(.98, 1, 1.02), (0, .895, .455), ax, (0, 1, 0)), 'Body', lambda P, N, C: misch(misch(C, LAPIS, maske(np.abs((P - V3(0, .895, .455)) @ ax), .016, .014)), TUERKIS, maske(np.abs((P - V3(0, .895, .455)) @ ax), .016, .014) * maske(np.sin(np.arctan2(P[:, 0], P[:, 1] - .895) * 16), .1, .3)))
    m0, m1 = stein((0, .775, .585), (0, -.45, .9), (0, 1, .4), .030, .040, .018, KARNEOL, GOLD); w.teil(m0, 'Body', glut='#8a2410'); w.teil(m1, 'Body'); w.teil(WU.zeichen('ankh', .095, .010, GOLDH).t(0, .635, .606), 'Anh', rund=False)
    for i, z in enumerate((.250, .110, -.030, -.170, -.310)): y = (.972, .942, .940, .944, .950)[i]; h = (.090, .100, .092, .080, .066)[i]; w.teil(blatt3((0, y - .010, z), (0, .80, -.60), (0, .6, .8), h * 1.35, .060, GOLDD, GOLDH, 'lanze', 5, .25, -.10, .08, 'metall', .04), 'Body'); w.teil(kugelteil((0, y, z + .012), (.026, .016, .026), GOLD, 12, 'metall'), 'Body'); [w.teil(blatt3((s * .030, y - .016, z), (s * .65, .55, -.60), (s * .5, .6, .4), h * .85, .038, '#1a9a8c', '#4ae8d4', 'lanze', 3, .25, -.10, .08, 'email', .04), 'Body') for s in (1, -1)]
    for s in (1, -1):
        leuchtauge(w, 'Head', (s * .072, 1.098, .762), .024, (s * .80, .12, .56), (1.35, .75), 18)
        for z, x, l in ((1.110, .024, .036), (1.06, .031, .016), (1.01, .035, .015), (.95, .039, .015), (.90, .043, .014)): w.teil(dorn((s * x, 1.002, z), (s * x, 1.002 - l, z + .003), l * .22 + .0018, '#f0e2c0', '#ffffff', n=5, seg=2, stoff='weiss'), 'Head')
        for z, x, l in ((1.075, .016, .028), (1.02, .024, .013), (.96, .029, .013)): w.teil(dorn((s * x, .974, z), (s * x, .976 + l, z), l * .22 + .0018, '#f0e2c0', '#ffffff', n=5, seg=2, stoff='weiss'), 'Jaw')
    w.teil(kugelteil((0, 1.026, 1.172), (.027, .021, .020), '#100c16', 12), 'Head', matt=1.0); w.teil(blatt3((0, .982, .80), (0, -.02, 1), (0, 1, 0), .245, .040, '#a02a40', '#f07a88', 'rund', 5, .12, -.02, .05, 'weiss'), 'Jaw')
    w.fokus((0, 1.07, .80), .20, 1.6); vier_bewegung(w, 1.0, True, .7); return mimik.mimik(w, kiefer=0, lider=mimik.lider(w, '#a8743c', auf=40))


# ------------------------------------------------------------------ Fennek
@wesen('Fennec', 'Fennek', 'Tier')
def fennek():
    k = .42; w = Wesen('Fennec', 'Fennek', f'{ALT}/Fennec.json', .62, (4200, 1300), 1024, 2, .024, 'Pelt'); P = w.P; geruest(w, k); v = lambda *q: V3(*q) * k; q4 = lambda L: [tuple(np.array(a) * k) for a in L]; O, OH, D, W, R = '#e2a860', '#f0c88a', '#a86a38', '#fff4dc', '#f0a08a'
    P['Head'] = v(0, .97, .540); P['Jaw'] = v(0, .975, .720); P['Tail0'] = v(0, .810, -.560); P['Tail1'] = v(0, .760, -.86); w.knochen('Tail2', 'Tail1', v(0, .70, -1.08), (110, 8, 1.0)); w.spitze = {'Tail2': v(0, -.10, -.18)}
    for s, L in LR: P['Ohr' + L] = v(s * .100, 1.165, .600)
    g = w.g('leib', 'fell', amp=.9); g.kette('Body', q4([(0, .770, -.450, .170), (0, .780, -.230, .158), (0, .765, .040, .168), (0, .770, .280, .182)]), O, k=.05 * k); g.ei('Body', v(0, .690, .330), tuple(v(.130, .160, .170)), W, None, .05 * k); g.kette(['Body', 'Head'], q4([(0, .830, .360, .160), (0, .950, .490, .145), (0, 1.030, .580, .140)]), O, k=.05 * k); [g.kette('Body', q4([(x, y, z, .055), (x * 1.1, y - .13, z + .06, .006)]), W, k=.03 * k) for x, y, z in ((0, .70, .44), (.065, .74, .42), (-.065, .74, .42), (.03, .80, .48), (-.03, .80, .48))]
    g.ei('Head', v(0, 1.070, .650), tuple(v(.172, .145, .165)), O); g.ei('Head', v(0, 1.130, .670), tuple(v(.120, .075, .12)), OH, k=.03 * k); g.kette('Head', q4([(0, 1.040, .760, .098), (0, 1.010, .900, .054), (0, 1.002, .985, .034)]), W, k=.035 * k); g.kette('Jaw', q4([(0, .960, .730, .052), (0, .948, .860, .034), (0, .954, .935, .024)]), W, sx=1.1, k=.010 * k, zieh=.4); g.quader('Head', v(0, .984, .90), tuple(v(.10, .012, .135)), .002 * k, '#7a2c30', None, .004 * k, 1)
    for s, L in LR:
        g.ei('Head', v(s * .110, 1.015, .690), tuple(v(.075, .072, .100)), W, k=.03 * k); Oh = 'Ohr' + L; se = (1, 0, -s * .35)
        for y, z, l, dy in ((1.02, .60, .115, -.06), (1.07, .57, .11, .0), (.975, .65, .09, -.08)): g.kette('Head', q4([(s * .125, y, z, .045), (s * (.125 + l * .62), y + dy, z - l * .75, .005)]), W, k=.025 * k)
        g.kette(Oh, q4([(s * .105, 1.150, .600, .088), (s * .175, 1.360, .580, .118), (s * .235, 1.560, .555, .080), (s * .272, 1.735, .530, .006)]), [O, O, D], sy=.34, seite=se, k=.03 * k, zieh=.7); g.kette(Oh, q4([(s * .118, 1.215, .640, .052), (s * .182, 1.375, .618, .082), (s * .236, 1.545, .590, .052), (s * .266, 1.680, .556, .005)]), R, sy=.42, seite=se, k=.012 * k, op=1); hohl(g, R, 3)
        for i in range(4): t = .15 + .2 * i; p = v(s * (.075 + .105 * t), 1.19 + .30 * t, .640 - .03 * t); w.teil(blatt3(p, v(s * .55, .85, .25), (s * -.3, .1, 1), .115 * k, .030 * k, '#fff4dc', '#ffffff', 'lanze', 3, .2, .2, .05, 'weiss'), Oh)
        A_, K_, F_ = 'LegF' + L, 'KneeF' + L, 'FootF' + L; g.ei(A_, v(s * .110, .720, .350), tuple(v(.080, .140, .110)), O, (-12, 0, s * 4), .04 * k); g.kette(A_, q4([(s * .135, .650, .370, .072)]) + [(*P[K_], .054 * k)], O, k=.02 * k); g.kette(K_, [(*P[K_], .050 * k)] + q4([(s * .155, .130, .432, .042)]), [OH], k=.015 * k); g.kette(F_, q4([(s * .155, .120, .435, .042), (s * .155, .070, .465, .046)]), W, k=.012 * k)
        A_, K_, F_ = 'LegB' + L, 'KneeB' + L, 'FootB' + L; g.ei(A_, v(s * .105, .710, -.400), tuple(v(.095, .165, .145)), O, (16, 0, s * 4), .04 * k); g.kette(A_, q4([(s * .135, .645, -.370, .086)]) + [(*P[K_], .058 * k)], O, k=.02 * k); g.kette(K_, [(*P[K_], .056 * k)] + q4([(s * .163, .400, -.455, .046), (s * .165, .305, -.545, .040), (s * .165, .130, -.505, .038)]), [O, OH, OH], k=.015 * k); g.kette(F_, q4([(s * .165, .120, -.503, .040), (s * .165, .070, -.475, .046)]), W, k=.012 * k)
    pfoten(w, g, k, W, '#5a4438', '#d8c4a8'); g.kette(['Tail0', 'Tail1', 'Tail2'], q4([(0, .815, -.540, .066), (0, .775, -.740, .118), (0, .740, -.930, .142), (0, .690, -1.110, .108), (0, .625, -1.315, .006)]), [O, O, O, D], k=.04 * k, zieh=1.4)
    def mal(P, C, N, g):
        x, y, z = (P / k).T; q = np.abs(x); n = S3.nz(P / k, 7, 9, 3); C = misch(C, D, .50 * maske(N[:, 1] + .3 * n, .55, 1.0) * maske(y, .78, .88) * maske(z, .45, .25)); C = misch(C, OH, .5 * maske(n, .15, .7)); C = misch(C, W, .85 * maske(-N[:, 1] + .3 * n, .25, .75) * maske(y, .52, .62) * maske(z, -.60, -.50)); C = misch(C, W, .85 * maske(z, .60, .70) * maske(y + .012 * n - .06 * maske(q, .04, .16), 1.045, 1.010))
        for s in (1, -1): C = misch(C, '#6a3c22', .85 * maske(np.linalg.norm((np.c_[x, y, z] - [s * .098, 1.085, .772]) * [1, 1.25, .8], axis=1), .064, .052)); C = misch(C, '#8a4c2a', .7 * maske(np.linalg.norm((np.c_[x, y, z] - [s * .060, 1.030, .850]) * [1, .8, .5], axis=1), .030, .016)); C = misch(C, W, .8 * maske(np.linalg.norm((np.c_[x, y, z] - [s * .075, 1.160, .745]) * [1, 1.7, 1], axis=1), .040, .022))
        C = misch(C, '#7a2c30', .8 * maske(np.abs(y - .985), .010, .004) * maske(z, .80, .85)); return misch(C, '#4a2c22', .92 * maske(z + .02 * n, -1.12, -1.20))
    g.malen += [mal, hohlfarbe(.012 * k)]; w.haut = 'leib'
    for s in (1, -1):
        w.lid(g, 'Head', v(s * .098, 1.088, .765), .044 * k, (s * .60, .10, .80), O, .92, 4); w.auge('Head', v(s * .106, 1.090, .776), .045 * k, (s * .60, .10, .80), '#a8642a', gross=1.18, pup=.72, platt=.85, form=(1.06, 1))
        for i, (dy, dz) in enumerate(((0, 0), (-.013, -.016), (.013, -.014))): p = v(s * .040, 1.012 + dy, .915 + dz); w.teil(dorn(p, p + v(s * .17, .016 + dy * 2.4, -.045), .0032 * k, '#fff8ea', '#ffffff', (0, .05, 0), 3, 3, 'weiss', .5), 'Head')
    w.teil(kugelteil(v(0, 1.018, 1.012), tuple(v(.027, .022, .020)), '#1c1416', 12), 'Head', matt=1.0); w.teil(kugelteil(v(.008, 1.030, 1.024), tuple(v(.007, .005, .005)), '#e8dcd8', 6), 'Head')
    # Goldreif mit kleinem Skarabäus: das Tier des Königs
    ax = norm(V3(0, .62, .78)); w.teil(richten(dreh([(.150, -.012), (.162, -.009), (.162, .009), (.150, .012)][::-1], 24 / S.q, 'metall', GOLD, hart=40).s_(k, k, k), v(0, .905, .435), ax, (0, 1, 0)), 'Body'); w.teil(kugelteil(v(0, .800, .545), tuple(v(.030, .036, .020)), TUERKIS, 10, 'email'), 'Body')
    w.fokus(tuple(v(0, 1.07, .72)), .24 * k, 1.7); vier_bewegung(w, k, False, 1.0); return mimik.mimik(w, kiefer=0, lider=mimik.lider(w, '#e0b47c', auf=44))

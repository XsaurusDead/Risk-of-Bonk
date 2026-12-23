"""Waldtiere: Fuchs, Hirsch, Reh, Frosch."""
import os, numpy as np
import sdfn as S3
from wesen import Wesen, V3
import mimik
from wteile import *
ALT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'alt')
LR = ((1, 'L'), (-1, 'R'))


@wesen('fox', 'Fuchs', 'Tier')
def fuchs():
    w = Wesen('fox', 'Fuchs', f'{ALT}/fox.json', 2.6, (7000, 2200), 1024, 3, 0.022, 'Pelt'); g = w.g('leib', 'fell'); O, D, W, K, R = '#e8752a', '#c04a1c', '#fdf3e0', '#33201e', '#f79a48'
    g.kette('Body', [(0, 1.44, -0.92, .34), (0, 1.45, -0.55, .385), (0, 1.41, -0.05, .37), (0, 1.38, .38, .425), (0, 1.44, .74, .37)], [O] * 4, sx=0.92)
    g.kette(['Neck', 'Neck'], [(0, 1.47, .74, .355), (0, 1.66, 1.02, .325), (0, 1.80, 1.26, .32)], O); g.ei('Body', (0, 1.17, .80), (.27, .33, .27), W); g.ei('Neck', (0, 1.34, .98), (.245, .28, .22), W)
    for i, (x, y, z, dx, dy, dz) in enumerate([(0, 1.06, .96, 0, -.26, .13), (.12, 1.12, .92, .07, -.24, .09), (-.12, 1.12, .92, -.07, -.24, .09), (.06, 1.28, 1.10, .02, -.24, .12), (-.06, 1.28, 1.10, -.02, -.24, .12)]): g.kette('Body' if i < 3 else 'Neck', [(x, y, z, .11), (x + dx, y + dy, z + dz, .012)], W, k=.05)   # Brustzotteln
    g.ei('Head', (0, 1.86, 1.40), (.385, .325, .38), O); g.ei('Head', (0, 1.98, 1.44), (.27, .17, .27), R)   # Schädel, Stirn
    g.kette('Head', [(0, 1.80, 1.64, .235), (0, 1.735, 1.95, .125), (0, 1.715, 2.17, .078)], O, sx=.95, k=.09); g.kette('Jaw', [(0, 1.60, 1.62, .115), (0, 1.622, 1.95, .068), (0, 1.635, 2.08, .045)], W, k=.035)
    for s, L in LR:
        g.ei('Head', (s * .275, 1.70, 1.42), (.17, .165, .24), W, k=.07)
        for (y, z, l, dy) in ((1.66, 1.28, .26, -.05), (1.75, 1.22, .27, .03), (1.60, 1.38, .20, -.10)): g.kette('Head', [(s * .29, y, z, .085), (s * (.29 + l * .62), y + dy, z - l * .75, .010)], W, k=.05)   # Backenbart
        E = f'Ear{s}'; g.kette(E, [(s * .250, 2.03, 1.24, .215), (s * .325, 2.36, 1.19, .150), (s * .400, 2.73, 1.15, .010)], [O, K], sx=1.0, sy=.42, seite=(1, 0, -s * .25), k=.05, zieh=.7); g.kette(E, [(s * .275, 2.12, 1.335, .130), (s * .335, 2.38, 1.27, .088), (s * .385, 2.61, 1.205, .010)], W, sy=.50, seite=(1, 0, -s * .25), k=.02, op=1)
        x = s * .245; H, KH, FH = f'Hind{L}', f'KneeHind{L}', f'FootHind{L}'; g.ei(H, (x * .92, 1.24, -.80), (.205, .34, .30), O, (18, 0, 0)); g.kette(H, [(x, 1.08, -.72, .20), (s * .262, .80, -.57, .128)], O); g.kette(KH, [(s * .264, .775, -.56, .118), (s * .264, .50, -.80, .078), (s * .264, .25, -1.02, .066)], [D, K]); g.kette(FH, [(s * .264, .23, -1.045, .070), (s * .264, .105, -.985, .072), (s * .264, .085, -.84, .082)], K)
        F, KF, FF = f'Fore{L}', f'KneeFore{L}', f'FootFore{L}'; g.ei(F, (x * .90, 1.24, .66), (.17, .30, .22), O, (-14, 0, 0)); g.kette(F, [(x, 1.05, .62, .150), (s * .262, .78, .525, .098)], O); g.kette(KF, [(s * .264, .76, .52, .092), (s * .264, .50, .65, .070), (s * .264, .22, .78, .064)], [D, K]); g.kette(FF, [(s * .264, .21, .79, .068), (s * .264, .105, .80, .072), (s * .264, .085, .92, .082)], K)
        for z0, fb in ((-.79, FH), (.965, FF)):
            for dx in (-.052, 0, .052): g.ei(fb, (s * .264 + dx, .062, z0 + (.012 if dx == 0 else 0)), (.036, .050, .062), K, k=.016)
    P = [w.P[f'Tail{i}'] for i in range(6)]; r = [.125, .215, .295, .325, .285, .185]; g.kette([f'Tail{i}' for i in range(6)], [(*p, q) for p, q in zip(P, r)] + [(.945, 1.13, -3.90, .018)], [O, O, O, O, O, W], k=.09, zieh=1.6)
    def malen(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 4.2, 9, 3); nk = np.abs(x)
        C = misch(C, D, 0.62 * maske(N[:, 1] + .22 * n, .52, .98) * maske(y, 1.35, 1.6) * maske(z, 1.35, .9)); m = maske(-N[:, 1] + .25 * n, .25, .75) * maske(np.abs(z + .1), 1.0, .8) * maske(y, 1.30, 1.10); C = misch(C, W, .85 * m)
        m = maske(z, 1.45, 1.62) * maske(y + .05 * n - .10 * np.clip(z - 1.7, 0, 1) - .10 * maske(nk, .08, .30), 1.775, 1.715); C = misch(C, W, m); C = misch(C, D, .55 * maske(nk + .02 * n, .085, .03) * maske(z, 1.35, 1.6) * maske(N[:, 1], .2, .5))
        for s in (1, -1): d = np.linalg.norm((P - [s * .235, 1.905, 1.70]) * [1, 1.35, .8], axis=1); C = misch(C, K, maske(d, .148, .128))
        e = maske(y, 2.08, 2.2) * maske(N[:, 2], .3, .6); C = misch(C, '#4a2c2a', .75 * e); C = misch(C, '#f2cdb0', .55 * maske(y, 2.02, 2.15) * maske(y, 2.45, 2.2) * maske(N[:, 2], .45, .75)); C = misch(C, '#b05a52', maske(z, 1.72, 1.80) * maske(np.abs(y - 1.668 - .02 * n * 0), .022, .010) * .85); t = maske(z, -3.18, -3.40); C = misch(C, W, maske(t + .35 * n * (t > 0) * (t < 1), .35, .65)); return C
    g.malen.append(malen)
    for s in (1, -1):
        w.lid(g, f'Eye{s}', (s * .222, 1.905, 1.672), .118, (s * .55, .08, .83), O, .92, 4); w.auge(f'Eye{s}', (s * .222, 1.905, 1.672), .118, (s * .55, .08, .83), '#ffab2e', gross=1.12, pup=.62, platt=.85, form=(1.06, 1))
        for i, (dy, dz) in enumerate(((.0, 0), (-.03, -.035), (.03, -.03))): p = V3(s * .098, 1.735 + dy, 2.02 + dz); w.teil(dorn(p, p + V3(s * .40, .035 + dy * 2.4, -.10 - .03 * i), .0075, '#fff8ea', '#ffffff', (0, .05, 0), 3, 3, 'weiss', .5), 'Head')
        for x0, z0, b in ((.264, -.775, 'FootHind'), (.264, .98, 'FootFore')):
            for dx in (-.052, 0, .052): p = V3(s * x0 + dx, .052, z0 + (.022 if dx == 0 else .01)); w.teil(dorn(p, p + V3(0, -.032, .072), .017, '#5a463e', '#d8c4a8', (0, .12, 0), 5, 2, 'weiss'), b + ('L' if s > 0 else 'R'))
    w.teil(kugelteil((0, 1.752, 2.245), (.064, .052, .046), '#1c1416', 12), 'Head', matt=1.0); w.teil(kugelteil((.018, 1.782, 2.272), (.016, .010, .010), '#e8dcd8', 6), 'Head')
    w.fokus((0, 1.85, 1.6), .65, 1.75); tier_leben(w); return mimik.mimik(w, kiefer=0, lider=mimik.lider(w, '#d8641e', auf=38))


def tier_leben(w):
    """Atmen, Blinzeln, zuckende Ohren – auf die vorhandenen Bewegungen gelegt."""
    w.boden = [('Death', .7)]
    for n in ('Idle', 'Eating'):
        if n not in w.clips: continue
        w.dehn(n, 'Body', lambda p: (1 + .012 * np.sin(p * TAU * 2), 1 + .016 * np.sin(p * TAU * 2), 1 + 0 * p))
        for s in (1, -1):
            if f'Eye{s}' in w.K: w.dehn(n, f'Eye{s}', lambda p: (1, 1 - .9 * np.exp(-((p - .31) / .012) ** 2) - .9 * np.exp(-((p - .74) / .012) ** 2), 1))
            if f'Ear{s}' in w.K: w.dazu(n, f'Ear{s}', lambda p, s=s: (10 * np.exp(-((p - .22 - .05 * s) / .02) ** 2) * np.sin(p * 220), s * 14 * np.exp(-((p - .55 + .18 * s) / .05) ** 2), 0 * p))


def hirsch(name, de, stag):
    w = Wesen(name, de, f'{ALT}/{name}.json', 3.6, (9000, 2700) if stag else (7500, 2400), 1024, 3, 0.020, 'Pelt'); g = w.g('leib', 'fell', amp=.55); O, D, W, K, H = ('#a2552a', '#6e3018', '#f3e4cc', '#2c1b18', '#bd6c38') if stag else ('#cf8444', '#a35a2a', '#fff4e0', '#33211c', '#e09c5a')
    b = 1.08 if stag else 1.0
    g.kette('Body', [(0, 2.56, -1.10, .48), (0, 2.50, -.55, .50), (0, 2.42, .05, .52 * b), (0, 2.42, .60, .56 * b)], O, sx=.86); g.ei('Body', (0, 2.33, .86), (.40 * b, .50 * b, .34), O, (-18, 0, 0)); g.ei('Body', (0, 2.62, -1.22), (.40, .42, .32), O)
    g.kette(['Neck', 'Neck', 'Head'], [(0, 2.58, .84, .43 * b), (0, 3.02, 1.17, .315 * b), (0, 3.42, 1.44, .262 * b), (0, 3.56, 1.56, .255)], O, sx=.86, k=.12)
    if stag:
        for i, (y, z, l) in enumerate(((3.02, 1.42, .30), (2.80, 1.32, .34), (2.60, 1.24, .36), (2.42, 1.20, .30))):
            for x in (-.13, 0, .13): g.kette('Neck', [(x, y, z - abs(x) * .5, .13), (x * 1.2, y - l, z - abs(x) * .4 - .02, .012)], '#b87a4c', k=.10)   # Halsmähne
    g.ei('Head', (0, 3.62, 1.70), (.285, .275, .36), O, (10, 0, 0), .08); g.ei('Head', (0, 3.76, 1.72), (.19, .13, .26), H, (14, 0, 0), .06); g.kette('Head', [(0, 3.56, 1.94, .205), (0, 3.44, 2.26, .150), (0, 3.385, 2.42, .135)], O, sx=1.0, sy=.92, k=.08); g.kette('Jaw', [(0, 3.33, 1.86, .120), (0, 3.275, 2.18, .090), (0, 3.262, 2.36, .078)], W, k=.04)
    for s, L in LR:
        E = f'Ear{s}'; tip = V3(s * .62, 4.02, 1.18) if stag else V3(s * .72, 4.24, 1.22); a = V3(s * .235, 3.77, 1.46); m = a * .45 + tip * .55 + V3(0, .02, .04); se = norm(np.cross(tip - a, [0, 0, 1])); g.kette(E, [(*a, .085), (*(a * .75 + tip * .25), .150), (*m, .135), (*tip, .010)], [O, O, K], sy=.42, seite=se, k=.05); f = V3(0, -.01, .085); g.kette(E, [(*(a * .82 + tip * .18 + f), .060), (*(m + f), .092), (*(tip * .85 + a * .15 + f * .75), .008)], W, sy=.55, seite=se, k=.02, op=1)
        x = s * .30; H_, KH, FH = f'Hind{L}', f'KneeHind{L}', f'FootHind{L}'; g.ei(H_, (x * .92, 2.33, -.98), (.25, .55, .42), O, (16, 0, 0), .12); g.kette(H_, [(s * .31, 2.02, -.80, .28), (s * .336, 1.42, -.555, .135)], O); g.kette(KH, [(s * .336, 1.36, -.55, .125), (s * .336, 1.10, -.76, .088), (s * .336, .78, -.985, .072), (s * .336, .42, -1.19, .064)], [O, H, H]); g.kette(FH, [(s * .336, .40, -1.205, .070), (s * .336, .20, -1.14, .058), (s * .336, .13, -1.11, .070)], K, k=.03)
        F, KF, FF = f'Fore{L}', f'KneeFore{L}', f'FootFore{L}'; g.ei(F, (x * .94, 2.28, .74), (.21, .48, .33), O, (-12, 0, 0), .12); g.kette(F, [(s * .31, 1.95, .70, .185), (s * .336, 1.40, .555, .105)], O); g.kette(KF, [(s * .336, 1.35, .54, .100), (s * .336, 1.0, .66, .068), (s * .336, .42, .89, .060)], [O, H]); g.kette(FF, [(s * .336, .40, .90, .068), (s * .336, .20, .955, .058), (s * .336, .13, .98, .070)], K, k=.03)
        for fb, z in ((FH, -1.10), (FF, .99)):
            for dx in (-.045, .045): m_ = dreh([(.0, .165), (.040, .160), (.052, .10), (.066, .0), (0, 0)], 10 / S.q, 'rinde', '#4a342c', hart=40).s_(.92, 1, 1.75).r(-14, 0, 0); w.teil(m_.t(s * .336 + dx, 0, z + .03), fb)
    g.kette(['Tail0', 'Tail1'], [(0, 2.80, -1.38, .110), (0, 2.66, -1.62, .135), (0, 2.38, -1.80, .015)], [D, D], sx=1.15, k=.05); g.kette('Tail1', [(0, 2.62, -1.70, .090), (0, 2.34, -1.86, .012)], W, k=.03)
    def malen(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 3.0, 9, 3); nk = np.abs(x); C = misch(C, D, .72 * maske(N[:, 1] + .25 * n, .55, .98) * maske(y, 2.3, 2.6) * maske(z, 1.4, .9)); C = misch(C, D, .5 * maske(nk + .02 * n, .11, .03) * maske(z, 1.6, 1.85) * maske(N[:, 1], .1, .5)); C = misch(C, W, .85 * maske(-N[:, 1] + .22 * n, .35, .85) * maske(y, 2.25, 2.05) * maske(y, 1.7, 1.85) * maske(nk, .36, .25))
        C = misch(C, W, .9 * maske(z + .06 * n, -1.28, -1.42) * maske(y, 2.95, 2.70) * maske(y, 2.1, 2.3) * maske(nk, .34, .20)); C = misch(C, W, .85 * maske(N[:, 2], .30, .75) * maske(y + .05 * n, 3.30, 3.18) * maske(y, 2.86, 2.98) * maske(z, 1.1, 1.25)); C = misch(C, W, .85 * maske(y + .03 * n, 3.42, 3.36) * maske(z, 1.9, 2.05))
        C = misch(C, '#231614', maske(z, 2.36, 2.44) * maske(y, 3.345, 3.375)); C = misch(C, '#6a3a30', .8 * maske(np.abs(y - 3.325 + (z - 2.1) * .14), .022, .008) * maske(z, 2.0, 2.1)); C = misch(C, K, .8 * maske(z, 1.75, 1.6) * maske(y, 3.92, 4.15) * maske(-N[:, 2], .1, .4))
        for s in (1, -1): d = np.linalg.norm((P - [s * .262, 3.655, 1.83]) * [.9, 1.3, .9], axis=1); C = misch(C, W, .65 * maske(d, .235, .18)); C = misch(C, K, maske(d, .175, .135)); C = misch(C, '#f0c0a0', .55 * maske(np.linalg.norm((P - [s * .48, 3.98, 1.36]) * [.8, 1, 1.5], axis=1), .20, .06) * maske(N[:, 2], .1, .5))
        if not stag:
            q = S3.zellen(P * [1.0, 1.0, .85] + [.13, 0, 0], 4.6, 3); m = maske(q[:, 0], .30, .22) * maske(nk, .17, .24) * maske(y, 2.38, 2.48) * maske(z, .72, .55) * maske(z, -1.38, -1.25); C = misch(C, W, .95 * m)
        return C
    g.malen.append(malen); w.teil(kugelteil((0, 3.395, 2.535), (.092, .072, .060), '#1d1414', 12), 'Head')
    for s in (1, -1):
        w.lid(g, f'Eye{s}', (s * .240, 3.640, 1.835), .120, (s * .80, .05, .58), D, .62, 6); w.auge(f'Eye{s}', (s * .240, 3.640, 1.835), .120, (s * .80, .05, .58), '#7a4420', gross=1.25, pup=.78, schlitz=1.2, platt=.85); w.teil(kugelteil((s * .045, 3.415, 2.588), (.018, .014, .010), '#050303', 6), 'Head')
        for i in range(3): p = V3(s * (.262 + .006 * i), 3.752 - .004 * i, 1.79 - .055 * i); w.teil(dorn(p, p + V3(s * .085, .040, .02 - .02 * i), .012, '#1c1210', '#1c1210', (0, .15, 0), 3, 2, 'weiss'), f'Eye{s}')   # Wimpern
    if stag:
        geweih(w)
    w.fokus((0, 3.6, 1.95), .85, 1.75); tier_leben(w); return mimik.mimik(w, kiefer=0, lider=mimik.lider(w, D, auf=44))


def geweih(w):
    def ast(P, r0, r1, n=9, seg=5): A = spline(P, seg); w.teil(rohr(A, lambda t: r0 * (1 - t) + r1 * t, n / S.q, 'rinde', '#ffffff', skal=.6, streu=.03).verlauf('#8a5a34', '#e8c894') if False else hornfarbe(rohr(A, lambda t: r0 * (1 - t) + r1 * t, n / S.q, 'rinde', '#ffffff', skal=.6, streu=.03)), 'Head')
    for s in (1, -1):
        q = lambda *L: [(s * x, y, z) for x, y, z in L]; ast(q((.15, 3.86, 1.60), (.22, 4.06, 1.50), (.50, 4.38, 1.28), (.86, 4.66, 1.12), (1.14, 4.98, 1.12), (1.28, 5.32, 1.22), (1.32, 5.52, 1.30)), .082, .012, 10, 4)
        for L, r in ((((.24, 4.10, 1.48), (.27, 4.26, 1.66), (.30, 4.50, 1.86), (.30, 4.72, 1.92)), .050), (((.52, 4.40, 1.27), (.56, 4.58, 1.40), (.60, 4.84, 1.50), (.58, 5.02, 1.52)), .046), (((.86, 4.67, 1.12), (.80, 4.86, 1.06), (.76, 5.10, .98), (.78, 5.26, .94)), .044), (((1.04, 4.86, 1.11), (1.24, 4.98, 1.02), (1.42, 5.16, .96), (1.50, 5.30, .96)), .038)): ast(q(*L), r, .007, 7, 3)
        w.teil(reif((s * .205, 4.03, 1.515), (s * .35, 1, -.40), .080, .075, .022, '#f0bc4a', 14), 'Head'); a, b = stein((s * .215, 4.06, 1.60), (s * .15, .30, 1), (0, 1, 0), .036, .062, .026, '#8ff4ff', '#e8b04a'); w.teil(a, 'Head', glut='#48dff0'); w.teil(b, 'Head')
        for i, (x, y, z, dx, dy) in enumerate(((.60, 4.46, 1.20, .5, -.6), (.95, 4.76, 1.09, .3, -.8), (.36, 4.24, 1.36, .2, -.9))): w.teil(blatt3((s * x, y - .05, z), (s * dx, dy, .25), (s * .3, .2, 1), .20 - .02 * i, .105, '#2f7a34', '#a8d850', 'oval', 4, .15, .15), 'Head')
    a, b = stein((0, 3.905, 1.865), (0, .72, .69), (0, .69, -.72), .050, .085, .030, '#ffd76a', '#e8b04a'); w.teil(a, 'Head'); w.teil(b, 'Head')
    for i in range(-2, 3):
        if i: w.teil(kugelteil((i * .062, 3.915 - .010 * abs(i), 1.80 - .012 * abs(i)), .022, '#f0bc4a', 8, 'metall'), 'Head')


def hornfarbe(m):
    t = maske(m.P[:, 1], 4.0, 5.35); m.C = m.C * (lin('#a8764a') * (1 - t[:, None]) + lin('#fff0d0') * t[:, None]); return m


@wesen('stag', 'Hirsch', 'Tier')
def stag(): return hirsch('stag', 'Hirsch', True)


@wesen('deer', 'Reh', 'Tier')
def deer(): return hirsch('deer', 'Reh', False)


@wesen('frog', 'Laubfrosch', 'Tier')
def frosch():
    w = Wesen('frog', 'Laubfrosch', f'{ALT}/frog.json', 1.9, (6500, 2200), 1024, 3, 0.030, 'Pelt'); g = w.g('leib', 'haut', amp=1.3); G, D, L, W, O = '#4fb03a', '#23702e', '#a9d846', '#fbf0cc', '#f7a02c'
    g.ei('Body', (0, .66, -.42), (.52, .40, .78), G, (-10, 0, 0)); g.ei('Body', (0, .47, -.30), (.46, .30, .72), W, None, .10); g.ei('Head', (0, .86, .62), (.62, .33, .72), G, (4, 0, 0), .10); g.ei('Throat', (0, .565, .72), (.56, .235, .62), W, None, .035); g.ei('Head', (0, .80, 1.02), (.50, .20, .42), G, None, .06)
    for s in (1, -1):
        g.ei(f'Eye{s}', (s * .47, 1.18, 1.02), (.300, .300, .320), G, None, .07); lg, fl, fo = f'Leg{s}', f'FoldLeg{s}', f'FootLeg{s}'
        g.ei(lg, (s * .44, .66, -.86), (.27, .27, .32), G); g.kette(lg, [(s * .52, .62, -.80, .235), (s * .74, .60, -.42, .235), (s * .92, .50, -.14, .165)], G); g.kette(fl, [(s * .945, .47, -.13, .155), (s * 1.02, .32, -.58, .150), (s * 1.06, .16, -1.06, .090)], [D, L]); g.ei(fo, (s * 1.065, .115, -1.09), (.105, .085, .12), L, None, .04)
        ar, fa, ha = f'Arm{s}', f'FoldArm{s}', f'FootArm{s}'; g.kette(ar, [(s * .44, .60, .44, .185), (s * .77, .37, .345, .135)], G); g.kette(fa, [(s * .785, .345, .345, .130), (s * .83, .24, .62, .120), (s * .865, .12, .91, .078)], L); g.ei(ha, (s * .868, .095, .945), (.095, .070, .10), L, None, .04)
        for kn, c, zehen in ((ha, V3(s * .868, .085, .95), ((-.62, .34), (-.16, .46), (.26, .46), (.72, .34))), (fo, V3(s * 1.066, .09, -1.07), ((-.40, .40), (.02, .56), (.36, .62), (.72, .50), (1.25, .34)))):
            for a, l in zehen: a = a * s; d = V3(np.sin(a), 0, np.cos(a)); e = c + d * l; g.kette(kn, [(*c, .050), (*(c + d * l * .55 + V3(0, .035, 0)), .036), (*(e * [1, 0, 1] + V3(0, .045, 0)), .034)], O, k=.018); g.ei(kn, e * [1, 0, 1] + V3(0, .040, 0) + d * .02, (.072, .040, .072), O, None, .018)
    def malen(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 3.4, 9, 3); nk = np.abs(x); q = S3.zellen(P, 3.6, 5); C = misch(C, D, .75 * maske(q[:, 0] + .10 * n, .34, .24) * maske(N[:, 1], .0, .4) * maske(nk, .13, .20) * maske(y, .40, .55)); C = misch(C, L, .85 * maske(nk + .02 * n, .105, .055) * maske(N[:, 1], .2, .5) * maske(y, .6, .75)); C = misch(C, D, .55 * maske(np.abs(y - .74 + .10 * maske(z, .4, 1.2)), .10, .02) * maske(nk, .30, .42) * maske(np.abs(z), .95, .6) * maske(y, .5, .6))
        C = misch(C, '#4a2a1c', .92 * maske(np.abs(y - (.722 - .085 * np.clip((1.25 - z) / 1.0, 0, 1) + .05 * maske(nk, .38, .60))), .024, .010) * maske(z, .42, .62)); C = misch(C, '#f0b09a', .35 * maske(np.linalg.norm((P - [0, .52, 1.25]) * [.8, 1.2, 1], axis=1), .45, .1) * maske(y, .70, .64))
        for s in (1, -1): d = np.linalg.norm(P - [s * .52, 1.20, 1.16], axis=1); C = misch(C, O, maske(d, .30, .265) * maske(P[:, 2] + (P[:, 0] * s - .47) * .6, 1.06, 1.14)); C = misch(C, '#2a1a16', maske(np.linalg.norm(P - [s * .105, .885, 1.42], axis=1), .034, .020))
        return C
    g.malen.append(malen)
    def glanz(P, g, _o=None):
        z = S3.zellen(P, 7.5, 9); n = S3.nz(P, 11, 3, 3); v = np.clip(1 - z[:, 0] * 3.2, 0, 1) * (z[:, 2] > .1); return .010 * v * np.clip((P[:, 1] - .5) * 3, 0, 1) + .0035 * n, (.95 + .10 * v + .07 * n)[:, None]
    g.fein = glanz
    for s in (1, -1): b = (s * .50, .12, .86); w.lid(g, f'Eye{s}', (s * .515, 1.215, 1.135), .235, b, G, .80, 0, k=.008); w.auge(f'Eye{s}', (s * .515, 1.215, 1.135), .235, b, '#ffb42e', '#0c0808', gross=1.18, pup=.50, schlitz=1.75, platt=.92)
    w.dehn('Idle', 'Throat', lambda p: (1 + .05 * np.sin(p * TAU * 9), 1 + .16 * np.sin(p * TAU * 9), 1 + .04 * np.sin(p * TAU * 9))); w.fokus((0, 1.0, 1.0), .75, 1.35); tier_leben(w); return mimik.mimik(w, kiefer=0, lider=mimik.lider(w, '#4a9a34', auf=46))

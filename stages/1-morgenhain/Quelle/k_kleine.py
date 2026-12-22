"""Kleine Kulissentiere: Marienkäfer, Blaufalter, Himmelsschwalbe, Glühkäfer. Gebaut in handlicher Größe, gespeichert in Zentimetern."""
import os, numpy as np
import sdfn as S3
from wesen import Wesen, V3
from wteile import *
from wteile import _gitter
ALT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'alt'); SW = '#17161e'


def rampe(stops, t): x = [a for a, _ in stops]; c = np.array([lin(b) for _, b in stops]); return np.stack([np.interp(t, x, c[:, k]) for k in range(3)], 1)


def fluegel(wurzel, punkte, s, y=0.0, dick=.012, nu=6, nv=26, woelb=.05, c='#ffffff', stoff='weiss'):
    """Flügelfläche: Umriss als (x, z) um die Wurzel, geschlossen und dünn. s = Seite."""
    R = np.asarray(punkte, float) - wurzel; a = np.unwrap(np.arctan2(R[:, 1], R[:, 0])); l = np.linalg.norm(R, axis=1); o = np.argsort(a); a, l = a[o], l[o]; from scipy.interpolate import PchipInterpolator as Pc; f = Pc(a, l)
    def fn(u, v): w = a[0] + (a[-1] - a[0]) * v; r_ = f(w) * (.02 + .98 * u); return np.stack([s * (wurzel[0] + np.cos(w) * r_), y + woelb * np.sin(np.pi * u * .8) * l.max(), wurzel[1] + np.sin(w) * r_], -1)
    m = flaeche(fn, nu / S.q, nv / S.q, stoff, c, dick=dick, streu=0, u0=.1); fn_ = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); um = (fn_ * m.N[m.F[:, 0]]).sum(1) < 0; m.F[um] = m.F[um][:, ::-1]; return m, (a, l, f)


@wesen('ladybug', 'Marienkäfer', 'Kleintier')
def kaefer():
    w = Wesen('ladybug', 'Marienkäfer', f'{ALT}/ladybug.json', 1.3, (4200, 1300), 512, 4, .014, 'Pelt', 30); g = w.g('leib', 'glatt'); b = w.g('beine', 'glatt', anteil=.8)
    g.ei('Body', (0, .54, -.12), (.625, .50, .665), '#e02222'); g.quader('Body', (0, .02, 0), (1, .27, 1), .02, SW, None, .06, 1); g.ei('Body', (0, .36, -.08), (.53, .17, .58), SW, None, .03); g.ei('Head', (0, .52, .46), (.40, .28, .24), SW, None, .03); g.ei('Head', (0, .47, .68), (.25, .19, .19), SW, None, .06)
    for s in (1, -1):
        for i, z in enumerate((-.387, 0, .387)): kn = f'Leg{i}{s}'; e = V3(s * .90, .03, z * 1.42); m = V3(s * .70, .30, z * 1.28); b.kette(kn, [(s * .38, .36, z, .085), (*m, .062), (*(e + V3(-s * .02, .03, 0)), .036), (*(e + V3(s * .055, .0, z * .06)), .034)], SW, k=.03); b.ei(kn, m, (.070, .066, .070), SW, k=.02)
        A = f'Antenna{s}'; b.kette(A, [(s * .12, .60, .76, .028), (s * .21, .80, .94, .024), (s * .34, .90, 1.05, .026)], SW, k=.01); b.ei(A, (s * .37, .915, 1.075), (.060, .055, .060), SW, k=.02); w.auge(f'Eye{s}', (s * .185, .535, .800), .082, (s * .55, .15, .82), '#3a2a3a', '#050507', '#f8f0e8', gross=1.15, pup=.75, platt=.9)
    def malen(P, C, N, g):
        x, y, z = P.T; q = np.abs(x); m = maske(z, .33, .31) * maske(y, .33, .35); C = misch(C, SW, 1 - m); C = misch(C, '#ff6a50', .5 * m * maske(N[:, 1], .5, 1)); C = misch(C, SW, m * maske(q, .024, .014))
        for a, c, r_ in ((.21, .20, .115), (.42, -.10, .125), (.20, -.38, .125), (.50, .20, .075), (.42, -.50, .085), (.0, .31, .10)): C = misch(C, SW, m * maske(np.linalg.norm(np.c_[q - a, z - c], axis=1), r_, r_ - .02))
        d = np.linalg.norm((np.c_[q, y, z] - [.27, .60, .56]) * [1, 1, 1], axis=1); return misch(C, '#fff8ec', maske(d, .135, .115))
    g.malen.append(malen); g.fein = lambda P, g: (-.010 * maske(np.abs(P[:, 0]), .030, .008) * maske(P[:, 2], .33, .30), np.ones((len(P), 1))); w.fokus((0, .55, .75), .30, 1.3); return w


BLAU = [(0, '#0e4fb8'), (.30, '#1f8fe0'), (.62, '#5fd8ec'), (.85, '#6a78e8'), (1, '#3a3cb0')]


@wesen('blue_wing', 'Blaufalter', 'Kleintier')
def falter():
    w = Wesen('blue_wing', 'Blaufalter', f'{ALT}/blue_wing.json', 1.3, (4200, 1300), 512, 4, .014, 'Pelt', 15); g = w.g('leib', 'fell', amp=.8); DB = '#10143a'
    g.kette('Body', [(0, .087, .10, .060), (0, .095, .0, .066), (0, .090, -.14, .050), (0, .085, -.42, .016)], DB, k=.02); g.ei('Head', (0, .100, .175), (.066, .060, .062), DB, k=.02); g.malen.append(lambda P, C, N, g: misch(C, '#4fc8e8', .8 * maske(np.sin(P[:, 2] * 62), .3, .7) * maske(P[:, 2], -.08, -.11)))
    for s in (1, -1):
        w.auge(f'Eye{s}', (s * .056, .108, .198), .032, (s * .8, .2, .5), '#e8862a', gross=1.7, pup=.55, licht=True); A = f'Feeler{s}'; w.teil(rohr(spline([(s * .035, .140, .215), (s * .075, .215, .33), (s * .160, .270, .43)], 4), .0065, 5, 'weiss', DB), A); w.teil(kugelteil((s * .165, .272, .435), .017, '#5fd8ec', 7), A)
        for kn, wz, pts, yy, ar in ((f'Wing{s}', (.045, .03), [(.10, -.07), (.45, -.13), (.80, -.02), (1.0, .20), (1.02, .44), (.965, .665), (.72, .62), (.42, .455), (.14, .21)], .100, 0), (f'Tip{s}', (.045, -.02), [(.055, -.20), (.13, -.40), (.27, -.515), (.48, -.545), (.68, -.44), (.755, -.25), (.67, -.06), (.40, .0)], .086, 1)):
            m, (a, l, f) = fluegel(np.array(wz), pts, s, yy, .011, 7, 13, .035)
            def mal(P, N, C, wz=wz, a=a, f=f, ar=ar, s=s):
                x, z = P[:, 0] * s - wz[0], P[:, 2] - wz[1]; r_ = np.hypot(x, z); v = np.arctan2(z, x); v = np.where(v < a[0] - .4, v + TAU, v); v = np.where(v > a[-1] + .4, v - TAU, v); vv = np.clip(v, a[0], a[-1]); t = r_ / f(vv); n = S3.nz(P, 9, 3, 2); C = rampe([(q, c) for q, c in BLAU], np.clip(t + .06 * n + .10 * np.sin(vv * 9), 0, 1)) if not ar else rampe([(0, '#1450b0'), (.5, '#2f9be6'), (.85, '#58d0ea'), (1, '#4a50c8')], np.clip(t + .06 * n, 0, 1))
                ad = np.abs(np.sin((vv - a[0]) / (a[-1] - a[0]) * np.pi * 7)); C = misch(C, '#0d1c58', .75 * maske(ad, .16 / np.maximum(t, .25), .05) * maske(t, .12, .3)); d = np.minimum((1 - t) * f(vv), np.minimum(vv - a[0], a[-1] - vv) * r_); C = misch(C, DB, maske(d + .008 * n, .066, .050)); k = np.round((vv - a[0]) / (a[-1] - a[0]) * 7 - .5); kv = a[0] + (k + .5) / 7 * (a[-1] - a[0]); dd = np.hypot((vv - kv) * r_, r_ - f(kv) + .034); C = misch(C, '#f4f8ff', maske(dd, .020, .012))
                if ar: e = np.hypot(x - .43, z + .27); C = misch(C, '#fff4dc', maske(e, .150, .140)); C = misch(C, DB, maske(e, .118, .108)); C = misch(C, '#a8f4ff', maske(e, .062, .050)); C = misch(C, '#ffffff', maske(np.hypot(x - .45, z + .29), .022, .012))
                else: e = np.hypot((x - .50) * .8, z - .20); C = misch(C, DB, maske(e, .052, .038))
                return C * np.where(N[:, 1:2] < 0, .72, 1.0)
            w.teil(m, kn, mal, rund=False)
        for i, z in enumerate((.09, .03, -.03)): w.teil(rohr(spline([(s * .035, .075, z), (s * .11, .045, z + .02 * (1 - i)), (s * .135, .004, z + .05 * (1 - i))], 3), .006, 4, 'weiss', DB), 'Body')
    return w


@wesen('sky_swallow', 'Himmelsschwalbe', 'Kleintier')
def schwalbe():
    w = Wesen('sky_swallow', 'Himmelsschwalbe', f'{ALT}/sky_swallow.json', 1.1, (4600, 1400), 512, 4, .016, 'Pelt', 4); g = w.g('leib', 'federn'); B, H, W = '#1c2f78', '#2f62c8', '#f8f0e0'
    g.kette(['Tail', 'Body', 'Body', 'Head'], [(0, .100, -.30, .028), (0, .098, -.18, .058), (0, .108, .0, .092), (0, .135, .12, .080), (0, .170, .215, .064)], B, k=.03); g.ei('Head', (0, .178, .222), (.066, .060, .072), B, k=.02); g.kette('Head', [(0, .165, .270, .030), (0, .158, .315, .012)], '#2a2024', k=.01); w.teil(dorn((0, .164, .285), (0, .150, .362), .020, '#3a2a20', '#1a1412', (0, .03, 0), 7, 3, 'weiss'), 'Head')
    def malen(P, C, N, g):
        x, y, z = P.T; q = np.abs(x); n = S3.nz(P, 9, 5, 2); C = misch(C, H, .6 * maske(N[:, 1] + .3 * n, .3, .9)); u = maske(-N[:, 1] + .15 * n, .02, .28); C = misch(C, W, u * maske(z, .19, .14)); C = misch(C, '#d85a24', maske(z, .15, .185) * maske(y + .01 * n, .172, .158)); C = misch(C, '#101634', maske(np.abs(z - .150 - .1 * (y - .1)), .022, .012) * maske(y, .15, .13)); C = misch(C, W, .9 * maske(np.hypot(y - .205 - .1 * (z - .22), (z - .205) * .35), .012, .006) * maske(q, .03, .04)); return C
    g.malen.append(malen); f = lambda i, n: i / max(1, n - 1)
    for s in (1, -1):
        w.auge(f'Eye{s}', (s * .052, .184, .246), .0165, (s, .1, .35), '#2a1a14', gross=1.6, pup=.8); W1, T1 = f'Wing{s}', f'Tip{s}'; g.kette([W1, W1, T1], [(s * .055, .122, .060, .034), (s * .20, .134, .085, .026), (s * .36, .118, .070, .018), (s * .62, .100, -.010, .006)], B, sy=.6, seite=(0, 0, 1), k=.02)
        for lage, (n, c0, c1, dy) in enumerate(((9, B, '#0f1a4c', 0), (8, '#2a55b8', '#4aa8e0', .011))):   # Schwungfedern, Deckfedern
            for i in range(n):
                t = f(i, n); k = .40 if lage == 0 else .55; x = .075 + (.50 if lage == 0 else .40) * t; z = .062 + .02 * np.sin(t * np.pi) - .055 * max(0, t - .55) / .45; a = np.radians(8 + 58 * t ** 1.6); l = (.20 + .17 * t ** 1.3) * (1 if lage == 0 else k); d = V3(s * np.sin(a), -.05 * t, -np.cos(a)); w.teil(blatt3((s * x, .126 - .02 * t + dy, z), d, (0, 1, 0), l, .100 if lage == 0 else .085, c0 if i % 2 or lage else '#24408c', c1, 'keil' if t < .35 else 'lanze', 4, .06, .05, .012, 'blatt', .08), W1 if x < .36 else T1)
        w.teil(blatt3((s * .10, .140, .055), (s * .3, .02, -1), (0, 1, 0), .11, .040, W, '#ffffff', 'keil', 3, .05, .03, .015), W1)
        for i, (a, l) in enumerate(((22, .36), (13, .24), (5, .19))): a = np.radians(a); w.teil(blatt3((s * .012 * (i + 1), .100 + .004 * i, -.28), (s * np.sin(a), .01, -np.cos(a)), (0, 1, 0), l, .085, B, '#0f1a4c' if i == 0 else H, 'lanze', 5, .05, .02, .010), 'Tail')
        w.teil(rohr([(s * .03, .03, -.02), (s * .035, .012, -.05)], .006, 4, 'weiss', '#3a2a24'), 'Body')
    return w


@wesen('glowfly', 'Glühkäfer', 'Kleintier')
def gluehkaefer():
    w = Wesen('glowfly', 'Glühkäfer', f'{ALT}/glowfly.json', 1.2, (4200, 1300), 512, 4, .014, 'Pelt', 25); g = w.g('leib', 'chitin', amp=.6); DB, GT = '#1a1830', '#1f8a78'
    g.kette('Body', [(0, .190, .12, .105), (0, .195, -.06, .120), (0, .200, -.24, .115)], DB, k=.03); g.ei('Body', (0, .205, -.42), (.150, .145, .215), '#f4ffa0', None, .02); g.ei('Head', (0, .200, .245), (.100, .085, .085), DB, None, .015); g.ei('Head', (0, .235, .165), (.125, .075, .075), '#c8602a', None, .02)
    def malen(P, C, N, g): z = P[:, 2]; r_ = np.sin(z * 62); m = maske(z, -.27, -.30); C = misch(C, '#b8e04a', m * .6 * maske(r_, .3, .9)); return misch(C, '#fffff0', .6 * m * maske(-z, .45, .60))
    g.malen.append(malen); g.glut = lambda P, C, N, g: lin('#d8f860') * (maske(P[:, 2], -.25, -.33) * (.75 + .25 * np.sin(P[:, 2] * 62)))[:, None]
    for s in (1, -1):
        w.auge(f'Eye{s}', (s * .080, .215, .290), .042, (s * .8, .1, .6), '#ffb03a', gross=1.8, pup=.5); A = f'Feeler{s}'; w.teil(rohr(spline([(s * .055, .255, .285), (s * .11, .34, .44), (s * .30, .40, .56)], 4), .011, 5, 'weiss', DB), A); w.teil(kugelteil((s * .315, .405, .570), .032, '#ffe88a', 8), A, glut='#6a5a20')
        def deck(u, v): x = v; b = .155 * np.sin(np.pi * np.clip(.10 + .88 * u, 0, 1)) ** .55; return np.stack([s * (.012 + b * x), .335 - .10 * x ** 2.2 - .05 * (u - .35) ** 2 * 2, .185 - .52 * u], -1)
        m = flaeche(deck, 7 / S.q, 4 / S.q, 'weiss', GT, dick=.022, streu=0, u0=.1); fn = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); um = (fn * m.N[m.F[:, 0]]).sum(1) < 0; m.F[um] = m.F[um][:, ::-1]; w.teil(m, f'Tip{s}', lambda P, N, C, s=s: misch(misch(lin('#1f8a78') * np.ones((len(P), 1)), '#6fe0b8', .7 * maske(np.sin(P[:, 0] * s * 120), .5, 1) * maske(N[:, 1], .1, .5)), '#0e4a44', .7 * maske(P[:, 2], -.15, -.33)), rund=False)
        h, (a, l, f_) = fluegel(np.array((.11, .09)), [(.16, .14), (.45, .16), (.80, .06), (1.02, -.16), (.96, -.26), (.66, -.26), (.30, -.10), (.14, .0)], s, .262, .009, 6, 9, .04)
        def haut(P, N, C, s=s, a=a, f_=f_): x, z = P[:, 0] * s - .11, P[:, 2] - .09; r_ = np.hypot(x, z); v = np.clip(np.arctan2(z, x), a[0], a[-1]); t = r_ / f_(v); C = rampe([(0, '#7fe0c0'), (.5, '#bff4e0'), (1, '#f0fffa')], np.clip(t, 0, 1)); ad = np.abs(np.sin((v - a[0]) / (a[-1] - a[0]) * np.pi * 5)); C = misch(C, '#3a9a8a', .7 * maske(ad, .14 / np.maximum(t, .25), .04)); return misch(C, '#3a9a8a', .7 * maske((1 - t) * f_(v), .022, .012))
        w.teil(h, f'Wing{s}', haut, lambda P, N, C: C * .10, rund=False)
        for i, z in enumerate((.12, .0, -.12)): w.teil(rohr(spline([(s * .07, .13, z), (s * .22, .12, z + .06 * (1 - i)), (s * .28, .01, z + .12 * (1 - i))], 3), lambda t: .016 - .009 * t, 5, 'weiss', DB), 'Body')
    w.dehn('Idle', 'Body', lambda p: (1, 1 + .02 * np.sin(p * TAU * 2), 1)); return w

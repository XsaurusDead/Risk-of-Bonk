"""Tiere des Höllenschlunds: Feuerfalter, Glutmolch, Schlackenkrabbe, Aschemilan. Gebaut in handlicher Größe, gespeichert in der alten (mal = Vergrößerung)."""
import os, numpy as np
from scipy.interpolate import PchipInterpolator as Pc
import sdfn as S3
from wesen import Wesen, V3
from wteile import *
from bewegung import bein, gelenk, ik, tritt, posen, sin, cos
from k_auge import ALT, SW, AU, AUH, AUD, farblauf, glocke, heiss, schweissen
OB = '#1c1722'


def leer(w, name, T, fps=60):
    n = int(round(T * fps)) + 1; w.clips[name] = dict(t=np.linspace(0, T, n), rot={}, pos={}, scl={}); return np.linspace(0, 1, n)


def fluegel(wurzel, punkte, s, y=0.0, dick=.012, nu=6, nv=26, woelb=.05, zack=0.0, zn=7, c='#ffffff'):
    """Flügelfläche: Umriss als (x, z) um die Wurzel, geschlossen und dünn, Saum in zn Bögen gezackt. s = Seite."""
    R = np.asarray(punkte, float) - wurzel; a = np.unwrap(np.arctan2(R[:, 1], R[:, 0])); l = np.linalg.norm(R, axis=1); o = np.argsort(a); a, l = a[o], l[o]; f0 = Pc(a, l); f = lambda w: f0(w) * (1 - zack * np.abs(np.cos(np.pi * zn * (w - a[0]) / (a[-1] - a[0]))) ** 3 * np.clip((w - a[0]) * (a[-1] - w) * 14, 0, 1))
    def fn(u, v): w = a[0] + (a[-1] - a[0]) * v; r_ = f(w) * (.02 + .98 * u); return np.stack([s * (wurzel[0] + np.cos(w) * r_), y + woelb * np.sin(np.pi * u * .8) * l.max(), wurzel[1] + np.sin(w) * r_], -1)
    m = flaeche(fn, nu / S.q, nv / S.q, 'weiss', c, dick=dick, streu=0, u0=.1); q = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); um = (q * m.N[m.F[:, 0]]).sum(1) < 0; m.F[um] = m.F[um][:, ::-1]; return m, (a, l, f)


# ------------------------------------------------------------------ Feuerfalter
@wesen('fire_wing', 'Feuerfalter', 'Kleintier')
def feuerfalter():
    w = Wesen('fire_wing', 'Feuerfalter', f'{ALT}/fire_wing.json', 1.3, (4600, 1400), 512, 3, .014, 'Pelt', 11); w.clips = {}; g = w.g('leib', 'fell', amp=.9); w.knochen('Leib', 'Body', (0, .085, -.06))
    g.kette(['Body', 'Body', 'Leib', 'Leib', 'Leib'], [(0, .095, .13, .058), (0, .102, .02, .072), (0, .092, -.12, .050), (0, .088, -.26, .046), (0, .082, -.40, .030), (0, .078, -.50, .010)], OB, k=.02); g.ei('Head', (0, .108, .205), (.066, .060, .060), OB, k=.02); g.kette('Head', [(0, .085, .245, .012), (0, .060, .285, .010), (0, .045, .262, .007)], '#6a1a14', k=.008)
    g.malen.append(lambda P, C, N, g: misch(misch(C, '#e8551c', .9 * maske(sin(P[:, 2] * 66), .35, .75) * maske(P[:, 2], -.08, -.11)), '#c8381c', .6 * maske(N[:, 1] + .3 * S3.nz(P, 20, 3, 2), .5, 1) * maske(P[:, 2], -.08, -.04))); g.glut = lambda P, C, N, g: C * (.9 * maske(sin(P[:, 2] * 66), .35, .75) * maske(P[:, 2], -.08, -.11))[:, None]
    for s in (1, -1):
        w.auge(f'Eye{s}', (s * .056, .118, .222), .032, (s * .8, .2, .5), '#ff9a2c', '#3a0a06', gross=1.7, pup=.55, glut='#a84a10'); A = f'Feeler{s}'; w.teil(rohr(spline([(s * .035, .145, .235), (s * .085, .232, .37), (s * .185, .281, .49)], 4), lambda t: .0075 - .002 * t, 5, 'weiss', OB), A); w.teil(kugelteil((s * .190, .283, .497), (.016, .014, .022), '#ffd060', 7), A, glut='#ff9a30')
        for k in range(5): t = .35 + .15 * k; p = V3(s * (.035 + .15 * t), .145 + .134 * t ** .7, .235 + .255 * t); w.teil(dorn(p, p + V3(s * .045, .010, -.012), .0045, OB, '#8a2a18', (0, 0, 0), 3, 1), A)
        for kn, wz, pts, yy, ar, zn in ((f'Wing{s}', (.040, .04), [(.10, -.09), (.42, -.20), (.70, -.16), (.88, -.02), (.99, .22), (1.035, .50), (1.00, .76), (.78, .70), (.46, .50), (.14, .23)], .108, 0, 7), (f'Tip{s}', (.040, -.02), [(.050, -.22), (.12, -.44), (.215, -.62), (.330, -.90), (.420, -.64), (.58, -.56), (.735, -.38), (.70, -.14), (.42, .0)], .092, 1, 6)):
            m, (a, l, f) = fluegel(np.array(wz), pts, s, yy, .011, 7, 15, .035, .075, zn)
            def feld(P, wz=wz, a=a, f=f, s=s): x, z = P[:, 0] * s - wz[0], P[:, 2] - wz[1]; r_ = np.hypot(x, z); v = np.arctan2(z, x); v = np.where(v < a[0] - .4, v + TAU, v); v = np.where(v > a[-1] + .4, v - TAU, v); vv = np.clip(v, a[0], a[-1]); return x, z, r_, vv, r_ / f(vv), S3.nz(P, 8, 3, 3)
            def mal(P, N, C, a=a, f=f, ar=ar, zn=zn, feld=feld):
                x, z, r_, v, t, n = feld(P); q = (v - a[0]) / (a[-1] - a[0]); zunge = t + .08 * n + .07 * np.abs(sin(q * np.pi * zn * 2)); C = farblauf([(0, '#ffe070'), (.22, '#ffb030'), (.45, '#ff6a1c'), (.68, '#d42a16'), (.86, '#7a1018'), (1, '#3a0a14')], np.clip(zunge, 0, 1)); ad = np.abs(sin(q * np.pi * zn)); C = misch(C, OB, .85 * maske(-ad, -.17 / np.maximum(t, .22), -.05) * maske(t, .10, .28)); d = np.minimum((1 - t) * f(v), np.minimum(v - a[0], a[-1] - v) * r_); C = misch(C, OB, maske(-d - .010 * n, -.074, -.056)); k = np.round(q * zn - .5); kv = a[0] + (k + .5) / zn * (a[-1] - a[0]); dd = np.hypot((v - kv) * r_, r_ - f(kv) + .040); C = misch(C, '#ffd860', maske(-dd, -.022, -.013))
                ex, ez, er = (.40, -.34, .125) if ar else (.60, .26, .115); e = np.hypot(x - ex, z - ez); C = misch(C, AU, maske(-e, -er - .018, -er - .008)); C = misch(C, OB, maske(-e, -er, -er + .012)); C = misch(C, '#ff5a18', maske(-e, -.72 * er, -.62 * er)); C = misch(C, '#ffe890', maske(-e, -.42 * er, -.32 * er)); C = misch(C, OB, maske(-np.hypot((x - ex) * 2.4, z - ez), -.28 * er, -.18 * er)); return C * np.where(N[:, 1:2] < 0, .70, 1.0)
            def glut(P, N, C, ar=ar, feld=feld): x, z, r_, v, t, n = feld(P); return C * (.55 * maske(C[:, 0] - 1.5 * C[:, 2] - .08, .10, .45) + .35 * maske(C[:, 1], .45, .75))[:, None]
            w.teil(m, kn, mal, glut, rund=False)
            for i in range(zn - 1):   # Flammenzungen am Saum
                v = a[0] + (i + 1) / zn * (a[-1] - a[0]); d = V3(s * cos(v), 0, sin(v)); p = V3(s * wz[0], yy + .012, wz[1]) + d * f(v) * .965; w.teil(blatt3(p, d + V3(0, .12, 0), (0, 1, 0), .085 if i % 2 else .060, .030, '#e8401a', '#ffd860', 'lanze', 2, .1, -.15, .05), kn, glut=heiss(.9))
        for i, z in enumerate((.10, .035, -.03)): w.teil(rohr(spline([(s * .035, .078, z), (s * .115, .050, z + .02 * (1 - i)), (s * .145, .004, z + .055 * (1 - i))], 3), .0062, 4, 'weiss', OB), 'Body')
    F = lambda a, b=0.0: {'Wing1': (0, b, a), 'Wing-1': (0, -b, -a)}
    leer(w, 'Idle', 2.08); of = lambda p: .5 - .5 * cos(p * TAU * 2)   # Rast: Flügel öffnen und schließen sich langsam
    for s in (1, -1): w.dazu('Idle', f'Wing{s}', lambda p, s=s: (0, -s * 5 * of(p), s * (62 - 52 * of(p) + 2.5 * sin(p * TAU * 9)))); w.dazu('Idle', f'Tip{s}', lambda p, s=s: (0, s * 4 * of(p), s * (60 - 54 * of(p - .025) + 2.5 * sin(p * TAU * 9 - .8)))); w.dazu('Idle', f'Feeler{s}', lambda p, s=s: (8 * sin(p * TAU * 2 + s), s * 7 * sin(p * TAU * 3), 0))
    w.dazu('Idle', 'Leib', lambda p: (5 * sin(p * TAU * 2 + .5), 0, 0)); w.dazu('Idle', 'Head', lambda p: (4 * sin(p * TAU), 8 * sin(p * TAU), 0))
    leer(w, 'Fly', .346); sl = lambda p: sin(p * TAU - .45 * sin(p * TAU))
    for s in (1, -1): w.dazu('Fly', f'Wing{s}', lambda p, s=s: (9 * cos(p * TAU), -s * 9 * sin(p * TAU), s * (22 + 48 * sl(p)))); w.dazu('Fly', f'Tip{s}', lambda p, s=s: (6 * cos(p * TAU - .7), s * 6 * sin(p * TAU - .7), s * (20 + 42 * sl(p - .10)))); w.dazu('Fly', f'Feeler{s}', lambda p: (-8 + 5 * sin(p * TAU + 1), 0, 0))
    w.schieb('Fly', 'Root', lambda p: (0, .035 * cos(p * TAU + .3), .012 * sin(p * TAU))); w.dazu('Fly', 'Body', lambda p: (-10 + 6 * sin(p * TAU + .4), 0, 0)); w.dazu('Fly', 'Leib', lambda p: (12 - 9 * sin(p * TAU - .3), 0, 0)); w.dazu('Fly', 'Head', lambda p: (6 - 4 * sin(p * TAU), 0, 0))
    T = lambda a, b=0.0: {'Tip1': (0, b, a), 'Tip-1': (0, -b, -a)}; posen(w, 'Death', 1.14, [(0, {**F(30), **T(28)}), (.12, {**F(-34), **T(-28), 'Body': (-28, 0, 14), 'Leib': (30, 0, 0)}), (.30, {**F(66), **T(58), 'Body': (14, 60, -20), 'Leib': (-10, 0, 0)}), (.52, {**F(10), **T(14), 'Body': (24, 150, 24)}), (.74, {**F(48, 10), **T(40), 'Body': (4, 200, 6), 'Leib': (8, 0, 0)}), (.90, {**F(-2, 12), **T(-2), 'Body': (0, 210, 0)}), (1.14, {**F(-5, 14), **T(-4), 'Body': (0, 212, 0), 'Leib': (0, 14, 0)})]); w.boden = [('Death', .75)]
    w.fokus((0, .11, .18), .16, 1.4); return w


# ------------------------------------------------------------------ Glutmolch
@wesen('ember_newt', 'Glutmolch', 'Kleintier')
def molch():
    w = Wesen('ember_newt', 'Glutmolch', f'{ALT}/ember_newt.json', 2.4, (4400, 1350), 512, 4, .020, 'Pelt', 20); w.clips = {}; g = w.g('leib', 'haut', k=.09); H, B, R = '#2a1c2e', '#e8a040', '#c8301c'
    for s in (1, -1):
        w.P[f'Leg{s}'] = V3(s * .36, .50, -.74); w.P[f'FoldLeg{s}'] = V3(s * .92, .54, -.60); w.P[f'FootLeg{s}'] = V3(s * 1.20, .09, -.94); w.P[f'Arm{s}'] = V3(s * .38, .50, .22); w.P[f'FoldArm{s}'] = V3(s * .90, .50, .16); w.P[f'FootArm{s}'] = V3(s * 1.18, .09, .46); bein(w, f'Arm{s}', f'FoldArm{s}', f'FootArm{s}', pol=(s, .5, -.6)); bein(w, f'Leg{s}', f'FoldLeg{s}', f'FootLeg{s}', pol=(s, .5, .6))
    tl = [V3(0, .50, -.82), V3(.06, .46, -1.44), V3(.20, .42, -1.94), V3(.40, .40, -2.44), V3(.56, .42, -2.94), V3(.62, .50, -3.32)]
    for i in range(5): w.P[f'Tail{i}'] = tl[i]
    g.kette('Body', [(0, .52, .26, .36), (0, .50, -.10, .40), (0, .49, -.46, .375), (0, .50, -.82, .30)], H, sx=1.06, sy=.90); g.ei('Body', (0, .36, -.15), (.36, .20, .60), B, k=.10); g.kette([f'Tail{i}' for i in range(5)], [(*p, r_) for p, r_ in zip(tl, (.29, .225, .180, .135, .085, .018))], H, sx=.86, sy=1.0)
    g.ei('Head', (0, .72, .70), (.50, .285, .50), H, (6, 0, 0)); g.ei('Head', (0, .66, 1.02), (.38, .185, .34), H); g.ei('Throat', (0, .50, .74), (.42, .19, .50), B, k=.05)
    for s in (1, -1):
        g.ei(f'Eye{s}', (s * .355, .93, .90), (.170, .165, .175), H, k=.05); g.ei('Head', (s * .40, .72, .46), (.17, .18, .20), H, k=.08); hb, kn, fu = f'Leg{s}', f'FoldLeg{s}', f'FootLeg{s}'
        for a, b, c, r0 in ((hb, kn, fu, .175), (f'Arm{s}', f'FoldArm{s}', f'FootArm{s}', .155)):
            A, K, E = w.P[a], w.P[b], w.P[c]; g.kette(a, [(*A, r0), (*K, r0 * .68)], H); g.kette(b, [(*K, r0 * .68), (*E, r0 * .46)], R, k=.06); g.ei(c, E - [0, .02, 0], (.095, .062, .105), R, k=.04)
            for q, l in zip((-.70, -.18, .30, .78), (.22, .29, .28, .20)): q = (q + .22) * s; d = V3(sin(q), 0, cos(q)); e = E * [1, 0, 1] + d * l; g.kette(c, [(*(E - [0, .025, 0]), .044), (*(e + V3(0, .040, 0)), .030)], R, k=.016); g.ei(c, e + V3(0, .036, 0), (.052, .034, .052), '#ff9a30', k=.014)
    def fleck(P): z = S3.zellen(P * [1, 1, .85], 3.1, 5); n = S3.nz(P, 4, 9, 3); return z[:, 0] + .10 * n, z[:, 2], n
    def malen(P, C, N, g):
        x, y, z = P.T; f, i, n = fleck(P); nk = np.abs(x); ob = maske(N[:, 1], -.05, .35); C = misch(C, '#5a3450', .55 * ob * maske(n, .1, .8)); C = misch(C, '#8a1c18', .9 * maske(-f, -.37, -.32) * ob); C = misch(C, '#ff8a24', maske(-f, -.29, -.24) * ob * (i > -.35)); C = misch(C, '#ffd860', maske(-f, -.17, -.11) * ob * (i > -.35)); C = misch(C, B, .8 * maske(-N[:, 1] + .2 * n, .25, .6) * maske(-y, -.50, -.42) * maske(nk, .60, .5)); ri = np.abs(sin(z * 13)); C = misch(C, '#8a3a14', .5 * maske(-ri, -.28, -.05) * maske(-N[:, 1], .4, .7) * maske(-nk, -.5, -.4))
        m = np.abs(y - (.628 + .05 * maske(nk, .25, .46) - .02 * maske(z, 1.0, 1.3))); C = misch(C, '#1a0808', .95 * maske(-m, -.026, -.012) * maske(z, .60, .78)); C = misch(C, '#0c0608', maske(-np.linalg.norm(np.c_[nk, y, z] - [.10, .735, 1.335], axis=1), -.036, -.022)); return misch(C, AU, .8 * maske(-np.abs(np.linalg.norm(np.c_[nk, y, z] - [.41, .955, .98], axis=1) - .152), -.022, -.010))
    g.malen.append(malen)
    def fein(P, g): f, i, n = fleck(P); z = S3.zellen(P, 9, 9); v = np.clip(1 - z[:, 0] * 2.8, 0, 1); return .020 * maske(-f, -.35, -.22) + .010 * v + .004 * n, (.94 + .12 * v + .06 * n)[:, None]
    g.fein = fein; g.glut = lambda P, C, N, g: C * ((.95 * maske(-fleck(P)[0], -.30, -.24) * maske(N[:, 1], -.05, .35))[:, None] * (C[:, :1] > .35))
    for s in (1, -1):
        b = (s * .72, .16, .68); p = (s * .395, .955, .955); w.lid(g, f'Eye{s}', p, .125, b, H, .78, 4, k=.006); w.auge(f'Eye{s}', p, .125, b, '#ff8a1c', '#0c0406', '#ffc060', gross=1.35, pup=.62, schlitz=.8, platt=.92, glut='#8a3a08')
        for i, (y, dy, l) in enumerate(((.70, -.05, .46), (.84, .42, .60), (.96, 1.5, .79))):   # Kiemenflammen
            G, o = f'Gill{i}{s}', V3(s * .47, y, .44); w.P[G] = o; d = norm(V3(s * .85, dy, -.55)); A = spline([o - d * .06, o + d * l * .5 + V3(0, .02, 0), o + d * l + V3(0, .07, 0)], 3); w.teil(rohr(A, lambda t: .040 - .028 * t, 6, 'leder', '#c8281a'), G, glut='#5a1004')
            for j in range(5): t = .18 + .19 * j; q = o + d * l * t + V3(0, .02 * t, 0); [w.teil(blatt3(q, norm(d * .55 + V3(0, sg * .9, -.10)), V3(s * .3, 0, 1), .20 * (1.1 - .55 * t), .068, '#d8341a', '#ffd050', 'lanze', 2, .1, -.12, .05), G, glut=heiss(.9)) for sg in (1, -1)]
            w.teil(blatt3(o + d * l * .92 + V3(0, .06, 0), d + V3(0, .25, 0), (0, 0, 1), .20, .075, '#f0601c', '#ffe890', 'lanze', 3, .1, -.12, .05), G, glut=heiss(1.0))
    for i, z in enumerate(np.linspace(.36, -.80, 7)): h = .30 + .09 * sin(i * 1.9); w.teil(blatt3((0, .855 - .06 * abs(z + .1), z), (0, 1, -.75), (1, 0, 0), h * 1.35, .19, '#a8201a', '#ffc040', 'lanze', 3, .08, 0, .06), 'Body', glut=heiss(.85))
    for i in range(9): t = i / 9 * 4.6; k = int(t); p = tl[k] * (1 - t + k) + tl[k + 1] * (t - k); r_ = np.interp(t, range(6), (.29, .225, .18, .135, .085, .02)); w.teil(blatt3(p + V3(0, r_ * .86, 0), (0, 1, -.85), (1, 0, 0), .44 - .022 * i, .19, '#a8201a', '#ffc040', 'lanze', 3, .08, 0, .06), f'Tail{k}', glut=heiss(.85)); i % 2 or w.teil(blatt3(p - V3(0, r_ * .80, 0), (0, -.55, -1), (1, 0, 0), .22, .11, '#7a1a18', '#ff8a2c', 'lanze', 2, .08, 0, .06), f'Tail{k}', glut=heiss(.7))
    for a in (-24, 0, 24): a = np.radians(a); w.teil(blatt3(tl[5] - V3(0, 0, -.05), (sin(a) * .5 + .1, .35 + .6 * cos(a) - .4, -1), (1, 0, 0), .22 if a == 0 else .17, .08, '#f0601c', '#fff0a0', 'lanze', 3, .08, -.1, .05), 'Tail4', glut=heiss(1.0))
    gi = [(f'Gill{i}{s}', i, s) for i in range(3) for s in (1, -1)]
    leer(w, 'Idle', 3.24, 30); w.schieb('Idle', 'Body', lambda p: (0, .012 * sin(p * TAU * 2) - .010, 0)); w.dehn('Idle', 'Throat', lambda p: (1 + .04 * sin(p * TAU * 7), 1 + .20 * (sin(p * TAU * 7) * .5 + .5), 1)); w.dazu('Idle', 'Head', lambda p: (5 * glocke(p, .3, .08) - 7 * glocke(p, .66, .09), 16 * glocke(p, .3, .10) - 18 * glocke(p, .66, .11), 6 * glocke(p, .3, .10) - 6 * glocke(p, .66, .11)))
    for i in range(5): w.dazu('Idle', f'Tail{i}', lambda p, i=i: (0, (4 + 2 * i) * sin(p * TAU - i * .7), 0))
    for G, i, s in gi: w.dazu('Idle', G, lambda p, i=i, s=s: (4 * sin(p * TAU * 3 + i), s * (6 * sin(p * TAU * 3 + i * .8) - 16 * glocke(p, .5, .04)), s * (7 * sin(p * TAU * 3 + i * .8 + .5) + 14 * glocke(p, .5, .04))))
    for s in (1, -1): w.dehn('Idle', f'Eye{s}', lambda p, s=s: (1, 1 - .55 * glocke(p, .48, .014) - .55 * glocke(p, .86, .014), 1))
    ik(w, 'Idle')
    p = leer(w, 'Walk', .695); w.schieb('Walk', 'Body', lambda p: (.03 * sin(p * TAU), .018 * sin(p * TAU * 2), 0)); w.dazu('Walk', 'Body', lambda p: (0, 11 * cos(p * TAU), 3 * sin(p * TAU))); w.dazu('Walk', 'Head', lambda p: (2 * sin(p * TAU * 2), -13 * cos(p * TAU - .3), 0))
    for i in range(5): w.dazu('Walk', f'Tail{i}', lambda p, i=i: (0, (-13 if i == 0 else 13) * cos(p * TAU - .75 * i - .4), 0))
    for G, i, s in gi: w.dazu('Walk', G, lambda p, i=i, s=s: (0, s * (12 + 7 * sin(p * TAU * 2 + i * .8)), s * 6 * sin(p * TAU * 2 + i)))
    off, ki = {}, {}
    for s in (1, -1):
        for f, ph in ((f'FootArm{s}', 0 if s > 0 else .5), (f'FootLeg{s}', .5 if s > 0 else 0)): z, y, a = tritt(p + ph, .30, .15, .58, 16); off[f] = np.stack([0 * z, y, z], 1); ki[f] = a
    ik(w, 'Walk', off, ki)
    K = lambda a, b: {f'Gill{i}{s}': (0, s * a, s * b) for i in range(3) for s in (1, -1)}; TT = lambda a, b=0.0: {f'Tail{i}': (b, a, 0) for i in range(5)}; EY = lambda y: {f'Eye{s}.scl': (1, y, 1) for s in (1, -1)}
    st = lambda x, y: {f'Fuss:{f}': (np.sign(w.P[f][0]) * x, y, 0) for f in w.beine}
    posen(w, 'Death', .93, [(0, {}), (.10, {'Body.pos': (0, .16, 0), 'Body': (-12, 0, 10), 'Head': (-20, 10, 0), **K(-20, 30), **TT(14, -8), **EY(1.12)}), (.34, {'Root': (0, 0, 80), 'Root.pos': (-.1, .34, 0), 'Body.pos': (0, .05, 0), 'Body': (0, 0, 0), 'Head': (10, 0, 6), **TT(-10, 4), **EY(.8)}), (.56, {'Root': (0, 0, 170), 'Root.pos': (-.2, .80, 0), 'Body.pos': (0, 0, 0), **K(24, -10), **TT(8, 2), **EY(.35)}), (.70, {'Root': (0, 0, 184), 'Root.pos': (-.2, .84, 0), 'Head': (-8, 0, 0)}), (.93, {'Root': (0, 0, 180), 'Root.pos': (-.2, .82, 0), 'Head': (-4, 8, 0), **TT(12, 0), **EY(.30)})], frei=[(0, 0), (.08, .3), (.20, 1), (.93, 1)]); w.boden = [('Death', .6)]
    w.fokus((0, .75, .85), .60, 1.35); return w


# ------------------------------------------------------------------ Schlackenkrabbe
def saeulchen(r_, h, n=6, c0='#3a343e', c1='#8a7f8c', tip='#ff8a24', schraeg=.25):
    """Kleine Basaltsäule mit glühender Bruchfläche: Netz und Glut als Farbe."""
    a = np.arange(n) * TAU / n + .3; u = np.stack([cos(a) * r_, 0 * a, sin(a) * r_], 1); o = u * [.94, 0, .94] + [0, 1, 0] * (h + schraeg * u[:, :1] * [1])[:, :1]; m = o * [.80, 1, .80] + [0, .10 * r_, 0]; mi = m.mean(0) + [0, .06 * r_, 0]; V, C = [], []
    for i in range(n):
        j = (i + 1) % n; he = .85 + .3 * ((i * 7) % 3) / 2; z = (u[i] + u[j]) / 2; mu, mo_ = u[i] * .3 + o[i] * .7, u[j] * .3 + o[j] * .7
        for T, cc in (((u[i], mu, u[j]), (c0, c1, c0)), ((mu, mo_, u[j]), (c1, c1, c0)), ((mu, o[i], mo_), (c1, tip, c1)), ((o[i], o[j], mo_), (tip, tip, c1)), ((o[i], m[i], o[j]), (tip, '#ffd060', tip)), ((m[i], m[j], o[j]), ('#ffd060', '#ffd060', tip)), ((m[i], mi, m[j]), ('#ffd060', '#fff0a0', '#ffd060'))): V += T; C += [lin(q) * (he if q in (c0, c1) else 1) for q in cc]
    V = np.array(V, float); fn = norm(np.cross(V[1::3] - V[0::3], V[2::3] - V[0::3])); return schweissen(M(V, np.repeat(fn, 3, 0), bau.uv('basalt', V[:, 1], V[:, 0]), np.clip(np.array(C), 0, 1), np.zeros(len(V)), np.arange(len(V)).reshape(-1, 3)))


@wesen('cinder_crab', 'Schlackenkrabbe', 'Kleintier')
def krabbe():
    w = Wesen('cinder_crab', 'Schlackenkrabbe', f'{ALT}/cinder_crab.json', 1.9, (4600, 1900), 512, 3, .016, 'Pelt', 12); w.clips = {}; g = w.g('leib', 'stein', k=.06); sch = w.g('scheren', 'stein', k=.06, anteil=.45); K0, R, G_ = '#2c2630', '#b0281a', '#e89a34'
    g.ei('Body', (0, .56, -.02), (.80, .33, .66), K0, None, .06); g.ei('Body', (0, .40, .0), (.70, .20, .58), '#8a4a2a', k=.06); g.ei('Head', (0, .54, .56), (.40, .20, .20), K0, k=.08); g.kette('Head', [(-.30, .72, .60, .045), (0, .76, .68, .055), (.30, .72, .60, .045)], K0, k=.05)
    for s in (1, -1):
        g.kette('Body', [(s * .34, .74, .52, .05), (s * .66, .68, .34, .06), (s * .82, .60, .04, .06), (s * .72, .62, -.34, .05)], K0, k=.06); g.kette(f'Eye{s}', [(s * .22, .70, .66, .060), (s * .275, .98, .84, .046)], R, k=.03); w.auge(f'Eye{s}', (s * .282, 1.055, .895), .098, (s * .32, .12, .94), '#ff8a1c', '#0c0406', '#ffd070', gross=1.6, pup=.66, schlitz=.7, glut='#a84a10'); g.ei(f'Eye{s}', (s * .276, 1.075, .868), (.110, .095, .092), R, k=.01)
        w.knochen(f'Mund{s}', 'Head', (s * .13, .50, .72)); g.kette(f'Mund{s}', [(s * .14, .50, .70, .060), (s * .10, .36, .78, .040), (s * .04, .30, .78, .022)], G_, k=.02); w.teil(rohr(spline([(s * .10, .64, .72), (s * .16, .74, .94), (s * .30, .82, 1.12)], 3), lambda t: .016 - .011 * t, 5, 'horn', '#ff9a50'), f'Mund{s}')
        c, q = f'Claw{s}', f'Pincer{s}'; w.P[c] = V3(s * .64, .46, .42); w.P[q] = V3(s * 1.25, .53, 1.10); sch.kette(c, [(s * .56, .46, .36, .13), (s * 1.00, .50, .52, .125)], R, k=.05); sch.kette(c, [(s * 1.03, .50, .56, .120), (s * 1.21, .50, .84, .150)], R, k=.035); sch.ei(c, (s * 1.26, .50, 1.12), (.215, .240, .30), R, (0, -s * 6, 0), .05); sch.ei(c, (s * 1.31, .62, 1.06), (.14, .15, .20), '#d4401f', k=.06)
        sch.kette(c, [(s * 1.36, .44, 1.32, .125), (s * 1.36, .43, 1.56, .085), (s * 1.27, .46, 1.76, .022)], '#ff8a2c', k=.05); sch.kette(q, [(s * 1.19, .54, 1.30, .100), (s * 1.11, .56, 1.52, .070), (s * 1.18, .55, 1.72, .018)], '#ffa838', k=.018)
        for t in range(4): z = 1.40 + .085 * t; w.teil(kugelteil((s * (1.275 - .012 * t), .445, z), .026 - .003 * t, '#ffe8b0', 5, 'knochen'), c); w.teil(kugelteil((s * (1.175 + .006 * t), .555, z), .022 - .003 * t, '#ffe8b0', 5, 'knochen'), q)
        for (x, y, z, dx, dy, dz) in ((1.29, .74, 1.00, .15, 1, -.1), (1.37, .70, 1.18, .4, 1, 0), (1.19, .66, .84, .1, 1, -.3), (1.45, .54, 1.10, 1, .3, 0)): p = V3(s * x, y - .02, z); d = norm(V3(s * dx, dy, dz)); w.teil(dorn(p, p + d * .12, .038, '#4a1814', '#ffb040', (0, 0, 0), 5, 2, 'horn'), c, glut=heiss(.8))
        for i in range(4):
            L, k = f'Leg{i}{s}', f'Knie{i}{s}'; z = -.54 + .265 * i; a = V3(s * .62, .42, z * .92); w.P[L] = a; f = (.62, .22, -.18, -.58)[3 - i] * .9; kn = V3(s * 1.02, .66 - .03 * (i == 0), z * 1.25 + f * .10); e = V3(s * (1.26 - .06 * (i in (0, 3))), .02, z * 1.6 + f * .16); w.knochen(k, L, kn); bein(w, L, k, tuple(e), None, (0, 1, 0)); g.kette(L, [(*a, .088), (*(a * .45 + kn * .55 + V3(0, .02, 0)), .078), (*kn, .056)], R, k=.03); m = kn * .55 + e * .45 + V3(s * .03, .02, 0); g.kette(k, [(*kn, .062), (*m, .056)], K0, k=.018); g.kette(k, [(*m, .046), (*e, .008)], G_, k=.012); w.teil(dorn(kn + V3(0, .03, 0), kn + V3(s * .05, .13, 0), .024, '#4a1814', '#ff9a30', (0, 0, 0), 5, 2, 'horn'), L, glut=heiss(.8))
    def spalt(P): z = S3.zellen(P + .03 * np.stack([S3.nz(P, 5, k, 2) for k in (3, 5, 7)], 1), 5.2, 6); return z[:, 1] - z[:, 0], z[:, 2], S3.nz(P, 6, 9, 3)
    def leibz(P): return maske(-np.sqrt((P[:, 0] / .92) ** 2 + ((P[:, 2] - .02) / .84) ** 2), -1.02, -.94) * maske(P[:, 1], .40, .48)
    def malen(P, C, N, g): q, i, n = spalt(P); l = leibz(P); C = misch(C, '#6a5a6a', .5 * l * maske(N[:, 1] + .3 * n, .3, 1)); C = misch(C, '#ff7a20', l * maske(-q, -.10, -.03)); C = misch(C, '#ffb84a', (1 - l) * .30 * maske(n, .25, .8)); return misch(C, '#4a1010', (1 - l) * .5 * maske(-n, .1, .7))
    g.malen.append(malen); g.fein = lambda P, g: (lambda q, i, n, l: (.022 * l * maske(q, .04, .16) * (.7 + .3 * i) + .010 * n, (.95 + .16 * n + .10 * i * l)[:, None]))(*spalt(P), leibz(P)); g.glut = lambda P, C, N, g: (lambda q, i, n, l: lin('#ff5a10') * (l * maske(-q, -.10, -.03))[:, None] + C * ((1 - l) * .35 * maske(C[:, 1], .28, .5) * maske(P[:, 2], 1.25, 1.5))[:, None])(*spalt(P), leibz(P))
    sch.malen, sch.fein, sch.glut = g.malen, g.fein, g.glut; r = np.random.default_rng(4); pl = [(0, -.02, .115, .59), (.19, .08, .105, .36), (-.19, .06, .105, .40), (.10, -.20, .108, .44), (-.11, -.22, .105, .34), (.31, -.10, .095, .27), (-.31, -.12, .095, .30), (0, .22, .100, .28), (.02, -.40, .095, .25), (.25, -.31, .090, .20), (-.26, -.33, .090, .18), (.42, .10, .080, .15), (-.42, .08, .080, .17), (.17, .28, .080, .16), (-.17, .29, .080, .17)]
    for i, (x, z, q, h) in enumerate(pl): y = .56 + .33 * np.sqrt(max(0, 1 - (x / .8) ** 2 - ((z + .02) / .66) ** 2)); w.teil(saeulchen(q, h + .10, 6, schraeg=r.uniform(-.4, .4)).r(np.degrees(z * .55) * 1.0, r.uniform(0, 60), -np.degrees(x * .65)).t(x, y - .10, z), 'Body', glut=heiss(.95), rund=False)
    fuesse = list(w.beine)
    leer(w, 'Idle', 3.08, 30); w.schieb('Idle', 'Body', lambda p: (0, .014 * sin(p * TAU * 2) - .012, 0)); w.dazu('Idle', 'Body', lambda p: (1.5 * sin(p * TAU), 3 * sin(p * TAU), 2 * sin(p * TAU + 1)))
    for s in (1, -1): w.dazu('Idle', f'Claw{s}', lambda p, s=s: (-5 * sin(p * TAU + s) - 16 * glocke(p, .5 + .22 * s, .07), s * 5 * sin(p * TAU), 0)); w.dazu('Idle', f'Pincer{s}', lambda p, s=s: (0, -s * (8 + 6 * sin(p * TAU * 2 + s) + 16 * (glocke(p, .46 + .22 * s, .02) + glocke(p, .53 + .22 * s, .02))), 0)); w.dazu('Idle', f'Mund{s}', lambda p, s=s: (8 * sin(p * TAU * 6 + s), 0, s * 10 * sin(p * TAU * 6 + 1.5 * s))); w.dazu('Idle', f'Eye{s}', lambda p, s=s: (6 * sin(p * TAU * 2 + s), 12 * sin(p * TAU + .7 * s), -s * 5 * sin(p * TAU))); w.dehn('Idle', f'Eye{s}', lambda p, s=s: (1, 1 - .5 * glocke(p, .36 + .02 * s, .014), 1))
    n = leer(w, 'Idle2', 3.08, 30); del w.clips['Idle2']; ik(w, 'Idle', {f: np.stack([0 * n, .09 * glocke(n, .1 + .105 * i, .022), 0 * n], 1) for i, f in enumerate(fuesse)})
    p = leer(w, 'Walk', .416); w.schieb('Walk', 'Body', lambda p: (0, .022 * sin(p * TAU * 2), .015 * sin(p * TAU))); w.dazu('Walk', 'Body', lambda p: (2 * sin(p * TAU), 0, 3 * sin(p * TAU * 2))); off = {}
    for f in fuesse: i, s = int(f[4]), int(f[5:]); z, y, a = tritt(p + (0 if i % 2 == 0 else .5) + (.25 if s < 0 else 0) + .04 * i, .27, .14, .55, 0); off[f] = np.stack([-z, y, 0 * z], 1)   # läuft quer: Körper wandert nach −x
    for s in (1, -1): w.dazu('Walk', f'Claw{s}', lambda p, s=s: (-12 + 5 * sin(p * TAU + s), 0, 0)); w.dazu('Walk', f'Pincer{s}', lambda p, s=s: (0, -s * (12 + 6 * sin(p * TAU)), 0)); w.dazu('Walk', f'Eye{s}', lambda p, s=s: (4 * sin(p * TAU * 2), 0, 6 * sin(p * TAU + s))); w.dazu('Walk', f'Mund{s}', lambda p, s=s: (0, 0, s * 8 * sin(p * TAU * 2)))
    ik(w, 'Walk', off); CL = lambda a, b, c: {'Claw1': (a, b, 0), 'Claw-1': (a, -b, 0), 'Pincer1': (0, -c, 0), 'Pincer-1': (0, c, 0)}; ei_ = lambda t, y: {'Fuss:' + f: tuple(np.array([-w.beine[f]['e'][0] * t, y, -w.beine[f]['e'][2] * t * .5])) for f in fuesse}; EY = lambda a, y: {'Eye1': (0, 0, a), 'Eye-1': (0, 0, -a), 'Eye1.scl': (1, y, 1), 'Eye-1.scl': (1, y, 1)}
    posen(w, 'Death', .991, [(0, {}), (.10, {'Root.pos': (0, .16, 0), 'Body': (-14, 0, 6), **CL(-40, 12, 34), **EY(-12, 1.1), **ei_(-.05, .10)}), (.32, {'Root.pos': (0, .52, 0), 'Root': (-70, 0, 14), 'Body': (0, 0, 0), **CL(-10, 0, 20), **ei_(.16, .40)}), (.56, {'Root.pos': (0, .92, .06), 'Root': (-168, 0, 8), **CL(-30, -10, 8), **EY(10, .7), **ei_(.36, .98)}), (.70, {'Root.pos': (0, .98, .06), 'Root': (-186, 0, -4), **ei_(.46, 1.10)}), (.991, {'Root.pos': (0, .96, .06), 'Root': (-180, 0, 0), **CL(-44, -16, 2), **EY(16, .4), **ei_(.56, 1.00)})]); w.boden = [('Death', .55)]
    w.fokus((0, .8, .8), .45, 1.25); return w


# ------------------------------------------------------------------ Aschemilan
@wesen('ash_kite', 'Aschemilan', 'Kleintier')
def milan():
    w = Wesen('ash_kite', 'Aschemilan', f'{ALT}/ash_kite.json', 1.15, (5200, 1600), 512, 3, .016, 'Pelt', 5.5); w.clips = {}; g = w.g('leib', 'federn', amp=.9); B, R, D = '#241c28', '#b8281c', '#140f16'
    g.kette(['Tail', 'Body', 'Body', 'Body', 'Head'], [(0, .110, -.31, .030), (0, .110, -.20, .062), (0, .115, -.04, .088), (0, .135, .09, .080), (0, .175, .190, .060)], B, k=.03); g.ei('Head', (0, .190, .222), (.062, .056, .068), B, k=.02); g.kette('Head', [(0, .180, .265, .030), (0, .170, .310, .018)], '#e8a030', k=.01); w.teil(dorn((0, .180, .290), (0, .142, .362), .021, '#e8a030', '#3a1a14', (0, .20, .10), 7, 4, 'horn'), 'Head')
    def malen(P, C, N, g):
        x, y, z = P.T; q = np.abs(x); n = S3.nz(P, 8, 5, 2); C = misch(C, '#5a4452', .55 * maske(N[:, 1] + .3 * n, .3, .9)); C = misch(C, R, .9 * maske(-N[:, 1] + .2 * n, .0, .4) * maske(z, .19, .13)); C = misch(C, '#ff8a2c', .7 * maske(np.abs(sin(z * 46 + 3 * n)), .80, .97) * maske(-N[:, 1], .1, .5) * maske(z, .16, .1)); return misch(C, '#ffb040', .85 * maske(-np.hypot((y - .218), (z - .222) * .30), -.016, -.008) * maske(q, .030, .038))
    g.malen.append(malen); g.glut = lambda P, C, N, g: C * (.55 * maske(C[:, 1], .16, .35))[:, None]
    fa = lambda n, i: i / max(1, n - 1)
    for s in (1, -1):
        w.auge(f'Eye{s}', (s * .049, .200, .248), .0175, (s, .12, .45), '#ffb020', '#140406', '#ffe070', gross=1.7, pup=.55, glut='#ff9a20'); w.teil(blatt3((s * .030, .222, .268), (s * .55, .12, -.8), (s * .3, 1, .1), .070, .026, D, B, 'lanze', 3, .2, .1, .06), 'Head'); W1, T1 = f'Wing{s}', f'Tip{s}'; w.knochen(f'Hand{s}', T1, (s * .66, .112, .060)); H1 = f'Hand{s}'
        g.kette([W1, W1, T1, T1, H1], [(s * .060, .135, .050, .042), (s * .22, .146, .095, .034), (s * .396, .132, .085, .027), (s * .54, .120, .075, .020), (s * .66, .112, .055, .014), (s * .84, .105, -.01, .006)], B, sy=.62, seite=(0, 0, 1), k=.02); knk = lambda x: W1 if x < .38 else T1 if x < .655 else H1
        n = 15
        for i in range(n):   # Schwungfedern: innen breit, außen gefingert
            t = fa(n, i); x = .085 + .715 * t; z = .055 + .035 * sin(t * np.pi) - .075 * max(0, t - .72) / .28; a = np.radians(5 + 74 * max(0, t - .30) ** 1.35 / .7 ** 1.35 * .92); fing = t > .62; l = (.235 + .06 * t if not fing else .275 - .05 * abs(t - .84) * 4); d = V3(s * sin(a), -.03 * t, -cos(a)); w.teil(blatt3((s * x, .132 - .024 * t, z), d, (0, 1, 0), l, .098 if not fing else .064, B if i % 2 else '#33283a', '#ff7a20' if fing or i % 3 == 0 else '#c8341c', 'keil' if not fing else 'lanze', 5, .07, .06 - .14 * fing, .012, 'blatt', .06), knk(x), glut=heiss(.8, .05, .4))
        for lage, (n, c0, c1, l0, dy) in enumerate(((11, '#7a1c1a', '#d8481c', .128, .012), (9, '#3a2c3c', '#8a2a1c', .084, .022))):   # Deckfedern
            for i in range(n): t = fa(n, i); x = .075 + (.62 - .05 * lage) * t; z = .070 + .034 * sin(t * np.pi) - .05 * max(0, t - .75) / .25; a = np.radians(6 + 40 * t ** 1.8); w.teil(blatt3((s * x, .140 - .020 * t + dy, z), (s * sin(a), -.02, -cos(a)), (0, 1, 0), l0 * (1 - .12 * t), .072, c0, c1, 'keil', 3, .08, .10, .015, 'blatt', .08), knk(x))
        for i in range(7): t = fa(7, i); x = .10 + .52 * t; w.teil(blatt3((s * x, .118 - .012 * t, .070 + .03 * sin(t * np.pi)), (s * .25 * t, -.03, -1), (0, -1, 0), .15, .085, '#c8301c', '#ffb040', 'keil', 3, .06, -.04, .012, 'blatt', .06), knk(x), glut=heiss(.4))   # Unterseite
        for i, (a, l) in enumerate(((22, .68), (15, .57), (8, .45), (2, .37))): a = np.radians(a); w.teil(blatt3((s * .010 * (i + 1), .112 + .004 * i, -.27), (s * sin(a), .01, -cos(a)), (0, 1, 0), l, .085, B if i % 2 == 0 else '#5a1a1c', '#ff7a20' if i < 2 else '#c8341c', 'lanze', 5, .06, .03 - .06 * (i == 0), .010), 'Tail', glut=heiss(.8, .05, .4))
        for i, (x, y, z, dx, dy, l) in enumerate(((.016, .236, .215, .18, .55, .125), (.034, .226, .195, .40, .35, .110), (.0, .240, .185, .02, .62, .150))): w.teil(blatt3((s * x, y, z), (s * dx, dy, -1), (0, 1, .4), l, .030, '#b8281c', '#ffc040', 'lanze', 3, .15, -.18, .05), 'Head', glut=heiss(.9))   # Haube
        for q in (-1, 0, 1): w.teil(dorn((s * .032 + q * .012, .040, -.060), (s * .032 + q * .020, .022, -.028), .0065, '#e8a030', '#2a1410', (0, .15, 0), 4, 2, 'horn'), 'Body')
        w.teil(rohr([(s * .030, .075, -.085), (s * .032, .042, -.065)], .012, 5, 'weiss', '#e8a030'), 'Body')
    fl = lambda T_, a, b, c, n, h: None
    leer(w, 'Idle', 2.08, 30); w.schieb('Idle', 'Root', lambda p: (0, .025 * sin(p * TAU), 0)); w.dazu('Idle', 'Body', lambda p: (2 * sin(p * TAU + 1), 0, 5 * sin(p * TAU))); w.dazu('Idle', 'Head', lambda p: (3 * sin(p * TAU * 2), 10 * sin(p * TAU + .4), -5 * sin(p * TAU))); w.dazu('Idle', 'Tail', lambda p: (3 * sin(p * TAU), 0, 11 * sin(p * TAU + 1.6)))
    for s in (1, -1): w.dazu('Idle', f'Wing{s}', lambda p, s=s: (0, 0, s * (8 + 5 * sin(p * TAU + .4)))); w.dazu('Idle', f'Tip{s}', lambda p, s=s: (3 * sin(p * TAU * 2 + s), 0, s * (-6 + 6 * sin(p * TAU - .3)))); w.dazu('Idle', f'Hand{s}', lambda p, s=s: (2 * sin(p * TAU * 5 + s), 0, s * (9 + 5 * sin(p * TAU - 1) + 1.5 * sin(p * TAU * 6))))
    leer(w, 'Fly', .526); sl = lambda p: sin(p * TAU - .5 * sin(p * TAU)); w.schieb('Fly', 'Root', lambda p: (0, .030 * cos(p * TAU + .5), 0)); w.dazu('Fly', 'Body', lambda p: (-3 + 4 * sin(p * TAU + .7), 0, 0)); w.dazu('Fly', 'Head', lambda p: (3 - 4 * sin(p * TAU + .5), 0, 0)); w.dazu('Fly', 'Tail', lambda p: (5 * sin(p * TAU - .8), 0, 0))
    for s in (1, -1): w.dazu('Fly', f'Wing{s}', lambda p, s=s: (8 * cos(p * TAU), -s * 5 * cos(p * TAU), s * (7 + 33 * sl(p)))); w.dazu('Fly', f'Tip{s}', lambda p, s=s: (6 * cos(p * TAU - .8), 0, s * (-8 + 25 * sl(p - .16)))); w.dazu('Fly', f'Hand{s}', lambda p, s=s: (0, s * 8 * cos(p * TAU), s * (4 + 26 * sl(p - .27))))
    W = lambda a, b, c, y=0.0: {'Wing1': (0, y, a), 'Wing-1': (0, -y, -a), 'Tip1': (0, y, b), 'Tip-1': (0, -y, -b), 'Hand1': (0, y, c), 'Hand-1': (0, -y, -c)}
    posen(w, 'Death', 1.14, [(0, W(10, 0, 4)), (.12, {**W(46, 24, 20, -10), 'Body': (-24, 0, 16), 'Head': (-26, 0, 0), 'Tail': (-20, 0, 0)}), (.34, {**W(64, 40, 30, 20), 'Body': (40, 30, -30), 'Head': (20, 10, 0), 'Tail': (14, 0, 20)}), (.62, {**W(34, 46, 34, 28), 'Body': (16, 20, 14), 'Tail': (-8, 0, -10)}), (.80, {**W(-6, 4, 2, 22), 'Body': (4, 14, 10), 'Head': (18, 24, 0)}), (.92, {**W(4, -2, 0, 24), 'Body': (0, 14, 6)}), (1.14, {**W(-5, -2, 0, 26), 'Body': (0, 14, 8), 'Head': (16, 34, 8), 'Tail': (-4, 0, 0)})]); w.boden = [('Death', .7)]
    w.fokus((0, .19, .24), .14, 1.5); return w

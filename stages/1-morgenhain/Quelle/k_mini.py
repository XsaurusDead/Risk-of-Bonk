"""Grimmhauer, der Dornenkeiler: Minibosse-Gegner der Ebene 1. Trefferzeit im Clip = Ausholzeit im Spiel × 1,2 (v2/js/minibosse.js)."""
import numpy as np
import sdfn as S3
from wesen import Wesen, V3
import mimik
from wteile import *
from bewegung import bein as beinchen, gang, posen, leer, ik, sin, cos
from k_bewegung import glocke
from k_gegner import kristallauge, GR, GH, GOLD, KR
HZ, HN = .46, -.92                                     # Lage der Vorder- und Hinterläufe


def _skelett():
    L = [('Root', None, (0, 0, 0)), ('Hinten', 'Root', (0, 1.08, -.72)), ('Body', 'Hinten', (0, 1.16, -.06)), ('Head', 'Body', (0, 1.24, .78)), ('Kiefer', 'Head', (0, .96, .98)), ('Tail0', 'Hinten', (0, 1.28, -1.26)), ('Tail1', 'Tail0', (0, 1.22, -1.50)), ('Tail2', 'Tail1', (0, 1.00, -1.62))]
    for s in (1, -1):
        L += [(f'Ohr{s}', 'Head', (s * .25, 1.42, .92)), (f'Leg{s}_1', 'Body', (s * .36, 1.02, HZ)), (f'Knie{s}_1', f'Leg{s}_1', (s * .41, .56, HZ - .10)), (f'Huf{s}_1', f'Knie{s}_1', (s * .41, .17, HZ + .02)),
              (f'Leg{s}_-1', 'Hinten', (s * .30, 1.02, -.84)), (f'Knie{s}_-1', f'Leg{s}_-1', (s * .38, .62, -.70)), (f'Huf{s}_-1', f'Knie{s}_-1', (s * .37, .17, HN))]
    L += [(f'Kamm{i}', 'Body' if i < 4 else 'Hinten', (0, y, z)) for i, (y, z) in enumerate(((1.58, .52), (1.74, .26), (1.76, -.02), (1.66, -.32), (1.50, -.66)))]
    return skelett('ThornBoar', L, [[-.9, 0, -1.7], [.9, 2.3, 1.9]])


@wesen('ThornBoar', 'Grimmhauer, der Dornenkeiler', 'Minibosse')
def keiler():
    w = Wesen('ThornBoar', 'Grimmhauer, der Dornenkeiler', _skelett(), 2.9, (16000, 4800), 1024, 3, .022); FE, FD, FH, BA = '#93603f', '#633f3a', '#c4946a', '#dcb488'
    for s in (1, -1):
        for q in (1, -1): beinchen(w, f'Leg{s}_{q}', f'Knie{s}_{q}', f'Huf{s}_{q}')
    w.feder = [(f'Kamm{i}', (150, 9, 0)) for i in range(5)] + [('Tail1', (110, 7, 1.0)), ('Tail2', (90, 6, 1.0)), ('Ohr1', (160, 9, 0)), ('Ohr-1', (160, 9, 0))]
    w.spitze = {**{f'Kamm{i}': V3(0, .42, -.22) for i in range(5)}, 'Tail2': V3(0, -.26, -.02), 'Ohr1': V3(.30, .16, -.06), 'Ohr-1': V3(-.30, .16, -.06)}
    g = w.g('leib', 'fell', amp=1.25, saum=.30); m = w.g('moos', 'moos', anteil=.22, mass=.8); r = S.rng
    # ---- Rumpf: hoher Widerrist, schwere Schultern, schmale Hüfte
    g.kette(['Hinten', 'Body', 'Body', 'Body'], [(0, 1.06, -.92, .40), (0, 1.06, -.46, .46), (0, 1.14, .02, .53), (0, 1.20, .40, .54), (0, 1.20, .66, .44)], [FE, FE, FE, FD], sx=1.02, k=.10); g.ei('Hinten', (0, 1.12, -1.02), (.37, .40, .34), FE, None, .08)
    g.ei('Body', (0, 1.50, .12), (.36, .34, .56), FD, (-6, 0, 0), .14); g.ei('Body', (0, .80, .10), (.38, .24, .62), FH, None, .12); g.kette(['Body', 'Head'], [(0, 1.26, .50, .47), (0, 1.22, .86, .39), (0, 1.16, 1.06, .33)], FD, k=.10)
    # ---- Kopf: Keilschädel, Backenbart, Rüssel
    g.kette('Head', [(0, 1.20, .98, .315), (0, 1.06, 1.26, .235), (0, .94, 1.52, .165), (0, .90, 1.70, .145)], [FD, FE, FH], sx=1.04, k=.05); g.ei('Head', (0, .895, 1.80), (.165, .140, .060), '#c08474', (-10, 0, 0), .025)
    g.kette('Head', [(0, 1.44, .92, .13), (0, 1.30, 1.18, .100), (0, 1.10, 1.44, .070)], FD, k=.06)
    g.kette('Kiefer', [(0, .90, 1.02, .185), (0, .77, 1.30, .125), (0, .735, 1.54, .085)], FE, sx=1.15, k=.04); g.ei('Kiefer', (0, .70, 1.38), (.10, .07, .16), FH, None, .04)
    for s in (1, -1):
        g.ei('Head', (s * .22, 1.02, 1.06), (.16, .20, .21), FE, None, .07); g.kette('Head', [(s * .05, 1.265, 1.325, .050), (s * .165, 1.335, 1.235, .070), (s * .270, 1.375, 1.060, .040)], FD, k=.035); g.ei('Head', (s * .062, .895, 1.856), (.036, .050, .040), '#1c0f10', None, .010, 1)
        g.ei('Head', (s * .205, 1.200, 1.262), (.085, .056, .060), FD, (0, s * 40, 0), .02, 1)
        for y, z, l, dy in ((1.14, 1.00, .36, .02), (1.02, 1.04, .40, -.10), (.90, 1.06, .34, -.20), (1.24, .94, .30, .12)): g.kette('Head', [(s * .24, y, z, .085), (s * (.26 + l * .42), y + dy * .6, z - l * .45, .060), (s * (.28 + l * .60), y + dy, z - l * .95, .008)], [FD, FE], k=.05)   # Backenbart
        O = f'Ohr{s}'; se = (0, .4, 1); g.kette(O, [(s * .24, 1.44, .93, .085), (s * .44, 1.64, .88, .115), (s * .62, 1.80, .80, .070), (s * .74, 1.86, .74, .012)], [FE, FE, FD], sy=.44, seite=se, k=.04); g.kette(O, [(s * .33, 1.53, .980, .040), (s * .46, 1.655, .950, .066), (s * .59, 1.765, .875, .036), (s * .68, 1.83, .79, .006)], '#c07a6c', sy=.32, seite=se, k=.012, op=1)
        # ---- Läufe
        L, K_, F = (f'{n}{s}_1' for n in ('Leg', 'Knie', 'Huf')); g.ei(L, (s * .34, 1.04, HZ), (.225, .36, .28), FE, (-8, 0, s * 6), .10); g.kette([L, K_], [(s * .40, .82, HZ + .01, .185), (s * .41, .56, HZ - .10, .118), (s * .41, .26, HZ + .01, .088)], [FE, FD], k=.05); g.ei(F, (s * .41, .185, HZ + .04), (.105, .085, .115), FD, None, .04)
        L, K_, F = (f'{n}{s}_-1' for n in ('Leg', 'Knie', 'Huf')); g.ei(L, (s * .29, 1.00, -.86), (.225, .36, .30), FE, (10, 0, s * 6), .10); g.kette([L, K_], [(s * .36, .78, -.76, .165), (s * .38, .62, -.70, .118), (s * .375, .42, -.86, .088), (s * .37, .26, -.92, .080)], [FE, FE, FD], k=.05); g.ei(F, (s * .37, .185, HN + .02), (.098, .082, .108), FD, None, .04)
        for q, zz in ((1, HZ + .02), (-1, HN)):   # Fesselbehang, gespaltene Hufe, Goldreif
            F, x = f'Huf{s}_{q}', s * (.41 if q > 0 else .37)
            for i in range(7): a = TAU * i / 7 + .3; d = V3(np.cos(a), 0, np.sin(a)); g.kette(f'Knie{s}_{q}' if d[2] < -.5 else F, [(*(V3(x, .27, zz) + d * .070), .035), (*(V3(x, .17, zz) + d * .125), .034), (*(V3(x, .085, zz) + d * .165), .005)], FD, k=.02)
            for dx in (-1, 1): w.teil(dreh([(.074, 0), (.078, .015), (.062, .105), (.045, .135), (0, .135)][::-1], 9, 'stein', '#3a2c2a').s_(.80, 1, 1.40).t(x + dx * .050, .002, zz + .055), F); w.teil(dorn((x + dx * .052, .16, zz - .085), (x + dx * .060, .085, zz - .150), .022, '#2a1e1c', '#6a5648', n=6, seg=3, stoff='stein'), F)
            if q > 0: w.teil(reif((x, .400, zz - .062), (0, 1, .30), .100, .085, .022, GOLD, 16), f'Knie{s}_1'); a_, b_ = stein((x + s * .124, .400, zz - .062), (s, 0, .1), (0, 1, 0), .030, .046, .022, KR, GOLD); w.teil(a_, f'Knie{s}_1', glut='#48dff0'); w.teil(b_, f'Knie{s}_1')
    g.kette(['Tail0', 'Tail1', 'Tail2'], [(0, 1.26, -1.24, .060), (0, 1.22, -1.50, .048), (0, 1.00, -1.62, .046), (0, .76, -1.64, .085), (0, .58, -1.62, .008)][:4], FD, k=.03); g.kette('Tail2', [(0, .90, -1.63, .040), (0, .76, -1.64, .080), (0, .56, -1.60, .006)], FD, k=.03)
    # ---- Moosdecke auf dem Rücken
    m.ei('Body', (0, 1.72, .10), (.30, .16, .46), '#2f7a34', (-6, 0, 0), .10); m.ei('Body', (.20, 1.60, -.10), (.22, .15, .32), '#3f8c3a', (0, 0, -30), .08); m.ei('Body', (-.22, 1.58, .22), (.20, .15, .30), '#2f7a34', (0, 0, 32), .08); m.ei('Hinten', (0, 1.44, -.76), (.22, .11, .26), '#3f8c3a', None, .08); m.ei('Hinten', (.17, 1.30, -1.06), (.17, .10, .15), '#2f7a34', (0, 0, -30), .06)
    def moosig(P, C, N, g): n = S3.nz(P, 3.4, 9, 3); C = misch(C, '#8cc850', .75 * maske(N[:, 1] + .35 * n, .35, 1.05)); return misch(C, '#17482a', .7 * maske(-N[:, 1] + .2 * n, .1, .7))
    m.malen.append(moosig)
    # Kriegsbemalung: Spirale auf der Schulter, Streifen im Gesicht (leuchten schwach)
    def spirale(P, c, R):
        d = P - V3(*c); a = np.arctan2(d[:, 1], d[:, 2] * np.sign(1)); q = np.hypot(d[:, 1], d[:, 2]); return maske(np.abs(((q / R * 2.4 - a / TAU) % 1) - .5), .36, .44) * maske(q, R, R * .92) * maske(q, .015, .03)
    def zeichen(P): x, y, z = P.T; q = np.abs(x); v = np.zeros(len(P)); v = np.maximum(v, spirale(P, (0, 1.12, HZ - .02), .20) * maske(q, .38, .44)); v = np.maximum(v, maske(np.abs(z - 1.10 - .22 * (y - 1.05) + .02 * sin(y * 40)), .030, .018) * maske(q, .20, .24) * maske(y, .84, .90) * maske(y, 1.22, 1.17)); return np.maximum(v, maske(np.abs(np.abs(z + .72) - .055), .022, .012) * maske(q, .28, .33) * maske(y, .86, .92) * maske(y, 1.26, 1.20))
    def malen(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 6, 9, 3); C = misch(C, '#3c2628', .60 * maske(y + .10 * n, 1.36, 1.62)); C = misch(C, BA, .55 * maske(-N[:, 1] + .3 * n, .30, .85) * maske(y, .62, .78)); C = misch(C, '#3a2a2c', .80 * maske(y + .04 * n, .52, .34)); C = misch(C, '#d09482', .9 * maske(z, 1.70, 1.76) * maske(y, .70, .76)); C = misch(C, '#8a4a44', .7 * maske(np.abs(np.sin(np.hypot(x, y - .895) * 95)), .3, .1) * maske(z, 1.83, 1.845))
        for s in (1, -1): d = np.linalg.norm((P - [s * .190, 1.190, 1.225]) * [.8, 1.3, .8], axis=1); C = misch(C, '#140c0e', maske(d, .125, .080))
        for i, (a, b) in enumerate((((.40, 1.34, .10), (.46, .98, .26)), ((.34, 1.30, -.18), (.44, 1.04, -.06)), ((-.38, 1.22, -.42), (-.42, .94, -.30)))): a, b = V3(*a), V3(*b); t = np.clip((P - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); d = np.linalg.norm(P - a - t[:, None] * (b - a), axis=1); C = misch(C, '#c8907c', .8 * maske(d, .026 * np.sin(np.pi * np.clip(t, .05, .95)) + .004, .004))   # Narben
        return misch(C, '#b8f0d8', .92 * zeichen(P))
    g.malen.append(malen); g.glut = lambda P, C, N, g: zeichen(P)[:, None] * lin('#2ec890') * .85
    # ---- Hauer mit Goldringen, Zähne, Nasenring
    for s in (1, -1):
        def hauer(P, r0, kn, c0='#cdb68c', c1='#fffaf0', n=12): t_ = rohr(spline([(s * x, y, z) for x, y, z in P], 5), lambda k: r0 * max(.05, (1 - k) ** .72), n / S.q, 'weiss', '#ffffff'); q = maske(np.linalg.norm(t_.P - V3(s * P[0][0], *P[0][1:]), axis=1) / np.linalg.norm(V3(*P[-1]) - V3(*P[0])), .0, .8)[:, None]; t_.C = t_.C * (lin(c0) * (1 - q) + lin(c1) * q); w.teil(t_, kn)
        hauer(((.115, .80, 1.44), (.30, .80, 1.60), (.46, 1.00, 1.74), (.47, 1.28, 1.76), (.36, 1.52, 1.68)), .070, 'Kiefer'); hauer(((.15, .92, 1.42), (.30, .98, 1.50), (.36, 1.12, 1.52), (.33, 1.26, 1.48)), .046, 'Head'); w.teil(reif((s * .275, .795, 1.578), norm(V3(s * .80, .14, .62)), .062, .055, .014, GOLD, 14), 'Kiefer'); w.teil(reif((s * .385, .885, 1.685), norm(V3(s * .62, .68, .52)), .055, .030, .010, GOLD, 12), 'Kiefer')
        for z, x, l in ((1.62, .085, .05), (1.55, .10, .04), (1.36, .125, .045), (1.28, .135, .04)): w.teil(dorn((s * x, .825, z), (s * x * .98, .825 - l, z), .016, '#e4d4b0', '#fffaf0', n=6, seg=3, stoff='weiss'), 'Head')
        kristallauge(w, 'Head', (s * .205, 1.198, 1.232), .062, (s * .66, .10, .74), (1.45, .64), 24, c='#ffb030', kern='#fff6c0', glut='#ff9a18')
        w.teil(blatt3((s * .10, 1.40, 1.12), (s * .75, .46, -.55), (s * .1, .8, .5), .30, .11, GR, '#7cc850', 'lanze', 5, .28, .10), 'Head')
    w.teil(rohr(np.array([(np.sin(a) * .085, .800 + np.cos(a) * .080, 1.885 + .02 * np.cos(a)) for a in np.linspace(.75, TAU - .75, 17)]), lambda k: .017, 9 / S.q, 'metall', GOLD), 'Head')
    # ---- Dornenkamm: Platten aus Rinde mit Dornen und Blättern
    for i, (y, z) in enumerate(((1.58, .52), (1.74, .26), (1.76, -.02), (1.66, -.32), (1.50, -.66))):
        h = (.40, .56, .60, .50, .36)[i]; kn = f'Kamm{i}'; P = V3(0, y - .05, z); w.teil(dorn(P, P + V3(0, h, -h * .55), .085, '#3a2420', '#e8a050', (0, .10, .10), 9, 7, 'rinde', .8), kn, glut=lambda P, N, C, y0=y, h=h: C * maske(P[:, 1], y0 + h * .62, y0 + h * .95)[:, None] * .55)
        for s in (1, -1):
            for u, v, l in ((.10, .04, .74), (.19, -.05, .52)): p = P + V3(s * u, -.06 - .10 * (u > .15), v); w.teil(dorn(p, p + V3(s * h * l * .52, h * l * .84, -h * l * .50), .055 * l + .012, '#3a2420', '#d88c44', (s * -.06, .08, 0), 7, 5, 'rinde', .8), kn)
            for k in range(3): a = r.uniform(-.4, .4); w.teil(blatt3(P + V3(s * (.06 + .06 * k), .0, .06 - .07 * k), (s * .8, .35 + a * .4, -.55 + a), (0, 1, .2), r.uniform(.22, .30), .11, GR if k % 2 else '#2c7a44', GH, 'spitz', 4, .25, .22), kn)
    for i in range(16):   # Blätter und Ranken an den Flanken
        s = 1 if i % 2 else -1; z = .50 - .075 * i; w.teil(blatt3((s * (.36 + .02 * (i % 3)), 1.52 - .02 * (i % 4), z), (s * .55, -.62, -.45), (s * .8, .5, 0), r.uniform(.22, .32), .12, GR if i % 3 else '#2c7a44', GH, 'spitz', 4, .25, .2), 'Body' if z > -.45 else 'Hinten')
    for x, y, z, R, c in ((.16, 1.80, .16, .085, '#e03028'), (.25, 1.72, .04, .060, '#e03028'), (-.20, 1.76, -.12, .070, '#e8862c'), (-.13, 1.56, -.72, .060, '#e03028'), (.23, 1.44, -.92, .050, '#e8862c')):   # Pilze
        kn = 'Body' if z > -.45 else 'Hinten'; w.teil(dreh([(R * .34, -.05), (R * .28, .03), (R * .32, R * .72)][::-1], 8, 'pilz', '#f4e6cc').t(x, y, z), kn); w.teil(dreh([(0, R * .50), (R * .92, R * .44), (R, R * .56), (R * .84, R * .90), (R * .45, R * 1.14), (0, R * 1.20)][::-1], 13, 'pilz', c).t(x, y, z), kn)
        for i in range(5): a = i * 2.4; u = .3 + .5 * (i / 5); w.teil(kugelteil((x + np.cos(a) * R * u, y + R * (1.18 - .42 * u ** 2), z + np.sin(a) * R * u), (R * .13, R * .07, R * .13), '#fff4e0', 6), kn)
    # Alte Pfeile und eine abgebrochene Klinge stecken im Rücken
    for p, d, l, kn in (((.30, 1.44, -.22), (.62, .66, -.42), .52, 'Body'), ((-.26, 1.48, .02), (-.55, .74, -.35), .46, 'Body'), ((-.24, 1.30, -.96), (-.50, .60, -.62), .42, 'Hinten')):
        p, d = V3(*p), norm(V3(*d)); B_ = basis(d); w.teil(rohr(np.array([p - d * .05, p + d * l]), lambda k: .013, 7 / S.q, 'eiche', '#c09468'), kn)
        for k in range(3): q = B_ @ V3(np.cos(k * TAU / 3), 0, np.sin(k * TAU / 3)); w.teil(blatt3(p + d * (l - .02) + q * .010, -d * .85 + q * .42, q, .15, .075, '#b83a30', '#f2e2c4', 'lanze', 3, .1, .05, .03, 'weiss'), kn)
    P = V3(.06, 1.66, -.50); d = norm(V3(.24, .86, -.46)); w.teil(richten(quader(.095, .46, .022, 'metall', c='#c8d4e0').t(0, .23, 0), P, d), 'Body'); w.teil(richten(quader(.24, .045, .055, 'metall', c=GOLD).t(0, .47, 0), P, d), 'Body'); w.teil(richten(dreh([(.026, .49), (.030, .66), (0, .66)], 9, 'eiche', '#6a4430'), P, d), 'Body'); w.teil(kugelteil(P + d * .69, .042, GOLD, 10, 'metall'), 'Body')
    # ---- Zottelfell: Mähne, Backenbart, Kinnbart, Rückenborsten, Bauchfransen, Schwanzquaste (sitzen auf der Haut)
    FL, FM = ('#a8704a', '#c48a5c', '#8a5a42'), ('#5e3c36', '#7c4c3c', '#4a2e30'); wo = lambda p: 'Head' if p[2] > .84 else 'Body' if p[2] > -.45 else 'Hinten'
    A = [(z + r.uniform(-.03, .03), np.radians(a_ + r.uniform(-6, 6))) for j, z in enumerate((.92, .74, .56, .38, .20)) for a_ in np.linspace(-118, 118, 13) + (j % 2) * 9]; z_, a_ = np.array(A).T; zotteln(w, g, np.stack([np.sin(a_) * .55, 1.18 + np.cos(a_) * .52, z_], 1), np.stack([np.sin(a_) * .15, -.40 * np.abs(np.sin(a_)) - .10, -np.ones(len(a_))], 1), r.uniform(.24, .36, len(a_)), .115, '#4a2e2c', FL, wo, .38)
    z_ = np.linspace(1.24, .62, 11); zotteln(w, g, np.stack([.05 * np.sin(np.arange(11) * 2.4), 0 * z_ + 1.9, z_], 1), (0, .25, -1), np.linspace(.20, .40, 11), .10, '#3a2426', FM, wo, 1.25)   # Stirnkamm
    z_ = np.linspace(-.40, -1.18, 9); zotteln(w, g, np.stack([.07 * np.sin(np.arange(9) * 2.4), 0 * z_ + 1.8, z_], 1), (0, .2, -1), np.linspace(.30, .20, 9), .09, '#3a2426', FM, wo, 1.0)   # Kruppe
    z_ = np.linspace(.52, -.80, 14); zotteln(w, g, np.stack([.16 * np.sin(np.arange(14) * 2.4), 0 * z_ + .45, z_], 1), (0, -1, -.6), .20, .085, '#6a4634', ('#c89a70', '#b08058'), wo, .9)   # Bauch
    for s in (1, -1):
        q = [(1.16, 1.02, .30), (1.04, 1.06, .33), (.94, 1.10, .30), (.86, 1.14, .24), (1.08, .94, .30), (.96, .98, .30)]; zotteln(w, g, [(s * .42, y, z) for y, z, _ in q], (s * .55, -.35, -.8), [l for *_, l in q], .11, '#5a3a32', FL, 'Head', .60)   # Backen
        zotteln(w, g, [(s * .10, .55, z) for z in (1.12, 1.24, 1.36, 1.46)], (s * .2, -1, -.35), (.26, .24, .20, .15), .075, '#5a3a32', FL, 'Kiefer', 1.2)   # Kinn
        zotteln(w, g, [(s * .20, 1.40, 1.24), (s * .28, 1.40, 1.16)], (s * .8, .5, -.5), (.20, .17), .065, '#3a2426', FM, 'Head', .7)   # Brauen
        zotteln(w, g, [(s * .30, 1.62, .98), (s * .40, 1.70, .95), (s * .52, 1.80, .90)], (s * .4, .9, .1), (.15, .16, .14), .05, '#5a3a32', FL, f'Ohr{s}', .4)
        zotteln(w, g, [(s * (.42 + .10 * np.cos(t)), .74 - .05 * j, HZ + .14 * np.sin(t)) for j in range(2) for t in (np.arange(5) * 1.25 + .6 * j)], (0, -1, -.2), .20, .085, '#4a2e2c', FL, f'Leg{s}_1', .45); zotteln(w, g, [(s * (.36 + .12 * np.cos(t)), .80, -.80 + .16 * np.sin(t)) for t in np.arange(5) * 1.25], (0, -1, -.2), .20, .085, '#4a2e2c', FL, f'Leg{s}_-1', .45)
        w.teil(reif((s * .575, 1.665, .845), norm(V3(s * .2, .2, 1)), .040, .016, .008, GOLD, 12), f'Ohr{s}')
    for i in range(11): a = i * 2.4; d = V3(np.cos(a), 0, np.sin(a)); w.teil(blatt3(V3(0, .86 - .012 * i, -1.63) + d * .055, d * .42 + V3(0, -1, 0), d, r.uniform(.28, .38), .085, '#3a2426', FM[i % 3], 'lanze', 4, .3, -.12, .05, 'halm'), 'Tail2')
    g.fertig(); G_, N_ = g.drauf(V3(0, 1.50, 1.36)[None], .006, 14); a_, b_ = stein(G_[0] + N_[0] * .004, N_[0], (0, 1, 0), .062, .105, .046, KR, GOLD); w.teil(a_, 'Head', glut='#48dff0'); w.teil(b_, 'Head'); w.fokus((0, 1.10, 1.35), .50, 1.5); keiler_bewegung(w); return mimik.mimik(w, kiefer=0, lider=mimik.lider(w, '#5a3224', auf=36))


# ------------------------------------------------------------------ Bewegungen
def keiler_bewegung(w):
    w.boden = [('Death', .5)]; V = {s: f'Huf{s}_1' for s in (1, -1)}; H = {s: f'Huf{s}_-1' for s in (1, -1)}
    kamm = lambda a, *k: {f'Kamm{i}': (a * (k[i] if k else 1), 0, 0) for i in range(5)}; ohr = lambda a, z=0: {'Ohr1': (0, a, z), 'Ohr-1': (0, -a, -z)}; K = lambda a: {'Kiefer': (a, 0, 0)}
    fu = lambda k, x, y, z, n=0: {f'Fuss:{k}': (x, y, z), f'Fuss:{k}:k': n}; alle0 = {**fu(V[1], 0, 0, 0), **fu(V[-1], 0, 0, 0), **fu(H[1], 0, 0, 0), **fu(H[-1], 0, 0, 0)}
    Z = {'Root': (0, 0, 0), 'Root.pos': (0, 0, 0), 'Hinten': (0, 0, 0), 'Body': (0, 0, 0), 'Head': (0, 0, 0), **K(4), **kamm(0), **ohr(0), 'Tail0': (0, 0, 0), **alle0}
    # ---- Ruhe: schwerer Atem, Schnauben, Ohrenzucken, ein Huf scharrt
    p = leer(w, 'Idle', 3.2); w.dehn('Idle', 'Body', lambda p: (1 + .018 * sin(p * TAU * 2), 1 + .022 * sin(p * TAU * 2), 1)); w.schieb('Idle', 'Hinten', lambda p: (.014 * sin(p * TAU), -.012 + .010 * sin(p * TAU * 2), 0)); w.dazu('Idle', 'Head', lambda p: (5 + 3 * sin(p * TAU * 2 + .6) + 9 * glocke(p, .60, .05), 9 * sin(p * TAU), 3 * sin(p * TAU + 1))); w.dazu('Idle', 'Kiefer', lambda p: (5 + 3 * sin(p * TAU * 2) + 10 * glocke(p, .62, .04), 0, 0)); w.dazu('Idle', 'Tail0', lambda p: (4 * sin(p * TAU), 20 * sin(p * TAU * 3), 0))
    [w.dazu('Idle', f'Kamm{i}', lambda p, i=i: (3 * sin(p * TAU * 2 - .5 * i) - 14 * glocke(p, .62 + .02 * i, .05), 0, 0)) for i in range(5)]; [w.dazu('Idle', f'Ohr{s}', lambda p, s=s: (0, s * 26 * glocke(p, .30 - .1 * s, .025), s * 12 * glocke(p, .80 + .06 * s, .03))) for s in (1, -1)]
    q = np.linspace(0, 1, len(w.clips['Idle']['t'])); ik(w, 'Idle', {V[1]: np.stack([0 * q, .16 * glocke(q, .14, .035), .05 * glocke(q, .14, .05) - .10 * glocke(q, .20, .03)], 1)})
    # ---- Trab
    def lauf(p):
        w.schieb('Move', 'Hinten', lambda p: (.018 * sin(p * TAU), .035 * cos(p * TAU * 2) - .030, .02 * sin(p * TAU * 2))); w.dazu('Move', 'Hinten', lambda p: (3 * sin(p * TAU * 2 + .4), 3 * sin(p * TAU), 3 * sin(p * TAU))); w.dazu('Move', 'Body', lambda p: (-4 * sin(p * TAU * 2 + .2), -4 * sin(p * TAU), -3 * sin(p * TAU))); w.dazu('Move', 'Head', lambda p: (10 - 5 * sin(p * TAU * 2 + .2), 3 * sin(p * TAU), 2 * sin(p * TAU))); w.dazu('Move', 'Kiefer', lambda p: (9 + 5 * sin(p * TAU * 2), 0, 0)); w.dazu('Move', 'Tail0', lambda p: (22 + 5 * sin(p * TAU * 2), 9 * sin(p * TAU), 0)); [w.dazu('Move', f'Ohr{s}', lambda p, s=s: (0, s * (24 + 8 * sin(p * TAU * 2)), 0)) for s in (1, -1)]
    gang(w, 'Move', .86, .30, .17, {V[1]: 0, H[-1]: .05, V[-1]: .5, H[1]: .55}, .54, 34, lauf=lauf, zeh=.12)
    # ---- Hauer (Treffer 0,66): Kopf tief nach rechts, dann hochreißen
    posen(w, 'Attack', 1.35, [(0, {}), (.42, {'Hinten.pos': (0, -.06, -.16), 'Hinten': (-3, 4, 0), 'Body': (6, 10, -3), 'Head': (34, 22, 24), **K(6), **kamm(-16), **ohr(36), **fu(V[1], .06, .16, .02, -20)}), (.54, {'Hinten.pos': (0, -.07, -.20), 'Body': (6, 13, -4), 'Head': (30, 28, 30), **K(8), **fu(V[1], .08, .12, .10, -10)}),
        (.66, {'Hinten.pos': (0, .02, .22), 'Hinten': (-3, -4, 0), 'Body': (-9, -14, 5), 'Head': (-20, -18, -14), **K(28), **kamm(14), **fu(V[1], .04, 0, .34), **ohr(10)}), (.80, {'Hinten.pos': (0, .01, .24), 'Body': (-12, -20, 6), 'Head': (-34, -26, -26), **K(20), **kamm(20)}), (1.00, {'Hinten.pos': (0, -.04, .14), 'Body': (-3, -8, 2), 'Head': (-6, -8, -8), **K(10)}), (1.35, Z)])
    # ---- Dreierstoß (0,60 · 1,20 · 1,80): links, rechts, dann mit beiden Hauern nach oben
    posen(w, 'Attack_Dreier', 2.5, [(0, {}), (.40, {'Hinten.pos': (0, -.06, -.16), 'Body': (6, -12, 3), 'Head': (28, -26, -28), **K(8), **kamm(-14), **ohr(36), **fu(V[-1], -.06, .16, .06, -15)}), (.60, {'Hinten.pos': (0, .0, .20), 'Body': (-7, 14, -5), 'Head': (-14, 20, 14), **K(26), **kamm(12), **fu(V[-1], -.04, 0, .32)}), (.78, {'Hinten.pos': (0, -.02, .24), 'Body': (-2, 18, -5), 'Head': (0, 28, 20), **K(16)}),
        (1.00, {'Hinten.pos': (0, -.06, .22), 'Body': (6, 16, -4), 'Head': (28, 28, 28), **K(8), **fu(V[1], .06, .14, .30, -10)}), (1.20, {'Hinten.pos': (0, .01, .46), 'Body': (-8, -14, 5), 'Head': (-14, -20, -14), **K(28), **kamm(12), **fu(V[1], .04, 0, .62), **fu(H[-1], 0, 0, .30)}), (1.36, {'Body': (-3, -16, 5), 'Head': (0, -24, -18), **K(14)}),
        (1.60, {'Hinten.pos': (0, -.16, .40), 'Hinten': (0, 0, 0), 'Body': (9, 0, 0), 'Head': (25, 0, 0), **K(4), **kamm(-20), **fu(H[1], 0, 0, .24)}), (1.80, {'Hinten.pos': (0, .10, .66), 'Hinten': (-14, 0, 0), 'Body': (-20, 0, 0), 'Head': (-44, 0, 0), **K(40), **kamm(26), **ohr(0), **fu(V[1], .04, .30, .74, -30), **fu(V[-1], -.04, .26, .66, -30)}), (1.98, {'Hinten.pos': (0, .08, .64), 'Hinten': (-15, 0, 0), 'Body': (-20, 0, 0), 'Head': (-40, 6, 6), **K(26)}),
        (2.16, {'Hinten.pos': (0, -.10, .40), 'Hinten': (3, 0, 0), 'Body': (5, 0, 0), 'Head': (6, 0, 0), **K(8), **fu(V[1], .02, 0, .50), **fu(V[-1], -.02, 0, .44)}), (2.5, Z)])
    # ---- Sturmlauf (Start 1,08): scharrt zweimal, senkt die Hauer, Galopp
    senk = {'Hinten': (3, 0, 0), 'Body': (8, 0, 0), 'Head': (15, 0, 0), **K(10), **ohr(44), 'Tail0': (46, 0, 0)}
    L = [(0, {}), (.26, {'Hinten.pos': (0, -.06, -.12), 'Body': (6, 4, 0), 'Head': (20, -6, 0), **kamm(-12), **fu(V[1], 0, .24, .16, -25)}), (.42, {**fu(V[1], 0, 0, -.26, 20)}), (.56, {**fu(V[1], 0, .24, .16, -25), 'Head': (24, 6, 0), **K(18)}), (.72, {**fu(V[1], 0, 0, -.28, 20), **K(8)}), (.92, {**senk, 'Hinten.pos': (0, -.18, -.26), **kamm(-26), **fu(V[1], 0, 0, .06)})]; t = 1.08
    while t < 2.70: L += [(t, {**senk, 'Hinten.pos': (0, .10, .10), 'Hinten': (-6, 0, 0), 'Body': (4, 0, 0), 'Head': (24, 0, 0), **kamm(-32), **fu(V[1], 0, .34, .52, -20), **fu(V[-1], 0, .26, .40, -20), **fu(H[1], 0, .06, -.46, 40), **fu(H[-1], 0, .10, -.34, 40)}), (t + .15, {'Hinten.pos': (0, -.10, .02), 'Hinten': (8, 0, 0), 'Body': (6, 0, 0), 'Head': (4, 0, 0), **kamm(-20), **fu(V[1], 0, 0, -.30, 30), **fu(V[-1], 0, .02, -.42, 40), **fu(H[1], 0, .22, .44, -20), **fu(H[-1], 0, .16, .56, -20)})]; t += .30
    posen(w, 'Attack_Sturm', 3.3, L + [(2.90, {'Hinten.pos': (0, -.20, -.10), 'Hinten': (6, 0, 0), 'Body': (-4, 0, 0), 'Head': (-8, 0, 0), **K(20), **kamm(10), **fu(V[1], .04, 0, .36), **fu(V[-1], -.04, 0, .30), **fu(H[1], 0, 0, .20), **fu(H[-1], 0, 0, .26)}), (3.3, Z)])
    # ---- Wühlen (Wurf 0,96): Rüssel in die Erde, dann schleudert der Kopf die Schollen
    posen(w, 'Attack_Wuehlen', 1.9, [(0, {}), (.36, {'Hinten.pos': (0, -.10, .02), 'Hinten': (5, 0, 0), 'Body': (12, 0, 0), 'Head': (32, 6, 0), **K(6), **kamm(-10), **ohr(36), **fu(V[1], .10, 0, .16), **fu(V[-1], -.10, 0, .10)}), (.52, {'Body': (13, 5, 0), 'Head': (34, -12, 6), 'Hinten.pos': (0, -.12, .08)}), (.68, {'Body': (13, -5, 0), 'Head': (34, 12, -6), 'Hinten.pos': (0, -.12, .12)}), (.82, {'Body': (14, 0, 0), 'Head': (36, 0, 0), 'Hinten.pos': (0, -.16, .10), **kamm(-20)}),
        (.96, {'Hinten.pos': (0, .02, .02), 'Hinten': (-5, 0, 0), 'Body': (-14, 0, 0), 'Head': (-36, 0, 0), **K(34), **kamm(24), **ohr(4)}), (1.14, {'Hinten.pos': (0, .02, -.04), 'Hinten': (-6, 0, 0), 'Body': (-16, 0, 0), 'Head': (-44, 6, 6), **K(22)}), (1.40, {'Hinten.pos': (0, -.04, 0), 'Hinten': (0, 0, 0), 'Body': (2, 0, 0), 'Head': (4, -8, -4), **K(10), **kamm(4)}), (1.9, Z)])
    # ---- Aufbäumen (Aufprall 1,20)
    hoch = lambda k: {'Hinten': (-44 - 2 * k, 0, 0), 'Hinten.pos': (0, .10, -.02), 'Body': (-12, 0, 0), 'Head': (18, 5 * k, 0), **K(34), **kamm(18), **ohr(-10), 'Tail0': (-10, 0, 0), **fu(H[1], .05, 0, .06), **fu(H[-1], -.05, 0, .06)}
    posen(w, 'Attack_Stampf', 2.2, [(0, {}), (.34, {'Hinten.pos': (0, -.18, -.16), 'Hinten': (5, 0, 0), 'Body': (6, 0, 0), 'Head': (10, 0, 0), **kamm(-14)}), (.72, {**hoch(0), **fu(V[1], 0, 1.10, .06, -50), **fu(V[-1], 0, 1.00, .16, -50)}), (.90, {**hoch(1), **fu(V[1], 0, 1.16, .20, -60), **fu(V[-1], 0, 1.24, .02, -40)}), (1.04, {**hoch(-.5), **fu(V[1], 0, 1.24, .06, -40), **fu(V[-1], 0, 1.18, .16, -55)}),
        (1.20, {'Hinten': (10, 0, 0), 'Hinten.pos': (0, -.12, .16), 'Body': (10, 0, 0), 'Head': (-6, 0, 0), **K(8), **kamm(-30), **ohr(40), **fu(V[1], .08, 0, .24), **fu(V[-1], -.08, 0, .22), **fu(H[1], .04, .10, .10, 20), **fu(H[-1], -.04, .08, .08, 20)}), (1.34, {'Hinten': (7, 0, 0), 'Hinten.pos': (0, -.18, .14), 'Body': (6, 0, 0), 'Head': (-6, 0, 0), **kamm(10), **fu(H[1], .04, 0, .10), **fu(H[-1], -.04, 0, .08)}), (1.60, {'Hinten': (2, 0, 0), 'Hinten.pos': (0, -.06, .10), 'Body': (3, 0, 0), 'Head': (4, 0, 0), **kamm(0)}), (2.2, Z)])
    # ---- Dornensalve (0,96 und 1,56): duckt sich, Kamm stellt sich auf, schüttelt die Dornen ab
    ruettel = lambda s, a: {'Hinten': (0, s * 5, s * 9), 'Body': (4, -s * 6, -s * 14), 'Head': (12, s * 14, s * 16), 'Hinten.pos': (0, -.10, 0), **kamm(a), **K(16)}
    posen(w, 'Attack_Dornen', 2.4, [(0, {}), (.40, {'Hinten.pos': (0, -.22, -.06), 'Hinten': (3, 0, 0), 'Body': (7, 0, 0), 'Head': (14, 0, 0), **kamm(-24), **ohr(40), **fu(V[1], .10, 0, .06), **fu(V[-1], -.10, 0, .06), **fu(H[1], .08, 0, 0), **fu(H[-1], -.08, 0, 0)}), (.80, {'Hinten.pos': (0, -.26, -.08), 'Body': (6, 0, 0), 'Head': (8, 0, 0), **kamm(30)}), (.96, ruettel(1, 58)), (1.06, ruettel(-1, 40)), (1.16, ruettel(1, 20)), (1.34, {**ruettel(0, 24), 'Hinten.pos': (0, -.26, -.06)}), (1.56, ruettel(-1, 58)), (1.66, ruettel(1, 40)), (1.76, ruettel(-1, 20)), (1.90, ruettel(.4, 4)), (2.4, Z)])
    # ---- Ausschlagen (Treffer 0,54): Gewicht nach vorn, beide Hinterläufe nach hinten
    posen(w, 'Attack_Tritt', 1.3, [(0, {}), (.28, {'Hinten.pos': (0, -.12, .06), 'Hinten': (4, 0, 0), 'Body': (4, 14, 0), 'Head': (16, 34, 8), **kamm(-14), **ohr(40), **fu(H[1], 0, .10, .22, 10), **fu(H[-1], 0, .06, .20, 10)}), (.40, {'Hinten.pos': (0, .16, .14), 'Hinten': (24, 0, 0), 'Body': (-10, 10, 0), 'Head': (4, 30, 8), **fu(H[1], 0, .52, .30, 40), **fu(H[-1], 0, .50, .26, 40)}), (.54, {'Hinten.pos': (0, .26, .14), 'Hinten': (34, 0, 0), 'Body': (-20, 0, 0), 'Head': (-4, 12, 0), **K(28), **kamm(20), 'Tail0': (-40, 0, 0), **fu(H[1], .04, .98, -.62, 80), **fu(H[-1], -.04, .92, -.58, 80)}),
        (.66, {'Hinten.pos': (0, .24, .12), 'Hinten': (31, 0, 0), 'Body': (-18, 0, 0), **fu(H[1], .04, .86, -.42, 70), **fu(H[-1], -.04, .82, -.40, 70)}), (.88, {'Hinten.pos': (0, -.12, .02), 'Hinten': (2, 0, 0), 'Body': (0, 0, 0), 'Head': (10, 0, 0), **K(8), **kamm(0), 'Tail0': (0, 0, 0), **fu(H[1], .02, 0, .04), **fu(H[-1], -.02, 0, .02)}), (1.3, Z)])
    # ---- Wurzelruf (Einschlag 1,08): Vorderhuf hoch, stampft, brüllt
    posen(w, 'Attack_Wurzeln', 2.1, [(0, {}), (.40, {'Hinten.pos': (0, -.04, -.12), 'Hinten': (-7, 0, 0), 'Body': (-10, -6, 3), 'Head': (-6, 8, 0), **K(20), **kamm(8), **fu(V[1], 0, .66, .22, -40)}), (.86, {'Hinten.pos': (0, -.02, -.16), 'Hinten': (-10, 0, 0), 'Body': (-13, -8, 4), 'Head': (-16, 10, 0), **K(34), **kamm(20), **fu(V[1], .02, .86, .24, -50)}), (1.08, {'Hinten.pos': (0, -.14, .12), 'Hinten': (4, 0, 0), 'Body': (11, 4, -4), 'Head': (4, -4, 0), **K(10), **kamm(-26), **ohr(40), **fu(V[1], .04, 0, .30, 0)}),
        (1.22, {'Hinten.pos': (0, -.10, .10), 'Body': (10, 2, -2), 'Head': (8, 0, 0), **K(20), **kamm(16)}), (1.44, {'Hinten.pos': (0, -.02, .02), 'Hinten': (-4, 0, 0), 'Body': (-10, 0, 0), 'Head': (-26, 5, 0), **K(40), **kamm(22)}), (1.62, {'Head': (-28, -5, 0), **K(44)}), (2.1, Z)])
    # ---- Schrei zum Kampfbeginn (Höhepunkt 1,08)
    posen(w, 'Schrei', 2.3, [(0, {}), (.42, {'Hinten.pos': (0, -.12, -.12), 'Hinten': (4, 0, 0), 'Body': (8, 0, 0), 'Head': (18, 0, 0), **kamm(-16), **ohr(36)}), (.90, {'Hinten.pos': (0, .02, -.08), 'Hinten': (-10, 0, 0), 'Body': (-14, 0, 0), 'Head': (-28, 0, 0), **K(42), **kamm(34), **ohr(-8), **fu(V[1], .06, 0, .14), **fu(V[-1], -.06, 0, .14)}), (1.08, {'Head': (-32, 10, 6), **K(48), **kamm(40)}), (1.26, {'Head': (-32, -10, -6), **K(44), **kamm(34)}), (1.44, {'Head': (-32, 10, 6), **K(48), **kamm(40)}), (1.62, {'Head': (-30, -8, -4), **K(42)}), (1.86, {'Hinten.pos': (0, -.06, 0), 'Hinten': (0, 0, 0), 'Body': (4, 0, 0), 'Head': (8, 0, 0), **K(10), **kamm(6)}), (2.3, Z)])
    posen(w, 'Hit', .45, [(0, {}), (.10, {'Hinten.pos': (.02, -.06, -.14), 'Hinten': (-4, -5, 4), 'Body': (-6, -7, 5), 'Head': (-16, 18, -14), **K(28), **kamm(24), **ohr(40)}), (.45, Z)])
    posen(w, 'Death', 2.1, [(0, {}), (.20, {'Hinten': (-16, 6, 4), 'Hinten.pos': (0, .04, -.12), 'Body': (-14, 6, 4), 'Head': (-34, 14, 10), **K(46), **kamm(40), **ohr(-10), **fu(V[1], 0, .50, .20, -40), **fu(V[-1], 0, .36, .10, -30)}), (.52, {'Hinten': (8, 2, -3), 'Hinten.pos': (0, -.22, .06), 'Body': (16, 4, -4), 'Head': (26, -8, 6), **K(16), **kamm(-20), **fu(V[1], .06, 0, .28), **fu(V[-1], -.10, 0, -.10, 40)}), (.86, {'Hinten': (4, 8, 4), 'Hinten.pos': (0, -.30, .02), 'Body': (10, -8, 6), 'Head': (8, 14, -8), **K(26), **kamm(0)}),
        (1.28, {'Root': (0, 0, 80), 'Root.pos': (.50, .30, 0), 'Hinten': (0, 0, 0), 'Hinten.pos': (0, -.12, 0), 'Body': (4, 0, 0), 'Head': (4, 0, 14), **K(30), **ohr(20)}), (1.42, {'Root': (0, 0, 75), 'Root.pos': (.50, .33, 0), 'Head': (0, 0, 4)}), (1.58, {'Root': (0, 0, 84), 'Root.pos': (.50, .30, 0), 'Head': (10, 0, 16), **K(16)}), (2.1, {'Root': (0, 0, 83), 'Root.pos': (.50, .30, 0), 'Head': (12, 0, 17), **K(12), **kamm(-6), 'Tail0': (0, 0, 0)})], frei=[(0, 0), (.90, 0), (1.25, 1), (2.1, 1)])

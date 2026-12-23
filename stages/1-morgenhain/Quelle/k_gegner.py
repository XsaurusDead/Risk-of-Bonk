"""Gegner der Stage: Dornenwolf, Dornenspinne, Pilzfechter, Waldgeist, Goblin-Schütze, Waldriese."""
import os, numpy as np
import sdfn as S3
from wesen import Wesen, V3
from wteile import *
from bewegung import bein as beinchen, gelenk, ik, gang, posen, stehen, leer, sin, cos
from k_bewegung import *
import mimik
ALT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'alt')
GR, GH, GOLD, KR = '#1f6a34', '#a6dc4c', '#eab04a', '#8ff4ff'


def kristallauge(w, kn, p, r, blick, form=(1.5, .62), neig=22, c='#58ecff', kern='#effffe', glut='#48dff0', platt=.55): w.auge(kn, p, r, blick, c, kern, c, gross=2.6, pup=.42, schlitz=1.5, form=form, neig=neig, platt=platt, glut=glut, licht=False, spalt=(.13, .50, '#04222c'))
def fest(w, kn, *L, **k): [w.teil(m, kn, **k) for m in L]


@wesen('BriarWolf', 'Dornenwolf')
def wolf():
    w = Wesen('BriarWolf', 'Dornenwolf', f'{ALT}/BriarWolf.json', 1.25, (11500, 3400), 1024, 3, 0.024); g = w.g('leib', 'fell', amp=1.15); T, D, H, B = '#2c6460', '#1a3c3c', '#46917a', '#b9cf9a'
    w.knochen('Tail1', 'Tail0', (0, .640, -.74), (140, 9, 1.2)); w.knochen('Tail2', 'Tail1', (0, .800, -.92), (110, 8, 1.2)); [w.knochen(f'Ohr{s}', 'Head', (s * .118, .925, .52)) for s in (1, -1)]; w.spitze = {'Tail2': V3(0, .22, -.08)}
    for s in (1, -1):
        for q, kp in (('1', (s * .245, .325, .270)), ('-1', (s * .245, .345, -.215))): gelenk(w, f'Knie{s}_{q}', f'Leg{s}_{q}', f'Foot{s}_{q}', kp); w.P[f'Foot{s}_{q}'] = V3(s * .262, .125, .330 if q == '1' else -.290); beinchen(w, f'Leg{s}_{q}', f'Knie{s}_{q}', f'Foot{s}_{q}')
    g.kette('Body', [(0, .600, -.42, .150), (0, .605, -.20, .165), (0, .600, .05, .195), (0, .630, .27, .225)], T, sx=.98); g.ei('Body', (0, .47, .30), (.165, .17, .165), D); g.kette(['Body', 'Head'], [(0, .68, .28, .200), (0, .76, .42, .185), (0, .80, .50, .170)], T)
    g.ei('Head', (0, .815, .565), (.205, .155, .165), T); g.ei('Head', (0, .885, .555), (.120, .070, .12), H, k=.03); g.kette('Head', [(0, .785, .66, .118), (0, .755, .80, .086), (0, .750, .885, .070)], H, sx=1.10, k=.025); g.kette('Jaw', [(0, .668, .58, .078), (0, .640, .74, .056), (0, .645, .855, .040)], D, sx=1.30, k=.014)
    for s in (1, -1):
        g.ei('Head', (s * .150, .745, .555), (.075, .080, .11), T, k=.03); g.kette('Head', [(s * .035, .842, .725, .026), (s * .110, .893, .685, .034), (s * .165, .935, .600, .018)], D, k=.012)   # Wange, Brauenwulst
        E = f'Ohr{s}'; se = (1, 0, -s * .3); g.kette(E, [(s * .120, .900, .520, .082), (s * .165, 1.03, .490, .066), (s * .225, 1.215, .450, .005)], [T, D], sy=.42, seite=se, k=.03); g.kette(E, [(s * .128, .945, .562, .050), (s * .172, 1.045, .522, .040), (s * .214, 1.150, .480, .004)], D, sy=.5, seite=se, k=.010, op=1)
        for z, y, l, dy in ((.48, .70, .17, -.05), (.50, .80, .18, .03), (.52, .64, .13, -.07)): g.kette('Head', [(s * .15, y, z, .050), (s * (.15 + l * .55), y + dy, z - l * .8, .005)], T, k=.025)
        for zz, q in ((.301, '1'), (-.301, '-1')):
            L, F = f'Leg{s}_{q}', f'Foot{s}_{q}'; hint = q == '-1'; fx, fz = s * .262, w.P[F][2]
            if hint: g.ei(L, (s * .165, .575, -.335), (.105, .170, .150), T, (16, 0, s * 4)); g.kette([L, f'Knie{s}_{q}'], [(s * .205, .50, -.31, .105), (s * .245, .345, -.215, .072), (s * .262, .240, -.330, .052), (s * .262, .135, -.300, .050)], [T, T, D])
            else: g.ei(L, (s * .175, .585, .295), (.105, .170, .125), T, (-10, 0, s * 4)); g.kette([L, f'Knie{s}_{q}'], [(s * .205, .49, .30, .096), (s * .245, .325, .270, .066), (s * .262, .145, .325, .054)], [T, D])
            g.ei(F, (fx, .070, fz + .045), (.080, .056, .095), D, k=.025)
            for i, dx in enumerate((-.056, -.019, .019, .056)): g.ei(F, (fx + dx, .042, fz + .120 + (.016 if i in (1, 2) else 0)), (.0225, .034, .040), D, k=.008)
    g.kette(['Tail0', 'Tail1', 'Tail2'], [(0, .625, -.50, .075), (0, .605, -.66, .110), (0, .700, -.85, .100), (0, .860, -.96, .012)], [T, T, D], k=.04)
    def malen(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 9, 9, 3); C = misch(C, '#153231', .7 * maske(N[:, 1] + .3 * n, .45, .95) * maske(z, .45, .2)); C = misch(C, '#7fae94', .6 * maske(-N[:, 1] + .3 * n, .35, .85) * maske(y, .5, .42) * maske(y, .33, .40)); C = misch(C, B, .9 * maske(z, .67, .75) * maske(y + .012 * n - .10 * maske(z, .80, .68), .772, .738)); C = misch(C, '#0b1a19', maske(z, .895, .925) * maske(y, .735, .752) * .9); C = misch(C, '#7a2438', .8 * maske(np.abs(y - .695), .02, .008) * maske(z, .70, .76))
        for s in (1, -1): d = np.linalg.norm((P - [s * .100, .838, .705]) * [.85, 1.6, .7], axis=1); C = misch(C, '#0a1614', maske(d, .080, .055)); C = misch(C, '#3c7a52', .8 * maske(np.linalg.norm((P - [s * .165, 1.02, .52]) * [1, .55, 1.4], axis=1), .075, .035) * maske(N[:, 2], .3, .6))
        s = np.sin(z * 34 + 3.5 * n + 5 * y); return C * (1 + .24 * (s * maske(y, .42, .5) * maske(z, .5, .35))[:, None])   # Streifen
    g.malen.append(malen); r = S.rng
    for i, (z, y, R, l, m, kn) in enumerate(((.450, .790, .190, .27, 9, 'Head'), (.345, .735, .200, .31, 10, 'Body'), (.215, .675, .205, .29, 9, 'Body'), (.09, .640, .190, .23, 7, 'Body'))):   # Blättermähne
        for a in np.radians(np.linspace(-122, 122, m) + (i % 2) * 9): d = V3(np.sin(a), np.cos(a), 0); p = V3(0, y, z) + d * R * .84; w.teil(blatt3(p, norm(d * .72 + V3(0, .02, -.85)), norm(d * .9 + V3(0, 0, .42)), l * r.uniform(.85, 1.15), l * .46, GR if r.random() < .6 else '#2c7a44', GH, 'spitz', 4, .30, .20), kn)
    for i, z in enumerate(np.linspace(.06, -.44, 5)): h = (.17, .21, .20, .16, .12)[i]; p = V3(0, .755 - .006 * i, z); w.teil(dorn(p, p + V3(0, h, -h * .62), .036, '#1d5a34', '#d4f47a', (0, .08, -.10), 7, 5, 'rinde'), 'Body'); [w.teil(dorn(p + V3(s * .070, -.032, -.05), p + V3(s * (.075 + h * .30), h * .50, -.05 - h * .50), .022, '#1d5a34', '#b4e460', (s * .05, .05, 0), 6, 4, 'rinde'), 'Body') for s in (1, -1)]
    for i, a in enumerate(np.linspace(-70, 70, 5)): d = V3(np.sin(np.radians(a)), .92, -.30); w.teil(blatt3((d[0] * .035, .815, -.935), d, V3(d[0] * .3, .25, 1), .265 - abs(a) * .0010, .105, GR, '#dcf674', 'lanze', 4, .22, -.10), 'Tail2')
    for i in range(8): a = i * 2.4; d = V3(np.cos(a), np.sin(a) * .7 + .1, 0); p = V3(0, .645 + .024 * i, -.70 - .028 * i) + d * .085; w.teil(blatt3(p, norm(d * .5 + V3(0, .55, -.72)), d, .15, .072, GR, GH, 'spitz', 3, .25, .12), 'Tail1' if i < 5 else 'Tail2')
    for s in (1, -1):
        kristallauge(w, 'Head', (s * .102, .836, .708), .036, (s * .42, .06, .90), (1.55, .66), 24); w.teil(blatt3((s * .030, .862, .735), (s * .80, .42, -.42), (s * .1, .75, .65), .235, .072, GR, '#7cc850', 'lanze', 5, .28, .10), 'Head')   # Blattbraue
        for y, z, dx, dy, l in ((.80, .50, 1, .22, .20), (.735, .50, 1, -.10, .21), (.68, .52, .85, -.42, .17)): w.teil(blatt3((s * .165, y, z), (s * dx, dy, -.55), (s * .35, .5, .8), l, .085, GR, GH, 'spitz', 4, .28, .15), 'Head')
        w.teil(blatt3((s * .138, .930, .570), (s * .36, .92, -.14), (0, .12, 1), .185, .058, '#4a9a3c', '#c8f060', 'spitz', 4, .20, .05), f'Ohr{s}')
        for q in ('1', '-1'):
            F, L = f'Foot{s}_{q}', f'Knie{s}_{q}'; fz = w.P[F][2]; z0 = -.318 if q == '-1' else .315; w.teil(reif((s * .262, .195, z0), (0, 1, -.12 if q == '-1' else -.25), .056, .060, .016, '#c4e85a', 12, 1.0, 'blatt'), L)
            for i, dx in enumerate((-.056, -.019, .019, .056)): p = V3(s * .262 + dx, .050, fz + .148 + (.016 if i in (1, 2) else 0)); w.teil(dorn(p, p + V3(dx * .1, -.042, .072), .0155, '#d8c8a8', '#fffaf0', (0, .20, 0), 6, 4, 'weiss'), F)
            p = V3(s * .262, .315 if q == '-1' else .30, -.245 if q == '-1' else .225); w.teil(dorn(p, p + V3(s * .02, .045, -.110), .022, '#1d5a34', '#c8ee70', (0, .05, 0), 5, 3, 'rinde'), L)
        for z, x, l in ((.850, .052, .085), (.80, .068, .034), (.76, .076, .030), (.72, .082, .026)): w.teil(dorn((s * x, .722, z), (s * x * .96, .722 - l, z + .006), l * .20 + .004, '#efe2c4', '#fffdf4', (s * .04, 0, .08), 6, 3, 'weiss'), 'Head')
        for z, x, l in ((.830, .034, .060), (.79, .048, .028), (.75, .056, .026)): w.teil(dorn((s * x, .672, z), (s * x * 1.05, .672 + l, z + .004), l * .20 + .004, '#efe2c4', '#fffdf4', (0, 0, .05), 6, 3, 'weiss'), 'Jaw')
    w.teil(blatt3((0, .688, .60), (0, .04, 1), (0, 1, 0), .235, .085, '#a02038', '#f05a68', 'rund', 6, .14, -.02, .05, 'weiss'), 'Jaw'); w.teil(kugelteil((0, .785, .938), (.050, .036, .034), '#101416', 12), 'Head'); a, b = stein((0, .925, .672), (0, .52, .86), (0, 1, 0), .030, .056, .024, KR, GOLD); w.teil(a, 'Head', glut='#48dff0'); w.teil(b, 'Head'); w.fokus((0, .82, .70), .26, 1.6)
    wolf_bewegung(w); return mimik.mimik(w, kiefer=0, lider=mimik.lider(w, '#24544c', auf=36))


@wesen('BrambleSpider', 'Dornenspinne')
def spinne():
    w = Wesen('BrambleSpider', 'Dornenspinne', f'{ALT}/BrambleSpider.json', 1.0, (11000, 3300), 1024, 3, 0.012); g = w.g('leib', 'chitin'); T, D, H, B = '#1f6048', '#0f3a30', '#3f9a5c', '#4a1c34'
    w.knochen('Blume', 'Body', (0, .66, -.30), (170, 9, 0)); w.spitze = {'Blume': V3(0, .22, 0)}
    g.ei('Body', (0, .475, -.32), (.275, .235, .345), T, (-8, 0, 0)); g.ei('Body', (0, .56, -.30), (.20, .165, .26), H, None, .05); g.ei('Body', (0, .400, .03), (.215, .160, .205), T); g.ei('Head', (0, .375, .27), (.190, .155, .165), T, None, .025); g.ei('Head', (0, .46, .25), (.125, .070, .125), H, k=.03); g.kette('Body', [(0, .42, -.62, .090), (0, .36, -.72, .035)], D)
    for s in (1, -1): g.ei('Head', (s * .100, .290, .355), (.070, .065, .070), D, k=.02); g.kette('Head', [(s * .035, .425, .405, .022), (s * .115, .462, .375, .030), (s * .175, .470, .290, .016)], D, k=.012)
    beine = w.g('beine', 'chitin', mass=.6, anteil=1.25); w.fuss = []
    for i, z in enumerate((.176, .015, -.145, -.306)):
        for n, s in (('L', -1), ('R', 1)):
            b, kn = f'Bug{i}{n}', f'Knie{i}{n}'; a = V3(s * .19, .385, z); K = V3(s * (.60, .70, .70, .60)[i], (.80, .86, .86, .82)[i], (.52, .16, -.24, -.62)[i]); E = V3(s * (.76, .955, .955, .77)[i], .008, (.76, .22, -.34, -.80)[i]); w.knochen(kn, b, K); w.fuss.append(beinchen(w, b, kn, tuple(E), None, (0, 1, 0))); m1 = a * .45 + K * .55 + V3(0, .045, 0); u = K * .62 + E * .38 + V3(s * .02, .03, 0); v = K * .56 + E * .44 + V3(s * .02, .02, 0)
            g.kette(b, [(*a, .058), (*(a * .8 + K * .2), .050)], B, k=.03); beine.kette(b, [(*(a * .9 + K * .1), .046), (*m1, .050), (*K, .036)], [B, B], k=.02); beine.ei(kn, K, (.052, .050, .052), T, k=.02); beine.kette(kn, [(*K, .044), (*(K * .8 + u * .2), .056), (*u, .040)], H, k=.02); beine.kette(kn, [(*v, .046), (*(v * .55 + E * .45), .032), (*E, .004)], B, k=.012)
            ax = norm(u - v); w.teil(reif(u * .5 + v * .5, ax, .040, .040, .016, GOLD, 12), kn); w.teil(reif(v * .84 + E * .16, norm(v - E), .037, .024, .012, GOLD, 10), kn)
            for t, h in ((.22, .070), (.50, .060), (.78, .045)): p = a * (1 - t) + K * t + V3(0, .045 * 4 * t * (1 - t) + .036, 0); w.teil(dorn(p, p + V3(s * .03, h, 0), .013, '#5a2440', '#e8a860', (0, .05, 0), 5, 3), b)
            for t in (.28, .62): p = v * (1 - t) + E * t; q = norm(np.cross(ax, [0, 0, 1])) * s; q = q if q[1] > 0 else -q; w.teil(dorn(p, p + q * .055 + V3(0, .02, 0), .011, '#5a2440', '#e8a860', (0, .05, 0), 5, 3), kn)
            d = norm(K - a) * .6 + V3(0, .7, 0); w.teil(blatt3(K + V3(0, .03, 0), d, V3(s * .2, .5, -.8), .115, .055, GR, GH, 'spitz', 4, .25, .15), kn); w.teil(blatt3(K + V3(0, .02, 0), V3(s * .8, .1, .35), V3(0, 1, 0), .10, .05, GR, GH, 'spitz', 4, .25, .3), kn)
    def malen(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 9, 9, 3); C = misch(C, D, .7 * maske(-N[:, 1] + .2 * n, .2, .7)); q = S3.zellen(P * [1, 1, .8], 7.5, 3); C = misch(C, '#7ac85c', .55 * maske(q[:, 0], .26, .16) * maske(y, .52, .60) * maske(z, -.02, -.08)); C = misch(C, '#0c2a26', .8 * maske(np.abs(np.sin(z * 13 + .5 * np.abs(x) * 9 + .6 * n)), .20, .06) * maske(z, -.05, -.10) * maske(y, .36, .42)); C = misch(C, '#0a1c1a', maske(np.linalg.norm((np.c_[np.abs(x), y, z] - [.092, .400, .410]) * [.9, 1.3, .8], axis=1), .078, .055)); return C
    g.malen.append(malen)
    for s in (1, -1):
        w.auge('Head', (s * .088, .396, .405), .040, (s * .32, .10, .94), '#ffd83a', '#5a1808', '#fff6b8', gross=1.8, pup=.34, schlitz=.45, form=(1.25, .80), neig=18, platt=.7, glut='#ffc830')
        for x, y, z, r_ in ((.150, .455, .355, .020), (.055, .478, .372, .020), (.172, .400, .345, .015)): w.auge('Head', (s * x, y, z), r_, (s * .5, .4, .8), '#ffe25a', '#6a2008', '#fff6b8', gross=2.2, pup=.3, glut='#ffc830', licht=False)
        w.teil(dorn((s * .150, .345, .355), (s * .062, .120, .470), .042, '#d8c090', '#fff8e8', (s * .20, .02, .16), 9, 7, 'weiss', .7), f'Claw{s}'); w.teil(reif((s * .158, .330, .375), (-s * .1, -1, .35), .040, .028, .010, GOLD, 12), f'Claw{s}')
        for i, (z, h) in enumerate(((-.08, .15), (-.22, .20), (-.37, .20), (-.52, .15))): p = V3(s * (.185, .215, .205, .150)[i], (.575, .61, .60, .55)[i], z); w.teil(dorn(p - V3(s * .02, .03, 0), p + V3(s * h * .62, h * .90, -.05), .040, '#8a3a1c', '#ffcf7a', (-s * .06, .04, 0), 8, 5), 'Body')
        for i, z in enumerate((-.13, -.30, -.46)): w.teil(blatt3((s * .235, .50, z), (s * .75, .10, -.60), (s * .5, .8, .1), .17, .085, GR, GH, 'spitz', 4, .25, .22), 'Body')
    c = V3(0, .690, -.30)
    for k, (m, l, b, au, co, ch) in enumerate(((7, .215, .135, .22, '#a81830', '#ff5a3a'), (7, .165, .110, .62, '#c82a2e', '#ff8a4a'), (5, .105, .070, 1.25, '#e0502a', '#ffb060'))):
        for i in range(m): a = TAU * (i + .5 * k) / m; d = V3(np.cos(a), au, np.sin(a)); w.teil(blatt3(c + d * [.03, .02, .03], d, V3(-np.cos(a) * au, 1, -np.sin(a) * au), l, b, co, ch, 'oval', 4, .22, -.12, .03, 'bluete'), 'Blume')
    w.teil(kugelteil(c + V3(0, .055, 0), (.052, .042, .052), '#ffd24a', 12, 'bluete'), 'Blume', glut='#7a5410')
    for i in range(9): a = i * 2.4; w.teil(kugelteil(c + V3(np.cos(a) * .032, .090, np.sin(a) * .032), .012, '#fff0a0', 6), 'Blume')
    for i in range(6): a = TAU * i / 6 + .3; d = V3(np.cos(a), .12, np.sin(a)); w.teil(blatt3(c + d * [.05, 0, .05] - V3(0, .015, 0), d, (0, 1, 0), .23, .10, GR, GH, 'spitz', 4, .2, .25), 'Blume')
    w.fokus((0, .40, .36), .20, 1.7); spinne_bewegung(w); return mimik.mimik(w, kiefer=0, lider=mimik.lider(w, '#2f6a4c', auf=40, welche=lambda p, r: r > .03))


def bein(w, leib, stiefel, s, b, hose, schuh, x, hk, r=(.062, .050), mitte=0.0):
    """Kurzes Bein mit Stulpenstiefel: b = (Leg, Knee, Foot)."""
    L, K, F = (w.P[q] for q in b); leib.kette([b[0], b[1]], [(*(L + V3(0, .02, 0)), r[0]), (*K, r[1]), (*(K * .4 + F * .6), r[1] * .95)], hose); f = hk
    stiefel.kette(b[1], [(*(K * .62 + F * .38), .066 * f), (*(K * .25 + F * .75), .060 * f)], schuh, k=.03); stiefel.kette(b[2], [(F[0], F[1] + .012 * f, F[2], .062 * f), (F[0], .056 * f, F[2] + .012, .060 * f), (F[0] + s * .006, .046 * f, F[2] + .085 * f, .056 * f)], schuh, sx=1.08, k=.03); stiefel.quader(b[2], (F[0] + s * .003, .012 * f, F[2] + .036 * f), (.062 * f, .012 * f, .100 * f), .012 * f, '#1c1210', k=.006)
    return K * .60 + F * .40


@wesen('SporeDuelist', 'Pilzfechter')
def pilz():
    w = Wesen('SporeDuelist', 'Pilzfechter', f'{ALT}/SporeDuelist.json', 1.05, (11500, 3400), 1024, 3, 0.022); CR, RO, GN, BR = '#f0e2c4', '#e8302a', '#2f8a5a', '#7a3a26'
    w.knochen('Hut', 'Head', (0, .815, 0), (190, 9, 0)); w.knochen('Schal', 'Body', (0, .600, -.150), (90, 6, 1.5)); w.knochen('Schal2', 'Schal', (.02, .50, -.215), (80, 5, 1.5)); w.spitze = {'Hut': V3(0, .30, 0), 'Schal2': V3(.02, -.11, -.04)}
    g = w.g('leib', 'haut'); k = w.g('kleid', 'stoff', anteil=.9); h = w.g('hut', 'haut', anteil=1.1, amp=1.6); st = w.g('stiefel', 'leder', anteil=.6); w.haut = 'leib'
    g.ei('Head', (0, .710, 0), (.200, .165, .185), CR); g.ei('Head', (0, .660, .01), (.165, .110, .160), CR); g.ei('Head', (0, .728, .235), (.150, .098, .115), CR, None, .02, 1); g.ei('Head', (0, .665, .175), (.030, .022, .026), '#fff4dc', k=.012)
    for s in (1, -1):
        A, E = f'Arm{s}', f'Elbow{s}'; a, e = w.P[A], w.P[E]; ha = V3(-.268, .488, .125) if s < 0 else V3(.262, .485, .110); g.kette([A, A, E], [(s * .105, .570, 0, .052), (*a, .050), (*e, .040), (*(e * .4 + ha * .6), .036)], CR, k=.02); st.kette(E, [(*(e * .75 + ha * .25), .047), (*(e * .25 + ha * .75), .050)], BR, k=.01)
        g.ei(E, ha, (.044, .042, .046), CR, k=.015); g.kette(E, [(*(ha + V3(-s * .02, .015, .025)), .018), (*(ha + V3(-s * .035, .030, .045)), .015)], CR, k=.01); p = bein(w, g, st, s, (f'Leg{s}', f'Knee{s}', f'Foot{s}'), CR, BR, s * .09, 1.0); w.teil(reif(p + V3(0, .012, 0), (0, 1, .12), .060, .030, .014, GOLD, 16), f'Knee{s}'); w.teil(reif(e * .72 + ha * .28, norm(e - ha), .043, .018, .010, GOLD, 12), E)
        for q in (.35, .7): F = w.P[f'Foot{s}']; w.teil(kugelteil((F[0] + s * .056, .06 + .05 * q, F[2] + .02), (.008, .012, .012), GOLD, 6, 'metall'), f'Foot{s}')
    k.kette('Body', [(0, .580, 0, .125), (0, .455, 0, .146), (0, .335, .004, .176)], GN, sx=1.0, sy=.88, seite=(1, 0, 0)); k.quader('Body', (0, .10, 0), (.30, .195, .30), .01, GN, None, .012, 1)
    for s in (1, -1): k.ei(f'Arm{s}', (s * .150, .575, 0), (.072, .066, .070), GN, (0, 0, -s * 28), .02)
    k.kette('Body', [(0, .612, 0, .115), (0, .598, 0, .128)], '#1d5e48', sx=1.1, sy=1.0, k=.008); k.ei('Body', (0, .598, .02), (.158, .034, .150), '#1d5e48', (8, 0, 0), .012); k.kette(['Schal', 'Schal2'], [(0, .590, -.130, .045), (.02, .50, -.200, .052), (.04, .385, -.250, .040)], '#1d5e48', sx=1.0, sy=.30, k=.015)
    h.ei('Hut', (0, .862, -.005), (.372, .268, .352), RO, (-3, 0, 0)); h.ei('Hut', (0, .690, -.005), (.46, .165, .44), RO, None, .035, 1); h.ei('Hut', (0, .830, 0), (.190, .050, .180), CR, None, .03)
    def hutfarbe(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 6, 9, 3); a = np.arctan2(z, x); r_ = np.hypot(x, z); u = maske(-N[:, 1], .05, .30); C = misch(C, '#ff6a3c', .75 * maske(y + .03 * n, .97, 1.09)); C = misch(C, '#a81428', .8 * maske(y + .025 * n, .945, .875)); C = misch(C, '#ffe4c0', u); return C * (1 - .42 * u * (.5 + .5 * np.cos(a * 46)) * maske(r_, .16, .20) * maske(r_, .36, .33))[:, None]
    h.malen.append(hutfarbe)
    def hutfein(P, g): x, y, z = P.T; a = np.arctan2(z, x); u = maske(-y, -.862, -.838); n = S3.nz(P, 6, 3, 3); return .006 * u * np.cos(a * 46) + .004 * n * (1 - u), (1 + .10 * n)[:, None]
    h.fein = hutfein
    for i in range(17):   # Warzen
        a, t = i * 2.39996 + .5, .10 + .84 * ((i + .5) / 17) ** .8; ph = t * np.pi / 2; q = V3(np.sin(ph) * np.cos(a), np.cos(ph), np.sin(ph) * np.sin(a)); p = V3(0, .862, -.005) + q * [.372, .268, .352]; n = norm(q / [.372, .268, .352]); R = (.040, .030, .036, .025)[i % 4]; w.teil(richten(kugel(1, 11 / S.q, 'weiss', '#f6ead2').s_(R, R * .48, R * (.85 + .3 * (i % 3) / 2)), p - n * .004, n), 'Hut')
    def gesicht(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 12, 9, 3); m = maske(np.sqrt((x / .160) ** 2 + ((y - .724) / .094) ** 2) + .05 * n, 1.02, .90) * maske(z, .04, .09); C = misch(C, '#2a1420', m); C = misch(C, '#d8bf98', .45 * maske(n, .1, .7) * (1 - m)); return misch(C, '#f0a080', .35 * maske(np.linalg.norm((np.c_[np.abs(x), y, z] - [.135, .640, .12]), axis=1), .05, .01))
    g.malen.append(gesicht)
    for s in (1, -1): w.auge('Head', (s * .070, .728, .130), .042, (s * .04, 0, 1), '#ffd23a', '#6a2408', '#fff6b0', gross=1.9, pup=.32, schlitz=.55, form=(1.05, .92), neig=10, platt=.75, glut='#ffc428'); w.teil(blatt3((s * .022, .770, .150), (s * .95, .22, -.12), (0, .5, .8), .110, .030, '#4a2434', '#6a3040', 'spitz', 4, .1, .1), 'Head')
    w.teil(reif((0, .418, .002), (0, 1, 0), .158, .046, .016, '#6a3020', 22, .885, 'leder', False), 'Body'); w.teil(stein((0, .418, .158), (0, 0, 1), (0, 1, 0), .036, .040, .014, '#ffd66a', GOLD, .3)[1], 'Body'); w.teil(stein((0, .418, .158), (0, 0, 1), (0, 1, 0), .030, .034, .016, '#f8c44a')[0], 'Body')
    for s, a_ in ((1, 62), (-1, 118)): a = np.radians(a_); w.teil(quader(.050, .056, .026, 'leder', .008, 1, '#8a4a2c').r(0, 90 - a_, 0).t(np.cos(a) * .176, .392, np.sin(a) * .156), 'Body')
    w.teil(platte(np.array([(.028, .030), (-.028, .030), (-.030, -.012), (0, -.040), (.030, -.012)]), .010, .003, 'samt', '#3aa06a').t(0, .520, .130), 'Body')
    # Säbel (rechte Hand) und Schild (linker Arm)
    h0 = V3(-.271, .491, .135); t = norm(V3(-.52, .84, .10)); q = V3(-.545, .960, .185); Q = basis(t, (0, 0, 1)); m = lambda x: x.mat(Q).t(*h0); L = .475
    kl = platte(np.array([(-.026, .035), (.026, .035), (.036, .20), (.034, .34), (.018, .43), (-.012, L), (-.030, .36), (-.034, .20)]), .014, .006, 'metall', '#d2dce0').verlauf('#a8b8c0', '#f4fbff'); w.teil(m(kl), 'Weapon'); w.teil(m(platte(np.array([(-.005, .05), (.005, .05), (.008, .24), (.002, .37), (-.006, .24)]), .018, .003, 'metall', '#8fa4ae')), 'Weapon'); w.teil(m(rohr([(0, -.075, 0), (0, .03, 0)], .0135, 10, 'leder', '#5a2a1c')), 'Weapon'); w.teil(m(rohr(spline([(-.078, .052, 0), (-.045, .030, 0), (0, .028, 0), (.045, .030, 0), (.078, .052, 0)], 3), lambda t: .013 + .006 * np.cos(t * TAU) ** 2, 9, 'metall', GOLD)), 'Weapon'); w.teil(m(kugelteil((0, -.085, 0), .021, GOLD, 10, 'metall')), 'Weapon'); [w.teil(m(kugelteil((x, .056, 0), .015, GOLD, 8, 'metall')), 'Weapon') for x in (-.082, .082)]
    for z in (1, -1): a, b = stein((0, .030, .015 * z), (0, 0, z), (0, 1, 0), .017, .024, .010, KR, GOLD); w.teil(m(a), 'Weapon', glut='#48dff0'); w.teil(m(b), 'Weapon')
    n = norm(V3(.40, .02, .92)); c = V3(.292, .500, .170); Q2 = basis(n, (0, 1, 0)); m2 = lambda x: x.mat(Q2).t(*c); w.teil(m2(dreh([(.150, -.010), (.158, .0), (.150, .012), (.10, .026), (.05, .034), (0, .036)][::-1], 30, 'eiche', '#c8764a', laengs=False).f('#c89070')), 'Elbow1'); w.teil(m2(dreh([(0, -.012), (.152, -.012)], 24, 'eiche', '#8a5a40')), 'Elbow1'); w.teil(m2(dreh([(.142, .010), (.150, .024), (.164, .024), (.170, .008), (.168, -.012), (.150, -.018)], 30, 'metall', GOLD)), 'Elbow1'); w.teil(m2(dreh([(.044, .030), (.052, .044), (.064, .042), (.070, .026)], 22, 'metall', GOLD)), 'Elbow1')
    for i in range(8): a = TAU * i / 8; w.teil(m2(kugelteil((np.cos(a) * .110, .024, np.sin(a) * .110), (.010, .007, .010), GOLD, 6, 'metall')), 'Elbow1')
    a, b = stein(c + n * .036, n, (0, 1, 0), .024, .036, .016, KR, None); w.teil(a, 'Elbow1', glut='#48dff0'); w.fokus((0, .73, .13), .20, 1.55)
    pilz_bewegung(w); return mimik.mimik(w, kiefer=0, lider=mimik.lider(w, '#4a2436', auf=44))


@wesen('GroveSpirit', 'Waldgeist')
def geist():
    w = Wesen('GroveSpirit', 'Waldgeist', f'{ALT}/GroveSpirit.json', 1.5, (11500, 3400), 1024, 3, 0.03); HZ, DK, BR = '#f2dfb4', '#2c1620', '#8a4a30'
    w.knochen('Rock1', 'Body', (0, .43, -.01), (70, 6, .6)); w.knochen('Rock2', 'Rock1', (0, .24, -.01), (55, 5, .6)); [w.knochen(f'Maehne{s}', 'Head', (s * .20, 1.02, -.02), (120, 8, 0)) for s in (1, -1)]; [w.knochen(f'Hand{s}', f'Arm{s}', (s * .46, .575, .06), (130, 8, 0)) for s in (1, -1)]; w.spitze = {'Rock2': V3(0, -.24, 0), 'Maehne1': V3(.30, .02, 0), 'Maehne-1': V3(-.30, .02, 0), 'Hand1': V3(.2, .05, 0), 'Hand-1': V3(-.2, .05, 0)}
    m = w.g('maske', 'rinde', amp=.42, anteil=1.1); k = w.g('kern', 'rinde', amp=.8, anteil=.9); w.haut = 'kern'
    # Maske: breite Stirn, spitzes Kinn, Augenschlitze als Mulden
    m.kette('Head', [(0, 1.245, .085, .265), (0, 1.02, .145, .200), (0, .82, .205, .085), (0, .665, .215, .014)], HZ, sx=1.12, sy=.42, k=.05)
    for s in (1, -1): m.kette('Head', [(s * .14, 1.255, .10, .10), (s * .285, 1.345, .085, .055), (s * .375, 1.435, .055, .006)], HZ, sy=.55, k=.04); m.kette('Head', [(s * .05, 1.070, .270, .026), (s * .16, 1.135, .235, .034), (s * .275, 1.215, .165, .014)], '#e0c48c', k=.02); m.ei('Head', (s * .165, 1.005, .255), (.120, .044, .055), DK, (0, s * 28, s * 25), .02, 1); m.kette('Head', [(s * .10, .90, .225, .030), (s * .20, .985, .170, .026)], HZ, k=.03)
    m.ei('Head', (0, 1.63, .10), (.330, .275, .40), HZ, None, .03, 1)
    m.kette('Head', [(0, 1.10, .245, .034), (0, .90, .262, .024), (0, .78, .245, .010)], HZ, k=.03)
    k.ei('Head', (0, 1.09, -.05), (.265, .285, .185), DK); k.kette('Body', [(0, .86, -.02, .115), (0, .66, 0, .150), (0, .44, 0, .125)], '#1c4a34', sy=.8); k.kette(['Rock1', 'Rock2'], [(0, .46, -.005, .115), (0, .25, -.01, .080), (0, .10, -.01, .02)], '#1c4a34', sy=.85)
    for s in (1, -1):
        A, Hd = f'Arm{s}', f'Hand{s}'; k.kette([A, A, Hd], [(s * .10, .680, .0, .048), (s * .235, .665, .02, .046), (s * .405, .565, .055, .036), (s * .600, .605, .095, .030)], BR, k=.02); [k.kette(Hd, [(s * .585, .605, .092, .022), (s * (.64 + dx), .605 + dy, .11 + dz, .009)], BR, k=.012) for dx, dy, dz in ((.04, .07, .02), (.055, .0, .05), (.02, -.05, .04))]
        def ast(P, r0, r1, seg=4, n=8): A_ = spline([(s * x, y, z) for x, y, z in P], seg); t_ = rohr(A_, lambda t: r0 * (1 - t) + r1 * t, n / S.q, 'rinde', '#ffffff', skal=.8); q = maske(t_.P[:, 1], 1.30, 1.66); t_.C = t_.C * (lin('#7a4630') * (1 - q[:, None]) + lin('#e8a85c') * q[:, None]); w.teil(t_, 'Head')
        ast(((.17, 1.27, -.03), (.30, 1.345, -.05), (.47, 1.42, -.04), (.60, 1.53, -.01), (.685, 1.645, .02)), .052, .010, 4, 10)
        for P, r_ in ((((.30, 1.345, -.05), (.315, 1.44, -.06), (.285, 1.56, -.05)), .030), (((.48, 1.425, -.04), (.50, 1.52, -.06), (.555, 1.655, -.07)), .028), (((.56, 1.49, -.02), (.66, 1.505, .02), (.735, 1.55, .06)), .022), (((.40, 1.39, -.045), (.42, 1.35, .03), (.44, 1.37, .10)), .018)): ast(P, r_, .005, 3, 7)
        for i, (x, y, z, dx, dy, l) in enumerate(((.70, 1.64, .02, .4, .8, .15), (.655, 1.62, .02, -.5, .8, .12), (.735, 1.55, .06, .9, .1, .13), (.555, 1.65, -.07, .1, 1, .12), (.44, 1.37, .10, .4, -.5, .12), (.285, 1.56, -.05, -.4, .8, .11))): w.teil(blatt3((s * x, y - .02, z), (s * dx, dy, .1), (0, .1, 1), l, l * .5, GR, GH, 'oval', 4, .2, .15), 'Head')
        r = S.rng
        for ring, (R0, l, n_, z, c0, c1) in enumerate(((.19, .40, 6, -.02, '#2f7a34', '#b8e85a'), (.17, .31, 6, .03, GR, '#7cc84a'), (.20, .44, 5, -.09, '#174a2c', '#4a9a3c'))):   # Blättermähne
            for i in range(n_): a = np.radians(-52 + 104 * (i + .5 * (ring % 2)) / (n_ - 1 + .5)); d = V3(s * np.cos(a), np.sin(a), 0); p = V3(0, 1.05, z) + d * [R0 * 1.15, R0 * 1.25, 0]; w.teil(blatt3(p, d + V3(0, 0, -.22 - .1 * ring), V3(-d[0] * .2, .15, 1), l * r.uniform(.88, 1.1) * (1 - .25 * abs(np.sin(a)) ** 2), .135, c0, c1, 'spitz', 5, .22, .16), f'Maehne{s}')
        for i, (dx, dy, dz, l) in enumerate(((.9, .32, .1, .20), (.8, -.30, .2, .18), (.45, .75, .5, .15), (.35, -.7, .3, .14))): w.teil(blatt3((s * .60, .605, .095), (s * dx, dy, dz), (0, .6, .8), l, l * .45, GR, GH, 'spitz', 4, .22, .18), Hd)
        kr = kristall(.046, .185, 6, 'atlas', KR, .42, .7).t(s * .625, .80, .11); w.teil(kr, Hd, glut='#40d8ec'); w.teil(blatt3(np.repeat([[s * .625, .705, .11]], 4, 0), [(np.cos(a) * .6, .75, np.sin(a) * .6) for a in np.arange(4) * TAU / 4 + .4], [(-np.cos(a), .5, -np.sin(a)) for a in np.arange(4) * TAU / 4 + .4], .085, .046, GR, GH, 'spitz', 3, .2, -.1), Hd)
        kristallauge(w, 'Head', (s * .168, 1.002, .218), .062, (s * .42, .05, .90), (1.62, .62), 25, platt=.45)
        z_ = spline([(s * .285, 1.16, .13), (s * .292, 1.05, .165), (s * .288, .93, .165)], 3); w.teil(rohr(z_, .0055, 5, 'seil', '#e0a050'), 'Head'); w.teil(kristall(.022, .085, 5, 'atlas', '#f0b050', .4).t(s * .288, .895, .165), 'Head'); w.teil(kugelteil((s * .288, .945, .165), .014, GOLD, 7, 'metall'), 'Head')
    a, b = stein((0, 1.225, .205), (0, .16, .98), (0, 1, 0), .055, .110, .042, KR, '#d0703a', .42); w.teil(a, 'Head', glut='#48dff0'); w.teil(b, 'Head'); a, b = stein((0, .545, .165), (0, .05, 1), (0, 1, 0), .062, .115, .05, KR, GOLD, .22); w.teil(a, 'Body', glut='#48dff0'); w.teil(b, 'Body')
    for j, (y, R, l, n_, kn, c0, c1) in enumerate(((.705, .100, .34, 9, 'Body', '#1c5a34', '#4aa03c'), (.56, .105, .34, 9, 'Rock1', '#17482e', '#3a8a3a'), (.40, .085, .33, 8, 'Rock1', '#2f7a34', '#a8dc50'), (.25, .055, .24, 6, 'Rock2', '#1c5a34', '#7cc84a'))):   # Blätterkleid
        for i in range(n_): a = TAU * (i + .5 * (j % 2)) / n_; d = V3(np.sin(a), 0, np.cos(a) * .85); w.teil(blatt3(V3(0, y, 0) + d * R * 1.15, d * .50 + V3(0, -1, 0), d + V3(0, .4, 0), l, .125, c0, c1, 'spitz', 5, .25, -.06), kn)
    w.teil(kristall(.058, .30, 6, 'atlas', KR, .3, .9).t(0, .115, -.01), 'Rock2', glut='#40d8ec')
    def bemalt(P, C, N, g):
        x, y, z = P.T; q = np.abs(x); n = S3.nz(P, 8, 9, 3); C = misch(C, '#b8864c', .55 * maske(-N[:, 2] + .2 * n, -.45, .1)); d = np.sqrt(((q - .165) / .150) ** 2 + ((y - 1.0 - (q - .165) * .47) / .062) ** 2); C = misch(C, '#2a1218', maske(d + .04 * n, 1.12, .98) * maske(z, .10, .14)); C = misch(C, '#c8542c', .85 * maske(np.abs(d - 1.42 + .03 * n), .13, .06) * maske(z, .10, .14) * maske(q, .30, .27)); C = misch(C, '#4a9a54', .75 * maske(np.abs(y - .86 + q * .9 + .008 * n), .013, .006) * maske(q, .14, .12) * maske(z, .1, .14)); return misch(C, '#4a9a54', .75 * maske(np.abs(y - .81 + q * .9 + .008 * n), .013, .006) * maske(q, .11, .09) * maske(z, .1, .14))
    m.malen.append(bemalt); w.fokus((0, 1.03, .2), .30, 1.4)
    geist_bewegung(w); return mimik.mimik(w, kiefer=0, lider=mimik.lider(w, '#2a1a12', auf=40))


@wesen('ThornScout', 'Dornenschütze')
def goblin():
    w = Wesen('ThornScout', 'Dornenschütze', f'{ALT}/ThornScout.json', 1.35, (17000, 4600), 1024, 3, 0.022); HA, HL, GN, KA, BR, DB = '#5aae3a', '#8ed04e', '#2c8250', '#1c5c40', '#7a3e28', '#3e1c24'
    [w.knochen(f'Ohr{s}', 'Head', (s * .215, 1.13, -.02)) for s in (1, -1)]; w.knochen('Feder', 'Head', (.02, 1.33, -.04), (110, 7, 0)); w.knochen('Schal', 'Body', (.05, .845, -.165), (85, 6, 1.5)); w.knochen('Schal2', 'Schal', (.09, .70, -.245), (75, 5, 1.5)); w.spitze = {'Feder': V3(.05, .16, -.10), 'Schal2': V3(.03, -.15, -.05)}
    g = w.g('leib', 'haut', amp=1.4); k = w.g('kleid', 'stoff', anteil=.9); st = w.g('stiefel', 'leder', anteil=.7); ka = w.g('kapuze', 'stoff', anteil=.9); ka.kopfstueck = (2600, 760)
    def muster(q, C, N):   # dunkle Augenhöhlen, Sommersprossen, helle Nasenspitze
        x, y, z = q.T; a = np.abs(x); d = np.hypot((a - .098) / 1.15, (y - .010) / .92); C = misch(C, '#1e5426', .62 * maske(d, .098, .060) * maske(z, .06, .12)); f = S3.zellen(q, 62, 11); C = misch(C, '#3a8230', .55 * maske(f[:, 0], .30, .12) * maske(np.hypot(a - .120, y + .050), .070, .035) * maske(z, .06, .11)); return misch(C, '#d89a5a', .34 * maske(z, .235, .310) * maske(y, .02, -.02))
    ge = mimik.kopf(w, HA, 1.0, mitte=(0, .222, .004), breit=1.12, kinn=.82, nase='kobold', nr=1.0, ohr=0, iris='#ffc21c', auge=1.12, mund=.022, mb=1.55, voll=.35, braue='#1c4a24', bd=1.35, bw=-10, bh=.004, wk=.42, wange='#d8783a', lippe='#2c6a34', schatten='#1c4a22', lidc='#3f8f34', offen=.92, hals=.080, leucht=0, muster=muster, aug=dict(schlitz=.34, pup=.44, weiss='#fff4c0')); ge.fest = 7200
    for s in (1, -1): w.teil(dorn(w.H(s * .044, -.128, .182)[:3], w.H(s * .058, -.052, .214)[:3], .0150, '#e8d8b0', '#fffdf0', (s * .16, 0, .10), 8, 5, 'weiss', .7), 'Kiefer'); ge.ei('Head', w.H(s * .030, .012, .222)[:3], (.008, .007, .006), '#7ab848', None, .006)
    ge.ei('Head', w.H(.021, -.030, .272)[:3], (.0085, .0080, .0075), '#7ab848', None, .005); ge.ei('Kiefer', w.H(-.046, -.150, .150)[:3], (.0095, .0085, .0080), '#6aa83e', None, .005)
    for s in (1, -1):
        O = f'Ohr{s}'; ge.kette(O, [(s * .195, 1.115, .0, .060), (s * .310, 1.165, -.010, .075), (s * .505, 1.255, -.040, .004)], HA, sy=.36, seite=(0, 1, 0), k=.025); ge.kette(O, [(s * .235, 1.130, .045, .034), (s * .325, 1.170, .028, .040), (s * .455, 1.232, -.010, .004)], '#c8784a', sy=.45, seite=(0, 1, 0), k=.010, op=1)
        A, E = f'Arm{s}', f'Elbow{s}'; a, e = w.P[A], w.P[E]; ha = V3(s * .372, .748, .135); g.kette([A, A, E], [(s * .15, .790, 0, .070), (*a, .066), (*e, .052), (*(e * .3 + ha * .7), .046)], HA, k=.02); st.kette(E, [(*(e * .72 + ha * .28), .060), (*(e * .15 + ha * .85), .062)], BR, k=.01); hm = w.g('haende', 'haut', anteil=1.1, vox=.0056, k=.01, amp=.5) if s == 1 else hm
        mimik.faust(w, hm, E, *(((.372, .752, .172), (-.36, .92, .10)) if s == 1 else ((-.375, .752, .165), (.20, .97, -.02))), e - ha, .056, .010 if s == 1 else .029, HA, s, kralle=('#4a5a24', '#c8c878')); hm.kette(E, [(*(ha * .8 + e * .2), .040), (*(ha + V3(0, .004, .008)), .036)], HA, k=.012)
        p = bein(w, st, st, s, (f'Leg{s}', f'Knee{s}', f'Foot{s}'), DB, BR, s * .13, 1.32, (.080, .066)); w.teil(reif(p + V3(0, .02, 0), (0, 1, .12), .080, .036, .017, GOLD, 16), f'Knee{s}'); w.teil(reif(e * .70 + ha * .30, norm(e - ha), .056, .022, .012, GOLD, 12), E); w.teil(blatt3(e * .5 + ha * .5 + V3(s * .055, 0, 0), norm(e - ha), V3(s, .1, 0), .13, .07, GR, GH, 'spitz', 4, .2, .05), E)
        q = V3(s * .285, 1.085, .02); w.teil(reif(q, (s * .2, .1, 1), .030, .010, .008, GOLD, 12), O); w.teil(dorn(q + V3(0, -.030, 0), q + V3(0, -.085, 0), .012, GOLD, '#ffe090', n=6, seg=2, stoff='metall'), O)
    def haut(P, C, N, g): return misch(C, '#3a8a34', .5 * maske(S3.nz(P, 7, 9, 3), .0, .6))
    g.malen.append(haut)
    k.kette('Body', [(0, .800, 0, .165), (0, .640, 0, .178), (0, .470, .004, .212)], GN, sy=.86, seite=(1, 0, 0)); k.quader('Body', (0, .20, 0), (.40, .215, .40), .01, GN, None, .015, 1); [k.ei(f'Arm{s}', (s * .205, .795, 0), (.092, .080, .088), GN, (0, 0, -s * 28), .02) for s in (1, -1)]
    sc = w.g('schal', 'stoff', anteil=.9, vox=.0075, k=.012, amp=.6)
    for y0, R, r_, c, n_, f0 in ((.836, .160, .040, '#b8243a', 5, 0), (.876, .142, .034, '#d8384a', 4, 1.3), (.902, .118, .024, '#c42c40', 6, 2.4)): A_ = np.linspace(0, TAU, 25); sc.kette('Body', [(np.sin(a) * R * 1.02, y0 + .012 * np.sin(n_ * a + f0) + .010 * np.cos(a), np.cos(a) * R * .92 + .008, r_ * (1 + .16 * np.sin(n_ * 2 * a + f0))) for a in A_], c, k=.006)
    sc.kette(['Schal', 'Schal2'], [(.03, .855, -.160, .046), (.08, .70, -.235, .066), (.12, .54, -.290, .058)], '#c0283c', sy=.26, k=.010); sc.malen.append(lambda P, C, N, g: C * (1 - .22 * maske(np.sin(P[:, 1] * 330 + 5 * np.arctan2(P[:, 0], P[:, 2])), .2, .9))[:, None])
    ka.ei('Head', (0, 1.145, -.025), (.262, .232, .232), KA); ka.kette('Head', [(0, 1.30, -.06, .11), (0, 1.36, -.17, .070), (.01, 1.33, -.27, .018)], KA, k=.05); ka.ei('Head', (0, 1.055, .165), (.205, .190, .215), KA, None, .02, 1); ka.ei('Head', (0, .91, 0), (.36, .110, .36), KA, None, .02, 1); [ka.ei('Head', (s * .275, 1.130, .0), (.110, .066, .085), KA, (0, 0, s * 20), .015, 1) for s in (1, -1)]
    ka.malen.append(lambda P, C, N, g: misch(C, '#44a866', .5 * maske(N[:, 1] + .3 * S3.nz(P, 6, 4, 3), .4, 1.0)))
    for i, a in enumerate(np.linspace(-78, 78, 7)): t = np.radians(a); d = V3(np.sin(t), np.cos(t), 0); w.teil(blatt3(V3(0, 1.075, .125) + d * [.205, .185, 0] + V3(0, 0, -.05 * abs(np.sin(t))), norm(d * .55 + V3(0, 0, .85) * (1 - .5 * abs(np.sin(t)))), d + V3(0, 0, -.2), .125, .082, KA, '#5ab85a', 'spitz', 4, -.2, .35), 'Head')
    for i, (dx, dz, l, c0, c1) in enumerate(((.25, -.35, .30, '#5aa83a', '#d8f47a'), (-.28, -.55, .23, GR, GH), (.62, -.60, .19, GR, GH))): w.teil(blatt3((.02, 1.335, -.04), (dx, .82, dz), (-dx * .6, .55, .75), l, l * .36, c0, c1, 'lanze', 6, .22, .10), 'Feder')
    a, b = stein((0, 1.292, .175), (0, .42, .9), (0, 1, 0), .030, .044, .018, '#ffd66a', GOLD); fest(w, 'Head', a, b)
    w.teil(reif((0, .555, .002), (0, 1, 0), .196, .058, .018, '#6a3020', 22, .87, 'leder', False), 'Body'); a, b = stein((0, .555, .192), (0, 0, 1), (0, 1, 0), .040, .044, .016, '#f8c44a', GOLD); fest(w, 'Body', a, b); w.teil(rohr(spline([(.150, .845, .075), (.03, .72, .168), (-.10, .60, .160), (-.175, .55, .06)], 3), .016, 6, 'leder', '#7a3e28'), 'Body')
    for s in (1, -1): w.teil(quader(.060, .066, .034, 'leder', .010, 1, '#8a4a2c').r(0, s * 38, 0).t(s * .150, .520, .135), 'Body')
    for a in np.linspace(0, 360, 9)[:-1]: t = np.radians(a + 20); d = V3(np.sin(t), 0, np.cos(t) * .87); w.teil(blatt3(V3(0, .525, 0) + d * .205, d * .30 + V3(0, -1, 0), d, .155, .105, KA, '#4aa05a', 'spitz', 4, .2, -.05), 'Body')
    # Köcher auf dem Rücken
    ax = norm(V3(-.45, 1, -.05)); p0 = V3(.06, .56, -.225); w.teil(richten(dreh([(0, 0), (.052, .004), (.060, .10), (.064, .30), (.056, .30), (.050, .26), (0, .26)][::-1], 14, 'leder', '#8a4a2c'), p0, ax), 'Body'); w.teil(reif(p0 + ax * .285, ax, .062, .026, .010, GOLD, 14), 'Body')
    for i in range(4): a = i * 1.7; q = p0 + V3(np.cos(a) * .026, .27, np.sin(a) * .022) + ax * .02; e = q + ax * (.15 + .02 * i); w.teil(rohr([q, e], .006, 5, 'eiche', '#c89060'), 'Body'); [w.teil(blatt3(e - ax * .015, -ax * 1.0 + V3(np.cos(b), 0, np.sin(b)) * .35, V3(-np.sin(b), .1, np.cos(b)), .075, .045, '#e8483a', '#ffb06a', 'oval', 3, .05, 0, .02, 'papier'), 'Body') for b in (a, a + 2.1, a + 4.2)]
    # Bogen (rechte Hand) und Pfeil (linke Hand)
    h0 = V3(-.375, .752, .165); t = norm(V3(.20, .97, -.02)); v = norm(V3(-.55, .10, .83)); v = norm(v - t * (v @ t)); B = [h0 + t * y + v * z for y, z in ((.535, -.105), (.46, -.120), (.30, -.045), (.10, .010), (-.10, .010), (-.30, -.045), (-.46, -.120), (-.535, -.105))]; w.teil(rohr(spline(B, 5), lambda k: .010 + .013 * np.sin(np.pi * k) ** .7, 8, 'eiche', '#d08a50', skal=.8), 'Elbow-1'); w.teil(rohr([h0 - t * .06, h0 + t * .06], .029, 9, 'leder', '#6a3020'), 'Elbow-1')
    for y in (.42, .20, -.20, -.42): w.teil(reif(h0 + t * y + v * (-.105 if abs(y) > .3 else -.017), t + v * (.35 if y < 0 else -.35), .017, .020, .008, GOLD, 9), 'Elbow-1')
    w.teil(rohr([B[0], h0 - v * .118, B[-1]], .0035, 4, 'seil', '#f4e8c8'), 'Elbow-1')
    for y, s in ((.33, 1), (-.33, -1)): p = h0 + t * y - v * .05; [w.teil(blatt3(p, t * s * .8 + v * q + V3(0, 0, .1), v + t * .2, .12, .055, GR, GH, 'spitz', 4, .2, .15), 'Elbow-1') for q in (.75, -.35)]
    h1 = V3(.372, .752, .172); t = norm(V3(-.36, .92, .10)); a0, a1 = h1 - t * .20, h1 + t * .47; w.teil(rohr([a0, a1], .0085, 6, 'eiche', '#c89060'), 'Elbow1'); Q = basis(t, (0, 0, 1)); w.teil(platte(np.array([(0, .125), (.036, .020), (.012, .030), (.010, 0), (-.010, 0), (-.012, .030), (-.036, .020)]), .016, .006, 'metall', '#d8e2e6').mat(Q).t(*(a1 - t * .01)), 'Elbow1')
    for b in np.arange(3) * TAU / 3 + .3: d = Q @ V3(np.cos(b), 0, np.sin(b)); w.teil(blatt3(a0 + t * .115, -t + d * .32, np.cross(t, d), .135, .062, '#d8302c', '#ff8a5a', 'oval', 4, .05, 0, .02, 'papier'), 'Elbow1')
    w.fokus((0, 1.06, .17), .27, 1.7); goblin_bewegung(w); return mimik.mimik(w, 62, 17)


@wesen('ForestGiant', 'Waldriese', 'Boss')
def riese():
    w = Wesen('ForestGiant', 'Waldriese', f'{ALT}/ForestGiant.json', 4.2, (24000, 7500), 2048, 2, 0.022); HO, DK, HL, MO, ML = '#94502c', '#4a2620', '#dc9650', '#2f7a34', '#7cc04a'
    [w.knochen(f'Moos{s}', f'Arm{s}', (s * 1.40, 2.90, 0), (170, 10, 0)) for s in (1, -1)]; w.knochen('Kiefer', 'Head', (0, 3.02, .46)); [w.knochen(f'Schurz{i}', 'Body', (x, 1.42, z), (60, 6, 1.2)) for i, (x, z) in enumerate(((0, .42), (0, -.42), (.50, 0), (-.50, 0)))]; w.spitze = {'Moos1': V3(.3, .5, 0), 'Moos-1': V3(-.3, .5, 0), **{f'Schurz{i}': V3(0, -.7, 0) for i in range(4)}}
    g = w.g('holz', 'rinde', amp=1.35, saum=.10); m = w.g('moos', 'moos', anteil=.28, mass=.9); k = w.g('maske', 'rinde', amp=.42, anteil=.30, mass=.7); r = S.rng
    # Rumpf: Kern und Bretter aus Rinde
    g.kette('Body', [(0, 1.42, 0, .47), (0, 1.95, .02, .60), (0, 2.50, .02, .74)], DK, sx=1.10, sy=.78, k=.15); g.ei('Body', (0, 2.66, -.02), (1.02, .36, .58), HO, None, .15)
    for i in range(15):
        a = TAU * (i + .5) / 15; d = V3(np.sin(a), 0, np.cos(a)); f = lambda y, R: (d[0] * R * 1.12, y + r.uniform(-.05, .05), d[2] * R * .80); vorn = abs(d[0]) < .30 and d[2] > 0; R1 = .60 if vorn else .66
        g.kette('Body', [(*f(1.26, .47), .080), (*f(1.60, .54), .125), (*f(2.10, R1), .150), (*f(2.52, .84), .135), (*f(2.78 + .10 * (i % 2), .80), .030)], [HO, HL if i % 3 == 0 else HO, HO], sx=1.0, sy=.62, seite=(np.cos(a), 0, -np.sin(a)), k=.035)
    g.kette(['Body', 'Head'], [(0, 2.70, .04, .34), (0, 3.02, .16, .30), (0, 3.25, .20, .30)], DK, k=.12); g.ei('Head', (0, 3.36, .16), (.46, .42, .40), HO, None, .10)
    for s in (1, -1):
        A, E, L, K_, F = f'Arm{s}', f'Elbow{s}', f'Leg{s}', f'Knee{s}', f'Foot{s}'; a, e = w.P[A], w.P[E]; hd = V3(s * 1.90, 1.02, .30)
        g.kette([A, A], [(s * .90, 2.66, 0, .36), (*a, .34), (*(a * .35 + e * .65), .245), (*e, .260)], HO, k=.10)
        for i in range(5): t_ = TAU * i / 5 + .4; o = V3(np.cos(t_) * .20, np.sin(t_) * .10, np.sin(t_) * .24); g.kette(A, [(*(a + o * .9), .10), (*((a + e) / 2 + o), .125), (*(e + o * .8), .055)], [HL if i % 2 else HO], k=.03)
        # Unterarm: dicker Stamm mit Rindenbrettern, Faust mit Fingern
        g.kette(E, [(*e, .27), (*(e * .55 + hd * .45), .37), (*hd, .35)], DK, k=.10); ax = norm(hd - e); B_ = basis(-ax, (0, 0, 1))
        for i in range(9): t_ = TAU * i / 9 + .2; o = B_ @ V3(np.cos(t_), 0, np.sin(t_)); g.kette(E, [(*(e + o * .28 - ax * r.uniform(.05, .28)), .035), (*(e * .75 + hd * .25 + o * .345), .115), (*(e * .3 + hd * .7 + o * .395), .125), (*(hd + o * .33 + ax * .06), .050)], [HO, HL if i % 3 == 0 else HO, HO], sx=1.0, sy=.7, seite=tuple(np.cross(ax, o)), k=.03)
        for i, z in enumerate((-.24, -.08, .08, .24)): q = hd + V3(s * .02, -.10, z * 1.02); g.kette(E, [(*(q + V3(s * .17, -.05, .02)), .115), (*(q + V3(s * .14, -.27, .04)), .105), (*(q + V3(-s * .08, -.33, .05)), .085)], [HL, HO], k=.03)
        g.kette(E, [(*(hd + V3(-s * .20, -.05, .26)), .110), (*(hd + V3(-s * .24, -.24, .30)), .085)], HL, k=.03)
        # Bein, Wurzelfuß
        l, kn, f_ = w.P[L], w.P[K_], w.P[F]; g.kette([L, L], [(s * .36, 1.42, 0, .30), (*l, .30), (*(kn + V3(0, .06, 0)), .235)], HO, k=.10); g.ei(K_, kn + V3(0, .03, .08), (.235, .225, .215), HL, None, .05); g.kette(K_, [(*kn, .235), (*(f_ + V3(0, .10, 0)), .285)], DK, k=.08); g.ei(F, f_ + V3(0, -.08, .10), (.33, .20, .40), DK, None, .08)
        for i in range(6): t_ = TAU * i / 6 + .5; d = V3(np.cos(t_), 0, np.sin(t_)); g.kette(K_, [(*(kn + d * .17 - V3(0, .02, 0)), .045), (*(kn * .5 + f_ * .5 + d * .27), .105), (*(f_ + d * .32 + V3(0, .02, 0)), .055)], HO, k=.03)
        for dx, l_ in ((-.24, .46), (-.02, .58), (.20, .50), (.36, .28)): g.kette(F, [(f_[0] + s * dx * .7, .24, .16, .135), (f_[0] + s * dx, .15, .16 + l_ * .72, .115), (f_[0] + s * dx * 1.12, .060, .20 + l_ * 1.05, .045)], [HL, HO], k=.035)
        g.kette(F, [(f_[0], .20, -.14, .15), (f_[0] + s * .04, .07, -.44, .05)], HO, k=.04)
        M_ = f'Moos{s}'; m.ei(A, (s * 1.36, 2.90, 0), (.62, .42, .60), MO, (0, 0, -s * 16), .10); m.ei(M_, (s * 1.62, 2.74, .08), (.40, .36, .44), MO, k=.12); m.ei(A, (s * 1.02, 2.98, -.02), (.40, .26, .46), MO, k=.12)
    m.ei('Head', (0, 3.72, .06), (.44, .20, .40), MO, None, .08); m.ei('Head', (0, 3.60, -.22), (.38, .28, .24), MO, None, .08)
    def moosig(P, C, N, g): n = S3.nz(P, 2.6, 9, 3); C = misch(C, ML, .75 * maske(N[:, 1] + .35 * n, .35, 1.05)); return misch(C, '#17482a', .7 * maske(-N[:, 1] + .2 * n, .1, .7))
    m.malen.append(moosig)
    def holz(P, C, N, g): x, y, z = P.T; n = S3.nz(P, 1.7, 9, 3); h = S3.straehnen(P, g.einfluss(P).astype(float), g.Qa, g.add, 1.5, .16, 31, 3, .7); C = C * (1 + .34 * h)[:, None]; C = misch(C, '#3a1a16', .55 * maske(-h, .25, .9)); C = misch(C, '#4e8a3c', .72 * maske(N[:, 1] + .45 * n, .62, .98) * maske(y, 1.0, 1.5)); C = misch(C, '#5a9a48', .55 * maske(n + .25 * maske(y, .7, .1), .35, .75) * maske(y, .9, .3)); return C
    g.malen.append(holz)
    # Gesicht: geschnitzte Maske
    k.kette('Head', [(0, 3.50, .30, .34), (0, 3.28, .42, .26), (0, 3.08, .50, .15)], HL, sx=1.10, sy=.50, k=.08)
    for s in (1, -1): k.kette('Head', [(s * .08, 3.395, .640, .055), (s * .24, 3.475, .575, .070), (s * .46, 3.62, .38, .025)], HL, k=.035); k.ei('Head', (s * .215, 3.295, .600), (.155, .060, .10), DK, (0, s * 25, s * 20), .03, 1); k.kette('Head', [(s * .14, 3.16, .575, .055), (s * .32, 3.22, .47, .050), (s * .47, 3.36, .32, .015)], HL, k=.035); k.kette('Head', [(s * .40, 3.42, .30, .10), (s * .58, 3.50, .14, .012)], HL, sy=.5, k=.04)
    k.kette('Head', [(0, 3.44, .655, .050), (0, 3.24, .735, .060), (0, 3.14, .720, .045)], HL, k=.03)
    for i, x in enumerate((-.22, -.13, -.045, .045, .13, .22)): h = (.26, .42, .54, .52, .38, .28)[i]; k.kette('Kiefer', [(x * 1.02, 3.10, .56 - abs(x) * .45, .062), (x, 3.10 - h * .5, .60 - abs(x) * .4, .055), (x * .85, 3.10 - h, .58 - abs(x) * .3, .010)], HO if i % 2 else HL, k=.02)   # Bart aus Wurzeln
    def maskenfarbe(P, C, N, g):
        x, y, z = P.T; q = np.abs(x); n = S3.nz(P, 3, 9, 3); d = np.sqrt(((q - .215) / .190) ** 2 + ((y - 3.292 - (q - .215) * .36) / .088) ** 2); C = misch(C, '#1c0e10', maske(d + .05 * n, 1.15, .98) * maske(z, .35, .42)); C = misch(C, '#8a4a2c', .6 * maske(n, .1, .6)); return misch(C, '#4e8a3c', .5 * maske(N[:, 1] + .4 * n, .6, 1))
    k.malen.append(maskenfarbe)
    for s in (1, -1):
        kristallauge(w, 'Head', (s * .212, 3.292, .535), .090, (s * .34, .02, .94), (1.60, .60), 20, platt=.5)
        def ast(P, r0, r1, seg=4, n=9): t_ = rohr(spline([(s * x, y, z) for x, y, z in P], seg), lambda t: r0 * (1 - t) + r1 * t, n / S.q, 'rinde', '#ffffff', skal=.5); q = maske(t_.P[:, 1], 3.6, 4.8); t_.C = t_.C * (lin('#8a5236') * (1 - q[:, None]) + lin('#eeb068') * q[:, None]); w.teil(t_, 'Head')
        ast(((.24, 3.58, .08), (.50, 3.72, .02), (.92, 3.92, .02), (1.28, 4.16, .08), (1.52, 4.50, .14), (1.60, 4.72, .16)), .125, .022, 4, 12)
        for P, r_ in ((((.60, 3.76, .01), (.62, 4.00, -.02), (.54, 4.28, .0), (.56, 4.44, .02)), .070), (((.98, 3.95, .03), (1.02, 4.20, -.02), (.96, 4.46, -.04), (1.0, 4.62, -.04)), .062), (((1.32, 4.20, .09), (1.54, 4.26, .16), (1.74, 4.42, .20)), .050), (((.80, 3.86, .02), (.86, 3.84, .20), (.90, 3.96, .38)), .045)): ast(P, r_, .010, 3, 8)
        for x, y, z, dx, dy, l in ((1.60, 4.70, .16, .4, .8, .34), (1.52, 4.52, .14, -.6, .7, .28), (1.74, 4.40, .20, .9, .3, .30), (1.0, 4.60, -.04, .2, 1, .28), (.56, 4.42, .02, -.4, .9, .27), (.90, 3.95, .38, .3, -.4, .26), (1.28, 4.18, .08, .2, -.9, .24)): w.teil(blatt3((s * x, y - .03, z), (s * dx, dy, .1), (0, .1, 1), l, l * .5, GR, GH, 'oval', 4, .2, .15), 'Head')
        # Schultern: Blätter, Ranken, Pilze
        for i in range(26):
            a, u = i * 2.39996, .10 + .85 * (i + .5) / 26; d = norm(V3(np.cos(a) * np.sqrt(1 - (1 - u) ** 2), 1 - u * 1.25, np.sin(a) * np.sqrt(1 - (1 - u) ** 2))); c = V3(s * 1.42, 2.84, .02); p = c + d * [.60, .40, .60]; w.teil(blatt3(p, norm(d * [.8, .1, .8] + V3(s * .15, -.55 - .2 * u, 0)), d + V3(0, .25, 0), r.uniform(.34, .46), .20, GR if i % 3 else '#2c7a44', GH, 'spitz', 4, .24, .22), f'Moos{s}')
        for x, y, z, R in ((1.42, 3.24, .16, .17), (1.66, 3.12, -.10, .125), (1.20, 3.24, -.12, .105), (1.60, 3.06, .34, .090)):
            w.teil(dreh([(R * .34, -.10), (R * .26, .04), (R * .30, R * .62)][::-1], 8, 'pilz', '#f4e6cc').t(s * x, y, z), f'Moos{s}'); w.teil(dreh([(0, R * .40), (R * .92, R * .34), (R * 1.0, R * .46), (R * .84, R * .80), (R * .45, R * 1.04), (0, R * 1.10)][::-1], 14, 'pilz', '#e03028').t(s * x, y, z), f'Moos{s}')
            for i in range(6): a = i * 2.4; u = .25 + .5 * (i / 6); w.teil(kugelteil((s * x + np.cos(a) * R * u, y + R * (1.08 - .42 * u ** 2), z + np.sin(a) * R * u), (R * .13, R * .07, R * .13), '#fff4e0', 6), f'Moos{s}')
        E = f'Elbow{s}'; e = w.P[E]
        for i in range(5): a = i * 1.3 + .4; w.teil(blatt3((s * 1.80 + np.cos(a) * .34, 1.62 - .12 * i, .12 + np.sin(a) * .34), (np.cos(a), .5, np.sin(a)), (0, 1, 0), .26, .13, GR, GH, 'spitz', 4, .22, .3), E)
    for i in range(9): a = np.radians(-100 + 25 * i); w.teil(blatt3((np.sin(a) * .40, 3.76 - .05 * abs(np.sin(a)), .06 + np.cos(a) * .34), (np.sin(a), .30, np.cos(a)), (0, 1, .2), .30, .16, GR, GH, 'spitz', 4, .22, .35), 'Head')
    for j, (y, l, n_) in enumerate(((1.52, .62, 16), (1.44, .80, 16))):   # Blätterschurz
        for i in range(n_): a = TAU * (i + .5 * j) / n_; d = V3(np.sin(a), 0, np.cos(a) * .80); w.teil(blatt3(V3(0, y, 0) + d * (.60 - .02 * j), d * .32 + V3(0, -1, 0), d, l * r.uniform(.85, 1.1), .25, GR if (i + j) % 2 else '#2c7a44', GH if j == 0 else '#7cc84a', 'spitz', 5, .22, -.05), ('Schurz0' if d[2] > .35 else 'Schurz1' if d[2] < -.35 else 'Schurz2' if d[0] > 0 else 'Schurz3'))
    for i in range(14): a = TAU * i / 14; d = V3(np.sin(a), 0, np.cos(a) * .80); w.teil(kugelteil(V3(0, 1.545, 0) + d * .615, (.05, .045, .05), '#c8503a' if i % 2 else GOLD, 7, 'metall'), 'Body')
    a, b = stein((0, 3.565, .490), (0, .30, .95), (0, 1, 0), .075, .135, .06, KR, GOLD, .35); w.teil(a, 'Head', glut='#48dff0'); w.teil(b, 'Head'); a, b = stein((0, 2.18, .640), (0, .04, 1), (0, 1, 0), .200, .300, .15, KR, GOLD, .32); w.teil(a, 'Body', glut='#48dff0'); w.teil(b, 'Body')
    for a_ in (0, 90, 180, 270): t = np.radians(a_ + 45); w.teil(kugelteil((np.cos(t) * .165, 2.18 + np.sin(t) * .245, .665), .032, GOLD, 8, 'metall'), 'Body')
    w.fokus((0, 3.30, .50), .65, 1.5); riese_bewegung(w); return mimik.mimik(w, kiefer=0, lider=mimik.lider(w, '#7a4426', auf=34))

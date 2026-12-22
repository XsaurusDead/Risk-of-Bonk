"""Veshra, die Kristallwitwe: Minibosse-Gegnerin der Ebene 3 (dieselbe Figur, klein skaliert, ist ihre Brut). Trefferzeit im Clip = Ausholzeit im Spiel × 1,2 (v2/js/minibosse.js)."""
import numpy as np
import sdfn as S3
from wteile import *
from bewegung import bein as beinchen, ik, gang, posen, leer, sin, cos
from k_gegner import Wesen, V3, zacke, buschel, nieten, glocke, GOLD
AQ0, AQ1, AQL, RUB = '#1a7c98', '#d6fff8', '#22b8d0', '#ff3a5c'
ZB = (.36, .08, -.20, -.46); KN = ((.92, 1.50, .92), (1.16, 1.60, .30), (1.14, 1.58, -.46), (.92, 1.46, -1.06)); FU = ((1.02, .01, 1.56), (1.62, .01, .44), (1.60, .01, -.76), (1.16, .01, -1.66))


def _skelett():
    L = [('Root', None, (0, 0, 0)), ('Body', 'Root', (0, .86, 0)), ('Leib', 'Body', (0, .96, -.44)), ('Leib2', 'Leib', (0, 1.14, -1.20)), ('Krone', 'Leib', (0, 1.60, -.98)), ('Head', 'Body', (0, .84, .44)), ('Claw1', 'Head', (.13, .72, .72)), ('Claw-1', 'Head', (-.13, .72, .72)), ('Schleier0', 'Head', (0, 1.14, .50)), ('Schleier1', 'Head', (.16, 1.10, .48)), ('Schleier-1', 'Head', (-.16, 1.10, .48))]
    for s in (1, -1): L += [(f'Taster{s}', 'Head', (s * .24, .74, .64)), (f'TasterB{s}', f'Taster{s}', (s * .38, .82, .92))]
    for i, z in enumerate(ZB):
        for n, s in (('L', -1), ('R', 1)): L += [(f'Bug{i}{n}', 'Body', (s * .30, .84, z)), (f'Knie{i}{n}', f'Bug{i}{n}', (s * KN[i][0], *KN[i][1:]))]
    return skelett('CrystalWidow', L, [[-1.7, 0, -2.0], [1.7, 2.4, 1.7]])


@wesen('CrystalWidow', 'Veshra, die Kristallwitwe', 'Minibosse')
def witwe():
    w = Wesen('CrystalWidow', 'Veshra, die Kristallwitwe', _skelett(), 2.4, (17500, 5000), 1024, 2, .016); T, D, H, V = '#3a4668', '#1c2238', '#6c7eaa', '#2a90a8'
    w.feder = [('Krone', (190, 9, 0)), ('Leib2', (120, 8, 0)), ('Schleier0', (70, 5, 1.2)), ('Schleier1', (64, 5, 1.2)), ('Schleier-1', (64, 5, 1.2))]; w.spitze = {'Krone': V3(0, .6, -.1), 'Leib2': V3(0, -.05, -.5), 'Schleier0': V3(0, -.5, -.5), 'Schleier1': V3(.25, -.6, -.35), 'Schleier-1': V3(-.25, -.6, -.35)}
    g = w.g('leib', 'chitin', anteil=1.35, k=.03, amp=1.2, vox=.017); b = w.g('beine', 'chitin', mass=.55, anteil=1.35, k=.018, vox=.0155); w.haut = 'leib'; r = S.rng
    # ---- Vorderleib: gewölbter Schild mit Kiel und Schulterhöckern
    g.ei('Body', (0, .86, -.06), (.40, .27, .50), T, (4, 0, 0), .04); g.ei('Body', (0, .98, .04), (.30, .22, .38), T, (6, 0, 0), .05); g.kette('Body', [(0, 1.14, .34, .070), (0, 1.22, .08, .085), (0, 1.14, -.24, .060)], H, k=.05); g.ei('Body', (0, .72, 0), (.33, .16, .46), D, None, .05)
    for s in (1, -1):
        for i, z in enumerate(ZB): g.ei('Body', (s * .285, .85, z), (.135, .115, .120), H if i % 2 else T, (0, 0, s * 14), .025)
        g.kette('Body', [(s * .14, 1.12, .30, .050), (s * .22, 1.12, .04, .060), (s * .20, 1.06, -.24, .040)], T, k=.04)
    g.kette(['Body', 'Leib'], [(0, .90, -.40, .15), (0, .95, -.54, .11), (0, 1.02, -.68, .20)], D, k=.05)
    # ---- Hinterleib: großer, nach hinten zugespitzter Leib mit Rippen und Spinnwarzen
    g.ei('Leib', (0, 1.20, -1.10), (.60, .55, .70), T, (-10, 0, 0), .05); g.ei('Leib', (0, 1.34, -.98), (.48, .44, .54), H, (-14, 0, 0), .10); g.ei('Leib2', (0, 1.06, -1.60), (.36, .35, .40), T, (14, 0, 0), .10)
    for i, (z, R, y) in enumerate(((-.74, .47, 1.17), (-.98, .60, 1.20), (-1.24, .60, 1.17), (-1.50, .49, 1.10))):
        kn = 'Leib' if i < 3 else 'Leib2'; g.kette(kn, [(np.sin(a) * R * 1.0, y + np.cos(a) * R * .92, z - .10 * np.cos(a), .042) for a in np.radians(np.linspace(-128, 128, 9))], D, k=.045)
    g.kette('Leib2', [(0, .98, -1.90, .12), (0, .92, -2.02, .055)], D, k=.04); [g.kette('Leib2', [(s * .06, .95, -1.94, .055), (s * .10, .90, -2.10, .018)], H, k=.02) for s in (1, -1)]
    # ---- Kopf
    g.ei('Head', (0, .84, .50), (.29, .23, .25), T, None, .04); g.ei('Head', (0, .97, .48), (.20, .11, .19), H, None, .04); g.kette(['Body', 'Head'], [(0, .88, .26, .20), (0, .86, .42, .20)], D, k=.05)
    for s in (1, -1): g.kette('Head', [(s * .035, .985, .690, .032), (s * .16, 1.045, .630, .044), (s * .265, 1.050, .480, .022)], D, k=.02); g.ei('Head', (s * .13, .72, .66), (.105, .100, .110), D, k=.03); g.kette(f'Claw{s}', [(s * .13, .72, .70, .090), (s * .145, .66, .82, .085), (s * .135, .56, .87, .062)], H, k=.03)
    # ---- Taster mit kleinen Kristallklauen
    for s in (1, -1):
        A, B = f'Taster{s}', f'TasterB{s}'; b.kette(A, [(s * .20, .74, .60, .062), (s * .30, .86, .76, .056), (s * .38, .82, .92, .046)], T); b.ei(B, (s * .38, .82, .92), (.054, .052, .054), H); b.kette(B, [(s * .38, .82, .92, .044), (s * .38, .66, 1.05, .048), (s * .33, .54, 1.10, .030)], T); w.teil(reif((s * .365, .63, 1.065), norm(V3(s * -.3, -1, .4)), .046, .026, .010, GOLD, 12), B, klein=True); w.teil(zacke((s * .335, .56, 1.095), (s * .25, .36, 1.16), .034, 5, AQ0, AQ1), B, glut=AQL, rund=False); w.teil(zacke((s * .355, .57, 1.075), (s * .42, .42, 1.13), .022, 5, AQ0, AQ1), B, glut=AQL, rund=False, klein=True)
    # ---- Acht Beine: Schienen, Goldreife, Kristallsporne; das vordere Paar endet in Sicheln
    for i, z in enumerate(ZB):
        for n, s in (('L', -1), ('R', 1)):
            bn, kn = f'Bug{i}{n}', f'Knie{i}{n}'; a = V3(s * .30, .84, z); K = V3(s * KN[i][0], *KN[i][1:]); E = V3(s * FU[i][0], *FU[i][1:]); beinchen(w, bn, kn, tuple(E), None, (0, 1, 0)); mi = a * .46 + K * .54 + V3(0, .13, 0); u = K * .60 + E * .40 + V3(s * .07, .05, 0); u2 = K * .30 + E * .70 + V3(s * .045, .02, 0)
            b.kette(bn, [(*a, .100), (*(a * .84 + K * .16 + V3(0, .06, 0)), .082)], D, k=.03); b.kette(bn, [(*(a * .86 + K * .14 + V3(0, .05, 0)), .066), (*(a * .66 + K * .34 + V3(0, .12, 0)), .092), (*mi, .080), (*K, .056)], [T, T, T], sx=.85); b.ei(kn, K, (.078, .076, .078), H); b.kette(kn, [(*(K * .96 + E * .04), .054), (*(K * .80 + u * .20), .078), (*u, .052)], T, sx=.85); b.ei(kn, u, (.058, .056, .058), H, k=.012); b.kette(kn, [(*u, .046), (*(u * .7 + u2 * .3), .060), (*u2, .036)], T, sx=.85)
            ax, d = norm(u - K), norm(K - a); w.teil(reif(u + (u2 - u) * .06, norm(u2 - u), .054, .036, .013, GOLD, 14), kn); w.teil(reif(a * .76 + K * .24 + V3(0, .095, 0), norm(mi - a), .078, .030, .012, GOLD, 14), bn, klein=True); w.teil(reif(u2, norm(E - u2), .034, .028, .010, GOLD, 12), kn)
            p, e_ = u2 - norm(E - u2) * .03, E
            if i == 0: w.teil(zacke(p, e_, .058, 6, '#17647e', AQ1, .3, .72, .72), kn, glut=AQL, rund=False); w.teil(blattklinge(p, e_, s), kn, glut=AQL, rund=False)   # Sichelbeine
            else: w.teil(zacke(p, e_, .043, 6, '#17647e', AQ1, .3 + i, .80, .75), kn, glut=AQL, rund=False)
            w.teil(zacke(K + V3(0, .03, 0), K + V3(s * .10, .30, -.05), .048, 6, AQ0, AQ1, i * .3), kn, glut=AQL, rund=False); w.teil(zacke(K + V3(s * .02, .01, .02), K + V3(s * .19, .14, .06), .030, 5, AQ0, AQ1, i * .7), kn, glut=AQL, rund=False)
            for t in (.30, .52, .74): q = a * (1 - t) + K * t + V3(0, .13 * 4 * t * (1 - t) + .062, 0); w.teil(dorn(q, q + V3(s * .045, .085, 0), .020, D, '#9ab0dc', (0, .05, 0), 6, 3, 'chitin'), bn, klein=t > .6)
            for t in (.22, .45, .68, .88): q = u * (1 - t) + u2 * t; w.teil(dorn(q, q + V3(s * .085, .030, 0), .015, D, '#9ab0dc', (0, .04, 0), 5, 3, 'chitin'), kn, klein=True)
            for t in (.35, .65): q = K * (1 - t) + u * t; w.teil(dorn(q, q + V3(s * .095, .045, 0), .017, D, '#9ab0dc', (0, .04, 0), 5, 3, 'chitin'), kn, klein=True)
    # ---- Gesicht: acht Augen, Kristallgiftklauen, Diadem
    def _aug(x, y, z, R): g.fertig(); q, n = g.drauf(V3(x, y, z)[None], .004, 12); w.auge('Head', q[0] - n[0] * R * .35, R, norm(n[0] + V3(0, .02, .35)), '#7cf4ff', '#f4ffff', '#40d8f0', gross=2.4, pup=.40, glut='#38d8f0', licht=False)
    for s in (1, -1):
        for x, y, z, R in ((.078, .885, .80, .056), (.185, .925, .74, .036), (.070, 1.000, .74, .028), (.245, .860, .68, .024)): _aug(s * x, y, z, R)
        w.teil(zacke((s * .135, .60, .865), (s * .050, .28, .985), .056, 6, '#7c1c3c', '#ffd0dc', .2, .62), f'Claw{s}', glut='#c02848', rund=False); w.teil(reif((s * .134, .585, .870), norm(V3(-s * .22, -1, .32)), .066, .036, .013, GOLD, 14), f'Claw{s}'); nieten(w, f'Claw{s}', [((s * (.145 + .055), .665, .82), (s, .1, .3)), ((s * .150, .70, .895), (s * .2, .5, 1))], .016)
    b_ = [(0, 1.075, .640, .24, .052), (.085, 1.085, .612, .17, .038), (-.085, 1.085, .612, .17, .038), (.165, 1.085, .560, .12, .030), (-.165, 1.085, .560, .12, .030)]
    w.teil(rohr(spline([(x, 1.068 - .10 * abs(x), .655 - 1.75 * x * x) for x in np.linspace(-.27, .27, 9)], 3), lambda k: .020, 8 / S.q, 'metall', GOLD), 'Head')
    for x, y, z, l, R in b_: w.teil(zacke((x, y - .02, z), (x * 1.5, y + l, z - .10), R, 6, AQ0, AQ1, x * 3), 'Head', glut=AQL, rund=False)
    a_, c_ = stein((0, 1.045, .680), (0, .35, .94), (0, 1, 0), .034, .060, .026, RUB, GOLD); w.teil(a_, 'Head', glut='#c02040', rund=False); w.teil(c_, 'Head', rund=False)
    # ---- Schleier der Witwe: zerrissene Spitze, hängt vom Diadem über den Schild
    for j, (n_, l0, br, dy) in enumerate(((9, 1.02, .19, .02), (8, .74, .17, .055))):
        for i in range(n_): x = (i + .5) / n_ * 2 - 1; kn = 'Schleier1' if x > .34 else 'Schleier-1' if x < -.34 else 'Schleier0'; w.teil(blatt3((x * .25, 1.09 + dy - .06 * abs(x), .60 - .14 * x * x), norm(V3(x * .62, .52 - .30 * abs(x), -1)), (x * .5, 1, .4), l0 * r.uniform(.84, 1.10), br, '#dcd8f4' if j else '#a49ccc', '#5a4c8c', 'lanze', 8, .14, .46, .010, 'samt'), kn)
    for i in range(7): x = (i / 6) * 2 - 1; w.teil(stern(V3(x * .34, 1.36 - .16 * abs(x), .22 - .10 * abs(x)), .026), 'Schleier1' if x > .34 else 'Schleier-1' if x < -.34 else 'Schleier0', glut=AQL, rund=False, klein=True)
    # ---- Kristallkrone auf dem Hinterleib, dazwischen leuchtende Eier
    for p, n, L, R, sd, m in (((0, 1.72, -.96), (0, 1, -.22), .78, .125, 3, 7), ((.27, 1.62, -.82), (.50, 1, .10), .46, .080, 4, 5), ((-.29, 1.60, -.88), (-.55, 1, .02), .52, .085, 5, 5), ((.30, 1.56, -1.26), (.55, 1, -.42), .50, .085, 6, 5), ((-.25, 1.58, -1.30), (-.45, 1, -.50), .44, .078, 7, 5), ((0, 1.46, -1.62), (0, .85, -.80), .48, .080, 8, 6), ((0, 1.62, -.62), (0, .9, .55), .30, .058, 9, 4)): buschel(w, 'Krone' if abs(p[0]) < .01 and p[2] > -1.5 else 'Leib' if p[2] > -1.5 else 'Leib2', p, n, L, R, .55, sd, AQ0, AQ1, AQL, m)
    g.fertig(); E = [(.42, 1.52, -1.03), (-.43, 1.48, -1.08), (.47, 1.38, -.82), (-.46, 1.38, -.76), (.44, 1.36, -1.40), (-.42, 1.38, -1.46), (.16, 1.62, -1.42), (-.14, 1.66, -1.16), (.20, 1.70, -.70), (-.18, 1.68, -.68)]
    for i, p in enumerate(E):
        q, n = g.drauf(V3(*p)[None], .006, 12); R = (.085, .078, .070)[i % 3]; kn = 'Leib2' if p[2] < -1.42 else 'Leib'; w.teil(kugelteil(q[0] + n[0] * R * .45, (R, R * 1.12, R), '#bdfcf0', 13, 'kristall'), kn, glut='#30b8a8'); w.teil(reif(q[0] + n[0] * R * .05, n[0], R * .86, .030, .018, '#c8ccec', 12, stoff='weiss'), kn, klein=True)
        for k in range(5): a = k * TAU / 5 + i; o = basis(n[0]) @ V3(np.cos(a), 0, np.sin(a)); w.teil(rohr(np.array([q[0] + n[0] * R * 1.25 + o * R * .55, q[0] + n[0] * R * .5 + o * R * 1.02, q[0] + n[0] * .004 + o * R * 1.75]), lambda k: .007, 5 / S.q, 'weiss', '#d8dcf4'), kn, klein=True)   # Seidenfäden
    for s in (1, -1):   # Goldzier an den Rippen, Sporne am Rand
        for i, (z, x, y) in enumerate(((-.76, .47, 1.06), (-1.00, .60, 1.06), (-1.26, .60, 1.02), (-1.52, .47, .98))): kn = 'Leib' if i < 3 else 'Leib2'; q, n = g.drauf(V3(s * x, y, z)[None], .006, 12); w.teil(dorn(q[0] - n[0] * .02, q[0] + n[0] * .19 + V3(0, .02, -.10), .042, D, '#9ab0dc', (0, .06, 0), 8, 5, 'chitin'), kn); w.teil(reif(q[0] + n[0] * .035, norm(n[0] + V3(0, .1, -.3)), .036, .022, .010, GOLD, 12), kn, klein=True)
    # ---- Farbe: Kiel, Rubinsanduhr unter dem Leib, leuchtende Adern
    def uhr(P): x, y, z = P.T; q = np.abs(x); dz = np.abs(z + 1.16); return maske(q - (.035 + .62 * np.clip(dz - .02, 0, 1) * 1.0), .012, -.012) * maske(dz, .30, .27) * maske(y, 1.00, .90)
    def schaedel(P): x, y, z = P.T; q = np.abs(x); d = np.minimum(np.hypot((q - .13) / 1.0, (z + .06) / 1.2), 9); return maske(d, .062, .044) * maske(y, .98, 1.02)
    def adernmass(P): q = S3.zellen(P, 4.6, 3); n = S3.nz(P, 4, 9, 3); return (1 - np.clip((q[:, 1] - q[:, 0]) * 6.5, 0, 1)) ** 2 * maske(n, -.15, .30)
    def panzer(P, C, N, g): x, y, z = P.T; n = S3.nz(P, 5, 9, 3); C = misch(C, '#8094c4', .45 * maske(N[:, 1] + .25 * n, .55, 1.0)); C = misch(C, V, .80 * adernmass(P)); C = misch(C, '#0c0e1c', .6 * maske(-N[:, 1] + .2 * n, .3, .9)); C = misch(C, '#ff5a74', uhr(P)); C = misch(C, '#0a0c18', .9 * maske(np.linalg.norm((P - [0, .90, .78]) * [.62, 1.25, .8], axis=1), .20, .13)); return misch(C, '#a8fff4', .9 * schaedel(P))
    def glut(P, C, N, g): return lin('#18a8c0') * (.55 * adernmass(P))[:, None] + lin('#e02848') * (.75 * uhr(P))[:, None] + lin('#28c8d8') * (.6 * schaedel(P))[:, None]
    g.malen.append(panzer); b.malen.append(panzer); g.glut = glut; b.glut = lambda P, C, N, g: lin('#18a8c0') * (.5 * adernmass(P))[:, None]; w.fokus((0, .86, .70), .34, 1.6); witwe_bewegung(w); return w


def blattklinge(p, e, s):
    """Schneide an der Sichelspitze der Vorderbeine: flacher Kristallsteg an der Innenseite."""
    from k_gegner import facetten
    p, e = a3(p), a3(e); ax = e - p; q = norm(np.cross(ax, [0, 0, 1])) * -s; q = norm(q * .55 + V3(0, 0, .85) - norm(ax) * (norm(ax) @ (q * .55 + V3(0, 0, .85)))); T = np.linspace(0, 1, 7); R = [p + ax * t for t in T]; A = [p + ax * t + q * .125 * np.sin(np.pi * min(1, t * 1.02 + .05)) ** .8 * (1 - .55 * t) for t in T]; m = norm(np.cross(ax, q)) * .016; F, C = [], []
    for i in range(6):
        for sg in (1, -1):
            for t in ((R[i] + m * sg, R[i + 1] + m * sg, A[i + 1]), (R[i] + m * sg, A[i + 1], A[i])): F.append(t if sg > 0 else t[::-1]); C.append(lin(AQ0) * .4 + lin(AQ1) * .6 * (i + 2) / 8)
    return facetten(np.array(F), np.clip(np.array(C), 0, 1), 'kristall')


def stern(p, r): return zacke(a3(p) - V3(0, r * 1.6, 0), a3(p) + V3(0, r * .6, 0), r * .7, 5, AQ0, AQ1, 0, .5)


# ------------------------------------------------------------------ Bewegungen
def witwe_bewegung(w):
    w.boden = [('Death', .8)]; F = {(i, s): f'Knie{i}' + ('R' if s > 0 else 'L') for i in range(4) for s in (1, -1)}
    fu = lambda i, s, x, y, z: {'Fuss:' + F[i, s]: (s * x, y, z)}; paar = lambda i, x, y, z: {**fu(i, 1, x, y, z), **fu(i, -1, x, y, z)}; alle0 = {k: v for i in range(4) for k, v in paar(i, 0, 0, 0).items()}
    kl = lambda a, v=0: {'Claw1': (v, 0, a), 'Claw-1': (v, 0, -a)}; ta = lambda a, z=0, b=0: {'Taster1': (a, 0, z), 'Taster-1': (a, 0, -z), 'TasterB1': (b, 0, 0), 'TasterB-1': (b, 0, 0)}; Z = {'Root.pos': (0, 0, 0), 'Root': (0, 0, 0), 'Body': (0, 0, 0), 'Leib': (0, 0, 0), 'Head': (0, 0, 0), **kl(0), **ta(0), **alle0}
    # ---- Ruhe: Atem im Hinterleib, tastende Beine, klappernde Klauen
    leer(w, 'Idle', 3.4); w.dehn('Idle', 'Leib', lambda p: (1 + .025 * sin(p * TAU * 2), 1 + .035 * sin(p * TAU * 2), 1 + .02 * sin(p * TAU * 2))); w.schieb('Idle', 'Body', lambda p: (.030 * sin(p * TAU), .024 * sin(p * TAU * 2), 0)); w.dazu('Idle', 'Body', lambda p: (1.5 * sin(p * TAU * 2 + 1), 2 * sin(p * TAU), 2 * sin(p * TAU + .5))); w.dazu('Idle', 'Leib', lambda p: (4 * sin(p * TAU * 2 + .8), 4 * sin(p * TAU + .6), 0)); w.dazu('Idle', 'Head', lambda p: (3 * sin(p * TAU * 2), 10 * sin(p * TAU), 5 * sin(p * TAU + 1) + 10 * glocke(p, .70, .06)))
    [w.dazu('Idle', f'Claw{s}', lambda p, s=s: (6 * glocke(p, .3, .04), 0, s * (6 * sin(p * TAU * 3 + s) + 12 * glocke(p, .72, .04)))) for s in (1, -1)]; [w.dazu('Idle', f'Taster{s}', lambda p, s=s: (9 * sin(p * TAU * 3 + s), s * 6 * sin(p * TAU * 2), 0)) for s in (1, -1)]; [w.dazu('Idle', f'TasterB{s}', lambda p, s=s: (12 * sin(p * TAU * 3 + s + 1), 0, 0)) for s in (1, -1)]
    p = np.linspace(0, 1, len(w.clips['Idle']['t'])); ik(w, 'Idle', {F[i, s]: np.stack([0 * p, .22 * glocke(p, .10 + .23 * i + .06 * s, .032), .06 * glocke(p, .10 + .23 * i + .06 * s, .032)], 1) for i in range(4) for s in (1, -1)})
    def lauf(p): w.schieb('Move', 'Root', lambda p: (.02 * sin(p * TAU), .030 * sin(p * TAU * 2), 0)); w.dazu('Move', 'Body', lambda p: (2.5 * sin(p * TAU * 2), 3 * sin(p * TAU), 3 * cos(p * TAU))); w.dazu('Move', 'Leib', lambda p: (5 * sin(p * TAU * 2 + 1), -5 * sin(p * TAU), 0)); w.dazu('Move', 'Head', lambda p: (0, -4 * sin(p * TAU), 0)); [w.dazu('Move', f'Claw{s}', lambda p, s=s: (0, 0, s * 9 * sin(p * TAU * 2))) for s in (1, -1)]; [w.dazu('Move', f'Taster{s}', lambda p, s=s: (12 * sin(p * TAU + (s < 0) * np.pi), 0, 0)) for s in (1, -1)]
    gang(w, 'Move', .80, .30, .36, {F[i, s]: (0 if (i % 2 == 0) == (s > 0) else .5) + .03 * i for i in range(4) for s in (1, -1)}, .55, 0, lauf=lauf)
    # ---- Biss (Treffer 0,60)
    posen(w, 'Attack', 1.3, [(0, {}), (.30, {'Root.pos': (0, .10, -.24), 'Body': (-12, 0, 0), 'Leib': (10, 0, 0), 'Head': (-16, 0, 0), **kl(26, -20), **ta(-30, 14), **paar(0, .10, .36, -.10)}), (.46, {'Root.pos': (0, .12, -.28), 'Body': (-15, 0, 0), 'Head': (-22, 0, 0), **kl(34, -30), **paar(0, .14, .44, -.12)}), (.60, {'Root.pos': (0, -.06, .42), 'Body': (6, 0, 0), 'Leib': (-8, 0, 0), 'Head': (8, 0, 0), **kl(-14, 8), **ta(-14, -8), **paar(0, .08, 0, .34)}), (.74, {'Root.pos': (0, -.08, .44), 'Body': (7, 0, 0), 'Head': (10, 0, 0), **kl(-18, 12)}), (.96, {'Root.pos': (0, -.02, .16), 'Body': (0, 0, 0), 'Head': (0, 0, 0), **kl(10), **paar(0, .02, .06, .16)}), (1.3, Z)])
    # ---- Sichelstich, dreimal (0,60 · 1,02 · 1,56): rechts, links, beide
    posen(w, 'Attack_Stich', 2.2, [(0, {}), (.38, {'Root.pos': (.05, .06, -.16), 'Body': (-10, 12, -4), 'Head': (-6, -8, 0), **ta(-10), **fu(0, 1, .10, 1.35, -.25)}), (.60, {'Root.pos': (-.05, -.08, .22), 'Body': (8, -14, 5), 'Head': (4, 10, 0), **fu(0, 1, -.60, .02, .62)}), (.70, {**fu(0, 1, -.62, .02, .62), **fu(0, -1, .02, .40, -.05)}), (.86, {'Root.pos': (-.06, .02, .06), 'Body': (-8, -14, 5), 'Head': (-4, 8, 0), **fu(0, 1, -.30, .05, .36), **fu(0, -1, .10, 1.35, -.22)}), (1.02, {'Root.pos': (.05, -.08, .30), 'Body': (8, 14, -5), 'Head': (4, -10, 0), **fu(0, -1, -.60, .02, .70), **fu(0, 1, -.05, .06, .14)}), (1.12, {**fu(0, -1, -.62, .02, .70)}),
        (1.36, {'Root.pos': (0, .20, -.08), 'Body': (-20, 0, 0), 'Leib': (12, 0, 0), 'Head': (-10, 0, 0), **kl(28), **ta(-24, 12), **paar(0, .16, 1.62, -.10)}), (1.44, {'Root.pos': (0, .22, -.10), 'Body': (-22, 0, 0), **paar(0, .18, 1.70, -.14)}), (1.56, {'Root.pos': (0, -.08, .40), 'Body': (7, 0, 0), 'Leib': (-10, 0, 0), 'Head': (0, 0, 0), **kl(-8), **ta(-14), **paar(0, -.52, .02, .86)}), (1.72, {'Root.pos': (0, -.10, .40), 'Body': (8, 0, 0), **paar(0, -.52, .02, .86)}), (1.94, {'Root.pos': (0, -.02, .14), 'Body': (2, 0, 0), 'Head': (0, 0, 0), **paar(0, -.10, .16, .30)}), (2.2, Z)])
    # ---- Sprung (Absprung 0,84, Landung 1,68)
    luft = {k: v for i in range(4) for k, v in paar(i, -.38, (.62, .56, .52, .60)[i], (-.30, -.10, .20, .52)[i]).items()}
    posen(w, 'Attack_Sprung', 2.3, [(0, {}), (.46, {'Root.pos': (0, -.24, -.18), **ta(-20), 'Body': (-10, 0, 0), 'Leib': (-8, 0, 0), 'Head': (-8, 0, 0), **kl(14), **paar(0, .08, 0, -.04)}), (.72, {'Root.pos': (0, -.30, -.24), 'Body': (-12, 0, 0), **kl(20)}), (.84, {'Root.pos': (0, .22, .06), 'Body': (-20, 0, 0), 'Leib': (12, 0, 0), 'Head': (-8, 0, 0), **alle0}), (1.02, {'Root.pos': (0, .20, 0), 'Body': (-14, 0, 0), 'Leib': (20, 0, 0), **luft, **kl(30)}), (1.32, {'Root.pos': (0, .20, 0), 'Body': (6, 0, 0), 'Leib': (6, 0, 0), 'Head': (6, 0, 0), **luft}), (1.56, {'Root.pos': (0, .14, 0), 'Body': (10, 0, 0), 'Leib': (-6, 0, 0), **paar(0, -.10, .26, .20), **paar(1, 0, .22, .06), **paar(2, 0, .22, -.04), **paar(3, 0, .26, -.08)}),
        (1.68, {'Root.pos': (0, -.24, .06), 'Body': (0, 0, 0), 'Leib': (-12, 0, 0), 'Head': (-2, 0, 0), **kl(-10), **paar(0, .10, 0, .14), **paar(1, .12, 0, .02), **paar(2, .12, 0, -.02), **paar(3, .10, 0, -.08)}), (1.82, {'Root.pos': (0, -.16, .04), 'Leib': (6, 0, 0)}), (2.3, Z)])
    # ---- Netzwurf (0,96): Hinterleib schlägt über den Rücken nach vorn
    posen(w, 'Attack_Netz', 1.9, [(0, {}), (.44, {'Root.pos': (0, -.14, -.10), 'Body': (6, 0, 0), 'Leib': (-22, 0, 0), 'Head': (-8, 0, 0), **ta(12)}), (.78, {'Root.pos': (0, .10, .04), 'Body': (16, 0, 0), 'Leib': (34, 0, 0), 'Head': (-18, 0, 0), **kl(20), **paar(3, -.05, 0, .12)}), (.96, {'Root.pos': (0, .16, .16), 'Body': (22, 0, 0), 'Leib': (62, 0, 0), 'Head': (-24, 0, 0), **kl(30), **ta(-20, 20), **paar(3, -.05, .02, .22)}), (1.10, {'Leib': (54, 0, 0), 'Root.pos': (0, .12, .10)}), (1.24, {'Leib': (60, 0, 0)}), (1.52, {'Root.pos': (0, 0, 0), 'Body': (4, 0, 0), 'Leib': (6, 0, 0), 'Head': (0, 0, 0), **kl(4), **paar(3, 0, 0, 0)}), (1.9, Z)])
    # ---- Kristallsalve (0,84 · 1,14 · 1,44): Hinterleib steht auf, schüttelt die Splitter ab
    def st(z, y, l): return {'Root.pos': (.03 * z, y, 0), 'Body': (9, 0, z * 4), 'Leib': (l, z * 12, z * 10), 'Head': (-10, 0, 0)}
    posen(w, 'Attack_Salve', 2.2, [(0, {}), (.40, {**st(0, -.16, -12), **kl(12)}), (.70, {**st(0, -.06, 30), **kl(24), **ta(-16, 10)}), (.84, st(1, .06, 48)), (.98, st(0, -.04, 32)), (1.14, st(-1, .06, 48)), (1.28, st(0, -.04, 32)), (1.44, st(1, .08, 52)), (1.62, st(-.4, -.04, 26)), (2.2, Z)])
    # ---- Kristalladern (Einschlag 1,08): beide Sicheln in den Boden, Adern laufen los
    posen(w, 'Attack_Adern', 2.3, [(0, {}), (.46, {'Root.pos': (0, .16, -.26), 'Body': (-20, 0, 0), 'Leib': (14, 0, 0), 'Head': (-14, 0, 0), **kl(22), **ta(-24, 16), **paar(0, .24, 1.55, -.30)}), (.90, {'Root.pos': (0, .24, -.30), 'Body': (-27, 0, 0), 'Leib': (18, 0, 0), 'Head': (-18, 0, 0), **kl(34), **paar(0, .34, 1.85, -.36), **paar(1, .04, .30, .12)}), (1.08, {'Root.pos': (0, -.14, .26), 'Body': (8, 0, 0), 'Leib': (-14, 0, 0), 'Head': (-2, 0, 0), **kl(6), **ta(-16), **paar(0, -.34, -.10, .34), **paar(1, .02, 0, .16)}), (1.22, {'Root.pos': (0, -.10, .24), 'Leib': (-4, 0, 0)}), (1.50, {'Root.pos': (0, -.12, .24), 'Body': (7, 0, 0), 'Leib': (-8, 0, 0), 'Head': (0, 0, 8), **paar(0, -.34, -.08, .34)}), (1.80, {'Root.pos': (0, -.06, .08), 'Body': (2, 0, 0), **paar(0, -.10, .20, .10), **paar(1, 0, .02, .06)}), (2.3, Z)])
    # ---- Brut wecken (1,08): Hinterleib bebt, Eier platzen; dazu ein Schrei
    bebt = lambda s: {'Leib': (24 + 3 * s, 7 * s, 9 * s), 'Root.pos': (.02 * s, .02, -.04)}
    posen(w, 'Attack_Brut', 2.4, [(0, {}), (.36, {'Root.pos': (0, -.18, -.06), 'Body': (2, 0, 0), 'Leib': (-6, 0, 0), 'Head': (4, 0, 0), **kl(-8)}), (.60, {**bebt(1), 'Body': (-4, 0, 0), 'Head': (-10, 0, 0), **kl(20)}), (.70, bebt(-1)), (.80, bebt(1.2)), (.90, bebt(-1.2)), (1.00, bebt(1.4)), (1.08, {'Root.pos': (0, .22, -.10), 'Body': (-14, 0, 0), 'Leib': (30, 0, 0), 'Head': (-24, 0, 0), **kl(38), **ta(-36, 24), **paar(0, .20, .80, -.10)}), (1.30, {'Head': (-26, 12, 6), **kl(30), **paar(0, .24, .92, -.14)}), (1.48, {'Head': (-26, -12, -6), **kl(40)}), (1.72, {'Root.pos': (0, 0, 0), 'Body': (0, 0, 0), 'Leib': (6, 0, 0), 'Head': (0, 0, 0), **kl(8), **paar(0, .04, .05, 0)}), (2.4, Z)])
    # ---- Beintrommel (0,72 · 1,08 · 1,44 · 1,92): kreuzweises Stampfen, zuletzt der ganze Leib
    g1 = [(0, 1), (1, -1), (2, 1), (3, -1)]; g2 = [(0, -1), (1, 1), (2, -1), (3, 1)]; hoch = lambda G, y: {k: v for i, s in G for k, v in fu(i, s, .04, y, 0).items()}
    posen(w, 'Attack_Trommel', 2.7, [(0, {}), (.50, {'Root.pos': (0, .14, 0), 'Body': (0, 0, -5), 'Leib': (10, 0, 0), **kl(16), **hoch(g1, .60)}), (.62, {**hoch(g1, .66)}), (.72, {'Root.pos': (0, -.06, 0), 'Body': (0, 0, 4), **hoch(g1, 0)}), (.96, {'Root.pos': (0, .14, 0), 'Body': (0, 0, 5), **hoch(g2, .66)}), (1.08, {'Root.pos': (0, -.06, 0), 'Body': (0, 0, -4), **hoch(g2, 0)}), (1.32, {'Root.pos': (0, .14, 0), 'Body': (0, 0, -5), **hoch(g1, .66)}), (1.44, {'Root.pos': (0, -.06, 0), 'Body': (0, 0, 0), **hoch(g1, 0)}),
        (1.72, {'Root.pos': (0, .38, 0), 'Body': (-10, 0, 0), 'Leib': (18, 0, 0), 'Head': (-14, 0, 0), **kl(30), **paar(0, .16, 1.10, 0), **paar(1, .08, .60, 0)}), (1.92, {'Root.pos': (0, -.25, .06), 'Body': (0, 0, 0), 'Leib': (-12, 0, 0), 'Head': (-2, 0, 0), **kl(0), **ta(-18), **paar(0, .08, 0, .08), **paar(1, .10, 0, 0), **paar(2, .10, 0, 0), **paar(3, .08, 0, -.04)}), (2.08, {'Root.pos': (0, -.17, .04), 'Leib': (4, 0, 0)}), (2.7, Z)])
    # ---- Schrei zum Kampfbeginn (Höhepunkt 1,08)
    posen(w, 'Schrei', 2.3, [(0, {}), (.40, {'Root.pos': (0, -.18, -.06), 'Body': (4, 0, 0), 'Leib': (-10, 0, 0), 'Head': (4, 0, 0), **kl(-10), **ta(-12)}), (.90, {'Root.pos': (0, .30, -.20), 'Body': (-30, 0, 0), 'Leib': (22, 0, 0), 'Head': (-20, 0, 0), **kl(38, -14), **ta(-40, 26), **paar(0, .40, 1.75, -.30), **paar(1, .10, .55, .20)}), (1.08, {'Head': (-24, 10, 6), **kl(46, -18), **paar(0, .46, 1.90, -.36)}), (1.26, {'Head': (-24, -10, -6), **kl(36, -14), **paar(0, .36, 1.70, -.26)}), (1.44, {'Head': (-24, 10, 6), **kl(46, -18), **paar(0, .46, 1.90, -.36)}), (1.62, {'Head': (-20, 0, 0), 'Body': (-28, 0, 0)}), (1.86, {'Root.pos': (0, -.10, .04), 'Body': (4, 0, 0), 'Leib': (0, 0, 0), 'Head': (2, 0, 0), **kl(0), **ta(0), **paar(0, 0, 0, .02), **paar(1, 0, 0, 0)}), (2.3, Z)])
    posen(w, 'Hit', .45, [(0, {}), (.10, {'Root.pos': (.03, -.16, -.14), 'Body': (-8, 8, 7), 'Leib': (12, -8, 0), 'Head': (-14, -14, 0), **kl(30), **ta(-20, 14), **paar(0, .08, .14, -.10)}), (.45, Z)])
    kr = lambda t, y: {k: v for i in range(4) for k, v in paar(i, -FU[i][0] * t, y, -(FU[i][2] - ZB[i]) * t).items()}
    posen(w, 'Death', 2.0, [(0, {}), (.18, {'Root.pos': (0, .16, -.16), 'Body': (-22, 6, 6), 'Leib': (20, 0, 0), 'Head': (-26, 12, 0), **kl(44), **ta(-40, 24), **paar(0, .30, 1.30, -.20)}), (.48, {'Root.pos': (.06, -.20, 0), 'Body': (6, -6, -10), 'Leib': (-8, 6, 0), 'Head': (10, -10, 0), **kl(10), **paar(0, .10, 0, .10)}), (.72, {'Root.pos': (-.06, -.10, 0), 'Body': (-4, 8, 12), 'Head': (-14, 14, 8), **fu(1, 1, .10, .50, 0), **fu(2, 1, .10, .40, 0)}), (1.05, {'Root.pos': (0, -.52, 0), 'Body': (6, 4, 12), 'Leib': (-12, 0, 0), 'Head': (16, 0, 10), **kl(-6), **ta(20), **kr(.10, .04)}), (1.18, {'Root.pos': (0, -.46, 0), 'Body': (4, 4, 10), 'Leib': (-4, 0, 0)}), (1.55, {'Root.pos': (0, -.54, 0), 'Body': (6, 4, 13), 'Leib': (-12, 0, 0), 'Head': (20, 6, 14), **kl(-12), **kr(.44, .26)}), (2.0, {'Root.pos': (0, -.54, 0), 'Body': (6, 4, 13), 'Head': (22, 6, 15), **kr(.52, .34)})], frei=None)

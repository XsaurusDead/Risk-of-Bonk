"""Morl, der Grubenwächter (SkeletonCoalMiner): Skelett-Steiger mit Spitzhacke, Grubenlaterne, Kohlekiepe und einem Herz aus Erzkristall im Brustkorb.
Knochennamen, Maße und die alten Clips (Idle, Move, Attack) wie bisher; dazu je Angriff ein eigener Clip. Bewegungen stehen unten in dieser Datei."""
import os, shutil, tempfile, numpy as np
import sdfn as S3
from wesen import Wesen, V3, quats, qm, rm, weichkurve, zwischen
from wteile import *
from bewegung import bein as _bein, ik, gang, posen, leer, sin, cos
from gruben import stab, kette, glied, brocken_, kante, HOLZ, HOLZ2, DUNKEL, EIS, EIS2, EIS3, STAHL, MESSING, AQ, AQ2, AQT
import wteile as _wt
_quader = quader
def quader(sx, sy, sz, stoff='metall', f=0.0, *a, **k): return _quader(sx, sy, sz, stoff, 0 if S.q < .4 else f, *a, **{b: c for b, c in k.items() if S.q >= .4 or b != 'lf'})
fein_ = lambda: S.q >= .4   # Kleinkram nur in der vollen und der PC-Fassung
def reif(p, achse, R, h, d, c='#e8b04a', n=16, sz=1.0, stoff='metall', wulst=None, vorn=(0, 0, 1)): return _wt.reif(p, achse, R, h, d, c, n if S.q >= .4 else max(8, int(n * .62)), sz, stoff, (h > .045 if wulst is None else wulst) and S.q >= .4, vorn)   # schmale Reife ohne Wulst
ALT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'alt')
KN, KN2, KND = '#eadcb4', '#c8ab78', '#5a4636'; LED, LED2, SOHLE = '#b8623a', '#e08c4c', '#4a3026'; KUPF, KUPF2 = '#f49254', '#b45c38'; EIS, EIS2, EIS3 = '#8c9cc8', '#6e7cac', '#b8c4e0'; HOSE = '#80503c'; TUCH, TUCH2 = '#c22a34', '#7a1424'; GLUT, WARM, KALT = '#ffb030', '#ffd27a', '#48e6d6'
HELD = V3(-1.1155, 1.57120, .66898); LICH = V3(1.1155, 1.57120, .66898); STIEL = norm(V3(-.343, .940, 0)); HOCH = V3(0, 1, 0); HAND = HELD - norm(HELD - V3(-1.0572, 1.674, .043)) * .235


def knochenfein(P, g):
    """Knochen: Fasern, Haarrisse, Poren, Dellen."""
    n = S3.nz(P, 3.4, 3, 4); f = S3.nz(P * [1, .30, 1], 26, 7, 3); z = S3.zellen(P, 3.0, 9); r = np.clip(1 - (z[:, 1] - z[:, 0]) * 15, 0, 1) * maske(S3.nz(P, 1.5, 21, 2), .0, .35); p = S3.zellen(P, 21, 5); po = np.clip(1 - p[:, 0] * 2.9, 0, 1) * maske(S3.nz(P, 2.4, 33, 2), -.05, .35)
    return .010 * n + .0035 * f - .017 * r - .009 * po, (1 + .15 * n + .07 * f - .60 * r - .34 * po)[:, None]


def grubenstaub(P, C, N, g):
    """Knochenfarbe: Kohlenstaub in den Senken und auf Unterseiten, warme und bleiche Flecken."""
    n = S3.nz(P, 2.2, 9, 3); m = S3.nz(P, 7.5, 19, 3); C = misch(C, '#a87c4a', .55 * maske(n, .05, .65)); C = misch(C, '#fff6dc', .45 * maske(-n + .3 * N[:, 1], .15, .75)); C = misch(C, '#2c262c', .62 * maske(m - .55 * N[:, 1], .35, 1.05)); return C


def herzschein(P, C, N, g):
    """Der Erzkristall leuchtet die Rippen von innen an."""
    d = V3(0, 1.84, .02) - P; l = np.linalg.norm(d, axis=1); a = np.clip((d * N).sum(1) / np.maximum(l, 1e-6), 0, 1); k = np.exp(-(l / .30) ** 2) * (.28 + 1.25 * a) * maske(P[:, 1], 2.42, 2.2); return lin(KALT) * k[:, None] * (.35 + .65 * C.mean(1, keepdims=True) / .5)


def faust(g, G, E, ax, aus, R=.074, r=.031, kn=None):
    """Knochenhand, die einen Stab umgreift: G Griffmitte, E Ellbogen, ax Stabachse, aus = Handrücken."""
    f = norm(G - E); ax = norm(ax); aus = norm(aus - ax * (aus @ ax)); f = norm(f - ax * (f @ ax)); W = G - norm(G - E) * .235; pt = lambda o, w, q=1.0: G + ax * o + (np.cos(np.radians(w)) * aus + np.sin(np.radians(w)) * f) * R * q
    g.ei(kn, W, (.075, .058, .070), KN2, k=.03); g.ei(kn, W + (G - W) * .32 + aus * .018, (.082, .050, .060), KN, k=.035)
    for i in range(4):
        o = (i - 1.5) * .060; l = (1.0, 1.06, 1.03, .92)[i]; K = pt(o, 2, 1.18); g.kette(kn, [(*(W + ax * o * .75 + aus * .015), .026), (*((W + K) / 2 + ax * o * .1 + aus * .022), .021), (*K, .035)], KN, k=.012)
        for a, b, rr in ((2, 66, .029), (70, 128, .027), (132, 188 * l, .023)): p, q = pt(o, a, 1.12 if a == 2 else 1.06), pt(o, b, 1.06); g.kette(kn, [(*p, rr * 1.18), (*((p + q) / 2 + (((p + q) / 2 - G - ax * o) * .10)), rr * .80), (*q, rr * 1.12)], [KN, KN2], k=.008)
    for a, b, o0, o1, rr in ((262, 216, .03, .105, .036), (212, 160, .110, .118, .031), (156, 112, .118, .110, .025)): p, q = pt(o0, a, 1.12), pt(o1, b, 1.10); g.kette(kn, [(*p, rr), (*((p + q) / 2), rr * .82), (*q, rr)], KN, k=.010)


def flamme3(p, h, r, c0='#fff2c0', c1='#ff7a1c', n=7, seg=5, bieg=(.10, 0, .06)): return dorn(p, V3(*p) + V3(0, h, 0), r, c0, c1, bieg, n, seg, 'weiss', .55, .02)


@wesen('SkeletonCoalMiner', 'Morl, der Grubenwächter', 'Boss')
def morl(quest=False):
    w = Wesen('SkeletonCoalMiner', 'Morl, der Grubenwächter', f'{ALT}/SkeletonCoalMiner.json', 3.65, (9000, 9000) if quest else (27500, 8400), 2048, 1 if quest else 2, 0.010); r = S.rng
    if quest: S.q = .30
    for s in (1, -1): w.knochen(f'Schulter{s}', 'Body', (s * .70, 2.24, 0)); w.knochen(f'Auge{s}', 'Head', (s * .225, 2.845, .36)); w.knochen(f'Wisch{s}', 'Head', (s * .245, 2.880, .44)); w.knochen(f'Tasche{s}', 'Body', (s * .46, 1.36, .12), (120, 9, 1.6))
    w.knochen('Helm', 'Head', (0, 3.10, 0)); w.knochen('Herz', 'Body', (0, 1.84, .02)); w.knochen('Korb', 'Body', (0, 1.95, -.40), (420, 22, .15)); w.knochen('Korbglut', 'Korb', (0, 2.22, -.63)); w.knochen('Laterne', 'Elbow1', tuple(LICH), (70, 5, 2.2)); w.knochen('Zipfel', 'Body', (-.10, 2.22, -.24), (90, 7, 1.4)); w.knochen('Zipfel2', 'Zipfel', (-.16, 2.02, -.32), (70, 6, 1.4)); w.knochen('Latz', 'Body', (0, 2.18, .36), (110, 9, 1.4)); w.knochen('Kettchen', 'Body', (.30, 1.31, .30), (80, 6, 2)); [w.knochen(f'Kerze{i}', 'Helm', p) for i, p in enumerate(KERZEN)]
    w.knochen('Hand-1', 'Elbow-1', tuple(HAND)); w.spitze = {'Laterne': V3(0, -.55, 0), 'Zipfel2': V3(-.05, -.24, -.05), 'Latz': V3(0, -.30, .04), 'Korb': V3(0, .75, 0), 'Kettchen': V3(0, -.35, 0), 'Tasche1': V3(0, -.3, 0), 'Tasche-1': V3(0, -.3, 0)}
    g = w.g('knochen', 'haut', vox=.0185, anteil=1.55, k=.03, saum=.10); sk = w.g('schaedel', 'haut', vox=.0165, anteil=1.0, k=.05, saum=.12); le = w.g('leder', 'leder', vox=.020, anteil=.78, amp=.75, k=.04); tu = w.g('tuch', 'stoff', vox=.019, anteil=.34, amp=1.2, k=.03); g.fein = sk.fein = knochenfein; g.malen.append(grubenstaub); g.glut = herzschein; torso(w, g, le, tu); schaedel(w, sk); glieder(w, g, le); helm(w); kiepe(w, r); hacke(w); laterne(w); schmuck(w)
    def ledermal(P, C, N, g): n = S3.nz(P, 3, 9, 3); m = S3.nz(P, 11, 5, 3); C = misch(C, '#c8804a', .45 * maske(m + .3 * N[:, 1], .35, 1.0)); return misch(C, '#241410', .55 * maske(-n - .2 * N[:, 1], .15, .8))
    le.malen.append(ledermal); tu.malen.append(lambda P, C, N, g: misch(misch(C, TUCH2, .6 * maske(-S3.nz(P, 4, 9, 3) - .3 * N[:, 1], .0, .8)), '#e85a4a', .4 * maske(S3.nz(P, 6, 3, 3) + .5 * N[:, 1], .4, 1.1)))
    w.fokus((0, 2.75, .40), .55, 1.45); morl_bewegung(w)
    def netz(alt=w.netz): t = w.tri; w.tri = (sum(p['m'].tris for p in w.teile) + 17500, t[1]); alt(); w.tri = t   # Grundnetz feiner als die PC-Fassung, die wird daraus vereinfacht
    if quest:   # weniger Stufen, ohne Kleinteile (Nieten, Bolzen), gröberes Gitter
        w.teile = [p for p in w.teile if np.linalg.norm(np.ptp(p['m'].P, axis=0)) > (.03 if p['kn'] in ('Head', 'Jaw') else .13)]
        for g_ in w.gruppen.values(): g_.vox *= 1.35
        netz = lambda alt=w.netz: (setattr(w, 'tri', (sum(p['m'].tris for p in w.teile) + 4700, 99999)), alt(), setattr(w, 'tri', (99999, 9000)))
    w.netz = netz
    def bauen(voll, kit, tex_voll=None, alt=w.bauen):   # voll und PC aus diesem Modell, die Quest-Fassung aus dem sparsamen Formensatz mit eigener Textur
        z = alt(voll, kit, tex_voll)
        if not quest: d = tempfile.mkdtemp(); q = morl(True); zq = q.bauen(d, d, 1024); shutil.copy(f'{d}/{w.name}Quest.glb', f'{kit}/{w.name}Quest.glb'); shutil.rmtree(d); z['q'] = zq['q']
        return z
    w.bauen = bauen
    def federn(alt=w.federn): alt(); pendel(w); tod_legen(w)
    def feiner(n, alt=w.feiner):   # kleine und kantige Teile nicht weiter teilen, das spart ein Drittel der Dreiecke ohne sichtbaren Unterschied
        F, FG = w.F, w.FG; grob = np.array([(not p['rund']) or np.linalg.norm(np.ptp(p['m'].P, axis=0)) < .33 for p in w.teile]); k = FG >= 1000; k[k] = grob[FG[k] - 1000]; w.F, w.FG = F[~k], FG[~k]; a = alt(n); w.F, w.FG = F[k], FG[k]; b = alt(1); w.F, w.FG = F, FG; return tuple(np.concatenate(q) for q in ((a[0], b[0]), (a[1], b[1]), (a[2], b[2]), (a[3], b[3] + len(a[0])), (a[4], b[4])))
    w.federn, w.feiner = federn, feiner; return w


KERZEN = [(.600, 3.400, .200), (.505, 3.300, .385), (-.585, 3.360, .245)]


def torso(w, g, le, tu):
    # Wirbelsäule mit Dornfortsätzen
    W = [(0, 1.22, -.10), (0, 1.36, -.15), (0, 1.50, -.20), (0, 1.64, -.235), (0, 1.78, -.255), (0, 1.92, -.265), (0, 2.06, -.25), (0, 2.19, -.19), (0, 2.30, -.12), (0, 2.40, -.06)]; g.kette('Body', [(*p, .055) for p in W], KN2, k=.02)
    for i, p in enumerate(W): b = 1.15 - .035 * i; g.ei('Body', p, (.110 * b, .046, .090 * b), KN, k=.025); g.kette('Body', [(p[0], p[1], p[2] - .06, .035), (p[0], p[1] - .045, p[2] - .165 * b, .020)], KN2, k=.02); [g.kette('Body', [(s * .07, p[1], p[2] - .03, .030), (s * .165 * b, p[1] + .012, p[2] - .06, .018)], KN2, k=.02) for s in (1, -1)]
    g.kette('Body', [(0, 2.36, -.08, .075), (0, 2.47, -.02, .090)], KN2, k=.03)
    for i, (y, Rx, Rz, ab, end) in enumerate(((2.150, .330, .250, .03, 164), (2.045, .425, .295, .06, 166), (1.930, .475, .318, .09, 167), (1.810, .490, .325, .115, 167), (1.690, .470, .315, .13, 160), (1.575, .415, .290, .10, 118))):   # Rippen
        for s in (1, -1):
            t = np.radians(np.linspace(8, end, 9)); L = [(s * Rx * np.sin(a), y + .035 - ab * (a / np.pi) ** 1.3 * 1.5 + .03 * np.sin(a), .005 - Rz * np.cos(a), .036 - .006 * k / 8 if k else .044) for k, a in enumerate(t)]; g.kette('Body', L, [KN2] + [KN] * 6 + [KN2], sx=1.0, sy=1.35, seite=(0, .01, 1), k=.018)
    g.kette('Body', [(0, 2.175, .275, .085), (0, 2.05, .318, .066), (0, 1.72, .352, .060), (0, 1.60, .345, .030)], KN, sx=1.25, sy=.62, k=.03)
    for s in (1, -1):
        g.kette('Body', [(s * .06, 2.175, .275, .046), (s * .26, 2.255, .215, .040), (s * .48, 2.285, .060, .042), (s * .66, 2.245, -.02, .056)], [KN, KN2, KN], k=.02); g.kette('Body', [(s * .62, 2.24, -.06, .055), (s * .44, 2.20, -.215, .050), (s * .30, 1.86, -.290, .030)], KN2, sx=1.0, sy=.6, seite=(1, 0, 0), k=.05)   # Schlüsselbein, Schulterblatt
        g.kette('Body', [(s * .08, 1.28, -.12, .085), (s * .30, 1.40, -.06, .085), (s * .40, 1.36, .06, .070), (s * .30, 1.20, .14, .070), (s * .08, 1.13, .18, .055)], KN2, k=.05)
        # Tragriemen der Kiepe
        le.kette('Body', [(s * .33, 1.42, .330, .066), (s * .375, 1.70, .385, .066), (s * .395, 1.96, .365, .066), (s * .405, 2.17, .270, .066), (s * .410, 2.325, .095, .066), (s * .395, 2.300, -.120, .066), (s * .36, 2.10, -.30, .066)], LED, sx=1.25, sy=.21, seite=(1, 0, 0), k=.015)
    # Beinkleid und Gurt
    le.ei('Body', (0, 1.275, .01), (.425, .165, .295), HOSE, None, .06); le.quader('Body', (0, 1.52, 0), (.6, .10, .5), .01, HOSE, None, .02, 1)
    # Halstuch: Wulst, Latz, Zipfel
    t = np.linspace(0, TAU, 15); tu.kette('Body', [(.235 * np.sin(a), 2.270 + .035 * np.cos(a) * -1 + .018 * np.sin(3 * a), .040 + .225 * np.cos(a), .072 + .012 * np.sin(5 * a)) for a in t], TUCH, k=.03); tu.kette('Body', [(.29 * np.sin(a), 2.215 + .012 * np.sin(4 * a), .045 + .265 * np.cos(a), .050) for a in t], TUCH2, k=.03)
    tu.kette('Latz', [(0, 2.205, .325, .185), (.01, 2.06, .392, .125), (.0, 1.90, .412, .018)], TUCH, sx=1.0, sy=.20, k=.03); tu.kette('Latz', [(-.10, 2.20, .335, .050), (-.03, 2.06, .415, .030), (0, 1.93, .425, .010)], TUCH2, sy=.6, k=.03); tu.kette('Latz', [(.12, 2.20, .330, .045), (.05, 2.08, .412, .026)], TUCH2, sy=.6, k=.03)
    tu.ei('Body', (-.10, 2.215, -.225), (.075, .060, .055), TUCH, k=.02); tu.kette(['Zipfel', 'Zipfel2'], [(-.10, 2.21, -.24, .050), (-.17, 2.02, -.315, .075), (-.24, 1.78, -.340, .035)], TUCH, sx=1.0, sy=.24, k=.02); tu.kette(['Zipfel', 'Zipfel2'], [(-.09, 2.21, -.24, .045), (-.06, 2.04, -.330, .060), (-.03, 1.86, -.365, .028)], TUCH2, sx=1.0, sy=.24, k=.02)


def schaedel(w, k):
    H = 'Head'; k.ei(H, (0, 2.955, -.02), (.500, .430, .500), KN, None, .06); k.ei(H, (0, 2.86, -.28), (.370, .330, .270), KN, None, .10); k.ei(H, (0, 2.62, .24), (.290, .170, .230), KN, None, .10); k.ei(H, (0, 2.60, .36), (.215, .115, .155), KN, None, .05); k.ei(H, (0, 2.52, -.02), (.22, .10, .20), KN2, None, .08)
    for s in (1, -1):
        k.kette(H, [(s * .045, 2.945, .470, .058), (s * .16, 2.965, .480, .072), (s * .31, 3.035, .420, .080), (s * .455, 2.985, .265, .055)], KN, k=.05); k.kette(H, [(s * .135, 2.660, .430, .055), (s * .285, 2.670, .410, .078), (s * .420, 2.735, .285, .068), (s * .480, 2.800, .100, .044), (s * .470, 2.830, -.06, .035)], KN, k=.04); k.kette(H, [(s * .430, 2.965, .300, .050), (s * .440, 2.850, .315, .042), (s * .405, 2.745, .310, .048)], KN2, k=.03)
        k.ei(H, (s * .515, 2.800, .165), (.075, .125, .120), KND, None, .05, 1); k.ei(H, (s * .235, 2.835, .485), (.158, .122, .205), KND, (0, s * 14, s * -13), .035, 1); k.kette(H, [(s * .022, 2.755, .60, .020), (s * .058, 2.665, .60, .046)], KND, k=.018, op=1); k.kette(H, [(s * .060, 2.705, .480, .030), (s * .105, 2.655, .490, .024), (s * .090, 2.610, .505, .018)], KN, k=.02)
        # Unterkiefer
        k.kette('Jaw', [(s * .425, 2.700, .020, .044), (s * .415, 2.560, .045, .050), (s * .372, 2.425, .135, .058), (s * .255, 2.345, .350, .050), (s * .115, 2.325, .465, .052), (0, 2.328, .480, .048)], [KN2, KN2, KN, KN, KN], k=.026); k.ei('Jaw', (s * .075, 2.290, .500), (.062, .046, .046), KN, k=.03); k.kette('Jaw', [(s * .405, 2.52, .055, .040), (s * .330, 2.47, .180, .030), (s * .250, 2.43, .330, .024)], KN2, k=.03); k.kette('Jaw', [(s * .20, 2.318, .43, .010), (s * .23, 2.37, .425, .016)], KND, k=.012, op=1); k.kette('Jaw', [(0, 2.25, .56, .012), (0, 2.31, .545, .010)], KND, k=.02, op=1)
    k.kette(H, [(0, 2.80, .492, .036), (0, 2.745, .520, .030)], KN, k=.03); k.kette(H, [(-.20, 2.560, .470, .042), (0, 2.555, .530, .045), (.20, 2.560, .470, .042)], KN2, k=.03); k.kette('Jaw', [(-.21, 2.378, .435, .034), (0, 2.374, .500, .036), (.21, 2.378, .435, .034)], KN2, k=.03)
    k.kette(H, [(.16, 3.06, .50, .010), (.24, 2.98, .55, .012), (.30, 2.86, .50, .009), (.27, 2.74, .52, .012), (.33, 2.62, .44, .008)], KND, k=.012, op=1)   # Hiebnarbe über dem linken Auge
    def mal(P, C, N, g):
        x, y, z = P.T; q = np.abs(x); C = grubenstaub(P, C, N, g); d = np.sqrt(((q - .235) / .152) ** 2 + ((y - 2.835 - .22 * (q - .235)) / .118) ** 2); tief = maske(z, .30, .36) * maske(-z, -.56, -.44); C = misch(C, '#1a0f0e', .97 * maske(d, 1.06, .86) * maske(z, .12, .20)); C = misch(C, '#140c0c', .95 * maske(np.sqrt((x / .080) ** 2 + ((y - 2.700) / .085) ** 2), 1.05, .8) * maske(z, .30, .38) * maske(-z, -.545, -.50)); C = misch(C, '#2a1c18', .75 * maske(np.abs(y - 2.468), .055, .015) * maske(z, .25, .34) * maske(q, .30, .24)); return C
    def schein(P, C, N, g):
        q = np.abs(P[:, 0]); d = np.linalg.norm(np.c_[q, P[:, 1], P[:, 2]] - [.228, 2.842, .40], axis=1); return lin('#ff9a28') * (np.exp(-(d / .088) ** 2) * .30)[:, None]
    k.malen.append(mal); k.glut = schein
    # Zähne: oben acht, unten acht, einer aus Gold
    for i in range(8):
        a = (i - 3.5) / 3.5; x = a * .218; z = .560 - .115 * a * a; b = .056 if 1 < i < 6 else .050; c = '#fff4d4' if i % 3 else '#ecd6a0'
        zo = quader(b, .115 - .012 * (i % 2), .058, 'weiss', .016, 1, c, lf=True).r(0, a * 26, (-1) ** i * 2.0).t(x, 2.500, z); w.teil(zo if i != 5 else zo.f(MESSING), H)
        if i != 2: w.teil(quader(b * .92, .105 + .010 * (i % 2), .052, 'weiss', .015, 1, c, lf=True).r(0, a * 26, (-1) ** i * -2.5).t(x * .96, 2.420, z - .024), 'Jaw')
    for s in (1, -1):
        w.auge(f'Auge{s}', (s * .228, 2.842, .385), .066, (s * .10, .02, 1), '#ff9a1c', '#fffbe0', '#8a2c08', gross=1.5, pup=.46, form=(1.08, .96), neig=8, platt=.85, glut='#ffc24a', licht=False)
        for j, (dx, dy, dz, l, rr) in enumerate(((.24, .150, -.16, 1.0, .046), (.33, .060, -.20, .8, .036), (.13, .190, -.05, .62, .032))): p = V3(s * .245, 2.875, .450); w.teil(dorn(p, p + V3(s * dx, dy, dz) * l * 1.25, rr, '#fff0b0', '#ff7a14', (s * .05, .08, 0), 6, 5, 'weiss', .6, .02), f'Wisch{s}', glut='#ffa030')


def glieder(w, g, le):
    for s in (1, -1):
        A, E, L, K_, F = f'Arm{s}', f'Elbow{s}', f'Leg{s}', f'Knee{s}', f'Foot{s}'; a, e = w.P[A], w.P[E]; G = LICH if s > 0 else HELD; ax = V3(1, 0, 0) if s > 0 else STIEL; aus = HOCH if s > 0 else V3(-1, 0, 0); d = norm(G - e); q = norm(np.cross(d, HOCH)) * .042; W = G - d * .235
        g.ei(A, a + V3(-s * .02, .02, 0), (.120, .115, .115), KN, k=.03); g.kette(A, [(*a, .092), (*(a * .72 + e * .28), .062), (*(a * .34 + e * .66), .058), (*(e + V3(0, .02, 0)), .078)], [KN, KN, KN2], k=.03); [g.ei(A, e + V3(s * x, .0, .0), (.052, .062, .062), KN, k=.025) for x in (.062, -.062)]
        g.ei(E, e - d * .075 + V3(0, .01, 0), (.055, .060, .070), KN2, k=.03); g.kette(E, [(*(e + q), .058), (*(e * .55 + W * .45 + q * 1.25), .036), (*(W + q * .8), .050)], [KN, KN2], k=.018); g.kette(E, [(*(e - q), .050), (*(e * .55 + W * .45 - q * 1.35), .033), (*(W - q * .8), .046)], [KN2, KN], k=.018); faust(g, G, e, ax, aus, kn=E if s > 0 else 'Hand-1')
        # Stulpe
        b0, b1 = e * .62 + W * .38, e * .06 + W * .94; le.kette(E, [(*b0, .108), (*(b0 * .5 + b1 * .5), .098), (*b1, .092)], LED, k=.02)
        for t, R, h in ((.04, .116, .040), (.96, .100, .036)): w.teil(reif(b0 * (1 - t) + b1 * t, d, R, h, .015, MESSING, 18), E)
        for t in (.34, .66): p = b0 * (1 - t) + b1 * t; w.teil(reif(p, d, .106 - .004 * t, .034, .012, LED2, 16, 1, 'leder', False), E); w.teil(richten(quader(.056, .020, .050, 'metall', .006, 0, MESSING), p + V3(s * .108, .02, 0) * (1 if s else 1), V3(s, 0, 0), d), E)
        # Bein: Oberschenkel, Kniescheibe, Schienbein
        l, kn, f = w.P[L], w.P[K_], w.P[F]; g.ei(L, l + V3(s * .02, -.02, 0), (.120, .115, .115), KN, k=.03); g.kette(L, [(*l, .10), (*(l * .70 + kn * .30), .076), (*(l * .30 + kn * .70), .070), (*(kn + V3(0, .055, 0)), .088)], KN, k=.03); [g.ei(L, kn + V3(x, .045, -.01), (.066, .066, .080), KN, k=.03) for x in (.062, -.062)]; g.ei(K_, kn + V3(0, .02, .085), (.074, .080, .045), KN, k=.02)
        g.kette(K_, [(*(kn - V3(0, .06, 0)), .088), (*(kn * .5 + f * .5), .062), (*f, .070)], KN, k=.03); g.kette(K_, [(kn[0] + s * .075, kn[1] - .08, kn[2] - .02, .036), (f[0] + s * .07, f[1] + .10, f[2], .034)], KN2, k=.02)
        le.kette(L, [(s * .27, 1.23, .0, .215), (s * .385, 1.06, .035, .190), (s * .405, .985, .045, .188)], HOSE, k=.05); le.quader(L, (s * .41, .86, .05), (.30, .075, .30), .01, HOSE, (0, 0, s * 8), .015, 1)
        for i in range(6): t = TAU * i / 6 + .4 * s; le.kette(L, [(s * .405 + np.cos(t) * .17, .955, .045 + np.sin(t) * .17, .030), (s * .410 + np.cos(t) * .205, .895 - .02 * (i % 3), .045 + np.sin(t) * .205, .010)], '#5a3426', k=.02)   # Fransen
        # Stiefel
        bx, bz = f[0], f[2]; t0 = V3(kn[0] * .8 + bx * .2, .600, kn[2] * .75 + bz * .25); le.kette(K_, [(*t0, .168), (bx, .40, bz + .040, .152), (bx, .235, bz + .010, .160)], LED, sy=1.05, k=.04); le.kette(F, [(bx, .205, bz - .01, .152), (bx, .150, bz + .16, .150), (bx + s * .012, .130, bz + .335, .136)], LED, sx=1.02, sy=.95, k=.05); le.ei(F, (bx, .13, bz - .10), (.140, .125, .120), LED, k=.05); le.quader(F, (bx + s * .006, .036, bz + .130), (.160, .036, .300), .030, SOHLE, k=.010); le.quader(F, (bx, .044, bz - .105), (.146, .044, .085), .020, SOHLE, k=.008)
        for y in (.36, .30, .24) if fein_() else (): le.kette(K_, [(bx - .13, y, bz + .10, .016), (bx, y - .02, bz + .175, .020), (bx + .13, y, bz + .10, .016)], LED2, k=.02)   # Falten
        w.teil(reif(t0 + V3(0, .005, 0), (0, 1, .10), .172, .095, .030, LED2, 22, 1.0, 'leder'), K_); w.teil(reif(t0 + V3(0, .052, 0), (0, 1, .10), .186, .024, .016, MESSING, 22), K_); w.teil(reif((bx, .180, bz + .105), (0, .55, 1), .150, .050, .012, LED2, 16, .92, 'leder', False), F)
        for y, R in ((.455, .158), (.300, .160)): w.teil(reif((bx * .9 + t0[0] * .1, y, bz + .045), (0, 1, .1), R, .044, .012, '#5a2a1a', 18, 1.0, 'leder', False), K_); w.teil(quader(.070, .066, .020, 'metall', .006, 0, MESSING).t(bx * .9 + t0[0] * .1 + s * .02, y, bz + .045 + R + .012), K_); w.teil(quader(.034, .030, .026, 'leder', 0, 0, '#3a1a12').t(bx * .9 + t0[0] * .1 + s * .02, y, bz + .045 + R + .014), K_)
        kap = kugelteil((bx + s * .012, .122, bz + .335), (.166, .142, .166), EIS, 20, 'eisen'); m = kap.P[kap.F].mean(1)[:, 2] > bz + .335; kap.F = kap.F[m]; kap.K = kap.K[m]; w.teil(kap, F); w.teil(reif((bx + s * .012, .122, bz + .335), (0, 0, 1), .164, .032, .014, MESSING, 20, .855), F)   # Stahlkappe
        for i in range(5): t = np.radians(-60 + 30 * i); w.teil(kugelteil((bx + s * .012 + np.sin(t) * .160, .122 + np.cos(t) * .137, bz + .375), .015, MESSING, 6, 'metall'), F)
        for i in range(4): w.teil(kugelteil((bx + s * .168, .044, bz - .02 + .10 * i), (.010, .014, .014), EIS3, 5, 'metall'), F)
        # Knieeisen
        p = kn + V3(0, .02, .125); w.teil(richten(dreh([(0, .085), (.055, .070), (.100, .035), (.118, .0), (.118, -.012)][::-1], 14, 'eisen', EIS).s_(1, 1, 1.12), p, (s * .10, .06, 1)), K_); w.teil(richten(dreh([(.105, -.010), (.128, -.010), (.128, .014), (.108, .018)][::-1], 14, 'metall', MESSING).s_(1, 1, 1.12), p, (s * .10, .06, 1)), K_); w.teil(dorn(p + V3(0, .0, .07), p + V3(s * .02, .055, .205), .040, EIS2, STAHL, (0, -.03, 0), 6, 4, 'eisen', .8), K_)
        # Schulterstück: drei Platten, Messingrand, Nieten, Zeichen „Schlägel und Eisen“
        Q = f'Schulter{s}'; n = V3(s * .30, 1, .02); c = V3(s * .80, 2.235, .0)
        w.teil(richten(dreh([(0, .290), (.12, .278), (.225, .232), (.300, .160), (.345, .075), (.360, .0), (.348, -.012), (.31, .0)][::-1], 24, 'eisen', EIS), c, n), Q); w.teil(richten(dreh([(.345, .010), (.378, .004), (.384, -.018), (.366, -.036), (.340, -.022)][::-1], 24, 'metall', MESSING), c, n), Q)
        for i, (dy, R) in enumerate(((-.075, .338), (-.150, .312))): p = c - norm(n) * -dy * 1.0 + V3(s * .012 * i, 0, 0); w.teil(richten(dreh([(R - .03, .060), (R + .010, .040), (R + .024, -.030), (R + .012, -.050), (R - .02, -.040)][::-1], 22, 'eisen', EIS2 if i == 0 else EIS), p, n), A if i else Q); w.teil(richten(dreh([(R + .018, -.026), (R + .034, -.036), (R + .024, -.056), (R, -.050)][::-1], 22, 'metall', MESSING), p, n), A if i else Q)
        B_ = basis(n)
        for i in range(12): t = TAU * i / 12; w.teil(kugelteil(c + B_ @ V3(np.cos(t) * .335, .088, np.sin(t) * .335), .020, MESSING, 6, 'metall'), Q)
        z = B_ @ norm(V3(s * .62, .50, .62)); p = c + z * .346; u = norm(HOCH - z * z[1]); v = np.cross(u, z)
        for h in (1, -1): x = norm(u * .8 + v * h * .8); q = np.cross(z, x); w.teil(rohr([p - x * .115 - z * .022, p + z * .012, p + x * .100 - z * .010], .015, 6, 'metall', WARM), Q); w.teil(quader(.034, .072 if h > 0 else .060, .030, 'metall', .005, 0, WARM).mat(np.stack([x, q, z], 1)).t(*(p + x * .092 + z * .004)), Q)


def helm(w):
    H = 'Helm'; n = V3(0, 1, .045); B = basis(n); c = V3(0, 3.085, .0); an = lambda x, y, z: c + B @ V3(x, y, z)
    pr = [(0, .520), (.10, .517), (.20, .498), (.31, .452), (.405, .378), (.470, .280), (.508, .170), (.524, .070), (.530, .030), (.600, .018), (.680, -.012), (.735, -.050), (.742, -.072), (.722, -.082), (.62, -.045), (.535, -.022), (.46, -.02)]
    def beule(th, y): return 1 + .012 * np.sin(3 * th + 1) + .010 * np.sin(5 * th + y * 9)
    w.teil(richten(dreh(pr[::-1], 34, 'eisen', KUPF, mod=beule), c, n), H, mal=lambda P, N, C: misch(C * (1 + .20 * S3.nz(P, 5, 3, 3))[:, None], '#3a1a16', .6 * maske(S3.nz(P, 2.4, 11, 3), .15, .7)))
    w.teil(richten(dreh([(.722, -.040), (.752, -.050), (.762, -.070), (.748, -.092), (.720, -.086)][::-1], 34, 'metall', MESSING), c, n), H); w.teil(richten(dreh([(.522, .118), (.546, .112), (.552, .070), (.548, .036), (.520, .034)][::-1], 34, 'leder', KUPF2), c, n), H)
    for y, R in ((.122, .536), (.034, .556)): w.teil(richten(dreh([(R - .02, y + .014), (R + .010, y + .008), (R + .010, y - .008), (R - .02, y - .014)][::-1], 34, 'metall', MESSING), c, n), H)
    kr = lambda a: [an(np.sin(a) * (r_ + .010), y_ + .006, np.cos(a) * (r_ + .010)) for r_, y_ in ((.528, .10), (.512, .170), (.474, .280), (.408, .380), (.312, .455), (.20, .502), (.09, .522))]
    for k in range(6):
        a = TAU * k / 6; w.teil(rohr(spline(kr(a), 2), .028, 4, 'metall', MESSING, quer=np.array([(1.0, -.4), (1.0, .25), (.55, .5), (-.55, .5), (-1.0, .25), (-1.0, -.4)]), up=tuple(B @ V3(np.cos(a), 0, -np.sin(a)))), H)
        for j in (1, 3): p = V3(*kr(a)[j]); w.teil(kugelteil(p + norm(p - V3(0, 3.05, 0)) * .012, .019, WARM, 6, 'metall'), H)
    w.teil(richten(dreh([(0, .050), (.030, .046), (.060, .030), (.095, .022), (.110, .0), (.10, -.01)][::-1], 16, 'metall', MESSING), an(0, .512, 0), n), H)
    for i in range(18): a = TAU * (i + .5) / 18; w.teil(kugelteil(an(np.sin(a) * .555, .078, np.cos(a) * .555), .016, MESSING, 5, 'metall'), H)
    # Stirnlampe: Gehäuse, Hohlspiegel, Glas, Gitter, Stellrad, Karbidtank hinten
    z = norm(V3(0, .10, 1)); p = V3(0, 3.300, .455); w.teil(richten(dreh([(0, -.04), (.135, -.04), (.175, .0), (.190, .045), (.190, .115), (.212, .125), (.218, .165), (.198, .180), (.176, .172), (.168, .130)], 24, 'metall', '#8a5a34', hohl=False), p, z), H); w.teil(richten(dreh([(.180, .150), (.226, .152), (.232, .176), (.205, .192), (.178, .180)][::-1], 24, 'metall', MESSING), p, z), H)
    def glas(P, N, C): d = np.linalg.norm(np.cross(P - p, z), axis=1); return lin('#fffdf0') * (1 - maske(d, .02, .17))[:, None] + lin('#ffc850') * maske(d, .02, .17)[:, None]
    w.teil(richten(dreh([(0, .188), (.07, .182), (.13, .165), (.176, .140)][::-1], 22, 'weiss', '#ffffff'), p, z), H, mal=glas, glut=lambda P, N, C: C * 1.0)
    for k in range(3): a = np.pi * k / 3; e = V3(np.cos(a), np.sin(a), 0); e = norm(e - z * (e @ z)); w.teil(rohr([p + e * .205 + z * .172, p + e * .10 + z * .205, p + z * .214, p - e * .10 + z * .205, p - e * .205 + z * .172], .0095, 5, 'metall', MESSING), H)
    for a in range(8): t = TAU * a / 8; e = V3(np.cos(t), np.sin(t), 0); e = norm(e - z * (e @ z)); w.teil(kugelteil(p + e * .205 + z * .190, .012, WARM, 5, 'metall'), H)
    w.teil(richten(dreh([(0, .07), (.018, .07), (.018, .045), (.044, .045), (.044, .015), (.016, .015), (.016, 0)], 10, 'metall', MESSING), p + V3(.185, .0, .07), (1, 0, 0)), H); w.teil(richten(dreh([(0, .15), (.05, .145), (.085, .12), (.095, .09), (.095, -.09), (.085, -.12), (.05, -.145), (0, -.15)], 16, 'metall', '#b87a3a'), V3(0, 3.245, -.575), (0, 1, .10)), H); w.teil(rohr(spline([(.05, 3.38, -.56), (.36, 3.40, -.47), (.575, 3.34, -.10), (.545, 3.31, .27), (.23, 3.27, .52)], 5), .017, 6, 'leder', '#3a2a26'), H)
    # Kerzenstummel auf der Krempe, Flammen auf eigenen Knochen
    for i, (x, y, zz) in enumerate(KERZEN):
        h = y - 3.105; w.teil(dreh([(0, h), (.030, h - .002), (.040, h - .020), (.042, h * .5), (.050, .03), (.074, .010), (.082, -.02)], 11, 'weiss', '#fff0cc', mod=lambda th, yy, i=i: 1 + .08 * np.sin(5 * th + i) * (yy < .9)).t(x, 3.085, zz), H)
        for j in range(3 if fein_() else 0): t = 2.1 * j + i; w.teil(dorn((x + np.cos(t) * .040, y - .010, zz + np.sin(t) * .040), (x + np.cos(t) * .050, y - .05 - .035 * j - .02, zz + np.sin(t) * .050), .014, '#fff6dc', '#f0dcae', (0, 0, 0), 5, 3, 'weiss', .3, .6), H)
        w.teil(rohr([(x, y - .01, zz), (x + .004, y + .030, zz)], .006, 4, 'weiss', '#1c1210'), H); w.teil(flamme3((x, y + .012, zz), .135, .030, '#fff8d8', '#ff9a28', 7, 5, (.05, 0, .03)), f'Kerze{i}', glut='#ffd070')


def kiepe(w, r):
    B_ = 'Korb'; cx, cz, y0, y1, R0, R1 = 0, -.625, 1.20, 2.21, .255, .350; k = 14
    for i in range(k):
        a = TAU * i / k; d = V3(np.sin(a), 0, np.cos(a)); o = r.uniform(-.03, .04); p, q = V3(cx, y0 - .02 * (i % 2), cz) + d * R0, V3(cx, y1 + o, cz) + d * R1; w.teil(kante(p, q, TAU * (R0 + R1) / 2 / k * .97, .036, (HOLZ, DUNKEL, HOLZ2)[i % 3], tuple(d), .008), B_)
    for y, h, c in ((1.30, .070, EIS2), (1.66, .058, EIS), (2.06, .070, EIS2)):
        t = (y - y0) / (y1 - y0); R = R0 + (R1 - R0) * t + .020; w.teil(reif((cx, y, cz), (0, 1, 0), R, h, .013, c, 26, 1.0, 'eisen', False), B_)
        for i in range(7): a = TAU * (i + .5) / 7; w.teil(kugelteil((cx + np.sin(a) * (R + .012), y, cz + np.cos(a) * (R + .012)), .015, MESSING, 5, 'metall'), B_)
    w.teil(reif((cx, 2.200, cz), (0, 1, 0), R1 + .018, .050, .022, '#d8b080', 26, 1.0, 'seil'), B_); w.teil(dreh([(0, 1.24), (.24, 1.24), (.24, 1.215), (0, 1.215)], 18, 'altholz', '#8a6a50').t(cx, 0, cz), B_); w.teil(dreh([(0, 2.13), (.20, 2.11), (.335, 2.05), (.335, 2.00)], 18, 'kohle', '#3a3844').t(cx, 0, cz), B_)
    def ader(P, N, C): z = S3.zellen(P, 6.5, 5); return lin('#ff6a14') * (np.clip(1 - (z[:, 1] - z[:, 0]) * 9, 0, 1) ** 1.5 * maske(S3.nz(P, 2.5, 7, 2), -.25, .35))[:, None]
    for i in range(19) if fein_() else range(0, 19, 2):   # Kohle, einzelne Brocken mit Glut in den Rissen
        d_ = np.sqrt((i + .5) / 19); a = i * 2.39996; h = (.150 - .055 * d_) * r.uniform(.85, 1.2); m = brocken_(V3(1, .82, .92) * h, 700 + i, 9, ('#5c5a6c', '#46445a', '#74728a')[i % 3]); m = m.r(r.uniform(-40, 40), r.uniform(0, 360), r.uniform(-30, 30)).t(cx + np.cos(a) * d_ * .275, 2.185 + .27 * (1 - d_ ** 1.6), cz + np.sin(a) * d_ * .275); w.teil(m, B_, glut=ader if i % 3 != 1 else None, rund=False)
    for i in range(7 if fein_() else 4): a = i * 2.4; d_ = .05 + .030 * i; p = (cx + np.cos(a) * d_, 2.25 + .05 * (i % 2), cz + np.sin(a) * d_); w.teil(flamme3(p, .62 - .045 * i, .090 - .005 * i, '#ffe890', '#ff4a0c', 7, 6, (.08 * np.cos(a), 0, .08 * np.sin(a))), 'Korbglut', glut='#ff8a20')
    for s in (1, -1):   # Schnallen der Riemen, Seilrolle an der Seite
        for y, z in ((1.72, .412), (2.11, .335)): w.teil(quader(.170, .062, .022, 'metall', .006, 0, MESSING).r(-8 if y < 2 else -34, 0, s * 4).t(s * (.375 if y < 2 else .402), y, z), 'Body'); w.teil(quader(.105, .032, .030, 'leder', 0, 0, '#3a1a12').r(-8 if y < 2 else -34, 0, s * 4).t(s * (.375 if y < 2 else .402), y, z + .002), 'Body')
    t = np.linspace(0, 1, 46 if fein_() else 13); A = np.stack([.345 + .055 * t * 1.0, 1.62 + .155 * np.sin(t * TAU * (4 if fein_() else 1)), -.62 + .155 * np.cos(t * TAU * (4 if fein_() else 1))], 1); w.teil(rohr(A, .021 if fein_() else .035, 6, 'seil', '#e0c090'), B_); w.teil(rohr([(.30, 1.80, -.62), (.40, 1.82, -.62), (.45, 1.78, -.62)], .016, 6, 'eisen', EIS3), B_)


def hacke(w):
    W = 'Weapon'; G, t = HELD, STIEL; z = V3(0, 0, 1); u = norm(np.cross(t, z)); K = G + t * 1.205; at = lambda a, b, c=0: G + t * a + u * b + z * c
    w.teil(rohr(spline([at(-1.03, .010), at(-.70, -.012, .010), at(-.30, .004), at(.25, -.006, -.008), at(.75, .010), at(1.30, 0)], 5), lambda k: .046 + .010 * np.exp(-((k - .02) / .06) ** 2) + .006 * np.sin(k * 17), 10, 'eiche', '#f4a868', skal=.7), W)
    for i, (a, l) in enumerate(((-.20, .36), (.62, .15)) if fein_() else ()):   # Lederwicklung
        n = int(l / .034); s_ = np.linspace(0, 1, n * 8 + 1); B = basis(t); w.teil(rohr(np.array([G + t * (a + l * q) + B @ V3(np.cos(q * n * TAU) * .050, 0, np.sin(q * n * TAU) * .050) for q in s_]), .0155, 4, 'leder', LED2 if i else '#6a3422'), W)
    w.teil(richten(dreh([(0, -.075), (.040, -.070), (.066, -.040), (.070, .0), (.060, .035), (.046, .040)], 14, 'metall', MESSING), at(-1.03, .010), t), W); [w.teil(reif(at(a, 0), t, .050, .060, .016, c, 14, 1.0, 'eisen'), W) for a, c in ((-.92, EIS), (.88, EIS), (1.04, EIS2))]
    # Kopf: zwei geschmiedete Blätter, gestufter Querschnitt, blanke Schneiden, leuchtende Erzader
    quer = np.array([(1.0, 0), (.80, .34), (.42, .52), (-.42, .52), (-.80, .34), (-1.0, 0), (-.80, -.34), (-.42, -.52), (.42, -.52), (.80, -.34)]); kv = np.linspace(0, 1, 13) ** .92
    for sg, L, ab in ((1, .93, .40), (-1, 1.205, .56)):
        ax = lambda k, dz=0: K + u * sg * L * k + t * (.020 - ab * k ** 1.75) + z * dz; R = lambda k: .118 * (1 - k) ** .55 * (1 - .18 * np.sin(k * np.pi)) + .006
        m = rohr(np.array([ax(k) for k in kv]), lambda q: R(q), 10, 'eisen', '#9cacd4', quer=quer, up=(0, 0, 1), runde=False, skal=.8); h = np.abs((m.P - K) @ u) / L; e = np.abs(m.P[:, 2] - G[2]); sch = np.clip(1 - e / (.03 * (1 - h) + .004), 0, 1); m.C = m.C * (1 + .9 * maske(h, .60, 1.0) + .8 * sch * maske(h, .1, .4))[:, None]; w.teil(m, W, rund=False)
        for dz in (1, -1): w.teil(rohr(np.array([ax(k, dz * (R(k) * .52 + .001)) for k in np.linspace(.16, .80, 9)]), lambda q: .0135 * np.sin(np.pi * np.clip(q * .94 + .05, 0, 1)) + .003, 4, 'weiss', '#8ffff0'), W, glut='#3fe6d6')
        for k in (.17, .30): w.teil(richten(quader(.050, .25 - .22 * k, .150 - .10 * k, 'eisen', .010, 1, EIS2), ax(k), t - u * sg * ab * .5 * k, z), W)
    Q = np.stack([u, t, z], 1); w.teil(quader(.250, .300, .190, 'eisen', .022, 1, EIS, lf=True).mat(Q).t(*K), W); w.teil(quader(.285, .060, .215, 'metall', .010, 0, MESSING).mat(Q).t(*(K + t * .120)), W); w.teil(quader(.285, .060, .215, 'metall', .010, 0, MESSING).mat(Q).t(*(K - t * .120)), W); w.teil(richten(dreh([(0, .085), (.03, .08), (.05, .05), (.060, .0)], 10, 'eisen', EIS3), K + t * .15, t), W)
    for s in (1, -1):
        a, b = stein(K + z * s * .100, z * s, t, .088, .100, .040, '#7ff4e8', MESSING, .34); w.teil(a, W, glut=KALT, rund=False); w.teil(b, W, rund=False)
        w.teil(quader(.055, .34, .016, 'eisen', .004, 1, EIS2).mat(Q).t(*(K - t * .30 + z * s * .054)), W); [w.teil(kugelteil(K - t * q + z * s * .064, .013, MESSING, 5, 'metall'), W) for q in (.20, .30, .42)]


def laterne(w):
    L = 'Laterne'; p = LICH; c = V3(p[0] + .0, p[1] - .02, p[2]); dr = lambda pr, n, st, co, **k: dreh([(a, b) for a, b in pr], n, st, co, **k).t(*c)
    w.teil(rohr(spline([(p[0] - .205, p[1] - .415, p[2]), (p[0] - .200, p[1] - .20, p[2]), (p[0] - .120, p[1] - .035, p[2]), (p[0], p[1], p[2]), (p[0] + .120, p[1] - .035, p[2]), (p[0] + .200, p[1] - .20, p[2]), (p[0] + .205, p[1] - .415, p[2])], 4), .0165, 6, 'metall', MESSING), L)
    w.teil(dr([(0, -.150), (.030, -.152), (.040, -.175), (.024, -.190), (.050, -.205), (.078, -.215), (.078, -.250), (.100, -.262), (.150, -.310), (.215, -.355), (.245, -.372), (.245, -.392), (.215, -.405), (.10, -.40)], 20, 'eisen', '#8494c0'), L); w.teil(dr([(.225, -.362), (.258, -.374), (.262, -.394), (.235, -.406), (.21, -.398)], 20, 'metall', MESSING), L); w.teil(dr([(.070, -.212), (.090, -.222), (.090, -.244), (.070, -.252)], 14, 'metall', MESSING), L)
    for i in range(6): a = TAU * i / 6; w.teil(rohr([c + V3(np.cos(a) * .085, -.232, np.sin(a) * .085), c + V3(np.cos(a) * .090, -.236, np.sin(a) * .090)], .012, 4, 'weiss', '#1a1010'), L)
    def flam(P, N, C):
        q = P - c; y = (q[:, 1] + .585) / .17; x = np.abs(np.cross(q, [0, 1, 0]) @ norm(V3(0, 0, 1))); R = np.hypot(q[:, 0], q[:, 2]); a = np.arctan2(q[:, 2], q[:, 0]); k = np.exp(-((y + .1) / .75) ** 2) * (.62 + .38 * np.cos(a * 6) ** 2); return lin('#e8862a') * (1 - k)[:, None] + lin('#fff6cc') * k[:, None]
    w.teil(dr([(.172, -.405), (.186, -.46), (.190, -.60), (.186, -.74), (.172, -.795)], 24, 'weiss', '#ffffff'), L, mal=flam, glut=lambda P, N, C: C * .95)
    w.teil(dr([(.20, -.785), (.250, -.792), (.258, -.815), (.250, -.838), (.225, -.846), (.232, -.875), (.215, -.895), (0, -.895)], 20, 'eisen', '#8494c0'), L); w.teil(dr([(.235, -.790), (.268, -.800), (.270, -.822), (.245, -.836)], 20, 'metall', MESSING), L)
    for i in range(6): a = TAU * (i + .5) / 6; d = V3(np.cos(a), 0, np.sin(a)); w.teil(rohr([c + d * .212 + V3(0, -.39, 0), c + d * .216 + V3(0, -.80, 0)], .0145, 5, 'metall', MESSING), L); w.teil(kugelteil(c + d * .215 + V3(0, -.595, 0), .022, WARM, 6, 'metall'), L)
    for y in (-.50, -.69): w.teil(richten(dreh([(.200, -.007), (.216, -.007), (.216, .007), (.200, .007)], 20, 'metall', MESSING), c + V3(0, y, 0), HOCH), L)
    w.teil(richten(rohr(np.array([(np.cos(a) * .040, np.sin(a) * .040, 0) for a in np.linspace(0, TAU, 13)]), .010, 5, 'metall', MESSING, geschlossen=True), c + V3(0, -.118, 0), HOCH), L)


def schmuck(w):
    B = 'Body'; w.teil(reif((0, 1.372, .012), (0, 1, 0), .418, .125, .020, LED, 30, .745, 'leder', False), B); [w.teil(reif((0, y, .012), (0, 1, 0), .428, .020, .014, MESSING, 30, .75), B) for y in (1.438, 1.306)]
    for i in range(14):
        a = TAU * (i + .5) / 14
        if abs(np.sin(a)) > .25 or np.cos(a) < 0: w.teil(kugelteil((np.sin(a) * .438, 1.372, .012 + np.cos(a) * .330), .019, MESSING, 6, 'metall'), B)
    a, b = stein((0, 1.372, .345), (0, 0, 1), HOCH, .118, .142, .046, '#2a2c3a', MESSING, .42); w.teil(a, B, rund=False); w.teil(b, B, rund=False); a, _ = stein((0, 1.372, .382), (0, 0, 1), HOCH, .050, .062, .024, '#8ff6ec', None); w.teil(a, B, glut=KALT, rund=False)
    for s in (1, -1):   # Gürteltaschen mit Klappe
        T = f'Tasche{s}'; A = lambda m: m.r(0, s * 58, 0).t(s * .455, 1.245, .185); w.teil(A(quader(.190, .200, .110, 'leder', .024, 1, LED, lf=True)), T); w.teil(A(quader(.205, .095, .128, 'leder', .018, 0, LED2, lf=True).t(0, .062, 0)), T); w.teil(A(quader(.052, .050, .020, 'metall', .006, 0, MESSING).t(0, .020, .066)), T); w.teil(A(quader(.030, .130, .018, 'leder', .004, 1, '#3a1a12').t(0, .070, .064)), T)
    w.teil(kette(-.02, -.30, .066, .042, .0085, EIS3).t(.30, 1.315, .335) if fein_() else quader(.022, .30, .014, 'metall', 0, 0, EIS3).t(.30, 1.155, .335), 'Kettchen'); w.teil(rohr(np.array([(.30 + np.cos(a) * .046, .985 + np.sin(a) * .046, .335) for a in np.linspace(0, TAU, 13)]), .010, 5, 'metall', MESSING, geschlossen=True), 'Kettchen')
    for i, (dx, l) in enumerate(((-.025, .150), (.012, .175), (.040, .135))): q = V3(.30 + dx, .945, .335 + .012 * i); w.teil(rohr([q, q - V3(-dx * .5, l, 0)], .0095, 5, 'metall', (MESSING, EIS3, '#b87a3a')[i]), 'Kettchen'); w.teil(quader(.034, .030, .010, 'metall', 0, 0, (MESSING, EIS3, '#b87a3a')[i]).t(*(q - V3(-dx * .5 - .014, l - .02, 0))), 'Kettchen')
    # Erzherz: Kristallstock in Messingspangen, an Ketten zwischen den Rippen
    c = V3(0, 1.84, .02); H = 'Herz'
    for i, (R, h, x, y, z, ne, ri) in enumerate(((.105, .43, 0, -.20, 0, 0, 0), (.066, .28, .03, -.10, .03, 34, 70), (.060, .26, -.03, -.09, .02, 38, 285), (.058, .24, 0, -.08, .04, 44, 180), (.050, .22, .01, -.10, -.04, 48, 10), (.046, .20, -.02, -.12, .05, 72, 140), (.042, .18, .03, -.13, .04, 78, 215))): w.teil(stab(R, h, 40 + i, 'aqua', (AQT, AQ, AQ2)).r(ne, 0, 0).r(0, ri, 0).t(*(c + V3(x, y, z))), H, glut=lambda P, N, C: C * lin('#b0fff4') * 1.5, rund=False)
    for y, R in ((-.145, .096), (.060, .108)): w.teil(reif(c + V3(0, y, 0), HOCH, R, .026, .012, MESSING, 14), H)
    for a in (35, 145, 215, 325): d = V3(np.sin(np.radians(a)), 0, np.cos(np.radians(a))); w.teil(rohr(spline([c + d * .100 + V3(0, .06, 0), c + d * .22 + V3(0, .10, 0), c + d * V3(.40, 0, .27) + V3(0, .16, 0)], 3), .010, 4, 'eisen', EIS3), B)
    # Kristalle wachsen aus der linken Schulter, Kette über der rechten
    n = V3(.30, 1, .02)
    for i, (R, h, x, z, ne, ri) in enumerate(((.062, .33, .02, -.03, 14, 100), (.046, .25, .10, .06, 32, 60), (.042, .22, -.06, -.08, 30, 250), (.034, .17, .13, -.09, 48, 120), (.030, .14, -.02, .12, 44, 10))): w.teil(stab(R, h, 80 + i, 'aqua', (AQT, AQ, AQ2)).r(ne, 0, 0).r(0, ri, 0).t(.80 + x, 2.470 - abs(x) * .5 - abs(z) * .3, z), 'Schulter1', glut=lambda P, N, C: C * lin('#8ff6ea') * .55, rund=False)
    for i in range(11 if fein_() else 0): t = -1.25 + 2.5 * i / 10; d = V3(-.10, np.cos(t), np.sin(t)); p = V3(-.80, 2.235, 0) + V3(-.05, np.cos(t) * .315, np.sin(t) * .372); y = V3(0, -np.sin(t), np.cos(t)); w.teil(richten(glied(.105, .064, .0125, EIS3).r(0, 90 * (i % 2) + 20, 0), p, y, d), 'Schulter-1')


# ================================================================ Bewegungen. Trefferzeitpunkt im Clip = Ausholen der Simulation × 1,2
glocke = lambda p, m, b: np.exp(-((p - m) / b) ** 2)
NULL = {'Root.pos': (0, 0, 0), 'Root': (0, 0, 0), 'Body': (0, 0, 0), 'Head': (0, 0, 0), 'Jaw': (0, 0, 0), 'Arm1': (0, 0, 0), 'Arm-1': (0, 0, 0), 'Elbow1': (0, 0, 0), 'Elbow-1': (0, 0, 0), 'Weapon': (0, 0, 0), 'Fuss:Foot1': (0, 0, 0), 'Fuss:Foot-1': (0, 0, 0), 'Fuss:Foot1:k': 0, 'Fuss:Foot-1:k': 0}
def T(rp=None, b=None, h=None, j=None, l=None, le=None, r=None, re=None, w=None, f1=None, f2=None, root=None, **k):
    """Kurzform einer Pose: rp Wurzel, b Rumpf, h Kopf, j Kiefer, l/le linker Arm (Laterne), r/re rechter Arm (Hacke), w Hacke, f1/f2 Füße links/rechts."""
    d = {'Root.pos': rp, 'Body': b, 'Head': h, 'Jaw': None if j is None else (j, 0, 0), 'Arm1': l, 'Elbow1': None if le is None else (le if np.ndim(le) else (le, 0, 0)), 'Arm-1': r, 'Elbow-1': None if re is None else (re if np.ndim(re) else (re, 0, 0)), 'Weapon': w, 'Fuss:Foot1': f1, 'Fuss:Foot-1': f2, 'Root': root}; return {**{a: b for a, b in d.items() if b is not None}, **k}


def morl_bewegung(w):
    w.boden = [('Death', .70)]; F = {s: _bein(w, f'Leg{s}', f'Knee{s}', f'Foot{s}') for s in (1, -1)}; gr = w.gr
    # ---- Ruhe: Atem ohne Lunge, Laterne wiegt, Kiefer mahlt, Hacke wippt auf der Schulter
    leer(w, 'Idle', 2.8); w.schieb('Idle', 'Root', lambda p: (.030 * sin(p * TAU), .018 * (sin(p * TAU * 2) - 1), 0)); w.dazu('Idle', 'Body', lambda p: (3 + 1.8 * sin(p * TAU * 2 + 1), 3 * sin(p * TAU), -1.8 * sin(p * TAU))); w.dazu('Idle', 'Head', lambda p: (-1 + 2.5 * sin(p * TAU * 2 - .4) - 6 * glocke(p, .62, .07), 9 * sin(p * TAU - .3) + 6 * glocke(p, .62, .06), 4 * sin(p * TAU + 1) + 9 * glocke(p, .62, .06))); w.dazu('Idle', 'Jaw', lambda p: (3 + 2 * sin(p * TAU * 2) + 9 * glocke(p, .60, .025) + 9 * glocke(p, .66, .025) + 7 * glocke(p, .72, .025), 0, 0))
    w.dazu('Idle', 'Arm-1', lambda p: (-4 + 3 * sin(p * TAU * 2 + .4), 0, -3 - 2 * sin(p * TAU * 2))); w.dazu('Idle', 'Elbow-1', lambda p: (3 + 3 * sin(p * TAU * 2 + 1), 0, 0)); w.dazu('Idle', 'Weapon', lambda p: (4 * sin(p * TAU * 2 + 1.5), 0, 3 * sin(p * TAU))); w.dazu('Idle', 'Arm1', lambda p: (3 * sin(p * TAU + 1), 0, 4 + 3 * sin(p * TAU * 2 + .8))); w.dazu('Idle', 'Elbow1', lambda p: (5 + 5 * sin(p * TAU + .6), 4 * sin(p * TAU), 0)); ik(w, 'Idle')
    # ---- Gang: schwer, wiegend, Hacke trägt er vor sich, der Oberkörper federt
    def lauf(p):
        w.schieb('Move', 'Root', lambda p: (.040 * sin(p * TAU + .3), .045 * (-1 + cos(p * TAU * 2 - .6)) - .035, 0)); w.dazu('Move', 'Body', lambda p: (10 + 2.5 * sin(p * TAU * 2 + .3), -8 * cos(p * TAU), 5.5 * sin(p * TAU + .3))); w.dazu('Move', 'Head', lambda p: (-7 - 3 * sin(p * TAU * 2 - .5), 7 * cos(p * TAU), -4.5 * sin(p * TAU + .3))); w.dazu('Move', 'Jaw', lambda p: (5 + 5 * np.maximum(0, sin(p * TAU * 2 - 1.2)), 0, 0))
        w.dazu('Move', 'Arm1', lambda p: (17 * cos(p * TAU) - 4, 0, 7 + 2 * sin(p * TAU * 2))); w.dazu('Move', 'Elbow1', lambda p: (12 + 12 * cos(p * TAU - .5), 0, 0)); w.dazu('Move', 'Arm-1', lambda p: (-14 * cos(p * TAU) - 10, 0, -7)); w.dazu('Move', 'Elbow-1', lambda p: (-4 - 9 * cos(p * TAU - .5), 0, 0)); w.dazu('Move', 'Weapon', lambda p: (-5 + 6 * sin(p * TAU * 2 - .8), 0, -6 + 5 * sin(p * TAU)))
    gang(w, 'Move', 1.25, .36, .24, {F[1]: 0, F[-1]: .5}, .60, 26, lauf=lauf, zeh=.30)
    # ---- 0 Hieb (Treffer 0,78): Hacke über die Schulter, Schritt nach vorn, schräg in den Boden, Blatt steckt, herausreißen
    hieb = [(0, {}), (.34, T((-.04, -.10, -.16), (-10, -26, -4), (4, 22, 2), 6, (-22, 0, 14), -10, (-96, 0, -34), -28, (0, 78, 20), f2=(0, 0, -.22))), (.62, T((-.05, -.12, -.24), (-18, -36, -6), (8, 32, 2), 10, (-34, 0, 18), -20, (-138, 0, -30), -36, (0, 90, 44), f1=(0, .16, .16), f2=(0, 0, -.24), **{'Fuss:Foot1:k': -18})), (.70, T((.0, -.10, -.02), (-4, -18, 0), (0, 14, 0), 22, (-20, 0, 22), -20, (-128, 0, -18), -20, (0, 92, 46), f1=(0, .10, .40), **{'Fuss:Foot1:k': -12})),
        (.78, T((.05, -.30, .34), (34, 20, 6), (-18, -10, 0), 30, (30, 0, 26), -10, (-66, -8, 6), 22, (0, 96, 62), f1=(0, 0, .52), f2=(0, 0, -.24), **{'Fuss:Foot1:k': 0})), (.88, T((.05, -.34, .36), (38, 24, 7), (-20, -14, 0), 22, (36, 0, 30), -6, (-60, -10, 8), 24, (0, 96, 66))), (1.02, T((.03, -.28, .26), (30, 18, 5), (-12, -10, 0), 10, (18, 0, 20), -8, (-58, -6, 2), 14, (0, 90, 52))), (1.35, NULL)]
    posen(w, 'Attack_Hieb', 1.35, hieb); posen(w, 'Attack', 1.35, hieb)
    # ---- 1 Sprung (Absprung 0,90, Landung 1,74): Hocke, Laterne nach hinten, Flug mit erhobener Hacke, Einschlag
    posen(w, 'Attack_Sprung', 2.35, [(0, {}), (.55, T((0, -.42, -.12), (30, -8, 0), (-22, 6, 0), 6, (46, 0, 18), 10, (34, 0, -30), 6, (0, 60, 10))), (.82, T((0, -.52, -.16), (36, -10, 0), (-28, 8, 0), 10, (58, 0, 24), 14, (44, 0, -34), 8, (0, 70, 14), f1=(0, 0, 0), f2=(0, 0, 0))), (.95, T((0, .10, .06), (4, -4, 0), (-10, 4, 0), 30, (-30, 0, 40), -20, (-80, 0, -30), -20, (0, 84, 30), f1=(0, .06, -.16), f2=(0, .10, -.24), **{'Fuss:Foot1:k': 40, 'Fuss:Foot-1:k': 44})),
        (1.30, T((0, .16, .06), (-22, 0, 0), (2, 0, 0), 38, (-60, 0, 62), -40, (-150, 0, -14), -40, (0, 90, 50), f1=(.02, .46, .10), f2=(-.02, .34, -.22), **{'Fuss:Foot1:k': 10, 'Fuss:Foot-1:k': 34})), (1.62, T((0, .02, .08), (4, 0, 0), (-10, 0, 0), 34, (-30, 0, 60), -20, (-134, 0, -8), -26, (0, 92, 46), f1=(.05, .16, .20), f2=(-.05, .14, -.06), **{'Fuss:Foot1:k': -8, 'Fuss:Foot-1:k': 6})), (1.74, T((0, -.56, .10), (46, 0, 0), (-34, 0, 0), 26, (24, 0, 56), -6, (-62, 0, 6), 20, (0, 94, 60), f1=(.12, 0, .22), f2=(-.12, 0, -.10), **{'Fuss:Foot1:k': 0, 'Fuss:Foot-1:k': 0})),
        (1.90, T((0, -.46, .10), (42, 0, 0), (-28, 0, 0), 12, (30, 0, 44), 0, (-58, 0, 4), 18, (0, 92, 58))), (2.35, NULL)])
    # ---- 2 Wirbel (Welle 1,32): eindrehen, anderthalb Umdrehungen mit ausgestreckter Hacke, dann Schlag in den Boden; Raserei: zweite Umdrehung, zweiter Schlag bei 2,52
    def wirbel(name, T_, zwei):
        A = [(0, {}), (.40, T((0, -.20, -.04), (8, -44, 0), (0, 36, 0), 8, (-10, 0, 30), 0, (-60, 30, -40), 16, (0, 20, 30))), (.56, T((0, -.24, -.04), (10, -54, 0), (0, 44, 0), 14, (-14, 0, 38), 0, (-66, 34, -52), 20, (0, 24, 36))), (1.18, T((0, -.12, 0), (4, 6, 0), (-4, 10, 0), 34, (-40, 0, 74), 14, (-58, 0, -70), 20, (0, 10, 40))), (1.32, T((0, -.44, .06), (40, 14, 4), (-28, -8, 0), 24, (20, 0, 60), 0, (-64, -6, 4), 22, (0, 94, 62))), (1.46, T((0, -.42, .06), (38, 12, 4), (-24, -6, 0), 14, (22, 0, 50), 0, (-62, -6, 4), 22, (0, 94, 62)))]
        A += [(1.72, T((0, -.22, 0), (8, -40, 0), (0, 32, 0), 12, (-14, 0, 40), 0, (-62, 32, -48), 18, (0, 22, 34))), (2.36, T((0, -.08, 0), (0, 6, 0), (-6, 8, 0), 38, (-60, 0, 84), 14, (-88, 0, -60), 0, (0, 30, 44))), (2.52, T((0, -.56, .08), (48, 10, 4), (-36, -6, 0), 32, (24, 0, 66), 0, (-60, -6, 6), 24, (0, 96, 62))), (2.68, T((0, -.50, .08), (44, 8, 4), (-30, -4, 0), 18)), (T_, NULL)] if zwei else [(T_, NULL)]
        posen(w, name, T_, A); c = w.clips[name]; t = c['t']; runde = lambda a, b, n: 360 * n * np.interp(t, *_weich(a, b)); y = runde(.50, 1.30, 1) + (runde(1.66, 2.50, 1) if zwei else 0); q = quats(np.stack([0 * y, y, 0 * y], 1)); c['rot']['Root'] = qm(q, c['rot'].get('Root', np.tile([0, 0, 0, 1.0], (len(t), 1))))
    wirbel('Attack_Wirbel', 2.05, False); wirbel('Attack_Wirbel_Raserei', 3.15, True)
    # ---- 3 Totenruf (Ruf 1,44): Laterne hoch, Stiel zweimal auf den Boden, Schädel im Nacken, Kiefer klappert
    ruf = dict(l=(-140, 0, 22), le=-14); posen(w, 'Attack_Totenruf', 2.6, [(0, {}), (.40, T((0, -.16, -.04), (16, -10, 0), (12, 0, 0), 4, (-40, 0, 26), -30, (-40, 0, -16), -34, (0, 0, -10))), (.72, T((0, -.02, .0), (-8, 6, 0), (-10, 0, 0), 24, (-118, 0, 26), -20, (-58, 0, -14), -40, (0, 0, -14))), (.86, T((0, -.38, .06), (14, 10, 0), (-6, -4, 0), 34, (-128, 0, 24), -16, (-6, 0, -10), 12, (0, 0, -16))), (1.12, T((0, .0, .0), (-14, 4, 0), (-20, 0, 0), 26, **ruf, r=(-60, 0, -16), re=-38, w=(0, 0, -14))), (1.30, T((0, .02, -.02), (-18, 4, 0), (-28, 0, 0), 36, **ruf, r=(-66, 0, -18), re=-40, w=(0, 0, -14))),
        (1.44, T((0, -.30, .08), (18, 8, 0), (-30, 0, 0), 48, (-152, 0, 18), -10, (-4, 0, -8), 10, (0, 0, -18))), (1.60, T((0, -.24, .06), (8, 8, 0), (-34, 4, 4), 34, (-156, 0, 20), -10, (0, 0, -8), 12, (0, 0, -18))), (1.72, T(j=50, h=(-36, -4, -4))), (1.84, T(j=30, h=(-34, 4, 4))), (1.96, T(j=48, h=(-34, -3, -3))), (2.10, T((0, -.12, .02), (0, 4, 0), (-16, 0, 0), 20, (-90, 0, 18), -14, (-6, 0, -6), 4, (0, 0, -10))), (2.6, NULL)])
    # ---- 4 Steinschlag (Schlag 1,08): Hacke mit Schwung von unten gegen die Firste, Beben, Blick nach oben, ducken
    posen(w, 'Attack_Steinschlag', 1.95, [(0, {}), (.36, T((0, -.36, -.06), (34, -22, 0), (-14, 14, 0), 6, (26, 0, 22), 0, (28, 0, -34), 10, (0, 80, 40))), (.62, T((0, -.44, -.10), (40, -28, 0), (-22, 18, 0), 12, (34, 0, 28), 4, (40, 0, -38), 14, (0, 90, 52))), (.96, T((0, .04, .06), (-14, 10, 0), (-26, 0, 0), 34, (-20, 0, 46), -10, (-138, 0, -8), -10, (0, 92, 6), f2=(0, .10, .06), **{'Fuss:Foot1:k': 16, 'Fuss:Foot-1:k': 24})), (1.08, T((0, .17, .08), (-16, 14, 0), (-34, 0, 0), 44, (-30, 0, 56), -14, (-166, 0, -6), -4, (0, 92, 0), **{'Fuss:Foot1:k': 20})), (1.17, T((0, -.10, .02), (-10, 8, 0), (-32, 0, 0), 34, (-24, 0, 48), -16, (-140, 0, -10), -22, (0, 92, 22), f2=(0, 0, .06), **{'Fuss:Foot1:k': 0, 'Fuss:Foot-1:k': 0})),
        (1.40, T((0, -.30, .0), (22, 4, 0), (-12, 0, 0), 14, (-70, 0, 40), -46, (-60, 0, -20), -20, (0, 60, 10))), (1.55, T((0, -.32, .0), (24, 2, 0), (-8, 6, 0), 8, (-74, 0, 40), -50, (-54, 0, -20), -18, (0, 50, 8))), (1.95, NULL)])
    # ---- 5 Raserei (Ausbruch 1,68) und Schrei: krümmt sich, reißt die Arme auseinander, Kiepe und Augen lodern
    weit = T((0, .03, .02), (-24, 0, 0), (-32, 0, 0), 52, (-50, 0, 86), -30, (-58, 0, -84), -26, (0, 0, -20))
    posen(w, 'Attack_Raserei', 2.9, [(0, {}), (.45, T((0, -.34, -.06), (34, 0, 0), (26, 0, 0), 4, (-34, -30, -6), -46, (-34, 30, 6), -40, (0, 0, 10))), (.90, T((.01, -.42, -.08), (40, 4, 3), (30, -6, 6), 8, (-38, -34, -10), -56, (-38, 34, 10), -50, (0, 0, 14))), (1.10, T((-.01, -.42, -.08), (40, -4, -3), (30, 6, -6), 14)), (1.30, T((.01, -.44, -.08), (42, 4, 3), (32, -6, 6), 8)), (1.68, weit), (1.82, {**weit, 'Head': (-38, 9, 6), 'Jaw': (46, 0, 0), 'Body': (-26, 5, 2)}), (1.96, {**weit, 'Head': (-34, -9, -6), 'Jaw': (56, 0, 0), 'Body': (-24, -5, -2)}), (2.10, {**weit, 'Head': (-38, 8, 5), 'Jaw': (44, 0, 0), 'Body': (-26, 4, 2)}), (2.24, {**weit, 'Head': (-32, -6, -4), 'Jaw': (52, 0, 0), 'Body': (-22, -4, 0)}),
        (2.45, T((0, -.20, .04), (18, 0, 0), (-14, 0, 0), 20, (-10, 0, 34), -10, (-40, 0, -30), -10, (0, 40, 0))), (2.9, NULL)])
    posen(w, 'Schrei', 2.3, [(0, {}), (.42, T((0, -.26, -.10), (28, 0, 0), (22, 0, 0), 2, (-14, 0, 10), -30, (-16, 0, -14), -26, (0, 0, 6))), (.74, weit), (.92, {**weit, 'Head': (-37, 8, 5), 'Jaw': (44, 0, 0)}), (1.08, {**weit, 'Head': (-33, -8, -5), 'Jaw': (54, 0, 0)}), (1.24, {**weit, 'Head': (-37, 7, 4), 'Jaw': (42, 0, 0)}), (1.44, {**weit, 'Head': (-31, -4, 0), 'Jaw': (50, 0, 0), 'Body': (-20, 0, 0)}), (2.3, NULL)])
    posen(w, 'Hit', .5, [(0, {}), (.10, T((0, -.07, -.13), (-13, 12, 5), (-14, -14, 8), 30, (-16, 0, 20), -10, (-14, 0, -16), -8, (0, 0, -12))), (.24, T((0, -.05, -.08), (-4, 4, 2), (6, 6, -6), 8)), (.5, NULL)])
    # ---- Tod: Herz flackert, Knie brechen, Helm rollt davon, Hacke kippt aus der Hand, er stürzt vornüber
    posen(w, 'Death', 3.2, [(0, {}), (.20, T((0, .0, -.26), (-24, 14, 6), (-30, -12, 10), 50, (-44, 0, 50), -26, (-40, 0, -46), -24, (0, 0, -20), f2=(0, 0, -.34))), (.58, T((.08, -.12, -.16), (12, -14, -8), (14, 16, -12), 20, (-8, 0, 20), -10, (-14, 0, -20), 0, (0, 0, 10), f1=(0, 0, .12))), (.92, T((-.10, -.18, -.12), (2, 14, 8), (4, -16, 12), 34, (-22, 0, 28), -20, (-26, 0, -26), -10, (0, 0, -6))), (1.30, T((0, -.60, .02), (24, 0, 0), (22, 0, 0), 14, (-6, 0, 16), 4, (0, 0, -20), 10, (0, 0, 30))), (1.62, T((0, -.66, .04), (10, 6, 0), (-24, -8, 0), 52, (-30, 0, 30), -10, (-6, 0, -26), 6, (30, 0, 60))),
        (2.06, T((0, .16, -.30), (6, 0, 0), (-18, 10, 0), 24, (-100, 0, 34), -10, (-96, 0, -40), -10, (60, 0, 84), root=(80, 0, 0))), (2.20, T((0, .24, -.30), (6, 0, 0), (2, 14, 0), 10, (-84, 0, 44), -8, (-80, 0, -48), root=(75, 0, 0))), (2.40, T((0, .20, -.30), (4, 0, 0), (-10, 20, 0), 20, (-94, 0, 52), -6, (-88, 0, -52), -6, root=(85, 0, 0))), (3.2, T((0, .20, -.30), (4, 0, 0), (-6, 24, 0), 14, (-94, 0, 54), -4, (-88, 0, -54), -4, root=(86, 0, 0)))], frei=[(0, 0), (1.66, 0), (2.04, 1), (3.2, 1)])
    RU = (0, 20, -90)
    for nm in ('Attack_Hieb', 'Attack'): fuehren(w, nm, [(0, *RU), (.34, -28, 24, -34), (.62, -98, 12, 0), (.70, -44, 8, 0), (.78, 80, -4, 0), (.88, 71, -6, 0), (1.02, 48, 0, -14), (1.35, *RU)])
    fuehren(w, 'Attack_Sprung', [(0, *RU), (.55, 46, 16, -18), (.82, 60, 14, -6), (.98, 4, 14, 0), (1.30, -108, 4, 0), (1.62, -52, 2, 0), (1.74, 56, 0, 0), (1.90, 66, 0, 0), (2.35, *RU)])
    A = [(0, *RU), (.40, -22, 58, -24), (.56, -8, 76, 0), (1.10, 0, 86, 0), (1.21, -44, 26, 0), (1.32, 70, 0, 0), (1.46, 71, 0, 0)]; fuehren(w, 'Attack_Wirbel', A + [(2.05, *RU)]); fuehren(w, 'Attack_Wirbel_Raserei', A + [(1.74, -6, 78, 0), (2.28, 0, 88, 0), (2.40, -44, 26, 0), (2.52, 52, 0, 0), (2.68, 58, 0, 0), (3.15, *RU)])
    fuehren(w, 'Attack_Totenruf', [(0, *RU), (.40, -8, 24, -100), (.72, 0, 10, -135), (.86, 0, 2, -140), (1.12, 5, 14, -135), (1.30, 8, 16, -135), (1.44, 0, 2, -140), (2.10, 0, 4, -130), (2.6, *RU)]); fuehren(w, 'Attack_Steinschlag', [(0, *RU), (.36, 38, 14, -16), (.62, 60, 10, 0), (.76, 30, 8, 0), (.98, -98, 5, 0), (1.08, -57, 3, 0), (1.17, -66, 3, 0), (1.40, -20, 14, -50), (1.55, -10, 16, -70), (1.95, *RU)])
    fuehren(w, 'Attack_Raserei', [(0, *RU), (.45, 12, 10, -110), (.90, 18, 6, -120), (1.30, 18, 6, -120), (1.68, -4, 32, -90), (1.96, 0, 36, -90), (2.24, -4, 32, -90), (2.45, 0, 24, -90), (2.9, *RU)]); fuehren(w, 'Schrei', [(0, *RU), (.42, 8, 12, -105), (.74, -4, 32, -90), (1.08, 0, 36, -90), (1.44, -4, 32, -90), (2.3, *RU)]); 
    from k_kampf import morl_kampf; morl_kampf(w, T, NULL, fuehren); handgelenk(w); nebenbei(w)


def _qinv(q): return q * [-1, -1, -1, 1]
def _qmat(M):
    """Drehmatrizen (n, 3, 3) -> Quaternionen (x, y, z, w), stetig entlang der Zeit."""
    M = M / np.linalg.norm(M, axis=1, keepdims=True); d = np.stack([M[:, 0, 0] - M[:, 1, 1] - M[:, 2, 2], M[:, 1, 1] - M[:, 0, 0] - M[:, 2, 2], M[:, 2, 2] - M[:, 0, 0] - M[:, 1, 1], M[:, 0, 0] + M[:, 1, 1] + M[:, 2, 2]], 1); i = d.argmax(1); q = np.empty((len(M), 4)); o = lambda a, b, v: M[:, a, b] + v * M[:, b, a]; X = np.stack([1 + d[:, 0], o(1, 0, 1), o(0, 2, 1), o(2, 1, -1)], 1); Y = np.stack([o(1, 0, 1), 1 + d[:, 1], o(2, 1, 1), o(0, 2, -1)], 1); Z = np.stack([o(0, 2, 1), o(2, 1, 1), 1 + d[:, 2], o(1, 0, -1)], 1); W = np.stack([o(2, 1, -1), o(0, 2, -1), o(1, 0, -1), 1 + d[:, 3]], 1); q = np.stack([X, Y, Z, W], 1)[np.arange(len(M)), i]; q /= np.linalg.norm(q, axis=1, keepdims=True)
    for k in range(1, len(q)): q[k] = -q[k] if q[k] @ q[k - 1] < 0 else q[k]
    return q
def _slerp(a, b, u):
    d = (a * b).sum(1, keepdims=True); b = np.where(d < 0, -b, b); th = np.arccos(np.clip(np.abs(d), 0, 1)); s = np.sin(th); u = u[:, None]; q = np.where(s > 1e-4, (np.sin((1 - u) * th) * a + np.sin(u * th) * b) / np.maximum(s, 1e-9), a * (1 - u) + b * u); return q / np.linalg.norm(q, axis=1, keepdims=True)
_u0 = norm(np.cross(STIEL, V3(0, 0, 1))); _R0 = np.stack([V3(0, 1, 0), V3(0, 0, -1), np.cross(V3(0, 1, 0), V3(0, 0, -1))], 1) @ np.stack([STIEL, _u0, np.cross(STIEL, _u0)], 1).T   # Grundhaltung: Stiel senkrecht, langes Blatt nach vorn
def fuehren(w, name, L):
    """Hacke im Raum führen: L = [(Zeit, Schwung, Neigung, Drehung)]. Schwung 0 = Stiel oben, −90 = hinter dem Rücken, 90 = Spitze unten vor der Figur; Neigung nach rechts außen; Drehung −90 = Blatt quer (Ruhelage 0, 20, −90)."""
    c = w.clips[name]; T_, V = np.array([a[0] for a in L]), np.array([a[1:] for a in L], float); v = weichkurve(T_, V, c['t']); o = 0 * v[:, 0]; ziel = qm(qm(quats(np.stack([o, o, v[:, 1]], 1)), quats(np.stack([o, v[:, 2], o], 1))), qm(quats(np.stack([v[:, 0], o, o], 1)), np.tile(_qmat(_R0[None]), (len(o), 1)))); R, _ = w.welt(c); E = _qmat(R['Elbow-1']); Wz = c['rot'].get('Root'); ziel = qm(Wz, ziel) if Wz is not None else ziel; q = qm(_qinv(E), ziel)
    for k in range(1, len(q)): q[k] = -q[k] if q[k] @ q[k - 1] < 0 else q[k]
    c['rot']['Weapon'] = q
def handgelenk(w):
    """Die Faust dreht sich mit dem Stiel um das Handgelenk; um seine eigene Achse gleitet der Stiel in der Faust."""
    d = HAND - w.P['Elbow-1'] ; h = HELD - HAND; ruhe = w.ruhe('Weapon')
    for nm, c in w.clips.items():
        q = c['rot'].get('Weapon'); n = len(c['t'])
        if q is None: continue
        a = q[:, :3] @ STIEL; tw = np.c_[a[:, None] * STIEL[None], q[:, 3]]; tw /= np.maximum(np.linalg.norm(tw, axis=1, keepdims=True), 1e-9); S_ = qm(q, _qinv(tw)); S_ = np.where(S_[:, 3:] < 0, -S_, S_)
        c['rot']['Hand-1'] = S_; c['pos']['Weapon'] = (c['pos'].get('Weapon', np.tile(ruhe, (n, 1))) - ruhe) + d + np.einsum('nij,j->ni', rm(S_), h)
def pendel(w):
    """Die Laterne hängt als echtes Pendel an der Faust: immer nach unten, mit Schwung; dreht sich nur mit dem Rumpf."""
    b, e, L = 'Laterne', w.E['Laterne'], .62
    for nm, c in w.clips.items():
        R, T_ = w.welt(c); n = len(c['t']); dt = c['t'][1] / 10; X = T_[e] + np.einsum('nij,j->ni', R[e], w.P[b] - w.P[e]); loop = nm in ('Idle', 'Move'); x = X[0] + V3(0, -L, 0); v = V3(0, 0, 0); out = np.empty((n, 3))
        for r in range(4 if loop else 1):
            for i in range(n - 1 if loop else n):
                out[i] = x; j = min(i + 1, n - 1)
                for u in range(10):
                    f = X[i] + (X[j] - X[i]) * (u + 1) / 10; x0 = x; v = v + (V3(0, -26, 0) - 3.2 * v) * dt; x = x + v * dt; q = x - f; q[1] = min(q[1], -.22 * np.linalg.norm(q)); x = f + q / max(np.linalg.norm(q), 1e-9) * L; v = (x - x0) / dt; v = v * min(1, 9 / max(np.linalg.norm(v), 1e-9))
        if loop: out[-1] = out[0]
        d = norm(out - X); z = R['Body'][:, :, 2]; y = np.unwrap(np.arctan2(z[:, 0], z[:, 2])); W_ = qm(np.stack([zwischen(V3(0, -1, 0), k) for k in d]), quats(np.stack([0 * y, np.degrees(y), 0 * y], 1))); q = qm(_qinv(_qmat(R[e])), W_)
        for k in range(1, n): q[k] = -q[k] if q[k] @ q[k - 1] < 0 else q[k]
        c['rot'][b] = q
def tod_legen(w):
    """Im Tod lösen sich Helm, Hacke und Laterne und fallen auf eigenen Bahnen zu Boden (Weltlage, je Schlüssel Zeit, Ort des Gelenks, Drehung)."""
    c = w.clips['Death']; t = c['t']
    for b, t0, L in (('Helm', 1.42, [(1.66, (.45, 2.75, 1.05), (70, 20, 60)), (1.90, (.95, 1.75, 1.75), (150, 40, 110)), (2.08, (1.22, .72, 2.10), (235, 60, 80)), (2.24, (1.34, .85, 2.25), (300, 70, 40)), (2.42, (1.44, .16, 2.36), (352, 80, 10)), (2.60, (1.46, .20, 2.38), (368, 84, -6)), (2.80, (1.47, .115, 2.39), (360, 85, 3)), (3.2, (1.47, .11, 2.39), (359, 85, 2))]), ('Weapon', 1.30, [(1.62, (-1.25, .95, .55), (38, 12, 25)), (1.90, (-1.48, .28, .62), (80, 20, 30)), (2.02, (-1.52, .22, .62), (79, 22, 26)), (2.16, (-1.54, .12, .62), (90, 22, 28)), (3.2, (-1.54, .11, .62), (90, 22, 28))]), ('Laterne', 1.72, [(1.98, (1.42, .72, 1.75), (25, 0, 55)), (2.14, (1.62, .34, 1.98), (50, 0, 92)), (2.30, (1.72, .42, 2.05), (66, 0, 84)), (2.48, (1.80, .29, 2.10), (74, 0, 91)), (3.2, (1.82, .285, 2.11), (76, 0, 90))])):
        R, T_ = w.welt(c); e = w.E[b]; i0 = int(np.searchsorted(t, t0)); qw = _qmat(R[b]); Q_ = [qw[i0]] + [quats(k[2])[0] for k in L]; X = np.array([T_[b][i0]] + [k[1] for k in L], float); Z = np.array([t[i0]] + [k[0] for k in L]); ort = weichkurve(Z, X, t[i0:]); j = np.clip(np.searchsorted(Z, t[i0:], 'right') - 1, 0, len(Z) - 2); u = np.clip((t[i0:] - Z[j]) / (Z[j + 1] - Z[j]), 0, 1); Q_ = np.array(Q_); ziel = _slerp(Q_[j], Q_[j + 1], u); n = len(t); E = _qmat(R[e]); lok = qm(_qinv(E[i0:]), ziel); ro = c['rot'].get(b, np.tile([0, 0, 0, 1.0], (n, 1))).copy(); ro[i0:] = lok
        for k in range(1, n): ro[k] = -ro[k] if ro[k] @ ro[k - 1] < 0 else ro[k]
        po = c['pos'].get(b, np.tile(w.ruhe(b), (n, 1))).copy(); po[i0:] = np.einsum('nji,nj->ni', rm(E[i0:]), ort - T_[e][i0:]); c['rot'][b], c['pos'][b] = ro, po


def _weich(a, b, n=24): u = np.linspace(0, 1, n); return a + (b - a) * u, u * u * (3 - 2 * u)


def nebenbei(w):
    """Schulterstücke folgen dem Arm zur Hälfte; Augenfeuer, Kiepe, Kerzen und Herz leben in jedem Clip."""
    RAGE = {'Attack_Laterne': [(0, .25), (1.0, .5), (1.2, 1.25), (3.4, .95), (5.5, 1.1), (6.3, .25)], 'Attack_Kristallader': [(0, .25), (.9, .5), (1.08, 1.2), (1.5, .9), (1.95, .25)], 'Attack_Raserei': [(0, .25), (.9, .5), (1.55, .8), (1.70, 1.35), (2.2, 1.2), (2.9, .5)], 'Schrei': [(0, .2), (.42, .4), (.76, 1.15), (1.44, 1.0), (2.3, .3)], 'Attack_Wirbel_Raserei': [(0, .4), (.6, .8), (2.4, 1.1), (3.15, .4)], 'Attack_Totenruf': [(0, .2), (1.1, .5), (1.44, 1.0), (1.9, .8), (2.6, .2)], 'Death': [(0, .4), (.2, .9), (.9, .5), (1.6, .25), (2.1, 0), (3.2, 0)]}
    for nm, c in w.clips.items():
        t = c['t']; D = t[-1]; n = len(t); p = t / D; aus = nm == 'Death'; R = np.interp(t, *zip(*RAGE[nm])) if nm in RAGE else np.full(n, .22) + (.35 * np.sin(np.pi * p) if nm.startswith('Attack') else 0); ex = lambda q: 1 - maske(t, q, q + .25) if aus else 1.0; fl = lambda f, ph: np.sin(TAU * np.round(f * D) * p + ph)
        def skal(b, x, y, z=None): z = x if z is None else z; c['scl'][b] = np.maximum(np.stack([np.broadcast_to(v, n) for v in (x, y, z)], 1), .002)
        for s in (1, -1):
            q = c['rot'].get(f'Arm{s}')
            if q is not None: k = np.where(q[:, 3:] < 0, -1, 1) * q * [.46, .46, .46, 1]; k[:, 3] += .54; c['rot'][f'Schulter{s}'] = k / np.linalg.norm(k, axis=1, keepdims=True)
            f = (.34 + .85 * R) * ex(1.7); skal(f'Wisch{s}', f * (1 + .10 * fl(5, s)), f * (1 + .22 * fl(4, 2 * s)), f * (1 + .15 * fl(6, 1 + s))); b = (1 + .22 * R + .05 * fl(3, s)) * ex(1.75); blink = 1 - .9 * glocke(p, .335, .012) if nm == 'Idle' else 1; skal(f'Auge{s}', b, b * blink, b)
        f = np.clip((R - .30) * 1.25, .002, 1.3) * ex(1.5); skal('Korbglut', f * (1 + .08 * fl(5, 1)), f * (1 + .18 * fl(4, 0)))
        for i in range(3): e = ex(.95 + .12 * i); skal(f'Kerze{i}', (1 + .12 * fl(4 + i, i)) * e, (1 + .24 * fl(3 + i, 2 * i)) * e)
        ph = TAU * np.round(1.05 * D) * p; schlag = np.maximum(0, np.sin(ph)) ** 6 + .6 * np.maximum(0, np.sin(ph - .9)) ** 6; h = (1 + .085 * schlag * (1 + R)) * (1 - .55 * maske(t, 1.9, 2.4) if aus else 1); skal('Herz', h, h)

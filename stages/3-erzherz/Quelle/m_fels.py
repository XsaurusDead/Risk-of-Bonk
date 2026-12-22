"""Gestein der Grube: Felsbrocken, Geröll, Kohle, Erzader, Kristalle, Tropfsteine, Säulen, Leuchtpilze, Knochen."""
from gruben import *
from sdf import smin, smax, cone, ellipsoid


def felsgruppe(teile_, seed, kohle=0, erz=0):
    m = M(); g = np.random.default_rng(seed)
    for i, (x, y, z, hx, hy, hz, c, c2, r) in enumerate(teile_[:je(voll=9, pc=9, q=4, pcf=3, qf=2)]): m = m + fels((hx, hy, hz), seed + i, 13 if i == 0 else 9, c, c2, 0.07 if i == 0 else 0.10, klein=i > 0, tief=-0.10).r(0, r, 0).t(x, y, z)
    for i in range(je(voll=kohle, pc=kohle, q=0, pcf=0, qf=0)): w, d = g.uniform(0, TAU), g.uniform(0.75, 1.05); m = m + brocken_(np.array([1, .8, .9]) * g.uniform(.035, .075), seed + 60 + i, 7).r(0, g.uniform(0, 360), 20).t(np.cos(w) * teile_[0][3] * d * 1.15, 0.03, np.sin(w) * teile_[0][5] * d * 1.15)
    return m


@modell('Fels_1', 'Grubenfels 1', 'Gestein', 'EL_Fels_1', stufen=2, ao=0.3, note='Gebrochener Schieferblock mit hellen Kanten, Kohlesplitter am Fuß')
def fels1(a): a += felsgruppe([(0.0, 0.31, 0.0, 0.41, 0.36, 0.36, FELS, FELS2, 0), (0.44, 0.10, 0.20, 0.17, 0.13, 0.16, NAVY, FELS2, 30), (-0.38, 0.09, 0.22, 0.13, 0.11, 0.15, NAVY, '#3a4460', 70), (0.16, 0.07, 0.42, 0.12, 0.09, 0.09, FELS2, NAVY, 10)], 3101, 5)
@modell('Fels_2', 'Grubenfels 2', 'Gestein', 'EL_Fels_2', stufen=2, ao=0.4, note='Hoher Block mit angelehnten Platten')
def fels2(a): a += felsgruppe([(-0.05, 0.50, 0.0, 0.76, 0.58, 0.62, FELS, FELS2, 15), (0.62, 0.20, 0.42, 0.27, 0.24, 0.30, NAVY, FELS2, 30), (-0.68, 0.18, 0.44, 0.28, 0.22, 0.26, NAVY, '#3a4460', 70), (0.08, 0.14, 0.76, 0.24, 0.18, 0.18, FELS2, NAVY, 10), (-0.30, 0.10, -0.58, 0.22, 0.14, 0.14, FELS2, NAVY, 50)], 3203, 7)
@modell('Fels_3', 'Grubenfels 3', 'Gestein', 'EL_Fels_3', stufen=2, ao=0.2, note='Flacher Brocken mit losen Stücken')
def fels3(a): a += felsgruppe([(0.0, 0.14, -0.04, 0.29, 0.17, 0.25, FELS, FELS2, 0), (0.22, 0.07, 0.18, 0.12, 0.09, 0.10, NAVY, FELS2, 40), (-0.24, 0.06, 0.20, 0.12, 0.08, 0.10, NAVY, '#3a4460', 80), (0.0, 0.05, 0.30, 0.09, 0.06, 0.08, FELS2, NAVY, 15), (-0.28, 0.05, -0.18, 0.09, 0.07, 0.08, FELS2, NAVY, 15)], 3307, 4)
@modell('Fels_4', 'Grubenfels 4', 'Gestein', 'EL_Fels_1', stufen=2, ao=0.3, note='Zweite Form des kleinen Blocks: gespalten, mit Kohleader')
def fels4(a):
    a += felsgruppe([(-0.17, 0.27, -0.02, 0.27, 0.32, 0.36, FELS, FELS2, 8), (0.30, 0.21, 0.04, 0.24, 0.25, 0.32, FELS2, FELS, -12), (0.02, 0.08, 0.40, 0.16, 0.10, 0.11, NAVY, FELS2, 20), (-0.42, 0.07, 0.24, 0.10, 0.09, 0.12, NAVY, '#3a4460', 60)], 3411, 4)
    if not fern(): a += sum((brocken_((0.07, 0.06, 0.13), 3450 + i, 7).t(0.085, 0.10 + 0.115 * i, -0.16 + 0.05 * i + 0.13 * (i % 2)) for i in range(je(voll=4, pc=4, q=2))), M())
@modell('Fels_5', 'Grubenfels 5', 'Gestein', 'EL_Fels_3', stufen=2, ao=0.2, note='Plattiger Bruch, übereinander gerutscht')
def fels5(a): a += felsgruppe([(0.02, 0.07, 0.0, 0.33, 0.08, 0.27, FELS2, FELS, 0), (-0.04, 0.17, -0.03, 0.26, 0.07, 0.22, FELS, FELS2, 24), (0.03, 0.25, -0.05, 0.16, 0.06, 0.15, FELS, '#9a8a98', -30), (0.24, 0.05, 0.28, 0.10, 0.06, 0.08, NAVY, FELS2, 40), (-0.28, 0.05, 0.26, 0.08, 0.06, 0.08, NAVY, '#3a4460', 80)], 3517, 4)


@modell('Geroell', 'Verbruch', 'Gestein', 'EL_Geroell', stufen=2, ao=0.7, note='Eingestürzte Firste: große Blöcke, Schutt, zersplitterte Stempel')
def geroell(a):
    g = np.random.default_rng(37); B = [(-0.2, 0.75, -0.5, 1.15, 0.85, 0.95), (1.05, 0.62, -0.35, 0.85, 0.72, 0.80), (-1.35, 0.55, -0.1, 0.80, 0.62, 0.78), (0.35, 1.62, -0.45, 0.85, 0.66, 0.72), (-0.75, 1.72, -0.75, 0.72, 0.62, 0.66), (0.95, 1.95, -0.95, 0.62, 0.52, 0.55), (-0.05, 2.45, -0.9, 0.60, 0.48, 0.52), (0.55, 0.45, 0.75, 0.62, 0.50, 0.55), (-0.60, 0.38, 0.95, 0.55, 0.43, 0.50), (1.85, 0.40, 0.45, 0.58, 0.46, 0.52), (-2.0, 0.30, 0.65, 0.42, 0.34, 0.42), (1.35, 0.25, 1.35, 0.36, 0.30, 0.34), (-1.35, 0.25, 1.35, 0.35, 0.28, 0.34)]
    for i, (x, y, z, hx, hy, hz) in enumerate(B[:je(voll=13, pc=13, q=11, pcf=8, qf=6)]): a += fels((hx, hy, hz), 3701 + i, 12, *[(FELS, FELS2), (NAVY, FELS2), (FELS2, FELS)][i % 3], 0.06, 1.6, tief=-2 if y > hy * 1.2 else -0.1).r(g.uniform(-12, 12), g.uniform(0, 360), g.uniform(-12, 12)).t(x, y, z)
    for i in range(je(voll=60, pc=22, q=6, pcf=0, qf=0)): w, d = g.uniform(-0.4, np.pi + 0.4), g.uniform(1.2, 2.3); a += brocken_(np.array([1, .75, .9]) * g.uniform(.05, .16), 3760 + i, 7, *[(FELS2,), (NAVY,), (KOHLE,)][i % 3], stoff=['stein', 'stein', 'kohle'][i % 3]).r(0, g.uniform(0, 360), g.uniform(-20, 20)).t(np.cos(w) * d * 1.08, 0.04, np.sin(w) * d * 0.80 - 0.1)
    for i, (p, q, r) in enumerate((((-1.7, 0.35, 0.9), (-0.55, 1.55, 0.15), 0.10), ((0.9, 0.05, 1.55), (0.15, 1.75, 0.10), 0.11), ((1.7, 1.15, 0.2), (0.5, 0.85, 0.75), 0.085))): a += stempel(p, q, r, c=ALTH, stoff='altholz', seed=3790 + i, splitter=(0, 0.22))


@modell('Kohlehaufen', 'Kohlehaufen', 'Gestein', 'EL_Kohlehaufen', stufen=2, ao=0.25, note='Glanzkohle in einzelnen Brocken mit muscheligem Bruch')
def kohlehaufen(a): a += haufen(150, 0.70, 0.67, 0.80, (0.055, 0.135), 41)


@modell('Erzader', 'Goldader', 'Gestein', 'EL_Erzader', stufen=2, ao=0.18, boden=False, note='Erz mit Goldnestern und Quarz, steckt in der Wand (Schauseite −Z)')
def erzader(a):
    g = np.random.default_rng(43); X = np.linspace(-0.62, 0.62, je(voll=8, pc=8, q=6, pcf=6, qf=5)); f = 8 / len(X)
    for i, x in enumerate(X): y = 0.17 * np.sin(x * 3.1 + 0.4) + g.uniform(-0.05, 0.05); a += fels((0.15 * f ** 0.8, g.uniform(0.13, 0.20), g.uniform(0.15, 0.20)), 4301 + i, 10, ['#e8e0e4', '#c8c0d0', '#d8ccc8'][i % 3], None, 0.08, 2.0, True, stoff='erz', tief=-2, schief=0.5).r(g.uniform(-20, 20), g.uniform(-25, 25), g.uniform(-30, 30)).t(x, y, 0.02)
    for i in range(je(voll=34, pc=16, q=6, pcf=3, qf=3)): x = g.uniform(-0.66, 0.66); y = 0.17 * np.sin(x * 3.1 + 0.4) + g.uniform(-0.13, 0.13); s = g.uniform(0.018, 0.045) * je(voll=1, pc=1.25, q=1.6, pcf=2.2, qf=2.2); a += brocken_((s, s * .8, s), 4350 + i, 6, ['#ffc84a', '#ffb030', '#ffe08a'][i % 3], stoff='metall', hell=0.3).r(g.uniform(0, 360), g.uniform(0, 360), 0).t(x, y, -0.13 - 0.05 * g.uniform(0, 1) + 0.10 * abs(x))
    if nah():
        for i in range(je(voll=16, pc=8, q=4)): x = g.uniform(-0.6, 0.6); a += stab(g.uniform(.010, .020), g.uniform(.05, .10), 4390 + i, 'glanz', ('#a08878', '#f0e4d8', '#ffffff'), 5).r(-90 + g.uniform(-35, 35), g.uniform(-30, 30), 0).t(x, 0.17 * np.sin(x * 3.1 + 0.4) + g.uniform(-0.10, 0.10), -0.13 + 0.08 * abs(x))


@modell('Stalagmit', 'Stalagmiten', 'Gestein', 'EL_Stalagmit', stufen=2, ao=0.25, note='Gewachsener Tropfstein mit Sinterwülsten')
def stalagmit(a):
    a += fels((0.40, 0.09, 0.37), 4501, 10, FELS2, FELS, 0.09, 1.8, True).t(0, 0.0, 0)
    for i, (x, z, r, h) in enumerate(((0.02, -0.02, 0.150, 0.99), (0.25, 0.10, 0.092, 0.60), (-0.24, 0.10, 0.088, 0.52), (-0.10, 0.28, 0.080, 0.36), (0.20, -0.22, 0.078, 0.46), (-0.27, -0.16, 0.070, 0.34), (0.36, -0.08, 0.055, 0.24), (0.10, 0.34, 0.050, 0.20))[:je(voll=8, pc=8, q=6, pcf=5, qf=4)]): a += tropfstein(r, h + 0.06, 4510 + i).t(x, -0.03, z)
@modell('Stalagmit_2', 'Stalagmiten 2', 'Gestein', 'EL_Stalagmit', stufen=2, ao=0.25, note='Zweite Form: zwei verwachsene Säulen')
def stalagmit2(a):
    a += fels((0.38, 0.08, 0.40), 4601, 10, FELS2, FELS, 0.09, 1.8, True).t(0, 0.0, 0)
    for i, (x, z, r, h) in enumerate(((-0.10, 0.02, 0.135, 0.86), (0.07, -0.06, 0.125, 0.66), (0.28, 0.16, 0.075, 0.38), (-0.30, 0.16, 0.070, 0.33), (0.02, 0.31, 0.066, 0.27), (-0.18, -0.26, 0.070, 0.40), (0.27, -0.24, 0.050, 0.22))[:je(voll=7, pc=7, q=5, pcf=4, qf=3)]): a += tropfstein(r, h + 0.06, 4610 + i, wulst=0.14).t(x, -0.03, z)


def _decke(a, L, seed):
    a += fels((0.47, 0.11, 0.43), seed, 10, FELS2, FELS, 0.09, 1.8, True, tief=-2).t(0, 0.03, 0)
    for i, (x, z, r, h) in enumerate(L[:je(voll=9, pc=9, q=6, pcf=5, qf=4)]): a += tropfstein(r, h, seed + 10 + i, ('#5a4f46', '#968670', '#d2c2a4'), -1).t(x, 0.05, z)
    if nah():   # Tropfen am Ende der längsten Zapfen
        for i, (x, z, r, h) in enumerate(L[:2]): p = (x, 0.03 - h, z); a.teil(dreh(spline([(0, 0.011), (0.0016, 0.005), (0.0034, 0.0), (0.0025, -0.0028), (0, -0.0038)], 3), voll_(je(voll=14, pc=6, q=5)), 'weiss', '#bdf4ff', hart=180).stoff('aqua').t(*p), p, Motion('tropfen', bob=0.45, bob_c=2 + i, smax=1.0, ph=0.3 * i))


@modell('Stalaktit', 'Stalaktiten', 'Gestein', 'EL_Stalaktit', stufen=2, ao=0.25, boden=False, note='Hängende Zapfen, an den Spitzen löst sich Wasser')
def stalaktit(a): _decke(a, [(0.0, 0.0, 0.150, 0.98), (0.24, 0.12, 0.095, 0.62), (-0.24, 0.08, 0.100, 0.70), (-0.08, 0.27, 0.080, 0.44), (0.16, -0.24, 0.085, 0.52), (-0.28, -0.18, 0.070, 0.36), (0.36, -0.10, 0.060, 0.30), (0.08, 0.34, 0.040, 0.22), (-0.38, 0.02, 0.040, 0.20)], 4701)
@modell('Stalaktit_2', 'Stalaktiten 2', 'Gestein', 'EL_Stalaktit', stufen=2, ao=0.25, boden=False, note='Zweite Form: Sinterfahne mit vielen dünnen Zapfen')
def stalaktit2(a): _decke(a, [(-0.16, 0.02, 0.110, 0.86), (0.20, -0.06, 0.115, 0.74), (0.02, 0.05, 0.085, 0.50), (0.36, -0.02, 0.060, 0.38), (-0.35, 0.10, 0.062, 0.42), (-0.05, -0.20, 0.060, 0.34), (0.16, 0.22, 0.055, 0.30), (-0.22, 0.26, 0.045, 0.24), (0.28, 0.20, 0.036, 0.18)], 4801)


@modell('Kristall', 'Leuchtkristall', 'Kristalle', 'EL_Kristall', stufen=2, ao=0.3, note='Stehende Kristalldruse mit Spaltflächen, Glimmpunkte steigen auf')
def kristall_(a):
    a += fels((0.46, 0.14, 0.46), 5001, 12, NAVY, '#2c3c58', 0.09, 1.8, True).t(0, 0.02, 0)
    L = [(0.0, 0.08, 0.0, 0.165, 1.40, 2, 0), (0.20, 0.08, 0.08, 0.110, 0.88, 22, 70), (-0.22, 0.08, 0.05, 0.105, 0.82, 24, -75), (0.06, 0.06, 0.24, 0.085, 0.62, 28, 12), (-0.07, 0.06, -0.22, 0.095, 0.72, 22, 190), (0.24, 0.05, -0.16, 0.070, 0.50, 34, 125), (-0.25, 0.05, 0.24, 0.060, 0.42, 38, -40), (0.30, 0.04, 0.26, 0.048, 0.30, 42, 50), (-0.36, 0.04, -0.10, 0.045, 0.30, 44, -100), (-0.10, 0.05, 0.36, 0.036, 0.22, 40, -10), (0.12, 0.05, -0.36, 0.036, 0.22, 40, 165)]
    a += druse(L[:je(voll=11, pc=11, q=8, pcf=6, qf=5)], 50); g = np.random.default_rng(5)
    if nah():
        for i in range(je(voll=12, pc=6, q=2)): w = g.uniform(0, TAU); a += stab(0.018, g.uniform(0.06, 0.13), 5080 + i, 'aqua', (AQT, AQ, AQ2), 5).r(g.uniform(10, 50), 0, 0).r(0, np.degrees(w) + 90, 0).t(np.cos(w) * 0.40, 0.05, -np.sin(w) * 0.40)
    funken(a, [(0.30, 0.95, 0.12), (-0.30, 1.10, 0.05), (0.10, 1.25, -0.25), (-0.12, 0.85, 0.32), (0.36, 1.30, -0.10)], seed=5)
@modell('Kristall_2', 'Leuchtkristall 2', 'Kristalle', 'EL_Kristall', stufen=2, ao=0.3, note='Zweite Form: schräg gewachsener Strahl')
def kristall2(a):
    a += fels((0.44, 0.13, 0.42), 5101, 12, NAVY, '#2c3c58', 0.09, 1.8, True).t(0, 0.02, 0)
    L = [(-0.08, 0.06, 0.0, 0.150, 1.18, 16, -70), (0.12, 0.08, -0.04, 0.140, 1.26, 9, 60), (0.30, 0.06, 0.12, 0.085, 0.66, 30, 80), (-0.10, 0.06, 0.24, 0.090, 0.60, 32, -20), (0.05, 0.05, -0.26, 0.080, 0.56, 28, 170), (-0.34, 0.05, 0.10, 0.060, 0.44, 44, -80), (0.14, 0.04, 0.32, 0.050, 0.34, 40, 25), (-0.24, 0.04, -0.24, 0.046, 0.30, 36, -140), (0.34, 0.04, -0.20, 0.044, 0.28, 40, 120)]
    a += druse(L[:je(voll=9, pc=9, q=7, pcf=5, qf=4)], 51); funken(a, [(-0.36, 0.95, 0.10), (0.34, 1.10, 0.05), (0.0, 1.30, -0.2)], seed=6)


@modell('Amethyst', 'Amethystdruse', 'Kristalle', None, stufen=2, ao=0.3, note='Violette Druse für Wände und Winkel (neu)')
def amethyst(a):
    g = np.random.default_rng(52); a += fels((0.34, 0.13, 0.30), 5201, 11, FELS2, '#3c3258', 0.09, 1.8, True).t(0, 0.03, 0); L = [(0, 0.08, 0, 0.085, 0.50, 4, 0)]
    for i in range(je(voll=26, pc=16, q=9, pcf=6, qf=5) - 1): w = i * 2.4; d = 0.06 + 0.26 * np.sqrt((i + 1) / 26); L.append((np.cos(w) * d, 0.08 - d * 0.12, np.sin(w) * d * 0.9, 0.065 - 0.10 * d + g.uniform(0, .012), 0.42 - d * 0.75 + g.uniform(-.05, .08), 8 + d * 130, 90 - np.degrees(w)))
    a += druse(L, 52, 'lila', (LIT, LI, LI2))


@modell('Felssaeule', 'Basaltsäule der Halle', 'Gestein', 'EL_Felssaeule', stufen=2, ao=0.5, note='Gebündelte Sechskantsäulen, von Kupferbändern gehalten, Kristalle am Fuß')
def felssaeule(a):
    g = np.random.default_rng(53); R = [(0, 0, 0.42, 5.55)] + [(np.cos(w) * 0.66, np.sin(w) * 0.66, 0.36, h) for w, h in zip(np.arange(6) * TAU / 6 + 0.2, (4.35, 3.25, 4.75, 2.75, 3.85, 4.45))] + [(np.cos(w) * 0.93, np.sin(w) * 0.93, 0.22, h) for w, h in zip(np.arange(6) * TAU / 6 + 0.72, (1.5, 0.95, 2.1, 1.2, 1.75, 0.8))]
    for i, (x, z, r, h) in enumerate(R[:je(voll=13, pc=13, q=13, pcf=7, qf=7)]): a += saeule6(r, h, 5310 + i, [FELS, NAVY, FELS2][i % 3]).r(0, g.uniform(-8, 8), 0).t(x, 0, z)
    from scipy.spatial import ConvexHull
    for y in (0.62, 1.95, 3.05):   # Eisenbänder folgen dem Umriss der Säulen, die bis in diese Höhe reichen
        Q = np.concatenate([np.stack([x + np.cos(np.arange(6) * TAU / 6) * r, z + np.sin(np.arange(6) * TAU / 6) * r], 1) for x, z, r, h in R[:13] if h > y + 0.15]); Q = Q[ConvexHull(Q).vertices]; mi = Q.mean(0); Q = mi + (Q - mi) * 1.012; Q = Q[::je(voll=1, pc=1, q=1, pcf=2, qf=2)]; P = np.c_[Q[:, 0], np.full(len(Q), y), Q[:, 1]]; P = np.vstack([P, P[:1]])
        a += bolzen([((m_[0], y, m_[2]), (m_[0] - mi[0], 0, m_[2] - mi[1])) for m_ in (P[:-1] + P[1:]) / 2], 0.030, MESSING)
        P = np.concatenate([[P[i] * 0.9 + P[i + 1] * 0.1, P[i] * 0.1 + P[i + 1] * 0.9] for i in range(len(P) - 1)] + [[P[0] * 0.9 + P[1] * 0.1]]) if S.art == 'voll' else P; a += rohr(P, 1, 4, 'eisen', EIS, 0.4, quer=np.array([[-0.012, -0.05], [0.014, -0.05], [0.014, 0.05], [-0.012, 0.05]]), geschlossen=True, runde=False, up=(0, 1, 0))
    if not fern():
        for i, w in enumerate((0.4, 1.7, 2.9, 4.3, 5.4)): x, z = np.cos(w) * 1.0, np.sin(w) * 1.0; a += druse([(x, 0.0, z, 0.06, 0.52, 14, 90 - np.degrees(w)), (x + .07, 0.0, z - .05, 0.045, 0.34, 30, 60 - np.degrees(w)), (x - .06, 0.0, z + .06, 0.04, 0.28, 30, 130 - np.degrees(w))], 5380 + i)


def saeule6(r, h, seed, c, n=6):
    """Sechskantige Basaltsäule aus Trommeln mit Querbrüchen, Kanten hell, Kopf schräg gebrochen."""
    g = np.random.default_rng(seed); k = je(voll=max(3, int(h / 0.42)), pc=max(2, int(h / 1.1)), q=1, pcf=1, qf=1); y = np.r_[0, np.sort(g.uniform(0.12, 0.92, k - 1)) * h, h] if k > 1 else np.array([0, h]); a0 = g.uniform(0, 0.4); f = je(voll=0.10, pc=0.09, q=0.0, pcf=0, qf=0); out = M()
    w = np.arange(n) * TAU / n + a0 + g.uniform(-0.10, 0.10, n); rr = r * g.uniform(0.92, 1.06, n); Q = np.stack([np.cos(w) * rr, np.sin(w) * rr], 1)
    if f: Q = np.concatenate([[Q[i] * (1 - f) + Q[i - 1] * f, Q[i] * (1 - f) + Q[(i + 1) % n] * f] for i in range(n)])
    m = len(Q); fase = 0.018 if S.art == 'voll' else 0
    for i in range(len(y) - 1):
        s = 1 + g.uniform(-0.035, 0.025) if k > 1 else 1; o = g.uniform(-0.012, 0.012, 2) if i else np.zeros(2); y0, y1 = y[i], y[i + 1]; top = np.zeros(m) if i < len(y) - 2 else 0.22 * r * (Q @ np.array([np.cos(seed), np.sin(seed)])) / r; ringe = [(y0, 1.0 - fase * 2), (y0 + fase, 1.0), (y1 - fase, 1.0), (y1, 1.0 - fase * 2)] if fase else [(y0, 1.0), (y1, 1.0)]
        ringe = ringe[:2] + ([((y0 + y1) / 2, 1 + g.uniform(-.012, .012))] if S.art == 'voll' else []) + ringe[2:]
        for j in range(m):
            p, q = Q[j] * s + o, Q[(j + 1) % m] * s + o; no = np.array([(q - p)[1], 0, -(q - p)[0]]); no = no / np.linalg.norm(no); no = no if no @ np.array([p[0], 0, p[1]]) > 0 else -no; V, C = [], []; lb = np.linalg.norm(q - p); schmal = f and j % 2 == 0
            for l, (yy, k_) in enumerate(ringe):
                dz = lambda jj: top[jj % m] if l >= len(ringe) - (2 if fase else 1) else 0
                V += [(p[0] * k_, yy + dz(j), p[1] * k_), (q[0] * k_, yy + dz(j + 1), q[1] * k_)]; C += [1.35 if schmal else 1.0 * (1.25 if fase and l in (0, len(ringe) - 1) else 1)] * 2
            V = np.array(V); R_ = len(ringe); F = np.concatenate([[(2 * l, 2 * l + 1, 2 * l + 3), (2 * l, 2 * l + 3, 2 * l + 2)] for l in range(R_ - 1)]); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) @ no; F = np.where(fn[:, None] < 0, F[:, ::-1], F); U = uv('stein', V[:, 1], np.tile([0, lb], R_), g.uniform(0, 1), min(1.0, 0.98 * STREIFEN['stein'][3] / max(lb, 1e-3))); e = M(V, np.tile(no, (len(V), 1)), U, None, None, F).f(c); e.C = np.clip(e.C * np.array(C)[:, None] * (0.72 + 0.28 * np.clip(V[:, 1] / 0.8, 0, 1))[:, None] * (1 + 0.05 * ((j * 7) % 3 - 1)), 0, 1); out = out + e
        yy = y1; k_ = ringe[-1][1]; V = np.array([[0, yy, 0]] + [((Q[j] * s + o)[0] * k_, yy + top[j], (Q[j] * s + o)[1] * k_) for j in range(m)]); F = np.array([(0, 1 + j, 1 + (j + 1) % m) for j in range(m)]); no = norm(np.cross(V[F[0, 1]] - V[0], V[F[0, 2]] - V[0])[None])[0]; F, no = (F[:, ::-1], -no) if no[1] < 0 else (F, no)
        if i == len(y) - 2 or S.art == 'voll': e = M(V, np.tile(no, (len(V), 1)), uv('stein', V[:, 0], V[:, 2] + 2), None, None, F).f(c); e.C = np.clip(e.C * 1.15, 0, 1); out = out + e
    return out


@modell('Felswand', 'Abbauwand', 'Gestein', 'EL_Felswand', stufen=2, ao=0.35, wand=False, note='Kohlenstoß: geschichteter Fels mit Kohleflöz und Goldnestern')
def felswand(a):
    g = np.random.default_rng(54); reihen = 7; y = 0.0
    for i in range(reihen):
        h = 3.5 / reihen * g.uniform(0.74, 1.26); fl = i in (2, 3); n = int(g.integers(4, 7)); li, re = (0, 0) if i in (1, 4) else g.uniform(0.12, 0.85, 2); b = g.uniform(0.45, 1.6, n); b = b / b.sum() * (4.25 - li - re); x = -2.12 + li   # unregelmäßiger Rand, sonst steht ein Rechteck im Fels
        for j, w in enumerate(b):
            t = 0.26 + g.uniform(-0.08, 0.13) - (0.06 if fl else 0); c = KOHLE if fl else [FELS, FELS2, FELS, '#6f6862', NAVY][int(g.integers(5))]
            a += fels((w / 2 * 1.20, h / 2 * 1.26, t), 5401 + i * 20 + j, je(voll=9, pc=9, q=4, pcf=3, qf=2), c, None if fl else FELS2, 0.06, 2.6, True, schief=0.28, schnitt=(0.86, 1.05), stoff='kohle' if fl else 'stein', tief=-2).r(0, g.uniform(-9, 9), g.uniform(-11, 11)).t(x + w / 2, y + h / 2 + 0.02 + (0 if i in (0, reihen - 1) else g.uniform(-.07, .07)), g.uniform(-0.06, 0.06))
            x += w
        y += h * 0.99
    for i in range(je(voll=40, pc=22, q=8, pcf=5, qf=4)): x = g.uniform(-1.4, 1.6); s = g.uniform(.025, .055) * je(voll=1, pc=1.2, q=1.6, pcf=2, qf=2); a += brocken_((s, s * .85, s), 5470 + i, 6, ['#ffc84a', '#ffb030', '#ffe08a'][i % 3], stoff='metall', hell=0.3).r(0, 0, g.uniform(0, 360)).t(x, 1.95 + 0.14 * np.sin(x * 2.3) + g.uniform(-.09, .09), 0.27 + g.uniform(0, .05))


@modell('Leuchtpilz', 'Leuchtpilze', 'Kristalle', 'EL_Leuchtpilz', stufen=2, ao=0.18, note='Lamellen, Ringe und Tupfen leuchten, Sporen schweben')
def leuchtpilz(a): _pilze(a, [(0.0, 0.0, 0.0, 0.58, 0.205, 4, 20), (-0.20, 0.0, 0.05, 0.43, 0.125, 10, -80), (0.16, 0.0, 0.10, 0.40, 0.135, 12, 60), (-0.09, 0.0, 0.20, 0.27, 0.085, 16, -20), (0.09, 0.0, -0.21, 0.31, 0.095, 14, 170), (-0.24, 0.0, -0.18, 0.18, 0.060, 18, -130)], 55)
@modell('Leuchtpilz_2', 'Leuchtpilze 2', 'Kristalle', 'EL_Leuchtpilz', stufen=2, ao=0.18, note='Zweite Form: flache Gruppe mit breiten Hüten')
def leuchtpilz2(a): _pilze(a, [(-0.12, 0.0, -0.05, 0.44, 0.185, 8, -100), (0.15, 0.0, 0.02, 0.33, 0.150, 12, 85), (0.00, 0.0, 0.20, 0.22, 0.110, 14, 5), (0.10, 0.0, -0.22, 0.24, 0.080, 18, 150), (-0.27, 0.0, 0.14, 0.17, 0.062, 20, -60), (0.25, 0.0, 0.21, 0.13, 0.045, 20, 50)], 56)


def _pilze(a, L, seed):
    g = np.random.default_rng(seed)
    if nah(): a += fels((0.30, 0.035, 0.27), seed * 100, 9, '#3c4a58', FELS2, 0.10, 1.8, True).t(0, 0.0, 0)
    for i, (x, y, z, h, r, ne, ri) in enumerate(L[:je(voll=6, pc=6, q=5, pcf=4, qf=3)]):
        n = je(voll=34, pc=12, q=8, pcf=6, qf=5); w = np.radians(ri); kx, kz = np.sin(w) * h * np.sin(np.radians(ne)), np.cos(w) * h * np.sin(np.radians(ne)); P = spline([(0, -0.02, 0), (kx * 0.15, h * 0.35, kz * 0.15), (kx * 0.55, h * 0.70, kz * 0.55), (kx, h * 0.86, kz)], 5); s = rohr(P, lambda t: r * (0.30 - 0.12 * t + 0.10 * (1 - t) ** 4), voll_(je(voll=16, pc=7, q=5, pcf=4, qf=3)), 'pilz', '#ffffff', zu=False); s.C = np.clip(rampe(['#8a7a6a', '#d8c8b0', '#a8f0e8'], np.clip(s.P[:, 1] / (h * 0.9), 0, 1)), 0, 1); m = s
        hut = dreh(spline([(0, 0.62 * r), (0.32 * r, 0.57 * r), (0.66 * r, 0.38 * r), (0.90 * r, 0.10 * r), (0.98 * r, -0.10 * r), (0.93 * r, -0.17 * r)], je(voll=5, pc=2, q=1, pcf=1, qf=1) / max(0.1, min(1, S.q * 1.1))), voll_(n), 'pilz', '#ffffff', hart=180, laengs=False); hut.C = np.clip(rampe([AQT, '#189aa2', '#0f6c80', '#0b4a62'], np.clip((hut.P[:, 1] + 0.17 * r) / (0.79 * r), 0, 1)), 0, 1)
        if S.art == 'voll': hut = hut.biege(lambda Q, k=g.uniform(0, 6): Q * (1 + 0.05 * np.sin(np.arctan2(Q[:, 2:], Q[:, :1]) * 5 + k) * np.clip(np.hypot(Q[:, :1], Q[:, 2:]) / r, 0, 1) ** 2 * [1, 0, 1]) + np.array([0, 0.03 * r, 0]) * np.sin(np.arctan2(Q[:, 2:], Q[:, :1]) * 4 + k) * np.clip(np.hypot(Q[:, :1], Q[:, 2:]) / r, 0, 1) ** 3)
        rand = dreh([(0.985 * r, -0.07 * r), (1.0 * r, -0.12 * r), (0.93 * r, -0.185 * r), (0.86 * r, -0.15 * r)], voll_(n), 'weiss', AQ2, hart=180, laengs=False).stoff('aqua') if not fern() else M(); kopf = hut + rand
        if S.art == 'voll':   # Lamellen
            z_ = 40
            for k in range(z_): t = k * TAU / z_; q = platte(np.array([[0.20 * r, -0.10 * r], [0.90 * r, -0.17 * r], [0.90 * r, -0.13 * r], [0.20 * r, 0.10 * r]]), 0.006 * r / 0.2, 0, 'weiss', '#c8fff6').r(0, np.degrees(t), 0); kopf = kopf + q.stoff('aqua')
        kopf = kopf + dreh([(0.92 * r, -0.13 * r), (0.19 * r, 0.02 * r)], voll_(n), 'lamelle' if S.art != 'voll' else 'weiss', '#54c8c0', hart=180, laengs=False).stoff('aqua')
        if not fern():
            for k in range(je(voll=11, pc=5, q=3)): t, d = k * 2.39996 + i, np.sqrt((k + 0.6) / je(voll=11, pc=5, q=3)) * 0.80; yh = np.interp(d, [0, 0.32, 0.66, 0.90], [0.62, 0.57, 0.38, 0.10]); no = norm(np.array([[np.cos(t) * d * 1.1, 0.8, np.sin(t) * d * 1.1]]))[0]; q = g.uniform(0.07, 0.13) * r; kopf = kopf + dreh([(0, q * 0.35), (q * 0.7, q * 0.25), (q, -q * 0.05)], voll_(je(voll=10, pc=5, q=4)), 'weiss', AQ2, hart=180).stoff('aqua').r(90, 0, 0).mat(drehen(no)).t(np.cos(t) * d * r, yh * r, np.sin(t) * d * r)
            if S.art == 'voll': kopf = kopf + dreh(spline([(0.24 * r, -0.30 * r), (0.33 * r, -0.42 * r), (0.40 * r, -0.62 * r), (0.31 * r, -0.50 * r), (0.21 * r, -0.36 * r)], 3), 22, 'pilz', '#c8e8dc', hart=180, laengs=False)
        a += (m + kopf.r(ne * np.cos(w), 0, -ne * np.sin(w)).t(*P[-1])).t(x, y, z)
    funken(a, [(0.16, 0.62, 0.10), (-0.20, 0.55, 0.12), (0.05, 0.78, -0.12), (-0.10, 0.70, -0.18)], gr=0.007, h=0.30, seed=seed)


# ---------------------------------------------------------------- Knochen
def roehre(p, q, r=0.02, c='#fff4dc', seed=1):
    """Röhrenknochen mit Gelenkköpfen."""
    p, q = np.asarray(p, float), np.asarray(q, float); L = np.linalg.norm(q - p); n = voll_(je(voll=18, pc=7, q=5, pcf=4, qf=3)); m = dreh(spline([(0, 0), (r * 0.9, 0.004), (r * 1.25, L * 0.05), (r * 1.0, L * 0.12), (r * 0.62, L * 0.30), (r * 0.55, L * 0.55), (r * 0.72, L * 0.82), (r * 1.15, L * 0.92), (r * 1.15, L * 0.97), (0, L)], je(voll=4, pc=1, q=1, pcf=1, qf=1) / max(.1, min(1, S.q * 1.1))), n, 'knochen', c, hart=180)
    if not fern():
        for y, s in ((0.02, 1), (L - 0.015, 1)):
            for e in (-1, 1): m = m + kugel(r * 0.95, voll_(je(voll=14, pc=6, q=5)), 'knochen', c, sy=0.85).t(e * r * 0.75, y, 0)
    m.C = m.C * (0.75 + 0.25 * np.clip(np.sin(np.clip(m.P[:, 1:2] / L, 0, 1) * np.pi) * 1.8, 0, 1)); return m.mat(hoch(p, q)).t(*p)


def schaedel(s=1.0, kiefer=True, c='#fff0cc'):
    """Menschenschädel, Blick +Z, Mitte der Basis im Ursprung; s = 1 entspricht 0,21 m Höhe ohne Unterkiefer."""
    def f(P):
        X = P * [1, 1, 1]; X = X.copy(); X[:, 0] = np.abs(X[:, 0]); e = lambda c_, r_: ellipsoid(X, np.array(c_, float), np.array(r_, float)); d = e((0, .125, -.018), (.074, .073, .092)); d = smin(d, e((0, .10, .045), (.060, .055, .045)), .03); d = smin(d, e((0, .055, .062), (.034, .036, .034)), .025); d = smin(d, cone(X, np.array([.030, .086, .074]), np.array([.060, .076, .030]), .0115, .0115), .012); d = smin(d, e((.022, .112, .078), (.026, .009, .014)), .012)
        d = smax(d, -e((.029, .086, .088), (.0195, .0185, .030)), .008); d = smax(d, -e((.0, .060, .098), (.0085, .015, .016)), .005); d = smax(d, -e((.066, .070, .046), (.016, .022, .026)), .012); d = smax(d, .012 - X[:, 1], .006); return d
    if S.art in ('voll', 'pc', 'q'): m = sdfteil(f, (-.085, 0, -.115), (.085, .21, .11), je(voll=.0032, pc=.0055, q=.0075), 'stein', c, je(voll=9000, pc=1000, q=2600), skal=1.6)
    else: m = kugel(0.085, voll_(6), 'knochen', c).t(0, .115, 0)
    lo = np.clip((0.30 - 0) * 1, 0, 1); d = np.zeros(len(m.P)); X = np.abs(m.P[:, 0])
    for q, r in (((.029, .086, .074), .022), ((0, .060, .090), .012)): d = np.maximum(d, np.clip(1.35 - np.linalg.norm((np.c_[X, m.P[:, 1:]] - q) / r, axis=1), 0, 1))
    m.C = np.clip(m.C * (1 - 0.82 * d[:, None]) * (0.78 + 0.22 * np.clip(m.P[:, 1:2] / 0.12, 0, 1)), 0, 1)
    if nah(): z = je(voll=10, pc=8, q=6); m = m + sum((quader(.0085, .015, .007, 'knochen', .002 if S.art == 'voll' else 0, 1, '#ffe8c4').r(0, np.degrees(t), 0).t(np.sin(t) * .033, .020, .058 + np.cos(t) * .034) for t in np.linspace(-1.05, 1.05, z)), M())
    if kiefer:
        t = np.linspace(-1, 1, je(voll=17, pc=7, q=5, pcf=4, qf=3)); P = np.stack([np.sin(t * 1.45) * .046, -.010 + .070 * np.abs(t) ** 4, .026 + np.cos(t * 1.45) * .056 - .034 * np.abs(t) ** 4], 1); m = m + rohr(P, 1, 6, 'knochen', c, quer=np.array([[-.006, -.013], [.006, -.013], [.007, .010], [-.007, .010]]), up=(0, 1, 0))
        if nah(): m = m + sum((quader(.008, .012, .006, 'knochen', 0, 1, '#ffe8c4').r(0, np.degrees(q), 0).t(np.sin(q) * .036, .005, .036 + np.cos(q) * .043) for q in np.linspace(-1.0, 1.0, je(voll=9, pc=6, q=5))), M())
    return m.s_(s)


@modell('Knochen', 'Knochenreste', 'Reste', 'EL_Knochen', stufen=2, ao=0.10, note='Röhrenknochen, Rippen und Wirbel eines Bergmanns')
def knochen(a):
    for i, (p, q, r) in enumerate((((-0.30, 0.03, -0.12), (0.02, 0.03, -0.36), 0.026), ((0.02, 0.035, 0.40), (0.33, 0.03, 0.22), 0.026), ((-0.28, 0.03, 0.30), (-0.05, 0.025, 0.42), 0.020), ((0.22, 0.09, 0.05), (-0.14, 0.05, 0.12), 0.022), ((0.18, 0.03, -0.48), (0.35, 0.03, -0.22), 0.018))): a += roehre(p, q, r, seed=57 + i)
    for i in range(je(voll=6, pc=5, q=3, pcf=2, qf=0)):   # Rippen
        t = np.linspace(-1.15, 1.25, je(voll=15, pc=6, q=4, pcf=3)); z = -0.20 + i * 0.075; a += rohr(np.stack([0.03 + np.sin(t) * 0.125, 0.012 + np.cos(t) * 0.135 * (1 - 0.07 * i) + 0.02, z + 0.03 * t], 1), lambda s: 0.0095 * (1.15 - 0.5 * s), voll_(je(voll=9, pc=5, q=3, pcf=3)), 'knochen', '#fff0d4')
    if nah():
        for i in range(je(voll=7, pc=5, q=3)): a += (dreh([(0, 0.012), (0.017, 0.010), (0.015, 0), (0.017, -0.010), (0, -0.012)], voll_(je(voll=14, pc=6, q=5)), 'knochen', '#f4e4c4', hart=60).r(90, 0, 0) + quader(0.006, 0.030, 0.012, 'knochen', 0, 1, '#f4e4c4').t(0, 0.022, 0) + quader(0.050, 0.007, 0.010, 'knochen', 0, 0, '#f4e4c4').t(0, 0.006, 0)).r(0, 8 * i, 0).t(0.05 + 0.01 * np.sin(i), 0.026, -0.24 + i * 0.062)


@modell('Skull', 'Schädel', 'Reste', 'CK_Skull', stufen=2, ao=0.12, note='Bergmannsschädel mit Zähnen und Unterkiefer')
def skull(a): a += schaedel(2.05).t(0, 0.05, -0.02)

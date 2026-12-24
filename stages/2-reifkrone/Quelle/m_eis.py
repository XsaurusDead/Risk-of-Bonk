"""Eis und Fels: Nadeln, Kristalle, Gletscherblöcke, Findlinge mit Schneepolstern, Schneewehen, Zapfen, Schollen, Klippe, Bögen, Brücke."""
from frost import *
from frost import _netz, _kipp

EISFELS = ('#7cc0e4', '#4f98cc')
KLAR = ['#2fa6b8', '#66d4dc', '#b4fbf8', '#ffffff']
import ding, gestein
LEITER = ['voll', 'pc', 'q', 'pcf']


def klotz(*a, g=0, **k):
    """gestein.klotz, aber g Stufen gröber (Zahl oder je Stufe (voll, pc, q)): Beiwerk und Blöcke in großer Zahl brauchen nicht die volle Feinheit.
    In der gröbsten Stufe werden die nach oben zeigenden Bruchflächen selbst zu Schnee (kein Polster, aber weiße Kappen)."""
    art, q = S.art, S.q; i = LEITER.index(art) if art in LEITER[:3] else 3
    if i < 3: S.art = LEITER[min(3, i + (g[i] if isinstance(g, tuple) else g))]; S.q = ding.STUFEN[S.art][0]
    try:
        if S.art in ('voll', 'pc', 'q') or not k.get('moos'): return gestein.klotz(*a, **k)
        k = dict(k); k.pop('moos'); mh = k.pop('mh', 0.45); k.pop('moosdick', 0); return schneeflaechen(gestein.klotz(*a, **k), min(0.80, mh + 0.12))
    finally: S.art, S.q = art, q


def schneeflaechen(m, ab=0.55):
    """Dreiecke, die nach oben zeigen, auf den Schneestreifen legen (eigene Ecken, damit nichts verläuft)."""
    n = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); ny = n[:, 1] / (np.linalg.norm(n, axis=1) + 1e-12); s = ny > ab
    if not s.any(): return m
    e = m.F[s].ravel(); P = m.P[e]; gr = float(np.ptp(P[:, [0, 2]], axis=0).max()) + 1e-6; T = M(P, m.N[e], uv('schnee', P[:, 0], P[:, 2] - P[:, 2].min(), 0, min(1.0, 0.0875 / gr)), np.clip(rampe(SCHNEE, np.clip(0.45 + 0.5 * m.N[e][:, 1], 0, 1)), 0, 1), None, np.arange(len(e)).reshape(-1, 3)); m.F, m.K = m.F[~s], m.K[~s]; return m + T.stoff('atlas')


def putz_(m):
    f = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); ok = np.linalg.norm(f, axis=1) > 1e-12; m.F, m.K = m.F[ok], m.K[ok]; return m


def mischstoff(m):
    """Schneepolster eines Eisblocks auf den Atlas, alles andere auf Eis legen."""
    y0, hv = STREIFEN['schnee'][0], STREIFEN['schnee'][1]; v = m.U[:, 1] * TW; i = (v >= y0 - 0.5) & (v <= y0 + hv + 0.5); m.K = np.where(i[m.F].all(1), MATS.index('atlas'), MATS.index('eis')); return m


def felsen(a, L, dick=0.07, stoff='stein', **k):
    """L = [(Mitte, Halbmaße, Seed, Farben, Schnee-Schwelle oder None, Ecken)] – der Schnee liegt als Polster auf."""
    g = k.pop('g', (0, 1, 1)); g2 = k.pop('g2', (1, 1, 1))
    for i, (m, h, s, c, sn, n) in enumerate(L[:2] if fern() else L): a += klotz(np.asarray(h) * 1.05, s, n, c[0], c[1], moos=SCHNEE if sn is not None else None, mh=sn or 0, unten=0.5, moosdick=dick if sn is not None else 0, stoff=stoff, g=g if i == 0 else g2, **k).t(*m)


def eisblock(h, s, c=EISFELS, sn=0.45, n=12, dick=0.08, **k):
    """Block aus klarem Eis mit Schneepolster."""
    return mischstoff(klotz(np.asarray(h) * 1.05, s, n, c[0], c[1], stoff='eis', moos=SCHNEE, mh=sn, unten=0.35, moosdick=dick, hell=0.55, rau=0.012, fase=0.06, **k))


def sockeleis(a, r, seed, n=9, h=0.22):
    """Schneeverwehter Fuß aus kleinen Blöcken, aus dem Nadeln und Kristalle wachsen."""
    g = np.random.default_rng(seed); a += rundhaube(r * 0.94, h * 0.9, seed, 0.06, 0.12, 30, 5, spitz=h * 0.5, e=1.6).t(0, 0.04, 0)
    if fern(): return
    z = je(voll=n, pc=n - 2, q=max(3, n // 2))
    for i in range(z): w = i * TAU / z + g.uniform(-0.2, 0.2); q = r * g.uniform(0.13, 0.24); a += klotz((q * 1.2, q * 0.8, q), seed * 13 + i, 8, *FELS2, moos=SCHNEE, mh=0.5, unten=0.4, moosdick=0.10, g=2).r(0, -np.degrees(w), 0).t(np.cos(w) * r * 0.86, q * 0.35, np.sin(w) * r * 0.86)


@modell('Eisnadel', 'Eisnadel', 'Eis', 'RF_Eisnadel', stufen=2, ao=0.9, note='Hoher Kristall mit hellen Kanten')
def nadel(a):
    sockeleis(a, 1.45, 1401, 10); L = [(0, 0, 0.42, 9.05, 0), (0.62, 0.25, 0.24, 6.1, 5), (0.35, -0.55, 0.19, 4.2, 7), (-0.62, 0.35, 0.22, 3.4, 9), (-0.35, -0.60, 0.16, 2.4, 14), (0.95, -0.25, 0.14, 1.9, 18), (-0.95, -0.1, 0.13, 1.3, 22), (0.1, 0.85, 0.15, 1.6, 16)]
    a += druse(L if nah() else L[:4], seed=1402, schulter=0.80, fuss=1.25)


@modell('Eisnadeln', 'Eisnadelgruppe', 'Eis', 'RF_Eisnadeln', stufen=2, ao=0.8, note='Fächer aus Kristallen')
def nadeln(a):
    sockeleis(a, 1.66, 1411, 11); L = [(0.05, 0, 0.40, 5.65, 0), (-0.72, 0.15, 0.30, 4.0, 13), (0.78, 0.2, 0.30, 4.15, 12), (-0.35, -0.65, 0.26, 3.1, 12), (0.4, -0.7, 0.24, 3.4, 14), (0.15, 0.8, 0.27, 2.7, 15), (-1.05, -0.3, 0.19, 2.0, 24), (1.12, -0.2, 0.20, 2.2, 22), (-0.6, 0.85, 0.17, 1.5, 26), (0.75, 0.85, 0.16, 1.4, 25)]
    a += druse(L if nah() else L[:5], seed=1412, schulter=0.78, fuss=1.1)


def kristalle(a, L, seed, r, farbe=KLAR, mat='aqua', stein=8):
    sockeleis(a, r, seed, stein, r * 0.2); g = np.random.default_rng(seed); n = len(L) if nah() else max(3, len(L) // 2); K = M()
    for i, (x, z, q, h, ne) in enumerate(L[:n]):
        if i % 3 == 1: a += druse([(x, z, q, h, ne)], 'eis', None, seed + i, schulter=0.70, fuss=0.80)
        else: K = K + druse([(x, z, q, h, ne)], mat, farbe, seed + i, schulter=0.70, fuss=0.80)
    a.teil(K, (0, 0, 0), pulst(0.012, 6))
    if S.art == 'voll':
        for i in range(14): w = g.uniform(0, TAU); d = r * g.uniform(0.25, 0.75); a += eiskristall(r * g.uniform(0.02, 0.05), r * g.uniform(0.08, 0.24), seed * 3 + i, mat='eis', neig=(g.uniform(0, 360), g.uniform(5, 30))).t(np.cos(w) * d, r * 0.14, np.sin(w) * d)


@modell('KristallGross', 'Großer Leuchtkristall', 'Eis', 'RF_KristallGross', stufen=2, ao=0.6, note='Leuchtende Säulen pulsieren sacht')
def kgross(a): kristalle(a, [(0, 0, 0.30, 3.55, 0), (-0.42, 0.15, 0.20, 2.5, 13), (0.45, 0.12, 0.19, 2.7, 12), (0.1, -0.48, 0.18, 2.2, 13), (-0.25, -0.42, 0.14, 1.6, 20), (0.05, 0.52, 0.17, 1.8, 16), (0.62, -0.3, 0.12, 1.2, 26), (-0.66, -0.12, 0.12, 1.15, 28), (0.4, 0.58, 0.10, 0.9, 30)], 1421, 1.0)


@modell('KristallMittel', 'Leuchtkristall', 'Eis', 'RF_KristallMittel', stufen=2, ao=0.35, note='Leuchtende Säulen pulsieren sacht')
def kmittel(a): kristalle(a, [(0, 0, 0.155, 1.78, 0), (-0.22, 0.06, 0.10, 1.2, 15), (0.23, 0.08, 0.10, 1.3, 13), (0.04, -0.24, 0.09, 1.05, 14), (0.03, 0.26, 0.085, 0.85, 20), (-0.33, -0.12, 0.06, 0.55, 30), (0.32, -0.18, 0.06, 0.6, 28)], 1431, 0.50, stein=7)


@modell('KristallKlein', 'Kleiner Leuchtkristall', 'Eis', 'RF_KristallKlein', stufen=2, ao=0.2, note='Leuchtende Säulen pulsieren sacht')
def kklein(a): kristalle(a, [(0, 0, 0.075, 0.64, 0), (-0.12, 0.03, 0.05, 0.42, 18), (0.12, 0.05, 0.05, 0.45, 16), (0.02, -0.13, 0.045, 0.36, 18), (0.02, 0.14, 0.04, 0.3, 24)], 1441, 0.30, stein=6)


@modell('Gletscherfels', 'Gletscherblock', 'Eis', 'RF_Gletscherfels', stufen=2, ao=1.2, note='Klares Eis mit Schneepolster')
def gletscher(a):
    for i, (m, h, s, n) in enumerate((((0.15, 1.35, -0.15), (2.35, 2.25, 1.95), 1451, 13), ((-2.05, 0.55, 0.85), (0.85, 0.95, 0.80), 1452, 10), ((0.55, 0.45, 1.75), (0.95, 0.75, 0.70), 1453, 10), ((2.65, 0.45, 0.55), (0.85, 0.80, 0.85), 1454, 10), ((-1.1, 0.25, 1.75), (0.5, 0.45, 0.5), 1455, 9))[:3 if fern() else 9]): a += eisblock(h, s, n=n, g=(0, 1, 1) if i == 0 else 1, sn=0.42, dick=0.075).t(*m)


@modell('Eisfels', 'Eisfels', 'Eis', 'RF_Eisfels', stufen=2, ao=0.7, note='Klares Eis mit Schneepolster')
def eisfels(a):
    for i, (m, h, s, n) in enumerate((((0.05, 0.62, -0.05), (0.98, 1.05, 0.88), 1461, 12), ((-0.78, 0.25, 0.42), (0.40, 0.46, 0.40), 1462, 9), ((0.35, 0.28, 0.80), (0.40, 0.52, 0.36), 1463, 9), ((1.18, 0.38, 0.25), (0.36, 0.72, 0.42), 1464, 9))[:2 if fern() else 9]): a += eisblock(h, s, n=n, g=(0, 1, 1) if i == 0 else 2, sn=0.42).t(*m)


@modell('Eisbrocken', 'Eisbrocken', 'Eis', 'RF_Eisbrocken', stufen=2, ao=0.35, note='Klares Eis mit Schneepolster')
def eisbrocken(a):
    for i, (m, h, s, n) in enumerate((((0.03, 0.14, -0.03), (0.52, 0.34, 0.50), 1471, 11), ((-0.46, 0.07, 0.24), (0.22, 0.16, 0.20), 1472, 8), ((0.28, 0.06, 0.50), (0.20, 0.15, 0.19), 1473, 8), ((0.62, 0.05, 0.05), (0.20, 0.14, 0.22), 1474, 8))[:1 if fern() else 9]): a += eisblock(h, s, n=n, g=(1, 1, 1) if i == 0 else (1, 2, 2), sn=0.40, dick=0.09).t(*m)


@modell('FelsGross', 'Verschneiter Findling', 'Fels', 'RF_FelsGross', stufen=2, ao=0.9, note='Bruchkanten, dickes Schneepolster')
def felsgross(a): felsen(a, [((0.1, 0.85, -0.12), (1.45, 1.42, 1.30), 1481, FELS, 0.45, 13), ((-1.18, 0.40, 0.45), (0.52, 0.72, 0.55), 1482, FELS2, 0.42, 10), ((0.50, 0.25, 1.28), (0.55, 0.48, 0.42), 1483, FELS3, 0.42, 10), ((1.58, 0.30, 0.35), (0.52, 0.58, 0.55), 1484, FELS, 0.42, 10)], g=(0, 0, 1), g2=(1, 2, 2), dick=0.075)


@modell('FelsKlein', 'Verschneiter Stein', 'Fels', 'RF_FelsKlein', stufen=2, ao=0.35, note='Bruchkanten, dickes Schneepolster')
def felsklein(a): felsen(a, [((0.03, 0.22, -0.05), (0.46, 0.46, 0.46), 1491, FELS, 0.45, 11), ((-0.42, 0.10, 0.18), (0.20, 0.24, 0.22), 1492, FELS2, 0.42, 9), ((0.22, 0.07, 0.48), (0.20, 0.17, 0.19), 1493, FELS3, 0.42, 9), ((0.56, 0.12, 0.10), (0.18, 0.28, 0.20), 1494, FELS, 0.42, 9)], g=(1, 0, 1), g2=(1, 2, 2), dick=0.085)


@modell('Trittsteine', 'Verschneite Trittsteine', 'Fels', 'RF_Trittsteine', stufen=2, ao=0.18, note='Sechs Platten mit Schneekissen')
def tritt(a):
    for i, (x, z, r) in enumerate(((-0.92, 0.10, 0.40), (-0.15, 0.55, 0.42), (-0.25, -0.38, 0.38), (0.62, -0.08, 0.41), (0.42, -0.74, 0.34), (0.98, 0.66, 0.36))): felsen(a, [((x, 0.035, z), (r, 0.115, r * 0.92), 1500 + i, (FELS, FELS2, FELS3)[i % 3], None, 9)], g=(1, 2, 2)); a += rundhaube(r * 0.72, 0.045, 1510 + i, 0.02, 0.02, 22, 4).t(x, 0.125, z)


@modell('Steinmann', 'Steinmännchen', 'Fels', 'RF_Steinmann', stufen=2, ao=0.35, note='Geschichtete Steine, oben eine Schneemütze')
def steinmann(a):
    y = 0
    for i, (r, h, dx, dz) in enumerate(((0.44, 0.30, 0, 0), (0.36, 0.26, 0.03, -0.02), (0.32, 0.22, -0.04, 0.02), (0.25, 0.20, 0.02, 0.03), (0.19, 0.17, -0.02, -0.02))):
        a += klotz((r, h / 2 * 1.12, r * 0.88), 1521 + i, 9, *(FELS, FELS3, FELS2)[i % 3], moos=SCHNEE, mh=0.6 if i < 4 else 0.35, unten=0, moosdick=0.12, tief=-2, g=(1, 1, 2)).r(0, i * 47, (-1) ** i * 3).t(dx, y + h / 2, dz); y += h * 0.93
    a += rundhaube(0.15, 0.09, 1529, 0.02, 0.05, 18, 4).t(-0.02, y - 0.015, -0.02)


@modell('Geroell', 'Geröll', 'Fels', 'NZ_Geroell', stufen=2, ao=0.7, note='Abgerutschte Blöcke vor der Mine')
def geroell(a): felsen(a, [((-0.55, 0.55, -0.55), (0.95, 0.88, 0.82), 1531, FELS, 0.45, 12), ((0.75, 0.50, -0.45), (0.80, 0.82, 0.90), 1532, FELS2, 0.45, 12), ((-1.15, 0.28, 0.45), (0.62, 0.50, 0.58), 1533, FELS3, 0.45, 10), ((0.10, 0.35, 0.72), (0.72, 0.60, 0.65), 1534, FELS, 0.45, 11), ((0.95, 0.20, 0.95), (0.48, 0.38, 0.45), 1535, FELS2, 0.45, 9), ((-0.55, 0.14, 1.32), (0.36, 0.28, 0.32), 1536, FELS3, 0.45, 9), ((-0.05, 1.02, -0.45), (0.42, 0.36, 0.40), 1537, FELS, 0.4, 9)], g=(1, 1, 1), g2=(1, 2, 2), dick=0.08)


# ---------------------------------------------------------------- Schnee
def wehe(a, w, t, h, seed, unten=-0.13, nx=34, nz=18, kamm=0.35, asym=0.25):
    """Schneewehe: windgeformter Rücken mit Kamm, Riffeln und flach auslaufendem Rand."""
    s = je(voll=1.5, pc=0.55, q=0.28, pcf=0.2, qf=0.16); nx, nz = max(6, int(nx * s)), max(3, int(nz * s)); g = np.random.default_rng(seed); th = np.linspace(0, TAU, nx + 1); P = np.zeros((nx + 1, nz + 1, 3)); ph = g.uniform(0, 9, 3)
    for j in range(nz + 1):
        r = 1 - j / nz; x = np.cos(th) * r * (1 + 0.07 * np.sin(3 * th + ph[0])); z = np.sin(th) * r * (1 + 0.08 * np.sin(2 * th + ph[1])); X, Z = x * w / 2, z * t / 2 + asym * t * 0.3 * (1 - r ** 2); k = 1 - r ** 2; y = h * k ** 1.25 * (1 - kamm * np.clip(np.abs(z + 0.25 * np.sin(x * 2.2 + ph[2])) * 1.2, 0, 1)) + (0.018 * np.sin(X * 13 + 3 * np.sin(Z * 4)) * k if S.art == 'voll' else 0); P[:, j] = np.stack([X, y + unten * (j == 0), Z], 1)
    m = putz_(nach_oben(_netz(P, nx + 1, nz + 1, 'schnee', w, t))); m.U = uv('schnee', m.P[:, 0], m.P[:, 2] + 5, 0.1, min(1, STREIFEN['schnee'][3] / (max(w, t) / nz * 1.1))); a += schneeton(m)


@modell('Schneewehe', 'Schneewehe', 'Schnee', 'RF_Schneewehe', stufen=2, ao=0.4, note='Windgeformter Rücken mit Riffeln')
def schneewehe(a): wehe(a, 5.75, 2.3, 0.72, 1541)


@modell('Schneehaufen', 'Schneehaufen', 'Schnee', 'RF_Schneehaufen', stufen=2, ao=0.4, note='Weicher Hügel mit losen Klumpen', misch=1)
def schneehaufen(a):
    wehe(a, 2.35, 2.3, 0.62, 1551, kamm=0.12, asym=0.1)
    if nah():
        for i, (x, y, z, q) in enumerate(((0.75, 0.13, 0.62, 0.15), (-0.82, 0.10, 0.45, 0.12), (0.45, 0.10, 0.92, 0.09), (-0.35, 0.16, 0.80, 0.10))): a += klotz((q, q * 0.8, q), 1552 + i, 9, '#f4f9ff', '#dcebfb', stoff='schnee', hell=0.05, fase=0.16, g=2).t(x, y, z)


# ---------------------------------------------------------------- Zapfen
@modell('Eiszapfen', 'Fallender Eiszapfen', 'Eis', 'RF_Eiszapfen', boden=False, ao=0.5, note='Dickes Bündel, ein Tropfen fällt')
def eiszapfen(a):
    a += klotz((0.50, 0.20, 0.46), 1561, 10, '#cfe6f6', '#9ccbe8', stoff='eis', mat='eis', hell=0.5, tief=-2, g=1).t(0, 0.02, 0); g = np.random.default_rng(1562); L = [(0, 0, 2.95, 0.27)] + [(np.cos(w) * 0.26, np.sin(w) * 0.24, l, r) for w, l, r in ((0.3, 1.55, 0.15), (1.5, 1.95, 0.16), (2.7, 1.25, 0.14), (3.9, 1.70, 0.15), (5.2, 1.15, 0.13))]
    L += [(np.cos(w) * 0.42, np.sin(w) * 0.40, g.uniform(0.35, 0.8), 0.075) for w in np.linspace(0, TAU, je(voll=11, pc=8, q=5))[:-1]]
    for i, (x, z, l, r) in enumerate(L): a += zapfen(l, r, 1570 + i, 12, 0.02).t(x, 0.02, z)
    a.teil(kugel(0.028, 10, 'metall', '#e8ffff', sy=1.5).stoff('aqua').t(0, -2.98, 0), (0, -2.98, 0), Motion('tropfen', bob=0.08, bob_c=9, smin=0.4))


@modell('Zapfenreihe', 'Zapfenkante', 'Eis', 'RF_Zapfenreihe', stufen=2, boden=False, ao=0.3, note='Schneewulst mit dichter Zapfenreihe')
def zreihe(a):
    a += schneelauf([(-1.74, 0.0, 0.0), (-0.8, 0.03, 0.03), (0.3, 0.02, -0.03), (1.53, 0.0, 0.0)], 0.16, 0.15, 1581, 6, 0.2); a += klotz((1.60, 0.06, 0.10), 1582, 8, '#bfe2f4', '#8cc4e4', stoff='eis', mat='eis', tief=-2, g=1).t(-0.1, -0.03, 0); a += zapfenreihe((-1.62, -0.04, 0.02), (1.42, -0.04, 0.0), 26, (0.22, 1.36), 0.06, 1583)


@modell('Tropfeis', 'Tropfeis', 'Eis', 'RF_Tropfeis', stufen=2, ao=0.6, note='Stehende Eiskegel mit Ringwülsten')
def tropfeis(a):
    sockeleis(a, 0.92, 1591, 8, 0.16); L = [(0.0, 0.0, 2.55, 0.26), (-0.42, 0.18, 1.75, 0.19), (0.42, 0.10, 1.95, 0.20), (0.12, -0.42, 1.45, 0.17), (-0.25, -0.38, 1.05, 0.14), (0.22, 0.48, 1.25, 0.15), (-0.62, -0.15, 0.75, 0.11), (0.66, -0.22, 0.85, 0.12)]
    for i, (x, z, h, r) in enumerate(L if nah() else L[:4]):
        t = np.linspace(0, 1, je(voll=22, pc=9, q=4, pcf=2, qf=2) + 1); w = 0.10 if S.art in ('voll', 'pc') else 0; m = dreh(np.stack([r * ((1 - t) ** 0.8 * (1 + w * np.sin(t * h * 13 + i)) * (1 + 0.5 * np.exp(-t * 9))) + 0.004, h * t], 1), je(voll=18, pc=9, q=6, pcf=5, qf=4) / max(S.q, 1e-6), 'eis', None, hart=180); a += eiston(m).stoff('eis').t(x, 0, z)


@modell('Eisscholle', 'Eisscholle', 'Eis', 'RF_Eisscholle', stufen=2, ao=0.3, note='Schaukelt sacht, mit kleinem Kristall')
def scholle(a):
    m = klotz((1.38, 0.13, 1.02), 1601, 9, '#8fd0ee', '#5aa8d8', stoff='eis', mat='eis', hell=0.7, tief=-2, fase=0.06, g=1); K = m.t(0.08, -0.02, 0) + rundhaube(0.90, 0.08, 1602, 0.05, 0.09, 30, 5, oval=0.70).t(0.05, 0.085, 0) + druse([(0.25, -0.1, 0.13, 0.76, 0), (0.42, 0.1, 0.08, 0.42, 20), (0.05, 0.02, 0.07, 0.36, 24)], seed=1603).t(0, 0.08, 0); a.teil(K, (0, 0, 0), Motion('starr', osc=1.6, osc_c=2, axis=(0.6, 0, 0.8), bob=0.015, bob_c=3))


@modell('Duenneis', 'Dünneis', 'Eis', 'RF_Duenneis', ao=0.05, note='Sternförmig gesprungene Platte, bricht beim Betreten')
def duenneis(a):
    g = np.random.default_rng(1611); L, _ = schollenmuster(1.88, je(voll=34, pc=30, q=20), 1614, 0.09, 0.75, 40)
    from shapely.geometry import Polygon
    for U in L:
        q = Polygon(U).buffer(-0.012, join_style=2, mitre_limit=2)
        if q.is_empty or q.geom_type != 'Polygon' or q.area < 0.004: continue
        Q = np.array(q.exterior.coords)[:-1]; c = Q.mean(0); m = platte(Q - c, 0.055, 0.012, 'eis', ['#bfe6f8', '#a4d6f0', '#d4f0fc', '#8cc8ea'][int(g.integers(4))], hart=30, unten=False, skal=0.5).r(-90, 0, 0); r_ = np.hypot(m.P[:, 0] + c[0], m.P[:, 2] - c[1])[:, None] / 1.9; m.C = np.clip(m.C * (0.72 + 0.46 * r_), 0, 1); a += m.r(g.uniform(-0.9, 0.9), 0, g.uniform(-0.9, 0.9)).t(c[0], -0.03 + g.uniform(-0.006, 0.010), -c[1]).stoff('eis')
    a += schneestreu([(np.cos(q) * 1.55, 0.022, np.sin(q) * 1.55) for q in g.uniform(0, TAU, je(voll=9, pc=6, q=3))], 0.13, 1612, 0.18)


# ---------------------------------------------------------------- große Eisformen
def schollenmuster(R, n, seed, zack=0.10, dicht=0.0, ecken=72):
    """Kreisfläche in unregelmäßige Eisplatten geteilt: Liste von Umrissen (gegen den Uhrzeigersinn, x/z) und Liste der inneren Kanten.
    zack = seitlicher Versatz der Kantenmitten im Verhältnis zur Länge, dicht > 0 rückt die Platten zur Mitte hin zusammen."""
    from scipy.spatial import Voronoi
    from shapely.geometry import Polygon
    g = np.random.default_rng(seed); w, r = g.uniform(0, TAU, n), R * np.sqrt(g.uniform(0, 1, n)) ** (1 + dicht); K = np.c_[np.cos(w) * r, np.sin(w) * r]; aus = np.array([[np.cos(q), np.sin(q)] for q in np.linspace(0, TAU, 24, endpoint=False)]) * R * 4
    kreis = Polygon([(np.cos(q) * R, np.sin(q) * R) for q in np.linspace(0, TAU, ecken, endpoint=False)]); teil = lambda K: [kreis.intersection(Polygon(V.vertices[V.regions[V.point_region[i]]])) for V in [Voronoi(np.vstack([K, aus]))] for i in range(len(K))]
    for _ in range(1 if dicht else 2): Z = np.array([[t.centroid.x, t.centroid.y] for t in teil(K)]); K = Z * (0.6 if dicht else 1.0) + K * (0.4 if dicht else 0.0)
    mitte, innen, out = {}, {}, []; sch = lambda p: (round(float(p[0]), 4), round(float(p[1]), 4))
    for t in teil(K):
        if t.is_empty or t.area < 1e-4: continue
        E = np.array(t.exterior.coords)[:-1]; E = E if Polygon(E).exterior.is_ccw else E[::-1]; U = []
        for a, b in zip(E, np.roll(E, -1, 0)):
            U.append(a); rand = min(np.hypot(*a), np.hypot(*b)) > R * 0.985; l = np.hypot(*(b - a))
            if rand or l < 0.12 * R / n ** 0.5: continue
            k = tuple(sorted((sch(a), sch(b))))
            if k not in mitte: d = np.array([-(b - a)[1], (b - a)[0]]); mitte[k] = (a + b) / 2 + d * g.uniform(-zack, zack) + (b - a) * g.uniform(-0.12, 0.12)
            innen[k] = (np.array(k[0]), mitte[k], np.array(k[1])); U.append(mitte[k])
        out.append(np.array(U))
    return out, list(innen.values())


def eisplatten(L, farbe, seed, bahn=1.6, tief=0.0, ton=0.10):
    """Ebene Platten mit eigener, gedrehter Textur und eigenem Farbton: Fächer um die Mitte, dazwischen ein Ring für den Farbverlauf. farbe(P, Ton) -> Farben."""
    g = np.random.default_rng(seed); P, X, T, F = [], [], [], []; o = 0; hv = STREIFEN['eis'][3]
    for U in L:
        c = U.mean(0); w = g.uniform(0, TAU); t = g.uniform(-ton, ton); z = len(U); ringe = [U, c + (U - c) * 0.5] if S.art == 'voll' else [U]; V = np.vstack(ringe + [c[None]]); D = V - c; P.append(np.c_[V[:, 0], np.full(len(V), tief), V[:, 1]]); X.append(np.c_[D @ [np.cos(w), np.sin(w)] + g.uniform(0, 9), D @ [-np.sin(w), np.cos(w)] + (g.integers(9) * 2 + 41) * bahn]); T.append(np.full(len(V), t)); m = o + len(V) - 1
        for r in range(len(ringe) - 1): F += [q for i in range(z) for q in ((o + i, o + z + i, o + (i + 1) % z), (o + (i + 1) % z, o + z + i, o + z + (i + 1) % z))]
        i0 = o + (len(ringe) - 1) * z; F += [(i0 + i, m, i0 + (i + 1) % z) for i in range(z)]; o += len(V)
    P, X, T, F = np.concatenate(P), np.concatenate(X), np.concatenate(T), np.array(F); return M(P, np.tile([0., 1, 0], (len(P), 1)), uv('eis', X[:, 0], X[:, 1], 0, hv / bahn), np.clip(farbe(P, T), 0, 1), None, F).stoff('eis')


def saeuleneis(p, r, h, seed, c=EISFELS, schnee=True, neig=(0, 0), oben=0.35, g=(1, 2, 2)):
    """Mächtige Eissäule mit schräg gebrochener Kuppe und Schneemütze."""
    return mischstoff(klotz((r, h / 2, r * 0.9), seed, je(voll=11, pc=9, q=7, pcf=5, qf=4), c[0], c[1], stoff='eis', moos=SCHNEE if schnee else None, mh=oben, unten=0, moosdick=0.10 if schnee else 0, hell=0.55, fase=0.05, rau=0.010, g=g)).r(neig[0], 0, neig[1]).t(p[0], p[1] + h / 2, p[2])


@modell('Eisklippe', 'Eisklippe', 'Eis', 'RF_Eisklippe', stufen=2, ao=1.6, note='Gestaffelte Säulen, Schneewächten und Zapfen')
def klippe(a):
    g = np.random.default_rng(1621); n = je(voll=15, pc=15, q=11, pcf=8, qf=7); x = np.linspace(-4.6, 5.6, n); H = lambda q: 5.6 + 1.3 * np.sin(q * 0.75 + 0.6) - 1.6 * np.exp(-((q - 0.3) / 1.0) ** 2) + 0.3 * np.sin(q * 2.9); br = 11.0 / n
    for i, q in enumerate(x): h = H(q); a += saeuleneis((q + g.uniform(-0.1, 0.1), -0.45, -0.75 + 0.35 * np.sin(q * 1.7)), br * g.uniform(0.62, 0.82), h + 0.45, 1622 + i, (('#8accec', '#5aa6d6'), ('#74b8e0', '#4890c6'), ('#a4dcf2', '#6cb4de'))[i % 3], neig=(g.uniform(-3, 3), g.uniform(-4, 4)))
    if fern(): return
    for i, q in enumerate(np.linspace(-4.9, 6.0, je(voll=10, pc=8, q=5))): h = g.uniform(0.9, 2.9); a += saeuleneis((q, -0.4, 0.55 + g.uniform(-0.2, 0.25)), g.uniform(0.42, 0.68), h, 1650 + i, g=1, neig=(g.uniform(2, 9), g.uniform(-6, 6)))
    for i, q in enumerate(np.linspace(-4.1, 5.0, je(voll=9, pc=8, q=5))):   # Eissimse in wechselnder Höhe, darunter die Zapfen
        y = H(q) * g.uniform(0.44, 0.74); b = g.uniform(0.55, 0.95); a += eisblock((b, 0.20, 0.62), 1690 + i, (('#9ad4ee', '#66b0da'), ('#b4e2f4', '#7cc0e2'))[i % 2], sn=0.35, n=9, dick=0.16, g=(1, 2, 2)).r(g.uniform(2, 8), g.uniform(-14, 14), g.uniform(-7, 7)).t(q, y, -0.02); a += zapfenreihe((q - b * 0.86, y - 0.10, 0.36), (q + b * 0.86, y - 0.10, 0.36), je(voll=11, pc=11, q=9), (0.15, 0.95), 0.055, 1670 + i)


def HB(b, h, y0=0.0, e=0.66): return lambda t: (-b * np.cos(np.pi * t) * (1 + 0.10 * np.sin(np.pi * t)), y0 + (h - y0) * np.sin(np.pi * t) ** e)


def eisring(a, L, seed, r=1.0, z0=0.0, n=17, tiefe=1.0, schnee=True, grob=(1, 2, 2)):
    """Bogen aus großen, verkeilten Eisblöcken; L(t) -> (x, y) Mittellinie, t 0..1; r = halbe Dicke."""
    g = np.random.default_rng(seed); n = je(voll=n, pc=n, q=max(7, int(n * 0.65)), pcf=max(6, int(n * 0.5)), qf=max(5, int(n * 0.42))); U = np.linspace(0, 1, 200); Q = np.array([L(u) for u in U]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; T = np.interp(np.linspace(0, s[-1], n), s, U); halb = s[-1] / n / 2
    for i, t in enumerate(T):
        p, q = np.array(L(t)), np.array(L(min(1, t + 0.02))) - np.array(L(max(0, t - 0.02))); w = np.degrees(np.arctan2(q[1], q[0])); c = (('#5fa8d8', '#3a7cb8'), ('#86c8ea', '#58a2d2'), ('#4688c0', '#2c62a0'))[i % 3]; a += klotz((halb * 1.45, r * g.uniform(0.85, 1.15), tiefe * g.uniform(0.85, 1.1)), seed * 7 + i, je(voll=12, pc=10, q=8, pcf=6, qf=5), c[0], c[1], stoff='eis', hell=0.5, fase=0.05, tief=-2, g=grob).r(g.uniform(-9, 9), g.uniform(-12, 12), w + g.uniform(-7, 7)).t(p[0], p[1], z0 + g.uniform(-0.15, 0.15)).stoff('eis')
    if not schnee: return
    V = np.linspace(0.17, 0.83, je(voll=13, pc=9, q=7, pcf=5, qf=4)); A = np.array([L(u) for u in V]); D = np.array([L(u + 0.02) for u in V]) - np.array([L(u - 0.02) for u in V]); D /= np.linalg.norm(D, axis=1, keepdims=True); A = A + np.c_[-D[:, 1], D[:, 0]] * r * 0.76; b = tiefe * 0.80
    a += schneelauf(np.c_[A, z0 + 0.10 * np.sin(np.arange(len(A)) * 2.1 + seed)], b, 0.42, seed * 5, 4, 0.16, 0.16)   # Schnee liegt als eine Decke über dem Scheitel, an den Flanken läuft er aus


@modell('Eisbogen', 'Eisbogen', 'Eis', 'RF_Eisbogen', stufen=2, ao=1.4, note='Natürlicher Bogen aus Blöcken, Zapfen darunter')
def eisbogen(a):
    L = HB(4.25, 4.15, -0.3); eisring(a, L, 1681, 0.62, 0, 17, 0.95, grob=1)
    if fern(): return
    for t in np.linspace(0.18, 0.82, je(voll=11, pc=9, q=6)): p = L(t); a += zapfenreihe((p[0] - 0.4, p[1] - 0.50, -0.25), (p[0] + 0.4, p[1] - 0.50, 0.35), 5, (0.2, 0.85), 0.06, int(t * 1000))
    for s in (-1, 1): a += eisblock((0.70, 0.5, 0.8), 1690 + s, sn=0.4, g=(1, 2, 2)).t(s * 4.35, -0.1, 0.55 * s)


@modell('Hoehle', 'Höhlenmund', 'Eis', 'RF_Hoehle', stufen=2, ao=1.6, note='Dicker Eiskranz mit Zapfenvorhang')
def hoehle(a):
    for i, z in enumerate((1.25, -0.2, -1.55)): L = HB(4.25 - 0.06 * i, 4.12 - 0.08 * i, -0.35); eisring(a, L, 1701 + i * 11, 0.66, z, 16, 0.95, schnee=nah() or i == 0, grob=1 if i == 0 else (1, 2, 2))
    if fern(): return
    for z in (1.7, 0.2, -1.2):
        for t in np.linspace(0.14, 0.86, je(voll=12, pc=9, q=5)): p = L(t); a += zapfenreihe((p[0] - 0.35, p[1] - 0.50, z - 0.2), (p[0] + 0.35, p[1] - 0.50, z + 0.2), 4, (0.25, 1.05), 0.065, int(t * 1000 + z * 77) % 9999)
    for s_, z in ((-1, 1.45), (1, 1.60), (-1, -1.0), (1, -0.8)): a += druse([(0, 0, 0.17, 1.35, 0), (0.24 * -s_, 0.10, 0.11, 0.85, 16), (0.05, 0.28, 0.10, 0.65, 20), (0.10 * s_, -0.26, 0.09, 0.55, 20)], seed=int(1739 + s_ * 3 + z * 10)).t(s_ * 3.50, -0.32, z)


@modell('Eisbruecke', 'Eisbrücke', 'Eis', 'RF_Eisbruecke', stufen=2, boden=False, ao=0.8, note='Gewölbte Eisbohlen, Kristallpfosten, Zapfen')
def bruecke(a):
    Y = lambda x: 0.84 - 0.0185 * x * x; n = je(voll=19, pc=19, q=13, pcf=7, qf=5); g = np.random.default_rng(1811); xs = np.linspace(-6.08, 6.08, n + 1)
    for i in range(n):
        x = (xs[i] + xs[i + 1]) / 2; b = xs[i + 1] - xs[i]; w = np.degrees(np.arctan(-0.037 * x)); m = quader(b - 0.02, 0.34, 2.96 + g.uniform(-0.05, 0.05), 'eis', 0.035, je(voll=2, pc=1), None); m.C = np.clip(m.C * misch('#8fd2f0', '#d4f2fe', g.uniform(0, 1)) * (0.80 + 0.35 * (m.P[:, 1:2] > 0)), 0, 1); a += m.stoff('eis').r(0, 0, w).t(x, Y(x) - 0.17 + g.uniform(-0.012, 0.012), g.uniform(-0.02, 0.02))
    xr = np.linspace(-6.05, 6.05, je(voll=17, pc=11, q=7, pcf=5, qf=4))
    for s in (-1, 1):
        a += rohr([(x, Y(x) + 0.03, s * 1.42) for x in xr], 1.0, quer=np.array([[-0.10, -0.34], [0.10, -0.34], [0.13, -0.05], [0.10, 0.09], [-0.10, 0.09], [-0.13, -0.05]]), stoff='eisstein', c=NAVY2, up=(0, 1, 0), runde=False)
        if nah(): a += rohr([(x, Y(x) + 0.135, s * 1.42) for x in xr], 1.0, quer=np.array([[-0.075, -0.02], [0.075, -0.02], [0.06, 0.02], [-0.06, 0.02]]), stoff='metall', c=GOLD, g=1.0, up=(0, 1, 0), runde=False)
        a += schneelauf([(x, Y(x) + 0.13, s * 1.43) for x in xr], 0.11, 0.10, 1820 + s, 3, 0.3)
        for i, x in enumerate(np.linspace(-5.5, 5.5, 5)):
            a += klotz((0.17, 0.20, 0.17), 1830 + i + 10 * s, 8, STEIN[1], STEIN[0], stoff='eisstein', g=2).t(x, Y(x) + 0.18, s * 1.42); a += eiskristall(0.125, 1.45 if i % 2 == 0 else 1.15, 1840 + i + 10 * s, 6, mat='aqua' if i % 2 == 0 else 'eis', farbe=KLAR if i % 2 == 0 else None).t(x, Y(x) + 0.30, s * 1.42)
            if S.art in ('voll', 'pc'): a += goldring(0.135, Y(x) + 0.42, 0.05, 0.02, 12).t(x, 0, s * 1.42)
    if fern(): return
    for z, n_, l in ((1.42, 32, 1.9), (-1.42, 32, 1.9), (0.45, 13, 2.3), (-0.5, 13, 2.3)): a += zapfenreihe((-5.7, -0.02, z), (5.7, -0.02, z), n_, (0.25, l), 0.085, int(1851 + z * 10), durch=-0.60)
    for i, x in enumerate(np.linspace(-4.7, 4.7, je(voll=9, pc=7, q=4))): a += rundhaube(g.uniform(0.35, 0.6), 0.05, 1860 + i, 0.02, 0.01, 18, 3).r(0, 0, np.degrees(np.arctan(-0.037 * x))).t(x, Y(x) - 0.005, g.uniform(-0.7, 0.7))


@modell('Eisader', 'Eisader', 'Eis', 'RF_Eisader', stufen=2, ao=0.8, note='Fels, aus dem leuchtende Kristalle brechen')
def eisader(a):
    felsen(a, [((0.05, 0.38, 0), (1.42, 0.72, 1.35), 1871, FELS2, 0.62, 13), ((-1.15, 0.18, 0.75), (0.55, 0.42, 0.48), 1872, FELS, 0.45, 10), ((1.35, 0.15, 0.55), (0.50, 0.40, 0.55), 1873, FELS3, 0.45, 10)], g=(0, 0, 1), g2=(1, 2, 2), dick=0.05); a.teil(druse([(0.1, 0.1, 0.15, 0.95, 0), (-0.25, 0.25, 0.11, 0.70, 16), (0.42, 0.2, 0.12, 0.78, 15), (0.2, -0.3, 0.10, 0.6, 18)], 'aqua', KLAR, 1874).t(0, 0.80, 0), (0, 0.8, 0), pulst(0.015, 6)); a += druse([(-0.95, 0.75, 0.10, 0.62, 40), (1.05, 0.62, 0.10, 0.60, 38), (0.95, -0.70, 0.09, 0.5, 38), (-0.85, -0.55, 0.09, 0.5, 40)], 'eis', None, 1875).t(0, 0.45, 0)


@modell('Geysir', 'Eisgeysir', 'Eis', 'RF_Geysir', ao=0.6, note='Kraterrand mit Sinterstufen; die Fontäne steuert das Spiel')
def geysir(a):
    g = np.random.default_rng(1881); n = 13
    for i in range(n): w = i * TAU / n + g.uniform(-0.08, 0.08); q = g.uniform(0.25, 0.36); a += klotz((q * 1.15, q * 0.75, q), 1882 + i, 9, *(FELS2, FELS, FELS3)[i % 3], moos=SCHNEE, mh=0.42, unten=0.3, moosdick=0.10, g=(1, 1, 2)).r(0, -np.degrees(w), 0).t(np.cos(w) * 1.24, 0.12, np.sin(w) * 1.24)
    k = je(voll=48, pc=22, q=11); th = np.linspace(0, TAU, k + 1); R = [(1.10, 0.10), (0.98, 0.26), (0.86, 0.24), (0.80, 0.30), (0.66, 0.27), (0.60, 0.16), (0.34, 0.02), (0.0, -0.06)]; P = np.array([np.stack([np.cos(th) * r * (1 + 0.05 * np.sin(5 * th + r * 9)), np.full(k + 1, y), np.sin(th) * r * (1 + 0.05 * np.sin(5 * th + r * 9))], 1) for r, y in R]).transpose(1, 0, 2); m = putz_(nach_oben(_netz(P, k + 1, len(R), 'eis', 6, 1.4, zu=True))); m.C = rampe(['#2c8cc0', '#70c8e8', '#d0f4ff', '#ffffff'], np.clip(np.hypot(m.P[:, 0], m.P[:, 2]) / 0.95, 0, 1)); a += m.stoff('eis')
    F = M()
    for i, (x, z, rr, h, ne) in enumerate(((0, 0, 0.22, 5.45, 0), (0.18, 0.08, 0.16, 4.4, 4), (-0.18, 0.10, 0.17, 4.7, 4), (0.04, -0.20, 0.15, 3.9, 5), (0.28, -0.16, 0.12, 2.9, 8), (-0.28, -0.12, 0.12, 3.1, 8), (0.02, 0.32, 0.12, 2.6, 9))):
        t = np.linspace(0, 1, je(voll=20, pc=9, q=4) + 1); q = dreh(np.stack([rr * (0.75 + 0.5 * np.sin(np.pi * t ** 0.8)) * (1 - t) ** 0.55 * (1 + (0.12 * np.sin(t * h * 7 + i) if S.art != 'q' else 0)) + 0.004, h * t], 1), je(voll=16, pc=8, q=5) / max(S.q, 1e-6), 'eis', None, hart=180); q.C = rampe(['#58d0e4', '#a8f0f8', '#f0ffff', '#ffffff'], q.P[:, 1] / h); F = F + q.stoff('aqua').mat(_kipp(np.arctan2(z, x), ne)).t(x, 0.05, z)
    for i in range(je(voll=15, pc=10, q=5)):   # Wasserbögen, die oben auseinanderfallen
        w = i * 2.4 + g.uniform(-0.3, 0.3); h = g.uniform(2.6, 4.9); v = g.uniform(0.55, 1.05); t = np.linspace(0, 1, je(voll=11, pc=6, q=4)); y = h + 0.55 * np.sin(np.pi * np.minimum(1, t * 1.6)) - 1.9 * t ** 2.2; B = np.c_[np.cos(w) * (0.05 + v * t), y, np.sin(w) * (0.05 + v * t)]
        m = rohr(B, lambda q: 0.062 * (0.35 + 0.9 * np.sin(np.pi * min(1, q * 1.15 + 0.12)) ** 0.8) * (1 - 0.55 * q), je(voll=9, pc=6, q=4) / max(S.q, 1e-6), 'eis', None, zu=False); m.C = rampe(['#ffffff', '#d8fbff', '#8ce4f0'], np.clip((h + 0.5 - m.P[:, 1]) / 2.4, 0, 1)); F = F + m.stoff('aqua')
    for i in range(je(voll=26, pc=14, q=7)): w = g.uniform(0, TAU); h = g.uniform(1.8, 5.5); d = 0.12 + 0.55 * (h / 5.5) ** 2; F = F + kristall(0.05, 0.16, 5, 'aqua', '#e8ffff').r(g.uniform(0, 90), 0, g.uniform(0, 90)).t(np.cos(w) * d, h, np.sin(w) * d)
    a.teil(F, (0, 0.05, 0), Motion('fontaene', smin=0.96, smax=1.04, s_c=3))


@modell('Quelle', 'Heiße Quelle', 'Eis', 'RF_Quelle', ao=0.5, note='Warme Steine, Sinterrand und Dampf; die Wasserfläche ist ein schlichtes eigenes Teil')
def quelle(a):
    g = np.random.default_rng(1901); n = 15
    for i in range(n): w = i * TAU / n + g.uniform(-0.06, 0.06); q = g.uniform(0.26, 0.38); a += klotz((q * 1.1, q * 0.85, q * 0.95), 1902 + i, 9, *(FELS, FELS2, ('#a89c9c', '#857a80'))[i % 3], moos=SCHNEE, mh=0.48, unten=0.2, moosdick=0.09, g=(1, 1, 2)).r(0, -np.degrees(w), 0).t(np.cos(w) * 1.80, 0.16, np.sin(w) * 1.80)
    for i in range(je(voll=17, pc=11, q=6)): w = g.uniform(0, TAU); q = g.uniform(0.10, 0.17); a += klotz((q, q * 0.7, q), 1930 + i, 8, '#9a8e92', '#766a74', hell=0.4, g=(1, 2, 2)).t(np.cos(w) * 1.48, 0.10, np.sin(w) * 1.48)
    N = je(voll=40, pc=20, q=12) / max(S.q, 1e-6)
    for pr, st, mt in (([(0, -0.02), (0.9, 0.0), (1.35, 0.06), (1.62, 0.16)], 'stein', 'atlas'), ([(0, 0.17), (0.8, 0.171), (1.56, 0.17)], 'eis', 'aqua')):
        m = nach_oben(dreh(pr, N, st, '#5a7a94' if st == 'stein' else None, hart=180)); m.C = rampe(['#1c98b0', '#48c4d0', '#a8f0ec'], np.hypot(m.P[:, 0], m.P[:, 2]) ** 2 / 2.43) if st == 'eis' else m.C; a += m.stoff(mt)
    for i, (x, z) in enumerate(((0.55, 0.2), (-0.5, 0.45), (0.05, -0.6))): a.teil(sum((kugel(q, je(voll=12, pc=7, q=5) / max(S.q, 1e-6), 'schnee', '#ffffff').t(x + dx, 0.34 + dy, z + dz) for dx, dy, dz, q in ((0, 0, 0, 0.13), (0.11, 0.05, 0.03, 0.09), (-0.09, 0.07, -0.04, 0.08))), M()), (x, 0.3, z), dampft(1.3, 3 + i, 1.5, ph=i * 0.33))

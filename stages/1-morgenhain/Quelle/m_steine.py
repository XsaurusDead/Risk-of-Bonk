"""Felsen, Kiesel, Trittsteine, Ruinenmauern, Bögen, Säulen, Böden, Standbilder und der Runenstein."""
from teile import *
from natur import *
from gestein import *
from dach import putzflaeche

GRAU, BLAU, WARM, LILA = ('#a9a7a4', '#8d8b92'), ('#a3a6b2', '#80828e'), ('#b8ac9c', '#94897e'), ('#a89cae', '#847a90')
HALM = ['#33561c', '#6ca030', '#aed84c', '#eefa9c']


def tuffs(a, P, h=0.22, n=9, seed=1, br=0.02):
    """Kleine Grasbüschel in Ritzen."""
    if fern(): return
    g = np.random.default_rng(seed); z = je(voll=n, pc=max(4, n // 2), q=3, pcm=3)
    for k, p in enumerate(P): w = np.arange(z) * GOLDW; a.wiege(halme(np.stack([np.cos(w) * 0.03, w * 0, np.sin(w) * 0.03], 1) + p, np.stack([np.cos(w), w * 0, np.sin(w)], 1), h * g.uniform(0.6, 1.1, z), br * (1 if nah() else 1.6), HALM, 0.55, seed=k), tuple(p), 2.2, 2 + k % 3)


def felsen(a, L, moosdick=0.05, tuff=()):
    """L = [(Mitte, Halbmaße, Seed, Farben, Moos-Schwelle oder None, Felder)]"""
    for m, h, s, c, mo, n in L: a += klotz(np.asarray(h) * 1.06, s, 9 + n // 5, c[0], c[1], moos=MOOS if mo is not None else None, mh=mo or 0, unten=0.55, moosdick=moosdick if mo is not None else 0).t(*m)
    tuffs(a, tuff)


@modell('Moss', 'Moosfels', 'Felsen', 'RW_Moss', stufen=2, ao=0.8, note='Dickes Moospolster und Grasbüschel')
def moss(a): felsen(a, [((-0.12, 0.85, -0.10), (1.02, 1.16, 1.05), 901, GRAU, 0.42, 30), ((-0.78, 0.28, 0.72), (0.46, 0.48, 0.44), 902, BLAU, 0.35, 18), ((0.42, 0.34, 0.82), (0.36, 0.56, 0.36), 903, GRAU, 0.35, 18), ((0.70, 0.12, 0.45), (0.28, 0.24, 0.28), 904, LILA, 0.4, 12)], 0.055, [(-0.2, 1.9, 0.1), (0.3, 1.82, -0.3), (-0.8, 0.74, 0.72), (0.45, 0.88, 0.8)])


@modell('Slate', 'Schieferfels', 'Felsen', 'RW_Slate', stufen=2, ao=0.8, note='Klare Bruchkanten und feine Risse')
def slate(a): felsen(a, [((0.05, 0.75, -0.18), (1.05, 1.14, 1.04), 911, WARM, None, 30), ((-0.80, 0.42, 0.45), (0.40, 0.62, 0.40), 912, LILA, None, 18), ((0.42, 0.30, 0.78), (0.48, 0.44, 0.38), 913, BLAU, None, 18), ((-0.2, 0.10, 0.95), (0.24, 0.2, 0.22), 914, WARM, None, 12)], tuff=[(-0.35, 0, 1.12), (0.85, 0, 0.75)])


@modell('Crag', 'Felsnadel', 'Felsen', 'RW_Crag', stufen=2, ao=1.6, note='Dickes Moospolster und Grasbüschel')
def crag(a): felsen(a, [((-0.05, 1.8, -0.2), (1.95, 2.62, 2.05), 921, GRAU, 0.48, 36), ((-1.45, 0.7, 1.15), (0.85, 1.10, 0.80), 922, BLAU, 0.38, 22), ((0.75, 1.0, 1.65), (0.72, 1.45, 0.68), 923, GRAU, 0.40, 22), ((1.65, 0.45, 0.7), (0.62, 0.72, 0.62), 924, LILA, 0.4, 16)], 0.05, [(0.2, 4.15, 0.2), (-0.7, 4.0, -0.5), (0.75, 2.38, 1.6), (-1.5, 1.72, 1.1)])


@modell('Flint', 'Feuersteinfels', 'Felsen', 'RW_Flint', stufen=2, ao=1.4, note='Klare Bruchkanten und feine Risse')
def flint(a): felsen(a, [((0.1, 1.35, -0.25), (2.05, 2.05, 2.10), 931, LILA, None, 36), ((-1.75, 0.65, 0.9), (0.68, 0.92, 0.66), 932, BLAU, None, 20), ((0.35, 0.45, 1.85), (0.62, 0.66, 0.55), 933, LILA, None, 18), ((1.55, 0.35, 1.35), (0.55, 0.52, 0.52), 934, WARM, None, 16)], tuff=[(-0.7, 0, 2.05), (1.1, 0, 2.0), (-2.2, 0, 1.4)])


@modell('Rock_Medium_2', 'Findling', 'Felsen', stufen=2, ao=0.8, note='Bemooste Flanken')
def findling(a): felsen(a, [((-0.2, 0.8, 0.1), (1.42, 1.02, 1.14), 941, GRAU, 0.62, 30)], 0.035)


@modell('Rock_Medium_4', 'Findling mit Trabanten', 'Felsen', stufen=2, ao=0.8, note='Bemooste Flanken')
def findling2(a): felsen(a, [((0.15, 0.72, 0.0), (1.15, 1.2, 1.12), 951, GRAU, 0.58, 28), ((1.45, 0.12, 0.45), (0.78, 0.62, 0.82), 952, BLAU, 0.45, 20), ((-0.85, 0.05, 0.85), (0.60, 0.50, 0.66), 953, GRAU, 0.45, 18), ((0.6, 0.0, -1.2), (0.6, 0.45, 0.45), 954, WARM, 0.45, 14)], 0.04)


@modell('Pebble', 'Kiesel', 'Felsen', 'RW_Pebble', stufen=2, ao=0.12, note='Drei rundgeschliffene Steine')
def pebble(a):
    for m, h, s, c in (((0.03, 0.055, -0.02), (0.17, 0.085, 0.15), 961, WARM), ((-0.16, 0.03, 0.05), (0.065, 0.05, 0.07), 962, GRAU), ((0.09, 0.035, 0.16), (0.10, 0.055, 0.075), 963, LILA)): a += brocken(h, s, 14, 4.2, 5, 0.3, (0.85, 1.05), 0.03, c[0], c[1]).t(*m)


@modell('Pebble_Square_1', 'Pflasterstein', 'Felsen', stufen=2, ao=0.12, note='Mit Moos am Rand')
def pebble2(a): a += brocken((0.205, 0.075, 0.21), 966, 16, 12, 6, 0.12, (0.84, 1.0), 0.03, *GRAU, moos=MOOS, mh=1.4, unten=1.3).t(0, 0.055, 0.01)


# ---------------------------------------------------------------- Trittsteine
def zellen(b, t, nx, nz, seed, eck=False, fuge=0.035):
    """Steinplatten im lockeren Raster: Liste (Mitte, Halbmaße)."""
    g = np.random.default_rng(seed); out = []
    for j in range(nz):
        w = g.uniform(0.75, 1.3, nx + (0 if eck else j % 2)); x = -b + 2 * b * np.r_[0, np.cumsum(w)] / w.sum(); z0, z1 = -t + 2 * t * j / nz, -t + 2 * t * (j + 1) / nz
        for i in range(len(w)): out.append((((x[i] + x[i + 1]) / 2, (z0 + z1) / 2), ((x[i + 1] - x[i]) / 2 - fuge, (z1 - z0) / 2 - fuge)))
    return out


def ohne_boden(m):
    """Unterseite weglassen (liegt immer in der Erde)."""
    if S.art == 'voll': return m
    n = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); k = n[:, 1] > -0.75 * np.linalg.norm(n, axis=1); m.F = m.F[k]; m.K = m.K[k]; return m


def weg(a, Z, seed, h=0.055, p=10, rund=False, c=GRAU, n=14, moos_=True):
    g = np.random.default_rng(seed)
    for k, ((x, z), (bx, bz)) in enumerate(Z):
        cc = [GRAU, BLAU, WARM, GRAU][int(g.integers(4))]; m = brocken((bx * 1.10, h * g.uniform(0.8, 1.1), bz * 1.10), seed * 31 + k, n, 4.2 if rund else p, 5, 0.16, (0.82, 1.02), 0.035, cc[0], cc[1], moos=MOOS if moos_ else None, mh=1.5, unten=1.4, hell=0.16, nmin=1 if S.art == 'qf' else 2); m = ohne_boden(m); a += m.r(0, g.uniform(-9, 9) if rund else g.uniform(-2.5, 2.5), g.uniform(-2, 2)).t(x, h * 0.45, z)
    if S.art == 'voll' or S.art == 'pc': tuffs(a, [(Z[i][0][0] + Z[i][1][0] + 0.02, 0, Z[i][0][1]) for i in range(0, len(Z), je(voll=3, pc=7))], 0.12, 6, seed, 0.014)


modell('Path', 'Trittstein', 'Felsen', 'RW_Path', stufen=2, ao=0.1, note='Flache Platte mit Nebenstein')(lambda a: weg(a, [((0.08, -0.02), (0.46, 0.44)), ((-0.48, 0.38), (0.19, 0.18))], 971, 0.05, rund=True, n=20))
modell('RockPath_Round_Small_2', 'Rundes Trittpflaster', 'Felsen', stufen=2, ao=0.12, note='Einzelne Steine mit Moosfugen')(lambda a: weg(a, zellen(0.55, 0.66, 3, 4, 972, fuge=0.022), 972, 0.055, rund=True))
modell('RockPath_Round_Wide', 'Rundes Trittpflaster, breit', 'Felsen', stufen=2, ao=0.12, note='Einzelne Steine mit Moosfugen')(lambda a: weg(a, zellen(1.02, 1.02, 5, 6, 973, fuge=0.022), 973, 0.055, rund=True, n=11))
modell('RockPath_Square_Small_1', 'Eckiges Trittpflaster', 'Felsen', stufen=2, ao=0.12, note='Einzelne Steine mit Moosfugen')(lambda a: weg(a, zellen(0.49, 0.48, 2, 3, 974, fuge=0.02), 974, 0.075))
modell('RockPath_Square_Small_2', 'Eckiges Trittpflaster, versetzt', 'Felsen', stufen=2, ao=0.12, note='Einzelne Steine mit Moosfugen')(lambda a: weg(a, zellen(0.49, 0.48, 2, 3, 985, fuge=0.02), 985, 0.075))
modell('RockPath_Square_Wide', 'Eckiges Trittpflaster, breit', 'Felsen', stufen=2, ao=0.12, note='Einzelne Steine mit Moosfugen')(lambda a: weg(a, zellen(1.0, 0.98, 4, 5, 976, fuge=0.02), 976, 0.08, n=11))

# ---------------------------------------------------------------- Ruinenmauern
RUINE = ('#b4a88e', '#a59a82', '#c2b69c', '#988e7a', '#ab9f88'); KW = dict(stoff='stein', hell=0.24, mh=0.62)


def ruine(a, b, h, d, reihen, feld, seed, z=0.0, behalten=None, frei=None, moos=True, ranke=None, n=9, **k):
    a += mauer(b, h, d, reihen, feld, seed, RUINE, behalten, '#5a5346', MOOS if moos else None, n, frei=frei, **{**KW, **k}).t(0, 0, z)
    for p in ranke or (): a.wiege(efeu(p[0], p[1], seed + len(p[0]), normale=(0, 0, 1)), tuple(p[0][-1]), 0.5, 3)


def _loch(xs):
    """Lücken als Bruchlinie: xs = [(y0, y1, x0, x1)] ohne Steine."""
    return lambda x, y: not any(y0 <= y < y1 and x0 < x < x1 for y0, y1, x0, x1 in xs)


modell('Wall', 'Ruinenmauer', 'Ruinen', ao=0.25, note='Einzeln gehauene Steine, Efeu bewegt sich')(lambda a: ruine(a, 2.0, 1.98, 0.24, 6, 0.52, 1001, -0.11, ranke=[([(0.9, 1.98, 0.02), (0.75, 1.5, 0.03), (0.85, 1.0, 0.03)], 90)]))
modell('WallBroken', 'Ruinenmauer, ausgebrochen', 'Ruinen', ao=0.25, note='Stufig ausgebrochene Krone')(lambda a: ruine(a, 2.0, 1.95, 0.25, 6, 0.50, 1002, -0.12, lambda x, y: abs(x) < 1.02 - max(0, y - 1.0) * 0.85 and not (0.98 < y < 1.32 and -0.45 < x < -0.1), ranke=[([(-0.8, 1.05, 0.02), (-0.7, 0.6, 0.03), (-0.85, 0.2, 0.03)], 70)]))
modell('WallHole', 'Ruinenmauer mit Durchbruch', 'Ruinen', ao=0.25, note='Durchbruch in der Mitte')(lambda a: ruine(a, 2.0, 2.0, 0.25, 6, 0.50, 1003, -0.11, _loch([(0.33, 0.67, -0.35, 0.5), (0.67, 1.33, -0.55, 0.6), (1.33, 1.67, -0.2, 0.25)]), ranke=[([(-0.5, 1.98, 0.02), (-0.75, 1.5, 0.03), (-0.8, 1.1, 0.03)], 80)]))
modell('WallHalf', 'Halbe Ruinenmauer', 'Ruinen', ao=0.25, note='Schmales Stück')(lambda a: ruine(a, 1.04, 1.98, 0.24, 6, 0.55, 1004, 0.11))
modell('WallDoubleBroken', 'Mauerrest, dick', 'Ruinen', ao=0.25, note='Zwei Steinlagen, von allen Seiten')(lambda a: ruine(a, 2.0, 0.99, 0.52, 3, 0.55, 1005, 0, lambda x, y: x < 1.0 - max(0, y - 0.3) * 0.9 and x > -1.02 + max(0, y - 0.62) * 1.0))
modell('WallDoubleHole', 'Dicke Ruinenmauer mit Durchbruch', 'Ruinen', ao=0.25, note='Zwei Steinlagen, Efeu bewegt sich')(lambda a: ruine(a, 2.0, 1.98, 0.52, 6, 0.50, 1006, 0, _loch([(0.33, 0.67, -0.05, 0.2), (0.67, 1.33, -0.42, 0.45), (1.33, 1.67, -0.2, 0.05)]), ranke=[([(0.75, 1.98, 0.27), (0.8, 1.5, 0.29), (0.7, 1.15, 0.29)], 80)]))


def _bogen_frei(r, y0, spitz=0.0):
    """Steine an der Bogenöffnung kürzen: halbe Breite der Öffnung in Höhe y."""
    def halb(y): q = np.clip((y - y0) / (r * (1 + spitz)), 0, 1); return r * np.sqrt(max(0, 1 - q ** (2 - 0.5 * spitz))) if y > y0 else r
    def f(a, e, u, o):
        w = halb((u + o) / 2 - 0.02); out = []
        if u > y0 + r * (1 + spitz) - 0.16 or w < 0.12: return [(a, e, u, o)]
        if a < -w: out.append((a, min(e, -w), u, o))
        if e > w: out.append((max(a, w), e, u, o))
        return [q for q in out if q[1] - q[0] > 0.07]
    return f, halb


def torbogen(a, seed, spitz, ueber=False):
    r, y0 = 1.46, 1.80 if spitz else 1.98; f, halb = _bogen_frei(r + 0.24, y0, spitz); ruine(a, 4.0, 3.98, 0.30, 12, 0.42, seed, -0.11, frei=f, n=6); n = 15; g = np.random.default_rng(seed)
    # Keilsteine
    for i in range(n):
        t0, t1 = np.pi * i / n, np.pi * (i + 1) / n; t = (t0 + t1) / 2; k = lambda q, R: np.array([np.cos(q) * R, y0 + np.sin(q) ** (1 / (1 + 0.35 * spitz)) * R * (1 + spitz)]); mi = (k(t, r) + k(t, r + 0.26)) / 2; d = k(t, r + 0.26) - k(t, r); l = np.linalg.norm(k(t1, r + 0.13) - k(t0, r + 0.13)); w = np.degrees(np.arctan2(d[1], d[0])); key = i == n // 2
        a += brocken((0.145 * (1.25 if key else 1), l / 2 - 0.008, 0.19 + 0.02 * key), seed + 50 + i, 8, 15, 3, 0.05, (0.88, 1.02), 0.02, RUINE[2] if key else RUINE[int(g.integers(5))], moos=MOOS, mh=0.7, hell=0.24).r(0, 0, w).t(mi[0], mi[1], -0.11)
    for s in (-1, 1): a += brocken((0.26, 0.07, 0.21), seed + 80 + s, 9, 16, 2, 0.04, (0.9, 1.0), 0.02, RUINE[2], hell=0.24).t(s * 1.70, y0 - 0.06, -0.11)
    if ueber:
        for P, n_ in (([(-1.8, 3.98, 0.06), (-1.75, 3.3, 0.08), (-1.85, 2.4, 0.08), (-1.7, 1.5, 0.09), (-1.8, 0.7, 0.08)], 330), ([(-1.4, 4.0, 0.07), (-0.6, 3.95, 0.09), (0.3, 4.0, 0.08), (1.2, 3.95, 0.09)], 260), ([(1.85, 4.0, 0.07), (1.7, 3.2, 0.08), (1.8, 2.6, 0.08), (1.75, 1.9, 0.08)], 220), ([(-0.9, 3.9, 0.06), (-1.0, 3.3, 0.09), (-0.95, 2.95, 0.06)], 70), ([(0.7, 3.95, 0.06), (0.75, 3.4, 0.09), (0.7, 3.1, 0.05)], 60)): a.wiege(efeu(P, n_, seed + n_, 0.12, 0.10, streu=0.10, akzent='#f4f0ff', akz=0.05), tuple(P[0]), 0.7, 2 + n_ % 3)


modell('WallArchGothic', 'Spitzbogen-Durchgang', 'Ruinen', ao=0.35, note='Keilsteine, Kämpfer, Schlussstein')(lambda a: torbogen(a, 1011, 0.16))
modell('WallArchRoundOvergrown', 'Überwachsener Rundbogen', 'Ruinen', ao=0.35, note='Dichter Efeu schwankt im Wind')(lambda a: torbogen(a, 1021, 0.0, True))


@modell('Brick', 'Mauerstein, einzeln', 'Ruinen', ao=0.15, note='Abgeschlagene Ecken')
def brick(a): a += brocken((0.262, 0.155, 0.145), 1031, 18, 13, 6, 0.08, (0.80, 1.0), 0.03, *RUINE[:2], moos=MOOS, mh=0.75, risse=0.02).t(0.015, 0.152, -0.015)


@modell('Bricks', 'Mauersteine, verstreut', 'Ruinen', ao=0.2, note='Fünf Brocken')
def bricks(a):
    for i, (x, z, w, y, k) in enumerate(((-0.75, 0.35, 12, 0.13, 0), (0.2, -0.35, -25, 0.13, 0), (0.32, 0.42, 70, 0.13, 0), (-0.12, 0.12, 40, 0.13, 6), (0.24, 0.02, 8, 0.38, -8))): a += brocken((0.25, 0.135, 0.15), 1041 + i, 13, 13, 5, 0.08, (0.80, 1.0), 0.03, RUINE[i], RUINE[(i + 1) % 5], moos=MOOS, mh=0.75).r(0, w, k).t(x, y, z)
    tuffs(a, [(-0.45, 0, 0.5), (0.55, 0, -0.1)], 0.18)


def bodenplatten(a, Z, seed, c=RUINE, dreh_=None):
    g = np.random.default_rng(seed)
    for k, ((x, z), (bx, bz)) in enumerate(Z): a += brocken((bx, 0.055, bz), seed + k, 11, 24, 3, 0.03, (0.95, 1.08), 0.02, c[int(g.integers(5))], moos=MOOS, mh=1.35, unten=0.9, hell=0.22).r(g.uniform(-1, 1), dreh_[k] if dreh_ else 0, g.uniform(-1, 1)).t(x, -0.035 + g.uniform(-0.008, 0.008), z)
    if nah(): a += quader(1.94, 0.04, 1.94, 'erde', 0, None, '#8a7a5a', bs=1).t(0, -0.085, 0)
    tuffs(a, [(0.5 * i, -0.02, 0.5 * j) for i, j in ((0, 1), (1, -1), (-1, 0))][:je(voll=3, pc=1)], 0.13, 6, seed, 0.014)


R_ = lambda n, l=1.0, f=0.012: [((-l + 2 * l * (i + 0.5) / n, -l + 2 * l * (j + 0.5) / n), (l / n - f, l / n - f)) for i in range(n) for j in range(n)]
modell('FloorSquareLarge', 'Bodenplatten, groß', 'Ruinen', ao=0.12, note='Vier Platten mit Moosfugen')(lambda a: bodenplatten(a, R_(2), 1051))
modell('FloorSquares', 'Bodenplatten, klein', 'Ruinen', ao=0.12, note='Sechzehn Platten mit Moosfugen')(lambda a: bodenplatten(a, R_(4), 1061))
modell('FloorDiamond', 'Bodenplatten mit Raute', 'Ruinen', ao=0.12, note='Zierraute in der Mitte')(lambda a: bodenplatten(a, [z for z in R_(4) if max(abs(z[0][0]), abs(z[0][1])) > 0.5] + [((0, 0), (0.335, 0.335))] + [((s * 0.36, t * 0.36), (0.13, 0.13)) for s in (-1, 1) for t in (-1, 1)], 1071, dreh_=[0] * 12 + [45] + [0] * 4))


# ---------------------------------------------------------------- Turmmauern: Bruchstein mit Holzbalken
BRUCH = ('#d2c2a4', '#c0b090', '#ddd0b4', '#b4a68a', '#c8b48e')


def bruchfeld(form, seed, dichte=8.5, fuge=0.022, hoch=(0.035, 0.085), farben=BRUCH, nk=1.0):
    """Bruchsteine füllen ein Vieleck (shapely): Voronoi-Zellen, an Öffnungen geschnitten, jeder Stein gewölbt. Außen = +z."""
    from scipy.spatial import Voronoi; import shapely.geometry as sg; g = np.random.default_rng(seed); x0, y0, x1, y1 = form.bounds; b, h = x1 - x0, y1 - y0; nx, ny = max(2, int(round(b * dichte ** 0.5 * 1.1))), max(2, int(round(h * dichte ** 0.5 * 1.25)))
    P = np.array([[x0 + b * (i + 0.25 + 0.5 * (j % 2)) / nx, y0 + h * (j + 0.5) / ny] for j in range(ny) for i in range(nx)]) + g.uniform(-0.26, 0.26, (nx * ny, 2)) * [b / nx, h / ny]; Q = np.vstack([P, P * [-1, 1] + [2 * x1, 0], P * [-1, 1] + [2 * x0, 0], P * [1, -1] + [0, 2 * y0], P * [1, -1] + [0, 2 * y1]]); V = Voronoi(Q); out = M(); n = je(voll=int(26 * nk), pc=int(11 * nk), q=6, pcm=6, pcf=5); m = je(voll=5, pc=2, q=1)
    for k in range(len(P)):
        z = sg.Polygon(V.vertices[V.regions[V.point_region[k]]]).intersection(form)
        for t in getattr(z, 'geoms', [z]):
            t = t.buffer(-fuge - 0.02, quad_segs=2).buffer(0.02, quad_segs=2)
            for t in getattr(t, 'geoms', [t]):
                if t.is_empty or t.area < 0.004: continue
                r_ = t.exterior; c = np.array(t.centroid.coords[0]); R = np.array([r_.interpolate(q, normalized=True).coords[0] for q in np.linspace(0, 1, n, endpoint=False)])
                if np.sum(kreuz2(R - c, np.roll(R, -1, 0) - c)) < 0: R = R[::-1]
                hh = g.uniform(*hoch); PP = [np.array([[*c, hh]])] + [np.c_[c + (R - c) * q, np.full(n, hh * max(0, 1 - q ** 4) ** 0.5 - 0.012 * (q > 0.99))] for q in (np.linspace(0, 1, m + 1)[1:] ** 0.7 if m > 1 else [0.82, 1.0])]; PP = np.concatenate(PP); mm = (len(PP) - 1) // n; F = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)]
                for j in range(mm - 1): F += [q for i in range(n) for b_ in [(1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n)] for q in ([b_[0], b_[1], b_[2]], [b_[0], b_[2], b_[3]])]
                F = np.array(F); PP[:, 2] += 0.009 * rauschen(PP + k, 12, seed, 2) * (PP[:, 2] > 0); st = M(PP, normalen(PP, F), uv('stein', PP[:, 0] + k * 0.31, PP[:, 1]), None, None, F); ra = np.linalg.norm(PP[:, :2] - c, axis=1); ra = ra / ra.max(); st.C = np.clip(lin(farben[int(g.integers(len(farben)))]) * g.uniform(0.88, 1.12) * (1.10 - 0.28 * ra[:, None] ** 4), 0, 1); out = out + st
    return out


def scheiben(form, d, z, stoff, c, ab=None, **k):
    """Wandscheibe aus einem shapely-Vieleck (auch mit Loch: wird an x = ab geteilt)."""
    import shapely.geometry as sg; x0, y0, x1, y1 = form.bounds; teile_ = [form] if not (form.interiors if form.geom_type == 'Polygon' else True) else [form.intersection(sg.box(x0 - 1, y0 - 1, ab or 0, y1 + 1)), form.intersection(sg.box(ab or 0, y0 - 1, x1 + 1, y1 + 1))]; out = M()
    for t in teile_:
        for q in getattr(t, 'geoms', [t]):
            if q.area > 1e-4: out = out + platte(np.array(q.exterior.coords)[:-1], d, 0, stoff, c, **k)
    return out.t(0, 0, z)


def oeffnungsform(w, yb, y0, n=20): import shapely.geometry as sg; t = np.linspace(0, np.pi, max(5, je(voll=n, pc=12, q=7))); return sg.Polygon(np.vstack([[[w, yb]], np.stack([np.cos(t) * w, y0 + np.sin(t) * w], 1), [[-w, yb]]]))


def bruchwand(a, seed, oeff=None):
    """Turmwand 2 x 3 m: außen (+Z) Bruchstein bis 0.09, innen verputzt bei -0.20, oben ein Balken."""
    import shapely.geometry as sg; w = sg.box(-1, 0, 1, 2.90); o = oeffnungsform(*oeff) if oeff else None; f = w.difference(o) if o else w; a += bruchfeld(f.buffer(-0.004), seed); a += scheiben(f, 0.02, -0.01, 'putz', '#b8965c'); a += scheiben(f, 0.19, -0.20, 'putz', '#ecdcb8', streu=0, u0=0.1); a += putzflaeche(f, 0.34, '#fbecca', '#d8c294', seed=seed + 5).mat(np.diag([-1, 1, -1.0])).t(0, 0, -0.211)
    if o:   # Laibung aus Keilsteinen
        B, yb, y0 = oeff; n = 11
        for i in range(n): t = np.pi * (i + 0.5) / n; a += brocken((0.055, B * np.pi / n / 2 - 0.004, 0.155), seed + i, 6, 14, 2, 0.05, (0.9, 1.0), 0.02, BRUCH[i % 5]).r(0, 0, np.degrees(t)).t(np.cos(t) * (B + 0.035), y0 + np.sin(t) * (B + 0.035), -0.06)
        m = max(2, int(round((y0 - yb) / 0.30)))
        for s in (-1, 1):
            for i in range(m): h = (y0 - yb) / m; a += brocken((0.055 + 0.02 * (i % 2), h / 2 - 0.006, 0.155), seed + 40 + i + s, 6, 14, 2, 0.05, (0.9, 1.0), 0.02, BRUCH[(i + s) % 5]).t(s * (B + 0.035 + 0.02 * (i % 2)), yb + (i + 0.5) * h, -0.06)
        if yb > 0.1: a += brocken((B + 0.12, 0.05, 0.19), seed + 70, 10, 16, 2, 0.03, (0.92, 1.0), 0.015, BRUCH[2]).t(0, yb - 0.04, -0.04)
    a += quader(2.0, 0.23, 0.36, 'eiche', 0.018, 0, '#ffe2c0', skal=1.0).t(0, 3.0, -0.11)
    if nah():
        for x in (-0.66, 0.0, 0.66): a += quader(0.13, 0.15, 0.14, 'eiche', 0.012, 2, '#e8c094').t(x, 2.99, 0.10)


modell('WallUnevenBrickStraight', 'Turmmauer, Bruchstein', 'Ruinen', ao=0.2, note='Jeder Bruchstein gewölbt, Balken mit Köpfen')(lambda a: bruchwand(a, 1101))
modell('WallUnevenBrickWindowThinRound', 'Turmmauer mit Rundbogenfenster', 'Ruinen', ao=0.2, note='Laibung aus Keilsteinen')(lambda a: bruchwand(a, 1111, (0.32, 1.05, 2.16)))
modell('WallUnevenBrickDoorRound', 'Turmmauer mit Rundbogentür', 'Ruinen', ao=0.2, note='Laibung aus Keilsteinen')(lambda a: bruchwand(a, 1121, (0.66, -0.01, 1.82)))


@modell('DoorFrameRoundBrick', 'Türrahmen aus Sandstein', 'Ruinen', ao=0.2, note='Quader und Keilsteine')
def tuerrahmen(a):
    z, d = -0.06, 0.235; y = 0.05; k = 0
    for s in (-1, 1):
        y = 0.05
        for i, h in enumerate((0.42, 0.20, 0.36, 0.22, 0.40, 0.20, 0.30)): a += brocken((0.105 + 0.012 * (i % 2), h / 2 - 0.006, d - 0.012 * (i % 2)), 1131 + i + 9 * (s > 0), 9, 15, 3, 0.05, (0.88, 1.02), 0.02, BRUCH[(i + (s > 0)) % 5], hell=0.26).t(s * (0.69 - 0.0 * i), y + h / 2, z); y += h
    n = 7
    for i in range(n): t0 = np.pi * (i + 0.5) / n; R = 0.69; a += brocken((0.108, R * np.pi / n / 2 * 0.80 - 0.004, d + 0.02 * (i == 3)), 1151 + i, 10, 15, 3, 0.05, (0.88, 1.02), 0.02, BRUCH[(i * 2) % 5], hell=0.26).r(0, 0, np.degrees(np.arctan2(np.sin(t0) * 0.55, np.cos(t0)))).t(np.cos(t0) * R, y + np.sin(t0) * 0.40, z)
    a += brocken((0.79, 0.028, d + 0.03), 1160, 12, 16, 2, 0.02, (0.94, 1.0), 0.012, BRUCH[1]).t(0, 0.025, z)


@modell('ColumnRoundShort', 'Gedrungene Säule', 'Ruinen', ao=0.2, note='Kanneluren, Wulst und Moos')
def saeule(a):
    c = '#bcb098'; a += brocken((0.25, 0.085, 0.25), 1171, 14, 16, 3, 0.02, (0.92, 1.02), 0.015, c, moos=MOOS, mh=0.8, unten=1.0).t(0, 0.085, 0); n = je(voll=72, pc=36, q=12) / max(S.q, 1e-6); hof = lambda w: 1 - 0.05 * np.abs(np.cos(w * 8)) ** 6 if nah() else 1
    a += dreh(spline([(0.225, 0.17), (0.235, 0.20), (0.225, 0.235), (0.195, 0.25)], 3), n, 'stein', c, hart=60); s = dreh([(0.195, 0.25), (0.185, 0.30), (0.176, 0.60), (0.168, 0.95), (0.160, 1.30), (0.160, 1.40)], n, 'stein', c, hart=180); w = np.arctan2(s.P[:, 2], s.P[:, 0]); f = 1 - 0.055 * np.abs(np.cos(w * 8)) ** 5; s.P[:, 0] *= f; s.P[:, 2] *= f; s.N = normalen(s.P, s.F); s.C = s.C * (1 - 0.22 * np.abs(np.cos(w * 8)) ** 5)[:, None]; a += s
    a += dreh(spline([(0.160, 1.40), (0.185, 1.42), (0.190, 1.45), (0.170, 1.475), (0.185, 1.52), (0.225, 1.60), (0.235, 1.63)], 3), n, 'stein', c, hart=60); a += brocken((0.25, 0.10, 0.25), 1172, 14, 16, 4, 0.02, (0.88, 1.02), 0.015, c, moos=MOOS, mh=0.7).t(0, 1.73, 0); a.wiege(efeu([(0.05, 1.68, 0.24), (0.12, 1.3, 0.18), (0.02, 0.9, 0.19), (0.1, 0.5, 0.19)], 60, 1173, 0.07, 0.06, streu=0.05), (0, 1.7, 0.2), 0.6, 3)

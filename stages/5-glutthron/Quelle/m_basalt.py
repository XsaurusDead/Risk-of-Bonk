"""Basalt und Vulkanglas: Randstücke, Säulenbündel, Deckungen, Wände und Decken der Gänge, Felsen, Zapfen, Schollen."""
from formen import *

G = 'Basalt und Fels'


def glutspalt(r, h, y0=0.0, b=0.5):
    """Leuchtender Kern hinter Säulen: Lava mit Kruste, sieht man nur durch die Spalten."""
    return dreh([(r * 1.04, y0), (r, y0 + h * 0.6), (r * 0.8, y0 + h)], 18, 'lava', None, 0, skal=sk('lava', b)).stoff('lava')


def _rand(seed, tief=3.25):
    """Randstück: Kranz aus Säulen, nach außen zur Lava abgestuft. Ursprung am Boden der Plattform, außen = +z."""
    g = g_(seed); L = []
    for i in range(3): L.append((-0.76 + i * 0.76 + g.uniform(-0.05, 0.05), 0.36 + g.uniform(-0.06, 0.08), 0.45 + g.uniform(-0.03, 0.03), g.uniform(0.05, 0.26) + (0.55 if g.uniform() < 0.10 else 0)))
    for i in range(3): L.append((-0.90 + i * 0.86 + g.uniform(-0.07, 0.07), 1.10 + g.uniform(-0.08, 0.10), 0.46 + g.uniform(-0.05, 0.05), -g.uniform(0.35, 1.15)))
    for i in range(2 + seed % 2): L.append((-0.75 + i * 0.95 + g.uniform(-0.15, 0.15), 1.85 + g.uniform(-0.1, 0.15), 0.42 + g.uniform(-0.05, 0.06), -g.uniform(1.4, 2.4)))
    return [(x, z, r, y + tief, -tief, 'bruch' if y < -0.3 and g.uniform() < 0.5 else 'flach') for x, z, r, y in L]


def _randstueck(a, seed):
    for i, p in enumerate(_rand(seed)): a += saeule(p[3], p[2], 6 if i % 4 else 5, seed * 37 + i, y0=p[4], kopf=p[5], fuss=0.05).t(p[0], 0, p[1])
    if nah():
        g = g_(seed + 9)
        for k in range(3): x, z = g.uniform(-0.7, 0.7), g.uniform(0.7, 1.5); a += steinchen((0.14, 0.09, 0.12), seed * 7 + k).t(x, -0.45 - z * 0.42, z + 0.25)
        f = a.fest; a += risse_auf(f, (0.1, 0.12, 1), [[(g.uniform(-0.8, -0.2), -3.2), (g.uniform(-0.8, 0), -2.4), (g.uniform(-0.5, 0.3), -1.6)], [(g.uniform(0.2, 0.8), -3.2), (g.uniform(0.2, 0.9), -2.5), (g.uniform(0, 0.8), -1.9)]], 0.075, seed)


for k, n in enumerate((3, 8, 13, 21)):
    modell(f'Rand{k + 1}', f'Säulenrand {k + 1}', G, ersetzt='GK_Saum', stufen=1, ao=0.55, boden=False, kit='beide', note='Kranz aus sechskantigen Basaltsäulen, zur Lava hin abgestuft und gebrochen, mit Fugen und abgeplatzten Kanten.')(lambda a, n=n: _randstueck(a, n))


def _buendel(a, seed, R, r, hmax, tief=0.8):
    g = g_(seed)
    for i, (x, z, d) in enumerate(waben(R, r, seed)):
        if g.uniform() < 0.10 * d / R: continue
        h = hmax * (1 - 0.78 * (d / R) ** 1.3) * g.uniform(0.62, 1.0) + 0.5; a += saeule(h + tief, r * g.uniform(0.93, 1.03), 6 if g.uniform() < 0.75 else 5, seed * 53 + i, y0=-tief, kopf=('flach', 'bruch', 'schraeg', 'flach')[int(g.integers(4))], fein=0.6).t(x, 0, z)
    if nah():
        for k in range(7): w = g.uniform(0, TAU); a += steinchen((g.uniform(0.18, 0.42), g.uniform(0.14, 0.3), g.uniform(0.18, 0.4)), seed * 3 + k).t(np.cos(w) * (R + 0.4), 0.02, np.sin(w) * (R + 0.4))


@modell('Buendel1', 'Säulenbündel, hoch', G, ersetzt='Säulenbündel (Code)', stufen=2, ao=0.9, note='Orgelpfeifen aus Basalt im Lavasee, in Trommeln gebrochen, die Köpfe flach, schräg oder ausgebrochen.')
def buendel1(a): _buendel(a, 5, 2.9, 0.62, 10.5)
@modell('Buendel2', 'Säulenbündel, breit', G, ersetzt='Säulenbündel (Code)', stufen=2, ao=0.9, note='Breite Gruppe mit stufigem Abfall.')
def buendel2(a): _buendel(a, 9, 3.5, 0.74, 6.2)
@modell('Buendel3', 'Säulenbündel, klein', G, ersetzt='Säulenbündel (Code)', stufen=2, ao=0.7, note='Kleine Insel aus Säulenstümpfen.')
def buendel3(a): _buendel(a, 14, 2.0, 0.52, 2.9)


def _deckung(a, seed, R, h, r):
    """Deckung im Kampf: hoher Kern, abgestufte Säulen, Glut in den Spalten, eine geschmiedete Klammer mit Goldrand und Glutsteinen."""
    g = g_(seed); W = waben(R * 0.80, r, seed, 0.03)
    for i, (x, z, d) in enumerate(W):
        hh = h * (1.0 - 0.55 * (d / R) ** 1.1) * (1 if i == 0 else g.uniform(0.72, 1.02)); a += saeule(hh, r * 0.965, 6, seed * 71 + i, kopf='flach' if i == 0 or g.uniform() < 0.6 else 'bruch', fuss=0.03).t(x, 0, z)
    a += glutspalt(R * 0.60, h * 0.34)
    y = h * 0.225; ri = max(np.hypot(x, z) for x, z, _ in W) + r * 1.04; H = 0.30
    a += reif(ri, H, 0.045, FE, y, 48)
    n = 8
    for i in range(n):
        w = i * 360 / n + 12; k = dorn(0.46, 0.15, 0.09).r(-168, 0, 0).t(0, y - 0.02, ri + 0.07); a += k.r(0, w, 0) if i % 2 == 0 else M()
        if i % 2: a += (platte(raute2d(0.13, 0.19), 0.035, 0.008, 'eisen', FED, 0.4).stoff('glanz').t(0, y + H / 2, ri + 0.03) + edelglut(0.13, 0.20, 0.05).t(0, y + H / 2, ri + 0.066)).r(0, w, 0)
        if nah(): a += nagelreihe([(s * 0.12, y + H / 2 + q * 0.08, ri + 0.046) for s in (-1, 1) for q in (-1, 1)], 0.016).r(0, w, 0)
    for k in range(je(voll=11, pc=8, q=4)): w = g.uniform(0, TAU); s = g.uniform(0.07, 0.17); a += steinchen((s, s * 0.7, s * 0.9), seed + k).t(np.cos(w) * (R * 0.98), s * 0.42, np.sin(w) * (R * 0.98))


@modell('Deckung1', 'Säulengruppe mit Eisenklammer', G, ersetzt='GK_Deckung', stufen=2, ao=0.6, note='Deckung auf der Plattform (r 1,5, h 3,7): Basaltsäulen mit Glut in den Spalten, gehalten von einem geschmiedeten Reif mit Goldrand und Glutsteinen.')
def deckung1(a): _deckung(a, 4, 1.42, 3.7, 0.46)
@modell('Deckung2', 'Säulengruppe, schlank', G, ersetzt='GK_Kern', stufen=2, ao=0.6, note='Schlankere Deckung (r 1,15, h 3,4).')
def deckung2(a): _deckung(a, 11, 1.10, 3.4, 0.38)


# ---------------------------------------------------------------- Gang: Wände und Decke
def _wand(a, seed, B=1.6, H=5.6, bruch=False):
    """Wandstück 1,6 breit, 5,6 hoch: Säulen im Verband, davor Glutadern. Vorderseite +z bei z = 0, Säulen dahinter."""
    g = g_(seed); r = 0.31; x = -B / 2 + 0.05; i = 0
    while x < B / 2 + 0.02:
        z = -0.30 - g.uniform(0, 0.24) - 0.10 * (i % 2); h = H * g.uniform(0.86, 1.04); rr = r * g.uniform(0.92, 1.12)
        if bruch and i in (1, 2): h = H * g.uniform(0.28, 0.42)
        a += saeule(h, rr, 6, seed * 29 + i, fein=0.8, fuss=0.03).t(x, 0, z)
        if bruch and i in (1, 2): a += saeule(H - h - 0.35, rr * 0.97, 6, seed * 43 + i, y0=h + 0.35, unten=True, fein=0.8).t(x, 0, z - 0.05)
        x += rr * 1.72; i += 1
    if nah():
        for k in range(5): s = g.uniform(0.07, 0.17); a += steinchen((s, s * 0.7, s), seed * 5 + k).t(g.uniform(-B / 2, B / 2), s * 0.4, 0.02 + g.uniform(-0.05, 0.12))
    if bruch: a += (flaeche(lambda u, v: np.stack([(u - 0.5) * 1.1, H * (0.20 + 0.52 * v), -0.62 + 0 * u], -1), 3, 5, 'lava', beid=False, skal=sk('lava', 0.5)).stoff('lava'))


@modell('Wand1', 'Gangwand, Säulen', G, ersetzt='Gangwand (Code)', stufen=1, ao=0.6, wand=False, note='Gangwand aus Basaltsäulen im Verband.')
def wand1(a): _wand(a, 6)
@modell('Wand2', 'Gangwand, gestuft', G, ersetzt='Gangwand (Code)', stufen=1, ao=0.6, note='Gangwand, andere Säulenfolge.')
def wand2(a): _wand(a, 17)
@modell('Wand3', 'Gangwand mit Glutspalt', G, ersetzt='Gangwand (Code)', stufen=1, ao=0.6, note='Gebrochene Säulen geben den Blick auf glühendes Gestein frei.')
def wand3(a): _wand(a, 23, bruch=True)


def _decke(a, seed, n=1.5):
    """Deckenfeld 1,5 × 1,5: hängende Säulenstümpfe, Unterkante y = 0, wächst nach oben."""
    g = g_(seed); r = 0.33; dx, dz = r * 1.74, r * 1.5
    for j in range(3):
        for i in range(3): x, z = (i - 1 + 0.5 * (j % 2) - 0.25) * dx, (j - 1) * dz; h = 0.55 + g.uniform(0, 0.55); a += saeule(0.9 + h, r * 0.99, 6, seed * 61 + j * 5 + i, y0=-h * 0.8, unten=True, fugen=False, fein=0.7).t(x, 0, z)


@modell('Decke1', 'Gangdecke, Säulenköpfe', G, ersetzt='Gangdecke (Code)', stufen=1, ao=0.6, boden=False, note='Decke aus hängenden, gebrochenen Säulen.')
def decke1(a): _decke(a, 3)
@modell('Decke2', 'Gangdecke, tief', G, ersetzt='Gangdecke (Code)', stufen=1, ao=0.6, boden=False, note='Decke, andere Folge.')
def decke2(a): _decke(a, 8)


# ---------------------------------------------------------------- Felsen
def _fels(a, seed, halb, adern=6, ecken=16):
    a += klotz(halb, seed, ecken, BAS[0], BAS[2], fase=0.05, hell=0.55, rau=0.035); g = g_(seed); h = np.asarray(halb)
    for k in range(4 if nah() else 2): w = g.uniform(0, TAU); q = h * g.uniform(0.25, 0.42); a += klotz(q, seed * 9 + k, 9, BAS[k % 4], hell=0.5).t(np.cos(w) * h[0] * 0.95, -h[1] * 0.55, np.sin(w) * h[2] * 0.95)
    if nah():
        f = a.fest; X, Y = h[0] * 0.8, h[1] * 0.8
        for w, sd in ((0.35, 1), (2.45, 2), (4.5, 3)): a += risse_auf(f, (np.cos(w), 0.35, np.sin(w)), [[(-X, Y * g.uniform(-0.5, 0.1)), (-0.3 * X, g.uniform(-0.2, 0.3) * Y), (0.25 * X, g.uniform(-0.4, 0.2) * Y), (X, g.uniform(-0.2, 0.7) * Y)], [(-0.3 * X, 0), (-0.1 * X, 0.95 * Y)]], 0.05 * h.mean() + 0.035, seed * 3 + sd)


for k, (s, h) in enumerate(((31, (1.5, 1.2, 1.3)), (49, (1.1, 1.7, 1.2)), (58, (1.9, 0.9, 1.4)))):
    modell(f'Fels{k + 1}', f'Glutfels {k + 1}', G, ersetzt='Felsbrocken (Code)', stufen=2, ao=0.7, boden=False, note='Gebrochener Basaltfels mit glühenden Adern.')(lambda a, s=s, h=h: _fels(a, s, h))


@modell('Zapfen1', 'Deckenzapfen, gebündelt', G, ersetzt='GK_Zapfen', stufen=2, ao=0.7, boden=False, note='Hängendes Säulenbündel, spitz gebrochen, 6 m lang; ein Glutfaden läuft an der Spitze zusammen und tropft.')
def zapfen1(a):
    g = g_(12)
    for i, (x, z, d) in enumerate(waben(1.15, 0.36, 12)): l = 6.0 * (1 - 0.72 * (d / 1.2) ** 0.8) * g.uniform(0.75, 1.0); a += saeule(l + 1.2, 0.35, 6, 900 + i, y0=-l, unten=True, fein=0.5).t(x, 0, z)
    a += zacke((0, -4.6, 0), (0.05, -6.5, 0.02), 0.30, 6, 5, '#ff7a24', 'lava', 'lava', eben=False)
    if nah(): a.teil(dreh(spline([(0, -0.30), (0.075, -0.20), (0.06, -0.08), (0, 0.10)], 4), 10, 'lava', None, hart=180).stoff('gluehen').f('#ffb040').t(0.05, -6.5, 0.02), (0.05, -6.5, 0.02), Motion('tropfen', bob=5.0, bob_c=3, smin=0.35, smax=1))
@modell('Zapfen2', 'Deckenzapfen, Tropfstein', G, ersetzt='GK_Zapfen', stufen=2, ao=0.7, boden=False, note='Gerippter Tropfstein aus erkalteter Lava, 5 m lang, mit Nebenzapfen.')
def zapfen2(a):
    a += zacke((0, 0.6, 0), (0.1, -5.0, 0.05), 0.85, 7, 3, BAS[0], 'stein', 'atlas', eben=False, flach=0.9, form=1.0)
    for i, (x, z, r, l) in enumerate(((0.85, 0.2, 0.42, 2.6), (-0.7, 0.5, 0.48, 3.1), (0.1, -0.8, 0.40, 2.1), (-0.45, -0.65, 0.28, 1.4), (0.65, 0.8, 0.24, 1.2))): a += zacke((x * 0.8, 0.6, z * 0.8), (x, -l, z), r, 6, 30 + i, BAS[i % 4], 'stein', 'atlas', eben=False, flach=0.95, form=1.0)


@modell('Stalagmit', 'Obsidianstacheln', G, stufen=2, ao=0.45, note='Aufragende Zacken aus Vulkanglas auf einem Basaltfuß, die Bruchkanten spiegeln die Lava.')
def stalagmit(a):
    a += klotz((0.85, 0.24, 0.8), 3, 12, BASD, hell=0.6).t(0, 0.08, 0)
    a += scherben([(0.02, 0.05, 0, 0.34, 2.6, 4, 30), (0.45, 0.02, -0.18, 0.24, 1.65, 14, -20), (-0.42, 0.02, 0.22, 0.26, 1.35, 17, 150), (0.12, 0, 0.50, 0.20, 1.05, 22, 75), (-0.30, 0, -0.42, 0.21, 0.95, 26, 235), (0.62, 0, 0.32, 0.15, 0.72, 30, 25), (-0.70, 0, -0.10, 0.14, 0.62, 34, 185), (0.30, 0, -0.58, 0.13, 0.55, 33, 300)], 7)
    if nah(): a += scherben([(np.cos(k * 1.9) * 0.78, -0.02, np.sin(k * 1.9) * 0.72, 0.06, 0.24, 38, k * 109) for k in range(8)], 21); a += glutader([(np.cos(w) * 0.62, 0.30, np.sin(w) * 0.56) for w in np.linspace(0.3, 2.6, 12)], 0.09, (0, 1, 0), 0.02)


@modell('Splitter', 'Glassplitter am Boden', G, stufen=0, ao=0.25, note='Verstreute Scherben aus Obsidian, dazwischen glimmende Schlacke.')
def splitter(a):
    g = g_(6)
    for k in range(je(voll=20, pc=15, q=8)):
        w, d = g.uniform(0, TAU), g.uniform(0, 0.72) ** 0.8; s = g.uniform(0.05, 0.14); x, z = np.cos(w) * d, np.sin(w) * d; ne = np.radians(g.uniform(62, 84)); ri = g.uniform(0, TAU); l = s * g.uniform(1.6, 2.6)
        a += zacke((x - np.cos(ri) * l / 2, s * 0.32, z - np.sin(ri) * l / 2), (x + np.cos(ri) * l / 2, s * 0.32 + np.cos(ne) * l, z + np.sin(ri) * l / 2), s, 5, 60 + k, OBS)
    for k in range(je(voll=7, pc=5, q=3)): w = k * 2.4; s = g.uniform(0.04, 0.075); a += steinchen((s, s * 0.7, s), 80 + k, '#ffffff', stoff='lava', mat='lava', hell=0).t(np.cos(w) * 0.42, s * 0.5, np.sin(w) * 0.38)


@modell('Scholle', 'Krustenscholle', G, stufen=2, ao=0.35, boden=False, note='Treibende Platte aus Stricklava mit glühendem Saum, dreht und hebt sich träge.')
def scholle(a):
    g = g_(8); n = je(voll=72, pc=30, q=14, qf=8, pcf=8); th = np.linspace(0, TAU, n + 1); rf = lambda t: 1.52 * (1 + 0.10 * np.sin(2 * t + 1) + 0.07 * np.sin(5 * t + 2) + 0.035 * np.sin(11 * t))
    m = je(voll=16, pc=6, q=3, qf=1, pcf=1); rr = np.linspace(0, 1, m + 1); X, T = np.meshgrid(rr, th, indexing='ij'); R = rf(T) * X; x, z = np.cos(T) * R, np.sin(T) * R; q = np.stack([x, 0 * x, z], -1).reshape(-1, 3); w = np.abs(np.sin(6.5 * (R + 0.18 * np.sin(3 * T)) + 0.5 * x)) ** 0.7; h = (0.15 + 0.05 * rauschen(q, 1.7, 3, 3).reshape(x.shape) + (0.045 * w if S.art in ('voll', 'pc') else 0)) * (1 - X ** 8 * 0.95) - 0.02 * X
    q[:, 1] = h.ravel(); F = gitter(m + 1, n + 1); k, _ = feldnetz(q, normalen(q, F), F, 'kruste', sk('kruste', 0.5), np.zeros((len(q), 1))); k = richten(k); k.N = np.where(k.N[:, 1:2] < 0, -k.N, k.N); k = richten(k); k.C = np.clip(lin(BAS[3]) * (0.75 + 0.7 * np.clip(k.P[:, 1:2] / 0.2, 0, 1)), 0, 1)
    P2 = np.stack([np.concatenate([np.cos(th) * rf(th) * s for s in (0.86, 1.10)]), np.concatenate([np.full(n + 1, 0.005), np.full(n + 1, -0.04)]), np.concatenate([np.sin(th) * rf(th) * s for s in (0.86, 1.10)])], 1); U = bahnuv('lava', np.r_[th, th] * 1.6, np.r_[np.zeros(n + 1), np.ones(n + 1)], 0.5); saum = richten(netz(P2, np.tile([0, 1.0, 0], (len(P2), 1)), U, gitter(2, n + 1), None, 'lava')); alles = k + saum
    if nah():
        for i in range(4): w = g.uniform(0, TAU); d = g.uniform(0.3, 1.0); s = g.uniform(0.12, 0.24); alles = alles + steinchen((s, s * 0.6, s * 0.9), 40 + i).t(np.cos(w) * d, 0.15, np.sin(w) * d)
        alles = alles + risse_auf(k, (0, 1, 0.01), [[(0.1 * np.cos(w), 0.1 * np.sin(w)), (0.7 * np.cos(w + 0.35), 0.7 * np.sin(w + 0.35)), (1.45 * np.cos(w), 1.45 * np.sin(w))] for w in (0.4, 2.3, 4.2, 5.3)], 0.10, 5, 0.012)
    a.teil(alles, (0, 0, 0), Motion('starr', spin=1, axis=(0, 1, 0), bob=0.045, bob_c=2))


@modell('Truemmer', 'Geborstene Platten', G, stufen=0, ao=0.3, note='Zerbrochene Bodenplatten und ein Stück goldgefasster Fries.')
def truemmer(a):
    g = g_(4)
    for i, (x, z, s, ro, ne) in enumerate(((-0.45, 0.1, 0.42, 20, 4), (0.32, -0.28, 0.38, 70, -9), (0.05, 0.42, 0.33, 130, 12), (0.62, 0.35, 0.28, 200, 6), (-0.2, -0.5, 0.30, 260, -14), (-0.72, -0.42, 0.22, 10, 9))): h = saeule(0.15 + 0.04 * (i % 3), s, 6, 700 + i, fugen=False); a += h.r(ne, ro, ne * 0.6).t(x, 0.01 + 0.03 * (i % 2), z)
    for k in range(je(voll=16, pc=11, q=5)): w, d = g.uniform(0, TAU), g.uniform(0.3, 0.95); s = g.uniform(0.04, 0.11); a += steinchen((s, s * 0.75, s), 50 + k).t(np.cos(w) * d, s * 0.5, np.sin(w) * d * 0.85)
    f = schiene(0.62, 0.17, 0.12) + goldleiste(0.62, 0.022, 0.018).t(0, 0.082, 0.06) + goldleiste(0.62, 0.022, 0.018).t(0, -0.082, 0.06) + edelglut(0.10, 0.13, 0.03).t(-0.12, 0, 0.066) + nagelreihe([(x, 0, 0.062) for x in (-0.26, 0.05, 0.2)], 0.018)
    a += f.r(-58, 24, 8).t(0.18, 0.27, 0.10)

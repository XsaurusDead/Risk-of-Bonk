"""Vorhänge, Banner, Teppiche. Einfärbbarer Stoff trägt MO_Farbstoff (im Spiel mit den bisherigen Farben eingefärbt)."""
from teile import *
from m_licht import wulst


def saumlinie(P, r, c=KORDEL): return rohr(P, r, 6, 'seil', c, zu=False)


@modell('Vorhang', 'Schwerer Samtvorhang mit Goldstange', 'Stoffe', anzahl=4, boden=False, ao=0.35, note='Beide Hälften wehen leicht, mit Schabracke, Kordeln und Quasten; Stoff einfärbbar')
def vorhang(a):
    S.spar = not voll()
    X, y0, yo = 1.60, 0.03, 4.20; zs = -0.12
    a += rohr([(-1.64, yo, zs), (1.70, yo, zs)], 0.030, 16, 'metall', GOLD, 1.0)
    for s, x in ((-1, -1.64), (1, 1.70)): a += dreh(spline([(0.030, 0), (0.052, 0.010), (0.030, 0.030), (0.062, 0.075), (0.040, 0.115), (0, 0.125)], 4), 20, 'metall', GOLD, 1.0).r(0, 0, -90 * s).t(x - 0.02 * s, yo, zs) if False else kugel(0.062, 18, 'metall', GOLD, 1.0).t(x, yo, zs)
    for x in (-1.45, 0.02, 1.50): a += rohr(bogen([(x, yo, zs), (x, yo - 0.02, zs - 0.10), (x, yo - 0.10, -0.34)], 5), 0.016, 9, 'metall', GOLD, 1.0); a += dreh(spline([(0.045, 0), (0.050, 0.010), (0.020, 0.022)], 3), 16, 'metall', GOLD, 1.0).r(90, 0, 0).t(x, yo - 0.10, -0.355)
    for s in (-1, 1):
        def bahn(u, v):   # oben schmal gerafft über die halbe Breite, bei 38 % Höhe mit Kordel zur Seite gebunden
            y = yo - 0.045 - v * (yo - 0.045 - y0); k = np.exp(-((v - 0.60) / 0.12) ** 2); inn = 0.60 - 0.16 * v ** 2 + 0.40 * k * 1.0 - 0.02; inn = np.clip(0.56 + 0.52 * np.exp(-((v - 0.61) / 0.16) ** 2) + 0.14 * np.clip(v - 0.62, 0, 1) * 0, 0.5, 1.20); x = inn + u * (1.62 - inn); br = (1.62 - inn) / 1.06; n = 7
            z = zs + (0.075 * np.sin(u * n * TAU + 0.8 * np.sin(v * 3)) + 0.022 * np.sin(u * 3 * n * TAU / 2 + 1)) * (0.45 + 0.55 * np.clip(v * 3, 0, 1)) * (1 - 0.45 * k) + 0.06 * k; return np.stack([s * x + 0.03, y, z], -1)
        m = flaeche(bahn, 84, 40, 'samt', dick=0.012, minu=22, minv=9, skal=0.6).stoff('farbe')
        P = bahn(np.zeros(40) + 0.0, np.linspace(0, 1, 40)); m = m + saumlinie(P, 0.013); U = np.linspace(0, 1, 60 if voll() else 20); m = m + saumlinie(bahn(U, 0 * U + 0.985), 0.014) + saumlinie(bahn(U, 0 * U + 0.955), 0.009)
        a.tuch(m, 0.045, 2, (0, 0, 1), oben=yo - 0.05)
        q = bahn(np.linspace(0.0, 1.0, 9), np.zeros(9) + 0.61); xm = q[:, 0].mean(); w_ = np.ptp(q[:, 0]) / 2 + 0.03; a += rohr([(xm + np.cos(t) * w_, 1.66 + 0.05 * np.cos(t * 1) * s * -1, zs + 0.06 + np.sin(t) * 0.115) for t in np.linspace(0, TAU, 25 if voll() else 11)], 0.022, 9, 'seil', KORDEL, geschlossen=True); a += rohr([(xm + s * w_, 1.61, zs + 0.05), (s * 1.665 + 0.03, 1.74, -0.30)], 0.014, 7, 'seil', KORDEL)
        a.teil(quaste(0.26, 0.042) + rohr([(0, 0.07, 0), (0, -0.01, 0)], 0.010, 6, 'seil', KORDEL), (0, 0.07, 0), None) if False else a.teil((quaste(0.26, 0.042) + rohr([(0, 0.08, 0), (0, -0.01, 0)], 0.010, 6, 'seil', KORDEL)).t(xm - s * w_ * 0.5, 1.605, zs + 0.19), (xm - s * w_ * 0.5, 1.64, zs + 0.19), pendelt(5, 3, (0, 0, 1), ph=0.2 * (s + 1)))
        for k in range(9 if voll() else 5): x = 0.62 + k * 0.96 / (8 if voll() else 4); a += rohr([(s * x + 0.03, yo + np.cos(t) * 0.050 - 0.008, zs + np.sin(t) * 0.050) for t in np.linspace(0, TAU, 17 if voll() else 7)], 0.0065, 6, 'metall', GOLD, 1.0, geschlossen=True)
    n = 9   # Schabracke
    def sch(u, v): x = -1.60 + 3.26 * u; t = np.abs(np.sin(u * n * np.pi)); return np.stack([x, yo + 0.135 - v * (0.30 + 0.17 * t), 0.030 + 0.024 * np.sin(u * n * 4 * np.pi) * v], -1)
    m = flaeche(sch, n * 12, 6, 'samt', dick=0.010, minu=n * 3, minv=1, skal=0.6).stoff('farbe'); u = np.linspace(0, 1, n * (12 if voll() else 4) + 1); m = m + saumlinie(sch(u, 0 * u + 1.0), 0.014) + saumlinie(sch(u, 0 * u + 0.86), 0.008)
    m = m + sum((stern(0.060, 0.008).t(-1.60 + 3.26 * (k + 0.5) / n, yo - 0.105, 0.046) for k in range(n)), M()); m = m + (sum((quaste(0.13, 0.022).t(-1.60 + 3.26 * (k + 0.5) / n, yo - 0.33, 0.032) for k in range(n)), M()) if voll() else M())
    a.tuch(m, 0.022, 3, (0, 0, 1), oben=yo + 0.10); a += quader(3.30, 0.045, 0.14, 'nuss', 0.012, 0, tl=0.3).t(0.03, yo + 0.150, -0.030); a += band(3.24, 0.036).t(0.03, yo + 0.150, 0.0412)


# ================================================================ Banner
def bannertuch(w, h, spitz, wappen, z=0.0, fs='farbe'):
    """Bannertuch, Oberkante y = 0. spitz: +1 Mitte lang, −1 Schwalbenschwanz. Rand mit Kordel, Wappen in Gold."""
    ende = (lambda x: h - (0.30 if spitz > 0 else 0.26) * (np.abs(x) / (w / 2) if spitz > 0 else 1 - np.abs(x) / (w / 2)))
    zf = lambda x, v: z + 0.016 * np.sin(x * 11 + v * 5) * (0.25 + v) + 0.010 * np.sin(v * 9)
    fn = lambda u, v: np.stack([(u - 0.5) * w, -v * ende((u - 0.5) * w), zf((u - 0.5) * w, v)], -1); m = flaeche(fn, 22, 44, 'samt', dick=0.010, minu=6, minv=8, skal=0.8).stoff(fs); d = 0.0065
    def linie(x, v): return np.c_[x, -v * ende(x), zf(x, v) + 0]
    k = 24 if voll() else 9; t = np.linspace(0, 1, k); L = lambda q: q * (w / 2)
    for ins, r in ((0.0, 0.0085), (0.045, 0.0048)):
        i = 1 - ins * 2 / w; vv = 1 - ins / h * 1.4; m = m + saumlinie(linie(L(-i) + 0 * t, t * vv), r) + saumlinie(linie(L(i) + 0 * t, t * vv), r); x = np.linspace(L(-i), L(i), k | 1); p = linie(x, 0 * x + vv); m = m + saumlinie(p, r)
    pz = lambda x, y: float(zf(np.array(x), np.array(-y / ende(np.array(x))))) + d; setze = lambda q, x, y: q.t(x, y, pz(x, y)); m = m + wappen(setze, w, h)
    if voll():
        xs = ([0.0] if spitz > 0 else [-w / 2, w / 2]) + ([-w / 2, w / 2] if spitz > 0 else [0.0])
        for x in xs: m = m + quaste(0.13, 0.022).t(x, -float(ende(np.array(x))) + 0.005, pz(x, -float(ende(np.array(x)))) - d)
        for i in range(-3, 4):
            if i % 3: x = i / 3 * w / 2; m = m + quaste(0.08, 0.013).t(x, -float(ende(np.array(x))), pz(x, -float(ende(np.array(x)))) - d)
    return m


def wappen_mond(setze, w, h):
    m = setze(platte(mond2d(0.175), 0.008, 0.002, 'metall', GOLD, 1.0).r(0, 0, -15), -0.035, -h * 0.34) + setze(stern(0.085, 0.007), 0.075, -h * 0.335)
    for x, y, r in ((-0.20, -0.17, 0.034), (0.20, -0.17, 0.034), (0, -0.115, 0.045), (-0.17, -0.58, 0.030), (0.17, -0.58, 0.030), (0, -0.64, 0.052)): m = m + setze(stern(r, 0.006), x, y * h)
    for k in range(-3, 4): m = m + setze(stern(0.020, 0.005, 6) if k % 2 else platte(raute2d(0.013, 0.020), 0.005, 0, 'metall', GOLD, 1.0), k * w * 0.125, -h * 0.505)
    return m


def wappen_stern(setze, w, h):
    m = setze(platte(stern2d(8, 0.075, 0.215, 0.140), 0.008, 0, 'metall', GOLD, 1.0, woelb=0.026), 0, -h * 0.36) + setze(juwel(0.034, 0.052, d=0.012), 0, -h * 0.36).t(0, 0, 0.022)
    q = kreis2d(0.255, 40); z0 = 0.0; m = m + setze(rohr(np.vstack([np.c_[q, 0 * q[:, 0]], [[*q[0], 0]]]), 0.0065, 6, 'metall', GOLD, 1.0, geschlossen=True).t(0, 0, 0.006), 0, -h * 0.36)
    for x, y, r in ((-0.24, -0.10, 0.036), (0.24, -0.10, 0.036), (0, -0.70, 0.046), (-0.13, -0.655, 0.026), (0.13, -0.655, 0.026)): m = m + setze(stern(r, 0.006), x, y * h)
    return m


def stange(a, w, y=0.0, z=0.0):
    a += rohr([(-w / 2 - 0.0, y, z), (w / 2 + 0.0, y, z)], 0.020, 14, 'metall', GOLD, 1.0)
    for s in (-1, 1): a += dreh(spline([(0.020, 0), (0.036, 0.008), (0.018, 0.022), (0.036, 0.048), (0.020, 0.074), (0, 0.088)], 3), 16, 'metall', GOLD, 1.0).r(0, 0, -90 * s).t(s * (w / 2 - 0.004), y, z)


def tuchbanner(a, h, spitz, wappen):
    stange(a, 0.80, -0.02, 0.0); a.tuch(bannertuch(0.76, h - 0.13, spitz, wappen).t(0, -0.005, 0.0), 0.040, 2, (0, 0, 1), oben=-0.02)
    for s in (-1, 1): a += rohr([(s * 0.30 + 0, -0.02 + np.cos(t) * 0.032, np.sin(t) * 0.032) for t in np.linspace(0, TAU, 15 if voll() else 7)], 0.006, 6, 'metall', GOLD, 1.0, geschlossen=True); a += stern(0.034, 0.004).t(s * 0.30, -0.02, 0.034)


@modell('Banner1Cloth', 'Mondbanner', 'Stoffe', anzahl=5, boden=False, wand=True, ao=0.12, note='Weht leicht; Stoff einfärbbar')
def banner1(a): tuchbanner(a, 2.24, -1, wappen_mond)
@modell('Banner2Cloth', 'Sternenbanner', 'Stoffe', anzahl=4, boden=False, wand=True, ao=0.12, note='Weht leicht; Stoff einfärbbar')
def banner2(a): tuchbanner(a, 1.92, 1, wappen_stern)


def galgenbanner(a, h, spitz, wappen):   # Wand bei x = 0, Banner ragt in x hinaus
    a += quader(0.055, 0.98, 0.115, 'nuss', 0.012, 1, tl=0.3, lf=True).t(0.028, 0.27, 0); a += rohr(bogen([(0.05, 0.735, 0), (0.60, 0.765, 0), (1.20, 0.755, 0), (1.56, 0.735, 0)], 5), 1, 0, 'nuss', None, 0.1, quer=recht2d(0.065, 0.075, 0.012, 2) if voll() else recht2d(0.065, 0.075), up=(0, 0, 1), runde=voll())
    a += rohr(bogen([(0.05, -0.02, 0), (0.17, 0.30, 0), (0.42, 0.62, 0), (0.62, 0.745, 0)], 5), 1, 0, 'nuss', None, 0.1, quer=recht2d(0.050, 0.055, 0.010, 2) if voll() else recht2d(0.05, 0.055), up=(0, 0, 1), runde=voll())
    if voll(): a += schnecke(0.095, 1.7, 0.012).t(0.20, 0.585, 0); a += schnecke(0.060, 1.5, 0.009, spiegel=True).t(0.11, 0.42, 0)
    a += dreh(spline([(0.030, 0), (0.055, 0.012), (0.026, 0.034), (0.052, 0.070), (0, 0.130)], 4), 18, 'metall', GOLD, 1.0).r(0, 0, -90).t(1.55, 0.735, 0) if False else kugel(0.050, 18, 'metall', GOLD, 1.0).t(1.565, 0.735, 0)
    for y in (-0.13, 0.66): a += quader(0.068, 0.045, 0.130, 'metall', 0.008, 2, GOLD, g=1.0).t(0.030, y, 0)
    for z in (-1, 1): a += stern(0.040, 0.005).r(0, 0 if z > 0 else 180, 0).t(0.028, 0.27, z * 0.058)
    xm, w = 1.075, 0.72; q = M(); q += rohr([(xm - w / 2 - 0.03, 0.655, 0), (xm + w / 2 + 0.03, 0.655, 0)], 0.017, 12, 'metall', GOLD, 1.0)
    for s in (-1, 1): a += quader(0.052, 0.090, 0.092, 'metall', 0.008, 0, GOLD, g=1.0).t(xm + s * 0.29, 0.755, 0); q += rohr([(xm + s * 0.29, 0.69 + np.cos(t) * 0.042, np.sin(t) * 0.030) for t in np.linspace(0, TAU, 15 if voll() else 7)], 0.0065, 6, 'metall', GOLD, 1.0, geschlossen=True); q += kugel(0.026, 12, 'metall', GOLD, 1.0).t(xm + s * (w / 2 + 0.035), 0.655, 0)
    a += q; t = bannertuch(w, h, spitz, wappen); r = bannertuch(w, h, spitz, wappen).r(0, 180, 0) if voll() else M(); a.tuch(t.t(xm, 0.655, 0.0), 0.060, 2, (0, 0, 1), oben=0.65)
    if voll(): r = r.t(xm, 0.655, 0.0); keep = r.K != MATS.index('farbe'); r.F, r.K = r.F[keep], r.K[keep]; a.tuch(r, 0.060, 2, (0, 0, 1), oben=0.65)


@modell('Banner_1', 'Mondbanner am Wandarm', 'Stoffe', anzahl=1, boden=False, ao=0.25, note='Weht leicht, beidseitig bestickt; Stoff einfärbbar')
def banner3(a): galgenbanner(a, 2.06, -1, wappen_mond)
@modell('Banner_2', 'Sternenbanner am Wandarm', 'Stoffe', anzahl=2, boden=False, ao=0.25, note='Weht leicht, beidseitig bestickt; Stoff einfärbbar')
def banner4(a): galgenbanner(a, 1.75, 1, wappen_stern)


# ================================================================ Teppiche
def flach(m, h): return m.r(-90, 0, 0).t(0, h, 0)


def teppich_muster(w, l, c_rand='#ffffff'):
    """Erhabene Stickerei: Goldlinien, Ranken, Mittelstern; w in x, l in z."""
    m = M(); h = 0.0155; q = lambda ins, b, c='#ffcf60', st='samt', d=0.003: ring_flach(w - 2 * ins, l - 2 * ins, b, h, d, st, c)
    m = m + q(0.09, 0.022) + q(0.30, 0.016) + q(0.345, 0.008)
    # Bordüre: gestickte Sterne und Rauten reihum
    for ax, L in ((0, w), (1, l)):
        n = max(2, int(round((L - 0.4) / 0.30)));
        for s in (-1, 1):
            for i in range(n + 1):
                p = -L / 2 + 0.20 + (L - 0.40) * i / n; x, z = (p, s * (l / 2 - 0.20)) if ax == 0 else (s * (w / 2 - 0.20), p)
                if ax == 1 and i in (0, n): continue
                f = platte(stern2d(8, 0.026, 0.066, 0.044), 0.003, 0, 'samt', '#ffd878', unten=False) if i % 2 == 0 else platte(raute2d(0.026, 0.042), 0.003, 0, 'samt', '#f6ecd6', unten=False); m = m + flach(f, h).t(x, 0, z)
    # Mitte: großer Doppelstern im Rautenfeld
    R = min(w, l) * 0.5 - 0.42; raute = lambda k, st, c, d, h_=0.0: flach(platte(raute2d(R * 0.98 * k, min(l / 2 - 0.42, R * 1.45) * k), 0.003 + d, 0, st, c, unten=False), h + h_)
    m = m + raute(1.0, 'samt', '#ffcf60', 0.0) + raute(0.955, 'samt', '#f3e4c8', 0.0025) + raute(0.90, 'samt', NACHT, 0.0050)
    m = m + flach(platte(stern2d(8, R * 0.30, R * 0.74, R * 0.50), 0.0105, 0, 'samt', '#ffd060', unten=False), h) + flach(platte(stern2d(8, R * 0.22, R * 0.60, R * 0.40), 0.0130, 0, 'samt', '#fff2d0', unten=False), h) + flach(platte(stern2d(8, R * 0.13, R * 0.32, R * 0.22), 0.0155, 0, 'samt', NACHT, unten=False), h)
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * (w / 2 - 0.56), sz * (l / 2 - 0.56); m = m + flach(platte(mond2d(0.13), 0.003, 0, 'samt', '#ffd060', unten=False).r(0, 0, 45 * sx * sz + (0 if sx < 0 else 180)), h).t(x, 0, z) + flach(platte(stern2d(8, 0.03, 0.075, 0.05), 0.0035, 0, 'samt', '#fff2d0', unten=False), h).t(x, 0, z)
    return m


def ring_flach(w, l, b, h, d, st, c):
    m = M()
    for x, z, sx, sz in ((0, -l / 2 + b / 2, w, b), (0, l / 2 - b / 2, w, b), (-w / 2 + b / 2, 0, b, l - 2 * b), (w / 2 - b / 2, 0, b, l - 2 * b)): m = m + quader(sx, d, sz, st, 0, 0 if sx > sz else 2, c, tl=0.6).t(x, h + d / 2, z)
    return m


def fransen(w, z, s, r):
    n = int(w / (0.034 if voll() else 0.16)); m = M()
    for i in range(n): x = -w / 2 + (i + 0.5) * w / n; j = r.uniform(-0.008, 0.008); m = m + (rohr([(x, 0.010, z), (x + j, 0.009, z + s * 0.05), (x + 1.5 * j, 0.005, z + s * 0.10)], lambda t: 0.0055 + 0.003 * t, 5, 'seil', '#fff6dc') if voll() else quader(w / n * 0.72, 0.004, 0.10, 'seil', 0, 2, '#fff6dc').t(x, 0.006, z + s * 0.05))
    return m


def teppich(a, w, l):
    r = np.random.default_rng(2); fn = lambda u, v: np.stack([(u - 0.5) * w, 0.014 + 0 * u, (0.5 - v) * l], -1); a += quader(w, 0.013, l, 'samt', 0.005, 2, tl=0.25).stoff('farbe').t(0, 0.0085, 0); a += teppich_muster(w, l)
    for s in (-1, 1): a += fransen(w - 0.02, s * l / 2, s, r)
    for sx in (-1, 1):
        for sz in (-1, 1): a += quaste(0.12, 0.018).r(90 * sz if False else -90 * sz, 0, 0).t(sx * (w / 2 - 0.01), 0.018, sz * (l / 2 + 0.01)) if voll() else M()


@modell('Teppich_Gross', 'Sternenteppich groß', 'Stoffe', 'Läufer in Laden und Zimmer (bisher flaches Bild)', anzahl=2, ao=0.02, note='3,0 × 6,0 m, echte Fransen und erhabene Stickerei; Grundfarbe einfärbbar')
def tep1(a): teppich(a, 3.0, 6.0)
@modell('Teppich_Kamin', 'Sternenteppich vor dem Kamin', 'Stoffe', 'Teppich vor dem Kamin (bisher flaches Bild)', anzahl=1, ao=0.02, note='3,0 × 2,7 m; Grundfarbe einfärbbar')
def tep2(a): teppich(a, 2.7, 3.0)
@modell('Teppich_Laeufer', 'Sternenläufer', 'Stoffe', 'Teppiche am Portal und am Schreibtisch (bisher flaches Bild)', anzahl=2, ao=0.02, note='2,0 × 3,6 m; Grundfarbe einfärbbar')
def tep3(a): teppich(a, 2.0, 3.6)


@modell('Teppich_Rund', 'Runder Mondteppich', 'Stoffe', None, anzahl=1, ao=0.02, note='Neu: 2,2 m Durchmesser für Leseecken; Grundfarbe einfärbbar')
def tep4(a):
    R = 1.10; a += dreh(spline([(0, 0.002), (R, 0.002), (R + 0.004, 0.008), (R - 0.006, 0.0145), (0, 0.0145)], 2, (1, 2, 3)), 72, 'samt', laengs=False).stoff('farbe'); h = 0.0147
    for r0, r1, c in ((1.02, 1.045, '#ffcf60'), (0.80, 0.815, '#ffcf60'), (0.770, 0.778, '#f6ecd6')): a += dreh([(r1, h), (r1, h + 0.003), (r0, h + 0.003), (r0, h)], 72, 'samt', c, laengs=False)
    for k in range(16): f = platte(stern2d(8, 0.026, 0.066, 0.044), 0.003, 0, 'samt', '#ffd878', unten=False) if k % 2 == 0 else platte(raute2d(0.026, 0.042), 0.003, 0, 'samt', '#f6ecd6', unten=False); a += flach(f, h).t(0, 0, 0.91).r(0, k * 22.5, 0)
    a += flach(platte(kreis2d(0.60, 60), 0.0032, 0, 'samt', '#ffcf60', unten=False), h); a += flach(platte(kreis2d(0.575, 60), 0.0057, 0, 'samt', NACHT, unten=False), h); a += flach(platte(mond2d(0.42), 0.0082, 0, 'samt', '#fff0c8', unten=False).r(0, 0, -25), h).t(-0.04, 0, 0)
    for x, z, s in ((0.16, 0.02, 0.17), (0.30, -0.26, 0.07), (0.10, -0.38, 0.05), (0.33, 0.27, 0.06), (0.07, 0.36, 0.045)): a += flach(platte(stern2d(8, s * 0.40, s, s * 0.66), 0.0084, 0, 'samt', '#ffd060', unten=False), h).t(x, 0, z)
    n = 150 if voll() else 30
    for k in range(n): w = k * TAU / n; a += rohr([(np.cos(w) * R, 0.008, np.sin(w) * R), (np.cos(w + 0.008) * (R + 0.07), 0.005, np.sin(w + 0.008) * (R + 0.07))], 0.0065 if voll() else 0.02, 5, 'seil', '#fff6dc', zu=False)

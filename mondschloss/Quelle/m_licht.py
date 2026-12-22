"""Kamin und Lichter. Kerzenflammen sind eigene bewegte Teile (Art „flackern“), ihre Lichtpunkte stehen in extras.licht."""
from teile import *
from m_moebel import eule, scheit, band_rund


def wulst(r, y, h=0.012, a=0.010, n=28, c=GOLD, g=1.0): return dreh(spline([(r - a, y - h), (r + a, y), (r - a, y + h)], 3), n, 'metall', c, g, hart=180, laengs=False)
def steinblock(sx, sy, sz, c='#f2e8d8', f=0.014): return wackel(quader(sx - 0.004, sy - 0.004, sz, 'stein', f, 0, c, tl=0.12, streu=0.13), 0.0022, 7)


@modell('Kamin', 'Eulenkamin', 'Kamin & Licht', anzahl=2, wand=True, ao=0.45, note='Feuerkammer ist schon eingebaut, Kristall im Schlussstein pulst')
def kamin(a):
    X0, Y0, Y1, Z0, Z1 = 0.895, 0.725, 1.875, -0.355, 0.245; W = 1.50
    # Sockel und Feuerbank aus Quadern
    a += quader(3.24, 0.12, 1.14, 'stein', 0.020, 0, '#e2d6c4', tl=0.16, lf=True).t(0, 0.06, 0.085); a += quader(3.12, 0.055, 1.06, 'stein', 0.018, 0, '#efe4d2', tl=0.16).t(0, 0.147, 0.065)
    for r in range(2):
        n = 5 - r; b = 3.0 / n
        for i in range(n): a += steinblock(b, 0.245, 0.98).t(-1.5 + (i + 0.5) * b, 0.30 + r * 0.247, 0.010)
    a += quader(3.10, 0.062, 1.10, 'stein', 0.018, 0, '#f4ead8', tl=0.12, lf=True).t(0, 0.694, 0.055)
    a += band(1.90, 0.075, 'runen').t(0, 0.425, 0.5025); a += leiste(1.94, 0.012, 0.010).t(0, 0.470, 0.502); a += leiste(1.94, 0.012, 0.010).t(0, 0.380, 0.502)
    # Pfeiler
    for s in (-1, 1):
        for k in range(5): h = (Y1 - Y0) / 5; a += steinblock(0.60, h, 0.93).t(s * (X0 + 0.30), Y0 + (k + 0.5) * h, 0.012)
        q = dreh(spline([(0.150, 0.725), (0.155, 0.755), (0.125, 0.80), (0.140, 0.825), (0.108, 0.86), (0.104, 0.90), (0.100, 1.30), (0.100, 1.62), (0.120, 1.665), (0.105, 1.69), (0.150, 1.78), (0.160, 1.83), (0.160, 1.875)], 5), 40, 'stein', '#fff6e6', 0, mod=(lambda t, y: 1 + 0.085 * np.cos(6 * t + 11 * y) * np.clip((y - 0.90) / 0.05, 0, 1) * np.clip((1.62 - y) / 0.05, 0, 1)) if voll() else None); a += q.t(s * 1.215, 0, 0.545)
        for y, r in ((0.862, 0.112), (1.665, 0.120), (1.80, 0.154)): a += wulst(r, y, 0.013, 0.010, 32).t(s * 1.215, 0, 0.545)
        a += quader(0.36, 0.05, 0.34, 'stein', 0.010, 0, '#f4ead8').t(s * 1.215, 1.90, 0.52); a += eule(0.34, 'metall', GOLD, 1.0, 9000).t(s * 1.215, 1.925, 0.545)
        a += quader(0.32, 0.045, 0.30, 'stein', 0.010, 0, '#f4ead8').t(s * 1.215, 2.29, 0.52)
        for k in (0, 1): a += stern(0.060, 0.010).t(s * 1.215, 0.30 + 0.247 * k, 0.503)
    # Sturz mit Bogenschürze, blauem Fries und Schlussstein
    a += quader(2 * W, 0.44, 0.93, 'stein', 0.012, 0, '#f0e6d4', tl=0.3).t(0, Y1 + 0.215, 0.012)
    a += kurvbrett((-X0 - 0.01, X0 + 0.01), lambda x: 1.700 + 0.165 * np.sqrt(np.clip(1 - (x / (X0 + 0.01)) ** 2, 0, 1)), lambda x: 1.96 + 0 * x, 0.10, 0.018, 'stein', '#fff4e2', nx=44).t(0, 0, 0.47)
    if voll(): x = np.linspace(-X0 + 0.01, X0 - 0.01, 40); a += rohr(np.c_[x, 1.722 + 0.165 * np.sqrt(np.clip(1 - (x / (X0 + 0.01)) ** 2, 0, 1)), 0 * x + 0.522], 0.009, 8, 'metall', GOLD, 1.0)
    a += quader(2.02, 0.200, 0.012, 'email', 0.0, 0, '#ffffff', tl=0.5, u0=0.36).t(0, 2.105, 0.484); a += band(2.02, 0.050).t(0, 2.232, 0.4935); a += band(2.02, 0.050).t(0, 1.985, 0.4935)
    for y in (2.262, 2.202, 2.015, 1.955): a += leiste(2.06, 0.010, 0.012).t(0, y, 0.490)
    for s in (-1, 1):
        for x, r in ((0.30, 0.050), (0.52, 0.074), (0.76, 0.050), (0.93, 0.034)): a += stern(r, 0.010).t(s * x, 2.108, 0.490)
        a += platte(mond2d(0.052), 0.012, 0.003, 'metall', GOLD, 1.0).t(s * 0.645, 2.105, 0.490) if voll() else M()
    ks = np.array([[-0.115, -0.21], [0.115, -0.21], [0.185, 0.22], [-0.185, 0.22]]); a += platte(ks, 0.115, 0.016, 'stein', '#fff6e6').t(0, 2.055, 0.465); a += platte(stern2d(12, 0.085, 0.150, 0.112), 0.010, 0, 'metall', GOLD, 1.0, woelb=0.018, unten=False).t(0, 2.075, 0.580)
    a.teil(juwel(0.050, 0.075, d=0.026).t(0, 2.075, 0.590), (0, 2.075, 0.590), pulst(0.05, 4))
    # Gesims und Sims
    for y, h, b, t0, c in ((2.315, 0.045, 3.06, 0.52, '#efe4d2'), (2.365, 0.055, 3.12, 0.56, '#f6ecdc'), (2.425, 0.065, 3.18, 0.61, '#efe4d2')): d = t0 + 0.49; a += quader(b, h, d, 'stein', 0.016, 0, c, tl=0.16).t(0, y, t0 - d / 2)
    n = 26
    for i in range(n if voll() else 0): a += quader(0.055, 0.032, 0.035, 'stein', 0.006, 0, '#fff8ea').t(-1.48 + 2.96 * i / (n - 1), 2.375, 0.572)
    a += quader(3.25, 0.095, 1.157, 'nuss', 0.022, 0, tl=0.14, lf=True).t(0, 2.5135, 0.0865); a += leiste(3.16, 0.014, 0.012).t(0, 2.480, 0.664)
    # Feuerkammer: Ruß-Ziegel, gusseiserne Platte mit Stern, Feuerböcke
    dunkel = '#5a4640'
    def wand(b, h, nx, ny):
        m = M(); r = np.random.default_rng(3)
        if not voll(): return quader(b, h, 0.02, 'stein', 0, 0, dunkel)
        for j in range(ny):
            for i in range(-1, nx):
                x0, x1 = max(-b / 2, -b / 2 + (i + (0.5 if j % 2 else 0)) * b / nx), min(b / 2, -b / 2 + (i + 1 + (0.5 if j % 2 else 0)) * b / nx)
                if x1 - x0 > 0.02: v = j / ny; m = m + quader(x1 - x0 - 0.008, h / ny - 0.008, 0.03, 'stein', 0.005, 0, '#8a6a5a', tl=1, bs=1, streu=0.12).f(np.full(3, 0.55 + 0.35 * (1 - v)) ** 0.8).t((x0 + x1) / 2, -h / 2 + (j + 0.5) * h / ny, r.uniform(-0.003, 0.003))
        return m + quader(b, h, 0.012, 'erde', 0, 0, '#6a5a58').t(0, 0, -0.006)
    a += wand(2 * X0, Y1 - Y0, 9, 9).t(0, (Y0 + Y1) / 2, Z0 + 0.0)
    for s in (-1, 1): a += wand(0.86, Y1 - Y0, 4, 9).r(0, -90 * s, 0).t(s * (X0 + 0.004), (Y0 + Y1) / 2, 0.05)
    a += quader(2 * X0 + 0.02, 0.02, 0.86, 'erde', 0, 0, '#6a5a58').t(0, Y1 + 0.005, 0.05); a += quader(2 * X0 + 0.02, 0.012, 0.88, 'stein', 0, 0, '#8a766a').t(0, Y0 - 0.002, 0.05)
    P = np.vstack([[[-0.36, -0.30], [0.36, -0.30]], np.c_[0.36 * np.cos(np.linspace(0, np.pi, det(20, 7))), 0.12 + 0.22 * np.sin(np.linspace(0, np.pi, det(20, 7)))]]); a += platte(P, 0.025, 0.006, 'metall', '#5a5660', 0.4).t(0, 1.06, Z0 + 0.012); a += stern(0.17, 0.012, c='#8a7a70').t(0, 1.10, Z0 + 0.036)
    for s in (-1, 1):
        a += dreh(spline([(0.040, 0), (0.046, 0.012), (0.020, 0.03), (0.016, 0.10), (0.024, 0.13), (0.015, 0.16), (0.014, 0.22), (0.030, 0.255), (0.030, 0.275), (0, 0.305)], 4), 18, 'metall', GOLD, 1.0).t(s * 0.50, Y0, 0.235); a += rohr([(s * 0.50, Y0 + 0.055, 0.235), (s * 0.50, Y0 + 0.05, -0.27), (s * 0.50, Y0, -0.29)], 0.014, 8, 'metall', '#6a6672', 0.6)


@modell('Kaminfeuer', 'Kaminfeuer mit Scheiten', 'Kamin & Licht', 'Scheite und Flammen im Kamin (aus Code)', anzahl=2, boden=False, ao=0.2, note='Flammen züngeln, Glut pulst, Funken steigen; gleicher Ursprung wie der Kamin')
def feuer(a):
    y0 = 0.725
    for l, x, y, z, w, s in ((0.95, -0.12, 0.835, -0.13, 14, 1), (0.95, 0.15, 0.835, 0.06, -17, 2), (0.80, 0.02, 0.965, -0.04, 4, 3), (0.62, -0.10, 0.80, 0.14, 24, 4)): a += scheit(l, 0.075, s).r(0, w, 0).t(x, y, z)
    r = np.random.default_rng(6); n = 26 if voll() else 9
    for k in range(n): w = r.uniform(0, TAU); d = r.uniform(0.02, 1); x, z = np.cos(w) * d * 0.46, np.sin(w) * d * 0.17 - 0.02; s = r.uniform(0.026, 0.05); g = r.uniform() < 0.6; a += kristall(s, s * 1.5, 6, 'gluehen' if g else 'atlas', '#ff9a4a' if g else '#4a4040').r(r.uniform(0, 180), r.uniform(0, 180), 0).t(x, y0 + 0.02, z)
    for k in range(4): x, z = (-0.28, -0.05, 0.17, 0.33)[k], (0.03, 0.08, -0.08, 0.05)[k]; a.teil(sum((kristall(0.036, 0.05, 6, 'gluehen', '#ffb060').r(j * 50, j * 80, 0).t(x + 0.05 * np.cos(j * 2.1), y0 + 0.045, z + 0.04 * np.sin(j * 2.1)) for j in range(3)), M()), (x, y0 + 0.03, z), pulst(0.10, 5 + k, ph=k * 0.23))
    def zunge(h, b, ph, st='flamme', c0='#ffe070', c1='#ff5a08'):
        p = [(0, 0, 0), (0.10 * b * np.sin(ph), h * 0.25, 0), (0.55 * b * np.sin(ph + 1), h * 0.55, 0.10 * b), (0.35 * b * np.sin(ph + 2.2), h * 0.8, 0), (0.8 * b * np.sin(ph + 3), h, 0)]
        return rohr(bogen(p, 5), lambda t: b * (0.42 + 1.4 * t) * (1 - t) ** 0.9 * 1.25 + 0.0008, 12, 'metall', '#ffffff', up=(1, 0, 0), zu=False).stoff(st).verlauf(c0, c1).s_(1, 1, 0.75)
    for k, (x, z, h, b) in enumerate(((0, -0.05, 0.62, 0.125), (-0.17, 0.02, 0.46, 0.10), (0.18, -0.02, 0.50, 0.105), (-0.32, -0.05, 0.30, 0.075), (0.33, 0.03, 0.33, 0.080), (0.07, 0.10, 0.34, 0.080), (-0.08, 0.12, 0.27, 0.065))):
        y = y0 + 0.07; a.teil(zunge(h, b, k * 1.9, 'gluehen', '#ff8a20', '#c02000').t(x, y, z - 0.02) + zunge(h * 0.66, b * 0.72, k * 1.9 + 0.5).t(x, y, z + b * 0.45), (x, y, z), flackert(0.15, 13 + (k * 5) % 9, ph=(k * 0.37) % 1, osc=4, osc_c=7 + k % 4, axis=(0, 0, 1)))
    for k in range(9): x, z = r.uniform(-0.32, 0.32), r.uniform(-0.12, 0.10); a.teil(kristall(0.009, 0.022, 6, 'flamme', '#ffd070').t(x, y0 + 0.30, z), (x, y0 + 0.30, z), funkelt(0.75, 4 + k % 4, ph=k / 9))
    a.licht.append((0, 1.15, 0.1))


# ================================================================ Kerzenhalter
@modell('CandleStick', 'Handleuchter', 'Kamin & Licht', anzahl=7, ao=0.12, note='Flamme flackert')
def handleuchter(a):
    a += dreh(spline([(0, 0.002), (0.066, 0.002), (0.082, 0.010), (0.088, 0.022), (0.083, 0.024), (0.070, 0.012), (0.030, 0.010), (0.016, 0.018), (0.012, 0.036), (0.022, 0.050), (0.013, 0.062), (0.012, 0.078), (0.030, 0.090), (0.034, 0.104), (0.030, 0.106), (0.020, 0.096), (0, 0.095)], 4, (1, 3, 12)), 32, 'metall', GOLD, 1.0, laengs=False, hart=50)
    a += wulst(0.0855, 0.0215, 0.003, 0.0035, 32); a += rohr(bogen([(-0.075, 0.018, 0), (-0.115, 0.020, 0), (-0.158, 0.040, 0), (-0.160, 0.082, 0), (-0.128, 0.096, 0), (-0.110, 0.076, 0), (-0.122, 0.062, 0)], 6), lambda t: 0.0065 - 0.0025 * t, 10, 'metall', GOLD, 1.0); a += kugel(0.0075, 10, 'metall', GOLD, 1.0).t(-0.122, 0.062, 0)
    for k in range(8): a += kugel(0.0045, 8, 'metall', GOLD, 1.0).t(0.0725, 0.0145, 0).r(0, k * 45, 0) if voll() else M()
    kerze(a, 0, 0.096, 0, 0.152, 0.018, fl=0.062, seed=1)


@modell('CandleStickTriple_hub', 'Dreiarmiger Leuchter', 'Kamin & Licht', anzahl=5, ao=0.15, note='Flammen flackern, Kristalltropfen pendeln')
def dreileuchter(a):
    a += dreh(spline([(0, 0), (0.070, 0), (0.076, 0.010), (0.062, 0.022), (0.030, 0.030), (0.018, 0.048), (0.027, 0.066), (0.014, 0.085), (0.011, 0.13), (0.020, 0.165), (0.026, 0.185), (0.014, 0.205), (0.010, 0.25), (0.016, 0.285), (0.011, 0.31), (0.018, 0.33), (0.034, 0.342), (0.036, 0.352), (0.018, 0.350), (0, 0.349)], 4, (1, 17)), 28, 'metall', GOLD, 1.0, laengs=False, hart=50).t(0.013, 0, 0.001)
    a += juwel(0.013, 0.021, d=0.010).t(0.013, 0.185, 0.026)
    for k in range(3): a += tatze(0.022, 0.014).r(0, k * 120, 0).t(0.013 + np.sin(k * 2.094) * 0.060, 0, np.cos(k * 2.094) * 0.060) if voll() else M()
    for i, (x, y) in enumerate(((-0.170, 0.345), (0.173, 0.344))):
        s = np.sign(x); ty = y - 0.118; a += rohr(bogen([(0.013, 0.185, 0), (0.013 + s * 0.055, 0.150, 0), (0.013 + s * 0.115, 0.145, 0), (x, 0.180, 0), (x, ty - 0.008, 0)], 6), lambda t: 0.0075 - 0.002 * t, 10, 'metall', GOLD, 1.0)
        if voll(): a += schnecke(0.024, 1.4, 0.0042, spiegel=s > 0).t(s * 0.075 + 0.013, 0.178, 0)
        a += dreh(spline([(0.006, ty - 0.012), (0.012, ty - 0.004), (0.034, ty + 0.004), (0.037, ty + 0.012), (0.034, ty + 0.013), (0.018, ty + 0.006), (0, ty + 0.005)], 4, (3,)), 24, 'metall', GOLD, 1.0, laengs=False).t(x, 0, 0); q = kristall(0.008, 0.034, 6).t(x, ty - 0.034, 0); a.teil(q, (x, ty - 0.012, 0), pendelt(9, 6, (0, 0, 1), ph=i * 0.4)); kerze(a, x, ty + 0.006, 0, 0.100, 0.0145, fl=0.055, seed=i + 2)
    kerze(a, 0.013, 0.350, 0.001, 0.105, 0.016, fl=0.060, seed=5)


@modell('CandleStickStand', 'Kronenleuchter zum Stellen', 'Kamin & Licht', anzahl=3, ao=0.3, note='Acht flackernde Kerzen, Kristalle drehen sich')
def standkrone(a):
    a += dreh(spline([(0.028, 0.10), (0.048, 0.125), (0.022, 0.16), (0.016, 0.22), (0.030, 0.30), (0.016, 0.36), (0.013, 0.60), (0.026, 0.655), (0.013, 0.71), (0.013, 0.98), (0.030, 1.03), (0.020, 1.06), (0.026, 1.12), (0.020, 1.22), (0, 1.235)], 5), 24, 'metall', GOLD, 1.0, mod=(lambda t, y: 1 + 0.10 * np.cos(4 * t + 30 * y) * (((y > 0.38) & (y < 0.62)) | ((y > 0.73) & (y < 0.96)))) if voll() else None); a += juwel(0.028, 0.050, d=0.016).t(0, 0.655, 0.018)
    for k in range(4):
        m = rohr(bogen([(0.02, 0.14, 0), (0.10, 0.19, 0), (0.20, 0.13, 0), (0.27, 0.03, 0), (0.335, 0.018, 0), (0.345, 0.055, 0), (0.315, 0.066, 0)], 6), lambda t: 0.017 - 0.008 * t, 12, 'metall', GOLD, 1.0) + kugel(0.012, 10, 'metall', GOLD, 1.0).t(0.313, 0.064, 0) + kugel(0.013, 10, 'metall', GOLD, 1.0).t(0.30, 0.012, 0)
        if voll(): m = m + rohr(bogen([(0.02, 0.30, 0), (0.09, 0.31, 0), (0.11, 0.25, 0), (0.07, 0.225, 0), (0.055, 0.25, 0)], 6), lambda t: 0.009 - 0.004 * t, 8, 'metall', GOLD, 1.0)
        a += m.r(0, k * 90 + 45, 0); a += rohr(bogen([(0.02, 1.02, 0), (0.10, 0.98, 0), (0.20, 1.02, 0), (0.29, 1.075, 0)], 6), lambda t: 0.011 - 0.003 * t, 10, 'metall', GOLD, 1.0).r(0, k * 90, 0)
    a += band_rund(0.300, 1.085, 0.050); a += dreh(spline([(0.292, 1.052), (0.310, 1.058), (0.292, 1.064)], 2), 48, 'metall', GOLD, 1.0, hart=180, laengs=False); a += dreh(spline([(0.292, 1.106), (0.310, 1.112), (0.292, 1.118)], 2), 48, 'metall', GOLD, 1.0, hart=180, laengs=False)
    for k in range(8):
        w = k * TAU / 8 + 0.2; x, z = np.cos(w) * 0.30, np.sin(w) * 0.30; y = 1.116; a += dreh(spline([(0.008, y - 0.008), (0.014, y), (0.034, y + 0.010), (0.037, y + 0.020), (0.032, y + 0.019), (0.016, y + 0.012), (0, y + 0.012)], 3, (3,)), 20, 'metall', GOLD, 1.0, laengs=False).t(x, 0, z); kerze(a, x, y + 0.012, z, 0.115 + 0.022 * ((k * 3) % 4) / 3, 0.016, fl=0.058, seed=k)
        a.teil(kristall(0.013, 0.062, 6).t(x, 1.012, z) + (rohr([(x, 1.055, z), (x, 1.040, z)], 0.002, 5, 'metall', GOLD, 1.0) if voll() else M()), (x, 1.012, z), dreht(2 + k % 3, ph=k / 8))


@modell('MD_CandelabrumTall', 'Hoher Kandelaber', 'Kamin & Licht', anzahl=6, ao=0.3, note='Fünf flackernde Kerzen, Kristalltropfen pendeln')
def kandelaber(a):
    a += dreh(spline([(0, 0), (0.185, 0), (0.200, 0.020), (0.190, 0.045), (0.140, 0.060), (0.125, 0.095), (0.070, 0.125), (0.042, 0.17), (0.060, 0.215), (0.036, 0.255), (0.028, 0.40), (0.026, 0.70), (0.050, 0.755), (0.050, 0.785), (0.026, 0.84), (0.024, 1.20), (0.040, 1.25), (0.062, 1.30), (0.040, 1.35), (0.026, 1.42), (0.036, 1.50), (0.022, 1.56), (0.026, 1.64), (0.060, 1.665), (0.064, 1.682), (0.030, 1.678), (0, 1.677)], 5, (1, 23)), 32, 'metall', GOLD, 1.0, hart=45, laengs=False, mod=(lambda t, y: 1 + 0.10 * np.cos(5 * t + 24 * y) * (((y > 0.30) & (y < 0.70)) | ((y > 0.87) & (y < 1.18)))) if voll() else None)
    a += dreh([(0.0515, 0.757), (0.0525, 0.783)], 32, 'gold', None, 0.3, band=1, laengs=False); a += wulst(0.1965, 0.030, 0.008, 0.007, 40)
    for k in range(3): a += tatze(0.04, 0.034).r(0, k * 120, 0).t(np.sin(k * 2.094) * 0.175, 0, np.cos(k * 2.094) * 0.175)
    for k in range(4): a += juwel(0.022, 0.034, d=0.012).t(0, 1.30, 0.056).r(0, k * 90 + 45, 0)
    for k in range(4):
        w = k * 90; m = rohr(bogen([(0.03, 1.36, 0), (0.12, 1.27, 0), (0.24, 1.27, 0), (0.31, 1.35, 0), (0.31, 1.50, 0)], 7), lambda t: 0.015 - 0.005 * t, 12, 'metall', GOLD, 1.0) + dreh(spline([(0.010, 1.495), (0.022, 1.508), (0.056, 1.522), (0.060, 1.538), (0.054, 1.538), (0.026, 1.528), (0, 1.527)], 4, (3,)), 24, 'metall', GOLD, 1.0, laengs=False).t(0.31, 0, 0)
        if voll(): m = m + schnecke(0.045, 1.5, 0.008, spiegel=True).t(0.13, 1.345, 0) + stern(0.022, 0.003).r(0, 90, 0).t(0.0525, 0.63, 0) * 0 if False else m + schnecke(0.045, 1.5, 0.008, spiegel=True).t(0.13, 1.345, 0)
        a += m.r(0, w, 0); x, z = np.cos(np.radians(w)) * 0.31, -np.sin(np.radians(w)) * 0.31; kerze(a, x, 1.528, z, 0.145, 0.023, fl=0.075, seed=k + 1); a.teil(kristall(0.015, 0.070, 6).t(x * 0.78, 1.205, z * 0.78) + rohr([(x * 0.78, 1.272, z * 0.78), (x * 0.78, 1.235, z * 0.78)], 0.0022, 5, 'metall', GOLD, 1.0), (x * 0.78, 1.272, z * 0.78), pendelt(8, 5, (0.4, 0, 1), ph=k * 0.23))
    kerze(a, 0, 1.678, 0, 0.142, 0.025, fl=0.080, seed=7)


def kettenglied(l=0.05, b=0.024, d=0.0045, c=GOLD, g=1.0):
    t = np.linspace(0, TAU, det(16, 6) + 1); return rohr(np.c_[np.cos(t) * b / 2, np.sin(t) * l / 2, 0 * t], d, 7, 'metall', c, g, geschlossen=True)
def kette(p0, p1, l=0.050, **k):
    """Echte Kettenglieder zwischen zwei Punkten (leichte Fassung: dünner Stab)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); d = p1 - p0; L = np.linalg.norm(d)
    if not voll(): return rohr([p0, p1], 0.007, 4, 'metall', k.get('c', GOLD), 0.6, zu=False)
    n = max(1, round(L / (l * 0.80))); y = -d / L; x = np.cross(y, [0, 0, 1.0]); x = x / np.linalg.norm(x) if np.linalg.norm(x) > 1e-3 else np.array([1.0, 0, 0]); z = np.cross(x, y); A = np.stack([x, y, z], 1); q = kettenglied(l, **k)
    return sum(((q if i % 2 else q.r(0, 90, 0)).mat(A).t(*(p0 + d * (i + 0.5) / n)) for i in range(n)), M())


@modell('Chandelier_hub', 'Kristall-Kronleuchter', 'Kamin & Licht', anzahl=3, boden=False, ao=0.3, note='Sechs flackernde Kerzen, große Kristalle drehen sich, Tropfen pendeln')
def kronleuchter(a):
    a += dreh(spline([(0, -0.075), (0.020, -0.070), (0.040, -0.045), (0.085, -0.022), (0.090, 0.0), (0, 0.0)], 4, (4,)), 28, 'metall', GOLD, 1.0, laengs=False); a += kette((0, -0.07, 0), (0, -0.46, 0), 0.055, d=0.006, b=0.030)
    a += dreh(spline([(0, -0.62), (0.018, -0.60), (0.040, -0.575), (0.020, -0.55), (0.055, -0.515), (0.040, -0.48), (0.010, -0.455), (0, -0.45)], 4), 28, 'metall', GOLD, 1.0, laengs=False)
    y = -1.13; a += band_rund(0.555, y, 0.075, n=64); a += dreh([(0.548, y - 0.030), (0.548, y + 0.030)], 64, 'nuss', None, hohl=True, laengs=False)
    for dy in (-0.042, 0.042): a += dreh(spline([(0.540, y + dy - 0.010), (0.570, y + dy), (0.540, y + dy + 0.010)], 3), 64, 'metall', GOLD, 1.0, hart=180, laengs=False); a += dreh([(0.542, y + dy - 0.009), (0.542, y + dy + 0.009)], 64, 'metall', GOLD, 1.0, hohl=True, laengs=False)
    for k in range(6):
        w = k * 60; r = np.radians(w); x, z = np.cos(r), -np.sin(r)
        a += kette((0.045 * x, -0.53, 0.045 * z), (0.548 * x, y + 0.045, 0.548 * z), 0.050)
        a += rohr(bogen([(0.02, -1.28, 0), (0.18, -1.25, 0), (0.36, -1.19, 0), (0.545, -1.135, 0)], 5), 0.011, 9, 'metall', GOLD, 1.0).r(0, w, 0)
        if voll(): a += schnecke(0.055, 1.4, 0.008).r(0, 0, 40).t(0.33, -1.115, 0).r(0, w, 0)
        c = dreh(spline([(0.010, -1.085), (0.024, -1.070), (0.052, -1.058), (0.056, -1.044), (0.050, -1.045), (0.024, -1.054), (0, -1.055)], 4, (3,)), 24, 'metall', GOLD, 1.0, laengs=False) + rohr([(0, -1.12, 0), (0, -1.08, 0)], 0.012, 10, 'metall', GOLD, 1.0); a += c.t(0.553 * x, 0, 0.553 * z)
        kerze(a, 0.553 * x, -1.054, 0.553 * z, 0.125, 0.019, fl=0.066, seed=k); q = kristall(0.024, 0.115, 6).t(0.555 * x, -1.245, 0.555 * z) + (rohr([(0.555 * x, -1.172, 0.555 * z), (0.555 * x, -1.195, 0.555 * z)], 0.0025, 5, 'metall', GOLD, 1.0) if voll() else M()); a.teil(q, (0.555 * x, -1.172, 0.555 * z), pendelt(7, 5, (z, 0, -x), ph=k / 6))
        w2 = np.radians(w + 30); a += stern(0.030, 0.006).t(0, y, 0.560).r(0, w + 30 + 90, 0); a += girlande((0.560 * x, y - 0.05, 0.560 * z), (0.560 * np.cos(r + 1.047), y - 0.05, -0.560 * np.sin(r + 1.047)), 0.055, 0.0035, 'metall', GOLD) if voll() else M()
    a += kugel(0.030, 16, 'metall', GOLD, 1.0).t(0, -1.285, 0); a.teil(kristall(0.062, 0.24, 8, 'aqua', '#8ff6ff', 0.30).t(0, -0.86, 0), (0, -0.86, 0), dreht(2, bob=0.02, bob_c=3)); a.teil(kristall(0.026, 0.10, 6, 'lila', '#e8a8ff').t(0, -1.368, 0), (0, -1.32, 0), dreht(-3))
    a += rohr([(0, -0.61, 0), (0, -0.735, 0)], 0.003, 6, 'metall', GOLD, 1.0) if voll() else M()


@modell('Laterne', 'Sternenlaterne an der Kette', 'Kamin & Licht', '16 Laternen unter der Empore (aus Code)', anzahl=16, boden=False, ao=0.15, note='Schaukelt sanft; Ursprung wie im Code (Aufhängung 0,663 m darüber)')
def laterne(a):
    mo = lambda: pendelt(2.6, 3, (0.35, 0, 1)); m = M(); H = 0.663; S.spar = True
    m += dreh(spline([(0, 0.318), (0.022, 0.318), (0.034, 0.300), (0.060, 0.275), (0.130, 0.225), (0.190, 0.182), (0.196, 0.168), (0.180, 0.160), (0, 0.160)][::-1], 4, (1, 6)), 6 if False else 24, 'metall', GOLD, 1.0, laengs=False, mod=lambda t, y: 1 / np.cos((t + np.pi / 6) % (np.pi / 3) - np.pi / 6) * 0.93)
    m += dreh(spline([(0, -0.345), (0.012, -0.330), (0.022, -0.310), (0.050, -0.300), (0.172, -0.298), (0.182, -0.285), (0.176, -0.262), (0, -0.262)], 4, (4, 6)), 24, 'metall', GOLD, 1.0, laengs=False, mod=lambda t, y: 1 / np.cos((t + np.pi / 6) % (np.pi / 3) - np.pi / 6) * 0.93)
    for k in range(6):
        w = np.radians(k * 60 + 30); x, z = np.cos(w) * 0.158, np.sin(w) * 0.158; m += rohr([(x, -0.268, z), (x, 0.165, z)], 0.0085, 7, 'metall', GOLD, 1.0, zu=False)
        if voll():
            q = kreis2d(0.044, 22); m += rohr(np.c_[q[:, 0], q[:, 1], 0 * q[:, 0]], 0.0035, 6, 'metall', GOLD, 1.0, geschlossen=True).t(0, 0.095, 0.137).r(0, k * 60, 0) if False else (rohr(np.vstack([np.c_[q, 0 * q[:, 0]], [[*q[0], 0]]]), 0.0036, 6, 'metall', GOLD, 1.0, geschlossen=True) + stern(0.043, 0.004, 6)).t(0, 0.098, 0.137).r(0, k * 60 + 30, 0)
            m += rohr([(-0.078, 0.048, 0.137), (0.078, 0.048, 0.137)], 0.0036, 6, 'metall', GOLD, 1.0, zu=False).r(0, k * 60 + 30, 0)
        m += kugel(0.013, 8, 'metall', GOLD, 1.0).t(np.cos(w) * 0.185, -0.280, np.sin(w) * 0.185) if voll() else M()
    m += rohr([(np.cos(t) * 0.026, 0.340 + np.sin(t) * 0.026, 0) for t in np.linspace(0, TAU, det(16, 6) + 1)], 0.006, 7, 'metall', GOLD, 1.0, geschlossen=True); m += kette((0, 0.362, 0), (0, H, 0), 0.055, d=0.0055, b=0.028)
    b = Asset('x', '', ''); kerze(b, 0, -0.262, 0, 0.118, 0.030, fl=0.085, seed=3); m += b.fest; a.teil(m, (0, H, 0), mo()); a.teil(b.teile[0]['m'], (0, H, 0), mo()); a.licht = b.licht


@modell('Lichterkranz', 'Schwebender Lichterkranz', 'Kamin & Licht', 'Doppelring mit Kristallen über dem Globus (aus Code)', boden=False, ao=0.4, note='18 Kristalle drehen sich, zwölf Kerzen flackern; das Spiel dreht den ganzen Kranz')
def kranz(a):
    for r, h, n in ((3.1, 0.115, 120), (2.2, 0.085, 90)):
        a += band_rund(r + 0.045, 0, h, n=n); a += dreh([(r - 0.045, -h / 2), (r - 0.045, h / 2)], n, 'gold', None, 0.3, band=1, hohl=True, laengs=False)
        for y in (-h / 2, h / 2): a += dreh([(r - 0.055, y - 0.012), (r + 0.055, y - 0.012), (r + 0.062, y), (r + 0.055, y + 0.012), (r - 0.055, y + 0.012)], n, 'metall', GOLD, 1.0, laengs=False, hart=50); a += dreh([(r - 0.055, y - 0.012), (r - 0.062, y), (r - 0.055, y + 0.012)], n, 'metall', GOLD, 1.0, hohl=True, laengs=False)
    for k in range(12):
        w = k * TAU / 12; x, z = np.cos(w) * 3.1, np.sin(w) * 3.1; a += stern(0.095, 0.014).t(0, 0, 3.146).r(0, 90 - np.degrees(w) + 15, 0); a += rohr([(x, -0.06, z), (x, -0.12, z)], 0.006, 7, 'metall', GOLD, 1.0); a.teil(dreh(spline([(0.030, -0.145), (0.052, -0.160), (0.026, -0.120), (0.010, -0.112)][::-1], 3), 14, 'metall', GOLD, 1.0).t(x, 0, z) + kristall(0.085, 0.36, 8, 'aqua', '#a8f4ff', 0.32).t(x, -0.325, z), (x, -0.12, z), dreht(1 + k % 3 if k % 2 else -1 - k % 3))
        w = (k + 0.5) * TAU / 12; x, z = np.cos(w) * 3.1, np.sin(w) * 3.1; a += dreh(spline([(0.014, 0.055), (0.030, 0.075), (0.080, 0.090), (0.086, 0.112), (0.078, 0.112), (0.035, 0.098), (0, 0.098)], 4, (3,)), 22, 'metall', GOLD, 1.0, laengs=False).t(x, 0, z); kerze(a, x, 0.098, z, 0.19 + 0.05 * (k % 3), 0.040, fl=0.13, seed=k)
    for k in range(6):
        w = (k + 0.5) * TAU / 6; x, z = np.cos(w) * 2.2, np.sin(w) * 2.2; a += dreh(spline([(0.012, 0.045), (0.045, 0.065), (0.052, 0.085), (0, 0.085)], 3), 16, 'metall', GOLD, 1.0).t(x, 0, z); a.teil(kristall(0.062, 0.24, 8, 'lila', '#eab8ff', 0.35).t(x, 0.215, z), (x, 0.215, z), dreht(2, bob=0.02, bob_c=3, ph=k / 6))
        for s in (-1, 1): v = (k + 0.5 + 0.5 * s) * TAU / 6; a += kette((x, 0, z), (np.cos(v) * 3.05, 0, np.sin(v) * 3.05), 0.11, b=0.055, d=0.010)
    H = 9.45   # vier Ketten zur Kuppelspitze
    for k in range(4):
        w = k * TAU / 4; p0, p1 = np.array([np.cos(w) * 3.1, 0.06, np.sin(w) * 3.1]), np.array([0, H, 0]); a += rohr([p0, p1], 0.013, 7, 'metall', GOLD, 1.0, zu=False)
        for j in range(1, 13 if voll() else 4): q = p0 + (p1 - p0) * j / (13 if voll() else 4); a += kugel(0.040, 12, 'metall', GOLD, 1.0).t(*q)


@modell('Kerzenstumpf', 'Kerzenstumpf', 'Kamin & Licht', 'Wachsstümpfe auf Tischen (aus Code)', anzahl=2, ao=0.08, note='Flamme flackert, Wachs ist heruntergelaufen')
def stumpf(a):
    a += dreh(spline([(0, 0), (0.046, 0), (0.052, 0.004), (0.044, 0.010), (0.030, 0.014)], 3, (1,)), 26, 'papier', '#f6ead0', mod=(lambda t, y: 1 + 0.10 * np.sin(5 * t) + 0.06 * np.sin(8 * t + 1)) if voll() else None); kerze(a, 0, 0.003, 0, 0.085, 0.030, fl=0.070, seed=4)

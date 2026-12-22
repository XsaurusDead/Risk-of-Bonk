"""Sternwarte und Globus: Gestell, Fernrohr, Luftschiffe, Globusdrachen, kleiner Mond."""
from teile import *
from m_licht import wulst, kette
from m_moebel import band_rund
from asset import Motion

NEIG = np.degrees(0.41)   # Achsneigung der Weltkugel im Spiel


def flachring(R, b, d, c=GOLD, n=96, a0=0, a1=360, leicht=40):
    """Aufrechter Reif in xy: b = Tiefe in z, d = Dicke radial."""
    k = n if voll() else leicht; t = np.radians(np.linspace(a0, a1, k + 1)); zu = abs(a1 - a0) >= 360; q = recht2d(d, b, min(b, d) * 0.22, 2) if voll() else recht2d(d, b)
    return rohr(np.c_[np.cos(t) * R, np.sin(t) * R, 0 * t], 1, 0, 'metall', c, 1.0, quer=q, up=(0, 0, 1), geschlossen=zu, runde=voll())


def gestell(a):
    # Fuß mit Voluten und Kristallen
    a += dreh(spline([(0, -1.488), (0.52, -1.488), (0.545, -1.470), (0.500, -1.435), (0.360, -1.420), (0.300, -1.404)], 4, (1,)), 56, 'nuss', None, 0.12, laengs=False) if False else M()
    a += dreh(spline([(0, -1.490), (0.560, -1.490), (0.585, -1.476), (0.560, -1.458), (0.470, -1.452), (0.440, -1.440), (0, -1.436)], 4, (1,)), 64, 'metall', GOLD, 1.0, laengs=False); a += band_rund(0.566, -1.474, 0.022, n=64) if False else M()
    for k in range(4):
        m = rohr(bogen([(0.52, -1.445, 0), (0.40, -1.425, 0), (0.22, -1.470 + 0.045, 0)], 5), lambda t: 0.030, 10, 'metall', GOLD, 1.0); a += m.r(0, k * 90 + 45, 0); a += juwel(0.045, 0.045, 'aqua', '#8ff6ff', 0.030).r(-90, 0, 0).t(0.40, -1.418, 0).r(0, k * 90, 0); a += stern(0.055, 0.008).r(-90, 0, 0).t(0.485, -1.450, 0).r(0, k * 90 + 45, 0) if voll() else M()
    # Meridianring mit Gradstrichen, unten im Fuß verankert
    R = 1.500; a += flachring(R, 0.085, 0.052, GOLD, 128, leicht=56)
    for z in (-1, 1): a += flachring(R, 0.010, 0.066, GOLD2, 128, leicht=40).t(0, 0, z * 0.047) if voll() else M()
    if voll():
        for k in range(72):
            if k % 18 == 9 and False: continue
            l = 0.030 if k % 6 == 0 else 0.016
            for z in (-1, 1): a += quader(l, 0.0055, 0.004, 'metall', 0, 0, '#5a3a18', g=0.6).t(R, 0, z * 0.0438).r(0, 0, k * 5)
        for k in range(12):
            for z in (-1, 1): a += (stern(0.026, 0.004) if k % 3 else juwel(0.017, 0.022, 'aqua', '#8ff6ff', 0.012)).r(0, 0 if z > 0 else 180, 0).t(0, 0, z * 0.053).t(R, 0, 0).r(0, 0, k * 30 + 15)
    # Kronstern oben auf dem Ring
    a += dreh(spline([(0.050, 1.518), (0.062, 1.532), (0.030, 1.552), (0.040, 1.570), (0.016, 1.585), (0, 1.586)], 3), 20, 'metall', GOLD, 1.0); m = platte(stern2d(8, 0.030, 0.092, 0.058), 0.018, 0.003, 'metall', GOLD, 1.0).t(0, 0, -0.009) + platte(stern2d(8, 0.030, 0.092, 0.058), 0.018, 0.003, 'metall', GOLD, 1.0).t(0, 0, -0.009).r(0, 90, 0); a.teil(m.t(0, 1.66, 0), (0, 1.66, 0), dreht(1))
    # Achslager an den Polen (Kugelachse um 0,41 rad geneigt)
    for s in (-1, 1):
        q = dreh(spline([(0.030, 1.285), (0.075, 1.300), (0.080, 1.325), (0.040, 1.345), (0.032, 1.380), (0.032, 1.470)], 3), 24, 'metall', GOLD, 1.0) + dreh(spline([(0.075, 1.440), (0.085, 1.462), (0.075, 1.478)], 3), 24, 'metall', KUPFER, 1.0, hart=180) + (dreh(spline([(0.045, 1.524), (0.052, 1.540), (0.020, 1.556), (0.030, 1.575), (0, 1.596)], 3), 20, 'metall', GOLD, 1.0)); a += (q if s > 0 else q.r(0, 0, 180)).r(0, 0, NEIG)
    # Sockelstütze zwischen Fuß und Ring
    for s in (-1, 1): a += rohr(bogen([(s * 0.46, -1.445, 0), (s * 0.62, -1.40, 0), (s * 0.66, -1.345, 0)], 5), lambda t: 0.034 - 0.010 * t, 12, 'metall', GOLD, 1.0); a += schnecke(0.085, 1.5, 0.012, spiegel=s > 0).t(s * 0.36, -1.375, 0) if voll() else M()


@modell('Globusgestell', 'Goldgestell der Weltkugel', 'Sternwarte', 'Globus (nur das Gestell, die Weltkugel mit Karte bleibt)', boden=False, ao=0.35, kit='beide', note='Meridianring mit Gradstrichen; Kronstern dreht sich')
def globusgestell(a): gestell(a)


@modell('Himmelsglobus', 'Himmelsglobus (Schaustück)', 'Sternwarte', None, anzahl=0, boden=False, ao=0.35, kit='einzeln', note='Gestell mit eigener Sternenkugel, dreht sich um die geneigte Achse')
def himmelsglobus(a):
    gestell(a); m = kugel(1.28, 56 if voll() else 60, 'email', '#ffffff', 0.35, skal=0.35); g = np.random.default_rng(12); ax = (-np.sin(0.41), np.cos(0.41), 0)
    for k in range(90 if voll() else 26): u = 1 - 2 * (k + 0.5) / (90 if voll() else 26); w = k * 2.39996; d = np.array([np.sqrt(1 - u * u) * np.cos(w), u, np.sqrt(1 - u * u) * np.sin(w)]); m = m + stern(g.uniform(0.022, 0.062), 0.004, 8).r(np.degrees(-np.arcsin(d[1])), np.degrees(np.arctan2(d[0], d[2])), 0).t(*(d * 1.279))
    a.teil(m.r(0, 0, NEIG), (0, 0, 0), dreht(1, ax))


# ================================================================ Fernrohr
@modell('Fernrohr', 'Mondfernrohr', 'Sternwarte', 'Fernrohr der Sternwarte (aus Code)', ao=0.25, note='Auf den Mond gerichtet, führt langsam nach; Zahnräder drehen sich')
def fernrohr(a):
    K = np.array([0, 1.35, 0]); d = np.array([-0.2, 0.86, -0.46]); d /= np.linalg.norm(d)
    # Dreibein aus Nussholz mit Goldbeschlägen
    for i in range(3):
        w = i / 3 * TAU + 0.5; e = np.array([np.cos(w), 0, np.sin(w)]); p = bogen([K * 0.80 + e * 0.045, K * 0.45 + e * 0.200, e * 0.36 + [0, 0.10, 0], e * 0.42 + [0, 0.012, 0]], 6); a += rohr(p, lambda t: 0.030 - 0.010 * t + 0.006 * np.exp(-((t - 0.35) / 0.06) ** 2), 14, 'nuss', None, 0.12); a += dreh(spline([(0, 0), (0.032, 0), (0.036, 0.010), (0.022, 0.030), (0.026, 0.045), (0.018, 0.060)], 3, (1,)), 18, 'metall', GOLD, 1.0).t(*(e * 0.42)); a += rohr([(0, 0.52, 0), tuple(e * 0.21 + [0, 0.52, 0])], 0.010, 8, 'metall', GOLD, 1.0); a += kugel(0.024, 14, 'metall', GOLD, 1.0).t(*(e * 0.218 + [0, 0.52, 0]))
    a += dreh(spline([(0.030, 0.46), (0.052, 0.490), (0.055, 0.525), (0.030, 0.560), (0.020, 0.60), (0.020, 0.92), (0.050, 0.98), (0.085, 1.05), (0.090, 1.085), (0.040, 1.105), (0.035, 1.16)], 4), 30, 'metall', GOLD, 1.0); a += dreh(spline([(0.0, 1.135), (0.115, 1.135), (0.120, 1.145), (0.115, 1.156), (0.0, 1.156)], 2, (1, 3)), 44, 'metall', KUPFER, 1.0, laengs=False)
    if voll():
        for k in range(48): a += quader(0.008, 0.022, 0.012, 'metall', 0.001, 0, KUPFER, g=1.0).t(0, 1.1455, 0.122).r(0, k * 7.5, 0)
    x = np.cross([0, 1.0, 0], d); x /= np.linalg.norm(x); y = np.cross(d, x); B = np.stack([x, d, y], 1)   # Rohr zeigt lokal nach +y
    T = lambda m: m.mat(B).t(*K); m = M()
    gab = M()
    for s in (-1, 1): gab = gab + platte(np.array([[-0.045, -0.19], [0.045, -0.19], [0.040, -0.05], [0.055, 0.0], [0.030, 0.050], [-0.030, 0.050], [-0.055, 0.0], [-0.040, -0.05]]), 0.022, 0.005, 'metall', GOLD, 1.0).t(0, 0, -0.011).r(0, 90, 0).t(s * 0.128, 0, 0) + dreh([(0, -0.030), (0.034, -0.026), (0.034, 0.026), (0, 0.030)], 22, 'metall', KUPFER, 1.0).r(0, 0, 90).t(s * 0.150, 0, 0)
    gab = gab + quader(0.290, 0.030, 0.075, 'metall', 0.008, 0, GOLD, g=1.0).t(0, -0.185, 0); w = np.degrees(np.arctan2(x[0], x[2])) - 90; m = m + gab.r(0, w, 0).t(*K)
    m = m + T(dreh(spline([(0.074, -0.40), (0.078, -0.39), (0.080, 0.10), (0.094, 0.13), (0.094, 0.98), (0.100, 1.0)], 3, (1, 2, 3, 4)), 40, 'email', '#ffffff', 0.35, laengs=True, skal=0.5)); m = m + T(dreh(spline([(0.098, 0.97), (0.118, 1.00), (0.122, 1.05), (0.118, 1.14), (0.128, 1.175), (0.120, 1.19), (0.104, 1.185), (0.100, 1.10)], 4), 44, 'metall', GOLD, 1.0, laengs=False)); m = m + T(dreh([(0.102, 1.125), (0.06, 1.142), (0, 1.148)], 36, 'metall', '#a8e8ff', laengs=False).stoff('aqua'))
    m = m + T(dreh(spline([(0.0, -0.66), (0.030, -0.66), (0.046, -0.655), (0.050, -0.63), (0.034, -0.60), (0.034, -0.52), (0.050, -0.50), (0.052, -0.47), (0.038, -0.455), (0.046, -0.41), (0.080, -0.395), (0.084, -0.37), (0.078, -0.355)], 3, (1,)), 36, 'metall', GOLD, 1.0, laengs=False))
    for y_, r in ((-0.18, 0.0815), (0.10, 0.092), (0.45, 0.097), (0.80, 0.097)): m = m + T(wulst(r, y_, 0.016, 0.009, 40)); m = m + T(band_rund(r + 0.0005, y_ + 0.075, 0.055, n=40) if y_ in (0.10, 0.80) else M())
    if voll():
        for k in range(8): m = m + T(stern(0.030, 0.005).t(0, 0, 0.0965).r(0, k * 45, 0).t(0, 0.62, 0))
    s_ = T((rohr([(0, -0.26, 0), (0, 0.10, 0)], 0.020, 14, 'metall', KUPFER, 1.0) + dreh(spline([(0.020, 0.08), (0.030, 0.10), (0.028, 0.14), (0.018, 0.14)], 3), 16, 'metall', GOLD, 1.0) + dreh(spline([(0, -0.31), (0.018, -0.31), (0.022, -0.29), (0.018, -0.25)], 3), 16, 'metall', GOLD, 1.0) + sum((quader(0.012, 0.018, 0.055, 'metall', 0.003, c=GOLD, g=1.0).t(0, q, -0.030) for q in (-0.18, 0.04)), M())).t(0, 0, 0.125)); m = m + s_
    a.teil(m, tuple(K), pendelt(1.6, 1, (0, 1, 0)))
    for s, r, rev in ((1, 0.050, 2), (1, 0.030, -4)):   # Zahnräder am Stativkopf
        z = 14 if voll() else 7; t = np.linspace(0, TAU, z * 4 + 1)[:-1]; q = np.stack([np.cos(t), np.sin(t)], 1) * (r * np.where(np.arange(z * 4) % 4 < 2, 1.0, 0.84))[:, None]; p = np.array([0.0 if r > 0.04 else 0.066, 1.035 if r > 0.04 else 1.000, 0.108 if r > 0.04 else 0.112]); a.teil((platte(q, 0.012, 0.002, 'metall', KUPFER if r < 0.04 else GOLD, 1.0) + niete(r * 0.28).t(0, 0, 0.012) + stern(r * 0.55, 0.002).t(0, 0, 0.012)).t(*p), tuple(p), dreht(rev, (0, 0, 1)))


# ================================================================ Luftschiff, Globusdrache, Mond
@modell('Luftschiff', 'Sternenluftschiff', 'Sternwarte', 'Luftschiffe um die Weltkugel (aus Code)', anzahl=3, boden=False, ao=0.18, note='1,5 m lang gebaut, fährt im Spiel mit Maßstab 0,1; Hülle einfärbbar, Propeller drehen, Wimpel flattern')
def luftschiff(a):
    prof = lambda t: 0.335 * np.sin(np.clip(t, 0, 1) ** 0.86 * np.pi) ** 0.62   # t = 0 Heck, 1 Bug
    n = 16; k = 64 if voll() else 16; T = np.linspace(0.0, 1.0, 26 if voll() else 9); P = [(max(0.0, prof(t)), -0.75 + 1.5 * t) for t in T]; a += dreh(P, k / S.q if not voll() else k, 'samt', '#ffffff', laengs=True, hart=60, mod=(lambda w, y: 1 + 0.020 * np.abs(np.cos(w * n / 2))) if voll() else None).stoff('farbe').r(90, 0, 0).t(0, 0.35, 0)
    for t in (0.16, 0.40, 0.64, 0.86): a += wulst(prof(t) * 1.012, -0.75 + 1.5 * t, 0.014, 0.010, 48).r(90, 0, 0).t(0, 0.35, 0)
    a += band_rund(prof(0.52) * 1.026, -0.75 + 1.5 * 0.52, 0.10, n=48).r(90, 0, 0).t(0, 0.35, 0); a += dreh(spline([(0.075, 0.69), (0.080, 0.71), (0.030, 0.755), (0.018, 0.80), (0, 0.84)], 3), 20, 'metall', GOLD, 1.0).r(90, 0, 0).t(0, 0.35, 0); a += dreh(spline([(0, -0.79), (0.040, -0.775), (0.090, -0.725), (0.086, -0.70)], 3), 20, 'metall', GOLD, 1.0).r(90, 0, 0).t(0, 0.35, 0)
    for s in (-1, 1): a += (platte(mond2d(0.105), 0.010, 0.002, 'metall', GOLD, 1.0) + stern(0.052, 0.008).t(0.055, 0.0, 0)).r(0, s * 90, 0).t(s * 0.322, 0.40, 0.10 * 0 + 0.22) if voll() else M()
    for w in (0, 90, 180, 270):   # Leitwerk
        f = platte(np.array([[0, 0.0], [0.26, 0.10], [0.30, 0.34], [0.16, 0.40], [0, 0.34]]), 0.016, 0.004, 'nuss').t(0, 0, -0.008) + (rohr([(0.26, 0.10, 0), (0.30, 0.34, 0), (0.16, 0.40, 0)], 0.010, 7, 'metall', GOLD, 1.0) if voll() else M()); a += f.r(-90, 0, 0).t(0.12, 0, -0.38).r(0, 0, w).t(0, 0.35, 0)
    # Gondel: kleiner Schiffsrumpf mit Heckkajüte
    b = lambda v: 0.105 * np.clip(np.sin(np.clip(0.10 + 0.86 * v, 0, 1) * np.pi), 0, 1) ** 0.55
    def rumpf(u, v): z = -0.30 + 0.62 * v; w = (u - 0.5) * np.pi; hoch = 0.055 * (2 * v - 1) ** 2; return np.stack([np.sin(w) * b(v) * 1.0, -0.075 + hoch - np.cos(w) ** 0.8 * (0.120 - 0.03 * v), z + 0.05 * v * np.cos(w) * -0.5], -1)
    a += flaeche(rumpf, 14, 16, 'nuss', dick=0.010, minu=5, minv=5); deck = lambda u, v: np.stack([(u - 0.5) * 2 * b(v) * 0.94, -0.100 + 0.050 * (2 * v - 1) ** 2, -0.295 + 0.61 * v], -1); a += flaeche(deck, 4, 12, 'eiche', dick=0.006, minu=1, minv=4)
    for s in (-1, 1): p = np.array([(s * b(v) * 1.02, -0.070 + 0.055 * (2 * v - 1) ** 2, -0.30 + 0.62 * v) for v in np.linspace(0, 1, 15 if voll() else 6)]); a += rohr(p, 0.009, 8, 'metall', GOLD, 1.0)
    a += quader(0.135, 0.085, 0.120, 'nuss', 0.010, 0, lf=True).t(0, -0.020, -0.225); a += quader(0.155, 0.014, 0.145, 'metall', 0.005, 0, GOLD, g=1.0).t(0, 0.028, -0.225); a += rohr([(0, -0.10, 0.30), (0, -0.045, 0.40)], lambda t: 0.012 * (1 - 0.6 * t), 9, 'metall', GOLD, 1.0)
    for s in (-1, 1): a += quader(0.006, 0.036, 0.036, 'metall', 0, 0, '#ffe0a0').stoff('gluehen').t(s * 0.068, -0.015, -0.225); a += quader(0.050, 0.036, 0.004, 'metall', 0, 0, '#ffe0a0').stoff('gluehen').t(s * 0.030, -0.015, -0.164)
    for z in (-0.20, 0.0, 0.20):   # Taue
        for s in (-1, 1): a += rohr([(s * 0.095, -0.075, z), (s * 0.16, 0.060 + 0.02, z * 1.25)], 0.0045, 5, 'seil', KORDEL)
    a += dreh(spline([(0, -0.265), (0.022, -0.262), (0.028, -0.240), (0.020, -0.215), (0, -0.210)], 3), 14, 'metall', '#ffd070').stoff('flamme').t(0, 0.01, 0.10) if False else kugel(0.024, 14, 'metall', '#ffd890').stoff('gluehen').t(0, -0.035, 0.405); a.licht.append((0, -0.035, 0.405))
    for s in (-1, 1):   # Propeller an Auslegern
        a += rohr([(s * 0.09, -0.115, -0.08), (s * 0.205, -0.105, -0.10)], 0.011, 8, 'metall', KUPFER, 1.0); a += dreh(spline([(0, -0.055), (0.020, -0.050), (0.026, 0.0), (0.018, 0.045), (0, 0.055)], 3), 16, 'metall', GOLD, 1.0).r(90, 0, 0).t(s * 0.215, -0.105, -0.10); m = M()
        for k in range(3): m = m + flaeche(lambda u, v: np.stack([(u - 0.5) * 0.042 * np.sin(np.clip(v * 0.85 + 0.15, 0, 1) * np.pi) ** 0.5, 0.010 + 0.085 * v, (u - 0.5) * 0.028], -1), 2, 5, 'nuss', dick=0.004, minu=1, minv=2).r(0, 0, k * 120)
        a.teil((m + kugel(0.012, 10, 'metall', GOLD, 1.0)).t(s * 0.215, -0.105, -0.163), (s * 0.215, -0.105, -0.163), dreht(14 * s, (0, 0, 1)))
    m = flaeche(lambda u, v: np.stack([0.010 * np.sin(v * 9) * v, 0.70 + (u - 0.5) * 0.075 * (1 - 0.8 * v), -0.12 - 0.24 * v], -1), 2, 12, 'samt', '#ffd060', dick=0.003, minu=1, minv=4); a += rohr([(0, 0.665, -0.11), (0, 0.760, -0.11)], 0.006, 7, 'metall', GOLD, 1.0); a.teil(m, (0, 0.70, -0.11), pendelt(16, 13, (0, 1, 0)))


@modell('Globusdrache', 'Kleiner Globusdrache', 'Sternwarte', 'Drachen um die Weltkugel (aus Code)', anzahl=2, boden=False, ao=0.12, note='1,3 m Spannweite gebaut, fliegt im Spiel mit Maßstab 0,2; Flügel schlagen, Schweif schlängelt; Haut einfärbbar')
def globusdrache(a):
    import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'azgoroth', 'Quelle')); import sdf as D; A = np.array
    def f(P):
        q = P.copy(); q[:, 0] = np.abs(q[:, 0]); d = D.ellipsoid(P, (0, 0, -0.02), (0.070, 0.066, 0.165)); d = D.smin(d, D.cone(P, A([0, 0.015, 0.09]), A([0, 0.075, 0.235]), 0.050, 0.030), 0.03); d = D.smin(d, D.ellipsoid(P, (0, 0.092, 0.285), (0.040, 0.034, 0.056)), 0.02); d = D.smin(d, D.ellipsoid(P, (0, 0.078, 0.345), (0.026, 0.020, 0.044)), 0.018)
        d = D.smin(d, D.cone(q, A([0.022, 0.115, 0.265]), A([0.040, 0.165, 0.185]), 0.011, 0.002), 0.006); d = D.smin(d, D.sphere(q, (0.028, 0.105, 0.310), 0.0125), 0.004); d = D.smin(d, D.sphere(q, (0.013, 0.090, 0.382), 0.0065), 0.004)
        d = D.smin(d, D.cone(q, A([0.040, -0.03, -0.09]), A([0.062, -0.085, -0.150]), 0.026, 0.013), 0.015); d = D.smin(d, D.cone(q, A([0.062, -0.085, -0.150]), A([0.060, -0.105, -0.100]), 0.013, 0.006), 0.008); d = D.smin(d, D.cone(q, A([0.038, -0.035, 0.07]), A([0.052, -0.085, 0.095]), 0.017, 0.008), 0.010); return d
    a += sdfteil(f, A([-0.12, -0.14, -0.21]), A([0.12, 0.19, 0.42]), 0.0072 if voll() else 0.017, 'leder', '#ffffff', 9000, leicht=0.07, skal=2.0).stoff('farbe')
    for s in (-1, 1): a += kugel(0.0072, 8, 'metall', '#ffe070').stoff('gluehen').t(s * 0.0365, 0.108, 0.3155)
    for k in range(9 if voll() else 4): t = k / (8 if voll() else 3); a += dreh([(0.010 - 0.004 * t, 0), (0.004, 0.020), (0, 0.034 - 0.012 * abs(t - 0.4))], 5, 'metall', GOLD, 1.0).s_(0.5, 1, 1).t(0, 0.105 - 0.045 * np.clip(t * 2, 0, 1) - 0.004, 0.225 - 0.37 * t)
    a += flaeche(lambda u, v: np.stack([(u - 0.5) * 0.075 * np.sin(np.clip(v * 0.8 + 0.1, 0, 1) * np.pi), -0.066 - 0.0015 + 0.030 * (2 * u - 1) ** 2 * 0.35 + 0.05 * (2 * v - 1) ** 4, 0.13 - 0.27 * v], -1), 4, 14, 'leder', '#ffe0a0', dick=0.003, minu=2, minv=3)
    # Schweif in zwei Gliedern
    s1 = bogen([(0, 0.0, -0.15), (0, 0.010, -0.25), (0, 0.0, -0.36)], 6); a.teil(rohr(s1, lambda t: 0.038 - 0.020 * t, 12, 'leder', '#ffffff', skal=2.0).stoff('farbe') + sum((dreh([(0.007, 0), (0, 0.022)], 5, 'metall', GOLD, 1.0).t(0, 0.034 - 0.014 * q, -0.19 - 0.15 * q) for q in (0, 0.5, 1)), M()), (0, 0, -0.15), pendelt(9, 7, (0, 1, 0)))
    s2 = bogen([(0, 0.0, -0.35), (0, -0.012, -0.47), (0, 0.012, -0.60)], 6); a.teil(rohr(s2, lambda t: 0.018 - 0.013 * t, 10, 'leder', '#ffffff', skal=2.0).stoff('farbe') + platte(np.array([[0, -0.020], [0.040, 0.030], [0, 0.090], [-0.040, 0.030]]), 0.007, 0.002, 'metall', GOLD, 1.0).r(-90, 0, 0).t(0, 0.012, -0.595), (0, 0, -0.15), pendelt(9, 7, (0, 1, 0), ph=-0.08))
    # Flügel: Armknochen, Fingerstrahlen, gewölbte Flughaut
    for s in (-1, 1):
        sp = A([[0.045, 0.030, 0.050], [0.230, 0.100, 0.085], [0.640, 0.055, 0.010]]); en = [A([0.520, 0.020, -0.180]), A([0.330, 0.008, -0.245]), A([0.120, 0.004, -0.190])]; W = M()
        W = W + rohr(sp[:2], lambda t: 0.017 - 0.004 * t, 9, 'leder', '#ffffff').stoff('farbe') + rohr(bogen([sp[1], (sp[1] + sp[2]) / 2 + [0, 0.018, 0.018], sp[2]], 5), lambda t: 0.012 - 0.009 * t, 8, 'leder', '#ffffff').stoff('farbe') + dreh([(0.007, 0), (0, 0.034)], 6, 'metall', GOLD, 1.0).r(35, 0, 0).t(*(sp[1] + [0, 0.004, 0.008]))
        for e in en[:2]: W = W + rohr(bogen([sp[1], (sp[1] + e) / 2 + [0, 0.026, 0], e], 5), lambda t: 0.008 - 0.006 * t, 7, 'leder', '#ffffff').stoff('farbe')
        rand = [sp[2], en[0], en[1], en[2]]; wurzel = [sp[1], sp[1], sp[1], sp[0]]
        for i in range(3):
            A0, A1, W0, W1 = rand[i], rand[i + 1], wurzel[i], wurzel[i + 1]
            def haut(u, v, A0=A0, A1=A1, W0=W0, W1=W1): r_ = A0 * (1 - u[..., None]) + A1 * u[..., None]; w_ = W0 * (1 - u[..., None]) + W1 * u[..., None]; q = r_ + (w_ - r_) * (0.20 * np.sin(u * np.pi) * v ** 2)[..., None]; return w_ + (q - w_) * v[..., None] + A([0, 1.0, 0]) * (0.030 * np.sin(v * np.pi) * (0.6 + 0.6 * np.sin(u * np.pi)))[..., None]
            W = W + flaeche(haut, 8, 9, 'leder', '#ffd8a0', dick=0.0025, minu=2, minv=3, skal=1.4)
        a.teil(W if s > 0 else W.sx(), (s * 0.045, 0.030, 0), pendelt(38 * s, 17, (0, 0, 1)))


@modell('Globusmond', 'Kleiner Mond mit Kratern', 'Sternwarte', 'Mond der Weltkugel (aus Code)', boden=False, ao=0.25, note='Durchmesser 2 m gebaut, im Spiel mit Maßstab 0,11; Kristalle leuchten in den Kratern')
def globusmond(a):
    g = np.random.default_rng(3); n = 46; K = []
    for k in range(n): u = 1 - 2 * (k + 0.5) / n; w = k * 2.39996 + g.uniform(-0.3, 0.3); K.append((np.array([np.sqrt(1 - u * u) * np.cos(w), u, np.sqrt(1 - u * u) * np.sin(w)]), g.uniform(0.09, 0.32) if k % 3 else g.uniform(0.28, 0.44)))
    m = kugel(1.0, 84 if voll() else 60, 'samt', '#e6eaff', skal=1.6); d = m.P / np.linalg.norm(m.P, axis=1, keepdims=True); h = np.zeros(len(d)); f = np.ones(len(d))
    for c, r in K: q = np.arccos(np.clip(d @ c, -1, 1)) / r; h += np.where(q < 1, -0.36 * r * (1 - q ** 2.5), 0) + 0.13 * r * np.exp(-((q - 1.08) / 0.16) ** 2); f *= np.where(q < 0.92, 0.74 + 0.20 * q, 1.0)
    h = h + 0.012 * np.sin(d @ [9, 4, 7] + 2) + 0.008 * np.sin(d @ [-14, 11, 6]); m.P = d * (1 + np.clip(h, -0.13, 0.045))[:, None]; m.N = normalen(m.P, m.F, m.N) if False else -normalen(m.P, m.F) if (normalen(m.P, m.F) * d).sum() < 0 else normalen(m.P, m.F); m.C = m.C * f[:, None]; a += m
    for c, r in [q for q in K if q[1] > 0.30][:7]:
        for i in range(3 if voll() else 1): t = np.cross(c, [0.3, 1, 0.2]); t /= np.linalg.norm(t); s = np.cross(c, t); w = i * 2.1; p = c * 0.90 + (t * np.cos(w) + s * np.sin(w)) * 0.07 * (i > 0 or not voll()) ; y = c + (t * np.cos(w) + s * np.sin(w)) * 0.35 * (i > 0); y /= np.linalg.norm(y); x = np.cross(y, t); x /= np.linalg.norm(x); a += kristall(0.040, 0.26 - 0.05 * i, 6, 'aqua', '#a8e8ff', 0.3).mat(np.stack([x, y, np.cross(x, y)], 1)).t(*(p + y * 0.04))

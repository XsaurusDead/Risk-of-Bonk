"""Kleinkram auf Tischen und Regalen: Bücher, Rollen, Tränke, Gefäße, Schreibzeug, Instrumente."""
from teile import *
from m_moebel import offenes_buch, buchseite, fl, fl_form, FUELL, band_rund, trenne
from m_licht import wulst
from asset import Motion


def sternchen(r, mat='aqua', c='#8ff6ff', d=0.005): return platte(stern2d(8, r * 0.4, r, r * 0.62), d, d * 0.2, 'metall', c).t(0, 0, -d / 2).stoff(mat)


def liegend(b, h, t, c, seed=0, ecken=True):
    """Liegendes Buch, Rücken nach +z, Unterkante y = 0, Mitte im Ursprung."""
    m = buch(b, h, t, c, seed); m = m + buch_ecken(b, h, t) if ecken and voll() else m; return m.t(0, -h / 2, 0).r(0, 0, 90).t(0, b / 2, 0)


def einband(w, t, zi, c=GOLD):
    """Goldprägung für einen Buchdeckel (liegt in xz, zeigt nach oben)."""
    m = rohr([(-w / 2, 0, -t / 2), (w / 2, 0, -t / 2), (w / 2, 0, t / 2), (-w / 2, 0, t / 2)], 0.0016, 5, 'metall', c, 1.0, geschlossen=False) + (platte(mond2d(t * 0.24), 0.002, 0, 'metall', c, 1.0, unten=False) if zi else stern(t * 0.30, 0.002)).r(-90, 0, 0); return m


@modell('BookStack_1', 'Bücherstapel mit Sternenbuch', 'Kleinkram', anzahl=4, ao=0.10, note='Kleiner Stern schwebt über dem obersten Buch')
def stapel1(a):
    S.spar = True; y = 0
    for i, (b, h, t, c, w) in enumerate(((0.056, 0.285, 0.205, LEDER[8], 4), (0.044, 0.265, 0.190, LEDER[0], -9), (0.050, 0.245, 0.180, LEDER[2], 11), (0.036, 0.215, 0.160, LEDER[4], -16))):
        a += liegend(b, h, t, c, i + 2).r(0, w, 0).t(0.004 * i, y, 0); y += b
    a += einband(0.165, 0.115, 0).r(0, -16, 0).t(0.012, y + 0.0008, -0.004); a.teil(sternchen(0.017, 'gluehen', '#ffd070').t(0.012, y + 0.042, 0), (0.012, y + 0.042, 0), dreht(3, bob=0.008, bob_c=4))


@modell('BookStack_2', 'Bücherstapel mit Lesezeichen', 'Kleinkram', anzahl=2, ao=0.10, note='Seidenband weht leicht')
def stapel2(a):
    S.spar = True; y = 0
    for i, (b, h, t, c, w) in enumerate(((0.062, 0.290, 0.210, LEDER[5], -6), (0.048, 0.260, 0.190, LEDER[1], 8), (0.040, 0.250, 0.180, LEDER[10], -14), (0.050, 0.215, 0.160, LEDER[3], 9))):
        a += liegend(b, h, t, c, i + 9).r(0, w, 0).t(-0.003 * i, y, 0); y += b
    a += einband(0.165, 0.115, 1).r(0, 9, 0).t(-0.009, y + 0.0008, -0.004)
    m = flaeche(lambda u, v: np.stack([0.06 + (u - 0.5) * 0.016, 0.150 - 0.105 * v ** 1.2, 0.092 + 0.018 * np.sin(np.clip(v * 2.4, 0, 1) * np.pi / 2)], -1), 2, 10, 'samt', WEIN, dick=0.0012, minu=1, minv=3); a.tuch(m, 0.010, 4, (0, 0, 1), oben=0.150)


def gruppe(a, plan, seed=0):
    x = -sum(p[0] for p in plan) / 2
    for i, (b, h, t, c, neig) in enumerate(plan): m = buch(b - 0.001, h, t, LEDER[c], seed + i); m = m.r(0, 0, -neig).t(np.sin(np.radians(neig)) * -0.0, abs(np.sin(np.radians(neig))) * b / 2, 0) if neig else m; a += m.t(x + b / 2 + (0.022 if neig else 0), 0, 0.005 * ((i * 3) % 2)); x += b


@modell('BookGroupSmall_1', 'Zauberbücher', 'Kleinkram', anzahl=3, ao=0.10)
def bg1(a): S.spar = True; gruppe(a, ((0.052, 0.272, 0.185, 0, 0), (0.040, 0.248, 0.180, 6, 0), (0.060, 0.284, 0.190, 8, 0), (0.044, 0.258, 0.180, 4, 0), (0.038, 0.236, 0.175, 2, 6)), 1)


@modell('BookGroupSmall_2', 'Zauberbücher mit Kristallstütze', 'Kleinkram', anzahl=2, ao=0.10, note='Kristall pulst')
def bg2(a):
    S.spar = True; gruppe(a, ((0.048, 0.260, 0.180, 3, 0), (0.058, 0.282, 0.190, 1, 0), (0.042, 0.244, 0.178, 5, 0), (0.050, 0.268, 0.185, 10, 0)), 11); a += quader(0.055, 0.030, 0.080, 'stein', 0.008, 0, '#8a86a0').t(0.133, 0.015, 0.02)
    for k, (x, z, h, r, w) in enumerate(((0.133, 0.02, 0.15, 0.017, 0), (0.144, 0.042, 0.10, 0.012, -16), (0.126, -0.004, 0.09, 0.011, 13))): a.teil(kristall(r, h, 6, 'lila', '#e6a8ff', 0.3).t(0, h / 2 - 0.01, 0).r(-w * 0.6, 0, w).t(x, 0.026, z), (x, 0.03, z), pulst(0.035, 3, ph=k * 0.3))


@modell('BookGroupSmall_3', 'Zauberbücher mit Eule', 'Kleinkram', anzahl=2, ao=0.10)
def bg3(a):
    from m_moebel import eule
    S.spar = True; gruppe(a, ((0.050, 0.276, 0.190, 7, 0), (0.044, 0.250, 0.180, 9, 0), (0.056, 0.284, 0.190, 2, 0), (0.040, 0.240, 0.175, 0, 0)), 21); a += eule(0.135, 'metall', GOLD, 1.0, 4200).t(0.132, 0, 0.045)


@modell('MD_BookOpen', 'Aufgeschlagenes Zauberbuch', 'Kleinkram', anzahl=6, ao=0.25, note='Seite blättert um, Runensterne schweben darüber')
def buchoffen(a):
    m, prof, w, tt = offenes_buch(1.30, 0.98, 0.095, WEIN); a += m; a.teil(buchseite(prof, w, tt), (0, prof(0.0), 0), blaettert(83, 2, (0, 0, 1)))
    for k, (x, y, z, r) in enumerate(((-0.30, 0.34, 0.05, 0.050), (0.04, 0.44, -0.12, 0.066), (0.36, 0.36, 0.08, 0.046))): a.teil(sternchen(r, d=0.012).t(x, y, z), (x, y, z), dreht(2 + k, bob=0.035, bob_c=3 + k, ph=k * 0.3))


@modell('Flatterbuch', 'Fliegendes Zauberbuch', 'Kleinkram', 'Schwebende Bücher in der Halle (bisher starr)', anzahl=5, boden=False, ao=0.25, note='Schlägt mit den Deckeln wie mit Flügeln und zieht Sternenstaub nach')
def flatterbuch(a):
    m, prof, w, tt = offenes_buch(1.30, 0.98, 0.095, LEDER[1])
    c = m.P[m.F].mean(1)[:, 0]
    for s in (-1, 1):
        h = m.kopie(); ok = c * s > 0; h.F, h.K = h.F[ok], h.K[ok]; f = lambda u, v, s=s: np.stack([s * u * 0.66, 0.0 * u + 0.004, (v - 0.5) * 0.985], -1); a.teil(h.r(0, 0, s * 18), (0, 0.01, 0), pendelt(20 * s, 11, (0, 0, 1)))
        for i, (sp, ph) in enumerate(((13, 0.08), (9, 0.16))): a.teil((buchseite(prof, w, tt) if s > 0 else buchseite(prof, w, tt).r(0, 180, 0)).r(0, 0, s * (34 + 16 * i)), (0, prof(0.0) * 0.5, 0), pendelt(sp * s, 11, (0, 0, 1), ph=-ph * s if s > 0 else -ph))
    a += rohr([(0, 0.004, -0.49), (0, 0.004, 0.49)], 0.022, 10, 'leder', LEDER[1])
    for k in range(5): x, z = (-0.35, 0.30, -0.10, 0.42, 0.05)[k], (0.2, -0.25, -0.40, 0.30, 0.45)[k]; a.teil(sternchen(0.032, 'gluehen', '#ffe090', 0.010).r(20 * k, 30 * k, 0).t(x, -0.12, z), (x, -0.12, z), Motion('funken', bob=-0.30, bob_c=5 + k % 3, smax=1.0, ph=k * 0.21))





def rolle(l, r, c='#f4e2b4', um=2.6, seed=0):
    """Pergamentrolle längs x, Mitte im Ursprung, mit sichtbarer Spirale an den Enden."""
    n = 46; g = np.random.default_rng(seed); phi = g.uniform(0, TAU)
    def fn(u, v): t = v * um * TAU; q = r * (1 - 0.62 * v); return np.stack([(u - 0.5) * l * (1 - 0.02 * np.sin(v * 9)), np.cos(t + phi) * q, np.sin(t + phi) * q], -1)
    return flaeche(fn, 4, n, 'papier', c, dick=0.0016, minu=1, minv=16, uvfn=lambda u, v: uv('papier', u * l, v * 0.4, 0.3))


def siegel(r=0.014, c='#c8283a'): return dreh(spline([(0, 0), (r * 1.05, 0.0), (r * 1.12, r * 0.18), (r * 0.9, r * 0.32), (r * 0.62, r * 0.24), (0, r * 0.26)], 3), 20, 'leder', c, 0.35, laengs=False, mod=(lambda t, y: 1 + 0.07 * np.sin(3 * t + 1) + 0.05 * np.sin(7 * t)) if voll() else None).r(90, 0, 0) + stern(r * 0.55, 0.001).t(0, 0, r * 0.25)


@modell('Scroll_1', 'Versiegelte Schriftrolle', 'Kleinkram', anzahl=3, ao=0.05)
def rolle1(a):
    r = 0.029; a += rolle(0.235, r).t(0, r, 0); a += band_rund(r * 1.04, 0, 0.022, 'samt', WEIN, 0.0, n=24).r(0, 0, 90).t(0.0, r, 0) if False else dreh([(r * 1.03, -0.011), (r * 1.06, 0), (r * 1.03, 0.011)], 26, 'samt', WEIN, laengs=False, hart=180).r(0, 0, 90).t(0, r, 0); a += siegel(0.016).r(-38, 0, 0).t(0, r + 0.0235, r * 0.62)
    for s in (-1, 1): a += flaeche(lambda u, v: np.stack([s * 0.010 + (u - 0.5) * 0.014 + s * 0.030 * v, r + 0.012 - 0.030 * v, r * 0.86 + 0.016 * v + 0.006 * np.sin(v * 5)], -1), 2, 8, 'samt', WEIN, dick=0.001, minu=1, minv=3); a += dreh(spline([(0, -0.012), (0.010, -0.008), (0.012, 0), (0.008, 0.008), (0, 0.010)], 3), 14, 'metall', GOLD, 1.0).r(0, 0, 90).t(s * 0.122, r, 0)


@modell('Scroll_2', 'Offene Zauberrolle', 'Kleinkram', anzahl=2, ao=0.05, note='Leuchtende Rune schwebt über dem Pergament')
def rolle2(a):
    L = 0.20; fn = lambda u, v: np.stack([(u - 0.5) * 0.225, 0.004 + 0.040 * np.abs(2 * v - 1) ** 5 + 0.0015 * np.sin(u * 8), (v - 0.5) * L], -1); a += flaeche(fn, 8, 18, 'papier', '#f8e8bc', dick=0.0016, minu=2, minv=5)
    for s in (-1, 1): a += rolle(0.225, 0.020, um=2.2, seed=s + 2).t(0, 0.0245, s * (L / 2 + 0.008)); a += rohr([(-0.118, 0.0245, s * (L / 2 + 0.008)), (0.118, 0.0245, s * (L / 2 + 0.008))], 0.0065, 9, 'nuss'); a += sum((dreh(spline([(0.0065, 0), (0.0110, 0.003), (0.006, 0.009), (0.010, 0.014), (0, 0.020)], 3), 12, 'metall', GOLD, 1.0).r(0, 0, -90 * q).t(q * 0.114, 0.0245, s * (L / 2 + 0.008)) for q in (-1, 1)), M())
    for i in range(7 if voll() else 3): z = -0.060 + i * 0.120 / (6 if voll() else 2); a += quader(0.150 - 0.03 * ((i * 5) % 3) / 2, 0.0006, 0.0050 if voll() else 0.008, 'leder', 0, 0, '#5a3a34').t(-0.01, 0.0062, z)
    a += siegel(0.012).r(-90, 0, 0).t(0.075, 0.0062, 0.062); a.teil(sternchen(0.016).t(0, 0.055, 0), (0, 0.055, 0), dreht(3, bob=0.007, bob_c=4))


@modell('Mug', 'Krug mit heißem Kakao', 'Kleinkram', anzahl=1, ao=0.08, note='Dampfwölkchen steigen auf')
def krug(a):
    r, h = 0.068, 0.160; a += dreh(spline([(0, 0), (r, 0), (r * 1.02, 0.008), (r * 0.99, 0.050), (r * 0.95, 0.110), (r * 0.98, h - 0.005), (r * 0.93, h), (r * 0.86, h - 0.006), (r * 0.84, h - 0.020)], 4, (1, 6)), 34, 'eiche', None, 0.08, mod=(lambda t, y: 1 + 0.012 * np.abs(np.sin(6 * t)) - 0.006) if voll() else None)
    for y in (0.018, h - 0.030): a += dreh([(r * 1.0, y - 0.010), (r * 1.045, y - 0.008), (r * 1.045, y + 0.008), (r * 1.0, y + 0.010)], 34, 'metall', GOLD, 1.0, laengs=False); a += sum((niete(0.004).t(0, y, r * 1.045).r(0, k * 45, 0) for k in range(8)), M()) if voll() else M()
    a += rohr(bogen([(r * 0.95, 0.128, 0), (r * 1.45, 0.140, 0), (r * 1.78, 0.100, 0), (r * 1.60, 0.050, 0), (r * 0.98, 0.034, 0)], 6), lambda t: 0.0085 + 0.003 * np.sin(t * np.pi), 10, 'metall', GOLD, 1.0); a += stern(0.024, 0.004).t(0, 0.082, r * 0.965)
    a += dreh([(r * 0.86, h - 0.012), (r * 0.4, h - 0.010), (0, h - 0.010)], 24, 'leder', '#8a5230', 0.2, laengs=False)
    for x, z, s in ((0.015, 0.012, 0.022), (-0.020, 0.006, 0.018), (0.002, -0.022, 0.020)): a += quader(s, s * 0.8, s, 'papier', s * 0.28, 1, '#fff6f0').r(12, 40 * s * 100, 8).t(x, h - 0.006, z) if voll() else kugel(s * 0.6, 6, 'papier', '#fff6f0').t(x, h - 0.006, z)
    for k in range(3): a.teil(kugel(0.012, 10, 'papier', '#f0eaf4').t(0.010 * (k - 1), h + 0.012, 0.006 * (k % 2)), (0.010 * (k - 1), h + 0.012, 0), dampft(0.13, 4, 1.5, ph=k / 3))


@modell('Chalice', 'Mondkelch', 'Kleinkram', anzahl=2, ao=0.10, note='Trank glüht')
def kelch(a):
    a += dreh(spline([(0, 0), (0.058, 0), (0.062, 0.006), (0.050, 0.014), (0.022, 0.028), (0.012, 0.050), (0.020, 0.072), (0.024, 0.082), (0.012, 0.098), (0.016, 0.112), (0.042, 0.130), (0.060, 0.165), (0.064, 0.205), (0.066, 0.250), (0.069, 0.257), (0.063, 0.258), (0.060, 0.235)], 4, (1,)), 40, 'metall', GOLD, 1.0, laengs=False, mod=(lambda t, y: 1 + 0.05 * np.cos(8 * t) * np.exp(-((y - 0.150) / 0.022) ** 2) + 0.05 * np.cos(8 * t) * np.exp(-((y - 0.020) / 0.012) ** 2)) if voll() else None)
    a += band_rund(0.0660, 0.222, 0.030, n=36); a += sum((juwel(0.0085, 0.013, 'lila' if k % 2 else 'aqua', '#e8a8ff' if k % 2 else '#8ff6ff', 0.006).t(0, 0.186, 0.0625).r(0, k * 60, 0) for k in range(6)), M()); a += sum((juwel(0.006, 0.008, 'gluehen', '#ffc070', 0.004).t(0, 0.078, 0.0235).r(0, k * 90, 0) for k in range(4)), M())
    a.teil(dreh([(0.0605, 0.236), (0.03, 0.237), (0, 0.237)], 28, 'metall', '#d890ff', laengs=False).stoff('lila'), (0, 0.236, 0), pulst(0.012, 6)); a.teil(kugel(0.006, 8, 'metall', '#f0c0ff').stoff('lila').t(0.02, 0.236, 0.01), (0.02, 0.236, 0.01), funkelt(0.09, 6)); a.teil(kugel(0.005, 8, 'metall', '#f0c0ff').stoff('lila').t(-0.02, 0.236, -0.01), (-0.02, 0.236, -0.01), funkelt(0.08, 6, ph=0.5))


@modell('CoinPile', 'Münzhaufen', 'Kleinkram', anzahl=1, ao=0.05, note='Münzen glitzern')
def muenzen(a):
    g = np.random.default_rng(4); r = 0.0165; n = 96 if voll() else 26
    def m(c): return dreh([(0, 0), (r * 0.96, 0), (r, 0.0008), (r, 0.0026), (r * 0.96, 0.0034), (r * 0.84, 0.0034), (r * 0.80, 0.0026), (0, 0.0026)] if voll() else [(0, 0), (r * 1.1, 0), (r * 1.1, 0.0036), (0, 0.0036)], 18, 'metall', c, 1.0, laengs=False, hart=30) + (stern(r * 0.60, 0.0006, 5).r(-90, 0, 0).t(0, 0.0026, 0) if voll() else M())
    for i in range(n): q = i / n; d = 0.082 * np.sqrt(1 - q) * g.uniform(0.3, 1.0) ** 0.6; w = i * 2.39996; y = 0.056 * (1 - (d / 0.090) ** 1.4) * q ** 0.5; a += m(GOLD if g.uniform() < 0.8 else SILBER).r(g.uniform(-16, 16) - 24 * np.sin(w) * -1 * (q > 0.2), 0, g.uniform(-16, 16) - 24 * np.cos(w) * (q > 0.2)).t(np.cos(w) * d * 1.08, max(0.0005 + 0.003 * (i % 3), y), np.sin(w) * d * 0.84)
    a += dreh([(0, 0.046), (0.028, 0.034), (0.050, 0.014), (0.060, 0.0)][::-1], 20, 'metall', GOLD2, 1.0, laengs=False).s_(1.05, 1, 0.80)
    for x, y, z, k in ((0.018, 0.062, 0.012, 'gluehen'), (-0.034, 0.046, 0.026, 'aqua'), (0.046, 0.032, -0.020, 'lila')): a += kristall(0.0085, 0.017, 6, k, {'gluehen': '#ff9070', 'aqua': '#8ff6ff', 'lila': '#e8a8ff'}[k], 0.4).r(20, 0, 35).t(x, y, z)
    for k, (x, y, z) in enumerate(((-0.01, 0.070, 0.0), (0.05, 0.045, 0.03), (-0.05, 0.040, -0.01))): a.teil(sternchen(0.010, 'gluehen', '#fff0b0', 0.002).t(x, y, z), (x, y, z), Motion('starr', smin=0.05, smax=1.0, s_c=5 + k, ph=k * 0.33, spin=1))


def trank(a, k, h, f, seed=0, etikett='mond'):
    F = FUELL[f]; q = [(r * h * 0.86, y * h) for r, y in fl_form(k, h)]; a += flasche(q, F[2], F[1], 0.52, 32, True, F[0]); R = max(r for r, _ in q); yh = q[-1][1]; rh = q[-2][0]
    a += rohr([(np.cos(t) * rh * 1.10, yh * 0.955 + 0.002 * np.sin(2 * t), np.sin(t) * rh * 1.10) for t in np.linspace(0, TAU, 21 if voll() else 9)], h * 0.013, 7, 'seil', KORDEL, geschlossen=True); a += (quaste(h * 0.19, h * 0.026) if voll() else M()).t(rh * 1.2, yh * 0.95, rh * 0.3); a += stern(R * 0.30, 0.0015).t(0, h * 0.60, 0) if False else M()
    a += wulst(max(np.interp(0.52 * h, [y for _, y in q], [r for r, _ in q]), 0.004) * 1.015, 0.52 * h, h * 0.014, h * 0.010, 28); y = yh + q[-1][0] * 1.35 + h * 0.050; a += kristall(q[-1][0] * 0.42, h * 0.17, 6, F[0], F[1], 0.35).t(0, y, 0)
    for i in range(3): x, z = np.cos(i * 2.1 + seed) * rh * 0.9, np.sin(i * 2.1 + seed) * rh * 0.9; a.teil(kugel(h * 0.022, 8, 'metall', F[1]).stoff(F[0]).t(x, y, z), (x, y, z), funkelt(h * 0.55, 5 + i % 2, ph=i / 3))


@modell('Bottle_1', 'Hohe Zauberflasche', 'Kleinkram', anzahl=1, ao=0.10, note='Funken steigen aus dem Korken')
def fl1(a): trank(a, 0, 0.330, 0)
@modell('Potion_1', 'Rosentrank', 'Kleinkram', anzahl=2, ao=0.06, note='Funken steigen auf')
def tr1(a): trank(a, 1, 0.138, 5, 1)
@modell('Potion_2', 'Waldtrank', 'Kleinkram', anzahl=2, ao=0.08, note='Funken steigen auf')
def tr2(a): trank(a, 2, 0.225, 2, 2)
@modell('Potion_4', 'Feuertrank', 'Kleinkram', anzahl=2, ao=0.08, note='Funken steigen auf')
def tr4(a): trank(a, 4, 0.178, 3, 3)


@modell('SmallBottles_1', 'Drei Tinkturen', 'Kleinkram', anzahl=2, ao=0.06)
def kleinfl(a):
    for i, (x, z, k, h, f) in enumerate(((-0.072, 0, 3, 0.128, 0), (0.0, 0.002, 1, 0.112, 1), (0.072, -0.001, 0, 0.122, 3))): a += fl(k, h, f, 22).s_(0.80, 1, 0.80).t(x, 0, z); a += rohr([(x + np.cos(t) * h * 0.080, h * 0.90, z + np.sin(t) * h * 0.080) for t in np.linspace(0, TAU, 15 if voll() else 7)], h * 0.012, 6, 'seil', KORDEL, geschlossen=True)


@modell('Feder', 'Schreibfeder im Tintenfass', 'Kleinkram', anzahl=1, ao=0.10, note='Feder wippt leicht')
def feder(a):
    a += dreh(spline([(0, 0), (0.066, 0), (0.070, 0.006), (0.066, 0.016), (0.050, 0.020), (0.054, 0.032), (0.055, 0.052), (0.042, 0.072), (0.026, 0.080), (0.026, 0.092), (0.031, 0.097), (0.022, 0.099), (0.020, 0.088)], 4, (1,)), 34, 'email', '#ffffff', 0.35, laengs=False)
    for y, r in ((0.018, 0.060), (0.072, 0.042), (0.096, 0.030)): a += wulst(r, y, 0.004, 0.004, 32)
    a += sum((stern(0.013, 0.002).t(0, 0.044, 0.0555).r(0, k * 72, 0) for k in range(5)), M()); a += dreh([(0.022, 0.088), (0, 0.088)], 16, 'metall', '#8ff6ff', laengs=False).stoff('aqua')
    kiel = bogen([(0.004, 0.075, 0), (0.030, 0.200, 0.002), (0.075, 0.350, 0.004), (0.165, 0.515, 0.0)], 8); T = np.linspace(0, 1, len(kiel)); m = rohr(kiel, lambda t: 0.0036 * (1 - 0.75 * t), 7, 'papier', '#fff4dc'); pf = lambda v: np.stack([np.interp(v, T, kiel[:, j]) for j in range(3)], -1)
    for s in (-1, 1):
        def fahne(u, v):   # Federfahne mit Kerben
            q = 0.30 + 0.70 * v; p = pf(q); tg = pf(np.clip(q + 0.02, 0, 1)) - pf(np.clip(q - 0.02, 0, 1)); tg /= np.maximum(np.linalg.norm(tg, axis=-1, keepdims=True), 1e-9); n = np.stack([tg[..., 1], -tg[..., 0], 0 * tg[..., 0]], -1); b = 0.036 * np.sin(np.clip(v * 0.94 + 0.06, 0, 1) * np.pi) ** 0.55 * (1.0 if s > 0 else 0.75); kerb = 1 - 0.28 * np.maximum(0, np.sin(v * 31 + s) - 0.72) / 0.28; return p + n * (s * u * b * kerb)[..., None] + tg * (0.030 * u ** 1.5)[..., None] + np.array([0, 0, 1.0]) * (0.010 * u ** 2)[..., None]
        m = m + flaeche(fahne, 5, 46, 'samt', '#ffffff', dick=0.0010, minu=2, minv=10, col=lambda u, v: lin('#5f9cff') * (1 - v[..., None]) + lin('#ffffff') * v[..., None])
    a.teil(m, (0.004, 0.085, 0), pendelt(3, 3, (0, 0, 1)))


@modell('Sanduhr', 'Schwebesand-Uhr', 'Kleinkram', anzahl=1, ao=0.12, note='Sand rieselt leuchtend, das Glas ist nur als Rippen angedeutet')
def sanduhr(a):
    R = 0.118
    for y, s in ((0.0, 1), (0.417, -1)): a += dreh(spline([(0, 0), (R, 0), (R * 1.06, 0.008), (R * 1.0, 0.020), (R * 0.88, 0.026), (R * 0.84, 0.040), (0, 0.040)], 3, (1,)), 40, 'nuss', None, 0.12, laengs=False).s_(1, s, 1).t(0, y, 0); a += wulst(R * 1.03, y + s * 0.009, 0.005, 0.005, 40); a += wulst(R * 0.86, y + s * 0.034, 0.004, 0.004, 36)
    for k in range(3):
        w = k * TAU / 3 + 0.5; x, z = np.cos(w) * 0.098, np.sin(w) * 0.098; a += dreh(spline([(0.010, 0.036), (0.013, 0.050), (0.007, 0.064), (0.009, 0.120), (0.012, 0.2085), (0.009, 0.297), (0.007, 0.353), (0.013, 0.367), (0.010, 0.381)], 4), 14, 'metall', GOLD, 1.0, mod=(lambda t, y: 1 + 0.16 * np.cos(3 * t + 60 * y) * ((y > 0.075) & (y < 0.342))) if voll() else None).t(x, 0, z)
        a += dreh(spline([(0, 0), (0.014, 0), (0.016, 0.006), (0, 0.016)], 3), 14, 'metall', GOLD, 1.0).t(x, 0.417 - 0.002, z)
    gl = lambda y: 0.0085 + 0.064 * np.clip(np.abs(y - 0.2085) / 0.150, 0, 1) ** 0.55 * np.clip((0.1705 - np.abs(y - 0.2085)) / 0.045, 0, 1) ** 0.42; ys = np.linspace(0.040, 0.377, 27)
    for k in range(10 if voll() else 5): w = k * TAU / (10 if voll() else 5); a += rohr([(np.cos(w) * gl(y), y, np.sin(w) * gl(y)) for y in ys], 0.0016, 5, 'metall', '#d8f0ff', 0.8, zu=False)
    for y in (0.110, 0.2085, 0.307): a += wulst(gl(y) + 0.001, y, 0.0028, 0.0024, 26, '#d8f0ff' if y != 0.2085 else GOLD)
    a.teil(dreh(spline([(0, 0.041), (0.050, 0.041), (0.058, 0.060), (0.044, 0.088), (0.016, 0.122), (0, 0.130)], 4, (1,)), 26, 'metall', '#ffd070').stoff('gluehen').verlauf('#ff9a40', '#ffe8a0'), (0, 0.041, 0), pulst(0.02, 3)); a.teil(dreh(spline([(0, 0.222), (0.018, 0.236), (0.048, 0.270), (0.060, 0.302), (0, 0.292)], 4), 26, 'metall', '#ffd070').stoff('gluehen').verlauf('#ff9a40', '#ffe8a0'), (0, 0.300, 0), pulst(0.02, 3, ph=0.5))
    a += rohr([(0, 0.225, 0), (0, 0.125, 0)], 0.0022, 6, 'metall', '#ffe8a0').stoff('gluehen')
    for k in range(4): a.teil(kugel(0.0042, 7, 'metall', '#ffe8a0').stoff('gluehen').t(0.003 * (k % 2), 0.222, 0.002), (0, 0.222, 0), Motion('tropfen', bob=0.047, bob_c=16, smin=0.6, ph=k / 4))


@modell('Armillar', 'Armillarsphäre', 'Kleinkram', anzahl=1, ao=0.15, note='Ringe und Planeten kreisen um eine kleine Sonne')
def armillar(a):
    a += dreh(spline([(0, 0), (0.105, 0), (0.112, 0.008), (0.100, 0.020), (0.060, 0.030), (0.024, 0.046), (0.014, 0.075), (0.024, 0.100), (0.030, 0.112), (0.014, 0.130), (0.016, 0.150), (0, 0.152)], 4, (1,)), 36, 'nuss', None, 0.15, laengs=False); a += wulst(0.105, 0.012, 0.006, 0.005, 36); a += wulst(0.028, 0.110, 0.005, 0.004, 24)
    for k in range(3): a += tatze(0.022, 0.016).r(0, k * 120, 0).t(np.sin(k * TAU / 3) * 0.092, 0, np.cos(k * TAU / 3) * 0.092) if voll() else M()
    C = np.array([0, 0.391, 0]); R = 0.226
    def reif(R, b=0.012, d=0.005, c=GOLD, n=64): t = np.linspace(0, TAU, n + 1 if voll() else 25); return rohr(np.c_[np.cos(t) * R, np.sin(t) * R, 0 * t], 1, 0, 'metall', c, 1.0, quer=recht2d(d, b, 0.0014, 2) if voll() else recht2d(d, b), up=(0, 0, 1), geschlossen=True, runde=voll())
    a += rohr([(np.cos(t) * (R + 0.012), 0.391 + np.sin(t) * (R + 0.012), 0) for t in np.linspace(np.pi, TAU, 29 if voll() else 11)], 0.0065, 9, 'metall', GOLD, 1.0)
    a += reif(R).r(0, 0, 0).t(*C); a += rohr([C - [0, R, 0], C + [0, R + 0.012, 0]], 0.0026, 7, 'metall', GOLD, 1.0); a += kugel(0.010, 14, 'metall', GOLD, 1.0).t(0, 0.391 + R + 0.012, 0)
    for s in (-1, 1): a += kugel(0.012, 14, 'metall', GOLD, 1.0).t(s * (R + 0.012), 0.391, 0)
    ek = reif(R * 0.88, 0.020, 0.004, GOLD2).r(66, 0, 0); ek = ek + sum((stern(0.010, 0.002).r(0, 90, 0).t(R * 0.88 + 0.0022, 0, 0).r(0, 0, k * 30).r(66, 0, 0) for k in range(12)), M()) if voll() else ek; a.teil(ek.t(*C), C, dreht(1)); a.teil((reif(R * 0.76, 0.010, 0.004, KUPFER) + reif(R * 0.76, 0.010, 0.004, KUPFER).r(90, 0, 0)).r(20, 0, 23).t(*C), C, dreht(-2))
    a.teil(kugel(0.040, 26, 'metall', '#ffd070').stoff('gluehen').verlauf('#ffb050', '#fff0b0').t(*C) + (sum((rohr([(np.cos(w) * 0.040, np.sin(w) * 0.040, 0), (np.cos(w) * 0.058, np.sin(w) * 0.058, 0)], lambda t: 0.0035 * (1 - 0.9 * t), 6, 'metall', GOLD, 1.0) for w in np.linspace(0, TAU, 13)[:-1]), M()).t(*C) if voll() else M()), C, pulst(0.05, 4))
    for k, (r, g, mat, c, rev) in enumerate(((0.082, 0.011, 'aqua', '#8fd8ff', 4), (0.112, 0.014, 'lila', '#e0a0ff', -3), (0.140, 0.010, 'gruen', '#a0f0a0', 2))): w = k * 2.0; p = C + [np.cos(w) * r, 0.012 * (k - 1), np.sin(w) * r]; q = kugel(g, 16, 'metall', c).stoff(mat).t(*p); q = q + (dreh([(g * 1.4, -0.0006), (g * 1.95, 0), (g * 1.4, 0.0006)], 24, 'metall', GOLD, 1.0, hart=180).r(24, 0, 12).t(*p) if k == 1 else M()); a.teil(q, C, dreht(rev))


@modell('Stabhalter', 'Stabhalter', 'Kleinkram', 'Halter für den ausgestellten Zauberstab (aus Code)', ao=0.05)
def halter(a):
    a += dreh(spline([(0, 0), (0.078, 0), (0.082, 0.006), (0.066, 0.014), (0.042, 0.026), (0.040, 0.044), (0.050, 0.060), (0.046, 0.068), (0.020, 0.070), (0.016, 0.050)], 4, (1,)), 34, 'metall', GOLD, 1.0, laengs=False); a += sum((juwel(0.0075, 0.010, 'lila', '#e0a0ff', 0.005).t(0, 0.036, 0.0405).r(0, k * 60, 0) for k in range(6)), M()); a += sum((stern(0.010, 0.002).r(-62, 0, 0).t(0, 0.011, 0.070).r(0, k * 60 + 30, 0) for k in range(6)), M())

"""Große Einzelstücke im Fels: Portalbogen, Mundloch mit Tor, Geode, Kohleflöz, Tropfsteinfalle, Runenplatte."""
from gruben import *


def rune(k, s, c=AQ2, mat='aqua', d=0.012):
    """Eckige Bergmannsrune aus Stäben, Vorderseite +z, Höhe s."""
    F = {0: [((0, -.5), (0, .5)), ((0, .5), (.35, .15)), ((0, .1), (.35, -.25))], 1: [((-.25, -.5), (-.25, .5)), ((.25, -.5), (.25, .5)), ((-.25, .2), (.25, -.2))], 2: [((0, -.5), (0, .5)), ((-.32, .15), (0, .5)), ((.32, .15), (0, .5))], 3: [((-.3, -.5), (.3, .5)), ((.3, -.5), (-.3, .5))], 4: [((-.28, 0), (0, .5)), ((0, .5), (.28, 0)), ((.28, 0), (0, -.5)), ((0, -.5), (-.28, 0))], 5: [((-.2, -.5), (-.2, .5)), ((-.2, .5), (.3, .1)), ((.3, .1), (-.2, -.1)), ((-.2, -.1), (.3, -.5))], 6: [((0, -.5), (0, .5)), ((-.3, -.25), (.3, .25))]}[k % 7]; m = M()
    for p, q in F: p, q = np.array(p) * s, np.array(q) * s; m = m + quader(np.linalg.norm(q - p) + s * .10, s * .13, d, 'weiss', 0.003 if S.art == 'voll' else 0, 0, c).r(0, 0, np.degrees(np.arctan2(*(q - p)[::-1]))).t(*(p + q) / 2, d / 2)
    return m.stoff(mat)


def keilstein(r0, r1, a0, a1, z0, z1, seed, c, f=0.018):
    """Bogenstein zwischen den Halbmessern r0..r1 und Winkeln a0..a1 (Grad, 0 = rechts), mit Fase und Schlagspuren."""
    n = je(voll=5, pc=2, q=1, pcf=1, qf=1); a = np.radians(np.linspace(a0, a1, n + 1)); form = np.concatenate([np.stack([np.cos(a) * r1, np.sin(a) * r1], 1), np.stack([np.cos(a[::-1]) * r0, np.sin(a[::-1]) * r0], 1)]); m = platte(form, z1 - z0, f if nah() else 0, 'stein', c, hart=30, unten=not fern()).t(0, 0, z0); return wackel(m, 0.005, 6, seed) if S.art == 'voll' else m


@modell('Portalbogen', 'Portal der Tiefe', 'Tore', 'EL_Portalbogen', ao=0.45, note='Runenbogen aus Keilsteinen: Runen pulsen, Schlussstein mit schwebendem Kristall')
def portalbogen(a):
    C = np.array([0, 1.22, 0]); z = je(voll=15, pc=15, q=11); w = np.linspace(0, 180, z + 1)
    for i in range(z):
        if i == z // 2: continue
        a += keilstein(1.99, 2.52, w[i] + 0.5, w[i + 1] - 0.5, -0.40, 0.40, 9000 + i, [NAVY, '#55607c', '#3e4862'][i % 3]).t(*C)
        m = np.radians((w[i] + w[i + 1]) / 2); r_ = rune(i, 0.24).r(0, 0, np.degrees(m) - 90).t(np.cos(m) * 2.26, 1.22 + np.sin(m) * 2.26, 0.402); a.teil(r_, (np.cos(m) * 2.26, 1.22 + np.sin(m) * 2.26, 0.402), pulst(0.10, 3 + i % 3, ph=i * 0.13))
    b = np.radians(np.linspace(0, 180, je(voll=61, pc=31, q=17)))
    for r, h in ((2.55, 0.05), (1.965, 0.04)):
        for z0 in (0.36, -0.36): a += rohr(np.stack([np.cos(b) * r, 1.22 + np.sin(b) * r, 0 * b + z0], 1), 1, 6, 'metall', MESSING, 0.85, quer=recht2d(h, 0.085, 0.012 if S.art == 'voll' else 0), up=(0, 0, 1), runde=False)
    a += bolzen([((np.cos(q) * 2.58, 1.22 + np.sin(q) * 2.58, s * 0.36), (np.cos(q), np.sin(q), 0)) for q in b[2:-2:je(voll=3, pc=3, q=9)] for s in (1, -1)], 0.018, MESSING)
    k = platte(np.array([[-0.20, 1.90], [0.20, 1.90], [0.33, 2.74], [0.16, 2.92], [-0.16, 2.92], [-0.33, 2.74]]), 1.0, 0.025 if S.art == 'voll' else 0.015 if S.art == 'pc' else 0, 'stein', '#5a6684').t(0, 1.22, -0.5); a += k
    a += platte(np.array([[-0.13, 2.02], [0.13, 2.02], [0.22, 2.70], [0.10, 2.82], [-0.10, 2.82], [-0.22, 2.70]]), 0.04, 0.006 if S.art == 'voll' else 0, 'metall', MESSING, 0.9).t(0, 1.22, 0.50); a += juwel(0.095, 0.16, 'aqua', AQ2, 0.05).t(0, 3.64, 0.54)
    kr = stab(0.085, 0.30, 9040, 'aqua', (AQT, AQ, AQ2)) + stab(0.085, 0.16, 9041, 'aqua', (AQT, AQ, AQ2)).r(180, 0, 0); a.teil(kr.t(0, 4.27, 0), (0, 4.27, 0), Motion('starr', spin=1, bob=0.05, bob_c=2)); a += dreh([(0.17, 4.13), (0.13, 4.17), (0.08, 4.18), (0.06, 4.14)], 20, 'metall', MESSING, 0.9)
    for s in (-1, 1):
        x = s * 2.33
        a += fels((0.62, 0.17, 0.62), 9050 + s, 9, NAVY, FELS2, 0.05, 1.6, schnitt=(0.92, 1.08), schief=0.05).t(x, 0.10, 0); a += quader(0.98, 0.13, 1.08, 'stein', 0.03, 0, '#55607c').t(x, 0.30, 0)
        for i, (y0, y1, b_) in enumerate(((0.36, 0.78, 0.86), (0.78, 1.10, 0.82))): a += wackel(quader(b_, y1 - y0 - 0.012, 0.92, 'stein', 0.03, 0, [NAVY, '#3e4862'][i], lf=True), 0.004, 6, 9060 + i).t(x, (y0 + y1) / 2, 0)
        a += quader(1.0, 0.14, 1.06, 'stein', 0.035, 0, '#55607c').t(x, 1.165, 0); a += leiste(1.03, 0.030, 1.09, MESSING).t(x, 1.09, 0) + leiste(1.01, 0.028, 1.11, MESSING).t(x, 0.372, 0)
        a += tafel(0.40, 0.56, 0.035, '#262c3e', MESSING, 0.17).t(x, 0.73, 0.46); a += juwel(0.05, 0.085, 'aqua', AQ2, 0.03).t(x, 0.73, 0.50)
        L = [(s * 2.86, 0.05, 0.22, 0.10, 0.92, 9, 90 * s), (s * 2.74, 0.02, 0.46, 0.075, 0.62, 20, 45 * s), (s * 2.92, 0.02, -0.08, 0.075, 0.66, 22, 110 * s), (s * 2.55, 0.02, 0.62, 0.05, 0.36, 28, 12 * s), (s * 2.98, 0.02, 0.44, 0.045, 0.34, 36, 70 * s)]; a += druse(L[:je(voll=5, pc=5, q=4)], 9070 + s)
    funken(a, [(-2.75, 1.3, 0.3), (2.75, 1.4, 0.2), (-2.6, 2.6, 0.5), (2.6, 2.5, 0.5)], gr=0.018, h=0.7, seed=90)


def schlaegel(s=0.5):
    """Schlägel und Eisen gekreuzt, Vorderseite +z."""
    m = M()
    for k, dre in ((0, 42), (1, 138)):
        q = quader(s * 1.25, s * 0.075, s * 0.06, 'eiche', 0.006, 0, HOLZ2); kopf = quader(s * 0.13, s * 0.42, s * 0.12, 'eisen', 0.008, 1, EIS3, g=0.5) if k == 0 else platte(np.array([[-.05, -.24], [.05, -.24], [.075, .02], [.03, .26], [-.03, .26], [-.075, .02]]) * s, s * 0.10, 0.004 if S.art == 'voll' else 0, 'eisen', EIS3, 0.5).t(0, 0, -s * 0.05); m = m + (q + kopf.t(s * 0.50, 0, 0) + beschlag((s * 0.40, 0, 0), (1, 0, 0), s * .075, s * .06, s * .05, MESSING, 0.005, False)).r(0, 0, dre).t(0, 0, 0.01 + 0.035 * k)
    return m


def laterne():
    """Kleine Hängelaterne, Haken oben im Ursprung."""
    n = voll_(je(voll=16, pc=8, q=6)); m = glied(0.09, 0.05, 0.006, EIS3).t(0, 0.045, 0) + dreh([(0, 0.0), (0.03, -0.005), (0.085, -0.055), (0.09, -0.07), (0, -0.07)], n, 'eisen', EIS2, hart=30) + dreh([(0, -0.25), (0.085, -0.25), (0.09, -0.235), (0.075, -0.225), (0, -0.225)], n, 'eisen', EIS2, hart=30); m = m + dreh([(0.055, -0.225), (0.062, -0.15), (0.055, -0.07)], n, 'weiss', '#ffd890', hart=180).stoff('licht')
    return m + (sum((rohr([(np.cos(t) * 0.075, -0.235, np.sin(t) * 0.075), (np.cos(t) * 0.075, -0.06, np.sin(t) * 0.075)], 0.006, voll_(5), 'eisen', EIS3) for t in np.arange(4) * TAU / 4 + 0.4), M()) if nah() else M())


@modell('Mundloch', 'Mundloch', 'Tore', 'CK_ArchGothic', ao=0.4, note='Gemauerter Eingangsbogen der Grube mit Schlägel und Eisen und zwei Laternen')
def mundloch(a):
    r = 1.13; ya = 2.02; f = ['#8c8494', '#7a7690', '#9c94a0', '#6a6a84']
    for s in (-1, 1):
        y = 0.0; h_ = [0.42, 0.34, 0.38, 0.30, 0.36, 0.22]
        for i, h in enumerate(h_): b = 0.40 if i % 2 else 0.33; a += wackel(quader(b, h - 0.014, 0.42, 'stein', 0.028, 0, f[(i + (s > 0)) % 4], lf=S.art == 'pc'), 0.006, 6, 9100 + i).t(s * (r + b / 2 + 0.02), y + h / 2, -0.12); y += h
        a += fels((0.27, 0.12, 0.30), 9110 + s, 8, NAVY, FELS2, 0.08, 1.8, True).t(s * 1.33, 0.04, -0.08)
    z = je(voll=11, pc=11, q=9); w = np.linspace(0, 180, z + 1)
    for i in range(z): a += keilstein(r, r + (0.36 if i % 2 else 0.42), w[i] + 0.6, w[i + 1] - 0.6, -0.34, 0.10 + (0.03 if i == z // 2 else 0), 9120 + i, f[i % 4], 0.024).t(0, ya, 0)
    b = np.radians(np.linspace(0, 180, je(voll=41, pc=17, q=11))); a += rohr(np.stack([np.cos(b) * (r - 0.012), ya + np.sin(b) * (r - 0.012), 0 * b - 0.02], 1), 1, 6, 'eisen', EIS, 0.4, quer=recht2d(0.02, 0.10), up=(0, 0, 1), runde=False)
    a += kante((-1.42, 3.62, 0.02), (1.42, 3.62, 0.02), 0.20, 0.20, HOLZ) + sum((beschlag((s * 1.05, 3.62, 0.02), (1, 0, 0), 0.20, 0.20, 0.07) for s in (-1, 1)), M()); a += schlaegel(0.52).t(0, 3.62, 0.14)
    for s in (-1, 1): a.teil(laterne().t(s * 1.24, 3.42, 0.10), (s * 1.24, 3.50, 0.10), pendelt(5, 3, (0, 0, 1), ph=0.2 * s))


@modell('Grubentor', 'Grubentor', 'Tore', 'CK_DoorsGothicArch', ao=0.3, note='Doppeltor aus schweren Bohlen mit Langbändern und Ringen')
def grubentor(a):
    R = 1.135; ya = 2.03; hoch_ = lambda x: ya + np.sqrt(max(0.0, R * R - x * x)); n = 7; b = R / n; g = np.random.default_rng(92)
    for s in (-1, 1):
        for i in range(n):
            x0, x1 = 0.008 + i * b, (i + 1) * b - 0.006; k = je(voll=4, pc=2, q=1); xs = np.linspace(x0, x1, k + 1); P = [(s * x0, 0.015 + g.uniform(0, .015)), (s * x1, 0.015 + g.uniform(0, .015))] + [(s * x, hoch_(min(x, R * 0.9995))) for x in xs[::-1]]; bo = platte(np.array(P)[:, ::-1] * [1, -1], 0.085, 0.010 if S.art == 'voll' else 0, 'altholz' if i % 3 == 1 else 'eiche', [HOLZ, ALTH, DUNKEL][i % 3]); a += bo.r(0, 0, 90).t(0, 0, -0.045 + g.uniform(-.006, .006))
        for y in (0.42, 1.25, 2.02):
            l = 0.98
            for z in (0.042, -0.058): a += platte(np.array([[0.10, -0.035], [l - 0.10, -0.05], [l, -0.05], [l, 0.05], [l - 0.10, 0.05], [0.10, 0.035], [0.02, 0.0]]) * [s, 1], 0.016, 0.003 if S.art == 'voll' else 0, 'eisen', EIS, 0.35).t(s * 0.12, y, z)
            a += bolzen([((s * x, y, 0.058), (0, 0, 1)) for x in (0.28, 0.52, 0.76, 1.0)], 0.022, EIS3)
        q = np.linspace(0, TAU, je(voll=25, pc=11, q=8)); a += rohr(np.stack([s * 0.17 + np.cos(q) * 0.075, 1.02 + np.sin(q) * 0.075, 0 * q + 0.075], 1), 0.012, voll_(je(voll=10, pc=5, q=4)), 'metall', MESSING, 0.9, geschlossen=True) + dreh([(0, 0.03), (0.03, 0.022), (0.045, 0)], 14, 'metall', MESSING, 0.9).r(90, 0, 0).t(s * 0.17, 1.10, 0.04)


def _schale(n, c):
    q = np.linspace(0, np.pi / 2, je(voll=14, pc=6, q=4)); t = np.linspace(0, TAU, n + 1); T, Q = np.meshgrid(t, q, indexing='ij'); V = np.stack([np.cos(T) * np.cos(Q) * 0.80, np.sin(T) * np.cos(Q) * 0.80, 0.07 - np.sin(Q) * 0.52], -1).reshape(-1, 3); F = bau._gitter(n + 1, len(q)); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ok = np.linalg.norm(fn, axis=1) > 1e-10; F, fn = F[ok], fn[ok]; F = F[:, ::-1] if fn[:, 2].sum() < 0 else F; m = wuerfeluv(V, normalen(V, F), F, 'kristall', 0.6, 0, c); m.C = m.C * (0.35 + 0.65 * np.clip((m.P[:, 2:] + 0.45) / 0.5, 0, 1)); return m


@modell('Geode', 'Amethystgeode', 'Kristalle', 'EL_Geode', ao=0.3, note='Aufgebrochene Druse: Kristallrasen in der Schale, der Herzkristall schwebt und dreht sich')
def geode(a):
    g = np.random.default_rng(93); C = np.array([0, 0.95, 0]); n = je(voll=64, pc=26, q=15); rr = 0.98
    def rand(th): return 1 + 0.045 * np.sin(5 * th + 1) + 0.035 * np.sin(9 * th + 2.2) + 0.02 * np.sin(17 * th)
    m_ = je(voll=22, pc=9, q=6); th = np.linspace(0, TAU, n + 1); ph = np.linspace(0, np.pi / 2, m_ + 1); T, Q = np.meshgrid(th, ph, indexing='ij'); X = np.cos(T) * np.cos(Q) * rand(T); Y = np.sin(T) * np.cos(Q) * rand(T); Z = -np.sin(Q) * 0.70 + 0.10; V = (np.stack([X, Y, Z], -1) * [rr, rr, 1]).reshape(-1, 3); V = V * (1 + (0.05 if nah() else 0.03) * rauschen(V, 5, 93, 3 if S.art == 'voll' else 1) * np.clip(np.sin(Q).ravel() * 3 + 0.2, 0, 1))[:, None]; P = V.reshape(n + 1, m_ + 1, 3); P[-1] = P[0]; V = P.reshape(-1, 3); F = bau._gitter(n + 1, m_ + 1); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ok = np.linalg.norm(fn, axis=1) > 1e-10; F = F[ok]; fn = fn[ok]; F = F[:, ::-1] if (fn * V[F[:, 0]]).sum() < 0 else F; a += wuerfeluv(V, normalen(V, F), F, 'stein', 0.6, 0, '#8a90a4').t(*C)
    ringe = [(1.0, 0.10, '#9aa2b8'), (0.955, 0.135, '#e8e2f0'), (0.90, 0.13, '#c8b0e0'), (0.86, 0.12, '#f4ecff'), (0.80, 0.06, '#8a60c0')]; PP, CC = [], []   # Bruchrand mit Achatringen
    for k, z, c in ringe: PP.append(np.stack([np.cos(th) * rand(th) * rr * k, np.sin(th) * rand(th) * rr * k, 0 * th + z], 1)); CC.append(np.repeat(lin(c)[None], n + 1, 0))
    W = np.array(PP).reshape(-1, 3); F = bau._gitter(len(ringe), n + 1); fn = np.cross(W[F[:, 1]] - W[F[:, 0]], W[F[:, 2]] - W[F[:, 0]]); F = np.where(fn[:, 2:] < 0, F[:, ::-1], F); a += M(W, normalen(W, F), uv('kristall', np.tile(th * 1.0, len(ringe)), np.repeat(np.linspace(0.05, 0.95, len(ringe)), n + 1), 0.1, 1.0, True), np.array(CC).reshape(-1, 3), None, F).t(*C); a += _schale(n, '#5a2ca8').t(*C)
    N = je(voll=170, pc=64, q=26); L = M()   # Kristallrasen, zeigt zur Mitte
    for i in range(N): d = np.sqrt((i + 0.6) / N) * 0.86; w = i * 2.39996; r = d * 0.95; z = 0.10 - 0.52 * np.sqrt(max(0, 1 - (d / 0.92) ** 2)); s = g.uniform(0.7, 1.35) * (170 / N) ** 0.30; ri = norm(np.array([[-np.cos(w) * d * 1.5, -np.sin(w) * d * 1.5, 0.9 - 0.3 * d]]))[0] + g.normal(0, 0.12, 3); L = L + stab(0.060 * s, g.uniform(0.12, 0.24) * s, 9300 + i, 'lila', [(LIT, LI, LI2), ('#5a2aa8', '#c07cff', '#ffe6ff'), ('#3a2a9a', '#8a6cf4', '#e0dcff')][i % 3], 6 if S.art == 'voll' else 5).mat(hoch((0, 0, 0), ri)).t(np.cos(w) * r, np.sin(w) * r, z)
    a += L.t(*C); h = stab(0.13, 0.36, 9390, 'lila', ('#8a4ae0', '#e8b8ff', '#ffffff')) + stab(0.13, 0.22, 9391, 'lila', ('#8a4ae0', '#e8b8ff', '#ffffff')).r(180, 0, 0); a.teil(h.t(0, 0.95, 0.02), (0, 0.95, 0.02), Motion('starr', spin=1, bob=0.04, bob_c=3))
    a.teil(sum((stab(0.025, 0.09, 9395 + i, 'lila', (LI, LI2, '#ffffff')).t(np.cos(i * TAU / 3) * 0.30, 0.95 + np.sin(i * TAU / 3) * 0.30, 0.08) for i in range(3)), M()), (0, 0.95, 0.08), dreht(-1, (0, 0, 1)))
    for i, (x, z, s) in enumerate(((-0.72, 0.42, 0.13), (0.70, 0.46, 0.11), (-0.30, 0.66, 0.08), (0.36, 0.72, 0.07), (0.90, 0.10, 0.12), (-0.92, 0.02, 0.13))): a += fels((s, s * 0.8, s * 0.9), 9400 + i, 8, NAVY, FELS2, 0.1, 1.8, True).t(x, 0.03, z)
    a += fels((0.62, 0.16, 0.42), 9420, 10, NAVY, FELS2, 0.07, 1.8).t(0, 0.02, -0.10); a += druse([(-0.62, 0.02, 0.50, 0.045, 0.24, 24, -40), (-0.50, 0.02, 0.58, 0.03, 0.15, 34, 10), (0.58, 0.02, 0.56, 0.04, 0.20, 28, 40)], 9430, 'lila', (LIT, LI, LI2)); funken(a, [(-0.4, 1.3, 0.4), (0.4, 1.5, 0.35), (0.2, 0.9, 0.5)], 'lila', '#ffe0ff', 0.012, 0.35, seed=94)


def _floez(a, seed, L=1.0):
    """Ein Meter Kohleflöz, Schauseite +Z, Band von y 0,45 bis 1,95; Fels darüber und darunter gehört zur Wand."""
    g = np.random.default_rng(seed); reihen = je(voll=5, pc=4, q=3, pcf=2, qf=2); H = np.linspace(0.45, 1.95, reihen + 1)
    for i in range(reihen):
        n = je(voll=6, pc=4, q=3, pcf=2, qf=2); b = g.uniform(0.7, 1.3, n); b = b / b.sum() * L; x = -L / 2
        for j, w in enumerate(b):
            h = H[i + 1] - H[i]; t = g.uniform(0.09, 0.17) * (0.75 if i in (0, reihen - 1) else 1.0); e = je(voll=9, pc=7, q=4, pcf=3, qf=2); bn = je(voll=0.12, pc=0.14, q=0.2, pcf=0.3, qf=0.4)
            with grob(voll='pc', pc='pcm', q='pcf', pcf='qf'): kx, ky = g.uniform(1.12, 1.42), g.uniform(1.10, 1.40); m = klotz((w / 2 * kx, h / 2 * ky, t), seed * 40 + i * 10 + j, e, KOHLE if (i + j) % 3 else '#4c4a5c', None, 0.07, 0.42, (0.74, 1.0), 0.01, 'kohle', bahn=bn, hell=0.6, tief=-2)
            m.G = np.full(len(m.P), 0.55); a += m.r(g.uniform(-8, 8), g.uniform(-9, 9), g.uniform(-13, 13)).t(x + w / 2 + (0 if j in (0, n - 1) else g.uniform(-.05, .05)), (H[i] + H[i + 1]) / 2 + g.uniform(-.055, .055), g.uniform(-0.05, 0.05)); x += w
    if nah():
        for i in range(je(voll=16, pc=6, q=2)): s = g.uniform(.03, .07); a += brocken_((s, s * .8, s), seed + 500 + i, 7).r(0, g.uniform(0, 360), 20).t(g.uniform(-.48, .48), 0.03, g.uniform(0.10, 0.42))
@modell('Floez_1', 'Kohleflöz 1', 'Gestein', None, stufen=2, ao=0.25, note='Ein Meter Flöz aus spiegelnden Kohlebänken; reiht sich an der Wand (Schauseite +Z)')
def floez1(a): _floez(a, 95)
@modell('Floez_2', 'Kohleflöz 2', 'Gestein', None, stufen=2, ao=0.25, note='Zweites Stück Flöz')
def floez2(a): _floez(a, 96)


@modell('Tropfsteinfalle', 'Lockerer Tropfstein', 'Fallen', None, stufen=2, ao=0.3, boden=False, note='Hängt an der Firste und stürzt herab; hängt vom Ursprung 1,7 m nach unten')
def tropfsteinfalle(a):
    a += fels((0.40, 0.12, 0.38), 9701, 11, FELS2, FELS, 0.09, 1.8, True, tief=-2).t(0, 0.0, 0); a += tropfstein(0.27, 1.72, 9702, ('#5c5066', '#a89498', '#f0e4dc'), -1, 0.13).t(0, 0.02, 0)
    for i, (x, z, r, h) in enumerate(((0.20, 0.10, 0.11, 0.80), (-0.19, 0.06, 0.10, 0.62), (0.02, 0.22, 0.09, 0.50), (0.05, -0.22, 0.09, 0.70), (-0.24, -0.12, 0.06, 0.34), (0.28, -0.08, 0.05, 0.30))[:je(voll=6, pc=6, q=4, pcf=3, qf=2)]): a += tropfstein(r, h, 9710 + i, ('#5c5066', '#a89498', '#f0e4dc'), -1).t(x, 0.03, z)


for _n, _s in (('1', 9801), ('2', 9833)):
    @modell(f'Rundholz_{_n}', f'Rundholz {_n}', 'Ausbau', 'pits', stufen=2, ao=0.05, boden=False, note='Ein Meter Stempelholz, Halbmesser 0,1, längs y, Mitte im Ursprung; für Schwellen, Geländer und Brückenbalken')
    def rundholz(a, s=_s): a += stempel((0, -0.5, 0), (0, 0.5, 0), 0.1, 0.1, HOLZ if s == 9801 else HOLZ2, s, 0.0, risse=3, rinde=0.5, n=je(voll=30, pc=9, q=7, pcf=5, qf=4), seg=je(voll=22, pc=2, q=1, pcf=1, qf=1))


@modell('Haengeseil', 'Hängeseil', 'Ausbau', None, stufen=2, ao=0.0, boden=False, note='Ein Meter gedrehtes Seil, Mitte im Ursprung; hält Lampen und Ketten unter der Firste')
def haengeseil(a): a += seil([(0, y, 0) for y in np.linspace(-0.5, 0.5, je(voll=30, pc=2, q=2, pcf=2, qf=2))], 0.013, n=je(voll=14, pc=5, q=4, pcf=3, qf=3))


@modell('Deckenhaken', 'Deckenhaken', 'Ausbau', None, stufen=2, ao=0.05, boden=False, note='Eiserner Haken mit Platte; Ursprung an der Firste, Öse bei y −0,16')
def deckenhaken(a):
    a += zylinder(0.055, 0.02, je(voll=24, pc=8, q=6, pcf=5, qf=4), 'eisen', EIS2).t(0, -0.01, 0) if 'zylinder' in globals() else kante((-0.05, -0.01, 0), (0.05, -0.01, 0), 0.10, 0.02, EIS2, (0, 0, 1), 0.004, 'eisen')
    a += glied(0.13, 0.075, 0.012, EIS3).t(0, -0.095, 0)

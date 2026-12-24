"""Gebeine und Gräber: Mammutschädel, Riesenrippen, Riesenschädel, Eisgrab, Grabstein und Sarkophag."""
from m_siegel import *
import sdf as D
KN = ['#6f6256', '#b8a688', '#e8dcc0', '#fffaf0']; HORN = ['#4a3a34', '#8a6a50', '#caa87c', '#f4e6c8']


def kette_(P, L, k=0.05):
    d = None
    for a, b in zip(L[:-1], L[1:]): q = D.cone(P, A3(*a[:3]), A3(*b[:3]), a[3], b[3]); d = q if d is None else D.smin(d, q, k)
    return d


def formteil(f, lo, hi, vox, tris, stoff='knochen', c=None, pc=0.12, q=0.035):
    """Organische Form aus einem Abstandsfeld in allen Stufen."""
    return sdfteil(f, A3(*lo), A3(*hi), je(voll=vox, pc=vox * 1.9, q=vox * 2.8, pcf=vox * 3.2, qf=vox * 3.6), stoff, c, int(tris * je(voll=1, pc=pc, q=1, pcf=1, qf=1)), skal=0.7, leicht=je(voll=1, pc=1, q=q, pcf=0.014, qf=0.008))


def knochenton(m, seed=1, farben=KN, f=2.2, hohl=None, hell=0.0):
    """Knochen einfärben: Oberseiten bleich, Unterseiten und Höhlen dunkel, feine Risse."""
    n = rauschen(m.P, f, seed, 3); t = 0.52 + hell + 0.24 * m.N[:, 1] + 0.26 * n; C = rampe(farben, np.clip(t, 0, 1))
    if S.art in ('voll', 'pc'): q = np.abs(rauschen(m.P * [1, 0.55, 1], f * 1.1, seed + 7, 3)); r = np.clip(1 - q / (0.028 if S.art == 'voll' else 0.02), 0, 1) * (rauschen(m.P, f * 0.6, seed + 11, 1) > -0.1); C = C * (1 - 0.55 * r)[:, None]
    if hohl is not None: h = np.clip(hohl(m.P), 0, 1)[:, None]; C = C * (1 - h) + C * lin('#5a4c5c') * h
    m = m.kopie(); m.C = np.clip(C * (m.C if m.C.max() > 1.01 else 1), 0, 1); return m


def schneepolster(m, mh=0.55, dick=0.05, seed=1, f=2.4, steil=3.2, frei=None):
    """Schnee, der auf den Oberseiten einer beliebigen Form liegt: folgt der Fläche und läuft zu den Rändern dünn aus."""
    u, inv = np.unique(np.round(m.P * 4e3).astype(int), axis=0, return_inverse=True); inv = inv.reshape(-1); Z = np.zeros((len(u), 3)); np.add.at(Z, inv, m.N); Z = norm(Z); R = np.zeros((len(u), 3)); R[inv] = m.P; w = np.clip((Z[:, 1] - mh + 0.36 * rauschen(R, f, seed, 2)) * steil, 0, 1); w = w if frei is None else w * (1 - np.clip(frei(R), 0, 1)); m = m.kopie(); k = np.clip(w[inv] * 1.2, 0, 1)[:, None]; m.C = m.C * (1 - k) + rampe(SCHNEE, 0.45 + 0.5 * np.clip(m.N[:, 1], 0, 1)) * k
    if fern(): return m
    F2 = inv[m.F]; s = (w[F2] > 0.25).all(1)
    if not s.any(): return m
    dk = dick * np.clip(w * 1.6 - 0.5, -0.3, 1) * (1 + 0.45 * rauschen(R, f * 3, seed + 9, 1)); Q = R + Z * dk[:, None]; i, iv = np.unique(F2[s], return_inverse=True); F = iv.reshape(-1, 3); N = norm(normalen(Q[i], F) * 0.7 + Z[i] * 0.3); return m + schneeton(M(Q[i], N, uv('schnee', Q[i][:, 0], Q[i][:, 2] + 7, 0.1, 0.45), None, None, F))


def ausschnitt(A, t0, t1, n): return A[np.unique(np.linspace(max(0, len(A) * t0), len(A) * t1 - (1 if t1 >= 1 else 0), n).astype(int))]


def zahn(h, r, krumm=0.12, n=12, c=KN):
    """Zahn, Wurzel bei y = 0, Spitze nach oben."""
    k = je(voll=8, pc=3, q=2, qf=1); m = rohr([(0, h * t, krumm * h * t * t) for t in np.linspace(0, 1, k + 1)], lambda t: r * (0.80 + 0.45 * np.sin(np.pi * min(1, t * 1.1 + 0.12)) * (1 - t)) * (1 - t ** 2.2) + 0.002, je(voll=n, pc=6, q=4) / max(S.q, 1e-6), 'knochen'); m.C = rampe(c, 0.45 + 0.55 * np.clip(m.P[:, 1] / h, 0, 1)); return m


def horn(P, r, seed=1, n=20, ringe=16, farben=HORN, spitz=0.05, tiefe=0.10):
    """Horn oder Stoßzahn mit Wachstumsringen."""
    A = spline(P, je(voll=12, pc=4, q=2, pcf=1, qf=1)); rf = lambda t: r * ((1 - t) ** 0.75 * (1 - spitz) + spitz) * (1 + (tiefe * (0.5 - abs((t * ringe) % 1 - 0.5)) * (1 - t) if S.art == 'voll' else 0)); m = rohr(A, rf, je(voll=n, pc=9, q=5, pcf=4, qf=4) / max(S.q, 1e-6), 'knochen'); s = np.linalg.norm(m.P[:, None] - A[None], axis=2).argmin(1) / (len(A) - 1); m.C = rampe(farben, np.clip(0.10 + 0.78 * s + 0.12 * np.sin(s * ringe * TAU) * (1 - s) + 0.14 * m.N[:, 1] + 0.12 * rauschen(m.P, 3, seed, 2), 0, 1)); return m


def kasten(b, t, y0, h, reihen, feld, seed, farben=STEIN, **k):
    """Quaderwand ringsum auf einem Rechteck b × t."""
    k = {'vor': 0.012, 'fase': 0.022, 'tiefe': 0.035, **k}; return sum((steinhaut(gerade(d / 2 - 0.012, 0, y0), l - 0.02, h, reihen, feld, seed + w, farben, **k).r(0, w, 0) for w, l, d in ((0, b, t), (180, b, t), (90, t, b), (270, t, b))), M())
def brett(b, h, t, y, c=GOLD, stoff='metall', g=1.0, f=0.012): return quader(b, h, t, stoff, f, 0, c, g=g, bs=2, lf=S.art != 'q', skal=0.8, tl=je(voll=0.12, pc=1.4)).t(0, y + h / 2, 0)


# ------------------------------------------------------------------ Mammutschädel
@modell('Mammutschaedel', 'Mammutschädel', 'Gebeine', 'RF_Mammutschaedel', stufen=0, ao=0.45, note='Stoßzähne mit Wachstumsringen, Schnee, Zapfen und aufsteigende Lichter')
def mammut(a):
    auge = lambda P: 1 - np.clip(np.minimum(D.ellipsoid(np.c_[np.abs(P[:, 0]), P[:, 1:]], (0.50, 0.86, 0.30), (0.17, 0.15, 0.22)), D.ellipsoid(np.c_[np.abs(P[:, 0]), P[:, 1:]], (0.095, 1.05, 0.54), (0.115, 0.13, 0.28))) / 0.035, 0, 1)
    def f(P):
        s = P.copy(); s[:, 0] = np.abs(s[:, 0]); d = D.ellipsoid(P, (0, 0.96, -0.30), (0.60, 0.62, 0.60)); d = D.smin(d, D.ellipsoid(s, (0.13, 1.32, -0.30), (0.34, 0.36, 0.42)), 0.14); d = D.smin(d, kette_(s, [(0.10, 0.98, 0.15, 0.34), (0.17, 0.70, 0.48, 0.27), (0.27, 0.44, 0.80, 0.215), (0.37, 0.31, 1.02, 0.19)], 0.1), 0.13)
        d = D.smin(d, kette_(s, [(0.42, 0.86, 0.26, 0.10), (0.66, 0.66, 0.08, 0.075), (0.74, 0.56, -0.22, 0.068), (0.56, 0.60, -0.55, 0.09)], 0.04), 0.06); d = D.smin(d, D.ellipsoid(P, (0, 0.30, 0.15), (0.34, 0.30, 0.52)), 0.10); d = D.smin(d, D.ellipsoid(s, (0.30, 0.45, -0.62), (0.18, 0.22, 0.20)), 0.08)
        d = D.smax(d, -D.ellipsoid(s, (0.095, 1.05, 0.56), (0.115, 0.13, 0.30)), 0.05); d = D.smax(d, -D.ellipsoid(s, (0.50, 0.86, 0.30), (0.185, 0.165, 0.26)), 0.04); d = D.smax(d, -D.ellipsoid(s, (0.72, 1.02, -0.18), (0.17, 0.26, 0.28)), 0.08); d = D.smax(d, -D.cone(P, A3(0, 0.66, 0.80), A3(0, 0.30, 1.20), 0.05, 0.10), 0.06)
        r = rauschen(P, 4.5, 3, 3); return d + 0.010 * r - 0.012 * np.clip(np.sin(P[:, 0] * 9 + 3 * r) * np.clip(P[:, 1] - 1.2, 0, 1), 0, 1) + 0.018 * np.clip(1 - np.abs(rauschen(P, 2.0, 21, 2)) / 0.035, 0, 1) * (P[:, 1] > 0.75)
    m = knochenton(formteil(f, (-0.9, -0.1, -1.05), (0.9, 1.78, 1.32), 0.017, 30000, pc=0.12, q=0.034), 5, hohl=auge); a += schneepolster(m, 0.52, 0.060, 401, 1.8, frei=lambda P: (P[:, 2] > 0.02) & (P[:, 1] < 1.30))
    for s in (-1, 1): a += horn([(s * 0.36, 0.32, 0.92), (s * 0.55, 0.17, 1.38), (s * 0.92, 0.14, 1.90), (s * 1.20, 0.36, 2.36), (s * 1.19, 0.76, 2.60), (s * 0.94, 1.10, 2.62)], 0.150, 7 + s, 24, 34, ['#7a5a40', '#c89a68', '#ecdab4', '#fffaf0'], 0.06, 0.05); a += schneelauf([(s * 0.62, 0.30, 1.50), (s * 0.92, 0.26, 1.90), (s * 1.14, 0.42, 2.26)], 0.085, 0.06, 403 + s)
    if nah():   # Backenzähne mit Schmelzfalten, Zapfen am Jochbogen
        for s in (-1, 1): a += sum((quader(0.13, 0.10, 0.030, 'knochen', 0.012, 0, '#f2e6c8', lf=True).t(s * 0.17, 0.02, 0.22 + 0.042 * i) for i in range(je(voll=9, pc=6, q=2))), M()); a += zapfenreihe((s * 0.70, 0.55, 0.02), (s * 0.70, 0.52, -0.40), 8, (0.06, 0.26), 0.022, 405 + s); a += zapfenreihe((s * 0.12, 0.98, 0.52), (s * 0.24, 0.90, 0.50), 4, (0.06, 0.18), 0.016, 407 + s)
    a += rundhaube(1.0, 0.17, 411, 0.10, 0.06, 56, 8, oval=0.95, wild=0.4).t(0, -0.05, -0.05); a += rundhaube(0.46, 0.13, 412, 0.08, 0.05, 34, 5).t(0.80, -0.05, 1.66) + rundhaube(0.42, 0.11, 413, 0.08, 0.05, 34, 5).t(-0.82, -0.05, 1.62); a += druse([(0.80, -0.62, 0.07, 0.62, 14), (0.95, -0.48, 0.05, 0.42, 20), (0.66, -0.80, 0.05, 0.38, 18), (-0.86, 0.42, 0.06, 0.40, 18), (-0.98, 0.30, 0.04, 0.26, 26)], seed=415).t(0, 0.02, 0)
    for k in range(2): funken(a, [(0.5 * (-1) ** (i + k), 0.75 + 0.1 * i, 0.35 + 0.12 * i) for i in range(4)], 1.0, 2 + k, 0.016, ph=0.4 * k)


# ------------------------------------------------------------------ Riesenrippen
@modell('Riesenrippen', 'Riesenrippen', 'Gebeine', 'RF_Riesenrippen', stufen=0, ao=0.6, note='Wirbel mit Dornfortsätzen, elf Rippenpaare unter Schnee, Zapfen und aufsteigende Lichter')
def rippen(a):
    g = np.random.default_rng(421)
    def w(P):
        s = P.copy(); s[:, 2] = np.abs(s[:, 2]); d = D.cone(P, A3(-0.19, 0.30, 0), A3(0.19, 0.30, 0), 0.23, 0.23); d = D.smax(d, np.abs(P[:, 0]) - 0.205, 0.04); d = d + 0.03 * np.clip(1 - np.abs(P[:, 0]) / 0.14, 0, 1); d = D.smin(d, D.cone(P, A3(-0.02, 0.50, 0), A3(-0.16, 0.92, 0), 0.085, 0.045, 1.0, 0.45, (1, 0.3, 0)), 0.07); d = D.smin(d, D.ellipsoid(P, (-0.17, 0.95, 0), (0.09, 0.07, 0.055)), 0.04)
        d = D.smin(d, D.cone(s, A3(0, 0.40, 0.14), A3(-0.06, 0.52, 0.50), 0.09, 0.06), 0.07); d = D.smin(d, D.sphere(s, (-0.06, 0.53, 0.52), 0.08), 0.04); d = D.smin(d, D.cone(s, A3(0.10, 0.50, 0.10), A3(0.26, 0.56, 0.13), 0.065, 0.045), 0.04); return d + 0.010 * rauschen(P, 6, 5, 2)
    W = [formteil(w, (-0.34, 0.0, -0.66), (0.34, 1.08, 0.66), 0.018, 2600, pc=0.10, q=0.045)]; N = 12; kn = M()
    for i in range(N):
        x = -4.95 + 9.9 * i / (N - 1); s = 0.80 + 0.42 * np.sin(np.pi * (i + 0.6) / N); m = W[0].kopie(); m = m.s_(1.28 if s > 1 else 1.18, s, s).r(g.uniform(-5, 5), g.uniform(-3, 3), 0).t(x, -0.02 + 0.10 * np.sin(i * 0.6), 0); kn = kn + knochenton(m, 422 + i, f=1.6)
    a += schneepolster(kn, 0.66, 0.06, 431)
    Q = [(np.cos(t) * 1.0, np.sin(t) * 0.62) for t in np.linspace(0, TAU, je(voll=13, pc=7, q=5) + 1)[:-1]]; n = 11; eis = M(); rp = M()
    for i in range(n):
        x = -4.55 + 9.1 * i / (n - 1); s = 0.66 + 0.36 * np.sin(np.pi * (i + 0.9) / (n + 0.8)); neig = 0.55 * (i / (n - 1) - 0.5)
        for z in (-1, 1):
            ab = {(2, 1): 0.62, (8, -1): 0.70, (5, 1): 0.84}.get((i, z), 1.0); P = A3((x, 0.42, z * 0.30), (x + 0.04, 0.34, z * 1.05), (x + 0.10 + neig * 0.4, 0.62, z * 2.05), (x + 0.18 + neig, 1.38, z * 2.92), (x + 0.22 + neig, 2.20, z * 3.10), (x + 0.24 + neig * 0.8, 2.92, z * 2.72), (x + 0.24 + neig * 0.6, 3.22, z * 2.20)) * [1, 1, 1]; P[:, 1] = 0.42 + (P[:, 1] - 0.42) * s; P[1:, 2] *= 0.76 + 0.21 * s; P[1:] += g.normal(0, 0.03, (6, 3)); A = spline(P, je(voll=6, pc=2, q=1)); L_ = max(3, int(len(A) * ab)); A = A[:L_]
            r = 0.175 * (0.75 + 0.35 * s); m = rohr(A, lambda t: r * (1.18 - 0.35 * t - (0.55 * max(0, t - 0.72) / 0.28 if ab == 1 else 0.0) + (0.25 * max(0, 0.10 - t) / 0.10)), quer=Q, stoff='knochen', up=(1, 0, 0.001)); rp = rp + knochenton(m, 441 + i, f=1.3)
            if ab < 1: e = A[-1]; rp = rp + sum((zahn(0.20 * g.uniform(0.6, 1.2), 0.045).r(g.uniform(-20, 20), 0, g.uniform(-20, 20)).t(*(e + g.normal(0, 0.05, 3) - [0, 0.04, 0])) for _ in range(je(voll=6, pc=3, q=1))), M())
            rp = rp + schneelauf(ausschnitt(A, 0.12, 0.50, 5) + [0, r * 0.52, 0], r * 0.85, r * 0.55, 451 + i * 2 + z, 3, 0.3, 0.5)
            if ab == 1: rp = rp + schneelauf(ausschnitt(A, 0.80, 1.0, 3) + [0, r * 0.36, 0], r * 0.55, r * 0.55, 471 + i * 2 + z, 3, 0.3, 0.5)
            if S.art != 'q':
                for j in range(je(voll=5, pc=2)): q = A[min(len(A) - 1, int(len(A) * g.uniform(0.66, 0.96)))]; eis = eis + zapfen(g.uniform(0.12, 0.52) * s, 0.032, int(g.integers(1e6))).t(*(q - [0, r * 0.5, 0]))
    a += rp; a += eis; a += _breit(rundhaube(1.0, 0.20, 481, 0.05, 0.04, 90, 9, wild=0.5), 5.1, 1.0, 1.55).t(0, -0.06, 0)
    for i, (x, z, r) in enumerate(((-3.4, 2.75, 0.62), (0.6, -2.68, 0.70), (3.2, 2.70, 0.58), (-1.4, -2.75, 0.52), (4.4, -2.3, 0.50), (1.4, 2.80, 0.46))): a += rundhaube(r, r * 0.24, 485 + i, 0.08, 0.04, 34, 5, wild=0.4, oval=0.8).t(x, -0.05, z)
    a += druse([(-3.0, 1.0, 0.10, 0.85, 10), (-2.8, 1.2, 0.07, 0.55, 18), (-3.2, 1.15, 0.06, 0.42, 20), (2.2, -1.1, 0.11, 0.95, 10), (2.45, -1.2, 0.07, 0.60, 16), (2.05, -1.35, 0.06, 0.45, 22), (0.6, 1.4, 0.06, 0.45, 14)], seed=491).t(0, 0.02, 0)
    for k in range(3): funken(a, [(-3.6 + 3.2 * k + 0.8 * np.sin(i * 2.4), 0.7 + 0.15 * i, 1.2 * np.cos(i * 2.4)) for i in range(5)], 1.8, 2, 0.024, ph=k / 3)


def _breit(m, x, y, z): m = m.s_(x, y, z); m.U = uv('schnee', m.P[:, 0], m.P[:, 2] + 9, 0.2, 0.35); return m


# ------------------------------------------------------------------ Riesenschädel
@modell('Riesenschaedel', 'Riesenschädel', 'Gebeine', 'RF_Riesenschaedel', stufen=0, ao=0.6, note='Augenhöhlen glimmen, geringelte Hörner, Zahnreihen, Eis wächst aus dem Bruch im Schädeldach')
def riesenschaedel(a):
    hz_ = lambda P: 1 - np.clip(np.minimum(D.ellipsoid(np.c_[np.abs(P[:, 0]), P[:, 1:]], (0.50, 1.52, 1.00), (0.34, 0.30, 0.60)), D.cone(np.c_[np.abs(P[:, 0]), P[:, 1:]], A3(0.02, 1.30, 1.36), A3(0.13, 1.05, 1.34), 0.07, 0.12)) / 0.05, 0, 1)
    def f(P):
        s = P.copy(); s[:, 0] = np.abs(s[:, 0]); d = D.ellipsoid(P, (0, 1.88, -0.46), (1.08, 1.04, 1.20)); d = D.smin(d, kette_(s, [(0, 1.98, 0.70, 0.25), (0.48, 2.10, 0.72, 0.27), (0.98, 1.92, 0.30, 0.24)], 0.1), 0.14); d = D.smin(d, kette_(s, [(0.98, 1.84, 0.25, 0.20), (0.95, 1.30, 0.58, 0.23), (0.56, 0.98, 0.95, 0.24)], 0.1), 0.12); d = D.smin(d, D.ellipsoid(P, (0, 0.98, 0.74), (0.60, 0.40, 0.62)), 0.14); d = D.smin(d, D.cone(P, A3(0, 1.88, 0.86), A3(0, 1.46, 1.16), 0.17, 0.12), 0.08); d = D.smin(d, kette_(s, [(0.98, 1.38, 0.52, 0.13), (1.14, 1.32, 0.05, 0.10), (1.02, 1.36, -0.42, 0.13)], 0.05), 0.07)
        d = D.smax(d, -D.ellipsoid(s, (0.50, 1.52, 1.02), (0.33, 0.29, 0.56)), 0.06); d = D.smax(d, -D.cone(s, A3(0.02, 1.32, 1.42), A3(0.13, 1.06, 1.36), 0.06, 0.12), 0.04); d = D.smax(d, -D.ellipsoid(s, (1.22, 1.72, 0.02), (0.24, 0.32, 0.36)), 0.10); d = D.smax(d, -D.ellipsoid(P, (0, 0.62, 0.55), (0.42, 0.20, 0.72)), 0.05); d = D.smax(d, -D.ellipsoid(P, (-0.42, 2.86, -0.25), (0.30, 0.26, 0.36)), 0.03)
        for k in range(6): d = d + 0.014 * np.exp(-((s[:, 0] - 0.06 - 0.115 * k) / 0.022) ** 2) * np.clip((P[:, 2] - 0.65) * 3, 0, 1) * np.clip(1 - np.abs(P[:, 1] - 0.80) / 0.22, 0, 1)
        u = kette_(s, [(0.96, 1.22, -0.18, 0.14), (0.93, 0.48, -0.02, 0.20), (0.68, 0.22, 0.70, 0.20), (0.34, 0.17, 1.14, 0.21), (0, 0.17, 1.26, 0.22)], 0.10); u = D.smin(u, D.ellipsoid(P, (0, 0.10, 1.34), (0.26, 0.20, 0.18)), 0.08); d = D.smin(d, u, 0.03); r = rauschen(P, 3.2, 3, 3); return d + 0.018 * r + 0.026 * np.clip(1 - np.abs(rauschen(P, 1.3, 23, 2)) / 0.030, 0, 1) * (P[:, 1] > 1.9)
    m = knochenton(formteil(f, (-1.42, -0.16, -1.72), (1.42, 3.05, 1.68), 0.027, 40000, pc=0.085, q=0.028), 505, f=1.3, hohl=hz_); a += schneepolster(m, 0.66, 0.11, 501, 1.5)
    for s in (-1, 1):
        a += horn([(s * 0.86, 2.30, -0.30), (s * 1.42, 2.48, -0.36), (s * 1.98, 2.76, -0.50), (s * 2.28, 3.18, -0.56), (s * 2.18, 3.68, -0.40)], 0.27, 503 + s, 26, 26, tiefe=0.12); a += dreh([(0.29, -0.09), (0.33, -0.05), (0.31, 0.0), (0.335, 0.05), (0.28, 0.10)], N8(je(voll=40, pc=16, q=8)), 'metall', GOLD, 1.0, hart=40, laengs=False).r(0, 0, -s * 72).t(s * 1.22, 2.42, -0.33); a += schneelauf([(s * 1.36, 2.70, -0.35), (s * 1.66, 2.82, -0.42), (s * 1.96, 2.97, -0.50)], 0.17, 0.11, 507 + s)
        if nah(): a += zapfenreihe((s * 1.14, 1.24, 0.22), (s * 1.10, 1.26, -0.34), 9, (0.10, 0.46), 0.035, 509 + s) + zapfenreihe((s * 0.26, 1.80, 1.02), (s * 0.78, 1.78, 0.90), 7, (0.06, 0.20), 0.022, 511 + s)
    for i in range(12):   # obere und untere Zahnreihe, zwei Hauer
        t = (i - 5.5) / 5.5; x = 0.56 * t; z = 1.26 - 0.42 * abs(t) ** 2.2; hau = i in (2, 9); a += zahn(0.21 * (1.35 if hau else 1), 0.050 * (1.2 if hau else 1)).r(180, 0, 0).t(x, 0.78, z)
        if i % 2 == 0 or S.art != 'q': x = 0.62 * t; z = 1.34 - 0.48 * abs(t) ** 2.2; gr = i in (1, 10); a += zahn(0.17 if not gr else 0.46, 0.052 if not gr else 0.085, -0.25 if gr else 0.05).t(x * (1.02 if gr else 1), 0.30, z)
    a += druse([(0, 0, 0.12, 0.72, 0), (0.16, 0.08, 0.08, 0.50, 16), (-0.15, 0.10, 0.085, 0.55, 14), (0.02, -0.18, 0.075, 0.46, 16), (-0.12, -0.14, 0.055, 0.34, 26), (0.17, -0.10, 0.05, 0.30, 28)], seed=513).r(-8, 0, 10).t(-0.42, 2.66, -0.25); a += druse([(1.35, 0.95, 0.13, 0.95, 12), (1.58, 0.75, 0.09, 0.62, 20), (1.20, 1.18, 0.08, 0.52, 22), (-1.45, 0.65, 0.11, 0.70, 14), (-1.62, 0.45, 0.07, 0.44, 24)], seed=515).t(0, -0.02, 0)
    a += _breit(rundhaube(1.0, 0.22, 517, 0.06, 0.04, 72, 8, wild=0.4), 1.72, 1.0, 1.60).t(0, -0.10, -0.25); a += rundhaube(0.55, 0.14, 518, 0.06, 0.04, 34, 5).t(0.85, -0.10, 1.05) + rundhaube(0.48, 0.13, 519, 0.06, 0.04, 34, 5).t(-0.95, -0.10, 1.10); L = M()
    for s in (-1, 1):
        k = doppelkristall(0.105, 0.17, 0.15, 521 + s, 'aqua', farbe=['#25a6dc', '#74ecff', '#d8fdff', '#ffffff']); fl = dreh(spline([(0, -0.02), (0.085, 0.05), (0.095, 0.14), (0.050, 0.30), (0, 0.46)], je(voll=5, pc=2, q=1)), N8(je(voll=16, pc=8, q=5)), 'metall', '#8ff0ff', hart=180, mod=(lambda th, y: 1 + 0.10 * np.sin(5 * th + 9 * y)) if S.art == 'voll' else None).stoff('aqua').verlauf('#dcffff', '#28b0e8'); L = L + k.t(s * 0.50, 1.46, 0.84) + fl.s_(1.25).r(-14, 0, s * 5).t(s * 0.50, 1.44, 0.92)
    for s in (-1, 1): k = (np.sign(L.P[:, 0]) == s)[L.F].all(1); u, inv = np.unique(L.F[k], return_inverse=True); a.teil(M(L.P[u], L.N[u], L.U[u], L.C[u], L.G[u], inv.reshape(-1, 3), L.K[k]), (s * 0.50, 1.44, 0.82), Motion('flackern', smin=0.88, smax=1.12, s_c=18 + 2 * s, sy=1.5, ph=0.2 * s))
    a.licht.append((0, 1.5, 1.1)); funken(a, [(-0.42 + 0.12 * np.sin(i * 2.4), 2.95 + 0.05 * i, -0.25 + 0.12 * np.cos(i * 2.4)) for i in range(5)], 0.7, 3, 0.022); funken(a, [(0.5 * (-1) ** i, 1.75 + 0.06 * i, 1.12) for i in range(4)], 0.8, 2, 0.020, ph=0.5)


# ------------------------------------------------------------------ Eisgrab
def eisblock(h, seed, ecken=12, schnitt=(0.80, 0.98)): m = fels(h, seed, je(voll=ecken, pc=max(9, ecken - 3), q=max(6, ecken - 7)), '#d8f6ff', '#9fdcf4', schnitt=schnitt, schief=0.16, stoff='eis', mat='eis', fase=0.06, hell=0.45, rau=0.03, flach=0.0); m.C = np.clip(rampe(EISB, 0.30 + 0.30 * np.clip((m.P[:, 1] / h[1] + 1) / 2, 0, 1) + 0.16 * m.N[:, 1] + 0.18 * rauschen(m.P, 2.2, seed, 2)) * (0.55 + 0.6 * m.C), 0, 1); return m


@modell('Eisgrab', 'Eingefrorener Ritter', 'Gebeine', 'RF_Eisgrab', stufen=0, ao=0.45, note='Ritter auf sein Schwert gestützt, halb im Eisblock; sein Amulett glimmt noch', misch=1)
def eisgrab(a):
    a += stufe(1.28, 1.26, 0, 0.24, 1, 2, 531, STEIN); a += sims([(1.26, 0.23), (1.28, 0.25), (1.28, 0.30), (1.24, 0.34), (0.7, 0.345)], 8, HELLST[1], skal=0.6); a += goldsims(1.08, 0.37, 0.05, 0.03); a += stufe(1.06, 1.02, 0.39, 0.56, 1, 2, 533, DUNKELST); a += sims([(1.02, 0.55), (1.05, 0.57), (1.05, 0.61), (1.0, 0.65), (0.2, 0.655)], 8, HELLST[0], skal=0.6); a += schneering(1.0, 1.27, 0.34, 0.08, 535) + schneering(0.62, 1.04, 0.65, 0.10, 536, voll_=0.8)
    a += eisblock((0.80, 0.98, 0.42), 541, 14, (0.96, 1.06)).t(0, 1.52, -0.34); a += eisblock((0.24, 0.74, 0.30), 543).r(0, 8, 3).t(0.62, 1.32, 0.02) + eisblock((0.23, 0.60, 0.28), 544).r(0, -10, -4).t(-0.62, 1.18, 0.04) + eisblock((0.42, 0.20, 0.24), 545, 10).t(0.03, 0.82, 0.34) + eisblock((0.18, 0.38, 0.16), 546, 9).r(0, 20, 8).t(0.42, 0.98, 0.34)
    def f(P):
        s = P.copy(); s[:, 0] = np.abs(s[:, 0]); d = D.ellipsoid(P, (0, 1.56, 0.12), (0.27, 0.32, 0.19)); d = D.smin(d, D.ellipsoid(s, (0.11, 1.66, 0.24), (0.14, 0.13, 0.09)), 0.05); d = D.smin(d, D.cone(P, A3(0, 1.32, 0.12), A3(0, 0.80, 0.14), 0.24, 0.33, 1.0, 0.8, (1, 0, 0)), 0.08); d = D.smin(d, D.cone(P, A3(0, 1.80, 0.12), A3(0, 1.94, 0.16), 0.11, 0.10), 0.05)   # Rumpf, Waffenrock, Hals
        ph = np.sin(np.arctan2(P[:, 0], P[:, 2] - 0.12) * 11); d = d - 0.016 * ph * np.clip((1.28 - P[:, 1]) * 4, 0, 1); d = D.smin(d, kette_(s, [(0.31, 1.78, 0.12, 0.125), (0.40, 1.52, 0.18, 0.092), (0.30, 1.38, 0.42, 0.080), (0.07, 1.42, 0.56, 0.070)], 0.03), 0.04); d = D.smin(d, D.ellipsoid(s, (0.045, 1.44, 0.58), (0.075, 0.07, 0.065)), 0.02)   # Arme, Hände
        for k in range(3): d = np.minimum(d, np.maximum(D.ellipsoid(s, (0.335 + 0.012 * k, 1.83 - 0.075 * k, 0.12), (0.165 - 0.008 * k, 0.125, 0.165 - 0.008 * k)), -(P[:, 1] - 1.76 + 0.075 * k)))   # Schulterplatten
        h = D.ellipsoid(P, (0, 2.12, 0.20), (0.165, 0.20, 0.185)); h = D.smin(h, D.cone(P, A3(0, 2.28, 0.18), A3(0, 2.40, 0.12), 0.05, 0.025), 0.05); h = D.smax(h, -D.ellipsoid(s, (0.065, 2.115, 0.40), (0.052, 0.028, 0.09)), 0.010); h = D.smax(h, -D.ellipsoid(P, (0, 2.00, 0.41), (0.035, 0.10, 0.07)), 0.010); h = np.minimum(h, np.maximum(D.ellipsoid(P, (0, 2.12, 0.20), (0.185, 0.215, 0.205)), np.abs(P[:, 1] - 2.20) - 0.022)); h = np.minimum(h, np.maximum(D.ellipsoid(P, (0, 2.12, 0.20), (0.18, 0.23, 0.205)), np.abs(P[:, 0]) - 0.020)); d = np.minimum(d, h)
        d = D.smin(d, kette_(P, [(0, 1.94, 0.32, 0.075), (0.01, 1.80, 0.34, 0.055), (0.0, 1.68, 0.33, 0.020)], 0.03), 0.02); g_ = np.abs(P[:, 1] - 1.30) - 0.035; d = np.minimum(d, np.maximum(d - 0.022, g_)); return d + 0.004 * rauschen(P, 9, 5, 2)
    m = formteil(f, (-0.62, 0.72, -0.12), (0.62, 2.46, 0.70), 0.0115, 34000, 'weiss', None, pc=0.15, q=0.045); P = m.P; C = np.tile(lin('#a9b8d4'), (len(P), 1)); s = np.abs(P[:, 0]); r = (P[:, 1] < 1.27); C[r] = lin('#b23a4e'); C[(P[:, 1] < 1.72) & (P[:, 1] > 1.335) & (s < 0.25) & (P[:, 2] < 0.40)] = lin('#4a6eb4'); C[np.abs(P[:, 1] - 1.30) < 0.036] = lin('#c08a48'); C[(np.abs(P[:, 1] - 2.20) < 0.023) & (P[:, 1] > 1.9)] = lin(GOLD); C[(s < 0.021) & (P[:, 1] > 2.02) & (P[:, 1] > 2.0)] = lin(GOLD); C[(s < 0.09) & (P[:, 1] > 1.66) & (P[:, 1] < 1.97) & (P[:, 2] > 0.29)] = lin('#d8e4f2'); k = np.clip(m.N[:, 1] * 1.2 - 0.25 + 0.5 * rauschen(P, 5, 7, 2), 0, 1) * 0.75 + 0.30 * np.clip((1.15 - P[:, 1]) * 2.4, 0, 1); k = np.clip(k, 0, 0.9)[:, None]; m.G = np.where((P[:, 1] > 1.335) & ((s > 0.25) | (P[:, 1] > 1.95)), 0.75, 0.0) * (1 - k[:, 0]); m.C = np.clip(C * (0.92 + 0.12 * rauschen(P, 8, 9, 2))[:, None] * (1 - k) + lin('#dff2ff') * k, 0, 1); a += m
    # Schwert, Klinge nach unten im Eis
    kl = platte(np.array([[-0.048, 0.66], [0, 0.56], [0.048, 0.66], [0.055, 1.36], [-0.055, 1.36]]), 0.012, 0.004, 'metall', '#d6e6f8', 0.8, woelb=0.016); a += kl.t(0, 0, 0.60) + kl.r(0, 180, 0).t(0, 0, 0.60); a += quader(0.34, 0.045, 0.05, 'metall', 0.014, 0, GOLD, g=1.0, lf=True).t(0, 1.355, 0.60) + sum((kugel(0.034, 12, 'metall', GOLD, 1.0).t(s * 0.175, 1.355, 0.60) for s in (-1, 1)), M()) + rohr([(0, 1.37, 0.60), (0, 1.56, 0.60)], 0.022, 8, 'leder', '#7a4030') + kugel(0.042, 14, 'metall', GOLD, 1.0).t(0, 1.585, 0.60)
    a += rundhaube(0.66, 0.14, 551, 0.05, 0.13, 48, 7, spitz=0.05, oval=0.60).t(0, 2.44, -0.34) + rundhaube(0.20, 0.07, 552, 0.03, 0.06, 26, 4).t(0.62, 2.02, 0.02) + rundhaube(0.19, 0.06, 553, 0.03, 0.06, 26, 4).t(-0.62, 1.76, 0.04)
    if nah(): a += zapfenreihe((-0.55, 2.46, 0.02), (0.55, 2.46, 0.02), 16, (0.08, 0.36), 0.030, 555) + zapfenreihe((0.30, 1.42, 0.40), (0.12, 1.36, 0.56), 5, (0.05, 0.16), 0.014, 556) + zapfenreihe((-0.30, 1.42, 0.40), (-0.12, 1.36, 0.56), 5, (0.05, 0.16), 0.014, 557)
    a += druse([(0.92, 0.18, 0.085, 0.80, 8), (0.80, 0.50, 0.07, 0.58, 12), (0.62, 0.72, 0.05, 0.36, 18), (-0.90, 0.20, 0.08, 0.66, 9), (-0.74, 0.56, 0.06, 0.46, 14), (-0.45, 0.80, 0.045, 0.30, 20), (0.78, -0.55, 0.08, 0.72, 10), (-0.76, -0.56, 0.075, 0.60, 12), (0.10, 0.86, 0.04, 0.26, 20)][:je(voll=9, pc=9, q=6)], seed=559).t(0, 0.64, 0)
    if S.art != 'q': a += sum((rautenstein(0.050, 0.075, 0.02).t(0, 0.475, 1.045 * np.cos(np.pi / 8) + 0.006).r(0, 45 * i, 0) for i in range(8)), M())
    a.teil(rautenstein(0.045, 0.062, 0.018).t(0, 1.60, 0.318) if False else (doppelkristall(0.042, 0.055, 0.055, 561, 'aqua') + kaefig(0.043, 0.05, 0.05, 6, 0.004)).t(0.13, 1.64, 0.345), (0.13, 1.64, 0.345), pulst(0.16, 8)); funken(a, [(0.13, 1.66, 0.42), (-0.10, 1.75, 0.45), (0.25, 1.55, 0.50), (-0.28, 1.5, 0.48)], 0.8, 3, 0.012)


# ------------------------------------------------------------------ Grabstein
@modell('Grabstein', 'Grabstein', 'Gebeine', 'RF_Grabstein', stufen=2, ao=0.25, note='Rundbogenstein mit pulsierender Flocke, Runenzeile, Eiskranz und Schnee')
def grabstein(a):
    a += kasten(0.77, 0.46, 0, 0.12, 1, 0.36, 571, STEIN, fase=0.016); a += brett(0.75, 0.025, 0.44, 0.11, HELLST[1], 'eisstein', 0.0, 0.006); a += kasten(0.66, 0.33, 0.13, 0.07, 1, 0.33, 573, DUNKELST, fase=0.012); a += brett(0.64, 0.02, 0.31, 0.195, HELLST[0], 'eisstein', 0.0, 0.005)
    def form(P): t = np.clip((P[:, 1] - 0.72) / 0.475, 0, 1); return np.c_[P[:, 0] * (0.10 + 0.90 * np.sqrt(1 - t ** 2.1)) * (1 - 0.05 * np.clip(0.72 - P[:, 1], 0, 1)), P[:, 1], P[:, 2] * (1 - 0.18 * t ** 3)]
    st = brocken((0.285, 0.50, 0.100), 575, 28, 15, 5, 0.06, (0.92, 1.02), 0.020, '#7f97c0', '#62799f', stoff='stein', moos=SCHNEE, mh=0.75, unten=0.35, hell=0.40, risse=0.05, moosdick=0.0, fuss='#ffffff').t(0, 0.695, 0).biege(form); a += st; hub = je(voll=0.003, pc=0.006, q=0.012, qf=0.02)
    if nah():
        w = np.linspace(0, np.pi, je(voll=15, pc=9, q=6)); B = np.vstack([[[0.225, 0.27]], np.stack([np.cos(w) * 0.225, 0.74 + np.sin(w) * 0.345], 1), [[-0.225, 0.27]]]); R = [(*B[i], *B[i + 1]) for i in range(len(B) - 1)] + [(-0.225, 0.27, 0.225, 0.27)]; a += anlegen(striche(R, 0.026, 0.018, HELLST[1], 'atlas', stoff='weiss'), st, hub); a += anlegen(sum((rune(k * 5 + 1, 0.085, 0.012, 0.008, '#33508a', 'atlas', False).t(-0.135 + 0.054 * k, 0.40, 0) for k in range(6)), M()) + (striche([(-0.16, 0.335, 0.16, 0.335), (-0.16, 0.465, 0.16, 0.465)], 0.010, 0.008, HELLST[1], 'atlas', stoff='weiss')), st, hub)
        if S.art == 'voll': a += anlegen(sum((stern(0.018, 0.006, 8).t(x, y, 0) for x, y in ((-0.17, 0.56), (0.17, 0.56), (0, 1.03))), M()), st, hub)
    a.teil(anlegen(flocke(0.155, 0.018, RUNE, 0.0, 'metall', 'aqua', 0.10, 2 if S.art != 'q' else 1, 0.2).t(0, 0.735, 0), st, hub), (0, 0.735, 0.1), pulst(0.05, 5, 0.6))
    # Eiskranz am Fuß, Kerze mit kaltem Licht
    if S.art != 'qf':
        n = je(voll=30, pc=16, q=8, pcf=0); k = rohr([(np.cos(w) * 0.105, np.sin(w) * 0.105, 0) for w in np.linspace(0, TAU, je(voll=25, pc=13, q=8))], 0.017, je(voll=8, pc=5, q=4) / max(S.q, 1e-6), 'rinde', '#8a6a5c', geschlossen=True) + sum((splitter(0.013, 0.085, 580 + i, 'eis').r(0, 0, 65 + 40 * (i % 3 - 1)).t(0, 0.108 + 0.012 * (i % 2), 0.012 * (i % 3)).r(0, 0, 360 / max(1, n) * i) for i in range(n)), M()) + sum((kugel(0.013, 8, 'weiss', '#d8304a').t(np.cos(i * 1.26) * 0.108, np.sin(i * 1.26) * 0.108, 0.024) for i in range(je(voll=5, pc=5, q=0, pcf=0))), M()); a += k.r(-24, 0, 4).t(-0.12, 0.315, 0.165)
    a += rundhaube(0.155, 0.040, 583, 0.030, 0.055, 34, 6, spitz=0.030, oval=0.62).t(0, 1.155, 0); a += decke(0.30, 0.12, 0.035, 585, 0.01, 0.03, 12, 6).t(0.18, 0.215, 0.135) if nah() else M(); a += rundhaube(0.36, 0.09, 587, 0.02, 0.02, 34, 5, oval=0.45, wild=0.5).t(0.0, 0.0, 0.215) if nah() else M()
    a += druse([(0.31, 0.10, 0.030, 0.30, 9), (0.35, 0.02, 0.022, 0.19, 16), (-0.33, -0.06, 0.028, 0.24, 10), (0.27, -0.16, 0.024, 0.20, 12)][:je(voll=4, pc=4, q=2, pcf=1, qf=1)], seed=589).t(0, 0.12, 0)
    if S.art == 'voll' or S.art == 'pc': a += zapfenreihe((-0.20, 1.06, 0.095), (0.20, 1.06, 0.095), 7, (0.03, 0.10), 0.010, 591)


# ------------------------------------------------------------------ Sarkophag
@modell('Sarkophag', 'Sarkophag des Frostkönigs', 'Gebeine', 'RF_Sarkophag', stufen=0, ao=0.35, note='Der König liegt mit seinem Schwert auf dem Deckel, Runen am Rand pulsieren, Kälte steigt auf')
def sarkophag(a):
    a += kasten(2.78, 1.40, 0, 0.14, 1, 0.55, 601, STEIN); a += brett(2.74, 0.035, 1.36, 0.13, HELLST[1], 'eisstein', 0.0); a += brett(2.58, 0.035, 1.20, 0.165); a += kasten(2.48, 1.10, 0.20, 0.50, 1, 0.50, 603, STEIN, fase=0.014, vor=0.004); a += brett(2.56, 0.035, 1.18, 0.69)
    # Arkaden: Säulchen, Spitzbögen, Rautensteine
    sl = lambda h: dreh(spline([(0.034, 0), (0.034, 0.03), (0.022, 0.05), (0.019, 0.08), (0.017, h - 0.08), (0.022, h - 0.05), (0.036, h - 0.02), (0.036, h)], 3, (1, 6)) if S.art == 'voll' else [(0.034, 0), (0.019, 0.07), (0.018, h - 0.07), (0.036, h)], N8(je(voll=16, pc=7, q=4)), 'eisstein', HELLST[3], hart=50)
    for w, n, l, z in ((0, 5, 2.42, 0.560), (180, 5, 2.42, 0.560), (90, 2, 1.02, 1.250), (270, 2, 1.02, 1.250)):
        f = l / n; T = sum((sl(0.44).t(-l / 2 + f * i, 0.225, z + 0.012) for i in range(n + 1)), M())
        for i in range(n):
            x = -l / 2 + f * (i + 0.5); T = T + rautenstein(0.068, 0.110, 0.030, '#6fd8ff' if i % 2 else RUNE).t(x, 0.41, z - 0.004)
            if S.art != 'q': T = T + sum((rohr([(x + s * f * 0.44, 0.52, z + 0.012), (x + s * f * 0.36, 0.595, z + 0.014), (x + s * f * 0.18, 0.650, z + 0.014), (x, 0.685, z + 0.014)], 0.013, je(voll=7, pc=4), 'metall', GOLD, 1.0) for s in (-1, 1)), M())
            if S.art == 'voll': T = T + sum((flocke(0.040, 0.008, GOLD).t(x + s * f * 0.36, 0.655, z - 0.004) for s in (-1, 1)), M()) + sum((stern(0.022, 0.006, 8).t(x + s * f * 0.30, 0.27, z - 0.004) for s in (-1, 1)), M())
        a += T.r(0, w, 0)
    a += kasten(2.76, 1.38, 0.725, 0.12, 1, 0.62, 605, DUNKELST, fase=0.022); a += brett(2.72, 0.03, 1.34, 0.84, HELLST[3], 'eisstein', 0.0); a += brett(2.52, 0.025, 1.14, 0.865); a += brett(2.44, 0.05, 1.06, 0.875, HELLST[1], 'eisstein', 0.0, 0.018)
    L = M()
    for w, n, l, z in ((0, 9, 2.4, 0.698), (180, 9, 2.4, 0.698), (90, 4, 1.05, 1.388), (270, 4, 1.05, 1.388)): L = L + sum((rune(k * 5 + w // 90, 0.082, 0.013, 0.008, bett=False).t(-l / 2 + l * (k + 0.5) / n, 0.785, z) for k in range(n)), M()).r(0, w, 0)
    a.teil(L, (0, 0.785, 0), pulst(0.004, 5, 0.0))
    y0 = 0.925
    def f(P):   # Kopf bei −x, Füße bei +x
        p = P - A3(0, y0, 0); s = p.copy(); s[:, 2] = np.abs(s[:, 2]); d = D.ellipsoid(p, (-0.36, 0.11, 0), (0.36, 0.155, 0.255)); d = D.smin(d, D.ellipsoid(s, (-0.46, 0.17, 0.11), (0.17, 0.085, 0.12)), 0.05); u = D.cone(p, A3(0.0, 0.10, 0), A3(0.92, 0.09, 0), 0.155, 0.150, 1.7, 1.0, (0, 0, 1)); fa = np.sin(p[:, 2] * 44 + 2.4 * rauschen(P * [0.4, 1, 1], 3, 3, 2)); u = u - 0.014 * fa * np.clip(p[:, 0] * 2.2 + 0.2, 0, 1); d = D.smin(d, u, 0.08); d = D.smin(d, D.ellipsoid(s, (0.99, 0.155, 0.085), (0.065, 0.13, 0.062)), 0.03)   # Rumpf, Gewand, Füße
        d = D.smin(d, kette_(s, [(-0.56, 0.12, 0.27, 0.095), (-0.24, 0.11, 0.33, 0.078), (-0.04, 0.20, 0.18, 0.062), (0.02, 0.275, 0.05, 0.055)], 0.03), 0.03); d = D.smin(d, D.ellipsoid(s, (0.02, 0.285, 0.035), (0.075, 0.040, 0.050)), 0.02)   # Arme, Hände
        for k in range(4): d = D.smax(d, -D.cone(s, A3(0.055 + 0.0 * k, 0.33, 0.015 + 0.022 * k), A3(-0.02, 0.33, 0.015 + 0.022 * k), 0.006, 0.006), 0.008)
        h = D.ellipsoid(p, (-0.86, 0.20, 0), (0.155, 0.155, 0.130)); h = D.smin(h, D.cone(p, A3(-0.72, 0.14, 0), A3(-0.60, 0.12, 0), 0.09, 0.10), 0.04); h = D.smin(h, D.cone(p, A3(-0.885, 0.345, 0), A3(-0.825, 0.372, 0), 0.018, 0.028), 0.022); h = D.smin(h, D.ellipsoid(s, (-0.925, 0.325, 0.055), (0.018, 0.022, 0.050)), 0.02); h = D.smax(h, -D.ellipsoid(s, (-0.890, 0.345, 0.055), (0.018, 0.020, 0.032)), 0.012); h = D.smin(h, D.ellipsoid(s, (-0.888, 0.318, 0.055), (0.015, 0.014, 0.026)), 0.008)
        b = kette_(p, [(-0.77, 0.27, 0, 0.085), (-0.62, 0.25, 0, 0.080), (-0.40, 0.265, 0, 0.045), (-0.28, 0.27, 0, 0.012)], 0.04) + 0.010 * np.sin(p[:, 2] * 90 + 7 * p[:, 0]) ; h = D.smin(h, b, 0.02); h = D.smin(h, D.cone(s, A3(-0.80, 0.335, 0.005), A3(-0.755, 0.300, 0.075), 0.018, 0.010), 0.012); hr = kette_(s, [(-0.93, 0.12, 0.12, 0.07), (-0.74, 0.09, 0.17, 0.065), (-0.58, 0.08, 0.20, 0.035)], 0.04) + 0.006 * np.sin(p[:, 0] * 20 + s[:, 2] * 80); h = D.smin(h, hr, 0.03); d = np.minimum(d, h)
        q = np.maximum(np.maximum(np.abs(p[:, 0] + 0.90) - 0.20, np.abs(p[:, 2]) - 0.30), np.abs(p[:, 1] - 0.035) - 0.045); q = D.smax(q, np.linalg.norm(np.c_[(p[:, 0] + 0.90) / 0.23, (p[:, 1] - 0.03) / 0.085, p[:, 2] / 0.34], axis=1) ** 1 - 1.12, 0.05) if False else q - 0.02; d = D.smin(d, q, 0.012); d = np.minimum(d, np.maximum(d - 0.014, np.abs(p[:, 0] + 0.06) - 0.03)); return np.maximum(d + 0.003 * rauschen(P, 9, 5, 2), -p[:, 1])
    m = formteil(f, (-1.18, y0 - 0.02, -0.46), (1.12, y0 + 0.44, 0.46), 0.0125, 34000, 'eisstein', '#dcebfa', pc=0.11, q=0.040); n_ = rauschen(m.P, 4, 7, 2); m.C = np.clip(m.C * (0.86 + 0.16 * np.clip(m.N[:, 1], 0, 1) + 0.10 * n_)[:, None], 0, 1); a += schneepolster(m, 0.93, 0.025, 611, 3.0, 5.0)
    y = y0 + 0.33; kl = platte(np.array([[0.02, -0.040], [0.80, -0.032], [0.90, 0], [0.80, 0.032], [0.02, 0.040]]), 0.014, 0.004, 'metall', '#cfe6ff', 0.8, woelb=0.014).r(-90, 0, 0); a += kl.t(0.06, y - 0.03, 0) + quader(0.05, 0.045, 0.30, 'metall', 0.014, 2, GOLD, g=1.0, lf=True).t(0.06, y - 0.01, 0) + sum((kugel(0.030, 12, 'metall', GOLD, 1.0).t(0.06, y - 0.01, s * 0.155) for s in (-1, 1)), M()) + rohr([(0.04, y - 0.005, 0), (-0.13, y + 0.01, 0)], 0.019, 8, 'leder', '#4a5c98') + kugel(0.034, 14, 'metall', GOLD, 1.0).t(-0.15, y + 0.012, 0); a += rautenstein(0.022, 0.030, 0.012).r(-90, 0, 0).t(0.06, y + 0.012, 0)
    # Krone
    kr = dreh([(0.150, -0.022), (0.160, -0.018), (0.162, 0.018), (0.152, 0.024), (0.142, 0.0), (0.150, -0.022)], N8(je(voll=48, pc=20, q=10)), 'metall', GOLD, 1.0, hart=40, laengs=False) + sum(((platte(np.array([[-0.028, 0], [0.028, 0], [0.016, 0.040], [0, 0.105 if i % 2 == 0 else 0.070], [-0.016, 0.040]]), 0.010, 0.002, 'metall', GOLD, 1.0) + (splitter(0.011, 0.040, 620 + i, 'aqua').t(0, 0.030, 0.012) if S.art != 'q' else M())).t(0, 0.015, 0.150).r(0, 36 * i, 0) for i in range(10)), M()); a += kr.s_(0.92, 1, 0.92).r(0, 0, 82).t(-0.985, y0 + 0.215, 0)
    # Schnee, Zapfen, Kristalle
    a += decke(0.70, 0.22, 0.055, 631, 0.03, 0.08, 18, 7).t(0.92, 0.868, 0.56) + decke(0.46, 0.20, 0.045, 632, 0.03, 0.07, 14, 6).t(-0.62, 0.868, -0.57) + decke(0.24, 0.60, 0.05, 633, 0.03, 0.08, 8, 16).t(-1.24, 0.868, 0.20) + decke(0.60, 0.10, 0.04, 634, 0.02, 0.03, 14, 5).t(-0.60, 0.165, 0.64) + decke(0.80, 0.10, 0.04, 635, 0.02, 0.03, 16, 5).t(0.55, 0.165, -0.64)
    if S.art != 'q': a += zapfenreihe((-1.34, 0.73, 0.675), (-0.30, 0.73, 0.675), 17, (0.04, 0.24), 0.018, 637) + zapfenreihe((0.40, 0.73, 0.675), (1.34, 0.73, 0.675), 16, (0.04, 0.28), 0.018, 638) + zapfenreihe((-1.3, 0.73, -0.675), (1.3, 0.73, -0.675), 26, (0.04, 0.22), 0.018, 639)
    a += druse([(1.24, 0.52, 0.060, 0.46, 10), (1.30, 0.36, 0.042, 0.30, 18), (1.10, 0.60, 0.040, 0.26, 18), (-1.26, -0.50, 0.055, 0.40, 10), (-1.12, -0.60, 0.040, 0.27, 16), (-1.30, -0.34, 0.036, 0.22, 20)][:je(voll=6, pc=6, q=4)], seed=641).t(0, 0.14, 0)
    for k in range(2): funken(a, [(-0.9 + 0.6 * i + 0.3 * k, 0.98, 0.38 * (-1) ** (i + k)) for i in range(4)], 0.7, 2, 0.014, ph=0.5 * k)
    hoch = lambda P: np.c_[P[:, 0], P[:, 1] + 0.15 * np.clip((P[:, 1] - 0.24) / 0.42, 0, 1), P[:, 2]]   # Truhe strecken: schlanke Arkaden, Gesamthöhe wie bisher
    a.fest.P = hoch(a.fest.P)
    for t in a.teile: t['m'].P = hoch(t['m'].P); t['pivot'] = hoch(t['pivot'][None])[0]

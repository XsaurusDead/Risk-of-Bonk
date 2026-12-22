"""Dorf und Lager: Brunnen, Schild, Zaun, Laterne, Stände, Karren, Werkzeug, Vorräte, Fallen, Töpfe, Kerzen, Turmdach, Tor."""
from teile import *
from natur import *
from gestein import *
from dach import *
from grund import leihen
from m_haeuser import DUNKEL, MITTEL, HELL, SCHEIBE, laterne_klein
MM = leihen('m_moebel')
EI, EI2, TUCH = '#8c8896', '#6c6878', '#fff4dc'


def nieten(L, r=0.012, c='#b0aeb8'): return sum((niete(r, c).mat(_dreh(n)).t(*p) for p, n in L), M()) if S.art == 'voll' else M()
def _dreh(n): n = norm(np.asarray(n, float)); u = np.array([0, 1.0, 0]) if abs(n[1]) < 0.9 else np.array([1.0, 0, 0]); x = norm(np.cross(u, n)); return np.stack([x, np.cross(n, x), n], 1)
def holz(p, q, b=0.08, d=0.08, c=HELL, n=(0, 0, 1), mitte=True, **k): m = balken(p, q, b, d, c, n, fein=True, **k); return m.t(*(-norm(np.asarray(n, float)) * d / 2)) if mitte else m
def ringband(r, y, h, d=0.008, c=EI, n=36, g=0.7): return dreh([(r - 0.004, y - h / 2), (r + d, y - h / 2), (r + d, y + h / 2), (r - 0.004, y + h / 2)], n, 'metall', c, g, hart=30, laengs=False)


@modell('Well', 'Wunschbrunnen', 'Dorf', 'RW_Well', stufen=2, ao=0.5, note='Eimer schaukelt am Seil, Ziegeldach, Wasser')
def well(a):
    r = 4; n = 14; g = np.random.default_rng(1201)
    for i in range(r):
        h = 0.245; y = 0.005 + i * h; ro = 1.02 + (0.05 if i == r - 1 else 0.012 * (i % 2))
        for k in range(n): w = (k + 0.5 * (i % 2)) * TAU / n; b = TAU * ro / n * 0.94; a += brocken((b / 2, h / 2 - 0.004, 0.16), 1210 + i * 20 + k, 8, 18, 3, 0.05, (0.92, 1.05), 0.02, ['#b8a8b0', '#ccbca8', '#a498a8', '#d8cab4'][int(g.integers(4))], moos=MOOS, mh=0.85, unten=0.5 if i == 0 else 0, nmin=2).r(0, 90 - np.degrees(w), 0).t(np.cos(w) * (ro - 0.16), y + h / 2, np.sin(w) * (ro - 0.16))
    a += dreh([(0.74, 0.0), (0.74, 0.95)], 40, 'stein', '#9a8e98', hohl=True, laengs=False); a += dreh([(0.745, 0.62), (0, 0.62)], 40, 'weiss', '#4cc0d4', hart=180, laengs=False)
    if nah(): a += sum((dreh([(q - 0.012, 0.0), (q, 0.006), (q + 0.012, 0.0)], 36, 'weiss', '#b8f0f4', hart=180, laengs=False).t(0.1, 0.624, -0.05) for q in (0.16, 0.30, 0.46)), M())
    for s in (-1, 1): a += holz((s * 0.91, 0.0, 0), (s * 0.90, 2.76, 0), 0.18, 0.18, DUNKEL); a += holz((s * 0.92, 1.98, 0), (s * 1.26, 2.47, 0), 0.10, 0.09, HELL); a += holz((s * 1.45, 2.52, -0.98), (s * 1.45, 2.52, 0.98), 0.13, 0.13, DUNKEL, n=(1, 0, 0))
    a += holz((-0.92, 2.72, 0), (0.92, 2.72, 0), 0.16, 0.14, MITTEL); a += rohr([(-1.16, 1.80, 0), (1.22, 1.80, 0)], 0.075, 14, 'eiche', HELL)
    a += rohr([(np.cos(t) * 0.095, 1.80 + np.sin(t) * 0.095, 0) for t in np.linspace(0, TAU, 14)][:0] or [((-0.22 + 0.44 * q), 1.80 + 0.092 * np.cos(q * 7 * TAU), 0.092 * np.sin(q * 7 * TAU)) for q in np.linspace(0, 1, je(voll=130, pc=57, q=22))], 0.030, 8, 'seil', '#ffeab8')
    a += rohr(spline([(1.20, 1.80, 0), (1.32, 1.80, 0), (1.34, 1.78, 0), (1.34, 1.54, 0), (1.36, 1.52, 0), (1.50, 1.52, 0)], 3), 0.024, 10, 'metall', EI, 0.7); a += rohr([(1.36, 1.52, 0), (1.54, 1.52, 0)], 0.038, 10, 'eiche', HELL)
    H, X, ye = 3.52, 1.56, 2.50; f = lambda s: (X * s, H - (H - ye) * (1.25 * s - 0.25 * s * s)); L = np.hypot(X, H - ye) * 1.01; zz = 1.03
    for sd in (-1, 1):
        def ort(s, x, sd=sd): q = np.clip(s / L, 0, 1); p, e = f(q), f(min(1, q + 0.05)) if q < 0.95 else (2 * f(1)[0] - f(0.95)[0], 2 * f(1)[1] - f(0.95)[1]); p0 = f(q); T = norm(np.array([sd * (e[0] - p0[0]), e[1] - p0[1], 0])); return np.array([sd * p0[0], p0[1], zz - x]), T, np.array([-T[1] * sd, abs(T[0]), 0])
        a += ziegeldach(ort, L, 2 * zz, 9, 11, ['#4cb0c8', '#68c4d8', '#3694ae', '#88d6e4', '#2c829c'], 1300 + sd, moos=0.25)
        Q = [np.array([sd * f(s)[0], f(s)[1] - 0.045, 0]) for s in np.linspace(0, 1.03, je(voll=10, pc=6, q=4))]
        for p, q in zip(Q[:-1], Q[1:]): a += quader(np.linalg.norm(q - p) + 0.004, 0.025, 2 * zz - 0.06, 'eiche', 0, 2, MITTEL, bs=1, tl=3).r(0, 0, np.degrees(np.arctan2(*(q - p)[[1, 0]]))).t(*(p + q) / 2)
        for z in (-zz, zz): a += sum((balken(p, q, 0.13, 0.07, HELL, n=(0, 0, np.sign(z)), f=0.01).t(0, 0.02, z - np.sign(z) * 0.03) for p, q in zip(Q[:-1], Q[1:])), M()); a += quader(0.24, 0.11, 0.12, 'eiche', 0.02, 0, HELL).r(0, 0, sd * 32).t(sd * (X + 0.05), ye + 0.05, z)
    a += firstziegel((0, H + 0.02, -zz - 0.03), (0, H + 0.02, zz + 0.03), 0.11, 9, ['#68c4d8', '#4cb0c8'], 1310)
    for z in (-0.95, 0.95): a += dreh(spline([(0, 0.46), (0.010, 0.42), (0.075, 0.28), (0.06, 0.24), (0.04, 0.22), (0.055, 0.14), (0.075, 0.05), (0.08, 0)], 3), 16, 'metall', GOLD, 1.0, hart=60).t(0, H + 0.09, z)
    e = eimer(0.19, 0.30).t(0, 0.86, 0) + rohr([(0, 1.24, 0), (0, 1.72, 0)], 0.018, 7, 'seil', '#ffeab8') + rohr([(0.19 * np.sin(t), 1.10 + 0.16 * np.cos(t), 0) for t in np.linspace(-1.5, 1.5, 11)], 0.010, 7, 'metall', EI, 0.7); a.teil(e, (0, 1.75, 0), pendelt(3.5, 3, (0.3, 0, 1)))


def eimer(r=0.19, h=0.29, n=11, seil=False, c=HELL, blech=EI):
    """Holzeimer aus Dauben, Boden bei 0; oben Halbmesser r, unten 0.84 r."""
    g = np.random.default_rng(5); m = M(); z = n if nah() else 7
    for i in range(z):
        w = i * TAU / z; b = TAU * r / z; p = platte(np.array([[-b * 0.42, 0], [b * 0.42, 0], [b * 0.5, h + g.uniform(-0.006, 0.008)], [-b * 0.5, h + g.uniform(-0.006, 0.008)]]), 0.020, 0.004 if S.art == 'voll' else 0, 'eiche', c).t(0, 0, -0.010); m = m + p.r(np.degrees(np.arctan2(r * 0.16, h)), 0, 0).r(0, 0, 0).t(0, 0, r * 0.84).r(0, np.degrees(w), 0)
    m = m + dreh([(r * 0.83, 0.03), (0, 0.03)], 24, 'eiche', '#c89c78', laengs=False) + dreh([(r * 0.93, h * 0.62), (0, h * 0.62)], 24, 'weiss', '#5cc4d8', laengs=False)
    for y in (0.055, h * 0.76): R = r * (0.84 + 0.16 * y / h); m = m + (ringband(R + 0.004, y, 0.030, 0.007, blech) if not seil else sum((rohr([(np.cos(t) * (R + 0.012), y + q, np.sin(t) * (R + 0.012)) for t in np.linspace(0, TAU, je(voll=33, pc=17, q=9))], 0.012, 7, 'seil', '#ffeab8', geschlossen=True) for q in (-0.012, 0.012)), M()))
    return m


@modell('Sign', 'Wegweiser', 'Dorf', 'RW_Sign', stufen=2, ao=0.3, note='Bretter wippen leicht, Kristallspitze')
def sign(a):
    a += holz((0, -0.05, 0), (0, 2.38, 0), 0.20, 0.20, DUNKEL, f=0.03); a += quader(0.26, 0.05, 0.26, 'metall', 0.012, 1, GOLD, g=1.0).t(0, 2.38, 0); k = kristall(0.115, 0.20, 6, 'aqua', '#b8fff0', 0.5, 0.0) if False else dreh([(0, -0.02), (0.13, 0.06), (0, 0.24)], 6 / max(S.q, 1e-6), 'weiss', '#a8f4e4', hart=5, streu=0); k.C = np.clip(k.C * (0.72 + 0.5 * np.clip(k.N[:, 1:2] * 0.6 + k.N[:, :1] * 0.4 + 0.3, 0, 1)), 0, 1); a += k.t(0, 2.42, 0)
    def brett(l0, l1, sp, seed):
        g = np.random.default_rng(seed); s = np.sign(sp - (l0 + l1) / 2); u = [(l0, -0.14), (l1, -0.14), (l1, 0.14), (l0, 0.14)]; P = np.array([(l0, -0.145), (l1, -0.14), (sp, 0.0), (l1, 0.145), (l0, 0.14)] if s > 0 else [(l1, 0.145), (l0, 0.14), (sp, 0.0), (l0, -0.145), (l1, -0.14)]); m = platte(P, 0.055, 0.010, 'eiche', HELL)
        m = wackel(m, 0.003, 5) if S.art == 'voll' else m; x = (l0 + l1) / 2; pf = np.array([[-0.09, 0.09], [0.02, 0.0], [-0.09, -0.09]]) * [s, 1] + [sp - s * 0.36, 0]; m = m + sum((leiste(np.linalg.norm(q - p) + 0.02, 0.036, 0.014, '#fff0d0', 'papier', 0).r(0, 0, np.degrees(np.arctan2(*(q - p)[::-1]))).t(*(p + q) / 2, 0.052) for p, q in zip(pf[:-1], pf[1:])), M()); R = np.array([[0, .10], [.06, 0], [0, -.10], [-.06, 0], [0, .10]]) + [l1 - 0.30 if s < 0 else l0 + 0.26, 0]
        m = m + sum((leiste(np.linalg.norm(q - p) + 0.01, 0.014, 0.012, GOLD).r(0, 0, np.degrees(np.arctan2(*(q - p)[::-1]))).t(*(p + q) / 2, 0.054) for p, q in zip(R[:-1], R[1:])), M()) + stern(0.03, 0.008, 8, '#c8fff4').t(*R.mean(0) * [1, 0] + [0, 0] if False else (R[0][0], 0), 0.056); return m + nieten([((0.05, y, 0.056), (0, 0, 1)) for y in (-0.08, 0.08)], 0.016)
    a.teil(brett(-0.82, 0.38, -1.04, 1).r(0, 6, 0).t(0, 1.85, 0.10), (0, 1.85, 0.10), pendelt(0.8, 2, (0, 0, 1))); a.teil(brett(-0.40, 0.84, 1.05, 2).r(0, -5, 0).t(0, 1.47, 0.10), (0, 1.47, 0.10), pendelt(0.8, 3, (0, 0, 1), ph=0.3)); tuffs_(a, [(0.14, 0, 0.06), (-0.12, 0, 0.10), (0.02, 0, -0.14)])


def tuffs_(a, P, h=0.26):
    from m_steine import tuffs; tuffs(a, P, h, 10, 3)


@modell('Fence', 'Koppelzaun', 'Dorf', 'RW_Fence', stufen=2, ao=0.25, note='Zugespitzte Pfosten, gemaserte Riegel')
def fence(a):
    for s in (-1, 1): a += holz((s * 0.93, -0.12, 0), (s * 0.93, 0.80, 0), 0.17, 0.17, MITTEL, f=0.024); a += dreh([(0, 0.17), (0.085, 0.03), (0.105, 0.0), (0, 0.0)], 4 / max(S.q, 1e-6), 'eiche', HELL, hart=5).r(0, 45, 0).t(s * 0.93, 0.79, 0)
    for y, k in ((0.65, 0.010), (0.25, -0.008)): a += holz((-1.03, y + k, 0.12), (1.03, y - k, 0.12), 0.115, 0.055, HELL, krumm=0.012)
    a += holz((-0.90, 0.22, 0.055), (0.90, 0.66, 0.055), 0.095, 0.045, MITTEL); a += nieten([((s * 0.93, y, 0.150), (0, 0, 1)) for s in (-1, 1) for y in (0.65, 0.25)], 0.020, GOLD) if nah() else M()


@modell('Bench', 'Holzbank', 'Dorf', stufen=2, ao=0.35, note='Halbstamm-Bank mit Keilzapfen, Moos an der Rinde')
def bank(a):
    for z, c, k in ((-0.128, HELL, 0.006), (0.128, '#f4d0a4', -0.006)): a += holz((-1.39, 0.485 + k, z), (1.39, 0.485 - k, z), 0.235, 0.085, c, n=(0, 1, 0), f=0.016, krumm=0.006)
    for s in (-1, 1):
        a += holz((s * 1.02, 0.41, -0.235), (s * 1.02, 0.41, 0.235), 0.13, 0.075, MITTEL, n=(0, 1, 0))
        for z in (-1, 1): a += holz((s * 1.06, -0.01, z * 0.215), (s * 0.98, 0.43, z * 0.135), 0.095, 0.095, DUNKEL, f=0.016)
        a += holz((s * 1.035, 0.17, -0.19), (s * 1.035, 0.17, 0.19), 0.075, 0.05, MITTEL)
        if nah(): a += nieten([((s * 1.02, 0.531, z), (0, 1, 0)) for z in (-0.17, -0.09, 0.09, 0.17)], 0.013, EI)
    a += holz((-1.10, 0.17, 0), (1.10, 0.17, 0), 0.085, 0.05, MITTEL, krumm=0.01)
    if nah():
        for s in (-1, 1): a += holz((s * 1.115, 0.10, 0), (s * 1.115, 0.25, 0), 0.05, 0.028, HELL)


@modell('Lantern', 'Dorflaterne', 'Dorf', 'RW_Lantern', stufen=2, ao=0.35, note='Leuchtet nachts im Spiel; Lampe pendelt')
def lantern(a):
    n = 8 / max(S.q, 1e-6); a += dreh([(0.17, -0.15), (0.155, 0.05), (0.14, 0.6), (0.115, 2.2), (0.105, 3.62)], n, 'eiche', DUNKEL, hart=20)
    for y, r in ((0.25, 0.165), (0.56, 0.158), (2.42, 0.132), (3.20, 0.128), (3.50, 0.126)): a += dreh([(r - 0.03, y - 0.05), (r, y - 0.05), (r + 0.006, y), (r, y + 0.05), (r - 0.03, y + 0.05)], n, 'metall', EI2 if y < 0.3 else GOLD, 1.0 if y > 0.3 else 0.5, hart=20, laengs=False)
    k = dreh([(0, 3.56), (0.13, 3.68), (0, 3.88)], 6 / max(S.q, 1e-6), 'weiss', '#4cd0e4', hart=5, streu=0); k.C = np.clip(k.C * (0.7 + 0.55 * np.clip(k.N[:, 1:2] * 0.6 + k.N[:, :1] * 0.4 + 0.3, 0, 1)), 0, 1); a += k
    a += holz((-0.33, 3.13, 0), (1.09, 3.13, 0), 0.13, 0.13, HELL, f=0.02); a += holz((0.09, 2.60, 0), (0.52, 3.08, 0), 0.10, 0.09, MITTEL, krumm=-0.02); a += quader(0.05, 0.16, 0.16, 'metall', 0.012, 1, GOLD, g=1.0).t(1.08, 3.13, 0)
    N = 6; w = np.radians(np.arange(N) * 60); L = dreh(spline([(0.02, 3.02), (0.05, 2.99), (0.11, 2.94), (0.21, 2.84), (0.275, 2.78)], 2), N / max(S.q, 1e-6), 'metall', '#3cb4cc', 0.3, hart=20) + dreh([(0.29, 2.785), (0.29, 2.735), (0.15, 2.735)], N / max(S.q, 1e-6), 'metall', GOLD, 1.0, hart=20, laengs=False)
    g_ = dreh([(0.165, 2.30), (0.215, 2.735)], N / max(S.q, 1e-6), 'weiss', None, hart=20, streu=0); g_.C = np.tile(SCHEIBE, (len(g_.P), 1)); L = L + g_.stoff('fenster') + dreh([(0.10, 2.30), (0.255, 2.30), (0.255, 2.25), (0.18, 2.24)], N / max(S.q, 1e-6), 'metall', GOLD, 1.0, hart=20, laengs=False) + dreh([(0.22, 2.25), (0.14, 2.17), (0.05, 2.12), (0, 2.12)][::-1], N / max(S.q, 1e-6), 'metall', '#2c829c', 0.3, hart=20)
    L = L + dreh(spline([(0, 1.99), (0.03, 2.03), (0.055, 2.08), (0.03, 2.12), (0, 2.13)], 2), 10, 'metall', GOLD, 1.0) + sum((rohr([(np.cos(t) * 0.172, 2.29, np.sin(t) * 0.172), (np.cos(t) * 0.222, 2.75, np.sin(t) * 0.222)], 0.016, 6, 'metall', EI2, 0.6) for t in w), M()) + rohr([(0, 3.0, 0), (0, 3.07, 0)], 0.045, 8, 'metall', GOLD, 1.0)
    if S.art == 'voll': L = L + sum((stern(0.05, 0.006).r(-38, 90 - np.degrees(t + np.pi / 6), 0).t(np.cos(t + np.pi / 6) * 0.17, 2.89, np.sin(t + np.pi / 6) * 0.17) for t in w), M())
    a.teil(L.t(0.82, 0, 0), (0.82, 3.06, 0), pendelt(2.2, 3, (0.4, 0, 1))); a.licht.append((0.82, 2.5, 0)); tuffs_(a, [(0.16, 0, 0.05), (-0.13, 0, 0.12), (0.03, 0, -0.17)])


# ---------------------------------------------------------------- Stände und Karren
def plane(a, B, zv, zh, yv, yh, lang=0.42, seed=1, ph=0.0):
    """Sonnensegel zwischen vorn (yv) und hinten (yh), hängt durch und fällt vorn wie hinten in Bögen."""
    nu, nv = je(voll=46, pc=20, q=9), je(voll=30, pc=14, q=7); L = zv - zh
    def fn(u, v):
        x = (u - 0.5) * 2 * B; s = 1 - (2 * u - 1) ** 2; ueber = np.clip((v - 0.72) / 0.28, 0, 1); hint = np.clip((0.16 - v) / 0.16, 0, 1); t = np.clip((v - 0.16) / 0.56, 0, 1); z = zh + L * t + 0.05 * ueber; y = yh + (yv - yh) * t - 0.05 * s * np.sin(np.pi * t) - 0.24 * s * hint ** 1.2 - lang * s ** 0.9 * ueber ** 1.1 + 0.012 * np.sin(u * 40) * ueber; return np.stack([x, y, z - 0.02 * hint], -1)
    m = flaeche(fn, nu, nv, 'samt', TUCH, dick=0.0, minu=6, minv=5); q = (m.U[:, 0] * 0); u = m.P[:, 0] / (2 * B) + 0.5; st = np.abs(((u * 7) % 1) - 0.5) * 2; m.C = np.where((st > 0.62)[:, None], lin('#f2a840') * m.C.mean(1, keepdims=True), m.C); fz = m.P[:, 2] / max(1e-6, L); r = m.kopie(); r.F = r.F[:, ::-1]; r.N = -r.N; r.C = r.C * 0.82; a.tuch(m.stoff('farbe') + r.stoff('farbe'), 0.022, 3, (0, 0.25, 1), oben=max(yv, yh))


def rad(r, b=0.07, n=8, c=MITTEL, blech=EI):
    """Speichenrad in der xy-Ebene, Mitte im Ursprung."""
    m = dreh([(r * 0.82, -b / 2), (r * 0.96, -b / 2), (r * 0.96, b / 2), (r * 0.82, b / 2), (r * 0.82, -b / 2)], je(voll=40, pc=20, q=11) / max(S.q, 1e-6), 'eiche', c, hart=30) + dreh([(r * 0.95, -b * 0.55), (r, -b * 0.55), (r, b * 0.55), (r * 0.95, b * 0.55)], je(voll=40, pc=20, q=11) / max(S.q, 1e-6), 'metall', blech, 0.7, hart=30, laengs=False) + dreh(spline([(0, -b), (r * 0.10, -b * 0.95), (r * 0.17, -b * 0.6), (r * 0.17, b * 0.6), (r * 0.10, b * 0.95), (0, b)], 2), 18, 'eiche', HELL, hart=60) + dreh([(r * 0.175, -b * 0.35), (r * 0.19, 0), (r * 0.175, b * 0.35)], 18, 'metall', blech, 0.7, laengs=False)
    m = m.r(90, 0, 0); return m + sum((rohr([(np.cos(w) * r * 0.12, np.sin(w) * r * 0.12, 0), (np.cos(w) * r * 0.5, np.sin(w) * r * 0.5, 0), (np.cos(w) * r * 0.86, np.sin(w) * r * 0.86, 0)], lambda t: r * (0.045 - 0.014 * np.sin(t * np.pi)), 8, 'eiche', HELL) for w in np.arange(n) * TAU / n), M())


@modell('StallEmpty', 'Marktstand', 'Dorf', ao=0.4, note='Sonnensegel wellt sich, Tücher wehen')
def stall(a):
    for s in (-1, 1):
        for z, h in ((0.38, 2.38), (-0.38, 2.58)): a += holz((s * 0.84, 0.86, z), (s * 0.84, h, z), 0.08, 0.08, HELL); a += holz((s * 0.80, 0.0, z * 0.95), (s * 0.80, 0.72, z * 0.90), 0.10, 0.10, MITTEL); a += quader(0.12, 0.14, 0.12, 'metall', 0.012, 1, EI, g=0.7).t(s * 0.85, 0.80, z)
        a += holz((s * 0.80, 0.42, -0.38), (s * 0.80, 0.42, 0.38), 0.08, 0.05, HELL, n=(1, 0, 0)); a += holz((s * 0.84, 2.34, 0.42), (s * 0.84, 2.55, -0.42), 0.07, 0.07, HELL, n=(1, 0, 0))
    n = 5
    for i in range(n): a += quader(1.80, 0.055, 0.88 / n - 0.008, 'eiche', 0.010, 0, [HELL, '#f4d0a4', '#ffeccc'][i % 3]).t(0, 0.81, -0.44 + 0.88 * (i + 0.5) / n)
    for z in (-0.42, 0.42): a += holz((-0.86, 0.73, z), (0.86, 0.73, z), 0.10, 0.045, MITTEL)
    for z, y in ((0.40, 2.36), (-0.40, 2.56), (-0.40, 2.28)): a += holz((-0.88, y, z), (0.88, y, z), 0.07, 0.07, HELL)
    a += rohr([(-0.80, 0.44, 0.44), (-0.62, 0.44, 0.44), (-0.50, 0.30, 0.44), (0.50, 0.30, 0.44), (0.62, 0.44, 0.44), (0.80, 0.44, 0.44)], 1.0, 4, 'metall', EI, 0.7, quer=np.array([[-0.05, -0.012], [0.05, -0.012], [0.05, 0.012], [-0.05, 0.012]])) if False else sum((quader(l, 0.08, 0.022, 'metall', 0.008, 0, EI, g=0.7).r(0, 0, w).t(x, y, 0.445) for l, w, x, y in ((0.22, 0, -0.74, 0.44), (0.24, -46, -0.565, 0.365), (1.0, 0, 0, 0.29), (0.24, 46, 0.565, 0.365), (0.22, 0, 0.74, 0.44))), M())
    plane(a, 0.92, 0.46, -0.44, 2.42, 2.62); a += nieten([((s * 0.84, y, 0.425), (0, 0, 1)) for s in (-1, 1) for y in (1.0, 2.30)], 0.014)
    for s in (-1, 1):   # Seitentücher
        m = flaeche(lambda u, v, s=s: np.stack([np.full_like(u, s * 0.86) + 0.018 * np.sin(u * 14 + v * 3) * v, 2.42 - 1.42 * v + 0.10 * (1 - np.abs(2 * u - 1)) * v ** 8 * 1.0, (u - 0.5) * 0.34 + 0.04], -1), je(voll=14, pc=8, q=4), je(voll=26, pc=12, q=5), 'samt', TUCH, minu=3, minv=4); r = m.kopie(); r.F = r.F[:, ::-1]; r.N = -r.N; a.tuch(m.stoff('farbe') + r.stoff('farbe'), 0.05, 3, (1, 0, 0.2), oben=2.42)


@modell('StallCartEmpty', 'Fahrender Marktstand', 'Dorf', ao=0.4, note='Sonnensegel wellt sich, eisenbereifte Räder')
def stallcart(a):
    for s in (-1, 1): a += rad(0.33, 0.055, 8).t(0.0, 0.33, s * 0.49)
    a += rohr([(0, 0.33, -0.52), (0, 0.33, 0.52)], 0.035, 10, 'metall', EI2, 0.6)
    for i in range(5): a += quader(1.78, 0.05, 0.80 / 5 - 0.007, 'eiche', 0.010, 0, [HELL, '#f4d0a4', '#ffeccc'][i % 3]).t(0, 0.80, -0.40 + 0.80 * (i + 0.5) / 5)
    for z in (-0.40, 0.40): a += holz((-0.89, 0.72, z), (0.89, 0.72, z), 0.10, 0.05, MITTEL)
    for i, y in enumerate((0.60, 0.48, 0.36)): a += holz((-0.36, y, 0.36 - 0.02 * i), (0.36, y, 0.36 - 0.02 * i), 0.10, 0.03, [HELL, MITTEL][i % 2]); a += holz((-0.36, y, -0.36 + 0.02 * i), (0.36, y, -0.36 + 0.02 * i), 0.10, 0.03, [HELL, MITTEL][i % 2])
    for x in (-0.84, 0.84):
        for z, h in ((0.36, 2.36), (-0.36, 2.58)): a += holz((x, 0.80, z), (x, h, z), 0.075, 0.075, HELL)
        a += holz((x, 2.33, 0.40), (x, 2.55, -0.40), 0.06, 0.06, HELL, n=(1, 0, 0))
        for z in (-0.32, 0.32): a += holz((x * 0.93, 0.0, z), (x * 0.98, 0.72, z * 0.95), 0.07, 0.07, MITTEL)
    for y in (1.92, 1.20, 1.05): a += holz((-0.86, y, -0.36), (0.86, y, -0.36), 0.075, 0.035, HELL)
    for z, y in ((0.38, 2.34), (-0.38, 2.56)): a += holz((-0.88, y, z), (0.88, y, z), 0.06, 0.06, HELL)
    a += quader(1.50, 0.03, 0.22, 'eiche', 0.008, 0, HELL).t(0, 1.12, -0.24); a += sum((quader(0.10, 0.16, 0.12, 'metall', 0.01, 1, EI, g=0.7).t(x, 0.80, z) for x in (-0.86, 0.86) for z in (-0.38, 0.38)), M())
    for z in (-0.30, 0.30): a += rohr(spline([(-0.86, 0.72, z), (-1.10, 0.74, z), (-1.35, 0.86, z), (-1.75, 0.90, z), (-2.11, 0.92, z)], 4), lambda t: 0.036 - 0.010 * t, 10, 'eiche', HELL)
    a += holz((-1.62, 0.89, -0.30), (-1.62, 0.89, 0.30), 0.05, 0.05, MITTEL); plane(a, 0.90, 0.44, -0.42, 2.40, 2.62, 0.38)


def brettwand(a, x, z0, z1, y0, y1, neig, n, c, dx=0.03): pass


@modell('PropWagon', 'Leiterwagen', 'Dorf', ao=0.4, note='Liegt auf der Deichsel, Speichenräder')
def wagen(a):
    """Räder bei z = -2.4; Kasten steigt nach hinten; Holme bis z = +0.87 am Boden."""
    w = 9.2; K = M(); n = 6   # Kasten im eigenen System: z' von -3.1 bis -0.45, dann gekippt
    for i in range(n): K = K + quader(1.10 / n - 0.012, 0.045, 2.62, 'eiche', 0.008, 2, [HELL, '#f4d0a4', '#ffeccc'][i % 3]).t(-0.55 + 1.10 * (i + 0.5) / n, 0, -1.78)
    for s in (-1, 1):
        for j, y in enumerate((0.14, 0.32, 0.50)): K = K + holz((s * (0.62 + 0.03 * j), y, -3.10 + 0.05 * j), (s * (0.62 + 0.03 * j), y + 0.0, -0.48), 0.145, 0.032, [HELL, '#f4d0a4', '#ffeccc'][j], n=(s, 0, 0))
        for z in (-2.95, -2.20, -1.40, -0.62): K = K + holz((s * 0.645, -0.05, z), (s * 0.735, 0.62, z), 0.08, 0.05, MITTEL, n=(s, 0, 0)); K = K + nieten([((s * 0.70, y, z), (s, 0, 0)) for y in (0.14, 0.32, 0.50)], 0.013)
        K = K + holz((s * 0.66, -0.08, -3.10), (s * 0.66, -0.12, 0.90), 0.10, 0.075, MITTEL, n=(s, 0, 0))
    for j, y in enumerate((0.14, 0.32)): K = K + holz((-0.60, y, -0.50), (0.60, y, -0.50), 0.14, 0.03, [HELL, '#f4d0a4'][j])
    for z in (-2.9, -2.0, -1.0): K = K + holz((-0.62, -0.05, z), (0.62, -0.05, z), 0.08, 0.06, MITTEL, n=(0, -1, 0))
    K = K + holz((-0.66, -0.12, 0.10), (0.66, -0.12, 0.10), 0.07, 0.05, MITTEL)
    a += K.r(w, 0, 0).t(0, 0.34, 0.02)
    for s in (-1, 1): a += rad(0.55, 0.075, 10, HELL).r(0, 90, 0).t(s * 0.86, 0.55, -2.40); a += dreh(spline([(0, 0.05), (0.03, 0.04), (0.035, 0)], 2), 10, 'metall', EI, 0.7).r(0, 0, -90 * s).t(s * 0.92, 0.55, -2.40)
    a += rohr([(-0.92, 0.55, -2.40), (0.92, 0.55, -2.40)], 0.04, 10, 'eiche', MITTEL)


@modell('Cart', 'Zerbrochener Karren', 'Dorf', ao=0.35, note='Umgekippt, mit gelöstem Rad')
def karren(a):
    K = M(); g = np.random.default_rng(1401); C = ['#e8c8a0', '#d4b088', '#f4dab8']
    for j, y in enumerate((0.0, 0.20, 0.40)):
        for s in (-1, 1): K = K + holz((-0.75 + g.uniform(-0.05, 0.05), y + g.uniform(-0.02, 0.02), s * 0.55), (0.72 + g.uniform(-0.16, 0.12), y + g.uniform(-0.03, 0.03), s * 0.55), 0.17, 0.035, C[j], krumm=0.01)
        for x in (-0.78, 0.76): K = K + holz((x, y, -0.55), (x, y + g.uniform(-0.03, 0.03), 0.55), 0.17, 0.035, C[(j + 1) % 3], n=(1, 0, 0))
    for i in range(6): K = K + quader(0.24, 0.035, 1.10, 'eiche', 0.007, 2, C[i % 3]).t(-0.65 + 0.26 * i, -0.10, 0)
    for x in (-0.70, 0.68):
        for s in (-1, 1): K = K + holz((x, -0.14, s * 0.50), (x, 0.50, s * 0.50), 0.07, 0.07, '#b89a7c')
    for s in (-1, 1): K = K + rohr(spline([(0.70, -0.02, s * 0.42), (1.05, 0.02, s * 0.40), (1.38, 0.08, s * 0.36)], 3), lambda t: 0.036 - 0.01 * t, 9, 'eiche', C[1])
    K = K.r(0, 0, -5).r(24, 0, 0).r(0, 18, 0); a += K.t(0.15, 0.42, -0.30)
    a += rad(0.54, 0.075, 9, '#e8c8a0').r(-14, 22, 9).t(-0.82, 0.50, 0.62); a += holz((0.2, 0.04, 0.72), (1.05, 0.05, 0.92), 0.14, 0.035, C[0], n=(0, 1, 0)); a += holz((-0.35, 0.03, 0.95), (0.25, 0.07, 0.62), 0.12, 0.035, C[2], n=(0, 1, 0)); tuffs_(a, [(-0.6, 0, 0.35), (0.9, 0, 0.3), (0.2, 0, -0.9)], 0.24)


# ---------------------------------------------------------------- Handwerk
@modell('AnvilLog', 'Amboss auf Holzklotz', 'Handwerk', ao=0.25, note='Mit Werkzeuggurt')
def amboss(a):
    a += stamm([(0, 0, 0), (0, 0.3, 0), (0, 0.605, 0)], [0.365, 0.335, 0.325], 34, 'rinde', '#c09060', rille=0.03, zu=False, mat='atlas', dunkel=0.85); D = dreh(([(0, 0.606)] + [(0.33 * q, 0.606) for q in np.linspace(0.1, 1, je(voll=11, pc=5, q=2))])[::-1], 34, 'eiche', None, hart=180, laengs=False); q = np.linalg.norm(D.P[:, [0, 2]], axis=1); D.C = rampe(['#e0a45c', '#ffe4ac'], 0.5 + 0.5 * np.cos(q * 130 + np.sin(3 * np.arctan2(D.P[:, 2], D.P[:, 0])))); a += D
    for y, r in ((0.50, 0.335), (0.08, 0.366)): a += ringband(r, y, 0.06, 0.012, EI, 34)
    def f(P):
        import sdf as D; q = P.copy(); q[:, 2] = np.abs(q[:, 2]); box = lambda c, h, r: np.linalg.norm(np.maximum(np.abs(P - c) - (np.array(h) - r), 0), axis=1) - r
        y = P[:, 1]; t = np.clip((y - 0.62) / 0.31, 0, 1); taille = 1 - 0.52 * np.sin(np.pi * t) ** 0.8; hx, hz = 0.205 * taille, 0.12 * (0.72 + 0.28 * taille); fuss = np.maximum(np.maximum(np.abs(P[:, 0]) - hx, np.abs(P[:, 2]) - hz), np.maximum(0.61 - y, y - 0.94)) * 0.8
        k = box(np.array([-0.085, 1.0, 0]), (0.32, 0.075, 0.085), 0.012); h = D.cone(P, (0.20, 1.005, 0), (0.50, 1.03, 0), 0.066, 0.012, 1.15, 0.85, side=(0, 0, 1)); d = D.smin(D.smin(fuss, k, 0.03), h, 0.02); loch_ = np.maximum(np.maximum(np.abs(P[:, 0] + 0.33) - 0.018, np.abs(P[:, 2]) - 0.018), 1.0 - y); return np.maximum(d, -loch_)
    a += sdfteil(f, (-0.44, 0.60, -0.16), (0.54, 1.09, 0.16), 0.010 if S.art == 'voll' else 0.022, 'metall', '#b4b0bc', je(voll=9000, pc=1100, q=9000), g=0.75, leicht=0.035)
    # Gurt mit Zangen und Hämmern vorn
    a += dreh([(0.337, 0.475), (0.349, 0.475), (0.349, 0.525), (0.337, 0.525)], 34, 'leder', '#a86c44', hart=30, laengs=False)
    for x, l, c in ((-0.02, 0.33, 0), (0.12, 0.28, 0)): z = np.sqrt(0.35 ** 2 - x * x) + 0.03; a += rohr([(x, 0.60, z), (x, 0.60 - l - 0.08, z + 0.02)], lambda t: 0.013 + 0.004 * t, 9, 'eiche', HELL); a += quader(0.12, 0.05, 0.05, 'metall', 0.012, 0, '#b4b0bc', g=0.8).t(x, 0.60, z)
    for s in (-1, 1): a += rohr(spline([(-0.18 + s * 0.012, 0.58, 0.33), (-0.18 + s * 0.05, 0.62, 0.335), (-0.18 + s * 0.02, 0.50, 0.345), (-0.18 + s * 0.035, 0.30, 0.355), (-0.18 + s * 0.03, 0.06, 0.375)], 4), 0.010, 8, 'metall', '#b4b0bc', 0.8)


@modell('Whetstone', 'Schleifstein', 'Handwerk', ao=0.25, note='Dreht sich mit der Kurbel')
def schleifstein(a):
    for z in (-0.20, 0.20):
        for s in (-1, 1): a += holz((s * 0.47, 0.03, z * 1.30), (s * 0.37, 0.78, z), 0.10, 0.08, HELL)
        a += holz((-0.56, 0.75, z), (0.58, 0.75, z), 0.10, 0.085, MITTEL)
    for s in (-1, 1): a += holz((s * 0.48, 0.02, -0.37), (s * 0.48, 0.02, 0.37), 0.13, 0.05, MITTEL, n=(0, 1, 0)); a += holz((s * 0.44, 0.24, -0.24), (s * 0.44, 0.24, 0.24), 0.08, 0.06, HELL, n=(1, 0, 0)); a += quader(0.11, 0.12, 0.44, 'metall', 0.012, 2, EI, g=0.7).t(s * 0.355, 0.76, 0) if False else M()
    for z in (-0.25, 0.25): a += sum((quader(l, 0.07, 0.02, 'metall', 0.007, 0, EI, g=0.7).r(0, 0, w).t(x, y, z) for l, w, x, y in ((0.12, 0, -0.42, 0.22), (0.16, 42, -0.33, 0.27), (0.56, 0, 0, 0.325), (0.16, -42, 0.33, 0.27), (0.12, 0, 0.42, 0.22))), M())
    n = je(voll=64, pc=30, q=14) / max(S.q, 1e-6); R = 0.345; m = dreh([(0, -0.085), (0.10, -0.085), (R - 0.02, -0.088), (R, -0.066), (R + 0.002, 0), (R, 0.066), (R - 0.02, 0.088), (0.10, 0.085), (0, 0.085)], n, 'stein', '#ded8d4', hart=50); m = m + dreh(spline([(0, 0.13), (0.05, 0.125), (0.07, 0.10), (0.085, 0.085)], 2), 20, 'metall', EI, 0.7) + dreh(spline([(0, 0.13), (0.05, 0.125), (0.07, 0.10), (0.085, 0.085)], 2), 20, 'metall', EI, 0.7).r(180, 0, 0); m = m.r(90, 0, 0)
    m = m + rohr([(0, 0, -0.30), (0, 0, 0.36)], 0.022, 10, 'metall', EI2, 0.7) + rohr(spline([(0, 0, 0.34), (0, -0.02, 0.38), (0, -0.17, 0.41), (0, -0.18, 0.44), (0, -0.18, 0.50)], 3), 0.017, 9, 'metall', EI, 0.7) + rohr([(0, -0.18, 0.44), (0, -0.18, 0.54)], 0.026, 9, 'eiche', HELL); a.teil(m.t(0, 0.825, 0), (0, 0.825, 0), dreht(3, (0, 0, 1)))
    a += sum((quader(0.12, 0.10, 0.10, 'metall', 0.014, 0, EI, g=0.7).t(0, 0.81, z) for z in (-0.20, 0.20)), M())


@modell('WeaponStand', 'Waffenständer', 'Handwerk', ao=0.25, note='Kerben, Eisenkappen, Ringe')
def waffenstaender(a):
    for s in (-1, 1):
        a += holz((s * 0.64, 0.0, 0), (s * 0.64, 1.06, 0), 0.10, 0.10, HELL); a += quader(0.12, 0.09, 0.12, 'metall', 0.014, 1, EI, g=0.7).t(s * 0.64, 1.06, 0); a += holz((s * 0.64, 0.02, -0.49), (s * 0.64, 0.02, 0.49), 0.09, 0.045, MITTEL, n=(0, 1, 0))
        for z in (-1, 1): a += holz((s * 0.64, 0.05, z * 0.42), (s * 0.64, 0.82, z * 0.05), 0.055, 0.055, MITTEL, n=(1, 0, 0)); a += quader(0.075, 0.075, 0.075, 'metall', 0.01, 0, EI, g=0.7).t(s * 0.64, 0.10, z * 0.40)
        t = np.linspace(0, TAU, je(voll=21, pc=13, q=8)); a += rohr(np.c_[0 * t + s * 0.705, 0.77 + 0.045 * np.sin(t), 0.045 * np.cos(t)], 0.009, 7, 'metall', EI, 0.7, geschlossen=True)
    a += holz((-0.62, 0.09, 0), (0.62, 0.09, 0), 0.10, 0.075, HELL)
    x = np.linspace(-0.62, 0.62, 97 if S.art == 'voll' else 43 if S.art == 'pc' else 15); o = 0.86 - 0.055 * np.clip(np.cos((x + 0.62) / 1.24 * TAU * 6) * 1.6 - 0.6, 0, 1); a += platte(np.vstack([np.c_[x, 0 * x + 0.755], np.c_[x[::-1], o[::-1]]]), 0.075, 0.006, 'eiche', HELL).t(0, 0, -0.0375)


def aepfel(a, L, r=0.055, seed=1):
    g = np.random.default_rng(seed)
    for x, y, z in L:
        c, c2 = [('#e83020', '#ffb040'), ('#d42018', '#f86030'), ('#a8c838', '#f0d050')][int(g.choice(3, p=(0.5, 0.3, 0.2)))]; m = dreh(spline([(0, -r * 0.72), (r * 0.35, -r * 0.86), (r * 0.80, -r * 0.55), (r, r * 0.10), (r * 0.80, r * 0.70), (r * 0.36, r * 0.86), (0, r * 0.62)], je(voll=3, pc=1, q=1)), je(voll=18, pc=9, q=6) / max(S.q, 1e-6), 'pilz', c, hart=180); w = np.arctan2(m.P[:, 2], m.P[:, 0]); k = np.clip(0.5 + 0.7 * np.sin(w + g.uniform(0, 6)), 0, 1)[:, None] * 0.6; m.C = m.C * (1 - k) + lin(c2) * k
        if S.art != 'q': m = m + rohr([(0, r * 0.6, 0), (r * 0.12, r * 1.25, 0)], r * 0.07, 5, 'erde', '#a07850')
        a += m.r(g.uniform(-35, 35), g.uniform(0, 360), g.uniform(-35, 35)).t(x, y, z)


def schuettung(rx, rz, r, lagen, seed, rund=True):
    g = np.random.default_rng(seed); L = []
    for k in range(lagen):
        nx, nz = int(2 * rx / (2 * r)) , int(2 * rz / (2 * r))
        for i in range(nx):
            for j in range(nz):
                x, z = -rx + r + (i + 0.5 * (j % 2) * (nx > 2)) * 2 * r * 0.98, -rz + r + j * 2 * r * 0.98
                if rund and np.hypot(x / rx, z / rz) > 1 - 0.7 * r / rx or not rund and abs(x) > rx - 0.6 * r: continue
                L.append((x + g.uniform(-0.2, 0.2) * r, k * r * 1.5 + g.uniform(-0.2, 0.3) * r, z + g.uniform(-0.2, 0.2) * r))
    return L


@modell('BarrelApples', 'Apfelfass', 'Vorräte', ao=0.3, note='Randvoll mit Äpfeln')
def apfelfass(a): MM.fass(a); a += dreh([(0.24, 0.835), (0, 0.835)], 24, 'erde', '#a08060', laengs=False); aepfel(a, [(x, y + 0.875, z) for x, y, z in schuettung(0.24, 0.24, 0.052, 1, 2)] + [(x * 0.6, 0.945, z * 0.6) for x, y, z in schuettung(0.22, 0.22, 0.052, 1, 3) if np.hypot(x, z) < 0.17], 0.055, 4)


@modell('BarrelHolder', 'Fasslager', 'Vorräte', ao=0.3, note='Zwei Fässer mit Zapfhahn auf dem Bock')
def fasslager(a):
    for s in (-1, 1): b = Ding('x', '', ''); MM.fass(b); m = b.fest.t(0, -0.44, 0).r(0, 180, 0).r(90, 0, 0).s_(0.83, 0.83, 0.86); a += m.r(0, 0, 0).t(s * 0.305, 1.0, 0.02)
    for s in (-1, 1):
        for z in (-0.20, 0.18): a += holz((s * 0.63, 0.0, z), (s * 0.63, 0.82, z), 0.09, 0.09, HELL); a += quader(0.10, 0.07, 0.10, 'metall', 0.01, 1, EI, g=0.7).t(s * 0.63, 0.76, z)
        a += holz((s * 0.62, 0.20, -0.24), (s * 0.62, 0.20, 0.24), 0.07, 0.06, MITTEL, n=(1, 0, 0))
    x = np.linspace(-0.68, 0.68, je(voll=61, pc=31, q=13)); o = 0.80 + 0.045 * np.cos(x / 0.305 * np.pi) * 0 + 0.06 - 0.10 * np.clip(1 - ((np.abs(x) - 0.305) / 0.22) ** 2, 0, 1) ** 0.5 + 0.02 * (np.abs(x) < 0.09)
    for z in (-0.20, 0.18): a += platte(np.vstack([np.c_[x, 0 * x + 0.70], np.c_[x[::-1], o[::-1]]]), 0.06, 0.006, 'eiche', MITTEL).t(0, 0, z - 0.03)
    for i in range(6): a += quader(1.20 / 6 - 0.01, 0.03, 0.40, 'eiche', 0.006, 2, [HELL, '#f4d0a4'][i % 2]).t(-0.60 + 0.20 * (i + 0.5), 0.245, 0)


@modell('BucketWooden_1', 'Holzeimer', 'Vorräte', ao=0.1, note='Mit Seilbindung')
def eimer1(a): a += eimer(0.195, 0.28, 11, True); a += rohr([(0.20 * np.cos(t), 0.225 + 0.09 * np.sin(t) ** 0.8, 0.0 + 0.10 * np.sin(t)) for t in np.linspace(0, np.pi, je(voll=17, pc=9, q=6))], 0.009, 8, 'metall', EI, 0.7)


@modell('BucketMetal', 'Zinneimer', 'Vorräte', ao=0.1, note='Bördelrand und Henkel')
def eimer2(a):
    n = je(voll=40, pc=20, q=11) / max(S.q, 1e-6); a += dreh(spline([(0.0, 0.0), (0.145, 0.0), (0.150, 0.02), (0.158, 0.07), (0.205, 0.27), (0.215, 0.275), (0.218, 0.288), (0.208, 0.295)], 2, (1,)), n, 'metall', '#aca8b8', 0.8, hart=50, laengs=False); a += dreh([(0.0, 0.02), (0.140, 0.02), (0.198, 0.27), (0.208, 0.295)], n, 'metall', '#8a8698', 0.5, hohl=True, laengs=False); a += dreh([(0.178, 0.20), (0, 0.20)], n, 'weiss', '#5cc4d8', laengs=False)
    for y, r in ((0.075, 0.163), (0.235, 0.200)): a += ringband(r, y, 0.022, 0.006, '#c4c0cc', n, 0.8)
    for s in (-1, 1): a += quader(0.035, 0.06, 0.016, 'metall', 0.006, 1, '#c4c0cc', g=0.8).r(0, 90, 0).t(s * 0.212, 0.262, 0)
    a += rohr([(0.225 * np.cos(t), 0.262 + 0.075 * np.sin(t), 0.20 * np.sin(t)) for t in np.linspace(0, np.pi, je(voll=21, pc=11, q=7))], 0.009, 8, 'metall', '#c4c0cc', 0.8)


def feldkiste(a):
    B, H, T = 0.345, 0.20, 0.195
    for i, y in enumerate((0.035, 0.115, 0.190)):
        for z in (-T, T): a += quader(2 * B, 0.066, 0.018, 'eiche', 0.005, 0, [HELL, '#f4d0a4', '#ffeccc'][i]).t(0, y, z)
        for x in (-B, B): a += quader(0.018, 0.066, 2 * T - 0.02, 'eiche', 0.005, 2, ['#f4d0a4', HELL, '#ffeccc'][i]).t(x, y, 0)
    for x in (-B + 0.02, B - 0.02):
        for z in (-T + 0.018, T - 0.018): a += quader(0.035, H + 0.02, 0.026, 'eiche', 0.005, 1, MITTEL).t(x, 0.11, z)
    for i in range(4): a += quader(2 * B - 0.03, 0.014, 0.088, 'eiche', 0.003, 0, '#e8c8a0').t(0, 0.008, -0.135 + 0.09 * i)
    a += nieten([((x, y, s * (T + 0.009)), (0, 0, s)) for s in (-1, 1) for x in (-B + 0.02, B - 0.02) for y in (0.035, 0.115, 0.190)], 0.007)
    for s in (-1, 1): a += rohr([(s * (B + 0.012 + 0.022 * np.sin(t)), 0.175 - 0.075 * np.sin(t), 0.075 * np.cos(t)) for t in np.linspace(0, np.pi, je(voll=13, pc=7, q=5))], 0.0085, 7, 'seil', '#ffeab8')


modell('FarmCrateEmpty', 'Erntekiste, leer', 'Vorräte', ao=0.12, note='Seilgriffe')(feldkiste)


@modell('FarmCrateApple', 'Erntekiste mit Äpfeln', 'Vorräte', ao=0.12, note='Randvoll')
def kiste_apfel(a): feldkiste(a); a += quader(0.66, 0.01, 0.36, 'stroh', 0, 0, None, bs=1).t(0, 0.10, 0); aepfel(a, [(x, y + 0.165, z) for x, y, z in schuettung(0.32, 0.175, 0.043, 1, 5, False)] + [(x * 0.7, 0.225, z * 0.6) for x, y, z in schuettung(0.30, 0.15, 0.043, 1, 6, False)][:9], 0.046, 7)


@modell('FarmCrateCarrot', 'Erntekiste mit Möhren', 'Vorräte', ao=0.12, note='Mit frischem Grün')
def kiste_moehre(a):
    feldkiste(a); a += quader(0.66, 0.01, 0.36, 'stroh', 0, 0, None, bs=1).t(0, 0.09, 0); g = np.random.default_rng(8)
    for lage in range(2):
        for i in range(8 - lage):
            x = -0.27 + 0.078 * i + 0.04 * lage; L = 0.27 * g.uniform(0.9, 1.1); m = dreh(spline([(0, 0), (0.006, 0.01), (0.017, 0.10), (0.026, 0.21), (0.024, 0.255), (0.008, 0.27)], je(voll=3, pc=1, q=1)), je(voll=14, pc=8, q=5) / max(S.q, 1e-6), 'pilz', '#ff8424', hart=180)
            if S.art == 'voll': m.C = m.C * (0.90 + 0.12 * np.sin(m.P[:, 1:2] * 260 + g.uniform(0, 6)))
            B = M(); z = je(voll=9, pc=5, q=3); w = np.arange(z) * GOLDW; B = halme(np.tile([0, 0.262, 0], (z, 1)), np.stack([np.cos(w), 0 * w, np.sin(w)], 1), 0.13 * g.uniform(0.8, 1.2, z), 0.030 * (1 if S.art == 'voll' else 1.5), ['#2c7a24', '#5cb83c', '#a8e864'], 0.5, form=lambda t: np.sin(np.pi * np.clip(0.1 + 0.9 * t, 0, 1)) ** 0.7); a += (m + B).r(-62 + g.uniform(-7, 7), g.uniform(-10, 10), g.uniform(-8, 8)).t(x, 0.125 + 0.055 * lage, 0.10 - 0.02 * lage)


@modell('Dummy', 'Übungspuppe', 'Handwerk', ao=0.25, note='Schwankt auf dem Pfahl, Zielscheibe und Nähte')
def puppe(a):
    for w in (0, 90): a += holz((-0.28, 0.03, 0), (0.28, 0.03, 0), 0.09, 0.06, MITTEL, n=(0, 1, 0)).r(0, w, 0)
    for w in range(4): a += holz((0.21, 0.06, 0), (0.05, 0.24, 0), 0.05, 0.045, HELL).r(0, 90 * w, 0)
    P = rohr([(0, 0.04, 0), (0, 1.60, 0)], 0.038, 12, 'eiche', HELL); a += P; n = je(voll=44, pc=22, q=11) / max(S.q, 1e-6); fal = (lambda t, y: 1 + 0.025 * np.sin(7 * t + 9 * y) + 0.018 * np.sin(13 * t - 5 * y)) if S.art == 'voll' else None; J = '#f0c070'
    m = dreh(spline([(0.03, 0.80), (0.075, 0.83), (0.09, 0.86), (0.055, 0.905), (0.11, 0.96), (0.175, 1.08), (0.195, 1.24), (0.175, 1.36), (0.10, 1.44), (0.045, 1.475)], je(voll=5, pc=3, q=1)), n, 'samt', J, mod=fal, hart=180) + dreh(spline([(0.045, 1.48), (0.09, 1.50), (0.128, 1.57), (0.135, 1.68), (0.115, 1.79), (0.06, 1.85), (0, 1.86)], je(voll=5, pc=3, q=1)), n, 'samt', J, mod=fal, hart=180)
    for s in (-1, 1): arm = dreh(spline([(0.03, 0.10), (0.055, 0.15), (0.072, 0.22), (0.045, 0.285), (0.075, 0.33), (0.095, 0.385), (0.03, 0.375), (0, 0.37)], je(voll=4, pc=2, q=1)), n * 0.7, 'samt', J, mod=(lambda t, y: 1 + 0.10 * np.sin(6 * t) * np.clip((y - 0.28) * 10, 0, 1)) if S.art == 'voll' else None, hart=180); m = m + arm.r(0, 0, -90 * s).t(0, 1.38, 0); m = m + sum((rohr([(s * (0.285 + q), 1.38 + 0.047 * np.cos(t), 0.047 * np.sin(t)) for t in np.linspace(0, TAU, je(voll=17, pc=9, q=6))], 0.009, 6, 'seil', '#b8a070', geschlossen=True) for q in (-0.008, 0.008)), M())
    for y, r in ((0.905, 0.058), (1.478, 0.050)): m = m + sum((rohr([(r * np.cos(t), y + q, r * np.sin(t)) for t in np.linspace(0, TAU, je(voll=21, pc=11, q=7))], 0.011, 7, 'seil', '#b8a070', geschlossen=True) for q in (-0.010, 0.010)), M())
    for r, c in ((0.115, '#d83a28'), (0.078, '#fff4e0'), (0.040, '#d83a28')): m = m + dreh([(0, 0.004), (r, 0.0)], n * 0.8, 'samt', c, laengs=False).r(90, 0, 0).t(0, 1.21, 0.193 + 0.004 * (0.12 - r) / 0.04)
    for s in (-1, 1): m = m + kugel(0.018, 10, 'metall', '#3a3040', 0.6).t(s * 0.048, 1.70, 0.125)
    if S.art == 'voll': m = m + sum((rohr([(x - 0.012, 1.625 + 0.006 * np.cos(x * 50), 0.1285), (x + 0.012, 1.612, 0.129)], 0.0035, 5, 'seil', '#6a4a30') for x in np.linspace(-0.05, 0.05, 5)), M())
    a.teil(m, (0, 0.30, 0), pendelt(1.8, 3, (0.5, 0, 1)))


# ---------------------------------------------------------------- Kleinteile
@modell('Rope_2', 'Seilrolle', 'Vorräte', ao=0.06, note='Vier Lagen')
def seilrolle(a):
    q = np.linspace(0, 1, je(voll=170, pc=70, q=30)); w = q * 4.3 * TAU; r = 0.36 - 0.05 * np.sin(q * 5.1) - 0.05 * q; P = np.stack([np.cos(w) * r * 1.04 + 0.02, 0.026 + 0.060 * np.clip((w / TAU - 0.9) * 0.45, 0, 1.4) + 0.010 * np.sin(w * 1.5), np.sin(w) * r - 0.02], 1); a += rohr(P, 0.026, je(voll=10, pc=7, q=5) / max(S.q, 1e-6), 'seil', '#f0d090', skal=0.6)


@modell('ChainCoil', 'Kettenrolle', 'Vorräte', ao=0.06, note='Einzelne Glieder')
def kettenrolle(a):
    n = je(voll=96, pc=60, q=26); q = (np.arange(n) + 0.5) / n; w = q * 2.7 * TAU; r = 0.46 - 0.20 * q + 0.03 * np.sin(q * 9); P = np.stack([np.cos(w) * r * 1.08 - 0.03, 0.022 + 0.022 * (np.floor(w / TAU) % 2), np.sin(w) * r + 0.04], 1); T = np.gradient(P, axis=0); l = 0.105 * 96 / n; t = np.linspace(0, TAU, je(voll=15, pc=8, q=6)); gl = rohr(np.c_[np.cos(t) * l * 0.5, np.sin(t) * 0.026, 0 * t], 0.0085, je(voll=7, pc=5, q=4) / max(S.q, 1e-6), 'metall', '#a09cac', 0.8, geschlossen=True)
    for i in range(n): a += gl.r(68 if i % 2 else -22, 0, 0).r(0, -np.degrees(np.arctan2(T[i, 2], T[i, 0])), 0).t(*P[i])


def baerenfalle(a, zu):
    c = '#9a96a6'; a += dreh(spline([(0, 0.055), (0.19, 0.055), (0.235, 0.045), (0.245, 0.03), (0.0, 0.03)], 2), je(voll=36, pc=18, q=10) / max(S.q, 1e-6), 'metall', '#8a8698', 0.7); a += sum((quader(1.16 if w else 1.30, 0.022, 0.085, 'metall', 0.007, 0, c, g=0.7).r(0, w, 0).t(0, 0.012 + 0.006 * (w > 0), 0) for w in (0, 90)), M())
    for s in (-1, 1):   # Bügel mit Zähnen
        n = je(voll=32, pc=16, q=10); t = np.linspace(0, np.pi, n + 1); R = 0.545; m = rohr(np.c_[np.cos(t) * R, 0 * t, np.sin(t) * R], 1.0, 4, 'metall', c, 0.7, quer=np.array([[-0.012, -0.034], [0.012, -0.034], [0.012, 0.034], [-0.012, 0.034]]), up=(0, 1, 0)); z = 11
        for i in range(z): w = np.pi * (i + 1) / (z + 1); m = m + dreh([(0, 0.105), (0.020, 0.03), (0.028, 0.0)], 4 / max(S.q, 1e-6), 'metall', '#c8c4d0', 0.9, hart=5).r(0, 45, 0).t(np.cos(w) * R, 0.03, np.sin(w) * R)
        a += m.r(-78 if zu else -3, 0, 0).r(0, 0 if s > 0 else 180, 0).t(0, 0.075, 0)
    for s in (-1, 1): a += kugel(0.042, 14, 'metall', EI2, 0.7).t(s * 0.565, 0.075, 0)
    K = MM_kette((0, 0.03, 0.56), (0, 0.015, 0.74)); a += K; t = np.linspace(0, TAU, je(voll=25, pc=13, q=8)); a += rohr(np.c_[np.cos(t) * 0.062, 0 * t + 0.014, 0.775 + 0.055 * np.sin(t)], 0.013, 8, 'metall', c, 0.7, geschlossen=True)


def MM_kette(p, q, l=0.07, c='#a09cac'):
    p, q = np.asarray(p, float), np.asarray(q, float); n = max(2, int(np.linalg.norm(q - p) / (l * 0.72))); t = np.linspace(0, TAU, je(voll=15, pc=8, q=6)); gl = rohr(np.c_[np.cos(t) * l * 0.5, np.sin(t) * 0.018, 0 * t], 0.007, je(voll=7, pc=5, q=4) / max(S.q, 1e-6), 'metall', c, 0.8, geschlossen=True); x = norm(q - p); u = np.array([0, 1.0, 0]) if abs(x[1]) < 0.9 else np.array([1.0, 0, 0]); z = norm(np.cross(x, u)); B = np.stack([x, np.cross(z, x), z], 1); return sum((gl.r(90 * (i % 2), 0, 0).mat(B).t(*(p + (q - p) * (i + 0.5) / n)) for i in range(n)), M())


modell('BearTrapOpen', 'Bärenfalle, gespannt', 'Handwerk', stufen=2, ao=0.12, note='Offene Bügel mit Zähnen')(lambda a: baerenfalle(a, False))
modell('BearTrapClosed', 'Bärenfalle, zugeschnappt', 'Handwerk', stufen=2, ao=0.12, note='Geschlossene Bügel')(lambda a: baerenfalle(a, True))


@modell('AxeBronze', 'Holzfälleraxt', 'Handwerk', ao=0.06, note='Geschmiedetes Blatt, geschwungener Stiel')
def axt(a):
    a += rohr(spline([(0.012, -0.38, 0), (0.028, -0.30, 0), (0.0, -0.10, 0), (0.006, 0.15, 0), (0.0, 0.43, 0)], 5), lambda t: 0.017 + 0.006 * (1 - t) ** 4 + 0.003 * t, 12, 'eiche', HELL)
    U = spline([(0.055, 0.40), (-0.02, 0.395), (-0.09, 0.425), (-0.175, 0.45)], 4); Un = spline([(-0.195, 0.33), (-0.175, 0.205), (-0.16, 0.19)], 3); V = spline([(-0.16, 0.19), (-0.11, 0.255), (-0.02, 0.29), (0.055, 0.285), (0.085, 0.31), (0.085, 0.375), (0.055, 0.40)], 4); P = np.vstack([U, Un, V[1:-1]]); m = platte(P[::-1], 0.036, 0.012, 'metall', '#e8b070', 1.0, hart=50).t(0, 0, -0.018); k = np.clip((m.P[:, 0] + 0.19) / 0.12, 0.10, 1); m.P[:, 2] *= k; m.C = m.C * (1 + 0.5 * (1 - k[:, None])); a += m; a += quader(0.05, 0.035, 0.05, 'leder', 0.008, 1, '#9a6a48').t(0.004, 0.265, 0); a += dreh([(0.024, -0.02), (0.026, 0), (0.024, 0.02)], 12, 'leder', '#9a6a48', laengs=False).t(0.010, -0.24, 0)


@modell('Skull', 'Alter Schädel', 'Ruinen', ao=0.2, note='Mit Zähnen und Nähten')
def schaedel_(a): a += MM.schaedel(0.215)


TON, TON2 = '#e8b878', '#c85038'


def topfprofil(k): return {1: [(0, 0), (0.20, 0.0), (0.30, 0.06), (0.375, 0.22), (0.375, 0.36), (0.31, 0.50), (0.22, 0.58), (0.20, 0.62), (0.235, 0.655)], 2: [(0, 0), (0.13, 0.0), (0.19, 0.05), (0.228, 0.16), (0.215, 0.28), (0.155, 0.38), (0.115, 0.44), (0.12, 0.48), (0.175, 0.52), (0.18, 0.545)], 3: [(0, 0), (0.13, 0.0), (0.20, 0.06), (0.228, 0.18), (0.222, 0.33)]}[k]


def tontopf(a, k, bruch=None, seed=1, deckel=False):
    """Tontopf mit Bänderung; bruch(w) = Höhe der Bruchkante."""
    P = spline(topfprofil(k), je(voll=5, pc=3, q=1)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s /= s[-1]; nu, nv = je(voll=96, pc=36, q=13), je(voll=60, pc=22, q=7); hmax = P[:, 1].max(); g = np.random.default_rng(seed)
    def haut(d):
        def fn(u, v):
            w = u * TAU; sb = np.ones_like(u) if bruch is None else np.interp(bruch(w), P[:, 1], s); q = v * np.minimum(1, sb); r = np.interp(q, s, P[:, 0]) - d; y = np.interp(q, s, P[:, 1]) + (d if d else 0) * (q < 0.05); return np.stack([np.sin(w) * np.maximum(r, 0), y, np.cos(w) * np.maximum(r, 0)], -1)
        return fn
    A = flaeche(haut(0), nu, nv, 'putz', TON, beid=False, minu=9, minv=4); I = flaeche(haut(0.018), nu, max(4, nv // 2), 'putz', '#a87850', beid=False, minu=9, minv=3)
    for m, sg in ((A, 1), (I, -1)):
        f = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); c = m.P[m.F].mean(1) - [0, hmax * 0.45, 0]
        if ((f * c).sum(1) * sg).sum() < 0: m.F = m.F[:, ::-1]
        N_ = np.zeros_like(m.P)
        m.N = normalen(m.P, m.F)
    y = A.P[:, 1] / hmax; w = np.arctan2(A.P[:, 0], A.P[:, 2]); k_ = lambda d, b: np.clip((b - np.abs(d)) / 0.018 + 0.5, 0, 1); q = np.maximum(k_(y - 0.53 - 0.045 * np.sin(12 * w), 0.032), np.maximum(k_(y - 0.675, 0.016), k_(y - 0.385, 0.012)))[:, None]; A.C = A.C * (1 - q) + lin(TON2) * A.C.mean(1, keepdims=True) * 2.4 * q; a += A + I
    if bruch is not None:   # Bruchkante
        w = np.linspace(0, TAU, nu + 1); q = np.minimum(1, np.interp(bruch(w), P[:, 1], s)); y = np.interp(q, s, P[:, 1]); r = np.interp(q, s, P[:, 0]); PP = np.concatenate([np.stack([np.sin(w) * r, y, np.cos(w) * r], 1), np.stack([np.sin(w) * (r - 0.018), y, np.cos(w) * (r - 0.018)], 1)]); i = np.arange(nu); F = np.concatenate([np.stack([i, i + 1, i + nu + 2], 1), np.stack([i, i + nu + 2, i + nu + 1], 1)]); K = M(PP, np.tile([0, 1.0, 0], (len(PP), 1)), uv('putz', w.repeat(2) * 0.2, 0 * PP[:, 0]), None, None, F).f('#ffc080'); fn_ = np.cross(PP[F[:, 1]] - PP[F[:, 0]], PP[F[:, 2]] - PP[F[:, 0]]); K.F = np.where((fn_[:, 1] < 0)[:, None], F[:, ::-1], F); a += K
    else: a += rohr([(np.sin(t) * P[-1, 0], P[-1, 1], np.cos(t) * P[-1, 0]) for t in np.linspace(0, TAU, nu + 1)], 0.016, 8, 'putz', TON, geschlossen=True)
    if deckel: a += dreh(spline([(0.185, 0.545), (0.17, 0.57), (0.09, 0.595), (0.035, 0.605), (0.03, 0.62), (0.045, 0.635), (0.03, 0.65), (0, 0.655)], 3), nu, 'putz', TON, hart=180)


def _zacken(h, a_, n, seed): g = np.random.default_rng(seed); ph = g.uniform(0, TAU, 4); tri = lambda x: np.abs((x % 1) - 0.5) * 2; return lambda w: h + a_ * (tri(w / TAU * n + ph[0]) - 0.5) + a_ * 0.6 * (tri(w / TAU * (2 * n + 1) + ph[1]) - 0.5) + a_ * 1.1 * np.sin(w + ph[2])


def scherben(a, n, R, seed):
    g = np.random.default_rng(seed)
    for i in range(n): w = g.uniform(0, TAU); r = R * g.uniform(0.8, 1.1); s = g.uniform(0.05, 0.10); q = np.array([[np.cos(t) * s * g.uniform(0.6, 1.1), np.sin(t) * s * g.uniform(0.6, 1.1)] for t in np.sort(g.uniform(0, TAU, 5))]); a += platte(q, 0.016, 0.003, 'putz', TON).r(-90, 0, 0).r(g.uniform(-14, 14), 0, g.uniform(-14, 14)).t(np.cos(w) * r, 0.012, np.sin(w) * r) if _konvex(q) else M()


def _konvex(q): e = np.roll(q, -1, 0) - q; return (kreuz2(e, np.roll(e, -1, 0)) > 1e-5).all()


modell('Pot1Broken', 'Bauchiger Krug, zerbrochen', 'Vorräte', ao=0.2, note='Zackige Bruchkante, Scherben')(lambda a: (tontopf(a, 1, _zacken(0.46, 0.20, 5, 3), 1501), scherben(a, 9, 0.42, 1)))
modell('Pot2', 'Vorratskrug', 'Vorräte', ao=0.2, note='Bemalt, mit Deckel')(lambda a: tontopf(a, 2, None, 1511, True))
modell('Pot2Broken', 'Vorratskrug, zerbrochen', 'Vorräte', ao=0.2, note='Zackige Bruchkante, Scherben')(lambda a: (tontopf(a, 2, _zacken(0.27, 0.16, 4, 5), 1521), scherben(a, 7, 0.27, 2)))
modell('Pot3Broken', 'Topfboden, zerbrochen', 'Vorräte', ao=0.2, note='Zackige Bruchkante, Scherben')(lambda a: (tontopf(a, 3, _zacken(0.25, 0.09, 7, 7), 1531), scherben(a, 7, 0.27, 3)))


@modell('TorchMetal', 'Wandfackel', 'Ruinen', wand=True, boden=False, ao=0.1, note='Geschmiedeter Korb mit Glut')
def fackel(a):
    c = '#a49eb0'; a += quader(0.10, 0.44, 0.022, 'metall', 0.008, 1, c, g=0.7).t(0, -0.02, 0.011); a += quader(0.075, 0.08, 0.05, 'metall', 0.010, 1, EI2, g=0.7).t(0, 0.0, 0.04); a += rohr([(0, 0, 0.05), (0, 0.0, 0.27)], 0.014, 10, 'metall', c, 0.7); a += nieten([((0, y, 0.022), (0, 0, 1)) for y in (-0.19, 0.16)], 0.012)
    m = dreh(spline([(0, -0.27), (0.016, -0.26), (0.022, -0.10), (0.032, 0.03), (0.036, 0.06), (0.026, 0.075), (0.030, 0.10)], 3), 14, 'metall', c, 0.7, laengs=True) + ringband(0.030, 0.0, 0.035, 0.012, EI2, 16)
    for i in range(7): w = i * TAU / 7; m = m + rohr(spline([(np.cos(w) * 0.025, 0.09, np.sin(w) * 0.025), (np.cos(w) * 0.075, 0.13, np.sin(w) * 0.075), (np.cos(w) * 0.088, 0.22, np.sin(w) * 0.088), (np.cos(w) * 0.105, 0.36, np.sin(w) * 0.105)], 3), 0.0085, 7, 'metall', c, 0.7)
    for y, r in ((0.17, 0.084), (0.26, 0.094)): m = m + ringband(r, y, 0.024, 0.008, c, je(voll=30, pc=16, q=9))
    g = np.random.default_rng(9); m = m + sum((brocken((0.035, 0.03, 0.035), 1600 + i, 6, 9, 5, 0.3, (0.8, 1.0), 0.04, '#5a4a48').t(np.cos(i * 1.9) * 0.042, 0.17 + 0.025 * (i % 3), np.sin(i * 1.9) * 0.042) for i in range(6)), M()); a += m.r(9, 0, 0).t(0, 0.0, 0.27); a += kugel(0.066, 14, 'weiss', '#ff9a3c').t(0, 0.185, 0.30).stoff('gluehen')


@modell('FlagWall2', 'Wandbanner', 'Ruinen', wand=True, boden=False, ao=0.2, note='Weht an der Stange')
def banner(a):
    a += rohr([(0, 0, -0.26), (0, 0, 0.0)], 0.020, 9, 'metall', EI, 0.7) if False else M(); a += rohr([(-0.54, 0, 0), (0.54, 0, 0)], 0.020, 12, 'eiche', MITTEL)
    for s in (-1, 1): a += dreh(spline([(0, 0.045), (0.018, 0.038), (0.034, 0.0), (0.018, -0.03), (0.022, -0.045)], 3), 12, 'metall', GOLD, 1.0).r(0, 0, -90 * s).t(s * 0.555, 0, 0); a += rohr([(s * 0.40, 0, 0), (s * 0.40, 0.012, -0.14), (s * 0.40, 0.0, -0.26)], 0.011, 8, 'metall', EI, 0.7)
    def fn(u, v): x = (u - 0.5) * 0.92; y = -2.10 * v - 0.20 * np.abs(2 * u - 1) * np.clip((v - 0.9) * 10, 0, 1); return np.stack([x, y, 0.022 + 0.020 * np.sin(u * 13 + 2 * v) * v ** 0.5], -1)
    m = flaeche(fn, je(voll=34, pc=16, q=7), je(voll=64, pc=28, q=10), 'samt', '#ff8440', minu=4, minv=6); x, y = m.P[:, 0], m.P[:, 1]; rand_b = (np.abs(x) > 0.385) & (np.abs(x) < 0.425) | (y > -0.10) & (y < -0.055); m.C = np.where(rand_b[:, None], lin('#ffd060') * m.C.mean(1, keepdims=True) * 2.0, m.C); m.C = np.clip(m.C, 0, 1); r = m.kopie(); r.F = r.F[:, ::-1]; r.N = -r.N
    zf = lambda x, y: 0.022 + 0.020 * np.sin((x / 0.92 + 0.5) * 13 + 2 * -y / 2.1) * np.clip(-y / 2.1, 0, 1) ** 0.5
    def polar(r0, r1, n, k): w = np.linspace(0, TAU, n + 1); q = np.linspace(0, 1, k + 1); W, Q_ = np.meshgrid(w, q, indexing='ij'); R = r0(W) + (r1(W) - r0(W)) * Q_; X, Y = np.cos(W) * R, np.sin(W) * R - 0.85; P = np.stack([X, Y, zf(X, Y) + je(voll=0.006, pc=0.009, q=0.020)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(n), np.arange(k), indexing='ij'); a0 = (i * (k + 1) + j).ravel(); F = np.concatenate([np.stack([a0, a0 + 1, a0 + k + 2], 1), np.stack([a0, a0 + k + 2, a0 + k + 1], 1)]); return M(P, np.tile([0, 0, 1.0], (len(P), 1)), uv('samt', P[:, 0], P[:, 1] + 2), None, None, F).f('#ffdc70')
    zi = lambda W, n: np.abs(((W / TAU * n) % 1) * 2 - 1); n8 = je(voll=64, pc=32, q=16); W0 = np.pi / 2
    for A in (polar(lambda W: 0 * W, lambda W: 0.10 + 0.13 * zi(W, 8) ** 1.3, n8, je(voll=5, pc=3, q=2)), polar(lambda W: 0 * W + 0.255, lambda W: 0 * W + 0.285, n8, 1)):
        if np.cross(A.P[A.F[-1, 1]] - A.P[A.F[-1, 0]], A.P[A.F[-1, 2]] - A.P[A.F[-1, 0]])[2] < 0: A.F = A.F[:, ::-1]
        m = m + A
    a.tuch(m.stoff('farbe') + r.stoff('farbe'), 0.05, 3, (0.15, 0, 1), oben=0.0)


@modell('ShelfSimple', 'Wandbrett', 'Vorräte', wand=False, boden=False, ao=0.12, note='Geschwungene Konsolen')
def wandbrett(a):
    a += quader(1.18, 0.04, 0.27, 'eiche', 0.010, 0, HELL).t(0, 0.09, 0.19)
    for s in (-1, 1): a += platte(np.vstack([spline([(0, -0.19), (0.05, -0.18), (0.06, -0.09), (0.11, -0.03), (0.20, 0.0), (0.21, 0.07)], 4), [[0, 0.07]]]), 0.045, 0.008, 'eiche', MITTEL).r(0, -90, 0).t(s * 0.44 + 0.0225, 0, 0.055)


@modell('SmallBottle', 'Kleines Fläschchen', 'Vorräte', ao=0.03, note='Mit Honigschimmer')
def flaeschchen(a): a += flasche([(0.012, 0), (0.024, 0.004), (0.026, 0.02), (0.026, 0.070), (0.020, 0.084), (0.013, 0.090), (0.013, 0.104)], '#ffd890', '#e89020', 0.75, 20)


def kerzenkreis(a, L):
    for i, (x, z, h, r) in enumerate(L): kerze(a, x, 0.0, z, h, r, '#fff2cc', 2.1 * r, i); a += dreh(spline([(0, 0.0), (r * 1.7, 0.002), (r * 1.4, 0.012), (r * 0.9, 0.02)], 2), 16, 'papier', '#fff0c8', hart=180).t(x, 0, z)


modell('Candles_1', 'Kerzengruppe', 'Ruinen', stufen=2, ao=0.15, note='Flammen flackern')(lambda a: kerzenkreis(a, [(0.0, 0.0, 0.46, 0.085), (0.22, 0.20, 0.34, 0.095), (-0.18, 0.24, 0.20, 0.07), (0.30, -0.16, 0.42, 0.065), (-0.24, -0.10, 0.24, 0.065), (0.05, -0.34, 0.30, 0.075)]))
modell('Candles_2', 'Großer Kerzenkreis', 'Ruinen', stufen=2, ao=0.15, note='Flammen flackern')(lambda a: kerzenkreis(a, [(0.0, 0.05, 0.40, 0.075), (0.20, 0.22, 0.32, 0.08), (-0.20, 0.20, 0.28, 0.07), (0.27, -0.10, 0.46, 0.06), (-0.34, -0.06, 0.48, 0.065), (0.05, -0.32, 0.22, 0.07), (0.42, 0.28, 0.20, 0.06), (-0.10, 0.44, 0.18, 0.06), (-0.15, -0.20, 0.36, 0.06)]))


# ---------------------------------------------------------------- Turmdach und altes Tor
@modell('RoofTowerRoundTiles', 'Turmdach', 'Ruinen', stufen=2, ao=0.7, note='Einzeln gedecktes Walmdach mit Bleispitze')
def turmdach(a):
    B, y0, yk, bk = 2.62, 0.0, 3.05, 0.72; L = np.hypot(B - bk, yk - y0); D = ['#ff8054', '#ff9a70', '#ee6844', '#ffb490', '#e05a38']
    for k in range(4):
        def ort(s, x, k=k):
            q = s / L; h = bk + (B - bk) * q; y = yk + (y0 - yk) * q; T = np.array([0, y0 - yk, B - bk]) / L; N = np.array([0, B - bk, yk - y0]) / L; R = rot(0, 90 * k, 0) if False else None; c, d = [(1, 0), (0, 1), (-1, 0), (0, -1)][k]; f = lambda v: np.array([v[0] * c + v[2] * d, v[1], -v[0] * d + v[2] * c]); return f(np.array([B - x, y, h])), f(T), f(N)
        a += ziegeldach(ort, L, 2 * B, 14, 20, D, 1700 + k, breite=lambda s: (B - bk - (B - bk) * s / L, B + bk + (B - bk) * s / L), moos=0.30)
        e = np.array([[(1, 1), (1, -1), (-1, -1), (-1, 1)][k][0] * bk, yk + 0.03, [(1, 1), (1, -1), (-1, -1), (-1, 1)][k][1] * bk]); f_ = np.array([np.sign(e[0]) * (B + 0.04), y0 + 0.05, np.sign(e[2]) * (B + 0.04)]); a += firstziegel(f_, e, 0.13, 11, D[:2], 1710 + k)
        a += holz((-B + 0.05, -0.20, B - 0.12), (B - 0.05, -0.20, B - 0.12), 0.20, 0.16, MITTEL).r(0, 90 * k, 0)
        for i in range(7): a += holz((-2.1 + 0.7 * i, -0.36, B - 0.5), (-2.1 + 0.7 * i, -0.30, B + 0.05), 0.12, 0.14, HELL, n=(1, 0, 0)).r(0, 90 * k, 0)
        U = np.array([[-B, B], [B, B], [bk * 0.5, bk * 0.5], [-bk * 0.5, bk * 0.5]]); PP = np.array([[-B + 0.05, -0.03, B - 0.05], [B - 0.05, -0.03, B - 0.05], [0, yk, 0]]); F = np.array([[0, 2, 1]]); a += M(PP, np.tile(norm(np.array([0, -(B), -yk])), (3, 1)), uv('eiche', PP[:, 0] * 0.4, PP[:, 1] * 0.03), None, None, F).f(MITTEL).r(0, 90 * k, 0)
    n = 4 / max(S.q, 1e-6); b2 = np.sqrt(2); K = dreh([((bk + 0.10) * b2, yk - 0.06), ((bk + 0.12) * b2, yk + 0.02), (bk * 0.98 * b2, yk + 0.08), (0.10 * b2, 4.85), (0.12 * b2, 4.90), (0.05, 4.98), (0, 4.98)], n, 'metall', '#b4b0bc', 0.4, hart=12); a += K.r(0, 45, 0)
    a += dreh(spline([(0, 6.79), (0.012, 6.55), (0.045, 6.10), (0.075, 5.85), (0.05, 5.72), (0.10, 5.58), (0.05, 5.42), (0.035, 5.25), (0.09, 5.05), (0.10, 4.92)], 4), 18, 'metall', GOLD, 1.0)


@modell('DoorsGothicArchCovered', 'Vernageltes Spitztor', 'Ruinen', ao=0.35, note='Bohlen, Beschläge, schräg vernagelte Latten')
def spitztor(a):
    f = lambda x: 1.95 + 1.22 * np.sqrt(np.maximum(0, 1 - (np.abs(x) / 1.16) ** 1.55)); n = 9; C = ['#e0b88c', '#c89c74', '#f0cca0', '#b88c68']; g = np.random.default_rng(1800)
    for i in range(n):
        x0, x1 = -1.12 + 2.24 * i / n + 0.006, -1.12 + 2.24 * (i + 1) / n - 0.006; t = np.linspace(x1, x0, 4); a += platte(np.vstack([[[x0, 0.0], [x1, 0.0]], np.c_[t, f(t) + g.uniform(-0.02, 0.0)]]), 0.09, 0.012 if S.art == 'voll' else 0.008 if S.art == 'pc' else 0, 'eiche', C[int(g.integers(4))]).t(0, 0, -0.045)
    a += quader(2.28, 0.24, 0.13, 'metall', 0.014, 0, EI2, g=0.5).t(0, 0.12, 0); a += nieten([((x, 0.12, 0.068), (0, 0, 1)) for x in np.linspace(-1.0, 1.0, 9)], 0.028); a += sum((quader(0.85, 0.09, 0.016, 'metall', 0.006, 0, EI2, g=0.5).t(s * 0.68, y, 0.053) for s in (-1, 1) for y in (0.75, 2.05)), M())
    for (x0, y0, x1, y1, c, z) in ((-1.24, 1.02, 1.24, 1.62, 0, 0.07), (-1.20, 0.60, 1.10, 1.30, 1, 0.075), (-1.22, 1.66, 1.24, 0.92, 2, 0.105), (-1.05, 1.22, 1.20, 1.85, 3, 0.072)): a += balken((x0, y0, z - 0.02), (x1, y1, z - 0.02), 0.17, 0.045, C[c], krumm=0.02); a += nieten([((x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, z + 0.026), (0, 0, 1)) for q in (0.05, 0.95)], 0.02)
    a.wiege(efeu([(1.0, 2.9, 0.06), (0.9, 2.3, 0.07), (1.05, 1.7, 0.12), (0.95, 1.1, 0.12)], 130, 1810, streu=0.09), (1.0, 2.9, 0.06), 0.5, 3)

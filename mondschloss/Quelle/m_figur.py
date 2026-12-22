"""Der Händler: alter Magier mit Krempenhut, Bauchladen-Gürtel und Kristallkugel. Kopf und Arme sind eigene Teile."""
from teile import *
from m_licht import wulst
from asset import Motion
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'azgoroth', 'Quelle')); import sdf as D

A = np.array; HAUT = '#e8b592'; ROBE = '#6a4a9a'; SAUM = '#ffd060'; HUT = '#4a3478'; HAAR = '#eef0ff'


def sammel(f, lo, hi, vox, tris, stoff, c, leicht=0.07, **k): return sdfteil(f, A(lo, float), A(hi, float), vox if voll() else vox * 2.2, stoff, c, tris, leicht=leicht, **k)


def koerper(a):
    # Robe mit Falten, Saum mit Goldborte und gestickten Sternen
    n = 9; falte = lambda t, y: 1 + (0.085 * np.sin(t * n) + 0.030 * np.sin(t * 2 * n + 1.2)) * np.clip(1 - y / 0.98, 0, 1) ** 0.8
    P = spline([(0.360, 0.012), (0.372, 0.030), (0.352, 0.12), (0.325, 0.30), (0.285, 0.60), (0.240, 0.85), (0.212, 0.99)], 6); a += dreh(P, 110, 'samt', ROBE, mod=falte if voll() else None, skal=0.8)
    a += dreh([(0.0, 0.040), (0.355, 0.030)][::-1], 40, 'samt', '#2a1c44', laengs=False); w = np.linspace(0, TAU, 111 if voll() else 25)
    for y, r, d in ((0.028, 0.372, 0.0115), (0.105, 0.356, 0.006)): k = (lambda t: falte(t, y)) if voll() else (lambda t: 1); a += rohr([(np.cos(t) * r * k(t), y, np.sin(t) * r * k(t)) for t in w], d, 6, 'seil', KORDEL, geschlossen=True)
    if voll():
        for i in range(9): t = (i + 0.25) * TAU / 9; y = 0.215 + 0.05 * (i % 2); r = np.interp(y, P[:, 1], P[:, 0]) * falte(t, y) + 0.004; a += stern(0.036 - 0.008 * (i % 2), 0.004).r(-8, 90 - np.degrees(t), 0).t(np.cos(t) * r, y, np.sin(t) * r)
    # Schärpe vorn
    f = lambda u, v: (lambda y, x: np.stack([x, y, np.sqrt(np.clip((np.interp(y, P[:, 1], P[:, 0]) * 1.06) ** 2 - x ** 2, 0, None)) + 0.012], -1))(0.99 - 0.86 * v, (u - 0.5) * (0.125 + 0.05 * v)); a += flaeche(f, 6, 26, 'samt', WEIN, dick=0.006, minu=2, minv=6)
    for u in (0.04, 0.96): q = np.linspace(0, 1, 20 if voll() else 7); a += rohr(f(0 * q + u, q) + [0, 0, 0.003], 0.0050, 5, 'seil', KORDEL, zu=False)
    for v, r in ((0.80, 0.045), (0.60, 0.028), (0.42, 0.036)): p = f(A(0.5), A(v)); a += stern(r, 0.004).r(-9, 0, 0).t(p[0], p[1], p[2] + 0.005)
    # Oberkörper, Gürtel mit Schnalle, Taschen, Tränken und Schriftrolle
    a += dreh(spline([(0.205, 0.985), (0.212, 1.07), (0.232, 1.20), (0.232, 1.32), (0.200, 1.42), (0.105, 1.475)], 6), 60, 'samt', ROBE, skal=0.8, mod=(lambda t, y: 1 + 0.012 * np.sin(8 * t + 9 * y)) if voll() else None)
    a += dreh(spline([(0.212, 0.985), (0.228, 0.992), (0.230, 1.025), (0.228, 1.058), (0.210, 1.066)], 3, (1, 3)), 60, 'leder', '#9a6238', 0.2, laengs=False); a += wulst(0.229, 0.996, 0.004, 0.004, 60); a += wulst(0.229, 1.054, 0.004, 0.004, 60)
    a += platte(recht2d(0.082, 0.082, 0.014, 3), 0.014, 0.004, 'metall', GOLD, 1.0).t(0, 1.025, 0.226); a += juwel(0.026, 0.026, 'aqua', '#8ff6ff', 0.014).t(0, 1.025, 0.240)
    for t, k in ((-52, 0), (42, 1), (150, 2), (-140, 3)):
        r = 0.236; R = lambda m: m.r(0, t, 0).t(np.sin(np.radians(t)) * r, 0, np.cos(np.radians(t)) * r)
        if k in (0, 2): a += R(quader(0.086, 0.090, 0.046, 'leder', 0.014, 0, '#a8703c').t(0, 0.950, 0.014) + quader(0.090, 0.046, 0.052, 'leder', 0.012, 0, '#8a5228').t(0, 0.982, 0.015) + niete(0.008).t(0, 0.966, 0.041))
        else:
            from m_moebel import fl
            for j in (-1, 1): a += R((fl(1 if j > 0 else 3, 0.095, (k + j) % 6, 18).t(0, -0.05, 0)).t(j * 0.030, 0.965, 0.016) + rohr([(j * 0.030, 1.000, 0.012), (j * 0.030, 1.030, 0.006)], 0.004, 5, 'seil', KORDEL))
    # Schulterkragen mit Zacken und Borte
    def krag(u, v): t = u * TAU; r = 0.092 + 0.186 * v ** 0.85; zack = 0.020 * np.abs(np.sin(t * 6)) * v ** 4; y = 1.512 - 0.225 * v ** 1.55 + zack; return np.stack([np.sin(t) * r, y, np.cos(t) * r], -1)
    a += flaeche(krag, 72, 12, 'samt', HUT, dick=0.008, minu=16, minv=3); u = np.linspace(0, 1, 97 if voll() else 25); a += rohr(krag(u, 0 * u + 1.0), 0.0075, 6, 'seil', KORDEL, geschlossen=True)
    for i in range(12): p = krag(A((i + 0.5) / 12 * 1.0), A(0.80)); a += stern(0.017, 0.003).r(-38, np.degrees((i + 0.5) / 12 * TAU), 0).t(*(p * [1.02, 1, 1.02] + [0, 0.006, 0])) if voll() else M()
    a += dreh(spline([(0.100, 1.455), (0.108, 1.500), (0.094, 1.545), (0.074, 1.552)], 4), 36, 'samt', HUT, laengs=False); a += wulst(0.093, 1.546, 0.006, 0.005, 36); a += rohr([(0, 1.45, 0), (0, 1.56, 0)], 0.052, 14, 'leder', HAUT)
    p = krag(A(0.0), A(1.0)); a += juwel(0.030, 0.042, 'lila', '#e0a0ff', 0.022).r(-8, 0, 0).t(0, p[1] - 0.045, 0.248); a += stern(0.060, 0.006).r(-8, 0, 0).t(0, p[1] - 0.045, 0.240)
    for s in (-1, 1): a += (dreh(spline([(0, 0), (0.050, 0), (0.054, 0.02), (0.046, 0.06), (0.030, 0.075), (0, 0.075)], 3, (1,)), 20, 'leder', '#7a4a28', laengs=False).s_(1, 0.8, 1.9)).t(s * 0.115, 0.0, 0.300)


def hand(s):
    """Rechte (s = 1) oder linke Hand, Handgelenk im Ursprung, Finger nach −y, Daumen nach vorn (+z), Handfläche nach innen."""
    def f(P):
        d = D.ellipsoid(P, (0, -0.038, 0.004), (0.018, 0.040, 0.033)); d = D.smin(d, D.cone(P, A([0, 0.012, 0]), A([0, -0.02, 0.002]), 0.021, 0.022), 0.012)
        for i, (z, l) in enumerate(((0.026, 0.046), (0.010, 0.053), (-0.006, 0.050), (-0.021, 0.038))): p0 = A([0, -0.066 + 0.004 * abs(i - 1), z]); p1 = p0 + [-0.006 * s, -l * 0.55, z * 0.10]; p2 = p1 + [-0.014 * s, -l * 0.45, 0]; d = D.smin(d, np.minimum(D.cone(P, p0, p1, 0.0092, 0.0084), D.cone(P, p1, p2, 0.0084, 0.0066)), 0.005)
        t0, t1, t2 = A([-0.004 * s, -0.020, 0.026]), A([-0.012 * s, -0.045, 0.050]), A([-0.018 * s, -0.070, 0.056]); return D.smin(d, np.minimum(D.cone(P, t0, t1, 0.0115, 0.0098), D.cone(P, t1, t2, 0.0098, 0.0075)), 0.007)
    return sammel(f, [-0.045, -0.145, -0.045], [0.045, 0.040, 0.075], 0.0040, 3600, 'leder', HAUT, 0.09)


def arm(s, kugel_=False):
    """Weiter Ärmel von der Schulter über den Ellbogen zur Hand, wie bisher angewinkelt."""
    sh, el, hd = A([s * 0.190, 1.372, 0.0]), A([s * 0.305, 1.150, 0.035]), A([s * 0.250, 0.990, 0.205]); p = bogen([sh, sh * 0.55 + el * 0.45 + [s * 0.018, 0, 0], el, el * 0.5 + hd * 0.5 + [s * 0.01, -0.012, 0], hd], 6)
    r = lambda t: 0.088 - 0.016 * np.sin(np.clip(t * 1.6, 0, 1) * np.pi) + 0.045 * np.clip(t - 0.55, 0, 1) ** 1.2 * 2.0; p = np.vstack([p[0] + (p[0] - p[1]) * 0.9 + [-0.030 * s, 0.004, 0], p[0] + (p[0] - p[1]) * 0.5 + [-0.012 * s, 0.004, 0], p]); k0 = 0.10; m = rohr(p, lambda t: r(np.clip((t - k0) / (1 - k0), 0, 1)) * np.clip(np.sin(np.clip(t / 0.17, 0, 1) * np.pi / 2), 0.05, 1) ** 0.7, 30, 'samt', ROBE, skal=0.8, zu=True); v = hd - p[-3]; v /= np.linalg.norm(v); x = np.cross([0, 1.0, 0], v); x /= np.linalg.norm(x); y = np.cross(v, x); re = r(1.0)
    ring_ = lambda q, k, dd, st='seil', c=KORDEL: rohr([hd + v * q + (x * np.cos(t) + y * np.sin(t)) * k for t in np.linspace(0, TAU, 41 if voll() else 15)], dd, 7, st, c, geschlossen=True); m = m + ring_(0.002, re, 0.011) + ring_(-0.045, re * 0.985, 0.006); m = m + rohr([hd - v * 0.02, hd + v * 0.0015], re * 0.96, 24, 'samt', '#1c1230')
    m = m + sum((stern(0.016, 0.003).mat(np.stack([np.cross(v, x * np.cos(t) + y * np.sin(t)), v, x * np.cos(t) + y * np.sin(t)], 1)).t(*(hd - v * 0.022 + (x * np.cos(t) + y * np.sin(t)) * (re + 0.001))) for t in np.linspace(0, TAU, 9)[:-1]), M()) if voll() else m
    h = hand(s)
    if kugel_: h = h.r(0, 0, s * 78).r(-8, 0, 0) if False else h.r(-90, 0, 0).r(0, 0, s * 90)   # Handfläche nach oben
    else: h = h.r(-52, 0, 0)
    m = m + h.t(*(hd + v * 0.012)); return m, sh, hd + v * 0.012


def kopf(a, y0=0.0):
    """Kopf mit Bart, Brauen und Krempenhut; Ursprung am Hals (im Spiel 1,5 m über dem Boden)."""
    H = 0.13; T = lambda m: m.t(0, y0, 0)
    def f(P):
        q = P - [0, H, 0]; b = q.copy(); b[:, 0] = np.abs(b[:, 0]); d = D.ellipsoid(q, (0, 0.012, -0.008), (0.098, 0.116, 0.106)); d = D.smin(d, D.ellipsoid(q, (0, -0.060, 0.030), (0.070, 0.056, 0.066)), 0.03); d = D.smin(d, D.ellipsoid(b, (0.046, -0.022, 0.076), (0.030, 0.026, 0.026)), 0.02)
        d = D.smin(d, D.cone(q, A([0, 0.028, 0.098]), A([0, -0.012, 0.128]), 0.013, 0.0205), 0.014); d = D.smin(d, D.ellipsoid(b, (0.015, -0.016, 0.115), (0.011, 0.009, 0.012)), 0.007); d = D.smin(d, D.ellipsoid(b, (0.040, 0.046, 0.086), (0.032, 0.012, 0.020)), 0.012); d = D.smax(d, -D.ellipsoid(b, (0.038, 0.020, 0.108), (0.022, 0.015, 0.012)), 0.008)
        o = D.smax(D.ellipsoid(b, (0.106, -0.004, -0.004), (0.014, 0.036, 0.024)), -D.ellipsoid(b, (0.118, -0.002, 0.006), (0.010, 0.022, 0.014)), 0.004); d = D.smin(d, o, 0.007); return D.smin(d, D.cone(P, A([0, -0.03, -0.012]), A([0, 0.06, -0.005]), 0.050, 0.052), 0.02)
    a_ = sammel(f, [-0.14, -0.04, -0.14], [0.14, 0.28, 0.17], 0.0062, 9000, 'leder', HAUT, 0.06); rot_ = np.exp(-((np.abs(a_.P[:, 0]) - 0.052) ** 2 + (a_.P[:, 1] - H + 0.024) ** 2 + (a_.P[:, 2] - 0.095) ** 2) / 0.022 ** 2) + np.exp(-((a_.P[:, 0]) ** 2 + (a_.P[:, 1] - H + 0.012) ** 2 + (a_.P[:, 2] - 0.140) ** 2) / 0.020 ** 2); a_.C = a_.C * (1 - 0.30 * rot_[:, None] * A([0, 1.0, 0.9])); m = a_
    for s in (-1, 1):
        m = m + kugel(0.0148, 16, 'papier', '#ffffff').t(s * 0.0375, H + 0.019, 0.0895) + kugel(0.0088, 12, 'metall', '#3a78c0').t(s * 0.0370, H + 0.019, 0.0975) + kugel(0.0050, 10, 'metall', '#0c0a14').t(s * 0.0368, H + 0.0190, 0.1022) + (kugel(0.0020, 6, 'papier', '#ffffff').t(s * 0.0368 + 0.003, H + 0.0230, 0.1062) if voll() else M())
        lid = lambda u, v, s=s: (lambda w, e: np.stack([s * 0.0375 + np.sin(w) * np.cos(e) * 0.0162, H + 0.019 + np.sin(e) * 0.0162, 0.0895 + np.cos(w) * np.cos(e) * 0.0162], -1))((u - 0.5) * 2.6, 0.62 + v * 0.75); m = m + flaeche(lid, 10, 4, 'leder', HAUT, dick=0.0014, minu=3, minv=1)
        for k in range(9 if voll() else 3): t = k / (8 if voll() else 2); p0 = A([s * (0.012 + 0.052 * t), H + 0.054 + 0.012 * np.sin(t * np.pi) - 0.004 * t, 0.107 - 0.028 * t ** 2]); m = m + rohr(bogen([p0, p0 + [s * 0.010, 0.010, 0.010], p0 + [s * 0.024, 0.006 - 0.012 * t, 0.010]], 4), lambda t_: (0.0068 if voll() else 0.012) * (1 - t_ ** 2 * 0.85), 6, 'samt', HAAR)
    # Bart aus Strähnen, Schnurrbart, Haare
    g = np.random.default_rng(5); n = 66 if voll() else 15
    for i in range(n):
        u = 2 * (i + 0.5) / n - 1; lage = i % 3; w = u * 1.55; p0 = A([np.sin(w) * (0.086 - 0.006 * lage), H - 0.040 - 0.036 * np.cos(w) + 0.012 * abs(u), 0.022 + np.cos(w) * (0.066 + 0.008 * lage)]); L = (0.29 - 0.17 * abs(u) ** 1.2) * (1 - 0.12 * lage) * g.uniform(0.9, 1.08); mx = p0[0] * 0.42 + 0.010 * np.sin(i * 1.7); q_ = lambda y_: 0.098 + 0.186 * np.clip((0.012 - y_) / 0.225, 0, 1) ** 0.548; z_ = lambda y_, x_: np.sqrt(max(0.0, q_(y_) ** 2 - x_ ** 2)) + 0.010 + 0.007 * lage; y1, y2, y3 = p0[1] - L * 0.34, p0[1] - L * 0.70, p0[1] - L; x1, x2 = p0[0] * 1.02, mx * 1.5 + 0.006 * np.sin(i); p = bogen([p0, [x1, y1, max(p0[2] + 0.020, z_(y1, x1))], [x2, y2, z_(y2, x2) + 0.012 * (1 - abs(u))], [mx, y3, z_(y3, mx) + 0.006 * np.sin(i * 1.3)]], 5); m = m + rohr(p, lambda t: (0.0135 if voll() else 0.026) * np.clip(np.sin((0.16 + 0.84 * t) * np.pi), 0, 1) ** 0.6 + 0.0012, 7, 'samt', HAAR)
    for s in (-1, 1):
        for k in range(6 if voll() else 2): q = k / 5; p = bogen([(s * 0.004, H - 0.036 - 0.003 * k, 0.128 - 0.002 * k), (s * (0.032 + 0.004 * k), H - 0.046 - 0.004 * k, 0.128 - 0.003 * k), (s * (0.068 + 0.004 * k), H - 0.052 - 0.012 * k, 0.106), (s * (0.090 + 0.003 * k), H - 0.034 - 0.018 * k, 0.092)], 5); m = m + rohr(p, lambda t: (0.0088 if voll() else 0.014) * (1 - t ** 1.7 * 0.92), 7, 'samt', HAAR)
        for k in range(11 if voll() else 3): w = np.radians(98 + (k / (10 if voll() else 2)) * 78); p0 = A([s * np.sin(w) * 0.102, H + 0.066, np.cos(w) * 0.108]); m = m + rohr(bogen([p0, p0 * [1.13, 1, 1.13] + [0, -0.045, 0], p0 * [1.16, 1, 1.16] + [0, -0.105 - 0.02 * (k % 2), 0], p0 * [1.22, 1, 1.25] + [0, -0.138 - 0.02 * (k % 3), 0]], 5), lambda t: (0.0165 if voll() else 0.034) * (1 - 0.80 * t ** 2), 7, 'samt', HAAR)
    a += T(m); y = H + 0.094; kipp = lambda m: m.t(0, -y, 0).r(-7, 0, 0).t(0, y, -0.006)
    # Hut mit geschwungener Krempe, geknickter Spitze, Borte, Feder und Sternanhänger
    def kr(u, v): t = u * TAU; r = 0.098 + 0.200 * v; return np.stack([np.sin(t) * r * 1.04, y + 0.010 + (0.024 * np.cos(2 * t) + 0.034 * np.cos(t) - 0.010 * np.sin(3 * t)) * v ** 1.6 - 0.020 * v * (1 - v), np.cos(t) * r], -1)
    h = flaeche(kr, 72, 10, 'samt', HUT, dick=0.011, minu=20, minv=3); u = np.linspace(0, 1, 97 if voll() else 25); h = h + rohr(kr(u, 0 * u + 1.0) + [0, -0.004, 0], 0.0085, 7, 'seil', KORDEL, geschlossen=True)
    ax = lambda t: np.stack([0.055 * t ** 2.0 + 0.055 * np.clip(t - 0.62, 0, 1) ** 1.3, y + 0.004 + 0.300 * t - 0.22 * np.clip(t - 0.70, 0, 1) ** 1.6 * 1.6, -0.045 * t - 0.135 * np.clip(t - 0.45, 0, 1) ** 1.4], -1)
    t = np.linspace(0, 1, 27 if voll() else 9); h = h + rohr(ax(t), lambda q: 0.117 * (1 - q) ** 0.80 + 0.012 + (0.0035 * np.sin(q * 34) * np.clip(q * 4, 0, 1) if voll() else 0), 36, 'samt', HUT, up=(0, 0, 1), skal=0.8)
    h = h + dreh([(0.1215, y + 0.010), (0.1270, y + 0.014), (0.1180, y + 0.052), (0.1125, y + 0.056)], 44, 'samt', WEIN, laengs=False).t(0.0, 0, -0.002); h = h + wulst(0.1255, y + 0.013, 0.005, 0.004, 44).t(0, 0, -0.002) + wulst(0.1165, y + 0.053, 0.005, 0.004, 44).t(0, 0, -0.002); h = h + platte(recht2d(0.052, 0.050, 0.008, 3), 0.008, 0.002, 'metall', GOLD, 1.0).r(-14, 0, 0).t(0, y + 0.034, 0.118) + juwel(0.015, 0.018, 'aqua', '#8ff6ff', 0.010).r(-14, 0, 0).t(0, y + 0.036, 0.127)
    for i, (w, q, r) in enumerate(((40, 0.30, 0.020), (-35, 0.36, 0.024), (110, 0.24, 0.018), (-110, 0.28, 0.020), (170, 0.34, 0.022), (5, 0.50, 0.015))): c = ax(A(q)); rr = 0.117 * (1 - q) ** 0.80 + 0.013; h = h + stern(r, 0.003).r(-24, w, 0).t(c[0] + np.sin(np.radians(w)) * rr, c[1], c[2] + np.cos(np.radians(w)) * rr) if voll() else h
    kiel = bogen([(0.108, y + 0.028, 0.030), (0.150, y + 0.120, 0.000), (0.200, y + 0.200, -0.060), (0.215, y + 0.235, -0.140)], 6); K = np.linspace(0, 1, len(kiel)); pf = lambda v: np.stack([np.interp(v, K, kiel[:, j]) for j in range(3)], -1); h = h + rohr(kiel, lambda t: 0.0036 * (1 - 0.7 * t), 6, 'papier', '#fff0d0')
    for s in (-1, 1): h = h + flaeche(lambda u, v, s=s: pf(0.18 + 0.82 * v) + np.stack([0.25 * u * 0.03 + 0 * v, 0.35 * u * 0.03 * s, s * u * 0.036 * np.sin(np.clip(v * 0.93 + 0.07, 0, 1) * np.pi) ** 0.55 * (1 - 0.22 * (np.sin(v * 27) > 0.8)) - 0.016 * u], -1), 4, 26, 'papier', '#ffffff', dick=0.001, minu=2, minv=6, col=lambda u, v: lin('#ff8a50') * (1 - v[..., None]) + lin('#ffe080') * v[..., None])
    a += T(kipp(h)); e = ax(A(1.0)); e = rot(-7, 0, 0) @ (e - [0, y, 0]) + [0, y, -0.006]; a.teil(T(rohr([(0, 0, 0), (0, -0.030, 0)], 0.0022, 5, 'seil', KORDEL).t(*e) + (platte(stern2d(5, 0.012, 0.028), 0.008, 0.002, 'metall', '#ffe080').t(0, 0, -0.004).stoff('gluehen')).t(e[0], e[1] - 0.055, e[2])), (e[0], e[1] + y0, e[2]), pendelt(14, 6, (0, 0, 1)))


def arme(a):
    m, sh, hd = arm(-1); a.teil(m, tuple(sh), pendelt(1.6, 3, (1, 0, 0)), name='MO_Haendler_Arm_L')
    m, sh, hd = arm(1, True); a.teil(m, tuple(sh), pendelt(1.6, 3, (1, 0, 0), ph=0.4), name='MO_Haendler_Arm_R'); o = hd + [0.0, 0.095, 0.075]
    a.teil(kugel(0.052, 30, 'metall', '#b890ff').stoff('lila').verlauf('#7a50e0', '#e8c8ff').t(*o) + (sum((stern(0.012, 0.002, 6).r(-e_, w, 0).t(*(o + 0.0525 * A([np.sin(np.radians(w)) * np.cos(np.radians(e_)), np.sin(np.radians(e_)), np.cos(np.radians(w)) * np.cos(np.radians(e_))]))) for w, e_ in ((0, 10), (70, -20), (140, 25), (215, -5), (290, 30))), M()) if voll() else M()), tuple(o), dreht(2, bob=0.012, bob_c=4)); a.licht.append(tuple(o))


def clip_winken(q):
    """Linker Arm hebt sich und winkt dreimal."""
    from gltf import quat_axis, qfix; t = np.linspace(0, 3.6, 55); p = next(p for p in q.teile if p.get('name') == 'MO_Haendler_Arm_L'); e = np.clip(t / 0.7, 0, 1) * np.clip((3.6 - t) / 0.7, 0, 1); e = e * e * (3 - 2 * e); w = np.sin((t - 0.7) * TAU * 1.25) * np.clip((t - 0.6) / 0.3, 0, 1) * np.clip((3.0 - t) / 0.3, 0, 1)
    def mul(a, b): ax, ay, az, aw = a; bx, by, bz, bw = b; return A([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz])
    return [(p['_k'], 'rotation', t, qfix([mul(quat_axis((0, 0, 1), -0.35 * e_ + 0.24 * w_), quat_axis((1, 0, 0), -1.75 * e_)) for e_, w_ in zip(e, w)]))]


@modell('Haendler', 'Händler', 'Figuren', 'Der Händler im Laden (aus Code)', ao=0.30, kit='einzeln', note='Atmet, Kristallkugel schwebt; zusätzlicher Clip „Winken“. Im Kit als Körper und Kopf, damit er dem Spieler nachschaut')
def haendler(a): koerper(a); kopf(a, 1.5); arme(a); a.clips.append(('Winken', clip_winken))


@modell('Haendler_Koerper', 'Händler: Körper', 'Figuren', 'Der Händler im Laden (aus Code)', anzahl=1, ao=0.30, kit='kit')
def haendler_k(a): koerper(a); arme(a)
@modell('Haendler_Kopf', 'Händler: Kopf', 'Figuren', 'Der Händler im Laden (aus Code)', anzahl=1, ao=0.15, boden=False, kit='kit', note='Ursprung am Hals, 1,5 m über dem Boden')
def haendler_h(a): kopf(a)

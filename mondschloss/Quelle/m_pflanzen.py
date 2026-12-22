"""Topfpflanzen: glasierte Töpfe, echte gewölbte Blätter, leises Wiegen."""
from teile import *
from m_moebel import blattband, band_rund
from m_haus import blume
from m_licht import wulst


def topf(a, r=0.165, h=0.30, c='#4a9a9a', c2='#f6bc50', fuss=True, bandstoff='gold'):
    a += dreh(spline([(0, 0.0), (r * 0.66, 0.0), (r * 0.72, 0.012), (r * 0.70, 0.030), (r * 0.86, h * 0.42), (r * 0.93, h * 0.78), (r * 0.88, h * 0.86), (r * 1.0, h * 0.90), (r * 1.02, h * 0.97), (r * 0.96, h), (r * 0.86, h * 0.985), (r * 0.84, h * 0.90)], 4, (1,)), 36, 'leder', c, 0.35, laengs=False, hart=60)
    b = band_rund(r * 0.905, h * 0.60, h * 0.17, bandstoff, n=36); a += b.mat(np.diag([1, 1, 1])); a += wulst(r * 0.985, h * 0.945, 0.006, 0.006, 36); a += wulst(r * 0.875, h * 0.485, 0.005, 0.006, 36); a += wulst(r * 0.915, h * 0.72, 0.005, 0.006, 36)
    a += dreh([(r * 0.86, h * 0.90), (r * 0.5, h * 0.93), (0, h * 0.95)], 24, 'erde', '#fff0e0', laengs=False)
    if voll():
        g = np.random.default_rng(3)
        for k in range(14): w, d = g.uniform(0, TAU), g.uniform(0.2, 0.8) * r * 0.85; a += kugel(g.uniform(0.006, 0.014), 7, 'stein', '#d8c8b0', sy=0.7).t(np.cos(w) * d, h * 0.935, np.sin(w) * d)
    if fuss: a += dreh(spline([(0, -0.0), (r * 0.98, 0), (r * 1.05, 0.010), (r * 0.98, 0.016), (r * 0.74, 0.012)], 3, (1,)), 32, 'leder', c, 0.35, laengs=False)


def kristallblume(a, p, s, mat='gluehen', c='#ffd070', ph=0.0, mo=None):
    q = kristall(0.020 * s, 0.085 * s, 6, mat, c, 0.35) + (sum((flaeche(lambda u, v: np.stack([(u - 0.5) * 0.024 * s * np.sin(np.clip(v * 0.9 + 0.1, 0, 1) * np.pi), -0.035 * s + 0.050 * s * v, 0.010 * s + 0.020 * s * v ** 0.6], -1), 2, 4, 'blatt', '#7ad08a', minu=2, minv=2).r(0, k * 90, 0) for k in range(4)), M()) if voll() else M())
    return q.t(*p)


@modell('Pflanze_3', 'Sternkaktus', 'Pflanzen', anzahl=2, ao=0.15, note='Blüten pulsieren sanft')
def kaktus(a):
    topf(a, 0.165, 0.30, '#c8704c'); g = np.random.default_rng(5)
    def saeule(h, r, n=12): return dreh(spline([(0, 0), (r * 0.72, 0.0), (r * 0.92, h * 0.18), (r, h * 0.50), (r * 0.94, h * 0.78), (r * 0.62, h * 0.94), (0, h)], 6, (1,)), 72, 'samt', '#5fa85a', laengs=False, mod=(lambda t, y: 1 + 0.10 * np.cos(n * t) - 0.04) if voll() else None).verlauf('#8ab070', '#ffffff')
    teile = [((0, 0.27, 0), 0.545, 0.118, 0, 0), ((0.085, 0.42, 0.02), 0.20, 0.050, -48, 8), ((-0.080, 0.50, 0.0), 0.17, 0.045, 50, -6)]
    for (x, y, z), h, r, wz, wx in teile:
        m = saeule(h, r, 12 if r > 0.1 else 8)
        if voll():
            n = 12 if r > 0.1 else 8
            for i in range(n):
                for j in range(9 if r > 0.1 else 5):
                    v = (j + 0.6 + 0.4 * (i % 2)) / (9.6 if r > 0.1 else 5.6); R = np.interp(v, [0, 0.18, 0.5, 0.78, 0.94, 1], [r * 0.72, r * 0.92, r, r * 0.94, r * 0.62, 0]) * 1.055; w = i * TAU / n; d = np.array([np.cos(w), 0.25 + 0.6 * v, np.sin(w)]); p = np.array([np.cos(w) * R, v * h, np.sin(w) * R])
                    for q in (-0.5, 0, 0.5): e = d + np.array([-np.sin(w), 0, np.cos(w)]) * q; e /= np.linalg.norm(e); m = m + rohr([p, p + e * 0.022], lambda t: 0.0015 * (1 - 0.8 * t), 3, 'papier', '#fff4d8', zu=False)
        a += m.r(wx, 0, wz).t(x, y, z)
    for k, (x, y, z, s, c) in enumerate(((0, 0.812, 0, 1.5, '#ff9ac0'), (0.232, 0.552, 0.048, 0.9, '#ffc870'), (-0.212, 0.612, -0.018, 0.85, '#ff9ac0'))): a.teil(blume(0.042 * s, c, 8).t(x, y, z) + blume(0.028 * s, '#fff0d0', 6).t(x, y + 0.008 * s, z), (x, y, z), pulst(0.07, 3, ph=k * 0.3))


@modell('Pflanze_4', 'Bogenhanf mit Goldrand', 'Pflanzen', anzahl=2, ao=0.18, note='Blätter wiegen sich')
def hanf(a):
    topf(a, 0.165, 0.30, '#3f78b0'); g = np.random.default_rng(6); n = 13 if voll() else 7
    for k in range(n):
        w = k * 2.39996; d = 0.030 + 0.055 * (k / n) ** 0.7; h = 0.62 - 0.30 * (k / n) + g.uniform(-0.03, 0.03); x, z = np.cos(w) * d, np.sin(w) * d; nei = 0.16 * (k / n) + 0.02; b = 0.036; dr = g.uniform(-1, 1)
        def fn(u, v, w=w, h=h, dr=dr, nei=nei): s = 2 * u - 1; br = b * (0.72 + 0.42 * np.sin(np.clip(v * 1.05, 0, 1) * np.pi)) * np.clip((1.0 - v) * 5.5, 0, 1) ** 0.6; t = w + np.pi / 2 + dr * v * 0.9; q = 0.35 * br * (1 - s * s); return np.stack([np.cos(t) * br * s + np.cos(w) * (nei * h * v * v * 1.6 - q), h * v, np.sin(t) * br * s + np.sin(w) * (nei * h * v * v * 1.6 - q)], -1)
        def farbe(u, v): s = np.abs(2 * u - 1); rand = np.clip((s - 0.72) / 0.10, 0, 1)[..., None]; quer = (0.75 + 0.25 * np.sin(v * 46 + 3 * np.sin(u * 5)))[..., None]; return (lin('#4f9a5a') * quer) * (1 - rand) + lin('#f4dc80') * rand
        m = flaeche(fn, 8, 14, 'samt', dick=0.005 if voll() else 0, minu=4 if voll() else 2, minv=4, col=farbe if voll() else (lambda u, v: np.ones(u.shape + (3,)) * lin('#6aa860'))); a.teil(m.t(x, 0.27, z), (x, 0.28, z), pendelt(1.6, 2 + k % 2, (np.sin(w), 0, -np.cos(w)), ph=g.uniform()))


@modell('Pflanze_6', 'Mondfarn mit Lichtknospen', 'Pflanzen', anzahl=4, ao=0.22, note='Wedel wiegen sich, Lichtknospen glühen')
def farn(a):
    topf(a, 0.170, 0.33, '#7c5ab0'); g = np.random.default_rng(7); n = 15 if voll() else 9
    for k in range(n):
        w = k * 2.39996 + g.uniform(-0.2, 0.2); L = 0.62 - 0.12 * ((k * 0.37) % 1); st = 0.95 - 0.55 * (k / n); p = np.array([(np.cos(w) * L * (0.78 * q * (1.1 - 0.25 * st)), 0.30 + L * (st * 1.35 * q - (0.55 + 0.35 * st) * q * q), np.sin(w) * L * (0.78 * q * (1.1 - 0.25 * st))) for q in np.linspace(0, 1, 9)]); m = M()
        if voll():   # Farnwedel: Rippe mit Fiederblättchen
            m = rohr(p, lambda t: 0.0045 * (1 - 0.7 * t), 5, 'blatt', '#5a9a4a', zu=False); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
            for i in range(17):
                q = 0.12 + 0.87 * i / 16; c = np.array([np.interp(q * 8, range(9), p[:, j]) for j in range(3)]); t = np.array([np.interp(q * 8, range(9), T[:, j]) for j in range(3)]); s = np.cross(t, [0, 1.0, 0]); s /= np.linalg.norm(s); l = 0.115 * np.sin((0.12 + 0.88 * q) * np.pi * 0.96) ** 0.7 + 0.012
                for sg in (-1, 1): e = s * sg * 0.92 + t * 0.42; o = np.cross(e, t); o /= np.linalg.norm(o); o = o * np.sign(o[1]); br = np.cross(o, e); f = lambda u, v: c + e * (v * l)[..., None] + br * ((u - 0.5) * 0.030 * np.sin(np.clip(v * 0.88 + 0.12, 0, 1) * np.pi) ** 0.7)[..., None] - o * (0.25 * l * v ** 2 + 0.004 * (2 * u - 1) ** 2 * 0)[..., None]; m = m + flaeche(f, 2, 3, 'blatt', '#6ab86a' if (i + k) % 3 else '#8ad07a', minu=1, minv=2)
        else: m = blattband(p, 0.055, '#5aa85a')
        a.teil(m, (0, 0.30, 0), pendelt(2.2, 2 + k % 3, (np.sin(w), 0, -np.cos(w)), ph=g.uniform()))
    for k in range(6):
        w = k * 1.047 + 0.3; h = 0.42 + 0.10 * (k % 3); p = bogen([(0, 0.31, 0), (np.cos(w) * 0.08, 0.31 + h * 0.6, np.sin(w) * 0.08), (np.cos(w) * 0.21, 0.31 + h, np.sin(w) * 0.21), (np.cos(w) * 0.28, 0.31 + h * 0.93, np.sin(w) * 0.28)], 5); m = rohr(p, 0.0038, 5, 'blatt', '#8ac880', zu=False); q = kristallblume(a, (0, 0, 0), 1.0, 'gluehen', '#ffd890').t(p[-1][0], p[-1][1] - 0.040, p[-1][2]); a.teil(m + q, (0, 0.31, 0), pendelt(2.6, 3, (np.sin(w), 0, -np.cos(w)), ph=k / 6)); a.licht.append(tuple(p[-1] - [0, 0.04, 0])) if k % 3 == 0 else None


@modell('Pflanze_7', 'Monstera im Goldtopf', 'Pflanzen', anzahl=2, ao=0.22, note='Große Blätter wiegen sich')
def monstera(a):
    topf(a, 0.170, 0.31, '#48905c'); g = np.random.default_rng(8); n = 10 if voll() else 7
    # Blattumriss: Herzform mit tiefen Einschnitten
    def umriss():
        P = [(0, -0.02)]; k = 6
        for i in range(k): t0, t1 = i / k, (i + 0.72) / k; R = lambda t: (0.50 * np.sin(np.pi * (0.10 + 0.90 * t) ** 0.62) ** 0.75 + 0.02, -0.16 + 1.16 * t ** 1.05); a0, a1 = R(t0 + 0.02), R(t1); P += [a0, tuple(np.array(R((t0 + t1) / 2)) * [1.06, 1.0]), a1] + ([(a1[0] * 0.40, a1[1] + 0.035)] if i < k - 1 else [])
        P += [(0, 1.05)]; P = np.array(P); return np.vstack([P, (P * [-1, 1])[::-1][1:-1]])
    U = umriss()
    for k in range(n):
        w = k * 2.39996; L = 0.30 - 0.07 * (k / n); h = 0.52 - 0.28 * (k / n) + g.uniform(-0.03, 0.03); d = 0.13 + 0.17 * (k / n); e = np.array([np.cos(w), 0, np.sin(w)]); s = np.array([-np.sin(w), 0, np.cos(w)]); kopf = np.array([0, 0.30 + h, 0]) + e * d
        stiel = bogen([(0, 0.29, 0), tuple(e * d * 0.35 + [0, 0.29 + h * 0.62, 0]), tuple(kopf)], 6); m = rohr(stiel, lambda t: 0.0085 * (1 - 0.35 * t), 7, 'blatt', '#6ab060', zu=False)
        if voll():
            I = earcut_flaeche(U); Q, F = I; x, y = Q[:, 0] * L * 0.95, Q[:, 1] * L; hang = -0.12 * y - 0.95 * y * np.abs(y) / L * 0.55 - 0.32 * np.abs(x) * (np.abs(x) / L) + 0.012 * np.sin(x * 60); P = kopf + e * (y * 0.80)[:, None] + s * x[:, None] + np.array([0, 1.0, 0]) * hang[:, None]; N = normalen(P, F); N = N if N[:, 1].mean() > 0 else -N; fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); F = F if (fn * N[F[:, 0]]).sum() > 0 else F[:, ::-1]
            u_ = uv('blatt', 0.1 + 0.8 * np.clip(Q[:, 1], 0, 1), np.clip(Q[:, 0] + 0.5, 0, 1), 0.25 * (k % 4), band=True); C = np.repeat((0.80 + 0.45 * np.clip(Q[:, 1], 0, 1))[:, None], 3, 1); C = C * (1 - 0.0 * C); c = ('#5cae5c', '#4a9a58', '#74bc62')[k % 3]; m = m + M(P, N, u_, C, None, F).f(c) + M(P - N * 0.003, -N, u_, C * 0.75, None, F[:, ::-1]).f(c); m = m + rohr(np.array([kopf + e * (y_ * 0.80 * L) + [0, -0.12 * y_ * L - 0.522 * y_ * abs(y_) * L + 0.004, 0] for y_ in np.linspace(0, 0.95, 8)]), lambda t: 0.0042 * (1 - 0.8 * t), 5, 'blatt', '#c8e8a0', zu=False)
        else: p = np.array([kopf + e * (y_ * 0.8 * L) + [0, -0.12 * y_ * L - 0.522 * y_ * y_ * L, 0] for y_ in np.linspace(-0.12, 1.0, 5)]); m = m + blattband(p, L * 0.46, '#5cae5c', sp=0.75)
        a.teil(m, (0, 0.30, 0), pendelt(1.8, 2 + k % 2, (np.sin(w), 0, -np.cos(w)), ph=g.uniform()))


def earcut_flaeche(U, teilung=9):
    """Umriss mit inneren Stützpunkten vernetzen (damit sich das Blatt wölben kann)."""
    import mapbox_earcut as ec
    P = np.asarray(U, float); V, F = [], []; ys = np.linspace(P[:, 1].min(), P[:, 1].max(), teilung + 1); xs = np.linspace(-0.6, 0.6, 9); idx = {}
    def schnitt(poly, a, b, c):   # Halbebene a*x+b*y<=c
        out = []
        for i in range(len(poly)):
            p, q = poly[i], poly[(i + 1) % len(poly)]; dp, dq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
            if dp <= 0: out.append(p)
            if dp * dq < 0: t = dp / (dp - dq); out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        return out
    t = ec.triangulate_float64(np.ascontiguousarray(P), np.array([len(P)], np.uint32)).reshape(-1, 3)
    for tr in t:
        for j in range(teilung):
            q = schnitt(schnitt([tuple(P[k]) for k in tr], 0, 1, ys[j + 1]), 0, -1, -ys[j])
            if len(q) < 3: continue
            for i in range(8):
                z = schnitt(schnitt(q, 1, 0, xs[i + 1]), -1, 0, -xs[i])
                if len(z) < 3: continue
                I = []
                for p in z: k = (round(p[0], 5), round(p[1], 5)); idx.setdefault(k, len(idx)); I.append(idx[k])
                F += [(I[0], I[m], I[m + 1]) for m in range(1, len(I) - 1)]
    V = np.array(list(idx.keys())); F = np.array(F); ok = np.abs(kreuz2(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])) > 1e-9; F = F[ok]; s = kreuz2(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) < 0; F[s] = F[s][:, ::-1]; return V, F


@modell('Pflanze_8', 'Kristallbäumchen', 'Pflanzen', anzahl=3, ao=0.25, note='Krone wiegt sich, Kristallblüten drehen sich')
def baeumchen(a):
    topf(a, 0.170, 0.34, '#2f6ab0'); g = np.random.default_rng(9)
    st = bogen([(0, 0.31, 0), (0.045, 0.52, 0.02), (-0.040, 0.76, -0.02), (0.020, 1.00, 0.01), (0.0, 1.16, 0.0)], 6); a += rohr(st, lambda t: 0.032 * (1 - 0.62 * t) + 0.006 * np.sin(t * 40) * (1 - t) * 0.4, 14, 'nuss', '#fff0e0')
    if voll():   # Ranke um den Stamm, Wurzeln
        a += rohr([np.array([np.interp(t, np.linspace(0, 1, len(st)), st[:, j]) for j in range(3)]) + 0.036 * (1 - 0.55 * t) * np.array([np.cos(t * 17), 0, np.sin(t * 17)]) for t in np.linspace(0, 0.9, 60)], 0.0045, 6, 'metall', GOLD, 1.0)
        for k in range(5): w = k * 1.26; a += rohr(bogen([(0, 0.38, 0), (np.cos(w) * 0.05, 0.335, np.sin(w) * 0.05), (np.cos(w) * 0.115, 0.312, np.sin(w) * 0.115)], 4), lambda t: 0.013 * (1 - 0.75 * t), 7, 'nuss', '#fff0e0')
    aeste = [((0.0, 1.16, 0), 0.10, 90, 0.17), ((0.01, 0.94, 0), 0.20, 20, 0.15), ((-0.02, 0.84, 0), 0.20, 155, 0.14), ((0.0, 1.02, 0), 0.18, 265, 0.14), ((0.01, 1.05, 0), 0.15, 75, 0.13)]
    for k, ((x, y, z), l, wg, R) in enumerate(aeste):
        w = np.radians(wg); e = np.array([np.cos(w), 0.55, np.sin(w)]) * l if k else np.array([0, 0.10, 0]); c = np.array([x, y, z]) + e; m = rohr(bogen([(x, y, z), tuple(np.array([x, y, z]) + e * [0.6, 0.35, 0.6]), tuple(c)], 4), lambda t: 0.013 * (1 - 0.5 * t), 8, 'nuss', '#fff0e0') if k else M()
        n = 70 if voll() else 13
        for i in range(n):   # Blattwolke
            u = 1 - 2 * (i + 0.5) / n; q = np.sqrt(1 - u * u); f = i * 2.39996; d = np.array([np.cos(f) * q, u, np.sin(f) * q]); r = R * g.uniform(0.62, 1.0); p = c + d * [r, r * 0.78, r]; b = (0.052 if voll() else 0.105) * g.uniform(0.8, 1.2); t = np.cross(d, [0.3, 1, 0.2]); t /= np.linalg.norm(t); s = np.cross(t, d); w2 = g.uniform(0, TAU); t, s = t * np.cos(w2) + s * np.sin(w2), s * np.cos(w2) - t * np.sin(w2)
            fn = lambda u_, v_: p + t * ((v_ - 0.35) * b * 1.6)[..., None] + s * ((u_ - 0.5) * b * np.sin(np.clip(v_ * 0.88 + 0.10, 0, 1) * np.pi) ** 0.7)[..., None] + d * (0.012 * (1 - (2 * v_ - 1) ** 2) - 0.010 * np.abs(2 * u_ - 1))[..., None]; bl = flaeche(fn, 2, 3 if voll() else 2, 'blatt', ('#3f9a8a', '#54b49a', '#6cc8a4')[i % 3], minu=2, minv=2, beid=False); s_ = np.sign((bl.N * d).sum()); bl = bl if s_ > 0 else M(bl.P, -bl.N, bl.U, bl.C, bl.G, bl.F[:, ::-1]); bl.N = bl.N * 0.4 + d * 0.6; bl.N /= np.linalg.norm(bl.N, axis=1, keepdims=True); m = m + bl
        m = m + kugel(R * 0.70, 14, 'samt', '#1f5a50', sy=0.78).t(*c); pv = (x, y, z); a.teil(m, pv, pendelt(1.5, 2 + k % 2, (np.sin(w), 0, -np.cos(w)), ph=k * 0.21))
        for i in range(3): f = i * 2.1 + k; d = np.array([np.cos(f) * 0.9, -0.25 + 0.5 * (i % 2), np.sin(f) * 0.9]); p = c + d * R * 1.02; a.teil(kristall(0.020, 0.075, 6, 'lila', '#eab0ff', 0.35).t(*p), p, dreht(1 + i % 2, ph=(i + k) * 0.17))

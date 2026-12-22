"""Große Formen aus Eis und Fels: Eistunnel, Gletscherspalte, Eisdecke und Ufer des Sees, Berggipfel am Horizont, Wolken."""
from frost import *
from frost import _netz
from m_eis import HB, KLAR, eisring, putz_, eisblock, mischstoff, klotz, schollenmuster, eisplatten


def haut(P, nu, nv, U, C, stoff, innen=None):
    """Freies Netz mit eigener Abwicklung; innen = Punkt, zu dem die Flächen schauen."""
    F = bau._gitter(nu, nv); Q = P.reshape(-1, 3); f = np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]]); F = F[np.linalg.norm(f, axis=1) > 1e-9]; N = normalen(Q, F); s = (N * (np.asarray(innen) - Q)).sum() if innen is not None else N[:, 1].sum()
    if s < 0: F, N = F[:, ::-1], -N
    return M(Q, N, U, np.clip(C, 0, 1), None, F).stoff('eis' if stoff == 'eis' else 'atlas')


@modell('Tunnel', 'Eistunnel', 'Eis', 'NZ_Tunnel', stufen=2, ao=2.0, note='Begehbar: verkeilte Eisblöcke, glatte Innenhaut, Zapfen und Leuchtkristalle')
def tunnel(a):
    N = je(voll=9, pc=8, q=6, pcf=5, qf=4); t0 = 17.2 / N * 0.60
    for i, z in enumerate(np.linspace(-7.7, 7.4, N)): eisring(a, HB(4.25 + 0.08 * np.sin(i * 2.1), 4.10 + 0.08 * np.cos(i * 1.7), -0.35), 1741 + i * 11, 0.66, z, je(voll=16, pc=13, q=12, pcf=16, qf=16), t0, schnee=nah() and i % 2 == 0, grob=(1, 2, 2) if i in (0, N - 1) else 2)
    # geschlossene Innenhaut hinter den Blöcken: keine Durchblicke nach draußen
    nz, nt = je(voll=30, pc=11, q=6, pcf=2, qf=2), je(voll=34, pc=18, q=11, pcf=8, qf=7); L = HB(4.42, 4.30, -0.9); Z, T = np.meshgrid(np.linspace(-8.3, 8.0, nz + 1), np.linspace(0, 1, nt + 1), indexing='ij'); X = np.vectorize(lambda t: L(t)[0])(T); Y = np.vectorize(lambda t: L(t)[1])(T); P = np.stack([X, Y, Z], -1); Q = P.reshape(-1, 3); P = P + (0.12 * rauschen(Q, 1.2, 1790, 2).reshape(Z.shape))[..., None] * norm(np.stack([X, Y + 0.01, 0 * Z], -1)); Q = P.reshape(-1, 3)
    a += haut(P, nz + 1, nt + 1, uv('eis', Q[:, 2], T.ravel() * 13.0, 0, 0.15 / max(0.45, 13.0 / nt)), rampe(['#1c4a7c', '#3476b0', '#6cb0dc', '#a8dcf4'], np.clip(0.30 + 0.12 * Q[:, 1] / 4 + 0.22 * rauschen(Q, 0.9, 1791, 2), 0, 1)), 'eis', (0, 1.5, 0))
    # Außenhaut: verwehter Firn zwischen den Blöcken, damit man auch von draußen nicht durch die Fugen sieht
    mz, mt = je(voll=16, pc=5, q=3, pcf=1, qf=1), je(voll=24, pc=12, q=8, pcf=6, qf=6); L = HB(4.60, 4.50, -0.9); Z, T = np.meshgrid(np.linspace(-8.2, 7.9, mz + 1), np.linspace(0, 1, mt + 1), indexing='ij'); X = np.vectorize(lambda t: L(t)[0])(T); Y = np.vectorize(lambda t: L(t)[1])(T); P = np.stack([X, Y, Z], -1); Q = P.reshape(-1, 3)
    m = haut(P, mz + 1, mt + 1, uv('schnee', Q[:, 2], T.ravel() * 13.0, 0, 0.15 / max(0.45, 13.0 / mt)), rampe(['#2a6cb4', '#6cb0ec', '#b4dcff', '#e4f4ff'], np.clip(Q[:, 1] / 4.2, 0, 1)), 'atlas', (0, 1.5, 0)); m.F = m.F[:, ::-1]; m.N = -m.N; a += m
    if fern(): return
    g = np.random.default_rng(1792); D = HB(4.05, 3.62, -0.3)
    for z in np.linspace(-7.6, 7.6, je(voll=13, pc=10, q=6)):
        for t in np.linspace(0.20, 0.80, je(voll=8, pc=6, q=4)): p = D(t + g.uniform(-0.03, 0.03)); a += zapfen(g.uniform(0.30, 1.15) * (0.6 + 0.6 * np.sin(np.pi * t)), g.uniform(0.07, 0.14), int(g.integers(1e6))).t(p[0], p[1] + 0.12, z + g.uniform(-0.4, 0.4))
    for i in range(je(voll=12, pc=10, q=6)): s = 1 if i % 2 else -1; z = -7 + 14 * i / je(voll=11, pc=9, q=5) + g.uniform(-0.3, 0.3); a += druse([(0, 0, 0.14, g.uniform(0.6, 1.2), 0), (0.2, 0.1, 0.09, 0.55, 18), (-0.16, 0.14, 0.08, 0.45, 22)], 'aqua' if i % 3 == 0 else 'eis', KLAR if i % 3 == 0 else None, 1800 + i).t(s * g.uniform(3.35, 3.6), -0.05, z)


@modell('Spalte', 'Gletscherspalte', 'Eis', 'NZ_Spalte', stufen=2, boden=False, ao=2.2, note='Tiefe Wände aus geschichtetem Blaueis, Schneelippen, Simse und Zapfen')
def spalte(a):
    """Stücke werden der Länge nach aneinandergereiht: Anfang und Ende haben denselben Querschnitt. Spalt 2,75 m um x = 0,9, Länge 12,1 ab z = -0,87."""
    zl, x0 = 12.1, 0.90; nz, ny = je(voll=64, pc=26, q=13, pcf=6, qf=4), je(voll=34, pc=15, q=8, pcf=4, qf=3); g = np.random.default_rng(1911)
    for s in (-1, 1):
        t = np.linspace(0, 1, nz + 1); v = np.linspace(0, 1, ny + 1) ** 0.85; Tz, Vy = np.meshgrid(t, v, indexing='ij'); per = lambda k, ph: np.sin(TAU * k * Tz + ph); y = 0.30 - 10.6 * Vy
        rel = 0.16 * per(2, 1.0 + s) * (1 - Vy) + 0.22 * per(3, 2.0 * s + 5 * Vy) + 0.16 * per(5, s - 9 * Vy) + 0.20 * np.abs(per(4, 3 * s + 3 * Vy)) + 0.11 * np.sin(y * 4.2 + 0.6 * per(1, s)) * (S.art in ('voll', 'pc')) ; b = 1.36 + 0.22 * Vy - 0.35 * Vy ** 2 + rel * np.clip(Vy * 6, 0.25, 1); P = np.stack([x0 + s * b, y, -0.87 + zl * Tz], -1); Q = P.reshape(-1, 3)
        C = rampe(['#e8f8ff', '#9cdcf6', '#4ea6dc', '#2474b8', '#164c8c', '#1a78b8'], np.clip(Vy.ravel() + 0.05 * rauschen(Q, 1.1, 1912, 3) + 0.035 * np.sin(Q[:, 1] * 5.5), 0, 1)); a += haut(P, nz + 1, ny + 1, uv('eis', Q[:, 2], -Q[:, 1] * 1.0, 0, 0.15 / max(0.5, 11 / ny)), C, 'eis', (x0, -5, 5))
        # Schneelippe: von der Kante zurück ins Gelände, vorn als Wulst überhängend
        k = nz; th = np.linspace(0, 1, k + 1); wl = 0.10 * np.sin(TAU * 2 * th + s) + 0.07 * np.sin(TAU * 5 * th + 2 * s); prof = [(0.10, -0.16, 1.0), (-0.05, 0.03, 1.0), (0.06, 0.25, 0.8), (0.55, 0.37, 0.5), (1.5, 0.30, 0.3), (3.0, 0.10, 0.4), (4.4, -0.55, 0.2)]; prof = prof if nah() else [prof[0], prof[2], prof[4], prof[6]]; R = np.array([np.stack([x0 + s * (1.36 + dx + wl * q), yy + 0.10 * np.sin(TAU * 3 * th + dx * 2 + s) * min(1, max(0, dx)), -0.87 + zl * th], 1) for dx, yy, q in prof]).transpose(1, 0, 2); a += schneeton(nach_oben(putz_(_netz(R, k + 1, len(prof), 'schnee', zl, 5.0, zu=False))))
        if fern(): continue
        for i in range(je(voll=11, pc=8, q=4)): z = -0.4 + (zl - 1.0) * (i + 0.5) / je(voll=11, pc=8, q=4); a += zapfenreihe((x0 + s * 1.36, 0.02, z - 0.5), (x0 + s * 1.36, 0.02, z + 0.5), 6, (0.25, 1.5), 0.07, 1920 + i + 40 * s)
        for i in range(je(voll=13, pc=9, q=4)):
            z = g.uniform(-0.2, 10.6); yy = g.uniform(-7.5, -1.4); q = g.uniform(0.35, 0.75); a += eisblock((q * 0.7, q * g.uniform(0.35, 0.8), q * 1.2), 1940 + i + 50 * s, ('#7cc4ea', '#3a86c4'), sn=0.5, n=10, g=(1, 2, 2)).t(x0 + s * (1.50 - 0.02 * yy), yy, z)
        for i in range(je(voll=7, pc=5, q=3)): z = g.uniform(0.2, 10.4); a += druse([(0, 0, 0.12, g.uniform(0.7, 1.3), 0), (0.16, 0.12, 0.08, 0.6, 20), (-0.14, 0.1, 0.07, 0.5, 24)], 'aqua', KLAR, 1980 + i).r(0, 0, s * 62).t(x0 + s * 1.45, g.uniform(-8.5, -4.0), z)


@modell('See', 'Eisdecke und Ufer des Sees', 'Eis', 'NZ_See', ao=0.5, note='Feste Eisdecke mit Rissen, Schneeufer, angefrorene Schollen; offene Löcher zeichnet das Spiel')
def see(a):
    g = np.random.default_rng(1951); R0 = 10.2; L, K = schollenmuster(R0, je(voll=62, pc=62, q=40), 1954, 0.12, 0, je(voll=96, pc=56, q=32)); ST_ = ['#25609a', '#3f8cc2', '#7cc0e2', '#c4e6f6', '#f2fafe']
    a += eisplatten(L, lambda P, T: rampe(ST_, np.clip(0.20 + 0.62 * (np.hypot(P[:, 0], P[:, 2]) / R0) ** 3.2 + 0.20 * rauschen(P, 0.45, 1952, 3) + T, 0, 1)), 1955, je(voll=1.5, pc=1.7, q=2.4), 0.0, 0.075)
    # Risse: lange Züge entlang der Plattenkanten, mit Schnee gefüllt; der Rest der Kanten bleibt eine feine Naht
    knoten = {}; sch = lambda p: (round(float(p[0]), 3), round(float(p[1]), 3)); frei = set(range(len(K)))
    for i, e in enumerate(K): knoten.setdefault(sch(e[0]), []).append(i); knoten.setdefault(sch(e[2]), []).append(i)
    for i in range(je(voll=17, pc=15, q=9)):
        if not frei: break
        i0 = sorted(frei)[int(g.integers(len(frei)))]; Z = list(K[i0]); frei.discard(i0)
        for _ in range(int(g.integers(2, 8))):
            d = Z[-1] - Z[-3]; kand = [(q, K[q] if sch(K[q][0]) == sch(Z[-1]) else K[q][::-1]) for q in knoten.get(sch(Z[-1]), []) if q in frei]
            if not kand: break
            q, n_ = max(kand, key=lambda z: (z[1][2] - z[1][0]) @ d / (np.linalg.norm(z[1][2] - z[1][0]) * np.linalg.norm(d))); Z += list(n_[1:]); frei.discard(q)
        Z = np.array(Z); b = g.uniform(0.030, 0.085); wl = g.uniform(0, 9); a += rohr(np.c_[Z[:, 0], np.full(len(Z), 0.004), Z[:, 1]], lambda t: (1 - 0.72 * np.abs(2 * t - 1) ** 1.5) * (0.85 + 0.25 * np.sin(t * 17 + wl)), quer=np.array([[b, 0], [0, 0.010], [-b, 0]]), stoff='schnee', c='#f4fbff', up=(0, 1, 0), zu=False, runde=False)
    for i in range(je(voll=34, pc=18, q=8)):   # Haarrisse
        w, q = g.uniform(0, TAU), R0 * g.uniform(0.05, 0.85); p = np.array([np.cos(w) * q, np.sin(w) * q]); d = g.uniform(0, TAU); Z = [p]
        for _ in range(4): d += g.normal(0, 0.5); p = p + np.array([np.cos(d), np.sin(d)]) * g.uniform(0.15, 0.5); Z.append(p)
        Z = np.array(Z); b = g.uniform(0.008, 0.016); a += rohr(np.c_[Z[:, 0], np.full(5, 0.005), Z[:, 1]], lambda t: 1.05 - t, quer=np.array([[b, 0], [0, 0.004], [-b, 0]]), stoff='schnee', c='#e4f4fc', up=(0, 1, 0), zu=False, runde=False)
    for i in range(je(voll=12, pc=10, q=6)): w, q = g.uniform(0, TAU), R0 * g.uniform(0.35, 0.90); a += rundhaube(g.uniform(0.35, 0.9), 0.016, 1935 + i, 0.02, 0.005, 20, 3, oval=g.uniform(0.35, 0.6)).r(0, g.uniform(-25, 25), 0).t(np.cos(w) * q, 0.0, np.sin(w) * q)
    k = je(voll=120, pc=64, q=32); th = np.linspace(0, TAU, k + 1); W_ = 1 + 0.35 * np.sin(5 * th + 1) + 0.25 * np.sin(11 * th); prof = [(-0.55, 0.0), (-0.42, 0.10), (-0.05, 0.26), (0.25, 0.20), (0.62, -0.17)]; R = np.array([np.stack([np.cos(th) * (10.05 + dx * (0.7 + 0.35 * W_) - 0.10 * np.sin(3 * th)), max(y, -0.17) * (0.55 + 0.45 * W_), np.sin(th) * (10.05 + dx * (0.7 + 0.35 * W_) - 0.10 * np.sin(3 * th))], 1) for dx, y in prof]).transpose(1, 0, 2); a += schneeton(nach_oben(putz_(_netz(R, k + 1, len(prof), 'schnee', 63, 1.6, zu=True))))
    N = je(voll=26, pc=22, q=14)
    for i in range(N):
        w = i * TAU / N + g.uniform(-0.09, 0.09); r_ = g.uniform(9.75, 10.25); q = g.uniform(0.32, 0.62)
        if i % 3 == 0: a += klotz((q, q * 0.6, q * 0.8), 1960 + i, 9, *(FELS, FELS2)[i % 2], moos=SCHNEE, mh=0.42, unten=0.3, moosdick=0.10, g=(1, 2, 2)).r(0, -np.degrees(w), 0).t(np.cos(w) * r_, 0.10, np.sin(w) * r_)
        elif i % 3 == 1: a += klotz((q * 1.3, 0.09, q * 0.9), 1960 + i, 8, '#a4dcf4', '#74bce0', stoff='eis', mat='eis', tief=-2, hell=0.6, g=2).r(g.uniform(-9, 9), -np.degrees(w), g.uniform(4, 16)).t(np.cos(w) * (r_ - 0.55), 0.07, np.sin(w) * (r_ - 0.55))
        else: a += rundhaube(q, 0.22, 1960 + i, 0.05, 0.08, 20, 4, oval=0.8).r(0, -np.degrees(w), 0).t(np.cos(w) * r_, 0.06, np.sin(w) * r_)


@modell('Gipfel', 'Berggipfel', 'Fels', 'NZ_Gipfel', ao=9.0, boden=False, note='Schroffe Felsgipfel mit Schneefeldern, stehen am Horizont')
def gipfel(a):
    SP = [(-24, 0, 43, 14.5), (-13, 4, 51, 15), (-2, -3, 34, 13), (9, 3, 28, 12), (19, -1, 33.5, 12.5), (30, 2, 24, 12)]; nx, nz = je(voll=130, pc=60, q=30), je(voll=58, pc=26, q=13); X, Z = np.meshgrid(np.linspace(-36, 42.5, nx + 1), np.linspace(-16.5, 16.5, nz + 1), indexing='ij'); fuss = 1.3 - 6.5 * (X + 36) / 78.5; H = fuss - 6.0; Q = np.stack([X, 0 * X, Z], -1).reshape(-1, 3); r1 = rauschen(Q, 0.22, 1982, 4).reshape(X.shape); r2 = rauschen(Q, 0.65, 1983, 3).reshape(X.shape)
    for i, (x, z, h, b) in enumerate(SP):
        w = np.arctan2(Z - z, X - x); d = np.hypot((X - x), (Z - z) * 1.15) / b * (1 + 0.16 * np.cos(4 * w + i * 1.9) + 0.09 * np.cos(9 * w + i) + 0.10 * r1); H = np.maximum(H, h - (h + 8) * np.clip(d, 0, 1.4) ** 0.98 + 0.05 * h * np.abs(np.sin(2.5 * w + i * 2.3)) * np.clip(d * 3, 0, 1) * np.clip(1.3 - d, 0, 1))
    q = np.clip((H - fuss) / 14, 0, 1); H = H + (r1 * 1.9 - np.abs(r2) * 3.0) * q; P = np.stack([X, np.maximum(H, fuss - 1.0), Z], -1); Q = P.reshape(-1, 3); F = bau._gitter(nx + 1, nz + 1); N = normalen(Q, F); N = N if N[:, 1].mean() > 0 else -N; s = np.clip((N[:, 1] - 0.27 + 0.20 * r2.ravel() + 0.013 * (Q[:, 1] - 11)) * 4.5, 0, 1)[:, None]
    m = haut(P, nx + 1, nz + 1, uv('stein', Q[:, 0] * 0.05, Q[:, 1] * 0.05 + Q[:, 2] * 0.03 + 3, 0, 0.25), misch('#7488b0', '#4e6490', np.clip(r1.ravel() * 0.5 + 0.5, 0, 1)) * (1 - s) + rampe(SCHNEE, np.clip(0.45 + 0.6 * N[:, 1], 0, 1)) * s, 'stein'); w_ = Q[:, 1] < fuss.ravel() - 0.95; i = ~w_[m.F].all(1); m.F, m.K = m.F[i], m.K[i]; a += m


def _wolke(a, seed, n, w, h, t):
    """Haufenwolke mit flachem Bauch: viele Kugeln, als Körper verschmolzen durch Überdecken."""
    g = np.random.default_rng(seed)
    for i in range(je(voll=n * 2, pc=n, q=max(5, n // 2))): u = g.uniform(-1, 1); k = (1 - u * u) ** 0.5; r = h * g.uniform(0.28, 0.55) * (0.45 + 0.65 * k); p = (u * w * 0.5, r * 0.45 + g.uniform(0, 0.55) * h * k, g.uniform(-0.5, 0.5) * t * k); m = kugel(r, je(voll=18, pc=12, q=10) / max(S.q, 1e-6), 'weiss', '#ffffff', sy=0.86); m.P[:, 1] = np.maximum(m.P[:, 1], -p[1] * 0.9); a += m.t(*p)


for _i, (_n, _w, _h, _t) in enumerate(((13, 13, 4.2, 6), (10, 9, 3.4, 5), (16, 17, 4.8, 7), (8, 7, 2.6, 4))): modell(f'Wolke_{_i + 1}', 'Winterwolke', 'Himmel', None, ao=2.5, boden=False, note='Geschlossene Haufenform, Licht steckt in den Ecken')(lambda a, i=_i, n=_n, w=_w, h=_h, t=_t: _wolke(a, 1991 + i, n, w, h, t))


@modell('Torrune', 'Siegelrune am Tor', 'Schloss', 'Tor-Runen (aus Code)', ao=0, boden=False, note='Schneeflocke im Ring; die Farbe setzt das Spiel, wenn ein Siegel bricht')
def torrune(a):
    m = dreh(spline([(0.335, -0.02), (0.40, -0.02), (0.42, 0.0), (0.40, 0.025), (0.375, 0.032), (0.345, 0.025), (0.33, 0.0), (0.335, -0.02)], 2), je(voll=48, pc=30, q=18) / max(S.q, 1e-6), 'weiss', '#ffffff').r(90, 0, 0) + flocke(0.33, 0.03, '#ffffff', 0, 'weiss', 'aqua', 0.13); a += m.stoff('aqua')


@modell('Stollen', 'Stollen hinter dem Minentor', 'Mine', 'dunkler Kasten (aus Code)', boden=False, ao=1.5, note='Türstöcke, Bohlen und Fels, die sich im Dunkel verlieren')
def stollen(a):
    g = np.random.default_rng(1971); nz, nt = je(voll=16, pc=7, q=4), je(voll=26, pc=14, q=9); T = np.linspace(-0.28, np.pi + 0.28, nt + 1); Zz = np.linspace(-0.25, -3.25, nz + 1); Z, W = np.meshgrid(Zz, T, indexing='ij'); X = 2.0 * np.sign(np.cos(W)) * np.abs(np.cos(W)) ** 0.7; Y = np.where(np.sin(W) > 0, 3.3 * np.abs(np.sin(W)) ** 0.55, -0.1); P = np.stack([X, Y, Z], -1); Q = P.reshape(-1, 3); P = P + (0.10 * rauschen(Q, 1.9, 1972, 3)).reshape(Z.shape)[..., None] * norm(np.stack([X, Y - 1.4, 0 * Z], -1)); Q = P.reshape(-1, 3); d = np.clip((-Q[:, 2] - 0.2) / 2.8, 0, 1)[:, None]; F0 = misch('#6c7488', '#3a4054', d[:, 0]) * (1 - d) ** 1.4; a += haut(P, nz + 1, nt + 1, uv('stein', Q[:, 2], W.ravel() * 2.2, 0, 0.125 / (2.2 * 3.7 / nt)), F0, 'stein', (0, 1.5, -1.5))
    a += platte(np.array([(-2.0, 0), (2.0, 0), (2.0, 3.3), (-2.0, 3.3)]), 0.02, 0, 'weiss', '#000000').t(0, 0, -3.2)
    for i, z in enumerate((-0.55, -1.45, -2.35)):
        k = (1 - z / -3.4) ** 1.3; hell = lambda m: (setattr(m, 'C', m.C * k), m)[1]
        for s in (-1, 1): a += hell(quader(0.24, 3.0, 0.24, 'eiche', 0.03, 1, (HOLZ, HOLZ_D)[i % 2]).r(0, 0, s * 3).t(s * 1.72, 1.5, z))
        a += hell(quader(3.9, 0.26, 0.26, 'eiche', 0.03, 1, (HOLZ_D, HOLZ)[i % 2]).t(0, 3.02, z))
        if i < 2: a += hell(zapfenreihe((-1.4, 2.88, z), (1.4, 2.88, z), 11, (0.08, 0.38), 0.03, 1975 + i))

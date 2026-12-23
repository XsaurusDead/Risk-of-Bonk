"""Bausteine der Bedienflächen, die das Spiel vielfach setzt: Knopf (dehnbar), Siegelring, Edelstein, Glasröhre.
Dehnbar heißt: Jede Ecke hängt an einem Anker (−1, 0, +1 je Achse), sternenwerk.js zieht die Anker auf Breite und Höhe, das Schnitzwerk bleibt unverzerrt. Anker stehen in p und q (0, 0.5, 1)."""
from schmiede import *


def anker(s, m, sx, sy, art, **k): s.dazu(m, art=art, p=np.broadcast_to((np.asarray(sx, float) + 1) / 2, len(m.P)), q=np.broadcast_to((np.asarray(sy, float) + 1) / 2, len(m.P)), starr=True, **k)


def umlauf(e, n, wulst=0.0):
    """Ecken eines abgeschrägten Rechtecks als Versatz vom Anker: (Punkte, Auswärts, Anker) gegen den Uhrzeigersinn."""
    P, A, K = [], [], []
    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        a = np.array([0, -e]), np.array([-e, 0]); t = np.linspace(0, 1, n); q = a[0] * (1 - t)[:, None] + a[1] * t[:, None] + np.outer(np.sin(t * np.pi) * wulst, [.707, .707]); w = np.radians(22.5 + 45 * t) if n > 2 else np.radians([22.5, 67.5]); d = np.stack([np.cos(w), np.sin(w)], 1)
        if sx * sy < 0: q, d = q[::-1], d[::-1]
        P.append(q * [sx, sy]); A.append(d * [sx, sy]); K.append(np.tile([sx, sy], (n, 1)))
    return np.vstack(P), np.vstack(A), np.vstack(K)


def baue_knopf():
    s = Stueck('Knopf', 'Knopf', weit=.006, art='platte'); e = .0135; n = je(9, 5, 2); P, A, K = umlauf(e, n, .0009 if n > 2 else 0); m_ = len(P)
    prof = np.array(je([[.0034, -.024], [.0034, .0030], [.0042, .0040], [.0042, .0056], [.0034, .0066], [.0024, .0072], [.0024, .0080], [.0018, .0096], [.0005, .0106], [-.0009, .0104], [-.0020, .0092], [-.0024, .0078], [-.0034, .0076], [-.0040, .0084], [-.0047, .0084], [-.0052, .0074]], [[.0034, -.024], [.0034, .0034], [.0042, .0048], [.0034, .0066], [.0024, .0074], [.0018, .0096], [.0005, .0106], [-.0010, .0102], [-.0022, .0086], [-.0026, .0076], [-.0040, .0085], [-.0052, .0073]], [[.0034, -.024], [.0034, .0060], [.0008, .0106], [-.0026, .0078], [-.0040, .0074]]))
    k = len(prof); X = np.zeros((m_ + 1, k, 3)); X[:, :, :2] = np.vstack([P, P[:1]])[:, None] + np.vstack([A, A[:1]])[:, None] * prof[None, :, :1] * 1.08; X[:, :, 2] = prof[None, :, 1]; AK = np.repeat(np.vstack([K, K[:1]])[:, None], k, 1).reshape(-1, 2)
    # Normalen am gedehnten Knopf rechnen, sonst stimmen sie an den langen Kanten nicht
    Y = X.reshape(-1, 3).copy(); Y[:, :2] += AK * [.12, .034]; F = bau._gitter(m_ + 1, k); N = normalen(Y, F, None)
    if (N[:, 2].sum()) < 0: F = F[:, ::-1]; N = -N
    z = X[:, :, 2].reshape(-1); hoch = np.clip((z - .0066) / .0036, 0, 1); C = mix(mix(G2, G1, np.clip((z + .002) / .010, 0, 1)), G3, hoch * .8); anker(s, M(X.reshape(-1, 3), N, None, C, np.full(len(Y), .7), F), AK[:, 0], AK[:, 1], GOLD)
    # Stirnfläche mit dem gezeichneten Bild
    zf = .0074; Q = P + A * prof[-1, 0] * 1.05; T = np.c_[Q + K * [.12, .034], np.zeros(m_)][:, :2]; t = bau.earcutq(T); anker(s, M(np.c_[Q, np.full(m_, zf)], np.tile([0, 0, 1.], (m_, 1)), None, np.ones((m_, 3)), np.full(m_, .9), t), K[:, 0], K[:, 1], FLAECHE)
    # Kugeln an den Schrägen, Edelsteine links und rechts
    if L.stufe != 'q':
        for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            for a_, b_ in ((-.0002, -e - .0002), (-e - .0002, -.0002)): anker(s, kugel(.0017, (a_ * sx, b_ * sy, .0098), G3, 8, 6), sx, sy, GOLD)
    for sx in (1, -1):
        r = .0044; x = sx * .0012; g = ringrohr(r * 1.18, .0009, G3, 12, 5, .8) if L.stufe != 'q' else M()
        if L.stufe != 'q': g += kugel(.0011, (0, r * 1.7, 0), G3, 6, 5) + kugel(.0011, (0, -r * 1.7, 0), G3, 6, 5)
        if len(g.P): anker(s, g.t(x, 0, .0096), sx, 0, GOLD)
        anker(s, schliff(r, '#ffffff', je(8, 6, 4), r * .7).t(x, 0, .0096), sx, 0, KRISTALL)
    return s


def baue_siegel():
    """Ring um Runen und Zeichen, Radius 1 (Einheit), z nach vorn. p = 1: dreht sich langsam."""
    s = Stueck('Siegel', 'Siegelring', 1.0, .2, art='siegel'); n = je(56, 36, 18); a = np.linspace(0, TAU, n + 1); kreis = lambda r, z=0: np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a + z], 1)
    prof = je([(.90, -.05), (.905, .07), (.935, .12), (.97, .10), (.985, .07), (1.02, .06), (1.06, .10), (1.10, .06), (1.11, -.05)], [(.90, -.05), (.91, .09), (.945, .12), (.985, .07), (1.03, .07), (1.07, .10), (1.11, -.05)], [(.90, -.05), (.94, .12), (1.05, .09), (1.11, -.05)])
    P = np.array([[np.cos(w) * r, np.sin(w) * r, z] for w in a for r, z in prof]); F = bau._gitter(n + 1, len(prof)); N = normalen(P, F, None)
    if N[:, 2].sum() < 0: F = F[:, ::-1]; N = -N
    z = P[:, 2]; s.dazu(M(P, N, None, mix(G2, G3, np.clip(z / .11, 0, 1)), np.full(len(P), .7), F), art=GOLD, p=0.0, starr=True)
    if L.stufe != 'q': s.dazu(teilung(.895, 48, .055, .03, .009, .06, G3, .02, 4), art=GOLD, p=1.0, starr=True)
    for i in range(4):
        g = schliff(.135, '#ffffff', je(8, 6, 4), .11).t(1.03, 0, .06).r(0, 0, i * 90 + 45); s.dazu(g, art=KRISTALL, p=1.0, starr=True)
        if L.stufe != 'q': s.dazu((ringrohr(.150, .026, G3, 14, 5, .8).t(1.03, 0, .06) + platte([[1.12, -.05], [1.30, 0], [1.12, .05]], .05, .01, c=G3, g=.8, unten=False)).r(0, 0, i * 90 + 45), art=GOLD, p=1.0, starr=True)
        else: s.dazu(platte([[1.08, -.07], [1.28, 0], [1.08, .07]], .06, 0, c=G3, g=.8, unten=False).r(0, 0, i * 90 + 45), art=GOLD, p=1.0, starr=True)
    return s


def baue_edelstein():
    """Kleiner Stein in Fassung (Stufen, Zierpunkte), Radius 1."""
    s = Stueck('Edelstein', 'Edelstein in Fassung', 1.0, .4, art='stein'); s.dazu(schliff(.86, '#ffffff', je(8, 8, 6), .5).r(0, 0, 22.5 if L.stufe != 'q' else 0), art=KRISTALL, starr=True)
    if L.stufe != 'q':
        g = ringrohr(1.02, .13, G3, 18, 6, .8)
        for i in range(4): g += rohr([(np.cos(q := i * TAU / 4 + TAU / 8) * 1.08, np.sin(q) * 1.08, 0), (np.cos(q) * .94, np.sin(q) * .94, .28), (np.cos(q) * .74, np.sin(q) * .74, .34)], .085, 5, c=G3, g=.8)
        s.dazu(g, art=GOLD, starr=True)
    else: q = np.arange(6) * TAU / 6; P = np.c_[np.cos(q), np.sin(q), 0 * q]; s.dazu(M(np.vstack([P * 1.14 - [0, 0, .1], P * .80 + [0, 0, .16]]), np.vstack([P * .8 + [0, 0, .6]] * 2), None, np.tile(lin(G3), (12, 1)), np.full(12, .8), np.array([[i, (i + 1) % 6, 6 + (i + 1) % 6] for i in range(6)] + [[i, 6 + (i + 1) % 6, 6 + i] for i in range(6)])), art=GOLD, starr=True)
    return s


def baue_roehre():
    """Liegende Glasröhre mit Goldkappen, Radius 1, Anker links und rechts (p). Füllung rechnet der Shader."""
    s = Stueck('Roehre', 'Glasröhre', 1.0, .4, art='roehre'); n = je(14, 12, 6); w = np.linspace(0, np.pi, n + 1); P, K, N = [], [], []
    for sx in (-1, 1):
        for q in w: P.append([-sx * .5, np.cos(q), np.sin(q)]); N.append([0, np.cos(q), np.sin(q)]); K.append(sx)
    F = bau._gitter(2, n + 1); P, N, K = np.array(P), np.array(N), np.array(K); Y = P + np.c_[K * 8, 0 * K, 0 * K]
    if (np.cross(Y[F[0, 1]] - Y[F[0, 0]], Y[F[0, 2]] - Y[F[0, 0]]) @ N[F[0, 0]]) < 0: F = F[:, ::-1]
    m = M(P, N, None, np.ones((len(P), 3)), np.full(len(P), 1.0), F); s.dazu(m, art=FLUESS, p=(K + 1) / 2, q=0.5, starr=True)
    for sx in (-1, 1):
        k = dreh([(0, 0), (.55, .03), (.92, .16), (1.12, .40), (1.18, .62), (1.10, .78), (1.22, .90), (1.24, 1.06), (1.05, 1.16), (.9, 1.16)] if L.stufe != 'q' else [(0, 0), (1.05, .30), (1.22, .85), (1.05, 1.16)], je(24, 18, 10), c=G1, g=.7).r(0, 0, -90 if sx < 0 else 90).t(sx * .62, 0, 0); k.C = mix(G1, G3, np.clip(np.hypot(k.P[:, 1], k.P[:, 2]) - .3, 0, 1)); s.dazu(k, art=GOLD, p=(sx + 1) / 2, q=0.5, starr=True)
        if L.stufe != 'q': s.dazu(schliff(.34, '#ffffff', 6, .24).r(0, 90 * sx, 0).t(sx * .62, 0, 0), art=KRISTALL, p=(sx + 1) / 2, q=0.5, starr=True)
    return s

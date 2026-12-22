"""Schloss, Teil 1: gemeinsame Bauteile (Rundturm, Gesimse, Fenster, Schneekränze, Fahnen) und die Türme."""
from frost import *
from frost import _netz, _rahmen, _bogenlinie, _kipp, _dachschnee
from asset import Motion
from teile import _facette, raute2d as _r2

HELL_ST = ('#d3e0f2', '#c4d5ec', '#dfe9f6', '#b6cae6')                     # Gesimse, Lisenen, Gewände
NAVY_ST = ('#35589c', '#2e4d8a', '#3f66b0', '#294680')                     # Bänder aus blauem Stein
ROT, ROT2 = '#b8263c', '#7c1428'


def ringprofil(P, n=48, c=HELL_ST[0], stoff='eisstein', g=0.0, hart=35, rep=1):
    """Gesims oder Sockel: Profil (r, y) ringsum, der Streifen liegt einmal über dem ganzen Profil."""
    return dreh(P, n, stoff, c, g, hart=hart, laengs=False, band=rep)


def stein(sx, sy, sz, c=STEIN[1], f=0.02, stoff='eisstein', tl=0.3, rau=0.004, ax=None):
    """Einzelner Werkstein, Mitte im Ursprung: der Streifen passt genau über die Höhe."""
    d = sorted((sx, sy, sz)); m = quader(sx, sy, sz, stoff, f if S.art in ('voll', 'pc') else 0, ax, c, tl=tl, bs=1, streu=0.05, skal=min(1, STREIFEN[stoff][3] / d[1]) if d[1] > 1e-6 else 1); return wackel(m, rau, 5) if S.art == 'voll' and rau else m


def kasten(sx, sy, sz, c=STEIN[1], stoff='eisstein', f=0.02):
    """Leichter Werkstein: pc acht Längsflächen mit Fase, sonst glatter Quader."""
    if GROSS: return balken(sx, sy, sz, c, f, stoff) if S.art == 'voll' else quader(sx, sy, sz, stoff, 0, None, c, tl=99, skal=min(1, STREIFEN[stoff][3] / sorted((sx, sy, sz))[1]))
    if S.art == 'voll': return stein(sx, sy, sz, c, f, stoff)
    ax = int(np.argmax((sx, sy, sz))); d = sorted((sx, sy, sz)); sk = min(1, STREIFEN[stoff][3] / d[1])
    if S.art != 'pc': return quader(sx, sy, sz, stoff, 0, ax, c, tl=9, skal=sk)
    if ax == 0: return kantholz(sx, sy, sz, f, stoff, c, skal=sk)
    if ax == 1: return kantholz(sy, sx, sz, f, stoff, c, skal=sk).mat(np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.0]]))
    return kantholz(sz, sy, sx, f, stoff, c, skal=sk).mat(np.array([[0, 0, -1.0], [0, 1, 0], [1, 0, 0]]))


def raute(b=0.1, h=0.16, mat='aqua', c=CYAN, d=None):
    """Rautenkristall in Goldfassung; außerhalb der vollen Fassung nur zwei flache Pyramiden (acht Dreiecke)."""
    d = d or b * 0.35
    if S.art == 'voll': return juwel(b, h, mat, c, d)
    return _facette(np.vstack([np.c_[_r2(b * 1.38, h * 1.38), np.full(4, 0.001)], [[0, 0, d * 0.9]]]), GOLD) + _facette(np.vstack([np.c_[_r2(b, h), np.full(4, d * 0.55)], [[0, 0, d * 1.7]]]), c, g=0).stoff(mat)


GROSS = []   # nicht leer: es entsteht gerade ein Großbau, der im Spiel weit weg steht


class grossbau:
    """with grossbau(): … Werksteine, Schneeläufe, Decken und Zapfen eine Stufe leichter bauen."""
    def __enter__(s): GROSS.append(1)
    def __exit__(s, *a): GROSS.pop()


_gr = {k: globals()[k] for k in ('schneelauf', 'zapfenreihe', 'decke')}   # die Fassungen aus frost
def schneelauf(*a, **k): return in_art(*dict(voll=('pc', 0.62), pc=('q', 0.30))[S.art], _gr['schneelauf'], *a, **k) if GROSS and S.art in ('voll', 'pc') else _gr['schneelauf'](*a, **k)
def zapfenreihe(p, q, n, *a, **k): return _gr['zapfenreihe'](p, q, n * (0.5 if GROSS and S.art == 'q' else 1), *a, **k) if not GROSS or S.art not in ('voll', 'pc') else in_art('pc', 0.62, _gr['zapfenreihe'], p, q, n * (1.5 if S.art == 'voll' else 0.45), *a, **k)
def decke(w, t, d=0.08, seed=1, ueb=0.03, lappen=0.05, nx=14, nz=8, **k): f = je(voll=0.7, pc=0.55, q=0.7) if GROSS and nah() else 1; return _gr['decke'](w, t, d, seed, ueb, lappen, nx * f, nz * f, **k)


def balken(sx, sy, sz, c=STEIN[1], f=0.02, stoff='eisstein'):
    """Glatter Werkstein mit gefasten Längskanten, auch in der vollen Fassung leicht (für große Bauten)."""
    ax = int(np.argmax((sx, sy, sz))); sk = min(1, STREIFEN[stoff][3] / sorted((sx, sy, sz))[1]); l, b, d = {0: (sx, sy, sz), 1: (sy, sx, sz), 2: (sz, sy, sx)}[ax]; m = kantholz(l, b, d, f, stoff, c, skal=sk, teil=1)
    return m if ax == 0 else m.mat(np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.0]]) if ax == 1 else np.array([[0, 0, -1.0], [0, 1, 0], [1, 0, 0]]))


def in_art(art, q, fn, *a, **k):
    """Bauteil in einer anderen Fassung bauen (q = Feinheit der Rundungen)."""
    alt = S.art, S.q; S.art, S.q = art, q
    try: return fn(*a, **k)
    finally: S.art, S.q = alt


def halb(m, grad, vorn=True):
    """Nur die Dreiecke behalten, deren Mitte um die Hochachse höchstens (vorn) oder mindestens (hinten) grad von +z weg liegt."""
    c = m.P[m.F].mean(1); k = np.abs(np.degrees(np.arctan2(c[:, 0], c[:, 2]))) <= grad; k = k if vorn else ~k; m = m.kopie(); m.F, m.K = m.F[k], m.K[k]; return m


# ------------------------------------------------------------------ Bewegung ohne eigenen Zeichenaufruf
def glimmen(a, amp=0.11, cyc=4, gross=1.5):
    """Alle fest verbauten Leuchtkristalle (aqua) in pulsierende Teile umlegen, jeder um seine eigene Mitte. Das Kit fasst sie wieder zu einem Netz zusammen; es kommt also kein Aufruf dazu."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    m = a.fest; k = m.K == MATS.index('aqua')
    if not k.any() or fern(): return a
    F = m.F[k]; _, inv = np.unique(np.round(m.P * 500).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); G = inv[F]; n = inv.max() + 1; z = connected_components(coo_matrix((np.ones(2 * len(G)), (np.r_[G[:, 0], G[:, 1]], np.r_[G[:, 1], G[:, 2]])), (n, n)), directed=False)[1][G[:, 0]]; T = []; weg = np.zeros(len(F), bool)
    for q in np.unique(z):
        f = F[z == q]; P = m.P[f].reshape(-1, 3); lo, hi = P.min(0), P.max(0)
        if (hi - lo).max() > gross: continue
        weg |= z == q; i, j = np.unique(f, return_inverse=True); T.append(((lo + hi) / 2, M(m.P[i], m.N[i], m.U[i], m.C[i], m.G[i], j.reshape(-1, 3), np.full(len(f), MATS.index('aqua')))))
    bleibt = np.ones(len(m.F), bool); bleibt[np.flatnonzero(k)[weg]] = False; a.fest = m.kopie(); a.fest.F, a.fest.K = m.F[bleibt], m.K[bleibt]; T.sort(key=lambda t: (np.arctan2(t[0][0], t[0][2]), t[0][1]))
    for i, (c, q) in enumerate(T): a.teil(q, c, pulst(amp, cyc + i % 3, ph=round((i * 0.382) % 1, 3)))
    return a


def rieseln(a, orte, h, cyc=3, seed=1, br=0.30, gr=0.050):
    """Pulverschnee löst sich von einer Kante und rieselt h Meter: je Ort drei zeitversetzte Schwärme heller Krümel (Art „funken“ mit Weg nach unten: blendet weich ein, wird im Fallen kleiner)."""
    if fern(): return a
    g = np.random.default_rng(seed); k, n = je(voll=3, pc=3, q=1), je(voll=8, pc=4, q=4)
    for i, (x, y, z) in enumerate(orte):
        for j in range(k):
            m = M()
            for _ in range(n): r = gr * g.uniform(0.6, 1.25) * je(voll=1, pc=1.25, q=1.5); m = m + kristall(r, r * 2.2, je(voll=5, pc=3, q=3), 'aqua', '#ffffff').r(g.uniform(0, 90), g.uniform(0, 90), 0).t(g.normal(0, br), g.uniform(-0.30, 0.30), g.normal(0, br * 0.22))
            w = np.degrees(np.arctan2(x, z)) if abs(np.hypot(x, z)) > 1.5 and br < 0.29 else 0; a.teil(m.r(0, w, 0).t(x, y, z), (x, y, z), Motion('funken', bob=-h / 2, bob_c=cyc, smax=1.0, ph=round((j / k + i * 0.382) % 1, 3)))
    return a


def ader(P, N, b=0.03, c=CYAN):
    """Leuchtende Eisader: flaches Band entlang der Punkte P mit Außenrichtung N, an den Enden spitz."""
    P, N = np.asarray(P, float), norm(np.asarray(N, float)); k = len(P); q = norm(np.cross(N, np.gradient(P, axis=0))) * (b / 2 * np.clip(np.minimum(np.arange(k), np.arange(k)[::-1]) / 1.2, 0.05, 1))[:, None]; V = np.concatenate([P - q, P + q]); i = np.arange(k - 1); F = np.concatenate([np.stack([i, i + 1, i + k + 1], 1), np.stack([i, i + k + 1, i + k], 1)]); f = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); F = np.where(((f * np.concatenate([N, N])[F[:, 0]]).sum(1) < 0)[:, None], F[:, ::-1], F)
    return M(V, np.concatenate([N, N]), uv('metall', V[:, 0], V[:, 1]), None, None, F).stoff('aqua').f(c)


def ader_rund(R, grad, y0, y1, b=0.03, seed=1, n=9, breit=10):
    """Eisader im Zickzack um einen Schaft (Halbmesser R, Mitte bei grad, Ausschlag breit Grad)."""
    g = np.random.default_rng(seed); y = np.linspace(y0, y1, n) + np.r_[0, g.uniform(-0.3, 0.3, n - 2), 0] * (y1 - y0) / n; w = np.radians(grad + breit * g.uniform(0.35, 1, n) * np.where(np.arange(n) % 2, 1, -1)); return ader(np.stack([np.sin(w) * R, y, np.cos(w) * R], 1), np.stack([np.sin(w), 0 * w, np.cos(w)], 1), b)


def strecken(a, f):
    """Alles in der Höhe um den Faktor f strecken."""
    a.fest.P = a.fest.P * [1, f, 1]
    for t in a.teile: t['m'].P = t['m'].P * [1, f, 1]; t['pivot'] = t['pivot'] * [1, f, 1]


def tropft(a, orte, h, cyc=8, r=0.014):
    """Wassertropfen fallen von Zapfenspitzen."""
    for i, (x, y, z) in enumerate([] if fern() else orte): a.teil(kristall(r * je(voll=1, pc=1.3, q=1.8), r * 3.6, je(voll=8, pc=4, q=3), 'aqua', '#dffaff', oben=0.10, unten=0.02).t(x, y, z), (x, y, z), Motion('tropfen', bob=h / 2, bob_c=cyc + i % 3, smin=0.7, ph=round((i * 0.618) % 1, 3)))
    return a


def goldleiste(l, h=0.05, d=0.03): return leiste(l, h, d, GOLD, tl=9) if S.art == 'voll' else quader(l, h, d, 'metall', 0, 0, GOLD, g=1.0, tl=9)


def schneekranz(r, y, br=0.08, h=0.07, seed=1, n=72, lappen=0.05, wild=0.35, oval=1.0, lueckig=0.0, a0=0.0, a1=TAU):
    """Schnee auf einem runden Sims: gewölbte Wulst mit weichen Lappen an der Außenkante."""
    g = np.random.default_rng(seed); n = max(6, int(round(n * je(voll=1, pc=0.34, q=0.18, pcf=0.1, qf=0.09)))); K = je(voll=[(-1, -0.05), (-0.86, 0.5), (-0.3, 0.95), (0.3, 1.0), (0.8, 0.66), (1.04, 0.1), (0.98, -1)], pc=[(-1, 0), (-0.4, 0.95), (0.6, 0.85), (1.0, -1)], q=[(-1, 0), (0.1, 1.0), (1.0, -1)]); th = np.linspace(a0, a1, n + 1); ph = g.uniform(0, TAU, 5); k1, k2, k3 = max(2, round(r * 5)), max(3, round(r * 9)), max(5, round(r * 17)); voll_ = a1 - a0 > TAU - 1e-6
    f = lambda k, p: np.sin((k if voll_ else k) * th + p); H = 1 + wild * (0.6 * f(k1, ph[0]) + 0.4 * f(k2, ph[1])); lp = 0.55 + 0.30 * f(k2, ph[2]) + 0.25 * f(k3, ph[3]); H = H * np.clip(1 - lueckig * (0.5 + 0.6 * f(max(1, k1 // 2), ph[4])), 0.05, 2)
    P = np.stack([np.stack([np.sin(th) * (r + dr * br * (1 + 0.10 * f(k1, ph[1]))), y + (dy * h * H if dy > -0.5 else -lappen * np.clip(lp, 0.1, 1.4)), np.cos(th) * (r + dr * br * (1 + 0.10 * f(k1, ph[1]))) * oval], -1) for dr, dy in K], 1); return schneeton(nach_oben(_netz(P, n + 1, len(K), 'schnee', (a1 - a0) * r, br * 3, zu=voll_)))


def zapfenkranz(r, y, n, l=(0.12, 0.4), dick=0.035, seed=1, oval=1.0, a0=0.0, a1=TAU):
    """Eiszapfen rings unter einem Sims, in Gruppen."""
    if fern(): return M()
    g = np.random.default_rng(seed); n = max(4, int(round(n * je(voll=1, pc=0.42, q=0.2)))); out = M(); gr = je(voll=1, pc=1.25, q=1.7)
    for i in range(n): w = a0 + (a1 - a0) * (i + g.uniform(0.1, 0.9)) / n; q = np.clip(0.5 + 0.5 * np.sin(3 * w + seed) + g.uniform(-0.3, 0.35), 0, 1); L = l[0] + (l[1] - l[0]) * q; out = out + zapfen(L, dick * gr * (0.55 + 0.6 * q), int(g.integers(1e6))).t(np.sin(w) * r, y, np.cos(w) * r * oval)
    return out


def sparen(a, strahlen=20):
    """In den Spielfassungen alles streichen, was von nirgends zu sehen ist (Rückseiten der Quader, Verdecktes in den Türmen)."""
    if S.art != 'voll': a.heilen(); a.weg = a.ausmisten(strahlen)


def _fenstervoll(w, h, d=0.06):
    """Wie frost.spitzfenster in der vollen Fassung, aber Stege und Bleirauten aus einfachen Stäben (ein Drittel der Dreiecke)."""
    L = _bogenlinie(w, h, 0.45, 8); I = L[:, :2] * [0.94, 0.97] + [0, 0.015 * h]; k = len(I); P = np.vstack([[0, h * 0.42, 0.012], np.c_[I, np.full(k, 0.012)]]); F = np.array([(0, i, i + 1) for i in range(1, k)] + [(0, k, 1)]); f = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); F = np.where((f[:, 2] < 0)[:, None], F[:, ::-1], F)
    m = M(P, np.tile([0, 0, 1.0], (len(P), 1)), uv('weiss', P[:, 0] * 0, P[:, 1] * 0 + 0.0031), np.tile(SCHEIBE, (len(P), 1)), None, F).stoff('fenster'); st = lambda l, b, t, ax, c, g: quader(l if ax == 0 else b, b if ax == 0 else l, t, 'metall', 0, ax, c, g=g, bs=1, tl=99)
    m = m + rohr(np.c_[L[:, :2], np.zeros(len(L))] * [1.06, 1.03, 1], 1.0, quer=np.array([[-0.030, -d], [0.026, -d], [0.030, -d * 0.2], [0.012, 0.004], [-0.018, 0.004], [-0.030, -d * 0.3]]) * [w / 0.5, 1], stoff='metall', c=GOLD, g=1.0, up=(0, 0, -1), zu=False, runde=False); b = 0.028 * w / 0.5
    m = m + st(h * 0.93, b, 0.03, 1, GOLD, 0.8).t(0, h * 0.465, 0.020) + sum((st(w, b * 0.8, 0.026, 0, GOLD, 0.8).t(0, h * y, 0.018) for y in (0.28, 0.55)), M())
    for s1 in (-1, 1):
        for y in (0.0, 0.27, 0.54):
            for s2 in (0, 1): p, q = (0, h * (y + 0.26 * s2) + 0.02), (s1 * w * 0.48, h * (y + 0.26 * (1 - s2)) + 0.02); l = np.hypot(q[0], q[1] - p[1]); m = m + st(l, 0.009, 0.012, 0, '#5a4a48', 0).mat(rot(0, 0, np.degrees(np.arctan2(q[1] - p[1], q[0])))).t(q[0] / 2, (p[1] + q[1]) / 2, 0.016)
    return m


def ruhig(m):
    """Leuchtende Scheiben auf einen einzigen Bildpunkt des weißen Streifens legen: sonst greift der Browser von weitem zu groben Stufen und die Scheibe wird fleckig."""
    k = np.unique(m.F[m.K == MATS.index('fenster')]); m.U[k] = np.array([0.5, (STREIFEN['weiss'][0] + 8) / 2048]); return m


def bfenster(w=0.5, h=1.3, seed=1, laibung=True, bank=True, stufe=1.0):
    """Schlossfenster (Fuß y = 0, Wand z = 0): Keilsteine, Goldrahmen, Maßwerk, leuchtende Scheibe, Bank mit Schnee."""
    if S.art == 'voll' and stufe < 1: m = _fenstervoll(w, h) + gewaende(w * 1.06, h * 1.02, 0.13 * w ** 0.5, 0.11, 9, HELL_ST, seed, tl=9) + quader(w * 1.5, 0.08, 0.14, 'eisstein', 0.012, 0, HELL_ST[0], tl=0.9, bs=1).t(0, -0.04, 0.06) + schneelauf([(-w * 0.72, 0, 0.09), (w * 0.72, 0, 0.09)], 0.065, 0.06, seed, seg=1); return m
    if S.art == 'voll':
        m = _fenstervoll(w, h)
        if bank: m = m + quader(w * 1.5, 0.08 * h ** 0.5, 0.13, 'eisstein', 0.012, 0, STEIN[3], tl=0.3).t(0, -0.04 * h ** 0.5, 0.054) + decke(w * 1.5, 0.126, 0.06, seed, 0.012, 0.035, 9, 4).t(0, 0.0, 0.057) + in_art('pc', 0.62, zapfenreihe, (-w * 0.7, -0.08 * h ** 0.5, 0.10), (w * 0.7, -0.08 * h ** 0.5, 0.10), 10, (0.04, 0.17), 0.014, seed + 3)
        return m + gewaende(w * 1.06, h * 1.02, 0.13 * w ** 0.5, 0.11, 11 if h / w < 2.6 else 13, HELL_ST, seed, tl=0.5) if laibung else m
    if fern(): return ruhig(spitzfenster(w * 1.25, h * 1.08, seed))
    if S.art == 'pc' and stufe < 1:   # wie Quest nah: Scheibe, Rahmen, Steg
        S.art = 'q'; m = ruhig(spitzfenster(w, h, seed, 0.06, False)); S.art = 'pc'; return m + (_rahmen(_bogenlinie(w * 1.10, h * 1.03, 0.45, 4), 0.13 * w ** 0.5, 0.075, HELL_ST[0], 'eisstein', 0.0) if laibung else M())
    m = ruhig(spitzfenster(w, h, seed, 0.06, False))
    if S.art == 'pc' and laibung: m = m + _rahmen(_bogenlinie(w * 1.10, h * 1.03, 0.45, 5), 0.13 * w ** 0.5, 0.075, HELL_ST[0], 'eisstein', 0.0)
    if bank and S.art == 'pc': m = m + quader(w * 1.5, 0.08, 0.14, 'eisstein', 0, 0, HELL_ST[0]).t(0, -0.04, 0.06) + decke(w * 1.5, 0.14, 0.06, seed, 0.012, 0.03, 5, 4).t(0, 0, 0.06)
    return m


def anwand(m, R, y, grad, dz=0.0): return m.t(0, y, R + dz).r(0, grad, 0)


def konsolen(R, y, n, h=0.34, b=0.15, t=0.24, c=HELL_ST, seed=1):
    """Kragsteine rings unter dem Kranzgesims: geschwungene Volute je Stein."""
    if S.art not in ('voll', 'pc'): return M()
    g = np.random.default_rng(seed); n = n if S.art == 'voll' else max(6, int(n * 0.6)); f = np.array([(0, 0), (t * 0.18, h * 0.05), (t * 0.35, h * 0.30), (t * 0.62, h * 0.52), (t * 0.98, h * 0.70), (t, h), (0, h)]) if S.art == 'voll' else np.array([(0, 0), (t, h * 0.75), (t, h), (0, h)])
    q = platte(f, b, 0.012 if S.art == 'voll' and not GROSS else 0, 'eisstein', None, skal=0.8).t(0, 0, -b / 2).r(0, -90, 0); out = M()
    for i in range(n): out = out + q.f(c[int(g.integers(len(c)))]).t(0, y, R - 0.02).r(0, 360 * (i + 0.5) / n, 0)
    return out


def goldreif(r, y, h=0.07, d=0.035, n=48, c=GOLD): return goldring(r, y, h, d, n, c) if nah() else M()


def lisenen(R, y0, y1, n, b=0.17, t=0.09, versatz=0.5, seed=1, c=HELL_ST, schlicht=False):
    """Senkrechte Rippen am Turm: Schaft mit Basis und kleinem Kapitell."""
    if fern(): return M()
    H = y1 - y0; g = np.random.default_rng(seed); out = M()
    for i in range(n):
        if schlicht or S.art == 'q':   # weit weg: glatter Pfeiler, in der vollen Fassung mit Fase und Fuß
            f_ = S.art == 'voll'; c_ = c[int(g.integers(len(c)))]; q = (balken(b, H, t, c_, 0.022) if f_ else quader(b, H, t, 'eisstein', 0, 1, c_, tl=1.1, bs=1, skal=1.0)).t(0, (y0 + y1) / 2, R + t / 2 - 0.02) + (balken(b * 1.45, 0.18, t * 1.5, HELL_ST[2], 0.02).t(0, y0 + 0.09, R + t * 0.6) if f_ else M()); out = out + q.r(0, 360 * (i + versatz) / n, 0); continue
        q = kasten(b, H, t, c[int(g.integers(len(c)))], f=0.03).t(0, (y0 + y1) / 2, R + t / 2 - 0.02)
        if S.art == 'voll': q = q + balken(b * 1.45, 0.16, t * 1.5, HELL_ST[2], 0.02).t(0, y0 + 0.08, R + t * 0.6) + balken(b * 1.3, 0.06, t * 1.35, GOLD, 0.012, 'metall').t(0, y0 + 0.19, R + t * 0.55) + balken(b * 1.45, 0.12, t * 1.5, HELL_ST[2], 0.02).t(0, y1 - 0.07, R + t * 0.6)
        elif S.art == 'pc': q = q + quader(b * 1.45, 0.16, t * 1.5, 'eisstein', 0, 0, HELL_ST[2]).t(0, y0 + 0.08, R + t * 0.6)
        out = out + q.r(0, 360 * (i + versatz) / n, 0)
    return out


def wandring(R, y0, y1, reihen, feld, seed, fenster=(), farben=STEIN, vor=0.035, **k):
    """Mauerring aus Quadern zwischen y0 und y1 mit ausgesparten Fenstern [(y, grad, w, h)]."""
    L = TAU * R; F = []
    for y, gr, w, h in fenster:
        for o in (-1, 0, 1): F.append(oeffnung(np.radians(gr) * R + o * L, y - y0, w * 0.98, h * 0.99, 0.45)[0])
    return steinhaut(rund(R, y0), L, y1 - y0, reihen, feld, seed, farben, kette_frei(*F) if F else None, umlauf=True, vor=vor, zelle=0.27, **k)


def wandgrob(R, y0, y1, reihen, seed=1, n=8, farben=STEIN):
    """Turmwand der Quest-Fassung an Großbauten: geschlossenes Vieleck, die Steine sind Farbfelder im Verband (zwei Dreiecke je Feld, keine Fugen, kein Kern)."""
    g = np.random.default_rng(seed); Y = np.linspace(y0, y1, max(1, int(round(reihen))) + 1); w = np.arange(n + 1) * TAU / n; Cf = np.array([lin(c) for c in farben]); P, N, U, C, F = [], [], [], [], []; b = TAU * R / n; HV = STREIFEN['eisstein'][3]
    for i, (u, o) in enumerate(zip(Y[:-1], Y[1:])):
        f = np.repeat(Cf[g.integers(len(Cf), size=n)] * g.uniform(0.86, 1.10, (n, 1)), 2, 0)[i % 2:][:n] if i % 3 else Cf[g.integers(len(Cf), size=n)] * g.uniform(0.86, 1.10, (n, 1)); f = np.resize(f, (n, 3)); u0 = g.uniform(0, 1); sk = min(1, HV / (o - u) * 0.97)
        for k in range(n):
            z = 4 * len(P); P.append([[np.sin(q) * R, y, np.cos(q) * R] for q, y in ((w[k], u), (w[k + 1], u), (w[k + 1], o), (w[k], o))]); N.append([[np.sin(q), 0, np.cos(q)] for q in (w[k], w[k + 1], w[k + 1], w[k])]); C.append(f[k] * np.array([[0.80], [0.80], [1.06], [1.06]])); U.append(uv('eisstein', np.array([k, k + 1, k + 1, k]) * b, np.array([0.002, 0.002, o - u, o - u]) * 0.98, u0, sk)); F += [(z, z + 1, z + 2), (z, z + 2, z + 3)]
    return M(np.array(P).reshape(-1, 3), np.array(N, float).reshape(-1, 3), np.concatenate(U), np.clip(np.concatenate(C), 0, 1), None, np.array(F))


def _drehgrob(A, n, stoff='eisstein', c='#ffffff', schnee=None):
    """Drehkörper für die Ferne mit genau n Seiten."""
    A = np.array(A, float); w = np.linspace(0, TAU, n + 1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; P = np.stack([np.sin(w)[:, None] * A[None, :, 0], np.tile(A[:, 1], (n + 1, 1)), np.cos(w)[:, None] * A[None, :, 0]], -1).reshape(-1, 3); k = len(A); i, j = np.meshgrid(np.arange(n), np.arange(k - 1), indexing='ij'); q = (i * k + j).ravel(); F = np.concatenate([np.stack([q, q + k, q + k + 1], 1), np.stack([q, q + k + 1, q + 1], 1)]); f = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); F = F[np.linalg.norm(f, axis=1) > 1e-3 * A[:, 0].max() ** 2]
    f = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); mi = P[F].mean(1); g = np.diff(A, axis=0)[F.min(1) % k]; w_ = np.arctan2(mi[:, 0], mi[:, 2]); aus = np.stack([np.sin(w_) * g[:, 1], -g[:, 0], np.cos(w_) * g[:, 1]], 1); F = np.where(((f * aus).sum(1) < 0)[:, None], F[:, ::-1], F); d = np.gradient(A, axis=0); nr, ny = d[:, 1], -d[:, 0]; l = np.maximum(np.hypot(nr, ny), 1e-9); nr, ny = nr / l, ny / l; N = np.stack([np.sin(w)[:, None] * nr, np.tile(ny, (n + 1, 1)), np.cos(w)[:, None] * nr], -1).reshape(-1, 3)
    C = np.tile(lin(c), (len(P), 1)); C = C if schnee is None else C * (1 - schnee(P)[:, None]) + lin(SCHNEE[2]) * schnee(P)[:, None]; return M(P, N, uv(stoff, np.tile(w[:, None], (1, k)).ravel() * A[:, 0].max(), np.tile(L * 0.98, n + 1), 0.0, min(1, STREIFEN[stoff][3] / L[-1])), C, None, F)


MITTEL = dict(eisstein=(0.736, 0.806, 0.895), schnee=(0.855, 0.917, 0.980))   # mittlere Farbe der Streifen (linear)


def fernton(c, stoff='eisstein'):
    """Eckfarbe für glatte Flächen in der Ferne (Streifen 'weiss'): Steinton mal mittlere Farbe des Streifens, ohne gestreckte Textur und ohne Relief."""
    return lin(c) * np.array(MITTEL[stoff])


def felder(Z, n, seed=1, streu=0.09, w0=0.0):
    """Vielkant für die Ferne aus Abschnitten (r0, y0, r1, y1, Farbe): je Feld ein eigener Steinton, die harten Farbkanten wirken als Fugen, nur Eckfarben. Farbe auch als Funktion der Feldmitte (Winkel)."""
    g = np.random.default_rng(seed); w = np.linspace(0, TAU, n + 1) + w0; P, N, C = [], [], []
    for r0, y0, r1, y1, c in Z:
        l = np.hypot(r1 - r0, y1 - y0); t = 1 + g.uniform(-streu, streu, n)
        for i in range(n):
            for r, y, a in ((r0, y0, w[i]), (r0, y0, w[i + 1]), (r1, y1, w[i + 1]), (r1, y1, w[i])): P.append((np.sin(a) * r, y, np.cos(a) * r)); N.append(((np.sin(a) * (y1 - y0)) / l, (r0 - r1) / l, np.cos(a) * (y1 - y0) / l))
            C += [fernton(c((w[i] + w[i + 1]) / 2) if callable(c) else c) * t[i]] * 4
    q = np.arange(len(P) // 4) * 4; F = np.concatenate([np.stack([q, q + 1, q + 2], 1), np.stack([q, q + 2, q + 3], 1)]); P = np.array(P); F = F[np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1) > 1e-7]
    return M(P, np.array(N), uv('weiss', P[:, 0] * 0, P[:, 1] * 0 + 0.0031), np.array(C), None, F)


def ferndach(A, n, schnee, seed, w0=0.0):
    """Glattes Spitzdach für die Ferne, Profil A = [(r, y)] bis zur Spitze; darüber eine Schneekappe mit harter, gezackter Kante."""
    m = felder([(*p, *q, '#284a8c') for p, q in zip(A[:-1], A[1:])], n, seed, 0.10, w0); h = A[-1][1]; w = np.linspace(0, TAU, n + 1)[:-1] + w0; t = np.clip(schnee * (0.62 + 0.33 * np.cos(w - 2.6)) * np.where(np.arange(n) % 2, 1.18, 0.80), 0.12, 0.9); y = h * (1 - t); r = np.interp(y, [q[1] for q in A], [q[0] for q in A]) * 1.05 + 0.02
    P = np.vstack([np.c_[np.sin(w) * r, y, np.cos(w) * r], [0, h * 1.012 + 0.02, 0]]); sl = A[0][0] / h; N = np.vstack([np.c_[np.sin(w), np.full(n, sl), np.cos(w)] / np.hypot(1, sl), [0, 1.0, 0]]); i = np.arange(n)
    return m + M(P, N, uv('weiss', P[:, 0] * 0, P[:, 1] * 0 + 0.0031), np.tile(fernton(SCHNEE[2], 'schnee'), (n + 1, 1)), None, np.stack([i, (i + 1) % n, np.full(n, n)], 1))


def fernfenster(w, h):
    """Leuchtende Scheibe für die Ferne: fünfeckig (pcf) oder ein Viereck (qf)."""
    P = np.array([(-w / 2, 0), (w / 2, 0), (w / 2, h * 0.68), (0, h), (-w / 2, h * 0.68)] if S.art == 'pcf' else [(-w / 2, 0), (w / 2, 0), (w / 2, h * 0.9), (-w / 2, h * 0.9)]); P = np.c_[P, np.zeros(len(P))]; F = np.array([(0, i, i + 1) for i in range(1, len(P) - 1)]); return M(P, np.tile([0, 0, 1.0], (len(P), 1)), uv('weiss', P[:, 0] * 0, P[:, 1] * 0 + 0.0031), np.tile(SCHEIBE, (len(P), 1)), None, F).stoff('fenster')


def questfenster(w, h, steg=True):
    """Fenster der Quest-Fassung an Großbauten: Scheibe vor einer größeren Goldplatte (schlichter Rahmen), Goldsteg davor."""
    u = lambda b, o, y0, y1, z: np.array([(-b, y0, z), (b, y0, z), (b, y0 + (y1 - y0) * 0.62, z), (o, y0 + (y1 - y0) * 0.86, z), (0, y1, z), (-o, y0 + (y1 - y0) * 0.86, z), (-b, y0 + (y1 - y0) * 0.62, z)]); F = np.array([(0, i, i + 1) for i in range(1, 6)]); N = np.tile([0, 0, 1.0], (7, 1)); r = 0.10 * w ** 0.5
    R = u(w / 2 + r, w * 0.36 + r * 0.9, -r, h + r * 1.5, 0.025); P = u(w / 2, w * 0.36, 0, h, 0.055); g = M(R, N, uv('metall', R[:, 0], R[:, 1]), None, np.full(7, 1.0), F).f(GOLD); b = 0.045 * w ** 0.5; Q = np.array([(-b, 0, 0.075), (b, 0, 0.075), (b, h * 0.93, 0.075), (-b, h * 0.93, 0.075)])
    m = g + M(P, N, uv('weiss', P[:, 0] * 0, P[:, 1] * 0 + 0.0031), np.tile(SCHEIBE, (7, 1)), None, F).stoff('fenster'); return m if not steg else m + M(Q, N[:4], uv('metall', Q[:, 0], Q[:, 1]), None, np.full(4, 1.0), np.array([(0, 1, 2), (0, 2, 3)])).f(GOLD)


def rundturm(R, y1, y2, y3, dr, dy, dh, seed=1, sr=None, sh=0.72, rippen=10, fen=(), feld=0.56, reihe=0.36, dreihen=20, dspalten=44, kr=None, schnee=0.62, zapf=18, kons=20, unten=True, y0=0.0, knauf=None, n=56, fein=1.0, schlicht=False, von=None, fernfen=(0, 180)):
    """Runder Schlossturm. R Schaft, y1 mittleres Band, y2 Beginn der Auskragung, y3 Oberkante Kranz, dr/dy/dh Dach. fen = [(y, grad, w, h)].
    fein < 1: gröberes Mauerwerk in pc und q (für Bauten aus vielen Türmen)."""
    sr = sr or R * 1.20; kr = kr or dr * 0.93; ys = y0 + sh; ya = ys + (sr - R) * 1.3
    if fern():   # Vielkant aus einfarbigen Feldern
        pf = S.art == 'pcf'; grau = lambda c, f=0.80: '#' + ''.join('%02x' % int(255 * min(1, f * (int(c[k:k + 2], 16) / 255) ** 2.2) ** (1 / 2.2)) for k in (1, 3, 5)); st, st2, hl, dk, nv = grau(STEIN[1]), grau(STEIN[2]), HELL_ST[2], grau(DUNKEL_ST[1]), NAVY_ST[0]; ym = (y2 + y3) / 2; kl = R < 0.8
        if schlicht: nf = (6 if pf else 5 if R > 2 or not von and fernfen else 4); Z = [(R if von else sr, von or y0, R, y2, st), *([(R, y2, kr, ym, st2), (kr, ym, dr * 0.985, dy + 0.02, nv)] if pf else [(R, y2, dr * 0.985, dy + 0.02, nv)])]
        else:
            nf = 8 if kl else 10 if pf else 7; t = [ya, *((ya + (y1 - ya) * 0.5,) if pf else ()), *((y1,) if pf or not kl else ()), *(((y1 + y2) / 2,) if pf and not kl else ()), y2]; Z = [*([(sr, y0, sr, ys, dk), (sr, ys, R, ya, hl)] if pf else [(sr, y0, R, ya, dk)]), *[(R, p, R, q, (st, st2)[k % 2]) for k, (p, q) in enumerate(zip(t[:-1], t[1:]))], *([(R, y2, kr, ym, st2), (kr, ym, dr * 0.985, dy + 0.02, nv)] if pf or not kl else [(R, y2, dr * 0.985, dy + 0.02, nv)])]
        w0 = np.pi / nf if nf != 7 else 0.0; m = felder(Z, nf, seed, 0.09, w0)
        if not schlicht: m = m + felder([(R * 1.10, y1 - 0.10, R, y1 + 0.20, hl)], nf, seed, 0.03, w0)
        zf = np.cos(np.pi / nf) if w0 else 1.0
        for y, gr, w, h in [f for f in fen if f[1] in fernfen and (f[1] == 0 or pf)] if schlicht else fen: m = m + anwand(fernfenster(w * 1.3, h), np.interp(y, [y0, y2], [sr, R] if schlicht and not von else [R, R]) * zf, y, gr, 0.03)
        return m + ferndach([(dr, 0), *([(dr * 0.42, dh * 0.50)] if pf else []), (0.01, dh)], nf, schnee, seed, w0).t(0, dy, 0)
    qs = schlicht and S.art == 'q' and S.q < 0.4   # echte Quest-Fassung an Großbauten: das Wenigste
    kw = dict(schlicht=schlicht, **(dict(moertel=None) if schlicht and S.art == 'q' else {})); n = n * je(voll=0.62, pc=0.55, q=0.55 if S.q > 0.4 else 0.47) if schlicht else n; n = 8 / S.q if qs else n; rippen = int(round(rippen * je(voll=1, q=0.4))) if schlicht else rippen; gd = not (schlicht and S.art == 'q'); dspalten = dspalten * je(voll=0.75, pc=0.85, q=1) if schlicht else dspalten; dreihen = dreihen * je(voll=0.85, pc=1) if schlicht else dreihen; y0_ = max(von or -9, ya); gf = je(voll=1, pc=0.60 * fein, q=0.40 * fein); br = lambda h: max(2, h / reihe * gf); fl = feld * je(voll=1, pc=1.55 / fein ** 0.5, q=1.9); m = M()
    if unten and von is None: m = m + steinhaut(rund(sr, y0), TAU * sr, sh, max(1, 2 * gf), fl * 1.15, seed, DUNKEL_ST, umlauf=True, vor=0.05, zelle=0.17, **kw)
    if von is None: m = m + ringprofil(spline([(sr - 0.02, ys - 0.03), (sr + 0.045, ys - 0.02), (sr + 0.05, ys + 0.06), (sr * 0.985, ys + 0.11), (R * 1.07, ya - 0.05), (R * 1.05, ya + 0.02), (R * 0.97, ya + 0.05)], 2) if S.art == 'voll' else [(sr, ys - 0.03), (sr + 0.04, ys + 0.03), (R * 0.97, ya + 0.04)] if qs else [(sr, ys - 0.02), (sr + 0.04, ys + 0.04), (R * 1.05, ya), (R * 0.97, ya + 0.04)], n, HELL_ST[1]) + (schneekranz((sr + R) / 2 + 0.03, ys + 0.10, (sr - R) * 0.5, 0.07, seed + 1, 40 if schlicht else 80, 0.06, lueckig=0.5) if not schlicht or S.art == 'voll' else M())
    if qs: fl *= 1.45; reihe *= 1.45; rippen = 0; dreihen *= 0.72; dspalten *= 0.76
    if S.art != 'voll' and not qs: m = m + dreh([(R - min(0.30, 0.2 * R), y0_), (R - min(0.30, 0.2 * R), y2 + 0.1)], je(pc=12, q=10) / S.q, 'eisstein', '#2c3f70', hart=60, laengs=False, band=1)   # Kern: hinter Fugen und Fensterlaibungen bleibt es dicht
    off = () if S.art == 'q' else fen   # Quest: geschlossene Mauer, die Fenster sitzen davor (sonst bleiben dunkle Felder neben den groben Steinen)
    if qs: m = m + wandgrob(R, y0_, y1 - 0.12, (y1 - y0_) / 1.55, seed + 2) + wandgrob(R * 0.985, y1 + 0.20, y2, (y2 - y1) / 1.55, seed + 3)
    else: m = m + wandring(R, y0_, y1 - 0.12, br(y1 - y0_), fl, seed + 2, off, **kw) + wandring(R * 0.985, y1 + 0.20, y2, br(y2 - y1), fl, seed + 3, off, **kw)
    einf = schlicht and S.art != 'voll'   # Großbau in pc und q: Gesimse mit den wenigsten Kanten
    b = [(R * 0.96, y1 - 0.20), (R * 1.03, y1 - 0.19), (R * 1.05, y1 - 0.12), (R * 1.105, y1 - 0.05), (R * 1.115, y1 + 0.12), (R * 1.07, y1 + 0.18), (R * 0.96, y1 + 0.24)]; m = m + ringprofil(b if S.art == 'voll' else [b[0], (R * 1.13, y1), b[6]] if einf else [b[0], b[3], b[4], b[6]], n, HELL_ST[2]) + (goldreif(R * 1.11, y1 + 0.035, 0.075, 0.03, n) + schneekranz(R * 1.055, y1 + 0.17, R * 0.07, 0.055, seed + 4, 40 if schlicht else 80, 0.07, lueckig=0.35) if gd and not einf else M())
    m = m + lisenen(R, y0_, y1 - 0.14, rippen, 0.17 * (R / 1.4) ** 0.5, 0.10, 0.5, seed, schlicht=schlicht) + lisenen(R * 0.985, y1 + 0.2, y2 + 0.02, rippen, 0.15 * (R / 1.4) ** 0.5, 0.09, 0.5, seed + 1, schlicht=schlicht)
    # Auskragung: Kragsteine, blauer Steinring, Goldreifen
    ym = y2 + (y3 - y2) * 0.42; m = m + konsolen(R * 0.985, ym - 0.34, kons, 0.34, 0.15, kr - R + 0.04, seed=seed) + ringprofil([(R * 0.98, y2 - 0.02), (kr, ym), (kr, ym + 0.02)][:2 if einf else 3] if einf else [(R * 0.95, y2 - 0.02), (R * 1.0, y2), (kr, ym), (kr, ym + 0.02)] if S.art != 'voll' else spline([(R * 0.95, y2 - 0.03), (R * 1.02, y2 - 0.02), (R * 1.03, y2 + 0.05), (R * 1.0, y2 + 0.10), ((R + kr) / 2 - 0.02, (y2 + ym) / 2 + 0.05), (kr - 0.01, ym - 0.02), (kr, ym + 0.02)], 3), n, STEIN[0])
    if S.art != 'q': m = m + steinhaut(rund(kr - 0.02, ym), TAU * kr, y3 - ym, max(1, 1.6 * gf * 1.4), fl * 1.05, seed + 5, NAVY_ST, umlauf=True, vor=0.03, zelle=0.17, **kw)
    else: m = m + ringprofil([(kr, ym), (kr, y3)], n, NAVY_ST[0])
    m = m + ringprofil([(kr - 0.05, y3 - 0.05), (kr + 0.03, y3 - 0.04), (kr + 0.07, y3 + 0.03), (kr + 0.07, y3 + 0.12), (kr - 0.03, y3 + 0.16), (kr - 0.08, dy + 0.05)] if S.art == 'voll' else [(kr - 0.02, y3 - 0.06), (kr + 0.08, y3 + 0.07), (kr - 0.06, dy + 0.05)] if einf else [(kr - 0.02, y3 - 0.04), (kr + 0.06, y3 + 0.03), (kr + 0.06, y3 + 0.12), (kr - 0.06, dy + 0.05)], n, HELL_ST[0]) + (goldreif(kr + 0.01, ym + 0.03, 0.08, 0.035, n) if gd else M()) + (goldreif(kr + 0.055, y3 + 0.07, 0.06, 0.03, n) if not einf else M())
    def fe(w, h, k, gr):
        """Fenster je nach Sicht: an Großbauten rückwärts eine Fassung leichter."""
        weg = schlicht and np.cos(np.radians(gr)) < 0.1
        if qs or weg and S.art == 'q': return questfenster(w, h)
        return in_art('pc', 0.62, bfenster, w, h, k, stufe=0.5) if weg else bfenster(w, h, k, stufe=0.5 if schlicht else 1)
    if qs:   # die Fenster rücken auf die nächste Fläche des Achtecks, das dafür um eine halbe Seite gedreht wird
        zapf = 0; m = m.r(0, 22.5, 0)
        for y, gr, w, h in fen: m = m + anwand(questfenster(w, h, abs((gr + 180) % 360 - 180) < 80), R * (0.924 if y < y1 else 0.910), y, 45 * round(gr / 45), 0.0)
        fen = ()
    for y, gr, w, h in fen: m = m + anwand(fe(w, h, seed + int(gr % 360), gr), R if y < y1 else R * 0.985, y, gr, je(voll=-0.01, pc=0.0, q=0.055))
    if schlicht:   # Großbau: Dach aus gemalten Ziegelringen, Traufe und Knauf mit wenigen Kanten
        zk = (lambda: zapfenkranz(kr + 0.03, y3 - 0.03, zapf, (0.15, 0.62), 0.045, seed + 6)); m = m + (in_art('pc', 0.62, zk) if S.art == 'voll' else zk() if zapf else M()); q_ = S.art == 'q'
        if S.art == 'voll': d = in_art('pc', 0.62, kegeldach, dr, dh, dreihen, 0, seed, schnee=schnee, spitze=knauf, rund_=1.8, zapfen_=False)
        else: k_ = knauf or 0.10 * dr ** 0.5; kl = dr < 1.8; nk = 9 - kl if S.q < 0.4 else 12; d = kegeldach(dr, dh, je(pc=8, q=4 - kl if S.q < 0.4 else 8) / 0.62 + 0.1, 0, seed, schnee=schnee, knauf=False, kante=False, zapfen_=False, rund_=nk / 12) + _drehgrob([(dr * 0.96, -0.09), (dr * 1.045, -0.02), (dr * 0.97, 0.04)] if not qs else [(dr * 0.84, -0.03), (dr * 1.045, -0.03), (dr * 0.97, 0.05)], nk, 'metall', GOLD) + _drehgrob([(k_ * 0.5, -k_), (k_, k_ * 1.2), (0.004, k_ * 4.6)][qs:], 4 if qs else 5, 'metall', GOLD).t(0, dh, 0)
        return m + d.t(0, dy, 0)
    return m + (zapfenkranz(kr + 0.03, y3 - 0.03, zapf, (0.15, 0.62), 0.045, seed + 6) if zapf else M()) + kegeldach(dr, dh, dreihen * je(voll=1, pc=0.62 * max(fein, 0.8), q=0.70), dspalten * je(voll=1, pc=0.66 * max(fein, 0.8), q=0.66), seed, schnee=schnee, spitze=knauf).t(0, dy, 0)


def leichter(q, fn, *a, **k):
    """Bauteil in der PC-Fassung nach dem Schnitt der Quest-Fassung bauen (q = Feinheit der Rundungen): für Türme an Großbauten."""
    if S.art != 'pc': return fn(*a, **k)
    alt = S.q; S.art, S.q = 'q', q
    try: return fn(*a, **k)
    finally: S.art, S.q = 'pc', alt


def fahne(l=2.0, h=0.95, seed=1, c=ROT, wappen=True):
    """Wehende Fahne an der Stange (Stange bei x = 0, Oberkante y = 0): Wellen, Goldsaum, Schneeflocke, Schwalbenschwanz."""
    nx, ny = (je(voll=22, pc=9, q=5, pcf=3, qf=1), je(voll=8, pc=3, q=2, pcf=1, qf=1)) if GROSS else (je(voll=34, pc=12, q=7, pcf=3, qf=2), je(voll=12, pc=4, q=2, pcf=1, qf=1)); z = lambda x, y: 0.10 * (x / l) ** 0.8 * np.sin(x * 4.6 + 0.8 * y + seed) * l * 0.5 + 0.02 * np.sin(x * 9 + y * 4)
    def fn(u, v): y = -h * v * (1 - 0.10 * u); x = l * u * (1 - 0.20 * (1 - np.abs(2 * v - 1)) * u ** 3); return np.stack([x, y - 0.10 * u ** 2 * h, z(x, y)], -1)
    def col(u, v): s = ((v < 0.10) | (v > 0.90) | (u > 0.95)) & (ny > 3); C = np.where(s[..., None], lin(GOLD), np.where((np.abs(v - 0.5) < 0.24)[..., None], lin(c), lin(ROT2))); return C * (0.86 + 0.22 * np.cos(u * l * 4.6 + 0.9))[..., None]
    m = flaeche(fn, nx / max(S.q, 1e-6), ny / max(S.q, 1e-6), 'samt', None, dick=0.014 if S.art == 'voll' else 0, beid=True, col=col, minu=nx, minv=ny, skal=min(1, STREIFEN['samt'][3] / (h / ny)))
    if wappen and S.art == 'voll':
        for s in (1, -1): f = flocke(h * 0.23, 0.012, '#fff2cc', 0.8, aeste=1 if S.art == 'pc' else 2); f = f if s > 0 else f.r(0, 180, 0); f = f.t(l * 0.42, -h * 0.5, 0.018 * s); f.P[:, 2] += z(f.P[:, 0], f.P[:, 1]); m = m + f
    return m


def stange(h, r=0.035, y=0.0):
    if S.art == 'qf': q = _drehgrob([(r * 1.3, y), (r * 1.3, y + h)], 2, 'metall', GOLD); return q   # Band mit zwei Seiten
    if fern() or GROSS and S.art == 'q': return _drehgrob([(r * 1.3, y), (r * 1.3, y + h)], 3, 'metall', GOLD)
    return rohr([(0, y, 0), (0, y + h, 0)], r, 10, 'metall', GOLD, 1.0) + (kugel(r * 2.0, 12, 'metall', GOLD, 1.0).t(0, y + h, 0) if nah() else M())


@modell('Turm', 'Spitzturm', 'Schloss', 'RF_Turm', stufen=2, ao=0.5, note='Rundturm aus behauenen Eissteinen, Lisenen, Goldbänder, Ziegeldach mit Schnee; die Fahne weht')
def turm_(a):
    fen = [(4.05, g, 0.44, 1.42) for g in (0, 72, 144, 216, 288)] + [(7.45, g, 0.46, 1.55) for g in (0, 72, 144, 216, 288)]
    a += rundturm(1.40, 6.72, 9.45, 10.55, 1.86, 10.92, 4.25, 2, 1.68, 0.70, 10, fen, knauf=0.14); a += stange(1.62, 0.032, 15.72) if nah() else stange(2.4, 0.04, 14.95)
    a.teil(fahne(2.02, 0.98, 1).t(0.04, 17.30, 0), (0, 16.8, 0), pendelt(11, 5, (0, 1, 0))); sparen(a)


@modell('Mauerturm', 'Mauerturm', 'Schloss', 'RF_Mauerturm', stufen=2, ao=0.6, note='Wehrturm mit fünf Erkerfenstern unter eigenen Dächlein; vom Kranz rieselt Schnee')
def mauerturm(a):
    fen = [(3.30, g, 0.62, 1.42) for g in (0, 72, 144, 216, 288)]; a += rundturm(1.98, 5.55, 8.05, 8.85, 2.56, 9.12, 3.42, 7, 2.34, 0.64, 10, fen, feld=0.62, reihe=0.38, dreihen=19, dspalten=58, kr=2.36, zapf=26, kons=26, knauf=0.19)
    for i in range(5):   # Erker
        e = M(); b, h = 0.92, 1.42; y = 6.02
        if not fern():
            for s in (-1, 1): e = e + kasten(0.13, h, 0.34, HELL_ST[i % 4]).t(s * b / 2, y + h / 2, 0.12)
            e = e + kasten(b + 0.24, 0.14, 0.46, HELL_ST[2]).t(0, y - 0.05, 0.14) + kasten(b + 0.24, 0.12, 0.46, NAVY_ST[0]).t(0, y + h + 0.04, 0.14) + bfenster(0.62, 1.18, i, False, False).t(0, y + 0.10, 0.20)
            if S.art != 'q': e = e + goldleiste(b + 0.26, 0.05, 0.03).t(0, y + h + 0.04, 0.375) + quader(b, h, 0.06, 'eisstein', 0, 1, NAVY_ST[2], skal=0.27, tl=9).t(0, y + h / 2, 0.15) + sum((kasten(0.14, 0.26, 0.20, HELL_ST[1]).t(s * 0.33, y - 0.24, 0.08) for s in (-1, 1)), M()) + decke(b + 0.26, 0.2, 0.06, i, 0.01, 0.05, 9, 3).t(0, y + 0.02, 0.29)
            if S.art == 'voll': e = e + zapfenreihe((-b / 2, y - 0.12, 0.35), (b / 2, y - 0.12, 0.35), 9, (0.06, 0.26), 0.022, i)
        d = kegeldach(0.60, 0.78, je(voll=8, pc=4, q=5), je(voll=22, pc=12, q=12), 40 + i, schnee=0.55, zapfen_=False, spitze=0.05, knauf=S.art == 'voll', kante=S.art != 'q', rund_=0.6) if nah() else M(); a += (e + d.s_(1, 1, 0.62).t(0, y + h + 0.10, 0.06)).t(0, 0, 1.96).r(0, 72 * i, 0)
    if fern():
        for i in range(5): a += anwand(fernfenster(0.72, 1.24), 1.98, 6.12, 72 * i, 0.03)   # Erkerfenster
    rieseln(a, [(np.sin(np.radians(w)) * 2.50, 8.70, np.cos(np.radians(w)) * 2.50) for w in (je(voll=(36, 108, 180, 252, 324), pc=(36, 108, 180, 252, 324), q=(36, 180, 324)) if nah() else ())], 3.4, 3, 5, 0.26); sparen(a)


@modell('Tuermchen', 'Ecktürmchen', 'Schloss', 'RF_Tuermchen', stufen=2, ao=0.3, note='Kleiner Turm auf der Mauerkrone; vier Eiskristalle hängen am Kranz und glimmen')
def tuermchen(a):
    fen = [(3.12, g, 0.26, 0.78) for g in (0, 90, 180, 270)]
    a += rundturm(0.545, 2.82, 4.05, 4.42, 0.735, 4.55, 1.40, 31, 0.68, 0.32, 8, fen, feld=0.30, reihe=0.23, dreihen=12, dspalten=26, kr=0.68, zapf=14, kons=12, knauf=0.055, n=36, fein=0.8)
    for i in range(4 if nah() else 0): a += (kristall(0.050, 0.26, je(voll=7, pc=5, q=4), 'aqua', CYAN).t(0, 3.90, 0.66) + (dreh([(0.0, 0.0), (0.045, 0.0), (0.03, 0.05), (0.012, 0.16)], je(voll=14, pc=5 / .62), 'metall', GOLD, 1.0, hart=40, laengs=False).t(0, 3.99, 0.66) if S.art != 'q' else M())).r(0, 45 + 90 * i, 0)
    glimmen(a, 0.13, 3); sparen(a)

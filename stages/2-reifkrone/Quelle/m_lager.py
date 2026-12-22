"""Winterlager: Zelt, Lagerfeuer, Schlitten, Kiste, Fass, Laterne, Wegweiser, Holzstapel, Kochtopf, Schlafplatz, Eisangel, Waffenständer, Zaun.
Oben die gemeinsamen Handgriffe des Pakets (Holz, Nieten, Fell, Schneeauflagen, Ketten, Flammen)."""
from frost import *
from frost import _netz, _kipp
from grund import leihen
from asset import Motion
MM = leihen('m_moebel')
EI, EI2, GURT = '#98a0b8', '#666e8a', '#a87858'
ROT, ROT_D, CR, SEIL = '#d03c50', '#8c2638', '#f6ecd6', '#f4dcae'
FELL_H, FELL_D, FELL_W = ('#8a6a58', '#c8a68c', '#f4e4d2'), ('#4a3a40', '#7c6460', '#b89c90'), ('#a8b4cc', '#dfe7f4', '#ffffff')


# ------------------------------------------------------------------ Handgriffe
_quader, _flocke, _raute = quader, flocke, raute
def quader(sx, sy, sz, stoff='stein', f=.012, *a, **k): return _quader(sx, sy, sz, stoff, f if S.art == 'voll' and min(sx, sy, sz) > .0145 or min(sx, sy, sz) > .13 else 0, *a, **k)   # Fasen an kleinen Teilen nur in voll
def flocke(r=.1, d=.01, c=GOLD, g=1.0, *a, **k): k.setdefault('aeste', 2) if S.art == 'voll' else k.update(aeste=1); return _flocke(r, d, c, g, *a, **k)
def raute(b=.1, h=.16, mat='aqua', c=CYAN, d=None, fein=False):
    """Gefasste Eisraute; kleine in den Spielfassungen in der sparsamen Fassung."""
    if S.art == 'voll' or b > .06 or fein and S.art == 'pc': return _raute(b, h, mat, c, d)
    alt, S.spar, S.q = (S.spar, S.q), True, min(S.q, .3)
    try: return _raute(b, h, mat, c, d)
    finally: S.spar, S.q = alt
def _dreh(n): n = norm(np.asarray(n, float)); u = np.array([0, 1.0, 0]) if abs(n[1]) < 0.9 else np.array([1.0, 0, 0]); x = norm(np.cross(u, n)); return np.stack([x, np.cross(n, x), n], 1)
def nieten(L, r=0.012, c='#c4c8d8'): return sum((niete(r, c).mat(_dreh(n)).t(*p) for p, n in L), M()) if S.art == 'voll' else M()
def holz(p, q, b=0.08, d=0.08, c=HOLZ_H, n=(0, 0, 1), mitte=True, fein=True, **k): m = balken(p, q, b, d, c, n, fein=fein, **k); return m.t(*(-norm(np.asarray(n, float)) * d / 2)) if mitte else m
def reifen(r, y, h, d=0.008, c=EI, n=36, g=0.7): return dreh([(r - 0.004, y - h / 2), (r + d, y - h / 2), (r + d, y + h / 2), (r - 0.004, y + h / 2)], n, 'metall', c, g, hart=30, laengs=False)
def zwei(m): r = m.kopie(); r.F = r.F[:, ::-1]; r.N = -r.N; return m + r
def rund_(n, r, y=0.0, z0=0.0, x0=0.0): t = np.linspace(0, TAU, n + 1); return np.c_[x0 + np.cos(t) * r, 0 * t + y, z0 + np.sin(t) * r]
def regt(a, m, p, mo, **k):
    """Bewegtes Teil; in der Ferne steht es still und kostet keinen eigenen Aufruf."""
    if fern(): a += m
    else: a.teil(m, p, mo, **k)


def glitzer(a, P, r=.020, hoch=.07, seed=1, c='#e8ffff'):
    """Glitzernder Reif: winzige Sterne blitzen an den Punkten P auf und vergehen (nur Shader, im Spiel zusammen ein Aufruf)."""
    g = np.random.default_rng(seed)
    for i, p in enumerate(P if nah() else ()): s = r * g.uniform(.75, 1.25); k = lambda: dreh([(0, -s), (s * .20, 0), (0, s)], 4 / max(S.q, 1e-6), 'weiss', c, hart=5, streu=0); a.teil((k() + k().r(0, 0, 90)).stoff('aqua').t(*p), tuple(p), funkelt(hoch, 5 + int(g.integers(4)), ph=(i * .382) % 1))


def riesel(a, P, h, seed=1, r=.013):
    """Rieselnder Schnee: lose Körner lösen sich an den Punkten P von der Kante und fallen h Meter tief."""
    g = np.random.default_rng(seed)
    for i, p in enumerate(P if nah() else ()):
        m = sum((dreh([(0, -s), (s, 0), (0, s)], 4 / max(S.q, 1e-6), 'schnee', '#ffffff', hart=5, streu=0).t(*(g.uniform(-1, 1, 3) * (.05, .06, .035))) for s in r * g.uniform(.55, 1.15, je(voll=5, pc=4, q=3))), M()); a.teil(m.t(*p), tuple(p), Motion('tropfen', bob=h / 2, bob_c=3 + int(g.integers(3)), smin=.35, ph=(i * .382) % 1))


def leuchtraute(a, p, b, h, d=.014, n=(0, 0, 1), cyc=4, ph=0.0):
    """Pulsierende Rune: goldgefasste Eisraute, die langsam aufglimmt."""
    m = raute(b, h, d=d).mat(_dreh(n)).t(*p); regt(a, m, tuple(p), pulst(.09, cyc, ph=ph))


def kette(p, q, l=0.07, c='#a8b0c8', r=0.007, b=0.018):
    """Einzelne Kettenglieder von p nach q, abwechselnd gedreht."""
    p, q = np.asarray(p, float), np.asarray(q, float); n = max(2, int(np.linalg.norm(q - p) / (l * 0.72))); t = np.linspace(0, TAU, je(voll=17, pc=9, q=6, qf=5)); gl = rohr(np.c_[np.cos(t) * l * 0.5, np.sin(t) * b, 0 * t], r, je(voll=8, pc=5, q=4, qf=3) / max(S.q, 1e-6), 'metall', c, 0.8, geschlossen=True); x = norm(q - p); u = np.array([0, 1.0, 0]) if abs(x[1]) < 0.9 else np.array([1.0, 0, 0]); z = norm(np.cross(x, u)); B = np.stack([x, np.cross(z, x), z], 1)
    return sum((gl.r(90 * (i % 2), 0, 0).mat(B).t(*(p + (q - p) * (i + 0.5) / n)) for i in range(n)), M())


def zotteln(P, D, N, l, b, farben=FELL_H, seed=1, hang=0.35):
    """Fellzotteln: spitze, hängende Strähnen an den Punkten P in Richtung D (Fläche zeigt nach N)."""
    g = np.random.default_rng(seed); P, D, N = (np.asarray(x, float) for x in (P, D, N)); n = len(P); D = norm(D + g.normal(0, 0.28, (n, 3))); N = norm(np.broadcast_to(N, P.shape) + 0 * P); Q = norm(np.cross(N, D)); L = (l * g.uniform(0.6, 1.25, n))[:, None]; B = (b * g.uniform(0.7, 1.2, n))[:, None]; dn = np.array([0, -1.0, 0])
    V = np.stack([P - Q * B / 2, P + Q * B / 2, P + D * L * 0.55 - Q * B * 0.40 + N * B * 0.25 + dn * L * hang * 0.3, P + D * L * 0.55 + Q * B * 0.40 + N * B * 0.25 + dn * L * hang * 0.3, P + D * L + dn * L * hang], 1); F = (np.array([[0, 1, 3], [0, 3, 2], [2, 3, 4]])[None] + np.arange(n)[:, None, None] * 5).reshape(-1, 3); t = np.tile([0, 0, 0.55, 0.55, 1.0], n)
    h = np.repeat(g.uniform(-0.18, 0.18, n), 5); return zwei(M(V.reshape(-1, 3), np.repeat(norm(N + 0.35 * D), 5, 0), uv('fell', t * l + np.repeat(g.uniform(0, 3, n), 5), np.tile([0, 0.03, 0, 0.03, 0.015], n)), rampe(list(farben), np.clip(0.25 + 0.65 * t + h, 0, 1)), None, F))


def pelz(umriss, dick=0.05, farben=FELL_H, seed=1, zot=0.10, dichte=1.0, wellig=0.012):
    """Liegendes Fell aus einem Umriss (x, z): gewölbte Fläche mit Strähnen am Rand und einzelnen Büscheln oben."""
    U = np.asarray(umriss, float); U = spline(np.vstack([U, U[:1]]), je(voll=5, pc=3, q=2))[:-1]; k = len(U); c = U.mean(0); R = je(voll=9, pc=4, q=2, qf=1); g = np.random.default_rng(seed); q = np.linspace(1, 0, R + 1); X = c + (U[:, None] - c) * q[None, :, None]; X = np.concatenate([X, X[:1]]); h = dick * (1 - q ** 4) ** 0.6 + wellig * np.sin(X[..., 0] * 17 + seed) * np.cos(X[..., 1] * 13) * (1 - q ** 3); P = np.stack([X[..., 0], h, X[..., 1]], -1)
    m = nach_oben(_netz(P, k + 1, R + 1, 'fell', 1.4, 0.5, zu=True)); f = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); ok = np.linalg.norm(f, axis=1) > 1e-12; m.F, m.K = m.F[ok], m.K[ok]; m.C = rampe(list(farben), np.clip(0.55 + 0.30 * rauschen(m.P, 6, seed, 2) - 0.25 * (m.P[:, 1] < dick * 0.4), 0, 1))
    if not nah(): return m
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([U, U[:1]]), axis=0), axis=1))]; n = int(s[-1] / (zot * 0.32) * je(voll=1, pc=0.45, q=0.2) * dichte); t = (np.arange(n) + g.uniform(0, 0.8, n)) / n * s[-1]; W = np.vstack([U, U[:1]]); E = np.c_[np.interp(t, s, W[:, 0]), np.interp(t, s, W[:, 1])]; D = E - c; D = D / np.linalg.norm(D, axis=1, keepdims=True); br = zot * je(voll=0.42, pc=0.8, q=1.7); m = m + zotteln(np.c_[E[:, 0] - D[:, 0] * zot * 0.35, np.full(n, dick * 0.45), E[:, 1] - D[:, 1] * zot * 0.35], np.c_[D[:, 0], np.full(n, 0.12), D[:, 1]], (0, 1, 0), zot, br, farben, seed + 1, 0.30)
    if S.art != 'q':
        n2 = int(n * je(voll=2.2, pc=0.7)); r = np.sqrt(g.uniform(0, 0.95, n2)); j = g.integers(0, k, n2); E = c + (U[j] - c) * r[:, None]; D = norm(np.c_[E - c, 0 * r] + g.normal(0, 0.05, (n2, 3))); m = m + zotteln(np.c_[E[:, 0], dick * (1 - r ** 4) ** 0.6 * 0.92, E[:, 1]], np.c_[D[:, 0], np.full(n2, 0.30), D[:, 1]], (0, 1, 0), zot * 0.8, br, farben, seed + 2, 0.25)
    return m


def auflage(ort, d=0.05, nu=22, nv=12, seed=1, zack=1.0):
    """Schneefeld auf einer beliebigen Fläche: ort(a, b) mit a, b in −1..1 liefert (Punkt, Normale); runder Rand, dicke Mitte, gelappt."""
    nu, nv = max(4, int(nu * je(voll=1, pc=0.55, q=0.34, qf=0.22))), max(3, int(nv * je(voll=1, pc=0.55, q=0.34, qf=0.25))); g = np.random.default_rng(seed); ph = g.uniform(0, TAU, 4); s = lambda n: np.sin(np.linspace(-1, 1, n + 1) * np.pi / 2) * 0.5 + np.linspace(-1, 1, n + 1) * 0.5; A, B = np.meshgrid(s(nu), s(nv), indexing='ij'); a2 = A * (1 + 0.16 * np.sin(B * 4.1 + ph[0]) * np.abs(A)); b2 = B * (1 + zack * (0.22 * np.sin(A * 7.3 + ph[1]) + 0.12 * np.sin(A * 13 + ph[2])) * np.abs(B))
    if zack < .6: w_ = np.arctan2(B, A); k_ = 1 + .10 * np.sin(3 * w_ + ph[0]) + .06 * np.sin(5 * w_ + ph[1]); a2, b2 = A * np.sqrt(1 - B * B / 2) * k_, B * np.sqrt(1 - A * A / 2) * k_   # kleiner Fleck: rund statt vierzipflig
    P, N = ort(a2, b2); e = (np.clip(1 - np.abs(A) ** 4, 0, 1) * np.clip(1 - np.abs(B) ** 4, 0, 1)) ** 0.45
    h = d * (1.12 * e * (1 + 0.18 * np.sin(A * 5 + B * 3 + ph[3])) - 0.12); m = _netz(P + N * h[..., None], nu + 1, nv + 1, 'schnee', 1.5, 0.8); f = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]])
    if (f * N.reshape(-1, 3)[m.F[:, 0]]).sum() < 0: m.F = m.F[:, ::-1]; m.N = -m.N
    return schneeton(m, -0.15)


def zunge(h, r, seed=1, c0='#ffc448', c1='#d82c00', stoff='flamme'):
    """Flammenzunge: gedrehte, lodernde Form mit hellem Fuß."""
    g = np.random.default_rng(seed); ph = g.uniform(0, TAU, 3); m = dreh(spline([(0, -0.02 * h), (r * 0.72, 0.04 * h), (r, 0.20 * h), (r * 0.78, 0.45 * h), (r * 0.38, 0.72 * h), (r * 0.12, 0.90 * h), (0, h)], je(voll=4, pc=2, q=1)), je(voll=18, pc=9, q=6, qf=4) / max(S.q, 1e-6), 'weiss', '#ffffff', hart=180, mod=(lambda t, y: 1 + 0.20 * np.sin(3 * t + 7 * y / h + ph[0])) if S.art in ('voll', 'pc') else None).stoff(stoff).verlauf(c0, c1)
    m.P = m.P + np.stack([np.sin(m.P[:, 1] / h * 3.6 + ph[1]) - np.sin(ph[1]), 0 * m.P[:, 1], np.sin(m.P[:, 1] / h * 3.1 + ph[2]) - np.sin(ph[2])], 1) * (r * 0.42 * np.clip(m.P[:, 1:2] / h, 0, 1)); return m


def eisdorn(r, h, seed=1, n=6, schief=(0, 0), spitz=0.30, fuss=0.80, ringe=None, mat='eis', rau=0.05, hell=1.0):
    """Hoher Eisdorn: sechskantige Säule mit schmalen Kantenfasen, Wachstumsringen, Abschlägen und langer Spitze. Fuß bei y = 0."""
    g = np.random.default_rng(seed); n = n if nah() else 4; W = []
    for i in range(n): w = (i + g.uniform(-0.10, 0.10)) * TAU / n; W += [w] if S.art not in ('voll', 'pc') else [w - 0.07, w + 0.07] if S.art == 'pc' else [w - 0.09, w - 0.0, w + 0.09, w + TAU / n / 2]
    W = np.array(W + [W[0] + TAU]) + g.uniform(0, TAU); k = ringe or je(voll=max(16, int(h * 11)), pc=5, q=3, qf=2); t = np.r_[np.linspace(0, 1 - spitz, k)[:-1], np.linspace(1 - spitz, 1, je(voll=8, pc=3, q=2, qf=2))]; o = W[0]; pol = np.cos(np.pi / n) / np.cos(((W - o + 1e-9) % (TAU / n)) - np.pi / n) if S.art == 'voll' else np.ones(len(W)); prof = np.interp(t, [0, 0.06, 0.4, 1 - spitz, 1 - spitz * 0.45, 1], [fuss * 1.12, fuss, 1.0, 0.93, 0.50, 0.012]); T, WW = np.meshgrid(t, W, indexing='xy'); R = r * prof[None] * pol[:, None]
    R = R * (1 + (rau * np.sin(T * h * 7 + g.uniform(0, 6)) * 0.35 + rau * 0.5 * np.sin(3 * WW + 5 * T * h)) * (T < 0.985)); sx, sz = schief; X = np.stack([np.cos(WW) * R + sx * T ** 1.4, T * h, np.sin(WW) * R + sz * T ** 1.4], -1)
    if S.art == 'voll': X[:-1] += (rauschen((X[:-1] + seed).reshape(-1, 3), 4.5, seed, 2).reshape(X[:-1].shape[:2]) * r * rau)[..., None] * np.stack([np.cos(WW[:-1]), 0 * T[:-1], np.sin(WW[:-1])], -1); X[-1] = X[0]
    m = _netz(X, len(W), len(t), 'eis', TAU * r, h, zu=True); f = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); mi = m.P[m.F].mean(1); aus = np.c_[mi[:, 0] - sx * (mi[:, 1] / h) ** 1.4, 0 * mi[:, 1] + 0.05 * r, mi[:, 2] - sz * (mi[:, 1] / h) ** 1.4]
    if (f * aus).sum() < 0: m.F = m.F[:, ::-1]; m.N = -m.N
    ok = np.linalg.norm(f, axis=1) > 1e-13; m.F, m.K = m.F[ok], m.K[ok]; yy = m.P[:, 1] / h; ka = np.tile(np.array([0, 1.0, 0, 0.12] * n + [0]) if S.art == 'voll' else np.zeros(len(W)), (len(t), 1)).T.ravel(); m.C = np.clip(rampe(EISB, 0.10 + 0.48 * hell * yy ** 1.1 + 0.20 * ka + 0.10 * m.N[:, 2] + 0.10 * m.N[:, 1] + 0.10 * np.sin(yy * 21 + seed)), 0, 1); return m.stoff(mat)


def kiesel(halb, seed=1, ecken=9, c=FELS[0], c2=FELS[1], winzig=False, **k):
    """Kleiner Stein: klare Bruchflächen mit Fasen, ohne die feine Teilung der großen Felsen."""
    if fern(): k.pop('tief', 0); return brocken(halb, seed, 5, ecken, 3, .2, c=c)
    alt = S.art; S.art = {'voll': 'pc', 'pc': 'q'}.get(alt, 'qf') if not winzig else {'voll': 'q'}.get(alt, 'qf')
    try: return klotz(halb, seed, ecken, c, c2, **k)
    finally: S.art = alt


def _stirn(ring, nn, r, hirn):
    """Stirnfläche genau auf der letzten Kante des Stammes: kein Spalt, kein Überstand. Mitte, heller Ring, dunkle Rinde."""
    ring = np.asarray(ring, float); k = len(ring); c = ring.mean(0); f = je(voll=tuple(np.linspace(.12, .93, 8)), pc=(.5, .9) if r > .1 else (.86,), q=(.86,), qf=()); X = np.concatenate([[c]] + [c + (ring - c) * q for q in f] + [ring]); F = [(0, 1 + i, 1 + (i + 1) % k) for i in range(k)]
    for s in range(len(f)): u, v = 1 + s * k, 1 + (s + 1) * k; F += [t for i in range(k) for t in ((u + i, v + i, v + (i + 1) % k), (u + i, v + (i + 1) % k, u + (i + 1) % k))]
    F = np.array(F); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]).sum(0); F = F if fn @ nn > 0 else F[:, ::-1]; A = _dreh(nn); q = (X - c) @ A; C = rampe(['#a8734c', hirn, '#fff0d0'], np.r_[.95, np.repeat([.62, .50][:len(f)] if len(f) > 1 else [.62] * len(f), k), np.full(k, .10)]) if S.art != 'voll' else rampe(['#a8734c', hirn, '#fff0d0'], np.clip(.55 + .35 * np.cos((h := np.r_[0, np.repeat([*f, 1.0], k)]) * 21 + 1.2 * np.sin(2 * np.arctan2(q[:, 1], q[:, 0]))) - .5 * (h > .92), 0, 1)); return M(X, np.tile(nn, (len(X), 1)), uv('eiche', q[:, 0] + r, q[:, 1] + r, .37), C, np.zeros(len(X)), F).stoff('atlas')


def _dreh_stab(p, q, r, c):
    """Fernstufe eines Rundholzes: ein Mantel ohne Unterteilung."""
    alt, S.spar = S.spar, True
    try: return rohr([p, q], r, je(pcf=6, qf=5, voll=6) / max(S.q, 1e-6), 'rinde', c, zu=False)
    finally: S.spar = alt


def stamm_(p, q, r, c='#b89080', seed=1, n=16, hirn='#f4d0a4', rille=0.05):
    """Rundholz mit Rinde und Jahresringen an beiden Enden."""
    p, q = np.asarray(p, float), np.asarray(q, float); g = np.random.default_rng(seed); d = norm(q - p); m = stamm([p, (p + q) / 2 + g.normal(0, r * 0.08, 3), q], [r, r * g.uniform(0.94, 1.02), r * 0.97], n, 'rinde', c, rille=rille if nah() else 0, zu=False, mat='atlas', dunkel=1.0, seed=seed, seg=je(voll=7, pc=2, q=1)) if nah() else _dreh_stab(p, q, r * 1.04, c).stoff('atlas')   # fern: rund genug, dass es kein Kantholz wird
    k = int(np.flatnonzero(np.linalg.norm(m.P[1:] - m.P[0], axis=1) < 1e-6)[0]) + 1; return m + _stirn(m.P[:k], -d, r, hirn) + _stirn(m.P[-k - 1:-1], d, r, hirn)


def eisenlampe(R=0.215, h=0.44, n=6, dach=NAVY2, c=GOLD, flammen=True):
    """Sechseckige Laterne, Aufhängung bei y = 0, hängt nach unten; warme Scheiben, Goldrippen, Ziegelhaube mit Schnee."""
    q = lambda: n / max(S.q, 1e-6); b, o = -0.20 - h, -0.20; L = dreh(spline([(0.02, 0.0), (0.045, -0.03), (0.10, -0.075), (R * 0.86, -0.145), (R * 1.16, -0.195)], je(voll=4, pc=2, q=1)), q(), 'metall', dach, 0.35, hart=20) + dreh([(R * 1.10, -0.194), (R * 1.22, -0.195), (R * 1.22, -0.235), (R * 0.7, -0.235)], q(), 'metall', c, 1.0, hart=20, laengs=False); g_ = dreh([(R * 0.78, b), (R * 0.98, o - 0.03)], q(), 'weiss', None, hart=20, streu=0); g_.C = np.tile(SCHEIBE, (len(g_.P), 1)); L = L + g_.stoff('fenster')
    L = L + dreh([(R * 0.55, b), (R * 1.06, b), (R * 1.06, b - 0.045), (R * 0.75, b - 0.055)], q(), 'metall', c, 1.0, hart=20, laengs=False) + dreh(spline([(R * 0.80, b - 0.05), (R * 0.55, b - 0.10), (R * 0.2, b - 0.135), (0.0, b - 0.14)], 2), q(), 'metall', dach, 0.35, hart=20) + dreh(spline([(0, b - 0.215), (0.022, b - 0.19), (0.036, b - 0.165), (0.018, b - 0.14), (0, b - 0.13)], 2), 10, 'metall', c, 1.0)
    for i in range(n):
        w = i * TAU / n; L = L + rohr([(np.cos(w) * R * 0.79, b - 0.01, np.sin(w) * R * 0.79), (np.cos(w) * R * 1.0, o - 0.03, np.sin(w) * R * 1.0)], 0.013 * R / 0.2, 6, 'metall', c, 1.0)
        if S.art == 'voll': v = w + np.pi / n; k = np.cos(np.pi / n); nn = np.array([np.cos(v), 0.22, np.sin(v)]); L = L + flocke(R * 0.24, 0.006, c, b=0.13).mat(_dreh(nn)).t(np.cos(v) * R * 0.885 * k, (b + o - 0.03) / 2, np.sin(v) * R * 0.885 * k) + rohr([(np.cos(w) * R * 0.885, (b + o) / 2 - 0.09, np.sin(w) * R * 0.885), (np.cos(w + TAU / n) * R * 0.885, (b + o) / 2 - 0.09, np.sin(w + TAU / n) * R * 0.885)], 0.004, 5, 'metall', c, 1.0)
    if nah(): L = L + auflage(lambda a, b_: _kegelort(a * np.pi * 0.98, 0.55 + 0.42 * b_, R * 1.12, 0.17, -0.19), 0.028, 26, 7, 3)
    return L


def _kegelort(w, t, r, h, y0):
    """Punkt und Normale auf einem Kegel (t = 0 Traufe, 1 Spitze)."""
    R = r * (1 - t); l = np.hypot(r, h); return np.stack([np.cos(w) * R, y0 + h * t, np.sin(w) * R], -1), np.stack([np.cos(w) * h / l, r / l + 0 * w, np.sin(w) * h / l], -1)


# ------------------------------------------------------------------ Zelt
@modell('Zelt', 'Jagdzelt', 'Lager', 'RF_Zelt', stufen=2, ao=0.45, note='Türtuch und Wimpel wehen, Rauch zieht aus der Spitze')
def zelt(a):
    H, R0, y0 = 3.02, 1.92, 0.03; tuer = lambda v: 0.262 * np.clip(1 - v / 0.66, 0, 1) ** 0.75
    def fl(w, v, d=0.0): sag = 0.5 - 0.5 * np.cos(12 * w + np.pi); r = (R0 * (1 - v) + 0.10 * v) * (1 - 0.060 * sag * np.clip(1.1 - v, 0, 1) ** 0.4) + d; return np.stack([np.sin(w) * r, y0 + (H - y0) * v + 0.35 * d, np.cos(w) * r], -1)
    def bahn(u, v, d=0.0): t = tuer(v); return fl(t + (TAU - 2 * t) * u, v, d + (0.006 * np.sin(u * 190) * (1 - v) + 0.010 * np.sin(u * 71 + 9 * v) if S.art == 'voll' else 0))
    f = lambda v0, v1, d, nu, nv, c, st='samt', sicht=1: _aussen(flaeche(lambda u, v: bahn(u, (v0(u) if callable(v0) else v0) * (1 - v) + (v1(u) if callable(v1) else v1) * v, d), nu, nv, st, c, beid=False, minu=nu if S.art != 'qf' else 12, minv=max(1, int(nv * S.q))), sicht)
    n = je(voll=192, pc=60, q=36, pcf=24, qf=12); m = f(0.0, 1.0, 0.0, n, je(voll=44, pc=12, q=5, qf=2), ROT); v = (m.P[:, 1] - y0) / (H - y0); m.C = m.C * (1.08 - 0.38 * np.clip((v - 0.80) * 5, 0, 1) - 0.20 * np.clip(0.10 - v, 0, 0.1) * 10 + 0.10 * rauschen(m.P, 2.0, 4, 2))[:, None]; a += m; a += f(0.0, 1.0, -0.014, n // 2, je(voll=12, pc=5, q=3, qf=2), ROT_D, sicht=-1)
    if nah():
        tri = lambda u, z: np.abs(((u * z) % 1) * 2 - 1); z = 22; nb = je(voll=z * 8, pc=z * 4, q=z * 2)
        a += f(0.0, 0.040, 0.010, n, 1, NAVY2); a += f(0.040, 0.052, 0.012, n, 1, '#ffd878', 'metall'); a += f(0.115, 0.255, 0.010, nb, 1, CR); a += f(lambda u: 0.130 + 0.055 * tri(u, z), lambda u: 0.178 + 0.055 * tri(u, z), 0.016, nb, 1, NAVY2); a += f(0.262, 0.272, 0.012, n, 1, '#ffd878', 'metall'); a += f(0.098, 0.108, 0.012, n, 1, '#ffd878', 'metall'); a += f(0.70, 0.735, 0.010, n, 1, CR); a += f(0.755, 0.765, 0.012, n, 1, '#ffd878', 'metall')
    for i in range(12):   # Stangen, kreuzen sich über der Spitze
        w = TAU / 24 + i * TAU / 12; d = np.array([np.sin(w), 0, np.cos(w)]); s = np.array([d[2], 0, -d[0]]) * 0.05; l = 3.36 + 0.07 * ((i * 5) % 3) / 2; rr = lambda y: R0 + 0.035 - (R0 - 0.10) * y / H; a += rohr([d * rr(-0.14) + [0, -0.14, 0], d * rr(1.5) + [0, 1.5, 0] + s * 0.3, d * rr(l) * 1.0 + [0, l, 0] + s], lambda t: 0.040 - 0.014 * t, 9, 'eiche', HOLZ if i % 3 else HOLZ_D, zu=nah())
    if nah():
        for q in range(je(voll=5, pc=2, q=1)): a += rohr(rund_(je(voll=30, pc=14, q=8), 0.135 + 0.004 * q, 2.93 + 0.030 * q), 0.018, 6, 'seil', SEIL, geschlossen=False)
        for i in range(12):   # Schnürung: Seilschlaufen an jeder Stange, darunter Heringe
            w = TAU / 24 + i * TAU / 12
            if S.art == 'voll':
                for v_ in (0.08, 0.30, 0.52, 0.68): p = fl(np.array(w), np.array(v_), 0.03); a += rohr([p + np.array([np.cos(w) * 0.055 * np.cos(t), 0.022 * np.sin(2 * t), -np.sin(w) * 0.055 * np.cos(t)]) + np.array([np.sin(w), 0.3, np.cos(w)]) * 0.030 * np.sin(t) for t in np.linspace(-0.6, np.pi + 0.6, 9)], 0.009, 5, 'seil', SEIL)
        for i in range(1, 6):   # Verschluss über der Tür
            if S.art != 'q': y_ = 0.66 + 0.035 * i; p = fl(np.array(0.0), np.array(y_), 0.018); a += rohr([p + [-0.085, 0.02, -0.01], p + [0, 0, 0.015], p + [0.085, 0.02, -0.01]], 0.013, 7, 'eiche', HOLZ_H)
        for s in (-1, 1): e = np.array([fl(np.array(s * tuer(np.array(q)) ), np.array(q), 0.012) for q in np.linspace(0, 0.66, je(voll=14, pc=7, q=3))]); a += rohr(e, 0.020, 7, 'samt', CR)
    def klappe(u, v): t = tuer(v) * (1 - v * 0); return fl(-t * (1 - 0.92 * u) , v * 0.655, 0.035 + 0.030 * np.sin(u * 10 + 2 * v) * (1 - v)) if False else fl(-tuer(v * 0.655) * (1 - 0.95 * u), v * 0.655, 0.022 + 0.032 * np.sin(u * 9.5 + 1.5 * v) * (1 - v) * np.clip(u * 3, 0, 1))
    if not fern(): k = _aussen(flaeche(klappe, je(voll=20, pc=9, q=4) / S.q, je(voll=30, pc=11, q=5) / S.q, 'samt', '#e8dcc4', beid=False, minu=2, minv=2), 1); q = (k.P[:, 1] - y0) / (H - y0); k.C = np.where(((q > 0.10) & (q < 0.16) | (q < 0.045))[:, None], lin(NAVY2) * k.C.mean(1, keepdims=True) * 1.5, k.C); a.tuch(zwei(k), 0.06, 3, (0.35, 0, 1), oben=2.0)
    # Fell als Schwelle, Lager im Innern
    a += pelz([(-0.42, 1.25), (0.0, 1.20), (0.40, 1.28), (0.44, 1.80), (0.26, 2.14), (-0.20, 2.10), (-0.46, 1.75)], 0.05, FELL_H, 5, 0.11) if nah() else M(); a += dreh([(1.78, 0.015), (0, 0.02)], 24, 'erde', '#8a7068', laengs=False)
    if S.art in ('voll', 'pc'): a += pelz([(-1.15, -0.95), (-0.2, -1.15), (0.75, -0.95), (0.8, -0.25), (0.0, -0.10), (-1.1, -0.25)], 0.16, FELL_D, 6, 0.12, je(voll=1.0, pc=.38)); a += kissen(0.50, 0.28, 0.16, 'samt', NAVY2, 14, naht=GOLD).r(-68, 0, 0).t(-0.72, 0.28, -0.72)
    # Schneekranz mit Steinen
    ph = np.linspace(0.36, TAU - 0.36, je(voll=60, pc=26, q=13, qf=8)); a += schneelauf(np.c_[np.sin(ph) * 2.00, 0.01 * np.sin(ph * 5) - 0.03, np.cos(ph) * 2.00], 0.215, 0.17, 7, 1, 0.22, 0.05); g = np.random.default_rng(8)
    for i in range(je(voll=13, pc=13, q=9, qf=0)): w = 0.50 + i * (TAU - 1.0) / je(voll=12, pc=12, q=8) + g.uniform(-0.05, 0.05); s = g.uniform(0.09, 0.135); a += kiesel((s * 1.15, s * 0.9, s), 900 + i, 9, FELS[0], FELS[1], winzig=S.art != 'voll', unten=0.4).r(0, g.uniform(0, 360), 0).t(np.sin(w) * 2.09, 0.055, np.cos(w) * 2.09); a += rundhaube(s * 0.95, 0.05, 40 + i, 0.01, 0.04, 14, 3).t(np.sin(w) * 2.09, 0.05 + s * 0.78, np.cos(w) * 2.09) if i % 3 == 0 and S.art != 'q' else M()
    for wm, dw, vm, dv, sd in ((2.55, 0.62, 0.50, 0.23, 1), (-1.75, 0.42, 0.40, 0.13, 2), (0.95, 0.30, 0.50, 0.085, 3)) if nah() else ((2.55, 0.62, 0.50, 0.23, 1),): a += auflage(lambda A, B, wm=wm, dw=dw, vm=vm, dv=dv: (fl(wm + dw * A, vm + dv * B, 0.012), np.stack([np.sin(wm + dw * A) * 0.85, 0.53 + 0 * A, np.cos(wm + dw * A) * 0.85], -1)), 0.065, 30, 16, sd, 1.0 if dv > .1 else .45)
    if not fern():
        def wimpel(u, v): return np.stack([0.02 + 0 * v + (0.10 + 0.02 * np.sin(7 * v)) * 0 + 0.34 * v, 3.38 - 0.02 - (0.17 * (1 - v)) * u - 0.02 * v - 0.05 * v, -0.10 + 0.03 * np.sin(6 * v)], -1)
        w_ = flaeche(wimpel, 5, 14, 'samt', '#ffc850', minu=1, minv=4); a.tuch(w_, 0.05, 6, (0, 0, 1), oben=3.40)
        for i in range(je(voll=3, pc=2, q=1)): a.teil(sum((kugel(0.075 * q, 10, 'schnee', '#dfe6f4').t(dx, dy, dz) for q, dx, dy, dz in ((1, 0, 0, 0), (0.8, 0.07, 0.03, 0.02), (0.7, -0.05, 0.05, -0.03))), M()).t(0, 3.12, 0), (0, 3.12, 0), dampft(0.30, 2, 1.0, ph=i / 3)) if False else None


def _aussen(m, s=1):
    f = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); c = m.P[m.F].mean(1) * [1, 0, 1]
    if (f * c).sum() * s < 0: m.F = m.F[:, ::-1]; m.N = -m.N
    if (m.N * m.P * [1, 0, 1]).sum() * s < 0: m.N = -m.N
    return m


# ------------------------------------------------------------------ Feuer
def glutbett(r, y, n, seed, h=0.05):
    g = np.random.default_rng(seed); K = []
    for i in range(n): q = r * np.sqrt(g.uniform()); w = g.uniform(0, TAU); s = g.uniform(0.032, 0.066) * (r / 0.5) ** 0.4; gl = g.uniform() < 0.55; m = kiesel((s, s * 0.75, s), seed * 7 + i, 5, '#ffb050' if gl else '#4a3c40', '#ff6a1c' if gl else '#2c2428', tief=-2, unten=0.6 if gl else None, winzig=True).t(np.cos(w) * q, y + g.uniform(0, h), np.sin(w) * q); K.append(m.stoff('gluehen') if gl else m)
    return sum(K, M())


def verkohlt(s, y0, y1, seed=1):
    """Holz nach unten hin verkohlen, mit glimmenden Rissen."""
    h = np.clip((s.P[:, 1] - y0) / (y1 - y0), 0, 1); br = np.clip(1.05 - h * 1.7 + 0.45 * rauschen(s.P, 6, seed, 2), 0, 1); s.C = np.clip(s.C * (1 - br[:, None]) + lin('#241a1c') * br[:, None] + lin('#ff5a14') * (np.clip(rauschen(s.P, 11, seed + 5, 2) - 0.20, 0, 1) * 2.6 * br * (h < 0.45))[:, None], 0, 1); return s


@modell('Lagerfeuer', 'Lagerfeuer', 'Lager', 'RF_Lagerfeuer', stufen=2, ao=0.40, note='Flammen züngeln, Funken steigen, Glut in den Holzrissen')
def lagerfeuer(a):
    g = np.random.default_rng(1941); n = je(voll=11, qf=6)
    for i in range(n): w = (i + g.uniform(-.15, .15)) * TAU / n; b = g.uniform(.125, .165) * je(voll=1, qf=1.3); hh = g.uniform(.10, .14); a += kiesel((b, hh, b * .82), 1942 + i, 11, *(FELS, FELS2, FELS3)[i % 3], unten=0.5).r(0, 90 - np.degrees(w), 0).t(np.cos(w) * .755, hh * .72, np.sin(w) * .755); a += rundhaube(b * .92, .055, 60 + i, .012, .05, 18, 4, oval=.8).r(0, 90 - np.degrees(w), 0).t(np.cos(w) * .785, hh * 1.62, np.sin(w) * .785) if i % 4 != 1 and S.art != 'qf' else M()
    a += dreh(spline([(.70, .008), (.45, .045), (.22, .075), (0, .09)], 3), 32, 'erde', '#988c90', laengs=False); a += glutbett(.46, .085, je(voll=54, pc=20, q=7, qf=0), 1960, .04)
    for i in range(6):   # Scheite, oben zusammengelehnt
        w = i * TAU / 6 + .3; d = np.array([np.cos(w), 0, np.sin(w)]); q = np.array([d[2], 0, -d[0]]); a += verkohlt(stamm_(d * .60 + [0, .07, 0], -d * .06 + [0, .72 + .05 * (i % 3), 0] - q * .07, .062 + .008 * (i % 2), '#b88c74', 70 + i, 13), 0.05, 0.85, 80 + i)
    for i in range(je(voll=3, pc=2, q=0, qf=0)): w = i * 2.1 + 1.0; d = np.array([np.cos(w), 0, np.sin(w)]); q = np.array([d[2], 0, -d[0]]); a += verkohlt(stamm_(d * .42 - q * .3 + [0, .12, 0], d * .30 + q * .36 + [0, .15, 0], .05, '#a88068', 90 + i, 11), 0.0, 0.45, 95 + i)
    Z = [[(0, 0, .98, .20), (.12, .08, .66, .13), (-.12, -.05, .72, .13)], [(-.14, .14, .78, .15), (.05, .20, .52, .11), (-.24, .06, .44, .10)], [(.16, -.14, .80, .15), (.26, .02, .46, .10), (-.02, -.24, .54, .11)]]
    for i, L in enumerate(Z): m = sum((zunge(h, r, 100 + 10 * i + j).t(x, .12, z) + (zunge(h * .55, r * .55, 130 + 10 * i + j, '#fff0a0', '#ffb020').t(x * 1.12 + .02, .14, z * 1.12 + r * .62) if S.art == 'voll' else M()) for j, (x, z, h, r) in enumerate(L[:je(voll=3, pc=3, q=2, qf=1)])), M()); regt(a, m.s_(1, 1.27, 1).t(0, -.03, 0), (0, .12, 0), flackert(.13, 18 + 4 * i, ph=i * .31))
    if not fern():
        for i in range(je(voll=6, pc=4, q=3)): w = i * TAU / 6 * (1 if S.art == 'voll' else 1.6); p = (np.cos(w) * .16, .55, np.sin(w) * .16); a.teil(kugel(.013, 7, 'weiss', '#ffd070').s_(1, 1.7, 1).stoff('flamme').t(*p), p, funkelt(1.3, 5 + i % 4, ph=i * .37 % 1))
    a.licht.append((0, .6, 0))


# ------------------------------------------------------------------ Schlitten, Kiste, Fass
def kistchen(b, h, t, seed=1, c=HOLZ, deckel=NAVY2):
    """Kleine Reisekiste mit Rahmen, Deckel und Goldschloss; Boden bei y = 0."""
    m = M(); r = 3
    if fern(): return quader(b, h, t, 'eiche', 0, 0, c).t(0, h / 2, 0) + quader(b + .03, .055, t + .03, 'metall', 0, 0, deckel, g=.3).t(0, h + .026, 0)
    for i in range(r):
        y0, y1 = h * i / r, h * (i + 1) / r
        for s in (-1, 1): m = m + quader(b - .02, (y1 - y0) - .006, .022, 'eiche', .005, 0, [c, HOLZ_H][i % 2], tl=.10).t(0, (y0 + y1) / 2, s * (t / 2 - .015)); m = m + quader(.022, (y1 - y0) - .006, t - .04, 'eiche', .005, 2, [HOLZ_H, c][i % 2], tl=.10).t(s * (b / 2 - .015), (y0 + y1) / 2, 0)
    for sx in (-1, 1):
        for sz in (-1, 1): m = m + quader(.05, h, .05, 'eiche', .008, 1, HOLZ_D).t(sx * (b / 2 - .022), h / 2, sz * (t / 2 - .022)); m = m + quader(.062, .05, .062, 'metall', .008, 1, EI, g=.7).t(sx * (b / 2 - .022), .026, sz * (t / 2 - .022)) if S.art != 'q' else m
    m = m + quader(b + .03, .055, t + .03, 'metall', .012, 0, deckel, g=.3, tl=.12).t(0, h + .026, 0)
    for x in (-b * .28, b * .28): m = m + quader(.04, .066, t + .045, 'metall', .008, 2, GOLD, g=1.0).t(x, h + .026, 0)
    if nah(): m = m + quader(.075, .085, .02, 'metall', .008, 1, GOLD, g=1.0).t(0, h - .01, t / 2 + .012) + raute(.014, .022).t(0, h - .01, t / 2 + .022)
    return m


@modell('Schlitten', 'Lastenschlitten', 'Lager', 'RF_Schlitten', stufen=2, ao=0.35, note='Glöckchen am Zugseil, Kisten verzurrt, Fellrolle')
def schlitten(a):
    for s in (-1, 1):   # Kufen, vorn zur Schnecke aufgebogen
        P = spline([(-1.40, .060, 0), (-.9, .045, 0), (.55, .045, 0), (.98, .085, 0), (1.27, .235, 0), (1.42, .46, 0), (1.37, .655, 0), (1.235, .665, 0), (1.215, .56, 0)], je(voll=7, pc=4, q=2, qf=1)) + [0, 0, s * .47]; k = np.array([[-.028, -.040], [.028, -.040], [.034, -.030], [.034, .030], [.028, .040], [-.028, .040], [-.034, .030], [-.034, -.030]]) if nah() else recht2d(.066, .08)
        a += rohr(P, lambda t: 1 - .35 * np.clip((t - .86) / .14, 0, 1), quer=k, stoff='eiche', c=HOLZ, up=(0, 0, 1), runde=False); a += rohr(P[:-max(1, len(P) // 7)] + [0, -.0, 0] + np.array([0, 0, 0]), 1.0, quer=np.array([[-.030, -.052], [.030, -.052], [.030, -.040], [-.030, -.040]])[:, ::1], stoff='metall', c=EI, g=.8, up=(0, 0, 1), runde=False) if nah() else M()
        for x in (-1.02, -.32, .42): a += holz((x, .07, s * .47), (x + .02, .40, s * .43), .070, .055, HOLZ_D); a += quader(.095, .05, .08, 'metall', .008, 0, EI, g=.7).t(x, .105, s * .468) if nah() else M()
        a += holz((-1.22, .405, s * .43), (1.05, .405, s * .43), .075, .06, HOLZ); a += rohr(spline([(1.00, .40, s * .43), (1.20, .46, s * .45), (1.335, .60, s * .47)], 3), .024, 8, 'eiche', HOLZ_H)
        a += dreh(spline([(0, .018), (.03, .012), (.042, 0), (.03, -.012), (0, -.018)], 2), 14, 'metall', GOLD, 1.0).r(90, 0, 0).t(1.29, .60, s * .515) if nah() else M()
    for x in (-1.02, -.32, .42): a += holz((x + .02, .36, -.47), (x + .02, .36, .47), .07, .05, HOLZ_D)
    a += rohr([(1.33, .56, -.47), (1.33, .56, .47)], .026, 10, 'eiche', HOLZ_H); n = je(voll=9, pc=9, q=5, qf=3); C = [HOLZ_H, '#f4d0a4', HOLZ, '#ffe4c4']
    for i in range(n): x = -1.17 + 2.16 * (i + .5) / n; a += quader(2.16 / n - .014, .042, 1.02 - .02 * (i % 2), 'eiche', .008, 2, C[i % 4], tl=.09).r(0, 0, .5 * (-1) ** i).t(x, .462, .004 * (i % 3)); a += nieten([((x, .484, z), (0, 1, 0)) for z in (-.43, .43)], .011)
    a += kistchen(.54, .46, .66, 1).r(0, 2, 0).t(-.84, .484, 0); a += kistchen(.44, .39, .60, 2, HOLZ_H, '#8c2638').r(0, -3, 0).t(-.31, .484, .01)
    a += decke(.54, .64, .060, 3, .02, .035, 12, 10).t(-.84, 1.00, 0); a += rundhaube(.17, .04, 5, .01, .02, 16, 3, oval=1.25).t(-.32, .93, .03) if nah() else M()
    # Fellrolle mit roter Decke
    t = np.linspace(0, 1, je(voll=64, pc=28, q=10)); w = t * 2.3 * TAU; r = .055 + .145 * t; ph = np.stack([np.cos(w) * r, np.sin(w) * r], 1); L = .47; Z = np.array([-.47, -.345, -.335, -.27, -.26, -.04, -.03, .03, .04, .26, .27, .335, .345, .47]); R = flaeche(lambda u, v: np.stack([np.interp(u, t, ph[:, 0]), np.interp(u, t, ph[:, 1]), np.interp(v * 13, np.arange(14), Z) * (1 - .03 * u)], -1), (len(t) - 1) / S.q, 13 / S.q, 'samt', ROT, dick=.024 if S.art == 'voll' else 0); z = np.abs(R.P[:, 2]) / .985; R.C = np.where(((z > .262) & (z < .342) | (z < .034))[:, None], lin(CR), R.C) if nah() else R.C; a += R.t(.28, .69, 0) if nah() else dreh([(0, -.47), (.195, -.47), (.195, .47), (0, .47)], je(voll=10, pcf=10, qf=6) / max(S.q, 1e-6), 'samt', ROT, laengs=False, hart=40).r(90, 0, 0).t(.28, .69, 0)   # fern: geschlossene Walze
    if nah():
        for s in (-1, 1): e = np.arange(je(voll=54, pc=22, q=9)); q = e * TAU / len(e); a += zotteln(np.c_[.28 + np.cos(q) * .185, .69 + np.sin(q) * .185, 0 * q + s * .445], np.c_[np.cos(q) * .5, np.sin(q) * .5, 0 * q + s], np.c_[np.cos(q), np.sin(q), 0 * q], je(voll=.075, pc=.07, q=.05), je(voll=.035, pc=.075, q=.15), FELL_H, 7 + s, .2)
        for z in (-.18, .18): a += rohr(rund_(je(voll=28, pc=14, q=8), .212).dot(np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0.0]])) + [.28, .69, z], .013, 6, 'leder', GURT, geschlossen=True); a += quader(.05, .02, .05, 'metall', .006, 0, GOLD, g=1.0).t(.28, .908, z)
    for x, h in ((-.98, 1.012), (-.71, 1.012), (-.40, .942), (-.22, .942)) if nah() else (): P = [(x, .44, .53), (x, .485, .44), (x, h - .04, .355), (x, h + .008, .335), (x, h + .008, -.335), (x, h - .04, -.355), (x, .485, -.44), (x, .44, -.53)]; a += rohr(P, .012, 6, 'seil', SEIL)
    if nah():   # Zugseil mit Glöckchen
        S_ = np.array([(1.33, .56, -.30), (1.42, .42, -.16), (1.45, .37, 0), (1.42, .42, .16), (1.33, .56, .30)]); m = rohr(spline(S_, je(voll=6, pc=3, q=2)), .013, 7, 'seil', SEIL)
        for p in S_[1:4]: m = m + kugel(.034, je(voll=16, pc=9, q=6) / S.q, 'metall', GOLD, 1.0).t(p[0], p[1] - .045, p[2]) + (dreh([(.034, -.004), (.039, 0), (.034, .004)], 16, 'metall', '#fff0b0', 1.0, laengs=False).t(p[0], p[1] - .045, p[2]) if S.art != 'q' else M())
        a.teil(m, (1.33, .56, 0), pendelt(5, 5, (0, 0, 1)))
        for s in (-1, 1): a += zapfenreihe((-1.15, .435, s * .505), (.95, .435, s * .505), 22, (.04, .17), .013, 11 + s) if S.art != 'q' else M(); a += schneelauf([(-1.38, .10, s * .47), (.5, .088, s * .47)], .035, .03, 13 + s)
    a.fest = a.fest.s_(1, 1, 1.10)   # Breite des alten Schlittens
    for p in a.teile: p['m'] = p['m'].s_(1, 1, 1.10)


@modell('Kiste', 'Vorratskiste', 'Lager', 'RF_Kiste', stufen=2, ao=0.30, note='Bohlen, Eisenecken, Seilgriffe, Schneehaube mit Zapfen')
def kiste(a):
    B, T, H = .497, .400, .825; C = [HOLZ, HOLZ_H, '#d8ac88', '#f4d0a4']; n = 5
    for i in range(n):
        y0, y1 = .055 + (H - .10) * i / n, .055 + (H - .10) * (i + 1) / n
        for s in (-1, 1): a += holz((-B + .02, (y0 + y1) / 2, s * (T - .03)), (B - .02, (y0 + y1) / 2, s * (T - .03)), y1 - y0 - .008, .03, C[(i + (s > 0)) % 4]) if S.art != 'qf' else M(); a += holz((s * (B - .03), (y0 + y1) / 2, -T + .02), (s * (B - .03), (y0 + y1) / 2, T - .02), y1 - y0 - .008, .03, C[(i + 2 * (s > 0) + 1) % 4], n=(s, 0, 0)) if S.art != 'qf' else M()
    if S.art == 'qf': a += quader(2 * B - .03, H - .08, 2 * T - .03, 'eiche', 0, 0, HOLZ).t(0, .44, 0)
    for s in (-1, 1):   # Rahmen und Streben
        for y in (.055, H - .045): a += holz((-B - .012, y, s * (T - .005)), (B + .012, y, s * (T - .005)), .105, .045, HOLZ_D); a += holz((s * (B - .005), y, -T + .03), (s * (B - .005), y, T - .03), .105, .045, HOLZ_D, n=(s, 0, 0)) if nah() else M()
        for x in (-1, 1): a += holz((x * (B - .045), .10, s * (T - .003)), (x * (B - .045), H - .09, s * (T - .003)), .095, .04, HOLZ_D, f=.012); a += holz((s * (B - .003), .10, x * (T - .055)), (s * (B - .003), H - .09, x * (T - .055)), .09, .04, HOLZ_D, n=(s, 0, 0), f=.012) if nah() else M()
        a += holz((-s * (B - .11), .125, s * (T - .008)), (s * (B - .11), H - .115, s * (T - .008)), .085, .034, '#d8ac88'); a += holz((s * (B - .008), .125, -T + .12), (s * (B - .008), H - .115, T - .12), .085, .034, '#d8ac88', n=(s, 0, 0)) if nah() else M()
    for i in range(je(voll=5, pc=5, q=3, qf=1)): k = je(voll=5, pc=5, q=3, qf=1); z = -T + 2 * T * (i + .5) / k; a += quader(2 * B + .05, .05, 2 * T / k + (.03 if i in (0, k - 1) else 0) - .008, 'eiche', .009, 0, C[i % 4], tl=.08).t(0, H + .032, z * 1.03)
    if nah():
        for sx in (-1, 1):
            for sz in (-1, 1):
                for y in (.05, H - .03): a += quader(.125, .11, .125, 'metall', .012, 0, EI, g=.7).t(sx * (B - .040), y, sz * (T - .040))
                a += nieten([((sx * (B - .05 + dx), y + dy, sz * (T + .024)), (0, 0, sz)) for y in (.05, H - .03) for dx, dy in ((-.025, .028), (.025, -.028))] + [((sx * (B + .024), y + dy, sz * (T - .05 + dz)), (sx, 0, 0)) for y in (.05, H - .03) for dz, dy in ((-.025, .028), (.025, -.028))], .012, GOLD)
            P = spline([(sx * (B + .012), .60, -.13), (sx * (B + .030), .52, -.10), (sx * (B + .034), .475, 0), (sx * (B + .030), .52, .10), (sx * (B + .012), .60, .13)], je(voll=6, pc=3, q=1)); regt(a, rohr(P, .016, 8, 'seil', SEIL), (sx * (B + .012), .60, 0), Motion('blaettern', osc=4.5, osc_c=3, axis=(0, 0, sx), ph=0)); a += sum((dreh([(0, .016), (.028, .012), (.034, 0)], 12, 'metall', EI2, .7).r(0, 0, -90 * sx).t(sx * (B + .010), .60, z) for z in (-.13, .13)), M())
        a += flocke(.105, .014, '#dff4ff', .4, b=.12).t(0, .43, T + .010); leuchtraute(a, (0, .43, T + .026), .022, .034)
    a += decke(2 * B + .04, 2 * T + .05, .080, 21, .014, .055, 20, 16).t(0, H + je(voll=.055, pc=.068, q=.074, pcf=.092), 0)
    if S.art in ('voll', 'pc'):
        for s in (-1, 1): a += zapfenreihe((-B, H - .0, s * (T + .028)), (B, H - .0, s * (T + .028)), 13, (.03, .16), .013, 23 + s)
        a += zapfenreihe((B + .02, H, -T), (B + .02, H, T), 8, (.03, .12), .012, 26); a += schneestreu([(-.40, 0, T + .035), (.30, 0, T + .03), (B + .02, 0, .2)], .05, 4, .7) if False else M()
    glitzer(a, [(-.30, 1.02, .20), (.28, 1.01, .28), (.05, 1.03, -.18), (.40, .98, -.10), (-.46, .96, .36), (-.12, 1.02, .02)][:je(voll=6, pc=5, q=3)], .022, .08, 27); riesel(a, [(-.32, .86, T + .055), (.30, .84, T + .055), (B + .06, .86, .10)][:je(voll=3, pc=3, q=2)], .78, 28)


def fassleib(prof, H, n, C, seed=3, luft=.010):
    g = np.random.default_rng(seed); m = M(); n = je(voll=n, pc=n, q=max(8, n // 2), qf=6)
    for i in range(n):
        w0 = i * TAU / n; dw = TAU / n; gap = luft if S.art == 'voll' else 0; h0, h1 = g.uniform(-.004, .006, 2) if nah() else (0, 0)
        def fn(u, v): t = w0 + gap / 2 + (dw - gap) * u; y = h0 + v * (H + h1 - h0); R = prof(y) - .008 * (np.abs(2 * u - 1) ** 6 if S.art == 'voll' else 0); return np.stack([np.sin(t) * R, y, np.cos(t) * R], -1)
        u0 = g.uniform(); q = _aussen(flaeche(fn, je(voll=6, pc=1, q=1) / S.q, je(voll=18, pc=6, q=4, qf=2) / S.q, 'eiche', C[int(g.integers(len(C)))], beid=False, minu=1, minv=2, uvfn=lambda u, v: uv('eiche', v * H, (u + i % 3) * 2.0 / n, u0), streu=.03)); y = q.P[:, 1] / H; q.C = q.C * (g.uniform(.86, 1.08) * (1 - .22 * np.clip(.14 - y, 0, .14) / .14))[:, None]; m = m + q
    return m


@modell('Fass', 'Frostfass', 'Lager', 'RF_Fass', stufen=2, ao=0.30, note='Einzelne Dauben, Eisenreifen, gefrorene Rinnsale, Schneehaube')
def fass(a):
    H = 1.06; prof = lambda y: .345 + .080 * np.sin(np.clip(y / H, 0, 1) * np.pi) ** .85; a += fassleib(prof, H, 20, [HOLZ, HOLZ_H, '#d8ac88', '#e4bc98'], 31); a += dreh([(prof(H) - .005, H - .002), (.315, H - .002), (.315, H - .055), (0, H - .055)][::-1], je(voll=40, pc=40, q=40, pcf=10, qf=6) / (max(S.q, 1e-6) if fern() else 1), 'eiche', HOLZ_D, laengs=False, hohl=True); a += dreh([(prof(y) - .018, y) for y in np.linspace(.02, H - .06, 9)], 28, 'eiche', '#4a3034') if S.art == 'voll' else M()
    if nah(): a += sum((quader(.118, .022, 2 * np.sqrt(max(.01, .305 ** 2 - x * x)), 'eiche', .005, 2, [HOLZ_H, HOLZ][i % 2]).t(x, H - .046, 0) for i, x in enumerate(np.arange(-.24, .25, .12))), M()) if S.art != 'q' else M(); a += dreh([(.0, .032), (.036, .028), (.046, 0)], 14, 'eiche', HOLZ_D).t(.10, H - .036, .08)
    for y, b in ((.075, .062), (.30, .050), (.755, .050), (.985, .062)):
        a += dreh([(prof(y - b / 2) - .002, y - b / 2), (prof(y - b / 2) + .009, y - b / 2 + .002), (prof(y) + .013, y), (prof(y + b / 2) + .009, y + b / 2 - .002), (prof(y + b / 2) - .002, y + b / 2)] if nah() else [(prof(y) + .014, y - b / 2), (prof(y) + .014, y + b / 2), (prof(y) - .012, y + b / 2)], je(voll=48, pc=24, q=10, pcf=10, qf=6) / max(S.q, 1e-6), 'metall', EI if .2 < y < .9 else EI2, .8, laengs=False, hart=30).r(0, 90, 0)   # Ecken der Reifen auf den Ecken der Dauben
        a += nieten([((np.sin(w) * (prof(y) + .012), y, np.cos(w) * (prof(y) + .012)), (np.sin(w), 0, np.cos(w))) for w in np.arange(10) * TAU / 10 + y], .012)
    if nah():
        a += flocke(.115, .012, GOLD, b=.12).t(0, .53, prof(.53) - .004); leuchtraute(a, (0, .53, prof(.53) + .014), .020, .030)
        g = np.random.default_rng(33); nz = je(voll=34, pc=12, q=4)
        for y in (.955, .73):   # gefrorene Rinnsale unter den Reifen
            for i in range(nz): w = i * TAU / nz + g.uniform(-.08, .08); l = g.uniform(.05, .24) * (.45 + .75 * (np.sin(3 * w + 8 * y) > -.1)); a += zapfen(l, je(voll=.015, pc=.018, q=.026), int(g.integers(1e6)), 7, .02).t(np.sin(w) * (prof(y) + .012), y, np.cos(w) * (prof(y) + .012))
        a += rundhaube(.345, .115, 34, .035, .085, 34, 7, wild=.25).t(0, H - .005, 0)
        w = np.linspace(np.pi, np.pi + TAU, je(voll=40, pc=18, q=11)); a += schneelauf(np.c_[np.sin(w) * .388, 0 * w - .012, np.cos(w) * .388], .072, .055, 35, 1, je(voll=.28, pc=.22, q=.10), .0)   # Naht hinten
        glitzer(a, [(-.12, 1.175, .10), (.16, 1.15, .12), (.02, 1.19, -.10), (-.22, 1.12, -.08), (.24, 1.12, -.12)][:je(voll=5, pc=4, q=3)], .020, .08, 36); riesel(a, [(.10, 1.00, .42), (-.33, 1.00, .27), (.40, 1.00, -.10)][:je(voll=3, pc=3, q=2)], .92, 37)
        for i, w in enumerate((.35, 2.3, 4.4)[:je(voll=3, pc=2, q=1)]): p = (np.sin(w) * (prof(.60) + .035), .60, np.cos(w) * (prof(.60) + .035)); a.teil(kugel(.011, 7 / max(S.q, 1e-6), 'eis', '#e0f8ff', sy=1.5).stoff('aqua').t(*p), p, Motion('tropfen', bob=.29, bob_c=4 + i, smin=.5, ph=i * .3))
    else: a += rundhaube(.36, .115, 34, .02, .04).t(0, H - .02, 0)


# ------------------------------------------------------------------ Laterne, Wegweiser, Holzstapel
@modell('Laterne', 'Winterlaterne', 'Lager', 'RF_Laterne', stufen=2, ao=0.35, note='Lampe pendelt an der Kette, leuchtet nachts')
def laterne(a):
    a += holz((0, -.0, 0), (0, 3.04, 0), .165, .165, HOLZ_D, f=.032); a += quader(.24, .10, .24, 'metall', .02, 1, EI2, g=.6).t(0, .10, 0)
    for y, b in ((.30, .20), (.95, .19), (2.12, .19), (2.72, .195)): a += quader(b, .055, b, 'metall', .012, 1, EI2 if y < 1 else GOLD, g=.6 if y < 1 else 1.0).t(0, y, 0) if nah() else M()
    a += holz((-.26, 2.90, 0), (.90, 2.90, 0), .125, .115, HOLZ); a += holz((.06, 2.34, 0), (.50, 2.86, 0), .085, .075, HOLZ_H, krumm=-.03); a += quader(.045, .15, .145, 'metall', .012, 1, GOLD, g=1.0).t(.895, 2.90, 0); a += quader(.045, .15, .145, 'metall', .012, 1, GOLD, g=1.0).t(-.245, 2.90, 0) if nah() else M()
    a += raute(.030, .046).r(0, 90, 0).t(.918, 2.90, 0) if S.art in ('voll', 'pc') else M(); a += nieten([((x, 2.90, s * .060), (0, 0, s)) for s in (-1, 1) for x in (-.07, .07, .80)], .014, GOLD)
    if nah(): a += dreh(spline([(0, .02), (.02, .016), (.028, 0)], 2), 12, 'metall', EI, .7).r(180, 0, 0).t(.68, 2.838, 0)
    if S.art != 'qf':
        t = np.linspace(0, TAU, je(voll=17, pc=9, q=6)); L = rohr(np.c_[np.cos(t) * .026, 2.822 + np.sin(t) * .034, 0 * t], .0075, 6, 'metall', EI, .8, geschlossen=True) + kette((.0, 2.80, 0), (0, 2.665, 0), .052, EI, .0065, .015) if nah() else rohr([(0, 2.84, 0), (0, 2.66, 0)], .012, 4, 'metall', EI, .8)
    else: L = rohr([(0, 2.84, 0), (0, 2.66, 0)], .014, 4, 'metall', EI, .8)
    L = L + eisenlampe(.215, .40).t(0, 2.665, 0)
    if S.art in ('voll', 'pc'):
        g = np.random.default_rng(5); L = L + sum((zapfen(g.uniform(.04, .11), .010, 50 + i, 6).t(np.cos(w) * .255, 2.432, np.sin(w) * .255) for i, w in enumerate(np.arange(je(voll=14, pc=7)) * TAU / je(voll=14, pc=7) + .1)), M()); L = L + zunge(.16, .036, 7, '#fffbe0', '#ffb040').t(0, 2.10, 0)
    regt(a, L.t(.68, 0, 0), (.68, 2.85, 0), pendelt(3.0, 3, (.35, 0, 1))); a.licht.append((.68, 2.25, 0))
    a += schneelauf([(-.25, 2.955, 0), (.89, 2.955, 0)], .078, .085, 41, enden=.3); a += rundhaube(.125, .10, 42, .02, .05, 20, 5, spitz=.03).t(0, 3.03, 0)
    if S.art in ('voll', 'pc'): a += zapfenreihe((-.24, 2.845, .045), (.50, 2.845, .045), 12, (.03, .20), .013, 43); a += schneelauf([(.12, 2.44, 0), (.46, 2.84, 0)], .035, .03, 44)
    w = np.linspace(0, TAU, je(voll=22, pc=12, q=7, qf=5)); a += rundhaube(.14, .07, 45, .0, .02, 22, 5, spitz=.09, e=2.0).t(0, 0, 0) if nah() else M()


def schildbrett(l0, l1, sp, seed, runen=3):
    """Wegweiserbrett: Pfeilform mit Goldrand, eingelegten Rauten, Schneeleiste und Zapfen."""
    s = np.sign(sp - (l0 + l1) / 2); U = np.array([(l0, -.145), (l1, -.140), (sp, 0.0), (l1, .150), (l0, .142)] if s > 0 else [(l1, .145), (l0, .140), (sp, 0.0), (l0, -.148), (l1, -.140)]); m = platte(U, .058, .011 if S.art == 'voll' else 0, 'eiche', HOLZ); m = wackel(m, .004, 5) if S.art == 'voll' else m
    if S.art == 'voll': e = (l0 + l1) / 2; m = m + sum((leiste(abs(l1 - l0) * .92, .007, .006, '#6a4a40', 'eiche', 0).t(e, y, .057) for y in (-.052, .048)), M())
    mi = (l0 + l1) / 2; m = m + sum((raute(.030, .048, d=.014).t(mi + .20 * (i - (runen - 1) / 2) - s * .04, 0, .056) for i in range(runen)), M()) if nah() else m
    if S.art in ('voll', 'pc'): x = sp - s * .16; m = m + flocke(.062, .010, GOLD, b=.14).t(x, 0, .056) + nieten([((mi - s * .36, y, .058), (0, 0, 1)) for y in (-.08, .08)], .015)
    o = np.array([(min(l0, l1 if s > 0 else l0) + .0, .150, .029), ((l1 if s > 0 else l0) if s > 0 else l1, .150, .029)]); o = np.array([(l0 + .01, .146, .029), (l1 - .01, .148, .029)]); m = m + schneelauf(o, .046, .055, seed, enden=.25)
    a_, b_ = (l1, sp) if s > 0 else (l0, sp); m = m + schneelauf([(a_, .150, .029), (a_ + (b_ - a_) * .62, .060, .029)], .036, .035, seed + 1) if nah() else m
    return m + (zapfenreihe((l0 + .03, -.142, .03), (l1 - .03, -.142, .03), 11, (.03, .13), .011, seed + 2) if S.art in ('voll', 'pc') else M())


@modell('Wegweiser', 'Wegweiser', 'Lager', 'RF_Wegweiser', stufen=2, ao=0.30, note='Bretter wippen im Wind, Rauten aus Eis')
def wegweiser(a):
    a += holz((0, -.0, 0), (0, 2.28, 0), .185, .185, HOLZ_D, f=.030); a += quader(.25, .06, .25, 'metall', .014, 1, GOLD, g=1.0).t(0, 2.26, 0); a += rundhaube(.135, .085, 51, .02, .045, 20, 5).t(0, 2.285, 0)
    for y in (.16, .52): a += quader(.225, .06, .225, 'metall', .014, 1, EI2, g=.6).t(0, y, 0) if nah() else M()
    regt(a, schildbrett(-.70, .50, .84, 52).r(0, -13, 0).t(0, 1.90, .125), (0, 1.90, .115), pendelt(.9, 2, (0, 0, 1))); regt(a, schildbrett(-.50, .56, -.84, 55).r(0, 14, 0).t(0, 1.43, .125), (0, 1.43, .115), pendelt(.9, 3, (0, 0, 1), ph=.3))
    if S.art != 'qf': a += rundhaube(.17, .09, 57, .0, .02, 24, 5, spitz=.10, e=2.0); a += kiesel((.09, .065, .08), 58, 9, *FELS, unten=.4).t(.15, .04, .15); a += kiesel((.07, .05, .06), 59, 9, *FELS3, unten=.4).t(-.15, .03, -.12)
    if S.art == 'voll': a += sum((rohr(rund_(16, .118).dot(np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1.0]])) * [1, 1, 1] + [0, y, 0], .011, 6, 'seil', SEIL, geschlossen=True) for y in (1.14, 1.165, 1.19)), M()); a += zapfenreihe((-.10, 2.23, .125), (.10, 2.23, .125), 5, (.03, .10), .011, 60)


@modell('Holzstapel', 'Brennholzstapel', 'Lager', 'RF_Holzstapel', stufen=2, ao=0.45, note='Vierzehn Stämme mit Rinde und Jahresringen, dicke Schneehaube')
def holzstapel(a):
    r = .158; g = np.random.default_rng(61); hy = r * 1.72; F = ['#a8867c', '#8c6c68', '#c09c8c', '#987470']
    for j, k in enumerate((5, 4, 3, 2)):
        for i in range(k): x = (i - (k - 1) / 2) * 2 * r * .985; rr = r * g.uniform(.93, 1.0); l0, l1 = -.765 + g.uniform(-.03, .05), .785 + g.uniform(-.05, .07); a += stamm_((x, r + j * hy, l0), (x + g.uniform(-.01, .01), r + j * hy, l1), rr, F[int(g.integers(4))], 620 + 10 * j + i, 22)
    if nah():
        for z in (-.52, .52):   # Seil um den Stapel, Pflöcke
            for s in (-1, 1): a += holz((s * .755, -.0, z), (s * .72, .44, z), .06, .06, HOLZ_D) if S.art != 'q' else M()
        if S.art == 'voll': a += sum((rohr([(np.cos(t) * .02 + x, y, .80) for t in (0, 1)], .01, 5, 'rinde', '#9c7c70') for x, y in ()), M()); a += sum((stamm([(x, y, z), (x + dx * .5, y + .05, z + .01), (x + dx, y + .10, z)], [.030, .024, .020], 9, 'rinde', '#a8867c', mat='atlas', rille=.05, dunkel=1.0) for x, y, z, dx in ((.70, .22, .35, .06), (-.55, .50, -.2, -.10), (.40, .80, .5, .10))), M())
    ort = lambda A, B: (np.stack([A * .46, 1.105 + .07 * np.cos(A * .46 / r * np.pi) * (np.abs(A) < .8) - .30 * np.clip(np.abs(A) - .62, 0, 1) ** 1.2, B * .74], -1), np.stack([A * .25, 1 - .1 * A * A, 0 * A], -1)); a += auflage(ort, .165, 34, 28, 63, .45)
    if nah():
        for s in (-1, 1): a += schneelauf([(s * (2 * r * .985 * 1.52 + .02), r * 1.55 + hy * 1, -.70), (s * (2 * r * .985 * 1.52 + .02), r * 1.55 + hy * 1, .62)], .070, .055, 65 + s); a += schneelauf([(s * (2 * r * 2.02), r * 1.60, -.72), (s * (2 * r * 2.02), r * 1.60, .55)], .070, .060, 68 + s)
    if S.art in ('voll', 'pc'): a += zapfenreihe((-.40, 1.05, .800), (.40, 1.05, .800), 11, (.05, .24), .017, 70); a += zapfenreihe((-.40, 1.05, -.79), (.40, 1.05, -.79), 9, (.05, .20), .016, 71)
    glitzer(a, [(-.24, 1.33, .35), (.20, 1.33, -.05), (.02, 1.35, -.45), (.30, 1.22, .50), (-.33, 1.20, -.25), (.62, .60, .10)][:je(voll=6, pc=5, q=3)], .024, .09, 72); riesel(a, [(-.22, 1.00, .84), (.26, .98, .84), (.56, .86, .20)][:je(voll=3, pc=3, q=2)], .88, 73)

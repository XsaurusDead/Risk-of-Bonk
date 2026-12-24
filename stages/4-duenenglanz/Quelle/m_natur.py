"""Natur der Wüste: Palmen, Papyrus, Agaven, Lotus, Oase und Seeufer, Wüstenrose, Wurzeln, Leuchtpilze, Dünen und fließender Sand.
Dazu Bauteile, die Höhle und Lager mitbenutzen: viele Kopien eines Netzes, klare Bruchkanten, Fels mit waagerechten Schichten, Zapfen, Kristalle."""
from wueste import *
from wueste import _netz, _fl
from gestein import _schneiden
G = 'Oase und Pflanzen'
PALM = ['#123c2a', '#2a7242', '#68aa3c', '#d2e478']; DUERR = ['#5a3c1c', '#9a6c34', '#d0a458', '#f0d896']; AGAVE = ['#0f4a44', '#2c8268', '#86b456', '#e8d070']; SCHILF = ['#24502a', '#5a8c34', '#a4be4c', '#e6e08c']; LOTUS = ('#e85a9c', '#ffe2f0'); BLAUL = ('#3a5ae0', '#d4e4ff')
FELSC = '#fff2e2'; BERN = ('#a02c04', '#ff8a18', '#ffe07a')



# ------------------------------------------------------------------ Durchscheinender Sand
import asset, gltf, ding, functools
if 'dunst' not in bau.MATS: bau.MATS.append('dunst')
asset.STOFFE['dunst'] = dict(name=asset.PFX + 'Staub', emissive=(0.07, 0.048, 0.024), rough=1.0)      # eine Lage deckt zu 42 Prozent, dichter wird der Sand durch mehrere Lagen
if not getattr(gltf.GLB.material, 'dunst', 0):
    def _duenn(alt):
        @functools.wraps(alt)
        def material(g, name, *a, **k):
            i = alt(g, name, *a, **k)
            if name == asset.STOFFE['dunst']['name']: m = g.j['materials'][i]; m['alphaMode'] = 'BLEND'; m['pbrMetallicRoughness']['baseColorFactor'] = [1, 1, 1, 0.42]
            return i
        material.dunst = 1; return material
    gltf.GLB.material = _duenn(gltf.GLB.material)
if not getattr(ding.Ding.backen, 'dunst', 0):
    def _beiseite(alt):
        """Schwebender Sand wirft keinen Umgebungsschatten, trägt keinen und behält beide Seiten: für die Dauer des Schritts zur Seite legen."""
        @functools.wraps(alt)
        def f(s, *a, **k):
            i = bau.MATS.index('dunst'); weg = []
            def teil_(m, q): u, f_ = np.unique(m.F[q], return_inverse=True); return M(m.P[u], m.N[u], m.U[u], m.C[u], m.G[u], f_.reshape(-1, 3), m.K[q])
            for d, n in [(s.__dict__, 'fest')] + [(t, 'm') for t in s.teile + s.tuecher + s.wiegt]:
                m = d[n]; q = m.K == i
                if len(m.F) and q.any(): weg.append((d, n, teil_(m, q), q.all())); d[n] = teil_(m, ~q) if not q.all() else m; m.F = m.F[~q] if q.all() else m.F; m.K = m.K[~q] if q.all() else m.K
            r = alt(s, *a, **k)
            for d, n, m, ganz_ in weg: d[n] = m if ganz_ else d[n] + m
            return r
        f.dunst = 1; return f
    for _n in ('heilen', 'backen', 'ausmisten'): setattr(ding.Ding, _n, _beiseite(getattr(ding.Ding, _n)))
def rein(m):
    """Dreiecke ohne Fläche und unbenutzte Ecken entfernen."""
    k = np.linalg.norm(np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]), axis=1) > 1e-10; u, i = np.unique(m.F[k], return_inverse=True)
    return M(m.P[u], m.N[u], m.U[u], m.C[u], m.G[u], i.reshape(-1, 3), m.K[k])
def dunstnetz(P, F, aus, C):
    """Offenes Blatt aus schwebendem Sand, von beiden Seiten hell. aus = Richtung nach außen je Ecke."""
    N = normalen(P, F); f = np.sign((N[F].sum(1) * aus[F].sum(1)).sum(1)); F = np.where(f[:, None] < 0, F[:, ::-1], F); N = np.where((N * aus).sum(1)[:, None] < 0, -N, N)
    return rein(M(np.vstack([P, P]), np.vstack([norm(0.7 * N + [0, 0.6, 0]), norm([0, 0.9, 0] - 0.45 * N)]), None, np.vstack([C, C * [0.93, 0.89, 0.84]]), None, np.vstack([F, F[:, ::-1] + len(P)])).stoff('dunst'))
def straehnen(fl, n, seed, k, br, farbe, v=(0, 1), start=0.35, ende=0.35, dicht=1.0):
    """n feine Strähnen auf der Fläche fl(t, v) → P: verschieden lang, an beiden Enden spitz. start, ende = Anteil, um den sie später beginnen oder früher aufhören; br(t) = halbe Breite in Metern; farbe(t, v, P)."""
    if n < 1 or k < 1: return M()
    g = rng(seed); q = (np.arange(n) + g.uniform(0, 1, n)) / n; vm = (v[0] + (v[1] - v[0]) * (0.5 + 0.5 * np.sign(q - 0.5) * np.abs(2 * q - 1) ** dicht))[:, None]; t0 = start * g.uniform(0, 1, n) ** 1.8; t1 = 1 - ende * g.uniform(0, 1, n) ** 1.8
    s = np.linspace(0, 1, k + 1)[None]; t = t0[:, None] + (t1 - t0)[:, None] * s; ph = g.uniform(0, TAU, (n, 2)); vv = vm + 0.018 * (v[1] - v[0]) * (np.sin(9 * t + ph[:, :1]) + 0.6 * np.sin(23 * t + ph[:, 1:])) * (S.art == 'voll') + 0.02 * np.sin(5 * t + ph[:, 1:]); P = fl(t, vv); Q = norm(fl(t, vv + 1e-3) - P); T = norm(fl(t + 1e-3, vv) - P); Q = norm(Q - T * (Q * T).sum(-1, keepdims=True))
    b = (br(t) * g.uniform(0.45, 1.5, (n, 1)) * np.sin(np.pi * np.clip(s, 0, 1)) ** 0.55 * (1 + 0.35 * np.sin(17 * t + ph[:, :1])))[..., None]; X = np.stack([P - Q * b, P + Q * b], 2).reshape(-1, 3); a = np.cross(T, Q); a = np.repeat((a * np.sign((a * (P * [1, 0, 1])).sum(-1, keepdims=True) + 1e-9))[:, :, None], 2, 2).reshape(-1, 3)
    i = (np.arange(n)[:, None] * (k + 1) + np.arange(k)[None]).ravel() * 2; F = np.concatenate([np.stack([i, i + 1, i + 3], 1), np.stack([i, i + 3, i + 2], 1)]); C = np.repeat((farbe(t, vv, P) * g.uniform(0.86, 1.10, (n, 1, 1)))[:, :, None], 2, 2).reshape(-1, 3); return dunstnetz(X, F, a, np.clip(C, 0, 1))
def schleiertuch(fl, seed, nt, nv, farbe, v=(0, 1), t=(0, 1), franse=0.25, spitz=(0.25, 0.25)):
    """Zusammenhängende dünne Lage auf fl(t, v); beide Längsränder ausgefranst, die Enden laufen aus."""
    g = rng(seed); ph = g.uniform(0, TAU, 6); s = np.linspace(0, 1, nt + 1)[:, None]; tt = t[0] + (t[1] - t[0]) * s; w = np.clip(s / max(spitz[0], 1e-6), 0, 1) ** 0.6 * np.clip((1 - s) / max(spitz[1], 1e-6), 0, 1) ** 0.6
    fr = lambda a, b: 1 + franse * (0.55 * np.sin(13 * s + ph[a]) + 0.30 * np.sin(31 * s + ph[b])) + franse * 0.55 * (np.abs(((s * 23 + ph[a]) % 1) * 2 - 1) - 0.5) * (S.art == 'voll')
    r = np.linspace(-1, 1, nv + 1)[None]; h = np.where(r > 0, fr(0, 1), fr(2, 3)) * w * 0.5 * r; vv = (v[0] + v[1]) / 2 + (v[1] - v[0]) * h; P = fl(np.broadcast_to(tt, vv.shape), vv); Pn = P.reshape(-1, 3); F = bau._gitter(nt + 1, nv + 1); C = farbe(np.broadcast_to(tt, vv.shape), vv, P).reshape(-1, 3); return dunstnetz(Pn, F, Pn * [1, 0, 1] - (Pn * [1, 0, 1]).mean(0) * 0, np.clip(C, 0, 1))


# ------------------------------------------------------------------ Bauteile
def achsen(Y, w=None):
    """Drehmatrizen, deren y-Achse nach Y zeigt; w = Drehung um diese Achse."""
    Y = norm(np.atleast_2d(np.asarray(Y, float))); X = norm(np.cross(np.where(np.abs(Y[:, 1:2]) > 0.9, [[1.0, 0, 0]], [[0, 1.0, 0]]), Y)); Z = np.cross(X, Y)
    if w is not None: w = np.broadcast_to(w, len(Y))[:, None]; X = X * np.cos(w) + Z * np.sin(w); Z = np.cross(X, Y)
    return np.stack([X, Y, Z], -1)


def viele(m, P, R=None, s=1.0, C=None, seed=1):
    """n Kopien eines Netzes an P, gedreht mit R (n,3,3), Größe s (n,) oder (n,3), Farbfaktor C (n,3)."""
    P = np.atleast_2d(np.asarray(P, float)); n, k = len(P), len(m.P)
    if not n or not k: return M()
    s = np.broadcast_to(np.asarray(s, float).reshape(-1, 1) if np.ndim(s) == 1 else s, (n, 3))[:, None]; Q, N = m.P[None] * s, m.N[None] / np.maximum(s, 1e-9)
    if R is not None: Q = np.einsum('nij,nkj->nki', R, Q); N = np.einsum('nij,nkj->nki', R, N)
    U = np.broadcast_to(m.U, (n, k, 2)).copy(); U[..., 0] += rng(seed).uniform(0, 1, (n, 1)); c = np.broadcast_to(m.C, (n, k, 3)) * (1 if C is None else np.asarray(C, float)[:, None]); o = (np.arange(n) * k)[:, None, None]
    return M((Q + P[:, None]).reshape(-1, 3), norm(N).reshape(-1, 3), U.reshape(-1, 2), np.clip(c, 0, 1).reshape(-1, 3), np.tile(m.G, n), (m.F[None] + o).reshape(-1, 3), np.tile(m.K, n))


def kanten(P, F, X, grad=38):
    """Ecken an Knicken über grad trennen: klare Bruchkanten, dazwischen weich. X = Merkmale je Ecke."""
    V = P[F]; fn = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); l = np.linalg.norm(fn, axis=1); q = l > 1e-10; F, V, fn, l = F[q], V[q].reshape(-1, 3), fn[q], l[q]; n = np.repeat(fn / l[:, None], 3, 0); w = np.repeat(fn, 3, 0)
    key = np.unique(np.round(V * 4000).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1); o = np.argsort(key, kind='stable'); k, n, w = key[o], n[o], w[o]; N = w.copy(); c = np.cos(np.radians(grad))
    for d in range(1, 24):
        g = k[d:] == k[:-d]
        if not g.any(): break
        q = g & ((n[d:] * n[:-d]).sum(1) > c); i = np.flatnonzero(q); N[i + d] += w[i]; N[i] += w[i + d]
    R = np.empty_like(N); R[o] = norm(N); XX = X[F].reshape(-1, X.shape[1]); _, i, inv = np.unique(np.c_[np.round(V * 4000), np.round(R * 40), np.round(XX * 500)].astype(np.int64), axis=0, return_index=True, return_inverse=True); return V[i], R[i], XX[i], inv.reshape(-1, 3)


def felsnetz(P, F, bahn=1.2, seed=1, c=FELSC, hell=None, sand=0.75, grad=None, stoff='schicht', oben='sand', fuss=0.30, neig=0.03, dunkel=0.66, obenc=SANDF, aus=None, mat='atlas'):
    """Fels mit waagerechten Bändern in echter Höhe (jede Schicht läuft um den Stein), Sand auf ebenen Stellen, dunkler Fuß, helle Kanten."""
    fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    if aus is not None and (fn * (P[F].mean(1) - aus)).sum() < 0: F = F[:, ::-1]
    g = rng(seed); bahn = bahn * je(voll=1, pc=1.3, q=2.2, pcf=2.6, qf=3); u0, v0 = g.uniform(0, 3), g.uniform(0, 9); p, N, X, F = kanten(P, F, (np.zeros(len(P)) if hell is None else hell)[:, None], grad or je(voll=50, pc=42, q=42)); fn = np.cross(p[F[:, 1]] - p[F[:, 0]], p[F[:, 2]] - p[F[:, 0]]); ax = np.argmax(np.abs(fn) * [1, 0.95, 1], 1); T = M(); H = []; lo, hi = P[:, 1].min(), P[:, 1].max(); O = []
    for a in range(3):
        f = F[(ax == a) & ((a != 1) | (fn[:, 1] > 0) | True)]
        if not len(f): continue
        flach = a == 1 and oben is not None; st = oben if flach else stoff; b = bahn * (0.30 if flach and nah() else 0.8 if flach else 1); i, inv = np.unique(f, return_inverse=True); q = p[i]; u, v = {0: (q[:, 2], q[:, 1] + neig * q[:, 2]), 1: (q[:, 0], q[:, 2]), 2: (q[:, 0], q[:, 1] + neig * q[:, 0])}[a]
        w_ = 1.01 * np.ptp(v); b = max(b, w_) if S.art == 'qf' or (S.art == 'pcf' and b > 0.72 * w_) else b; v0_ = v0
        if not nah() or S.art == 'q':   # passt der Stein in eine Bahn, wird er gar nicht zerschnitten
            if b >= w_: v = v - v.min() + 0.002 * b + (b - w_) * (v0 / 9); v0_ = 0
        A_, B_, C_, f = _schneiden(q, N[i], np.c_[X[i], u, v + (40 + int(v0_ * 2)) * b], inv.reshape(-1, 3), 2, b); m = M(A_, B_, uv(st, C_[:, 1], C_[:, 2], u0, STREIFEN[st][3] / b), None, None, f); T = T + m; H.append(C_[:, 0]); O.append(np.full(len(A_), flach))
    h, o = np.concatenate(H), np.concatenate(O); gr = max(np.ptp(P, 0).mean(), 1e-6); n = rauschen(T.P, 5 / gr, seed, 3); y = (T.P[:, 1] - lo) / max(1e-6, hi - lo); w = np.clip((T.N[:, 1] - 0.42 + 0.35 * n) * 2.4, 0, 1) * sand; w = np.where(o, np.where(T.N[:, 1] > 0, np.maximum(w, 0.85), 0.35), w * 0.45)[:, None]
    C = lin(c) * (1 - w) + lin(obenc) * w * 1.05; C = C * (dunkel + (1 - dunkel) * np.clip(y / fuss, 0, 1))[:, None] * (1 + 0.42 * np.clip(h, -1, 1))[:, None] * (1 + 0.09 * n)[:, None] * (0.94 + 0.12 * np.clip(T.N[:, 1:2], -1, 1)); T.C = np.clip(C, 0, 1); return T.stoff(mat)


def felsstock(H, rx, rz=None, seed=1, lagen=7, ecken=7, profil=None, stufe=0.10, kluft=0.05, y0=-0.05, bahn=None, c=FELSC, kuppe=0.05, nth=96, rau=0.018, neig=(0, 0), sand=0.75, versatz=0.035, fein=1.0, deckel=True, streck=0.05, fuss=0.3):
    """Geschichteter Fels: kantiger Grundriss, feste und weiche Lagen mit Absätzen, Klüfte, gebrochene Kanten; Fuß bei y0, Oberkante H."""
    g = rng(seed); rz = rz or rx; profil = profil or (lambda t: 1 - 0.20 * t ** 1.7); gr = (rx + rz) / 2; w = (np.arange(ecken) + g.uniform(-0.28, 0.28, ecken)) * TAU / ecken + g.uniform(0, 1); d = g.uniform(0.86, 1.02, ecken); di = g.uniform(0.55, 1.6, lagen); ys = y0 + np.r_[0, np.cumsum(di)] / di.sum() * (H - y0); hs = np.where((np.arange(lagen) + int(g.integers(2))) % 2, g.uniform(0.75, 1, lagen), g.uniform(0, 0.5, lagen)); vd = g.uniform(-streck, streck, (lagen, ecken)); vx = g.normal(0, versatz, (lagen, 2)); vx[0] = 0; lg = np.arange(lagen); kl = g.uniform(0, TAU, 9); kt = g.uniform(0.4, 1, (lagen, 9)) * (hs[:, None] > 0.5)
    if S.art not in ('voll', 'pc'):
        m = {'q': max(2, int(np.ceil(lagen * (0.32 + 0.45 * S.misch)))), 'qm': 2, 'pcm': 3, 'pcf': 2 if H < 12 else 4, 'qf': 1 if H < 6 else 2 if H < 12 else 3}[S.art]; gp = np.array_split(lg, m); ys = np.r_[[ys[q[0]] for q in gp], ys[-1]]; hs = np.array([hs[q].max() if i % 2 == 0 else hs[q].min() for i, q in enumerate(gp)]); vd = np.array([vd[q].mean(0) for q in gp]); vx = np.array([vx[q].mean(0) for q in gp]); lagen = m
    if S.art == 'voll': n = int(nth * fein); th = np.linspace(0, TAU, n + 1)
    else:
        ec = []
        for i in range(ecken): j = (i + 1) % ecken; A_ = np.array([[np.cos(w[i]), np.sin(w[i])], [np.cos(w[j]), np.sin(w[j])]]); q = np.linalg.solve(A_, [d[i], d[j]]); ec.append(np.arctan2(q[1], q[0]) % TAU)
        ec = np.sort(ec); ec = np.sort(np.r_[ec - 0.075, ec + 0.075]) if S.art == 'pc' and fein > 0.55 else ec if S.art != 'qf' or ecken < 7 else ec[::2]; th = np.r_[ec, ec[0] + TAU]
    ct = np.cos(th[:, None] - w[None]); Z = []; e_ = 0.030 * gr / max(gr, 0.4) ** 0.35
    for k in range(lagen):
        a, b = ys[k], ys[k + 1]; dy = b - a; dd = d * (1 + vd[k])
        R = (np.maximum(ct / dd, 0) ** 24).sum(1) ** (-1 / 24) if S.art == 'voll' else 1 / np.maximum((ct / dd).max(1), 1e-3)
        s = 1 - stufe * (1 - hs[k]); e = min(0.24 * dy, 0.05 * gr)
        if S.art == 'voll': m = max(1, int(np.ceil(dy / (0.085 * gr * 2)))); rei = [(a, 1.0, -0.6), (a + 0.4 * e, 0.3, 0)] + [(q, 0, 0) for q in np.linspace(a + e, b - e, m + 1)] + [(b - 0.35 * e, 0.3, 0.8), (b, 1.0, 1.0)]
        elif S.art == 'pc' and fein > 0.55 or S.misch: rei = [(a, 0.4, -0.5), (b - e, 0, 0.1), (b, 1.0, 1.0)]
        else: rei = [(a, 0.0, -0.4), (b, 0.6, 0.7)]
        for y, f, h in rei: Z.append((y, k, s * (1 - f * e / gr), h, R))
    rows, hell = [], []
    for y, k, s, h, R in Z:
        t = (y - y0) / (H - y0); r = R * s * profil(t); q = np.stack([vx[k, 0] * gr + neig[0] * y + np.cos(th) * r * rx, np.full(len(th), y), vx[k, 1] * gr + neig[1] * y + np.sin(th) * r * rz], 1)
        if S.art == 'voll': kf = sum(np.exp(-((((th - kl[i] - 0.05 * np.sin(y * 9 / gr + i)) + np.pi) % TAU - np.pi) / 0.045) ** 2) * kt[k, i] for i in range(9)); o = norm(q - [vx[k, 0] * gr + neig[0] * y, y, vx[k, 1] * gr + neig[1] * y]); q = q + o * (rauschen(q, 2.6 / gr, seed + 2, 3) * rau * gr * 1.7 - kf * kluft * gr)[:, None]; h = h - 0.55 * kf
        q[-1] = q[0]; rows.append(q); hell.append(np.broadcast_to(h, len(th)))
    if deckel:
        L = rows[-1]; ce = L[:-1].mean(0)
        for q in je(voll=(0.86, 0.66, 0.42, 0.2, 0.0), pc=(0.62, 0.0), q=(0.0,)):
            r = ce + (L - ce) * q; r[:, 1] = H + kuppe * gr * (1 - q ** 2) + (rauschen(r, 3.0 / gr, seed + 5, 2) * 0.03 * gr * (q > 0) * (S.art == 'voll')); rows.append(r); hell.append(np.zeros(len(th)))
    P = np.stack(rows, 1).reshape(-1, 3); F = bau._gitter(len(th), len(rows)); ax_ = np.stack([neig[0] * P[:, 1], P[:, 1] * 0 + (H + y0) / 2, neig[1] * P[:, 1]], 1); return felsnetz(P, F, bahn or max(0.5, min(2.6, gr * 1.1)), seed, c, np.stack(hell, 1).reshape(-1), sand, aus=ax_[F].mean(1), fuss=fuss)


def zapfen(h, r, seed=1, haeng=False, c=FELSC, bahn=None, fuss=0.30, lappen=6, nr=56, ny=34, neig=(0, 0), e=0.85, sand=0.4, fein=1.0):
    """Tropfstein: gerippter Kegel mit Wülsten und Fließfalten, Fuß im Ursprung, Spitze nach oben oder (haeng) nach unten."""
    g = rng(seed); ph = g.uniform(0, TAU, 6); nr = max(4, int(je(voll=nr * fein, pc=10 * fein, q=6, pcf=5, qf=4))); ny = max(2, int(je(voll=ny * fein, pc=8 if fein > 0.6 else 5, q=4 if fein > 0.6 else 3, pcf=3, qf=2))); th = np.linspace(0, TAU, nr + 1); t = np.linspace(0, 1, ny + 1) ** 1.15; T, W = np.meshgrid(t, th)
    f = (1 - T) ** e * 0.96 + 0.012 * (T < 1) + fuss * np.exp(-T / 0.07); fx = 1 + 0.12 * np.cos(lappen * W + ph[0] + 1.6 * T) * (1 - T) ** 0.4 * (S.art in ('voll', 'pc')) + 0.045 * np.sin(T * h / r * 5.5 + ph[1] + 0.8 * np.sin(W * 2 + ph[2])) + 0.05 * np.cos(2 * W + ph[3])
    if S.art == 'voll': fx = fx + 0.035 * np.cos((2 * lappen + 3) * W + ph[4] - 2 * T) + 0.018 * np.sin(T * h / r * 23 + 1.2 * np.sin(3 * W))
    R = r * f * fx; y = T * h; P = np.stack([np.cos(W) * R + neig[0] * y + 0.05 * r * np.sin(T * 7 + ph[5]) * T, y * (-1 if haeng else 1), np.sin(W) * R + neig[1] * y + 0.05 * r * np.sin(T * 6 + ph[2]) * T], -1); P[-1] = P[0]; P = P.reshape(-1, 3); hell = (0.9 * (fx - 1) * 4).reshape(-1); F = bau._gitter(nr + 1, ny + 1); m = P[F].mean(1); return felsnetz(P, F, bahn or max(0.5, r * 2.2), seed, c, np.clip(hell, -0.8, 0.8), sand, 60, aus=np.stack([neig[0] * np.abs(m[:, 1]), m[:, 1], neig[1] * np.abs(m[:, 1])], 1), dunkel=0.72 if not haeng else 0.9, fuss=0.3)


def spitzkristall(r, h, seed=1, farben=BERN, mat='sonne', n=6):
    """Kristallsäule mit unregelmäßigen Flächen und schräger Spitze, Fuß im Ursprung."""
    g = rng(seed); w = (np.arange(n) + g.uniform(-0.16, 0.16, n)) * TAU / n; k = g.uniform(0.86, 1.08, n); y1 = h * g.uniform(0.60, 0.74); ys = [(0, 0.80), (y1, 1.0)] if S.art != 'voll' else [(0, 0.80), (h * 0.12, 0.96), (y1 - 0.05 * h, 1.0), (y1, 0.97), (y1 + (h - y1) * 0.45, 0.60)]; sp = A(g.uniform(-0.2, 0.2) * r, h, g.uniform(-0.2, 0.2) * r); R = [np.stack([np.cos(w) * k * r * f, np.full(n, y) + (g.uniform(-0.05, 0.05, n) * h if y > 0.5 * h and y < h * 0.8 else 0), np.sin(w) * k * r * f], 1) for y, f in ys]; T = []
    for a, b in zip(R[:-1], R[1:]):
        for i in range(n): j = (i + 1) % n; T += [(a[i], b[i], b[j]), (a[i], b[j], a[j])]
    T += [(R[-1][i], sp, R[-1][(i + 1) % n]) for i in range(n)]; P = np.array(T).reshape(-1, 3); fn = np.cross(P[1::3] - P[0::3], P[2::3] - P[0::3]); fn = norm(fn); F = np.arange(len(P)).reshape(-1, 3)
    if (fn * (P[0::3] - [0, h * 0.4, 0])).sum() < 0: F = F[:, ::-1]; fn = -fn
    hl = np.repeat(0.74 + 0.34 * np.clip(fn @ norm(A(0.35, 0.6, 0.6)), -0.3, 1) + g.uniform(-0.08, 0.08, len(fn)), 3); m = M(P, np.repeat(fn, 3, 0), uv('weiss', P[:, 0], P[:, 1]), np.clip(rampe(list(farben), P[:, 1] / h) * hl[:, None], 0, 1), None, F); return m.stoff(mat)
def druse(L, seed=1, farben=BERN, mat='sonne'):
    """Kristallgruppe: L = [(Ort, Richtung, Halbmesser, Höhe)]."""
    out = M()
    for i, (p, d, r, h) in enumerate(L): out = out + spitzkristall(r, h, seed + i, farben, mat).mat(achsen(d, 0.7 * i)[0]).t(*p)
    return out
def gruppe_kr(n, R, rk, hk, seed=1, neig=0.7, mitte=1.0):
    g = rng(seed); L = []
    for i in range(n): w = i * 2.4 + g.uniform(-0.3, 0.3); q = R * np.sqrt((i + 0.2) / n) if i else 0.0; f = mitte if i == 0 else g.uniform(0.45, 0.85); L.append(((np.cos(w) * q, -0.03, np.sin(w) * q), (np.cos(w) * neig * q / max(R, 1e-6), 1, np.sin(w) * neig * q / max(R, 1e-6)), rk * f ** 0.6, hk * f))
    return L


def an_mass(a, lo, hi, fest=True):
    """Gewachsene Form auf den Umriss des alten Bausteins bringen (je Halbachse, Ursprung bleibt)."""
    N = [a.fest] + [w['m'] for w in a.wiegt] + [w['m'] for w in a.tuecher] + [p['m'] for p in a.teile if p['mo'] is None or p['mo'].kind in ('starr', 'flackern')]; N = [m for m in N if len(m.P)]; Q = np.concatenate([m.P[np.unique(m.F)] for m in N]); l, h = Q.min(0), Q.max(0); lo, hi = A(*lo), A(*hi); kl = np.clip(lo / np.where(np.abs(l) < 1e-3, -1e-3, l), 0.75, 1.3); kh = np.clip(hi / np.where(np.abs(h) < 1e-3, 1e-3, h), 0.75, 1.3); kl = np.where(np.abs(lo) < 0.12, 1.0, kl); f = lambda P: np.where(P < 0, P * kl, P * kh)
    for m in [a.fest] + [w['m'] for w in a.wiegt] + [p['m'] for p in a.teile] + [w['m'] for w in a.tuecher]:
        if len(m.P): m.P = f(m.P)
    for p in a.teile + a.wiegt: p['pivot'] = f(p['pivot'])
    a.holz = [f(np.asarray(p)) for p in a.holz]


def zier_(l, h, d, c=GOLD, stoff=None):
    """Zierleiste; unterhalb der vollen Fassung ein Stab ohne Fasen (12 statt 94 Dreiecke)."""
    return zier(l, h, d, c, stoff) if S.art == 'voll' else block(l, h, d, 3, c, 0.0, 0, stoff or lack(c)[0], ohne='-z', g=lack(c)[1], rau=0, fein=0.3, bahn=max(h, 0.03) * 1.01)
def sandkorn(r=0.03, c=SANDH): return kristall(r, r * 2.4, je(voll=6, pc=4, q=3), 'atlas', c)
def koerner(n, streu, r, c=SANDH, seed=1): g = rng(seed); return viele(sandkorn(r, c), g.uniform(-1, 1, (n, 3)) * np.asarray(streu, float), achsen(g.normal(0, 1, (n, 3))), g.uniform(0.6, 1.3, n))
def wackerstein(s, seed=1, c=FELSC, flach=0.7, lagen=3, ecken=7, dbahn=1.0, **k): return felsstock(s * flach * 2, s, s * rng(seed).uniform(0.75, 1.0), seed, je(voll=lagen, pc=min(2, lagen)), ecken if S.art == 'voll' else ecken - 1, lambda t: (0.80 + 0.2 * np.sin(np.pi * min(1, t * 1.25 + 0.12))) if t < 0.8 else 0.93 - 0.9 * (t - 0.8), 0.07, 0.03, y0=-0.25 * s, bahn=max(0.45, s * 1.6) * dbahn, c=c, nth=36, kuppe=0.10, fein=0.5, **k)


# ------------------------------------------------------------------ Palmen
def palmstamm(P, r0=0.27, r1=0.16, seed=1):
    """Palmstamm mit Ringen abgefallener Wedel, verdicktem Fuß und Wurzelkranz."""
    C_ = spline(np.asarray(P, float), 8 / max(0.3, S.q)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C_, axis=0), axis=1))]; L = s[-1]; n = max(1, int(L / je(voll=0.17, pc=0.42, q=1.2, pcf=2.6, qf=4.5))); nt = je(voll=24, pc=8, q=6, pcf=4, qf=4); rep = 3 if nt in (24, 6) else 2; th = np.linspace(0, TAU, nt + 1); rows, U, H = [], [], []; g = rng(seed)
    for i in range(n):
        for q, f, h in (((0, 0.95, 0.60), (0.55, 1.03, 0.95), (0.93, 1.13, 1.14), (1.0, 1.08, 1.22)) if S.art == 'voll' else ((0, 0.94, 0.70), (0.97, 1.12, 1.15)) if nah() else ((0, 1.0, 0.8), (1, 1.06, 1.05))):
            z = (i + q) * L / n; t = z / L; p = np.array([np.interp(z, s, C_[:, k]) for k in range(3)]); r = (r0 + (r1 - r0) * t ** 0.8) * f * (1 + 0.55 * np.exp(-z / 0.30)) * (1 + 0.10 * np.exp(-((t - 0.97) / 0.05) ** 2)); rr = r * (1 + (0.030 * np.cos(9 * th + i * 2.4) * (f > 1) + 0.03 * np.sin(2 * th + i)) * (S.art == 'voll')); y = p[1] + 0.02 * np.cos(9 * th + i * 2.4) * (f > 1.05) * (S.art == 'voll'); rows.append(np.stack([p[0] + np.cos(th) * rr, np.broadcast_to(y, len(th)), p[2] + np.sin(th) * rr], 1)); U.append(z); H.append(h * g.uniform(0.94, 1.06))
    P_ = np.stack(rows, 1); k = P_.shape[1]; F = bau._gitter(nt + 1, k); p = P_.reshape(-1, 3); N = normalen(p, F); ach = np.stack([np.interp(p[:, 1], C_[:, 1], C_[:, j]) for j in range(3)], 1)
    if (N * (p - ach)).sum() < 0: F = F[:, ::-1]; N = -N
    u = np.broadcast_to(np.array(U)[None], (nt + 1, k)); v = np.broadcast_to((th / TAU * rep * 2 * STREIFEN['rinde'][3])[:, None], (nt + 1, k)); m = M(p, N, uv('rinde', u.reshape(-1), v.reshape(-1), 0.0), np.repeat(np.broadcast_to(np.array(H)[None], (nt + 1, k)).reshape(-1, 1), 3, 1), None, F); m.C = m.C * lin('#cfa070') * (0.72 + 0.28 * np.clip(p[:, 1:2] / 0.9, 0, 1)); m.C = np.clip(m.C, 0, 1)
    if S.art == 'voll':   # Stümpfe abgeschnittener Wedel unter der Krone, Wurzeln am Fuß
        z = np.linspace(L * 0.70, L * 0.985, 46); w = np.arange(46) * 2.399963; q = np.stack([np.interp(z, s, C_[:, j]) for j in range(3)], 1); D = np.stack([np.cos(w), np.full(46, 1.5), np.sin(w)], 1); st = block(0.085, 0.24, 0.035, 3, '#b88a58', 0.010, 1, 'eiche', ohne='-y', bahn=0.1).t(0, 0.09, 0); X = achsen(D); m = m + viele(st, q + np.stack([np.cos(w), 0 * w, np.sin(w)], 1) * r1 * 0.92, X, g.uniform(0.8, 1.25, 46), np.repeat(g.uniform(0.7, 1.15, (46, 1)), 3, 1))
        for i in range(16): w = i * TAU / 16 + g.uniform(-0.1, 0.1); l = g.uniform(0.18, 0.42); m = m + rohr([(np.cos(w) * r0 * 1.2, 0.14, np.sin(w) * r0 * 1.2), (np.cos(w) * (r0 + l * 0.6), 0.05, np.sin(w) * (r0 + l * 0.6)), (np.cos(w + 0.1) * (r0 + l), -0.05, np.sin(w + 0.1) * (r0 + l))], lambda t: 0.030 - 0.020 * t, 6, 'rinde', '#a87c50', zu=False)
    return m


def wedelfern(L_, seed=1, farben=PALM, mat='laub'):
    """Wedel für die Ferne: Mittelrippe, zu beiden Seiten spitze, hängende Fiederlappen. Der Umriss bleibt gefiedert, die Krone dicht."""
    g = rng(seed); z = je(pcf=7, qf=5); P, C, N, U, F = [], [], [], [], []; e = 0
    for p, az, heb, l, hg, fv in L_:
        T_ = np.linspace(0, 1, 17); phi = np.radians(heb) - hg * T_ ** 1.25; d = np.stack([np.cos(az) * np.cos(phi), np.sin(phi), np.sin(az) * np.cos(phi)], 1); X = np.vstack([[0, 0, 0], np.cumsum((d[1:] + d[:-1]) / 2, 0) * l / 16]) + p; bei_ = lambda t: np.stack([np.interp(t, T_, X[:, j]) for j in range(3)], 1); se = A(-np.sin(az), 0, np.cos(az)); t = np.linspace(0.04, 1, z + 1); a0, a1 = t[:-1], t[1:]; w = (l * 0.235 * np.sin(np.clip(0.20 + 0.74 * (a0 + a1) / 2, 0, 1) * np.pi) ** 0.7)[:, None]
        for sg in (-1, 1):
            sp = bei_(np.minimum(1, a1 + 0.35 * (a1 - a0))) + se * sg * w * g.uniform(0.9, 1.1, (z, 1)) - A(0, 1, 0) * w * g.uniform(0.45, 0.70, (z, 1)); P.append(np.stack([bei_(a0), bei_(np.minimum(1, a1 + 0.25 * (a1 - a0))), sp], 1).reshape(-1, 3)); N.append(np.repeat(norm(A(0, 1, 0) + se * sg * 0.55)[None], 3 * z, 0)); q = 0.12 + fv + 0.46 * (a0 + a1) / 2 + g.uniform(-0.07, 0.07, z) + 0.05 * sg
            C.append((rampe(farben, np.stack([q - 0.06, q - 0.02, q + 0.16], 1).reshape(-1)))); U.append(streif('blatt', (np.repeat(g.integers(0, 8, z), 3) + np.tile([0.05, 0.10, 0.95], z)) / 8, np.tile([0.2, 0.8, 0.5], z))); F.append(np.arange(3 * z).reshape(-1, 3) + e); e += 3 * z
    return M(np.vstack(P), np.vstack(N), np.vstack(U), np.clip(np.vstack(C), 0, 1), None, np.vstack(F)).stoff(mat)


def wedelnetz(L_, seed=1, farben=PALM, mat='laub', dichte=30, feinheit=1, pcd=12):
    """Palmwedel als ein Netz. L_ = [(Fuß, Azimut, Hebung in Grad, Länge, Durchhang, Farbversatz)]."""
    if fern(): return wedelfern(L_, seed, farben, mat)
    g = rng(seed); n = je(voll=dichte, pc=pcd, q=7, pcf=4, qf=3); br = je(voll=1.45 / dichte, pc=1.2 / pcd, q=0.155, pcf=0.26, qf=0.34); out = M(); B = [[], [], [], [], [], []]
    for p, az, heb, l, hg, fv in L_:
        k = 17; t = np.linspace(0, 1, k); phi = np.radians(heb) - hg * t ** 1.25; d = np.stack([np.cos(az) * np.cos(phi), np.sin(phi), np.sin(az) * np.cos(phi)], 1); X = np.vstack([[0, 0, 0], np.cumsum((d[1:] + d[:-1]) / 2, 0) * l / (k - 1)]) + p; se = A(-np.sin(az), 0, np.cos(az)); dr = g.uniform(-0.35, 0.35); tj = np.linspace(0.13, 0.985, n) ** 0.95; Q = np.stack([np.interp(tj, t, X[:, j]) for j in range(3)], 1); T = norm(np.stack([np.interp(tj, t, d[:, j]) for j in range(3)], 1)); O = norm(np.cross(se, T)); O = O * np.sign(O[:, 1:2] + 1e-6); s_ = norm(se + O * dr * 0.4)
        lf = l * 0.255 * np.sin(np.clip(0.16 + 0.80 * tj, 0, 1) * np.pi) ** 0.75
        for sg in (-1, 1):
            f = lf * g.uniform(0.86, 1.1, n); D = norm(T * (0.42 + 0.55 * tj[:, None]) + s_ * sg * 0.95 - A(0, 1, 0) * (0.20 + 0.25 * g.uniform(0, 1, (n, 1)))); B[0].append(Q); B[1].append(D); B[2].append(norm(O - s_ * sg * 0.35)); B[3].append(f); B[4].append(np.full(n, br * l / 2.7) * np.clip(f / f.max(), 0.45, 1)); B[5].append(rampe(farben, 0.22 + fv + 0.44 * tj + 0.18 * np.clip(np.sin(np.radians(heb)), -0.4, 1) + g.normal(0, 0.05, n)))
        if S.art in ('voll', 'pc'): R = rohr(X[::je(voll=1, pc=4)], lambda t: 0.034 * (1 - t) ** 0.8 + 0.004, je(voll=6, pc=5), 'halm', None, zu=False); R.C = rampe(['#8a8a38', '#c8c860'], np.linalg.norm(R.P - p, axis=1) / l) if farben is PALM else rampe(DUERR[1:3], np.linalg.norm(R.P - p, axis=1) / l); out = out + R.stoff(mat)
        else: i = [0, 5, 10, 16] if nah() else [0, 8, 16]; q = X[i]; b = (0.045 * (1 - np.linspace(0, 1, len(i))) + 0.012)[:, None] * se; Pn = np.concatenate([q - b, q + b]); z = len(i); r_ = np.arange(z - 1); Fn = np.concatenate([np.stack([r_, r_ + 1, r_ + z], 1), np.stack([r_ + 1, r_ + z + 1, r_ + z], 1)]); mm = M(Pn, np.tile([0, 1.0, 0], (2 * z, 1)), streif('halm', np.tile(np.linspace(0, 0.1, z), 2), np.repeat([0.2, 0.8], z)), np.tile(lin('#9a9c40') if farben is PALM else lin(DUERR[2]), (2 * z, 1)), None, Fn); out = out + mm.stoff(mat)
    B = [np.concatenate(b) for b in B]; return out + blaetter(*B, 'lanze', je(voll=feinheit, pc=1, q=0, pcf=0, qf=0), 'blatt', mat, 0.50, g, falz=0.24, haeng=0.30, verl=(0.74, 1.18))


def datteln(p, az, l, n, seed, farben=('#d8640c', '#ffb43c')):
    """Fruchtstand: gebogene Stiele, viele Datteln, hängt aus der Krone."""
    g = rng(seed); d = A(np.cos(az), 0, np.sin(az)); e = p + d * l * 0.62 - A(0, l * 0.42, 0); m = M()
    if fern() or S.art == 'q': q = kugel(1.0, je(q=6, pcf=5, qf=4) / S.q, 'bluete', farben[0]).s_(0.13, 0.24, 0.13).t(*e); q.C = q.C * (0.8 + 0.5 * np.clip(q.N[:, 1:2], 0, 1)); return q.stoff('laub')
    for i in range(je(voll=9, pc=2)): z = e + g.uniform(-0.11, 0.11, 3) - A(0, 0.16, 0); m = m + rohr(spline([p, p + d * l * 0.40 + A(0, 0.05, 0), e * 0.6 + z * 0.4 + A(0, 0.05, 0), z], 3), 0.010, 5, 'halm', '#e09a30', zu=False)
    P = e + g.normal(0, 1, (n, 3)) * [0.062, 0.115, 0.062] - A(0, 0.05, 0); C = np.repeat(rampe(['#a83c0c', farben[0], farben[1]], g.uniform(0, 1, n))[:, None], 1, 1)[:, 0]; k = kugel(1.0, je(voll=8, pc=5) / S.q, 'weiss').s_(0.030, 0.048, 0.030) if S.art == 'voll' else kugel(1.0, 5 / S.q, 'weiss').s_(0.045, 0.07, 0.045); return (m + viele(k, P, achsen(g.normal(0, 0.5, (n, 3)) + [0, 1, 0]), g.uniform(0.8, 1.15, n), C)).stoff('laub')


def palme(a, P, seed=1, R=2.75, n=15, r0=0.27, r1=0.16, frucht=3, hub=1.0, dichte=36, pcd=12, hain=False):
    g = rng(seed); a += palmstamm(P, r0, r1, seed); top = A(*P[-1]); nn = je(voll=n, pc=max(8, int(n * (0.62 if hain else 0.75))), q=max(6, int(n * 0.55)), pcf=8 if hain else 11, qf=7 if hain else 9); L = [[], [], []]
    for i in range(nn): f = i / nn; heb = 72 - 78 * f ** 0.85 + g.uniform(-6, 6); az = i * 2.399963 + g.uniform(-0.15, 0.15); L[i % 3].append((top + A(np.cos(az) * r1 * 0.5, 0.02 + 0.10 * (1 - f), np.sin(az) * r1 * 0.5), az, heb, R * g.uniform(0.98, 1.16), (1.15 + 0.55 * (1 - f) + g.uniform(-0.1, 0.1)) * hub, 0.10 * (1 - f)))
    M3 = [wedelnetz(q, seed + 5 + i, dichte=dichte, pcd=pcd) for i, q in enumerate(L) if q]
    if S.art in ('voll', 'pc'): d = je(voll=7, pc=3); M3[0] = M3[0] + wedelnetz([(top - A(0, 0.10, 0), i * TAU / d + 0.3, -28 - g.uniform(0, 14), R * 0.62, 0.95, 0.0) for i in range(d)], seed + 9, DUERR, pcd=6 if hain else 10)
    k = kugel(1.0, je(voll=16, pc=7, q=5, pcf=4, qf=4) / S.q, 'rinde', '#8a6438').s_(r1 * 1.5, r1 * 2.0, r1 * 1.5).t(*(top - A(0, 0.03, 0))); a += k
    for i in range((max(1, frucht - 1) if hain and S.art != 'voll' else frucht) if nah() else 1): M3[i % len(M3)] = M3[i % len(M3)] + datteln(top + A(0, 0.02, 0), 0.6 + i * TAU / max(1, frucht), 0.62, je(voll=30, pc=6 if hain else 8), seed + 20 + i)
    for i, m in enumerate(M3): a.wiege(m, tuple(top), 1.7, 2 + i % 3, (np.cos(i * 2.1), 0, np.sin(i * 2.1)), ph=(0.31 * i + 0.17 * seed) % 1)


@modell('PalmeGross', 'Dattelpalme', G, 'SG_PalmeGross', stufen=2, ao=0.9, note='Gefiederte Wedel wiegen sich, trockene Wedel hängen, Fruchtstände mit Datteln')
def palme_gross(a): palme(a, [(0, -0.05, 0), (0.10, 1.4, 0.02), (0.30, 3.2, -0.02), (0.68, 5.2, -0.08), (1.10, 6.7, -0.14), (1.36, 7.55, -0.18)], 1, 2.75, 19); an_mass(a, (-1.20, -0.05, -2.84), (3.99, 8.64, 2.48)); wurzelsand(a, 0.55, 4)


def wurzelsand(a, r, seed): a += wehenkreis(r * 0.6, r * 0.9, 0.10, seed) if nah() else M()


@modell('PalmeKlein', 'Junge Palme', G, 'SG_PalmeKlein', stufen=2, ao=0.8, note='Kurzer, gebogener Stamm, volle Krone, wiegt sich')
def palme_klein(a): palme(a, [(0, -0.07, 0), (0.12, 0.8, 0.02), (0.42, 1.9, -0.03), (0.88, 3.0, -0.10), (1.36, 4.05, -0.18)], 2, 2.72, 17, 0.29, 0.17, 2, 1.05); an_mass(a, (-1.20, -0.07, -2.84), (3.99, 5.08, 2.48)); wurzelsand(a, 0.55, 5)


@modell('Palmengruppe', 'Palmenhain', G, 'SG_Palmengruppe', stufen=2, ao=0.9, note='Drei Palmen mit Agaven und Gras am Fuß, Wedel wiegen sich')
def palmengruppe(a):
    palme(a, [(0, -0.06, 0), (0.10, 1.4, 0.05), (0.26, 3.2, 0.05), (0.55, 5.0, -0.05), (0.90, 6.45, -0.20)], 3, 2.60, 15, 0.25, 0.15, dichte=26, pcd=8, hain=True); palme(a, [(1.35, -0.06, 0.75), (1.50, 1.0, 0.90), (1.80, 2.5, 1.15), (2.15, 3.9, 1.35), (2.45, 4.85, 1.50)], 4, 2.45, 14, 0.24, 0.15, 2, dichte=26, pcd=8, hain=True); palme(a, [(-0.55, -0.06, -0.85), (-0.52, 0.9, -1.00), (-0.40, 2.1, -1.20), (-0.15, 3.3, -1.40)], 5, 2.20, 13, 0.22, 0.14, 2, dichte=26, pcd=8, hain=True); an_mass(a, (-2.50, -0.06, -3.57), (4.99, 7.47, 4.18))
    a += wehe(2.1, 1.7, 0.16, 21, nu=je(voll=44, pc=10, q=6), nv=je(voll=26, pc=6, q=4)).t(0.35, -0.03, 0) if nah() else M()
    for i, (x, z, s) in enumerate(((0.75, -0.65, 0.85), (-0.75, 0.55, 0.95), (1.05, 1.55, 0.75), (-0.05, 1.05, 0.7))[:je(voll=4, pc=3, q=2, pcf=0, qf=0)]): a.wiege(agave(s, 40 + i, je(voll=0.6, pc=0.34, q=0.6)).t(x, 0.06, z), (x, 0, z), 1.2, 3, ph=0.2 * i)
    if nah(): gras(a, [(0.35, 0.05, 0.42), (-0.32, 0.05, -0.32), (1.75, 0.03, 0.35), (-0.95, 0.03, -1.05), (1.2, 0.04, 0.15)][:je(voll=5, pc=2, q=2)], 0.55, 60, je(voll=16, pc=12, q=16), br=je(voll=0.018, pc=0.022, q=0.018))


def gras(a, P, h=0.4, seed=1, n=16, farben=SCHILF, br=0.018):
    """Büschel trockener Halme."""
    g = rng(seed); z = je(voll=n, pc=max(4, n // 3), q=3, pcf=2)
    for k, p in enumerate(P): w = np.arange(z) * 2.4 + k; a.wiege(halme(np.stack([np.cos(w) * 0.04, 0 * w, np.sin(w) * 0.04], 1) + p, np.stack([np.cos(w), 0 * w, np.sin(w)], 1), h * g.uniform(0.6, 1.1, z), br * je(voll=1, pc=1.6, q=2.4), farben, 0.6, seed=seed + k, mat='gras'), tuple(p), 2.4, 2 + k % 3, ph=0.17 * k % 1)


# ------------------------------------------------------------------ Agave, Papyrus, Lotus
def agave(s=1.0, seed=1, menge=1.0, blueten=0):
    """Rosette fleischiger, gezähnter Blätter; dazu Blütenstiele mit roten Glocken."""
    g = rng(seed); n = max(5, int(round(je(voll=24, pc=19, q=13, pcf=13, qf=10) * menge ** 0.5))); nt = je(voll=9, pc=5, q=3, pcf=2, qf=2); f = (np.arange(n) + 0.3) / n; az = np.arange(n) * 2.399963 + g.uniform(-0.15, 0.15, n); heb = np.radians(82 - 62 * f + g.uniform(-5, 5, n)); l = s * (0.62 + 0.24 * np.sin(np.pi * np.clip(f * 0.9 + 0.2, 0, 1))) * g.uniform(0.85, 1.12, n); b = s * 0.075 * (24 / n) ** 0.42 * (0.8 + 0.4 * f); t = np.linspace(0, 1, nt + 1)
    ph = heb[:, None] - 0.62 * t[None] ** 1.5 * (0.5 + f[:, None]); ra, y = np.cumsum(np.cos(ph), 1), np.cumsum(np.sin(ph), 1); ra, y = (ra - ra[:, :1]) / nt * l[:, None] + 0.035 * s, (y - y[:, :1]) / nt * l[:, None]; d = np.stack([np.cos(az), 0 * az, np.sin(az)], 1)[:, None]; se = np.stack([-np.sin(az), 0 * az, np.cos(az)], 1)[:, None]; X = d * ra[..., None] + A(0, 1, 0) * y[..., None]; O = -d * np.sin(ph)[..., None] + A(0, 1, 0) * np.cos(ph)[..., None]
    w = b[:, None] * np.interp(t, [0, 0.12, 0.45, 0.8, 1], [0.70, 0.62, 1.0, 0.62, 0.02])[None]; W = w[..., None]
    if S.art in ('voll', 'pc'): Q = np.stack([X - se * W + O * W * 0.42, X - O * W * 0.05, X + se * W + O * W * 0.42, X - O * W * 0.48], 2); k = 4; paar = ((0, 1), (1, 2), (2, 3), (3, 0))
    elif nah(): Q = np.stack([X - se * W + O * W * 0.42, X - O * W * 0.10, X + se * W + O * W * 0.42], 2); k = 3; paar = ((0, 1), (1, 2))
    else: Q = np.stack([X - se * W * 1.25 + O * W * 0.3, X + se * W * 1.25 + O * W * 0.3], 2); k = 2; paar = ((0, 1),)
    i = np.arange(n * (nt + 1) * k).reshape(n, nt + 1, k); F = []
    for j in range(nt):
        for p, q in paar: F += [np.stack([i[:, j, p], i[:, j, q], i[:, j + 1, q]], 1)] + ([np.stack([i[:, j, p], i[:, j + 1, q], i[:, j + 1, p]], 1)] if True else [])
    F = np.concatenate(F); P = Q.reshape(-1, 3); T = np.broadcast_to(t[None, :, None], Q.shape[:3]); hell = np.broadcast_to(np.array({4: [1.12, 0.86, 1.12, 0.72], 3: [1.12, 0.80, 1.12], 2: [1.0, 1.0]}[k])[None, None], Q.shape[:3]); N = normalen(P, F, None); on = np.repeat(O[:, :, None], k, 2).reshape(-1, 3)
    if k < 4: N = np.where((N * on).sum(1, keepdims=True) < 0, -N, N); N = norm(N + on * 0.6)
    C = rampe(AGAVE, 0.10 + 0.66 * T.reshape(-1) + np.repeat(g.normal(0, 0.07, n), (nt + 1) * k)) * hell.reshape(-1, 1); U = streif('blatt', (np.repeat(g.integers(0, 8, n), (nt + 1) * k) + 0.02 + 0.95 * T.reshape(-1)) / 8, np.broadcast_to(np.array({4: [0.05, 0.5, 0.95, 0.4], 3: [0.05, 0.5, 0.95], 2: [0.05, 0.95]}[k])[None, None], Q.shape[:3]).reshape(-1)); m = M(P, N, U, np.clip(C, 0, 1), None, F).stoff('laub')
    if S.art == 'voll':   # Randdornen
        zP, zD = [], []
        for j in np.linspace(0.12, 0.92, 9):
            for sg in (0, 2): q = np.stack([[np.interp(j, t, Q[a_, :, sg, c_]) for c_ in range(3)] for a_ in range(n)]); zP.append(q); zD.append((se[:, 0] * (1 if sg else -1)) + d[:, 0] * 0.5 + A(0, 0.4, 0))
        m = m + viele(dreh([(0, 0), (0.0055 * s, 0), (0, 0.028 * s)], 4, 'weiss', '#c86a30', laengs=False), np.concatenate(zP), achsen(np.concatenate(zD))).stoff('laub')
    for j in range(blueten if S.art != 'qf' else min(2, blueten)):
        w = j * 2.4 + 0.7; h = s * g.uniform(0.80, 0.98); q = A(np.cos(w), 0, np.sin(w)); e = q * s * (0.20 + 0.10 * j) + A(0, h, 0)
        if fern():   # Stiel als ein Dreieck, daran ein paar rote Glocken
            k_ = A(-q[2], 0, q[0]) * 0.014 * s; f_ = q * 0.03 * s; zb = je(pcf=6, qf=4); y = np.linspace(0.66, 1.0, zb); v = np.arange(zb) * 2.4; D = norm(np.stack([np.cos(v), 0.35 + 0 * v, np.sin(v)], 1)); X_ = f_ + (e - f_) * y[:, None]
            m = m + M(np.array([f_ - k_, f_ + k_, e]), np.tile(norm(q + A(0, 0.6, 0)), (3, 1)), streif('halm', np.array([0, 0, 0.1]), np.array([0.1, 0.9, 0.5])), np.array([lin('#7a7a30')] * 2 + [lin('#d08a50')]), None, np.array([[0, 1, 2]])).stoff('laub') + blaetter(X_ - D * 0.02 * s, D, norm(np.cross(D, [0.3, 1.0, 0.2])), np.full(zb, 0.145 * s), np.full(zb, 0.100 * s), rampe(['#d8281c', '#ff6a48'], np.linspace(0.1, 0.9, zb)), 'oval', 0, 'bluete', 'laub', 0.4, g); continue
        if nah(): m = m + stiel([q * 0.03 * s, q * 0.10 * s + A(0, h * 0.5, 0), e], 0.012 * s, 0.006 * s, ('#7a7a30', '#d08a50'), 6 if S.art == 'voll' else 3, 3, 'laub')
        z = je(voll=15, pc=9, q=6, pcf=1, qf=1); y = np.linspace(0.66, 1.0, z) if z > 1 else np.array([1.0]); X_ = np.stack([np.interp(y, [0, 0.5, 1], [0, 0.10 * s, np.linalg.norm(e[[0, 2]])]) * q[k_] if k_ != 1 else y * h for k_ in range(3)], 1); v = np.arange(z) * 2.4; D = np.stack([np.cos(v), 0.7 + 0 * v, np.sin(v)], 1); D[-1] = [0, 1, 0]
        bl = dreh([(0, 0), (0.016, 0.018), (0.020, 0.050), (0.026, 0.066), (0, 0.055)] if S.art == 'voll' else [(0, 0), (0.020, 0.024), (0.034, 0.066), (0, 0.044)] if S.art == 'pc' else [(0, 0), (0.034, 0.060), (0, 0.040)], je(voll=7, pc=5, q=5, pcf=3, qf=3) / S.q, 'bluete', '#ff4a34', hart=60, laengs=False).s_(s * je(voll=1, pc=1.20, q=1.35, pcf=2.3, qf=2.3)); m = m + viele(bl, X_, achsen(D), np.linspace(1.15, 0.75, z), rampe(['#ffffff', '#ffc890'], np.linspace(0, 0.8, z))).stoff('laub')
    return m


@modell('Wuestenbusch', 'Wüstenagave', G, 'SG_Wuestenbusch', stufen=2, ao=0.35, note='Gezähnte Blattrosette mit roten Blütenglocken, wiegt sich')
def wuestenbusch(a):
    a.wiege(agave(0.92, 9, 1.0, 3), (0, 0, 0), 1.6, 3); a.wiege(agave(0.46, 10, 0.5).t(0.24, -0.005, 0.26), (0.24, 0, 0.26), 2.2, 4, ph=0.3) if nah() else None; an_mass(a, (-0.50, -0.015, -0.52), (0.55, 0.907, 0.52))
    if S.art in ('voll', 'pc'): a += wehenkreis(0.12, 0.26, 0.05, 11) if S.art == 'voll' else M()


@modell('Papyrus', 'Papyrusstaude', G, 'SG_Papyrus', stufen=2, ao=0.4, note='Dreikantige Halme mit fein gestrahlten Dolden, schwankt')
def papyrus(a): papyrus_(a, (0, 0, 0), 8); an_mass(a, (-0.425, 0, -0.45), (0.46, 2.237, 0.45))
def papyrus_(a, o, seed=1, n=13, h0=1.35, h1=2.15, R=0.24, stufe=1.0, dolde=0.20, strahlen=64):
    g = rng(seed); n = max(4, int(n * je(voll=1, pc=0.85, q=0.70, pcf=0.62, qf=0.5) * stufe)); ns = je(voll=strahlen, pc=46 if strahlen > 50 else 28, q=21 if strahlen > 50 else 15, pcf=11, qf=8); L = [M(), M(), M()]
    for i in range(n):
        w = i * 2.399963; q = R * 0.5 * np.sqrt(i / n); d = A(np.cos(w), 0, np.sin(w)); f = A(*o) + d * q; h = h0 + (h1 - h0) * g.uniform(0, 1) if i else h1; e = f + d * R * (0.35 + 0.75 * i / n) + A(0, h, 0); mi = (f + e) / 2 + d * -0.03 + A(0, 0.05, 0); b = je(voll=0.017, pc=0.020, q=0.026, pcf=0.04, qf=0.05)
        if nah(): m = rohr(spline([f, mi, e], je(voll=4, pc=2, q=1)), lambda t: b * (1.15 - 0.5 * t), 3 if S.art != 'voll' else 6, 'halm', None, zu=False) if S.art != 'q' else rohr([f, mi, e], lambda t: b * (1.15 - 0.4 * t), quer=np.array([(1, 0), (-0.5, 0.87), (-0.5, -0.87)]), stoff='halm', zu=False)
        else: s = A(-np.sin(w), 0, np.cos(w)) * b; m = M(np.array([f - s, f + s, e]), np.tile(norm(d + A(0, 0.4, 0)), (3, 1)), streif('halm', np.array([0, 0, 0.1]), np.array([0.1, 0.9, 0.5])), None, None, np.array([[0, 1, 2]]))
        if nah():   # Fasern laufen einmal glatt über den ganzen Halm: ohne Absätze (sonst sieht er aus wie Bambus)
            hy = np.array([f[1], mi[1], e[1]]); ac = np.stack([np.interp(m.P[:, 1], hy, [f[c], mi[c], e[c]]) for c in (0, 2)], 1); qv = (m.P[:, [0, 2]] - ac) / b; m.U = streif('halm', (i % 8 + 0.04 + 0.92 * np.clip((m.P[:, 1] - f[1]) / h, 0, 1)) / 8, 0.5 + 0.40 * np.clip(qv[:, 0] * 0.8 + qv[:, 1] * 0.6, -1, 1))
        m.C = rampe(SCHILF, 0.16 + 0.55 * (m.P[:, 1] - o[1]) / h1); m = m.stoff('gras')
        v = np.arange(ns) * 2.399963 + i; yy = 1 - (np.arange(ns) + 0.5) / ns * 1.15; r_ = np.sqrt(np.maximum(0, 1 - yy ** 2)); D = np.stack([np.cos(v) * r_, yy, np.sin(v) * r_], 1); la = dolde * g.uniform(0.85, 1.15, ns) * g.uniform(0.85, 1.2)
        m = m + blaetter(np.repeat(e[None], ns, 0), D, norm(np.cross(D, np.cross([0.1, 1, 0.2], D)) + D * 0.01), la, la * je(voll=0.055, pc=0.066, q=0.105, pcf=0.24, qf=0.32), rampe(SCHILF, (0.45 if nah() else 0.52) + 0.4 * D[:, 1] + g.normal(0, 0.06, ns)), 'nadel' if nah() else 'lanze', je(voll=1, pc=0), 'halm', 'gras', 0.5, g, haeng=0.35, quer=1.0, verl=(0.7, 1.3))
        if S.art == 'voll' and strahlen > 50:
            u = np.arange(5) * TAU / 5 + i; D2 = np.stack([np.cos(u), 0.25 + 0 * u, np.sin(u)], 1); m = m + blaetter(np.repeat(e[None], 5, 0), D2, norm(A(0, 1, 0) - D2 * 0.2), np.full(5, dolde * 0.8), np.full(5, 0.020), rampe(SCHILF, np.full(5, 0.3)), 'lanze', 2, 'blatt', 'gras', 0.5, g, haeng=0.5)
            m = m + viele(kugel(0.007, 5, 'weiss', '#d8b060'), e + D[::3] * la[::3, None] * 0.97 - A(0, 1, 0) * la[::3, None] * 0.33).stoff('gras')
        L[i % 3] = L[i % 3] + m
    if nah(): z = je(voll=9, pc=5, q=3); w = np.arange(z) * 2.4 + 1; L[0] = L[0] + halme(np.stack([np.cos(w) * R * 0.45, 0 * w, np.sin(w) * R * 0.45], 1) + A(*o), np.stack([np.cos(w), 0 * w, np.sin(w)], 1), g.uniform(0.35, 0.8, z), 0.045 * je(voll=1, pc=1.2, q=1.5), SCHILF, 0.5, seed=seed, stoff='blatt')
    for i, m in enumerate(L):
        if len(m.P): a.wiege(m, tuple(o), 1.8, 2 + i, (np.cos(i * 2.1), 0, np.sin(i * 2.1)), ph=(0.3 * i + seed * 0.13) % 1)


def pad(r, seed=1, farben=('#0c4a34', '#1f8a54', '#8ccc5a'), auf=0.10):
    """Schwimmblatt mit Kerbe, Adern und aufgebogenem, rötlichem Rand; Fuß im Ursprung."""
    g = rng(seed); n = je(voll=40, pc=11, q=7, pcf=5, qf=4); k = je(voll=6, pc=2, q=1); w = np.linspace(0.13, TAU - 0.13, n + 1) + g.uniform(0, TAU); t = np.linspace(0, 1, k + 1); W, T = np.meshgrid(w, t, indexing='ij'); ad = np.cos(W * 13) * T * 0.010 * r / 0.3 * (S.art == 'voll'); y = auf * r * np.clip((T - 0.78) / 0.22, 0, 1) ** 1.5 * (S.art in ('voll', 'pc')) + ad + 0.012 * r * np.sin(3 * W); R = r * T * (1 + 0.03 * np.sin(5 * W + seed)); P = np.stack([np.cos(W) * R, y, np.sin(W) * R], -1).reshape(-1, 3); F = bau._gitter(n + 1, k + 1); N = normalen(P, F)
    if N[:, 1].sum() < 0: F = F[:, ::-1]; N = -N
    C = rampe(farben, (0.20 + 0.45 * T + 0.25 * np.cos(W * 13) * T * (S.art == 'voll')).reshape(-1) + g.normal(0, 0.05)); ro = np.clip((T.reshape(-1) - 0.93) / 0.07, 0, 1)[:, None] * 0.55 * (S.art in ('voll', 'pc')); C = C * (1 - ro) + lin('#b04848') * ro; return M(P, N, uv('halm', R.reshape(-1), (W * 0.03).reshape(-1)), np.clip(C, 0, 1), None, F).stoff('laub')


def lotus_(r, seed=1, farben=LOTUS, auf=0.30, n=9):
    """Offene Lotusblüte: drei Kränze gewölbter Blätter, goldener Fruchtboden, Staubfäden."""
    g = rng(seed); m = M(); lg = je(voll=4, pc=2, q=1, pcf=1, qf=1); nn = je(voll=n, pc=n - 1, q=6, pcf=5, qf=4)
    for l in range(lg):
        a_ = np.radians((12 if lg > 1 else 34) + 22 * l + 40 * auf); w = (np.arange(nn) + 0.5 * l) * TAU / nn + g.uniform(-0.06, 0.06, nn); d = np.stack([np.cos(w), 0 * w, np.sin(w)], 1); L = d * np.cos(a_) + A(0, np.sin(a_), 0); O = A(0, np.cos(a_), 0) - d * np.sin(a_); rr = r * (1 - 0.13 * l) * g.uniform(0.94, 1.06, nn); m = m + blaetter(d * r * 0.10 + A(0, 0.02 * r * l, 0), L, O, rr, rr * 0.50 * (9 / nn) ** 0.8, rampe([farben[0], farben[1]], np.clip(0.15 + 0.22 * l + g.uniform(0, 0.25, nn), 0, 1)), 'oval', je(voll=3, pc=1, q=0), 'bluete', 'laub', 0.35, g, falz=0.20, haeng=-0.28, quer=1.0, verl=(1.12, 0.92))
    if nah():
        m = m + dreh([(0, 0.02 * r), (0.10 * r, 0.04 * r), (0.17 * r, 0.24 * r), (0, 0.27 * r)], je(voll=14, pc=6, q=4) / S.q, 'bluete', '#f0c040', hart=50, laengs=False).stoff('laub')
        if S.art == 'voll': z = 44; w = np.arange(z) * 2.399963; q = 0.6 + 0.4 * np.sqrt(np.arange(z) / z); D = np.stack([np.cos(w) * 0.55 * q, 1 + 0 * w, np.sin(w) * 0.55 * q], 1); m = m + viele(rohr([(0, 0, 0), (0, 0.24, 0)], 0.007, 4, 'weiss', '#ffd860') + kugel(0.018, 5, 'weiss', '#ff9a20').s_(1, 1.8, 1).t(0, 0.26, 0), np.stack([np.cos(w) * 0.14 * q, 0 * w + 0.05, np.sin(w) * 0.14 * q], 1) * r, achsen(D), r * 1.25).stoff('laub')
    return m
def knospe(p, r, h, seed=1, farben=LOTUS):
    m = dreh(spline([(0, 0), (r * 0.8, r * 0.5), (r, r * 1.1), (r * 0.6, r * 2.1), (0, r * 2.9)], je(voll=3, pc=1, q=1)), je(voll=12, pc=5, q=4) / S.q, 'bluete', '#ffffff', hart=120, mod=(lambda t, y: 1 + 0.07 * np.cos(5 * t)) if S.art == 'voll' else None); m.C = rampe(['#3a7a3c', farben[0], farben[1]], m.P[:, 1] / (r * 2.9)); return m.stoff('laub').t(p[0], p[1] + h, p[2]) + (stiel([p, A(*p) + [0.01, h * 0.6, 0], A(*p) + [0, h + 0.01, 0]], 0.014, 0.010, ('#2c6a34', '#7ab04a'), 5, 2, 'laub') if nah() else M())


@modell('Lotus', 'Lotusblüten', G, 'SG_Lotus', stufen=2, ao=0.25, note='Schwimmblätter mit drei Blüten, die sich öffnen und schließen')
def lotus(a):
    for i, (x, z, r) in enumerate(((0.36, 0.02, 0.44), (-0.26, 0.38, 0.40), (-0.20, -0.36, 0.42), (0.40, 0.55, 0.22), (-0.62, 0.02, 0.23), (0.34, -0.58, 0.20), (0.06, 0.05, 0.25))[:je(voll=7, pc=7, q=5, pcf=3, qf=3)]): a += pad(r, 60 + i).t(x, 0.02 + 0.007 * (i % 3), z)
    for i, (x, z) in enumerate(((0.35, 0.0), (-0.18, 0.30), (-0.17, -0.31))): a.teil(lotus_(0.33 - 0.02 * i, 70 + i, [LOTUS, BLAUL, LOTUS][i], 0.25 + 0.1 * i).t(x, 0.07, z), (x, 0.07, z), pulst(0.10, 2, sy=-0.8, ph=i / 3))
    if nah(): a += knospe((0.60, 0.02, 0.30), 0.045, 0.22, 3) + knospe((-0.50, 0.02, -0.12), 0.040, 0.30, 4, BLAUL)
    an_mass(a, (-0.847, 0.015, -0.791), (0.847, 0.545, 0.791))


# ------------------------------------------------------------------ Oase und Seeufer
def uferkranz(a, rx, rz, n, seed, s0, s1, breit, h, tief, dy=0.0, hoch=1.0):
    """Sandstreifen um eine Wasserfläche mit gerundeten, geschichteten Steinen in zwei Reihen."""
    ph = rng(seed).uniform(0, 6, 4)
    def fn(u, v): w = u * TAU; k = 1 + 0.018 * np.sin(3 * w + ph[0]) + 0.012 * np.sin(7 * w + ph[1]); q = (v - 0.36) / 0.64; ra = k * (1 + (v - 0.36) * breit / rx); y = np.where(v < 0.36, h - (h + tief) * (np.clip(0.36 - v, 0, 1) / 0.36) ** 1.3, h * np.clip(1 - q, 0, 9) ** 0.8 - 0.03 * q ** 3) + 0.014 * np.sin(9 * w + ph[2] + 5 * v) * np.sin(np.pi * v); return np.stack([np.cos(w) * rx * ra, y + dy, np.sin(w) * (rz / rx) * rx * ra], -1)
    s = sandflaeche(fn, je(voll=160, pc=36, q=20, pcf=14, qf=10), je(voll=14, pc=4, q=3, pcf=2, qf=2), seed); nass = np.clip(1 - (np.hypot(s.P[:, 0] / rx, s.P[:, 2] / rz) - 0.93) / 0.07, 0, 1)[:, None] * 0.42; s.C = s.C * (1 - nass) + s.C * lin('#c08a50') * nass; a += s; g = rng(seed + 1); n = int(n * je(voll=1, pc=0.72, q=0.46, pcf=0.22, qf=0.18)); ft = je(voll=1, pc=1.1, q=1.35, pcf=1.7, qf=2.0); w = 0.0
    for i in range(n): w = (i + g.uniform(-0.25, 0.25)) * TAU / n; q = g.uniform(s0, s1) * ft; k = g.uniform(0.98, 1.0 + breit / rx * 0.45); a += wackerstein(q, seed + 10 + i, ['#fff2e2', '#f4dcc4', '#ffe0c0', '#e8c8b0'][int(g.integers(4))], 0.40 * hoch, ecken=je(voll=7, pc=6, q=5, pcf=5, qf=5), dbahn=je(voll=1, pc=2.4, q=3.0, pcf=4, qf=4)).r(g.uniform(-7, 7), np.degrees(-w) + g.uniform(-30, 30), g.uniform(-7, 7)).t(np.cos(w) * rx * k, dy + h * 0.25, np.sin(w) * rz * k)
    if S.art in ('voll', 'pc'): z = je(voll=110, pc=22); w = g.uniform(0, TAU, z); k = 1 + g.uniform(-0.03, 0.8, z) * breit / rx; a += viele(brocken_(1.0, 3, '#ffffff', 0.6, ab=4) if S.art == 'voll' else kristall(1.0, 1.3, 5, 'atlas', '#ffffff'), np.stack([np.cos(w) * rx * k, 0 * w + dy + h * 0.55, np.sin(w) * rz * k], 1), achsen(g.normal(0, 0.4, (z, 3)) + [0, 1, 0], g.uniform(0, 6, z)), g.uniform(0.03, 0.075, z), rampe(['#b87850', '#f0d0a0', '#fff0d8'], g.uniform(0, 1, z)))


@modell('Oase', 'Quellbecken', G, 'SG_Oase', stufen=2, ao=0.35, note='Steinkranz mit Schilf, Seerosen treiben; Wasser als eigenes Teil „DG_Oase_Wasser“')
def oase(a):
    uferkranz(a, 2.92, 2.34, 26, 500, 0.24, 0.40, 0.66, 0.16, 0.12)
    n = je(voll=64, pc=24, q=14, pcf=10, qf=8); w = np.linspace(0, TAU, n + 1)[:-1]; Pw = np.vstack([[0, 0.125, 0], np.stack([np.cos(w) * 2.86, 0 * w + 0.125, np.sin(w) * 2.29], 1)]); i = np.arange(n); wa = M(Pw, np.tile([0, 1.0, 0], (n + 1, 1)), uv('weiss', Pw[:, 0], Pw[:, 2]), np.vstack([lin('#1f94a8'), np.tile(lin('#5cd0d0'), (n, 1))]), None, np.stack([0 * i, 1 + (i + 1) % n, 1 + i], 1)).stoff('wasser')
    for k, (x, z) in enumerate(((1.6, 0.0), (-0.05, 1.1), (-1.6, -0.06), (0.14, -1.1))): a.teil(pad(0.33, 510 + k).t(x, 0.135, z) + pad(0.20, 520 + k).t(x + 0.32, 0.133, z + 0.24) + lotus_(0.21, 530 + k, [LOTUS, BLAUL][k % 2], 0.3).t(x - 0.03, 0.16, z), (x, 0.14, z), Motion('starr', bob=0.014, bob_c=3, osc=9, osc_c=1, axis=(0, 1, 0), ph=k / 4))
    if nah(): a.wiege(pad(0.26, 541).t(-0.7, 0.134, 0.62) + pad(0.18, 542).t(0.75, 0.134, 0.58) + pad(0.22, 543).t(0.8, 0.134, -0.75), (0, 0.13, 0), 0.0, 1)
    gras(a, [(2.95, 0.10, 0.9), (-2.7, 0.10, 1.2), (-2.9, 0.1, -0.85), (1.6, 0.1, -2.2), (2.3, 0.1, 1.75), (-0.9, 0.1, -2.4)][:je(voll=6, pc=6, q=4, pcf=3, qf=2)], 0.62, 550, 22, br=0.026); an_mass(a, (-3.512, -0.133, -2.845), (3.476, 0.9, 2.865)); a.teil(wa, (0, 0.125, 0), None, name='DG_Oase_Wasser')


UFERC = ['#fff2e2', '#f4dcc4', '#ffe0c0', '#e8c8b0']
def nasser_fuss(m, y0=0.02, y1=0.16):
    """Steine am Wasser: unten dunkel und feucht, darüber ein heller Kalkrand."""
    y = m.P[:, 1] + 0.03 * np.sin(m.P[:, 0] * 9) * np.sin(m.P[:, 2] * 7); n = np.clip((y1 - y) / (y1 - y0), 0, 1)[:, None]; k = np.exp(-((y - y1 - 0.03) / 0.025) ** 2)[:, None] * 0.18; m.C = np.clip(m.C * (1 - 0.52 * n) + k, 0, 1); return m
def ufersteine(a, L, seed, kies=26):
    """Steingruppe am Ufer: L = (x, z, Größe, flach); dazu Kies und kleine Brocken."""
    g = rng(seed)
    for i, (x, z, q, fl) in enumerate(L[:je(voll=9, pc=9, q=6, pcf=4, qf=3)]): a += nasser_fuss(wackerstein(q * je(voll=1, pc=1, q=1.05, pcf=1.15, qf=1.25), seed + i, UFERC[i % 4], fl, ecken=je(voll=8, pc=8, q=7, pcf=5, qf=5), dbahn=je(voll=1, pc=1.2, q=2.0, pcf=4, qf=4)).r(g.uniform(-8, 8), g.uniform(0, 360), g.uniform(-8, 8)).t(x, 0.02, z))
    z = je(voll=kies * 3, pc=kies * 2, q=kies // 2, pcf=0, qf=0)
    if z: w = g.uniform(0, TAU, z); r = 1.25 * np.sqrt(g.uniform(0.05, 1, z)); a += viele(brocken_(1.0, 3, '#ffffff', 0.6, ab=4) if S.art == 'voll' else kristall(1.0, 1.3, 5, 'atlas', '#ffffff'), np.stack([np.cos(w) * r * 1.25, 0 * w + 0.015, np.sin(w) * r * 0.75], 1), achsen(g.normal(0, 0.4, (z, 3)) + [0, 1, 0], g.uniform(0, 6, z)), g.uniform(0.025, 0.085, z), rampe(['#b87850', '#f0d0a0', '#fff0d8'], g.uniform(0, 1, z)))


@modell('Uferstein1', 'Ufersteine, Gruppe', G, 'SZ_Oasensee', stufen=2, ao=0.35, note='Rundgewaschener Sandstein mit feuchtem Fuß und Kalkrand, dazwischen Kies; steht einzeln an der Wasserlinie')
def uferstein1(a): ufersteine(a, [(0, 0, 0.62, 0.62), (0.78, 0.16, 0.42, 0.55), (-0.70, 0.12, 0.46, 0.7), (0.32, 0.50, 0.26, 0.6), (-0.30, -0.46, 0.30, 0.5), (1.22, -0.12, 0.24, 0.6), (-1.18, -0.10, 0.22, 0.55), (0.62, -0.40, 0.18, 0.6)], 600)
@modell('Uferstein2', 'Uferplatten, gestuft', G, 'SZ_Oasensee', stufen=2, ao=0.35, note='Flache Sandsteinplatten, übereinander geschoben, mit feuchtem Fuß und Kies')
def uferstein2(a): ufersteine(a, [(0, 0.1, 0.80, 0.26), (0.24, 0.24, 0.52, 0.42), (-0.86, 0.02, 0.50, 0.34), (0.94, -0.02, 0.44, 0.3), (0.10, -0.62, 0.34, 0.34), (-0.50, 0.50, 0.24, 0.5), (1.30, 0.32, 0.20, 0.5)], 640)
@modell('Uferstein3', 'Ufersteine, klein', G, 'SZ_Oasensee', stufen=2, ao=0.35, note='Kleine Steine und Kies, füllen die Lücken an der Wasserlinie')
def uferstein3(a): ufersteine(a, [(0, 0, 0.32, 0.6), (0.44, 0.14, 0.24, 0.5), (-0.42, -0.06, 0.27, 0.66), (0.14, -0.34, 0.17, 0.6), (-0.16, 0.36, 0.20, 0.5), (0.82, -0.08, 0.15, 0.6), (-0.86, 0.12, 0.16, 0.5)], 680, 34)
@modell('Schilfguertel', 'Schilf mit Rohrkolben', G, 'SZ_Oasensee', stufen=2, ao=0.5, note='Vier dichte Büschel mit braunen Kolben und Papyrusdolden, wiegen sich im Wind; stehen im flachen Wasser')
def schilfguertel(a):
    for j, (x, z, h) in enumerate(((0, 0, 1.75), (0.52, 0.16, 1.35), (-0.50, -0.10, 1.5), (0.14, -0.40, 1.15))[:je(voll=4, pc=4, q=4, pcf=4, qf=4)]): schilf(a, (x, -0.35, z), 640 + j * 5, 20, h + 0.35)
    papyrus_(a, (-0.18, -0.35, 0.34), 611, 7, 1.0, 1.95, 0.22, 0.75, 0.19, 34) if nah() else None
def schilf(a, p, seed, n=16, h=1.5):
    """Rohrkolben: lange Blätter und braune Kolben."""
    g = rng(seed); z = je(voll=int(n * 1.6), pc=20, q=13, pcf=9, qf=6); w = np.arange(z) * 2.4 + seed; m = halme(np.stack([np.cos(w) * 0.10, 0 * w, np.sin(w) * 0.10], 1) + A(*p), np.stack([np.cos(w), 0 * w, np.sin(w)], 1), h * g.uniform(0.6, 1.0, z), 0.040 * je(voll=1, pc=1.25, q=1.55, pcf=2.1, qf=2.7), SCHILF, 0.32, seed=seed, stoff='blatt')
    for i in range(je(voll=5, pc=4, q=3, pcf=2, qf=1)): v = i * 2.1 + seed; e = A(*p) + A(np.cos(v) * 0.16, h * g.uniform(0.85, 1.05), np.sin(v) * 0.16); m = m + stiel([A(*p), (A(*p) + e) / 2, e], 0.010, 0.007, ('#5a7a30', '#a8a850'), 5, 2) + dreh(spline([(0, -0.11), (0.026, -0.10), (0.028, 0.08), (0, 0.10)], 3) if S.art == 'voll' else [(0, -0.115), (0.023, -0.098), (0.029, -0.02), (0.026, 0.080), (0, 0.100)] if nah() else [(0, -0.12), (0.033, -0.07), (0.033, 0.06), (0, 0.105)], je(voll=9, pc=7, q=6, pcf=4, qf=4) / S.q, 'samt', '#8a4c24', hart=90).t(*(e - A(0, 0.06, 0))).stoff('gras') + (stiel([e + A(0, 0.03, 0), e + A(0, 0.16, 0)], 0.0055, 0.002, ('#a8a850', '#d8c070'), 3, 1) if nah() else M())
    a.wiege(m, tuple(p), 2.0, 3, (np.cos(seed), 0, np.sin(seed)), ph=seed * 0.17 % 1)


# ------------------------------------------------------------------ Wüstenrose, Wurzeln, Pilze
@modell('Wuestenrose', 'Wüstenrose', G, 'SZ_Wuestenrose', stufen=2, ao=0.3, note='Rosette aus linsenförmigen Sandkristallen auf Felsgrund')
def wuestenrose(a):
    g = rng(77); n = je(voll=64, pc=30, q=15, pcf=11, qf=7); k = je(voll=18, pc=8, q=5, pcf=4, qf=4); w = np.linspace(0, TAU, k + 1)[:-1]; e = 1 + (0.05 * np.sin(3 * w) + 0.05 * np.sin(5 * w + 1)) * (S.art == 'voll'); rd = np.stack([np.cos(w) * e, 0 * w, np.sin(w) * e], 1); V = [rd]; ri = je(voll=[(0.90, 0.045), (0.55, 0.085)], pc=[], q=[]); T = []
    for sg in (1, -1):   # Linse: scharfer Rand, gestufte Flächen
        L = [rd] + [rd * [q, 0, q] + [0, sg * h, 0] for q, h in ri]
        for p, q in zip(L[:-1], L[1:]):
            for i in range(k): j = (i + 1) % k; T += [(p[i], q[i], q[j]), (p[i], q[j], p[j])] if sg < 0 else [(p[i], q[j], q[i]), (p[i], p[j], q[j])]
        for i in range(k): j = (i + 1) % k; c = A(0, sg * 0.12, 0); T += [(L[-1][i], c, L[-1][j])] if sg < 0 else [(L[-1][i], L[-1][j], c)]
    P = np.array(T).reshape(-1, 3); F = np.arange(len(P)).reshape(-1, 3); fn = np.cross(P[1::3] - P[0::3], P[2::3] - P[0::3]); s = np.sign((fn * (P.reshape(-1, 3, 3).mean(1))).sum(1) + 1e-12) ; F = np.where((s < 0)[:, None], F[:, ::-1], F); P_, N_, X_, F_ = kanten(P, F, np.zeros((len(P), 1)), 24); q = np.linalg.norm(P_[:, [0, 2]], axis=1); m = M(P_, N_, uv('stein', P_[:, 0] * 0.35, P_[:, 2] * 0.35, 0.0), np.repeat((0.74 + 0.46 * q ** 2)[:, None], 3, 1), None, F_)
    az = np.arange(n) * 2.399963; f = np.sqrt((np.arange(n) + 0.5) / n); heb = 1.35 - 1.15 * f; D = np.stack([np.cos(az) * np.cos(heb), np.sin(heb), np.sin(az) * np.cos(heb)], 1); sp = np.arange(n) * 1.9; X = achsen(D); nr = X[..., 0] * np.cos(sp)[:, None] + X[..., 2] * np.sin(sp)[:, None]; gr = (0.34 - 0.10 * f) * g.uniform(0.8, 1.2, n) * (64 / n) ** 0.16; Z_ = D * A(0.50, 0.46, 0.47) * (0.35 + 0.65 * f[:, None]); a += viele(m, Z_ + A(0, 0.06, 0), achsen(nr, g.uniform(0, 6, n)), np.stack([gr, gr * 0.85, gr * g.uniform(0.8, 1.0, n)], 1), rampe(['#d88a6c', '#f0b48c', '#ffdcb0', '#e8a07c'], g.uniform(0, 1, n)))
    a += wackerstein(0.52, 78, '#ffe6d0', 0.25).t(0, -0.05, 0) if S.art != 'qf' else M(); a += wehenkreis(0.42, 0.28, 0.10, 79) if S.art in ('voll', 'pc') else M(); an_mass(a, (-0.783, -0.111, -0.725), (0.699, 0.813, 0.692))


@modell('Wurzelhang', 'Hängende Wurzeln', G, 'SZ_Wurzelhang', stufen=2, boden=False, ao=0.5, note='Verdrehte Wurzelstränge von der Decke, schwingen langsam')
def wurzelhang(a):
    g = rng(88); n = je(voll=11, pc=9, q=7, pcf=5, qf=4); L = [M(), M()]
    for i in range(n):
        w = i * TAU / n * 1.0 + g.uniform(-0.2, 0.2); r = g.uniform(1.15, 1.6); k = je(voll=26, pc=9, q=5, pcf=4, qf=3); t = np.linspace(0, 1, k); y = 0.10 - t * g.uniform(4.2, 5.75) if i else 0.1 - t * 5.8; en = np.interp(t, [0, 0.25, 0.42, 0.62, 0.85, 1], [1, 0.42, 0.28, 0.62, 0.40, 0.55]); wd = w + 1.5 * t + 0.25 * np.sin(t * 9 + i); P = np.stack([np.cos(wd) * r * en, y, np.sin(wd) * r * en], 1) + (0.05 * np.stack([np.sin(t * 21 + i), 0 * t, np.cos(t * 17 + 2 * i)], 1) if S.art == 'voll' else 0); R = g.uniform(0.15, 0.23)
        m = rohr(P, lambda s_: R * (1 - s_) ** 0.75 * (1 + 0.35 * np.exp(-s_ / 0.06)) + 0.010, je(voll=13, pc=6, q=4, pcf=3, qf=3) / S.q, 'rinde', '#c08458', zu=False, skal=1.4)
        if S.art == 'voll': m.P = m.P + m.N * (rauschen(m.P, 7.0, 5, 2) * 0.030 + 0.016 * np.sin(m.U[:, :1].ravel() * 60 + i))[:, None] * np.clip(R * (1 - (0.1 - m.P[:, 1:2]) / 6.2) / 0.12, 0.15, 1); m.N = normalen(m.P, m.F)
        if S.art in ('voll', 'pc'):   # Nebenwurzeln und Haarwurzeln
            for j in range(je(voll=5, pc=2)): q = g.uniform(0.35, 0.92); e = bei(P, q); v = g.uniform(0, TAU); l = g.uniform(0.5, 1.3) * (1.2 - q); m = m + rohr(spline([e, e + A(np.cos(v) * 0.22, -0.18, np.sin(v) * 0.22) * l * 1.6, e + A(np.cos(v + 0.5) * 0.30, -0.95, np.sin(v + 0.5) * 0.30) * l], 3), lambda s_: R * 0.32 * (1 - q) * (1 - s_) + 0.006, je(voll=6, pc=3) / (1 if S.art == 'voll' else 0.7), 'rinde', '#b07850', zu=False)
            if S.art == 'voll':
                for j in range(9): e = bei(P, g.uniform(0.55, 1.0)); v = g.uniform(0, TAU); l = g.uniform(0.25, 0.6); m = m + rohr([e, e + A(np.cos(v) * 0.08, -l * 0.5, np.sin(v) * 0.08), e + A(np.cos(v + 1) * 0.12, -l, np.sin(v + 1) * 0.12)], lambda s_: 0.007 * (1 - s_) + 0.002, 4, 'rinde', '#d8a878', zu=False)
        m.C = m.C * (0.62 + 0.5 * np.clip((0.2 - m.P[:, 1:2]) / 6, 0, 1)); L[i % 2] = L[i % 2] + m
    if nah(): L[0] = L[0] + sum((wackerstein(0.42, 90 + i, '#e8c0a0', 0.45).r(180, 0, 0).t(np.cos(i * 1.26) * 1.05, 0.10, np.sin(i * 1.26) * 1.05) for i in range(je(voll=5, pc=5, q=3))), M())
    a.fest = L[0] + L[1]; an_mass(a, (-1.77, -5.73, -1.74), (1.77, 0.169, 1.74)); m = a.fest; a.fest = M(); k = len(L[0].F); a.teil(M(m.P, m.N, m.U, m.C, m.G, m.F[:k], m.K[:k]), (0, 0.1, 0), pendelt(1.3, 2, (1, 0, 0.3))); a.teil(M(m.P, m.N, m.U, m.C, m.G, m.F[k:], m.K[k:]), (0, 0.1, 0), pendelt(1.6, 1, (0.2, 0, 1), ph=0.35))


def leuchtpilz(h, r, seed=1, neig=(0, 0), farben=('#8c2404', '#e06a14', '#ffb648')):
    """Pilz mit Lamellen, Ring und getupftem, glimmendem Hut. Ergibt (Stiel, Hut), Fuß im Ursprung."""
    g = rng(seed); e = A(neig[0] * h, h, neig[1] * h); n = je(voll=18, pc=8, q=5, pcf=4, qf=3); st = rohr(spline([(0, -0.03, 0), (e[0] * 0.15, h * 0.45, e[2] * 0.15), e], je(voll=5, pc=2, q=1)), lambda t: r * (0.26 - 0.10 * np.sin(np.pi * min(1, t * 1.1)) + 0.06 * (t > 0.9)), n / S.q, 'halm', '#ffe8c8', zu=False); st.C = st.C * rampe(['#a87850', '#fff4e0'], st.P[:, 1] / h)
    if S.art == 'voll': st = st + dreh([(r * 0.15, 0), (r * 0.30, -r * 0.14), (r * 0.27, -r * 0.05), (r * 0.16, r * 0.04)], 18, 'bluete', '#fff0d8', laengs=False).t(e[0] * 0.8, h * 0.80, e[2] * 0.8)
    pr = spline([(0, r * 0.72), (r * 0.45, r * 0.64), (r * 0.84, r * 0.36), (r, r * 0.06), (r * 0.96, -r * 0.05), (r * 0.60, r * 0.08), (r * 0.14, r * 0.10)], je(voll=4, pc=2, q=1)) if nah() else np.array([(0, 0.68), (0.9, 0.25), (0.95, 0.0), (0.14, 0.05)]) * r; mo = (lambda th, y: 1 + 0.03 * np.sin(3 * th + seed) + 0.02 * np.sin(8 * th)) if S.art == 'voll' else None; hu = dreh(pr, je(voll=34, pc=12, q=7, pcf=6, qf=5) / S.q, 'weiss', hart=80, mod=mo, laengs=False); un = hu.N[:, 1] < -0.15; q = np.linalg.norm(hu.P[:, [0, 2]], axis=1) / r; hu.C = np.where(un[:, None], rampe([farben[1], farben[2]], 0.4 + 0.6 * q), rampe([farben[2], farben[1], farben[0]], q ** 1.6))
    if S.art == 'voll':
        z = 40; w = np.arange(z) * TAU / z; lam = M(np.array([(0.16, 0.08, 0), (0.93, -0.02, 0), (0.60, 0.13, 0)]) * r, np.tile([0, 0, 1.0], (3, 1)), None, None, None, np.array([[0, 1, 2], [0, 2, 1]])); lam.C = np.array([lin(farben[2])] * 3); hu = hu + viele(lam.t(0, -0.035 * r, 0), np.zeros((z, 3)), np.stack([rot(0, np.degrees(x), 0) for x in w]))
    if S.art in ('voll', 'pc'): z = je(voll=16, pc=5); w = np.arange(z) * 2.4 + seed; k = np.sqrt((np.arange(z) + 0.6) / z) * 0.86; y = np.interp(k * r, pr[:4 * (je(voll=4, pc=2)) - 1, 0], pr[:4 * (je(voll=4, pc=2)) - 1, 1]); hu = hu + viele(kugel(1.0, je(voll=8, pc=5) / S.q, 'weiss', '#fff6c8').s_(1, 0.45, 1), np.stack([np.cos(w) * k * r, y + 0.005, np.sin(w) * k * r], 1), None, g.uniform(0.05, 0.10, z) * r)
    return st, hu.stoff('sonne').r(neig[1] * 22, 0, -neig[0] * 22).t(*e)


@modell('Glutpilze', 'Glutpilze', G, 'SG_Glutpilze', stufen=2, ao=0.25, note='Glimmende Hüte mit Lamellen atmen, Sporen steigen auf')
def glutpilze(a):
    H = M(); L = [(-0.02, -0.02, 0.62, 0.225, 0.02, 0.0), (-0.30, 0.20, 0.42, 0.18, -0.10, 0.08), (0.17, 0.24, 0.36, 0.165, 0.10, 0.12), (0.18, -0.24, 0.50, 0.17, 0.06, -0.12), (-0.28, -0.22, 0.54, 0.19, -0.08, -0.06), (0.02, 0.36, 0.17, 0.085, 0.0, 0.2), (-0.12, 0.27, 0.13, 0.065, 0, 0.1), (0.30, 0.02, 0.15, 0.07, 0.2, 0)]
    for i, (x, z, h, r, nx, nz) in enumerate(L[:je(voll=8, pc=7, q=5, pcf=5, qf=4)]): s, hu = leuchtpilz(h, r, 100 + i, (nx, nz)); a += s.t(x, 0, z); H = H + hu.t(x, 0, z)
    if nah(): a += wehenkreis(0.012, 0.45, 0.07, 101)
    a.teil(H, (0, 0.4, 0), pulst(0.05, 3)); an_mass(a, (-0.543, 0, -0.469), (0.379, 0.855, 0.478)); g = rng(105)
    for i in range(3 if S.art in ('voll', 'pc') else 1 if S.art == 'q' else 0): p = (0.25 * np.cos(i * 2.1), 0.55, 0.25 * np.sin(i * 2.1)); a.teil(viele(kristall(0.012, 0.028, 4, 'sonne', '#ffe08a'), g.uniform(-0.16, 0.16, (je(voll=6, pc=3, q=2), 3)) + p), p, Motion('funken', bob=0.45, bob_c=4, smax=1.0, ph=i / 3))


# ------------------------------------------------------------------ Sand
def wehpartikel(a, P, seed=1, hub=0.38, r=0.035, takt=6):
    for i, p in enumerate(P if nah() else ()): a.teil(koerner(je(voll=9, pc=4, q=2), (0.35, 0.10, 0.18), r, SANDH, seed + i).t(*p), p, Motion('funken', bob=hub, bob_c=takt, ph=(i * 0.29) % 1))


@modell('Duene', 'Sanddüne', G, 'SG_Duene', stufen=2, ao=0.8, note='Geschwungener Kamm, Windrippeln, feiner Sand weht vom Grat')
def duene(a):
    m = wehe(5.3, 2.81, 2.42, 4, grat=0.30, nu=je(voll=150, pc=26, q=14, pcf=9, qf=7), nv=je(voll=90, pc=16, q=8, pcf=6, qf=4)); a += m; k = m.P[np.argsort(-m.P[:, 1])]
    if nah(): a += wehe(2.6, 1.3, 0.62, 7, nu=je(voll=60, pc=12, q=7), nv=je(voll=34, pc=8, q=4)).r(0, 14, 0).t(2.3, -0.02, 1.35) + wehe(1.9, 0.9, 0.42, 8, nu=je(voll=50, pc=10, q=6), nv=je(voll=30, pc=7, q=4)).r(0, -18, 0).t(-2.9, -0.02, 1.45)
    hoehe = lambda x, z: float(m.P[np.argmin((m.P[:, 0] - x) ** 2 + (m.P[:, 2] - z) ** 2), 1])
    if S.art in ('voll', 'pc'):
        for i, (x, z, s) in enumerate(((1.1, 1.75, 0.30), (1.55, 1.95, 0.18), (-3.6, 0.75, 0.24))): a += wackerstein(s, 110 + i, flach=0.55).t(x, hoehe(x, z) - 0.3 * s, z)
        gras(a, [(-1.3, hoehe(-1.3, 1.9) - 0.02, 1.9), (3.7, hoehe(3.7, -0.9) - 0.02, -0.9), (-3.9, hoehe(-3.9, -0.6) - 0.02, -0.6)], 0.55, 115, 18, DUERR, 0.016); a += gefaess([(0, 0), (0.10, 0.01), (0.18, 0.12), (0.19, 0.26), (0.10, 0.40), (0.075, 0.46), (0.10, 0.50), (0.075, 0.49), (0.05, 0.40)], KARNEOL, 24, [(0.26, 0.07, 'borte')], 'stein').r(58, 0, 24).t(-0.4, hoehe(-0.4, 1.7) - 0.10, 1.65)
    wehpartikel(a, [(x, hoehe(x, 0.75) + 0.12, 0.75) for x in (-3.0, -1.0, 1.0, 3.0)], 118)


@modell('Sandhaufen', 'Rieselhaufen', G, 'SG_Sandhaufen', stufen=2, ao=0.5, note='Kegel mit Rutschungen, halb verschütteter Krug und Münzen; Sand rieselt nach')
def sandhaufen(a):
    ph = rng(120).uniform(0, 6, 5)
    def fn(u, v): w = u * TAU; e = 1 + 0.05 * np.sin(3 * w + ph[0]) + 0.03 * np.sin(5 * w + ph[1]); r = v; h = 1.06 * (1 - r) ** 1.12 * (1 - 0.35 * np.exp(-r / 0.05)) + 0.03 * np.exp(-(r / 0.05) ** 2); ru = (0.05 * np.sin(9 * w + ph[2] + 2 * r) + 0.022 * np.sin(23 * w + 5 * r)) * np.sin(np.pi * r) ** 1.5 * (S.art == 'voll' or S.art == 'pc'); return np.stack([np.cos(w) * r * 1.3 * e, h + ru * 0.8 - 0.03 * r ** 4, np.sin(w) * r * 1.19 * e], -1)
    a += sandflaeche(fn, je(voll=110, pc=20, q=11, pcf=8, qf=6), je(voll=34, pc=7, q=4, pcf=3, qf=2), 121)
    if nah():
        a += gefaess([(0, 0), (0.09, 0.01), (0.17, 0.12), (0.18, 0.25), (0.10, 0.38), (0.07, 0.44), (0.095, 0.48), (0.07, 0.47), (0.045, 0.38)], TUERKIS, 26, [(0.25, 0.06, GOLD)], henkel=[([(0.07, 0.43), (0.18, 0.44), (0.20, 0.32), (0.15, 0.28)], 0.014)]).r(62, 0, 0).r(0, 65, 0).t(0.52, 0.32, 0.28); g = rng(122); z = je(voll=16, pc=7, q=3); w = g.uniform(0.0, 2.2, z); r = g.uniform(0.55, 0.95, z)
        a += viele(dreh([(0, 0.006), (0.045, 0.006), (0.050, 0), (0.045, -0.006), (0, -0.006)], je(voll=16, pc=7, q=5) / S.q, 'metall', GOLD, 1.0, hart=30, laengs=False), np.stack([np.cos(w) * r * 1.3, 1.06 * (1 - r) ** 1.12 + 0.012, np.sin(w) * r * 1.19], 1), achsen(np.stack([np.cos(w), 1.2 + 0 * w, np.sin(w)], 1) + g.normal(0, 0.3, (z, 3))))
        a += sum((wackerstein(s, 124 + i, flach=0.6).t(x, y, z_) for i, (x, y, z_, s) in enumerate(((-0.75, 0.10, 0.55, 0.16), (-0.95, 0.04, 0.25, 0.10), (0.15, 0.06, -0.95, 0.14)))), M())
    an_mass(a, (-1.30, -0.12, -1.19), (1.30, 1.10, 1.19))
    if nah():
        for i in range(3): p = (0.05 * i, 2.22, 0); a.teil(koerner(je(voll=16, pc=5, q=2), (0.05, 0.27, 0.05), 0.022, SANDF, 126 + i).t(*p), p, Motion('tropfen', bob=0.72, bob_c=8, smin=0.7, ph=i / 3))


@modell('Sandfall', 'Sandfall', G, 'SG_Sandfall', stufen=2, ao=0.6, note='Sand rinnt aus einem Felsspalt: durchscheinende Schleier aus feinen Strähnen drehen sich, Körner fallen, Staub stiebt auf')
def sandfall(a):
    ph = rng(130).uniform(0, 6, 5)
    def fn(u, v): w = u * TAU; e = 1 + 0.05 * np.sin(3 * w + ph[0]) + 0.03 * np.sin(6 * w + ph[1]); h = 1.05 * np.clip(1 - v, 0, 1) ** 1.25 - 0.30 * np.exp(-(v / 0.12) ** 2); ru = (0.05 * np.sin(11 * w + ph[2]) + 0.025 * np.sin(27 * w)) * np.sin(np.pi * v) * (S.art in ('voll', 'pc')); return np.stack([np.cos(w) * v * 2.2 * e, h + ru - 0.03 * v ** 4, np.sin(w) * v * 2.18 * e], -1)
    a += sandflaeche(fn, je(voll=120, pc=22, q=12, pcf=8, qf=6), je(voll=30, pc=7, q=4, pcf=3, qf=2), 131); g = rng(132)
    # Felsspalt, aus dem der Sand rinnt: Brocken im Kranz, innen eine Sandzunge
    for i in range(je(voll=6, pc=6, q=5, pcf=4, qf=4)): w = i * TAU / je(voll=6, pc=6, q=5, pcf=4, qf=4) + 0.35 * np.sin(i * 2.7); s_ = 0.74 + 0.10 * np.sin(i * 4.1 + 1); f_ = 0.42 + 0.07 * np.sin(i * 1.9); a += wackerstein(s_, 620 + i, flach=f_, lagen=4, ecken=je(voll=8, pc=7, q=6, pcf=6, qf=6)).r(0, 47 * i, 0).t(np.cos(w) * 1.02, 12.77 - 2 * s_ * f_, np.sin(w) * 1.0)
    for i in range(je(voll=7, pc=5, q=3, pcf=0, qf=0)): w = i * TAU / je(voll=7, pc=5, q=3, pcf=3, qf=3) + 0.6 + 0.3 * np.sin(i * 1.7); s_ = 0.34 + 0.11 * np.sin(i * 2.9); a += wackerstein(s_, 640 + i, flach=0.75, lagen=3, ecken=je(voll=7, pc=6, q=6)).r(180 + 9 * np.sin(i * 5.0), 63 * i, 8 * np.cos(i * 3.0)).t(np.cos(w) * (0.46 + s_ * 0.8), 12.34 + 0.05 * np.sin(i * 3.3), np.sin(w) * (0.46 + s_ * 0.8))
    if nah(): a += sandflaeche(lambda u, v: np.stack([np.cos(u * TAU) * (0.34 + 0.34 * v + 0.05 * np.sin(3 * u * TAU)), 11.90 + 0.42 * v ** 0.6 + 0.05 * np.sin(5 * u * TAU), np.sin(u * TAU) * (0.34 + 0.34 * v + 0.05 * np.sin(3 * u * TAU))], -1), je(voll=40, pc=12, q=7), je(voll=8, pc=2, q=1), 133)
    farbe = lambda t, v, P: rampe(['#d89c58', '#ecc080', '#f8dcaa'], 0.45 + 0.35 * np.sin(v * 9.0) + 0.22 * np.sin(v * 31.0 + 4 * t)) * (0.80 + 0.22 * t)[..., None]
    def vorhang(w0, breit, r0, r1, dreh, seed, ho=12.05):
        """Ein Schleier: v = Lage quer dazu, t = 0 an der Kante, 1 über dem Sandkegel; wird im Fallen breiter und lockerer."""
        p = rng(seed).uniform(0, TAU, 4)
        def fl(t, v):
            w = w0 + dreh * t + breit * (0.62 + 0.75 * t ** 1.6) * (v - 0.5) * 2 + 0.05 * np.sin(5 * t + p[0]); R = r0 + (r1 - r0) * (0.16 * t ** 0.5 + 0.34 * t + 0.50 * t ** 3) + (0.035 + 0.05 * t) * np.sin(7 * v + p[1] + 3 * t) + 0.05 * t * np.sin(17 * v + p[2]); y = ho + 0.10 * np.sin(6 * v + p[3]) * (1 - t) - (ho - 1.02 + 0.62 * np.clip(R - 0.30, 0, 2)) * t
            return np.stack([np.cos(w) * R, y, np.sin(w) * R], -1)
        return fl
    def gruppe(L, faeden, breite, tuch=True):
        m = M()
        for k, (w0, breit, r0, r1, dr, seed) in enumerate(L):
            fl = vorhang(w0, breit, r0, r1, dr, seed); q = breit / 0.6
            if tuch: m = m + schleiertuch(fl, seed, je(voll=44, pc=12, q=6, pcf=4, qf=2), je(voll=5, pc=2, q=2, pcf=1, qf=1), farbe, (0.16, 0.84), (0, 1), 0.32, (0.03, 0.16))
            if tuch and S.art in ('voll', 'pc'): m = m + schleiertuch(vorhang(w0 + 0.05, breit * 0.62, r0 * 0.92, r1 * 0.90, dr, seed + 7), seed + 1, je(voll=40, pc=9, q=5), je(voll=4, pc=2, q=1), farbe, (0.10, 0.90), (0, 0.80), 0.45, (0.02, 0.45))
            m = m + straehnen(fl, max(2, int(round(faeden * q))) if faeden else 0, seed + 2, je(voll=16, pc=6, q=4, pcf=0, qf=0), lambda t: breite * (0.45 + 0.9 * t), farbe, (-0.10, 1.10), 0.45, 0.40, 0.8)
        return m
    a.teil(gruppe([(0.2, 0.60, 0.32, 1.18, 1.15, 210), (1.85, 0.30, 0.26, 0.80, 1.45, 220), (3.3, 0.66, 0.33, 1.32, 0.95, 230), (5.05, 0.26, 0.30, 1.00, 1.30, 240)][:je(voll=4, pc=4, q=4, pcf=3, qf=3)], je(voll=44, pc=8, q=3, pcf=0, qf=0), je(voll=0.017, pc=0.036, q=0.055)), (0, 0, 0), dreht(2))
    if S.art != 'qf': a.teil(gruppe([(1.0, 0.55, 0.15, 0.50, -0.9, 250), (4.1, 0.80, 0.17, 0.66, -0.7, 260)], je(voll=34, pc=6, q=2, pcf=0), je(voll=0.014, pc=0.030, q=0.045, pcf=0.05)), (0, 0, 0), dreht(-1))
    for i in range(8 if nah() else 0):   # fallende Fetzen und Körner
        q = 0.30 if i % 3 else 0.72; x, z = np.sin(i * 1.7) * q, np.cos(i * 2.3) * q; y = 12.0 - 0.19 * i; m = koerner(je(voll=26, pc=5, q=1), (0.26, 0.9, 0.26), je(voll=0.022, pc=0.030, q=0.038), SANDH, 140 + i); pp = g.uniform(0, TAU, 2)
        def fetzen(t, v, pp=pp): w = v * TAU; return np.stack([0.20 * np.cos(w) + 0.03 * np.sin(7 * t + pp[0]), 1.15 - 2.3 * t + 0.5 * np.sin(w * 2 + pp[1]), 0.20 * np.sin(w) + 0.03 * np.cos(6 * t)], -1)
        m = m + straehnen(fetzen, je(voll=9, pc=2, q=1), 270 + i, je(voll=8, pc=4, q=2), lambda t: je(voll=0.022, pc=0.035, q=0.05) + 0 * t, farbe, (0, 1), 0.5, 0.5); a.teil(m.t(x, y - 0.6, z), (x, y, z), Motion('tropfen', bob=5.28, bob_c=6, smin=0.45, ph=i / 8))
    # aufstiebender Kranz um die Fallstelle: nach außen gebogene Schwaden, davor aufquellender Staub
    hell = lambda t, v, P: rampe(['#c8945a', '#e6bc80', '#f8e0b4'], 0.15 + 0.85 * t)
    def kranz(seed, r0, r1, h, n=5, wind=0.5):
        p = rng(seed).uniform(0, TAU, 3)
        def fl(t, v): w = v * TAU + wind * t; f = 0.72 + 0.28 * np.sin(n * v * TAU + p[0]) + 0.12 * np.sin(2 * n * v * TAU + p[1]); R = r0 + (r1 - r0) * t ** 0.85 * (0.8 + 0.25 * f); return np.stack([np.cos(w) * R, 1.05 * np.clip(1 - R / 2.2, 0, 1) ** 1.25 - 0.10 + h * f * np.sin(np.pi * np.clip(t, 0, 1.05) * 0.62) ** 0.9, np.sin(w) * R], -1)
        return fl
    if nah():
        K = M()
        for j, (r0, r1, h, wd) in enumerate(((0.62, 1.55, 0.80, 0.55), (0.50, 1.10, 1.15, 0.75))[:je(voll=2, pc=2, q=1)]):
            fl = kranz(280 + j, r0, r1, h, 5 + 2 * j, wd); nl = je(voll=9, pc=6, q=5)
            for q in range(nl): K = K + schleiertuch(lambda t, v, fl=fl: fl(t, v), 290 + 10 * j + q, je(voll=14, pc=5, q=3), je(voll=6, pc=3, q=2), hell, ((q + 0.02) / nl, (q + 1.28) / nl), (0, 1), 0.30, (0.02, 0.65))
            K = K + straehnen(fl, je(voll=90, pc=16, q=5), 310 + j, je(voll=9, pc=3, q=2), lambda t: je(voll=0.020, pc=0.038, q=0.055) * (0.6 + 0.8 * t), hell, (0, 1), 0.35, 0.45)
        a.teil(K, (0, 0.5, 0), Motion('starr', spin=1, smin=0.93, smax=1.07, s_c=4)); 
    for i in range(je(voll=6, pc=4, q=3, pcf=0, qf=0)): w = i * TAU / je(voll=6, pc=4, q=3, pcf=3, qf=3) + 0.4; r = 0.85 + 0.15 * np.sin(i * 2.2); p = (r * np.cos(w), 0.72, r * np.sin(w)); a.teil(staub(0.42, 150 + i).t(*p), p, Motion('dampf', bob=0.55, bob_c=4, smax=1.9, ph=i * 0.618 % 1))
    if fern(): a += schleiertuch(kranz(280, 0.5, 1.6, 0.9, 3, 0.3), 291, 3, 5, hell, (0, 1), (0, 1), 0.0, (0.01, 0.4)) if S.art == 'pcf' else M()
def staub(r, seed=1, farben=('#b88448', '#dcb074', '#eccd9c')):
    """Aufgewirbelter Staub: durchscheinende, ineinander gerollte Schwaden, am Rand in Strähnen zerfasert, mit fliegenden Körnern."""
    g = rng(seed); out = M(); f = lambda t, v, P: rampe(list(farben), 0.15 + 0.85 * np.clip(v, 0, 1))
    for j in range(je(voll=5, pc=2, q=2, pcf=1, qf=1)):
        p = g.uniform(0, TAU, 3); w0 = j * 2.399963 + p[0] * 0.1; sp = 1.15 + 0.35 * g.uniform(); Rj = r * (0.36 + 0.16 * j ** 0.7)
        def fl(t, v, p=p, w0=w0, sp=sp, Rj=Rj): gl = np.sin(np.pi * np.clip(t, 0, 1)) ** 0.7; w = w0 + sp * 1.8 * (t - 0.5) + 0.45 * v; R = Rj * (1 + 0.55 * v ** 2 * gl + 0.25 * t); return np.stack([np.cos(w) * R, r * (-0.10 + gl * (0.55 + 0.16 * np.sin(5 * t + p[2])) * (1.30 * v - 0.42 * v ** 3)), np.sin(w) * R], -1)
        out = out + schleiertuch(fl, seed + 11 * j, je(voll=18, pc=5, q=4, pcf=3, qf=2), je(voll=6, pc=2, q=1), f, (0.0, 0.95), (0, 1), 0.30, (0.3, 0.3)) + straehnen(fl, je(voll=9, pc=2, q=0), seed + 11 * j + 1, je(voll=8, pc=4, q=0), lambda t: 0.042 * r * (1 + 0 * t), f, (0.55, 1.20), 0.5, 0.5)
    z = je(voll=34, pc=8, q=3, pcf=0, qf=0)
    if z: w = g.uniform(0, TAU, z); q = r * g.uniform(0.5, 1.35, z); out = out + viele(kristall(1.0, 3.0, 4, 'atlas', '#ffffff'), np.stack([np.cos(w) * q, r * g.uniform(-0.05, 0.80, z), np.sin(w) * q], 1), achsen(np.stack([-np.sin(w), 0.6 + 0 * w, np.cos(w)], 1)), r * g.uniform(0.016, 0.040, z), rampe(['#c08a50', '#ffe6b8'], g.uniform(0, 1, z)))
    return out


@modell('Treibsand', 'Treibsand', G, 'SG_Treibsand', stufen=2, ao=0.25, note='Spiralrippen drehen sich nach innen; Schädel, Krug und Speer versinken')
def treibsand(a):
    g = rng(160); n = je(voll=130, pc=26, q=14, pcf=10, qf=8); k = je(voll=34, pc=8, q=4, pcf=3, qf=2); arme = je(voll=5, pc=5, q=3, pcf=0, qf=0)
    def fn(u, v): w = u * TAU; r = 0.002 + 0.998 * (1 - v); s = np.sin(arme * w + 9.0 * np.log(r + 0.12)) if arme else 0; f = np.sin(np.pi * np.clip(r, 0, 1)) ** 0.6; return np.stack([np.cos(w) * r * 2.30, 0.046 + 0.044 * r ** 2 + 0.026 * s * f + 0.006 * np.sin(3 * arme * w + 27 * np.log(r + 0.12)) * f * (S.art == 'voll') - 0.024 * np.exp(-(r / 0.10) ** 2), np.sin(w) * r * 2.30], -1)
    m = sandflaeche(fn, n, k, 161, '#e4b878'); y = m.P[:, 1] - 0.046 - 0.044 * (np.hypot(m.P[:, 0], m.P[:, 2]) / 2.3) ** 2; q = np.hypot(m.P[:, 0], m.P[:, 2]) / 2.3; m.C = m.C * (0.50 + 0.50 * np.clip(q * 1.8, 0, 1) + 8 * np.clip(y, -0.03, 0.03))[:, None]
    if nah():
        m = m + gefaess([(0, 0), (0.08, 0.01), (0.15, 0.10), (0.16, 0.22), (0.09, 0.34), (0.065, 0.39), (0.085, 0.43), (0.06, 0.42), (0.04, 0.34)], KARNEOL, 24, [(0.22, 0.05, GOLD)]).r(38, 0, 15).t(1.05, -0.12, 0.30).r(0, 40, 0); m = m + rohr([(-0.2, -0.05, 0.1), (0.35, 0.10, 0.25), (0.75, 0.14, 0.38)], 0.018, 7, 'eiche', '#b88454').t(-1.4, 0, -0.5)
        z = je(voll=26, pc=9, q=4); w = g.uniform(0, TAU, z); r = g.uniform(0.5, 2.1, z); m = m + viele(brocken_(1.0, 5, '#ffffff', 0.7, ab=3) if S.art == 'voll' else kristall(1.0, 1.4, 5, 'atlas', '#ffffff'), np.stack([np.cos(w) * r, 0.02 + 0.075 * (r / 2.3) ** 2, np.sin(w) * r], 1), achsen(g.normal(0, 1, (z, 3))), g.uniform(0.02, 0.05, z), rampe(['#c08050', '#ffe0b0'], g.uniform(0, 1, z)))
    a.teil(m, (0, 0, 0), dreht(-2)); ph = g.uniform(0, 6, 3)
    def rand(u, v): w = u * TAU; e = 1 + 0.012 * np.sin(5 * w + ph[0]) + 0.010 * np.sin(11 * w + ph[1]); return np.stack([np.cos(w) * (2.12 + 0.48 * v) * e, 0.05 + 0.092 * np.sin(np.pi * np.clip(v * 0.92 + 0.10, 0, 1)) ** 1.1 * (1 + 0.15 * np.sin(4 * w + ph[2])) - 0.095 * v ** 3, np.sin(w) * (2.12 + 0.48 * v) * e], -1)
    a += sandflaeche(rand, je(voll=130, pc=28, q=14, pcf=10, qf=8), je(voll=10, pc=3, q=2), 162, SANDH)
    if nah(): z = je(voll=18, pc=12, q=6); a += sum((wackerstein(g.uniform(0.09, 0.20), 170 + i, flach=0.40).t(np.cos(w) * 2.38, 0.03, np.sin(w) * 2.38) for i, w in enumerate(np.linspace(0, TAU, z + 1)[:-1] + g.uniform(-0.12, 0.12, z))), M())


@modell('Sandwirbel', 'Sandteufel', G, 'SG_Sandwirbel', stufen=2, ao=0.3, note='Trichter aus durchscheinenden, ausgefransten Sandschleiern, innen gegenläufig, Kiesel und Körner kreisen, Staub steigt auf')
def sandwirbel(a):
    H = 3.45; mitte = lambda s: np.stack([0.11 * np.sin(s * 4.0), 0 * s, 0.08 * np.sin(s * 5.2)], -1); rad = lambda s, r0, r1: r0 + (r1 - r0) * np.clip(s, 0, 2) ** 1.45 + 0.12 * np.exp(-np.clip(s, 0, 2) / 0.05)
    def bahn_(w0, wind, gang, r0, r1, lippe, seed, s0=0.0, s1=1.0):
        """Ein schräg aufsteigendes Band: t läuft nach oben, v quer dazu; die Oberkante rollt nach außen."""
        p = rng(seed).uniform(0, TAU, 4)
        def fl(t, v): s = np.clip(s0 + (s1 - s0) * t + gang / H * (v - 0.45) * (0.55 + 0.75 * t) + 0.012 * np.sin(11 * t + p[2]), 0.004, 1.07); w = w0 + wind * (s0 + (s1 - s0) * t) + 0.20 * v; R = rad(s, r0, r1) * (1 + 0.06 * np.sin(5 * t + p[3]) + 0.035 * np.sin(7 * v + p[0] + 4 * t)) + lippe * (0.20 + s) * np.clip(v, 0, 2) ** 2.2 - 0.30 * lippe * np.clip(1 - v, 0, 2) ** 2; return mitte(s) + np.stack([np.cos(w) * R, H * s, np.sin(w) * R], -1)
        return fl
    def farbe(unten, oben): return lambda t, v, P: rampe([unten, '#cf9a58', '#e4b87a', oben], np.clip(P[..., 1] / H, 0, 1) * 0.78 + 0.18 * v + 0.10 * np.sin(v * 23 + 7 * t))
    def wirbel(n, seed, r0, r1, wind, breit, lippe, faeden, br, fb):
        g = rng(seed); m = M(); gang = H * TAU / wind / n * breit
        for i in range(n):
            s0 = 0.34 * (i % 3) / 2 * (i > 0) * nah(); s1 = 1.0 - 0.16 * ((i * 2) % 3) / 2; fl = bahn_(i * TAU / n + g.uniform(-0.2, 0.2), wind, gang * g.uniform(0.85, 1.2), r0, r1, lippe, seed + 3 * i, s0, s1); k = s1 - s0
            m = m + schleiertuch(fl, seed + 5 * i, max(3, int(je(voll=84, pc=20, q=11, pcf=7, qf=5) * k)), je(voll=7, pc=3, q=2, pcf=1, qf=1), fb, (0.02, 0.98), (0, 1), 0.34, (0.10, 0.42))
            m = m + straehnen(fl, int(faeden * 0.55), seed + 5 * i + 1, je(voll=22, pc=8, q=5, pcf=0, qf=0), lambda t: br * (0.45 + 1.0 * t), fb, (0.70, 1.16), 0.65, 0.50, 0.7) + straehnen(fl, int(faeden * 0.45), seed + 5 * i + 2, je(voll=22, pc=8, q=5, pcf=0, qf=0), lambda t: br * (0.35 + 0.8 * t), fb, (-0.18, 0.55), 0.55, 0.55, 0.7)
        return m
    a.teil(wirbel(je(voll=6, pc=5, q=4, pcf=4, qf=3), 180, 0.10, 0.93, 6.6, 1.15, 0.08, je(voll=34, pc=9, q=3, pcf=0, qf=0), je(voll=0.015, pc=0.026, q=0.040), farbe('#a06a34', '#fae4bc')), (0, 0, 0), Motion('starr', spin=6, bob=0.05, bob_c=2)); g = rng(181)
    if nah():
        a.teil(wirbel(je(voll=4, pc=3, q=2), 182, 0.05, 0.62, 8.6, 1.20, 0.07, je(voll=22, pc=6, q=2), je(voll=0.013, pc=0.022, q=0.034), farbe('#7c4c22', '#ecca92')), (0, 0, 0), Motion('starr', spin=10, bob=0.04, bob_c=3))
        for j, (z, k, r_) in enumerate(((je(voll=52, pc=16, q=6), 4, (0.016, 0.042)), (je(voll=190, pc=40, q=10), 7, (0.008, 0.017)))):   # Kiesel und feine Körner auf Kreisbahnen
            w = g.uniform(0, TAU, z); s = g.uniform(0.02, 1.0, z); R = rad(s, 0.10, 0.98) * g.uniform(0.75, 1.15, z) + g.uniform(0.04, 0.26, z); a.teil(viele(kristall(1.0, (1.5, 3.4)[j], je(voll=(6, 4)[j], pc=(4, 3)[j], q=3), 'atlas', '#ffffff'), mitte(s) + np.stack([np.cos(w) * R, 0.06 + H * s, np.sin(w) * R], 1), achsen(g.normal(0, 1, (z, 3)) if j == 0 else np.stack([-np.sin(w), 0.25 + 0 * w, np.cos(w)], 1)), g.uniform(*r_, z), rampe([('#8a5230', '#d8a468'), ('#d8a868', '#fff0cc')][j], g.uniform(0, 1, z))), (0, 0, 0), Motion('starr', spin=k, bob=0.12, bob_c=2 + j, ph=0.4 * j))
    a += wehenkreis(0.012, 1.2, 0.16, 183) if nah() else M()
    for i in range(je(voll=6, pc=5, q=3, pcf=0, qf=0)): w = i * 2.4; p = (0.46 * np.cos(w), 0.12, 0.46 * np.sin(w)); a.teil(staub(0.30, 185 + i).t(*p), p, Motion('dampf', bob=0.42, bob_c=3, smax=1.5, ph=i * 0.618 % 1))

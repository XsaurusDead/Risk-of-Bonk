D='/tmp/claude-0/s/770833075347/scratchpad/bau4_c/neu/'
p=D+'m_natur.py'; s=open(p).read()
def ers(s,a,b,n=1): assert s.count(a)==n,(s.count(a),a[:80]); return s.replace(a,b)
s=ers(s,"\n\n# ------------------------------------------------------------------ Bauteile\n",'''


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
            i = bau.MATS.index('dunst'); L = [(m, m.K == i) for m in s.netze() if len(m.F) and (m.K == i).any()]; L = [(m, m.F[q], m.K[q], np.unique(m.F[q]), q) for m, q in L]; L = [(m, F, K, u, m.C[u].copy(), q) for m, F, K, u, q in L]
            for m, *_, q in L: m.F = m.F[~q]; m.K = m.K[~q]
            r = alt(s, *a, **k)
            for m, F, K, u, C, q in L: m.F = np.vstack([m.F, F]); m.K = np.r_[m.K, K]; m.C[u] = C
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
''')
open(p,'w').write(s)
p=D+'m_lager.py'; s=open(p).read(); i=s.index('def rein(m):'); j=s.index('def kiste_pc('); s=s[:i]+s[j:]; s=ers(s,"felsstock, an_mass, pad\n","felsstock, an_mass, pad, rein, wehe_\n" if 0 else "felsstock, an_mass, pad, rein\n"); open(p,'w').write(s)

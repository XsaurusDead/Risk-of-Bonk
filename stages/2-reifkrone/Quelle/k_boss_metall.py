"""Metall der Kreaturen (Koloss, Riese, Ritter): gehämmerte Fläche mit weichen Dellen, feinen Kratzern in alle Richtungen, blank gewetzten Kanten und Glanzverlauf.
Wird beim Backen aus der Lage im Raum gerechnet, nicht aus dem Streifen 'metall' des gemeinsamen Atlas: nichts verzerrt, Burg und Kit bleiben unberührt."""
import numpy as np, sdfn as S3
from natur import norm, lin, STREIFEN, TW
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def dellen(P, gr, f=30.0, tief=.23, seed=3):
    """Höhe der Hammerschläge: flache Mulden, Grate dazwischen weich verrundet, stellenweise fast glatt."""
    gr = min(gr, 4.0); f = f / gr; W = P + .22 / f * np.stack([S3.nz(P, .8 * f, 41 + i, 2) for i in range(3)], 1); z = S3.zellen(W, f, seed); a, b = z[:, 0] ** 2, z[:, 1] ** 2; k = 11.0; h = a - np.log1p(np.exp(-k * np.clip(b - a, 0, 3))) / k
    return tief / f * h * (.35 + .65 * sm(S3.nz(P, .16 * f, 47, 2), -.35, .45)) * (1 + .35 * S3.nz(P, .45 * f, 53, 2))


def neigung(fn, P, N, e):
    K = np.array([[1, -1, -1], [-1, -1, 1], [-1, 1, -1], [1, 1, 1]], float) * e; d = sum(k[None] * fn(P + k)[:, None] for k in K) / (4 * e * e); return d - N * (d * N).sum(1, keepdims=True)


def kratzer(P, gr, n=7, seed=8, fein=0.0):
    """Feine kurze Kratzer in verschiedene Richtungen: Rückgabe hell (blanker Grund) und dunkel (Schattenkante)."""
    gr = min(gr, 2.6)   # Kratzer bleiben auch auf dem Koloss fein
    g = np.random.default_rng(seed); hell, dun = np.zeros(len(P)), np.zeros(len(P)); bieg = S3.nz(P, 5 / gr, 71, 2)
    for i in range(n):
        d = norm(g.normal(size=3)); e = norm(np.cross(d, g.normal(size=3))); ab, lg = g.uniform(.016, .030) * gr, g.uniform(.05, .12) * gr; q = P @ d / ab + .35 * bieg + 7 * i; j = np.floor(q); x = (q - j - .5) * ab; r = np.sin(j * 127.1 + i * 311.7) * 43758.5453; r = r - np.floor(r); l = P @ e / lg + 9 * r; m = np.floor(l); w = np.sin(m * 269.5 + j * 183.3 + i * 71.3) * 43758.5453; w = w - np.floor(w); t = l - m; da = (w > .84) * np.clip(np.sin(np.pi * t), 0, 1) ** .5 * (.4 + .6 * r); br = max(.00075 * gr, .75 * fein)
        hell = np.maximum(hell, da * np.exp(-(x / br) ** 2)); dun = np.maximum(dun, da * np.exp(-((x - 1.7 * br) / br) ** 2))
    q = min(1, (.0011 * gr / max(.00075 * gr, .75 * fein)) ** .7); return hell * q, dun * q


def glanz(C, N, gold):
    """Gemalter Verlauf: Himmel hell, Horizont dunkel, Bodenschein, zwei Glanzlichter. C = Grundfarbe (linear)."""
    y = N[:, 1]; t = .60 + .46 * sm(y, -.15, .95) - .24 * np.exp(-((y + .10) / .17) ** 2) + .14 * sm(-y, .2, .95); L1, L2 = norm(np.array([-.42, .72, .55])), norm(np.array([.55, .62, -.56])); s = np.clip(N @ L1, 0, 1) ** 16 + .7 * np.clip(N @ L2, 0, 1) ** 16; b = np.clip(N @ L1, 0, 1) ** 4 + .7 * np.clip(N @ L2, 0, 1) ** 4
    st = C * (t + .30 * b)[:, None] + lin('#cfe6ff') * (.34 * s)[:, None] * (.35 + 1.4 * C.mean(1, keepdims=True) ** .5); h = np.clip(t + .16 * b, 0, 1.3)[:, None]; g = np.where(h < .72, C * (lin('#a87a5a') + (1 - lin('#a87a5a')) * np.clip((h - .30) / .42, 0, 1)), C * (1 + .35 * (h - .72) / .5)) + lin('#ffe08c') * (.60 * s)[:, None]; return np.where(gold[:, None], g, st)


def kanten(s, metall):
    """Punkte auf allen freien und harten Kanten der Metallteile."""
    F, G = s.F[metall], s.FG[metall]; _, w = np.unique(np.c_[np.round(s.V[F.ravel()] / s.gr * 4e4).astype(np.int64), np.repeat(G, 3)], axis=0, return_inverse=True); w = w.reshape(-1, 3); N = norm(s.N); E, K = [], []
    for a, b in ((0, 1), (1, 2), (2, 0)): E.append(np.c_[F[:, a], F[:, b]]); K.append(np.c_[w[:, a], w[:, b]])
    E, K = np.concatenate(E), np.concatenate(K); um = K[:, 0] > K[:, 1]; E[um], K[um] = E[um][:, ::-1], K[um][:, ::-1]; k = K[:, 0] * (w.max() + 1) + K[:, 1]; o = np.argsort(k, kind='stable'); k, E = k[o], E[o]; an = np.r_[True, k[1:] != k[:-1]]; i0 = np.where(an)[0]; za = np.diff(np.r_[i0, len(k)]); frei = za == 1; i1 = np.minimum(i0 + 1, len(k) - 1); hart = (za == 2) & ((N[E[i0, 0]] * N[E[i1, 0]]).sum(1) < .80); E = E[i0[frei | hart]]; a, b = s.V[E[:, 0]], s.V[E[:, 1]]; n = np.maximum(1, np.ceil(np.linalg.norm(b - a, axis=1) / (.0035 * s.gr))).astype(int); i = np.repeat(np.arange(len(E)), n); t = (np.arange(len(i)) - np.repeat(np.r_[0, np.cumsum(n)[:-1]], n) + .5) / np.repeat(n, n); return a[i] + (b[i] - a[i]) * t[:, None]


def metall_malen(s, n):
    """Nach Wesen.backen: alle Bildpunkte auf Metallteilen neu (Farbe und Relief)."""
    import wesen as We; from scipy.spatial import cKDTree
    y0, h = STREIFEN['metall'][:2]; v = s.U[s.F][:, :, 1].mean(1) * TW; aus = np.array([1000 + i for i, p in enumerate(s.teile) if p['glut'] is not None or p['mal'] is not None]); met = (s.FG >= 1000) & (v > y0) & (v < y0 + h) & ~np.isin(s.FG, aus)
    if not met.any(): return
    tid = np.full((n, n), -1, np.int64); B = np.zeros((n, n, 3), np.float32); S3.raster(s.UV, s.F, n, tid, B); voll = tid >= 0; y, x = np.where(voll & met[np.maximum(tid, 0)]); t = tid[y, x]; b = np.clip(B[y, x].astype(float), -.6, 1.6); f = s.F[t]; ip = lambda A: np.einsum('nc,ncd->nd', b, A[f]); P, N, C = ip(s.V), norm(ip(s.N)), np.clip(ip(s.C), 0, 1.6)
    dP = neigung(lambda Q: dellen(Q, s.gr), P, N, .0022 * s.gr); ND = norm(N - dP); tx = np.sqrt(np.linalg.norm(np.cross(s.V[s.F[met, 1]] - s.V[s.F[met, 0]], s.V[s.F[met, 2]] - s.V[s.F[met, 0]]), axis=1).sum() / 2 / max(len(P), 1)); hell, dun = kratzer(P, s.gr, fein=tx); s.zeit['bildpunkt_mm'] = round(1000 * tx, 2); gold = C[:, 0] > 1.25 * C[:, 2]
    VP, VN, VUV, VF, VG = s.fein; ha = min(n, 1024); td = np.full((ha, ha), -1, np.int64); B2 = np.zeros((ha, ha, 3), np.float32); S3.raster(VUV, VF, ha, td, B2); aim = np.ones((ha, ha)); yy, xx = np.where(td >= 0); aim[yy, xx] = np.clip((np.clip(B2[yy, xx], 0, 1) * s.aov[VF[td[yy, xx]]]).sum(1), 0, 1); aim = We.dehnen(aim[..., None], td >= 0, 6)[..., 0]; AO = aim[y * ha // n, x * ha // n]
    d = cKDTree(kanten(s, met)).query(P, distance_upper_bound=.016 * s.gr, workers=2)[0] / s.gr; r = S3.nz(P, 26 / s.gr, 61, 3); r2 = S3.nz(P, 4 / s.gr, 67, 3); ab = np.clip(1 - np.where(np.isfinite(d), d, 9) / (np.maximum(.0050 * s.gr * np.clip(1 + .9 * r, .30, 2), 1.3 * tx) / s.gr), 0, 1) ** .7; ab = np.maximum(ab, .55 * sm(AO + .16 * r, .86, 1.02) * gold); alt = sm(.62 - AO + .10 * r, 0, .5)
    Q = C * (.86 + .10 * r2 + .05 * r)[:, None] * (1 - .30 * alt)[:, None]; Q = glanz(Q, ND, gold); blank = np.where(gold[:, None], lin('#ffe39a'), lin('#c4d8ec')); Q = Q + (blank * np.clip(.55 + .6 * ND[:, 1:2], .3, 1.1) - Q) * (np.where(gold, .50, .72) * ab)[:, None]; Q = Q * (1 - .28 * dun)[:, None]; Q = Q + (blank - Q) * (.25 * hell * (.5 + .5 * AO))[:, None]; Q = np.clip(Q, .002, 1) * (.30 + .70 * AO[:, None] ** 1.1) * (.93 + .09 * N[:, 1:2])
    # Relief: dieselben Achsen wie in Wesen.backen
    e1, e2 = s.V[f[:, 1]] - s.V[f[:, 0]], s.V[f[:, 2]] - s.V[f[:, 0]]; d1, d2 = s.UV[f[:, 1]] - s.UV[f[:, 0]], s.UV[f[:, 2]] - s.UV[f[:, 0]]; de = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; de = np.where(np.abs(de) < 1e-14, 1e-14, de)[:, None]; T_ = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / de; B_ = (e2 * d1[:, :1] - e1 * d2[:, :1]) / de; T1 = norm(T_ - N * (T_ * N).sum(1, keepdims=True)); ha_ = np.sign((np.cross(N, T1) * B_).sum(1, keepdims=True)); B1 = np.cross(N, T1) * np.where(ha_ == 0, 1, ha_); tn = norm(np.stack([(ND * T1).sum(1), -(ND * B1).sum(1), np.maximum((ND * N).sum(1), .15)], 1))
    s.farbe[y, x] = np.clip(Q, 0, 1) ** (1 / 2.2); s.relief[y, x] = tn * .5 + .5; s.farbe = We.dehnen(s.farbe, voll, 10); s.relief = We.dehnen(s.relief, voll, 10)


def helm(k, gr):
    """Dieselbe Oberfläche für verschmolzene Körperteile aus Metall (Helm des Ritters)."""
    def fein(P, g): h, d = kratzer(P, gr, fein=.0009 * gr); return dellen(P, gr), (1 - .25 * d + .30 * h)[:, None]
    k.fein = fein; k.malen.append(lambda P, C, N, g: glanz(C, norm(N - neigung(lambda Q: dellen(Q, gr), P, N, .0022 * gr)), C[:, 0] > 1.25 * C[:, 2]))

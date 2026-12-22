"""Gestein und Mauerwerk: gemeißelte Brocken aus Ebenen mit weichen Kanten, Risse, Moospolster, Mauern aus einzelnen Steinen."""
import numpy as np
from bau import *
import bau
from ding import *
from natur import norm, rampe, fib, streif, halme
_WK = {}


def wuerfelkugel(n):
    """Würfel mit n×n Feldern je Seite: Punkte auf der Würfelfläche (-1..1), Dreiecke, ohne doppelte Ecken."""
    if n not in _WK:
        t = np.tan(np.linspace(-1, 1, n + 1) * np.pi / 4); V, F = [], []
        for a in range(3):
            for s in (-1, 1):
                u, v = np.meshgrid(t, t, indexing='ij'); Q = np.zeros((n + 1, n + 1, 3)); Q[..., a] = s; Q[..., (a + 1) % 3] = u; Q[..., (a + 2) % 3] = v; i = np.arange((n + 1) ** 2).reshape(n + 1, n + 1) + len(V) * (n + 1) ** 2
                A, B, C, D = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel(); f = np.concatenate([np.stack([A, B, C], 1), np.stack([A, C, D], 1)]); F.append(f if s > 0 else f[:, ::-1]); V.append(Q.reshape(-1, 3))
        V = np.concatenate(V); F = np.concatenate(F); _, i, inv = np.unique(np.round(V * 1e5).astype(np.int64), axis=0, return_index=True, return_inverse=True); _WK[n] = (V[i], inv.reshape(-1)[F])
    return _WK[n]


def rauschen(P, f=2.0, seed=0, okt=3):
    """Glattes Rauschen aus Sinuswellen, etwa -1..1."""
    g = np.random.default_rng(seed); s = np.zeros(len(P)); a = 1.0; sm_ = 0
    for o in range(okt):
        for _ in range(4): w = g.normal(0, 1, 3); w = w / np.linalg.norm(w) * f; s += a * np.sin(P @ w + g.uniform(0, TAU) + 0.8 * np.sin(P @ (w[[1, 2, 0]] * 0.7) + g.uniform(0, TAU)))
        sm_ += a * 2.2; a *= 0.5; f *= 2.1
    return s / sm_


def brocken(halb, seed=1, n=20, p=11, ecken=6, schief=0.22, schnitt=(0.80, 1.05), rau=0.018, c='#9a9690', c2=None, stoff='stein', skal=1.0, moos=None, mh=0.45, unten=None, hell=0.22, schicht=0.0, risse=0.0, mat='atlas', nmin=2, streu=0.10, fuss='#6a6660', moosdick=0.0):
    """Ein Stein mit Halbmaßen halb: sechs leicht schiefe Seiten plus abgeschlagene Ecken. n = Felder je Seite in der vollen Fassung."""
    g = np.random.default_rng(seed); h = np.asarray(halb, float); nn = max(nmin, int(round(n * {'voll': 1, 'pc': 0.44, 'pcm': 0.25, 'pcf': 0.12, 'q': 0.24, 'qm': 0.16, 'qf': 0.09}[S.art]))); V, F = wuerfelkugel(nn); Q = V * h; r0 = np.linalg.norm(Q, axis=1); d = Q / r0[:, None]
    N = np.concatenate([np.eye(3), -np.eye(3)]) + g.normal(0, schief * 0.5, (6, 3)); H = np.r_[h, h] * g.uniform(0.94, 1.04, 6); E = norm(fib(ecken, g.uniform(0, TAU)) + g.normal(0, 0.35, (ecken, 3))) if ecken else np.zeros((0, 3)); N = np.concatenate([norm(N), E]); H = np.r_[H, np.abs(E * h).max(1) * 0 + np.linalg.norm(E * h, axis=1) * g.uniform(*schnitt, len(E)) * 1.12] if len(E) else H
    T = np.maximum(0, d @ N.T) / H; r = (T ** p).sum(1) ** (-1 / p); r = np.minimum(r, r0 * 1.25); kante = 1 - (T.max(1) ** p) / (T ** p).sum(1); P = d * r[:, None]; gr = float(np.mean(h)); fein = S.art in ('voll', 'pc')
    if rau: P = P + d * (rauschen(P, 2.6 / gr, seed + 1, 3 if fein else 1) * rau * gr * 1.6)[:, None]
    ri = np.zeros(len(P))
    if schicht: P = P + d * (schicht * gr * np.sign(np.sin(P[:, 1] * 9 / gr + 1.2 * np.sin(P[:, 0] * 2 / gr))) * np.abs(np.sin(P[:, 1] * 9 / gr + 1.2 * np.sin(P[:, 0] * 2 / gr))) ** 0.4 * 0.5)[:, None]
    if risse and S.art == 'voll': q = np.abs(rauschen(P, 1.7 / gr, seed + 7, 2)); ri = np.clip(1 - q / 0.045, 0, 1); P = P - d * (ri * risse * gr)[:, None]
    sk = lambda st: min(skal, STREIFEN[st][3] / max(1e-6, 2.6 * 2 * gr / nn), 0.42 / max(0.42, gr)); NN = normalen(P, F); m = wuerfeluv(P, NN, F, stoff, sk(stoff)); lo, hi = P[:, 1].min(), P[:, 1].max(); y = (m.P[:, 1] - lo) / max(1e-6, hi - lo); C = lin(c) if not c2 else lin(c) + (lin(c2) - lin(c)) * np.clip(0.5 + 0.8 * rauschen(m.P, 1.3 / gr, seed + 3, 2), 0, 1)[:, None]
    from scipy.spatial import cKDTree; ix = cKDTree(P).query(m.P)[1]; k = kante[ix][:, None]; q = np.clip(np.minimum(1, y * 2.2), 0, 1)[:, None]; C = C * (1 + g.uniform(-streu, streu)) * (1 + hell * np.clip(k * 1.6, 0, 1)) * (0.72 + 0.28 * q) * (1 - 0.45 * ri[ix][:, None]) * (1 + 0.10 * rauschen(m.P, 3.0 / gr, seed + 4, 1))[:, None]
    if moos:
        w = np.clip((m.N[:, 1] - mh + 0.36 * rauschen(m.P, 2.4 / gr, seed + 5, 2)) * 3.2, 0, 1); b = np.clip((0.34 - y) * 2.6 + 0.4 * rauschen(m.P, 2.0 / gr, seed + 6, 2), 0, 0.75) * (unten if unten is not None else 0); w = np.maximum(w, b)[:, None]; C = C * (1 - w) + rampe(moos, 0.35 + 0.35 * m.N[:, 1] + 0.30 * rauschen(m.P, 5 / gr, seed + 8, 2)) * w
        if moosdick and nah():   # aufliegendes Polster mit eigener Oberfläche
            wV = np.clip((NN[:, 1] - mh + 0.36 * rauschen(P, 2.4 / gr, seed + 5, 2)) * 3.2, 0, 1); keep = (wV[F] > 0.25).all(1)
            if keep.any(): dk = moosdick * gr * (np.clip(wV * 1.5 - 0.35, -0.25, 1)); P2 = P + NN * (dk * (1 + 0.5 * rauschen(P, 7 / gr, seed + 9, 1)))[:, None]; F2 = F[keep]; mm = wuerfeluv(P2, normalen(P2, F2) * 0.6 + NN * 0.4, F2, 'moos', sk('moos')); mm.C = rampe(moos, 0.45 + 0.30 * mm.N[:, 1] + 0.35 * rauschen(mm.P, 6 / gr, seed + 8, 2)); m.C = np.clip(C, 0, 1); return (m.stoff(mat) + mm.stoff(mat))
    m.C = np.clip(C, 0, 1); return m.stoff(mat)


def mauerstein(x0, x1, y0, y1, d, seed, c, n=7, fuge=0.007, tief=0.0, moos=None, stoff='stein', vor=0.03, z=0.0, **k):
    """Ein Stein im Mauerfeld x0..x1, y0..y1 mit Tiefe d, dahinter dunkler Mörtel."""
    g = np.random.default_rng(seed); h = np.array([(x1 - x0) / 2 - fuge, (y1 - y0) / 2 - fuge, d / 2 + g.uniform(-0.4, 1.0) * vor]); m = brocken(np.maximum(h, 0.01), seed, n, 20, k.pop('ecken', 3), 0.05, (0.93, 1.08), k.pop('rau', 0.02), c, stoff=stoff, moos=moos, hell=k.pop('hell', 0.20), **k)
    return m.t((x0 + x1) / 2, (y0 + y1) / 2, z)


def mauer(w, h, d, reihen, feld, seed=1, farben=('#a39a86', '#958c78', '#b0a792', '#8b8474'), behalten=None, moertel='#7c7260', moos=None, n=7, x0=None, vor=0.03, fuge=0.007, frei=None, **k):
    """Mauer aus Einzelsteinen: Breite w (mittig), Höhe h, Tiefe d; feld = mittlere Steinbreite; behalten(x, y) entscheidet über Lücken; frei(x0,x1,y0,y1) kürzt Steine an Öffnungen."""
    g = np.random.default_rng(seed); out = M(); yy = np.r_[0, np.cumsum(g.uniform(0.86, 1.14, reihen))]; yy = yy / yy[-1] * h; L = -w / 2 if x0 is None else x0; zeilen = []
    for i in range(reihen):
        z = max(1, int(round(w / feld))); b = g.uniform(0.72, 1.28, z + (i % 2 == 1 and z > 1)); zellen_ = []
        if i % 2 and z > 1: b[0] *= 0.55; b[-1] *= 0.55
        xs = L + np.r_[0, np.cumsum(b)] / b.sum() * w
        for a, e in zip(xs[:-1], xs[1:]):
            for A, E, y0, y1 in ([(a, e, yy[i], yy[i + 1])] if frei is None else frei(a, e, yy[i], yy[i + 1])):
                if E - A < 0.05 or behalten and not behalten((A + E) / 2, (y0 + y1) / 2): continue
                s = int(g.integers(1e9)); out = out + mauerstein(A, E, y0, y1, d, s, farben[int(g.integers(len(farben)))], n, fuge, moos=moos, vor=vor, **k); zellen_.append((A, E))
        zeilen.append(zellen_)
    if moertel and S.art not in ('pcf', 'qf'):   # Mörtelkern je Reihe, an freien Kanten zurückgesetzt
        lauf = []
        for z in zeilen:
            r = []
            for A, E in sorted(z):
                if r and A - r[-1][1] < 0.02: r[-1][1] = E
                else: r.append([A, E])
            lauf.append(r)
        t = d - 0.07; e = 0.045
        for i, r in enumerate(lauf):
            for A, E in r:
                if E - A > 2.5 * e: out = out + quader(E - A - 2 * e, yy[i + 1] - yy[i] - 2 * e, t, 'stein', 0, None, moertel, bs=1, kante=0).t((A + E) / 2, (yy[i] + yy[i + 1]) / 2, 0)
                for B, F in lauf[i + 1] if i + 1 < reihen else ():
                    x0_, x1_ = max(A, B) + e, min(E, F) - e
                    if x1_ - x0_ > 0.03: out = out + quader(x1_ - x0_, 2 * e, t, 'stein', 0, None, moertel, bs=1, kante=0).t((x0_ + x1_) / 2, yy[i + 1], 0)
    return out


MOOS = ['#33561c', '#5c8c2a', '#8cba3c', '#c8e464']


def efeu(punkte, n, seed=1, la=0.09, br=0.08, farben=('#1c4a22', '#3a7a30', '#6cae40', '#a8d860'), normale=(0, 0, 1), streu=0.16, stiele=True, akzent=None, akz=0.0):
    """Efeuranke entlang von Punkten: Stiel und überlappende Blätter, die von der Wand abstehen."""
    from natur import blaetter, stiel
    g = np.random.default_rng(seed); A = spline(np.asarray(punkte, float), 5) if len(punkte) > 1 else np.asarray(punkte, float); N = max(4, int(n * {'voll': 1, 'pc': 0.42, 'pcm': 0.2, 'pcf': 0.08, 'q': 0.16, 'qm': 0.1, 'qf': 0.05}[S.art])); gr = min(2.2, (n / N) ** 0.42); i = g.integers(0, len(A), N); nz = np.asarray(normale, float); P = A[i] + np.clip(g.normal(0, streu, (N, 3)), -1.4 * streu, 1.4 * streu) * (1 - 0.72 * np.abs(nz)) + nz * g.uniform(0.01, 0.06, (N, 1))
    L = norm(g.normal(0, 0.6, (N, 3)) * (1 - 0.7 * np.abs(nz)) + np.array([0, -0.8, 0]) + nz * 0.25); O = norm(np.broadcast_to(nz, P.shape) + g.normal(0, 0.28, P.shape) + np.array([0, 0.25, 0])); C = rampe(farben, g.uniform(0.15, 0.95, N))
    if akzent: a = g.uniform(0, 1, N) < akz; C[a] = lin(akzent)
    s = gr * g.uniform(0.75, 1.3, N); m = blaetter(P, L, O, la * s, br * s, C, 'keil' if False else 'spitz', je(voll=2, pc=1, pcm=0), 'blatt', 'laub', 0.55, g)
    if stiele and nah() and len(punkte) > 1: m = m + rohr(A, lambda t: 0.012 * (1.15 - t), 6 if S.art == 'voll' else 5, 'rinde', '#7a5a3a', zu=False)
    return m

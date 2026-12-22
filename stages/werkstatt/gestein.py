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


def feldnetz(P, N, F, stoff, skal, W):
    """Würfelabwicklung ohne Schlieren: je Blickachse eben abgewickelt und an den Kachelgrenzen geschnitten. W (n,k) = Werte je Ecke, laufen mit. Ergibt (Netz, W)."""
    fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); ax = np.argmax(np.abs(fn), 1); u0 = bau.zuf(); bahn = STREIFEN[stoff][3] / skal; T, WW = [], []
    for a in range(3):
        f = F[ax == a]
        if not len(f): continue
        i, inv = np.unique(f, return_inverse=True); p = P[i]; u, v = {0: (p[:, 2], p[:, 1]), 1: (p[:, 0], p[:, 2]), 2: (p[:, 0], p[:, 1])}[a]; p, n, X, f = _schneiden(p, N[i], np.c_[u, v - v.min() + 2.02 * bahn, W[i]], inv.reshape(-1, 3), 1, bahn); T.append(M(p, n, uv(stoff, X[:, 0], X[:, 1], u0 + a * 0.3, skal), None, None, f)); WW.append(X[:, 2:])
    return sum(T[1:], T[0]), np.concatenate(WW)


def brocken(halb, seed=1, n=20, p=11, ecken=6, schief=0.22, schnitt=(0.80, 1.05), rau=0.018, c='#9a9690', c2=None, stoff='stein', skal=1.0, moos=None, mh=0.45, unten=None, hell=0.22, schicht=0.0, risse=0.0, mat='atlas', nmin=2, streu=0.10, fuss='#6a6660', moosdick=0.0):
    """Ein Stein mit Halbmaßen halb: sechs leicht schiefe Seiten plus abgeschlagene Ecken. n = Felder je Seite in der vollen Fassung."""
    g = np.random.default_rng(seed); h = np.asarray(halb, float); nn = max(nmin, int(round(n * {'voll': 1, 'pc': 0.44, 'pcm': 0.25, 'pcf': 0.12, 'q': 0.24, 'qm': 0.16, 'qf': 0.09}[S.art]))); V, F = wuerfelkugel(nn); Q = V * h; r0 = np.linalg.norm(Q, axis=1); d = Q / r0[:, None]
    N = np.concatenate([np.eye(3), -np.eye(3)]) + g.normal(0, schief * 0.5, (6, 3)); H = np.r_[h, h] * g.uniform(0.94, 1.04, 6); E = norm(fib(ecken, g.uniform(0, TAU)) + g.normal(0, 0.35, (ecken, 3))) if ecken else np.zeros((0, 3)); N = np.concatenate([norm(N), E]); H = np.r_[H, np.abs(E * h).max(1) * 0 + np.linalg.norm(E * h, axis=1) * g.uniform(*schnitt, len(E)) * 1.12] if len(E) else H
    T = np.maximum(0, d @ N.T) / H; r = (T ** p).sum(1) ** (-1 / p); r = np.minimum(r, r0 * 1.25); kante = 1 - (T.max(1) ** p) / (T ** p).sum(1); P = d * r[:, None]; gr = float(np.mean(h)); fein = S.art in ('voll', 'pc')
    if rau: P = P + d * (rauschen(P, 2.6 / gr, seed + 1, 3 if fein else 1) * rau * gr * 1.6)[:, None]
    ri = np.zeros(len(P))
    if schicht: P = P + d * (schicht * gr * np.sign(np.sin(P[:, 1] * 9 / gr + 1.2 * np.sin(P[:, 0] * 2 / gr))) * np.abs(np.sin(P[:, 1] * 9 / gr + 1.2 * np.sin(P[:, 0] * 2 / gr))) ** 0.4 * 0.5)[:, None]
    if risse and S.art == 'voll': q = np.abs(rauschen(P, 1.7 / gr, seed + 7, 2)); ri = np.clip(1 - q / 0.045, 0, 1); P = P - d * (ri * risse * gr)[:, None]
    sk = lambda st: min(skal, 0.42 / max(0.42, gr), STREIFEN[st][3] / (gr * je(voll=0.5, pc=1.1, q=2.4, qm=3.2, pcf=3.2, qf=3.2))); NN = normalen(P, F); m, W = feldnetz(P, NN, F, stoff, sk(stoff), np.c_[kante, ri]); lo, hi = P[:, 1].min(), P[:, 1].max(); y = (m.P[:, 1] - lo) / max(1e-6, hi - lo); C = lin(c) if not c2 else lin(c) + (lin(c2) - lin(c)) * np.clip(0.5 + 0.8 * rauschen(m.P, 1.3 / gr, seed + 3, 2), 0, 1)[:, None]
    k = W[:, :1]; q = np.clip(np.minimum(1, y * 2.2), 0, 1)[:, None]; C = C * (1 + g.uniform(-streu, streu)) * (1 + hell * np.clip(k * 1.6, 0, 1)) * (0.72 + 0.28 * q) * (1 - 0.45 * W[:, 1:]) * (1 + 0.10 * rauschen(m.P, 3.0 / gr, seed + 4, 1))[:, None]
    if moos:
        w = np.clip((m.N[:, 1] - mh + 0.36 * rauschen(m.P, 2.4 / gr, seed + 5, 2)) * 3.2, 0, 1); b = np.clip((0.34 - y) * 2.6 + 0.4 * rauschen(m.P, 2.0 / gr, seed + 6, 2), 0, 0.75) * (unten if unten is not None else 0); w = np.maximum(w, b)[:, None]; C = C * (1 - w) + rampe(moos, 0.35 + 0.35 * m.N[:, 1] + 0.30 * rauschen(m.P, 5 / gr, seed + 8, 2)) * w
        if moosdick and nah():   # aufliegendes Polster mit eigener Oberfläche
            wV = np.clip((NN[:, 1] - mh + 0.36 * rauschen(P, 2.4 / gr, seed + 5, 2)) * 3.2, 0, 1); keep = (wV[F] > 0.25).all(1)
            if keep.any(): dk = moosdick * gr * (np.clip(wV * 1.5 - 0.35, -0.25, 1)); P2 = P + NN * (dk * (1 + 0.5 * rauschen(P, 7 / gr, seed + 9, 1)))[:, None]; F2 = F[keep]; mm = feldnetz(P2, normalen(P2, F2) * 0.6 + NN * 0.4, F2, 'moos', sk('moos'), np.zeros((len(P2), 1)))[0]; mm.C = rampe(moos, 0.45 + 0.30 * mm.N[:, 1] + 0.35 * rauschen(mm.P, 6 / gr, seed + 8, 2)); m.C = np.clip(C, 0, 1); return (m.stoff(mat) + mm.stoff(mat))
    m.C = np.clip(C, 0, 1); return m.stoff(mat)


def _teilen(P, N, X, F, lang):
    """Dreiecke mit Kanten über lang halbieren (längste Kante zuerst), Merkmale X laufen mit."""
    for _ in range(14):
        E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); e, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.reshape(-1); l = np.linalg.norm(P[e[:, 0]] - P[e[:, 1]], axis=1); L3 = l[inv].reshape(3, -1); lg = np.argmax(L3, 0); mx = L3.max(0); sel = mx > lang
        if not sel.any(): break
        ziel = np.zeros(len(e), bool); ziel[inv.reshape(3, -1)[lg[sel], np.nonzero(sel)[0]]] = True; neu = np.full(len(e), -1); neu[ziel] = len(P) + np.arange(ziel.sum()); q = e[ziel]
        P = np.concatenate([P, (P[q[:, 0]] + P[q[:, 1]]) / 2]); N = np.concatenate([N, norm(N[q[:, 0]] + N[q[:, 1]])]); X = np.concatenate([X, (X[q[:, 0]] + X[q[:, 1]]) / 2]); M3 = neu[inv].reshape(3, -1); G = []
        for t in range(3):   # je Durchgang nur eine Kante je Dreieck teilen, der Rest folgt im nächsten
            pass
        zahl = (M3 >= 0).sum(0); G.append(F[zahl == 0]); w = np.argmax(np.where(M3 >= 0, L3, -1), 0); T = np.nonzero(zahl > 0)[0]; wt = w[T]; A, B, C = F[T, wt], F[T, (wt + 1) % 3], F[T, (wt + 2) % 3]; m = M3[wt, T]; G += [np.stack([A, m, C], 1), np.stack([m, B, C], 1)]; rest = zahl > 1
        F = np.concatenate(G)
        if rest.any():   # hängende Ecken schließen: Dreiecke, deren andere Kanten geteilt wurden, weiter teilen
            for _ in range(2):
                K = {tuple(k): v for k, v in zip(map(tuple, np.sort(q, 1)), neu[ziel])}; E = np.stack([np.sort(F[:, [0, 1]], 1), np.sort(F[:, [1, 2]], 1), np.sort(F[:, [2, 0]], 1)]); M3 = np.array([[K.get((a, b), -1) for a, b in E[t]] for t in range(3)]); hat = (M3 >= 0).any(0)
                if not hat.any(): break
                w = np.argmax(M3 >= 0, 0); T = np.nonzero(hat)[0]; wt = w[T]; A, B, C = F[T, wt], F[T, (wt + 1) % 3], F[T, (wt + 2) % 3]; m = M3[wt, T]; F = np.concatenate([F[~hat], np.stack([A, m, C], 1), np.stack([m, B, C], 1)])
    return P, N, X, F


def _schneiden(P, N, X, F, s, wand=1.0):
    """An allen ganzzahligen Werten von X[:, s] / wand schneiden, damit gespiegelte Kacheln nicht verschmieren."""
    v = X[:, s] / wand
    for k in range(int(np.floor(v.min())) + 1, int(np.ceil(v.max()))):
        d = X[:, s] / wand - k; d = np.where(np.abs(d) < 1e-6, 0, d); D = d[F]; q = (D.min(1) < 0) & (D.max(1) > 0)
        if not q.any(): continue
        T = F[q]; D = D[q]; G = [F[~q]]; keys = {}; NP, NN, NX = [], [], []
        def pkt(a, b):
            key = (a, b) if a < b else (b, a)
            if key not in keys: t = d[a] / (d[a] - d[b]); keys[key] = len(P) + len(NP); NP.append(P[a] + (P[b] - P[a]) * t); NN.append(norm((N[a] + (N[b] - N[a]) * t)[None])[0]); NX.append(X[a] + (X[b] - X[a]) * t)
            return keys[key]
        neu = []
        for tri, dd in zip(T.tolist(), D.tolist()):
            oben, unten = [], []
            for i in range(3):
                a, b, da, db = tri[i], tri[(i + 1) % 3], dd[i], dd[(i + 1) % 3]
                if da >= 0: oben.append(a)
                if da <= 0: unten.append(a)
                if da * db < 0: p = pkt(a, b); oben.append(p); unten.append(p)
            for pol in (oben, unten): neu += [(pol[0], pol[i], pol[i + 1]) for i in range(1, len(pol) - 1)]
        P = np.concatenate([P, NP]); N = np.concatenate([N, NN]); X = np.concatenate([X, NX]); F = np.concatenate(G + [np.array(neu, int)])
    return P, N, X, F


def klotz(halb, seed=1, ecken=14, c='#9a9690', c2=None, fase=0.075, schief=0.30, schnitt=(0.74, 0.98), rau=0.022, stoff='stein', bahn=None, moos=None, mh=0.45, unten=None, hell=0.30, streu=0.10, moosdick=0.0, mat='atlas', flach=0.0, tief=-0.12):
    """Gemeißelter Fels: echte Bruchflächen (Schnitt von Ebenen) mit gefasten, hellen Kanten. Wenige Dreiecke, klare Form, unverzerrte Textur je Fläche.
    fase = Fasenbreite im Verhältnis zur Größe, bahn = Höhe einer Texturbahn in m (Vorgabe nach Größe),
    tief: Abschläge, die weiter nach unten zeigen, werden hochgeklappt, damit der Stein satt aufliegt (-2 = freier Brocken)."""
    from scipy.spatial import HalfspaceIntersection
    g = np.random.default_rng(seed); h = np.asarray(halb, float); gr = float(np.mean(h)); E = fib(ecken, g.uniform(0, TAU)) + g.normal(0, 0.42, (ecken, 3)); E[:, 1] = np.where(E[:, 1] < tief, np.abs(E[:, 1]) * 0.6, E[:, 1]); E = norm(E); Nn = np.concatenate([norm(np.concatenate([np.eye(3), -np.eye(3)]) + g.normal(0, schief * 0.5, (6, 3))), E]); H = np.r_[np.r_[h, h] * g.uniform(0.9, 1.02, 6), np.linalg.norm(E * h, axis=1) * g.uniform(*schnitt, ecken)]
    V = HalfspaceIntersection(np.c_[Nn, -H], np.zeros(3)).intersections; auf = np.abs(V @ Nn.T - H) < 1e-6 * max(1, gr) * 10; grp = np.arange(len(V)); nahe = np.linalg.norm(V[:, None] - V[None], axis=2) < 0.055 * gr
    for _ in range(8): grp = np.where(nahe, grp[None], 10 ** 9).min(1)   # dicht beieinanderliegende Ecken zusammenlegen, samt ihren Flächen
    gu, gi = np.unique(grp, return_inverse=True); gi = gi.reshape(-1); V = np.array([V[gi == q].mean(0) for q in range(len(gu))]); auf = np.array([auf[gi == q].any(0) for q in range(len(gu))]); fl = []; um = [[] for _ in V]; P, NO, KA, FA = [], [], [], []; e = fase * gr * (0.02 if fern() else 1)
    for k, (n, hh) in enumerate(zip(Nn, H)):
        i = np.nonzero(auf[:, k])[0]
        if len(i) < 3: continue
        t = norm(np.cross([0, 1, 0] if abs(n[1]) < 0.9 else [1, 0, 0], n)[None])[0]; b = np.cross(n, t); m = V[i].mean(0); i = i[np.argsort(np.arctan2((V[i] - m) @ b, (V[i] - m) @ t))]; Q = V[i]; j = np.roll(Q, -1, 0); kn = np.linalg.norm(np.cross(j - Q, m - Q), axis=1) / (np.linalg.norm(j - Q, axis=1) + 1e-9); f = max(0.42, 1 - e / max(1e-6, kn.min())) if not fern() else 1.0; a = len(P)
        for q, ii in enumerate(i): P.append(m + (Q[q] - m) * f); NO.append(n); KA.append(0.35); FA.append(k); um[ii].append((k, a + q))
        P.append(m + n * flach * gr); NO.append(n); KA.append(0.0); FA.append(k); fl.append((k, a, i, n, len(P) - 1))
    F, Fk = [], []
    for k, a, i, n, mi in fl:
        z = len(i)
        for q in range(z): F.append((mi, a + q, a + (q + 1) % z)); Fk.append(k)
    # Kanten: je gemeinsame Kante zweier Flächen ein Streifen mit heller Mittellinie, je Ecke ein Fächer
    kante = {}
    for k, a, i, n, mi in fl:
        for q in range(len(i)): kante.setdefault(tuple(sorted((i[q], i[(q + 1) % len(i)]))), []).append((k, a + q, a + (q + 1) % len(i), i[q]))
    mitte = nah(); P, NO, KA, FA = list(P), list(NO), list(KA), list(FA); neu = lambda p, n, w, k: (P.append(p), NO.append(n), KA.append(w), FA.append(k), len(P) - 1)[-1]; eck = {}
    for ii, l in enumerate(um):
        if len(l) < 2: continue
        idx = [q for _, q in l]; pm = np.mean([P[q] for q in idx], 0); nm = norm(np.sum([NO[q] for q in idx], 0)[None])[0]; pm = pm + (V[ii] - pm) * 0.42; eck[ii] = (pm, nm)
    for (i0, i1), l in kante.items():
        if len(l) != 2 or fern(): continue   # in der Ferne ohne Fasen
        (kA, a0, a1, st), (kB, b0, b1, _) = l; A0, A1 = a0, a1   # b läuft gegenläufig: b0 liegt bei a1
        n = norm((NO[A0] + NO[b0])[None])[0]; ea, eb = (i0, i1) if st == i0 else (i1, i0)
        if mitte and ea in eck and eb in eck:
            for k, X0, X1 in ((kA, a0, a1), (kB, b1, b0)):
                m0, m1 = neu(eck[ea][0], norm((eck[ea][1] + n)[None])[0], 1.0, k), neu(eck[eb][0], norm((eck[eb][1] + n)[None])[0], 1.0, k); F += [(X0, m0, m1), (X0, m1, X1)] if k == kA else [(X0, m1, m0), (X0, X1, m1)]; Fk += [k, k]
        else: x0, x1 = neu(P[b1], NO[b1], 0.7, kA), neu(P[b0], NO[b0], 0.7, kA); F += [(a0, x0, x1), (a0, x1, a1)]; Fk += [kA, kA]
    if not mitte and not fern():
        for ii, l in enumerate(um):
            if len(l) < 3: continue
            nm = eck[ii][1]; t = norm(np.cross([0.3, 1, 0.2], nm)[None])[0]; b = np.cross(nm, t); pm = np.mean([P[q] for _, q in l], 0); l = sorted(l, key=lambda q: np.arctan2((P[q[1]] - pm) @ b, (P[q[1]] - pm) @ t)); ix = [neu(P[q], NO[q], 0.7, l[0][0]) for _, q in l]
            F += [(ix[0], ix[q], ix[q + 1]) for q in range(1, len(ix) - 1)]; Fk += [l[0][0]] * (len(ix) - 2)
    P, NO, KA, F, Fk = np.array(P), np.array(NO), np.array(KA), np.array(F), np.array(Fk); w = np.einsum('ij,ij->i', np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), NO[F].sum(1)); F[w < 0] = F[w < 0][:, ::-1]; ok = np.abs(w) > 1e-9 * gr ** 2; F, Fk = F[ok], Fk[ok]
    # Textur je Fläche in ihrer eigenen Ebene
    hv = STREIFEN[stoff][3]; bahn = bahn or je(voll=max(0.24, min(0.62, gr * 0.5)), pc=max(0.24, min(0.8, gr * 0.6)), pcm=gr * 1.0, pcf=gr * 2.0, q=max(0.24, gr * 0.8), qm=gr * 1.4, qf=gr * 2.2); skal = hv / bahn; oU, oV = g.uniform(0, 9, len(Nn)), g.uniform(0, 9, len(Nn)); PP, NNo, XX, FF = [], [], [], []; o = 0
    for k in np.unique(Fk):
        f = F[Fk == k]; i, inv = np.unique(f, return_inverse=True); n = Nn[k]; t = norm(np.cross([0, 1, 0] if abs(n[1]) < 0.9 else [1, 0, 0], n)[None])[0]; b = np.cross(n, t); p = P[i]; PP.append(p); NNo.append(NO[i]); XX.append(np.c_[KA[i], p @ t + oU[k] * bahn, p @ b + (oV[k] + 40) * bahn]); FF.append(inv.reshape(-1, 3) + o); o += len(i)
    P, NO, X, F = np.concatenate(PP), np.concatenate(NNo), np.concatenate(XX), np.concatenate(FF)
    P, NO, X, F = _schneiden(P, NO, X, F, 2, bahn)
    if S.art in ('voll', 'pc'):
        P, NO, X, F = _teilen(P, NO, X, F, gr * je(voll=0.085, pc=0.42)); a = rauschen(P, 2.4 / gr, seed + 1, 3) * rau * gr; P = P + NO * a[:, None]
        if S.art == 'voll':
            u, inv = np.unique(np.round(P / gr * 4e3).astype(int), axis=0, return_inverse=True); inv = inv.reshape(-1); Z = np.zeros((len(u), 3)); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
            for q in range(3): np.add.at(Z, inv[F[:, q]], fn)
            NO = norm(NO * 0.45 + norm(Z)[inv] * 0.55)
    m = M(P, NO, uv(stoff, X[:, 1], X[:, 2], 0.0, skal), None, None, F); lo, hi = P[:, 1].min(), P[:, 1].max(); y = (P[:, 1] - lo) / max(1e-6, hi - lo); C = lin(c) if not c2 else lin(c) + (lin(c2) - lin(c)) * np.clip(0.5 + 0.8 * rauschen(P, 1.3 / gr, seed + 3, 2), 0, 1)[:, None]
    C = C * (1 + g.uniform(-streu, streu)) * (1 + hell * np.clip(X[:, 0], 0, 1) ** 1.5)[:, None] * (0.72 + 0.28 * np.clip(y * 2.2, 0, 1))[:, None] * (0.94 + 0.16 * np.clip(NO[:, 1], 0, 1))[:, None] * (1 + 0.07 * rauschen(P, 2.6 / gr, seed + 4, 2))[:, None]
    if moos:
        roh_ = lambda Q, Nq: np.clip((Nq[:, 1] - mh + 0.36 * rauschen(Q, 2.4 / gr, seed + 5, 2)) * 3.2, 0, 1); w = roh_(P, NO); b = np.clip((0.34 - y) * 2.6 + 0.4 * rauschen(P, 2.0 / gr, seed + 6, 2), 0, 0.75) * (unten or 0); w = np.maximum(w, b)[:, None]; mf = lambda Q, Nq: rampe(moos, 0.40 + 0.32 * Nq[:, 1] + 0.26 * rauschen(Q, 5 / gr, seed + 8, 2)); C = C * (1 - w) + mf(P, NO) * (0.8 if moosdick and not nah() else 1) * w
        if moosdick and nah():
            u, inv = np.unique(np.round(P / gr * 4e3).astype(int), axis=0, return_inverse=True); inv = inv.reshape(-1); Z = np.zeros((len(u), 3)); np.add.at(Z, inv, NO); Z = norm(Z); R = np.zeros((len(u), 3)); R[inv] = P; F2 = inv[F]; w2 = roh_(R, Z); F2 = F2[(w2[F2] > 0.25).all(1)]
            if len(F2):
                keep = (w2[inv[F]] > 0.25).all(1); dk = moosdick * gr * np.clip(w2 * 1.6 - 0.5, -0.3, 1); Q = (R + Z * (dk * (1 + 0.5 * rauschen(R, 7 / gr, seed + 9, 1)))[:, None])[inv]; i, iv = np.unique(F[keep], return_inverse=True)
                mm = M(Q[i], Z[inv][i], uv('moos', X[i, 1], X[i, 2], 0.0, STREIFEN['moos'][3] / bahn), None, None, iv.reshape(-1, 3)); mm.C = np.clip(mf(Q[i], Z[inv][i]) * 1.12, 0, 1); m.C = np.clip(C, 0, 1); return m.stoff(mat) + mm.stoff(mat)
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

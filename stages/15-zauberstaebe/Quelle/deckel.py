"""Offene Rohrenden schließen: sucht je Netz die Randschleifen und setzt auf runde, ebene Öffnungen einen Deckel (leicht eingezogen, im Stoff des Randes)."""
import numpy as np
from bau import M, MATS, TAU


def schleifen(m):
    """Geschlossene Randschleifen eines Netzes als Listen von Eckennummern (Laufsinn wie im angrenzenden Dreieck)."""
    if not len(m.F): return []
    _, inv = np.unique(np.round(m.P * 5e3).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); F = inv[m.F]; gut = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); F, R = F[gut], m.F[gut]
    a = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); ra = np.concatenate([R[:, [0, 1]], R[:, [1, 2]], R[:, [2, 0]]]); n = inv.max() + 1; k = np.minimum(a[:, 0], a[:, 1]) * n + np.maximum(a[:, 0], a[:, 1]); _, i, z = np.unique(k, return_index=True, return_counts=True); i = i[z == 1]
    nach = {}
    for e in i: nach.setdefault(int(a[e, 0]), []).append((int(a[e, 1]), int(ra[e, 0])))
    L = []
    while nach:
        s0 = next(iter(nach)); weg, p = [], s0
        while p in nach:
            q, r = nach[p].pop()
            if not nach[p]: del nach[p]
            weg.append(r); p = q
            if p == s0: break
        if p == s0 and len(weg) >= 4: L.append(np.array(weg))
    return L


def deckel(m, rmin=.012, offen=None, licht=(MATS.index('licht'),)):
    """Deckel für alle runden Öffnungen von m. offen(mitte, normale, radius) -> True lässt eine Öffnung frei (Glocken). Gibt (Deckelnetz, Liste) zurück."""
    aus, li = M(), []
    if not len(m.F): return aus, li
    fk = np.zeros(len(m.P), int); fk[m.F.ravel()] = np.repeat(m.K, 3)
    alle = [(L, P.mean(0), np.cross(P - P.mean(0), np.roll(P, -1, 0) - P.mean(0)).sum(0)) for L in schleifen(m) for P in [m.P[L]]]; mi = np.array([a[1] for a in alle]).reshape(-1, 3); fl = np.array([a[2] for a in alle]).reshape(-1, 3); gr = np.linalg.norm(fl, axis=1) + 1e-12
    for i, (L, c, _) in enumerate(alle):
        z = (np.linalg.norm(mi - c, axis=1) < .12 * np.sqrt(gr[i] / TAU)) & ((fl @ fl[i]) / (gr * gr[i]) < -.9) & (np.abs(gr / gr[i] - 1) < .12)   # Vorder- und Rückseite eines Blattes: kein Rohr
        if z.any(): continue
        P = m.P[L]; Q = np.roll(P, -1, 0); n = -np.cross(P - c, Q - c).sum(0) / 2; A = np.linalg.norm(n); u = np.linalg.norm(Q - P, axis=1).sum()
        if A < 1e-9 or fk[L[0]] in licht: continue
        n = n / A; r = np.sqrt(A / np.pi); eben = np.abs((P - c) @ n).max() / r; rund = 4 * np.pi * A / u ** 2
        if r < rmin or eben > .55 or rund < .45 or (offen and offen(c, n, r)): continue
        k = len(L); C = m.C[L]; g = m.G[L]; U = m.U[L]; um = U.mean(0); R, X, Y, Z, W, F = [], [], [], [], [], []
        for t, ein in ((1.0, 0.0), (.62, .05), (.25, .075)): R.append(c + (P - c) * t - n * r * ein); X.append(np.tile(n, (k, 1))); Y.append(um + (U - um) * t); Z.append(C * (1 - .10 * (1 - t))); W.append(g)
        R.append((c - n * r * .08)[None]); X.append(n[None]); Y.append(um[None]); Z.append(C.mean(0)[None] * .9); W.append(np.array([g.mean()])); j = np.arange(k); q = (j + 1) % k
        for a in (0, k): F += [np.stack([a + q, a + j, a + k + j], 1), np.stack([a + q, a + k + j, a + k + q], 1)]
        F.append(np.stack([2 * k + q, 2 * k + j, np.full(k, 3 * k)], 1)); F = np.concatenate(F); aus = aus + M(np.concatenate(R), np.concatenate(X), np.concatenate(Y), np.concatenate(Z), np.concatenate(W), F, np.full(len(F), fk[L[0]])); li.append((c.round(3).tolist(), n.round(2).tolist(), round(float(r), 3), k))
    return aus, li

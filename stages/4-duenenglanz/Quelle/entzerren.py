"""Gegen Schlieren: uv() spiegelt die Textur je Ecke am Streifenrand. Sind die Felder eines gedrehten Körpers breiter als ein Streifen, landen
benachbarte Ecken auf fast derselben Zeile und die Textur zieht sich zu Strichen. Zwei Mittel, beide ohne ein einziges zusätzliches Dreieck:
1. dreh() und rohr(): so viele Wiederholungen, dass jede Spiegelung auf eine Ecke fällt (dafür notfalls die ganze Textur etwas größer).
2. entzerren(): was danach noch gezogen ist, wird je Fläche eben neu abgewickelt."""
import numpy as np
import bau
from bau import M, S, TAU
ALT = {k: getattr(bau, k) for k in ('dreh', 'rohr')}; SCHRIFT = ('hiero', 'gold', 'borte', 'runen', 'mauer')


def _paare(rep, n):
    """Größte Zahl K ≤ rep, deren 2K Spiegelungen auf Ecken von n Feldern fallen; bei vier und mehr Feldern je Streifen stört es nicht."""
    if n >= 8 * rep: return rep
    for k in range(min(rep, n // 2), 0, -1):
        if n % (2 * k) == 0: return k
    return 0


def _mit(n, f):   # gerade Felderzahl, solange f läuft
    alt = bau.det; bau.det = lambda *a, **k: n
    try: return f()
    finally: bau.det = alt


def dreh(prof, n=32, stoff='nuss', c=None, g=0.0, hart=38, mod=None, laengs=True, skal=1.0, band=None, streu=0.06, hohl=False):
    k = dict(n=n, stoff=stoff, c=c, g=g, hart=hart, mod=mod, laengs=laengs, skal=skal, band=band, streu=streu, hohl=hohl)
    if band is not None or not laengs or stoff in SCHRIFT: return ALT['dreh'](prof, **k)
    nn = bau.det(n, 5 if S.spar else 6); nn += nn % 2; A = np.asarray(prof, float); hv = bau.STREIFEN[stoff][3]; umf = TAU * max(1e-3, A[:, 0].max()); r = max(1, round(umf / (2 * hv) * skal)); q = _paare(r, nn)
    if q and q != r: k['skal'] = q * 2 * hv / umf
    return _mit(nn, lambda: ALT['dreh'](prof, **k))


def rohr(pfad, r=0.01, n=10, stoff='metall', c=None, g=0.0, quer=None, dreh_=0.0, zu=True, geschlossen=False, up=None, skal=1.0, band=False, streu=0.05, runde=True):
    k = dict(r=r, n=n, stoff=stoff, c=c, g=g, quer=quer, dreh_=dreh_, zu=zu, geschlossen=geschlossen, up=up, skal=skal, band=band, streu=streu, runde=runde)
    if band or quer is not None or stoff in SCHRIFT: return ALT['rohr'](pfad, **k)
    nn = bau.det(n, 4); nn += nn % 2; m = float(np.mean([r(t) for t in np.linspace(0, 1, 9)])) if callable(r) else r; umf = TAU * m; hv = bau.STREIFEN[stoff][3]; z = round(umf * skal / (2 * hv)); q = _paare(z, nn) if z else 0
    if q and q != z: k['skal'] = q * 2 * hv / umf
    return _mit(nn, lambda: ALT['rohr'](pfad, **k))


def entzerren(m, grenze=5.0, eigen=()):
    """Gezogene Dreiecke (Verzerrung über grenze) paarweise eben neu abwickeln: U läuft weiter, V bekommt die wahre Breite; passt sie nicht in den Streifen, wird die Textur dort größer."""
    if not len(m.F): return m
    T = np.array(sorted({v for k, v in bau.STREIFEN.items() if k not in SCHRIFT})); y = m.U[m.F][:, :, 1].mean(1) * bau.TW; i = np.clip(np.searchsorted(T[:, 0], y, 'right') - 1, 0, len(T) - 1); y0, h, LU, HV = T[i].T; ok = (y >= y0) & (y <= y0 + h) & ~np.isin(m.K, list(eigen))
    a, b, c = (m.P[m.F[:, k]] for k in range(3)); e1, e2 = b - a, c - a; no = np.cross(e1, e2); A2 = np.linalg.norm(no, axis=1); ok &= A2 > 1e-9; J = np.flatnonzero(ok)
    if not len(J): return m
    e1, e2, no, y0, h, LU, HV = e1[J], e2[J], no[J] / A2[J, None], y0[J], h[J], LU[J], HV[J]; x = e1 / np.linalg.norm(e1, axis=1)[:, None]; z = np.cross(no, x); u = m.U[m.F[J]].copy(); w = np.stack([u[:, :, 0] * LU[:, None], (u[:, :, 1] * bau.TW - y0[:, None]) / h[:, None] * HV[:, None]], 2)
    D = np.stack([np.stack([(e1 * x).sum(1), (e1 * z).sum(1)], 1), np.stack([(e2 * x).sum(1), (e2 * z).sum(1)], 1)], 1); G = np.linalg.solve(D, np.stack([w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]], 1)); s = np.linalg.svd(G, compute_uv=False); gu = np.linalg.norm(G[:, :, 0], axis=1)
    bad = (s[:, 0] > grenze * s[:, 1]) & (gu > 1e-3) & (s[:, 0] > 0.05)
    if not bad.any(): return m
    B = np.flatnonzero(bad); f = m.F[J[B]]; R = G[B, 0, 0][:, None] * x[B] + G[B, 1, 0][:, None] * z[B]; R /= np.linalg.norm(R, axis=1)[:, None]; NN = no[B]; Q = np.round(m.P[f] * 1e5).astype(np.int64)
    # Paare über die längste gemeinsame Kante, wenn die Flächen fast eben zueinander liegen
    part = np.full(len(B), -1); K = {}
    for n in range(len(B)):
        q = [tuple(p) for p in Q[n]]; L = np.linalg.norm(m.P[f[n]] - m.P[np.roll(f[n], -1)], axis=1)
        for e in np.argsort(-L):
            k = frozenset((q[e], q[(e + 1) % 3])); o = K.get(k)
            if o is not None and part[o] < 0 and part[n] < 0 and NN[o] @ NN[n] > 0.9 and i[J[B[o]]] == i[J[B[n]]] and abs(R[o] @ R[n]) > 0.95: part[o] = n; part[n] = o
            K.setdefault(k, n)
    U = m.U.copy(); neuU = []; neuF = m.F.copy(); alt = []; z0 = len(m.P); fertig = np.zeros(len(B), bool)
    for n in range(len(B)):
        if fertig[n]: continue
        g = [n] if part[n] < 0 else [n, part[n]]; fertig[g] = True; e = np.unique(np.concatenate([f[q] for q in g])); P = m.P[e]; r = R[n]; t = np.cross(NN[n], r); jj = B[n]; W0 = P @ r; V = P @ t; br = np.ptp(V) / HV[jj]; sk = min(1.0, 0.98 / max(br, 1e-9)); vv = (V - V.min()) / HV[jj] * sk
        frei = 1 - vv.max(); vv = vv + frei * (((abs(V.mean()) * 7.31) + abs(W0.mean()) * 3.17) % 1.0); ue = m.U[e, 0]; du = (W0 - W0.mean()) / LU[jj] * sk * np.sign(np.median(gu[jj]) or 1); un = ue.mean() + du
        neuU.append(np.stack([un, (y0[jj] + 3 + vv * (h[jj] - 6)) / bau.TW], 1)); lage = {q: z0 + k for k, q in enumerate(e)}; z0 += len(e); alt.append(e)
        for q in g: neuF[J[B[q]]] = [lage[k] for k in f[q]]
    alt = np.concatenate(alt); neu = M(np.vstack([m.P, m.P[alt]]), np.vstack([m.N, m.N[alt]]), np.vstack([U, np.concatenate(neuU)]), np.vstack([m.C, m.C[alt]]), np.r_[m.G, m.G[alt]], neuF, m.K)
    use, inv = np.unique(neu.F, return_inverse=True); return M(neu.P[use], neu.N[use], neu.U[use], neu.C[use], neu.G[use], inv.reshape(-1, 3), neu.K)


def einhaengen():
    import ding, asset
    if getattr(bau, 'entzerrt', 0): return
    bau.entzerrt = 1; bau.dreh, bau.rohr = dreh, rohr; heil = ding.Ding.heilen
    def heilen(a, *x, **k):
        r = heil(a, *x, **k); eigen = [n for n, s in enumerate(bau.MATS) if not asset.STOFFE.get(s, {}).get('tex') or s in ('laub', 'gras')]; mach = lambda m: entzerren(m, eigen=eigen); a.fest = mach(a.fest)
        for L in (a.teile, a.tuecher, a.wiegt):
            for d in L: d['m'] = mach(d['m'])
        return r
    ding.Ding.heilen = heilen

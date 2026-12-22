"""Harte Teile für Kreaturen: geschlossene Blätter, Dornen, Klauen, Reife, geschliffene Steine, Bänder."""
import numpy as np
from ding import *
from bau import M, S, lin, spline, rohr, dreh, kugel, quader, platte, normalen, TAU, det, kristall, flaeche, _gitter
from natur import norm, FORMEN, streif, rampe
import teile
REG = {}
a3 = lambda v: np.asarray(v, float)


def wesen(name, de, art='Gegner'):
    def d(fn): REG[name] = dict(fn=fn, de=de, art=art); return fn
    return d


def basis(y, vorn=(0, 0, 1)):
    """Drehmatrix, die +y auf y und +z möglichst auf vorn legt."""
    y = norm(a3(y)); x = np.cross(y, a3(vorn)); x = norm(x) if np.linalg.norm(x) > 1e-3 else norm(np.cross(y, [0.31, 0.2, 0.9])); return np.stack([x, y, np.cross(x, y)], 1)
def richten(m, p, achse, vorn=(0, 0, 1)): return m.mat(basis(achse, vorn)).t(*p)


def blatt3(P, L, O, l, b, c0='#2f7a34', c1='#a8d850', form='spitz', nu=5, falz=0.20, haeng=0.25, dick=0.035, stoff='blatt', streu=0.10, zick=0.0):
    """Geschlossene Blätter: P Fuß, L Richtung, O Oberseite (je (n,3) oder (3,)), l Länge, b Breite."""
    P, L, O = (np.atleast_2d(a3(x)) for x in (P, L, O)); n = max(len(P), len(L), len(O)); P, L, O = (np.broadcast_to(x, (n, 3)) for x in (P, L, O)); l = np.broadcast_to(l, n).astype(float); b = np.broadcast_to(b, n).astype(float) / 2; L = norm(L); Y = np.cross(O, L); Y = norm(np.where(np.linalg.norm(Y, axis=1, keepdims=True) < 1e-3, np.cross(L, [[0.3, 0.9, 0.2]]), Y)); Z = np.cross(L, Y); w = FORMEN[form]; x = np.linspace(0, 1, nu + 1); W = w(x); W[-1] = 0; W[0] = max(W[0], 0.12) if form != 'rund' else 0.1; W = W * (1 + zick * np.where(np.arange(nu + 1) % 2 == 1, 1, -1)) if zick else W; out = M()
    for i in range(n):
        z = -haeng * x ** 2 * l[i]; mi = P[i] + L[i] * (x * l[i])[:, None] + Z[i] * z[:, None]; s = Y[i] * (W * b[i])[:, None] + Z[i] * (falz * W * b[i])[:, None]; t = Y[i] * (-W * b[i])[:, None] + Z[i] * (falz * W * b[i])[:, None]; d = Z[i] * (dick * l[i] * np.sin(np.pi * np.clip(x * 0.9 + 0.1, 0, 1)) + 0.004 * l[i])[:, None]; k = nu + 1; kn = int(S.rng.integers(0, 8)); f = 1 + S.rng.uniform(-streu, streu)
        for sg in (1, -1):
            V = np.stack([mi + s, mi + d * sg, mi + t], 1); F = []
            for a in range(nu):
                for q in range(2): A, B, C_, D = a * 3 + q, a * 3 + q + 1, (a + 1) * 3 + q, (a + 1) * 3 + q + 1; F += [(A, B, C_), (B, D, C_)] if a < nu - 1 else [(A, B, a * 3 + 4)]
            V = V.reshape(-1, 3); F = np.array(F); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); um = fn @ Z[i] * sg < 0; F[um] = F[um][:, ::-1]; N = np.zeros_like(V); fn[um] *= -1
            for c in range(3): np.add.at(N, F[:, c], fn)
            N = norm(N + 1e-12 * Z[i] * sg); X = np.repeat(x, 3); vq = np.tile([1.0, 0.5, 0.0], k); U = streif(stoff, (kn + 0.03 + 0.94 * X) / 8, vq); C = (lin(c0) * (1 - X[:, None]) + lin(c1) * X[:, None]) * f * np.where(vq == 0.5, 1.10, 0.95)[:, None] * (0.80 if sg < 0 else 1); out = out + M(V, N, U, np.clip(C, 0, 1), np.zeros(len(V)), F)
    return out


def dorn(p, q, r, c0='#3a2030', c1='#e8c890', bieg=(0, 0, 0), n=7, seg=5, stoff='rinde', ab=0.75, spitz=0.04):
    """Gebogener Dorn, Horn, Kralle oder Zahn von p nach q."""
    p, q = a3(p), a3(q); t = np.linspace(0, 1, seg + 1)[:, None]; A = p * (1 - t) + q * t + a3(bieg) * np.linalg.norm(q - p) * 4 * t * (1 - t); m = rohr(A, lambda k: r * max(spitz, (1 - k) ** ab), n / S.q, stoff, '#ffffff', streu=0.04); k = np.clip(((m.P - p) @ (q - p)) / ((q - p) @ (q - p)), 0, 1)[:, None]; m.C = m.C * (lin(c0) * (1 - k ** 1.2) + lin(c1) * k ** 1.2); return m


def reif(p, achse, R, h, d, c='#e8b04a', n=16, sz=1.0, stoff='metall', wulst=True, vorn=(0, 0, 1)):
    """Reif oder Band um ein Bein: Radius R (Tiefe R·sz), Höhe h, Dicke d."""
    pr = [(R * 0.9, -h / 2), (R + d * 0.8, -h / 2), (R + d, -h * 0.32), (R + d * (0.55 if wulst else 1.0), -h * 0.16), (R + d * (0.55 if wulst else 1.0), h * 0.16), (R + d, h * 0.32), (R + d * 0.8, h / 2), (R * 0.9, h / 2)] if wulst else [(R * 0.9, -h / 2), (R + d, -h * 0.40), (R + d, h * 0.40), (R * 0.9, h / 2)]
    return richten(dreh(pr[::-1], n / S.q, stoff, c, 0.0, hart=50).s_(1, 1, sz), p, achse, vorn)


def stein(p, normale, oben, b, h, d, c='#7fe8f0', fassung=None, fd=0.35, tief=0.3):
    """Geschliffener Rautenstein (optional mit Fassung), Vorderseite normale."""
    n = norm(a3(normale)); o = a3(oben); o = norm(o - n * (o @ n)); x = np.cross(o, n); A = np.stack([x, o, n], 1); R = np.array([[b, 0, 0], [b * 0.5, h * 0.5, 0], [0, h, 0], [-b * 0.5, h * 0.5, 0], [-b, 0, 0], [-b * 0.5, -h * 0.5, 0], [0, -h, 0], [b * 0.5, -h * 0.5, 0]]); I = R * 0.48 + [0, 0, d]; T = []
    for i in range(8): j = (i + 1) % 8; T += [(R[i], R[j], I[i]), (R[j], I[j], I[i]), (I[i], I[j], [0, 0, d * 1.04])]
    V = a3(T).reshape(-1, 3); fn = norm(np.cross(V[1::3] - V[0::3], V[2::3] - V[0::3])); hell = np.repeat(0.72 + 0.42 * np.clip(fn @ norm(a3([0.4, 0.75, 0.5])), -0.3, 1), 3); m = M(V, np.repeat(fn, 3, 0), np.tile(streif('weiss', 0.1, 0.5), (len(V), 1)), np.clip(hell[:, None] * lin(c), 0, 1), np.zeros(len(V)), np.arange(len(V)).reshape(-1, 3)); g = M()
    if fassung:
        a = R * (1 + fd); q = [np.c_[a[:, :2], np.full(8, -d * tief)], np.c_[a[:, :2] * 0.985, np.full(8, d * 0.45)], np.c_[R[:, :2] * 1.02, np.full(8, d * 0.62)], np.c_[R[:, :2] * 0.96, np.full(8, d * 0.05)]]; T = []
        for u, v in zip(q[:-1], q[1:]):
            for i in range(8): j = (i + 1) % 8; T += [(u[i], u[j], v[i]), (u[j], v[j], v[i])]
        V = a3(T).reshape(-1, 3); fn = norm(np.cross(V[1::3] - V[0::3], V[2::3] - V[0::3])); um = (fn * (V[0::3] * [1, 1, 0] + [0, 0, 0.3 * d])).sum(1) < 0; um[-16:] = False; F = np.arange(len(V)).reshape(-1, 3); g = M(V, np.repeat(fn, 3, 0), bau.uv('metall', V[:, 0] + V[:, 1], V[:, 2]), np.tile(lin(fassung), (len(V), 1)), np.zeros(len(V)), F).mat(A).t(*p)
    return m.mat(A).t(*p), g


def kugelteil(p, r, c, n=14, stoff='weiss'): r = a3(r) if np.ndim(r) else a3([r, r, r]); return kugel(1.0, n / S.q, stoff, c).s_(*r).t(*p)
def maske(x, a, b): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def misch(C, c, m): m = np.asarray(m, float).reshape(-1, 1); return C * (1 - m) + (lin(c) if isinstance(c, str) else c) * m


def skelett(name, L, box):
    """Eigenes Skelett für eine neue Kreatur: L = [(Knochen, Eltern, (x, y, z) in der Welt), …]. Rückgabe: Pfad für Wesen(…, alt=…)."""
    import json, os, tempfile; P = {n: a3(p) for n, _, p in L}; K = [dict(name=n, eltern=e, t=list(map(float, P[n] - (P[e] if e else 0)))) for n, e, _ in L]
    f = os.path.join(tempfile.gettempdir(), f'skelett_{name}_{os.getpid()}.json'); json.dump(dict(knochen=K, clips={}, box=box), open(f, 'w')); return f


def zotteln(w, g, P, D, l, b, c0, c1, kn, auf=0.45, form='lanze', nu=3, stoff='halm', falz=0.35, haeng=0.22, dick=0.05, tief=0.012):
    """Fellbüschel, die wirklich auf der Oberfläche der Gruppe sitzen: P Ausgangspunkte (werden auf die Haut gezogen), D Wuchsrichtung, auf = wie weit sie abstehen, kn = Knochen oder Funktion (Punkt) -> Knochen."""
    g.fertig(); P = np.atleast_2d(a3(P)).copy(); D = np.broadcast_to(np.atleast_2d(a3(D)), P.shape); l = np.broadcast_to(l, len(P)); b = np.broadcast_to(b, len(P)); auf = np.broadcast_to(auf, len(P)); Q, N = g.drauf(P, 0.006, 14)
    for i in range(len(P)): n = N[i]; d = D[i] - n * (D[i] @ n); d = norm(norm(d) + n * auf[i]); c = c1 if isinstance(c1, str) else c1[i % len(c1)]; w.teil(blatt3(Q[i] - n * tief, d, n, float(l[i]), float(b[i]), c0, c, form, nu, falz, haeng, dick, stoff), kn(Q[i]) if callable(kn) else kn)
    return Q, N


def tuch(fn, gew, nu=16, nv=24, dick=.010, stoff='samt', kachel=(.9, 1.6)):
    """Stoffbahn aus einem Guss (Umhang, Schurz, Banner): fn(u, v) -> Punkte (u hinab, v quer, je 0…1), gew(u, v) -> {Knochen: Gewicht}. Rückgabe: Netz, Gewichtsfunktion, Lage (u, v) auf dem Tuch."""
    import bau; from scipy.spatial import cKDTree
    U, V = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing='ij'); X = np.asarray(fn(U, V), float); du, dv = np.gradient(X, axis=0), np.gradient(X, axis=1); N = norm(np.cross(du, dv) + 1e-12); i = np.arange(U.size).reshape(U.shape); a, b, c, d = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel(); F = np.r_[np.c_[a, b, c], np.c_[a, c, d]]; r = np.minimum(np.minimum(U, 1 - U) * nu, np.minimum(V, 1 - V) * nv); k = np.clip(r, 0, 1)[..., None]
    P = np.concatenate([(X + N * dick / 2 * k).reshape(-1, 3), (X - N * dick / 2 * k).reshape(-1, 3)]); m = M(P, np.concatenate([N.reshape(-1, 3), -N.reshape(-1, 3)]), np.tile(bau.uv(stoff, (U * kachel[0]).ravel(), (V * .05).ravel(), .1), (2, 1)), np.ones((len(P), 3)), np.zeros(len(P)), np.concatenate([F, F[:, ::-1] + U.size]))
    W = gew(U.ravel(), V.ravel()); kn = list(W); A = np.tile(np.stack([W[b] for b in kn] + [U.ravel(), V.ravel()], 1), (2, 1)); T = cKDTree(P)
    def an(Q): e, j = T.query(Q, k=4); w = 1 / (e + 1e-5) ** 2; w /= w.sum(1, keepdims=True); return np.einsum('nk,nkj->nj', w, A[j])
    return m, lambda Q: {b: x for b, x in zip(kn, an(Q).T)}, lambda Q: an(Q)[:, -2:]

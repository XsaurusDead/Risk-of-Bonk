"""Netzteile mit eigenen Flächenkoordinaten: Hörner, Krallen, Zähne, Rückenplatten, Klingen, Augen, Flughaut.
Jedes Teil: V (Ecken), T (Dreiecke), N (Normalen), P (Lage auf dem Teil: u längs 0..1, v quer/rundum 0..1), art, dazu Gewichte W als Liste (Knochen, Wert je Ecke)."""
import numpy as np
from kern import *


class Teil:
    def __init__(self, V, T, N, P, art, W=None, nr=0, fl=None): self.V, self.T, self.N, self.P, self.art, self.W, self.nr, self.fl = V, T, N, P, art, W or {}, nr, fl
    def spiegel(self):
        W = {(k[:-1] + 'R' if k.endswith('L') else k): v.copy() for k, v in self.W.items()}; return Teil(self.V * [-1, 1, 1], self.T[:, ::-1].copy(), self.N * [-1, 1, 1], self.P.copy(), self.art, W, self.nr, self.fl)
    def an(self, knochen): self.W = {knochen: np.ones(len(self.V))}; return self


def normalen(V, T):
    n = np.zeros_like(V); f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    for k in range(3): np.add.at(n, T[:, k], f)
    return unit(n)


def raster_t(nu, nv, um=False):
    """Dreiecke eines Rasters nu x nv Punkte (Zeile = u). um: v ist geschlossen (letzte Spalte liegt auf der ersten, eigene Ecken)."""
    i = np.arange(nu * nv).reshape(nu, nv); a, b, c, d = i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]; return np.r_[np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)]


def bahn(pts, n):
    """Glatte Kurve durch die Punkte: Lage und Rahmen (Tangente, zwei Querrichtungen ohne Verwindung)."""
    from scipy.interpolate import CubicSpline
    p = np.array(pts, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; c = CubicSpline(l, p) if len(p) > 2 else (lambda s, k=0: np.outer(s / l[-1], p[1] - p[0]) + p[0] if k == 0 else np.tile((p[1] - p[0]) / l[-1], (len(s), 1)))
    s = np.linspace(0, l[-1], n) if np.ndim(n) == 0 else np.asarray(n) * l[-1]; C = c(s); t = unit(c(s, 1)); a = np.zeros_like(C); h = np.array([0, 1.0, 0]) if abs(t[0, 1]) < .9 else np.array([0, 0, 1.0]); a[0] = unit(h - t[0] * (h @ t[0]))
    for i in range(1, len(C)): v = a[i - 1] - t[i] * (a[i - 1] @ t[i]); a[i] = unit(v)
    return C, t, a, np.cross(t, a), l[-1]


def horn(pts, r, nu=40, nv=20, ringe=0, tief=0.0, spitz=1.0, flach=1.0, riefen=0, rtief=0.0, art='horn', nr=0, wulst=0.0, quer=None):
    """Horn, Kralle, Zahn oder Stachel entlang einer Kurve. ringe: Wachstumsringe, riefen: Längsrillen, flach: Verhältnis der Querachsen, quer: Richtung der breiten Achse."""
    u = 1 - (1 - np.linspace(0, 1, nu)) ** 1.35; C, t, a, b, L = bahn(pts, u)
    if quer is not None: q = np.asarray(quer, float); a = unit(q - t * (t @ q)[:, None]); b = np.cross(t, a)
    v = np.linspace(0, 2 * np.pi, nv + 1); prof = r * (1 - u ** spitz) ** (1 / max(1.0, spitz)) * 1.0; prof = np.maximum(prof, r * .012); prof = prof * (1 + wulst * np.exp(-(u / .06) ** 2))
    R = prof[:, None] * (1 + tief * np.sin(u[:, None] * ringe * 2 * np.pi) * (1 - u[:, None]) - rtief * np.abs(np.sin(v[None] * riefen / 2)) ** .6 if riefen else 1 + tief * np.sin(u[:, None] * ringe * 2 * np.pi) * (1 - u[:, None]))
    V = C[:, None] + a[:, None] * (np.cos(v)[None, :, None] * R[..., None]) + b[:, None] * (np.sin(v)[None, :, None] * R[..., None] * flach); T = raster_t(nu, nv + 1); V = V.reshape(-1, 3); T = T[:, ::-1] if False else T
    N = normalen(V, T); g = N.reshape(nu, nv + 1, 3); m = unit(g[:, 0] + g[:, -1]); g[:, 0] = g[:, -1] = m; g[-1] = t[-1]; N = g.reshape(-1, 3)
    if ((V - np.repeat(C, nv + 1, 0)) * N).sum() < 0: T = T[:, ::-1].copy(); N = -N; N.reshape(nu, nv + 1, 3)[-1] = t[-1]
    P = np.stack([np.repeat(u, nv + 1), np.tile(v / (2 * np.pi), nu)], 1); return Teil(V, T, N, P, art, nr=nr, fl=(L, 2 * np.pi * r))


def klinge(umriss, dicke, ort, laengs, hoch, nu=14, nv=9, art='platte', nr=0, zacken=0.0, saat=1, biegung=0.0):
    """Flache Platte mit scharfer Kante (Rückenstachel, Schwanzklinge). umriss(u) -> (vorn, hinten) quer zur Höhe u 0..1, in Metern längs; hoch: Höhenrichtung mal Höhe.
    Querschnitt: in der Mitte dick, zu den Rändern scharf, gebrochene Facetten wie Obsidian."""
    r = np.random.default_rng(saat); hoch = np.asarray(hoch, float); H = np.linalg.norm(hoch); hh = hoch / H; l = unit(np.asarray(laengs, float)); q = np.cross(hh, l); u = np.linspace(0, 1, nu); w = np.linspace(-1, 1, nv); Vs = []; Ps = []; Ts = []; o = 0
    vo, hi = np.array([umriss(x) for x in u]).T; j = r.normal(0, zacken, (nu, 2)); j[0] = 0; vo = vo + j[:, 0] * np.sin(u * np.pi); hi = hi + j[:, 1] * np.sin(u * np.pi); f = r.normal(0, .10, (nu, nv))
    for s in (1, -1):
        m = (vo[:, None] + hi[:, None]) / 2 + (hi - vo)[:, None] / 2 * w[None]; d = dicke * (1 - np.abs(w[None]) ** 1.4) * (1 - u[:, None] ** 2.2) * (1 + f); y = u[:, None] * H * np.ones_like(m); b = biegung * u[:, None] ** 2 * H
        V = np.asarray(ort, float) + l * m[..., None] + hh * y[..., None] + q * (s * d + b)[..., None]; T = raster_t(nu, nv); Vs.append(V.reshape(-1, 3)); Ts.append((T if s > 0 else T[:, ::-1]) + o); Ps.append(np.stack([np.repeat(u, nv), np.tile((w + 1) / 2, nu) * .5 + (0 if s > 0 else .5)], 1)); o += nu * nv
    V, T, P = np.concatenate(Vs), np.concatenate(Ts), np.concatenate(Ps); n = normalen(V, T); k = nu * nv
    if (n[:k] @ q).mean() < 0: T = T[:, ::-1].copy(); n = -n
    return Teil(V, T, n, P, art, nr=nr, fl=(H, max(hi - vo)))


def kugel(c, r, nu=20, nv=28, art='auge', vorn=(0, 0, 1), nr=0):
    """Kugel, u von vorn (0) nach hinten (1), v rundum."""
    f = unit(np.asarray(vorn, float)); a = unit(np.cross([0, 1, 0], f)); b = np.cross(f, a); u = np.linspace(0, 1, nu) ** (1.5 if art == 'auge' else 1); v = np.linspace(0, 2 * np.pi, nv + 1); s, k = np.sin(u * np.pi), np.cos(u * np.pi)
    N = k[:, None, None] * f + s[:, None, None] * (np.cos(v)[None, :, None] * a + np.sin(v)[None, :, None] * b); N = N.reshape(-1, 3); T = raster_t(nu, nv + 1); V = N * r + np.asarray(c, float)
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    if (fn * N[T[:, 0]]).sum() < 0: T = T[:, ::-1].copy()
    return Teil(V, T, N, np.stack([np.sqrt(np.repeat(u, nv + 1)) if art == 'auge' else np.repeat(u, nv + 1), np.tile(v / (2 * np.pi), nu)], 1), art, nr=nr, fl=(np.pi * r, 2 * np.pi * r))


def schild(feld, c, lauf, l, b, dick, nu=9, nv=7, heb=0.5, kiel=0.35, spitz=1.8, art='schild', nr=0, ein=0.02):
    """Panzerschild, das sich an die Körperoberfläche schmiegt: Mitte c, Laufrichtung (nach hinten), halbe Länge l, halbe Breite b. Hinten angehoben, mit Kiel und dicker Kante."""
    c = feld.auf(np.array([c], float))[0]; n = feld.normal(c[None])[0]; t = unit(np.asarray(lauf, float) - n * (np.asarray(lauf, float) @ n)); q = np.cross(n, t); u = np.linspace(-1, 1, nu); w = np.linspace(-1, 1, nv); U, W = np.meshgrid(u, w, indexing='ij')
    br = np.where(U < 0, np.sqrt(np.clip(1 - (U * .82) ** 2 * 1.0, 0.05, 1)) , (1 - np.clip(U, 0, 1) ** spitz) ** (1 / spitz) * 1.0); br = np.maximum(br, .02); X = W * br
    Q = c + t * (U * l)[..., None] + q * (X * b)[..., None]; Q = Q.reshape(-1, 3); O = feld.auf(Q, 5); NO = feld.normal(O); e = 1 - np.abs(W) ** 3.0; h = (dick * (.35 + heb * (U + 1) / 2) * (.35 + .65 * e) + dick * kiel * np.clip(1 - np.abs(X) * 3.2, 0, 1) * (1 - .3 * np.abs(U))) * np.where(U <= -1 + 1e-9, .1, 1)
    oben = O + NO * h.reshape(-1, 1) + t * (np.maximum(U, 0) ** 2 * l * .12).reshape(-1, 1); unten = O - NO * ein; T = raster_t(nu, nv); m = nu * nv; i = np.arange(m).reshape(nu, nv); rand = np.r_[i[0, :], i[1:, -1], i[-1, -2::-1], i[-2:0:-1, 0]]
    # Rand: eigene Ecken, damit die Kante scharf bleibt
    k = len(rand); V = np.r_[oben, oben[rand], unten[rand]]; T1 = []
    for j in range(k): a, d = m + j, m + (j + 1) % k; T1 += [[a, a + k, d], [d, a + k, d + k]]
    T = np.r_[T, np.array(T1)]; N = normalen(V, T); f = np.cross(V[T[:m, 1]] - V[T[:m, 0]], V[T[:m, 2]] - V[T[:m, 0]])
    if (f @ n).sum() < 0: T = T[:, ::-1].copy(); N = -N
    P = np.stack([(U.ravel() + 1) / 2, (W.ravel() + 1) / 2], 1); P = np.r_[P, P[rand], P[rand]]; return Teil(V, T, N, P, art, nr=nr, fl=(2 * l, 2 * b))


def verbinden(teile):
    """Alle Teile eines Stoffs zu einem Netz; Rückgabe: V, T, N, P, Nummer des Teils je Ecke."""
    o = 0; V, T, N, P, I = [], [], [], [], []
    for i, t in enumerate(teile): V.append(t.V); T.append(t.T + o); N.append(t.N); P.append(t.P); I.append(np.full(len(t.V), i)); o += len(t.V)
    return map(np.concatenate, (V, T, N, P, I))

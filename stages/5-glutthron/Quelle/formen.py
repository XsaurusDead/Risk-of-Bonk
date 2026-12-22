"""Eigene Formen des Höllenschlunds (ergänzt die Werkstatt): Basaltsäulen, Zacken aus Vulkanglas, Glutadern, geschmiedete Bänder, Ketten, Hörner,
Feuerzungen und gemeißelte Drachenköpfe. Alles kennt die Stufen voll / pc / pcm / pcf / q / qm / qf (ding.je)."""
import os, hashlib
import numpy as np
from teile import *
from natur import *
from gestein import *
from gestein import _schneiden
import bau, ding
from bau import S, M, lin, TAU, spline, uv, normalen, pingpong
from ding import je, nah, fern, mittel

# ---------------------------------------------------------------- Farben
BAS = ('#857a7f', '#71676c', '#988a8c', '#7a6e76'); BASD = '#4a4145'; BASH = '#b3a4a2'
FE, FED, FEH = '#4a454e', '#29262c', '#8d8792'            # geschmiedetes Eisen: Grund, Tiefe, blanke Kante
AU, AUD, AUH = '#e8a838', '#a8641c', '#ffdc7c'            # Goldrand
OBS = '#6d5f7c'; ROT, ROTD = '#a3171b', '#5a0b12'; BEIN, BEIND = '#e8d6b0', '#9a7a52'; HORN = ('#2a1a18', '#5c3a2a', '#b98a58', '#f0d6a0')
HELL, MITT, GLUT = '#fff0a0', '#ff9a2c', '#ff5a14'


def g_(seed): return np.random.default_rng(seed)
def sk(stoff, b): return bau.STREIFEN[stoff][3] / b                     # Maßstab, bei dem eine Texturbahn b Meter breit ist
def bahnuv(stoff, u, t, b, u0=0.0):
    """t in Bahnen (0..1 = einmal über den Streifen, darüber gespiegelt), Bahn b Meter breit."""
    return uv(stoff, u, np.asarray(t) * b, u0, sk(stoff, b))
def netz(P, N, U, F, C=None, mat='atlas'): m = M(np.asarray(P, float), np.asarray(N, float), np.asarray(U, float), C, None, np.asarray(F, int)); return m.stoff(mat)
def gitter(a, b): i = np.arange(a * b).reshape(a, b); A, B, C, D = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel(); return np.concatenate([np.stack([A, B, C], 1), np.stack([A, C, D], 1)])
def richten(m):
    """Umlaufsinn nach den Normalen."""
    fn = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); w = np.einsum('ij,ij->i', fn, m.N[m.F].sum(1)); m.F[w < 0] = m.F[w < 0][:, ::-1]; ok = np.linalg.norm(fn, axis=1) > 1e-12; m.F, m.K = m.F[ok], m.K[ok]; return m
def tonen(m, fn): m = m.kopie(); m.C = np.clip(m.C * fn(m.P, m.N), 0, 1); return m
def hart(m):
    """Jede Fläche eben schattiert (Kristall, Vulkanglas)."""
    P = m.P[m.F].reshape(-1, 3); fn = np.cross(P[1::3] - P[0::3], P[2::3] - P[0::3]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12); i = m.F.ravel(); return M(P, np.repeat(fn, 3, 0), m.U[i], m.C[i], m.G[i], np.arange(len(P)).reshape(-1, 3), m.K.copy())


# ---------------------------------------------------------------- Basaltsäule
def saeule(h, r, n=6, seed=1, c=None, kopf='flach', kipp=0.0, fuss=0.0, unten=False, jit=0.13, y0=0.0, hell=0.55, fugen=True, stoff='basalt', dunkel=0.45, vieleck=None, fein=1.0):
    """Säule mit gefasten Kanten, Querfugen (jede Trommel leicht versetzt), abgeplatzten Kanten und gebrochenem Kopf. kopf: flach, bruch, schraeg, spitz. Steht auf y0, wird nach oben h hoch."""
    g = g_(seed); c = c or BAS[seed % 4]; a = (np.arange(n) + g.uniform(-jit, jit, n) * 1.6) * TAU / n + g.uniform(0, TAU); R = r * (1 + g.uniform(-jit, jit, n)); E = np.stack([np.cos(a) * R, np.sin(a) * R], 1) if vieleck is None else np.asarray(vieleck, float); n = len(E)
    fas = je(voll=0.11, pc=0.10, pcm=0, q=0, qm=0) * r; ks = max(1, int(round(je(voll=4, pc=1, q=1) * fein))); ecke = je(voll=3, pc=1, pcm=0, q=0); Q, NQ, KA, T, B = [], [], [], [], []; nr = 0.0
    for i in range(n):   # Umriss: je Kante die gefaste Ecke, dann die Fläche
        p, vor, nach = E[i], E[i - 1], E[(i + 1) % n]; d0 = p - vor; d0 /= np.linalg.norm(d0); d1 = nach - p; L = np.linalg.norm(d1); d1 /= L; n0, n1 = np.array([d0[1], -d0[0]]), np.array([d1[1], -d1[0]]); a0, a1 = p - d0 * fas, p + d1 * fas
        if ecke:
            for t in np.linspace(0, 1, ecke + 2)[1 if ecke > 1 else 0:-1]: q = (1 - t) ** 2 * a0 + 2 * t * (1 - t) * p + t * t * a1; Q.append(q); NQ.append(n0 * (1 - t) + n1 * t); KA.append(1 - abs(2 * t - 1) * (0.0 if ecke == 1 else 1)); T.append(nr); B.append(0)
        ende = nach - d1 * fas; b = max(1, int(round(L / 0.42)))
        for t in np.linspace(0, 1, ks * (b if ks > 1 or b > 1 else 1) + 1): Q.append(a1 + (ende - a1) * t); NQ.append(n1); KA.append(0.0 if ecke else 0.5 * abs(2 * t - 1)); T.append(nr + t * b); B.append(L)
        nr += b + (1 if b % 2 else 0) + g.integers(0, 3) * 2
    Q, NQ, KA, T = np.array(Q), norm(np.array(NQ)), np.array(KA), np.array(T); Q = np.vstack([Q, Q[:1]]); NQ = np.vstack([NQ, NQ[:1]]); KA = np.r_[KA, KA[0]]; T = np.r_[T, T[-1]]; k = len(Q)
    # Höhenlinien: Trommeln zwischen den Fugen
    fu = []; y = 0.0
    if fugen and S.art in ('voll', 'pc') and h > 0.7 * r:
        while True:
            y += g.uniform(0.55, 1.35) * max(0.28, r * 1.05)
            if y > h - 0.25 * r: break
            fu.append(y)
    if S.art == 'pc' and len(fu) > 3: fu = fu[::2]
    e = min(0.035 * r + 0.006, 0.05); dy = je(voll=max(0.07, r * 0.30), pc=9, q=9) / fein; ys, ein, tr = [0.0], [0.0], [0]; st = 0
    for f in fu + [None]:
        oben = (h if f is None else f - e); z = max(1, int((oben - ys[-1]) / dy)); ys += list(np.linspace(ys[-1], oben, z + 1)[1:]); ein += [0.0] * z; tr += [st] * z
        if f is not None:
            if S.art == 'voll': ys += [f, f, f + e]; ein += [e * 1.3, e * 1.3, 0.0]; tr += [st, st + 1, st + 1]
            else: ys += [f + e]; ein += [0.0]; tr += [st + 1]
            st += 1
    ys, ein, tr = np.array(ys), np.array(ein), np.array(tr); ver = np.vstack([[0, 0], np.cumsum(g.normal(0, 0.016 * r, (st + 1, 2)), 0)]); gro = 1 + g.normal(0, 0.012, st + 1); kn = kipp * np.array([np.cos(1.7 * seed), np.sin(1.7 * seed)]); m = len(ys); w = 1 + fuss * np.exp(-ys / (0.35 * r + 1e-6)); kr = np.linalg.norm(Q, axis=1)
    X = Q[None] * (w * gro[tr])[:, None, None] * (1 - ein[:, None, None] / kr[None, :, None]) + ver[tr][:, None] + (ys[:, None] * kn[None])[:, None]; P = np.stack([X[..., 0], np.broadcast_to(ys[:, None], X.shape[:2]), X[..., 1]], -1); hk = np.zeros((m, k))
    # Kopf: Oberkante je nach Bruch absenken
    dr = np.array([np.cos(a[0]), np.sin(a[0])]); top = np.zeros(k)
    if kopf == 'schraeg': top = -(Q @ dr / r * 0.5 + 0.5) * r * g.uniform(0.35, 0.8)
    bru = [(np.array([np.cos(w), np.sin(w)]), s, o_) for w, s, o_ in ((g.uniform(0, TAU), g.uniform(0.5, 1.1), g.uniform(-0.1, 0.4)), (g.uniform(0, TAU), g.uniform(0.3, 0.8), g.uniform(-0.3, 0.2)))]; ab_ = lambda q: -np.maximum.reduce([np.zeros(len(q))] + [(q @ d_ / r - o_) * s * r for d_, s, o_ in bru])   # Bruchebenen schneiden den Kopf
    if kopf == 'bruch': top = ab_(Q)
    if len(top): f = np.clip((ys - (h - 1.4 * r)) / (1.4 * r), 0, 1) if h > 1.4 * r else ys / h; P[..., 1] += f[:, None] * top[None]
    N = np.zeros_like(P); N[..., 0], N[..., 2] = NQ[None, :, 0], NQ[None, :, 1]
    if S.art == 'voll':
        q = P.reshape(-1, 3); ab = rauschen(q, 2.2 / r, seed + 1, 3).reshape(m, k); pl = np.clip(rauschen(q, 1.5 / r, seed + 2, 2).reshape(m, k) - 0.42, 0, 1) * np.clip(KA[None] * 1.3 + 0.12, 0, 1); P = P + N * ((0.012 * ab - 0.30 * pl) * r)[..., None]; hk = np.clip(pl * 3.2, 0, 1)
    U = bahnuv(stoff, np.broadcast_to(ys[:, None], (m, k)) + g.uniform(0, 5), np.broadcast_to(T[None], (m, k)), max(0.22, min(0.5, np.mean([b for b in B if b] or [0.4]))), 0); y_ = ys / h
    hel = (0.80 + 0.20 * np.clip(y_ * 2.5, 0, 1))[:, None] * (1 + hell * KA[None] ** 1.5) * (1 + 0.45 * hk) * (1 - 0.40 * (ein > 0))[:, None] * (1 + g.uniform(-0.10, 0.10, st + 1)[tr])[:, None]; C = lin(c)[None, None] * hel[..., None]
    if S.art in ('voll', 'pc'): C = C * (1 + 0.12 * rauschen(P.reshape(-1, 3), 1.6 / r, seed + 3, 2)).reshape(m, k)[..., None]
    F = gitter(m, k); o = netz(P.reshape(-1, 3), N.reshape(-1, 3), U.reshape(-1, 2), F, C.reshape(-1, 3))
    if S.art == 'voll': o.N = norm(normalen(o.P, o.F, o.N) * 0.75 + o.N * 0.25)
    if np.einsum('ij,ij->', np.cross(o.P[o.F[:, 1]] - o.P[o.F[:, 0]], o.P[o.F[:, 2]] - o.P[o.F[:, 0]]), o.N[o.F].sum(1)) < 0: o.F = o.F[:, ::-1]
    # Deckfläche: Fase, dann Fläche mit Bruchstruktur
    z = P[-1]; mi = z[:-1].mean(0); fa = je(voll=0.075, pc=0.08, q=0.10, qm=0, qf=0, pcf=0, pcm=0) * r; ri = [(z, 0.0, 1.0)]; hh = r * (0.75 if kopf == 'spitz' else 0)
    def innen(s, hoch, rau=0.0): q = mi + (z - mi) * s; q = q.copy(); q[:, 1] += hoch + (ab_(q[:, [0, 2]] - mi[[0, 2]]) - np.interp(s, [0, 1], [ab_(np.zeros((1, 2)))[0], 0]) * 0 - (mi[1] + (z[:, 1] - mi[1]) * s - h - 0) if kopf == 'bruch' else 0) + (rau * r * rauschen(q, 2.5 / r, seed + 5, 3) if rau else 0) + hh * (1 - s); return q
    if fa: ri += [(innen(1 - fa / r * 0.45, fa * 0.72), 0.7, 1.45), (innen(1 - fa / r * 1.15, fa), 1.0, 1.25)] if S.art == 'voll' else [(innen(1 - fa / r * 1.0, fa * 0.9), 0.7, 1.3)]
    if S.art == 'voll': ri += [(innen(s, fa, 0.045), 1.0, 1.0) for s in (0.72, 0.45, 0.2)]
    ri += [(np.repeat(((innen(0.0, 0)[:1] if kopf == 'bruch' else mi[None]) + [0, fa + hh * (kopf != 'bruch'), 0]), k, 0), 1.0, 1.0)]; PP = np.stack([q for q, _, _ in ri]); mm = len(ri); NN = np.zeros_like(PP); 
    for j, (_, up, _) in enumerate(ri): NN[j, :, 0], NN[j, :, 1], NN[j, :, 2] = NQ[:, 0] * (1 - up), 0.02 + up, NQ[:, 1] * (1 - up)
    b = min(2.2 * r, 0.75); UU = bahnuv('stein' if stoff == 'basalt' else stoff, PP[..., 0] + 9, (PP[..., 2] - PP[..., 2].min()) / b, b, 0.37); CC = np.stack([np.broadcast_to(lin(c) * s * 1.22, (k, 3)) for _, _, s in ri]); d = netz(PP.reshape(-1, 3), norm(NN.reshape(-1, 3)), UU.reshape(-1, 2), gitter(mm, k), CC.reshape(-1, 3))
    if kopf == 'bruch' and nah(): d = hart(d)
    elif S.art == 'voll' or kopf != 'flach': d.N = normalen(d.P, d.F, norm(NN.reshape(-1, 3)) if kopf == 'flach' else None)
    if d.N[:, 1].mean() < 0: d.N = -d.N
    o = o + richten(d)
    if unten:   # Unterseite sichtbar (hängende Säulen): spitz gebrochen
        q = P[0]; me = q[:-1].mean(0) - [0, r * g.uniform(0.3, 0.9), 0]; T3 = np.array([[q[i + 1], q[i], me] for i in range(k - 1)]).reshape(-1, 3); fn = np.cross(T3[1::3] - T3[0::3], T3[2::3] - T3[0::3]); s = np.sign(fn[:, 1].mean()) or 1; un = netz(T3, np.repeat(norm(fn), 3, 0) * -s, bahnuv('stein', T3[:, 0], T3[:, 2] / 0.5, 0.5, 0.2), np.arange(len(T3)).reshape(-1, 3), np.tile(lin(c) * 0.6, (len(T3), 1))); o = o + richten(un)
    o.C = np.clip(o.C, 0, 1); return o.t(0, y0, 0) if y0 else o


def steinchen(halb, seed, c=None, ecken=8, **k):
    """Kleiner Bruchstein: eine Feinheitsstufe sparsamer als ein großer Fels."""
    alt = S.art; S.art = {'voll': 'pc', 'pc': 'q', 'q': 'qm'}.get(alt, alt)
    try: return klotz(halb, seed, ecken, c or BAS[seed % 4], hell=k.pop('hell', 0.45), **k)
    finally: S.art = alt


def buendel(plaetze, seed=1, **k):
    """[(x, z, r, h[, y0, Kopf]), …] -> Säulengruppe."""
    o = M()
    for i, p in enumerate(plaetze): x, z, r, h = p[:4]; o = o + saeule(h, r, seed=seed * 101 + i, y0=p[4] if len(p) > 4 else 0, kopf=p[5] if len(p) > 5 else 'flach', **k).t(x, 0, z)
    return o


def waben(radius, r, seed=1, streu=0.06):
    """Versetztes Raster von Säulenmitten im Kreis: (x, z, Abstand zur Mitte)."""
    g = g_(seed); out = []; dx, dz = r * 1.74, r * 1.5; m = int(radius / dz) + 2
    for j in range(-m, m + 1):
        for i in range(-m, m + 1):
            x, z = (i + 0.5 * (j % 2)) * dx, j * dz; d = np.hypot(x, z)
            if d <= radius: out.append((x + g.uniform(-streu, streu) * r, z + g.uniform(-streu, streu) * r, d))
    return sorted(out, key=lambda q: q[2])


# ---------------------------------------------------------------- Zacken: Vulkanglas (hart) oder Tropfstein (weich)
def zacke(a, b, r, n=6, seed=1, c=OBS, stoff='obsidian', mat='obsidian', ringe=None, flach=0.75, knick=0.10, hell=0.5, eben=True, spitze=0.04, form=1.15, verl=None, dreh_=0.5):
    """Spitzer Zacken von a nach b, Grundradius r. eben: harte Bruchflächen, sonst weiche Rippen."""
    g = g_(seed); a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; X = norm(np.cross(d, [0.3, 0.2, 1.0] if abs(d[2]) < 0.8 else [1.0, 0, 0])[None])[0]; Y = np.cross(d, X); m = ringe or je(voll=9 if eben else 22, pc=4 if eben else 7, q=2 if eben else 3, pcm=2, qm=1, pcf=1, qf=1); n = max(3, n if S.art in ('voll', 'pc') else n - 1 if S.art == 'q' else 4); nn = n if eben else n * je(voll=5, pc=2, q=1)
    t = np.linspace(0, 1, m + 1); th = np.arange(nn) * TAU / nn; ra = (1 - t) ** (1 / form) * (1 - spitze) + spitze; rj = 1 + g.uniform(-0.20, 0.20, n) if eben else 1 + 0.10 * np.cos(n * th + g.uniform(0, 6)) + 0.05 * np.cos((2 * n + 1) * th); rj = np.asarray(rj); ax = np.stack([np.interp(t, [0, 0.4, 0.75, 1], [0, *g.normal(0, knick, 2), 0]) for _ in range(2)], 1) * r; P = np.zeros((m + 1, nn, 3)); dw = np.cumsum(np.r_[0, g.normal(0, dreh_ / max(1, m) ** 0.5 * 0.5, m)])
    for i in range(m + 1):
        q = ra[i] * r * rj * (1 + (g.uniform(-0.13, 0.13, nn) if eben and 0 < i < m else 0)); w = th + dw[i]; P[i] = a + d * (t[i] * L + (g.uniform(-0.03, 0.03, nn)[:, None] * L if eben and 0 < i < m else 0)) + X * (np.cos(w) * q + ax[i, 0])[:, None] + Y * (np.sin(w) * q * flach + ax[i, 1])[:, None]
    P = np.concatenate([P, P[:, :1]], 1); k = nn + 1; F = gitter(m + 1, k); um = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[0], axis=0), axis=1))]; ba = max(0.18, min(0.6, r * 1.1)); U = bahnuv(stoff, np.broadcast_to((t * L)[:, None], P.shape[:2]) + g.uniform(0, 4), np.broadcast_to(um[None] / ba, P.shape[:2]), ba); C = np.broadcast_to(lin(c), P.shape).copy()
    if verl is not None: C = np.broadcast_to(rampe(verl, t)[:, None], P.shape).copy()
    o = netz(P.reshape(-1, 3), np.zeros((len(P) * k, 3)), U.reshape(-1, 2), F, C.reshape(-1, 3), mat); mi = a + d * (L * 0.4); fn = np.cross(o.P[F[:, 1]] - o.P[F[:, 0]], o.P[F[:, 2]] - o.P[F[:, 0]]); ce = o.P[F].mean(1) - a; ce = ce - np.outer(ce @ d, d)
    if np.einsum('ij,ij->i', fn, ce).sum() < 0: o.F = o.F[:, ::-1]
    sp = P[-1].mean(0); kp = [[P[-1][i], P[-1][i + 1], b + d * r * spitze] for i in range(nn)] if spitze > 0.02 else []
    if eben:
        o = hart(o); g2 = g_(seed + 5); q = np.repeat(1 + hell * np.clip(g2.uniform(-0.6, 1, len(o.F) // 2), -0.35, 1), 1); l = np.r_[q, q] if len(o.F) == 2 * len(q) else np.ones(len(o.F)); o.C = np.clip(o.C * np.repeat(l, 3)[:, None], 0, 1)
    else: o.N = normalen(o.P, o.F)
    if kp: T3 = np.array(kp).reshape(-1, 3); fn = np.cross(T3[1::3] - T3[0::3], T3[2::3] - T3[0::3]); s = 1 if (fn @ d).mean() > 0 else -1; o = o + richten(netz(T3, np.repeat(norm(fn) * s, 3, 0), bahnuv(stoff, T3[:, 0], T3[:, 1] / 0.3, 0.3), np.arange(len(T3)).reshape(-1, 3), np.tile(C[-1, 0], (len(T3), 1)), mat))
    return o


def scherben(platz, seed=1, c=OBS, **k):
    """[(x, y, z, r, Länge, Neigung°, Richtung°), …] Zacken aus Vulkanglas."""
    o = M()
    for i, (x, y, z, r, l, ne, ri) in enumerate(platz): ne, ri = np.radians(ne), np.radians(ri); o = o + zacke((x, y, z), (x + np.sin(ne) * np.cos(ri) * l, y + np.cos(ne) * l, z + np.sin(ne) * np.sin(ri) * l), r, seed=seed * 31 + i, c=c, **k)
    return o


# ---------------------------------------------------------------- Glut
def glutader(pts, b, normale=(0, 1, 0), hoch=0.004, seg=None, zu=True, seed=1, quer=True):
    """Leuchtendes Band auf einer Oberfläche: folgt pts, liegt senkrecht zur Normale (Vektor oder je Punkt); Breite b läuft an den Enden aus."""
    A = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; N = norm(np.broadcast_to(np.asarray(normale, float), A.shape).copy()); t = norm(np.gradient(A, axis=0)); Q = norm(np.cross(N, t)); f = np.clip(np.minimum(s, s[-1] - s) / max(1e-6, 1.6 * b), 0.12, 1) if zu else np.ones(len(A)); g = g_(seed); f = f * (1 + g.uniform(-0.22, 0.22, len(A)))
    k = 3 if quer and nah() else 2; v = np.linspace(-1, 1, k); P = A[:, None] + Q[:, None] * (v[None] * f[:, None] * b / 2)[..., None] + N[:, None] * (hoch * (1 - 0.8 * np.abs(v)))[None, :, None]; m = len(A); U = uv('ader', np.broadcast_to(s[:, None], (m, k)) * 1.0, np.broadcast_to((v + 1) / 2, (m, k)), g.uniform(0, 1), max(0.4, min(1.6, 0.10 / b)), True)
    return richten(netz(P.reshape(-1, 3), np.repeat(N, k, 0), U.reshape(-1, 2), gitter(m, k), None, 'lava'))


def treffer(m, O, D):
    """Strahlen auf ein Netz: (getroffen, Punkte, Normalen)."""
    from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
    O, D = np.asarray(O, float), np.asarray(D, float); sc = rtcs.EmbreeScene(); V = m.P[m.F].astype(np.float32); TriangleMesh(sc, V.reshape(-1, 3, 3)); q = sc.run(O.astype(np.float32), D.astype(np.float32), output=1); ok = q['primID'] >= 0; f = np.where(ok, q['primID'], 0); P = O + D * np.where(ok, q['tfar'], 0)[:, None]; fn = norm(np.cross(V[f, 1] - V[f, 0], V[f, 2] - V[f, 0]).astype(float)); fn = np.where((fn * D).sum(1, keepdims=True) > 0, -fn, fn); return ok, P, fn


def risse_auf(m, blick, wege, b, seed=1, hoch=0.010, schritt=0.07):
    """Glutrisse auf ein fertiges Netz legen: wege = Linienzüge [(u, v), …] in der Ebene quer zum Blick; je Riss zackig, mit Ästen, an Kanten unterbrochen."""
    if not nah(): return M()
    g = g_(seed); d = norm(np.asarray(blick, float)[None])[0]; X = norm(np.cross([0, 1.0, 0] if abs(d[1]) < 0.9 else [0, 0, 1.0], d)[None])[0]; Y = np.cross(d, X); R = np.linalg.norm(m.P, axis=1).max() * 2 + 1; o = M(); schritt *= je(voll=0.6, pc=1.0, q=2.0); alle = []
    for w in wege:
        w = np.asarray(w, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(w, axis=0), axis=1))]; n = max(3, int(l[-1] / schritt)); t = np.linspace(0, l[-1], n + 1); A = np.stack([np.interp(t, l, w[:, k]) for k in (0, 1)], 1); k = np.arange(0, n + 1, max(1, int(round(0.11 / schritt)))); z = g.normal(0, 0.035, (len(k), 2)); A = A + np.stack([np.interp(np.arange(n + 1), k, z[:, q]) for q in (0, 1)], 1); alle.append((A, b))
        if S.art != 'q':
            for _ in range(max(1, int(l[-1] / 0.5))): i = int(g.integers(1, n)); r = A[min(n, i + 1)] - A[i - 1]; r = r / (np.linalg.norm(r) + 1e-9); a = g.choice([-1, 1]) * g.uniform(0.6, 1.1); r = np.array([r[0] * np.cos(a) - r[1] * np.sin(a), r[0] * np.sin(a) + r[1] * np.cos(a)]); q = np.linspace(0, g.uniform(0.14, 0.34), 5); alle.append((A[i] + r * q[:, None] + g.normal(0, 0.012, (5, 2)), b * 0.55))
    for A, bb in alle:
        O = X * A[:, :1] + Y * A[:, 1:] + d * R; ok, P, N = treffer(m, O, np.broadcast_to(-d, O.shape)); st = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > schritt * 2.6] | ~ok; i = 0
        while i < len(P):
            j = i + 1
            while j < len(P) and not st[j]: j += 1
            if ok[i] and j - i >= 3: o = o + glutader(P[i:j], bb, norm(N[i:j] + d * 0.4), hoch, seed=seed + i)
            i = j
    return o


def zickzack(p0, p1, n=6, amp=0.06, seed=1, quer=None):
    g = g_(seed); a, b = np.asarray(p0, float), np.asarray(p1, float); n = max(2, je(voll=n * 2, pc=n, q=max(2, n // 2))); t = np.linspace(0, 1, n + 1); q = norm(np.cross(b - a, quer if quer is not None else [0, 0, 1.0])[None])[0]; w = g.uniform(-1, 1, n + 1) * amp; w[0] = w[-1] = 0; return a + (b - a) * t[:, None] + q * w[:, None]


def lavaspiegel(r, n=24, wellen=0.02, seed=1, y=0.0, form=None, ringe=None, b=0.62):
    """Runde Lavafläche mit Kruste, Mitte leicht gewölbt."""
    ringe = ringe or je(voll=9, pc=4, q=2, qm=1, qf=1, pcf=1); nn = max(6, je(voll=n * 2, pc=n, q=n // 2 + 2, qm=8, pcf=8, qf=6)); rr = np.linspace(0, 1, ringe + 1); th = np.linspace(0, TAU, nn + 1); R = r * (form(th) if form else np.ones(nn + 1)); X = rr[:, None] * R[None] * np.cos(th)[None]; Z = rr[:, None] * R[None] * np.sin(th)[None]; q = np.stack([X, np.zeros_like(X), Z], -1).reshape(-1, 3); Y = y + wellen * rauschen(q, 5.0 / r, seed, 2) + wellen * 1.4 * (1 - np.repeat(rr, nn + 1) ** 2); q[:, 1] = Y
    b = max(b, 2.02 * r / max(1, int(2 * r / b)) * 0.5); 
    return richten(M(q, normalen(q, gitter(ringe + 1, nn + 1), None) * 0 + [0, 1.0, 0], bahnuv('lava', q[:, 0] + 3, q[:, 2] / b + 6, b), None, None, gitter(ringe + 1, nn + 1)).stoff('lava')) if r < b else _lavaflaeche(q, gitter(ringe + 1, nn + 1), b)
def _lavaflaeche(q, F, b):
    m, _ = feldnetz(q, np.tile([0, 1.0, 0], (len(q), 1)), F, 'lava', sk('lava', b), np.zeros((len(q), 1))); return richten(m.stoff('lava'))


def feuer(a, x, y, z, h=0.8, r=0.22, zungen=4, seed=1, kern=True, takt=18, licht=True):
    """Feuer aus gedrehten Zungen um einen hellen Kern; jede Zunge flackert für sich."""
    g = g_(seed); zungen = je(voll=zungen, pc=zungen, q=max(2, zungen - 2))
    def zunge(hh, rr, dr, w, bieg, farben):
        m, n = je(voll=16, pc=8, q=5, pcf=3, qf=3), je(voll=14, pc=8, q=5, pcf=4, qf=4); t = np.linspace(0, 1, m + 1); ra = rr * np.sin(np.pi * np.clip(t * 0.86 + 0.14, 0, 1)) ** 0.85 * (1 - 0.35 * t) * (1 - t ** 5); ra[-1] = 0; th = np.linspace(0, TAU, n + 1); ax = np.stack([bieg * np.sin(t * 2.6) * t, t * hh, bieg * 0.7 * np.sin(t * 4.1 + 1) * t], 1); fa = th[None] + dr * t[:, None]; R = ra[:, None] * (1 + 0.26 * np.cos(3 * th[None]) * t[:, None] ** 0.6); P = ax[:, None] + np.stack([np.cos(fa) * R, np.zeros_like(R), np.sin(fa) * R * 0.72], -1); C = np.broadcast_to(rampe(farben, t)[:, None], P.shape).reshape(-1, 3); q = P.reshape(-1, 3); F = gitter(m + 1, n + 1); return richten(M(q, normalen(q, F), np.zeros((len(q), 2)), C.copy(), None, F).stoff('flamme')).r(0, w, 0)
    if fern() or mittel():   # als bewegtes Teil: nah besteht der Flammenstoff nur aus bewegten Teilen, ein festes fände hd.js nicht
        a.teil(zunge(h, r, 1.0, 0, 0.05 * h, (HELL, MITT, '#ff4408')).t(x, y, z), (x, y, z), flackert(0.13, takt, ph=g.uniform()))
        if licht: a.licht.append((x, y + h * 0.4, z))
        return
    if kern: a.teil(zunge(h * 0.62, r * 0.62, 1.2, 0, 0.03 * h, ('#fffbe0', HELL, '#ffc048')).t(x, y, z), (x, y, z), flackert(0.10, takt + 6, ph=g.uniform()))
    for i in range(zungen):
        w = i / zungen * 360 + g.uniform(-25, 25); f = 1.0 if i == 0 else g.uniform(0.55, 0.86); o = 0 if i == 0 else r * g.uniform(0.35, 0.6); dx, dz = np.cos(np.radians(w)) * o, np.sin(np.radians(w)) * o
        a.teil(zunge(h * f, r * (0.8 if i == 0 else g.uniform(0.5, 0.68)), g.uniform(1.2, 2.4) * g.choice([-1, 1]), w, h * g.uniform(0.06, 0.14), ('#ffe88c', MITT, GLUT, '#d82c06')).t(x + dx, y, z + dz), (x + dx, y, z + dz), flackert(g.uniform(0.10, 0.17), int(takt * g.uniform(0.7, 1.4)), ph=g.uniform()))
    if licht: a.licht.append((x, y + h * 0.4, z))


def funken(a, x, y, z, h=1.2, n=5, r=0.012, streu=0.15, seed=1, cyc=5):
    """Aufsteigende Funken (kleine, gedrehte Glutsplitter)."""
    g = g_(seed); n = je(voll=n, pc=n, q=max(2, n // 2), pcm=0, qm=0)
    for i in range(n): p = (x + g.uniform(-streu, streu), y, z + g.uniform(-streu, streu)); a.teil(kristall(r * g.uniform(0.7, 1.3), r * g.uniform(3, 5), 4, 'flamme', MITT if i % 2 else HELL).r(g.uniform(0, 40), g.uniform(0, 360), 0).t(*p), p, funkelt(h * g.uniform(0.7, 1.2), int(cyc * g.uniform(0.7, 1.4)) + 1, ph=(i + 0.5) / max(1, n)))


# ---------------------------------------------------------------- Schmiedearbeit
def eisen(m, c=FE, g=0.5): return m.f(c, g)
def schiene(l, h, d, c=FE, stoff='eisen', fase=None, g=0.45, mat='glanz', kante=0.55, **k): return quader(l, h, d, stoff, min(fase or 0.22 * min(h, d), 0.5 * min(h, d)), c=c, kante=kante, g=g, bs=2, skal=min(1.0, sk(stoff, max(0.05, min(0.24, h * 1.01)))) if stoff in bau.STREIFEN else 1, **k).stoff(mat)
def goldleiste(l, h=0.02, d=0.012, c=AU): return leiste(l, h, d, c).stoff('glanz')
def nagel(r=0.012, c=AU, form='rund'):
    n = je(voll=16, pc=8, q=5); m = dreh([(0, r * 0.95), (r * 0.55, r * 0.78), (r * 0.92, r * 0.34), (r, 0.0)], n, 'metall', c, 1.0, hart=180) if form == 'rund' else dreh([(0, r * 1.35), (r * 0.62, r * 0.66), (r, 0.0)], 4 if S.art != 'voll' else 4, 'metall', c, 1.0, hart=20); return m.r(90, 0, 0).stoff('glanz')
def nagelreihe(pts, r=0.012, c=AU, dreh_=(0, 0, 0), form='rund'):
    if fern() or S.art in ('qm',) or S.art in ('q', 'pcm') and r < 0.012: return M()
    n = nagel(r, c, form).r(*dreh_); return sum((n.t(*p) for p in pts), M())
def reif(r, h, d=0.02, c=FE, y=0.0, n=40, gold=True, stoff='eisen', sz=1.0):
    """Geschmiedeter Reif um die Hochachse mit Goldwulsten oben und unten."""
    o = dreh([(r, 0), (r + d, 0.12 * h), (r + d, 0.88 * h), (r, h)], n, stoff, c, 0.5, laengs=False, skal=min(1, sk(stoff, max(0.05, h)))).stoff('glanz')
    if gold and not fern():
        for yy in (0.0, h): w = d * 0.55; o = o + dreh([(r - w * 0.2, yy - w), (r + d + w * 0.7, yy - w * 0.7), (r + d + w * 1.2, yy), (r + d + w * 0.7, yy + w * 0.7), (r - w * 0.2, yy + w)], n, 'metall', AU, 1.0, laengs=False, hart=60).stoff('glanz')
    return o.s_(1, 1, sz).t(0, y, 0)
def glied(l=0.30, b=0.20, d=0.035, c=FE, n=9, seg=None, stoff='eisen'):
    """Kettenglied in der xy-Ebene, lange Seite y."""
    q = je(voll=8, pc=4, q=2, pcm=2, qm=1, pcf=1, qf=1); h = (l - b) / 2; t = np.linspace(0, np.pi, q + 1); oben = np.stack([np.cos(t) * (b - d) / 2, h + np.sin(t) * (b - d) / 2, 0 * t], 1); unten = np.stack([-np.cos(t) * (b - d) / 2, -h - np.sin(t) * (b - d) / 2, 0 * t], 1); A = np.vstack([oben, unten, oben[:1]]); return rohr(A, d / 2, max(4, n if S.art == 'voll' else 6 if S.art == 'pc' else 4), stoff, c, 0.6, geschlossen=True, skal=0.7).stoff('glanz')
def kette(l, gl=0.30, b=0.20, d=0.035, c=FE, gold=0, seed=1):
    """Hängende Kette vom Ursprung nach unten."""
    o = M(); s = gl - 2 * d * 1.02; n = max(1, int(round(l / s))); g = g_(seed)
    for i in range(n): o = o + glied(gl, b, d, AU if gold and i % gold == gold - 1 else c).r(g.uniform(-3, 3), (90 if i % 2 else 0) + g.uniform(-9, 9), g.uniform(-3, 3)).t(0, -s * (i + 0.5), 0)
    return o
def horn(pfad, r, farben=HORN, n=14, ringe=0.045, seed=1, flach=1.0, mat='atlas', seg=8, spitze=0.03):
    """Gebogenes Horn mit Wachstumswülsten entlang pfad (Stützpunkte)."""
    A = spline(np.asarray(pfad, float), seg); m = len(A); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; L = t[-1]; t = t / L; k = max(2, int(L / (r * 0.55)))
    if S.art == 'voll': T = np.linspace(0, 1, k * 5 + 1); A = np.stack([np.interp(T, t, A[:, q]) for q in range(3)], 1); t = T
    fr = lambda x: r * ((1 - x) ** 0.8 * (1 - spitze) + spitze) * (1 + (ringe * 1.6 * (np.abs(np.cos(np.pi * k * x)) ** 0.6 - 0.5) * (1 - x) if S.art == 'voll' else 0)); o = rohr(A, fr, n, 'horn', None, 0.25, skal=max(0.3, min(1, 0.05 / r)), quer=None); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; i = np.argmin(np.linalg.norm(o.P[:, None] - A[None, ::max(1, len(A) // 40)], axis=2), 1) if len(o.P) * len(A) < 4e7 else 0; o.C = np.clip(o.C * rampe(farben, np.clip(t[::max(1, len(A) // 40)][i], 0, 1)), 0, 1); return o.stoff(mat)
def edelglut(b=0.10, h=0.16, d=0.035, c='#ff7a1c', fass=True, r2=None):
    """Glutstein: geschliffene Raute, Fassung aus Gold; zeigt nach +z."""
    k = je(voll=3, pc=2, q=1, pcf=0, qf=0); T = []; ringe = [(1.0, 0.0), (0.72, 0.62), (0.40, 0.92)][:k + 1]; E = np.array([[1, 0], [0.42, 0.52], [0, 1], [-0.42, 0.52], [-1, 0], [-0.42, -0.52], [0, -1], [0.42, -0.52]]) * [b / 2, h / 2]
    if k < 2: E = E[::2]
    R = [np.c_[E * s, np.full(len(E), z * d)] for s, z in ringe]; n = len(E)
    for A, B in zip(R[:-1], R[1:]):
        for i in range(n): j = (i + 1) % n; T += [(A[i], A[j], B[i]), (A[j], B[j], B[i])]
    sp = np.array([0, 0, d]); T += [(R[-1][i], R[-1][(i + 1) % n], sp) for i in range(n)]; P = np.array(T).reshape(-1, 3); fn = norm(np.cross(P[1::3] - P[0::3], P[2::3] - P[0::3])); fn = np.where(fn[:, 2:] < 0, -fn, fn); he = np.repeat(np.clip(0.62 + 0.5 * (fn @ norm(np.array([[-0.5, 0.75, 0.45]]))[0]), 0.3, 1.1), 3); z = np.clip(1 - np.hypot(P[:, 0] / b * 2, P[:, 1] / h * 2), 0, 1)
    o = richten(M(P, np.repeat(fn, 3, 0), uv('weiss', P[:, 0], P[:, 1]), np.clip((lin(c) * (1 - z[:, None]) + lin('#ffd070') * z[:, None]) * he[:, None], 0, 1), None, np.arange(len(P)).reshape(-1, 3)).stoff('gluehen'))
    if fass and not fern(): w = max(0.006, 0.13 * b); A = np.vstack([E * (1 + w / b * 1.1), (E * (1 + w / b * 1.1))[:1]]); o = o + rohr(np.c_[A, np.zeros(len(A))], w * 0.62, 8, 'metall', AU, 1.0, geschlossen=True).stoff('glanz')
    return o
def zinnen(n, r, h, w, d, c=FE, seed=1, neig=12, gold=True):
    """Kranz geschmiedeter Dornen um einen Reif."""
    o = M()
    for i in range(n): o = o + dorn(h, w, d, c, gold).r(neig, 0, 0).t(0, 0, r).r(0, i * 360 / n, 0)
    return o
def dorn(h, w, d, c=FE, gold=True, krumm=0.18):
    """Geschmiedeter Dorn: Rautenquerschnitt, leicht gekrümmt, mit Mittelgrat; steht auf y = 0, krümmt sich nach +z."""
    m = je(voll=10, pc=5, q=3, pcf=1, qf=1, qm=2, pcm=2); t = np.linspace(0, 1, m + 1); A = np.stack([0 * t, t * h, krumm * h * t ** 2], 1); q = np.array([[1, 0], [0, 1], [-1, 0], [0, -1]]) * [1, d / w]; o = rohr(A, lambda x: w / 2 * (1 - x) ** 0.7 * (1 + 0.35 * np.sin(np.pi * min(1, x * 1.6))) + 0.001, 4, 'eisen', c, 0.6, quer=q, runde=False, zu=False).stoff('glanz'); o.C = np.clip(o.C * (0.75 + 0.75 * np.clip(o.P[:, 1:2] / h, 0, 1) ** 2), 0, 1)
    if gold and nah(): o = o + dreh([(w * 0.62, 0), (w * 0.72, w * 0.10), (w * 0.62, w * 0.22)], 12, 'metall', AU, 1.0, hart=60).s_(1, 1, max(0.5, d / w)).stoff('glanz')
    return o


# ---------------------------------------------------------------- Skulpturen aus Abstandsfeldern (mit Zwischenspeicher)
def skulptur(name, f, lo, hi, vox, tris, stoff='eisen', col=None, skal=None, mat='glanz', g=0.0, b=0.24, sym=False):
    """Form f(P) -> Abstand; Netz wird einmal gerechnet und je Stufe vereinfacht. tris: dict je Stufe. col(P, N) -> Farbe (linear)."""
    import sdf, fast_simplification as fs, inspect
    ord_ = os.path.join(os.environ.get('BAU', '/tmp'), 'skulptur'); os.makedirs(ord_, exist_ok=True); sch = hashlib.md5((inspect.getsource(f) + repr((lo, hi, vox)) + repr([c.cell_contents for c in (f.__closure__ or ()) if isinstance(c.cell_contents, (int, float, str, tuple))])).encode()).hexdigest()[:10]; pf = f'{ord_}/{name}_{sch}.npz'
    if os.path.exists(pf): z = np.load(pf); V, F = z['V'], z['F']
    else:
        V, F = sdf.polygonize(f, lo, hi, vox, workers=1)
        if np.einsum('ij,ij->i', V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])).sum() < 0: F = F[:, ::-1]
        tmp = pf + f'.{os.getpid()}.npz'; np.savez(tmp, V=V.astype(np.float32), F=F.astype(np.int32)); os.replace(tmp, pf)
    n = je(**tris)
    if len(F) > n: V, F = fs.simplify(V.astype(np.float32), F.astype(np.int32), target_reduction=1 - n / len(F), agg=3 if S.art == 'voll' else 5)
    V, F = V.astype(float), F.astype(int); N = normalen(V, F); m, _ = feldnetz(V, N, F, stoff, sk(stoff, b), np.zeros((len(V), 1))); m.G = np.full(len(m.P), g); m.C = np.clip(col(m.P, m.N) if col else m.C, 0, 1); return m.stoff(mat)


def zaehme(w, knochen, je_bild=34.0):
    """Nachschwingende Knochen (Ketten, Ranken) drehen sich höchstens je_bild Grad von einem Schlüsselbild zum nächsten: Schlägt ein Pendel über Kopf, kippt die kürzeste Drehung sonst in einem Bild um."""
    alt = w.federn
    def federn(*a, **k):
        r = alt(*a, **k)
        for c in w.clips.values():
            for b in knochen:
                q = c['rot'].get(b)
                if q is None: continue
                q = q / np.linalg.norm(q, axis=1, keepdims=True); o = q.copy()
                for i in range(1, len(q)):
                    d = float(o[i - 1] @ q[i]); z = q[i] if d >= 0 else -q[i]; w2 = np.arccos(min(1.0, abs(d))); t = min(1.0, np.radians(je_bild) / 2 / max(w2, 1e-6))
                    if t < 1: z = (np.sin((1 - t) * w2) * o[i - 1] + np.sin(t * w2) * z) / np.sin(w2)
                    o[i] = z / np.linalg.norm(z)
                c['rot'][b] = o
        return r
    w.federn = federn

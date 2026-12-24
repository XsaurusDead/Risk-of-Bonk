"""Pflanzen in High Poly: echte Blätter aus Geometrie, Kronen aus Wolken, Stämme mit Rinde und Wurzelanlauf, Nadelzweige, Halme, Blüten.
Alles gibt es in mehreren Stufen (ding.STUFEN): dieselbe Form, weniger und dafür größere Blätter."""
import numpy as np
from bau import *
import bau, textur
from ding import *

GOLDW = 2.399963


def misch(a, b, t): t = np.asarray(t, float)[..., None] if np.ndim(t) else t; return lin(a) * (1 - t) + lin(b) * t if isinstance(a, str) else a * (1 - t) + b * t
def rampe(stops, t):
    """Farbverlauf (linear) aus Hexfarben, t in 0..1."""
    t = np.clip(np.asarray(t, float), 0, 1); C = np.array([lin(c) for c in stops]); x = np.linspace(0, 1, len(C)); return np.stack([np.interp(t, x, C[:, k]) for k in range(3)], -1)
def norm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def fib(n, ph=0.0): k = np.arange(n) + 0.5; y = 1 - 2 * k / n; r = np.sqrt(np.maximum(0, 1 - y * y)); a = GOLDW * k + ph; return np.stack([np.cos(a) * r, y, np.sin(a) * r], 1)
def streif(stoff, u, v, pad=1.5): y0, h, _, _ = STREIFEN[stoff]; u, v = np.broadcast_arrays(u, v); return np.stack([u, (y0 + pad + np.clip(v, 0, 1) * (h - 2 * pad)) / TW], -1)


# ------------------------------------------------------------------ Blätter: eine Vorlage, viele Kopien
FORMEN = {
    'oval': lambda x: np.sin(np.pi * np.clip(x, 0, 1) ** 0.82) ** 0.80, 'spitz': lambda x: np.sin(np.pi * np.clip(x, 0, 1) ** 0.62) ** 0.95, 'rund': lambda x: np.sqrt(np.maximum(0, 1 - (2 * x - 1) ** 2)),
    'eiche': lambda x: np.sin(np.pi * np.clip(x, 0, 1) ** 1.15) ** 0.7 * (0.74 + 0.26 * np.cos(x * 6 * np.pi + 0.6)), 'keil': lambda x: np.clip(x * 1.25, 0, 1) ** 0.75 * np.sqrt(np.maximum(0, 1 - np.clip(x * 1.9 - 0.95, 0, 1) ** 2)),
    'lanze': lambda x: (np.clip(x * 5, 0, 1) * np.clip((1 - x) * 1.25, 0, 1)) ** 0.8, 'nadel': lambda x: np.clip(x * 9, 0, 1) * np.clip((1 - x) * 1.6, 0, 1) ** 0.7,
}


def vorlage(form, fein, falz=0.16, haeng=0.22):
    """Blatt mit Länge 1 in x, halbe Breite 1 in y, Wölbung in z. fein: 0 = 2 Dreiecke, 1 = 4, 2 = 12, 3 = 24."""
    w = FORMEN[form] if isinstance(form, str) else form
    if fein == 0: V = np.array([[0, 0], [0.45, -1], [1, 0], [0.45, 1]]); F = [[0, 1, 2], [0, 2, 3]]; q = w(np.array([0.45]))[0]; V[1, 1] *= q; V[3, 1] *= q
    elif fein == 1: q = w(np.array([0.42]))[0]; V = np.array([[0, 0], [0.5, 0], [1, 0], [0.42, -q], [0.42, q]]); F = [[0, 3, 1], [3, 2, 1], [0, 1, 4], [1, 2, 4]]
    else:
        n = 4 if fein == 2 else 7; x = np.linspace(0, 1, n + 1); W = w(x); W[0] = W[-1] = 0; V = [[t, 0] for t in x] + [[x[i], -W[i]] for i in range(1, n)] + [[x[i], W[i]] for i in range(1, n)]; V = np.array(V); F = []
        for s, o in ((-1, n + 1), (1, 2 * n)):
            for i in range(n):
                a, b, c, d = i, i + 1, o + i - 1, o + i   # Rippe i, i+1; Rand i, i+1
                T = [[a, b, d]] if i == 0 else [[a, b, c]] if i == n - 1 else [[a, b, c], [b, d, c]]; F += [t[::-1] if s < 0 else t for t in T]
    F = np.array(F); z = -haeng * V[:, 0] ** 2 + falz * np.abs(V[:, 1]); P = np.c_[V, z]
    fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); F[fn[:, 2] < 0] = F[fn[:, 2] < 0][:, ::-1]; N = np.zeros_like(P)
    for k in range(3): np.add.at(N, F[:, k], np.abs(fn) * np.sign(fn) * np.sign(fn[:, 2:3]))
    return P, norm(N), F


def blaetter(P, L, O, laenge, breite, farbe, form='oval', fein=None, stoff='blatt', mat='laub', weich=0.7, r=None, falz=0.16, haeng=0.22, feld=8, quer=0.55, verl=None, licht=None):
    """n Blätter an P (n,3): L = Längsrichtung, O = Außenrichtung (Oberseite), laenge/breite je Blatt, farbe (n,3) linear.
    weich: Anteil der Außenrichtung an der Normale (weiche Kronen). verl = (dunkel am Fuß, hell an der Spitze)."""
    n = len(P)
    if not n: return M()
    fein = je(voll=2, pc=1, pcm=0) if fein is None else fein; V, NV, F = vorlage(form, fein, falz, haeng); k = len(V); r = r or S.rng
    L = norm(L); Y = norm(np.cross(O, L)); Z = np.cross(L, Y); la = np.broadcast_to(laenge, n).astype(float); br = np.broadcast_to(breite, n).astype(float) / 2
    PP = P[:, None] + L[:, None] * (V[None, :, 0:1] * la[:, None, None]) + Y[:, None] * (V[None, :, 1:2] * br[:, None, None]) + Z[:, None] * (V[None, :, 2:3] * la[:, None, None])
    NN = L[:, None] * NV[None, :, 0:1] + Y[:, None] * NV[None, :, 1:2] + Z[:, None] * NV[None, :, 2:3]; W = O if licht is None else licht; NN = norm(NN * (1 - weich) + W[:, None] * weich)
    kn = r.integers(0, feld, n); U = streif(stoff, (kn[:, None] + 0.02 + 0.96 * V[None, :, 0]) / feld, 0.5 + quer * 0.5 * V[None, :, 1] / max(1e-6, np.abs(V[:, 1]).max()))
    C = np.repeat(np.asarray(farbe)[:, None], k, 1); a, b = verl or (0.80, 1.16); C = C * (a + (b - a) * V[None, :, 0:1])
    return M(PP.reshape(-1, 3), NN.reshape(-1, 3), U.reshape(-1, 2), np.clip(C, 0, 1).reshape(-1, 3), np.zeros(n * k), (F[None] + np.arange(n)[:, None, None] * k).reshape(-1, 3)).stoff(mat)


# ------------------------------------------------------------------ Kronen
def wolken(n, mitte, halb, rb, seed=1, streu=0.35, schale=0.62, unten=1.0):
    """n Laubwolken in einem Ellipsoid: Mittelpunkte auf einer Schale plus eine in der Mitte. Ergibt (n, 6): Mitte, Halbmesser."""
    g = np.random.default_rng(seed); d = fib(n, g.uniform(0, TAU)); d[:, 1] = np.where(d[:, 1] < 0, d[:, 1] * unten, d[:, 1]); c = np.asarray(mitte, float) + d * np.asarray(halb, float) * (schale + g.uniform(-0.12, 0.12, (n, 1)))
    r = rb * g.uniform(1 - streu, 1 + streu, n); R = np.stack([r, r * g.uniform(0.74, 0.92, n), r], 1); return np.c_[c, R]


def beulen(d, ph, a=0.15):
    """Unruhige Oberfläche der Laubwolken: Halbmesser-Faktor und Lage (-1 Tal … 1 Beule) für Richtungen d."""
    w = np.sin(d @ np.array([4.1, 2.3, 3.7]) + ph) + np.sin(d @ np.array([-2.9, 4.7, 3.1]) + 2.1 * ph) + np.sin(d @ np.array([3.3, -3.9, 4.9]) + 3.7 * ph) + 0.6 * np.sin(d @ np.array([7.3, 5.9, -6.7]) + 1.3 * ph); w = w / 2.4; return 1 + a * w, np.clip(w, -1, 1)


def _naehe(P, B, eigen):
    """Kleinster normierter Abstand zu den anderen Wolken (unter 1 = darin)."""
    d = np.linalg.norm((P[:, None] - B[None, :, :3]) / B[None, :, 3:], axis=2); d[np.arange(len(P)), eigen] = 9; return d.min(1) if len(B) > 1 else np.full(len(P), 9.0)


def kleinkern():
    """Kern einer Laubwolke für die ferne Quest-Fassung: 16 Dreiecke, versetzte Vierecke oben und unten."""
    w = np.arange(4) * TAU / 4; ring = lambda y, r, v: np.stack([np.cos(w + v) * r, 0 * w + y, np.sin(w + v) * r], 1); P = np.vstack([[[0, -1.0, 0]], ring(-0.36, 0.98, 0), ring(0.36, 0.98, TAU / 8), [[0, 1.0, 0]]]); F = []
    for i in range(4): j = (i + 1) % 4; F += [[0, 1 + i, 1 + j], [1 + i, 5 + i, 1 + j], [1 + j, 5 + i, 5 + j], [5 + i, 9, 5 + j]]
    return M(P, norm(P), np.zeros((10, 2)), np.ones((10, 3)), None, np.array(F))


def krone(B, n, laenge, breite, farben, form='oval', seed=1, kern=True, kernfarbe=None, haengen=0.25, akzent=None, akz=0.0, stoff='blatt', kernstoff='moos', weich=0.72, zottig=0.10, hell=0.0, lage=0.55, grob=0.42, fein=None, mat='laub', kerngr=0.86, beule=0.17):
    """Laub auf den Wolken B: Liste von Netzen, je Wolke eines (für den Wind). n = Blätter der vollen Fassung, farben = [dunkel … hell]."""
    B = np.atleast_2d(np.asarray(B, float)); g = np.random.default_rng(seed); f = anteil(); N = max(len(B) * 4, int(n * f * je(voll=1, pcf=1.5, q=1, qf=1.12))); gr = min(3.0, f ** -grob); fl = np.mean(B[:, 3:], 1) ** 2; zahl = np.maximum(3, np.round(N * 1.5 * fl / fl.sum())).astype(int)
    y0, y1 = (B[:, 1] - B[:, 4]).min(), (B[:, 1] + B[:, 4]).max(); out = []
    def ton(P, O, nah, streu): L = 0.5 + 0.5 * np.clip(O @ np.array([-0.26, 0.90, 0.34]), -1, 1); h = (P[:, 1] - y0) / max(1e-6, y1 - y0); return 0.04 + hell + lage * L ** 1.15 + 0.26 * h - 0.34 * np.exp(-np.maximum(0, nah - 1) / 0.16) + streu
    for i, b in enumerate(B):
        d = fib(zahl[i], g.uniform(0, TAU)); d = norm(d + g.normal(0, 0.10, d.shape)); fb, tb = beulen(d, i * 1.7 + seed, beule); R = fb[:, None] + g.normal(0, zottig, (len(d), 1)); P = b[:3] + d * b[3:] * R; O = norm(d / b[3:]); nah = _naehe(P, B, np.full(len(P), i)); ok = nah > 0.88; P, O, nah, tb = P[ok], O[ok], nah[ok], tb[ok]; q = len(P)
        if q:
            t = norm(np.cross(O, g.normal(0, 1, (q, 3)))); L = norm(t + O * g.uniform(0.15, 0.95, (q, 1)) - np.array([0, 1.0, 0]) * haengen); Oa = norm(O + t * g.uniform(-0.35, 0.35, (q, 1)) + np.array([0, 0.25, 0])); C = rampe(farben, ton(P, O, nah, g.normal(0, 0.075, q) + 0.13 * tb))
            if akzent and akz > 0: a = g.uniform(0, 1, q) < akz; C[a] = rampe([akzent, akzent], np.zeros(a.sum())) * g.uniform(0.75, 1.15, (a.sum(), 1))
            la = laenge * gr * g.uniform(0.75, 1.25, q) * (1.2 if S.art == 'qf' else 1); m = blaetter(P - L * la[:, None] * 0.35, L, Oa, la, la * breite / laenge, C, form, fein, stoff, mat, weich, g, haeng=0.18, licht=O)
        else: m = M()
        if kern:   # dunkler Kern: man sieht nicht durch die Krone, und in der Ferne trägt er die Form
            nk = je(voll=20, pc=14, pcm=9, pcf=6, q=9, qm=7, qf=5); kk = kugel(1.0, max(5, int(round(nk / min(1, S.q)))), kernstoff) if S.art != 'qf' else kleinkern(); K = kk.P; w, tk = beulen(K, i * 1.7 + seed, beule)
            if fern() or mittel(): zz = lambda k_: np.modf(np.abs(np.sin(np.round(K, 3) @ np.array([12.9898, 78.233, 37.719]) * k_) * 43758.5453))[0] * 2 - 1; w = w * (1 + (0.13 if fern() else 0.07) * zz(1.0)); tk = tk + (1.5 if fern() else 1.0) * zz(1.7)
            PK = b[:3] + K * b[3:] * ((kerngr if not fern() else 0.91) * w)[:, None]; OK = norm(K / b[3:]); nk_ = _naehe(PK, B, np.full(len(PK), i)); kf = kernfarbe or farben; T = ton(PK, OK, nk_, 0.13 * tk) * (0.55 if not fern() else 0.80) - (0.10 if not fern() else 0.02)
            drin = (nk_ < 0.80)[kk.F].all(1)
            if fern() or mittel():   # jede Fläche ein Blattbüschel: eigener Ton, leicht gekippt – kein glatter Ballon
                F = kk.F[~drin]; F = F[np.linalg.norm(np.cross(PK[F[:, 1]] - PK[F[:, 0]], PK[F[:, 2]] - PK[F[:, 0]]), axis=1) > 1e-9]; q = len(F); fl = norm(np.cross(PK[F[:, 1]] - PK[F[:, 0]], PK[F[:, 2]] - PK[F[:, 0]])); fl *= np.sign((fl * OK[F].mean(1)).sum(1))[:, None]; tf = g.uniform(-0.30, 0.22, q) if fern() else g.normal(0, 0.10, q); ec = np.array([-0.07, 0.10, -0.03])[(np.arange(3)[None] + g.integers(0, 3, (q, 1))) % 3]
                Tq = (T[F] + tf[:, None] + ec).reshape(-1); m = m + M(PK[F].reshape(-1, 3), norm(OK[F].reshape(-1, 3) + np.repeat(fl, 3, 0) * 0.9), np.tile(streif('weiss', np.zeros(1), 0.5), (3 * q, 1)), np.clip(rampe(kf, Tq) * (0.74 if fern() else 0.68), 0, 1), np.zeros(3 * q), np.arange(3 * q).reshape(-1, 3)).stoff(mat); out.append(m); continue
            m = m + M(PK, OK, (kk.U * [2.2, 1] if not (fern() or mittel()) else streif('weiss', kk.U[:, 0] * 0, 0.5)), np.clip(rampe(kf, T) * (0.68 if fern() or mittel() else 1), 0, 1), kk.G * 0, kk.F[~drin]).stoff(mat)
        out.append(m)
    return out


# ------------------------------------------------------------------ Stämme und Äste
def stamm(pfad, radien, n=16, stoff='rinde', c='#a07a5a', wurzel=0.0, wh=0.6, lappen=5, rille=0.05, dreh_=0.0, seed=1, seg=5, skal=1.0, zu=True, mat='rinde', dunkel=0.72, moos=None):
    """Stamm entlang pfad (Punkte) mit Halbmessern je Punkt. wurzel = Wurzelanlauf (Faktor), rille = Tiefe der Rindenfurchen."""
    A = spline(pfad, je(voll=seg, pc=max(2, seg - 2), pcm=1)); t = np.linspace(0, 1, len(radien)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; sp = np.asarray(pfad, float); s0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(sp, axis=0), axis=1))]
    R = lambda q: float(np.interp(q, s0 / s0[-1], radien)); nn = max(3, je(voll=n, pc=max(6, int(n * 0.6)), pcm=max(4, n // 3), pcf=4, q=max(5, n // 3), qm=4, qf=4)); m = rohr(A, R, nn / max(S.q, 1e-6), stoff, None, zu=zu and nah(), skal=skal); k = nn + 1; L = len(A)
    if len(m.P) >= L * k and (wurzel or rille or dreh_):
        P = m.P[:L * k].reshape(L, k, 3); d = P - A[:, None]; w = np.linspace(0, TAU, k)[None]; q = (s / s[-1])[:, None]; g = np.random.default_rng(seed); ph = g.uniform(0, TAU, 6); f = np.ones((L, k))
        if wurzel: f = f + wurzel * np.exp(-s[:, None] / wh) * (0.42 + 0.58 * np.clip(np.cos(lappen * w + ph[0] + 0.8 * np.sin(w + ph[1])), -0.25, 1)) ** 1.0
        if rille and nah(): f = f + rille * (np.sin(7 * w + ph[2] + 5 * q * (1 + dreh_ * 3)) * 0.6 + np.sin(13 * w + ph[3] - 7 * q) * 0.4 + 0.5 * np.sin(3 * w + ph[4] + 9 * q))
        P = A[:, None] + d * f[..., None]; P[:, -1] = P[:, 0]; alt = m.P[:L * k].copy(); m.P[:L * k] = P.reshape(-1, 3)
        for i in range(L * k, len(m.P)):   # Deckelränder mit der Rinde mitnehmen, sonst klafft am Ende ein Spalt
            e = np.abs(alt - m.P[i]).sum(1); j = e.argmin()
            if e[j] < 1e-6: m.P[i] = m.P[j]
        Fs = m.F[(m.F < L * k).all(1)]; N = normalen(m.P[:L * k], Fs); m.N[:L * k] = N
    y = np.clip(np.interp(m.P[:, 1], [m.P[:, 1].min(), m.P[:, 1].min() + 1.4], [0, 1]), 0, 1)[:, None]; g = np.random.default_rng(seed + 5); z = 1 + 0.10 * np.sin(m.P @ g.normal(0, 3.2, 3))[:, None]; m.C = m.C * (dunkel + (1 - dunkel) * y) * z * lin(c)
    if moos: u = np.clip((m.N @ np.array([0.5, 0.35, -0.6]) - 0.05) * 2.0, 0, 1) * np.clip(1 - m.P[:, 1] / 2.6, 0, 1); m.C = m.C * (1 - u[:, None]) + lin(moos) * m.C.mean(1, keepdims=True) * 4.2 * u[:, None]
    m.C = np.clip(m.C, 0, 1); return m.stoff(mat)


def bei(A, t):
    A = np.asarray(A, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; return np.array([np.interp(t * s[-1], s, A[:, k]) for k in range(3)])


def aeste(a, pfad, radien, ziele, c, stoff='rinde', rf=0.42, ab=0.30, bis=0.92, heb=0.18, zweige=2, seed=3, n=8, mat='rinde', **k):
    """Äste vom Stamm zu den Zielpunkten (z. B. Mitten der Laubwolken); merkt sich Punkte am Holz für Nester."""
    g = np.random.default_rng(seed); A = spline(np.asarray(pfad, float), 6 if S.q > 0 else 6); y = A[:, 1]; out = M(); Z = np.asarray(ziele, float)[:, :3]
    if fern(): return out
    for z in Z:
        yy = np.clip(z[1] - np.hypot(z[0] - A[-1, 0], z[2] - A[-1, 2]) * g.uniform(0.45, 0.75) - 0.2, y[0] + (y[-1] - y[0]) * ab, y[0] + (y[-1] - y[0]) * bis); t = float(np.interp(yy, y, np.linspace(0, 1, len(A)))); p = bei(A, t); d = z - p; l = np.linalg.norm(d)
        if l < 0.25: continue
        r = float(np.interp(t, np.linspace(0, 1, len(radien)), radien)) * rf; mi = p + d * 0.5 + np.array([0, 1.0, 0]) * l * heb * 0.5 + g.normal(0, 0.05 * l, 3); Q = [p, p + d * 0.2 + [0, l * heb * 0.12, 0], mi, z]
        out = out + stamm(Q, [r * 1.25, r, r * 0.66, r * 0.25], n, stoff, c, rille=0.05 if S.art == 'voll' else 0, seg=3, zu=False, seed=int(g.integers(1e6)), mat=mat, dunkel=1.0)
        for q in (0.25, 0.4, 0.55, 0.7): h = bei(Q, q); a.holz.append(h)
        if nah() and S.art != 'q':
            for j in range(zweige): e = bei(Q, g.uniform(0.45, 0.8)); w = e + norm(d + g.normal(0, 0.8, 3) * l) * l * g.uniform(0.25, 0.45); out = out + stamm([e, (e + w) / 2 + g.normal(0, 0.04 * l, 3), w], [r * 0.42, r * 0.28, r * 0.08], max(5, n - 3), stoff, c, rille=0, seg=2, zu=False, seed=1, mat=mat, dunkel=1.0)
    return out


# ------------------------------------------------------------------ Nadelbäume
def nadelzweig(p, richt, l, br, farben, licht, g, haeng=0.35, paare=9, auf=0.0, mat='laub'):
    """Ein Zweig aus einer Achse und paarweisen Nadelbüscheln, hängt zur Spitze hin durch. Liefert (P, L, O, Länge, Breite, Farbe) für blaetter()."""
    pa = max(2, int(round(paare * je(voll=1, pc=0.55, pcm=0.32, pcf=0.0, q=0.32, qm=0.22, qf=0)))); t = np.linspace(0.12, 0.96, pa); richt = norm(np.asarray(richt, float)); s = norm(np.cross([0, 1.0, 0], richt)); fall = np.array([0, -1.0, 0])
    A = p + richt * (t * l)[:, None] + fall * (haeng * l * t ** 1.8)[:, None] + np.array([0, 1.0, 0]) * (auf * l * np.sin(np.pi * t))[:, None]; T = norm(richt + fall * (haeng * 1.8 * t ** 0.8)[:, None]); O = norm(np.cross(T, np.broadcast_to(s, T.shape))); O = O * np.sign(O[:, 1:2] + 1e-9)
    out = []; w = br * np.sin(np.clip(0.22 + 0.86 * t, 0, 1) * np.pi) ** 0.7
    for sg in (-1, 1): out.append((A, norm(T * 0.72 + s * sg * 0.80 + fall * 0.10), O, w, w * (0.40 + 0.9 / pa), rampe(farben, licht + 0.30 * t + g.normal(0, 0.05, pa))))
    ax = max(1, je(voll=2, pc=1, pcm=1)); u = np.linspace(0, 0.8, ax + 1)[:-1]; AA = p + richt * (u * l)[:, None] + fall * (haeng * l * u ** 1.8)[:, None]; TT = norm(richt + fall * (haeng * 1.8 * (u + 0.25) ** 0.8)[:, None]); ll = np.full(ax, l * (1.0 - u[-1] if ax == 1 else 0.62)); OO = norm(np.cross(TT, np.broadcast_to(s, TT.shape))); OO *= np.sign(OO[:, 1:2] + 1e-9)
    out.append((AA, TT, OO, ll, np.full(ax, br * (0.55 if not fern() else 1.35)), rampe(farben, licht + 0.18 * u))); return [np.concatenate([np.atleast_2d(o[k]) if k in (0, 1, 2, 5) else np.atleast_1d(o[k]) for o in out]) for k in range(6)]


def fernzweige(L, farben, form, schneeform=None, schneefarbe=None):
    """Zweige für die Ferne: je Zweig ein gezacktes, hängendes Blatt, auf Wunsch darauf eine schmale Schneedecke. L = [(Ansatz, Richtung, Länge, Breite, Hang, Licht, Schnee?)]"""
    P, C, F, o = [], [], [], 0
    def blatt(p, d, l, b, hg, X, hoch, farbe):
        nonlocal o
        q = norm(np.array([-d[2], 0, d[0]])); n = len(X); R = []
        for s, w in X:
            m = p + d * l * s + np.array([0, -hg * l * s ** 1.7 + hoch, 0])
            R += [m] if w == 0 else [m + q * b * w - np.array([0, 0.22 * b * w, 0]), m - q * b * w - np.array([0, 0.22 * b * w, 0])]
        P.append(np.array(R)); C.append(farbe(np.repeat([s for s, w in X], [1 if w == 0 else 2 for s, w in X]))); f = []; a = 0
        for (s0, w0), (s1, w1) in zip(X[:-1], X[1:]):
            c = a + (1 if w0 == 0 else 2); f += [[a, a + 1, c]] if w1 == 0 else [[a, c, c + 1]] if w0 == 0 else [[a, a + 1, c + 1], [a, c + 1, c]]; a = c
        F.append(np.array(f) + o); o += len(R)
    for p, d, l, b, hg, licht, sn in L:
        blatt(p, d, l, b, hg, form, 0, lambda s: rampe(farben, np.clip(licht + 0.18 * s - 0.05, 0, 1)))
        if sn and schneeform: blatt(p, d, l, b, hg, schneeform, 0.05 * l + 0.012, lambda s: rampe(schneefarbe, np.clip(0.92 - 0.16 * s, 0, 1)))
    return np.concatenate(P), np.concatenate(C), np.concatenate(F)


def nadelkrone(h0, h1, R, farben, quirle=20, je_quirl=9, seed=1, haeng=0.42, profil=None, neig=-0.05, achse=None, paare=10, br=0.36, auf=0.0, kern=True, mat='laub', drehen=0.0):
    """Quirle von Zweigen um die Achse zwischen h0 und h1; R = Halbmesser unten. Liefert Netze (untere, mittlere, obere Lage) für den Wind."""
    g = np.random.default_rng(seed); q_ = max(4, int(round(quirle * je(voll=1, pc=0.72, pcm=0.5, pcf=0.34, q=0.5, qm=0.4, qf=0.25)))); z_ = max(4, int(round(je_quirl * je(voll=1, pc=0.8, pcm=0.62, pcf=0.55, q=0.62, qm=0.56, qf=0.5)))); profil = profil or (lambda t: (1 - t) ** 0.85 * (0.94 + 0.06 * np.cos(t * 40)) + 0.04); lagen = [[], [], []]
    for i in range(q_):
        t = (i + 0.3) / q_; y = h0 + (h1 - h0) * t ** 0.92; c = np.array([0, y, 0]) if achse is None else np.array([*achse(y)[:1], y, *achse(y)[1:]]); rr = R * profil(t); zz = max(3, int(round(z_ * (0.55 + 0.45 * (1 - t)))))
        for k in range(zz):
            w = k * TAU / zz + i * 0.61 + g.uniform(-0.16, 0.16) + drehen * t; l = rr * g.uniform(0.86, 1.10); d = np.array([np.cos(w), neig + 0.55 * t ** 2, np.sin(w)]); licht = 0.10 + 0.36 * t + 0.10 * np.dot(d, [-0.4, 0, 0.5]) + g.normal(0, 0.05)
            lagen[min(2, int(t * 3))].append(nadelzweig(c + d * 0.04, d, l, max(0.10, br * l ** 0.75 * (q_ and (quirle / q_) ** 0.35)), farben, licht, g, haeng * (1 - 0.45 * t), paare, auf))
    if fern():   # wenige, aber richtig geformte hängende Zweige um einen schmalen Kern
        K, z = (15, 9) if S.art == 'pcf' else (12, 7); L = []
        for i in range(K):
            t = (1 - np.exp((i + 0.2) / K * np.log(0.3))) / 0.7; y = h0 + (h1 - h0) * t; c = np.array([0, y, 0]) if achse is None else np.array([achse(y)[0], y, achse(y)[1]]); rr = R * profil(t); zz = max(4, int(round(z * (0.52 + 0.48 * (1 - t)))))
            for k in range(zz): w = k * TAU / zz + i * 0.61 + g.uniform(-0.16, 0.16) + drehen * t; d = np.array([np.cos(w), neig + 0.7 * t ** 6, np.sin(w)]); L.append((c + d * 0.04, d, rr * g.uniform(0.9, 1.14), max(0.12, br * 1.7 * rr ** 0.72), haeng * (1 + 0.3 * t), 0.00 + 0.26 * t + 0.10 * np.dot(d, [-0.4, 0, 0.5]) + g.normal(0, 0.05), False))
        P, C, F = fernzweige(L, farben, ((0, 0), (.34, .50), (.50, .30), (.70, .36), (1, 0)) if S.art == 'pcf' else ((0, 0), (.45, .50), (1, 0))); o_ = np.zeros((len(P), 2)) if achse is None else np.array([achse(y) for y in P[:, 1]]); N = norm(np.c_[P[:, 0] - o_[:, 0], np.full(len(P), 0.45 * R), P[:, 2] - o_[:, 1]]); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); um = (fn * N[F].sum(1)).sum(1) < 0; F[um] = F[um][:, ::-1]; lagen = [[], [], []]; fernnetz = M(P, N, streif('weiss', P[:, 0] * 0, 0.5), C, None, F).stoff(mat)
    out = [fernnetz] if fern() else []
    for i, L in enumerate(lagen):
        if not L: continue
        X = [np.concatenate([o[k] for o in L]) for k in range(6)]; P = X[0]; aus = norm(np.c_[P[:, 0] - (0 if achse is None else np.array([achse(y)[0] for y in P[:, 1]])), np.full(len(P), 0.55 * R * 0.6), P[:, 2] - (0 if achse is None else np.array([achse(y)[1] for y in P[:, 1]]))])
        out.append(blaetter(P, X[1], X[2], X[3], X[4], X[5], 'nadel', je(voll=1, pc=0), 'halm', mat, 0.62, g, falz=0.22, haeng=0.16, licht=aus, quer=1.0, verl=(0.62, 1.30)))
    if kern:
        n = je(voll=16, pc=10, pcm=7, pcf=6, q=7, qm=6, qf=5); k_ = je(voll=9, pc=6, pcm=4, pcf=4, q=4, qm=3, qf=3); t = np.linspace(0, 1, k_ + 1); pr = np.stack([R * np.array([profil(x) for x in t]) * (0.46 if not fern() else 0.44), h0 + (h1 - h0) * t - 0.10 * R * (1 - t)], 1); pr = np.vstack([[0, pr[0, 1] + 0.1], pr, [0, h1 + 0.05]])
        kk = dreh(pr, n / max(S.q, 1e-6), 'moos', None, hart=180, laengs=False); kk.C = rampe(farben, 0.02 + (0.16 if not fern() else 0.24) * (kk.P[:, 1] - h0) / (h1 - h0) + (0 if not fern() else 0.03))
        if achse is not None: q = np.array([achse(y) for y in kk.P[:, 1]]); kk.P[:, 0] += q[:, 0]; kk.P[:, 2] += q[:, 1]
        out[0] = out[0] + kk.stoff(mat)
    return out


# ------------------------------------------------------------------ Halme, Stängel, Streifenblätter
def halme(P, R, h, br, farben, bieg=0.45, seg=None, stoff='halm', mat='gras', seed=1, falz=0.25, weich=0.62, form=None, feld=8, dreh_=0.0, nick=0.0, licht=0.0):
    """Gebogene Halme oder Streifenblätter: P Fußpunkte, R Neigungsrichtung (n,3 waagrecht), h Höhe je Halm, br Breite. Alles in einem Rutsch."""
    P = np.atleast_2d(P); n = len(P); g = np.random.default_rng(seed); seg = je(voll=7, pc=5, pcm=2, pcf=1, q=3, qm=2, qf=1) if seg is None else seg; t = np.linspace(0, 1, seg + 1); h = np.broadcast_to(h, n).astype(float); br = np.broadcast_to(br, n).astype(float); b = np.broadcast_to(bieg, n).astype(float)
    R = norm(np.atleast_2d(R)); w = (form or (lambda x: np.clip(1.02 - x, 0, 1) ** 0.55 * (0.72 + 0.6 * x * (1 - x) * 2)))(t); A = P[:, None] + np.array([0, 1.0, 0]) * (h[:, None, None] * (t[None, :, None] - (b[:, None, None] * 0.42 + nick) * t[None, :, None] ** 2.4)) + R[:, None] * (h * b)[:, None, None] * t[None, :, None] ** 1.9
    T = norm(np.gradient(A, axis=1)); s = norm(np.cross(np.array([0, 1.0, 0]), R))[:, None]; s = np.broadcast_to(s, T.shape)
    if dreh_: q = (dreh_ * t)[None, :, None] * g.choice([-1, 1], (n, 1, 1)); o = np.cross(s, T); s = s * np.cos(q) + o * np.sin(q)
    O = norm(np.cross(T, s)); O = O * np.where(O[..., 1:2].mean(1, keepdims=True) < 0, -1, 1); W = (br[:, None] * w[None] / 2)[..., None]; fa = falz if seg > 1 and S.art in ('voll', 'pc') else 0
    kern = fa > 0; V = [A - s * W + O * W * fa, A + s * W + O * W * fa] + ([A] if kern else []); PP = np.stack(V, 2); aus = norm(R * 0.35 + np.array([0, 1.0, 0]))[:, None, None]; NN = np.stack([norm(O * (1 - weich) - s * 0.25 + aus[:, :, 0] * weich), norm(O * (1 - weich) + s * 0.25 + aus[:, :, 0] * weich)] + ([norm(O * (1 - weich) + aus[:, :, 0] * weich)] if kern else []), 2)
    kn = g.integers(0, feld, n)[:, None, None]; v = np.array([0.04, 0.96] + ([0.5] if kern else []))[None, None]; U = streif(stoff, np.broadcast_to((kn + 0.02 + 0.96 * t[None, :, None]) / feld, PP.shape[:3]), np.broadcast_to(v, PP.shape[:3]))
    to = np.clip(licht + 0.08 + 0.80 * t[None, :, None] + g.normal(0, 0.09, (n, 1, 1)), 0, 1); C = rampe(farben, np.broadcast_to(to, PP.shape[:3])); q = 3 if kern else 2; i = np.arange(n * (seg + 1) * q).reshape(n, seg + 1, q); F = []
    for j in range(seg):
        for a, b_ in (((0, 2), (2, 1)) if kern else ((0, 1),)): e, f, c, d = i[:, j, a], i[:, j, b_], i[:, j + 1, b_], i[:, j + 1, a]; F += [np.stack([e, f, c], 1)] + ([np.stack([e, c, d], 1)] if j < seg - 1 or w[-1] > 0.02 else [])
    m = M(PP.reshape(-1, 3), NN.reshape(-1, 3), U.reshape(-1, 2), C.reshape(-1, 3), np.zeros(PP.size // 3), np.concatenate(F)); fn = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); um = (fn * m.N[m.F].sum(1)).sum(1) < 0; m.F[um] = m.F[um][:, ::-1]; return m.stoff(mat)


def stiel(pfad, r0=0.012, r1=0.006, c=('#3c7a2c', '#7ab84a'), n=6, seg=4, mat='gras', stoff='halm'):
    if fern(): n = 3; seg = 1
    m = rohr(spline(pfad, je(voll=seg, pc=max(1, seg - 1), pcm=1)), lambda t: r0 + (r1 - r0) * t, je(voll=n, pc=5, pcm=3) / max(S.q, 1e-6), stoff, None, zu=False); y = m.P[:, 1]; m.C = rampe(c, (y - y.min()) / max(1e-6, np.ptp(y))); m.K = m.K * 0; return m.stoff(mat)


def bluete(p, achse, r, n=6, farben=('#d04020', '#ff8050'), form='oval', auf=0.35, breite=0.62, lagen=1, mitte='#f6c840', mr=0.22, haeng=0.25, seed=1, mat='gras', falz=0.14, dreh_=0.0, weich=0.45):
    """Blüte an p, Öffnung entlang achse; auf: 0 = flach, 1 = geschlossen."""
    g = np.random.default_rng(seed); ax = norm(np.asarray(achse, float)); x = norm(np.cross(ax, [0.3, 0.2, 1.0])); y = np.cross(ax, x); out = M(); p = np.asarray(p, float); n_ = max(3, int(round(n * je(voll=1, pc=1, pcm=0.7, pcf=0.6, q=1, qm=0.7, qf=0.6)))); lg = 1 if not nah() else lagen
    for l in range(lg):
        w = (np.arange(n_) + 0.5 * l) * TAU / n_ + g.uniform(-0.07, 0.07, n_) + dreh_; d = x * np.cos(w)[:, None] + y * np.sin(w)[:, None]; a_ = auf + 0.28 * l; L = norm(d * (1 - a_) + ax * (0.12 + a_)); O = norm(ax * (1 - a_ * 0.6) - d * a_ * 0.7); rr = r * (1 - 0.22 * l) * g.uniform(0.92, 1.06, n_)
        out = out + blaetter(p + d * r * 0.05, L, O, rr, rr * breite * (n / n_), rampe(farben, g.uniform(0.25, 0.85, n_)), form, je(voll=3, pc=1, pcm=0), 'bluete', mat, weich, g, falz, haeng, quer=1.0, verl=(0.72, 1.18))
    if mitte:
        k = kugel(r * mr, je(voll=14, pc=9, pcm=6, pcf=4, q=6, qm=4, qf=4) / max(S.q, 1e-6), 'pilz', mitte, sy=0.6).mat(np.stack([x, ax, -y], 1)).t(*(p + ax * r * 0.05)); out = out + k.stoff(mat)
        if S.art == 'voll': q = fib(26)[:13]; out = out + sum((kugel(r * 0.035, 6, 'pilz', mitte).t(*(p + ax * r * (0.10 + 0.12 * v[1]) + (x * v[0] + y * v[2]) * r * mr * 1.05)) for v in q), M()).stoff(mat)
    return out

"""Formen und Schreiber für die Angriffseffekte der Reifkrone (RuneFX-Format: gate_<phase>, Gelenke <phase>_<i>, Stoffe Core und Glow).
Zwei Fassungen aus einer Quelle: PC (fein) und mobil (Quest). je(pc, q) wählt aus. Licht, Facetten und Kanten sind in die Eckfarben gerechnet, denn beide Stoffe sind unbeleuchtet.
Flug und Kegel zeigen nach -Z, Flächen haben Radius 1."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', '..', '..', 'azgoroth', 'Quelle'))
from gltf import GLB, quat_euler, qfix

LEICHT = False
def setze(q): global LEICHT; LEICHT = q
je = lambda pc, q: q if LEICHT else pc
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
ease = lambda x: (lambda c: c * c * (3 - 2 * c))(np.clip(x, 0, 1))
out = lambda x: 1 - (1 - np.clip(x, 0, 1)) ** 3
pop = lambda u, a, b, c, d: ease((u - a) / max(1e-6, b - a)) * (1 - ease((u - c) / max(1e-6, d - c)))
feder = lambda u, a, b: (lambda x: 1 - np.exp(-5.5 * x) * np.cos(9 * x))(np.clip((u - a) / max(1e-6, b - a), 0, 1.6))   # schnellt über das Ziel hinaus und schwingt aus
rnd = lambda s: np.random.default_rng(s)
TAU = 2 * np.pi
E3 = np.ones(3)

# Farbverläufe: Eis (deckend, dunkel nach hell), Frostlicht (additiv, innen nach außen), Polarlicht, Nebel
EIS = [(0, '#174a9c'), (0.3, '#2f82cf'), (0.55, '#6dc0ee'), (0.78, '#b9ecfd'), (1, '#ffffff')]
TIEF = [(0, '#0e2f74'), (0.35, '#1f5fb4'), (0.65, '#4aa2e2'), (0.88, '#9ee0fa'), (1, '#f2fdff')]
LICHT = [(0, '#f4feff'), (0.2, '#a8f0ff'), (0.5, '#45c4f5'), (0.8, '#2478d8'), (1, '#1c3fa8')]
POLAR = [(0, '#f6fdff'), (0.25, '#a4f4ff'), (0.55, '#5aa8ff'), (0.8, '#7a6cf0'), (1, '#5a38b8')]
NEBEL = [(0, '#bfe6fb'), (0.5, '#6fb0dc'), (1, '#2f62a0')]
WEISS = [(0, '#ffffff'), (1, '#9fe4ff')]
WARN = [(0, '#fff2dc'), (0.22, '#ffbe84'), (0.55, '#ff7a3e'), (1, '#d8341c')]                    # Ansagekreise: warmes Rot, auf Schnee und Eis sofort lesbar
WARNK = [(0, '#8e1f12'), (0.45, '#ee4f24'), (0.8, '#ff9a58'), (1, '#ffe2c0')]


def ramp(t, st):
    x = [s[0] for s in st]; c = np.array([hexc(s[1]) for s in st]); return np.stack([np.interp(t, x, c[:, k]) for k in range(3)], -1)


def rot(rx=0, ry=0, rz=0):
    x, y, z = np.radians([rx, ry, rz]); X = np.array([[1, 0, 0], [0, np.cos(x), -np.sin(x)], [0, np.sin(x), np.cos(x)]]); Y = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]]); Z = np.array([[np.cos(z), -np.sin(z), 0], [np.sin(z), np.cos(z), 0], [0, 0, 1]])
    return Z @ Y @ X


class Netz:
    def __init__(self, V, F, C, A=1.0):
        self.V = np.asarray(V, float).reshape(-1, 3); self.F = np.asarray(F, np.int64).reshape(-1, 3); n = len(self.V); self.C = np.broadcast_to(np.asarray(C, float), (n, 3)).copy(); self.A = np.broadcast_to(np.asarray(A, float), (n,)).copy()

    def __add__(self, o): return Netz(np.vstack([self.V, o.V]), np.vstack([self.F, o.F + len(self.V)]), np.vstack([self.C, o.C]), np.r_[self.A, o.A])
    def _mit(self, V):
        m = Netz(V, self.F, self.C, self.A)
        if hasattr(self, 'quer'): m.quer, m.rw = self.quer, self.rw   # Querlage der Welle oder Klinge (0 innen, 1 außen) für stoss() und hieb()
        return m

    def t(self, *d): return self._mit(self.V + np.array(d, float))
    def s(self, *k): return self._mit(self.V * np.array(k if len(k) == 3 else k * 3, float))
    def r(self, x=0, y=0, z=0): return self._mit(self.V @ rot(x, y, z).T)
    def hin(self, d):
        """+Y nach Richtung d drehen."""
        d = np.asarray(d, float) / np.linalg.norm(d); return self.r(np.degrees(np.arccos(np.clip(d[1], -1, 1))), np.degrees(np.arctan2(d[0], d[2])), 0)


def total(ms):
    o = np.cumsum([0] + [len(m.V) for m in ms]); return Netz(np.vstack([m.V for m in ms]), np.vstack([m.F + k for m, k in zip(ms, o)]), np.vstack([m.C for m in ms]), np.concatenate([m.A for m in ms]))


def gitter(nu, nv, zu=False):
    i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv if zu else nv - 1), indexing='ij'); a = (i * nv + j).ravel(); b = (i * nv + (j + 1) % nv).ravel(); return np.vstack([np.stack([a, b, b + nv], 1), np.stack([a, b + nv, a + nv], 1)])


# ---------------------------------------------------------------------- Eiskörper (deckend, geschliffene Facetten)
SONNE = np.array([0.36, 0.80, 0.48]) / np.linalg.norm([0.36, 0.80, 0.48])


def _facetten(quads, st, mitte=None, hell=None, hoehe=None):
    """Vierecke (n,4,3) flach schattieren; hell je Viereck (Kantenschliff), hoehe je Ecke (0..1) für den Verlauf."""
    Q = np.asarray(quads, float); n = np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]); l = np.linalg.norm(n, axis=1, keepdims=True); n = n / np.maximum(l, 1e-12)
    m = Q.mean(1) - (0 if mitte is None else mitte); fl = np.einsum('ij,ij->i', n, m) < 0; n[fl] *= -1
    s = 0.44 + 0.34 * (n @ SONNE) + 0.16 * (n @ np.array([-0.7, 0.1, 0.7])); S = np.repeat(s[:, None], 4, 1) + (0 if hoehe is None else (hoehe - 0.5) * 0.42)
    if hell is not None: S = S + (np.clip(1.06 - S, 0, 1) * np.asarray(hell)[:, None])
    k = len(Q); i = np.arange(k) * 4; F = np.vstack([np.stack([i, i + 1, i + 2], 1), np.stack([i, i + 2, i + 3], 1)]); return Netz(Q.reshape(-1, 3), F, ramp(np.clip(S.ravel(), 0, 1), st))


def kristall(h=0.5, r=0.08, seed=1, n=6, st=EIS, spitze=0.34, ringe=None, unten=False):
    """Bergkristall aus Eis: sechsseitige Säule mit geschliffenen Kanten, Wachstumsstufen und schräger Spitze. Fuß bei 0, Spitze +Y; unten=True: auch unten spitz."""
    g = rnd(seed); fein = not LEICHT; n = n if fein else min(n, 6); ph = np.arange(n) / n * TAU + g.uniform(-0.16, 0.16, n) + g.uniform(0, 6); R = r * g.uniform(0.82, 1.14, n); apex = np.array([g.uniform(-0.35, 0.35) * r, h, g.uniform(-0.35, 0.35) * r])
    if fein: d = 0.10; a = np.stack([ph - d, ph + d], 1).ravel(); R = np.repeat(R, 2); m = 2 * n
    else: a, m = ph, n
    sch = h * (1 - spitze) * (1 + 0.12 * np.cos(ph * 1.0 + seed)); sch = np.repeat(sch, 2) if fein else sch; k = ringe or (6 if fein else 2); q = np.linspace(0, 1, k); fac = 0.86 + 0.14 * q
    if fein: st_ = np.r_[0, np.sort(g.uniform(0.1, 0.9, k - 2)), 1]; q = st_; fac = 0.84 + 0.16 * q + g.uniform(-0.035, 0.035, k)
    ring = np.stack([np.stack([np.cos(a) * R * f, sch * t, np.sin(a) * R * f], 1) for t, f in zip(q, fac)]); hs = [np.full(m, t * 0.72) for t in q]; Q, H, W = [], [], []
    def band(A, B, ha, hb, w0=0.0):
        for j in range(m):
            j2 = (j + 1) % m; Q.append([A[j], A[j2], B[j2], B[j]]); H.append([ha[j], ha[j2], hb[j2], hb[j]]); W.append((0.8 if fein and j % 2 == 0 else 0.0) + w0)
    for i in range(k - 1): band(ring[i], ring[i + 1], hs[i], hs[i + 1], 0.10 * (i % 2) if fein else 0)
    ap = np.repeat(apex[None], m, 0)
    if fein: mi = ring[-1] * 0.42 + ap * 0.58; band(ring[-1], mi, hs[-1], hs[-1] + 0.12); band(mi, ap, hs[-1] + 0.12, np.full(m, 1.0), 0.15)
    else: band(ring[-1], ap, hs[-1], np.full(m, 1.0))
    if unten: ap0 = np.repeat(np.array([[0, -h * 0.28, 0]]), m, 0); band(ap0, ring[0], np.full(m, 0.55), hs[0] + 0.25)
    return _facetten(Q, st, np.array([0, h * 0.4, 0]), W, np.array(H))


def splitter(L=0.3, r=0.04, seed=1, st=EIS):
    """Scharfer Eissplitter, beidseitig spitz (von -0,3 L bis 0,7 L entlang +Y)."""
    g = rnd(seed); n = je(5, 4); a = np.arange(n) / n * TAU + g.uniform(-0.25, 0.25, n); R = r * g.uniform(0.65, 1.25, n); y = g.uniform(-0.05, 0.12, n) * L
    if LEICHT: m, aa, RR, yy, w = n, a, R, y, np.zeros(n)
    else: aa = np.stack([a - 0.13, a + 0.13], 1).ravel(); RR = np.repeat(R, 2); yy = np.repeat(y, 2); m = 2 * n; w = np.tile([0.85, 0.0], n)
    P = np.stack([np.cos(aa) * RR, yy, np.sin(aa) * RR], 1); o = np.repeat([[g.uniform(-.3, .3) * r, 0.7 * L, g.uniform(-.3, .3) * r]], m, 0); u = np.repeat([[0, -0.3 * L, 0]], m, 0); j = np.arange(m); k = (j + 1) % m
    return _facetten(np.vstack([np.stack([P[j], P[k], o[k], o[j]], 1), np.stack([u[j], u[k], P[k], P[j]], 1)]), st, None, np.r_[w, w], np.vstack([np.stack([0 * yy + .45, 0 * yy + .45, 0 * yy + .95, 0 * yy + .95], 1), np.stack([0 * yy + .2, 0 * yy + .2, 0 * yy + .45, 0 * yy + .45], 1)]))


def kugel(sub=3):
    p = (1 + 5 ** 0.5) / 2; V = np.array([(-1, p, 0), (1, p, 0), (-1, -p, 0), (1, -p, 0), (0, -1, p), (0, 1, p), (0, -1, -p), (0, 1, -p), (p, 0, -1), (p, 0, 1), (-p, 0, -1), (-p, 0, 1)], float); V /= np.linalg.norm(V[0])
    F = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    for _ in range(sub):
        E = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u, inv = np.unique(E, axis=0, return_inverse=True); M = V[u].sum(1); M /= np.linalg.norm(M, axis=1, keepdims=True); m = inv.ravel().reshape(3, -1) + len(V); V = np.vstack([V, M])
        F = np.vstack([np.stack(x, 1) for x in ((F[:, 0], m[0], m[2]), (F[:, 1], m[1], m[0]), (F[:, 2], m[2], m[1]), (m[0], m[1], m[2]))])
    return V, F


def eisblock(r=0.4, seed=1, flaechen=22, sub=None, schnee=0.0, st=EIS):
    """Gebrochener Eisblock: Kugel an zufälligen Ebenen abgeschlagen, Kanten hell geschliffen, innen Risse; schnee > 0 legt ein Polster auf die Oberseite."""
    g = rnd(seed); sub = je(4, 1) if sub is None else sub; V, F = kugel(sub); f = flaechen if sub > 1 else 11; i = np.arange(f) + 0.5; y = 1 - 2 * i / f; p = i * 2.39996; N = np.stack([np.cos(p) * np.sqrt(1 - y * y), y, np.sin(p) * np.sqrt(1 - y * y)], 1) + g.normal(0, 0.24, (f, 3)); N /= np.linalg.norm(N, axis=1, keepdims=True); D = g.uniform(0.70, 0.98, f)
    c = V @ N.T; T = np.where(c > 0.12, D / np.maximum(c, 0.12), 9.0); o = np.argsort(T, 1); t0 = np.take_along_axis(T, o[:, :1], 1)[:, 0]; t1 = np.take_along_axis(T, o[:, 1:2], 1)[:, 0]; rad = np.minimum(t0, 1.12); N0 = N[o[:, 0]]; kante = ease(1 - (t1 - t0) / (0.085 if sub > 3 else 0.12)); rad = rad * (1 - 0.018 * kante)
    P = V * rad[:, None]; s = 0.42 + 0.36 * (N0 @ SONNE) + 0.14 * (N0 @ np.array([-0.7, 0.1, 0.7])); w = np.abs(np.sin(P @ np.array([5.1, 2.3, -3.7]) + 2.0 * np.sin(P @ np.array([-2.2, 4.4, 3.1]) + seed))); riss = np.clip(1 - w / 0.16, 0, 1) if sub > 3 else 0 * w; s = s + 0.08 * np.sin(P @ np.array([7.0, 11.0, -6.0]) + seed)
    s = s + np.clip(1.02 - s, 0, 1) * np.maximum(0.78 * kante, 0.22 * riss); C = ramp(np.clip(s, 0, 1), st)
    if schnee > 0:
        k = np.clip((N0[:, 1] * 0.5 + V[:, 1] * 0.5 - 0.42 + 0.10 * np.sin(V @ np.array([6.0, 0, 5.0]) + seed)) * 7, 0, 1); P = P + np.array([0, 1, 0]) * (k * schnee * (1 + 0.25 * np.sin(V @ np.array([9.0, 0, -7.0]))))[:, None]; C = C * (1 - k[:, None]) + (ramp(np.clip(0.55 + 0.5 * V[:, 1], 0, 1), [(0, '#9fc6ea'), (1, '#ffffff')])) * k[:, None]
    if sub > 2: return Netz(P * r, F, C)
    Q = P[F]; n = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); s = np.clip(0.46 + 0.40 * (n @ SONNE) + 0.14 * (n @ np.array([-0.7, 0.1, 0.7])), 0, 1); cc = ramp(s, st)   # leichte Fassung: jedes Dreieck eine Facette
    if schnee > 0: k = np.clip((n[:, 1] - 0.55) * 6, 0, 1)[:, None]; cc = cc * (1 - k) + k * hexc('#f4fbff')
    return Netz(Q.reshape(-1, 3) * r, np.arange(len(F) * 3).reshape(-1, 3), np.repeat(cc, 3, 0))


def drehkoerper(prof, n=12, st=EIS, riefen=0.0, seed=1, a=1.0, hell=0.0, kanten=0):
    """Rotationskörper um +Y aus (r, y, Farbwert); riefen = Wellen im Umfang, kanten = n-eckiger Schliff."""
    p = np.array(prof, float); ph = np.linspace(0, TAU, n, endpoint=False); f = 1 + riefen * np.sin(ph * 3 + seed) + riefen * 0.7 * np.sin(ph * 5 + 2 * seed)
    if kanten: f = f * np.cos(np.pi / kanten) / np.cos((ph % (TAU / kanten)) - np.pi / kanten)
    V = np.array([[np.cos(q) * r * k, y, np.sin(q) * r * k] for r, y, _ in p for q, k in zip(ph, f)]); s = np.repeat(p[:, 2], n) + 0.17 * np.tile(np.cos(ph - 0.9), len(p)) + hell; return Netz(V, gitter(len(p), n, True), ramp(np.clip(s, 0, 1), st), a)


def zapfen(L=1.0, r=0.12, seed=1, st=EIS, grob=1):
    """Eiszapfen: Spitze bei 0, wächst nach +Y dicker, mit Tropfringen, Riefen und abgebrochenem Kopf."""
    g = rnd(seed); k = je(26 // grob, 5); t = np.linspace(0, 1, k); w = 0.07 * np.sin(t * 46 / grob + seed) + 0.05 * np.sin(t * 27 / grob) if not LEICHT else 0 * t; R = r * (0.02 + 0.98 * t ** 0.72) * (1 + w); pr = [(R[i], L * t[i], 0.92 - 0.62 * t[i] + 1.6 * w[i]) for i in range(k)] + [(r * 0.72, L * 1.035, 0.95), (0.0, L * 1.02, 0.6)]; return drehkoerper(pr, je(18 if grob == 1 else 11, 6), st, je(0.055, 0), seed)


# ---------------------------------------------------------------------- Schneeflocken und Eisblumen
def _strich(p, q, w0, w1, dicke=0.0):
    """Schmaler, zulaufender Balken zwischen p und q in der XY-Ebene; dicke > 0 gibt ihm einen Grat nach +Z und -Z."""
    p, q = np.asarray(p, float), np.asarray(q, float); d = q - p; n = np.array([-d[1], d[0]]) / max(1e-9, np.hypot(*d)); a, b, c, e = p + n * w0, p - n * w0, q - n * w1, q + n * w1; z = lambda v, h=0.0: [v[0], v[1], h]
    if dicke <= 0: return [[z(a), z(b), z(c), z(e)]]
    m0, m1 = z(p, dicke), z(q, dicke * 0.5); return [[z(a), m0, m1, z(e)], [m0, z(b), z(c), m1]]


def flocke(r=0.1, seed=1, art='klein', a=1.0, st=WEISS, w=None):
    """Schneeflocke in der XY-Ebene: sechs gefiederte Arme um eine Sechseckplatte. art: held (Grat und Doppelfieder), klein, mini (12 bis 18 Dreiecke)."""
    g = rnd(seed); V, F, T = [], [], []; art = art if not LEICHT else ('klein' if art == 'held' else 'mini'); q = []; x1 = g.uniform(0.26, 0.4); x2 = g.uniform(0.52, 0.68); x3 = g.uniform(0.8, 0.88); l1, l2, l3 = g.uniform(0.2, 0.36), g.uniform(0.2, 0.34), g.uniform(0.08, 0.16); w = r * (w or 0.034 if w or art == 'held' else 0.045 if art == 'klein' else 0.075); d = r * 0.05 if art == 'held' else 0
    for k in range(6):
        c, s = np.cos(k * TAU / 6), np.sin(k * TAU / 6); R = np.array([[c, -s], [s, c]]); f = lambda x, y: R @ np.array([x, y]) * r
        q += _strich(f(0.08, 0), f(1, 0), w, w * 0.25, d)
        aeste = [(x2, l2)] if art == 'mini' else [(x1, l1), (x2, l2), (x3, l3)]
        for x, l in aeste:
            for sg in (1, -1):
                e = (x + l * 0.5, sg * l * 0.866); q += _strich(f(x, 0), f(*e), w * 0.8, w * 0.2, d * 0.7)
                if art == 'held':
                    for z in (0.45, 0.7): b = (x + l * 0.5 * z, sg * l * 0.866 * z); q += _strich(f(*b), f(b[0] + l * 0.26, b[1]), w * 0.5, w * 0.12, d * 0.4)
        if art != 'mini':
            for i0, i1, br in ((0.0, 0.13, 1), (0.17, 0.2, 0)):
                p0, p1 = np.array([i1, 0]), np.array([i1 * 0.5, i1 * 0.866]); u0, u1 = p0 * (i0 / i1), p1 * (i0 / i1); q.append([[*f(*u0), 0], [*f(*p0), 0], [*f(*p1), 0], [*f(*u1), 0]])
    Q = np.array(q, float).reshape(-1, 3); i = np.arange(len(Q) // 4) * 4; t = np.linalg.norm(Q[:, :2], axis=1) / r; hell = (np.abs(Q[:, 2]) > 1e-9) * 0.4; return Netz(Q, np.vstack([np.stack([i, i + 1, i + 2], 1), np.stack([i, i + 2, i + 3], 1)]), ramp(np.clip(t * 0.9 - hell, 0, 1), st), a * (1 - 0.35 * t))


def eisblume(n=9, seed=1, r=1.0, a=0.9, st=LICHT, r0=0.05, bogen=(0, TAU), tiefe=2, y=0.02, paare=None, breite=0.016):
    """Eisblumen am Boden (XZ): Farnwedel aus Frost, von der Mitte nach außen; tiefe = Fiederstufen."""
    g = rnd(seed); P, C, A = [], [], []; tiefe = min(tiefe, je(3, 2)); paare = paare or je(11, 4)
    def ast(p, w, L, b, d, u0):
        k = {0: je(9, 4), 1: je(4, 2)}.get(d, 2); t = np.linspace(0, 1, k); kr = g.uniform(-0.5, 0.5) * (0.5 if d == 0 else 0.35); an = w + kr * t; pts = np.asarray(p, float) + np.cumsum(np.stack([np.cos(an), np.sin(an)], 1) * L / (k - 1), 0) - np.stack([np.cos(an), np.sin(an)], 1)[0] * L / (k - 1); br = b * (1 - t) ** 0.8 + b * 0.1
        nr = np.stack([-np.sin(an), np.cos(an)], 1)
        for i in range(k - 1): P.append([pts[i] + nr[i] * br[i], pts[i] - nr[i] * br[i], pts[i + 1] - nr[i + 1] * br[i + 1], pts[i + 1] + nr[i + 1] * br[i + 1]]); ua, ub = u0 + (1 - u0) * t[i], u0 + (1 - u0) * t[i + 1]; C.append([ua, ua, ub, ub]); A.append([1 - 0.75 * ua ** 2] * 2 + [1 - 0.75 * ub ** 2] * 2)
        if d + 1 >= tiefe: return
        m = paare if d == 0 else je(5, 2)
        for j in range(m):
            q = (j + 0.7) / (m + 0.4); pq = np.array([np.interp(q, t, pts[:, 0]), np.interp(q, t, pts[:, 1])]); wq = np.interp(q, t, an); l = L * (0.40 if d == 0 else 0.34) * np.sin(np.pi * (0.16 + 0.8 * q)) * g.uniform(0.75, 1.15)
            for sg in (1, -1): ast(pq, wq + sg * 1.0, l, b * 0.55, d + 1, u0 + (1 - u0) * q)
    for i in range(n): w = bogen[0] + (i + g.uniform(-0.18, 0.18)) / n * (bogen[1] - bogen[0]); L = (r - r0) * g.uniform(0.78, 1.0); ast((np.cos(w) * r0, np.sin(w) * r0), w, L, breite * r, 0, 0)
    Q = np.array(P); V = np.stack([Q[..., 0], np.full(Q.shape[:2], y), Q[..., 1]], -1).reshape(-1, 3); i = np.arange(len(Q)) * 4; return Netz(V, np.vstack([np.stack([i, i + 2, i + 1], 1), np.stack([i, i + 3, i + 2], 1)]), ramp(np.array(C).ravel(), st), a * np.array(A).ravel())


# ---------------------------------------------------------------------- Licht, Nebel, Klingen, Wellen (additiv)
def scheibe(r=1.0, st=LICHT, n=None, ringe=None, a=0.8, power=1.6, noise=0.2, seed=1, r0=0.0):
    n = n or je(32, 10); ringe = ringe or je(7, 3); g = rnd(seed); ph = np.linspace(0, TAU, n, endpoint=False); w = 1 + noise * sum(g.uniform(0.2, 0.5) * np.sin(k * ph + g.uniform(0, 6)) for k in (2, 3, 5, 7)); q = np.linspace(r0, 1, ringe)[:, None]; R = r * q * (1 + (w - 1) * q)
    V = np.stack([R * np.cos(ph), R * np.sin(ph), 0 * R], -1).reshape(-1, 3); t = np.repeat((q[:, 0] - r0) / (1 - r0), n); return Netz(V, gitter(ringe, n, True), ramp(t, st), a * (1 - t) ** power if r0 == 0 else a * np.sin(np.pi * t) ** power)


boden = lambda r=1.0, st=LICHT, a=0.4, y=0.015, **k: scheibe(r, st, a=a, **k).r(-90, 0, 0).t(0, y, 0)
def puff(r=1.0, st=LICHT, a=0.5, seed=1, n=None, ringe=None):
    m = scheibe(r, st, n, ringe, a, seed=seed); return m + scheibe(r, st, n, ringe, a, seed=seed + 1).r(0, 90, 0) + scheibe(r, st, n, ringe, a, seed=seed + 2).r(90, 0, 0) if not LEICHT else m + scheibe(r, st, n, ringe, a, seed=seed + 1).r(0, 90, 0)


def zunge(L=1.0, w=0.2, st=LICHT, a=0.55, seed=1, nu=None, nv=None, blatt=None, bend=0.18, fein=0.0):
    """Lodernde Zunge entlang +Y aus gekreuzten, geschwungenen Blättern; fein = Strähnen."""
    nu = nu or je(18, 6); nv = nv or je(7, 3); blatt = blatt or je(3, 2); g = rnd(seed); u = np.linspace(0, 1, nu); v = np.linspace(-1, 1, nv); p1, p2 = g.uniform(0, 6, 2); ms = []
    cx = bend * L * u ** 1.4 * np.sin(4.5 * u + p1); cz = bend * L * u ** 1.4 * np.sin(5 * u + p2); wd = w * np.sin(np.pi * np.clip(0.12 + 0.88 * u, 0, 1)) ** 0.7 * (1 - 0.55 * u) * (1 + 0.25 * np.sin(9 * u + p1))
    for k in range(blatt):
        an = np.pi * k / blatt; V = np.stack([cx[:, None] + np.cos(an) * wd[:, None] * v, np.repeat(L * u[:, None], nv, 1), cz[:, None] + np.sin(an) * wd[:, None] * v], -1).reshape(-1, 3); uu = np.repeat(u, nv); vv = np.tile(np.abs(v), nu); sg = np.tile(v, nu)
        ms.append(Netz(V, gitter(nu, nv), ramp(np.clip(uu * 0.85 + vv * 0.3, 0, 1), st), a * (1 - vv ** 2 if nv > 3 else 1 - vv) * np.minimum(1, uu * 7) * (1 - uu) ** 0.8 * (1 - fein * (0.5 + 0.5 * np.sin(sg * 9 + uu * 5 + p1)))))
    return total(ms)


strahl = lambda L=1.0, w=0.02, st=WEISS, a=1.0, seed=1: zunge(L, w, st, a, seed, je(7, 3), 3, 2, 0.0)


_querlage = lambda rad, a, b: 1 - np.clip((b / np.maximum(rad, 1e-6) - 1) / (b / a - 1), 0, 1)   # Gewicht so, dass jede Ecke beim Verklingen genau auf dem Außenradius b landet


def welle(r=1.0, w=0.2, st=LICHT, a=0.9, n=None, ringe=None, y=0.03, zacken=0, tiefe=0.12, hoehe=0.05, seed=1):
    """Druckwelle (Ring, XZ): innen weich, vorn hell; zacken = Eiszähne an der Vorderkante."""
    n = n or je(120, 28); ringe = ringe or je(8, 3); ph = np.linspace(0, TAU, n, endpoint=False); q = np.linspace(0, 1, ringe)[:, None]; z = 0
    if zacken: g = rnd(seed); s = ph / TAU * zacken + 1.1 * np.sin(3 * ph + seed) + 0.6 * np.sin(5 * ph + 2 * seed); i = np.floor(s).astype(int); h = (0.25 + 1.35 * g.uniform(0, 1, zacken * 2) ** 2)[i % zacken]; z = tiefe * h * (1 - np.abs(2 * (s - i) - 1)) ** 1.7   # ungleiche Zähne, unregelmäßige Abstände
    R = r - w + w * q + z * q ** 2 + 0 * ph; V = np.stack([R * np.cos(ph), y + hoehe * np.sin(np.pi * q) + 0 * R, R * np.sin(ph)], -1).reshape(-1, 3); t = np.repeat(q[:, 0], n); pp = np.tile(ph, ringe); str_ = 1 if n < 60 or not zacken else 0.55 + 0.45 * np.sin(pp * 37 + 2.5 * np.sin(pp * 11 + seed) + 5 * t) * (1 - t) + 0.45 * t   # Strähnen nach außen
    m = Netz(V, gitter(ringe, n, True), ramp(1 - t, st), a * t ** 1.6 * np.minimum(1, (1 - t) * 8 + 0.3) * str_); b_ = float(R.max()); m.quer, m.rw = _querlage(R.ravel(), max(r - w, 0.05), b_), (max(r - w, 0.05), b_); return m


def sichel(R=1.0, w=0.25, bogen=120, st=LICHT, a=0.9, nu=None, nv=None, kipp=0.0, seed=1, straehnen=0.55, spitz=0.6):
    """Hiebspur in der XZ-Ebene, Mitte bei -Z. Kopf (hell) bei +X, Schweif läuft nach -X aus; feine Strähnen entlang der Bahn; kipp hebt den Innenrand."""
    nu = nu or je(64, 16); nv = nv or je(13, 4); g = rnd(seed); f = np.linspace(0, 1, nu); p = np.radians((f - 0.5) * bogen)[:, None]; v = np.linspace(0, 1, nv); b = (w * np.sin(np.pi * np.clip(f, 0, 1) ** (1 / spitz * 0.75)) ** 0.75)[:, None]; r = R - b * (1 - v)
    V = np.stack([np.sin(p) * r, kipp * b * (1 - v), -np.cos(p) * r], -1).reshape(-1, 3); F = np.repeat(f, nv); W = np.tile(v, nu); s = 1 - straehnen * (0.5 + 0.5 * np.sin(W * 21 + g.uniform(0, 6) + 1.2 * np.sin(F * 5))) * (1 - W ** 3) if nv > 6 else 1
    m = Netz(V, gitter(nu, nv), ramp(np.clip(1 - W * 0.95 + 0.25 * (1 - F), 0, 1), st), a * F ** 0.9 * np.clip((1 - F) * 14, 0, 1) * (0.12 + 0.88 * W ** 1.7) * s); m.quer, m.rw = _querlage(r.ravel() if r.shape == (nu, nv) else np.broadcast_to(r, (nu, nv)).ravel(), R - w, R), (R - w, R); return m


def schneide(R=1.0, w=0.05, bogen=100, dick=0.02, st=EIS, nu=None, spitz=0.6):
    """Deckende Eisklinge zur Hiebspur: schmaler Bogen mit scharfem Grat (XZ, Kopf bei +X)."""
    nu = nu or je(44, 12); f = np.linspace(0, 1, nu); p = np.radians((f - 0.5) * bogen); b = w * np.sin(np.pi * f ** (1 / spitz * 0.75)) ** 0.8 + 1e-4; d = dick * b / w; a = np.stack([np.sin(p), 0 * p, -np.cos(p)], 1); Y = np.array([0, 1, 0]); A, I, O, U = a * R, a * (R - b)[:, None], a * (R - b * 0.45)[:, None] + Y * d[:, None], a * (R - b * 0.45)[:, None] - Y * d[:, None]; Q, W = [], []
    for i in range(nu - 1):
        for X, Z, h in ((A, O, 0.75), (O, I, 0.1), (A, U, 0.5), (U, I, 0.0)): Q.append([X[i], X[i + 1], Z[i + 1], Z[i]]); W.append(h)
    m = _facetten(Q, st, None, W); m.quer, m.rw = _querlage(np.hypot(m.V[:, 0], m.V[:, 2]), R - w, R), (R - w, R); return m


def band(windung=1.0, h=1.0, r0=0.3, r1=0.8, b=0.2, st=LICHT, a=0.6, ph=0.0, nu=None, nv=None, y0=0.0, seed=1):
    """Windband: Schraube von Radius r0 (unten) nach r1 (oben), Höhe h, Bandbreite b, mit Strähnen."""
    nu = nu or je(60, 16); nv = nv or je(9, 3); t = np.linspace(0, 1, nu)[:, None]; v = np.linspace(-1, 1, nv); an = ph + TAU * windung * t; r = r0 + (r1 - r0) * t + 0.05 * np.sin(9 * t + seed); V = np.stack([np.cos(an) * r + 0 * v, y0 + h * t + b * v * (0.4 + 0.6 * np.sin(np.pi * t)), np.sin(an) * r + 0 * v], -1).reshape(-1, 3); T = np.repeat(t[:, 0], nv); W = np.tile(v, nu)
    s = 0.45 + 0.55 * np.sin(W * 8 + 3 * np.sin(T * 6) + seed) ** 2 if nv > 5 else 1; return Netz(V, gitter(nu, nv), ramp(np.clip(np.abs(W) * 0.7 + 0.2, 0, 1), st), a * np.sin(np.pi * T) ** 0.8 * (1 - np.abs(W) ** (1.6 if nv > 3 else 1)) * s)


def vorhang(r=1.0, h=0.5, st=POLAR, a=0.5, n=None, m=None, seed=1, weit=0.12, falten=9):
    """Stehender Lichtvorhang (Ring): unten hell, läuft nach oben in Strahlen aus, wie Polarlicht."""
    n = n or je(120, 24); m = m or je(8, 3); g = rnd(seed); ph = np.linspace(0, TAU, n, endpoint=False); q = np.linspace(0, 1, m)[:, None]; f = 0.6 + 0.25 * np.sin(ph * falten + seed) + 0.15 * np.sin(ph * falten * 2 + 2 * seed) + 0.1 * np.sin(ph * falten * 3); R = r * (1 + 0.03 * np.sin(ph * falten + 1) + weit * q ** 1.5); H = h * f
    V = np.stack([R * np.cos(ph), q * H, R * np.sin(ph)], -1).reshape(-1, 3); t = np.repeat(q[:, 0], n); s = 0.55 + 0.45 * np.tile(np.sin(ph * falten * 4 + 3 * np.sin(ph * falten)), m); return Netz(V, gitter(m, n, True), ramp(t, st), a * (1 - t) ** 1.3 * (s if n > 40 else 1) * np.minimum(1, t * 12 + 0.55))


# ---------------------------------------------------------------------- Schreiber
class FX:
    def __init__(self, fid, name, wer, art, text): self.id, self.name, self.wer, self.art, self.text, self.ph = fid, name, wer, art, text, []

    def phase(self, name, dur, loop=False):
        p = dict(name=name, dur=dur, loop=loop, st=[], fn=[]); self.ph.append(p)
        def add(m, glow, fn=None, haut=None):
            """fn(u) -> t, r, s eines Gelenks. haut = (Gewichte (n, k), [fn1 … fnk]): Netz hängt weich an mehreren Gelenken (Wogen, Verdrehen)."""
            i = len(p['fn'])
            if haut is None: p['fn'].append(fn or (lambda u: {})); W = None
            else: W, fs = haut; p['fn'] += list(fs)
            p['st'].append((m, glow, i, W))
        return add

    def write(self, glb, js, fps=30):
        g = GLB('RuneFX'); mats = [g.material('Core', rough=1.0, double=True, unlit=True), g.material('Glow', rough=1.0, double=True, unlit=True, blend=True)]; info, gates = {}, {}
        for p in self.ph:
            gate = g.node('gate_' + p['name']); g.j['nodes'][gate]['scale'] = [0, 0, 0]; J = [gate]; tris = 0; prims = []
            for i in range(len(p['fn'])): j = g.node(f"{p['name']}_{i}"); g.add_child(gate, j); J.append(j)
            assert len(J) < 256, (self.id, p['name'], len(J))
            for glow in (False, True):
                sel = [x for x in p['st'] if x[1] == glow]
                if not sel: continue
                V = np.vstack([m.V for m, *_ in sel]); C = np.hstack([np.clip(np.vstack([m.C for m, *_ in sel]), 0, 1) ** 2.2, np.clip(np.concatenate([m.A for m, *_ in sel]), 0, 1)[:, None]]); o = np.cumsum([0] + [len(m.V) for m, *_ in sel]); F = np.vstack([m.F + k for (m, *_), k in zip(sel, o)])
                jj = np.zeros((len(V), 4), np.uint8); W = np.zeros((len(V), 4), np.float32)
                for (m, _, i, w), k in zip(sel, o):
                    if w is None: jj[k:k + len(m.V), 0] = i + 1; W[k:k + len(m.V), 0] = 1
                    else: w = np.asarray(w, float); w = w / w.sum(1, keepdims=True); c = w.shape[1]; assert c <= 4; jj[k:k + len(m.V), :c] = np.arange(i + 1, i + 1 + c); W[k:k + len(m.V), :c] = w
                F = F[np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1) > 1e-11]
                if glow: F = F[C[F, 3].max(1) > 0.004]   # unsichtbare Dreiecke kosten nur Füllrate
                key = np.round(np.hstack([V, C, jj, W]), 5); _, erst, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); F = inv.ravel()[F]; b, inv = np.unique(F, return_inverse=True); F = inv.reshape(-1, 3); sel_ = erst[b]; tris += len(F)
                prims.append({'pos': V[sel_], 'col': C[sel_], 'col16': True, 'joints': jj[sel_], 'weights': W[sel_], 'idx': F, 'mat': mats[glow]})
            sk = g.skin(J, [np.eye(4).reshape(-1)] * len(J), skeleton=gate); mn = g.node(p['name'], g.mesh(p['name'] + '_mesh', prims), skin=sk); g.j['scenes'][0]['nodes'] += [gate, mn]; gates[p['name']] = (gate, J); info[p['name']] = {'duration': round(p['dur'], 3), 'loop': p['loop'], 'triangles': tris}
        for p in self.ph:
            n = max(2, int(round(p['dur'] * fps)) + 1); T = np.linspace(0, p['dur'], n); ch = [(gt, 'scale', T[[0, -1]], np.full((2, 3), 1.0 if o == p['name'] else 0.0), 'STEP') for o, (gt, _) in gates.items()]
            for i, fn in enumerate(p['fn']):
                S = [fn(t / p['dur']) for t in T]; j = gates[p['name']][1][i + 1]
                for pa, vals, ruhe in (('translation', [np.asarray(s.get('t', (0, 0, 0)), float) for s in S], 0), ('rotation', qfix([quat_euler(*s.get('r', (0, 0, 0))) for s in S]), (0, 0, 0, 1)), ('scale', [np.broadcast_to(np.maximum(np.asarray(s.get('s', 1.0), float), 1e-4), 3) for s in S], 1)):
                    vals = np.array(vals)
                    if np.abs(vals - np.asarray(ruhe, float)).max() < 1e-6: continue   # Ruhelage steht schon im Knoten
                    ch.append((j, pa, T, vals) if np.ptp(vals, 0).max() > 1e-6 else (j, pa, T[[0, -1]], vals[[0, -1]]))
            g.animation(p['name'], ch)
        size = g.save(glb); json.dump({'id': self.id, 'parts': [p['name'] for p in self.ph], 'frames': {}, 'fps': fps, 'additive': True, 'clips': info, 'blend': {'Core': 'opaque', 'Glow': 'additive'}}, open(js, 'w'), indent=2, ensure_ascii=False); return size, info


# ---------------------------------------------------------------------- Bewegte Bausteine
def splitterregen(add, n, R, seed, L=0.2, auf=0.6, g=1.0, t0=0.0, t1=1.0, st=EIS, flach=0.0, boden=None):
    """Eissplitter fliegen im Bogen auseinander, taumeln und schmelzen weg."""
    r = rnd(seed)
    for k in range(n):
        d = r.normal(size=3); d[1] = abs(d[1]) * auf + 0.22 * (1 - flach); d /= np.linalg.norm(d); v = R * r.uniform(0.5, 1); l = L * r.uniform(0.5, 1.25); sp = r.uniform(-1, 1, 3) * 540; o = r.uniform(0, 360, 3)
        def fn(u, d=d, v=v, sp=sp, o=o):
            x = np.clip((u - t0) / (t1 - t0), 0, 1); p = d * v * out(x) - np.array([0, 0.75 * g * v, 0]) * x ** 2
            if boden is not None: p[1] = max(p[1], boden)
            return {'t': p, 'r': o + sp * out(x), 's': (u >= t0) * (1 - ease((x - 0.5) / 0.5)) + 1e-4}
        add(splitter(l, l * 0.17, seed * 31 + k, st), False, fn)


def funken(add, n, R, seed, L=0.13, auf=0.8, g=0.8, t0=0.0, t1=1.0, st=WEISS):
    """Lichtnadeln mit Schweif, schießen hinaus und verlöschen."""
    r = rnd(seed)
    for _ in range(n):
        d = r.normal(size=3); d[1] = abs(d[1]) * auf + 0.15; d /= np.linalg.norm(d); v = R * r.uniform(0.5, 1.05); s0 = r.uniform(0.6, 1.3); yaw = np.degrees(np.arctan2(d[0], d[2])); pit = np.degrees(np.arccos(d[1]))
        add(strahl(L, L * 0.085, st).r(pit, yaw, 0), True, lambda u, d=d, v=v, s0=s0: (lambda x: {'t': d * v * out(x) - np.array([0, g * 0.6 * v, 0]) * x ** 2, 's': s0 * (u >= t0) * (1 - ease((x - 0.35) / 0.65)) + 1e-4})(np.clip((u - t0) / (t1 - t0), 0, 1)))


def flockentanz(add, n, R, seed, r0=0.06, h=0.6, t0=0.0, held=3, wirbel=1.2, a=1.0):
    """Schneeflocken treiben hinaus, drehen sich und schaukeln."""
    r = rnd(seed)
    for k in range(n):
        an = r.uniform(0, TAU); v = R * r.uniform(0.35, 1.0); hh = h * r.uniform(0.3, 1.2); s0 = t0 + r.uniform(0, 0.16); q = r.uniform(0.7, 1.5); w = r.uniform(-1, 1) * wirbel; ph = r.uniform(0, 6)
        add(flocke(r0 * q, seed + k, 'held' if k < held else 'klein', a), True, lambda u, an=an, v=v, hh=hh, s0=s0, w=w, ph=ph: (lambda x: {'t': (np.cos(an + w * x) * v * out(x), hh * out(x * 1.4) - 0.45 * hh * x * x + 0.03, np.sin(an + w * x) * v * out(x)), 'r': (50 * np.sin(ph + 6 * x), 260 * x + ph * 57, 50 * np.cos(ph + 5 * x)), 's': pop(x, 0, 0.12, 0.55, 1.0) + 1e-4})(np.clip((u - s0) / (1 - s0), 0, 1)))


def wolke(r=0.3, st=NEBEL, a=0.3, seed=1):
    """Reifwolke aus versetzten weichen Ballen, alle Flächen stehen senkrecht: über y = 0 gestaucht löst sie sich ohne Rest auf."""
    g = rnd(seed); n = je(7, 2); ms = []
    for k in range(n): q = g.uniform(0.45, 0.72) if k else 0.95; o = 0 if k == 0 else 1; w = k * 2.4; ms.append(scheibe(r * q, st, je(18, 9), je(5, 3), a * (0.75 if k == 0 else 1.0), 1.25, 0.16, seed * 9 + k).r(0, k * 67 + 20, 0).t(o * np.cos(w) * r * 0.5, o * r * g.uniform(-0.15, 0.4), o * np.sin(w) * r * 0.5))
    return total(ms)


def reifnebel(add, n, R, seed, r0=0.35, auf=0.4, a=0.26, st=NEBEL, t0=0.0, y=0.1):
    """Reifwolken quellen ringförmig hinaus, werden flach und vergehen."""
    r = rnd(seed)
    for i in range(n): an = i / n * TAU + r.uniform(-0.25, 0.25); k = r.uniform(0.75, 1.25); add(wolke(r0 * k, st, a, seed + i), True, lambda u, an=an, k=k: (lambda x: {'t': (np.cos(an) * R * out(x) * k, y + auf * r0 * 2 * out(x) * k, np.sin(an) * R * out(x) * k), 's': (0.3 + 1.0 * out(x)) * np.array([1, 1 - ease((x - 0.2) / 0.68), 1]) * (t0 <= u and x < 0.80) + 1e-4, 'r': (0, 70 * x * (1 if i % 2 else -1), 0)})(np.clip((u - t0) / (1 - t0), 0, 1)))


def stoss(add, m, s0, s1, t0, t1, f0, f1, y=1.0, dreh=0.0, dy=0.0):
    """Druckwelle läuft von s0 nach s1 und verklingt, indem der Innenrand den Außenrand einholt (zwei Gelenke): sie wird dünn statt wieder klein und fällt am Schluss auf eine Kreislinie ohne Fläche zusammen."""
    a, b = m.rw; W = np.stack([1 - m.quer, m.quer], 1) + 1e-6
    def fn(innen): return lambda u: {'s': np.array([1, y * (1 - 0.999 * ease((u - f0) / (f1 - f0))), 1]) * (s0 + (s1 - s0) * out((u - t0) / (t1 - t0))) * (1 + innen * (b / a - 1) * ease((u - f0) / (f1 - f0)) * np.array([1, 0, 1])) * (u >= t0) + 1e-4, 'r': (0, dreh * u, 0), 't': (0, dy, 0)}
    add(m, True, haut=(W, [fn(1), fn(0)]))


def hieb(add, m, glow, bahn):
    """Hiebspur: bahn = (lage(u), Ende der Vollform, Schluss). Am Ende holt der Innenrand den Außenrand ein, die Klinge wird zum Faden und verschwindet."""
    lage, f0, f1 = bahn; a, b = m.rw; W = np.stack([1 - m.quer, m.quer], 1) + 1e-6
    def fn(innen):
        def g(u): d = dict(lage(u)); d['s'] = d.get('s', 1.0) * (1 + innen * (b / a - 1) * ease((u - f0) / (f1 - f0))) * (u < f1 - 0.004) + 1e-4; return d
        return g
    add(m, glow, haut=(W, [fn(1), fn(0)]))


def lauf(u, o, k=1): return (u * k + o) % 1   # Umlauf 0..1 mit Versatz, nahtlos in der Schleife
def pfad(v, a=0.12): return min(1, v / a) * min(1, (1 - v) / a) + 1e-4   # an beiden Enden des Umlaufs klein

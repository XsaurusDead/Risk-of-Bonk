"""Baukasten der Angriffseffekte von Dünenglanz (RuneFX: gate_<Phase>, Gelenke <Phase>_<i>, ein Netz <Phase>). Alles sind echte, fein geteilte Formen mit
Farb- und Deckkraftverlauf je Ecke. Drei Stoffe: Core (deckend), Glow (leuchtend, addiert) und Staub (weich, deckt normal; Sand leuchtet dadurch auf hellem Boden nicht).
Flug zeigt nach -Z, Flächen haben Radius 1, Strahlen gehen entlang +Y. Ein Teil hängt an einem Gelenk oder als Kette an mehreren (Binden, Ranken)."""
import os, sys, json, subprocess
import numpy as np
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER); sys.path.append(os.path.join(HIER, '..', '..', '..', 'azgoroth', 'Quelle'))
from gltf import GLB, quat_euler, qmul, qfix
import glyphen, mapbox_earcut

TAU = 2 * np.pi; rnd = np.random.default_rng
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255 if isinstance(h, str) else np.asarray(h, float)
ease = lambda x: (lambda c: c * c * (3 - 2 * c))(np.clip(x, 0, 1))
out = lambda x: 1 - (1 - np.clip(x, 0, 1)) ** 3
ein = lambda x: np.clip(x, 0, 1) ** 2.4
pop = lambda u, a, b, c, d: float(ease((u - a) / max(1e-6, b - a)) * (1 - ease((u - c) / max(1e-6, d - c))))
feder = lambda x, f=3.0, d=5.0: 1 - np.exp(-d * max(0, x)) * np.cos(f * TAU * max(0, x)) if x > 0 else 0.0     # Überschwingen: 0 -> 1
E3 = np.ones(3)

# Farbwelt
SAND = [(0, '#e2b06c'), (0.28, '#c4894a'), (0.62, '#93602f'), (1, '#57361a')]   # Effekte sind unbeleuchtet: Sand hier so dunkel und warm, wie der Boden im Fackellicht wirkt
STAUB = [(0, '#cf9f64'), (0.5, '#a9773f'), (1, '#7a5029')]
STEIN = [(0, '#6b4a2e'), (0.35, '#a97c4c'), (0.7, '#dcb47a'), (1, '#fff0cc')]
GOLD = [(0, '#fffbe2'), (0.22, '#ffe38a'), (0.55, '#ffb52e'), (1, '#b45a08')]
GIFT = [(0, '#e8ffc4'), (0.22, '#a4e840'), (0.6, '#48981c'), (1, '#143f0e')]
FLUCH = [(0, '#f4e8ff'), (0.25, '#c99bff'), (0.6, '#7d3cf0'), (1, '#2a0f78')]
GEIST = [(0, '#eafff8'), (0.3, '#86f5e0'), (0.65, '#2bb9b0'), (1, '#0f4e66')]
GLUT = [(0, '#fff0b0'), (0.35, '#ffa63a'), (0.7, '#f0420e'), (1, '#7a1204')]


def ramp(t, st):
    x = [s[0] for s in st]; c = np.array([hexc(s[1]) for s in st]); t = np.asarray(t, float); return np.stack([np.interp(t, x, c[:, k]) for k in range(3)], -1)


def rot(x=0, y=0, z=0):
    x, y, z = np.radians([x, y, z]); cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])


def schau(d, r=0.0):
    """Drehung, die +Y auf die Richtung d legt (dazu r Grad um die eigene Achse)."""
    d = np.asarray(d, float); n = np.linalg.norm(d); d = d / n if n > 1e-9 else np.array([0, 1.0, 0]); c = np.cross([0, 1, 0], d); q = np.r_[c, 1 + d[1]]; q = np.array([1.0, 0, 0, 0]) if np.linalg.norm(q) < 1e-5 else q / np.linalg.norm(q)
    return qmul(q, np.array([0, np.sin(np.radians(r) / 2), 0, np.cos(np.radians(r) / 2)]))


class Netz:
    def __init__(self, V, F, C, A=1.0):
        self.V = np.asarray(V, float).reshape(-1, 3); self.F = np.asarray(F, np.int64).reshape(-1, 3); n = len(self.V); C = np.asarray(C, float); A = np.asarray(A, float); self.C = np.broadcast_to(C.reshape(-1, 3) if C.ndim > 1 else C, (n, 3)).copy(); self.A = np.broadcast_to(A.ravel() if A.ndim else A, (n,)).copy()

    def __add__(self, o): return Netz(np.vstack([self.V, o.V]), np.vstack([self.F, o.F + len(self.V)]), np.vstack([self.C, o.C]), np.r_[self.A, o.A])
    def t(self, *d): return Netz(self.V + np.array(d, float), self.F, self.C, self.A)
    def s(self, *k): return Netz(self.V * np.array(k if len(k) == 3 else k * 3, float), self.F, self.C, self.A)
    def r(self, x=0, y=0, z=0): return Netz(self.V @ rot(x, y, z).T, self.F, self.C, self.A)
    def q(self, d, r=0): x, y, z, w = schau(d, r); R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]); return Netz(self.V @ R.T, self.F, self.C, self.A)
    def hell(self, k): return Netz(self.V, self.F, np.clip(self.C * k, 0, 1), self.A)
    def a(self, k): return Netz(self.V, self.F, self.C, self.A * k)
    def fn(self, f): return Netz(f(self.V), self.F, self.C, self.A)


def total(ms):
    ms = list(ms); o = np.cumsum([0] + [len(m.V) for m in ms]); return Netz(np.vstack([m.V for m in ms]), np.vstack([m.F + k for m, k in zip(ms, o)]), np.vstack([m.C for m in ms]), np.concatenate([m.A for m in ms]))


def gridF(nu, nv, wrap=False):
    i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv if wrap else nv - 1), indexing='ij'); a = (i * nv + j).ravel(); b = (i * nv + (j + 1) % nv).ravel(); return np.vstack([np.stack([a, b, b + nv], 1), np.stack([a, b + nv, a + nv], 1)])


def normalen(V, F):
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V)
    for k in range(3): np.add.at(N, F[:, k], fn)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


def licht(N, lo=0.5): return lo + (1 - lo) * np.clip(0.5 + 0.5 * (N @ np.array([0.32, 0.86, 0.40])), 0, 1)


def wellig(ph, seed, st=1.0, k=(2, 3, 5, 7)):
    r = rnd(seed); return st * sum(r.uniform(0.3, 1) * np.sin(q * ph + r.uniform(0, TAU)) for q in k) / len(k)


_IN = np.array([[.59719, .35458, .04823], [.076, .90834, .01566], [.0284, .13383, .83777]]); _AUS = np.array([[1.60475, -.53108, -.07367], [-.10208, 1.10813, -.00605], [-.00327, -.07276, 1.07602]])
def spielfarbe(C, hell=1.05):
    """Entwurfsfarbe (so soll sie im Bild aussehen) -> Eckenfarbe: rechnet die Filmkurve (ACES) des Spiels heraus, sonst bleicht sie alles aus."""
    t = np.clip(C, 0, 1) ** 2.2 @ np.linalg.inv(_AUS).T; t = np.clip(t, 1e-5, 0.93); a, b, c = 1 - 0.983729 * t, 0.0245786 - 0.432951 * t, -0.000090537 - 0.238081 * t; v = (-b + np.sqrt(b * b - 4 * a * c)) / (2 * a); return np.clip(v @ np.linalg.inv(_IN).T * 0.6 / hell, 0, 1)


# ---------------------------------------------------------------- weiche Flächen
def scheibe(r=1.0, st=GOLD, n=24, rings=5, a=0.8, power=1.5, noise=0.22, seed=1, r0=0.0):
    """Weiche Scheibe in der XY-Ebene: Mitte dicht, Rand läuft unregelmäßig aus."""
    ph = np.linspace(0, TAU, n, endpoint=False); w = 1 + wellig(ph, seed, noise * 2); rr = np.linspace(r0, 1, rings); q, p = np.meshgrid(rr, ph, indexing='ij'); rad = r * q * (1 + (w[None] - 1) * q); t = ((rr - r0) / (1 - r0))[:, None] * np.ones(n)
    return Netz(np.stack([rad * np.cos(p), rad * np.sin(p), 0 * p], -1), gridF(rings, n, True), ramp(t, st).reshape(-1, 3), (a * (1 - t) ** power if r0 == 0 else a * np.sin(np.pi * t) ** power).ravel())


def boden(r=1.0, st=GOLD, n=40, rings=6, a=0.5, y=0.015, **k): return scheibe(r, st, n, rings, a, **k).r(-90, 0, 0).t(0, y, 0)


def puff(r=1.0, st=GOLD, a=0.5, seed=1, n=14, rings=4): return scheibe(r, st, n, rings, a, seed=seed) + scheibe(r, st, n, rings, a, seed=seed + 1).r(0, 90, 0) + scheibe(r, st, n, rings, a, seed=seed + 2).r(90, 0, 0)


def wolke(r=0.3, st=STAUB, a=0.5, seed=1, n=0, rings=0, lagen=2):
    """Staubballen aus ineinanderliegenden, geschlossenen Hüllen (Stoff „dunst“): blumenkohlartig gequollen, oben hell, in den Mulden dunkler, nach außen dünner."""
    g = rnd(seed); D = g.normal(size=(9, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); ms = []
    for k, sub, al in ((1.0, 2, 0.42), (0.80, 2 if lagen > 2 else 1, 0.55), (0.58, 1, 0.6))[:max(2, lagen)]:
        V, F = kugel(sub); w = np.arccos(np.clip(V @ D.T, -1, 1)) / 0.85; b = np.max(np.sqrt(np.maximum(0, 1 - w * w)), 1); P = V * (0.72 + 0.36 * b)[:, None] * g.uniform(0.88, 1.1, 3); t = np.clip(0.50 - 0.36 * V[:, 1] - 0.34 * (b - 0.6) + 0.04 * g.uniform(-1, 1, len(V)), 0, 1); ms.append(Netz(P * r * k, F, ramp(t, st), a * al * 1.5))
    return total(ms)


def zunge(L=1.0, w=0.2, st=GOLD, a=0.55, seed=1, nu=11, nv=5, sheets=2, bend=0.18):
    """Züngelndes Blatt entlang +Y; Ränder und Spitze laufen aus."""
    r = rnd(seed); u = np.linspace(0, 1, nu); v = np.linspace(-1, 1, nv); p1, p2 = r.uniform(0, 6, 2); cx = bend * L * u ** 1.4 * np.sin(4.5 * u + p1); cz = bend * L * u ** 1.4 * np.sin(5 * u + p2); wid = w * np.sin(np.pi * np.clip(0.12 + 0.88 * u, 0, 1)) ** 0.7 * (1 - 0.55 * u) * (1 + 0.25 * np.sin(9 * u + p1)); ms = []
    for k in range(sheets):
        an = np.pi * k / sheets + 0.3; U, Q = np.meshgrid(np.arange(nu), v, indexing='ij'); uu = u[U]; vv = np.abs(Q); V = np.stack([cx[U] + np.cos(an) * Q * wid[U], L * uu, cz[U] + np.sin(an) * Q * wid[U]], -1)
        ms.append(Netz(V, gridF(nu, nv), ramp(np.clip(uu * 0.85 + vv * 0.3, 0, 1), st).reshape(-1, 3), (a * (1 - vv ** 2) * np.minimum(1, uu * 7) * (1 - uu) ** 0.8).ravel()))
    return total(ms)


def funke(L=0.12, w=0.014, st=GOLD, a=1.0):
    """Funkenstrich entlang +Y: heller Kern, spitze Enden (Raute aus zwei gekreuzten Blättern)."""
    ms = []
    for an in (0, 90): m = Netz([(0, -L * 0.35, 0), (-w, 0, 0), (0, 0, 0), (w, 0, 0), (0, L * 0.65, 0)], [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3)], ramp([0.8, 0.75, 0, 0.75, 0.5], st), [0, 0.12, a, 0.12, 0]); ms.append(m.r(0, an, 0))
    return total(ms)


def funkenkranz(n=12, seed=1, L=0.2, w=0.02, st=GOLD, up=1.0, r0=0.75, flach=0.0):
    """Viele Funken auf einer Kugelschale um den Ursprung, alle nach außen gerichtet: wächst die Schale, fliegen sie auseinander (ein Gelenk für viele Funken)."""
    r = rnd(seed); ms = []
    for i in range(n): an = TAU * (i + r.uniform(-0.3, 0.3)) / n; y = r.uniform(-0.15, 1) * up; d = np.array([np.cos(an), y * (1 - flach) + 0.12, np.sin(an)]); d /= np.linalg.norm(d); k = r.uniform(0.6, 1.25); ms.append(funke(L * k, w * k, st).q(d).t(*(d * r.uniform(r0, 1))))
    return total(ms)


def welle(r=1.0, w=0.2, st=GOLD, a=0.9, n=64, rings=6, y=0.03, wave=0.0, hoch=0.04, zack=9):
    """Druckring in der XZ-Ebene, innen weich, außen hell mit schmaler Kante."""
    ph = np.linspace(0, TAU, n, endpoint=False); q = np.linspace(0, 1, rings) ** 0.8; Q, P = np.meshgrid(q, ph, indexing='ij'); rad = r - w + w * Q + wave * np.sin(zack * P) * Q; return Netz(np.stack([rad * np.cos(P), y + hoch * np.sin(np.pi * Q), rad * np.sin(P)], -1), gridF(rings, n, True), ramp(1 - Q, st).reshape(-1, 3), (a * Q ** 1.6 * np.minimum(1, (1 - Q) * 8 + 0.2)).ravel())


def bogen(R0=0.8, R1=1.0, a0=0, a1=120, st=GOLD, a=0.85, n=36, m=6, seed=1, streif=0.5, kopf=1.0, y=0.0, hub=0.0, spitz=0.7):
    """Hiebspur in der XZ-Ebene: Sichel von a0 bis a1 (Grad, 0 = -Z, dreht nach +X), vorn hell, nach hinten in Schlieren auslaufend."""
    r = rnd(seed); t = np.linspace(0, 1, n); q = np.linspace(0, 1, m); ph = np.radians(a0 + (a1 - a0) * t); dick = np.sin(np.pi * np.clip(t * 0.94 + 0.03, 0, 1)) ** spitz; mi = R1; T, Q = np.meshgrid(np.arange(n), q, indexing='ij'); rad = mi - (mi - R0) * (1 - Q) * dick[T]; P = ph[T]
    st_ = 1 - streif * (0.5 + 0.5 * np.sin(Q * 23 + r.uniform(0, 6)) * np.sin(Q * 11 + 2)) * (1 - T / n); al = a * (Q ** 1.3 * np.minimum(1, (1 - Q) * 9 + 0.35)) * (T / (n - 1)) ** kopf * np.minimum(1, (1 - T / (n - 1)) * 10) * st_
    return Netz(np.stack([np.sin(P) * rad, y + hub * (Q - 0.5) * dick[T], -np.cos(P) * rad], -1), gridF(n, m), ramp(np.clip((1 - Q) * 0.8 + 0.25 * (1 - T / n), 0, 1), st).reshape(-1, 3), al.ravel())


def band(turns=1.5, h=2.0, r0=0.3, r1=1.0, w=0.12, st=GOLD, a=0.6, ph=0.0, n=48, m=5, y0=0.0, streif=0.0, auf=8, ab=5):
    """Aufsteigendes Band auf einer Spirale."""
    t = np.linspace(0, 1, n); q = np.linspace(-1, 1, m); an = TAU * turns * t + ph; rr = r0 + (r1 - r0) * t; I, Q = np.meshgrid(np.arange(n), q, indexing='ij'); tt = t[I]; vv = np.abs(Q); al = a * (1 - vv ** 2) * np.minimum(1, tt * auf) * np.minimum(1, (1 - tt) * ab) * (1 - streif * (0.5 + 0.5 * np.sin(tt * 31 + Q * 4)))
    return Netz(np.stack([rr[I] * np.cos(an[I]), y0 + h * tt + w * Q * (0.4 + tt), rr[I] * np.sin(an[I])], -1), gridF(n, m), ramp(np.clip(vv * 0.6 + tt * 0.4, 0, 1), st).reshape(-1, 3), al.ravel())


def rohr(P, R, n=7, st=GOLD, a=1.0, t=None, schatten=True, C=None):
    """Schlauch entlang der Punkte P mit Radien R; Farbe aus dem Verlauf (t je Punkt) oder C."""
    P = np.asarray(P, float); m = len(P); R = np.broadcast_to(np.asarray(R, float), (m,)); d = np.gradient(P, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); hoch = np.array([0.13, 0.2, 0.97]); s = np.cross(d, hoch); s /= np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-6); w = np.cross(s, d); ph = np.linspace(0, TAU, n, endpoint=False)
    N = np.cos(ph)[None, :, None] * s[:, None] + np.sin(ph)[None, :, None] * w[:, None]; V = P[:, None] + N * R[:, None, None]; t = np.linspace(0, 1, m) if t is None else np.asarray(t, float); c = (ramp(t, st) if C is None else np.asarray(C, float))[:, None] * np.ones((1, n, 1)); N = N.reshape(-1, 3); c = c.reshape(-1, 3) * (licht(N)[:, None] if schatten else 1); return Netz(V, gridF(m, n, True), c, np.repeat(np.broadcast_to(np.asarray(a, float), (m,)), n))


# ---------------------------------------------------------------- feste Formen
def kugel(sub=3):
    p = (1 + 5 ** 0.5) / 2; V = np.array([(-1, p, 0), (1, p, 0), (-1, -p, 0), (1, -p, 0), (0, -1, p), (0, 1, p), (0, -1, -p), (0, 1, -p), (p, 0, -1), (p, 0, 1), (-p, 0, -1), (-p, 0, 1)], float); V /= np.linalg.norm(V[0])
    F = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    for _ in range(sub):
        E = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u, inv = np.unique(E, axis=0, return_inverse=True); M = V[u].sum(1); M /= np.linalg.norm(M, axis=1, keepdims=True); m = inv.ravel().reshape(3, -1) + len(V); V = np.vstack([V, M]); F = np.vstack([np.stack(x, 1) for x in ((F[:, 0], m[0], m[2]), (F[:, 1], m[1], m[0]), (F[:, 2], m[2], m[1]), (m[0], m[1], m[2]))])
    return V, F


def rausch3(V, seed, f=2.0): r = rnd(seed); D = r.normal(size=(7, 3)); return sum(np.sin(V @ d * f + r.uniform(0, TAU)) for d in D) / 4


def klotz(r=0.2, sub=2, seed=1, flaechen=12, schicht=9.0, glanz=None, st=STEIN):
    """Bruchstück aus Sandstein: ebene Bruchflächen, helle Kanten, Gesteinslagen, Licht von oben; glanz: Verlauf für leuchtende Fugen."""
    g = rnd(seed); D = g.normal(size=(flaechen, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); d = g.uniform(0.62, 0.95, flaechen); V, F = kugel(sub); K = np.where(V @ D.T > 0.12, d / np.maximum(V @ D.T, 0.12), 9.0); s = np.sort(K, 1); i = np.argmin(K, 1); rad = np.minimum(s[:, 0], 1.25); P = V * rad[:, None] * g.uniform(0.75, 1.2, 3); N = D[i]; kante = np.exp(-(s[:, 1] - s[:, 0]) / 0.045)
    P = P * (1 + 0.025 * rausch3(P, seed + 3, 9))[:, None]; lage = 0.5 + 0.5 * np.sin(P @ np.array([0.18, 1, 0.1]) * schicht + 1.5 * rausch3(P, seed, 1.5)); t = np.clip(0.18 + 0.42 * licht(N, 0.0) + 0.16 * lage + 0.34 * kante + 0.07 * rausch3(P, seed + 1, 13), 0, 1); C = ramp(t, st)
    if glanz is not None: k = np.clip(np.abs(np.sin(P @ np.array([0.9, 0.35, -0.6]) * 5 + 1.6 * rausch3(P, seed + 5, 3))) / 0.22, 0, 1); C = C * k[:, None] + ramp(k * 0.8, glanz) * (1 - k[:, None])
    return Netz(P * r, F, C)


def zacke(h=0.5, r=0.12, seed=1, n=9, rings=9, glut=None):
    """Aufbrechender Sandsteinzacken: kantig, geschichtet, heller Grat, Sandkragen am Fuß."""
    g = rnd(seed); q = np.linspace(0, 1, rings); ph = np.linspace(0, TAU, n, endpoint=False) + g.uniform(0, 1); kant = 1 + 0.30 * np.sin(np.arange(n) * 2.6 + seed); lean = g.uniform(-0.22, 0.22, 2); Q, P = np.meshgrid(q, ph, indexing='ij'); prof = (1 - Q) ** 0.75 * (1 + 0.10 * np.sin(Q * 19 + seed)); rad = r * prof * kant[None] * (1 + 0.5 * np.exp(-Q * 14)); V = np.stack([rad * np.cos(P) + lean[0] * h * Q ** 1.3, h * Q, rad * np.sin(P) + lean[1] * h * Q ** 1.3], -1).reshape(-1, 3); F = gridF(rings, n, True); F = F[:, ::-1]
    N = normalen(V, F); t = np.clip(0.12 + 0.46 * licht(N, 0) + 0.22 * (0.5 + 0.5 * np.sin(V[:, 1] / h * 17 + 1.2 * np.sin(3 * P.ravel()))) + 0.24 * np.tile(np.sin(np.arange(n) * 2.6 + seed) > 0.5, rings) + 0.15 * Q.ravel(), 0, 1); C = ramp(t, STEIN)
    if glut is not None: k = np.clip(1 - Q.ravel() / 0.30, 0, 1)[:, None] ** 1.5; C = C * (1 - k) + ramp(1 - 0.72 * k[:, 0], glut) * k
    return Netz(V, F, C)


def sandwelle(r=1.0, h=0.22, dick=0.24, n=56, seed=1, st=SAND):
    """Rollende Sandwelle als Ring: innen flach ansteigend, außen überschlagender Kamm mit ausgefranster Kante."""
    pr = np.array([(-1.0, 0.0, 0.95), (-0.55, 0.22, 0.75), (-0.15, 0.62, 0.45), (0.12, 0.96, 0.12), (0.30, 0.92, 0.0), (0.26, 0.66, 0.62), (0.16, 0.34, 0.85), (0.34, 0.0, 1.0)]); m = len(pr); ph = np.linspace(0, TAU, n, endpoint=False); w = 1 + wellig(ph, seed, 0.55, (3, 5, 8, 13, 21)); g = rnd(seed); fr = 1 + 0.22 * g.uniform(-1, 1, n)
    J, P = np.meshgrid(np.arange(m), ph, indexing='ij'); W = w[None] * np.where((J == 3) | (J == 4), fr[None], 1); rad = r + dick * pr[J, 0] * (0.8 + 0.2 * w[None]); V = np.stack([rad * np.cos(P), h * pr[J, 1] * W, rad * np.sin(P)], -1); t = np.clip(pr[J, 2] * 0.85 + 0.10 * np.sin(P * 34 + J), 0, 1); return Netz(V, gridF(m, n, True)[:, ::-1], ramp(t, st).reshape(-1, 3))


def krone(r=0.5, h=0.5, st=GIFT, n=48, m=7, spitzen=9, seed=1, flair=0.6):
    """Spritzkrone einer zähen Flüssigkeit: dünne Wand, ausgezogene Zipfel mit Tropfen, Glanzlichter."""
    ph = np.linspace(0, TAU, n, endpoint=False); g = rnd(seed); k = np.zeros(n)
    for i in range(spitzen): p0 = TAU * (i + g.uniform(-0.25, 0.25)) / spitzen; k += g.uniform(0.55, 1.1) * np.exp(-(np.angle(np.exp(1j * (ph - p0))) / (1.25 / spitzen)) ** 2)
    Q, I = np.meshgrid(np.linspace(0, 1, m), np.arange(n), indexing='ij'); H = 0.32 + 0.9 * k[I]; rad = r * (0.72 + flair * Q ** 1.6 * (0.5 + 0.5 * H)) ; P = ph[I]; V = np.stack([rad * np.cos(P), h * Q * H, rad * np.sin(P)], -1); gl = np.clip(np.sin(P * spitzen + 1.5) * 0.5 + 0.5, 0, 1) ** 6 * np.sin(np.pi * Q); t = np.clip(0.95 - 0.75 * Q - 0.12 * k[I] - 0.6 * gl, 0, 1); return Netz(V, gridF(m, n, True), ramp(t, st).reshape(-1, 3))


def tropfen(r=0.06, st=GIFT, sub=1, lang=1.7, seed=1):
    """Tropfen, Spitze nach +Y, mit Glanzpunkt."""
    V, F = kugel(sub); y = V[:, 1]; k = np.where(y > 0, (1 - y * 0.86) ** 0.9 / np.maximum(1e-3, np.sqrt(1 - np.minimum(y, .999) ** 2)) * np.sqrt(1 - np.minimum(y, .999) ** 2) + 0 * y, 1); P = np.stack([V[:, 0] * k, np.where(y > 0, y * lang, y), V[:, 2] * k], 1); gl = np.clip(V @ np.array([0.45, 0.62, 0.64]), 0, 1) ** 9; return Netz(P * r, F, ramp(np.clip(0.78 - 0.4 * y - 0.8 * gl, 0, 1), st))


def blase(r=0.2, st=GIFT, sub=3, seed=1, form=(1, 1, 1), wab=0.10, kerne=5):
    """Zäher, wabernder Klumpen: dunkler Kern, heller Rand, Bläschen und zwei Glanzlichter."""
    V, F = kugel(sub); g = rnd(seed); n = rausch3(V, seed, 2.6); P = V * (1 + wab * n)[:, None]; t = 0.72 - 0.30 * V[:, 1] - 0.10 * n; gl = np.clip(V @ np.array([0.42, 0.72, 0.55]), 0, 1) ** 26 + 0.7 * np.clip(V @ np.array([-0.62, 0.30, 0.72]), 0, 1) ** 40; t = t - 0.9 * gl
    for _ in range(kerne): d = g.normal(size=3); d /= np.linalg.norm(d); w = np.arccos(np.clip(V @ d, -1, 1)) / g.uniform(0.22, 0.4); t = t - 0.34 * np.exp(-((w - 1) / 0.28) ** 2) + 0.14 * (w < 0.8); P = P * (1 + 0.05 * np.exp(-w ** 2))[:, None]
    return Netz(P * r * np.array(form), F, ramp(np.clip(t, 0, 1), st))


def zahn(L=0.3, r=0.05, bieg=0.4, n=7, rings=8, st=((0, '#8a5a1c'), (0.18, '#d8a23c'), (0.4, '#fff0cc'), (1, '#ffffff'))):
    """Fangzahn entlang -Y, nach +Z gebogen, goldene Wurzel."""
    q = np.linspace(0, 1, rings); P = np.stack([0 * q, -L * q, bieg * L * q ** 2], 1); return rohr(P, r * (1 - q) ** 0.65 + 0.002, n, list(st), t=q)


def kaefer(s=0.1, sub=1, st=((0, '#0b2436'), (0.45, '#17607a'), (0.8, '#46d6c8'), (1, '#f2ffe0')), fluegel=True, beine=True):
    """Skarabäus, Kopf nach -Z, Länge etwa 2·s: Flügeldecken mit Naht und Rillen, Halsschild, Kopfschild, sechs Beine; Flügel als schwirrende Fächer (zweites Netz)."""
    V, F = kugel(sub); z = V[:, 2]; P = V * np.array([0.62, 0.42, 1.0]); taille = 1 - 0.16 * np.exp(-((z + 0.22) / 0.10) ** 2) - 0.10 * np.exp(-((z + 0.66) / 0.10) ** 2) - 0.25 * np.clip(-z - 0.6, 0, 1); P[:, 0] *= taille; P[:, 1] *= np.where(V[:, 1] < 0, 0.45, 1) * taille; naht = np.exp(-(V[:, 0] / 0.10) ** 2) * (z > -0.2) * (V[:, 1] > 0); P[:, 1] -= 0.05 * naht
    t = 0.30 + 0.42 * np.clip(V[:, 1], 0, 1) + 0.10 * np.cos(V[:, 0] * 22) * (z > -0.2) - 0.35 * naht + 0.5 * np.clip(V @ np.array([0.35, 0.85, 0.25]), 0, 1) ** 14 + 0.2 * (z < -0.72); C = ramp(np.clip(t, 0, 1), list(st)); C = np.where((V[:, 1] < -0.1)[:, None], C * 0.5, C); m = Netz(P * s, F, C)
    if beine:
        for sx in (-1, 1):
            for k, (z0, dz) in enumerate(((-0.42, -0.45), (-0.05, 0.05), (0.30, 0.50))):
                a, b, c = np.array([sx * 0.48, -0.08, z0]), np.array([sx * 0.92, 0.10, z0 + dz * 0.6]), np.array([sx * 1.18, -0.24, z0 + dz * 1.3]); w = np.array([0, 0.05, 0.055]); m = m + Netz(np.array([a - w, a + w, b - w, b + w, c]) * s, [(0, 2, 1), (1, 2, 3), (2, 4, 3)], ramp([0.1, 0.35, 0.1, 0.5, 0.15], list(st)))
    if not fluegel: return m, None
    f = []
    for sx in (-1, 1):
        for h, al in ((18, 0.34), (46, 0.22)):
            n = 6; ph = np.radians(np.linspace(-38, 58, n)); R = np.array([0.0, 0.55, 1.0]); Q, A = np.meshgrid(R, ph, indexing='ij'); W = np.stack([sx * np.cos(A) * Q * 1.75, np.full_like(Q, 0.0), np.sin(A) * Q * 1.75], -1).reshape(-1, 3); f.append(Netz(W, gridF(3, n), ramp(np.clip(Q.ravel() * 0.6, 0, 1), GEIST), (al * np.where(Q > 0.9, 0.0, 1) * np.sin(np.pi * np.linspace(0.08, 0.92, n))[None]).ravel()).r(0, 0, sx * h).t(sx * 0.12, 0.38, -0.12).s(s))
    return m, total(f)


# ---------------------------------------------------------------- Zeichen, Risse, Platten
def _linie(p, w, n): q = np.vstack([p, p[:1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; x = np.linspace(0, s[-1], n, endpoint=False); return np.stack([np.interp(x, s, q[:, 0]), np.interp(x, s, q[:, 1])], 1)


def zeichen(name, h=0.2, st=GOLD, hof=0.05, a=1.0, pkt=22, fein=True, doppelt=False):
    """Leuchtende Hieroglyphe in der XY-Ebene, Mitte im Ursprung: heller Körper, Lichthof am Rand."""
    ms = []; x0, x1, y0, y1 = glyphen.BREIT[name]; mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    for p, loch in glyphen.Z[name]:
        lang = np.linalg.norm(np.diff(np.vstack([p, p[:1]]), axis=0), axis=1).sum(); n = min(len(p), int(np.clip(pkt * lang / 2.2, 6, pkt))); p = p if len(p) <= n else _linie(p, 0, n); teile = [p] + ([loch if len(loch) <= n else _linie(loch, 0, max(6, n * 2 // 3))] if loch is not None else []); P = np.vstack(teile); ring = np.cumsum([len(q) for q in teile]).astype(np.uint32); F = mapbox_earcut.triangulate_float64(P, ring).reshape(-1, 3)
        ms.append(Netz(np.c_[P, 0 * P[:, 0]], F, ramp(np.clip(0.10 + 0.25 * (1 - P[:, 1]), 0, 1), st), a))
        if hof:
            d = np.roll(p, -1, 0) - np.roll(p, 1, 0); nn = np.stack([d[:, 1], -d[:, 0]], 1); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9); fl = 0.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]); nn *= np.sign(fl) or 1; k = len(p); W = np.vstack([p, p + nn * hof / h * 0.9]); ms.append(Netz(np.c_[W, 0 * W[:, 0]], gridF(2, k, True), ramp(np.r_[np.full(k, 0.35), np.full(k, 0.8)], st), np.r_[np.full(k, 0.34 * a), np.zeros(k)]))
    m = total(ms).t(-mx, -my, 0); return m.s(h / (y1 - y0) if y1 - y0 > 0.6 else h * 0.85)


def zeichenring(namen, R=0.82, h=0.18, st=GOLD, y=0.03, hof=0.04, flach=True, a=1.0, pkt=18):
    """Zeichen im Kreis, flach am Boden (Fuß zur Mitte) oder stehend nach außen."""
    ms = []
    for i, k in enumerate(namen): m = zeichen(k, h, st, hof, a, pkt); m = m.r(-90, 0, 0) if flach else m.r(0, 180, 0); ms.append(m.t(0, y, -R).r(0, -360 * i / len(namen), 0))
    return total(ms)


def risse(n=9, seed=2, r=0.95, st=GOLD, a=1.0, breit=0.05, m=12, aeste=True, dunkel=False, y=0.022, r0=0.04):
    """Gezackte Risse strahlenförmig am Boden, mit Abzweigen; dunkel: deckender Spalt (Core), sonst leuchtende Fuge (Glow)."""
    g = rnd(seed); ms = []
    def ast(p0, ang, L, w0, m):
        t = np.linspace(0, 1, m); a2 = ang + np.cumsum(g.normal(0, 0.16, m) * np.where(np.arange(m) % 2, 1, -1)) * 0.8; st_ = L / (m - 1); P = np.vstack([p0, p0 + np.cumsum(np.stack([np.cos(a2), 0 * a2, np.sin(a2)], 1)[1:] * st_, 0)]); d = np.gradient(P, axis=0); s = np.stack([-d[:, 2], 0 * t, d[:, 0]], 1); s /= np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-9); w = w0 * (1 - t) ** 0.7 * (1 + 0.35 * g.uniform(-1, 1, m)) + 0.003; q = np.array([-1, 0, 1.0]) if dunkel else np.linspace(-1, 1, 5); V = (P[:, None] + s[:, None] * (w[:, None] * q)[..., None]).reshape(-1, 3); vv = np.tile(np.abs(q), m); tt = np.repeat(t, len(q))
        ms.append(Netz(V, gridF(m, len(q)), (ramp(vv * 0.9, [(0, '#1d0f08'), (1, '#6b4526')]) if dunkel else ramp(np.clip(vv * 0.8 + tt * 0.25, 0, 1), st)), 1.0 if dunkel else a * (1 - vv ** 1.6) * (1 - tt ** 3))); return P, a2
    for i in range(n):
        ang = TAU * (i + g.uniform(-0.25, 0.25)) / n; P, a2 = ast(np.array([np.cos(ang) * r0, 0, np.sin(ang) * r0]), ang, (r - r0) * g.uniform(0.72, 1.0), breit, m)
        if aeste and i % 2 == 0: j = int(m * 0.4); ast(P[j], a2[j] + g.choice([-1, 1]) * 0.75, r * g.uniform(0.25, 0.4), breit * 0.55, max(5, m // 2))
    return total(ms).t(0, y, 0)


def platten(n=16, seed=1, r=1.0, d=0.08, ecken=14):
    """Voronoi-Platten einer Steinscheibe: Liste (Netz um den Schwerpunkt, Schwerpunkt). Oben Schliff mit hellem Rand, Seiten dunkel gebrochen."""
    from shapely.geometry import Point, MultiPoint
    from shapely.ops import voronoi_diagram
    g = rnd(seed); P = [(0.0, 0.0)] + [(np.cos(a) * q, np.sin(a) * q) for a, q in zip(np.arange(n - 1) * 2.39996 + g.uniform(-0.2, 0.2, n - 1), r * np.sqrt((np.arange(n - 1) + 1.0) / n) * g.uniform(0.92, 1.04, n - 1))]; kreis = Point(0, 0).buffer(r, 20); L = []
    for z in voronoi_diagram(MultiPoint(P), envelope=kreis.buffer(1)).geoms:
        z = z.intersection(kreis)
        if z.is_empty or z.area < 0.004: continue
        c = np.array(z.centroid.coords[0]); K = np.array(z.exterior.coords)[:-1]; K = K if len(K) <= ecken else _linie(K, 0, ecken); K = K - c
        if 0.5 * np.sum(K[:, 0] * np.roll(K[:, 1], -1) - np.roll(K[:, 0], -1) * K[:, 1]) < 0: K = K[::-1]
        fein = []   # Kanten unterteilen, Bruch ausfransen
        for a, b in zip(K, np.roll(K, -1, 0)): fein += [a * 0.985, (a + b) / 2 * (0.985 + 0.03 * g.uniform(-1, 1))]
        K = np.array(fein); k = len(K); T = g.uniform(0.85, 1.12); ob = lambda f, y: np.stack([K[:, 0] * f, np.full(k, y), K[:, 1] * f], 1); jit = 1 + 0.05 * g.uniform(-1, 1, (k, 1)); V = np.vstack([[[0, 0.004, 0]], ob(0.72, 0.004), ob(0.92, 0.0), ob(1.0, -0.012), ob(0.97, -d * 0.55) * [1, 1, 1] * np.c_[jit, np.ones(k), jit], ob(0.82, -d) * np.c_[jit, np.ones(k), jit], [[0, -d * 1.1, 0]]]); F = [np.stack([np.zeros(k, int), 1 + (np.arange(k) + 1) % k, 1 + np.arange(k)], 1)] + [gridF(2, k, True)[:, ::-1] + 1 + k * j for j in range(4)] + [np.stack([np.full(k, 5 * k + 1), 1 + 4 * k + np.arange(k), 1 + 4 * k + (np.arange(k) + 1) % k], 1)]
        t = np.r_[0.70, np.full(k, 0.72), np.full(k, 0.62), np.full(k, 1.0), np.full(k, 0.30), np.full(k, 0.12), 0.08]; t[1:1 + 2 * k] += 0.05 * g.uniform(-1, 1, 2 * k); L.append((Netz(V, np.vstack(F), np.clip(ramp(np.clip(t * T, 0, 1), STEIN), 0, 1)), np.array([c[0], 0, c[1]])))
    return L


# ---------------------------------------------------------------- Bewegung
def wurf(p0, v, g=2.0, t0=0.0, t1=1.0, dreh=(0, 0, 0), s0=1.0, richt=False, streck=0.0, boden=None, auf=0.10, ab=0.35):
    """Wurfbahn; richt: Teil (entlang +Y gebaut) schaut in Flugrichtung und streckt sich mit dem Tempo; boden: Höhe, auf der es liegen bleibt."""
    p0, v, dreh = map(lambda x: np.asarray(x, float), (p0, v, dreh)); r0 = np.array([31.0, 77, 140]) * (np.abs(p0).sum() + np.abs(v).sum())
    def f(u):
        k = np.clip((u - t0) / (t1 - t0), 0, 1); p = p0 + v * k - np.array([0, g, 0]) * k * k; ve = v - np.array([0, 2 * g, 0]) * k; dr = dreh * k; auf_ = 1.0
        if boden is not None and p[1] < boden:
            kb = (v[1] + np.sqrt(max(0, v[1] ** 2 + 4 * g * (p0[1] - boden)))) / (2 * g) if g > 0 else 1; kb = np.clip(kb, 0, 1); p = p0 + v * kb - np.array([0, g, 0]) * kb * kb; nach = 1 - np.exp(-6 * (k - kb)); p = np.array([p[0] + 0.12 * v[0] * nach, boden, p[2] + 0.12 * v[2] * nach]); dr = dreh * (kb + 0.15 * nach); auf_ = 0.0 if richt else 1.0
        s = s0 * ease(k / auf) * (1 - ease((k - 1 + ab) / ab)) * auf_ if u >= t0 else 0.0; S = E3 * s
        if richt: sp = np.linalg.norm(ve) / max(1e-6, np.linalg.norm(v)); S = s * np.array([1, 1 + streck * sp, 1]); return dict(t=p, q=schau(ve), s=S)
        return dict(t=p, r=r0 + dr, s=S)
    return f


def lauf(u, o=0.0, k=1): return (k * u + o) % 1


# ---------------------------------------------------------------- Schreiben
class Phase:
    def __init__(s, name, dur, loop, fps): s.name, s.dur, s.loop, s.fps, s.L = name, dur, loop, fps, []
    def __call__(s, netz, stoff='core', fn=None): s.L.append((netz, stoff, [fn] if fn else None, None)); return s
    def kette(s, netz, stoff, fns, W): s.L.append((netz, stoff, list(fns), np.asarray(W, float))); return s


class FX:
    ALLE = {}
    def __init__(s, fid, name, desc): s.id, s.name, s.desc, s.ph = fid, name, desc, []
    def phase(s, name, dur, loop=False, fps=24): p = Phase(name, dur, loop, fps); s.ph.append(p); return p

    def schreibe(s, ziel):
        g = GLB('Duenenglanz RuneFX'); mats = {'core': g.material('Core', rough=1.0, double=True, unlit=True), 'glow': g.material('Glow', rough=1.0, double=True, unlit=True, blend=True), 'staub': None}; info = {}; gates = {}; clips = []
        if any(st in ('staub', 'dunst') for p in s.ph for _, st, _, _ in p.L): mats['staub'] = g.material('Staub', rough=1.0, double=False, unlit=True, blend=True)
        for p in s.ph:
            gate = g.node('gate_' + p.name, s=(1, 1, 1)); g.j['nodes'][gate]['scale'] = [0, 0, 0]; J = [gate]; B = {'core': [], 'staub': [], 'glow': []}; n = max(2, int(round(p.dur * p.fps)) + 1); T = np.linspace(0, p.dur, n); ch = []
            for netz, st, fns, W in p.L:
                idx = []
                for fn in fns or []:
                    S = [fn(1e-9 + (t / p.dur) * (1 - 2e-9)) for t in T]
                    if p.loop: S[-1] = S[0] if all(np.allclose(np.asarray(S[0].get(k, 0), float), np.asarray(fn(1 - 1e-7).get(k, 0), float), atol=2e-2) for k in ('t', 's')) else S[-1]
                    j = g.node(f'{p.name}_{len(J) - 1}'); g.add_child(gate, j); idx.append(len(J)); J.append(j); nd = g.j['nodes'][j]; t_ = np.array([np.asarray(x.get('t', (0, 0, 0)), float) for x in S]); r_ = np.array(qfix([x['q'] if 'q' in x else quat_euler(*x.get('r', (0, 0, 0))) for x in S])); s_ = np.array([np.broadcast_to(np.maximum(np.asarray(x.get('s', 1.0), float), 1e-4), 3) for x in S])
                    if p.loop: r_[-1] = r_[0] if abs(np.dot(r_[-1], r_[0])) > 0.9995 and np.dot(r_[-1], r_[0]) > 0 else r_[-1]
                    if p.loop and n > 4:   # Umlauf innerhalb der Schleife: am Sprung ganz ausblenden, sonst huscht das Teil sichtbar zurück
                        w = np.linalg.norm(np.diff(t_, axis=0), axis=1); h = s_.max(1); sp = np.where((w > 5 * np.median(w) + 0.12) & (np.minimum(h[1:], h[:-1]) < 0.45 * h.max()))[0]
                        for i in sp: s_[i] = s_[i + 1] = 1e-4
                    unsicht = s_.max(1) <= 2e-4   # Unsichtbares hält still (spart Schlüsselwerte), Sprünge der Schleifen fallen in diese Lücken
                    if unsicht.any() and not unsicht.all():
                        for A in (t_, r_):
                            si = np.where(~unsicht)[0]
                            for i in np.where(unsicht)[0]: A[i] = A[si[np.argmin(np.abs(si - i))]]
                        r_ = np.array(qfix(r_))
                    for pa, val, ruhe, key in (('translation', t_, (0, 0, 0), 'translation'), ('rotation', r_, (0, 0, 0, 1), 'rotation'), ('scale', s_, (1, 1, 1), 'scale')):
                        if np.ptp(val, 0).max() < 2e-5:
                            if np.abs(val[0] - ruhe).max() > 1e-6: nd[key] = [float(x) for x in val[0]]
                        else: ch.append((j, pa, T, np.round(val, 5)))
                V = netz.V; F = netz.F; F = F[np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1) > 1e-10]
                if st == 'staub': F = np.vstack([F, F[:, ::-1]])   # offene Blätter: beide Seiten in einem Zeichengang; „dunst“ sind geschlossene Hüllen
                st = 'staub' if st == 'dunst' else st
                jj = np.zeros((len(V), 4), int); ww = np.zeros((len(V), 4)); ww[:, 0] = 1
                if fns and W is None: jj[:, 0] = idx[0]
                elif fns: o = np.argsort(-W, 1)[:, :4]; k = o.shape[1]; jj[:, :k] = np.array(idx)[o]; ww[:, :k] = np.take_along_axis(W, o, 1); ww /= ww.sum(1, keepdims=True)
                B[st].append((V, F, np.c_[spielfarbe(netz.C), np.clip(netz.A if st != 'core' else np.ones(len(V)), 0, 1)], jj, ww))
            prims = []; tris = 0
            for st in ('core', 'staub', 'glow'):
                if not B[st]: continue
                o = np.cumsum([0] + [len(b[0]) for b in B[st]]); F = np.vstack([b[1] + k for b, k in zip(B[st], o)]); tris += len(F); prims.append({'pos': np.round(np.vstack([b[0] for b in B[st]]), 5), 'col': np.round(np.vstack([b[2] for b in B[st]]) * 1023) / 1023, 'col16': True, 'joints': np.vstack([b[3] for b in B[st]]), 'weights': np.vstack([b[4] for b in B[st]]), 'idx': F, 'mat': mats[st]})
            sk = g.skin(J, [np.eye(4).reshape(-1)] * len(J), skeleton=gate); mn = g.node(p.name, g.mesh(p.name + '_mesh', prims), skin=sk); g.j['scenes'][0]['nodes'] += [gate, mn]; gates[p.name] = gate; clips.append((p, T, ch)); info[p.name] = {'duration': round(p.dur, 3), 'loop': p.loop, 'triangles': int(tris), 'joints': len(J) - 1, 'stoffe': len(prims)}
        for p, T, ch in clips: g.animation(p.name, [(gt, 'scale', T[[0, -1]], np.full((2, 3), 1.0 if o == p.name else 0.0), 'STEP') for o, gt in gates.items()] + ch)
        d = os.path.join(ziel, s.id); os.makedirs(d, exist_ok=True); f = os.path.join(d, s.id + '.glb'); g.save(f); roh = os.path.getsize(f)
        json.dump({'id': s.id, 'parts': [p.name for p in s.ph], 'frames': {}, 'fps': max(p.fps for p in s.ph), 'additive': True, 'clips': {k: {q: v[q] for q in ('duration', 'loop', 'triangles')} for k, v in info.items()}, 'blend': {'Core': 'opaque', 'Glow': 'additive', **({'Staub': 'alpha'} if mats['staub'] is not None else {})}}, open(os.path.join(d, s.id + '.json'), 'w'), indent=2, ensure_ascii=False)
        return f, roh, info


def fx(f): FX.ALLE[f.__name__] = f; return f


def schein(r, st=GOLD, a=0.4, seed=1, blaetter=5, n=12, rings=4):
    """Lichthof um einen festen Körper: viele dünne Blätter in allen Richtungen, keins sticht als Linie hervor."""
    g = rnd(seed); return total([scheibe(r, st, n, rings, a / blaetter * 2.2, 1.1, seed=seed + k).q((np.cos(k * 2.4) * np.sqrt(1 - ((k + .5) / blaetter) ** 2), (k + .5) / blaetter, np.sin(k * 2.4) * np.sqrt(1 - ((k + .5) / blaetter) ** 2))).r(90 * (k % 2), g.uniform(0, 90), 0) for k in range(blaetter)])


def woge(r0, r1, te, a, b, c, d, h, t0=0.0, dreh=14, y=0.0, z=0.0):
    """Bewegung einer Sandwelle oder Spritzkrone: läuft von r0 nach r1 aus, richtet sich auf (a bis b) und versinkt im Boden (c bis d) statt flachgedrückt liegen zu bleiben."""
    return lambda u: (lambda R, k: dict(t=(0, y - (h + 0.09) * k, z), r=(0, dreh * u, 0), s=np.array([R, float(ease((u - a) / (b - a))) * (1 - 0.5 * k), R]) if a < u < d else E3 * 0))(r0 + (r1 - r0) * out((u - t0) / te), float(ease((u - c) / (d - c))))


def staubring(ph, n=8, R=1.0, seed=1, r0=0.26, hoch=0.35, a=0.5, t0=0.0, t1=1.0, st=STAUB, y=0.10, lagen=2, start=0.2):
    """Staubballen quellen ringförmig nach außen, rollen und steigen."""
    g = rnd(seed)
    for i in range(n):
        an = TAU * (i + g.uniform(-0.3, 0.3)) / n; k = g.uniform(0.75, 1.2); dr = g.choice([-1, 1]) * g.uniform(40, 110)
        ph(wolke(r0 * k, st, a, seed * 31 + i, lagen=lagen), 'dunst', lambda u, an=an, k=k, dr=dr: (lambda v: dict(t=(np.cos(an) * R * k * (start + (1 - start) * out(v)), y + hoch * k * v ** 0.8, np.sin(an) * R * k * (start + (1 - start) * out(v))), r=(0, dr * v * 0.4, dr * v), s=E3 * (0.35 + 1.05 * out(v)) * ease(v / 0.10) * (1 - ease((v - 0.42) / 0.58))))(np.clip((u - t0) / (t1 - t0), 0, 1)))


def funkenflug(ph, n=3, je=10, R=1.0, seed=1, st=GOLD, L=0.2, up=1.0, g=0.5, t0=0.0, t1=0.8, w=None, y=0.0, flach=0.0):
    """Mehrere Funkenschalen fliegen nacheinander auseinander und sinken."""
    for i in range(n): k = 1 - 0.22 * i; ph(funkenkranz(je, seed * 13 + i, L, w or L * 0.10, st, up, 0.7, flach), 'glow', lambda u, i=i, k=k: (lambda v: dict(t=(0, y - g * R * v * v, 0), r=(0, 25 * i, 0), s=E3 * R * k * (0.06 + 0.94 * out(v)) * ease(v / 0.06) * np.array([1, 1, 1]) * (1 - ein((v - 0.35) / 0.65))))(np.clip((u - t0 - 0.03 * i) / (t1 - t0), 0, 1)))


def brocken(ph, n=8, R=1.0, seed=1, r0=0.10, hoch=1.6, g=2.6, t0=0.0, t1=1.0, sub=1, y=0.05, boden=0.03, von=0.25, st=STEIN, glanz=None, auf=0.06):
    """Bruchstücke fliegen im Bogen heraus, drehen sich und bleiben kurz liegen."""
    r = rnd(seed)
    for i in range(n): an = TAU * (i + r.uniform(-0.35, 0.35)) / n; k = r.uniform(0.55, 1.15); q = r0 * r.uniform(0.55, 1.25); ph(klotz(q, sub, seed * 17 + i, 10, glanz=glanz, st=st), 'core', wurf((np.cos(an) * von, y, np.sin(an) * von), (np.cos(an) * R * k, hoch * r.uniform(0.6, 1.15), np.sin(an) * R * k), g, t0 + r.uniform(0, 0.04), t1, r.uniform(-900, 900, 3), boden=None if boden is None else boden + q * 0.35, auf=auf, ab=0.25))

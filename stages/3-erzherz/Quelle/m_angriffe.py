"""Angriffseffekte der Kohlemine im RuneFX-Format (gate_<phase>, Gelenke <phase>_<i>, Stoffe Core und Glow). Flug und Kegel zeigen nach −Z, Flächen haben Radius 1.
Je Effekt zwei Ordner: <id> (PC, fein) und <id>q (Quest, gleiche Phasen und Zeiten, sparsam). Kennungen ohne Unterstrich, weil loadRune() nur [a-z0-9] annimmt.
Aufruf: python3 m_angriffe.py [id,id …]"""
import os, sys, json
import numpy as np
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HIER, '..', '..', '..', 'azgoroth', 'Quelle'))
import effekte as E
from effekte import Netz, total, gridF, ramp, hexc, ease, out, pop, FX, FIRE, LAVA, kugel
from sdf import vnormals, worley, rot
from scipy.spatial import ConvexHull
ERZ = [(0, '#f0fffc'), (.28, '#8ff6ea'), (.62, '#28c4bc'), (1, '#0a4e5c')]; SEELE = [(0, '#f0fff4'), (.30, '#90ffc8'), (.66, '#1eb48c'), (1, '#083f44')]; BLANK = [(0, '#ffffff'), (.35, '#d4e8f8'), (1, '#4c6c90')]; AMET = [(0, '#fdf0ff'), (.28, '#d8a0ff'), (.68, '#8a3ce8'), (1, '#34107a')]; GOLD = [(0, '#fff8d8'), (.35, '#ffd460'), (1, '#b86a14')]
ROT = [(0, '#ffe0a8'), (.3, '#ff9038'), (.7, '#ee3c14'), (1, '#7a1408')]; FELS = ('#453d37', '#a09283'); KOHLE = ('#201e28', '#686680'); HOLZ = ('#4a2c1a', '#c08850'); BEIN = ('#8a6c48', '#fbeecb'); STAUB = [(0, '#6b6055'), (1, '#1d1918')]; RUSS = [(0, '#3c3837'), (1, '#121012')]; DAMPF = [(0, '#b8c8d0'), (1, '#48565e')]
LICHT = np.array([.30, .85, .42]); Q = ['pc']; ALL = []; TAU = 2 * np.pi; rnd = lambda s: np.random.default_rng(s); V1 = np.ones(3)
fx = lambda f: (ALL.append(f), f)[1]
pc = lambda: Q[0] == 'pc'
je = lambda a, b: a if pc() else b          # PC, Quest
z_ = lambda n, mn=2: max(mn, int(round(n * je(1, .42))))   # Stückzahl
f_ = lambda n, mn=4: max(mn, int(round(n * je(1, .50))))   # Feinheit


# ---------------------------------------------------------------- Formen
def scheibe(r=1.0, st=ERZ, n=44, rings=9, a=.6, **k): return E.scheibe(r, st, f_(n, 12), f_(rings, 4), a, **k)
def boden(r=1.0, st=ERZ, a=.5, y=.02, **k): return scheibe(r, st, a=a, **k).r(-90, 0, 0).t(0, y, 0)
def puff(r=1.0, st=ERZ, a=.5, seed=1, n=26, rings=7): return E.puff(r, st, a, seed, f_(n, 9), f_(rings, 3))
def zunge(L=1.0, w=.2, st=ERZ, a=.55, seed=1, nu=18, nv=7, sheets=3, bend=.18): return E.zunge(L, w, st, a, seed, f_(nu, 5), je(nv, 3), je(sheets, 2), bend)
def welle(r=1.0, w=.2, st=ERZ, a=.9, n=96, rings=8, y=.03, wave=0.0): return E.welle(r, w, st, a, f_(n, 24), f_(rings, 4), y, wave)
def funke(L=.12, w=.014, st=((0, '#fffbe0'), (1, '#ff9a2a'))): return E.zunge(L, w, list(st), 1.0, 1, je(7, 4), 3, je(2, 1), .02)
def band(*a, n=70, m=6, **k): return E.band(*a, n=f_(n, 14), m=je(m, 3), **k)


def stein(r=.3, sub=3, seed=1, c=FELS, ader=None, staerke=.6, form=(1, 1, 1), kant=.24):
    """Kantiger Brocken: Hülle um gestreute Punkte, jede Bruchfläche fein geteilt, Kanten hell abgestoßen, Licht eingerechnet; ader = leuchtende Risse."""
    g = rnd(seed); n = 15; k = np.arange(n); y = 1 - 2 * (k + .5) / n; a = k * 2.39996 + seed; d = np.stack([np.cos(a) * np.sqrt(1 - y * y), y, np.sin(a) * np.sqrt(1 - y * y)], 1) + g.normal(0, .20, (n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); K = d * g.uniform(.76, 1.02, (n, 1)); H = ConvexHull(K); m = 2 ** int(np.clip(sub - je(1, 2), 0, 3))
    ij = [(p, q) for p in range(m + 1) for q in range(m + 1 - p)]; nr = {e: z for z, e in enumerate(ij)}; B = np.array([[1 - (p + q) / m, p / m, q / m] for p, q in ij]); T = [(nr[p, q], nr[p + 1, q], nr[p, q + 1]) for p, q in ij if p + q < m] + [(nr[p + 1, q], nr[p + 1, q + 1], nr[p, q + 1]) for p, q in ij if p + q < m - 1]; T = np.array(T)
    V, N, R, F = [], [], [], []; nach = H.neighbors; eq = H.equations[:, :3]
    for z, t in enumerate(H.simplices):
        P = K[t]; e = eq[z]; um = np.cross(P[1] - P[0], P[2] - P[0]) @ e < 0; h = [np.linalg.norm(np.cross(P[(x + 1) % 3] - P[x], P[(x + 2) % 3] - P[x])) / max(np.linalg.norm(P[(x + 2) % 3] - P[(x + 1) % 3]), 1e-6) for x in range(3)]
        rand = np.min([np.where(eq[nach[z][x]] @ e > .93, 9, B[:, x] * h[x]) for x in range(3)], 0); F.append((T[:, ::-1] if um else T) + len(V) * len(B)); V.append(B @ P); N.append(np.tile(e, (len(B), 1))); R.append(rand)
    V, N, R, F = np.concatenate(V), np.concatenate(N), np.concatenate(R), np.concatenate(F); f1, f2, _ = worley(V + seed * 2.3, .55, seed); h1, h2, _ = worley(V - seed * 1.7, .24, seed + 5); form = np.array(form); P = V * (1 - .07 * f1 - .05 * h1)[:, None] * form * r; N = N / form; N /= np.linalg.norm(N, axis=1, keepdims=True)
    sh = .20 + .95 * np.clip(N @ LICHT * .5 + .5, 0, 1) ** 1.5; kh = np.clip(1 - R / .085, 0, 1) if m > 1 else 0 * R; w = np.clip(.30 + .24 * (N @ LICHT) + .85 * (f1 - f1.mean()) + .75 * (h1 - h1.mean()) + .55 * kh, 0, 1); fuge = .62 + .38 * np.clip((h2 - h1) / .22, 0, 1) if m > 2 else 1 + 0 * R; C = (hexc(c[0]) + (hexc(c[1]) - hexc(c[0])) * w[:, None]) * (sh * fuge)[:, None]
    if ader is not None: q = np.clip(1 - (f2 - f1) / .13, 0, 1)[:, None] * staerke; C = C * (1 - q) + ramp(1 - q[:, 0], ader) * q
    return Netz(P, F, C)


def flach(V, F, C, A=1.0):
    """Harte Kanten: jede Fläche bekommt eigene Ecken und eigenes Licht."""
    V = np.asarray(V, float); F = np.asarray(F); P = V[F].reshape(-1, 3); n = np.cross(P[1::3] - P[0::3], P[2::3] - P[0::3]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); m = P.reshape(-1, 3, 3).mean(1) - V.mean(0); n = np.where((n * m).sum(1, keepdims=True) < 0, -n, n); sh = np.repeat(.24 + .92 * np.clip(n @ LICHT * .5 + .5, 0, 1) ** 1.6, 3)[:, None]; C = np.broadcast_to(np.asarray(C, float), (len(V), 3)); return Netz(P, np.arange(len(P)).reshape(-1, 3), np.clip(C[F].reshape(-1, 3) * sh, 0, 1), A)


def koernig(N, m, seed=1, zelle=.05, k=.5):
    """Flächen m-fach teilen und mit Körnung, Fugen und hellen Bruchkanten einfärben (Netz aus flach())."""
    if m < 2: return N
    ij = [(p, q) for p in range(m + 1) for q in range(m + 1 - p)]; nr = {e: z for z, e in enumerate(ij)}; B = np.array([[1 - (p + q) / m, p / m, q / m] for p, q in ij]); T = np.array([(nr[p, q], nr[p + 1, q], nr[p, q + 1]) for p, q in ij if p + q < m] + [(nr[p + 1, q], nr[p + 1, q + 1], nr[p, q + 1]) for p, q in ij if p + q < m - 1])
    P = np.einsum('bk,fkx->fbx', B, N.V[N.F]).reshape(-1, 3); C = np.einsum('bk,fkx->fbx', B, np.broadcast_to(N.C, (len(N.V), 3))[N.F]).reshape(-1, 3); F = (T[None] + (np.arange(len(N.F)) * len(B))[:, None, None]).reshape(-1, 3); f1, f2, _ = worley(P + seed * 1.31, zelle * 1.8, seed); g1, _, _ = worley(P - seed * .7, zelle * .7, seed + 3)
    # echte Kanten (Knick zur Nachbarfläche) hell abstoßen
    Q = N.V[N.F]; n = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); gr = max(np.ptp(N.V, axis=0).min(), 1e-6); key = np.round(Q / gr * 500).astype(int); D = {}
    for f in range(len(Q)):
        for x in range(3): e = (tuple(key[f, (x + 1) % 3]), tuple(key[f, (x + 2) % 3])); D.setdefault((min(e), max(e)), []).append((f, x))
    R = np.full((len(Q), len(B)), 9.0)
    for L in D.values():
        if len(L) == 2 and abs(n[L[0][0]] @ n[L[1][0]]) < .95:
            for f, x in L: h = np.linalg.norm(np.cross(Q[f, (x + 1) % 3] - Q[f, x], Q[f, (x + 2) % 3] - Q[f, x])) / max(np.linalg.norm(Q[f, (x + 2) % 3] - Q[f, (x + 1) % 3]), 1e-9); R[f] = np.minimum(R[f], B[:, x] * h)
    hell = np.clip(1 - R.reshape(-1) / (gr * .11), 0, 1) * np.clip(.35 + 1.1 * f1, .2, 1)
    return Netz(P, F, np.clip(C * np.clip(1 + 1.1 * k * (f1 / f1.mean() - 1) + 1.0 * k * (g1 / g1.mean() - 1) - .45 * np.clip(1 - (f2 - f1) / (zelle * .35), 0, 1) + .9 * hell, .18, 2.2)[:, None], 0, 1))


def scholle(r=.2, h=.10, seed=1, c=FELS, ecken=7, glut=None):
    """Aufbrechende Bodenscholle mit gebrochener Kante; glut = Farbe der leuchtenden Unterseite."""
    g = rnd(seed); a = np.sort(np.arange(ecken) * TAU / ecken + g.uniform(-.28, .28, ecken)); R = r * g.uniform(.72, 1.12, ecken); o = np.stack([np.cos(a) * R, 0 * a, np.sin(a) * R], 1); u = lambda k, y: o * k + [0, y, 0]; L = [u(.86, h * .5), u(1.0, h * .30), u(.95, -h * .15), u(.62, -h * .6)] if pc() else [u(.95, h * .5), u(.75, -h * .5)]; V = np.vstack(L + [[[0, h * .56, 0]], [[0, -h * .8, 0]]]); n = ecken; F = []
    for l in range(len(L) - 1): F += [(l * n + i, l * n + (i + 1) % n, (l + 1) * n + i) for i in range(n)] + [(l * n + (i + 1) % n, (l + 1) * n + (i + 1) % n, (l + 1) * n + i) for i in range(n)]
    e = len(L) * n; F += [(e, i, (i + 1) % n) for i in range(n)] + [(e + 1, e - n + i, e - n + (i + 1) % n) for i in range(n)]; t = np.r_[np.repeat(np.linspace(1, 0, len(L)), n), 1.0, 0.0][:, None]; C = hexc(c[0]) * (1 - t) + hexc(c[1]) * t; m = koernig(flach(V, F, C), je(4, 2), seed, r * .32)
    if glut: k = np.clip(-m.V[:, 1:2] / (h * .6), 0, 1); m.C = m.C * (1 - k) + ramp(1 - k[:, 0], glut) * k
    return m


def zacke(h=.5, r=.1, seed=1, c=FELS, spitze=None, fuss=None, n=6):
    """Kantiger Stein- oder Kristallzacken nach +Y: Prisma mit schiefer Spitze, heller Kante, glühendem Fuß."""
    g = rnd(seed); a = np.arange(n) * TAU / n + g.uniform(-.2, .2, n); R = r * g.uniform(.8, 1.12, n); o = np.stack([np.cos(a) * R, 0 * a, np.sin(a) * R], 1); y = h * g.uniform(.58, .80, n); L = [o, o * .92 + np.stack([0 * a, y * .5, 0 * a], 1), o * .78 + np.stack([0 * a, y, 0 * a], 1)] if pc() else [o, o * .80 + np.stack([0 * a, y, 0 * a], 1)]; V = np.vstack(L + [[[g.uniform(-.3, .3) * r, h, g.uniform(-.3, .3) * r]]]); F = []
    for l in range(len(L) - 1): F += [(l * n + i, l * n + (i + 1) % n, (l + 1) * n + i) for i in range(n)] + [(l * n + (i + 1) % n, (l + 1) * n + (i + 1) % n, (l + 1) * n + i) for i in range(n)]
    e = len(L) * n; F += [(e, e - n + i, e - n + (i + 1) % n) for i in range(n)]; t = np.clip(V[:, 1:2] / h, 0, 1); C = ramp(1 - t[:, 0] * .85, spitze) if spitze else hexc(c[0]) * (1 - t) + hexc(c[1]) * t
    if fuss: k = np.clip(1 - t / .4, 0, 1); C = C * (1 - k) + ramp(1 - k[:, 0], fuss) * k
    return flach(V, F, C) if spitze else koernig(flach(V, F, C), je(6, 2), seed, r * .55)


def risse(n=11, seed=2, a=1.0, r=.95, st=ERZ, w0=.05, aeste=True):
    """Leuchtende Risse vom Mittelpunkt aus, mit Verzweigungen."""
    g = rnd(seed); ms = []; m = f_(16, 6); q = np.linspace(-1, 1, je(5, 3))
    def zug(p, ang, L, w):
        t = np.linspace(0, 1, m); a2 = ang + np.cumsum(g.normal(0, .13, m)); s = np.cumsum(np.stack([np.cos(a2), 0 * t, np.sin(a2)], 1) * L / m, 0) + p; d = np.gradient(s, axis=0); x = np.stack([-d[:, 2], 0 * t, d[:, 0]], 1); x /= np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-9); b = w * (1 - t) ** .7 + .004; V = np.array([s[j] + x[j] * b[j] * k for j in range(m) for k in q]); V[:, 1] = .025; vv = np.tile(np.abs(q), m); ms.append(Netz(V, gridF(m, len(q)), ramp(vv * .75 + np.repeat(t, len(q)) * .2, st), a * (1 - .9 * vv ** 1.5) * np.repeat(1 - t ** 3, len(q)))); return s
    for i in range(z_(n, 6)):
        an = i / z_(n, 6) * TAU + g.uniform(-.2, .2); s = zug(np.array([np.cos(an), 0, np.sin(an)]) * .04, an, r * g.uniform(.62, .96), w0)
        if aeste: [zug(s[int(m * k)], an + v * g.uniform(.5, .95), r * g.uniform(.18, .34), w0 * .5) for k, v in ((.40, 1), (.62, -1))[:je(2, 1)]]
    return total(ms)


def klinge(R=.95, a0=-65, a1=65, w=.10, st=BLANK, a=1.0, wolb=.03, n=60, m=7, spitz=.6, kante=False):
    """Gewölbte Sichel in der XZ-Ebene (vorn −Z), innen durchscheinend, außen scharf; kante = nur die blanke Schneide."""
    n = f_(n, 14); m = je(m, 4); ph = np.radians(np.linspace(a0, a1, n)); u = np.linspace(0, 1, n); b = w * np.sin(np.pi * np.clip(u * .96 + .02, 0, 1)) ** spitz; q = np.linspace(.72 if kante else 0, 1, m); V = np.array([[np.sin(p) * (R - b[i] * (1 - c)), wolb * np.sin(np.pi * c) * (1 if not kante else .4), -np.cos(p) * (R - b[i] * (1 - c))] for i, p in enumerate(ph) for c in q]); t = np.tile(q, n); uu = np.repeat(u, m)
    return Netz(V, gridF(n, m), ramp(np.clip((1 - t) * .62, 0, 1), st), a * t ** (.2 if kante else .85) * (.30 + .70 * uu) * np.minimum(1, (1 - uu) * 12 + .1))


def rohr(P, r, c, n=8, st=None, a=1.0):
    """Gerundeter Schlauch durch Punkte (Knochen, Stiel); r je Punkt."""
    P = np.asarray(P, float); n = f_(n, 4); r = np.broadcast_to(r, len(P)); d = np.gradient(P, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); h = np.array([0, 1, 0]) if abs(d[0][1]) < .9 else np.array([1, 0, 0]); x = np.cross(h, d); x /= np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-9); y = np.cross(d, x); w = np.linspace(0, TAU, n, endpoint=False); O = np.cos(w)[None, :, None] * x[:, None] + np.sin(w)[None, :, None] * y[:, None]; V = (P[:, None] + O * r[:, None, None]).reshape(-1, 3); s = np.clip(O.reshape(-1, 3) @ LICHT * .5 + .5, 0, 1)[:, None]
    return Netz(V, gridF(len(P), n, True), hexc(c[0]) * (1 - s) + hexc(c[1]) * s if st is None else ramp(1 - s[:, 0], st), a)
def knochen(p, q, r, c=BEIN, st=None): p, q = np.array(p, float), np.array(q, float); t = np.array([-.02, .06, .20, .5, .80, .94, 1.02]) if pc() else np.array([0, .15, .85, 1.0]); k = np.array([.3, 1.25, .85, .70, .85, 1.25, .3]) if pc() else np.array([.6, 1.1, 1.1, .6]); return rohr(p + (q - p) * t[:, None], r * k, c, 7, st)


def hand(seed=1, greif=0.0, c=BEIN, st=None):
    """Knochenhand mit Unterarm, wächst nach +Y (Höhe etwa 1); greif 0 = gespreizt, 1 = Faust."""
    g = rnd(seed); ms = [knochen((.035, -.45, 0), (.03, .28, 0), .045, c, st), knochen((-.04, -.45, 0), (-.035, .28, .01), .038, c, st)]
    for i in range(4):
        x = (i - 1.5) * .075; p = np.array([x * .55, .30, 0]); k = np.array([x * 1.25, .56 - .02 * abs(i - 1.4), .02]); ms.append(knochen(p, k, .030, c, st)); an = np.radians(12 + 48 * greif + g.uniform(-9, 9)); sp = (i - 1.5) * .13 * (1 - greif)
        for l, rr, dz in ((.17, .027, 0), (.13, .023, 26 + 40 * greif), (.10, .019, 30 + 40 * greif)): an = an + np.radians(dz); q = k + np.array([np.sin(sp) * l, np.cos(an) * l, np.sin(an) * l]); ms.append(knochen(k, q, rr, c, st)); k = q
    p = np.array([.06, .33, .02]); [ms.append(knochen(a, b, rr, c, st)) for a, b, rr in (((.055, .32, .02), (.17, .44, .08), .030), ((.17, .44, .08), (.235, .56, .13), .026), ((.235, .56, .13), (.25, .66, .20), .021))]; return total(ms)


SCHAEDEL = {}
def schaedelkopf(r=.3, st=SEELE, sub=3, auf=16):
    """Geisterschädel nach dem Bergmannsschädel des Kits: Augenhöhlen, Nase, Zähne, offener Unterkiefer, Gesicht nach −Z; deckend, Licht und Tiefe eingemalt."""
    if Q[0] not in SCHAEDEL:
        sys.path[:0] = [HIER, os.path.join(HIER, '..', '..', 'werkstatt'), os.path.join(HIER, '..', '..', '..', 'mondschloss', 'Quelle')]
        import stage, m_fels, zlib; from bau import S; S.art = 'pc'; S.rng = np.random.default_rng(7); n0 = len(m_fels.schaedel(1.0, False).P); S.rng = np.random.default_rng(7); m = m_fels.schaedel(1.0); V = np.array(m.P, float); k = np.arange(len(V)) >= n0; w = np.radians(auf); c = np.array([0, .055, -.015]); L = V[k] - c; V[k] = np.stack([L[:, 0], L[:, 1] * np.cos(w) - L[:, 2] * np.sin(w), L[:, 1] * np.sin(w) + L[:, 2] * np.cos(w)], 1) + c
        lum = np.asarray(m.C)[:, :3].mean(1); SCHAEDEL[Q[0]] = V, np.asarray(m.F).astype(int), np.asarray(m.N), np.clip(1.25 - lum / np.percentile(lum, 85) * 1.25, 0, 1)
    V, F, N, tief = SCHAEDEL[Q[0]]; k = 8.0 * r; dreh = np.array([-1, 1, -1]); P = (V - [0, .085, 0]) * k * dreh; N = N * dreh; h = np.clip(.24 + .62 * np.clip(N @ LICHT, -.3, 1) + .24 * np.clip(-N[:, 2], 0, 1), 0, 1); C = ramp(np.clip(.10 + .78 * (1 - h) + .75 * tief, 0, 1), st) * (1 - .55 * tief[:, None]); L = [Netz(P, F, np.clip(C, 0, 1))]
    for s in (-1, 1): v, f = kugel(1); L.append(Netz(v * .0095 * k + np.array([s * .029, .001, -.072]) * k, f, np.array([1, 1, .90])))
    return total(L)
def geist(add, fn, r=.3, st=SEELE, a=.5, seed=1, sub=3):
    """Schädel (deckend) mit Lichthof und Schleppe (+Z) unter derselben Bewegung."""
    add(schaedelkopf(r, st, sub), False, fn); add(total([zunge(r * (3.2 - .5 * k), r * .60, st, a, seed * 7 + k, 18, 5, 2, .16).r(90, 0, 0).t(r * .2 * np.sin(k * 2.1), r * (.30 - .25 * k), r * .35) for k in range(je(4, 2))]), True, fn)

def linie(p, q, w=.02, st=ERZ, a=.95, y=.03, n=6):
    """Leuchtstrich am Boden (XZ) mit weichen Rändern."""
    p, q = np.array(p, float), np.array(q, float); d = q - p; x = np.array([-d[1], d[0]]) / max(np.linalg.norm(d), 1e-9); t = np.linspace(0, 1, f_(n, 2)); c = np.linspace(-1, 1, je(5, 3)); V = np.array([[*(p + d * k + x * w * e), 0] for k in t for e in c])[:, [0, 2, 1]]; V[:, 1] = y; return Netz(V, gridF(len(t), len(c)), ramp(np.tile(np.abs(c), len(t)) * .8, st), a * (1 - np.tile(np.abs(c), len(t)) ** 2 * .96))
def zeichen(r=.5, st=ERZ, a=.95, y=.03):
    """Grubenzeichen: Raute mit gekreuztem Schlägel und Eisen."""
    e = [(0, -r), (r * .72, 0), (0, r), (-r * .72, 0)]; ms = [linie(e[i], e[(i + 1) % 4], .026 * r * 2, st, a, y) for i in range(4)] + [linie(np.array(e[i]) * .84, np.array(e[(i + 1) % 4]) * .84, .009 * r * 2, st, a * .8, y) for i in range(4)]
    for s in (1, -1): d = np.array([s * .42, -.62]) * r; k = np.array([.83, s * .56]) * r; ms += [linie(-d * .70, d * .66, .018 * r * 2, st, a, y), linie(d * .60 - k * .17, d * .60 + k * (.17 if s > 0 else .24), .046 * r * 2, st, a, y)]
    return total(ms)
def zahnkranz(R=1.0, n=24, l=.07, w=.018, st=ERZ, a=.9, y=.03): n = z_(n, 10); return total([linie((np.cos(k) * (R - l * (1.6 if i % 4 == 0 else 1)), np.sin(k) * (R - l * (1.6 if i % 4 == 0 else 1))), (np.cos(k) * R, np.sin(k) * R), w, st, a, y, 3) for i, k in enumerate(np.arange(n) * TAU / n)])


# ---------------------------------------------------------------- Bewegte Schwärme
def funken(add, n, R, seed, up=1.0, L=.14, g=1.0, t0=0.0, t1=1.0, st=((0, '#fffbe0'), (1, '#ff9a2a')), y=0.0):
    r = rnd(seed)
    for _ in range(z_(n, 5)):
        d = r.normal(size=3); d[1] = abs(d[1]) * up + .3; d /= np.linalg.norm(d); sp = R * r.uniform(.5, 1); yaw = np.degrees(np.arctan2(d[0], d[2])); pit = np.degrees(np.arccos(d[1])); s0 = r.uniform(.6, 1.3); add(funke(L, L * .12, st).r(pit, yaw, 0), True, lambda u, d=d, sp=sp, s0=s0: (lambda v: {'t': d * sp * out(v) - np.array([0, g * .8, 0]) * v ** 2 * sp + np.array([0, y, 0]), 's': s0 * (v > 0) * (1 - ease((v - .45) / .55)) + 1e-3})(np.clip((u - t0) / t1, 0, 1)))
def wolke(r=.3, seed=1, st=STAUB, sub=3):
    """Plastisches Staubwölkchen: mehrere verschmolzene Ballen, oben hell, unten dunkel (deckend, schrumpft beim Verwehen)."""
    g = rnd(seed); V, F = kugel(je(sub, 2 if sub > 2 else 1)); a = np.arange(9) * 2.4 + g.uniform(0, 6); B = np.r_[[[0, 0, 0]], np.stack([np.cos(a) * .46, g.uniform(-.22, .38, 9), np.sin(a) * .46], 1)]; R = np.r_[.70, g.uniform(.40, .58, 9)]; d = np.full(len(V), .3)
    for b, q in zip(B, R): p = V @ b; k = p * p - b @ b + q * q; d = np.maximum(d, np.where(k > 0, p + np.sqrt(np.maximum(k, 0)), 0))
    w1, _, _ = worley(V * d[:, None] + seed * 1.3, .42, seed); w2, _, _ = worley(V * d[:, None] - seed * .7, .19, seed + 3); d = d * (1.10 - .34 * np.clip(w1, 0, 1) ** 1.3 - .16 * np.clip(w2, 0, 1)); P = V * d[:, None] * r; N = vnormals(P, F); h = np.clip(.46 + .46 * (N @ LICHT) + .25 * (d - .80) - .42 * (w1 - .35) - .22 * (w2 - .35), 0, 1)[:, None]; C = hexc(st[-1][1]) * (1 - h) + np.minimum(hexc(st[0][1]) * 1.25, 1) * h; return Netz(P, F, C)
STAUBG = [(0, '#8c7860'), (.5, '#5a4a3a'), (1, '#2a2018')]
def staub(add, n, R, seed, r0=.30, rise=.4, a=.28, st=STAUB, t0=0.0, ring=True, y=.08):
    """Staub: weiche, durchscheinende Schwaden (Glow) statt fester Ballen, dazwischen Grus."""
    r = rnd(seed); n = z_(n, 4)
    for i in range(n):
        an = i / n * TAU + r.uniform(-.25, .25); k = r.uniform(.75, 1.25); w = r.uniform(-70, 70); d0 = r.uniform(0, .10); m = puff(r0 * 1.05 * k, STAUBG, a * .36, seed + i, 20, 6).r(r.uniform(0, 90), r.uniform(0, 90), 0)
        add(m, True, lambda u, an=an, k=k, w=w, d0=d0: (lambda v: {'t': (np.cos(an) * R * k * (out(v) if ring else .4 + .6 * v), y + r0 * .35 + rise * out(v) * k * .8, np.sin(an) * R * k * (out(v) if ring else .4 + .6 * v)), 's': (.30 + 1.05 * out(v / .6)) * (v > 0) * (1 - ease((v - .42) / .58)) + 1e-3, 'r': (w * .4 * v, w * v, 0)})(np.clip((u - t0 - d0) / (1 - t0 - d0), 0, 1)))
def truemmer(add, n, R, seed, gr=(.03, .08), up=(.5, 1.3), c=FELS, ader=None, t0=0.0, T=1.0, sub=2, form=None, y=0.0, boden_=.02, ab=0.0):
    """Hochgeschleuderte Brocken auf Wurfbahnen, die einmal aufprallen und liegen bleiben, bis sie versinken."""
    r = rnd(seed)
    for k in range(z_(n, 4)):
        an = r.uniform(0, TAU); v = r.uniform(.45, 1.0) * R; h = r.uniform(*up); g = r.uniform(*gr); w = r.uniform(-720, 720, 2); tf = r.uniform(.42, .62); cc = c[k % len(c)] if isinstance(c[0], tuple) else c; m = (form or stein)(g, sub, seed * 31 + k, cc, ader) if form is None else form(g, seed * 31 + k)
        def bahn(u, an=an, v=v, h=h, w=w, tf=tf, g=g):
            q = np.clip((u - t0) / T, 0, 1); a = min(q / tf, 1); b = np.clip((q - tf) / (.20), 0, 1); weg = a * .82 + .18 * out(b); yy = y * (1 - a) + 4 * h * a * (1 - a) + .16 * h * 4 * b * (1 - b); dr = a + .25 * out(b); weg_ = ease((q - .80) / .20); return {'t': (np.cos(an) * (ab + v * weg), max(boden_, yy + boden_) - g * 1.6 * weg_, np.sin(an) * (ab + v * weg)), 'r': (w[0] * dr, w[1] * dr, 0), 's': 1.0 if q > 0 else 1e-3}
        add(m, False, bahn)
def kranz(add, n, form, R=(.6, .9), seed=1, neig=25, tief=.3, t0=0.0, lauf=.12, halt=.74, wippen=0.0):
    """Ringsum aufbrechende Zacken oder Schollen: schießen von innen nach außen hoch und versinken wieder. form(k) -> (Netz, Höhe)."""
    r = rnd(seed); n = z_(n, 6)
    for k in range(n):
        an = (k + r.uniform(-.3, .3)) / n * TAU; q = r.uniform(*R); m, h = form(k); m = m.r(np.degrees(np.sin(an)) * neig / 57.3, 0, -np.degrees(np.cos(an)) * neig / 57.3); s0 = t0 + lauf * q + r.uniform(0, .03); add(m.t(np.cos(an) * q, 0, np.sin(an) * q), False, lambda u, h=h, s0=s0: {'t': (0, -(h + .05) * (1 - out((u - s0) / .09)) * 1.15 + .10 * h * np.sin(np.pi * np.clip((u - s0) / .16, 0, 1)) - (h + .06) * 1.2 * ease((u - halt) / (.98 - halt)), 0)})
def ringe(add, n, st, a=.85, w=.28, t0=0.0, dt=.10, T=.38, hoch=1.4, R=1.0, y=.03):
    for k in range(n): add(welle(1.0, w, st, a * (1 - .18 * k), 96, 8, y), True, lambda u, k=k: (lambda v: {'s': np.array([1, hoch, 1]) * R * (.06 + .97 * out(v)) * (v > 0) * (1 - ease((v - .55) / .45)) + 1e-3})(np.clip((u - t0 - dt * k) / T, 0, 1)))


# ================================================================ Morl
@fx
def ehhieb():
    f = FX('ehhieb', 'Hackenhieb', 'Nahkampf', 'Hieb der Spitzhacke: blanke Sichel mit Erzader fegt vorn herum und nach unten (area, 0,6 s, Radius 1, vorn −Z; im Spiel 3,8), Einschlag der Spitze im Boden (impact, Radius 1; im Spiel etwa 1,4).'); add = f.phase('area', .6); r = rnd(4)
    for k in range(3): add(klinge(.98 - .10 * k, -84 + 6 * k, 62, .46 - .08 * k, BLANK if k != 1 else ERZ, .80 - .12 * k, .07).r(0, 0, -20).t(0, .36 - .04 * k, 0), True, lambda u, k=k: {'r': (0, 78 - 118 * out((u - .025 * k) / .5), 0), 's': V1 * pop(u, .02 * k, .10 + .02 * k, .42, .95) + 1e-3})
    add(klinge(.985, -78, 62, .17, BLANK, 1.0, .03, kante=True).r(0, 0, -20).t(0, .36, 0), True, lambda u: {'r': (0, 78 - 118 * out(u / .5), 0), 's': V1 * pop(u, 0, .08, .34, .7) + 1e-3})
    for i in range(z_(26, 7)): a0 = np.radians(r.uniform(-55, 60)); L = r.uniform(.05, .11); v = r.uniform(.1, .4); s0 = .08 + .32 * (60 - np.degrees(a0)) / 115; add(funke(L, L * .13) if i % 3 else funke(L, L * .15, ERZ), True, lambda u, a0=a0, v=v, s0=s0: {'t': (np.sin(a0) * (.9 + v * max(0, u - s0)), .34 - .34 * np.sin(a0) + v * (u - s0) - 1.1 * max(0, u - s0) ** 2, -np.cos(a0) * (.9 + v * max(0, u - s0))), 's': pop(u, s0, s0 + .06, s0 + .2, s0 + .5) + 1e-3, 'r': (0, -np.degrees(a0), 80)})
    add = f.phase('impact', 1.1); add(puff(.62, BLANK, .60, 3, 30, 8), True, lambda u: {'t': (0, .12, 0), 's': (.25 + 1.0 * out(u / .10)) * (1 - ease((u - .08) / .20)) + 1e-3, 'r': (0, 60 * u, 0)}); add(risse(9, 5, .95, .95), True, lambda u: {'s': V1 * (.1 + .9 * out(u / .12)), 't': (0, -.05 * ease((u - .70) / .3), 0)}); add(boden(.8, ERZ, .40), True, lambda u: {'s': pop(u, 0, .08, .30, .9) + 1e-3}); ringe(add, 2, BLANK, .7, .24, 0, .07, .30)
    kranz(add, 13, lambda k: (scholle(.17, .11, k + 5, FELS, 6 + k % 2, ERZ), .16), (.30, .62), 6, 34, 0, .0, .10, .76); kranz(add, 9, lambda k: (zacke(.20 + .10 * (k % 3), .055, k + 40), .32), (.22, .75), 9, 30, 0, .0, .10, .74); truemmer(add, 18, 1.15, 8, (.025, .065), (.25, .75), (FELS, KOHLE, FELS)); funken(add, 26, 1.3, 5, .9, .13, 1.0, 0, .55); staub(add, 7, .75, 60, .26, .35); return f


@fx
def ehsprung():
    f = FX('ehsprung', 'Grubensturz', 'Fläche', 'Sprung des Grubenwächters: Staubring beim Absprung (cast, 0,9 s), Landung mit Krater, kippenden Schollen, Erzkristallen aus den Rissen, Kohlebrocken und doppelter Druckwelle (area, 1,9 s, einmalig, Radius 1; im Spiel 3,8).'); add = f.phase('area', 1.9)
    ringe(add, 3, BLANK, .5, .20, 0, .06, .30, 1.6); add(risse(15, 12, 1.0, .98, ERZ, .045), True, lambda u: {'s': V1 * out(u / .13), 't': (0, -.05 * ease((u - .78) / .22), 0)}); add(boden(.95, ERZ, .42, .018, seed=4), True, lambda u: {'s': pop(u, 0, .08, .42, 1.0) + 1e-3}); add(puff(.8, BLANK, .28, 9, 34, 9), True, lambda u: {'t': (0, .10, 0), 's': V1 * [1, .55, 1] * (.2 + 1.0 * out(u / .09)) * (1 - ease((u - .07) / .17)) + 1e-3})
    kranz(add, 11, lambda k: (scholle(.20, .10, k + 3, FELS, 7, ERZ), .20), (.24, .42), 3, 24, 0, .0, .08); kranz(add, 17, lambda k: (scholle(.17, .12, k + 23, FELS, 7, ERZ), .24), (.55, .72), 5, 38, 0, .01, .10); kranz(add, 18, lambda k: (zacke(.24 + .10 * (k % 3), .060, k + 60, FELS), .46), (.72, .92), 7, 30, 0, .02, .12); kranz(add, 12, lambda k: (zacke(.17 + .07 * (k % 3), .034, k + 90, spitze=ERZ), .34), (.40, .88), 11, 22, 0, .10, .14, .70)
    truemmer(add, 26, 1.05, 14, (.020, .060), (.25, .80), (FELS, KOHLE, KOHLE), None, 0, .85); funken(add, 30, 1.35, 15, 1.2, .10, 1.0, 0, .5); staub(add, 13, .95, 70, .26, .34, .30)
    add = f.phase('cast', .9); staub(add, 11, .85, 90, .26, .30, .32); ringe(add, 1, STAUB, .6, .26, 0, 0, .6); truemmer(add, 9, .8, 17, (.02, .045), (.15, .4), FELS); return f


@fx
def ehwirbel():
    f = FX('ehwirbel', 'Hackenwirbel', 'Fläche', 'Wirbel: drei kreisende Hackenklingen mit Sog aus Kohlenstaub und Funken (area, 1,1 s, als Schleife spielbar, Radius 1; im Spiel 5,2) und die Druckwelle danach (impact, 1,3 s, Radius 1; 5,2 und in Raserei 8,4).'); add = f.phase('area', 1.1, True); r = rnd(21)
    for k in range(6): add(klinge((.98, .82, .64)[k % 3], -88, 34, (.26, .22, .18)[k % 3], (BLANK, ERZ, BLANK)[k % 3], .42, .06).t(0, .30 + .10 * (k % 3) - .10 * (k > 2), 0), True, lambda u, k=k: {'r': (4 * np.sin(TAU * u + k), -720 * u + 60 * k, 5 * np.cos(TAU * u + k))})
    for k in range(3): add(klinge(.99, -60, 34, .085, BLANK, 1.0, .02, kante=True).t(0, .32, 0), True, lambda u, k=k: {'r': (0, -720 * u + 120 * k, 0)})
    for k in range(je(6, 3)): add(band(1.1, .55, .30, .98, .07, STAUB, .42, k * TAU / je(6, 3), y0=.04), True, lambda u, k=k: {'r': (0, -360 * u, 0), 's': V1 * [1, 1 + .15 * np.sin(TAU * u + k), 1]})
    for k in range(z_(26, 8)): o = (k * .618) % 1; a = k * 2.4; m = stein(.018 + .016 * (k % 3) / 2, 2, k, KOHLE if k % 3 else FELS); add(m, False, lambda u, o=o, a=a: (lambda v: {'t': (np.cos(a - TAU * u) * (.45 + .5 * np.sin(np.pi * v)), .04 + .55 * v, np.sin(a - TAU * u) * (.45 + .5 * np.sin(np.pi * v))), 'r': (720 * u, 360 * u, 0), 's': np.sin(np.pi * v) + 1e-3})((u + o) % 1))
    for k in range(z_(24, 7)): o = (k * .382) % 1; a = k * 2.1; add(funke(.09, .010).r(0, 0, 90).r(0, -np.degrees(a), 0), True, lambda u, o=o, a=a: (lambda v: {'t': (np.cos(a) * (.55 + .5 * v), .22 + .25 * v - .25 * v * v, np.sin(a) * (.55 + .5 * v)), 's': 1.2 * np.sin(np.pi * v) + 1e-3})((2 * u + o) % 1))
    add(boden(1.0, STAUB, .5, seed=8), True, lambda u: {'r': (0, -360 * u, 0)})
    add = f.phase('impact', 1.3); ringe(add, 3, BLANK, .5, .15, 0, .07, .40, 2.2); ringe(add, 1, ERZ, .8, .14, .05, 0, .42, 2.6); kranz(add, 26, lambda k: (scholle(.095, .07, k + 130, FELS, 6), .13), (.35, .97), 23, 36, 0, .0, .24, .66); kranz(add, 20, lambda k: (zacke(.13 + .06 * (k % 3), .028, k + 160, FELS), .26), (.45, .97), 25, 26, 0, .0, .24, .62); truemmer(add, 20, .55, 27, (.012, .032), (.12, .32), (FELS, KOHLE), None, 0, .9, ab=.45); funken(add, 22, 1.2, 28, .5, .08, .8, 0, .5); staub(add, 14, 1.0, 110, .20, .22, .30); return f


@fx
def ehtotenruf():
    f = FX('ehtotenruf', 'Totenruf der Schicht', 'Ruf', 'Totenruf: Bannkreis mit Raute, Schlägel und Eisen, Geisterschädel steigen in Spiralen aus dem Licht (area, 2,2 s, einmalig, Radius 1; im Spiel etwa 4 um den Boss) und je Kumpel eine Grabstelle: Boden bricht auf, Knochenhände greifen heraus (impact, 1,8 s, Radius 1; im Spiel 0,9 bis 1,1 am Ort von „rise“).'); add = f.phase('area', 2.2); r = rnd(31); auf = lambda u, a=0.0: ease((u - a) / .20) * (1 - ease((u - .80) / .20))
    add(welle(1.0, .07, SEELE, 1.0), True, lambda u: {'s': V1 * (.3 + .7 * out(u / .2)) * auf(u) + 1e-3}); add(welle(.80, .045, SEELE, .9), True, lambda u: {'s': V1 * auf(u, .05) + 1e-3, 'r': (0, -60 * u, 0)}); add(zahnkranz(.97, 40, .09, .010, SEELE), True, lambda u: {'s': V1 * auf(u, .06) + 1e-3, 'r': (0, 90 * u, 0)}); add(zeichen(.70, SEELE), True, lambda u: {'s': V1 * auf(u, .10) * (1 + .03 * np.sin(u * 40)) + 1e-3, 'r': (0, -35 * (1 - out(u / .5)), 0)}); add(boden(1.0, SEELE, .45), True, lambda u: {'s': auf(u) * (1 + .03 * np.sin(u * 30)) + 1e-3})
    for k in range(je(5, 3)): an = k * TAU / je(5, 3); geist(add, lambda u, an=an, k=k: (lambda v: {'t': (np.cos(an + 4.4 * v) * (.72 - .34 * v), -.12 + 1.35 * out(v) + .04 * np.sin(v * 14), np.sin(an + 4.4 * v) * (.72 - .34 * v)), 'r': (-18, -np.degrees(an + 4.4 * v) + 180, 10 * np.sin(v * 12)), 's': pop(v, 0, .18, .72, 1.0) * (1 + .08 * np.sin(v * 20)) + 1e-3})(np.clip((u - .14 - .05 * k) / .70, 0, 1)), .15, SEELE, .5, k + 1)
    for k in range(je(6, 3)): add(band(1.2, 1.25, .92, .38, .05, SEELE, .24, k * TAU / je(6, 3)), True, lambda u, k=k: {'r': (0, -300 * u, 0), 's': np.array([1, max(.01, auf(u, .10)), 1]) * auf(u, .08) + 1e-3})
    for k in range(z_(18, 7)): an = k * TAU / z_(18, 7); add(zunge(.30 + .16 * (k % 3), .055, SEELE, .6, k + 7, 14, 5), True, lambda u, an=an, k=k: {'t': (np.cos(an) * .97, 0, np.sin(an) * .97), 's': np.array([1, 1 + .25 * np.sin(u * 45 + k * 2), 1]) * auf(u, .04 + .01 * (k % 6)) + 1e-3, 'r': (0, 140 * u, 0)})
    for k in range(z_(30, 8)): o = r.uniform(0, .6); an = r.uniform(0, TAU); q = r.uniform(.15, .95); add(funke(.07, .009, SEELE), True, lambda u, o=o, an=an, q=q: (lambda v: {'t': (np.cos(an + v) * q, 1.3 * v, np.sin(an + v) * q), 's': np.sin(np.pi * v) * 1.2 + 1e-3})(np.clip((u - o) / .4, 0, 1)))
    add = f.phase('impact', 1.8); add(risse(9, 33, 1.0, .9, SEELE, .06), True, lambda u: {'s': V1 * out(u / .16), 't': (0, -.05 * ease((u - .76) / .24), 0)}); add(boden(.85, SEELE, .55, seed=6), True, lambda u: {'s': pop(u, 0, .14, .60, 1.0) * (1 + .05 * np.sin(u * 40)) + 1e-3})
    kranz(add, 14, lambda k: (scholle(.17, .11, k + 200, ('#3a3038', '#7a6a62'), 6, SEELE), .20), (.42, .70), 33, 40, 0, .04, .10, .78); kranz(add, 9, lambda k: (stein(.085, 2, k + 230, ('#3a3038', '#7a6a62')), .10), (.55, .85), 35, 0, 0, .06, .1, .78)
    for k, (x, z, s, gr, t0) in enumerate(((0, 0, .85, .0, .10), (.30, .18, .62, .35, .20), (-.28, .10, .66, .2, .16), (.05, -.32, .58, .5, .26))[:je(4, 2)]): add(hand(k + 1, gr).s(s, s, s).r(0, k * 95, 0), False, lambda u, x=x, z=z, s=s, t0=t0, k=k: {'t': (x, -1.15 * s + 1.22 * s * out((u - t0) / .22) + .05 * np.sin(u * 22 + k) * (u > t0) - 1.3 * s * ease((u - .76) / .22), z), 'r': (12 * np.sin(u * 13 + k * 2), 40 * np.sin(u * 7 + k), 10 * np.sin(u * 17 + k))})
    truemmer(add, 16, .85, 37, (.02, .055), (.25, .7), (('#3a3038', '#7a6a62'), KOHLE), None, .08, .85); staub(add, 8, .65, 130, .26, .45, .30, STAUB, .05); funken(add, 16, 1.0, 38, 1.6, .10, .3, .1, .8, SEELE); return f


@fx
def ehsteinschlag():
    f = FX('ehsteinschlag', 'Steinschlag', 'Fläche', 'Steinschlag: Warnkreis mit rieselndem Staub und wachsendem Schatten der Glut (area, 1,5 s, Radius 1; im Spiel 2,1), stürzender Firstbrocken mit Beisteinen und Staubfahne (flight, Schleife, fällt nach −Z, also dir nach unten; Durchmesser 1) und der Einschlag (impact, 1,6 s, Radius 1).'); add = f.phase('area', 1.5, True); r = rnd(41)
    add(welle(1.0, .065, ROT, 1.0), True, lambda u: {'s': V1 * (1 + .012 * np.sin(u * TAU * 4))}); add(welle(1.0, .13, ROT, .8), True, lambda u: {'s': V1 * (1 - .93 * u)}); add(boden(1.0, ROT, .40), True, lambda u: {'s': .25 + .75 * u}); add(zahnkranz(.93, 24, .09, .016, ROT), True, lambda u: {'r': (0, 60 * u, 0)}); add(zeichen(.42, ROT, .7), True, lambda u: {'s': V1 * (.75 + .25 * u) * (1 + .04 * np.sin(u * TAU * 5))})
    for k in range(z_(30, 9)): an = r.uniform(0, TAU); q = .95 * np.sqrt(r.uniform(0, 1)); o = r.uniform(0, 1); w = r.uniform(300, 700); add(stein(r.uniform(.010, .026), 2, k + 3, FELS), False, lambda u, an=an, q=q, o=o, w=w: (lambda v: {'t': (np.cos(an) * q, 2.2 * (1 - v ** 2), np.sin(an) * q), 'r': (w * v, w * v * .5, 0), 's': min(1, v * 8, (1 - v) * 14) + 1e-3})((2 * u + o) % 1))
    for k in range(je(5, 2)): o = k / 5; an = k * 2.5; add(zunge(1.5, .06, STAUB, .35, k + 300, 16, 5).r(180, 0, 0).t(0, 1.5, 0), True, lambda u, an=an, o=o: (lambda v: {'t': (np.cos(an) * .5, .7 * (1 - v), np.sin(an) * .5), 's': V1 * [1, 1, 1] * np.sin(np.pi * v) + 1e-3})((2 * u + o) % 1))
    add = f.phase('flight', .6, True); add(stein(.50, 4, 77, FELS, ERZ, .55, (1, .92, 1.08)), False, lambda u: {'r': (360 * u, 0, 0)})
    for k in range(je(9, 4)): a = k * 2.4; add(stein(.07 + .05 * (k % 3) / 2, 2, k + 80, FELS if k % 2 else KOHLE), False, lambda u, a=a, k=k: {'t': (np.cos(a + TAU * u) * .62, np.sin(a + TAU * u) * .62, .25 + .10 * k + .08 * np.sin(TAU * u + k)), 'r': (360 * u, 360 * u, 0)})
    for k in range(je(7, 3)): add(zunge(2.3 - .22 * (k % 3), .34, STAUB, .34, k + 310, 18, 5).r(90, 0, 0).t(.24 * np.cos(k * .9), .24 * np.sin(k * .9), .1), True, lambda u, k=k: {'r': (0, 0, 360 * u * (1 if k % 2 else -1)), 's': np.array([1, 1, 1 + .12 * np.sin(2 * TAU * u + k)])})
    for k in range(je(4, 2)): add(zunge(1.7, .05, BLANK, .5, k + 320, 12, 3, 2, .02).r(90, 0, 0).t(.48 * np.cos(k * 1.57), .48 * np.sin(k * 1.57), -.1), True, lambda u, k=k: {'r': (0, 0, 180 * u * 2), 's': np.array([1, 1, .8 + .3 * np.sin(2 * TAU * u + k)])})
    add = f.phase('impact', 1.6); teile = je(9, 5)   # der Brocken zerspringt
    for k in range(teile): an = k / teile * TAU + .3; g = .13 + .045 * (k % 3); m = scholle(g * 1.25, g * 1.7, k + 400, FELS, 7) if k % 2 else stein(g, 3, k + 400, FELS, None, 0, (1, .8, .9)); add(m, False, lambda u, an=an, g=g, k=k: {'t': (np.cos(an) * (.10 + .60 * out(u / .30)), max(g * .45, .30 + (1.1 + .3 * (k % 2)) * u * 2.4 * (1 - u * 3.0)) - 1.4 * g * ease((u - .76) / .24), np.sin(an) * (.10 + .60 * out(u / .30))), 'r': (240 * out(u / .34) * (1 if k % 2 else -1), 90 * out(u / .34), 60 * k)})
    ringe(add, 2, BLANK, .5, .20, 0, .06, .28, 1.6); add(risse(11, 43, .85, .95, ERZ, .045), True, lambda u: {'s': V1 * out(u / .10), 't': (0, -.05 * ease((u - .74) / .26), 0)}); add(puff(.75, BLANK, .28, 44, 30, 8), True, lambda u: {'t': (0, .15, 0), 's': (.2 + 1.0 * out(u / .08)) * (1 - ease((u - .06) / .16)) + 1e-3}); kranz(add, 14, lambda k: (scholle(.16, .11, k + 420, FELS, 7), .18), (.55, .85), 45, 36, 0, .0, .08); truemmer(add, 22, 1.15, 46, (.02, .06), (.3, .9), (FELS, FELS, KOHLE)); funken(add, 18, 1.2, 47, 1.0, .10, 1.0, 0, .5); staub(add, 12, .90, 150, .30, .45, .32); return f


@fx
def ehraserei():
    f = FX('ehraserei', 'Raserei des Grubenwächters', 'Phasenwechsel', 'Raserei: Funken und Kohlenstaub strömen in die Kiepe (cast, 1,4 s, um den Körper, Höhe 1 = Körpergröße), dann Ausbruch mit Feuerring, Kohlehagel und Glutrissen (area, 1,9 s, einmalig, Radius 1; im Spiel etwa 6).'); add = f.phase('cast', 1.4); r = rnd(51)
    for k in range(z_(46, 13)): d = r.normal(size=3); d[1] = abs(d[1]) * .6; d /= np.linalg.norm(d); s0 = r.uniform(0, .6); R = r.uniform(.8, 1.3); m = funke(.09, .011) if k % 3 else stein(.022, 2, k, KOHLE, LAVA, .9); add(m, k % 3 != 0, lambda u, d=d, s0=s0, R=R: (lambda v: {'t': d * R * (1 - ease(v)) + np.array([.12 * np.sin(5 * v), .68, .12 * np.cos(5 * v)]) * [1 - v, 1, 1 - v], 'r': (400 * v, 300 * v, 0), 's': 1.2 * pop(v, 0, .15, .8, 1.0) + 1e-3})(np.clip((u - s0) / .38, 0, 1)))
    for k in range(je(5, 3)): add(band(1.3, .85, .85, .16, .06, FIRE, .5, k * TAU / je(5, 3)), True, lambda u, k=k: {'r': (0, -480 * u, 0), 's': np.array([1, ease(u / .7) + .01, 1]) * (1 - ease((u - .88) / .12)) + 1e-3})
    add(puff(.34, FIRE, .7, 52, 30, 8).t(0, .68, 0), True, lambda u: {'s': V1 * 1.0 * ease(u) * (1 + .06 * np.sin(u * 60)), 't': (0, .68 * (1 - ease(u) * (1 + .06 * np.sin(u * 60))), 0)}); add(risse(11, 53, 1.0, .8, LAVA, .035), True, lambda u: {'s': V1 * (.05 + .95 * out(u / .8))})
    add = f.phase('area', 1.9); ringe(add, 3, FIRE, .95, .26, 0, .08, .42, 2.0); add(risse(15, 54, 1.0, .98, LAVA, .04), True, lambda u: {'s': V1 * out(u / .14), 't': (0, -.05 * ease((u - .78) / .22), 0)}); add(boden(1.0, LAVA, .5, seed=9), True, lambda u: {'s': pop(u, 0, .10, .40, 1.0) + 1e-3}); add(puff(.55, FIRE, .7, 55, 36, 9), True, lambda u: {'t': (0, .30, 0), 's': (.3 + 1.0 * out(u / .10)) * (1 - ease((u - .10) / .22)) + 1e-3})
    for k in range(z_(28, 12)): an = k / z_(28, 12) * TAU; L = .30 + .18 * ((k * 7) % 5) / 4; add(zunge(L, .075, FIRE, .6, k + 500, 16, 5), True, lambda u, an=an, k=k: {'t': (np.cos(an) * (.12 + .82 * out(u / .42)), 0, np.sin(an) * (.12 + .82 * out(u / .42))), 's': np.array([1, 1 + .25 * np.sin(u * 45 + k), 1]) * pop(u, .008 * (k % 6), .14, .42, .92) + 1e-3, 'r': (0, 160 * u, 0)})
    for k in range(je(7, 3)): add(zunge(1.25 - .10 * k, .16, FIRE, .45, k + 540, 20, 5).t(.05 * np.cos(k), 0, .05 * np.sin(k)), True, lambda u, k=k: {'s': np.array([1 + .5 * u, pop(u, .01 * k, .12, .30, .75) + .001, 1 + .5 * u]), 'r': (0, 150 * u + 50 * k, 0)})
    truemmer(add, 30, 1.0, 56, (.022, .058), (.35, 1.1), KOHLE, LAVA, 0, .9, 2, y=.35); funken(add, 38, 1.6, 57, 1.5, .11, .8, 0, .7); staub(add, 9, .95, 170, .17, .8, .30, RUSS, .10); return f


@fx
def ehschrei():
    f = FX('ehschrei', 'Grubenschrei', 'Schrei', 'Schrei: Schallringe mit Zackenrand und ein Geisterschädel brechen aus dem Kiefer nach −Z (cast, 1,3 s; im Spiel Maßstab 1,3 am Mund) und Staub rieselt rundum von der Firste (area, 1,6 s, einmalig, Radius 1).'); add = f.phase('cast', 1.3); r = rnd(61)
    for k in range(je(7, 4)): add(welle(1.0, .34, FIRE if k % 2 else GOLD, .85, 84, 7, 0, .025).r(90, 0, 0), True, lambda u, k=k: (lambda v: {'t': (0, 0, -3.0 * out(v)), 's': V1 * (.10 + 1.0 * out(v)) * (v > 0) * (1 - ease((v - .5) / .5)) + 1e-3, 'r': (0, 0, 50 * v * (1 if k % 2 else -1))})(np.clip((u - .085 * k) / .5, 0, 1)))
    geist(add, lambda u: {'t': (0, 0, -2.6 * ease(u / .8)), 's': V1 * (.3 + 1.1 * out(u / .5)) * pop(u, 0, .10, .5, .95) + 1e-3, 'r': (6 * np.sin(u * 40), 0, 8 * np.sin(u * 31))}, .25, ROT, .5, 3, 4)
    for k in range(z_(34, 9)): an = r.uniform(0, TAU); s0 = r.uniform(0, .6); w = r.uniform(.2, .9); add(funke(.18, .018).r(-90, 0, 0), True, lambda u, an=an, s0=s0, w=w: (lambda v: {'t': (np.cos(an) * w * v, np.sin(an) * w * v, -2.8 * v), 's': pop(v, 0, .1, .4, 1.0) + 1e-3})(np.clip((u - s0) / .4, 0, 1)))
    add = f.phase('area', 1.6)
    for k in range(z_(36, 10)): an = r.uniform(0, TAU); q = r.uniform(.2, 1.0); s0 = r.uniform(0, .5); w = r.uniform(300, 700); m = stein(r.uniform(.012, .030), 2, k + 600, FELS); add(m, False, lambda u, an=an, q=q, s0=s0, w=w: (lambda v: {'t': (np.cos(an) * q, max(.02, 1.4 * (1 - (v * 1.35) ** 2)), np.sin(an) * q), 'r': (w * v, w * v * .6, 0), 's': pop(v, 0, .06, .85, 1.0) + 1e-3})(np.clip((u - s0) / .5, 0, 1)))
    ringe(add, 3, STAUB, .8, .22, 0, .12, .5, 1.6); staub(add, 12, .9, 190, .24, .3, .28, STAUB, 0); staub(add, 7, .6, 200, .22, -.8, .26, STAUB, .1, False, 1.2); return f


@fx
def ehbann():
    f = FX('ehbann', 'Gefahrenkreis', 'Warnung', 'Allgemeiner Warnkreis der Grube (area, 1 s, Schleife, Radius 1, mit der Ansagezeit als life): Doppelring, wandernde Rauten und Zähne, zusammenlaufender Ring. Ersetzt den schlichten Ring des Ereignisses „ring“.'); add = f.phase('area', 1.0, True)
    add(welle(1.0, .055, ROT, 1.0), True); add(welle(.90, .020, ROT, .9), True, lambda u: {'s': V1 * (1 + .010 * np.sin(TAU * u))}); add(zahnkranz(.985, 36, .055, .010, ROT, .9), True, lambda u: {'r': (0, 40 * u, 0)}); add(boden(1.0, ROT, .30), True, lambda u: {'s': 1 + .02 * np.sin(2 * TAU * u)}); [add(welle(1.0, .10, ROT, .75), True, lambda u, k=k: (lambda v: {'s': V1 * (1 - .95 * v) * (1 if v < .97 else .001), 't': (0, .004, 0)})((u + k * .5) % 1)) for k in range(2)]
    for k in range(4):
        e = [(0, -.10), (.055, 0), (0, .10), (-.055, 0)]; m = total([linie(e[i], e[(i + 1) % 4], .010, ROT, 1.0, .035, 3) for i in range(4)] + [linie((0, -.05), (0, .05), .016, ROT, .9, .035, 3)]).t(0, 0, .74).r(0, 90 * k, 0); add(m, True, lambda u: {'r': (0, -90 * u, 0), 's': V1 * (1 + .03 * np.sin(2 * TAU * u))})
    for k in range(z_(14, 6)): an = k / z_(14, 6) * TAU; add(zunge(.13, .028, ROT, .7, k + 30, 10, 3, 2), True, lambda u, an=an, k=k: {'t': (np.cos(an) * .975, 0, np.sin(an) * .975), 's': np.array([1, 1 + .35 * np.sin(2 * TAU * u + k * 2), 1])})
    return f


# ================================================================ Übrige Gegner
@fx
def ehgruftschlag():
    f = FX('ehgruftschlag', 'Gruftschlag', 'Nahkampf', 'Schwerthieb des Gruftritters (CryptKnight): kalte Doppelsichel (area, 0,45 s, Radius 1, vorn −Z; im Spiel 1,8) und Treffer mit Eisensplittern (impact, 0,6 s).'); add = f.phase('area', .45); r = rnd(71)
    for k in range(2): add(klinge(.97 - .10 * k, -78, 58, .42 - .08 * k, BLANK if k == 0 else SEELE, .85, .07).r(0, 0, 24).t(0, .30, 0), True, lambda u, k=k: {'r': (0, -70 + 110 * out((u - .04 * k) / .55), 0), 's': V1 * pop(u, .03 * k, .12 + .03 * k, .45, .95) + 1e-3})
    add(klinge(.98, -72, 58, .15, BLANK, 1.0, .02, kante=True).r(0, 0, 24).t(0, .30, 0), True, lambda u: {'r': (0, -70 + 110 * out(u / .55), 0), 's': V1 * pop(u, 0, .1, .4, .75) + 1e-3}); funken(add, 14, .9, 72, .5, .08, .8, .1, .7, y=.3)
    add = f.phase('impact', .6); add(puff(.55, BLANK, .6, 73), True, lambda u: {'s': (.25 + 1.0 * out(u / .2)) * (1 - ease((u - .18) / .4)) + 1e-3, 'r': (0, 0, 70 * u)}); [add(klinge(.5, -50, 50, .16, BLANK, .9, .02, 24, 5).r(90, 0, a), True, lambda u, a=a: {'s': V1 * pop(u, 0, .12, .3, .8) * (1 + .4 * u) + 1e-3}) for a in (35, -40)]; truemmer(add, 9, .8, 74, (.018, .04), (.1, .4), ('#4a5468', '#c0ccdc'), y=.1, boden_=-.4); funken(add, 20, 1.0, 75, .6, .11); return f


@fx
def ehirrlicht():
    f = FX('ehirrlicht', 'Irrlicht', 'Geschoss', 'Irrlicht des Laternengeists (Geschoss „irrlicht“): Seelen sammeln sich in der Laterne (cast, 0,75 s), kleiner Geisterschädel mit Flammenschleppe und kreisenden Funken (flight, Schleife, nach −Z, Halbmesser 0,3) und Zerplatzen (impact, 0,8 s).'); r = rnd(81); add = f.phase('cast', .75)
    for k in range(z_(20, 7)): d = r.normal(size=3); d /= np.linalg.norm(d); s0 = r.uniform(0, .45); add(funke(.09, .012, SEELE), True, lambda u, d=d, s0=s0: (lambda v: {'t': d * .7 * (1 - ease(v)) + np.cross(d, [0, 1, 0]) * .5 * np.sin(np.pi * v), 's': pop(v, 0, .2, .8, 1.0) + 1e-3})(np.clip((u - s0) / .5, 0, 1)))
    add(puff(.30, SEELE, .8, 82), True, lambda u: {'s': .1 + .95 * ease(u) + .05 * np.sin(u * 40), 'r': (0, 0, 240 * u)}); [add(band(1.0, .5, .45, .08, .035, SEELE, .6, k * 2.09, y0=-.25, n=40), True, lambda u: {'r': (0, -500 * u, 0), 's': V1 * ease(u / .4) * (1 - ease((u - .85) / .15)) + 1e-3}) for k in range(3)]
    add = f.phase('flight', .6, True); geist(add, lambda u: {'t': (0, .02 * np.sin(TAU * u), 0), 'r': (4 * np.sin(TAU * u), 0, 10 * np.sin(TAU * u))}, .19, SEELE, .5, 5, 4); add(puff(.36, SEELE, .22, 83), True, lambda u: {'s': 1 + .08 * np.sin(2 * TAU * u), 'r': (0, 0, 360 * u)})
    for k in range(je(7, 3)): add(zunge(1.0 - .10 * (k % 3), .12, SEELE, .5, k + 830, 16, 5).r(90, 0, 0).t(.06 * np.cos(k * .9), .06 * np.sin(k * .9), .02), True, lambda u, k=k: {'r': (0, 0, 360 * u * (1 if k % 2 else -1)), 's': np.array([1, 1, 1 + .15 * np.sin(2 * TAU * u + k)])})
    for k in range(3): add(puff(.055, SEELE, .95, k + 84, 14, 5), True, lambda u, k=k: {'t': (np.cos(TAU * u + k * 2.09) * .27, np.sin(TAU * u + k * 2.09) * .27, .08 * np.sin(2 * TAU * u + k))})
    for k in range(z_(12, 5)): o = k / z_(12, 5); a = k * 2.4; add(funke(.08, .010, SEELE).r(90, 0, 0), True, lambda u, o=o, a=a: (lambda v: {'t': (.12 * np.cos(a) * (1 + v), .12 * np.sin(a) * (1 + v), 1.15 * v), 's': 1.2 * (1 - v) * min(1, v * 9) + 1e-3})((u + o) % 1))
    add = f.phase('impact', .8); add(puff(.8, SEELE, .65, 86, 32, 8), True, lambda u: {'s': (.2 + 1.0 * out(u / .18)) * (1 - ease((u - .14) / .36)) + 1e-3, 'r': (0, 70 * u, 0)}); ringe(add, 2, SEELE, .8, .24, 0, .08, .5)
    for k in range(je(10, 5)): add(zunge(.7, .13, SEELE, .55, k + 850, 14, 5).r(r.uniform(15, 130), k * 36 * je(1, 2), 0), True, lambda u, k=k: {'s': pop(u, .01 * (k % 3), .16, .26, .75) + 1e-3})
    for k in range(je(3, 2)): an = k * 2.09; geist(add, lambda u, an=an: {'t': (np.cos(an + 2 * u) * .5 * out(u), .1 + .8 * u, np.sin(an + 2 * u) * .5 * out(u)), 'r': (-60, -np.degrees(an), 0), 's': pop(u, .05, .2, .5, 1.0) + 1e-3}, .13, SEELE, .5, k + 9)
    funken(add, 20, 1.1, 87, 1.0, .11, .5, 0, 1, SEELE); return f


@fx
def ehstich():
    f = FX('ehstich', 'Amethyststich', 'Nahkampf', 'Stich des Amethystskorpions: Kristalldorn schießt vor (cast, 0,45 s, nach −Z, 1 m lang) und der Treffer: Amethystzacken brechen auf, Gifttropfen (impact, 0,8 s, Radius 1; im Spiel 0,8).'); r = rnd(91); add = f.phase('cast', .45)
    add(zacke(1.0, .075, 92, spitze=AMET, n=6).r(-90, 0, 0), False, lambda u: {'t': (0, 0, .8 * (1 - out((u - .1) / .35))), 's': V1 * pop(u, .02, .2, .6, .95) + 1e-3, 'r': (0, 0, 260 * out(u))})
    for k in range(je(4, 2)): add(zunge(1.1, .13, AMET, .55, k + 93, 16, 5).r(-90, 0, 0), True, lambda u, k=k: {'t': (0, 0, .5 * (1 - out(u / .5))), 's': np.array([1, 1, pop(u, .05, .4, .5, 1.0) + .001]), 'r': (0, 0, 90 * k + 200 * u)})
    [add(klinge(.6, -80, 80, .12, AMET, .7, .02, 30, 5).r(90, 0, 0).t(0, 0, -.3 - .25 * k), True, lambda u, k=k: {'r': (0, 0, 500 * u + 120 * k), 's': V1 * [.4, .4, 1] * pop(u, .1 * k, .3 + .1 * k, .5, 1.0) + 1e-3}) for k in range(3)]
    add = f.phase('impact', .8); add(puff(.6, AMET, .6, 95), True, lambda u: {'s': (.25 + 1.0 * out(u / .16)) * (1 - ease((u - .14) / .34)) + 1e-3}); n = je(11, 6)
    for k in range(n): h = .34 + .22 * (k % 3); add(zacke(h, .055 + .015 * (k % 2), k + 96, spitze=AMET).r(28 + 40 * (k % 3) / 2, k * 360 / n, 0), False, lambda u, k=k: {'s': V1 * pop(u, .02 * (k % 4), .14 + .02 * (k % 4), .55, .92) + 1e-3, 't': (0, 0, 0)})
    truemmer(add, 14, .9, 97, (.016, .036), (.2, .6), ('#4a1c8a', '#d8a8ff')); ringe(add, 1, AMET, .8, .22, 0, 0, .5); funken(add, 18, 1.0, 98, 1.0, .10, 1, 0, 1, AMET)
    for k in range(z_(8, 3)): an = r.uniform(0, TAU); q = r.uniform(.3, .8); add(puff(.05, AMET, .9, k + 99, 12, 4), True, lambda u, an=an, q=q: {'t': (np.cos(an) * q * u, max(.02, 1.6 * u * (.7 - u)), np.sin(an) * q * u), 's': 1 - ease((u - .6) / .4) + 1e-3})
    return f


@fx
def ehbiss():
    f = FX('ehbiss', 'Schallbiss', 'Nahkampf', 'Biss der Höhlenfledermaus: Schallringe aus dem Maul (cast, 0,4 s, nach −Z, 1 m) und zuschnappende Fangzähne mit Flughautfetzen (impact, 0,5 s, Durchmesser 1).'); add = f.phase('cast', .4)
    for k in range(je(5, 3)): add(welle(1.0, .30, AMET, .9, 48, 6, 0, .04).r(90, 0, 0), True, lambda u, k=k: (lambda v: {'t': (0, 0, -1.0 * v), 's': V1 * (.06 + .34 * v) * (v > 0) * (1 - ease((v - .6) / .4)) + 1e-3})(np.clip((u - .1 * k) / .6, 0, 1)))
    add = f.phase('impact', .5)
    for s in (1, -1):
        m = total([zacke(.30 if abs(i) == 1 else .16, .042 if abs(i) == 1 else .028, i + 7, BEIN, n=je(8, 5)).r(180 if s > 0 else 0, 0, 0).t(i * .10, 0, .05 * abs(i) - .02) for i in (-2, -1, 0, 1, 2)]); add(m, False, lambda u, s=s: {'t': (0, s * (.36 - .32 * out(u / .22) + .30 * ease((u - .6) / .4)), 0), 's': V1 * pop(u, 0, .08, .65, 1.0) + 1e-3}); add(klinge(.36, -80, 80, .12, AMET, .8, .02, 30, 5).r(s * 70, 0, 0), True, lambda u, s=s: {'t': (0, s * (.25 - .24 * out(u / .22)), .1), 's': V1 * pop(u, .05, .2, .35, .8) + 1e-3})
    add(puff(.40, AMET, .5, 104), True, lambda u: {'s': (.2 + out((u - .15) / .2)) * (u > .12) * (1 - ease((u - .35) / .4)) + 1e-3}); funken(add, 14, .75, 105, .4, .08, .6, .15, .85, AMET); return f


@fx
def ehschnapp():
    f = FX('ehschnapp', 'Truhenschnapper', 'Nahkampf', 'Biss des Truhenschnappers: Truhenzähne schnappen zu, Goldmünzen und Holzsplitter spritzen (impact, 0,9 s, Durchmesser etwa 1,2); Goldglanz beim Lauern (cast, 0,6 s).'); add = f.phase('impact', .9); r = rnd(111)
    for s in (1, -1):
        n = 7; m = total([zacke(.24 - .06 * abs(i - 3) / 3, .050, i + 20 + s, BEIN, n=je(7, 4)).r(180 if s > 0 else 0, 0, 0).t((i - 3) * .13, 0, .30 * ((i - 3) / 3) ** 2 - .15) for i in range(n)]); add(m, False, lambda u, s=s: {'t': (0, .15 + s * (.42 - .36 * out(u / .14) + .06 * np.sin(np.clip(u / .4, 0, 1) * 25) * (1 - u) + .35 * ease((u - .5) / .3)), 0), 's': V1 * pop(u, 0, .06, .5, .82) + 1e-3})
    def muenze(g, seed):
        n = je(16, 8); a = np.linspace(0, TAU, n, endpoint=False); o = np.stack([np.cos(a), 0 * a, np.sin(a)], 1) * g; L = [o * .80 + [0, g * .10, 0], o + [0, g * .13, 0], o - [0, g * .13, 0], o * .80 - [0, g * .10, 0]] if pc() else [o + [0, g * .12, 0], o - [0, g * .12, 0]]; V = np.vstack(L + [[[0, g * .10, 0]], [[0, -g * .10, 0]]]); F = []
        for l in range(len(L) - 1): F += [(l * n + i, l * n + (i + 1) % n, (l + 1) * n + i) for i in range(n)] + [(l * n + (i + 1) % n, (l + 1) * n + (i + 1) % n, (l + 1) * n + i) for i in range(n)]
        e = len(L) * n; F += [(e, i, (i + 1) % n) for i in range(n)] + [(e + 1, e - n + i, e - n + (i + 1) % n) for i in range(n)]; return flach(V, F, hexc('#ffc23a'))
    def splitter(g, seed): return zacke(g * 3.2, g * .45, seed, HOLZ, n=5).t(0, -g * 1.6, 0)
    truemmer(add, 16, .95, 112, (.040, .058), (.35, .95), form=muenze, y=.15); truemmer(add, 12, .9, 113, (.03, .05), (.3, .8), form=splitter, y=.15); add(puff(.55, GOLD, .55, 114), True, lambda u: {'t': (0, .15, 0), 's': (.2 + 1.0 * out(u / .14)) * (1 - ease((u - .12) / .3)) + 1e-3}); funken(add, 20, 1.0, 115, 1.0, .10, 1, 0, .8); staub(add, 6, .6, 210, .20, .25)
    add = f.phase('cast', .6); add(puff(.45, GOLD, .45, 116), True, lambda u: {'s': pop(u, 0, .4, .6, 1.0) + 1e-3, 'r': (0, 0, 90 * u)}); [add(zunge(.55, .05, GOLD, .7, k + 117, 12, 3, 2, .02).r(0, 0, k * 360 / je(10, 6)), True, lambda u, k=k: {'r': (0, 0, 60 * u), 's': V1 * pop(u, .02 * k, .3 + .02 * k, .5, 1.0) + 1e-3}) for k in range(je(10, 6))]; return f


# ================================================================ Gefahren der Grube
@fx
def ehdampf():
    f = FX('ehdampf', 'Dampfstoß', 'Kegel', 'Heißer Dampf aus dem geborstenen Rohr: Zischen und Tropfen als Vorwarnung (cast, 0,9 s, Schleife) und der Strahl nach −Z (area, 0,9 s, Schleife, 1 m lang, am Ende 0,28 m Halbmesser; im Spiel scale = [Länge, Länge, Länge]).'); r = rnd(121); add = f.phase('cast', .9, True)
    for k in range(z_(12, 5)): o = k / z_(12, 5); a = k * 2.4; add(puff(.05, DAMPF, .4, k, 14, 5), True, lambda u, o=o, a=a: (lambda v: {'t': (.10 * v * np.cos(a), .10 * v * np.sin(a) + .12 * v, -.28 * v), 's': (.4 + 1.6 * v) * np.sin(np.pi * v) + 1e-3, 'r': (0, 0, 200 * v)})((u + o) % 1))
    for k in range(z_(8, 3)): o = k / z_(8, 3); add(funke(.05, .006, BLANK).r(180, 0, 0), True, lambda u, o=o, k=k: (lambda v: {'t': (.03 * np.sin(k), -.45 * v * v, -.03 - .04 * v), 's': min(1, v * 9, (1 - v) * 9) + 1e-3})((u + o) % 1))
    add = f.phase('area', .9, True)
    for k in range(je(7, 4)): add(zunge(1.0, .12, DAMPF, .22, k + 130, 26, 7, 3, .06).r(-90, 0, 0), True, lambda u, k=k: {'r': (0, 0, 360 * u * (1 if k % 2 else -1) + 51 * k), 's': np.array([1 + .15 * np.sin(TAU * (2 * u + k / 7)), 1 + .15 * np.cos(TAU * (2 * u + k / 7)), 1])})
    for k in range(z_(34, 11)): o = (k * .618) % 1; an = k * 2.399; sp = .24 * np.sqrt((k % 11 + .5) / 11); add(puff(.13, DAMPF, .26, k + 3, 16, 5), True, lambda u, o=o, an=an, sp=sp: (lambda v: {'t': (np.cos(an) * sp * v, np.sin(an) * sp * v + .06 * v * v, -v * .97), 's': (.15 + 1.0 * v) * min(1, v * 8) * min(1, (1 - v) * 4) + 1e-3, 'r': (0, 0, 300 * v + an * 50)})((u + o) % 1))
    for k in range(z_(24, 7)): o = (k * .382) % 1; an = k * 2.1; add(funke(.07, .004, BLANK).r(-90, 0, 0), True, lambda u, o=o, an=an: (lambda v: {'t': (np.cos(an) * .20 * v, np.sin(an) * .20 * v, -v * 1.0), 's': min(1, v * 9) * (1 - v ** 3) + 1e-3})((2 * u + o) % 1))
    return f


@fx
def ehbruch():
    f = FX('ehbruch', 'Bohlenbruch', 'Fläche', 'Einstürzender Bohlenboden und zerschellende Lore: Bohlen knicken und stürzen ab (area, 1,6 s, einmalig, Radius 1), Holz, Eisen und Kohle bersten (impact, 1,5 s, Radius 1).'); add = f.phase('area', 1.6); r = rnd(141)
    def bohle(L, b, seed): h = b * .22; x = [-L / 2, -L / 6, L / 6, L / 2]; V = np.array([[p + (r.uniform(-.05, .05) * L if i in (0, 3) else 0), y * h, z * b / 2] for i, p in enumerate(x) for y, z in ((1, -1), (1, 1), (-1, 1), (-1, -1))]); F = [q for i in range(3) for j in range(4) for q in ((i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) * 4 + j), (i * 4 + (j + 1) % 4, (i + 1) * 4 + (j + 1) % 4, (i + 1) * 4 + j))] + [(0, 1, 2), (0, 2, 3), (12, 13, 14), (12, 14, 15)]; c = hexc(HOLZ[0]) + (hexc(HOLZ[1]) - hexc(HOLZ[0])) * r.uniform(.35, .9); return flach(V, F, c)
    n = je(9, 6)
    for k in range(n):
        for s in (1, -1): z = -.85 + 1.7 * k / (n - 1); L = .92 * np.sqrt(max(.1, 1 - (z * .8) ** 2)); m = bohle(L, 1.55 / n, k); t0 = .05 + .22 * r.random(); add(m.t(s * L / 2, 0, 0) if False else m, False, lambda u, s=s, z=z, L=L, t0=t0, k=k: (lambda v: {'t': (s * L * .5 * (1 - .15 * v), .02 + .03 * np.sin(u * 90 + k) * (u < t0) - 2.4 * v * v, z), 'r': (50 * v * (1 if k % 2 else -1), 25 * v, s * (78 * out(v * 1.6))), 's': 1 - ease((v - .8) / .2) + 1e-3})(np.clip((u - t0) / .7, 0, 1)))
    def splitter(g, seed): return zacke(g * 3.4, g * .40, seed, HOLZ, n=5).t(0, -g * 1.7, 0)
    truemmer(add, 18, .9, 142, (.02, .045), (.2, .6), form=splitter, t0=.05, T=.9); staub(add, 12, .85, 230, .24, .35, .3, STAUB, .05)
    add = f.phase('impact', 1.5); truemmer(add, 16, 1.05, 143, (.03, .06), (.3, 1.0), form=splitter); [add(bohle(.55, .13, k + 20), False, lambda u, an=k * 1.05, k=k: {'t': (np.cos(an) * .8 * out(u / .4), max(.03, 3.6 * u * (.45 - u)) - .2 * ease((u - .8) / .2), np.sin(an) * .8 * out(u / .4)), 'r': (300 * out(u / .45), 60 * k, 200 * out(u / .45))}) for k in range(je(6, 4))]; truemmer(add, 22, 1.1, 144, (.03, .075), (.3, .9), KOHLE); truemmer(add, 8, .9, 145, (.025, .045), (.3, .8), ('#3a4258', '#a8b4c8')); add(puff(.7, FIRE, .5, 146), True, lambda u: {'t': (0, .2, 0), 's': (.2 + out(u / .1)) * (1 - ease((u - .08) / .2)) + 1e-3}); ringe(add, 2, STAUB, .8, .28, 0, .06, .34); funken(add, 28, 1.4, 147, 1.0, .12, 1, 0, .5); staub(add, 12, .9, 250, .28, .5, .3); return f


def bauen(ziel, nur=None):
    tab = {}
    for fn in ALL:
        if nur and fn.__name__ not in nur: continue
        for q in ('pc', 'q'):
            Q[0] = q; f = fn(); i = f.id + ('' if q == 'pc' else 'q'); f.id = i; d = f'{ziel}/{i}'; os.makedirs(d, exist_ok=True); gr, inf = f.write(f'{d}/{i}.glb', f'{d}/{i}.json'); j = json.load(open(f'{d}/{i}.json')); j.update(name=f.name, art=f.kind, text=f.desc); json.dump(j, open(f'{d}/{i}.json', 'w'), indent=1, ensure_ascii=False); tab[i] = dict(name=f.name, art=f.kind, text=f.desc, kb=round(gr / 1024), clips=inf); print(f'{i:16s} {gr / 1024:6.0f} kB ', {k: (v['duration'], v['loop'], v['triangles']) for k, v in inf.items()}, flush=True)
    return tab


if __name__ == '__main__':
    z = os.path.join(HIER, '..', 'v2', 'assets', 'spells'); T = bauen(z, set(sys.argv[1].split(',')) if len(sys.argv) > 1 else None); m = os.path.join(z, 'erzherz.json'); A = json.load(open(m)) if os.path.exists(m) else {}; A.update(T); json.dump(A, open(m, 'w'), indent=1, ensure_ascii=False)

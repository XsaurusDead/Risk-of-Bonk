"""Baukasten der Höllengänge: Quadermauerwerk aus Basalt, Gesimse, Rahmen, Goldbänder, Knochen, Drachenrippen, große Ketten, Lavaflächen, Statuen aus der Boss-Arena."""
import grund, bau, os, copy
from formen import *
from formen import _schneiden
for _n in ('m_schmiede', 'm_natur', 'm_drache'): grund.leihen(_n)   # Formen der alten Bausteine, ohne sie noch einmal zu bauen
from drachen import drachenkopf, klaue, zahn
from m_schmiede import RUNEN, _strich, ring_
from m_natur import _wirbel, _gebein, rippe
from asset import Motion, dreht, pendelt, schwebt, pulst, flackert, funkelt
from sdf import smin, smax, cone, ellipsoid, sphere
import sdf, shapely.geometry as sg, shapely, shapely.ops
G = 'Höllengänge'; SAND = BASALT = ('#7d7278', '#6a6067', '#8c7f82', '#5e555d'); KERN, FUGE = '#2a2226', '#463d42'
GOLD, EISEN = AU, FE
rng = np.random.default_rng
def A3(*v): return np.asarray(v[0] if len(v) == 1 else v, float)
def pc_(): return S.art in ('voll', 'pc')
def nq(n): return n / max(S.q, 1e-6)
voll_ = nq
def summe(L): return sum(L, M())
def _hv(stoff): return STREIFEN[stoff][3]
class Gleichtakt(Motion):
    """Bewegung, die in jeder Kopie des Bausteins gleich läuft (15. Wert)."""
    def mov(s): return super().mov() + [1.0]
def bewegt(a, m, p, mo): return a.teil(m, p, mo) if nah() else a.__iadd__(m)


# ---------------------------------------------------------------- Mauerwerk
def kissen(zellen, z, hub, seed, farben, fase=.05, oben=None, lage=None, tief=.42):
    """Mauersteine: je Zelle (x0, x1, y0, y1) ein gewölbtes Kissen mit dunkler Fuge. PC 40 Dreiecke mit runder Kante und Schlagspuren, Brille 10, Fernfassung nichts."""
    if not zellen: return M()
    if fern():   # ein Viereck je Stein vor der dunkleren Fugenfläche
        g = rng(seed); n = len(zellen); Z = np.array(zellen, float); i = np.minimum(.045, (Z[:, 1] - Z[:, 0]) * .12); P = np.stack([np.stack([Z[:, a] + (i if a == 0 else -i), Z[:, b] + (i if b == 2 else -i), np.full(n, z + hub * .7)], 1) for a, b in ((0, 2), (1, 2), (1, 3), (0, 3))], 1).reshape(-1, 3); C = np.repeat(np.array([lin(farben[int(g.integers(len(farben)))]) * g.uniform(.88, 1.10) for _ in range(n)]), 4, 0); N = np.tile([0, 0, 1.], (4 * n, 1)); U = np.concatenate([uv('stein', np.array([0, q[1] - q[0], q[1] - q[0], 0]), np.array([0, 0, q[3] - q[2], q[3] - q[2]]), g.uniform(), min(1., _hv('stein') / (q[3] - q[2]) * .97)) for q in Z])
        if oben is not None: P[:, 1] = np.minimum(P[:, 1], [oben(x) for x in P[:, 0]])
        if lage: P, N = lage(P, N)
        return M(P, N, U, np.clip(C, 0, 1), None, (np.arange(n)[:, None, None] * 4 + np.array([(0, 1, 2), (0, 2, 3)])).reshape(-1, 3))
    g = rng(seed); P, N, U, C, F = [], [], [], [], []; fein = pc_()
    if fein: q = np.array([(0, 0), (.5, 0), (1, 0), (1, .5), (1, 1), (.5, 1), (0, 1), (0, .5)]); s = q * 2 - 1.
    else: q = np.array([(0, 0), (1, 0), (1, 1), (0, 1)]); s = q * 2 - 1.
    k = len(q); o = 0
    for x0, x1, y0, y1 in zellen:
        b, h = x1 - x0, y1 - y0; e = min(fase, b * .24, h * .24); t = hub * g.uniform(.70, 1.30); c0 = lin(farben[int(g.integers(len(farben)))]) * g.uniform(.88, 1.10); R = lambda e_: np.c_[x0 + e_ + q[:, 0] * (b - 2 * e_), y0 + e_ + q[:, 1] * (h - 2 * e_)]
        if fein:
            V = [np.c_[R(.004), np.zeros(k)], np.c_[R(e * .38), np.full(k, t * .62)] + g.uniform(-.006, .006, (k, 3)), np.c_[R(e * 1.35), np.full(k, t)] + g.uniform(-.012, .012, (k, 3)), np.array([[(x0 + x1) / 2, (y0 + y1) / 2, t + g.uniform(-.014, .014)]])]
            n_ = [np.c_[s, np.full(k, .5)], np.c_[s * .8, np.ones(k)], np.c_[s * .16 + g.uniform(-.10, .10, (k, 2)), np.ones(k)], np.array([[0, 0, 1.]])]; w = [tief, .92, 1.10, 1.02]; f = [(a, b_, c, d) for r in range(2) for i in range(k) for a, b_, c, d in [(r * k + i, r * k + (i + 1) % k, (r + 1) * k + (i + 1) % k, (r + 1) * k + i)]]; f = [t_ for a, b_, c, d in f for t_ in ((a, b_, c), (a, c, d))] + [(2 * k + i, 2 * k + (i + 1) % k, 3 * k) for i in range(k)]
        else:
            V = [np.c_[R(.004), np.zeros(k)], np.c_[R(e), np.full(k, t)] + g.uniform(-.012, .012, (k, 3))]; n_ = [np.c_[s * 1.1, np.full(k, .6)], np.c_[s * .30, np.ones(k)]]; w = [tief, 1.05]; f = [t_ for i in range(k) for t_ in ((i, (i + 1) % k, k + (i + 1) % k), (i, k + (i + 1) % k, k + i))] + [(k, k + 1, k + 2), (k, k + 2, k + 3)]
        v = np.concatenate(V); v[:, 2] += z; nn = norm(np.concatenate(n_)); c = np.concatenate([np.tile(c0 * w_, (len(V_), 1)) for w_, V_ in zip(w, V)])
        if oben is not None: v[:, 1] = np.minimum(v[:, 1], [oben(x) for x in v[:, 0]])
        P.append(v); N.append(nn); C.append(c); U.append(uv('stein', v[:, 0] - x0, v[:, 1] - y0, g.uniform(), min(1., _hv('stein') / h * .97))); F.append(np.array(f) + o); o += len(v)
    P, N = np.concatenate(P), np.concatenate(N)
    if lage: P, N = lage(P, N)
    return M(P, N, np.concatenate(U), np.clip(np.concatenate(C), 0, 1), None, np.concatenate(F))


def zellen(w, h, reihen, feld, seed, frei=None, x0=None):
    """Läuferverband: Reihen mit versetzten Fugen; frei(a, e, y0, y1) schneidet Öffnungen aus."""
    reihen, feld = je(voll=reihen, pc=reihen, q=max(1, int(round(reihen * .78))), pcf=max(1, int(round(reihen * .6))), qf=max(1, int(round(reihen * .5)))), feld * je(voll=1, pc=1, q=1.25, pcf=1.6, qf=1.9)
    g = rng(seed); yy = np.r_[0, np.cumsum(g.uniform(.90, 1.10, reihen))]; yy = yy / yy[-1] * h; Z = []; x0 = -w / 2 if x0 is None else x0
    for i in range(reihen):
        z = max(1, int(round(w / feld))); b = g.uniform(.80, 1.20, z + (1 if i % 2 and z > 1 else 0))
        if i % 2 and z > 1: b[0] *= .55; b[-1] *= .55
        xs = x0 + np.r_[0, np.cumsum(b)] / b.sum() * w
        for a, e in zip(xs[:-1], xs[1:]): Z += [t for t in ([(a, e, yy[i], yy[i + 1])] if frei is None else frei(a, e, yy[i], yy[i + 1])) if t[1] - t[0] > .09]
    return Z


def ausschnitt(O):
    """Öffnungen für zellen(): O = [(x0, y0, x1, y1, Eckschnitt)], oben im Zwergenstil abgeschrägt."""
    def frei(a, e, y0, y1):
        T = [(a, e)]; ym = (y0 + y1) / 2
        for x0, yb, x1, yt, k in O:
            if ym < yb or ym > yt: continue
            z = max(0, ym - (yt - k)) if k else 0; l, r = x0 + z - .01, x1 - z + .01
            if r > l: T = [t for A, E in T for t in ((A, min(E, l)), (max(A, r), E)) if t[1] - t[0] > .05]
        return [(A, E, y0, y1) for A, E in T]
    return frei


def wandstueck(w, h, reihen, feld, seed=1, farben=SAND, hub=.07, O=(), oben=None, z=0.):
    """Mauerfläche nach +z (Mitte unten im Ursprung), Fugenebene z."""
    return kissen(zellen(w, h, reihen, feld, seed, ausschnitt(O) if O else None), z, hub, seed + 1, farben, oben=oben)


def block(w, h, d, reihen, feld, seed=1, farben=SAND, hub=.07, seiten='vhlr', deckel=True):
    """Gemauerter Klotz, Mitte unten im Ursprung: Steine auf den Seiten v h l r, dunkler Kern."""
    i = hub * .8; m = kasten_(w - 2 * i, h, d - 2 * i, FUGE if fern() else KERN, 1., deckel and farben[1])
    for s, b, t, r in (('v', w, d, 0), ('r', d, w, 90), ('h', w, d, 180), ('l', d, w, 270)):
        if s in seiten: m = m + wandstueck(b - 2 * i, h, reihen, feld, seed * 7 + r, farben, hub, z=t / 2 - i).r(0, r, 0)
    return m


def kasten_(w, h, d, c, hell=1., deckel=None, stoff='stein', y=0., boden=False):
    """Glatter Quader aus 10 bis 12 Dreiecken, Unterkante y; deckel = eigene Farbe der Oberseite (False: keine)."""
    hw, hd = w / 2, d / 2; P, N, U, C, F = [], [], [], [], []; k = min(1., _hv(stoff) / max(h, .01) * .97); u0 = zuf()
    for n, a in (((0, 0, 1), (1, 0, 0)), ((1, 0, 0), (0, 0, -1)), ((0, 0, -1), (-1, 0, 0)), ((-1, 0, 0), (0, 0, 1))):
        n, a = A3(*n), A3(*a); b = hw if abs(a[0]) else hd; t = hd if abs(n[2]) else hw
        P += [n * t - a * b + A3(0, y, 0), n * t + a * b + A3(0, y, 0), n * t + a * b + A3(0, y + h, 0), n * t - a * b + A3(0, y + h, 0)]; N += [n] * 4; U += [(0, 0), (2 * b, 0), (2 * b, h), (0, h)]; C += [lin(c) * hell] * 4
    if deckel is not False: P += [(-hw, y + h, hd), (hw, y + h, hd), (hw, y + h, -hd), (-hw, y + h, -hd)]; N += [(0, 1, 0)] * 4; q = min(1., h / max(d, .01)); U += [(0, 0), (w, 0), (w, d * q), (0, d * q)]; C += [lin(deckel or c)] * 4
    if boden: P += [(-hw, y, -hd), (hw, y, -hd), (hw, y, hd), (-hw, y, hd)]; N += [(0, -1, 0)] * 4; q = min(1., h / max(d, .01)); U += [(0, 0), (w, 0), (w, d * q), (0, d * q)]; C += [lin(c) * .6] * 4
    U = np.array(U, float); n = len(P) // 4; F = np.concatenate([np.array([(0, 1, 2), (0, 2, 3)]) + 4 * i for i in range(n)]); return M(np.array(P, float), np.array(N, float), uv(stoff, U[:, 0], U[:, 1], u0, k), np.array(C), None, F)


def rechteck(w, d): return np.array([(-w / 2, d / 2), (w / 2, d / 2), (w / 2, -d / 2), (-w / 2, -d / 2)])   # x, z; im Uhrzeigersinn von oben = außen rechts
def vieleck(n, r, ph=0.): w = np.arange(n) * TAU / n + np.radians(ph); return np.stack([np.sin(w) * r, np.cos(w) * r], 1)


def leiste(Q, prof, stoff='stein', c=SAND[0], g=None, deckel=None, boden=None, dl=1.1, wechsel=None):
    """Gesims um das Vieleck Q (x, z) nach dem Profil [(Auskragung, y), …] von unten nach oben, Ecken auf Gehrung; deckel = Farbe der Oberseite."""
    Q = np.asarray(Q, float); n = len(Q); fl = sum(Q[i][1] * Q[(i + 1) % n][0] - Q[i][0] * Q[(i + 1) % n][1] for i in range(n)); Q = Q if fl > 0 else Q[::-1]
    E = np.roll(Q, -1, 0) - Q; L = np.linalg.norm(E, axis=1); A = np.stack([-E[:, 1], E[:, 0]], 1) / L[:, None]; V = np.roll(A, 1, 0); m = (A + V) / (1 + (A * V).sum(1))[:, None]
    if fern() and len(prof) > 3 and prof[-1][1] >= max(p[1] for p in prof) - 1e-6: prof = [prof[0], max(prof, key=lambda p: p[0]), prof[-1]] if prof[0][1] < max(prof, key=lambda p: p[0])[1] < prof[-1][1] else [prof[0], prof[-1]]
    P, N, U, C, F = [], [], [], [], []; k = 0; u0 = zuf(); cc = lin(c) if isinstance(c, str) else c
    for j, ((o0, y0), (o1, y1)) in enumerate(zip(prof[:-1], prof[1:])):
        l = np.hypot(o1 - o0, y1 - y0); sk = min(1., _hv(stoff) / max(l, 1e-6) * .97); hell = 1. if y1 >= y0 and o1 <= o0 + 1e-6 else .80
        if l < 1e-6: continue
        for i in range(n):
            p0, p1, q0, q1 = Q[i] + m[i] * o0, Q[(i + 1) % n] + m[(i + 1) % n] * o0, Q[i] + m[i] * o1, Q[(i + 1) % n] + m[(i + 1) % n] * o1; t = je(voll=max(1, int(L[i] / .5)), pc=max(1, int(L[i] / dl)), q=1, pcf=1, qf=1); w = np.linspace(0, 1, t + 1)[:, None]
            a, b = p0 + (p1 - p0) * w, q0 + (q1 - q0) * w; a, b = np.c_[a[:, 0], np.full(t + 1, y0), a[:, 1]], np.c_[b[:, 0], np.full(t + 1, y1), b[:, 1]]; no = np.cross(a[-1] - a[0], b[0] - a[0]); no = no / max(np.linalg.norm(no), 1e-9)
            if no @ A3(A[i][0], 0, A[i][1]) < -1e-6 or abs(no @ A3(A[i][0], 0, A[i][1])) < 1e-6 and no[1] * (1 if o1 < o0 else -1) < 0: no = -no
            P += [a, b]; N.append(np.tile(no, (2 * t + 2, 1))); x = (w[:, 0] - .5) * L[i]; U.append(np.r_[np.c_[x, np.zeros(t + 1)], np.c_[x, np.full(t + 1, l)]] * 1.); U[-1] = uv(stoff, U[-1][:, 0], U[-1][:, 1], u0 + i * .37, sk); C.append(np.tile(np.clip(cc * hell, 0, 1.2), (2 * t + 2, 1)))
            f = [t_ for q in range(t) for t_ in ((q, q + 1, t + 2 + q), (q, t + 2 + q, t + 1 + q))]; v0 = np.cross(a[1] - a[0], b[1] - a[0]) @ no; F.append(np.array(f if v0 > 0 else [t_[::-1] for t_ in f]) + k); k += 2 * t + 2
    for farbe, (o, y), s in ((deckel, prof[-1], 1), (boden, prof[0], -1)):
        if farbe: R = Q + m * o; P.append(np.c_[R[:, 0], np.full(n, y), R[:, 1]]); N.append(np.tile([0, s, 0.], (n, 1))); r = max(np.ptp(R[:, 1]), 1e-3); U.append(uv(stoff, R[:, 0], R[:, 1] - R[:, 1].min(), u0, min(1., _hv(stoff) / r * .97))); C.append(np.tile(lin(farbe), (n, 1))); f = np.array([(0, i, i + 1) for i in range(1, n - 1)]); v0 = np.cross(P[-1][f[0][1]] - P[-1][0], P[-1][f[0][2]] - P[-1][0])[1] * s; F.append((f if v0 > 0 else f[:, ::-1]) + k); k += n
    P = np.concatenate(P); return M(P, np.concatenate(N), np.concatenate(U), np.concatenate(C), None if g is None else np.full(len(P), g), np.concatenate(F))


def gold(Q, prof, c=GOLD, **k): return leiste(Q, prof, 'metall', c, .9, **k)
def goldband(Q, y, h=.14, d=.035, c=GOLD): return gold(Q, [(0, y), (d, y + (.0 if S.art == 'q' else .012)), (d, y + h - (.0 if S.art == 'q' else .012)), (0, y + h)] if nah() else [(d, y), (d, y + h)], c)


def rahmen(P, prof, stoff='stein', c=SAND[2], g=None, zu=False, seite=1, enden=True, fest=1.0):
    """Leiste entlang eines Zuges P in der xy-Ebene (Türrahmen, Bögen): prof = [(Abstand nach außen, z), …], Ecken auf Gehrung. seite = −1 vertauscht außen und innen."""
    P = np.asarray(P, float); n = len(P); D = np.roll(P, -1, 0) - P if zu else np.diff(P, axis=0); L = np.linalg.norm(D, axis=1); A = np.stack([-D[:, 1], D[:, 0]], 1) / L[:, None] * seite
    if zu: V = np.roll(A, 1, 0); m = (A + V) / (1 + (A * V).sum(1))[:, None]
    else: m = np.empty((n, 2)); m[0], m[-1] = A[0], A[-1]; m[1:-1] = (A[1:] + A[:-1]) / (1 + (A[1:] * A[:-1]).sum(1))[:, None]
    R, NN, U, C, F = [], [], [], [], []; k = 0; u0 = zuf(); cc = lin(c); mitte = np.mean(prof, 0)
    for (o0, z0), (o1, z1) in zip(prof[:-1], prof[1:]):
        l = np.hypot(o1 - o0, z1 - z0); sk = min(1., _hv(stoff) / max(l, 1e-6) * .97)
        for i in range(len(L)):
            j = (i + 1) % n; a, b, d, e = np.r_[P[i] + m[i] * o0, z0], np.r_[P[j] + m[j] * o0, z0], np.r_[P[j] + m[j] * o1, z1], np.r_[P[i] + m[i] * o1, z1]; no = np.cross(b - a, e - a); no = no / max(np.linalg.norm(no), 1e-9); hin = A3(*(A[i] * ((o0 + o1) / 2 - mitte[0])), (z0 + z1) / 2 - mitte[1])
            if no @ hin < 0: no = -no
            R += [a, b, d, e]; NN += [no] * 4; U.append(uv(stoff, np.array([0, L[i], L[i], 0]), np.array([0, 0, l, l]), u0 + i * .31, sk)); C += [cc * fest] * 4; f = np.array([(0, 1, 2), (0, 2, 3)]); F.append((f if np.cross(b - a, d - a) @ no > 0 else f[:, ::-1]) + k); k += 4
    if enden and not zu and nah():
        for i, s in ((0, -1), (n - 1, 1)):
            q = np.array([np.r_[P[i] + m[i] * o, z] for o, z in prof]); no = np.r_[D[0 if s < 0 else -1] / L[0 if s < 0 else -1] * s, 0]; f = np.array([(0, a, a + 1) for a in range(1, len(q) - 1)]); R += list(q); NN += [no] * len(q); U.append(uv(stoff, q[:, 2], q[:, 1] - q[:, 1].min(), u0, .5)); C += [cc * fest] * len(q); F.append((f if np.cross(q[1] - q[0], q[2] - q[0]) @ no > 0 else f[:, ::-1]) + k); k += len(q)
    return M(np.array(R), np.array(NN), np.concatenate(U), np.array(C), None if g is None else np.full(k, g), np.concatenate(F))


def platte_(F, d, c, stoff='stein', g=None, seiten='vhr', skal=None):
    """Ausgezogenes shapely-Vieleck, mittig in z, ohne Fase; seiten: v vorn, h hinten, r Rand."""
    P, N, FF, U = [], [], [], []; n = 0; bo = F.bounds; skal = skal or min(1., _hv(stoff) / max(.05, bo[3] - bo[1]) * .97)
    for t in shapely.get_parts(shapely.constrained_delaunay_triangles(F)) if hasattr(shapely, 'constrained_delaunay_triangles') else _drei(F):
        Q = np.array(t.exterior.coords)[:3]; Q = Q if ((Q[1] - Q[0])[0] * (Q[2] - Q[0])[1] - (Q[1] - Q[0])[1] * (Q[2] - Q[0])[0]) > 0 else Q[::-1]
        for z, s in ((d / 2, 1), (-d / 2, -1)):
            if ('v' if s > 0 else 'h') in seiten: P.append(np.c_[Q, np.full(3, z)]); N.append(np.tile([0, 0, s], (3, 1))); U.append(Q - [bo[0], bo[1]]); FF.append(np.array([[0, 1, 2] if s > 0 else [0, 2, 1]]) + n); n += 3
    if 'r' in seiten:
        for R in [g_ for p in getattr(F, 'geoms', [F]) for g_ in [p.exterior, *p.interiors]]:
            Q = np.array(R.coords); innen = R is not getattr(R, '_', None) and any(R.equals(i) for p in getattr(F, 'geoms', [F]) for i in p.interiors); Q = Q if R.is_ccw != innen else Q[::-1]
            for a_, b_ in zip(Q[:-1], Q[1:]): t = b_ - a_; l = np.hypot(*t); P.append(np.array([[*a_, d / 2], [*a_, -d / 2], [*b_, -d / 2], [*b_, d / 2]])); N.append(np.tile([t[1] / l, -t[0] / l, 0], (4, 1))); U.append(np.array([[0, 0], [0, d], [l, d], [l, 0]])); FF.append(np.array([[0, 1, 2], [0, 2, 3]]) + n); n += 4
    P, N, U = np.concatenate(P), np.concatenate(N).astype(float), np.concatenate(U); return M(P, N, uv(stoff, U[:, 0], U[:, 1], 0, skal), np.tile(lin(c), (len(P), 1)), None if g is None else np.full(len(P), g), np.concatenate(FF))


def _drei(F):
    out = []
    for p in getattr(F, 'geoms', [F]): out += [t for t in shapely.ops.triangulate(p) if p.contains(t.centroid)]
    return out


# ---------------------------------------------------------------- Statuen (Netz aus stages/38-arena-statuen)
_ST = dict(np.load(os.path.join(os.path.dirname(os.path.realpath(__file__)), 'statuen.npz'))); _SV = {}   # gleich ganz lesen: beim Bauen teilen sich mehrere Prozesse die Datei
def statue(name, n, y0=0., s=1., auge=('gluehen', '#ff8a20')):
    """Zwergenkönig („Koenig“) oder Ofengesicht („Ofen“) mit höchstens n Dreiecken; Farben aus dem alten Bild, Stoffe nach Farbe: Gold auf Metall, Grün auf Lack, sonst Stein. Liefert (fest, Leuchtendes)."""
    key = (name, n)
    if key not in _SV:
        import fast_simplification as fs; from scipy.spatial import cKDTree
        P, N, C, Gl, F = (_ST[f'{name}_{k}'].astype(float) for k in 'PNCGF'); F = F.astype(int); u, inv = np.unique(np.round(P, 4), axis=0, return_inverse=True); f = inv.ravel()[F]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
        V, f = (u, f) if n >= len(f) else fs.simplify(u.astype('f4'), f.astype('i4'), target_count=int(n), agg=4); V = np.asarray(V, float); t = cKDTree(P); _, i = t.query(V, k=4); c = C[i].mean(1) / 255; gl = Gl[i].max(2).mean(1) / 255; fn = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]); nn = np.zeros_like(V); [np.add.at(nn, f[:, k], fn) for k in range(3)]; nn = norm(nn) * .5 + norm(N[i].mean(1)) * .5; _SV[key] = (V, np.asarray(f, int), norm(nn), c, gl)
    V, f, nn, c, gl = _SV[key]; fc = c[f].mean(1); mx, mn = fc.max(1), fc.min(1); sat = (mx - mn) / np.maximum(mx, 1e-3); gold_ = (sat > .42) & (fc[:, 0] >= fc[:, 1]) & (fc[:, 1] > fc[:, 2]) & (mx > .30) & (fc[:, 1] > .48 * fc[:, 0]); gruen_ = (sat > .35) & (fc[:, 1] > fc[:, 0] * 1.15); leucht = gl[f].mean(1) > (.45 if name == 'Koenig' else .5)
    fest, licht = M(), M(); mit = {'stein': .85, 'metall': .82, 'lack': .76}
    for maske, stoff, g in ((~gold_ & ~gruen_ & ~leucht, 'stein', None), (gold_ & ~leucht, 'metall', .85), (gruen_ & ~leucht, 'lack', .2), (leucht, 'weiss', None)):
        if not maske.any(): continue
        k, inv = np.unique(f[maske], return_inverse=True); q = V[k]; nv = nn[k]; ach = np.argmax(np.abs(nv), 1); u = np.where(ach == 0, q[:, 2], q[:, 0]); v = np.where(ach == 1, q[:, 2], q[:, 1]); col = np.where(c[k] <= .04045, c[k] / 12.92, ((c[k] + .055) / 1.055) ** 2.4)
        if stoff == 'weiss': licht = M(q, nv, uv('weiss', u, v), np.tile(lin(auge[1]), (len(q), 1)), None, inv.reshape(-1, 3)).stoff(auge[0]); continue
        fest = fest + M(q, nv, uv(stoff, u, v, .1, .5), np.clip(col / mit[stoff] ** 2.0 * .84, 0, 1), None if g is None else np.full(len(q), g), inv.reshape(-1, 3))
    um = lambda m: m.t(0, -y0, 0).s_(s, s, s) if len(m.P) else m
    return um(fest), um(licht)


# ---------------------------------------------------------------- Bogenformen, Wege, Ketten
def achsen(m, X, Y, Z): m = m.kopie(); R = np.array([X, Y, Z], float); m.P = m.P @ R; m.N = m.N @ R; return m   # örtliche x-, y-, z-Achse nach X, Y, Z
def entlang(m, T, O=(0, 0, 1)):
    """Teil mit Achse y in Richtung T drehen, seine z-Achse möglichst nach O."""
    T = norm(A3(*T)); O = A3(*O); Z = O - T * (O @ T); Z = norm(Z) if np.linalg.norm(Z) > 1e-3 else norm(np.cross(T, [1., 0, 0])); return achsen(m, np.cross(T, Z), T, Z)
def bogenlaenge(A): A = np.asarray(A, float); return A, np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]
def auf_weg(A, t):
    """Ort und Richtung an der Stelle t (0 bis 1) eines Weges."""
    A, s = bogenlaenge(A); f = lambda t_: np.array([np.interp(t_ * s[-1], s, A[:, i]) for i in range(3)]); return f(t), norm(f(min(1, t + .02)) - f(max(0, t - .02)))
def spitzbogen(b, h, ys, n=6, w=.0):
    """Zug eines Spitzbogens in xy von links unten über den Scheitel nach rechts unten: halbe Breite b, Kämpfer ys, Scheitel h."""
    H = h - ys; R = (b * b + H * H) / (2 * b); t = np.linspace(0, np.arctan2(H, R - b), n + 1); re = np.c_[b - R + R * np.cos(t), ys + R * np.sin(t)]; li = re[:-1] * [-1, 1]; r = [(-b, 0.)] if ys > 0 else []; return np.array(r + [tuple(p) for p in li] + [tuple(p) for p in re[::-1]] + ([(b, 0.)] if ys > 0 else []))
def bogenflaeche(P): return sg.Polygon([tuple(p) for p in P])
def kettenweg(A, l=.5, b=None, d=None, c=FE, gold=0, seed=1, rund_=None):
    """Kette aus geschmiedeten Gliedern entlang des Weges A; in der Fernfassung abwechselnd flache Glieder."""
    b, d = b or l * .64, d or l * .145; A, s = bogenlaenge(spline(np.asarray(A, float), 8) if len(A) > 2 else np.asarray(A, float)); tl = l - 2.04 * d; n = max(1, int(round(s[-1] / tl))); g = rng(seed); o = M(); f = lambda t: np.array([np.interp(t, s, A[:, i]) for i in range(3)])
    if fern():
        K = max(2, min(9, n // 2)) if len(A) > 2 else 1; Q = np.array([f(t) for t in np.linspace(0, s[-1], K + 1)]); return rohr(Q, b * .24, voll_(4), 'eisen', c, .5, zu=False).stoff('glanz')
    e = [glied(l, b, d, c), glied(l, b, d, AU) if gold else None]
    for i in range(n):
        p, q = f((i + .08) * s[-1] / n), f((i + .92) * s[-1] / n); T = norm(q - p); o = o + entlang((e[1] if gold and i % gold == gold - 1 else e[0]).r(0, (90 if i % 2 else 0) + g.uniform(-8, 8), 0), T).t(*((p + q) / 2))
    return o
def haengekette(L, l=.5, seed=1, **k): return kettenweg([(0, 0, 0), (0, -L, 0)], l, seed=seed, **k)


# ---------------------------------------------------------------- Knochen
KNOCHEN = ('#3c2a24', '#806652', '#c6b08e', '#f6ead0')
def grossrippe(A, r, seed=1, dornen=4, glut=2, dick=(.72, 1.18)):
    """Rippe eines Riesendrachen entlang A (vom Wirbel zum Fuß): flacher Querschnitt mit Grat außen und Furche innen, Dornen auf dem Grat, glühende Risse. Liefert (Knochen, Glut)."""
    n = je(voll=26, pc=14, q=9, pcf=5, qf=4); m = je(voll=96, pc=46, q=20, pcf=9, qf=7); A, s = bogenlaenge(spline(np.asarray(A, float), 12)); t = np.linspace(0, 1, m + 1); A = np.stack([np.interp(t * s[-1], s, A[:, i]) for i in range(3)], 1); T = norm(np.gradient(A, axis=0)); X = norm(np.cross([0, 0, 1.], T)); Y = np.cross(T, X); mi = A.mean(0); X = X * np.sign(((A - [0, mi[1] * .6, 0]) * X).sum(1).mean() or 1); Y = np.cross(T, X)   # X zeigt nach außen
    th = np.linspace(0, TAU, n + 1); ra = r * (.86 + .75 * np.exp(-(t / .035) ** 2) + .30 * np.sin(np.pi * np.clip(t, 0, 1)) ** .7 + .22 * np.exp(-((1 - t) / .05) ** 2)); q = ra[:, None] * (1 + ((.07 * rauschen(A, 1.6, seed, 2)[:, None] + .035 * rauschen((A[:, None] + X[:, None] * np.cos(th)[None, :, None] * r + Y[:, None] * np.sin(th)[None, :, None] * r).reshape(-1, 3), 5., seed + 3, 2).reshape(m + 1, n + 1)) if not fern() else 0))
    c_, s_ = np.cos(th), np.sin(th); a_ = dick[0] * c_ * (1 + .34 * np.clip(c_, 0, 1) ** 6 - .26 * np.clip(-c_, 0, 1) ** 8); b_ = dick[1] * s_; P = A[:, None] + X[:, None] * (a_[None] * q)[..., None] + Y[:, None] * (b_[None] * q)[..., None]; P[:, -1] = P[:, 0]; R = P.reshape(-1, 3); F = gitter(m + 1, n + 1); N = normalen(R, F); N = N * (np.sign((N * (R - np.repeat(A, n + 1, 0))).sum()) or 1); N = N.reshape(m + 1, n + 1, 3); N[:, 0] = N[:, -1] = norm(N[:, 0] + N[:, -1]); N = N.reshape(-1, 3)
    w = np.clip(.52 + .16 * np.tile(c_, m + 1) + .20 * N[:, 1] + .30 * rauschen(R, 1.3, seed + 5, 3) - .30 * np.repeat(np.exp(-((1 - t) / .10) ** 2), n + 1), 0, 1); o = richten(netz(R, N, bahnuv('knochen', np.repeat(t * s[-1], n + 1) * .30, np.tile(th / TAU * 4, m + 1), 1., seed * .13), F, rampe(KNOCHEN, w)))
    for i in range(je(voll=dornen, pc=dornen, q=dornen, pcf=0, qf=0)):
        k = int((.20 + .56 * (i + .5) / dornen) * m); p = A[k] + X[k] * ra[k] * dick[0] * 1.1; d = norm(X[k] - T[k] * .55); l = r * (1.9 + .8 * np.sin(np.pi * (i + .5) / dornen)); o = o + horn([p - d * r * .3, p + d * l * .5 + T[k] * .02, p + d * l - T[k] * r * .5], r * .42, KNOCHEN, voll_(je(voll=14, pc=9, q=5)), seg=je(voll=6, pc=4, q=2), seed=seed + i)
    gl = M()
    for i in range(je(voll=glut, pc=glut, q=glut, pcf=0, qf=0)):
        t0 = .30 + .42 * i / max(1, glut - 1) if glut > 1 else .5; K = np.arange(int((t0 - .075) * m), int((t0 + .075) * m) + 1); w0 = np.pi * (.62 + .55 * (i % 2)) + .30 * np.sin(np.arange(len(K)) * 1.9 + i); f = lambda w_: X[K] * (dick[0] * np.cos(w_) * (1 - .26 * np.clip(-np.cos(w_), 0, 1) ** 8) * q[K].mean(1))[:, None] + Y[K] * (dick[1] * np.sin(w_) * q[K].mean(1))[:, None]; p = A[K] + f(w0) * 1.02
        if len(K) > 2: gl = gl + glutader(p, r * .26, norm(f(w0)), r * .05, seed=seed + i, quer=False)
    return o, gl, (A, ra)
def wirbel_(s, tris=None):
    k = skulptur('wirbel', _wirbel(), (-0.36, -0.26, -0.19), (0.36, 0.27, 0.21), 0.0085, tris or dict(voll=9000, pc=1700, q=560, pcf=90, qf=60), 'knochen', _gebein, mat='atlas', b=.13 / s * je(voll=2, pc=2, q=4)); return k.s_(s)
def manschette(A, t, r, h=.42, c=FE, n=(28, 16, 10), quer=(.80, 1.26), ring=True, stein=True):
    """Geschmiedete Manschette um eine Rippe an der Stelle t, mit Goldrand, Nieten und Glutstein nach innen."""
    p, T = auf_weg(A, t); X = norm(np.cross([0, 0, 1.], T)); k = voll_(je(voll=n[0], pc=n[1], q=n[2], pcf=6, qf=5)); o = dreh([(r, -h / 2), (r * 1.10, -h * .42), (r * 1.10, h * .42), (r, h / 2)], k, 'eisen', c, .5, laengs=False, hart=30, skal=.12 if nah() else .3).stoff('glanz')
    if nah():
        for y in (-h * .46, h * .46): o = o + dreh([(r * 1.04, y - h * .07), (r * 1.17, y), (r * 1.04, y + h * .07)], k, 'metall', AU, 1., laengs=False, hart=60).stoff('glanz')
        if pc_(): o = o + summe(nagel(r * .06, AU).t(0, 0, r * 1.10).r(0, w, 0) for w in range(20, 360, 40))
    o = o.s_(quer[0], 1, quer[1]); o = entlang(o, T).t(*p)
    if stein and nah(): d = X * (-1 if (p @ X) * 1 > 0 and p[0] * X[0] > 0 else 1); d = d * (1 if d[0] * p[0] < 0 else -1); o = o + achsen(edelglut(h * .62, h * .80, r * .22), np.cross(T, d), T, d).t(*(p + d * r * quer[0] * 1.10))
    return o


# ---------------------------------------------------------------- Lava
def lavaflaeche(form, z=0., b=.7, dichte=None, woelb=.0, seed=1):
    """Fließende Lava als senkrechte Fläche (shapely-Vieleck in x, y), Blick nach +z: die Textur läuft im Spiel langsam nach unten."""
    from scipy.spatial import Delaunay
    x0, y0, x1, y1 = form.bounds; n = max(1, int(round((x1 - x0) / b))); br = (x1 - x0) / n; o = M(); g = rng(seed)
    for i in range(n):   # eine Texturbahn je Streifen, sonst zieht die gespiegelte Textur Schlieren
        s = form.intersection(sg.box(x0 + i * br, y0 - 1, x0 + (i + 1) * br, y1 + 1))
        for t in getattr(s, 'geoms', [s]):
            if t.area < 1e-5: continue
            d = dichte or je(voll=.16, pc=.32, q=9, pcf=9, qf=9); X, Y = np.meshgrid(np.arange(t.bounds[0] + d / 2, t.bounds[2], d), np.arange(t.bounds[1] + d / 2, t.bounds[3], d)); inn = t.buffer(-d * .4); Q = [(x, y) for x, y in zip(X.ravel(), Y.ravel()) if inn.contains(sg.Point(x, y))]
            R = t.exterior; Q = np.array(Q + ([R.interpolate(k).coords[0] for k in np.linspace(0, R.length, max(8, int(R.length / d)), endpoint=False)] if nah() and d < 1 else []) + [c[:2] for c in list(R.coords)[:-1]]).reshape(-1, 2); F = np.array([f for f in Delaunay(Q).simplices if t.buffer(1e-3).contains(sg.Point(Q[f].mean(0)))])
            P = np.c_[Q, np.full(len(Q), z)]
            if pc_(): r = np.array([form.exterior.distance(sg.Point(q)) for q in Q]); P[:, 2] += woelb * np.clip(r / .5, 0, 1) + .05 * rauschen(P, 1.3, seed, 2) * np.clip(r / .2, 0, 1)
            w = (P[:, 0] - x0 - i * br) / br; m = netz(P, np.tile([0, 0, 1.], (len(P), 1)), bahnuv('lava', P[:, 1] + i * 3.7 * br, np.clip(w, .004, .996), br), F, None, 'lava'); fn = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]])[:, 2]; m.F = np.where((fn < 0)[:, None], m.F[:, ::-1], m.F); o = o + m
    return o
def spitze_(p, d, l, r, c=FE, n=4): q = A3(*p); return zacke(q, q + norm(A3(*d)) * l, r, n, 3, c, 'eisen', 'glanz', ringe=je(voll=5, pc=2, q=1, pcf=1, qf=1), spitze=.03, knick=0)

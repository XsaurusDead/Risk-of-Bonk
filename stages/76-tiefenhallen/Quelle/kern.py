"""Baukasten der Tiefen Hallen: Quadermauerwerk mit gerundeten Steinen, Gesimse, Rahmen, Goldbänder, Runentafeln, Schmelze, Statuen aus der Königshalle."""
import grund, bau, os, copy
T_ = grund.leihen('m_technik'); O_ = grund.leihen('m_tore'); F_ = grund.leihen('m_fels')
from m_technik import *
from m_technik import _ganz
from m_tore import rune
from m_fels import saeule6
from asset import Motion, dreht, pendelt, schwebt, pulst, flackert, funkelt
import shapely.geometry as sg, shapely, shapely.ops
G = 'Tiefenhallen'; SAND = ('#a6a3a6', '#93919a', '#b4afb0', '#868590'); BASALT = ('#6c6872', '#5c5862', '#7c7680', '#52505a'); KERN, FUGE = '#3c383c', '#5e5c66'
GOLD, KUPFER, EISEN = MESSING, '#c87848', EIS; GRUENT, NACHT = PETROL2, '#28303c'
rng = np.random.default_rng
def A3(*v): return np.asarray(v[0] if len(v) == 1 else v, float)
def pc_(): return S.art in ('voll', 'pc')
def nq(n): return n / max(S.q, 1e-6)
import m_technik as _mt
_rund, _duenner = rund, _mt._duenner
def rund(prof, n=(28, 12, 8), stoff='eisen', c=EIS, g=0.4, hart=30, laengs=False, **k):
    """Wie in der Mine, aber große Räder und Kessel bleiben auch auf der Brille rund (dort sonst höchstens 10 Ecken)."""
    R = max(p[0] for p in prof)
    if S.art != 'q' or R < .6: return _rund(prof, n, stoff, c, g, hart, laengs, **k)
    if len(prof) > 4: prof = _duenner(prof, R * .07)
    return dreh(prof, voll_(min(n[2], 14 if R < 1 else 20)), stoff, c, g, hart=hart, laengs=laengs, **k)
_rune = rune
def rune(k, s, c=AQ2, mat='aqua', d=.012):
    """Rune der Mine; in der Fernfassung nur die Vorderseite der Striche."""
    m = _rune(k, s, c, mat, d)
    if fern(): v = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]])[:, 2] > 1e-7; m.F, m.K = m.F[v], m.K[v]
    return m
def summe(L): return sum(L, M())
def _hv(stoff): return STREIFEN[stoff][3]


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


def zwergenbogen(b, h, k): return [(-b, 0), (-b, h - k), (-b + k, h), (b - k, h), (b, h - k), (b, 0)]   # Öffnung: halbe Breite b, Höhe h, schräge Ecken k


# ---------------------------------------------------------------- Zierrat
def raute_(a, b, c=GOLD, d=.03, stark=.42):
    """Goldener Rautenrahmen, Mitte im Ursprung, Vorderseite +z bei d."""
    A = np.array([(a, 0), (0, b), (-a, 0), (0, -b)]); return lochplatte(A, A * (1 - stark), d, 'metall', c, .9, 'va' if S.art == 'q' else 'vai').t(0, 0, d / 2)
def rautenband(L, b, c=GOLD, d=.025, grund=None):
    """Zierband entlang x (Länge L, Höhe b) aus verschränkten Rauten zwischen zwei Leisten; Vorderseite +z."""
    if fern(): return M()
    m = summe(kasten_(L, b * .11, d, c, 1., None, 'metall', y=s * b * .445 - b * .055) for s in (-1, 1)); n = max(1, int(round(L / (b * .95) * je(voll=1, pc=1, q=.6)))); w = L / n; m.G = np.full(len(m.P), .9)
    m = m + summe(raute_(w * .50, b * .36, c, d * .9, .34).t(-L / 2 + w * (i + .5), 0, -d / 2) for i in range(n))
    if pc_(): m = m + summe(raute_(w * .15, b * .12, KUPFER, d, .999).t(-L / 2 + w * (i + .5), 0, -d / 2) for i in range(n))
    return m + (kasten_(L, b, .012, grund, 1., None, 'lack', y=-b / 2).t(0, 0, -d / 2) if grund else M())
def runentafel(a, w, h, folge, seed=1, s=None, c=GRUENT, rand=GOLD, mat='aqua', rc=AQ2, puls=True, ort=None):
    """Petrolfarbene Tafel mit Goldrand und leuchtenden Runen (senkrecht, wenn h > w), Rückseite im Ursprung, Vorderseite +z. ort(m) bringt sie an ihren Platz."""
    ort = ort or (lambda m: m); m = kasten_(w, h, .05, c, 1., None, 'lack', y=-h / 2).t(0, 0, .025)
    if nah(): R = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]; t = min(w, h) * .11; m = m + rahmen(R, [(t, .0), (t, .085), (0, .085), (0, .04)], 'metall', rand, .9, zu=True)
    a += ort(m); n = len(folge); hoch_ = h > w; s = s or min(w * .62, h / n * .66) if hoch_ else s or min(h * .62, w / n * .70)
    r = summe(rune(k, s, rc, mat, .02).t(0 if hoch_ else (i - (n - 1) / 2) * w / n * .94, ((n - 1) / 2 - i) * h / n * .94 if hoch_ else 0, .055) for i, k in enumerate(folge))
    if fern() or not puls: a += ort(r); return
    r = ort(r); a.teil(r, tuple(r.P.mean(0)), pulst(.035, 2 + seed % 3, ph=seed * .27 % 1))
def edelstein(r, mat='aqua', c=AQ2, h=None):
    """Geschliffener Stein in Goldfassung, Mitte im Ursprung, Vorderseite +z."""
    n = je(voll=8, pc=8, q=6, pcf=4, qf=4); m = dreh([(r, 0), (r * .92, r * .30), (r * .50, r * .52), (0, r * .52)], voll_(n), 'kristall', c, .4, hart=10, laengs=False).stoff(mat)
    if nah(): m = m + dreh([(r * 1.32, -.01), (r * 1.32, r * .16), (r * 1.02, r * .30), (r * .98, .0)], voll_(n if S.art == 'q' else 12), 'metall', GOLD, .9, hart=30, laengs=False)
    return m.r(90, 0, 0)
def nieten_(L, r=.03, c=GOLD): return bolzen(L, r, c)


# ---------------------------------------------------------------- Schmelze
HEISS = ['#ffb43c', '#ff8418', '#f45000', '#a02400', '#2c0a04']
def schmelze(form, y, seed=1, zelle=.30, kruste=.35, farben=HEISS, stoff='gluehen'):
    """Glühende Schmelze als Fläche (shapely-Vieleck in x, z): helle Adern, zum Rand hin dunkle Kruste."""
    z_ = zelle * je(voll=.6, pc=1, q=2.2, pcf=4, qf=5); x0, z0, x1, z1 = form.bounds; g = rng(seed); X, Z = np.meshgrid(np.arange(x0 + z_ / 2, x1, z_), np.arange(z0 + z_ / 2, z1, z_)); Q = np.c_[X.ravel(), Z.ravel()] + g.uniform(-.25, .25, (X.size, 2)) * z_; inn = form.buffer(-z_ * .35); Q = np.array([q for q in Q if inn.contains(sg.Point(q))]).reshape(-1, 2); R = np.array([form.exterior.interpolate(t).coords[0] for t in np.linspace(0, form.exterior.length, max(6, int(form.exterior.length / z_)), endpoint=False)]); V = np.r_[Q, R]
    from scipy.spatial import Delaunay
    F = np.array([f for f in Delaunay(V).simplices if form.buffer(1e-4).contains(sg.Point(V[f].mean(0)))]); f0 = (V[F[:, 1]] - V[F[:, 0]]); f1 = (V[F[:, 2]] - V[F[:, 0]]); F[(f0[:, 0] * f1[:, 1] - f0[:, 1] * f1[:, 0]) > 0] = F[(f0[:, 0] * f1[:, 1] - f0[:, 1] * f1[:, 0]) > 0][:, ::-1]
    r = np.array([form.exterior.distance(sg.Point(q)) for q in V]); t = np.clip(np.abs(rauschen(np.c_[V[:, 0], 0 * V[:, 0], V[:, 1]], 1.4 / max(zelle, .1) * .35, seed, 2)) * 1.5 + kruste * np.exp(-r / (zelle * .8)), 0, 1); P = np.c_[V[:, 0], np.full(len(V), y), V[:, 1]]
    return M(P, np.tile([0, 1, 0.], (len(P), 1)), uv('weiss', V[:, 0], V[:, 1]), rampe(farben, t), None, F).stoff(stoff)
def gussstrahl(a, P, b, seed=1, dick=.4, blasen=5, farben=HEISS[:3], stoff='gluehen', tropf=('#ffb43c', '#ff8c20')):
    """Herabfallende Schmelze entlang P (Breite b): zwei gekreuzte Bahnen, dazu Tropfen, die nach unten laufen."""
    P = np.array(P, float); K = spline(P, je(voll=5, pc=3, q=2, pcf=1, qf=1)); n = je(voll=10, pc=7, q=5, pcf=4, qf=4); m = rohr(K, lambda t: b / 2 * (1 - .30 * t), voll_(n), 'weiss', None, 0, zu=False); m.P[:, 2] = m.P[:, 2]; w = np.abs(rauschen(m.P * [3, .7, 3], 1.2, seed, 2)); m.C = rampe(farben, np.clip(.10 + w * 1.1, 0, 1)); m = m.stoff(stoff); a += m
    if fern(): return
    p, q = K[len(K) // 3], K[-1]
    for i in range(je(voll=blasen, pc=blasen, q=max(2, blasen // 2))): r = b * (.34 + .10 * (i % 3)); a.teil(kugel(r, voll_(je(voll=10, pc=7, q=5)), 'weiss', tropf[i % 2], sy=1.5).stoff(stoff).t(p[0], p[1], p[2] + b * .22), tuple(p + A3(0, 0, b * .22)), Motion('tropfen', bob=(p[1] - q[1]) / 2, bob_c=8 + i % 3 * 2, smax=1., ph=i / blasen))


# ---------------------------------------------------------------- Statuen (Netze aus stages/38-arena-statuen, dort mit Abstandsfeldern gerechnet)
_ST = dict(np.load(os.path.join(os.path.dirname(os.path.realpath(__file__)), 'statuen.npz'))); _SV = {}   # gleich ganz lesen: beim Bauen teilen sich mehrere Prozesse die Datei
def statue(name, n, y0=0., s=1., auge=('aqua', AQ2)):
    """Zwergenkönig („Koenig“) oder Ofengesicht („Ofen“) mit höchstens n Dreiecken; Farben aus dem alten Bild, Stoffe nach Farbe: Gold auf Metall, Grün auf Lack, sonst Stein. Liefert (fest, Leuchtendes)."""
    key = (name, n)
    if key not in _SV:
        import fast_simplification as fs; from scipy.spatial import cKDTree
        P, N, C, Gl, F = (_ST[f'{name}_{k}'].astype(float) for k in 'PNCGF'); F = F.astype(int); u, inv = np.unique(np.round(P, 4), axis=0, return_inverse=True); f = inv.ravel()[F]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
        V, f = (u, f) if n >= len(f) else fs.simplify(u.astype('f4'), f.astype('i4'), target_count=int(n), agg=4); V = np.asarray(V, float); t = cKDTree(P); _, i = t.query(V, k=4); c = C[i].mean(1) / 255; gl = Gl[i].max(2).mean(1) / 255; fn = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]); nn = np.zeros_like(V); [np.add.at(nn, f[:, k], fn) for k in range(3)]; nn = norm(nn) * .5 + norm(N[i].mean(1)) * .5; _SV[key] = (V, np.asarray(f, int), norm(nn), c, gl)
    V, f, nn, c, gl = _SV[key]; fc = c[f].mean(1); mx, mn = fc.max(1), fc.min(1); sat = (mx - mn) / np.maximum(mx, 1e-3); gold_ = (sat > .42) & (fc[:, 0] >= fc[:, 1]) & (fc[:, 1] > fc[:, 2]) & (mx > .30); gruen_ = (sat > .35) & (fc[:, 1] > fc[:, 0] * 1.15); leucht = gl[f].mean(1) > (.45 if name == 'Koenig' else .5)
    fest, licht = M(), M(); mit = {'stein': .85, 'metall': .82, 'lack': .76}
    for maske, stoff, g in ((~gold_ & ~gruen_ & ~leucht, 'stein', None), (gold_ & ~leucht, 'metall', .85), (gruen_ & ~leucht, 'lack', .2), (leucht, 'weiss', None)):
        if not maske.any(): continue
        k, inv = np.unique(f[maske], return_inverse=True); q = V[k]; nv = nn[k]; ach = np.argmax(np.abs(nv), 1); u = np.where(ach == 0, q[:, 2], q[:, 0]); v = np.where(ach == 1, q[:, 2], q[:, 1]); col = np.where(c[k] <= .04045, c[k] / 12.92, ((c[k] + .055) / 1.055) ** 2.4)
        if stoff == 'weiss': licht = M(q, nv, uv('weiss', u, v), np.tile(lin(auge[1]), (len(q), 1)), None, inv.reshape(-1, 3)).stoff(auge[0]); continue
        fest = fest + M(q, nv, uv(stoff, u, v, .1, .5), np.clip(col / mit[stoff] ** 2.0 * .84, 0, 1), None if g is None else np.full(len(q), g), inv.reshape(-1, 3))
    um = lambda m: m.t(0, -y0, 0).s_(s, s, s) if len(m.P) else m
    return um(fest), um(licht)


# ---------------------------------------------------------------- Maschinen
def gross_rad(r, b, sp, c=EIS, reif_=GOLD, nabe=GOLD):
    """Großes Speichenrad in der xy-Ebene mit Goldreif (Schwungrad, Seilscheibe)."""
    n = je(voll=48, pc=28, q=32, pcf=9, qf=8); m = rund([(r * .86, -b / 2), (r, -b / 2), (r * .965, 0), (r, b / 2), (r * .86, b / 2), (r * .86, -b / 2)] if nah() else [(0, -b / 2), (r, -b / 2), (r, b / 2), (0, b / 2)], (48, 28, 32), 'eisen', c).r(90, 0, 0)
    if fern(): return summe(zug(r * 1.84, r * .10, b * .6, c, f=0).r(0, 0, i * 60) for i in range(3)) + rund([(r * .84, -b / 2), (r, -b / 2), (r, b / 2), (r * .84, b / 2), (r * .84, -b / 2)], (10, 10, 10), 'eisen', c).r(90, 0, 0)
    for i in range(sp): m = m + zug(r * .80, r * .085, b * .5, c, f=0).t(r * .47, 0, 0).r(0, 0, i * 360 / sp)
    m = m + rund([(0, -b * .75), (r * .17, -b * .75), (r * .20, 0), (r * .17, b * .75), (0, b * .75)], (20, 12, 14), 'metall', nabe, .9).r(90, 0, 0)
    if reif_: m = m + summe(rund([(r * .90, s * b * .5), (r * .955, s * b * .5 + s * .012), (r * .90, s * b * .5 + s * .013)][::s], (48, 28, 32), 'metall', reif_, .9).r(90, 0, 0) for s in (-1, 1)) if pc_() else m
    return m
def fachwerk(p, q, b, d, n, c=EIS, holz=False):
    """Gitterträger von p nach q: vier Gurte (b × d) mit Kreuzstreben, Mitte auf der Achse."""
    p, q = A3(*p), A3(*q); R = laengs(p, q); L = np.linalg.norm(q - p); O = [(s * b / 2, t * d / 2) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; st = .16 if holz else .10; f = (lambda a, e, w: kante(a, e, w, w, HOLZ, f=0)) if holz else (lambda a, e, w: balken(a, e, w, w, c, f=0, stoff='eisen')); m = M(); n = je(voll=n, pc=n, q=max(2, int(n * .6)), pcf=1, qf=1)
    for y, z in O: m = m + f((0, y, z), (L, y, z), st)
    if fern(): return (m).mat(R).t(*p)
    for i in range(n):
        x0, x1 = L * i / n, L * (i + 1) / n
        for a in range(4): (y0, z0), (y1, z1) = O[a], O[(a + 1) % 4]; e = (i + a) % 2; m = m + f((x0, *((y0, z0) if e else (y1, z1))), (x1, *((y1, z1) if e else (y0, z0))), st * .62)
    return m.mat(R).t(*p)
def grosskette(p, L, l=.34, c=EIS3, dick=.045): return kette(p[1], p[1] - L, l, l * .62, dick, c).t(p[0], 0, p[2])
def laterne_gross(a, p, s=1., mat='licht', c='#ffd890'):
    """Zwergenlaterne: achteckiger Goldkäfig mit leuchtendem Kern, Boden bei p."""
    q = lambda r: vieleck(8 if pc_() else 6, r); m = gold(q(.20), [(0, 0), (.05, .03), (.05, .08), (0, .10)], deckel=GOLD) + gold(q(.20), [(.02, .60), (.08, .62), (.08, .67), (-.10, .84), (-.17, .86)], deckel=GOLD)
    if nah(): m = m + summe(zug(.035, .52, .035, GOLD, 'metall', .9, 0).t(x, .35, z) for x, z in vieleck(8 if pc_() else 3, .20)) + rund([(0, .86), (.05, .88), (.06, .94), (0, 1.0)], (12, 8, 5), 'metall', GOLD, .9)
    a += m.s_(s, s, s).t(*p); k = rund([(0, .10), (.12, .12), (.165, .34), (.12, .58), (0, .60)], (16, 9, 6), 'weiss', c, 0, 60).stoff(mat).s_(s, s, s).t(*p)
    if fern(): a += k
    else: a.teil(k, (p[0], p[1] + .35 * s, p[2]), flackert(.025, 11 + int(abs(p[0] * 3 + p[2] * 5)) % 6))
    a.licht.append((p[0], p[1] + .35 * s, p[2]))
def gleis_(L, y=0., schwellen=True):
    """Grubengleis der Länge L entlang x auf Höhe y."""
    m = M(); n = max(2, int(round(L / .62 * je(voll=1, pc=1, q=.75, pcf=.3, qf=.2))))
    if schwellen: m = summe(kante((-L / 2 + L * (i + .5) / n, y + .05, -.62), (-L / 2 + L * (i + .5) / n, y + .05, .62), .17, .10, [HOLZ, HOLZ3, DUNKEL][i % 3], n=(0, 1, 0), f=0) for i in range(n))
    return m + summe(schiene_([(-L / 2, y + .10, s * SPUR_), (L / 2, y + .10, s * SPUR_)]) for s in (-1, 1))
SPUR_ = .40; schiene_ = T_.schiene


WASSER = ['#e8ffff', '#8ceef0', '#38b4c4', '#1c7c94', '#0c4c64']
def wasser(form, y, seed=1, zelle=.35): return schmelze(form, y, seed, zelle, .30, WASSER, 'aqua')
def ringe(a, p, rr, c='#e8ffff'):
    """Wellenringe auf dem Wasser, atmen auseinander."""
    if fern(): return
    for i, r in enumerate(rr): a.teil(rund([(r - .035, 0), (r, .012), (r + .035, 0)], (36, 24, 12), 'weiss', c, 0).stoff('aqua').t(*p), p, pulst(.16, 3, ph=i / len(rr)))
def bogenband(P, br, d, seed=1, farben=SAND, feld=.75, hub=.06, ecken=True, tief=True):
    """Gewändesteine entlang eines eckigen Bogens P (xy, links unten über oben nach rechts unten): Vorder- und Rückseite, Laibung, Ecksteine."""
    P = np.asarray(P, float); m = M(); i_ = hub * .8
    for k, (a, b) in enumerate(zip(P[:-1], P[1:])):
        D = b - a; L = np.hypot(*D); w = np.degrees(np.arctan2(D[1], D[0])); mi = (a + b) / 2
        if fern(): m = m + kasten_(L, br, d, farben[0], .95, None).r(0, 0, w).t(*mi, 0); continue
        t = kasten_(L, br - .02, d - 2 * i_, KERN, 1., None).t(0, .02, 0) + wandstueck(L, br, 1, feld, seed + k, farben, hub, z=d / 2 - i_) + wandstueck(L, br, 1, feld, seed + 20 + k, farben, hub, z=d / 2 - i_).r(0, 180, 0)
        if tief: t = t + wandstueck(L, d - 2 * i_, je(voll=3, pc=3, q=2), feld, seed + 40 + k, farben, hub * .8, z=-.02).r(90, 0, 0).t(0, 0, -(d - 2 * i_) / 2)
        m = m + t.r(0, 0, w).t(*mi, 0)
    if ecken and nah():
        for k in range(1, len(P) - 1):
            a, b = norm(P[k] - P[k - 1]), norm(P[k + 1] - P[k]); h = norm(a + b); w = np.degrees(np.arctan2(h[1], h[0])); n = A3(-h[1], h[0]); m = m + leiste(rechteck(br * .62, d + .10), [(-.05, -.08), (0, -.02), (.05, br + .02), (-.02, br + .10)], 'stein', farben[2], deckel=farben[2], boden=farben[1]).r(0, 0, w).t(*P[k], 0)
    return m


def wuerfelstein(h, seed, c, stoff='stein', g_=None):
    """Kantiger Brocken aus 12 Dreiecken: verzogener Quader (Brille)."""
    g = rng(seed); E = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float) * g.uniform(.62, 1.0, (8, 3)) * h; Q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; P = np.concatenate([E[[a, b, d]] if k == 0 else E[[b, e, d]] for a, b, e, d in Q for k in (0, 1)]); F = np.arange(36).reshape(-1, 3); n = np.cross(P[1::3] - P[::3], P[2::3] - P[::3]); m = P.reshape(-1, 3, 3).mean(1); s = (n * m).sum(1) < 0; F[s] = F[s][:, ::-1]; n[s] *= -1; n = norm(n); N = np.repeat(n, 3, 0); u = np.where(np.abs(N[:, :1]) > .6, P[:, 2:3], P[:, :1])[:, 0]; v = np.where(np.abs(N[:, 1:2]) > .6, P[:, 2:3], P[:, 1:2])[:, 0]
    return M(P, N, uv(stoff, u, v, g.uniform(), min(1., _hv(stoff) / (2 * max(h)) * .97)), np.tile(lin(c), (36, 1)) * np.repeat(g.uniform(.85, 1.15, 12), 3)[:, None], None if g_ is None else np.full(36, g_), F)
_haufen = haufen
def haufen(n, breite, tiefe, hoehe, gr=(.05, .13), seed=1, farben=(KOHLE,), kern=True, stoff='kohle', form=None):
    """Wie in gruben.py, auf der Brille aber mit verzogenen Quadern statt überlanger Splitter."""
    if S.art != 'q': return _haufen(n, breite, tiefe, hoehe, gr, seed, farben, kern, stoff, form)
    g = rng(seed); z = max(5, int(n * .30)); f = form or (lambda d: np.clip(1 - d, 0, 1) ** .85); m = dreh([(1, -.03), (.7, f(.7) * .86 * hoehe), (.35, f(.35) * .86 * hoehe), (0, f(0) * .86 * hoehe)], voll_(8), stoff, farben[0], .3, hart=20, laengs=False).s_(breite, 1, tiefe) if kern else M()
    for i in range(z): d = np.sqrt((i + .5) / z) * .94; w = i * 2.4 + g.uniform(-.3, .3); s = g.uniform(*gr) * (n / z) ** .25; m = m + wuerfelstein(np.array([1, .8, .9]) * s, seed * 100 + i, farben[i % len(farben)], stoff, .9 if stoff == 'metall' else None).r(g.uniform(-30, 30), g.uniform(0, 360), g.uniform(-30, 30)).t(np.cos(w) * d * (breite - s), f(d) * hoehe * .92, np.sin(w) * d * (tiefe - s))
    return m

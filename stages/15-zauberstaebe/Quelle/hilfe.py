"""Bausteine der Angriffe: gekrümmte Dornen, Kristallspitzen, Splitter, Adern."""
import numpy as np
from teile import *
from ding import je, nah
from natur import stamm, blaetter, norm, misch, rampe, halme
from gestein import brocken, klotz, rauschen
UP = np.array([0, 1.0, 0])


def achse(p, d):
    """Drehung, die +y auf d legt, Ort p."""
    d = norm(np.asarray(d, float)); z = np.cross(d, [0.31, 0.12, 0.94]); z = norm(z); x = np.cross(d, z); return np.stack([x, d, z], 1), np.asarray(p, float)
def setz(m, p, d): R, o = achse(p, d); m = m.mat(R); m.P = m.P + o; return m


def spitze(p, d, h, r, n=6, c=('#1c78b8', '#bff2ff'), stoff='eis', mat='leucht', seed=1, bauch=.30, schief=.25, ringe=5, kern=.55):
    """Gewachsene Kristallspitze: n harte Flächen, leicht gedreht und verjüngt, unregelmäßiger Querschnitt, Farbe von unten (tief) nach oben (hell)."""
    g = np.random.default_rng(seed); k = max(4, n); a = np.arange(k) * TAU / k + g.uniform(-.22, .22, k); rr = g.uniform(.78, 1.12, k); L = je(voll=ringe, pc=max(3, ringe - 1), q=2); y = np.linspace(0, .80, L + 1); prof = np.interp(y, [0, bauch, .80], [.82, 1.0, .46]); vs = g.normal(0, schief * .16, 2); R = []
    for i in range(L + 1): s = prof[i] * r * (1 + g.uniform(-.04, .04, k)); R.append(np.stack([np.cos(a) * s * rr + vs[0] * y[i] * r * 4, np.full(k, y[i] * h) + g.uniform(-.018, .018, k) * h * (0 < i), np.sin(a) * s * rr + vs[1] * y[i] * r * 4], 1))
    top = np.array([vs[0] * 3.6 * r + g.uniform(-.1, .1) * r, h, vs[1] * 3.6 * r + g.uniform(-.1, .1) * r]); T, B = [], []
    for i in range(L):
        for j in range(k): q = (j + 1) % k; T += [(R[i][j], R[i + 1][j], R[i][q]), (R[i][q], R[i + 1][j], R[i + 1][q])]; B += [j, j]
    for j in range(k): T.append((R[L][j], top, R[L][(j + 1) % k])); B.append(j)
    P = np.array(T, float).reshape(-1, 3); fn = np.cross(P[1::3] - P[0::3], P[2::3] - P[0::3]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9); ton = g.uniform(.72, 1.18, k)[np.array(B)]; N = np.repeat(fn, 3, 0); u = np.repeat(np.array(B) / k, 3)
    w = np.clip(P[:, 1] / h, 0, 1); C = misch(c[0], c[1], w ** .9 * (1 - kern) + kern * w ** 2.4) * np.repeat(ton, 3)[:, None] * (.70 + .30 * np.repeat(np.clip(fn @ norm(np.array([.4, .7, .5])), -.2, 1), 3))[:, None]
    m = M(P, N, uv(stoff, P[:, 1] * 1.0 + u * 3.1, (np.arctan2(P[:, 2], P[:, 0]) / TAU + .5) * r * 3), None, None, np.arange(len(P)).reshape(-1, 3)).stoff(mat); m.C = np.clip(C, 0, 1.6); return setz(m, p, d)


def dorn(pfad, r0, r1=.004, n=12, stoff='rinde', c=('#4a3020', '#a8845a'), seg=5, mat='atlas', seed=1, rille=.12, quer=None):
    """Runder, spitz zulaufender Dorn oder Ast entlang pfad; Farbe von der Wurzel zur Spitze."""
    pf = np.asarray(pfad, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pf, axis=0), axis=1))]; rad = r0 * (1 - t / t[-1]) ** .72 + r1; m = stamm(pf, rad, n, stoff, '#ffffff', rille=rille, seed=seed, seg=seg, dunkel=1.0, mat=mat)
    S_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pf, axis=0), axis=1))]; q = np.linspace(0, 1, 40); A = np.stack([np.interp(q * S_[-1], S_, pf[:, i]) for i in range(3)], 1); w = q[((m.P[:, None] - A[None]) ** 2).sum(2).argmin(1)]
    m.C = np.clip(m.C / max(1e-6, m.C.mean()) * .9, 0, 1.4) * misch(c[0], c[1], w); return m


def ader(pfad, r, c='#c8ff5a', n=5, mat='leucht', stoff='weiss'):
    """Leuchtende Ader dicht über einer Oberfläche."""
    return rohr(spline(pfad, je(voll=4, pc=3, q=2)), lambda t: r * (1 - .75 * t), n, stoff, None, zu=False).stoff(mat).f(c)


def bogenpfad(h, biege, dreh_=0.0, n=7, wob=0.0, seed=0, ab=0.0):
    """Pfad eines Hakens: steigt h hoch und neigt sich nach +z."""
    g = np.random.default_rng(seed); t = np.linspace(0, 1, n); x = np.sin(t * 3.1 + dreh_) * wob; z = biege * t ** 2.1 - .18 * biege * np.sin(t * np.pi); y = h * np.sin(t * np.pi / 2 * .97) if ab == 0 else h * (np.sin(np.minimum(t * 1.35, 1) * np.pi / 2) - ab * np.clip(t - .74, 0, 1) * 3); P = np.stack([x, y - .04, z], 1); P[1:-1] += g.normal(0, .012 * h, (n - 2, 3)); return P
def erdkranz(r, n, seed, c='#5a4632', stoff='stein', gr=.09, c2=None, hoch=.35, mat='atlas'):
    """Aufgeworfene Brocken um den Fuß eines Stachels."""
    g = np.random.default_rng(seed); m = M()
    for i in range(je(voll=n, pc=max(3, int(n * .7)), q=max(2, n // 3))): a = i * TAU / n + g.uniform(-.3, .3); s = gr * g.uniform(.6, 1.25); q = brocken((s, s * .7, s * .85), seed * 31 + i, 10, 9, 5, c=c, c2=c2, stoff=stoff, nmin=1, mat=mat).r(g.uniform(-40, 40), g.uniform(0, 360), g.uniform(-40, 40)); m = m + q.t(np.cos(a) * r * g.uniform(.85, 1.25), s * hoch, np.sin(a) * r * g.uniform(.85, 1.25))
    return m


def auf(m, p, s, t, tol=.05):
    """Punkt der Oberfläche von m auf Höhe p (Schnitt quer zu t) in Richtung s."""
    p, s, t = (np.asarray(q, float) for q in (p, s, t)); d = m.P - p; q = np.abs(d @ norm(t)); s = norm(s - norm(t) * (s @ norm(t))); r = d - (d @ s)[:, None] * s - (d @ norm(t))[:, None] * norm(t); k = d @ s - 2.2 * np.linalg.norm(r, axis=1) - 1.5 * np.maximum(0, q - tol); i = k.argmax(); return p + s * (d[i] @ s)
def adern(m, pfad, s, r, c, stoff="weiss", tol=.05, **k):
    """Leuchtende Ader, die auf der Oberfläche von m dem Pfad folgt."""
    P = np.asarray(pfad, float); T = np.gradient(P, axis=0); return ader([auf(m, P[i], s, T[i], tol) for i in range(len(P))], r, c, stoff=stoff, **k)


def kantig(prof, n=4, stoff='sandstein', c='#d8ac68', g=0.0, mat='atlas', dreh_=45, oval=1.0, seed=0, rau=0.0, c2=None):
    """Prisma mit harten Kanten: prof = [(Umkreisradius, Höhe)], n Ecken (in jeder Stufe gleich viele)."""
    z = np.random.default_rng(seed); a = np.radians(dreh_) + np.arange(n) * TAU / n; R = [np.stack([np.cos(a) * r, np.full(n, y), np.sin(a) * r * oval], 1) + (z.normal(0, rau, (n, 3)) if rau and 0 < i < len(prof) - 1 else 0) for i, (r, y) in enumerate(prof)]; V, U, F, C = [], [], [], []; hv = STREIFEN[stoff][3]
    for i in range(len(R) - 1):
        for j in range(n):
            q = (j + 1) % n; e = np.array([R[i][j], R[i + 1][j], R[i + 1][q], R[i][q]]); b = max(np.linalg.norm(e[3] - e[0]), np.linalg.norm(e[2] - e[1])); N = np.cross(e[1] - e[0], e[2] - e[0]) + np.cross(e[2] - e[0], e[3] - e[0]); L = np.linalg.norm(N)
            if L < 1e-9: continue
            o = len(V) * 4; V.append((e, np.tile(N / L, (4, 1)))); U.append(uv(stoff, e[:, 1] + j * .37, np.array([.5 - .5 * np.linalg.norm(e[3] - e[0]) / b, .5 - .5 * np.linalg.norm(e[2] - e[1]) / b, .5 + .5 * np.linalg.norm(e[2] - e[1]) / b, .5 + .5 * np.linalg.norm(e[3] - e[0]) / b]) * min(b, hv * .98))); F += [(o, o + 1, o + 2), (o, o + 2, o + 3)]; C.append(np.tile(z.uniform(.86, 1.10, 1), (4, 3)))
    P = np.concatenate([v[0] for v in V]); m = M(P, np.concatenate([v[1] for v in V]), np.concatenate(U), None, np.full(len(P), g), np.array(F)).stoff(mat); y = (P[:, 1] - P[:, 1].min()) / max(1e-6, np.ptp(P[:, 1])); m.C = np.clip(np.concatenate(C) * (misch(c2, c, y) if c2 else lin(c)) * (.78 + .22 * y)[:, None], 0, 1.4); return m


# ------------------------------------------------------------------ Zauberwerk: Geschosse fliegen nach -z, Federn, Runen, Reife, weiche Körper
import os as _os, sys as _sys
_sys.path.append(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..', '..', 'azgoroth', 'Quelle'))
import sdf
A3 = lambda *x: np.array(x, float)
GO, GO2, SI, DU = '#f6bc50', '#b87828', '#d8e0ee', '#5a5470'
def vorn(m): return m.r(-90, 0, 0)   # +y nach -z
def kug(n, ph=0.0): k = np.arange(n) + .5; y = 1 - 2 * k / n; r = np.sqrt(1 - y * y); a = 2.39996 * k + ph; return np.stack([np.cos(a) * r, y, np.sin(a) * r], 1)


def federn(P, L, O, l, b, c, form='lanze', fein=None, mat='geist', stoff='weiss', falz=.10, haeng=.10, verl=(.55, 1.25), **k):
    """Federn oder Klingen: c = Helligkeit je Feder (geist) oder Farben (n,3)."""
    P = np.atleast_2d(np.asarray(P, float)); n = len(P); L = np.broadcast_to(np.asarray(L, float), (n, 3)); O = np.broadcast_to(np.asarray(O, float), (n, 3)); c = np.asarray(c, float); C = np.repeat(np.broadcast_to(c, n)[:, None], 3, 1) if c.ndim < 2 else c
    return blaetter(P, L, O, l, b, C, form, je(voll=3, pc=2, q=1) if fein is None else fein, stoff, mat, weich=.25, falz=falz, haeng=haeng, verl=verl, **k)


def weichform(f, lo, hi, vox, tris, mat='geist', c='#c0c0c0', stoff='weiss', skal=1.0, pc=.30, q=.06):
    """Glatter Körper aus einem Abstandsfeld; tris = Dreiecke der vollen Fassung."""
    return sdfteil(f, A3(*lo), A3(*hi), je(voll=vox, pc=vox * 1.5, q=vox * 2.2), stoff, c, int(tris * je(voll=1, pc=pc, q=1)), skal=skal, leicht=q).stoff(mat)


# Runen als Striche im Einheitsquadrat (aus v2/js/runes.js)
RUNEN = dict(dach=[(0, 0), (.5, 1), (1, 0)], keil=[(1, 1), (0, .5), (1, 0)], gamma=[(0, 0), (0, 1), (1, 1)], raute=[(.5, 1), (.85, .5), (.5, 0), (.15, .5), (.5, 1)], sanduhr=[(0, 1), (1, 1), (0, 0), (1, 0), (0, 1)], nblitz=[(0, 0), (0, 1), (1, 0), (1, 1)], stufe=[(0, 0), (.5, 0), (.5, 1), (1, 1)],
    emm=[(0, 0), (.25, 1), (.5, .35), (.75, 1), (1, 0)], blitz=[(.75, 1), (.15, .45), (.85, .55), (.25, 0)], sigma=[(1, 1), (0, 1), (.5, .5), (0, 0), (1, 0)], haken=[(0, .5), (.35, 0), (1, 1)], haus=[(0, 0), (1, 0), (1, .55), (.5, 1), (0, .55), (0, 0)], pfeil=[(.5, 0), (.5, 1), (.15, .6), (.5, 1), (.85, .6)], omega=[(0, 0), (.3, 0), (.12, .35), (.15, .75), (.5, 1), (.85, .75), (.88, .35), (.7, 0), (1, 0)])
def rune(name, h, r, c, mat='leucht', b=.72):
    """Rune als leuchtender Strich in der xy-Ebene, Mitte im Ursprung, Höhe h."""
    P = np.array(RUNEN[name], float); P = np.c_[(P[:, 0] - .5) * h * b, (P[:, 1] - .5) * h, np.zeros(len(P))]; return sum(rohr([P[i], P[i + 1]], r, je(voll=8, pc=6, q=4), 'weiss', None).stoff(mat).f(c) for i in range(len(P) - 1))
def runenkranz(R, y, h, r, c, n=8, namen=None, liegend=False, aussen=True, mat='leucht'):
    """n Runen auf einem Kreis mit Radius R: stehend auf der Außenwand oder liegend obenauf."""
    N = namen or list(RUNEN); m = M()
    for i in range(n): q = rune(N[i % len(N)], h, r, c, mat); q = q.r(-90, 0, 0).t(0, y, R) if liegend else q.t(0, y, R if aussen else -R); m = m + q.r(0, i * 360 / n, 0)
    return m
def reif(R, quer, n=48, stoff='metall', c=GO, mat=None, fl=False, **k):
    """Reif um die y-Achse mit freiem Querschnitt quer [(nach außen, nach oben), ...] in Metern."""
    a = np.linspace(0, TAU, max(je(voll=n, pc=int(n * .7), q=int(n * .4)), 8) + 1); W = np.asarray(quer, float); m = dreh(np.r_[np.c_[W[:, 0] + R, W[:, 1]], [[W[0, 0] + R, W[0, 1]]]], n, stoff, c, 0.0, hart=30 if not fl else 60, **k); return m.stoff(mat) if mat else m
def profil(b, h, f=.25): return [(-b, -h * (1 - f)), (-b * (1 - f), -h), (b * (1 - f), -h), (b, -h * (1 - f)), (b, h * (1 - f)), (b * (1 - f), h), (-b * (1 - f), h), (-b, h * (1 - f))]
def torus(R, r, n=40, m=10, **k): a = np.linspace(0, TAU, max(je(voll=n, pc=int(n * .7), q=int(n * .42)), 8) + 1)[:-1]; return rohr(np.stack([np.cos(a) * R, 0 * a, np.sin(a) * R], 1), r, m, geschlossen=True, **k)
def kristallkranz(n, R, l, r, c, nach=(0, 0, 0), seed=1, stoff='eis', mat='leucht', y=0.0, aussen=1.0, streu=.25, ecken=5, **k):
    g = np.random.default_rng(seed); m = M()
    for i in range(n): w = i * TAU / n + g.uniform(-.12, .12); d = np.array([np.cos(w) * aussen, 0, np.sin(w) * aussen]) + np.asarray(nach, float); m = m + spitze((np.cos(w) * R, y, np.sin(w) * R), d, l * g.uniform(1 - streu, 1 + streu), r * g.uniform(.8, 1.2), ecken, c, stoff, mat, seed * 41 + i, **k)
    return m

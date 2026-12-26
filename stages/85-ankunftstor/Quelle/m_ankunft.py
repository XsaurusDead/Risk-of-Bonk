"""Ankunftstor: der Durchgang aus der Mine, 7 m breit, 6 m hoch, Öffnung 3,2 × 3,8 m, Boden y = 0, Mitte im Ursprung, Vorderseite −z.
Der Fels ist ein Körper aus Abstandsfeldern: versetzte Schichtplatten mit Klüften, darin ausgeschnittene Risse. Die Glut liegt am Grund der Risse und läuft
über dunkles Rot weich in den Stein aus. Davor zwei versunkene Pfeiler mit Schakal und Falke, Sturz mit Hohlkehle und Flügelsonne."""
from kern import *
from wueste import _netz
from m_pyramiden import Sammel
from m_natur import felsnetz, FELSC, viele, achsen, wackerstein, gras, DUERR
import sdf, bau, tempfile, subprocess, fast_simplification as fs
HIER = os.path.dirname(os.path.realpath(__file__)); G = 'Ankunft'; OW, OH, TIEFE_ = 1.60, 3.80, -2.25   # halbe Öffnung, Höhe, Rückwand
# Schichtplatten von unten: Unterkante, Oberkante, links, rechts, vorn, hinten
LAGEN = [(y0, y1, l, r, v, h + .42) for y0, y1, l, r, v, h in [(-.60, .50, 3.70, 3.78, 1.12, 3.40), (.50, 1.22, 3.28, 3.46, .90, 3.05), (1.22, 1.60, 3.62, 3.24, 1.04, 3.30), (1.60, 2.52, 3.22, 3.40, .84, 2.95), (2.52, 2.86, 3.50, 3.62, 1.00, 3.20), (2.86, 3.80, 3.10, 3.26, .82, 2.90),
         (3.80, 4.22, 3.36, 3.50, .98, 3.08), (4.22, 4.95, 2.96, 3.30, .72, 2.72), (4.95, 5.26, 3.16, 3.04, .98, 2.86), (5.26, 5.74, 2.84, 1.96, .78, 2.30), (5.74, 6.08, 2.52, .72, .94, 1.86), (6.08, 6.48, 1.62, .10, .60, 1.40)]]


def _bloecke():
    g = rng(8501); out = []
    for i, (y0, y1, l, r, v, h) in enumerate(LAGEN):
        def teilung(a, b, w): x = [a]; [x.append(x[-1] + w * g.uniform(.7, 1.5)) for _ in range(24) if x[-1] < b]; return np.array(x) + g.uniform(-.4, .1)
        bx, bz = teilung(-l, r, .95 if y1 - y0 > .5 else 1.35), teilung(-h, v, 1.0); out.append((bx, g.uniform(-.22, .07, len(bx) + 1), bz, g.uniform(-.22, .07, len(bz) + 1), g.uniform(.30, .85, 4)))
    return out
BL = _bloecke()


def fels0(P):
    """Schichtfels ohne Risse; innen negativ."""
    x, y, z = P.T; n1 = rauschen(P * [1, .35, 1], .9, 8510, 3); n2 = rauschen(P * [1, 1.6, 1], 4.2, 8511, 3 if nah() else 1); yy = y + .045 * x + .045 * rauschen(P * [1, 0, 1], .8, 8512, 2); d = np.full(len(P), 9.)
    for i, ((y0, y1, l, r, v, h), (bx, vx, bz, vz, ec)) in enumerate(zip(LAGEN, BL)):
        q = np.maximum(y0 - yy, yy - y1); nahe = q < d + .1
        if not nahe.any(): continue
        X, Z = x[nahe] + .10 * np.sin(yy[nahe] * 2.1 + i) + .06 * n1[nahe], z[nahe] + .06 * n1[nahe]; a = vz[np.searchsorted(bz, Z)]; b = vx[np.searchsorted(bx, X)]; fu = lambda T, W: np.exp(-(np.abs(T[:, None] - W[None]).min(1) / .035) ** 2)
        kx, kz = fu(X, bx), fu(Z, bz); k = .20 * np.maximum(0, 1 - np.minimum(yy[nahe] - y0, y1 - yy[nahe]) / .10) ** 2 * .45   # gerundete Kanten
        dx = np.maximum(-l - a - X, X - r - a) + .10 * kz + k; dz = np.maximum(-h - b - Z, Z - v - b) + .10 * kx + k; e = np.maximum(np.maximum(np.maximum(dx, dz), (dx + dz + ec[(X > 0) * 1 + (Z > -.9) * 2]) * .707), q[nahe] - .03); d[nahe] = np.minimum(d[nahe], e)
    d = d - .085 * n1 - .030 * n2; kern = np.maximum(np.maximum(np.abs(x) - 2.62 + .32 * np.maximum(y - 4., 0), np.maximum(y - 5.72 + .16 * x, -.6 - y)), np.maximum(z - .42, -3.05 - z + .30 * np.maximum(y - 3.8, 0))); d = np.minimum(d, kern - .05 * n1)   # Kern: hinter den Lagen ist überall Stein
    # Gang: am Eingang glatt, innen roher Fels; hinten verstürzt
    w = np.clip((.25 - z) / .5, 0, 1); gang = np.maximum(np.maximum(np.abs(x) - OW - .17, y - OH - .14), TIEFE_ - z) + w * (.10 * n1 + .05 * n2 + .05 * np.sin(yy * 7.5) * .8); return np.maximum(d, -gang)


ACHSE = {'v': (0, 1, 2, -1.), 'h': (0, 1, 2, -1.), 'l': (2, 1, 0, -1.), 'r': (2, 1, 0, 1.)}   # (u, y, Tiefenachse, Richtung in den Fels)
TT = dict(h=2.0, v=1.5, l=1.35, r=1.35)   # Tiefe einer Rinne in Halbmessern


def risse():
    """Risse als dichte Linien auf dem Fels: vorn auf den Flanken und über dem Sturz, im Gang an den Wänden, hinten der große Spalt. Je Linie (Art, Punkte, Halbmesser)."""
    g = rng(8520); out = []
    def zug(pts, art, r0, r1, zack=.06):
        Q = []
        for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])): Q += [A(*a) + (A(*b) - A(*a)) * t + (g.normal(0, zack, 2) if i + t > 0 else 0) for t in (0, .33, .66)]
        Q = np.array(Q + [A(*pts[-1])]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; n = max(4, int(s[-1] / .03)); w = np.linspace(0, s[-1], n); q = np.stack([np.interp(w, s, Q[:, k]) for k in (0, 1)], 1); q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
        iu, iy, iz, ri = ACHSE[art]; P = np.zeros((n, 3)); P[:, iu], P[:, iy] = q.T; P[:, iz] = 2.2 if art == 'v' else 0.; z0 = P[:, iz].copy()
        for _ in range(70): P[:, iz] += ri * np.clip(fels0(P) * .6, 0, .09)
        auf = np.abs(fels0(P)) < .06; best = (0, 0); st = 0   # Stücke, die am Fels vorbeigehen, fallen weg: es bleibt der längste Zug
        for i in range(n + 1):
            if i == n or not auf[i]: best = max(best, (i - st, -st)); st = i + 1
        n, st = best[0], -best[1]
        if n < 6: return
        P, z0 = P[st:st + n], z0[st:st + n]; z = (P[:, iz] - z0) * ri; k = 9; m = lambda v: np.convolve(np.pad(v, k, 'edge'), np.ones(2 * k + 1) / (2 * k + 1), 'valid'); hoch = np.maximum.reduce([np.pad(z, 4, 'edge')[a:a + n] for a in range(9)]); P[:, iz] = z0 + ri * np.maximum(m(hoch), z)
        kn = g.uniform(.78, 1.22, 24); t = np.linspace(0, 1, n); out.append((art, P, (r0 + (r1 - r0) * t) * np.interp(t * 23, np.arange(24), kn) * np.minimum(1, (1 - t) * n * .03 / .10 + .15)))
    zug([(-2.15, 5.75), (-2.55, 5.35), (-2.95, 4.75), (-2.88, 4.0), (-3.12, 3.2), (-2.98, 2.35), (-3.25, 1.5), (-3.10, .5)], 'v', .10, .075); zug([(-2.55, 5.35), (-1.75, 5.42), (-1.15, 5.72)], 'v', .075, .025); zug([(-2.88, 4.0), (-3.22, 3.75)], 'v', .055, .02); zug([(-2.98, 2.35), (-2.72, 1.9), (-2.8, 1.4)], 'v', .055, .02)
    zug([(1.25, 5.70), (1.62, 5.45), (1.45, 5.10)], 'v', .085, .05); zug([(1.62, 5.45), (2.25, 5.25), (2.75, 4.85), (3.12, 4.15), (2.98, 3.3), (3.25, 2.5), (3.02, 1.7), (3.2, .9)], 'v', .085, .05); zug([(3.12, 4.15), (3.36, 3.6)], 'v', .05, .02); zug([(3.25, 2.5), (3.42, 2.0)], 'v', .045, .02); zug([(.05, 5.95), (-.05, 5.55), (.25, 5.2)], 'v', .06, .025)
    fein = S.art in ('voll', 'pc')   # auf der Brille je Wand ein breiter Riss mit einem Ast
    zug([(-2.2, 1.25), (-1.75, 1.75), (-1.2, 1.55), (-.6, 2.15), (-.12, 2.0)], 'l', .15, .055); zug([(-1.75, 1.75), (-1.45, 2.7), (-.85, 3.1)], 'l', .10, .04)
    zug([(-2.2, 2.25), (-1.7, 1.9), (-1.15, 2.4), (-.55, 2.3), (-.12, 2.75)], 'r', .15, .055); zug([(-1.7, 1.9), (-1.35, 1.1), (-.7, .85)], 'r', .10, .04)
    if fein: zug([(-2.2, .6), (-1.5, .7), (-.9, .45)], 'l', .07, .03); zug([(-2.2, 3.2), (-1.6, 3.25), (-1.0, 3.55)], 'r', .06, .025)
    zug([(.25, .1), (.05, .9), (.35, 1.6), (-.05, 2.3), (.22, 3.0), (.0, 3.75)], 'h', .27, .08, .07); zug([(.05, .9), (-.6, 1.3), (-1.55, 1.25)], 'h', .13, .07); zug([(.35, 1.6), (.95, 1.95), (1.55, 2.2)], 'h', .13, .07); zug([(-.05, 2.3), (-.7, 2.75), (-1.2, 3.5)], 'h', .11, .04); zug([(.22, 3.0), (.9, 3.1), (1.5, 3.35)], 'h', .09, .04)
    return out
_R = {}
def _risse():
    if S.art not in _R:
        from scipy.spatial import cKDTree
        L = risse(); _R[S.art] = (L, {a: (cKDTree(np.concatenate([p[:, list(ACHSE[a][:2])] for b, p, _ in L if b == a])), np.concatenate([p[:, ACHSE[a][2]] for b, p, _ in L if b == a]), np.concatenate([r for b, _, r in L if b == a])) for a in ACHSE})
    return _R[S.art]


def riss(P):
    """(Feld der Rinne, innen negativ; Tiefe 0–1; Abstand zum Rand auf der Fläche)."""
    e, t, rand = np.full(len(P), 9.), np.zeros(len(P)), np.full(len(P), 9.); x, y, z = P.T
    for a, (T, tz, r) in _risse()[1].items():
        iu, iy, iz, ri = ACHSE[a]; q = np.flatnonzero({'v': z > .1, 'h': z < TIEFE_ + .45, 'l': (x < -.8) & (z < .3) & (z > TIEFE_ - .2), 'r': (x > .8) & (z < .3) & (z > TIEFE_ - .2)}[a])
        if not len(q): continue
        l, i = T.query(P[q][:, [iu, iy]], distance_upper_bound=.9); ok = np.isfinite(l); q, l, i = q[ok], l[ok], i[ok]; s = (P[q][:, iz] - tz[i]) * ri; R = r[i]; D = TT[a] * R + .02; f = np.maximum(l - R * (1 - .62 * np.clip(s / D, 0, 1)), s - D); f = np.where(s < -.45, 9., f)
        w = f < e[q]; e[q[w]] = f[w]; t[q[w]] = np.clip(s / D, 0, 1)[w]; g = np.hypot(np.maximum(l - R, 0), np.maximum(np.abs(s) - .12, 0) * .6); rand[q] = np.minimum(rand[q], np.where(s < -.45, 9., g))
    return e, t, rand


def glutband(a):
    """Die Glut am Grund der Rinnen: am Rand dunkelrot, in der Mitte gelb."""
    for art, P, r in _risse()[0]:
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; gross = art == 'h' and r.max() > .2; n = max(2, int(s[-1] / je(voll=.05, pc=.08, q=.14 if gross else .20, pcf=.3, qf=.6))); w = np.linspace(0, s[-1], n + 1); C = np.stack([np.interp(w, s, P[:, k]) for k in range(3)], 1); R = np.interp(w, s, r)
        iu, iy, iz, ri = ACHSE[art]; tie = TT[art] * R * .62 + .01
        for b_, Q, rq in _risse()[0]:   # wo ein Ast in einen breiteren Riss mündet, taucht seine Glut unter dessen Glut
            if b_ != art or rq.max() <= r.max() * 1.05: continue
            l = np.linalg.norm(C[:, None, [iu, iy]] - Q[None, :, [iu, iy]], axis=2); k = l.argmin(1); l = l.min(1) / rq[k]; w_ = np.clip((1.7 - l) / .9, 0, 1); tie = np.maximum(tie, tie * (1 - w_) + (TT[art] * rq[k] * .62 + .01 + rq[k] * .42 + .02) * w_)
        C[:, iz] += ri * tie; drin = fels0(C) < -.015; T = norm(np.gradient(C, axis=0)); E = np.zeros(3); E[iz] = -ri; B = norm(np.cross(T, E[None])); q = np.linspace(-1, 1, je(voll=7, pc=7, q=5 if gross else 3, pcf=3, qf=3)); G_ = C[:, None] + B[:, None] * (q[None, :, None] * (R * .92)[:, None, None]); G_[:, :, iz] += ri * (1 - q[None] ** 2) * R[:, None] * .35 - ri * (q[None] ** 2) * R[:, None] * .25
        p = G_.reshape(-1, 3); f = bau._gitter(n + 1, len(q)); N = np.repeat(E[None], len(p), 0)
        if np.cross(p[f[0, 1]] - p[f[0, 0]], p[f[0, 2]] - p[f[0, 0]]) @ E < 0: f = f[:, ::-1]
        f = f[np.repeat(drin, len(q))[f].all(1)]
        if not len(f): continue
        h = np.clip((1 - np.abs(np.tile(q, n + 1)) ** 1.3) * np.repeat(np.clip(.62 + R * 2.2, 0, 1), len(q)) * (.86 + .22 * rauschen(p, 3.1, 8531, 2)), 0, 1); a += M(p, N, uv('weiss', p[:, 0], p[:, 1]), rampe(GLUTV, h), None, f).stoff('gluehen')


def fels(P):
    d = fels0(P); q = np.flatnonzero(np.abs(d) < .55)
    if len(q): e, _, _ = riss(P[q]); k = .035; h = np.maximum(k - np.abs(d[q] + e), 0) / k; d[q] = np.maximum(d[q], -e) + h * h * k * .25
    return d


def vereinfacht(V, F, W, ziel, gew):
    with tempfile.TemporaryDirectory() as d:
        V.astype(np.float32).tofile(d + '/p'); W.astype(np.float32).tofile(d + '/a'); F.astype(np.uint32).tofile(d + '/i'); subprocess.run(['node', HIER + '/einfach.mjs', d, str(int(ziel)), str(W.shape[1]), ','.join(map(str, gew))], check=True, stdout=subprocess.DEVNULL); f = np.fromfile(d + '/o', np.uint32).reshape(-1, 3)
    i, inv = np.unique(f, return_inverse=True); return V[i], inv.reshape(-1, 3)


GLUTV = ['#2a0500', '#8c1a02', '#f04a08', '#ff8a1c', '#ffd268']
def zahl(a, w):
    if os.environ.get('ZAHL'): print(S.art, w, sum(len(m.F) for m in ([a.fest] if hasattr(a.fest, 'F') else a.fest)), flush=True)


def torfels(a):
    """Der Fels mit seinen Rissen: Stein mit rotem Schein an den Rändern, am Grund die Glut als leuchtender Stoff."""
    v = je(voll=.034, pc=.045, q=.046, pcf=.09, qf=.12); V, F = sdf.polygonize(fels, A(-4.2, -.55, -3.9), A(4.2, 6.7, 1.75), v, workers=1); V = V.astype(float); F = F.astype(int); c = V[F].mean(1)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    if np.einsum('ij,ij->i', V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])).sum() < 0: F = F[:, ::-1]; fn = -fn
    F = F[~((c[:, 1] < -.45) & (fn[:, 1] < -.7 * np.linalg.norm(fn, axis=1)))]; i, inv = np.unique(F, return_inverse=True); V, F = V[i], inv.reshape(-1, 3)
    e, tf, rd = riss(V); drin = tf * (e < .05); W = np.c_[np.exp(-rd / .16), drin]; ziel = je(voll=90000, pc=24000, q=3300, pcf=1800, qf=800); V, F = vereinfacht(V, F, W, ziel, je(voll=(.08, .10), pc=(.08, .10), q=(.12, .16), pcf=(.02, .03), qf=(.02, .03)))
    m = felsnetz(V, F, je(voll=.8, pc=.8, q=.92, pcf=1.6, qf=2.0), 8530, FELSC, np.zeros(len(V)), .8, fuss=.06, neig=.03); e, tf, rd = riss(m.P); t = tf * (e < .05); x, y, z = m.P.T
    innen = np.clip((.45 - z) / 2.6, 0, 1) * (np.abs(x) < OW + .35) * (y < OH + .35); C = m.C * (1 - .62 * innen ** .7)[:, None]; schein = np.clip(np.exp(-rd / .16) * .62 + innen ** 2 * .36 * (.7 + .3 * m.N[:, 2]), 0, .85)[:, None]; russ = np.exp(-((rd - .06) / .06) ** 2)[:, None] * .38 * (t < .1)[:, None]
    C = C * (1 - russ) * (1 - .62 * np.clip(t * 6, 0, 1))[:, None]; C = C * (1 - schein) + (C * .35 + lin('#ff5a14') * .60) * schein; g_ = np.clip(t * 1.5, 0, 1)[:, None]; C = np.where((e < .015)[:, None] & (rd < .02)[:, None], C * .55 + lin('#ff4a10') * .22, C); m.C = np.clip(C * (1 - g_) + (C * .20 + lin('#ff3c08') * .55) * g_, 0, 1); a += m
    zahl(a, 'Stein'); glutband(a)


# ---------------------------------------------------------------- Pfeiler mit Köpfen
PH = 3.62
def pfeiler(seed, kopf):
    """Geböschter Pfeiler, Fuß y = 0, oben Hohlkehle und Kopf; Vorderseite +z."""
    b = Sammel(); w0, w1 = .60, .52; b += rundum(lambda f: boesch(w0, w1, PH, 8, .62, seed + f, farben=['#f0d09c', '#e4bc84', '#f6dcab', '#dcae72'], f=.030, vor=.03))
    sl = (w0 - w1) / PH
    if nah():
        if S.art == 'q': b += auf_boeschung(inschrift(.66, 1.86, seed + 9, 4, HELLS, LAPIS, .022, spalten=True), w0, sl, 2.02, .035)
        else: b += sum((auf_boeschung(inschrift(.66, .612, seed + 9 + i, je(voll=3, pc=2), HELLS, LAPIS, .022, spalten=True), w0, sl, 1.40 + .62 * i, .035) for i in range(3)), M())
        for y, c in ((2.98, GOLD), (1.06, GOLD), (3.06, TUERKIS), (.98, KARNEOL)): b += auf_boeschung(zier(.92, .055, .05, c), w0, sl, y, .03)
        b += auf_boeschung(fries(.90, .26, 'gold'), w0, sl, 3.27, .045) + sum((auf_boeschung(fries(.92, .26, 'gold'), w0, sl, 3.27, .035).r(0, s * 90, 0) for s in (-1, 1)), M())
    b += kranz(2 * w1, 2 * w1, .30, .13, **({} if nah() else {'rundstab': False})).t(0, PH, 0) if S.art != 'qf' else block(1.25, .30, 1.25, seed, HELLS, 0, 0).t(0, PH + .15, 0); b += block(1.12, .16, 1.12, seed + 20, ST, .02, 2 if S.art == 'voll' else 0, ohne='-y').t(0, PH + .36, 0)
    b += kopf(seed + 30).t(0, PH + .42, .02); return b.m


def lappen(z0=0.):
    """Zwei Lappen des Kopftuchs über der Brust, mit dem Zierstreifen des Atlas; Goldkante unten."""
    m = M(); n = je(voll=16, pc=9, q=5, pcf=2, qf=1); t = np.linspace(0, 1, n + 1); L = spline([(.47, .92, .06), (.545, .62, .26), (.52, .28, .47), (.40, -.10, .56)], 8); ss = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; C_ = np.stack([np.interp(t * ss[-1], ss, L[:, k]) for k in range(3)], 1) + [0, 0, z0]
    q = np.linspace(-1, 1, 4 if nah() else 2); T = norm(np.gradient(C_, axis=0)); B = norm(np.cross(T, norm(A(.75, .15, 1.)[None]))); Nn = norm(np.cross(B, T)); Nn = Nn * np.sign((Nn * A(.6, .1, 1.)).sum(1))[:, None]; P = C_[:, None] + B[:, None] * (q[None, :, None] * (.155 + .035 * t)[:, None, None]) - Nn[:, None] * (q[None] ** 2)[..., None] * .05
    p = P.reshape(-1, 3); F = bau._gitter(n + 1, len(q)); N = normalen(p, F)
    if (N * np.repeat(Nn, len(q), 0)).sum() < 0: F = F[:, ::-1]; N = -N
    x = M(p, N, streif('gold', np.repeat(t * ss[-1] * .55, len(q)), np.tile((q + 1) / 2, n + 1)), np.ones_like(p), None, F); e_ = C_[-1]
    if nah(): x = x + rohr([e_ - B[-1] * .20, e_ + Nn[-1] * .03, e_ + B[-1] * .20], .030, seg(8, 5, 4), 'metall', GOLD, 1.) + sum((rohr([c_ + b_ * s * .165 - n_ * .03 for c_, b_, n_ in zip(C_, B, Nn)], .016, seg(6, 4, 3), 'metall', GOLD, 1., zu=False) for s in (-1, 1)), M())
    return x + x.sx()


def tuch(g):
    """Kopftuch: Haube im Nacken, zwei Lappen über der Brust."""
    g.ei('k', (0, .62, -.20), (.50, .56, .42), LAPIS, k=.05); g.kette('k', [(0, .30, -.16, .42), (0, .02, -.12, .46)], LAPIS, k=.10)
    for s in (-1, 1): g.kette('k', [(s * .36, .72, .02, .20), (s * .43, .36, .20, .185), (s * .38, .0, .34, .17)], LAPIS, k=.05)


def schakal(seed):
    B = '#454b7c'; g = gruppe(.05); K = lambda L, c, k=.06: g.kette('k', L, c, k=k); tuch(g); K([(0, .05, .02, .36), (0, .55, .10, .33)], B); g.ei('k', (0, .80, .16), (.335, .315, .39), B, k=.10)
    K([(0, .755, .42, .215), (0, .68, .74, .150), (0, .625, 1.00, .108)], B, .09); K([(0, .575, .46, .13), (0, .535, .78, .095), (0, .525, .96, .070)], B, .035); g.ei('k', (0, .655, 1.10), (.075, .058, .055), '#14162c', k=.015)
    for s in (-1, 1):
        K([(s * .15, .92, .38, .075), (s * .10, .84, .62, .050)], B, .05); K([(s * .20, 1.00, .06, .165), (s * .27, 1.38, -.02, .125), (s * .30, 1.80, -.04, .025)], B, .05); K([(s * .225, 1.06, .175, .070), (s * .285, 1.42, .085, .050), (s * .30, 1.66, .02, .012)], GOLD, .012)
        if S.art in ('voll', 'pc'): g.kette('k', [(s * .095, .600, .60, .020), (s * .075, .575, .95, .016)], None, k=.02, op=1)
    m = bildwerk(g, (-.80, -.25, -.75), (.80, 2.0, 1.25), .026, (40000, 5200, 1050, 300, 130), skal=.5, patina=.12, seed=seed); return m + _antlitz(.222, .845, .475, 26, .070) + lappen(-.02)


def falke(seed):
    B, D = '#3f58a0', '#171b3a'; g = gruppe(.05); K = lambda L, c, k=.06: g.kette('k', L, c, k=k); tuch(g); K([(0, .05, .02, .37), (0, .50, .10, .35)], B); g.ei('k', (0, .82, .13), (.44, .40, .47), B, k=.08)
    for s in (-1, 1) if S.art in ('voll', 'pc') else ():  K([(s * .345, .78, .40, .042), (s * .36, .60, .33, .034), (s * .33, .50, .30, .018)], D, .006); K([(s * .36, .82, .36, .036), (s * .47, .84, .12, .016)], D, .006); K([(s * .15, 1.00, .47, .055), (s * .38, .97, .26, .040)], B, .03)
    m = bildwerk(g, (-.80, -.25, -.75), (.80, 1.30, 1.0), .024, (36000, 5200, 900, 280, 120), skal=.5, patina=.08, seed=seed); m = m + _antlitz(.318, .855, .435, 42, .078) + lappen(-.02); L = spline([(0, .885, .44), (0, .875, .66), (0, .77, .83), (0, .585, .845)], je(voll=6, pc=4, q=2, pcf=1, qf=1)); m = m + rohr(L, lambda t: .165 * (1 - t) ** .75 + .008, seg(16, 11, 7, 5), 'metall', '#f0b030', 1.) + rohr(spline([(0, .73, .44), (0, .70, .62), (0, .645, .74)], je(voll=4, pc=3, q=1)), lambda t: .105 * (1 - t) ** .7 + .008, seg(12, 9, 6, 4), 'metall', '#c8871e', 1.)
    kr = dreh(spline([(.40, 1.08), (.425, 1.16), (.45, 1.42), (.40, 1.42), (.34, 1.26)], je(voll=4, pc=2, q=1)), seg(36, 18, 10), 'email', KARNEOL, .3, laengs=False) + dreh(spline([(.36, 1.12), (.345, 1.42), (.235, 1.72), (.165, 1.86), (.19, 1.95), (.13, 2.03), (0, 2.05)], je(voll=4, pc=2, q=1)), seg(32, 16, 9), 'email', CREME_, .25, laengs=False)
    return m + (kr + dreh([(.402, 1.075), (.432, 1.10), (.402, 1.135)], seg(36, 18, 10), 'metall', GOLD, 1., laengs=False)).t(0, -.02, .08) + (uraeus(.46).t(0, 1.05, .46) if nah() else M())


def _antlitz(x, y, z, w, r):
    """Augen: goldene Fassung, glühender Augapfel, dunkler Lidstrich nach außen."""
    m = M()
    for s in (-1, 1):
        au = kugel(r, seg(16, 9, 6), 'weiss', '#ffb648', sy=.62).stoff('sonne')
        if nah(): au = au + dreh([(r * 1.02, -.012), (r * 1.34, 0), (r * 1.02, .030)], seg(20, 10, 7), 'metall', GOLD, 1., laengs=False).r(90, 0, 0).s_(1, .66, 1)
        if S.art in ('voll', 'pc'): au = au + rohr(spline([(r * 1.1, .0, .01), (r * 2.2, .012, -.02), (r * 3.4, .05, -.10)], 4), lambda t: .016 * (1 - .7 * t), 5, 'weiss', '#14162c')
        m = m + (au if s > 0 else au.sx()).r(0, s * w, 0).t(s * x, y, z)
    return m


def kragen_(): return halskragen(.40, .70, .30, w0=-95, w1=95).t(0, .10, .0) if nah() else M()


@modell('Ankunftstor', 'Felsentor der Ankunft', G, stufen=2, ao=0.55, misch=0, note='Geschichteter Fels mit glühenden Rissen, zwei versunkene Pfeiler mit Schakal- und Falkenkopf, Sturz mit Hohlkehle und Flügelsonne; hinten der verstürzte Gang aus der Mine')
def ankunftstor(a):
    if not fern(): a.ausmisten = alles_behalten
    torfels(a); zahl(a, 'Fels')
    for s, kopf, neig, vor, tief in ((-1, schakal, 2.4, -1.4, .10), (1, falke, -3.4, 1.8, .24)):   # links steht er fast gerade, rechts tiefer eingesunken
        p = pfeiler(8600 + 50 * (s > 0), lambda q, k=kopf: k(q) + kragen_()); a += p.r(vor, 0, neig).r(0, -s * 7, 0).t(s * 2.24, -tief, .86)
    zahl(a, 'Pfeiler')
    # Sturz, Laibung, Hohlkehle, Flügelsonne
    a += quaderwand(5.7, .92, 2, 1.25, 8700, ['#f0d09c', '#e4bc84', '#f6dcab'], cm='#ecc890').t(0, OH, 1.02) + feld4((-1.75, OH, 1.02), (-1.75, OH, .0), (1.75, OH, .0), (1.75, OH, 1.02), 'mauer', '#c89a68', 2., 1)
    for s in (-1, 1):
        a += quaderwand(1.02, OH, 7, .8, 8702 + s, ['#e4bc84', '#d8a86c'], cm='#d8a86c', grob=True).r(0, -s * 90, 0).t(s * OW, 0, .51)
    a += hohlkehle(5.6, .44, .24, blatt=je(voll=.20, pc=.28, q=.50, pcf=.9, qf=1.4), geh=(1, 1) if nah() else (0, 0), rundstab=nah()).t(0, OH + .92, 1.0)
    if nah(): a += zier(3.2, .07, .07, GOLD).t(0, OH + .05, 1.04) + fries(3.1, .20, 'borte').t(0, OH + .20, 1.045)
    fe, so, fl, fr = fluegelsonne(3.25, 1.02, .10, n=je(voll=11, pc=8, q=5, pcf=3, qf=2)); a += (fe + fl + fr).t(0, OH + .60, 1.10); a.teil(so.t(0, OH + .60, 1.10), (0, OH + .60, 1.10), pulst(.02, 2))
    zahl(a, 'Sturz')
    # Sand: verwehte Füße, Zungen in den Gang, Hang an der linken Flanke
    a += wehe(1.7, 1.15, .62, 8801).t(-2.55, -.05, 1.55) + wehe(1.5, 1.0, .85, 8802).t(2.65, -.05, 1.35)
    if S.art != 'qf': a += wehe(1.5, 1.9, 1.15, 8803).r(0, 78, 0).t(-3.75, -.06, -.6) + wehe(1.9, 1.4, .80, 8804).r(0, -70, 0).t(3.85, -.06, -1.3) + wehe(2.6, 1.2, .65, 8805).r(0, 180, 0).t(.3, -.06, -3.35)
    if nah():
        a += wehe(1.9, 1.3, .30, 8806).t(-.5, -.03, .2) + feld4((-1.75, .015, 1.0), (1.75, .015, 1.0), (1.75, .03, -2.7), (-1.75, .03, -2.7), 'sand', '#c08a58', 1.6, je(voll=8, pc=3, q=2))
        # Versturz vor dem Spalt, gestürzter Block, Brocken an den Flanken
        for i, (x, y, z, h) in enumerate(((-1.05, .28, -1.95, (.55, .42, .50)), (1.05, .33, -2.0, (.60, .48, .48)), (.30, .16, -1.60, (.42, .28, .36)), (-.45, .72, -2.25, (.40, .32, .30)), (.75, .92, -2.3, (.38, .30, .26)), (-1.30, .14, -1.05, (.26, .20, .24)))[:je(voll=6, pc=6, q=4)]):
            k = klotz(h, 8810 + i, je(voll=16, pc=11, q=8), '#a87850', '#c89a6c', stoff='stein', schief=.3, bahn=je(voll=.5, pc=.7, q=1.1)).t(x, y, z); d = np.linalg.norm(k.P - [.1, 1.4, -2.5], axis=1); s_ = (np.exp(-(d - .5) / .55) * np.clip(.35 - k.N[:, 2], .15, 1))[:, None]; s_ = np.clip(s_, 0, .8); k.C = np.clip(k.C * .62 * (1 - s_) + lin('#ff6018') * .75 * s_, 0, 1); a += k
        a += (block(1.15, .52, .62, 8820, '#ecc48a', .03, je(voll=4, pc=2, q=1)) + inschrift(.92, .30, 8821, je(voll=7, pc=4, q=3), HELLS, LAPIS, .018).t(0, 0, .315)).r(-16, 24, 9).t(3.25, .20, 2.15)
        for i, (x, z, s_) in enumerate(((-3.55, 1.65, .40), (-1.55, 1.95, .17), (1.62, 2.05, .14), (3.95, .55, .42), (-4.05, .75, .28))[:je(voll=5, pc=5, q=3)]): a += wackerstein(s_, 8830 + i, flach=.62).t(x, -.04, z)
        gras(a, [(-3.15, .30, 2.0), (3.75, .22, 1.75)], .5, 8840, je(voll=16, pc=11, q=6), DUERR, .016)
        # Leben: Funken steigen aus dem Gang, Sand rieselt vom Sturz
        g = rng(8850)
        for i in range(3): p = A([-.7, .2, .75][i], .55, -1.6 + .35 * i); a.teil(sum((kristall(.016, .045, 4, 'flamme', '#ffb040').t(*(p + g.uniform(-.4, .4, 3) * [1, 1.4, .6])) for _ in range(je(voll=9, pc=7, q=4))), M()), tuple(p), Motion('funken', bob=1.25, bob_c=4, smax=1., ph=i / 3))
        for i in range(3): p = A(1.18, OH - .02, 1.02); a.teil(sum((kristall(.011, .11, 3, 'flamme', '#f0d0a0').t(*(p + g.uniform(-1, 1, 3) * [.05, .55, .04] - [0, .55, 0])) for _ in range(je(voll=16, pc=10, q=5))), M()), tuple(p), Motion('tropfen', bob=1.55, bob_c=9, smin=.9, ph=i / 3))
        a += wehe(.42, .36, .16, 8860).t(1.18, -.02, 1.05)
    zahl(a, 'Rest')
    for attr in ('fest',): setattr(a, attr, getattr(a, attr).r(0, 180, 0))
    for t in a.teile: t['m'] = t['m'].r(0, 180, 0); p = t['pivot']; t['pivot'] = np.array([-p[0], p[1], -p[2]])

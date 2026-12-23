"""Handschuhe des Spielers: Lederhandschuh mit Stulpe, Handrückenplatte, Knöchelkappen und Runenadern; Ärmel in den Farben der Verkleidung.
Haltungen (Ruhe, Offen, Stab, Flasche, Faust, Zeigen, Buch, Zwicken) sind eigene Bewegungen, zwischen denen das Spiel überblendet."""
import json, os
from stabteile import *
from s_holz import ri
from s_elemente import y3
import handpose as hp, bau, stage
from stabbau import qm, qa
LED, LED2, NAHT = '#b8763e', '#7c4a28', '#fff0c8'; TUCH, ZIER, FUTTER = '#ff00ff', '#ff0000', '#0000ff'   # Schlüsselfarben: das Spiel setzt Stoff, Borte und Futter der Verkleidung ein
NAMEN = ('Daumen', 'Zeige', 'Mittel', 'Ring', 'Klein')


def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def kegel(P, a, b, ra, rb, st=(1, 1, 1)): a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); q = (P - a - t[:, None] * d) / np.asarray(st, float); return (np.linalg.norm(q, axis=1) - (ra + (rb - ra) * t)) * min(1, *st)
def fingerfeld(P, n):
    X = hp.punkte(n); r = hp.DR if n == 'Daumen' else hp.FINGER[n][2]; d = None; st = (1, 1, .94)
    for i in range(3): e = kegel(P, X[i], X[i + 1] - (X[i + 1] - X[i]) * (.08 if i == 2 else 0), r[i], r[i + 1], st); d = e if d is None else smin(d, e, .035)
    for i in (1, 2):   # Gelenkpolster oben, Beugefalten unten
        t = (X[i + 1] - X[i - 1]) / np.linalg.norm(X[i + 1] - X[i - 1]); s = (P - X[i]) @ t; b = hp.achsen(n)[0][i]; o = np.cross(b, t); u = (P - X[i]) @ o; d = smin(d, np.linalg.norm((P - X[i] + o * r[i] * .36) * [1, 1, 1], axis=1) - r[i] * .70, .05)
        for v in (-.022, .022): d = d + .0055 * np.exp(-((s - v) / .008) ** 2) * np.clip(u / r[i] + .35, 0, 1)
        d = d - .006 * np.exp(-(s / .030) ** 2) * np.clip(-u / r[i], 0, 1)
    return d
def handfeld(P):
    d = kegel(P, (.0, -.60, .0), (.02, .00, .01), .185, .172, (1.18, 1, .84)); d = smin(d, kegel(P, (.02, .02, .01), (.03, .22, .0), .172, .20, (1.28, 1, .74)), .10); d = smin(d, kegel(P, (.04, .30, .0), (.02, .70, -.02), .235, .245, (1.42, 1, .54)), .10)
    for n in NAMEN[1:]: X = hp.punkte(n); r = hp.FINGER[n][2][0]; d = smin(d, kegel(P, (X[0][0] * .55 + .02, .20, .0), X[0], r * .95, r * 1.02), .06); d = smin(d, np.linalg.norm(P - X[0] - [0, -.01, -.030], axis=1) - r * .86, .05)
    d = smin(d, kegel(P, (.12, .14, .07), (.30, .36, .10), .135, .125), .09); d = smin(d, kegel(P, (-.20, .16, .05), (-.23, .50, .035), .115, .105), .08)   # Daumen- und Kleinfingerballen
    d = d + .030 * np.exp(-(((P[:, 0] - .02) / .13) ** 2 + ((P[:, 1] - .44) / .17) ** 2)) * np.clip(P[:, 2] / .08, 0, 1)   # Handmulde
    for a, b in (((.31, .30), (.02, .74)), ((-.30, .56), (.16, .66)), ((.08, .12), (.10, .60))): A, B = np.array([*a, 0]), np.array([*b, 0]); D = B - A; t = np.clip(((P - A) @ D) / (D @ D), 0, 1); q = np.linalg.norm((P - A - t[:, None] * D)[:, :2], axis=1); d = d + .010 * np.exp(-(q / .012) ** 2) * np.clip(P[:, 2] / .06, 0, 1)
    F = [fingerfeld(P, n) for n in NAMEN]; f = F[1]
    for q in F[2:]: f = np.minimum(f, q) if False else smin(f, q, .016)
    d = smin(d, f, .055); d = smin(d, F[0], .075); return d - .0022 * np.sin(P[:, 0] * 31 + 5 * np.sin(P[:, 1] * 9)) * np.sin(P[:, 1] * 27 + 4 * np.sin(P[:, 2] * 13))


def gewicht(P, B, nur=None):
    """Gewichte: je Finger entlang der Glieder, Handteller fest am Handgelenk."""
    k = {n: i for i, n in enumerate(B)}; W = np.zeros((len(P), len(B))); D = []; X = {n: hp.punkte(n) for n in NAMEN}
    for n in NAMEN: r = hp.DR if n == 'Daumen' else hp.FINGER[n][2]; D.append(np.min([kegel(P, X[n][i], X[n][i + 1], r[i], r[i + 1]) for i in range(3)], 0))
    D = np.array(D).T; g = np.exp(-np.clip(D - D.min(1, keepdims=True), 0, 1) / .016); g = g if nur is None else np.eye(5)[NAMEN.index(nur)][None] * np.ones((len(P), 1)); g /= g.sum(1, keepdims=True)
    for j, n in enumerate(NAMEN):
        x = X[n]; ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); w = []
        for i in range(3): t = x[i + 1] - x[max(0, i - 1)] if i else x[1] - x[0]; t = t / np.linalg.norm(t); b = (.085, .060, .050)[i] * (1.5 if n == 'Daumen' and i == 0 else 1); w.append(ss(-b, b, (P - x[i]) @ t))
        nah = np.clip(1 - (D[:, j] - .02) / .16, 0, 1) if n == 'Daumen' else 1; w0, w1, w2 = w[0] * nah, w[1] * w[0] * nah, w[2] * w[1] * w[0] * nah; W[:, k[n + '1']] += g[:, j] * (w0 - w1); W[:, k[n + '2']] += g[:, j] * (w1 - w2); W[:, k[n + '3']] += g[:, j] * w2; W[:, k['Hand']] += g[:, j] * (1 - w0)
    a = np.clip((.16 - P[:, 1]) / .34, 0, 1); a = a * a * (3 - 2 * a); W[:, k['Arm']] = W[:, k['Hand']] * a; W[:, k['Hand']] *= 1 - a; return W


def netz(f, lo, hi, vox, stoff, c, tris, g=0.0, fein=.004):
    """Netz aus einem Feld mit Normalen aus dem Feld selbst, damit Falten auch bei wenigen Dreiecken rund bleiben."""
    m = bau.sdfteil(f, lo, hi, vox, stoff, None, tris, .20, g, leicht=1.0); E = np.eye(3) * fein; N = np.stack([f(m.P + e) - f(m.P - e) for e in E], 1); m.N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); m.C = np.ones((len(m.P), 3)) * bau.lin(c); return m


def auflegen(feld, x, y, seite=-1, h=.0):
    """Punkt der Handoberfläche über (x, y): Handrücken seite=-1, Handfläche +1."""
    x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float)); z = np.full(len(x), .60 * seite)
    for _ in range(60): z = z - seite * np.clip(feld(np.stack([x, y, z], 1)), -.05, .08) * .8
    return np.stack([x, y, z + seite * h], 1)


ROB = [(-.06, .405, .355), (-.30, .378, .330), (-.70, .345, .305), (-1.30, .345, .310), (-1.90, .370, .335), (-2.40, .400, .365)]
def hand(a, s):
    a.nur = list(POSEN); f = handfeld; a.kn('Hand', (0, 0, 0)); a.kn('Arm', (0, 0, 0), 'Stab'); a.kn('Saum1', (0, -.10, 0), 'Arm'); a.kn('Saum2', (0, -.50, 0), 'Arm')
    for n in NAMEN:
        X = hp.punkte(n)
        for i in range(3): a.kn(f'{n}{i + 1}', X[i], 'Hand' if i == 0 else f'{n}{i}')
    kn = ['Hand', 'Arm'] + [f'{n}{i}' for n in NAMEN for i in (1, 2, 3)]; W = (kn, lambda P: gewicht(P, kn))
    m = netz(f, (-.60, -.62, -.30), (.84, 1.66, .42), je(voll=.0135, pc=.0150, q=.024), 'leder', LED, je(voll=60000, pc=17000, q=2600), .12); P = m.P
    # dunkle Griffflächen, helle Knöchel, abgenutzte Kuppen
    for n in NAMEN: X = hp.punkte(n); d = np.linalg.norm(P - X[3], axis=1); m.C = np.where((d < .13)[:, None], bau.lin(LED2) * (.9 + .2 * np.clip(d / .13, 0, 1))[:, None], m.C)
    fl = np.clip((P[:, 2] - .05) / .07, 0, 1) * np.clip((P[:, 1] - .05) / .1, 0, 1); m.C = m.C * (1 - .30 * fl)[:, None]; a.teil(m, W)
    # Nähte: Stiche an den Fingerseiten und um den Daumenansatz
    def stiche(pf, k, c=NAHT):
        if S.art == 'q': return
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pf, axis=0), axis=1))]; t = np.arange(.012, L[-1] - .02, .034 if S.art == 'voll' else .042); A, B = [np.stack([np.interp(t + o, L, pf[:, j]) for j in range(3)], 1) for o in (0, .020)]; a.teil(sum(rohr([p, (p + q) / 2 + norm((p + q) / 2 - (0, .4, 0)) * .002, q], .0042, 4 / S.q, 'weiss', c) for p, q in zip(A, B)), k)
    for n in NAMEN[1:]:
        X = hp.punkte(n); r = hp.FINGER[n][2]
        for sd in (1, -1):
            T = np.linspace(.10, .97, 40); o = np.array([sd, 0, -.25]) / np.hypot(1, .25)
            for i in range(3): Q = X[i] + (X[i + 1] - X[i]) * T[(T > (.42 if i == 0 else .1))][:, None]; q = Q + o * .2; [q.__isub__(o * np.clip(fingerfeld(q, n), -.05, .05)[:, None]) for _ in range(16)]; stiche(q + o * .002, (kn, lambda P, n=n: gewicht(P, kn, n)))
    # Knöchelkappen und Fingerreife aus Metall, je am richtigen Glied
    for j, n in enumerate(NAMEN[1:]):
        X = hp.punkte(n); r = hp.FINGER[n][2]; d = (X[1] - X[0]) / np.linalg.norm(X[1] - X[0]); R = np.stack([np.cross(d, [0, 0, 1]), d, [0, 0, 1]], 1)
        kp = me(dreh(spline([(0, .052), (.034, .046), (.062, .026), (.074, .004), (.080, -.012)], je(voll=5, pc=3, q=1)), je(voll=30, pc=22, q=14) / S.q, 'metall', GO).r(-90, 0, 0).s_(1.0, 1.15, 1), GO) + me(torus(.076, .0085, je(voll=30, pc=22, q=12), 7, stoff='metall', c=GO).r(90, 0, 0).s_(1, 1.15, 1).t(0, 0, .010), GO) + me(dorn(kurve([(0, 0, -.040), (0, .030, -.066), (0, .085, -.075)]), .020, .003, 7, 'metall', (GO, GO), 3, rille=0), GO); p = auflegen(f, X[0][0], X[0][1] - .005, -1, -.022)[0]; a.teil(kp.mat(R) .t(*p), f'{n}1' if False else (['Hand', f'{n}1'], lambda P: np.full((len(P), 2), .5)))
        for i, (t0, br) in enumerate(((.56, .092), (.50, .046))):
            if S.art == 'q' and i: continue
            c = X[i] + (X[i + 1] - X[i]) * t0; rr = r[i] + (r[i + 1] - r[i]) * t0; h = br / 2; g_ = me(dreh(spline([(rr + .004, -h), (rr + .014, -h + .005), (rr + .009, -h + .014), (rr + .009, h - .014), (rr + .014, h - .005), (rr + .004, h)], je(voll=3, pc=2, q=1)), je(voll=34, pc=24, q=12) / S.q, 'metall', GO if i == 0 else SI).s_(1, 1, .95), GO)
            if i == 0: g_ = g_ + setz(brillant(.026, 7, ('#1a3ac8', '#a8d0ff'), j, tief=.12), (0, 0, -rr - .012), (0, 0, -1)) + sum(me(kugel(.007, 7, 'metall', GO).t(np.sin(w) * (rr + .013), y, -np.cos(w) * (rr + .013) * .95), GO) for w in np.arange(-2, 3) * .42 for y in ((-.022, .022) if w else ()))
            a.teil(g_.mat(R).t(*c), f'{n}{i + 1}')
    X = hp.punkte('Daumen'); d = norm(X[2] - X[1]); B = hp.achsen('Daumen')[0][1]; R = np.stack([B, d, np.cross(B, d)], 1); rr = .114; a.teil((me(dreh(spline([(rr, -.045), (rr + .014, -.036), (rr + .008, -.018), (rr + .008, .018), (rr + .014, .036), (rr, .045)], 2), 26, 'metall', GO), GO) + sum(me(kugel(.008, 7, 'metall', GO).t(np.cos(w) * (rr + .010), 0, np.sin(w) * (rr + .010)), GO) for w in np.arange(12) * TAU / 12)).mat(R).t(*(X[1] * .45 + X[2] * .55)), 'Daumen2')
    # Handrückenplatte: gewölbter Schild mit Runenkreis und Herzstein
    sch = spline([(0, .30, 0), (.115, .235, 0), (.150, .10, 0), (.120, -.06, 0), (0, -.24, 0), (-.120, -.06, 0), (-.150, .10, 0), (-.115, .235, 0), (0, .30, 0)], je(voll=6, pc=4, q=2))[:-1, :2]; sch[:, 0] *= 1.12; mx, my = .01, .42
    def drauf(m, h):   # flaches Teil (x-y, z nach außen) auf den Handrücken wölben
        p = m.P.copy(); u = np.clip(p[:, 0], -.2, .2); q = auflegen(f, mx + p[:, 0], my + p[:, 1], -1); gl_ = -.158 + .42 * u ** 2 + .05 * (p[:, 1]) ** 2; m.P = np.stack([mx + p[:, 0], my + p[:, 1], np.minimum(q[:, 2] * .35 + gl_ * .65, gl_ + .02) - p[:, 2] - h], 1); return M(m.P, bau.normalen(m.P, m.F[:, ::-1], None) if False else m.N * [1, 1, -1], m.U, m.C, m.G, m.F[:, ::-1], m.K)
    pl = me(platte(sch, .022, .007, 'metall', GO), GO) + gl(platte(sch * .84, .012, .004, 'metall', '#3a4a78'), .85).t(0, 0, .012) + sum(me(kugel(.0125, 10, 'metall', GO).t(*(sch[i] * .92), .015), GO) for i in range(0, len(sch), max(1, len(sch) // 16))); t = np.linspace(0, TAU, je(voll=44, pc=32, q=14) + 1)[:-1]
    pl = pl + me(rohr(np.stack([np.cos(t) * .078, np.sin(t) * .078 + .06, 0 * t + .024], 1), .0065, 6, 'metall', GO, geschlossen=True), GO) + sum(me(platte([(-.012, 0), (.012, 0), (0, .060 if i % 2 else .085)], .010, .003, 'metall', GO).r(0, 0, i * 45).t(-np.sin(i * TAU / 8) * .082, np.cos(i * TAU / 8) * .082 + .06, .018), GO) for i in RUND_(8)); a.teil(drauf(pl, .0), 'Hand')
    ku = a.kn('Stein', (mx, my + .06, -.205), 'Hand', dreh=((0, 0, 1), .08, .2, .4, 1)); a.teil((brillant(.056, 9, ('#1030c0', '#a0d0ff'), 5, tief=.10).r(90, 0, 0) if False else setz(brillant(.058, 9, ('#1030c0', '#a0d0ff'), 5, tief=.10), (0, 0, 0), (0, 0, -1))).t(mx, my + .06, -.185), ku)
    a.teil(schein((mx, my + .06, -.225), .16, '#6aa8ff', (0, 0, -1)), 'Hand')
    # Runenadern vom Stein zu den Knöcheln und Rune am Schildfuß
    for n in NAMEN[1:]: X = hp.punkte(n); P0 = np.array([(mx + X[0][0] * .32, my + .15), (X[0][0] * .75, .66), (X[0][0], X[0][1] - .09)]); q = kurve([(*p, 0) for p in P0], je(voll=8, pc=6, q=3)); q = auflegen(f, q[:, 0], q[:, 1], -1, .004); a.teil(rohr(q, .0085, je(voll=6, pc=5, q=3) / S.q, 'weiss', '#6ab0ff').stoff('leucht'), 'Hand')
    a.teil(drauf(rune('raute', .075, .0075, '#8ac4ff').t(0, -.085, .022), .0), 'Hand')
    # Stulpe: Metallreif, Riemen mit Schnalle
    ov = lambda m: m.s_(1.16, 1, .86); a.teil((ov(me(ringe(-.02, .226, .016, .022, GO, art='kordel'), GO) + gl(dreh(spline([(.232, -.105), (.246, -.10), (.248, -.075), (.248, -.055), (.246, -.040), (.232, -.035)], 2), 44, 'leder', '#3a2418'), .25) + sum(me(kugel(.0095, 8, 'metall', GO).t(*ri(w, .250, -.070)), GO) for w in np.arange(16) * TAU / 16)) + (me(torus(.050, .0095, 4 if S.art == 'q' else 24, 7, stoff='metall', c=GO).r(90, 0, 0).s_(1.0, .85, 1), GO) + me(rohr([(-.05, 0, .008), (.045, 0, .012)], .007, 6, 'metall', GO), GO)).t(0, -.070, -.222)).t(.012, .045, 0), (['Hand', 'Arm'], lambda P: (lambda q: np.stack([1 - q, q], 1))((lambda q: q * q * (3 - 2 * q))(np.clip((.16 - P[:, 1]) / .34, 0, 1)))))
    aermel(a)


def RUND_(n): return range(je(voll=n, pc=n, q=max(3, n // 2)))


def aermel(a):
    """Weiter Robenärmel mit Falten, Umschlag und Borte. Drei Knochen: Arm, zwei nachschwingende Säume."""
    A = ['Arm', 'Saum1', 'Saum2']; nu, nv = je(voll=130, pc=72, q=26), je(voll=70, pc=28, q=9); pr = spline([(r, y, z) for y, r, z in ROB], 12); yy, rr, zz = pr[:, 1][::-1], pr[:, 0][::-1], pr[:, 2][::-1]
    W = (A, lambda P: (lambda s1, s2: np.stack([1 - np.maximum(s1, s2), np.where(s1 >= s2, s1, 0), np.where(s1 < s2, s2, 0)], 1))(np.clip((P[:, 1] + .55) / .42, 0, 1) * .85, np.clip(1 - np.abs(P[:, 1] + .75) / .55, 0, 1) * .45))
    def form(u, y, d=0.0): w = u * TAU; r, z = np.interp(y, yy, rr), np.interp(y, yy, zz); k = np.clip((-y - .02) / .5, 0, 1); fa = 1 + .10 * k * (np.sin(7 * w + 1.3 * np.sin(y * 3.1)) * .6 + .4 * np.sin(11 * w + 2 * y) + .5 * np.sin(y * 9 + 2 * np.sin(2 * w)) * np.clip((-y - .5), 0, 1)); f = fa * r + d; return np.stack([np.cos(w) * f, y, np.sin(w) * (fa * z + d)], -1)
    m = flaeche(lambda u, v: form(u, -2.40 + 2.32 * v), nu / S.q, nv / S.q, 'samt', TUCH, dick=.012, beid=True, skal=.28); a.teil(m, W)
    m = flaeche(lambda u, v: form(u, -.75 + .67 * v, -.024 - .06 * (1 - v)), nu / S.q, 5 / S.q, 'samt', FUTTER, dick=.004, beid=True, skal=.28); a.teil(m, W)
    # Umschlag, zwei Borten, Runenband, Quastenkante
    um = flaeche(lambda u, v: form(u, -.32 + .24 * v, .024 + .014 * np.sin(v * np.pi)), nu / S.q, je(voll=10, pc=7, q=3) / S.q, 'samt', ZIER, dick=.012, beid=True, skal=.28); a.teil(um, W)
    t = np.linspace(0, 1, je(voll=121, pc=81, q=33))[:-1]
    for y, d, r in ((-.075, .020, .0135), (-.315, .032, .0125), (-.365, .018, .008)): a.teil(me(rohr(form(t, np.full(len(t), y), d), r, je(voll=7, pc=6, q=4) / S.q, 'metall', GO, geschlossen=True), GO), W)
    for i in range(je(voll=16, pc=16, q=8)): w = (i + .5) / je(voll=16, pc=16, q=8); p = form(np.array([w]), np.array([-.195]), .050)[0]; n = norm(p * [1, 0, 1]); R = np.stack([np.cross([0, 1, 0], n), [0, 1, 0], n], 1); g_ = rune(['raute', 'keil', 'gamma', 'sanduhr'][i % 4], .085, .0075, '#ffd880'); a.teil(g_.mat(R).t(*p), W)
    for i in range(je(voll=40, pc=30, q=0)): p = form(np.array([i / je(voll=40, pc=30, q=1)]), np.array([-.315]), .042)[0]; a.teil(me(kugel(.012, 8, 'metall', GO).t(*p), GO), W)


POSEN = ('Ruhe', 'Offen', 'Stab', 'Flasche', 'Faust', 'Zeigen', 'Buch', 'Zwicken')
def bewegungen(s, voll=False):
    """Je Haltung eine ruhige Schleife: die Finger atmen, der Zeigefinger tippt ab und zu, der Ärmel schwingt."""
    H = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'handposen.json'))); out = {}
    for nm in POSEN:
        T = 4.0; n = 33; p = np.linspace(0, 1, n); C = {}; fest = nm in ('Stab', 'Flasche', 'Faust', 'Zwicken'); li = .35 if fest else 1.0
        for j, f in enumerate(NAMEN):
            w = np.radians(H[nm][f]); L = [[] for _ in range(3)]
            for q in p: b = np.radians(li * (3.2 * np.sin(TAU * (q - .07 * j)) + (0 if fest else 1.8 * np.sin(TAU * (2 * q + .13 * j))))); d = w.copy(); d[1] += b * .5; d[2] += b * .7; d[3] += b * .5; [L[i].append(quat(R)) for i, R in enumerate(hp.drehungen(f, d))]
            for i in range(3): C[f'{f}{i + 1}'] = (np.array(L[i]), np.zeros((n, 3)), np.ones((n, 3)))
        for k, g, ph in (('Saum1', 2.0, .1), ('Saum2', 1.4, .35)): C[k] = (qm(qa((1, 0, 0), g * np.sin(TAU * (p + ph))), qa((0, 0, 1), g * .7 * np.sin(TAU * (2 * p + ph)))), np.zeros((n, 3)), np.ones((n, 3)) + .008 * np.sin(TAU * (p + ph))[:, None])
        out[nm] = (p * T, C)
    return out
def quat(R): from scipy.spatial.transform import Rotation as Ro; return Ro.from_matrix(R).as_quat()


def spiegeln(a):
    """Rechte Hand → linke Hand: x-Achse umkehren."""
    for q in a.netze:
        m, w = q; m.P = m.P * [-1, 1, 1]; m.N = m.N * [-1, 1, 1]; m.F = m.F[:, ::-1]
        if not isinstance(w, str): q[1] = (w[0], lambda P, f=w[1]: f(P * [-1, 1, 1]))
    for k in a.P: a.P[k] = a.P[k] * [-1, 1, 1]
    alt = a.clips
    def neu(voll=False):
        C = alt(voll)
        for t, c in C.values():
            for k in c: R, X, Z = c[k]; c[k] = (R * [1, -1, -1, 1], X * [-1, 1, 1], Z)
        return C
    a.clips = neu


def _anlegen(n, titel, s):
    @stab(n, titel, '#6ab0ff', art='Handschuh', note='Lederhandschuh mit Handrückenplatte, Knöchelkappen und Runenadern, dazu ein weiter Robenärmel. Acht Haltungen, die ineinander übergehen.')
    def _(a):
        hand(a, s); a.clips = lambda voll=False: bewegungen(a, voll)
        if s < 0: spiegeln(a)
_anlegen('Hand_R', 'Rechter Handschuh', 1); _anlegen('Hand_L', 'Linker Handschuh', -1)

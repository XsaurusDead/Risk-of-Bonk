"""Baukasten der neuen Frostbauten: Rundholz- und Blockwände, Schneedächer, Schiffsrumpf, Runensteine, Felle, Seile mit Wimpeln, Eishaut."""
import grund, bau
LA = grund.leihen('m_lager'); L2 = grund.leihen('m_lager2'); BU = grund.leihen('m_burg'); EI_ = grund.leihen('m_eis'); SI = grund.leihen('m_siegel'); GB = grund.leihen('m_siegel_gebein')
from m_lager import *
from m_lager import _dreh, _netz, _kipp
from m_siegel import rune, rautenstein, RUNE, LETTER, doppelkristall, funken
from m_siegel_gebein import formteil, knochenton, schneepolster, ausschnitt, zahn, horn, kette_, KN, HORN, D
from m_eis import eisblock, saeuleneis, klotz, wehe as _wehe, EISFELS, KLAR
from m_burg import fahne, stange
G = 'Frostbauten'; RD = '#b89080'; RH = '#f4d0a4'; WARM = '#ffc878'
def A3(*v): return np.asarray(v[0] if len(v) == 1 else v, float)
def rng(s): return np.random.default_rng(s)
def pc_(): return S.art in ('voll', 'pc')
def alles_behalten(*a, **k): return None


def rund_h(p, q, r=.14, c=RD, seed=1, n=None, enden=True):
    """Rundholz, sparsam: Mantel mit Rinde, an beiden Enden Jahresringe."""
    p, q = A3(*p), A3(*q)
    if S.art == 'voll' or (S.art == 'pc' and r > .10): return stamm_(p, q, r, c, seed, n or je(voll=16, pc=13), RH)
    k = je(pc=9, q=7, pcf=5, qf=4); d = norm(q - p); m = rohr([p, q], r, k / max(S.q, 1e-6), 'rinde', c, zu=False)
    if not enden or fern(): return m + (_kappe(p, -d, r, k) + _kappe(q, d, r, k) if enden else M())
    return m + _kappe(p, -d, r * .99, k) + _kappe(q, d, r * .99, k)


def _kappe(p, n, r, k, c=RH):
    w = np.linspace(0, TAU, k + 1)[:-1]; B = _dreh(n); P = np.vstack([[p], p + (np.c_[np.cos(w), np.sin(w), 0 * w] * r) @ B.T]); F = np.array([(0, 1 + i, 1 + (i + 1) % k) for i in range(k)]); f = np.cross(P[1] - P[0], P[2] - P[0]) @ n; F = F if f > 0 else F[:, ::-1]
    return M(P, np.tile(n, (k + 1, 1)), uv('eiche', np.r_[0, np.cos(w)] * r, np.r_[0, np.sin(w)] * r + .06, .2, .5), np.vstack([lin('#e0b080'), np.tile(lin(c), (k, 1))]), None, F)


def blockwand(L, h, r=.15, tueren=(), seed=1, ueber=.34, versatz=0, giebel=None, c=(RD, '#a88070', '#c49c88'), dicht='#8c7466', fug=True):
    """Wand aus liegenden Stämmen entlang x (Mitte 0), Achse bei z = 0. tueren = [(x0, x1, y0, y1)] Öffnungen. versatz: halbe Lage höher (Eckverband).
    giebel(y) → halbe Länge über h hinaus (für den Dreiecksgiebel). Liefert auch die Dichtung zwischen den Stämmen."""
    m = M(); dy = r * 1.86; g = rng(seed); n = int(np.ceil((h + (giebel[1] if giebel else 0)) / dy)); s0 = L / 2 + ueber
    for i in range(n):
        y = r * .9 + dy * (i + .5 * versatz); hl = s0 + g.uniform(-.05, .05)
        if y > h + r * .4:
            if not giebel: break
            hl = giebel[0](y + r * .5)
            if hl < .25: break
        X = [(-hl, hl)]
        for x0, x1, y0, y1 in tueren:
            if y0 - r * .5 < y < y1 + r * .5: X = [t for a_, b_ in X for t in (((a_, min(b_, x0)) if a_ < x0 else None), ((max(a_, x1), b_) if b_ > x1 else None)) if t and t[1] - t[0] > .08]
        for a_, b_ in X: m = m + rund_h((a_, y, 0), (b_, y, 0), r * g.uniform(.95, 1.05), c[i % len(c)], seed * 31 + i * 3 + int(a_ > 0))
    if fug:   # Moos und Lehm in den Fugen: geschlossene Fläche in der Achse
        Q = [(-L / 2, L / 2, 0, h)]
        for x0, x1, y0, y1 in tueren: Q = [t for a_, b_, u, o in Q for t in ((a_, min(b_, x0), u, o), (max(a_, x1), b_, u, o), (max(a_, x0), min(b_, x1), u, min(o, y0)), (max(a_, x0), min(b_, x1), max(u, y1), o)) if t[1] - t[0] > .02 and t[3] - t[2] > .02]
        for a_, b_, u, o in Q: m = m + _quader_(b_ - a_, o - u, r * .7, dicht).t((a_ + b_) / 2, (u + o) / 2, 0)
        if giebel: y = np.linspace(h - .02, h + giebel[1] - .06, 5); H = [giebel[0](q) for q in y]; f = np.array([(-H[0], y[0]), (H[0], y[0]), (max(.02, H[-1]), y[-1]), (-max(.02, H[-1]), y[-1])]); m = m + platte(f, r * .35, 0, 'erde', dicht, unten=False) + platte(f, r * .35, 0, 'erde', dicht, unten=False).r(0, 180, 0)
    return m


def _quader_(x, y, z, c, stoff='erde'): return quader(x, y, z, stoff, 0, None, c, tl=99, skal=.3)


def dachbretter(b, l, n, seed=1, c=(HOLZ_D, HOLZ, '#7c5c50'), d=.05):
    """Dachfläche b (x) × l (−z hangab … liegend, Oberseite +y, First bei z = 0, Traufe bei z = +l) aus Brettern in Gefällerichtung."""
    g = rng(seed); m = M(); n = max(3, int(n)); w = b / n
    for i in range(n): m = m + quader(w - .012, d * g.uniform(.85, 1.15), l + g.uniform(-.06, .08), 'eiche', .008 if pc_() else 0, 2, c[int(g.integers(len(c)))], tl=je(voll=.3, pc=.9, q=9)).t(-b / 2 + w * (i + .5), -d / 2, l / 2)
    return m


def satteldach(a, b, tief, first, neig, seed=1, schnee=.26, latten=9, zapf=26, offen=None):
    """Satteldach, First entlang x auf Höhe first, Neigung in Grad, tief = waagrechte Weite First–Traufe. Bretter, Sparren, dicke Schneelast, Zapfen."""
    l = tief / np.cos(np.radians(neig))
    for s in (1, -1):
        d = lambda m: m.r(neig, 0, 0).t(0, first, 0) if s > 0 else m.r(neig, 0, 0).t(0, first, 0).r(0, 180, 0)
        a += d(dachbretter(b, l, je(voll=latten * 2, pc=latten * 1.6, q=latten * .8, pcf=4, qf=3), seed + s))
        a += d(decke(b - .06, l - .10, schnee, seed + 3 + s, .09, .10, 26, 16, wild=.35).t(0, .0, l / 2 + .02))
        if nah():
            for x in np.linspace(-b / 2 + .18, b / 2 - .18, je(voll=7, pc=6, q=3)): a += d(quader(.10, .13, l - .10, 'eiche', .012 if pc_() else 0, 2, HOLZ_D, tl=.6).t(x, -.115, l / 2))
            a += d(quader(b + .02, .11, .05, 'eiche', .01 if pc_() else 0, 0, HOLZ, tl=.5).t(0, -.05, l + .01)); q = d(M() + quader(.01, .01, .01).t(0, -.09, l + .03)).P.mean(0); a += zapfenreihe((-b / 2 + .1, q[1], q[2]), (b / 2 - .1, q[1], q[2]), je(voll=zapf, pc=zapf, q=zapf // 2), (.10, .55), .035, seed + 9 + s)
    a += rund_h((-b / 2 - .12, first - .10, 0), (b / 2 + .12, first - .10, 0), .11, HOLZ_D, seed + 20); a += schneelauf([(x, first + .02, 0) for x in np.linspace(-b / 2 + .02, b / 2 - .02, je(voll=12, pc=9, q=6, pcf=4, qf=3))], .46, .24, seed + 21, 2, .18, .04)


def schild(r=.42, F=(ROT, CR), seed=1, stoss='#c8ccdc', teile=4):
    """Rundschild, Vorderseite +z: bemalte Felder, Eisenrand, Buckel, Nieten."""
    n = je(voll=32, pc=20, q=12, pcf=8, qf=6); m = dreh([(r * .98, 0), (r * .9, .025), (r * .3, .045), (0, .048)], n / max(S.q, 1e-6), 'eiche', '#ffffff', laengs=False, hohl=False); w = np.arctan2(m.P[:, 0], m.P[:, 2]); k = (np.floor((w + .001) / TAU * teile + 1e-6).astype(int) % 2)[:, None]
    if nah(): m = kanten(m); fw = np.arctan2(m.P[m.F].mean(1)[:, 0], m.P[m.F].mean(1)[:, 2]); q = np.zeros(len(m.P), int); q[m.F.ravel()] = np.repeat(np.floor(fw / TAU * teile + 1e-6).astype(int) % 2, 3); k = q[:, None]
    m.C = np.clip(m.C * np.where(k == 0, lin(F[0]), lin(F[1])), 0, 1); m = m + dreh([(r * .97, -.012), (r * 1.03, .0), (r * 1.03, .022), (r * .93, .034)], n / max(S.q, 1e-6), 'metall', stoss, .8, laengs=False)
    m = m + dreh([(r * .27, .04), (r * .24, .055), (r * .17, .10), (0, .125)], je(voll=20, pc=12, q=8, pcf=5, qf=4) / max(S.q, 1e-6), 'metall', stoss, .9, laengs=False)
    if pc_(): m = m + sum((kugel(.014, 7 / S.q, 'metall', '#fff0c0', 1.).t(np.cos(i * TAU / 8) * r * .78, .036, np.sin(i * TAU / 8) * r * .78) for i in range(8)), M())
    return m.r(90, 0, 0)


def menhir(h, b, d, seed, zeichen=(), c=FELS, g=1, schnee=True, glyph=.34, licht=CYAN):
    """Aufrecht stehender Runenstein, Fuß bei y = −0,3: gebrochener Fels mit Schneekappe; vorn (+z) eine Spalte leuchtender Runen (extra zurückgegeben)."""
    m = klotz((b / 2, (h + .3) / 2, d / 2), seed, je(voll=16, pc=14, q=10, pcf=7, qf=6), c[0], c[1], stoff='stein', schief=.10, schnitt=(.80, .96), fase=.05, hell=.35, g=g).t(0, (h + .3) / 2 - .3, 0)
    if schnee: o_ = m.P[:, 1].max(); q = m.P[m.P[:, 1] > o_ - .22]; e = np.maximum(np.ptp(q, axis=0) / 2, .12); m = m + rundhaube(e[0] * 1.02, .15, seed + 1, .02, .06, je(voll=26, pc=18, q=10, pcf=6, qf=5), je(voll=5, pc=4, q=3, pcf=2, qf=2), oval=1.0).s_(1, 1, e[2] / e[0]).t((q[:, 0].max() + q[:, 0].min()) / 2, o_ - .12, (q[:, 2].max() + q[:, 2].min()) / 2)
    if fern() or not zeichen: return m, M()
    f = max((m.P[(np.abs(m.P[:, 0]) < b * .30) & (m.P[:, 1] > h * .2) & (m.P[:, 1] < h * .8)][:, 2]).max(), d * .36); n = len(zeichen); y0 = h * .82; R = M()
    m = m + platte(np.array([(-glyph * .62, y0 - n * glyph * 1.16), (glyph * .62, y0 - n * glyph * 1.16), (glyph * .62, y0), (0, y0 + glyph * .5), (-glyph * .62, y0)]), .30, .012 if pc_() else 0, 'stein', c[1], unten=False).t(0, 0, f - .28)
    for i, k in enumerate(zeichen): R = R + rune(k, glyph * .82, None, None, licht, bett=False).t(0, y0 - glyph * (.58 + 1.16 * i), f + .022)
    return m, R


def wimpelseil(p, q, n, durch=.5, seed=1, farben=('#3d62a6', '#f6ecd6', ROT, '#58a878', '#f0b840'), b=.30, h=.38):
    """Durchhängendes Seil mit Gebetsfähnchen; gibt (Seil, [Gruppen von Fähnchen mit Drehpunkt]) zurück."""
    p, q = A3(*p), A3(*q); f = lambda t: p + (q - p) * t - A3(0, durch * 4 * t * (1 - t), 0); se = rohr([f(t) for t in np.linspace(0, 1, je(voll=17, pc=11, q=7, pcf=5, qf=4))], .014, 6, 'seil', SEIL); r = norm((q - p) * [1, 0, 1]); W = []
    for i in range(n):
        t = (i + .5) / n; o = f(t); u = o - r * b / 2 + [0, 0, 0]; v = o + r * b / 2; s = np.array([[u, v], [u + A3(0, -h * .5, 0), v + A3(0, -h * .5, 0)], [u + A3(0, -h, 0), v + A3(0, -h, 0)]]); s[2] += norm(np.cross(r, [0, 1, 0])) * .05 * (-1) ** i; m = _netz(s, 3, 2, 'samt', h, b, skal=.2); m.C = np.clip(np.tile(lin(farben[(i + seed) % len(farben)]), (len(m.P), 1)) * 1.0, 0, 1)
        W.append((m + M(m.P, -m.N, m.U, m.C, m.G, m.F[:, ::-1]), o))
    return se, W


def tuchgruppen(a, W, k=3, axis=(1, 0, 0), grad=14, cyc=4):
    """Fähnchen in k Gruppen schwingen lassen (je Gruppe ein Teil, Drehpunkt in der Mitte der Gruppe)."""
    if fern(): a += sum((m for m, _ in W), M()); return
    for j in range(k):
        L = W[j::k]
        if L: a.teil(sum((m for m, _ in L), M()), tuple(np.mean([o for _, o in L], 0)), Motion('starr', osc=grad * .25, osc_c=cyc + j, axis=axis, ph=j / k))


def fisch(l=.42, c='#8cb4d8', c2='#e07050', seed=1):
    """Fisch entlang x, Kopf bei −x."""
    F = spline([(-.36, .0), (-.30, .048), (-.14, .10), (.05, .11), (.21, .062), (.30, .028)], je(voll=5, pc=2, q=1, pcf=1, qf=1)); f = dreh(np.c_[np.maximum(F[:, 1], 0), F[:, 0]], je(voll=16, pc=9, q=6, pcf=4, qf=4) / max(S.q, 1e-6), 'metall', c, .5, hart=180).r(0, 0, -90).s_(1, 1.0, .55); f.C = np.clip(f.C * (.80 + 3 * np.clip(.07 - f.P[:, 1:2], -.12, .14)), 0, 1)
    fl = lambda P: platte(np.array(P), .012, .002 if S.art == 'voll' else 0, 'halm', c2).t(0, 0, -.006); f = f + fl([(.27, 0), (.45, -.13), (.40, 0), (.45, .13)]) + (fl([(-.05, .10), (.13, .076), (.12, .17), (.02, .18)]) if nah() else M()) + (sum((kugel(.02, 7 / S.q, 'weiss', '#182038').t(-.27, .02, s * .036) for s in (-1, 1)), M()) if pc_() else M())
    return f.s_(l / .8)


def feuer(a, P, h=.55, r=.16, seed=1, funk=3):
    """Lodernde Flamme an P: zwei versetzt flackernde Zungenbündel und Funken."""
    g = rng(seed)
    for i in range(je(voll=3, pc=2, q=1, pcf=1, qf=1)): m = sum((zunge(h * q, r * (.5 + .5 * q), seed * 10 + 3 * i + j).t(P[0] + g.uniform(-1, 1) * r * .7, P[1], P[2] + g.uniform(-1, 1) * r * .7) for j, q in enumerate((1., .72, .55)[:je(voll=3, pc=3, q=2, pcf=1, qf=1)])), M()); regt(a, m, tuple(P), flackert(.13, 18 + 4 * i, ph=i * .31))
    if nah():
        for i in range(je(voll=funk, pc=funk, q=1)): p = (P[0] + g.uniform(-r, r), P[1] + h * .4, P[2] + g.uniform(-r, r)); a.teil(kugel(.011, 6 / S.q, 'weiss', '#ffd070').s_(1, 1.7, 1).stoff('flamme').t(*p), p, funkelt(1.1, 5 + i % 4, ph=i * .37 % 1))
    a.licht.append(tuple(P))


def laterne_(R=.13, h=.26): return eisenlampe(R, h, 6, NAVY2, GOLD)
def lampe(a, p, R=.13, h=.26, grad=5, cyc=3, ph=0.):
    """Hängende Laterne an p, pendelt leicht."""
    regt(a, eisenlampe(R, h).t(*p), tuple(p), pendelt(grad, cyc, (0, 0, 1), ph=ph)); a.licht.append((p[0], p[1] - h, p[2]))


def geweih(b=.5, seed=1, c='#e8d8b8', brett=True):
    """Hirschgeweih auf einem Holzschild, Wandseite z = 0."""
    m = (platte(np.array([(-.10, -.16), (0, -.24), (.10, -.16), (.13, .06), (0, .14), (-.13, .06)]), .035, .008 if pc_() else 0, 'eiche', HOLZ_D) if brett else M()) + (kugel(.055, 10 / max(S.q, 1e-6), 'knochen', c).t(0, .02, .05) if nah() else M())
    for s in (-1, 1):
        A = [(s * .03, .03, .05), (s * .14, .10, .13), (s * .30, .22, .17), (s * .36, .42, .14), (s * .28, .60, .10)]; m = m + rohr(spline(A, je(voll=5, pc=3, q=2, pcf=1, qf=1)), lambda t: .024 * (1 - .7 * t), je(voll=9, pc=6, q=4, pcf=3, qf=3) / max(S.q, 1e-6), 'knochen', c)
        for (x, y, z), (dx, dy, dz) in (((.20, .15, .15), (.06, .18, .06)), ((.32, .28, .165), (.16, .10, .04)), ((.36, .42, .14), (.13, .14, .02))) if nah() else (): m = m + rohr([(s * x, y, z), (s * (x + dx * .5), y + dy * .6, z + dz), (s * (x + dx), y + dy, z + dz)], lambda t: .016 * (1 - .75 * t), 5 / S.q, 'knochen', c)
    return m.s_(b / .5)


def eishaut(P, seed, farben=('#0f3f78', '#1d68a8', '#3f9cd0', '#8fd6f2', '#e2f8ff'), stoff='eis', um=None, mulden=None, skal=.45):
    """Punktgitter (nu, nv, 3) als blaues Gletschereis: Farbe nach Mulde (tief, dunkel) und Grat (hell). um = Punkt, zu dem die Flächen schauen."""
    nu, nv = P.shape[:2]; Q = P.reshape(-1, 3); F = bau._gitter(nu, nv); fn = np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]]); F = F[np.linalg.norm(fn, axis=1) > 1e-9]; N = normalen(Q, F); s = (N * (A3(*um) - Q)).sum() if um is not None else N[:, 1].sum()
    if s < 0: F, N = F[:, ::-1], -N
    t = .42 + .16 * rauschen(Q, .8, seed, 3) if mulden is None else np.clip(mulden.reshape(-1), 0, 1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]; W = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0))]
    U, V = np.meshgrid(L, W, indexing='ij'); return M(Q, N, uv(stoff, U.ravel(), V.ravel(), 0, skal), np.clip(rampe(list(farben), t), 0, 1), None, F).stoff('eis' if stoff == 'eis' else 'atlas')


def mulden(Q, zelle=.9, seed=1):
    """Schmelzmulden der Gletscherhöhlen: 0 in der Mitte einer Mulde, 1 auf dem scharfen Grat dazwischen (Abstand zu Zufallspunkten)."""
    d = D.worley(np.asarray(Q, float).reshape(-1, 3), zelle, seed); d = d[0] if isinstance(d, tuple) else d; return np.clip(d / (zelle * .75), 0, 1).reshape(np.asarray(Q).shape[:-1])


def schneeboden(r, h=.12, seed=1, oval=1.): return rundhaube(r, h, seed, .05, .03, je(voll=46, pc=30, q=16, pcf=8, qf=7), je(voll=6, pc=5, q=3, pcf=2, qf=2), wild=.4, oval=oval).t(0, -.04, 0)


class Samm:
    """Sammelt feste Teile, damit man sie gemeinsam verschieben kann."""
    def __init__(s): s.fest = M(); s.teile = []; s.licht = []; s.tuecher = []
    def __iadd__(s, m): s.fest = s.fest + m; return s
    def teil(s, m, p=(0, 0, 0), mo=None, **k): s.teile.append((m, p, mo, k)); return s
    def nach(s, a, x=0, y=0, z=0, dr=0):
        """Alles um dr Grad (Hochachse) gedreht und verschoben an das Modell a geben."""
        c, q = np.cos(np.radians(dr)), np.sin(np.radians(dr)); R = lambda v: A3(c * v[0] + q * v[2], v[1], -q * v[0] + c * v[2]); a += s.fest.r(0, dr, 0).t(x, y, z)
        for m, p, mo, k in s.teile:
            if mo is not None: import copy; mo = copy.copy(mo); mo.axis = R(mo.axis)
            a.teil(m.r(0, dr, 0).t(x, y, z), tuple(R(A3(*p)) + A3(x, y, z)), mo, **k)
        for l in s.licht: a.licht.append(tuple(R(A3(*l)) + A3(x, y, z)))


def fenster_(b=.62, h=.66, c=HOLZ_D, laden=ROT, bank=True):
    """Kleines Fenster mit warmem Licht, Kreuzsprosse, Schneebank und Läden; Mitte im Ursprung, Vorderseite +z."""
    m = quader(b, h, .03, 'weiss', 0, None, WARM).stoff('fenster'); 
    for s in (-1, 1): m = m + quader(.075, h + .16, .09, 'eiche', .01 if pc_() else 0, 1, c).t(s * (b / 2 + .03), 0, .02) + quader(b + .22, .08, .10, 'eiche', .01 if pc_() else 0, 0, c).t(0, s * (h / 2 + .035), .025)
    if nah():
        m = m + quader(.035, h, .05, 'eiche', 0, 1, c).t(0, 0, .02) + quader(b, .035, .05, 'eiche', 0, 0, c).t(0, 0, .02)
        for s in (-1, 1) if laden else (): m = m + sum((quader(b * .27, h + .10, .035, 'eiche', .006 if pc_() else 0, 1, laden).t(s * (b / 2 + .10 + b * .27 * (i + .5)), 0, .01) for i in range(2)), M()) + (sum((quader(b * .56, .05, .02, 'eiche', 0, 0, HOLZ_D).t(s * (b / 2 + .10 + b * .27), q * h * .32, .035) for q in (-1, 1)), M()) if pc_() else M())
        m = m if not bank else m + decke(b + .22, .13, .06, 5, .02, .04, 9, 4).t(0, -h / 2 + .005, .075)
    return m


def fell_liegend(b, l, seed=1, farben=None):
    """Bärenfell als Teppich mit vier Tatzen, Mitte im Ursprung, Kopf bei +z."""
    U = [(-.10, .50), (.10, .50), (.20, .36), (.48, .40), (.50, .26), (.30, .18), (.32, -.18), (.52, -.32), (.42, -.44), (.14, -.38), (0, -.50), (-.14, -.38), (-.42, -.44), (-.52, -.32), (-.32, -.18), (-.30, .18), (-.50, .26), (-.48, .40), (-.20, .36)]
    return pelz([(x * b, z * l) for x, z in U], .045, farben or FELL_H, seed, .09, je(voll=.7, pc=.30, q=.18))


def schein(w, h, c='#ffb050'): return M()


def kiste(*k, **w): return kistchen(*k, **w)
def fass_(r=.30, h=.78, c=HOLZ, schnee=True, seed=1):
    m = fassleib(lambda t: r * (.86 + .14 * np.sin(np.pi * t)) if np.isscalar(t) else r * (.86 + .14 * np.sin(np.pi * t)), h, 14, c, seed) if False else dreh(spline([(r * .84, 0), (r * .95, h * .2), (r, h * .5), (r * .95, h * .8), (r * .84, h)], je(voll=4, pc=2, q=1, pcf=1, qf=1)), je(voll=28, pc=16, q=10, pcf=7, qf=6) / max(S.q, 1e-6), 'eiche', c, laengs=True)
    m = m + dreh([(r * .83, h - .03), (0, h - .03)], je(voll=20, pc=12, q=8, pcf=6, qf=5) / max(S.q, 1e-6), 'eiche', HOLZ_H, laengs=False); m = m + sum((reifen(r * k, h * y, .05, .008, EI, je(voll=28, pc=16, q=10, pcf=7, qf=6) / max(S.q, 1e-6)) for k, y in ((.93, .15), (.99, .36), (.99, .64), (.93, .85))[::je(voll=1, pc=1, q=1, pcf=3, qf=3)]), M())
    return m + (rundhaube(r * .82, .09, seed + 3, .02, .04, je(voll=20, pc=13, q=8, pcf=6, qf=5), je(voll=4, pc=3, q=2, pcf=2, qf=2)).t(0, h - .02, 0) if schnee else M())


def sack(s=.42, seed=1, c='#c8a878'):
    """Praller Mehlsack mit Schnürung, steht."""
    g = rng(seed); m = dreh(spline([(.0, 0), (.42, .0), (.52, .16), (.50, .50), (.36, .82), (.14, .93), (.20, 1.05), (.10, 1.10), (0, 1.08)], je(voll=4, pc=2, q=1, pcf=1, qf=1)), je(voll=24, pc=14, q=8, pcf=6, qf=5) / max(S.q, 1e-6), 'samt', c); w = np.arctan2(m.P[:, 2], m.P[:, 0]); m.P[:, [0, 2]] *= (1 + .06 * np.sin(5 * w + seed) + .05 * np.sin(3 * w + 2 * m.P[:, 1] * 3))[:, None]; m.P = m.P * [s, s * 1.15, s * .85]
    return m + (rohr(rund_(je(voll=14, pc=9, q=6), s * .16, s * 1.07), .018, 6, 'seil', SEIL, geschlossen=True) if nah() else M())


def rauchball(r, seed=1, c='#e4e8f2'):
    """Weiche Rauchwolke aus mehreren Ballen."""
    g = rng(seed); return sum((kugel(r * q, je(voll=14, pc=9, q=6) / S.q, 'schnee', c).t(*(A3(x, y, z) * r)) for q, x, y, z in ((.9, 0, 0, 0), (.66, .75, .25, .1), (.6, -.7, .1, .35), (.55, .1, .6, -.5), (.5, .2, -.4, .6))[:je(voll=5, pc=5, q=3)]), M())


def netzfisch(): return M()


def hundefell(P, grau='#6c7488', hell='#fff8ee', seed=1): return None


def ringum(p, n, R, r, stoff='seil', c=SEIL, g=0., k=None):
    """Ring (Seil, Reif) um eine Achse n im Punkt p."""
    w = np.linspace(0, TAU, (k or je(voll=18, pc=11, q=7, pcf=5, qf=5)) + 1); return rohr((np.c_[np.cos(w), np.sin(w), 0 * w] * R) @ _dreh(norm(A3(*n))).T + A3(*p), r, je(voll=7, pc=5, q=4, pcf=3, qf=3), stoff, c, g, geschlossen=True)
CY3 = ['#48c8f0', '#98ecff', '#e8fdff']; VI3 = ['#7a5cf0', '#b49cff', '#ece4ff']


def scheibe(r, y=0., stoff='eis', c=None, skal=.18, n=40, seed=1, oval=1., farben=None, mat=None, f=.5):
    """Flache runde Fläche aus Bahnen, die genau auf den Kanten des Bildstreifens liegen (keine Strahlen zur Mitte), Farbe fleckig."""
    hv = STREIFEN[stoff][3] / skal; nz = int(np.ceil(r * oval / hv)) + 1; dx = max(hv, r / je(voll=9, pc=6, q=4, pcf=3, qf=2)); nx = int(np.ceil(r / dx)) + 1; X, Z = np.meshgrid(np.arange(-nx, nx + 1) * dx, np.arange(-nz, nz + 1) * hv, indexing='ij'); P = np.stack([X, 0 * X + y, Z], -1); q = np.hypot(X, Z / oval); k = np.where(q > r, r / np.maximum(q, 1e-6), 1.); P[..., 0] *= k; P[..., 2] *= k
    F = bau._gitter(2 * nx + 1, 2 * nz + 1); aus = (q > r).ravel(); F = F[~aus[F].all(1)]; Q = P.reshape(-1, 3); A_ = np.linalg.norm(np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]]), axis=1); F = F[A_ > 1e-5]; F = F if np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]])[:, 1].sum() > 0 else F[:, ::-1]; m = (M(Q, np.tile([0, 1., 0], (len(Q), 1)), uv(stoff, Q[:, 0] + 30, Q[:, 2] + 40 * hv, .1, skal), np.tile(lin(c or '#ffffff'), (len(Q), 1)), None, F))
    if farben: m.C = np.clip(rampe(farben, .5 + .5 * rauschen(m.P, f, seed, 3)), 0, 1)
    return m.stoff(mat) if mat else m


def pelz(umriss, dick=0.05, farben=FELL_H, seed=1, zot=0.10, dichte=1.0, wellig=0.012):
    """Fell mit ebener Bildlage (Haare laufen in einer Richtung statt in Zacken)."""
    m = LA.pelz(umriss, dick, farben, seed, zot, dichte, wellig); z = m.P[:, 2]; b = max(np.ptp(z), .3) * 1.04; k = 2 * STREIFEN['fell'][3] / b; m.U = uv('fell', m.P[:, 0] + .04 * np.sin(5 * z + seed), z - z.min() + .02 * b, .1, k); return m   # zwei Bahnen, die Spiegelkante liegt auf dem Rückgrat


def unten_y(m, x, z):
    """Höhe der Unterseite des Netzes m über dem Punkt (x, z), None daneben."""
    A, B, C = (m.P[m.F[:, i]] for i in range(3)); d = (B[:, 2] - C[:, 2]) * (A[:, 0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (A[:, 2] - C[:, 2]); d = np.where(np.abs(d) < 1e-9, 1e-9, d)
    u = ((B[:, 2] - C[:, 2]) * (x - C[:, 0]) + (C[:, 0] - B[:, 0]) * (z - C[:, 2])) / d; v = ((C[:, 2] - A[:, 2]) * (x - C[:, 0]) + (A[:, 0] - C[:, 0]) * (z - C[:, 2])) / d; k = (u >= 0) & (v >= 0) & (u + v <= 1)
    return float((u * A[:, 1] + v * B[:, 1] + (1 - u - v) * C[:, 1])[k].min()) if k.any() else None

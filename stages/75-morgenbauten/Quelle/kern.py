"""Baukasten der neuen Morgenbauten: Ziegel- und Strohdächer, Bruchsteinwände mit Öffnungen, Rundbögen, Wasser, Buntglas, Lampions, Vorräte."""
import grund, bau
from teile import *
from natur import *
from gestein import *
from dach import *
from asset import Motion, dreht, pendelt, schwebt, dampft, flackert, pulst, funkelt
import shapely.geometry as sg, shapely, copy
D_ = grund.leihen('m_dorf'); HA = grund.leihen('m_haeuser'); MS = grund.leihen('m_steine'); PF = grund.leihen('m_pflanzen'); EX = grund.leihen('m_extras')
from m_dorf import holz, nieten, ringband, eimer, rad, plane, EI, EI2, _dreh
from m_haeuser import DUNKEL, MITTEL, HELL, SCHEIBE, laterne_klein, wand, dachlinie, TYP
from m_steine import tuffs, HALM, GRAU, BLAU, WARM, LILA
G = 'Morgenbauten'; ST = ['#b8a8a0', '#ccbca8', '#a89ca0', '#d8cab4']; STROH = ['#a8782c', '#d8a840', '#f4d070', '#fff0b0']; DIELE = [HELL, '#f4d0a4', '#ffeccc', '#e8bc90']
ROT, TUERKIS, GRUEN, GELB, BLAU_, WEIN_, CREME = '#ff8054', '#4cb0c8', '#90c8a8', '#f8c050', '#5c8ccc', '#b84868', '#fff4dc'
D_ROT, D_TUERKIS, D_GRUEN, D_VIOLETT = ['#ff8054', '#ff9a70', '#ee6844', '#ffb490', '#e05a38'], ['#4cb0c8', '#68c4d8', '#3694ae', '#88d6e4', '#2c829c'], ['#90c8a8', '#a8dcc0', '#74b090', '#c4ecd4', '#64a080'], ['#a08cd8', '#b8a4e8', '#8874c0', '#d0c0f4', '#7864b0']
WASSER, SCHAUM = '#4cc0d4', '#e8fbff'
rng = np.random.default_rng
def A3(*v): return np.asarray(v[0] if len(v) == 1 else v, float)
def pc_(): return S.art in ('voll', 'pc')
def nq(n): return n / max(S.q, 1e-6)


class Samm:
    """Sammelt feste und bewegte Teile, damit man sie gemeinsam drehen und verschieben kann."""
    def __init__(s): s.fest = M(); s.teile = []; s.licht = []; s.tuecher = []; s.wiegt = []
    def __iadd__(s, m): s.fest = s.fest + m; return s
    def teil(s, m, p=(0, 0, 0), mo=None, **k): s.teile.append((m, p, mo, k)); return s
    def wiege(s, m, p=(0, 0, 0), grad=1.5, cyc=3, axis=(0, 0, 1), ph=0.0): s.wiegt.append((m, p, grad, cyc, axis, ph)); return s
    def nach(s, a, x=0, y=0, z=0, dr=0):
        c, q = np.cos(np.radians(dr)), np.sin(np.radians(dr)); R = lambda v: A3(c * v[0] + q * v[2], v[1], -q * v[0] + c * v[2]); a += s.fest.r(0, dr, 0).t(x, y, z)
        for m, p, mo, k in s.teile:
            if mo is not None: mo = copy.copy(mo); mo.axis = R(mo.axis)
            a.teil(m.r(0, dr, 0).t(x, y, z), tuple(R(A3(*p)) + A3(x, y, z)), mo, **k)
        for m, p, g, cy, ax, ph in s.wiegt: a.wiege(m.r(0, dr, 0).t(x, y, z), tuple(R(A3(*p)) + A3(x, y, z)), g, cy, tuple(R(A3(*ax))), ph)
        for l in s.licht: a.licht.append(tuple(R(A3(*l)) + A3(x, y, z)))


_brocken = brocken
def brocken(halb, seed=1, n=20, *a, **k):
    """gestein.brocken, kleine Mauersteine aber mit weniger Feldern je Seite (PC 2, Brille 1)."""
    if n <= 8 and S.art == 'pc': n = 4
    if n <= 8 and S.art == 'q': k['nmin'] = 1; n = 3; halb = np.asarray(halb, float) * 1.05
    return _brocken(halb, seed, n, *a, **k)


_klotz = klotz; LEITER = ('voll', 'pc', 'q', 'qf')
def klotz(halb, *a, g=None, **k):
    """gestein.klotz, kleine Blöcke aber in gröberer Fassung (g = Stufen gröber; ohne Angabe nach Größe)."""
    import ding
    q_ = max(halb); g = (2 if q_ < .62 else 1 if q_ < 1.5 else 0) if g is None else g; art, q = S.art, S.q
    if art in LEITER[1:3]: S.art = LEITER[min(3, LEITER.index(art) + g)]; S.q = ding.STUFEN[S.art][0]
    try: return _klotz(halb, *a, **k)
    finally: S.art, S.q = art, q


_quader = quader
def quader(*a, **k):
    """bau.quader, in der PC-Fassung aber ohne feine Unterteilung der langen Kanten."""
    if S.art == 'pc': k['tl'] = max(k.get('tl', 0), 1.3)
    return _quader(*a, **k)


def beide(m, dunkel=.82): r = m.kopie(); r.F = r.F[:, ::-1]; r.N = -r.N; r.C = r.C * dunkel; return m + r


def schein(m, c): m = m.kopie(); m.C = np.tile(lin(c), (len(m.P), 1)); return m.stoff('fenster')


# ---------------------------------------------------------------- Dächer
def ziegelhaube(W, L, H, ye, farben=D_ROT, seed=1, ueb=.55, uebz=.55, reihen=17, dicht=9, moos=.28, schal=True, ort_=True, first=True, knauf=True, neu=1.):
    """Geschweiftes Satteldach: First längs z auf Höhe H, Traufe auf ye; W, L halbe Hausmaße. Von innen Bretter."""
    a = M(); dl, ln, gf = dachlinie(W, H, ye, W + ueb); zz = L + uebz; m_ = je(voll=12, pc=7, q=4, pcf=2, qf=2); C = [np.array(dl(s)) for s in np.linspace(0, ln, m_ + 1)]
    for sd in (-1, 1):
        if schal:
            for i in range(m_):
                p, q = C[i], C[i + 1]; w = np.degrees(np.arctan2(q[1] - p[1], q[0] - p[0])); nn = np.array([-(q[1] - p[1]), q[0] - p[0]]); nn = nn / np.linalg.norm(nn); mi = (p + q) / 2 - nn * .05; m = quader(np.linalg.norm(q - p) + .004, .03, 2 * zz - .10, 'eiche', 0, 2, ['#a87450', '#94644a', '#b88058'][i % 3], bs=1, skal=.5, tl=.8 if S.art == 'voll' else 3).r(0, 0, w).t(mi[0], mi[1], 0); a = a + (m if sd > 0 else m.r(0, 180, 0))
        def ort(s, x, sd=sd): X, Y = dl(np.clip(s, 0, ln)); X2, Y2 = dl(np.clip(s + .05, .05, ln)); X1, Y1 = dl(np.clip(s - .05, 0, ln - .05)); T_ = np.array([sd * (X2 - X1), Y2 - Y1, 0]); T_ /= np.linalg.norm(T_); return np.array([sd * X, Y, zz - x]), T_, np.array([-T_[1] * sd, abs(T_[0]), 0.])
        a = a + ziegeldach(ort, ln + .06, 2 * zz, reihen, int(zz * dicht), farben, 51 + seed * 7 + sd, moos=moos)
        if ort_:
            for z in (zz - .02, -zz + .02):
                Q = [np.array([sd * p[0], p[1] - .05, 0]) for p in (dl(s) for s in np.linspace(0, ln + .10, je(voll=16, pc=8, q=5, pcf=2, qf=2)))]
                for b1, b2, c, d_ in ((.20, .06, MITTEL, 0.), (.07, .10, HELL, .10))[:2 if pc_() else 1]: a = a + sum((balken(q, p, b1, b2 + .02, c, n=(0, 0, 1 if z > 0 else -1), f=.010 if pc_() else 0).t(0, d_, z - (.03 if z > 0 else -.03)) for q, p in zip(Q[:-1], Q[1:])), M())
                e = np.array([*dl(ln)]); a = a + quader(.26, .13, .16, 'eiche', .02 if pc_() else 0, 0, HELL).r(0, 0, sd * 38).t(sd * (e[0] + .05), e[1] + .05, z)
            if pc_():
                for i in range(int(2 * zz / .62)): z = -zz + .35 + .62 * i; p, q = np.array(dl(ln * .80)), np.array(dl(ln * .985)); a = a + balken((sd * p[0], p[1] - .14, z), (sd * q[0], q[1] - .13, z), .10, .10, DUNKEL, n=(0, 0, 1))
    if first: a = a + firstziegel((0, H + .02, -zz - .04), (0, H + .02, zz + .04), .135, int(zz * 5), farben[1:4:2], 61 + seed)
    a = a + balken((0, H - .18, -zz + .1), (0, H - .18, zz - .1), .18, .14, DUNKEL, n=(1, 0, 0)).t(-.07, 0, 0)
    if knauf and nah():
        for z in (-zz + .05, zz - .05): a = a + knauf_(.6).t(0, H + .08, z)
    return a, gf


def knauf_(h=.6): return dreh(spline([(0, 1.1), (.02, 1.), (.166, .70), (.14, .60), (.083, .55), (.125, .43), (.10, .30), (.15, .13), (.166, 0.)], 3), 18, 'metall', GOLD, 1., hart=60).s_(h, h, h)


def kegeldach(R, h, y, farben=D_TUERKIS, seed=1, reihen=11, schw=.88, moos=.2, n=9, knauf=.9, unter=MITTEL, viertel=4):
    """Rundes geschweiftes Kegeldach aus Schindeln, Traufe auf y."""
    a = M(); L = np.hypot(R, h)
    def ort(s, x):
        q = s / L; r = max(.02, R * (q ** schw)); d = A3([np.sin(x), 0, np.cos(x)]); p = d * r + A3([0, y + h * (1 - q) - .10 * np.sin(np.pi * q), 0]); T = norm(d * R + A3([0, -h, 0])); return p, T, norm(d * h + A3([0, R, 0]))
    for k in range(viertel): a = a + ziegeldach(ort, L, TAU / viertel, reihen, n, farben, seed * 11 + k, moos=moos).r(0, 360 / viertel * k, 0)
    a = a + dreh([(0, y + h), (.05, y + h - .08), (R * .98, y + .02), (R * .94, y - .10), (0, y - .10)][::-1], nq(je(voll=40, pc=26, q=12, pcf=9, qf=6)), 'eiche', unter, laengs=False)
    return a + (knauf_(knauf).t(0, y + h - .04, 0) if knauf else M())


def strohdach(W, L, H, ye, seed=1, ueb=.45, uebz=.40, dick=.26, farben=STROH, lagen=5):
    """Reetdach: weiche Lagen aus Stroh mit ausgefranstem Rand, geflochtener First."""
    a = M(); dl, ln, gf = dachlinie(W, H, ye, W + ueb); zz = L + uebz; g = rng(seed); nl = je(voll=lagen, pc=lagen, q=3, pcf=1, qf=1)
    for sd in (-1, 1):
        for k in range(nl)[::-1]:
            s0, s1 = ln * k / nl, ln * (k + 1) / nl + .10; nu, nv = je(voll=44, pc=22, q=9, pcf=4, qf=3), je(voll=7, pc=4, q=2, pcf=1, qf=1)
            def fn(u, v):
                s = s0 + (s1 - s0) * v; X, Y = dl(np.clip(s, 0, ln)); X, Y = X + np.maximum(0, s - ln) * .75, Y - np.maximum(0, s - ln) * .6; z = (u - .5) * 2 * zz; q = .10 + .55 * dick * v ** .6 + .02 * np.sin(z * 9 + k * 2 + seed) * v + .012 * np.sin(z * 31 + k) * v; return np.stack([sd * (X + q * .55), Y + q, -sd * z], -1)
            m = flaeche(fn, nq(nu), nq(nv), 'stroh', None, minu=nu, minv=nv, beid=False, skal=.22, uvfn=None); t = (m.P[:, 1] - m.P[:, 1].min()) / max(1e-6, np.ptp(m.P[:, 1])); m.C = rampe(farben, np.clip(.40 + .45 * t + .24 * rauschen(m.P, 2.2, seed + k, 3), 0, 1)); a = a + m
            zf = je(voll=230, pc=92, q=30, pcf=8, qf=5); z = np.linspace(-zz + .01, zz - .01, zf) + g.uniform(-.02, .02, zf); X, Y = dl(min(s1, ln)); e = max(0, s1 - ln); q = .10 + .55 * dick; P = np.stack([np.full(zf, sd * (X + e * .75 + q * .55 - .02)), np.full(zf, Y - e * .6 + q - .01), z], 1); d2 = np.array(dl(ln)) - np.array(dl(ln * .9)); d2 = d2 / np.linalg.norm(d2); Lr = norm(np.tile([sd * d2[0], d2[1] - .25, 0], (zf, 1)) + g.normal(0, .16, (zf, 3)))
            a = a + blaetter(P, Lr, np.tile([sd * .5, .85, 0], (zf, 1)), g.uniform(.10, .22, zf) * je(voll=1, pc=1.1, q=1.3), 2 * zz / zf * 1.5, rampe(farben, g.uniform(.1, .62, zf)), 'lanze', je(voll=1, pc=1, pcm=0), 'stroh', 'atlas', .5, g, falz=.15, haeng=.15)
        for z in (-zz, zz):   # Stirnseite
            Q = np.array([[sd * dl(s)[0], dl(s)[1]] for s in np.linspace(0, ln, je(voll=14, pc=8, q=5, pcf=3, qf=2))]); o = Q + [sd * dick * .36, dick * .72]; o[0, 0] = 0; u = Q.copy(); u[:, 1] -= .05; u[0, 0] = 0; n = len(Q); P = np.r_[np.c_[u, np.full(n, z)], np.c_[o, np.full(n, z)]]; F = np.array([[[i, i + 1, n + i], [i + 1, n + i + 1, n + i]] for i in range(n - 1)]).reshape(-1, 3); fn_ = np.cross(P[F[0, 1]] - P[F[0, 0]], P[F[0, 2]] - P[F[0, 0]])[2]; F = F if fn_ * z > 0 else F[:, ::-1]
            a = a + M(P, np.tile([0, 0, np.sign(z)], (2 * n, 1)).astype(float), uv('stroh', np.r_[np.linspace(0, ln, n)] .repeat(1).tolist() * 2 if False else np.r_[np.linspace(0, ln, n), np.linspace(0, ln, n)], np.r_[np.zeros(n), np.full(n, dick)], 0, .1), np.clip(rampe(farben, np.r_[np.full(n, .10), np.full(n, .45)]), 0, 1), None, F)
        m = je(voll=10, pc=5, q=3, pcf=2, qf=2); a = a + flaeche(lambda u, v: np.stack([sd * np.interp(v * ln, np.linspace(0, ln, 20), [dl(s)[0] for s in np.linspace(0, ln, 20)]), np.interp(v * ln, np.linspace(0, ln, 20), [dl(s)[1] for s in np.linspace(0, ln, 20)]) - .05, sd * (u - .5) * 2 * zz], -1), nq(2), nq(m), 'stroh', '#a87c44', minu=2, minv=m, beid=False, skal=.25)
    n = je(voll=int(zz * 14), pc=int(zz * 8), q=int(zz * 4), pcf=4, qf=3)   # Firstwulst, geflochten
    a = a + rohr([(0, H + dick * .72, z) for z in np.linspace(-zz - .06, zz + .06, je(voll=2 * n, pc=n, q=n // 2 + 1, pcf=3, qf=3))], lambda t: .17 * (1 + .07 * np.sin(t * n * 3.0)), je(voll=16, pc=10, q=7, pcf=5, qf=4) / max(S.q, 1e-6), 'stroh', '#e0b050', skal=.3)
    if nah(): a = a + sum((rohr([(np.cos(t) * .19, H + dick * .72 + np.sin(t) * .19, z + sgn * .10 * np.cos(t)) for t in np.linspace(-.3, np.pi + .3, je(voll=13, pc=8, q=5))], .018, 5, 'seil', '#ffeab8') for z in np.linspace(-zz + .15, zz - .15, max(3, n // 5)) for sgn in ((-1, 1) if pc_() else (1,))), M())
    return a, gf


def dachhimmel(W, L, H, ye, ueb=.45, uebz=.40, tief=.07, c=MITTEL, sparren=5):
    """Unterseite eines Dachs von dachlinie: dunkle Bretter, darunter Sparren."""
    dl, ln, _ = dachlinie(W, H, ye, W + ueb); k = je(voll=10, pc=6, q=4, pcf=2, qf=2); m = M(); zz = L + uebz - .03; S_ = [dl(s) for s in np.linspace(0, ln, k)]
    for sd in (-1, 1):
        Q = np.array([(sd * x, y - tief) for x, y in S_]); P = np.r_[np.c_[Q, np.full(k, -zz)], np.c_[Q, np.full(k, zz)]]; i = np.arange(k - 1); F = np.r_[np.stack([i, i + 1, i + k + 1], 1), np.stack([i, i + k + 1, i + k], 1)]; F = F if sd > 0 else F[:, ::-1]; n = np.cross(P[F[0, 1]] - P[F[0, 0]], P[F[0, 2]] - P[F[0, 0]]); F = F if n[1] < 0 else F[:, ::-1]
        m = m + M(P, normalen(P, F), uv('eiche', P[:, 2], np.r_[np.linspace(0, ln, k), np.linspace(0, ln, k)], 0, .7), np.tile(lin(c) * .75, (len(P), 1)), None, F)
        if nah(): m = m + sum((holz((*(Q[a] - [0, .05]), z), (*(Q[b] - [0, .05]), z), .08, .09, DUNKEL, n=(0, 0, 1)) for z in np.linspace(-L + .15, L - .15, sparren) for a, b in ((0, k // 2), (k // 2, k - 1))), M())
    return m


# ---------------------------------------------------------------- Wände
def bruchwand(w, h, d=.42, seed=1, oeffn=(), farben=ST, feld=.60, reihen=None, moos=MOOS, giebel=None, rund=True, mh=.75, putz=None, n=je, rueck=True):
    """Bruchsteinwand (Mitte unten im Ursprung, außen +z). oeffn = [(x0, y0, x1, y1, bogenhöhe)]; giebel(x) = Dachlinie. Innen Putz, wenn putz=(hell, dunkel)."""
    def drin(x, y):
        for x0, y0, x1, y1, b in oeffn:
            if x0 < x < x1 and y0 - .01 < y < y1: return True
            if b and x0 < x < x1 and y1 <= y < y1 + b * np.sqrt(max(0, 1 - ((x - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2)): return True
        return giebel is not None and y > giebel(x) - .12
    n = je(voll=7, pc=4, q=3); top = h if giebel is None else max(giebel(x) for x in np.linspace(-w / 2, w / 2, 21)); reihen = reihen or max(2, int(round(top / .40))); reihen = je(voll=reihen, pc=reihen, q=max(2, int(round(reihen * .8))), pcf=2, qf=2); feld = feld * je(voll=1, pc=1.05, q=1.6, pcf=4, qf=6)
    if fern():
        F = sg.box(-w / 2, 0, w / 2, h) if giebel is None else sg.Polygon([(-w / 2, 0), (w / 2, 0)] + [(x, giebel(x) - .05) for x in np.linspace(w / 2, -w / 2, 9)]); F = loch(F, [(x0, y0 - .1, x1, y1 + b * .8) for x0, y0, x1, y1, b in oeffn]); return platte_(F, d, farben[1])
    def frei(a, e, y0, y1):
        T = [(a, e)]
        for x0, yb, x1, yt, b in oeffn:
            ym = (y0 + y1) / 2
            if ym < yb or ym > yt + b: continue
            hb = (x1 - x0) / 2 * (1 if ym <= yt or not b else np.sqrt(max(0, 1 - ((ym - yt) / b) ** 2))); m = (x0 + x1) / 2; l, r = m - hb - .02, m + hb + .02; T = [t for A, E in T for t in ((A, min(E, l)), (max(A, r), E)) if t[1] - t[0] > .05]
        return [(A, E, y0, y1) for A, E in T if E - A > .05 and (giebel is None or y0 < min(giebel(A), giebel(E)) - .02)]
    if S.art == 'q': m = steinkissen(steinzellen(w, top, reihen, feld * .62, seed, frei), d / 2 - .075, .095, seed, farben, moos, mh, oben=None if giebel is None else lambda x: giebel(x) - .03)
    else: m = mauer(w, top, d, reihen, feld, seed, farben, None, '#8c7f78' if putz is None else None, moos, n, vor=.035, fuge=je(voll=.008, pc=.008, q=-.014), frei=frei, hell=.24, mh=mh, unten=.5, nmin=je(voll=2, pc=2, q=1)); m = _ohne_ruecken(m, -d / 2 + .10)
    if giebel is not None and S.art != 'q':   # über die Dachlinie ragende Steine kappen
        g_ = np.array([giebel(x) - .03 for x in m.P[:, 0]]); m.P[:, 1] = np.minimum(m.P[:, 1], g_)
    F = sg.box(-w / 2 + .02, 0, w / 2 - .02, h) if giebel is None else sg.Polygon([(-w / 2 + .02, 0), (w / 2 - .02, 0)] + [(x, giebel(x) - .06) for x in np.linspace(w / 2 - .02, -w / 2 + .02, 17)])
    for x0, y0, x1, y1, b in oeffn: F = F.difference(sg.Polygon([(x0, y0 - (.1 if y0 < .05 else 0)), (x1, y0 - (.1 if y0 < .05 else 0)), (x1, y1)] + ([((x0 + x1) / 2 + np.cos(t) * (x1 - x0) / 2, y1 + np.sin(t) * b) for t in np.linspace(0, np.pi, je(voll=13, pc=9, q=5))] if b else []) + [(x0, y1)]))
    if putz is None and rueck: return m + (_spiegelx(m) if pc_() or rueck == 2 else _spiegelx(putzflaeche(F, .6, '#c8b8a8', '#8c7c74', seed=seed + 3)).t(0, 0, -d / 2 - .01)) + (platte_(F, d - .14, '#6c6058') if S.art == 'q' else M())
    if putz is not None: q = putzflaeche(F, .5, *putz, seed=seed + 3); m = m + q.r(0, 180, 0).t(0, 0, -d / 2 - .035) if False else m + _spiegelx(q).t(0, 0, -d / 2 - .012); f2 = platte_(F, d - .12, '#6c6058' if S.art == 'q' else '#8c7f78'); m = m + f2.t(0, 0, 0)
    return m + (platte_(F, d - .14, '#6c6058') if S.art == 'q' and putz is None else M())


def steinkissen(zellen, z, hub, seed, farben, moos=None, mh=.5, fase=.045, oben=None, lage=None):
    """Mauersteine für die Brille: je Zelle (x0, x1, y0, y1) ein flaches Kissen mit schräger Fase und dunkler Fuge (10 Dreiecke, 8 Ecken). lage(P, N) biegt sie z. B. um einen Turm."""
    g = rng(seed); P, N, U, C, F = [], [], [], [], []; q = np.array([(0, 0), (1, 0), (1, 1), (0, 1)]); s = q * 2 - 1.
    for x0, x1, y0, y1 in zellen:
        b, h = x1 - x0, y1 - y0; e = min(fase, b * .24, h * .24); t = hub * g.uniform(.65, 1.35); w = g.uniform(-.016, .016, (4, 2)); a = np.c_[x0 + .004 + q[:, 0] * (b - .008), y0 + .004 + q[:, 1] * (h - .008)]; i_ = np.c_[x0 + e + q[:, 0] * (b - 2 * e), y0 + e + q[:, 1] * (h - 2 * e)] + w
        v = np.r_[np.c_[i_, t + g.uniform(-.010, .010, 4)], np.c_[a, np.zeros(4)]]; v[:, 2] += z; n = np.r_[np.c_[s * .30, np.ones(4)], np.c_[s * 1.1, np.full(4, .6)]]; n = norm(n); c = lin(farben[int(g.integers(len(farben)))]) * g.uniform(.86, 1.10); c = np.r_[np.tile(c, (4, 1)), np.tile(c * .48, (4, 1))]
        if moos and g.uniform() < mh * .38: mo = moos if isinstance(moos, str) else moos[-1]; c[2:4] = c[2:4] * .4 + lin(mo) * .55; c[6:8] = c[6:8] * .5 + lin(mo) * .2
        if oben is not None: v[:, 1] = np.minimum(v[:, 1], [oben(x) for x in v[:, 0]])
        o = len(P) * 8; F.append(np.array([(0, 1, 2), (0, 2, 3)] + [k for j in range(4) for k in ((4 + j, 4 + (j + 1) % 4, (j + 1) % 4), (4 + j, (j + 1) % 4, j))]) + o); P.append(v); N.append(n); C.append(c); U.append(uv('stein', v[:, 0] - x0, v[:, 1] - y0, g.uniform(), .5))
    if not P: return M()
    P, N = np.concatenate(P), np.concatenate(N)
    if lage: P, N = lage(P, N)
    return M(P, N, np.concatenate(U), np.clip(np.concatenate(C), 0, 1), None, np.concatenate(F))


def steinzellen(w, h, reihen, feld, seed, frei=None):
    g = rng(seed); yy = np.r_[0, np.cumsum(g.uniform(.88, 1.12, reihen))]; yy = yy / yy[-1] * h; Z = []
    for i in range(reihen):
        z = max(1, int(round(w / feld))); b = g.uniform(.74, 1.26, z + (1 if i % 2 and z > 1 else 0))
        if i % 2 and z > 1: b[0] *= .55; b[-1] *= .55
        xs = -w / 2 + np.r_[0, np.cumsum(b)] / b.sum() * w
        for a, e in zip(xs[:-1], xs[1:]): Z += [t for t in ([(a, e, yy[i], yy[i + 1])] if frei is None else frei(a, e, yy[i], yy[i + 1])) if t[1] - t[0] > .07]
    return Z


def _ohne_ruecken(m, z):
    k = ~((m.P[m.F][:, :, 2] < z).all(1)); m.F = m.F[k]; m.K = m.K[k]; return m


def _spiegelx(m): q = m.kopie(); q.P[:, 2] *= -1; q.N[:, 2] *= -1; q.F = q.F[:, ::-1]; return q


def platte_(F, d, c, stoff='stein'):
    """Ausgezogenes shapely-Vieleck, mittig in z, ohne Fase."""
    P, N, FF, U = [], [], [], []; n = 0
    for t in shapely.get_parts(shapely.constrained_delaunay_triangles(F)) if hasattr(shapely, 'constrained_delaunay_triangles') else _drei(F):
        Q = np.array(t.exterior.coords)[:3]; ccw = np.cross(Q[1] - Q[0], Q[2] - Q[0]) if False else ((Q[1] - Q[0])[0] * (Q[2] - Q[0])[1] - (Q[1] - Q[0])[1] * (Q[2] - Q[0])[0]); Q = Q if ccw > 0 else Q[::-1]
        for z, s in ((d / 2, 1), (-d / 2, -1)): P.append(np.c_[Q, np.full(3, z)]); N.append(np.tile([0, 0, s], (3, 1))); U.append(Q); FF.append(np.array([[0, 1, 2] if s > 0 else [0, 2, 1]]) + n); n += 3
    for R in [g for p in getattr(F, 'geoms', [F]) for g in [p.exterior, *p.interiors]]:
        Q = np.array(R.coords); Q = Q if R.is_ccw else Q[::-1]
        for a_, b_ in zip(Q[:-1], Q[1:]): t = b_ - a_; l = np.hypot(*t); P.append(np.array([[*a_, d / 2], [*a_, -d / 2], [*b_, -d / 2], [*b_, d / 2]])); N.append(np.tile([t[1] / l, -t[0] / l, 0], (4, 1))); U.append(np.array([[0, 0], [0, d], [l, d], [l, 0]])); FF.append(np.array([[0, 1, 2], [0, 2, 3]]) + n); n += 4
    P, N, U = np.concatenate(P), np.concatenate(N).astype(float), np.concatenate(U); return M(P, N, uv(stoff, U[:, 0], U[:, 1], 0, .3), np.tile(lin(c), (len(P), 1)), None, np.concatenate(FF))


def _drei(F):
    out = []
    for p in getattr(F, 'geoms', [F]): out += [t for t in shapely.ops.triangulate(p) if p.contains(t.centroid)]
    return out


def bogensteine(x, y1, r, b, d=.5, seed=1, n=9, dick=.24, farben=ST, z=0., pfosten=0., breit=.24):
    """Keilsteinbogen um eine Öffnung (Mitte x, Ansatz y1, halbe Breite r, Bogenhöhe b); pfosten = Höhe der Gewändesteine darunter."""
    m = M(); n = je(voll=n, pc=n, q=max(5, n // 2 + 1), pcf=0, qf=0)
    for i in range(n): w = np.pi * (i + .5) / n; m = m + brocken((TAU / 2 * (r + b) / 2 / n / 2 * 1.04 + .02, dick / 2, d / 2 + .03 + .02 * (i == n // 2)), seed + i, 7, 18, 3, .04, (.94, 1.06), .015, farben[i % len(farben)], nmin=2).r(0, 0, np.degrees(np.arctan2(np.sin(w) * r, np.cos(w) * b)) - 90).t(x + np.cos(w) * (r + dick / 2), y1 + np.sin(w) * (b + dick / 2), z)
    k = int(round(pfosten / .42)); k = je(voll=k, pc=k, q=max(1, k // 2), pcf=0, qf=0)
    for i in range(k):
        for s in (-1, 1): h = pfosten / k; m = m + brocken((breit / 2 + .03 * (i % 2), h / 2 - .006, d / 2 + .03), seed + 40 + i * 2 + (s > 0), 7, 18, 3, .04, (.94, 1.06), .015, farben[(i + (s > 0)) % len(farben)], nmin=2).t(x + s * (r + breit / 2), y1 - pfosten + h * (i + .5), z)
    return m


def ecksteine(W, L, h, d=.42, seed=1, farben=('#e4d6bc', '#d4c4a8', '#c8bcb0'), hoehe=.42, y0=0.):
    """Eckquader an den vier Außenecken eines Hauses (halbe Maße W, L), abwechselnd lang in x und z."""
    if fern(): return M()
    n = max(2, int(round(h / hoehe))); n = je(voll=n, pc=n, q=max(2, int(n * .7))); m = M()
    for sx in (-1, 1):
        for sz in (-1, 1):
            for i in range(n): hh = h / n; lx, lz = (.36, .25) if (i + (sx > 0)) % 2 else (.25, .36); m = m + brocken((lx, hh / 2 - .006, lz), seed + i + 20 * (sx > 0) + 40 * (sz > 0), 7, 26, 3, .03, (.95, 1.06), .014, farben[(i * 2 + (sz > 0)) % len(farben)], moos=MOOS if i < 2 else None, mh=.9).t(sx * (W - lx + .055), y0 + hh * (i + .5), sz * (L - lz + .055))
    return m


def dielen(b, l, n, y=.04, c=DIELE, seed=1, d=.045, quer=False):
    """Dielenboden, Bretter längs z (oder x mit quer)."""
    g = rng(seed); n = je(voll=n, pc=int(n * .8), q=max(3, int(n * .4)), pcf=2, qf=1); m = M(); w = b / n
    for i in range(n):
        x = -b / 2 + w * (i + .5); q = g.uniform(-.3, .3) * l
        for z0, z1 in ((-l / 2, q), (q, l / 2)) if nah() and l > 2 else ((-l / 2, l / 2),): m = m + quader(w - .008, d, z1 - z0 - .006, 'eiche', .005 if S.art == 'voll' else 0, 2, c[int(g.integers(len(c)))], bs=1, tl=2.).t(x, y - d / 2 + g.uniform(-.002, .002), (z0 + z1) / 2)
    return m.r(0, 90, 0) if quer else m


def tuer(b=1.1, h=2.05, c=TUERKIS, rund=0., seed=1, n=5):
    """Brettertür mit Bändern und Ring, Angel links (x = 0), Fläche in der xy-Ebene."""
    m = M(); n = je(voll=n, pc=n, q=3, pcf=1, qf=1); w = b / n
    for i in range(n):
        x = w * (i + .5); hh = h + (rund * np.sqrt(max(0, 1 - ((x - b / 2) / (b / 2)) ** 2)) if rund else 0); m = m + quader(w - .008, hh, .055, 'eiche', .008 if pc_() else 0, 1, misch(c, '#ffffff', .10 * (i % 2)) if False else c, bs=1).t(x, hh / 2, 0)
    if nah():
        for y in (h * .22, h * .78): m = m + quader(b * .86, .07, .075, 'metall', .006 if pc_() else 0, 0, EI2, g=.6).t(b * .44, y, 0) + (sum((niete(.014, EI).t(b * q, y, .040) for q in (.12, .34, .56, .78)), M()) if S.art == 'voll' else M())
        for s in (-1, 1): m = m + ringel(.055, .010).t(b * .86, h * .48, s * .045)
    return m


def ringel(r=.05, d=.01, c=GOLD, n=14): return rohr([(np.cos(t) * r, np.sin(t) * r, 0) for t in np.linspace(0, TAU, je(voll=n + 1, pc=9, q=6))], d, 6, 'metall', c, 1., geschlossen=True)


def fensterchen(b=.7, h=.9, laden=TUERKIS, rahmen=HELL, licht=None, tief=.0, bank=True, rund=False):
    """Kleines Sprossenfenster, Fläche xy, außen +z."""
    m = schein(scheibe(b, h, tief), licht) if licht else scheibe(b, h, tief)
    for s in (-1, 1): m = m + holz((s * b / 2, -h / 2 - .04, .03), (s * b / 2, h / 2 + .04, .03), .09, .13, rahmen) + holz((-b / 2 - .06, s * h / 2, .035), (b / 2 + .06, s * h / 2, .035), .09, .15, rahmen)
    if nah(): m = m + holz((0, -h / 2, tief + .02), (0, h / 2, tief + .02), .04, .04, MITTEL) + holz((-b / 2, .06 * h, tief + .02), (b / 2, .06 * h, tief + .02), .04, .04, MITTEL)
    if bank: m = m + holz((-b / 2 - .11, -h / 2 - .06, .06), (b / 2 + .11, -h / 2 - .06, .06), .06, .22, rahmen)
    if laden:
        for s in (-1, 1):
            m = m + quader(.32, h + .02, .035, 'metall', .008 if S.art == 'voll' else 0, 1, laden, tl=.3).t(s * (b / 2 + .22), 0, .06)
            if pc_(): m = m + sum((quader(.29, .05, .014, 'metall', .004 if S.art == 'voll' else 0, 0, '#5a5668', g=.5).t(s * (b / 2 + .22), y, .085) for y in (-h * .33, h * .33)), M())
    return m


def blumenkasten(a, x, y, z, b=1., seed=1, dr=0, farben=(('#d83a1c', '#ff8050'), ('#f0e8e0', '#ffffff'), ('#e05080', '#ffb0c8'))):
    """Kasten voller Blüten, Rückseite bei z = 0 (vor Drehung um dr)."""
    g = rng(seed); K = quader(b, .20, .035, 'eiche', .01 if pc_() else 0, 0, MITTEL).t(0, 0, .24) + quader(b, .03, .24, 'eiche', 0, 0, MITTEL).t(0, -.09, .12) + quader(b - .04, .02, .22, 'erde', 0, 0, '#c8a888', bs=1).t(0, .06, .12)
    for s in (-1, 1): K = K + quader(.035, .20, .25, 'eiche', .01 if pc_() else 0, 1, MITTEL).t(s * b / 2, 0, .12)
    nb = je(voll=int(14 * b), pc=int(9 * b), q=int(4 * b) + 1, pcf=0, qf=0); L = je(voll=int(90 * b), pc=int(34 * b), q=int(13 * b), pcf=0, qf=0); B = M()
    if L:
        P = np.stack([g.uniform(-b / 2 + .03, b / 2 - .03, L), g.uniform(.03, .15, L), g.uniform(.05, .28, L)], 1); d = norm(np.stack([g.normal(0, .6, L), g.uniform(-.5, .7, L), g.uniform(.1, 1, L)], 1)); B = blaetter(P, d, np.tile([0, .8, .5], (L, 1)), .10, .065, rampe(PF.GRUEN['busch'], g.uniform(.2, .95, L)), 'oval', None, 'blatt', 'laub', .6, g)
    for i in range(nb): p = A3(-b / 2 + .07 + (b - .14) * (i + .5) / nb, .17 + g.uniform(-.03, .07), g.uniform(.10, .30)); B = B + bluete(p, (g.uniform(-.3, .3), .6, 1), g.uniform(.055, .075), 6, farben[i % len(farben)], auf=.3, seed=i + seed)
    a += (K + B).r(0, dr, 0).t(x, y, z)


# ---------------------------------------------------------------- Wasser, Licht, Seile
def wasserflaeche(form, y, c=WASSER, stoff='weiss', zelle=None):
    """Ebene Wasserfläche aus einem Vieleck (x, z), fein geteilt für weiche Schatten am Ufer."""
    F = sg.Polygon(form).buffer(0); zelle = zelle or je(voll=.30, pc=.50, q=.95, pcf=9, qf=9); x0, z0, x1, z1 = F.bounds; nx, nz = max(1, int(round((x1 - x0) / zelle))), max(1, int(round((z1 - z0) / zelle))); P, I = [], []; n = 0
    for i in range(nx):
        for j in range(nz):
            b = sg.box(x0 + (x1 - x0) * i / nx, z0 + (z1 - z0) * j / nz, x0 + (x1 - x0) * (i + 1) / nx, z0 + (z1 - z0) * (j + 1) / nz).intersection(F)
            for t in getattr(b, 'geoms', [b]):
                if t.geom_type != 'Polygon' or t.area < 1e-5: continue
                Q = np.array(t.exterior.coords)[:-1]; Q = Q if t.exterior.is_ccw else Q[::-1]; f = earcutq(Q) if len(Q) > 3 else np.array([[0, 1, 2]]); P.append(Q); I.append(f[:, ::-1] + n); n += len(Q)
    P = np.concatenate(P); I = np.concatenate(I); K = np.round(P * 1e3).astype(np.int64); _, i, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); P = P[i]; I = inv.reshape(-1)[I]
    return M(np.stack([P[:, 0], np.full(len(P), y), P[:, 1]], 1), np.tile([0, 1., 0], (len(P), 1)), uv(stoff, P[:, 0], P[:, 1], 0, .3), np.tile(lin(c), (len(P), 1)), None, I)


def wellenringe(P, rr, c='#c8f4f8'): return sum((dreh([(q - .014, 0.), (q, .007), (q + .014, 0.)], je(voll=30, pc=18, q=10) / max(S.q, 1e-6), 'weiss', c, hart=180, laengs=False).t(*p) for p in P for q in rr), M()) if nah() else M()


def strahl(P, b, c=('#e8fbff', '#58c8dc'), dick=.05, seed=1, n=None):
    """Fallendes Wasserband entlang P mit Breite b(t), gewellt, vorn und hinten sichtbar."""
    A = spline(P, je(voll=8, pc=5, q=3, pcf=1, qf=1)); nu, nv = je(voll=16, pc=9, q=5, pcf=2, qf=2), len(A) - 1; B = b if callable(b) else lambda t: b
    q = A[-1] - A[0]; hz = norm(A3(q[0], 0, q[2])) if np.hypot(q[0], q[2]) > 1e-3 else A3(0, 0, 1.); x = np.cross([0, 1., 0], hz)
    def fn(u, v):
        t = np.clip(v, 0, 1) * (len(A) - 1); C = np.stack([np.interp(t, np.arange(len(A)), A[:, k]) for k in range(3)], -1); w = (u - .5) * 2; bb = np.vectorize(B)(v); return C + x * (w * bb / 2)[..., None] + hz * (dick * (1 - w ** 2) + .018 * np.sin(w * 9 + seed) * (1 - w ** 2))[..., None]
    m = flaeche(fn, nq(nu), nq(nv), 'weiss', None, minu=nu, minv=nv, beid=False); u = np.arange(len(m.P)); w = rauschen(m.P * [6, 1.2, 6], 1.3, seed, 2); m.C = np.clip(rampe([c[1], c[0]], np.clip(.45 + .8 * w, 0, 1)), 0, 1); return beide(m, .92)


def lampion(r=.16, c=ROT, c2=None, seed=1):
    """Papierlampion mit Rippen, hängt bei (0, 0, 0)."""
    k = je(voll=30, pc=16, q=9, pcf=5, qf=4); m = dreh(spline([(.05, -.05), (r * .72, -.05 - r * .22), (r, -.05 - r * .9), (r * .72, -.05 - r * 1.58), (.05, -.05 - r * 1.8)], je(voll=6, pc=3, q=2, pcf=1, qf=1)), nq(k), 'papier', c, hart=180, mod=(lambda w, y: 1 + .035 * np.cos(12 * w)) if pc_() else None); y = (m.P[:, 1:2] + .05 + r * .9) / r; m.C = np.clip(lin(c) * (1.0 - .32 * y ** 2) + lin('#fff0b0') * .28 * np.clip(1 - y ** 2 * 1.4, 0, 1), 0, 1); m = m.stoff('fenster') if True else m
    m = m + dreh([(.055, -.035), (.055, -.06)], nq(je(voll=12, pc=8, q=5, pcf=4, qf=3)), 'metall', GOLD, 1.) + dreh([(0, -.05 - r * 1.86), (.055, -.05 - r * 1.86), (.055, -.05 - r * 1.76)], nq(je(voll=12, pc=8, q=5, pcf=4, qf=3)), 'metall', GOLD, 1.)
    if nah(): m = m + rohr([(0, 0, 0), (0, -.05, 0)], .006, 5, 'seil', '#ffeab8') + rohr([(0, -.05 - r * 1.84, 0), (0, -.05 - r * 1.84 - .11, 0)], lambda t: .010 + .014 * t, 6, 'seil', c2 or GOLD)
    return m


def kettenlinie(p, q, durch, t): p, q = A3(*p), A3(*q); return p + (q - p) * t - A3(0, durch * 4 * t * (1 - t), 0)
def seil_(p, q, durch=.4, r=.012, n=17, c='#ffeab8'): return rohr([kettenlinie(p, q, durch, t) for t in np.linspace(0, 1, je(voll=n, pc=max(5, n * 2 // 3), q=max(4, n // 3), pcf=3, qf=3))], r, 6, 'seil', c)


def wimpel(a, p, q, n, durch=.45, seed=1, farben=('#ff8054', '#fff4dc', '#4cb0c8', '#f8c050', '#90c8a8'), b=.22, h=.28, gruppen=3):
    """Wimpelkette: Seil fest, dreieckige Fähnchen schwingen in Gruppen."""
    a += seil_(p, q, durch); W = []; r = norm((A3(*q) - A3(*p)) * [1, 0, 1])
    n = je(voll=n, pc=n, q=max(3, n * 2 // 3), pcf=max(2, n // 3), qf=max(2, n // 4)); k = 1 if nah() else 1.6
    for i in range(n):
        o = kettenlinie(p, q, durch, (i + .5) / n); u, v = o - r * b * k / 2, o + r * b * k / 2; s = np.cross(r, [0, 1., 0]) * .03 * (-1) ** i; P = np.array([u, v, (u * .75 + v * .25) - [0, h * k * .5, 0] + s, (u * .25 + v * .75) - [0, h * k * .5, 0] + s, (u + v) / 2 - [0, h * k, 0] - s]); F = np.array([[0, 2, 1], [1, 2, 3], [2, 4, 3]]); N = np.tile(np.cross(r, [0, 1., 0]), (5, 1)); fn = np.cross(P[2] - P[0], P[1] - P[0]); F = F if fn @ N[0] > 0 else F[:, ::-1]
        W.append((beide(M(P, N, uv('samt', np.array([0, b, .25 * b, .75 * b, b / 2]), np.array([0, 0, h / 2, h / 2, h]), 0, .3), np.tile(lin(farben[(i + seed) % len(farben)]), (5, 1)), None, F), .9), o))
    if fern(): a += sum((m for m, _ in W), M()); return
    for j in range(gruppen):
        L = W[j::gruppen]
        if L: a.teil(sum((m for m, _ in L), M()), tuple(np.mean([o for _, o in L], 0)), Motion('starr', osc=4, osc_c=3 + j, axis=tuple(r), ph=j / gruppen))


def regt(a, m, p, mo): a.__iadd__(m) if fern() else a.teil(m, p, mo)


def feuer(a, P, h=.55, r=.16, seed=1, funk=3):
    """Lodernde Flamme an P: versetzt flackernde Zungenbündel und Funken."""
    g = rng(seed)
    for i in range(je(voll=3, pc=2, q=1, pcf=1, qf=1)): m = sum((flamme(h * q, r * (.5 + .4 * q)).r(g.uniform(-14, 14), 0, g.uniform(-14, 14)).t(P[0] + g.uniform(-1, 1) * r * .7, P[1], P[2] + g.uniform(-1, 1) * r * .7) for j, q in enumerate((1., .72, .55)[:je(voll=3, pc=3, q=2, pcf=1, qf=1)])), M()); regt(a, m, tuple(P), flackert(.13, 18 + 4 * i, ph=i * .31))
    if nah():
        for i in range(je(voll=funk, pc=funk, q=1)): p = (P[0] + g.uniform(-r, r), P[1] + h * .4, P[2] + g.uniform(-r, r)); a.teil(kugel(.011, nq(6), 'weiss', '#ffd070').s_(1, 1.7, 1).stoff('flamme').t(*p), p, funkelt(1.1, 5 + i % 4, ph=i * .37 % 1))
    a.licht.append(tuple(P))


def glut(P, r, n, seed=1, c=('#2c2422', '#ff8434', '#ff7020')):
    g = rng(seed); n = je(voll=n, pc=n * 2 // 3, q=max(3, n // 3), pcf=3, qf=2); m = M()
    for i in range(n): q = r * np.sqrt(g.uniform()); w = g.uniform(0, TAU); s = g.uniform(.035, .07) * (r / .4) ** .5 * je(voll=1, pc=1, q=.8); k = g.uniform() < .55; m = m + brocken((s, s * .75, s), seed * 50 + i, 5, 8, 4, .3, c=c[1] if k else c[0], nmin=1, hell=.5, fuss='#d03a10' if k else '#1c1614').stoff('gluehen' if k and pc_() else 'atlas').t(P[0] + np.cos(w) * q, P[1] + g.uniform(0, .04), P[2] + np.sin(w) * q)
    return m


# ---------------------------------------------------------------- Vorräte und Kleinteile
def brot(l=.30, r=.075, seed=1, c=('#a8642c', '#e8a854', '#ffdc98')):
    m = kugel(r, nq(je(voll=18, pc=10, q=7, pcf=5, qf=4)), 'pilz', None, sy=.72).s_(1, 1, l / 2 / r); m.C = np.clip(rampe(c, .5 + .5 * m.P[:, 1] / r + .12 * rauschen(m.P, 14, seed, 2)), 0, 1)
    if nah(): m = m + sum((quader(r * 1.1, .010, .016, 'pilz', 0, 0, '#ffe8b8').r(0, 28, 0).t(0, r * .70 * np.sqrt(max(.05, 1 - (z / (l / 2)) ** 2)), z) for z in np.linspace(-l * .30, l * .30, 4)), M())
    return m


def laib(r=.12, seed=1, c=('#8c5024', '#d08c44', '#f8cc84')): m = kugel(r, nq(je(voll=20, pc=11, q=8, pcf=5, qf=4)), 'pilz', None, sy=.55); m.C = np.clip(rampe(c, .35 + .6 * m.P[:, 1] / r / .55 + .18 * rauschen(m.P, 12, seed, 2)), 0, 1); return m + (sum((quader(r * 1.3, .008, .014, 'pilz', 0, 0, '#ffe8b8').r(0, 90 * i + 45, 0).t(0, r * .545, 0) for i in range(2)), M()) if nah() else M())


def frucht(r=.05, c=ROT, stiel_=True, sy=.92, seed=0): return kugel(r, nq(je(voll=12, pc=8, q=6, pcf=4, qf=4)), 'pilz', c, sy=sy) + (rohr([(0, r * sy * .8, 0), (r * .12, r * sy * 1.25, 0)], r * .07, 5, 'rinde', '#7a5434') if stiel_ and pc_() else M())


def haufen(n, r, h, fr, farben, seed=1, eckig=None):
    """Häufchen aus Früchten: untere Lage dicht, nach oben spitz; Grundfläche rund (r) oder eckig (bx, bz)."""
    g = rng(seed); n = je(voll=n, pc=n * 3 // 4, q=max(4, n * 2 // 5), pcf=3, qf=2); k = 1 if S.art != 'q' else 1.25; m = M()
    for i in range(n):
        t = i / n; w = i * GOLDW; q = np.sqrt((i + .5) / n)
        x, z = (np.cos(w) * q * r, np.sin(w) * q * r) if eckig is None else (g.uniform(-1, 1) * eckig[0], g.uniform(-1, 1) * eckig[1]); y = h * (1 - (np.hypot(x / (r if eckig is None else eckig[0]), z / (r if eckig is None else eckig[1])) / 1.42 if eckig else q) ** 2); m = m + frucht(fr * k * g.uniform(.88, 1.1), farben[int(g.integers(len(farben)))], i % 3 == 0, seed=i).r(g.uniform(-30, 30), g.uniform(0, 360), g.uniform(-30, 30)).t(x, y + fr * .5, z)
    return m


def korb(r=.26, h=.24, c='#e8bc78', henkel=True, seed=1):
    """Geflochtener Korb, Boden bei 0."""
    n = je(voll=7, pc=5, q=3, pcf=1, qf=1); m = dreh([(0, .012), (r * .78, .012), (r * .82, .03), (r, h), (r * .95, h), (r * .78, .04), (0, .04)], nq(je(voll=28, pc=16, q=9, pcf=6, qf=5)), 'seil', c, laengs=False, skal=.5)
    if nah():
        for i in range(n): y = .03 + (h - .03) * (i + .5) / n; R = r * (.82 + .18 * y / h) + .012; k = je(voll=49, pc=25, q=13); m = m + rohr([(np.cos(t) * (R + .007 * (-1) ** (j + i)), y, np.sin(t) * (R + .007 * (-1) ** (j + i))) for j, t in enumerate(np.linspace(0, TAU, k)[:-1])], h / n * .42, 5, 'seil', misch(c, '#ffffff', 0) if False else c, geschlossen=True)
        m = m + rohr([(np.cos(t) * r, h, np.sin(t) * r) for t in np.linspace(0, TAU, je(voll=33, pc=17, q=10))[:-1]], .020, 6, 'seil', '#c89458', geschlossen=True)
        if henkel: m = m + rohr([(np.cos(t) * r, h + np.sin(t) * r * 1.05, 0) for t in np.linspace(0, np.pi, je(voll=17, pc=11, q=7))], .018, 6, 'seil', '#c89458')
    return m


def kiste_(b=.6, h=.32, t=.42, c=HELL, seed=1, latten=3):
    """Offene Lattenkiste, Boden bei 0."""
    m = quader(b - .04, .03, t - .04, 'eiche', 0, 0, MITTEL, bs=1).t(0, .03, 0); n = je(voll=latten, pc=latten, q=2, pcf=1, qf=1)
    for i in range(n):
        y = .02 + h * (i + .5) / n; hh = h / n - .018
        for s in (-1, 1): m = m + quader(b, hh, .022, 'eiche', .005 if S.art == 'voll' else 0, 0, c, bs=1).t(0, y, s * t / 2) + quader(.022, hh, t - .02, 'eiche', .005 if S.art == 'voll' else 0, 2, c, bs=1).t(s * (b / 2 - .011), y, 0)
    if nah(): m = m + sum((quader(.045, h, .045, 'eiche', 0, 1, MITTEL, bs=1).t(sx * (b / 2 - .045), h / 2 + .015, sz * (t / 2 - .035)) for sx in (-1, 1) for sz in (-1, 1)), M())
    return m


def sack_(r=.25, h=.56, c='#f0dcb0', offen=None, seed=1):
    """Gefüllter Sack; offen = Farbe des Inhalts."""
    P = [(0, 0), (r * .80, .01), (r, h * .25), (r * .92, h * .52), (r * .66, h * .74), (r * .24, h * .87), (r * .40, h * .97), (r * .22, h), (0, h)] if offen is None else [(0, 0), (r * .82, .01), (r, h * .28), (r * .95, h * .58), (r * .90, h * .76), (r * 1.02, h * .80), (r * .98, h * .86), (r * .82, h * .82), (r * .80, h * .74)]
    m = wackel(dreh(P, nq(je(voll=22, pc=13, q=8, pcf=5, qf=4)), 'samt', c, hart=170), .012, 9, seed); return m + (rohr([(np.cos(t) * r * .27, h * .87, np.sin(t) * r * .27) for t in np.linspace(0, TAU, 9)], .014, 5, 'seil', '#e8b868') if offen is None and nah() else M()) + (dreh([(r * .82, h * .72), (r * .4, h * .80), (0, h * .84)], nq(je(voll=18, pc=11, q=7, pcf=5, qf=4)), 'erde', offen, hart=170, laengs=False) if offen else M())


def fass_(r=.32, h=.86, c=HELL, deckel=True, inhalt=None):
    """Fass mit Dauben und Eisenreifen, Boden bei 0."""
    n = je(voll=16, pc=14, q=9, pcf=6, qf=5); P = [(r * .82, 0), (r * .95, h * .25), (r, h * .5), (r * .95, h * .75), (r * .82, h)]; m = dreh(P, nq(n), 'eiche', c, hart=60 if pc_() else 180, laengs=True)
    if nah():
        for y, q in ((.10, .885), (.32, .978), (.68, .978), (.90, .885)): m = m + ringband(r * q, h * y, .045, .012, EI2, n=nq(je(voll=30, pc=18, q=10)))
    m = m + dreh([(0, h * (.965 if deckel else .80)), (r * .80, h * (.965 if deckel else .80))][::-1], nq(n), 'eiche' if deckel else 'weiss', MITTEL if deckel else inhalt or WASSER, laengs=False) + (dreh([(r * .82, h), (r * .74, h), (r * .74, h * .8)], nq(n), 'eiche', c, laengs=False) if not deckel or pc_() else M()); return m


def krug(r=.09, h=.22, c=TUERKIS, c2=CREME, henkel=True): m = dreh(spline([(0, 0), (r * .62, 0), (r, h * .35), (r * .82, h * .68), (r * .48, h * .84), (r * .60, h), (r * .48, h * .98), (r * .40, h * .84)], je(voll=4, pc=2, q=1, pcf=1, qf=1)), nq(je(voll=22, pc=13, q=8, pcf=5, qf=4)), 'pilz', c, hart=170); y = m.P[:, 1] / h; k = ((y > .38) & (y < .56))[:, None]; m.C = np.where(k, lin(c2), m.C); return m + (rohr(spline([(r * .55, h * .86, 0), (r * 1.25, h * .80, 0), (r * 1.35, h * .55, 0), (r * .95, h * .38, 0)], 3), r * .12, 6, 'pilz', c) if henkel and nah() else M())


def teller(r=.13, c=CREME, rand=TUERKIS): return dreh([(0, .012), (r * .62, .012), (r, .032), (r * 1.0, .038), (r * .60, .024), (0, .024)][::1], nq(je(voll=26, pc=14, q=13, pcf=6, qf=5)), 'pilz', c, hart=60) + (ringband(r * .93, .036, .006, .006, rand, nq(je(voll=26, pc=14, q=9)), .0) if pc_() else M())


def laterne_ding(c=TUERKIS): return laterne_klein(c)


def grasring(a, n, r0, r1, seed=1, h=.34, k=11, frei=None):
    g = rng(seed); P = []
    for i in range(n):
        w = g.uniform(0, TAU); q = g.uniform(r0, r1); p = (np.cos(w) * q, 0, np.sin(w) * q)
        if frei is None or not frei(*p): P.append(p)
    tuffs(a, P, h, k, seed)


def blume_(p, c=('#e05080', '#ffb0c8'), h=.34, r=.055, seed=1, n=6, blatt=3):
    """Einzelne Blume mit Stiel und Blättern."""
    g = rng(seed); p = A3(*p); t = p + [g.uniform(-.06, .06), h, g.uniform(-.06, .06)]; m = stiel([p, (p + t) / 2 + [g.uniform(-.03, .03), 0, g.uniform(-.03, .03)], t], .010, .006) + bluete(t, (g.uniform(-.4, .4), 1, g.uniform(-.4, .4)), r, n, c, auf=.35, seed=seed)
    if nah(): w = g.uniform(0, TAU, blatt); d = np.stack([np.cos(w), 0 * w + .7, np.sin(w)], 1); m = m + blaetter(np.tile(p + [0, h * .25, 0], (blatt, 1)), d, np.tile([0, 1., 0], (blatt, 1)), h * .5, h * .16, np.tile(lin('#6cae40'), (blatt, 1)), 'oval', je(voll=2, pc=1, pcm=0), 'blatt', 'gras', .5, g)
    return m


def schmetterling(c='#ff9a50', c2='#fff0b0'):
    """Schmetterling im Ursprung, Blick +z."""
    f = lambda s: beide(platte(np.array([(0, .01), (.03, .055), (.085, .075), (.10, .035), (.055, .002), (.075, -.035), (.045, -.06), (.012, -.03)]) * [s, 1], .002, 0, 'bluete', c)) if False else flaeche(lambda u, v: np.stack([s * u * (.10 - .03 * v), .045 * np.sin(u * 2) * 1.0, (v - .5) * (.05 + .10 * np.sin(np.pi * np.clip(u * .8 + .2, 0, 1)))], -1), nq(3), nq(2), 'bluete', c, minu=3, minv=2, beid=True); m = f(1) + f(-1); return m + rohr([(0, 0, -.045), (0, .004, .045)], .006, 5, 'eiche', '#5a4038')


def biene(s=1.):
    m = kugel(.030, nq(je(voll=12, pc=8, q=6)), 'pilz', '#f8c040', sy=.9).s_(1, 1, 1.5); st = np.floor((m.P[:, 2] + .06) / .017) % 2; m.C = np.where((st > 0)[:, None], lin('#4a3428'), m.C)
    for q in (-1, 1): m = m + flaeche(lambda u, v: np.stack([q * u * .055, .026 + .022 * u, (v - .5) * .034 * np.sin(np.pi * np.clip(u * .8 + .15, 0, 1))], -1), nq(3), nq(2), 'papier', '#ffffff', minu=3, minv=2, beid=True)
    return m.s_(s, s, s)


# ---------------------------------------------------------------- Bretterwand, Stuhl und Co. (für Hütten und Stuben)
def brettwand(w, h, n, oeffn=(), c=DIELE, giebel=None, d=.05, seed=1, riegel=MITTEL, zier=True):
    """Senkrechte Bretter mit Ausschnitten (x0, y0, x1, y1), Außenseite +z; giebel(x) = Oberkante."""
    g = rng(seed); n = je(voll=n, pc=n, q=max(4, n // 2), pcf=max(2, n // 4), qf=max(2, n // 5)); m = M(); X = sorted({-w / 2, w / 2} | set(np.linspace(-w / 2, w / 2, n + 1).round(3)) | ({v for o in oeffn for v in (o[0], o[2])} if nah() else set()))
    for x0, x1 in zip(X[:-1], X[1:]):
        if x1 - x0 < .02: continue
        xm = (x0 + x1) / 2; o = h if giebel is None else min(giebel(x0), giebel(x1)) + .06; fr = [(0., o)]
        for a0, y0, a1, y1 in (oeffn if nah() else ()):
            if a0 - .001 < xm < a1 + .001: fr = [t for p, q in fr for t in ((p, min(q, y0)), (max(p, y1), q)) if t[1] - t[0] > .02]
        for p, q in fr: m = m + quader(x1 - x0 - .010, q - p, d + (.012 if S.art == 'voll' else 0) * g.uniform(), 'eiche', .006 if S.art == 'voll' else 0, 1, c[int(g.integers(len(c)))], bs=1, tl=3.).t(xm, (p + q) / 2, g.uniform(-.006, .006))
    if zier and nah():
        for a0, y0, a1, y1 in oeffn:
            for s in (-1, 1): m = m + sum((holz((x, max(0, y0), s * (d / 2 + .012)), (x, y1 + .04, s * (d / 2 + .012)), .09, .035, riegel) for x in (a0, a1)), M()) + holz((a0 - .06, y1 + .02, s * (d / 2 + .014)), (a1 + .06, y1 + .02, s * (d / 2 + .014)), .10, .04, riegel) + (holz((a0 - .06, y0 - .02, s * (d / 2 + .014)), (a1 + .06, y0 - .02, s * (d / 2 + .014)), .10, .06, riegel) if y0 > .05 else M())
    return m


def stuhl(c=HELL, sitz=ROT, h=.46, lehne=True):
    """Bauernstuhl mit Herz in der Lehne, Sitzhöhe h, Lehne bei z = -.2."""
    m = quader(.44, .045, .42, 'eiche', .012 if pc_() else 0, 0, c).t(0, h - .02, 0) + sum((holz((sx * .15, h - .04, sz * .14), (sx * .20, 0, sz * .19), .05, .05, MITTEL) for sx in (-1, 1) for sz in (-1, 1)), M())
    if lehne: F = sg.Polygon([(-.17, 0), (.17, 0), (.22, .34), (.12, .46), (0, .50), (-.12, .46), (-.22, .34)]); F = F.difference(sg.Polygon([(0, .17), (.07, .25), (.05, .31), (0, .29), (-.05, .31), (-.07, .25)])) if nah() else F; m = m + _brett(F, .035, c).r(-10, 0, 0).t(0, h, -.18)
    return m + (kissen(.36, .34, .06, 'samt', sitz, je(voll=16, pc=9, q=5)).r(-90, 0, 0).t(0, h + .03, .02) if sitz and nah() else M())


def _brett(F, d, c, stoff='eiche'): q = platte_(F, d, c, stoff); p = q.P; q.U = uv(stoff, p[:, 1], p[:, 0] - p[:, 0].min(), .2, 1.); return q


def tisch(b=1.5, t=.8, h=.76, c=HELL, seed=1):
    n = je(voll=6, pc=5, q=3, pcf=1, qf=1); m = sum((quader(b, .05, t / n - .006, 'eiche', .008 if pc_() else 0, 0, DIELE[(i + seed) % 4], bs=1, tl=2.).t(0, h - .025, -t / 2 + t / n * (i + .5)) for i in range(n)), M())
    for s in (-1, 1): m = m + holz((s * (b / 2 - .24), h - .09, -t / 2 + .05), (s * (b / 2 - .24), h - .09, t / 2 - .05), .08, .08, MITTEL) + sum((holz((s * (b / 2 - .24), h - .10, sz * (t / 2 - .16)), (s * (b / 2 - .16), 0, sz * (t / 2 - .06)), .08, .08, c) for sz in (-1, 1)), M())
    return m + (holz((-b / 2 + .2, .22, 0), (b / 2 - .2, .22, 0), .07, .06, MITTEL) if nah() else M())


def tuch(b, t, fall=.22, c='#fff4dc', c2=ROT, wellen=9, seed=1):
    """Tischtuch über einer Platte b × t (Oberseite y = 0) mit fallendem, welligem Rand und farbigem Saum."""
    if fern(): return quader(b + .04, .03, t + .04, 'samt', 0, 0, c)
    F = [0., .55, 1.]; n = je(voll=96, pc=56, q=28); w = np.linspace(0, TAU, n + 1); q = 1 / np.maximum(abs(np.cos(w)) ** 14 + abs(np.sin(w)) ** 14, 1e-9) ** (1 / 14); R = np.stack([np.cos(w) * q * b / 2, np.sin(w) * q * t / 2], 1); N2 = norm(np.stack([np.cos(w) / b, np.sin(w) / t], 1)); L = [(R * k, np.full(n + 1, .004), c) for k in (0, .5, 1.)] + [(R + N2 * (.012 + (.015 + .05 * k) * (.6 + .4 * np.sin(w * wellen + seed)[:, None])), np.full(n + 1, -fall * k) + .02 * k * np.sin(w * 3 + seed), c if k < .75 else c2) for k in (.1, .5, .8, 1.)]
    P = np.concatenate([np.c_[r[:, 0], y, r[:, 1]] for r, y, _ in L]); C = np.concatenate([np.tile(lin(k), (n + 1, 1)) for _, _, k in L]); i = np.arange(n); I = np.concatenate([np.r_[np.stack([i, i + n + 2, i + n + 1], 1), np.stack([i, i + 1, i + n + 2], 1)] + j * (n + 1) for j in range(len(L) - 1)]); N = normalen(P, I); N[N[:, 1] < -.3] *= -1; C = C * (.88 + .16 * np.clip(N[:, :1] * .4 + N[:, 1:2] * .8, 0, 1)); return beide(M(P, N, uv('samt', P[:, 0] + P[:, 1], P[:, 2] + P[:, 1], 0, .4), np.clip(C, 0, 1), None, I), .8)


def pflasterkreis(R, y, seed=1, farben=('#e4d6bc', '#d4c4a8', '#f0e4cc', '#c8b8a4'), breit=.62, dick=.10, moos=.5):
    """Runder Plattenboden (Oberkante y) aus Ringen unregelmäßiger Steinplatten."""
    g = rng(seed); nr = max(1, int(round(R / breit))); nr = je(voll=nr, pc=nr, q=max(1, int(round(nr * .7))), pcf=1, qf=1); m = M(); E = np.linspace(0, R, nr + 1)
    for j in range(nr):
        r0, r1 = E[j], E[j + 1]; n = 1 if r0 < 1e-6 else max(3, int(round(TAU * r1 / (breit * 1.35 * (1 if S.art != 'q' else 1.4))))); ph = g.uniform(0, 1); v = np.cumsum(np.r_[0, g.uniform(.75, 1.25, n)]); v = v / v[-1] * TAU
        for i in range(n):
            if n == 1: F = sg.Polygon([(np.sin(w) * r1, np.cos(w) * r1) for w in np.linspace(0, TAU, je(voll=17, pc=13, q=9, pcf=11, qf=9))[:-1]])
            else: e = .010 / max(r0, .3); w0, w1 = v[i] + ph + e, v[i + 1] + ph - e; k = je(voll=5, pc=4, q=3); F = sg.Polygon([(np.sin(w) * (r1 - .008), np.cos(w) * (r1 - .008)) for w in np.linspace(w0, w1, k)] + [(np.sin(w) * (r0 + .008), np.cos(w) * (r0 + .008)) for w in np.linspace(w1, w0, max(2, k - 1))])
            q = platte_(F, dick, farben[int(g.integers(len(farben)))], 'stein'); k = (q.P[q.F][:, :, 2] < -dick / 2 + 1e-6).all(1); q.F = q.F[~k]; q.K = q.K[~k]; P = q.P.copy(); q.P = np.stack([P[:, 0], P[:, 2] + y - dick / 2 + g.uniform(-.006, .006), P[:, 1]], 1); q.N = np.stack([q.N[:, 0], q.N[:, 2], q.N[:, 1]], 1); q.F = q.F[:, ::-1]; m = m + q
    o = np.clip(rauschen(m.P, 1.5, seed, 3) * 1.7, 0, 1)[:, None] * moos; m.C = np.clip(m.C * (1 - o) + lin('#8cb848') * o, 0, 1); return m + (dreh([(R - .02, y - .035), (0, y - .035)], nq(je(voll=30, pc=22, q=12)), 'erde', '#c8b8a0', laengs=False) if nah() else M())


def ziegelwand(w, h, d, seed=1, oeffn=(), farben=('#d87858', '#c86848', '#e08c6c', '#b85c44', '#d88868'), zl=.26, zh=.105, fuge='#d8c8b4'):
    """Gemauerte Ziegel (Mitte unten, Sichtseiten +z und ±x) im Läuferverband; oeffn = [(x0, y0, x1, y1)] mit Sturz."""
    g = rng(seed); q = quader(w - .02, h, d - .02, 'putz', 0, 0, fuge) if not oeffn else platte_(loch(sg.box(-w / 2 + .01, 0, w / 2 - .01, h), oeffn), d - .02, fuge, 'putz')
    if fern(): q.C = np.tile(lin(farben[0]), (len(q.P), 1)); return q
    zl *= je(voll=1, pc=1, q=1.5); nr = max(2, int(round(h / (zh * je(voll=1, pc=1, q=1.35))))); hh = h / nr; f = .010; m = q
    def stein(L, c): return quader(L - f, hh - f, .035, 'stein', .008 if S.art == 'voll' else 0, 0, c, skal=.9)
    for r in range(nr):
        y = hh * (r + .5); x = -w / 2 - (zl / 2 if r % 2 else 0)
        while x < w / 2 - .02:
            a, b = max(x, -w / 2), min(x + zl, w / 2); T = [(a, b)]
            for x0, y0, x1, y1 in oeffn:
                if y0 - hh * .4 < y < y1 + hh * .4: T = [t for A, E in T for t in ((A, min(E, x0)), (max(A, x1), E)) if t[1] - t[0] > .04]
            for A, E in T: m = m + stein(E - A, farben[int(g.integers(len(farben)))]).t((A + E) / 2, y, d / 2 + g.uniform(-.004, .004))
            x += zl
        for s in (-1, 1):
            n = max(1, int(round(d / zl))); m = m + sum((stein(d / n, farben[int(g.integers(len(farben)))]).r(0, 90 * s, 0).t(s * (w / 2 + g.uniform(-.004, .004)), y, -d / 2 + d / n * (i + .5)) for i in range(n)), M())
    return m

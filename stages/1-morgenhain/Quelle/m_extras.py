"""Was das Spiel bisher aus Grundformen im Code zusammensetzt: Kürbisse, Wäscheleine, Wespennest, Lagerfeuer, Fallenplatte, Turmausbau, Sockel, Geschosse, Vögel, Falter und Wolken."""
from teile import *
from natur import *
from gestein import *
from dach import *
from m_haeuser import DUNKEL, MITTEL, HELL
from m_steine import tuffs, RUINE, GRAU, BLAU, WARM, HALM
from m_dorf import holz, ringband, nieten, EI, EI2
import sdfn as S3

EF = lambda y, a, b: np.clip((y - a) / (b - a), 0, 1)


# ---------------------------------------------------------------- Kürbisse (Maß im Spiel: Halbmesser 0,30, Höhe 0,43)
def kuerbis(a, seed, sy=0.72, farben=('#7c2c0a', '#d85f12', '#f59022', '#ffc25a'), rippen=11, schief=0.0, stielh=0.15, blatt=True):
    g = np.random.default_rng(seed); R = 0.30; ph = g.uniform(0, TAU); ri = 1 + g.normal(0, 0.05, rippen)
    def form(u, v):
        w = u * TAU; t = v * np.pi; k = (w * rippen / TAU) % 1.0; i = np.floor(w * rippen / TAU).astype(int) % rippen; tal = np.abs(2 * k - 1) ** 3.2; r = R * np.sin(t) ** 0.86 * (1 - 0.115 * tal) * (1 + (ri[i] - 1) * (1 - tal)) * (1 + 0.04 * np.sin(w * 2 + ph)); y = R * sy * (np.cos(t) * (1 - 0.30 * np.exp(-(np.sin(t) / 0.30) ** 2)))
        return np.stack([np.cos(w) * r + schief * y, y + R * sy * 0.74, -np.sin(w) * r], -1)
    m = flaeche(form, rippen * 9, 40, 'pilz', None, beid=False, minu=rippen * 2, minv=6, streu=0); w = np.arctan2(-m.P[:, 2], m.P[:, 0] - schief * (m.P[:, 1] - R * sy * .74)) % TAU; k = (w * rippen / TAU) % 1.0; tal = np.abs(2 * k - 1) ** 2.2; y = m.P[:, 1] / (R * sy * 1.5)
    if (m.N * (m.P - [0, R * sy * .7, 0])).sum() < 0: m.N = -m.N; m.F = m.F[:, ::-1]
    m.C = np.clip(rampe(farben, np.clip(0.80 - 0.62 * tal + 0.16 * rauschen(m.P, 9, seed, 2) + 0.14 * (y - .5), 0, 1)) * (0.72 + 0.28 * EF(y, 0, .35))[:, None], 0, 1); a += m
    y0 = R * sy * (0.74 + 0.70); q = spline([(0, y0 - 0.03, 0), (0.004, y0 + 0.04, 0.006), (0.030, y0 + stielh * 0.72, 0.012), (0.075, y0 + stielh, -0.004)], 5); n = len(q); st = rohr(q, np.interp(np.linspace(0, 1, n), [0, .22, .8, 1], [0.058, 0.030, 0.024, 0.031]), 10, 'halm', None, streu=0); u = EF(st.P[:, 1], y0, y0 + stielh); st.C = rampe(('#2c4a1a', '#5c7a2c', '#9aa24c', '#d8c88c'), np.clip(u * .9 + .18 * np.sin(np.arctan2(st.P[:, 2], st.P[:, 0]) * 6), 0, 1)); a += st
    if blatt and nah():
        w0 = g.uniform(0, TAU); d = np.array([np.cos(w0), 0, np.sin(w0)]); p0 = np.array([0.0, y0 + 0.02, 0]); a += stiel(spline([p0, p0 + d * 0.09 + [0, 0.05, 0], p0 + d * 0.19 + [0, 0.0, 0]], 4), 0.007, 0.005, ('#4a7a2c', '#8ab84a')); a += blaetter(np.array([p0 + d * 0.17]), np.array([d + [0, .05, 0]]), np.array([[0, 1.0, 0]]), np.array([0.20]), np.array([0.20]), np.array([lin('#4c8a34') * g.uniform(.9, 1.1)]), 'oval', mat='atlas', stoff='blatt')
        s = np.linspace(0, 1, je(voll=70, pc=30, q=14)); w = s * TAU * 3.2 + w0 + 2.2; rr = 0.030 * (1 - .45 * s); e = -d * 0.4 + np.array([d[2], 0, -d[0]]); a += rohr(np.stack([e[0] * s * 0.22 + np.cos(w) * rr, y0 + 0.03 - 0.10 * s ** 1.6 + np.sin(w) * rr, e[2] * s * 0.22 + np.cos(w) * rr * .4], 1), 0.0042, 6, 'halm', '#8ab84a')


modell('Kuerbis_1', 'Kürbis', 'Dorf', 'Kürbis (aus Code)', stufen=2, ao=0.10, note='Gerippt, mit Stiel, Blatt und Ranke')(lambda a: kuerbis(a, 1901))
modell('Kuerbis_2', 'Kürbis, flach', 'Dorf', stufen=2, ao=0.10, note='Breite Sorte mit tiefen Rippen')(lambda a: kuerbis(a, 1902, 0.58, ('#6c1c0c', '#b83c14', '#e4661c', '#f8a04c'), 9, 0.0, 0.12))
modell('Kuerbis_3', 'Kürbis, hoch', 'Dorf', stufen=2, ao=0.10, note='Schief gewachsene, helle Sorte')(lambda a: kuerbis(a, 1903, 0.92, ('#8a4a14', '#e08a24', '#fbb848', '#ffe08c'), 12, 0.10, 0.17))


# ---------------------------------------------------------------- Wäscheleine
@modell('Waeschepfosten', 'Wäschepfosten', 'Dorf', 'Wäscheleine (aus Code)', stufen=2, ao=0.25, note='Mit Querholz, Haken und Klammerbeutel')
def waeschepfosten(a):
    a += holz((0, -0.12, 0), (0, 2.22, 0), 0.115, 0.115, DUNKEL, f=0.02); a += holz((0, 2.02, -0.36), (0, 2.02, 0.36), 0.075, 0.065, HELL, n=(1, 0, 0)); a += sum((holz((0, 1.74, s * 0.02), (0, 2.00, s * 0.26), 0.05, 0.05, MITTEL, n=(1, 0, 0)) for s in (-1, 1)), M()); a += dreh([(0, 0.075), (0.04, 0.055), (0.075, 0.0), (0, 0)], 12, 'eiche', MITTEL, laengs=False).t(0, 2.215, 0)
    for z in (0, -0.31, 0.31): a += rohr([(np.cos(t) * 0.026, 2.075 + np.sin(t) * 0.026 + 0.012, z) for t in np.linspace(-1.2, 3.8, je(voll=16, pc=9, q=5))], 0.006, 6, 'metall', EI, 0.7)
    for i in range(4): a += brocken((0.085, 0.06, 0.085), 1910 + i, 8, 14, 5, 0.2, c=GRAU[0], moos=MOOS, mh=.6).t(np.cos(i * 1.57 + .5) * .13, 0.02, np.sin(i * 1.57 + .5) * .13)
    if nah():   # Klammerbeutel
        b = dreh(spline([(0, 0), (0.055, 0.004), (0.082, 0.05), (0.075, 0.12), (0.055, 0.17), (0.062, 0.185)], 3), 18, 'samt', '#e8b86a', hohl=True); a.teil(b.t(0.115, 1.46, 0) + rohr([(0.055, 1.66, 0), (0.115, 1.72, 0.012), (0.17, 1.65, 0)], 0.007, 6, 'seil', '#ffeab8') + sum((quader(0.012, 0.07, 0.014, 'eiche', 0.003, 1, HELL).r(0, 0, 12 - i * 14).t(0.09 + i * 0.022, 1.655, 0.012 * (i % 2)) for i in range(3)), M()), (0.115, 1.74, 0), pendelt(3, 2, (0, 0, 1)))
    tuffs(a, [(0.10, 0, 0.10), (-0.12, 0, 0.05), (0.02, 0, -0.14)], 0.24, 9, 1915)


def leine_y(x, l=4.2, s=0.12): return -s * np.sin(np.pi * np.clip(x / l + .5, 0, 1))
@modell('Leine', 'Wäscheseil', 'Dorf', boden=False, ao=0.0, note='Verdrilltes Seil, 4,2 m, mit Durchhang und Knoten')
def leine(a):
    n = je(voll=180, pc=60, q=14); x = np.linspace(-2.1, 2.1, n)
    if S.art == 'voll': a += sum((rohr(np.stack([x, leine_y(x) + np.cos(x * 95 + p) * 0.0052, np.sin(x * 95 + p) * 0.0052], 1), 0.0062, 6, 'seil', '#fff0cc') for p in (0, TAU / 3, 2 * TAU / 3)), M())
    else: a += rohr(np.stack([x, leine_y(x), 0 * x], 1), 0.0115, 6, 'seil', '#ffeab8')
    for s in (-1, 1): a += sum((rohr([(s * (2.09 - i * .014), np.cos(t) * .017, np.sin(t) * .017) for t in np.linspace(0, TAU, je(voll=13, pc=8, q=6))], 0.006, 5, 'seil', '#ffe0a0') for i in range(3)), M()) + rohr([(s * 2.075, -.01, .012), (s * 2.07, -.07, .02), (s * 2.078, -.13, .016)], 0.0065, 5, 'seil', '#ffeab8')


def klammern(xs, z=0.0):
    m = M()
    for x in xs:
        for s in (-1, 1): m = m + quader(0.013, 0.085, 0.011, 'eiche', 0.003 if S.art == 'voll' else 0, 1, HELL).r(s * 5, 0, 0).t(x, 0.004, z + s * 0.0085)
        if S.art == 'voll': m = m + rohr([(x + 0.0075, 0.012, 0.012 * s) for s in (-1, 1)], 0.003, 5, 'metall', EI, .8)
    return m


def schlauch(prof, h, seed, c, nu=44, nv=30, falten=0.012, dick=0.006, y0=0.0, tiefe=1.0, muster=None, wehen=0.05):
    """Hängendes Kleidungsstück als offener Schlauch: prof = [(v, halbe Breite, halbe Tiefe, Mitte x)]."""
    A = np.array(prof, float); f = lambda i, v: np.interp(v, A[:, 0], A[:, i]); ph = seed * 1.7
    def fn(u, v): w = u * TAU; b, t, x = f(1, v), f(2, v), f(3, v); fa = falten * v * (np.sin(w * 7 + ph) + .6 * np.sin(w * 11 + 2 * ph + v * 3)); return np.stack([x + np.cos(w) * (b + fa), y0 - v * h + 0.012 * v * np.sin(w * 3 + ph), np.sin(w) * (t + fa) * tiefe + wehen * v ** 1.6 * np.sin(v * 2.2 + ph)], -1)
    um = TAU * A[:, 1].mean() * .92
    def col(u, v): q = np.stack([u.ravel() * um, -v.ravel() * h, 0 * u.ravel()], 1); C = np.tile(lin(c), (len(q), 1)); C = muster(q, v.ravel(), C) if muster else C; return (C * (1 - 0.10 * v.ravel())[:, None]).reshape(*u.shape, 3)
    k = 1.9 if muster and S.art == 'voll' else 1; m = flaeche(fn, nu * k, nv * k, 'samt', None, dick=dick if S.art != 'q' else 0, minu=8, minv=4, streu=0, col=col); m.C = np.clip(m.C * (1 + 0.10 * rauschen(m.P, 7, seed, 2))[:, None], 0, 1); return m


def tuchbahn(w, h, seed, c, muster=None, nu=26, nv=30, falten=0.020, dick=0.006, fransen=None):
    ph = seed * 1.3
    def fn(u, v): x = (u - .5) * w * (1 - .05 * np.sin(np.pi * v) * (1 - v)); q = np.abs(2 * u - 1); return np.stack([x, -0.012 - v * h - 0.045 * (1 - (2 * u - 1) ** 2) * (1 - v) ** 3 + 0.010 * v * np.sin(u * 7 + ph), falten * v ** .7 * (np.sin(u * 13 + ph) + .5 * np.sin(u * 23 + 2 * ph + v * 4)) + 0.05 * v ** 1.5 * np.sin(2 * v + ph)], -1)
    def col(u, v): q = np.stack([(u.ravel() - .5) * w, -v.ravel() * h, 0 * u.ravel()], 1); C = np.tile(lin(c), (len(q), 1)); C = muster(q, v.ravel(), C) if muster else C; return C.reshape(*u.shape, 3)
    k = 2.4 if S.art == 'voll' else 1; m = flaeche(fn, nu * k, nv * k, 'samt', None, dick=dick if S.art != 'q' else 0, minu=6, minv=5, streu=0, col=col); m.C = np.clip(m.C * (1 + .08 * rauschen(m.P, 7, seed, 2))[:, None], 0, 1)
    if fransen and nah():
        k = je(voll=int(w / .022), pc=int(w / .045), q=int(w / .10)); e = fn((np.arange(k) + .5) / k, np.ones(k)); m = m + sum((rohr([p, p + [.002, -.025, 0], p + [0, -.05, .004]], .0042, 5, 'seil', fransen) for p in e), M())
    return m


W2 = lambda a, b, t: a * (1 - t[:, None]) + lin(b) * t[:, None]
streifen = lambda c, n, br=.5, ax=1: lambda P, v, C: W2(C, c, (((v if ax else P[:, 0] * 1.0) * n) % 1 < br).astype(float))
def borte(c, v0, v1, z=None):
    def f(P, v, C): C = W2(C, c, ((v > v0) & (v < v1)).astype(float)); return W2(C, z, ((v > v0 + .3 * (v1 - v0)) & (v < v1 - .3 * (v1 - v0)) & ((P[:, 0] * 14) % 1 < .5)).astype(float)) if z else C
    return f
def tupfen(c, n=11, r=.27):
    def f(P, v, C): q = np.stack([P[:, 0] * n, P[:, 1] * n], 1); q[:, 0] += .5 * (np.floor(q[:, 1]) % 2); d = np.hypot(q[:, 0] % 1 - .5, q[:, 1] % 1 - .5); return W2(C, c, EF(d, r + .06, r - .02))
    return f
def karo(c, n=9): return lambda P, v, C: W2(W2(C, c, .5 * ((P[:, 0] * n) % 1 < .5)), c, .5 * ((P[:, 1] * n) % 1 < .5))
def nach(*F):
    def f(P, v, C):
        for q in F: C = q(P, v, C)
        return C
    return f


def waesche(name, de, note=''): return modell(name, de, 'Dorf', stufen=0, boden=False, ao=0.12, note=note or 'Hängt an Klammern und schwingt im Wind')
def haengt(a, m, xs, weg=.05, cyc=3): a.teil(m + klammern(xs), (0, 0, 0), pendelt(5, cyc, (1, 0, 0)))


@waesche('Waesche_Hemd', 'Leinenhemd auf der Leine')
def hemd(a):
    c = '#f6f0e2'; q = borte('#5c94c8', .90, .955, '#fff0c0'); m = schlauch([(0, .150, .012, 0), (.05, .170, .030, 0), (.35, .165, .045, 0), (1, .195, .055, 0)], .60, 1, c, muster=q)
    for s in (-1, 1): b = schlauch([(0, .050, .010, 0), (.12, .056, .024, 0), (1, .062, .032, 0)], .40, 3 + s, c, 24, 20, .007, muster=borte('#5c94c8', .84, .94, '#fff0c0'), wehen=.02); m = m + b.r(0, 0, s * 24).t(s * .150, -.015, 0)
    m = m + rohr([(np.cos(t) * .055, -.012 + .022 * np.sin(t) * (np.sin(t) < 0), np.sin(t) * .016) for t in np.linspace(0, TAU, je(voll=25, pc=13, q=8))], .008, 6, 'samt', '#5c94c8') + sum((kugel(.007, 8, 'eiche', '#8a5a34').t(0, -.06 - i * .05, .040 + i * .004) for i in range(3) if nah()), M()); haengt(a, m, (-.13, .13))


@waesche('Waesche_Hose', 'Arbeitshose auf der Leine')
def hose(a):
    c = '#4c6c9c'; m = schlauch([(0, .150, .012, 0), (.15, .158, .040, 0), (.8, .160, .046, 0), (1, .150, .030, 0)], .24, 5, c, 40, 12, .001, muster=borte('#34506c', 0, .16), wehen=0)
    for s in (-1, 1): m = m + schlauch([(0, .076, .040, 0), (.12, .080, .046, 0), (1, .068, .040, 0)], .54, 6 + s, c, 26, 24, .005, muster=borte('#3c5a80', .92, 1), wehen=.03).t(s * .084, -.20, 0)
    if nah(): m = m + platte(recht2d(.075, .085, .008), .006, .001, 'samt', '#d89a4c').t(.086, -.44, .050) + sum((rohr([(.086 + x, -.44 + y, .055), (.086 + x + d, -.44 + y + e, .055)], .0022, 4, 'seil', '#fff0c0') for x, y, d, e in ((-.034, .04, .018, 0), (.0, .04, .018, 0), (-.034, -.04, .018, 0), (.0, -.04, .018, 0), (-.036, -.02, 0, .018), (.036, 0, 0, .018))), M())
    haengt(a, m, (-.12, .12), cyc=2)


@waesche('Waesche_Kleid', 'Sommerkleid auf der Leine')
def kleid(a):
    q = nach(tupfen('#fff4e0', 13, .22), borte('#fff0dc', .92, .98)); m = schlauch([(0, .105, .012, 0), (.10, .125, .030, 0), (.34, .110, .036, 0), (.40, .115, .038, 0), (1, .245, .090, 0)], .84, 8, '#e4748c', 56, 36, .020, muster=q, wehen=.07); t = np.linspace(0, TAU, je(voll=33, pc=17, q=9)); m = m + rohr(np.stack([np.cos(t) * .118, -.300 + 0 * t, np.sin(t) * .042], 1), .010, 6, 'samt', '#fff0dc')
    for s in (-1, 1): m = m + schlauch([(0, .040, .010, 0), (.5, .060, .034, 0), (1, .046, .026, 0)], .13, 9 + s, '#e4748c', 20, 10, .003, muster=tupfen('#fff4e0', 13, .22), wehen=0).r(0, 0, s * 30).t(s * .108, -.014, 0)
    if nah(): m = m + sum((platte(np.array([[0, 0], [.055, .030], [.050, -.028]]) * [s, 1], .008, .002, 'samt', '#fff0dc').r(0, 0, -s * 14).t(0, -.302, .052) for s in (-1, 1)), M()) + kugel(.012, 8, 'samt', '#fff0dc').t(0, -.302, .056)
    haengt(a, m, (-.085, .085))


@waesche('Waesche_Decke', 'Flickendecke auf der Leine')
def decke(a):
    F = np.array([lin(q) for q in ('#e8a45c', '#6cb0b8', '#d8687c', '#f0d48c', '#8cb468', '#a88cc8')])
    def fl(P, v, C): x = np.floor((P[:, 0] + .40) / .1601).astype(int); y = np.floor(v * 5 - 1e-6).astype(int); d = np.minimum(np.abs((P[:, 0] + .40) / .1601 % 1 - .5), np.abs(v * 5 % 1 - .5)); C = F[(x * 2 + y * 3 + x * y) % 6]; n = np.maximum(np.abs((P[:, 0] + .40) / .1601 % 1 - .5), np.abs(v * 5 % 1 - .5)); return np.where((n > .455)[:, None], lin('#fff2dc') * .9, C) * (1 - .12 * (d < .04))[:, None]
    haengt(a, tuchbahn(.80, .86, 11, '#ffffff', fl, 46, 50, .016, .012, '#ffeccc'), (-.36, 0, .36), cyc=2)


waesche('Waesche_Tuch_1', 'Gestreiftes Tuch auf der Leine')(lambda a: haengt(a, tuchbahn(.52, .62, 12, '#f8f0dc', nach(streifen('#7cb8d4', 7, .42), borte('#4c88ac', .93, 1)), 30, 44, fransen='#f8f0dc'), (-.22, .22)))
waesche('Waesche_Tuch_2', 'Kariertes Tuch auf der Leine')(lambda a: haengt(a, tuchbahn(.46, .54, 13, '#fbeee0', nach(karo('#d86a5c'), borte('#b84c44', .95, 1)), 34, 36), (-.19, .19), cyc=4))
waesche('Waesche_Tuch_3', 'Grünes Tuch auf der Leine')(lambda a: haengt(a, tuchbahn(.56, .70, 14, '#8cbc78', nach(borte('#f8ecc4', .80, .90, '#5c8c50'), borte('#f8ecc4', .06, .10)), 30, 40, fransen='#f8ecc4'), (-.24, .24)))


@waesche('Waesche_Socken', 'Wollsocken auf der Leine')
def socken(a):
    m = M()
    for i, (x, c, d) in enumerate(((-.17, '#e8a45c', '#fff0d4'), (-.05, '#e8a45c', '#fff0d4'), (.08, '#7ca4d0', '#f4f0ff'), (.20, '#7ca4d0', '#f4f0ff'))):
        p = spline([(0, -.005, 0), (0, -.10, .003), (.002, -.20, .006), (.018, -.255, .008), (.060, -.275, .010), (.112, -.272, .012)], 6); s = np.linspace(0, 1, len(p)); q = rohr(p, np.interp(s, [0, .1, .5, .68, .86, .95, 1], [.037, .034, .033, .039, .035, .024, .004]), 16, 'samt', None, quer=np.array([[np.cos(t), .62 * np.sin(t)] for t in np.linspace(0, TAU, 17)[:-1]]) if False else None, streu=0); L = -q.P[:, 1]; C = np.tile(lin(c), (len(q.P), 1)); C = W2(C, d, ((L < .035) | ((L > .07) & (L < .16) & ((L * 45) % 1 < .5)) | (q.P[:, 0] > .092) | ((L > .245) & (q.P[:, 0] < .02))).astype(float)); q.C = C; q.P = q.P * [1, 1, .62]; m = m + q.r(0, 0, (-4, 5, -3, 6)[i]).t(x - .02, 0, 0)
    haengt(a, m, (-.19, -.07, .06, .18), cyc=4)


# ---------------------------------------------------------------- Wespennest (hängt am Ast; Ursprung = Mitte des Nests)
@modell('Wespennest', 'Wespennest', 'Fallen', 'Wespennest (aus Code)', boden=False, ao=0.30, note='Papierschichten, Waben im Einflugloch, wackelt am Ast')
def wespennest(a):
    g = np.random.default_rng(1931); L = je(voll=11, pc=9, q=7); m = M()
    prof = lambda y: .345 * np.sqrt(np.clip(1 - (y / .50) ** 2, 0, 1)) * (1 + .10 * y / .5)
    for i in range(L):
        y1 = .49 - i * .94 / L; y0 = max(-.485, y1 - .94 / L * 1.75); ph = g.uniform(0, TAU); n = int(g.integers(5, 9))
        def fn(u, v, y1=y1, y0=y0, ph=ph, n=n, i=i): w = u * TAU; y = y1 + (y0 - y1) * v + (.018 * np.sin(w * n + ph) + .012 * np.sin(w * 13 + 2 * ph)) * v; r = prof(np.clip(y, -.492, .492)) + .010 + .034 * v ** 1.6 + .006 * np.sin(w * 5 + ph) * v; return np.stack([np.cos(w) * r, y, -np.sin(w) * r], -1)
        s = flaeche(fn, 72, 8, 'papier', None, dick=.008 if S.art != 'q' else 0, minu=14, minv=2, streu=0, beid=False); v = EF(s.P[:, 1], y0 - .02, y1); s.C = np.clip(rampe(('#6c4a28', '#a88050', '#d8b888', '#f4e2b8'), np.clip(.30 + .50 * (1 - v) + .30 * np.sin(s.P[:, 1] * 150 + 3 * rauschen(s.P, 6, i, 2)) * .5 + .22 * rauschen(s.P, 11, 40 + i, 2), 0, 1)) * (.62 + .38 * (1 - v))[:, None], 0, 1); m = m + s
    if (m.N * m.P).sum() < 0 and S.art == 'q': m.N = -m.N; m.F = m.F[:, ::-1]
    # Einflugloch: Wulst, dunkle Höhlung, Waben
    z = .335; m = m + dreh([(.062, -.012), (.082, .012), (.074, .030), (.058, .020), (.052, -.02)], 26, 'papier', '#e8c890', laengs=False).r(90, 0, 0).t(0, -.15, z) + dreh([(.062, .004), (0, .004)], 20, 'weiss', '#1a0e06', laengs=False).r(90, 0, 0).t(0, -.15, z - .004)
    if nah(): m = m + sum((dreh([(.0125, .0), (.0125, .010), (.009, .010), (.009, .0)], 6 / max(S.q, 1e-6), 'papier', '#d89a3c', laengs=False).r(90, 0, 0).t(x, -.15 + y, z + .002) for x, y in [(0, 0)] + [(np.cos(t) * .026, np.sin(t) * .026) for t in np.arange(6) * TAU / 6 + .5]), M())
    y = np.linspace(.44, 1.06, 9); m = m + rohr(np.stack([.014 * np.sin(y * 9), y, .012 * np.cos(y * 7) - .01], 1), np.interp(y, [.44, .56, .9, 1.06], [.090, .030, .020, .028]), 9, 'rinde', '#a07a5a') + rohr([(.0 + np.cos(t) * .040, .985 + .010 * t, np.sin(t) * .040) for t in np.linspace(0, TAU * 1.6, je(voll=30, pc=15, q=8))], .012, 6, 'rinde', '#8a6a4a')
    a.teil(m, (0, 1.0, 0), pendelt(2.5, 3, (0, 0, 1)))
    if nah():   # drei Wespen kreisen
        for i in range(3):
            w = kugel(.022, 10, 'weiss', '#f4b820', sy=1.5).r(90, 0, 0) + kugel(.017, 9, 'weiss', '#2a1a10').t(0, .002, .036) + sum((ringband(.0215 - .002 * k, .0, .008, .0012, '#1c120c', 12, 0).r(90, 0, 0).t(0, 0, -.002 - k * .015) for k in range(2)), M()) + sum((platte(np.array([[0, 0], [.018, .030], [.008, .050], [-.008, .044]]) * [s, 1], .0015, 0, 'weiss', '#e8f4ff').r(-60, 0, -s * 50).t(s * .012, .016, .004) for s in (-1, 1)), M()); r = .50 + .07 * i; an = i * 2.1; a.teil(w.r(0, 90, 0).t(r, (-.18, .12, .30)[i], 0).r(0, np.degrees(an), 0), (0, 0, 0), dreht((3, -4, 2)[i], (0, 1, 0), bob=.03, bob_c=7 + i) if (3, -4, 2)[i] > 0 else dreht(4, (0, 1, 0), bob=.04, bob_c=9), name=f'Wespe{i}')


# ---------------------------------------------------------------- Lagerfeuer, Trittplatte, Pfeilschlitz, Stange
@modell('Lagerfeuer', 'Großes Lagerfeuer', 'Lager', 'Feuerholz (aus Code)', stufen=2, ao=0.5, note='Steinkranz, Scheite, glühende Kohlen, Funken')
def lagerfeuer(a):
    g = np.random.default_rng(1941); n = 13
    for i in range(n): w = (i + g.uniform(-.2, .2)) * TAU / n; b = g.uniform(.13, .19); a += brocken((b, g.uniform(.10, .16), b * g.uniform(.8, 1.1)), 1942 + i, 14, 12, 8, .28, (.8, 1.02), .03, (GRAU, BLAU, WARM)[i % 3][0], (GRAU, BLAU, WARM)[i % 3][1], moos=MOOS if i % 3 == 0 else None, mh=.7, fuss='#3a3230').r(0, np.degrees(w), 0).t(np.cos(w) * .92, .08, np.sin(w) * .92)
    a += dreh(spline([(.86, .012), (.6, .05), (.3, .085), (0, .10)], 4), 40, 'erde', '#5a4c48', laengs=False).f('#4a4040')
    K = []
    for i in range(je(voll=46, pc=22, q=10)):
        r = .55 * np.sqrt(g.uniform()); w = g.uniform(0, TAU); s = g.uniform(.035, .075); gl = g.uniform() < .6; K.append(brocken((s, s * .7, s), 1960 + i, 5, 8, 4, .3, c='#ffb050' if gl else '#2c2422', nmin=1, hell=.5, fuss='#d03a10' if gl else '#1c1614').t(np.cos(w) * r, .085 + g.uniform(0, .04), np.sin(w) * r))
    a += sum(K, M())
    for i in range(6):   # Scheite, oben zusammengelehnt, unten verkohlt
        w = i * TAU / 6 + .3; d = np.array([np.cos(w), 0, np.sin(w)]); q = np.array([d[2], 0, -d[0]]); p = spline([d * .74 + [0, .06, 0], d * .38 + [0, .58, 0] + q * .03, d * .03 + [0, 1.06 + .06 * (i % 3), 0] - q * .10 * (1 if i % 2 else .6), -d * .10 + [0, 1.27 + .10 * (i % 2), 0] - q * .13], 4); k = len(p); s = rohr(p, np.interp(np.linspace(0, 1, k), [0, .5, 1], [.105, .095, .078]), 12, 'rinde', None, streu=0); h = np.clip(s.P[:, 1] / 1.25, 0, 1); br = np.clip(.95 - h * 1.35 + .35 * rauschen(s.P, 6, 1950 + i, 2), 0, 1); s.C = np.clip(misch(rampe(('#7a4c2c', '#b07c4c', '#d8a874'), h), np.tile(lin('#1c1412'), (len(h), 1)), br) + lin('#ff5a14') * (np.clip(rauschen(s.P, 9, 1970 + i, 2) - .25, 0, 1) * 2.4 * EF(h, .55, .1))[:, None], 0, 1); a += s
        e = p[-1]; t = norm(p[-1] - p[-2]); u = norm(np.cross(t, [0, 0, 1.0])); a += dreh([(.076, 0), (.05, .004), (0, .006)], 14, 'eiche', '#f0c890', laengs=False).mat(np.stack([u, t, np.cross(u, t)], 1)).t(*e)
    for i in range(5): w = i * TAU / 5; a.teil(brocken((.018, .018, .018), 1980 + i, 3, 8, 3, c='#ffc060', nmin=1).t(np.cos(w) * .25, .45, np.sin(w) * .25), (np.cos(w) * .25, .45, np.sin(w) * .25), funkelt(1.6, 5 + i % 3, ph=i / 5))


@modell('Trittplatte', 'Trittplatte der Pfeilfalle', 'Fallen', 'Trittplatte (aus Code)', ao=0.12, note='Verwittert, mit gemeißelter Rune; senkt sich beim Betreten')
def trittplatte(a):
    b = .625; N = je(voll=110, pc=40, q=9)
    def hoehe(x, z):
        d = np.maximum(np.abs(x), np.abs(z)); r = np.hypot(x, z); q = np.abs(x) + np.abs(z); R_ = lambda a, w: EF(-np.abs(a), -w * 1.7, -w * .5); y = .100 - .055 * EF(d, b - .045, b) ** 2 - .014 * R_(d - .50, .018) - .016 * R_(q - .40, .030) - .012 * R_(r - .20, .018); P = np.stack([x, 0 * x, z], -1); s = P.shape; return y + .0035 * rauschen(P.reshape(-1, 3), 9, 1, 3).reshape(s[:-1]) - .010 * (np.abs(rauschen(P.reshape(-1, 3), 2.6, 5, 2).reshape(s[:-1])) < .035)
    def fn(u, v): x, z = (u - .5) * 2 * b, (v - .5) * 2 * b; return np.stack([x, hoehe(x, z), -z], -1)
    m = flaeche(fn, N / S.q, N / S.q, 'stein', None, beid=False, minu=6, minv=6, streu=0); x, z = m.P[:, 0], m.P[:, 2]; q = np.abs(x) + np.abs(z); r = np.hypot(x, z); d = np.maximum(np.abs(x), np.abs(z)); R_ = lambda a, w: EF(-np.abs(a), -w * 1.6, -w * .6); ri = np.maximum(np.maximum(R_(d - .50, .024), R_(q - .40, .036)), R_(r - .20, .024)); C = misch(rampe(('#7a7268', '#a49c8c', '#c8c0ac'), .5 + .5 * rauschen(m.P, 3, 3, 3)), np.tile(lin('#4a3a34'), (len(x), 1)), ri * .8); w = np.clip((rauschen(m.P, 3.2, 8, 3) - .12) * 4, 0, 1) * EF(d, .30, .60); m.C = np.clip(misch(C, rampe(MOOS, .5 + .4 * rauschen(m.P, 12, 9, 2)), w), 0, 1)
    if (m.N[:, 1]).mean() < 0: m.N = -m.N; m.F = m.F[:, ::-1]
    a += m; a += sum((quader(2 * b, .15, .02, 'stein', 0, 2, '#8c8478', bs=1).t(0, -.030, b - .008).r(0, 90 * i, 0) for i in range(4)), M())


@modell('Trittplatte_Rahmen', 'Rahmen der Trittplatte', 'Fallen', ao=0.12, note='Kranz aus Randsteinen, bleibt liegen')
def trittrahmen(a):
    g = np.random.default_rng(1991)
    for s in range(4):
        x = np.r_[0, np.cumsum(g.uniform(.8, 1.2, 4))]; x = x / x[-1] * 1.46 - .73
        for i in range(4): a += brocken(((x[i + 1] - x[i]) / 2 - .006, .07, .055), 1992 + s * 7 + i, 9, 14, 5, .12, c=(GRAU, WARM, BLAU)[(s + i) % 3][0], moos=MOOS, mh=.55, unten=.4).t((x[i] + x[i + 1]) / 2, .02 + g.uniform(-.012, .012), .690).r(0, 90 * s, 0)
    tuffs(a, [(.76, .02, .5), (-.74, .02, -.55), (.3, .02, -.77)], .18, 8, 1999)


@modell('Pfeilschlitz', 'Schlitz der Pfeilfalle', 'Fallen', 'Pfeilschlitz (aus Code)', boden=False, wand=True, ao=0.05, note='Eiserner Rahmen im Stein, dahinter die Pfeilspitze')
def pfeilschlitz(a):
    a += platte(recht2d(.40, .24, .03), .05, .010, 'stein', '#8c8478').t(0, 0, -.045); a += quader(.24, .10, .010, 'weiss', 0, 0, '#0a0806').t(0, 0, .006)
    for y in (-.062, .062): a += quader(.30, .026, .030, 'metall', .004, 0, EI2, g=.6).t(0, y, .012)
    for x in (-.135, .135): a += quader(.028, .15, .032, 'metall', .004, 1, EI2, g=.6).t(x, 0, .012)
    a += nieten([((x, y, .030), (0, 0, 1)) for x in (-.135, .135) for y in (-.062, .062)], .010); a += dreh([(0, .055), (.017, .0), (.004, -.004)], 4 / max(S.q, 1e-6), 'metall', '#c8ccd8', 1.0, hart=5).r(90, 0, 0).t(0, 0, .002)


@modell('Stange', 'Fahnenstange', 'Lager', 'Stange (aus Code)', stufen=2, ao=0.3, note='Geschälter Stamm mit Seil, Knochen und Wimpelhaken')
def stange(a):
    y = np.linspace(-.1, 5.2, je(voll=34, pc=16, q=6)); m = rohr(np.stack([.020 * np.sin(y * 1.7), y, .018 * np.cos(y * 1.3)], 1), np.interp(y, [-.1, .3, 5.2], [.105, .088, .064]), 14, 'eiche', None, streu=0); r = np.clip((rauschen(m.P, 2.2, 5, 3) - .02) * 5, 0, 1) * EF(m.P[:, 1], 3.6, 1.2); m.C = misch(rampe(('#6a4428', '#a87c50', '#d4aa78'), .5 + .5 * rauschen(m.P * [3, .6, 3], 3, 6, 2)), np.tile(lin('#4c3020'), (len(r), 1)), r); a += m
    for y0, n in ((4.86, 6), (2.3, 5)): a += sum((rohr([(np.cos(t) * .086 + .02 * np.sin(y0 * 1.7), y0 + i * .024, np.sin(t) * .086 + .018 * np.cos(y0 * 1.3)) for t in np.linspace(0, TAU, je(voll=21, pc=11, q=7))], .012, 6, 'seil', '#ffeab8', geschlossen=False) for i in range(n if nah() else 2)), M())
    a += dreh([(0, .30), (.03, .20), (.062, .06), (.07, 0), (0, 0)], 14, 'eiche', HELL, laengs=True).t(.020 * np.sin(5.2 * 1.7), 5.18, .018 * np.cos(5.2 * 1.3)); tuffs(a, [(.10, 0, .05), (-.10, 0, .04), (0, 0, -.12)], .28, 9, 2003)
    for i in range(5): w = i * TAU / 5; a += brocken((.10, .075, .09), 2005 + i, 9, 13, 6, .25, c=GRAU[0], c2=GRAU[1], moos=MOOS, mh=.6).t(np.cos(w) * .16, .02, np.sin(w) * .16)


# ---------------------------------------------------------------- Turmausbau und Sockel
F2 = 3.14
@modell('Turmausbau', 'Boden, Zwischendecke und Leiter der Wachtürme', 'Architektur', 'Dielen, Balken und Leiter (aus Code)', ao=0.7, note='Steinplatten unten, Dielen mit Luke, Leiter mit Seilbindung')
def turmausbau(a):
    g = np.random.default_rng(2021); n = je(voll=7, pc=6, q=4); xs = np.linspace(-1.95, 1.95, n + 1)
    a += quader(3.94, .05, 3.94, 'erde', 0, 0, '#5a5048').t(0, -.022, 0)
    for i in range(n):
        for j in range(n): h = (xs[1] - xs[0]) / 2 - .008; a += brocken((h, .030, h), 2030 + i * 17 + j, 7, 20, 2, .02, (.96, 1.08), .02, ['#a09888', '#8c867a', '#b4ab98', '#989084'][int(g.integers(4))], hell=.3, nmin=1, fuss='#8a8478').t((xs[i] + xs[i + 1]) / 2, .006 + g.uniform(-.004, .006), (xs[j] + xs[j + 1]) / 2)
    z = -1.92; k = 0
    while z < 1.9:
        b = min(.31, 1.92 - z); x0 = -.72 if z < -.72 else -1.92; c = [DUNKEL, MITTEL, HELL][int(g.integers(3))]
        for u, v in (((x0, 1.92),) if x0 > -1 or S.art == 'q' else ((x0, (o := g.uniform(-.7, .7)) - .004), (o + .004, 1.92))): a += holz((u, F2 - .036, z + b / 2), (v, F2 - .036, z + b / 2), b - .012, .066, c, n=(0, 1, 0), f=.007)
        if S.art == 'voll': a += nieten([((x, F2 - .003, z + b / 2 + s * .08), (0, 1, 0)) for x in (max(x0 + .06, -.66 if x0 > -1 else -1.86), 1.86) for s in (-1, 1)], .009, '#6c6878')
        z += .32; k += 1
    for zz in (-.6, .9): a += holz((-1.94, F2 - .155, zz), (1.94, F2 - .155, zz), .17, .19, DUNKEL, n=(0, 1, 0), f=.02)
    a += holz((-.72, F2 - .125, -1.92), (-.72, F2 - .125, -.62), .10, .12, DUNKEL, n=(0, 1, 0)); a += holz((-1.92, F2 - .036, -.745), (-.70, F2 - .036, -.745), .07, .085, MITTEL, n=(0, 1, 0))
    H = F2 + .75; q = lambda t, x: (x, H * t, -.95 - .77 * t)
    for x in (-1.56, -1.0): a += holz(q(0, x), q(1, x), .085, .062, DUNKEL, n=(0, .3, 1), f=.012)
    for i in range(1, 12):
        t = i / 12.2; a += rohr([q(t, -1.63), q(t + .001, -1.28), q(t, -.93)], .026, 10, 'eiche', HELL if i % 3 else MITTEL)
        if S.art == 'voll' or S.art == 'pc' and i % 2: a += sum((rohr([np.array(q(t, x)) + [np.cos(w) * .0 + (.012 * np.sin(2 * w)), np.cos(w) * .050, np.sin(w) * .050] for w in np.linspace(0, TAU * (1 if S.art == 'pc' else 2), je(voll=22, pc=9))], .008, 5, 'seil', '#ffeab8') for x in (-1.56, -1.0)), M())
    if S.art != 'q': a += rohr(spline([(-.80, F2 + .02, -.80), (-.80, F2 + .10, -.80), (-.80, F2 + .10, -.70), (-.80, F2 + .02, -.70)], 4), .012, 8, 'metall', EI, .7)


def sockel(w, l, seed):
    def bau_(a):
        for r, b, t in ((0, w, l), (90, l, w)):
            for s in (0, 180): a += mauer(b, 1.60, .30, je(voll=4, pc=3, q=2), je(voll=.62, pc=.80, q=1.3), seed + r + s, RUINE, None, '#5a5346', MOOS, je(voll=4, pc=3, q=2), vor=.035, stoff='stein', hell=.24, mh=.7, unten=.5).t(0, -1.62, t / 2 - .16).r(0, r + s, 0)
        a += quader(w - .1, .04, l - .1, 'stein', 0, 0, '#9a9284').t(0, -.045, 0)
    return bau_


for _n, _d, _w, _l in (('Sockel_A', 'Hausfundament groß', 6.5, 8.5), ('Sockel_B', 'Hausfundament quadratisch', 6.5, 6.5), ('Sockel_C', 'Hausfundament schmal', 4.5, 6.5), ('Sockel_Turm', 'Turmfundament', 4.5, 4.5)):
    modell(_n, _d, 'Architektur', 'Fundament (aus Code)', boden=False, ao=0.4, note='Mauerwerk unter dem Boden, sichtbar am Hang')(sockel(_w, _l, 2060 + int(_w * 10 + _l)))


# ---------------------------------------------------------------- Geschosse
@modell('Felsbrocken', 'Felsbrocken des Waldriesen', 'Angriffe', 'Felswurf (aus Code)', boden=False, ao=0.2, note='Aus dem Boden gerissen: Erde, Moos und Wurzeln')
def felsbrocken(a):
    a += brocken((.40, .37, .39), 2081, 26, 9, 14, .35, (.72, .96), .035, WARM[0], WARM[1], moos=MOOS, mh=.35, risse=.03, moosdick=.07); a += brocken((.15, .13, .14), 2082, 12, 10, 8, .3, c=GRAU[0], c2=GRAU[1]).t(.30, -.16, .16)
    e = brocken((.33, .19, .33), 2083, 22, 5, 8, .4, rau=.12, c='#a8744a', c2='#744c30', stoff='erde').t(0, -.25, 0); a += e; g = np.random.default_rng(2084)
    if nah():
        for i in range(je(voll=11, pc=7, q=4)): w = i * 2.4; d = np.array([np.cos(w), 0, np.sin(w)]); p = d * g.uniform(.08, .26) + [0, -.34, 0]; l = g.uniform(.12, .26); a += rohr(spline([p, p + d * .04 + [0, -l * .5, 0], p + d * .02 + [g.uniform(-.06, .06), -l, g.uniform(-.06, .06)]], 4), np.array([.016, .013, .010, .008, .006, .005, .004, .003, .002])[:9] if False else .009, 5, 'rinde', '#b08a60')
        tuffs(a, [(.05, .34, .02), (-.18, .28, .12), (.16, .27, -.16)], .16, 9, 2085)


@modell('Giftdorn', 'Giftdorn des Dornenspähers', 'Angriffe', 'Giftgeschoss (aus Code)', boden=False, ao=0.05, note='Dorn mit Giftblase, fliegt entlang +z')
def giftdorn(a):
    y = np.linspace(-.30, .26, je(voll=22, pc=12, q=6)); s = rohr(np.stack([.008 * np.sin(y * 9), .006 * np.cos(y * 11), y], 1), np.interp(y, [-.30, .10, .26], [.016, .024, .002]), 10, 'rinde', None, streu=0); s.C = rampe(('#3c5a24', '#7a9a3c', '#e4e4a0'), EF(s.P[:, 2], -.3, .26)); a += s
    for i in range(6 if nah() else 3): w = i * 2.4; z = -.16 + i * .045; d = np.array([np.cos(w), np.sin(w), 0]); a += rohr([d * .014 + [0, 0, z], d * .040 + [0, 0, z + .012], d * .058 + [0, 0, z + .034]], np.array([.009, .006, .001]), 6, 'rinde', '#a8b858')
    for i, (x, y_, z, r) in enumerate(((0, 0, .02, .062), (.040, .022, -.04, .034), (-.036, .018, -.02, .030), (.008, -.044, -.05, .032))): k = kugel(r, 18, 'inhalt' if False else 'weiss', '#a8f03c', 0.0); k.C = np.clip(rampe(('#3c7a10', '#8ce024', '#e8ff9a'), .5 + .5 * k.N[:, 1]) * 1.0, 0, 1); a.teil(k.t(x, y_, z), (x, y_, z), pulst(.10, 6 + i))
    for i in range(3): a.teil(kugel(.012 - .002 * i, 8, 'weiss', '#b8f850').t(.01 * i, -.02, -.12 - i * .07), (0, 0, -.1), schwebt(.012, 7 + i))
    f = bluete(np.array([0, 0, -.29]), np.array([0, 0, -1.0]), .07, 5, ('#2c5a1c', '#7ab83c'), auf=.5, mitte='#5a8a2c', mr=.1, mat='atlas') if nah() else M(); a += f


@modell('Fallenpfeil', 'Pfeil der Pfeilfalle', 'Angriffe', 'Fallenpfeil (aus Code)', boden=False, ao=0.0, note='Eisenspitze, Federn, fliegt entlang +z')
def fallenpfeil(a):
    a += rohr([(0, 0, -.42), (0, 0, .30)], .0125, 10, 'eiche', HELL); a += dreh([(0, .13), (.034, .012), (.012, .0), (.012, -.03), (0, -.03)], 4 / max(S.q, 1e-6), 'metall', '#c8ccd8', 1.0, hart=5).r(90, 0, 0).t(0, 0, .32); a += sum((ringband(.0125, 0, .012, .004, '#8a5a34', 12, 0).r(90, 0, 0).t(0, 0, z) for z in (.27, -.20, -.40)), M())
    for i in range(3): a += platte(np.array([[.012, -.20], [.052, -.27], [.056, -.40], [.012, -.385]]), .005, .001, 'samt', ('#d8483c', '#f4e8d0', '#f4e8d0')[i]).r(90, 0, 0).mat(np.diag([1.0, 1, -1])).r(0, 0, 90 + 120 * i) if False else flaeche(lambda u, v, w=np.radians(90 + 120 * i): np.stack([np.cos(w) * (.011 + u * (.020 + .028 * v) ), np.sin(w) * (.011 + u * (.020 + .028 * v)), -.20 - .20 * v - .02 * u], -1), 5, 12, 'samt', ('#d8483c', '#f4e8d0', '#f4e8d0')[i], dick=.003, minu=1, minv=2)


# ---------------------------------------------------------------- Himmel: Vogel, Falter, Wolken
@modell('Vogel', 'Vogel am Himmel', 'Himmel', 'Vogelschwarm (aus Code)', boden=False, ao=0.0, note='Flügel schlagen; im Spiel ein Zeichenaufruf je Teil')
def vogel(a):
    z = np.linspace(-.42, .46, je(voll=20, pc=9, q=6)); b = rohr(np.stack([0 * z, .02 * np.sin(z * 3), z], 1), np.interp(z, [-.42, -.25, .05, .25, .36, .41, .46], [.030, .062, .105, .085, .066, .030, .004]), 14, 'blatt', None, streu=0); b.C = misch(rampe(('#1c2030', '#343c54', '#58688c'), .5 + .5 * b.N[:, 1]), np.tile(lin('#d8c8a8'), (len(b.P), 1)), EF(-b.N[:, 1], .2, .8)); b.C = np.where((b.P[:, 2] > .40)[:, None], lin('#e0a040'), b.C); a += b
    a += sum((flaeche(lambda u, v, s=s: np.stack([s * (.006 + v * .10 + u * .05 * (1 + v)), .004 + 0 * u, -.36 - v * .26 + .05 * u * v], -1), 4, 5, 'blatt', '#2c3448', dick=.008 if S.art == 'voll' else 0, minu=1, minv=2) for s in (-1, 1)), M())
    if nah(): a += sum((kugel(.013, 8, 'weiss', '#0c0c10').t(s * .048, .034, .335) for s in (-1, 1)), M())
    a.teil(fluegel_vogel(1), (.05, .03, 0), pendelt(32, 14, (0, 0, 1)), name='Fluegel1'); a.teil(fluegel_vogel(-1), (-.05, .03, 0), pendelt(-32, 14, (0, 0, 1)), name='Fluegel2')


def fluegel_vogel(s):
    n = je(voll=11, pc=8, q=5); m = flaeche(lambda u, v: np.stack([s * (.03 + u * .62), .03 + .06 * np.sin(np.pi * u) * (1 - v), .17 - .02 * u - v * (.30 - .10 * u) + .05 * np.sin(np.pi * u)], -1), 8, 5, 'blatt', None, dick=.012 if S.art == 'voll' else 0, minu=3, minv=2, streu=0); m.C = rampe(('#58688c', '#2c3448', '#1c2030'), EF(np.abs(m.P[:, 0]), .05, .6))
    for i in range(n):
        t = i / (n - 1); w = np.radians(8 + 78 * t); L = .34 + .26 * np.sin(t * 2.4); p = np.array([s * (.10 + .48 * t), .03 + .06 * np.sin(np.pi * t) * .4, -.04 + .10 * t]); d = np.array([s * np.sin(w), 0, -np.cos(w)]); q = np.array([d[2], 0, -d[0]]); m = m + flaeche(lambda u, v, p=p, d=d, q=q, L=L: p + d * (L * v[..., None]) + q * ((u - .5)[..., None] * (.085 * np.sin(np.pi * np.clip(.18 + .8 * v, 0, 1)))[..., None]) + np.array([0, 1, 0]) * (.02 * v ** 2 - .006 * i)[..., None], 2, 5, 'blatt', ('#28304a', '#1c2234')[i % 2], dick=.006 if S.art == 'voll' else 0, minu=1, minv=2)
    return m


@modell('Falter', 'Schmetterling', 'Himmel', 'Schmetterlinge (aus Code)', boden=False, ao=0.0, note='Helle Flügel, die das Spiel je Falter einfärbt')
def falter(a):
    b = rohr([(0, 0, -.055), (0, .002, -.02), (0, .003, .012), (0, .001, .030), (0, 0, .040)], np.array([.002, .0052, .0068, .0055, .003]), 10, 'samt', '#3a2c28'); a += b
    if nah(): a += sum((rohr(spline([(s * .002, .003, .036), (s * .010, .010, .054), (s * .020, .013, .068)], 4), .0009, 4, 'samt', '#3a2c28') + kugel(.0024, 6, 'samt', '#3a2c28').t(s * .020, .013, .068) for s in (-1, 1)), M())
    for s, n in ((1, 'Fluegel1'), (-1, 'Fluegel2')): a.teil(fluegel_falter(s), (s * .004, 0, 0), pendelt(s * 52, 26, (0, 0, 1)), name=n)


def fluegel_falter(s):
    m = M()
    for R, y in (([(.02, .03), (.075, .088), (.108, .082), (.112, .055), (.095, .018), (.05, -.004), (.012, -.006)], 0.0), ([(.012, -.002), (.06, -.002), (.086, -.018), (.088, -.045), (.070, -.070), (.046, -.074), (.020, -.045), (.006, -.022)], -.0008)):
        R = np.array(R, float); c = np.array([.010, .006 if y == 0 else -.010]); d = R - c; w = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); r = np.hypot(*d.T); o = np.argsort(w); w, r = w[o], r[o]; from scipy.interpolate import PchipInterpolator as Pc; f = Pc(w, r)
        def fn(u, v, w=w, f=f, c=c, y=y): t = w[0] + (w[-1] - w[0]) * v; q = f(t) * (.04 + .96 * u); return np.stack([s * (c[0] + np.cos(t) * q), y + .008 * np.sin(np.pi * u * .8), c[1] + np.sin(t) * q], -1)
        def col(u, v): ad = np.abs(((v * 7) % 1) - .5) > .46; ra = u > .86; pu = (u > .885) & (u < .955) & (np.abs(((v * 9) % 1) - .5) < .22); au = np.hypot((u - .60) * 2.2, (v - .5) * 3.0); q = np.where(ra, .012, np.where(ad & (u > .15), .30, 1.0 - .45 * u ** 2)); q = np.where(pu, .9, q); q = np.where((au < .34) & (y == 0), .02, q); q = np.where((au < .13) & (y == 0), .95, q); return np.repeat(q[..., None], 3, -1)
        m = m + flaeche(fn, je(voll=26, pc=5, q=3) / S.q, je(voll=56, pc=13, q=7) / S.q, 'weiss', None, col=col, dick=.0010 if S.art == 'voll' else 0, minu=2, minv=5, streu=0, beid=S.art != 'voll')
    return m


def wolke(seed, n, breit, hoch, tief):
    """Quellwolke aus verschmolzenen Kugeln; Licht von oben ist in den Farben angelegt."""
    def bau_(a):
        g = np.random.default_rng(seed); Q = []; 
        k0 = int(np.ceil(2.4 * breit / (.42 * hoch)))
        for i in range(k0): x = (i + .5) / k0 * 2 - 1; e = np.sqrt(max(0, 1 - x * x)); r = hoch * (.26 + .30 * e) * g.uniform(.88, 1.1); Q.append((x * breit, r * .62, g.uniform(-.25, .25) * tief * e, r))
        for i in range(n): x = np.clip((i + .5) / n * 1.5 - .75 + g.uniform(-.1, .1), -.8, .8); e = 1 - x * x; r = hoch * g.uniform(.34, .50) * (.6 + .5 * e); Q.append((x * breit, hoch * (.42 + .55 * e * g.uniform(.6, 1.05)), g.uniform(-.3, .3) * tief, r))
        k1 = len(Q)
        for i in range(k1 * 4): q = Q[int(g.integers(k1))]; d = norm(g.normal(size=3) * [1, .9, 1]); d[1] = abs(d[1]) * 1.1 - .12; Q.append((q[0] + d[0] * q[3] * .92, max(.10 * hoch, q[1] + d[1] * q[3] * .92), q[2] + d[2] * q[3] * .92, q[3] * g.uniform(.24, .46)))
        Q = np.array(Q); k = .07 * hoch
        def f(P):
            P = np.asarray(P, float); d = np.full(len(P), 1e9)
            for x, y, z, r in Q: e = np.sqrt((P[:, 0] - x) ** 2 + (P[:, 1] - y) ** 2 + (P[:, 2] - z) ** 2) - r; h = np.clip(.5 + .5 * (d - e) / k, 0, 1); d = d * (1 - h) + e * h - k * h * (1 - h)
            h = np.clip(.5 + .5 * (-(P[:, 1] - .10 * hoch) + d * -1) / (.25 * hoch), 0, 1); b = .06 * hoch - P[:, 1]; w = .16 * hoch; h = np.clip(.5 - .5 * (d - b) / w, 0, 1); d = d * (1 - h) + b * h + w * h * (1 - h)
            return d - .030 * hoch * (1 - 2 * np.abs(rauschen(P, 4.2 / hoch, seed, 2 if S.art == 'voll' else 1)))
        lo, hi = (Q[:, :3] - Q[:, 3:]).min(0) - .1 * hoch, (Q[:, :3] + Q[:, 3:]).max(0) + .1 * hoch; vox = hoch * je(voll=.045, pc=.09, q=.13); m = sdfteil(f, lo, hi, vox, 'weiss', None, tris=je(voll=30000, pc=3400, q=900 / .12)); m.stoff('atlas'); y = EF(m.P[:, 1], 0, hoch * 1.5); L = np.clip(.5 + .5 * (m.N @ norm(np.array([.35, .85, .25]))), 0, 1); m.C = np.clip(rampe(('#93a6c8', '#c8d4e8', '#f4f2f0', '#fffdf6'), np.clip(.10 + .62 * L ** 1.2 + .30 * y, 0, 1)), 0, 1); a += m
    return bau_


for _i, (_n, _b, _h, _t) in enumerate(((5, 2.9, 1.15, 1.2), (4, 2.1, 1.35, 1.1), (7, 4.0, .95, 1.3), (3, 1.3, .80, .9))): modell(f'Wolke_{_i + 1}', ('Quellwolke, breit', 'Quellwolke, hoch', 'Wolkenbank', 'Wölkchen')[_i], 'Himmel', 'Wolken (aus Code)', boden=False, schatten=False, ao=0.0, note='Weich verschmolzen, zieht langsam über den Himmel')(wolke(2101 + _i, _n, _b, _h, _t))

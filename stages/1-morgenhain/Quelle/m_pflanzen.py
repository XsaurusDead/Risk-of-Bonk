"""Büsche, Gräser, Blumen, Stauden, Pilze und der Baumstumpf des Graslands."""
from teile import *
from natur import *
from gestein import brocken, rauschen, MOOS

GRUEN = {'hell': ['#4a7a1c', '#84b02c', '#bcdc50', '#eefa9c'], 'busch': ['#1e5424', '#44903a', '#80c84c', '#c8f07c'], 'hecke': ['#0c4a3c', '#1c7c5c', '#48ac78', '#a4e8b4'], 'gras': ['#2c5e1c', '#5e9e2c', '#a2d048', '#e6f890'], 'riet': ['#3a6a24', '#74a03a', '#b4cc5c', '#eef4a4'],
         'blau': ['#2e6440', '#5c9c6c', '#98c89c', '#dcf0d0'], 'stiel': ['#2c6420', '#7ab84a']}


def busch(a, B, n, la, br, farben, form='oval', seed=1, bl=0, bluete_=None, br_=0.09, zweig='#8a6040', grad=1.3, **k):
    B = np.atleast_2d(np.asarray(B, float)); g = np.random.default_rng(seed + 50)
    if nah():
        for b in B: a += stamm([(b[0] * 0.35, -0.05, b[2] * 0.35), (b[0] * 0.7, b[1] * 0.4, b[2] * 0.7), b[:3]], [0.045, 0.035, 0.015], 7, 'rinde', zweig, rille=0, seg=2, zu=False)
    for i, m in enumerate(krone(B, n, la, br, farben, form, seed, **k)):
        b = B[i]; w = np.arctan2(b[2], b[0] + 1e-6)
        if bl and bluete_:
            z = max(1, int(round(bl * je(voll=1, pc=0.7, pcm=0.5, pcf=0.35, q=0.5, qf=0.3) / len(B)))); d = norm(fib(z * 2, i)[:z] + g.normal(0, 0.2, (z, 3)) + [0, 0.15, 0]); P = b[:3] + d * b[3:] * (beulen(d, i * 1.7 + seed)[0][:, None] + 0.03)
            for p, o in zip(P, d):
                if _innen_frei(p, B, i): m = m + bluete_(p, norm(o + [0, 0.3, 0]), br_ * g.uniform(0.8, 1.2) * (1 if nah() else 1.6), int(g.integers(1e6)))
        a.wiege(m, (b[0], 0.0, b[2]), grad, 2 + i % 3, (np.sin(w), 0, -np.cos(w)), ph=i * 0.29 % 1)


def _innen_frei(p, B, i): d = np.linalg.norm((p - B[:, :3]) / B[:, 3:], axis=1); d[i] = 9; return d.min() > 0.95 if len(B) > 1 else True


@modell('Bloom', 'Goldregen-Busch', 'Büsche', 'RW_Bloom', stufen=1, ao=0.6, note='Wiegt sich; mit weißen Sternblüten')
def bloom(a): busch(a, [[-0.75, 0.95, 0.1, 0.70, 0.80, 0.70], [0.05, 1.25, -0.1, 0.80, 0.98, 0.78], [0.82, 0.95, 0.1, 0.70, 0.78, 0.68], [0.1, 0.7, 0.5, 0.65, 0.6, 0.55]], 4200, 0.15, 0.10, GRUEN['hell'], seed=301, bl=26, bluete_=lambda p, o, r, s: bluete(p, o, r, 5, ('#ffe8b0', '#fffdf0'), 'rund', 0.15, 0.7, 1, '#f0b830', 0.3, seed=s))


@modell('Briar', 'Rosendorn', 'Büsche', 'RW_Briar', stufen=1, ao=0.5, note='Wiegt sich; mit roten Heckenrosen')
def briar(a): busch(a, [[-0.45, 0.52, 0.05, 0.50, 0.46, 0.52], [0.10, 0.62, -0.15, 0.55, 0.52, 0.55], [0.52, 0.50, 0.12, 0.46, 0.44, 0.48], [-0.05, 0.42, 0.38, 0.45, 0.38, 0.42]], 3400, 0.12, 0.085, GRUEN['busch'], 'spitz', 311, bl=30, br_=0.10, bluete_=lambda p, o, r, s: bluete(p, o, r, 5, ('#d8281c', '#ff7a4c'), 'keil', 0.25, 0.95, 2, '#ffd24a', 0.24, seed=s))


@modell('Hedge', 'Tannengrüne Hecke', 'Büsche', 'RW_Hedge', stufen=1, ao=0.6, note='Wiegt sich; mit rosa Knospen')
def hedge(a): busch(a, [[-0.62, 0.78, 0.0, 0.56, 0.74, 0.62], [0.05, 0.98, -0.05, 0.62, 0.84, 0.64], [0.68, 0.76, 0.02, 0.55, 0.70, 0.60], [0.05, 0.6, 0.35, 0.6, 0.55, 0.45]], 4200, 0.13, 0.08, GRUEN['hecke'], 'lanze', 321, bl=22, br_=0.075, bluete_=lambda p, o, r, s: bluete(p, o, r, 5, ('#f08a9a', '#ffd8d0'), 'keil', 0.4, 0.9, 1, '#ffe08a', 0.26, seed=s))


@modell('Bush_Common_Flowers', 'Fliederbusch', 'Büsche', stufen=1, ao=0.5, note='Wiegt sich; mit Fliederblüten')
def flieder(a): busch(a, [[-0.3, 0.55, 0.1, 0.52, 0.52, 0.54], [0.32, 0.6, 0.12, 0.54, 0.54, 0.56], [0.0, 0.82, -0.25, 0.56, 0.52, 0.56], [0.02, 0.55, 0.42, 0.46, 0.44, 0.44]], 3400, 0.13, 0.085, GRUEN['busch'], 'spitz', 331, bl=34, br_=0.095, bluete_=lambda p, o, r, s: bluete(p, o, r, 5, ('#a058c8', '#e8b8f8'), 'rund', 0.12, 0.72, 1, '#fff0a0', 0.24, seed=s))


@modell('Bush_Large', 'Großer Waldbusch', 'Büsche', stufen=1, ao=0.8, note='Wiegt sich im Wind')
def grossbusch(a): busch(a, [[-0.65, 1.0, 0.1, 0.92, 0.95, 0.95], [0.7, 1.05, 0.2, 0.92, 0.95, 0.95], [0.05, 1.75, -0.1, 1.0, 1.0, 1.0], [0.1, 1.0, -0.75, 0.9, 0.9, 0.8], [0.05, 0.85, 0.8, 0.85, 0.8, 0.75]], 5600, 0.20, 0.12, LAUB_WALD, 'spitz', 341)


LAUB_WALD = ['#1f5a28', '#4a963a', '#80c44e', '#c2ea7c']


@modell('Bush_Long_2', 'Wilde Säulenranke', 'Büsche', stufen=1, ao=0.4, note='Schwankt im Wind')
def saeulenranke(a):
    g = np.random.default_rng(351); B = [[0.02, 0.35, 0.0, 0.34, 0.30, 0.32]]; n = 5
    a.wiege(krone(B, 700, 0.11, 0.07, LAUB_WALD, 'spitz', 351)[0], (0, 0, 0), 1.2, 3)
    for k in range(n):
        w = k * GOLDW; h = 2.05 - 0.28 * k; q = np.array([np.cos(w), 0, np.sin(w)]); A = spline([q * 0.05, q * 0.14 + [0, h * 0.4, 0], q * 0.10 + [0, h * 0.75, 0], q * (0.18 if k else 0.03) + [0, h, 0]], 4); z = int(130 * anteil() ** 0.7 * (1 - 0.1 * k)) + 3; t = np.sort(g.uniform(0.05, 1, z)); P = np.stack([bei(A, x) for x in t]); ww = np.arange(z) * GOLDW; d = np.stack([np.cos(ww), 0.45 + 0.4 * t, np.sin(ww)], 1); s = min(2.4, anteil() ** -0.35)
        m = blaetter(P, d, norm(np.c_[-d[:, 0] * 0.4, np.ones(z), -d[:, 2] * 0.4]), 0.15 * s * (1.15 - 0.6 * t), 0.075 * s * (1.15 - 0.6 * t), rampe(LAUB_WALD, 0.25 + 0.6 * t + g.normal(0, 0.08, z)), 'lanze', None, 'blatt', 'laub', 0.4, g, licht=norm(d + [0, 0.5, 0]))
        a.wiege(m + stiel(A[::2], 0.012, 0.004, ('#4a6a2a', '#8ab84a'), mat='laub'), (0, 0, 0), 2.2, 2 + k % 3, (np.sin(w), 0, -np.cos(w)), ph=k * 0.21)


@modell('Bush2x2', 'Geschnittene Würfelhecke', 'Büsche', stufen=1, ao=0.5, note='Akkurat geschnitten; Blätter zittern im Wind')
def wuerfelhecke(a):
    g = np.random.default_rng(361); h = np.array([0.86, 0.80, 0.55]); f = anteil(); n = int(4200 * f) + 40; from gestein import wuerfelkugel; V, F = wuerfelkugel(8); E = V[F]; ar = np.linalg.norm(np.cross((E[:, 1] - E[:, 0]) * h, (E[:, 2] - E[:, 0]) * h), axis=1); ar[E[:, :, 1].mean(1) < -0.98] = 0; i = g.choice(len(F), n, p=ar / ar.sum()); b = g.dirichlet((1, 1, 1), n); Q = (E[i] * b[:, :, None]).sum(1); d = np.linalg.norm(Q, ord=8, axis=1)[:, None]; P = Q / d * h; O = norm((Q / d) ** 7 / h); wo = P[:, 1] / h[1]
    s = min(2.6, f ** -0.38); t = norm(np.cross(O, g.normal(0, 1, (n, 3)))); L = norm(t + O * g.uniform(0.1, 0.6, (n, 1))); C = rampe(LAUB_WALD, 0.42 + 0.22 * wo + 0.18 * O[:, 1] + g.normal(0, 0.09, n)); la = 0.115 * s * g.uniform(0.8, 1.2, n); m = blaetter(P + [0, 0.72, 0] - L * la[:, None] * 0.3, L, O, la, la * 0.66, C, 'oval', None, 'blatt', 'laub', 0.7, g, licht=O)
    nk = je(voll=8, pc=5, pcm=3, pcf=2, q=3, qf=2); V, F = wuerfelkugel(nk); r = np.linalg.norm(V, ord=9, axis=1)[:, None]; K = V / r; kk = wuerfeluv(K * h * (0.94 if not fern() else 1.0) + [0, 0.72, 0], norm(K ** 5 / h), F, 'moos'); kk.C = rampe(LAUB_WALD, (0.10 if nah() else 0.36) + 0.2 * kk.N[:, 1] + 0.1 * (kk.P[:, 1] - 0.72)); a.wiege(m + kk.stoff('laub'), (0, 0, 0), 0.4, 3)


@modell('BushRound', 'Kleine Polsterhecke', 'Büsche', stufen=1, ao=0.4, note='Wiegt sich im Wind')
def polsterhecke(a): busch(a, [[0, 0.05, 0, 0.62, 0.36, 0.62]], 1500, 0.12, 0.08, GRUEN['busch'], 'oval', 371, zweig='#6a5038')


# ---------------------------------------------------------------- Gräser
def bueschel(a, n, R, h, br, farben, bieg=(0.2, 0.75), seed=1, grad=2.6, form=None, dreh_=0.25, streu=0.22, extra=None, nick=0.0):
    """n = Halme (voll, pc, pcf, q, qf)"""
    g = np.random.default_rng(seed); z = dict(zip(('voll', 'pc', 'pcf', 'q', 'qf'), n))[{'pcm': 'pcf', 'qm': 'qf'}.get(S.art, S.art)]; w = np.arange(z) * GOLDW + g.uniform(-0.4, 0.4, z); q = np.sqrt((np.arange(z) + 0.5) / z); P = np.stack([np.cos(w) * q * R, np.full(z, -0.02), np.sin(w) * q * R], 1); D = norm(np.stack([np.cos(w), np.zeros(z), np.sin(w)], 1) + g.normal(0, 0.35, (z, 3)) * [1, 0, 1]); hh = h * (1 - streu * q) * g.uniform(0.62, 1.06, z); b = bieg[0] + (bieg[1] - bieg[0]) * q * g.uniform(0.7, 1.25, z); sp = min(3.2, (n[0] / z) ** 0.48)
    m = halme(P, D, hh, br * sp * g.uniform(0.75, 1.2, z), farben, b, None, 'halm', 'gras', seed, form=form, dreh_=dreh_, nick=nick)
    if extra: m = m + extra(P, D, hh, b, g, z)
    a.wiege(m, (0, 0, 0), grad, 3, (0.5, 0, 0.86))


def spitze(P, D, h, b, t=1.0, nick=0.0):
    """Ort und Richtung am Halm (Anteil t) – dieselbe Kurve wie halme()."""
    f = lambda t: P + np.array([0, 1.0, 0]) * (h * (t - (b * 0.42 + nick) * t ** 2.4))[:, None] + D * (h * b * t ** 1.9)[:, None]; e = f(t); return e, norm(f(t + 0.03) - f(t - 0.03))


@modell('Grass', 'Wiesenbüschel', 'Gräser', 'RW_Grass', stufen=2, schatten=False, note='Wiegt sich im Wind (im Spiel über den Wind-Shader)')
def gras(a): bueschel(a, (64, 24, 8, 10, 5), 0.17, 0.92, 0.030, GRUEN['gras'], (0.10, 0.62), 401)


@modell('Sedge', 'Sauergras', 'Gräser', 'RW_Sedge', stufen=2, schatten=False, note='Wiegt sich im Wind')
def sedge(a): bueschel(a, (56, 22, 8, 10, 5), 0.18, 1.22, 0.036, GRUEN['riet'], (0.12, 0.66), 411, dreh_=0.5)


@modell('Fescue', 'Blauschwingel', 'Gräser', 'RW_Fescue', stufen=2, schatten=False, note='Wiegt sich im Wind')
def fescue(a): bueschel(a, (90, 30, 9, 12, 6), 0.13, 0.94, 0.016, GRUEN['blau'], (0.15, 0.85), 421)


@modell('Reed', 'Schilf mit Rohrkolben', 'Gräser', 'RW_Reed', stufen=2, schatten=False, note='Wiegt sich im Wind')
def reed(a):
    def kolben(P, D, h, b, g, z):
        m = M()
        for k in range(je(voll=6, pc=5, pcf=3, q=4, qf=3)):
            w = k * GOLDW; d = np.array([[np.cos(w), 0, np.sin(w)]]); p = d * 0.10; H = np.array([1.62 - 0.09 * k]); B = np.array([0.10 + 0.05 * k]); A = np.array([spitze(p, d, H, B, t)[0][0] for t in np.linspace(0, 1, 6)]); m = m + stiel(A, 0.010, 0.005, ('#5a7a2a', '#c0b060'), seg=2)
            e, r = spitze(p, d, H, B, 0.86); q = dreh(spline([(0, -0.12), (0.024, -0.11), (0.030, -0.06), (0.030, 0.06), (0.024, 0.11), (0, 0.12)], 2) if nah() else [(0, -0.12), (0.03, -0.05), (0.03, 0.06), (0, 0.12)], je(voll=14, pc=8, pcf=4, q=5, qf=3) / max(S.q, 1e-6), 'samt', '#a86434', hart=180).mat(_zu(r[0])).t(*e[0]); m = m + q.stoff('gras')
        return m
    bueschel(a, (46, 20, 8, 9, 5), 0.20, 1.40, 0.034, GRUEN['riet'], (0.06, 0.42), 431, extra=kolben)


def _zu(r): r = r / np.linalg.norm(r); x = np.cross([0, 1.0, 0], r); s = np.linalg.norm(x); x = x / s if s > 1e-6 else np.array([1.0, 0, 0]); z = np.cross(x, r); return np.stack([x, r, z], 1)


def aehren(farben, n, l=0.24, r=0.030, granne=0.10, hoch=0.0):
    def fn(P, D, h, b, g, z):
        e, t = spitze(P, D, h, b, 0.97); m = M(); k = {'voll': 7, 'pc': 3, 'q': 0, 'pcf': 0, 'qf': 0, 'pcm': 0, 'qm': 0}[S.art]
        if not k: return blaetter(e - t * l * 0.35, t, D, l * 1.15, r * 3.4, rampe(farben, g.uniform(0.35, 0.9, z)), 'spitz', 0, 'stroh', 'gras', 0.3, g)
        X = norm(np.cross(t, [0.3, 0.1, 1.0])); Y = np.cross(t, X)
        for i in range(k):
            for s in range(3):
                w = s * TAU / 3 + i * 1.05; d = X * np.cos(w) + Y * np.sin(w); p = e + t * (l * (i / k - 0.35)) + d * r * 0.35; m = m + blaetter(p, norm(t + d * 0.55), d, l * 1.9 / k, r * 1.35, rampe(farben, np.clip(0.25 + 0.6 * i / k + g.normal(0, 0.08, z), 0, 1)), 'oval', je(voll=2, pc=1), 'stroh', 'gras', 0.3, g, falz=-0.35, haeng=-0.1)
                if S.art == 'voll' and granne: m = m + halme(p, d, granne * g.uniform(0.8, 1.2, z) + 0.05, 0.0045, [farben[-1], farben[-1]], 0.4, 2, 'stroh', 'gras', 5, falz=0)
        return m
    return fn


@modell('Wheat', 'Goldweizen', 'Gräser', 'RW_Wheat', stufen=2, schatten=False, note='Wiegt sich im Wind; Ähren mit Grannen')
def wheat(a): bueschel(a, (22, 15, 8, 10, 6), 0.34, 1.42, 0.014, ['#8a7a2c', '#c8a83c', '#ecc85a', '#fbe69a'], (0.03, 0.22), 441, extra=aehren(['#c88a24', '#f0be48', '#fff0b0'], 22), streu=0.15)


@modell('Grass_Wheat', 'Roter Wildweizen', 'Gräser', stufen=2, schatten=False, note='Wiegt sich im Wind')
def wheat2(a): bueschel(a, (26, 16, 8, 10, 6), 0.26, 1.55, 0.016, ['#6a3a18', '#b0641c', '#e8903a', '#ffc87c'], (0.04, 0.30), 451, extra=aehren(['#a8400c', '#ec7a20', '#ffc070'], 26, 0.28, 0.026), streu=0.2)


@modell('Grass_Wide_Tall', 'Breitblattgras', 'Gräser', stufen=2, schatten=False, note='Wiegt sich im Wind')
def breitgras(a): bueschel(a, (26, 14, 7, 8, 5), 0.22, 1.50, 0.115, ['#1c5a1c', '#3c9428', '#7ecc3c', '#d4f67c'], (0.08, 0.42), 461, form=lambda t: np.clip(1.02 - t, 0, 1) ** 0.5 * (0.45 + 1.0 * np.sin(np.pi * np.clip(t, 0, 1) ** 0.8)), dreh_=0.3)


@modell('Grass_Wispy_Tall', 'Goldenes Federgras', 'Gräser', stufen=2, schatten=False, note='Wiegt sich im Wind')
def federgras(a): bueschel(a, (48, 22, 8, 10, 5), 0.16, 1.62, 0.026, ['#5a5a18', '#9c9424', '#d8c044', '#fdf0a0'], (0.10, 0.78), 471, dreh_=0.4)


# ---------------------------------------------------------------- Blumen
def blattpaar(p, w, l, br, farben, g, hoch=0.5, form='spitz', mat='gras', n=1, bieg=0.5):
    d = np.array([[np.cos(w), hoch, np.sin(w)]]); return blaetter(np.atleast_2d(p), d, norm(np.array([[-np.cos(w) * hoch, 1.0, -np.sin(w) * hoch]])), l, br, rampe(farben, g.uniform(0.3, 0.8, 1)), form, je(voll=3, pc=2, pcf=0, q=1, qf=0), 'blatt', mat, 0.35, g, haeng=bieg * 0.5)


def blume(a, x, z, h, kopf, seed, r=0.011, blaetter_=3, bl=(0.20, 0.075), gr=('#2c6420', '#62a83c', '#a4dc64'), neig=0.16, grad=3.0, bein=None, hoch=0.7):
    g = np.random.default_rng(seed); w = g.uniform(0, TAU); d = np.array([np.cos(w), 0, np.sin(w)]) * neig * h; A = np.array([[x, -0.02, z], [x + d[0] * 0.15, h * 0.35, z + d[2] * 0.15], [x + d[0] * 0.5, h * 0.7, z + d[2] * 0.5], [x + d[0], h, z + d[2]]]); m = stiel(A, r * (1 if nah() else 1.8), r * 0.7 * (1 if nah() else 1.8), (gr[0], gr[-1]))
    for k in range(blaetter_ if not fern() else min(1, blaetter_)): p = bei(A, 0.12 + 0.55 * k / max(1, blaetter_)); m = m + blattpaar(p, w + 1.1 + k * GOLDW, bl[0] * g.uniform(0.85, 1.15) * (1.1 - 0.12 * k), bl[1], gr, g, hoch)
    ax = norm(A[-1] - A[-2]); m = m + kopf(A[-1], ax, int(g.integers(1e6)), A); a.wiege(m, (x, 0, z), grad, 2 + seed % 3, (np.sin(w), 0, -np.cos(w)), ph=(seed * 0.37) % 1)


def gruppe(a, n, R, h, kopf, seed, **k):
    g = np.random.default_rng(seed); z = n if nah() else max(3, int(n * 0.7))
    for i in range(z): w = i * TAU / n + g.uniform(-0.25, 0.25); q = R * (0.35 if i == 0 else g.uniform(0.65, 1.0)); blume(a, np.cos(w) * q, np.sin(w) * q, h * g.uniform(0.80, 1.02), kopf, seed + 7 * i + 1, **k)


STERN = lambda p, ax, s, A: bluete(p, ax, 0.21, 8, ('#f0e8dc', '#ffffff'), 'spitz', 0.18, 0.46, 2, '#ffc83c', 0.26, seed=s)
MOHN = lambda p, ax, s, A: bluete(p, ax, 0.23, 5, ('#d83414', '#ff7840'), 'keil', 0.30, 1.15, 2, '#5a3a1c', 0.24, 0.35, seed=s, falz=0.05)
LEIN = lambda p, ax, s, A: bluete(p, ax, 0.21, 6, ('#5a54d8', '#a8b4ff'), 'spitz', 0.24, 0.72, 1, '#ffd24a', 0.24, seed=s)
for k_, de_, kf_, h_ in (('Star', 'Sternblume', STERN, 1.28), ('Poppy', 'Feuermohn', MOHN, 1.52), ('Flax', 'Himmelslein', LEIN, 1.36)):
    modell(k_, de_, 'Blumen', 'RW_' + k_, stufen=2, schatten=False, note='Nickt im Wind')(lambda a, kf=kf_, h=h_, k=k_: blume(a, 0, 0, h, kf, 500 + len(k)))
    modell(k_ + 'Group', de_ + ', Gruppe', 'Blumen', 'RW_' + k_ + 'Group', stufen=2, schatten=False, note='Sechs Blüten, jede nickt für sich')(lambda a, kf=kf_, h=h_, k=k_: gruppe(a, 6, 0.62, h, kf, 520 + 40 * len(k)))


def dolde(p, ax, s, A, r=0.27, n=46, farben=('#8a4cc0', '#dcaaf8')):
    g = np.random.default_rng(s); z = je(voll=n, pc=20, pcf=7, q=10, qf=6); d = fib(z, s) * [1, 0.85, 1]; d = d[d[:, 1] > -0.75]; c = p + ax * r * 0.35; gr = (n / z) ** 0.5; m = kugel(r * 0.72, je(voll=12, pc=8, q=6, pcf=5, qf=4) / max(S.q, 1e-6), 'moos', '#5c3a84').t(*c).stoff('gras') if nah() else M(); K = 4; L = []; O = []; P = []; C = []
    for q in d:
        o = norm(q); x = norm(np.cross(o, [0.2, 1.0, 0.3])); y = np.cross(o, x); w0 = g.uniform(0, TAU); t = g.uniform(0.2, 1); kk = K if nah() else 3
        for j in range(kk): w = w0 + j * TAU / kk; P.append(c + q * r * g.uniform(0.92, 1.05)); L.append(x * np.cos(w) + y * np.sin(w) + o * 0.25); O.append(o); C.append(t + g.uniform(-0.15, 0.15))
    return m + blaetter(np.array(P), np.array(L), norm(np.array(O)), 0.085 * gr, 0.075 * gr, rampe(farben, np.array(C)), 'rund', je(voll=2, pc=1, pcf=0), 'bluete', 'gras', 0.6, g, licht=norm(np.array(O)), quer=1.0)


def kerze_(p, ax, s, A, l=1.15, r=0.15, farben=('#e8a010', '#ffdc48', '#fff6b0')):
    g = np.random.default_rng(s); z = je(voll=130, pc=54, pcf=14, q=24, qf=10); t = (np.arange(z) + 0.5) / z; w = np.arange(z) * GOLDW; B = np.array([bei(A, 1 - (1 - x) * l / A[-1, 1]) for x in t]); rr = r * (1.05 - 0.75 * t); d = np.stack([np.cos(w), 0.10 - 0.65 * (1 - t), np.sin(w)], 1); s_ = (130 / z) ** 0.45
    return blaetter(B + d * 0.01, d, norm(np.stack([np.cos(w) * 0.5, np.ones(z), np.sin(w) * 0.5], 1)), rr * 1.25 * min(1.4, s_), 0.085 * s_ * (1.1 - 0.6 * t), rampe(farben, 0.15 + 0.7 * t + g.normal(0, 0.1, z)), 'spitz', je(voll=2, pc=1, pcf=0), 'bluete', 'gras', 0.5, g, licht=norm(np.stack([np.cos(w), np.full(z, 0.3), np.sin(w)], 1)), quer=1.0, falz=0.3, haeng=0.35)


GROSS = dict(bl=(0.52, 0.24), blaetter_=4, r=0.018, hoch=0.8, neig=0.06, grad=2.0)
modell('Flower_2_Single', 'Fliederdolde', 'Blumen', stufen=2, schatten=False, note='Nickt im Wind')(lambda a: blume(a, 0, 0, 1.38, dolde, 601, **GROSS))
modell('Flower_2_Group', 'Fliederdolden, Gruppe', 'Blumen', stufen=2, schatten=False, note='Drei Dolden, jede nickt für sich')(lambda a: gruppe(a, 3, 0.45, 1.25, dolde, 611, **GROSS))
modell('Flower_4_Single', 'Goldkerze', 'Blumen', stufen=2, schatten=False, note='Schwankt im Wind')(lambda a: blume(a, 0, 0, 2.32, kerze_, 621, **{**GROSS, 'bl': (0.62, 0.22)}))
modell('Flower_4_Group', 'Goldkerzen, Gruppe', 'Blumen', stufen=2, schatten=False, note='Drei Kerzen, jede schwankt für sich')(lambda a: gruppe(a, 3, 0.45, 2.25, kerze_, 631, **{**GROSS, 'bl': (0.60, 0.21)}))


def kleeblatt(p, r, farben, seed, n=4, neig=0.12, stoff='blatt', form='keil', hell=0.0):
    g = np.random.default_rng(seed); w = np.arange(n) * TAU / n + g.uniform(0, 1); ax = norm(np.array([g.normal(0, neig), 1.0, g.normal(0, neig)])); x = norm(np.cross(ax, [0, 0.1, 1.0])); y = np.cross(ax, x); L = x * np.cos(w)[:, None] + y * np.sin(w)[:, None]; return blaetter(np.broadcast_to(p, (n, 3)) + L * 0.01, L + ax * 0.12, np.broadcast_to(ax, (n, 3)), r, r * 1.02, rampe(farben, g.uniform(0.3, 0.85, n) + hell), form, je(voll=3, pc=2, pcf=0, q=1, qf=0), stoff, 'gras', 0.4, g, haeng=0.12)


KLEE = ('#2c6a24', '#5cae38', '#a4e05c', '#e0ffa0')


def bodendecker(a, seed, n, R, r, farben, bl=0, h=0.12):
    g = np.random.default_rng(seed); z = n if nah() else max(4, n // 2)
    for k in range(3):
        m = M()
        for i in range(k, z, 3):
            w = i * GOLDW; q = R * np.sqrt((i + 0.4) / z); p = np.array([np.cos(w) * q, h * g.uniform(0.5, 1.1), np.sin(w) * q]); m = m + kleeblatt(p, r * g.uniform(0.8, 1.15) * (1 if nah() else 1.35), farben, seed + i, 5 if r > 0.15 else 4, 0.2, form='rund' if r > 0.15 else 'keil')
            if nah(): m = m + stiel([p * [0.4, 0, 0.4], p * [0.8, 0.7, 0.8], p], 0.007, 0.005, (farben[0], farben[1]), 5, 2)
            if bl and i % max(1, z // bl) == 0: m = m + bluete(p + [0.03, 0.05, 0.03], norm(np.array([g.normal(0, 0.2), 1, g.normal(0, 0.2)])), 0.115 * (1 if nah() else 1.5), 6, ('#d02818', '#ff7048'), 'spitz', 0.25, 0.7, 2, '#ffd860', 0.24, seed=seed + i)
        a.wiege(m, (0, 0, 0), 0.9, 2 + k, (np.sin(k * 2), 0, np.cos(k * 2)), ph=k * 0.3)


modell('Flower_6', 'Feuerkresse', 'Blumen', stufen=2, schatten=False, note='Zittert im Wind')(lambda a: bodendecker(a, 641, 12, 0.40, 0.155, KLEE, 4))
modell('Flower_6_2', 'Feuerkresse, breit', 'Blumen', stufen=2, schatten=False, note='Zittert im Wind')(lambda a: bodendecker(a, 651, 15, 0.42, 0.155, KLEE, 5))


def riesenklee(a, seed, n, h):
    g = np.random.default_rng(seed)
    for i in range(n if nah() else max(2, n - 1)): w = i * TAU / n + 0.6; blume(a, np.cos(w) * 0.14, np.sin(w) * 0.12, h * (1 - 0.13 * i), lambda p, ax, s, A: kleeblatt(p, 0.26, KLEE, s, 4, 0.10) + kleeblatt(bei(A, 0.62), 0.10, KLEE, s + 1, 4, 0.3) + kleeblatt(bei(A, 0.45), 0.09, KLEE, s + 2, 4, 0.3), seed + i, blaetter_=0, neig=0.18, r=0.010)


modell('Clover_1', 'Riesenklee', 'Stauden', stufen=2, schatten=False, note='Nickt im Wind')(lambda a: riesenklee(a, 661, 3, 1.10))
modell('Clover_2', 'Riesenklee, dicht', 'Stauden', stufen=2, schatten=False, note='Nickt im Wind')(lambda a: riesenklee(a, 671, 4, 1.22))


# ---------------------------------------------------------------- Stauden
def rosette(a, lagen, farben, seed, form=None, grad=1.2, falz=0.35, br=1.0):
    """lagen = [(Anzahl, Länge, Breite, Biegung, Höhe am Stängel, Steilheit)]; Blätter als breite Streifen."""
    g = np.random.default_rng(seed); form = form or (lambda t: (np.clip(t * 6 + 0.35, 0, 1) * np.clip((1.02 - t) * 1.6, 0, 1)) ** 0.75)
    for j, (n, l, b, bi, y, st) in enumerate(lagen):
        n = n if nah() else max(3, int(n * 0.7)); w = np.arange(n) * TAU / n + j * 0.55 + g.uniform(-0.12, 0.12, n); D = np.stack([np.cos(w), np.zeros(n), np.sin(w)], 1); P = D * 0.035 + [0, y, 0]; m = halme(P, D, l * g.uniform(0.88, 1.08, n) * st, b * br * g.uniform(0.9, 1.1, n) * (1 if nah() else 1.25), farben, bi, je(voll=10, pc=6, q=4, pcf=2, qf=2), 'blatt', 'gras', seed + j, falz, 0.45, form, nick=0.05); a.wiege(m, (0, y, 0), grad * (0.7 + 0.3 * j), 2 + j % 3, (np.sin(j), 0, np.cos(j)), ph=j * 0.23)


SPITZROT = ['#3c7a1c', '#84b830', '#c4e058', '#e8d850', '#f0602c']
modell('Plant_1', 'Flammenagave', 'Stauden', stufen=2, schatten=False, note='Blattkranz wippt')(lambda a: rosette(a, [(7, 0.92, 0.20, 0.72, 0.0, 0.95), (6, 1.0, 0.19, 0.38, 0.03, 1.0)], SPITZROT, 701))
modell('Plant_1_Big', 'Große Flammenagave', 'Stauden', stufen=2, schatten=False, note='Blattkränze wippen versetzt')(lambda a: rosette(a, [(8, 1.05, 0.24, 0.85, 0.05, 0.75), (8, 1.15, 0.25, 0.72, 0.35, 0.85), (7, 1.2, 0.24, 0.55, 0.70, 0.95), (6, 1.2, 0.22, 0.32, 1.05, 1.0)], SPITZROT, 711))
modell('Plant_6', 'Feuerbromelie', 'Stauden', stufen=2, schatten=False, note='Blattkranz wippt')(lambda a: rosette(a, [(7, 0.55, 0.17, 0.62, 0.0, 0.8), (7, 0.80, 0.18, 0.36, 0.02, 1.0), (4, 0.88, 0.15, 0.14, 0.03, 1.0)], ['#7a1410', '#c82c18', '#f06028', '#ffb45c'], 721))


@modell('Plant_2', 'Saphirkerze', 'Stauden', stufen=2, schatten=False, note='Wippt im Wind')
def saphir(a): rosette(a, [(6, 0.62, 0.19, 0.95, 0.10, 0.62), (6, 0.58, 0.18, 0.92, 0.40, 0.66), (6, 0.52, 0.16, 0.88, 0.70, 0.70), (5, 0.44, 0.14, 0.82, 0.96, 0.74), (5, 0.36, 0.11, 0.62, 1.16, 0.9), (4, 0.30, 0.09, 0.25, 1.28, 1.0)], ['#10348c', '#1c64d0', '#4a9cf4', '#b4e4ff'], 731); a.wiege(stiel([(0, -0.02, 0), (0.02, 0.7, 0), (0, 1.35, 0)], 0.022, 0.012, ('#103a7a', '#2c74c8')), (0, 0, 0), 0.8, 2)


def staude(a, n, h, R, la, br, farben, seed, form='spitz', je_=5, haengend=0.6, stg=('#2c6420', '#7ab84a'), oben=3, hoch=0.2):
    g = np.random.default_rng(seed)
    for i in range(n if nah() else max(3, int(n * 0.65))):
        w = i * GOLDW; q = R * np.sqrt((i + 0.3) / n); d = np.array([np.cos(w), 0, np.sin(w)]); hh = h * g.uniform(0.75, 1.02) * (1 - 0.25 * q / max(R, 1e-6)); A = np.array([d * q * 0.25 + [0, -0.02, 0], d * q * 0.6 + [0, hh * 0.6, 0], d * q + [0, hh, 0]]); m = stiel(A, 0.011, 0.006, stg); z = je_ if nah() else 2; t = np.linspace(0.45, 1.0, z); P = np.stack([bei(A, x) for x in t]); v = np.arange(z) * GOLDW + w; L = np.stack([np.cos(v), np.full(z, hoch - haengend * 0.4), np.sin(v)], 1)
        m = m + blaetter(P, L, norm(np.c_[np.cos(v) * 0.3, np.ones(z), np.sin(v) * 0.3]), la * g.uniform(0.85, 1.12, z) * (1 if nah() else 1.4), br * (1 if nah() else 1.4), rampe(farben, 0.25 + 0.5 * t + g.normal(0, 0.1, z)), form, je(voll=3, pc=2, pcf=0, q=1, qf=0), 'blatt', 'gras', 0.35, g, haeng=haengend * 0.5); a.wiege(m, tuple(A[0]), 2.0, 2 + i % 3, (np.sin(w), 0, -np.cos(w)), ph=i * 0.17 % 1)


modell('Plant_3', 'Bernsteinblatt', 'Stauden', stufen=2, schatten=False, note='Zittert im Wind')(lambda a: staude(a, 13, 0.55, 0.62, 0.30, 0.14, ['#a84c14', '#ec8c28', '#ffc458', '#fff0a8'], 741, 'spitz', 4, 0.2, ('#7a4a1c', '#d8943c'), hoch=0.45))
modell('Plant_5', 'Herzblattstaude', 'Stauden', stufen=2, schatten=False, note='Zittert im Wind')(lambda a: staude(a, 7, 1.28, 0.42, 0.46, 0.27, ['#1c6428', '#3ca03c', '#7cd05c', '#ccf49c'], 751, 'spitz', 5, 1.0))
modell('Plant_7_Big', 'Veilchenteppich', 'Stauden', stufen=2, schatten=False, note='Zittert im Wind')(lambda a: bodendecker(a, 761, 16, 0.52, 0.17, ('#3c1c84', '#6c3cc4', '#a478f0', '#e0ccff'), 0, 0.17))


def wedel(a, n, l, farben, seed, hoch=0.62, haeng=0.75, br=0.24, paare=15, form='lanze'):
    g = np.random.default_rng(seed); z = n if nah() else max(4, int(n * 0.7))
    for i in range(z):
        w = i * TAU / z + g.uniform(-0.15, 0.15); d = np.array([np.cos(w), 0, np.sin(w)]); s = np.array([-d[2], 0, d[0]]); L = l * g.uniform(0.85, 1.08); t = np.linspace(0, 1, 9); A = d * (L * t ** 1.05)[:, None] + np.array([0, 1.0, 0]) * (L * hoch * (1.7 * t - 1.25 * t ** 2.1 * (0.6 + haeng)))[:, None]; m = stiel(A[::2], 0.012, 0.004, (farben[0], farben[2]), 5, 2) if not fern() else M(); pa = je(voll=paare, pc=9, q=5, pcf=0, qf=0)
        if pa:
            u = np.linspace(0.12, 0.98, pa); P = np.stack([bei(A, x) for x in u]); T = norm(np.stack([bei(A, min(1, x + 0.04)) - bei(A, max(0, x - 0.04)) for x in u])); O = norm(np.cross(np.broadcast_to(s, T.shape), T)); O *= np.sign(O[:, 1:2] + 1e-9); b = br * np.sin(np.clip(0.18 + 0.82 * u, 0, 1) * np.pi) ** 0.65
            for sg in (-1, 1): m = m + blaetter(P, norm(T * 0.45 + s * sg - O * 0.10), O, b, b * (0.30 if pa > 8 else 0.5) * 15 / max(pa, 8) , rampe(farben, 0.2 + 0.6 * u + g.normal(0, 0.06, pa)), form, je(voll=2, pc=1, q=0), 'blatt', 'gras', 0.45, g)
        else: m = m + halme([[0, 0, 0]], [d], L * hoch * 1.35, br * 1.3, farben, 1.45, 3 if S.art == 'pcf' else 2, 'blatt', 'gras', seed, form=lambda t: np.sin(np.pi * np.clip(0.12 + 0.88 * t, 0, 1)) ** 0.7)
        a.wiege(m, (0, 0, 0), 1.5, 2 + i % 3, tuple(s), ph=i * 0.23 % 1)


modell('Fern', 'Rankfarn', 'Stauden', 'RW_Fern', stufen=2, schatten=False, note='Jeder Wedel wippt für sich')(lambda a: wedel(a, 8, 0.98, ['#1c5a24', '#3c9038', '#78c850', '#c8f088'], 771, 0.52, 0.55, 0.21))
modell('Fern_2', 'Goldfarn', 'Stauden', stufen=2, schatten=False, note='Jeder Wedel wippt für sich')(lambda a: wedel(a, 8, 0.92, ['#5a6a14', '#98a424', '#d0d448', '#f6f8a0'], 781, 0.62, 0.5, 0.27, 14, 'oval'))


# ---------------------------------------------------------------- Pilze
def pilz_(p, h, r, c, seed, stiel_='#f4ead6', punkte=0, hut='kegel', neig=0.0, ring_=True, c2=None):
    g = np.random.default_rng(seed); w = g.uniform(0, TAU); d = np.array([np.cos(w), 0, np.sin(w)]) * neig; n = je(voll=36, pc=16, q=9, pcf=7, qf=6) / max(S.q, 1e-6); m = M(); top = np.asarray(p, float) + [d[0], h, d[2]]
    pf = {'kegel': [(0, r * 0.78), (r * 0.30, r * 0.74), (r * 0.68, r * 0.50), (r * 0.94, r * 0.16), (r, 0.0), (r * 0.95, -r * 0.05)], 'flach': [(0, r * 0.36), (r * 0.35, r * 0.35), (r * 0.75, r * 0.22), (r * 0.98, r * 0.02), (r * 0.97, -r * 0.05)], 'glocke': [(0, r * 1.05), (r * 0.32, r * 0.95), (r * 0.66, r * 0.60), (r * 0.90, r * 0.18), (r, -r * 0.08), (r * 0.95, -r * 0.13)]}[hut]
    B = _zu(norm(np.array([d[0] * 2.4, h, d[2] * 2.4]))); sg = 4 if voll() else 2 if S.art != 'qf' else 1; H = dreh(spline(pf, sg), n, 'pilz', c, hart=180); rr = np.linalg.norm(H.P[:, [0, 2]], axis=1) / r; c2_ = lin(c2 or c); H.C = H.C * (1 - 0.30 * rr[:, None] ** 3) if not c2 else H.C * (1 - rr[:, None] ** 2) + c2_ * rr[:, None] ** 2
    if S.art == 'voll': wa = np.arctan2(H.P[:, 2], H.P[:, 0]); f = 1 + 0.035 * np.sin(5 * wa + seed) * rr ** 2 + 0.02 * np.sin(11 * wa) * rr ** 3; H.P[:, 0] *= f; H.P[:, 2] *= f
    m = m + H.mat(B).t(*top)
    if nah():
        u = dreh([(r * 0.95, -r * 0.05), (r * 0.60, r * 0.02), (r * 0.16, r * 0.03)], n * (2 if S.art == 'voll' else 1), 'lamelle', '#fff2da', hart=180, laengs=False, skal=r * 0.6 / 0.0039 / 1.0 if False else 1.0); m = m + u.mat(B).t(*top)
    sr = r * 0.20; m = m + rohr(spline([p, np.asarray(p) + [d[0] * 0.3, h * 0.5, d[2] * 0.3], top], je(voll=6, pc=3, q=2, pcf=1)), lambda t: sr * (1.5 - 0.9 * t + 0.35 * (2 * t - 1) ** 2), je(voll=16, pc=9, q=6, pcf=4, qf=3) / max(S.q, 1e-6), 'pilz', stiel_, zu=False)
    if ring_ and nah(): m = m + dreh(spline([(sr * 0.9, 0.0), (sr * 1.5, -0.01 * h), (sr * 2.0, -0.10 * h)], 2), n * 0.7, 'pilz', '#fff6e6', hart=180, hohl=True).mat(B).t(*(np.asarray(p) + (top - p) * 0.72))
    if punkte:
        z = punkte if nah() else 5; q = fib(z * 2, seed); q = q[q[:, 1] > 0.12][:z]
        for v in q:
            t = np.clip(np.hypot(v[0], v[2]), 0, 0.92); y = np.interp(t * r, [x[0] for x in pf], [x[1] for x in pf]) if False else float(np.interp(t, [x[0] / r for x in pf[:5]], [x[1] for x in pf[:5]])); az = np.arctan2(v[2], v[0]); o = np.array([np.cos(az) * t * r, y, np.sin(az) * t * r]); s = r * g.uniform(0.06, 0.13); no = norm(np.array([np.cos(az) * t, 0.75, np.sin(az) * t])); m = m + dreh([(0, 0.35), (0.6, 0.28), (1.0, -0.12)], je(voll=9, pc=6, q=4, pcf=4) / max(S.q, 1e-6), 'pilz', '#fffaf0', hart=180).s_(s).mat(_zu(no)).mat(B).t(*(top + B @ o))
    return m


@modell('Amanita', 'Fliegenpilze', 'Pilze', 'RW_Amanita', stufen=2, ao=0.2, note='Getupfte Hüte mit Lamellen und Ring')
def amanita(a):
    for p, h, r, s in (((0.0, 0, 0.0), 0.50, 0.30, 1), ((0.36, 0, 0.18), 0.30, 0.19, 2), ((-0.22, 0, 0.24), 0.22, 0.13, 3)): a += pilz_(np.array(p, float) - [0, 0.02, 0], h, r, '#f0401c', s, punkte=15 if s < 3 else 9, neig=0.03, c2='#c41c10')
    if nah(): a.wiege(halme(np.array([[0.1, 0, -0.2], [-0.1, 0, -0.12], [0.2, 0, 0.3], [-0.3, 0, 0.05], [0.45, 0, 0.05]]), np.array([[1, 0, 0], [0, 0, 1], [0.5, 0, 1], [-1, 0, 0], [1, 0, 0.3]]), 0.22, 0.02, GRUEN['gras'], 0.5), (0, 0, 0), 2, 3)


def pilzgruppe(a, L, c, c2=None, hut='kegel', st='#efe6d8', ring_=False, neig=0.05):
    for i, (x, z, h, r) in enumerate(L): a += pilz_(np.array([x, -0.02, z]), h, r, c, 800 + i, st, 0, hut, neig, ring_, c2)


modell('Mushroom_Common', 'Graukappen', 'Pilze', stufen=2, ao=0.15, note='Dünne Stiele, Lamellen')(lambda a: pilzgruppe(a, [(0, 0, 0.32, 0.17), (-0.18, 0.10, 0.26, 0.14), (0.08, -0.24, 0.24, 0.13), (-0.12, -0.22, 0.30, 0.13), (0.10, 0.16, 0.18, 0.11)], '#d8ccc4', '#a89890', 'glocke'))
modell('Mushroom_RedCap', 'Honigkappen', 'Pilze', stufen=2, ao=0.25, note='Ring und Lamellen')(lambda a: pilzgruppe(a, [(0.0, 0.0, 0.62, 0.30), (0.48, 0.30, 0.40, 0.34), (-0.36, 0.12, 0.46, 0.20), (0.05, -0.50, 0.46, 0.24), (0.62, -0.20, 0.28, 0.20)], '#ffb04c', '#d8701c', 'kegel', '#f6e8cc', True))


def konsole(p, w, r, d, c, c2, seed, auf=0.0):
    """Baumpilz-Konsole: halbrunder, welliger Fächer mit heller Kante und Poren unten."""
    g = np.random.default_rng(seed); nu, nv = je(voll=30, pc=14, q=8, pcf=5, qf=4), je(voll=9, pc=5, q=3, pcf=2, qf=2); ph = g.uniform(0, TAU, 3)
    def fn(u, v): b = (u - 0.5) * np.pi * 1.15; q = v ** 0.8; rr = r * q * (1 + 0.07 * np.sin(5 * b + ph[0]) * q + 0.05 * np.sin(9 * b + ph[1]) * q); return np.stack([np.sin(b) * rr * 1.1, d * (0.9 - 0.9 * q ** 3) + 0.05 * r * np.sin(6 * b + ph[2]) * q ** 2 + auf * rr, np.cos(b) * rr * 0.95], -1)
    def un(u, v): P = fn(u, v); q = v ** 0.8; P[..., 1] = P[..., 1] - d * (1.15 - 1.05 * q ** 2) - 0.012 * r; return P
    O = flaeche(fn, nu, nv, 'pilz', c, beid=False, minu=3, minv=2); q = np.clip(np.linalg.norm(O.P[:, [0, 2]], axis=1) / r, 0, 1)[:, None]; O.C = O.C * (1 - q ** 2) + lin(c2) * q ** 2; U = flaeche(lambda u, v: un(1 - u, v), nu, nv, 'pilz', '#fff4dc', beid=False, minu=3, minv=2); 
    for t, s_ in ((O, 1), (U, -1)):   # Oberseite nach oben, Porenseite nach unten
        f_ = np.cross(t.P[t.F[:, 1]] - t.P[t.F[:, 0]], t.P[t.F[:, 2]] - t.P[t.F[:, 0]])
        if f_[:, 1].sum() * s_ < 0: t.F = t.F[:, ::-1]
        t.N = normalen(t.P, t.F)
    m = O + U
    return m.r(0, w, 0).t(*p)


@modell('Mushroom_Laetiporus', 'Schwefelporling', 'Pilze', stufen=2, ao=0.25, note='Gestufte Konsolen, für Stämme')
def laeti(a):
    for i, (x, y, z, w, r, d) in enumerate(((0.0, 0.42, -0.22, 0, 0.52, 0.09), (0.12, 0.22, -0.05, 12, 0.56, 0.10), (-0.22, 0.05, 0.02, -22, 0.46, 0.09), (0.26, -0.05, 0.10, 28, 0.42, 0.08), (0.02, -0.14, 0.20, 4, 0.38, 0.07))): a += konsole((x, y, z), w, r, d, '#f0a038', '#fff0b8', 820 + i)


@modell('Mushroom_Oyster', 'Fliederseitling', 'Pilze', stufen=2, ao=0.35, note='Gestufte Hüte mit Stielen, für Stämme')
def oyster(a):
    for i, (x, y, z, w, r, d) in enumerate(((-0.35, 1.36, 0.15, -14, 0.50, 0.16), (0.30, 1.10, 0.20, 10, 0.48, 0.15), (-0.45, 0.80, 0.10, -30, 0.42, 0.13), (0.62, 0.62, 0.30, 24, 0.55, 0.16), (-0.05, 0.42, 0.35, 0, 0.50, 0.15), (0.35, 0.08, 0.25, 18, 0.36, 0.11), (-0.5, 0.02, 0.2, -24, 0.34, 0.10))): a += konsole((x, y, z), w, r, d, '#cfa4d4', '#f8ecf8', 840 + i, 0.10); a += stamm([(x * 0.55, y - 0.42, -0.1), (x * 0.8, y - 0.2, 0.02), (x, y - 0.02, z + 0.08)], [0.11, 0.09, 0.12], 12, 'pilz', '#f4e8f0', rille=0, zu=False, dunkel=1.0, mat='atlas')


# ---------------------------------------------------------------- Baumstumpf
@modell('Stump', 'Alter Baumstumpf', 'Büsche', 'RW_Stump', ao=0.4, note='Jahresringe, Moos und kleine Triebe')
def stump(a):
    a += stamm([(0, -0.12, 0), (0, 0.2, 0), (0.01, 0.52, 0), (0.02, 0.76, 0)], [0.40, 0.36, 0.34, 0.35], 34, 'rinde', '#a87450', 1.25, 0.34, 6, 0.05, seed=861, zu=False, moos='#6a9a3a'); g = np.random.default_rng(862); n = je(voll=48, pc=22, q=12)
    k = det(8 / max(S.q, 1e-6) * je(voll=1, pc=0.5, q=0.35), 2); r_ = np.linspace(0, 1, k + 1); D = dreh([(0, 0.775)] + [(0.345 * x, 0.775 + 0.010 * np.sin(x * 30) * (S.art == 'voll') - 0.012 * x ** 6) for x in r_[1:]] + [(0.36, 0.74)], n / max(S.q, 1e-6), 'eiche', None, hart=180, laengs=False); q = np.linalg.norm(D.P[:, [0, 2]], axis=1); ring_ = 0.5 + 0.5 * np.cos(q * 118 + 1.5 * np.sin(3 * np.arctan2(D.P[:, 2], D.P[:, 0]))); D.C = rampe(['#e0a45c', '#ffe0a0'], ring_) * (1 - 0.45 * np.clip((q - 0.31) / 0.04, 0, 1))[:, None]; a += D.t(0.02, 0, 0)
    if S.art == 'voll': a += sum((rohr([(0.02, 0.780, 0), (np.cos(w) * 0.2, 0.781, np.sin(w) * 0.2), (np.cos(w) * 0.34, 0.779, np.sin(w) * 0.34)], lambda t: 0.004 * (1 - t) + 0.002, 4, 'erde') for w in (0.5, 2.7, 4.4)), M())
    for x, y, z, s in ((0.30, 0.42, 0.14, 1), (0.34, 0.30, 0.05, 2), (0.26, 0.28, 0.24, 3)): a += konsole((x * 0.92, y, z * 0.92), np.degrees(np.arctan2(x, z)), 0.10 + 0.02 * s, 0.025, '#e8a85c', '#fff0c8', 865 + s)
    a.wiege(halme(np.array([[np.cos(w) * 0.48, 0, np.sin(w) * 0.48] for w in np.arange(je(voll=26, pc=14, q=7)) * GOLDW]), np.array([[np.cos(w), 0, np.sin(w)] for w in np.arange(je(voll=26, pc=14, q=7)) * GOLDW]), 0.26, 0.022, GRUEN['gras'], 0.6), (0, 0, 0), 2, 3)

"""Endboss Azgoroth: Obsidianspeer, Panzerplatten, Feuergeist mit schlagenden Schwingen, Finstersonne. Bausteine aus dem Bosswerk."""
from hilfe import *
GOLDEN = np.pi * (3 - 5 ** .5)


def flamme(a, P, D, l, b, seed=1, n3=3, farben=('#ff5a10', '#ff9a20', '#ffd860')):
    """Büschel aus gekreuzten Flammenblättern an den Punkten P in Richtung D."""
    g = np.random.default_rng(seed); n = len(P); D = norm(np.broadcast_to(np.asarray(D, float), (n, 3)).copy()); O = norm(np.cross(D, g.normal(0, 1, (n, 3)))); k = je(voll=n3, pc=max(2, n3 - 1), q=1); l, b = np.broadcast_to(l, (n,)), np.broadcast_to(b, (n,))
    for i in range(k): w = i * TAU / max(k, 2) / 1.3; O2 = O * np.cos(w) + np.cross(D, O) * np.sin(w); a += blaetter(P, norm(D + O2 * .12 * i), O2, l * (1 - .22 * i), b * (1 - .15 * i), rampe(list(farben), g.uniform(0, 1, n)), form='lanze', stoff='weiss', mat='leucht')


def kugelpunkte(n, ph=0.0):
    k = np.arange(n) + .5; y = 1 - 2 * k / n; r = np.sqrt(np.maximum(0, 1 - y * y)); return np.stack([np.cos(k * GOLDEN + ph) * r, y, np.sin(k * GOLDEN + ph) * r], 1)


def schuppe(s, d, seed, ecken=12, sz=1.0, c='#9a8892', c2='#4a3e48', schnitt=(.66, .92)):
    """Flacher Obsidianstein (halbe Breite s, halbe Dicke d): als runder Stein gerechnet und dann flachgedrückt, eine Stufe gröber geteilt als einzelne Felsen."""
    h = s * .55; n = je(voll=ecken, pc=max(6, ecken * 2 // 3), q=max(2, ecken // 5)); alt = S.art; S.art = {'voll': 'pc', 'pc': 'q'}.get(alt, alt)
    try: return klotz((s, h, s * sz), seed, n, c=c, c2=c2, stoff='obsidian', schief=.32, schnitt=schnitt, tief=-2, bahn=.5).s_(1, d / h, 1)
    finally: S.art = alt


OB, HEISS = ('#6a5a68', '#fff0f8'), ('#ff3a08', '#ffd860')


@modell('G_Speer', 'Obsidianspeer', 'Endboss', None)
def _(a):
    """Bannspeer, 3,1 m lang: Spitze bei y = 0, Schaft nach oben."""
    kl = spitze([0, 1.12, 0], [0, -1, 0], 1.14, .185, 6, OB, 'obsidian', 'atlas', 4, .10, ringe=9, kern=.05); a += kl
    for k in range(je(voll=4, pc=3, q=2)): q = k * 1.7 + .4; a += adern(kl, [[0, y, 0] for y in (1.02, .84, .64, .44, .26)], [np.cos(q), .05, np.sin(q)], .017 - .002 * k, ('#ff7a18', '#ffb040', '#ff5a10', '#ffd070')[k], tol=.06)
    a += brocken((.17, .10, .17), 7, 14, 9, 6, c='#d0b8bc', c2='#70606a', stoff='obsidian', schief=.3).t(0, 1.14, 0) + kugel(.085, je(voll=20, pc=14, q=8), 'lava', '#ffc060').stoff('leucht').t(0, 1.14, .085)
    n = je(voll=7, pc=6, q=4)
    for i in range(n): w = i * TAU / n; d = np.array([np.cos(w), 0, np.sin(w)]); a += dorn([d * .07 + [0, 1.10, 0], d * .25 + [0, 1.16, 0], d * .34 + [0, 1.34, 0], d * .30 + [0, 1.56 + .07 * (i % 2), 0]], .040, .004, je(voll=9, pc=7, q=4), 'obsidian', ('#8a7884', '#fff4fa'), seg=3, seed=i, rille=.05)
    # Schaft aus zwei umeinander gedrehten Strängen, dazwischen eine Glutader
    y = np.linspace(1.16, 2.72, je(voll=40, pc=26, q=11)); w = (y - 1.16) * 5.2
    for s, (c, r, st, mt) in enumerate((('#5a4a56', .044, 'obsidian', 'atlas'), ('#6e5e6a', .040, 'obsidian', 'atlas'), ('#ff8a28', .021, 'lava', 'leucht'))): f = w + (0, np.pi, np.pi / 2)[s]; R = .036 if s < 2 else .046; a += rohr(np.stack([np.cos(f) * R, y, np.sin(f) * R], 1), lambda t, r=r: r * (1 - .35 * t), je(voll=10, pc=8, q=5), st, None).stoff(mt).f(c)
    for h, r in ((1.62, .062), (2.18, .054)): a += dreh([(r, h - .035), (r + .016, h), (r, h + .035)], je(voll=18, pc=12, q=7), 'metall', '#c8862c')
    # Ende: gespaltene Schwanzspitze mit Glut
    for i in range(je(voll=5, pc=4, q=3)): w0 = i * TAU / 5 + .3; d = np.array([np.cos(w0), 0, np.sin(w0)]); a += spitze(d * .03 + [0, 2.66, 0], d * .32 + [0, 1, 0], .30 + .14 * (i % 2), .040, 5, OB, 'obsidian', 'atlas', 40 + i, .1, ringe=3)
    m = je(voll=9, pc=7, q=3); w = np.arange(m) * 2.4; flamme(a, np.stack([np.cos(w) * .05, np.full(m, 2.70), np.sin(w) * .05], 1), np.stack([np.cos(w) * .35, np.ones(m), np.sin(w) * .35], 1), .34, .10, 5)


def panzerplatte(a, seed, stachel):
    """Gewölbte Schuppe aus Obsidian, 1,5 m hoch: Innenseite bei y = 0, außen +y, Spitze der Schuppe zeigt nach -z (unten in der Schale)."""
    g = np.random.default_rng(seed); q = schuppe(.54, .13, seed, 18, 1.24, schnitt=(.62, .92)); r2_ = (q.P[:, 0] / .55) ** 2 + (q.P[:, 2] / .7) ** 2; q.P[:, 1] -= .13 * r2_; q = q.t(0, .13, 0); a += q
    a += (lambda b: (b.P.__setitem__((slice(None), 1), b.P[:, 1] - .13 * ((b.P[:, 0] / .55) ** 2 + (b.P[:, 2] / .7) ** 2)), b)[1])(brocken((.41, .07, .54), seed + 3, 14, 8, 5, c='#ff5a10', c2='#ffc850', stoff='lava', mat='leucht')).t(0, .045, 0)
    # kleinere Schuppen entlang der Mitte und des Randes
    m = je(voll=9, pc=5, q=2)
    for i in range(m): z = .46 - i * .92 / (m - 1); x = (.17 + .10 * np.sin(i * 1.9)) * (1 if i % 2 else -1); s = g.uniform(.11, .17); a += setz(schuppe(s, .05, seed * 7 + i, 10, 1.2, '#b8a4ae', '#5a4c56'), [x, .235 - .13 * ((x / .55) ** 2 + (z / .7) ** 2), z], [x * .5, 1, z * .35])
    # Glutrisse auf der Fläche
    for k in range(je(voll=5, pc=4, q=2)): w = k * 1.31 + seed; P = np.array([[np.cos(w) * t * .46 + g.normal(0, .025), 0, np.sin(w) * t * .60 + g.normal(0, .025)] for t in (.10, .34, .58, .82, .98)]); P[:, 1] = [q.P[((q.P[:, [0, 2]] - r) ** 2).sum(1) + .02 * (q.P[:, 1] < .05) < .006, 1].max(initial=.10) for r in P[:, [0, 2]]] + np.float64(.006); a += ader(P, .020, ('#ff7a18', '#ffb040', '#ff5a10', '#ffa030', '#ff6a10')[k], n=je(voll=6, pc=5, q=4), stoff='lava')
    for i in range(stachel): z = .30 - i * .30; a += spitze([.02 * (-1) ** i, .16, z], [.05 * (-1) ** i, 1, -.55], .62 - .12 * i, .105 - .012 * i, 6, OB, 'obsidian', 'atlas', seed + 20 + i, .14, ringe=6, kern=.05)


@modell('G_Platte1', 'Panzerschuppe', 'Endboss', None)
def _(a): panzerplatte(a, 11, 0)
@modell('G_Platte2', 'Panzerschuppe mit Dornen', 'Endboss', None)
def _(a): panzerplatte(a, 12, 2)


# ---------------------------------------------------------------- Feuergeist: Rumpf und zwei Schwingen (Gelenk im Ursprung), fliegt nach +z
def feder(a, P, D, O, l, b, c, seed=0): a += blaetter(P, D, O, l, b, c, form='lanze', stoff='federkiel' if 'federkiel' in STREIFEN else 'weiss', mat='leucht')


@modell('G_Geist', 'Feuergeist', 'Endboss', None)
def _(a):
    g = np.random.default_rng(3); pf = spline([(0, .02, -1.05), (0, .0, -.55), (0, .03, 0), (0, .10, .45), (0, .30, .78), (0, .48, 1.02), (0, .52, 1.22)], je(voll=6, pc=4, q=2)); prof = lambda t: np.interp(t, [0, .14, .34, .52, .70, .82, .92, 1], [.03, .12, .245, .235, .125, .095, .115, .05]); a += rohr(pf, prof, je(voll=20, pc=14, q=8), 'lava', None).stoff('leucht').f('#ff9a30')
    # Gefieder am Rumpf: dachziegelartig nach hinten
    n = je(voll=150, pc=84, q=22); t = g.uniform(.10, .92, n); w = g.uniform(0, TAU, n); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pf, axis=0), axis=1))]; s /= s[-1]; C = np.stack([np.interp(t, s, pf[:, i]) for i in range(3)], 1); T = norm(np.stack([np.interp(t, s, np.gradient(pf[:, i], s)) for i in range(3)], 1)); Q = norm(np.cross(T, [1, 0, 0])); R = Q * np.cos(w)[:, None] + np.cross(T, Q) * np.sin(w)[:, None]; r = prof(t)
    a += blaetter(C + R * (r * .9)[:, None], norm(-T + R * .28), R, .16 + r * 1.05, .055 + r * .30, rampe(['#ff4a08', '#ff8a18', '#ffd050', '#fff0a0'], np.clip(t * .8 + g.normal(0, .12, n), 0, 1)), form='lanze', stoff='weiss', mat='leucht')
    # Kopf: Schnabel, Augen, Kamm
    k0 = pf[-1]; a += spitze(k0 + [0, -.015, -.02], [0, -.30, 1], .26, .060, 6, ('#ffd070', '#fff8d8'), 'metall', 'atlas', 8, .05, ringe=4, kern=.2)
    for x in (-1, 1): a += kugel(.022, je(voll=12, pc=9, q=5), 'weiss', '#fffbe0').stoff('leucht').t(x * .088, k0[1] + .035, k0[2] - .02)
    m = je(voll=9, pc=7, q=4); u = np.linspace(-1, 1, m); flamme(a, np.stack([u * .05, np.full(m, k0[1] + .08), np.full(m, k0[2] - .10)], 1), np.stack([u * .55, np.full(m, .95) - .3 * abs(u), np.full(m, -.75)], 1), .34 - .10 * abs(u), .085, 6, 2, ('#ffb030', '#ffe080', '#ff7a18'))
    # drei lange Schweiffedern mit Augen, dazwischen Flammen
    for i, x in enumerate((-.32, 0, .32)):
        P = spline([(0, .02, -.95), (x * .5, .10, -1.5), (x * 1.1, .02, -2.1), (x * 1.5, .12 if i == 1 else .04, -2.62)], je(voll=6, pc=5, q=2)); a += rohr(P, lambda t: .026 * (1 - .7 * t), je(voll=7, pc=6, q=4), 'weiss', None).stoff('leucht').f('#ffc850'); m = je(voll=26, pc=16, q=6); q = np.linspace(.05, .95, m); L = np.linspace(0, 1, len(P)); C = np.stack([np.interp(q, L, P[:, j]) for j in range(3)], 1); sg = np.where(np.arange(m) % 2, 1.0, -1.0)
        a += blaetter(C, norm(np.stack([sg * .75, np.zeros(m) + .05, -np.ones(m)], 1)), np.tile([0, 1.0, 0], (m, 1)), .30 - .06 * q, .085, rampe(['#ff5a10', '#ff9a20', '#ffd860'], q), form='lanze', stoff='weiss', mat='leucht'); a += dreh([(0, .018), (.05, .014), (.075, 0), (.05, -.014), (0, -.018)], je(voll=16, pc=11, q=6), 'metall', '#fff0b0').stoff('leucht').t(*P[-1])
    m = je(voll=16, pc=11, q=5); w = np.arange(m) * 2.4; flamme(a, np.stack([np.cos(w) * .10, np.sin(w) * .08, np.full(m, -.85)], 1), np.stack([np.cos(w) * .35, np.sin(w) * .3 + .1, -np.ones(m)], 1), g.uniform(.45, .85, m), .13, 9)


def schwinge(a, sg):
    """Ausgebreitete Flammenschwinge, 1,9 m, Gelenk im Ursprung, zeigt nach sg·x."""
    g = np.random.default_rng(21); arm = spline([(0, .02, .05), (sg * .42, .10, .26), (sg * .86, .10, .20), (sg * 1.22, .04, .02)], je(voll=6, pc=4, q=2)); a += rohr(arm, lambda t: .078 * (1 - .72 * t), je(voll=12, pc=9, q=5), 'lava', None).stoff('leucht').f('#ffa038'); L = np.linspace(0, 1, len(arm)); ort = lambda q: np.stack([np.interp(q, L, arm[:, i]) for i in range(3)], 1)
    # Schwungfedern, Armdecken, kleine Decken: drei Lagen übereinander, oben hell, außen glutrot
    for lage, (n, l0, l1, b, dy, F) in enumerate(((je(voll=17, pc=13, q=8), .66, 1.18, .22, 0, ('#d82808', '#ff6a10', '#ffb030')), (je(voll=19, pc=14, q=7), .42, .66, .19, .035, ('#ff6a10', '#ffa028', '#ffd860')), (je(voll=22, pc=15, q=6), .22, .32, .12, .06, ('#ffa828', '#ffd860', '#fff4b0')))):
        q = np.linspace(.04, 1, n); w = np.radians(-96 + 88 * q ** 1.6); D = np.stack([sg * np.cos(w), np.full(n, -.05), np.sin(w)], 1); l = l0 + (l1 - l0) * np.sin(q * np.pi * .62) ** .8; a += blaetter(ort(q) + [0, dy, 0], norm(D), np.tile([0, 1.0, 0], (n, 1)), l, b * (.85 + .3 * q), rampe(list(F), np.clip(q + g.normal(0, .08, n), 0, 1)), form='lanze', stoff='weiss', mat='leucht')
        if lage == 0: E = ort(q) + norm(D) * l[:, None] * .70; k = np.arange(0, n, je(voll=1, pc=1, q=2)); flamme(a, E[k], norm(D[k] + [0, .25, 0]), .26, .09, 33, 2)
    m = je(voll=11, pc=8, q=3); flamme(a, ort(np.linspace(.1, .95, m)) + [0, .05, 0], [sg * .25, .7, -.6], .22, .08, 31, 2, ('#ffd860', '#fff0a0', '#ffa028'))


@modell('G_GeistL', 'Feuergeist, linke Schwinge', 'Endboss', None)
def _(a): schwinge(a, 1)
@modell('G_GeistR', 'Feuergeist, rechte Schwinge', 'Endboss', None)
def _(a): schwinge(a, -1)


@modell('G_Sonne', 'Finstersonne', 'Endboss', None)
def _(a):
    """Dunkler Kern (Radius 1) aus Schlackeplatten über Glut, ringsum Flammenkranz."""
    g = np.random.default_rng(9); a += kugel(.93, je(voll=44, pc=30, q=14), 'lava', '#ffb048').stoff('leucht')
    n = je(voll=46, pc=30, q=14)
    for i, o in enumerate(kugelpunkte(n)): s = g.uniform(.20, .27) * (46 / n) ** .5; a += setz(schuppe(s, .07, 90 + i, 11, g.uniform(.8, 1.1), '#4a3e4a', '#1c161e'), o * .955, o)
    for k, (vo, pc, qu, l, b, s, F) in enumerate(((120, 70, 26, (.42, .86), .15, .75, ('#ff3a08', '#ff7a10', '#ffb030')), (150, 80, 20, (.22, .46), .13, .45, ('#ff8a18', '#ffc040', '#fff0a0')))): m = je(voll=vo, pc=pc, q=qu); O = kugelpunkte(m, 1.1 + k); q = norm(np.cross(O, [.2, 1.0, .1]) + 1e-3); flamme(a, O * .95, norm(O + q * s), g.uniform(*l, m), b, 14 + k, 2, F)
    # Protuberanzen: Bögen aus Glut
    for i in range(je(voll=9, pc=7, q=4)): o = norm(g.normal(0, 1, 3)); s = norm(np.cross(o, g.normal(0, 1, 3))); a += rohr(spline([norm(o + s * u) * h for u, h in ((-.34, .95), (-.26, 1.18), (0, 1.36), (.26, 1.18), (.34, .95))], je(voll=6, pc=4, q=2)), lambda t: .020 + .030 * np.sin(np.pi * t), je(voll=8, pc=6, q=4), 'lava', None).stoff('leucht').f('#ffc050')

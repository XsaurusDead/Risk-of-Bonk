"""Wurfbrocken der Bosse neu: Eisbrocken, Erzbrocken, Sandsteinblock, Deckenblock, Erdscholle, Schlacke. Gebrochene Kanten, leuchtende Risse, eingeschlossene Stücke."""
from hilfe import *


def treffe(m, D, o=(0, 0, 0)):
    """Äußerster Schnittpunkt der Strahlen o + t·D mit dem Netz und die Flächennormale dort."""
    D = norm(np.atleast_2d(np.asarray(D, float))); o = np.asarray(o, float); A, B, C = (m.P[m.F[:, k]] for k in range(3)); e1, e2 = B - A, C - A; n = np.cross(e1, e2); n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); P, N = [], []
    for d in D:
        h = np.cross(d, e2); a = (e1 * h).sum(1); ok = np.abs(a) > 1e-12; f = np.where(ok, 1 / np.where(ok, a, 1), 0); s = o - A; u = f * (s * h).sum(1); q = np.cross(s, e1); v = f * (q @ d); t = f * (e2 * q).sum(1); k = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 0)
        if k.any(): i = np.where(k, t, -1).argmax(); P.append(o + d * t[i]); N.append(n[i] * np.sign(n[i] @ d or 1))
        else: P.append(o + d * .3); N.append(d)
    return np.array(P), np.array(N)
def riss(m, a, b, r, c, seed=0, aeste=2, wob=.16, stoff='weiss', mat='leucht'):
    """Gezackter leuchtender Riss auf der Oberfläche von Richtung a nach Richtung b, mit Ästen."""
    g = np.random.default_rng(seed); k = je(voll=17, pc=11, q=6); t = np.linspace(0, 1, k); a, b = norm(np.asarray(a, float)), norm(np.asarray(b, float)); D = a[None] * (1 - t)[:, None] + b[None] * t[:, None]; Q = norm(np.cross(a, b) + 1e-6); zz = g.normal(0, 1, k) * wob; zz[[0, -1]] *= .4; D = norm(D + Q[None] * zz[:, None]); P, _ = treffe(m, D); z = rohr(P, lambda s: r * (.18 + .82 * np.sin(np.pi * np.clip(s, .02, .98)) ** .7), je(voll=5, pc=4, q=3), stoff, None, zu=False).stoff(mat).f(c)
    for j in range(je(voll=aeste, pc=aeste, q=0)):
        i = int(k * (.25 + .5 * (j + .5) / aeste)); s = 1 if j % 2 else -1; E = norm(D[i] + (Q * s * g.uniform(.35, .6) + (b - a) * .15)); kk = max(4, k // 2); u = np.linspace(0, 1, kk); DD = norm(D[i][None] * (1 - u)[:, None] + E[None] * u[:, None] + g.normal(0, wob * .35, (kk, 3)) * (u * (1 - u) * 4)[:, None]); PP, _ = treffe(m, DD); z = z + rohr(PP, lambda s: r * .62 * (1 - .85 * s), je(voll=4, pc=3, q=3), stoff, None, zu=False).stoff(mat).f(c)
    return z
def druse(m, d, n, h, r, farben, seed, stoff='kristall', mat='leucht', k=6):
    """Kristallgruppe, die an der Stelle d aus der Oberfläche wächst."""
    g = np.random.default_rng(seed); P, N = treffe(m, [d]); u = norm(np.cross(N[0], [.3, .9, .2])); v = np.cross(N[0], u); z = M()
    for i in range(je(voll=n, pc=max(2, n - 1), q=max(1, n // 2))): w = i * 2.4 + g.uniform(-.4, .4); q = 0 if i == 0 else r * g.uniform(1.0, 1.9); o = (u * np.cos(w) + v * np.sin(w)); f = 1 if i == 0 else g.uniform(.42, .75); z = z + spitze(P[0] + o * q - N[0] * r * .7, N[0] + o * (.10 if i == 0 else .55), h * f, r * (.6 + .4 * f), k, farben, stoff, mat, seed * 13 + i, ringe=4)
    return z
def splitter(m, n, gr, seed, c, c2, stoff, mat='atlas', ab=.72):
    """Kleine abgeplatzte Stücke, halb in der Oberfläche."""
    g = np.random.default_rng(seed); z = M(); D = norm(g.normal(0, 1, (n, 3)))[:je(voll=n, pc=max(3, int(n * .6)), q=max(2, n // 4))]; P, N = treffe(m, D)
    for i, (p, o) in enumerate(zip(P, N)): s = gr * g.uniform(.55, 1.25); z = z + setz(klotz((s, s * .55, s * .8), seed * 17 + i, 8, c=c, c2=c2, stoff=stoff, schief=.4, schnitt=(.66, .94), tief=-2, mat=mat), p - o * s * .15, norm(o + g.normal(0, .25, 3)))
    return z

def flammen(a, P, D, l, b, seed=1, n3=3):
    g = np.random.default_rng(seed); n = len(P); O = norm(np.cross(D, g.normal(0, 1, (n, 3)))); k = je(voll=n3, pc=max(2, n3 - 1), q=1)
    for i in range(k): w = i * TAU / max(k, 2) / 1.3; O2 = O * np.cos(w) + np.cross(norm(D), O) * np.sin(w); m = blaetter(P, norm(D + O2 * .12 * i), O2, l * (1 - .22 * i), b * (1 - .15 * i), rampe(['#ff5a10', '#ff9a20', '#ffd860'], g.uniform(0, 1, n)), form='lanze', stoff='weiss', mat='leucht'); a += m


@modell('E_Brocken', 'Eisbrocken', 'Eis', None)
def _(a):
    F, G = ('#1668b0', '#d8faff'), dict(stoff='eis', mat='leucht', tief=-2)
    K = klotz((.46, .38, .42), 3, 18, c='#6ab8e8', c2='#c8f0ff', schief=.42, schnitt=(.64, .92), **G); a += K
    a += klotz((.30, .22, .26), 8, 14, c='#8ccff2', c2='#e0faff', schief=.4, schnitt=(.66, .92), **G).r(18, 40, 12).t(-.24, -.14, .16) + klotz((.24, .26, .20), 9, 14, c='#58a8e0', c2='#b8e8ff', schief=.4, schnitt=(.66, .92), **G).r(-12, 70, 24).t(.26, -.10, -.18) + klotz((.20, .13, .18), 10, 12, c='#9ad8f6', c2='#ecfcff', schief=.4, schnitt=(.66, .92), **G).r(8, 10, -20).t(.12, .28, -.16)
    for i, (d, s) in enumerate([((-.25, 1, .1), .21), ((.35, 1, .35), .15), ((.1, 1, -.55), .13)][:je(voll=3, pc=3, q=2)]): P, N = treffe(K, [d]); a += setz(brocken((s, s * .24, s * .8), 6 + i, 18, 5, 5, c='#f2fbff', c2='#cfe8f6', stoff='weiss', rau=.09, nmin=2), P[0] - N[0] * s * .05, N[0])   # Schnee in den Mulden
    for i, (u, v) in enumerate([((.2, .5, 1), (.9, -.4, .5)), ((-1, .3, .3), (-.3, -.6, .8)), ((.4, .2, -1), (-.7, .5, -.6))][:je(voll=3, pc=3, q=2)]): a += riss(K, u, v, .011, '#eaffff', 20 + i)
    for i, (d, n, h, r) in enumerate([((.75, .55, .25), 6, .34, .070), ((-.5, .75, -.35), 5, .30, .062), ((.1, -.3, 1), 5, .24, .050), ((-.95, -.1, .1), 4, .22, .046)]): a += druse(K, d, n, h, r, F, 30 + i, 'eis')
    for i in range(je(voll=11, pc=8, q=3)): w = i * 2.4; q = .10 + .022 * i; fu = treffe(K, [(0, -1, 0)], (np.cos(w) * q, 0, np.sin(w) * q))[0][0]; a += spitze(fu + [0, .03, 0], (np.cos(w) * .12, -1, np.sin(w) * .12), .16 + .06 * (i % 4), .030, 5, ('#7cc4ec', '#f0ffff'), seed=60 + i, bauch=.1, ringe=2)   # Zapfen unten


@modell('Z_Brocken', 'Erzbrocken', 'Mine', None)
def _(a):
    AQ, G = ('#0c8a90', '#a8fff4'), dict(tief=-2)
    K = klotz((.46, .38, .42), 7, 18, c='#b4a698', c2='#6e645c', schief=.44, schnitt=(.64, .92), rau=.03, **G); a += K
    a += klotz((.28, .20, .26), 14, 14, c='#9c9086', c2='#5e5650', schief=.42, schnitt=(.66, .92), **G).r(14, 30, -10).t(-.24, -.16, .14) + klotz((.22, .24, .20), 15, 14, c='#c0b2a2', c2='#7a6e64', schief=.42, schnitt=(.66, .92), **G).r(-16, 60, 18).t(.28, -.08, -.14) + klotz((.20, .14, .22), 16, 12, c='#8a7e76', c2='#544c48', schief=.4, schnitt=(.66, .92), **G).r(4, 80, 14).t(-.10, .26, -.16)
    for i, (u, v) in enumerate([((.9, .1, .6), (-.4, .5, .9)), ((-1, .2, -.1), (-.2, .3, -1)), ((.2, 1, .1), (.8, .1, -.7))][:je(voll=3, pc=3, q=2)]): a += riss(K, u, v, .012, '#6affe6', 20 + i)
    for i, (d, n, h, r) in enumerate([((.62, .52, .45), 6, .30, .062), ((-.65, .35, -.45), 6, .26, .055), ((-.1, .15, 1), 5, .20, .044), ((.2, -.5, -.9), 4, .18, .042)]): a += druse(K, d, n, h, r, AQ if i != 1 else ('#4a2a9a', '#d8b0ff'), 40 + i)
    g = np.random.default_rng(5); D = norm(np.array([[.1, .75, .7]]) + g.normal(0, .26, (je(voll=17, pc=11, q=4), 3))); P, N = treffe(K, D)   # Goldnest
    for i, (p, o) in enumerate(zip(P, N)): s = g.uniform(.016, .038); a += setz(brocken((s, s * .7, s * .85), 70 + i, 7, 7, 5, c='#ffd060', c2='#d89020', stoff='metall', nmin=1), p, o)
    a += splitter(K, 12, .055, 6, '#8a7e76', '#4e4844', 'stein')


def tafel(b, h, e=.0):
    """Goldschrift auf Lapislazuli, gefasst mit Leisten und Nieten; b quer, h längs (y)."""
    P = np.array([(-b / 2, -h / 2, 0), (b / 2, -h / 2, 0), (b / 2, h / 2, 0), (-b / 2, h / 2, 0)]); m = M(P, np.tile([0, 0, 1.0], (4, 1)), uv('goldschrift', np.array([0, 0, h, h]), np.array([0, 1, 1, 0]) * .098, 0.0), None, np.full(4, .5), np.array([[0, 1, 2], [0, 2, 3]])); G = dict(c='#f8c040', g=1.0)
    for s in (1, -1):
        m = m + quader(.022, h + .044, .020, 'metall', .005, **G).t(s * (b / 2 + .008), 0, .004) + quader(b + .030, .022, .020, 'metall', .005, **G).t(0, s * (h / 2 + .008), .004)
        if S.art != 'q':
            for t in (1, -1): m = m + kugel(.017, je(voll=12, pc=8), 'metall', '#ffd870', 1.0).t(s * (b / 2 + .008), t * (h / 2 + .008), .014)
    return m
def sandblock(a, bx, by, bz, seed, bh, ab_, vor):
    """Behauener Block aus einem Grabbau: Schriftbänder, Goldbeschlag, ausgebrochene Ecken, Risse mit Sonnenglut."""
    SA, SA2, g = '#dcb070', '#a87a40', np.random.default_rng(seed); K = klotz((bx, by, bz), seed, 8, c=SA, c2='#c49454', stoff='sandstein', schief=.02, schnitt=(.99, 1.04), fase=.05, rau=.014, tief=-2); a += K
    for s, ry in ((1, 0), (-1, 180)): a += tafel(bh, bx * 1.42).r(0, 0, 90).r(0, ry, 0).t(0, .01, s * (bz + je(voll=.010, pc=.012, q=.024)))
    for s in (1, -1): a += tafel(bh * .8, bz * 1.05).r(0, 0, 90).r(0, 90 * s, 0).t(s * (bx + .010), .01, 0) + sum((juwel(.075, .125, 'leucht', '#ffb840', .034).t(s * ab_, .01, bz + vor).r(0, ry, 0) for ry in (0, 180)), M())
    for i, d in enumerate([(-1, -.5, -1), (1, .6, -1), (-1, .7, 1), (1, -.7, .9)]): p = np.sign(d) * [bx, by, bz] * np.array([.80, .70, .76]); q = min(bx, by, bz) * g.uniform(.46, .62); a += klotz((q * 1.15, q * .85, q), seed * 5 + i, 13, c='#c89a58', c2=SA2, stoff='sandstein', schief=.4, schnitt=(.66, .92), tief=-2).r(*g.uniform(-40, 40, 3)).t(*p)
    for i, (u, v) in enumerate([((bx, by, bz * .9), (bx * .2, by * 1.2, -bz * .2)), ((-bx, -by * .4, bz), (-bx * .6, -by * 1.2, -bz * .3)), ((-bx * .3, by, -bz), (-bx, by * .1, -bz * .6))][:je(voll=3, pc=3, q=2)]): a += riss(K, u, v, .012, '#ffc850', seed + i)
    a += splitter(K, 14, .050, seed + 3, '#e4bc80', SA2, 'sandstein')


@modell('S_Brocken', 'Sandsteinblock', 'Wüste', None)
def _(a): sandblock(a, .47, .31, .39, 11, .24, .335, .020)
@modell('S_Block', 'Deckenblock', 'Wüste', None)
def _(a):
    sandblock(a, .68, .28, .52, 23, .24, .44, .040); g = np.random.default_rng(4)
    for i, (x, z, h, w) in enumerate([(-.40, .1, .48, .17), (.30, -.12, .56, .19), (.02, .2, .38, .15), (-.1, -.3, .34, .13), (.5, .25, .28, .1), (-.55, -.25, .24, .09), (.12, -.38, .22, .08)][:je(voll=7, pc=7, q=5)]): a += spitze((x, -.20, z), (x * .2, -1, z * .2), h, w, 7, ('#a87a40', '#e8c080'), 'sandstein', 'atlas', 40 + i, .12, ringe=5, kern=.2)
    for s in (1, -1): a += quader(.10, .60, 1.10, 'metall', .014, c='#f8c040', g=1.0).t(s * .44, 0, 0) + quader(.125, .05, 1.13, 'metall', .012, c='#ffd870', g=1.0).t(s * .44, .285, 0) + quader(.125, .05, 1.13, 'metall', .012, c='#ffd870', g=1.0).t(s * .44, -.285, 0); a += sum((kugel(.022, je(voll=12, pc=8, q=5), 'metall', '#ffe090', 1.0).t(s * .44, .305, z) for z in np.linspace(-.44, .44, je(voll=5, pc=5, q=3))), M())
    for i in range(je(voll=9, pc=7, q=3)): x, z = g.uniform(-.6, .6), g.uniform(-.45, .45); a += dorn([(x, -.24, z), (x + g.uniform(-.05, .05), -.42, z + g.uniform(-.05, .05)), (x + g.uniform(-.1, .1), -g.uniform(.55, .75), z)], .012, .003, 5, c=('#7a5a34', '#c8a060'), seg=3, seed=i, rille=0)   # abgerissene Wurzeln


@modell('N_Brocken', 'Erdscholle', 'Wald', None)
def _(a):
    g = np.random.default_rng(12); K = brocken((.48, .34, .43), 5, 26, 8, 8, c='#70502f', c2='#3e2c1a', rau=.075, risse=.4, stoff='stein'); a += K
    a += brocken((.47, .15, .42), 6, 22, 7, 6, c='#4a7a2a', c2='#2f5a1c', rau=.08, stoff='moos', moos=['#35701f', '#6aa636', '#a8d850'], mh=-.2).t(0, .245, 0)   # Grasnarbe
    n = je(voll=110, pc=52, q=16); w, q = g.uniform(0, TAU, n), np.sqrt(g.uniform(0, 1, n)); P = np.c_[np.cos(w) * q * .40, .34 - q ** 3 * .10, np.sin(w) * q * .35]; a += halme(P, norm(np.c_[np.cos(w) * q + g.normal(0, .3, n), np.full(n, .9), np.sin(w) * q + g.normal(0, .3, n)]), g.uniform(.12, .27, n), np.full(n, .020 if S.art != 'q' else .032), ['#3f7c26', '#78b83e', '#cfe874'], seed=3)
    D = norm(np.c_[np.cos(np.arange(10) * .63 + .2), g.uniform(-.75, .05, 10), np.sin(np.arange(10) * .63 + .2)])[:je(voll=10, pc=8, q=4)]; P, N = treffe(K, D)   # Wurzeln
    for i, (p, o) in enumerate(zip(P, N)): l = g.uniform(.16, .34); u = np.array([-o[2], 0, o[0]]) * (1 if i % 2 else -1); a += dorn([p - o * .06, p + o * l * .35 + [0, -.03, 0], p + o * l * .6 + u * l * .3 + [0, -l * .5, 0], p + o * l * .55 + u * l * .7 + [0, -l * 1.05, 0]], g.uniform(.020, .038), .003, je(voll=9, pc=7, q=5), c=('#5a3c22', '#c09a66'), seg=3, seed=i, rille=.12)
    D = norm(np.c_[g.normal(0, 1, 9), g.uniform(-.8, .1, 9), g.normal(0, 1, 9)])[:je(voll=9, pc=7, q=3)]; P, N = treffe(K, D)
    for i, (p, o) in enumerate(zip(P, N)): s = g.uniform(.045, .085); a += setz(brocken((s, s * .62, s * .8), 80 + i, 12, 8, 6, c='#a8a49a', c2='#6e6a62'), p - o * s * .1, o)   # Kiesel
    for i, (x, z, h) in enumerate([(-.20, .16, .17), (-.13, .24, .12), (.24, -.08, .14)][:je(voll=3, pc=3, q=2)]): a += dreh([(.020, 0), (.016, h * .5), (.019, h)], je(voll=12, pc=8, q=5), 'pilz', '#f4e6cc').t(x, .31, z) + dreh(spline([(0, h * 1.35), (.040, h * 1.28), (.062, h * 1.04), (.056, h * .94), (.018, h * .97)], 4), je(voll=20, pc=13, q=7), 'pilz', '#e05038', hart=70).t(x, .31, z) + sum((kugel(.0075, 6, 'weiss', '#fff6e8').t(x + np.cos(b) * .038, .31 + h * 1.22, z + np.sin(b) * .038) for b in np.arange(je(voll=5, pc=4, q=0)) * 1.3), M())   # Fliegenpilze
    m = je(voll=5, pc=4, q=2)
    for i in range(m): b = 1.2 + i * 1.35; x, z, h = np.cos(b) * .24, np.sin(b) * .20, .42 + .03 * (i % 3); a += dorn([(x, .30, z), (x * 1.06, h, z * 1.06)], .006, .004, 4, c=('#4a8a2c', '#8cc84a'), seg=1, seed=i, rille=0) + kugel(.015, je(voll=10, pc=7, q=5), 'weiss', '#ffd040').t(x * 1.06, h + .006, z * 1.06); k = je(voll=9, pc=8, q=5); o = np.arange(k) * TAU / k; R = np.stack([np.cos(o), .25 + 0 * o, np.sin(o)], 1); a += blaetter(np.array([x * 1.06, h, z * 1.06]) + R * .008, norm(R), np.tile([0, 1.0, 0], (k, 1)), np.full(k, .048), np.full(k, .020), np.tile(lin('#fdf8ff' if i % 2 else '#ffb8d8'), (k, 1)))   # Blüten


@modell('G_Brocken', 'Schlacke', 'Glut', None)
def _(a):
    g = np.random.default_rng(9); K = brocken((.42, .34, .38), 9, 24, 8, 7, c='#ff6a18', c2='#ffc850', stoff='lava', mat='leucht', rau=.05); a += K; n = je(voll=19, pc=15, q=8); i_ = np.arange(n); y = 1 - 2 * (i_ + .5) / n; O = np.c_[np.cos(i_ * 2.39996) * np.sqrt(1 - y * y), y, np.sin(i_ * 2.39996) * np.sqrt(1 - y * y)]; P, N = treffe(K, O)
    for i, (p, o) in enumerate(zip(P, N)): s = g.uniform(.125, .200) * (1 if S.art != 'q' else 1.45); a += setz(klotz((s, s * .52, s * .88), 60 + i, 12, c='#c8b0b6', c2='#786874', stoff='obsidian', schief=.36, schnitt=(.68, .94), tief=-2), p + o * s * .08, norm(o * .75 + O[i] * .25))   # Krustenplatten mit Glut in den Fugen
    for i, d in enumerate([(.7, .6, .4), (-.6, .3, .7), (-.3, .7, -.6), (.6, -.3, -.7), (-.9, -.3, -.1)][:je(voll=5, pc=5, q=3)]): a += druse(K, d, 4, .30, .062, ('#6a5a68', '#ffeef8'), 80 + i, 'obsidian', 'atlas', 7)
    a += splitter(K, 16, .050, 7, '#a08c94', '#5a4a54', 'obsidian')


@modell('G_Kugel', 'Glutkugel', 'Hölle', None)
def _(a):
    """Fliegt nach +z: glühender Kern, Krustenplatten mit Glut in den Fugen, Flammenschweif nach hinten."""
    g = np.random.default_rng(5); K = brocken((.215, .215, .215), 3, 16, 4, 6, c='#ff7a18', c2='#ffd060', stoff='lava', mat='leucht', rau=.06, nmin=4); a += K; n = je(voll=24, pc=19, q=11); i_ = np.arange(n); z = 1 - 2 * (i_ + .5) / n; O = np.c_[np.cos(i_ * 2.39996) * np.sqrt(1 - z * z), np.sin(i_ * 2.39996) * np.sqrt(1 - z * z), z]; P, N = treffe(K, O)
    for i, (p, o) in enumerate(zip(P, O)): s = g.uniform(.062, .088) * (19 / n) ** .5; a += setz(brocken((s, s * .50, s * g.uniform(.78, 1.0)), 60 + i, 7, 13, 5, schief=.4, schnitt=(.70, .95), rau=.03, c='#7a6a78', c2='#3a303e', stoff='obsidian', hell=.5), p - o * s * .05, norm(o + g.normal(0, .16, 3)))
    for i in range(je(voll=11, pc=8, q=4)): d = norm(O[(i * 5 + 1) % n] + g.normal(0, .3, 3)); a += spitze(d * .20, d, g.uniform(.10, .17), .030, 5, ('#5a4a58', '#e8d0e0'), 'obsidian', 'atlas', 90 + i, .15, ringe=2)
    for m, r0, r1, l0, l1, b, seed in ((je(voll=22, pc=16, q=10), .10, .205, .20, .36, .105, 3), (je(voll=14, pc=10, q=7), .02, .13, .38, .62, .125, 7)):   # äußerer Kranz kurz, innere Zungen lang
        w = np.arange(m) * 2.39996 + seed; q = r0 + (r1 - r0) * ((np.arange(m) + .5) / m) ** .5; O2 = np.stack([np.cos(w) * q, np.sin(w) * q, -np.sqrt(np.maximum(.001, .044 - q * q))], 1); flammen(a, O2 * .92, norm(np.stack([np.cos(w) * q * 1.6, np.sin(w) * q * 1.6, np.full(m, -.52)], 1)), g.uniform(l0, l1, m), np.full(m, b) * je(voll=1, pc=1.05, q=1.2), seed)

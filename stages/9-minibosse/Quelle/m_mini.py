"""Minibosse: Geschosse und Verstecke von Grimmhauer (N), Veshra (Z), Sandgolem (S) und Vharok (G). Gebaut wird in den Bausatz bosswerk.glb (8-bosskampf)."""
from hilfe import *
RI, SAFT = ('#7a5636', '#e0b880'), '#b4f04a'
SEI, SEIH, KRI = '#c8d4e4', '#f6fbff', ('#1c8a94', '#b8fff2')
OBS, GLU = '#3a323e', '#ff9a30'


def faden(p, r=.006, c=SEI, n=4, seg=3, mat='atlas'):
    return rohr(spline(np.asarray(p, float), je(voll=seg, pc=max(1, seg - 1), q=1)), r, je(voll=n, pc=n, q=3), 'weiss', None, zu=False).stoff(mat).f(c)
def tau(p, r, i=0): return kugel(r, je(voll=8, pc=6, q=5), 'weiss', ('#9ffcf0', '#e8fffb', '#7fd8ff')[i % 3]).stoff('leucht').t(*p)


# ------------------------------------------------------------------ Grimmhauer
@modell('N_Dornpfeil', 'Dornengeschoss', 'Wald', None)
def _(a):
    """Fliegt nach +z."""
    g = np.random.default_rng(3); p = [(0, 0, -.34), (.02, .012, -.12), (-.012, .01, .14), (0, 0, .52)]; H = dorn(p, .072, .003, 12, c=('#5a3420', '#f0d8a0'), seed=3, rille=.25); a += H
    w = np.linspace(0, 5.5 * np.pi, 34); z = np.linspace(-.30, .30, 34); rr = np.interp(z, [-.34, -.1, .5], [.070, .060, .012]); a += rohr(np.stack([np.cos(w) * rr, np.sin(w) * rr, z], 1), lambda t: .013 * (1 - .6 * t), je(voll=6, pc=5, q=3), 'weiss', None).stoff('leucht').f(SAFT)
    for i in range(je(voll=9, pc=8, q=4)): b = i * 2.4; q = -.26 + i * .052; r = np.interp(q, [-.34, -.1, .5], [.070, .060, .012]); d = np.array([np.cos(b), np.sin(b), 0]); a += dorn([d * r * .5 + [0, 0, q], d * (r + .05) + [0, 0, q - .03], d * (r + .10) + [0, 0, q - .10]], .020, .002, 5, c=('#7a3a2a', '#ffc090'), seg=1, seed=i, rille=0)
    n = je(voll=14, pc=11, q=5); b = np.arange(n) * TAU / n * 1.618; O = np.stack([np.cos(b), np.sin(b), 0 * b], 1); a += blaetter(O * .05 + np.c_[0 * b, 0 * b, -.30 + .08 * (np.arange(n) % 3)], norm(O * .7 + [0, 0, -1]), O, np.full(n, .24), np.full(n, .085), rampe(['#2f7a2c', '#7cc046', '#d8e868'], g.uniform(0, 1, n)))


@modell('N_Suhle', 'Schlammsuhle', 'Wald', None)
def _(a):
    """Liegt flach im Gras: Schlammloch mit aufgeworfenem Rand, Trittsiegeln, Wurzeln und Knochen."""
    g = np.random.default_rng(9); nr, na = je(voll=26, pc=20, q=9), je(voll=84, pc=60, q=26); R, W = np.meshgrid(np.linspace(0, 1, nr), np.linspace(0, TAU, na + 1), indexing='ij'); rand = 2.35 * (1 + .10 * np.sin(W * 3 + 1) + .06 * np.sin(W * 5 + 2)); X, Z = np.cos(W) * R * rand, np.sin(W) * R * rand; ri = np.exp(-((R - .74 - .03 * np.sin(W * 7)) / .10) ** 2) * (.20 + .05 * np.sin(W * 4 + .6) + .03 * np.sin(W * 11)); Y = .045 + ri - .22 * np.clip((R - .84) / .16, 0, 1) ** 1.2 + .012 * np.sin(X * 9) * np.sin(Z * 8 + 1)
    for _ in range(26): w, q = g.uniform(0, TAU), g.uniform(.15, .88); x, z = np.cos(w) * q * 2.2, np.sin(w) * q * 2.2; d = np.hypot((X - x) / .09, (Z - z) / .12); Y += -.035 * np.exp(-d ** 2) + .018 * np.exp(-((d - 1.5) / .45) ** 2)
    P = np.stack([X, Y, Z], -1); du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1); N = norm(np.cross(dv, du) + 1e-9); N *= np.sign(N[..., 1:2] + 1e-9); i = np.arange(P[..., 0].size).reshape(R.shape); q0, q1, q2, q3 = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel(); F = np.r_[np.c_[q0, q2, q1], np.c_[q0, q3, q2]]
    m = M(P.reshape(-1, 3), N.reshape(-1, 3), uv('stein', X.ravel() * .7, np.mod(Z.ravel() * .4, .14)), None, None, F); nass = np.clip(1 - (Y - .045) / .10, 0, 1) * (R < .72); m.C = np.clip(misch('#7a5a3c', '#3c2a1c', nass.ravel()) * (1 + .18 * np.sin(X * 6 + Z * 4) + .10 * np.sin(Z * 13)).ravel()[:, None] * (1 + 1.2 * ri).ravel()[:, None], 0, 1.3); a += m
    # Pfützen
    for x, z, r in ((.25, .15, .74), (-.72, -.40, .40), (.62, -.86, .34)): k = je(voll=26, pc=20, q=10); w = np.arange(k) * TAU / k; rr = r * (1 + .12 * np.sin(w * 3 + x * 9) + .07 * np.sin(w * 5)); a += platte(np.stack([x + np.cos(w) * rr, z + np.sin(w) * rr], 1), .004, .001, 'eis', '#54483c').r(90, 0, 0).s_(1, 1, -1).t(0, .066, 0)
    for i in range(je(voll=20, pc=15, q=7)): w = i * TAU / 20 * (1 if S.art != 'q' else 2.8) + g.uniform(-.1, .1); q = g.uniform(1.70, 2.15); s = g.uniform(.08, .20); a += brocken((s, s * .62, s * .85), 40 + i, 11, 9, 5, c='#6a4c34', c2='#46321f', stoff='stein', moos=['#3a6a24', '#6ea03a', '#a8c850'], mh=.5, nmin=1).r(0, i * 50, 0).t(np.cos(w) * q, .10, np.sin(w) * q)
    for i in range(je(voll=7, pc=6, q=3)): w = i * .92 + .3; d = np.array([np.cos(w), 0, np.sin(w)]); s = np.array([-d[2], 0, d[0]]); a += dorn([d * 2.3 + [0, -.05, 0], d * 1.95 + [0, .24, 0] + s * .1, d * 1.60 + [0, .20, 0] + s * .24, d * 1.36 + [0, .04, 0] + s * .3], .075, .010, 9, c=RI, seed=60 + i, rille=.2)
    kn = lambda p, q, r: dreh(spline([(r * 1.9, 0), (r * 1.7, .06), (r * .9, .12), (r * .8, .5), (r * .9, .88), (r * 1.8, .94), (r * 1.6, 1)], 3), je(voll=10, pc=8, q=5), 'knochen', '#efe2c0', hart=120)
    for p, d, l in (((.95, .16, .85), (.8, .12, -.5), .42), ((-1.05, .15, .72), (.2, .1, .9), .36), ((-.30, .14, -1.35), (.9, .25, .2), .40)): b = kn(0, 0, .035); b.P[:, 1] *= l; a += setz(b, p, d)
    n = je(voll=150, pc=90, q=22); w = g.uniform(0, TAU, n); q = g.uniform(2.0, 2.45, n); a += halme(np.c_[np.cos(w) * q, np.full(n, -.02), np.sin(w) * q], norm(np.c_[np.cos(w) * .5 + g.normal(0, .3, n), np.ones(n), np.sin(w) * .5 + g.normal(0, .3, n)]), g.uniform(.20, .42, n), np.full(n, .035), ['#4c7a2c', '#8cb84a', '#d0d878'], seed=5)


@modell('N_Furche', 'Aufgewühlte Furche', 'Wald', None)
def _(a):
    """Von Hauern aufgerissener Grasboden: drei flache Rinnen, Grassoden am Rand, lose Erde. Rand läuft in die Wiese aus."""
    g = np.random.default_rng(12); nl, nq = je(voll=44, pc=30, q=13), je(voll=30, pc=21, q=10); U, V = np.meshgrid(np.linspace(-1, 1, nl), np.linspace(-1, 1, nq), indexing='ij')
    wel = lambda x, y, s: np.sin(x * 5.1 + s) * np.cos(y * 4.3 - s * 1.7) + .5 * np.sin(x * 11.7 - y * 9.1 + s * 2.3)
    br = .62 * np.sqrt(np.clip(1.02 - U ** 2, .0, 1)) * (1 + .13 * np.sin(U * 6 + 1) + .09 * np.sin(U * 13)) + .03; X = V * br + .12 * np.sin(U * 2.2); Z = U * 1.0 * (1 + .05 * np.sin(V * 5)); e = np.clip(1 - np.maximum(np.abs(U) ** 4, np.abs(V) ** 5), 0, 1)
    rin = sum(np.exp(-((V - m) / .15) ** 2) for m in (-.52, .02, .56)); Y = e * (.060 + .055 * (1 - rin) - .035 * rin + .020 * wel(U * 2.4, V * 2.2, .6)) - .05 * (1 - e)
    P = np.stack([X, Y, Z], -1); N = norm(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)) + 1e-9); N *= np.sign(N[..., 1:2] + 1e-9); i = np.arange(U.size).reshape(U.shape); q0, q1, q2, q3 = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel(); m = M(P.reshape(-1, 3), N.reshape(-1, 3), uv('stein', Z.ravel(), np.mod(X.ravel() * .5 + .5, .14)), None, None, np.r_[np.c_[q0, q1, q2], np.c_[q0, q2, q3]])
    f = np.clip((Y - .015) / .11, 0, 1).ravel(); rnd = np.clip((np.maximum(np.abs(U), np.abs(V)) - .72) / .26 + .14 * wel(U * 3, V * 3, 2), 0, 1).ravel()[:, None]; m.C = np.clip((misch('#4a3120', '#a87c50', f) * (1 - rnd) + misch('#5c8a34', '#6e9c3c', f) * rnd) * (1 + .10 * wel(U * 4, V * 4, 3)).ravel()[:, None], 0, 1.3); a += m
    for k in range(je(voll=34, pc=24, q=8)): s = g.uniform(.025, .080); w = g.uniform(0, TAU); q = g.uniform(.35, 1.15); a += brocken((s * 1.2, s * .62, s), 80 + k, 9, 7, 4, c='#94683f', c2='#5a3e28', stoff='stein', moos=['#3a6a24', '#6ea03a', '#a8c850'] if k % 3 == 0 else None, nmin=1).t(np.cos(w) * q * .62 + .05, s * .35 + .02, np.sin(w) * q * .95)
    # ausgerissene Grassoden, hochgeklappt am Rand
    for k in range(je(voll=7, pc=6, q=3)):
        w = k * TAU / 7 * (1 if S.art != 'q' else 2.3) + .4; d = np.array([np.cos(w), 0, np.sin(w)]); p = np.array([d[0] * .60 + .03, .05, d[2] * .88]); a += brocken((.13, .045, .10), 130 + k, 12, 8, 4, c='#6e4a2e', c2='#4a3120', stoff='stein').r(0, -np.degrees(w), 18 + 5 * (k % 3)).t(*p)
        n = je(voll=16, pc=10, q=4); o = g.normal(0, .055, (n, 2)); a += halme(np.c_[p[0] + o[:, 0], np.full(n, .075), p[2] + o[:, 1]], norm(np.c_[np.full(n, d[0] * .7) + g.normal(0, .3, n), np.ones(n), np.full(n, d[2] * .7) + g.normal(0, .3, n)]), g.uniform(.14, .26, n), np.full(n, .030), ['#4c7a2c', '#8cb84a', '#d0d878'], seed=k)
    for k in range(je(voll=5, pc=4, q=2)): z = -.6 + k * .32; s = 1 if k % 2 else -1; a += dorn([(s * .30, .0, z), (s * .16, .13, z + .05), (s * -.02, .11, z + .10), (s * -.14, .03, z + .08)], .017, .003, 7, c=RI, seed=k, rille=.1)


@modell('N_Stumpf', 'Umgewühlter Wurzelstock', 'Wald', None)
def _(a):
    """Umgestürzter Stumpf mit Hauerspuren und abgebrochenem Hauer."""
    g = np.random.default_rng(4); H = stamm([(0, .52, -.95), (0, .50, -.3), (.03, .54, .35), (.02, .60, .70)], [.36, .38, .44, .52], je(voll=30, pc=24, q=12), 'rinde', '#a8805c', rille=.10, seed=4, dunkel=.8); a += H
    a += dreh([(0, 0), (.34, 0), (.36, .02)][::-1], je(voll=28, pc=20, q=10), 'eiche', '#d8a868').r(-90, 0, 0).t(0, .52, -.955)
    for i in range(je(voll=5, pc=4, q=2)): r = .07 + i * .06; a += rohr([(np.cos(w) * r, .52 + np.sin(w) * r * .97, -.972) for w in np.linspace(0, TAU, 25)[:-1]], .006, 4, 'eiche', '#8a5c34', geschlossen=True)
    for i in range(je(voll=13, pc=11, q=6)):
        w = i * TAU / 13 * (1 if S.art != 'q' else 2.2); d = np.array([np.cos(w), np.sin(w), 0]); l = g.uniform(.5, .95); q = np.array([0, .60, .70]) + d * .34; k = g.uniform(-.3, .3); P = [q, q + d * l * .4 + [0, 0, .22], q + d * l * .8 + [k * .4, .05, .30 + k * .3], q + d * l + [k, -.05, .20 + k]]; P = [np.maximum(p, [-9, .03, -9]) for p in P]; a += dorn(P, .10, .008, 9, c=('#6a4a30', '#c09468'), seed=20 + i, rille=.2)
    a += brocken((.50, .46, .26), 5, 20, 12, 7, c='#5c4430', c2='#3e2d1e', stoff='stein', moos=['#3a6a24', '#6ea03a', '#a8c850'], mh=.3).t(0, .56, .86)
    for i in range(4): a += adern(H, [(-.34 + .07 * i, .60, -.70 + i * .1), (-.36 + .10 * i, .70, -.40 + i * .1), (-.26 + .12 * i, .82, -.05 + i * .08)], [-.4, 1, 0], .020, '#e8c890', stoff='eiche', mat='atlas')
    a += dorn([(.30, .62, -.42), (.50, .74, -.36), (.62, .92, -.22), (.58, 1.10, -.10)], .070, .006, 12, 'knochen', c=('#c8a878', '#fff4dc'), seed=8, rille=.04)
    n = je(voll=60, pc=36, q=12); z = g.uniform(-.8, .4, n); w = g.normal(np.pi / 2, .7, n); O = np.c_[np.cos(w), np.sin(w), 0 * w]; a += blaetter(np.c_[0 * z, np.full(n, .52), z] + O * .40, norm(O + np.c_[g.normal(0, .8, n), 0 * z, g.normal(0, .8, n)]), O, g.uniform(.08, .15, n), g.uniform(.05, .08, n), rampe(['#3a7a28', '#74b03c', '#c8dc5a'], g.uniform(0, 1, n)))


# ------------------------------------------------------------------ Veshra
@modell('Z_Netzball', 'Seidenknäuel', 'Mine', None)
def _(a):
    g = np.random.default_rng(6); a += brocken((.185, .180, .185), 3, 16, 10, 8, c='#a8b8cc', c2='#6a7c94', stoff='weiss', mat='atlas')
    for i in range(je(voll=24, pc=18, q=9)): n = norm(g.normal(0, 1, 3)); u = norm(np.cross(n, [.3, 1, .2])); v = np.cross(n, u); w = np.linspace(0, TAU, je(voll=25, pc=19, q=11))[:-1]; r = .245 + .02 * np.sin(w * 3 + i); o = n * g.uniform(-.09, .09); a += rohr(o + np.cos(w)[:, None] * u * r[:, None] + np.sin(w)[:, None] * v * r[:, None], .0085, je(voll=5, pc=4, q=3), 'weiss', None, geschlossen=True).f(SEIH if i % 3 else SEI)
    for i in range(je(voll=9, pc=8, q=4)): d = norm(g.normal(0, 1, 3)); a += spitze(d * .20, d, g.uniform(.12, .22), .045, 5, KRI, 'kristall', seed=i, ringe=3)
    for i in range(je(voll=8, pc=6, q=2)): d = norm(np.array([g.normal(0, .6), g.normal(0, .6), -1])); a += faden([d * .22, d * .40 + [0, .03, 0], d * .62 + g.normal(0, .05, 3)], .006, SEI)


@modell('Z_Netz', 'Bodennetz', 'Mine', None)
def _(a):
    """Rundes Netz, Halbmesser 1, liegt knapp über dem Boden; Tautropfen leuchten."""
    g = np.random.default_rng(2); n = je(voll=16, pc=14, q=10); w = np.arange(n) * TAU / n + g.uniform(-.09, .09, n); L = g.uniform(.90, 1.06, n); O = np.stack([np.cos(w), 0 * w, np.sin(w)], 1)
    for i in range(n): a += faden([(0, .10, 0), O[i] * L[i] * .5 + [0, .045, 0], O[i] * L[i] + [0, .0, 0]], .010, SEIH, mat='leucht' if i % 4 == 0 else 'atlas')
    m = je(voll=9, pc=7, q=4)
    for k in range(m):
        q = .12 + .80 * ((k + 1) / m) ** 1.05; P = []
        for i in range(n): j = (i + 1) % n; A, B = O[i] * L[i] * q, O[j] * L[j] * q; hy = .10 * (1 - q) ** 1.2 + .02; P += [A + [0, hy, 0]] + ([(A + B) / 2 * .94 + [0, hy - .012, 0]] if S.art != 'q' else [])
        a += rohr(np.array(P), .0065, je(voll=4, pc=4, q=3), 'weiss', None, geschlossen=True).f(SEI if k % 2 else SEIH)
        if k % 2: [a.__iadd__(tau(O[i] * L[i] * q + [0, .10 * (1 - q) ** 1.2 + .03, 0], g.uniform(.014, .026), i)) for i in range(k % 3, n, je(voll=3, pc=4, q=7))]
    for i in range(0, n, 2): p = O[i] * L[i]; a += brocken((.05, .03, .045), i, 8, 6, 4, c='#8a96a8', c2='#5a6678', stoff='weiss', nmin=1).t(*p)


@modell('Z_Splitter', 'Kristallsplitter', 'Mine', None)
def _(a):
    """Fliegt nach +z."""
    a += spitze((0, 0, -.18), (0, 0, 1), .78, .085, 6, KRI, 'kristall', seed=2, ringe=6) + spitze((0, 0, -.14), (0, 0, -1), .26, .070, 6, (KRI[1], KRI[0]), 'kristall', seed=3, ringe=3)
    for i in range(je(voll=6, pc=5, q=3)): w = i * TAU / 6 * (1 if S.art != 'q' else 2); a += spitze((np.cos(w) * .05, np.sin(w) * .05, -.16 + .03 * (i % 3)), (np.cos(w) * .5, np.sin(w) * .5, 1), .26 + .06 * (i % 2), .032, 5, KRI, 'kristall', seed=10 + i, ringe=3)
    w = np.linspace(0, 3 * np.pi, 22); a += rohr(np.stack([np.cos(w) * .088, np.sin(w) * .088, np.linspace(-.20, .10, 22)], 1), .008, je(voll=5, pc=4, q=3), 'weiss', None).f(SEIH)


@modell('Z_Ei', 'Spinneneier', 'Mine', None)
def _(a):
    g = np.random.default_rng(7)
    for i, (x, z, r, h) in enumerate([(0, 0, .30, .40), (.36, .12, .22, .29), (-.30, .20, .24, .31), (.05, -.36, .20, .26), (-.26, -.22, .16, .21), (.30, -.26, .15, .19), (.10, .38, .15, .20)][:je(voll=7, pc=7, q=5)]):
        e = dreh(spline([(0, -.02), (r * .72, .02), (r, h * .7), (r * .82, h * 1.35), (r * .36, h * 1.72), (0, h * 1.80)], 5), je(voll=22, pc=16, q=9), 'weiss', '#ffffff', hart=180); y = np.clip(e.P[:, 1] / (h * 1.8), 0, 1); e.C = np.clip(misch('#02626e', '#4af2dc', y ** 1.1) * (1 - .93 * np.exp(-(((e.P[:, 0] - r * .1) / (r * .50)) ** 2 + ((e.P[:, 1] - h * .85) / (h * .42)) ** 2) ** 2))[:, None] * (.92 + .08 * np.sin(e.P[:, 0] * 30 + e.P[:, 1] * 22))[:, None], 0, 1.3); a += e.stoff('leucht').t(x, 0, z)
        for k in range(je(voll=8, pc=6, q=3)): w = k * TAU / 8 * (1 if S.art != 'q' else 2.7) + i; t = np.linspace(0, 1, 7); pr = np.interp(t, [0, .25, .5, .78, 1], [r * 1.30, r * 1.03, r * 1.045, r * .70, .03]); a += rohr(np.stack([np.cos(w + t * 1.1) * pr + x, t * h * 1.8 + .004, np.sin(w + t * 1.1) * pr + z], 1), .0085, je(voll=5, pc=4, q=3), 'weiss', None).f(SEIH if k % 2 else SEI)
    for i in range(je(voll=14, pc=10, q=5)): w = i * TAU / 14 * (1 if S.art != 'q' else 2.8); d = np.array([np.cos(w), 0, np.sin(w)]); a += faden([d * .40 + [0, .16, 0], d * .58 + [0, .04, 0], d * g.uniform(.70, .92)], .009, SEI)
    a += brocken((.52, .07, .48), 7, 16, 8, 5, c='#7a828e', c2='#4a525e')


@modell('Z_Kokon', 'Eingesponnener Kumpel', 'Mine', None)
def _(a):
    """Lehnt aufrecht an der Wand (Rücken zu −z): Helm, Lampe und Stiefel schauen heraus."""
    g = np.random.default_rng(8); pr = spline([(0, .10), (.16, .12), (.24, .40), (.30, .90), (.36, 1.24), (.30, 1.46), (.19, 1.60), (.20, 1.72), (.12, 1.80), (0, 1.80)], 5); b = dreh(pr, je(voll=30, pc=22, q=11), 'weiss', '#ffffff', hart=180).s_(1, 1, .80); b.C = np.clip(misch('#8a98ac', '#e4ecf6', np.clip(.5 + .5 * np.sin(b.P[:, 1] * 38 + np.arctan2(b.P[:, 2], b.P[:, 0]) * 2), 0, 1)) * (.62 + .30 * b.P[:, 1:2] / 1.8 + .12), 0, 1.2); a += b
    for i in range(je(voll=30, pc=22, q=10)): h = .16 + 1.42 * i / je(voll=30, pc=22, q=10); nei = g.uniform(-.22, .22); w = np.linspace(0, TAU, je(voll=25, pc=19, q=11))[:-1]; y = h + np.sin(w + i) * nei * .5; r = np.interp(y, [p[1] for p in pr[2:-2]], [p[0] for p in pr[2:-2]]) + .012; a += rohr(np.stack([np.cos(w) * r, y, np.sin(w) * r * .80], 1), .011, je(voll=5, pc=4, q=3), 'weiss', None, geschlossen=True).f(SEIH if i % 2 else SEI)
    a += dreh(spline([(.255, 1.70), (.250, 1.715), (.185, 1.725), (.180, 1.80), (.13, 1.90), (0, 1.94)], 5)[::-1], je(voll=26, pc=20, q=10), 'eisen', '#c88a3a', hart=60).s_(1, 1, 1.12).r(12, 0, 0).t(0, .0, .0) if False else dreh(spline([(0, 1.94), (.13, 1.90), (.180, 1.80), (.185, 1.725), (.250, 1.715), (.255, 1.70)], 5), je(voll=26, pc=20, q=10), 'eisen', '#c88a3a', hart=60).s_(1, 1, 1.12)
    a += dreh([(0, .085), (.050, .080), (.062, .03), (.050, 0), (0, 0)], je(voll=16, pc=12, q=8), 'metall', '#e8b850', hart=40).r(78, 0, 0).t(0, 1.80, .175) + kugel(.046, je(voll=12, pc=10, q=6), 'weiss', '#d8fff4').stoff('leucht').t(0, 1.815, .262)
    for s in (1, -1): a += brocken((.085, .075, .16), 4 + s, 14, 8, 5, c='#5a4030', c2='#33241a', stoff='eiche').t(s * .11, .07, .06) + dreh([(.075, 0), (.080, .10), (.070, .12)][::-1], je(voll=14, pc=10, q=7), 'eiche', '#6a4a36').t(s * .11, .10, .0)
    a += dorn([(.26, 1.02, .16), (.36, .94, .28), (.40, .80, .33)], .055, .022, 9, 'eiche', c=('#8a98ac', '#caa078'), seed=3, rille=.05) + sum((dorn([(.40, .81, .33), (.40 + .03 * (k - 1.5), .74, .37), (.40 + .04 * (k - 1.5), .69, .36)], .015, .008, 6, 'knochen', c=('#caa078', '#e0b890'), seg=1, seed=k, rille=0) for k in range(je(voll=4, pc=4, q=2))), M())
    for i in range(je(voll=16, pc=12, q=6)): w = g.uniform(0, TAU); h = g.uniform(.2, 1.7); e = norm(np.array([np.cos(w), g.uniform(-.3, .9), -abs(np.sin(w)) - .3])); p = np.array([np.cos(w) * .30, h, np.sin(w) * .22]); a += faden([p, p + e * .3 + [0, -.05, 0], p + e * g.uniform(.55, .85)], .008, SEI)
    for i in range(je(voll=6, pc=5, q=2)): w = 1 + i * 1.7; a += spitze((np.cos(w) * .31, .5 + .16 * i, np.sin(w) * .24), (np.cos(w), .5, np.sin(w)), .15, .035, 5, KRI, 'kristall', seed=i, ringe=2)


@modell('Z_Eckennetz', 'Netz in der Kammerecke', 'Mine', None)
def _(a):
    """Dreieck zwischen zwei Wänden: Ecke im Ursprung, Kanten entlang +x und +z, Mitte bei y = 0 (wird unter der Decke aufgehängt)."""
    g = np.random.default_rng(5); n = je(voll=11, pc=9, q=7); w = np.linspace(.03, np.pi / 2 - .03, n); L = 2.5 / (np.cos(w) + np.sin(w)) * 1.05 * g.uniform(.93, 1.0, n); O = np.stack([np.cos(w), 0 * w, np.sin(w)], 1); hoch = .55 * np.sin(w * 2); c0 = np.array([.10, .30, .10]); E = O * L[:, None] + np.stack([0 * w, hoch - .35, 0 * w], 1)
    for i in range(n): a += faden([c0, (c0 + E[i]) / 2 + [0, -.10, 0], E[i]], .011, SEIH)
    m = je(voll=10, pc=8, q=4)
    for k in range(m):
        q = (k + 1) / m * .96; P = []
        for i in range(n): A = c0 + (E[i] - c0) * q + [0, -.4 * q * (1 - q), 0]; P.append(A); i + 1 < n and P.append((A + c0 + (E[i + 1] - c0) * q + [0, -.4 * q * (1 - q), 0]) / 2 + [0, -.03 - .03 * q, 0])
        a += rohr(np.array(P), .0075, je(voll=4, pc=4, q=3), 'weiss', None, zu=False).f(SEI if k % 2 else SEIH)
        for i in range(k % 2, len(P), je(voll=5, pc=6, q=12)): a += tau(P[i] - np.array([0, .015, 0]), g.uniform(.014, .024), i + k)
    for i in range(je(voll=9, pc=7, q=3)): p = c0 + (E[(i * 3) % n] - c0) * g.uniform(.4, .95); a += faden([p, p + [.02, -.25, .01], p + [0, -g.uniform(.4, .8), 0]], .006, SEI) + tau(p + [0, -g.uniform(.4, .5), 0], .018, i)


# ------------------------------------------------------------------ Sandgolem
@modell('S_Faust', 'Steinfaust', 'Wüste', None)
def _(a):
    """Fliegt mit den Knöcheln voran nach +z."""
    Q = lambda s, c='#e0b06a', f=.030: quader(2 * s[0], 2 * s[1], 2 * s[2], 'sandstein', f, c=c)
    a += Q((.315, .245, .24), '#d8a660', .05) + Q((.26, .20, .02), '#a87440', .015).t(0, -.02, .245)
    for i in range(4):
        x = -.237 + .158 * i; h = (.0, .022, .018, -.012)[i]; a += Q((.073, .068, .125), '#ecc078').r(-7, 0, 0).t(x, .170 + h, .285) + Q((.071, .112, .060), '#dca860').r(5, 0, 0).t(x, .035 + h, .395) + Q((.067, .052, .100), '#b98548', .022).t(x, -.115 + h, .305)
        a += klotz((.040, .012, .055), 60 + i, 9, c='#f6d08c', c2='#c08a4c', stoff='sandstein', schief=.3).t(x, .245 + h, .29)
    a += Q((.070, .064, .155), '#e8b86e').r(0, 66, 0).r(0, 0, -10).t(-.13, -.055, .485) + Q((.074, .070, .13), '#d09a56').r(0, 12, 0).t(-.345, -.045, .33)
    for i, (x, y, z) in enumerate(((.30, .20, -.12), (-.30, .18, .08), (.29, -.18, .12), (-.29, -.17, -.10), (.31, -.02, .16))): a += klotz((.05, .06, .07), 70 + i, 10, c='#c89456', c2='#8a5a30', stoff='sandstein', schief=.3).t(x, y, z)
    for z, h, k in ((-.20, .10, 1), (-.33, .055, .93)): a += kantig([(.44 * k, z - h / 2), (.475 * k, z - h * .34), (.475 * k, z + h * .34), (.44 * k, z + h / 2)], 4, 'metall', '#f0bc4a', dreh_=45, oval=.80).r(90, 0, 0)
    a += quader(.56, .43, .30, 'sandstein', .04, c='#c89456').t(0, 0, -.36) + klotz((.25, .20, .14), 41, 14, c='#b98548', c2='#8a5a30', stoff='sandstein', schief=.2, schnitt=(.8, .95)).t(0, 0, -.54)
    for i in range(je(voll=7, pc=6, q=3)): w = i * .9; a += klotz((.065, .055, .06), 50 + i, 10, c='#d8a660', c2='#94643a', stoff='sandstein', schief=.3).t(np.cos(w) * .20, np.sin(w) * .18, -.62 - .05 * (i % 3))
    a += kugel(.075, je(voll=14, pc=11, q=7), 'weiss', '#ffc850', sy=1).stoff('leucht').t(0, .262, .02) + reifen((0, .255, .02), .088, .018, '#f0bc4a')
    for p in ([(-.27, .250, .10), (-.18, .252, .02), (-.09, .250, .04)], [(.27, .250, .10), (.18, .252, .0), (.09, .250, .04)], [(.320, .10, -.05), (.322, -.02, .05), (.320, -.14, -.02)], [(-.320, .12, -.02), (-.322, .0, .06), (-.320, -.12, 0)]): a += ader(p, .013, '#ffd060')


def reifen(p, R, r, c): w = np.linspace(0, TAU, je(voll=25, pc=19, q=11))[:-1]; return rohr(np.stack([p[0] + np.cos(w) * R, np.full(len(w), p[1]), p[2] + np.sin(w) * R], 1), r, je(voll=7, pc=6, q=4), 'metall', c, geschlossen=True)


# ------------------------------------------------------------------ Vharok
def flammen(a, P, D, l, b, seed=1, n3=3):
    g = np.random.default_rng(seed); n = len(P); O = norm(np.cross(D, g.normal(0, 1, (n, 3)))); k = je(voll=n3, pc=max(2, n3 - 1), q=1)
    for i in range(k): w = i * TAU / max(k, 2) / 1.3; O2 = O * np.cos(w) + np.cross(norm(D), O) * np.sin(w); m = blaetter(P, norm(D + O2 * .12 * i), O2, l * (1 - .22 * i), b * (1 - .15 * i), rampe(['#ff5a10', '#ff9a20', '#ffd860'], g.uniform(0, 1, n)), form='lanze', stoff='weiss', mat='leucht'); a += m


@modell('G_Kugel', 'Glutkugel', 'Hölle', None)
def _(a):
    g = np.random.default_rng(5); a += kugel(.225, je(voll=22, pc=16, q=8), 'lava', '#ffb050').stoff('leucht')
    for i in range(je(voll=26, pc=17, q=7)): k = i + .5; y = 1 - 2 * k / je(voll=26, pc=17, q=7); r = np.sqrt(max(0, 1 - y * y)); w = k * 2.39996; d = np.array([np.cos(w) * r, y, np.sin(w) * r]); s = g.uniform(.050, .074); a += setz(klotz((s, .045, s * .9), 60 + i, 10, c='#5a4e5e', c2='#2c2430', stoff='obsidian', schief=.3, schnitt=(.68, .9)), d * .225, d)
    n = je(voll=16, pc=12, q=4); w = np.arange(n) * 2.4; D = norm(np.stack([np.cos(w) * .5, np.sin(w) * .5, np.full(n, -1.0)], 1)); flammen(a, D * .18, D, g.uniform(.34, .56, n), np.full(n, .11), 3)


@modell('G_Sichel', 'Feuersichel', 'Hölle', None)
def _(a):
    """Flammenbogen, 3 m breit, läuft nach +z."""
    g = np.random.default_rng(6); n = je(voll=15, pc=13, q=8); w = np.linspace(-1.15, 1.15, n); P = np.stack([np.sin(w) * 1.5, .30 + .24 * np.cos(w * 1.35), np.cos(w) * 1.1 - .9], 1); O = np.stack([np.sin(w), 0 * w, np.cos(w)], 1)
    a += rohr(spline(P, je(voll=4, pc=3, q=2)), lambda t: .012 + .085 * np.sin(np.pi * t) ** .8, je(voll=10, pc=8, q=5), 'lava', None).stoff('leucht').f('#ffd070')
    m = je(voll=46, pc=34, q=14); t = np.linspace(.03, .97, m); Q = np.stack([np.interp(t * (n - 1), range(n), P[:, i]) for i in range(3)], 1); E = np.stack([np.interp(t * (n - 1), range(n), O[:, i]) for i in range(3)], 1); k = np.sin(np.pi * t) ** .7; flammen(a, Q, norm(-E * .9 + np.c_[g.normal(0, .15, m), .55 + g.uniform(-.2, .5, m), g.normal(0, .15, m)]), (.25 + .55 * k) * g.uniform(.75, 1.2, m), .07 + .10 * k, 4); flammen(a, Q, norm(E + np.c_[0 * t, .15 + 0 * t, 0 * t]), .16 + .22 * k, .06 + .06 * k, 9, 2)


@modell('G_Schwert', 'Glutschwert im Fels', 'Hölle', None)
def _(a):
    g = np.random.default_rng(7); Y = [.10, .36, .60, .66, .92, 1.16, 1.22]; Wi = [.085, .095, .105, .086, .092, .098, .070]
    for z in (1, -1):
        for x0, x1, c in ((-1, -.34, '#4a404e'), (-.34, 0, '#ff8a28'), (0, .34, '#ff8a28'), (.34, 1, '#4a404e')):
            for i in range(len(Y) - 1): d = lambda x: z * (.030 * (1 - abs(x)) if abs(x) > .2 else .008 if x == 0 else .022); q = [np.array([x * Wi[j] * 1.0, Y[j], d(x)]) for j, x in ((i, x0), (i, x1), (i + 1, x1), (i + 1, x0))]; q = q if z > 0 else q[::-1]; N = norm(np.cross(q[1] - q[0], q[2] - q[0])); m = M(np.array(q), np.tile(N, (4, 1)), uv('eisen' if c[1] == '4' else 'lava', np.array([v[1] for v in q]), np.array([v[0] * .12 for v in q])), None, None, np.array([(0, 1, 2), (0, 2, 3)])).stoff('atlas' if c[1] == '4' else 'leucht'); m.C = np.tile(lin(c) if c[1] == '4' else misch('#ff5a10', '#ffd060', .5), (4, 1)) * 1.0; a += m
    a += quader(.42, .055, .075, 'metall', .014, c='#d89a34').t(0, 1.25, 0) + sum((dorn([(s * .20, 1.25, 0), (s * .30, 1.27, 0), (s * .37, 1.36, 0)], .036, .004, 9, 'metall', c=('#d89a34', '#ffe08a'), seg=2, seed=2, rille=0) for s in (1, -1)), M()) + dreh([(.024, 1.27), (.028, 1.36), (.024, 1.45), (.027, 1.54), (.024, 1.58)][::-1], je(voll=12, pc=10, q=6), 'eiche', '#6a2a1c') + kugel(.050, je(voll=14, pc=10, q=6), 'metall', '#d89a34').t(0, 1.61, 0) + kugel(.026, je(voll=10, pc=8, q=5), 'weiss', '#ffc040').stoff('leucht').t(0, 1.25, .045)
    for i in range(je(voll=4, pc=4, q=2)): a += reifen((0, 1.33 + i * .06, 0), .027, .005, '#ffd070')
    for i in range(je(voll=9, pc=8, q=5)): w = i * TAU / 9 * (1 if S.art != 'q' else 1.8); s = g.uniform(.13, .24); a += klotz((s, s * .9, s * .8), 70 + i, 12, c='#5a4e5e', c2='#241c28', stoff='obsidian', schief=.4, schnitt=(.66, .9)).r(g.uniform(-25, 25), i * 40, g.uniform(-25, 25)).t(np.cos(w) * .20, .05, np.sin(w) * .20)
    for i in range(je(voll=7, pc=6, q=3)): w = i * .9 + .2; d = np.array([np.cos(w), 0, np.sin(w)]); s = np.array([-d[2], 0, d[0]]); a += ader([d * .10 + [0, .05, 0], d * .34 + [0, .035, 0] + s * .05, d * .58 + [0, .03, 0] - s * .05, d * g.uniform(.75, .95) + [0, .02, 0]], .024, '#ffa030')
    n = je(voll=16, pc=12, q=5); y = np.linspace(.18, 1.1, n); s = np.where(np.arange(n) % 2, 1., -1.); flammen(a, np.stack([s * .085, y, 0 * y], 1), np.stack([s * .5, 1 + 0 * y, g.normal(0, .2, n)], 1), g.uniform(.16, .30, n), np.full(n, .075), 5)


@modell('G_Stele', 'Duellstele', 'Hölle', None)
def _(a):
    a += kantig([(.34, -.05), (.33, .10), (.27, .14), (.25, .60), (.21, 1.06), (.12, 1.22), (.0, 1.40)], 4, 'obsidian', '#8a7a92', oval=.62, seed=3, rau=.012, c2='#4a3e50'); a += kantig([(.40, -.06), (.42, .02), (.38, .10), (.30, .11)], 4, 'metall', '#c88a34', oval=.66) + kantig([(.262, .60), (.285, .62), (.285, .66), (.255, .68)], 4, 'metall', '#d89a34', oval=.62) + kantig([(.215, 1.02), (.240, 1.04), (.238, 1.08), (.205, 1.10)], 4, 'metall', '#d89a34', oval=.62)
    for z in (1, -1):
        f = lambda L, r=.013: ader([(x, y, z * (.128 - .030 * (y - .14))) for x, y in L], r, '#ffb040'); a += f([(0, .20), (0, .38), (0, .55)], .018) + f([(-.09, .46), (0, .54), (.09, .46)], .016) + f([(-.08, .24), (0, .32), (.08, .24)], .014) + f([(0, .72), (-.07, .80), (0, .92), (.07, .80), (0, .72)], .014)
    a += kugel(.030, je(voll=12, pc=9, q=6), 'weiss', '#ffe090').stoff('leucht').t(0, .82, .108)
    for i in range(je(voll=6, pc=5, q=3)): w = i * 1.1; a += klotz((.15, .11, .13), 90 + i, 10, c='#5a4e5e', c2='#241c28', stoff='obsidian', schief=.4).t(np.cos(w) * .36, .04, np.sin(w) * .28)
    n = je(voll=7, pc=6, q=3); w = np.arange(n) * 2.4; flammen(a, np.stack([np.cos(w) * .03, np.full(n, 1.30), np.sin(w) * .03], 1), np.stack([np.cos(w) * .25, np.ones(n), np.sin(w) * .25], 1), np.linspace(.42, .26, n), np.full(n, .10), 8)

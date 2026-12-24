"""Kristallnest der Veshra neu: Bodennetz, Eckennetz, Eier, eingesponnener Kumpel, Seidenknäuel. Dünne, verjüngte Fäden, durchhängende Fangspirale, Risse, Tau und Beute."""
from hilfe import *
SEI, SEIH, SEID, KRI = '#b4c2d6', '#f2f8ff', '#8794aa', ('#1c8a94', '#b8fff2')


def faden(p, r=.005, c=SEI, n=4, seg=4, mat='atlas', spitz=.0, zu=False):
    """Seidenfaden durch die Punkte; spitz = Verjüngung zum Ende."""
    return rohr(spline(np.asarray(p, float), je(voll=seg, pc=max(2, seg - 2), q=max(1, seg // 3))), lambda t: r * (1 - spitz * t), je(voll=n + 1, pc=n, q=3), 'weiss', None, zu=zu).stoff(mat).f(c)
def tau(p, r, i=0): return kugel(r, je(voll=9, pc=6, q=4), 'weiss', ('#9ffcf0', '#e8fffb', '#7fd8ff')[i % 3], sy=1.15).stoff('leucht').t(*p)
def kette(P, r, c, enden=0.0):
    """Dünner Zug durch viele Punkte ohne weitere Glättung (Fangspirale)."""
    return rohr(np.asarray(P, float), r, je(voll=4, pc=3, q=3), 'weiss', None, zu=False).f(c)
def buendel(L, r, seed=0, c=SEI):
    """Eingewickelte Beute: Spindel entlang +y mit umlaufenden Fäden."""
    g = np.random.default_rng(seed); k = je(voll=7, pc=5, q=3); m = dreh(spline([(0, 0), (r * .55, L * .10), (r, L * .42), (r * .82, L * .74), (r * .30, L * .94), (0, L)], je(voll=4, pc=2, q=1)), je(voll=16, pc=10, q=6), 'weiss', '#c2cede', hart=180)
    for i in range(k): h = L * (.12 + .74 * i / k); w = np.linspace(0, TAU, je(voll=15, pc=9, q=6))[:-1]; y = h + np.sin(w + i * 2) * L * .10; q = np.interp(y / L, [0, .10, .42, .74, .94, 1], [0, .55, 1, .82, .30, 0]) * r + .003; m = m + rohr(np.stack([np.cos(w) * q, y, np.sin(w) * q], 1), .0042, 3, 'weiss', None, geschlossen=True).f(SEIH if i % 2 else SEID)
    return m


@modell('Z_Netz', 'Bodennetz', 'Mine', None)
def _(a):
    """Rundes Netz, Halbmesser 1, wenige Zentimeter über dem Boden an Steinen verspannt; Tautropfen leuchten."""
    g = np.random.default_rng(21); n = je(voll=19, pc=17, q=12); w = np.arange(n) * TAU / n + g.uniform(-.55, .55, n) * TAU / n * .42; L = g.uniform(.86, 1.07, n); O = np.stack([np.cos(w), 0 * w, np.sin(w)], 1); fuss = np.array([.045 if i % 3 == 0 else .012 for i in range(n)])
    hoehe = lambda q, i: .135 * (1 - q) ** 1.7 + fuss[i] * q + .012      # Mitte wie ein flaches Zelt angehoben
    ort = lambda i, q: O[i] * (L[i] * q) + np.array([0, hoehe(q, i), 0])
    # Speichen: zur Mitte dicker, am Ende gabeln sie sich in zwei, drei Haltefäden
    for i in range(n):
        a += faden([ort(i, 0.02), ort(i, .34), ort(i, .68), ort(i, .93)], je(voll=.0050, pc=.0052, q=.0058), SEIH if i % 2 else SEI, spitz=.45, seg=5)
        for k in range(je(voll=3, pc=2, q=1)): v = (k - 1 if S.art == 'voll' else k - .5 if S.art == 'pc' else 0) * .085; e = O[i] * L[i] * g.uniform(1.0, 1.08) + np.array([-O[i][2], 0, O[i][0]]) * v; e[1] = fuss[i] * .55 if i % 3 == 0 else .003; a += faden([ort(i, .90), (ort(i, .90) + e) / 2 + [0, -.004, 0], e], .0042, SEI, spitz=.4)
    # Nabe: dichter Kranz und Seidenknoten
    for k in range(je(voll=5, pc=4, q=2)): q = .035 + .022 * k; a += kette([ort(i % n, q) + [0, .004, 0] for i in range(n + 1)], .0036, SEIH)
    a += brocken((.030, .014, .030), 5, 10, 6, 4, c='#e6eef8', c2='#b0bed2', stoff='weiss', nmin=1).t(0, .150, 0)
    # Fangspirale: ein durchgehender Faden, hängt zwischen den Speichen zur Mitte hin durch; zwei Felder sind zerrissen
    um = je(voll=13, pc=11, q=6); riss = {int(n * .28): (.44, .80), int(n * .28) + 1: (.52, .70), int(n * .74): (.30, .62)}; P, zug = [], []
    def lege():
        nonlocal P
        if len(P) > 1: zug.append(P)
        P = []
    for s in range(um * n):
        i, q0, q1 = s % n, .17 + .76 * (s / (um * n)) ** .92, .17 + .76 * ((s + 1) / (um * n)) ** .92; j = (i + 1) % n
        if i in riss and riss[i][0] < q0 < riss[i][1]:
            lege()
            if S.art != 'q' or s % 2: e = ort(i, q0); a += faden([e, e + O[i] * .012 + [0, -.02, 0] + (ort(j, q0) - e) * .20, [*(e + (ort(j, q0) - e) * g.uniform(.24, .40))[[0]], .004, *(e + (ort(j, q0) - e) * g.uniform(.24, .40))[[2]]]], .0026, SEI, seg=3)
            continue
        A, B = ort(i, q0), ort(j, q1)
        if not P: P.append(A)
        if S.art != 'q': m = je(voll=3, pc=1); P += [A + (B - A) * t - (A + B) / 2 * .085 * (4 * t * (1 - t)) * np.array([1, 0, 1]) - [0, .012 * 4 * t * (1 - t), 0] for t in np.arange(1, m + 1) / (m + 1)]
        P.append(B)
    lege()
    for k, z in enumerate(zug):
        z = np.array(z); st = je(voll=60, pc=40, q=24)
        for o in range(0, len(z) - 1, st): a += kette(z[o:o + st + 1], je(voll=.0022, pc=.0024, q=.0030), SEI if (o // st + k) % 3 else SEIH)
    # Tau auf der Spirale
    Z = np.concatenate([np.array(z) for z in zug]); pick = g.permutation(len(Z))[:je(voll=64, pc=34, q=9)]
    for k, i in enumerate(pick): a += tau(Z[i] + [0, .002, 0], g.uniform(.0055, .012) * je(voll=1, pc=1.1, q=1.35), k)
    # Haltesteine mit Seidenfächer, Beute, Kristallsplitter
    for i in range(0, n, 3):
        p = O[i] * L[i] * 1.02; s = g.uniform(.040, .062); a += brocken((s, s * .62, s * .82), 40 + i, 12, 8, 5, c='#8e98a8', c2='#4e5868', nmin=2).r(0, g.uniform(0, 360), 0).t(p[0], s * .30, p[2])
        for k in range(je(voll=5, pc=3, q=1)): b = w[i] + np.pi + (k - je(voll=2, pc=1, q=0)) * .30; d = np.array([np.cos(b), 0, np.sin(b)]); a += faden([p + [0, s * .85, 0], p + d * s * .85 + [0, s * .55, 0], p + d * s * 1.9 + [0, .004, 0]], .0034, SEIH if k % 2 else SEI, spitz=.5, seg=3)
    for (i, q, l, r, ry, s) in [(int(n * .52), .56, .150, .034, 35, 3), (int(n * .10), .74, .105, .026, 120, 5), (int(n * .85), .40, .085, .020, 210, 8)][:je(voll=3, pc=3, q=2)]: p = ort(i, q); a += buendel(l, r, s).r(0, 0, 84).r(0, ry, 0).t(p[0], p[1] + r * .7, p[2])
    for i in range(je(voll=7, pc=5, q=2)): b, q = g.uniform(0, TAU), g.uniform(.25, .9); a += spitze((np.cos(b) * q, .0, np.sin(b) * q), (np.cos(b * 3) * .5, 1, np.sin(b * 3) * .5), g.uniform(.05, .10), .013, 5, KRI, 'kristall', seed=i, ringe=2)


@modell('Z_Eckennetz', 'Netz in der Kammerecke', 'Mine', None)
def _(a):
    """Dreieck zwischen zwei Wänden: Ecke im Ursprung, Kanten entlang +x und +z, Mitte bei y = 0 (wird unter der Decke aufgehängt)."""
    g = np.random.default_rng(5); n = je(voll=15, pc=13, q=9); w = np.linspace(.02, np.pi / 2 - .02, n) + np.r_[0, g.uniform(-.022, .022, n - 2), 0]; L = 2.5 / (np.cos(w) + np.sin(w)) * 1.05 * np.r_[1, g.uniform(.86, 1.0, n - 2), 1]; O = np.stack([np.cos(w), 0 * w, np.sin(w)], 1); hoch = .55 * np.sin(w * 2)
    def lage(c0, E, hang, r0, rs, um, seed, ri):
        g = np.random.default_rng(seed); m = M(); ort = lambda i, q: c0 + (E[i] - c0) * q + np.array([0, -hang * 4 * q * (1 - q) * .25, 0]); Z = []
        for i in range(n):
            m = m + faden([ort(i, 0), ort(i, .3), ort(i, .62), ort(i, 1)], r0, SEIH if i % 2 else SEI, spitz=.35, seg=5)
            if 0 < i < n - 1:
                for k in range(je(voll=2, pc=1, q=0)): v = g.uniform(-.16, .16); e = E[i] + (E[min(n - 1, i + 1)] - E[max(0, i - 1)]) * v + O[i] * .05 + [0, g.uniform(-.05, .16), 0]; m = m + faden([ort(i, .84), (ort(i, .84) + e) / 2 + [0, -.02, 0], e], r0 * .55, SEI, spitz=.4)
        for k in range(um):
            q = .08 + .88 * ((k + 1) / um) ** .95; P = []
            for i in range(n - 1):
                if (i, k) in ri: m = m + faden([ort(i, q), ort(i, q) + [.01, -.09, .01], ort(i, q) + [.03, -g.uniform(.16, .34), .0]], rs * .85, SEI, seg=3, spitz=.4); len(P) > 1 and Z.append(P); P = []; continue
                A, B = ort(i, q), ort(i + 1, q); P = P or [A]; h = np.linalg.norm(B - A); s = je(voll=4, pc=2, q=1); T = np.arange(1, s + 1) / (s + 1); P += [A + (B - A) * t - (A + B - 2 * c0) / 2 * .05 * 4 * t * (1 - t) - [0, .13 * h * 4 * t * (1 - t), 0] for t in T] + [B]
            len(P) > 1 and Z.append(P)
        for k, P in enumerate(Z): m = m + kette(P, rs, SEI if k % 3 else SEIH)
        return m, np.concatenate([np.array(p) for p in Z])
    E = O * L[:, None] + np.stack([0 * w, hoch - .35, 0 * w], 1); um = je(voll=16, pc=12, q=7); m, Z = lage(np.array([.10, .30, .10]), E, .42, .0060, je(voll=.0028, pc=.0030, q=.0040), um, 3, {(int(n * .62), int(um * .62)), (int(n * .62), int(um * .72)), (int(n * .3), int(um * .85)), (int(n * .3) + 1, int(um * .85))}); a += m
    if S.art != 'q': m, Z2 = lage(np.array([.05, .02, .05]), O * L[:, None] * .56 + np.stack([0 * w, hoch * .5 - .62, 0 * w], 1), .30, .0055, .0028, je(voll=9, pc=6), 9, {(3, 5), (4, 5), (8, 3)}); a += m   # zweite, tiefere Lage
    for k, i in enumerate(g.permutation(len(Z))[:je(voll=70, pc=36, q=10)]): a += tau(Z[i] - np.array([0, .008, 0]), g.uniform(.008, .017), k)
    for i in range(je(voll=14, pc=10, q=5)): p = Z[(i * 137) % len(Z)]; l = g.uniform(.25, .85); a += faden([p, p + [.02, -l * .4, .01], p + [g.uniform(-.03, .03), -l, 0]], .0038, SEI, spitz=.4) + tau(p + [0, -l, 0], g.uniform(.010, .020), i)
    for i, (q, l, r, h) in enumerate([(.55, .30, .070, .28), (.72, .20, .048, .42), (.36, .15, .040, .20)][:je(voll=3, pc=3, q=2)]): j = [int(n * .5), int(n * .22), int(n * .78)][i]; p = np.array([.10, .30, .10]) + (E[j] - [.10, .30, .10]) * q - [0, .10, 0]; a += faden([p, p + [.01, -h * .5, 0], p + [0, -h, 0]], .0050, SEIH) + buendel(l, r, i + 11).t(p[0], p[1] - h - l * .96, p[2])   # hängende Beute


@modell('Z_Ei', 'Spinneneier', 'Mine', None)
def _(a):
    """Gelege: in durchscheinenden Hüllen zeichnen sich die Jungen ab; ein Ei ist geschlüpft. Seidenpolster und Haltefäden."""
    g = np.random.default_rng(7); L = [(0, 0, .30, .40), (.36, .12, .22, .29), (-.30, .20, .24, .31), (.05, -.36, .20, .26), (-.26, -.22, .16, .21), (.30, -.26, .15, .19), (.10, .38, .15, .20)][:je(voll=7, pc=7, q=6)]
    for i, (x, z, r, h) in enumerate(L):
        offen = i == 4; pr = [(0, -.02), (r * .62, .01), (r * .96, h * .42), (r, h * .74), (r * .84, h * 1.32), (r * .42, h * 1.68), (0, h * 1.80)]; pr = pr[:5] if offen else pr; nk = je(voll=34, pc=22, q=12)
        e = dreh(spline(pr, je(voll=6, pc=4, q=2)), nk, 'weiss', '#ffffff', hart=180, mod=(lambda b, y, r=r, h=h, i=i: 1 + .022 * np.sin(b * 3 + i + y * 9 / h) + .012 * np.sin(b * 7 - y * 14 / h)) if S.art != 'q' else None, hohl=offen); P = e.P; y = np.clip(P[:, 1] / (h * 1.8), 0, 1); b = np.arctan2(P[:, 2], P[:, 0])
        if offen: k = P[:, 1] > h * 1.05; P[k, 1] += (.12 * np.sin(b[k] * 5) + .07 * np.sin(b[k] * 11 + 1)) * h * np.clip((P[k, 1] / h - 1.05) / .27, 0, 1)   # gezackter Rand
        # Junges: Leib und angezogene Beine als dunkler Schatten in der Hülle, zur Kammer hin
        F = misch('#035a66', '#54f6e0', y ** .9); 
        for k in range(1 if S.art == 'q' else 2):
            b0 = [1.35, 1.35 + np.pi][k] + i * .7; db = np.angle(np.exp(1j * (b - b0))) * r; dy = P[:, 1] - h * (.80 + .05 * np.sin(i * 2)); leib = np.exp(-((db / (r * .36)) ** 2 + (dy / (h * .34)) ** 2) ** 1.6); kopf = np.exp(-((db / (r * .22)) ** 2 + ((dy + h * .44) / (h * .18)) ** 2) ** 1.6); q = np.hypot(db / r, dy / h); bein = np.exp(-(np.sin(np.arctan2(dy / h, db / r) * 4 + q * 3.0) / .42) ** 2) * np.exp(-((q - .58) / .20) ** 2)
            F = F * (1 - .88 * np.clip(np.maximum(np.maximum(leib, kopf), bein * .8), 0, 1))[:, None] if not offen else F
        ad = np.exp(-(np.sin(b * 5 + np.sin(P[:, 1] * 22 / h * .4) * 1.3 + i) / .16) ** 2) * (y > .1); e.C = np.clip(F * (.90 + .30 * ad)[:, None] * (1.12 if not offen else .72), 0, 1.35); a += e.stoff('leucht').t(x, 0, z)
        if offen:   # Innenseite, Scherben
            ii = dreh(spline([(q * .955, max(t, .02)) for q, t in pr[1:]], je(voll=4, pc=3, q=1))[::-1], nk, 'weiss', '#1a6a74', hart=180, hohl=True); b = np.arctan2(ii.P[:, 2], ii.P[:, 0]); k = ii.P[:, 1] > h * 1.05; ii.P[k, 1] += (.12 * np.sin(b[k] * 5) + .07 * np.sin(b[k] * 11 + 1)) * h * np.clip((ii.P[k, 1] / h - 1.05) / .27, 0, 1); a += ii.t(x, 0, z)
            for k in range(je(voll=7, pc=5, q=2)): b = -2.4 + k * .37; q = g.uniform(1.25, 1.9) * r; a += spitze((x + np.cos(b) * q, .035, z + np.sin(b) * q), (np.cos(b * 5), .35, np.sin(b * 5)), g.uniform(.05, .09), .022, 4, ('#0a7a80', '#8ffcec'), 'weiss', seed=k, ringe=1)
        nf = je(voll=11, pc=8, q=4); hm = 1.0 if offen else 1.8
        for k in range(nf):
            w = k * TAU / nf + i + g.uniform(-.12, .12); t = np.linspace(0, 1, je(voll=11, pc=7, q=5)); q = np.interp(t, [0, .10, .25, .45, .60, .78, .92, 1], np.array([1.42, 1.13, 1.035, 1.03, 1.0, .76, .36, .03])[:]) * r if not offen else np.interp(t, [0, .15, .5, 1], [1.42, 1.10, 1.02, 1.015]) * r; dr = (1.5 if k % 3 == 0 else -.9 if k % 3 == 1 else .5) * t; a += rohr(np.stack([np.cos(w + dr) * q + x, t * h * hm + .004, np.sin(w + dr) * q + z], 1), lambda s: .0062 * (1 - .35 * s), je(voll=5, pc=4, q=3), 'weiss', None, zu=False).f((SEIH, SEI, SEID)[k % 3])
        if not offen: a += dreh(spline([(r * .16, 0), (r * .10, h * .07), (r * .045, h * .16), (0, h * .20)], 3), je(voll=12, pc=8, q=5), 'weiss', '#e2eaf4', hart=180).t(x, h * 1.775, z)   # Schopf, an dem die Fäden zusammenlaufen
        for k in range(je(voll=4, pc=3, q=1)): b = g.uniform(0, TAU); yy = h * g.uniform(.35, 1.0); a += tau((x + np.cos(b) * r * 1.04, yy, z + np.sin(b) * r * 1.04), g.uniform(.008, .014), k + i)
    n = je(voll=26, pc=18, q=8)
    for i in range(n): w = i * TAU / n + g.uniform(-.1, .1); d = np.array([np.cos(w), 0, np.sin(w)]); l = g.uniform(.70, .98); a += faden([d * .36 + [0, .15, 0], d * .50 + [0, .055, 0], d * l + [0, .002, 0]], .0062, SEIH if i % 3 == 0 else SEI, spitz=.6)
    a += brocken((.53, .075, .49), 7, 26, 9, 6, c='#7a828e', c2='#4a525e', rau=.03, risse=.5) + brocken((.44, .07, .40), 9, 18, 6, 4, c='#c4d0e0', c2='#8794aa', stoff='weiss', rau=.05).t(0, .035, 0)   # Fels und Seidenpolster
    for i in range(je(voll=9, pc=7, q=3)): b = g.uniform(0, TAU); q = g.uniform(.46, .60); a += spitze((np.cos(b) * q, .01, np.sin(b) * q), (np.cos(b) * .8, 1, np.sin(b) * .8), g.uniform(.09, .20), .026, 6, KRI, 'kristall', seed=i, ringe=3)


@modell('Z_Kokon', 'Eingesponnener Kumpel', 'Mine', None)
def _(a):
    """Lehnt aufrecht an der Wand (Rücken zu −z): Helm mit Lampe, Bart, Hand mit Hacke und Stiefel schauen aus der Seide."""
    g = np.random.default_rng(8); hs = np.array([.10, .22, .42, .62, .88, 1.10, 1.28, 1.42, 1.52, 1.62, 1.72]); bx = np.array([.17, .21, .235, .255, .285, .335, .355, .315, .205, .150, .120]); bz = np.array([.15, .17, .185, .200, .215, .245, .240, .215, .175, .135, .110])
    rad = lambda y, b: 1 / np.sqrt((np.cos(b) / np.interp(y, hs, bx)) ** 2 + (np.sin(b) / np.interp(y, hs, bz)) ** 2) * (1 + .030 * np.sin(y * 9 + b * 2) + .10 * np.exp(-((y - 1.02) / .14) ** 2) * np.exp(-(np.angle(np.exp(1j * (b - 1.2))) / .55) ** 2) + .09 * np.exp(-((y - .60) / .10) ** 2) * np.exp(-(np.angle(np.exp(1j * (b - 1.95))) / .40) ** 2))   # Schultern, verschränkter Arm, Knie
    nr, na = je(voll=72, pc=40, q=16), je(voll=52, pc=32, q=14); Y, B = np.meshgrid(np.linspace(.09, 1.74, nr), np.linspace(0, TAU, na + 1), indexing='ij'); lage = lambda y, b: np.abs(np.sin(y * 27 + b * 1.5 + np.sin(b * 2 + y * 3) * 1.2)) ** .6 * .5 + np.abs(np.sin(y * 19 - b * 2.0 + 1)) ** .6 * .5; R = rad(Y, B) * (1 + .040 * (lage(Y, B) - .5)); P = np.stack([np.cos(B) * R, Y, np.sin(B) * R], -1)
    du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1); dv[:, 0] = dv[:, -1] = (P[:, 1] - P[:, -2]) / 2; N = norm(np.cross(du, dv)); N *= np.sign((N * np.stack([np.cos(B), 0 * B, np.sin(B)], -1)).sum(-1, keepdims=True)); i = np.arange(P[..., 0].size).reshape(Y.shape); q0, q1, q2, q3 = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()
    b = M(P.reshape(-1, 3), N.reshape(-1, 3), uv('weiss', Y.ravel(), .5 + 0 * Y.ravel()), None, None, np.r_[np.c_[q0, q1, q2], np.c_[q0, q2, q3]]); b.C = np.clip(misch('#7c8aa2', '#eef4fc', np.clip(lage(Y, B), 0, 1).ravel()) * (.62 + .22 * Y.ravel()[:, None]), 0, 1.2); a += b
    for i in range(je(voll=34, pc=24, q=10)):   # umlaufende Bänder in drei Richtungen
        y0 = g.uniform(.18, 1.60); nei = (.26, -.30, .06)[i % 3] * g.uniform(.6, 1.2); w = np.linspace(0, TAU, je(voll=33, pc=21, q=12))[:-1]; y = np.clip(y0 + np.sin(w + i * 1.9) * nei, .11, 1.71); q = rad(y, w) * 1.022 + .004; a += rohr(np.stack([np.cos(w) * q, y, np.sin(w) * q], 1), g.uniform(.0055, .0105), je(voll=5, pc=4, q=3), 'weiss', None, geschlossen=True).f((SEIH, SEI, SEID)[i % 3])
    k = je(voll=26, pc=18, q=8); a += dreh(spline([(.150, 1.60), (.172, 1.68), (.168, 1.74)], 3), k, 'eiche', '#c89a78', hart=180) + kugel(.026, je(voll=12, pc=8, q=5), 'eiche', '#d8a080').t(0, 1.665, .178)   # Gesicht zwischen Seide und Helm, Nase
    for s in (1, -1): a += kugel(.023, je(voll=14, pc=10, q=6), 'weiss', '#f4f8fa').t(s * .060, 1.692, .152) + kugel(.0135, je(voll=10, pc=8, q=5), 'weiss', '#1a2026').t(s * .057, 1.690, .1655) + dorn([(s * .025, 1.716, .176), (s * .060, 1.728, .170), (s * .092, 1.716, .148)], .011, .004, 6, 'eiche', c=('#6a4a34', '#8a6446'), seg=2, seed=s + 2, rille=0)
    m_ = je(voll=26, pc=16, q=8); x = np.linspace(-.12, .12, m_)
    for i in range(m_): l = (.17 - 3.6 * x[i] ** 2) * g.uniform(.85, 1.15); z0 = .168 - x[i] ** 2 * 2.2; a += dorn([(x[i], 1.635, z0), (x[i] * 1.10, 1.635 - l * .5, z0 + .038), (x[i] * .75 + g.uniform(-.012, .012), 1.635 - l, z0 + .030)], .016 if S.art != 'q' else .024, .002, je(voll=6, pc=5, q=3), 'eiche', c=('#8a5a34', '#d8a060'), seg=2, seed=i, rille=0)   # Bart
    k = je(voll=40, pc=26, q=14); a += dreh(spline([(0, 1.955), (.075, 1.945), (.135, 1.905), (.178, 1.830), (.188, 1.755), (.194, 1.742), (.262, 1.726), (.270, 1.712), (.262, 1.702), (.186, 1.712)], je(voll=5, pc=3, q=1)), k, 'eisen', '#d09040', hart=50).s_(1, 1, 1.12) + dreh([(.1905, 1.765), (.1975, 1.762), (.1975, 1.788), (.1885, 1.790)], k, 'eiche', '#5a3a28', hart=40).s_(1, 1, 1.12)
    a += rohr(np.stack([0 * (w := np.linspace(-1.15, 1.15, je(voll=17, pc=11, q=6))), 1.752 + np.cos(w) * .205, np.sin(w) * .215], 1), .012, je(voll=8, pc=6, q=4), 'eisen', '#e0a858')   # Helmkamm
    a += dreh([(0, .095), (.040, .094), (.052, .088), (.060, .070), (.052, .058), (.058, .020), (.046, 0), (0, 0)], je(voll=24, pc=16, q=9), 'metall', '#f0c460', hart=40).r(80, 0, 0).t(0, 1.818, .185) + kugel(.043, je(voll=16, pc=12, q=7), 'weiss', '#d8fff4', sy=.55).r(80, 0, 0).stoff('leucht').t(0, 1.834, .276)
    for i in range(je(voll=8, pc=6, q=3)): w = i * TAU / je(voll=8, pc=6, q=3); a += kugel(.0085, je(voll=8, pc=6, q=4), 'metall', '#f8d880').t(np.cos(w) * .228, 1.728, np.sin(w) * .228 * 1.12)
    for s in (1, -1):   # Stiefel: Schaft, Kappe, Sohle, Schnürung
        t = np.array([s * .105, 0, .02]); a += dreh([(.070, .02), (.074, .06), (.070, .13), (.080, .185), (.086, .20), (.080, .206), (.070, .200)], je(voll=20, pc=13, q=8), 'eiche', '#6a4a36', hart=50).t(*t) + brocken((.070, .052, .115), 14 + s, 20, 14, 4, schief=.08, c='#6e4c36', c2='#3a281c', stoff='eiche').t(t[0] + s * .008, .062, .095) + brocken((.078, .015, .150), 18 + s, 8, 14, 2, schief=.03, c='#3a3230', c2='#241e1c', stoff='eisen').t(t[0] + s * .006, .015, .070) + brocken((.060, .034, .040), 22 + s, 12, 10, 3, schief=.06, c='#a8b0ba', c2='#6a727c', stoff='eisen').t(t[0] + s * .010, .058, .178)
        for i in range(je(voll=4, pc=3, q=0)): a += rohr([(t[0] - .042, .092 + i * .020, .118 - i * .017), (t[0], .112 + i * .020, .128 - i * .017), (t[0] + .042, .092 + i * .020, .118 - i * .017)], .0052, 5, 'eiche', '#e0c090')
    # Freier Arm mit der Spitzhacke
    a += dorn([(.27, 1.12, .12), (.37, 1.00, .24), (.385, .86, .315)], .062, .034, je(voll=12, pc=9, q=6), 'weiss', c=('#34507e', '#5a7cb0'), seed=3, rille=.10, seg=4) + dreh([(.043, -.018), (.049, 0), (.043, .022)], je(voll=14, pc=10, q=7), 'eiche', '#8a5a34').r(28, 0, 6).t(.386, .868, .312) + brocken((.040, .046, .034), 31, 14, 6, 6, schief=.1, c='#d8a07c', c2='#a87050', stoff='eiche').t(.390, .812, .334)
    for k in range(4 if S.art != 'q' else 3): a += rohr(spline([(.352 + .024 * k, .838, .345), (.356 + .023 * k, .815, .382), (.360 + .022 * k, .785, .372), (.362 + .020 * k, .782, .345)], je(voll=4, pc=2, q=1)), .0125, je(voll=8, pc=6, q=4), 'eiche', '#d8a07c')
    stiel = [(.12, .765, .355), (.36, .800, .356), (.62, .842, .350)]; a += rohr(spline(stiel, je(voll=6, pc=3, q=1)), .0165, je(voll=10, pc=7, q=5), 'eiche', '#b08050') + dreh([(.026, -.03), (.030, 0), (.026, .03)], je(voll=12, pc=8, q=6), 'eisen', '#8a94a0').r(0, 0, -80).t(.60, .839, .350) + dorn([(.60, .84, .350), (.605, .98, .345), (.575, 1.11, .335)], .026, .003, je(voll=8, pc=6, q=5), 'eisen', c=('#6a7480', '#c8d4e0'), seg=4, seed=2, rille=0) + dorn([(.60, .84, .350), (.610, .72, .345), (.590, .60, .335)], .026, .006, je(voll=8, pc=6, q=5), 'eisen', c=('#6a7480', '#c8d4e0'), seg=4, seed=5, rille=0)
    n = je(voll=30, pc=20, q=9)   # Haltefäden zur Wand und zum Boden
    for i in range(n):
        s = 1 if i % 2 else -1; h = .20 + 1.45 * i / n; w = np.pi / 2 + s * g.uniform(1.3, 1.9); q = rad(h, w); p = np.array([np.cos(w) * q, h, np.sin(w) * q]); e = np.array([s * g.uniform(.50, .92), max(.03, h + g.uniform(-.25, .45)), -.34]) if i % 5 else np.array([s * g.uniform(.45, .8), .004, g.uniform(-.1, .35)]); a += faden([p, (p + e) / 2 + [0, -min(.05, (p[1] + e[1]) * .2), 0], e], .0062, SEIH if i % 3 == 0 else SEI, spitz=.35)
        if S.art != 'q' and i % 4 == 0: m = (p + e) / 2 + [0, -.045, 0]; a += tau(m, .011, i) + faden([m, m + [.01, -.08, .01], m + [0, -.16, 0]], .003, SEI, spitz=.5)
    for i in range(je(voll=8, pc=6, q=3)): w = .6 + i * 1.3; h = .45 + .15 * i; q = rad(h, w) * .97; a += spitze((np.cos(w) * q, h, np.sin(w) * q), (np.cos(w), .6, np.sin(w)), g.uniform(.09, .16), .028, 6, KRI, 'kristall', seed=i, ringe=3)
    for i in range(je(voll=3, pc=3, q=1)):   # kleine Spinnen auf der Seide
        h, w = [(1.30, 1.15), (.78, 2.3), (.42, 1.0)][i]; q = rad(h, w) * 1.03; p = np.array([np.cos(w) * q, h, np.sin(w) * q]); o = np.array([np.cos(w), 0, np.sin(w)]); u = np.array([-o[2], 0, o[0]]); a += kugel(.024, je(voll=12, pc=9, q=6), 'weiss', '#1e2430', sy=1.2).t(*(p + o * .012 + [0, .018, 0])) + kugel(.014, je(voll=10, pc=7, q=5), 'weiss', '#2a3240').t(*(p + o * .012 - [0, .014, 0])) + kugel(.0085, 6, 'weiss', '#6affe6').stoff('leucht').t(*(p + o * .032 + [0, .022, 0]))
        for k in range(8 if S.art != 'q' else 4): s = 1 if k % 2 else -1; v = (.026, .009, -.009, -.026)[k // 2 if S.art != 'q' else k]; a += rohr(np.array([p + o * .010, p + u * s * .030 + o * .026 + [0, v, 0], p + u * s * .055 + [0, v * 1.9, 0] + o * .001]), .0028, 3, 'weiss', '#1e2430')

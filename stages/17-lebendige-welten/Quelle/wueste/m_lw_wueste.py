"""Neues Leben für die Versunkene Wüste: Kakteen, Drachenbaum, Blütenteppich, Steppenroller, Wüstenschiff, Riesenhand, Windspiel, Teeplatz, Töpferei."""
from lwbau import *
from grund import leihen
WU = leihen('wueste'); LA = leihen('m_lager'); NA = leihen('m_natur')
from wueste import wehenkreis, wehe, wehenring, friesring, block, LAPIS, TUERKIS, KARNEOL, GOLD, GOLD2, SANDF, SANDH, STEINE, CREME_, brocken_
KAKT = ['#124a38', '#2a7a4c', '#66ac54', '#c0dc80']; HOLZ, HOLZD, HOLZH = '#b0703c', '#7a4826', '#d49a5c'; TON = '#d07a48'


def rippen(n, t, voll_n=5): k = int(je(voll=voll_n, pc=2, q=2, pcf=2, qf=2)); n = n if S.art in ('voll', 'pc') else int(je(q=max(5, n * .55), pcf=5, qf=4)); a = np.linspace(0, TAU, n * k + 1)[:-1]; r = 1 - t * (.5 - .5 * np.cos(a * n)) ** .7; return np.stack([np.cos(a) * r, np.sin(a) * r], 1)


def saeule_k(pfad, r, n=13, tief=.20, c=KAKT, seg=7, kuppe=.10):
    """Gerippte Kaktussäule mit runder Kuppe, dunkle Furchen, helle Kämme."""
    A = spline(a3(pfad), je(voll=seg, pc=3, q=2)); L = np.linalg.norm(np.diff(A, axis=0), axis=1).sum(); d = norm(A[-1] - A[-2]); m_ = int(je(voll=6, pc=3, q=2, pcf=1, qf=1)); K = np.stack([A[-1] + d * r * np.sin(t) * 1.0 for t in np.linspace(0, np.pi / 2, m_ + 1)[1:]]); P = np.vstack([A, K]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; ls = s[-1]
    rf = lambda t: r * np.where(np.asarray(t) * ls <= L, 1.0, np.sqrt(np.clip(1 - ((np.asarray(t) * ls - L) / r) ** 2, .0004, 1))) * (1 + .03 * np.sin(np.asarray(t) * 9)) * np.interp(np.asarray(t) * ls, [0, r * 1.2], [.86, 1.0])
    Q = rippen(n, tief); m = rohr(P, rf, 8, 'halm', '#ffffff', quer=Q, runde=True); q_ = P[np.argmin(np.linalg.norm(m.P[:, None, ::2] - P[None, :, ::2], axis=2) + np.abs(m.P[:, None, 1] - P[None, :, 1]), 1)] if len(m.P) * len(P) < 3e6 else None
    if q_ is not None: x = np.linalg.norm(m.P - q_, axis=1) / r; h = np.clip((x - (1 - tief)) / tief, 0, 1); m.C = rampe(c, .12 + .62 * h + .12 * np.clip(m.N[:, 1], 0, 1) + .08 * rauschen(m.P, 3, 5, 2))
    else: m.C = np.tile(lin(c[1]), (len(m.P), 1))
    return m.stoff('laub'), P


def stacheln(P, r, n, k, l, seed=1, c='#fff4d0'):
    """Dornenbüschel auf den Rippen."""
    if not nah() or S.art == 'q': return M()
    g = np.random.default_rng(seed); k = int(k * je(voll=1, pc=.35)); out = M(); T = np.linspace(.04, .97, k); Z = []
    for t in T:
        p = bei(P, t); d = norm(bei(P, min(1, t + .02)) - bei(P, max(0, t - .02))); x = norm(np.cross(d, [.3, .1, .9])); y = np.cross(d, x)
        for j in range(n if S.art == 'voll' else max(4, n // 2)): w = j * TAU / n * (1 if S.art == 'voll' else 2); o = x * np.cos(w) + y * np.sin(w); Z += [(p + o * r * .97, norm(o + d * u + np.cross(d, o) * v)) for u, v in (((.5, .5), (-.4, .6), (.2, -.8)) if S.art == 'voll' else ((.2, .3),))]
    q, o = np.array([z[0] for z in Z]), np.array([z[1] for z in Z]); e = q + o * l * g.uniform(.7, 1.3, (len(q), 1)); s = norm(np.cross(o, [.2, 1, .1])) * l * .07 * je(voll=1, pc=2.2); V = np.stack([q - s, q + s, e], 1).reshape(-1, 3); i = np.arange(len(q))[:, None] * 3; F = np.concatenate([i + [0, 1, 2], i + [0, 2, 1]]); return M(V, np.repeat(o, 3, 0), uvs(V) if 'uvs' in globals() else streif('weiss', V[:, 0] % 1, .5 + 0 * V[:, 0]), np.tile(lin(c), (len(V), 1)), None, F).stoff('gras')


def kbluete(p, d, r, c=('#e02a78', '#ff9ac0'), n=9): return bluete(tuple(p), tuple(d), r, n, c, 'spitz', .45, .5, 2, '#ffe070', .24, seed=int(abs(p[0] * 97 + p[1] * 31) * 10) % 97)


@modell('Saguaro', 'Riesenkaktus', 'Pflanzen', stufen=2, ao=.7, note='Gerippte Arme, Dornenbüschel und Blüten, Kolibri schwirrt um die Krone')
def saguaro(a):
    H = [([(0, -.15, 0), (.02, 1.6, .01), (0, 3.5, 0)], .33, 15), ([(.26, 1.35, .04), (.66, 1.36, .10), (.88, 1.62, .13), (.90, 2.75, .13)], .20, 12), ([(-.26, 1.75, -.02), (-.62, 1.74, -.06), (-.82, 2.0, -.08), (-.84, 2.95, -.08)], .19, 12), ([(-.10, 1.05, .26), (-.20, 1.03, .60), (-.24, 1.24, .76), (-.24, 1.80, .78)], .15, 10)]
    for i, (p, r, n) in enumerate(H[:4 if nah() else 3]):
        m, P = saeule_k(p, r, n); a += m; a += stacheln(P, r, n, 34 if i == 0 else 18, .075, i)
        if nah():
            t = P[-1]
            for k in range(int(je(voll=7, pc=5, q=3)) if i == 0 else int(je(voll=4, pc=3, q=1))): w = k * 2.4 + i; d = norm(a3([np.cos(w) * .8, .8, np.sin(w) * .8])); a += kbluete(t + d * r * .62 - [0, r * je(voll=.40, pc=.42, q=.55), 0], d, .10, [('#ffffff', '#ffe8b0'), ('#e02a78', '#ff9ac0')][(k + i) % 2])
    if nah():
        a += platte(kreis2d(.085, n_(16, 10, 6), .11), .02, 0, 'weiss', '#2a1a18').t(.03, 2.55, .305)
        k = kolibri(); a.teil(k.t(.75, 3.55, .30), (0, 3.4, 0), Motion('starr', spin=1, axis=(0, 1, 0), bob=.16, bob_c=5))
    a += wehenkreis(.35, .55, .10, 3) if nah() else M(); a += steine_([(.55, .06, .35, .16), (-.42, .05, .48, .12), (.22, .05, -.55, .14)], 5)


def kolibri():
    m = kugel(1, n_(14, 9, 6), 'weiss', '#18a878').s_(.030, .032, .060) + kugel(.027, n_(12, 8, 5), 'weiss', '#20c090').t(0, .030, .058) + rohr([(0, .030, .080), (0, .026, .150)], .0035, 4, 'weiss', '#2a2430') + platte(np.array([(-.012, 0), (.012, 0), (.030, -.075), (0, -.055), (-.030, -.075)]), .004, 0, 'weiss', '#1a5ab0').r(80, 0, 0).t(0, .004, -.050); misch_(m, '#e83a50', np.clip((m.P[:, 2] - .050) * 40, 0, 1) * (m.P[:, 1] < .026) * (m.P[:, 2] < .085))
    for s in (-1, 1): m = m + blaetter(np.array([[s * .022, .018, .016]]), norm(np.array([[s * 1.0, .55, -.25]])), np.array([[0, .4, 1.0]]), .105, .034, lin('#c8f4ff')[None], 'oval', 1, 'weiss', 'atlas', .3) + kugel(.005, n_(6, 5, 4), 'weiss', '#101014').t(s * .021, .036, .070)
    return m
def steine_(L, seed): return sum((brocken_(s, seed + i, STEINE[i % 5]).t(x, y, z) for i, (x, y, z, s) in enumerate(L)), M()) if nah() else M()


@modell('Kugelkakteen', 'Kugelkakteen', 'Pflanzen', stufen=2, ao=.3, note='Goldene Dornen, Blütenkränze öffnen und schließen sich')
def kugelkakteen(a):
    a += wehe(.72, .62, .09, 5) if nah() else M(); a += steine_([(.52, .05, .30, .12), (-.50, .05, .28, .10), (.10, .04, .55, .09)], 25)
    for i, (x, z, r, h, c) in enumerate(((0, 0, .34, .62, KAKT), (.46, -.16, .22, .38, ['#1a5a50', '#2f8a78', '#74c0a0', '#d0ecc8']), (-.42, .10, .25, .42, KAKT), (.20, .40, .15, .24, ['#1a5a50', '#2f8a78', '#74c0a0', '#d0ecc8']), (-.20, -.42, .19, .32, KAKT), (-.26, .46, .11, .17, KAKT))[:6 if nah() else 3]):
        k = [17, 13, 14, 11, 12, 9][i]; q = int(je(voll=k * 4, pc=k * 2, q=max(8, k), pcf=8, qf=6)); n = k if S.art in ('voll', 'pc') else q / 2; mod = lambda t, y, n=n: 1 - .16 * (.5 - .5 * np.cos(t * n)) ** .8; m = dreh([(r * .62, 0), (r * .92, h * .18), (r, h * .45), (r * .88, h * .74), (r * .52, h * .94), (r * .16, h * 1.0), (0, h * .97)] if S.art != 'voll' else spline([(r * .62, 0), (r * .92, h * .18), (r, h * .45), (r * .88, h * .74), (r * .52, h * .94), (r * .16, h * 1.0), (0, h * .97)], 3), q / qn(), 'halm', '#ffffff', hart=180, mod=mod)
        w = np.arctan2(m.P[:, 2], m.P[:, 0]); m.C = rampe(c, .10 + .60 * (.5 + .5 * np.cos(w * n)) + .16 * np.clip(m.P[:, 1] / h, 0, 1)); a += m.stoff('laub').t(x, 0, z)
        if S.art in ('voll', 'pc'):
            o = []; T = np.linspace(.12, .95, int(je(voll=11, pc=5))); R_ = lambda t: np.interp(t, [0, .18, .45, .74, .94, 1], [.62, .92, 1, .88, .52, .16]) * r
            for t in T:
                for j in range(k): w = j * TAU / k * 1.0; d = norm(a3([np.cos(w), (t - .42) * 1.7, np.sin(w)])); o.append((a3([np.cos(w) * R_(t), h * t, np.sin(w) * R_(t)]), d))
            Q, D = np.array([z_[0] for z_ in o]), np.array([z_[1] for z_ in o]); g = np.random.default_rng(i); V, F = [], []
            for u in range(int(je(voll=3, pc=1))): e = norm(D + g.normal(0, .35, D.shape)); s = norm(np.cross(e, [.2, 1, .1])) * .0045 * je(voll=1, pc=2); V.append(np.stack([Q - s, Q + s, Q + e * r * .30], 1).reshape(-1, 3))
            V = np.concatenate(V); i_ = np.arange(len(V) // 3)[:, None] * 3; a += M(V, np.repeat(np.tile(D, (int(je(voll=3, pc=1)), 1)), 3, 0), streif('weiss', V[:, 0] % 1, .5 + 0 * V[:, 0]), np.tile(lin('#ffd878'), (len(V), 1)), None, np.concatenate([i_ + [0, 1, 2], i_ + [0, 2, 1]])).stoff('gras').t(x, 0, z)
        if nah() and i != 3:
            b = M(); nb = int(je(voll=7, pc=5, q=3))
            for j in range(nb): w = j * TAU / nb; b = b + kbluete((np.cos(w) * r * .34, h * .95, np.sin(w) * r * .34), (np.cos(w) * .7, 1, np.sin(w) * .7), r * .24, [('#f04a20', '#ffc050'), ('#d81e80', '#ffa8d0'), ('#f0a010', '#fff0a0')][i % 3], 7)
            a.teil(b.t(x, 0, z), (x, h * .95, z), pulst(.10, 2 + i % 3, sy=.6, ph=i * .3))


@modell('Feigenkaktus', 'Feigenkaktus', 'Pflanzen', stufen=2, ao=.5, note='Fleischige Scheiben mit reifen Feigen, wippt im Wind')
def feigenkaktus(a):
    g = np.random.default_rng(8); a += wehenkreis(.4, .5, .09, 8) if nah() else M(); T = M(); D_ = M()
    def ohr(p, r, n, u, dick=.055, c=KAKT):
        """Scheibe mit Fuß p, wächst in Richtung u, Fläche zeigt nach n."""
        u = norm(a3(u)); n = norm(a3(n) - u * (a3(n) @ u)); s = np.cross(u, n); m = kugel(1, n_(30, 14, 8), 'halm', '#ffffff'); y = m.P[:, 1]; m.P = m.P * np.stack([r * .78 * (1 + .16 * y), 0 * y + r * 1.05, 0 * y + dick * (1 - .25 * y)], 1) + [0, r, 0]; m.C = rampe(c, .30 + .30 * np.clip(m.P[:, 1] / (2 * r), 0, 1) + .14 * rauschen(m.P, 6, 3, 2) + .10 * np.clip(m.N[:, 1], 0, 1)); R = np.stack([s, u, n], 1); q = m.mat(R).t(*p)
        if S.art in ('voll', 'pc'):
            z = int(je(voll=20, pc=9)); P = fib2(z) * [r * .66, r * .90]; V = []
            for f in (-1, 1): Q = np.stack([P[:, 0], P[:, 1] + r, f * dick * .92 * np.sqrt(np.clip(1 - (P[:, 0] / r / .8) ** 2 - (P[:, 1] / r / 1.05) ** 2, .05, 1))], 1); V.append(np.stack([Q - [.004, 0, 0], Q + [.004, 0, 0], Q + np.c_[g.normal(0, .012, (z, 2)), np.full(z, f * .042)]], 1).reshape(-1, 3))
            V = np.concatenate(V) @ R.T + p; i = np.arange(len(V) // 3)[:, None] * 3; q = q + M(V, np.tile(n, (len(V), 1)), streif('weiss', V[:, 0] % 1, .5 + 0 * V[:, 0]), np.tile(lin('#fff0c0'), (len(V), 1)), None, np.concatenate([i + [0, 1, 2], i + [0, 2, 1]])).stoff('laub')
        return q.stoff('laub'), lambda w: a3(p) + R @ a3([np.sin(w) * r * .80, r + np.cos(w) * r * 1.02, 0]), lambda w: R @ norm(a3([np.sin(w), np.cos(w), 0])), n
    stufen_ = [[((0, 0, 0), .34, (.2, 0, 1), (.05, 1, 0)), ((.34, .02, -.10), .28, (-.4, 0, 1), (.5, 1, -.1)), ((-.36, .02, .06), .30, (.5, 0, 1), (-.5, 1, .05))]]; E = []
    for k, (p, r, n, u) in enumerate(stufen_[0][:3]): m, ort, ri, nn = ohr(p, r, n, u); T = T + m; E.append((ort, ri, r, nn, 0))
    a += T; ebene = E
    for st in range(int(je(voll=3, pc=3, q=2, pcf=1, qf=1))):
        neu = []
        for i, (ort, ri, r, nn, _) in enumerate(ebene):
            for w in ((-.62, .55) if st < 2 else (-.1,)):
                w = w + g.uniform(-.15, .15); p = ort(w) - ri(w) * .03; n2 = norm(nn + g.normal(0, .55, 3) * [1, .2, 1]); rr = r * g.uniform(.66, .84); m, o2, r2, n3 = ohr(p, rr, n2, ri(w) + [0, .5, 0], .055 * rr / .3); neu.append((o2, r2, rr, n3, 0)); a.teil(m, tuple(p), pendelt(2.2, 2 + (i + st) % 3, (nn[2], 0, -nn[0]), ph=i * .21 + st * .1)) if nah() and st == 0 and False else a.__iadd__(m)
        ebene = neu if len(neu) else ebene
        if len(ebene) > 8: ebene = ebene[::2] if S.art != 'voll' else ebene
    fr = M()
    for i, (ort, ri, r, nn, _) in enumerate(ebene if nah() else ebene[:4]):
        for j, w in enumerate((-.75, -.25, .25, .8)[:int(je(voll=4, pc=3, q=2, pcf=1, qf=1))]):
            p, d = ort(w), ri(w)
            if (i + j) % 4 == 3 and nah(): fr = fr + kbluete(p, d, .075, ('#ffb820', '#fff08a'), 8)
            else: f = dreh([(0, 0), (.026, .012), (.036, .050), (.028, .086), (.022, .088), (0, .078)], n_(10, 6, 5), 'bluete', ['#d8264a', '#ff5a3a', '#b01a5a'][(i + j) % 3], hart=60); fr = fr + f.mat(np.stack([norm(np.cross(d, nn)), d, nn], 1)).t(*p)
    a += fr.stoff('laub'); a += steine_([(.55, .06, .32, .14), (-.62, .05, .30, .12)], 35)
def fib2(n): k = np.arange(n) + .5; r = np.sqrt(k / n); return np.stack([np.cos(k * 2.39996) * r, np.sin(k * 2.39996) * r], 1)


@modell('Drachenbaum', 'Drachenbaum', 'Pflanzen', stufen=2, ao=1.0, note='Schirmkrone aus Blattschöpfen wiegt sich, rote Beeren, Laterne am Ast')
def drachenbaum(a):
    g = np.random.default_rng(21); pf = [(0, -.2, 0), (.06, .7, .03), (-.02, 1.5, .02)]; a += stamm(pf, [.40, .31, .33], 18, 'rinde', '#c8a888', wurzel=.9, wh=.45, seed=7, rille=.10, mat='atlas', moos=None); EN = []; W0 = [(w, .95, 2.45) for w in np.arange(5) * TAU / 5 + .3]
    for i, (w, r, y) in enumerate(W0):
        b, e = a3([0, 1.40, 0]), a3([np.cos(w) * r, y, np.sin(w) * r]); a += rohr(spline([b, b * .5 + e * .5 + [0, -.12, 0], e], 4), lambda t: .19 - .08 * t, n_(10, 7, 5), 'rinde', '#c8a888')
        for j, dw in enumerate((-.42, .42) if nah() else (0,)): e2 = e + a3([np.cos(w + dw) * .62, .72 - .10 * j, np.sin(w + dw) * .62]); a += rohr(spline([e - [0, .05, 0], e * .5 + e2 * .5 + [0, -.05, 0], e2], 3), lambda t: .115 - .045 * t, n_(8, 6, 4), 'rinde', '#d0b090'); EN.append(e2)
    e = a3([.02, 3.30, 0]); a += rohr([(0, 1.4, 0), (.02, 2.4, .02), e], lambda t: .18 - .09 * t, n_(9, 6, 4), 'rinde', '#c8a888'); EN += [e] + ([e + [.34, .05, .20], e + [-.30, .08, -.22]] if nah() else [])
    F = ['#14483c', '#2c8060', '#74b468', '#e0ec9c']; n = int(je(voll=62, pc=26, q=10, pcf=9, qf=6)); L = [M(), M(), M()]
    for i, p in enumerate(EN):
        d = fib(n * 2, i)[:n]; d = norm(d + [0, .22, 0]); h = g.uniform(.50, .68, n) * (1 if nah() else 1.25); P = np.tile(p, (n, 1)) + d * .05; m = blaetter(P, d, norm(np.stack([-d[:, 0] * d[:, 1], 1.0 - d[:, 1] ** 2 + .05, -d[:, 2] * d[:, 1]], 1)), h, .062 * (62 / n) ** .62, rampe(F, .25 + .45 * np.clip(d[:, 1], 0, 1) + g.uniform(-.1, .15, n)), 'lanze', je(voll=2, pc=1, q=0, pcf=0, qf=0), 'blatt', 'laub', .55, falz=.2, haeng=.35)
        if S.art in ('voll', 'pc') and i % 2: m = m + sum((kugel(.024, n_(8, 5, 4), 'bluete', ['#f0502a', '#ffa03a'][k % 2]).stoff('laub').t(*(p + a3([np.cos(k * 2.4) * .14, -.06 - .022 * (k % 5), np.sin(k * 2.4) * .14]))) for k in range(int(je(voll=14, pc=5)))), M())
        L[i % 3] = L[i % 3] + m
    for i, m in enumerate(L): a.wiege(m, (0, 2.0, 0), 1.3, 2 + i, (np.cos(i * 2.1), 0, np.sin(i * 2.1)), ph=i * .3) if len(m.F) else None
    if nah(): q = a3([np.cos(.3) * .80, 2.22, np.sin(.3) * .80]); a += rohr([q, q - [0, .28, 0]], .008, 4, 'seil', '#e6c07a'); a.teil(LA.haengelampe(.34).t(*(q - [0, .28, 0])), tuple(q - [0, .0, 0]), pendelt(6, 3, (0, 0, 1))); a += wehenkreis(.55, .7, .13, 9)
    a += steine_([(.70, .08, .40, .20), (-.62, .07, .52, .17), (-.50, .06, -.62, .15)], 45)


@modell('Bluetenteppich', 'Wüstenblüten', 'Pflanzen', stufen=2, ao=.12, note='Nach dem Regen: Mohn, Astern und Gräser nicken, Schmetterling tanzt')
def bluetenteppich(a):
    g = np.random.default_rng(31); n = int(je(voll=40, pc=26, q=11, pcf=8, qf=6)); w = np.arange(n) * 2.39996; r = .78 * np.sqrt((np.arange(n) + .4) / n); F = [('#f0601c', '#ffc060'), ('#c030a0', '#ffa0e0'), ('#f0b810', '#fff4a0'), ('#5a50e0', '#c8c0ff')]
    for i in range(n):
        x, z = np.cos(w[i]) * r[i], np.sin(w[i]) * r[i]; h = g.uniform(.14, .34); d = a3([g.normal(0, .25), 1, g.normal(0, .25)]); K = a3([x + d[0] * h * .4, h, z + d[2] * h * .4]); m = (stiel([(x, -.02, z), ((x + K[0]) / 2, h * .5, (z + K[2]) / 2), K], .006, .004, ('#3c7a3c', '#9ac860'), 5, 3) if nah() else M()) + bluete(K, d, .070 * (1 if nah() else 1.9) * g.uniform(.8, 1.25) * je(voll=1, pc=1, q=1.35, pcf=1, qf=1), 7 if i % 2 else 5, F[(i * 3 + i // 5) % 4], 'oval', .18, .66, 2 if S.art == 'voll' else 1, '#ffe88a', .26, seed=i)
        a.wiege(m, (x, 0, z), 5, 2 + i % 3, (d[2] + .2, 0, 1), ph=i * .13 % 1)
    k = int(je(voll=60, pc=30, q=12, pcf=6, qf=4)); w = np.arange(k) * 2.4 + 1; r = .85 * np.sqrt((np.arange(k) + .5) / k); a.wiege(halme(np.stack([np.cos(w) * r, 0 * w, np.sin(w) * r], 1), np.stack([np.cos(w * 3), 0 * w, np.sin(w * 3)], 1), g.uniform(.12, .26, k), .016 * (60 / k) ** .5, ['#5c7a3c', '#a4b458', '#e4d88a'], .5, seed=4), (0, 0, 0), 1.6, 3)
    if nah():
        for s in (-1, 1): f = blaetter(np.array([[0, 0, .01], [0, 0, -.01]]), norm(np.array([[s, .1, .5], [s, .1, -.5]])), np.array([[0, 1.0, 0]] * 2), np.array([.075, .055]), .055, np.array([lin('#ffa020'), lin('#ffd060')]), 'oval', 1, 'bluete', 'gras', .2); a.teil(f.t(.25, .52, .12), (.25, .52, .12), Motion('starr', osc=48, osc_c=20, axis=(0, 0, s), bob=.08, bob_c=3))
    a += steine_([(.62, .03, .35, .08), (-.55, .03, -.42, .09)], 55)


@modell('Steppenroller', 'Steppenroller', 'Pflanzen', stufen=2, ao=.35, note='Rollt im Spiel vom Wind getrieben über den Sand')
def steppenroller(a):
    g = np.random.default_rng(41); R = .42; n = int(je(voll=84, pc=44, q=24, pcf=12, qf=9)); m = M()
    for i in range(n):
        x = norm(g.normal(0, 1, 3)); y = norm(np.cross(x, g.normal(0, 1, 3))); w0 = g.uniform(0, TAU); l = g.uniform(1.6, 3.6); rr = R * g.uniform(.66, 1.05); t = np.linspace(0, 1, int(je(voll=12, pc=7, q=5, pcf=4, qf=4))); P = (x * np.cos(w0 + l * t)[:, None] + y * np.sin(w0 + l * t)[:, None]) * (rr * (1 + .10 * np.sin(t * 7 + i)))[:, None]; m = m + rohr(P, lambda s: .011 * (1.1 - .7 * s) * je(voll=1, pc=1.2, q=1.3, pcf=2.2, qf=2.6), n_(4, 3, 3), 'halm', ['#a87a40', '#d0a860', '#e8cc88', '#8a6234'][i % 4], zu=False)
        if S.art == 'voll' or S.art == 'pc' and i % 2: e = P[-2]; o = norm(e); m = m + sum((rohr([e, e + norm(o + g.normal(0, .7, 3)) * .09], .005, 3, 'halm', '#e8cc88', zu=False) for _ in range(2)), M())
    a += m.t(0, R, 0)


@modell('Wuestenschiff', 'Gestrandetes Wüstenschiff', 'Bauten', stufen=2, ao=.9, note='Zerrissenes Segel weht, Laterne schwingt, Möwe putzt sich auf dem Mast')
def wuestenschiff(a):
    g = np.random.default_rng(51); L, Bm, T = 6.4, 1.15, 1.45; hoch = lambda u: 1.05 + 1.25 * np.abs(2 * u - 1) ** 2.6 + (.35 * (u < .5)); br = lambda u: Bm * np.clip(np.sin(np.pi * np.clip(.04 + .92 * u, 0, 1)), 0, 1) ** .62
    def spant(u, v, s): h = hoch(u); w = v * np.pi / 2; return np.stack([(u - .5) * L * (1 + .05 * np.sin(w)), -.35 + (h + .35) * (1 - np.cos(w)) ** .85, s * br(u) * np.sin(w) ** .75], -1)
    k = int(je(voll=9, pc=8, q=5, pcf=3, qf=2)); C = [HOLZ, HOLZD, '#c48450', '#94582e']; X = M(); loch_ = [(6, .55, .72), (5, .60, .70), (4, .22, .30)]
    for s in (-1, 1):
        for j in range(k):
            v0, v1 = j / k + .004, (j + 1) / k + (.012 if j < k - 1 else 0); teile = [(0.0, 1.0)]
            if s == 1 and S.art in ('voll', 'pc'):
                for jl, a_, b_ in loch_:
                    if j == jl: teile = [(0.0, a_), (b_, 1.0)]
            for u0, u1 in teile: X = X + flaeche(lambda u, v, u0=u0, u1=u1: spant(u0 + (u1 - u0) * u, v0 + (v1 - v0) * v, s) + np.stack([0 * u, 0 * u, s * (.030 * (1 - v))], -1), max(3, int(je(voll=40, pc=14, q=7, pcf=4, qf=3) * (u1 - u0))) / qn(), n_(3, 1, 1), 'eiche', C[(j * 3 + (s > 0)) % 4], dick=.05 if S.art == 'voll' else .035, minu=3, minv=1)
    if nah():
        for u in np.linspace(.10, .90, int(je(voll=11, pc=8, q=5))):
            for s in (-1, 1): X = X + rohr(spant(np.full(7, u), np.linspace(.25, 1.04, 7), s) * [1, 1, .95], .045, n_(6, 5, 4), 'eiche', HOLZD)
    for s in (-1, 1): X = X + rohr(spant(np.linspace(0, 1, int(je(voll=30, pc=14, q=8, pcf=5, qf=4))), np.ones(int(je(voll=30, pc=14, q=8, pcf=5, qf=4))), s) + [0, .03, 0], .060, n_(8, 6, 4), 'eiche', '#d49a5c')
    # Steven mit geschnitztem Kopf (Widder), Deck, Mast, Ruder
    X = X + rohr(spline([(3.05, .2, 0), (3.42, 1.4, 0), (3.40, 2.45, 0), (3.62, 2.95, 0), (3.98, 2.98, 0)], 5), lambda t: .13 - .02 * t, n_(12, 8, 5), 'eiche', HOLZD) + rohr(spline([(-3.05, .2, 0), (-3.45, 1.5, 0), (-3.30, 2.7, 0), (-2.90, 3.0, 0)], 4), lambda t: .12 - .05 * t, n_(10, 7, 5), 'eiche', HOLZD) + kugel(.20, n_(18, 11, 7), 'eiche', '#c48450').s_(1.35, .95, .8).t(4.05, 2.96, 0)
    for s in (-1, 1): X = X + rohr(spirale(.16, .05, 1.3, int(je(voll=26, pc=14, q=9, pcf=6, qf=6))), lambda t: .050 * (1 - .6 * t), n_(7, 5, 4), 'metall', GOLD, 1.0).t(3.98, 3.06, s * .17) + kugel(.030, n_(9, 6, 5), 'weiss', '#fff2d0').t(4.20, 3.02, s * .10)
    X = X + sum((latte((x, .88, -br(x / L + .5) * .82), (x, .88, br(x / L + .5) * .82), .30 * 12 / nd_, .05, C[i % 4], (0, 1, 0)) for nd_ in [int(je(voll=14, pc=11, q=7, pcf=3, qf=2))] for i, x in enumerate(np.linspace(-2.1, 1.9, nd_)) if not (nah() and i in (nd_ // 2, nd_ // 2 + 1))), M())
    X = X + rohr([(-.35, .2, 0), (-.42, 2.6, .06), (-.55, 4.6, .16)], lambda t: .105 - .035 * t, n_(12, 8, 5), 'eiche', HOLZ) + rohr([(-.50, 3.75, -1.55), (-.50, 4.0, .13), (-.44, 4.15, 1.45)], lambda t: .050, n_(8, 6, 4), 'eiche', '#c48450') + kugel(.10, n_(12, 8, 5), 'metall', GOLD, 1.0).t(-.56, 4.66, .16)
    kipp = lambda m: m.r(11, 0, -7).t(0, -.15, 0); a += kipp(X)
    # zerrissenes Segel in Bahnen
    for i in range(int(je(voll=5, pc=5, q=4, pcf=2, qf=2))):
        N_ = int(je(voll=5, pc=5, q=4, pcf=2, qf=2)); z0, z1 = -1.45 + 2.8 * i / N_, -1.45 + 2.8 * (i + .97) / N_; l = [2.3, 1.75, 2.55, 1.35, 2.05][i]; fr = g.uniform(0, 9)
        q = flaeche(lambda u, v, z0=z0, z1=z1, l=l, fr=fr: np.stack([-.48 + .42 * np.sin(np.pi * v * .8) + .04 * np.sin(v * 9 + fr), 3.80 + .12 * ((z0 + z1) / 2 + 1.5) / 1.4 - v * (l + .22 * np.sin(u * 11 + fr) * v ** 4), z0 + (z1 - z0) * u * (1 - .25 * v * (i % 2)) + .05 * np.sin(v * 5 + fr)], -1), n_(8, 5, 3), n_(22, 10, 5), 'samt', ['#f6e8c8', '#d6482e'][i % 2], dick=.02); a.teil(kipp(q), tuple(kipp(kugel(.001, 4).t(-.48, 3.9, (z0 + z1) / 2)).P[0]), pendelt(5.5, 3 + i % 2, (.15, 0, 1), ph=i * .19)) if nah() else a.__iadd__(kipp(q))
    if nah():
        p = tuple(kipp(kugel(.001, 4).t(3.35, 2.30, .16)).P[0]); a.teil(LA.haengelampe(.36).t(*p), p, pendelt(8, 3, (0, 0, 1))); p = tuple(kipp(kugel(.001, 4).t(-.56, 4.76, .16)).P[0]); a.teil(vogel_('#f4f4f4', '#ffffff').s_(1.8).r(0, 60, 0).t(*p), p, pendelt(9, 5, (1, 0, 0)))
        a += LA.krug(.62, 0, KARNEOL).r(0, 0, 72).t(-1.9, .30, 1.55) + LA.krug(.5, 1, TUERKIS).r(0, 0, 8).t(-1.35, .02, 1.75) + LA.kiste(.62, .42, .46, 7).r(0, 24, 6).t(1.75, .10, 1.65); a += rohr(spline([tuple(kipp(kugel(.001, 4).t(-.52, 4.35, .14)).P[0]), (1.6, 2.2, .45), tuple(kipp(kugel(.001, 4).t(3.36, 2.2, 0)).P[0])], 6), .016, 5, 'seil', '#e6c07a')
        for s in (-1, 1): a += kipp(speiche_(.42).t(-2.3, 1.95, s * .02)) if False else M()
    a += wehenring(3.0, 1.05, 1.0, .62, 11) if nah() else wehe(3.6, 1.8, .5, 11); a += wehe(1.5, .8, .5, 12).t(-2.6, 0, .9) + wehe(1.2, .7, .42, 13).t(2.2, 0, -1.0)


@modell('Riesenhand', 'Versunkene Riesenhand', 'Bauten', stufen=2, ao=.8, note='Steinerne Hand trägt einen schwebenden Sonnenstein, Runenring kreist, Sand rieselt')
def riesenhand(a):
    f_ = lambda L, r0, r1: [('k', L[i], L[i + 1], r0 + (r1 - r0) * i / (len(L) - 1), r0 + (r1 - r0) * (i + 1) / (len(L) - 1)) for i in range(len(L) - 1)]
    L = [('k', (0, -.4, -.10), (0, .75, -.05), .42, .46), ('e', (0, 1.15, -.05), (.66, .62, .34)), ('e', (0, 1.0, .10), (.48, .45, .22))]
    for x, dx, h, z in ((-.50, -.22, 1.10, .30), (-.17, -.07, 1.32, .22), (.17, .07, 1.28, .22), (.50, .20, 1.08, .30)): L += f_([(x, 1.55, -.02), (x + dx * .7, 1.55 + h * .42, -.08), (x + dx * 1.2, 1.55 + h * .74, .14), (x + dx * 1.25, 1.55 + h * .92, .14 + z * 1.2)], .185, .125)
    L += f_([(.48, .82, .10), (.92, 1.12, .34), (1.02, 1.48, .58), (.92, 1.74, .74)], .20, .135)
    m = form(L, .10, .055, 'stein', '#ecc48a', 16000, .20, .11, .05, .035); n = rauschen(m.P, 1.7, 5, 3); m = faerbe(m, lambda P, N: (.80 + .16 * np.clip(N[:, 1], -.4, 1) + .13 * n) * (1 - .35 * np.clip(-n - .55, 0, 1))); misch_(m, SANDF, np.clip((m.N[:, 1] - .62) * 3, 0, .8)); a += m
    if nah():   # Goldreif, Fingerringe, Risse als Steinfugen
        a += friesring(.50, .52, .24, 'gold', 40) + dreh([(.49, .39), (.53, .40), (.53, .425), (.49, .43)], n_(36, 20, 11), 'metall', GOLD, 1.0, laengs=False) + dreh([(.49, .65), (.53, .66), (.53, .685), (.49, .69)], n_(36, 20, 11), 'metall', GOLD, 1.0, laengs=False)
        a += ring(.182, 0, .030, GOLD, g=1.0).r(8, 0, 6).t(-.25, 1.82, -.06) + ring(.180, 0, .030, GOLD, g=1.0).r(8, 0, -8).t(.23, 1.80, -.06) + WU.edelstein(.07, KARNEOL).t(-.25, 1.83, .14)
    q = NA.spitzkristall(.20, .62, 5); q = q + q.kopie().r(180, 0, 0); a.teil(q.t(0, 2.35, .62), (0, 2.35, .62), Motion('starr', spin=2, axis=(0, 1, 0), bob=.10, bob_c=2)) if nah() else a.__iadd__(q.t(0, 2.35, .62))
    if nah():
        r = ring(.52, 0, .014, GOLD, g=1.0) + sum((dreh([(0, .05), (.030, 0), (0, -.05)], 4 / qn() if S.art == 'q' else 4, 'weiss', '#ffd070', hart=5).stoff('sonne').t(np.cos(w) * .52, 0, np.sin(w) * .52) for w in np.arange(8) * TAU / 8), M()); a.teil(r.r(16, 0, 10).t(0, 2.35, .62), (0, 2.35, .62), dreht(-1, (.15, 1, -.25))); funken(a, [(.2, 2.6, .8), (-.3, 2.2, .7), (.1, 2.9, .5), (-.1, 2.4, .3)], .018, '#ffe08a', 'sonne', .7, 2)
        for i, x in enumerate((-.42, .06, .36)): a.teil(rohr([(x, 1.35, .30), (x, .9, .38)], .012, 4, 'sand', SANDH, zu=False), (x, 1.1, .34), pulst(.25, 6 + i, sy=.2, ph=i * .3))
    a += wehenkreis(.62, .95, .30, 15) if nah() else wehe(1.3, 1.2, .25, 15); a += steine_([(1.05, .10, .72, .26), (-1.00, .08, .66, .20), (-.80, .07, -.75, .22), (.30, .06, 1.15, .14)], 65)


@modell('Windspiel', 'Windspiel der Karawane', 'Kleinode', stufen=2, ao=.4, note='Klangröhren, Federn und Scherben klimpern im Wind, Windrad dreht sich')
def windspiel(a):
    for s in (-1, 1): a += LA.pfosten((s * .92, -.05, 0), 2.35, .065, HOLZ); a += wehenkreis(.14, .22, .08, 20 + s).t(s * .92, 0, 0) if nah() else M()
    a += rohr(spline([(-1.22, 2.16, 0), (-.5, 2.30, 0), (.5, 2.30, 0), (1.22, 2.16, 0)], 4), .055, n_(10, 7, 5), 'eiche', HOLZH); n = int(je(voll=11, pc=9, q=6, pcf=4, qf=3)); C = [GOLD, TUERKIS, LAPIS, KARNEOL]
    for i in range(n):
        x = -.72 + 1.44 * i / (n - 1); y = 2.26 - .02 * abs(x); l = .34 + .30 * np.cos(x * 1.6) * (1 if i % 2 else .8); m = rohr([(x, y, 0), (x, y - .16, 0)], .006, 4 if S.art != 'q' else 3 / S.q, 'seil', '#e6c07a', zu=False)
        if i % 3 == 0: m = m + rohr([(x, y - .16, 0), (x, y - .16 - l, 0)], .026, n_(10, 7, 5), 'metall', GOLD, 1.0) + dreh([(0, 0), (.034, -.03), (0, -.07)][::-1], n_(8, 6, 4), 'email', C[(i + 1) % 4], .4).t(x, y - .17 - l, 0)
        elif i % 3 == 1: m = m + sum((kugel([.034, .026, .040][k], n_(10, 7, 5), 'email', C[(i + k) % 4], .4).t(x, y - .20 - .10 * k, 0) for k in range(3)), M()) + blaetter(np.array([[x, y - .44, 0]] * 3), norm(np.array([[-.25, -1, .05], [0, -1, .08], [.25, -1, .03]])), np.array([[0, 0, 1.0]] * 3), .26, .066, np.array([lin(C[i % 4]), lin('#fff2d8'), lin(C[(i + 2) % 4])]), 'oval', 1, 'blatt', 'gras', .3)
        else: m = m + kristall(.050, .20, 5, 'sonne', ['#ffb040', '#ffd070'][i % 2]).t(x, y - .28, 0) + ring(.03, y - .17, .007, GOLD, g=1.0, n=(15, 9, 6)).t(x, 0, 0) + rohr([(x, y - .38, 0), (x, y - .52, 0)], .005, 3 / qn() if S.art == 'q' else 3, 'seil', '#e6c07a', zu=False) + platte(stern2d(4, .02, .055), .010, 0, 'metall', GOLD, 1.0).t(x, y - .56, -.005)
        a.teil(m, (x, y, 0), pendelt(8 + 3 * (i % 3), 3 + i % 3, (.7, 0, 1), ph=i * .17 % 1)) if nah() else a.__iadd__(m)
    if nah():
        r = sum((platte(np.array([(0, 0), (.10, .05), (.13, .30), (.02, .34)]), .012, 0, 'samt', C[i % 4]).r(18, 0, 0).r(0, 0, i * 60) for i in range(6)), M()) + kugel(.045, n_(12, 8, 5), 'metall', GOLD, 1.0); a.teil(r.t(-.92, 2.52, .12), (-.92, 2.52, .12), dreht(5, (0, 0, 1))); a += rohr([(-.92, 2.36, 0), (-.92, 2.52, .02), (-.92, 2.52, .10)], .014, 5, 'metall', GOLD, 1.0)
        a.teil(flaeche(lambda u, v: np.stack([.96 + .62 * u, 2.40 - .30 * v * (1 - u) - .15 * u, .05 * np.sin(u * 8)], -1), n_(16, 8, 4), n_(5, 3, 2), 'samt', KARNEOL, dick=.010), (.92, 2.3, 0), pendelt(14, 4, (0, 1, 0)))


@modell('Teeplatz', 'Teeplatz unter dem Sonnensegel', 'Möbel', stufen=2, ao=.5, note='Tee dampft, Sonnensegel atmet, Lampe pendelt, Datteln und Kissen')
def teeplatz(a):
    a += LA.teppich_(2.7, 2.1, 5) if nah() else quader(2.7, .03, 2.1, 'samt', 0, 0, '#8e1a30', bs=1); E = [(-1.45, 1.15, 1.95), (1.45, 1.15, 1.95), (-1.45, -1.15, 2.45), (1.45, -1.15, 2.45)]
    for x, z, h in E: a += LA.pfosten((x, -.05, z), h, .050, HOLZ)
    def segel(u, v): x = (u - .5) * 3.1; h = 1.98 * v + 2.46 * (1 - v); return np.stack([x, h - .34 * np.sin(np.pi * u) * np.sin(np.pi * v) ** .8 + .10 * np.cos(np.pi * u) ** 2 * np.sin(np.pi * v) * 0, -1.22 + 2.44 * v], -1)
    F = [CREME_, '#d6482e', CREME_, '#2cbcab', CREME_, '#d6482e', CREME_]; k = 7 if nah() else 3
    s_ = sum((flaeche(lambda u, v, i=i: segel((i + u) / k, v), n_(7, 3, 2), n_(22, 10, 5), 'samt', F[i % 7], dick=.014) for i in range(k)), M()); a.teil(s_, (0, 2.2, 0), pulst(.012, 2, sy=5.0)) if nah() else a.__iadd__(s_)
    if nah(): a += sum((dreh([(0, 0), (.03, .02), (.02, .10), (0, .12)], n_(8, 6, 4), 'samt', ['#d6482e', GOLD][i % 2]).t(-1.45 + 2.9 * i / 9, 1.80 + .04 * abs(i - 4.5) * .3, 1.24) for i in range(10)), M())
    # Tischchen: Messingtablett auf geschnitztem Fuß
    a += dreh([(0, .40), (.44, .40), (.47, .43), (.485, .43), (.47, .385), (0, .375)][::-1], n_(48, 26, 13), 'metall', GOLD, 1.0, hart=40) + friesring(.40, .405, .001, 'gold', 40, .22, w0=0) if False else dreh([(0, .375), (.47, .385), (.488, .432), (.47, .432), (.44, .402), (0, .402)], n_(48, 26, 13), 'metall', GOLD, 1.0, hart=40)
    for i in range(6 if nah() else 3): w = i * TAU / 6; a += latte((np.cos(w) * .16, .38, np.sin(w) * .16), (np.cos(w) * .30, .02, np.sin(w) * .30), .16, .03, HOLZD, (np.cos(w), .3, np.sin(w)))
    for i, (x, z, c, w) in enumerate(((0, .82, '#d6482e', 0), (.86, .12, '#2c56c0', 90), (-.86, .10, '#2cbcab', 90), (0, -.80, '#e8a030', 0))): a += LA.polster(.62, .55, .20, c, i).r(-90, 0, 0).r(0, w, 0).t(x, .10, z) if nah() else quader(.6, .16, .52, 'samt', 0, 0, c, bs=1).t(x, .1, z)
    if nah():
        t = dreh(spline([(.05, 0), (.10, .015), (.13, .07), (.10, .14), (.05, .175), (.055, .19), (.02, .215), (0, .218)], 3), n_(26, 15, 8), 'metall', GOLD, 1.0) + kugel(.018, n_(9, 6, 5), 'email', KARNEOL, .4).t(0, .23, 0) + rohr(spline([(.11, .06, 0), (.19, .10, 0), (.21, .18, 0), (.26, .21, 0)], 4), lambda q: .020 - .010 * q, n_(8, 6, 4), 'metall', GOLD, 1.0) + rohr(spline([(-.10, .13, 0), (-.20, .17, 0), (-.20, .06, 0), (-.12, .04, 0)], 4), .010, n_(7, 5, 4), 'metall', GOLD, 1.0)
        a += t.r(0, 40, 0).t(-.10, .402, -.05); C = ['#2cbcab', '#d6482e', '#2c56c0', '#e8a030']
        for i, (x, z) in enumerate(((.20, .16), (.28, -.10), (-.22, .24), (.02, .30))): a += dreh([(0, .004), (.026, .004), (.036, .05), (.034, .085), (.030, .085), (.030, .055), (0, .055)], n_(16, 9, 6), 'email', C[i], .4).t(x, .402, z) + dreh([(0, .058), (.030, .056)][::-1], n_(12, 8, 6), 'weiss', '#b8601c').t(x, .402, z); a.teil(kugel(.026, n_(8, 6, 5), 'weiss', '#fff8ec').t(x, .50, z), (x, .50, z), dampft(.22, 2 + i % 2, 1.7, ph=i * .27))
        a.teil(kugel(.030, n_(8, 6, 5), 'weiss', '#fff8ec').t(.10, .63, -.20), (.10, .63, -.20), dampft(.30, 3, 1.8)); a += dreh([(0, .0), (.07, .005), (.12, .04), (.115, .042), (.06, .014), (0, .012)], n_(20, 12, 7), 'email', TUERKIS, .4).t(-.28, .402, -.16) + sum((kugel(1, n_(8, 6, 4), 'bluete', ['#8a4418', '#b86428'][i % 2]).s_(.018, .015, .030).r(0, i * 50, 0).t(-.28 + .045 * np.cos(i * 2.4) * (i > 0), .428 + .014 * (i % 3), -.16 + .045 * np.sin(i * 2.4) * (i > 0)) for i in range(int(je(voll=11, pc=8, q=4)))), M())
        a += LA.krug(.52, 1, LAPIS).t(-1.18, .02, -.85) + LA.krug(.38, 2, KARNEOL).t(-.92, .02, -.98); q = (0, 2.02, -.10); a += rohr([(0, 2.24, -.45), (0, 2.02, -.10)], .008, 4, 'seil', '#e6c07a') if False else M(); a.teil(LA.haengelampe(.36).t(0, 1.86, 0), (0, 2.0, 0), pendelt(5, 3, (.4, 0, 1)))


@modell('Toepferei', 'Töpferscheibe', 'Möbel', stufen=2, ao=.45, note='Die Scheibe dreht sich mit frischem Krug, Regal voller Gefäße, Lehmklumpen')
def toepferei(a):
    a += dreh([(0, 0), (.44, 0), (.46, .05), (.44, .10), (0, .10)], n_(36, 20, 11), 'eiche', HOLZD, hart=35).t(0, .10, 0); a += rohr([(0, 0, 0), (0, .74, 0)], .040, n_(10, 7, 5), 'eiche', HOLZ)
    for s in (-1, 1): a += latte((s * .56, 0, -.36), (s * .56, .66, -.36), .09, .09, HOLZ) + latte((s * .56, 0, .30), (s * .56, .66, .30), .09, .09, HOLZ) + latte((s * .56, .62, -.42), (s * .56, .62, .36), .09, .08, HOLZH, (1, 0, 0))
    a += latte((-.60, .66, -.36), (.60, .66, -.36), .24, .05, HOLZH, (0, 1, 0)) + latte((-.60, .30, -.36), (.60, .30, -.36), .10, .05, HOLZ, (0, 0, 1))
    sch = dreh([(0, .72), (.27, .72), (.285, .74), (.27, .765), (0, .765)], n_(36, 20, 11), 'eiche', '#d49a5c', hart=35) + dreh(spline([(.10, .765), (.17, .80), (.215, .92), (.17, 1.06), (.105, 1.13), (.125, 1.19), (.112, 1.19), (.092, 1.13), (.08, 1.05)], je(voll=4, pc=2, q=1)), n_(40, 22, 11), 'stein', TON, hart=80, mod=lambda t, y: 1 + .012 * np.sin(t + y * 60)) + ring(.212, .915, .010, '#f0a878', 'stein') + ring(.178, 1.035, .008, '#f0a878', 'stein')
    sch = sch + kugel(.028, n_(8, 6, 4), 'stein', TON).s_(1, .5, 1).t(.22, .775, .05); a.teil(sch, (0, .76, 0), dreht(9, (0, 1, 0))) if nah() else a.__iadd__(sch)
    # Regal
    for s in (-1, 1): a += latte((s * .95 + .0, -.02, -.95), (s * .95, 1.72, -.95), .09, .32, HOLZ, (0, 0, 1))
    for y in (.42, .92, 1.42): a += latte((-.98, y, -.95), (.98, y, -.95), .34, .04, HOLZH, (0, 1, 0))
    F = [KARNEOL, TUERKIS, LAPIS, TON, '#e8a030']; k = 0
    if nah():
        for y, z_ in ((.44, 4), (.94, 5), (1.44, 4)):
            for i in range(int(je(voll=z_, pc=z_, q=3))): a += LA.krug([.34, .28, .38, .25, .31][k % 5], k % 3, F[k % 5], n=22).t(-.74 + 1.48 * i / (int(je(voll=z_, pc=z_, q=3)) - 1), y, -.95); k += 1
        a += kugel(1, n_(16, 10, 6), 'stein', '#b8683c').s_(.18, .13, .16).t(.82, .10, .20) + kugel(1, n_(14, 9, 6), 'stein', '#c07444').s_(.11, .09, .10).t(.70, .08, .42) + dreh([(0, 0), (.14, .01), (.17, .11), (.16, .115), (.13, .03), (0, .025)], n_(22, 13, 7), 'email', LAPIS, .4).t(-.78, .0, .28) + dreh([(0, .085), (.155, .085)][::-1], n_(18, 11, 7), 'weiss', '#58c8d0').stoff('aqua').t(-.78, 0, .28)
        a += LA.polster(.44, .44, .14, '#d6482e', 4).r(-90, 0, 0).t(0, .07, .92); a += rohr([(-.62, .10, .36), (-.86, .20, .10)], .010, 5, 'eiche', HOLZH)
    else: a += quader(1.7, .28, .24, 'email', 0, 0, KARNEOL, bs=1).t(0, .60, -.95) + quader(1.7, .28, .24, 'email', 0, 0, TUERKIS, bs=1).t(0, 1.10, -.95)
    a += wehenkreis(.9, .6, .06, 33) if nah() else M()

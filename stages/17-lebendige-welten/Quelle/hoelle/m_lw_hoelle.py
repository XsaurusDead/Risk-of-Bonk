"""Neues Leben für den Höllenschlund: Obsidianrosen, Dornenranke, Knochenbaum, Lavakaktus, Seelenorgel, Höllenglocke, Drachenbrunnen, Drachennest, Stundenglas, Glutglöckchen."""
from formen import *
from formen import funken as funken5
from drachen import drachenkopf, klaue, zahn
from lwbau import *
from grund import leihen
NA = leihen('m_natur')
GLUTF = ['#5a0c04', '#c83008', '#ff7a18', '#ffd060']; ROSE = ['#3a1a2a', '#8a1c34', '#e84a3a', '#ffb070']


def lb(P, D, O, l, b, farbe, stoff='weiss', mat='gluehen', form='oval', fein=None, haeng=.2): return blaetter(np.atleast_2d(a3(P)), norm(np.atleast_2d(a3(D))), norm(np.atleast_2d(a3(O))), l, b, farbe, form, fein if fein is not None else je(voll=3, pc=2, q=1, pcf=0, qf=0), stoff, mat, .3, falz=.2, haeng=haeng)


def fblume(p, d, r, n=8, farben=('#e83a10', '#ffc850'), auf=.42, seed=1):
    """Glutblüte: zwei Kränze spitzer Blätter, leuchtende Mitte."""
    p, d = a3(p), norm(a3(d)); x = norm(np.cross(d, [.2, .3, 1])); y = np.cross(d, x); o = M(); C = np.array([lin(farben[0]), lin(farben[1])])
    for k in range(2 if S.art != 'q' else 1): w = (np.arange(n) + .5 * k) * TAU / n + seed; O = x * np.cos(w)[:, None] + y * np.sin(w)[:, None]; e = np.radians(20 + 60 * auf + 22 * k); o = o + blaetter(p + O * r * .12, O * np.cos(e) + d * np.sin(e), d * np.cos(e) - O * np.sin(e), r * (1 - .18 * k), r * .40, np.tile(C[k], (n, 1)), 'spitz', je(voll=3, pc=2, q=1, pcf=0, qf=0), 'weiss', 'gluehen', .3, falz=.22, haeng=.28)
    return o + kugel(r * .17, n_(10, 7, 5), 'weiss', '#fff4b0').stoff('gluehen').t(*(p + d * r * .10))


def rose(r, seed=1, kern=True, farben=ROSE):
    """Rose aus Glas: gewölbte Blätter in Spiralen, Mitte im Ursprung, blüht nach +y. Rückgabe: (äußere, innere Blätter)."""
    g = g_(seed); L = [M(), M()]; n = int(je(voll=26, pc=17, q=9, pcf=6, qf=5)); fu, fv = n_(9, 5, 3), n_(8, 4, 3)
    for i in range(n):
        t = i / (n - 1); w = i * 2.39996; R = r * (1.0 - .84 * t ** .85); auf = np.radians(24 + 62 * t); b = R * .92 * (1 - .15 * t) + r * .10; h = r * (.62 + .34 * t); k = lambda u, v, R=R, auf=auf, b=b, h=h: (np.pi * (u - .5), v)
        def f(u, v, R=R, auf=auf, b=b, h=h, w=w, t=t):
            s = (u - .5) * 2; q = np.sin(np.pi * np.clip(v * .80 + .14, 0, 1)) ** .7; x = s * b * q * (.95 - .10 * s ** 2); out = np.cos(auf) * v * h + .10 * r * (1 - t) * v ** 3 + .06 * r; up = np.sin(auf) * v * h * (1 + .10 * np.cos(s * 3)) - .12 * r * (1 - t) * v ** 4 * 0 - .05 * h * s ** 2 * v; e = x / max(R, .3 * r); rr = out - .35 * b * s ** 2 * q * (.4 + t); return np.stack([np.cos(w) * rr - np.sin(w) * x, up, np.sin(w) * rr + np.cos(w) * x], -1)
        m = flaeche(f, fu, fv, 'obsidian', '#ffffff', dick=r * .030); v = np.clip(np.linalg.norm(m.P, axis=1) / (r * 1.1), 0, 1); m.C = rampe(farben, .10 + .72 * v ** 1.6 + .16 * t); L[int(t > .5)] = L[int(t > .5)] + m.stoff('obsidian')
    return L


@modell('Obsidianrose', 'Obsidianrosen', 'Pflanzen', stufen=2, ao=.35, note='Rosen aus Vulkanglas mit Glutherz, die Kelche atmen, Dornenblätter')
def obsidianrose(a):
    g = g_(3)
    for i, (x, z, h, r, nx, nz) in enumerate(((0, 0, 1.15, .30, .10, .14), (.38, .18, .80, .23, .45, .25), (-.36, .14, .92, .25, -.35, .30), (.10, -.36, .66, .20, .1, -.5), (-.24, -.30, .48, .15, -.4, -.35))[:5 if nah() else 3]):
        K = a3([x + nx * .4, h, z + nz * .4]); d = norm(a3([nx, 1.0, nz])); st = [(x, -.05, z), (x + nx * .05, h * .4, z + nz * .02), (x + nx * .25, h * .8, z + nz * .25), K]; a += rohr(spline(st, 4), lambda t: .030 - .010 * t, n_(9, 6, 4), 'horn', '#7a4a5a'); q = np.stack([norm(np.cross(d, [0, 0, 1.0])), d, np.cross(norm(np.cross(d, [0, 0, 1.0])), d)], 1)
        A, B = rose(r, i); A, B = A.mat(q).t(*K), B.mat(q).t(*K)
        if nah(): a.teil(A, tuple(K), pulst(.045, 3 + i % 2, sy=-.06, ph=i * .2)); a.teil(B, tuple(K), pulst(.075, 3 + i % 2, sy=-.08, ph=i * .2 + .06)); a.teil(kugel(r * .24, n_(14, 9, 6), 'weiss', '#ffd060').stoff('gluehen').t(*(K + d * r * .42)), tuple(K + d * r * .42), pulst(.22, 6, ph=i * .2)); a += dreh([(r * .18, -r * .12), (r * .34, .02), (r * .26, .08)], n_(12, 8, 5), 'horn', '#7a4a5a', laengs=False).mat(q).t(*K)
        else: a += A + B
        if nah():
            for k in range(int(je(voll=9, pc=6, q=3))): t = .15 + .7 * k / 9 * (9 / je(voll=9, pc=6, q=3)); p = bei(spline(st, 4), t); w = k * 2.4 + i; o = a3([np.cos(w), .3, np.sin(w)]); a += zacke(p, p + o * .085, .012, 4 if S.art != 'voll' else 5, k, '#c86a5a')
            for k in range(int(je(voll=5, pc=4, q=2))): t = .25 + .14 * k; p = bei(spline(st, 4), t); w = k * 2.4 + i + .9; a += lb(p, (np.cos(w), .45, np.sin(w)), (-.3 * np.cos(w), 1, -.3 * np.sin(w)), .26, .11, lin('#c04a48')[None], 'schuppe', 'atlas', 'spitz')
    a += NA.kranz(int(je(voll=12, pc=8, q=4, pcf=3, qf=0)), .48, (.10, .07, .08), 5) + (dreh([(0, .045), (.34, .03), (.44, -.02)][::-1], n_(22, 13, 8), 'erde', '#8a7470') if nah() else M()); funken5(a, 0, 1.2, 0, .9, 6, .010, .35, 4); a.licht.append((0, .9, 0))


@modell('Dornenranke', 'Feuerdornranke', 'Pflanzen', stufen=2, ao=.6, note='Bogen aus verschlungenen Dornenranken, Glutblüten öffnen sich, Ranken wippen')
def dornenranke(a):
    g = g_(13); W = 1.25; H = 2.5; B0 = lambda t, ph, R: np.stack([-W * np.cos(np.pi * t) * (1 + .06 * np.sin(5 * t + ph)) + R * np.cos(9 * t + ph) * .6, H * np.sin(np.pi * t) ** .72 + R * np.sin(9 * t + ph) * .6 - .08, R * np.sin(9 * t + ph + 1.2)], 1); A = []
    for i in range(4 if nah() else 3): P = B0(np.linspace(0, 1, int(je(voll=48, pc=26, q=17, pcf=11, qf=9))), i * 1.6, [.15, .19, .12, .22][i]); A.append(P); a += rohr(P, lambda t, i=i: [.085, .066, .052, .040][i] * (1 + .15 * np.sin(t * 40 + i)) * (1.15 - .5 * np.sin(np.pi * t)), n_(11, 7, 5), 'eiche', ['#8a5a50', '#6e4448', '#a06a56', '#7c4c44'][i])
    if nah():
        a += sum((glutader(P[2:-2] + [0, 0, .062], .020, (0, .2, 1), .012, seed=j) for j, P in enumerate(A[:2])), M()) if S.art != 'q' else M()
        n = int(je(voll=80, pc=40, q=15))
        for k in range(n): P = A[k % 4]; t = .04 + .92 * ((k * .618) % 1); p = bei(P, t); d = norm(bei(P, min(1, t + .02)) - bei(P, max(0, t - .02))); w = k * 2.4; x = norm(np.cross(d, [.2, .1, 1])); y = np.cross(d, x); o = x * np.cos(w) + y * np.sin(w); r = [.085, .066, .052, .040][k % 4]; a += zacke(p + o * r * .5, p + o * (r + .085) + d * .035, .017, 4 if S.art != 'voll' else 5, k, '#d8806a')
        n = int(je(voll=70, pc=34, q=13)); T = (np.arange(n) * .618 + .3) % 1; Pp = np.array([bei(A[k % 4], .03 + .94 * T[k]) for k in range(n)]); D = norm(g.normal(0, 1, (n, 3)) * [1, .7, 1.3]); a.wiege(blaetter(Pp + D * .05, D, norm(g.normal(0, .3, (n, 3)) + [0, 1, .2]), g.uniform(.16, .27, n), .095 * (70 / n) ** .3, rampe(['#5a1a28', '#a82c30', '#e8603a'], g.uniform(0, 1, n)), 'spitz', je(voll=2, pc=1, q=0), 'schuppe', 'atlas', .4, falz=.2, haeng=.25), (0, 1.2, 0), 1.0, 3)
        for i, t in enumerate((.10, .22, .36, .5, .63, .77, .90)[:int(je(voll=7, pc=7, q=4))]):
            p = bei(A[i % 4], t) + a3([0, .02, .10 if i % 3 else -.10]); d = norm(a3([np.cos(np.pi * (1 - t)) * .6, .5, 1.0 if i % 3 else -1.0])); b = fblume(p, d, .17, 8, seed=i); a.teil(b, tuple(p), pulst(.12, 2 + i % 3, sy=0, ph=i * .19)); a.licht.append(tuple(p)) if i in (1, 5) else None
        for i, (t, l) in enumerate(((.38, .75), (.5, .55), (.62, .85), (.28, .45), (.74, .5))[:int(je(voll=5, pc=5, q=3))]):
            p = bei(A[i % 4], t); P = spline([p, p - [.03, l * .4, -.05], p - [-.04, l, .04]], 5); m = rohr(P, lambda t: .022 * (1 - t) + .006, n_(7, 5, 4), 'eiche', '#a06a56') + kristall(.032, .13, 5, 'gluehen', ['#ffb040', '#ff6a20'][i % 2]).r(180, 0, 0).t(*(P[-1] - [0, .01, 0])); a.teil(m, tuple(p), pendelt(7, 3 + i % 2, (.4, 0, 1), ph=i * .21))
    for s in (-1, 1): a += NA.kranz(int(je(voll=7, pc=5, q=3, pcf=2, qf=0)), .26, (.12, .09, .10), 15 + s).t(s * W, 0, 0)
    funken5(a, 0, 2.2, 0, 1.0, 5, .010, .9, 14)


def knochen_(p, q, r, c=BEIN):
    p, q = a3(p), a3(q); d = norm(q - p); x = norm(np.cross(d, [.3, .2, 1])); m = rohr(spline([p, (p + q) / 2 + x * r * .4, q], 4), lambda t: r * (.62 + .5 * np.abs(2 * t - 1) ** 3), n_(11, 7, 5), 'knochen', c)
    if nah(): m = m + sum((kugel(r * 1.02, n_(11, 7, 5), 'knochen', c).t(*(e + x * s * r * .62)) for e in (p, q) for s in (-1, 1)), M())
    return m


@modell('Knochenbaum', 'Knochenbaum', 'Pflanzen', stufen=2, ao=.9, note='Baum aus alten Knochen, kleine Kerzenschädel leuchten in den Zweigen, Glutblätter fallen')
def knochenbaum(a):
    g = g_(23); a += stamm([(0, -.1, 0), (.10, .6, .04), (-.04, 1.25, -.03), (.06, 1.85, .02)], [.30, .20, .18, .15], 16, 'knochen', '#e0c8a0', wurzel=.8, wh=.35, seed=3, rille=.16, mat='atlas', moos=None, dreh_=1.4); E = []; n0 = 6 if nah() else 4
    if nah(): a += sum((ring(.205 - .008 * i, .38 + .24 * i, .034, BEIN, 'knochen', n=(25, 14, 8)).r(6 * np.sin(i * 2), 0, 5 * np.cos(i)).t(.05 * np.sin(i), 0, 0) for i in range(6)), M())
    for i in range(n0):
        w = i * TAU / n0 + .3; p = a3([.05, 1.72 + .05 * (i % 2), 0]); q = p + a3([np.cos(w) * .72, .52 + .20 * (i % 3), np.sin(w) * .72]); a += knochen_(p, q, .085)
        for dw in ((-.45, .40) if nah() else (0,)):
            e = q + a3([np.cos(w + dw) * .58, .30 + .24 * (dw > 0), np.sin(w + dw) * .58]); a += knochen_(q, e, .055); E.append(e)
            if nah(): a += sum((zacke(e, e + norm(a3([np.cos(w + dw + z) * .8, .5 + .3 * abs(z), np.sin(w + dw + z) * .8])) * .24, .022, 5, i, '#f0dcb4', 'knochen', 'atlas', eben=False) for z in (-.6, 0, .6)[:int(je(voll=3, pc=3, q=2))]), M())
    n = int(je(voll=150, pc=66, q=26, pcf=18, qf=14)); k = g.integers(0, len(E), n); D = norm(g.normal(0, 1, (n, 3)) + [0, .25, 0]); P = np.array(E)[k] + D * g.uniform(.05, .34, n)[:, None]; m = blaetter(P, norm(D + g.normal(0, .5, (n, 3))), norm(D + [0, .8, 0]), g.uniform(.16, .27, n) * (150 / n) ** .18, .10 * (150 / n) ** .36, rampe(['#8a140c', '#d83a10', '#ff8a20', '#ffd860'], g.uniform(0, 1, n)), 'oval', je(voll=2, pc=1, q=0, pcf=0, qf=0), 'weiss', 'gluehen', .4, falz=.2, haeng=.3); a.wiege(m, (0, 1.8, 0), 1.4, 3)
    if nah():
        for i, e in enumerate(E[::2][:int(je(voll=6, pc=5, q=3))]):   # kleine Laternenschädel
            c = e - [0, .42, 0]; m = rohr([e, c + [0, .10, 0]], .007, 4, 'eisen', FE) + kugel(.105, n_(16, 10, 7), 'knochen', '#fff0d0').s_(1, .95, 1.05).t(*c) + quader(.10, .05, .07, 'knochen', 0, 0, '#f0dcb4', bs=1).t(c[0], c[1] - .125, c[2] + .045)
            for s in (-1, 1): m = m + kugel(.030, n_(9, 6, 5), 'weiss', '#ffb040').stoff('gluehen').s_(1, 1.1, .5).t(c[0] + s * .042, c[1] + .004, c[2] + .092)
            m = m + dreh([(0, 0), (.020, 0), (.018, .06), (0, .06)], n_(8, 6, 4), 'weiss', '#fff0d8').t(c[0], c[1] + .092, c[2]); a.teil(m.t(0, 0, 0), tuple(e), pendelt(5, 3 + i % 2, (.5, 0, 1), ph=i * .17)); a.licht.append(tuple(c)) if i < 2 else None
        for i in range(int(je(voll=5, pc=5, q=2))): w = i * 2.4; p = (np.cos(w) * .9, 2.3, np.sin(w) * .9); a.teil(lb(p, (.4, -.2, 1), (0, 1, .3), .15, .09, lin('#ff9a30')[None]), p, Motion('starr', spin=2, axis=(.3, 1, .2), slide=(.3 * np.sin(w), -2.1, .3 * np.cos(w)), s_c=1, ph=i / 5) if False else Motion('starr', osc=50, osc_c=5, axis=(.5, 1, .2), bob=.45, bob_c=1 + i % 2, ph=i / 5))
        a += NA.kranz(9, .55, (.10, .08, .09), 25) + sum((knochen_((np.cos(w) * .8, .05, np.sin(w) * .8), (np.cos(w + .5) * .95, .06, np.sin(w + .5) * .95), .035) for w in (.6, 2.9, 4.6)), M())


@modell('Lavakaktus', 'Lavakaktus', 'Pflanzen', stufen=2, ao=.45, note='Schwarze Glieder mit glühenden Furchen, Glasdornen, Blüten wie Flammen')
def lavakaktus(a):
    def glied_(p, d, r, h, n=9):
        d = norm(a3(d)); q = int(je(voll=n * 3, pc=n * 2, q=n, pcf=7, qf=5)); mod = lambda t, y: 1 - .20 * (.5 - .5 * np.cos(t * (n if S.art in ('voll', 'pc') else q / 2 if nah() else 1))) ** .8; pr = [(r * .55, 0), (r * .92, h * .16), (r, h * .46), (r * .82, h * .80), (r * .40, h * .97), (0, h)]; m = dreh(spline(pr, 2) if S.art == 'voll' else pr, q / qn(), 'kruste', '#ffffff', hart=180, mod=mod); w = np.arctan2(m.P[:, 2], m.P[:, 0]); k = .5 + .5 * np.cos(w * (n if S.art in ('voll', 'pc') else q / 2)); m.C = np.clip(lin('#7a5470') * (.45 + .95 * k)[:, None], 0, 1); R = np.stack([norm(np.cross(d, [0, .1, 1.0])), d, np.cross(norm(np.cross(d, [0, .1, 1.0])), d)], 1); o = m.mat(R).t(*p)
        if nah():   # Glut in den Furchen
            kk = n if S.art in ('voll', 'pc') else 4; Y = np.linspace(.10, .90, n_(9, 5, 3) and int(je(voll=9, pc=5, q=4))); rr = np.interp(Y, [0, .16, .46, .80, .97, 1], [.55, .92, 1, .82, .40, 0]) * r
            for j in range(kk): t = (j + .5) * TAU / kk; o = o + rohr((np.stack([np.cos(t) * rr * .845, Y * h, np.sin(t) * rr * .845], 1)) @ R.T + p, lambda s: r * .055 * np.sin(np.pi * (.12 + .76 * s)) + .002, 4 if S.art != 'q' else 3 / S.q, 'weiss', '#ff7a1c', zu=False).stoff('gluehen')
            for j in range(kk):
                t = j * TAU / kk
                for y in np.linspace(.18, .86, int(je(voll=5, pc=2, q=1))): e = a3([np.cos(t), .35, np.sin(t)]); c = a3([np.cos(t) * np.interp(y, [0, .16, .46, .80, 1], [.55, .92, 1, .82, .2]) * r, y * h, np.sin(t) * np.interp(y, [0, .16, .46, .80, 1], [.55, .92, 1, .82, .2]) * r]); o = o + zacke(R @ c + p, R @ (c + e * r * .42) + p, r * .035, 4, j, '#f0b080', 'horn', 'atlas', eben=False, ringe=je(voll=3, pc=1, q=1), knick=0)
        return o, a3(p) + d * h, d
    a += NA.kranz(int(je(voll=11, pc=7, q=4, pcf=3, qf=0)), .46, (.13, .09, .11), 33); sp = []
    for i, (p, d, r, h, kids) in enumerate((((0, -.03, 0), (.05, 1, 0), .30, .95, [((.62, .85, .12), .19, .62), ((-.55, .95, .18), .17, .56), ((.05, 1, -.25), .20, .66)]), ((.62, -.03, .28), (.2, 1, .1), .17, .46, [((.3, 1, .4), .11, .28)]), ((-.55, -.03, -.25), (-.15, 1, -.1), .20, .52, []))):
        m, e, d0 = glied_(p, d, r, h, 11 if i == 0 else 8); a += m; sp.append((e, d0, r))
        for dk, rk, hk in kids[:3 if nah() else 2]: q = e - d0 * h * .20 + norm(a3(dk) * [1, 0, 1] + 1e-6) * r * .45; m2, e2, d2 = glied_(q, dk, rk, hk, 8); a += m2; sp.append((e2, d2, rk))
    if nah():
        for i, (e, d, r) in enumerate(sp): p = e - d * r * .06; b = fblume(p, d, r * .72, 9, ('#ff5a10', '#ffe070'), .6, i); a.teil(b, tuple(p), pulst(.13, 3 + i % 3, sy=.1, ph=i * .17))
    funken5(a, 0, 1.5, 0, .9, 5, .010, .5, 6); a.licht.append((0, 1.5, 0))


@modell('Seelenorgel', 'Seelenorgel', 'Bauten', stufen=2, ao=.8, note='Pfeifen aus Basalt und Gold, kleine Flammenseelen steigen im Takt, Tasten spielen von selbst')
def seelenorgel(a):
    a += quader(3.1, .22, 1.7, 'basalt', .05, 0, BAS[1]).t(0, .11, 0) + quader(2.7, .16, 1.35, 'basalt', .04, 0, BAS[2]).t(0, .30, -.05); a += quader(2.35, .95, .62, 'eiche', .03, 0, '#a86a58').t(0, .85, -.30) + quader(2.5, .10, .74, 'eiche', .03, 0, '#c88468').t(0, 1.36, -.30)
    n = int(je(voll=17, pc=13, q=9, pcf=7, qf=5))
    for i in range(n):
        t = 2 * i / (n - 1) - 1; h = 1.05 + 1.55 * (.5 + .5 * np.cos(t * np.pi * 1.0)) ** 1.1 + .35 * abs(t) ** 3; x = t * 1.12; r = .060 * (17 / n) ** .8 * (1 + .25 * (1 - abs(t))); y0 = 1.40; m = dreh([(r * .35, y0), (r, y0 + .20), (r, y0 + h), (r * 1.14, y0 + h + .015), (r * 1.14, y0 + h + .055), (r * .80, y0 + h + .055), (r * .80, y0 + h - .05), (0, y0 + h - .05)], n_(16, 10, 6), 'eisen', FE if i % 2 else '#6a5a62', .55, hart=35).stoff('glanz') + dreh([(r * 1.03, y0 + .60 * h), (r * 1.10, y0 + .62 * h), (r * 1.03, y0 + .64 * h)], n_(14, 9, 6), 'metall', AU, 1.0).stoff('glanz')
        z = -.42 + .10 * abs(t); a += m.t(x, 0, z)
        if nah(): a += platte(np.array([(-.5, 0), (.5, 0), (.36, .55), (0, .85), (-.36, .55)]) * [r * 1.15, r * 1.9], .012, 0, 'weiss', '#ff8a28').stoff('gluehen').t(x, y0 + .22, z + r * .98)
        if nah() and i % (2 if S.art != 'q' else 3) == 0:   # Flammenseele mit Augen
            p = (x, y0 + h + .14, z); s = dreh(spline([(0, -.07), (.050, -.045), (.058, .0), (.036, .06), (.012, .12), (0, .17)], 3), n_(13, 8, 6), 'weiss', ['#ffd070', '#ff9a40', '#ffe8a0'][i % 3]).stoff('gluehen') + sum((kugel(.011, n_(7, 5, 4), 'weiss', '#2a0c08').s_(.8, 1.4, .5).t(q * .020, .008, .052) for q in (-1, 1)), M()); a.teil(s.t(*p), p, Motion('starr', osc=12, osc_c=4 + i % 3, axis=(0, 0, 1), bob=.07 + .03 * (i % 4), bob_c=4 + (i * 5) % 4, ph=(i * .37) % 1))
    # Spieltisch, Tasten, Bank, Drachenkopf in der Mitte
    a += quader(1.75, .08, .55, 'eiche', .02, 0, '#c88468').t(0, 1.00, .20) + quader(1.75, .10, .04, 'metall', .01, 0, AU, g=1.0).stoff('glanz').t(0, .98, .475)
    for s in (-1, 1): a += latte((s * .80, .36, .36), (s * .80, .98, .36), .10, .10, '#a86a58') + quader(.16, 2.5, .20, 'basalt', .03, 0, BAS[0]).t(s * 1.33, 1.60, -.35) + (horn([(s * 1.33, 2.80, -.35), (s * 1.50, 3.15, -.30), (s * 1.38, 3.55, -.22)], .095, HORN, n_(12, 8, 5)) if nah() else M())
    k = int(je(voll=21, pc=15, q=9, pcf=1, qf=1))
    for i in range(k):
        x = -.74 + 1.48 * (i + .5) / k; m = quader(1.48 / k * .88, .035, .24, 'knochen', .004 if S.art == 'voll' else 0, 0, '#fff0d8', bs=1).t(x, 1.065, .28)
        if nah() and i % 3 == 1 and i // 3 < 7: a.teil(m, (x, 1.065, .14), pendelt(5, 5 + (i * 7) % 6, (1, 0, 0), ph=(i * .29) % 1))
        else: a += m
        if nah() and i % 7 in (0, 1, 3, 4, 5) and i < k - 1: a += quader(1.48 / k * .5, .035, .14, 'obsidian', 0, 0, '#4a3a50', bs=1).t(x + .74 / k, 1.10, .22)
    a += quader(.95, .08, .36, 'samt', .02, 0, ROT).t(0, .74, .98) + sum((latte((s * .38, .22 if abs(z - .85) < .05 else .0, z), (s * .38, .72, z), .07, .07, '#a86a58') for s in (-1, 1) for z in (.86, 1.10)), M())
    if nah(): a += drachenkopf(tris=dict(voll=26000, pc=2600, q=700, pcm=300, pcf=200, qm=300, qf=150)).s_(.30).t(0, 1.78, -.05) if S.art != 'q' else drachenkopf().s_(.30).t(0, 1.78, -.05); [a.teil((flaeche(lambda u, v, s=s: np.stack([.46 * s + s * (.02 + .24 * u), 1.10 + .34 * v, .16 - .11 * v + .02 * np.sin(u * 3)], -1), n_(6, 3, 2), n_(6, 3, 2), 'papier', '#fff0d0', dick=.006) + sum((quader(.17, .007, .004, 'weiss', 0, 0, '#5a2420', bs=1).r(-18, 0, 0).t(.60 * s, 1.17 + .045 * k, .148 - .0146 * k) for k in range(int(je(voll=6, pc=5, q=0)))), M())), (.60 * s, 1.10, .16), pendelt(2.5, 4, (1, 0, 0), ph=.3 * s + .5)) for s in (-1, 1)]
    for s in (-1, 1): a += (dreh([(0, 0), (.03, 0), (.028, .16), (0, .16)], n_(9, 6, 5), 'weiss', '#fff0d8').t(s * .78, 1.04, .10) if nah() else M()); feuer(a, s * .78, 1.20, .10, .15, .034, 2, 4 + s, kern=False) if nah() else None
    funken5(a, 0, 3.6, -.4, 1.0, 6, .011, 1.0, 7); a.licht.append((0, 2.6, .2))


@modell('Hoellenglocke', 'Höllenglocke', 'Bauten', stufen=2, ao=.6, note='Schwere Glocke mit Glutrunen schwingt im Hörnerjoch, der Klöppel folgt')
def hoellenglocke(a):
    for s in (-1, 1): a += saeule(2.45, .26, 6, 3 + s, BAS[1 + (s > 0)]).t(s * 1.15, 0, 0) + (saeule(.55, .22, 6, 8 + s, BAS[0]).t(s * 1.42, 0, .30) + saeule(.34, .20, 5, 18 + s, BAS[2]).t(s * 1.10, 0, .42) if nah() else M()) + reif(.29, .14, .03, FE, 1.62, 28).t(s * 1.15, 0, 0) + horn([(s * 1.15, 2.45, 0), (s * 1.30, 3.00, .02), (s * 1.02, 3.50, .05), (s * .62, 3.62, .06)], .17, HORN, n_(16, 10, 6))
    a += rohr(spline([(-1.25, 2.52, 0), (-.6, 2.62, 0), (.6, 2.62, 0), (1.25, 2.52, 0)], 4), .085, n_(12, 8, 5), 'eisen', FE).stoff('glanz') + (sum((ring(.10, 0, .018, AU, g=1.0, n=(21, 12, 8)).r(0, 0, 90).t(x, 2.61, 0) for x in (-.62, -.30, .30, .62)), M()).stoff('glanz') if nah() else M())
    P = spline([(.76, 0), (.72, .06), (.60, .26), (.50, .55), (.44, .85), (.36, 1.02), (.18, 1.12), (0, 1.13)], je(voll=4, pc=2, q=1, pcf=1, qf=1)); I = [(.66, .02), (.54, .24), (.45, .55), (.38, .82), (0, 1.0)]; m = dreh([tuple(p) for p in P], n_(54, 28, 14), 'eisen', '#6a5a5c', .7, hart=60) + dreh([(.76, 0)] + I, n_(44, 22, 11), 'eisen', FED, .5, hart=60).kopie()
    m = m.stoff('glanz') + sum((dreh([(r, y - .02), (r + .026, y), (r, y + .02)], n_(48, 26, 13), 'metall', AU, 1.0) for r, y in ((.735, .06), (.575, .34), (.465, .78))), M()).stoff('glanz') + rohr([(np.cos(t) * .13, 1.12 + np.sin(t) * .20, 0) for t in np.linspace(0, np.pi, int(je(voll=15, pc=9, q=6, pcf=4, qf=4)))], .045, n_(9, 6, 5), 'eisen', FE).stoff('glanz')
    if nah():
        for i in range(int(je(voll=10, pc=8, q=6))): w = i * TAU / je(voll=10, pc=8, q=6); st = stern2d(4, .035, .085); m = m + platte(st, .014, 0, 'weiss', '#ff8a28').stoff('gluehen').r(-12, 0, 0).t(0, .57, .492).r(0, np.degrees(w), 0) + (platte(np.array([(-.012, -.05), (.012, -.05), (.018, .05), (-.018, .05)]), .010, 0, 'weiss', '#ffc050').stoff('gluehen').r(-16, 0, 0).t(0, .20, .640).r(0, np.degrees(w) + 18, 0) if S.art != 'q' else M())
    H = 1.30; a.teil(m.t(0, H, 0), (0, 2.60, 0), pendelt(11, 4, (1, 0, 0))) if nah() else a.__iadd__(m.t(0, H, 0))
    if nah(): a.teil(rohr([(0, H + 1.0, 0), (0, H + .16, 0)], .028, n_(8, 6, 4), 'eisen', FE).stoff('glanz') + kugel(.12, n_(16, 10, 7), 'weiss', '#ff9a30').stoff('gluehen').t(0, H + .02, 0) + dreh([(.05, -.14), (.03, -.24), (0, -.25)][::-1], n_(9, 6, 5), 'eisen', FE).t(0, H + .02, 0), (0, 2.45, 0), pendelt(17, 4, (1, 0, 0), ph=.08)); a.teil(kette(.9, .10, .065, .015, FE, 2, 3).t(.98, 2.55, .12) + kugel(.05, n_(10, 7, 5), 'metall', AU, 1.0).stoff('glanz').t(.98, 1.62, .12), (.98, 2.55, .12), pendelt(8, 4, (1, 0, 0), ph=.2))
    a += NA.kranz(int(je(voll=9, pc=6, q=3, pcf=0, qf=0)), 1.55, (.12, .08, .10), 44); funken5(a, 0, 1.0, 0, 1.6, 6, .011, .7, 9); a.licht.append((0, 1.3, 0))


@modell('Drachenbrunnen', 'Drachenbrunnen', 'Bauten', stufen=2, ao=.8, note='Drachenkopf speit flüssige Glut ins Becken, die Oberfläche wogt, Goldmünzen am Rand')
def drachenbrunnen(a):
    n = int(je(voll=14, pc=14, q=10, pcf=8, qf=7)); a += sum((saeule(.62 + .10 * (i % 3), .26 * 14 / n, 6, i, BAS[i % 4]).t(np.cos(w) * 1.30, -.04, np.sin(w) * 1.30) for i, w in enumerate(np.arange(n) * TAU / n)), M()); a += dreh([(1.16, .40), (1.18, .58), (1.10, .62), (1.05, .50), (1.02, .30)], n_(48, 26, 14), 'eisen', FE, .5, hart=35).stoff('glanz') + dreh([(1.10, .60), (1.15, .645), (1.20, .60)][::-1], n_(48, 26, 14), 'metall', AU, 1.0).stoff('glanz')
    m = lavaspiegel(1.08, 24, .03, 5, .47); a.teil(m, (0, .47, 0), Motion('starr', spin=.5, axis=(0, 1, 0), bob=.018, bob_c=5)) if nah() else a.__iadd__(m)
    a += saeule(1.25, .34, 6, 71, BAS[1], y0=.3).t(0, 0, -.30) + (saeule(.95, .24, 6, 72, BAS[2], y0=.3).t(.42, 0, -.42) + saeule(.80, .24, 6, 73, BAS[0], y0=.3).t(-.42, 0, -.40) if nah() else M())
    a += drachenkopf(tris=dict(voll=26000, pc=4200, q=1300, pcm=500, pcf=300, qm=400, qf=200)).s_(.62).t(0, 1.98, -.12)
    if nah():
        st = [(0, 1.72, .28), (0, 1.74, .52), (0, 1.40, .72), (0, .50, .80)]; a.teil(rohr(spline(st, je(voll=7, pc=4, q=3)), lambda t: .085 + .03 * t, n_(14, 9, 6), 'lava', None, zu=False).stoff('lava'), (0, 1.2, .6), pulst(.10, 8, sy=0)); a.teil(ring(.20, .49, .030, '#ffd060', 'weiss', n=(25, 15, 9)).stoff('gluehen').t(0, 0, .80), (0, .49, .80), Motion('starr', smin=.5, smax=2.6, s_c=10)); a.teil(ring(.20, .49, .024, '#ffb040', 'weiss', n=(25, 15, 9)).stoff('gluehen').t(0, 0, .80), (0, .49, .80), Motion('starr', smin=.5, smax=2.6, s_c=10, ph=.5))
        for i in range(int(je(voll=16, pc=10, q=5))): w = i * 2.4; a += dreh([(0, 0), (.042, 0), (.042, .012), (0, .012)], n_(13, 8, 6), 'metall', AU, 1.0).stoff('glanz').r(8 * np.sin(i), 0, 6).t(np.cos(w) * 1.32, .70 + .10 * (i % 3) * 0, np.sin(w) * 1.32)
        for i in range(4): a += klaue(.15).t(0, .02, 1.42).r(0, 45 + i * 90, 0) if S.art != 'q' else M()
    funken5(a, 0, .7, .5, 1.6, 8, .012, .6, 11); a.licht.append((0, .9, .8))


@modell('Drachennest', 'Drachennest', 'Bauten', stufen=2, ao=.5, note='Drei Dracheneier im Nest aus Knochen und Glutzweigen, eines wackelt und bekommt einen Riss')
def drachennest(a):
    g = g_(63); n = int(je(voll=74, pc=44, q=20, pcf=12, qf=9))
    for i in range(n):
        w = i * 2.39996; h = .06 + .46 * (i / n); R = .92 + .26 * (i / n) + g.uniform(-.06, .06); d = a3([-np.sin(w), g.uniform(-.10, .20), np.cos(w)]); p = a3([np.cos(w) * R, h, np.sin(w) * R]); l = g.uniform(.42, .72); o = a3([np.cos(w), 0, np.sin(w)]); L = [p - d * l - o * .16, p + o * .02, p + d * l - o * .16]
        a += knochen_(L[0], L[2], .042) if i % 5 == 0 and S.art != 'q' else rohr(spline(L, 3) if nah() else L, lambda t: .046 * (1 - .5 * t) * (74 / n) ** .35, n_(7, 5, 4), 'eiche', ['#8a5a4c', '#b07a5c', '#6a4440'][i % 3])
        if nah() and i % 6 == 3: a += kristall(.022, .10, 4 if S.art != 'voll' else 6, 'gluehen', '#ff9a30').mat(np.stack([norm(np.cross(d, [0, 1, .2])), d, np.cross(norm(np.cross(d, [0, 1, .2])), d)], 1)).t(*L[2])
    a += dreh([(0, .16), (.55, .20), (.86, .40), (.98, .50)][::-1], n_(30, 18, 10), 'erde', '#a88a78', laengs=False) + (dreh([(0, .19), (.44, .23)][::-1], n_(20, 12, 8), 'lava', None).stoff('lava') if nah() else M())
    def ei_(r, h, c, seed, ri=False):
        m = dreh(spline([(0, 0), (r * .62, h * .07), (r, h * .36), (r * .82, h * .70), (r * .42, h * .94), (0, h)], je(voll=4, pc=3, q=1, pcf=1, qf=1)), n_(34, 18, 10), 'schuppe', '#ffffff', hart=180); m.C = rampe(c, .15 + .75 * m.P[:, 1] / h)
        if nah(): m = m + sum((rohr(np.stack([np.cos(w + .5 * np.sin(u * 9 + seed)) * (np.interp(u, [0, .07, .36, .70, .94, 1], [0, .62, 1, .82, .42, 0]) * r * 1.005), u * h, np.sin(w + .5 * np.sin(u * 9 + seed)) * (np.interp(u, [0, .07, .36, .70, .94, 1], [0, .62, 1, .82, .42, 0]) * r * 1.005)], 1), .008, 4 if S.art != 'q' else 3 / S.q, 'weiss', '#ffb040', zu=False).stoff('gluehen') for w in np.arange(int(je(voll=5, pc=4, q=3))) * TAU / int(je(voll=5, pc=4, q=3)) for u in [np.linspace(.12, .92 if ri else .75, int(je(voll=16, pc=9, q=6)))]), M())
        return m
    for i, (x, z, r, h, c, ne) in enumerate(((-.26, .06, .27, .74, ['#5a1018', '#c02820', '#ff8a50'], 6), (.30, .10, .25, .68, ['#3a2050', '#7a48a8', '#d8a0f0'], -8), (.02, -.32, .24, .64, ['#5a3a10', '#c88a28', '#ffe08a'], 4))):
        m = ei_(r, h, c, i, i == 0).r(-ne, 0, ne).t(x, .24, z); a.teil(m, (x, .26, z), pendelt([5, 1.6, 2.2][i], [7, 2, 3][i], (.5, 0, 1), ph=i * .3)) if nah() else a.__iadd__(m)
    if nah(): a += sum((zahn((np.cos(w) * 1.30, .0, np.sin(w) * 1.30), (np.cos(w) * 1.50, .42, np.sin(w) * 1.50), .07) for w in np.arange(int(je(voll=9, pc=9, q=5))) * TAU / int(je(voll=9, pc=9, q=5))), M()); funken5(a, 0, .7, 0, 1.0, 6, .010, .5, 13)
    a.licht.append((0, .6, 0))


@modell('Stundenglas', 'Glut-Stundenglas', 'Kleinode', stufen=2, ao=.5, note='Glutsand rinnt durch das Glas, Goldrahmen mit Drachenklauen, Runenring dreht sich')
def stundenglas(a):
    for y, d in ((.10, 1), (1.98, -1)): a += dreh([(0, 0), (.62, 0), (.66, .04), (.66, .10), (.58, .15), (.40, .17), (0, .17)] if d > 0 else [(0, -.17), (.40, -.17), (.58, -.15), (.66, -.10), (.66, -.04), (.62, 0), (0, 0)], n_(44, 24, 12), 'eisen', FE, .5, hart=35).stoff('glanz').t(0, y, 0) + dreh([(.655, .045), (.69, .07), (.655, .095)] if d > 0 else [(.655, -.095), (.69, -.07), (.655, -.045)], n_(44, 24, 12), 'metall', AU, 1.0).stoff('glanz').t(0, y, 0)
    for i in range(4 if nah() else 3): w = i * TAU / (4 if nah() else 3) + .785; P = [(np.cos(w) * R, y, np.sin(w) * R) for R, y in ((.54, .22), (.60, .60), (.50, 1.04), (.60, 1.48), (.54, 1.86))]; a += rohr(spline(P, je(voll=6, pc=4, q=2, pcf=1, qf=1)), .038, n_(10, 7, 5), 'metall', AU, 1.0).stoff('glanz') + (kugel(.062, n_(14, 9, 6), 'metall', AUH, 1.0).stoff('glanz').t(np.cos(w) * .50, 1.04, np.sin(w) * .50) + klaue(.12).t(0, .0, .56).r(0, 90 - np.degrees(w), 0) if nah() else M())
    # Glas als Rippen: helle Bänder statt Durchsicht, darin leuchtender Sand
    pr = lambda t: np.interp(t, [0, .12, .30, .44, .5, .56, .70, .88, 1], [.36, .43, .36, .12, .055, .12, .36, .43, .36]); T = np.linspace(0, 1, int(je(voll=33, pc=17, q=11, pcf=7, qf=5)))
    for i in range(int(je(voll=12, pc=8, q=6, pcf=5, qf=4))): w = i * TAU / je(voll=12, pc=8, q=6, pcf=5, qf=4); a += rohr(np.stack([np.cos(w) * pr(T), .27 + 1.54 * T, np.sin(w) * pr(T)], 1), .010, n_(5, 4, 3), 'weiss', '#ffe8c8').stoff('glanz')
    if nah(): a += sum((ring(pr(t) + .004, .27 + 1.54 * t, .010, '#ffe8c8', 'weiss', n=(33, 19, 11), z=5).stoff('glanz') for t in (.12, .30, .70, .88)), M())
    ob = dreh(spline([(.045, 1.05), (.10, 1.13), (.32, 1.33), (.385, 1.48), (.33, 1.52), (0, 1.44)], je(voll=3, pc=2, q=1, pcf=1, qf=1)), n_(30, 17, 9), 'weiss', '#ff8a24').stoff('gluehen'); un = dreh([(.36, .28), (.385, .40), (.30, .50), (.12, .66), (0, .72)], n_(30, 17, 9), 'weiss', '#ffb040').stoff('gluehen')
    a.teil(ob, (0, 1.05, 0), pulst(.02, 1, sy=2.6)) if nah() else a.__iadd__(ob); a.teil(un, (0, .28, 0), pulst(.02, 1, sy=2.6, ph=.5)) if nah() else a.__iadd__(un)
    if nah():
        a.teil(rohr([(0, 1.06, 0), (0, .66, 0)], .013, 5, 'weiss', '#ffe080', zu=False).stoff('gluehen'), (0, .9, 0), pulst(.4, 20, sy=0)); r = ring(.86, 1.04, .016, AU, g=1.0, n=(61, 33, 19)).stoff('glanz') + sum((platte(stern2d(4, .022, .055), .012, 0, 'weiss', '#ff9a30').stoff('gluehen').t(0, 1.04, .87).r(0, i * 45, 0) for i in range(8)), M()); a.teil(r, (0, 1.04, 0), Motion('starr', spin=1, axis=(.18, 1, .08), bob=.04, bob_c=3)); a += edelglut(.13, .20, .05).t(0, 2.02, .60) if S.art != 'q' else M()
    funken5(a, 0, .6, 0, 1.2, 5, .009, .3, 17); a.licht.append((0, 1.0, 0))


@modell('Glutgloeckchen', 'Glutglöckchen', 'Pflanzen', stufen=2, ao=.15, note='Hängende Glutkelche läuten im heißen Wind, Aschegras, Glühwürmchen-Funken')
def glutgloeckchen(a):
    g = g_(73); n = int(je(voll=11, pc=9, q=5, pcf=4, qf=3))
    for i in range(n):
        w = i * 2.39996; r = .34 * np.sqrt((i + .3) / n); x, z = np.cos(w) * r, np.sin(w) * r; h = g.uniform(.38, .72); o = a3([np.cos(w), 0, np.sin(w)]); P = spline([(x, -.02, z), (x + o[0] * .04, h * .7, z + o[2] * .04), (x + o[0] * .13, h, z + o[2] * .13), (x + o[0] * .25, h * .90, z + o[2] * .25)], je(voll=5, pc=3, q=2, pcf=1, qf=1)); m = rohr(P, lambda t: .013 - .007 * t, n_(6, 5, 3), 'horn', '#a0605a', zu=False)
        for k, t in enumerate(((.78, 1.0, .9), (.92, .85, -.6), (.66, .75, .4))[:int(je(voll=3, pc=2, q=1, pcf=1, qf=1))]):
            q = bei(P, t[0]) if k else P[-1]; rr = .075 * t[1]; b = dreh([(0, .0), (rr * .45, -.012), (rr * .72, -rr * .8), (rr * .80, -rr * 1.5), (rr * 1.25, -rr * 2.0), (rr * 1.12, -rr * 1.94), (rr * .62, -rr * 1.2), (0, -rr * .5)][::-1], n_(16, 10, 6), 'weiss', '#ffffff', mod=lambda t_, y, rr=rr: 1 + .13 * np.cos(t_ * 6) * np.clip(-y / rr - 1.2, 0, 1)); b.C = rampe(GLUTF, .22 + .75 * np.clip(-b.P[:, 1] / (rr * 2), 0, 1)); m = m + b.stoff('gluehen').t(*q) + (kugel(rr * .22, n_(7, 5, 4), 'weiss', '#fff0a0').stoff('gluehen').t(q[0], q[1] - rr * 2.0, q[2]) if S.art != 'q' and nah() else M())
        a.wiege(m, (x, 0, z), 4.5, 3 + i % 3, (o[2] + .1, 0, -o[0]), ph=i * .13 % 1)
    k = int(je(voll=54, pc=28, q=12, pcf=7, qf=5)); w = np.arange(k) * 2.4; r = .46 * np.sqrt((np.arange(k) + .5) / k); a.wiege(halme(np.stack([np.cos(w) * r, 0 * w, np.sin(w) * r], 1), np.stack([np.cos(w), 0 * w, np.sin(w)], 1), g.uniform(.14, .34, k), .020 * (54 / k) ** .5, ['#4a2a34', '#8a4640', '#e07a48'], .5, seed=6, stoff='blatt'), (0, 0, 0), 1.8, 4); a += NA.kranz(int(je(voll=7, pc=5, q=2, pcf=0, qf=0)), .46, (.07, .05, .06), 75); funken5(a, 0, .5, 0, .7, 4, .008, .35, 19)


@modell('Basaltinsel', 'Basaltinsel', 'Gestein', stufen=2, ao=.9, boden=False, note='Flache Insel aus Basaltsäulen im Lavasee, gut sechs Meter breit; zwischen den Köpfen glimmt es. Trägt Knochenbaum, Seelenorgel und Höllenglocke.')
def basaltinsel(a):
    g = np.random.default_rng(23)
    for i, (x, z, d) in enumerate(waben(3.3, je(voll=.52, pc=.60, q=.86, pcf=1.1, qf=1.3), 23, .03)):
        t = 0 if d < 2.35 else g.uniform(.25, .9) if d < 2.9 else g.uniform(1.0, 2.0); a += saeule(3.4 - t, je(voll=.51, pc=.59, q=.85, pcf=1.09, qf=1.29), 6, 1200 + i, y0=-3.4, kopf='flach' if t == 0 else 'bruch', fuss=0).t(x, g.uniform(-.05, .0) if t == 0 else 0, z)
    if nah(): a += risse_auf(a.fest, (0, 1, .01), [[(np.cos(w) * .5, np.sin(w) * .5), (np.cos(w + .25) * 1.4, np.sin(w + .25) * 1.4), (np.cos(w + .1) * 2.7, np.sin(w + .1) * 2.7)] for w in (.3, 1.5, 2.8, 4.1, 5.3)], .13, 23, .015, .22)

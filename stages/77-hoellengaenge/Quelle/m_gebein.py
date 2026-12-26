"""Rippenbögen, Rückgrat, Schädelportal und Gebeinhaufen."""
from kern import *
from m_natur import _schaedel as _menschlich

GB = 'Gebein'


def _fuss(x, s, seed, b=1.5, h=1.05):
    """Achteckiger Basaltsockel mit Eisenreif und Krallen, in dem eine Rippe steckt."""
    Q = vieleck(8, b / 2, 22.5); m = leiste(Q, [(.10, -.2), (.10, .22), (0, .34), (0, h - .22), (.09, h - .12), (.09, h)], 'stein', SAND[1], deckel=SAND[2], dl=.5)
    if nah(): m = m + leiste(Q, [(0, .42), (.05, .44), (.05, h - .32), (0, h - .30)], 'eisen', FE, .5).stoff('glanz') + goldband(Q, .40, .06, .075) + goldband(Q, h - .36, .06, .075)
    if nah():
        for w in (0, 90, 180, 270): m = m + edelglut(.26, .30, .08).t(0, (h - .10) / 2 + .04, b / 2 * .925 + .04).r(0, w + 45 * 0, 0)
    g = rng(seed)
    for i in range(je(voll=4, pc=4, q=3, pcf=1, qf=1)): w = np.radians(-60 + 60 * i + g.uniform(-12, 12)); r = g.uniform(.26, .42); m = m + saeule(g.uniform(.5, 1.7), r, 6, seed * 7 + i, kopf='bruch', y0=-.2).t(s * np.cos(w) * (b / 2 + .1) * 1.02, 0, np.sin(w) * (b / 2 + .22))
    return m.t(x, 0, 0)


def _bogenweg(s, W, H, z=0.): return [(s * .30, H * .955, z), (s * W * .34, H * .968, z), (s * W * .72, H * .86, z), (s * W * .965, H * .64, z), (s * (W + .18), H * .40, z), (s * (W + .10), H * .18, z), (s * (W - .16), .55, z)]


@modell('Rippenbogen', 'Drachenrippen-Bogen', GB, stufen=2, ao=.5, note='Zwei Rippen eines Riesendrachen spannen sich über den ganzen Gang, oben der Wirbel, unten Basaltsockel mit Eisenreif. Glühende Risse, Dornen, zwei schwingende Ketten mit Glutlaterne. Für Gänge von 11,2 m Breite.')
def rippenbogen(a):
    W, H = 5.0, 10.2; L = []
    for s in (-1, 1):
        o, gl, (A, ra) = grossrippe(_bogenweg(s, W, H), .50, 11 + s, 5, 3); a += o + gl; L.append(A); a += _fuss(s * (W - .02), s, 40 + s)
        for t, h in (((.52, .40), (.80, .46)) if nah() else ((.80, .46),)): a += manschette(A, t, .64, h)
    a += wirbel_(3.7).t(0, H - .28, 0)
    if nah():   # Kette zwischen den Manschetten, in der Mitte die Laterne
        p, q = auf_weg(L[0], .40)[0], auf_weg(L[1], .40)[0]; y = 7.05; k = kettenweg([p + [.35, -.1, .2], (-1.9, y + .42, .16), (0, y, .15)], .42, gold=6, seed=3) + kettenweg([q + [-.35, -.1, .2], (1.9, y + .42, .16), (0, y, .15)], .42, gold=6, seed=4) + _laterne().t(0, y, .15); a.teil(k, (0, p[1], .15), pendelt(2.6, 2, (1, 0, 0))); a.licht.append((0, y - 1.1, .15))
    else: a += _laterne().t(0, 7.05, .15) + summe(rohr([auf_weg(L[i], .40)[0], (0, 7.05, .15)], .055, voll_(3), 'eisen', FE, .5, zu=False).stoff('glanz') for i in (0, 1)); a.licht.append((0, 5.95, .15))


def _laterne(s=1.):
    """Eisenkorb aus Krallen mit Glutkern, Aufhängung im Ursprung, 1,7 m hoch."""
    m = M(); k = je(voll=7, pc=6, q=5, pcf=4, qf=3)
    if nah(): m = m + ring_((0, -.10, 0), .10, .028, FE)
    m = m + dreh([(0, -.16), (.10, -.20), (.30, -.42), (.34, -.50), (0, -.46)], voll_(je(voll=16, pc=10, q=7, pcf=5, qf=4)), 'eisen', FE, .5, hart=30, laengs=False).stoff('glanz')
    for i in range(k): w = i * 360 / k; m = m + rohr(spline([(0, -.46, .30), (0, -.80, .47), (0, -1.20, .42), (0, -1.58, .10), (0, -1.74, .02)], je(voll=5, pc=3, q=1, pcf=1, qf=1)), lambda t: .045 * (1 - .75 * t), voll_(je(voll=8, pc=5, q=4, pcf=3, qf=3)), 'eisen', FE, .55, zu=False).stoff('glanz').r(0, w, 0)
    if pc_(): m = m + dreh([(.46, -.98), (.50, -.95), (.46, -.92)], voll_(20), 'metall', AU, 1., laengs=False).stoff('glanz')
    m = m + kristall(.24, .92, je(voll=8, pc=6, q=5, pcf=4, qf=4), 'gluehen', MITT).t(0, -1.02, 0) + (kristall(.13, 1.06, 5, 'gluehen', HELL).t(0, -1.02, 0) if pc_() else M()); return m.s_(s, s, s)


@modell('Rueckgrat', 'Rückgrat unter der Decke', GB, stufen=2, ao=.4, boden=False, note='Vier Riesenwirbel in einer Reihe entlang z, 4 m lang, auf der Höhe des Wirbels im Rippenbogen (Oberkante 10,9 m). Verbindet Bögen, die 4 m auseinander stehen.')
def rueckgrat(a):
    for i in range(4): g = rng(70 + i); a += wirbel_(3.0 + .16 * (i % 2)).r(g.uniform(-3, 3), g.uniform(-4, 4), g.uniform(-3, 3)).t(0, 9.92, -1.5 + i)
    if nah(): a += summe(kugel(.20, voll_(je(voll=16, pc=9, q=6)), 'weiss', GLUT).s_(1, 1, .5).stoff('gluehen').t(0, 9.92, -1. + i) for i in range(3))


def _portal():
    def f(P):
        x = np.abs(P[:, 0]); y, z = P[:, 1], P[:, 2]; Q = np.stack([x, y, z], 1); K = cone; E = ellipsoid; v = A3
        d = E(Q, (0, 7.9, -1.0), (2.25, 1.55, 2.2)); d = smin(d, K(Q, v(0, 7.55, .2), v(0, 6.35, 3.3), 1.55, .82, 1.15, .78), .6)          # Hirnschädel, Schnauze
        d = smin(d, K(Q, v(0, 8.95, .2), v(0, 7.05, 3.3), .40, .20, .7, 1.), .30)                                                      # Nasengrat
        d = smin(d, E(Q, (.50, 6.62, 3.55), (.46, .40, .55)), .25)
        d = smin(d, K(Q, v(.62, 7.95, 2.25), v(2.75, 9.05, .15), .30, .60, 1., .8), .18); d = smin(d, K(Q, v(2.75, 9.05, .15), v(4.0, 9.85, -1.5), .55, .10), .22)   # Brauen laufen in Hörner aus
        d = smin(d, K(Q, v(1.15, 6.55, 2.45), v(3.05, 6.75, -.35), .30, .58, 1., .75), .22)                                              # Jochbein
        d = smin(d, K(Q, v(3.05, 6.75, -.35), v(4.35, 6.9, -1.7), .50, .06), .22); d = smin(d, K(Q, v(3.3, 5.9, -.5), v(4.6, 5.5, -1.6), .44, .06), .2)
        d = smin(d, K(Q, v(.72, 5.85, 3.45), v(2.75, 5.95, .1), .28, .46), .22)                                                        # Zahnleiste
        d = smin(d, K(Q, v(3.05, 6.55, -.5), v(3.75, 3.6, -.5), .82, .50, .7, 1.25, (1, 0, 0)), .35); d = smin(d, K(Q, v(3.75, 3.6, -.5), v(3.55, .35, .35), .50, .80, .8, 1.2, (1, 0, 0)), .3)   # aufsteigender Kieferast
        d = smin(d, K(Q, v(3.5, .30, .35), v(2.70, .16, 3.4), .70, .40, 1., .95), .3)
        for a_, b_, r_ in ((v(3.8, 3.6, -.7), v(4.9, 4.7, -1.5), .36), (v(3.75, 2.2, -.5), v(4.85, 2.9, -1.3), .36), (v(3.6, .9, -.1), v(4.8, 1.3, -.9), .40)): d = smin(d, K(Q, a_, b_, r_, .05), .2)
        for k in range(5): zz = .1 - k * .55; d = smin(d, K(Q, v(0, 9.15 - .05 * k * k, zz), v(0, 10.15 - .09 * k * k, zz - .75), .30, .04, .55, 1.), .16)
        d = smax(d, -E(Q, (1.72, 7.68, 1.65), (.90, .56, 1.30)), .10); d = smax(d, -K(Q, v(.95, 7.45, 2.6), v(2.5, 7.95, .9), .30, .42), .10)      # Augenhöhle schräg unter der Braue
        d = smax(d, -K(Q, v(.36, 6.62, 4.05), v(.55, 7.05, 3.3), .15, .20), .07); d = smax(d, -E(Q, (2.75, 7.6, -1.5), (.55, .66, .95)), .15)
        d = smax(d, -K(Q, v(2.2, 6.1, 1.6), v(3.0, 5.95, .35), .16, .26), .10)                                                          # Fenster unter dem Jochbein
        d = smax(d, -E(Q, (0, 5.0, .8), (2.05, 1.05, 3.9)), .2); d = smax(d, -E(Q, (0, 2.8, 0), (2.75, 4.6, 4.8)), .2); d = smax(d, -(y + .25), .02)
        return d + np.abs(np.sin(x * 2.3 + 1.1 * np.sin(y * 1.3 + z * 1.1))) ** 8 * .05 - .03 * np.exp(-((x - .9 - .3 * np.sin(y * 2)) / .08) ** 2) * (y > 7)
    return f


@modell('Schaedelportal', 'Schädelportal', GB, stufen=2, ao=.9, note='Ein Drachenschädel als Tor: Man geht zwischen den Kiefern hindurch, die Reißzähne hängen über dem Kopf, in den Augenhöhlen brennt es. Durchgang 5,2 m breit, 5,2 m hoch; gesamt 11,2 × 6 m, 10,2 m hoch.')
def schaedelportal(a):
    def col(P, N): x = np.abs(P[:, 0]); loch = np.exp(-(((x - 1.72) / 1.0) ** 2 + ((P[:, 1] - 7.7) / .62) ** 2 + ((P[:, 2] - 1.3) / 1.0) ** 2) ** 2) + np.exp(-(((x - .42) / .28) ** 2 + ((P[:, 1] - 6.75) / .3) ** 2 + ((P[:, 2] - 3.8) / .5) ** 2) ** 2); t = np.clip(.54 + .26 * N[:, 1] + .36 * rauschen(P, .55, 4, 3) + .14 * rauschen(P, 3., 9, 2) + .03 * (P[:, 1] - 5) - .40 * np.exp(-np.clip(P[:, 1], 0, None) / .8) - .75 * loch, 0, 1); return rampe(KNOCHEN, t)
    a += skulptur('schaedelportal', _portal(), (-5.0, -.35, -3.6), (5.0, 10.3, 4.4), .07, dict(voll=48000, pc=13000, q=3600, pcf=800, qf=460), 'knochen', col, mat='atlas', b=.9)
    for s in (-1, 1):
        a += horn([(s * 1.7, 8.7, -1.5), (s * 2.9, 9.95, -2.0), (s * 4.5, 10.0, -1.6), (s * 5.45, 8.7, -.6), (s * 5.35, 7.2, .7), (s * 4.75, 6.6, 2.0), (s * 4.3, 6.9, 2.9)], .72, HORN, voll_(je(voll=20, pc=14, q=9, pcf=6, qf=5)), ringe=.10, seg=je(voll=9, pc=7, q=4, pcf=2, qf=2))
        for i in range(n := je(voll=8, pc=8, q=6, pcf=3, qf=3)):   # Oberzähne
            t = i / (n - 1); p = A3(s * (.55 + 1.60 * t ** .85), 5.78 - .16 * t, 3.75 - 3.1 * t); l = (1.6 if i == (1 if n > 3 else 0) else .95 if i % 2 else .68) * (1.05 - .35 * t); a += rohr(spline([p + [0, .25, 0], p + [0, -l * .45, .10], p + [0, -l, .02]], je(voll=5, pc=3, q=2, pcf=1, qf=1)), lambda u, k=l: .20 * k ** .5 * (1 - u) ** .75 + .004, voll_(je(voll=12, pc=8, q=5, pcf=4, qf=3)), 'knochen', '#fff0d0', .25, zu=False, skal=.3)
        for i in range(n := je(voll=5, pc=5, q=4, pcf=2, qf=2)):   # Unterzähne
            t = i / (n - 1); p = A3(s * (2.72 + .55 * t), .42 + .12 * t, 3.0 - 2.2 * t); l = 1.15 if i == 0 else .62; a += rohr(spline([p - [0, .2, 0], p + [s * .03, l * .5, .06], p + [-s * .03, l, 0]], je(voll=5, pc=3, q=2, pcf=1, qf=1)), lambda u, k=l: .19 * k ** .5 * (1 - u) ** .75 + .004, voll_(je(voll=12, pc=8, q=5, pcf=4, qf=3)), 'knochen', '#ffeac8', .25, zu=False, skal=.3)
        e = (s * 1.72, 7.62, 1.05); a += kugel(.40, voll_(je(voll=16, pc=10, q=7, pcf=5, qf=4)), 'weiss', '#ff5a10').stoff('gluehen').s_(1.1, .75, .8).t(*e); a.licht.append((s * 1.7, 7.3, 2.2))
        if nah(): feuer(a, e[0], e[1] - .16, e[2] + .42, .85, .24, 4, 20 + s, True, 18, False)
        # Eisenring durch den Kieferast, Kette zum Boden
        if nah(): r_ = (s * 3.72, 3.3, .32); a += ring_(r_, .52, .085, FE, (0, 1, .25)); a += kettenweg([(s * 3.75, 3.22, .85), (s * 4.3, 2.0, 1.5), (s * 5.1, .25, 1.9)], .44, seed=30 + s)
    if nah():
        f = a.fest; a += risse_auf(f, (.30, .25, 1), [[(1.2, 8.9), (.7, 8.2), (.9, 7.6), (.5, 7.1)], [(-.6, 8.8), (-.9, 8.1), (-.5, 7.5)]], .085, 6, .012, .12) + risse_auf(f, (0, 0, 1), [[(3.6, 4.9), (3.9, 3.9), (3.6, 2.8), (3.8, 1.9)], [(-3.9, 4.4), (-3.6, 3.4), (-3.9, 2.4), (-3.5, 1.4)]], .085, 8, .012, .12)
    g = rng(12)
    for i in range(je(voll=8, pc=8, q=6, pcf=2, qf=2)): s = -1 if i % 2 else 1; a += saeule(g.uniform(.4, 1.6), g.uniform(.35, .55), 6, 200 + i, kopf='bruch', y0=-.2).t(s * g.uniform(4.2, 5.2), 0, g.uniform(-1.6, 1.4))


@modell('Gebeinhaufen', 'Gebeinhaufen', GB, stufen=2, ao=.3, note='Berg aus gehörnten Schädeln, Knochen und zerbrochenen Klingen, dazwischen glimmt es. 3,6 × 2,8 m, 2,3 m hoch.')
def gebeinhaufen(a):
    g = rng(5); n = je(voll=30, pc=18, q=10, pcf=7, qf=6); k = je(voll=10, pc=6, q=3, pcf=2, qf=2); T, R = np.meshgrid(np.linspace(0, TAU, n + 1), np.linspace(0, 1, k + 1), indexing='ij'); x, z = np.cos(T) * R * 1.75, np.sin(T) * R * 1.35; f = lambda r: 1.05 * (1 - np.clip(r, 0, 1) ** 1.4) - .04
    P = np.stack([x, f(R), z], -1); P[..., 1] += .12 * rauschen(P.reshape(-1, 3), 1.6, 3, 2).reshape(x.shape) * (1 - R ** 4); P[-1] = P[0]; F = gitter(n + 1, k + 1); q = P.reshape(-1, 3); N = normalen(q, F); N *= np.sign(N[:, 1].sum()) or 1; m, _ = feldnetz(q, N, F, 'erde', sk('erde', .5), np.zeros((len(q), 1))); a += richten(m.f('#6a5450'))
    def kopf(s, tr): m = skulptur('schaedel', _menschlich(), (-0.24, -0.04, -0.28), (0.24, 0.50, 0.30), 0.0058, tr, 'knochen', lambda P, N: rampe(KNOCHEN, np.clip(.50 + .34 * N[:, 1] + .8 * (P[:, 1] - .24) + .16 * rauschen(P, 9, 4, 2), 0, 1)), mat='atlas', b=.24 * je(voll=1, pc=1.6, q=3)); return m
    KT = dict(voll=6000, pc=1000, q=280, pcf=70, qf=50)
    for i in range(je(voll=15, pc=15, q=11, pcf=7, qf=6)):
        r = 0 if i == 0 else .40 if i < 5 else .80; w = i * TAU / 4 + .5 if i < 5 else (i - 5) * TAU / (je(voll=10, pc=10, q=6, pcf=2, qf=1)) + .1; s = 2.7 if i == 0 else g.uniform(1.7, 2.3) if i < 5 else g.uniform(1.5, 2.1); p = (np.cos(w) * r * 1.65, f(r) - .16 * s * .5, np.sin(w) * r * 1.25); m = kopf(s, KT)
        for t in (-1, 1): m = m + horn([(t * .112, .395, -.01), (t * .20, .44, -.04), (t * .30, .48, .0), (t * .30, .62, .05)], .045, HORN, voll_(je(voll=12, pc=7, q=4, pcf=3, qf=3)), seg=je(voll=6, pc=4, q=2, pcf=1, qf=1)) + kugel(.034, voll_(je(voll=10, pc=6, q=4, pcf=3, qf=3)), 'weiss', '#ff8a24').stoff('gluehen').t(t * .075, .236, .115)
        a += m.s_(s, s, s).r(g.uniform(-18, 6), 90 - np.degrees(w) + g.uniform(-35, 35) if i else 0, g.uniform(-16, 16)).t(*p)
    for i in range(je(voll=16, pc=16, q=8, pcf=0, qf=0)):   # lange Knochen
        w = g.uniform(0, TAU); r = g.uniform(.35, .98); p = A3(np.cos(w) * r * 1.65, f(r) + .06, np.sin(w) * r * 1.25); d = norm(A3(np.cos(w + 1.2 + g.uniform(-.6, .6)), g.uniform(-.25, .35), np.sin(w + 1.2))); l = g.uniform(.35, .62); a += rohr([p - d * l, p - d * l * .82, p - d * l * .5, p + d * l * .5, p + d * l * .82, p + d * l], lambda t: .058 * (1 + .75 * abs(2 * t - 1) ** 5), voll_(je(voll=10, pc=6, q=4)), 'knochen', BEIN, .1, skal=.4)
    for i, (x, z, w, n_, l) in enumerate([(-.75, .35, 24, -14, 2.0), (.95, -.25, -28, 10, 1.8), (.25, -.75, -10, -24, 2.2)][:je(voll=3, pc=3, q=2, pcf=2, qf=1)]):   # Klingen
        k = platte_(sg.Polygon([(-.11, 0), (.11, 0), (.13, l * .45), (.10, l * .62), (.0, l * .60 if i == 1 else l * .80), (-.12, l * .52)]), .04, '#8a8492', 'eisen', .6, 'vhr', .5).stoff('glanz').r(0, 0, 180).t(0, l * .62, 0) + schiene(.56, .09, .11, AU, 'metall').t(0, l * .62, 0) + rohr([(0, l * .62, 0), (0, l * .62 + .42, 0)], .045, voll_(je(voll=10, pc=6, q=4, pcf=3, qf=3)), 'leder', '#7a3a24') + kugel(.075, voll_(je(voll=10, pc=6, q=4, pcf=3, qf=3)), 'metall', AU, 1).stoff('glanz').t(0, l * .62 + .46, 0); a += k.r(n_, 20 * i, w).t(x, .45, z)
    if nah():
        for i in range(4): w = i * 1.7 + .6; a += kugel(.16, voll_(8), 'lava', None).stoff('lava').s_(1.3, .5, 1).t(np.cos(w) * .95, f(.62) + .05, np.sin(w) * .75)
        funken(a, 0, 1.2, 0, 1.8, 5, .02, .8, 7, 3)
    a.licht.append((0, 1.0, 1.4))

"""Bauten im und am Baum: hohler Riesenbaum (begehbar), Baumhaus mit Treppe, Hängebrücke, Schaukel. Das Laub setzt der Lader auf (laubwerk.js, Einträge KRONEN)."""
from kern import *
RI = '#b07c54'; RI_D = '#7c5238'


def rindenrohr(R0, R1, H, seed, tor, ny=30, nw=60, wurzeln=9, wh=1.25, innen=False, drall=.5, c=RI):
    """Stammhülle als Netz über (Winkel, Höhe) mit Wurzelanlauf, Furchen und Astlöchern; tor(w, y) schneidet Öffnungen frei."""
    g = rng(seed); ph = g.uniform(0, TAU, 8); nw, ny = je(voll=nw * 2, pc=nw, q=int(nw * (.9 if innen else .5)), pcf=16, qf=11), je(voll=ny * 2, pc=ny, q=int(ny * (.9 if innen else .42)), pcf=6, qf=4); w = np.linspace(0, TAU, nw + 1); y = np.linspace(-.25, H, ny + 1) if innen else np.r_[-.25, 0, H * np.linspace(0, 1, ny)[1:] ** 1.25]; W, Y = np.meshgrid(w, y, indexing='ij')
    def rad_(W, Y):
        q = np.clip(Y / H, 0, 1); r = R0 + (R1 - R0) * q ** .72
        if innen: return r * (1 + .025 * np.sin(5 * W + ph[0] + 3 * q) + .015 * np.sin(11 * W + ph[1] - 5 * q))
        k = np.exp(-np.maximum(Y, 0) / wh); la = np.clip(np.cos(wurzeln * W / 1.0 + ph[2] + .7 * np.sin(2 * W + ph[3])), -.35, 1); r = r * (1 + .62 * k * (.42 + .58 * la)); Z = W + drall * q
        return r * (1 + .040 * np.sin(13 * Z + ph[4] + 1.5 * np.sin(4 * q + ph[5])) + .028 * np.sin(23 * Z + ph[6] - 2 * q) + .030 * np.sin(5 * Z + ph[7] + 5 * q))
    R = rad_(W, Y); P = np.stack([np.sin(W) * R, Y, np.cos(W) * R], -1).reshape(-1, 3); n = ny + 1; i = (np.arange(nw)[:, None] * n + np.arange(ny)[None]).ravel(); F = np.r_[np.stack([i, i + n, i + n + 1], 1), np.stack([i, i + n + 1, i + 1], 1)]
    if innen: F = F[:, ::-1]
    m_ = P[F].mean(1); wm = np.arctan2(m_[:, 0], m_[:, 2]); auf = np.array([tor(a, b) for a, b in zip(wm, m_[:, 1])]) if tor else np.zeros(len(F), bool); F = F[~auf]
    N = normalen(P, F); N = N.reshape(nw + 1, n, 3); N[0] = N[-1] = norm(N[0] + N[-1]); N = N.reshape(-1, 3); um = np.r_[0, np.cumsum(np.full(nw, TAU * R0 / nw))]
    fu = 1 - .0 * R; C = np.tile(lin(c), (len(P), 1)); f = (.80 + .30 * np.clip(np.sin(13 * (W + drall * Y / H) + ph[4]) * .5 + .5, 0, 1)) if not innen else np.full(W.shape, .95); C = C * f.reshape(-1, 1)
    if not innen: mo = np.clip(rauschen(P * [1, .7, 1], .55, seed, 3) * 1.6 + .10 - .20 * P[:, 1] / H, 0, 1)[:, None] * .85; C = C * (1 - mo) + lin('#7ea83c') * mo * (.75 + .5 * f.reshape(-1, 1) - .35)
    return M(P, N, uv('rinde', Y.ravel(), um[:, None].repeat(n, 1).ravel(), 0, .55 if not innen else .4), np.clip(C, 0, 1), None, F), rad_


def ast(P, R, seed=1, c=RI): return stamm(P, R, je(voll=16, pc=12, q=7, pcf=5, qf=4), 'rinde', c, rille=.05, seg=5, zu=True, seed=seed, mat='atlas', dunkel=.95)


def pilzhut(r, c='#ff8a50', seed=1, tupfen=5):
    """Kleiner Baumpilz (halbe Scheibe), Rückseite bei z = 0."""
    m = dreh(spline([(0, r * .30), (r * .55, r * .24), (r, 0), (r * .85, -r * .07), (0, -r * .02)], je(voll=4, pc=2, q=1, pcf=1, qf=1)), nq(je(voll=26, pc=14, q=8, pcf=5, qf=4)), 'pilz', c, hart=170, laengs=False); y = np.clip(m.P[:, 1:2] / (r * .3), -.2, 1); m.C = np.clip(lin(c) * (.75 + .35 * y), 0, 1); m.C = np.where(m.P[:, 1:2] < .001, lin('#ffe8c4'), m.C)
    return m


def farnwedel(p, d, l, seed=1):
    """Farnwedel an p nach außen d."""
    g = rng(seed); p, d = A3(*p), norm(A3(*d)); n = je(voll=18, pc=11, q=6); A = np.array([p + d * l * t + A3(0, 1, 0) * l * (.62 * t - .85 * t ** 2) for t in np.linspace(0, 1, 6)]); s = norm(np.cross(d, [0, 1., 0])); t = np.linspace(.12, .98, n); q = np.stack([np.interp(t, np.linspace(0, 1, 6), A[:, k]) for k in range(3)], 1); Q = np.r_[q, q]; L = norm(np.r_[s + d * .45 + 0 * q, -s + d * .45 + 0 * q]); la = l * .34 * np.sin(np.pi * np.clip(t * .82 + .16, 0, 1)); m = blaetter(Q, L, np.tile([0, 1., 0], (2 * n, 1)), np.r_[la, la], l / n * 1.35, rampe(['#2c6a26', '#5c9c30', '#a2d048'], np.r_[t, t]), 'lanze', je(voll=2, pc=1, pcm=0), 'blatt', 'gras', .5, g)
    return m + stiel([A[0], A[2], A[4], A[5]], .012, .004)


# ================================================================ Riesenbaum
@modell('Riesenbaum', 'Hohler Riesenbaum', G, stufen=2, ao=.9, note='Uralter hohler Baum mit Tür und runden Fenstern im Stamm, Wendelstufen außen zu einem Ausguck, Laternen, Baumpilze, Türchen für Wichtel; innen Stube mit Bank, Tisch, Regalen, leuchtenden Pilzen. Begehbar, Eingang 1,5 × 2,4 m bei +z, Innenraum 3,8 m breit, Boden 0,10 m. Krone setzt der Lader auf')
def riesenbaum(a):
    g = rng(8100); H = 8.4; T = lambda w, y: abs(w) < np.arcsin(min(.95, .78 * np.sqrt(max(0, 1 - max(0, (y - 1.55) / .85) ** 2)) / 2.7)) * 1.0 and y < 2.40
    fe = [(-1.35, 1.9, .34), (1.45, 2.05, .34), (2.9, 1.95, .36)]; lo = lambda w, y: T(w, y) or any(np.hypot((np.arctan2(np.sin(w - fw), np.cos(w - fw))) * 2.35, y - fy) < fr for fw, fy, fr in fe)
    m, rf = rindenrohr(2.55, 1.35, H, 8101, lo, je(voll=30, pc=30, q=30), 66, 9); a += m; RA = lambda w, y: float(rf(np.array(w % TAU), np.array(y)))
    if nah():
        li = lambda w, y: T(w, y) or any(np.hypot((np.arctan2(np.sin(w - fw), np.cos(w - fw))) * 1.72, y - fy) < fr * 1.42 for fw, fy, fr in fe); i, ri = rindenrohr(1.98, 1.55, 3.7, 8102, li, 14, 40, innen=True, c='#d8a878'); a += i; a += dreh([(1.70, 3.55), (1.1, 3.95), (0, 4.1)], nq(je(voll=40, pc=26, q=14)), 'rinde', '#a87850', laengs=False, skal=.5) if False else _kuppel(1.62, 3.6, .55)
        # Laibung der Tür und Rahmen aus dicker Wurzel
        P = [(-.80, 0), (-.80, 1.55)] + [(np.cos(t) * .80, 1.55 + np.sin(t) * .86) for t in np.linspace(np.pi - .3, .3, je(voll=9, pc=7, q=4))] + [(.80, 1.55), (.80, 0)]; za = lambda x, y: RA(np.arctan2(x, 2.6), max(0.05, y)) * np.cos(np.arctan2(x, 2.6))
        a += rohr(spline([(x * 1.03, y, za(x, y) + .02) for x, y in P], 3), lambda t: .15 + .05 * np.sin(t * 17), nq(je(voll=12, pc=8, q=6)), 'rinde', '#94643f', skal=.5)
        Q = np.array(P); n = len(Q); V = np.r_[np.c_[Q[:, 0], Q[:, 1], [za(x, y) + .02 for x, y in Q]], np.c_[Q[:, 0], Q[:, 1], np.full(n, 1.75)]]; F = np.array([[[i, i + 1, n + i], [i + 1, n + i + 1, n + i]] for i in range(n - 1)]).reshape(-1, 3); a += _innen(V, F, uv('rinde', np.r_[np.arange(n), np.arange(n)] * .4, np.r_[np.zeros(n), np.ones(n)], 0, .5), '#a87850', A3(0, 1.2, 2.2))
        for fw, fy, fr in fe:   # runde Fenster: Laibungsring und Sprossen
            r_ = RA(fw, fy); K = Samm(); tf = r_ - 1.72; K += rohr([(np.cos(t) * fr * 1.05, np.sin(t) * fr * 1.05, .02) for t in np.linspace(0, TAU, je(voll=25, pc=17, q=10))[:-1]], .085, nq(je(voll=10, pc=7, q=5)), 'eiche', HELL, geschlossen=True)
            k = je(voll=24, pc=16, q=9); K += schein(beide(dreh([(0, 0), (fr * 1.02, 0)], nq(k), 'weiss', '#ffffff', hart=180, laengs=False).r(90, 0, 0), 1.), '#ffe0a0').t(0, 0, -.20) + holz((-fr, 0, -.14), (fr, 0, -.14), .05, .05, MITTEL) + holz((0, -fr, -.14), (0, fr, -.14), .05, .05, MITTEL)
            w = np.linspace(0, TAU, k + 1); V = np.r_[np.c_[np.cos(w) * fr * 1.04, np.sin(w) * fr * 1.04, np.zeros(k + 1)], np.c_[np.cos(w) * fr * 1.04, np.sin(w) * fr * 1.04, np.full(k + 1, -tf)], np.c_[np.cos(w) * fr * je(voll=1.85, pc=1.85, q=2.12), np.sin(w) * fr * je(voll=1.85, pc=1.85, q=2.12), 0 * w]]; V[k + 1:, 2] = np.sqrt(1.66 ** 2 - V[k + 1:, 0] ** 2) - r_ + .05; F = np.array([[[i, i + 1, k + 1 + i], [i + 1, k + 2 + i, k + 1 + i]] for i in range(k)]).reshape(-1, 3)
            K += _innen(V, F, uv('rinde', np.r_[w, w, w] * fr, np.r_[0 * w, 0 * w + tf, 0 * w], 0, .4), '#a87850', A3(0, 0, -tf / 2)) + _innen(V, F + k + 1, uv('eiche', np.r_[w, w, w] * fr, np.r_[0 * w, 0 * w, 0 * w + .3], 0, .6), MITTEL, A3(0, 0, -3.)); a += K.fest.r(0, np.degrees(fw), 0).t(np.sin(fw) * (r_ - .05), fy, np.cos(fw) * (r_ - .05))
        t = tuer(1.38, 1.55, ROT, .80, n=5); a += t.r(0, -112, 0).t(-.70, .08, za(-.7, 1.) + .02)
    # Äste nach oben, tragen die Krone
    AE = [((0, 7.6, 0), (.35, 10.2, .1), (.2, 12.6, -.2), .95), ((.5, 6.6, .3), (2.6, 8.6, 1.3), (4.4, 10.4, 2.3), .62), ((-.5, 6.9, .2), (-2.5, 8.7, 1.6), (-4.2, 10.6, 2.6), .60), ((-.4, 6.5, -.5), (-2.4, 8.3, -2.0), (-3.7, 10.3, -3.3), .58), ((.4, 6.9, -.5), (2.2, 8.9, -2.2), (3.5, 10.8, -3.6), .56)]
    for i, (p, q, r, d) in enumerate(AE): a += ast([p, ((A3(*p) + A3(*q)) / 2 + A3(0, .25, 0)), q, r], [d * 1.25, d, d * .66, d * .30], 8110 + i)
    if S.art not in ('qf',): a += ast([(1.0, 5.6, .9), (2.2, 6.4, 2.0), (3.4, 6.6, 3.0), (4.4, 7.3, 3.4)], [.40, .30, .20, .08], 8120)
    # Wendelstufen: rechts herum bis zum Ausguck auf 4,6 m
    ns = je(voll=22, pc=22, q=14, pcf=7, qf=5); w0, w1 = .75, .75 + TAU * .78; yA = 4.55; g_ = []
    for i in range(ns):
        q = (i + 1) / ns; w = w0 + (w1 - w0) * q; y = yA * q; r = RA(w, max(.5, y)); l = 1.15; a += quader(.52, .09, l, 'eiche', .018 if pc_() else 0, 2, DIELE[i % 4], bs=1).t(0, 0, r - .10 + l / 2).r(0, np.degrees(w), 0).t(0, y, 0); g_.append((np.sin(w) * (r + l - .22), y, np.cos(w) * (r + l - .22)))
        if nah(): a += holz((0, -.45, r - .12), (0, -.05, r + l * .62), .10, .10, MITTEL, n=(1, 0, 0)).r(0, np.degrees(w), 0).t(0, y, 0)
    if nah():
        for i in range(0, ns, je(voll=2, pc=2, q=2)): x, y, z = g_[i]; a += holz((x, y - .02, z), (x, y + .92, z), .07, .07, HELL)
        a += rohr(spline([A3(*p) + [0, .90, 0] for p in g_[::2]], 3), .035, nq(je(voll=8, pc=6, q=4)), 'seil', '#ffeab8') + rohr(spline([A3(*p) + [0, .48, 0] for p in g_[::2]], 2), .020, nq(5), 'seil', '#ffeab8')
    # Ausguck: Plattform über dem Eingang mit Geländer und kleinem Dach
    wa = w1 + .42; ra = RA(wa, yA); pl = Samm(); b = 1.9; tf = 1.75
    pl += dielen(b * 1.25, tf + .7, 9, 0., seed=8130) if not fern() else quader(b * 1.25, .08, tf + .7, 'eiche', 0, 0, HELL)
    for x in (-.9, .9): pl += holz((x, -.10, -tf / 2 - .3), (x, -.10, tf / 2 + .35), .13, .14, DUNKEL, n=(1, 0, 0)) + holz((x * .9, -1.35, -tf / 2 - .25), (x, -.15, tf / 2), .13, .13, MITTEL, n=(1, 0, 0))
    for x, z in ((-1.1, tf / 2 + .26), (0, tf / 2 + .26), (1.1, tf / 2 + .26), (1.1, -.1), (-1.1, .62)): pl += holz((x, -.05, z), (x, .98 if x != 0 or z < 1 else .98, z), .10, .10, HELL)
    if nah():
        for y in (.50, .95): pl += holz((-1.1, y, tf / 2 + .26), (1.1, y, tf / 2 + .26), .08, .07, HELL) + holz((1.1, y, -.6), (1.1, y, tf / 2 + .26), .07, .07, HELL, n=(1, 0, 0))
        fr = rohr([(0, 0, -.26), (0, 0, .30)], lambda t: .045 + .018 * (t > .55), nq(je(voll=14, pc=10, q=7)), 'metall', GOLD, 1.) + dreh([(.075, 0), (.075, .05), (.055, .05)], nq(12), 'metall', EI2, .7).r(90, 0, 0).t(0, 0, .28); pl.teil(fr.r(-12, 0, 0).t(.55, 1.30, tf / 2 + .10), (.55, 1.25, tf / 2 + .1), pendelt(16, 1, (0, 1, 0))); pl += holz((.55, .0, tf / 2 + .1), (.55, 1.24, tf / 2 + .1), .05, .05, DUNKEL)
    pl.nach(a, np.sin(wa) * (ra + tf / 2 + .05), yA + .02, np.cos(wa) * (ra + tf / 2 + .05), np.degrees(wa))
    # Laternen an Ästchen, Baumpilze, Wichteltür, Farne, Efeu
    if nah():
        for i, (w, y) in enumerate(((.62, 2.55), (-.62, 2.55), (2.2, 3.4), (-1.9, 3.1))):
            r = RA(w, y); d = A3(np.sin(w), 0, np.cos(w)); p, q = d * (r - .05) + [0, y + .25, 0], d * (r + .62) + [0, y + .38, 0]; a += stamm([p, (p + q) / 2 + [0, .08, 0], q], [.07, .05, .035], 8, 'rinde', RI, rille=0, seg=2, zu=True, mat='atlas', dunkel=1.); c = (TUERKIS, ROT, GELB, GRUEN)[i]; o = q + [0, -.06, 0]; a.teil(lampion(.17, c).t(*o), tuple(o), pendelt(4, 3, (np.cos(w), 0, -np.sin(w)), ph=i * .27)); a.licht.append(tuple(o - [0, .2, 0]))
        for i in range(je(voll=15, pc=12, q=6)): w = g.uniform(-2.8, -.8) if i % 2 else g.uniform(2.6, 3.6); y = .7 + .32 * (i % 7) + g.uniform(-.1, .1); r = RA(w, y); a += pilzhut(g.uniform(.14, .30), ['#ff8a50', '#f8b850', '#ff9a78'][i % 3], i).r(0, np.degrees(w), 0).t(np.sin(w) * (r - .02), y, np.cos(w) * (r - .02))
        w = -.98; r = RA(w, .4); wt = tuer(.34, .42, TUERKIS, .17, n=3).t(-.17, 0, 0) + rohr([(-.20, 0, .02), (-.20, .42, .02)] + [(np.cos(t) * .20, .42 + np.sin(t) * .20, .02) for t in np.linspace(2.8, .35, 5)] + [(.20, .42, .02), (.20, 0, .02)], .035, 6, 'eiche', HELL); a += wt.r(0, np.degrees(w), 0).t(np.sin(w) * (r + .03), .02, np.cos(w) * (r + .03))
        for i, (w0_, y0) in enumerate(((-2.3, 0.), (2.35, 0.), (-.3, 3.2))): Q = [(np.sin(w0_ + .10 * k * (-1) ** i) * (RA(w0_ + .10 * k * (-1) ** i, y0 + .6 * k + .1) + .02), y0 + .6 * k + .1, np.cos(w0_ + .10 * k * (-1) ** i) * (RA(w0_ + .10 * k * (-1) ** i, y0 + .6 * k + .1) + .02)) for k in range(6 if i < 2 else 4)]; a += efeu(Q, 130, 8150 + i, .17, .15, normale=(np.sin(w0_), 0, np.cos(w0_)), streu=.34)
        for i in range(je(voll=12, pc=10, q=5)): w = g.uniform(.55, TAU - .55); r = RA(w, .05) + .12; d = A3(np.sin(w), 0, np.cos(w)); K = sum((farnwedel(d * r, (np.sin(w + k), 0, np.cos(w + k)), g.uniform(.5, .8), i * 5 + j) for j, k in enumerate((-.9, -.3, .3, .9)[:je(voll=4, pc=4, q=3)])), M()); a.wiege(K, tuple(d * r), 2., 3 + i % 2, (np.cos(w), 0, -np.sin(w)), i * .13 % 1)
        grasring(a, 12, 3.4, 4.2, 8160, .40, 12)
        # Stube
        a += dreh([(1.98, .10), (1.3, .10), (.7, .10), (0, .10)], nq(je(voll=40, pc=26, q=14)), 'eiche', '#e8bc90', laengs=False, skal=.4) if False else _ringboden(1.98, .10); a += dreh([(1.05, .11), (1.05, .125), (.70, .13), (0, .13)][::1], nq(je(voll=36, pc=24, q=13)), 'samt', None, laengs=False, hart=180) if False else _teppich(1.0, .115)
        x, z = -.95, -.95; a += dreh([(.10, .1), (.07, .3), (.09, .62), (.26, .70)], nq(je(voll=14, pc=10, q=6)), 'eiche', MITTEL, hart=50).t(x, 0, z) + dreh([(0, .74), (.50, .74), (.50, .69), (0, .69)][::-1], nq(je(voll=30, pc=18, q=10)), 'eiche', HELL, hart=30, laengs=False).t(x, 0, z); kerze(a, x - .12, .74, z - .10, .16, .03, '#fffaf0', .10, 3); a += krug(.07, .15, ROT).t(x + .22, .74, z + .05) + laib(.10, 2).t(x + .02, .79, z + .24)
        for w in (2.25, 1.35): d = A3(np.sin(w), 0, np.cos(w)); a += quader(1.05, .06, .42, 'eiche', .012 if pc_() else 0, 0, HELL).t(0, .50, 1.52).r(0, np.degrees(w), 0) + sum((quader(.07, .42, .36, 'eiche', 0, 1, MITTEL).t(s * .42, .28, 1.52).r(0, np.degrees(w), 0) for s in (-1, 1)), M()) + kissen(.40, .38, .10, 'samt', [TUERKIS, ROT][w > 2], je(voll=18, pc=10, q=6)).r(-90, 0, 0).t(.2, .58, 1.52).r(0, np.degrees(w), 0)
        for j, y in enumerate((1.25, 1.75, 2.25)):   # Regale mit Fläschchen und Büchern
            w = np.pi + .62; K = quader(1.0, .045, .26, 'eiche', .008 if pc_() else 0, 0, HELL).t(0, y, 1.62)
            for i in range(je(voll=6, pc=6, q=4)): x_ = -.40 + .16 * i; K = K + (quader(.05, .20 + .03 * (i % 3), .15, 'leder', .006 if S.art == 'voll' else 0, 1, [ROT, TUERKIS, GELB, WEIN_][(i + j) % 4]).t(x_, y + .135, 1.62) if (i + j) % 3 else krug(.05, .15, [TUERKIS, GRUEN, ROT][i % 3], henkel=False).t(x_, y + .02, 1.62))
            a += K.r(0, np.degrees(w), 0)
        for i in range(je(voll=9, pc=7, q=4)):   # leuchtende Pilze an der Innenwand
            w = -.75 - .20 * i; y = 2.75 + .22 * np.sin(i * 2.1); r = float(ri(np.array(w % TAU), np.array(y))) - .02; k = dreh(spline([(0, .10), (.07, .07), (.10, 0), (.05, -.01), (0, -.01)], 2), nq(je(voll=14, pc=9, q=6)), 'weiss', '#8ff6ff', hart=170).stoff('aqua'); a.teil(k.r(0, 0, 0).t(np.sin(w) * r, y, np.cos(w) * r), (np.sin(w) * r, y, np.cos(w) * r), pulst(.10, 2, ph=i * .17 % 1)); a.licht.append((np.sin(w) * r * .9, y, np.cos(w) * r * .9))
        a.teil(lampion(.22, GELB).t(0, 3.75, 0) + rohr([(0, 3.7, 0), (0, 4.05, 0)], .008, 5, 'seil', '#ffeab8'), (0, 4.0, 0), pendelt(3, 2, (1, 0, .4))); a.licht.append((0, 3.4, 0))
        for i in range(je(voll=10, pc=8, q=4)): w, r, y = i * 2.4, 2.8 + 1.2 * (i % 3) / 2, 1.2 + .55 * (i % 6); a.teil(kugel(.022, nq(5), 'weiss', '#fff4a0').stoff('gruen').t(np.cos(w) * r, y, np.sin(w) * r), (np.cos(w) * r * .8, y, np.sin(w) * r * .8), dreht((-1) ** i, bob=.25, bob_c=2 + i % 3, ph=i * .1))


def _kuppel(r, y, h, c='#8c5c3c'):
    m = dreh([(r * 1.08, y - .12), (r * .92, y + h * .45), (r * .55, y + h * .85), (0, y + h)], nq(je(voll=30, pc=20, q=11)), 'rinde', c, laengs=False, skal=.5, hart=170); f = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]])
    k = f[:, 1] > 0; m.F[k] = m.F[k][:, ::-1]; m.N = np.where((m.N[:, 1] > 0)[:, None], -m.N, m.N); return m


def _innen(P, F, U, c, ziel):
    """Dreiecke mit eigener Normale, Vorderseite zum Punkt ziel."""
    Q = P[F].reshape(-1, 3); f = np.cross(Q[1::3] - Q[::3], Q[2::3] - Q[::3]); f = norm(f); mi = Q.reshape(-1, 3, 3).mean(1); um = ((ziel - mi) * f).sum(1) < 0; I = np.arange(len(Q)).reshape(-1, 3); I[um] = I[um][:, ::-1]; f[um] *= -1; return M(Q, np.repeat(f, 3, 0), U[F.ravel()], np.tile(lin(c), (len(Q), 1)), None, I)


def _ringboden(r, y, n=9, c=DIELE):
    """Runder Dielenboden: Bretter quer, am Rand passend abgeschnitten."""
    n = je(voll=n * 2, pc=n + 4, q=n - 2, pcf=3, qf=2); m = M(); b = 2 * r / n
    for i in range(n):
        x0, x1 = -r + b * i, -r + b * (i + 1); K = sg.box(x0 + .004, -r, x1 - .004, r).intersection(sg.Point(0, 0).buffer(r, 12))
        if K.geom_type == 'Polygon' and K.area > .01: q = platte_(K, .05, c[i * 3 % len(c)], 'eiche'); P = q.P.copy(); q.P = np.stack([P[:, 0], y + P[:, 2] - .025, P[:, 1]], 1); q.N = np.stack([q.N[:, 0], q.N[:, 2], q.N[:, 1]], 1); q.U = uv('eiche', P[:, 1], P[:, 0] - x0, .17 * i, 1.); q.F = q.F[:, ::-1]; m = m + q
    return m


def _teppich(r, y, F=('#c03848', '#f8d890', '#3694ae', '#f8d890', '#c03848')):
    m = M(); g_ = np.linspace(0, 1, len(F) + 1)
    for i, c in enumerate(F): m = m + _ringscheibe(r * g_[i], r * g_[i + 1], y + .001 * i, 'samt', c)
    return m


def _ringscheibe(r0, r1, y, stoff, c, n=None, skal=.4):
    n = n or je(voll=40, pc=26, q=13, pcf=8, qf=6); w = np.linspace(0, TAU, n + 1); co, si = np.cos(w), np.sin(w); P = np.r_[np.c_[co * r0, np.full(n + 1, y), si * r0], np.c_[co * r1, np.full(n + 1, y), si * r1]]; i = np.arange(n); k = n + 1; F = np.r_[np.stack([i, i + k + 1, i + k], 1), np.stack([i, i + 1, i + k + 1], 1)] if r0 > 1e-6 else np.stack([i, i + k + 1, i + k], 1)
    return M(P, np.tile([0, 1., 0], (2 * k, 1)), uv(stoff, np.r_[w * r1, w * r1], np.r_[np.full(k, 0), np.full(k, r1 - r0)], 0, skal), np.tile(lin(c), (2 * k, 1)), None, F)


def _stamm_mit_wurzeln(a, x, z, r0, r1, h, seed, wh=.7):
    m, rf = rindenrohr(r0, r1, h, seed, None, 16, 30, 6, wh); a += m.t(x, 0, z); return lambda w, y: float(rf(np.array(w % TAU), np.array(y)))


def _gelaender(a, P, h=.95, luecken=(), abst=1.2, seil=False):
    """Geländer entlang des Zugs P (Punkte auf dem Boden): Pfosten, zwei Holme, Kreuzchen."""
    for i, (p, q) in enumerate(zip(P[:-1], P[1:])):
        if i in luecken: continue
        p, q = A3(*p), A3(*q); L = np.linalg.norm(q - p); n = max(1, int(round(L / abst))) if nah() else 1
        for k in range(n + 1): o = p + (q - p) * k / n; a += holz(o, o + [0, h + .06, 0], .09, .09, HELL, n=(0, 0, 1))
        a += holz(p + [0, h, 0], q + [0, h, 0], .09, .06, HELL)
        if nah():
            a += holz(p + [0, h * .5, 0], q + [0, h * .5, 0], .06, .045, MITTEL)
            for k in range(n): u, v = p + (q - p) * (k + .08) / n, p + (q - p) * (k + .92) / n; a += holz(u + [0, .08, 0], v + [0, h * .47, 0], .045, .035, MITTEL) + holz(v + [0, .08, 0], u + [0, h * .47, 0], .045, .035, MITTEL)


def _treppe(a, x, z0, y, n=14, b=1.05, lauf=.29, dr=0, gel=(-1, 1)):
    """Gerade Holztreppe: oben an (x, y, z0), läuft nach +z hinab; Wangen, Stufen, Handlauf."""
    K = Samm(); n_ = je(voll=n, pc=n, q=n, pcf=5, qf=4); h = y / n; L = n * lauf
    for i in range(n_): t = (i + .5) / n_; K += quader(b, .055, lauf * n / n_ * .92, 'eiche', .012 if pc_() else 0, 0, DIELE[i % 4], bs=1).t(0, y - y * (i + 1) / (n_ + 0) + (0 if n_ == n else y / n_ * .5), L * t)
    for s in (-1, 1): K += holz((s * (b / 2 + .03), y - .20, -.05), (s * (b / 2 + .03), -.10, L - .12), .22, .06, MITTEL, n=(1, 0, 0))
    for s in gel if nah() else ():
        for q in (.04, .5, .97): K += holz((s * (b / 2 + .05), y * (1 - q) - .12, L * q), (s * (b / 2 + .05), y * (1 - q) + .86, L * q), .08, .08, HELL)
        K += holz((s * (b / 2 + .05), y + .86 - y * .02, L * .02), (s * (b / 2 + .05), .86 + .02, L * .99), .08, .07, HELL, n=(1, 0, 0)) + holz((s * (b / 2 + .05), y + .42 - y * .02, L * .02), (s * (b / 2 + .05), .44, L * .99), .05, .045, MITTEL, n=(1, 0, 0))
    K.nach(a, x, 0, z0, dr)


# ================================================================ Baumhaus
@modell('Baumhaus', 'Baumhaus', G, stufen=2, ao=.8, note='Bretterhäuschen mit Strohdach auf einer Plattform am Stamm, breite Treppe, Geländer, schwingende Schaukel darunter, Korbaufzug, Wimpel, Lampions; innen Hängematte, Regal, Fensterplatz. Begehbar, Plattform 5,4 × 4,8 m auf y = 3,40, Treppe bei x = 1,9 von z = 6,5 herauf. Krone setzt der Lader auf')
def baumhaus(a):
    g = rng(8300); Y = 3.40; x0, x1, z0, z1 = -2.7, 2.7, -2.3, 2.5; xs, zs = 1.55, -1.15
    RA = _stamm_mit_wurzeln(a, xs, zs, .78, .46, 7.2, 8301)
    for i, (q, r, d) in enumerate((((1.9, 8.4, -1.1), (2.2, 10.0, -.9), .40), ((3.2, 7.6, -.2), (4.6, 9.0, .8), .30), ((.2, 7.9, -2.6), (-1.0, 9.2, -3.8), .30), ((.3, 8.1, .1), (-1.0, 9.8, 1.1), .28))): a += ast([(xs, 6.4 + .15 * i, zs), q, r], [.46, d, d * .45], 8310 + i)
    # Plattform mit Loch für den Stamm
    n = je(voll=26, pc=20, q=11, pcf=4, qf=3); w = (x1 - x0) / n
    for i in range(n):
        x = x0 + w * (i + .5); d = .80 ** 2 - (x - xs) ** 2; S_ = [(z0, z1)] if d <= 0 or fern() else [(z0, zs - np.sqrt(d)), (zs + np.sqrt(d), z1)]
        for p, q in S_: a += quader(w - .010, .055, q - p, 'eiche', .008 if S.art == 'voll' else 0, 2, DIELE[int(g.integers(4))], bs=1, tl=3.).t(x, Y - .028, (p + q) / 2)
    for z in (z0 + .12, -1.95 + 0, .55, z1 - .12) if nah() else (z0 + .12, z1 - .12): a += holz((x0 - .12, Y - .14, z), (x1 + .12, Y - .14, z), .18, .15, DUNKEL)
    for x in (x0 + .15, x1 - .15): a += holz((x, Y - .31, z0 - .10), (x, Y - .31, z1 + .10), .18, .16, MITTEL, n=(1, 0, 0))
    for x, z in ((x0 + .15, z0 + .2), (x0 + .15, z1 - .2), (x1 - .15, z0 + .2), (x1 - .15, z1 - .2)):
        a += stamm([(x, -.1, z), (x + .02, 1.7, z), (x, Y - .38, z)], [.16, .13, .12], je(voll=14, pc=9, q=6, pcf=5, qf=4), 'rinde', RI, rille=.05, seg=3, zu=True, mat='atlas', dunkel=.95)
        if nah():
            a += klotz((.30, .16, .30), 8320 + int(x * 10 + z), 9, GRAU[0], moos=MOOS, mh=.9).t(x, .06, z); sx, sz = -np.sign(x), -np.sign(z); a += holz((x, Y - 1.05, z), (x + sx * .75, Y - .38, z), .11, .10, MITTEL) + holz((x, Y - 1.05, z), (x, Y - .38, z + sz * .75), .11, .10, MITTEL, n=(1, 0, 0))
    _gelaender(a, [(1.32, Y, z1 - .08), (x0 + .08, Y, z1 - .08), (x0 + .08, Y, .35)]); _gelaender(a, [(2.48, Y, z1 - .08), (x1 - .08, Y, z1 - .08), (x1 - .08, Y, z0 + .08), (1.0, Y, z0 + .08)])
    _treppe(a, 1.90, z1, Y, 15, 1.10, .28)
    # Häuschen
    W, L, xc, zc = 1.62, 1.30, -.95, -.92; ye, H = 1.95, 3.45; dl, ln, gf = dachlinie(W, H, ye); H_ = Samm(); gb = lambda x: gf(x) - .06; F1 = (.52, .85, 1.18, 1.55)
    H_ += brettwand(2 * W, ye, 15, [(-1.05, 0, -.10, 1.85), F1], giebel=gb, seed=8331).t(0, 0, L) + brettwand(2 * W, ye, 13, [(-.5, .85, .5, 1.55)], giebel=gb, seed=8332).r(0, 180, 0).t(0, 0, -L)
    H_ += brettwand(2 * L, ye, 11, [(-.45, .85, .45, 1.50)], seed=8333).r(0, -90, 0).t(-W, 0, 0) + brettwand(2 * L, ye, 11, seed=8334).r(0, 90, 0).t(W, 0, 0)
    for sx in (-1, 1):
        for sz in (-1, 1): H_ += holz((sx * W, 0, sz * L), (sx * W, ye + .02, sz * L), .15, .15, DUNKEL)
        H_ += holz((sx * W, ye - .02, -L - .2), (sx * W, ye - .02, L + .2), .13, .13, DUNKEL, n=(1, 0, 0))
    for fx, fy, fz, r, b in ((.85, 1.20, L, 0, .62), (0, 1.20, -L, 180, .96), (-W, 1.18, 0, -90, .86)): H_ += (holz((-b / 2, 0, 0), (b / 2, 0, 0), .045, .045, MITTEL) + holz((0, -.36, 0), (0, .36, 0), .045, .045, MITTEL)).r(0, r, 0).t(fx, fy, fz)
    da, _ = strohdach(W, L, H, ye, 8340, .42, .42, .24); H_ += da + (dachhimmel(W, L, H, ye, .42, .42) if nah() else M())
    H_ += tuer(.93, 1.72, TUERKIS, 0, n=4).r(0, -115, 0).t(-1.05, .02, L + .02)
    if nah():
        H_ += efeu([(W + .05, .1, L * .9), (W + .06, .8, L * .6), (W + .06, 1.6, L * .5)], 80, 8341, .14, .12, normale=(1, 0, 0), streu=.26)
        # Hängematte, Regal, Teppich, Laterne, Truhe
        kn = lambda u, v: np.stack([(u - .5) * 2.7, 1.25 - .62 * np.sin(np.pi * u) + .10 * (2 * v - 1) ** 2 * np.sin(np.pi * u), -.72 + (v - .5) * .78 * np.sin(np.pi * np.clip(u, .06, .94))], -1); m = flaeche(kn, nq(je(voll=26, pc=16, q=9)), nq(je(voll=10, pc=6, q=3)), 'samt', TUERKIS, minu=9, minv=3, beid=True, skal=.4); st = np.floor(m.P[:, 0] / .22) % 2; m.C = np.where((st > 0)[:, None], lin('#fff0d0'), m.C); m = m + rohr([(-W + .05, 1.45, -.72), (-1.30, 1.18, -.72)], .014, 5, 'seil', '#ffeab8') + rohr([(W - .05, 1.45, -.72), (1.30, 1.18, -.72)], .014, 5, 'seil', '#ffeab8') + kissen(.40, .28, .10, 'samt', ROT, je(voll=16, pc=9, q=5)).r(-70, 90, 0).t(-.80, .92, -.72); H_.teil(m, (0, 1.45, -.72), pendelt(3, 2, (1, 0, 0)))
        H_ += _teppich(.62, .012).t(-.45, 0, .45); H_ += quader(.9, .04, .24, 'eiche', .008 if pc_() else 0, 0, HELL).t(.95, 1.62, -L + .16) if False else quader(.24, .04, 1.1, 'eiche', .008 if pc_() else 0, 2, HELL).t(W - .16, 1.35, .35)
        for i in range(je(voll=7, pc=6, q=4)): H_ += (quader(.16, .20 + .03 * (i % 3), .05, 'leder', 0, 1, [ROT, TUERKIS, GELB, WEIN_][i % 4]).t(W - .15, 1.48, -.05 + .10 * i) if i % 3 else krug(.05, .15, [GRUEN, ROT][i % 2], henkel=False).t(W - .15, 1.37, -.05 + .10 * i))
        H_ += kiste_(.62, .34, .42, HELL, 3).t(1.15, 0, .30) + haufen(9, .19, .16, .07, [ROT, GELB, GRUEN], 5).t(1.15, .20, .30); H_ += tisch(.7, .5, .55, HELL).t(-1.15, 0, -.1) if False else M()
        H_.teil(lampion(.15, GELB).t(-.1, ye + .55, .2) + rohr([(-.1, ye + .5, .2), (-.1, ye + 1.38, .2)], .008, 5, 'seil', '#ffeab8'), (-.1, ye + 1.38, .2), pendelt(3, 2, (1, 0, .4))); H_.licht.append((-.1, ye + .3, .2))
    H_.nach(a, xc, Y, zc)
    if nah():
        # Schaukel, Korbaufzug, Lampions, Wimpel, Fernrohr
        sx, sz = -.9, 1.3; m = quader(.62, .05, .26, 'eiche', .012 if pc_() else 0, 0, HELL).t(sx, .55, sz) + sum((rohr([(sx + s * .27, .52, sz), (sx + s * .27, Y - .22, sz)], .016, 6, 'seil', '#ffeab8') for s in (-1, 1)), M()); a += holz((sx - .6, Y - .20, sz), (sx + .6, Y - .20, sz), .14, .14, DUNKEL); a.teil(m, (sx, Y - .22, sz), pendelt(15, 3, (1, 0, 0)))
        kx = x0 - .48; a += holz((x0 + .1, Y + 2.05, 1.2), (kx - .12, Y + 2.05, 1.2), .11, .11, DUNKEL, n=(0, 1, 0)) + holz((x0 + .08, Y - .3, 1.2), (x0 + .08, Y + 2.12, 1.2), .12, .12, DUNKEL) + holz((x0 + .08, Y + 1.5, 1.2), (kx + .1, Y + 2.0, 1.2), .08, .08, MITTEL) + rad(.12, .05, 5).r(0, 90, 0).t(kx, Y + 1.94, 1.2); K = korb(.24, .24) + haufen(7, .16, .12, .055, [ROT, GELB], 7).t(0, .14, 0); a.teil(K.t(kx, Y + .30, 1.2) + rohr([(kx, Y + .80, 1.2), (kx, Y + 1.9, 1.2)], .012, 5, 'seil', '#ffeab8'), (kx, Y + 1.94, 1.2), pendelt(4, 3, (0, 0, 1)))
        for i, (x, z) in enumerate(((x0 + .08, z1 - .08), (x1 - .08, z1 - .08), (x1 - .08, .3))): a += holz((x, Y + .9, z), (x, Y + 1.75, z), .07, .07, DUNKEL) + holz((x, Y + 1.70, z), (x - .30, Y + 1.70, z), .05, .05, DUNKEL); o = (x - .26, Y + 1.66, z); a.teil(lampion(.13, [ROT, GELB, TUERKIS][i]).t(*o), o, pendelt(5, 3, (0, 0, 1), ph=i * .3)); a.licht.append((o[0], o[1] - .15, o[2]))
        wimpel(a, (x0 + .08, Y + 1.72, z1 - .06), (x1 - .08, Y + 1.72, z1 - .06), 13, .42, 8350)
        tuffs(a, [(xs + .9, 0, zs + .6), (xs - 1.0, 0, zs - .4), (x0 + .3, 0, z1 + .1), (x1 + .2, 0, z0 + .3), (.9, 0, z1 + 3.9), (2.9, 0, z1 + 3.6)], .36, 12, 8351); a += efeu([(xs + np.sin(.6) * RA(.6, .3), .1, zs + np.cos(.6) * RA(.6, .3)), (xs + np.sin(.7) * RA(.7, 1.), 1., zs + np.cos(.7) * RA(.7, 1.)), (xs + np.sin(.9) * RA(.9, 2.2), 2.2, zs + np.cos(.9) * RA(.9, 2.2))], 80, 8352, .15, .13, normale=(np.sin(.7), 0, np.cos(.7)), streu=.26)


@modell('Ausguckbaum', 'Ausguck am Baum', G, stufen=2, ao=.8, note='Runde Plattform um einen Stamm mit Strohdach, Leiter und Laternen, Gegenstück zur Hängebrücke. Begehbar, Plattform r = 2,3 m auf y = 3,40, offen nach +x und −x (je 1,3 m), Sprossenleiter bei +z. Krone setzt der Lader auf')
def ausguckbaum(a):
    Y = 3.40; R = 2.3; RA = _stamm_mit_wurzeln(a, 0, 0, .66, .40, 7.4, 8401)
    for i, (q, r, d) in enumerate((((.3, 8.6, .1), (.1, 10.2, .0), .36), ((1.6, 8.0, .7), (2.9, 9.4, 1.2), .26), ((-1.5, 7.9, -.8), (-2.8, 9.2, -1.6), .26), ((-.6, 8.2, 1.4), (-1.0, 9.6, 2.6), .24))): a += ast([(0, 6.8, 0), q, r], [.40, d, d * .45], 8410 + i)
    n = je(voll=30, pc=24, q=14, pcf=8, qf=6)   # Tortenbretter
    for i in range(n):
        w0, w1 = TAU * i / n, TAU * (i + 1) / n; w = (w0 + w1) / 2; F = sg.Polygon([(np.sin(w0) * .52, np.cos(w0) * .52), (np.sin(w1) * .52, np.cos(w1) * .52), (np.sin(w1) * R, np.cos(w1) * R), (np.sin(w0) * R, np.cos(w0) * R)]).buffer(-.004, join_style=2); q = platte_(F, .055, DIELE[i * 3 % 4], 'eiche'); P = q.P.copy(); u, v = P[:, 0] * np.sin(w) + P[:, 1] * np.cos(w), P[:, 0] * np.cos(w) - P[:, 1] * np.sin(w); q.P = np.stack([P[:, 0], Y - .028 + P[:, 2], P[:, 1]], 1); q.N = np.stack([q.N[:, 0], q.N[:, 2], q.N[:, 1]], 1); q.F = q.F[:, ::-1]; q.U = uv('eiche', u, v + .3, .13 * i, 1.); a += q
    k = 8
    for i in range(k):
        w = TAU * (i + .5) / k; d = A3(np.sin(w), 0, np.cos(w)); a += holz(d * .4 + [0, Y - .12, 0], d * (R - .05) + [0, Y - .12, 0], .13, .12, DUNKEL)
        if nah(): a += holz(d * (RA(w, Y - 1.4) - .05) + [0, Y - 1.45, 0], d * (R - .35) + [0, Y - .18, 0], .12, .11, MITTEL)
        p = d * (R - .10) + [0, Y, 0]; a += holz(p, p + [0, 2.15, 0], .10, .10, HELL) if i % 1 == 0 else M()
        v = TAU * (i + 1.5) / k; e = A3(np.sin(v), 0, np.cos(v)) * (R - .10) + [0, Y, 0]; mi = np.degrees((w + v) / 2) % 360
        if min(abs(mi - 90), abs(mi - 270), abs(mi - 0), abs(mi - 360)) > 5:
            a += holz(p + [0, .95, 0], e + [0, .95, 0], .08, .06, HELL)
            if nah(): a += holz(p + [0, .5, 0], e + [0, .5, 0], .055, .045, MITTEL) + holz(p + [0, .08, 0], e + [0, .48, 0], .045, .035, MITTEL) + holz(e + [0, .08, 0], p + [0, .48, 0], .045, .035, MITTEL)
        a += holz(p + [0, 2.12, 0], e + [0, 2.12, 0], .11, .10, DUNKEL)
    # Strohkegel mit Stammdurchlass
    r1, yT, hT = R + .55, Y + 2.02, 1.75; lg = je(voll=4, pc=4, q=2, pcf=1, qf=1); g = rng(8420)
    for j in range(lg)[::-1]:
        q0, q1 = j / lg, (j + 1) / lg + .06; r_ = lambda q: .42 + (r1 - .42) * min(q, 1.04); y_ = lambda q: yT + hT * (1 - q) ** 1.12 if q < 1 else yT - .10; P = [(r_(q0), y_(q0) + .16), (r_((q0 + q1) / 2), y_((q0 + q1) / 2) + .26), (r_(q1), y_(q1) + .20), (r_(q1) - .04, y_(q1) - .06)]; m = dreh(P, nq(je(voll=48, pc=28, q=14, pcf=8, qf=6)), 'stroh', None, hart=60, skal=.22); m.C = rampe(STROH, np.clip(.45 + .35 * rauschen(m.P, 2.4, 8421 + j, 3) + .25 * np.sin(np.arctan2(m.P[:, 0], m.P[:, 2]) * 37 + j), 0, 1)) * (.8 + .2 * np.clip(m.N[:, 1:2] + .4, 0, 1)); a += m
        zf = je(voll=130, pc=60, q=22, pcf=0, qf=0)
        if zf: w = np.linspace(0, TAU, zf + 1)[:-1]; d = np.stack([np.sin(w), 0 * w, np.cos(w)], 1); a += blaetter(d * (r_(q1) - .03) + [0, y_(q1) + .08, 0], d + [0, -1.15, 0], d * .7 + [0, .7, 0], g.uniform(.12, .24, zf), TAU * r_(q1) / zf * 1.5, rampe(STROH, g.uniform(.1, .8, zf)), 'lanze', 1, 'stroh', 'atlas', .5, g, falz=.15)
    if nah(): a += dreh([(r1 - .05, yT - .08), (.42, yT + hT - .02)], nq(je(voll=40, pc=24, q=12)), 'eiche', MITTEL, hohl=True, skal=.5) if False else beide(dreh([(.42, yT + hT + .05), (r1 - .08, yT - .06)], nq(je(voll=40, pc=24, q=12)), 'stroh', '#b8863c', skal=.22).t(0, -.03, 0), .7)
    # Leiter bei +z, Laternen, Hocker, Kissen
    for s in (-.28, .28): a += holz((s, -.05, R + .55), (s, Y + .95, R + .02), .08, .07, HELL, n=(1, 0, 0))
    ns = je(voll=12, pc=12, q=9, pcf=4, qf=3); a += sum((rohr([(-.30, y, R + .55 - .53 * y / 4.35), (.30, y, R + .55 - .53 * y / 4.35)], .028, 7, 'eiche', MITTEL) for y in np.linspace(.25, Y - .05, ns)), M())
    if nah():
        for i in range(4): w = TAU * (i + .5) / 4 + .39 * 0; d = A3(np.sin(w), 0, np.cos(w)) * (R + .02) + [0, Y + 1.98, 0]; a.teil(lampion(.13, [ROT, TUERKIS, GELB, GRUEN][i]).t(*d), tuple(d), pendelt(5, 3, (np.cos(w), 0, -np.sin(w)), ph=i * .23)); a.licht.append(tuple(d - [0, .15, 0]))
        for i, w in enumerate((2.4, 3.9)): p = (np.sin(w) * 1.5, Y, np.cos(w) * 1.5); a += dreh([(0, .40), (.19, .40), (.21, .36), (.17, .2), (.20, 0)][::-1], nq(je(voll=18, pc=11, q=7)), 'rinde', RI, hart=50).t(*p) + kissen(.34, .34, .08, 'samt', [TUERKIS, ROT][i], je(voll=14, pc=8, q=5)).r(-90, 0, 0).t(p[0], Y + .43, p[2])
        a += efeu([(np.sin(w) * (RA(w, y) + .02), y, np.cos(w) * (RA(w, y) + .02)) for w, y in ((3.4, .1), (3.5, 1.), (3.3, 2.), (3.4, 3.))], 90, 8430, .15, .13, normale=(np.sin(3.4), 0, np.cos(3.4)), streu=.25); grasring(a, 7, .9, 1.4, 8431, .36, 12)


@modell('Haengebruecke', 'Hängebrücke', G, stufen=2, ao=.6, note='Seilbrücke von 8 m Länge (entlang x) für Baumhaus und Ausguck: Bohlen, Seilgeländer mit Hängern, Lampions. Begehbar, 1,1 m breit; Höhe y = −0,55·(1−(x/4)²) unter den Enden (Enden auf y = 0, an Plattformen auf 3,40 setzen)')
def haengebruecke(a):
    L, D = 4., .55; f = lambda x: -D * (1 - (x / L) ** 2); g = rng(8500); n = je(voll=34, pc=30, q=20, pcf=8, qf=6); b = 2 * L / n
    for i in range(n): x = -L + b * (i + .5); a += quader(b - .035, .05, 1.10 + g.uniform(-.05, .05), 'eiche', .010 if pc_() else 0, 2, DIELE[int(g.integers(4))], bs=1).r(0, g.uniform(-2, 2) if nah() else 0, np.degrees(np.arctan(2 * D * x / L ** 2))).t(x, f(x) - .025, 0)
    X = np.linspace(-L, L, je(voll=33, pc=17, q=9, pcf=5, qf=4))
    for s in (-1, 1):
        a += rohr([(x, f(x) - .06, s * .50) for x in X], .030, nq(je(voll=8, pc=6, q=4, pcf=3, qf=3)), 'seil', '#e8cc90') + rohr([(x, f(x) * .8 + .98, s * .60) for x in X], .034, nq(je(voll=8, pc=6, q=4, pcf=3, qf=3)), 'seil', '#ffeab8')
        if nah():
            a += rohr([(x, f(x) * .9 + .50, s * .57) for x in X], .018, nq(5), 'seil', '#ffeab8'); k = je(voll=22, pc=16, q=9)
            for i in range(k): x = -L + 2 * L * (i + .5) / k; a += rohr([(x, f(x) - .05, s * .51), (x + .02, f(x) * .8 + .98, s * .60)], .012, 5, 'seil', '#f0d8a0')
        for e in (-1, 1): a += holz((e * (L + .05), -.45, s * .60), (e * (L + .05), 1.15, s * .60), .15, .15, DUNKEL); a += dreh([(0, .10), (.07, .06), (.09, 0), (0, -.01)], nq(je(voll=12, pc=8, q=6, pcf=4, qf=4)), 'eiche', MITTEL).t(e * (L + .05), 1.15, s * .60)
    if nah():
        for i, x in enumerate((-2.6, 0, 2.6)): s = (-1) ** i; o = (x, f(x) * .8 + .95, s * .60); a.teil(lampion(.11, [ROT, GELB, TUERKIS][i]).t(*o), o, pendelt(6, 3, (1, 0, 0), ph=i * .3)); a.licht.append((x, o[1] - .15, o[2]))

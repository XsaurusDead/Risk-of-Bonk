"""Holzbauten: Jagdhütte (begehbar), Wachturm, Eisfischerlager, Schlittenlager mit Hunden, Kleinteile."""
from kern import *
from kern import _netz


# ================================================================ Jagdhütte
@modell('Jagdhuette', 'Jagdhütte', G, stufen=2, ao=.30, note='Blockhaus mit Vordach, tief verschneit; innen Kamin mit Feuer, Bett mit Fellen, gedeckter Tisch, Trophäen, Laternen. Begehbar, Tür 1,3 × 2,15 m, Boden 0,12 m')
def jagdhuette(a):
    s = Samm(); L, B, H, r = 6.4, 5.6, 2.42, .15; X, Z = L / 2 - r, B / 2 - r; neig = 40; first = H + Z * np.tan(np.radians(neig)) + .16; gieb = (lambda y: max(0., (first - .16 - y) / np.tan(np.radians(neig))), first - .30 - H)
    # Steinfundament, Dielenboden
    s += quader(L + .24, .52, B + .24, 'stein', .03 if pc_() else 0, 0, STEIN[1] if isinstance(STEIN, (list, tuple)) else '#8c94b0', tl=.8).t(0, -.20, 0); n = je(voll=18, pc=14, q=8, pcf=3, qf=2)
    for i in range(n): s += quader(L - .30, .06, (B - .3) / n - .012, 'eiche', .006 if pc_() else 0, 0, (HOLZ, HOLZ_H, '#a8867c')[i * 7 % 3], tl=.5).t(0, .09, -(B - .3) / 2 + (B - .3) / n * (i + .5))
    # Wände: Giebelseiten bei ±x (Tür vorn bei +x), Traufseiten bei ±z
    fz = [(-1.55 - .33, -1.55 + .33, 1.02, 1.72), (.95 - .33, .95 + .33, 1.02, 1.72)]
    for k in (-1, 1): s += blockwand(L, H, r, fz if k > 0 else [fz[1]], 7401 + k, .30).t(0, 0, k * Z)
    s += blockwand(B, H, r, [(-.65, .65, 0, 2.16), (1.35 - .33, 1.35 + .33, 1.02, 1.72), (-1.55 - .33, -1.55 + .33, 1.02, 1.72)], 7405, .30, 1, gieb).r(0, 90, 0).t(X, 0, 0); s += blockwand(B, H, r, [], 7406, .30, 1, gieb).r(0, 90, 0).t(-X, 0, 0)
    f_ = lambda x, z, d, innen=True: (fenster_().r(0, d, 0).t(x, 1.37, z) + (quader(.70, .74, .02, 'weiss', 0, None, '#bfe4ff').stoff('fenster').r(0, d, 0).t(x * .985, 1.37, z * .985) if False else M()))
    for x in (-1.55, .95): s += fenster_().t(x, 1.37, Z + .06)
    s += fenster_().r(0, 180, 0).t(.95, 1.37, -Z - .06); s += fenster_(laden=NAVY2).r(0, 90, 0).t(X + .06, 1.37, -1.35) + fenster_(laden=NAVY2).r(0, 90, 0).t(X + .06, 1.37, 1.55)
    if nah(): R_ = lambda x, z, d: fenster_(.66, .72, HOLZ_D, None, False).r(0, d, 0).t(x, 1.37, z); s += R_(-1.55, Z - .17, 180) + R_(.95, Z - .17, 180) + R_(.95, -Z + .17, 0) + R_(X - .17, -1.35, -90) + R_(X - .17, 1.55, -90)
    # Türrahmen, Tür steht offen (nach außen an die Wand geklappt)
    for z in (-.70, .70): s += quader(.36, 2.22, .11, 'eiche', .012 if pc_() else 0, 1, HOLZ_D, tl=.5).t(X, 1.11, z)
    s += quader(.38, .15, 1.62, 'eiche', .014 if pc_() else 0, 2, HOLZ_D, tl=.5).t(X, 2.25, 0) + quader(.42, .10, 1.36, 'eiche', .012 if pc_() else 0, 2, HOLZ).t(X, .09, 0)
    tb = M()
    for i in range(5): tb = tb + quader(.24, 2.08, .055, 'eiche', .008 if pc_() else 0, 1, (ROT, '#9c3444', ROT)[i % 3], tl=.4).t(-.49 + .245 * i, 1.04, 0)
    for y in (.38, 1.68): tb = tb + quader(1.16, .13, .04, 'eiche', .008 if pc_() else 0, 0, HOLZ_D).t(0, y, .045) + (quader(.95, .055, .022, 'metall', 0, 0, EI, g=.7).t(.06, y, .072) if nah() else M())
    if nah(): tb = tb + rohr(rund_(je(voll=16, pc=10, q=6), .07).dot(A3([1, 0, 0], [0, 0, 1], [0, 1, 0])) + [.46, 1.0, .075], .014, 6, 'metall', GOLD, 1., geschlossen=True)
    s += tb.t(.62, 0, 0).r(0, 14, 0).t(X + .16, .12, -.72)
    # Dach mit Vordach nach vorn
    d = Samm(); satteldach(d, L + 2.5, Z + .66, first, neig, 7410, .28, 10, 30); s += d.fest.t(.80, 0, 0)
    vx = L / 2 + 1.62
    for z in (-2.45, 2.45): s += rund_h((vx, -.25, z), (vx, first - 2.45 * np.tan(np.radians(neig)) - .30, z), .125, RD, 7420 + int(z)); s += rund_h((vx, 1.75, z), (vx, 2.45, z * .72), .07, HOLZ, 7424 + int(z)) if nah() else M()
    s += rund_h((vx, H + .02, -2.75), (vx, H + .02, 2.75), .12, RD, 7428); s += rund_h((vx, H, 0), (vx, first - .15, 0), .10, RD, 7429)
    s += quader(1.75, .12, B - .3, 'eiche', .012 if pc_() else 0, 2, HOLZ_D, tl=.5).t(L / 2 + .86, .04, 0) if fern() else sum((quader(.20, .07, B - .28, 'eiche', .008 if pc_() else 0, 2, (HOLZ, HOLZ_D)[i % 2], tl=.5).t(L / 2 + .16 + .218 * i, .085, 0) for i in range(8)), M()) + quader(1.70, .30, B - .5, 'erde', 0, None, '#6c5a54').t(L / 2 + .86, -.10, 0)
    s += quader(.42, .10, 1.7, 'eiche', .012 if pc_() else 0, 2, HOLZ_H).t(L / 2 + 1.98, .0, 0)
    if nah(): s += geweih(.95, 1).t(0, 0, 0).r(0, 90, 0).t(vx + .13, 3.02, 0); s += schild(.36, (NAVY2, CR), 2).r(0, 90, 0).t(X + .20, 1.45, .0) if False else M()
    for k, z in enumerate((-1.55, 1.55)): lampe(s, (vx, H - .10, z), .12, .24, 4, 3, .5 * k)
    # Schornstein und Kamin an der Rückwand
    g = rng(7430)
    def mauerblock(b, h, t, x, y, z, seed, voll_=False):   # verputzter Kern mit einzeln vorstehenden Steinen
        m = quader(b * .92, h, t * .92, 'stein', 0, None, '#6c6880', tl=1).t(x, y + h / 2, z); g = rng(seed); ny = max(1, int(round(h / .24)))
        if fern(): return m
        for i in range(ny):
            for seite, (w, d_, off) in enumerate(((b, t, 0), (t, b, 90), (t, b, -90), (b, t, 180))[:4 if voll_ else 3]):
                nx = max(1, int(round(w / je(voll=.34, pc=.36, q=.55)))); K = np.sort(np.r_[-w / 2, -w / 2 + w * (np.arange(1, nx) + g.uniform(-.2, .2, nx - 1) + .25 * (i % 2)) / nx, w / 2])
                for u, v in zip(K[:-1], K[1:]): m = m + quader(v - u - .02, h / ny - .02, .12, 'stein', .022 if S.art == 'voll' else 0, 0, ('#a8a4b8', '#8c8aa4', '#bcb8c8', '#9890a0')[int(g.integers(4))], tl=.5).t((u + v) / 2, y + h / ny * (i + .5), d_ / 2 - .03 + g.uniform(-.012, .02)).r(0, off, 0).t(x, 0, z)
        return m
    kx = -X - .34; s += mauerblock(1.25, 3.2, .62, 0, 0, 0, 7432).r(0, -90, 0).t(kx, -.2, 0); s += mauerblock(.86, first + 1.15 - 2.9, .62, 0, 0, 0, 7433, True).r(0, -90, 0).t(kx, 2.9, 0)
    s += quader(.80, .13, 1.04, 'stein', .02 if pc_() else 0, 2, '#b8b4c4').t(kx, first + 1.18, 0)
    if nah():   # Kamin innen: Umfassung, Sims, Glut, Feuer
        ix = -X + r; W = '#b0acc0'
        for z in (-.62, .62): s += quader(.46, 1.02, .30, 'stein', .02 if pc_() else 0, 1, W, tl=.4).t(ix + .22, .62, z)
        s += quader(.50, .26, 1.60, 'stein', .02 if pc_() else 0, 2, W, tl=.4).t(ix + .24, 1.24, 0) + quader(.62, .09, 1.80, 'eiche', .012 if pc_() else 0, 2, HOLZ_D).t(ix + .28, 1.42, 0); s += quader(.04, .92, .96, 'stein', 0, None, '#2c2630').t(ix + .06, .60, 0) + quader(.70, .10, 1.60, 'stein', .015 if pc_() else 0, 2, '#8c889c').t(ix + .35, .14, 0)
        s += quader(.34, 1.45, .86, 'stein', .02 if pc_() else 0, 1, '#9c98ac', tl=.4).t(ix + .16, 2.18, 0); s += quader(.34, .9, .60, 'stein', .02 if pc_() else 0, 1, '#a8a4b8', tl=.4).t(ix + .16, 3.3, 0)
        s += glutbett(.26, .20, je(voll=26, pc=12, q=5), 7436, .04).t(ix + .30, 0, 0); s += verkohlt(rund_h((ix + .32, .27, -.30), (ix + .26, .30, .28), .055, '#b88c74', 7437), .18, .5, 3) + verkohlt(rund_h((ix + .20, .30, .26), (ix + .40, .36, -.22), .05, '#a88068', 7438), .2, .6, 4)
        feuer(s, (ix + .29, .24, 0), .60, .15, 7439); s += geweih(.8, 3).r(0, 90, 0).t(ix + .34, 2.05, 0)
        for z, h in ((-.62, .16), (.55, .12)): s += kerze(.035, h).t(ix + .30, 1.465, z) if 'kerze' in globals() and S.art == 'voll' else M()
        # Bett (links hinten)
        bx, bz = -2.0, -1.75; s += quader(1.95, .16, 1.05, 'eiche', .012 if pc_() else 0, 0, HOLZ_D).t(bx, .36, bz) + quader(1.86, .20, .98, 'samt', .04 if pc_() else 0, 0, '#efe6d4').t(bx, .50, bz)
        for x in (-.98, .98): s += rund_h((bx + x, .10, bz - .50), (bx + x, 1.05 if x < 0 else .75, bz - .50), .055, HOLZ, 7440) + rund_h((bx + x, .10, bz + .50), (bx + x, 1.05 if x < 0 else .75, bz + .50), .055, HOLZ, 7441) + quader(.05, .42 if x < 0 else .25, .95, 'eiche', 0, 1, HOLZ).t(bx + x, .72 if x < 0 else .58, bz)
        s += pelz([(-.55, -.56), (.95, -.58), (1.02, 0), (.95, .60), (-.50, .60), (-.62, 0)], .07, FELL_D, 7442, .10, je(voll=.7, pc=.3, q=.15)).t(bx, .60, bz); s += kissen(.62, .36, .16, 'samt', ROT, je(voll=20, pc=12, q=7) / S.q, naht=GOLD, seed=7443).r(-90, 90, 0).t(bx - .70, .69, bz)
        # Tisch mit zwei Bänken, Krüge, Brot, Kerze
        tx, tz = .75, -1.45; s += sum((quader(1.45, .06, .235, 'eiche', .008 if pc_() else 0, 0, (HOLZ_H, HOLZ, HOLZ_H)[i], tl=.4).t(tx, .84, tz + .24 * (i - 1)) for i in range(3)), M())
        for x in (-.55, .55): s += quader(.09, .72, .52, 'eiche', .01 if pc_() else 0, 1, HOLZ_D).t(tx + x, .46, tz) + quader(.08, .36, .26, 'eiche', 0, 1, HOLZ_D).t(tx + x, .28, tz + .72)
        s += quader(1.4, .055, .30, 'eiche', .008 if pc_() else 0, 0, HOLZ).t(tx, .48, tz + .72)
        for x, z in ((-.35, .1), (.32, -.12)): s += dreh([(.055, 0), (.06, .03), (.05, .12), (.055, .15), (.045, .15), (.04, .04), (0, .035)], je(voll=16, pc=10, q=6) / S.q, 'metall', '#d8b070', .8).t(tx + x, .87, tz + z)
        s += kugel(.12, je(voll=14, pc=9, q=6) / S.q, 'seil', '#d89850', sy=.6).s_(1.4, 1, 1).t(tx, .92, tz + .06); s += dreh([(.10, 0), (.11, .015), (0, .02)], je(voll=16, pc=10, q=6) / S.q, 'metall', EI, .6).t(tx - .02, .87, tz - .20) + dreh([(.02, 0), (.02, .13), (0, .13)], 6 / S.q, 'papier', '#fff4dc').t(tx - .02, .89, tz - .20); feuerz = (tx - .02, 1.03, tz - .20); s.teil(zunge(.09, .018, 7444).t(*feuerz), feuerz, flackert(.12, 20))
        # Regal, Fässchen, Vorräte rechts; Felle und Waffen an der Wand
        s += fell_liegend(1.7, 1.9, 7445).t(-.75, .13, .75)
        for y in (.95, 1.45, 1.95): s += quader(1.5, .045, .30, 'eiche', .006 if pc_() else 0, 0, HOLZ).t(-1.55, y, Z - .36) if y != 1.45 else M()
        s += fass_(.27, .72, HOLZ, False, 7446).t(-2.55, .12, 2.05) + fass_(.24, .62, HOLZ_H, False, 7447).t(-1.95, .12, 2.15) + kistchen(.55, .40, .42, 7448).t(-1.15, .12, 2.12) + sack(.34, 7449).t(-.55, .12, 2.15)
        for i in range(je(voll=7, pc=6, q=4)): x = -2.15 + .22 * i; rr = .05 + .012 * (i % 3); s += dreh([(rr, 0), (rr * 1.1, .05), (rr * .9, .13), (rr * .5, .16), (rr * .6, .19), (0, .19)], je(voll=12, pc=8, q=5) / S.q, 'metall' if i % 2 else 'weiss', ('#c8866c', '#7ea4c8', '#d8c090', '#88a878')[i % 4], .3).t(x, .975, Z - .36)
        s += schild(.36, (ROT, CR), 7450).r(0, 180, 0).t(-.35, 1.62, Z - .16) if False else schild(.36, (ROT, CR), 7450).t(-2.2, 1.62, -Z + .17) + schild(.32, (NAVY2, GOLD), 7451).t(-1.2, 1.75, -Z + .17); s += geweih(.7, 5).t(.95, 2.12, -Z + .17)
        lampe(s, (0, first - .55, 0), .16, .30, 3, 2, .2); s += rohr([(0, first - .56, 0), (0, first - .18, 0)], .012, 5, 'seil', SEIL)
        for x in (-1.9, 0., 1.9): s += rund_h((x, H + .04, -Z + .1), (x, H + .04, Z - .1), .10, HOLZ_D, 7455 + int(x))
    # draußen: Holzstoß unter dem Dachüberstand, Schneewehen, Zapfen am Vordach
    if nah():
        for j, k in enumerate((7, 6, 5, 3)[:je(voll=4, pc=4, q=3)]):
            for i in range(k): q = g.uniform(.085, .105); s += rund_h((-2.0 + .205 * i + .10 * j, .02 + .10 + .175 * j, Z + .24), (-2.0 + .205 * i + .10 * j, .02 + .10 + .175 * j, Z + .72), q, (RD, '#a88070', '#d0a898')[int(g.integers(3))], 7460 + 10 * j + i, 9)
        s += dreh([(.19, -.3), (.19, .34), (0, .34)], 12 / S.q, 'rinde', RD).t(1.9, .1, Z + 1.05) + rohr([(1.9, .43, Z + 1.05), (1.72, .92, Z + 1.18)], .022, 7, 'eiche', HOLZ_H) + platte(np.array([(-.02, -.05), (.17, -.11), (.17, .11), (-.02, .05)]), .035, .008 if pc_() else 0, 'metall', '#c8d0e0', .9).r(0, 25, 0).r(0, 0, -20).t(1.88, .50, Z + 1.05)
    g = rng(7470); W = [(-2.4, -Z - .98, 1.3, .55), (.8, -Z - 1.05, 1.5, .42), (2.6, Z + .78, .9, .36), (-4.0, 1.9, .9, .5), (-4.05, -1.7, 1.0, .55)]
    for i, (x, z, q, h) in enumerate(W): s += rundhaube(q, h, 7471 + i, .06, .04, je(voll=34, pc=22, q=12, pcf=7, qf=6), je(voll=6, pc=5, q=3, pcf=2, qf=2), oval=.62 if abs(z) > 2.4 else 1.5, wild=.4).t(x, -.08, z)
    if nah(): riesel(s, [(x, first - 3.3 * np.tan(np.radians(neig)) - .1, 3.42) for x in (-1.5, 1.2)], 1.8, 7480)
    s.nach(a, 0, 0, 0, -90)


# ================================================================ Wachturm
@modell('Wachturm', 'Wachturm', G, stufen=2, ao=.4, note='Hoher Holzturm: gespreizte Stämme, Andreaskreuze, Leiter, Plattform mit Brüstung, Glocke und Feuerschale unter verschneitem Zeltdach; Fahne weht. Zwischen den Beinen frei')
def wachturm(a):
    H = 5.6; u, o = 1.95, 1.35; E = [(1, 1), (1, -1), (-1, -1), (-1, 1)]; ecke = lambda k, y: A3(E[k % 4][0] * (u + (o - u) * y / H), y, E[k % 4][1] * (u + (o - u) * y / H))
    for k in range(4):
        a += rund_h(ecke(k, -.4), ecke(k, 8.05) * [1, 1, 1], .15, RD, 7500 + k); p = ecke(k, 0); a += rundhaube(.42, .20, 7504 + k, .03, .04, je(voll=22, pc=14, q=8, pcf=6, qf=5), je(voll=4, pc=3, q=2, pcf=2, qf=2)).t(p[0], -.05, p[2])
        for y0, y1 in ((.35, 2.75), (2.9, 5.1)):   # Andreaskreuze, vorn unten frei (Durchgang)
            if k == 3 and y0 < 1: continue
            if k == 1 and y0 < 1 and False: continue
            a += rund_h(ecke(k, y0), ecke(k + 1, y1), .075, HOLZ, 7510 + k, enden=nah()); a += rund_h(ecke(k + 1, y0), ecke(k, y1), .075, HOLZ_D, 7515 + k, enden=nah()) if S.art != 'qf' else M()
        for y in (2.82, 5.25): a += rund_h(ecke(k, y) * [1.10, 1, 1.10], ecke(k + 1, y) * [1.10, 1, 1.10], .10, HOLZ_D, 7520 + k)
        if nah():
            for y in (2.82, 5.25): p = ecke(k, y); a += sum((rohr(rund_(je(voll=14, pc=9, q=6), .17, p[1] + .05 * q, p[2], p[0]), .022, 5, 'seil', SEIL, geschlossen=True) for q in (-1, 0, 1)[:je(voll=3, pc=2, q=1)]), M())
    # Plattform
    P = 1.95; n = je(voll=14, pc=12, q=7, pcf=3, qf=2)
    for i in range(n): a += quader(2 * P / n - .014, .07, 2 * P + (.04 if i % 2 else -.03), 'eiche', .008 if pc_() else 0, 2, (HOLZ, HOLZ_H, HOLZ_D)[i * 5 % 3], tl=.5).t(-P + 2 * P / n * (i + .5), 5.42, 0)
    a += rundhaube(.8, .10, 7530, .02, .02, 22, 4, wild=.5).t(-.9, 5.44, -.9) if nah() else M()
    for k in range(4):   # Brüstung aus Brettern mit Zinnen und Schilden
        ax, az = A3(E[k][0] * P, 0, E[k][1] * P), A3(E[(k + 1) % 4][0] * P, 0, E[(k + 1) % 4][1] * P); d = (az - ax); w = np.degrees(np.arctan2(-d[2], d[0])); mi = (ax + az) / 2; B = M(); nb = je(voll=13, pc=11, q=7, pcf=3, qf=2); luecke = k == 2
        for i in range(nb):
            x = -P + 2 * P / nb * (i + .5)
            if luecke and abs(x) < .42: continue
            B = B + quader(2 * P / nb - .02, .95 + .10 * (i % 2), .05, 'eiche', .008 if pc_() else 0, 1, (HOLZ_D, HOLZ)[i % 2], tl=.5).t(x, 5.95, 0)
        for s in ((-1, 1) if luecke else (0,)): l = 2 * P if not luecke else P - .42; B = B + rund_h((s * (P + .42) / 2 - l / 2, 6.40, -.07), (s * (P + .42) / 2 + l / 2, 6.40, -.07), .055, HOLZ, 7535 + k); B = B + decke(l, .14, .05, 7537 + k, .02, .05, 14, 3).t(s * (P + .42) / 2, 6.45, -.03)
        a += B.r(0, w, 0).t(*mi)
        if nah() and not luecke:
            nrm = norm(mi)
            for j in (-1, 1): a += schild(.40, ((ROT, CR), (NAVY2, CR), (GOLD, ROT))[(k + j) % 3], 1).r(0, np.degrees(np.arctan2(nrm[0], nrm[2])), 0).t(*(mi + nrm * .05 + norm(d) * j * .85 + [0, 6.0, 0]))
        a += zapfenreihe(ax * 1.0 + [0, 5.36, 0], az * 1.0 + [0, 5.36, 0], je(voll=16, pc=14, q=6), (.10, .55), .03, 7540 + k) if nah() else M()
    # Zeltdach
    y0, y1, R = 7.75, 9.55, 2.35
    for k in range(4):
        e0, e1 = A3(E[k][0] * R, y0, E[k][1] * R), A3(E[(k + 1) % 4][0] * R, y0, E[(k + 1) % 4][1] * R); sp = A3(0, y1, 0); n = je(voll=9, pc=7, q=4, pcf=1, qf=1)
        def seite(U, V, e0=e0, e1=e1, d=0.): p = (e0 + (e1 - e0) * U[..., None]) * (1 - V[..., None]) + sp * V[..., None]; return p + norm(np.cross(e1 - e0, sp - e0)) * np.asarray(d)[..., None]
        t_ = flaeche(lambda U, V: seite(U, V), 1, 2, 'eiche', HOLZ_D, beid=True, minu=1, minv=1); a += t_
        nu, nv = je(voll=16, pc=10, q=6, pcf=3, qf=2), je(voll=12, pc=7, q=4, pcf=2, qf=2); U, V = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing='ij'); sn = _netz(seite(U, V, d=.02 + .20 * np.clip(1 - np.abs(2 * V - 1) ** 6, 0, 1) * (.8 + .3 * np.sin(5 * U * np.pi + k) * np.sin(4 * V + k))), nu + 1, nv + 1, 'schnee', 4.7, 2.9); a += schneeton(nach_oben(sn))
        a += schneelauf([e0 * [1.0, 1, 1.0] + [0, .10, 0], (e0 + sp) / 2 + [0, .14, 0], sp + [0, .05, 0]], .30, .24, 7550 + k, 2, .2, .1); a += rund_h(e0 + [0, -.02, 0], e1 + [0, -.02, 0], .07, HOLZ, 7555 + k, enden=nah()); a += zapfenreihe(e0 + [0, -.06, 0], e1 + [0, -.06, 0], je(voll=18, pc=15, q=7), (.10, .50), .03, 7560 + k) if nah() else M()
    a += rundhaube(.34, .24, 7565, .02, .04, je(voll=18, pc=12, q=8, pcf=6, qf=5), je(voll=4, pc=3, q=2, pcf=2, qf=2)).t(0, y1 - .02, 0); a += stange(1.75, .035, y1); f = fahne(1.5, .8, 7, ROT).t(.04, y1 + 1.62, 0); (a.__iadd__(f) if fern() else a.tuch(f, .10, 5, (0, 0, 1), oben=y1 + 1.7))
    # Glocke, Feuerschale, Laterne unten
    if nah():
        gl = dreh(spline([(.0, -.02), (.09, -.03), (.13, -.12), (.15, -.28), (.21, -.38), (.225, -.41), (.19, -.41), (.12, -.28), (0, -.14)], je(voll=4, pc=2, q=1)), je(voll=24, pc=14, q=8) / S.q, 'metall', '#f0b850', 1.) + kugel(.045, 8 / S.q, 'metall', EI, .8).t(0, -.44, 0) + rohr([(0, -.15, 0), (0, -.44, 0)], .01, 5, 'metall', EI); a.teil(gl.t(.0, 7.55, 1.1), (0, 7.55, 1.1), pendelt(9, 4, (0, 0, 1))); a += rund_h((-1.3, 7.62, 1.1), (1.3, 7.62, 1.1), .06, HOLZ_D, 7570)
    a += dreh([(.10, 0), (.16, .04), (.05, .10), (.05, .55), (.32, .72), (.36, .82), (.32, .82), (.10, .70), (0, .70)], je(voll=24, pc=14, q=8, pcf=6, qf=5) / max(S.q, 1e-6), 'metall', EI, .7).t(-.75, 5.46, .55); a += glutbett(.25, 6.18, je(voll=20, pc=9, q=4, pcf=0, qf=0), 7571).t(-.75, 0, .55) if nah() else M(); feuer(a, (-.75, 6.22, .55), .65, .17, 7572)
    # Leiter an der Rückseite, durch die Lücke hinauf
    for x in (-.30, .30): a += rund_h((x, -.2, -2.62), (x, 6.35, -1.98), .05, HOLZ, 7575)
    for i in range(je(voll=17, pc=17, q=17, pcf=5, qf=4)): t = (i + .7) / je(voll=17, pc=17, q=17, pcf=5, qf=4); y = -.1 + 5.75 * t; a += rund_h((-.36, y, -2.61 + .56 * t), (.36, y, -2.61 + .56 * t), .032, HOLZ_H, 7580 + i, 8, enden=False)
    lampe(a, (1.45, 2.72, 1.72), .14, .28, 5, 3); a += rund_h((1.0, 2.80, 1.72), (1.62, 2.80, 1.72), .04, HOLZ_D, 7599) if nah() else M()


# ================================================================ Eisfischerlager
@modell('Eisfischerhuette', 'Eisfischerhütte', G, stufen=2, ao=.4, note='Bunte Bretterbude auf Kufen, Tür offen, Fischschild schaukelt, Laterne; innen Hocker und Eisloch')
def eisfischerhuette(a):
    b, t, h = 1.9, 2.1, 2.05; y0 = .24
    for x in (-b / 2 + .15, b / 2 - .15): a += rohr(spline([(x, .34, -1.45), (x, .10, -1.25), (x, .05, -.9), (x, .05, .9), (x, .10, 1.25), (x, .34, 1.45)], je(voll=4, pc=2, q=1, pcf=1, qf=1)), 1., quer=recht2d(.10, .10), stoff='eiche', c=HOLZ_D, up=(1, 0, 0), runde=False)
    a += quader(b, .08, t, 'eiche', .01 if pc_() else 0, 2, HOLZ, tl=.5).t(0, .20, 0); F = ('#c04a4a', '#b43e44', '#cc5a52'); n = je(voll=9, pc=8, q=5, pcf=2, qf=2)
    def wand(w, sicht, d, z, lo=None):
        m = M(); k = max(2, int(round(w / b * n)))
        for i in range(k):
            x = -w / 2 + w / k * (i + .5)
            if lo and abs(x - lo[0]) < lo[1]: m = m + quader(w / k - .008, h - 1.85, .05, 'eiche', 0, 1, F[i % 3], tl=.6).t(x, y0 + 1.85 + (h - 1.85) / 2, 0); continue
            m = m + quader(w / k - .008, h, .05, 'eiche', .006 if pc_() else 0, 1, F[(i * 5 + d) % 3], tl=.6).t(x, y0 + h / 2, 0)
        return m
    a += wand(b, 1, 0, 0, (-.0, .40)).t(0, 0, t / 2 - .03) + wand(b, 1, 1, 0).r(0, 180, 0).t(0, 0, -t / 2 + .03) + wand(t, 1, 2, 0).r(0, 90, 0).t(b / 2 - .03, 0, 0) + wand(t, 1, 3, 0).r(0, -90, 0).t(-b / 2 + .03, 0, 0)
    for x in (-b / 2, b / 2):
        for z in (-t / 2, t / 2): a += quader(.10, h + .06, .10, 'eiche', .008 if pc_() else 0, 1, '#f6ecd6', tl=.6).t(x, y0 + h / 2, z)
    a += quader(b + .1, .09, .07, 'eiche', 0, 0, '#f6ecd6').t(0, y0 + 1.86, t / 2) if False else sum((quader(.08, 1.88, .09, 'eiche', 0, 1, '#f6ecd6').t(x, y0 + .94, t / 2) for x in (-.44, .44)), M()) + quader(.96, .09, .09, 'eiche', 0, 0, '#f6ecd6').t(0, y0 + 1.86, t / 2)
    # Pultdach mit Schnee
    k = lambda m: m.r(-9, 0, 0).t(0, y0 + h + .12, 0); a += k(quader(b + .44, .07, t + .54, 'eiche', .01 if pc_() else 0, 2, HOLZ_D, tl=.5)) + k(decke(b + .42, t + .52, .22, 7601, .04, .10, 18, 16, wild=.4).t(0, .035, 0)); a += zapfenreihe((-b / 2 - .15, y0 + h - .08, t / 2 + .26), (b / 2 + .15, y0 + h - .08, t / 2 + .26), je(voll=14, pc=12, q=6), (.08, .35), .026, 7602) if nah() else M()
    # Ofenrohr, Fenster, Tür, Schild
    a += rohr([(.62, y0 + h, -.55), (.62, y0 + h + .75, -.55)], .07, je(voll=14, pc=9, q=6, pcf=5, qf=4) / max(S.q, 1e-6), 'metall', EI, .6) + dreh([(.15, 0), (.13, .03), (0, .11)], je(voll=14, pc=9, q=6, pcf=5, qf=4) / max(S.q, 1e-6), 'metall', EI, .6).t(.62, y0 + h + .82, -.55)
    a += fenster_(.42, .42, '#f6ecd6', NAVY2).r(0, 90, 0).t(b / 2 + .01, y0 + 1.25, -.05); a += fenster_(.42, .42, '#f6ecd6', NAVY2).r(0, -90, 0).t(-b / 2 - .01, y0 + 1.25, -.05)
    tb = sum((quader(.20, 1.78, .04, 'eiche', .006 if pc_() else 0, 1, (NAVY2, '#47609c')[i % 2], tl=.6).t(.10 + .205 * i, .89, 0) for i in range(4)), M()) + sum((quader(.76, .09, .03, 'eiche', 0, 0, '#f6ecd6').t(.40, y, .03) for y in (.3, 1.45)), M()); a += tb.r(0, -62, 0).t(.44, y0 + .03, t / 2 + .03)
    if nah():
        m = platte(np.array([(-.42, -.17), (.42, -.17), (.42, .17), (-.42, .17)]), .04, .01 if pc_() else 0, 'eiche', HOLZ_H).t(0, -.30, -.02) + fisch(.52, '#5a8cc0', '#e0a050').t(0, -.30, .035) + sum((rohr([(x, 0, 0), (x, -.13, 0)], .01, 5, 'metall', EI) for x in (-.3, .3)), M()); a.teil(m.r(0, 0, 0).t(0, y0 + h + .02, t / 2 + .30), (0, y0 + h + .02, t / 2 + .30), pendelt(6, 4, (1, 0, 0)))
        a += dreh([(.17, 0), (.17, .03), (.14, .40), (.17, .43), (0, .44)], 12 / S.q, 'eiche', HOLZ_H).t(-.35, y0, -.45) + rundhaube(.18, .06, 7605, .02, .03, 16, 3).t(-.35, y0 + .42, -.45) * 0 if False else dreh([(.17, 0), (.17, .43), (0, .44)], 12 / S.q, 'rinde', RD).t(-.35, y0, -.45)
        a += dreh([(.34, .012), (.0, .012)], je(voll=24, pc=14, q=8) / S.q, 'weiss', '#1d5a90', hart=180, laengs=False).t(.20, y0, .05) + dreh([(.33, 0), (.36, .05), (.42, .05), (.44, 0)], je(voll=24, pc=14, q=8) / S.q, 'schnee', '#dcecf8', laengs=False).t(.20, y0, .05)
    lampe(a, (-.70, y0 + 1.78, t / 2 + .16), .10, .20, 6, 4, .3); a += rohr([(-.70, y0 + 1.80, t / 2 - .02), (-.70, y0 + 1.80, t / 2 + .18)], .016, 6, 'metall', EI) if nah() else M()
    a += sum((rundhaube(q, .14, 7606 + i, .04, .03, je(voll=22, pc=14, q=8, pcf=6, qf=5), je(voll=4, pc=3, q=2, pcf=2, qf=2), oval=.6).t(x, -.05, z) for i, (x, z, q) in enumerate(((.95, -1.1, .7), (-.95, -.9, .6), (-1.0, .9, .5)))), M())


@modell('Fischgestell', 'Fischgestell', G, stufen=2, ao=.35, note='Trockengestell aus Stangen, zwei Reihen Dorsche schaukeln im Wind; 3,4 × 1,5 × 2,1 m')
def fischgestell(a):
    for x in (-1.6, 1.6):
        for s in (-1, 1): a += rund_h((x, -.2, s * .72), (x, 2.12, -s * .10), .055, HOLZ, 7620 + int(x + s), enden=nah())
        if nah(): a += rohr(rund_(je(voll=12, pc=8, q=6), .085).dot(A3([1, 0, 0], [0, 0, 1], [0, 1, 0])) + [x, 1.98, 0], .02, 5, 'seil', SEIL, geschlossen=True)
    R = [(1.98, 0., 7), (1.35, .30, 6), (1.35, -.30, 6)]
    for j, (y, z, n) in enumerate(R):
        a += rund_h((-1.85, y, z), (1.85, y, z), .042, HOLZ_H, 7630 + j, enden=nah()); a += decke(3.5, .09, .05, 7633 + j, .012, .03, 16, 3).t(0, y + .035, z) if pc_() else M(); n = je(voll=n + 2, pc=n + 1, q=n - 1, pcf=n - 2, qf=3); L = []
        for i in range(n): x = -1.42 + 2.84 * i / (n - 1); f = fisch(.50, ('#a8bcd0', '#c0b090', '#8cacc8')[(i + j) % 3], '#d88868').r(0, 0, -90).r(0, 90 + 14 * np.sin(i * 2.1 + j), 0).t(x, y - .32, z); L.append((f + (rohr([(x, y - .04, z), (x, y - .14, z)], .008, 4, 'seil', SEIL) if nah() else M()), (x, y - .03, z)))
        tuchgruppen(a, L, je(voll=3, pc=2, q=1), (1, 0, 0), 16, 4)
    a += schneeboden(1.9, .10, 7640, .5)


@modell('Eisangelplatz', 'Eisangelplatz', G, stufen=2, ao=.35, note='Gesägtes Loch mit dunklem Wasser, Angel auf Gabelstöcken mit wippendem Schwimmer, Fellhocker, Eimer voll Fische, Eisbohrer, Laterne; 3 × 2,6 m')
def eisangelplatz(a):
    a += schneeboden(1.5, .10, 7650, .85); a += eisblock(.24, .5, 7651, .4) if False else M(); n = je(voll=24, pc=16, q=10, pcf=7, qf=6)
    a += dreh([(.52, .02), (.46, .095), (.40, .10), (.36, .03)], n / max(S.q, 1e-6), 'eisstein', '#e4f6ff', laengs=False).t(.35, 0, .1); a += nach_oben(dreh([(.39, .045), (0, .045)], n / max(S.q, 1e-6), 'weiss', '#1b5488', hart=180, laengs=False)).t(.35, 0, .1); g = rng(7652)
    for i in range(je(voll=7, pc=6, q=4, pcf=2, qf=0)): w = g.uniform(0, TAU); q = g.uniform(.10, .17); a += klotz((q, q * .5, q * .8), 7653 + i, 7, '#d8f2ff', '#8ccaec', stoff='eis', g=2).r(0, g.uniform(0, 360), g.uniform(-12, 12)).t(.35 + np.cos(w) * .74, .12, .1 + np.sin(w) * .70)
    # Angel
    A = spline([(-.95, .30, .1), (-.55, .46, .1), (-.05, .66, .1), (.33, .72, .1)], je(voll=5, pc=3, q=2, qf=1, pcf=1)); P = rohr(A, lambda t: .020 - .013 * t, 8 / max(S.q, 1e-6) if False else 8, 'eiche', HOLZ) + rohr([A[-1], (.35, .10, .1)], .004 if nah() else .008, 4, 'seil', '#f4f4fc') + kugel(.045, je(voll=14, pc=9, q=6, pcf=5, qf=4) / max(S.q, 1e-6), 'weiss', '#e83848', sy=1.2).t(.35, .085, .1); regt(a, P, (-.60, .44, .1), pendelt(2.4, 5, (0, 0, 1)))
    for x, h in ((-.60, .46), (-.22, .60)): a += rohr([(x, -.05, .1), (x, h - .06, .1)], .017, 6, 'eiche', HOLZ_D) + rohr([(x, h + .02, .04), (x, h - .06, .1), (x, h + .02, .16)], .012, 5, 'eiche', HOLZ_D) if nah() else M()
    # Hocker, Eimer, Bohrer, Laterne
    a += dreh([(.24, 0), (.24, .40), (0, .40)], je(voll=18, pc=12, q=8, pcf=6, qf=5) / max(S.q, 1e-6), 'rinde', RD).t(-1.0, .04, -.45); a += pelz([(-.27, -.22), (.27, -.24), (.28, .23), (-.25, .25)], .08, FELL_H, 7660, .10, je(voll=.7, pc=.35, q=.2)).t(-1.0, .43, -.45) if nah() else M()
    a += dreh([(.15, 0), (.20, .32), (.215, .33), (.20, .34), (.19, .30), (0, .27)], je(voll=20, pc=13, q=8, pcf=6, qf=5) / max(S.q, 1e-6), 'eiche', HOLZ_H).t(-.25, .05, -.70) + (reifen(.172, .10, .035, .007, EI, 18 / S.q) + reifen(.192, .25, .035, .007, EI, 18 / S.q)).t(-.25, .05, -.70) if nah() else M()
    a += sum((fisch(.34, ('#8cb4d8', '#a8bcd0')[i % 2]).r(0, 0, 70 + 14 * i).r(0, i * 100, 0).t(-.25 + .06 * np.cos(i * 2), .42, -.70 + .06 * np.sin(i * 2)) for i in range(je(voll=4, pc=3, q=2, pcf=1, qf=0))), M()); a += sum((fisch(.40, '#8cb4d8').r(90, 0, 0).r(0, 40 + 30 * i, 0).t(.95 + .1 * i, .13, -.62 + .22 * i) for i in range(je(voll=3, pc=2, q=2, pcf=0, qf=0))), M())
    if nah():
        t = np.linspace(0, 1, je(voll=44, pc=26, q=14)); a += (rohr([(0, .5, 0), (0, 1.15, 0), (.16, 1.18, 0), (.16, 1.40, 0), (0, 1.43, 0), (0, 1.55, 0)], .016, 6, 'metall', EI, .7) + rohr(np.c_[np.cos(t * 5 * TAU) * .07, t * .5, np.sin(t * 5 * TAU) * .07], .014, 5, 'metall', '#c4d0e0', .8) + kugel(.035, 8 / S.q, 'eiche', ROT).t(0, 1.56, 0)).r(8, 0, -10).t(1.15, .02, .55)
    a += rund_h((-1.35, -.1, .55), (-1.35, 1.5, .5), .035, HOLZ_D, 7665, 8, enden=nah()) + rohr([(-1.35, 1.40, .5), (-1.10, 1.50, .5)], .02, 6, 'eiche', HOLZ_D); lampe(a, (-1.12, 1.50, .5), .09, .18, 7, 4)


# ================================================================ Schlittenlager
def husky(seed=1, grau='#8a92a8', augen=False):
    """Eingerollt schlafender Schlittenhund, Bauch bei y = 0, Gesicht nach +z, Schnauze nach +x auf der buschigen Rute: Fell aus einem Abstandsfeld."""
    R = .225; ort = lambda w, y, r, q=1.: (np.cos(np.radians(w)) * R * 1.12 * q, y, np.sin(np.radians(w)) * R * .92 * q, r); W = [ort(150, .14, .115), ort(185, .15, .135), ort(220, .155, .14), ort(258, .155, .14), ort(296, .155, .145), ort(334, .15, .15), ort(8, .135, .135)]
    k = A3(-.060, .212, .235); vor = norm(A3(.90, -.30, .38)); sei = norm(np.cross([0, 1, 0], vor)); auf = np.cross(vor, sei); K = lambda x, y, z: k + vor * x + auf * y + sei * z
    def f(P):
        d = kette_(P, W, .05); d = D.smin(d, D.ellipsoid(P, (0, .08, .0), (.19, .09, .15)), .05); d = D.smin(d, D.cone(P, A3(*ort(150, .15, 0)[:3]), k + [-.03, -.01, -.01], .105, .078), .04)
        h = D.ellipsoid(P, k, (.092, .075, .085)); h = D.smin(h, D.cone(P, K(.05, -.018, 0), K(.165, -.028, 0), .046, .030), .025); h = D.smin(h, D.ellipsoid(P, K(.0, -.03, 0), (.07, .05, .095)), .03)
        for s in (-1, 1): h = np.minimum(h, D.cone(P, K(-.030, .055, s * .054), K(-.045, .165, s * .074), .038, .006, 1., .5, tuple(vor)))
        T = [ort(12, .10, .06, 1.25), ort(38, .085, .075, 1.42), ort(62, .075, .080, 1.45), ort(86, .07, .070, 1.42), ort(104, .065, .035, 1.40)]; d = np.minimum(D.smin(d, kette_(P, T, .03), .02), h); d = D.smin(d, D.ellipsoid(P, (.10, .045, .20), (.13, .042, .05)), .015); return d + .005 * rauschen(P, 24, seed, 2)
    m = formteil(f, (-.45, -.03, -.42), (.45, .42, .45), .010, 13000, 'fell', None, pc=.24, q=.16); m = kanten(m); w = np.arctan2(m.P[:, 2], m.P[:, 0]).reshape(-1); T = w[m.F]; T = np.where(T < T.max(1, keepdims=True) - np.pi, T + TAU, T); w[m.F] = T; r = np.hypot(m.P[:, 0], m.P[:, 2]); m.U = uv('fell', w * .32, np.arctan2(m.P[:, 1] - .12, r - .20) * .13 + 1, .1, .5)
    v = (m.P - k) @ np.stack([vor, auf, sei], 1); amkopf = (np.linalg.norm(m.P - k, axis=1) < .11) | (v[:, 0] > .03) & (np.abs(v[:, 2]) < .07) & (np.abs(v[:, 1]) < .07) | (v[:, 1] > .05) & (np.linalg.norm(m.P - k, axis=1) < .17); h = np.clip((m.P[:, 1] - .10) / .13 + .3 * rauschen(m.P, 8, seed, 2), 0, 1); stirn = np.clip((v[:, 1] - .022 - .35 * np.clip(v[:, 0], 0, 1) + .012 * np.cos(v[:, 2] * 60)) / .02, 0, 1); h = np.where(amkopf, stirn * .9, h); rute = (r > .27) & (m.P[:, 2] > .05) & ~amkopf; h = np.where(rute, np.clip((m.P[:, 1] - .10) / .05, 0, .8), h)
    h = np.where(amkopf & (v[:, 1] > .075), 1., h); m.C = np.clip(rampe(['#ffffff', '#fff6ec', grau, '#565e78'], h) * 1.75, 0, 1.7)
    if nah():
        m = m + kugel(.017, 8 / S.q, 'weiss', '#181c28', sy=.8).t(*K(.196, -.020, 0))
        for s in (-1, 1): m = m + rohr([K(.052, .020, s * .068), K(.066, .010, s * .066), K(.082, .012, s * .055)], .0045, 4, 'weiss', '#1c2030')
    return m


@modell('Schlafhund', 'Schlafender Schlittenhund', G, stufen=2, ao=.35, note='Husky, zum Kringel gerollt in seiner Schneekuhle, atmet ruhig, Atemwölkchen (weich, über dunst.js); 1 m')
def schlafhund(a):
    a += dreh(spline([(.62, -.03), (.52, .07), (.40, .07), (.30, .02), (0, .01)], je(voll=4, pc=2, q=1, pcf=1, qf=1)), je(voll=28, pc=18, q=11, pcf=8, qf=6) / max(S.q, 1e-6), 'schnee', None, laengs=False); regt(a, husky(7670).s_(1.15), (0, .0, 0), pulst(.018, 4, 1.6))
    if nah(): glitzer(a, [(.45, .10, .25), (-.42, .10, -.2)], seed=7671)


@modell('Hundehuette', 'Hundehütte', G, stufen=2, ao=.4, note='Kleine Bohlenhütte mit Strohbett, Namensschild, Knochen und schlafendem Husky im Eingang; 1,5 × 1,9 × 1,5 m')
def hundehuette(a):
    b, t, h = 1.15, 1.35, .72; n = je(voll=6, pc=5, q=4, pcf=2, qf=1)
    for s in (-1, 1): a += sum((quader(t, h / n - .008, .06, 'eiche', .006 if pc_() else 0, 0, (HOLZ, HOLZ_H, HOLZ_D)[(i + s) % 3], tl=.5).t(0, .08 + h / n * (i + .5), 0) for i in range(n)), M()).r(0, 90, 0).t(s * b / 2, 0, -.1)
    G_ = lambda x: h + .08 + (b / 2 - abs(x)) * .85
    for z in (-t / 2 - .07, t / 2 - .13):
        k = je(voll=7, pc=7, q=5, pcf=3, qf=3)
        for i in range(k):
            x = -b / 2 + b / k * (i + .5); y0 = .06
            if z > 0 and abs(x) < .33: y0 = .72 + .10 * np.cos(x / .33 * 1.3)
            a += quader(b / k - .008, G_(x) - y0, .05, 'eiche', .005 if pc_() else 0, 1, (HOLZ, HOLZ_H)[i % 2], tl=.5).t(x, (G_(x) + y0) / 2, z)
    first = h + .08 + b / 2 * .85 + .03
    for s in (-1, 1): d = lambda m: m.r(0, 0, 0).r(40.4, 0, 0).r(0, 90 * s, 0).t(0, first, -.1); a += d(dachbretter(t + .30, .88, je(voll=6, pc=5, q=3, pcf=1, qf=1), 7680 + s)); a += d(decke(t + .28, .86, .13, 7682 + s, .03, .07, 14, 9, wild=.4).t(0, 0, .44))
    a += schneelauf([(0, first + .03, z) for z in np.linspace(-.90, .70, je(voll=8, pc=6, q=4, pcf=3, qf=2))], .22, .13, 7685, 2, .2, .05); a += zapfenreihe((-b / 2 - .12, h - .02, .60), (-b / 2 - .12, h - .02, -.75), 7, (.05, .22), .02, 7686) if nah() else M()
    a += quader(b - .08, .05, t - .1, 'seil', 0, 2, '#e0bc78').t(0, .06, -.1); g = rng(7687)
    a += sum((rohr([(x, .08, z), (x + g.uniform(-.1, .1), .11, z + g.uniform(-.12, .12))], .008, 3, 'seil', '#ecc880') for x, z in g.uniform((-.45, -.5), (.45, .75), (je(voll=26, pc=14, q=6, pcf=0, qf=0), 2))), M()); m = husky(7688, '#b8866a').s_(1.05).r(0, 10, 0).t(0, .08, .28); regt(a, m, (0, .08, .28), pulst(.018, 4, 1.6))
    if nah(): a += platte(np.array([(-.24, -.07), (.24, -.07), (.27, 0), (.24, .07), (-.24, .07), (-.27, 0)]), .03, .006 if pc_() else 0, 'eiche', '#f4d0a4').t(0, .98, t / 2 - .10) + sum((rune(k, .09, None, None, HOLZ_D, 'atlas', bett=False).t(-.12 + .12 * i, .98, t / 2 - .065) for i, k in enumerate((1, 5, 3))), M()); a += (rohr([(-.12, 0, 0), (.12, 0, 0)], .018, 7, 'knochen', '#f4e8cc') + sum((kugel(.028, 7 / S.q, 'knochen', '#f4e8cc').t(x, 0, z) for x in (-.13, .13) for z in (-.02, .02)), M())).r(0, 35, 0).t(.62, .06, .85)
    a += rundhaube(.55, .12, 7689, .03, .03, je(voll=22, pc=14, q=8, pcf=6, qf=5), 3, oval=1.3).t(-.85, -.04, -.2) + rundhaube(.45, .10, 7690, .03, .03, je(voll=22, pc=14, q=8, pcf=6, qf=5), 3).t(.72, -.04, -.6)


@modell('Hundeschlitten', 'Hundeschlitten', G, stufen=2, ao=.35, note='Leichter Rennschlitten aus Birkenholz: geschwungene Kufen, Korb mit Fellen, Lenkbogen, Geschirr mit Glöckchen im Schnee; 3,6 × 0,8 × 1,1 m')
def hundeschlitten(a):
    for s in (-1, 1):
        a += rohr(spline([(-1.75, .05, s * .30), (-.6, .035, s * .30), (.7, .035, s * .30), (1.15, .10, s * .30), (1.42, .33, s * .28), (1.40, .52, s * .22)], je(voll=6, pc=3, q=2, pcf=1, qf=1)), 1., quer=recht2d(.055, .045), stoff='eiche', c=HOLZ_H, up=(0, 0, 1), runde=False)
        for x in (-.75, -.15, .50): a += rohr([(x, .05, s * .30), (x - .05, .40, s * .28)], .020, 7, 'eiche', HOLZ, 0) if nah() else M()
        a += rohr(spline([(1.40, .50, s * .24), (.5, .42, s * .28), (-.80, .40, s * .28)], je(voll=4, pc=2, q=1, pcf=1, qf=1)), .024, je(voll=9, pc=7, q=5, pcf=4, qf=3), 'eiche', HOLZ_H); a += rohr(spline([(1.30, .50, s * .26), (.4, .62, s * .31), (-.75, .82, s * .30)], je(voll=4, pc=2, q=1, pcf=1, qf=1)), .020, je(voll=9, pc=7, q=5, pcf=4, qf=3), 'eiche', HOLZ_H)
        a += rohr([(-.80, .05, s * .30), (-.88, .60, s * .29), (-.98, .95, s * .26)], .024, je(voll=9, pc=7, q=5, pcf=4, qf=3), 'eiche', HOLZ)
        if nah(): a += sum((rohr([(x, .42, s * .28), (x - .02, .62 + .10 * (.4 - x), s * .305)], .010, 5, 'eiche', HOLZ) for x in np.linspace(-.6, .9, je(voll=7, pc=6, q=3))), M())
    a += rohr(spline([(-.98, .95, -.26), (-1.05, 1.08, -.14), (-1.07, 1.11, 0), (-1.05, 1.08, .14), (-.98, .95, .26)], je(voll=4, pc=3, q=2, pcf=1, qf=1)), .026, je(voll=9, pc=7, q=5, pcf=4, qf=3), 'eiche', HOLZ) + rohr(spline([(1.40, .50, -.24), (1.60, .40, 0), (1.40, .50, .24)], je(voll=5, pc=3, q=2, pcf=1, qf=1)), .024, je(voll=9, pc=7, q=5, pcf=4, qf=3), 'eiche', HOLZ)
    n = je(voll=6, pc=5, q=4, pcf=2, qf=1); a += sum((quader(2.0, .022, .54 / n - .012, 'eiche', 0, 0, (HOLZ, HOLZ_H)[i % 2], tl=.6).t(.20, .43, -.27 + .54 / n * (i + .5)) for i in range(n)), M())
    if nah(): a += pelz([(-.95, -.40), (.55, -.36), (.75, 0), (.55, .38), (-.92, .42)], .13, FELL_H, 7700, .12, je(voll=.8, pc=.35, q=.2)).t(.1, .46, 0); a += rohr([(-.35, .66, -.24), (-.35, .66, .24)], .13, je(voll=16, pc=11, q=7) / S.q, 'samt', ROT) + sum((rohr(rund_(je(voll=16, pc=10, q=6), .137).dot(A3([1, 0, 0], [0, 0, 1], [0, 1, 0])) + [-.35, .66, z], .013, 5, 'leder', GURT, geschlossen=True) for z in (-.14, .14)), M()); a += kistchen(.40, .28, .42, 7701).t(.62, .45, 0)
    if nah():   # Geschirr: Zugleine mit zwei Schlaufenpaaren, Glöckchen
        a += rohr(spline([(1.60, .40, 0), (1.9, .10, .05), (2.5, .055, -.08), (3.3, .055, .10), (4.0, .055, .0)], je(voll=6, pc=4, q=2)), .014, 5, 'seil', SEIL)
        for x in (2.7, 3.7):
            for s in (-1, 1): q = rund_(je(voll=14, pc=9, q=6), .16, .06, s * .36, x + .2); a += rohr(q, .016, 5, 'leder', ROT, geschlossen=True) + rohr([(x, .055, 0), (x + .12, .06, s * .24)], .010, 4, 'seil', SEIL) + kugel(.026, 8 / S.q, 'metall', GOLD, 1.).t(x + .36, .075, s * .36)
    a += schneelauf([(-1.6, -.01, -.30), (.9, -.01, -.30)], .10, .05, 7702) + schneelauf([(-1.6, -.01, .30), (.9, -.01, .30)], .10, .05, 7703)


@modell('Schlittenlager', 'Unterstand der Schlittenführer', G, stufen=2, ao=.45, note='Offener Unterstand mit verschneitem Pultdach, Geschirre und Schneeschuhe an der Rückwand, Heuballen, Fässer, Säcke, Skier, Wimpelseil; 5,6 × 3,2 × 3,3 m, vorn offen')
def schlittenlager(a):
    b, t = 5.2, 2.6; hv, hh = 2.75, 1.95; neig = np.degrees(np.arctan2(hv - hh, t))
    for x in (-b / 2, 0, b / 2): a += rund_h((x, -.3, t / 2), (x, hv, t / 2), .115, RD, 7710 + int(x)); a += rund_h((x, -.3, -t / 2), (x, hh, -t / 2), .115, RD, 7714 + int(x)); a += rund_h((x, hv - .06, t / 2 + .35), (x, hh - .16, -t / 2 - .35), .08, HOLZ_D, 7718 + int(x))
    for z, y in ((t / 2, hv), (-t / 2, hh)): a += rund_h((-b / 2 - .3, y + .04, z), (b / 2 + .3, y + .04, z), .09, HOLZ_D, 7722)
    l = np.hypot(t + 1.0, (t + 1.0) * (hv - hh) / t); k = lambda m: m.r(neig, 0, 0).r(0, 180, 0).t(0, hv + .16 + .5 * (hv - hh) / t, t / 2 + .5); a += k(dachbretter(b + .8, l, je(voll=18, pc=14, q=8, pcf=4, qf=3), 7725)); a += k(decke(b + .76, l - .04, .26, 7726, .06, .12, 26, 14, wild=.4).t(0, 0, l / 2)); a += zapfenreihe((-b / 2 - .3, hv + .20, t / 2 + .52), (b / 2 + .3, hv + .20, t / 2 + .52), je(voll=30, pc=26, q=13), (.08, .42), .03, 7727) if nah() else M()
    # Rückwand, halbe Seitenwände
    a += blockwand(b, 1.72, .115, [], 7730, .12, fug=nah()).t(0, 0, -t / 2)
    for s in (-1, 1): a += blockwand(t * .55, 1.05, .115, [], 7731 + s, .12, fug=nah()).r(0, 90, 0).t(s * b / 2, 0, -t * .22)
    z = -t / 2 + .16; g = rng(7735)
    if nah():
        for i, x in enumerate((-2.1, -1.55, -1.0)):   # Geschirre hängen, schwingen leicht
            m = sum((rohr([(x + s * .10, 1.55, z + .04), (x + s * .15, 1.2, z + .06), (x + s * .05, .85, z + .06), (x, .78, z + .06)], .014, 5, 'leder', (ROT, NAVY2, ROT)[i]) for s in (-1, 1)), M()) + rohr([(x - .13, 1.2, z + .07), (x + .13, 1.2, z + .07)], .016, 5, 'leder', GURT) + sum((kugel(.022, 7 / S.q, 'metall', GOLD, 1.).t(x + q, 1.18, z + .09) for q in (-.08, 0, .08)), M()); a.teil(m, (x, 1.55, z + .04), pendelt(3, 4, (0, 0, 1), ph=i / 3)); a += rohr([(x, 1.56, z - .08), (x, 1.58, z + .10)], .018, 6, 'eiche', HOLZ_H)
        for x in (.0, .55):   # Schneeschuhe
            Q = [(np.sin(q) * .16 * (1 + .25 * np.cos(q)), -np.cos(q) * .42) for q in np.linspace(0, TAU, je(voll=25, pc=16, q=10))]; a += rohr([(x + u, 1.15 + v, z + .06) for u, v in Q], .014, 5, 'eiche', HOLZ_H, geschlossen=True) + sum((rohr([(x - .15, 1.15 + v, z + .06), (x + .15, 1.15 - v * .4, z + .06)], .005, 3, 'seil', SEIL) for v in np.linspace(-.28, .28, je(voll=7, pc=5, q=3))), M())
        for i, x in enumerate((1.05, 1.2, 1.5, 1.65)): a += rohr(spline([(x, .02, z + .42), (x, .9, z + .22), (x, 1.75, z + .10), (x, 1.95, z + .20)], je(voll=4, pc=2, q=1)), 1., quer=recht2d(.075, .018), stoff='eiche', c=(ROT, '#c8b088')[i // 2], up=(0, 0, 1), runde=False)
    # Heu, Fässer, Säcke, Kiste
    for i, (x, y, w) in enumerate(((1.95, .0, 6), (1.90, .48, -5))): m = quader(.95, .46, .55, 'seil', .05 if nah() else 0, 0, '#e4c070', tl=.25).t(0, .24, 0); a += m.r(0, w, 0).t(x, y, -.62); a += sum((quader(.03, .48, .57, 'seil', 0, 1, '#a87848').t(q, .24, 0) for q in (-.25, .25)), M()).r(0, w, 0).t(x, y, -.62) if nah() else M()
    a += fass_(.30, .80, HOLZ, False, 7740).t(-2.15, 0, -.35) + sack(.44, 7741).t(-1.45, 0, -.70) + sack(.38, 7742, '#b89868').r(0, 40, 0).t(-1.0, 0, -.78) + kistchen(.70, .44, .46, 7743).r(0, 8, 0).t(.35, 0, -.72); lampe(a, (0, hv - .12, t / 2 + .20), .13, .26, 5, 3)
    if nah():
        for s in (-1, 1): p0 = A3(s * b / 2, hv + .05, t / 2 + .12); p1 = A3(0, hv - .02, t / 2 + .14); se, W = wimpelseil(p0, p1, je(voll=9, pc=8, q=5), .30, 7745 + s, b=.20, h=.24); a += se; tuchgruppen(a, W, je(voll=3, pc=2, q=1), (1, 0, 0), 20, 4)
    a += schneelauf([(-2.6, -.02, -t / 2 - .35), (0, 0, -t / 2 - .42), (2.7, -.02, -t / 2 - .30)], .60, .42, 7748, 2, .35, .15) + schneeboden(.8, .10, 7749, .6).t(2.7, 0, 1.0)


# ================================================================ Kleinteile
@modell('Skistaender', 'Skiständer', G, stufen=2, ao=.35, note='Balkenständer mit drei Paar Skiern, Stöcken und Fellmütze; 1,8 × 0,7 × 1,9 m')
def skistaender(a):
    for x in (-.8, .8): a += rund_h((x, -.2, 0), (x, 1.15, 0), .06, HOLZ_D, 7760) + rund_h((x, .02, .32), (x, .06, -.32), .05, HOLZ, 7761, enden=nah())
    for y in (.55, 1.10): a += rund_h((-.95, y, .0), (.95, y, .0), .042, HOLZ, 7762)
    a += decke(1.8, .10, .06, 7763, .02, .04, 12, 3).t(0, 1.14, 0)
    for i, x in enumerate((-.58, -.44, -.08, .06, .42, .56)): c = (ROT, NAVY2, '#e0c088')[i // 2]; a += rohr(spline([(x, 0, .26), (x, .7, .13), (x, 1.70, .02), (x, 1.86, .06), (x, 1.92, .14)], je(voll=5, pc=3, q=2, pcf=1, qf=1)), 1., quer=recht2d(.085, .02), stoff='eiche', c=c, up=(0, 0, 1), runde=False); a += quader(.10, .05, .05, 'metall', 0, 0, EI).t(x, .75, .14) if nah() else M()
    if nah():
        for x in (-.26, .24, .72): a += rohr([(x, 0, .22), (x, 1.30, .08)], .012, 6, 'eiche', HOLZ_H) + dreh([(.06, .10), (.065, .11), (.06, .12)], 12 / S.q, 'leder', GURT, laengs=False).t(x, 0, .21) + kugel(.02, 7 / S.q, 'metall', GOLD, 1.).t(x, 1.32, .08)
        a += dreh(spline([(.13, 0), (.15, .03), (.14, .07), (.13, .11), (.09, .19), (0, .22)], 2), 14 / S.q, 'fell', '#a87850').t(-.80, 1.14, 0)
    a += schneeboden(.95, .08, 7764, .5)


@modell('Fellrahmen', 'Fellrahmen', G, stufen=2, ao=.35, note='Birkenrahmen mit aufgespanntem Rentierfell, Federn wehen; 1,7 × 0,6 × 2 m')
def fellrahmen(a):
    for x in (-.72, .72): a += rund_h((x * 1.10, -.2, 0), (x * .95, 2.02, -.10), .045, '#e8dcd0', 7770) + (rund_h((x * 1.0, .02, -.62), (x * .97, 1.45, -.06), .035, HOLZ, 7771) if nah() else M())
    for y in (.32, 1.82): a += rund_h((-.92, y, -.03), (.92, y, -.03), .042, '#e8dcd0', 7772)
    U = [(0, .60), (.10, .58), (.20, .44), (.46, .56), (.50, .44), (.34, .26), (.32, -.18), (.52, -.42), (.44, -.54), (.18, -.44), (0, -.56), (-.18, -.44), (-.44, -.54), (-.52, -.42), (-.32, -.18), (-.34, .26), (-.50, .44), (-.46, .56), (-.20, .44), (-.10, .58)]
    m = pelz(U, .03, ['#8a6450', '#c89c78', '#f4e4c8'], 7773, .07, je(voll=.7, pc=.3, q=.15)); m.U = uv('fell', m.P[:, 0] + .1 * np.sin(5 * m.P[:, 2]), m.P[:, 2] + 2, .1, .13); m = m + M(m.P * [1, -.2, 1], -m.N, m.U, m.C * .8, m.G, m.F[:, ::-1]) if nah() else zwei(m); a += m.r(-90, 0, 0).t(0, 1.06, .0) if True else M()
    if nah():
        for x, z in U[1::je(voll=2, pc=2, q=4)]: e = A3(np.clip(x * 1.9, -.80, .80), np.clip(1.06 - z * 1.0 * -1.35, .34, 1.80), -.03); a += rohr([(x, 1.06 + z, .01), e], .006, 4, 'seil', SEIL)
        W = [(platte(np.array([(-.02, 0), (.02, 0), (.045, -.16), (0, -.30), (-.045, -.16)]), .006, 0, 'halm', ('#f4f0e8', '#c84050', '#4a6cb0')[i % 3]).t(x, 1.80, .02), (x, 1.80, .02)) for i, x in enumerate((-.86, -.78, .78, .86))]; tuchgruppen(a, W, 2, (1, 0, 0), 24, 5)
    a += schneeboden(.95, .08, 7774, .5) + decke(1.7, .10, .05, 7775, .012, .03, 10, 3).t(0, 1.86, -.03)


@modell('Fahnenreihe', 'Wimpelseil zwischen Masten', G, stufen=2, ao=.3, note='Zwei Masten mit Steinhaufen, doppelt gespannte bunte Fähnchen flattern; 9 × 1 × 4,2 m, darunter frei')
def fahnenreihe(a):
    g = rng(7780)
    for s in (-1, 1):
        a += rund_h((s * 4.3, -.4, 0), (s * 4.15, 4.0, 0), .075, HOLZ, 7781); a += kugel(.10, je(voll=14, pc=9, q=6, pcf=5, qf=4) / max(S.q, 1e-6), 'metall', GOLD, 1.).t(s * 4.14, 4.08, 0)
        for i in range(je(voll=9, pc=8, q=5, pcf=4, qf=3)): w = i * 2.4; q = g.uniform(.16, .26); r = .30 if i < 6 else .10; a += klotz((q, q * .7, q * .85), 7782 + i, je(voll=9, pc=8, q=7, pcf=6, qf=6), FELS[0], FELS[1], g=2).r(0, g.uniform(0, 360), 0).t(s * 4.3 + np.cos(w) * r, .10 if i < 6 else .34, np.sin(w) * r)
        a += rundhaube(.42, .16, 7790 + s, .03, .05, je(voll=20, pc=13, q=8, pcf=6, qf=5), 3).t(s * 4.3, .32, 0)
    for j, (y, d, n) in enumerate(((3.85, .85, 17), (3.0, .60, 15))): n = je(voll=n, pc=n - 1, q=n - 5, pcf=8, qf=6); se, W = wimpelseil((-4.15, y, 0), (4.15, y, 0), n, d, 7791 + j, b=.36 * 17 / n if fern() else .36, h=.44); a += se; tuchgruppen(a, W, je(voll=4, pc=3, q=2), (1, 0, 0), 22, 4)

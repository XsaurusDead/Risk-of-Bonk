"""Neue Bauten der Wiese: Windmühle, Pilzhaus, Bienenkörbe, Vogelscheuche, Heu, Vogelhaus, Blumenwagen, Rast, Ballon."""
from teile import *
from natur import *
from gestein import *
from dach import *
from grund import leihen
from asset import dreht, pendelt, schwebt, dampft, flackert, pulst
D = leihen('m_dorf'); MS = leihen('m_steine')
holz, nieten, ringband, eimer, tuffs = D.holz, D.nieten, D.ringband, D.eimer, MS.tuffs
DUNKEL, MITTEL, HELL, EI, EI2 = D.DUNKEL, D.MITTEL, D.HELL, D.EI, D.EI2
STROH = ['#a8782c', '#d8a840', '#f4d070', '#fff0b0']; ST = ['#b8a8a0', '#ccbca8', '#a89ca0', '#d8cab4']
rng = np.random.default_rng


def steinring(R, y0, h, n, seed, farben=ST, dick=.17, ver=0.0, frei=None, moos=.4, kegel=0.0):
    """Eine runde Lage Bruchsteine mit Halbmesser R (außen); frei(winkel) lässt Öffnungen."""
    g = rng(seed); m = M()
    for k in range(n):
        w = (k + ver) * TAU / n
        if frei and frei(w): continue
        b = TAU * R / n * .955; m = m + brocken((b / 2, h / 2 - .004, dick), seed * 31 + k, je(voll=6, pc=6, q=8), 18, 3, .05, (.92, 1.05), .018, farben[int(g.integers(len(farben)))], moos=MOOS, mh=moos, nmin=2).r(-np.degrees(np.arctan(kegel)), 0, 0).r(0, 90 - np.degrees(w), 0).t(np.cos(w) * (R - dick), y0 + h / 2, np.sin(w) * (R - dick))
    return m


def strohbund(P0, P1, r, n, seed, farben=STROH, buschig=.35):
    """Büschel Stroh von P0 nach P1, am Ende aufgefächert."""
    g = rng(seed); n = max(6, int(n * {'voll': 1, 'pc': .5, 'q': .26}.get(S.art, .10))); P0, P1 = a3(P0), a3(P1); d = P1 - P0; l = np.linalg.norm(d); u = d / l; x = norm(np.cross(u, [.3, .2, 1.0])); y = np.cross(u, x); w = g.uniform(0, TAU, n); q = np.sqrt(g.uniform(0, 1, n)) * r; aus = x * np.cos(w)[:, None] + y * np.sin(w)[:, None]
    A = P0 + aus * q[:, None] * .75; L = norm(u + aus * buschig * g.uniform(.2, 1, (n, 1))); return blaetter(A, L, aus, l * g.uniform(.85, 1.15, n), r * .34 * (1 if S.art == 'voll' else 1.6), rampe(farben, g.uniform(.15, .95, n)), 'lanze', je(voll=2, pc=1, pcm=0), 'stroh', 'gras', .5, g, falz=.2, haeng=.10)


def a3(p): return np.asarray(p, float)


# ---------------------------------------------------------------- Windmühle
@modell('Windmuehle', 'Windmühle', 'Bauten', stufen=2, ao=.8, note='Flügel drehen sich, Tücher flattern, Säcke und Mühlstein vor der Tür')
def windmuehle(a):
    g = rng(1); H, R0, R1 = 6.3, 2.35, 1.62; n = je(voll=17, pc=13, q=8, pcf=8, qf=5); f = lambda y: R0 + (R1 - R0) * (y / H) ** .85; tuer = lambda w: abs(np.arctan2(np.sin(w - np.pi / 2), np.cos(w - np.pi / 2))) * 2.2 < .70
    if fern(): a += dreh([(R0 + .10, -.1), (f(1.2), 1.2), (f(3), 3), (R1, H)], 14, 'stein', '#c4b4a4', hart=60)
    else:
        for i in range(n):
            y = H * i / n; a += steinring(f(y + H / n / 2) + (.10 if i == 0 else 0), y, H / n, je(voll=26, pc=19, q=12) - i // 4, 100 + i, ver=.5 * (i % 2), frei=(lambda w, y=y: y < 2.0 and tuer(w)), moos=1.1 if i < 3 else .25, kegel=(R0 - R1) / H)
        a += dreh([(R0 - .30, 0), (R1 - .30, H)], 30, 'stein', '#8c7f78', laengs=False)
    for y, d in ((3.55, .14), (H + .02, .12)): a += dreh([(f(y) - .04, y - .10), (f(y) + d, y - .08), (f(y) + d + .02, y + .02), (f(y) + d, y + .09), (f(y) - .04, y + .10)], je(voll=48, pc=30, q=16) / S.q if not fern() else 12, 'stein', '#dccdb4', hart=30, laengs=False)
    # Tür mit Steinbogen, Vordach, Stufe
    z = f(1.0) - .10; b = .62
    for i in range(3): a += quader(b * 2 / 3 - .012, 2.0 - .06 * abs(i - 1), .06, 'eiche', .010, 1, ['#3f9ab0', '#4cb0c8', '#3f9ab0'][i]).t((i - 1) * b * 2 / 3, 1.0 - .03 * abs(i - 1), z)
    for y in (.45, 1.55): a += quader(1.10, .07, .02, 'metall', .006, 0, EI2, g=.6).t(0, y, z + .04)
    a += dreh([(0, .05), (.035, .035), (.045, 0)], 14, 'metall', GOLD, 1.0).r(90, 0, 0).t(.42, 1.0, z + .04)
    for s in (-1, 1): a += sum((brocken((.15, .20, .17), 60 + i + s * 9, 8, 18, 3, .05, (.92, 1.05), .02, ST[i % 4], moos=MOOS, mh=.6, nmin=2).t(s * .80, .20 + i * .405, z + .02) for i in range(5)), M())
    for i in range(7): w = np.pi * (i + .5) / 7; a += brocken((.15, .16, .17), 80 + i, 8, 18, 3, .05, (.92, 1.05), .02, ST[(i + 1) % 4], nmin=2).r(0, 0, np.degrees(w) - 90).t(np.cos(w) * .80, 2.02 + np.sin(w) * .52, z + .02)
    a += brocken((.85, .11, .42), 95, 12, 18, 4, .05, (.94, 1.05), .015, '#c8b8a4', moos=MOOS, mh=1.1, nmin=2).t(0, .06, z + .38); a += brocken((.70, .10, .28), 96, 12, 18, 4, .05, (.94, 1.05), .015, '#d8c8b0', nmin=2).t(0, .20, z + .22)
    # Fenster mit Licht
    for w, y in ((90, 4.75), (20, 2.7), (160, 2.7), (-60, 4.2), (-120, 2.4)):
        r = f(y); q = scheibe(.52, .72, .0); q = q + holz((0, -.36, .02), (0, .36, .02), .05, .05, HELL) + holz((-.26, 0, .02), (.26, 0, .02), .05, .05, HELL)
        for s in (-1, 1): q = q + holz((s * .30, -.42, .03), (s * .30, .42, .03), .10, .14, MITTEL) + holz((-.38, s * .42, .04), (.38, s * .42, .04), .11, .18, MITTEL)
        for s in (-1, 1): q = q + quader(.30, .80, .035, 'metall', .008, 1, '#f07058').t(s * .50, 0, .05).r(0, 0, 0)
        a += q.r(-np.degrees((R0 - R1) / H), 0, 0).t(0, y, r + .01).r(0, 90 - w, 0)
    # Umgang aus Dielen mit Geländer
    ry = 3.62; ra = f(ry) + .95; n = je(voll=36, pc=24, q=14, pcf=8, qf=6)
    for k in range(n): w = 360 * k / n; a += quader(TAU * ra / n * .93, .055, 1.0, 'eiche', .008 if S.art == 'voll' else 0, 2, [HELL, MITTEL, HELL, '#e0b080'][k % 4]).t(0, ry, ra - .5).r(0, w, 0)
    for k in range(je(voll=12, pc=12, q=8, pcf=0, qf=0)):
        w = 30 * k * 12 / je(voll=12, pc=12, q=8) + 15; a += (holz((0, ry - .03, ra - .08), (0, ry + .88, ra - .08), .09, .09, MITTEL) + holz((0, ry - .95, f(ry - .95) - .02), (0, ry - .06, ra - .15), .10, .10, DUNKEL)).r(0, w, 0)
    for y in (.45, .86): a += rohr([(np.cos(t) * (ra - .08), ry + y, np.sin(t) * (ra - .08)) for t in np.linspace(0, TAU, je(voll=49, pc=37, q=17, pcf=9, qf=7))], .035, 8, 'eiche', HELL, geschlossen=True)
    # Kappe: Kegeldach aus Schindeln, etwas nach vorn gezogen
    B, hk = 2.12, 2.35; L = np.hypot(B, hk)
    def ort(s, x):
        q = s / L; w = x; r = max(.02, B * (q ** .88)); d = a3([np.sin(w), 0, np.cos(w)]); p = d * r + a3([0, H + .10 + hk * (1 - q) - .10 * np.sin(np.pi * q), 0]); T = norm(d * B + a3([0, -hk, 0])); return p, T, norm(d * hk + a3([0, B, 0]))
    for k in range(4): a += ziegeldach(ort, L, TAU / 4, 13, 9, ['#4cb0c8', '#68c4d8', '#3694ae', '#88d6e4', '#2c829c'], 140 + k, moos=.20).r(0, 90 * k, 0)
    a += dreh([(0, H + hk + .10), (.05, H + hk), (B * .98, H + .14), (B * .94, H + .02), (0, H + .02)][::-1], je(voll=40, pc=26, q=14) / S.q if not fern() else 10, 'eiche', '#6c4a3a', laengs=False)
    a += dreh(spline([(0, 1.05), (.012, .80), (.06, .52), (.03, .42), (.09, .28), (.05, .14), (.13, 0)], 3), 16, 'metall', GOLD, 1.0, hart=60).t(0, H + hk - .02, 0)
    # Wetterfahne in Hahnform dreht im Wind
    F = np.array([(-.42, .02), (-.30, .16), (-.44, .34), (-.24, .28), (-.10, .14), (.08, .16), (.16, .36), (.24, .42), (.32, .34), (.40, .30), (.30, .24), (.24, .06), (.06, -.06), (-.14, -.06)]); a.teil(platte(F, .022, .004, 'metall', '#f0bc4a', 1.0).t(0, 0, -.011) + rohr([(-.50, -.10, 0), (.55, -.10, 0)], .014, 7, 'metall', GOLD, 1.0) + dreh([(0, .16), (.06, 0), (0, -.02)], 8, 'metall', GOLD, 1.0).r(0, 0, -90).t(.58, -.10, 0), (0, H + hk + .98, 0), pendelt(38, 2, (0, 1, 0)))
    a.teile[-1]['m'] = a.teile[-1]['m'].t(0, H + hk + 1.08, 0)
    # Flügelkreuz: Welle, Nabe, vier Gatterflügel mit Segeltuch
    zf = R1 + .62; y0 = H + .62; a += rohr([(0, y0, R1 - .5), (0, y0, zf - .05)], .16, 14, 'eiche', DUNKEL); a += holz((0, y0 - .30, R1 + .02), (0, y0 + .42, R1 + .02), .74, .30, MITTEL, f=.03)
    K = dreh([(0, .26), (.10, .25), (.20, .14), (.22, -.06), (.14, -.14), (0, -.14)], 18, 'metall', EI2, .7, hart=40).r(90, 0, 0).t(0, 0, .06); K = K + dreh([(0, .13), (.05, .11), (.085, .02), (0, 0)], 12, 'metall', GOLD, 1.0).r(90, 0, 0).t(0, 0, .30)
    for k in range(4):
        FL = holz((0, .10, 0), (0, 4.35, .02), .15, .13, MITTEL, f=.02); nq = je(voll=12, pc=9, q=5, pcf=3, qf=2)
        for i in range(nq): y = .95 + 3.25 * i / (nq - 1); FL = FL + holz((-.20, y, .03), (.92, y, .03), .055, .045, HELL)
        for x in (-.18, .34, .90): FL = FL + holz((x, .90, .055), (x, 4.24, .055), .05, .04, HELL)
        c = ['#fff4dc', '#ff8a6a']; nu, nv = je(voll=14, pc=8, q=4, pcf=2, qf=2), je(voll=40, pc=22, q=8, pcf=4, qf=2); tu = flaeche(lambda u, v: np.stack([-.14 + 1.02 * u, 1.0 + 3.18 * v, .085 + .16 * np.sin(np.pi * u) * np.sin(np.pi * v) + .010 * np.sin(v * 40)], -1), nu / S.q if not fern() else nu, nv / S.q if not fern() else nv, 'samt', c[0], dick=.012, minu=nu, minv=nv); st = (np.floor(np.clip((tu.P[:, 1] - 1.0) / 3.18, 0, .999) * 6) % 2)[:, None]; tu.C = tu.C * (1 - st) + tu.C * (lin(c[1]) / np.maximum(lin(c[0]), .01)) * st; FL = FL + tu.stoff('farbe') if False else FL + tu
        if nah(): FL = FL + sum((rohr([(x, y, .04), (x, y, .115)], .016, 6, 'seil', '#ffeab8') for x in (-.13, .88) for y in np.linspace(1.05, 4.1, 5)), M())
        K = K + FL.r(0, 9, 0).r(0, 0, 90 * k + 20)
    a.teil(K.t(0, y0, zf), (0, y0, zf), dreht(-1, (0, 0, 1)))
    # Vor der Tür: Mehlsäcke, Mühlstein, Mistgabel, Grasbüschel
    def sack(s, c='#f0dcb0'): q = dreh([(0, .60), (.05, .60), (.10, .57), (.055, .50), (.16, .44), (.23, .30), (.25, .14), (.20, .01), (0, 0)], 20, 'samt', c, hart=170, mod=lambda w, y: 1 + .05 * np.sin(5 * w + s) + .03 * np.sin(9 * w)) if False else dreh([(0, .60), (.05, .60), (.10, .57), (.055, .50), (.16, .44), (.23, .30), (.25, .14), (.20, .01), (0, 0)], 20, 'samt', c, hart=170); return wackel(q, .012, 9, s) + reif_(.058, .50, .016)
    if not fern():
        for x, zz, r, s in ((1.35, 2.05, 10, 1), (1.72, 1.72, -20, 2), (1.55, 1.98, 40, 3)): a += sack(s, ['#f0dcb0', '#e4cc9c', '#fbeccb'][s - 1]).r(0, r, 0).t(x, .0 if s < 3 else .56, zz if s < 3 else 1.90)
        ms = dreh([(.12, .09), (.52, .09), (.55, .07), (.55, -.07), (.52, -.09), (.12, -.09), (.12, .09)], je(voll=40, pc=24, q=14) / S.q, 'stein', '#d0c4b4', hart=30, laengs=False) + sum((quader(.36, .012, .022, 'stein', 0, 0, '#8c8078').t(.33, .092, 0).r(0, 45 * i + 10, 0) for i in range(8)), M()); a += ms.r(0, 0, 76).r(0, 60, 0).t(-1.78, .53, 1.85)
        tuffs(a, [(-2.2, 0, 1.2), (2.35, 0, .9), (-1.2, 0, 2.35), (.95, 0, 2.5), (2.3, 0, -1.1), (-2.3, 0, -1.0), (0, 0, -2.5)], .34, 12, 7)


def reif_(r, y, d, c='#e8b868'): return rohr([(np.cos(t) * r, y, np.sin(t) * r) for t in np.linspace(0, TAU, 13)], d, 6, 'seil', c, geschlossen=True)


# ---------------------------------------------------------------- Pilzhaus der Wichtel
@modell('Pilzhaus', 'Wichtelhaus im Pilz', 'Bauten', stufen=2, ao=.6, note='Rauch steigt auf, Laterne schaukelt, Pilze wiegen sich, Fenster leuchten')
def pilzhaus(a):
    f = lambda y: .94 + .18 * np.exp(-((y - .10) / .35) ** 2) - .10 * np.sin(np.pi * min(1, y / 2.0)); nn = je(voll=56, pc=34, q=16, pcf=9, qf=7) / (S.q if not fern() else 1)
    a += dreh([(f(y), y) for y in np.linspace(-.05, 1.75, je(voll=22, pc=12, q=6, pcf=3, qf=3))][::-1], nn, 'pilz', '#fff0d4', hart=170).verlauf('#e2c090', '#fff6e2') if False else dreh([(f(y), y) for y in np.linspace(2.05, -.05, je(voll=22, pc=12, q=6, pcf=3, qf=3))], nn, 'pilz', '#fbe8c8', hart=170)
    # Hut mit Lamellen, Flecken und weicher Krempe
    kap = spline([(0, 3.25), (.55, 3.16), (1.10, 2.86), (1.50, 2.40), (1.68, 2.02), (1.64, 1.88), (1.42, 1.90)], je(voll=6, pc=3, q=2, pcf=1, qf=1)); hut = dreh(kap, nn * 1.2, 'pilz', '#e84a30', hart=170); y = hut.P[:, 1:2]; hut.C = hut.C * (.62 + .50 * np.clip((y - 1.85) / 1.3, 0, 1)); a += hut
    a += dreh([(1.42, 1.90), (1.1, 1.98), (.80, 2.04)], nn, 'lamelle', '#ffe2b4', hart=170); g = rng(5); hoehe = lambda r: float(np.interp(r, [0, .55, 1.10, 1.50, 1.68], [3.25, 3.16, 2.86, 2.40, 2.02]))
    for i in range(je(voll=17, pc=17, q=10, pcf=6, qf=5)):
        r = [.20, .62, .96, 1.24, 1.46][i % 5] + g.uniform(-.08, .08); w = i * 2.4 + g.uniform(-.2, .2); y = hoehe(r); n_ = norm(a3([(hoehe(r - .05) - hoehe(r + .05)) / .1, 1.0, 0])); u = kugel(1.0, je(voll=14, pc=9, q=6) / S.q if not fern() else 5, 'pilz', '#fff6e4').s_(.20 - .05 * r * .5, .05, .17 - .04 * r * .5); u = u.r(0, 0, -np.degrees(np.arctan2(n_[0], n_[1]))).t(r, y + .005, 0); a += u.r(0, -np.degrees(w), 0)
    # runde Tür, Rahmen, Beschlag, Stufen
    z = f(.7) + .02; T = kreis2d(.46, 30, .60); a += platte(T, .06, .012, 'eiche', '#5cc0a0').t(0, .66, z - .02); a += sum((quader(.012, 1.05 - .25 * abs(i), .012, 'eiche', 0, 1, '#2f7a64').t(i * .16, .66, z + .042) for i in (-2, -1, 0, 1, 2)), M())
    a += rohr([(np.cos(t) * .52, .66 + np.sin(t) * .66, z + .02) for t in np.linspace(0, TAU, je(voll=41, pc=25, q=13, pcf=9, qf=7))], .072, 10, 'eiche', HELL, geschlossen=True); a += dreh([(0, .06), (.04, .04), (.05, 0)], 12, 'metall', GOLD, 1.0).r(90, 0, 0).t(.30, .62, z + .04)
    for i, (b, t_, y) in enumerate(((.62, .30, .03), (.48, .20, .13))): a += brocken((b, .075, t_), 210 + i, 12, 18, 4, .05, (.92, 1.05), .015, '#d0c0ac', moos=MOOS, mh=1.1, nmin=2).t(0, y, z + .34 - .14 * i)
    for w, y, s in ((62, 1.05, 1), (-58, 1.0, 1), (150, 1.0, 1), (-140, 1.05, 1)):   # runde Fenster
        q = platte(kreis2d(.24, je(voll=26, pc=16, q=10)), .012, 0, 'weiss', None).t(0, 0, .0); q.C = np.tile(SCHEIBE, (len(q.P), 1)); q = q.stoff('fenster'); q = q + rohr([(np.cos(t) * .26, np.sin(t) * .26, .02) for t in np.linspace(0, TAU, je(voll=29, pc=17, q=11, pcf=7, qf=7))], .045, 8, 'eiche', HELL, geschlossen=True) + holz((0, -.24, .035), (0, .24, .035), .035, .035, MITTEL) + holz((-.24, 0, .035), (.24, 0, .035), .035, .035, MITTEL)
        a += q.t(0, y, f(y) + .015).r(0, w, 0)
    # Fenster im Hut mit Gaube, krummer Schornstein mit Rauch
    q = platte(kreis2d(.21, je(voll=24, pc=14, q=9)), .012, 0, 'weiss', None); q.C = np.tile(SCHEIBE, (len(q.P), 1)); a += (q.stoff('fenster') + rohr([(np.cos(t) * .23, np.sin(t) * .23, .02) for t in np.linspace(0, TAU, je(voll=27, pc=15, q=9, pcf=7, qf=7))], .045, 8, 'eiche', HELL, geschlossen=True) + dreh([(0, .02), (.25, .02), (.27, -.10), (.27, -.50), (0, -.50)], 18, 'pilz', '#e84a30').r(90, 0, 0).t(0, 0, -.04)).r(-14, 0, 0).t(.0, 2.56, 1.36)
    a += rohr(spline([(-.70, 2.55, -.35), (-.76, 3.05, -.38), (-.68, 3.35, -.36), (-.82, 3.66, -.42)], 4), .15, 12, 'stein', '#c8a890'); a += dreh([(.12, .10), (.21, .10), (.23, .03), (.20, -.05), (.12, -.05)], 14, 'metall', EI2, .5).r(0, 0, 12).t(-.84, 3.69, -.42)
    if nah():
        for i in range(3): a.teil(kugel(.13, 9, 'weiss', '#f4f0ea').s_(1, .85, 1).t(-.85, 3.86, -.42), (-.85, 3.86, -.42), dampft(1.3, 2, 1.9, ph=i / 3))
    a.teil(D.laterne_klein(.8) if False else _laterne().t(.86, 1.42, z + .02), (.86, 1.72, z + .02), pendelt(7, 3, (0, 0, 1))); a += rohr(spline([(.62, 1.62, z - .32), (.74, 1.84, z - .14), (.86, 1.84, z + .0), (.86, 1.72, z + .02)], 4), .016, 7, 'metall', EI2, .6)
    # Garten: kleine Pilze, Zaunlatten, Briefkasten, Beet
    for i, (x, zz, h, r, c) in enumerate(((-1.35, .75, .46, .22, '#f08a3c'), (-1.62, .35, .30, .16, '#f0b04a'), (1.45, .55, .40, .20, '#e84a30'), (1.20, .95, .24, .13, '#f08a3c'), (-1.0, -1.35, .52, .26, '#e84a30'), (1.5, -.7, .34, .17, '#f0b04a'))): a.wiege(_pilz(h, r, c).t(x, 0, zz), (x, 0, zz), 2.0, 2 + i % 3, ph=i * .21)
    a += holz((1.02, 0, 1.55), (1.02, .72, 1.55), .06, .06, MITTEL); a += (dreh([(.12, .11), (.12, -.11)], 14, 'metall', '#4cb0c8').r(90, 0, 0) + quader(.24, .12, .22, 'metall', .01, 0, '#4cb0c8').t(0, -.06, 0) + quader(.015, .10, .05, 'metall', 0, 0, '#ff6a50').t(.135, .04, 0)).t(1.02, .84, 1.55)
    if not fern():
        for k in range(9): w = np.radians(118 + k * 17); a += holz((np.cos(w) * 1.95, -.03, np.sin(w) * -1.95 * -1 if False else np.sin(w) * 1.95), (np.cos(w) * 1.95, .34 + .04 * (k % 2), np.sin(w) * 1.95), .10, .035, [HELL, MITTEL][k % 2], n=(np.cos(w), 0, np.sin(w)))
        a += rohr([(np.cos(np.radians(110 + k * 13)) * 1.93, .22, np.sin(np.radians(110 + k * 13)) * 1.93) for k in range(12)], .018, 6, 'eiche', HELL)
    tuffs(a, [(-1.7, 0, 1.0), (1.7, 0, 1.1), (-1.5, 0, -.8), (1.2, 0, -1.4), (0, 0, -1.6)], .28, 10, 17)


def _pilz(h, r, c):
    n = je(voll=26, pc=16, q=9, pcf=6, qf=5) / (S.q if not fern() else 1); m = rohr(spline([(0, -.02, 0), (r * .12, h * .5, 0), (0, h * .92, 0)], je(voll=4, pc=3, q=2, pcf=1)), lambda t: r * (.30 - .10 * t), max(5, n * .4), 'pilz', '#fff2dc'); k = dreh(spline([(0, h * 1.22), (r * .55, h * 1.14), (r * .95, h * .92), (r, h * .80), (r * .90, h * .78)], je(voll=4, pc=3, q=2, pcf=1)), n, 'pilz', c, hart=170); m = m + k + dreh([(r * .90, h * .78), (r * .25, h * .90)], n, 'lamelle', '#ffe2b4', hart=170); g = rng(int(h * 1000))
    if not fern():
        for i in range(6): w = i * 1.9 + g.uniform(-.3, .3); q = [.15, .5, .78][i % 3]; m = m + kugel(1, 7 / S.q if S.art != 'voll' else 9, 'pilz', '#fff6e4').s_(r * .13, r * .04, r * .12).r(0, 0, -45 * q).t(r * q, h * (1.22 - .26 * q ** 2.2), 0).r(0, np.degrees(w), 0)
    return m


def _laterne():
    m = dreh([(.10, .03), (.12, 0), (.12, -.02), (0, -.02)], 8, 'metall', EI2, .6, hart=20) + dreh([(0, .30), (.02, .28), (.13, .20), (.12, .185), (0, .185)], 8, 'metall', EI2, .6, hart=20) + sum((rohr([(np.cos(w) * .098, .02, np.sin(w) * .098), (np.cos(w) * .098, .19, np.sin(w) * .098)], .009, 5, 'metall', EI2, .6) for w in np.arange(4) * TAU / 4), M()); f = kugel(.055, 9, 'weiss', '#ffd070').s_(1, 1.35, 1).t(0, .10, 0); return m + f.stoff('flamme')


# ---------------------------------------------------------------- Bienenkörbe
@modell('Bienenkoerbe', 'Bienenkörbe', 'Bauten', stufen=2, ao=.4, note='Bienen kreisen um drei geflochtene Körbe, Honigtöpfe auf der Bank')
def bienen(a):
    a += holz((-1.25, .50, 0), (1.25, .50, 0), .62, .07, HELL, n=(0, 1, 0)); a += holz((-1.2, .30, .22), (1.2, .30, .22), .09, .05, MITTEL)
    for x in (-1.05, 1.05):
        for z in (-.22, .22): a += holz((x * 1.04, -.04, z * 1.2), (x, .47, z), .09, .09, DUNKEL)
    def korb(h, r, c, s):
        n = je(voll=13, pc=10, q=6, pcf=4, qf=3); m = M(); pr = lambda t: r * np.sqrt(np.clip(1 - t ** 2.4, 0, 1)) * (1 + .03 * np.sin(3 * t)); k = je(voll=41, pc=25, q=13, pcf=9, qf=7)
        for i in range(n): t = (i + .3) / n; R = max(.03, pr(t)); m = m + rohr([(np.cos(w) * R, h * t + .02, np.sin(w) * R) for w in np.linspace(0, TAU, k)], h / n * .62, je(voll=9, pc=7, q=5, pcf=4, qf=4) / (S.q if not fern() else 1), 'stroh', [c, '#e8b84c', '#d8a038'][i % 3], geschlossen=True)
        m = m + kugel(.075, je(voll=14, pc=9, q=7) / (S.q if not fern() else 2), 'stroh', '#e8b84c').s_(1, .75, 1).t(0, h + .02, 0); m = m + platte(kreis2d(.075, 14, .055), .05, 0, 'erde', '#2a1a14').t(0, .11, r - .012); m = m + rohr([(np.cos(w) * .085, .11 + np.sin(w) * .062, r + .035) for w in np.linspace(0, TAU, 15)], .016, 6, 'stroh', '#fff0b0', geschlossen=True); return m
    for i, (x, h, r) in enumerate(((-.78, .62, .33), (.02, .80, .40), (.82, .56, .31))): a += korb(h, r, ['#d8a038', '#e8b84c', '#c89030'][i], i).r(0, [12, 0, -14][i], 0).t(x, .535, 0)
    def topf(c): return dreh(spline([(.055, .16), (.062, .16), (.055, .13), (.085, .08), (.075, .01), (0, 0)], 3), 18, 'weiss', c, hart=170) + dreh([(0, .135), (.05, .135)][::-1], 14, 'weiss', '#ffb020', laengs=False) + reif_(.062, .135, .010)
    if not fern(): a += topf('#f4ead8').t(-.36, .535, .20) + topf('#8ad0e0').t(.44, .535, .19); a += rohr([(-.36, .60, .20), (-.28, .84, .16)], .010, 6, 'eiche', HELL)
    if nah():
        g = rng(9)
        for i in range(je(voll=11, pc=9, q=5)):
            x = [-.78, .02, .82][i % 3]; R = g.uniform(.30, .62); y = g.uniform(.75, 1.45); w = g.uniform(0, TAU); s = 1 if i % 2 else -1; p = a3([x + np.cos(w) * R, y, np.sin(w) * R + .15]); b = biene().r(0, np.degrees(-w) + (180 if s > 0 else 0), 0).t(*p); a.teil(b, (x, y, .15), dreht(-s * (2 + i % 3), (.10 * (i % 3 - 1), 1, .08)))
    tuffs(a, [(-1.4, 0, .3), (1.4, 0, .2), (.3, 0, .55), (-.5, 0, -.5)], .26, 10, 23); [a.wiege(stiel([(x, 0, z), (x + .02, h * .6, z), (x, h, z)], .008, .005) + bluete((x, h, z), (0, .7, .7), .07, 8, ('#f0f0ff', '#ffffff'), 'oval', .15, .5, 1, '#ffc830', .34, seed=i), (x, 0, z), 3, 3, ph=i * .3) for i, (x, z, h) in enumerate(((-.95, .55, .34), (.65, .60, .40), (1.15, .50, .30)))]


def biene(s=1.0):
    q = je(voll=10, pc=6, q=5) / S.q; m = kugel(.030, q, 'weiss', '#ffc62e').s_(.85, .85, 1.25); st = (np.sin(m.P[:, 2] * 210) > .1) & (m.P[:, 2] < .016); m.C = np.where(st[:, None], lin('#2a1a14'), m.C); m = m + kugel(.019, q, 'weiss', '#3a2418').t(0, .003, .040)
    for d in (-1, 1): m = m + platte(kreis2d(.030, 9, .014), .002, 0, 'weiss', '#eaf8ff').r(-70, 0, 0).r(0, d * 35, d * 18).t(d * .026, .030, -.004)
    return m.s_(1.5 * s)


# ---------------------------------------------------------------- Vogelscheuche
@modell('Vogelscheuche', 'Vogelscheuche', 'Bauten', stufen=2, ao=.4, note='Schwankt im Wind, Ärmel und Tuch flattern, Krähe nickt')
def scheuche(a):
    a += holz((0, -.10, 0), (0, 1.0, 0), .11, .11, DUNKEL); m = holz((0, .95, 0), (0, 1.98, 0), .10, .10, DUNKEL) + holz((-1.02, 1.62, 0), (1.02, 1.66, 0), .085, .085, DUNKEL); nq = (S.q if not fern() else 1)
    def hemd(c, st):   # Hemd mit Falten und Flicken
        k = je(voll=48, pc=28, q=14, pcf=9, qf=7); q = flaeche(lambda u, v: np.stack([np.cos(u * TAU) * (.20 + .13 * v ** 1.6) * (1 + .07 * np.sin(9 * TAU * u) * v), 1.74 - .92 * v + .04 * np.sin(5 * TAU * u) * v, np.sin(u * TAU) * (.13 + .11 * v ** 1.6) * (1 + .07 * np.sin(9 * TAU * u) * v)], -1), k / nq, je(voll=18, pc=9, q=5, pcf=3, qf=3) / nq, 'samt', c, dick=.012, minu=k); b = ((np.floor(q.P[:, 1] * 11) % 2) * .5 + (np.floor(np.arctan2(q.P[:, 2], q.P[:, 0]) * 4) % 2) * .5)[:, None]; q.C = q.C * (1 - b * .55) + lin(st) * b * .55 * q.C.mean(1, keepdims=True) * 2.2; return q
    m = m + hemd('#d84a34', '#2c1c40'); m = m + rohr([(np.cos(t) * .30, 1.02, np.sin(t) * .21) for t in np.linspace(0, TAU, 21)], .022, 7, 'seil', '#ffeab8', geschlossen=True) + strohbund((0, .92, 0), (0, .62, 0), .24, 130, 11)
    # Kürbiskopf mit Gesicht, Hut
    kf = dreh(spline([(0, .30), (.10, .30), (.22, .22), (.265, .06), (.23, -.12), (.10, -.20), (0, -.19)], je(voll=5, pc=3, q=2, pcf=1, qf=1)), je(voll=60, pc=30, q=18, pcf=9, qf=7) / nq, 'weiss', '#f08a2c', hart=170); w = np.arctan2(kf.P[:, 2], kf.P[:, 0]); r = 1 + .07 * np.abs(np.cos(w * 5)) - .05; kf.P[:, 0] *= r; kf.P[:, 2] *= r; kf.C = kf.C * (.78 + .28 * np.abs(np.cos(w * 5)))[:, None]; m = m + kf.t(0, 2.08, 0)
    if not fern():
        for s in (-1, 1): m = m + platte(np.array([(-.055, -.03), (.055, -.03), (0, .06)]), .02, 0, 'weiss', '#3a1408').r(-6, s * 20, 0).t(s * .095, 2.17, .232)
        zack = np.array([(-.14, .03), (-.09, 0), (-.06, .03), (-.03, -.005), (0, .03), (.03, -.005), (.06, .03), (.09, 0), (.14, .03), (.10, -.045), (0, -.065), (-.10, -.045)]); m = m + platte(zack, .02, 0, 'weiss', '#3a1408').r(6, 0, 0).t(0, 2.02, .248)
    hut = dreh(spline([(0, .42), (.05, .40), (.13, .20), (.18, .05), (.21, .02), (.42, -.03), (.44, -.05), (.20, -.035), (0, -.03)], je(voll=3, pc=2, q=1, pcf=1)), je(voll=34, pc=22, q=13, pcf=8, qf=7) / nq, 'stroh', '#e0b050', hart=70); hut = wackel(hut, .012, 7, 3) if S.art == 'voll' else hut; m = m + (hut + rohr([(np.cos(t) * .190, .055, np.sin(t) * .190) for t in np.linspace(0, TAU, 21)], .020, 6, 'samt', '#3c94a8', geschlossen=True)).r(-6, 0, 9).t(.01, 2.33, 0)
    for s in (-1, 1): m = m + strohbund((s * .98, 1.64, 0), (s * 1.26, 1.58, 0), .055, 46, 13 + s) + strohbund((s * .12, 1.86, .02), (s * .30, 1.78, .10), .05, 24, 15 + s)
    m = m + bluete((.17, 1.50, .20), (.1, .3, 1), .07, 9, ('#fff0f0', '#ffffff'), 'oval', .1, .5, 1, '#ffc830', .3, seed=2) if nah() else m
    a.teil(m, (0, .98, 0), pendelt(2.6, 2, (.3, 0, 1)))
    for s in (-1, 1):   # Ärmel und Halstuch als wehender Stoff
        k = je(voll=30, pc=18, q=10, pcf=7, qf=6); a.tuch(flaeche(lambda u, v, s=s: np.stack([s * (.16 + .80 * v), 1.665 - .02 * v + np.cos(u * TAU) * .085 * (1 + .25 * v) - .10 * v * (np.cos(u * TAU) < 0), np.sin(u * TAU) * .085 * (1 + .3 * v)], -1), k / nq, je(voll=16, pc=8, q=4, pcf=3, qf=2) / nq, 'samt', '#d84a34', dick=.010, minu=k), .035, 3, (0, 0, 1), oben=1.70)
    a.tuch(flaeche(lambda u, v: np.stack([-.16 + .30 * u - .25 * v * (u - .5), 1.86 - .42 * v, .17 + .10 * v + .02 * np.sin(u * 9 + v * 5)], -1), je(voll=14, pc=8, q=4, pcf=2) / nq, je(voll=16, pc=8, q=4, pcf=3) / nq, 'samt', '#3c94a8', dick=.010), .06, 4, (0, 0, 1))
    if nah(): a.teil(kraehe().r(0, 60, 0).t(-.86, 1.70, 0), (-.86, 1.72, 0), pendelt(13, 5, (0, .4, 1)))
    tuffs(a, [(.12, 0, .1), (-.14, 0, .05), (.02, 0, -.16)], .30, 11, 31)


def kraehe():
    q = (S.q if not fern() else 1); m = kugel(1, je(voll=20, pc=12, q=8) / q, 'weiss', '#2c3040').s_(.075, .085, .125).r(-28, 0, 0).t(0, .11, 0) + kugel(1, je(voll=16, pc=10, q=7) / q, 'weiss', '#343a50').s_(.055, .055, .060).t(0, .215, .075) + dreh([(0, .095), (.010, .06), (.024, 0), (0, 0)], 8, 'weiss', '#f0a030').r(95, 0, 0).t(0, .205, .125)
    for s in (-1, 1): m = m + kugel(.010, 7, 'weiss', '#ffe070').t(s * .040, .228, .108) + blaetter(np.array([[s * .055, .15, .03 - .02 * i] for i in range(4)]), np.array([[s * .10, -.35 - .1 * i, -1.0] for i in range(4)]), np.array([[s, .3, 0]] * 4), np.array([.16, .18, .20, .21]), .06, np.tile(lin('#22283a'), (4, 1)), 'lanze', None, 'weiss', 'atlas', .3) + rohr([(s * .025, .04, 0), (s * .028, -.01, .01)], .006, 5, 'weiss', '#e09030')
    return m


# ---------------------------------------------------------------- Heu
@modell('Heuballen', 'Heuballen', 'Bauten', stufen=2, ao=.4, note='Gerollt und gebunden, lose Halme wiegen sich')
def ballen(a):
    n = je(voll=64, pc=34, q=18, pcf=10, qf=8) / (S.q if not fern() else 1); pr = [(0, .62), (.30, .615), (.58, .60), (.70, .55), (.735, .46), (.735, -.46), (.70, -.55), (.58, -.60), (.30, -.615), (0, -.62)]; m = dreh(pr, n, 'stroh', '#e4b84c', hart=60, skal=.6); m = wackel(m, .018, 6, 4) if nah() else m; w = np.hypot(m.P[:, 0], m.P[:, 2]); m.C = m.C * (.80 + .30 * (np.sin(w * 55 + np.arctan2(m.P[:, 2], m.P[:, 0])) * .5 + .5))[:, None]; m = m.r(90, 0, 0)
    if nah(): m = m + sum((spiralhalm(z) for z in (-1, 1)), M())
    for z in (-.30, .30): m = m + rohr([(np.cos(t) * .748, np.sin(t) * .748, z) for t in np.linspace(0, TAU, je(voll=41, pc=25, q=13, pcf=9, qf=8))], .016, 6, 'seil', '#c86a3c', geschlossen=True)
    a += m.r(0, 0, 0).t(0, .72, 0); g = rng(3); P = []
    for i in range(10): w = g.uniform(0, TAU); r = g.uniform(.45, .95); P.append((np.cos(w) * r * 1.1, g.uniform(-.01, .02), np.sin(w) * r * .9))
    a.wiege(sum((strohbund(p, a3(p) + [g.uniform(-.2, .2), .16, g.uniform(-.2, .2)], .06, 14, 40 + i, buschig=1.2) for i, p in enumerate(P)), M()), (0, 0, 0), 1.2, 3); a.wiege(sum((strohbund((np.cos(w) * .70, .72 + np.sin(w) * .70, z), (np.cos(w + .5) * .84, .74 + np.sin(w + .5) * .84, z * 1.05), .05, 14, 70 + i, farben=STROH[1:], buschig=.9) for i, (w, z) in enumerate(((.6, .3), (1.4, -.2), (2.2, .4), (2.8, -.4), (.2, -.45), (1.7, .5)))), M()), (0, .72, 0), 1.5, 4)


def spiralhalm(z):
    P = [(np.cos(t) * (.06 + .055 * t / 1.0 * .62), np.sin(t) * (.06 + .055 * t * .62), z * (.632 - .02 * (t / 18.0) ** 3)) for t in np.linspace(0, 17.5, je(voll=110, pc=60, q=26))]; return rohr(P, .016, 5 / S.q if S.art != 'voll' else 6, 'stroh', '#fff0b0')


@modell('Heuhaufen', 'Heuhaufen mit Gabel', 'Bauten', stufen=2, ao=.5, note='Halme wiegen sich, Mütze am Gabelstiel schaukelt')
def heuhaufen(a):
    n = je(voll=48, pc=28, q=15, pcf=9, qf=7) / (S.q if not fern() else 1); m = dreh(spline([(0, 1.95), (.35, 1.78), (.85, 1.15), (1.22, .50), (1.38, .10), (1.36, -.05)], je(voll=5, pc=3, q=2, pcf=1, qf=1)), n, 'stroh', '#d8a840', hart=170, skal=.5); m = wackel(m, .05, 3, 8); a += m; g = rng(4); k = int(520 * {'voll': 1, 'pc': .5, 'q': .20, 'pcf': .08, 'qf': .04}[S.art]); t = np.sqrt(g.uniform(0, 1, k)); w = g.uniform(0, TAU, k)
    r = np.interp(t, [0, .3, .65, .92, 1], [0, .35, .85, 1.22, 1.38]); y = np.interp(t, [0, .3, .65, .92, 1], [1.95, 1.78, 1.15, .50, .05]); d = np.stack([np.cos(w), 0 * w, np.sin(w)], 1); P = d * r[:, None] + np.c_[0 * y, y, 0 * y]; L = norm(d * .55 + [0, -.85, 0] + g.normal(0, .45, (k, 3))); O = norm(d + [0, .5, 0]); z = (520 / k) ** .45
    hl = blaetter(P, L, O, .46 * g.uniform(.7, 1.3, k) * z ** .5, .055 * z, rampe(STROH, .20 + .6 * y / 2 + g.normal(0, .14, k)), 'lanze', je(voll=2, pc=1, pcm=0), 'stroh', 'gras', .55, g, haeng=.2); a.wiege(hl, (0, 0, 0), .5, 3)
    a += rohr([(.30, 1.15, .55), (.92, 2.35, 1.30)], .030, 9, 'eiche', HELL); a += sum((rohr(spline([(.30, 1.15, .55), (.30 + s * .13, 1.05, .50 + abs(s) * .02), (.16 + s * .13, .80, .34)], 3), .013, 6, 'metall', EI, .7) for s in (-1, 0, 1)), M())
    a.teil((dreh(spline([(0, .20), (.10, .19), (.15, .10), (.17, .02), (.32, -.02), (.33, -.035), (.16, -.02), (0, -.01)], 2), 22, 'stroh', '#f0cc70', hart=70) + rohr([(np.cos(t) * .165, .035, np.sin(t) * .165) for t in np.linspace(0, TAU, 17)], .016, 6, 'samt', '#d84a34', geschlossen=True)).r(-16, 0, 14).t(.93, 2.30, 1.31), (.92, 2.35, 1.30), pendelt(6, 3, (0, 0, 1)))


# ---------------------------------------------------------------- Vogelhaus
@modell('Vogelhaus', 'Vogelhaus', 'Bauten', stufen=2, ao=.3, note='Rotkehlchen schaut heraus, Schild pendelt')
def vogelhaus(a):
    a += holz((0, -.08, 0), (0, 1.75, 0), .13, .13, MITTEL, f=.02); a += rohr(spline([(0, 1.25, .05), (0, 1.40, .24), (0, 1.62, .26)], 3), .025, 7, 'eiche', DUNKEL)
    a += quader(.62, .05, .56, 'eiche', .012, 0, HELL).t(0, 1.77, 0); w = '#f6dcaa'; P = np.array([(-.22, 0), (.22, 0), (.22, .34), (0, .58), (-.22, .34)]); v = platte(P, .035, .006, 'eiche', w)
    a += v.t(0, 1.79, .16) + v.t(0, 1.79, -.20); a += quader(.035, .34, .36, 'eiche', .006, 1, w).t(-.21, 1.96, 0) + quader(.035, .34, .36, 'eiche', .006, 1, w).t(.21, 1.96, 0)
    for s in (-1, 1):
        for i in range(je(voll=5, pc=5, q=3, pcf=1, qf=1)): n = je(voll=5, pc=5, q=3, pcf=1, qf=1); t = (i + .5) / n; a += quader(.42 / n * 1.25, .022, .60, 'ziegel', .005 if S.art == 'voll' else 0, 2, ['#4cb0c8', '#68c4d8', '#3694ae'][i % 3], bs=1).r(0, 0, -s * 47 + s * 5).t(s * (.02 + .30 * t), 2.40 - .325 * t, -.02)
    a += rohr([(0, 2.415, -.32), (0, 2.415, .28)], .030, 8, 'eiche', HELL); a += platte(kreis2d(.085, 20), .012, 0, 'erde', '#2a1a14').t(0, 2.06, .193); a += rohr([(np.cos(t) * .092, 2.06 + np.sin(t) * .092, .205) for t in np.linspace(0, TAU, 19)], .014, 6, 'eiche', HELL, geschlossen=True); a += rohr([(0, 1.90, .18), (0, 1.90, .34)], .014, 7, 'eiche', DUNKEL)
    if nah(): a.teil(rotkehlchen().t(0, 2.02, .16), (0, 2.02, .05), Motion('starr', osc=16, osc_c=4, axis=(0, 1, 0), bob=.010, bob_c=6)); a.teil(rotkehlchen().r(0, -120, 0).t(.24, 1.80, .20), (.24, 1.80, .20), pendelt(12, 7, (1, 0, 0)))
    a.teil(platte(np.array([(-.13, -.06), (.13, -.06), (.13, .06), (-.13, .06)]), .02, .005, 'eiche', HELL).t(0, 1.55, .30) + sum((rohr([(x, 1.61, .31), (x, 1.76, .27)], .005, 4, 'metall', EI2) for x in (-.1, .1)), M()) + platte(stern2d(5, .018, .042), .008, 0, 'metall', '#f07058').t(0, 1.55, .322), (0, 1.75, .27), pendelt(8, 3, (1, 0, 0)))
    for k, (x, h) in enumerate(((.10, .52), (-.10, .40))): a.wiege(efeu([(x * .7, 0, .07), (-x * .7, h * .5, .075), (x * .6, h, .07), (-x * .5, h * 1.6, .07)], je(voll=60, pc=70, q=60), 60 + k, .075, .065, streu=.03), (0, 0, 0), .8, 3, ph=k * .4)
    tuffs(a, [(.14, 0, .08), (-.12, 0, .10), (.0, 0, -.14)], .26, 10, 37)


def rotkehlchen():
    q = S.q if not fern() else 1; n = lambda v, p, r: je(voll=v, pc=p, q=r) / q; b = kugel(1, n(18, 11, 7), 'weiss', '#8a6248').s_(.050, .055, .070).t(0, .055, 0); m = b.P[:, 2] + b.P[:, 1] * .4 > .055; b.C = np.where(m[:, None], lin('#f4763a') * b.C.mean(1, keepdims=True) * 2.4, b.C); k = kugel(1, n(16, 10, 7), 'weiss', '#8a6248').s_(.040, .038, .040).t(0, .118, .034); f = (k.P[:, 2] > .050); k.C = np.where(f[:, None], lin('#f4763a'), k.C); m = b + k + dreh([(0, .035), (.009, 0), (0, 0)], 7, 'weiss', '#4a3428').r(92, 0, 0).t(0, .112, .070)
    for s in (-1, 1): m = m + kugel(.0075, 7, 'weiss', '#140c0a').t(s * .027, .128, .058) + kugel(.0025, 4, 'weiss', '#ffffff').t(s * .030, .131, .0645) + blaetter(np.array([[s * .046, .075, .02]]), np.array([[s * .05, -.25, -1.0]]), np.array([[s * 1.0, .3, 0]]), .095, .055, lin('#6c4a36')[None], 'oval', None, 'weiss', 'atlas', .3)
    return m + blaetter(np.array([[0, .055, -.055]]), np.array([[0, -.10, -1.0]]), np.array([[0, 1.0, 0]]), .085, .045, lin('#6c4a36')[None], 'oval', None, 'weiss', 'atlas', .3)

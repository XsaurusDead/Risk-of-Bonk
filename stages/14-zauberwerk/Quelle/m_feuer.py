"""Feuer: Pfeil, Feuerkern, Meteor, Phönix, Hammer, Runenturm, Sonnenscheibe, Drachenkopf, Feuerdorn."""
from hilfe import *
OB, LA = ('#4a3c48', '#ac969e'), ('#ff3a08', '#ffd860')


@modell('Glutpfeil', 'Glutpfeil', 'Feuer', None)
def _(a):
    m = spitze((0, .30, 0), (0, 1, 0), .30, .062, 6, ('#ff5a10', '#fff0b0'), 'lava', 'leucht', 3, .16, ringe=4, schief=.05)
    for i in range(3): w = i * TAU / 3; d = np.array([np.cos(w), 0, np.sin(w)]); m = m + dorn([d * .02 + UP * .40, d * .075 + UP * .33, d * .105 + UP * .22, d * .10 + UP * .13], .020, .002, 8, 'obsidian', OB, 4, rille=.05, seed=i) + ader([d * .045 + UP * .38, d * .092 + UP * .31, d * .122 + UP * .21], .006, '#ffa030')
    n = 90; t = np.linspace(0, 1, n)
    for s in range(3): w = t * 9 + s * TAU / 3; m = m + rohr(np.stack([np.cos(w) * .014, -.30 + t * .64, np.sin(w) * .014], 1)[::je(voll=2, pc=4, q=10)], lambda k: .011, je(voll=8, pc=6, q=4), 'metall', GO if s else '#ff8a30').stoff('atlas' if s else 'leucht')
    m = m + dreh([(0, .27), (.030, .29), (.036, .315), (.026, .345), (0, .36)], 16, 'metall', GO) + dreh([(0, -.34), (.020, -.325), (.026, -.30), (.018, -.28), (0, -.27)], 14, 'metall', GO)
    for i in range(3):
        w = i * TAU / 3 + .5; d = np.array([np.cos(w), 0, np.sin(w)]); k = je(voll=9, pc=7, q=4); u = np.linspace(0, 1, k); P = d * .016 + UP * (-.10 - .19 * u)[:, None]; m = m + federn(P, d + UP * -.75, np.cross(d, UP), .115 - .02 * np.abs(u - .4) * 3, .050, misch('#ff4a10', '#ffe08a', u), mat='leucht', verl=(.7, 1.3))
    a += vorn(m)


@modell('Feuerkern', 'Feuerkern', 'Feuer', None)
def _(a):
    a += brocken((.40, .40, .40), 3, 26, 6, 8, c='#ff5210', c2='#ffe070', stoff='lava', mat='leucht', rau=.05); g = np.random.default_rng(4); n = je(voll=30, pc=24, q=13)
    for i, o in enumerate(kug(n)): s = g.uniform(.10, .17); a += setz(brocken((s, .045, s * .85), 60 + i, 11, 10, 7, c='#8a6a70', c2='#40343c', stoff='obsidian', schief=.3, schnitt=(.72, .98)), o * .425, o)
    for i, o in enumerate(kug(je(voll=12, pc=10, q=5), 1.0)): a += spitze(o * .40, o, g.uniform(.12, .20), .036, 5, ('#ff6a10', '#fff0b0'), 'lava', 'leucht', 90 + i, .1, ringe=2)


@modell('Meteor', 'Meteor', 'Feuer', None)
def _(a):
    a += brocken((.44, .44, .44), 3, 30, 6, 8, c='#ff4a0c', c2='#ffd860', stoff='lava', mat='leucht', rau=.06); g = np.random.default_rng(14); n = je(voll=44, pc=34, q=17)
    for i, o in enumerate(kug(n)): s = g.uniform(.10, .19); a += setz(brocken((s, .085, s * .9), 70 + i, 12, 10, 7, c='#8e7074', c2='#42343c', stoff='obsidian', schief=.4, schnitt=(.70, .95)), o * .43, o)
    for i, o in enumerate(kug(je(voll=16, pc=13, q=6), .6)): a += spitze(o * .42, o + A3(0, .3, 0), g.uniform(.18, .34), .060, 6, OB, 'obsidian', 'atlas', 90 + i, .1, ringe=3)
    for i, o in enumerate(kug(je(voll=14, pc=10, q=4), 2.2)): a += ader([o * .50, norm(o + g.normal(0, .25, 3)) * .515, norm(o + g.normal(0, .45, 3)) * .50], .010, '#ffc050')


@modell('Glutbrocken', 'Glutbrocken', 'Feuer', None)
def _(a): a += klotz((.5, .40, .45), 9, 15, c='#8a6e72', c2='#443840', stoff='obsidian', schief=.4, schnitt=(.66, .94)) + brocken((.40, .315, .355), 9, 16, 9, 6, c='#ff6a18', c2='#ffc850', stoff='lava', mat='leucht')


@modell('Vogel_Rumpf', 'Geistervogel, Rumpf', 'Wesen', None, note='Phönix, Sturmadler und Rabe: dieselbe Gestalt in drei Farbwelten.')
def _(a):
    """Kopf bei -z, Schwanz bei +z, Spannweite kommt aus den Flügeln."""
    def f(P):
        k = sdf.smin(sdf.cone(P, A3(0, 0, .14), A3(0, .03, -.20), .075, .135, side=(1, 0, 0)), sdf.cone(P, A3(0, .03, -.20), A3(0, .13, -.43), .12, .066), .10); k = sdf.smin(k, sdf.ellipsoid(P, A3(0, .15, -.50), A3(.068, .070, .092)), .05)
        k = sdf.smin(k, sdf.cone(P, A3(0, .150, -.56), A3(0, .125, -.655), .036, .012), .02); return sdf.smin(k, sdf.cone(P, A3(0, .125, -.655), A3(0, .092, -.672), .013, .005), .012)
    a += weichform(f, (-.2, -.2, -.72), (.2, .28, .28), .008, 9000, c='#7a7a7a')
    for s in (1, -1): a += kugel(.0155, 10, 'weiss', '#ffffff').stoff('geist').t(s * .052, .172, -.535)
    g = np.random.default_rng(3); n = je(voll=9, pc=7, q=5)
    for i in range(n): u = i / (n - 1); a += federn([(0, .19 + .02 * np.sin(u * 3), -.52 + u * .10)], [(np.sin((u - .5) * 1.2) * .3, .7 - u * .2, .55 + u * .6)], [(0, .5, -.8)], .17 + .07 * np.sin(u * 3), .032, 1.1, haeng=-.25)
    n = je(voll=150, pc=80, q=0); t = g.uniform(0, 1, n); w = g.uniform(0, TAU, n)
    if n: r = np.interp(t, [0, .3, .55, .8, 1], [.066, .118, .132, .10, .07]); z = np.interp(t, [0, 1], [-.42, .16]); y = np.interp(t, [0, .45, 1], [.12, .03, 0]); D = np.stack([np.cos(w), np.sin(w), 0 * w], 1); a += federn(np.c_[D[:, 0] * r * .92, y + D[:, 1] * r * .92, z], D * .35 + A3(0, 0, 1), D, g.uniform(.06, .10, n), .036, g.uniform(.5, .95, n), form='oval', fein=je(voll=2, pc=1), haeng=.25)
    n = je(voll=11, pc=11, q=7)
    for i in range(n): u = (i - (n - 1) / 2) / ((n - 1) / 2); a += federn([(u * .035, .01, .14)], [(u * .42, .05 - abs(u) * .12, 1)], [(0, 1, 0)], .78 - abs(u) * .26, .078, .62 + .25 * (1 - abs(u)), haeng=.16, fein=3 if S.art != 'q' else 2)
    for u in (-1, 0, 1):
        P = spline([(u * .02, .03, .16), (u * .16, .05, .52), (u * .22, -.02, .92), (u * .14, .04, 1.22)], je(voll=8, pc=5, q=2)); a += rohr(P, lambda t: .017 * (1 - t * .5), je(voll=8, pc=5, q=3), 'weiss', '#c0c0c0').stoff('geist') + platte(mond2d(.075, .5), .012, .002, 'weiss', '#ffffff').stoff('geist').r(90, 180, 0).t(u * .13, .04, 1.25) + kugel(.028, 10, 'weiss', '#ffffff').stoff('geist').t(u * .13, .04, 1.25)


def fluegel(a, s):
    """Flügel entlang s*x: drei Lagen Federn auf einem gebogenen Arm, Vorderkante bei -z."""
    arm = spline([(0, 0, -.10), (.22, .02, -.20), (.46, .03, -.21), (.70, .01, -.10), (.90, -.01, .06)], je(voll=8, pc=5, q=2)); a += rohr(arm * A3(s, 1, 1), lambda t: .046 * (1 - t) ** .7 + .006, je(voll=12, pc=8, q=4), 'weiss', '#9a9a9a').stoff('geist')
    S_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(arm, axis=0), axis=1))]; at = lambda t: np.stack([np.interp(t * S_[-1], S_, arm[:, i]) for i in range(3)], 1)
    for n, l0, l1, b, t0, t1, he, dy in ((je(voll=17, pc=17, q=11), .34, .72, .088, .04, 1.0, .72, -.004), (je(voll=17, pc=15, q=8), .22, .40, .080, .03, .93, .50, .010), (je(voll=19, pc=14, q=0), .12, .20, .070, .02, .88, .95, .022)):
        if not n: continue
        t = np.linspace(t0, t1, n); P = at(t); P[:, 1] += dy; w = np.radians(88 - 84 * t ** 1.5); L = np.stack([np.cos(w), -.05 + 0 * w, np.sin(w)], 1); l = l0 + (l1 - l0) * np.sin(np.clip(t * 1.25, 0, 1.25) * 1.45) ** 1.3; a += federn(P * A3(s, 1, 1), L * A3(s, 1, 1), (0, 1, 0), l, b, he * (.75 + .5 * t), fein=je(voll=3, pc=2, q=1), haeng=.08)
@modell('Vogel_FluegelR', 'Geistervogel, rechter Flügel', 'Wesen', None)
def _(a): fluegel(a, 1)
@modell('Vogel_FluegelL', 'Geistervogel, linker Flügel', 'Wesen', None)
def _(a): fluegel(a, -1)


@modell('Hammer', 'Runenhammer', 'Feuer', None)
def _(a):
    """Stiel entlang +z, Kopf quer (x) bei -z: dreht sich im Flug um die x-Achse."""
    K = quader(.40, .20, .20, 'eisen', .030, 0, '#c8c0cc', bs=3); K = K + sum(quader(.050, .235, .235, 'metall', .016, 0, GO).t(x, 0, 0) for x in (-.165, .165, 0)); K = K + sum(quader(.030, .17, .17, 'lava', .012, 0, '#ff8a30').stoff('leucht').t(s * .212, 0, 0) for s in (1, -1))
    for s in (1, -1):
        K = K + rune('haus' if s > 0 else 'emm', .095, .0085, '#ffb040').t(-.083, 0, .104 if s > 0 else 0).r(0, 0 if s > 0 else 180, 0) if s > 0 else K + rune('emm', .095, .0085, '#ffb040').t(.083, 0, .104).r(0, 180, 0)
        K = K + rune('stufe', .095, .0085, '#ffb040').t(.083 * s, 0, .104).r(0, 0 if s > 0 else 180, 0) + rune('gamma', .09, .008, '#ffb040').r(-90 * s, 0, 0).t(.083, .104 * s, 0) + rune('sigma', .09, .008, '#ffb040').r(-90 * s, 0, 0).t(-.083, .104 * s, 0)
        for y in (-1, 1):
            for z in (-1, 1): K = K + kugel(.014, 10, 'metall', GO).t(s * .165, y * .112, z * .112)
    a += K.t(0, 0, -.22); st = dreh(spline([(0, 0), (.030, .004), (.026, .06), (.024, .12), (.030, .2), (.024, .28), (.030, .36), (.026, .44), (0, .445)], 3), 14, 'eiche', '#a86a3a', mod=lambda w, y: 1 + .05 * np.cos(w * 7 + y * 60)); a += st.r(90, 0, 0).t(0, 0, -.12)
    a += dreh([(0, .0), (.036, .01), (.044, .035), (.030, .062), (0, .07)], 14, 'metall', GO).r(90, 0, 0).t(0, 0, .32) + kristall(.024, .07, 6, 'leucht', '#ff9030').r(90, 0, 0).t(0, 0, .415) + sum(torus(.031, .007, 22, 8, stoff='metall', c=GO).r(90, 0, 0).t(0, 0, z) for z in (-.08, .06, .19))


@modell('Turm_Fuss', 'Runenturm', 'Feuer', None)
def _(a):
    a += kantig([(.44, -.06), (.44, .05), (.40, .09), (.34, .11), (.34, .16)], 8, 'stein', '#8a7c80', c2='#4e444c', dreh_=22.5) + reif(.355, profil(.016, .022), 40, c=GO).t(0, .135, 0)
    for i in range(4):
        w = 45 + i * 90; s = kantig([(.095, 0), (.085, .28), (.060, .62), (.052, .98), (.075, 1.06), (.040, 1.16)], 4, 'obsidian', '#d8c8d0', c2='#7a6a74', dreh_=45, seed=i, rau=.003).t(0, .12, .245); s = s + rune(('dach', 'emm', 'haken', 'haus')[i], .13, .009, '#ff9a38').t(0, .42, .315) + rune(('nblitz', 'stufe', 'keil', 'pfeil')[i], .10, .008, '#ff9a38').t(0, .68, .298) + reif(.066, profil(.012, .018), 16, c=GO).t(0, .98, .245); a += s.r(0, w, 0)
        a += rohr(spline([(0, .20, .27), (.12, .26, .24), (.20, .22, .20)], 6), .012, 8, 'metall', GO).r(0, w, 0)
    a += dreh(spline([(0, .16), (.16, .165), (.13, .25), (.085, .40), (.080, .62), (.12, .78), (.17, .84), (.17, .88), (0, .885)], 4), 26, 'eisen', '#8a7c84') + brocken((.135, .05, .135), 5, 14, 6, 6, c='#ff7a20', c2='#ffe080', stoff='lava', mat='leucht').t(0, .885, 0)
    for i in range(6): w = i * TAU / 6; a += dorn([(np.cos(w) * .15, .84, np.sin(w) * .15), (np.cos(w) * .22, .92, np.sin(w) * .22), (np.cos(w) * .20, 1.04, np.sin(w) * .20)], .020, .003, 8, 'eisen', ('#6a5a64', '#ffb060'), 4, rille=.02, seed=i)
    a += erdkranz(.43, 15, 4, '#a08c94', 'obsidian', .070, '#d8c0c4')


@modell('Turm_Kopf', 'Runenturm, Feuerauge', 'Feuer', None)
def _(a):
    """Schwebt über dem Turm, blickt nach -z."""
    a += brocken((.135, .135, .135), 7, 18, 5, 7, c='#ff6a18', c2='#fff0a0', stoff='lava', mat='leucht', rau=.03)
    for i in range(3): a += reif(.205 + i * .022, profil(.008, .020), 44, c=(GO, '#d88a4a', GO)[i]).r((0, 62, -62)[i], 0, (90, 20, -20)[i])
    a += sum(spitze(A3(np.cos(w), np.sin(w), 0) * .12, A3(np.cos(w), np.sin(w), .15), .16, .026, 5, ('#ff7a18', '#fff0b0'), 'lava', 'leucht', 30 + i, .1, ringe=2) for i, w in enumerate(np.arange(8) * TAU / 8 + .39))


@modell('Sonne', 'Sonnenscheibe', 'Feuer', None)
def _(a):
    """Scheibe in der xy-Ebene, Gesicht nach -z."""
    m = dreh(spline([(0, .062), (.09, .058), (.17, .040), (.205, .012), (.205, -.012), (.17, -.040), (0, -.050)], 4), 48, 'metall', '#ffd060').r(90, 0, 0); m = m + reif(.225, profil(.020, .026), 60, c=GO).r(90, 0, 0) + torus(.255, .008, 60, 8, stoff='weiss', c='#ffe89a').stoff('leucht').r(90, 0, 0)
    for i in range(16):
        w = i * 360 / 16; l = .23 if i % 2 == 0 else .14
        if i % 2 == 0: r = platte([(-.036, 0), (.036, 0), (.012, l * .55), (0, l), (-.012, l * .55)], .026, .005, 'metall', '#ffcc50').t(0, .255, -.013)
        else: r = rohr(spline([(0, .25, 0), (.022, .30, 0), (-.014, .35, 0), (.010, .25 + l, 0)], 6), lambda t: .020 * (1 - t) + .002, 8, 'weiss', None).stoff('leucht').f('#ffb038')
        m = m + r.r(0, 0, w)
    for i in range(8): m = m + kristall(.018, .05, 6, 'leucht', '#fff2b0').t(0, .165, 0).r(0, 0, i * 45 + 22.5).t(0, 0, -.046)
    a += m + dreh(spline([(0, .085), (.045, .075), (.075, .045), (.080, .02)], 4), 28, 'weiss', '#fff6c0').stoff('leucht').r(-90, 0, 0) + stern(.13, .018, 8, '#ffb84a').r(0, 180, 0).t(0, 0, -.050)


@modell('Drachenkopf', 'Geisterdrache, Kopf', 'Wesen', None)
def _(a):
    """Maul nach -z, Länge gut 1 m; der Unterkiefer ist ein eigenes Modell mit Angel im Ursprung."""
    B = lambda *p: A3(*p)
    def f(P):
        Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); k = sdf.smin(sdf.cone(Q, B(.05, .15, .30), B(.07, .12, -.10), .17, .135), sdf.cone(Q, B(.06, .11, -.10), B(.045, .05, -.62), .125, .060), .09); k = sdf.smin(k, sdf.cone(Q, B(.045, .055, -.62), B(.035, .045, -.72), .064, .045), .05)
        k = sdf.smin(k, sdf.cone(Q, B(.10, .235, -.16), B(.15, .245, .06), .034, .040), .035); k = sdf.smin(k, sdf.cone(Q, B(.19, .06, .10), B(.13, .02, -.20), .060, .030), .05); k = sdf.smin(k, sdf.cone(Q, B(.045, .125, -.62), B(.055, .13, -.70), .026, .020), .02)
        k = sdf.smax(k, -sdf.ellipsoid(Q, B(.150, .175, -.10), B(.050, .034, .062)), .012); k = sdf.smax(k, -sdf.ellipsoid(Q, B(.062, .135, -.725), B(.013, .014, .03)), .008); k = sdf.smin(k, sdf.cone(Q, B(.05, .16, .30), B(.0, .10, .80), .165, .12), .10); return sdf.smax(k, -(Q[:, 1] - np.interp(-Q[:, 2], [-.2, .0, .4, .7], [-.3, .015, .018, -.01])), .015) if True else k
    a += weichform(f, (-.36, -.12, -.84), (.36, .46, .92), .013, 15000, c='#6e6e6e')
    W = np.array([(.14, .27, .10), (.17, .36, .30), (.21, .40, .56), (.25, .54, .78)])
    for s in (1, -1):
        X = A3(s, 1, 1); a += dorn(spline(W * X, 4), .058, .004, 14, 'weiss', ('#6a6a6a', '#ffffff'), 6, 'geist', 3, .10) + dorn(spline(np.array([(.20, .14, .16), (.32, .17, .32), (.38, .26, .52)]) * X, 4), .038, .003, 10, 'weiss', ('#5a5a5a', '#f0f0f0'), 5, 'geist', 4, .08) + dorn(spline(np.array([(.18, .02, .14), (.27, -.03, .28), (.30, -.01, .44)]) * X, 4), .026, .003, 9, 'weiss', ('#5a5a5a', '#f0f0f0'), 4, 'geist', 5, .06)
        a += kugel(.034, 14, 'weiss', '#ffffff').stoff('geist').s_(.7, .85, 1.2).t(s * .137, .176, -.10); n = je(voll=9, pc=8, q=5)
        for i in range(n): u = i / (n - 1); z = -.70 + u * .56; x = .060 + u * .072; l = (.115 if i == 1 else .060) * (1 - u * .35); a += dorn([(s * x, .030, z), (s * (x + .008), -.02 * l / .06, z - .004), (s * x, .020 - l, z + .012)], .014, .002, 7, 'weiss', ('#a0a0a0', '#ffffff'), 3, 'geist', i, .02)
    n = je(voll=9, pc=8, q=5)
    for i in range(n): u = i / (n - 1); z = -.02 + u * .76; y = np.interp(z, [-.1, .3, .8], [.245, .315, .215]); l = .10 + .13 * np.sin(u * 2.7); a += dorn([(0, y, z), (0, y + l * .6, z + l * .5), (0, y + l * .8, z + l * 1.2)], .030, .003, 8, 'weiss', ('#6a6a6a', '#f4f4f4'), 4, 'geist', i, .05)
    g = np.random.default_rng(8); n = je(voll=130, pc=70, q=0)
    if n: t = g.uniform(0, 1, n); w = g.uniform(-1.9, 1.9, n) + np.pi / 2; z = .10 + t * .70; r = np.interp(z, [.1, .3, .8], [.225, .175, .12]); y = np.interp(z, [.1, .3, .8], [.10, .16, .10]); D = np.stack([np.cos(w), np.sin(w), 0 * w], 1); a += federn(np.c_[D[:, 0] * r * .97, y + D[:, 1] * r * .97, z], D * .30 + A3(0, 0, 1), D, g.uniform(.07, .12, n), .062, g.uniform(.45, .85, n), form='spitz', fein=1, haeng=.10)


@modell('Drachenkiefer', 'Geisterdrache, Unterkiefer', 'Wesen', None)
def _(a):
    """Angel im Ursprung, zeigt nach -z."""
    B = lambda *p: A3(*p)
    def f(P): Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); k = sdf.smin(sdf.cone(Q, B(.13, 0, 0), B(.075, -.03, -.36), .060, .046), sdf.cone(Q, B(.075, -.03, -.36), B(.030, -.015, -.66), .046, .038), .05); k = sdf.smin(k, sdf.cone(Q, B(.0, -.02, -.05), B(.0, -.035, -.60), .055, .030), .06); return sdf.smax(k, Q[:, 1] - .012, .015)
    a += weichform(f, (-.26, -.14, -.76), (.26, .10, .12), .010, 6000, c='#6e6e6e'); n = je(voll=9, pc=8, q=5)
    for s in (1, -1):
        for i in range(n): u = i / (n - 1); z = -.64 + u * .50; x = .040 + u * .070; l = (.10 if i == 0 else .052) * (1 - u * .3); a += dorn([(s * x, 0, z), (s * (x + .006), l * .55, z - .003), (s * x, l, z + .012)], .013, .002, 7, 'weiss', ('#a0a0a0', '#ffffff'), 3, 'geist', i, .02)
        a += dorn([(s * .03, -.04, -.62), (s * .035, -.10, -.60), (s * .03, -.17, -.52)], .018, .002, 7, 'weiss', ('#6a6a6a', '#e0e0e0'), 4, 'geist', 3, .02)
    P = spline([(0, .015, -.08), (0, .035, -.28), (0, .030, -.46), (0, .055, -.60)], je(voll=6, pc=4, q=2)); a += rohr(P, lambda t: .040 * (1 - t) ** .6 + .004, je(voll=10, pc=7, q=4), 'weiss', '#d0d0d0').stoff('geist')


@modell('Feuerdorn', 'Feuerdorn', 'Feuer', None, note='Aus dem Boden gebrochene Glutkruste unter der Flammenwand.')
def _(a):
    L = [(0, 0, .04, .12, .46, .075), (.15, .03, .5, .1, .30, .055), (-.14, .02, -.5, .16, .34, .058), (.05, -.10, .2, -.6, .24, .050), (-.08, .10, -.3, .6, .22, .045)]
    for i, (x, z, nx, nz, h, w) in enumerate(L): d = norm(A3(nx, 1, nz)); o = A3(x, -.05, z); H = spitze(o, d, h, w, 7, OB, 'obsidian', 'atlas', 5 + i, .24, ringe=4, kern=.1); a += H; a += adern(H, [o + d * h * u for u in (.1, .35, .6)], (np.cos(i * 2.1), .05, np.sin(i * 2.1)), .011, '#ff8a20', tol=.03)
    a += brocken((.26, .05, .20), 4, 14, 8, 5, c='#ff6a18', c2='#ffd060', stoff='lava', mat='leucht') + erdkranz(.22, 9, 5, '#a08c94', 'obsidian', .062, '#d8c0c4')

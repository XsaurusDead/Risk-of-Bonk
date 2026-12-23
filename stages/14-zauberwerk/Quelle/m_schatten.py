"""Schatten, Mond, Arkan und Zeit: Sense, Mondsichel, Mond, Auge, Kette, Portalring, Seele, Stern, Pfeil, Kristallgeschütz, Uhrwerk, Runenfalle."""
from hilfe import *
VI, VH = '#4a1a90', '#e0b0ff'


@modell('Sense', 'Seelensense', 'Schatten', None)
def _(a):
    """Stiel entlang y (Griff unten bei 0, Kopf bei 1.9), Klinge nach -x gebogen, Schneide nach unten."""
    st = spline([(0, -.05, 0), (.05, .35, 0), (-.02, .85, 0), (.05, 1.35, 0), (0, 1.86, 0)], je(voll=8, pc=5, q=2)); a += rohr(st, lambda t: .024 + .006 * np.sin(t * 40) ** 2 * (S.art != 'q'), je(voll=12, pc=8, q=5), 'eiche', '#6a4a78')
    K = lambda u, v: np.stack([-1.28 * np.sin(u * 1.45) / np.sin(1.45), 1.84 + .16 * np.sin(u * 2.4) - .62 * u ** 2.2 - v * .26 * (1 - u) ** .62, 0 * u], -1)
    for s in (1, -1): a += flaeche(lambda u, v: K(u, v) + np.stack([0 * u, 0 * u, s * .020 * (1 - v) ** .7 * (1 - u * .8)], -1), je(voll=34, pc=22, q=9), je(voll=6, pc=4, q=2), 'weiss', None, beid=False, col=lambda u, v: np.repeat((.25 + .85 * v ** 1.6)[..., None], 3, -1)).stoff('geist')
    R = [K(np.array(u), np.array(0.0)) for u in np.linspace(0, .97, je(voll=22, pc=14, q=7))]; a += rohr(R, lambda t: .020 * (1 - t * .8), je(voll=8, pc=6, q=4), 'metall', SI)
    for i in range(je(voll=6, pc=6, q=3)): u = .08 + i * .13 * (1 if S.art != 'q' else 2); p = K(np.array(u), np.array(0.0)); a += dorn([p, p + A3(.02, .06, 0), p + A3(.07, .11 - u * .04, 0)], .018, .002, 7, 'metall', ('#5a5470', '#f0e8ff'), 3, rille=.02, seed=i) + rune(('sigma', 'keil', 'sanduhr', 'nblitz', 'omega', 'blitz')[i], .075 * (1 - u * .4), .005, '#e8c8ff').t(p[0], p[1] - .085 * (1 - u * .5), .016) + rune(('sigma', 'keil', 'sanduhr', 'nblitz', 'omega', 'blitz')[i], .075 * (1 - u * .4), .005, '#e8c8ff').r(0, 180, 0).t(p[0], p[1] - .085 * (1 - u * .5), -.016)
    a += dreh(spline([(0, -.075), (.045, -.05), (.055, .02), (.040, .075), (0, .08)], 4), 18, 'metall', GO).t(0, 1.80, 0) + kristall(.045, .15, 6, 'leucht', '#c070ff').t(.02, 1.95, 0) + kristall(.028, .12, 6, 'leucht', '#c070ff').t(0, -.12, 0) + sum(reif(.030, profil(.007, .016), 16, c=GO).t(np.interp(y, st[:, 1], st[:, 0]), y, 0) for y in (.02, .62, .70, 1.28, 1.55))
    for i in range(2): z = (-1) ** i; a += rohr(spline([(0, .66, z * .03), (.05, .56, z * .07), (.02, .44, z * .10), (.07, .30, z * .13)], 5), lambda t: .012 * (1 - t * .6), 6, 'pilz', '#8a3ac0')


@modell('Mondsichel', 'Mondsichel', 'Schatten', None)
def _(a):
    """Doppelklinge in der xz-Ebene, Halbmesser gut 0.5, dreht sich im Flug um y."""
    f = mond2d(.52, .52, 26); a += platte(f, .034, .012, 'metall', '#cfd4f0', kante=.5).r(-90, 0, 0).t(0, -.017, 0); a += platte(f * .84 + A3(-.035, 0)[:2], .046, .008, 'weiss', '#a88aff').stoff('leucht').r(-90, 0, 0).t(0, -.023, 0)
    w = np.linspace(-1.55, 1.55, je(voll=30, pc=18, q=9)); a += rohr(np.stack([-np.cos(w) * .525, 0 * w, np.sin(w) * .525], 1), lambda t: .014 * np.sin(t * np.pi) ** .5 + .002, je(voll=8, pc=6, q=4), 'weiss', '#f4eeff').stoff('leucht')
    for i, x in enumerate((-1.0, -.5, 0, .5, 1.0)): p = A3(-np.cos(x) * .40, 0, np.sin(x) * .40); a += kristall(.030, .075, 6, 'leucht', '#e8d8ff').t(*p) + reif(.036, profil(.006, .026), 14, c=GO).t(*p)
    a += torus(.10, .014, 28, 8, stoff='metall', c=GO).t(-.02, 0, 0) + sum(rohr([(-.11, 0, 0), (-.30, 0, z)], .012, 8, 'metall', GO) for z in (-.12, 0, .12)) + kristall(.050, .10, 6, 'leucht', '#ffffff').t(-.02, 0, 0)


@modell('Mond', 'Fluchmond', 'Schatten', None)
def _(a):
    """Mondsichel mit Gesicht in der xy-Ebene, Vorderseite +z, Höhe 1."""
    f = mond2d(.50, .56, 30); a += platte(f, .085, .034, 'metall', '#d8d4f4', kante=.35).t(0, 0, -.042) + platte(f * .80 + A3(-.045, 0)[:2], .100, .012, 'weiss', '#8a6ae8').stoff('leucht').t(0, 0, -.050)
    for i in range(7): w = np.radians(-84 + i * 28); p = A3(-np.cos(w) * .50, np.sin(w) * .50, 0); a += spitze(p, (p[0], p[1], 0), .10 + .05 * (i % 2 == 0), .022, 5, ('#8a6ae8', '#fff4ff'), 'eis', 'leucht', i, ringe=2)
    for i, (x, y, r) in enumerate(((-.36, .10, .045), (-.33, -.16, .035), (-.22, .30, .030), (-.18, -.33, .038), (-.40, -.03, .022))): a += torus(r, .009, 20, 6, stoff='metall', c='#b8b0e8').r(90, 0, 0).t(x, y, .046) + torus(r, .009, 20, 6, stoff='metall', c='#b8b0e8').r(90, 0, 0).t(x, y, -.046)
    a += stern(.13, .03, 5, '#ffe08a').t(.12, 0, -.01) + stern(.13, .03, 5, '#ffe08a').r(0, 180, 0).t(.12, 0, .01) + sum(rohr(spline([(.12, s * .12, 0), (.15, s * .28, 0), (.08, s * .42, 0)], 4), .008, 6, 'metall', GO) for s in (1, -1))


@modell('Auge', 'Fluchauge', 'Schatten', None)
def _(a):
    """Blickt nach +z, Breite 1: Augapfel in dornigen Lidern."""
    a += kugel(.225, 34, 'weiss', '#f4e0f4').stoff('leucht').s_(1, 1, .82); I = kugel(.130, 28, 'weiss', '#e040c0').stoff('leucht').s_(1, 1, .42).t(0, 0, .150); r = np.hypot(I.P[:, 0], I.P[:, 1]) / .13; w = np.arctan2(I.P[:, 1], I.P[:, 0]); I.C = misch('#ffd0f4', '#9a1a8a', np.clip(r, 0, 1)) * (.8 + .3 * np.cos(w * 14) * (r > .4))[:, None]; a += I
    a += kugel(.045, 16, 'lack', '#0c0410').s_(.62, 1.75, .40).t(0, 0, .197) + kugel(.018, 8, 'weiss', '#ffffff').stoff('leucht').t(-.045, .055, .195); n = je(voll=26, pc=16, q=8)
    for s in (1, -1):
        L = lambda t, o=0.0: np.stack([(t - .5) * 1.02, s * (.205 + o) * np.sin(t * np.pi) ** .8, .075 + .10 * np.sin(t * np.pi)], -1); t = np.linspace(0, 1, n); a += rohr(L(t), lambda k: .016 + .046 * np.sin(k * np.pi) ** .7, je(voll=12, pc=8, q=5), 'obsidian', '#c8a0d0') + rohr(L(t, .0) + A3(0, -s * .032, .036), lambda k: .003 + .008 * np.sin(k * np.pi), 6, 'weiss', '#ff7ae0').stoff('leucht')
        for i in range(je(voll=9, pc=9, q=5)): u = (i + 1) / (je(voll=9, pc=9, q=5) + 1); p = L(np.array(u), .03); d = A3((u - .5) * 1.5, s, .25); l = .13 + .12 * np.sin(u * np.pi); a += dorn([p, p + d * l * .6, p + d * l + A3((u - .5) * .10, 0, .02)], .028, .002, 8, 'obsidian', ('#8a5a9a', '#ffc8f8'), 3, rille=.05, seed=i)
    for i in range(je(voll=7, pc=7, q=4)): w = i * .9; a += ader([(np.cos(w) * .13, np.sin(w) * .13, .150), (np.cos(w + .15) * .18, np.sin(w + .15) * .18, .105), (np.cos(w - .05) * .215, np.sin(w - .05) * .215, .03)], .005, '#ff4aa0')
    a += dreh(spline([(0, -.20), (.12, -.17), (.20, -.08), (.21, 0)], 4), 24, 'obsidian', '#8a5a9a').r(90, 0, 0)


@modell('Kette', 'Kettenglied', 'Schatten', None, kit='kit')
def _(a):
    """Ein Glied entlang x, Länge 1 (wird aneinandergereiht, jedes zweite um 90 Grad gedreht)."""
    w = np.linspace(0, TAU, je(voll=30, pc=20, q=12) + 1)[:-1]; x = np.cos(w); z = np.sin(w); P = np.stack([np.sign(x) * np.abs(x) ** .7 * .48, z * .26, 0 * w], 1); a += rohr(P, .085, je(voll=10, pc=7, q=5), 'eisen', '#a890c0', geschlossen=True) + sum(torus(.092, .024, 14, 6, stoff='metall', c=GO).r(0, 0, 90).t(0, s * .26, 0) for s in (1, -1)) + sum(kugel(.035, 8, 'weiss', '#e070ff').stoff('leucht').t(s * .55, 0, 0) for s in (1, -1))


@modell('Portalring', 'Schattentor', 'Schatten', None)
def _(a):
    """Dornenreif in der xy-Ebene, Halbmesser 0.5."""
    n = je(voll=90, pc=54, q=24); w = np.linspace(0, TAU, n + 1)[:-1]
    for s in range(3): q = w * 7 + s * TAU / 3; r = .47 + .030 * np.cos(q); a += rohr(np.stack([np.cos(w) * r, np.sin(w) * r, .030 * np.sin(q)], 1), .021, je(voll=8, pc=6, q=4), 'obsidian' if s else 'weiss', ('#d8b0ff', '#a07ab8', '#8a64a4')[s], geschlossen=True).stoff('atlas' if s else 'leucht')
    for i in range(je(voll=20, pc=16, q=8)): u = i * TAU / je(voll=20, pc=16, q=8); d = A3(np.cos(u), np.sin(u), 0); e = A3(-np.sin(u), np.cos(u), 0); l = .16 if i % 4 == 0 else .09; a += dorn([d * .48, d * (.50 + l * .5) + e * l * .15, d * (.50 + l * .9) + e * l * .65], .024, .002, 8, 'obsidian', ('#7a5a8a', '#f0c8ff'), 3, rille=.05, seed=i)
    for i in range(4): u = i * TAU / 4 + TAU / 8; a += kristall(.040, .13, 6, 'leucht', '#c070ff').r(0, 0, np.degrees(u) - 90).t(np.cos(u) * .50, np.sin(u) * .50, 0) + reif(.045, profil(.008, .018), 14, c=GO).r(0, 0, np.degrees(u) - 90).t(np.cos(u) * .50, np.sin(u) * .50, 0)


@modell('Seele', 'Seele', 'Wesen', None)
def _(a):
    """Kapuzenwesen: Gesicht nach -z, Schleppe läuft nach +z aus."""
    B = lambda *p: A3(*p)
    def f(P):
        Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); k = sdf.smin(sdf.ellipsoid(Q, B(0, .02, -.24), B(.115, .13, .12)), sdf.cone(Q, B(0, 0, -.16), B(0, -.03, .20), .115, .070), .08); k = sdf.smin(k, sdf.cone(Q, B(0, -.03, .20), B(0, .03, .74), .070, .010), .06); k = sdf.smin(k, sdf.cone(Q, B(.08, -.05, -.10), B(.17, -.06, -.26), .036, .020), .05); k = sdf.smin(k, sdf.cone(Q, B(0, .13, -.20), B(0, .16, -.05), .040, .014), .05)
        return sdf.smax(k, -sdf.ellipsoid(Q, B(0, -.005, -.345), B(.070, .085, .065)), .014)
    a += weichform(f, (-.24, -.2, -.42), (.24, .24, .78), .010, 6000, c='#7a7a7a') + sum(kugel(.017, 10, 'weiss', '#ffffff').stoff('geist').s_(1, 1.4, .7).t(s * .030, .008, -.300) for s in (1, -1))
    n = je(voll=9, pc=8, q=5); u = np.linspace(-1, 1, n); a += federn(np.stack([u * .05, -.02 - .03 * np.abs(u), .22 + 0 * u], 1), np.stack([u * .5, -.10 + .1 * np.cos(u * 4), 1 + 0 * u], 1), (0, 1, 0), .46 - .12 * np.abs(u), .07, .55, haeng=-.12)


@modell('Stern', 'Sternfunke', 'Arkan', None)
def _(a):
    """Fünfzackiger Stern, Vorderseite -z und +z gleich, Umkreis 0.5."""
    q = stern2d(5, .215, .50); a += platte(q, .02, 0, 'weiss', '#ffe8b8', woelb=.135, unten=False).stoff('leucht') + platte(q, .02, 0, 'weiss', '#ffe8b8', woelb=.135, unten=False).stoff('leucht').r(0, 180, 0); a += sum(rohr([(*q[i], 0), (*q[(i + 1) % 10], 0)], .021, je(voll=8, pc=6, q=4), 'metall', GO) for i in range(10)) + sum(kugel(.030, 10, 'metall', GO).t(*q[i], 0) for i in range(0, 10, 2))
    for s in (1, -1): a += kristall(.075, .13, 6, 'leucht', '#ffc8ff').r(90, 0, 0).t(0, 0, s * .135) + sum(ader([(*(q[i] * .30), s * .125), (*(q[i] * .82), s * .052)], .008, '#ff9af0') for i in range(0, 10, 2))


@modell('Sternring', 'Sternring', 'Arkan', None)
def _(a):
    """Schmaler Reif in der xz-Ebene, Halbmesser 0.5, mit Sternen besetzt."""
    a += reif(.495, profil(.008, .012), 60, c=GO) + torus(.470, .0045, 60, 6, stoff='weiss', c='#f0c0ff').stoff('leucht')
    for i in range(6): w = i * 60; k = stern(.045, .012, 4, '#ffe8a0').r(-90, 0, 0).t(.495, .010, 0) if i % 2 == 0 else kristall(.020, .06, 6, 'leucht', '#e8a0ff').t(.495, 0, 0); a += k.r(0, w, 0) + (kugel(.026, 14, 'lack', ('#6a8af0', '#f08ab0', '#8ae0b0')[i // 2]).t(.470, 0, 0).r(0, w + 30, 0) + torus(.040, .0035, 18, 5, stoff='metall', c=GO).r(18, 0, 12).t(.470, 0, 0).r(0, w + 30, 0))


@modell('Arkanpfeil', 'Arkaner Pfeil', 'Arkan', None)
def _(a):
    m = kristall(.050, .34, 6, 'leucht', '#e09aff', oben=.25).t(0, .13, 0) + kristall(.028, .24, 6, 'leucht', '#fff0ff').r(0, 30, 0).t(0, .14, 0)
    for i in range(3): w = i * 120; m = m + (platte([(.020, -.02), (.085, -.085), (.060, .0), (.075, .075), (.022, .10)], .012, .004, 'metall', GO).t(0, 0, -.006) + kristall(.012, .045, 6, 'leucht', '#ffb0ff').t(.074, .0, 0) + rohr(spline([(.018, -.02, 0), (.036, -.11, 0), (.010, -.20, 0), (.0, -.28, 0)], 5), lambda t: .010 * (1 - t * .7), je(voll=8, pc=6, q=4), 'metall', GO)).r(0, w, 0)
    a += vorn(m + reif(.034, profil(.006, .012), 18, c=GO).t(0, .015, 0) + torus(.052, .0045, 22, 6, stoff='weiss', c='#ffd8ff').stoff('leucht').r(14, 0, 0).t(0, -.06, 0) + torus(.040, .004, 20, 6, stoff='weiss', c='#ffd8ff').stoff('leucht').r(-12, 0, 8).t(0, -.13, 0))


@modell('Kristall', 'Arkankristall', 'Arkan', None)
def _(a):
    """Schwebender Kristall des Geschützes, blickt nach -z, etwa 0.7 hoch."""
    a += kristall(.125, .62, 8, 'leucht', '#c87aff', oben=.30) + kristall(.070, .46, 6, 'leucht', '#fff0ff').r(0, 20, 0)
    for i in range(6): w = i * TAU / 6; d = A3(np.cos(w), 0, np.sin(w)); a += spitze(d * .10 - UP * .04, d * .75 + UP * (1 if i % 2 else -1), .24, .034, 5, ('#8a3ae0', '#ffe8ff'), 'kristall', 'leucht', 5 + i, ringe=3)
    a += reif(.150, profil(.010, .016), 30, c=GO) + sum((dorn([(.15, 0, 0), (.21, .03 * s, 0), (.20, .12 * s, 0)], .018, .002, 8, 'metall', (GO2, '#fff0b8'), 3, rille=.02)).r(0, i * 90, 0) for i in range(4) for s in (1, -1)) + torus(.055, .010, 22, 8, stoff='metall', c=GO).r(90, 0, 0).t(0, 0, -.135) + kugel(.034, 14, 'weiss', '#ffffff').stoff('leucht').t(0, 0, -.13)


@modell('Geschuetz_Fuss', 'Arkanes Geschütz', 'Arkan', None)
def _(a):
    a += kantig([(.40, -.06), (.40, .04), (.36, .08), (.27, .10), (.27, .15), (.22, .17)], 6, 'stein', '#b0a4c8', c2='#6a5e88', dreh_=30) + reif(.262, profil(.018, .020), 36, c=GO).t(0, .125, 0) + runenkranz(.312, .087, .075, .0055, '#e0a0ff', 6, ['raute', 'omega', 'sanduhr'], liegend=True)
    a += dreh(spline([(.20, .17), (.10, .22), (.070, .36), (.095, .50), (.070, .60), (.115, .74), (.150, .80), (.150, .83), (0, .83)], 4), 28, 'stein', '#c8bce0', mod=lambda w, y: 1 + .045 * np.cos(w * 8) * (S.art != 'q')) + reif(.100, profil(.012, .018), 26, c=GO).t(0, .50, 0) + reif(.150, profil(.014, .016), 30, c=GO).t(0, .815, 0)
    for i in range(3): w = i * 120; a += (rohr(spline([(.12, .80, 0), (.30, .86, 0), (.36, 1.06, 0), (.28, 1.24, 0)], 6), lambda t: .028 * (1 - t * .72), je(voll=10, pc=7, q=5), 'metall', GO) + kristall(.030, .11, 6, 'leucht', '#d890ff').t(.275, 1.29, 0) + kristall(.022, .08, 6, 'leucht', '#d890ff').t(.375, 1.05, 0) + dorn(spline([(.20, .11, 0), (.33, .16, 0), (.38, .30, 0)], 4), .026, .003, 9, 'metall', (GO2, '#fff0b8'), 3, rille=.02)).r(0, w, 0)
    a += erdkranz(.40, 13, 4, '#b8b0c8', 'stein', .060, '#7a7090')


def zahnrad(r, n, d, stoff='metall', c=GO, spk=5, loch=.18):
    """Zahnrad in der xy-Ebene."""
    k = n * 4; w = np.arange(k) * TAU / k; q = np.where((np.arange(k) % 4) < 2, r, r * .88); a = np.stack([np.cos(w - TAU / k * .5) * q, np.sin(w - TAU / k * .5) * q], 1); i = np.stack([np.cos(w - TAU / k * .5), np.sin(w - TAU / k * .5)], 1) * r * .70
    m = M(); I2 = np.roll(i, -1, 0); A2 = np.roll(a, -1, 0)
    for j in range(k): m = m + platte([a[j], A2[j], I2[j], i[j]], d, 0, stoff, c, unten=True)
    m = m.t(0, 0, -d / 2) + sum(quader(r * .56, r * .11, d * .7, stoff, .004, 0, c).t(r * .44, 0, 0).r(0, 0, s * 360 / spk) for s in range(spk)) + dreh([(0, d * .9), (r * loch * .7, d * .85), (r * loch, d * .5), (r * loch, -d * .5), (r * loch * .7, -d * .85), (0, -d * .9)], 20, stoff, c).r(90, 0, 0); return m
@modell('Zahnrad1', 'Zahnrad, groß', 'Zeit', None)
def _(a): a += zahnrad(.5, 20, .055) + torus(.40, .014, 44, 8, stoff='weiss', c='#d0a0ff').stoff('leucht').r(90, 0, 0).t(0, 0, .030) + torus(.40, .014, 44, 8, stoff='weiss', c='#d0a0ff').stoff('leucht').r(90, 0, 0).t(0, 0, -.030) + sum(niete(.016).t(np.cos(w) * .40, np.sin(w) * .40, s * .028) for w in np.arange(5) * TAU / 5 + .6 for s in (1,)) + kugel(.045, 14, 'weiss', '#f0d8ff').stoff('leucht')
@modell('Zahnrad2', 'Zahnrad, klein', 'Zeit', None)
def _(a): a += zahnrad(.5, 12, .085, c='#e08a5a', spk=4, loch=.24) + kugel(.075, 14, 'weiss', '#fff0c0').stoff('leucht')


@modell('Zeiger1', 'Stundenzeiger', 'Zeit', None, kit='kit')
def _(a): a += platte([(-.022, -.12), (.022, -.12), (.030, .30), (.085, .42), (.030, .50), (0, .74), (-.030, .50), (-.085, .42), (-.030, .30)], .030, .010, 'metall', GO).t(0, 0, -.015) + kristall(.040, .12, 6, 'leucht', '#e0b0ff').t(0, .42, .012) + torus(.055, .014, 20, 8, stoff='metall', c=GO).r(90, 0, 0)
@modell('Zeiger2', 'Minutenzeiger', 'Zeit', None, kit='kit')
def _(a): a += platte([(-.016, -.18), (.016, -.18), (.020, .55), (.055, .66), (.018, .74), (0, 1.0), (-.018, .74), (-.055, .66), (-.020, .55)], .024, .008, 'metall', SI).t(0, 0, -.012) + kristall(.026, .09, 6, 'leucht', '#ffe0a0').t(0, .66, .010) + torus(.16, .010, 26, 6, stoff='metall', c=SI).s_(.30, 1, 1).r(90, 0, 0).t(0, -.12, 0)


@modell('Zifferring', 'Zifferring', 'Zeit', None)
def _(a):
    """Liegender Ring, Halbmesser 0.5, mit römischen Ziffern und Minutenstrichen."""
    a += reif(.480, profil(.022, .010), 84, c=GO) + reif(.385, profil(.006, .008), 72, c=SI); STR = dict(I=[(0, 0)], V=1, X=2); Z = ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']
    for i, z in enumerate(Z):
        b = {'I': .012, 'V': .026, 'X': .026}; ges = sum(b[c] for c in z); x = -ges / 2; m = M(); st = lambda p, q: rohr([(*p, 0), (*q, 0)], .0034, je(voll=6, pc=4, q=3), 'weiss', '#ffe8c0').stoff('leucht')
        for c in z:
            w = b[c]; u = x + w / 2; x += w
            if c == 'I': m = m + st((u, -.026), (u, .026))
            if c == 'V': m = m + st((u - .009, .026), (u, -.026)) + st((u, -.026), (u + .009, .026))
            if c == 'X': m = m + st((u - .009, .026), (u + .009, -.026)) + st((u - .009, -.026), (u + .009, .026))
        a += m.r(-90, 0, 0).t(0, .006, -.432).r(0, -i * 30, 0)
    for i in range(je(voll=60, pc=60, q=12)): k = je(voll=60, pc=60, q=12); a += quader(.004 if i % 5 else .008, .006, .018, 'metall', 0, c=GO).t(0, 0, -.396).r(0, i * 360 / k, 0)


@modell('Runenstein', 'Runenfalle, Siegelstein', 'Arkan', None)
def _(a):
    """Flacher Siegelstein, Halbmesser 0.5, Oberseite bei y 0.07."""
    a += kantig([(.46, -.05), (.48, .02), (.45, .055), (.40, .065), (0.001, .065)], 8, 'stein', '#a89cc4', c2='#5e5278', dreh_=22.5) + reif(.385, profil(.012, .010), 48, c=GO).t(0, .068, 0) + runenkranz(.325, .072, .085, .0065, '#e8a0ff', 8, liegend=True) + reif(.250, profil(.006, .008), 40, c=GO).t(0, .068, 0)
    a += sum(rohr([(np.cos(w) * .24, .074, np.sin(w) * .24), (np.cos(w + TAU * 3 / 8) * .24, .074, np.sin(w + TAU * 3 / 8) * .24)], .0055, 6, 'weiss', '#ffc0ff').stoff('leucht') for w in np.arange(8) * TAU / 8) + sum(kristall(.030, .10, 6, 'leucht', '#d890ff').t(np.cos(w) * .43, .085, np.sin(w) * .43) for w in np.arange(4) * TAU / 4 + TAU / 8)
    a += dreh([(0, .11), (.05, .10), (.09, .075), (.10, .06)], 20, 'metall', GO) + kristall(.045, .12, 6, 'leucht', '#ffe0ff').t(0, .13, 0)


@modell('Runenring', 'Runenring', 'Arkan', None)
def _(a):
    """Schwebender Reif, Halbmesser 0.5, Runen auf der Außenseite."""
    a += reif(.480, profil(.010, .044), 72, c='#8a7ab0', stoff='eisen') + reif(.480, profil(.016, .008), 72, c=GO).t(0, .046, 0) + reif(.480, profil(.016, .008), 72, c=GO).t(0, -.046, 0) + runenkranz(.4925, 0, .058, .0045, '#f0b0ff', 14)
    for i in range(3): a += (kristall(.030, .11, 6, 'leucht', '#e8a0ff').t(.50, 0, 0) + reif(.031, profil(.005, .010), 14, c=GO).t(.50, 0, 0)).r(0, i * 120, 0)

"""Morl: Felsspitzen mit Kristalladern, Steinschlag, Knochenhand, Wurfhacke, Sprengfass, Geisterlore."""
from hilfe import *
FE, FE2, AQ, AQ2 = '#a89c90', '#5e5650', '#0c8a90', '#a8fff4'


def fels(a, L, seed):
    for i, (x, z, nx, nz, h, w) in enumerate(L): a += spitze((x, -.06, z), (nx, 1, nz), h, w, 7, ('#6e645c', '#dccdb8'), 'stein', 'atlas', seed + i, .22, ringe=6, kern=.2)


@modell('Z_Stachel1', 'Erzspitze', 'Mine', None)
def _(a):
    fels(a, [(0, 0, .02, .14, .92, .15), (-.13, .02, -.45, .1, .48, .10), (.03, -.13, .1, -.55, .40, .09)], 5)
    for i, (x, y, z, d, h) in enumerate([(.13, .10, .06, (.8, .8, .3), .46), (.08, .34, .10, (.5, .8, .7), .32), (-.05, .06, .15, (-.3, .7, 1), .36), (-.09, .42, -.02, (-.9, .6, -.1), .22), (.06, .02, -.16, (.5, .8, -.8), .30), (.16, .0, -.04, (1, .6, -.2), .26)][:je(voll=6, pc=6, q=4)]): a += spitze((x, y, z), d, h, .052, 6, (AQ, AQ2), 'kristall', seed=40 + i, ringe=4)
    a += erdkranz(.21, 8, 5, FE, c2=FE2, gr=.075)
@modell('Z_Stachel2', 'Kristalldruse', 'Mine', None)
def _(a):
    fels(a, [(-.08, .02, -.24, .1, .56, .12), (.12, -.05, .4, -.2, .42, .10)], 17)
    for i, (x, z, nx, nz, h, w) in enumerate([(.02, .02, .05, .12, 1.0, .088), (.10, .06, .5, .3, .62, .062), (-.08, .10, -.4, .5, .56, .058), (-.02, -.10, -.1, -.6, .46, .052), (.12, -.06, .8, -.3, .38, .045), (-.14, -.04, -.9, -.2, .34, .042)][:je(voll=6, pc=6, q=4)]): a += spitze((x, -.03, z), (nx, 1, nz), h, w, 6, (AQ, AQ2) if i % 3 != 1 else ('#4a2a9a', '#d8b0ff'), 'kristall', seed=60 + i, ringe=5)
    a += erdkranz(.21, 8, 9, FE, c2=FE2, gr=.075)


@modell('Z_Brocken', 'Erzbrocken', 'Mine', None)
def _(a): a += klotz((.5, .42, .46), 7, 15, c='#b4a698', c2='#6e645c', schief=.42, schnitt=(.66, .94)) + spitze((.26, .18, .16), (.7, .8, .5), .30, .075, 6, (AQ, AQ2), 'kristall', seed=3) + spitze((.14, .26, .24), (.3, .8, .8), .24, .06, 6, (AQ, AQ2), 'kristall', seed=4) + spitze((-.3, .1, -.2), (-1, .5, -.6), .22, .06, 6, (AQ, AQ2), 'kristall', seed=5)


@modell('Z_Fels', 'Stürzender Fels', 'Mine', None)
def _(a):
    a += klotz((.62, .50, .58), 12, 18, c='#ac9e92', c2='#6a605a', schief=.45, schnitt=(.62, .92), rau=.03)
    for i, (x, z, h, w) in enumerate([(0, 0, .95, .24), (.28, .1, .60, .16), (-.25, .16, .55, .15), (.05, -.30, .50, .14), (-.18, -.22, .38, .12)]): a += spitze((x, -.24, z), (x * .4, -1, z * .4), h, w, 7, ('#7e7268', '#dccdb8'), 'stein', 'atlas', 80 + i, .1, ringe=5, kern=.2)
    for i in range(je(voll=9, pc=7, q=4)): w = i * 2.4; a += spitze((np.cos(w) * .42, .12 + .06 * (i % 3), np.sin(w) * .40), (np.cos(w), .5, np.sin(w)), .26 + .05 * (i % 3), .055, 6, (AQ, AQ2), 'kristall', seed=100 + i)


def _knochen(a, p, q, r0, r1, g=0.0, dick=1.5): p, q = np.asarray(p, float), np.asarray(q, float); d = q - p; a += rohr(np.array([p, p + d * .12, p + d * .5, p + d * .88, q]), lambda t: np.interp(t, [0, .12, .5, .88, 1], [r0 * dick * .7, r0 * 1.2, (r0 + r1) * .42, r1 * 1.2, r1 * dick * .7]), 12, 'knochen', '#e8d8b0').f('#f0e2bc') + kugel(r0 * dick * .86, 12, 'knochen', '#dcc894').t(*p) + kugel(r1 * dick * .86, 12, 'knochen', '#e8d8ac').t(*q)


@modell('Z_Hand', 'Totenhand', 'Mine', None)
def _(a):
    """Greift aus dem Boden, Handfläche nach +z."""
    _knochen(a, (-.05, -.15, 0), (-.06, .40, -.03), .055, .06); _knochen(a, (.05, -.15, -.02), (.06, .40, -.05), .048, .055)
    for i in range(5): a += brocken((.052, .042, .04), 20 + i, 8, 9, 4, c='#e0cc98', stoff='knochen').t(-.09 + .045 * i, .45 + .015 * (i % 2), -.03)
    for i, x in enumerate((-.115, -.04, .035, .11)): k = (.86, 1.0, .96, .80)[i]; s = x * 1.5; P = [(x * .8, .49, -.03), (s * .92, .67, -.05), (s * 1.12, .67 + .17 * k, .03), (s * 1.22, .67 + .25 * k, .16), (s * 1.18, .67 + .22 * k, .27)]; [_knochen(a, P[j], P[j + 1], .034 - .005 * j, .031 - .005 * j) for j in range(4)]; a += dorn([P[4], (s * 1.17, .67 + .16 * k, .33), (s * 1.12, .67 + .08 * k, .35)], .022, .002, 6, 'knochen', ('#c0a468', '#fff0c0'), 1, rille=0)
    P = [(.13, .47, -.02), (.24, .56, .06), (.29, .66, .17), (.25, .70, .27)]; [_knochen(a, P[j], P[j + 1], .036 - .006 * j, .032 - .006 * j) for j in range(3)]; a += dorn([P[3], (.22, .68, .33), (.18, .63, .35)], .022, .002, 6, 'knochen', ('#c0a468', '#fff0c0'), 1, rille=0)
    a += ader([(-.05, .05, .05), (-.055, .25, .045), (0, .47, .03), (-.04, .66, .0)], .014, '#7affea') + ader([(.055, .08, .03), (.06, .28, .02), (.05, .48, .02), (.05, .68, .0)], .012, '#7affea') + dreh([(.075, .30), (.085, .31), (.09, .35), (.085, .39), (.075, .40)], 18, 'eisen', '#8a7c74', 1.0).t(0, 0, -.04) + erdkranz(.17, 9, 4, FE, c2=FE2, gr=.07)


@modell('Z_Hacke', 'Morls Wurfhacke', 'Mine', None)
def _(a):
    """Liegt flach in der xy-Ebene, Schwerpunkt im Ursprung; dreht sich im Flug um z."""
    a += dreh(spline([(0, -.80), (.055, -.79), (.05, -.60), (.038, -.2), (.042, .3), (.05, .52), (0, .54)], 5), 14, 'eiche', '#ffcf9a', hart=180) + dreh([(.058, -.74), (.066, -.72), (.066, -.64), (.058, -.62)], 14, 'metall', '#d8a048', 1.0) + sum((dreh([(.050, y), (.057, y + .012), (.050, y + .024)], 12, 'eiche', '#c07850') for y in np.linspace(-.52, -.20, 9)), M())
    for s in (1, -1): p = [(0, .46, 0), (s * .22, .50, 0), (s * .46, .45, 0), (s * .66, .32, 0), (s * .80, .12, 0)]; a += rohr(spline(p, 6), lambda t: .075 * (1 - t) ** .7 + .004, 9, 'eisen', '#8a8f9a', 1.0).f('#a8b0c0') + ader([(q[0], q[1] + .070 * (1 - i / 4.4) ** .7, .012) for i, q in enumerate(p)], .014, '#7af0e8') + dorn([(s * .16, .55, 0), (s * .20, .64, 0), (s * .28, .70, 0)], .035, .003, 7, 'eisen', ('#6a7080', '#c8d4e4'), 1, rille=0)
    a += quader(.20, .19, .15, 'eisen', .02, c='#747a88', g=1.0).t(0, .47, 0) + sum((juwel(.032, .05, 'leucht', '#a0fff4', .016).r(0, y, 0).t(0, .47, .076 if y == 0 else -.076) for y in (0, 180)), M()) + sum((kugel(.016, 8, 'metall', '#f0c060', 1.0).t(x, .47 + y, z) for x in (-.075, .075) for y in (-.07, .07) for z in (-.077, .077)), M())


@modell('Z_Fass', 'Sprengfass', 'Mine', None)
def _(a):
    n = 12
    for i in range(n): w = i * TAU / n; a += flaeche(lambda u, v: np.stack([np.sin(w + (u - .5) * TAU / n * .95) * (.30 + .10 * np.sin(v * np.pi)), (v - .5) * .92, np.cos(w + (u - .5) * TAU / n * .95) * (.30 + .10 * np.sin(v * np.pi))], -1), 5, 12, 'lack', ['#c8382c', '#b02c24', '#d84a34'][i % 3], beid=False)
    a += sum((dreh([(r + .004, y - .035), (r + .024, y - .03), (r + .024, y + .03), (r + .004, y + .035)], 28, 'eisen', '#7a7480', 1.0) for r, y in ((.325, -.38), (.396, -.13), (.396, .13), (.325, .38))), M()) + sum((dreh([(0, 0), (.29, 0), (.29, .02), (0, .02)], 26, 'eiche', '#f0c090').t(0, y, 0) for y in (-.45, .42)), M())
    a += sum((kugel(.018, 7, 'metall', '#e8c070', 1.0).t(np.cos(w) * r, y, np.sin(w) * r) for r, y in ((.418, .13), (.418, -.13), (.346, .38), (.346, -.38)) for w in np.arange(je(voll=9, pc=8, q=0)) * TAU / je(voll=9, pc=8, q=1)), M())
    for w in (0, 180): a += (platte(np.array([(.0, .10), (.07, .04), (.075, -.02), (.04, -.06), (.04, -.10), (-.04, -.10), (-.04, -.06), (-.075, -.02), (-.07, .04)]), .012, .002, 'knochen', '#fff2cc') + sum((kugel(.018, 8, 'weiss', '#2a0c08').t(x, .012, .010) for x in (-.032, .032)), M()) + sum((quader(.20, .028, .010, 'knochen', .003, c='#f4e4b8').r(0, 0, z).t(0, -.13, .003) for z in (24, -24)), M())).t(0, .03, .402).r(0, w, 0)
    a += rohr(spline([(0, .43, 0), (.02, .52, .01), (.08, .60, .02), (.16, .62, 0), (.21, .69, -.02)], 5), .016, 8, 'eiche', '#cbb58a') + kugel(.045, 10, 'lava', '#ffd060').stoff('leucht').t(.215, .70, -.02) + spitze((.215, .70, -.02), (.2, 1, 0), .16, .03, 5, ('#ff7a18', '#fff0a0'), 'lava', seed=3) + spitze((.215, .70, -.02), (.9, .5, .3), .11, .022, 5, ('#ff7a18', '#fff0a0'), 'lava', seed=4)
    a += sum((ader([(np.sin(w) * .33, -.40, np.cos(w) * .33), (np.sin(w + .1) * .405, -.10, np.cos(w + .1) * .405), (np.sin(w - .05) * .40, .12, np.cos(w - .05) * .40), (np.sin(w) * .34, .34, np.cos(w) * .34)], .010, '#ff8a30') for w in (.8, 2.4, 4.0, 5.6)), M())


@modell('Z_Lore', 'Geisterlore', 'Mine', None)
def _(a):
    """Fährt nach +z. Kasten, Räder, Schädellaterne, Kristallfracht."""
    b, h, l = .52, .78, .86; HO = ('#e8c8a8', '#c8a888', '#ffdcb8')
    for i in range(6): y = .34 + i * .118; k = 1 + .10 * i / 5; [a.__iadd__(quader(.05, .112, l * 2 * k, 'eiche', .008, c=HO[i % 3], ax=2).t(s * b * k, y, 0)) for s in (1, -1)]; [a.__iadd__(quader(b * 2 * k, .112, .05, 'eiche', .008, c=HO[(i + 1) % 3]).t(0, y, s * l * k)) for s in (1, -1)]
    a += quader(b * 2, .06, l * 2, 'eisen', .01, c='#5c5866', g=1.0).t(0, .28, 0)
    for x in (1, -1):
        for z in (1, -1): a += quader(.09, .80, .09, 'eisen', .012, c='#787486', g=1.0).r(0, 0, -x * 3.4).t(x * (b + .035), .66, z * (l + .03)); a += (dreh([(0, -.05), (.05, -.05), (.05, .05), (0, .05)], 14, 'metall', '#d8a048', 1.0) + dreh([(.17, -.04), (.21, -.04), (.21, .02), (.235, .03), (.235, .045), (.17, .045)], 28, 'eisen', '#8a8698', 1.0) + sum((quader(.17, .03, .03, 'eisen', .006, c='#74707e', g=1.0).t(.11, 0, 0).r(0, w, 0) for w in range(0, 360, 60)), M())).r(0, 0, 90 * x).t(x * (b - .02), .235, z * .52)
        a += sum((kugel(.022, 8, 'metall', '#e0b060', 1.0).t(x * (b + .085), y, z * (l + .03)) for y in (.40, .62, .84, .98) for z in (1, -1)), M()) + quader(.07, .05, l * 2.3, 'eisen', .012, c='#8a8698', g=1.0, ax=2).t(x * (b + .075), 1.03, 0)
    a += sum((quader(b * 2.34, .05, .07, 'eisen', .012, c='#8a8698', g=1.0).t(0, 1.03, s * (l + .09)) for s in (1, -1)), M())
    K = kugel(.24, 24, 'knochen', '#f0e4c0', sy=.95).t(0, .74, l + .16) + brocken((.15, .10, .12), 5, 12, 9, 4, c='#e8d8ac', stoff='knochen').t(0, .56, l + .25)   # Schädel als Laterne
    a += K + sum((kugel(.070, 14, 'weiss', '#8afff0', sy=1.1).stoff('leucht').t(x, .74, l + .35) for x in (-.09, .09)), M()) + sum((quader(.034, .062, .03, 'knochen', .006, c='#fff2d0').t(x, .49, l + .36) for x in (-.09, -.045, 0, .045, .09)), M()) + dorn([(.18, .88, l + .14), (.34, 1.0, l + .2), (.42, 1.18, l + .3)], .05, .004, 9, 'knochen', ('#b89c68', '#fff0c8'), rille=.05) + dorn([(-.18, .88, l + .14), (-.34, 1.0, l + .2), (-.42, 1.18, l + .3)], .05, .004, 9, 'knochen', ('#b89c68', '#fff0c8'), rille=.05)
    g = np.random.default_rng(8)
    for i in range(je(voll=20, pc=14, q=7)): x, z = g.uniform(-.40, .40), g.uniform(-.68, .68); a += spitze((x, .86, z), (x * .8 + g.normal(0, .2), 1, z * .5 + g.normal(0, .2)), g.uniform(.32, .70), g.uniform(.05, .10), 6, (AQ, AQ2) if i % 4 else ('#4a2a9a', '#d8b0ff'), 'kristall', seed=200 + i, ringe=4)
    a += sum((brocken((.2, .16, .2), 50 + i, 10, 9, 5, c=FE, c2=FE2).t(x, .90, z) for i, (x, z) in enumerate([(-.26, -.5), (.2, -.2), (-.18, .22), (.24, .54), (0, -.74), (-.3, .66), (.28, -.62)])), M()) + quader(.9, .06, 1.6, 'stein', .02, c='#3a3532').t(0, .84, 0)

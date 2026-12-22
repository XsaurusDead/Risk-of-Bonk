"""Kheret: Sandsteinspitzen mit Goldkappen, Sonnenobelisk, Deckenblöcke, Sonnenscheibe."""
from hilfe import *
SA, SA2, GO, LI = '#d8ac68', '#a87a40', '#f8c040', '#2a54a8'


def pfeiler(p, d, h, b, seed, gold=True, k=4):
    """Vierkantiger Sandsteinpfeiler, nach oben schmaler, mit Pyramidenspitze; gold: Goldkappe, Goldreif und Sonnenstein."""
    g = np.random.default_rng(seed); y = h * .80; r = b * 1.35; q = lambda t: r * (1 - .34 * t); dr = 45 + g.uniform(-14, 14); m = kantig([(r * 1.04, 0), (r, h * .03), (q(.35), y * .35), (q(.36) * .985, y * .36), (q(.7), y * .70), (q(1), y)], 4, 'sandstein', SA, dreh_=dr, seed=seed, rau=b * .035, c2=SA2)
    if gold: m = m + kantig([(q(1) * 1.10, y - h * .035), (q(1) * 1.14, y - h * .03), (q(1) * 1.14, y), (q(1) * 1.03, y + h * .008), (0, h)], 4, 'metall', GO, 1.0, dreh_=dr) + kantig([(q(.42) * 1.06, y * .42), (q(.42) * 1.07, y * .425), (q(.45) * 1.07, y * .455), (q(.45) * 1.02, y * .46)], 4, 'metall', GO, 1.0, dreh_=dr)
    else: m = m + kantig([(q(1), y), (q(1) * .62, y + h * .10), (0, h)], 4, 'sandstein', '#f0cc90', dreh_=dr, seed=seed + 1)
    if gold and je(voll=1, pc=1, q=0): m = m + sum((juwel(b * .26, b * .46, 'leucht', '#ffc850', b * .10).r(-4, 0, 0).t(0, y * .62, q(.62) * .71).r(0, 45 - dr + w, 0) for w in range(0, 360, 90)), M())
    return setz(m, p, d)


@modell('S_Stachel1', 'Sandsteinspitze', 'Wüste', None)
def _(a):
    a += pfeiler((0, -.05, 0), (.02, 1, .12), 1.0, .115, 3) + pfeiler((-.14, -.05, .03), (-.42, 1, .1), .56, .080, 4) + pfeiler((.13, -.05, -.03), (.44, 1, -.12), .50, .076, 5, False) + pfeiler((.02, -.05, .15), (.08, 1, .6), .42, .066, 6, False) + pfeiler((0, -.05, -.14), (0, 1, -.6), .36, .06, 7)
    a += erdkranz(.22, 9, 5, SA, 'sandstein', .07, SA2) + brocken((.26, .06, .25), 8, 12, 8, 4, c='#e0b878', c2=SA2, stoff='sandstein')
@modell('S_Stachel2', 'Lanzenstein', 'Wüste', None)
def _(a):
    a += pfeiler((-.07, -.05, 0), (-.14, 1, .14), .96, .092, 13) + pfeiler((.08, -.05, .02), (.2, 1, .1), .80, .086, 14) + pfeiler((0, -.05, -.13), (-.05, 1, -.5), .46, .066, 15, False) + pfeiler((.02, -.05, .14), (.05, 1, .66), .40, .060, 16)
    a += erdkranz(.22, 9, 9, SA, 'sandstein', .07, SA2) + brocken((.26, .06, .25), 9, 12, 8, 4, c='#e0b878', c2=SA2, stoff='sandstein')


@modell('S_Obelisk', 'Sonnenobelisk', 'Wüste', None)
def _(a):
    q = lambda y0, r0, y1, r1, st, c, g=0.0: kantig([(r0 * 1.4142, y0), (r1 * 1.4142, y1)], 4, st, c, g)
    a += klotz((.36, .10, .36), 2, 8, c=SA, c2=SA2, stoff='sandstein', schief=.06, schnitt=(.9, 1.0)).t(0, .06, 0) + klotz((.29, .08, .29), 3, 8, c='#e0b878', c2=SA2, stoff='sandstein', schief=.05, schnitt=(.92, 1.0)).t(0, .22, 0) + q(.29, .20, 1.72, .125, 'sandstein', SA) + q(1.72, .145, 1.78, .145, 'metall', GO, 1.0) + q(1.78, .125, 2.02, .004, 'metall', GO, 1.0)
    for w in range(4): W = np.radians(90 * w); a += (_band2(.20, 1.16) + juwel(.042, .07, 'leucht', '#ffca50', .018).t(0, .62, .012) + juwel(.028, .046, 'leucht', '#ffb030', .014).t(0, -.50, .012)).r(-3.0, 0, 0).t(0, .98, .166).r(0, 90 * w, 0) + kugel(.036, 12, 'metall', GO, 1.0).t(.215, .335, .215).r(0, 90 * w, 0)
    a += kugel(.085, 18, 'lava', '#fff0a0').stoff('leucht').t(0, 2.14, 0) + sum((spitze((np.cos(w) * .10, 2.14 + np.sin(w) * .10, 0), (np.cos(w), np.sin(w), 0), .13, .020, 4, ('#ff9a20', '#fff4b0'), 'weiss', seed=int(w * 9), ringe=2) for w in np.arange(12) * TAU / 12), M()) + erdkranz(.42, 11, 3, SA, 'sandstein', .09, SA2)
def _band2(b, h):
    """Schmale Tafel mit Goldzeichen auf Lapislazuli."""
    P = np.array([(-b / 2, -h / 2, 0), (b / 2, -h / 2, 0), (b * .36, h / 2, 0), (-b * .36, h / 2, 0)]); u = uv('goldschrift', np.array([0, 0, h, h]) * 1.0, np.array([0, 1, 1, 0]) * .098, 0.0); m = M(P, np.tile([0, 0, 1.0], (4, 1)), u, None, np.full(4, .5), np.array([[0, 1, 2], [0, 2, 3]])); r = M()
    for s in (1, -1): r = r + quader(.014, h, .012, 'metall', .003, c=GO, g=1.0).r(0, 0, s * 3.3).t(s * b * .44, 0, .003)
    return m + r


@modell('S_Brocken', 'Sandsteinblock', 'Wüste', None)
def _(a):
    a += quader(.96, .62, .80, 'sandstein', .035, c=SA, lf=True) + brocken((.30, .22, .26), 8, 14, 9, 6, c='#c89a58', c2=SA2, stoff='sandstein', rau=.04).t(-.40, -.16, -.20) + brocken((.20, .18, .22), 9, 12, 9, 6, c='#c89a58', c2=SA2, stoff='sandstein', rau=.04).t(.42, .20, -.26)
    a += _band2(.34, .84).r(0, 0, 90).t(.0, .02, .402) + _band2(.34, .84).r(0, 180, 90).t(0, .02, -.402)


@modell('S_Block', 'Deckenblock', 'Wüste', None)
def _(a):
    a += quader(1.40, .56, 1.08, 'sandstein', .045, c=SA, lf=True) + brocken((.34, .24, .30), 21, 14, 9, 6, c='#c89a58', c2=SA2, stoff='sandstein', rau=.04).t(-.62, -.10, -.34) + brocken((.28, .22, .30), 22, 14, 9, 6, c='#c89a58', c2=SA2, stoff='sandstein', rau=.04).t(.62, .06, .36) + _band2(.36, .74).r(0, 0, 90).t(0, .02, .543) + _band2(.36, .74).r(0, 180, 90).t(0, .02, -.543)
    for i, (x, z, h, w) in enumerate([(-.40, .1, .46, .17), (.30, -.12, .54, .19), (.02, .2, .36, .15), (-.1, -.3, .32, .13), (.5, .25, .26, .1)]): a += spitze((x, -.22, z), (x * .2, -1, z * .2), h, w, 5, ('#a87a40', '#e8c080'), 'sandstein', 'atlas', 40 + i, .1, ringe=4, kern=.2)
    a += quader(.10, .62, 1.14, 'metall', .012, c=GO, g=1.0).t(-.45, 0, 0) + quader(.10, .62, 1.14, 'metall', .012, c=GO, g=1.0).t(.45, 0, 0) + sum((juwel(.07, .11, 'leucht', '#ffb840', .03).t(x, .0, .572) for x in (-.45, .45)), M())


@modell('S_Sonne', 'Sonnenscheibe', 'Wüste', None)
def _(a):
    """Schwebende Scheibe, Vorderseite +z, Radius 1."""
    a += dreh([(0, .05), (.42, .045), (.50, .02), (.50, -.02), (.42, -.045), (0, -.05)], 40, 'metall', '#ffcf50', 1.0).r(90, 0, 0) + dreh([(0, .075), (.34, .06), (.36, .04)], 36, 'lava', '#ffe890').r(90, 0, 0).stoff('leucht') + dreh([(.50, .05), (.56, .07), (.62, .05), (.62, -.05), (.56, -.07), (.50, -.05)], 44, 'metall', '#e89a28', 1.0).r(90, 0, 0)
    n = 16
    for i in range(n): w = i * TAU / n; l = .36 if i % 2 == 0 else .24; a += spitze((np.cos(w) * .60, np.sin(w) * .60, 0), (np.cos(w), np.sin(w), 0), l, .062 if i % 2 == 0 else .045, 4, ('#e88818', '#fff0a0'), 'weiss', 'leucht' if i % 2 else 'atlas', seed=300 + i, bauch=.1, ringe=2); a += kugel(.032, 10, 'metall', '#ffe080', 1.0).t(np.cos(w + TAU / 32) * .56, np.sin(w + TAU / 32) * .56, .075)
    a += sum((juwel(.036, .055, 'leucht', '#5ae0ff' if i % 2 else '#ff7030', .02).t(np.cos(w) * .43, np.sin(w) * .43, .045) for i, w in enumerate(np.arange(8) * TAU / 8 + .39)), M())

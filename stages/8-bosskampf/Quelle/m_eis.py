"""Hrimgar: Eisstacheln, Splitter, fallende Zapfen, Käfigkrallen."""
from hilfe import *
TIEF, HELL = '#1668b0', '#c8f6ff'


def strauch(a, L, seed, r=1.0):
    for i, (x, z, nx, nz, h, w) in enumerate(L[:je(voll=99, pc=99, q=max(3, len(L) - 3))]): a += spitze((x, -.05, z), (nx, 1, nz), h, w * r, 6 if i % 2 else 7, (TIEF, HELL), seed=seed + i, ringe=6)
    g = np.random.default_rng(seed); n = je(voll=16, pc=10, q=3)
    for i in range(n): w = i * TAU / n + g.uniform(-.2, .2); q = g.uniform(.17, .27); a += spitze((np.cos(w) * q, -.02, np.sin(w) * q), (np.cos(w) * .9, 1, np.sin(w) * .9), g.uniform(.09, .20), g.uniform(.02, .038), 5, (TIEF, '#eaffff'), seed=seed * 7 + i, ringe=2)
    a += erdkranz(.20, 7, seed, '#cfe6f4', 'eis', .065, '#8fc0e0', mat='leucht') + brocken((.23, .06, .22), seed + 3, 12, 8, 4, c='#e8f6ff', c2='#a8d0ea', stoff='eis', mat='leucht')


@modell('E_Stachel1', 'Eisspieß', 'Eis', None)
def _(a): strauch(a, [(0, 0, .03, .10, 1.04, .125), (.12, .05, .42, .16, .66, .080), (-.12, .03, -.46, .10, .58, .074), (.02, -.12, .06, -.50, .50, .070), (.05, .13, .14, .62, .42, .060), (-.09, -.10, -.55, -.5, .33, .05), (.13, -.08, .7, -.4, .30, .046)], 11)
@modell('E_Stachel2', 'Eisklinge', 'Eis', None)
def _(a): strauch(a, [(-.03, 0, -.10, .16, .98, .105), (.09, .02, .26, .10, .84, .092), (-.12, -.03, -.62, -.08, .50, .066), (.02, .12, -.04, .56, .54, .062), (.12, -.09, .52, -.42, .42, .058), (-.05, -.12, -.2, -.72, .36, .05)], 27)


@modell('E_Brocken', 'Eisbrocken', 'Eis', None)
def _(a): a += klotz((.5, .42, .46), 3, 16, c='#7cc4ec', c2='#d8f6ff', stoff='eis', schief=.4, schnitt=(.66, .92), mat='leucht') + spitze((.28, .20, .1), (.8, .7, .3), .42, .10, 6, (TIEF, HELL), seed=4) + spitze((-.2, .22, -.12), (-.5, .9, -.4), .34, .08, 5, (TIEF, HELL), seed=5)


@modell('E_Zapfen', 'Stürzender Eiszapfen', 'Eis', None)
def _(a):
    """Spitze zeigt nach unten."""
    g = np.random.default_rng(4); K = spitze((0, .62, 0), (0, -1, 0), 1.75, .30, 9, ('#6ab8e8', '#e6fcff'), seed=9, bauch=.12, ringe=8, schief=.1); a += K
    for i in range(je(voll=11, pc=9, q=5)): w = i * TAU / 11 * (1 if S.art != 'q' else 2.2) + .2; q = g.uniform(.20, .36); a += spitze((np.cos(w) * q, .58, np.sin(w) * q), (np.cos(w) * .16, -1, np.sin(w) * .16), g.uniform(.45, 1.05), g.uniform(.07, .13), 6, ('#58a8e0', HELL), seed=30 + i, bauch=.14)
    a += brocken((.50, .17, .48), 6, 18, 8, 6, c='#d8f0ff', c2='#7cb8e0', stoff='eis', mat='leucht').t(0, .62, 0); [a.__iadd__(spitze((np.cos(w) * .26, .70, np.sin(w) * .26), (np.cos(w) * .5, 1, np.sin(w) * .5), g.uniform(.16, .32), .06, 5, (TIEF, HELL), seed=60 + int(w * 9))) for w in np.arange(je(voll=7, pc=6, q=3)) * TAU / je(voll=7, pc=6, q=3)]


@modell('E_Kralle', 'Frostkralle', 'Eis', None)
def _(a):
    """Gebogene Kralle nach +z, wie bei der Käfigranke."""
    p = np.array([(0, -.05, 0), (0, .30, -.10), (0, .60, -.06), (0, .84, .12), (0, .96, .38), (0, .92, .64), (0, .78, .84)]); g = np.random.default_rng(3); R = [.135, .13, .115, .095, .07, .045, .02]
    for i in range(6): d = p[i + 1] - p[i]; l = np.linalg.norm(d); a += spitze(p[i] - d * .22, d, l * 1.75, R[i], 7, (misch('#1c6cb4', '#7cc8f0', i / 6), misch('#6cc0f0', '#f0feff', i / 6)), seed=70 + i, bauch=.45, ringe=4)
    for i in range(je(voll=12, pc=10, q=5)): t = i * 5.2 / 12; q = np.array([np.interp(t, range(7), p[:, k]) for k in range(3)]); a += spitze(q, (np.cos(i * 2.2) * .8, .5, -.7 + np.sin(i * 2.2) * .3), .20 * (1.2 - t / 6), .034, 5, ('#3c90d0', '#f0feff'), seed=90 + i, ringe=2)
    a += erdkranz(.15, 7, 14, '#cfe6f4', 'eis', .07, '#8fc0e0', mat='leucht')

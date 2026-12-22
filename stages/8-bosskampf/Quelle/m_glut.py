"""Höllenschlund (Minibosse, Endboss): Obsidianstacheln, Schlacke, Meteor."""
from hilfe import *
OB, LA = ('#7a6a78', '#ffeef8'), ('#ff3a08', '#ffd860')


def obsid(a, L, seed):
    for i, (x, z, nx, nz, h, w) in enumerate(L):
        d = norm(np.array([nx, 1.0, nz])); o = np.array([x, -.06, z]); H = spitze(o, d, h, w, 7, OB, 'obsidian', 'atlas', seed + i, .24, ringe=6, kern=.1); a += H; t = [.06, .24, .42, .60, .78]; g = np.random.default_rng(seed + i); w0 = g.uniform(0, TAU)
        for k in range(je(voll=3, pc=2, q=1)): q = w0 + k * 2.1; a += adern(H, [o + d * h * u for u in t[:5 - k]], [np.cos(q), .05, np.sin(q)], .016 - .003 * k, ('#ff7a18', '#ffa838', '#ff5a10')[k], tol=.03) if k < 3 else M()


@modell('G_Stachel1', 'Obsidianspitze', 'Glut', None)
def _(a): obsid(a, [(0, 0, .04, .12, 1.02, .125), (.13, .04, .46, .1, .62, .088), (-.12, .04, -.42, .18, .54, .080), (0, -.13, .05, -.55, .46, .074)], 5); a.__iadd__(brocken((.27, .07, .26), 4, 12, 8, 5, c='#ff7a20', c2='#ffd060', stoff='lava', mat='leucht') + erdkranz(.22, 9, 5, '#a08c94', 'obsidian', .075, '#d8c0c4'))
@modell('G_Stachel2', 'Glutklinge', 'Glut', None)
def _(a): obsid(a, [(-.05, 0, -.14, .1, .96, .105), (.09, .02, .24, .14, .82, .095), (-.02, .13, 0, .6, .44, .068), (.02, -.14, .1, -.64, .40, .064)], 15); a.__iadd__(brocken((.27, .07, .26), 5, 12, 8, 5, c='#ff7a20', c2='#ffd060', stoff='lava', mat='leucht') + erdkranz(.22, 9, 6, '#a08c94', 'obsidian', .075, '#d8c0c4'))


@modell('G_Brocken', 'Schlacke', 'Glut', None)
def _(a): a += klotz((.5, .40, .45), 9, 15, c='#d0b8bc', c2='#80707a', stoff='obsidian', schief=.4, schnitt=(.66, .94)) + brocken((.455, .365, .41), 9, 16, 9, 6, c='#ff6a18', c2='#ffc850', stoff='lava', mat='leucht')


@modell('G_Meteor', 'Glutmeteor', 'Glut', None)
def _(a):
    a += brocken((.50, .50, .50), 3, 22, 6, 8, c='#ff5a10', c2='#ffd860', stoff='lava', mat='leucht', rau=.05); g = np.random.default_rng(4); n = je(voll=26, pc=20, q=12); O = np.stack([(lambda k: (np.cos(k * 2.39996) * np.sqrt(1 - (1 - 2 * (k + .5) / n) ** 2), 1 - 2 * (k + .5) / n, np.sin(k * 2.39996) * np.sqrt(1 - (1 - 2 * (k + .5) / n) ** 2)))(k) for k in range(n)])
    for i, o in enumerate(O): s = g.uniform(.15, .25); a += setz(brocken((s, .085, s * .9), 60 + i, 11, 10, 7, c='#e0c8cc', c2='#8a7a86', stoff='obsidian', schief=.3, schnitt=(.72, .98)), o * .50, o)
    for i in range(je(voll=9, pc=8, q=5)): o = norm(g.normal(0, 1, 3)); a += spitze(o * .48, o, g.uniform(.22, .36), .07, 6, OB, 'obsidian', 'atlas', 90 + i, .1, ringe=3)

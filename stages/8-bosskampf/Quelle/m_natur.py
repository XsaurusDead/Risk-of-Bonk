"""Eichbart: Wurzeln, Dornranken, Eicheln, Giftpilze."""
from hilfe import *
RI, SAFT = ('#7a5636', '#e0b880'), '#b4f04a'


def wurzel(a, h, seed, zwei=False, dornen=7):
    g = np.random.default_rng(seed); W = [(bogenpfad(h, .26, seed, wob=.09, seed=seed), .135, 0)] + ([(bogenpfad(h * .78, .30, seed + 2, wob=.12, seed=seed + 1), .105, 150)] if zwei else [])
    for k, (p, r, d) in enumerate(W):
        R = rot(0, d, 0); p = p @ R.T; H = dorn(p, r, n=14, c=RI, seed=seed + k, rille=.20); a += H; A = spline(p, 6); L = len(A)
        for i in range(je(voll=dornen, pc=dornen, q=max(3, dornen - 3))):
            t = .16 + .66 * i / dornen; q = A[int(t * (L - 1))]; v = norm(A[min(L - 1, int(t * (L - 1)) + 2)] - q); s = norm(np.cross(v, g.normal(0, 1, 3))); rr = r * (1 - t) ** .72; e = norm(s + v * .55); a += dorn([q + s * rr * .6, q + s * rr * 1.2 + e * .05, q + s * rr + e * .13 * (1.25 - t)], .026, .002, 6, c=('#7a5232', '#f0d8a0'), seg=2, seed=seed + i, rille=0)
        s = norm(np.cross(p[3] - p[2], [.3, .1, 1])); a += adern(H, p[0:6], s, .015, SAFT)
        if je(voll=1, pc=1, q=0): a += adern(H, p[1:5], -s + [0, 0, .5], .011, SAFT) + adern(H, p[0:4], [0, 0, 1], .010, SAFT)
    n = je(voll=16, pc=11, q=6); t = g.uniform(.12, .62, n); P0 = np.stack([np.interp(t * 6, range(7), W[0][0][:, i]) for i in range(3)], 1); S_ = norm(np.c_[g.normal(0, 1, n), g.uniform(-.1, .5, n), g.normal(0, 1, n)]); a += blaetter(P0 + S_ * .10, norm(S_ + [0, .35, 0]), S_, g.uniform(.10, .19, n), g.uniform(.05, .08, n), rampe(['#3f8a2c', '#7cc046', '#c2dc5a'], g.uniform(0, 1, n)))
    a += erdkranz(.17, 8, seed, '#6a4c34', c2='#4a3524', gr=.075) + brocken((.17, .07, .16), seed + 9, 12, 8, 4, c='#5c4430', c2='#3e2d1e', stoff='stein', moos=['#3a6a24', '#6ea03a', '#a8c850'], mh=.55)


@modell('N_Wurzel1', 'Dornenwurzel', 'Wald', None)
def _(a): wurzel(a, 1.0, 3)
@modell('N_Wurzel2', 'Zwillingswurzel', 'Wald', None)
def _(a): wurzel(a, 1.0, 8, True, 6)


@modell('N_Brocken', 'Erdscholle', 'Wald', None)
def _(a):
    a += brocken((.5, .36, .44), 5, 18, 9, 7, c='#6a4e34', c2='#45331f', rau=.05, moos=['#3c7a26', '#74ac3c', '#b4d85a'], mh=.38, moosdick=.10); n = je(voll=26, pc=16, q=6); P = np.c_[zuf(-.3, .3, n), np.full(n, .30), zuf(-.25, .25, n)]; a += halme(P, norm(np.c_[zuf(-.4, .4, n), np.ones(n), zuf(-.4, .4, n)]), np.full(n, .22), np.full(n, .035), ['#4c8a2c', '#8cc84a', '#d0e878'], seed=3)
    for i, (x, z) in enumerate([(-.3, .3), (.36, -.12), (.05, -.36)]): a += dorn([(x * .8, -.1, z * .8), (x * 1.3, -.22, z * 1.3), (x * 1.6, -.44, z * 1.55)], .04, .004, 7, c=('#6a4a2c', '#c09a66'), seg=2, seed=i, rille=.1)


@modell('N_Eichel', 'Rieseneichel', 'Wald', None)
def _(a):
    a += dreh(spline([(0, -.62), (.05, -.60), (.10, -.52), (.26, -.38), (.36, -.12), (.37, .12), (.33, .26)], 5), 30, 'eiche', '#ffd890', hart=180).verlauf('#c88440', '#ffe4a4')
    g = np.random.default_rng(2); a += dreh(spline([(.30, .20), (.41, .20), (.44, .30), (.38, .44), (.22, .54), (0, .57)], 5), 30, 'rinde', '#d0a070', hart=180)
    n = je(voll=130, pc=80, q=26); k = np.arange(n); y = 1 - k / n * .96; ph = k * 2.39996; r = np.sqrt(np.maximum(0, 1 - (y * .98) ** 2)); O = np.stack([np.cos(ph) * r, y * .72, np.sin(ph) * r], 1); P = np.stack([O[:, 0] * .43, .22 + O[:, 1] * .47, O[:, 2] * .43], 1); O = norm(O)
    for i in range(n): T = norm(np.cross(np.cross(O[i], [0, -1, .001]), O[i])); a += dorn([P[i] - O[i] * .02, P[i] + O[i] * .015 + T * .03, P[i] + O[i] * .02 + T * .075], .034, .004, 5, c=('#a87848', '#ffd8a0'), seg=1, seed=i, rille=0)
    a += dorn([(0, .54, 0), (.01, .64, .01), (.05, .74, .02), (.10, .80, .02)], .06, .035, 9, c=('#5a3c22', '#8a6038'), seed=4) + ader([(.36, .02, .06), (.30, -.24, .14), (.12, -.50, .10), (0, -.63, 0)], .022, SAFT) + ader([(-.34, .06, -.14), (-.30, -.22, -.10), (-.10, -.52, -.06), (0, -.63, 0)], .020, SAFT) + ader([(.02, .10, -.37), (.06, -.2, -.33), (0, -.55, -.08)], .018, SAFT)


@modell('N_Ranke', 'Käfigranke', 'Wald', None)
def _(a):
    """Bogen, der sich nach +z über die Mitte neigt; acht davon bilden den Käfig."""
    g = np.random.default_rng(6); p = np.array([(0, -.06, 0), (.05, .28, -.07), (-.03, .58, -.03), (.03, .84, .14), (0, .98, .40), (-.03, .96, .66), (.02, .82, .84)]); a += dorn(p, .10, .006, 13, c=RI, seed=6, rille=.22); w = np.linspace(0, 5 * np.pi, 26); A = np.stack([np.interp(np.linspace(0, 5.4, 26), range(7), p[:, i]) for i in range(3)], 1); a += dorn(A + np.stack([np.cos(w), 0 * w, np.sin(w)], 1) * np.linspace(.11, .035, 26)[:, None], .034, .004, 7, c=('#5f8a2e', '#a8d850'), seg=1, seed=7, rille=0)
    for i in range(je(voll=13, pc=12, q=7)): q = A[2 + int(i * 21 / je(voll=13, pc=12, q=7))]; s = norm(np.array([np.cos(i * 2.4), .25, np.sin(i * 2.4)])); rr = .085 * (1 - i / 15); a += dorn([q + s * rr * .5, q + s * (rr + .05), q + s * (rr + .13) + [0, .03, 0]], .024, .002, 6, c=('#7a3a2a', '#ffb090'), seg=1, seed=i, rille=0)
    n = je(voll=24, pc=16, q=8); i = g.integers(3, 24, n); S_ = norm(g.normal(0, 1, (n, 3))); a += blaetter(A[i] + S_ * .06, norm(S_ + [0, .2, 0]), S_, g.uniform(.10, .20, n), g.uniform(.05, .09, n), rampe(['#2f7a2c', '#66b03c', '#b8dc58'], g.uniform(0, 1, n))); H = dorn(p, .10, .006, 13, c=RI, seed=6, rille=.22); a += adern(H, p[0:6], [0, .1, -1], .012, SAFT) + adern(H, p[0:5], [1, 0, .2], .010, SAFT) + erdkranz(.13, 6, 11, '#6a4c34', c2='#4a3524', gr=.07)


@modell('N_Pilz', 'Sporenpilze', 'Wald', None)
def _(a):
    g = np.random.default_rng(5)
    for i, (x, z, h, r, dr) in enumerate([(0, 0, .62, .34, 0), (.36, .16, .40, .22, 18), (-.30, .22, .34, .20, -16), (.10, -.36, .30, .18, 14), (-.28, -.22, .20, .12, -20), (.42, -.18, .17, .10, 24)][:je(voll=6, pc=6, q=4)]):
        s = dreh(spline([(r * .34, -.03), (r * .24, h * .3), (r * .18, h * .7), (r * .22, h)], 4), 16, 'pilz', '#e8dcc0', hart=180).verlauf('#a8a070', '#fff4da') + dreh(spline([(r * .16, h * .97), (r * .80, h * .90), (r * 1.02, h * .93), (r * .96, h * 1.12), (r * .60, h * 1.12 + r * .52), (0, h * 1.12 + r * .70)], 5), 26, 'pilz', '#ffffff', hart=180).verlauf('#a04ae0', '#ff9af0')
        for j in range(je(voll=11, pc=8, q=4)): w = j * 2.4 + i; q = .25 + .62 * ((j * .618) % 1); y = np.interp(q, [0, .6, .96, 1.02], [h * 1.12 + r * .70, h * 1.12 + r * .52, h * 1.12, h * .93]); s = s + kugel(r * .10 * (1.2 - q * .5), 8, 'weiss', '#d8ff70', sy=.6).stoff('leucht').t(np.cos(w) * q * r, y, np.sin(w) * q * r)
        s = s + sum((ader([(np.cos(w) * r * .30, h * .955, np.sin(w) * r * .30), (np.cos(w) * r * .9, h * .905, np.sin(w) * r * .9)], .006, '#9aff50', 4) for w in np.arange(je(voll=18, pc=12, q=0)) * TAU / je(voll=18, pc=12, q=1)), M()); a += s.r(dr * .5, 0, dr).t(x, 0, z)
    a += brocken((.52, .09, .48), 7, 16, 8, 5, c='#5c4430', c2='#3e2d1e', moos=['#3a6a24', '#6ea03a', '#a8c850'], mh=.3)

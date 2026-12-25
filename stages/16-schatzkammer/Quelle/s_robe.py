"""Robe des Spielers, zu sehen, wenn er an sich herunterschaut: Leib mit Schultercape, Rock mit schwingenden Falten, Stiefel, die mitlaufen."""
from stabteile import *
from s_beute import beute, juwel
from s_holz import ri
from s_haende import TUCH, ZIER, FUTTER
import bau
from bau import kreis2d
SEK = 8   # Stoffknochen rundum, in zwei Höhen
ROCK = [(0, 1.56, 1.32), (-.6, 1.70, 1.46), (-1.6, 1.88, 1.72), (-3.2, 2.12, 2.06), (-5.4, 2.46, 2.44), (-8.0, 2.86, 2.86)]
LEIB = [(-.1, 1.56, 1.32), (.5, 1.56, 1.22), (1.2, 1.64, 1.08), (1.75, 1.50, .96), (2.1, 1.06, .74), (2.3, .72, .62), (2.55, .66, .58)]
CAPE = [(1.30, 2.16, 1.24), (1.55, 2.08, 1.18), (1.85, 1.78, 1.08), (2.12, 1.24, .88), (2.30, .84, .70), (2.42, .70, .62)]


def schale(tab, falten):
    pr = spline(tab, 10); o = np.argsort(pr[:, 0]); Y, RX_, RZ_ = pr[o].T
    def f(u, y, d=0.0):   # u in Umläufen, 0 = vorn (+z)
        w = np.asarray(u, float) * TAU; y = np.asarray(y, float); k = falten(w, y); rx, rz = np.interp(y, Y, RX_), np.interp(y, Y, RZ_); return np.stack([np.sin(w) * (rx * k + d), 0 * w + y, np.cos(w) * (rz * k + d)], -1)
    return f
def rockfalten(w, y): t = np.clip(-y / 8, 0, 1); return 1 + t ** .8 * (.075 * np.sin(13 * w + .5 * np.sin(y * .6)) + .035 * np.sin(29 * w + y * .5)) - .05 * t * np.exp(-(np.minimum(w % TAU, TAU - w % TAU) / .16) ** 2)
def capefalten(w, y): t = np.clip((2.3 - y) / 1.1, 0, 1); return 1 + t * (.045 * np.sin(11 * w) + .02 * np.sin(23 * w + 1))


def kette(P, d):   # Punkte in gleichem Abstand d, damit die Glieder auch auf der Quest ineinandergreifen
    P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s = np.linspace(0, L[-1], max(2, round(L[-1] / d) + 1)); return np.stack([np.interp(s, L, P[:, i]) for i in range(3)], 1)
@beute('Robe', 'Magierrobe', '#4a5ad0', 'Robe des Spielers in den Farben der Verkleidung: Schultercape mit Brosche, Leib, faltiger Rock mit Goldborten und Stiefel, die beim Gehen mitlaufen.')
def _(a):
    rock, leib, cape = schale(ROCK, rockfalten), schale(LEIB, lambda w, y: 1 + .012 * np.sin(17 * w)), schale(CAPE, capefalten); nu = je(voll=300, pc=112, q=78)
    for i in range(SEK):
        w = i * TAU / SEK; A, B = np.array([np.sin(w) * 1.6, -.3, np.cos(w) * 1.4]), np.array([np.sin(w) * 2.05, -3.4, np.cos(w) * 1.95]); ax = (np.cos(w), 0, -np.sin(w)); a.kn(f'RockA{i}', A, ruhe=dict(r=[(ax, 1.3, 2, i / SEK), ((0, 0, 1), .8, 3, i / SEK * 2)])); a.kn(f'RockB{i}', B, f'RockA{i}', ruhe=dict(r=[(ax, 2.6, 2, i / SEK - .18), ((0, 1, 0), 1.5, 3, i / SEK)]))
    kn = ['Stab'] + [f'RockA{i}' for i in range(SEK)] + [f'RockB{i}' for i in range(SEK)]
    def gew(P):
        w = (np.arctan2(P[:, 0], P[:, 2]) / TAU % 1) * SEK; i0 = np.floor(w).astype(int) % SEK; f = w - np.floor(w); f = f * f * (3 - 2 * f); s = lambda q: q * q * (3 - 2 * q); ha = s(np.clip((-P[:, 1] - .05) / 2.2, 0, 1)); hb = s(np.clip((-P[:, 1] - 2.4) / 2.6, 0, 1)); W = np.zeros((len(P), len(kn))); r = np.arange(len(P)); W[:, 0] = 1 - ha
        for ix, g in ((i0, 1 - f), ((i0 + 1) % SEK, f)): W[r, 1 + ix] += ha * (1 - hb) * g; W[r, 1 + SEK + ix] += hb * g
        return W
    W = (kn, gew); T = lambda m: a.teil(m, W); sp = .030   # halber Schlitz vorn in Umläufen
    T(flaeche(lambda u, v: rock(sp + (1 - 2 * sp) * u, -8 * (1 - v) + .05 * v), nu / S.q, je(voll=90, pc=30, q=15) / S.q, 'samt', TUCH, dick=.05 * (S.art == 'voll'), beid=False, skal=.16)); T(flaeche(lambda u, v: rock(-.10 + .20 * u, -7.85 * (1 - v), -.16), je(voll=40, pc=16, q=6) / S.q, je(voll=40, pc=18, q=7) / S.q, 'samt', FUTTER, dick=.03 * (S.art == 'voll'), beid=False, skal=.16))
    a += flaeche(lambda u, v: leib(u, -.1 + 2.62 * v), nu * .6 / S.q, je(voll=40, pc=26, q=12) / S.q, 'samt', TUCH, dick=.03 * (S.art == 'voll'), beid=False, skal=.16); a += flaeche(lambda u, v: cape(u, 1.30 + 1.12 * v, .05), nu / S.q, je(voll=44, pc=18, q=9) / S.q, 'samt', TUCH, dick=.05 * (S.art == 'voll'), beid=False, skal=.16)
    # Borten: Saum, Schlitzkanten, Cape-Rand, Brustleisten
    n = je(voll=260, pc=112, q=78); U = np.linspace(sp, 1 - sp, n); st = lambda u, y0, y1, f, d, c, nn, ge=None: flaeche(lambda p, q: f(u[0] + (u[1] - u[0]) * p, y0 + (y1 - y0) * q, d), nn / S.q, je(voll=6, pc=4, q=2) / S.q, 'samt', c, dick=.03 * (S.art == 'voll'), beid=False, skal=.16)
    T(st((sp, 1 - sp), -7.92, -7.30, rock, .045, ZIER, n)); [T(me(rohr(rock(U, y, .075), r_, je(voll=8, pc=6, q=4) / S.q, 'metall', GO), GO)) for y, r_ in ((-7.95, .055), (-7.28, .045), (-7.05, .025))]
    Y = np.linspace(-7.9, 0, je(voll=80, pc=34, q=17))
    for s in (1, -1):
        T(flaeche(lambda p, q: rock(s * (sp + .024 * p), -7.9 + 7.9 * q, .05), je(voll=5, pc=4, q=2) / S.q, len(Y) / S.q, 'samt', ZIER, dick=.03 * (S.art == 'voll'), beid=False, skal=.16)); [T(me(rohr(rock(np.full(len(Y), s * (sp + o)), Y, .08), .036, je(voll=8, pc=6, q=4) / S.q, 'metall', GO), GO)) for o in (0, .024)]
        yb = np.linspace(0, 2.0, 14); a += flaeche(lambda p, q: leib(s * (.012 + .035 * p), 2.1 * q, .03), 4 / S.q, 16 / S.q, 'samt', ZIER, dick=.02 * (S.art == 'voll'), beid=False, skal=.16) + me(rohr(leib(np.full(14, s * .047), yb, .05), .028, 6, 'metall', GO), GO)
        for j in range(11): y = -6.7 + .6 * j; p = rock(np.array([s * (sp + .012)]), np.array([y]), .095)[0]; nr = norm(p * [1, 0, 1]); R = np.stack([np.cross([0, 1, 0], nr), [0, 1, 0], nr], 1); T(rune(['raute', 'keil', 'gamma', 'sanduhr'][j % 4], .30, .030, '#ffd880').mat(R).t(*p))
    a += st((0, 1), 1.30, 1.54, cape, .10, ZIER, n) + sum(me(rohr(cape(np.linspace(0, 1, n + 1)[:-1], np.full(n, y), .13), r_, je(voll=8, pc=6, q=4) / S.q, 'metall', GO, geschlossen=True), GO) for y, r_ in ((1.30, .045), (1.56, .032)))
    for i in range(30): p = cape(np.array([(i + .5) / 30]), np.array([1.42]), .15)[0]; a += me(kugel(.045, je(voll=9, pc=9, q=5 / S.q), 'metall', GO).t(*p), GO)
    # Kragen, Brosche mit Kette
    a += sum(me(rohr(cape(np.linspace(0, 1, 60)[:-1], np.full(59, 2.42), d), .055, 7, 'metall', GO, geschlossen=True), GO) for d in (.04,)) + gl(dreh(spline([(.70, 2.40), (.80, 2.62), (.92, 2.72), (.86, 2.74), (.72, 2.62), (.64, 2.42)], 4), je(voll=40, pc=40, q=30 / S.q), 'samt', ZIER, skal=.2).s_(1, 1, .9), .1)
    a += platte(kreis2d(.78, 24), .02, .0, 'samt', FUTTER, unten=False).r(-90, 0, 0).t(0, 2.40, 0)
    b0 = cape(np.array([0.]), np.array([2.02]), .10)[0]; a += setz(me(dreh(spline([(0, 0), (.30, 0), (.34, .05), (.28, .09), (.0, .10)], 4), 36, 'metall', GO), GO) + me(sum(platte([(-.05, .26), (.05, .26), (0, .50 if i % 2 else .42)], .05, .015, 'metall', GO).r(-90, 0, 0).r(0, i * 45, 0) for i in range(8)), GO).t(0, .02, 0), b0, (0, .35, 1)) + setz(brillant(.22, 10, ('#0a38c0', '#a8d8ff'), 3, tief=.10).t(0, .10, 0), b0, (0, .35, 1))
    for s in (1, -1): P = kurve([b0 + [s * .30, 0, .05], cape(np.array([s * .055]), np.array([1.66]), .16)[0], cape(np.array([s * .115]), np.array([1.98]), .12)[0]], 8); P = P if S.art != 'q' else kette(P, .105); a += sum(me(torus(.062, je(voll=.016, pc=.016, q=.019), int(je(voll=12, pc=9, q=8) / S.q), je(voll=5, pc=5, q=3 / S.q), stoff='metall', c=GO).r(90 if i % 2 else 0, i * 30, 0).t(*p), GO) for i, p in enumerate(P)); a += setz(brillant(.11, 8, ('#d04028', '#ffb0a0'), 2, tief=.1), P[-1], (s * .7, .3, 1))
    # Stiefel
    for s in (1, -1):
        k = a.kn('Stiefel' + 'lr'[s > 0], (s * .62, -6.6, .1)); so = np.array([(-.30, -.75), (-.34, -.1), (-.42, .55), (-.36, 1.15), (-.10, 1.52), (.14, 1.50), (.36, 1.10), (.40, .5), (.32, -.1), (.28, -.75), (0, -.92)]) * [1, 1]; m = gl(platte(so * 1.05, .16, .04, 'leder', '#2a1a10', skal=.2).r(90, 0, 0).t(0, -8.33, .1), .2)
        def schuh(u, v): z = -.72 + 2.2 * v; hw = np.interp(z, [-.72, -.3, .4, 1.0, 1.48], [.26, .33, .39, .34, .05]); ho = np.interp(z, [-.72, -.4, .1, .6, 1.1, 1.48], [.95, .98, .86, .60, .42, .12]); w_ = np.pi * u; return np.stack([np.cos(w_) * hw, -8.28 + np.sin(w_) ** .8 * ho, z + .1 + 0 * u], -1)
        m = m + gl(flaeche(schuh, je(voll=22, pc=16, q=7) / S.q, je(voll=34, pc=24, q=9) / S.q, 'leder', '#6a4226', dick=.03, beid=True, skal=.2), .25) + gl(dreh(spline([(.33, -7.5), (.36, -7.0), (.40, -6.2), (.46, -5.6), (.50, -5.55)], 4), je(voll=36, pc=26, q=12) / S.q, 'leder', '#6a4226', skal=.2), .2).t(0, 0, -.18) + me(torus(.40, .035, 30, 7, stoff='metall', c=GO).t(0, -6.9, -.18), GO) + me(torus(.13, .030, 18, 7, stoff='metall', c=GO).r(80, 0, 0).t(0, -7.58, .62), GO) + gl(rohr(kurve([(-.40, -7.86, .30), (0, -7.55, .56), (.40, -7.86, .30)]), .055, 7, 'leder', '#3a2214'), .2); a.teil(m.t(s * .62, 0, 0), k)


@beute('Oberarm', 'Puffärmel', '#4a5ad0', 'Oberärmel der Robe: gerüschte Schulter, Borte mit Knöpfen und ein weiter Glockensaum über dem Ärmel des Handschuhs. Verbindet Schulter und Hand und streckt sich mit dem Arm.')
def _(a):
    pr = spline([(.05, .46), (.34, .44), (.66, .26), (.82, -.06), (.78, -.42), (.56, -.72), (.50, -.80), (.50, -1.02), (.47, -1.10), (.46, -1.50), (.50, -1.95), (.64, -2.35), (.82, -2.66)], 14); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]; L_ /= L_[-1]; st = lambda q: np.clip(q, 0, 1) ** 2 * (3 - 2 * np.clip(q, 0, 1))
    def f(u, v, d=0.0):
        w = u * TAU; r, y = np.interp(1 - v, L_, pr[:, 0]), np.interp(1 - v, L_, pr[:, 1]); puff = st((.42 - y) / .3) * st((y + .76) / .35); gl_ = st((-y - 1.15) / 1.3); band_ = st((.80 + y) / .06) + st((-1.02 - y) / .06)
        fa = 1 + puff * (.075 * np.abs(np.sin(9 * w + .4 * np.sin(5 * w))) - .03 + .02 * np.sin(y * 9 + 3 * np.sin(w * 2))) + np.clip(band_, 0, 1) * gl_ * (.085 * np.sin(8 * w + .8 * np.sin(y * 2)) + .03 * np.sin(17 * w)) + .02 * np.sin(y * 13 + 2 * np.sin(w * 2)) * (1 - puff) * np.clip(-y - 1.0, 0, 1); return np.stack([np.sin(w) * (r * fa + d), y, np.cos(w) * (r * fa + d)], -1)
    vy = lambda y: 1 - np.interp(-y, -pr[14:, 1], L_[14:]); nu = je(voll=128, pc=76, q=54); n = je(voll=128, pc=76, q=54); t = np.linspace(0, 1, n + 1)[:-1]
    a += flaeche(f, nu / S.q, je(voll=90, pc=46, q=26) / S.q, 'samt', TUCH, dick=0, beid=False, skal=.16) + flaeche(lambda u, v: f(1 - u, .55 * v, -.03), nu * .6 / S.q, je(voll=30, pc=14, q=5) / S.q, 'samt', FUTTER, dick=0, beid=False, skal=.16)
    a += flaeche(lambda u, v: f(u, vy(-1.0) + (vy(-.82) - vy(-1.0)) * v, .025), nu * .7 / S.q, 4 / S.q, 'samt', ZIER, dick=0, beid=False, skal=.16) + flaeche(lambda u, v: f(u, .10 * v, .014), nu / S.q, 4 / S.q, 'samt', ZIER, dick=0, beid=False, skal=.16)
    for v, r in ((vy(-.80), .032), (vy(-1.02), .032), (.0, .030), (.10, .022)): a += me(rohr(f(t, np.full(n, v), .03 if v > .2 else .012), r, je(voll=7, pc=6, q=4) / S.q, 'metall', GO, geschlossen=True), GO)
    for i in range(14): a += me(kugel(.034, je(voll=9, pc=9, q=5 / S.q), 'metall', GO).t(*f(np.array([i / 14]), np.array([vy(-.91)]), .035)[0]), GO)

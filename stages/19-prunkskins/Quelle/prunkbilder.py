"""Bilder der Prunk-Effekte: Teile.webp (Teilchen und Spuren, je 128 × 128: Rot = Schattierung, Grün = Deckung) und
Kreise.webp (Bodenkreise als Streifen, 256 Winkel × 128 Radius: drei Lagen, die sich im Spiel gegeneinander drehen).
Aufruf: python3 prunkbilder.py <Zielordner>"""
import sys, numpy as np
from PIL import Image
TAU = np.pi * 2; N, SS = 128, 4
yy, xx = np.mgrid[0:N * SS, 0:N * SS]; X = (xx + .5) / (N * SS) * 2 - 1; Y = 1 - (yy + .5) / (N * SS) * 2; RR = np.hypot(X, Y); AA = np.arctan2(X, Y)
an = lambda d, w=.012: np.clip(.5 - d / w, 0, 1)                      # Abstand -> Deckung
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
rot = lambda x, y, a: (x * np.cos(a) + y * np.sin(a), -x * np.sin(a) + y * np.cos(a))
strecke = lambda x, y, a, b, r=0: (lambda px, py, dx, dy: np.hypot(px - dx * np.clip((px * dx + py * dy) / (dx * dx + dy * dy), 0, 1), py - dy * np.clip((px * dx + py * dy) / (dx * dx + dy * dy), 0, 1)) - r)(x - a[0], y - a[1], b[0] - a[0], b[1] - a[1])
def vieleck(x, y, P):
    P = np.asarray(P, float); d = np.full(x.shape, 9.0); s = np.ones(x.shape)
    for i in range(len(P)):
        a, b = P[i], P[i - 1]; e = b - a; wx, wy = x - a[0], y - a[1]; t = np.clip((wx * e[0] + wy * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(wx - e[0] * t, wy - e[1] * t)); c1, c2, c3 = y >= a[1], y < b[1], e[0] * wy > e[1] * wx; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * d
def stern(x, y, R=1., r=.42, n=5): a = np.arange(2 * n) * np.pi / n; q = np.where(np.arange(2 * n) % 2, r, R); return vieleck(x, y, np.c_[np.sin(a) * q, np.cos(a) * q])
def linse(x, y, l=1., b=.42): R = (l * l + b * b) / (2 * b); return np.maximum(np.hypot(x - (R - b), y), np.hypot(x + (R - b), y)) - R   # spitzes Blatt entlang y
def tropfen(x, y, r=.5, h=1.): t = np.clip((y + h * .5) / (h * 1.4), 0, 1); return np.minimum(np.hypot(x, y + h * .35) - r, np.abs(x) - r * 1.02 * (1 - t) ** .8 * (t > .1) + (y > h * .9) * 9 + (y < -h * .35) * 9)
def herz(x, y): x = np.abs(x); y = y + .55; return np.where(y + x > 1, np.hypot(x - .25, y - .75) - .3536, np.sqrt(np.minimum(x ** 2 + (y - 1) ** 2, (x - .5 * np.maximum(x + y, 0)) ** 2 + (y - .5 * np.maximum(x + y, 0)) ** 2)) * np.sign(x - y))
def flocke(x, y, n=6, d=.045):
    a = np.arctan2(x, y); w = TAU / n; b = np.abs((a + w / 2) % w - w / 2); r = np.hypot(x, y); u, v = r * np.sin(b), r * np.cos(b); e = np.abs(u) + (v > .95) * 9 * (v - .95) - d
    for q, l in ((.42, .26), (.66, .20)): e = np.minimum(e, strecke(u, v, (0, q), (l * .8, q + l * .75), d * .8))
    return np.minimum(e, np.abs(r - .20) - d * .8)
def mond(x, y): return np.maximum(np.hypot(x, y) - .85, .70 - np.hypot(x - .38, y - .12))
def zahnrad(x, y, n=10): r = np.hypot(x, y); a = np.arctan2(x, y); return np.maximum(r - (.68 + .20 * sm(-.25, .25, np.cos(a * n))), .26 - r)
def klee(x, y, n=4): d = np.full(x.shape, 9.); [d := np.minimum(d, herz(*[q * 1.45 for q in (lambda u, v: (u, v - .42))(*rot(x, y, TAU / n * i + (np.pi / 4 if n == 4 else 0)))]) / 1.45) for i in range(n)]; return d
GLYPHEN = ([((0, -.8), (0, .8)), ((0, .8), (.5, .35)), ((0, .2), (.5, -.25))], [((-.4, -.8), (-.4, .8)), ((.4, -.8), (.4, .8)), ((-.4, .3), (.4, -.3))], [((0, -.8), (0, .8)), ((0, .8), (-.5, .3)), ((0, .8), (.5, .3))], [((-.45, .8), (.45, -.8)), ((.45, .8), (-.45, -.8))], [((-.3, -.8), (-.3, .8)), ((-.3, .8), (.4, .4)), ((.4, .4), (-.3, 0)), ((-.3, 0), (.4, -.8))], [((0, -.8), (0, .8)), ((-.5, .5), (0, .1)), ((.5, .5), (0, .1))], [((.35, .8), (-.35, .15)), ((-.35, .15), (.35, -.15)), ((.35, -.15), (-.35, -.8))], [((0, -.8), (0, .1)), ((0, .1), (-.4, .45)), ((0, .1), (.4, .45)), ((-.4, .45), (0, .8)), ((.4, .45), (0, .8))])
def glyphe(x, y, i, d=.09): return np.min([strecke(x, y, a, b, d) for a, b in GLYPHEN[i % len(GLYPHEN)]], 0)
def rausch(seed=1, n=8, okt=4):
    r = np.random.default_rng(seed); S = np.zeros_like(X)
    for o in range(okt): m = n * 2 ** o; g = r.random((m, m)); im = Image.fromarray((np.pad(g, ((0, 1), (0, 1)), 'wrap') * 255).astype(np.uint8)).resize((N * SS, N * SS), Image.BICUBIC); S += np.asarray(im, float) / 255 / 2 ** o
    return (S - S.min()) / np.ptp(S)

T = {}
def teil(name, d=None, hell=None, a=None, glanz=.0):
    """d = Abstand der Form, hell = Schattierung, a = Deckung (statt d); dazu weicher Schein außen."""
    if a is None: a = np.maximum(an(d), .32 * np.exp(-np.maximum(d, 0) * 9) * (RR < 1)); a = a * sm(1.0, .86, RR)
    T[name] = (np.clip(hell if hell is not None else .5 + 0 * X, 0, 1), np.clip(a, 0, 1))
fl = lambda x, y: tropfen(x + .10 * np.sin(y * 3.2) * np.clip(y + .4, 0, 1), y + .10, .40, .95); d = np.minimum(np.minimum(fl(X, Y), fl(X * 1.5 + .55, Y * 1.45 + .42)), fl(X * 1.5 - .55, Y * 1.35 + .30)); teil('flamme', d, sm(.05, -.38, d) * .75 + .25 * sm(.4, -.7, Y))
d = linse(X * 2.6, Y, .88, .5) / 1.6; teil('funke', d, sm(0, -.15, d), np.exp(-RR * 3.2) * .55 * sm(1, .7, RR) + an(d))
teil('funkgold', a=np.clip(np.exp(-np.abs(X) * 26) * np.exp(-np.abs(Y) * 3.0) + np.exp(-np.abs(Y) * 26) * np.exp(-np.abs(X) * 3.0) + np.exp(-RR * 9), 0, 1) * sm(1, .75, RR), hell=np.exp(-RR * 3) * 1.2 + .3)
d = stern(X, Y, .82, .36); teil('stern', d, .45 + .55 * sm(.0, -.22, d) * (.6 + .4 * (np.cos(AA * 5) > 0)))
d = linse(X, Y, .85, .40); ader = np.minimum(np.abs(X), np.min([strecke(np.abs(X), Y, (0, q), (.34, q + .26)) for q in (-.55, -.25, .05, .35)], 0)); teil('blatt', np.minimum(d, strecke(X, Y, (0, -.95), (0, -.7), .02)), .45 + .35 * (X > 0) + .5 * sm(.030, .008, ader))
P = [(0, .9), (.14, .55), (.42, .66), (.36, .36), (.82, .40), (.62, .12), (.78, -.08), (.40, -.22), (.42, -.46), (.06, -.36), (.03, -.92)]; P = P + [(-x, y) for x, y in P[::-1][:-1]]; d = vieleck(X, Y, P); ader = np.min([strecke(np.abs(X), Y, (0, -.4), q) for q in ((0, .8), (.55, .30), (.42, -.12), (.26, .5))], 0); teil('ahorn', d, .40 + .28 * (X > 0) + .5 * sm(.030, .008, ader))
d = np.maximum(np.hypot(X * 1.35, Y + .05) - .72 - .10 * Y, .10 - np.hypot(X * .8, Y - .88)); teil('bluete', d, .35 + .55 * sm(-.8, .8, Y) + .15 * sm(.05, .0, np.abs(np.sin(AA * 6)) * RR))
d = np.hypot(X * 1.12 + .08 * np.sin(Y * 4), Y * 1.02) - .74 - .06 * np.sin(AA * 3); teil('rosenblatt', d, .30 + .55 * sm(.5, -.6, X + Y * .3) + .25 * sm(.10, .0, np.abs(d + .10)))
u, v = rot(X, Y, .18); d = np.maximum(linse(u, v, .90, .30), -.02 + .05 * (np.sin(v * 34 + np.abs(u) * 30) > .93)); teil('feder', np.minimum(d, strecke(u, v, (0, -.98), (0, .8), .012)), .45 + .25 * np.sin(v * 46 + np.abs(u) * 40) + .5 * sm(.03, .008, np.abs(u)) + .1 * v)
d = vieleck(X, Y, [(0, .92), (.34, .25), (.22, -.70), (-.10, -.92), (-.34, -.2), (-.22, .45)]); teil('splitter', d, .35 + .40 * (X * .9 + Y * .1 > .02) + .30 * (Y > .25 + X * .4))
d = zahnrad(X, Y); teil('zahnrad', d, .50 + .30 * (X + Y > 0) + .35 * sm(.05, .0, np.abs(RR - .50)))
teil('blase', a=np.clip(sm(.10, .0, np.abs(RR - .74)) + .22 * (RR < .76) + an(np.hypot(X + .32, Y - .36) - .15) + .5 * an(np.hypot(X - .34, Y + .38) - .08), 0, 1), hell=.35 + .65 * an(np.hypot(X + .32, Y - .36) - .17, .06) + .5 * sm(-.6, 1, Y) * sm(.12, 0, np.abs(RR - .74)))
Q = [(-.20, .95), (.22, .38), (-.16, .22), (.24, -.32), (-.08, -.42), (.10, -.95)]; d = np.min([strecke(X, Y, a, b, .035 * (1.6 - .25 * i)) for i, (a, b) in enumerate(zip(Q, Q[1:]))], 0); d = np.minimum(d, np.minimum(strecke(X, Y, (.22, .38), (.62, .10), .018), strecke(X, Y, (.24, -.32), (-.42, -.60), .016))); teil('blitz', d, sm(.03, -.03, d), np.maximum(an(d), .6 * np.exp(-np.maximum(d, 0) * 8)) * sm(1, .9, RR))
for i in range(4): d = glyphe(X * 1.25, Y * 1.1, i, .085); teil(f'rune{i or ""}', d, .4 + .6 * sm(0, -.08, d), np.maximum(an(d), .45 * np.exp(-np.maximum(d, 0) * 5)) * sm(1, .8, RR))
b = [(0, -.12, .55), (.52, .42, .26), (-.46, .50, .19), (.10, .72, .13)]; r = np.min([np.abs(np.hypot(X - x, Y - y) - q * .92) for x, y, q in b], 0); in_ = np.max([an(np.hypot(X - x, Y - y) - q, .02) for x, y, q in b], 0); gl = np.max([an(np.hypot(X - x + q * .35, Y - y - q * .4) - q * .24, .05) for x, y, q in b], 0); teil('gift', a=np.clip(in_ * .45 + sm(.09, 0, r) + gl, 0, 1), hell=.25 + .3 * sm(.09, 0, r) + gl)
ax = np.abs(X); d = np.minimum(np.minimum(np.hypot(X / .8, Y - .02) - .20, vieleck(ax, Y, [(.0, .16), (.10, .40), (.17, .16)])), vieleck(ax, Y, [(.10, .12), (.42, .38), (.95, .20), (.82, -.06), (.66, .00), (.52, -.22), (.36, -.06), (.22, -.28), (.05, -.10)])); teil('fledermaus', d, .25 + .3 * sm(.03, .0, np.min([strecke(ax, Y, (.12, .10), q) for q in ((.80, .0), (.52, -.2), (.90, .2))], 0)) + 1. * an(np.hypot(ax - .07, Y - .08) - .035))
d = np.minimum(np.hypot(X, Y + .12) - .52, fl(X * .95, Y * .92 - .06)); aug = an(np.hypot((ax - .20) * 1.4, Y + .10) - .13) + an(np.hypot(X * 1.2, Y + .38) - .09); teil('seele', d, .85 * sm(.05, -.35, d) + .2, np.maximum(an(d), .5 * np.exp(-np.maximum(d, 0) * 6)) * sm(1, .85, RR) * (1 - .85 * np.clip(aug, 0, 1)))
q = rausch(3, 6); teil('schatten', a=np.clip(sm(1.0, .25, RR + .45 * (q - .5)) * (.45 + .75 * q), 0, 1), hell=.15 + .7 * q * sm(-.8, .9, Y))
teil('perle', np.hypot(X, Y) - .62, .45 + .45 * sm(.9, -.2, np.hypot(X + .22, Y - .26)) + an(np.hypot(X + .24, Y - .28) - .12, .08) - .15 * sm(.4, .62, RR))
w = sum(sm(.055, .0, np.abs(RR - r0)) * a0 for r0, a0 in ((.86, .55), (.62, .8), (.34, 1.))); teil('wasser', a=w * (.75 + .25 * np.cos(AA * 3 + RR * 4)) + .25 * np.exp(-RR * 3), hell=.35 + .5 * sm(.03, .0, np.abs(RR - .62)) + .4 * np.exp(-RR * 5))
d = flocke(X * 1.1, Y * 1.1); teil('flocke', d, .55 + .45 * sm(0, -.04, d))
d = herz(X * .74, Y * .74 + .02) / .74; teil('herz', d, .40 + .35 * sm(-.8, .8, Y) + an(np.hypot(X + .36, Y - .40) - .12, .10))
d = np.minimum(np.hypot(X, (Y + .25) * 1.15) - .36, np.min([np.hypot((X - x) * 1.15, Y - y) - .15 for x, y in ((-.52, .18), (-.19, .50), (.19, .50), (.52, .18))], 0)); teil('pfote', d, .5 + .4 * sm(0, -.2, d))
w8 = np.abs((AA + TAU / 16) % (TAU / 8) - TAU / 16); d = np.minimum(RR * np.sin(w8), np.min([np.abs(RR * np.cos(np.pi / 8 - w8) - r0) for r0 in (.22, .42, .62, .80)], 0)); teil('netz', a=(sm(.030, .008, d) + .25 * np.exp(-d * 22)) * sm(.98, .84, RR), hell=.75 + .25 * sm(.02, 0, d))
teil('muenze', RR - .78, .42 + .30 * (np.cos(AA - .8) * sm(.55, .78, RR)) + .45 * an(np.abs(RR - .60) - .025, .03) + .45 * an(stern(X, Y, .42, .19)) + .15 * sm(-.4, .9, Y - X))
d = klee(X * .98, Y * .98); teil('klee', np.minimum(d, strecke(X, Y, (0, 0), (.30, -.92), .03)), .42 + .5 * sm(-.02, -.20, d) + .3 * sm(.02, .0, np.min([strecke(*rot(X, Y, TAU / 4 * i + np.pi / 4), (0, .1), (0, .62)) for i in range(4)], 0)))
d = np.minimum(np.hypot(X, Y) - .42, vieleck(ax, Y, [(.34, 0), (.90, .38), (.80, 0), (.90, -.38)])); teil('bonbon', d, .45 + .5 * ((np.sin(AA * 3 + RR * 7) > .1) & (RR < .42)) + .25 * (ax > .44) * (np.abs(Y) < .12) + an(np.hypot(X + .14, Y - .18) - .08, .06))
teil('spore', a=np.clip(an(RR - .20, .06) + .8 * np.exp(-RR * 4.5) + .35 * np.max([an(np.hypot(X - .62 * np.sin(a), Y - .62 * np.cos(a)) - .055, .04) for a in np.arange(7) * TAU / 7], 0), 0, 1) * sm(1, .8, RR), hell=.4 + .6 * sm(.3, 0, RR))
tk = np.abs((AA + TAU / 24) % (TAU / 12) - TAU / 24) * RR; d = np.minimum(np.minimum(np.abs(RR - .88) - .035, np.maximum(tk - .020, np.abs(RR - .72) - .08)), np.minimum(strecke(X, Y, (0, 0), (0, .60), .03), strecke(X, Y, (0, 0), (.36, .20), .035))); d = np.minimum(d, RR - .07); teil('uhr', d, .6 + .4 * sm(0, -.03, d))
d = np.minimum(np.minimum(np.abs(RR - .90) - .025, np.abs(RR - .56) - .018), np.min([glyphe(*(q * 7.2 for q in (lambda u, v: (u, v - .73))(*rot(X, Y, TAU / 8 * i))), i, .16) / 7.2 for i in range(8)], 0)); d = np.minimum(d, np.abs(stern(X, Y, .55, .27, 4)) - .014); teil('runen', d, .65 + .35 * sm(0, -.02, d))
r = np.random.default_rng(5); pt = r.uniform(-1, 1, (26, 2)); D = np.sort(np.stack([np.hypot(X - a, Y - b) for a, b in pt]), 0); k = D[1] - D[0]; teil('lava', a=(sm(.10, .015, k) + .35 * np.exp(-k * 9)) * sm(.95, .45, RR + .15 * q), hell=.2 + .8 * sm(.05, 0, k))
d = np.min([vieleck(*rot(X - x, Y + .75, a), [(-b, 0), (b, 0), (b * 1.15, h * .72), (0, h), (-b * 1.1, h * .66)]) for x, a, h, b in ((0, 0, 1.55, .17), (.24, .38, 1.15, .13), (-.26, -.42, 1.05, .13), (.44, .75, .72, .10), (-.46, -.8, .66, .10))], 0); teil('kristall', d, .30 + .35 * (np.sin(X * 21) > 0) + .5 * sm(-.2, .9, Y))
q2 = rausch(9, 4, 3); teil('nordlicht', a=np.clip(np.exp(-np.abs(X + .28 * np.sin(Y * 2.6)) * (3.2 + 2 * q2)) * sm(-1, -.35, Y) * sm(1, -.1, Y) * (.6 + .6 * np.sin(X * 34 + 5 * q2) ** 2), 0, 1), hell=sm(-.9, .7, Y))
teil('sand', a=np.clip(sm(.95, .2, RR + .4 * (rausch(12, 7) - .5)) * (.3 + .9 * rausch(12, 7) ** 1.5), 0, 1), hell=.3 + .6 * rausch(14, 24, 2))
teil('mond', mond(X, Y), .55 + .45 * sm(-.7, .4, X + Y))
teil('glanz', a=np.exp(-RR * RR * 5.5) * sm(1, .8, RR), hell=np.exp(-RR * RR * 6))
NAMEN = list(T)

# ------------------------------------------------------------------ Bodenkreise: u = Winkel (periodisch, k Wiederholungen), R = Halbmesser
B, H, Q = 256, 128, 4; vv, uu = np.mgrid[0:H * Q, 0:B * Q]; U = (uu + .5) / (B * Q); R = (vv + .5) / (H * Q); Kr = {}
class Feld:
    def __init__(s, k): s.k = k; s.L = [np.zeros_like(U) for _ in range(3)]
    def ort(s, u, r, gr, dreh=0): d = (U - u + .5) % 1 - .5; return rot(d * TAU / s.k * R / gr, (R - r) / gr, dreh)   # örtliche Lage eines Motivs (Bogenmaß)
    def zu(s, l, a): s.L[l] = np.maximum(s.L[l], np.clip(a, 0, 1)); return s
    def ring(s, l, r, w, a=1.0): return s.zu(l, a * sm(w, w * .35, np.abs(R - r)) + .30 * a * np.exp(-np.abs(R - r) * 38))
    def motiv(s, l, f, u, r, gr, dreh=0, a=1.0, hohl=0, n=1):
        for i in range(n): x, y = s.ort(u + i / n, r, gr, dreh); d = f(x, y) * gr; d = np.abs(d + hohl) - hohl if hohl else d; s.zu(l, a * an(d, .008) + .35 * a * np.exp(-np.maximum(d, 0) * 34) * (np.hypot(x, y) < 1.6))
        return s
    def strahl(s, l, n, r0, r1, w, a=1.0, ph=0): d = np.abs((U * n + ph + .5) % 1 - .5) / n * TAU / s.k * R; b = w * sm(r1, r0, R); return s.zu(l, a * an(d - b, .006) * (R > r0) * (R < r1))
    def fertig(s, name): Kr[name] = (s.k, [np.clip(q, 0, 1) for q in s.L])
def kreis(name, k): f = Feld(k); f.zu(2, .32 * np.exp(-R * 3.0)); return f
voro = lambda seed, n, asp: (lambda P: (lambda D: D[1] - D[0])(np.sort(np.stack([np.hypot(((U - a + .5) % 1 - .5) * asp, R - b) for a, b in P]), 0)))(np.random.default_rng(seed).random((n, 2)))
def saum(f, r=.93): return f.ring(0, r, .010).ring(0, r - .045, .005, .7)
f = saum(kreis('runen', 4)); [f.motiv(0, lambda x, y, i=i: glyphe(x, y, i, .13), i / 6 + .08, .775, .072) for i in range(6)]; f.ring(0, .665, .006).ring(1, .60, .005, .8).motiv(1, lambda x, y: stern(x, y, 1, .5, 4), .5, .50, .085, hohl=.004).strahl(1, 6, .22, .58, .006, .8).ring(2, .30, .008).ring(2, .24, .004, .7).fertig('runen')
f = saum(kreis('uhr', 4)); f.strahl(0, 15, .80, .885, .006, .8).strahl(0, 3, .74, .885, .014).motiv(1, zahnrad, .5, .56, .150, hohl=0).motiv(1, zahnrad, 0, .47, .095).ring(1, .69, .005, .8).ring(2, .26, .010).motiv(2, zahnrad, .5, .14, .08).fertig('uhr')
f = saum(kreis('flamme', 6)); f.motiv(0, lambda x, y: tropfen(x + .15 * np.sin(y * 3), y, .42, .95), .25, .735, .125).motiv(0, lambda x, y: tropfen(x - .15 * np.sin(y * 3), y, .38, .85), .75, .705, .092).ring(1, .54, .010).motiv(1, lambda x, y: tropfen(x, y, .40, .9), .5, .42, .085, n=2).ring(2, .28, .008).strahl(2, 4, .05, .26, .012).fertig('flamme')
k = voro(4, 22, 2.0); f = kreis('lava', 3); f.zu(0, (sm(.085, .012, k) + .4 * np.exp(-k * 14)) * sm(.98, .80, R) * sm(.40, .62, R)); k = voro(8, 16, 1.6); f.zu(1, (sm(.075, .012, k) + .35 * np.exp(-k * 14)) * sm(.72, .55, R) * sm(.08, .25, R)).zu(2, .55 * np.exp(-R * 2.4)).fertig('lava')
f = kreis('wasser', 6); [f.zu(l, a * sm(.030, .006, np.abs(R - r0 - .020 * np.sin(U * TAU * n + ph))) + .2 * a * np.exp(-np.abs(R - r0) * 26)) for l, r0, a, n, ph in ((0, .92, .9, 2, 0), (0, .80, .6, 3, 1), (1, .66, .8, 2, 2), (1, .52, .55, 1, 0), (2, .36, .8, 2, 1), (2, .20, .5, 1, 0))]; f.motiv(0, lambda x, y: np.hypot(x, y) - .8, .3, .86, .022, hohl=.004, n=2).motiv(1, lambda x, y: np.hypot(x, y) - .8, .7, .59, .030, hohl=.004).fertig('wasser')
f = saum(kreis('sonne', 6)); f.motiv(0, lambda x, y: linse(x, y, 1, .28), .5, .74, .15, n=2).motiv(0, lambda x, y: linse(x - .18 * np.sin(y * 4), y, 1, .20), .25, .73, .13, n=2).ring(1, .55, .012).ring(1, .50, .005).motiv(1, lambda x, y: np.hypot(x, y) - .9, .5, .45, .018, n=4).strahl(1, 4, .24, .42, .010).ring(2, .20, .014).fertig('sonne')
f = saum(kreis('blatt', 6)); f.motiv(0, linse, .28, .78, .100, .9).motiv(0, linse, .72, .78, .100, -.9).zu(0, .8 * sm(.012, .004, np.abs(R - .70 - .035 * np.sin(U * TAU)))).ring(1, .56, .005, .8).motiv(1, linse, .5, .46, .080, 0, n=2).motiv(1, lambda x, y: np.hypot(x, y) - .8, 0, .52, .018, n=2).ring(2, .27, .007).motiv(2, linse, .5, .16, .09).fertig('blatt')
f = saum(kreis('kristall', 6)); D_ = lambda x, y: np.abs(x) * 1.7 + np.abs(y) - 1; f.motiv(0, D_, .5, .77, .115, hohl=.004).motiv(0, D_, .5, .77, .055).motiv(0, D_, 0, .74, .075).ring(1, .60, .006).motiv(1, D_, .5, .46, .110, hohl=.004, n=2).strahl(1, 2, .20, .58, .007, .8).ring(2, .20, .010).motiv(2, D_, .5, .12, .07).fertig('kristall')
f = kreis('galaxie', 2); arm = (U + 1.15 * R) % 1; [f.zu(l, (a * np.exp(-(((arm - p + .5) % 1 - .5) * R * 7.5) ** 2) * sm(.98, .55, R) * sm(.02, .2, R))) for l, p, a in ((0, .5, .75), (1, .0, .55))]; r = np.random.default_rng(6); [f.motiv(int(i % 2), lambda x, y: stern(x, y, 1, .30, 4), r.random(), r.uniform(.25, .94), r.uniform(.012, .034)) for i in range(26)]; f.zu(2, np.exp(-R * 7) + .25 * np.exp(-R * 2)).ring(0, .96, .005, .6).fertig('galaxie')
f = saum(kreis('mond', 4)); [f.motiv(0, m_, i / 5 + .1, .76, .078) for i, m_ in enumerate((lambda x, y: np.hypot(x, y) - .9, lambda x, y: np.maximum(np.hypot(x, y) - .9, .75 - np.hypot(x - .5, y)), mond, lambda x, y: np.maximum(np.hypot(x, y) - .9, .75 - np.hypot(x + .5, y)), lambda x, y: np.abs(np.hypot(x, y) - .85) - .06))]; f.ring(1, .58, .006).motiv(1, lambda x, y: stern(x, y, 1, .30, 4), .5, .46, .055, n=3).ring(1, .36, .004, .7).motiv(2, lambda x, y: stern(x, y, 1, .30, 4), .5, .20, .045, n=2).fertig('mond')
f = saum(kreis('flocke', 6)); f.motiv(0, lambda x, y: flocke(x, y, 6, .055), .5, .765, .125).motiv(0, lambda x, y: flocke(x, y, 6, .08), 0, .755, .060).ring(1, .60, .005, .8).strahl(1, 1, .02, .58, .012).motiv(1, lambda x, y: np.minimum(strecke(np.abs(x), y, (0, 0), (.8, .7), .10), strecke(np.abs(x), y, (0, -.7), (.6, -.1), .10)), 0, .40, .100).ring(2, .15, .008).fertig('flocke')
BL = lambda x, y: np.min([linse(*(lambda u, v: (u, v - .55))(*rot(x, y, TAU / 5 * i)), .48, .26) for i in range(5)], 0)
f = saum(kreis('bluete', 6)); f.motiv(0, BL, .5, .765, .115).motiv(0, BL, 0, .745, .070, .5).zu(0, .6 * sm(.010, .003, np.abs(R - .655 - .02 * np.sin(U * TAU * 2)))).motiv(1, linse, .5, .42, .150).motiv(1, linse, 0, .40, .120, hohl=.004).ring(2, .20, .008).motiv(2, lambda x, y: np.hypot(x, y) - .8, .5, .14, .018, n=2).fertig('bluete')
f = saum(kreis('lotus', 8)); f.motiv(0, lambda x, y: linse(x, y, 1, .50), .5, .76, .130, hohl=.005).motiv(0, lambda x, y: linse(x, y, 1, .40), .5, .75, .075).motiv(0, lambda x, y: linse(x, y, 1, .5), 0, .70, .115, a=.7, hohl=.004).ring(1, .56, .005).motiv(1, lambda x, y: linse(x, y, 1, .52), .5, .42, .125).ring(2, .26, .010).motiv(2, lambda x, y: linse(x, y, 1, .5), .5, .15, .08).fertig('lotus')
RO = lambda x, y: np.minimum(np.abs(np.hypot(x, y) - .85 - .06 * np.sin(np.arctan2(x, y) * 5)) - .06, np.abs(((np.hypot(x, y) * 3.2 - np.arctan2(x, y) / TAU) % 1) - .5) * .30 - .055 + 9 * (np.hypot(x, y) > .80))
f = saum(kreis('rose', 5)); f.motiv(0, RO, .5, .765, .100).motiv(0, linse, .16, .77, .062, 1.2).motiv(0, linse, .84, .77, .062, -1.2).zu(0, .7 * sm(.010, .003, np.abs(R - .655 - .025 * np.sin(U * TAU * 2)))).strahl(0, 5, .62, .66, .010).ring(1, .54, .005).motiv(1, RO, .5, .40, .105).ring(2, .24, .007).motiv(2, linse, .5, .14, .07, n=2).fertig('rose')
f = kreis('netz', 10); w_ = np.abs(U - .5); [f.zu(l, a * sm(.012, .004, np.abs(R * np.cos(TAU / 10 * (.5 - w_)) / np.cos(TAU / 20) * .97 - r0))) for l, r0, a in ((0, .94, 1), (0, .80, .9), (0, .67, .8), (1, .54, .9), (1, .42, .8), (2, .30, .8), (2, .19, .7), (2, .10, .7))]; [f.zu(l, .95 * an(w_ * TAU / 10 * R - .004, .008) * (R > a) * (R < b)) for l, a, b in ((0, .60, .98), (1, .36, .60), (2, .0, .36))]; f.motiv(0, lambda x, y: np.hypot(x, y) - .8, .5, .94, .014).fertig('netz')
f = saum(kreis('klee', 6)); f.motiv(0, lambda x, y: klee(x, y), .5, .765, .105).motiv(0, lambda x, y: np.hypot(x, y) - .85, 0, .765, .045, hohl=.005).motiv(0, lambda x, y: stern(x, y, 1, .45), 0, .765, .020).ring(1, .60, .005).motiv(1, lambda x, y: klee(x, y), .5, .42, .100, n=1).strahl(1, 2, .20, .56, .006, .6).ring(2, .18, .010).fertig('klee')
f = saum(kreis('bonbon', 6)); f.zu(0, .9 * an(.5 - ((U * 4 + R * 9) % 1), .05) * an(np.abs(R - .81) - .055, .01)).motiv(0, lambda x, y: herz(x * .8, y * .8), .5, .66, .050, n=2).ring(1, .56, .008).motiv(1, lambda x, y: np.minimum(np.abs(np.hypot(x, y) - .85) - .08, np.abs(((np.hypot(x, y) * 2.4 - np.arctan2(x, y) / TAU) % 1) - .5) * .36 - .08 + 9 * (np.hypot(x, y) > .8)), .5, .42, .100).ring(2, .24, .010).motiv(2, lambda x, y: stern(x, y, 1, .45), .5, .13, .04).fertig('bonbon')
f = kreis('schatten', 3); w2 = lambda s, n: sum(np.sin(TAU * (U * m + s * m) + R * (7 + 3 * m)) / m for m in range(1, n)); f.zu(0, sm(.0, 1.1, w2(.1, 5)) * sm(1, .75, R) * sm(.45, .75, R)).zu(1, sm(.0, 1.2, w2(.6, 5)) * sm(.75, .5, R) * sm(.12, .35, R)).ring(0, .94, .008, .8).zu(2, .5 * np.exp(-R * 2.2)).fertig('schatten')
r = np.random.default_rng(3); f = kreis('gift', 4); [f.motiv(int(q[1] < .55), lambda x, y: np.hypot(x, y) - .8, q[0], q[1], q[2], hohl=.004) for q in np.c_[r.random(34), .18 + .74 * np.sqrt(r.random(34)), r.uniform(.015, .055, 34)]]; f.zu(0, .8 * sm(.020, .004, np.abs(R - .92 - .018 * np.sin(U * TAU * 3) - .01 * np.sin(U * TAU * 5)))).zu(2, .55 * np.exp(-R * 2.2)).fertig('gift')
f = kreis('blut', 6); f.zu(0, an(np.maximum(.80 - R, R - .86 - .10 * np.clip(np.sin(U * TAU * 2), 0, 1) ** 3), .01)).motiv(0, lambda x, y: tropfen(x, -y, .5, .9), .125, .955, .030).motiv(0, lambda x, y: stern(x, y, 1, .35, 3), .5, .70, .060, np.pi).ring(1, .58, .007).motiv(1, lambda x, y: (lambda a: np.minimum(np.hypot(x / .8, y) - .22, vieleck(a, y, [(.08, .14), (.45, .42), (.98, .20), (.62, .0), (.5, -.26), (.22, -.28)])))(np.abs(x)), .5, .44, .130).ring(2, .24, .008).motiv(2, lambda x, y: tropfen(x, -y, .5, .9), .5, .14, .045).fertig('blut')
f = saum(kreis('blitz', 6)); zick = lambda A: lambda x, y: np.min([strecke(x, y, a, b, .06) for a, b in zip(A, A[1:])], 0); f.motiv(0, zick([(-.2, 1), (.25, .3), (-.2, .15), (.2, -1)]), .5, .76, .130).motiv(0, zick([(.2, 1), (-.25, .2), (.2, .1), (-.1, -1)]), .0, .76, .095).ring(1, .58, .006).motiv(1, zick([(0, 1), (.5, .35), (-.4, .05), (.3, -.35), (0, -1)]), .5, .38, .180).ring(2, .16, .012).strahl(2, 2, .02, .15, .010).fertig('blitz')
KREISE = list(Kr)

if __name__ == '__main__':
    import os, json; ziel = sys.argv[1]; os.makedirs(ziel, exist_ok=True); q5 = lambda a: np.round(np.clip(a, 0, 1) * 63) / 63 * 255; klein = lambda a, k: a.reshape(a.shape[0] // k, k, a.shape[1] // k, k).mean((1, 3))
    sp = 8; ze = -(-len(NAMEN) // sp); A = np.zeros((ze * N, sp * N, 3), np.uint8)
    for i, n in enumerate(NAMEN): h, a = T[n]; b = klein(a, SS); s = np.where(b > .004, klein(h * a, SS) / np.maximum(b, 1e-4), .5); y, x = i // sp * N, i % sp * N; A[y:y + N, x:x + N, 0] = q5(s); A[y:y + N, x:x + N, 1] = q5(b)
    Image.fromarray(A).save(f'{ziel}/Teile.webp', lossless=True, method=6); sk = 4; zk = -(-len(KREISE) // sk); A2 = np.zeros((zk * H, sk * B, 3), np.uint8)
    for i, n in enumerate(KREISE): y, x = i // sk * H, i % sk * B; A2[y:y + H, x:x + B] = np.stack([q5(klein(q, Q)) for q in Kr[n][1]], -1)
    Image.fromarray(A2).save(f'{ziel}/Kreise.webp', lossless=True, method=6); json.dump(dict(teile=NAMEN, kreise={n: Kr[n][0] for n in KREISE}), open(f'{ziel}/bilder.json', 'w')); print(len(NAMEN), 'Teile', os.path.getsize(f'{ziel}/Teile.webp') // 1024, 'KB ·', len(KREISE), 'Kreise', os.path.getsize(f'{ziel}/Kreise.webp') // 1024, 'KB')
    # Vorschau: Teile auf dunklem Grund, Kreise ausgerollt
    V = np.zeros((A.shape[0], A.shape[1], 3)); V[:] = (.12, .10, .18); a = A[..., 1:2] / 255; s = A[..., 0:1] / 255; V = V * (1 - a) + a * (np.array([.75, .25, .9]) * (1 - s) + np.array([1, .95, .8]) * s); Image.fromarray((V * 255).astype(np.uint8)).save(f'{ziel}/vorschau_teile.png')
    M = 220; y, x = np.mgrid[0:M, 0:M]; px, py = (x + .5) / M * 2 - 1, (y + .5) / M * 2 - 1; r = np.hypot(px, py); w = np.arctan2(px, py) / TAU; cols = 7; V = np.zeros((-(-len(KREISE) // cols) * M, cols * M, 3))
    for i, n in enumerate(KREISE): k, L = Kr[n]; ui = ((w * k) % 1 * B * Q).astype(int) % (B * Q); vi = np.clip((r * H * Q).astype(int), 0, H * Q - 1); q = [l[vi, ui] * (r < 1) for l in L]; V[i // cols * M:i // cols * M + M, i % cols * M:i % cols * M + M] = np.clip(q[0][..., None] * [.6, .3, 1] + q[1][..., None] * [.3, .8, 1] + q[2][..., None] * [1, .8, .5] + .04, 0, 1)
    Image.fromarray((V * 255).astype(np.uint8)).save(f'{ziel}/vorschau_kreise.png')

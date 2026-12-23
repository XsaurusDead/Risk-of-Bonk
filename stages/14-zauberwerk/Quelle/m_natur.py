"""Natur: Dorn, Ranken, Lotus, Blumen, Quellschale, Steinplatte, Giftpilze, Totenkopf, Glühkäfer, Falter."""
from hilfe import *
from natur import stiel, bluete
GR = ('#1c4a22', '#7ac04a')


@modell('Dorn', 'Dornenpfeil', 'Natur', None)
def _(a):
    t = np.linspace(0, 1, je(voll=40, pc=22, q=9)); m = dorn([(0, .10, 0), (.006, .20, .004), (0, .34, 0)], .038, .002, 12, 'rinde', ('#5a7a34', '#f4e8b0'), 5, rille=.10, seed=2)
    for s in range(3): w = t * 6.5 + s * TAU / 3; m = m + rohr(np.stack([np.cos(w) * .017 * (1.2 - t * .6), .16 - t * .44, np.sin(w) * .017 * (1.2 - t * .6)], 1), lambda k: .014 * (1 - k * .6), je(voll=8, pc=6, q=4), 'rinde', ('#7a9a4a', '#5a7a34', '#8a6a3a')[s])
    for i in range(je(voll=11, pc=10, q=6)): y = .15 - i * .036 * (11 / je(voll=11, pc=10, q=6)); w = i * 2.4; d = A3(np.cos(w), 0, np.sin(w)); m = m + dorn([d * .012 + UP * y, d * .042 + UP * (y - .010), d * .062 + UP * (y - .040)], .0085, .001, 7, 'rinde', ('#4a6a2a', '#e0b060'), 3, rille=.03, seed=i)
    for i in range(5): w = i * TAU / 5; d = A3(np.cos(w), 0, np.sin(w)); m = m + federn([d * .012 + UP * -.22], [d * .8 - UP], [d + UP * .6], .15, .062, [misch('#3a8a34', '#b8ee5a', .5)], form='spitz', mat='laub', stoff='blatt', haeng=.2, falz=.2)
    a += vorn(m + ader([(.030, .12, 0), (.022, .20, .012), (.010, .30, 0)], .004, '#c8ff5a') + ader([(-.030, .12, 0), (-.022, .20, -.012), (-.008, .30, 0)], .004, '#c8ff5a'))


def ranke(a, W, seed):
    """Dornige Ranken aus einem Fußpunkt; W = [(Richtung in Grad, Höhe, Neigung, Dicke, Windung)]."""
    g = np.random.default_rng(seed)
    for i, (w, h, n, r, d) in enumerate(W):
        t = np.linspace(0, 1, 9); q = np.radians(w) + d * t; s = n * t ** 1.7; P = np.stack([np.cos(q) * (s + .05), h * np.sin(t * 1.9) / np.sin(1.571) - .05, np.sin(q) * (s + .05)], 1); P[1:, 0] += np.sin(t[1:] * 7 + i) * .035; P[1:, 2] += np.cos(t[1:] * 6 + i) * .035; S_ = spline(P, je(voll=5, pc=3, q=1)); a += dorn(S_, r, .004, je(voll=14, pc=9, q=5), 'rinde', ('#3e5a2c', '#8ab84a'), 1, rille=.12, seed=seed + i)
        k = je(voll=17, pc=13, q=5); T = np.gradient(S_, axis=0)
        for j in range(k): u = (j + .8) / (k + .5); m = u * (len(S_) - 1); e = S_[int(m)] + (S_[min(int(m) + 1, len(S_) - 1)] - S_[int(m)]) * (m % 1); tt = norm(T[int(m)]); v = norm(np.cross(tt, [np.cos(j * 2.4), .2, np.sin(j * 2.4)])); rr = r * (1 - u) ** .72; l = .10 * (1.15 - u * .7); a += dorn([e + v * rr * .6, e + v * (rr + l * .55) + tt * l * .10, e + v * (rr + l) + tt * l * .45], .020 * (1.1 - u * .6), .002, 6, 'rinde', ('#5a6a2c', '#ffcf7a'), 3, rille=.02, seed=j)
        k = je(voll=9, pc=8, q=3); u = np.linspace(.25, .96, k); m = (u * (len(S_) - 1)).astype(int); D = np.stack([np.cos(np.arange(k) * 2.1), .3 + 0 * u, np.sin(np.arange(k) * 2.1)], 1); a += federn(S_[m], D, D * .2 + UP, .16 - u * .05, .085, misch('#2c7a30', '#b0e85a', g.uniform(.2, .9, k)), form='spitz', mat='laub', stoff='blatt', haeng=.3, falz=.2)
        a += ader([S_[int(x * (len(S_) - 1))] + A3(0, r * .5 * (1 - x) + .004, r * .75 * (1 - x) ** .72) for x in (.05, .2, .4, .6, .8)], .008, '#c0ff50')
@modell('Ranke1', 'Dornenranke', 'Natur', None)
def _(a): ranke(a, [(20, 1.05, .30, .062, 1.2), (150, .82, .42, .050, -1.0), (265, .64, .46, .044, 1.4)], 3); a.__iadd__(erdkranz(.17, 8, 3, '#7a5a3c', 'moos', .07, '#5a4028'))
@modell('Ranke2', 'Dornenranke, Bogen', 'Natur', None)
def _(a): ranke(a, [(-15, .78, .62, .058, .9), (110, 1.10, .22, .052, -1.5), (215, .70, .50, .046, 1.0)], 8); a.__iadd__(erdkranz(.17, 8, 5, '#7a5a3c', 'moos', .07, '#5a4028'))


@modell('Lotusblatt', 'Lotus, Blütenblatt', 'Natur', None, note='Die heilende Blüte öffnet sich aus vielen einzelnen Blättern.')
def _(a):
    """Fuß im Ursprung, Länge 1 entlang +y, Innenseite nach -z (das Spiel klappt die Blätter auf)."""
    B = lambda u: .32 * np.sin(np.pi * np.clip(u * .93 + .055, 0, 1) ** 1.25) ** .85
    def fn(u, v): s = (v - .5) * 2; b = B(u); return np.stack([s * b, u - .06 * (1 - np.abs(s)) * 0, .20 * np.sin(u * np.pi * .9) - .34 * u ** 3 * 0 - .22 * (1 - s * s) * b * 1.0 + .10 * u ** 4], -1)
    col = lambda u, v: misch('#e83a82', '#fff4f8', np.clip(u * 1.05, 0, 1) ** .75) * (.86 + .22 * np.exp(-((v - .5) * 14) ** 2) + .10 * np.cos((v - .5) * 44) * (1 - u))[..., None]
    a += flaeche(fn, je(voll=22, pc=16, q=6), je(voll=14, pc=10, q=4), 'pilz', None, beid=False, dick=.012, col=col).stoff('leucht')
    for s in (-.72, -.42, 0, .42, .72): a += ader([fn(np.array(u), np.array(.5 + s * .5 * (1 - u * .35))) - A3(0, 0, .010) for u in (.06, .28, .52, .74, .90 - abs(s) * .1)], .0055, '#ffd0e4')


@modell('Lotuskern', 'Lotus, Kern', 'Natur', None)
def _(a):
    a += dreh(spline([(0, .02), (.10, .03), (.155, .10), (.19, .20), (.185, .235), (.12, .245), (0, .24)], 4), 32, 'pilz', '#ffd860', mod=lambda w, y: 1 + .05 * np.cos(w * 12)).stoff('leucht'); g = np.random.default_rng(2); n = je(voll=46, pc=34, q=14)
    for i in range(n): w = i * 2.39996; r = .17 + .06 * g.uniform(); p = A3(np.cos(w), 0, np.sin(w)); h = g.uniform(.20, .34); a += rohr(spline([p * r * .8 + UP * .10, p * r * 1.25 + UP * h * .7, p * r * 1.35 + UP * h], 3), .0055, 5, 'weiss', '#fff0b0').stoff('leucht') + kugel(.015, 8, 'weiss', '#ffb030').stoff('leucht').t(*(p * r * 1.35 + UP * h))
    for i in range(je(voll=13, pc=13, q=7)): w = i * 2.39996; r = .038 * np.sqrt(i); a += kugel(.017, 8, 'weiss', '#8aba3a').t(np.cos(w) * r, .243, np.sin(w) * r)
    a += federn(np.stack([np.cos(np.arange(9) * TAU / 9), 0 * np.arange(9), np.sin(np.arange(9) * TAU / 9)], 1) * .10, np.stack([np.cos(np.arange(9) * TAU / 9), .22 + 0 * np.arange(9), np.sin(np.arange(9) * TAU / 9)], 1), (0, 1, 0), .52, .26, misch('#2c7a34', '#8ad04a', np.linspace(.2, .8, 9)), form='spitz', mat='laub', stoff='blatt', haeng=.12)


def blume(a, L, c, seed, form='oval'):
    for i, (x, z, h, r, n) in enumerate(L):
        p = A3(x * 1.8, h, z * 1.8); a += stiel([(x * .4, -.03, z * .4), (x * 1.1, h * .6, z * 1.1), p], .010, .006); a += bluete(p, norm(A3(x * 2.2, 1, z * 2.2)), r, n, c[i % len(c)], form, auf=.28, lagen=2, seed=seed + i, mr=.24)
        for j in range(2): w = i * 2 + j * 3; a += federn([(x * .9, h * (.3 + .2 * j), z * .9)], [(np.cos(w), .7, np.sin(w))], (0, 1, 0), .13, .055, [misch('#2c7a34', '#a0e050', .5)], form='spitz', mat='laub', stoff='blatt', haeng=.3)
    n = je(voll=16, pc=11, q=5); w = np.arange(n) * 2.4; a += halme(np.stack([np.cos(w) * .05, 0 * w - .02, np.sin(w) * .05], 1), np.stack([np.cos(w), 0 * w, np.sin(w)], 1), .16 + .10 * np.sin(w * 3) ** 2, .016, misch('#2c7a34', '#a0e050', np.linspace(.1, .9, n)), bieg=.6)
@modell('Blume1', 'Heilblume', 'Natur', None)
def _(a): blume(a, [(.02, .02, .36, .085, 7), (.09, -.05, .27, .065, 6), (-.08, .05, .24, .060, 6), (-.03, -.09, .19, .05, 5)], [('#e84a8a', '#ffd8ea'), ('#f6f0ff', '#ffffff'), ('#ffb040', '#fff0a0')], 3)
@modell('Blume2', 'Glockenblume', 'Natur', None)
def _(a): blume(a, [(.0, .03, .42, .07, 6), (.08, .06, .30, .062, 6), (-.09, -.03, .33, .066, 6), (.05, -.10, .22, .055, 5)], [('#5a8af0', '#d8eaff'), ('#9a6af0', '#f0dcff')], 9, 'spitz')


@modell('Quellschale', 'Quellschale', 'Natur', None)
def _(a):
    """Moosige Steinschale, aus der die Heilquelle steigt; Halbmesser 0.5."""
    g = np.random.default_rng(7); n = 11
    for i in range(n): w = i * 360 / n; a += brocken((.155, .12 + .03 * g.uniform(), .10), 20 + i, 15, 9, 6, c='#c8c4b0', c2='#7a7a68', stoff='stein', moos=['#3a6a24', '#7ab04a', '#b8dc6a'], mh=.35).t(0, .07, .42).r(0, w + g.uniform(-4, 4), 0)
    a += dreh([(0, .05), (.36, .06), (.40, .12), (.40, .02), (0, .0)], 30, 'stein', '#8a8a78'); a += runenkranz(.505, .075, .085, .0065, '#a8ffb0', 11, ['haus', 'raute', 'omega', 'pfeil'])
    a += dreh(spline([(0, .12), (.06, .12), (.045, .20), (.030, .30), (.055, .36), (.085, .385), (.05, .375), (0, .36)], 3), 18, 'stein', '#d8d4c0') + kristall(.048, .20, 6, 'leucht', '#9affc0').t(0, .50, 0) + kristallkranz(5, .03, .12, .020, ('#3aa860', '#d8ffe0'), (0, 1.2, 0), 4, y=.38, ringe=2)
    for i in range(je(voll=7, pc=7, q=3)): w = i * 2.4; a += federn([(np.cos(w) * .46, .16, np.sin(w) * .46)] * 5, [(np.cos(w + q) * .8, .8, np.sin(w + q) * .8) for q in (-1.4, -.7, 0, .7, 1.4)], (0, 1, 0), .17, .05, misch('#2c7a34', '#a0e050', np.linspace(.2, .9, 5)), form='lanze', mat='laub', stoff='blatt', haeng=.5)


@modell('Steinplatte', 'Steinplatte', 'Natur', None)
def _(a):
    """Schwebende Rüstplatte der Steinhaut, Vorderseite +z, etwa 0.5 breit."""
    a += brocken((.24, .30, .07), 5, 20, 10, 7, c='#d8c8a4', c2='#8a7450', stoff='stein', schief=.25, schnitt=(.70, .94), moos=['#4a7a2a', '#8ab04a', '#c0dc70'], mh=.75) + rune('emm', .22, .010, '#ffd070').t(0, .01, .083) + sum(kristall(.024, .07, 6, 'leucht', '#ffc060').r(90, 0, 0).t(x, y, .07) for x, y in ((0, .215), (.0, -.205)))
    a += sum(spitze((s * .17, y, .01), (s, .15, .25), .10, .030, 6, ('#7a6240', '#f0dcae'), 'stein', 'atlas', 5 + i, ringe=2) for i, (s, y) in enumerate(((1, .10), (-1, .08), (1, -.08), (-1, -.11))))


def pilz(a, x, z, h, r, seed, c=('#7ab82a', '#e8ff8a')):
    g = np.random.default_rng(seed); n = A3(x * .8, 1, z * .8); p = A3(x, 0, z); q = p + norm(n) * h; a += dorn([p - UP * .04, p * 1.05 + UP * h * .5, q], r * .34, r * .16, 12, 'pilz', ('#8a9a6a', '#e8f0c0'), 4, rille=.05, seed=seed)
    K = dreh(spline([(0, r * .62), (r * .45, r * .56), (r * .85, r * .26), (r * 1.02, -r * .06), (r * .94, -r * .15), (r * .45, -r * .03), (0, 0)], 4), 28, 'pilz', None, mod=lambda w, y: 1 + .05 * np.cos(w * 5 + seed) + .03 * np.cos(w * 11)); y = np.clip((K.P[:, 1] + r * .15) / (r * .77), 0, 1); K.C = misch(c[0], '#3a6a1a', y) * 1.0; a += setz(K, q, n)
    for i in range(je(voll=11, pc=9, q=4)): u = .15 + .75 * ((i * .618) % 1); w = i * 2.4; ph = np.interp(u, [0, .45, .85, 1], [.62, .56, .26, 0]); a += setz(kugel(r * g.uniform(.07, .14), 8, 'weiss', c[1]).stoff('leucht').s_(1, .6, 1).t(np.cos(w) * r * u, ph * r, np.sin(w) * r * u), q, n)
    for i in range(je(voll=7, pc=6, q=3)): w = i * TAU / 7; o = A3(np.cos(w) * r * .92, -r * .14, np.sin(w) * r * .92); a += setz(rohr([o, o + A3(0, -r * g.uniform(.25, .6), 0)], lambda t: r * .05 * (1 - .3 * t), 6, 'weiss', c[1]).stoff('leucht') + kugel(r * .075, 8, 'weiss', c[1]).stoff('leucht').t(o[0], o[1] - r * .45, o[2]), q, n)
@modell('Giftpilz1', 'Giftpilze', 'Natur', None)
def _(a): pilz(a, 0, 0, .34, .17, 3); pilz(a, .17, .08, .20, .11, 5); pilz(a, -.14, .11, .15, .09, 7); pilz(a, -.05, -.16, .12, .075, 9); a.__iadd__(erdkranz(.19, 7, 4, '#5a6a34', 'moos', .055, '#3a4a20'))
@modell('Giftpilz2', 'Giftmorchel', 'Natur', None)
def _(a): pilz(a, .05, .02, .42, .12, 13, ('#a03ab0', '#e8ff8a')); pilz(a, -.10, .06, .28, .10, 15, ('#a03ab0', '#e8ff8a')); pilz(a, .02, -.12, .18, .08, 17, ('#a03ab0', '#e8ff8a')); a.__iadd__(erdkranz(.16, 6, 6, '#5a6a34', 'moos', .055, '#3a4a20'))


@modell('Totenkopf', 'Giftiger Totenkopf', 'Wesen', None)
def _(a):
    """Gesicht nach -z, etwa 0.5 hoch; steigt als Dunst aus der Giftwolke."""
    B = lambda *p: A3(*p)
    def f(P):
        Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); k = sdf.smin(sdf.ellipsoid(Q, B(0, .07, .03), B(.185, .175, .215)), sdf.ellipsoid(Q, B(0, -.08, -.08), B(.115, .12, .12)), .06); k = sdf.smin(k, sdf.cone(Q, B(.12, -.03, -.13), B(.15, -.02, .02), .035, .028), .04); k = sdf.smin(k, sdf.cone(Q, B(.03, .085, -.185), B(.12, .095, -.15), .026, .024), .03)
        k = sdf.smax(k, -sdf.ellipsoid(Q, B(.074, .022, -.185), B(.052, .046, .07)), .012); k = sdf.smax(k, -sdf.ellipsoid(Q, B(.012, -.058, -.20), B(.016, .032, .05)), .008); k = sdf.smax(k, -sdf.ellipsoid(Q, B(.15, .03, -.06), B(.03, .05, .07)), .03); return sdf.smax(k, -(np.maximum(np.abs(Q[:, 1] + .138) - .006, Q[:, 2] + .06)), .006)
    a += weichform(f, (-.24, -.24, -.26), (.24, .28, .28), .009, 8000, c='#8a8a8a')
    for y, s in ((-.128, -1), (-.150, 1)):
        for i in range(je(voll=7, pc=7, q=5)): w = (i - (3 if S.art != 'q' else 2)) * (.30 if S.art != 'q' else .42); a += quader(.026, .032, .018, 'weiss', .006, c='#ffffff').stoff('geist').t(0, y + s * .012, -.192 if s < 0 else -.180).r(0, np.degrees(w) * .9, 0)
    a += sum(kugel(.020, 10, 'weiss', '#ffffff').stoff('geist').t(s * .074, .022, -.150) for s in (1, -1))


@modell('Kaefer', 'Glühkäfer', 'Wesen', None)
def _(a):
    """Kopf nach -z, etwa 0.22 lang; die Hautflügel sind eigene Modelle."""
    a += kugel(.052, 20, 'lack', '#2a4a2c').s_(.95, .72, 1.05).t(0, .005, -.03) + kugel(.034, 16, 'lack', '#1c2c20').s_(1.05, .8, .9).t(0, .0, -.092) + kugel(.050, 22, 'weiss', '#d8ff50').stoff('leucht').s_(.92, .74, 1.45).t(0, -.004, .055)
    for z in (.02, .05, .08, .105): r = .051 * np.sqrt(max(.05, 1 - ((z - .055) / .0725) ** 2)); a += torus(r * .95, .0045, 20, 6, stoff='lack', c='#2a3a20').s_(1, 1, .8).r(90, 0, 0).t(0, -.004, z)
    for s in (1, -1):
        W = kugel(.056, 20, 'lack', '#3a8a48').s_(.62, .52, 1.42); a += W.r(-24, 0, s * 26).r(0, s * 28, 0).t(s * .058, .046, .030) + kugel(.014, 10, 'weiss', '#eaffa0').stoff('leucht').t(s * .027, .008, -.108) + dorn(spline([(s * .010, .012, -.115), (s * .030, .040, -.150), (s * .055, .046, -.175)], 4), .0045, .0012, 6, 'lack', ('#2a3a20', '#7a9a4a'), 2, rille=0) + kugel(.007, 8, 'weiss', '#eaffa0').stoff('leucht').t(s * .055, .046, -.175)
        a += dorn([(s * .010, -.008, -.118), (s * .016, -.012, -.140), (s * .004, -.014, -.156)], .007, .001, 6, 'knochen', ('#6a5a34', '#ffe8a0'), 3, rille=0)
        for i in range(3): z = -.055 + i * .035; a += rohr(spline([(s * .034, -.012, z), (s * .075, .006, z + (i - 1) * .018), (s * .092, -.030, z + (i - 1) * .034), (s * .086, -.052, z + (i - 1) * .046)], 3), lambda t: .0062 * (1 - .55 * t), 6, 'lack', '#2a3a20')


def hautfluegel(a, s, L, form):
    """Feiner Flügel entlang s*x mit Adern; form(u) = halbe Breite, L = Länge."""
    def fn(u, v): w = (v - .5) * 2; b, m = form(u); return np.stack([s * u * L, .012 * np.sin(u * 3) + 0 * v, m + w * b], -1)
    a += flaeche(fn, je(voll=22, pc=14, q=6), je(voll=12, pc=8, q=4), 'weiss', None, dick=.0025, col=lambda u, v: np.repeat((.30 + .55 * np.clip(np.abs(v - .5) * 2, 0, 1) ** 3 + .30 * np.sin(u * 9) ** 6)[..., None], 3, -1)).stoff('geist')
    for w in np.linspace(-.92, .92, je(voll=6, pc=5, q=3)): a += rohr([fn(np.array(u), np.array(.5 + w * .5 * (u ** .5))) + A3(0, .002, 0) for u in np.linspace(0, .97, je(voll=9, pc=6, q=4))], lambda t: .0050 * L ** .5 * (1 - .6 * t), je(voll=6, pc=4, q=3), 'weiss', '#ffffff').stoff('geist')
@modell('Kaefer_FluegelR', 'Käferflügel rechts', 'Wesen', None, kit='kit')
def _(a): hautfluegel(a, 1, .20, lambda u: (.040 * np.sin(np.pi * np.clip(u * .92 + .06, 0, 1)) ** .6, .035 + u * .035))
@modell('Kaefer_FluegelL', 'Käferflügel links', 'Wesen', None, kit='kit')
def _(a): hautfluegel(a, -1, .20, lambda u: (.040 * np.sin(np.pi * np.clip(u * .92 + .06, 0, 1)) ** .6, .035 + u * .035))
def falter(a, s):
    hautfluegel(a, s, .16, lambda u: (.062 * np.clip(u * 1.6 + .10, 0, 1) ** .8 * np.sqrt(np.clip(1 - np.clip(u * 1.9 - .95, 0, 1) ** 2, .02, 1)), -.050 - u * .022)); hautfluegel(a, s, .115, lambda u: (.050 * np.clip(u * 2 + .15, 0, 1) ** .8 * np.sqrt(np.clip(1 - np.clip(u * 1.9 - .95, 0, 1) ** 2, .02, 1)), .034 + u * .030))
    a += sum(kugel(.0075, 8, 'weiss', '#ffffff').stoff('geist').s_(1, .4, 1).t(s * x, .008, z) for x, z in ((.13, -.085), (.105, -.04), (.09, .06))) + (dreh(spline([(0, -.060), (.007, -.04), (.010, 0), (.007, .05), (0, .075)], 3), 10, 'weiss', '#707070').stoff('geist').r(90, 0, 0) if s > 0 else M())
@modell('Falter_FluegelR', 'Seelenfalter rechts', 'Wesen', None, kit='kit')
def _(a): falter(a, 1)
@modell('Falter_FluegelL', 'Seelenfalter links', 'Wesen', None, kit='kit')
def _(a): falter(a, -1)

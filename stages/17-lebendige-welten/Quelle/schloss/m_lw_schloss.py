"""Neues Leben fürs Mondschloss: Zauberschach, Harfe, Teeservice, Aquarium, Grammophon, Alraunen, Schaukelstuhl, Standuhr, Besen, Blumenampel."""
from teile import *
from lwbau import *
from teile import _facette
from bau import uv
NUSS, NUSSH, EICHE_ = '#a8623c', '#d08c58', '#d8a468'; BL = ['#2a7a4c', '#54a860', '#a8d878']


def beid(m): return m + M(m.P.copy(), -m.N, m.U.copy(), m.C.copy(), getattr(m, 'G', None), m.F[:, ::-1]).stoff('atlas') if len(m.F) else m
def lb(P, D, O, l, b, farbe, form='oval', fein=None, haeng=.2, stoff='blatt'): return beid(blaetter(np.atleast_2d(a3(P)), norm(np.atleast_2d(a3(D))), norm(np.atleast_2d(a3(O))), l, b, farbe, form, fein if fein is not None else je(voll=3, pc=1, q=0, pcf=0, qf=0), stoff, 'atlas', .3, falz=.2, haeng=haeng))
def note(s=1.0, c='#8ff6ff', mat='aqua', doppelt=False):
    """Leuchtende Musiknote."""
    k = lambda x: kugel(.020, n_(10, 7, 5), 'weiss', c).s_(1.15, .8, .5).r(0, 0, 18).t(x, 0, 0) + quader(.006, .085, .006, 'weiss', 0, 0, c, bs=1).t(x + .019, .042, 0)
    m = k(0) + (k(.055) + quader(.064, .016, .007, 'weiss', 0, 0, c, bs=1).r(0, 0, 4).t(.047, .083, 0) if doppelt else rohr([(.019, .084, 0), (.036, .068, 0), (.040, .046, 0)], .0045, 4, 'weiss', c)); return m.s_(s).stoff(mat)
def noten(a, P, hoch=.9, s=1.2):
    if nah():
        for i, p in enumerate(P): m = note(s, ['#8ff6ff', '#d8a8ff', '#a8ffb8'][i % 3], ['aqua', 'lila', 'gruen'][i % 3], i % 2 == 1); a.teil(m.t(*p), tuple(p), Motion('starr', spin=1 + i % 2, axis=(0, 1, 0), bob=.10 + .03 * (i % 3), bob_c=2 + i % 3, smin=.75, smax=1.15, s_c=3 + i % 2, ph=(i * .37) % 1))


# ---------------------------------------------------------------- Zauberschach
def figur(art, c, g=.35):
    """Schachfigur, Fuß im Ursprung, etwa 9 bis 15 cm hoch."""
    f = lambda L, n=(22, 12, 7): dreh(spline(L, je(voll=4, pc=2, q=1)) if S.art != 'q' else L, n_(*n), 'weiss', c, g); fuss = [(0, 0), (.026, 0), (.028, .006), (.022, .014), (.015, .022), (.0115, .034)]
    if art == 'B': return f(fuss + [(.009, .050), (.014, .056), (.008, .060)]) + kugel(.0145, n_(14, 9, 6), 'weiss', c, g).t(0, .072, 0)
    if art == 'T': m = f(fuss + [(.012, .062), (.018, .070), (.019, .086), (.013, .086), (0, .080)]); return m + sum((quader(.009, .010, .007, 'weiss', 0, 0, c, g=g, bs=1).t(0, .090, .0155).r(0, i * 60, 0) for i in range(6 if S.art != 'q' else 3)), M())
    if art == 'S':   # Einhornpferd
        m = f(fuss + [(.014, .042), (0, .046)]); P = spline([(0, .038, -.006), (0, .064, -.012), (0, .090, -.002), (0, .096, .016)], 4); m = m + rohr(P, lambda t: .016 - .005 * t, n_(12, 8, 5), 'weiss', c, g) + rohr([(0, .094, .010), (0, .086, .030), (0, .078, .042)], lambda t: .0115 - .004 * t, n_(10, 7, 5), 'weiss', c, g) + dreh([(0, 0), (.0035, 0), (0, .030)], n_(7, 5, 4), 'metall', GOLD, 1.0).r(24, 0, 0).t(0, .102, .018)
        return m + (sum((dreh([(0, 0), (.005, .002), (0, .016)], 4, 'weiss', c, g).t(s * .008, .102, .004) for s in (-1, 1)), M()) + sum((lb((0, .098 - .011 * k, -.004 - .005 * k), (0, -.2, -1), (0, 1, 0), .022, .010, lin(GOLD)[None], stoff='metall') for k in range(5)), M()) if S.art != 'q' else M())
    if art == 'L': return f(fuss + [(.0095, .064), (.016, .072), (.009, .076), (.0155, .092), (.010, .108), (0, .116)]) + kugel(.0045, n_(8, 6, 4), 'metall', GOLD, 1.0).t(0, .119, 0)
    if art == 'D': return f(fuss + [(.0105, .076), (.018, .084), (.010, .089), (.019, .112), (.013, .110), (0, .106)]) + sum((kugel(.0038, n_(7, 5, 4), 'metall', GOLD, 1.0).t(np.cos(w) * .018, .115, np.sin(w) * .018) for w in np.arange(n_i(8, 6, 4)) * TAU / n_i(8, 6, 4)), M()) + kugel(.006, n_(8, 6, 4), 'metall', GOLD, 1.0).t(0, .114, 0)
    return f(fuss + [(.011, .082), (.019, .090), (.011, .096), (.018, .120), (0, .124)]) + quader(.005, .024, .004, 'metall', 0, 0, GOLD, g=1.0, bs=1).t(0, .134, 0) + quader(.016, .005, .004, 'metall', 0, 0, GOLD, g=1.0, bs=1).t(0, .137, 0)
def n_i(v, p, q): return int(je(voll=v, pc=p, q=q, pcf=q, qf=q))


@modell('Zauberschach', 'Zauberschach', 'Möbel', stufen=2, ao=.35, note='Figuren ziehen von selbst: Springer hüpft, Läufer gleitet, Bauer nickt; Mondkristalle leuchten')
def zauberschach(a):
    Y = .66; q = .062; a += dreh(spline([(0, 0), (.24, 0), (.26, .02), (.20, .05), (.07, .10), (.050, .22), (.075, .34), (.050, .46), (.10, .56), (.22, .615), (0, .62)], je(voll=4, pc=3, q=1), (1, 2)), n_(34, 18, 10), 'nuss', NUSS, .1) + (sum((tatze(.06, .040).t(0, 0, .24).r(0, 45 + i * 90, 0) for i in range(4)), M()) if nah() else M())
    a += quader(.66, .035, .66, 'nuss', .008, 0, NUSSH).t(0, Y - .03, 0) + quader(.60, .02, .60, 'nuss', .003, 0, '#7a4028').t(0, Y - .006, 0)
    for s in (-1, 1): a += leiste(.56, .016, .016).t(0, Y - .001, s * .272) + leiste(.56, .016, .016).r(0, 90, 0).t(s * .272, Y - .001, 0) + (juwel(.012, .018).t(0, Y - .03, .331).r(0, 90 + 90 * s, 0) + juwel(.012, .018).t(0, Y - .03, .331).r(0, 90 * s, 0) if S.art in ('voll', 'pc') else M())
    if fern(): a += quader(.50, .02, .50, 'weiss', 0, 0, '#a89078', bs=1).t(0, Y + .002, 0); a += quader(.48, .08, .10, 'weiss', 0, 0, '#f4ead6', bs=1).t(0, Y + .05, .18) + quader(.48, .08, .10, 'weiss', 0, 0, '#3a2a5a', bs=1).t(0, Y + .05, -.18); return
    for i in range(8):
        for j in range(8): a += quader(q * .97, .010, q * .97, 'stein' if S.art == 'voll' else 'weiss', .0015 if S.art == 'voll' else 0, 0, ['#fff2dc', '#5a3f8a'][(i + j) % 2], bs=1).t((i - 3.5) * q, Y + .006, (j - 3.5) * q)
    O = lambda i, j: ((i - 3.5) * q, Y + .011, (j - 3.5) * q); R = 'TSLDKLST'; W, D = '#fff0d8', '#4a3488'
    fig = [(R[i], i, 7, W) for i in range(8)] + [(R[i], i, 0, D) for i in range(8)] + [('B', i, 6 - (i in (3, 4)), W) for i in range(8)] + [('B', i, 1 + (i in (2, 4)), D) for i in range(8)]
    if S.art == 'q': fig = [f for k, f in enumerate(fig) if not (f[0] == 'B' and f[1] % 2)]
    zug = {('S', 1, 7): .06, ('L', 5, 0): .012, ('B', 4, 5): .004, ('S', 6, 0): .06, ('D', 3, 7): .012}   # Hub der Figuren, die sich rühren
    for art, i, j, c in fig:
        m = figur(art, c); m = m.r(0, 180, 0) if c == W else m; p = O(i, j)
        if (art, i, j) in zug: hub = zug[(art, i, j)]; a.teil(m.t(*p), p, Motion('starr', osc=[14, 5][art != 'S'], osc_c=3 + i % 3, axis=(1, 0, .4), bob=.5 * hub + .006, bob_c=2 + i % 3, ph=(i * .23 + j * .1) % 1))
        elif art == 'K': a.teil(m.t(*p), p, pendelt(4, 2, (0, 0, 1), ph=.5 * (c == W)))
        else: a += m.t(*p)
    for k, (x, z, c) in enumerate(((.305, .20, D), (.302, .13, D), (-.305, -.18, W))): a += figur('B', c).r(90 if k == 1 else 0, 30, 0).t(x, Y - .012 + (.026 if k == 1 else 0), z)
    funken(a, [(.12, Y + .06, .1), (-.14, Y + .05, -.08), (.02, Y + .08, -.16)], .006, '#c8a8ff', 'lila', .22, 2)


# ---------------------------------------------------------------- Harfe
@modell('Harfe', 'Selbstspielende Harfe', 'Möbel', stufen=2, ao=.4, note='Saiten schwingen nacheinander, Noten steigen auf')
def harfe(a):
    a += quader(.56, .05, .34, 'nuss', .012, 0, NUSS).t(-.09, .035, 0) + quader(.48, .06, .27, 'nuss', .012, 0, NUSSH).t(-.09, .085, 0) + (sum((tatze(.05, .034).r(0, x * 90, 0).t(-.09 + x * .23, -.012, z * .12) for x in (-1, 1) for z in (-1, 1)), M()) if nah() else M())
    K = spline([(-.16, .10, 0), (.02, .50, 0), (.20, .90, 0), (.36, 1.24, 0)], 6); a += rohr(K, lambda t: .078 - .030 * t, n_(16, 10, 6), 'nuss', NUSSH, .1); S_ = [(-.30, .10, 0), (-.30, .8, 0), (-.30, 1.55, 0)]; a += rohr(S_, lambda t: .032, n_(16, 10, 6), 'metall', GOLD, 1.0) + sum((dreh(spline([(.032, y - .03), (.052, y), (.032, y + .03)], 3), n_(18, 11, 7), 'metall', GOLD2, 1.0).t(-.30, 0, 0) for y in ((.15, .75, 1.45) if nah() else (.15, 1.45))), M())
    H = spline([(.37, 1.23, 0), (.30, 1.37, 0), (.16, 1.38, 0), (.0, 1.34, 0), (-.16, 1.43, 0), (-.30, 1.58, 0)], 6); a += rohr(H, lambda t: .046 - .008 * np.sin(np.pi * t), n_(14, 9, 6), 'nuss', NUSSH, .1)
    if nah(): a += schnecke(.075, 1.4, .015).sx().t(-.325, 1.66, 0) + kugel(.026, n_(14, 9, 6), 'weiss', '#8ff6ff').stoff('aqua').t(-.33, 1.655, 0) + mond_(.085).t(-.13, 1.60, 0) + dreh(spline([(0, -.03), (.050, 0), (.030, .04), (0, .07)], 3), n_(16, 10, 6), 'metall', GOLD, 1.0).t(.385, 1.30, 0) + sum((stern(.022, .006).t(*(bei(K, t) + a3([0, 0, .080 - .030 * t]))) for t in (.12, .3, .48, .66, .84)), M())
    n = int(je(voll=22, pc=16, q=9, pcf=5, qf=4))
    for i in range(n):
        t = (i + .5) / n; x = -.13 + .43 * t; p = a3([x, np.interp(x, K[:, 0], K[:, 1]) + .04, 0]); e = a3([x - .012, np.interp(-x, -H[:, 0], H[:, 1]) - .02, 0]); m = rohr([p, (p + e) / 2, e], .0024 * (22 / n) ** .5, 4 if S.art == 'voll' else 3 / S.q if nah() else 3, 'metall', '#ffe8a0' if i % 7 else '#8ff6ff', 1.0, zu=False).stoff('atlas' if i % 7 or not nah() else 'aqua')
        a.teil(m, tuple((p + e) / 2), Motion('starr', osc=1.1, osc_c=20 + (i * 7) % 9, axis=(0, 0, 1), ph=(i * .31) % 1)) if S.art == 'voll' or nah() and i % 4 == 0 else a.__iadd__(m)
    noten(a, [(-.02, 1.02, .16), (.16, 1.30, .14), (-.20, 1.35, .10), (.06, 1.66, .08)][:int(je(voll=4, pc=4, q=3))])
def mond_(r): w = np.linspace(-1.25, 1.25, 14); A = np.c_[np.cos(w) * r, np.sin(w) * r]; B_ = np.c_[np.cos(w[::-1] * .92) * r * .80 - r * .18 + .0, np.sin(w[::-1]) * r * .86]; return platte(np.vstack([A, B_[1:-1]]) - [r * .5, 0], .014, .003 if S.art == 'voll' else 0, 'metall', GOLD, 1.0).t(0, 0, -.007).r(0, 0, 24)


# ---------------------------------------------------------------- Teeservice
@modell('Teeservice', 'Schwebendes Teeservice', 'Kleinkram', stufen=2, ao=.12, note='Kanne schwebt und schenkt ein, Tassen wippen, Löffel rührt, Dampf steigt')
def teeservice(a):
    a += dreh([(0, .010), (.225, .010), (.250, .026), (.256, .024), (.232, .002), (0, 0)][::-1], n_(48, 26, 13), 'gold', '#fff4d0', 1.0, hart=40) + (sum((schnecke(.026, 1.3, .006).r(0, 90 * (s > 0) - 90 * (s < 0), 0).t(s * .262, .030, 0) for s in (-1, 1)), M()) if nah() else M()); P = '#f4f0ff'; F = ['#3f78c0', '#c84c74', '#48a066']
    def kanne():
        m = dreh(spline([(.034, 0), (.052, .004), (.076, .044), (.074, .086), (.046, .116), (.038, .122)], je(voll=4, pc=3, q=1)), n_(32, 18, 10), 'weiss', P, .4) + dreh([(.043, .119), (.036, .133), (.012, .142), (0, .143)], n_(24, 14, 8), 'weiss', F[0], .4) + kugel(.010, n_(10, 7, 5), 'metall', GOLD, 1.0).t(0, .150, 0)
        m = m + rohr(spline([(.066, .040, 0), (.104, .056, 0), (.112, .094, 0), (.136, .116, 0)], 5), lambda t: .015 - .008 * t, n_(12, 8, 5), 'weiss', P, .4) + rohr(spline([(-.060, .096, 0), (-.112, .108, 0), (-.112, .044, 0), (-.066, .034, 0)], 6), .0062, n_(9, 6, 4), 'metall', GOLD, 1.0)
        for r, y in ((.0755, .050), (.0725, .088)): m = m + ring(r, y, .0028, GOLD, g=1.0, n=(33, 19, 11))
        if S.art != 'q': m = m + sum((stern(.013, .003).r(0, 0, 0).t(0, .068, .0755).r(0, i * 60 + 30, 0) for i in range(6)), M())
        return m
    k = kanne()
    if nah(): a.teil(k.r(0, 0, -20).t(-.075, .175, -.04), (-.075, .20, -.04), Motion('starr', osc=13, osc_c=2, axis=(0, 0, 1), bob=.014, bob_c=4)); a.teil(rohr([(.066, .235, -.04), (.082, .18, -.03), (.086, .085, -.02)], lambda t: .0042, 5, 'weiss', '#c8741c', zu=False), (.08, .16, -.03), Motion('starr', smin=.1, smax=1.0, s_c=2, ph=.25))
    else: a += k.t(-.075, .06, -.04)
    for i, (x, z) in enumerate(((.092, -.015), (.02, .135), (-.125, .110))[:3]):
        t = dreh(spline([(0, .004), (.016, .004), (.020, .010), (.034, .034), (.038, .052)], je(voll=3, pc=2, q=1)) if S.art != 'q' else [(0, .004), (.02, .008), (.038, .052)], n_(24, 14, 8), 'weiss', P, .4) + dreh([(.038, .052), (.034, .050), (.030, .034), (0, .030)], n_(20, 12, 7), 'weiss', '#fffaf0', .3) + dreh([(0, .042), (.0335, .042)][::-1], n_(18, 11, 7), 'weiss', '#b8641c') + ring(.038, .052, .0018, GOLD, g=1.0, n=(25, 15, 9)) + rohr(spline([(.034, .044, 0), (.056, .044, 0), (.050, .020, 0), (.026, .018, 0)], 4), .0034, n_(7, 5, 4), 'weiss', F[i], .4)
        u = dreh([(0, .002), (.036, .003), (.060, .013), (.058, .015), (.035, .006), (0, .006)], n_(28, 16, 9), 'weiss', F[i], .4); a += u.t(x, .010, z); a.teil(t.r(0, i * 70, 0).t(x, .016, z), (x, .02, z), Motion('starr', osc=4, osc_c=3 + i, axis=(1, 0, .4), bob=.004, bob_c=3 + i, ph=i * .3)) if nah() else a.__iadd__(t.t(x, .016, z))
        if nah(): a.teil(kugel(.011, n_(8, 6, 5), 'weiss', '#fffaf4').t(x, .075, z), (x, .075, z), dampft(.13, 2 + i, 1.8, ph=i * .3))
    if nah():
        l = rohr([(0, 0, 0), (.0, .062, .012)], .0022, 5, 'metall', GOLD, 1.0) + kugel(.008, n_(8, 6, 4), 'metall', GOLD, 1.0).s_(1, 1, .5); a.teil(l.t(.030, .052, .135), (.020, .06, .135), dreht(6, (0, 1, 0))); a += dreh([(0, 0), (.060, .001), (.072, .010), (.069, .012), (.056, .004), (0, .004)], n_(26, 15, 8), 'weiss', F[1], .3).t(-.02, .010, -.150)
        for i in range(int(je(voll=8, pc=7, q=4))): w = i * 2.4; r = .040 * (i > 0); a += dreh([(0, 0), (.019, .001), (.020, .006), (0, .009)], n_(14, 9, 6), 'samt', ['#d8984c', '#8a5030', '#e8b468'][i % 3], mod=lambda t, y: 1 + .06 * np.cos(9 * t)).t(-.02 + np.cos(w) * r, .014 + .008 * (i % 3 == 0) + .008 * (i == 0), -.150 + np.sin(w) * r)
        a += dreh(spline([(0, 0), (.024, .002), (.030, .024), (.022, .040)], 3) if S.art != 'q' else [(0, 0), (.03, .02), (.022, .04)], n_(18, 11, 7), 'weiss', P, .4).t(.150, .010, .085) + sum((quader(.012, .012, .012, 'weiss', 0, 0, '#ffffff', bs=1).r(20 * i, 30 * i, 0).t(.150 + .010 * np.cos(i * 2), .048 + .004 * (i % 2), .085 + .010 * np.sin(i * 2)) for i in range(4)), M())


# ---------------------------------------------------------------- Aquarium
def fisch(l, c, c2, streif=True):
    m = kugel(.5, n_(20, 12, 7), 'weiss', '#ffffff').s_(.42, .70, 1.0); z = m.P[:, 2]; m.C = lin(c) * (.75 + .35 * np.clip(m.N[:, 1] + .3, 0, 1))[:, None]; misch_(m, c2, np.clip(1.6 - np.abs(((z * 5.2 + .7) % 2) - 1) * 4, 0, 1) * (np.abs(z) < .36) if streif else np.clip(-m.P[:, 1] * 5, 0, 1))
    f = lambda P: platte(np.array(P, float), .03, 0, 'weiss', c2).r(0, 90, 0).t(-.015, 0, 0)
    m = m + f([(.42, 0), (.92, .34), (.80, .02), (.92, -.32)]) + f([(-.12, .30), (.30, .28), (.38, .52), (.06, .56)]) + f([(-.02, -.30), (.20, -.48), (.26, -.26)][::-1])
    for s in (-1, 1): m = m + kugel(.085, n_(10, 7, 5), 'weiss', '#ffffff').s_(.5, 1, 1).t(s * .155, .08, .30) + kugel(.052, n_(8, 6, 4), 'weiss', '#141022').s_(.5, 1, 1).t(s * .185, .08, .315)
    return m.s_(l)


@modell('Aquarium', 'Mondaquarium', 'Möbel', stufen=2, ao=.35, note='Bunte Fische kreisen um ein kleines Schloss, Blasen steigen, Wasserpflanzen wiegen sich')
def aquarium(a):
    B, T, H, Y = 1.10, .46, .56, .72; a += quader(1.18, .07, .54, 'nuss', .012, 0, NUSS).t(0, Y - .035, 0) + quader(1.10, .52, .46, 'nuss', .006, 0, '#8a4a2c').t(0, .37, 0) + quader(1.18, .09, .54, 'nuss', .014, 0, NUSS).t(0, .055, 0)
    if nah():
        for s in (-1, 1): a += quader(.48, .42, .022, 'nuss', .008, 0, NUSSH).t(s * .26, .37, .238) + leiste(.40, .010, .010).t(s * .26, .54, .252) + leiste(.40, .010, .010).t(s * .26, .20, .252) + leiste(.010, .34, .010).t(s * .06, .37, .252) + leiste(.010, .34, .010).t(s * .46, .37, .252) + stern(.045, .008).t(s * .26, .37, .250) + niete(.014).t(s * .035, .37, .25)
    for x in (-1, 1):
        for z in (-1, 1): a += rohr([(x * B / 2, Y, z * T / 2), (x * B / 2, Y + H, z * T / 2)], .014, n_(10, 7, 4), 'metall', GOLD, 1.0) + (kugel(.022, n_(12, 8, 5), 'metall', GOLD, 1.0).t(x * B / 2, Y + H + .022, z * T / 2) if nah() else M())
    for y in (Y + .012, Y + H):
        for s in (-1, 1): a += leiste(B, .022, .022).t(0, y, s * T / 2) + leiste(T, .022, .022).r(0, 90, 0).t(s * B / 2, y, 0)
    # Kies, Rückwand als tiefes Wasser, Wasserspiegel
    a += quader(B - .02, .035, T - .02, 'stein', 0, 0, '#e8d0a0', bs=2).t(0, Y + .035, 0); r = flaeche(lambda u, v: np.stack([(u - .5) * (B - .02), Y + .03 + v * (H - .07), -T / 2 + .012 + 0 * u], -1), 3 / qn(), n_(8, 5, 3), 'weiss', '#ffffff', dick=.004); r.C = rampe(['#0c2a5a', '#1c5c98', '#5cc8d8'], np.clip((r.P[:, 1] - Y) / H, 0, 1)); a += r
    w = flaeche(lambda u, v: np.stack([(u - .5) * (B - .03), Y + H - .055 + .004 * np.sin(u * 19) * np.sin(v * 9), (v - .5) * (T - .03)], -1), n_(22, 10, 4), n_(9, 5, 3), 'weiss', '#a8f4ff', dick=.003).stoff('aqua'); a.teil(w, (0, Y + H - .055, 0), Motion('starr', osc=.5, osc_c=4, axis=(0, 0, 1), bob=.002, bob_c=5)) if nah() else a.__iadd__(w)
    if fern(): a += quader(.3, .25, .15, 'stein', 0, 0, '#c8b8e8', bs=1).t(-.2, Y + .17, -.03); return
    # Schlösschen, Koralle, Muschel, Truhe
    X, Z = -.24, -.05
    for x, z, h, r in ((0, 0, .26, .048), (-.10, .02, .17, .036), (.10, .03, .20, .036), (.03, .08, .12, .028)): a += dreh([(r * 1.15, 0), (r, .02), (r * .94, h), (r * 1.18, h + .012), (r * 1.18, h + .030), (0, h + .030)], n_(18, 11, 7), 'stein', '#d8c8f0', laengs=False).t(X + x, Y + .05, Z + z) + dreh([(r * 1.30, h + .028), (0, h + .028 + r * 2.2)], n_(16, 10, 6), 'leder', '#5a78d0').t(X + x, Y + .05, Z + z) + kugel(r * .24, n_(7, 5, 4), 'weiss', '#ffd070').stoff('flamme').t(X + x, Y + .05 + h * .62, Z + z + r * .90)
    g = np.random.default_rng(4)
    for i, (x, z, c) in enumerate(((.22, -.08, '#ff7a90'), (.40, -.10, '#ffb050'), (.05, -.14, '#c878ff'))):
        for k in range(int(je(voll=9, pc=6, q=3))): d = norm(g.normal(0, .5, 3) + [0, 1.1, 0]); a += rohr([(x, Y + .04, z), tuple(a3([x, Y + .04, z]) + d * g.uniform(.10, .17))], lambda t: .011 - .005 * t, n_(7, 5, 3), 'samt', c)
    for i, x in enumerate((-.46, -.40, .10, .33, .47)[:int(je(voll=5, pc=5, q=3))]):
        P = [(x, Y + .05 + .032 * k, -.12 + .05 * (i % 3)) for k in range(int(je(voll=11, pc=8, q=5)))]; n = len(P); s = np.where(np.arange(n) % 2, 1, -1); a.wiege(lb(np.array(P), np.stack([s * 1.0, 0 * s + .8, 0 * s + .2], 1), np.stack([0 * s, 0 * s + .6, 0 * s + 1.0], 1), .075 * (11 / n) ** .5, .020 * (11 / n) ** .6, np.tile(lin(BL[i % 3]), (n, 1)), 'lanze', 1 if S.art == 'voll' else 0) + rohr([P[0], P[-1]], .003, 4 if S.art != 'q' else 3 / S.q, 'weiss', BL[0]), (x, Y + .05, -.1), 6, 3 + i % 2, (.3, 0, 1), ph=i * .2)
    F = [('#ff8a20', '#ffffff', .085, .30, .17, .40, 1, 0), ('#3a78f0', '#ffe050', .070, .20, .27, .32, -1, .3), ('#f0508a', '#ffd0e0', .060, .36, .12, .44, 1, .55), ('#ffd840', '#2a2a40', .050, .26, .36, .36, 1.0, .75), ('#58d0a8', '#ffffff', .045, .14, .20, .42, -1, .1)]
    for i, (c, c2, l, rx, y, _, dr, ph) in enumerate(F[:int(je(voll=5, pc=5, q=4))]):   # Kreisbahn: Drehung um eine Mitte, Fisch schaut in Fahrtrichtung
        ry = min(.17, rx * .62); f = fisch(l, c, c2, i % 2 == 0).r(0, 90 if dr < 0 else -90, 0).t(0, 0, ry); mx = (-.05, .16, 0, .22, -.12)[i]; a.teil(f.t(mx, Y + .06 + y, .02), (mx, Y + .06 + y, .02), Motion('starr', spin=-dr * (2 + i % 2), axis=(0, 1, 0), bob=.018, bob_c=3 + i % 2, ph=ph))
    for i in range(int(je(voll=7, pc=6, q=3))): x = [.30, -.24, .31][i % 3] + .01 * i; a.teil(kugel(.0085 + .003 * (i % 2), n_(8, 6, 4), 'weiss', '#e0ffff').stoff('aqua').t(x, Y + .07, .08), (x, Y + .07, .08), dampft(.40, 3 + i % 2, 1.3, ph=(i * .29) % 1))
    a += LA_truhe().t(.31, Y + .05, .10); a.licht.append((0, Y + .35, .1))
def LA_truhe(): return quader(.10, .045, .065, 'nuss', .004, 0, NUSSH).t(0, .022, 0) + quader(.10, .012, .065, 'nuss', .004, 0, NUSS).r(-48, 0, 0).t(0, .070, -.040) + leiste(.10, .006, .006).t(0, .045, .032) + sum((kugel(.009, n_(7, 5, 4), 'metall', GOLD, 1.0).t(.030 * np.cos(i * 2.4) * (i > 0), .048, .018 * np.sin(i * 2.4)) for i in range(n_i(8, 6, 4))), M())


# ---------------------------------------------------------------- Grammophon
@modell('Grammophon', 'Sternen-Grammophon', 'Möbel', stufen=2, ao=.3, note='Platte dreht sich, Tonarm wippt, Kurbel läuft, Noten schweben aus dem Trichter')
def grammophon(a):
    a += quader(.42, .035, .42, 'nuss', .010, 0, NUSS).t(0, .018, 0) + quader(.37, .13, .37, 'nuss', .010, 0, NUSSH).t(0, .098, 0) + quader(.41, .028, .41, 'nuss', .010, 0, NUSS).t(0, .175, 0)
    if nah(): a += sum((quader(.27, .075, .010, 'schnitz', .003, 0, NUSSH).t(0, .098, .187).r(0, i * 90, 0) + stern(.026, .006).t(0, .098, .192).r(0, i * 90, 0) + rohr([(.182, .04, .182), (.182, .16, .182)], .011, n_(9, 6, 4), 'metall', GOLD, 1.0).r(0, i * 90, 0) for i in range(4)), M())
    pl = dreh([(0, .192), (.165, .192), (.170, .196), (.165, .200), (0, .200)], n_(48, 26, 13), 'weiss', '#2a2438', .6) + (sum((ring(r, .2005, .0014, '#5a4e78', 'weiss', n=(41, 23, 12), z=4) for r in (.075, .095, .115, .135, .152)[:n_i(5, 4, 2)]), M()) if nah() else M()) + dreh([(0, .2025), (.050, .2025), (.050, .200)][::-1], n_(26, 15, 9), 'samt', '#d84868') + (stern(.030, .004).r(-90, 0, 0).t(0, .2025, 0) + quader(.012, .003, .05, 'samt', 0, 0, '#ffd070', bs=1).t(.034, .203, 0) if nah() else M()) + kugel(.007, n_(8, 6, 4), 'metall', GOLD, 1.0).t(0, .207, 0)
    a.teil(pl.t(-.01, 0, .02), (-.01, .2, .02), dreht(6, (0, 1, 0))) if nah() else a.__iadd__(pl.t(-.01, 0, .02))
    # Trichter wie eine Blüte
    P = spline([(.14, .19, -.15), (.15, .34, -.17), (.09, .47, -.17), (-.02, .54, -.10)], 6); a += rohr(P, lambda t: .015 + .010 * t, n_(13, 8, 5), 'metall', GOLD, 1.0); d = norm(a3([-.42, .46, .80])); x = norm(np.cross([0, 1, 0], d)); R = np.stack([x, d, np.cross(x, d)], 1); nb = 9
    mod = lambda t, y: 1 + .085 * np.cos(nb * t) * np.clip(y / .30, 0, 1) ** 1.6; pr = [(.022, 0), (.034, .07), (.062, .16), (.120, .245), (.205, .295), (.250, .300)]; q = int(je(voll=72, pc=36, q=18, pcf=9, qf=9)) / qn(); t_ = dreh(spline(pr, 3) if S.art == 'voll' else pr, q, 'weiss', '#ffffff', .4, mod=mod); i_ = dreh([(r - .004, y + .004) for r, y in (spline(pr, 3) if S.art == 'voll' else pr)], q, 'weiss', '#ffffff', .4, mod=mod, hohl=True)
    t_.C = rampe(['#f0b040', '#c84c74', '#7c3aa0'], np.clip(t_.P[:, 1] / .30, 0, 1)); i_.C = rampe(['#5a2a78', '#c84c8c', '#ffd8a0'], np.clip(np.hypot(i_.P[:, 0], i_.P[:, 2]) / .25, 0, 1) ** 1.3); tr = (t_ + i_).mat(R).t(-.02, .54, -.10); a.teil(tr, (-.02, .54, -.10), pulst(.025, 8)) if nah() else a.__iadd__(tr)
    if nah():
        arm = rohr(spline([(.14, .245, -.14), (.13, .262, -.02), (.085, .255, .075), (.070, .222, .092)], 5), .0072, n_(9, 6, 4), 'metall', '#e8ecf8', 1.0) + dreh([(0, -.012), (.017, -.010), (.017, .010), (0, .012)], n_(14, 9, 6), 'metall', GOLD, 1.0).r(0, 0, 90).t(.070, .222, .094) + kugel(.018, n_(12, 8, 5), 'metall', GOLD, 1.0).t(.14, .245, -.14); a.teil(arm, (.14, .245, -.14), pendelt(1.6, 6, (0, 1, .3)))
        ku = rohr([(.19, .10, .05), (.245, .10, .05), (.245, .16, .05), (.29, .16, .05)], .0065, n_(8, 6, 4), 'metall', GOLD, 1.0) + kugel(.017, n_(11, 7, 5), 'nuss', NUSS).s_(1.4, 1, 1).t(.30, .16, .05); a.teil(ku, (.2, .10, .05), dreht(4, (1, 0, 0)))
    noten(a, [(-.22, .86, .24), (-.34, 1.02, .34), (-.10, 1.06, .30)], s=1.0)


# ---------------------------------------------------------------- Alraunen
@modell('Alraunen', 'Alraunentöpfe', 'Pflanzen', stufen=2, ao=.18, note='Drei Alraunen mit Gesicht strecken sich, gähnen und nicken in ihren Töpfen')
def alraunen(a):
    for i, (x, z, r, h, c, s) in enumerate(((0, .04, .13, .20, '#4a9a9a', 1.0), (.27, -.05, .11, .17, '#c86a4a', .82), (-.26, -.03, .11, .16, '#7c5ab0', .86))):
        T = dreh(spline([(0, 0), (r * .70, 0), (r * .76, .012), (r * .95, h * .80), (r * 1.06, h * .84), (r * 1.06, h), (r * .92, h), (r * .88, h * .90)], je(voll=3, pc=1, q=1), (1, 2, 4, 5, 6)) if S.art in ('voll', 'pc') else [(0, 0), (r * .72, 0), (r * .95, h * .82), (r * 1.06, h * .85), (r * 1.06, h), (r * .9, h)] if nah() else [(0, 0), (r * .7, 0), (r * 1.05, h), (0, h)], n_(34, 18, 10), 'leder', c, .3)
        if nah(): T = T + dreh([(r * .92, h * .90), (0, h * .94)], n_(20, 12, 8), 'erde', '#c8a890', laengs=False) + ring(r * 1.06, h * .92, .005, GOLD, g=1.0, n=(37, 21, 11)) + sum((stern(.018, .004).t(0, h * .46, r * .875).r(0, w * 72 + 36, 0) for w in range(5 if S.art != 'q' else 0)), M())
        a += T.t(x, 0, z); y = h * .92
        # Wurzelkerl: Kopf, Ärmchen, Gesicht, Blätterschopf
        k = kugel(.075 * s, n_(26, 15, 9), 'samt', '#e8b880').s_(1, 1.12, .95).t(0, y + .072 * s, 0); k = faerbe(k, lambda P, N: .84 + .20 * np.sin(P[:, 1] * 210 + 2 * np.sin(np.arctan2(P[:, 2], P[:, 0]) * 3)) * .5 + .12 * np.clip(N[:, 1], 0, 1))
        for q in (-1, 1): k = k + rohr(spline([(q * .062 * s, y + .055 * s, .01), (q * .100 * s, y + .062 * s, .03 * s), (q * .118 * s, y + (.098 + .02 * i) * s, .035 * s)], 4), lambda t: (.017 - .008 * t) * s, n_(9, 6, 4), 'samt', '#d8a068') + (sum((rohr([(q * .118 * s, y + (.095 + .02 * i) * s, .035 * s), (q * (.118 + .016 * w) * s, y + (.122 + .02 * i) * s, .040 * s)], .0036 * s, 4, 'samt', '#d8a068') for w in (-.5, .5, 1.4)), M()) if S.art in ('voll', 'pc') else M())
        for q in (-1, 1): k = k + (rohr([(q * (.026 + .014 * np.cos(t)) * s, y + (.080 - .009 * np.sin(t)) * s, .0705 * s) for t in np.linspace(0, np.pi, 6)], .0035 * s, 4, 'weiss', '#3a2018') if i == 1 else kugel(.0125 * s, n_(11, 7, 5), 'weiss', '#241418', .5).s_(1, 1.25, .55).t(q * .026 * s, y + .082 * s, .0685 * s) + kugel(.0042 * s, 6 if S.art != 'q' else 5, 'weiss', '#ffffff').t(q * .026 * s + .004 * s, y + .088 * s, .0755 * s)) + kugel(.012 * s, n_(8, 6, 4), 'samt', '#f08878').s_(1, .7, .4).t(q * .044 * s, y + .058 * s, .0615 * s)
        k = k + kugel(.0135 * s, n_(11, 7, 5), 'weiss', '#6a2020').s_(1, [.55, 1.2, .4][i], .5).t(0, y + .050 * s, .0705 * s)
        n = int(je(voll=13, pc=9, q=5, pcf=4, qf=3)); w = np.arange(n) * 2.39996; e = np.linspace(.9, .2, n); D = np.stack([np.cos(w) * e, .45 + 1.1 * (1 - e), np.sin(w) * e], 1); k = k + lb(np.stack([np.cos(w) * .010, 0 * w + y + .150 * s, np.sin(w) * .010], 1), D, np.stack([-np.cos(w) * .5, 0 * w + 1.0, -np.sin(w) * .5], 1), np.linspace(.20, .13, n) * s, .075 * s * (13 / n) ** .3, rampe(BL, np.linspace(.2, .9, n)), haeng=.35)
        if nah(): k = k + (kugel(.018 * s, n_(10, 7, 5), 'weiss', '#d8a8ff').stoff('lila').t(0, y + .178 * s, 0) + (sum((kugel(.011 * s, n_(8, 6, 4), 'samt', '#f04858').t(np.cos(w_) * .035 * s, y + .172 * s, np.sin(w_) * .035 * s) for w_ in (0, 2.1, 4.2)), M()) if i == 1 else M()))
        a.teil(k.r(0, [0, -24, 22][i], 0).t(x, 0, z), (x, y, z), Motion('starr', osc=[7, 4, 10][i], osc_c=[3, 1, 5][i], axis=(.35, 0, 1), bob=[.010, .004, .014][i], bob_c=[3, 1, 5][i], smin=.98, smax=1.02, sy=.05, s_c=[3, 1, 5][i], ph=i * .27)) if nah() else a.__iadd__(k.t(x, 0, z))


# ---------------------------------------------------------------- Schaukelstuhl
@modell('Schaukelstuhl', 'Schaukelstuhl mit Strickzeug', 'Möbel', stufen=2, ao=.35, note='Schaukelt sanft, die Nadeln stricken von selbst, das Wollknäuel rollt')
def schaukelstuhl(a):
    m = M(); K = lambda s, t: np.stack([0 * t + s * .27, .045 + .16 * (2 * t - 1) ** 2, -.52 + 1.02 * t], 1)
    for s in (-1, 1):
        t = np.linspace(0, 1, int(je(voll=22, pc=12, q=8, pcf=5, qf=4))); m = m + rohr(K(s, t), .021, n_(10, 7, 4), 'nuss', NUSS); m = m + rohr([(s * .27, .07, .22), (s * .25, .43, .24), (s * .27, .66, .25)], .019, n_(10, 7, 4), 'nuss', NUSSH) + rohr(spline([(s * .27, .06, -.24), (s * .24, .43, -.22), (s * .23, .82, -.30), (s * .22, 1.20, -.40)], 4), lambda t: .021 - .003 * t, n_(10, 7, 4), 'nuss', NUSSH)
        m = m + rohr(spline([(s * .24, .67, -.27), (s * .30, .68, .0), (s * .28, .67, .27), (s * .27, .63, .31)], 4), lambda t: .017 + .008 * np.sin(np.pi * t), n_(10, 7, 4), 'nuss', NUSS) + (kugel(.026, n_(12, 8, 5), 'metall', GOLD, 1.0).t(s * .22, 1.23, -.405) if nah() else M())
    m = m + quader(.52, .035, .50, 'nuss', .010, 0, NUSSH).t(0, .43, .01) + rohr(spline([(-.22, 1.14, -.385), (0, 1.22, -.415), (.22, 1.14, -.385)], 5), .024, n_(10, 7, 4), 'nuss', NUSS) + rohr([(-.23, .62, -.25), (.23, .62, -.25)], .015, n_(8, 6, 4), 'nuss', NUSS)
    n = int(je(voll=7, pc=7, q=5, pcf=1, qf=1)); m = m + sum((rohr(spline([(x, .62, -.25), (x * 1.02, .88, -.31), (x, 1.15 + .03 * (1 - abs(x) / .2), -.40)], 3), .010 if nah() else .10, n_(7, 5, 3), 'nuss', NUSSH) for x in (np.linspace(-.17, .17, n) if n > 1 else [0])), M())
    if nah():
        m = m + mond_(.075).t(0, 1.215, -.395) + f_kissen(.46, .44, .085, '#b8304a').t(0, .452, .02) + f_kissen(.36, .32, .10, '#3f78c0').r(72, 0, 0).t(0, .64, -.165) if S.art != 'q' else m + f_kissen(.46, .44, .085, '#b8304a').t(0, .452, .02)
        # Häkeldecke über der Lehne: bunte Quadrate
        C = ['#e8a03c', '#48a066', '#c84c74', '#3fa0a8', '#f6ecd6']; nx, ny = n_i(5, 5, 3), n_i(7, 6, 4)
        for i in range(nx):
            for j in range(ny): f = lambda u, v, i=i, j=j: decke_((i + u) / nx, (j + v) / ny); m = m + flaeche(f, n_(4, 2, 1), n_(4, 2, 1), 'samt', C[(i * 2 + j * 3) % 5], dick=.010)
        if S.art != 'q': m = m + sum((rohr([tuple(decke_((k + .5) / 14, 1.0)), tuple(decke_((k + .5) / 14, 1.0) - a3([0, .045, 0]))], .0045, 4, 'seil', KORDEL) for k in range(14)), M())
    a.teil(m, (0, .55, 0), pendelt(5, 4, (1, 0, 0))) if nah() else a.__iadd__(m)
    if nah():
        k = kugel(.075, n_(22, 13, 8), 'seil', '#c878d8'); k = k + sum((ring(.0765, 0, .0052, ['#d890e8', '#b060c8'][i % 2], 'seil', n=(25, 15, 9), z=5).r(i * 37, i * 61, i * 20) for i in range(n_i(9, 6, 3))), M()); a.teil(k.t(.42, .075, .22), (.42, .075, .22), Motion('starr', osc=26, osc_c=2, axis=(0, .2, 1))); a += rohr(spline([(.40, .02, .24), (.34, .008, .34), (.20, .008, .30), (.12, .30, .32), (.06, .60, .24)], 5), .0045, 4, 'seil', '#d890e8')
        ma = flaeche(lambda u, v: np.stack([(u - .5) * .16, .60 - .16 * v + .008 * np.sin(u * 9), .27 + .03 * np.sin(v * 3) + .006 * np.sin(u * 15)], -1), n_(12, 7, 4), n_(9, 5, 3), 'seil', '#c878d8', dick=.010)
        a.teil(ma, (0, .60, .27), pendelt(3, 6, (0, 0, 1)))
        for s in (-1, 1): a.teil(rohr([(s * .16, .70, .31), (-s * .02, .595, .27)], .0055, n_(7, 5, 4), 'nuss', EICHE_) + kugel(.012, n_(9, 6, 4), 'metall', GOLD, 1.0).t(s * .165, .703, .312), (0, .60, .27), pendelt(9, 12, (0, .4, 1), ph=.25 * (s > 0)))
def f_kissen(w, d, h, c): m = kugel(1, n_(26, 14, 8), 'samt', c); P = m.P; m.P = np.stack([np.sign(P[:, 0]) * np.abs(P[:, 0]) ** .55 * w / 2, P[:, 1] * h / 2 + h / 2, np.sign(P[:, 2]) * np.abs(P[:, 2]) ** .55 * d / 2], 1); m.N = normalen(m.P, m.F); m.U = uv('samt', m.P[:, 0] + .3, m.P[:, 2] + .3 + m.P[:, 1], .1); return m
def decke_(u, v): x = (np.asarray(u) - .5) * .40; w = np.asarray(v); vorn = w < .28; t = np.where(vorn, (.28 - w) / .28, (w - .28) / .72); return np.stack([x, np.where(vorn, 1.235 - .30 * t, 1.235 - .56 * t) + .02 * np.cos(x * 9) * 1, np.where(vorn, -.375 + .055 * t ** .5 * 1 + .055 * t, -.445 - .025 * t) + .008 * np.sin(x * 40) * t], -1)


# ---------------------------------------------------------------- Standuhr
@modell('Standuhr', 'Mondphasen-Standuhr', 'Möbel', stufen=2, ao=.4, wand=True, note='Pendel schwingt, Zeiger laufen, Mondscheibe wandert, Eulenaugen folgen dem Pendel')
def standuhr(a):
    a += quader(.62, .10, .38, 'nuss', .014, 0, NUSS).t(0, .05, 0) + quader(.54, .36, .32, 'nuss', .010, 0, NUSSH).t(0, .28, 0) + quader(.60, .05, .37, 'nuss', .012, 0, NUSS).t(0, .485, 0) + quader(.60, .06, .37, 'nuss', .012, 0, NUSS).t(0, 1.52, 0) + quader(.56, .56, .33, 'nuss', .010, 0, NUSSH).t(0, 1.83, 0)
    # Kasten mit offener Front
    for s in (-1, 1): a += quader(.05, 1.0, .28, 'nuss', .006, 0, NUSSH).t(s * .195, 1.0, 0) + rohr([(s * .205, .51, .135), (s * .205, 1.49, .135)], .018, n_(12, 8, 5), 'metall', GOLD, 1.0)
    a += quader(.36, 1.0, .02, 'nuss', 0, 0, '#5a3020', bs=1).t(0, 1.0, -.11) + (sum((stern(.014, .003).t((-.12, .10, -.04, .13, -.10, .04)[i], .62 + .14 * i, -.098) for i in range(6 if S.art != 'q' else 3)), M()) if nah() else M())
    D = [(-.33, 2.11), (.33, 2.11), (.26, 2.19), (.13, 2.24), (.06, 2.36), (0, 2.42), (-.06, 2.36), (-.13, 2.24), (-.26, 2.19)]; a += platte(np.array(D), .30, .010 if S.art == 'voll' else 0, 'nuss', NUSS).t(0, 0, -.14) + (mond_(.075).t(.01, 2.30, .165) + sum((dreh([(0, 0), (.022, 0), (.030, .03), (.016, .07), (0, .11)], n_(14, 9, 6), 'metall', GOLD, 1.0).t(s * .28, 2.16, .08) for s in (-1, 1)), M()) + kugel(.030, n_(14, 9, 6), 'metall', GOLD, 1.0).t(0, 2.44, .01) if nah() else M())
    z0 = .167; a += dreh([(0, 0), (.215, 0), (.215, .008), (0, .010)], n_(56, 28, 14), 'weiss', '#fff4dc', .2).r(90, 0, 0).t(0, 1.83, z0) + ring(.218, 0, .013, GOLD, g=1.0, n=(61, 31, 17)).r(90, 0, 0).t(0, 1.83, z0 + .006)
    if nah():
        for i in range(12): w = i * TAU / 12; a += (juwel(.010, .018, 'aqua' if i % 3 == 0 else 'lila', '#8ff6ff' if i % 3 == 0 else '#d8a8ff') if i % 3 == 0 or S.art != 'q' else quader(.012, .03, .006, 'metall', 0, 0, GOLD2, g=1.0, bs=1)).r(0, 0, -np.degrees(w)).t(np.sin(w) * .178, 1.83 + np.cos(w) * .178, z0 + .012)
        q = dreh([(0, 0), (.085, 0), (.085, .004), (0, .005)], n_(34, 18, 10), 'weiss', '#24408c', .3).r(90, 0, 0).t(0, 1.83, z0 + .012) + kugel(.024, n_(14, 9, 6), 'weiss', '#ffeeb0').s_(1, 1, .3).t(.045, 1.83, z0 + .018) + sum((stern(.009, .002, c='#ffe8a0').t(np.cos(w) * .055, 1.83 + np.sin(w) * .055, z0 + .017) for w in (1.4, 2.4, 3.3, 4.3, 5.2)), M()); a.teil(q, (0, 1.83, z0), dreht(-1, (0, 0, 1)))
        a.teil(platte(np.array([(-.007, -.02), (.007, -.02), (.010, .10), (.024, .115), (0, .160), (-.024, .115), (-.010, .10)]), .005, 0, 'metall', '#3a2a58', .8).t(0, 1.83, z0 + .024), (0, 1.83, z0 + .024), dreht(-4, (0, 0, 1))); a.teil(platte(np.array([(-.008, -.015), (.008, -.015), (.012, .06), (.026, .072), (0, .110), (-.026, .072), (-.012, .06)]), .005, 0, 'metall', '#3a2a58', .8).r(0, 0, -60).t(0, 1.83, z0 + .031), (0, 1.83, z0 + .031), dreht(-1, (0, 0, 1))); a += kugel(.012, n_(10, 7, 5), 'metall', GOLD, 1.0).t(0, 1.83, z0 + .038)
        p = rohr([(0, 1.47, .03), (0, .84, .03)], .0065, n_(7, 5, 4), 'metall', GOLD, 1.0) + dreh([(0, -.014), (.080, -.010), (.088, 0), (.080, .010), (0, .014)], n_(40, 22, 12), 'metall', GOLD, 1.0).r(90, 0, 0).t(0, .77, .03) + mond_(.060).t(.012, .77, .050) + (juwel(.012, .018).t(-.035, .775, .046) if S.art != 'q' else M()); a.teil(p, (0, 1.47, .03), pendelt(8, 6, (0, 0, 1)))
        for s in (-1, 1): a.teil(rohr([(s * .115, 1.47, -.03), (s * .115, 1.12 + .08 * s, -.03)], .003, 4, 'metall', GOLD, 1.0) + dreh([(0, 0), (.022, .004), (.022, .15), (0, .154)], n_(16, 10, 6), 'metall', GOLD, 1.0).t(s * .115, .97 + .08 * s, -.03), (s * .115, 1.2, -.03), Motion('starr', bob=.07 * s, bob_c=1))
        a += quader(.40, .22, .010, 'schnitz', .003, 0, NUSSH).t(0, .28, .162) + stern(.055, .010).t(0, .28, .168)
        for s in (-1, 1): a += schnecke(.055, 1.5, .009).sx().t(.19, 2.20, .165) if s > 0 else schnecke(.055, 1.5, .009).t(-.19, 2.20, .165)
        # Eulengesicht unter dem Zifferblatt: Augen wandern
        a += sum((dreh([(0, 0), (.040, 0), (.040, .006), (.030, .010), (0, .010)], n_(24, 14, 8), 'metall', GOLD, 1.0).r(90, 0, 0).t(s * .046, 1.435, .140) + kugel(.027, n_(14, 9, 6), 'weiss', '#fffdf4').s_(1, 1, .4).t(s * .046, 1.435, .152) for s in (-1, 1)), M()) + quader(.24, .10, .02, 'nuss', .004, 0, NUSS).t(0, 1.435, .128) + dreh([(0, 0), (.010, .0), (0, -.03)][::-1], 6, 'metall', GOLD2, 1.0).t(0, 1.425, .158)
        a.teil(sum((kugel(.013, n_(10, 7, 5), 'weiss', '#1c1430', .6).s_(1, 1, .45).t(s * .046, 1.435, .1625) for s in (-1, 1)), M()), (0, 1.52, .16), pendelt(6, 6, (0, 0, 1)))


# ---------------------------------------------------------------- Besen
@modell('Besen', 'Fegender Zauberbesen', 'Kleinkram', stufen=2, ao=.15, note='Fegt von selbst, Staubwölkchen und Funken tanzen, Kehrblech wartet')
def besen(a):
    g = np.random.default_rng(6); st = spline([(0, .30, 0), (.012, .75, .01), (-.010, 1.15, -.01), (.015, 1.52, 0)], 5); m = rohr(st, lambda t: .019 - .005 * t, n_(10, 7, 5), 'eiche', EICHE_) + sum((ring(.034 + .004 * i, .315 - .035 * i, .007, GOLD, g=1.0, n=(21, 13, 8)) for i in range(2)), M()) + (rohr(np.stack([.017 * np.cos(np.linspace(0, 5 * TAU, 44)), np.linspace(.92, 1.05, 44), .017 * np.sin(np.linspace(0, 5 * TAU, 44))], 1), .0035, 4, 'leder', '#b8304a') + stern(.024, .008).t(.015, 1.535, 0) + schleife_().t(0, .335, .040) if S.art in ('voll', 'pc') else M())
    n = int(je(voll=120, pc=52, q=20, pcf=9, qf=7))
    for i in range(n): w = i * 2.39996; r = np.sqrt((i + .5) / n); p = a3([np.cos(w) * r * .026, .34, np.sin(w) * r * .022]); e = a3([np.cos(w) * r * .125 + .05 * r * r, .012 + g.uniform(0, .035), np.sin(w) * r * .062]); m = m + rohr([p, p * .45 + e * .55 + [np.cos(w) * r * .030, .02, 0], e], lambda t: .0042 * (120 / n) ** .5 * (1.1 - .5 * t), 4 if S.art == 'voll' else 3 / qn(), 'seil', ['#e8c070', '#d8a850', '#f4d890', '#c89040'][i % 4], zu=False)
    if S.art == 'q' or not nah(): m = m + dreh([(0, .02), (.10, .02), (.080, .14), (.030, .33), (0, .33)], n_(12, 9, 7), 'seil', '#d8a850').s_(1, 1, .6)
    a.teil(m.r(0, 0, 9), (0, 1.0, 0), Motion('starr', osc=13, osc_c=5, axis=(0, .25, 1), bob=.018, bob_c=10)) if nah() else a.__iadd__(m)
    if nah():
        a += quader(.30, .010, .24, 'metall', .003, 0, '#8ea4d8', g=.8).r(6, 0, 0).t(.46, .020, .02) + sum((quader(.010, .050, .24, 'metall', .003, 0, '#7088c0', g=.8).t(.46 + s * .150, .030, .01) for s in (-1, 1)), M()) + quader(.30, .055, .010, 'metall', .003, 0, '#7088c0', g=.8).t(.46, .034, -.105) + rohr([(.46, .055, -.11), (.46, .13, -.30)], .013, n_(9, 6, 4), 'eiche', EICHE_)
        for i in range(n_i(9, 7, 3)): a += kugel(.012 + .006 * (i % 3), n_(7, 5, 4), 'samt', ['#b8a8a0', '#d8c8b8', '#9a8c8a'][i % 3]).s_(1, .7, 1).t(.38 + .022 * i, .030 + .004 * (i % 2), .02 + .03 * np.sin(i * 2))
        for i, x in enumerate((.16, .22, -.14, .28)[:n_i(4, 4, 2)]): a.teil(kugel(.022, n_(9, 6, 4), 'samt', '#e8dcd0').t(x, .03, .04 * np.sin(i * 3)), (x, .03, .04 * np.sin(i * 3)), dampft(.16, 5, 2.0, ph=i * .27))
        funken(a, [(.05, .10, .08), (-.06, .18, .05), (.12, .16, -.05)], .008, '#ffe8a0', 'flamme', .4, 3)
def schleife_(): return sum((kugel(.022, n_(10, 7, 5), 'samt', '#b8304a').s_(1.1, .7, .4).r(0, 0, s * 18).t(s * .024, 0, 0) for s in (-1, 1)), M()) + kugel(.010, 7, 'samt', '#d84868')


# ---------------------------------------------------------------- Blumenampel
@modell('Blumenampel', 'Hängende Blumenampel', 'Pflanzen', stufen=2, ao=.2, boden=False, note='Ranken mit Blüten hängen herab und schwingen, ein kleines Licht schwebt darin (Aufhängung oben im Ursprung)')
def blumenampel(a):
    H = .62; m = M()
    for i in range(3): w = i * TAU / 3 + .5; m = m + rohr([(0, 0, 0), (np.cos(w) * .155, -H + .02, np.sin(w) * .155)], .0045, n_(6, 5, 3), 'seil', KORDEL)
    m = m + ring(.018, -.01, .005, GOLD, g=1.0, n=(17, 11, 7)).r(90, 0, 0) + dreh(spline([(0, -H - .15), (.045, -H - .14), (.125, -H - .075), (.160, -H + .01), (.170, -H + .02), (.150, -H + .025), (.140, -H + .005)], je(voll=4, pc=2, q=1)) if S.art in ('voll', 'pc') else [(0, -H - .15), (.12, -H - .08), (.17, -H + .02), (.14, -H + .01)], n_(34, 18, 9), 'weiss', '#4a7ac8', .4) + ring(.168, -H + .016, .006, GOLD, g=1.0, n=(37, 21, 11)) + dreh([(.145, -H + .006), (0, -H + .012)], n_(18, 11, 7), 'erde', '#c8a890', laengs=False)
    if nah(): m = m + quaste(.09, .014).t(0, -H - .15, 0) + sum((stern(.020, .004).r(28, 0, 0).t(0, -H - .055, .140).r(0, i * 72, 0) for i in range(5 if S.art != 'q' else 0)), M())
    g = np.random.default_rng(12); n = int(je(voll=34, pc=20, q=10, pcf=9, qf=7)); w = np.arange(n) * 2.39996; D = np.stack([np.cos(w), .35 + g.uniform(0, .9, n), np.sin(w)], 1); m = m + lb(np.stack([np.cos(w) * .07, 0 * w - H + .02, np.sin(w) * .07], 1), D, np.stack([-np.cos(w) * .4, 0 * w + 1, -np.sin(w) * .4], 1), g.uniform(.10, .17, n) * (34 / n) ** .15, .055 * (34 / n) ** .35, rampe(BL, g.uniform(0, 1, n)), haeng=.4)
    F = [('#f0508a', '#ffd0e0'), ('#ffb030', '#fff0a0'), ('#8a68e8', '#e0d0ff')]; nb = n_i(9, 7, 4)
    if nah(): m = m + sum((beid(bluete((np.cos(k * 2.4) * .10, -H + .115 + .02 * (k % 3), np.sin(k * 2.4) * .10), (np.cos(k * 2.4) * .8, 1, np.sin(k * 2.4) * .8), .040, 6, F[k % 3], 'oval', .3, .6, 1, '#ffe070', .24, seed=k, mat='atlas')) for k in range(nb)), M())
    a.teil(m, (0, 0, 0), pendelt(2.5, 2, (1, 0, .4))) if nah() else a.__iadd__(m)
    for i in range(int(je(voll=9, pc=7, q=4, pcf=3, qf=3))):
        w0 = i * TAU / int(je(voll=9, pc=7, q=4, pcf=3, qf=3)); l = .28 + .22 * ((i * .618) % 1); P = spline([(np.cos(w0) * .15, -H + .02, np.sin(w0) * .15), (np.cos(w0) * .20, -H - .02, np.sin(w0) * .20), (np.cos(w0) * .205, -H - l * .5, np.sin(w0) * .205), (np.cos(w0 + .2) * .19, -H - l, np.sin(w0 + .2) * .19)], 5); r = rohr(P, .0032, 4 if S.art != 'q' else 3 / qn(), 'weiss', BL[0]); k = int(je(voll=14, pc=9, q=5, pcf=4, qf=3)); T = np.linspace(.1, 1, k); s = np.where(np.arange(k) % 2, 1, -1); q = np.array([bei(P, t) for t in T]); o = np.stack([np.cos(w0 + s * .9), 0 * T - .5, np.sin(w0 + s * .9)], 1); r = r + lb(q, o, np.stack([0 * T + np.cos(w0) * .5, 0 * T + 1.0, 0 * T + np.sin(w0) * .5], 1), .062 * (14 / k) ** .3, .036 * (14 / k) ** .4, rampe(BL, .3 + .6 * T), haeng=.3)
        if nah() and i % 2 == 0: r = r + beid(bluete(tuple(P[-1]), (np.cos(w0), -.2, np.sin(w0)), .030, 6, F[i % 3], 'oval', .3, .6, 1, '#ffe070', .24, seed=i, mat='atlas'))
        a.wiege(r, tuple(P[0]), 5, 2 + i % 2, (np.sin(w0), 0, -np.cos(w0)), ph=i * .17 % 1)
    if nah(): p = (.0, -H + .24, .0); a.teil(kugel(.016, n_(10, 7, 5), 'weiss', '#c8fff4').stoff('aqua').t(.06, p[1], 0), p, Motion('starr', spin=3, axis=(.2, 1, 0), bob=.04, bob_c=4))

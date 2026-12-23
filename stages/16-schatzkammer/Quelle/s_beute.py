"""Beute: Heil- und Manatrank, vier Schriftrollen nach Seltenheit, Münzen, geflügelter Schlüssel und Seele. Stehen aufrecht (+y), Maßstab 8:1."""
from stabteile import *
from s_holz import aus, ri, kralle
from s_elemente import y3, s3, flocke
from s_anhaenger import glasrippen
RUND = lambda n: range(je(voll=n, pc=n, q=max(3, n // 2)))


def beute(name, titel, farbe, note):
    def d(fn):
        @stab(name, titel, farbe, art='Beute', note=note)
        def _(a): a.nur = ['Idle']; fn(a)
        return fn
    return d


def blasen(a, eltern, R, y0, y1, n, c, takt=2, r=.016):
    """Bläschen steigen an der Glaswand entlang (R = Halbmesser über der Höhe), wachsen und zerplatzen oben."""
    for i in range(je(voll=n, pc=n, q=n // 2)):
        w = i * 2.39996; ph = i / n * 1.7; p0 = ri(w, R(y0), y0)
        def f(p, w=w, ph=ph, p0=p0): q = (p * takt + ph) % 1; y = y0 + (y1 - y0) * q; rr = np.array([R(v) for v in y]) * .985; ww = w + .35 * np.sin(q * 7 + ph * 9); X = np.stack([np.cos(ww) * rr, y, np.sin(ww) * rr], -1) - p0; s = np.clip(np.minimum(q / .12, (1 - q) / .05), 0, 1) * (.45 + .75 * q); return dict(t=X, s=np.maximum(.003, s))
        k = a.kn(f'Blase{i}', p0, eltern, extra={'Idle': f}); a.teil(kugel(r * (.7 + .5 * ((i * 7) % 5) / 4), je(voll=18, pc=14, q=8) / S.q, 'weiss', c).stoff('leucht').t(*p0), k)


def juwel(p, d, r, c, fass=GO, n=8, seed=1):
    """Kleiner gefasster Stein mit schlankem Ring (für Stücke mit vielen Steinen)."""
    return setz(brillant(r, n, c, seed, tief=.12).t(0, r * .16, 0) + me(torus(r * 1.08, r * .20, je(voll=20, pc=14, q=8), je(voll=7, pc=5, q=4), stoff='metall', c=fass), fass), p, d)


def trankleib(prof, c0, c1, n=44, mod=None):
    """Leuchtender Trank im Glas: von unten nach oben heller, mit dunklem Grund."""
    m = dreh(spline(prof, je(voll=7, pc=5, q=2)), n, 'eis', '#ffffff', mod=mod); y = m.P[:, 1]; t = (y - y.min()) / np.ptp(y); m.C = misch(c0, c1, t ** 1.4) * (.86 + .22 * np.sin(np.arctan2(m.P[:, 2], m.P[:, 0]) * 2 + y * 9))[:, None]; return m.stoff('leucht')


def wirbel(R, y0, y1, um, c, b=.09, n=3, ph=0.0):
    """Helle Schlieren, die sich innen am Glas hochwinden."""
    m = M()
    for i in range(je(voll=n, pc=n, q=max(1, n - 1))): P = helix(y0, y1, lambda y: R(y) * 1.012, um, n=je(voll=40, pc=28, q=14), ph=ph + i / n); m = m + lichtband(P, lambda t: b * np.sin(np.pi * np.clip(t, .04, .96)), c, BAND)
    return m


def pfropf(a, y, r, h, c='#c8955c', wachs='#c01c34', stein=None, siegel=True):
    """Korken als eigener Knochen „Korken“, damit er sich im Spiel herausziehen lässt."""
    k = a.kn('Korken', (0, y, 0)); m = gl(dreh(spline([(0, y - h * .42), (r * .86, y - h * .42), (r * .96, y), (r * 1.10, y + h * .10), (r * 1.14, y + h * .44), (r * .98, y + h * .56), (0, y + h * .60)], je(voll=3, pc=2, q=1)), 28, 'moos', c, mod=lambda w, q: 1 + .018 * np.sin(5 * w + q * 60)), 0)
    if siegel:
        t = np.linspace(0, TAU, je(voll=54, pc=36, q=18) + 1)[:-1]; lauf = .30 + .26 * np.maximum(0, np.sin(t * 3 + .6)) ** 2 + .16 * np.maximum(0, np.sin(t * 5 + 2)); P = []
        for q in np.linspace(0, 1, je(voll=7, pc=5, q=3)): P.append(np.stack([np.cos(t) * r * (1.16 + .10 * np.sin(np.pi * q)), y + h * .60 - (lauf * h * 1.0) * q, np.sin(t) * r * (1.16 + .10 * np.sin(np.pi * q))], 1))
        P = np.array(P); from bau import _gitter; nu, nv = P.shape[:2]; P2 = np.concatenate([P, P[:, :1]], 1); F = _gitter(nu, nv + 1); from bau import normalen; F = F[:, ::-1]; Q2 = P2.reshape(-1, 3); fn_ = np.cross(Q2[F[:, 1]] - Q2[F[:, 0]], Q2[F[:, 2]] - Q2[F[:, 0]]); F = F if (fn_ * Q2[F].mean(1) * [1, 0, 1]).sum() > 0 else F[:, ::-1]; Nn = P2 * [1, 0, 1]; Nn = Nn / np.linalg.norm(Nn, axis=-1, keepdims=True); q = M(Q2, Nn.reshape(-1, 3), uv_(P2), None, None, F); m = m + gl(q.f(wachs), .62) + gl(dreh(spline([(0, y + h * .70), (r * .60, y + h * .69), (r * 1.10, y + h * .64), (r * 1.16, y + h * .58)][::-1], je(voll=4, pc=3, q=1)), 28, 'lack', wachs), .62)
    if stein: m = m + stein.t(0, y + h * .66, 0)
    a.teil(m, k); return k


def uv_(P): from bau import uv; Q = P.reshape(-1, 3); return uv('lack', np.arctan2(Q[:, 2], Q[:, 0]) * .1, Q[:, 1])


def herzform(n, s=1.0): t = np.linspace(0, TAU, n + 1)[:-1]; return np.stack([16 * np.sin(t) ** 3, 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)], 1) / 17 * s


@beute('Heiltrank', 'Heiltrank', '#ff3a50', 'Bauchige Flasche mit goldenem Herz, das im Takt pocht. Der Saft wirbelt, Bläschen steigen auf, der Korken lässt sich ziehen.')
def _(a):
    pr = [(0, .085), (.16, .088), (.275, .150), (.335, .270), (.330, .400), (.255, .535), (.150, .630), (.098, .700), (.088, .800), (.088, .935)]; R = rad([(r, y) for r, y in spline([(p[0], p[1], 0) for p in pr], 8)[:, :2]])
    a.teil(trankleib([(0, .10), (.155, .10), (.262, .158), (.320, .272), (.315, .398), (.242, .528), (.135, .622), (0, .640)], '#7a0418', '#ff4a5c'), a.kn('Saft', (0, .10, 0), ruhe=dict(s=[(np.array([.012, .02, .012]), 4, 0)])))
    a.teil(wirbel(rad([(r * .985, y) for r, y in pr[1:7]]), .14, .60, .85, '#ff9a90', .10, 3), a.kn('Wirbel', (0, 0, 0), dreh=((0, 1, 0), .16, .4, .8, 2)))
    a += glasrippen(pr[1:], 12, .0045, '#ffd8dc') + gl(dreh(spline([(.088, .690), (.100, .720), (.092, .80), (.092, .93), (.128, .955), (.136, .985), (.120, 1.010), (.086, 1.010), (.080, .98)], je(voll=5, pc=3, q=1)), 36, 'weiss', '#d8788a'), .80)
    # Fassung: Fuß mit vier Pranken, Bandkreuz, Halsring mit Kordel
    a += me(dreh(spline([(0, .040), (.150, .040), (.200, .055), (.205, .078), (.170, .096), (.160, .112)][::-1] if False else [(0, .040), (.150, .040), (.200, .055), (.205, .078), (.170, .096), (.160, .112)], je(voll=4, pc=3, q=1)), 40, 'metall', GO), GO) + zierband(.050, .086, .204, .200, rand=.010, n=44, wdh=1)
    for i in range(4): w = i * TAU / 4 + TAU / 8; a += kralle(w, .185, .045, .245, .150, .335, dick=.020, c=GO, yb=.09) + me(kugel(.030, 14, 'metall', GO).s_(1.15, .8, 1.15).t(*ri(w, .212, .024)), GO) + sum(me(dorn(kurve([ri(w + e, .222, .030), ri(w + e, .252, .026), ri(w + e, .262, .004)]), .010, .002, 7, 'metall', (GO, GO), 2, rille=0), GO) for e in (-.10, 0, .10))
    a += me(ringe(.700, .100, .012, .016, GO, art='kordel'), GO) + me(ringe(.740, .096, .008, .010, GO), GO) + me(ringe(.948, .108, .008, .010, GO, art='perl'), GO)
    # pochendes Herz vorn und hinten
    H = herzform(je(voll=64, pc=44, q=20), .125); poch = lambda p: dict(s=np.repeat((1 + .16 * np.exp(-((((p * 8) % 1) - .15) / .055) ** 2) + .11 * np.exp(-((((p * 8) % 1) - .38) / .07) ** 2))[:, None], 3, 1))
    for s in (1, -1):
        k = a.kn('Herz' + 'vh'[s < 0], (0, .335, s * .335), extra={'Idle': poch}); f = platte(H * .86, .030, .010, 'kristall', '#ff5468', woelb=.034, unten=False).stoff('leucht') + me(rohr([(x, y, .006) for x, y in H], .0135, je(voll=10, pc=8, q=5) / S.q, 'metall', GO, geschlossen=True), GO) + sum(me(kugel(.011, 12, 'metall', GO).t(H[i, 0] * 1.13, H[i, 1] * 1.12, .004), GO) for i in range(0, len(H), max(1, len(H) // 12))); a.teil(f.r(0, 0 if s > 0 else 180, 0).t(0, .335, s * .330), k)
    a += sum(me(rohr(helix(.335, .335, .338, .17, ph=ph), .0085, 7, 'metall', GO), GO) for ph in (.165 + .0, .665))
    # Schildchen an der Kette
    kt = a.kn('Schild', (.108, .700, .02), ruhe=dict(r=[((0, 0, 1), 7, 2, 0), ((1, 0, 0), 5, 3, .3)])); a.teil(sum(me(torus(.013, .0036, 12, 6, stoff='metall', c=GO).r(90 if i % 2 else 0, 0, 90).t(.112 + .012 * i, .690 - .022 * i, .02 + .010 * i), GO) for i in range(5)) + gl(platte(recht2d(.085, .115, .018), .010, .003, 'eiche', '#c89058').t(.168, .540, .068), .25) + rune('gamma', .050, .0055, '#ff6a70').t(.168, .540, .076) + me(kugel(.009, 8, 'metall', GO).t(.168, .588, .074), GO), kt)
    blasen(a, 'Stab', R, .16, .60, 9, '#ffd0c8'); a.teil(schein((0, .34, 0), .52, '#ff3048', (0, 0, 1)), a.kn('Aura', (0, .34, 0), ruhe=dict(s=[(.10, 4, 0)])))
    pfropf(a, 1.012, .088, .17, wachs='#b81430', stein=me(torus(.030, .008, 20, 7, stoff='metall', c=GO).r(90, 0, 0).t(0, .030, 0), GO))


@beute('Manatrank', 'Manatrank', '#3a8aff', 'Geschliffene Phiole in Silber, der Stöpsel trägt einen Mond. Zwei Sternenringe kreisen um den tiefblauen Trank.')
def _(a):
    n = 8; L = [(0, .060, 0), (.120, .078, 0), (.262, .240, 1), (.285, .345, 0), (.245, .470, 1), (.150, .610, 2), (.098, .700, 2)]; R = rad([(q[0] * .965, q[1]) for q in L[1:]])
    a.teil(facetten([(r * .97, y, v) for r, y, v in L] + [(0, .705, 2)], n, '#0a1c8a', '#5ab4ff', 'eis', seed=4, streu=.14), a.kn('Saft', (0, .06, 0), ruhe=dict(s=[(np.array([.010, .016, .010]), 3, 0)])))
    K = []   # Silberkanten
    for (r0, y0, v0), (r1, y1, v1) in zip(L[1:-1], L[2:]):
        for j in range(n):
            for e in ((v0, v1),): w0 = (j + v0 * .5) * TAU / n; [K.append((ri(w0, r0, y0), ri((j + v1 * .5 + d) * TAU / n, r1, y1))) for d in ((0, -1) if v1 != v0 else (0,))]
    a += gl(sum(rohr([p, q], .0052, je(voll=6, pc=5, q=3) / S.q, 'metall', '#cfe4ff') for p, q in K[:: 1 if S.art != 'q' else 2]), .95)
    a.teil(wirbel(lambda y: R(y) * 1.05, .14, .64, .9, '#9ad8ff', .085, 3, .1), a.kn('Wirbel', (0, 0, 0), dreh=((0, 1, 0), -.14, .4, .8, 2)))
    a += gl(dreh(spline([(.098, .690), (.090, .78), (.090, .915), (.122, .940), (.128, .965), (.112, .985), (.082, .985), (.078, .96)], je(voll=5, pc=3, q=1)), 8, 'weiss', '#6a94d8'), .80) + me(ringe(.690, .102, .012, .014, SI, art='perl'), SI) + me(ringe(.735, .092, .010, .012, SI), SI) + me(ringe(.935, .112, .008, .012, SI), SI)
    # Fuß: dreistufige Silberschale mit Blattkranz
    a += me(dreh(spline([(0, .0), (.165, .0), (.185, .014), (.150, .034), (.075, .052), (.070, .070), (.115, .100), (.150, .135)], je(voll=4, pc=3, q=1)), 40, 'metall', SI), SI) + zierband(.004, .024, .184, .176, SI, rand=.006, n=44) + sum(me(platte([(-.036, 0), (.036, 0), (.044, .060), (0, .135), (-.044, .060)], .010, .003, 'metall', SI, woelb=.012, unten=False).r(-32, 0, 0).t(0, .075, .100).r(0, i * 45, 0), SI) for i in RUND(8)) + sum(auge_stein(ri(i * TAU / 4, .176, .022), ri(i * TAU / 4, 1, .6), .016, ('#0838c0', '#7ac0ff'), SI, 8, i) for i in range(4))
    for i, (r, ax, u, ns) in enumerate([(.40, (0.36, 1, 0), .10, 5), (.345, (-.42, 1, .25), -.15, 4)]):
        k = a.kn(f'Ring{i}', (0, .345, 0), dreh=(ax, u, .4, .9, 2)); w = np.arange(ns) * TAU / ns; m = me(torus(r, .0065, 72, 7, stoff='metall', c=SI), SI) + sum(gl(stern(.034 - .006 * i, .010, 5, '#e8f4ff'), .6).r(-90, 0, 0).stoff('leucht').t(*ri(q, r, 0)) for q in w) + sum(me(kugel(.011, 9, 'metall', SI).t(*ri(q + TAU / ns / 2, r, 0)), SI) for q in w); T_, o = achse((0, .345, 0), ax); m = m.mat(T_); m.P = m.P + o; a.teil(m, k)
    blasen(a, 'Stab', lambda y: R(y) * 1.0, .14, .62, 8, '#d0f0ff'); a.teil(schein((0, .35, 0), .50, '#2a78ff', (0, 0, 1)), a.kn('Aura', (0, .35, 0), ruhe=dict(s=[(.10, 3, 0)])))
    from bau import mond2d; mo = gl(platte(mond2d(.080, .42, je(voll=20, pc=14, q=8)), .022, .008, 'metall', '#f0f6ff', woelb=.008), .95).t(0, .118, 0) + stern(.026, .008, 5, '#a8dcff').stoff('leucht').t(.028, .118, 0) + me(dreh([(0, 0), (.055, 0), (.060, .012), (.020, .030), (.012, .045), (0, .048)], 20, 'metall', SI), SI)
    pfropf(a, .985, .080, .13, c='#8a98b8', siegel=False, stein=mo)


ROLLEN = [('Rolle_0', 'Schriftrolle', '#c8d0dc', 'Einfache Pergamentrolle mit Holzgriffen und Lederband. Sie entrollt sich ein Stück und zeigt ihre Rune.'), ('Rolle_1', 'Seltene Schriftrolle', '#4a9aff', 'Silberne Griffe mit Saphiren, blaues Seidenband.'),
    ('Rolle_2', 'Epische Schriftrolle', '#b060ff', 'Griffe aus Schwarzstahl mit Amethystkrallen, violette Splitter kreisen um das Pergament.'), ('Rolle_3', 'Legendäre Schriftrolle', '#ffc030', 'Ganz in Gold: Sonnenstrahlen, Rubine und schlagende Schwingen. Das Pergament leuchtet von innen.')]


def rolle(a, st):
    """Zwei Walzen, dazwischen das Pergament. Die untere fährt langsam aus und ein, das Pergament zieht mit."""
    me_, c2, pap, tinte, stein = [('eiche', '#8a5a34', '#ecd8a8', '#5ad0ff', None), ('metall', SI, '#f0e4c4', '#3a9aff', ('#0a38c8', '#8ac8ff')), ('metall', '#5a4a70', '#e0cce0', '#b45aff', ('#5a10b8', '#e0a8ff')), ('metall', GO, '#fff0c0', '#ffb020', ('#c00828', '#ff8090'))][st]; metall = me_ == 'metall'; g_ = 1.0 if metall else .30; yo, w = .62, .78; F_ = lambda m: gl(m, g_)
    def walze(y, unten):
        # aufgewickeltes Pergament als Spirale, Griffe an beiden Enden
        r0 = .060; um = je(voll=3.2, pc=2.6, q=1.0); t = np.linspace(0, 1, je(voll=70, pc=36, q=12)); an = t * um * TAU; r = r0 + (.052 if not unten else .046) * t; m = flaeche(lambda u, v: np.stack([(u - .5) * w, np.interp(v, t, np.sin(an) * r), np.interp(v, t, np.cos(an) * r)], -1), 6 / S.q, len(t) / S.q, 'weiss', pap, dick=.004, beid=True); m.C = m.C * misch('#c8a468', '#ffffff', np.clip((np.abs(m.P[:, 0]) / (w / 2)) ** 8 * -1 + 1, 0, 1)); q = M() + m
        for s in (1, -1):
            pr = [(0, .0), (.030, .0), (.085, .012), (.090, .034), (.052, .050), (.034, .075), (.050, .105), (.060, .135), (.046, .165), (.022, .180), (.030, .195), (.020, .212), (0, .216)]; h = F_(dreh(spline(pr, je(voll=5, pc=4, q=1)), 28, me_, c2)); h = h + (me(ringe(.024, .088, .008, .008, c2, art='kordel'), c2) + me(ringe(.052, .050, .006, .008, c2, art='perl'), c2) if metall else sum(gl(ringe(y_, .058, .005, .006, '#5a3418', stoff='eiche'), .3) for y_ in (.126, .142)))
            if stein: h = h + sum(juwel(ri(i * TAU / 6, .056, .134), ri(i * TAU / 6, 1, 0), .017, stein, c2, 7, i) for i in RUND(6)) + juwel((0, .214, 0), (0, 1, 0), .021, stein, c2, 8)
            if st == 2: h = h + sum(gl(dorn(kurve([ri(i * TAU / 5, .070, .030), ri(i * TAU / 5, .118, .075), ri(i * TAU / 5, .098, .150)]), .017, .0015, 8, 'metall', ('#3a2c50', '#9a70d8'), 4, rille=0), 1) for i in range(5))
            if st == 3: h = h + sum(me(platte([(-.020, 0), (.020, 0), (.012, .055), (0, .120 if i % 2 else .080), (-.012, .055)], .009, .003, 'metall', GO).r(58, 0, 0).t(0, .024, .078).r(0, i * 36, 0), GO) for i in RUND(10))
            q = q + h.r(0, 0, -90 * s).t(s * w / 2, 0, 0)
        return q.t(0, y, 0)
    ks = a.kn('Schwebe', (0, 0, 0), ruhe=dict(r=[((0, 0, 1), 4, 2, 0), ((1, 0, 0), 3, 3, .2)])); auszug = lambda p: .5 - .5 * np.cos(TAU * p * 2)
    fahr = lambda p: dict(t=y3(.30 * (1 - auszug(p))), r=[((1, 0, 0), 360 * auszug(p))]); ku = a.kn('Unten', (0, -yo + .10, 0), ks, extra={'Idle': lambda p: dict(t=y3(.34 * (1 - auszug(p))))}); kr = a.kn('Walze', (0, -yo + .10, 0), ku, extra={'Idle': lambda p: dict(r=[((1, 0, 0), -300 * auszug(p))])}); ko = a.kn('Walzeo', (0, yo - .10, 0), ks, extra={'Idle': lambda p: dict(r=[((1, 0, 0), 300 * auszug(p))])})
    a.teil(walze(yo - .10, False), ko); a.teil(walze(-yo + .10, True), kr); y1, y0 = yo - .10, -yo + .10; z0 = .108
    def bogen(u, v): x = (u - .5) * w * (1 - .015 * np.sin(v * 23 + 1) * (np.abs(u - .5) > .42)); y = y0 + (y1 - y0) * v; return np.stack([x, y, z0 - .035 * np.sin(np.pi * v) + .012 * np.sin(u * 7 + v * 5)], -1)
    m = flaeche(bogen, 18 / S.q * (1 if S.art != 'q' else .4), 26 / S.q * (1 if S.art != 'q' else .5), 'weiss', pap, dick=.005, beid=True); rand = np.clip(1.15 - np.abs(m.P[:, 0] / (w / 2)) ** 6 * .55, 0, 1)[:, None]; m.C = m.C * rand * (misch('#e8c890', '#ffffff', np.clip(.6 + .4 * np.sin(m.P[:, 0] * 9 + 2) * np.sin(m.P[:, 1] * 7), 0, 1)))
    ge = ([ks, ku], lambda P: np.stack([np.clip((P[:, 1] - y0) / (y1 - y0), 0, 1), 1 - np.clip((P[:, 1] - y0) / (y1 - y0), 0, 1)], 1))
    # Schrift: Zierrahmen, Runenkreis, Textzeilen; alles leuchtet in der Farbe der Seltenheit
    z = lambda x, y: bogen(x / w + .5, (y - y0) / (y1 - y0))[..., 2]; auf_ = lambda P: np.stack([P[:, 0], P[:, 1], z(P[:, 0], P[:, 1]) + .006], 1); fd = lambda P, r, ge_=False: rohr(auf_(np.asarray(P, float)), r * 1.35, je(voll=5, pc=3, q=3) / S.q, 'weiss', tinte, geschlossen=ge_).stoff('leucht'); t = np.linspace(0, TAU, je(voll=56, pc=40, q=18) + 1)[:-1]; T = M(); s0 = .19
    for r, d in ((s0, .0055), (s0 * .86, .0032)): T = T + fd(np.stack([np.cos(t) * r, np.sin(t) * r + .04], 1), d, True)
    spitz = [3, 4, 6, 8][st]; sch = [1, 1, 1, 3][st]
    for e in range(2 if st else 1): i = np.arange(spitz + 1) * (2 if spitz == 4 and e else 1); wk = np.arange(spitz) * TAU / spitz * sch + np.pi / 2 + e * np.pi / spitz; Pk = np.stack([np.cos(wk) * s0 * .86, np.sin(wk) * s0 * .86 + .04], 1); Pk = np.vstack([Pk, Pk[:1]]); Pk = np.concatenate([Pk[j] + (Pk[j + 1] - Pk[j]) * np.linspace(0, 1, je(voll=8, pc=6, q=3))[:, None] for j in range(len(Pk) - 1)]); T = T + fd(Pk, .0040)
    T = T + rune(['keil', 'gamma', 'raute', 'sanduhr'][st], .13, .0070, tinte).t(0, .04, z(0., .04) + .008)
    gg = np.random.default_rng(st + 3)
    for y in ([.36, .32, -.22, -.26, -.30, -.34] if S.art != 'q' else [.34, -.28]):
        x = -.31
        while x < .29: l = gg.uniform(.03, .09); l = min(l, .31 - x); nn = je(voll=7, pc=4, q=2); xx = np.linspace(x, x + l, nn); T = T + fd(np.stack([xx, y + .006 * np.sin(np.arange(nn) * 2.3 + gg.uniform(0, 6))], 1), .0042); x += l + .022
    if st: T = T + sum(fd([(s * .355, -.40), (s * .355, .40)] if S.art == 'q' else np.stack([np.full(24, s * .355) + s * -.010 * np.sin(np.linspace(0, 24, 24)), np.linspace(-.40, .40, 24)], 1), .0035) for s in (1, -1))
    a.teil(m, ge); a.teil(T, ge)
    # Schmuck je Seltenheit
    if st == 0: kb = a.kn('Band', (.20, yo - .02, .10), ks, ruhe=dict(r=[((0, 0, 1), 12, 3, 0), ((1, 0, 0), 9, 2, .3)])); a.teil(sum(rohr(kurve([(.20, yo - .02, .115), (.20 + s * .05, yo - .13, .150), (.20 + s * .03, yo - .26, .145), (.20 + s * .07, yo - .36, .150)]), .012, 6, 'leder', '#7a4424') for s in (1, -1)) + gl(torus(.026, .012, 14, 7, stoff='leder', c='#8a5028').t(.20, yo - .02, .120).r(0, 0, 0), .2), kb)
    if st in (1, 3):
        for s in (1, -1): kb = a.kette('Band' + 'lr'[s > 0], [(s * .30, yo - .12, .115), (s * .33, yo - .30, .150), (s * .31, yo - .48, .155)], ks, fn=lambda i, s=s: dict(ruhe=dict(r=[((0, 0, 1), 3 + 2 * i, 2, .1 * i + (s > 0) * .4), ((1, 0, 0), 7, 3, .15 * i)]))); q = np.linspace(0, 1, je(voll=18, pc=12, q=5)); P = np.stack([s * (.30 + .035 * np.sin(q * 5)), yo - .12 - .50 * q, .118 + .04 * np.sin(q * 3)], 1); a.entlang(gl(rohr(P, 1.0, stoff='samt', c=['', '#2a62d8', '', '#c02038'][st], quer=np.array([(-.030, 0), (0, .004), (.030, 0), (0, -.004)]), up=(0, 0, 1), runde=False), .35), kb) if True else None; a.teil(me(kugel(.022, je(voll=20, pc=16, q=8) / S.q, 'metall', c2).t(*(P[-1] - A3(0, .016, 0))), c2), kb[-1])
    if st == 2:
        for i in range(je(voll=7, pc=7, q=4)): k = a.kn(f'Splitter{i}', (0, 0, 0), ks, dreh=((.15 * (-1) ** i, 1, .1), .09 + .02 * (i % 3), .3, .6, 1), ruhe=dict(t=[((0, .05, 0), 2, i * .21)])); e = ri(i * 2.4, .60 + .06 * (i % 2), -.42 + .14 * i); a.teil(tropfenstein(.026 + .008 * (i % 2), .13, 6, ('#5a14c0', '#e8b8ff'), i).r(12 * (-1) ** i, 0, 20 * (-1) ** i).t(*e), k)
    if st == 3:
        for s in (1, -1):
            p = A3(s * (w / 2 + .10), yo - .06, -.03); k0 = a.kn('Schwinge' + 'lr'[s > 0], p, ks, ruhe=dict(r=[((0, 1, 0), s * 30, 6, 0), ((0, 0, 1), s * 7, 6, .15)])); k1 = a.kn('Hand' + 'lr'[s > 0], p + A3(s * .16, .10, 0), k0, ruhe=dict(r=[((0, 1, 0), s * 24, 6, -.12)])); q = p + A3(s * .16, .10, 0)
            for i in range(5): e = p + (q - p) * i / 4; a.teil(me(feder(e, (s * (.35 + .15 * i / 4), -1, 0), (0, 0, 1), .24 + .03 * i, .085, ('#e8a030', '#fff0a0'), '#fff4c0', .08, n=je(voll=10, pc=7, q=3), seed=i, schlitz=1), '#ffe0a0') if False else gl(feder(e, (s * (.35 + .15 * i / 4), -1, 0), (0, 0, 1), .24 + .03 * i, .085, ('#e8a030', '#fff0a0'), '#fff4c0', .08, n=je(voll=10, pc=7, q=3), seed=i, schlitz=1), .55), k0)
            for i in range(6): t_ = i / 5; e = q + A3(s * .10 * t_, -.008 * i, 0); a.teil(gl(feder(e, (s * (.50 + .85 * t_), -1 + .75 * t_, 0), (0, 0, 1), .40 - .03 * i, .085, ('#f0b040', '#fff8c8'), '#fff4c0', .08, n=je(voll=12, pc=8, q=3), seed=i + 7, schlitz=2), .55), k1)
            a.teil(me(rohr(kurve([p - A3(s * .03, 0, 0), (p + q) / 2 + A3(0, .03, .006), q]), .021, 8, 'metall', GO), GO), k0); a.teil(me(rohr(kurve([q, q + A3(s * .06, .008, 0), q + A3(s * .11, -.05, 0)]), lambda t: .020 * (1 - .6 * t), 8, 'metall', GO), GO), k1)
    a.teil(schein((0, 0, -.02), .78, ['#9ab8e0', '#2a80ff', '#9a30ff', '#ffb020'][st], (0, 0, 1)), a.kn('Aura', (0, 0, -.02), ks, ruhe=dict(s=[(.08, 3, 0)])))


for _i, (_n, _t, _c, _no) in enumerate(ROLLEN): beute(_n, _t, _c, _no)(lambda a, i=_i: rolle(a, i))


def muenze(r, c='#ffd468', seed=0):
    """Geprägte Münze in der x-y-Ebene: Krone vorn, Stern hinten, Rändel, Perlrand."""
    k = je(voll=52, pc=34, q=16); g = GO; m = me(reif(r * .95, profil(r * .075, r * .13, .3), 60, 'metall', g, fl=True), g).r(90, 0, 0) + sum(me(quader(r * .038, r * .23, r * .055, 'metall', .001, c=GO), GO).t(r * 1.03, 0, 0).r(90, 0, 0).r(0, 0, i * 360 / k) for i in range(k)) + sum(gl(platte(kreis2d(r * .90, 40), .05 * r, 0, 'metall', c, woelb=.09 * r, unten=False), .45).r(0, 0 if s > 0 else 180, 0) for s in (1, -1))
    kr = np.array([(-.042, -.024), (.042, -.024), (.050, .026), (.024, .006), (0, .040), (-.024, .006), (-.050, .026)]) * r / .092
    for s in (1, -1): f = me(platte(kr, r * .10, r * .03, 'metall', g), g).t(0, r * .04, r * .045) if s > 0 else me(stern(r * .52, r * .09, 8, g), g).t(0, 0, r * .06); f = f + sum(me(kugel(r * .045, 7, 'metall', g).t(np.cos(w) * r * .77, np.sin(w) * r * .77, r * .055), g) for w in np.arange(je(voll=30, pc=20, q=8)) * TAU / je(voll=30, pc=20, q=8)); f = f + (sum(brillant(r * .085, 7, (['#c00828', '#ff6080'], ['#0838d0', '#60a0ff'], ['#c00828', '#ff6080'])[i], i).r(90, 0, 0).t(x * r / .092, y * r / .092, r * .15) for i, (x, y) in enumerate([(-.028, -.010), (0, -.008), (.028, -.010)])) if s > 0 and S.art != 'q' else M()); m = m + f.r(0, 0 if s > 0 else 180, 0)
    return m


@beute('Muenzen', 'Münzen', '#ffc83a', 'Eine große Königsmünze, um die drei kleinere tanzen. Alle beidseitig geprägt, mit Rändel und Perlrand.')
def _(a):
    k = a.kn('Gross', (0, 0, 0), dreh=((0, 1, 0), .25, .5, 1, 2), ruhe=dict(r=[((1, 0, 0), 8, 2, 0)], t=[((0, .03, 0), 2, .2)])); a.teil(muenze(.40), k)
    for i in range(3):
        kb = a.kn(f'Bahn{i}', (0, 0, 0), dreh=((.25 * np.cos(i * 2.1), 1, .25 * np.sin(i * 2.1)), .18 + .03 * i, .3, .6, 1)); p = ri(i * TAU / 3, .56 - .04 * i, -.16 + .16 * i); k = a.kn(f'Klein{i}', p, kb, dreh=((.3, 1, .2 * i), .5 + .2 * i, 1, 1, 2)); a.teil(muenze(.155 + .02 * (i % 2), ['#ffd468', '#ffcc50', '#ffdc80'][i]).t(*p), k)
    for i in range(je(voll=6, pc=6, q=3)): w = i * 2.4; p = ri(w, .40 + .12 * (i % 2), -.25 + .11 * i); kk = a.kn(f'Glanz{i}', p, extra={'Idle': lambda q, i=i: dict(s=np.maximum(.003, np.sin(np.pi * np.clip(((q * 3 + i / 6) % 1) * 3, 0, 1)) ** 2), r=[((0, 0, 1), 90 * ((q * 3 + i / 6) % 1))])}); a.teil(stern(.060, .008, 4, '#fff8d8').stoff('leucht').t(*p), kk)
    a.teil(schein((0, 0, 0), .62, '#ffb020', (0, 0, 1)), a.kn('Aura', (0, 0, 0), ruhe=dict(s=[(.10, 3, 0)])))


@beute('Schluessel', 'Goldener Schlüssel', '#ffd040', 'Torschlüssel mit Schwingen: Das Schmuckrad im Griff dreht sich, der Bart trägt glühende Runen, die Flügel halten ihn in der Luft.')
def _(a):
    yk = .62; ks = a.kn('Schwebe', (0, 0, 0), ruhe=dict(r=[((0, 0, 1), 5, 2, 0), ((1, 0, 0), 4, 3, .3)], t=[((0, .05, 0), 6, .1)])); m = M()
    m = m + me(dreh(spline([(.052, -1.02), (.060, -.98), (.048, -.94), (.046, .06), (.050, .16), (.072, .22), (.080, .26), (.060, .30), (.058, .34)], je(voll=4, pc=3, q=1)), 32, 'metall', GO), GO) + zierband(-.42, -.10, .050, .050, rand=.012, n=36, wdh=1) + sum(me(ringe(y, r, .010, .014, GO, art=ar), GO) for y, r, ar in ((-.46, .050, 'perl'), (-.06, .050, 'perl'), (.04, .049, 'rund'), (.25, .080, 'kordel'), (-.96, .056, 'rund'))) + me(kugel(.056, 18, 'metall', GO).s_(1, .7, 1).t(0, -1.03, 0), GO)
    # Bart mit Zinnen und Runen
    bart = [(0, 0), (.30, 0), (.30, .080), (.22, .080), (.22, .125), (.30, .125), (.30, .235), (.24, .235), (.24, .275), (.30, .275), (.30, .36), (.10, .36), (.10, .30), (0, .30)]; m = m + me(platte(bart, .060, .012, 'metall', GO), GO).t(.035, -.92, 0) + sum(rune(n, .085, .0085, '#ff9a20').r(0, 0 if s > 0 else 180, 0).t(x, y, s * .038) for s in (1, -1) for n, x, y in (('raute', .165, -.735), ('keil', .165, -.850)))
    # Griff: drei Ringe, Mittelstein im Strahlenrad
    for x, y, r in ((0, yk + .22, .150), (-.215, yk - .03, .130), (.215, yk - .03, .130)): m = m + me(torus(r, .034, 44, 12, stoff='metall', c=GO).r(90, 0, 0).t(x, y, 0), GO) + me(torus(r * .70, .011, 32, 7, stoff='metall', c=GO).r(90, 0, 0).t(x, y, 0), GO) + sum(me(kugel(.017, 9, 'metall', GO).t(x + np.cos(w) * r * 1.26, y + np.sin(w) * r * 1.26, 0), GO) for w in np.arange(7) * TAU / 9 + np.arctan2(y - yk, x + 1e-9) - 2.1)
    m = m + me(torus(.150, .030, 44, 11, stoff='metall', c=GO).r(90, 0, 0).t(0, yk, 0), GO) + me(dreh(spline([(.050, .32), (.085, .36), (.075, .42), (.045, .46), (.040, .49)], je(voll=4, pc=3, q=1)), 28, 'metall', GO), GO); a.teil(m, ks)
    kr = a.kn('Rad', (0, yk, 0), ks, dreh=((0, 0, 1), .14, .5, 1, 2)); rd = me(sum(platte([(-.014, .055), (.014, .055), (.007, .135), (-.007, .135)], .018, .005, 'metall', GO).r(0, 0, i * 30) for i in RUND(12)), GO) + sum(brillant(.060, 9, ('#0a7a3a', '#8affb0'), 3 + s, tief=.05, hoch=.55).r(90 * s, 0, 0).t(0, 0, s * .010) for s in (1, -1)) + me(torus(.064, .013, 30, 8, stoff='metall', c=GO).r(90, 0, 0), GO); a.teil(rd.t(0, yk, 0), kr)
    for x, y, r, c in ((0, yk + .22, .058, ('#c00828', '#ff8090')), (-.215, yk - .03, .050, ('#0a40d0', '#8ac0ff')), (.215, yk - .03, .050, ('#0a40d0', '#8ac0ff'))): a.teil(sum(brillant(r, 9, c, 4, tief=.05).r(90 * s, 0, 0).t(x, y, 0) for s in (1, -1)) + me(torus(r * 1.08, .010, 24, 7, stoff='metall', c=GO).r(90, 0, 0).t(x, y, 0), GO), ks)
    for s in (1, -1):
        p = A3(s * .075, .27, -.02); q = p + A3(s * .30, .20, 0); k0 = a.kn('Schwinge' + 'lr'[s > 0], p, ks, ruhe=dict(r=[((0, 1, 0), s * 34, 12, 0), ((0, 0, 1), s * 9, 12, .15)])); k1 = a.kn('Hand' + 'lr'[s > 0], q, k0, ruhe=dict(r=[((0, 1, 0), s * 28, 12, -.12)]))
        for i in range(7): t = i / 6; a.teil(gl(feder(p + (q - p) * t, (s * (.30 + .25 * t), -1, 0), (0, 0, 1), .30 + .10 * t, .115, ('#d89028', '#fff0a8'), '#fff4c0', .08, n=je(voll=13, pc=9, q=3), seed=i, schlitz=2), .6), k0)
        for i in range(6): t = i / 5; a.teil(gl(feder(p + (q - p) * t + A3(0, .030, .014), (s * (.30 + .25 * t), -1, 0), (0, 0, 1), .16 + .04 * t, .080, ('#f0b040', '#fff8d0'), '#fff4c0', .05, n=je(voll=9, pc=6, q=2), seed=i + 20, schlitz=0), .7), k0)
        for i in range(8): t = i / 7; e = q + A3(s * .16 * t, -.012 * i, 0); a.teil(gl(feder(e, (s * (.50 + .95 * t), -1 + .95 * t, 0), (0, 0, 1), .62 - .030 * i, .115, ('#e8a030', '#fff8d0'), '#fff4c0', .08, n=je(voll=16, pc=11, q=4), seed=i + 7, schlitz=3), .6), k1)
        a.teil(me(rohr(kurve([p - A3(s * .05, .02, 0), (p + q) / 2 + A3(0, .05, .006), q]), lambda t: .034 - .008 * t, 10, 'metall', GO), GO), k0); a.teil(me(rohr(kurve([q, q + A3(s * .09, .012, 0), q + A3(s * .17, -.07, 0)]), lambda t: .027 * (1 - .6 * t), 9, 'metall', GO), GO), k1)
    a.teil(schein((0, .1, -.02), 1.05, '#ffb828', (0, 0, 1)), a.kn('Aura', (0, .1, -.02), ks, ruhe=dict(s=[(.08, 3, 0)])))


@beute('Seele', 'Seele', '#8affc0', 'Kleiner Geist mit großen Augen, der blinzelt und sich umsieht. Sein Schweif flackert wie eine Flamme.')
def _(a):
    kb = a.kn('Kopf', (0, .10, 0), ruhe=dict(r=[((0, 0, 1), 7, 2, 0), ((0, 1, 0), 22, 1, .2)], s=[(np.array([.03, -.03, .03]), 4, 0)])); kt = a.kette('Schweif', [(0, -.06, 0), (0, -.22, -.03), (0, -.36, -.03), (0, -.48, 0)], kb, fn=lambda i: dict(ruhe=dict(r=[((1, 0, 0), 9 + 5 * i, 4, -.12 * i), ((0, 0, 1), 10 + 6 * i, 3, -.13 * i)])))
    pr = [(0, .42), (.085, .40), (.175, .33), (.225, .22), (.230, .10), (.190, -.03), (.125, -.15), (.070, -.28), (.035, -.40), (.012, -.52), (0, -.58)]; m = dreh(spline(pr, je(voll=9, pc=7, q=3)), 52, 'weiss', '#ffffff', mod=lambda w, y: 1 + .06 * np.clip(-y, 0, 1) * np.sin(3 * w + y * 14)); m.P[:, 2] -= .05 * np.clip(-m.P[:, 1], 0, 1); m.C = misch('#0a9a5a', '#d0ffe4', np.clip((m.P[:, 1] + .5) / .8, 0, 1) ** 1.3); a.entlang(m.stoff('leucht'), [kb] + kt)
    for s in (1, -1):   # Locke, Ärmchen, Augen mit Lidschlag
        k = a.kn('Arm' + 'lr'[s > 0], (s * .20, .03, .05), kb, ruhe=dict(r=[((0, 0, 1), s * 16, 4, 0), ((1, 0, 0), 12, 3, .2)])); m = dorn(kurve([(s * .185, .035, .05), (s * .27, .0, .09), (s * .315, -.07, .12)]), .048, .020, 16, 'weiss', ('#40d890', '#d0ffe4'), 6, rille=0).stoff('leucht') + kugel(.026, je(voll=22, pc=18, q=9) / S.q, 'weiss', '#d0ffe4').stoff('leucht').t(s * .318, -.078, .122); a.teil(m, k)
        bl = lambda p: dict(s=np.stack([1 + 0 * p, 1 - .93 * np.exp(-((((p * 2) % 1) - .30) / .012) ** 2) - .93 * np.exp(-((((p * 2) % 1) - .72) / .012) ** 2), 1 + 0 * p], -1)); k = a.kn('Auge' + 'lr'[s > 0], (s * .085, .155, .20), kb, extra={'Idle': bl}); a.teil(gl(kugel(.046, je(voll=30, pc=24, q=12) / S.q, 'lack', '#0a2a2a').s_(.80, 1.25, .45), .95).r(-6, s * 20, 0).t(s * .085, .155, .203) + sum(kugel(r, je(voll=14, pc=12, q=6) / S.q, 'weiss', '#ffffff').stoff('leucht').t(s * .085 + x + s * .006, .155 + y, .226) for r, x, y in ((.013, -.010, .022), (.007, .012, -.012))), k)
        a.teil(kugel(.026, je(voll=20, pc=16, q=8) / S.q, 'weiss', '#ff9ab8').s_(1.2, .65, .30).stoff('leucht').r(0, s * 34, 0).t(s * .150, .088, .176), kb)
    a.teil(gl(rohr(kurve([(-.030, .098, .222), (-.016, .085, .227), (0, .080, .229), (.016, .085, .227), (.030, .098, .222)]), .0070, 7, 'lack', '#0a3a34'), .5), kb); kl = a.kette('Locke', [(0, .40, 0), (.03, .50, 0), (.10, .55, 0)], kb, fn=lambda i: dict(ruhe=dict(r=[((0, 0, 1), 12 + 6 * i, 4, -.15 * i)]))); a.entlang(dorn(kurve([(0, .385, 0), (.012, .47, 0), (.065, .545, 0), (.125, .530, 0), (.120, .480, 0)]), .060, .006, 16, 'weiss', ('#b0ffd4', '#f0fff8'), 7, rille=0).stoff('leucht'), kl)
    a.teil(flammen((0, .42, -.02), (0, -1, -.10), 1.15, .42, '#5affb0', 3, 0, 3), kt[0]); a.teil(schein((0, .05, -.04), .58, '#40ffa8', (0, 0, 1)), a.kn('Aura', (0, .05, -.04), kb, ruhe=dict(s=[(.12, 3, 0)])))
    for i in range(je(voll=5, pc=5, q=3)): k = a.kn(f'Irr{i}', (0, 0, 0), dreh=((.2 * (-1) ** i, 1, 0), .14 + .03 * i, .3, .6, 1)); p = ri(i * 2.4, .36 + .03 * i, -.20 + .13 * i); a.teil(kugel(.016, je(voll=16, pc=14, q=7) / S.q, 'weiss', '#d8ffec').stoff('leucht').t(*p) + schein(p, .055, '#60ffb0', (0, 0, 1)), k)


@beute('Strahl', 'Lichtsäule', '#ffffff', 'Lichtsäule über wertvoller Beute: gewundene Bänder, ein Runenkreis am Boden und aufsteigende Sterne. Die Farbe kommt aus der Seltenheit.')
def _(a):
    h = 8.0; k0 = a.kn('Saeule', (0, 0, 0), dreh=((0, 1, 0), .05, .1, .2, 1)); nn = je(voll=30, pc=22, q=10)
    for i in range(3): w = i * np.pi / 3; P = np.stack([np.zeros(nn), np.linspace(-.1, h, nn), np.zeros(nn)], 1); a.teil(lichtband(P, lambda t: .42 * (1 - .55 * t), "#4a4a4a", BAND, (1, 0, 0)).r(0, np.degrees(w), 0), k0)
    for j, (r, um, b) in enumerate(((.34, 2.2, .20), (.26, -1.7, .16), (.44, 1.4, .14))):
        k = a.kn(f'Band{j}', (0, 0, 0), dreh=((0, 1, 0), (.12, -.10, .07)[j], .3, .5, 1)); a.teil(sum(lichtband(helix(.0, h * (.92 - .1 * j), lambda y: r * (1 - .06 * y), um, n=je(voll=90, pc=64, q=26), ph=e / 2), lambda t: b * np.sin(np.pi * np.clip(t, .03, .97)), '#7a7a7a', BAND) for e in range(2)), k)
    kr = a.kn('Kreis', (0, .02, 0), dreh=((0, 1, 0), -.06, .2, .4, 1)); t = np.linspace(0, TAU, je(voll=65, pc=49, q=25)); m = M()
    for r, b in ((.86, .030), (.70, .018), (.36, .018)): P = np.stack([np.cos(t) * r, 0 * t + .02, np.sin(t) * r], 1); m = m + lichtband(P, b, '#ffffff', FADEN)
    for i in range(6): p, q = ri(i * TAU / 6, .70, .02), ri((i + 2) * TAU / 6, .70, .02); m = m + lichtband(np.linspace(p, q, 6), .016, '#ffffff', FADEN)
    a.teil(m + schein((0, .01, 0), 1.1, '#ffffff', (0, 1, 0)), kr)
    for i in range(je(voll=9, pc=9, q=5)):
        p = ri(i * 2.4, .20 + .07 * (i % 4), 0); f = lambda q, i=i: (lambda z: dict(t=np.stack([.08 * np.sin(z * 9 + i), 7.0 * z, .08 * np.cos(z * 7 + i)], -1), s=np.maximum(.003, np.sin(np.pi * z) ** .7), r=[((0, 1, 0), 360 * z)]))((q * 2 + i * .618) % 1); a.teil(stern(.055 + .02 * (i % 2), .012, 4, '#ffffff').stoff('leucht').t(*p), a.kn(f'Stern{i}', p, extra={'Idle': f}))

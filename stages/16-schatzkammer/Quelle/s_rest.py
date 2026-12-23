"""Gürtel des Spielers und drei Schutzhüllen (Schild, Nachtschleier, Steinhaut)."""
from stabteile import *
from s_beute import beute, RUND, juwel, muenze
from s_holz import ri
from s_haende import TUCH, ZIER, FUTTER
import bau, gestein
RX, RZ = 1.64, 1.40; HALTER = [22, 48, 74]   # Halbachsen des Gürtels, Winkel der Flaschenhalter (Grad von vorn)


def um(w, y=0.0, d=0.0):   # Punkt auf dem Gürtel; w in Grad von vorn (+z), d = Abstand nach außen
    w, y, d = np.broadcast_arrays(np.radians(np.asarray(w, float)), np.asarray(y, float), np.asarray(d, float)); return np.stack([np.sin(w) * (RX + d), y, np.cos(w) * (RZ + d)], -1)
def anlegen(m, w, y=0.0, d=0.0): return m.r(0, w, 0).t(*um(w, y, d))


@beute('Guertel', 'Magiergürtel', '#ffc040', 'Breiter Ledergürtel mit Sonnenschnalle, sechs Haltern für Tränke, Münzbeutel, Runenbuch am Riemen und zwei wehenden Schärpen in den Farben der Verkleidung.')
def _(a):
    n = je(voll=150, pc=96, q=40); w = np.linspace(0, 360, n + 1)[:-1]
    band = lambda y0, y1, d, dk, st, c, g=.15, **k: gl(flaeche(lambda u, v: um(u * 360, y0 + (y1 - y0) * v, d + .012 * np.sin(np.pi * v)), n / S.q, je(voll=7, pc=5, q=2) / S.q, st, c, dick=dk, beid=True, skal=.25, **k), g)
    a += band(-.20, .20, 0, .035, 'leder', '#6a3c22') + band(-.115, .115, .032, .012, 'leder', '#9a5e34', .2) + sum(me(rohr(um(w, y, .026), .020, je(voll=9, pc=7, q=4) / S.q, 'metall', GO, geschlossen=True), GO) for y in (-.20, .20))
    if S.art != 'q': a += sum(rohr([p, (p + q) / 2 * [1.002, 1, 1.002], q], .0065, 4 / S.q, 'weiss', '#ffe8b8') for y in (-.145, .145) for t in np.arange(0, 360, 2.6 if S.art == 'voll' else 3.6) for p, q in [(um(t, y, .024), um(t + 1.5, y, .024))])
    for t in np.arange(12, 349, 11.0 if S.art != 'q' else 33):
        if min(abs(t - h) for h in [*HALTER, *[360 - h for h in HALTER]]) > 4: a += anlegen(me(kugel(.026, je(voll=12, pc=9, q=5) / S.q, 'metall', GO).s_(1, 1, .6), GO), t, 0, .050)
    # Halter: Lederlasche mit Niete und Ring um den Flaschenhals
    for h in HALTER:
        for s in (1, -1): m = gl(platte(recht2d(.15, .30, .04), .030, .010, 'leder', '#4a2814'), .2).t(0, .02, .050) + me(kugel(.022, 9, 'metall', GO).t(0, .10, .072) + kugel(.022, 9, 'metall', GO).t(0, -.06, .072), GO) + me(torus(.122, .017, je(voll=34, pc=26, q=12), je(voll=9, pc=7, q=4), stoff='metall', c=SI), SI).t(0, .02, .195) + me(rohr([(0, .02, .05), (0, .02, .085)], .022, 8, 'metall', SI), SI); a += anlegen(m, s * h)
    # Schnalle: Sonne mit Stein, Strahlen drehen gegenläufig
    a += anlegen(me(dreh(spline([(0, .030), (.20, .030), (.235, .045), (.25, .030), (.255, .0)], je(voll=5, pc=4, q=2)), je(voll=56, pc=40, q=18) / S.q, 'metall', GO).r(90, 0, 0), GO) + zier_ring(.215, .044) + setz(brillant(.088, 10, ('#c01830', '#ffb0a0'), 3, tief=.10), (0, 0, .070), (0, 0, 1)) + me(torus(.096, .015, 34, 8, stoff='metall', c=GO).r(90, 0, 0).t(0, 0, .065), GO), 0, 0, .035)
    for i, (r0, r1, z, nz, u) in enumerate(((.245, .385, .020, 16, .03), (.245, .330, .034, 8, -.05))):
        p = um(0, 0, .035 + z); k = a.kn(f'Strahl{i}', p, dreh=((0, 0, 1), u, .1, .2, 1)); a.teil(me(sum(platte([(-.026, r0 - .03), (.026, r0 - .03), (.012, (r0 + r1) / 2), (0, r1), (-.012, (r0 + r1) / 2)], .018, .006, 'metall', (GO, SI)[i]).r(0, 0, j * 360 / nz) for j in range(nz)), GO).t(*p), k)
    # Münzbeutel links, Runenbuch rechts, Rollenköcher hinten
    kb = a.kn('Beutel', um(100, -.15, .06), ruhe=dict(r=[((0, 0, 1), 4, 2, 0), ((1, 0, 0), 4, 3, .3)])); p0 = um(100, -.52, .20); b = gl(dreh(spline([(0, -.30), (.17, -.285), (.255, -.17), (.245, -.02), (.165, .10), (.085, .155), (.075, .185), (.150, .260), (.140, .268)], je(voll=6, pc=4, q=2)), je(voll=46, pc=32, q=14) / S.q, 'leder', '#a06a3a', mod=lambda w_, y: 1 + .05 * np.sin(9 * w_ + 2 * y) * np.clip((y + .32) * 4, 0, 1), skal=.3), .12) + gl(torus(.090, .020, 24, 7, stoff='seil', c='#ffffff').t(0, .170, 0), .2) + sum(gl(rohr(kurve([(s * .07, .17, .07), (s * .11, .06, .17), (s * .09, -.08, .27)]), .012, 6, 'seil', '#ffffff'), .2) + me(kugel(.026, 10, 'metall', GO).t(s * .09, -.10, .275), GO) for s in (1, -1)) + me(rohr([(0, .24, 0), (0, .42, -.10)], .020, 7, 'leder', '#4a2814'), '#4a2814') + sum(muenze(.075).r(70 + 13 * i, 25 * i, 0).t(.05 * np.cos(i * 2.1), .25 + .012 * i, .05 * np.sin(i * 2.1)) for i in range(3)); a.teil(b.t(*p0), kb)
    kb = a.kn('Buechlein', um(-100, -.15, .06), ruhe=dict(r=[((0, 0, 1), 5, 2, .4), ((1, 0, 0), 3, 3, .1)])); bw = gl(platte(recht2d(.36, .46, .03), .030, .010, 'leder', '#2a3a7a'), .3); b = bw.kopie().t(0, 0, .055) + bw.kopie().t(0, 0, -.085) + platte(recht2d(.33, .43, .01), .115, .003, 'weiss', '#f0e0b8').t(.008, 0, -.045) + gl(rohr([(-.18, -.23, 0), (-.18, .23, 0)], .072, 12, 'leder', '#2a3a7a'), .3) + rune('raute', .16, .013, '#8ac4ff').t(0, 0, .092) + sum(me(platte([(0, 0), (.10, 0), (0, .10)], .014, .004, 'metall', GO).r(0, 0, w_).t(x, y, .078), GO) for x, y, w_ in ((-.18, -.23, 0), (.18, -.23, 90), (.18, .23, 180), (-.18, .23, 270))) + gl(platte(recht2d(.07, .60, .01), .016, .004, 'leder', '#4a2814'), .2).t(.06, .16, .088) + me(torus(.035, .009, 18, 6, stoff='metall', c=SI).r(90, 0, 0).t(.06, -.02, .10), SI); a.teil(b.r(0, -100, 0).t(*um(-100, -.50, .18)), kb)
    for i, x in enumerate((-.16, .02, .19)): a += (gl(rohr([(x, -.30, 0), (x, .28, 0)], .075, je(voll=20, pc=14, q=8) / S.q, 'leder', '#5a3018'), .2) + gl(rohr([(x, .28, 0), (x, .40 + .05 * i, 0)], .056, 12, 'weiss', '#f0deb0'), .1) + sum(me(torus(.078, .012, 20, 6, stoff='metall', c=GO).t(x, y, 0), GO) for y in (-.27, .0, .26)) + juwel((x, .02, .085), (0, 0, 1), .026, ('#0838c0', '#7ac0ff'), GO, 7, i)).r(0, 180, -14).t(*um(180, -.02, .13))
    # Schärpen: zwei Stoffbahnen an der linken Hüfte, je drei Knochen
    for s, w0, l, c in ((1, 126, 2.0, TUCH), (-1, 137, 1.6, ZIER)):
        P = np.array([um(w0, -.12, .07), um(w0 + 2, -.12 - l * .34, .15), um(w0 + 1, -.12 - l * .68, .17)]); ks = a.kette('Schaerpe' + 'ab'[s < 0], P, fn=lambda i, s=s: dict(ruhe=dict(r=[((1, 0, 0), 5 + 4 * i, 2, .16 * i + .2 * s), ((0, 0, 1), 5 + 3 * i, 3, .13 * i)]))); R = np.radians(w0); q_ = np.array([np.cos(R), 0, -np.sin(R)]); aus = np.array([np.sin(R), 0, np.cos(R)])
        def bahn(u, v, w0=w0, l=l, q_=q_, aus=aus): y = -.10 - l * v; b_ = .17 + .10 * v; x = (u - .5) * 2 * b_; return um(w0 + 0 * v, 0, .075 + .10 * np.sin(v * 2.2)) * [1, 0, 1] + np.stack([0 * u, y + .06 * np.abs(u - .5) * 2 * (v > .97), 0 * u], -1) + q_ * x[..., None] + aus * (.030 * np.sin(u * 14 + v * 3) * (.4 + v))[..., None]
        m = flaeche(bahn, je(voll=26, pc=18, q=7) / S.q, je(voll=36, pc=24, q=9) / S.q, 'samt', c, dick=.014, beid=True, skal=.3); a.entlang(m, ks); t = np.linspace(0, 1, je(voll=14, pc=10, q=5)); sa = bahn(t[None], np.full((1, len(t)), .99))[0]; a.entlang(me(rohr(sa, .020, 7, 'metall', GO), GO) + sum(gl(rohr([p, p - [0, .13, 0]], lambda t: .012 + .008 * t, 6, 'seil', '#ffffff'), .2) for p in sa), ks)
    a.teil(schein(um(0, 0, .14), .26, '#ff6a50', (0, 0, 1)), 'Stab')


def zier_ring(r, z): return sum(me(kugel(.014, je(voll=9, pc=7, q=4) / S.q, 'metall', GO).t(np.cos(w) * r, np.sin(w) * r, z), GO) for w in np.arange(je(voll=26, pc=22, q=10)) * TAU / je(voll=26, pc=22, q=10))


def waben(f):
    """Sechseckgitter auf der Einheitskugel (duale Kanten einer geteilten Zwanzigflächenkugel): Kanten als Punktpaare, Mitten."""
    g = (1 + 5 ** .5) / 2; V = norm(np.array([(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)], float)); T = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]; P = []; F = []
    for a, b, c in T:
        ix = {}
        for i in range(f + 1):
            for j in range(f + 1 - i): ix[i, j] = len(P); P.append(V[a] + (V[b] - V[a]) * i / f + (V[c] - V[a]) * j / f)
        for i in range(f):
            for j in range(f - i):
                F.append((ix[i, j], ix[i + 1, j], ix[i, j + 1]));
                if i + j < f - 1: F.append((ix[i + 1, j], ix[i + 1, j + 1], ix[i, j + 1]))
    P = norm(np.array(P)); _, i, inv = np.unique(np.round(P, 5), axis=0, return_index=True, return_inverse=True); P = P[i]; F = inv.ravel()[np.array(F)]; M_ = norm(P[F].mean(1)); K = {}
    for n, t in enumerate(F):
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): K.setdefault((min(a, b), max(a, b)), []).append(n)
    return [(M_[k[0]], M_[k[1]]) for k in K.values() if len(k) == 2], P
def bogen_(p, q, r, n=3): return norm(p + (q - p) * np.linspace(0, 1, n)[:, None]) * r


@beute('Huelle_Schild', 'Schutzhülle', '#8fe4ff', 'Schild aus leuchtenden Waben mit Runen und zwei kreisenden Bannringen.')
def _(a):
    r = 7.6; K, P = waben(je(voll=4, pc=4, q=3)); k0 = a.kn('Gitter', (0, 0, 0), dreh=((.1, 1, 0), .02, .05, .1, 1)); m = M()
    for p, q in K: x = bogen_(p, q, r, 2); m = m + lichtband(x, .17, '#8fe4ff', FADEN, np.cross(x[1] - x[0], x[0]))
    for i, p in enumerate(P):   # jede dritte Wabe trägt eine Rune
        if i % 5 == 0 and abs(p[1]) < .93: R, _ = achse((0, 0, 0), p); u = norm(np.cross(p, (0, 1, 0))); v = np.cross(u, p); m = m + sum(lichtband(np.array([p * r * .995 + (u * a_[0] + v * a_[1]) * .42, p * r * .995 + (u * b_[0] + v * b_[1]) * .42]), .10, '#c8f4ff', FADEN, np.cross(u * (b_[0] - a_[0]) + v * (b_[1] - a_[1]), p)) for a_, b_ in ([((0, -1), (0, 1)), ((0, 1), (.7, .4)), ((0, .2), (-.7, -.2))], [((-.6, -.8), (0, .9)), ((0, .9), (.6, -.8)), ((-.35, 0), (.35, 0))], [((0, 1), (.7, 0)), ((.7, 0), (0, -1)), ((0, -1), (-.7, 0)), ((-.7, 0), (0, 1))])[i // 5 % 3])
        if i % 3 == 1: m = m + schein(p * r, .85, '#4ab8ff', p)
    a.teil(m, k0); t = np.linspace(0, TAU, je(voll=97, pc=73, q=37))
    for j, (ax, u, b) in enumerate((((.45, 1, .1), .09, .30), ((-.5, 1, .3), -.07, .22))): k = a.kn(f'Bann{j}', (0, 0, 0), dreh=(ax, u, .2, .3, 1)); T_, o = achse((0, 0, 0), ax); a.teil(lichtband(np.stack([np.cos(t) * r * 1.04, 0 * t, np.sin(t) * r * 1.04], 1), b, '#5ab0e0', BAND).mat(T_), k); a.teil(sum(tropfenstein(.16, .62, 6, ('#1a7ad8', '#e8fbff'), e).r(0, 0, 90 * (e % 2)).t(*ri(e * TAU / 6, r * 1.04, 0)) for e in range(0, 6, 1 + j)).mat(T_), k)


@beute('Huelle_Schleier', 'Nachtschleier', '#8a4ae0', 'Violette Nebelbänder winden sich um den Träger, dazwischen treiben Mondsicheln und schwarze Federn.')
def _(a):
    for j in range(je(voll=7, pc=6, q=4)):
        ph = j / 6; r = 5.2 + 1.3 * (j % 3) / 2; k = a.kn(f'Nebel{j}', (0, 0, 0), dreh=((.12 * (-1) ** j, 1, .08), .10 * (-1) ** j * (1 + .2 * j), .2, .3, 1)); y0, y1 = -7.6 + .8 * j, 3.0 + .9 * j; P = helix(y0, y1, lambda y: r * np.sqrt(np.maximum(.12, 1 - ((y + .6) / 8.8) ** 2)), .9 + .1 * j, n=je(voll=60, pc=44, q=22), ph=ph); z = np.linspace(0, 1, len(P)); dr = (.5 + 5.2 * z * (-1) ** j + j)[:, None]; q_ = np.cos(dr) * [0, 1, 0] + np.sin(dr) * norm(P * [1, 0, 1]); a.teil(lichtband(P, lambda t: 2.0 * np.sin(np.pi * np.clip(t, .02, .98)) ** .8, ['#7a3ae8', '#4a2ab8', '#a45aff'][j % 3], BAND, q_), k)
    from bau import mond2d
    for i in range(je(voll=8, pc=8, q=5)):
        k = a.kn(f'Ding{i}', (0, 0, 0), dreh=((.1, 1, .05), .07 + .02 * (i % 3), .2, .3, 1), ruhe=dict(t=[((0, .5, 0), 2, i * .19)])); p = ri(i * 2.4, 5.6 + .5 * (i % 3), -4.6 + 1.25 * i)
        m = gl(platte(mond2d(.42, .42, je(voll=16, pc=12, q=6)), .10, .03, 'metall', '#d8c8ff', woelb=.04), .9) if i % 2 else gl(feder((0, 0, 0), (.3, 1, 0), (0, 0, 1), 1.3, .36, ('#1a1030', '#6a3ac8'), '#a878ff', .05, n=je(voll=16, pc=12, q=5), seed=i, schlitz=2), .5); a.teil(m.r(20, i * 77, 25).t(*p) + schein(p, .9, '#7a3aff', p / np.linalg.norm(p)), k)


@beute('Huelle_Stein', 'Steinhaut', '#d8b070', 'Schwebende Felsplatten mit glühenden Runen kreisen um den Träger, dazwischen kleine Brocken und Staub.')
def _(a):
    for j, (n, y, r, u) in enumerate(((5, -.6, 7.2, .07), (4, 3.4, 6.2, -.05), (4, -4.4, 6.4, -.06))):
        k0 = a.kn(f'Kranz{j}', (0, 0, 0), dreh=((.06 * (-1) ** j, 1, .04), u, .2, .3, 1))
        for i in range(n):
            w = i * TAU / n + j * .5; p = ri(w, r, y + .5 * (-1) ** i); k = a.kn(f'Platte{j}{i}', p, k0, ruhe=dict(r=[((0, 0, 1), 5, 2, i * .23), ((1, 0, 0), 6, 3, i * .17)], t=[((0, .28, 0), 2, i * .31)])); g = np.random.default_rng(j * 10 + i); nk = 9; wi = np.sort(np.arange(nk) * TAU / nk + g.uniform(-.2, .2, nk)); fo = np.stack([np.cos(wi) * g.uniform(.80, 1.1, nk) * 1.05, np.sin(wi) * g.uniform(.80, 1.1, nk) * 1.45], 1)
            m = platte(fo, .42, .13, 'stein', '#a8a49c', woelb=.10, skal=.022) + platte(fo * .62, .10, .05, 'stein', '#5c5a58', woelb=.03, skal=.022).t(0, 0, .40); m.P = m.P + .035 * np.sin(m.P[:, [1, 2, 0]] * 6 + i); m = m + platte(fo * .62, .10, .05, 'stein', '#6a6660', woelb=.03, skal=.022).r(0, 180, 0).t(0, 0, .02); m = m + sum(rohr([(*a_, z_), (*b_, z_)], .055, je(voll=6, pc=5, q=3) / S.q, 'weiss', '#ffc060').stoff('leucht') for a_, b_ in ([((0, -.55), (0, .55)), ((0, .5), (.4, .1)), ((0, .1), (-.4, -.3))], [((-.35, -.5), (0, .55)), ((0, .55), (.35, -.5))], [((0, .6), (.4, 0)), ((.4, 0), (0, -.6)), ((0, -.6), (-.4, 0)), ((-.4, 0), (0, .6))])[(i + j) % 3] for z_ in (.60, -.16)); a.teil(m.r(0, 90 - np.degrees(w), 0).t(*p) + schein(p * 1.09, 1.0, '#ff9a30', p / np.linalg.norm(p)), k)
    for i in range(je(voll=16, pc=14, q=7)): k = a.kn(f'Brocken{i}', (0, 0, 0), dreh=((.1, 1, .1 * (-1) ** i), .09 + .03 * (i % 4), .2, .3, 1), ruhe=dict(t=[((0, .5, 0), 2, i * .37)])); p = ri(i * 2.4, 6.6 + .5 * (i % 3), -5.4 + .75 * i); s_ = .20 + .11 * (i % 3); kr = kristall(s_, s_ * 2, 6, 'aqua', '#b09878', schlank=.9); kr.K[:] = 0; a.teil(platte(kreis2d(s_, 7), s_ * 1.3, s_ * .35, 'stein', '#a8a49c', skal=.03).r(i * 40, i * 70, 0).t(*p), k)

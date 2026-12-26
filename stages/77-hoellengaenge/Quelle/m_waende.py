"""Höllenwand, Lavafenster, Feuerauge, Höllenorgel, Fallgittertor, Lavaspeier und Lavarinne."""
from kern import *
from kern import _strich
from m_ketten import _pfeilerfuss, _kleinschaedel, _auge

GL = 'Wände und Lava'


def _frei(P, rand=.0):
    """Schneidet eine Bogenöffnung (Zug P) aus den Reihen von zellen()."""
    F = bogenflaeche(P).buffer(-rand)
    def frei(a, e, y0, y1):
        s = F.intersection(sg.LineString([(-50, (y0 + y1) / 2), (50, (y0 + y1) / 2)]))
        if s.is_empty: return [(a, e, y0, y1)]
        l, _, r, _ = s.bounds; return [(A, E, y0, y1) for A, E in ((a, min(e, l)), (max(a, r), e)) if E - A > .05]
    return frei


def _pilaster(x, h, b, t, seed, a, y0=0.):
    """Wandpfeiler aus Basaltsäulen mit Eisenbändern, Fuß und Dornenkrone."""
    n = je(voll=3, pc=3, q=2, pcf=1, qf=1); m = M(); g = rng(seed)
    for i in range(n): m = m + saeule(h - .9 - y0, b / n * (.62 if n > 1 else .56), 6, seed + i, y0=y0 + .2, fein=.55, fuss=0, fugen=pc_()).t(x + b * ((i + .5) / n - .5), 0, t * (.52 if i % 2 else .40))
    Q = rechteck(b, t); m = m + leiste(Q, [(.12, y0 - .1), (.12, y0 + .34), (.02, y0 + .50), (.02, y0 + .92), (-.10, y0 + 1.02)], 'stein', SAND[1], deckel=SAND[2]).t(x, 0, t / 2) + leiste(Q, [(-.10, h - 1.25), (.04, h - 1.02), (.04, h - .82), (.16, h - .60), (.16, h - .30), (.08, h - .22), (.08, h)], 'stein', SAND[2], deckel=SAND[1]).t(x, 0, t / 2)
    if nah():
        for y in (h * .36, h * .62): m = m + leiste(Q, [(.0, y), (.07, y + .03), (.07, y + .31), (.0, y + .34)], 'eisen', FE, .5).stoff('glanz').t(x, 0, t / 2) + goldband(Q, y + .03, .05, .085).t(x, 0, t / 2) + goldband(Q, y + .26, .05, .085).t(x, 0, t / 2) + edelglut(.22, .22, .07).t(x, y + .17, t + .06)
        m = m + summe(dorn(.62, .20, .15, FE, True, .30).r(24, 0, 0).t(x + s * b * .30, h - .46, t + .10) for s in (-1, 1)) + goldband(Q, h - .52, .10, .175).t(x, 0, t / 2)
    return m


B, H_ = 5.6, 9.6
def _feld(a, seed, P, tief=.62, fuss=1.0):
    """Wandfeld 5,6 × 9,6 m: Quader mit Bogenöffnung P, zwei halbe Pfeiler am Rand, Sockel und Gesims mit Dornen."""
    z = .20; FL = sg.Polygon([(-B / 2, 0), (B / 2, 0), (B / 2, H_), (-B / 2, H_)]).difference(bogenflaeche(P)); a += platte_(FL, .02, KERN if nah() else FUGE, 'stein', None, 'v').t(0, 0, z - .01)
    a += kissen(zellen(B - .9, H_ - .9 - fuss, 10, .92, seed, lambda a_, e, y0, y1: _frei(P)(a_, e, y0 + fuss, y1 + fuss) and [(l, r, y0, y1) for l, r, _, _ in _frei(P)(a_, e, y0 + fuss, y1 + fuss)]), 0, .10, seed + 1, SAND, .06).t(0, fuss, z)
    for s in (-1, 1): a += _pilaster(s * (B / 2 - .36), H_, .72, tief, seed * 3 + (s > 0) * 7, a)
    x = B - 1.44; a += leiste(rechteck(x + .2, z * 2), [(.22, -.1), (.22, .44), (.10, .60), (.10, fuss - .10), (0, fuss)], 'stein', SAND[1], deckel=SAND[2]).t(0, 0, 0); a += leiste(rechteck(x + .2, z * 2), [(0, H_ - 1.05), (.12, H_ - .92), (.12, H_ - .72), (.30, H_ - .50), (.30, H_ - .24), (.18, H_ - .16), (.18, H_)], 'stein', SAND[2], deckel=SAND[1])
    if nah(): a += goldband(rechteck(x + .2, z * 2), H_ - .42, .11, .315) + goldband(rechteck(x + .2, z * 2), .70, .07, .115) + summe(dorn(.40, .15, .12, FE, False, .35).r(150, 0, 0).t(-x / 2 + x * (i + .5) / (k := je(voll=7, pc=7, q=4)), H_ - .86, z + .16) for i in range(je(voll=7, pc=7, q=4)))


def _bogenrahmen(P, z=.20, tief=.0):
    """Gewände aus Stein mit Eisenkante und Goldfaden um eine Bogenöffnung."""
    m = rahmen(P, [(-.06, z - .30 - tief), (-.06, z + .16), (.02, z + .26), (.26, z + .26), (.34, z + .16), (.34, z)] if nah() else [(-.06, z - .30), (-.06, z + .26), (.34, z + .26), (.34, z)], 'stein', SAND[2], enden=False)
    if nah(): m = m + rahmen(P, [(.08, z + .25), (.10, z + .31), (.18, z + .31), (.20, z + .25)], 'eisen', FE, .5, enden=False).stoff('glanz') + (rahmen(P, [(.125, z + .305), (.14, z + .325), (.155, z + .305)], 'metall', AU, 1., enden=False).stoff('glanz') if pc_() else M())
    return m


@modell('Hoellenwand', 'Höllenwand', GL, stufen=2, ao=.55, boden=False, note='Wandfeld aus Basaltquadern: Blendbogen mit gehörntem Riesenschädel über gekreuzten Speeren, Dornengesims, glühende Risse. Rückseite z = 0, 5,6 m breit, 9,6 m hoch, 1,2 m tief; reiht sich lückenlos.')
def hoellenwand(a):
    P = spitzbogen(1.45, 7.2, 4.6, je(voll=8, pc=6, q=4, pcf=3, qf=2)); P = P + [0, 0]; P[:, 1] = np.where(P[:, 1] == 0, 1.55, P[:, 1]); a.fest = a.fest; _feld(a, 21, P); a += _bogenrahmen(P)
    a += platte_(bogenflaeche(P), .02, '#4a3f45', 'stein', None, 'v', .35).t(0, 0, .02) if nah() else platte_(bogenflaeche(P), .02, '#33292e', 'stein', None, 'v').t(0, 0, .02)
    if fern(): a += kasten_(3.0, .10, .60, SAND[1], 1., SAND[2]).t(0, 1.48, .30) + kasten_(2.9, .26, 1.3, SAND[0], 1., SAND[1]).t(0, 2.68, .70)
    for w in (32, -32):
        k = rohr([(0, -2.35, 0), (0, 2.35, 0)], .055, voll_(je(voll=12, pc=8, q=5, pcf=4, qf=3)), 'eiche', '#5a3a2c', .1, skal=.5) + zacke((0, 2.25, 0), (0, 3.15, 0), .17, 4, 5, FEH, 'eisen', 'glanz', flach=.35, ringe=je(voll=4, pc=2, q=1, pcf=1, qf=1), knick=0) + (dreh([(.06, 2.15), (.11, 2.2), (.06, 2.26)], voll_(je(voll=16, pc=10, q=6)), 'metall', AU, 1.).stoff('glanz') if nah() else M()); a += k.s_(1, .86, 1).r(0, 0, w).t(0, 3.95, .24 + .05 * (w > 0))
    a += _kleinschaedel(4.4, False).r(-4, 0, 0).t(0, 2.95, .62) + summe(horn([(s * .46, 4.62, .62), (s * .98, 4.98, .52), (s * 1.42, 4.72, .74), (s * 1.44, 4.05, 1.10), (s * 1.12, 3.72, 1.42)], .27, HORN, voll_(je(voll=16, pc=11, q=7, pcf=4, qf=4)), ringe=.09, seg=je(voll=7, pc=5, q=3, pcf=2, qf=2)) for s in (-1, 1))
    if nah():
        a += leiste(rechteck(2.4, 1.2), [(-.25, 2.50), (.12, 2.74), (.16, 2.90), (.06, 2.98)], 'stein', SAND[2], deckel=SAND[1]).t(0, 0, .60) + goldband(rechteck(2.4, 1.2), 2.77, .07, .145).t(0, 0, .60) + summe(_strich(np.array(z, float) * [.13, .20], .05, MITT).t(x, 2.12, .045) for x, r in ((-.72, 0), (0, 3), (.72, 4)) for z in RUNEN[r])
        f = a.fest; a += risse_auf(f, (0, 0, 1), [[(-1.95, 1.2), (-2.05, 2.3), (-1.75, 3.4), (-1.95, 4.6), (-1.80, 5.5)], [(1.85, 8.3), (1.7, 7.5), (1.95, 6.7), (1.8, 5.8)]], .11, 9, .016, .14)
    a.licht.append((0, 3.9, 1.5))


@modell('Lavafenster', 'Lavafenster', GL, stufen=2, ao=.55, boden=False, note='Wandfeld mit hohem Spitzbogenfenster: Dahinter fließt Lava herab, davor Maßwerk aus schwarzem Eisen, über die Fensterbank laufen Lavatropfen. Gleiche Maße wie die Höllenwand (5,6 × 9,6 m), leuchtet weit in den Gang.')
def lavafenster(a):
    P = spitzbogen(1.45, 8.0, 4.9, je(voll=8, pc=6, q=4, pcf=3, qf=2)); P[:, 1] = np.where(P[:, 1] == 0, 1.75, P[:, 1]); _feld(a, 31, P); a += _bogenrahmen(P); a += lavaflaeche(bogenflaeche(P), .0, .725)
    # Fensterbank und Lava, die darüber läuft
    a += leiste(rechteck(3.5, .7), [(.0, 1.36), (.14, 1.48), (.14, 1.66), (.02, 1.76)], 'stein', SAND[2], deckel=SAND[1]).t(0, 0, .30) + (goldband(rechteck(3.5, .7), 1.53, .08, .145).t(0, 0, .30) if nah() else M())
    if nah():
        for i, (x, l, r) in enumerate(((-.98, .95, .13), (-.30, .45, .10), (.42, 1.25, .16), (1.05, .60, .11))[:je(voll=4, pc=4, q=3)]):
            m = rohr(spline([(x, 1.80, .30), (x, 1.80, .66), (x, 1.66, .82), (x, 1.66 - l * .5, .82), (x, 1.66 - l, .80)], je(voll=6, pc=4, q=2)), lambda t, r=r: r * (.9 + .5 * max(0, t - .75) * 4 * (t < .97)), voll_(je(voll=12, pc=8, q=5)), 'lava', None, 0, skal=.3); a += m.stoff('lava'); q = (x, 1.60 - l, .80); a.teil(kugel(r * .72, voll_(je(voll=12, pc=8, q=5)), 'weiss', MITT, sy=1.4).stoff('gluehen').t(*q), q, Motion('tropfen', bob=(1.6 - l) / 2, bob_c=5 + i * 2, smax=1., smin=.6, ph=i * .27))
    # Maßwerk
    e = lambda A, b=.075: rohr(np.array([(x, y, .24) for x, y in A]), b, voll_(je(voll=10, pc=7, q=4, pcf=3, qf=3)), 'eisen', FE, .55, zu=False).stoff('glanz'); n = je(voll=10, pc=7, q=4, pcf=3, qf=2)
    a += e([(0, 1.7), (0, 6.2)], .085) + e([(-.73, 1.7), (-.73, 5.0)], .06) + e([(.73, 1.7), (.73, 5.0)], .06) + e([(-1.45, 3.35), (1.45, 3.35)], .07)
    for s in (-1, 1): Z = spitzbogen(.70, 6.0, 4.9, n) + [s * .73, 0]; Z = Z[(Z[:, 1] > 1)]; a += e(Z, .065)
    t = np.linspace(0, TAU, je(voll=33, pc=21, q=11, pcf=7, qf=6)); a += rohr(np.stack([np.cos(t) * .52, 6.72 + np.sin(t) * .52, 0 * t + .24], 1), .075, voll_(je(voll=10, pc=7, q=4, pcf=3, qf=3)), 'eisen', FE, .55, geschlossen=True).stoff('glanz')
    if nah():
        a += _auge(.36).t(0, 6.72, .22); a += summe(e([(np.cos(w) * .36, 6.72 + np.sin(w) * .36), (np.cos(w) * .52, 6.72 + np.sin(w) * .52)], .04) for w in np.arange(6) * TAU / 6 + .5); a += summe(dorn(.34, .15, .12, FE, True, 0).r(90, 0, 0).t(x, y, .30) for x in (-.73, 0, .73) for y in (3.35,)) + summe(dorn(.42, .13, .10, FE, False, 0).t(x, 1.72, .24) for x in (-1.1, -.37, .37, 1.1))
        funken(a, 0, 3.0, .7, 3.4, 5, .018, 1.0, 14, 4)
    a.licht.append((0, 4.2, 1.8)); a.licht.append((0, 2.0, 1.6)); a.licht.append((0, 6.6, 1.6))


@modell('Feuerauge', 'Feuerauge', GL, stufen=2, ao=.5, boden=False, note='Riesiges Drachenauge in der Wand: geschuppte Lider in einem Ring aus Basaltkeilen, die Iris glüht, der Blick wandert langsam durch den Gang. Rückseite z = 0, 4,9 m Durchmesser, Mitte im Ursprung (bei 4 bis 7 m Höhe aufhängen).')
def feuerauge(a):
    n = je(voll=18, pc=18, q=14, pcf=11, qf=10); R0, R1 = 1.72, 2.36
    from m_drache import keil
    for i in range(n): dw = 360 / n; a += keil(R0, R1 * (1 if i % 2 else .95), dw, .62 if i % 2 else .52, 50 + i, SAND[i % 4]).r(0, 0, i * dw).t(0, 0, .22)
    vo = voll_(je(voll=56, pc=36, q=20, pcf=10, qf=8)); a += dreh([(1.62, .30), (1.68, .50), (1.80, .60), (1.92, .56), (1.94, .46)], vo, 'eisen', FE, .5, hart=30, laengs=False, skal=.2).stoff('glanz').r(90, 0, 0)
    if nah(): a += dreh([(1.72, .575), (1.80, .625), (1.87, .585)], vo, 'metall', AU, 1., hart=60, laengs=False).stoff('glanz').r(90, 0, 0)
    a += dreh([(1.75, .06), (0, .06)], voll_(je(voll=24, pc=16, q=10, pcf=8, qf=6)), 'stein', '#241a1c', laengs=False).r(90, 0, 0)
    # Lider: von der Mandellinie zum Ring
    nu, nv = je(voll=40, pc=26, q=13, pcf=8, qf=6), je(voll=12, pc=8, q=4, pcf=2, qf=2)
    for s in (1, -1):
        u, v = np.meshgrid(np.linspace(-1, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing='ij'); xi = u * 1.42; yi = s * (.80 if s > 0 else .66) * np.clip(1 - np.abs(u) ** 2.2, 0, 1) ** .9 - .10 * u * 0; zi = .50 + .62 * np.sqrt(np.clip(1 - (xi / 1.75) ** 2 - (yi / 1.75) ** 2, 0, 1)); w = np.pi / 2 - u * np.pi / 2; xa, ya = np.cos(w) * 1.72, s * np.sin(w) * 1.72; za = .42
        t = v ** .8; x = xi + (xa - xi) * t; y = yi + (ya - yi) * t; z = zi + (za - zi) * t + .22 * np.sin(np.pi * t) * (1 - np.abs(u) ** 3) + .055 * np.abs(np.sin(t * 9 + u * u * 2.5)) * (1 - t) * (nah()) + .10 * np.exp(-(v / .10) ** 2)
        P = np.stack([x, y, z], -1).reshape(-1, 3); F = gitter(nu + 1, nv + 1); N = normalen(P, F); N *= np.sign(N[:, 2].sum()) or 1; C = rampe(('#5a1a14', '#7c2a1e', '#a04a34', '#c88458'), np.clip(.95 - .85 * v.ravel() ** .5 + .28 * rauschen(P, 2.6, 3, 3), 0, 1)); a += richten(netz(P, N, bahnuv('schuppe', P[:, 0] * .16, P[:, 1] * 1.4 + 9, 1.), F, C, 'glanz'))
        for i in range(k := je(voll=7, pc=7, q=5, pcf=0, qf=0)):   # Hornkamm auf dem Lid
            f = -1 + 2 * (i + .5) / k; w_ = np.pi / 2 - f * np.pi / 2 * .86; p = A3(np.cos(w_) * 1.30, s * np.sin(w_) * 1.36, .86 - .22 * abs(f)); d = norm(A3(np.cos(w_), s * np.sin(w_), .95)); l = (.52 if s > 0 else .34) * (1 - .35 * abs(f)); a += horn([p - d * .08, p + d * l * .5, p + d * l + [0, s * .10, 0]], .095, HORN, voll_(je(voll=12, pc=8, q=5)), seg=je(voll=5, pc=3, q=2))
    # Augapfel, wandert
    a += kugel(1.46, voll_(je(voll=30, pc=20, q=12, pcf=7, qf=6)), 'weiss', '#b8340a').s_(1, 1, .50).stoff('gluehen').t(0, 0, .10)
    m = _auge(1.32).s_(1, 1, 1.35).t(0, 0, .20); a.teil(m, (0, .04, -.30), Gleichtakt('starr', osc=11, osc_c=1, axis=(.12, 1, 0))) if nah() else a.__iadd__(m)
    if nah(): a += summe(klaue(.30, FE).r(-90, 0, 0).t(0, 2.42, .48).r(0, 0, w) for w in (45, 135, 225, 315)); f = a.fest
    a.licht.append((0, 0, 1.9))


@modell('Hoellenorgel', 'Höllenorgel', GL, stufen=2, ao=.55, note='Orgel aus Eisen, Gold und Basalt: Die Knochentasten spielen von allein, aus fünf Pfeifen schlagen Flammen, obenauf ein gekrönter Drachenkopf. 6,6 × 2,9 m, 8,9 m hoch, Rückseite z = −1,2.')
def hoellenorgel(a):
    a += block(5.4, 2.0, 1.7, 3, .95, 61, SAND, .07).t(0, .30, -.15) + leiste(rechteck(5.4, 1.7), [(.22, -.2), (.22, .22), (.06, .36), (-.04, .36)], 'stein', SAND[1], deckel=SAND[1]).t(0, 0, -.15) + leiste(rechteck(5.4, 1.7), [(-.05, 2.26), (.12, 2.36), (.16, 2.58), (.02, 2.70)], 'stein', SAND[2], deckel=SAND[2]).t(0, 0, -.15)
    if nah(): a += goldband(rechteck(5.4, 1.7), 2.42, .10, .15).t(0, 0, -.15)
    for s in (-1, 1): a += _pilaster(s * 2.95, 6.4, .72, .9, 64 + (s > 0) * 9, a).t(0, 0, -.75)
    # Pfeifen
    k = je(voll=13, pc=13, q=9, pcf=7, qf=5); vo = voll_(je(voll=22, pc=13, q=8, pcf=5, qf=4)); X = np.linspace(-2.25, 2.25, k); br = 4.5 / (k - 1) * .47
    for i, x in enumerate(X):
        f = abs(x) / 2.25; h = 7.5 - 3.0 * f ** 1.2 + (.25 if i % 2 else 0); r = br * (1.0 if i % 2 == 0 else .86); z = -.35 if i % 2 == 0 else -.02; gold_ = i % 4 == 0; st, c = ('metall', AU) if gold_ else ('eisen', FEH); y0 = 2.62
        a += dreh([(r * .35, y0), (r, y0 + .55), (r, h - .20), (r * 1.22, h - .10), (r * 1.22, h), (r * .92, h), (r * .92, h - .35)] if nah() else [(r * .35, y0), (r, y0 + .55), (r, h)], vo, st, c, .8 if gold_ else .55, hart=35, skal=.6).stoff('glanz').t(x, 0, z)
        if nah():
            a += quader(r * .95, .24, .05, 'weiss', 0, c='#ff7a1c').stoff('gluehen').t(x, y0 + .92, z + r * .90) + platte(np.array([(-r * .62, 0), (r * .62, 0), (0, r * 1.5)]), .05, 0, 'eisen', FED, .5).stoff('glanz').r(-14, 0, 0).t(x, y0 + 1.06, z + r * .98)
            if pc_() and i % 2 == 0: a += dreh([(r * .98, h * .62), (r * 1.12, h * .62 + .05), (r * .98, h * .62 + .10)], vo, 'metall', AU, 1., laengs=False).stoff('glanz').t(x, 0, z)
        if i % 3 == 0 and nah(): feuer(a, x, h - .22, z, 1.15 + .25 * (i % 2), .17, 3, 70 + i, S.art != 'q', 16 + 3 * i, False)
    a += schiene(4.9, .22, .16, FE).t(0, 4.55, .28) if nah() else M()
    if nah(): a += goldleiste(4.8, .04, .03).t(0, 4.62, .37) + goldleiste(4.8, .04, .03).t(0, 4.48, .37) + summe(edelglut(.15, .15, .05).t(x, 4.55, .365) for x in np.linspace(-2.1, 2.1, je(voll=8, pc=8, q=4)))
    # Spieltisch mit Knochentasten
    a += leiste(rechteck(3.2, .9), [(0, 1.25), (.10, 1.35), (.10, 1.50), (0, 1.58)], 'eiche', '#5a3a30', deckel='#3a2420').t(0, 0, .98) + (goldband(rechteck(3.2, .9), 1.39, .07, .105).t(0, 0, .98) if nah() else M()); a += summe(kasten_(.22, 1.25, .7, SAND[1], 1., None).t(s * 1.42, 0, .98) for s in (-1, 1))
    kt = je(voll=18, pc=18, q=10, pcf=0, qf=0)
    for i in range(kt):
        x = -1.42 + 2.84 * (i + .5) / kt; m = quader(2.84 / kt * .86, .075, .52, 'knochen', .012 if pc_() else 0, c=BEIN if i % 5 else '#c8a878', kante=.4, skal=.6).t(x, 1.625, 1.12)
        if (i * 7) % 3 == 0: a.teil(m, (x, 1.625, 1.12), Motion('starr', bob=.028, bob_c=5 + (i * 5) % 7, ph=(i * .37) % 1))
        else: a += m
        if i % 7 not in (2, 6) and i < kt - 1 and nah(): a += quader(2.84 / kt * .5, .10, .30, 'obsidian', .01 if pc_() else 0, c='#584c66').stoff('obsidian').t(x + 1.42 / kt, 1.67, 1.02)
    if nah(): a += platte_(sg.Polygon([(-.9, 0), (.9, 0), (.72, .72), (0, .92), (-.72, .72)]), .05, '#4a3028', 'eiche', None, 'vhr', .6).r(-14, 0, 0).t(0, 1.72, .78) + platte_(sg.box(-.42, .10, .42, .62), .02, '#d8c49a', 'papier', None, 'v', .1).r(-14, 0, 0).t(0, 1.72, .815)
    a += drachenkopf('kopf', .42, FE, FEH, tris=dict(voll=16000, pc=3600, q=950, pcf=200, qf=140), b=.28, hz=.8).s_(1.02).r(14, 0, 0).t(0, 7.95, .20)
    a += rohr(spline([(0, 5.6, -.80), (0, 7.0, -1.0), (0, 7.95, -.75), (0, 7.98, -.20)], je(voll=8, pc=5, q=3, pcf=1, qf=1)), lambda t: .46 - .14 * t, voll_(je(voll=20, pc=13, q=8, pcf=5, qf=4)), 'schuppe', FE, .5, skal=.25).stoff('glanz')
    if nah():
        a += summe(dorn(.52 - .05 * i, .20, .12, FE, False, .2).r(-(8 + 26 * i), 180, 0).t(0, y, z) for i, (y, z) in enumerate(((7.0, -1.38), (7.65, -1.25), (8.2, -.95))))
        funken(a, 0, 7.6, 0, 1.6, 6, .02, 1.6, 21, 4)
        for s in (-1, 1): a += kettenweg([(s * 2.95, 5.7, .22), (s * 2.0, 5.0, .40), (s * .9, 5.55, .45)], .30, seed=90 + s)
    a.licht.append((0, 3.6, 1.2)); a.licht.append((0, 7.8, 1.0)); a.licht.append((-2.2, 5.6, .8)); a.licht.append((2.2, 5.6, .8))


@modell('Fallgittertor', 'Fallgittertor', GL, stufen=2, ao=.8, note='Torwand quer durch den Gang: Spitzbogen mit hochgezogenem Dornengitter, darüber ein Drachenschädel aus Eisen, daneben Zugketten und Feuerschalen. Durchgang 5,2 m breit und mindestens 5,6 m hoch, Wand 12 × 1,7 m, 10,2 m hoch.')
def fallgittertor(a):
    W, H, T = 12.0, 9.2, 1.3; P = spitzbogen(2.62, 7.7, 3.9, je(voll=10, pc=8, q=5, pcf=3, qf=3)); F = sg.Polygon([(-W / 2, 0), (W / 2, 0), (W / 2, H), (-W / 2, H)]).difference(bogenflaeche(P))
    a += platte_(F, T - .16, KERN if nah() else FUGE, 'stein', None, 'vh')
    for w in ((0, 180) if S.art != 'pcf' else (0, 180)): a += kissen(zellen(W, H, 9, 1.15, 71 + w, _frei(P)), 0, .10, 72 + w, SAND, .07).t(0, 0, T / 2 - .08).r(0, w, 0)
    a += rahmen(P, [(-.02, -T / 2 - .10), (-.02, T / 2 + .10), (.10, T / 2 + .22), (.52, T / 2 + .22), (.62, T / 2 + .05)] if nah() else [(-.02, -T / 2 - .1), (-.02, T / 2 + .22), (.60, T / 2 + .22), (.60, T / 2)], 'stein', SAND[2], enden=False) + rahmen(P, [(.62, -T / 2 - .05), (.52, -T / 2 - .22), (.10, -T / 2 - .22), (-.02, -T / 2 - .10)] if nah() else [(.60, -T / 2 - .22), (-.02, -T / 2 - .22), (-.02, -T / 2 - .1)], 'stein', SAND[2], enden=False)
    if nah():
        for w in (0, 180): a += (rahmen(P, [(.20, T / 2 + .21), (.23, T / 2 + .29), (.37, T / 2 + .29), (.40, T / 2 + .21)], 'eisen', FE, .5, enden=False).stoff('glanz') + rahmen(P, [(.27, T / 2 + .285), (.30, T / 2 + .315), (.33, T / 2 + .285)], 'metall', AU, 1., enden=False).stoff('glanz')).r(0, w, 0)
    a += leiste(rechteck(W, T), [(.0, H - .15), (.16, H), (.16, H + .22), (.34, H + .42), (.34, H + .66), (.22, H + .74)], 'stein', SAND[2], deckel=SAND[1])
    if nah(): a += goldband(rechteck(W, T), H + .48, .12, .345)
    for s in (-1, 1):
        a += summe(dorn(1.0 if i % 2 == 0 else .7, .30, .22, FE, nah(), 0).t(s * (1.9 + i * .95), H + .72, 0) for i in range(je(voll=5, pc=5, q=4, pcf=2, qf=2)))
        for z in (1, -1): a += (leiste(rechteck(1.5, .55), [(.14, -.2), (.14, .55), (0, .75), (0, 3.4), (.10, 3.5), (.10, 3.7), (-.12, 3.8)], 'stein', SAND[1], deckel=SAND[2]) + (goldband(rechteck(1.5, .55), 3.56, .08, .105) + edelglut(.34, .44, .10).t(0, 2.3, .30) if nah() else M())).r(0, 0 if z > 0 else 180, 0).t(s * 4.35, 0, z * (T / 2 + .25))
        q = (s * 4.35, 3.78, T / 2 + .42); a += dreh([(0, 0), (.20, .05), (.46, .36), (.52, .50), (.44, .50), (0, .40)], voll_(je(voll=24, pc=14, q=9, pcf=6, qf=5)), 'eisen', FE, .5, hart=30, laengs=False, skal=.3).stoff('glanz').t(*q); feuer(a, q[0], q[1] + .42, q[2], 1.3, .34, 5, 80 + s, S.art != 'q', 18)
        k = kettenweg([(s * 1.55, 8.6, T / 2 + .52), (s * 3.05, 8.05, T / 2 + .50), (s * 4.75, 8.7, T / 2 + .30)], .46, gold=6 if pc_() else 0, seed=84 + s); a.teil(k, (s * 3.05, 8.6, T / 2 + .4), pendelt(1.6, 3, (1, 0, 0), ph=.3 * s)) if nah() else a.__iadd__(k)
    # Gitter, hochgezogen: Unterkante folgt dem Bogen nicht, bleibt 5,6 m über dem Boden
    BO = bogenflaeche(P); eis = lambda A, b=.075: rohr(np.array(A, float), b, voll_(je(voll=8, pc=6, q=4, pcf=3, qf=3)), 'eisen', FE, .55, zu=False).stoff('glanz'); k = je(voll=8, pc=8, q=6, pcf=4, qf=4); yu = 6.05
    for i in range(k):
        x = -1.75 + 3.5 * i / (k - 1); s_ = BO.intersection(sg.LineString([(x, 0), (x, 20)])); yo = s_.bounds[3] if not s_.is_empty else yu + .1
        if yo > yu + .05: a += eis([(x, yu, 0), (x, yo + .1, 0)], .085); a += zacke((x, yu + .05, 0), (x, yu - .48, 0), .15, 4, 5, FEH, 'eisen', 'glanz', ringe=je(voll=3, pc=2, q=1, pcf=1, qf=1), knick=0)
    for y in (6.25, 6.95): s_ = BO.intersection(sg.LineString([(-9, y), (9, y)])); a += eis([(s_.bounds[0] - .1, y, .05), (s_.bounds[2] + .1, y, .05)], .07)
    for z, w in ((1, 0), (-1, 180)) if pc_() else ((1, 0),): a += drachenkopf('kopf', .42, FE, FEH, tris=dict(voll=20000, pc=4600, q=1500, pcf=260, qf=180), b=.26, hz=.9).s_(1.55).r(10, 0, 0).t(0, 8.55, T / 2 + .55).r(0, w, 0)
    a.licht.append((0, 8.6, 2.6)); a.licht.append((0, 3.2, 0))


@modell('Lavaspeier', 'Lavaspeier', GL, stufen=2, ao=.5, boden=False, note='Drachenmaske an der Wand speit Lava in ein Becken; der Ablauf des Beckens passt an die Lavarinne. Rückseite z = 0, 3,8 m breit, 6,4 m hoch, Becken bis z = 2,3.')
def lavaspeier(a):
    P = spitzbogen(1.35, 6.0, 3.6, je(voll=8, pc=6, q=4, pcf=3, qf=2)); a += platte_(bogenflaeche(P), .24, KERN if nah() else FUGE, 'stein', None, 'vr').t(0, 0, .12) + kissen(zellen(2.7, 6.0, 7, .8, 91, lambda x0, x1, y0, y1: (lambda s: [] if s.is_empty else [(max(x0, s.bounds[0]), min(x1, s.bounds[2]), y0, y1)] if min(x1, s.bounds[2]) - max(x0, s.bounds[0]) > .08 else [])(bogenflaeche(P).intersection(sg.LineString([(-9, y1), (9, y1)])))), 0, .08, 92, SAND, .055).t(0, 0, .24) + _bogenrahmen(P, .24)
    a += drachenkopf('kopf_stein', .62, BAS[0], BASH, 'stein', 'atlas', 0., dict(voll=26000, pc=5200, q=1500, pcf=300, qf=220), 'horn', '#ffb040', True, .015, .5, True, .9).s_(1.35).r(8, 0, 0).t(0, 4.55, .95)
    # Strahl, fließt im Spiel nach unten
    y0, y1 = 4.18, .62; n, m = je(voll=16, pc=9, q=5, pcf=3, qf=3), je(voll=26, pc=14, q=7, pcf=4, qf=3); u, v = np.meshgrid(np.linspace(0, 1, m + 1), np.linspace(0, TAU, n + 1), indexing='ij'); r = .30 + .10 * np.exp(-u * 6) + .16 * np.clip(u - .8, 0, 1) / .2 + (.035 * np.sin(v * 3 + u * 9) if nah() else 0); cz = 1.35 + .28 * np.sin(np.clip(u * 3, 0, 1) * np.pi / 2); cy = y0 + (y1 - y0) * np.clip((u - .06) / .94, 0, 1) ** 1.05; R = np.stack([np.cos(v) * r, cy, cz + np.sin(v) * r * .62], -1).reshape(-1, 3); F = gitter(m + 1, n + 1); a += richten(netz(R, norm(np.stack([np.cos(v), 0 * v, np.sin(v)], -1).reshape(-1, 3)), bahnuv('lava', R[:, 1], v.ravel() / TAU * 2, .95), F, None, 'lava'))
    # Becken: halbes Achteck, vorn der Ablauf
    Q = np.array([(-1.9, 0), (-1.9, 1.25), (-1.05, 2.1), (1.05, 2.1), (1.9, 1.25), (1.9, 0)]); prof = [(.12, -.2), (.12, .20), (.02, .30), (.02, .62), (.12, .70), (.12, .86), (.04, .92)]; a += leiste(Q, prof, 'stein', SAND[1], dl=.7)
    if nah(): a += goldband(Q, .74, .07, .125)
    i_ = sg.Polygon([tuple(q) for q in Q]).buffer(.04, join_style=2); inn = i_.buffer(-.34, join_style=2); a += platte_(i_.difference(inn), .10, SAND[2], 'stein', None, 'vr' if False else 'vr', .5).r(-90, 0, 0).s_(1, 1, -1).t(0, .87, 0) if False else _deckring(i_, inn, .92)
    z = lavaflaeche(inn, 0., .9); z = achsen(z, (1, 0, 0), (0, 0, 1), (0, 1, 0)); z.F = z.F[:, ::-1] if np.cross(z.P[z.F[0, 1]] - z.P[z.F[0, 0]], z.P[z.F[0, 2]] - z.P[z.F[0, 0]])[1] < 0 else z.F; a += z.t(0, .66, 0)
    if nah():
        a += kasten_(1.3, .30, .5, FED, 1., None, 'eisen').stoff('glanz').t(0, .02, 2.12) if False else M(); a += summe(dorn(.55, .20, .15, FE, True, .2).r(16, 0, 0).t(x, .88, z_) for x, z_ in ((-1.45, 1.75), (1.45, 1.75))) + summe(edelglut(.24, .24, .07).t(x, .46, 2.13) for x in (-.8, .8))
        k = drachenkopf('kopf', .42, FE, FEH, tris=dict(voll=6000, pc=1300, q=420), b=.3, hz=.5).s_(.36).t(0, .62, 2.35); a += k; a += rohr(spline([(0, .58, 2.55), (0, .45, 2.72), (0, .22, 2.80), (0, .10, 2.80)], je(voll=5, pc=3, q=2)), .13, voll_(je(voll=12, pc=8, q=5)), 'lava', None, 0, skal=.3).stoff('lava')
        for i in range(je(voll=5, pc=5, q=3)): w = i * 1.4; q = (np.cos(w) * .55, .72, 1.6 + np.sin(w) * .32); a.teil(kugel(.07 + .02 * (i % 3), voll_(je(voll=10, pc=7, q=5)), 'weiss', MITT).stoff('gluehen').t(*q), q, Motion('funken', bob=.30, bob_c=8 + i, smax=1., ph=i / 5))
        funken(a, 0, .9, 1.6, 2.4, 5, .016, .6, 23, 4)
    a.licht.append((0, 1.4, 2.0)); a.licht.append((0, 3.6, 2.0))


def _deckring(aussen, innen, y):
    """Ebener Rand (Blick nach oben) zwischen zwei Vielecken in x, z."""
    m = platte_(aussen.difference(innen), .001, SAND[2], 'stein', None, 'v', .5); Q = m.P.copy(); m.P = np.c_[Q[:, 0], np.full(len(Q), y), Q[:, 1]]; m.N = np.tile([0, 1., 0], (len(Q), 1)); fn = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]])[:, 1]; m.F = np.where((fn < 0)[:, None], m.F[:, ::-1], m.F)
    R = np.array(innen.exterior.coords)[:-1]; return m + leiste(R[::-1], [(0, y), (0, y - .34)], 'stein', SAND[1]) if False else m + _innenwand(R, y, .34)
def _innenwand(R, y, h):
    o = M(); c = R.mean(0)
    for p, q in zip(R, np.roll(R, -1, 0)):
        l = np.linalg.norm(q - p); P = np.array([[p[0], y - h, p[1]], [q[0], y - h, q[1]], [q[0], y, q[1]], [p[0], y, p[1]]]); n = np.cross(P[1] - P[0], P[3] - P[0]); n /= max(np.linalg.norm(n), 1e-9); f = np.array([(0, 1, 2), (0, 2, 3)])
        if n @ (A3(c[0], y, c[1]) - P[0]) < 0: n = -n; f = f[:, ::-1]
        o = o + M(P, np.tile(n, (4, 1)), uv('stein', np.array([0, l, l, 0]), np.array([0, 0, h, h]), 0, .4), np.tile(lin(SAND[1]) * .8, (4, 1)), None, f)
    return o


@modell('Lavarinne', 'Lavarinne', GL, stufen=2, ao=.3, note='Vier Meter Bodenrinne mit fließender Lava zwischen Basaltblöcken, darüber ein begehbares Eisengitter mit Goldnieten. 2,2 × 4 m (entlang z), Gitter 0,28 m über dem Boden; reiht sich lückenlos.')
def lavarinne(a):
    n = je(voll=5, pc=5, q=4, pcf=2, qf=2); g = rng(95)
    for s in (-1, 1):
        for i in range(n): l = 4.0 / n; a += quader(.42, .30, l - .02, 'stein', .035 if pc_() else .0 if fern() else .03, c=SAND[int(g.integers(4))], kante=.55, skal=.45).t(s * .88, .10 + g.uniform(-.01, .015), -2 + l * (i + .5))
        if nah(): a += schiene(4.0, .05, .07, AU, 'metall').r(0, 90, 0).t(s * .67, .255, 0)
    L = lavaflaeche(sg.box(-.70, -2, .70, 2), 0., .7); L = achsen(L, (1, 0, 0), (0, 0, 1), (0, 1, 0)); L.F = L.F[:, ::-1] if np.cross(L.P[L.F[0, 1]] - L.P[L.F[0, 0]], L.P[L.F[0, 2]] - L.P[L.F[0, 0]])[1] < 0 else L.F; a += L.t(0, .10, 0)
    k = je(voll=9, pc=9, q=7, pcf=4, qf=4)
    for i in range(k): z = -2 + 4 * (i + .5) / k; a += quader(1.62, .06, .14 if nah() else .2, 'eisen', .012 if pc_() else 0, c=FE, g=.5, skal=.5).stoff('glanz').t(0, .25, z)
    if nah():
        for x in (-.36, 0, .36): a += quader(.08, .05, 4.0, 'eisen', .01 if pc_() else 0, ax=None, c=FE, g=.5, skal=.5).stoff('glanz').t(x, .235, 0)
        if pc_(): a += summe(nagel(.032, AU).r(-90, 0, 0).t(s * .72, .28, -2 + 4 * (i + .5) / k) for i in range(k) for s in (-1, 1))
        for i in range(je(voll=4, pc=4, q=2)): q = (g.uniform(-.5, .5), .13, -1.7 + i * 3.4 / 3); a.teil(kugel(.055, voll_(je(voll=10, pc=7, q=5)), 'weiss', MITT).s_(1, .6, 1).stoff('gluehen').t(*q), q, Motion('starr', smin=.2, smax=1.7, s_c=4 + i, ph=i * .23))
    a.licht.append((0, .4, -1.2)); a.licht.append((0, .4, 1.2))

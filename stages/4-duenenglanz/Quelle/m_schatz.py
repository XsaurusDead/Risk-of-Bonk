"""Fallen, Schätze und Beute: Druckplatte, Speer- und Pfeilfalle, Schatzhaufen, Schaustücke auf Sockeln, Siegelstein, Sternkarte, Truhe, Schriftrolle, Trank, Münzen, Pfeil."""
from m_leuchten import *
from m_grab import _netz_
from m_tempel import reliefwand
from ding import Ding as Ding_
G = 'Fallen'
STEINF = [KARNEOL, TUERKIS, LAPIS, '#58c860', '#a860d8']


def drehring(r, b, d, c, y=0.0, n=(64, 28, 12)): st, gg = lack(c); return dreh([(r - b, y), (r - b * .7, y + d), (r + b * .7, y + d), (r + b, y)], seg(*n), st, c, gg, hart=30) if S.art != 'q' else oben(dreh([(r - b, y + d), (r + b, y + d)], seg(*n), st, c, gg))
def muenze_(r=.045, i=0, c=None, n=(18, 7, 6)):
    """Goldstück, liegt flach, mit Rand; in der vollen Fassung mit geprägter Sonne."""
    c = c or ['#ffd860', '#ffc838', '#ffe890'][i % 3]; d = r * .20; m = dreh([(0, d * .75), (r * .74, d * .75), (r * .80, d), (r * .96, d), (r, d * .7), (r, 0)] if S.art == 'voll' else [(0, d), (r, d), (r, 0)], seg(*n), 'metall', c, 1.0, hart=40, laengs=False)
    return m + (stern(r * .55, r * .06, 8, '#fff0a8').r(-90, 0, 0).t(0, d * .72, 0) if S.art == 'voll' and i % 2 == 0 else M())
def funkeln(a, p, r, h=.5, n=3, c='#fff0b0', cyc=4, mat='sonne', gr=.014):
    g = rng(int(abs(p[0]) * 97 + p[1] * 31 + n))
    for i in range(n if nah() else 0): w = i * 2.4 + 1; q = (p[0] + r * np.cos(w) * g.uniform(.4, 1), p[1], p[2] + r * np.sin(w) * g.uniform(.4, 1)); a.teil(kristall(gr, gr * 2.8, 4, mat, c).t(*q), q, Motion('funken', bob=h / 2, bob_c=cyc, smax=1.0, ph=i / n))


# ------------------------------------------------------------------ Fallen
@modell('Druckplatte', 'Druckplatte', G, 'SG_Druckplatte', stufen=2, ao=0.12, note='Sonnenplatte in goldener Fassung, die Rillen glimmen warnend')
def druckplatte(a):
    for i in range(4): a += block(1.40, .105, .13, 1000 + i, NACHTS, .012, 3, ohne='-y', g=.12).t(0, .004, .635).r(0, i * 90, 0) if i % 2 == 0 else block(1.14, .100, .13, 1000 + i, NACHTS, .012, 3, ohne='-y -x +x', g=.12).t(0, .003, .635).r(0, i * 90, 0)
    a += block(1.10, .10, 1.10, 1010, OCKER, .016, 5, ohne='-y', fein=1).t(0, .035, 0)
    if nah():
        a += sum((edelstein(.028, KARNEOL).r(-90, 0, 0).t(sx * .635, .060, sz * .635) for sx in (-1, 1) for sz in (-1, 1)), M()) + sum((fries(1.06, .075, 'gold').r(-90, 0, 0).t(0, .066, .635).r(0, i * 90, 0) for i in range(4)), M()); y = .0855
        a += drehring(.42, .022, .014, GOLD, y) + drehring(.27, .018, .012, GOLD, y) + drehring(.345, .045, .006, TUERKIS, y); n = je(voll=24, pc=16, q=8)
        a += sum(((platte(np.array([(-.030, 0), (.030, 0), (0, .10 if j % 2 else .065)]), .016, .003, 'metall' if j % 2 else 'email', GOLD if j % 2 else KARNEOL, 1.0 if j % 2 else .3, unten=False) if S.art == 'voll' else lochplatte(np.array([(-.034, 0), (.034, 0), (0, .10 if j % 2 else .065)]), [], .012, 'metall' if j % 2 else 'email', GOLD if j % 2 else KARNEOL, g=.6)).r(-90, 0, 0).t(0, y, -.435).r(0, j * 360 / n, 0) for j in range(n)), M())
        if fein_(): a += sum((zeichen(['ankh', 'auge', 'falke', 'djed', 'sonne', 'kobra', 'skarab', 'was'][j], .075, .006, NACHTS, 'email', .3).r(-90, 0, 0).t(0, y + .004, .385).r(0, j * 45, 0) for j in range(8)), M()) + sum((zeichen(q, .12, .008, ROT, 'stein', 0).r(-90, 0, 0).t(sx * .45, y + .005, sz * .45 + .05) for (sx, sz), q in zip(((-1, -1), (1, -1), (-1, 1), (1, 1)), ('schilf', 'feder', 'krug', 'stern'))), M())
        a += (skarabaeus(.30, LAPIS, GOLD, True).r(-90, 0, 0).s_(1, .45, 1).t(0, y + .002, 0))
    ri = sum((block(1.12, .012, .026, 1, '#ff7a30', 0, 0, 'weiss', ohne='-y', rau=0).t(0, .058, .563).r(0, i * 90, 0) for i in range(4)), M()) + (dreh([(.205, y_ := .0862), (.240, .0862)], seg(48, 20, 10), 'weiss', '#ff7a30', laengs=False) if nah() else M()); ri = ri if ri.N[:, 1].sum() > 0 else M(ri.P, -ri.N, ri.U, ri.C, ri.G, ri.F[:, ::-1]); a.teil(ri.stoff('gluehen'), (0, .06, 0), pulst(.01, 4, 8))


@modell('Speerfalle', 'Speerfalle', G, 'SG_Speerfalle', stufen=2, boden=False, ao=0.12, note='25 Bronzespeere stoßen aus gefassten Löchern in einer Steinplatte')
def speerfalle(a):
    N_ = 5; f = .40; g = rng(8)
    for i in range(N_):
        for j in range(N_) if nah() and S.art != 'q' else ():
            a += block(f - .008, .09, f - .008, 1100 + i * 5 + j, [OCKER, ST, '#deab70'][int(g.integers(3))], .012, 3, ohne='-y', fein=.5).t(-.8 + i * f, -.028 + g.uniform(-.003, .005), -.8 + j * f)
    if S.art in ('q', 'pcf', 'qf'): a += block(2.0, .09, 2.0, 1100, OCKER, 0, 0, ohne='-y', bahn=.4).t(0, -.028, 0)
    for i in range(4 if fein_() else 0): a += block(2.0, .05, .03, 1130 + i, GOLD, .005, 0, 'metall', g=1.0, rau=0).t(0, -.010, .985).r(0, i * 90, 0)
    if nah():
        L = dreh([(0, .0075), (.080, .0075)], seg(18, 8, 5), 'weiss', '#140e0a', laengs=False); L = L if L.N[:, 1].sum() > 0 else M(L.P, -L.N, L.U, L.C, L.G, L.F[:, ::-1]); R_ = dreh([(.076, .004), (.080, .024), (.104, .024), (.122, .004)] if S.art != 'q' else [(.076, .012), (.115, .012)], seg(24, 9, 5), 'metall', GOLD2, 1.0, hart=30); L = L + (R_ if R_.N[:, 1].sum() > 0 else M(R_.P, -R_.N, R_.U, R_.C, R_.G, R_.F[:, ::-1]))
        if S.art == 'voll': L = L + sum((kugel(.007, 7, 'metall', '#ffe8a0', 1.0).t(.092 * np.cos(w), .025, .092 * np.sin(w)) for w in np.arange(8) * TAU / 8), M())
        a += sum((L.t(-.8 + i * f, .018, -.8 + j * f) for i in range(N_) for j in range(N_)), M())
    if S.art == 'voll': a += sum((zeichen(['auge', 'kobra', 'was', 'skarab'][(i + 2 * j) % 4], .10, .006, KARNEOL, 'email', .3).r(-90, 0, 0).t(-.6 + i * f, .024, -.55 + j * f) for i in range(4) for j in range(4)), M())
    s = dreh([(0, -.49), (.024, -.47), (.024, .06)] if fein_() else [(.026, -.05), (.026, .10)], seg(12, 5, 3), 'eiche', HOLZ2) if nah() else M()
    s = s + (dreh([(.024, .03), (.040, .045), (.040, .080), (.026, .10), (0, .10)], seg(14, 6, 4), 'metall', GOLD, 1.0, hart=30) if fein_() else M()) + dreh([(0, .09), (.022, .095), (.050, .150), (.030, .250), (0, .352)] if fein_() else [(.012, .09), (.050, .15), (0, .352)] if nah() else [(.045, .06), (0, .352)], (4 if nah() else 3) / max(S.q, 1e-6), 'metall', '#f0dca8', 1.0, hart=5).s_(1, 1, .55 if fein_() else .8)
    if fein_(): s = s + sum((dreh([(.0245, y), (.029, y + .008), (.0245, y + .016)], 12, 'email', KARNEOL, .3) for y in (-.03, -.07, -.11)), M()) if S.art == 'voll' else s
    a.teil(sum((s.r(0, g.uniform(0, 90), 0).t(-.8 + i * f, 0, -.8 + j * f) for i in range(N_) for j in range(N_)), M()), (0, 0, 0), Motion('starr', bob=.432, bob_c=4))


@modell('Pfeilfalle', 'Pfeilfalle', G, 'SG_Pfeilfalle', stufen=2, ao=0.35, misch=1.0, note='Wand mit sieben Löwenmäulern, darin die Pfeilspitzen; dahinter glimmt es')
def pfeilfalle(a):
    yo, yu, z = reliefwand(a, 3.62, 3.60, .84, 1150, .44, sockel_=.26, band=.34, feld=.8); h = yo - yu; a += tafel(3.24, h - .10, 'stein', HELLS, bahn=je(voll=.4, pc=.8, q=h)).t(0, yu + .05, z + .002) if nah() else M()
    fe, so, fl, fr = fluegelsonne(2.30, .56, .055, schlangen=S.art == 'voll'); a += (fe + fl + fr + so).t(0, yo - .46, z)
    for s in (-1, 1): f = figur('schakal' if s < 0 else 'falke', .92, .05, 'weiss' if s > 0 else None, haut=ROT); a += (f if s < 0 else f.sx()).t(s * 1.40, yo - 1.08, z) if nah() else M()
    X = np.linspace(-1.20, 1.20, 7); yl = 1.40; gl = M()
    for i, x in enumerate(X):
        a += dreh([(.075, 0), (.080, .045), (.118, .055), (.135, .030), (.140, 0)] if S.art != 'q' else [(.075, .03), (.130, .03), (.14, 0)], seg(30, 14, 7), 'metall', GOLD, 1.0, hart=40).r(90, 0, 0).t(x, yl, z) if nah() else M()
        a += dreh([(0, .006), (.080, .006)], seg(24, 12, 6), 'weiss', '#120c0a').r(90, 0, 0).t(x, yl, z); a += (dreh([(0, .085), (.030, .02), (.010, .0), (.010, -.02)], 4 / max(S.q, 1e-6), 'metall', '#f0dca8', 1.0, hart=5).r(90, 0, 0).t(x, yl, z + .012) if nah() else M()); gl = gl + dreh([(.056, .010), (.074, .012)], seg(24, 12, 6), 'weiss', '#ff6a28').r(90, 0, 0).t(x, yl, z)
        if fein_(): a += sum(((platte(np.array([(-.016, 0), (.016, 0), (0, .055)]), .018, .004 if S.art == 'voll' else 0, 'email', [LAPIS, KARNEOL][j % 2], .3, unten=False)).t(0, .140, .004).r(0, 0, j * 360 / je(voll=16, pc=8)).t(x, yl, z) for j in range(je(voll=16, pc=8))), M())
    gl = gl if gl.N[:, 2].sum() > 0 else M(gl.P, -gl.N, gl.U, gl.C, gl.G, gl.F[:, ::-1])
    a.teil(gl.stoff('gluehen'), (0, yl, z), Motion('starr', smin=.985, smax=1.015, s_c=4, sy=1)); a += sum((zier(3.16, .04, .05, GOLD).t(0, yl + s * .235, z + .01) for s in (-1, 1)), M()) if nah() else M(); a += fries(3.12, .12, 'borte').t(0, yl - .33, z + .006) if nah() else M()
    a += wehenring(1.82, .45, .22, .14, 61) if nah() else M()


# ------------------------------------------------------------------ Schatzhaufen
G = 'Schatz und Magie'
def krone_(r=.12):
    m = dreh([(r, 0), (r * 1.06, .02), (r * 1.02, .06), (r * .98, .06), (r * .96, 0)], seg(36, 14, 8), 'metall', GOLD, 1.0); return m + sum((((platte(np.array([(-.022, 0), (.022, 0), (0, .07)]), .006, .002, 'metall', GOLD, 1.0) if S.art == 'voll' else lochplatte(np.array([(-.022, 0), (.022, 0), (0, .07)]), [], .004, 'metall', GOLD, g=1.0)).t(0, .055, r * 1.0) + edelstein(.014, STEINF[i % 3]).t(0, .032, r * 1.04)).r(0, i * 360 / je(voll=10, pc=10, q=6), 0) for i in range(je(voll=10, pc=10, q=6))), M())
def becher(h=.4, c=GOLD): return gefaess([(0, 0), (.30, 0), (.32, .04), (.08, .14), (.07, .32), (.12, .38), (.07, .44), (.24, .56), (.36, .74), (.38, 1.0), (.34, .99), (.30, .74), (0, .62)], c, je(voll=32, pc=27, q=20), ((.84, .13, 'gold'), (.38, .05, LAPIS)), 'metall', 1.0, ecken=(1, 9)).s_(h)
def kette_(P, d=.014, farben=(GOLD, LAPIS, GOLD, KARNEOL)): return (rohr(np.asarray(P, float), d * .30, seg(5, 3, 3), 'metall', GOLD2, 1.0, zu=False) if nah() else M()) + sum((kugel(d * (1.25 if i % 4 == 3 else 1), seg(9, 5, 4), *lack(farben[i % len(farben)])[:1], farben[i % len(farben)], lack(farben[i % len(farben)])[1]).t(*p) for i, p in enumerate(P)), M())


@modell('Schatzhaufen', 'Pharaonenschatz', G, 'SG_Schatzhaufen', stufen=2, ao=0.18, misch=.5, note='Hunderte geprägter Münzen, Maske, Kelche, Krone, Kästchen und Perlenketten; die Edelsteine funkeln')
def schatzhaufen(a):
    g = rng(5); ph = g.uniform(0, 6, 3); H = lambda x, z: np.maximum(-.13, .60 * np.maximum(0, 1 - (np.hypot(x / 1.12, z / 1.04)) ** 1.5) ** .9 * (1 + .10 * np.sin(4 * x + ph[0]) * np.cos(4.4 * z + ph[1])) - .035)
    def fn(u, v): w = u * TAU; r = v * (1.13 + .05 * np.sin(3 * w + ph[2])); x, z = np.cos(w) * r, np.sin(w) * r * .95; return np.stack([x, H(x, z) - .10 * v ** 6, z], -1)
    u, v = np.meshgrid(np.linspace(0, 1, je(voll=49, pc=19, q=11, pcf=9, qf=8)), np.linspace(0, 1, je(voll=15, pc=6, q=4, pcf=3, qf=3)), indexing='ij'); m = _netz_(np.asarray(fn(u, v)), 'metall', '#ffc840', 1.0, aus=(0, 1, 0), skal=.5); a += m
    N_ = je(voll=430, pc=120, q=14, pcf=0, qf=0)
    for i in range(N_):
        r = np.sqrt(g.uniform(0, 1)) * 1.12; w = g.uniform(0, TAU); x, z = np.cos(w) * r, np.sin(w) * r * .95; e = .02; nx = A(-(H(x + e, z) - H(x - e, z)) / (2 * e), 1, -(H(x, z + e) - H(x, z - e)) / (2 * e)); kx, kz = np.degrees(np.arctan2(nx[2], 1)), -np.degrees(np.arctan2(nx[0], 1)); s = je(voll=1, pc=1.35, q=2.0); a += muenze_(.044 * s, i, n=(12, 6, 5)).r(kx * .8 + g.uniform(-24, 24), g.uniform(0, 90), kz * .8 + g.uniform(-24, 24)).t(x, H(x, z) + .008 + g.uniform(0, .015), z)
    ob = lambda x, z, d=0: (x, float(H(x, z)) + d, z)
    a += pharao_(.52, tri=(7000, 420, 110, 40, 24), kragen=nah()).r(-38, 0, 0).r(0, 12, 0).t(-.14, .50, .30) if nah() else pharao_(.52, tri=(7000, 420, 110, 40, 24), kragen=False).r(-38, 0, 0).t(-.14, .5, .3)
    if nah():
        a += becher(.36).r(0, 20, 24).t(*ob(.52, .16, -.03)) + becher(.30).r(78, 40, 0).t(*ob(.20, .74, .05)); a += krone_(.13).r(14, 0, -16).t(*ob(.12, -.28, .06)); a += gefaess([(0, 0), (.06, 0), (.07, .012), (.12, .14), (.13, .24), (.09, .34), (.05, .39), (.07, .44), (.055, .44)], LAPIS, je(voll=36, pc=30, q=24), ((.20, .08, 'gold'), (.34, .02, GOLD)), henkel=[([(.05, .40), (.13, .41), (.16, .32), (.115, .22)], .011)]).r(0, 30, -14).t(*ob(-.52, -.36, -.03))
        K = brett(-.20, .20, 0, .16, -.13, .13, HOLZ2, .008) + sum((fries(.38, .10, 'gold').r(0, 0 if s > 0 else 180, 0).t(0, .08, s * .134) for s in (-1, 1)), M()) + (sum((brett(sx * .20 - .015, sx * .20 + .015, -.004, .168, sz * .13 - .015, sz * .13 + .015, GOLD, .004, 'metall', 1.0) for sx in (-1, 1) for sz in (-1, 1)), M()) if fein_() else M()); D = brett(-.21, .21, 0, .04, 0, .27, HOLZ2, .008) + brett(-.19, .19, .038, .050, .02, .25, GOLD, .003, 'metall', 1.0); K = K + D.r(-62, 0, 0).t(0, .16, -.135) + (kette_([(-.12 + .012 * i, .165 + .02 * np.sin(i), .06 * np.sin(i * .8)) for i in range(21)], .016) if fein_() else M()); a += K.r(6, 38, 8).t(*ob(-.74, .16, -.01))
    if fein_():
        t = np.linspace(0, 1, je(voll=60, pc=26)); a += kette_([ob(.62 - .55 * q + .08 * np.sin(q * 9), .55 + .22 * np.sin(q * 5), .020) for q in t], je(voll=.013, pc=.019)) + kette_([ob(-.60 + .5 * q, .62 - .28 * np.sin(q * 3), .020) for q in t], je(voll=.012, pc=.018), (TUERKIS, GOLD)) + kette_([ob(.45 + .30 * q, -.45 + .30 * np.sin(q * 4), .020) for q in t[::2]], .015, (KARNEOL, GOLD, CREME_))
        a += sum((ringe([(p[0] + .075 * np.cos(w), p[1], p[2] + .075 * np.sin(w)) for w in np.linspace(0, TAU, je(voll=25, pc=11))[:-1]], .014) for p in (ob(.80, .10, .03), ob(-.20, -.62, .03), ob(-.86, -.12, .02))), M()); a += ankh(.30, .035).r(-64, 30, 0).t(*ob(.40, .42, .05)) + skarabaeus(.20, TUERKIS).r(-70, 24, 0).t(*ob(-.52, .58, .045))
    gm = M()
    for i, (x, z, s) in enumerate(((.10, .52, 1), (-.42, .30, .9), (.46, -.30, 1.1), (-.10, -.56, 1), (.72, .40, .8), (-.72, -.06, .8), (.02, .02, 1.2), (.34, .02, .9), (-.36, -.18, 1), (.88, -.12, .7), (-.30, .82, .8))[: je(voll=11, pc=9, q=5, pcf=3, qf=3)]):
        r = .058 * s; e = dreh([(0, r * .75), (r * .60, r * .66), (r, r * .12), (0, -r * .9)], 8 / max(S.q, 1e-6), 'weiss', STEINF[i % 5], .6, hart=5, streu=0); e.C = np.clip(e.C * (.62 + .85 * np.clip(e.N @ norm(A(.4, .8, .45)), 0, 1))[:, None] * 1.25, 0, 1); gm = gm + e.r(g.uniform(-30, 30), g.uniform(0, 90), g.uniform(-30, 30)).t(*ob(x, z, .045))
    a.teil(gm, (0, .4, 0), pulst(.02, 4)); funkeln(a, (0, .55, 0), .6, .45, 4)


# ------------------------------------------------------------------ Schaustücke
def schau(a, h, r0, r1, seed): a += sockel8(h, r0, r1, seed, NACHTS, 8); a += dreh([(0, h), (r1 * .80, h), (r1 * .74, h + .022), (0, h + .022)], seg(36, 14, 6), 'metall', GOLD, 1.0, laengs=False) if nah() else M()


@modell('Goldmaske', 'Goldene Totenmaske', G, 'SG_Goldmaske', stufen=2, ao=0.25, note='Totenmaske mit gestreiftem Kopftuch und Perlenkragen, sie dreht sich über dem Sockel')
def goldmaske(a):
    schau(a, .92, .395, .30, 21); m = pharao_(.76, tri=(22000, 1100, 230, 70, 40), vox=.010, streifen=11); a.teil(m.t(0, 1.02, 0), (0, 1.25, 0), Motion('starr', spin=1, bob=.036, bob_c=3)); funkeln(a, (0, 1.0, 0), .30, .7, 4)


@modell('Insignien', 'Krummstab und Geißel', G, 'SG_Insignien', stufen=2, ao=0.2, note='Gekreuzte Herrscherzeichen mit Lapisringen, sie glühen auf')
def insignien(a):
    schau(a, .60, .315, .24, 22); a += (dreh([(.06, .62), (.045, .66), (.030, .78), (.035, .92), (.05, .96), (0, .97)], seg(20, 8, 5), 'metall', GOLD, 1.0) if nah() else M())
    P = spline([(0, -.52, 0), (0, .36, 0), (.015, .47, 0), (.085, .535, 0), (.155, .50, 0), (.165, .42, 0), (.115, .385, 0)], je(voll=8, pc=3, q=2)); st = rohr(P, .026, seg(14, 6, 4), 'metall', GOLD, 1.0) + kugel(.034, seg(14, 6, 4), 'metall', GOLD2, 1.0).t(0, -.53, 0); fl = rohr([(0, -.52, 0), (0, .47, 0)], .026, seg(14, 6, 4), 'metall', GOLD, 1.0) + kugel(.034, seg(14, 6, 4), 'metall', GOLD2, 1.0).t(0, -.53, 0)
    if nah(): L = sum((dreh([(.0265, y), (.032, y + .008), (.032, y + .046), (.0265, y + .054)], seg(16, 7, 5), 'email', [LAPIS, TUERKIS][i % 2], .35, hart=30).t(0, 0, 0) for i, y in enumerate(np.arange(-.46, .30, .108))), M()); st = st + L; fl = fl + L
    F_ = M()
    for k in range(3):   # Geißel: drei Stränge aus Perlkegeln
        w = 116 + 13 * k; n = je(voll=9, pc=5, q=1, pcf=1, qf=1); l = .36
        q = sum((dreh([(.0, 0), (.011, .004), (.017, l / n * .82), (.0, l / n * .96)] if S.art != 'q' else [(0, 0), (.012, 0), (.018, l), (0, l)], seg(10, 5, 4), *lack(c)[:1], c, lack(c)[1], hart=50).t(0, i * l / n, 0) for i in range(n) for c in [[LAPIS, GOLD, KARNEOL, GOLD][(i + k) % 4]]), M()); F_ = F_ + q.r(0, 0, w).t(0, .47, .014 * (k - 1))
    fl = fl + F_ + kugel(.036, seg(14, 6, 5), 'metall', GOLD, 1.0).t(0, .47, 0); m = st.r(0, 0, -24).t(0, 1.06, .05) + fl.r(0, 0, 24).t(0, 1.06, .115) + edelstein(.055, KARNEOL).t(0, 1.06, .145) + (edelstein(.045, KARNEOL).r(0, 180, 0).t(0, 1.06, .02) if fein_() else M()); a.teil(m, (0, 1.0, .06), Motion('starr', smin=.975, smax=1.025, s_c=3, bob=.012, bob_c=2)); funkeln(a, (0, .8, .06), .28, .6, 3)


@modell('Ankh', 'Schwebendes Ankh', G, 'SG_Ankh', stufen=2, ao=0.25, note='Großes Henkelkreuz mit Lapisfeldern, ein Kranz aus Splittern kreist gegenläufig')
def ankh_m(a):
    schau(a, .84, .42, .33, 23); H_ = 1.40; d = .095; m = ankh(H_, d, GOLD, TUERKIS)
    if fein_():
        for s in (0, 180): m = m + sum((zeichen(q, .13, .010, LAPIS, 'email', .35).r(0, s, 0).t(0, y, (.040 if s == 0 else -.040) * 1.0) for q, y in (('djed', .10), ('auge', .27), ('was', .42))), M())
        m = m + sum((dreh([(.040, -.012), (.056, 0), (.040, .012)], seg(18, 8, 5), 'email', c, .35).r(0, 0, w).t(x, y, 0) for x, y, w, c in ((0, .055, 0, KARNEOL), (0, .64, 0, LAPIS), (.25, .721, 90, LAPIS), (-.25, .721, 90, LAPIS), (.11, .721, 90, TUERKIS), (-.11, .721, 90, TUERKIS))), M())
        w = np.linspace(-np.pi / 2 + .5, 1.5 * np.pi - .5, 15); m = m + sum((edelstein(.020, STEINF[i % 3]).r(0, s, 0).t(np.cos(e) * H_ * .175, H_ * .745 + np.sin(e) * H_ * .225, .046 * (1 if s == 0 else -1)) for i, e in enumerate(w) for s in (0, 180)), M()) if S.art == 'voll' else m
    a.teil(m.t(0, 1.02, 0), (0, 1.7, 0), Motion('starr', spin=1, bob=.075, bob_c=2))
    if nah(): a.teil(sum((kristall(.022, .075, 5, 'aqua', '#a8fff0').t(np.cos(e) * .40, 1.12 + .05 * np.sin(3 * e), np.sin(e) * .40) for e in np.linspace(0, TAU, je(voll=11, pc=8, q=6))[:-1]), M()), (0, 1.12, 0), dreht(-2)); a.teil(sum((zeichen(['ankh', 'auge', 'sonne'][i % 3], .11, .006, '#8ff6e4', 'weiss', 0).stoff('aqua').r(-90, 0, 0).t(0, .868, .235).r(0, i * 60, 0) for i in range(6)), M()) if fein_() else drehring(.20, .02, .006, '#8ff6e4', .866).stoff('aqua'), (0, .868, 0), pulst(.03, 4))


@modell('Skarabaeus', 'Skarabäus-Idol', G, 'SG_Skarabaeus', stufen=2, ao=0.35, note='Großer Lapiskäfer hebt die drehende Sonne, seine Flügel zittern')
def skarab_m(a):
    schau(a, .92, .66, .50, 24); L = 1.42; k = skarabaeus(L, LAPIS, GOLD, True)
    if fein_():
        k = k + sum((zeichen(q, .17, .010, GOLD).t(s * L * .16, y * L, L * .195) for s in (-1, 1) for q, y in (('ankh', .0), ('auge', -.20))), M()) + sum((edelstein(.050, c).t(x * L, .245 * L, L * .135) for x, c in ((-.13, KARNEOL), (.13, KARNEOL))), M()) + sum((edelstein(.036, TUERKIS).r(0, s * 52, 0).t(s * L * .115, L * .43, L * .075) for s in (-1, 1)), M()); k = k + sum((rohr([(s * L * .07 * q, L * .50, L * .02), (s * L * .085 * q, L * .555, L * .03)], .014, seg(6, 4, 3), 'metall', GOLD2, 1.0) for s in (-1, 1) for q in (.35, 1.1)), M())
    a += k.r(-90, 0, 0).r(0, 180, 0).r(-24, 0, 0).t(0, 1.26, 0)
    a += dreh(spline([(.40, .94), (.33, .97), (.22, 1.03), (.20, 1.08), (.34, 1.16), (.40, 1.20)], je(voll=5, pc=2, q=1), (1,)), seg(36, 14, 7), 'metall', GOLD, 1.0, laengs=False) + kugel(1, seg(30, 14, 8), 'email', NACHTS, .3).s_(.50, .17, .62).r(24, 0, 0).t(0, 1.25, 0)   # Lotosfuß und geschlossener Bauch
    if fein_(): a += sum((_netz_(np.array([[(.215 + .165 * t ** 1.5, 1.07 + .13 * t, q * .058 * np.sin(np.pi * np.clip(t * .85 + .15, 0, 1))) for q in (-1, 0, 1)] for t in np.linspace(0, 1, je(voll=7, pc=3))]), 'email', [TUERKIS, KARNEOL][i % 2], .3, aus=(1, -.6, 0)).r(0, i * 22.5, 0) for i in range(16)), M())
    # Vorderbeine halten die Sonne
    for s in (-1, 1): a += rohr(spline([(s * .30, 1.52, .42), (s * .46, 1.62, .66), (s * .47, 1.86, .82), (s * .34, 2.05, .85)], je(voll=6, pc=3, q=1)), lambda t: .055 - .022 * t, seg(12, 6, 4), 'metall', GOLD, 1.0) + (sum((dreh([(0, .06), (.014, 0), (0, -.01)], 6, 'metall', GOLD2, 1.0).r(0, 0, -s * 90).t(s * (.49 + .004 * q), 1.68 + .07 * q, .70 + .05 * q) for q in range(3)), M()) if S.art == 'voll' else M())
    r = .30; so = sum((dreh(spline([(0, .13), (r * .6, .105), (r * .97, .03), (r * .97, 0)], 4), seg(44, 16, 8), 'weiss', '#ffb448', hart=120).r(90, 0, 0).r(0, q, 0) for q in (0, 180)), M()).stoff('sonne') + dreh([(r * .95, -.05), (r * 1.12, -.035), (r * 1.12, .035), (r * .95, .05)], seg(48, 16, 8), 'metall', GOLD, 1.0, hart=30).r(90, 0, 0)
    if fein_(): so = so + sum((edelstein(.018, STEINF[i % 3]).r(-90, 0, 0).t(0, r * 1.115, 0).r(0, 0, i * 30) for i in range(12)), M())
    a.teil(so.t(0, 2.15, .85), (0, 2.15, .85), dreht(1, (0, 0, 1)))
    f = fluegel(.80, .74, .045, 3, 11, (LAPIS, TUERKIS, KARNEOL), 16, 58); f = f + (M(f.P * [1, 1, -1], f.N * [1, 1, -1], f.U, f.C, f.G, f.F[:, ::-1]) if nah() else M())
    for s in (-1, 1): a.teil((f if s > 0 else f.sx()).r(-20, 0, 0).t(s * .45, 1.55, -.2), (s * .45, 1.55, -.2), pendelt(4.5, 12, (0, 0, 1), ph=0 if s < 0 else .5))


@modell('HorusAuge', 'Schwebendes Horusauge', G, 'SG_HorusAuge', stufen=2, ao=0.25, note='Udjat-Auge aus Gold und Lapis mit leuchtender Iris, schwebt und pulsiert')
def horusauge(a):
    schau(a, .98, .44, .36, 25); h = .98; m = M()
    for s in (0, 180):   # beide Seiten
        q = zeichen('auge', h, .040, GOLD)
        m = m + (q if s == 0 else M(q.P * [1, 1, -1], q.N * [1, 1, -1], q.U, q.C, q.G, q.F[:, ::-1]))
    for s in (1, -1):
        w = Z.weich([(-.36, .51), (-.16, .62), (.1, .64), (.36, .52), (.14, .44), (-.14, .43)], je(voll=4, pc=2, q=1)) * h; e = lochplatte(w, [], .010, 'weiss', '#fff4dc'); e = e if s > 0 else M(e.P * [1, 1, -1], e.N * [1, 1, -1], e.U, e.C, e.G, e.F[:, ::-1]); m = m + e
        i_ = dreh([(0, .030), (.045, .026), (.075, .012), (.078, 0)], seg(28, 12, 7), 'weiss', '#7ff4e4').stoff('aqua') + dreh([(.074, .0), (.076, .040), (.098, .044), (.104, .0)], seg(32, 12, 7), 'metall', GOLD, 1.0, hart=30) + dreh([(0, .036), (.026, .034), (.030, .02)], seg(16, 8, 5), 'weiss', NACHTS); m = m + i_.r(90 * s, 0, 0).t(-.02 * h, .535 * h, .026 * s)
        if fein_(): m = m + sum((edelstein(.020, c).r(0, 0 if s > 0 else 180, 0).t(x * h, y * h, .040 * s) for x, y, c in ((-.18, .893, TUERKIS), (.02, .905, KARNEOL), (.22, .875, TUERKIS), (.42, .79, KARNEOL), (-.095, .20, TUERKIS))), M())
    a.teil(m.s_(1.13, 1, 1).t(0, 1.17, 0), (0, 1.8, 0), Motion('starr', bob=.072, bob_c=2, smin=.96, smax=1.04, s_c=4)); funkeln(a, (0, 1.05, 0), .30, .9, 5, '#a8fff0', mat='aqua')



@modell('Schluessel', 'Skarabäus-Schlüssel', G, 'SG_Schluessel', stufen=2, boden=False, ao=0.06, note='Schlüssel zur Grabkammer mit Lapiskäfer im Henkelkreuz, schwebt und dreht sich')
def schluessel(a):
    w = np.linspace(-np.pi / 2 + .22, 1.5 * np.pi - .22, je(voll=36, pc=16, q=10)); R = lambda e: (np.cos(e) * .135, 1.030 + np.sin(e) * .150, 0); m = rohr([R(e) for e in w], .019, seg(14, 7, 4), 'metall', GOLD, 1.0) + dreh(spline([(0, .478), (.022, .485), (.026, .52), (.021, .54), (.021, .80), (.030, .82), (.034, .85), (.024, .88), (0, .89)], je(voll=4, pc=2, q=1)), seg(20, 9, 5), 'metall', GOLD, 1.0)
    m = m + sum((rohr(spline([(0, .845, 0), (s * .08, .845, 0), (s * .160, .852, 0)], 3), lambda t: .017 + .010 * t, seg(12, 6, 4), 'metall', GOLD, 1.0) + kugel(.018, seg(10, 5, 4), 'email', LAPIS, .35).t(s * .155, .853, 0) for s in (-1, 1)), M())
    B = np.array([(.012, .49), (.135, .49), (.135, .545), (.095, .545), (.095, .575), (.135, .575), (.135, .63), (.070, .63), (.070, .585), (.040, .585), (.040, .63), (.012, .63)]); m = m + platte(B, .034, .006 if fein_() else 0, 'metall', GOLD, 1.0).t(0, 0, -.017); m = m + skarabaeus(.19, LAPIS).t(0, 1.015, 0) + (skarabaeus(.19, LAPIS).r(0, 180, 0).t(0, 1.015, 0) if fein_() else M()) + (sum((rohr([(s * .055, 1.015 + .03 * s, 0), R(np.pi * (s < 0))], .008, seg(6, 4, 3), 'metall', GOLD2, 1.0) for s in (-1, 1)), M()) if fein_() else M())
    if fein_(): m = m + sum((dreh([(.021, y), (.031, y + .008), (.021, y + .016)], seg(16, 8, 5), 'email', c, .35) for y, c in ((.655, LAPIS), (.675, KARNEOL), (.695, LAPIS), (.775, TUERKIS))), M()) + sum((edelstein(.017, KARNEOL).r(0, q, 0).t(0, .848, .030 * (1 if q == 0 else -1)) for q in (0, 180)), M()) + sum((edelstein(.010, STEINF[i % 3]).r(0, q, 0).t(*(np.array(R(e)) + [0, 0, .016 * (1 if q == 0 else -1)])) for i, e in enumerate(np.linspace(.0, np.pi, 7)) for q in (0, 180)), M())
    a.teil(m, (0, .75, 0), Motion('starr', spin=2, bob=.058, bob_c=3))


@modell('Salbgefaesse', 'Salbgefäße', G, 'SG_Salbgefaesse', ao=0.12, misch=1.2, note='Drei Krüge auf einem Tablett mit Löwenfüßen, aus dem goldenen steigt heilendes Licht')
def salbgefaesse(a):
    a += block(.90, .040, .47, 1200, LAPIS, .008, 0, 'email', g=.35, lf=True).t(0, .060, 0) + (brett(-.458, .458, .066, .084, -.238, .238, GOLD, .004, 'metall', 1.0) if nah() else M()) + brett(-.43, .43, .074, .088, -.212, .212, LAPIS, .002, 'email', .35); a += sum((fries(.88, .034, 'gold').r(0, 0 if s > 0 else 180, 0).t(0, .058, s * .2365) for s in (-1, 1)), M()) if nah() else M(); a += sum((tatze(.05, .028, GOLD).t(sx * .40, 0, sz * .19) for sx in (-1, 1) for sz in (-1, 1)), M()) if fein_() else sum((brett(sx * .4 - .03, sx * .4 + .03, 0, .05, sz * .19 - .03, sz * .19 + .03, GOLD, 0, 'metall', 1.0) for sx in (-1, 1) for sz in (-1, 1)), M())
    P = [(0, 0), (.050, 0), (.058, .010), (.100, .09), (.108, .15), (.082, .21), (.046, .245), (.044, .275), (.066, .300), (.056, .300)]
    for i, (x, z, c, s) in enumerate(((-.29, .0, KARNEOL, 1.0), (.0, .035, TUERKIS, .97), (.28, -.05, GOLD, .92))): a += gefaess(P, c, je(voll=40, pc=33, q=27), ((.135, .062, 'gold'), (.215, .016, GOLD if i < 2 else LAPIS), (.285, .012, GOLD if i < 2 else KARNEOL)), 'email' if i < 2 else 'metall', .35 if i < 2 else 1.0, henkel=[([(.047, .272), (.105, .275), (.128, .215), (.092, .175)], .009)]).s_(s).t(x, .086, z); a += (dreh(spline([(.0, .300), (.044, .302), (.050, .316), (.030, .332), (.012, .338), (.015, .352), (0, .362)], je(voll=3, pc=2, q=1)), seg(22, 9, 5), 'metall' if i == 0 else 'email', [GOLD, LAPIS][i], .8).t(x, .082 - .005, z) if i < 2 else M())
    if S.art == 'voll': a += sum((zeichen(q, .045, .004, GOLD).t(x, .118, z + .086) for q, x, z in (('ankh', -.29, 0), ('djed', 0, .030))), M()) + rohr([(-.10, .094, .16), (-.16, .10, .13), (-.20, .094, .19)], .006, 6, 'metall', GOLD, 1.0)
    p = (.28, .36, -.05); g = kugel(.044, seg(18, 9, 6), 'weiss', '#8ff6e4', sy=1.0).stoff('aqua').t(*p) + (sum((kristall(.008, .030, 5, 'aqua', '#d0fff8').t(p[0] + .060 * np.cos(w), p[1] - .012, p[2] + .060 * np.sin(w)) for w in np.linspace(0, TAU, 6)[:-1]), M()) if fein_() else M()); a.teil(g, p, Motion('starr', spin=1, smin=.88, smax=1.12, s_c=3)); a.teil(kristall(.012, .034, 5, 'aqua', '#c8fff6').t(.28, .42, -.05), (.28, .42, -.05), Motion('funken', bob=.24, bob_c=6, smax=1.0)); a.teil(kristall(.009, .028, 5, 'aqua', '#c8fff6').t(.26, .42, -.03), (.26, .42, -.03), Motion('funken', bob=.24, bob_c=6, smax=1.0, ph=.5)) if nah() else None


@modell('Kelch', 'Lotuskelch', G, 'SG_Kelch', stufen=2, ao=0.18, note='Kelch in Form einer Lotosblüte, darin wirbelt leuchtender Trank')
def kelch(a):
    schau(a, .92, .285, .21, 27); n = je(voll=44, pc=33, q=27); a += gefaess([(0, 0), (.105, 0), (.112, .012), (.060, .032), (.026, .065), (.024, .13), (.040, .150), (.024, .172), (.050, .195), (.125, .245), (.170, .33), (.192, .455), (.200, .515), (.188, .513), (.170, .43), (.0, .40)], GOLD, n, ((.150, .018, LAPIS), (.022, .010, LAPIS)), 'metall', 1.0, ecken=(1, 12)).t(0, .940, 0)
    if fein_():
        for k, (z_, h_, c, v) in enumerate(((8, .235, [TUERKIS, LAPIS], .004), (8, .165, [KARNEOL, CREME_], .009))):
            for i in range(z_):
                T = np.linspace(0, 1, je(voll=8, pc=4)); R = np.interp(.195 + h_ * T, [.195, .245, .33, .455], [.050, .125, .170, .192]) + v; b = R * np.pi / z_ * .92 * np.sin(np.pi * np.clip(T * .82 + .18, 0, 1)) ** .7; b[-1] = .001; cc = c[i % 2]; st, gg = lack(cc)
                a += _netz_(np.array([[(s * w, .940 + .195 + h_ * t, r * np.cos(s * w / r) + (.004 if s == 0 else 0)) for s in (-1, 0, 1)] for t, r, w in zip(T, R, b)]), st, cc, gg, aus=(0, -.2, 1)).r(0, (i + .5 * k) * 360 / z_, 0)
        a += sum((edelstein(.012, STEINF[i % 3]).t(0, 1.435, .197).r(0, i * 30, 0) for i in range(12)), M()) if S.art == 'voll' else M()
    r_ = np.linspace(0, .186, je(voll=9, pc=5, q=3)); w = np.linspace(0, TAU, int(je(voll=41, pc=17, q=10, pcf=7, qf=6))); f = _netz_(np.array([[(np.cos(e) * r, 1.420 + .010 * np.sin(3 * e + r * 34) * (r / .186) * (1 - (r / .19) ** 4) + .012 * (1 - r / .186), np.sin(e) * r) for r in r_] for e in w]), 'weiss', '#7ff4e4', 0, aus=(0, 1, 0)); f.C = np.clip(f.C * (.80 + .35 * np.sin(np.arctan2(f.P[:, 2], f.P[:, 0]) * 3 + np.hypot(f.P[:, 0], f.P[:, 2]) * 34))[:, None], 0, 1); a.teil(f.stoff('aqua'), (0, 1.42, 0), Motion('starr', spin=2, smin=.98, smax=1.0, s_c=4))
    for i in range(3 if nah() else 0): p = (.06 * np.cos(i * 2.1), 1.45, .06 * np.sin(i * 2.1)); a.teil(kugel(.012, seg(8, 5, 4), 'weiss', '#c8fff6').stoff('aqua').t(*p), p, Motion('funken', bob=.26, bob_c=6, smax=1.0, ph=i / 3))


@modell('Schmuck', 'Schmuckständer', G, 'SG_Schmuck', stufen=2, ao=0.2, note='Halskragen, Perlenketten und Armreife; die Ketten schaukeln')
def schmuck(a):
    schau(a, .36, .29, .19, 28); a += dreh(spline([(.045, .37), (.052, .39), (.024, .43), (.022, 1.38), (.036, 1.42), (.030, 1.47), (0, 1.48)], je(voll=3, pc=2, q=1)), seg(18, 8, 5), 'eiche', HOLZ2) + rohr([(-.50, 1.50, 0), (.50, 1.50, 0)], .021, seg(12, 6, 4), 'metall', GOLD, 1.0) + sum((dreh(spline([(.022, 0), (.036, .012), (.026, .030), (.040, .048), (0, .075)], 3), seg(14, 6, 4), 'email', LAPIS, .35).r(0, 0, -90 * s).t(s * .465, 1.50, 0) for s in (-1, 1)), M()); a += (sum((dreh([(.0225, y), (.034, y + .010), (.0225, y + .02)], seg(16, 7, 5), 'metall', GOLD, 1.0) for y in (.62, .90, 1.10, 1.36)), M()) if fein_() else M())
    # Büste mit breitem Kragen
    a += (dreh(spline([(.0, .82), (.10, .83), (.130, .93), (.170, 1.08), (.200, 1.17), (.185, 1.235), (.110, 1.298), (.056, 1.34), (.054, 1.41), (0, 1.42)], je(voll=4, pc=2, q=1)), seg(32, 14, 8), 'eiche', HOLZ, laengs=False).s_(1.18, 1, .72) if nah() else M()); a += halskragen(.070, .250, .14).t(0, 1.350, .005) + (edelstein(.030, KARNEOL).r(-8, 0, 0).t(0, 1.135, .150) if nah() else M()) + (skarabaeus(.12, TUERKIS, GOLD, True).r(14, 0, 0).t(0, 1.02, .112) if fein_() else M())
    if fein_(): a += sum((ringe([(p[0] + .062 * np.cos(w), p[1], p[2] + .062 * np.sin(w)) for w in np.linspace(0, TAU, je(voll=25, pc=11))[:-1]], .013, c) for p, c in (((.12, .398, .05), GOLD), ((.12, .425, .05), LAPIS), ((-.11, .398, .07), GOLD), ((-.09, .398, -.08), KARNEOL))), M())
    for i, s in enumerate((-1, 1)):
        n = je(voll=30, pc=15, q=8, pcf=4, qf=3); t = np.linspace(0, 1, n); c = kette_([(-s * .30 * q + 0, -.02 - .62 * np.sin(np.pi * q) ** .8 * (1 if s < 0 else .82), .034 + .10 * np.sin(np.pi * q)) for q in t], je(voll=.016, pc=.019, q=.028, pcf=.05, qf=.06), ((GOLD, TUERKIS, GOLD, KARNEOL) if s < 0 else (LAPIS, GOLD, LAPIS, GOLD)))
        c = c + (edelstein(.042, [KARNEOL, TUERKIS][i]).t(-s * .15, -.69 if s < 0 else -.58, .135) + (rohr([(-s * .15 + .052 * np.cos(w), (-.69 if s < 0 else -.58) + .052 * np.sin(w), .138) for w in np.linspace(0, TAU, 19)[:-1]], .006, 5, 'metall', GOLD, 1.0, geschlossen=True) if S.art == 'voll' else M()) if nah() else M()); o = rohr([(0, .02, 0), (0, -.06, 0)], .006, 5, 'metall', GOLD, 1.0) + ankh(.17, .020, GOLD, TUERKIS).t(0, -.235, 0) if nah() else M()
        a.teil((c + o).t(s * .42, 1.50, 0), (s * .42, 1.5, 0), pendelt(6.5, 2, (1, 0, 0), ph=i * .5))


@modell('Bastet', 'Bastet-Statue', G, 'SG_Bastet', stufen=2, ao=0.4, note='Sitzende Katze aus dunklem Stein mit Goldkragen und Ohrringen; die Augen glühen, der Schwanz zuckt')
def bastet(a):
    a += dreh([(0, 0), (.47, 0), (.47, .055), (.41, .075), (.41, .135), (.36, .155), (.345, .27), (.385, .29), (.385, .33), (0, .33)] if nah() else [(0, 0), (.46, 0), (.38, .33), (0, .33)], 8 / max(S.q, 1e-6), 'stein', NACHTS, .12, hart=12, laengs=False).r(0, 22.5, 0).s_(1.0, 1, 1.12)
    if nah(): a += (sum((dreh([(q, y), (q + .012, y + .008), (q + .012, y + .022), (q, y + .03)], 8 / max(S.q, 1e-6), 'metall', GOLD, 1.0, hart=20, laengs=False) for y, q in ((.090, .411), (.295, .385))), M()) + friesring(.360, .212, .085, 'gold', 8, .352)).r(0, 22.5, 0).s_(1.0, 1, 1.12)
    gr = lambda m, y0=.33: m.t(0, -y0, 0).s_(1.095).t(0, y0, 0); F0 = a; a = Ding_('k', '', ''); B = '#30345c'; g = gruppe(.06); K = lambda L, **k: g.kette('k', L, B, **k)
    K([(0, .50, -.13, .20), (0, .74, -.06, .185), (0, 1.00, .02, .145), (0, 1.22, .08, .105), (0, 1.40, .10, .10)]); g.ei('k', (0, .98, .10), (.125, .20, .10), B)
    for s in (-1, 1): g.ei('k', (s * .155, .52, -.08), (.115, .20, .22), B, k=.05); K([(s * .16, .40, .06, .075), (s * .155, .375, .26, .052), (s * .155, .370, .33, .050)], k=.04); K([(s * .095, .94, .14, .080), (s * .088, .70, .215, .058), (s * .088, .48, .245, .046), (s * .088, .375, .27, .050)], k=.04); g.ei('k', (s * .088, .362, .315), (.050, .036, .070), B, k=.025); K([(s * .095, 1.62, .07, .062), (s * .125, 1.76, .055, .045), (s * .150, 1.90, .045, .012)], k=.03, sy=.5)
    g.ei('k', (0, 1.52, .13), (.150, .135, .155), B); K([(0, 1.485, .24, .068), (0, 1.475, .295, .046)], k=.04); g.ei('k', (0, 1.505, .335), (.020, .014, .014), GOLD, k=.008)
    for s in (-1, 1): g.ei('k', (s * .035, 1.462, .300), (.036, .026, .030), B, k=.02); g.ei('k', (s * .072, 1.45, .20), (.05, .045, .06), B, k=.03); g.ei('k', (s * .124, 1.76, .088), (.030, .085, .018), KARNEOL, k=.012)
    a += bildwerk(g, (-.36, .31, -.40), (.36, 1.95, .46), .0125, (30000, 2100, 520, 130, 80), patina=.10, skal=.7, seed=3, email=(KARNEOL,), hoehe=(lambda P: .0025 * rauschen(P, 9, 4, 2)) if S.art == 'voll' else None)
    a += halskragen(.108, .20, .10).r(14, 0, 0).t(0, 1.285, .085) if nah() else dreh([(.11, 1.2), (.15, 1.22), (.11, 1.26)], 6 / max(S.q, 1e-6), 'metall', GOLD, 1.0).t(0, 0, .08); a += skarabaeus(.13, LAPIS, GOLD, S.art == 'voll').r(8, 0, 0).t(0, 1.09, .225) if fein_() else M()
    if fein_():
        a += sum((ringe([(s * .158 + .0, 1.70 + .030 * np.sin(w), .055 + .030 * np.cos(w)) for w in np.linspace(0, TAU, je(voll=21, pc=9))[:-1]], .0065) for s in (-1, 1)), M()) + sum((dreh([(.056, -.010), (.066, 0), (.056, .010)], seg(20, 9, 5), 'metall', GOLD, 1.0).r(-6, 0, 0).t(s * .088, .50, .242) for s in (-1, 1)), M()) + sum((rohr([(s * .035, 1.475, .325), (s * (.10 + .02 * q), 1.485 + .02 * (q - 1), .325), (s * (.17 + .01 * q), 1.495 + .035 * (q - 1), .27)], lambda t: .0035 * (1.1 - t), 5, 'metall', GOLD, 1.0) for s in (-1, 1) for q in range(3)), M())
        a += dreh([(0, .05), (.03, .045), (.045, 0)], seg(16, 7, 5), 'email', TUERKIS, .35).t(0, 1.645, .12) + dreh([(.0, 0), (.055, 0), (.05, .012), (0, .012)], seg(18, 8, 5), 'metall', GOLD, 1.0).t(0, 1.64, .12)
    au = sum((kugel(1, seg(14, 8, 5), 'weiss', '#8ff6e4').s_(.034, .023, .014).r(0, s * 26, s * 14).t(s * .066, 1.555, .262) for s in (-1, 1)), M()).stoff('aqua'); a.teil(au, (0, 1.555, .262), pulst(.05, 2)); a += sum((kugel(1, seg(8, 5, 4), 'weiss', '#101426').s_(.007, .020, .006).r(0, s * 26, 0).t(s * .071, 1.555, .275) for s in (-1, 1)), M()) if fein_() else M()
    P = spline([(0, .0, .06), (.12, -.055, -.02), (.32, -.075, .06), (.42, -.07, .28), (.36, -.055, .46), (.24, -.04, .54), (.17, .0, .55)], je(voll=8, pc=3, q=1)); sch = rohr(P, lambda t: np.interp(t, [0, .8, 1], [.050, .038, .030]), seg(16, 7, 4), 'stein', B, .1) + (dreh([(.040, -.012), (.048, 0), (.040, .012)], seg(16, 8, 5), 'metall', GOLD, 1.0).r(80, 0, 0).t(*P[int(len(P) * .72)]) if fein_() else M()); a.teil(sch.t(0, .45, -.35), (0, .45, -.35), pendelt(4.0, 4, (0, 1, 0)))
    F0 += gr(a.fest)
    for t_ in a.teile: F0.teil(gr(t_['m']), (np.asarray(t_['pivot']) - [0, .33, 0]) * 1.095 + [0, .33, 0], t_['mo'])


@modell('Siegelstein', 'Sonnensiegel', G, 'SG_Siegelstein', stufen=2, ao=0.35, misch=1.3, note='Obelisk mit kreisendem Türkisring voller Goldspitzen, darüber schwebt der Sonnenkern')
def siegelstein(a):
    a += sockel8(1.30, .80, .58, 29, NACHTS, 8); n8 = 4 / max(S.q, 1e-6); a += dreh([(.0, 1.30), (.56, 1.30), (.56, 1.40), (.50, 1.44), (.36, 2.72), (0, 2.72)], n8, 'stein', HELLS, hart=5, laengs=False).r(0, 45, 0); sp = dreh([(0, 2.70), (.40, 2.70), (.38, 2.76), (0, 3.08)], n8, 'metall', GOLD, 1.0, hart=5, laengs=False).r(0, 45, 0); a += sp; q2 = np.sqrt(.5); rf = lambda y: np.interp(y, [1.44, 2.72], [.50, .36]) * q2; nei = np.degrees(np.arctan2(.14 * q2, 1.28))
    for f in range(4):
        if nah(): a += (inschrift(.36, 1.14, 1300 + f, 3, HELLS, LAPIS, .016, spalten=True) if fein_() else fries(1.10, .30, 'gold').r(0, 0, 90)).r(-nei, 0, 0).t(0, 2.08, rf(2.08) + (.018 if fein_() else .01)).r(0, f * 90, 0)
        if fein_(): a += rohr([(rf(1.44), 1.44, rf(1.44)), (rf(2.72), 2.72, rf(2.72))], .016, seg(8, 4, 3), 'metall', GOLD, 1.0, zu=False).r(0, f * 90, 0)
    fe, so, fl, fr = fluegelsonne(1.30, .42, .035, schlangen=False, n=9); a += (fe + so + fl + fr).t(0, 2.62, rf(2.6) + .05) if nah() else M()
    R = .98; n = je(voll=16, pc=12, q=8, pcf=6, qf=5); m = dreh([(R - .10, -.11), (R + .02, -.13), (R + .06, -.08), (R + .06, .08), (R + .02, .13), (R - .10, .11)] if S.art != 'q' else [(R - .1, -.11), (R + .05, -.12), (R + .05, .12), (R - .1, .11)], seg(80, 32, 14), 'email', TUERKIS, .35, hart=30, laengs=False, hohl=True); m = dreh([(R - .10, -.11), (R + .02, -.13), (R + .06, -.08), (R + .06, .08), (R + .02, .13), (R - .10, .11), (R - .10, -.109)], seg(80, 32, 14), 'email', TUERKIS, .35, hart=30, laengs=False)
    if nah(): m = m + friesring(R + .066, 0, .125, 'gold', int(je(voll=80, pc=32, q=14))) + sum((drehring(R - .01, .035, .020, GOLD, .120 if s > 0 else -.145) for s in (-1, 1)), M())
    m = m + sum((dreh([(0, .165), (.045, .04), (.050, 0), (0, -.02)], (6 if fein_() else 4) / max(S.q, 1e-6), 'metall', GOLD, 1.0, hart=5).r(90, 0, 0).t(0, 0, R + .045).r(0, i * 360 / n, 0) + (dreh([(0, .12), (.030, 0), (0, -.02)], 5 / max(S.q, 1e-6), 'email', KARNEOL, .5, hart=5).t(0, .13, R - .02).r(0, (i + .5) * 360 / n, 0) if fein_() else M()) for i in range(n)), M()); a.teil(m.r(6, 0, 0).t(0, 1.8, 0), (0, 1.8, 0), dreht(1))
    k = dreh([(0, -.30), (.15, 0), (0, .36)], (8 if fein_() else 6) / max(S.q, 1e-6), 'weiss', '#ffc860', hart=5, streu=0); k.C = np.clip(k.C * (.72 + .5 * np.clip(k.N @ norm(A(.4, .8, .5)), 0, 1))[:, None], 0, 1); a.teil(k.stoff('sonne').t(0, 3.42, 0), (0, 3.4, 0), Motion('starr', spin=2, bob=.075, bob_c=2)); a.teil(sum((kristall(.030, .11, 5, 'sonne', '#ffe0a0').t(np.cos(e) * .30, 3.40, np.sin(e) * .30) for e in np.linspace(0, TAU, 7)[:-1]), M()) + (rohr([(np.cos(e) * .30, 3.40, np.sin(e) * .30) for e in np.linspace(0, TAU, je(voll=41, pc=19))[:-1]], .010, seg(6, 4, 3), 'metall', GOLD, 1.0, geschlossen=True) if fein_() else M()), (0, 3.4, 0), dreht(-1)) if nah() else None


@modell('Sternkarte', 'Sternenuhr', G, 'SG_Sternkarte', stufen=2, ao=0.25, wand=False, note='Himmelsscheibe mit Sternbildern, Mond, Dekanzeichen und Strahlenkranz, dreht sich langsam an der Wand')
def sternkarte(a):
    a += block(.86, .86, .24, 1400, OCKER, .02, 4, ohne='-z').t(0, 1.6, -.225) + (block(.62, 1.20, .20, 1401, OCKER, .02, 4, ohne='-y -z +y').t(0, .59, -.245) + block(.90, .16, .30, 1402, ROT, .02, 4, ohne='-y').t(0, .075, -.20) if nah() else M()); a += (inschrift(.42, .80, 1403, 3, HELLS, LAPIS, .016, spalten=True).t(0, .66, -.125) if nah() else M())
    R = 1.34; n = seg(96, 40, 16, 12, 9); w = lambda d: d.r(90, 0, 0); m = w(dreh([(0, .03), (1.10, .03), (1.10, .0)], n, 'email', NACHTS, .3, laengs=False)); m = m + w(dreh([(1.06, .0), (1.06, .075), (1.10, .09), (1.30, .09), (1.34, .06), (1.34, -.02), (1.06, -.02)], n, 'metall', GOLD, 1.0, hart=30, laengs=False)) + (w(dreh([(.0, -.02), (1.3, -.02)], n, 'stein', TIEF, laengs=False)) if S.art == 'voll' else M())
    if nah(): m = m + w(sum((drehring(q, b, d, c, .03, (96, 40, 16)) for q, b, d, c in ((1.00, .022, .018, GOLD), (.885, .06, .008, TUERKIS), (.77, .022, .018, GOLD), (.24, .02, .016, GOLD))), M()))
    k = je(voll=24, pc=12, q=8, pcf=8, qf=6)
    for i in range(k): l = .27 if i % (k // 4) == 0 else (.18 if i % 2 == 0 else .12); c = GOLD if i % 2 == 0 else CREME_; st, gg = lack(c); P = np.array([(-.055, 0), (.055, 0), (0, l)]) * [max(1, 14 / k) if S.art != 'voll' else 1, 1]; m = m + (dreh([(0, l), (.055, 0), (0, -.02)], 4 / max(S.q, 1e-6), st, c, gg, hart=5).s_(1, 1, .6) if nah() else lochplatte(P, [], 0, st, c, g=gg)).t(0, R - .01, .03).r(0, 0, i * 360 / k)
    if fein_():
        m = m + sum((zeichen(['ankh', 'falke', 'sonne', 'kobra', 'auge', 'djed', 'skarab', 'schilf2', 'geier', 'was', 'boot', 'stern'][i % 12], .125, .012, NACHTS, 'email', .3).t(0, 1.135, .088).r(0, 0, i * 30) for i in range(12)), M()) + sum((edelstein(.026, STEINF[i % 3]).t(0, 1.20, .088).r(0, 0, i * 30 + 15) for i in range(12)), M())
        g = rng(17); BILD = [[(-.55, .25), (-.42, .40), (-.24, .36), (-.12, .50), (.02, .44)], [(.30, .52), (.42, .36), (.58, .30), (.50, .12), (.34, .16), (.42, .36)], [(-.62, -.10), (-.46, -.18), (-.40, -.36), (-.22, -.42), (-.12, -.58)], [(.14, -.36), (.30, -.24), (.48, -.30), (.52, -.48), (.36, -.56), (.14, -.36)], [(-.30, .10), (-.36, -.06), (-.24, -.18)], [(.22, .28), (.30, .04), (.62, -.06)]]
        for B in BILD: m = m + rohr([(x, y, .040) for x, y in B], .0055, seg(6, 3, 3), 'metall', GOLD, 1.0, zu=False) + sum((stern(.034 if S.art == 'voll' else .042, .010, 8, '#fff2b8').stoff('licht').t(x, y, .036) for x, y in dict.fromkeys(B)), M())
        m = m + sum((stern(g.uniform(.010, .018), .006, 8 if S.art == 'voll' else 4, '#fff8d8', r2=None).stoff('licht').t(np.cos(e) * r, np.sin(e) * r, .033) for e, r in zip(g.uniform(0, TAU, je(voll=90, pc=26)), .28 + .46 * np.sqrt(g.uniform(0, 1, 90)))), M())
        m = m + (platte(mond2d(.075, .55, 14), .012, .003 if S.art == 'voll' else 0, 'weiss', '#fff0c0').stoff('licht')).t(-.02, .62, .034) + sum((zeichen('stern', .062, .005, GOLD).t(0, .855, .040).r(0, 0, i * 15 + 7.5) for i in range(24)), M())
    elif S.art == 'q': g = rng(17); m = m + sum((lochplatte(np.array([(-.03, 0), (0, -.03), (.03, 0), (0, .03)]), [], .036, 'weiss', '#fff2b8').stoff('licht').t(np.cos(e) * r, np.sin(e) * r, 0) for e, r in zip(g.uniform(0, TAU, 16), .3 + .42 * np.sqrt(g.uniform(0, 1, 16)))), M())
    m = m + w(dreh(spline([(0, .085), (.12, .075), (.20, .035), (.20, .02)], 3), seg(40, 16, 8), 'weiss', '#ffb448', hart=120)).stoff('sonne') + (sum((platte(np.array([(-.022, 0), (.022, 0), (0, .10 if i % 2 else .16)]), .014, 0, 'metall', GOLD, 1.0, unten=False).t(0, .25, .034).r(0, 0, i * 22.5) for i in range(16)), M()) if fein_() else M()); a.teil(m.t(0, 1.6, 0), (0, 1.6, 0), dreht(1, (0, 0, 1)))


# ------------------------------------------------------------------ Grabtruhe
def truhe_auf(q): p = q.teile[0]; t = np.array([0, .25, .6, 1.0, 1.25, 1.5]); w = np.radians([0, 4, -70, -112, -104, -108]); return [(p['_k'], 'rotation', t, [quat_axis(A(1, 0, 0), x) for x in w])]


@modell('Truhe', 'Grabtruhe', G, 'SG_Truhe', ao=0.25, note='Lapistruhe mit Goldbeschlag, Schriftband und geflügeltem Skarabäus; Clip „Oeffnen“, innen Münzen und Juwelen')
def truhe(a):
    W_, D_, H_ = 1.20, .72, .575; t = .045
    for s in (-1, 1): a += brett(-W_ / 2, W_ / 2, .05, H_, *sorted((s * D_ / 2, s * (D_ / 2 - t))), LAPIS, .006, 'email', .35) + brett(*sorted((s * W_ / 2, s * (W_ / 2 - t))), .05, H_, -D_ / 2 + t, D_ / 2 - t, LAPIS, .006, 'email', .35)
    a += brett(-W_ / 2, W_ / 2, .03, .065, -D_ / 2, D_ / 2, NACHTS, .004, 'stein')
    for s in (-1, 1):
        r_ = 0 if s > 0 else 180; a += (fries(1.02, .19, 'gold').t(0, .315, D_ / 2 + .006) + sum((zier(W_ - .02, .036, .036, GOLD).t(0, y, D_ / 2 + .004) for y in (.10, .200, .430, .548)), M())).r(0, r_, 0); a += (fries(.52, .19, 'gold').t(0, .315, W_ / 2 + .006) + sum((zier(D_ - .02, .036, .036, GOLD).t(0, y, W_ / 2 + .004) for y in (.10, .200, .430, .548)), M())).r(0, s * 90, 0)
        for sz in (-1, 1): a += brett(s * .600 - .05, s * .600 + .05, 0, .585, sz * .36 - .05, sz * .36 + .05, GOLD, .010, 'metall', 1.0) + (sum((edelstein(.022, c).r(0, 0 if sz > 0 else 180, 0).t(s * .600, y, sz * .411) for y, c in ((.315, KARNEOL), (.49, TUERKIS), (.15, TUERKIS))), M()) + dreh([(0, 0), (.062, 0), (.066, .02), (.055, .05), (0, .055)], seg(18, 8, 5), 'metall', GOLD2, 1.0).t(s * .600, -.004, sz * .36) if fein_() else M())
        if fein_(): a += rohr([(s * (.622 + .038 * np.sin(e)), .335 - .075 * np.sin(e), .10 * np.cos(e)) for e in np.linspace(0, np.pi, je(voll=19, pc=8))], .013, seg(10, 5, 3), 'metall', GOLD, 1.0) + sum((dreh([(0, .03), (.022, .018), (.028, 0)], seg(12, 6, 4), 'metall', GOLD2, 1.0).r(0, 0, -90 * s).t(s * .604, .335, q * .10) for q in (-1, 1)), M())
    if fein_(): a += dreh([(.0, .0), (.075, 0), (.085, .012), (.070, .026), (0, .030)], seg(30, 12, 6), 'metall', GOLD, 1.0).r(90, 0, 0).t(0, .500, .368) + skarabaeus(.10, KARNEOL, GOLD, False).t(0, .500, .392)
    # Schatz
    g = rng(77); hf = lambda x, z: .40 + .15 * (1 - (np.abs(x) / .56) ** 2.2) * (1 - (np.abs(z) / .33) ** 2.2); nx, nz = je(voll=24, pc=9, q=4), je(voll=14, pc=5, q=3); a += _netz_(np.array([[(x, hf(x, z), z) for z in np.linspace(-.325, .325, nz)] for x in np.linspace(-.56, .56, nx)]), 'metall', '#ffc840', 1.0, aus=(0, 1, 0))
    for i in range(je(voll=190, pc=56, q=12)): x, z = g.uniform(-.53, .53), g.uniform(-.30, .30); a += muenze_(.032 * je(voll=1, pc=1.3, q=1.9), i, n=(14, 6, 5)).r(g.uniform(-26, 26), g.uniform(0, 90), g.uniform(-26, 26)).t(x, hf(x, z) + g.uniform(0, .012), z)
    if fein_(): a += becher(.17).r(0, 0, 62).t(-.26, .54, .05) + krone_(.085).r(12, 0, 10).t(.24, .545, -.04) + kette_([(-.05 + .30 * q, float(hf(-.05 + .30 * q, .16 + .06 * np.sin(q * 7))) + .012, .16 + .06 * np.sin(q * 7)) for q in np.linspace(0, 1, je(voll=28, pc=14))], .012) + pharao_(.20, tri=(4000, 200, 90, 30, 20), kragen=False, schlange=False, vox=.02).r(-62, 14, 0).t(-.06, .54, .02)
    for i, (x, z) in enumerate(((.10, -.10), (-.40, -.12), (.42, .14), (.02, .22), (-.18, -.20))[: je(voll=5, pc=5, q=3)]): r = .036; e = dreh([(0, r * .75), (r * .6, r * .66), (r, r * .12), (0, -r)], 8 / max(S.q, 1e-6), 'weiss', STEINF[i], .6, hart=5, streu=0); e.C = np.clip(e.C * (.62 + .85 * np.clip(e.N @ norm(A(.4, .8, .45)), 0, 1))[:, None] * 1.25, 0, 1); a += e.r(18, 0, 12).t(x, hf(x, z) + .02, z)
    # Deckel: Drehpunkt hinten oben (0, .6, −.375)
    d = M(); n = je(voll=20, pc=8, q=4); w = np.linspace(0, np.pi, n + 1); prof = np.c_[.375 - .3925 * np.sign(np.cos(w)) * np.abs(np.cos(w)) ** .72, .05 + .215 * np.sin(w) ** .80]; X = np.linspace(-.615, .615, je(voll=16, pc=3, q=2)); d = d + _netz_(np.array([[(x, y, z) for z, y in prof] for x in X]), 'email', TUERKIS, .35, aus=lambda p: np.c_[0 * p[:, 0], p[:, 1] - .02, p[:, 2] - .375]); q = prof - [0, 0]; q = np.vstack([q, [(prof[-1, 0], .0), (prof[0, 0], .0)]])
    for s in (-1, 1): d = d + (lochplatte(q, [], 0, 'email', TUERKIS, g=.35).r(0, -90, 0) if s < 0 else lochplatte(q * [-1, 1], [], 0, 'email', TUERKIS, g=.35).r(0, 90, 0)).t(s * .615, 0, 0)
    d = d + brett(-.615, .615, .0, .052, -.018, .768, LAPIS, .006, 'email', .35) + (_netz_(np.array([[(x, y - .012, z) for z, y in (prof - [.375, 0]) * [.94, .92] + [.375, 0]] for x in (-.60, .60)]), 'eiche', HOLZ2, 0, aus=lambda p: -np.c_[0 * p[:, 0], p[:, 1] - .02, p[:, 2] - .375]) if fein_() else M())
    for x in (-.565, 0, .565) if S.art != 'q' else (-.565, .565):   # Goldbügel
        L = np.array([[(x + dx, y * (1 + h) + h * .1, .375 + (z - .375) * (1 + h * 1.6)) for z, y in prof] for dx, h in (((-.055, 0), (-.046, .055), (.046, .055), (.055, 0)) if S.art != 'q' else ((-.055, .06), (.055, .06)))]) if x != 0 else None
        if L is not None: d = d + _netz_(L, 'metall', GOLD, 1.0, aus=lambda p: np.c_[0 * p[:, 0], p[:, 1] - .02, p[:, 2] - .375]) + (sum((edelstein(.022, [KARNEOL, TUERKIS][j % 2]).r(-90 + v, 0, 0).t(x, float(np.interp(z, prof[:, 0], prof[:, 1])) * 1.055 + .006, z) for j, (z, v) in enumerate(((.13, -30), (.375, 0), (.62, 30)))), M()) if fein_() else M())
    d = d + sum((zier(l, .040, .030, GOLD).r(0, r_, 0).t(x, .026, z) for l, r_, x, z in ((1.23, 0, 0, .772), (1.23, 180, 0, -.020), (.78, 90, .618, .375), (.78, -90, -.618, .375))), M())
    if nah(): f = fluegel(.40, .28, .022, 3, 9, (LAPIS, GOLD, KARNEOL), 10, 44); b = skarabaeus(.21, LAPIS, GOLD, S.art == 'voll') + f.t(.05, .0, 0) + f.sx().t(-.05, .0, 0); b = b.r(-52, 0, 0).t(0, .235, .635); d = d + b + (edelstein(.034, KARNEOL).r(-20, 0, 0).t(0, .115, .792) if fein_() else M())
    d = d + (block(.13, .13, .022, 3, GOLD, .006, 0, 'metall', g=1.0, rau=0).t(0, -.035, .788) + edelstein(.032, TUERKIS).t(0, -.035, .799) if nah() else M()); a.teil(d.t(0, .6, -.375), (0, .6, -.375), pendelt(.75, 3, (-1, 0, 0))); a.clips.append(('Oeffnen', truhe_auf))


# ------------------------------------------------------------------ Beute
G = 'Beute'
@modell('Schriftrolle', 'Zauberrolle der Pharaonen', G, 'Zauberrolle', boden=False, ao=0.03, note='Papyrus auf Goldstäben, Lapisband mit leuchtendem Skarabäus; schwebt leicht')
def schriftrolle(a):
    L = .105; T = np.linspace(0, 1, je(voll=80, pc=34, q=13)); w = T * 2.6 * TAU; r = .013 + .0135 * T; Q = np.c_[np.cos(w) * r, np.sin(w) * r]; x = np.r_[-L, -L * .93, -L * .90, 0, L * .90, L * .93, L] if S.art == 'voll' else np.array([-L, L]); m = _netz_(np.array([[(b, q[0], q[1]) for b in x] for q in Q]), 'papier', PAPYR, 0, np.repeat((.60 + .45 * T ** 2)[:, None], len(x), 1), aus=lambda p: np.c_[0 * p[:, 0], p[:, 1:]]); m = m + M(m.P, -m.N, m.U, m.C * .8, m.G, m.F[:, ::-1])
    n = (22, 10, 6); q = lambda P, c, **k: dreh(P, seg(*n), *lack(c)[:1], c, lack(c)[1], laengs=False, **k).r(0, 0, 90); m = m + rohr([(-.135, 0, 0), (.135, 0, 0)], .0082, seg(12, 6, 4), 'eiche', HOLZ2)
    for s in (-1, 1): m = m + dreh(spline([(.0085, .106), (.019, .108), (.0205, .114), (.012, .119), (.011, .124), (.017, .133), (.014, .142), (.004, .149), (0, .150)], je(voll=3, pc=2, q=1)), seg(*n), 'metall', GOLD, 1.0).r(0, 0, -90 * s) + (dreh([(.0118, .1185), (.0150, .1215), (.0118, .1245)], seg(*n), 'email', LAPIS, .35).r(0, 0, -90 * s) if fein_() else M()) + (q([(.0272, s * .078 - .003), (.0285, s * .078), (.0272, s * .078 + .003)], GOLD) if nah() else M())
    m = m + q([(.0270, -.016), (.0292, -.015), (.0292, .015), (.0270, .016)], LAPIS, hart=30) + (sum((q([(.0290, y - .0022), (.0304, y), (.0290, y + .0022)], GOLD) for y in (-.013, .013)), M()) if nah() else M()); m = m + (dreh([(0, .0045), (.0135, .0040), (.0155, 0)], seg(26, 12, 7), 'metall', GOLD, 1.0, laengs=False).r(90, 0, 0).t(0, 0, .0285) + skarabaeus(.022, '#8ff6e4', GOLD, False).t(0, 0, .0325)); sk = skarabaeus(.019, '#8ff6e4', '#8ff6e4', False).stoff('aqua').t(0, 0, .0345)
    if S.art == 'voll': m = m + sum((zeichen(z_, .020, .0012, '#5a2c20', 'weiss', 0).t(0, -.010, .0268).r(20 * k, 0, 0).t(b, 0, 0) for k in (-1, 0, 1) for z_, b in (('ankh', -.052), ('falke', .044), ('auge', -.034), ('djed', .062))), M()) + sum((platte(np.array([(-.0055, 0), (-.0065, -.026), (0, -.020), (.0065, -.026), (.0055, 0)]), .0012, 0, 'samt', KARNEOL).r(0, 0, s * 16).t(s * .004, -.012, .0278) for s in (-1, 1)), M())
    a.teil(m, (0, 0, 0), schwebt(.004, 3)); a.teil(sk, (0, 0, .0345), Motion('starr', smin=.90, smax=1.12, s_c=4, bob=.004, bob_c=3))


def flakon_(a, c='#ff3048'):
    """Flakon in Lotosform: Füllung im Stoff „Inhalt“ (das Spiel färbt sie um), Goldfassung, Kobra-Henkel."""
    n = (44, 18, 10); f = dreh(spline([(0, .006), (.028, .006), (.043, .024), (.0465, .046), (.038, .066), (.026, .078), (0, .078)], je(voll=5, pc=3, q=2), (1,)), seg(*n), 'weiss', c, hart=180, streu=0).stoff('inhalt'); f.C = np.clip(f.C * (.60 + 9.0 * np.clip(f.P[:, 1:2] - .01, 0, .07)), 0, 1); a += f
    g = dreh(spline([(.026, .0775), (.0195, .088), (.0165, .102), (.0170, .114), (.0225, .124), (.0215, .129), (.0160, .129), (.0150, .118)], je(voll=4, pc=2, q=1)), seg(*n), 'weiss', '#d8f4f0', hart=180, streu=0) + dreh(spline([(0, 0), (.034, 0), (.037, .005), (.032, .011), (.0295, .012)], 2), seg(*n), 'metall', GOLD, 1.0, laengs=False) + dreh([(.0268, .0755), (.0310, .0785), (.0262, .0815)], seg(*n), 'metall', GOLD, 1.0, laengs=False) + dreh([(.0165, .1000), (.0205, .1022), (.0165, .1044)], seg(*n), 'metall', GOLD, 1.0, laengs=False); a += g
    for i in range(je(voll=8, pc=8, q=0)):   # Blütenblätter der Fassung
        T = np.linspace(0, 1, je(voll=8, pc=4, q=3)); y = .008 + .034 * T; R = np.interp(y, [.006, .024, .046], [.0315, .0470, .0500]); b = .0165 * np.sin(np.pi * np.clip(T * .82 + .18, 0, 1)) ** .7 * (1 - T ** 5) * je(voll=1, pc=1, q=1.3); a += _netz_(np.array([[(s * q, v, r_ * np.cos(s * q / r_) + (.0008 if s == 0 else 0)) for s in ((-1, 0, 1) if fein_() else (-1, 1))] for q, v, r_ in zip(b, y, R)]), 'metall', GOLD, 1.0, aus=(0, -.2, 1)).r(0, i * 360 / je(voll=8, pc=8, q=4), 0)
    if nah():
        for s in (-1, 1): a += rohr(spline([(s * .0455, .050, 0), (s * .060, .064, 0), (s * .052, .088, 0), (s * .034, .098, 0), (s * .0215, .104, 0)], je(voll=5, pc=3, q=1)), lambda t: .0030 - .0010 * t, seg(9, 5, 3), 'metall', GOLD, 1.0) + (uraeus(.026).r(0, s * 90, 0).t(s * .054, .082, 0) if S.art == 'voll' else M())
        a += zeichen('ankh', .026, .0014, '#fff4d0', 'weiss', .2).r(12, 0, 0).t(0, .046, .0445)


def korken_(a): a += dreh(spline([(0, .110), (.0145, .110), (.0155, .129), (.0205, .131), (.0205, .137), (.013, .141), (.016, .149), (.012, .156), (0, .160)], je(voll=3, pc=2, q=1), (1, 3)), seg(24, 12, 7), 'metall', GOLD, 1.0, laengs=False) + dreh([(.0205, .1320), (.0225, .1340), (.0205, .1360)], seg(24, 12, 7), 'email', LAPIS, .35, laengs=False) + (skarabaeus(.018, TUERKIS, GOLD, False).r(-90, 0, 0).t(0, .157, 0) if fein_() else M())


@modell('Trank_Ganz', 'Lotostrank', G, 'Trank', kit='einzeln', ao=0.02, note='Flakon mit Goldblättern und Kobrahenkeln; Stopfen als eigenes Teil')
def trank_ganz(a): flakon_(a); b = Ding_('k', '', ''); korken_(b); a.teil(b.fest, (0, .112, 0), Motion('starr', bob=.0008, bob_c=6))
modell('Trank', 'Lotostrank, Flakon', G, 'Trank', ao=0.02, note='Füllung im Stoff „Inhalt“, das Spiel färbt sie um')(flakon_)
modell('Trank_Korken', 'Lotostrank, Stopfen', G, 'Trank_Korken', boden=False, ao=0.02, note='Goldstopfen mit Skarabäus')(korken_)


def muenze_gross(r=.366):
    m = M(); n = (96, 36, 16)
    k = dreh(spline([(0, .045), (.262, .045), (.275, .060), (.290, .085), (.330, .088), (.358, .075), (.366, .050), (.366, 0)], je(voll=2, pc=1, q=1)), seg(*n), 'metall', '#ffd048', 1.0, laengs=False, mod=(lambda t, y: 1 + .010 * np.sign(np.sin(48 * t)) * (np.abs(y) < .055)) if S.art == 'voll' else None)
    for s in (0, 180):
        q = k.r(90, 0, 0) + (zeichen('auge', .40, .026, '#ffe890').t(-.02, -.20, .044) if s == 0 else zeichen('ankh', .42, .026, '#ffe890').t(0, -.21, .044))
        if nah(): q = q + sum((kugel(.013, seg(8, 5, 4), 'metall', '#fff0b0', 1.0).t(np.cos(w) * .250, np.sin(w) * .250, .048) for w in np.arange(je(voll=32, pc=16, q=8)) * TAU / je(voll=32, pc=16, q=8)), M())
        m = m + q.r(0, s, 0)
    return m.s_(r / .366)


@modell('Muenze', 'Pharaonenmünze', G, 'Muenze', boden=False, ao=0.05, note='Vorn das Horusauge, hinten das Ankh, Perlrand und geriffelte Kante; dreht sich')
def muenze_m(a): a.teil(muenze_gross(), (0, 0, 0), dreht(3))


@modell('Muenzen', 'Münzhäufchen', G, None, ao=0.08, note='Goldstücke mit Edelstein, darüber dreht sich eine große Münze')
def muenzen(a):
    g = rng(3); L = [(0, 0, 0), (.10, 0, .02), (-.09, 0, .05), (.03, 0, -.10), (-.05, 0, -.07), (.08, 0, .11), (-.02, 0, .13), (.15, 0, -.06), (-.16, 0, -.02)]
    for i, (x, _, z) in enumerate(L[: je(voll=9, pc=9, q=6)]):
        for k in range([5, 3, 4, 2, 3, 1, 2, 1, 1][i]): a += muenze_(.055, i + k, n=(28, 11, 7)).r(g.uniform(-3, 3), g.uniform(0, 90), g.uniform(-3, 3)).t(x + g.uniform(-.006, .006), k * .0115, z + g.uniform(-.006, .006))
    a += muenze_(.055, 1, n=(28, 11, 7)).r(0, 0, 62).t(.19, .05, .045) + muenze_(.055, 2, n=(28, 11, 7)).r(58, 20, 0).t(-.05, .05, .20) if nah() else M(); a += edelstein(.026, KARNEOL, fass=False).r(-90, 0, 0).t(.115, .040, .015) + (edelstein(.020, TUERKIS, fass=False).r(-90, 0, 0).t(-.10, .050, .05) if nah() else M())
    a.teil(muenze_gross(.085).t(0, .20, 0), (0, .20, 0), Motion('starr', spin=3, bob=.012, bob_c=3)); funkeln(a, (0, .10, 0), .12, .28, 3, gr=.007)


@modell('Pfeil', 'Fallenpfeil', G, 'Pfeil (aus Code)', boden=False, ao=0.02, note='Bronzespitze, Rohrschaft mit Bindung, Federn in Lapis und Karneol; Spitze zeigt nach +z, dreht sich im Flug')
def pfeil(a):
    m = rohr([(0, 0, -.44), (0, 0, .34)], .011, seg(12, 6, 4), 'eiche', HOLZ); sp = dreh([(0, .195), (.016, .135), (.040, .030), (.012, .014), (.012, -.04), (0, -.04)], 4 / max(S.q, 1e-6), 'metall', '#f0d49a', 1.0, hart=5).r(0, 45, 0).s_(1, 1, .42).r(90, 0, 0).t(0, 0, .335); m = m + sp + (sum((dreh([(.0112, z - .006), (.0155, z), (.0112, z + .006)], seg(12, 6, 4), *lack(c)[:1], c, lack(c)[1]).r(90, 0, 0) for z, c in ((.285, GOLD), (.268, KARNEOL), (.251, GOLD), (-.17, GOLD), (-.40, GOLD))), M()) if nah() else M())
    if S.art == 'voll': m = m + rohr([(.0118 * np.cos(t), .0118 * np.sin(t), .205 + .035 * t / (12 * np.pi)) for t in np.linspace(0, 12 * np.pi, 90)], .0018, 4, 'seil', '#ffe8b0') + sum((rohr([(0, 0, z), (0, 0, z + .012)], .0128, 10, 'eiche', HOLZ2) for z in (-.02, .10)), M())
    for i in range(3):
        c = [LAPIS, KARNEOL, TUERKIS][i]; n = je(voll=9, pc=4, q=2); z = np.linspace(-.385, -.185, n + 1); h = .046 * np.clip(np.interp(z, [-.385, -.36, -.20, -.185], [.75, 1, .35, .02]), 0, 1); P = np.vstack([np.c_[z, .010 + 0 * z], np.c_[z - .018 * h / .046, .010 + h][::-1]]); f = platte(P, .0028, 0, 'halm', c, unten=True); f = f.t(0, 0, -.0014).r(0, -90, 0); m = m + f.r(0, 0, 120 * i)
    m = m + (dreh([(0, -.45), (.012, -.448), (.014, -.43), (.011, -.42)], seg(12, 6, 4), 'metall', GOLD, 1.0).r(90, 0, 0) if nah() else M()); a.teil(m, (0, 0, 0), dreht(12, (0, 0, 1)))
